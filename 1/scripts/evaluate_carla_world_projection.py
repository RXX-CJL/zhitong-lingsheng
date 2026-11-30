#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""对 CARLA benchmark 输出进行相机几何反投影与米制轨迹速度评估。

注意：bbox bottom-center 是可见接地点近似值，CARLA actor transform 是 actor 原点。
两者的位置残差包含车身几何/接地点偏移，不能直接解释为纯相机标定误差。
速度比较使用同一时间窗内的位置线性回归，避免逐帧检测框抖动放大速度噪声。
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np

API_DIR = Path(__file__).resolve().parents[1] / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from speed_calibration import SpeedCalibrator  # noqa: E402


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def world_to_camera_local(location: dict[str, Any], camera: dict[str, Any]) -> tuple[float, float]:
    """CARLA world XY -> camera local (forward, right), matching make_unprojector."""
    dx = float(location["x"]) - float(camera["x"])
    dy = float(location["y"]) - float(camera["y"])
    yaw = math.radians(float(camera["yaw"]))
    forward = dx * math.cos(yaw) + dy * math.sin(yaw)
    right = -dx * math.sin(yaw) + dy * math.cos(yaw)
    return forward, right


def bbox_iou(a: list[float], b: list[float]) -> float:
    if len(a) < 4 or len(b) < 4:
        return 0.0
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 1e-9 else 0.0


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(float(x) for x in values)
    index = min(len(ordered) - 1, max(0, math.ceil(p * len(ordered)) - 1))
    return ordered[index]


def fit_planar_speed(points: list[tuple[float, float, float]]) -> float | None:
    """对 (time, forward_m, right_m) 做最小二乘直线拟合，返回平面速度 m/s。"""
    if len(points) < 3:
        return None
    times = np.asarray([p[0] for p in points], dtype=float)
    if float(times.max() - times.min()) <= 1e-6:
        return None
    forward = np.asarray([p[1] for p in points], dtype=float)
    right = np.asarray([p[2] for p in points], dtype=float)
    vx = float(np.polyfit(times, forward, 1)[0])
    vy = float(np.polyfit(times, right, 1)[0])
    return math.hypot(vx, vy)


def project_tracker_trajectories(
    perception_records: list[dict[str, Any]],
    unproject,
) -> list[dict[str, Any]]:
    """Project every VehicleTracker bbox bottom-center, independently of CARLA GT matching."""
    observations: list[dict[str, Any]] = []
    for record in perception_records:
        frame_id = record.get("frame_id")
        if frame_id is None:
            continue
        simulation_time = float(record.get("simulation_time") or 0.0)
        for track in record.get("tracked_vehicles") or []:
            track_id = track.get("track_id", track.get("id"))
            try:
                bbox = [float(value) for value in (track.get("bbox") or [])[:4]]
            except (TypeError, ValueError):
                continue
            if track_id is None or len(bbox) != 4:
                continue
            point = unproject((bbox[0] + bbox[2]) / 2.0, bbox[3])
            if point is None:
                continue
            observations.append({
                "frame_id": int(frame_id),
                "simulation_time": simulation_time,
                "track_id": str(track_id),
                "class_name": str(track.get("class_name") or ""),
                "tracker_forward_m": float(point[0]),
                "tracker_right_m": float(point[1]),
            })
    return observations


