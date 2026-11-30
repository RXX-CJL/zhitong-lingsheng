#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""汇总多组 CARLA 相机位姿实验，比较感知、远距车辆和接地点偏移。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def summarize_run(run_dir: Path, iou_threshold: float = 0.1) -> dict[str, Any]:
    run = _read_json(run_dir / "run.json") or {}
    camera = (run.get("camera") or {})
    geom = camera.get("geom") or {}
    iou = _read_json(run_dir / "projected_bbox_iou_eval.json") or {}
    offset = _read_json(run_dir / "contact_offset_eval.json") or {}
    projection = _read_json(run_dir / "world_projection_eval.json") or {}

    comparisons = iou.get("comparisons") or {}
    threshold_key = min(comparisons, key=lambda k: abs(float(k) - iou_threshold)) if comparisons else None
    vehicle_metrics = ((comparisons.get(threshold_key) or {}).get("summary") or {}).get("vehicle") or {}
    per_actor = ((comparisons.get(threshold_key) or {}).get("per_actor") or {})
    farthest = max(
        (item for item in per_actor.values() if item.get("median_depth_m") is not None),
        key=lambda item: float(item["median_depth_m"]),
        default=None,
    )
    offset_summary = offset.get("summary") or {}
    raw = offset_summary.get("raw_bottom_center") or {}
    corrected = offset_summary.get("predicted_class_prior_half_scale_no_heading") or {}

    speed_regression = projection.get("track_speed_regression") or {}
    valid_speed = [
        item for item in speed_regression.values()
        if item.get("relative_error_pct_vs_ground_truth_trajectory") is not None
        and float(item.get("ground_truth_trajectory_speed_mps") or 0.0) > 0.5
    ]
    speed_error = (
        sum(float(item["relative_error_pct_vs_ground_truth_trajectory"]) for item in valid_speed)
        / len(valid_speed)
        if valid_speed else None
    )

    return {
        "run_id": run.get("run_id") or run_dir.name,
        "run_dir": str(run_dir),
        "camera_source": camera.get("source"),
        "camera_pose": {
            key: geom.get(key)
            for key in ("x", "y", "z", "pitch", "yaw", "roll", "width", "height", "fov")
        },
        "vehicle_detection": {
            "iou_threshold": float(threshold_key) if threshold_key is not None else None,
            "precision": vehicle_metrics.get("precision"),
            "recall": vehicle_metrics.get("recall"),
            "f1": vehicle_metrics.get("f1"),
            "tp": vehicle_metrics.get("tp"),
            "fp": vehicle_metrics.get("fp"),
            "fn": vehicle_metrics.get("fn"),
        },
        "farthest_actor": {
            "blueprint": farthest.get("blueprint") if farthest else None,
            "median_depth_m": farthest.get("median_depth_m") if farthest else None,
            "recall": farthest.get("recall") if farthest else None,
        },
        "contact_offset": {
            "samples": raw.get("samples"),
            "raw_median_error_m": raw.get("median_error_m"),
            "raw_p90_error_m": raw.get("p90_error_m"),
            "scaled_half_prior_median_error_m": corrected.get("median_error_m"),
            "scaled_half_prior_p90_error_m": corrected.get("p90_error_m"),
        },
        "speed_error_pct": speed_error,
    }


def render_markdown(records: list[dict[str, Any]], threshold: float) -> str:
    lines = [
        "# CARLA camera pose comparison",
        "",
        f"Detection metric uses projected 3D bbox IoU nearest to threshold {threshold:.2f}.",
        "",
        "| Run | Camera (x,y,z) m | Pitch / yaw | Vehicle P | Vehicle R | Vehicle F1 | Farthest actor recall | Contact raw → scaled median | Contact scaled P90 | Speed error |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in records:
        p = r["camera_pose"]
        m = r["vehicle_detection"]
        far = r["farthest_actor"]
        off = r["contact_offset"]
        def pct(v):
            return f"{float(v):.1%}" if v is not None else "N/A"
        def meters(v):
            return f"{float(v):.2f}" if v is not None else "N/A"
        speed = f"{float(r['speed_error_pct']):+.2f}%" if r["speed_error_pct"] is not None else "N/A"
        xyz = f"({meters(p.get('x'))}, {meters(p.get('y'))}, {meters(p.get('z'))})"
        angle = f"{meters(p.get('pitch'))}° / {meters(p.get('yaw'))}°"
        far_text = f"{far.get('blueprint')} {pct(far.get('recall'))}" if far.get("blueprint") else "N/A"
        offset_text = f"{meters(off.get('raw_median_error_m'))} → {meters(off.get('scaled_half_prior_median_error_m'))} m"
        lines.append(
            f"| {r['run_id']} | {xyz} | {angle} | {pct(m.get('precision'))} | {pct(m.get('recall'))} "
            f"| {pct(m.get('f1'))} | {far_text} | {offset_text} | {meters(off.get('scaled_half_prior_p90_error_m'))} m | {speed} |"
        )
    lines += [
        "",
        "## Interpretation boundaries",
        "",
        "- CARLA ground truth is used only for offline evaluation.",
        "- Projected 3D bbox IoU is image-plane IoU, not 3D IoU; occlusion is not modeled.",
        "- A camera pose changes multiple factors (visible area, target pixel size, occlusion, perspective); do not attribute a combined-pose result to one parameter unless it was varied independently.",
        "- Detection metrics are scene- and demand-specific; the farthest actor is not necessarily representative of all traffic.",
        "- Contact offset results compare bottom-center with CARLA actor origin; the scaled correction remains experimental and is not enabled in production.",
        "- Do not optimize only for detection F1. Include coverage, far-range recall, contact-point error, speed error, blind zones, pedestrian visibility and operational constraints.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare CARLA camera pose experiments")
    parser.add_argument("--run-dirs", nargs="+", required=True)
    parser.add_argument("--iou-threshold", type=float, default=0.1)
    parser.add_argument("--output-dir")
    args = parser.parse_args()
    run_dirs = [Path(value).expanduser().resolve() for value in args.run_dirs]
    records = [summarize_run(path, args.iou_threshold) for path in run_dirs]
    output_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else run_dirs[0]
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "camera_pose_comparison.json"
    md_path = output_dir / "camera_pose_comparison.md"
    payload = {
        "schema_version": "1.0",
        "iou_threshold": args.iou_threshold,
        "runs": records,
        "decision_note": "Multi-metric comparison only; no universal best pose is inferred.",
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(records, args.iou_threshold), encoding="utf-8")
    print(json.dumps({"json": str(json_path), "markdown": str(md_path), "runs": len(records)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
