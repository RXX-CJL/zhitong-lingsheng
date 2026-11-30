# -*- coding: utf-8 -*-
"""单摄像头路口世界状态适配层。"""
from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping, Optional


def _point_dict(point: Any) -> Optional[Dict[str, float]]:
    if point is None:
        return None
    try:
        return {"x": float(point.x), "y": float(point.y)}
    except (AttributeError, TypeError, ValueError):
        try:
            return {"x": float(point[0]), "y": float(point[1])}
        except (TypeError, ValueError, IndexError):
            return None


def build_single_camera_world_state(
    *,
    source_type: Optional[str],
    camera_id: Optional[str],
    frame_id: Optional[int],
    ts: Optional[float],
    time_source: str = "unknown",
    observations: Iterable[Any] = (),
    calibration: Any = None,
    traffic: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """包装既有观测；不做跨相机关联，也不伪造未知的不确定性。"""
    camera_key = str(camera_id) if camera_id is not None else None
    calibrated = bool(calibration is not None and getattr(calibration, "calibrated", False))
    clock = str(time_source or "unknown")
    if clock not in {"media", "capture", "arrival", "simulation", "unknown"}:
        clock = "unknown"

    road_users = []
    for obs in observations or ():
        local_id = getattr(obs, "track_id", None)
        obs_camera = getattr(obs, "camera_id", None) or camera_key
        scoped_key = f"{obs_camera}:track:{local_id}" if obs_camera is not None and local_id is not None else None
        position = _point_dict(getattr(obs, "ground_xy", None)) if calibrated else None
        image_position = _point_dict(getattr(obs, "image_xy", None))
        flags = [str(getattr(flag, "value", flag)) for flag in (getattr(obs, "flags", ()) or ())]
        if position is None:
            flags.append("POSITION_UNAVAILABLE")
        flags.append("UNCERTAINTY_NOT_CALIBRATED")
        road_users.append({
            "track_key": scoped_key,
            "local_track_id": local_id,
            "class": str(getattr(obs, "class_name", "unknown") or "unknown"),
            "status": "tracked",
            "position": position,
            "image_position": image_position,
            "speed_mps": None if getattr(obs, "speed_mps", None) is None else float(obs.speed_mps),
            "heading_rad": None,
            "position_uncertainty_m": None,
            "detection_confidence": float(getattr(obs, "confidence", 0.0) or 0.0),
            "localization_confidence": None,  # 尚无逐目标定位置信度模型；相机标定置信度单独放在 camera 上
            "last_observed_ts": None if getattr(obs, "ts", None) is None else float(obs.ts),
            "observed_by": [{
                "camera_id": obs_camera,
                "local_track_id": local_id,
                "frame_id": getattr(obs, "frame_id", frame_id),
                "ts": getattr(obs, "ts", ts),
            }],
            "quality_flags": list(dict.fromkeys(flags)),
        })

    if calibrated:
        coordinate_frame = {
            "id": "camera_ground_local", "unit": "m", "scope": "camera_local",
            "site_frame_id": None,
            "axis_semantics": "由当前相机标定定义；尚未注册到统一路口坐标",
        }
        quality_status = "degraded"
        quality_reason = "单摄像头局部地面坐标；尚未完成统一路口坐标注册、跨相机融合和经验误差标定"
    else:
        coordinate_frame = {
            "id": "image_pixel", "unit": "px", "scope": "camera_image",
            "site_frame_id": None,
            "axis_semantics": "图像像素坐标；不提供米制位置",
        }
        quality_status = "uncomputable"
        quality_reason = "缺少有效相机标定；只保留图像观测，不输出米制坐标"

    flags = [
        "SINGLE_CAMERA", "CROSS_CAMERA_FUSION_INACTIVE",
        "SITE_FRAME_NOT_CONFIGURED", "UNCERTAINTY_NOT_CALIBRATED",
        "SIGNAL_PHASE_UNMAPPED",
    ]
    if not calibrated:
        flags.append("UNCALIBRATED")
    if not road_users:
        flags.append("NO_TRACKED_VEHICLES")

    camera = {
        "camera_id": camera_key,
        "state": "observed" if frame_id is not None else "unknown",
        "time_source": clock,
        "frame_id": frame_id,
        "last_observed_ts": ts,
        "calibration_status": "ok" if calibrated else "uncalibrated",
        "calibration_method": getattr(calibration, "method", None) if calibration else None,
        "calibration_confidence": float(getattr(calibration, "confidence", 0.0) or 0.0) if calibrated else None,
    }
    return {
        "schema": "intersection_world_state",
        "schema_version": "1.0",
        "site_id": None,
        "run_id": None,
        "seq": frame_id,
        "timestamp_s": ts,
        "clock": clock,
        "source_type": source_type,
        "coordinate_frame": coordinate_frame,
        "fusion": {
            "mode": "single",
            "reason": "当前仅有单路摄像头观测；跨摄像头关联未启用",
            "fresh_camera_count": 1 if camera_key is not None else 0,
            "stale_camera_count": 0,
        },
        "cameras": [camera] if camera_key is not None else [],
        "road_users": road_users,
        "signals": {
            "status": "not_mapped",
            "reason": "尚未建立信号灯 ROI 到进口道/相位组的映射",
            "items": [],
        },
        "traffic": dict(traffic or {}),
        "quality": {"status": quality_status, "reason": quality_reason, "flags": flags},
    }
