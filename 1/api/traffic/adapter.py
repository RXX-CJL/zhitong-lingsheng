# -*- coding: utf-8 -*-
"""把现有 `realtime_detector` / `scene_annotation` 的输出适配到新契约。

约束：
  - 不修改现有主流程；只做纯转换。
  - 没有标定就不伪造米制：`ground_xy=None`、`speed_mps=None`。
  - 车道线是人工标定的两段折线；转向不可靠时 movement 保持 unknown。
"""
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .contracts import (
    CameraCalibration,
    CountingLine,
    IntersectionGeometry,
    Lane,
    Point2D,
    QualityFlag,
    TrackObservation,
)
from .flow_counter import FlowCounter
from .geometry import project_homography


def _flatten_h(H) -> Optional[Tuple[float, ...]]:
    try:
        import numpy as np
        arr = np.asarray(H, dtype=float).reshape(-1)
        if arr.size != 9 or not np.all(np.isfinite(arr)):
            return None
        return tuple(float(v) for v in arr)
    except Exception:
        return None


def calibration_from_scene(scene: Mapping, camera_id: str = "scene"
                           ) -> CameraCalibration:
    scene = dict(scene or {})
    width = int(scene.get("frame_width") or 1280)
    height = int(scene.get("frame_height") or 720)

    ground_points = scene.get("ground_points")
    if ground_points:
        try:
            from speed_calibration import homography_from_ground_points
            result = homography_from_ground_points(ground_points, width, height)
            H = _flatten_h(result.get("Hinv")) if result else None
            if H is not None:
                rms = result.get("rms_m")
                confidence = (0.9 if rms is None
                              else max(0.3, min(0.95, 1.0 - float(rms) / 10.0)))
                return CameraCalibration(
                    camera_id=camera_id, frame_width=width, frame_height=height,
                    method="ground_points", homography_px_to_ground=H,
                    rms_m=(None if rms is None else float(rms)),
                    calibrated=True, confidence=confidence,
                    note=result.get("warning"),
                )
        except Exception:
            pass

    if scene.get("camera_height_m") is not None and \
            scene.get("camera_pitch_deg") is not None:
        try:
            from speed_calibration import ground_plane_homography
            result = ground_plane_homography(
                cam_height_m=float(scene["camera_height_m"]),
                pitch_deg=float(scene["camera_pitch_deg"]),
                fov_deg=float(scene.get("fov_deg") or 90.0),
                frame_w=width, frame_h=height,
                yaw_deg=float(scene.get("camera_yaw_deg") or 0.0),
                cam_world_x=float(scene.get("camera_world_x") or 0.0),
                cam_world_y=float(scene.get("camera_world_y") or 0.0),
            )
            H = _flatten_h(result.get("Hinv")) if result else None
            if H is not None:
                return CameraCalibration(
                    camera_id=camera_id, frame_width=width, frame_height=height,
                    method="camera_params", homography_px_to_ground=H,
                    calibrated=True, confidence=0.7,
                    note=result.get("note"),
                )
        except Exception:
            pass

    return CameraCalibration.uncalibrated(camera_id, width, height)


def _x_at_y(a: Point2D, b: Point2D, y: float) -> Optional[float]:
    if abs(b.y - a.y) <= 1e-9:
        return a.x if abs(a.y - y) <= 1e-9 else None
    t = (y - a.y) / (b.y - a.y)
    if -1e-9 <= t <= 1.0 + 1e-9:
        return a.x + t * (b.x - a.x)
    return None


def geometry_from_scene(scene: Mapping,
                        intersection_id: str = "scene") -> IntersectionGeometry:
    scene = dict(scene or {})
    width = int(scene.get("frame_width") or 1280)
    lane_lines = scene.get("lane_lines") or []
    stop_y = scene.get("stop_line_y")

    segments: List[Tuple[Point2D, Point2D]] = []
    for seg in lane_lines:
        if not seg or len(seg) < 2:
            continue
        try:
            segments.append((Point2D(float(seg[0][0]), float(seg[0][1])),
                             Point2D(float(seg[1][0]), float(seg[1][1]))))
        except (TypeError, ValueError, IndexError):
            continue
    segments.sort(key=lambda s: _x_at_y(s[0], s[1], max(s[0].y, s[1].y)) or 0.0)

    lanes: List[Lane] = []
    for i in range(len(segments) - 1):
        a1, b1 = segments[i]
        a2, b2 = segments[i + 1]
        bottom1, top1 = (a1, b1) if a1.y >= b1.y else (b1, a1)
        bottom2, top2 = (a2, b2) if a2.y >= b2.y else (b2, a2)
        polygon = (bottom1, top1, top2, bottom2)
        lanes.append(Lane(
            lane_id=f"scene_lane_{i + 1}",
            approach_id="scene",
            movement="unknown",
            polygon=polygon,
            validated=True,
            coordinate_space="image",
        ))

    counting_lines: List[CountingLine] = []
    if stop_y is not None:
        y = float(stop_y)
        if segments:
            xs = [x for x in (_x_at_y(a, b, y) for a, b in segments)
                  if x is not None]
            x1, x2 = (min(xs), max(xs)) if xs else (0.0, float(width))
        else:
            x1, x2 = 0.0, float(width)
        counting_lines.append(CountingLine(
            line_id="scene_stop_line",
            approach_id="scene",
            a=Point2D(x1, y),
            b=Point2D(x2, y),
            coordinate_space="image",
        ))

    return IntersectionGeometry(
        intersection_id=intersection_id,
        lanes=tuple(lanes),
        counting_lines=tuple(counting_lines),
        validated=True,
    )


