# -*- coding: utf-8 -*-
"""Webster 单点配时（静态设计方法）。

公式（详见 docs/TRAFFIC_MAINLINE_DESIGN.md §4）：

    y_i = q_i / (s_i * n_i)
    Y   = Σ y_i
    L   = Σ (startup_lost + yellow + all_red)
    C_o = (1.5L + 5) / (1 - Y)
    g_eff_i = (y_i / Y) * (C - L)
    g_i     = g_eff_i + startup_lost

边界：
  - Y >= 1 -> 过饱和，返回 UNCOMPUTABLE 及原因，不给“看似精确”的方案。
  - 周期/最小绿灯/最大绿灯约束无解 -> 返回 UNCOMPUTABLE。
  - Webster 不是实时自适应控制；本项目只输出建议，不控制真实信号机。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from .contracts import (
    MetricStatus,
    Phase,
    SignalPlan,
    Validity,
)


@dataclass(frozen=True)
class WebsterPhaseInput:
    phase_id: str
    design_flow_vph: float
    saturation_flow_vphpl: float
    lanes: int = 1

    def __post_init__(self) -> None:
        if self.design_flow_vph < 0:
            raise ValueError("design_flow_vph 不能为负")
        if self.saturation_flow_vphpl <= 0:
            raise ValueError("saturation_flow_vphpl 必须大于 0")
        if self.lanes < 1:
            raise ValueError("lanes 至少为 1")


@dataclass(frozen=True)
class WebsterInputs:
    phases: Tuple[WebsterPhaseInput, ...]
    startup_lost_s: float = 2.0
    yellow_s: float = 3.0
    all_red_s: float = 1.0
    cycle_min_s: float = 40.0
    cycle_max_s: float = 120.0
    min_green_s: float = 8.0
    max_green_s: float = 60.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "phases", tuple(self.phases))
        if not self.phases:
            raise ValueError("至少需要一个相位")
        if self.startup_lost_s < 0 or self.yellow_s < 0 or self.all_red_s < 0:
            raise ValueError("损失时间/黄灯/全红不能为负")
        if self.cycle_min_s <= 0 or self.cycle_max_s < self.cycle_min_s:
            raise ValueError("周期上下限非法")
        if self.min_green_s <= 0 or self.max_green_s < self.min_green_s:
            raise ValueError("绿灯上下限非法")


@dataclass(frozen=True)
class PhaseResult:
    phase_id: str
    design_flow_vph: float
    saturation_flow_vphpl: float
    lanes: int
    y: float
    effective_green_s: float
    green_s: float
    degree_of_saturation: float
    clamped: str = ""


@dataclass(frozen=True)
class WebsterResult:
    plan: Optional[SignalPlan]
    cycle_s: Optional[float]
    y_total: float
    lost_time_s: float
    phase_results: Tuple[PhaseResult, ...]
    validity: Validity
    warnings: Tuple[str, ...] = ()


def _allocate_green(total: float, weights: Sequence[float],
                    mins: Sequence[float], maxs: Sequence[float]
                    ) -> Optional[List[float]]:
    """注水法：在 [min,max] 约束下按权重分配总绿灯。无解返回 None。"""
    n = len(weights)
    fixed: List[Optional[float]] = [None] * n
    free = set(range(n))
    remaining = float(total)

    if sum(mins) > total + 1e-9:
        return None
    if sum(maxs) < total - 1e-9:
        return None

    while free:
        wsum = sum(weights[i] for i in free)
        if wsum <= 1e-12:
            share = {i: remaining / len(free) for i in free}
        else:
            share = {i: remaining * weights[i] / wsum for i in free}

        # 每轮只固定一个最越界的相位，再按剩余量重算 —— 同时固定多个会
        # 把“本该分给另一个自由相位”的绿灯错误地锁死（实测：一相撞上限、
        # 一相撞下限时，同时固定会让总和少 13s，误判无解）。
        min_viol = [i for i in free if share[i] < mins[i] - 1e-9]
        max_viol = [i for i in free if share[i] > maxs[i] + 1e-9]
        if not min_viol and not max_viol:
            for i in free:
                fixed[i] = share[i]
            free.clear()
            break

        if max_viol:
            i = max(max_viol, key=lambda k: share[k] - maxs[k])
            fixed[i] = float(maxs[i])
        else:
            i = max(min_viol, key=lambda k: mins[k] - share[k])
            fixed[i] = float(mins[i])

        free.remove(i)
        remaining -= fixed[i]
        if remaining < -1e-9:
            return None

    values = [float(v) for v in fixed]  # type: ignore[arg-type]
    if abs(sum(values) - total) > 1e-6:
        return None
    return values


def compute_webster(inputs: WebsterInputs) -> WebsterResult:
    n = len(inputs.phases)
    lost_time = n * (inputs.startup_lost_s + inputs.yellow_s + inputs.all_red_s)

    ys = [p.design_flow_vph / (p.saturation_flow_vphpl * p.lanes)
          for p in inputs.phases]
    y_total = sum(ys)

    if y_total <= 1e-9:
        return WebsterResult(
            plan=None, cycle_s=None, y_total=0.0, lost_time_s=lost_time,
            phase_results=(), validity=Validity(
                MetricStatus.UNCOMPUTABLE,
                reason="所有相位设计流量为 0，无法生成配时建议"),
        )

    if y_total >= 1.0:
        return WebsterResult(
            plan=None, cycle_s=None, y_total=y_total, lost_time_s=lost_time,
            phase_results=(), validity=Validity(
                MetricStatus.UNCOMPUTABLE,
                reason=f"过饱和：临界流量比 Y={y_total:.3f} >= 1，需求超过通行能力"),
        )

    cycle_opt = (1.5 * lost_time + 5.0) / (1.0 - y_total)
    warnings: List[str] = []
    cycle = cycle_opt
    if cycle < inputs.cycle_min_s:
        cycle = inputs.cycle_min_s
        warnings.append(
            f"计算周期 {cycle_opt:.2f}s 低于下限 {inputs.cycle_min_s:.2f}s，已取限值")
    elif cycle > inputs.cycle_max_s:
        cycle = inputs.cycle_max_s
        warnings.append(
            f"计算周期 {cycle_opt:.2f}s 高于上限 {inputs.cycle_max_s:.2f}s，"
            f"已取限值；需求接近饱和，方案对波动敏感")

    effective_total = cycle - lost_time
    if effective_total <= 0:
        return WebsterResult(
            plan=None, cycle_s=None, y_total=y_total, lost_time_s=lost_time,
            phase_results=(), warnings=tuple(warnings),
            validity=Validity(
                MetricStatus.UNCOMPUTABLE,
                reason=f"周期 {cycle:.2f}s 不足以覆盖损失时间 {lost_time:.2f}s"),
        )

    # 最小绿灯约束可能要求比 Webster 最优周期更长的周期（低需求时很常见）。
    # 这时应把周期抬到最小可行值并留警告，而不是判无解或静默退回固定配时。
    min_physical = n * inputs.min_green_s
    total_physical = effective_total + n * inputs.startup_lost_s
    if total_physical < min_physical - 1e-9:
        required_cycle = lost_time + n * (inputs.min_green_s - inputs.startup_lost_s)
        if required_cycle <= inputs.cycle_max_s + 1e-9:
            cycle = max(cycle, required_cycle)
            warnings.append(
                f"计算周期 {cycle_opt:.2f}s 无法满足最小绿灯约束，"
                f"已提升至 {cycle:.2f}s")
            effective_total = cycle - lost_time
        else:
            return WebsterResult(
                plan=None, cycle_s=None, y_total=y_total, lost_time_s=lost_time,
                phase_results=(), warnings=tuple(warnings),
                validity=Validity(
                    MetricStatus.UNCOMPUTABLE,
                    reason=(f"最小绿灯约束所需周期 {required_cycle:.2f}s "
                            f"超过周期上限 {inputs.cycle_max_s:.2f}s")),
            )

    eff_greens = [y / y_total * effective_total for y in ys]
    total_physical = effective_total + n * inputs.startup_lost_s
    allocated = _allocate_green(
        total_physical,
        weights=ys,
        mins=[inputs.min_green_s] * n,
        maxs=[inputs.max_green_s] * n,
    )
    if allocated is None:
        return WebsterResult(
            plan=None, cycle_s=None, y_total=y_total, lost_time_s=lost_time,
            phase_results=(), warnings=tuple(warnings),
            validity=Validity(
                MetricStatus.UNCOMPUTABLE,
                reason=(f"绿灯约束无解：可用物理绿灯 {total_physical:.2f}s，"
                        f"最小绿灯合计 {n * inputs.min_green_s:.2f}s，"
                        f"最大绿灯合计 {n * inputs.max_green_s:.2f}s")),
        )

    phase_results: List[PhaseResult] = []
    phases: List[Phase] = []
    for i, p in enumerate(inputs.phases):
        physical = float(allocated[i])
        eff = physical - inputs.startup_lost_s
        if eff <= 0:
            return WebsterResult(
                plan=None, cycle_s=None, y_total=y_total,
                lost_time_s=lost_time, phase_results=(),
                warnings=tuple(warnings),
                validity=Validity(
                    MetricStatus.UNCOMPUTABLE,
                    reason=f"相位 {p.phase_id} 分配到的绿灯不足以覆盖启动损失"),
            )
        degree = ys[i] * cycle / eff if eff > 0 else float("inf")
        phase_results.append(PhaseResult(
            phase_id=p.phase_id,
            design_flow_vph=p.design_flow_vph,
            saturation_flow_vphpl=p.saturation_flow_vphpl,
            lanes=p.lanes,
            y=ys[i],
            effective_green_s=eff,
            green_s=physical,
            degree_of_saturation=degree,
        ))
        phases.append(Phase(
            phase_id=p.phase_id,
            green_s=physical,
            yellow_s=inputs.yellow_s,
            all_red_s=inputs.all_red_s,
            served_movements=(),
        ))

    plan = SignalPlan(
        plan_id="webster",
        phases=tuple(phases),
        cycle_s=float(cycle),
        lost_time_s=float(lost_time),
        source="webster",
        warnings=tuple(warnings),
    )

    if y_total > 0.9:
        warnings.append(
            f"临界流量比 Y={y_total:.3f} 接近 1，建议同时评估过饱和控制策略")

    return WebsterResult(
        plan=plan,
        cycle_s=float(cycle),
        y_total=float(y_total),
        lost_time_s=float(lost_time),
        phase_results=tuple(phase_results),
        validity=Validity(MetricStatus.OK, confidence=0.9,
                          flags=()),
        warnings=tuple(warnings),
    )
