#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""评估 JunctionPerception-style ray_offset 对 CARLA 接地点偏移的影响。

仅离线评估，不修改生产定位逻辑。CARLA heading / bbox dimensions 属于 oracle，
因此结果用于判断方法潜力，不能直接当成生产可达到的精度。
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


# Copied as research priors from JunctionPerception/configs/classes.yaml (MIT).
CLASS_PRIORS = {
    "car": (4.5, 1.8),
    "truck": (8.0, 2.5),
    "bus": (12.0, 2.55),
    "van": (6.0, 2.3),
    "motorcycle": (2.1, 0.8),
    "bicycle": (1.8, 0.6),
    "pedestrian": (0.5, 0.5),
}


def class_key(blueprint: str) -> str:
    name = (blueprint or "").lower()
    if "motorcycle" in name or "vespa" in name or "ninja" in name:
        return "motorcycle"
    if "bicycle" in name:
        return "bicycle"
    if "truck" in name or "carlacola" in name:
        return "truck"
    if "bus" in name:
        return "bus"
    if "van" in name:
        return "van"
    return "car"


def ray_offset(
    contact: tuple[float, float],
    length_m: float,
    width_m: float,
    heading_rad: float | None = None,
) -> tuple[float, float]:
    """JunctionPerception correct_contact_bias 的二维等价实现。"""
    x, y = float(contact[0]), float(contact[1])
    norm = math.hypot(x, y)
    if norm < 1e-9:
        return x, y
    ray_angle = math.atan2(y, x)
    direction = (x / norm, y / norm)
    if heading_rad is None:
        distance = 0.5 * float(length_m)
    else:
        angle = float(heading_rad) - ray_angle
        distance = 0.5 * (
            abs(float(length_m) * math.cos(angle))
            + abs(float(width_m) * math.sin(angle))
        )
    return x + distance * direction[0], y + distance * direction[1]


def bbox_dimensions(
    vertices: list[dict[str, Any]], actor_yaw_deg: float
) -> tuple[float, float] | None:
    if len(vertices) < 4:
        return None
    yaw = math.radians(float(actor_yaw_deg))
    forward = (math.cos(yaw), math.sin(yaw))
    lateral = (-math.sin(yaw), math.cos(yaw))
    along = []
    across = []
    for vertex in vertices:
        x, y = float(vertex["x"]), float(vertex["y"])
        along.append(x * forward[0] + y * forward[1])
        across.append(x * lateral[0] + y * lateral[1])
    return max(along) - min(along), max(across) - min(across)


def bbox_footprint_center(vertices: list[dict[str, Any]]) -> tuple[float, float] | None:
    """从 CARLA 3D bbox 最低面四角计算世界 XY footprint center（仅 GT 评测）。"""
    if len(vertices) < 4:
        return None
    try:
        points = [
            (float(vertex["x"]), float(vertex["y"]), float(vertex["z"]))
            for vertex in vertices
        ]
    except (KeyError, TypeError, ValueError):
        return None
    min_z = min(point[2] for point in points)
    bottom = [point for point in points if point[2] <= min_z + 1e-4]
    if len(bottom) < 4:
        bottom = sorted(points, key=lambda point: point[2])[:4]
    if len(bottom) < 4:
        return None
    return (
        sum(point[0] for point in bottom) / len(bottom),
        sum(point[1] for point in bottom) / len(bottom),
    )


def world_to_camera_local(
    point: tuple[float, float], camera: dict[str, Any]
) -> tuple[float, float] | None:
    """CARLA world XY -> camera-local (forward, right), matching the projection evaluator."""
    if any(camera.get(key) is None for key in ("x", "y", "yaw")):
        return None
    dx = float(point[0]) - float(camera["x"])
    dy = float(point[1]) - float(camera["y"])
    yaw = math.radians(float(camera["yaw"]))
    return (
        dx * math.cos(yaw) + dy * math.sin(yaw),
        -dx * math.sin(yaw) + dy * math.cos(yaw),
    )


def polygon_area(polygon: list[tuple[float, float]]) -> float:
    if len(polygon) < 3:
        return 0.0
    return abs(sum(
        polygon[i][0] * polygon[(i + 1) % len(polygon)][1]
        - polygon[(i + 1) % len(polygon)][0] * polygon[i][1]
        for i in range(len(polygon))
    )) * 0.5


