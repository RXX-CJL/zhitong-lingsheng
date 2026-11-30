# -*- coding: utf-8 -*-
"""对照实验运行器：场景 × 方法 × 感知条件 × 随机种子。"""
from __future__ import annotations

import csv
import json
import os
import statistics
import time
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from ..contracts import MetricStatus
from ..webster import WebsterInputs, WebsterPhaseInput, compute_webster
from .controllers import (
    PHASE_MOVEMENTS,
    ActuatedController,
    ConfidenceCorrectedController,
    FixedTimeController,
    SharedCycleController,
    build_four_phase_plan,
)
from .intersection import DemandConfig, IntersectionSim, SimConfig
from .metrics import MetricsCollector
from .perception import (
    CountEstimator,
    LatencyAwareEstimator,
    PerceptionConfig,
    PerceptionModel,
)

VALID_METHODS = (
    "fixed", "webster", "actuated",
    "corrected", "corrected_lower",
    "shared", "shared_mean", "shared_latency",
    "shared_adaptive", "shared_adaptive_mean", "shared_adaptive_latency",
)
VALID_CONDITIONS = ("ideal", "normal", "degraded", "severe", "corrected")

_PERCEPTION_TABLE = {
    "ideal": (0.0, 0.0, 0.0),
    "normal": (0.10, 1.0, 2.0),
    "degraded": (0.30, 3.0, 5.0),
    "severe": (0.60, 10.0, 10.0),
    "corrected": (0.30, 3.0, 5.0),
}


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    demand: DemandConfig
    duration_s: float = 600.0
    warmup_s: float = 120.0


@dataclass(frozen=True)
class ExperimentConfig:
    scenarios: Tuple[Scenario, ...]
    methods: Tuple[str, ...] = VALID_METHODS
    conditions: Tuple[str, ...] = VALID_CONDITIONS
    seeds: Tuple[int, ...] = (1, 2, 3)
    combos: Optional[Tuple[Tuple[str, str], ...]] = None
    dt_s: float = 0.5
    control_interval_s: float = 1.0
    queue_sample_interval_s: float = 5.0
    shared_cycle_s: float = 56.0
    output_dir: Optional[str] = None


def _perception_config(condition: str, seed: int) -> PerceptionConfig:
    if condition not in _PERCEPTION_TABLE:
        raise ValueError(f"未知感知条件: {condition}")
    fn, fp, latency = _PERCEPTION_TABLE[condition]
    return PerceptionConfig(fn_rate=fn, fp_per_min=fp, latency_s=latency,
                            seed=int(seed) * 7919 + 13)


def _webster_plan(scenario: Scenario):
    phases = []
    for i, movements in enumerate(PHASE_MOVEMENTS):
        critical = max(
            scenario.demand.arrival_vph.get(approach, 0.0)
            * scenario.demand.turn_ratios.get(approach, {}).get(movement, 0.0)
            for approach, movement in movements
        )
        phases.append(WebsterPhaseInput(
            phase_id=f"P{i + 1}", design_flow_vph=critical,
            saturation_flow_vphpl=1800.0, lanes=1,
        ))
    result = compute_webster(WebsterInputs(tuple(phases)))
    if result.validity.status is not MetricStatus.OK or result.plan is None:
        fallback = build_four_phase_plan((20.0, 12.0, 20.0, 12.0),
                                         plan_id="fixed_fallback")
        return fallback, f"Webster 不可行：{result.validity.reason}"
    greens = [phase.green_s for phase in result.phase_results]
    return build_four_phase_plan(greens, plan_id="webster"), None


def _plan_for(method: str, scenario: Scenario):
    if method == "webster":
        return _webster_plan(scenario)
    if method in ("fixed", "actuated", "corrected", "corrected_lower",
                  "shared", "shared_mean", "shared_latency",
                  "shared_adaptive", "shared_adaptive_mean",
                  "shared_adaptive_latency"):
        return build_four_phase_plan((20.0, 12.0, 20.0, 12.0),
                                     plan_id=method), None
    raise ValueError(f"未知方法: {method}")


