# -*- coding: utf-8 -*-
r"""延迟感知估计器 + 共享周期控制器测试（第二轮 TDD）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_latency_shared.py -v
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.sim.controllers import (  # noqa: E402
    SharedCycleController,
    build_four_phase_plan,
)
from traffic.sim.intersection import DemandConfig  # noqa: E402
from traffic.sim.perception import (  # noqa: E402
    LatencyAwareEstimator,
    ObservationSnapshot,
)
from traffic.sim.runner import (  # noqa: E402
    ExperimentConfig,
    Scenario,
    run_experiment,
)


def _plan():
    return build_four_phase_plan((20.0, 12.0, 20.0, 12.0))


def _obs(ts=0.0, counts=None):
    return ObservationSnapshot(ts=ts, counts=counts or {}, confidence=1.0)


# ----------------------------------------------------------------------
# 延迟感知估计
# ----------------------------------------------------------------------
def test_latency_estimator_predicts_rising_queue():
    est = LatencyAwareEstimator(fn_rate=0.0, fp_per_min=0.0, window_s=30.0)
    for ts, value in [(0.0, 1), (2.0, 3), (4.0, 5), (6.0, 7)]:
        est.observe(("N", "through"), ts, value, t_now=6.0, interval_s=1.0)
    e = est.predict(("N", "through"), t_now=10.0)
    # 线性趋势 1 + 1.0*t -> t=10 时约 11
    assert e.mean == pytest.approx(11.0, abs=1.5)
    assert e.lower <= e.mean <= e.upper


def test_latency_estimator_falls_back_to_last_value():
    est = LatencyAwareEstimator(fn_rate=0.0, fp_per_min=0.0)
    est.observe(("N", "through"), 0.0, 5, t_now=0.0, interval_s=1.0)
    e = est.predict(("N", "through"), t_now=5.0)
    assert e.mean == pytest.approx(5.0)


def test_latency_estimator_unknown_movement_is_zero():
    est = LatencyAwareEstimator(fn_rate=0.0, fp_per_min=0.0)
    e = est.predict(("X", "through"), t_now=1.0)
    assert e.mean == 0.0


def test_latency_estimator_compensates_undercount():
    est = LatencyAwareEstimator(fn_rate=0.5, fp_per_min=0.0, window_s=30.0)
    for ts, value in [(0.0, 2), (2.0, 2), (4.0, 2), (6.0, 2)]:
        est.observe(("N", "through"), ts, value, t_now=6.0, interval_s=1.0)
    e = est.predict(("N", "through"), t_now=6.0)
    # 观测 2，漏检 50% -> 去偏后约 4
    assert e.mean == pytest.approx(4.0, abs=0.5)


# ----------------------------------------------------------------------
# 共享周期控制器
# ----------------------------------------------------------------------
def test_shared_cycle_allocates_green_by_demand():
    c = SharedCycleController(_plan(), cycle_s=80.0, min_green_s=8.0,
                              max_green_s=40.0)
    c.update(0.0, _obs(counts={("N", "through"): 10, ("S", "through"): 10,
                               ("E", "through"): 1}))
    greens = c.current_greens
    assert sum(greens) + 4 * (3 + 1) == pytest.approx(80.0)
    assert all(g >= 8.0 - 1e-9 for g in greens)
    assert greens[0] > greens[2]


def test_shared_cycle_zero_demand_still_sum_to_cycle():
    c = SharedCycleController(_plan(), cycle_s=80.0, min_green_s=8.0,
                              max_green_s=40.0)
    c.update(0.0, _obs())
    assert sum(c.current_greens) + 16.0 == pytest.approx(80.0)


def test_shared_cycle_advances_phase():
    c = SharedCycleController(_plan(), cycle_s=80.0, min_green_s=8.0,
                              max_green_s=40.0)
    c.update(0.0, _obs())
    g = c.current_greens
    sig = c.update(g[0] + 3 + 1 + 0.1, _obs())
    assert sig[("N", "left")] == "green"
    assert c.switch_count >= 1


def test_shared_cycle_rejects_impossible_cycle():
    with pytest.raises(ValueError):
        SharedCycleController(_plan(), cycle_s=40.0, min_green_s=8.0,
                              max_green_s=40.0)


def test_adaptive_cycle_grows_with_demand():
    def _ctl():
        return SharedCycleController(
            _plan(), cycle_s=48.0, min_green_s=8.0, max_green_s=40.0,
            demand_source="raw", adaptive_cycle=True,
            cycle_min_s=48.0, cycle_max_s=120.0,
            cycle_base_s=48.0, cycle_per_vehicle_s=1.0,
        )

    busy = _ctl()
    busy.update(0.0, _obs(counts={("N", "through"): 30}))
    idle = _ctl()
    idle.update(0.0, _obs())
    assert busy.current_cycle_s > idle.current_cycle_s
    assert idle.current_cycle_s == pytest.approx(48.0)


# ----------------------------------------------------------------------
# 运行器支持共享周期方法
# ----------------------------------------------------------------------
def test_runner_supports_shared_methods(tmp_path):
    methods = ("shared", "shared_mean", "shared_latency",
               "shared_adaptive", "shared_adaptive_mean",
               "shared_adaptive_latency")
    cfg = ExperimentConfig(
        scenarios=(Scenario(
            "balanced",
            DemandConfig(arrival_vph={"N": 300, "E": 300, "S": 300, "W": 300}),
            duration_s=40.0, warmup_s=5.0,
        ),),
        methods=methods,
        conditions=("severe",),
        seeds=(1,),
        output_dir=str(tmp_path),
    )
    result = run_experiment(cfg)
    assert len(result["runs"]) == len(methods)
    assert {r["method"] for r in result["runs"]} == set(methods)
