# -*- coding: utf-8 -*-
r"""Webster 单点配时单测（TDD 第二批）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_webster.py -v
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.contracts import MetricStatus  # noqa: E402
from traffic.webster import (  # noqa: E402
    WebsterInputs,
    WebsterPhaseInput,
    compute_webster,
)


def _two_phase(q1=500, q2=500, s1=1800, s2=1800, **kw):
    base = dict(
        phases=(
            WebsterPhaseInput("P1", design_flow_vph=q1,
                              saturation_flow_vphpl=s1, lanes=1),
            WebsterPhaseInput("P2", design_flow_vph=q2,
                              saturation_flow_vphpl=s2, lanes=1),
        ),
        startup_lost_s=2.0, yellow_s=3.0, all_red_s=1.0,
        cycle_min_s=40.0, cycle_max_s=120.0,
        min_green_s=8.0, max_green_s=60.0,
    )
    base.update(kw)
    return WebsterInputs(**base)


# ----------------------------------------------------------------------
# 手算样例
# ----------------------------------------------------------------------
def test_hand_checked_two_phase():
    r = compute_webster(_two_phase())
    assert r.validity.status == MetricStatus.OK
    assert r.y_total == pytest.approx(1000.0 / 1800.0, abs=1e-9)
    assert r.lost_time_s == pytest.approx(12.0)
    # C = (1.5*12+5)/(1-0.5556) = 23/0.4444 = 51.75
    assert r.cycle_s == pytest.approx(51.75, abs=1e-6)
    p1 = r.phase_results[0]
    assert p1.effective_green_s == pytest.approx(19.875, abs=1e-6)
    assert p1.green_s == pytest.approx(21.875, abs=1e-6)
    assert p1.degree_of_saturation == pytest.approx(0.7232, abs=1e-3)
    assert r.plan is not None
    assert r.plan.validate().status == MetricStatus.OK
    assert r.plan.cycle_s == pytest.approx(51.75, abs=1e-6)


def test_plan_phase_durations_sum_to_cycle():
    r = compute_webster(_two_phase())
    total = sum(p.green_s + p.yellow_s + p.all_red_s for p in r.plan.phases)
    assert total == pytest.approx(r.plan.cycle_s, abs=1e-6)


# ----------------------------------------------------------------------
# 不可行输入
# ----------------------------------------------------------------------
def test_oversaturated_is_uncomputable():
    r = compute_webster(_two_phase(q1=1800, q2=1800))
    assert r.validity.status == MetricStatus.UNCOMPUTABLE
    assert "过饱和" in r.validity.reason
    assert r.plan is None


def test_zero_demand_is_uncomputable():
    r = compute_webster(_two_phase(q1=0, q2=0))
    assert r.validity.status == MetricStatus.UNCOMPUTABLE
    assert r.plan is None


def test_zero_saturation_flow_rejected():
    with pytest.raises(ValueError):
        WebsterPhaseInput("P1", design_flow_vph=100,
                          saturation_flow_vphpl=0, lanes=1)


def test_negative_flow_rejected():
    with pytest.raises(ValueError):
        WebsterPhaseInput("P1", design_flow_vph=-1,
                          saturation_flow_vphpl=1800, lanes=1)


# ----------------------------------------------------------------------
# 周期上下限
# ----------------------------------------------------------------------
def test_cycle_clamped_to_min():
    r = compute_webster(_two_phase(q1=50, q2=50))
    assert r.validity.status == MetricStatus.OK
    assert r.cycle_s == pytest.approx(40.0)
    assert any("下限" in w for w in r.warnings)


def test_cycle_clamped_to_max_with_warning():
    # Y≈0.889 -> C_o≈207s，超过上限 120
    r = compute_webster(_two_phase(q1=800, q2=800))
    assert r.validity.status == MetricStatus.OK
    assert r.cycle_s == pytest.approx(120.0)
    assert any("上限" in w for w in r.warnings)


# ----------------------------------------------------------------------
# 最小绿灯注水
# ----------------------------------------------------------------------
def test_min_green_redistributes():
    r = compute_webster(_two_phase(q1=100, q2=1000, min_green_s=15.0))
    assert r.validity.status == MetricStatus.OK
    assert r.phase_results[0].green_s >= 15.0 - 1e-9
    assert r.plan.validate().status == MetricStatus.OK
    total = sum(p.green_s + p.yellow_s + p.all_red_s for p in r.plan.phases)
    assert total == pytest.approx(r.plan.cycle_s, abs=1e-6)


def test_infeasible_min_green_is_uncomputable():
    # 四个相位、每个最小绿灯 20s，但周期减损失不足以分配
    inputs = WebsterInputs(
        phases=tuple(
            WebsterPhaseInput(f"P{i}", design_flow_vph=300,
                              saturation_flow_vphpl=1800, lanes=1)
            for i in range(4)
        ),
        startup_lost_s=2.0, yellow_s=3.0, all_red_s=1.0,
        cycle_min_s=40.0, cycle_max_s=60.0,
        min_green_s=20.0, max_green_s=60.0,
    )
    r = compute_webster(inputs)
    assert r.validity.status == MetricStatus.UNCOMPUTABLE
    assert r.plan is None


def test_max_green_redistributes():
    r = compute_webster(_two_phase(q1=1000, q2=100, max_green_s=30.0))
    assert r.validity.status == MetricStatus.OK
    assert all(p.green_s <= 30.0 + 1e-9 for p in r.plan.phases)
    assert r.plan.validate().status == MetricStatus.OK


def test_low_demand_raises_cycle_to_satisfy_min_green():
    # 4 相位、每相位最小绿 8s、启动损失 2s、黄灯 3s、全红 1s：
    # 最小可行周期 = 4*(8+3+1) = 48s。
    # 低需求时 Webster 最优周期约 47.3s，低于该值；应抬到 48s，而不是判无解。
    inputs = WebsterInputs(
        phases=(
            WebsterPhaseInput("P1", 90, 1800, 1),
            WebsterPhaseInput("P2", 30, 1800, 1),
            WebsterPhaseInput("P3", 90, 1800, 1),
            WebsterPhaseInput("P4", 30, 1800, 1),
        ),
        startup_lost_s=2.0, yellow_s=3.0, all_red_s=1.0,
        cycle_min_s=40.0, cycle_max_s=120.0,
        min_green_s=8.0, max_green_s=60.0,
    )
    r = compute_webster(inputs)
    assert r.validity.status == MetricStatus.OK
    assert r.plan is not None
    assert r.cycle_s >= 48.0 - 1e-6
    assert all(p.green_s >= 8.0 - 1e-9 for p in r.phase_results)
    assert any("最小绿灯" in w for w in r.warnings)
