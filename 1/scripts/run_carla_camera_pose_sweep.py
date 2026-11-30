#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""可复现的 CARLA 路侧相机位姿扫描：运行感知基准、派生评测并输出 Pareto 前沿。"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import math
import subprocess
import sys
import statistics
import time
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCENE = PROJECT_ROOT / "carla" / "仿真输出" / "_worldstate_distance_sweep_camera_yaw_scene.json"
EXPERIMENT_ROOT = PROJECT_ROOT / "api" / "output" / "carla_experiments"

DEFAULT_POSES = [
    {"pose_id": "baseline_5p73m_yaw179", "label": "Baseline low / straight",
     "location": {"x": -15.72, "y": -63.145, "z": 5.732},
     "rotation": {"pitch": -23.445, "yaw": 179.536, "roll": 0.0}},
    {"pose_id": "high_8m_yaw179", "label": "High / straight",
     "location": {"x": -15.72, "y": -63.145, "z": 8.0},
     "rotation": {"pitch": -30.0, "yaw": 179.536, "roll": 0.0}},
    {"pose_id": "high_8m_yaw202", "label": "High / yaw 202.3",
     "location": {"x": -15.72, "y": -63.145, "z": 8.0},
     "rotation": {"pitch": -30.0, "yaw": 202.3, "roll": 0.0}},
    {"pose_id": "oblique_8m_yaw202", "label": "High / oblique",
     "location": {"x": -15.72, "y": -60.5, "z": 8.0},
     "rotation": {"pitch": -30.0, "yaw": 202.3, "roll": 0.0}},
]


