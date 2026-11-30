#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""从 CARLA benchmark + world projection eval 生成离线 BEV 证据页（纯 SVG/HTML）。"""
from __future__ import annotations

import argparse
import html
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

from evaluate_carla_world_projection import read_jsonl, world_to_camera_local


COLORS = ["#2563eb", "#16a34a", "#d97706", "#9333ea", "#0891b2", "#dc2626"]


def _xy(point: tuple[float, float], transform: dict[str, float]) -> tuple[float, float]:
    return transform["left"] + (point[0] - transform["xmin"]) * transform["scale"], (
        transform["top"] + (transform["ymax"] - point[1]) * transform["scale"]
    )


def _path(points: list[tuple[float, float]], transform: dict[str, float]) -> str:
    mapped = [_xy(p, transform) for p in points]
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in mapped)


def render(run_dir: Path) -> Path:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    report = json.loads((run_dir / "world_projection_eval.json").read_text(encoding="utf-8"))
    gt_records = read_jsonl(run_dir / "ground_truth.jsonl")
    camera = (run.get("camera") or {}).get("geom") or {}

    gt_paths: dict[int, list[tuple[float, float]]] = defaultdict(list)
    latest_actors: dict[int, dict[str, Any]] = {}
    for frame in gt_records:
        for actor in frame.get("actors") or []:
            if actor.get("type") != "vehicle" or actor.get("id") is None:
                continue
            actor_id = int(actor["id"])
            local = world_to_camera_local(actor["location"], camera)
            gt_paths[actor_id].append(local)
            latest_actors[actor_id] = actor

    pred_paths: dict[int, list[tuple[float, float]]] = defaultdict(list)
    pred_latest: dict[int, dict[str, Any]] = {}
    for sample in report.get("position_samples") or []:
        actor_id = int(sample["actor_id"])
        point = (float(sample["predicted_forward_m"]), float(sample["predicted_right_m"]))
        pred_paths[actor_id].append(point)
        pred_latest[actor_id] = sample

    footprints: dict[int, list[tuple[float, float]]] = {}
    for actor_id, actor in latest_actors.items():
        vertices = actor.get("bbox_world_vertices") or []
        if len(vertices) < 4:
            continue
        z_min = min(float(v["z"]) for v in vertices)
        bottom = [v for v in vertices if abs(float(v["z"]) - z_min) <= 0.05]
        if len(bottom) < 3:
            continue
        points = [world_to_camera_local(v, camera) for v in bottom]
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)
        points.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
        footprints[actor_id] = points

    all_points = [(0.0, 0.0)]
    for points in gt_paths.values():
        all_points.extend(points)
    for points in pred_paths.values():
        all_points.extend(points)
    for points in footprints.values():
        all_points.extend(points)
    xmin = 0.0
    xmax = max((p[0] for p in all_points), default=30.0) + 5.0
    ymin = min((p[1] for p in all_points), default=-5.0) - 4.0
    ymax = max((p[1] for p in all_points), default=5.0) + 4.0
    plot_left, plot_top, plot_width, plot_height = 70.0, 70.0, 820.0, 560.0
    scale = min(plot_width / max(1.0, xmax - xmin), plot_height / max(1.0, ymax - ymin))
    used_width = (xmax - xmin) * scale
    used_height = (ymax - ymin) * scale
    transform = {
        "left": plot_left + (plot_width - used_width) / 2.0,
        "top": plot_top + (plot_height - used_height) / 2.0,
        "scale": scale, "xmin": xmin, "ymin": ymin, "ymax": ymax,
    }

    actor_ids = sorted(set(gt_paths) | set(pred_paths))
    color_for = {actor_id: COLORS[i % len(COLORS)] for i, actor_id in enumerate(actor_ids)}
    svg: list[str] = []
    svg.append('<svg viewBox="0 0 1220 720" role="img" aria-label="CARLA 路口 BEV 轨迹对照">')
    svg.append('<rect x="0" y="0" width="1220" height="720" fill="#f8fafc"/>')
    svg.append('<text x="70" y="34" font-size="22" font-weight="700" fill="#0f172a">CARLA 路口 BEV · 世界坐标反投影验证</text>')
    svg.append('<text x="70" y="54" font-size="12" fill="#64748b">相机局部坐标：X=前向距离，Y=相机右向；真值与感知轨迹仅用于离线对照</text>')

    # Grid and labels.
    for x in range(0, int(xmax) + 1, 5):
        px, _ = _xy((float(x), 0.0), transform)
        svg.append(f'<line x1="{px:.1f}" y1="{plot_top}" x2="{px:.1f}" y2="{plot_top+plot_height}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'<text x="{px:.1f}" y="{plot_top+plot_height+20}" text-anchor="middle" font-size="11" fill="#64748b">{x}m</text>')
    y_start = math.floor(ymin / 5.0) * 5
    y_end = math.ceil(ymax / 5.0) * 5
    for y in range(y_start, y_end + 1, 5):
        _, py = _xy((0.0, float(y)), transform)
        svg.append(f'<line x1="{plot_left}" y1="{py:.1f}" x2="{plot_left+plot_width}" y2="{py:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'<text x="{plot_left-12}" y="{py+4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{y}m</text>')
    svg.append(f'<rect x="{plot_left}" y="{plot_top}" width="{plot_width}" height="{plot_height}" fill="none" stroke="#94a3b8"/>')

    # Camera.
    cx, cy = _xy((0.0, 0.0), transform)
    svg.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="#0f172a"/>')
    svg.append(f'<path d="M {cx+8:.1f} {cy:.1f} l 28 0 l -7 -5 m 7 5 l -7 5" stroke="#0f172a" stroke-width="2" fill="none"/>')
    svg.append(f'<text x="{cx+8:.1f}" y="{cy-13:.1f}" font-size="12" fill="#0f172a">固定摄像头</text>')

    # Vehicle paths, predicted points, latest 3D footprints.
    for actor_id in actor_ids:
        color = color_for[actor_id]
        gt_points = gt_paths.get(actor_id, [])
        pred_points = pred_paths.get(actor_id, [])
        if len(gt_points) >= 2:
            svg.append(f'<polyline points="{_path(gt_points, transform)}" fill="none" stroke="{color}" stroke-width="2.6" opacity="0.75"/>')
        if len(pred_points) >= 2:
            svg.append(f'<polyline points="{_path(pred_points, transform)}" fill="none" stroke="{color}" stroke-width="1.7" stroke-dasharray="5 4" opacity="0.95"/>')
        if actor_id in footprints:
            pts = _path(footprints[actor_id], transform)
            svg.append(f'<polygon points="{pts}" fill="{color}" fill-opacity="0.12" stroke="{color}" stroke-width="2"/>')
        for point in pred_points[::max(1, len(pred_points)//40)]:
            px, py = _xy(point, transform)
            svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.5" fill="{color}" opacity="0.75"/>')
        if gt_points:
            px, py = _xy(gt_points[-1], transform)
            svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="{color}" stroke="#fff" stroke-width="1.5"/>')
            svg.append(f'<text x="{px+8:.1f}" y="{py-7:.1f}" font-size="12" fill="{color}">GT {actor_id}</text>')
        if pred_points:
            px, py = _xy(pred_points[-1], transform)
            svg.append(f'<rect x="{px-3:.1f}" y="{py-3:.1f}" width="6" height="6" fill="{color}" stroke="#fff" stroke-width="1"/>')

    # Side panel.
    panel_x = 925
    svg.append(f'<rect x="{panel_x}" y="70" width="265" height="560" rx="10" fill="#fff" stroke="#cbd5e1"/>')
    svg.append(f'<text x="{panel_x+18}" y="100" font-size="16" font-weight="700" fill="#0f172a">本次实验摘要</text>')
    residual = report["actor_origin_residual"]
    stats = [
        ("运行", str(report.get("run_id", ""))),
        ("感知帧", str(report["sample_scope"]["perception_frames"])),
        ("匹配样本", str(report["sample_scope"]["matched_detection_actor_samples"])),
        ("位置残差中位数", f'{residual["median_m"]:.3f} m' if residual["median_m"] is not None else "N/A"),
        ("位置残差 P90", f'{residual["p90_m"]:.3f} m' if residual["p90_m"] is not None else "N/A"),
        ("前向系统偏差", f'{residual["median_forward_bias_m"]:.3f} m' if residual["median_forward_bias_m"] is not None else "N/A"),
        ("横向系统偏差", f'{residual["median_lateral_bias_m"]:.3f} m' if residual["median_lateral_bias_m"] is not None else "N/A"),
    ]
    y = 132
    for label, value in stats:
        svg.append(f'<text x="{panel_x+18}" y="{y}" font-size="11" fill="#64748b">{html.escape(label)}</text>')
        svg.append(f'<text x="{panel_x+18}" y="{y+19}" font-size="14" font-weight="600" fill="#0f172a">{html.escape(value)}</text>')
        y += 58

    y += 4
    svg.append(f'<text x="{panel_x+18}" y="{y}" font-size="14" font-weight="700" fill="#0f172a">轨迹速度回归</text>')
    y += 26
    for key, value in report.get("track_speed_regression", {}).items():
        err = value.get("relative_error_pct_vs_ground_truth_trajectory")
        line = f'{key}: {value["predicted_ground_trajectory_speed_mps"]:.2f} / {value["ground_truth_trajectory_speed_mps"]:.2f} m/s'
        svg.append(f'<text x="{panel_x+18}" y="{y}" font-size="11" fill="#334155">{html.escape(line)}</text>')
        y += 18
        if err is not None:
            svg.append(f'<text x="{panel_x+18}" y="{y}" font-size="11" fill="#16a34a">相对误差 {err:+.2f}%</text>')
            y += 22

    y += 6
    svg.append(f'<text x="{panel_x+18}" y="{y}" font-size="14" font-weight="700" fill="#0f172a">图例</text>')
    y += 22
    svg.append(f'<line x1="{panel_x+18}" y1="{y}" x2="{panel_x+52}" y2="{y}" stroke="#475569" stroke-width="3"/>')
    svg.append(f'<text x="{panel_x+62}" y="{y+4}" font-size="11" fill="#334155">CARLA 真值轨迹</text>')
    y += 22
    svg.append(f'<line x1="{panel_x+18}" y1="{y}" x2="{panel_x+52}" y2="{y}" stroke="#475569" stroke-width="2" stroke-dasharray="5 4"/>')
    svg.append(f'<text x="{panel_x+62}" y="{y+4}" font-size="11" fill="#334155">检测框底边中心反投影</text>')
    y += 22
    svg.append(f'<polygon points="{panel_x+18},{y-6} {panel_x+52},{y-6} {panel_x+52},{y+6} {panel_x+18},{y+6}" fill="#64748b" fill-opacity="0.12" stroke="#64748b"/>')
    svg.append(f'<text x="{panel_x+62}" y="{y+4}" font-size="11" fill="#334155">CARLA 3D footprint</text>')
    svg.append('<text x="70" y="685" font-size="11" fill="#64748b">注意：该图是离线评估可视化，不是实时控制界面；车辆接地点与 actor 原点存在车身几何偏移。</text>')
    svg.append("</svg>")

    html_doc = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CARLA BEV 轨迹证据</title>
<style>body{margin:0;background:#e2e8f0;font-family:Segoe UI,Microsoft YaHei,sans-serif;color:#0f172a}
main{max-width:1280px;margin:24px auto;padding:12px}section{background:white;border-radius:14px;padding:12px;box-shadow:0 8px 24px #0f172a12}
svg{width:100%;height:auto;display:block}</style></head><body><main><section>
""" + "\n".join(svg) + """
</section></main></body></html>"""
    output = run_dir / "worldstate_bev_evidence.html"
    output.write_text(html_doc, encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 CARLA 离线 BEV 轨迹对照页")
    parser.add_argument("--run-dir", required=True)
    args = parser.parse_args()
    output = render(Path(args.run_dir).expanduser().resolve())
    print(json.dumps({"html": str(output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
