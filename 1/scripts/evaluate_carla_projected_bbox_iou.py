#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""用 CARLA 3D bbox 顶点投影成图像框，再与 YOLO 2D bbox 做 IoU 对照评测。

这不是 3D IoU：它是 image-plane projected-3D-box IoU。保留旧 actor-reference-point
评测作为 baseline，避免把两种匹配口径混为一谈。
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

import sys

API_DIR = Path(__file__).resolve().parents[1] / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from carla_benchmark import (
    _empty_counts,
    _group_of_actor,
    _group_of_detection,
    _metrics,
    _projector,
    read_jsonl,
)


def bbox_iou(a: list[float], b: list[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 1e-9 else 0.0


def projected_actor_bbox(
    actor: dict[str, Any],
    project,
    camera: dict[str, Any],
    width: float,
    height: float,
    max_depth_m: float,
) -> tuple[list[float], float] | None:
    vertices = actor.get("bbox_world_vertices") or []
    if len(vertices) < 4:
        return None
    projected = []
    for vertex in vertices:
        try:
            point = project(
                (float(vertex["x"]), float(vertex["y"]), float(vertex["z"])),
                camera,
            )
        except (KeyError, TypeError, ValueError):
            point = None
        if point is not None and point[2] is not None and 0.0 < float(point[2]) <= max_depth_m:
            projected.append((float(point[0]), float(point[1]), float(point[2])))
    if len(projected) < 4:
        return None
    x1 = max(0.0, min(p[0] for p in projected))
    y1 = max(0.0, min(p[1] for p in projected))
    x2 = min(width, max(p[0] for p in projected))
    y2 = min(height, max(p[1] for p in projected))
    depth = statistics.median(p[2] for p in projected)
    if x2 <= x1 or y2 <= y1 or depth > max_depth_m:
        return None
    return [x1, y1, x2, y2], depth


def evaluate_threshold(
    perception: list[dict[str, Any]],
    ground_truth: list[dict[str, Any]],
    camera: dict[str, Any],
    threshold: float,
    max_depth_m: float,
) -> dict[str, Any]:
    project = _projector()
    width, height = float(camera["width"]), float(camera["height"])
    gt_by_frame = {int(r["frame_id"]): r for r in ground_truth if r.get("frame_id") is not None}
    totals = {g: _empty_counts() for g in ("vehicle", "pedestrian")}
    actor_counts: dict[int, dict[str, Any]] = {}
    per_frame = []
    misaligned = 0
    aligned = 0

    for p_record in perception:
        frame_id = int(p_record["frame_id"])
        gt_record = gt_by_frame.get(frame_id)
        if gt_record is None or abs(float(p_record.get("simulation_time") or 0) -
                                    float(gt_record.get("simulation_time") or 0)) > 1e-6:
            misaligned += 1
            continue
        aligned += 1
        gt_by_group = {"vehicle": [], "pedestrian": []}
        det_by_group = {"vehicle": [], "pedestrian": []}
        gt_visible = []
        for actor in gt_record.get("actors") or []:
            group = _group_of_actor(actor)
            if group is None:
                continue
            projected = projected_actor_bbox(actor, project, camera, width, height, max_depth_m)
            if projected is None:
                continue
            bbox, depth = projected
            item = {
                "gt_id": int(actor["id"]),
                "blueprint": str(actor.get("blueprint") or actor.get("type") or ""),
                "group": group,
                "bbox": bbox,
                "depth_m": depth,
            }
            gt_by_group[group].append(item)
            gt_visible.append(item)
            actor_id = int(actor["id"])
            slot = actor_counts.setdefault(actor_id, {
                "blueprint": item["blueprint"], "depths": [], "gt_frames": 0, "matched_frames": 0
            })
            slot["depths"].append(depth)
            slot["gt_frames"] += 1

        for det_index, det in enumerate(p_record.get("detections") or []):
            group = _group_of_detection(det)
            bbox = det.get("bbox") or []
            if group is None or len(bbox) < 4:
                continue
            det_by_group[group].append({
                "det_index": det_index,
                "class_name": str(det.get("class_name") or ""),
                "bbox": [float(v) for v in bbox[:4]],
                "confidence": float(det.get("confidence") or 0.0),
            })

        frame_counts = {g: _empty_counts() for g in ("vehicle", "pedestrian")}
        frame_matches = []
        for group in ("vehicle", "pedestrian"):
            gts = gt_by_group[group]
            dets = det_by_group[group]
            frame_counts[group]["gt_in_view"] = len(gts)
            frame_counts[group]["detections"] = len(dets)
            candidates = []
            for gi, gt in enumerate(gts):
                for di, det in enumerate(dets):
                    iou = bbox_iou(gt["bbox"], det["bbox"])
                    if iou >= threshold:
                        candidates.append((-iou, gi, di))
            candidates.sort()
            used_gt, used_det = set(), set()
            for negative_iou, gi, di in candidates:
                if gi in used_gt or di in used_det:
                    continue
                used_gt.add(gi)
                used_det.add(di)
                gt, det = gts[gi], dets[di]
                actor_counts[gt["gt_id"]]["matched_frames"] += 1
                frame_matches.append({
                    "group": group,
                    "gt_id": gt["gt_id"],
                    "det_index": det["det_index"],
                    "class_name": det["class_name"],
                    "iou": -negative_iou,
                    "depth_m": gt["depth_m"],
                })
            frame_counts[group]["tp"] = len(used_gt)
            frame_counts[group]["fn"] = len(gts) - len(used_gt)
            frame_counts[group]["fp"] = len(dets) - len(used_det)
            for key in totals[group]:
                totals[group][key] += frame_counts[group][key]
        per_frame.append({
            "frame_id": frame_id,
            "ground_truth": gt_visible,
            "matches": frame_matches,
            "counts": frame_counts,
        })

    summary = {g: _metrics(**totals[g]) for g in totals}
    overall = {key: totals["vehicle"][key] + totals["pedestrian"][key]
               for key in totals["vehicle"]}
    summary["overall"] = _metrics(**overall)
    per_actor = {}
    for actor_id, value in actor_counts.items():
        depth = statistics.median(value["depths"]) if value["depths"] else None
        per_actor[str(actor_id)] = {
            "blueprint": value["blueprint"],
            "median_depth_m": depth,
            "gt_frames": value["gt_frames"],
            "matched_frames": value["matched_frames"],
            "recall": value["matched_frames"] / value["gt_frames"] if value["gt_frames"] else None,
        }
    return {
        "iou_threshold": threshold,
        "max_depth_m": max_depth_m,
        "alignment": {"frames_total": len(perception), "frames_matched": aligned, "frames_misaligned": misaligned},
        "summary": summary,
        "per_actor": per_actor,
        "per_frame": per_frame,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Projected 3D bbox IoU evaluation: {report.get('run_id')}",
        "",
        "This evaluates image-plane IoU between projected CARLA 3D bounding boxes and YOLO 2D boxes. It is not 3D IoU.",
        "",
        "## Threshold comparison",
        "",
        "| IoU threshold | Vehicle P | Vehicle R | Vehicle F1 | TP | FP | FN |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, result in report["comparisons"].items():
        m = result["summary"]["vehicle"]
        lines.append(
            f"| {float(key):.2f} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} "
            f"| {m['tp']} | {m['fp']} | {m['fn']} |"
        )
    lines += ["", "## Per-actor recall at IoU 0.10", "",
              "| Actor | Median depth | GT frames | Matched | Recall |",
              "|---|---:|---:|---:|---:|"]
    result = report["comparisons"].get("0.1") or report["comparisons"].get("0.10")
    if result:
        for actor_id, item in result["per_actor"].items():
            lines.append(
                f"| {actor_id} ({item['blueprint']}) | {item['median_depth_m']:.2f} m "
                f"| {item['gt_frames']} | {item['matched_frames']} | {item['recall']:.1%} |"
            )
    baseline = report.get("reference_point_baseline") or {}
    if baseline:
        m = baseline.get("vehicle") or {}
        lines += [
            "",
            "## Existing actor-reference-point baseline",
            "",
            f"- Vehicle P/R/F1: {m.get('precision')} / {m.get('recall')} / {m.get('f1')}",
            f"- TP/FP/FN: {m.get('tp')} / {m.get('fp')} / {m.get('fn')}",
        ]
    lines += [
        "",
        "## Limitations",
        "",
        "- Projected 3D boxes include hidden surfaces and are compared to visible 2D detector boxes; occlusion is not modeled.",
        "- IoU threshold changes the apparent precision/recall; report the full threshold sweep, not one convenient value.",
        "- CARLA bounding-box dimensions and camera geometry are simulator truth; real camera calibration error is not included.",
        "- This is a diagnostic alternative to the existing reference-point evaluator, not a replacement until validated on annotated real video.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="CARLA projected 3D bbox vs YOLO 2D bbox IoU evaluation")
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--thresholds", type=float, nargs="+", default=[0.05, 0.1, 0.2, 0.3])
    parser.add_argument("--max-depth-m", type=float, default=120.0)
    args = parser.parse_args()
    run_dir = Path(args.run_dir).expanduser().resolve()
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    camera = (run.get("camera") or {}).get("geom") or {}
    if not camera:
        raise ValueError("run.json has no camera geometry")
    perception = read_jsonl(run_dir / "perception.jsonl")
    ground_truth = read_jsonl(run_dir / "ground_truth.jsonl")
    baseline_path = run_dir / "evaluation.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8")).get("summary") or {}
    comparisons = {}
    for threshold in sorted(set(float(v) for v in args.thresholds)):
        key = f"{threshold:.2f}".rstrip("0").rstrip(".")
        comparisons[key] = evaluate_threshold(
            perception, ground_truth, camera, threshold, float(args.max_depth_m)
        )
    report = {
        "schema_version": "1.0",
        "run_id": run.get("run_id"),
        "method": "projected_3d_bbox_to_detection_bbox_iou",
        "reference_point_baseline": baseline,
        "comparisons": comparisons,
        "limitations": [
            "projected image-plane 3D-box IoU is not 3D IoU",
            "occlusion is not modeled",
            "threshold sensitivity must be reported",
            "CARLA truth is used only for offline evaluation",
        ],
    }
    json_path = run_dir / "projected_bbox_iou_eval.json"
    md_path = run_dir / "projected_bbox_iou_eval.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({
        "json": str(json_path),
        "markdown": str(md_path),
        "thresholds": {
            key: value["summary"]["vehicle"] for key, value in comparisons.items()
        },
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
