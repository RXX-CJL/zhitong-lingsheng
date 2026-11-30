# -*- coding: utf-8 -*-
"""排队车辆数、队列长度、停车时间。

设计原则（docs/TRAFFIC_MAINLINE_DESIGN.md §2.1）：
  - 没有车道几何 -> 状态 DEGRADED，不伪造车道。
  - 没有标定/地面坐标 -> 只出车辆数，`length_m=None`，状态 DEGRADED。
  - 没有停止线 -> 队列长度不可算，状态 DEGRADED。
  - 没有有效停车 -> 不出“控制延误”；本模块只出停车时间（stop_time）。
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Dict, List, Optional

from .contracts import (
    CameraCalibration,
    DelayMetric,
    IntersectionGeometry,
    Lane,
    MetricStatus,
    Point2D,
    QualityFlag,
    QueueMetric,
    TrackObservation,
    Validity,
)
from .geometry import polygon_area, segment_side


class QueueEstimator:
    """按车道估计排队与停车时间。

    典型用法：
        est = QueueEstimator(geometry, calibration)
        for obs in stream:
            est.ingest([obs])
        metrics = est.sample(now_ts)
    """

    def __init__(
        self,
        geometry: IntersectionGeometry,
        calibration: Optional[CameraCalibration] = None,
        stop_speed_mps: float = 0.5,
        min_stop_s: float = 3.0,
        stale_after_s: float = 1.5,
        track_retention_s: float = 10.0,
    ) -> None:
        if stop_speed_mps < 0:
            raise ValueError("stop_speed_mps 不能为负")
        if min_stop_s < 0:
            raise ValueError("min_stop_s 不能为负")
        self.geometry = geometry
        self.calibration = calibration
        self.stop_speed_mps = float(stop_speed_mps)
        self.min_stop_s = float(min_stop_s)
        self.stale_after_s = float(stale_after_s)
        self.track_retention_s = float(track_retention_s)

        self._stopped_since: Dict[int, float] = {}
        self._duration: Dict[int, float] = {}
        self._lane_of: Dict[int, str] = {}
        self._approach_of: Dict[int, str] = {}
        self._last_obs: Dict[int, TrackObservation] = {}
        self._last_ts: Dict[int, float] = {}

    # ------------------------------------------------------------------
    # 输入
    # ------------------------------------------------------------------
    def ingest(self, observations: List[TrackObservation]) -> None:
        for obs in sorted(observations, key=lambda o: o.ts):
            if obs.track_id is None:
                continue
            tid = int(obs.track_id)
            lane = self._resolve_lane(obs)
            if lane is not None:
                self._lane_of[tid] = lane.lane_id
                self._approach_of[tid] = lane.approach_id

            speed = obs.speed_mps
            if speed is not None and speed < self.stop_speed_mps:
                self._stopped_since.setdefault(tid, obs.ts)
                self._duration[tid] = obs.ts - self._stopped_since[tid]
            else:
                self._stopped_since.pop(tid, None)
                self._duration[tid] = 0.0

            self._last_obs[tid] = obs
            self._last_ts[tid] = obs.ts

    # ------------------------------------------------------------------
    # 输出
    # ------------------------------------------------------------------
    def sample(self, ts: float) -> List[QueueMetric]:
        self._cleanup(ts)
        recent = self._recent_tracks(ts)
        by_lane: Dict[str, List[int]] = defaultdict(list)
        for tid in recent:
            lane_id = self._lane_of.get(tid)
            if lane_id:
                by_lane[lane_id].append(tid)

        metrics: List[QueueMetric] = []
        for lane in self.geometry.lanes:
            tids = by_lane.get(lane.lane_id)
            if not tids:
                continue
            queued = [tid for tid in tids
                      if self._duration.get(tid, 0.0) >= self.min_stop_s]
            length_m, validity = self._length_for(lane, queued, recent)
            confidence = self._mean_confidence(queued, recent)
            if validity.status is MetricStatus.DEGRADED:
                confidence *= 0.7
            validity = Validity(
                validity.status,
                reason=validity.reason,
                confidence=max(0.0, min(1.0, confidence)),
                flags=validity.flags,
            )
            metrics.append(QueueMetric(
                ts=ts,
                approach_id=lane.approach_id,
                lane_id=lane.lane_id,
                vehicles=len(queued),
                length_m=length_m,
                method="ground_distance" if length_m is not None else "count_only",
                validity=validity,
            ))
        return metrics

    def stop_time_metrics(self, ts: float, window_s: float = 60.0
                           ) -> List[DelayMetric]:
        """按进口道汇总停车时间（不是控制延误）。"""
        if window_s <= 0:
            raise ValueError("window_s 必须大于 0")
        self._cleanup(ts)
        recent = self._recent_tracks(ts)
        by_approach: Dict[str, List[int]] = defaultdict(list)
        for tid in recent:
            if self._duration.get(tid, 0.0) > 0:
                approach = self._approach_of.get(tid)
                if approach:
                    by_approach[approach].append(tid)

        window_start = math.floor(ts / window_s) * window_s
        out: List[DelayMetric] = []
        for approach, tids in sorted(by_approach.items()):
            durations = [self._duration[tid] for tid in tids]
            mean_s = sum(durations) / len(durations)
            lanes_ok = all(self._lane_valid(self._lane_of.get(tid))
                           for tid in tids)
            status = MetricStatus.OK if lanes_ok else MetricStatus.DEGRADED
            flags = () if lanes_ok else (QualityFlag.NO_LANE_GEOMETRY,)
            reasons = [] if lanes_ok else ["部分轨迹无有效车道几何"]
            confidence = self._mean_confidence(tids, recent)
            if status is MetricStatus.DEGRADED:
                confidence *= 0.7
            out.append(DelayMetric(
                window_start=window_start,
                window_end=window_start + window_s,
                approach_id=approach,
                kind="stop_time",
                mean_s=mean_s,
                sample_count=len(tids),
                validity=Validity(status,
                                  reason="；".join(reasons) or None,
                                  confidence=max(0.0, min(1.0, confidence)),
                                  flags=flags),
            ))
        return out

    # ------------------------------------------------------------------
    # 内部
    # ------------------------------------------------------------------
    def _resolve_lane(self, obs: TrackObservation) -> Optional[Lane]:
        candidates = []
        for space in ("ground", "image"):
            p = obs.point(space)
            if p is None:
                continue
            for lane in self.geometry.lanes:
                if lane.coordinate_space != space:
                    continue
                if lane.contains(p):
                    candidates.append(lane)
            if candidates:
                break
        if not candidates:
            return None
        return min(candidates, key=lambda l: polygon_area(l.polygon))

    def _length_for(self, lane: Lane, queued: List[int],
                    recent: Dict[int, TrackObservation]
                    ) -> tuple[Optional[float], Validity]:
        status = MetricStatus.OK
        flags = []
        reasons: List[str] = []

        lane_ok = bool(lane.validated and lane.polygon)
        cal_ok = self.calibration is not None and self.calibration.calibrated
        stop_line = self._stop_line_for(lane)

        if not lane_ok:
            status = MetricStatus.DEGRADED
            flags.append(QualityFlag.NO_LANE_GEOMETRY)
            reasons.append("车道几何未验证")
        if not cal_ok:
            status = MetricStatus.DEGRADED
            flags.append(QualityFlag.UNCALIBRATED)
            reasons.append("相机未标定，队列长度不可算")
        if stop_line is None:
            status = MetricStatus.DEGRADED
            reasons.append("未标注停止线，队列长度不可算")

        if not queued:
            length = 0.0 if (lane_ok and cal_ok and stop_line is not None) else None
            return length, Validity(status, reason="；".join(reasons) or None,
                                    flags=tuple(flags))

        if not (lane_ok and cal_ok and stop_line is not None):
            return None, Validity(status, reason="；".join(reasons) or None,
                                  flags=tuple(flags))

        a, b = stop_line.a, stop_line.b
        line_len = math.hypot(b.x - a.x, b.y - a.y)
        if line_len <= 1e-9:
            return None, Validity(MetricStatus.DEGRADED,
                                  reason="停止线长度退化",
                                  flags=tuple(flags))

        distances: List[float] = []
        missing = 0
        for tid in queued:
            p = recent[tid].ground_xy
            if p is None:
                missing += 1
                continue
            distances.append(abs(segment_side(a, b, p)) / line_len)

        if not distances:
            return None, Validity(MetricStatus.DEGRADED,
                                  reason="排队车辆无地面坐标",
                                  flags=tuple(flags))
        if missing:
            status = MetricStatus.DEGRADED
            reasons.append(f"{missing} 辆排队车缺少地面坐标")
        return max(distances), Validity(status,
                                        reason="；".join(reasons) or None,
                                        flags=tuple(flags))

    def _stop_line_for(self, lane: Lane):
        for line in self.geometry.counting_lines:
            if line.lane_id == lane.lane_id:
                return line
        for line in self.geometry.counting_lines:
            if line.approach_id == lane.approach_id:
                return line
        return None

    def _recent_tracks(self, ts: float) -> Dict[int, TrackObservation]:
        return {tid: obs for tid, obs in self._last_obs.items()
                if ts - self._last_ts.get(tid, -1e9) <= self.stale_after_s}

    def _mean_confidence(self, tids: List[int],
                         recent: Dict[int, TrackObservation]) -> float:
        if not tids:
            return 0.0
        vals = [float(recent[tid].confidence) for tid in tids if tid in recent]
        return sum(vals) / len(vals) if vals else 0.0

    def _lane_valid(self, lane_id: Optional[str]) -> bool:
        lane = self.geometry.lane(lane_id)
        return bool(lane is not None and lane.validated and lane.polygon)

    def _cleanup(self, ts: float) -> None:
        stale = [tid for tid, last in self._last_ts.items()
                 if ts - last > self.track_retention_s]
        for tid in stale:
            self._last_obs.pop(tid, None)
            self._last_ts.pop(tid, None)
            self._lane_of.pop(tid, None)
            self._approach_of.pop(tid, None)
            self._duration.pop(tid, None)
            self._stopped_since.pop(tid, None)
