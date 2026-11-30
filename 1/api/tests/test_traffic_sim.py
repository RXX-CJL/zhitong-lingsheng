# -*- coding: utf-8 -*-
r"""单路口仿真 / 控制器 / 感知误差 / 实验运行器单测（TDD 第三批）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_sim.py -v
"""
import csv
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.sim.controllers import (  # noqa: E402
    ActuatedController,
    ConfidenceCorrectedController,
    FixedTimeController,
    build_four_phase_plan,
)
from traffic.sim.intersection import (  # noqa: E402
    DemandConfig,
    IntersectionSim,
    SimConfig,
)
from traffic.sim.perception import (  # noqa: E402
    CountEstimator,
    ObservationSnapshot,
    PerceptionConfig,
    PerceptionModel,
)
from traffic.sim.runner import (  # noqa: E402
    ExperimentConfig,
    Scenario,
    run_experiment,
)


def _plan():
    return build_four_phase_plan((20.0, 12.0, 20.0, 12.0))


def _all_red():
    return {(a, m): "red" for a in ("N", "E", "S", "W")
            for m in ("left", "through", "right")}


def _all_green():
    return {(a, m): "green" for a in ("N", "E", "S", "W")
            for m in ("left", "through", "right")}


def _empty_obs(ts=0.0):
    return ObservationSnapshot(ts=ts, counts={}, confidence=1.0)


# ----------------------------------------------------------------------
# 固定配时控制器
# ----------------------------------------------------------------------
def test_fixed_controller_signal_phases():
    c = FixedTimeController(_plan())
    sig = c.update(0.0, _empty_obs(0.0))
    assert sig[("N", "through")] == "green"
    assert sig[("E", "through")] == "red"

    sig = c.update(20.1, _empty_obs(20.1))
    assert sig[("N", "through")] == "yellow"

    sig = c.update(23.1, _empty_obs(23.1))   # 黄灯 3s 后全红
    assert sig[("N", "through")] == "red"
    assert sig[("N", "left")] == "red"

    sig = c.update(24.1, _empty_obs(24.1))   # 下一相位
    assert sig[("N", "left")] == "green"


def test_fixed_controller_switch_count():
    c = FixedTimeController(_plan())
    c.update(0.0, _empty_obs())
    c.update(24.1, _empty_obs())
    assert c.switch_count == 1


# ----------------------------------------------------------------------
# 仿真基本行为
# ----------------------------------------------------------------------
def test_sim_deterministic_with_same_seed():
    cfg = SimConfig(seed=7, duration_s=60.0, warmup_s=0.0, dt_s=0.5)
    demand = DemandConfig(arrival_vph={"N": 600, "E": 600, "S": 600, "W": 600})
    a = IntersectionSim(cfg, demand)
    b = IntersectionSim(cfg, demand)
    for step in range(120):
        t = step * 0.5
        a.step(t, _all_green())
        b.step(t, _all_green())
    assert a.exit_events == b.exit_events
    assert len(a.active()) == len(b.active())


def test_red_light_stops_vehicles():
    cfg = SimConfig(seed=1, duration_s=60.0, warmup_s=0.0, dt_s=0.5)
    demand = DemandConfig(arrival_vph={"N": 900, "E": 0, "S": 0, "W": 0})
    sim = IntersectionSim(cfg, demand)
    for step in range(120):
        sim.step(step * 0.5, _all_red())
    assert len(sim.active()) > 0
    assert sim.exit_events == []
    assert all(v.speed < 0.6 for v in sim.active() if v.pos < 40)


def test_green_light_discharges_vehicles():
    cfg = SimConfig(seed=2, duration_s=90.0, warmup_s=0.0, dt_s=0.5)
    demand = DemandConfig(arrival_vph={"N": 600, "E": 0, "S": 0, "W": 0})
    sim = IntersectionSim(cfg, demand)
    for step in range(180):
        sim.step(step * 0.5, _all_green())
    assert len(sim.exit_events) > 3


def test_queue_metrics_positive_at_red():
    cfg = SimConfig(seed=3, duration_s=40.0, warmup_s=0.0, dt_s=0.5)
    demand = DemandConfig(arrival_vph={"N": 900, "E": 0, "S": 0, "W": 0})
    sim = IntersectionSim(cfg, demand)
    for step in range(80):
        sim.step(step * 0.5, _all_red())
    samples = sim.sample_queue()
    total = sum(s["vehicles"] for s in samples.values())
    max_len = max(s["length_m"] for s in samples.values())
    assert total > 0
    assert max_len > 0


