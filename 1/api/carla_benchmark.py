# -*- coding: utf-8 -*-
"""CARLA 感知评测：智瞳视觉检测 vs CARLA 真值。

设计边界（2026-11-26）：

1. **检测只看画面**。本模块的感知管线只接收 CARLA 摄像头的 BGR 帧，
   调用现有生产入口 ``image_recognizer.multi_model_detect`` 和白名单过滤，
   再交给 ``vehicle_tracker.VehicleTracker``。**不读取** CARLA actor 的
   位置、速度或信号灯状态来参与检测/判定。
2. **真值单独保存**。CARLA actor 世界坐标、速度、灯态只写入
   ``ground_truth.jsonl``，感知结果只写入 ``perception.jsonl``。
3. **评测可拒绝**。没有相机几何、没有 tick 对齐、没有同帧真值时，
   ``evaluate()`` 返回 ``uncomputable`` / ``no_data``，指标置 ``None``，
   不编造数字。
4. **可复现**。run 元信息记录 seed、地图、场景配置哈希、相机参数、
   模型序列/路径、阈值和匹配参数；输出目录按 run 唯一，不覆盖旧结果。

输出目录结构（默认 ``api/output/carla_experiments/<run>/``）::

    run.json             run 元信息（含状态、seed、相机、模型、实际 actor 数）
    perception.jsonl     逐帧：智瞳检测框 + 跟踪结果
    ground_truth.jsonl   逐帧：CARLA actor 真值（单独保存）
    evaluation.json      逐帧匹配 + TP/FP/FN/precision/recall/F1

本模块只依赖标准库；numpy/cv2/carla 在真正运行时才懒加载，离线可导入。
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

SCHEMA_VERSION = "1.0"

VEHICLE_CLASSES = frozenset({"car", "truck", "bus", "motorcycle", "bicycle"})
PEDESTRIAN_CLASSES = frozenset({"person", "pedestrian"})
SCENE_FORMATS = frozenset({
    "carla_creator_workshop_scene_v2",
    "carla_creator_workshop_scene_v1",
})
MATCH_METHOD = "projected_ground_point_to_bbox"

OUTPUT_FILES = {
    "run": "run.json",
    "perception": "perception.jsonl",
    "ground_truth": "ground_truth.jsonl",
    "evaluation": "evaluation.json",
}


# --------------------------------------------------------------------------- #
# 配置
# --------------------------------------------------------------------------- #
@dataclass
class BenchmarkConfig:
    """一次 benchmark 的可复现参数。只放会影响结果的字段。"""

    seed: int = 20261126
    frames: int = 300
    warmup_frames: int = 0
    sync: bool = True
    dt: float = 0.05
    host: str = "127.0.0.1"
    port: int = 2000
    town: str = "Town03"
    models: Tuple[str, ...] = ("vehicle",)
    confidence_threshold: float = 0.5
    tracker_new_track_threshold: float = 0.6
    tracker_high_threshold: float = 0.5
    match_tolerance_px: float = 20.0
    max_depth_m: float = 120.0
    frame_timeout_s: float = 5.0
    save_frames: bool = False
    scene: Optional[Dict[str, Any]] = None
    setup_info: Dict[str, Any] = field(default_factory=dict)
    run_id: Optional[str] = None


# --------------------------------------------------------------------------- #
# 基础序列化
# --------------------------------------------------------------------------- #
def _as_float(value: Any) -> Optional[float]:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(out):
        return None
    return out


def _as_int(value: Any) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _bbox(value: Any) -> List[float]:
    try:
        items = list(value)[:4]
        if len(items) != 4:
            return []
        out = [_as_float(v) for v in items]
        if any(v is None for v in out):
            return []
        return [float(v) for v in out]  # type: ignore[arg-type]
    except TypeError:
        return []


def _sanitize_detection(det: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "class_name": str(det.get("class_name") or ""),
        "bbox": _bbox(det.get("bbox")),
        "confidence": _as_float(det.get("confidence")),
    }
    if det.get("source_model") is not None:
        out["source_model"] = str(det.get("source_model"))
    track_id = _as_int(det.get("track_id"))
    if track_id is not None:
        out["track_id"] = track_id
    vehicle_id = _as_int(det.get("vehicle_id"))
    if vehicle_id is not None:
        out["vehicle_id"] = vehicle_id
    return out


def _sanitize_tracked(vehicle: Dict[str, Any]) -> Dict[str, Any]:
    bbox = _bbox(vehicle.get("bbox"))
    center = vehicle.get("center")
    try:
        center_out = [float(center[0]), float(center[1])]
    except (TypeError, ValueError, IndexError):
        center_out = []
    return {
        "id": _as_int(vehicle.get("id")),
        "track_id": _as_int(vehicle.get("track_id") or vehicle.get("id")),
        "class_name": str(vehicle.get("class_name") or ""),
        "bbox": bbox,
        "center": center_out,
        "confidence": _as_float(vehicle.get("confidence")),
        "speed": _as_float(vehicle.get("speed")),
        "direction": vehicle.get("direction"),
        "frame_count": _as_int(vehicle.get("frame_count")),
        "last_seen": _as_float(vehicle.get("last_seen")),
    }


def _sanitize_location(value: Any) -> Dict[str, Optional[float]]:
    data = value if isinstance(value, dict) else {}
    return {k: _as_float(data.get(k)) for k in ("x", "y", "z")}


def _sanitize_rotation(value: Any) -> Dict[str, Optional[float]]:
    data = value if isinstance(value, dict) else {}
    return {k: _as_float(data.get(k)) for k in ("pitch", "yaw", "roll")}


def make_perception_record(
    *,
    frame_id: int,
    simulation_time: float,
    detections: Sequence[Dict[str, Any]],
    tracked_vehicles: Sequence[Dict[str, Any]],
    alignment: str = "sync_camera_frame",
    inference_ms: Optional[float] = None,
) -> Dict[str, Any]:
    """构造单帧感知记录。**不包含任何 CARLA 真值字段。**"""
    return {
        "schema_version": SCHEMA_VERSION,
        "frame_id": int(frame_id),
        "simulation_time": float(simulation_time),
        "alignment": str(alignment),
        "inference_ms": _as_float(inference_ms),
        "detections": [_sanitize_detection(d or {}) for d in detections or []],
        "tracked_vehicles": [_sanitize_tracked(v or {}) for v in tracked_vehicles or []],
    }


def make_ground_truth_record(
    *,
    frame_id: int,
    simulation_time: float,
    world_frame: int,
    actors: Sequence[Dict[str, Any]],
    traffic_lights: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """构造单帧 CARLA 真值记录。**不包含检测/跟踪字段。**"""
    actor_out = []
    for actor in actors or []:
        if not isinstance(actor, dict):
            continue
        bbox_vertices = []
        for vertex in actor.get("bbox_world_vertices") or []:
            point = _sanitize_location(vertex)
            if point is not None:
                bbox_vertices.append(point)
        actor_out.append({
            "id": _as_int(actor.get("id")),
            "type": str(actor.get("type") or ""),
            "blueprint": str(actor.get("blueprint") or actor.get("type_id") or ""),
            "location": _sanitize_location(actor.get("location")),
            "rotation": _sanitize_rotation(actor.get("rotation")),
            "velocity": _as_float(actor.get("velocity")),
            "bbox_world_vertices": bbox_vertices,
        })
    light_out = []
    for light in traffic_lights or []:
        if not isinstance(light, dict):
            continue
        light_out.append({
            "id": _as_int(light.get("id")),
            "location": _sanitize_location(light.get("location")),
            "state": str(light.get("state") or "unknown"),
        })
    return {
        "schema_version": SCHEMA_VERSION,
        "frame_id": int(frame_id),
        "simulation_time": float(simulation_time),
        "world_frame": int(world_frame),
        "actors": actor_out,
        "traffic_lights": light_out,
    }


def write_jsonl(path: str, records: Iterable[Dict[str, Any]]) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=False))
            handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)
    return path


def read_jsonl(path: str) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
    return records


def _write_json_atomic(path: str, data: Dict[str, Any]) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=False)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)
    return path


# --------------------------------------------------------------------------- #
# 场景配置（复用 carla_creator_workshop 的 v1/v2 格式）
# --------------------------------------------------------------------------- #
def transform_from_scene_dict(data: Dict[str, Any]) -> Dict[str, Dict[str, float]]:
    """把工坊场景里的 transform 字典规范成纯 float，拒绝缺字段。"""
    if not isinstance(data, dict):
        raise ValueError("transform 必须是对象")
    loc = data.get("location")
    rot = data.get("rotation")
    if not isinstance(loc, dict) or not isinstance(rot, dict):
        raise ValueError("transform 缺少 location/rotation")
    out = {"location": {}, "rotation": {}}
    for key in ("x", "y", "z"):
        value = _as_float(loc.get(key))
        if value is None:
            raise ValueError(f"transform.location.{key} 无效")
        out["location"][key] = value
    for key in ("pitch", "yaw", "roll"):
        value = _as_float(rot.get(key))
        if value is None:
            raise ValueError(f"transform.rotation.{key} 无效")
        out["rotation"][key] = value
    return out


def scene_camera_override(scene: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """从工坊场景配置里提取相机参数。

    返回 ``width/height/fov/env``；``env`` 可直接写入 CARLA_CAM_* 环境变量，
    复用 CarlaSource.attach_camera 的路侧机位路径，不另造相机实现。
    """
    camera = (scene or {}).get("camera") or {}
    width = _as_int(camera.get("image_size_x"))
    height = _as_int(camera.get("image_size_y"))
    fov = _as_float(camera.get("fov"))
    env = None
    transform = camera.get("transform")
    if isinstance(transform, dict):
        try:
            parsed = transform_from_scene_dict(transform)
        except ValueError:
            parsed = None
        if parsed is not None:
            loc, rot = parsed["location"], parsed["rotation"]
            env = {
                "CARLA_CAM_X": loc["x"],
                "CARLA_CAM_Y": loc["y"],
                "CARLA_CAM_Z": loc["z"],
                "CARLA_CAM_PITCH": rot["pitch"],
                "CARLA_CAM_YAW": rot["yaw"],
                "CARLA_CAM_ROLL": rot["roll"],
            }
    return {
        "width": width if width and width > 0 else None,
        "height": height if height and height > 0 else None,
        "fov": fov if fov and fov > 0 else None,
        "env": env,
        "has_transform": env is not None,
    }


def load_scene_config(path: str) -> Dict[str, Any]:
    """读取场景创意工坊保存的 JSON，校验格式并计算内容哈希。

    只解析，不修改工坊文件，也不重造场景编辑器。
    """
    with open(path, "rb") as handle:
        raw = handle.read()
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("场景配置必须是 JSON 对象")
    fmt = data.get("format")
    if fmt not in SCENE_FORMATS:
        raise ValueError(f"不是场景创意工坊配置（format={fmt!r}）")
    data = dict(data)
    data["_source_path"] = os.path.abspath(path)
    data["sha256"] = hashlib.sha256(raw).hexdigest()
    return data


def maps_match(current_map: Any, target_map: Any) -> bool:
    """判断 CARLA 当前地图是否已是目标地图，避免对同一地图重复 load_world。"""
    current = str(current_map or "").strip().replace("\\", "/").split("/")[-1]
    target = str(target_map or "").strip().replace("\\", "/").split("/")[-1]
    return bool(current and target and current.casefold() == target.casefold())


# --------------------------------------------------------------------------- #
# run 元信息
# --------------------------------------------------------------------------- #
def _default_run_id() -> str:
    return time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]


def sanitize_run_id(value: Any) -> str:
    """把用户给的 run id 变成可安全用作 Windows 目录名的字符串。"""
    text = str(value or "").strip()
    cleaned = "".join(
        ch if (ch.isalnum() or ch in "-_.") else "-"
        for ch in text
    )
    cleaned = cleaned.strip("._-")[:120]
    return cleaned or _default_run_id()


def build_run_metadata(
    *,
    run_id: str,
    config: BenchmarkConfig,
    camera_geom: Optional[Dict[str, Any]],
    scene_info: Optional[Dict[str, Any]] = None,
    server_info: Optional[Dict[str, Any]] = None,
    created_at: Optional[str] = None,
) -> Dict[str, Any]:
    setup = config.setup_info or {}
    geom = dict(camera_geom) if camera_geom else None
    dt = float(config.dt) if config.dt and config.dt > 0 else None
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": str(run_id),
        "status": "running",
        "reason": None,
        "created_at": created_at or time.strftime("%Y-%m-%dT%H:%M:%S"),
        "completed_at": None,
        "town": str(config.town),
        "seed": {
            "python": int(config.seed),
            "numpy": int(config.seed),
            "traffic_manager": setup.get("traffic_manager_seed"),
            "notes": [
                "Python/NumPy 在 spawn 前固定",
                "TrafficManager seed 仅在版本支持 set_random_device_seed 时生效",
                "walker 导航由 CARLA 服务端随机，路径级复现无法由 Python seed 保证",
            ],
        },
        "scene": dict(scene_info or {}),
        "server": dict(server_info or {}),
        "camera": {
            "mode": "roadside" if geom else "unknown",
            "width": int(geom["width"]) if geom else None,
            "height": int(geom["height"]) if geom else None,
            "fov": _as_float(geom.get("fov")) if geom else None,
            "source": setup.get("camera_source", "cli" if geom else "unavailable"),
            "geom": geom,
        },
        "simulation": {
            "sync": bool(config.sync),
            "fixed_delta_seconds": dt,
            "fps": (1.0 / dt) if dt else None,
            "frames_requested": int(config.frames),
            "warmup_frames": int(config.warmup_frames),
        },
        "perception": {
            "models_requested": list(config.models),
            "effective_model_sequence": None,
            "model_paths": {},
            "confidence_threshold": _as_float(config.confidence_threshold),
            "tracker": "ByteTrack",
            "tracker_new_track_threshold": _as_float(config.tracker_new_track_threshold),
            "tracker_high_threshold": _as_float(config.tracker_high_threshold),
        },
        "matching": {
            "method": MATCH_METHOD,
            "point_tolerance_px": _as_float(config.match_tolerance_px),
            "max_depth_m": _as_float(config.max_depth_m),
            "occlusion_modeled": False,
        },
        "actors": dict(setup.get("actors") or {}),
        "outputs": dict(OUTPUT_FILES),
    }


def _param_payload(metadata: Dict[str, Any]) -> Dict[str, Any]:
    sim = metadata.get("simulation") or {}
    perception = metadata.get("perception") or {}
    return {
        "town": metadata.get("town"),
        "seed": metadata.get("seed"),
        "camera_geom": (metadata.get("camera") or {}).get("geom"),
        "simulation": {
            "sync": sim.get("sync"),
            "fixed_delta_seconds": sim.get("fixed_delta_seconds"),
            "frames_requested": sim.get("frames_requested"),
            "warmup_frames": sim.get("warmup_frames"),
        },
        "perception": {
            "models_requested": perception.get("models_requested"),
            "confidence_threshold": perception.get("confidence_threshold"),
            "tracker": perception.get("tracker"),
            "tracker_new_track_threshold": perception.get("tracker_new_track_threshold"),
            "tracker_high_threshold": perception.get("tracker_high_threshold"),
        },
        "matching": metadata.get("matching"),
        "scene_sha256": (metadata.get("scene") or {}).get("sha256"),
    }


def params_digest(metadata: Dict[str, Any]) -> str:
    """对影响结果的参数做稳定哈希；不含 run_id / 时间等易变字段。"""
    raw = json.dumps(_param_payload(metadata), ensure_ascii=False,
                     sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------- #
# 评测
# --------------------------------------------------------------------------- #
def _projector():
    """懒加载现有世界坐标 -> 像素投影，避免离线导入时拉起 cv2/carla。"""
    try:
        from carla_source import project_world_to_pixel  # type: ignore
    except ImportError:
        from api.carla_source import project_world_to_pixel  # type: ignore
    return project_world_to_pixel


def _group_of_actor(actor: Dict[str, Any]) -> Optional[str]:
    atype = str(actor.get("type") or "").lower()
    if atype == "vehicle":
        return "vehicle"
    if atype in ("walker", "pedestrian"):
        return "pedestrian"
    return None


def _group_of_detection(det: Dict[str, Any]) -> Optional[str]:
    cls = str(det.get("class_name") or "").strip().lower()
    if cls in VEHICLE_CLASSES:
        return "vehicle"
    if cls in PEDESTRIAN_CLASSES:
        return "pedestrian"
    return None


def _bbox_distance(bbox: Sequence[float], u: float, v: float) -> float:
    x1, y1, x2, y2 = [float(v) for v in bbox[:4]]
    dx = max(x1 - u, 0.0, u - x2)
    dy = max(y1 - v, 0.0, v - y2)
    return math.hypot(dx, dy)


def _metrics(tp: int, fp: int, fn: int, gt_in_view: int,
             gt_out_of_view: int, detections: int) -> Dict[str, Any]:
    precision = (tp / (tp + fp)) if (tp + fp) > 0 else None
    recall = (tp / (tp + fn)) if (tp + fn) > 0 else None
    if precision is None or recall is None:
        f1 = None
    elif precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2.0 * precision * recall / (precision + recall)
    return {
        "tp": tp, "fp": fp, "fn": fn,
        "gt_in_view": gt_in_view,
        "gt_out_of_view": gt_out_of_view,
        "detections": detections,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def _empty_counts() -> Dict[str, int]:
    return {"tp": 0, "fp": 0, "fn": 0,
            "gt_in_view": 0, "gt_out_of_view": 0, "detections": 0}


def _evaluate_frame(perception: Dict[str, Any], ground_truth: Dict[str, Any],
                    camera_geom: Dict[str, Any], tolerance_px: float,
                    max_depth_m: float) -> Dict[str, Any]:
    project = _projector()
    width = float(camera_geom.get("width") or 0)
    height = float(camera_geom.get("height") or 0)

    gt_items: List[Dict[str, Any]] = []
    by_group: Dict[str, List[Dict[str, Any]]] = {"vehicle": [], "pedestrian": []}
    for actor in ground_truth.get("actors") or []:
        group = _group_of_actor(actor)
        if group is None:
            continue
        loc = actor.get("location") or {}
        projected = None
        in_view = False
        depth = None
        try:
            projected = project(
                (loc.get("x"), loc.get("y"), loc.get("z")), camera_geom)
        except Exception:
            projected = None
        if projected is not None:
            u, v, depth = projected
            in_view = (0.0 <= u < width and 0.0 <= v < height
                       and depth is not None and 0.0 < depth <= max_depth_m)
        item = {
            "gt_id": actor.get("id"),
            "type": actor.get("type"),
            "group": group,
            "projected_px": ([float(projected[0]), float(projected[1])]
                             if projected is not None else None),
            "depth_m": _as_float(depth),
            "in_view": bool(in_view),
        }
        gt_items.append(item)
        if in_view:
            by_group[group].append(item)

    det_items: List[Dict[str, Any]] = []
    det_by_group: Dict[str, List[Tuple[int, Dict[str, Any]]]] = {
        "vehicle": [], "pedestrian": []}
    for index, det in enumerate(perception.get("detections") or []):
        group = _group_of_detection(det)
        if group is None:
            continue
        bbox = det.get("bbox") or []
        if len(bbox) < 4:
            continue
        item = {
            "det_index": index,
            "class_name": det.get("class_name"),
            "group": group,
            "bbox": [float(v) for v in bbox[:4]],
            "confidence": _as_float(det.get("confidence")),
        }
        det_items.append(item)
        det_by_group[group].append((index, item))

    matches: List[Dict[str, Any]] = []
    counts = {"vehicle": _empty_counts(), "pedestrian": _empty_counts()}
    for group in ("vehicle", "pedestrian"):
        gts = by_group[group]
        dets = det_by_group[group]
        counts[group]["gt_in_view"] = len(gts)
        counts[group]["gt_out_of_view"] = sum(
            1 for item in gt_items
            if item["group"] == group and not item["in_view"])
        counts[group]["detections"] = len(dets)

        candidates: List[Tuple[float, int, int]] = []
        for gt_index, gt in enumerate(gts):
            u, v = gt["projected_px"]
            for det_slot, (_det_index, det) in enumerate(dets):
                dist = _bbox_distance(det["bbox"], u, v)
                if dist <= tolerance_px:
                    candidates.append((dist, gt_index, det_slot))
        candidates.sort(key=lambda item: (item[0], item[1], item[2]))

        used_gt, used_det = set(), set()
        for dist, gt_index, det_slot in candidates:
            if gt_index in used_gt or det_slot in used_det:
                continue
            used_gt.add(gt_index)
            used_det.add(det_slot)
            gt = gts[gt_index]
            det = dets[det_slot][1]
            matches.append({
                "group": group,
                "gt_id": gt["gt_id"],
                "det_index": det["det_index"],
                "class_name": det["class_name"],
                "bbox": det["bbox"],
                "projected_px": gt["projected_px"],
                "distance_px": dist,
            })
        tp = len(used_gt)
        counts[group]["tp"] = tp
        counts[group]["fn"] = len(gts) - tp
        counts[group]["fp"] = len(dets) - tp

    return {
        "frame_id": perception.get("frame_id"),
        "simulation_time": perception.get("simulation_time"),
        "ground_truth": gt_items,
        "detections": det_items,
        "matches": matches,
        "counts": counts,
    }


def evaluate(
    perception_records: Sequence[Dict[str, Any]],
    ground_truth_records: Sequence[Dict[str, Any]],
    camera_geom: Optional[Dict[str, Any]],
    *,
    point_tolerance_px: float = 20.0,
    max_depth_m: float = 120.0,
) -> Dict[str, Any]:
    """按帧对齐后匹配，输出 TP/FP/FN 与 precision/recall/F1。

    匹配规则：CARLA actor 的参考点（世界坐标）用**同一相机几何**投影到像素，
    只保留落在画面内且深度合理的真值；再与同类检测框做
    “投影点到框的距离 <= tolerance” 的一对一贪心匹配。

    已知局限（写进结果，不隐藏）：
      - 未建模遮挡：画面内被遮挡的真值仍会算 FN，召回偏低（保守）。
      - 只用 actor 参考点，不建 3D 框；密集场景可能错配，故结果标记为近似。
    """
    limitations = [
        "occlusion_not_modeled: 画面内被遮挡的 CARLA actor 仍可能计入 FN，召回偏低",
        "projected_reference_point: 只用 actor 参考点投影，不是 3D 框投影",
        "detector_scope: 仅统计 car/truck/bus/motorcycle/bicycle 与 person/pedestrian",
    ]
    if not camera_geom:
        return {
            "schema_version": SCHEMA_VERSION,
            "status": "uncomputable",
            "reason": "camera geometry unavailable; cannot project CARLA ground truth",
            "matching": {
                "method": MATCH_METHOD,
                "point_tolerance_px": point_tolerance_px,
                "max_depth_m": max_depth_m,
            },
            "alignment": {
                "frames_total": len(perception_records),
                "frames_matched": 0,
                "frames_misaligned": len(perception_records),
                "mode": "unknown",
            },
            "limitations": limitations,
            "summary": None,
            "per_frame": [],
        }

    gt_by_frame: Dict[int, Dict[str, Any]] = {}
    for record in ground_truth_records:
        try:
            gt_by_frame[int(record.get("frame_id"))] = record
        except (TypeError, ValueError):
            continue

    per_frame: List[Dict[str, Any]] = []
    misaligned = 0
    aligned = 0
    for perception in perception_records:
        frame_id = _as_int(perception.get("frame_id"))
        ground_truth = gt_by_frame.get(frame_id) if frame_id is not None else None
        if ground_truth is None:
            misaligned += 1
            per_frame.append({
                "frame_id": frame_id,
                "status": "no_ground_truth_for_frame",
            })
            continue
        try:
            time_delta = abs(float(perception.get("simulation_time"))
                             - float(ground_truth.get("simulation_time")))
        except (TypeError, ValueError):
            time_delta = float("inf")
        if time_delta > 1e-6:
            misaligned += 1
            per_frame.append({
                "frame_id": frame_id,
                "status": "time_misaligned",
                "time_delta_s": time_delta if math.isfinite(time_delta) else None,
            })
            continue
        aligned += 1
        per_frame.append(_evaluate_frame(
            perception, ground_truth, camera_geom,
            float(point_tolerance_px), float(max_depth_m)))

    if aligned == 0:
        return {
            "schema_version": SCHEMA_VERSION,
            "status": "uncomputable",
            "reason": "no time-aligned frames between camera perception and ground-truth tick",
            "matching": {
                "method": MATCH_METHOD,
                "point_tolerance_px": point_tolerance_px,
                "max_depth_m": max_depth_m,
            },
            "alignment": {
                "frames_total": len(perception_records),
                "frames_matched": 0,
                "frames_misaligned": misaligned,
                "mode": "sync",
            },
            "limitations": limitations,
            "summary": None,
            "per_frame": per_frame,
        }

    totals = {group: _empty_counts() for group in ("vehicle", "pedestrian")}
    for frame in per_frame:
        counts = frame.get("counts")
        if not counts:
            continue
        for group in totals:
            for key in totals[group]:
                totals[group][key] += int(counts[group].get(key) or 0)

    any_data = any(totals[g]["gt_in_view"] or totals[g]["detections"]
                   for g in totals)
    if not any_data:
        return {
            "schema_version": SCHEMA_VERSION,
            "status": "no_data",
            "reason": "no in-view ground truth and no class-relevant detections",
            "matching": {
                "method": MATCH_METHOD,
                "point_tolerance_px": point_tolerance_px,
                "max_depth_m": max_depth_m,
            },
            "alignment": {
                "frames_total": len(perception_records),
                "frames_matched": aligned,
                "frames_misaligned": misaligned,
                "mode": "sync",
            },
            "limitations": limitations,
            "summary": None,
            "per_frame": per_frame,
        }

    summary: Dict[str, Any] = {}
    for group in ("vehicle", "pedestrian"):
        summary[group] = _metrics(**totals[group])
    overall_raw = {key: totals["vehicle"][key] + totals["pedestrian"][key]
                   for key in totals["vehicle"]}
    summary["overall"] = _metrics(**overall_raw)

    return {
        "schema_version": SCHEMA_VERSION,
        "status": "degraded" if misaligned else "ok",
        "reason": (f"{misaligned} frame(s) could not be time-aligned"
                   if misaligned else None),
        "matching": {
            "method": MATCH_METHOD,
            "point_tolerance_px": point_tolerance_px,
            "max_depth_m": max_depth_m,
            "occlusion_modeled": False,
        },
        "alignment": {
            "frames_total": len(perception_records),
            "frames_matched": aligned,
            "frames_misaligned": misaligned,
            "mode": "sync",
        },
        "limitations": limitations,
        "summary": summary,
        "per_frame": per_frame,
    }


# --------------------------------------------------------------------------- #
# 输出目录
# --------------------------------------------------------------------------- #
def unique_run_dir(base_dir: str, run_id: str) -> str:
    """创建唯一 run 目录；已存在则加后缀，绝不覆盖。"""
    base = os.path.abspath(base_dir)
    os.makedirs(base, exist_ok=True)
    candidate = os.path.join(base, run_id)
    suffix = 1
    while True:
        try:
            os.makedirs(candidate, exist_ok=False)
            return candidate
        except FileExistsError:
            suffix += 1
            candidate = os.path.join(base, f"{run_id}-{suffix}")


# --------------------------------------------------------------------------- #
# 生产感知管线（只吃画面）
# --------------------------------------------------------------------------- #
class ProductionPerceptionPipeline:
    """复用现有生产检测/跟踪入口，不读取任何 CARLA 真值。"""

    def __init__(self, config: BenchmarkConfig):
        from image_recognizer import TRAFFIC_CLASS_WHITELIST, multi_model_detect  # type: ignore
        from vehicle_tracker import VehicleTracker  # type: ignore

        self.config = config
        self._multi_model_detect = multi_model_detect
        self._whitelist = TRAFFIC_CLASS_WHITELIST
        self._configure_models(config.models)
        self.tracker = VehicleTracker(
            use_bytetrack=True,
            new_track_thresh=float(config.tracker_new_track_threshold),
            track_high_thresh=float(config.tracker_high_threshold),
        )
        self._model_info = {"sequence": [], "paths": {}}

    @staticmethod
    def _configure_models(models: Sequence[str]) -> None:
        """按 benchmark 参数设置本次进程的模型序列（不落盘、不影响后端）。"""
        try:
            import realtime_detector as runtime  # type: ignore
            runtime.RUNTIME_SETTINGS["enabled_types"] = {
                "red_light": "traffic_light" in models,
                "no_helmet": "helmet" in models,
                "lane_departure": "lane" in models,
            }
        except Exception:
            # 配置失败不阻断检测；实际生效序列会从 image_recognizer 记录。
            pass

    def process(self, frame, simulation_time: float) -> Dict[str, Any]:
        result = self._multi_model_detect(
            frame, conf_threshold=float(self.config.confidence_threshold))
        detections = result.get("all_detections") or []
        kept = []
        for det in detections:
            cls = str((det or {}).get("class_name") or "").strip().lower()
            if cls in self._whitelist:
                kept.append(det)
        height, width = frame.shape[:2]
        tracked = self.tracker.update(
            kept, int(width), int(height), frame_ts=float(simulation_time))
        return {
            "detections": kept,
            "tracked_vehicles": list((tracked or {}).values()),
            "inference_ms": result.get("duration_ms"),
        }

    def reset(self) -> None:
        reset = getattr(self.tracker, "reset", None)
        if callable(reset):
            reset()

    def model_info(self) -> Dict[str, Any]:
        try:
            from image_recognizer import ACTIVE_MODEL_SEQUENCE, MODEL_CONFIG  # type: ignore
            sequence = list(ACTIVE_MODEL_SEQUENCE)
            paths = {
                key: (MODEL_CONFIG.get(key) or {}).get("model_path")
                for key in sequence
            }
            self._model_info = {"sequence": sequence, "paths": paths}
        except Exception:
            pass
        return dict(self._model_info)


# --------------------------------------------------------------------------- #
# 运行会话
# --------------------------------------------------------------------------- #
def _acquire_frame(source: Any, config: BenchmarkConfig) -> Tuple[Any, Dict[str, Any]]:
    if config.sync:
        if not source.tick():
            raise RuntimeError("CARLA tick() failed")
        world_frame = source.get_world_frame()
        if world_frame is None:
            raise RuntimeError("CARLA world frame unavailable after tick")
        tick_frame = int(world_frame)
        frame, meta = source.wait_for_frame(
            tick_frame, timeout=float(config.frame_timeout_s))
        meta = dict(meta or {})
        meta["_world_frame"] = tick_frame
        meta.setdefault("frame", tick_frame)
        return frame, meta
    getter = getattr(source, "get_frame_with_meta", None)
    if getter is not None:
        frame, meta = getter()
        return frame, dict(meta or {})
    return source.get_frame(), {}


def _save_frame(frame: Any, run_dir: str, frame_id: int) -> None:
    try:
        import cv2  # type: ignore
        if not hasattr(frame, "shape"):
            return
        frames_dir = os.path.join(run_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        cv2.imwrite(os.path.join(frames_dir, f"frame_{frame_id:06d}.jpg"), frame)
    except Exception:
        return


def run_session(
    source: Any,
    config: BenchmarkConfig,
    output_dir: str,
    *,
    pipeline_factory=None,
) -> Dict[str, Any]:
    """执行一次 benchmark。source 只需实现 CarlaSource 的只读接口。

    source 未连接时**不生成 perception/ground_truth**，只写 run.json 的
    ``status=unavailable``，明确区分“离线测试通过”与“仿真端到端未验证”。
    """
    run_id = sanitize_run_id(config.run_id) if config.run_id else _default_run_id()
    run_dir = unique_run_dir(output_dir, run_id)
    run_path = os.path.join(run_dir, OUTPUT_FILES["run"])

    server_info = {}
    getter = getattr(source, "get_server_info", None)
    if getter is not None:
        try:
            server_info = getter() or {}
        except Exception:
            server_info = {}

    if not source.is_connected():
        metadata = build_run_metadata(
            run_id=run_id, config=config, camera_geom=None,
            scene_info=config.scene, server_info=server_info)
        metadata["status"] = "unavailable"
        metadata["reason"] = "CARLA 服务器未连接（未启动 CarlaUE4 或端口不通）"
        _write_json_atomic(run_path, metadata)
        return {"status": "unavailable", "run_dir": run_dir, "reason": metadata["reason"]}

    camera_geom = None
    try:
        camera_geom = source.get_camera_geom()
    except Exception:
        camera_geom = None

    metadata = build_run_metadata(
        run_id=run_id, config=config, camera_geom=camera_geom,
        scene_info=config.scene, server_info=server_info)
    metadata["params_digest"] = params_digest(metadata)
    _write_json_atomic(run_path, metadata)

    try:
        pipeline = (pipeline_factory(config) if pipeline_factory is not None
                    else ProductionPerceptionPipeline(config))
    except Exception as exc:  # noqa: BLE001 - 模型/跟踪器初始化失败要留痕
        metadata["status"] = "failed"
        metadata["reason"] = f"perception pipeline init failed: {type(exc).__name__}: {exc}"
        metadata["completed_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        _write_json_atomic(run_path, metadata)
        return {"status": "failed", "run_dir": run_dir, "reason": metadata["reason"]}

    perception_records: List[Dict[str, Any]] = []
    ground_truth_records: List[Dict[str, Any]] = []
    frame_failures = 0
    started = time.time()
    status = "completed"
    reason = None

    def record_frame() -> None:
        nonlocal frame_failures
        frame, meta = _acquire_frame(source, config)
        if frame is None:
            frame_failures += 1
            return
        camera_frame = _as_int(meta.get("frame"))
        tick_frame = _as_int(meta.get("_world_frame"))
        if config.sync:
            if tick_frame is None:
                try:
                    tick_frame = int(source.get_world_frame())
                except Exception:
                    tick_frame = camera_frame
            if camera_frame is None:
                camera_frame = tick_frame
            gt_frame = tick_frame if tick_frame is not None else camera_frame
            camera_time = (float(camera_frame) * float(config.dt)
                           if camera_frame is not None else None)
            gt_time = (float(gt_frame) * float(config.dt)
                       if gt_frame is not None else camera_time)
            if camera_time is None:
                camera_time = gt_time
            alignment = ("sync_camera_frame"
                         if camera_frame == tick_frame
                         else "sync_frame_mismatch")
        else:
            if camera_frame is None:
                try:
                    camera_frame = int(source.get_world_frame())
                except Exception:
                    camera_frame = len(perception_records) + 1
            gt_frame = camera_frame
            camera_time = float(time.time() - started)
            gt_time = camera_time
            alignment = "async_latest_frame"

        result = pipeline.process(frame, camera_time)
        perception_records.append(make_perception_record(
            frame_id=camera_frame,
            simulation_time=camera_time,
            detections=result.get("detections") or [],
            tracked_vehicles=result.get("tracked_vehicles") or [],
            alignment=alignment,
            inference_ms=result.get("inference_ms"),
        ))

        # 感知处理完成后再读真值；同步模式下世界在这段时间内不 tick，
        # 因此 ground truth 与 camera frame 属于同一个仿真时刻。
        actors = source.get_all_actors_state()
        lights = source.get_traffic_lights() if hasattr(source, "get_traffic_lights") else []
        ground_truth_records.append(make_ground_truth_record(
            frame_id=gt_frame,
            simulation_time=gt_time,
            world_frame=tick_frame if tick_frame is not None else gt_frame,
            actors=actors,
            traffic_lights=lights,
        ))
        if config.save_frames:
            _save_frame(frame, run_dir, camera_frame)

    try:
        for warmup_index in range(int(config.warmup_frames)):
            frame, meta = _acquire_frame(source, config)
            if frame is None:
                break
            warmup_frame = _as_int(meta.get("frame")) or _as_int(meta.get("_world_frame"))
            warmup_time = _as_float(meta.get("timestamp"))
            if warmup_time is None:
                warmup_time = float(warmup_frame or (warmup_index + 1)) * float(config.dt)
            # 预热必须真正运行模型；只推进仿真帧并不能预热 YOLO/CUDA。
            pipeline.process(frame, warmup_time)
        reset_pipeline = getattr(pipeline, "reset", None)
        if callable(reset_pipeline):
            reset_pipeline()
        for _ in range(int(config.frames)):
            record_frame()
    except KeyboardInterrupt:
        status = "interrupted"
        reason = "KeyboardInterrupt"
    except Exception as exc:  # noqa: BLE001 - 记录后由调用方决定退出码
        status = "failed"
        reason = f"{type(exc).__name__}: {exc}"

    if status == "completed" and frame_failures:
        status = "degraded"
        reason = f"{frame_failures} frame(s) returned None"

    write_jsonl(os.path.join(run_dir, OUTPUT_FILES["perception"]), perception_records)
    write_jsonl(os.path.join(run_dir, OUTPUT_FILES["ground_truth"]), ground_truth_records)

    evaluation = evaluate(
        perception_records, ground_truth_records, camera_geom,
        point_tolerance_px=float(config.match_tolerance_px),
        max_depth_m=float(config.max_depth_m))
    if not config.sync:
        evaluation["status"] = "uncomputable"
        evaluation["reason"] = "async mode: camera frame and ground-truth tick are not aligned"
        evaluation["summary"] = None
    _write_json_atomic(os.path.join(run_dir, OUTPUT_FILES["evaluation"]), evaluation)

    model_info = {}
    info_getter = getattr(pipeline, "model_info", None)
    if info_getter is not None:
        try:
            model_info = info_getter() or {}
        except Exception:
            model_info = {}
    metadata["perception"]["effective_model_sequence"] = model_info.get("sequence")
    metadata["perception"]["model_paths"] = model_info.get("paths") or {}
    try:
        metadata["actors"]["final_counts"] = source.get_actor_counts()
    except Exception:
        metadata["actors"].setdefault("final_counts", None)
    metadata["result"] = {
        "frames_captured": len(perception_records),
        "frame_failures": frame_failures,
        "elapsed_s": round(time.time() - started, 3),
        "evaluation_status": evaluation.get("status"),
    }
    metadata["status"] = status
    metadata["reason"] = reason
    metadata["completed_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    _write_json_atomic(run_path, metadata)

    return {
        "status": status,
        "run_dir": run_dir,
        "reason": reason,
        "evaluation_status": evaluation.get("status"),
        "frames_captured": len(perception_records),
    }