def _controller_for(method: str, plan, perception: PerceptionConfig,
                    control_interval_s: float, shared_cycle_s: float = 56.0):
    if method in ("fixed", "webster"):
        return FixedTimeController(plan)
    if method == "actuated":
        return ActuatedController(plan)
    if method in ("corrected", "corrected_lower"):
        estimator = CountEstimator(perception.fn_rate, perception.fp_per_min)
        return ConfidenceCorrectedController(
            plan, estimator, interval_s=control_interval_s,
            mode=("lower" if method == "corrected_lower" else "mean"))
    if method == "shared":
        return SharedCycleController(plan, cycle_s=shared_cycle_s,
                                     demand_source="raw",
                                     interval_s=control_interval_s)
    if method == "shared_mean":
        return SharedCycleController(
            plan, cycle_s=shared_cycle_s, demand_source="mean",
            estimator=CountEstimator(perception.fn_rate, perception.fp_per_min),
            interval_s=control_interval_s)
    if method == "shared_latency":
        return SharedCycleController(
            plan, cycle_s=shared_cycle_s, demand_source="latency",
            estimator=LatencyAwareEstimator(
                perception.fn_rate, perception.fp_per_min, window_s=20.0),
            interval_s=control_interval_s)
    if method in ("shared_adaptive", "shared_adaptive_mean",
                  "shared_adaptive_latency"):
        source = ("raw" if method == "shared_adaptive"
                  else "mean" if method == "shared_adaptive_mean"
                  else "latency")
        estimator = None
        if source == "mean":
            estimator = CountEstimator(perception.fn_rate,
                                       perception.fp_per_min)
        elif source == "latency":
            estimator = LatencyAwareEstimator(
                perception.fn_rate, perception.fp_per_min, window_s=20.0)
        return SharedCycleController(
            plan, cycle_s=48.0, demand_source=source,
            estimator=estimator, interval_s=control_interval_s,
            adaptive_cycle=True, cycle_min_s=48.0, cycle_max_s=120.0,
            cycle_base_s=48.0, cycle_per_vehicle_s=1.0)
    raise ValueError(f"未知方法: {method}")


def run_single(scenario: Scenario, method: str, condition: str, seed: int,
               config: ExperimentConfig) -> Dict:
    if method not in VALID_METHODS:
        raise ValueError(f"未知方法: {method}")
    if condition not in VALID_CONDITIONS:
        raise ValueError(f"未知感知条件: {condition}")

    perception_cfg = _perception_config(condition, seed)
    plan, plan_note = _plan_for(method, scenario)
    controller = _controller_for(method, plan, perception_cfg,
                                 config.control_interval_s,
                                 config.shared_cycle_s)
    perception = PerceptionModel(perception_cfg)
    sim = IntersectionSim(
        SimConfig(seed=seed, duration_s=scenario.duration_s,
                  warmup_s=scenario.warmup_s, dt_s=config.dt_s),
        scenario.demand,
    )
    metrics = MetricsCollector(scenario.warmup_s)

    t = 0.0
    next_control = 0.0
    next_queue = 0.0
    signal: Dict[Tuple[str, str], str] = {}

    while t < scenario.duration_s - 1e-9:
        if t + 1e-9 >= next_control:
            true_counts = sim.true_queue_counts()
            observation = perception.observe(
                true_counts, t, config.control_interval_s)
            signal = controller.update(t, observation)
            next_control += config.control_interval_s

        sim.step(t, signal)
        for event in sim.drain_exit_events():
            metrics.record_exit(event)

        t += config.dt_s
        if t + 1e-9 >= next_queue:
            metrics.record_queue_sample(t, sim.sample_queue())
            next_queue += config.queue_sample_interval_s

    metrics.record_switch(controller.switch_count)
    summary = metrics.summary(scenario.duration_s - scenario.warmup_s)
    summary["arrivals"] = float(sim.arrivals)
    summary["dropped"] = float(sim.dropped_count)
    summary["drop_rate"] = (sim.dropped_count / sim.arrivals
                            if sim.arrivals else 0.0)

    return {
        "run_id": f"{scenario.scenario_id}-{method}-{condition}-s{seed}",
        "scenario_id": scenario.scenario_id,
        "method": method,
        "condition": condition,
        "seed": int(seed),
        "demand_vph": scenario.demand.total_vph(),
        "duration_s": scenario.duration_s,
        "warmup_s": scenario.warmup_s,
        "plan_id": plan.plan_id,
        "plan_note": plan_note,
        "perception": {
            "fn_rate": perception_cfg.fn_rate,
            "fp_per_min": perception_cfg.fp_per_min,
            "latency_s": perception_cfg.latency_s,
        },
        "metrics": summary,
        "status": "completed",
    }