def analyze_run(run_dir: Path, min_track_iou: float = 0.1, min_track_samples: int = 10) -> dict[str, Any]:
    run = read_json(run_dir / "run.json")
    evaluation = read_json(run_dir / "evaluation.json")
    perception = read_jsonl(run_dir / "perception.jsonl")
    ground_truth = read_jsonl(run_dir / "ground_truth.jsonl")
    geom = (run.get("camera") or {}).get("geom") or {}
    required = ("x", "y", "z", "pitch", "yaw", "width", "height", "fov")
    missing = [key for key in required if geom.get(key) is None]
    if missing:
        raise ValueError(f"run.json camera geometry missing fields: {missing}")

    scene = {
        "frame_width": int(geom["width"]),
        "frame_height": int(geom["height"]),
        "camera_height_m": float(geom["z"]),
        "camera_pitch_deg": float(geom["pitch"]),
        "fov_deg": float(geom["fov"]),
        "camera_yaw_deg": float(geom["yaw"]),
        "camera_world_x": float(geom["x"]),
        "camera_world_y": float(geom["y"]),
    }
    calibrator = SpeedCalibrator(
        scene, frame_width=scene["frame_width"], frame_height=scene["frame_height"]
    )
    if calibrator.unproject is None:
        raise ValueError(f"camera geometry could not construct unprojector: {calibrator.warnings}")

    perception_by_frame = {int(r["frame_id"]): r for r in perception if r.get("frame_id") is not None}
    gt_by_frame = {int(r["frame_id"]): r for r in ground_truth if r.get("frame_id") is not None}

    position_samples: list[dict[str, Any]] = []
    # 轨迹从完整 tracked_vehicles 构建，绝不依赖 CARLA GT 匹配结果筛选观测。
    tracker_trajectory_samples = project_tracker_trajectories(perception, calibrator.unproject)

    track_actor_counts: dict[str, Counter] = defaultdict(Counter)
    track_points: dict[tuple[str, int], list[tuple[float, float, float, float, float, float]]] = defaultdict(list)

    for frame_eval in evaluation.get("per_frame") or []:
        if frame_eval.get("status") is not None or frame_eval.get("frame_id") is None:
            continue
        frame_id = int(frame_eval["frame_id"])
        p_record = perception_by_frame.get(frame_id)
        gt_record = gt_by_frame.get(frame_id)
        if p_record is None or gt_record is None:
            continue
        actors = {
            int(actor["id"]): actor
            for actor in (gt_record.get("actors") or [])
            if actor.get("id") is not None
        }
        simulation_time = float(p_record.get("simulation_time") or 0.0)

        for match in frame_eval.get("matches") or []:
            try:
                actor_id = int(match["gt_id"])
                actor = actors[actor_id]
                det_index = int(match["det_index"])
                det = (p_record.get("detections") or [])[det_index]
                bbox = [float(v) for v in (det.get("bbox") or match.get("bbox") or [])[:4]]
                if len(bbox) < 4:
                    continue
                u = (bbox[0] + bbox[2]) / 2.0
                v = bbox[3]
                projected = calibrator.unproject(u, v)
                if projected is None:
                    continue
                target = world_to_camera_local(actor["location"], geom)
                dx = float(projected[0]) - target[0]
                dy = float(projected[1]) - target[1]
                sample = {
                    "frame_id": frame_id,
                    "simulation_time": simulation_time,
                    "actor_id": actor_id,
                    "blueprint": str(actor.get("blueprint") or actor.get("type") or ""),
                    "detection_class": str(det.get("class_name") or ""),
                    "detection_confidence": float(det.get("confidence") or 0.0),
                    "predicted_forward_m": float(projected[0]),
                    "predicted_right_m": float(projected[1]),
                    "actor_forward_m": float(target[0]),
                    "actor_right_m": float(target[1]),
                    "forward_bias_m": dx,
                    "lateral_bias_m": dy,
                    "actor_origin_residual_m": math.hypot(dx, dy),
                    "track_id": None,
                    "track_match_iou": None,
                }

                # 将同帧检测框与 VehicleTracker 输出框做 IoU 关联。
                # 朝向估计只使用 track_id + tracker bbox 反投影轨迹，不读取 CARLA actor 真值。
                best_track = None
                best_iou = 0.0
                for track in p_record.get("tracked_vehicles") or []:
                    track_bbox = track.get("bbox") or []
                    iou = bbox_iou(bbox, [float(x) for x in track_bbox[:4]])
                    if iou > best_iou:
                        best_iou, best_track = iou, track
                if best_track is not None and best_iou >= min_track_iou:
                    track_id = str(best_track.get("track_id", best_track.get("id")))
                    sample["track_id"] = track_id
                    sample["track_match_iou"] = float(best_iou)
                    track_actor_counts[track_id][actor_id] += 1
                    track_points[(track_id, actor_id)].append((
                        simulation_time,
                        float(projected[0]), float(projected[1]),
                        float(target[0]), float(target[1]),
                        float(actor.get("velocity") or 0.0),
                    ))
                position_samples.append(sample)
            except (KeyError, IndexError, TypeError, ValueError):
                continue

    residuals = [s["actor_origin_residual_m"] for s in position_samples]
    forward_bias = [s["forward_bias_m"] for s in position_samples]
    lateral_bias = [s["lateral_bias_m"] for s in position_samples]
    per_actor: dict[str, Any] = {}
    grouped: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for sample in position_samples:
        grouped[int(sample["actor_id"])].append(sample)
    for actor_id, samples in grouped.items():
        per_actor[str(actor_id)] = {
            "blueprint": samples[0]["blueprint"],
            "samples": len(samples),
            "median_actor_origin_residual_m": statistics.median(s["actor_origin_residual_m"] for s in samples),
            "p90_actor_origin_residual_m": percentile([s["actor_origin_residual_m"] for s in samples], 0.90),
            "median_forward_bias_m": statistics.median(s["forward_bias_m"] for s in samples),
            "median_lateral_bias_m": statistics.median(s["lateral_bias_m"] for s in samples),
        }

    track_associations: dict[str, Any] = {}
    track_speed: dict[str, Any] = {}
    for track_id, counts in track_actor_counts.items():
        dominant_actor, dominant_count = counts.most_common(1)[0]
        total = sum(counts.values())
        track_associations[track_id] = {
            "actor_id": dominant_actor,
            "matched_observations": total,
            "dominant_actor_observations": dominant_count,
            "purity": dominant_count / total if total else None,
            "actor_vote_counts": {str(k): v for k, v in counts.items()},
        }

    for (track_id, actor_id), points in track_points.items():
        points.sort(key=lambda p: p[0])
        predicted_points = [(p[0], p[1], p[2]) for p in points]
        gt_points = [(p[0], p[3], p[4]) for p in points]
        if len(points) < min_track_samples:
            continue
        predicted_speed = fit_planar_speed(predicted_points)
        gt_speed = fit_planar_speed(gt_points)
        if predicted_speed is None or gt_speed is None:
            continue
        gt_velocity_median = statistics.median(p[5] for p in points)
        track_speed[f"{track_id}->GT{actor_id}"] = {
            "samples": len(points),
            "predicted_ground_trajectory_speed_mps": predicted_speed,
            "ground_truth_trajectory_speed_mps": gt_speed,
            "ground_truth_velocity_field_median_mps": gt_velocity_median,
            "relative_error_pct_vs_ground_truth_trajectory": (
                100.0 * (predicted_speed - gt_speed) / gt_speed if gt_speed > 1e-6 else None
            ),
        }

    return {
        "schema_version": "1.0",
        "run_id": run.get("run_id"),
        "run_status": run.get("status"),
        "calibration": {
            "method": calibrator.method,
            "note": calibrator.note,
            "camera_geometry": geom,
        },
        "sample_scope": {
            "perception_frames": len(perception),
            "ground_truth_frames": len(ground_truth),
            "matched_detection_actor_samples": len(position_samples),
            "tracker_trajectory_samples": len(tracker_trajectory_samples),
            "min_track_iou": min_track_iou,
            "min_track_samples_for_speed": min_track_samples,
        },
        "actor_origin_residual": {
            "median_m": statistics.median(residuals) if residuals else None,
            "p90_m": percentile(residuals, 0.90),
            "median_forward_bias_m": statistics.median(forward_bias) if forward_bias else None,
            "median_lateral_bias_m": statistics.median(lateral_bias) if lateral_bias else None,
            "interpretation": (
                "bbox bottom-center vs CARLA actor origin; includes vehicle contact-point/body-reference offset, "
                "not pure camera calibration error"
            ),
        },
        "per_actor": per_actor,
        "track_to_actor": track_associations,
        "track_speed_regression": track_speed,
        "position_samples": position_samples,
        "tracker_trajectory_samples": tracker_trajectory_samples,
        "limitations": [
            "Only detections already matched by the existing projected-reference-point evaluator are included.",
            "tracker_trajectory_samples are projected from all perception-frame tracked_vehicles and are independent of CARLA ground-truth matching; position_samples remain GT-matched evaluation rows.",
            "bbox bottom-center is a contact-point proxy; actor origin is not the same physical point.",
            "The speed comparison uses linear regression over the same matched time window to reduce frame-to-frame box jitter.",
            "This is a single fixed camera and one short CARLA scene; it is not a cross-intersection accuracy claim.",
            "CARLA ground truth is used only for offline evaluation, never as perception or traffic-planning input.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    residual = report["actor_origin_residual"]
    lines = [
        f"# CARLA 世界坐标反投影评估：{report.get('run_id')}",
        "",
        f"- 运行状态：{report.get('run_status')}",
        f"- 标定路径：{report['calibration']['method']}",
        f"- 有效检测—真值匹配样本：{report['sample_scope']['matched_detection_actor_samples']}",
        f"- 参与评估的感知帧：{report['sample_scope']['perception_frames']}",
        f"- 独立投影的 VehicleTracker 轨迹观测（全 tracked_vehicles）：{report['sample_scope']['tracker_trajectory_samples']}",
        "",
        "## 接地点近似与 actor 原点残差",
        "",
        f"- 中位残差：{residual['median_m']:.3f} m" if residual["median_m"] is not None else "- 中位残差：无有效样本",
        f"- P90 残差：{residual['p90_m']:.3f} m" if residual["p90_m"] is not None else "- P90 残差：无有效样本",
        f"- 中位前向偏差：{residual['median_forward_bias_m']:.3f} m" if residual["median_forward_bias_m"] is not None else "- 中位前向偏差：无有效样本",
        f"- 中位横向偏差：{residual['median_lateral_bias_m']:.3f} m" if residual["median_lateral_bias_m"] is not None else "- 中位横向偏差：无有效样本",
        "",
        "这里比较的是检测框底边中点反投影与 CARLA actor 原点，残差包含车辆接地点/车身参考点差异，不能直接当作相机标定误差。",
        "",
        "## 轨迹速度回归",
        "",
        "| Track → CARLA actor | 样本数 | 反投影轨迹速度 | 真值轨迹速度 | 相对误差 |",
        "|---|---:|---:|---:|---:|",
    ]
    for key, value in report["track_speed_regression"].items():
        error = value["relative_error_pct_vs_ground_truth_trajectory"]
        lines.append(
            f"| {key} | {value['samples']} | {value['predicted_ground_trajectory_speed_mps']:.3f} m/s "
            f"| {value['ground_truth_trajectory_speed_mps']:.3f} m/s "
            f"| {error:+.2f}% |" if error is not None else
            f"| {key} | {value['samples']} | {value['predicted_ground_trajectory_speed_mps']:.3f} m/s "
            f"| {value['ground_truth_trajectory_speed_mps']:.3f} m/s | 不可计算 |"
        )
    lines += [
        "",
        "## 分 actor 残差",
        "",
        "| Actor | 样本数 | 中位残差 | 前向偏差 | 横向偏差 |",
        "|---|---:|---:|---:|---:|",
    ]
    for actor_id, value in report["per_actor"].items():
        lines.append(
            f"| {actor_id} ({value['blueprint']}) | {value['samples']} "
            f"| {value['median_actor_origin_residual_m']:.3f} m "
            f"| {value['median_forward_bias_m']:.3f} m "
            f"| {value['median_lateral_bias_m']:.3f} m |"
        )
    lines += ["", "## 限制", ""] + [f"- {item}" for item in report["limitations"]]
    lines += ["", "## 解释与下一步", "",
              "当前结果支持先研究类别/尺寸相关的 contact-point → footprint-center 修正（例如 ray_offset），"
              "再将反投影位置接入路口级 WorldState。应继续用不同距离、车型、遮挡、相机俯仰和多个随机种子重复验证；"
              "在此之前不应把单次仿真精度宣传为通用精度。", ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="CARLA 相机几何反投影与米制轨迹速度评估")
    parser.add_argument("--run-dir", required=True, help="CARLA benchmark run 目录")
    parser.add_argument("--output", default=None, help="JSON 输出路径，默认写入 run 目录")
    parser.add_argument("--min-track-iou", type=float, default=0.1)
    parser.add_argument("--min-track-samples", type=int, default=10)
    args = parser.parse_args()

    run_dir = Path(args.run_dir).expanduser().resolve()
    report = analyze_run(run_dir, args.min_track_iou, args.min_track_samples)
    output = Path(args.output).expanduser().resolve() if args.output else run_dir / "world_projection_eval.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown_path = output.with_suffix(".md")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({
        "json": str(output),
        "markdown": str(markdown_path),
        "matched_samples": report["sample_scope"]["matched_detection_actor_samples"],
        "median_actor_origin_residual_m": report["actor_origin_residual"]["median_m"],
        "track_speed_regression": report["track_speed_regression"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
