# -*- coding: utf-8 -*-
"""车道级流量计数。

输入：`TrackObservation` 流（来自现有 tracker 或仿真）。
输出：分窗口、分进口/车道/转向的 `MovementCount`，可导出 JSON/CSV。

算法（详见 docs/TRAFFIC_MAINLINE_DESIGN.md §3）：
  1. 有向计数线：侧别变号 + 交点落在线段内 = 一次穿越。
  2. 同一 track 对同一条线只计一次；抖动/重复穿越丢弃。
  3. 轨迹 ID 切换：丢失 ≤2s、距离 ≤8m、方向余弦 ≥0.7、候选唯一时才接力。
  4. 缺车道几何时退化为进口道总流量，不伪造转向。
"""
from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .contracts import (
    CameraCalibration,
    CountingLine,
    IntersectionGeometry,
    MetricStatus,
    MovementCount,
    Point2D,
    QualityFlag,
    TrackObservation,
    Validity,
)
from .geometry import EPS, line_crossing, project_homography, segment_side


@dataclass(frozen=True)
class CrossingEvent:
    """一次通过计数线的事件。"""

    track_id: int
    line_id: str
    approach_id: str
    lane_id: Optional[str]
    movement: str
    ts: float
    direction: str
    point: Point2D
    confidence: float
    flags: Tuple[QualityFlag, ...] = ()

    def to_dict(self) -> Dict:
        return {
            "track_id": self.track_id,
            "line_id": self.line_id,
            "approach_id": self.approach_id,
            "lane_id": self.lane_id,
            "movement": self.movement,
            "ts": self.ts,
            "direction": self.direction,
            "point": {"x": self.point.x, "y": self.point.y},
            "confidence": self.confidence,
            "flags": [f.value for f in self.flags],
        }


@dataclass
class _TrackState:
    last_ts: float
    last_points: Dict[str, Point2D] = field(default_factory=dict)
    prev_points: Dict[str, Point2D] = field(default_factory=dict)
    last_side: Dict[str, float] = field(default_factory=dict)
    last_cross_ts: Dict[str, float] = field(default_factory=dict)
    counted_lines: Set[str] = field(default_factory=set)
    approach_id: Optional[str] = None
    lane_id: Optional[str] = None
    movement: str = "unknown"
    flags: Set[QualityFlag] = field(default_factory=set)


@dataclass
class _Bucket:
    window_start: float
    approach_id: str
    lane_id: Optional[str]
    movement: str
    count: int = 0
    tracks: Set[int] = field(default_factory=set)
    rejected: int = 0
    confidences: List[float] = field(default_factory=list)
    flags: Set[QualityFlag] = field(default_factory=set)


