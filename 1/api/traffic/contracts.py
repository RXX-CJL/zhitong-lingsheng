# -*- coding: utf-8 -*-
"""交通状态主线 · 数据契约

设计文档：`docs/TRAFFIC_MAINLINE_DESIGN.md`

原则：
  1. 每个指标都带 `Validity`；不可计算必须给原因，不能用默认值伪造。
  2. 坐标空间显式声明（ground / image），禁止跨空间比较。
  3. 纯标准库、可 JSON 序列化，便于落盘和跨模块传递。

本模块不依赖 numpy / cv2 / 数据库，单测可直接 import。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, fields
from enum import Enum
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple


SCHEMA_VERSION = "1.0"


class MetricStatus(str, Enum):
    """指标状态。UNCOMPUTABLE 必须带 reason。"""

    OK = "ok"
    DEGRADED = "degraded"
    UNCOMPUTABLE = "uncomputable"


class QualityFlag(str, Enum):
    """数据质量标记。可多选。"""

    UNCALIBRATED = "uncalibrated"
    NO_LANE_GEOMETRY = "no_lane_geometry"
    LOW_CONFIDENCE = "low_confidence"
    OCCLUDED = "occluded"
    TRACK_SWITCH = "track_switch"
    OUTSIDE_ROI = "outside_roi"
    STALE = "stale"
    EXTRAPOLATED = "extrapolated"
    WRONG_DIRECTION = "wrong_direction"
    DUPLICATE_SUPPRESSED = "duplicate_suppressed"


def to_jsonable(obj: Any) -> Any:
    """把契约对象递归转成 JSON 可序列化的值。"""
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, Point2D):
        return {"x": obj.x, "y": obj.y}
    if hasattr(obj, "__dataclass_fields__"):
        return {f.name: to_jsonable(getattr(obj, f.name)) for f in fields(obj)}
    if isinstance(obj, Mapping):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [to_jsonable(v) for v in obj]
    return obj


def _dc_dict(obj: Any) -> Dict[str, Any]:
    return {f.name: to_jsonable(getattr(obj, f.name)) for f in fields(obj)}


@dataclass(frozen=True)
class Point2D:
    x: float
    y: float

    def to_dict(self) -> Dict[str, float]:
        return {"x": self.x, "y": self.y}


@dataclass(frozen=True)
class Validity:
    """指标有效性。"""

    status: MetricStatus
    reason: Optional[str] = None
    confidence: float = 0.0
    flags: Tuple[QualityFlag, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.status, MetricStatus):
            object.__setattr__(self, "status", MetricStatus(self.status))
        object.__setattr__(
            self, "flags",
            tuple(f if isinstance(f, QualityFlag) else QualityFlag(f) for f in self.flags),
        )
        if not (0.0 <= float(self.confidence) <= 1.0):
            raise ValueError(f"confidence 必须在 [0,1]，收到 {self.confidence}")
        if self.status is MetricStatus.UNCOMPUTABLE and not self.reason:
            raise ValueError("UNCOMPUTABLE 必须给出 reason")

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class CameraCalibration:
    """相机标定。`calibrated=True` 时必须有 3x3 单应矩阵。"""

    camera_id: str
    frame_width: int
    frame_height: int
    method: str = "none"                     # ground_points | camera_params | none
    homography_px_to_ground: Optional[Tuple[float, ...]] = None
    rms_m: Optional[float] = None
    calibrated: bool = False
    confidence: float = 0.0
    note: Optional[str] = None

    def __post_init__(self) -> None:
        if self.calibrated and self.method == "none":
            raise ValueError("calibrated=True 时 method 不能是 none")
        if self.calibrated and self.homography_px_to_ground is None:
            raise ValueError("calibrated=True 时必须提供 homography_px_to_ground")
        if self.homography_px_to_ground is not None:
            if len(self.homography_px_to_ground) != 9:
                raise ValueError("单应矩阵必须是 9 个数（3x3 行优先）")
        if not (0.0 <= float(self.confidence) <= 1.0):
            raise ValueError("confidence 必须在 [0,1]")

    @classmethod
    def uncalibrated(cls, camera_id: str, frame_width: int, frame_height: int,
                     note: Optional[str] = None) -> "CameraCalibration":
        return cls(camera_id=camera_id, frame_width=frame_width,
                   frame_height=frame_height, method="none",
                   calibrated=False, confidence=0.0, note=note)

    def validity(self) -> Validity:
        if not self.calibrated:
            return Validity(MetricStatus.DEGRADED,
                            reason="相机未标定，米制指标不可用",
                            confidence=max(0.0, min(0.3, self.confidence or 0.3)),
                            flags=(QualityFlag.UNCALIBRATED,))
        return Validity(MetricStatus.OK, confidence=float(self.confidence))

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class Lane:
    """车道几何。未标注 polygon 时 `contains()` 返回 None。"""

    lane_id: str
    approach_id: str
    movement: str = "unknown"                # left | through | right | unknown
    polygon: Tuple[Point2D, ...] = ()
    centerline: Tuple[Point2D, ...] = ()
    width_m: Optional[float] = None
    validated: bool = False
    coordinate_space: str = "ground"         # ground | image

    def __post_init__(self) -> None:
        if self.movement not in ("left", "through", "right", "unknown"):
            raise ValueError(f"非法 movement: {self.movement}")
        if self.coordinate_space not in ("ground", "image"):
            raise ValueError(f"非法 coordinate_space: {self.coordinate_space}")
        object.__setattr__(self, "polygon", tuple(_as_point(p) for p in self.polygon))
        object.__setattr__(self, "centerline", tuple(_as_point(p) for p in self.centerline))

    def contains(self, p: Point2D) -> Optional[bool]:
        if not self.polygon:
            return None
        from .geometry import point_in_polygon
        return point_in_polygon(p, self.polygon)

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class CountingLine:
    """有向计数线。方向由 a -> b 定义（左侧为正，右手系）。"""

    line_id: str
    approach_id: str
    a: Point2D
    b: Point2D
    lane_id: Optional[str] = None
    allowed_direction: Optional[str] = None    # pos_to_neg | neg_to_pos | None
    coordinate_space: str = "ground"

    def __post_init__(self) -> None:
        object.__setattr__(self, "a", _as_point(self.a))
        object.__setattr__(self, "b", _as_point(self.b))
        if self.a == self.b:
            raise ValueError(f"计数线 {self.line_id} 两端点重合")
        if self.coordinate_space not in ("ground", "image"):
            raise ValueError(f"非法 coordinate_space: {self.coordinate_space}")
        if self.allowed_direction not in (None, "pos_to_neg", "neg_to_pos"):
            raise ValueError(f"非法 allowed_direction: {self.allowed_direction}")

    def side(self, p: Point2D) -> float:
        return geometry_segment_side(self.a, self.b, p)

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class IntersectionGeometry:
    """路口几何集合。"""

    intersection_id: str
    lanes: Tuple[Lane, ...] = ()
    counting_lines: Tuple[CountingLine, ...] = ()
    queue_zones: Mapping[str, Tuple[Point2D, ...]] = field(default_factory=dict)
    validated: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "lanes", tuple(self.lanes))
        object.__setattr__(self, "counting_lines", tuple(self.counting_lines))
        object.__setattr__(self, "queue_zones",
                           {str(k): tuple(_as_point(p) for p in v)
                            for k, v in dict(self.queue_zones).items()})

    def lane(self, lane_id: Optional[str]) -> Optional[Lane]:
        if lane_id is None:
            return None
        for lane in self.lanes:
            if lane.lane_id == lane_id:
                return lane
        return None

    def lines_for(self, approach_id: str) -> Tuple[CountingLine, ...]:
        return tuple(l for l in self.counting_lines if l.approach_id == approach_id)

    def validity_for_flow(self, calibration: Optional[CameraCalibration] = None) -> Validity:
        if not self.counting_lines:
            return Validity(MetricStatus.UNCOMPUTABLE,
                            reason="未标注计数线，流量不可计算")
        flags = []
        status = MetricStatus.OK
        reasons = []
        if not any(lane.validated and lane.polygon for lane in self.lanes):
            status = MetricStatus.DEGRADED
            flags.append(QualityFlag.NO_LANE_GEOMETRY)
            reasons.append("无有效车道几何，只能出进口道总流量")
        # 只有图像空间计数线才依赖相机标定把像素投到地面；
        # 地面空间计数线说明上游已经提供了米制坐标，不因缺 calibration 对象降级。
        needs_projection = any(l.coordinate_space == "image" for l in self.counting_lines)
        if needs_projection and (calibration is None or not calibration.calibrated):
            status = MetricStatus.DEGRADED
            flags.append(QualityFlag.UNCALIBRATED)
            reasons.append("图像空间计数线缺少相机标定，米制与可信度受限")
        return Validity(status, reason="；".join(reasons) or None,
                        confidence=0.6 if status is MetricStatus.DEGRADED else 0.9,
                        flags=tuple(flags))

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class TrackObservation:
    """单帧单目标观测。ts 必须是视频时间，不是墙钟。"""

    track_id: Optional[int]
    ts: float
    frame_id: int
    class_name: str
    bbox: Tuple[float, float, float, float]
    confidence: float
    ground_xy: Optional[Point2D] = None
    image_xy: Optional[Point2D] = None
    ground_confidence: float = 0.0
    speed_mps: Optional[float] = None
    camera_id: Optional[str] = None
    flags: Tuple[QualityFlag, ...] = ()

    def __post_init__(self) -> None:
        if len(self.bbox) != 4:
            raise ValueError("bbox 必须是 4 个数 (x1,y1,x2,y2)")
        if float(self.ts) < 0:
            raise ValueError("ts 不能为负")
        if not (0.0 <= float(self.confidence) <= 1.0):
            raise ValueError("confidence 必须在 [0,1]")
        if not (0.0 <= float(self.ground_confidence) <= 1.0):
            raise ValueError("ground_confidence 必须在 [0,1]")
        if self.speed_mps is not None and float(self.speed_mps) < 0:
            raise ValueError("speed_mps 不能为负")
        object.__setattr__(self, "bbox", tuple(float(v) for v in self.bbox))
        object.__setattr__(self, "ground_xy",
                           None if self.ground_xy is None else _as_point(self.ground_xy))
        object.__setattr__(self, "image_xy",
                           None if self.image_xy is None else _as_point(self.image_xy))
        object.__setattr__(
            self, "flags",
            tuple(f if isinstance(f, QualityFlag) else QualityFlag(f) for f in self.flags),
        )

    def point(self, space: str) -> Optional[Point2D]:
        if space == "ground":
            return self.ground_xy
        if space == "image":
            return self.image_xy
        raise ValueError(f"未知坐标空间: {space}")

    def contact_point(self) -> Point2D:
        """检测框底边中点——车辆与地面的接触点。"""
        x1, _y1, x2, y2 = self.bbox
        return Point2D((x1 + x2) / 2.0, y2)

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class MovementCount:
    """分窗口、分进口/车道/转向的流量。"""

    window_start: float
    window_end: float
    approach_id: str
    lane_id: Optional[str]
    movement: str
    count: int
    valid_track_count: int
    rejected_count: int
    validity: Validity

    def __post_init__(self) -> None:
        if self.count < 0 or self.valid_track_count < 0 or self.rejected_count < 0:
            raise ValueError("计数值不能为负")

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class QueueMetric:
    """某一时刻某车道的排队指标。无标定时 length_m=None。"""

    ts: float
    approach_id: str
    lane_id: Optional[str]
    vehicles: int
    length_m: Optional[float]
    method: str
    validity: Validity

    def __post_init__(self) -> None:
        if self.vehicles < 0:
            raise ValueError("vehicles 不能为负")
        if self.length_m is not None and self.length_m < 0:
            raise ValueError("length_m 不能为负")

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class DelayMetric:
    """延误指标。kind 只能是 stop_time / stop_delay / control_delay。"""

    window_start: float
    window_end: float
    approach_id: str
    kind: str
    mean_s: Optional[float]
    sample_count: int
    validity: Validity
    reference_speed_mps: Optional[float] = None

    def __post_init__(self) -> None:
        if self.kind not in ("stop_time", "stop_delay", "control_delay"):
            raise ValueError(f"非法延误类型: {self.kind}")
        if self.sample_count < 0:
            raise ValueError("sample_count 不能为负")

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class Phase:
    """单个信号相位。green_s 为物理绿灯。"""

    phase_id: str
    green_s: float
    yellow_s: float
    all_red_s: float
    served_movements: Tuple[Tuple[str, str], ...] = ()
    pedestrian_clearance_s: float = 0.0

    def __post_init__(self) -> None:
        if self.green_s <= 0:
            raise ValueError("green_s 必须大于 0")
        if self.yellow_s < 0 or self.all_red_s < 0:
            raise ValueError("黄灯/全红不能为负")
        object.__setattr__(self, "served_movements",
                           tuple((str(a), str(m)) for a, m in self.served_movements))

    @property
    def duration_s(self) -> float:
        return self.green_s + self.yellow_s + self.all_red_s

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class SignalPlan:
    """配时方案。"""

    plan_id: str
    phases: Tuple[Phase, ...]
    cycle_s: float
    offset_s: float = 0.0
    lost_time_s: float = 0.0
    source: str = "manual"                   # manual | webster | fixed
    warnings: Tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "phases", tuple(self.phases))
        object.__setattr__(self, "warnings", tuple(self.warnings))

    def validate(self) -> Validity:
        if not self.phases:
            return Validity(MetricStatus.UNCOMPUTABLE, reason="方案没有相位")
        total = sum(p.duration_s for p in self.phases)
        if abs(total - float(self.cycle_s)) > 0.01:
            return Validity(
                MetricStatus.UNCOMPUTABLE,
                reason=f"相位总时长 {total:.2f}s 与周期 {self.cycle_s:.2f}s 不一致",
            )
        return Validity(MetricStatus.OK, confidence=1.0)

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


@dataclass(frozen=True)
class ExperimentRun:
    """一次可复现实验的完整描述。"""

    run_id: str
    scenario_id: str
    seed: int
    warmup_s: float
    duration_s: float
    demand_vph: float
    perception_condition: str
    method: str
    plan_id: Optional[str]
    metrics: Mapping[str, Any]
    status: str = "completed"
    note: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return _dc_dict(self)


# ----------------------------------------------------------------------
# 内部小工具（避免 contracts 依赖 geometry 造成循环 import）
# ----------------------------------------------------------------------
def _as_point(p: Any) -> Point2D:
    if isinstance(p, Point2D):
        return p
    if isinstance(p, (tuple, list)) and len(p) == 2:
        return Point2D(float(p[0]), float(p[1]))
    raise TypeError(f"无法转成 Point2D: {p!r}")


def geometry_segment_side(a: Point2D, b: Point2D, p: Point2D) -> float:
    """有向线段 a->b 对点 p 的侧别（叉积）。"""
    return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)


def isfinite(value: float) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(float(value))