def sort_polygon(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if len(points) < 3:
        return points
    center = (
        sum(point[0] for point in points) / len(points),
        sum(point[1] for point in points) / len(points),
    )
    return sorted(points, key=lambda point: math.atan2(point[1] - center[1], point[0] - center[0]))


def bbox_footprint_polygon(
    vertices: list[dict[str, Any]], camera: dict[str, Any]
) -> list[tuple[float, float]] | None:
    """CARLA bbox 底面四角投到 camera-local BEV；仅作为 GT polygon。"""
    if len(vertices) < 4:
        return None
    try:
        points = [
            (float(vertex["x"]), float(vertex["y"]), float(vertex["z"]))
            for vertex in vertices
        ]
    except (KeyError, TypeError, ValueError):
        return None
    bottom = sorted(points, key=lambda point: point[2])[:4]
    local = [world_to_camera_local((point[0], point[1]), camera) for point in bottom]
    if len(local) != 4 or any(point is None for point in local):
        return None
    return sort_polygon([point for point in local if point is not None])


def rectangle_polygon(
    center: tuple[float, float], length_m: float, width_m: float, heading_rad: float
) -> list[tuple[float, float]]:
    forward = (math.cos(heading_rad), math.sin(heading_rad))
    lateral = (-math.sin(heading_rad), math.cos(heading_rad))
    half_length, half_width = float(length_m) * 0.5, float(width_m) * 0.5
    return [
        (
            center[0] - half_length * forward[0] - half_width * lateral[0],
            center[1] - half_length * forward[1] - half_width * lateral[1],
        ),
        (
            center[0] + half_length * forward[0] - half_width * lateral[0],
            center[1] + half_length * forward[1] - half_width * lateral[1],
        ),
        (
            center[0] + half_length * forward[0] + half_width * lateral[0],
            center[1] + half_length * forward[1] + half_width * lateral[1],
        ),
        (
            center[0] - half_length * forward[0] + half_width * lateral[0],
            center[1] - half_length * forward[1] + half_width * lateral[1],
        ),
    ]


def _cross(a: tuple[float, float], b: tuple[float, float]) -> float:
    return a[0] * b[1] - a[1] * b[0]


def _line_intersection(
    start: tuple[float, float],
    end: tuple[float, float],
    clip_start: tuple[float, float],
    clip_end: tuple[float, float],
) -> tuple[float, float]:
    segment = (end[0] - start[0], end[1] - start[1])
    edge = (clip_end[0] - clip_start[0], clip_end[1] - clip_start[1])
    denominator = _cross(segment, edge)
    if abs(denominator) < 1e-10:
        return end
    offset = (clip_start[0] - start[0], clip_start[1] - start[1])
    t = _cross(offset, edge) / denominator
    return (start[0] + t * segment[0], start[1] + t * segment[1])


def polygon_intersection(
    subject: list[tuple[float, float]], clip: list[tuple[float, float]]
) -> list[tuple[float, float]]:
    """Sutherland–Hodgman clipping for convex CCW polygons."""
    output = list(subject)
    if len(output) < 3 or len(clip) < 3:
        return []
    for index, clip_start in enumerate(clip):
        clip_end = clip[(index + 1) % len(clip)]
        edge = (clip_end[0] - clip_start[0], clip_end[1] - clip_start[1])

        def inside(point: tuple[float, float]) -> bool:
            offset = (point[0] - clip_start[0], point[1] - clip_start[1])
            return _cross(edge, offset) >= -1e-9

        input_points = output
        output = []
        if not input_points:
            break
        previous = input_points[-1]
        previous_inside = inside(previous)
        for current in input_points:
            current_inside = inside(current)
            if current_inside:
                if not previous_inside:
                    output.append(_line_intersection(previous, current, clip_start, clip_end))
                output.append(current)
            elif previous_inside:
                output.append(_line_intersection(previous, current, clip_start, clip_end))
            previous, previous_inside = current, current_inside
    return output


def polygon_iou(
    first: list[tuple[float, float]], second: list[tuple[float, float]]
) -> float:
    area_first, area_second = polygon_area(first), polygon_area(second)
    if area_first <= 1e-9 or area_second <= 1e-9:
        return 0.0
    intersection = polygon_area(polygon_intersection(first, second))
    union = area_first + area_second - intersection
    return intersection / union if union > 1e-9 else 0.0


def estimate_track_heading(
    history: list[dict[str, Any]],
    at_time: float,
    window_seconds: float = 1.0,
    min_samples: int = 4,
    min_duration_s: float = 0.35,
    min_displacement_m: float = 0.75,
    min_speed_mps: float = 0.8,
) -> dict[str, Any]:
    """用截至当前时刻的 VehicleTracker bbox 反投影轨迹估计 camera-local heading。

    输入只允许包含 track_id 对应的时间和相机局部平面坐标；不接受 CARLA actor id、
    yaw、bbox 尺寸或速度真值。返回的 heading_rad 是运动方向估计，低速/静止时拒绝输出。
    """
    cutoff = float(at_time)
    recent = [
        point for point in history
        if float(point.get("time", float("inf"))) <= cutoff + 1e-6
        and cutoff - float(point.get("time", float("inf"))) <= float(window_seconds)
    ]
    recent.sort(key=lambda point: (float(point["time"]), int(point.get("frame_id", 0))))
    deduplicated: list[dict[str, Any]] = []
    seen_frames: set[int] = set()
    for point in recent:
        frame_id = int(point.get("frame_id", len(seen_frames)))
        if frame_id in seen_frames:
            continue
        seen_frames.add(frame_id)
        deduplicated.append(point)
    recent = deduplicated
    if len(recent) < int(min_samples):
        return {"status": "insufficient_history", "heading_rad": None, "samples": len(recent)}

    times = [float(point["time"]) for point in recent]
    forward = [float(point["forward"]) for point in recent]
    right = [float(point["right"]) for point in recent]
    duration = times[-1] - times[0]
    displacement = math.hypot(forward[-1] - forward[0], right[-1] - right[0])
    if duration < float(min_duration_s):
        return {
            "status": "insufficient_duration", "heading_rad": None,
            "samples": len(recent), "duration_s": duration, "displacement_m": displacement,
        }

    mean_t = statistics.mean(times)
    mean_forward = statistics.mean(forward)
    mean_right = statistics.mean(right)
    denominator = sum((value - mean_t) ** 2 for value in times)
    if denominator <= 1e-9:
        return {"status": "insufficient_time_variance", "heading_rad": None, "samples": len(recent)}
    velocity_forward = sum(
        (t - mean_t) * (value - mean_forward) for t, value in zip(times, forward)
    ) / denominator
    velocity_right = sum(
        (t - mean_t) * (value - mean_right) for t, value in zip(times, right)
    ) / denominator
    speed = math.hypot(velocity_forward, velocity_right)
    if displacement < float(min_displacement_m) or speed < float(min_speed_mps):
        return {
            "status": "low_motion", "heading_rad": None, "samples": len(recent),
            "duration_s": duration, "displacement_m": displacement, "speed_mps": speed,
        }

    heading = math.atan2(velocity_right, velocity_forward)
    residuals = [
        math.hypot(
            forward[i] - (mean_forward + velocity_forward * (times[i] - mean_t)),
            right[i] - (mean_right + velocity_right * (times[i] - mean_t)),
        )
        for i in range(len(recent))
    ]
    return {
        "status": "estimated",
        "heading_rad": heading,
        "samples": len(recent),
        "duration_s": duration,
        "displacement_m": displacement,
        "speed_mps": speed,
        "fit_rms_m": math.sqrt(statistics.mean(value * value for value in residuals)),
    }


def summarize_footprint_iou(samples: list[dict[str, Any]], key: str) -> dict[str, Any]:
    values = [
        float(sample["footprint_iou_variants"][key])
        for sample in samples
        if sample.get("footprint_iou_variants", {}).get(key) is not None
    ]
    ordered = sorted(values)
    p10 = ordered[max(0, math.ceil(0.10 * len(ordered)) - 1)] if ordered else None
    return {
        "samples": len(values),
        "median_iou": statistics.median(values) if values else None,
        "p10_iou": p10,
    }


def summarize_footprint_reference(samples: list[dict[str, Any]], key: str) -> dict[str, Any]:
    errors = [
        float(sample["variants"][key]["error_to_footprint_center_m"])
        for sample in samples
        if sample.get("target_footprint_center") is not None
        and sample["variants"][key].get("error_to_footprint_center_m") is not None
    ]
    ordered = sorted(errors)
    p90 = ordered[min(len(ordered) - 1, math.ceil(0.90 * len(ordered)) - 1)] if ordered else None
    return {
        "samples": len(errors),
        "median_error_m": statistics.median(errors) if errors else None,
        "p90_error_m": p90,
    }


def summarize(samples: list[dict[str, Any]], key: str) -> dict[str, Any]:
    residuals = [float(s["variants"][key]["error_m"]) for s in samples]
    forward = [float(s["variants"][key]["forward_bias_m"]) for s in samples]
    lateral = [float(s["variants"][key]["lateral_bias_m"]) for s in samples]
    ordered = sorted(residuals)
    p90 = ordered[min(len(ordered) - 1, math.ceil(0.90 * len(ordered)) - 1)] if ordered else None
    return {
        "samples": len(samples),
        "median_error_m": statistics.median(residuals) if residuals else None,
        "p90_error_m": p90,
        "median_forward_bias_m": statistics.median(forward) if forward else None,
        "median_lateral_bias_m": statistics.median(lateral) if lateral else None,
    }


def analyze(run_dir: Path) -> dict[str, Any]:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    projection = json.loads((run_dir / "world_projection_eval.json").read_text(encoding="utf-8"))
    gt_records = [
        json.loads(line) for line in (run_dir / "ground_truth.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    camera = (run.get("camera") or {}).get("geom") or {}
    gt_by_frame = {int(r["frame_id"]): r for r in gt_records if r.get("frame_id") is not None}
    samples: list[dict[str, Any]] = []
    fitted_terms: dict[str, list[tuple[float, float]]] = defaultdict(list)
    # 从所有 perception 帧的 tracked_vehicles 轨迹建表，不使用 CARLA 匹配结果筛选轨迹点。
    # heading estimator 只接收 track_id、时间和 tracker bbox 反投影坐标。
    track_histories: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in projection.get("tracker_trajectory_samples") or []:
        track_id = item.get("track_id")
        if track_id is None:
            continue
        track_histories[str(track_id)].append({
            "frame_id": int(item["frame_id"]),
            "time": float(item["simulation_time"]),
            "forward": float(item["tracker_forward_m"]),
            "right": float(item["tracker_right_m"]),
        })

    for raw in projection.get("position_samples") or []:
        frame = gt_by_frame.get(int(raw["frame_id"]))
        if frame is None:
            continue
        actor = next((a for a in frame.get("actors") or [] if int(a.get("id", -1)) == int(raw["actor_id"])), None)
        if actor is None:
            continue
        blueprint = str(actor.get("blueprint") or raw.get("blueprint") or "")
        gt_cls = class_key(blueprint)
        detection_class = str(raw.get("detection_class") or "")
        predicted_cls = class_key(detection_class) if detection_class else "car"
        gt_length, gt_width = CLASS_PRIORS[gt_cls]
        predicted_length, predicted_width = CLASS_PRIORS[predicted_cls]
        contact = (float(raw["predicted_forward_m"]), float(raw["predicted_right_m"]))
        track_id = str(raw["track_id"]) if raw.get("track_id") is not None else None
        heading_estimate = estimate_track_heading(
            track_histories.get(track_id, []), float(raw["simulation_time"])
        ) if track_id is not None else {
            "status": "untracked", "heading_rad": None, "samples": 0
        }
        estimated_heading = heading_estimate.get("heading_rad")
        target = (float(raw["actor_forward_m"]), float(raw["actor_right_m"]))
        actor_yaw = float((actor.get("rotation") or {}).get("yaw") or 0.0)
        heading_local = math.radians(actor_yaw - float(camera.get("yaw") or 0.0))
        vertices = actor.get("bbox_world_vertices") or []
        actual_dims = bbox_dimensions(vertices, actor_yaw)
        if actual_dims is None:
            actual_dims = (gt_length, gt_width)
        footprint_world_center = bbox_footprint_center(vertices)
        footprint_center = (
            world_to_camera_local(footprint_world_center, camera)
            if footprint_world_center is not None else None
        )
        footprint_polygon = bbox_footprint_polygon(vertices, camera)
        variants = {
            "raw_bottom_center": contact,
            "gt_class_prior_no_heading": ray_offset(contact, gt_length, gt_width, None),
            "predicted_class_prior_no_heading": ray_offset(contact, predicted_length, predicted_width, None),
            "predicted_class_prior_half_scale_no_heading": ray_offset(
                contact, predicted_length * 0.5, predicted_width * 0.5, None
            ),
            "gt_class_prior_oracle_heading": ray_offset(contact, gt_length, gt_width, heading_local),
            "carla_bbox_oracle_heading": ray_offset(contact, actual_dims[0], actual_dims[1], heading_local),
        }
        row: dict[str, Any] = {
            "frame_id": int(raw["frame_id"]),
            "actor_id": int(raw["actor_id"]),
            "blueprint": blueprint,
            "ground_truth_class": gt_cls,
            "detection_class": detection_class,
            "predicted_class_prior": predicted_cls,
            "ground_truth_class_prior_length_m": gt_length,
            "ground_truth_class_prior_width_m": gt_width,
            "predicted_class_prior_length_m": predicted_length,
            "predicted_class_prior_width_m": predicted_width,
            "carla_bbox_length_m": actual_dims[0],
            "carla_bbox_width_m": actual_dims[1],
            "contact": contact,
            "target_actor_origin": target,
            "target_footprint_center": footprint_center,
            "track_id": track_id,
            "track_match_iou": raw.get("track_match_iou"),
            "actor_velocity_mps_for_evaluation_only": float(actor.get("velocity") or 0.0),
            "heading_estimate": heading_estimate,
            "variants": {},
            "footprint_iou_variants": {},
        }
        ray_norm = math.hypot(*contact)
        if ray_norm > 1e-9:
            ray_dir = (contact[0] / ray_norm, contact[1] / ray_norm)
            raw_projection_error = (
                (target[0] - contact[0]) * ray_dir[0]
                + (target[1] - contact[1]) * ray_dir[1]
            )
        else:
            raw_projection_error = 0.0
        prior_distance = math.hypot(
            variants["predicted_class_prior_no_heading"][0] - contact[0],
            variants["predicted_class_prior_no_heading"][1] - contact[1],
        )
        if prior_distance > 1e-9:
            fitted_terms[predicted_cls].append((raw_projection_error, prior_distance))

        for name, point in variants.items():
            dx = point[0] - target[0]
            dy = point[1] - target[1]
            row["variants"][name] = {
                "point": point,
                "forward_bias_m": dx,
                "lateral_bias_m": dy,
                "error_m": math.hypot(dx, dy),
                "error_to_footprint_center_m": (
                    math.hypot(point[0] - footprint_center[0], point[1] - footprint_center[1])
                    if footprint_center is not None else None
                ),
            }
        if estimated_heading is not None:
            heading_error = abs(
                (estimated_heading - heading_local + math.pi) % (2.0 * math.pi) - math.pi
            )
            row["heading_error_deg_for_evaluation_only"] = math.degrees(heading_error)
        else:
            row["heading_error_deg_for_evaluation_only"] = None

        if footprint_polygon is not None:
            shape_candidates = {
                "raw_center_yolo_dims_oracle_heading": rectangle_polygon(
                    contact, predicted_length, predicted_width, heading_local
                ),
                "half_scale_center_yolo_dims_oracle_heading": rectangle_polygon(
                    variants["predicted_class_prior_half_scale_no_heading"],
                    predicted_length, predicted_width, heading_local,
                ),
                "footprint_center_yolo_dims_oracle_heading": rectangle_polygon(
                    footprint_center or contact, predicted_length, predicted_width, heading_local
                ),
                "raw_center_carla_dims_oracle_heading": rectangle_polygon(
                    contact, actual_dims[0], actual_dims[1], heading_local
                ),
                "half_scale_center_carla_dims_oracle_heading": rectangle_polygon(
                    variants["predicted_class_prior_half_scale_no_heading"],
                    actual_dims[0], actual_dims[1], heading_local,
                ),
                "raw_center_yolo_dims_estimated_heading": (
                    rectangle_polygon(contact, predicted_length, predicted_width, estimated_heading)
                    if estimated_heading is not None else None
                ),
                "half_scale_center_yolo_dims_estimated_heading": (
                    rectangle_polygon(
                        variants["predicted_class_prior_half_scale_no_heading"],
                        predicted_length, predicted_width, estimated_heading,
                    ) if estimated_heading is not None else None
                ),
            }
            row["footprint_iou_variants"] = {
                name: polygon_iou(polygon, footprint_polygon)
                for name, polygon in shape_candidates.items() if polygon is not None
            }
        samples.append(row)

    variant_names = (
        "raw_bottom_center",
        "gt_class_prior_no_heading",
        "predicted_class_prior_no_heading",
        "predicted_class_prior_half_scale_no_heading",
        "gt_class_prior_oracle_heading",
        "carla_bbox_oracle_heading",
    )
    summary = {name: summarize(samples, name) for name in variant_names}
    by_class: dict[str, Any] = {}
    for cls in sorted({s["ground_truth_class"] for s in samples}):
        subset = [s for s in samples if s["ground_truth_class"] == cls]
        by_class[cls] = {name: summarize(subset, name) for name in variant_names}
    footprint_summary = {
        name: summarize_footprint_reference(samples, name) for name in variant_names
    }
    footprint_by_class: dict[str, Any] = {}
    footprint_iou_names = (
        "raw_center_yolo_dims_oracle_heading",
        "half_scale_center_yolo_dims_oracle_heading",
        "footprint_center_yolo_dims_oracle_heading",
        "raw_center_carla_dims_oracle_heading",
        "half_scale_center_carla_dims_oracle_heading",
        "raw_center_yolo_dims_estimated_heading",
        "half_scale_center_yolo_dims_estimated_heading",
    )
    footprint_iou_summary = {
        name: summarize_footprint_iou(samples, name) for name in footprint_iou_names
    }
    heading_covered = [
        sample for sample in samples
        if sample.get("heading_estimate", {}).get("status") == "estimated"
    ]
    paired_iou_keys = (
        "raw_center_yolo_dims_oracle_heading",
        "half_scale_center_yolo_dims_oracle_heading",
        "raw_center_yolo_dims_estimated_heading",
        "half_scale_center_yolo_dims_estimated_heading",
    )
    paired_footprint_iou_summary = {
        name: summarize_footprint_iou(heading_covered, name) for name in paired_iou_keys
    }
    heading_errors = [
        float(sample["heading_error_deg_for_evaluation_only"])
        for sample in heading_covered
        if sample.get("heading_error_deg_for_evaluation_only") is not None
    ]
    moving_gt_samples = [
        sample for sample in samples
        if float(sample.get("actor_velocity_mps_for_evaluation_only") or 0.0) >= 0.8
    ]
    moving_gt_estimated = [
        sample for sample in moving_gt_samples
        if sample.get("heading_estimate", {}).get("status") == "estimated"
    ]
    moving_heading_errors = [
        float(sample["heading_error_deg_for_evaluation_only"])
        for sample in moving_gt_estimated
        if sample.get("heading_error_deg_for_evaluation_only") is not None
    ]
    heading_speeds = [
        float(sample["heading_estimate"]["speed_mps"])
        for sample in heading_covered
        if sample.get("heading_estimate", {}).get("speed_mps") is not None
    ]
    heading_status_counts: dict[str, int] = defaultdict(int)
    for sample in samples:
        heading_status_counts[str(sample.get("heading_estimate", {}).get("status", "unknown"))] += 1
    heading_estimation_summary = {
        "total_samples": len(samples),
        "track_matched_samples": sum(1 for sample in samples if sample.get("track_id") is not None),
        "estimated_samples": len(heading_covered),
        "coverage_over_all_samples": len(heading_covered) / len(samples) if samples else 0.0,
        "coverage_over_track_matched_samples": (
            len(heading_covered) / sum(1 for sample in samples if sample.get("track_id") is not None)
            if any(sample.get("track_id") is not None for sample in samples) else 0.0
        ),
        "moving_ground_truth_samples_at_or_above_0_8mps": len(moving_gt_samples),
        "moving_ground_truth_estimated_samples": len(moving_gt_estimated),
        "coverage_over_moving_ground_truth_samples": (
            len(moving_gt_estimated) / len(moving_gt_samples) if moving_gt_samples else 0.0
        ),
        "median_absolute_heading_error_deg_on_moving_samples": (
            statistics.median(moving_heading_errors) if moving_heading_errors else None
        ),
        "p90_absolute_heading_error_deg_on_moving_samples": (
            sorted(moving_heading_errors)[min(len(moving_heading_errors) - 1, math.ceil(0.90 * len(moving_heading_errors)) - 1)]
            if moving_heading_errors else None
        ),
        "status_counts": dict(heading_status_counts),
        "median_estimated_speed_mps": statistics.median(heading_speeds) if heading_speeds else None,
        "median_absolute_heading_error_deg_vs_carla_oracle": (
            statistics.median(heading_errors) if heading_errors else None
        ),
        "p90_absolute_heading_error_deg_vs_carla_oracle": (
            sorted(heading_errors)[min(len(heading_errors) - 1, math.ceil(0.90 * len(heading_errors)) - 1)]
            if heading_errors else None
        ),
        "estimator_inputs": "all perception-frame VehicleTracker track_id + tracker bbox bottom-center projected to camera-local ground plane; independent of CARLA GT matching; causal 1.0s window",
        "parameters": {
            "window_seconds": 1.0, "min_samples": 4, "min_duration_s": 0.35,
            "min_displacement_m": 0.75, "min_speed_mps": 0.8,
        },
    }
    for cls in sorted({s["ground_truth_class"] for s in samples}):
        subset = [s for s in samples if s["ground_truth_class"] == cls]
        footprint_by_class[cls] = {
            name: summarize_footprint_reference(subset, name) for name in variant_names
        }

    fitted_alpha = {}
    for cls, pairs in fitted_terms.items():
        denominator = sum(d * d for _, d in pairs)
        alpha = sum(target * distance for target, distance in pairs) / denominator if denominator else None
        fitted_alpha[cls] = {
            "in_sample_alpha": alpha,
            "samples": len(pairs),
            "warning": "same-run fit; diagnostic only, not a validated production parameter",
        }

    return {
        "schema_version": "1.0",
        "run_id": run.get("run_id"),
        "source": "JunctionPerception correct_contact_bias / configs/classes.yaml (MIT); predicted-class variants use matched YOLO class labels.",
        "camera_geometry": camera,
        "sample_count": len(samples),
        "summary": summary,
        "per_class": by_class,
        "footprint_reference": "camera-local forward/right coordinates of mean XY of the four lowest CARLA 3D-bbox vertices; oracle evaluation only",
        "footprint_reference_summary": footprint_summary,
        "footprint_reference_per_class": footprint_by_class,
        "footprint_iou_reference": "CARLA 3D bbox bottom-face polygon in camera-local BEV; estimated prediction heading comes only from VehicleTracker track trajectories, CARLA heading is retained solely as an oracle upper bound and evaluation reference",
        "footprint_iou_summary": footprint_iou_summary,
        "paired_footprint_iou_summary": paired_footprint_iou_summary,
        "heading_estimation": heading_estimation_summary,
        "in_sample_fit": fitted_alpha,
        "samples": samples,
        "limitations": [
            "CARLA actor heading and bbox dimensions are oracle values unavailable to the live detector.",
            "Estimated heading is the motion direction from causal VehicleTracker track bbox bottom-center ground-plane positions; stationary/slow tracks are intentionally left unknown.",
            "VehicleTracker trajectory observations are built from every perception record's tracked_vehicles before any CARLA GT matching; only the final evaluation rows use GT to score the estimated heading and footprint IoU.",
            "The heading angular error uses CARLA yaw only as an offline evaluation metric; CARLA yaw is not passed to the heading estimator or estimated-heading footprint candidates.",
            "The actor origin and image bbox bottom-center are different physical reference points.",
            "Class dimensions are generic priors from JunctionPerception; the in-sample fitted alpha is not validated.",
            "Ground-truth-class and predicted-class priors are shown separately; CARLA truth class is not available to production inference.",
            "No production code or default calibration behavior is changed by this script.",
            "Results are limited to the selected CARLA camera and scene.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Contact-point offset experiment: {report.get('run_id')}",
        "",
        f"- Samples: {report['sample_count']}",
        "- Formula source: JunctionPerception correct_contact_bias / configs/classes.yaml (MIT)",
        "- GT class and matched YOLO detection class are evaluated separately; half-scale is a research variant, not a production default.",
        "",
        "## Overall comparison",
        "",
        "| Variant | Median error | P90 error | Median forward bias | Median lateral bias |",
        "|---|---:|---:|---:|---:|",
    ]
    labels = {
        "raw_bottom_center": "Raw bottom-center",
        "gt_class_prior_no_heading": "GT class prior, no heading",
        "predicted_class_prior_no_heading": "YOLO class prior, no heading",
        "predicted_class_prior_half_scale_no_heading": "YOLO class prior, half scale, no heading",
        "gt_class_prior_oracle_heading": "GT class prior + CARLA heading",
        "carla_bbox_oracle_heading": "CARLA bbox dimensions + CARLA heading (oracle)",
    }
    for key, value in report["summary"].items():
        lines.append(
            f"| {labels[key]} | {value['median_error_m']:.3f} m | {value['p90_error_m']:.3f} m "
            f"| {value['median_forward_bias_m']:.3f} m | {value['median_lateral_bias_m']:.3f} m |"
        )
    lines += ["", "## Per-class comparison", "",
              "| Class | Variant | Median error | P90 | Forward bias | Lateral bias |",
              "|---|---|---:|---:|---:|---:|"]
    for cls, variants in report["per_class"].items():
        for key, value in variants.items():
            lines.append(
                f"| {cls} | {labels[key]} | {value['median_error_m']:.3f} m "
                f"| {value['p90_error_m']:.3f} m | {value['median_forward_bias_m']:.3f} m "
                f"| {value['median_lateral_bias_m']:.3f} m |"
            )
    iou_labels = {
        "raw_center_yolo_dims_oracle_heading": "Raw center + YOLO class dimensions + CARLA heading (oracle)",
        "half_scale_center_yolo_dims_oracle_heading": "Half-scale center + YOLO class dimensions + CARLA heading (oracle)",
        "footprint_center_yolo_dims_oracle_heading": "GT footprint center + YOLO class dimensions + CARLA heading (oracle)",
        "raw_center_carla_dims_oracle_heading": "Raw center + CARLA bbox dimensions + heading (oracle)",
        "half_scale_center_carla_dims_oracle_heading": "Half-scale center + CARLA bbox dimensions + heading (oracle)",
        "raw_center_yolo_dims_estimated_heading": "Raw center + YOLO dimensions + VehicleTracker heading",
        "half_scale_center_yolo_dims_estimated_heading": "Half-scale center + YOLO dimensions + VehicleTracker heading",
    }
    heading = report["heading_estimation"]
    median_heading_error = heading["median_absolute_heading_error_deg_vs_carla_oracle"]
    p90_heading_error = heading["p90_absolute_heading_error_deg_vs_carla_oracle"]
    lines += [
        "",
        "## VehicleTracker heading estimation",
        "",
        f"- 有效估计：{heading['estimated_samples']} / {heading['total_samples']} ({heading['coverage_over_all_samples']:.1%})",
        f"- 有 track_id 的样本：{heading['track_matched_samples']}；状态分布：{heading['status_counts']}",
        f"- 估计速度中位数：{heading['median_estimated_speed_mps']:.3f} m/s" if heading["median_estimated_speed_mps"] is not None else "- 估计速度中位数：n/a",
        f"- 相对 CARLA yaw 的角度误差中位数：{median_heading_error:.1f}°" if median_heading_error is not None else "- 相对 CARLA yaw 的角度误差中位数：n/a",
        f"- 相对 CARLA yaw 的角度误差 P90：{p90_heading_error:.1f}°" if p90_heading_error is not None else "- 相对 CARLA yaw 的角度误差 P90：n/a",
        "- 估计器只读取 track_id 与 tracker bbox 底边中点的相机局部米制轨迹；CARLA yaw 仅用于离线角度误差审计。",
        f"- 仅看 CARLA 真值速度 ≥0.8 m/s 的样本：覆盖率 {heading['coverage_over_moving_ground_truth_samples']:.1%} ({heading['moving_ground_truth_estimated_samples']}/{heading['moving_ground_truth_samples_at_or_above_0_8mps']})",
        f"- 运动样本朝向误差：中位数 {heading['median_absolute_heading_error_deg_on_moving_samples']:.2f}°，P90 {heading['p90_absolute_heading_error_deg_on_moving_samples']:.2f}°" if heading["median_absolute_heading_error_deg_on_moving_samples"] is not None else "- 运动样本朝向误差：n/a",
        "",
        "## BEV footprint polygon IoU（VehicleTracker heading vs CARLA oracle）",
        "",
        "| Variant | Samples | Median IoU | P10 IoU |",
        "|---|---:|---:|---:|",
    ]
    for key, value in report["footprint_iou_summary"].items():
        median = f"{value['median_iou']:.3f}" if value["median_iou"] is not None else "n/a"
        p10 = f"{value['p10_iou']:.3f}" if value["p10_iou"] is not None else "n/a"
        lines.append(f"| {iou_labels[key]} | {value['samples']} | {median} | {p10} |")
    lines += [
        "",
        "### Paired comparison（仅保留 heading 可估计的同一批样本）",
        "",
        "| Variant | Samples | Median IoU | P10 IoU |",
        "|---|---:|---:|---:|",
    ]
    for key, value in report["paired_footprint_iou_summary"].items():
        median = f"{value['median_iou']:.3f}" if value["median_iou"] is not None else "n/a"
        p10 = f"{value['p10_iou']:.3f}" if value["p10_iou"] is not None else "n/a"
        lines.append(f"| {iou_labels[key]} | {value['samples']} | {median} | {p10} |")
    lines += ["", "## CARLA footprint-center reference (oracle)", "",
              "The same estimated points are also compared with the mean XY of the four lowest CARLA 3D-bbox vertices. This is a ground-truth-only reference, not a live inference input.",
              "",
              "| Variant | Samples | Median error | P90 error |",
              "|---|---:|---:|---:|"]
    for key, value in report["footprint_reference_summary"].items():
        median = f"{value['median_error_m']:.3f} m" if value["median_error_m"] is not None else "n/a"
        p90 = f"{value['p90_error_m']:.3f} m" if value["p90_error_m"] is not None else "n/a"
        lines.append(f"| {labels[key]} | {value['samples']} | {median} | {p90} |")
    lines += ["", "## In-sample scale factors", ""]
    for cls, value in report["in_sample_fit"].items():
        lines.append(f"- {cls}: alpha={value['in_sample_alpha']:.3f} over {value['samples']} samples (diagnostic only)")
    lines += ["", "## Limitations", ""] + [f"- {x}" for x in report["limitations"]]
    lines += ["", "## Decision", "",
              "Do not deploy an offset factor from this report directly. Use the result to choose a candidate correction, "
              "then fit on one CARLA seed/scene and validate on held-out scenes, distances, vehicle classes and real-video samples.", ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate contact-point to footprint-center correction")
    parser.add_argument("--run-dir", required=True)
    args = parser.parse_args()
    run_dir = Path(args.run_dir).expanduser().resolve()
    report = analyze(run_dir)
    json_path = run_dir / "contact_offset_eval.json"
    md_path = run_dir / "contact_offset_eval.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({
        "json": str(json_path),
        "markdown": str(md_path),
        "summary": report["summary"],
        "per_class": report["per_class"],
        "in_sample_fit": report["in_sample_fit"],
        "heading_estimation": report["heading_estimation"],
        "footprint_iou_summary": report["footprint_iou_summary"],
        "paired_footprint_iou_summary": report["paired_footprint_iou_summary"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
