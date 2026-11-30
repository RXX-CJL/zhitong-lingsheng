# -*- coding: utf-8 -*-
"""信号控制器：固定配时、感应控制、可信度修正感应控制。

所有控制器都实现：
    update(t, observation) -> {(approach, movement): "green"|"yellow"|"red"}
"""
from __future__ import annotations

import math
from typing import Dict, Mapping, Tuple

from ..contracts import Phase, SignalPlan
from .perception import CountEstimator, LatencyAwareEstimator, ObservationSnapshot

PHASE_MOVEMENTS: Tuple[Tuple[Tuple[str, str], ...], ...] = (
    (("N", "through"), ("N", "right"), ("S", "through"), ("S", "right")),
    (("N", "left"), ("S", "left")),
    (("E", "through"), ("E", "right"), ("W", "through"), ("W", "right")),
    (("E", "left"), ("W", "left")),
)


def build_four_phase_plan(greens, yellow_s: float = 3.0,
                          all_red_s: float = 1.0,
                          plan_id: str = "four_phase") -> SignalPlan:
    greens = tuple(float(g) for g in greens)
    if len(greens) != len(PHASE_MOVEMENTS):
        raise ValueError(f"需要 {len(PHASE_MOVEMENTS)} 个绿灯时长，收到 {len(greens)}")
    phases = tuple(
        Phase(
            phase_id=f"P{i + 1}",
            green_s=greens[i],
            yellow_s=yellow_s,
            all_red_s=all_red_s,
            served_movements=PHASE_MOVEMENTS[i],
        )
        for i in range(len(greens))
    )
    cycle = sum(p.duration_s for p in phases)
    return SignalPlan(plan_id=plan_id, phases=phases, cycle_s=cycle,
                      source="manual")


def _signal_for(plan: SignalPlan, phase_index: int, state: str
                ) -> Dict[Tuple[str, str], str]:
    signal: Dict[Tuple[str, str], str] = {}
    for i, phase in enumerate(plan.phases):
        if i == phase_index:
            colour = {"green": "green", "yellow": "yellow",
                      "allred": "red"}.get(state, "red")
        else:
            colour = "red"
        for movement in phase.served_movements:
            signal[movement] = colour
    return signal


class FixedTimeController:
    """固定配时：完全由时间决定，不看观测。"""

    def __init__(self, plan: SignalPlan) -> None:
        if plan.validate().status.value != "ok":
            raise ValueError(f"配时方案不可用: {plan.validate().reason}")
        self.plan = plan
        self.switch_count = 0
        self._last_index = None

    def update(self, t: float, observation: ObservationSnapshot) -> Dict[Tuple[str, str], str]:
        pos = (float(t) + self.plan.offset_s) % self.plan.cycle_s
        acc = 0.0
        index = len(self.plan.phases) - 1
        state = "allred"
        for i, phase in enumerate(self.plan.phases):
            if pos < acc + phase.green_s:
                index, state = i, "green"
                break
            if pos < acc + phase.green_s + phase.yellow_s:
                index, state = i, "yellow"
                break
            if pos < acc + phase.duration_s:
                index, state = i, "allred"
                break
            acc += phase.duration_s

        if self._last_index is not None and index != self._last_index:
            self.switch_count += 1
        self._last_index = index
        return _signal_for(self.plan, index, state)


class ActuatedController:
    """感应控制：绿灯时长随需求放大，受最小/最大绿灯约束。

    绿灯目标时长：
        target = clamp(min_green + demand * green_per_vehicle_s, min, max)
    这样“观测到的需求大小”会真正影响控制，而不是只看有没有需求。
    """

    def __init__(self, plan: SignalPlan, min_green_s: float = 8.0,
                 max_green_s: float = 45.0, gap_out_s: float = 3.0,
                 green_per_vehicle_s: float = 1.5) -> None:
        if min_green_s <= 0 or max_green_s < min_green_s:
            raise ValueError("绿灯上下限非法")
        if gap_out_s < 0 or green_per_vehicle_s < 0:
            raise ValueError("gap_out / green_per_vehicle 不能为负")
        self.plan = plan
        self.min_green_s = float(min_green_s)
        self.max_green_s = float(max_green_s)
        self.gap_out_s = float(gap_out_s)
        self.green_per_vehicle_s = float(green_per_vehicle_s)

        self._phase_index = 0
        self._state = "green"
        self._state_start = 0.0
        self._last_demand_ts = 0.0
        self.switch_count = 0

    def update(self, t: float,
               observation: ObservationSnapshot) -> Dict[Tuple[str, str], str]:
        # 允许一次调用跨过多个状态（例如长时间没有 update）
        while True:
            phase = self.plan.phases[self._phase_index]
            if self._state == "green":
                elapsed = t - self._state_start
                if elapsed < self.min_green_s:
                    break
                demand = sum(float(observation.counts.get(m, 0))
                             for m in phase.served_movements)
                if demand > 0:
                    self._last_demand_ts = t
                target_green = min(
                    self.max_green_s,
                    max(self.min_green_s,
                        self.min_green_s + demand * self.green_per_vehicle_s),
                )
                if elapsed >= target_green:
                    self._state = "yellow"
                    self._state_start = t
                    continue
                if demand <= 0 and t - self._last_demand_ts >= self.gap_out_s:
                    self._state = "yellow"
                    self._state_start = t
                    continue
                break

            if self._state == "yellow":
                if t - self._state_start >= phase.yellow_s:
                    self._state = "allred"
                    self._state_start += phase.yellow_s
                    continue
                break

            # allred
            if t - self._state_start >= phase.all_red_s:
                self._phase_index = (self._phase_index + 1) % len(self.plan.phases)
                self.switch_count += 1
                self._state = "green"
                self._state_start += phase.all_red_s
                continue
            break

        return _signal_for(self.plan, self._phase_index, self._state)


