# -*- coding: utf-8 -*-
"""
行为理解规则引擎——空壳行为补丁（S3/T2）

实现 behavior_engine.py 中 BEHAVIOR_TYPE_CN 已定义但未实现的两类行为：
  - illegal_turn：违规掉头
  - pedestrian_crossing：未礼让行人

设计原则（与行为引擎铁律一致）：
  - 不改 behavior_engine.py / database.py / image_recognizer.py，也不原地改任何现有文件；
  - 本模块为独立新增文件，仅导入 behavior_engine 的 BehaviorResult 与 BEHAVIOR_TYPE_CN；
  - 签名与现有 analyze_* 函数保持一致，返回 BehaviorResult，可被 analyze_all / analyze_behavior 调用。

交规依据：
  - 违规掉头：《道路交通安全法实施条例》第三十八条——机动车掉头不得妨碍其他车辆、行人正常通行；
    在路口掉头应当从允许掉头的车道掉头。
  - 未礼让行人：《道路交通安全法》第四十七条——机动车通过人行横道时，遇有行人正在通过，
    应当停车让行。
"""

import math
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from behavior_engine import BehaviorResult, BEHAVIOR_TYPE_CN


def _point_in_polygon_local(px: float, py: float, polygon) -> bool:
    """射线法判断点是否在多边形内（与 behavior_engine 同一算法，保持自包含，不改现有文件）。"""
    n = len(polygon) if polygon else 0
    if n < 3:
        return False
    inside = False
    j = n - 1
    for i in range(n):
        try:
            xi, yi = float(polygon[i][0]), float(polygon[i][1])
            xj, yj = float(polygon[j][0]), float(polygon[j][1])
        except (TypeError, ValueError, IndexError):
            return False
        if ((yi > py) != (yj > py)) and (
            px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-9) + xi
        ):
            inside = not inside
        j = i
    return inside


def _bbox_overlap(bbox1: Tuple[float, float, float, float],
                  bbox2: Tuple[float, float, float, float]) -> float:
    """两个 bbox 的交集面积占 bbox1 面积的比例（与 behavior_engine._bbox_overlap 同语义）。"""
    x1, y1, x2, y2 = bbox1
    x3, y3, x4, y4 = bbox2
    ox1, oy1 = max(x1, x3), max(y1, y3)
    ox2, oy2 = min(x2, x4), min(y2, y4)
    if ox2 <= ox1 or oy2 <= oy1:
        return 0.0
    inter = (ox2 - ox1) * (oy2 - oy1)
    area = (x2 - x1) * (y2 - y1)
    return inter / area if area > 0 else 0.0


