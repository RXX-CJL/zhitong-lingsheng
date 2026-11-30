# -*- coding: utf-8 -*-
"""感知误差注入与计数校准。

仿真器提供真值；`PerceptionModel` 按漏检率、误检率、延迟生成“检测观测”；
`CountEstimator` 用已知误差率做去偏，得到控制器可用的估计值。

重要限制：仿真里的误差率是“已知校准参数”，相当于理想校准器。
真实系统必须从带标注的数据估计误差率，不能把这里的结论当成“校准已解决”。
"""
from __future__ import annotations

import math
import random
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Deque, Dict, Hashable, Mapping, Tuple


@dataclass(frozen=True)
class ObservationSnapshot:
    ts: float
    counts: Mapping[Tuple[str, str], float]
    confidence: float
    source: str = "observed"

    def __post_init__(self) -> None:
        object.__setattr__(self, "counts", dict(self.counts))


@dataclass(frozen=True)
class PerceptionConfig:
    fn_rate: float = 0.0
    fp_per_min: float = 0.0
    latency_s: float = 0.0
    seed: int = 0

    def __post_init__(self) -> None:
        if not (0.0 <= self.fn_rate < 1.0):
            raise ValueError("fn_rate 必须在 [0,1)")
        if self.fp_per_min < 0:
            raise ValueError("fp_per_min 不能为负")
        if self.latency_s < 0:
            raise ValueError("latency_s 不能为负")


def _poisson(rng: random.Random, lam: float) -> int:
    if lam <= 0:
        return 0
    # Knuth
    limit = math.exp(-lam)
    k = 0
    p = 1.0
    while True:
        k += 1
        p *= rng.random()
        if p <= limit:
            return k - 1


class PerceptionModel:
    """从真值生成带漏检、误检和延迟的观测。"""

    def __init__(self, config: PerceptionConfig) -> None:
        self.config = config
        self._rng = random.Random(int(config.seed))
        self._buffer: Deque[Tuple[float, ObservationSnapshot]] = deque()

    def observe(self, true_counts: Mapping[Tuple[str, str], int],
                t: float, interval_s: float) -> ObservationSnapshot:
        counts: Dict[Tuple[str, str], int] = {}
        expected_fp = self.config.fp_per_min / 60.0 * float(interval_s)
        for key, q in true_counts.items():
            q = max(0, int(q))
            detected = sum(1 for _ in range(q)
                           if self._rng.random() >= self.config.fn_rate)
            detected += _poisson(self._rng, expected_fp)
            counts[key] = detected

        current = ObservationSnapshot(
            ts=float(t), counts=counts,
            confidence=1.0 - self.config.fn_rate,
        )
        self._buffer.append((float(t), current))
        while self._buffer and t - self._buffer[0][0] > 300.0:
            self._buffer.popleft()

        target = float(t) - self.config.latency_s
        if target < 0:
            return ObservationSnapshot(ts=float(t), counts={},
                                       confidence=current.confidence,
                                       source="latency_warmup")
        chosen = None
        for ts, snapshot in self._buffer:
            if ts <= target + 1e-9:
                chosen = snapshot
            else:
                break
        return chosen or ObservationSnapshot(ts=float(t), counts={},
                                             confidence=current.confidence,
                                             source="latency_warmup")


@dataclass(frozen=True)
class CountEstimate:
    mean: float
    lower: float
    upper: float


class CountEstimator:
    """用漏检率/误检率对观测计数去偏。

    估计式：
        mean = max(0, (observed - E[FP]) / (1 - fn_rate))
    这是矩估计，不是贝叶斯后验；上下界用正态近似。
    """

    def __init__(self, fn_rate: float, fp_per_min: float) -> None:
        if not (0.0 <= fn_rate < 1.0):
            raise ValueError("fn_rate 必须在 [0,1)")
        if fp_per_min < 0:
            raise ValueError("fp_per_min 不能为负")
        self.fn_rate = float(fn_rate)
        self.fp_per_min = float(fp_per_min)

    def estimate(self, observed: float, interval_s: float) -> CountEstimate:
        obs = max(0.0, float(observed))
        expected_fp = self.fp_per_min / 60.0 * float(interval_s)
        denom = 1.0 - self.fn_rate
        mean = max(0.0, (obs - expected_fp) / denom)
        variance = (obs + expected_fp) / (denom * denom)
        sd = math.sqrt(variance)
        return CountEstimate(mean=mean,
                             lower=max(0.0, mean - 1.96 * sd),
                             upper=mean + 1.96 * sd)


class LatencyAwareEstimator:
    """在去偏计数的基础上，用最近窗口的线性趋势补偿感知延迟。

    输入是“带时间戳的观测”，输出是“对当前时刻 t_now 的预测”。

    限制：
      - 线性趋势只是一阶近似；排队快速增长/消散时会滞后。
      - 预测被限制在历史最大值的 2 倍 + 5 以内，防止外推爆炸。
      - 误差率仍然假定已知；真实系统必须从标注数据估计。
    """

    def __init__(self, fn_rate: float, fp_per_min: float,
                 window_s: float = 20.0, max_samples: int = 60) -> None:
        if window_s <= 0:
            raise ValueError("window_s 必须大于 0")
        self.base = CountEstimator(fn_rate, fp_per_min)
        self.window_s = float(window_s)
        self.max_samples = int(max_samples)
        self._history: Dict[Hashable, Deque[Tuple[float, float]]] = defaultdict(
            lambda: deque(maxlen=self.max_samples))

    def observe(self, movement: Hashable, ts: float, observed: float,
                t_now: float, interval_s: float) -> CountEstimate:
        estimate = self.base.estimate(observed, interval_s)
        history = self._history[movement]
        history.append((float(ts), float(estimate.mean)))
        while history and t_now - history[0][0] > self.window_s:
            history.popleft()
        return self.predict(movement, t_now)

    def predict(self, movement: Hashable, t_now: float) -> CountEstimate:
        history = list(self._history.get(movement, ()))
        if not history:
            return CountEstimate(0.0, 0.0, 0.0)
        if len(history) < 3:
            last = history[-1][1]
            return CountEstimate(last, last, last)

        n = len(history)
        mean_t = sum(t for t, _ in history) / n
        mean_y = sum(y for _, y in history) / n
        var_t = sum((t - mean_t) ** 2 for t, _ in history)
        if var_t <= 1e-9:
            last = history[-1][1]
            return CountEstimate(last, last, last)

        cov = sum((t - mean_t) * (y - mean_y) for t, y in history)
        slope = cov / var_t
        intercept = mean_y - slope * mean_t
        predicted = intercept + slope * float(t_now)

        max_observed = max(y for _, y in history)
        predicted = max(0.0, min(predicted, max_observed * 2.0 + 5.0))

        residuals = [y - (intercept + slope * t) for t, y in history]
        residual_sd = (math.sqrt(sum(r * r for r in residuals) / (n - 2))
                       if n > 2 else 0.0)
        sd = residual_sd + math.sqrt(max(predicted, 0.0))
        return CountEstimate(
            mean=predicted,
            lower=max(0.0, predicted - 1.96 * sd),
            upper=predicted + 1.96 * sd,
        )