def generate_factorial_grid(
    base_scene: dict[str, Any],
    heights: list[float],
    pitches: list[float],
    yaws: list[float],
    world_y_offsets: list[float],
) -> list[dict[str, Any]]:
    """Build a reproducible full-factorial grid around the base scene camera."""
    camera = base_scene.get("camera") or {}
    transform = camera.get("transform") or {}
    base_location = transform.get("location") or {"x": -15.72, "y": -63.145, "z": 5.732}
    base_rotation = transform.get("rotation") or {"pitch": -23.445, "yaw": 179.536, "roll": 0.0}

    def tag(value: float) -> str:
        return format(float(value), "g").replace("-", "m").replace(".", "p")

    poses = []
    for height in heights:
        for pitch in pitches:
            for yaw in yaws:
                for y_offset in world_y_offsets:
                    pose_id = f"z{tag(height)}_p{tag(pitch)}_y{tag(yaw)}_dy{tag(y_offset)}"
                    poses.append({
                        "pose_id": pose_id,
                        "label": f"z={height:g}m pitch={pitch:g} yaw={yaw:g} world-dY={y_offset:g}m",
                        "location": {
                            "x": float(base_location.get("x", -15.72)),
                            "y": float(base_location.get("y", -63.145)) + float(y_offset),
                            "z": float(height),
                        },
                        "rotation": {
                            "pitch": float(pitch),
                            "yaw": float(yaw),
                            "roll": float(base_rotation.get("roll", 0.0)),
                        },
                    })
    return poses


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, payload: Any) -> None:
    """Write JSON atomically so an interrupted sweep keeps its last valid checkpoint."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def validate_pose_definitions(poses: Any) -> list[dict[str, Any]]:
    """Reject malformed or non-finite camera poses before creating sweep artifacts."""
    if not isinstance(poses, list) or not poses:
        raise ValueError("pose 列表必须是非空 JSON 数组")
    validated: list[dict[str, Any]] = []
    for index, pose in enumerate(poses, start=1):
        if not isinstance(pose, dict):
            raise ValueError(f"第 {index} 个 pose 必须是对象")
        pose_id = pose.get("pose_id")
        if not isinstance(pose_id, str) or not pose_id or any(
            ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-" for ch in pose_id
        ):
            raise ValueError(f"第 {index} 个 pose_id 无效")
        location = pose.get("location")
        rotation = pose.get("rotation")
        if not isinstance(location, dict) or not isinstance(rotation, dict):
            raise ValueError(f"{pose_id}: location 和 rotation 必须是对象")
        normalized = copy.deepcopy(pose)
        normalized["location"] = {key: _safe_float(location.get(key)) for key in ("x", "y", "z")}
        normalized["rotation"] = {key: _safe_float(rotation.get(key, 0.0)) for key in ("pitch", "yaw", "roll")}
        if any(value is None for value in normalized["location"].values()):
            raise ValueError(f"{pose_id}: location 的 x/y/z 必须是有限数值")
        if any(value is None for value in normalized["rotation"].values()):
            raise ValueError(f"{pose_id}: rotation 的 pitch/yaw/roll 必须是有限数值")
        validated.append(normalized)
    ids = [pose["pose_id"] for pose in validated]
    if len(set(ids)) != len(ids):
        raise ValueError("pose_id 必须唯一")
    return validated


def write_progress_artifacts(
    sweep_dir: Path, manifest: dict[str, Any], state: dict[str, Any], poses: list[dict[str, Any]]
) -> dict[str, Any]:
    """Persist a resumable manifest and current metrics after every pose, not only at closeout."""
    state_by_pose = state.get("poses") or {}
    entries = [state_by_pose.get(pose["pose_id"], {}) for pose in poses]
    results = [
        entry["result"] for entry in entries
        if entry.get("status") == "completed" and isinstance(entry.get("result"), dict)
    ]
    front = pareto_front(results)
    completed = len(results)
    failed = sum(entry.get("status") == "failed" for entry in entries)
    running = sum(entry.get("status") == "running" for entry in entries)
    requested = len(poses)
    if completed == requested:
        status = "completed"
    elif failed and not running and completed + failed == requested:
        status = "partial" if completed else "failed"
    else:
        status = "running"
    for row in results:
        row["pareto_member"] = row["pose_id"] in front
    payload = {
        **manifest,
        "status": status,
        "successful_runs": completed,
        "requested_runs": requested,
        "completed_pose_ids": [pose["pose_id"] for pose, entry in zip(poses, entries) if entry.get("status") == "completed"],
        "failed_pose_ids": [pose["pose_id"] for pose, entry in zip(poses, entries) if entry.get("status") == "failed"],
        "pending_pose_ids": [pose["pose_id"] for pose, entry in zip(poses, entries) if entry.get("status") not in ("completed", "failed")],
        "pareto_objectives": PARETO_OBJECTIVES,
        "pareto_front": front,
        "results": results,
        "errors": [entry["error"] for entry in entries if isinstance(entry.get("error"), dict)],
        "sweep_dir": str(sweep_dir),
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    write_json(sweep_dir / "sweep_results.json", payload)
    config_snapshot = {
        **manifest,
        "status": status,
        "successful_runs": completed,
        "requested_runs": requested,
        "completed_pose_ids": payload["completed_pose_ids"],
        "failed_pose_ids": payload["failed_pose_ids"],
        "pending_pose_ids": payload["pending_pose_ids"],
        "pareto_front": front,
        "results_json": str(sweep_dir / "sweep_results.json"),
        "report_markdown": str(sweep_dir / "sweep_report.md"),
        "updated_at": payload["updated_at"],
    }
    write_json(sweep_dir / "sweep_config.json", config_snapshot)
    (sweep_dir / "sweep_report.md").write_text(render_report(payload), encoding="utf-8")
    columns = [
        "pose_id", "label", "status", "vehicle_recall", "vehicle_precision", "vehicle_f1",
        "farthest_actor_recall", "track_continuity", "track_id_purity", "heading_coverage",
        "pareto_member", "heading_error_median_deg", "contact_error_corrected_median_m",
        "footprint_iou_estimated_heading", "actor_origin_residual_median_m",
        "frames_captured", "elapsed_s", "run_dir",
    ]
    with (sweep_dir / "sweep_results.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
    return payload


def validate_resume_configs(config_records: Any) -> list[dict[str, Any]]:
    """Fail closed if a resumed sweep's immutable per-pose configs are missing or altered."""
    if not isinstance(config_records, list) or not config_records:
        raise ValueError("续跑清单缺少 pose 配置记录")
    seen: set[str] = set()
    for record in config_records:
        if not isinstance(record, dict):
            raise ValueError("续跑配置记录格式无效")
        pose_id = str(record.get("pose_id") or "")
        if not pose_id or pose_id in seen:
            raise ValueError("续跑配置中的 pose_id 缺失或重复")
        seen.add(pose_id)
        config_path = Path(str(record.get("config_path") or ""))
        expected_hash = str(record.get("config_sha256") or "")
        if not config_path.is_file() or not expected_hash or sha256_file(config_path) != expected_hash:
            raise ValueError(f"{pose_id}: 场景配置缺失或 SHA256 不匹配，拒绝续跑")
        scene = _read_json(config_path)
        scene_pose_id = ((scene.get("camera_pose_sweep") or {}).get("pose_id"))
        if scene_pose_id and scene_pose_id != pose_id:
            raise ValueError(f"{pose_id}: 场景配置 pose_id 与 manifest 不一致")
        transform = ((scene.get("camera") or {}).get("transform") or {})
        pose = record.get("pose") or {}
        if not pose:
            pose = {"location": transform.get("location") or {}, "rotation": transform.get("rotation") or {}}
        location = pose.get("location") or {}
        rotation = pose.get("rotation") or {}
        actual_location = transform.get("location") or {}
        actual_rotation = transform.get("rotation") or {}
        for key in ("x", "y", "z"):
            if _safe_float(actual_location.get(key)) != _safe_float(location.get(key)):
                raise ValueError(f"{pose_id}: 场景配置 location.{key} 与 manifest 不一致")
        for key in ("pitch", "yaw", "roll"):
            if _safe_float(actual_rotation.get(key, 0.0)) != _safe_float(rotation.get(key, 0.0)):
                raise ValueError(f"{pose_id}: 场景配置 rotation.{key} 与 manifest 不一致")
    return config_records


