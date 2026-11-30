# -*- coding: utf-8 -*-
"""仿真指标累计与汇总。"""
from __future__ import annotations

import statistics
from collections import defaultdict
from typing import Dict, List


class MetricsCollector:
    def __init__(self, warmup_s: float = 0.0) -> None:
        self.warmup_s = float(warmup_s)
        self.exits: List[Dict] = []
        self.queue_samples: List[Dict[str, float]] = []
        self.switch_count = 0

    def record_exit(self, event: Dict) -> None:
        # 全部保留：通行量按“出口时间”统计，延误按“进入时间”过滤
        self.exits.append(event)

    def record_queue_sample(self, ts: float,
                            per_lane: Dict[str, Dict[str, float]]) -> None:
        if ts < self.warmup_s:
            return
        vehicles = sum(float(v.get("vehicles", 0)) for v in per_lane.values())
        length = max((float(v.get("length_m", 0.0)) for v in per_lane.values()),
                     default=0.0)
        self.queue_samples.append({"ts": ts, "vehicles": vehicles,
                                   "length_m": length})

    def record_switch(self, count: int) -> None:
        self.switch_count = int(count)

    def summary(self, duration_s: float) -> Dict[str, float]:
        duration_s = max(1e-9, float(duration_s))
        # 通行量：出口发生在测量窗口内的车都算（即使它预热期就进来了）
        throughput_exits = [
            e for e in self.exits
            if float(e.get("exit_ts") or 0.0) >= self.warmup_s
        ]
        # 延误/等待：只统计预热期之后才进入的车，避免预热期排队污染
        delay_exits = [
            e for e in self.exits
            if float(e.get("entered_ts") or 0.0) >= self.warmup_s
        ]

        waits = [float(e.get("wait_s", 0.0)) for e in delay_exits]
        delays = [float(e.get("delay_s", 0.0)) for e in delay_exits]
        stops = [float(e.get("stops", 0)) for e in delay_exits]
        queue_vehicles = [s["vehicles"] for s in self.queue_samples]
        queue_lengths = [s["length_m"] for s in self.queue_samples]

        by_approach = defaultdict(list)
        for e in delay_exits:
            by_approach[str(e.get("approach", "?"))].append(float(e.get("wait_s", 0.0)))
        approach_means = [statistics.mean(v) for v in by_approach.values()]
        fairness = (max(approach_means) - min(approach_means)
                    if len(approach_means) > 1 else 0.0)

        def _mean(values: List[float]) -> float:
            return float(statistics.mean(values)) if values else 0.0

        return {
            "exits": float(len(throughput_exits)),
            "avg_wait_s": _mean(waits),
            "avg_delay_s": _mean(delays),
            "avg_stops": _mean(stops),
            "throughput_vph": len(throughput_exits) / duration_s * 3600.0,
            "avg_queue_vehicles": _mean(queue_vehicles),
            "max_queue_vehicles": max(queue_vehicles) if queue_vehicles else 0.0,
            "avg_queue_length_m": _mean(queue_lengths),
            "max_queue_length_m": max(queue_lengths) if queue_lengths else 0.0,
            "fairness_wait_s": fairness,
            "switch_count": float(self.switch_count),
            "queue_samples": float(len(self.queue_samples)),
        }
