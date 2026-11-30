# -*- coding: utf-8 -*-
r"""命令行入口：跑单路口配时对照实验。

快速矩阵（默认）：
    cd E:/output/1/api
    ..\.venv\Scripts\python.exe -m traffic.sim.cli --quick

完整矩阵：
    ..\.venv\Scripts\python.exe -m traffic.sim.cli --seeds 5
"""
from __future__ import annotations

import argparse
from typing import Optional, Sequence

from .runner import ExperimentConfig, Scenario, default_scenarios, run_experiment


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="智瞳灵声 · 单路口配时对照实验")
    parser.add_argument("--quick", action="store_true",
                        help="小矩阵快速验证（低流量/均衡，2 个种子）")
    parser.add_argument("--seeds", type=int, default=None,
                        help="种子数量（从 1 开始）")
    parser.add_argument("--out", default=None, help="输出目录")
    parser.add_argument("--duration", type=float, default=None,
                        help="覆盖仿真时长（秒）")
    parser.add_argument("--warmup", type=float, default=None,
                        help="覆盖预热时长（秒）")
    args = parser.parse_args(argv)

    if args.quick:
        scenarios = default_scenarios(quick=True)
        methods = ("fixed", "actuated", "corrected", "corrected_lower",
                   "shared", "shared_mean", "shared_latency",
                   "shared_adaptive", "shared_adaptive_mean",
                   "shared_adaptive_latency")
        conditions = ("ideal", "degraded", "severe", "corrected")
        combos = (("fixed", "ideal"), ("actuated", "ideal"),
                  ("actuated", "degraded"), ("actuated", "severe"),
                  ("corrected", "severe"), ("corrected_lower", "severe"),
                  ("shared", "severe"), ("shared_mean", "severe"),
                  ("shared_latency", "severe"),
                  ("shared_adaptive", "severe"),
                  ("shared_adaptive_mean", "severe"),
                  ("shared_adaptive_latency", "severe"),
                  ("corrected", "corrected"))
        seeds = tuple(range(1, (args.seeds or 2) + 1))
        duration, warmup = 240.0, 60.0
    else:
        scenarios = default_scenarios(quick=False)
        methods = ("fixed", "webster", "actuated", "corrected",
                   "corrected_lower", "shared", "shared_mean",
                   "shared_latency", "shared_adaptive",
                   "shared_adaptive_mean", "shared_adaptive_latency")
        conditions = ("ideal", "normal", "degraded", "severe", "corrected")
        combos = (("fixed", "ideal"), ("webster", "ideal"),
                  ("actuated", "ideal"), ("actuated", "normal"),
                  ("actuated", "degraded"), ("actuated", "severe"),
                  ("corrected", "ideal"), ("corrected", "corrected"),
                  ("corrected", "severe"), ("corrected_lower", "severe"),
                  ("shared", "severe"), ("shared_mean", "severe"),
                  ("shared_latency", "severe"),
                  ("shared_adaptive", "severe"),
                  ("shared_adaptive_mean", "severe"),
                  ("shared_adaptive_latency", "severe"))
        seeds = tuple(range(1, (args.seeds or 5) + 1))
        duration, warmup = 900.0, 180.0

    if args.duration is not None or args.warmup is not None:
        scenarios = tuple(Scenario(
            s.scenario_id, s.demand,
            float(args.duration if args.duration is not None else s.duration_s),
            float(args.warmup if args.warmup is not None else s.warmup_s),
        ) for s in scenarios)

    config = ExperimentConfig(
        scenarios=scenarios,
        methods=methods,
        conditions=conditions,
        combos=combos,
        seeds=seeds,
        output_dir=args.out,
    )
    result = run_experiment(config)

    print(f"Output: {result['output_dir']}")
    print(f"{'scenario':<12}{'method':<17}{'condition':<11}"
          f"{'delay_s':>9}{'wait_s':>9}{'queue':>8}{'vph':>9}{'switches':>9}")
    for row in result["summary"]:
        print(f"{row['scenario_id']:<12}{row['method']:<17}{row['condition']:<11}"
              f"{row['avg_delay_s']:>9.2f}{row['avg_wait_s']:>9.2f}"
              f"{row['avg_queue_vehicles']:>8.2f}{row['throughput_vph']:>9.1f}"
              f"{row['switch_count']:>9.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
