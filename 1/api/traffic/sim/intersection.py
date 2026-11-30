# -*- coding: utf-8 -*-
"""确定性单路口微观仿真。

四个进口（N/E/S/W），每个进口左/直/右三条车道；车辆沿进口道向停止线行驶，
红灯停在停止线前，绿灯按饱和车头时距放行。所有随机性由种子控制，
同一配置重复运行结果逐字节一致。
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Dict, List, Mapping, Optional, Tuple

APPROACHES = ("N", "E", "S", "W")
MOVEMENTS = ("left", "through", "right")
DEFAULT_TURN_RATIOS = {"left": 0.2, "through": 0.6, "right": 0.2}


@dataclass(frozen=True)
class DemandConfig:
    arrival_vph: Mapping[str, float] = field(
        default_factory=lambda: {a: 300.0 for a in APPROACHES})
    turn_ratios: Mapping[str, Mapping[str, float]] = field(
        default_factory=lambda: {a: dict(DEFAULT_TURN_RATIOS) for a in APPROACHES})
    burst_start_s: Optional[float] = None
    burst_duration_s: float = 0.0
    burst_multiplier: float = 1.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "arrival_vph",
                           {str(k): float(v) for k, v in dict(self.arrival_vph).items()})
        object.__setattr__(self, "turn_ratios",
                           {str(k): {str(m): float(v) for m, v in dict(ratios).items()}
                            for k, ratios in dict(self.turn_ratios).items()})
        for approach, rate in self.arrival_vph.items():
            if rate < 0:
                raise ValueError(f"{approach} 到达率不能为负")
        for approach, ratios in self.turn_ratios.items():
            if sum(ratios.values()) <= 0:
                raise ValueError(f"{approach} 转向比例之和必须大于 0")

    def rate_at(self, t: float) -> Dict[str, float]:
        out = {a: float(self.arrival_vph.get(a, 0.0)) for a in APPROACHES}
        if self.burst_start_s is not None:
            start = float(self.burst_start_s)
            if start <= t < start + float(self.burst_duration_s):
                for a in out:
                    out[a] *= float(self.burst_multiplier)
        return out

    def total_vph(self) -> float:
        return sum(float(self.arrival_vph.get(a, 0.0)) for a in APPROACHES)


@dataclass(frozen=True)
class SimConfig:
    seed: int = 0
    duration_s: float = 600.0
    warmup_s: float = 0.0
    dt_s: float = 0.5
    approach_length_m: float = 180.0
    queue_zone_m: float = 80.0
    free_speed_mps: float = 13.89
    saturation_headway_s: float = 2.0
    min_gap_m: float = 2.0
    vehicle_length_m: float = 4.5
    accel_mps2: float = 2.0
    decel_mps2: float = 4.0
    intersection_travel_time_s: float = 4.0
    max_vehicles_per_lane: int = 60
    reaction_time_s: float = 1.0

    def __post_init__(self) -> None:
        if self.duration_s <= 0 or self.dt_s <= 0:
            raise ValueError("duration/dt 必须大于 0")
        if self.warmup_s < 0 or self.warmup_s >= self.duration_s:
            raise ValueError("warmup 必须在 [0, duration) 内")
        if self.approach_length_m <= 0 or self.queue_zone_m <= 0:
            raise ValueError("进口道长度/排队区必须大于 0")
        if self.free_speed_mps <= 0 or self.saturation_headway_s <= 0:
            raise ValueError("自由流速度/饱和车头时距必须大于 0")


@dataclass(frozen=True)
class LaneSimConfig:
    lane_id: str
    approach: str
    movement: str
    free_speed_mps: float = 13.89
    saturation_headway_s: float = 2.0


def default_lanes(config: Optional[SimConfig] = None) -> Tuple[LaneSimConfig, ...]:
    cfg = config or SimConfig()
    return tuple(
        LaneSimConfig(
            lane_id=f"{approach}_{movement}",
            approach=approach,
            movement=movement,
            free_speed_mps=cfg.free_speed_mps,
            saturation_headway_s=cfg.saturation_headway_s,
        )
        for approach in APPROACHES for movement in MOVEMENTS
    )


@dataclass
class Vehicle:
    vid: int
    approach: str
    movement: str
    lane_id: str
    pos: float                 # 距停止线的距离（米），向 0 递减
    speed: float
    length: float
    entered_ts: float
    free_flow_time: float
    wait_s: float = 0.0
    stop_s: float = 0.0
    stops: int = 0
    was_stopped: bool = False
    crossed_ts: Optional[float] = None
    exit_ts: Optional[float] = None


class IntersectionSim:
    """时间步进微观仿真。"""

    def __init__(self, config: SimConfig, demand: DemandConfig,
                 lanes: Optional[Tuple[LaneSimConfig, ...]] = None) -> None:
        self.config = config
        self.demand = demand
        self.lanes = tuple(lanes) if lanes is not None else default_lanes(config)
        self._lane_by_id = {lane.lane_id: lane for lane in self.lanes}
        self._rngs = {a: random.Random(int(config.seed) * 1009 + i)
                      for i, a in enumerate(APPROACHES)}
        self._next_arrival: Dict[str, float] = {a: 0.0 for a in APPROACHES}
        self._active: List[Vehicle] = []
        self._crossing: List[Vehicle] = []
        self._last_discharge: Dict[str, float] = {}
        self._next_vid = 0
        self._last_t = -math.inf

        self.exit_events: List[Dict] = []
        self.dropped_count = 0
        self.arrivals = 0

    # ------------------------------------------------------------------
    # 主循环
    # ------------------------------------------------------------------
    def step(self, t: float, signal: Mapping[Tuple[str, str], str]) -> None:
        self._spawn(t)
        dt = self.config.dt_s

        for lane in self.lanes:
            vehicles = sorted(
                (v for v in self._active if v.lane_id == lane.lane_id),
                key=lambda v: v.pos,
            )
            leader: Optional[Vehicle] = None
            for v in vehicles:
                state = signal.get((lane.approach, lane.movement), "red")
                desired = lane.free_speed_mps
                stopping = False

                if v.crossed_ts is None and v.pos <= 3.0:
                    if state == "red":
                        stopping = True
                        desired = 0.0
                    elif state == "yellow" and v.pos > 1.5:
                        stopping = True
                        desired = 0.0

                if leader is not None:
                    gap = v.pos - leader.pos - leader.length
                    safe_gap = self.config.min_gap_m + v.speed * self.config.reaction_time_s
                    if gap < safe_gap:
                        follow = leader.speed + \
                            (gap - self.config.min_gap_m) / self.config.reaction_time_s
                        desired = min(desired, max(0.0, follow))

                if desired >= v.speed:
                    v.speed = min(desired, v.speed + self.config.accel_mps2 * dt)
                else:
                    v.speed = max(desired, v.speed - self.config.decel_mps2 * dt)

                new_pos = v.pos - v.speed * dt
                if stopping and new_pos < 0.5:
                    new_pos = 0.5
                    v.speed = 0.0
                if leader is not None:
                    min_pos = leader.pos + leader.length + self.config.min_gap_m
                    if new_pos < min_pos:
                        new_pos = min_pos
                        if v.speed > leader.speed:
                            v.speed = leader.speed
                v.pos = max(0.0, new_pos)

                if v.speed < 0.5:
                    v.wait_s += dt
                    v.stop_s += dt
                    if not v.was_stopped:
                        v.stops += 1
                        v.was_stopped = True
                else:
                    v.was_stopped = False

                if v.crossed_ts is None and v.pos <= 0.0 and state in ("green", "yellow"):
                    last = self._last_discharge.get(lane.lane_id, -1e9)
                    if t - last >= lane.saturation_headway_s - 1e-9:
                        v.crossed_ts = t
                        v.exit_ts = t + self.config.intersection_travel_time_s
                        self._last_discharge[lane.lane_id] = t
                        self._active.remove(v)
                        self._crossing.append(v)
                    else:
                        v.pos = 0.0
                        v.speed = 0.0

                leader = v

        for v in list(self._crossing):
            if v.exit_ts is not None and t >= v.exit_ts:
                self._crossing.remove(v)
                self.exit_events.append({
                    "vid": v.vid,
                    "approach": v.approach,
                    "movement": v.movement,
                    "lane_id": v.lane_id,
                    "entered_ts": v.entered_ts,
                    "crossed_ts": v.crossed_ts,
                    "exit_ts": v.exit_ts,
                    "wait_s": v.wait_s,
                    "stop_s": v.stop_s,
                    "stops": v.stops,
                    "delay_s": max(0.0, (v.exit_ts - v.entered_ts) - v.free_flow_time),
                })

        self._last_t = t

    # ------------------------------------------------------------------
    # 查询
    # ------------------------------------------------------------------
    def active(self) -> List[Vehicle]:
        return list(self._active)

    def sample_queue(self) -> Dict[str, Dict[str, float]]:
        """每车道排队：车辆数 + 队列长度（停止线到最远排队车前端的距离）。"""
        out: Dict[str, Dict[str, float]] = {}
        for lane in self.lanes:
            queued = [v for v in self._active
                      if v.lane_id == lane.lane_id
                      and v.speed < 0.5 and v.pos <= self.config.queue_zone_m]
            out[lane.lane_id] = {
                "vehicles": len(queued),
                "length_m": max((v.pos for v in queued), default=0.0),
            }
        return out

    def true_queue_counts(self) -> Dict[Tuple[str, str], int]:
        counts: Dict[Tuple[str, str], int] = {}
        for lane in self.lanes:
            key = (lane.approach, lane.movement)
            counts[key] = sum(
                1 for v in self._active
                if v.lane_id == lane.lane_id
                and v.speed < 0.5 and v.pos <= self.config.queue_zone_m
            )
        return counts

    def drain_exit_events(self) -> List[Dict]:
        events = self.exit_events
        self.exit_events = []
        return events

    # ------------------------------------------------------------------
    # 到达
    # ------------------------------------------------------------------
    def _spawn(self, t: float) -> None:
        rates = self.demand.rate_at(t)
        for approach in APPROACHES:
            rate = rates.get(approach, 0.0)
            if rate <= 0:
                # 没有需求时把下一次到达推远，避免空转
                self._next_arrival[approach] = max(self._next_arrival[approach],
                                                   t + 3600.0)
                continue

            while self._next_arrival[approach] <= t:
                self._next_arrival[approach] += self._draw_interarrival(approach, t)
                self.arrivals += 1
                movement = self._choose_movement(approach)
                lane_id = f"{approach}_{movement}"
                lane = self._lane_by_id.get(lane_id)
                if lane is None:
                    continue
                same = [v for v in self._active if v.lane_id == lane_id]
                if len(same) >= self.config.max_vehicles_per_lane or any(
                        v.pos > self.config.approach_length_m - 6.0 for v in same):
                    self.dropped_count += 1
                    continue

                self._next_vid += 1
                self._active.append(Vehicle(
                    vid=self._next_vid,
                    approach=approach,
                    movement=movement,
                    lane_id=lane_id,
                    pos=self.config.approach_length_m,
                    speed=lane.free_speed_mps,
                    length=self.config.vehicle_length_m,
                    entered_ts=t,
                    free_flow_time=(self.config.approach_length_m / lane.free_speed_mps
                                    + self.config.intersection_travel_time_s),
                ))

    def _draw_interarrival(self, approach: str, t: float) -> float:
        rate = self.demand.rate_at(t).get(approach, 0.0)
        if rate <= 0:
            return 3600.0
        return self._rngs[approach].expovariate(rate / 3600.0)

    def _choose_movement(self, approach: str) -> str:
        ratios = self.demand.turn_ratios.get(approach) or DEFAULT_TURN_RATIOS
        r = self._rngs[approach].random()
        cumulative = 0.0
        for movement in MOVEMENTS:
            cumulative += float(ratios.get(movement, 0.0))
            if r <= cumulative:
                return movement
        return "through"