class ConfidenceCorrectedController:
    """先用校准器修正观测计数，再交给感应控制器。

    注意：本类只改变“控制器看到的输入”，不改变仿真真值。
    """

    def __init__(self, plan: SignalPlan, estimator: CountEstimator,
                 min_green_s: float = 8.0, max_green_s: float = 45.0,
                 gap_out_s: float = 3.0, interval_s: float = 1.0,
                 green_per_vehicle_s: float = 1.5,
                 mode: str = "mean") -> None:
        if mode not in ("mean", "lower"):
            raise ValueError(f"未知修正模式: {mode}")
        self.estimator = estimator
        self.interval_s = float(interval_s)
        self.mode = mode
        self.inner = ActuatedController(plan, min_green_s=min_green_s,
                                        max_green_s=max_green_s,
                                        gap_out_s=gap_out_s,
                                        green_per_vehicle_s=green_per_vehicle_s)

    @property
    def switch_count(self) -> int:
        return self.inner.switch_count

    def corrected_counts(self, observation: ObservationSnapshot) -> Dict[Tuple[str, str], float]:
        corrected = {}
        for movement, count in observation.counts.items():
            estimate = self.estimator.estimate(count, interval_s=self.interval_s)
            corrected[movement] = (estimate.lower if self.mode == "lower"
                                   else estimate.mean)
        return corrected

    def update(self, t: float,
               observation: ObservationSnapshot) -> Dict[Tuple[str, str], str]:
        snapshot = ObservationSnapshot(
            ts=observation.ts,
            counts=self.corrected_counts(observation),
            confidence=observation.confidence,
            source="corrected",
        )
        return self.inner.update(t, snapshot)


