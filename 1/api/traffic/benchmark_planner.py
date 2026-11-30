# -*- coding: utf-8 -*-
"""CARLA 感知 benchmark -> 流量计数 -> Webster 配时建议。

这是 CARLA 主线第二阶段的数据桥接层，不是信号灯控制器：

    run.json + perception.jsonl            （唯一允许的计划输入）
        └─► TrackObservation               bbox 底边中点 = 车辆接触点
             └─► FlowCounter                复用现有去重/轨迹接力/计数线逻辑
                  └─► MovementCount / CrossingEvent
                       └─► 每进口流量（vph）
                            └─► WebsterInputs -> compute_webster
                                 └─► signal_plan.json

硬边界：

1. **ground_truth.jsonl 不参与规划**。本模块只打开 run.json、
   perception.jsonl 和可选的 evaluation.json；evaluation 里的
   precision/recall/F1 仅作质量上下文，不能当计划输入，更不是
   “已校准的真实误差率”。
2. **没有显式几何就不算**。没有 CountingLine -> ``geometry_required``，
   返回可编辑模板；不默认画计数线、不假设车道。
3. **没有可靠数据就拒绝**。缺有效车道数、缺饱和流率、观测窗口为空、
   Webster 过饱和/无解时，``plan=null`` 并给出原因。
4. **短窗口只出试算**。默认最低有效观测窗口 300 秒；更短时仍可出
   方案，但整体标 ``degraded``/``trial``，不能把 15 秒外推成小时级结论。
5. **不控制真实信号机**。Webster 是静态设计方法，本阶段只出建议。
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .contracts import (
    CameraCalibration,
    CountingLine,
    IntersectionGeometry,
    Lane,
    MetricStatus,
    MovementCount,
    Point2D,
    QualityFlag,
    TrackObservation,
    Validity,
)
from .flow_counter import CrossingEvent, FlowCounter
from .geometry import project_homography
from .webster import WebsterInputs, WebsterPhaseInput, compute_webster

PLANNER_SCHEMA_VERSION = "1.0"
DEFAULT_MIN_OBSERVATION_S = 300.0
DEFAULT_SATURATION_VPHPL = 1800.0

#: 规划器允许读取的文件。ground_truth.jsonl 永远不在其中。
PLANNER_INPUT_FILES = ("run.json", "perception.jsonl")
PLANNER_OPTIONAL_FILES = ("evaluation.json",)
FORBIDDEN_INPUT_FILES = ("ground_truth.jsonl",)

DEFAULT_WEBSTER_PARAMETERS: Dict[str, float] = {
    "startup_lost_s": 2.0,
    "yellow_s": 3.0,
    "all_red_s": 1.0,
    "cycle_min_s": 40.0,
    "cycle_max_s": 120.0,
    "min_green_s": 8.0,
    "max_green_s": 60.0,
}


class PlannerConfigError(ValueError):
    """几何/相位/参数配置错误。``status`` 供上层决定输出哪种降级。"""

    def __init__(self, message: str, status: str = "uncomputable") -> None:
        super().__init__(message)
        self.status = status


@dataclass(frozen=True)
class ParsedGeometry:
    """显式几何配置解析结果。"""

    config: Mapping[str, Any]
    intersection_id: str
    geometry: IntersectionGeometry
    calibration: CameraCalibration
    coordinate_space: str
    phases: Tuple[Mapping[str, Any], ...]
    saturation_flow_vphpl: Optional[float]
    saturation_source: Optional[str]
    webster_parameters: Mapping[str, float]
    sha256: str
    warnings: Tuple[str, ...] = ()


# --------------------------------------------------------------------------- #
# 通用小工具
# --------------------------------------------------------------------------- #
def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), default=str)


def _sha256_json(obj: Any) -> str:
    return hashlib.sha256(_canonical_json(obj).encode("utf-8")).hexdigest()


def _finite_float(value: Any) -> Optional[float]:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def _as_int(value: Any) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def _point(value: Any, label: str) -> Point2D:
    if isinstance(value, Point2D):
        return value
    if isinstance(value, Mapping):
        x = _finite_float(value.get("x"))
        y = _finite_float(value.get("y"))
        if x is not None and y is not None:
            return Point2D(x, y)
    if isinstance(value, (list, tuple)) and len(value) == 2:
        x = _finite_float(value[0])
        y = _finite_float(value[1])
        if x is not None and y is not None:
            return Point2D(x, y)
    raise PlannerConfigError(f"{label} 不是有效点（需要 x/y 数值）")


def _assert_not_ground_truth(path: str) -> None:
    if os.path.basename(str(path)).lower() in FORBIDDEN_INPUT_FILES:
        raise RuntimeError("ground_truth.jsonl 不得作为配时规划输入")


def _read_json(path: str) -> Any:
    _assert_not_ground_truth(path)
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _read_jsonl(path: str) -> List[Dict[str, Any]]:
    _assert_not_ground_truth(path)
    records: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                item = json.loads(text)
            except json.JSONDecodeError:
                continue
            if isinstance(item, dict):
                records.append(item)
    return records


# --------------------------------------------------------------------------- #
# 几何配置
# --------------------------------------------------------------------------- #
def _parse_calibration(config: Mapping[str, Any], frame_w: int, frame_h: int,
                       warnings: List[str]) -> CameraCalibration:
    raw = config.get("calibration")
    cal: Mapping[str, Any] = raw if isinstance(raw, Mapping) else {}
    # 允许把标定字段直接写在几何配置顶层。
    merged: Dict[str, Any] = dict(config)
    merged.update(cal)
    merged["frame_width"] = int(merged.get("frame_width") or frame_w)
    merged["frame_height"] = int(merged.get("frame_height") or frame_h)

    homography = merged.get("homography_px_to_ground")
    if homography is not None:
        try:
            values = [float(v) for v in homography]
        except (TypeError, ValueError):
            raise PlannerConfigError("homography_px_to_ground 必须是 9 个数值")
        if len(values) != 9 or any(not math.isfinite(v) for v in values):
            raise PlannerConfigError("homography_px_to_ground 必须是 9 个有限数值")
        confidence = _finite_float(merged.get("confidence"))
        return CameraCalibration(
            camera_id=str(merged.get("camera_id") or "planner"),
            frame_width=int(merged["frame_width"]),
            frame_height=int(merged["frame_height"]),
            method=str(merged.get("method") or "explicit_homography"),
            homography_px_to_ground=tuple(values),
            rms_m=_finite_float(merged.get("rms_m")),
            calibrated=True,
            confidence=_clamp01(confidence if confidence is not None else 0.8),
            note=merged.get("note"),
        )

    has_ground_points = bool(merged.get("ground_points"))
    has_camera_geom = all(merged.get(k) is not None for k in
                          ("camera_height_m", "camera_pitch_deg", "fov_deg"))
    if has_ground_points or has_camera_geom:
        try:
            from .adapter import calibration_from_scene
            parsed = calibration_from_scene(merged, camera_id="planner")
            if parsed.calibrated:
                return parsed
            warnings.append(
                "相机标定参数无法构造有效投影（ground_points/相机参数不完整），"
                "已按未标定处理")
        except Exception as exc:  # noqa: BLE001 - 标定失败必须显式留痕
            warnings.append(
                f"相机标定求解失败（{type(exc).__name__}: {exc}），已按未标定处理")

    confidence = _finite_float(merged.get("confidence"))
    return CameraCalibration.uncalibrated(
        camera_id=str(merged.get("camera_id") or "planner"),
        frame_width=int(merged["frame_width"]),
        frame_height=int(merged["frame_height"]),
        note=(str(merged.get("note")) if merged.get("note")
              else "未提供可用标定；图像空间计数可用，米制指标不可用"),
    )


def _parse_phases(config: Mapping[str, Any]) -> Tuple[Mapping[str, Any], ...]:
    raw = config.get("phases") or []
    if not isinstance(raw, (list, tuple)):
        raise PlannerConfigError("phases 必须是数组")
    out: List[Mapping[str, Any]] = []
    seen = set()
    for index, item in enumerate(raw):
        if not isinstance(item, Mapping):
            raise PlannerConfigError(f"phases[{index}] 必须是对象")
        phase_id = str(item.get("phase_id") or "").strip()
        if not phase_id:
            raise PlannerConfigError(f"phases[{index}] 缺 phase_id")
        if phase_id in seen:
            raise PlannerConfigError(f"phase_id 重复: {phase_id}")
        seen.add(phase_id)
        approach_ids = item.get("approach_ids")
        if not isinstance(approach_ids, (list, tuple)) or not approach_ids:
            raise PlannerConfigError(
                f"相位 {phase_id} 的 approach_ids 必须是非空数组")
        normalized = dict(item)
        normalized["phase_id"] = phase_id
        normalized["approach_ids"] = [str(a) for a in approach_ids]
        out.append(normalized)
    return tuple(out)


def parse_geometry_config(config: Mapping[str, Any]) -> ParsedGeometry:
    """解析显式路口几何配置。

    不清空、不补线：``counting_lines=[]`` 会原样保留，由上层返回
    ``geometry_required``。格式见 :func:`geometry_template`。
    """
    if not isinstance(config, Mapping):
        raise PlannerConfigError("几何配置必须是 JSON 对象")

    warnings: List[str] = []
    frame_w = _as_int(config.get("frame_width")) or 1280
    frame_h = _as_int(config.get("frame_height")) or 720
    default_space = str(config.get("coordinate_space") or "image")
    if default_space not in ("ground", "image"):
        raise PlannerConfigError(f"非法 coordinate_space: {default_space}")

    raw_lines = config.get("counting_lines") or []
    if not isinstance(raw_lines, (list, tuple)):
        raise PlannerConfigError("counting_lines 必须是数组")
    lines: List[CountingLine] = []
    line_ids = set()
    for index, item in enumerate(raw_lines):
        if not isinstance(item, Mapping):
            raise PlannerConfigError(f"counting_lines[{index}] 必须是对象")
        line_id = str(item.get("line_id") or "").strip()
        approach_id = str(item.get("approach_id") or "").strip()
        if not line_id or not approach_id:
            raise PlannerConfigError(
                f"counting_lines[{index}] 缺 line_id/approach_id")
        if line_id in line_ids:
            raise PlannerConfigError(f"计数线 line_id 重复: {line_id}")
        line_ids.add(line_id)
        space = str(item.get("coordinate_space") or default_space)
        try:
            lines.append(CountingLine(
                line_id=line_id,
                approach_id=approach_id,
                a=_point(item.get("a"), f"计数线 {line_id}.a"),
                b=_point(item.get("b"), f"计数线 {line_id}.b"),
                lane_id=(str(item["lane_id"]) if item.get("lane_id") else None),
                allowed_direction=item.get("allowed_direction"),
                coordinate_space=space,
            ))
        except ValueError as exc:
            raise PlannerConfigError(f"计数线 {line_id} 非法: {exc}")

    raw_lanes = config.get("lanes") or []
    if not isinstance(raw_lanes, (list, tuple)):
        raise PlannerConfigError("lanes 必须是数组")
    lanes: List[Lane] = []
    lane_ids = set()
    for index, item in enumerate(raw_lanes):
        if not isinstance(item, Mapping):
            raise PlannerConfigError(f"lanes[{index}] 必须是对象")
        lane_id = str(item.get("lane_id") or "").strip()
        approach_id = str(item.get("approach_id") or "").strip()
        if not lane_id or not approach_id:
            raise PlannerConfigError(f"lanes[{index}] 缺 lane_id/approach_id")
        if lane_id in lane_ids:
            raise PlannerConfigError(f"车道 lane_id 重复: {lane_id}")
        lane_ids.add(lane_id)
        raw_polygon = item.get("polygon") or []
        if not isinstance(raw_polygon, (list, tuple)):
            raise PlannerConfigError(f"车道 {lane_id}.polygon 必须是数组")
        polygon = tuple(
            _point(p, f"车道 {lane_id}.polygon[{i}]")
            for i, p in enumerate(raw_polygon)
        )
        if len(polygon) and len(polygon) < 3:
            raise PlannerConfigError(f"车道 {lane_id}.polygon 少于 3 个点")
        validated = bool(item.get("validated", False))
        if validated and len(polygon) < 3:
            warnings.append(f"车道 {lane_id} 标记 validated=true 但无有效多边形，按未验证处理")
            validated = False
        space = str(item.get("coordinate_space") or default_space)
        try:
            lanes.append(Lane(
                lane_id=lane_id,
                approach_id=approach_id,
                movement=str(item.get("movement") or "unknown"),
                polygon=polygon,
                centerline=tuple(
                    _point(p, f"车道 {lane_id}.centerline[{i}]")
                    for i, p in enumerate(item.get("centerline") or [])
                ),
                width_m=_finite_float(item.get("width_m")),
                validated=validated,
                coordinate_space=space,
            ))
        except ValueError as exc:
            raise PlannerConfigError(f"车道 {lane_id} 非法: {exc}")

    raw_zones = config.get("queue_zones") or {}
    if not isinstance(raw_zones, Mapping):
        raise PlannerConfigError("queue_zones 必须是对象")
    queue_zones: Dict[str, Tuple[Point2D, ...]] = {}
    for key, value in raw_zones.items():
        if not isinstance(value, (list, tuple)):
            raise PlannerConfigError(f"queue_zones.{key} 必须是点数组")
        queue_zones[str(key)] = tuple(
            _point(p, f"queue_zones.{key}[{i}]") for i, p in enumerate(value)
        )

    intersection_id = str(config.get("intersection_id") or "").strip()
    if not intersection_id:
        intersection_id = "unnamed_intersection"
        warnings.append("几何配置缺 intersection_id，已使用 unnamed_intersection")

    geometry = IntersectionGeometry(
        intersection_id=intersection_id,
        lanes=tuple(lanes),
        counting_lines=tuple(lines),
        queue_zones=queue_zones,
        validated=bool(config.get("validated", True)),
    )
    calibration = _parse_calibration(config, frame_w, frame_h, warnings)
    phases = _parse_phases(config)

    saturation = _finite_float(config.get("saturation_flow_vphpl"))
    if saturation is not None and saturation <= 0:
        raise PlannerConfigError("saturation_flow_vphpl 必须大于 0")
    saturation_source = (str(config.get("saturation_source"))
                         if config.get("saturation_source") else None)

    webster_params = dict(DEFAULT_WEBSTER_PARAMETERS)
    raw_params = config.get("webster_parameters") or {}
    if not isinstance(raw_params, Mapping):
        raise PlannerConfigError("webster_parameters 必须是对象")
    for key in DEFAULT_WEBSTER_PARAMETERS:
        if key in raw_params and raw_params[key] is not None:
            value = _finite_float(raw_params[key])
            if value is None:
                raise PlannerConfigError(f"webster_parameters.{key} 必须是数值")
            webster_params[key] = value

    return ParsedGeometry(
        config=dict(config),
        intersection_id=intersection_id,
        geometry=geometry,
        calibration=calibration,
        coordinate_space=default_space,
        phases=phases,
        saturation_flow_vphpl=saturation,
        saturation_source=saturation_source,
        webster_parameters=webster_params,
        sha256=_sha256_json(config),
        warnings=tuple(warnings),
    )


def geometry_template() -> Dict[str, Any]:
    """可编辑的几何模板。空计数线 = 未标注，规划器不会自动画线。"""
    return {
        "_comment": (
            "复制本文件并逐项填写。说明："
            "① counting_lines 为空时规划器返回 geometry_required，不会默认画线；"
            "② 图像空间图像素坐标，ground 空间填米制坐标；"
            "③ 想从像素投到地面，在 calibration 里填 homography_px_to_ground（9 个数）"
            "或 ground_points（>=4 个 {u,v,x,y}）；不填则只能做图像空间计数；"
            "④ phases 为空时规划器会按“每个进口一个相位”试算，并标记 degraded；"
            "⑤ saturation_flow_vphpl 必须来自可追溯的人工参数；"
            "留空则拒绝生成 Webster 方案，除非显式确认使用默认参考值。"
        ),
        "schema_version": "planner-geometry/1.0",
        "intersection_id": "",
        "frame_width": 1280,
        "frame_height": 720,
        "coordinate_space": "image",
        "calibration": {
            "method": "none",
            "homography_px_to_ground": None,
            "ground_points": [],
            "camera_height_m": None,
            "camera_pitch_deg": None,
            "fov_deg": None,
            "confidence": 0.0,
        },
        "counting_lines": [],
        "lanes": [],
        "queue_zones": {},
        "phases": [],
        "saturation_flow_vphpl": None,
        "saturation_source": None,
        "webster_parameters": dict(DEFAULT_WEBSTER_PARAMETERS),
        "_line_example": {
            "line_id": "north_in",
            "approach_id": "north",
            "a": {"x": 0.0, "y": 300.0},
            "b": {"x": 1280.0, "y": 300.0},
            "allowed_direction": None,
            "coordinate_space": "image",
        },
        "_lane_example": {
            "lane_id": "north_through_1",
            "approach_id": "north",
            "movement": "through",
            "polygon": [{"x": 0.0, "y": 0.0}, {"x": 640.0, "y": 0.0},
                        {"x": 640.0, "y": 360.0}, {"x": 0.0, "y": 360.0}],
            "validated": True,
            "coordinate_space": "image",
        },
        "_phase_example": {
            "phase_id": "P_north_south",
            "approach_ids": ["north", "south"],
            "movements": ["through"],
            "lanes": 2,
            "saturation_flow_vphpl": 1800.0,
            "saturation_source": "人工标定/现场实测",
        },
    }


# --------------------------------------------------------------------------- #
# 读取 benchmark run
# --------------------------------------------------------------------------- #
def load_run_metadata(run_dir: str) -> Dict[str, Any]:
    path = os.path.join(run_dir, "run.json")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"run.json 不存在: {path}")
    data = _read_json(path)
    if not isinstance(data, dict):
        raise ValueError(f"run.json 不是 JSON 对象: {path}")
    return data


def load_perception_records(run_dir: str) -> List[Dict[str, Any]]:
    path = os.path.join(run_dir, "perception.jsonl")
    if not os.path.isfile(path):
        return []
    return _read_jsonl(path)


def load_evaluation_context(run_dir: str) -> Dict[str, Any]:
    """只读 evaluation.json 作为独立质量上下文，绝不参与计划输入。"""
    path = os.path.join(run_dir, "evaluation.json")
    if not os.path.isfile(path):
        return {
            "status": "not_available",
            "reason": "evaluation.json 不存在",
            "summary": None,
            "note": "感知质量上下文未提供；计划输入仍只来自 perception.jsonl",
        }
    try:
        data = _read_json(path)
    except Exception as exc:  # noqa: BLE001 - 评测不可读要显式报告
        return {
            "status": "unreadable",
            "reason": f"{type(exc).__name__}: {exc}",
            "summary": None,
            "note": "evaluation.json 不可读；不影响计划输入",
        }
    if not isinstance(data, dict):
        return {
            "status": "unreadable",
            "reason": "evaluation.json 不是 JSON 对象",
            "summary": None,
            "note": "evaluation.json 不可读；不影响计划输入",
        }
    status = str(data.get("status") or "unknown")
    summary = data.get("summary")
    return {
        "status": status,
        "reason": data.get("reason"),
        "summary": summary if summary else None,
        "alignment": data.get("alignment"),
        "limitations": data.get("limitations"),
        "note": (
            "仅作感知质量参考：ground truth 只用于 evaluation.json 的对照评测，"
            "未参与流量计数、饱和流率或 Webster 计算；F1 也不是已校准的真实误差率"
        ),
    }


def extract_signal_group_metadata(scene: Any) -> Optional[Dict[str, Any]]:
    """保存工坊场景里的信号分组元数据，不应用到 CARLA。"""
    if scene is None:
        return None
    if isinstance(scene, str):
        try:
            scene = _read_json(scene)
        except Exception:  # noqa: BLE001 - 元数据读取失败不应阻断规划
            return {
                "source": "scene_config",
                "groups": [],
                "applied": False,
                "note": "场景配置不可读；仅保存失败，未控制 CARLA 信号灯",
            }
    if not isinstance(scene, Mapping):
        return None
    lights = scene.get("traffic_lights") or []
    if isinstance(lights, Mapping):
        lights = lights.get("groups") or lights.get("items") or []
    groups: List[Dict[str, Any]] = []
    for item in lights if isinstance(lights, (list, tuple)) else []:
        if not isinstance(item, Mapping):
            continue
        actor_ids_raw = item.get("group_actor_ids") or item.get("actor_ids") or []
        actor_ids = []
        for value in actor_ids_raw if isinstance(actor_ids_raw, (list, tuple)) else []:
            parsed = _as_int(value)
            if parsed is not None:
                actor_ids.append(parsed)
        durations = item.get("durations") or item.get("custom_timing") or {}
        groups.append({
            "group_id": str(item.get("group_id") or item.get("id") or ""),
            "actor_ids": actor_ids,
            "durations": dict(durations) if isinstance(durations, Mapping) else {},
        })
    return {
        "source": "scene_config",
        "groups": groups,
        "applied": False,
        "note": ("仅保存工坊信号分组元数据；本轮未写入 CARLA 信号灯。"
                 "工坊 custom timing 主要控制单个同组信号头，"
                 "完整多相位/互斥约束留待下一阶段。"),
    }


# --------------------------------------------------------------------------- #
# perception.jsonl -> TrackObservation
# --------------------------------------------------------------------------- #
def _vehicle_source(record: Mapping[str, Any]) -> Tuple[List[Any], Optional[str]]:
    tracked = record.get("tracked_vehicles") or []
    if isinstance(tracked, (list, tuple)) and tracked:
        return list(tracked), "tracked_vehicles"
    detections = record.get("detections") or []
    if isinstance(detections, (list, tuple)):
        usable = [d for d in detections
                  if isinstance(d, Mapping) and d.get("track_id") is not None]
        if usable:
            return usable, "detections"
    return [], None


def build_observations(
    perception_records: Sequence[Mapping[str, Any]],
    calibration: Optional[CameraCalibration] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """把 perception.jsonl 逐帧转成 ``TrackObservation``。

    只使用跟踪/检测字段；不读取 ground_truth。``tracked_vehicles`` 优先，
    为空时才回退到带真实 ``track_id`` 的 ``detections``，避免同一目标重复计数。
    """
    cal_ok = bool(calibration is not None and calibration.calibrated)
    stats: Dict[str, Any] = {
        "frames": 0,
        "frames_with_observations": 0,
        "observations": 0,
        "skipped_frames_no_frame_id": 0,
        "skipped_frames_no_time": 0,
        "skipped_no_track_id": 0,
        "skipped_invalid_bbox": 0,
        "source_counts": {},
    }
    frames: List[Dict[str, Any]] = []

    for record in perception_records or []:
        if not isinstance(record, Mapping):
            continue
        stats["frames"] += 1
        frame_id = _as_int(record.get("frame_id"))
        if frame_id is None:
            stats["skipped_frames_no_frame_id"] += 1
            continue
        ts = _finite_float(record.get("simulation_time"))
        if ts is None or ts < 0:
            stats["skipped_frames_no_time"] += 1
            continue

        items, source = _vehicle_source(record)
        if source:
            stats["source_counts"][source] = stats["source_counts"].get(source, 0) + 1
        observations: List[TrackObservation] = []

        for item in items:
            if not isinstance(item, Mapping):
                continue
            track_id = _as_int(item.get("track_id", item.get("id")))
            if track_id is None:
                stats["skipped_no_track_id"] += 1
                continue
            bbox_raw = item.get("bbox") or []
            if not isinstance(bbox_raw, (list, tuple)) or len(bbox_raw) < 4:
                stats["skipped_invalid_bbox"] += 1
                continue
            values = [_finite_float(v) for v in bbox_raw[:4]]
            if any(v is None for v in values):
                stats["skipped_invalid_bbox"] += 1
                continue
            x1, y1, x2, y2 = [float(v) for v in values]  # type: ignore[arg-type]
            if x2 <= x1 or y2 <= y1:
                stats["skipped_invalid_bbox"] += 1
                continue

            confidence = _finite_float(item.get("confidence"))
            confidence = _clamp01(confidence if confidence is not None else 0.0)
            image_xy = Point2D((x1 + x2) / 2.0, y2)  # bbox 底边中点
            ground_xy = None
            if cal_ok:
                ground_xy = project_homography(
                    calibration.homography_px_to_ground, image_xy.x, image_xy.y)
            flags = () if ground_xy is not None or not cal_ok else (
                QualityFlag.UNCALIBRATED,)

            observations.append(TrackObservation(
                track_id=track_id,
                ts=float(ts),
                frame_id=int(frame_id),
                class_name=str(item.get("class_name") or "unknown"),
                bbox=(x1, y1, x2, y2),
                confidence=confidence,
                ground_xy=ground_xy,
                image_xy=image_xy,
                ground_confidence=(float(calibration.confidence)
                                   if ground_xy is not None else 0.0),
                speed_mps=None,
                camera_id=(calibration.camera_id if calibration is not None else None),
                flags=flags,
            ))

        stats["observations"] += len(observations)
        if observations:
            stats["frames_with_observations"] += 1
        frames.append({
            "frame_id": int(frame_id),
            "simulation_time": float(ts),
            "observations": observations,
        })

    return frames, stats


# --------------------------------------------------------------------------- #
# 观测窗口 / 流量聚合
# --------------------------------------------------------------------------- #
def _estimate_dt(frames: Sequence[Mapping[str, Any]],
                 run_meta: Mapping[str, Any]) -> Optional[float]:
    sim = run_meta.get("simulation") or {}
    value = _finite_float(sim.get("fixed_delta_seconds"))
    if value is not None and value > 0:
        return value
    times = sorted({float(f["simulation_time"]) for f in frames})
    diffs = [b - a for a, b in zip(times, times[1:]) if b > a]
    if not diffs:
        return None
    diffs.sort()
    return diffs[len(diffs) // 2]


def _observation_window(
    frames: Sequence[Mapping[str, Any]],
    run_meta: Mapping[str, Any],
    start_override: Optional[float],
    end_override: Optional[float],
    min_observation_s: float,
) -> Optional[Dict[str, Any]]:
    if not frames:
        return None
    times = [float(f["simulation_time"]) for f in frames]
    start = float(start_override) if start_override is not None else min(times)
    end = float(end_override) if end_override is not None else max(times)
    if end <= start:
        return None
    dt = _estimate_dt(frames, run_meta) or 0.0
    # 自动窗口补上最后一帧的持续时间；人工指定窗口按指定值。
    duration = end - start + (0.0 if end_override is not None else dt)
    if duration <= 0:
        return None
    used = [f for f in frames if start <= float(f["simulation_time"]) <= end]
    return {
        "start_s": start,
        "end_s": end,
        "duration_s": duration,
        "frames_total": len(frames),
        "frames_used": len(used),
        "fixed_delta_s": dt if dt > 0 else None,
        "min_required_s": float(min_observation_s),
        "trial": bool(duration < float(min_observation_s)),
        "source": "simulation_time",
        "frames": used,
    }


# --------------------------------------------------------------------------- #
# Webster 输入
# --------------------------------------------------------------------------- #
def _valid_lanes_for(parsed: ParsedGeometry, approach_ids: Sequence[str],
                     movements: Optional[Sequence[str]]) -> List[Lane]:
    wanted = set(approach_ids)
    movement_filter = set(movements) if movements else None
    return [
        lane for lane in parsed.geometry.lanes
        if lane.validated and lane.polygon and lane.approach_id in wanted
        and (movement_filter is None or lane.movement in movement_filter)
    ]


def _resolve_phase_lanes(
    phase: Mapping[str, Any], parsed: ParsedGeometry,
) -> Tuple[Optional[int], str]:
    explicit = _as_int(phase.get("lanes"))
    if explicit is not None and explicit > 0:
        return explicit, "config"
    movements = phase.get("movements")
    lanes = _valid_lanes_for(
        parsed, phase["approach_ids"],
        movements if isinstance(movements, (list, tuple)) else None)
    if lanes:
        return len(lanes), "derived_from_geometry"
    return None, "missing"


def _resolve_saturation(
    phase: Mapping[str, Any],
    parsed: ParsedGeometry,
    caller_value: Optional[float],
    caller_source: Optional[str],
    allow_assumed: bool,
    default_value: float,
) -> Tuple[Optional[float], str, bool]:
    phase_value = _finite_float(phase.get("saturation_flow_vphpl"))
    if phase_value is not None and phase_value > 0:
        source = str(phase.get("saturation_source")
                     or "config:phases[].saturation_flow_vphpl")
        return phase_value, source, False
    if caller_value is not None and caller_value > 0:
        return caller_value, str(caller_source or "cli"), False
    if parsed.saturation_flow_vphpl is not None and parsed.saturation_flow_vphpl > 0:
        return parsed.saturation_flow_vphpl, str(
            parsed.saturation_source or "geometry.saturation_flow_vphpl"), False
    if allow_assumed:
        return float(default_value), "assumed_default", True
    return None, "missing", False


# --------------------------------------------------------------------------- #
# 结果辅助
# --------------------------------------------------------------------------- #
def _base_result(
    run_dir: str,
    run_meta: Optional[Mapping[str, Any]],
    perception: Sequence[Mapping[str, Any]],
    evaluation: Mapping[str, Any],
    scene_config: Any,
) -> Dict[str, Any]:
    run_meta = run_meta or {}
    run_id = str(run_meta.get("run_id") or os.path.basename(os.path.abspath(run_dir)))
    return {
        "schema_version": PLANNER_SCHEMA_VERSION,
        "status": "uncomputable",
        "validity": {
            "status": "uncomputable",
            "reason": "尚未计算",
            "confidence": 0.0,
            "flags": [],
        },
        "reason": None,
        "source_run_id": run_id,
        "source_run_dir": os.path.abspath(run_dir),
        "source_run_status": run_meta.get("status"),
        "source_params_digest": run_meta.get("params_digest"),
        "source_files": {
            "run": "run.json",
            "perception": "perception.jsonl",
            "evaluation": ("evaluation.json"
                           if evaluation.get("status") != "not_available"
                           else "not_available"),
            "ground_truth": "not_read",
        },
        "ground_truth_usage": "not_read",
        "geometry_config_sha256": None,
        "intersection_id": None,
        "geometry": None,
        "observation_window": None,
        "perception_summary": {
            "frames_recorded": len(perception),
            "frames_used": 0,
            "frames_with_observations": 0,
            "observations": 0,
        },
        "approaches": [],
        "lane_flows": [],
        "crossing_events": [],
        "rejected_samples": {
            "flow_counter_rejected": 0,
            "observations_without_track_id": 0,
            "invalid_bbox": 0,
            "frames_without_frame_id": 0,
            "total": 0,
        },
        "queue": {
            "status": "degraded",
            "method": "not_computed",
            "vehicles": None,
            "length_m": None,
            "reason": "感知记录未提供米制速度；本轮不计算排队长度",
            "flags": [],
        },
        "flow_validity": None,
        "saturation_flow": {
            "status": "missing",
            "default_reference_vphpl": DEFAULT_SATURATION_VPHPL,
            "phases": {},
            "note": "饱和流率必须是可追溯的人工参数；默认参考值需要显式确认",
        },
        "webster_parameters": {},
        "phases": [],
        "phase_source": None,
        "plan": None,
        "constraints": {},
        "warnings": [],
        "signal_group_metadata": extract_signal_group_metadata(scene_config),
        "perception_quality_context": dict(evaluation),
        "limitations": [
            "计划输入只来自 perception.jsonl 的检测/跟踪结果；"
            "ground_truth.jsonl 未被读取",
            "Webster 是静态设计方法，本轮不控制真实信号机或 CARLA 信号灯",
            "未实现多相位互斥、相位切换与感应控制；相位分组由人工配置",
            "tracked_vehicles.speed 是像素速度，未换算为米制速度，"
            "因此不计算排队长度（length_m=null）",
            "图像空间计数线只保证计数，不保证米制距离/排队指标",
        ],
    }


def _set_uncomputable(result: Dict[str, Any], reason: str,
                      flags: Sequence[QualityFlag] = ()) -> Dict[str, Any]:
    validity = Validity(MetricStatus.UNCOMPUTABLE, reason=reason,
                        confidence=0.0, flags=tuple(flags))
    result["status"] = "uncomputable"
    result["validity"] = validity.to_dict()
    result["reason"] = reason
    result["plan"] = None
    return result


def _set_geometry_required(result: Dict[str, Any], reason: str) -> Dict[str, Any]:
    result = _set_uncomputable(result, reason)
    result["status"] = "geometry_required"
    result["geometry_template"] = geometry_template()
    return result


def _finalize_validity(result: Dict[str, Any], status: str,
                       reasons: Sequence[str], flags: Sequence[QualityFlag],
                       confidence: float) -> None:
    reason = "；".join(dict.fromkeys(r for r in reasons if r)) or None
    validity = Validity(MetricStatus(status), reason=reason,
                        confidence=_clamp01(confidence),
                        flags=tuple(sorted(set(flags), key=lambda f: f.value)))
    result["status"] = status
    result["validity"] = validity.to_dict()
    result["reason"] = reason


# --------------------------------------------------------------------------- #
# 主入口
# --------------------------------------------------------------------------- #
def plan_from_run(
    run_dir: str,
    *,
    geometry: Optional[Mapping[str, Any]] = None,
    observation_start_s: Optional[float] = None,
    observation_end_s: Optional[float] = None,
    min_observation_s: float = DEFAULT_MIN_OBSERVATION_S,
    flow_window_s: float = 60.0,
    saturation_flow_vphpl: Optional[float] = None,
    saturation_source: Optional[str] = None,
    allow_assumed_saturation: bool = False,
    default_saturation_vphpl: float = DEFAULT_SATURATION_VPHPL,
    scene_config: Any = None,
    plan_id: str = "webster",
) -> Dict[str, Any]:
    """读取一次 benchmark run，输出可审计的配时建议。

    返回 JSON 可序列化字典；不可计算时 ``plan=null`` 并给出原因。
    """
    if min_observation_s <= 0:
        raise PlannerConfigError("min_observation_s 必须大于 0")
    if flow_window_s <= 0:
        raise PlannerConfigError("flow_window_s 必须大于 0")
    if default_saturation_vphpl <= 0:
        raise PlannerConfigError("default_saturation_vphpl 必须大于 0")

    run_dir = os.path.abspath(run_dir)
    try:
        run_meta = load_run_metadata(run_dir)
    except Exception as exc:  # noqa: BLE001 - 缺 run.json 要返回可读结果
        result = _base_result(run_dir, None, [], {
            "status": "not_available", "reason": str(exc),
            "summary": None, "note": "plan input unavailable",
        }, scene_config)
        return _set_uncomputable(result, f"benchmark run 不可读: {exc}")

    perception = load_perception_records(run_dir)
    evaluation = load_evaluation_context(run_dir)
    result = _base_result(run_dir, run_meta, perception, evaluation, scene_config)

    if run_meta.get("status") not in (None, "completed"):
        result["warnings"].append(
            f"源 benchmark 状态为 {run_meta.get('status')!r}，数据可能不完整")

    # ---- 几何：没有显式配置就拒绝 ----
    if geometry is None:
        return _set_geometry_required(
            result,
            "缺少显式路口几何配置（IntersectionGeometry/CountingLine）；"
            "已输出可编辑模板，未默认画线")
    try:
        parsed = parse_geometry_config(geometry)
    except PlannerConfigError as exc:
        return _set_uncomputable(result, f"几何配置无效: {exc}")
    result["warnings"].extend(parsed.warnings)

    if parsed.calibration.calibrated:
        result["queue"]["reason"] = (
            "已有相机标定，但 perception.jsonl 的 tracked_vehicles.speed "
            "是像素速度，未换算为米制速度；本轮不计算排队长度")
    else:
        result["queue"]["reason"] = (
            "无相机标定；图像空间计数可用，但米制排队长度不可用")
        result["queue"]["flags"] = [QualityFlag.UNCALIBRATED.value]
    result["geometry_config_sha256"] = parsed.sha256
    result["intersection_id"] = parsed.intersection_id
    result["geometry"] = {
        "intersection_id": parsed.intersection_id,
        "coordinate_space": parsed.coordinate_space,
        "sha256": parsed.sha256,
        "counting_lines": [line.to_dict()
                           for line in parsed.geometry.counting_lines],
        "lanes": [lane.to_dict() for lane in parsed.geometry.lanes],
        "calibration": parsed.calibration.to_dict(),
    }
    result["webster_parameters"] = dict(parsed.webster_parameters)
    result["constraints"] = {
        **dict(parsed.webster_parameters),
        "note": ("Webster 静态设计约束；本轮只输出建议，"
                 "未写入 CARLA 信号灯"),
    }

    if not parsed.geometry.counting_lines:
        return _set_geometry_required(
            result,
            "几何配置没有计数线（CountingLine）；流量不可计算，"
            "已输出可编辑模板，未默认画线或假设车道")

    # ---- 观测窗口 ----
    frames, obs_stats = build_observations(perception, parsed.calibration)
    window = _observation_window(
        frames, run_meta, observation_start_s, observation_end_s,
        float(min_observation_s))
    if window is None:
        result["perception_summary"].update(obs_stats)
        return _set_uncomputable(
            result,
            "perception.jsonl 没有可用的观测帧或观测窗口为空")

    result["observation_window"] = {
        key: value for key, value in window.items() if key != "frames"
    }
    result["perception_summary"].update({
        "frames_recorded": obs_stats["frames"],
        "frames_used": window["frames_used"],
        "frames_with_observations": obs_stats["frames_with_observations"],
        "observations": obs_stats["observations"],
        "skipped_no_track_id": obs_stats["skipped_no_track_id"],
        "skipped_invalid_bbox": obs_stats["skipped_invalid_bbox"],
        "skipped_frames_no_frame_id": obs_stats["skipped_frames_no_frame_id"],
        "skipped_frames_no_time": obs_stats["skipped_frames_no_time"],
        "source_counts": obs_stats["source_counts"],
    })
    result["rejected_samples"] = {
        "flow_counter_rejected": 0,
        "observations_without_track_id": obs_stats["skipped_no_track_id"],
        "invalid_bbox": obs_stats["skipped_invalid_bbox"],
        "frames_without_frame_id": obs_stats["skipped_frames_no_frame_id"],
        "total": (obs_stats["skipped_no_track_id"]
                  + obs_stats["skipped_invalid_bbox"]
                  + obs_stats["skipped_frames_no_frame_id"]
                  + obs_stats["skipped_frames_no_time"]),
    }

    # ---- 流量：完全复用 FlowCounter，不另写计数/去重 ----
    counter = FlowCounter(parsed.geometry, parsed.calibration,
                          window_s=float(flow_window_s))
    events: List[CrossingEvent] = []
    for frame in window["frames"]:
        events.extend(counter.ingest(frame["observations"]))
    movement_counts: List[MovementCount] = counter.snapshot()

    result["flow_validity"] = parsed.geometry.validity_for_flow(
        parsed.calibration).to_dict()
    result["lane_flows"] = [mc.to_dict() for mc in movement_counts]
    result["crossing_events"] = [ev.to_dict() for ev in events]
    result["rejected_samples"]["flow_counter_rejected"] = counter.rejected_count
    result["rejected_samples"]["total"] += counter.rejected_count

    approach_ids = sorted({line.approach_id
                           for line in parsed.geometry.counting_lines})
    counts_by_approach: Dict[str, int] = {aid: 0 for aid in approach_ids}
    rejected_by_approach: Dict[str, int] = {aid: 0 for aid in approach_ids}
    flags_by_approach: Dict[str, set] = {aid: set() for aid in approach_ids}
    for mc in movement_counts:
        counts_by_approach[mc.approach_id] = (
            counts_by_approach.get(mc.approach_id, 0) + mc.count)
        rejected_by_approach[mc.approach_id] = (
            rejected_by_approach.get(mc.approach_id, 0) + mc.rejected_count)
        flags_by_approach.setdefault(mc.approach_id, set()).update(
            mc.validity.flags)
    tracks_by_approach: Dict[str, set] = {aid: set() for aid in approach_ids}
    for event in events:
        tracks_by_approach.setdefault(event.approach_id, set()).add(event.track_id)

    duration_s = float(window["duration_s"])
    flow_validity = parsed.geometry.validity_for_flow(parsed.calibration)
    approaches_out: List[Dict[str, Any]] = []
    for aid in approach_ids:
        count = int(counts_by_approach.get(aid, 0))
        flags = set(flow_validity.flags) | set(flags_by_approach.get(aid, set()))
        approach_lines = [line.line_id
                          for line in parsed.geometry.counting_lines
                          if line.approach_id == aid]
        lane_ids = sorted({ev.lane_id for ev in events
                           if ev.approach_id == aid and ev.lane_id})
        status = flow_validity.status
        if not lane_ids:
            flags.add(QualityFlag.NO_LANE_GEOMETRY)
            if status is MetricStatus.OK:
                status = MetricStatus.DEGRADED
        approach_validity = Validity(
            status,
            reason=flow_validity.reason,
            confidence=flow_validity.confidence,
            flags=tuple(sorted(flags, key=lambda f: f.value)),
        )
        approaches_out.append({
            "approach_id": aid,
            "counting_line_ids": approach_lines,
            "lane_ids": lane_ids,
            "count": count,
            "flow_vph": round(count / duration_s * 3600.0, 6),
            "valid_track_count": len(tracks_by_approach.get(aid, set())),
            "rejected_count": int(rejected_by_approach.get(aid, 0)),
            "validity": approach_validity.to_dict(),
        })
    result["approaches"] = approaches_out

    # ---- 相位 / 车道 / 饱和流率 ----
    if parsed.phases:
        phase_configs: List[Mapping[str, Any]] = list(parsed.phases)
        result["phase_source"] = "config"
    else:
        phase_configs = [
            {"phase_id": f"P_{aid}", "approach_ids": [aid]}
            for aid in approach_ids
        ]
        result["phase_source"] = "derived_one_per_approach"
        result["warnings"].append(
            "未提供相位分组，已按“每个进口一个相位”试算；"
            "这是假设，不是完整路口多相位方案，需人工确认")

    known_approaches = set(approach_ids)
    for phase in phase_configs:
        unknown = [aid for aid in phase["approach_ids"]
                   if aid not in known_approaches]
        if unknown:
            return _set_uncomputable(
                result,
                f"相位 {phase['phase_id']} 引用了不存在的进口: {unknown}")

    phase_rows: List[Dict[str, Any]] = []
    lanes_missing: List[str] = []
    saturation_missing: List[str] = []
    saturation_detail: Dict[str, Any] = {}
    derived_lane_phases: List[str] = []
    for phase in phase_configs:
        pid = str(phase["phase_id"])
        flow = sum(counts_by_approach.get(aid, 0)
                   for aid in phase["approach_ids"])
        lanes, lanes_source = _resolve_phase_lanes(phase, parsed)
        if lanes is None:
            lanes_missing.append(pid)
        elif lanes_source == "derived_from_geometry":
            derived_lane_phases.append(pid)
        value, source, confirmed = _resolve_saturation(
            phase, parsed, saturation_flow_vphpl, saturation_source,
            allow_assumed_saturation, float(default_saturation_vphpl))
        if value is None:
            saturation_missing.append(pid)
        else:
            saturation_detail[pid] = {
                "value": float(value),
                "source": source,
                "confirmed": bool(confirmed),
                "traceable": not confirmed,
            }
        phase_rows.append({
            "phase_id": pid,
            "approach_ids": list(phase["approach_ids"]),
            "movements": list(phase.get("movements") or []),
            "design_flow_vph": round(flow / duration_s * 3600.0, 6),
            "lanes": lanes,
            "lanes_source": lanes_source,
            "saturation_flow_vphpl": value,
            "saturation_source": source,
        })
    result["phases"] = phase_rows
    for row in phase_rows:
        if float(row["design_flow_vph"]) <= 0:
            result["warnings"].append(
                f"相位 {row['phase_id']} 在观测窗口内流量为 0；"
                "Webster 仍会按最小绿约束分配，需人工确认该相位是否应保留")

    if saturation_detail:
        assumed = [pid for pid, detail in saturation_detail.items()
                   if detail["source"] == "assumed_default"]
        result["saturation_flow"] = {
            "status": ("assumed" if assumed else "ok"),
            "default_reference_vphpl": float(default_saturation_vphpl),
            "phases": saturation_detail,
            "note": (
                "饱和流率来自配置/调用方参数，可追溯到 geometry_config_sha256"
                if not assumed else
                "使用了默认参考值，已显式确认；它不是本路口实测值"),
        }

    if saturation_missing:
        result["saturation_flow"]["status"] = "missing"
        result["saturation_flow"]["phases"] = saturation_detail
        return _set_uncomputable(
            result,
            "缺少可追溯的饱和流率参数: "
            f"{', '.join(saturation_missing)}；"
            "默认参考值需要显式确认（allow_assumed_saturation）")

    if lanes_missing:
        return _set_uncomputable(
            result,
            "缺少有效车道数: "
            f"{', '.join(lanes_missing)}；没有 validated 车道几何时"
            "不构建 WebsterInputs")

    # ---- Webster ----
    webster_phases = tuple(
        WebsterPhaseInput(
            phase_id=str(row["phase_id"]),
            design_flow_vph=float(row["design_flow_vph"]),
            saturation_flow_vphpl=float(row["saturation_flow_vphpl"]),
            lanes=int(row["lanes"]),
        )
        for row in phase_rows
    )
    inputs = WebsterInputs(
        phases=webster_phases,
        **{key: float(value)
           for key, value in parsed.webster_parameters.items()},
    )
    webster = compute_webster(inputs)

    if webster.validity.status is MetricStatus.UNCOMPUTABLE:
        result["warnings"].extend(webster.warnings)
        return _set_uncomputable(result, webster.validity.reason or "Webster 无解")

    # ---- 整体状态 ----
    reasons: List[str] = []
    flags: set = set(flow_validity.flags)
    confidence = 0.9
    if flow_validity.status is MetricStatus.DEGRADED:
        reasons.append(flow_validity.reason or "流量计数降级")
        confidence = 0.6
    if window["trial"]:
        reasons.append(
            f"观测窗口 {duration_s:.1f}s 低于建议最低 {float(min_observation_s):.0f}s；"
            "短时流量外推到小时仅作试算，不得视为可信优化")
        flags.add(QualityFlag.LOW_CONFIDENCE)
        confidence = min(confidence, 0.3)
    assumed_phases = [pid for pid, detail in saturation_detail.items()
                      if detail["source"] == "assumed_default"]
    if assumed_phases:
        reasons.append(
            "饱和流率使用默认参考值假设: " + ", ".join(assumed_phases))
        flags.add(QualityFlag.LOW_CONFIDENCE)
        confidence *= 0.8
    if derived_lane_phases:
        reasons.append(
            "车道数由几何推导，未逐相位人工确认: "
            + ", ".join(derived_lane_phases))
        confidence *= 0.9
    if result["phase_source"] == "derived_one_per_approach":
        reasons.append("相位分组为默认假设（每进口一相位）")
        flags.add(QualityFlag.LOW_CONFIDENCE)
        confidence *= 0.9
    if run_meta.get("status") not in (None, "completed"):
        reasons.append(f"源 benchmark 状态={run_meta.get('status')}")

    result["warnings"].extend(webster.warnings)
    if window["trial"]:
        result["warnings"].append(
            f"观测窗口 {duration_s:.1f}s < {float(min_observation_s):.0f}s："
            "方案仅为低置信度试算，未做小时级可信外推")
    if assumed_phases:
        result["warnings"].append(
            "饱和流率使用默认参考值假设（已显式确认）；"
            "它不是本路口实测饱和流率，不能当真实值引用")

    plan_phases: List[Dict[str, Any]] = []
    served_by_phase = {str(phase["phase_id"]): phase
                       for phase in phase_configs}
    for phase_result in webster.phase_results:
        cfg = served_by_phase.get(phase_result.phase_id, {})
        plan_phases.append({
            "phase_id": phase_result.phase_id,
            "green_s": round(phase_result.green_s, 3),
            "yellow_s": float(inputs.yellow_s),
            "all_red_s": float(inputs.all_red_s),
            "served_approach_ids": list(cfg.get("approach_ids") or []),
            "served_movements": list(cfg.get("movements") or []),
            "design_flow_vph": round(phase_result.design_flow_vph, 6),
            "saturation_flow_vphpl": phase_result.saturation_flow_vphpl,
            "lanes": phase_result.lanes,
            "y": round(phase_result.y, 6),
            "degree_of_saturation": round(phase_result.degree_of_saturation, 6),
        })
    result["plan"] = {
        "plan_id": str(plan_id),
        "source": "webster",
        "cycle_s": round(float(webster.cycle_s), 3),
        "lost_time_s": round(float(webster.lost_time_s), 3),
        "offset_s": float(webster.plan.offset_s if webster.plan else 0.0),
        "phases": plan_phases,
        "y_total": round(float(webster.y_total), 6),
        "warnings": list(webster.warnings),
        "applied_to_carla": False,
    }

    status = "degraded" if reasons else "ok"
    _finalize_validity(result, status, reasons, tuple(flags), confidence)
    return result


__all__ = [
    "PLANNER_SCHEMA_VERSION",
    "DEFAULT_MIN_OBSERVATION_S",
    "DEFAULT_SATURATION_VPHPL",
    "PlannerConfigError",
    "ParsedGeometry",
    "parse_geometry_config",
    "geometry_template",
    "load_run_metadata",
    "load_perception_records",
    "load_evaluation_context",
    "extract_signal_group_metadata",
    "build_observations",
    "plan_from_run",
]