# ----------------------------------------------------------------------
# 感应控制
# ----------------------------------------------------------------------
def test_actuated_switches_after_min_green_without_demand():
    c = ActuatedController(_plan(), min_green_s=5.0, max_green_s=10.0,
                           gap_out_s=2.0)
    sig = c.update(0.0, _empty_obs(0.0))
    assert sig[("N", "through")] == "green"
    sig = c.update(7.1, _empty_obs(7.1))
    assert sig[("N", "through")] == "yellow"


def test_actuated_extends_with_demand():
    c = ActuatedController(_plan(), min_green_s=5.0, max_green_s=20.0,
                           gap_out_s=2.0)
    obs = ObservationSnapshot(ts=0.0, counts={("N", "through"): 5}, confidence=1.0)
    c.update(0.0, obs)
    sig = c.update(9.0, ObservationSnapshot(ts=9.0, counts={("N", "through"): 5},
                                            confidence=1.0))
    assert sig[("N", "through")] == "green"


def test_actuated_green_scales_with_demand():
    c = ActuatedController(_plan(), min_green_s=5.0, max_green_s=30.0,
                           gap_out_s=2.0, green_per_vehicle_s=1.0)
    obs = ObservationSnapshot(ts=0.0, counts={("N", "through"): 10}, confidence=1.0)
    c.update(0.0, obs)
    # target = 5 + 10*1 = 15s，10s 时仍应绿灯
    assert c.update(10.0, obs)[("N", "through")] == "green"
    # 16s 已超过 target -> 黄灯
    assert c.update(16.0, obs)[("N", "through")] == "yellow"


# ----------------------------------------------------------------------
# 指标统计口径
# ----------------------------------------------------------------------
def test_metrics_throughput_counts_exits_in_window_even_if_entered_before_warmup():
    from traffic.sim.metrics import MetricsCollector
    m = MetricsCollector(warmup_s=10.0)
    m.record_exit({
        "entered_ts": 5.0, "exit_ts": 20.0,
        "wait_s": 15.0, "delay_s": 10.0, "stops": 1, "approach": "N",
    })
    s = m.summary(60.0)
    # 出口发生在测量窗口内，通行量应计入
    assert s["exits"] == 1.0
    assert s["throughput_vph"] == pytest.approx(60.0)
    # 但延误样本要求车辆在预热期之后才进入，避免把预热期排队算进去
    assert s["avg_wait_s"] == 0.0


# ----------------------------------------------------------------------
# 感知误差注入与校准
# ----------------------------------------------------------------------
def test_perception_fn_fp_rates():
    p = PerceptionModel(PerceptionConfig(fn_rate=0.3, fp_per_min=3.0,
                                         latency_s=0.0, seed=1))
    total = 0
    n = 300
    for i in range(n):
        snapshot = p.observe({("N", "through"): 100}, float(i), 60.0)
        total += snapshot.counts[("N", "through")]
    mean = total / n
    # 100*(1-0.3) + 3 = 73
    assert 65.0 <= mean <= 80.0


def test_perception_latency_returns_stale_observation():
    p = PerceptionModel(PerceptionConfig(fn_rate=0.0, fp_per_min=0.0,
                                         latency_s=5.0, seed=1))
    p.observe({("N", "through"): 99}, 0.0, 1.0)
    # 延迟 5s：在 t=1 时还没有可用的历史观测
    snapshot = p.observe({("N", "through"): 50}, 1.0, 1.0)
    assert snapshot.counts.get(("N", "through"), 0) == 0
    # t=5 时看到 t=0 的旧值 99
    snapshot = p.observe({("N", "through"): 30}, 5.0, 1.0)
    assert snapshot.counts[("N", "through")] == 99


def test_count_estimator_debiases():
    est = CountEstimator(fn_rate=0.3, fp_per_min=3.0)
    e = est.estimate(70, interval_s=60.0)
    assert e.mean == pytest.approx((70.0 - 3.0) / 0.7, rel=1e-6)
    assert e.lower <= e.mean <= e.upper


def test_count_estimator_rejects_invalid_fn():
    with pytest.raises(ValueError):
        CountEstimator(fn_rate=1.0, fp_per_min=0.0)


# ----------------------------------------------------------------------
# 实验运行器
# ----------------------------------------------------------------------
def test_sim_tracks_arrivals_and_drops():
    cfg = SimConfig(seed=1, duration_s=20.0, warmup_s=0.0, dt_s=0.5,
                    max_vehicles_per_lane=1)
    demand = DemandConfig(arrival_vph={"N": 3600, "E": 0, "S": 0, "W": 0})
    sim = IntersectionSim(cfg, demand)
    for step in range(40):
        sim.step(step * 0.5, _all_red())
    assert sim.arrivals > 0
    assert sim.dropped_count > 0