def build_pose_scene_config(base_scene: dict[str, Any], pose: dict[str, Any]) -> dict[str, Any]:
    """Deep-copy the workshop scene and replace only the roadside camera transform."""
    scene = copy.deepcopy(base_scene)
    camera = scene.get("camera")
    if not isinstance(camera, dict):
        raise ValueError("基础场景没有 camera 配置，不能做可复现机位扫描")
    transform = camera.setdefault("transform", {})
    transform["location"] = {key: float(pose["location"][key]) for key in ("x", "y", "z")}
    transform["rotation"] = {key: float(pose["rotation"].get(key, 0.0)) for key in ("pitch", "yaw", "roll")}
    scene["camera_pose_sweep"] = {
        "pose_id": str(pose["pose_id"]),
        "label": str(pose.get("label") or pose["pose_id"]),
        "source": "run_carla_camera_pose_sweep.py",
    }
    return scene


def _safe_float(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def track_continuity_metrics(projection: dict[str, Any], bbox_iou: dict[str, Any]) -> dict[str, Any]:
    """Best single-track actor coverage penalizes track fragmentation; purity penalizes ID swaps."""
    threshold = (bbox_iou.get("comparisons") or {}).get("0.1") or {}
    actor_eval = threshold.get("per_actor") or {}
    actor_frames = {
        str(actor_id): int(item.get("gt_frames") or 0)
        for actor_id, item in actor_eval.items()
        if int(item.get("gt_frames") or 0) > 0
    }
    tracks = projection.get("track_to_actor") or {}
    best_track_per_actor: dict[str, int] = {}
    matched_total = 0
    dominant_total = 0
    track_counts: dict[str, int] = {}
    for item in tracks.values():
        actor_id = item.get("actor_id")
        if actor_id is None:
            continue
        actor_id = str(actor_id)
        matched = int(item.get("matched_observations") or 0)
        dominant = int(item.get("dominant_actor_observations") or 0)
        matched_total += matched
        dominant_total += dominant
        track_counts[actor_id] = track_counts.get(actor_id, 0) + 1
        best_track_per_actor[actor_id] = max(best_track_per_actor.get(actor_id, 0), matched)
    total_gt = sum(actor_frames.values())
    covered = sum(min(best_track_per_actor.get(actor_id, 0), count) for actor_id, count in actor_frames.items())
    return {
        "track_continuity": covered / total_gt if total_gt else None,
        "track_id_purity": dominant_total / matched_total if matched_total else None,
        "actors_evaluated": len(actor_frames),
        "track_ids_observed": len(tracks),
        "actors_with_multiple_track_ids": sum(1 for count in track_counts.values() if count > 1),
        "gt_actor_frames": total_gt,
        "best_track_actor_frames": covered,
    }


def summarize_run(run_dir: Path, pose: dict[str, Any]) -> dict[str, Any]:
    run = _read_json(run_dir / "run.json")
    evaluation = _read_json(run_dir / "evaluation.json")
    projection = _read_json(run_dir / "world_projection_eval.json")
    offset = _read_json(run_dir / "contact_offset_eval.json")
    bbox_iou = _read_json(run_dir / "projected_bbox_iou_eval.json")
    vehicle = ((evaluation.get("summary") or {}).get("vehicle") or {})
    heading = offset.get("heading_estimation") or {}
    paired = offset.get("paired_footprint_iou_summary") or {}
    estimated_bev = paired.get("half_scale_center_yolo_dims_estimated_heading") or {}
    raw_offset = (offset.get("summary") or {}).get("raw_bottom_center") or {}
    corrected_offset = (offset.get("summary") or {}).get("predicted_class_prior_half_scale_no_heading") or {}
    continuity = track_continuity_metrics(projection, bbox_iou)
    comparison = (bbox_iou.get("comparisons") or {}).get("0.1") or {}
    per_actor = comparison.get("per_actor") or {}
    farthest = max(
        (item for item in per_actor.values() if item.get("median_depth_m") is not None),
        key=lambda item: float(item["median_depth_m"]),
        default=None,
    )
    moving_samples = int(heading.get("moving_ground_truth_samples_at_or_above_0_8mps") or 0)
    moving_estimated = int(heading.get("moving_ground_truth_estimated_samples") or 0)
    return {
        "pose_id": pose["pose_id"],
        "label": pose.get("label") or pose["pose_id"],
        "run_id": run.get("run_id") or run_dir.name,
        "run_dir": str(run_dir),
        "status": run.get("status"),
        "evaluation_status": evaluation.get("status"),
        "camera_pose": (run.get("camera") or {}).get("geom") or {},
        "vehicle_precision": _safe_float(vehicle.get("precision")),
        "vehicle_recall": _safe_float(vehicle.get("recall")),
        "vehicle_f1": _safe_float(vehicle.get("f1")),
        "farthest_actor_recall": _safe_float(farthest.get("recall")) if farthest else None,
        **continuity,
        "heading_coverage": moving_estimated / moving_samples if moving_samples else None,
        "heading_moving_samples": moving_samples,
        "heading_estimated_moving_samples": moving_estimated,
        "heading_error_median_deg": _safe_float(heading.get("median_absolute_heading_error_deg_on_moving_samples")),
        "heading_error_p90_deg": _safe_float(heading.get("p90_absolute_heading_error_deg_on_moving_samples")),
        "contact_error_raw_median_m": _safe_float(raw_offset.get("median_error_m")),
        "contact_error_corrected_median_m": _safe_float(corrected_offset.get("median_error_m")),
        "footprint_iou_estimated_heading": _safe_float(estimated_bev.get("median_iou")),
        "footprint_iou_samples": int(estimated_bev.get("samples") or 0),
        "actor_origin_residual_median_m": _safe_float((projection.get("actor_origin_residual") or {}).get("median_m")),
        "frames_captured": int((run.get("result") or {}).get("frames_captured") or 0),
        "elapsed_s": _safe_float((run.get("result") or {}).get("elapsed_s")),
    }


PARETO_OBJECTIVES = {
    "vehicle_recall": "max",
    "farthest_actor_recall": "max",
    "track_continuity": "max",
    "track_id_purity": "max",
    "heading_coverage": "max",
    "footprint_iou_estimated_heading": "max",
    "contact_error_corrected_median_m": "min",
}


def pareto_front(records: list[dict[str, Any]]) -> list[str]:
    """Return pose ids not dominated across every declared, available objective."""
    comparable = [
        row for row in records
        if all(_safe_float(row.get(metric)) is not None for metric in PARETO_OBJECTIVES)
    ]
    front: list[str] = []
    for candidate in comparable:
        dominated = False
        for other in comparable:
            if other is candidate:
                continue
            no_worse = True
            strictly_better = False
            for metric, direction in PARETO_OBJECTIVES.items():
                a = float(other[metric])
                b = float(candidate[metric])
                if direction == "max":
                    no_worse &= a >= b
                    strictly_better |= a > b
                else:
                    no_worse &= a <= b
                    strictly_better |= a < b
            if no_worse and strictly_better:
                dominated = True
                break
        if not dominated:
            front.append(str(candidate["pose_id"]))
    return front


def render_report(payload: dict[str, Any]) -> str:
    records = payload["results"]
    front = set(payload["pareto_front"])
    lines = [
        "# CARLA Camera Pose Grid Sweep",
        "",
        f"- Sweep: {payload['sweep_id']}",
        f"- Base scene: {payload['base_scene']}",
        f"- Base scene SHA256: {payload['base_scene_sha256']}",
        f"- Seed / frames: {payload['seed']} / {payload['frames']}",
        f"- Successful runs: {payload['successful_runs']} / {payload['requested_runs']}",
        "",
        "## Multi-objective comparison",
        "",
        "| Pose | Pareto | Vehicle R | Far recall | Track continuity | ID purity | Heading coverage | Heading err median | Contact err corrected | BEV IoU (estimated heading) |",
        "|---|:---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    def pct(v: Any) -> str:
        return f"{float(v):.1%}" if v is not None else "n/a"
    def num(v: Any, digits: int = 3) -> str:
        return f"{float(v):.{digits}f}" if v is not None else "n/a"
    for row in records:
        lines.append(
            f"| {row['pose_id']} | {'YES' if row['pose_id'] in front else '—'} "
            f"| {pct(row.get('vehicle_recall'))} | {pct(row.get('farthest_actor_recall'))} "
            f"| {pct(row.get('track_continuity'))} | {pct(row.get('track_id_purity'))} "
            f"| {pct(row.get('heading_coverage'))} | {num(row.get('heading_error_median_deg'), 2)}° "
            f"| {num(row.get('contact_error_corrected_median_m'))} m "
            f"| {num(row.get('footprint_iou_estimated_heading'))} |"
        )
    lines += ["", "## Best candidates by individual objective", ""]
    highlights = [
        ("Vehicle recall", "vehicle_recall", True),
        ("Farthest-actor recall", "farthest_actor_recall", True),
        ("Corrected contact error", "contact_error_corrected_median_m", False),
        ("Estimated-heading BEV IoU", "footprint_iou_estimated_heading", True),
    ]
    for label, metric, maximize in highlights:
        available = [row for row in records if _safe_float(row.get(metric)) is not None]
        if not available:
            lines.append(f"- {label}: n/a")
            continue
        winner = (max if maximize else min)(available, key=lambda row: float(row[metric]))
        value = pct(winner[metric]) if metric.endswith("recall") else num(winner[metric])
        lines.append(f"- {label}: {winner['pose_id']} ({value})")

    lines += ["", "## Factor marginal means (descriptive only)", "",
              "These averages summarize this one scene/seed; interactions and blind-zone geometry still matter.", "",
              "| Factor | Level | Mean vehicle recall | Mean far recall | Mean corrected contact error | Mean estimated-heading BEV IoU |",
              "|---|---:|---:|---:|---:|---:|"]
    for factor_label, camera_key in [("Height (m)", "z"), ("Pitch (deg)", "pitch"), ("Yaw (deg)", "yaw"), ("World Y (m)", "y")]:
        grouped: dict[float, list[dict[str, Any]]] = {}
        for row in records:
            value = _safe_float((row.get("camera_pose") or {}).get(camera_key))
            if value is not None:
                grouped.setdefault(round(value, 3), []).append(row)
        for level, group in sorted(grouped.items()):
            def mean_metric(metric: str) -> float | None:
                values = [float(row[metric]) for row in group if _safe_float(row.get(metric)) is not None]
                return statistics.mean(values) if values else None
            lines.append(
                f"| {factor_label} | {level:g} | {pct(mean_metric('vehicle_recall'))} "
                f"| {pct(mean_metric('farthest_actor_recall'))} | {num(mean_metric('contact_error_corrected_median_m'))} m "
                f"| {num(mean_metric('footprint_iou_estimated_heading'))} |"
            )

    lines += [
        "",
        "## Pareto definition",
        "",
        "- Maximize vehicle recall, farthest-actor recall, best-track actor-frame coverage, track-ID purity, moving-sample heading coverage and estimated-heading BEV footprint IoU.",
        "- Minimize median corrected contact-point error (experimental 50% scaled class-prior candidate; not a production setting).",
        "- A run with a missing objective is marked incomparable and excluded from the Pareto calculation.",
        "",
        "## Interpretation limits",
        "",
        "- All poses use the same base scene, vehicle transforms, seed, model, thresholds and frame count; only camera pose changes.",
        "- CARLA ground truth is used only in offline evaluation, never as an input to detection/tracking/heading estimation.",
        "- Track continuity is the best single tracker ID's matched actor-frame coverage; it penalizes fragmentation but does not replace IDF1/HOTA.",
        "- Heading coverage/error use CARLA speed only to define the offline moving evaluation subset (>=0.8 m/s); speed is not an estimator input.",
        "- BEV IoU uses VehicleTracker-derived heading; oracle heading is not used for the reported Pareto metric.",
        "- A single CARLA scene/seed is a screening sweep, not a cross-intersection deployment conclusion.",
        "- The 50% contact correction is a research candidate only; production defaults remain unchanged.",
        "",
    ]
    return "\n".join(lines)


def run_command(command: list[str], cwd: Path, log_path: Path, timeout: int) -> int:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", encoding="utf-8") as log:
        log.write("$ " + subprocess.list2cmdline(command) + "\n\n")
        log.flush()
        result = subprocess.run(
            command, cwd=str(cwd), stdout=log, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace", timeout=timeout,
        )
        log.write(f"\n[exit_code={result.returncode}]\n")
    return int(result.returncode)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a reproducible CARLA roadside camera-pose sweep")
    parser.add_argument("--base-scene", default=str(DEFAULT_SCENE))
    parser.add_argument("--out-root", default=str(PROJECT_ROOT / "api" / "output" / "camera_pose_sweeps"))
    parser.add_argument("--frames", type=int, default=120)
    parser.add_argument("--warmup-frames", type=int, default=8)
    parser.add_argument("--seed", type=int, default=20261127)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=2000)
    parser.add_argument("--timeout-per-pose", type=int, default=900)
    parser.add_argument("--generate-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="只打印候选位姿与参数，不创建文件、不启动 CARLA")
    parser.add_argument("--limit", "--max-runs", dest="limit", type=int, default=None, help="本轮最多扫描的候选位姿数")
    parser.add_argument("--resume", default=None, help="从已有 sweep 目录恢复；只跳过已成功完成的 pose")
    parser.add_argument("--run-prefix", default="pose-sweep", help="CARLA run 目录名前缀")
    parser.add_argument("--poses-json", default=None, help="自定义 pose 数组 JSON 文件")
    parser.add_argument("--grid", action="store_true", help="生成高度×俯角×偏航×世界 Y 偏移全因子网格")
    parser.add_argument("--grid-heights", type=float, nargs="+", default=[5.732, 8.0])
    parser.add_argument("--grid-pitches", type=float, nargs="+", default=[-23.445, -30.0])
    parser.add_argument("--grid-yaws", type=float, nargs="+", default=[179.536, 202.3])
    parser.add_argument("--grid-world-y-offsets", type=float, nargs="+", default=[0.0, 2.645])
    args = parser.parse_args(argv)
    if args.frames < 20 or args.warmup_frames < 0:
        parser.error("--frames 至少 20，--warmup-frames 不得为负")

    base_path = Path(args.base_scene).expanduser().resolve()
    base_raw = base_path.read_bytes()
    base_scene = json.loads(base_raw.decode("utf-8"))
    if args.grid and args.poses_json:
        parser.error("--grid 与 --poses-json 不能同时使用")
    grid_factors = None
    if args.poses_json:
        poses = json.loads(Path(args.poses_json).read_text(encoding="utf-8"))
    elif args.grid:
        poses = generate_factorial_grid(base_scene, args.grid_heights, args.grid_pitches, args.grid_yaws, args.grid_world_y_offsets)
        grid_factors = {
            "heights_m": args.grid_heights,
            "pitches_deg": args.grid_pitches,
            "yaws_deg": args.grid_yaws,
            "world_y_offsets_m": args.grid_world_y_offsets,
            "design": "full_factorial",
        }
    else:
        poses = copy.deepcopy(DEFAULT_POSES)
    if not isinstance(poses, list) or not poses:
        parser.error("pose 列表必须是非空 JSON 数组")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit/--max-runs 必须大于 0")
    if args.limit is not None and not args.resume:
        poses = poses[:args.limit]
    try:
        poses = validate_pose_definitions(poses)
    except ValueError as exc:
        parser.error(str(exc))

    if args.dry_run:
        print(json.dumps({
            "status": "dry_run", "base_scene": str(base_path),
            "base_scene_sha256": hashlib.sha256(base_raw).hexdigest(),
            "map": base_scene.get("map"), "requested_runs": len(poses),
            "seed": int(args.seed), "frames": int(args.frames),
            "warmup_frames": int(args.warmup_frames), "grid_factors": grid_factors,
            "poses": poses,
        }, ensure_ascii=False, indent=2))
        return 0

    if args.resume:
        sweep_dir = Path(args.resume).expanduser().resolve()
        saved_manifest = _read_json(sweep_dir / "sweep_config.json")
        if not saved_manifest or not isinstance(saved_manifest.get("poses"), list):
            parser.error("--resume 目录缺少有效 sweep_config.json")
        if saved_manifest.get("base_scene_sha256") != hashlib.sha256(base_raw).hexdigest():
            parser.error("基础场景 SHA256 已变化；为避免错误续跑，拒绝恢复")
        manifest = saved_manifest
        args.seed = int(manifest.get("seed", args.seed))
        args.frames = int(manifest.get("frames", args.frames))
        args.warmup_frames = int(manifest.get("warmup_frames", args.warmup_frames))
        args.host = str(manifest.get("host", args.host))
        args.port = int(manifest.get("port", args.port))
        try:
            config_records = validate_resume_configs(manifest["poses"])
        except (ValueError, OSError, KeyError, TypeError) as exc:
            parser.error(f"续跑配置校验失败：{exc}")
        poses = []
        for record in config_records:
            pose = record.get("pose")
            if not pose:
                scene_saved = _read_json(Path(record["config_path"]))
                transform_saved = (scene_saved.get("camera") or {}).get("transform") or {}
                pose = {"pose_id": record["pose_id"], "label": record.get("label"), "location": transform_saved.get("location") or {}, "rotation": transform_saved.get("rotation") or {}}
            poses.append(pose)
        sweep_id = str(manifest["sweep_id"])
        try:
            poses = validate_pose_definitions(poses)
        except ValueError as exc:
            parser.error(f"续跑机位校验失败：{exc}")
        sweep_id = str(manifest["sweep_id"])
    else:
        sweep_id = time.strftime("%Y%m%d-%H%M%S")
        sweep_dir = Path(args.out_root).expanduser().resolve() / sweep_id
        sweep_dir.mkdir(parents=True, exist_ok=False)
        config_dir = sweep_dir / "configs"
        log_dir = sweep_dir / "logs"
        config_dir.mkdir()
        log_dir.mkdir()
        config_records = []
        for pose in poses:
            scene = build_pose_scene_config(base_scene, pose)
            path = config_dir / f"{pose['pose_id']}.json"
            write_json(path, scene)
            config_records.append({"pose_id": pose["pose_id"], "label": pose.get("label") or pose["pose_id"], "pose": copy.deepcopy(pose), "run_id": f"{args.run_prefix}-{sweep_id}-{pose['pose_id']}", "config_path": str(path), "config_sha256": sha256_file(path), "location": scene["camera"]["transform"]["location"], "rotation": scene["camera"]["transform"]["rotation"]})
        manifest = {"schema_version": "1.1", "sweep_id": sweep_id, "base_scene": str(base_path), "base_scene_sha256": hashlib.sha256(base_raw).hexdigest(), "map": base_scene.get("map"), "seed": int(args.seed), "frames": int(args.frames), "warmup_frames": int(args.warmup_frames), "host": args.host, "port": int(args.port), "poses": config_records, "grid_factors": grid_factors, "status": "configs_generated"}
        write_json(sweep_dir / "sweep_config.json", manifest)

    config_dir = sweep_dir / "configs"
    log_dir = sweep_dir / "logs"
    config_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    state_path = sweep_dir / "sweep_state.json"
    state = _read_json(state_path) if state_path.exists() else {"schema_version": "1.0", "sweep_id": sweep_id, "status": "pending", "poses": {}}
    state_by_pose = state.setdefault("poses", {})
    for pose in poses:
        state_by_pose.setdefault(pose["pose_id"], {"status": "pending", "attempts": 0})
    if args.generate_only:
        state["status"] = "configs_generated"
        write_json(state_path, state)
        print(json.dumps({"sweep_dir": str(sweep_dir), "configs": len(config_records), "status": "configs_generated"}, ensure_ascii=False))
        return 0
    state["status"] = "running"
    write_json(state_path, state)
    write_progress_artifacts(sweep_dir, manifest, state, poses)

    python = sys.executable
    preflight_log = log_dir / "preflight.log"
    pending_pose_ids = [
        pose["pose_id"] for pose in poses
        if state_by_pose[pose["pose_id"]].get("status") != "completed"
        or not isinstance(state_by_pose[pose["pose_id"]].get("result"), dict)
    ]
    if pending_pose_ids:
        preflight_cmd = [
            python, str(PROJECT_ROOT / "scripts" / "run_carla_benchmark.py"),
            "--preflight", "--host", args.host, "--port", str(args.port),
            "--town", str(base_scene.get("map") or "Town03"),
        ]
        preflight_code = run_command(preflight_cmd, PROJECT_ROOT, preflight_log, min(args.timeout_per_pose, 60))
        if preflight_code != 0:
            manifest["status"] = "blocked_preflight"
            manifest["preflight_log"] = str(preflight_log)
            state["status"] = "blocked_preflight"
            state["preflight_log"] = str(preflight_log)
            write_json(state_path, state)
            write_json(sweep_dir / "sweep_config.json", manifest)
            print(json.dumps({"status": manifest["status"], "sweep_dir": str(sweep_dir), "preflight_log": str(preflight_log)}, ensure_ascii=False))
            return 3
    else:
        print("[resume] all requested poses are already complete; CARLA preflight is not required", flush=True)

    results: list[dict[str, Any]] = [entry["result"] for entry in state_by_pose.values() if entry.get("status") == "completed" and isinstance(entry.get("result"), dict)]
    errors: list[dict[str, Any]] = []
    for index, (pose, config_record) in enumerate(zip(poses, config_records), start=1):
        entry = state_by_pose[pose["pose_id"]]
        if entry.get("status") == "completed" and isinstance(entry.get("result"), dict):
            print(f"[{index}/{len(poses)}] SKIP completed {pose['pose_id']}", flush=True)
            continue
        entry["status"] = "running"
        entry["attempts"] = int(entry.get("attempts") or 0) + 1
        entry["started_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        write_json(state_path, state)
        run_id = str(config_record.get("run_id") or f"{args.run_prefix}-{sweep_id}-{pose['pose_id']}")
        benchmark_cmd = [
            python, str(PROJECT_ROOT / "scripts" / "run_carla_benchmark.py"),
            "--scene-config", config_record["config_path"],
            "--camera-from-scene",
            "--host", args.host, "--port", str(args.port),
            "--seed", str(args.seed), "--frames", str(args.frames),
            "--warmup-frames", str(args.warmup_frames),
            "--confidence", "0.25",
            "--tracker-new-track-threshold", "0.3",
            "--tracker-high-threshold", "0.3",
            "--vehicles", "0", "--walkers", "0",
            "--run-id", run_id, "--out-dir", str(EXPERIMENT_ROOT),
        ]
        benchmark_log = log_dir / f"{pose['pose_id']}_benchmark.log"
        try:
            run_dir = EXPERIMENT_ROOT / run_id
            existing_meta = _read_json(run_dir / "run.json") if (run_dir / "run.json").exists() else {}
            if existing_meta.get("status") in ("completed", "degraded"):
                code = 0
                print(f"[{index}/{len(poses)}] REUSE benchmark output {pose['pose_id']}", flush=True)
            else:
                code = run_command(benchmark_cmd, PROJECT_ROOT, benchmark_log, args.timeout_per_pose)
            if not run_dir.exists():
                candidates = sorted(EXPERIMENT_ROOT.glob(run_id + "-*"), key=lambda item: item.stat().st_mtime, reverse=True)
                run_dir = candidates[0] if candidates else run_dir
            if code != 0 or not (run_dir / "run.json").exists():
                error = {"pose_id": pose["pose_id"], "stage": "benchmark", "exit_code": code, "log": str(benchmark_log)}
                errors.append(error)
                entry.update({"status": "failed", "error": error, "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
                write_json(state_path, state)
                continue
            run_meta = _read_json(run_dir / "run.json")
            if run_meta.get("status") not in ("completed", "degraded"): 
                error = {"pose_id": pose["pose_id"], "stage": "benchmark_status", "status": run_meta.get("status"), "reason": run_meta.get("reason"), "log": str(benchmark_log)}
                errors.append(error)
                entry.update({"status": "failed", "error": error, "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
                write_json(state_path, state)
                continue

            eval_commands = [
                ("projected_bbox_iou", [python, str(PROJECT_ROOT / "scripts" / "evaluate_carla_projected_bbox_iou.py"), "--run-dir", str(run_dir)]),
                ("world_projection", [python, str(PROJECT_ROOT / "scripts" / "evaluate_carla_world_projection.py"), "--run-dir", str(run_dir)]),
                ("contact_offset_heading", [python, str(PROJECT_ROOT / "scripts" / "evaluate_carla_contact_offset.py"), "--run-dir", str(run_dir)]),
            ]
            failed_eval = False
            for stage, command in eval_commands:
                code = run_command(command, PROJECT_ROOT, log_dir / f"{pose['pose_id']}_{stage}.log", args.timeout_per_pose)
                if code != 0:
                    errors.append({"pose_id": pose["pose_id"], "stage": stage, "exit_code": code})
                    failed_eval = True
                    break
            if failed_eval:
                error = next((item for item in reversed(errors) if item.get("pose_id") == pose["pose_id"]), {"pose_id": pose["pose_id"], "stage": "evaluation"})
                entry.update({"status": "failed", "error": error, "run_dir": str(run_dir), "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
                write_json(state_path, state)
                continue
            result_row = summarize_run(run_dir, pose)
            results.append(result_row)
            entry.update({"status": "completed", "result": result_row, "run_dir": str(run_dir), "completed_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "error": None})
            write_json(state_path, state)
            print(f"[{index}/{len(poses)}] COMPLETE {pose['pose_id']} -> {run_dir}", flush=True)
        except subprocess.TimeoutExpired:
            error = {"pose_id": pose["pose_id"], "stage": "timeout", "log": str(benchmark_log)}
            errors.append(error)
            entry.update({"status": "failed", "error": error, "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
            write_json(state_path, state)
        except Exception as exc:
            error = {"pose_id": pose["pose_id"], "stage": "exception", "error": f"{type(exc).__name__}: {exc}"}
            errors.append(error)
            entry.update({"status": "failed", "error": error, "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
            write_json(state_path, state)
        finally:
            write_progress_artifacts(sweep_dir, manifest, state, poses)

    state["status"] = "completed" if all(state_by_pose[pose["pose_id"]].get("status") == "completed" for pose in poses) else ("partial" if results else "failed")
    state["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    state["successful_runs"] = sum(
        state_by_pose[pose["pose_id"]].get("status") == "completed" for pose in poses
    )
    state["requested_runs"] = len(poses)
    write_json(state_path, state)
    payload = write_progress_artifacts(sweep_dir, manifest, state, poses)
    print(json.dumps({
        "status": payload["status"], "sweep_dir": str(sweep_dir),
        "successful_runs": payload["successful_runs"], "requested_runs": payload["requested_runs"],
        "pareto_front": payload["pareto_front"], "errors": payload["errors"],
        "report": str(sweep_dir / "sweep_report.md"),
        "results_json": str(sweep_dir / "sweep_results.json"),
        "results_csv": str(sweep_dir / "sweep_results.csv"),
    }, ensure_ascii=False))
    return 0 if payload["status"] == "completed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