class FlowCounter:
    """有状态的流量计数器。

    典型用法：
        counter = FlowCounter(geometry, calibration)
        for frame in frames:
            counter.ingest(frame.observations)
        counts = counter.snapshot()
    """

    def __init__(
        self,
        geometry: IntersectionGeometry,
        calibration: Optional[CameraCalibration] = None,
        window_s: float = 60.0,
        dedupe_s: float = 2.0,
        count_once_per_track: bool = True,
        track_switch_link: bool = True,
        link_gap_s: float = 2.0,
        link_max_distance_m: float = 8.0,
        link_max_distance_px: float = 40.0,
        link_min_cos: float = 0.7,
        track_retention_s: float = 30.0,
    ) -> None:
        if window_s <= 0:
            raise ValueError("window_s 必须大于 0")
        self.geometry = geometry
        self.calibration = calibration
        self.window_s = float(window_s)
        self.dedupe_s = float(dedupe_s)
        self.count_once_per_track = bool(count_once_per_track)
        self.track_switch_link = bool(track_switch_link)
        self.link_gap_s = float(link_gap_s)
        self.link_max_distance_m = float(link_max_distance_m)
        self.link_max_distance_px = float(link_max_distance_px)
        self.link_min_cos = float(link_min_cos)
        self.track_retention_s = float(track_retention_s)

        self._tracks: Dict[int, _TrackState] = {}
        self._buckets: Dict[Tuple[float, str, Optional[str], str], _Bucket] = {}
        self.rejected_count = 0
        self.track_links: List[Tuple[int, int]] = []
        self._events: List[CrossingEvent] = []

    # ------------------------------------------------------------------
    # 主入口
    # ------------------------------------------------------------------
    def ingest(self, observations: Sequence[TrackObservation]) -> List[CrossingEvent]:
        """摄入一批观测（同一帧或按时间排序的多帧），返回本次新增穿越事件。"""
        obs_list = sorted(observations, key=lambda o: o.ts)
        if not obs_list:
            return []

        seen: Set[int] = set()
        new_events: List[CrossingEvent] = []

        for obs in obs_list:
            if obs.track_id is None:
                self.rejected_count += 1
                continue
            tid = int(obs.track_id)
            points = self._points_for(obs)
            if all(p is None for p in points.values()):
                continue

            if tid not in self._tracks:
                linked = self._try_link(tid, obs, points, seen) if self.track_switch_link else None
                if linked is not None:
                    old_id, state = linked
                    self._tracks[tid] = state
                else:
                    self._tracks[tid] = _TrackState(last_ts=obs.ts)
            state = self._tracks[tid]
            seen.add(tid)

            # 记录本帧之前的点，避免同一帧多条计数线反复推进
            prev_points_snapshot = dict(state.last_points)
            cal_ok = self.calibration is not None and self.calibration.calibrated

            for line in self.geometry.counting_lines:
                space = line.coordinate_space
                p = points.get(space)
                if p is None:
                    continue
                side = segment_side(line.a, line.b, p)
                prev_side = state.last_side.get(line.line_id)

                if prev_side is None or abs(prev_side) <= EPS:
                    if abs(side) > EPS:
                        state.last_side[line.line_id] = side
                    continue
                if abs(side) <= EPS:
                    # 贴在线上：保留上一次有效侧别，等下一帧再判
                    continue
                if prev_side * side > 0:
                    state.last_side[line.line_id] = side
                    continue

                prev_point = prev_points_snapshot.get(space)
                if prev_point is None:
                    state.last_side[line.line_id] = side
                    continue
                crossing = line_crossing(prev_point, p, line.a, line.b)
                if crossing is None:
                    state.last_side[line.line_id] = side
                    continue

                # 方向过滤
                if line.allowed_direction is not None and \
                        crossing.direction != line.allowed_direction:
                    self._reject(line, obs, "wrong_direction")
                    state.last_side[line.line_id] = side
                    continue

                # 抖动去重
                last_cross = state.last_cross_ts.get(line.line_id)
                if last_cross is not None and abs(obs.ts - last_cross) < self.dedupe_s:
                    self._reject(line, obs, "duplicate")
                    state.last_side[line.line_id] = side
                    continue

                # 同一辆车对同一条线只计一次
                if self.count_once_per_track and line.line_id in state.counted_lines:
                    self._reject(line, obs, "duplicate")
                    state.last_side[line.line_id] = side
                    continue

                lane = self._resolve_lane(line, p)
                lane_id, movement, lane_flags = self._movement_output(lane)
                flags = set(state.flags)
                flags.update(lane_flags)

                confidence = float(obs.confidence)
                if line.coordinate_space == "ground" and obs.ground_confidence > 0:
                    confidence = min(confidence, obs.ground_confidence)
                if QualityFlag.TRACK_SWITCH in state.flags:
                    confidence *= 0.8
                if line.coordinate_space == "image" and not cal_ok:
                    confidence *= 0.7
                confidence = max(0.0, min(1.0, confidence))

                ev = CrossingEvent(
                    track_id=tid,
                    line_id=line.line_id,
                    approach_id=line.approach_id,
                    lane_id=lane_id,
                    movement=movement,
                    ts=obs.ts,
                    direction=crossing.direction,
                    point=crossing.point,
                    confidence=confidence,
                    flags=tuple(sorted(flags, key=lambda f: f.value)),
                )
                new_events.append(ev)
                self._events.append(ev)
                self._record(ev)
                state.counted_lines.add(line.line_id)
                state.last_cross_ts[line.line_id] = obs.ts
                state.approach_id = line.approach_id
                state.lane_id = lane_id
                state.movement = movement
                state.last_side[line.line_id] = side

            # 帧末推进轨迹点
            for space, p in points.items():
                if p is None:
                    continue
                # 轨迹恰好落在计数线上时保留最后一个线外点，供下一帧跨线插值。
                # 若把线上点推进为 last_points，下一帧会把它当作端点，
                # line_crossing 会按“端点在线上”规则拒绝，导致真实穿越漏计。
                if any(line.coordinate_space == space and
                       abs(segment_side(line.a, line.b, p)) <= EPS
                       for line in self.geometry.counting_lines):
                    continue
                if state.last_points.get(space) is not None:
                    state.prev_points[space] = state.last_points[space]
                state.last_points[space] = p
            state.last_ts = obs.ts

        self._expire_tracks(obs_list[-1].ts)
        return new_events

    # ------------------------------------------------------------------
    # 结果
    # ------------------------------------------------------------------
    def snapshot(self) -> List[MovementCount]:
        """当前所有窗口（含未结束窗口）的计数。"""
        return self._build_counts(list(self._buckets.keys()))

    def flush_window(self, until_ts: float) -> List[MovementCount]:
        """取出并移除已结束的窗口。"""
        closed = [k for k in self._buckets if k[0] + self.window_s <= until_ts]
        counts = self._build_counts(closed)
        for k in closed:
            self._buckets.pop(k, None)
        return counts

    def prune_before(self, ts: float) -> None:
        """释放实时运行中早于指定时间窗的聚合桶和逐事件记录。"""
        cutoff = float(ts)
        stale = [key for key in self._buckets
                 if key[0] + self.window_s <= cutoff]
        for key in stale:
            self._buckets.pop(key, None)
        self._events = [event for event in self._events if event.ts >= cutoff]

    def export_json(self, path: str) -> str:
        data = [mc.to_dict() for mc in self.snapshot()]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return path

    def export_csv(self, path: str) -> str:
        columns = ["window_start", "window_end", "approach_id", "lane_id",
                   "movement", "count", "valid_track_count", "rejected_count",
                   "status", "confidence", "flags"]
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            for mc in self.snapshot():
                writer.writerow({
                    "window_start": mc.window_start,
                    "window_end": mc.window_end,
                    "approach_id": mc.approach_id,
                    "lane_id": mc.lane_id or "",
                    "movement": mc.movement,
                    "count": mc.count,
                    "valid_track_count": mc.valid_track_count,
                    "rejected_count": mc.rejected_count,
                    "status": mc.validity.status.value,
                    "confidence": round(mc.validity.confidence, 4),
                    "flags": ";".join(flag.value for flag in mc.validity.flags),
                })
        return path

    def reset(self) -> None:
        self._tracks.clear()
        self._buckets.clear()
        self._events.clear()
        self.track_links.clear()
        self.rejected_count = 0

    # ------------------------------------------------------------------
    # 内部
    # ------------------------------------------------------------------
    def _points_for(self, obs: TrackObservation) -> Dict[str, Optional[Point2D]]:
        ground = obs.ground_xy
        image = obs.image_xy
        if ground is None and image is not None and \
                self.calibration is not None and self.calibration.calibrated:
            ground = project_homography(
                self.calibration.homography_px_to_ground, image.x, image.y)
        return {"ground": ground, "image": image}

    def _try_link(self, new_id: int, obs: TrackObservation,
                  points: Dict[str, Optional[Point2D]],
                  seen: Set[int]) -> Optional[Tuple[int, _TrackState]]:
        candidates: List[int] = []
        for old_id, state in self._tracks.items():
            if old_id == new_id or old_id in seen:
                continue
            gap = obs.ts - state.last_ts
            if gap < 0 or gap > self.link_gap_s:
                continue
            space, distance = self._link_distance(state, points)
            if distance is None:
                continue
            limit = self.link_max_distance_m if space == "ground" \
                else self.link_max_distance_px
            if distance > limit:
                continue
            if not self._direction_ok(state, space, points.get(space)):
                continue
            candidates.append(old_id)

        if len(candidates) != 1:
            return None
        old_id = candidates[0]
        old = self._tracks.pop(old_id)
        adopted = _TrackState(
            last_ts=obs.ts,
            last_points=dict(old.last_points),
            prev_points=dict(old.prev_points),
            last_side=dict(old.last_side),
            last_cross_ts=dict(old.last_cross_ts),
            counted_lines=set(old.counted_lines),
            approach_id=old.approach_id,
            lane_id=old.lane_id,
            movement=old.movement,
            flags=set(old.flags) | {QualityFlag.TRACK_SWITCH},
        )
        self.track_links.append((new_id, old_id))
        return old_id, adopted

    @staticmethod
    def _link_distance(state: _TrackState,
                       points: Dict[str, Optional[Point2D]]
                       ) -> Tuple[Optional[str], Optional[float]]:
        for space in ("ground", "image"):
            a = state.last_points.get(space)
            b = points.get(space)
            if a is not None and b is not None:
                return space, math.hypot(a.x - b.x, a.y - b.y)
        return None, None

    def _direction_ok(self, state: _TrackState, space: str,
                      new_point: Optional[Point2D]) -> bool:
        if new_point is None:
            return False
        last = state.last_points.get(space)
        prev = state.prev_points.get(space)
        if last is None or prev is None:
            return True  # 只有位置信息时，靠“距离 + 唯一候选”保守判断
        v1 = (last.x - prev.x, last.y - prev.y)
        v2 = (new_point.x - last.x, new_point.y - last.y)
        n1 = math.hypot(*v1)
        n2 = math.hypot(*v2)
        if n1 <= EPS or n2 <= EPS:
            return True
        cos = (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)
        return cos >= self.link_min_cos

    def _resolve_lane(self, line: CountingLine,
                      p: Point2D) -> Optional["object"]:
        if line.lane_id:
            lane = self.geometry.lane(line.lane_id)
            if lane is not None:
                return lane
        for lane in self.geometry.lanes:
            if lane.coordinate_space != line.coordinate_space:
                continue
            if lane.contains(p):
                return lane
        return None

    @staticmethod
    def _movement_output(lane) -> Tuple[Optional[str], str, Tuple[QualityFlag, ...]]:
        if lane is None or not lane.validated or not lane.polygon or \
                lane.movement == "unknown":
            return None, "unknown", (QualityFlag.NO_LANE_GEOMETRY,)
        return lane.lane_id, lane.movement, ()

    def _reject(self, line: CountingLine, obs: TrackObservation, kind: str) -> None:
        self.rejected_count += 1
        window_start = math.floor(obs.ts / self.window_s) * self.window_s
        # 丢弃事件不建立空 bucket；只在已有 bucket 上累计拒绝数
        for key, bucket in self._buckets.items():
            if key[0] == window_start and key[1] == line.approach_id:
                bucket.rejected += 1
                break

    def _record(self, ev: CrossingEvent) -> None:
        window_start = math.floor(ev.ts / self.window_s) * self.window_s
        key = (window_start, ev.approach_id, ev.lane_id or "", ev.movement)
        bucket = self._buckets.get(key)
        if bucket is None:
            bucket = _Bucket(window_start=window_start,
                             approach_id=ev.approach_id,
                             lane_id=ev.lane_id or None,
                             movement=ev.movement)
            self._buckets[key] = bucket
        bucket.count += 1
        bucket.tracks.add(ev.track_id)
        bucket.confidences.append(ev.confidence)
        bucket.flags.update(ev.flags)

    def _build_counts(self, keys: Iterable[Tuple]) -> List[MovementCount]:
        out: List[MovementCount] = []
        base = self.geometry.validity_for_flow(self.calibration)
        for key in sorted(keys, key=lambda k: (k[0], k[1], k[2] or "", k[3])):
            bucket = self._buckets.get(key)
            if bucket is None:
                continue
            status = base.status
            flags = set(base.flags) | set(bucket.flags)
            reasons: List[str] = []
            if base.reason:
                reasons.append(base.reason)
            if bucket.movement == "unknown":
                if status is MetricStatus.OK:
                    status = MetricStatus.DEGRADED
                flags.add(QualityFlag.NO_LANE_GEOMETRY)
                reasons.append("车道/转向不可用，仅进口道口径")
            mean_conf = (sum(bucket.confidences) / len(bucket.confidences)
                         if bucket.confidences else 0.0)
            if mean_conf < 0.5:
                if status is MetricStatus.OK:
                    status = MetricStatus.DEGRADED
                flags.add(QualityFlag.LOW_CONFIDENCE)
                reasons.append("平均置信度低于 0.5")
            confidence = mean_conf * (0.7 if status is MetricStatus.DEGRADED else 1.0)
            confidence = max(0.0, min(1.0, confidence))
            validity = Validity(
                status,
                reason="；".join(dict.fromkeys(reasons)) or None,
                confidence=confidence,
                flags=tuple(sorted(flags, key=lambda f: f.value)),
            )
            out.append(MovementCount(
                window_start=bucket.window_start,
                window_end=bucket.window_start + self.window_s,
                approach_id=bucket.approach_id,
                lane_id=bucket.lane_id,
                movement=bucket.movement,
                count=bucket.count,
                valid_track_count=len(bucket.tracks),
                rejected_count=bucket.rejected,
                validity=validity,
            ))
        return out

    def _expire_tracks(self, now_ts: float) -> None:
        stale = [tid for tid, st in self._tracks.items()
                 if now_ts - st.last_ts > self.track_retention_s]
        for tid in stale:
            self._tracks.pop(tid, None)
