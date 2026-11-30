# -*- coding: utf-8 -*-
"""从一次 CARLA 感知 benchmark 生成 Webster 信号配时建议。

输入只允许 ``run.json`` + ``perception.jsonl``（以及作为独立质量上下文的
``evaluation.json``）。``ground_truth.jsonl`` **不会被读取**。

用法::

    # 1) 没几何：输出 geometry_required + 可编辑模板
    py -3 scripts/plan_carla_signals.py --run-dir api/output/carla_experiments/<run>

    # 2) 填好几何后生成计划
    py -3 scripts/plan_carla_signals.py \
        --run-dir api/output/carla_experiments/<run> \
        --geometry docs/examples/carla_geometry.json \
        --scene-config "E:/path/to/scene.json"

    # 3) 饱和流率没有实测值时，必须显式确认才允许用默认参考值
    py -3 scripts/plan_carla_signals.py --run-dir <run> --geometry <geom> \
        --accept-default-saturation

退出码：
  0  计划已生成（ok / degraded；degraded 可能是短窗口试算）
  3  geometry_required / uncomputable（signal_plan.json 仍会写出）
  2  参数/文件读取错误
"""
from __future__ import annotations

import argparse
import json
import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_API_DIR = os.path.join(_PROJECT_ROOT, "api")
for _path in (_PROJECT_ROOT, _API_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

from traffic.benchmark_planner import (  # noqa: E402
    DEFAULT_MIN_OBSERVATION_S,
    DEFAULT_SATURATION_VPHPL,
    geometry_template,
    plan_from_run,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CARLA 感知 benchmark -> 流量 -> Webster 配时建议",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--run-dir", required=True,
                        help="benchmark 输出目录（含 run.json / perception.jsonl）")
    parser.add_argument("--geometry", default=None,
                        help="显式路口几何 JSON；缺省时输出 geometry_required + 模板")
    parser.add_argument("--scene-config", default=None,
                        help="可选：工坊场景 JSON，仅提取 traffic_lights 分组元数据")
    parser.add_argument("--out", default=None,
                        help="signal_plan.json 输出路径（默认 <run-dir>/signal_plan.json）")
    parser.add_argument("--template-out", default=None,
                        help="几何模板输出路径（默认 <run-dir>/geometry.template.json）")
    parser.add_argument("--write-template", action="store_true",
                        help="无论状态如何都写一份几何模板（已存在时不覆盖）")
    parser.add_argument("--force-template", action="store_true",
                        help="覆盖已有的几何模板文件")
    parser.add_argument("--min-window-s", type=float,
                        default=DEFAULT_MIN_OBSERVATION_S,
                        help="最低有效观测窗口（秒）；更短只出低置信度试算")
    parser.add_argument("--window-s", type=float, default=60.0,
                        help="FlowCounter 分窗大小（秒）；最终按整个观测窗口汇总")
    parser.add_argument("--start-s", type=float, default=None,
                        help="人工指定观测窗口起点（仿真秒）")
    parser.add_argument("--end-s", type=float, default=None,
                        help="人工指定观测窗口终点（仿真秒）")
    parser.add_argument("--saturation-vphpl", type=float, default=None,
                        help="饱和流率（pcu/h/lane）；必须可追溯")
    parser.add_argument("--saturation-source", default=None,
                        help="饱和流率来源说明（现场实测/设计规范等）")
    parser.add_argument("--accept-default-saturation", action="store_true",
                        help="显式确认：允许使用默认参考饱和流率（会被标记为假设）")
    parser.add_argument("--default-saturation-vphpl", type=float,
                        default=DEFAULT_SATURATION_VPHPL,
                        help="默认参考饱和流率（仅在上面的确认开关打开时使用）")
    parser.add_argument("--json", action="store_true",
                        help="把完整 signal_plan 打到 stdout")
    return parser


def _load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} 不是 JSON 对象")
    return data


