# -*- coding: utf-8 -*-
"""将实时 detector 的当前轨迹转成可追溯的交通状态快照。"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Mapping, Optional

from .adapter import calibration_from_scene, flow_counter_for_scene, observations_from_tracked_vehicles
from .contracts import MetricStatus
from .queue import QueueEstimator
from .world_state import build_single_camera_world_state

class LiveTrafficState:
    """单相机实时交通指标聚合器；缺几何时显式降级或不可计算。"""

    def __init__(self, window_s: float = 60.0) -> None:
        if window_s <= 0:
            raise ValueError("window_s 必须大于 0")
        self.window_s = float(window_s)
        self._signature: Optional[str] = None
        self._counter = None
        self._queue = None
        self._scene = {}
        self._calibration = None
        self._last = None

    def ingest(self, tracked_vehicles, scene: Optional[Mapping], source_type: str,
               camera_id: str, frame_id: int, ts: float,
               time_source: str = "media") -> dict:
        scene_data = dict(scene or {})
        signature = hashlib.sha256(json.dumps(            scene_data, sort_keys=True, ensure_ascii=False, default=str
        ).encode("utf-8")).hexdigest()
        if signature != self._signature or camera_id != getattr(self, "_camera_id", None):
            self._scene = scene_data
            self._camera_id = str(camera_id)
            self._signature = signature
            self._calibration = calibration_from_scene(scene_data, camera_id=self._camera_id)
            self._counter = flow_counter_for_scene(
                scene_data, camera_id=self._camera_id, window_s=self.window_s
            )
            self._queue = QueueEstimator(
                self._counter.geometry, self._calibration
            )

        observations = observations_from_tracked_vehicles(
            tracked_vehicles or {}, calibration=self._calibration,
            frame_id=frame_id, ts=ts, scene=self._scene,
            camera_id=self._camera_id,
        )
        self._counter.ingest(observations)
        # 实时快照保留最近两个窗口，以支持窗口切换时的完整显示并限制内存增长。
        self._counter.prune_before(float(ts) - 2.0 * self.window_s)
        self._queue.ingest(observations)
        self._last = {
            "source_type": str(source_type),
            "camera_id": self._camera_id,
            "frame_id": int(frame_id),
            "ts": float(ts),
            "time_source": str(time_source or "unknown"),
            "tracked_vehicle_count": len(tracked_vehicles or {}),
            "observations": observations,
        }
        return self.snapshot(ts)
    def snapshot(self, ts: Optional[float] = None) -> dict:
        observed_at = datetime.now(timezone.utc).isoformat()
        if self._last is None:
            traffic = {
                "schema_version": "1.0", "source_type": None,
                "camera_id": None, "observed_at": observed_at,
                "frame_id": None, "tracked_vehicle_count": 0,
                "flow_status": MetricStatus.UNCOMPUTABLE.value,
                "reason": "尚无实时检测轨迹",
                "flow_counts": [], "queue_metrics": [], "stop_time_metrics": [],
            }
            traffic["world_state"] = build_single_camera_world_state(
                source_type=None, camera_id=None, frame_id=None, ts=None,
                time_source="unknown", observations=(), calibration=None, traffic=traffic,
            )
            return traffic

        sample_ts = float(ts if ts is not None else self._last["ts"])
        active_window_start = (sample_ts // self.window_s) * self.window_s
        flow_counts = [item.to_dict() for item in self._counter.snapshot()
                       if item.window_start == active_window_start]
        queue_metrics = [item.to_dict() for item in self._queue.sample(sample_ts)]
        stop_time_metrics = [item.to_dict() for item in self._queue.stop_time_metrics(
            sample_ts, window_s=self.window_s
        )]
        if not self._counter.geometry.counting_lines:
            flow_status = MetricStatus.UNCOMPUTABLE.value
            reason = "未标注停止线，流量不可计算"
        elif not flow_counts:
            flow_status = MetricStatus.DEGRADED.value
            reason = "已接入检测轨迹，当前窗口尚无计数线穿越"
        else:
            flow_status = (MetricStatus.DEGRADED.value
                           if any(row["validity"]["status"] != MetricStatus.OK.value
                                  for row in flow_counts)
                           else MetricStatus.OK.value)
            reason = next((row["validity"]["reason"] for row in flow_counts
                           if row["validity"]["reason"]), None)

        traffic = {
            "schema_version": "1.0",
            "source_type": self._last["source_type"],
            "camera_id": self._last["camera_id"],
            "observed_at": observed_at,
            "window_s": self.window_s,
            "frame_id": self._last["frame_id"],
            "ts": self._last["ts"],
            "tracked_vehicle_count": self._last["tracked_vehicle_count"],
            "flow_status": flow_status,
            "reason": reason,
            "flow_counts": flow_counts,
            "queue_metrics": queue_metrics,
            "stop_time_metrics": stop_time_metrics,
        }
        traffic["world_state"] = build_single_camera_world_state(
            source_type=self._last["source_type"],
            camera_id=self._last["camera_id"],
            frame_id=self._last["frame_id"],
            ts=self._last["ts"],
            time_source=self._last["time_source"],
            observations=self._last["observations"],
            calibration=self._calibration,
            traffic={
                "window_s": self.window_s,
                "flow_status": flow_status,
                "flow_counts": flow_counts,
                "queue_metrics": queue_metrics,
                "stop_time_metrics": stop_time_metrics,
            },
        )
        return traffic