def _aggregate(runs: List[Dict], scenarios: Dict[str, Scenario]) -> List[Dict]:
    groups: Dict[Tuple[str, str, str], List[Dict]] = defaultdict(list)
    for run in runs:
        groups[(run["scenario_id"], run["method"], run["condition"])].append(run)

    rows: List[Dict] = []
    for key in sorted(groups):
        group = groups[key]
        scenario_id, method, condition = key
        row: Dict[str, object] = {
            "scenario_id": scenario_id,
            "method": method,
            "condition": condition,
            "seeds": "|".join(str(r["seed"]) for r in sorted(group, key=lambda r: r["seed"])),
            "demand_vph": scenarios[scenario_id].demand.total_vph(),
            "n": len(group),
        }
        metric_keys = sorted(group[0]["metrics"].keys())
        for name in metric_keys:
            values = [float(r["metrics"][name]) for r in group]
            row[name] = statistics.mean(values)
            row[name + "_std"] = statistics.pstdev(values)
        rows.append(row)
    return rows


def run_experiment(config: ExperimentConfig) -> Dict:
    for method in config.methods:
        if method not in VALID_METHODS:
            raise ValueError(f"未知方法: {method}")
    for condition in config.conditions:
        if condition not in VALID_CONDITIONS:
            raise ValueError(f"未知感知条件: {condition}")
    if not config.scenarios:
        raise ValueError("至少需要一个场景")
    if not config.seeds:
        raise ValueError("至少需要一个随机种子")

    if config.combos is None:
        pairs = tuple((m, c) for m in config.methods for c in config.conditions)
    else:
        pairs = tuple(config.combos)
        for method, condition in pairs:
            if method not in VALID_METHODS:
                raise ValueError(f"未知方法: {method}")
            if condition not in VALID_CONDITIONS:
                raise ValueError(f"未知感知条件: {condition}")

    output_dir = config.output_dir
    if output_dir is None:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.dirname(os.path.abspath(__file__)))))
        output_dir = os.path.join(project_root, "reports", "traffic_sim",
                                  time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(output_dir, exist_ok=True)

    runs: List[Dict] = []
    for scenario in config.scenarios:
        for method, condition in pairs:
            for seed in config.seeds:
                run = run_single(scenario, method, condition, int(seed), config)
                runs.append(run)
                with open(os.path.join(output_dir, f"{run['run_id']}.json"),
                          "w", encoding="utf-8") as f:
                    json.dump(run, f, ensure_ascii=False, indent=2)

    scenario_map = {s.scenario_id: s for s in config.scenarios}
    rows = _aggregate(runs, scenario_map)

    summary_csv = os.path.join(output_dir, "summary.csv")
    if rows:
        fieldnames = list(rows[0].keys())
        with open(summary_csv, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    summary_json = os.path.join(output_dir, "summary.json")
    with open(summary_json, "w", encoding="utf-8") as f:
        json.dump({"runs": rows, "output_dir": output_dir},
                  f, ensure_ascii=False, indent=2)

    return {
        "runs": runs,
        "summary": rows,
        "summary_csv": summary_csv,
        "summary_json": summary_json,
        "output_dir": output_dir,
    }


def default_scenarios(quick: bool = False,
                      duration_s: float = 600.0,
                      warmup_s: float = 120.0) -> Tuple[Scenario, ...]:
    scenarios = (
        Scenario("low", DemandConfig(arrival_vph={a: 150.0 for a in "NESW"}),
                 duration_s, warmup_s),
        Scenario("balanced", DemandConfig(arrival_vph={a: 300.0 for a in "NESW"}),
                 duration_s, warmup_s),
        Scenario("imbalanced",
                 DemandConfig(arrival_vph={"N": 450.0, "S": 450.0,
                                           "E": 150.0, "W": 150.0}),
                 duration_s, warmup_s),
        Scenario("high",
                 DemandConfig(arrival_vph={a: 600.0 for a in "NESW"}),
                 duration_s, warmup_s),
        Scenario("burst",
                 DemandConfig(arrival_vph={a: 200.0 for a in "NESW"},
                              burst_start_s=180.0, burst_duration_s=300.0,
                              burst_multiplier=4.0),
                 duration_s, warmup_s),
    )
    if quick:
        return tuple(Scenario(s.scenario_id, s.demand,
                              min(s.duration_s, 240.0),
                              min(s.warmup_s, 60.0))
                     for s in scenarios[:2])
    return scenarios