def _write_json(path: str, data: dict) -> str:
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=False)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)
    return path


def _write_template(path: str, force: bool) -> bool:
    if os.path.exists(path) and not force:
        return False
    _write_json(path, geometry_template())
    return True


def _summary(result: dict, plan_path: str, template_written: bool,
             template_path: str) -> str:
    lines = [
        f"[plan] status={result.get('status')} "
        f"validity={result.get('validity', {}).get('status')}",
    ]
    reason = result.get("reason")
    if reason:
        lines.append(f"[plan] reason: {reason}")
    window = result.get("observation_window") or {}
    if window:
        lines.append(
            f"[plan] window={window.get('duration_s'):.1f}s "
            f"trial={window.get('trial')} frames={window.get('frames_used')}")
    for approach in result.get("approaches") or []:
        lines.append(
            f"[plan] approach {approach['approach_id']}: "
            f"{approach['count']} 辆 / {approach['flow_vph']:.1f} vph")
    plan = result.get("plan")
    if plan:
        lines.append(
            f"[plan] webster cycle={plan['cycle_s']:.1f}s "
            f"phases={len(plan['phases'])}")
        for phase in plan["phases"]:
            lines.append(
                f"[plan]   {phase['phase_id']}: green={phase['green_s']:.1f}s "
                f"yellow={phase['yellow_s']:.1f}s all_red={phase['all_red_s']:.1f}s "
                f"y={phase['y']:.3f}")
    for warning in result.get("warnings") or []:
        lines.append(f"[plan] warning: {warning}")
    lines.append(f"[plan] 输出: {plan_path}")
    if template_written:
        lines.append(f"[plan] 几何模板: {template_path}")
    elif result.get("status") == "geometry_required":
        lines.append(f"[plan] 几何模板已存在（未覆盖）: {template_path}")
    return "\n".join(lines)


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    geometry = None
    if args.geometry:
        try:
            geometry = _load_json(args.geometry)
        except Exception as exc:  # noqa: BLE001 - CLI 输入错误直接报告
            print(f"[plan] 几何配置读取失败: {exc}", file=sys.stderr)
            return 2

    scene = None
    if args.scene_config:
        try:
            scene = _load_json(args.scene_config)
        except Exception as exc:  # noqa: BLE001
            print(f"[plan] 场景配置读取失败: {exc}", file=sys.stderr)
            return 2

    try:
        result = plan_from_run(
            args.run_dir,
            geometry=geometry,
            observation_start_s=args.start_s,
            observation_end_s=args.end_s,
            min_observation_s=float(args.min_window_s),
            flow_window_s=float(args.window_s),
            saturation_flow_vphpl=args.saturation_vphpl,
            saturation_source=args.saturation_source,
            allow_assumed_saturation=bool(args.accept_default_saturation),
            default_saturation_vphpl=float(args.default_saturation_vphpl),
            scene_config=scene,
        )
    except Exception as exc:  # noqa: BLE001 - 保证脚本给出退出码而不是栈
        print(f"[plan] 规划失败: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    out_path = args.out or os.path.join(args.run_dir, "signal_plan.json")
    template_path = args.template_out or os.path.join(
        args.run_dir, "geometry.template.json")
    try:
        _write_json(out_path, result)
    except Exception as exc:  # noqa: BLE001
        print(f"[plan] signal_plan.json 写入失败: {exc}", file=sys.stderr)
        return 2

    template_written = False
    if args.write_template or result.get("status") == "geometry_required":
        try:
            template_written = _write_template(
                template_path, force=bool(args.force_template))
        except Exception as exc:  # noqa: BLE001
            print(f"[plan] 几何模板写入失败: {exc}", file=sys.stderr)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(_summary(result, out_path, template_written, template_path))

    return 0 if result.get("status") in ("ok", "degraded") else 3


if __name__ == "__main__":
    sys.exit(main())