def test_runner_produces_runs_and_summary(tmp_path):
    cfg = ExperimentConfig(
        scenarios=(Scenario(
            scenario_id="balanced",
            demand=DemandConfig(arrival_vph={"N": 600, "E": 600, "S": 600, "W": 600}),
            duration_s=60.0, warmup_s=10.0,
        ),),
        methods=("fixed", "actuated"),
        conditions=("ideal", "degraded"),
        seeds=(1, 2),
        dt_s=0.5,
        control_interval_s=1.0,
        output_dir=str(tmp_path),
    )
    result = run_experiment(cfg)
    assert len(result["runs"]) == 8
    assert os.path.exists(result["summary_csv"])
    assert os.path.exists(result["summary_json"])

    with open(result["summary_csv"], encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 4
    for col in ("scenario_id", "method", "condition", "avg_delay_s",
                "avg_queue_vehicles", "throughput_vph", "seeds"):
        assert col in rows[0]


def test_runner_is_reproducible(tmp_path):
    cfg = ExperimentConfig(
        scenarios=(Scenario(
            scenario_id="low",
            demand=DemandConfig(arrival_vph={"N": 300, "E": 300, "S": 300, "W": 300}),
            duration_s=40.0, warmup_s=5.0,
        ),),
        methods=("fixed", "corrected"),
        conditions=("corrected",),
        seeds=(3,),
        dt_s=0.5,
        control_interval_s=1.0,
        output_dir=str(tmp_path / "a"),
    )
    a = run_experiment(cfg)
    cfg2 = ExperimentConfig(
        scenarios=cfg.scenarios, methods=cfg.methods, conditions=cfg.conditions,
        seeds=cfg.seeds, dt_s=cfg.dt_s, control_interval_s=cfg.control_interval_s,
        output_dir=str(tmp_path / "b"),
    )
    b = run_experiment(cfg2)
    assert a["runs"][0]["metrics"] == b["runs"][0]["metrics"]


def test_runner_rejects_unknown_method(tmp_path):
    cfg = ExperimentConfig(
        scenarios=(Scenario("x", DemandConfig(), duration_s=10.0, warmup_s=0.0),),
        methods=("magic",), conditions=("ideal",), seeds=(1,),
        output_dir=str(tmp_path),
    )
    with pytest.raises(ValueError):
        run_experiment(cfg)


def test_runner_combos_limit_runs(tmp_path):
    cfg = ExperimentConfig(
        scenarios=(Scenario(
            "balanced",
            DemandConfig(arrival_vph={"N": 300, "E": 300, "S": 300, "W": 300}),
            duration_s=30.0, warmup_s=5.0,
        ),),
        methods=("fixed", "actuated"),
        conditions=("ideal", "degraded"),
        combos=(("fixed", "ideal"), ("actuated", "degraded")),
        seeds=(1,),
        output_dir=str(tmp_path),
    )
    result = run_experiment(cfg)
    assert len(result["runs"]) == 2
    assert {(r["method"], r["condition"]) for r in result["runs"]} == {
        ("fixed", "ideal"), ("actuated", "degraded")}


def test_low_demand_webster_does_not_silently_fall_back(tmp_path):
    cfg = ExperimentConfig(
        scenarios=(Scenario(
            "low",
            DemandConfig(arrival_vph={a: 150.0 for a in "NESW"}),
            duration_s=40.0, warmup_s=5.0,
        ),),
        methods=("webster",), conditions=("ideal",), seeds=(1,),
        output_dir=str(tmp_path),
    )
    result = run_experiment(cfg)
    run = result["runs"][0]
    assert run["plan_id"] == "webster"
    assert run.get("plan_note") is None


def test_severe_perception_condition_available():
    from traffic.sim.runner import VALID_CONDITIONS, _perception_config
    assert "severe" in VALID_CONDITIONS
    cfg = _perception_config("severe", 1)
    assert cfg.fn_rate >= 0.5
    assert cfg.latency_s >= 10.0


def test_corrected_lower_uses_lower_bound():
    est = CountEstimator(fn_rate=0.6, fp_per_min=10.0)
    c = ConfidenceCorrectedController(_plan(), est, interval_s=1.0,
                                      mode="lower")
    obs = ObservationSnapshot(ts=0.0, counts={("N", "through"): 1},
                              confidence=0.4)
    counts = c.corrected_counts(obs)
    expected = est.estimate(1, interval_s=1.0).lower
    assert counts[("N", "through")] == pytest.approx(expected)


def test_corrected_mode_rejects_unknown():
    est = CountEstimator(fn_rate=0.0, fp_per_min=0.0)
    with pytest.raises(ValueError):
        ConfidenceCorrectedController(_plan(), est, mode="median")