class SharedCycleController:
    """共享周期控制器：周期固定，按需求分配各相位绿灯。

    与 `ActuatedController` 的区别：
      - 不再让每个相位独立决定“绿灯延长到多久”，避免周期被单相需求拉长；
      - 每个周期开始时按各相位需求比例分配可用绿灯，受最小/最大绿约束；
      - 需求可以来自原始观测、均值去偏或延迟感知预测。
    """

    def __init__(self, plan: SignalPlan, cycle_s: float = 80.0,
                 min_green_s: float = 8.0, max_green_s: float = 40.0,
                 demand_source: str = "raw", estimator=None,
                 interval_s: float = 1.0,
                 adaptive_cycle: bool = False,
                 cycle_min_s: float = None, cycle_max_s: float = None,
                 cycle_base_s: float = None,
                 cycle_per_vehicle_s: float = 1.0) -> None:
        n = len(plan.phases)
        if n == 0:
            raise ValueError("方案没有相位")
        lost = sum(p.yellow_s + p.all_red_s for p in plan.phases)
        min_feasible = n * min_green_s + lost
        max_feasible = n * max_green_s + lost

        if cycle_per_vehicle_s < 0:
            raise ValueError("cycle_per_vehicle_s 不能为负")

        if adaptive_cycle:
            cmin = float(cycle_min_s if cycle_min_s is not None
                         else min_feasible)
            cmax = float(cycle_max_s if cycle_max_s is not None
                         else max_feasible)
            base = float(cycle_base_s if cycle_base_s is not None else cycle_s)
            if cmin < min_feasible - 1e-9:
                raise ValueError(f"周期下限 {cmin}s 小于最小可行周期 {min_feasible}s")
            if cmax < cmin:
                raise ValueError("周期上限不能小于下限")
            if cmax > max_feasible + 1e-9:
                raise ValueError(f"周期上限 {cmax}s 大于最大可行周期 {max_feasible}s")
            if base < cmin - 1e-9 or base > cmax + 1e-9:
                raise ValueError("周期基准必须在上下限内")
            self.cycle_min_s = cmin
            self.cycle_max_s = cmax
            self.cycle_base_s = base
            self.cycle_s = base
        else:
            if cycle_s < min_feasible - 1e-9:
                raise ValueError(
                    f"周期 {cycle_s}s 小于最小可行周期 {min_feasible}s")
            if cycle_s > max_feasible + 1e-9:
                raise ValueError(
                    f"周期 {cycle_s}s 大于最大可行周期 {max_feasible}s")
            self.cycle_min_s = min_feasible
            self.cycle_max_s = max_feasible
            self.cycle_base_s = float(cycle_s)
            self.cycle_s = float(cycle_s)

        if demand_source not in ("raw", "mean", "latency"):
            raise ValueError(f"未知需求来源: {demand_source}")
        if demand_source != "raw" and estimator is None:
            raise ValueError("mean/latency 模式必须提供 estimator")

        self.plan = plan
        self.min_green_s = float(min_green_s)
        self.max_green_s = float(max_green_s)
        self.demand_source = demand_source
        self.estimator = estimator
        self.interval_s = float(interval_s)
        self.adaptive_cycle = bool(adaptive_cycle)
        self.cycle_per_vehicle_s = float(cycle_per_vehicle_s)
        self._lost = float(lost)

        self._greens = [self.min_green_s] * n
        self._phase_index = 0
        self._state = "green"
        self._state_start = 0.0
        self._started = False
        self.switch_count = 0

    @property
    def current_greens(self):
        return list(self._greens)

    @property
    def current_cycle_s(self) -> float:
        return float(self.cycle_s)

    def _demands(self, t: float, observation: ObservationSnapshot):
        counts = observation.counts
        if self.demand_source == "raw":
            return [sum(float(counts.get(m, 0.0)) for m in phase.served_movements)
                    for phase in self.plan.phases]
        if self.demand_source == "mean":
            return [sum(self.estimator.estimate(
                float(counts.get(m, 0.0)), self.interval_s).mean
                for m in phase.served_movements)
                for phase in self.plan.phases]
        # latency
        return [sum(self.estimator.observe(
            m, observation.ts, float(counts.get(m, 0.0)), t, self.interval_s).mean
            for m in phase.served_movements)
            for phase in self.plan.phases]

    def _allocate(self, demands, cycle_s: float = None):
        n = len(self.plan.phases)
        cycle = float(cycle_s) if cycle_s is not None else self.cycle_s
        available = cycle - self._lost
        base = n * self.min_green_s
        extra = available - base
        total = sum(max(0.0, d) for d in demands)
        if total <= 0:
            greens = [self.min_green_s + extra / n] * n
        else:
            greens = [self.min_green_s + extra * max(0.0, d) / total
                      for d in demands]

        greens = [min(self.max_green_s, max(self.min_green_s, g))
                  for g in greens]

        # 把因上下限截断剩下的绿灯按需求重新分配
        for _ in range(50):
            diff = available - sum(greens)
            if abs(diff) < 1e-9:
                break
            if diff > 0:
                free = [i for i, g in enumerate(greens)
                        if g < self.max_green_s - 1e-9]
                if not free:
                    break
                weights = [max(0.0, demands[i]) for i in free]
                wsum = sum(weights)
                if wsum <= 0:
                    weights = [1.0] * len(free)
                    wsum = float(len(free))
                for i, w in zip(free, weights):
                    greens[i] = min(self.max_green_s,
                                    greens[i] + diff * w / wsum)
            else:
                free = [i for i, g in enumerate(greens)
                        if g > self.min_green_s + 1e-9]
                if not free:
                    break
                for i in free:
                    greens[i] = max(self.min_green_s,
                                    greens[i] + diff / len(free))
        return greens

    def _begin_cycle(self, t: float, observation: ObservationSnapshot) -> None:
        demands = self._demands(t, observation)
        total = sum(max(0.0, d) for d in demands)
        if self.adaptive_cycle:
            self.cycle_s = min(
                self.cycle_max_s,
                max(self.cycle_min_s,
                    self.cycle_base_s + total * self.cycle_per_vehicle_s),
            )
        self._greens = self._allocate(demands, self.cycle_s)

    def update(self, t: float,
               observation: ObservationSnapshot) -> Dict[Tuple[str, str], str]:
        if not self._started:
            self._started = True
            self._state_start = float(t)
            self._phase_index = 0
            self._state = "green"
            self._begin_cycle(t, observation)

        guard = 0
        while guard < 1000:
            guard += 1
            phase = self.plan.phases[self._phase_index]
            if self._state == "green":
                if t - self._state_start >= self._greens[self._phase_index] - 1e-9:
                    self._state_start += self._greens[self._phase_index]
                    self._state = "yellow"
                    continue
                break
            if self._state == "yellow":
                if t - self._state_start >= phase.yellow_s - 1e-9:
                    self._state_start += phase.yellow_s
                    self._state = "allred"
                    continue
                break
            # allred
            if t - self._state_start >= phase.all_red_s - 1e-9:
                self._state_start += phase.all_red_s
                self._phase_index += 1
                self.switch_count += 1
                if self._phase_index >= len(self.plan.phases):
                    self._phase_index = 0
                    self._begin_cycle(t, observation)
                self._state = "green"
                continue
            break

        return _signal_for(self.plan, self._phase_index, self._state)