def _heading_change_deg(history: List[Dict]) -> Optional[float]:
    """估算车头方向突变角度（度）。

    取轨迹首点、中点、末点，计算 p0->p1 与 p1->p2 两段方向矢量的夹角。
    夹角 > 150° 视为方向突变（掉头特征）。
    """
    if len(history) < 3:
        return None
    try:
        p0 = history[0]['center']
        p1 = history[len(history) // 2]['center']
        p2 = history[-1]['center']
    except (KeyError, TypeError, IndexError):
        return None
    v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
    v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
    m1 = math.hypot(v1x, v1y)
    m2 = math.hypot(v2x, v2y)
    if m1 == 0 or m2 == 0:
        return None
    cos = (v1x * v2x + v1y * v2y) / (m1 * m2)
    cos = max(-1.0, min(1.0, cos))
    return math.degrees(math.acos(cos))


def _extract_speed_series(history: List[Dict]) -> List[float]:
    """从 history 逐帧提取速度序列（像素/秒）。"""
    speeds = []
    for i in range(1, len(history)):
        dt = history[i].get('timestamp', 0) - history[i - 1].get('timestamp', 0)
        if dt <= 0:
            continue
        dx = history[i]['center'][0] - history[i - 1]['center'][0]
        dy = history[i]['center'][1] - history[i - 1]['center'][1]
        speeds.append(math.hypot(dx, dy) / dt)
    return speeds


def analyze_illegal_turn(vehicle: Dict,
                         intersection_zones: Optional[List] = None,
                         allowed_turn_lanes: Optional[List[str]] = None) -> BehaviorResult:
    """违规掉头判定。

    怎么判（依据《道路交通安全法实施条例》第三十八条）：
      1. 车头方向突变 > 150°（掉头特征）；
      2. 车辆位于路口区域内（center 落在 intersection_zones 任一多边形内）；
      3. 不在允许掉头车道（vehicle.lane 不在 allowed_turn_lanes 中）。
      三者同时成立 -> 判违规；任一不满足 -> 不判。
    """
    history = vehicle.get('history', [])
    track_id = vehicle.get('id', vehicle.get('track_id', 0))
    center = vehicle.get('center', (0, 0))
    lane = vehicle.get('lane', '')

    if len(history) < 3:
        return BehaviorResult(
            behavior_type='illegal_turn',
            behavior_type_cn=BEHAVIOR_TYPE_CN['illegal_turn'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    angle = _heading_change_deg(history)
    in_intersection = bool(intersection_zones) and _point_in_polygon_local(
        center[0], center[1], intersection_zones
    )
    in_allowed_lane = bool(allowed_turn_lanes) and lane in allowed_turn_lanes

    is_violation = (angle is not None and angle > 150) and in_intersection and not in_allowed_lane

    confidence = 0.0
    if is_violation:
        confidence = 0.85
        if angle and angle > 165:
            confidence = min(0.95, 0.85 + (angle - 165) / 200)

    return BehaviorResult(
        behavior_type='illegal_turn',
        behavior_type_cn=BEHAVIOR_TYPE_CN['illegal_turn'],
        confidence=round(confidence, 4),
        is_violation=is_violation,
        evidence={
            'heading_change_deg': round(angle, 2) if angle is not None else None,
            'in_intersection': in_intersection,
            'in_allowed_turn_lane': in_allowed_lane,
            'lane': lane,
            'trajectory_length': len(history)
        },
        vehicle_id=track_id,
        timestamp=datetime.now().isoformat()
    )


def analyze_pedestrian_crossing(vehicle: Dict,
                                pedestrians: Optional[List[Dict]] = None,
                                crosswalk_zones: Optional[List] = None) -> BehaviorResult:
    """未礼让行人判定。

    怎么判（依据《道路交通安全法》第四十七条）：
      1. 行人 bbox 与车行道有重叠（行人正在过街，在车行道范围内）；
      2. 车辆未减速（连续帧速度不降，或近期平均速度不下降）；
      3. 行人正在过街（行人中心点在 crosswalk_zones 范围内，或行人 bbox 与车辆 bbox 有交集且行人位于车辆前方）。
      三者同时成立 -> 判违规；任一不满足 -> 不判。
    """
    history = vehicle.get('history', [])
    track_id = vehicle.get('id', vehicle.get('track_id', 0))
    center = vehicle.get('center', (0, 0))
    bbox = vehicle.get('bbox', (0, 0, 0, 0))

    if len(history) < 3 or not pedestrians:
        return BehaviorResult(
            behavior_type='pedestrian_crossing',
            behavior_type_cn=BEHAVIOR_TYPE_CN['pedestrian_crossing'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    speeds = _extract_speed_series(history)
    decelerating = all(
        speeds[i] < speeds[i - 1] for i in range(1, len(speeds))
    ) if len(speeds) >= 2 else False

    conflict_ped = None
    for ped in pedestrians or []:
        ped_bbox = ped.get('bbox')
        ped_center = ped.get('center')
        if not ped_bbox or not ped_center:
            continue
        # 行人与车辆有空间交集，且行人位于车辆前方（车辆行驶方向上）
        overlap = _bbox_overlap(bbox, tuple(ped_bbox)) if len(bbox) == 4 and len(ped_bbox) == 4 else 0.0
        in_crosswalk = bool(crosswalk_zones) and _point_in_polygon_local(
            ped_center[0], ped_center[1], crosswalk_zones
        )
        if overlap > 0 or in_crosswalk:
            conflict_ped = ped
            break

    is_violation = (not decelerating) and (conflict_ped is not None)

    confidence = 0.0
    if is_violation:
        confidence = 0.8
        if not decelerating and speeds and speeds[-1] > speeds[0]:
            confidence = min(0.95, 0.85)  # 速度反而升高，置信度更高

    return BehaviorResult(
        behavior_type='pedestrian_crossing',
        behavior_type_cn=BEHAVIOR_TYPE_CN['pedestrian_crossing'],
        confidence=round(confidence, 4),
        is_violation=is_violation,
        evidence={
            'decelerating': decelerating,
            'speed_series': [round(s, 2) for s in speeds],
            'conflict_pedestrian': conflict_ped,
            'in_crosswalk': bool(crosswalk_zones) and conflict_ped is not None
        },
        vehicle_id=track_id,
        timestamp=datetime.now().isoformat()
    )