def _make_speed_calibrator(scene: Optional[Mapping], calibrated: bool):
    """每批观测只建一次 SpeedCalibrator，避免逐车重复初始化。"""
    if not calibrated or not scene:
        return None
    try:
        from speed_calibration import SpeedCalibrator
        calibrator = SpeedCalibrator(scene=dict(scene))
        return calibrator if calibrator.calibrated else None
    except Exception:
        return None


def _speed_mps_from_vehicle(vehicle: Mapping, calibrator,
                            calibrated: bool, bbox: Sequence[float]
                            ) -> Optional[float]:
    px_speed = vehicle.get("speed")
    if px_speed is None or not calibrated or calibrator is None:
        return None
    try:
        kmh = calibrator.px_speed_to_kmh(float(px_speed), float(bbox[3]))
        if not math.isfinite(kmh) or kmh < 0:
            return None
        return kmh / 3.6
    except Exception:
        return None


def observations_from_tracked_vehicles(
    tracked_vehicles: Iterable,
    calibration: Optional[CameraCalibration] = None,
    frame_id: int = 0,
    ts: Optional[float] = None,
    scene: Optional[Mapping] = None,
    camera_id: Optional[str] = None,
) -> List[TrackObservation]:
    if isinstance(tracked_vehicles, Mapping):
        vehicles = list(tracked_vehicles.values())
    else:
        vehicles = list(tracked_vehicles or [])

    cal_ok = bool(calibration is not None and calibration.calibrated)
    speed_calibrator = _make_speed_calibrator(scene, cal_ok)
    out: List[TrackObservation] = []
    for vehicle in vehicles:
        bbox = vehicle.get("bbox") or []
        if len(bbox) < 4:
            continue
        try:
            x1, y1, x2, y2 = (float(bbox[0]), float(bbox[1]),
                              float(bbox[2]), float(bbox[3]))
        except (TypeError, ValueError):
            continue
        image_xy = Point2D((x1 + x2) / 2.0, y2)
        ground_xy = (project_homography(
            calibration.homography_px_to_ground, image_xy.x, image_xy.y)
            if cal_ok else None)

        history = vehicle.get("history") or []
        obs_ts = ts
        if obs_ts is None and history:
            try:
                obs_ts = float(history[-1].get("timestamp"))
            except (TypeError, ValueError, AttributeError):
                obs_ts = None
        if obs_ts is None:
            obs_ts = 0.0

        confidence = vehicle.get("confidence", 0.0)
        try:
            confidence = max(0.0, min(1.0, float(confidence)))
        except (TypeError, ValueError):
            confidence = 0.0

        flags = ()
        if ground_xy is None:
            flags = (QualityFlag.UNCALIBRATED,)

        out.append(TrackObservation(
            track_id=vehicle.get("track_id", vehicle.get("id")),
            ts=float(obs_ts),
            frame_id=int(frame_id),
            class_name=str(vehicle.get("class_name") or "unknown"),
            bbox=(x1, y1, x2, y2),
            confidence=confidence,
            ground_xy=ground_xy,
            image_xy=image_xy,
            ground_confidence=(calibration.confidence if ground_xy is not None else 0.0),
            speed_mps=_speed_mps_from_vehicle(vehicle, speed_calibrator,
                                              cal_ok, bbox),
            camera_id=camera_id,
            flags=flags,
        ))
    return out


def flow_counter_for_scene(scene: Mapping, camera_id: str = "scene",
                           window_s: float = 60.0) -> FlowCounter:
    geometry = geometry_from_scene(scene)
    calibration = calibration_from_scene(scene, camera_id=camera_id)
    return FlowCounter(geometry, calibration, window_s=window_s)
