# -*- coding: utf-8 -*-
"""
行为理解规则引擎
基于轨迹分析判断车辆行为，支持复杂时空规则
集成了 signalwatch-traffic-detection 和 traffic-anomaly-detection 的核心思路
"""

import time
import math
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass


def _point_in_polygon_local(px: float, py: float, polygon) -> bool:
    """射线法判断点是否在多边形内（2026-10-03 由 DSH 新增）

    为什么在本文件里重复实现：violation_rules 反向依赖 behavior_engine，
    从本文件导入 ViolationRuleEngine 会形成循环依赖。此处保持自包含。
    """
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
        if ((yi > py) != (yj > py)) and \
                (px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-9) + xi):
            inside = not inside
        j = i
    return inside


@dataclass
class BehaviorResult:
    behavior_type: str
    behavior_type_cn: str
    confidence: float
    is_violation: bool
    evidence: Dict
    vehicle_id: int
    timestamp: str


BEHAVIOR_TYPE_CN = {
    'red_light': '闯红灯',
    'wrong_way': '逆行',
    'illegal_parking': '违规停车',
    'lane_departure': '压线行驶',
    'speeding': '超速',
    'running_yellow': '抢黄灯',
    'illegal_turn': '违规掉头',
    'pedestrian_crossing': '未礼让行人'
}


class BehaviorEngine:
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        # 当前场景标注（含速度标定参数），由 analyze_all 注入；
        # 默认空字典，避免未调用 analyze_all 时属性缺失（2026-10-03 由 DSH 新增）
        self._scene = {}
        self.default_config = {
            'speed_limit': 60,
            'pixel_per_meter': 10,
            'stop_line_y': 400,
            'red_light_duration_threshold': 0.5,
            'park_duration_threshold': 5,      # 秒（2026-10-04 由 DSH 改：300 -> 5，用户口径）
            'lane_width': 200,
            'confidence_threshold': 0.6,
            'min_trajectory_length': 5,
            'speed_pixel_threshold': 2.0,
            'stationary_threshold': 1.5,
            'overlap_threshold': 0.1,
            'direction_consistency_threshold': 0.7,
            # ---- 2026-11-08 由 DSH/api.3 新增（补齐 illegal_turn / pedestrian_crossing）
            'turn_angle_threshold': 150.0,        # 度：车头方向突变超过此值视为掉头特征
            'ped_slowdown_ratio': 0.85,           # 末段/首段速度比 < 此值 = 确实在减速
            'ped_conflict_distance_ratio': 0.25,  # 人车中心距 < 画面宽×此值 = 确实相遇
            'ped_min_speed': 1.0,                 # 像素/秒：低于此值视为已停车让行（不判）
            'ped_forward_angle_deg': 45.0         # 2026-11-28：行人须在车辆行驶方向前方此锥角内
        }

    def _get_config(self, key: str, default=None):
        return self.config.get(key, self.default_config.get(key, default))

    def _bbox_overlap(self, bbox1, bbox2):
        x1, y1, x2, y2 = bbox1
        x3, y3, x4, y4 = bbox2
        overlap_x1 = max(x1, x3)
        overlap_y1 = max(y1, y3)
        overlap_x2 = min(x2, x4)
        overlap_y2 = min(y2, y4)

        if overlap_x2 <= overlap_x1 or overlap_y2 <= overlap_y1:
            return 0.0

        overlap_area = (overlap_x2 - overlap_x1) * (overlap_y2 - overlap_y1)
        bbox1_area = (x2 - x1) * (y2 - y1)

        return overlap_area / bbox1_area if bbox1_area > 0 else 0.0

    def _extract_trajectory_features(self, history: List[Dict]) -> Dict:
        if len(history) < 2:
            return {}

        centers = [h['center'] for h in history]
        timestamps = [h['timestamp'] for h in history]

        dx_total = centers[-1][0] - centers[0][0]
        dy_total = centers[-1][1] - centers[0][1]
        total_distance = math.sqrt(dx_total ** 2 + dy_total ** 2)
        total_time = timestamps[-1] - timestamps[0]

        speeds = []
        for i in range(1, len(history)):
            dx = centers[i][0] - centers[i-1][0]
            dy = centers[i][1] - centers[i-1][1]
            dt = timestamps[i] - timestamps[i-1]
            if dt > 0:
                speeds.append(math.sqrt(dx ** 2 + dy ** 2) / dt)

        avg_speed = sum(speeds) / len(speeds) if speeds else 0.0
        max_speed = max(speeds) if speeds else 0.0

        x_coords = [c[0] for c in centers]
        y_coords = [c[1] for c in centers]
        x_std = math.sqrt(sum((x - sum(x_coords)/len(x_coords))**2 for x in x_coords) / len(x_coords)) if len(x_coords) > 1 else 0.0

        if len(centers) >= 3:
            path_curvature = 0.0
            for i in range(1, len(centers)-1):
                dx1 = centers[i][0] - centers[i-1][0]
                dy1 = centers[i][1] - centers[i-1][1]
                dx2 = centers[i+1][0] - centers[i][0]
                dy2 = centers[i+1][1] - centers[i][1]
                cross = dx1 * dy2 - dy1 * dx2
                mag1 = math.sqrt(dx1**2 + dy1**2)
                mag2 = math.sqrt(dx2**2 + dy2**2)
                if mag1 > 0 and mag2 > 0:
                    path_curvature += abs(cross) / (mag1 * mag2)
            path_curvature /= max(len(centers) - 2, 1)
        else:
            path_curvature = 0.0

        return {
            'avg_speed': avg_speed,
            'max_speed': max_speed,
            'total_distance': total_distance,
            'total_time': total_time,
            'x_std': x_std,
            'path_curvature': path_curvature,
            'direction_x': 'right' if dx_total > 0 else 'left' if dx_total < 0 else 'none',
            'direction_y': 'down' if dy_total > 0 else 'up' if dy_total < 0 else 'none',
            'trajectory_length': len(history)
        }

    # ------------------------------------------------------------------
    # ★方向感知灯态（2026-11-07 由 WorkBuddy 新增）
    #
    # 为什么需要：一个路口画面里同时有 8~15 盏灯。把**一个**进口的灯态
    # 当成全场灯态，就会把对向车流（自己的进口是绿灯、合法通过）判成闯红灯。
    # 实测误报：数据库里 4 条 red_light，轨迹首点 y≈160 —— 正是对向停止线
    # （受控停止线在 y≈432）。
    #
    # 做法：scene_config 里给出按**车流方向**分组的灯态
    #   {'away': 'red', 'toward': 'green'}
    # 车辆方向由**画面内的纵向位移**判定（y 变小 = 远离相机，y 变大 = 靠近相机）。
    # 没有该字段时行为完全不变（视频/摄像头源走原路径）。
    # ------------------------------------------------------------------
    @staticmethod
    def _motion_direction(vehicle: Dict) -> str:
        """车辆在画面里的运动方向：'away' | 'toward' | ''（判不出）"""
        history = vehicle.get('history') or []
        if len(history) < 2:
            return ''
        try:
            y0 = float(history[0]['center'][1])
            y1 = float(history[-1]['center'][1])
        except (KeyError, TypeError, ValueError, IndexError):
            return ''
        dy = y1 - y0
        if dy <= -2.0:
            return 'away'
        if dy >= 2.0:
            return 'toward'
        return ''

    def _light_state_for_vehicle(self, vehicle: Dict, scene_config: Optional[Dict],
                                 default_state: str) -> str:
        """按车流方向取该车的灯态；无方向信息或无分组时回退 default_state。"""
        scene = scene_config or {}
        by_motion = scene.get('traffic_light_state_by_motion') or {}
        if not by_motion:
            return default_state
        key = self._motion_direction(vehicle)
        if key and by_motion.get(key):
            return by_motion[key]
        return default_state

    def analyze_red_light(self, vehicle: Dict, traffic_light_state: str,
                          stop_line_y: int) -> BehaviorResult:
        history = vehicle.get('history', [])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))

        if len(history) < self._get_config('min_trajectory_length', 5):
            return BehaviorResult(
                behavior_type='red_light',
                behavior_type_cn=BEHAVIOR_TYPE_CN['red_light'],
                confidence=0.0,
                is_violation=False,
                evidence={},
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        centers = [h['center'] for h in history]
        below_stop_line = any(c[1] > stop_line_y for c in centers)
        above_stop_line = any(c[1] < stop_line_y for c in centers)

        if traffic_light_state == 'red' and below_stop_line and above_stop_line:
            first_below_idx = next(i for i, h in enumerate(history) if h['center'][1] > stop_line_y)
            speed_at_crossing = vehicle.get('speed', 0)

            features = self._extract_trajectory_features(history)
            avg_speed = features.get('avg_speed', 0)

            confidence = min(0.95, 0.6 + avg_speed / 200)

            return BehaviorResult(
                behavior_type='red_light',
                behavior_type_cn=BEHAVIOR_TYPE_CN['red_light'],
                confidence=round(confidence, 4),
                is_violation=True,
                evidence={
                    'crossed_stop_line': True,
                    'light_state': 'red',
                    'speed_at_crossing': speed_at_crossing,
                    'avg_speed': avg_speed,
                    'cross_frame': first_below_idx,
                    'trajectory_length': len(history)
                },
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        return BehaviorResult(
            behavior_type='red_light',
            behavior_type_cn=BEHAVIOR_TYPE_CN['red_light'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    def analyze_wrong_way(self, vehicle: Dict, road_direction: str) -> BehaviorResult:
        direction = vehicle.get('direction', 'unknown')
        history = vehicle.get('history', [])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))

        # ★2026-10-06 由 DSH 新增：**静止/微动不判逆行**。
        # 实测（演示视频）：停在停止线前等红灯的奥迪被每循环误报 1 次逆行。
        # ⚠ 必须用**最近几个采样**判断"现在是否在动"：用整段 history 的净位移
        #   是错的 —— 那辆车十几秒前开过 20 米然后再停下，净位移依然很大。
        try:
            pts = [h.get('center') for h in history[-4:] if h.get('center')]
            moved = 0.0
            for i in range(1, len(pts)):
                moved = max(moved, ((pts[i][0] - pts[i - 1][0]) ** 2 +
                                    (pts[i][1] - pts[i - 1][1]) ** 2) ** 0.5)
            if len(pts) >= 2 and moved < 2.0:
                direction = 'unknown'
        except (KeyError, TypeError, ValueError, IndexError):
            pass

        if direction == 'unknown':
            return BehaviorResult(
                behavior_type='wrong_way',
                behavior_type_cn=BEHAVIOR_TYPE_CN['wrong_way'],
                confidence=0.0,
                is_violation=False,
                evidence={},
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        wrong_direction_map = {
            'east': ['west'],
            'west': ['east'],
            'south': ['north'],
            'north': ['south'],
            'up': ['down'],
            'down': ['up'],
            'left': ['right'],
            'right': ['left']
        }

        is_wrong_direction = road_direction and direction in wrong_direction_map.get(road_direction, [])

        # ★2026-10-06 由 DSH 修正：这条"x_std 启发式"只在**道路横向穿过画面**时才有意义
        #   （road_direction 为 left/right/east/west：车在画面一侧、横向压向对向车道）。
        #   本演示机位是**纵深方向**（车朝画面里驶离），车辆因透视自然向左漂移
        #   （实测 x 从 1550 -> 1306，x_std≈80px < 5%*1920=96px 于是通过筛选）
        #   -> 刚合法越线的车被误判"逆行"，每循环 1 次、conf 0.9。
        #   纵深机位下用"画面左右"推断车道方向本身不成立 —— 按"判不准就不判"处理。
        _lateral_road = str(road_direction or '').lower() in ('left', 'right', 'east', 'west')
        if not is_wrong_direction and _lateral_road and len(history) >= 5:
            features = self._extract_trajectory_features(history)
            x_std = features.get('x_std', 0)
            # 2026-10-06 由 DSH 修正：原来**硬编码 1280**，而本项目画面是 1920。
            # 实测后果（演示视频 1920x1080）：正常行驶的蓝色轿车被判"逆行"
            # （confidence 0.90、落库 id=2406），因为 0.7*1280=896 远小于车中心
            # x≈1200；用真实画面宽 1920 时阈值为 1344，该误报自然消失。
            frame_width = int((self._scene or {}).get('frame_width') or 0) or 1280

            if x_std < frame_width * 0.05:
                avg_x = sum(h['center'][0] for h in history) / len(history)
                if avg_x < frame_width * 0.3 and direction == 'right':
                    is_wrong_direction = True
                elif avg_x > frame_width * 0.7 and direction == 'left':
                    is_wrong_direction = True

        if is_wrong_direction:
            features = self._extract_trajectory_features(history)
            direction_consistency = features.get('trajectory_length', 0) >= 5
            avg_speed = features.get('avg_speed', 0)

            confidence = 0.6
            if direction_consistency and avg_speed > 5:
                confidence = min(0.9, 0.7 + avg_speed / 100)
            elif direction_consistency:
                confidence = 0.7

            return BehaviorResult(
                behavior_type='wrong_way',
                behavior_type_cn=BEHAVIOR_TYPE_CN['wrong_way'],
                confidence=round(confidence, 4),
                is_violation=True,
                evidence={
                    'vehicle_direction': direction,
                    'road_direction': road_direction,
                    'is_wrong_way': True,
                    'direction_consistency': direction_consistency,
                    'avg_speed': avg_speed,
                    'trajectory_length': len(history)
                },
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        return BehaviorResult(
            behavior_type='wrong_way',
            behavior_type_cn=BEHAVIOR_TYPE_CN['wrong_way'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    def analyze_illegal_parking(self, vehicle: Dict, no_parking_zones: List[Dict]) -> BehaviorResult:
        history = vehicle.get('history', [])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))

        if len(history) < self._get_config('min_trajectory_length', 5):
            return BehaviorResult(
                behavior_type='illegal_parking',
                behavior_type_cn=BEHAVIOR_TYPE_CN['illegal_parking'],
                confidence=0.0,
                is_violation=False,
                evidence={},
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        features = self._extract_trajectory_features(history)
        avg_speed = features.get('avg_speed', 0)
        total_time = features.get('total_time', 0)
        # ---- 违停判定（2026-10-04 由 DSH 重写，用户明确要求）--------------
        # 用户口径：「在不可停车区域内，速度约 0 且持续 >5 秒 -> 判违停」
        #
        # 原实现的**严重问题**：
        #   is_violation = in_no_parking_zone **or** exceeds_duration
        #   ① 用了 `or` -> 只要车"在禁停区域内"就判违停，
        #      于是**等红灯、堵车排队**的车全被误判（现场实测右栏频繁误报）。
        #   ② 时长阈值默认 300 秒（5 分钟），使时长维度形同虚设。
        #
        # 现改为**三个条件同时成立**（and）：
        #   在禁停区域内 且 速度≈0 且 持续 >= park_duration_threshold 秒
        # 阈值同步调为 5 秒（用户指定）。
        # -------------------------------------------------------------------
        is_stationary = avg_speed < self._get_config('stationary_threshold', 1.5)
        if is_stationary:
            max_duration = self._get_config('park_duration_threshold', 5)

            in_no_parking_zone = False
            center = vehicle.get('center', (0, 0))
            for zone in no_parking_zones or []:
                # 兼容两种禁停区格式（2026-10-03 由 DSH 修复）：
                #   ① {'x1','y1','x2','y2'}
                #   ② 多边形顶点 [[x,y],...]（人工标注格式，见 /api/scene）
                if isinstance(zone, dict):
                    if zone.get('x1', 0) < center[0] < zone.get('x2', float('inf')) and \
                       zone.get('y1', 0) < center[1] < zone.get('y2', float('inf')):
                        in_no_parking_zone = True
                        break
                elif isinstance(zone, (list, tuple)) and len(zone) >= 3:
                    try:
                        if _point_in_polygon_local(center[0], center[1], zone):
                            in_no_parking_zone = True
                            break
                    except Exception:
                        continue

            exceeds_duration = total_time >= max_duration
            # 关键修复：必须"在禁停区域" **且** "停放够久" 才算违停
            is_violation = bool(in_no_parking_zone and exceeds_duration)

            # 置信度分级
            if in_no_parking_zone and exceeds_duration:
                confidence = 0.95
            elif in_no_parking_zone:
                # 在禁停区域但时间还不够 -> 不算违规（可能只是缓慢通过）
                confidence = 0.35
            else:
                # 停得久但不在禁停区域 -> 正常停车/等红灯，不算违规
                confidence = 0.2

            return BehaviorResult(
                behavior_type='illegal_parking',
                behavior_type_cn=BEHAVIOR_TYPE_CN['illegal_parking'],
                confidence=round(confidence, 4),
                is_violation=is_violation,
                evidence={
                    'is_stationary': is_stationary,
                    'avg_speed': avg_speed,
                    'duration': round(total_time, 2),
                    'max_duration': max_duration,
                    'in_no_parking_zone': in_no_parking_zone,
                    'exceeds_duration': exceeds_duration
                },
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        return BehaviorResult(
            behavior_type='illegal_parking',
            behavior_type_cn=BEHAVIOR_TYPE_CN['illegal_parking'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    def analyze_speeding(self, vehicle: Dict) -> BehaviorResult:
        speed = vehicle.get('speed', 0)
        history = vehicle.get('history', [])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))

        speed_limit = self._get_config('speed_limit', 60)

        features = self._extract_trajectory_features(history) if history else {}
        avg_speed = features.get('avg_speed', speed)
        max_speed = features.get('max_speed', speed)
        real_speed_pixels = max(avg_speed, max_speed)

        # 测速换算（2026-10-03 由 DSH 重写）
        # 原实现：real_speed_kmh = px * 3.6 / pixel_per_meter，
        #   而 pixel_per_meter 来自 _get_config 默认值 10，**与场景标注标定无关**
        #   -> 无论怎么标定，超速判定都用同一个魔数，标定形同虚设。
        # 现改为用 SpeedCalibrator（含透视校正 + 标定来源/置信度）。
        real_speed_kmh = 0.0
        calib_method, calib_conf, calib_note = 'assumed_lanes', 'assumed', ''
        try:
            from speed_calibration import SpeedCalibrator, speed_from_history
            scene = self._scene or {}
            W = int(scene.get('frame_width') or 0)
            H = int(scene.get('frame_height') or 0)
            if not W or not H:
                # 无画面尺寸时用 bbox 推断（够用：只影响透视外推精度）
                bb = vehicle.get('bbox') or []
                W = W or (int(bb[2]) * 2 if len(bb) >= 4 else 1280)
                H = H or (int(bb[3]) * 2 if len(bb) >= 4 else 576)
            cal = SpeedCalibrator(scene, frame_width=W, frame_height=H)
            est = speed_from_history(history, cal) if history else {}
            real_speed_kmh = float(est.get('kmh') or 0.0)
            calib_method = est.get('method') or cal.method
            calib_conf = est.get('confidence') or cal.method
            calib_note = est.get('note') or cal.note
            if real_speed_kmh <= 0:
                # 轨迹不足时退回单点换算（明确标注为粗估）
                cy = 0.5 * H
                real_speed_kmh = cal.px_speed_to_kmh(real_speed_pixels, cy)
        except Exception:
            # 兜底：仍用旧公式，但标记为未标定
            real_speed_kmh = real_speed_pixels * 3.6 / max(1.0, self._get_config('pixel_per_meter', 10))

        # 置信度门禁（2026-10-03 由 DSH 新增）
        # 无标定时 ppm 误差可达 ±50%，据此判定"超速"不可靠，也违背本项目
        # "AI 不作仲裁者"的红线。故 allow_uncalibrated_speeding 默认 False：
        # 未标定 -> 只记录证据、不判违规（前端仍能看到估算速度，但不告警）。
        if str(calib_conf).startswith('assumed') or str(calib_method).startswith('assumed'):
            if not self._get_config('allow_uncalibrated_speeding', False):
                return BehaviorResult(
                    behavior_type='speeding',
                    behavior_type_cn=BEHAVIOR_TYPE_CN['speeding'],
                    confidence=0.0,
                    is_violation=False,
                    evidence={
                        'skipped': 'uncalibrated',
                        'pixel_speed': round(real_speed_pixels, 2),
                        'estimated_kmh': round(real_speed_kmh, 2),
                        'speed_limit': speed_limit,
                        'calibration': calib_method,
                        'confidence': calib_conf,
                        'note': calib_note or '未标定，超速判定已跳过（请标注一条车道线以启用）',
                    },
                    vehicle_id=track_id,
                    timestamp=datetime.now().isoformat()
                )

        if real_speed_kmh > speed_limit:
            excess_ratio = (real_speed_kmh - speed_limit) / speed_limit
            confidence = min(0.95, 0.5 + excess_ratio * 0.8)

            return BehaviorResult(
                behavior_type='speeding',
                behavior_type_cn=BEHAVIOR_TYPE_CN['speeding'],
                confidence=round(confidence, 4),
                is_violation=True,
                evidence={
                    'pixel_speed': round(real_speed_pixels, 2),
                    'real_speed_kmh': round(real_speed_kmh, 2),
                    'speed_limit': speed_limit,
                    'excess_ratio': round(excess_ratio, 2),
                    'avg_speed': round(avg_speed, 2),
                    'max_speed': round(max_speed, 2),
                    'calibration': calib_method,
                    'calibration_confidence': calib_conf,
                },
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        return BehaviorResult(
            behavior_type='speeding',
            behavior_type_cn=BEHAVIOR_TYPE_CN['speeding'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    def analyze_lane_departure(self, vehicle: Dict, lane_lines: List[Dict]) -> BehaviorResult:
        bbox = vehicle.get('bbox', [0, 0, 0, 0])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))

        overlap_count = 0
        overlap_details = []
        for lane in lane_lines or []:
            # 兼容两种车道线格式（2026-10-03 由 DSH 修复）：
            #   ① 检测类格式：{'bbox': [x1,y1,x2,y2], 'class_name': ...}
            #   ② 人工标注格式：[[x1,y1],[x2,y2]]  （线段两端点，见 /api/scene）
            # 原实现只支持 ①，人工标注的 ②（list）会抛
            #   AttributeError: 'list' object has no attribute 'get'
            # 导致行为分析整体失败（实测每帧每车都报错）。
            lane_bbox = None
            lane_type = 'annotated'
            if isinstance(lane, dict):
                lane_bbox = lane.get('bbox', [0, 0, 0, 0])
                lane_type = lane.get('class_name', 'unknown')
            elif isinstance(lane, (list, tuple)) and len(lane) >= 2:
                try:
                    (ax, ay), (bx, by) = lane[0], lane[1]
                    # 线段转轴对齐包围盒；宽度留少量容差，避免退化成零面积
                    x1, x2 = sorted([float(ax), float(bx)])
                    y1, y2 = sorted([float(ay), float(by)])
                    lane_bbox = [x1, y1, x2, y2]
                except (TypeError, ValueError, IndexError):
                    continue
            else:
                continue
            if not lane_bbox or len(lane_bbox) < 4:
                continue

            overlap_ratio = self._bbox_overlap(bbox, lane_bbox)
            if overlap_ratio > self._get_config('overlap_threshold', 0.1):
                overlap_count += 1
                overlap_details.append({
                    'lane_type': lane_type,
                    'overlap_ratio': round(overlap_ratio, 4),
                    'lane_bbox': lane_bbox
                })

        if overlap_count > 0:
            confidence = min(0.9, 0.5 + overlap_count * 0.15)

            return BehaviorResult(
                behavior_type='lane_departure',
                behavior_type_cn=BEHAVIOR_TYPE_CN['lane_departure'],
                confidence=round(confidence, 4),
                is_violation=True,
                evidence={
                    'overlap_count': overlap_count,
                    'lane_lines_count': len(lane_lines),
                    'overlap_details': overlap_details,
                    'vehicle_bbox': bbox
                },
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        return BehaviorResult(
            behavior_type='lane_departure',
            behavior_type_cn=BEHAVIOR_TYPE_CN['lane_departure'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    def analyze_running_yellow(self, vehicle: Dict, traffic_light_state: str,
                               stop_line_y: int) -> BehaviorResult:
        history = vehicle.get('history', [])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))

        if len(history) < self._get_config('min_trajectory_length', 5):
            return BehaviorResult(
                behavior_type='running_yellow',
                behavior_type_cn=BEHAVIOR_TYPE_CN['running_yellow'],
                confidence=0.0,
                is_violation=False,
                evidence={},
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        centers = [h['center'] for h in history]
        below_stop_line = any(c[1] > stop_line_y for c in centers)
        above_stop_line = any(c[1] < stop_line_y for c in centers)

        # ★2026-10-06 由 DSH 修正：**越线必须发生在"最近几个采样内"**。
        # 原判据只看"历史窗口里是否同时存在线前/线后的点"，而 tracker 的历史
        # 长达十几秒 -> 车辆**绿灯时合法通过**后，等灯变黄仍会被判"抢黄灯"
        # （演示视频实测：奥迪 t=15.10s 绿灯越线，t≈20s 黄灯亮起时被误报）。
        # 现在要求"穿越停止线那一帧"落在最近 6 个采样内（3fps 下约 2 秒），
        # 即车辆**正在**越线，而不是"曾经"越线。
        cross_idx = None
        for i in range(1, len(centers)):
            if centers[i - 1][1] > stop_line_y >= centers[i][1]:
                cross_idx = i
                break
        crossing_recent = (cross_idx is not None
                           and (len(centers) - cross_idx) <= 6)

        if traffic_light_state == 'yellow' and crossing_recent and below_stop_line \
                and above_stop_line:
            features = self._extract_trajectory_features(history)
            avg_speed = features.get('avg_speed', 0)

            if avg_speed > 15:
                confidence = min(0.85, 0.5 + avg_speed / 200)

                return BehaviorResult(
                    behavior_type='running_yellow',
                    behavior_type_cn=BEHAVIOR_TYPE_CN['running_yellow'],
                    confidence=round(confidence, 4),
                    is_violation=True,
                    evidence={
                        'crossed_stop_line': True,
                        'light_state': 'yellow',
                        'avg_speed': avg_speed,
                        'trajectory_length': len(history)
                    },
                    vehicle_id=track_id,
                    timestamp=datetime.now().isoformat()
                )

        return BehaviorResult(
            behavior_type='running_yellow',
            behavior_type_cn=BEHAVIOR_TYPE_CN['running_yellow'],
            confidence=0.0,
            is_violation=False,
            evidence={},
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    # ==================================================================
    # ★违规掉头（2026-11-08 由 DSH/api.3 新增，补齐空壳行为）
    #
    # 交规依据：
    #   ① 《中华人民共和国道路交通安全法实施条例》第四十九条：
    #      "机动车在有禁止掉头或者禁止左转弯标志、标线的地点以及在铁路道口、
    #       人行横道、桥梁、急弯、陡坡、隧道或者容易发生危险的路段，不得掉头。"
    #      —— 这是"地点禁止"的直接依据：不在允许掉头的地点掉头即违规。
    #   ② 《中华人民共和国道路交通安全法》第三十八条：
    #      "车辆、行人应当按照交通信号通行；遇有交通警察现场指挥时，应当按照
    #       交通警察的指挥通行；在没有交通信号的道路上，应当在确保安全、畅通的
    #       原则下通行。"
    #      —— 这是"应按标志标线指示通行"的依据，即必须走允许掉头的车道。
    #
    # 判据（三条同时成立才判违规）：
    #   ① 车头方向突变 > turn_angle_threshold（默认 150°）——掉头的运动学特征；
    #   ② 车辆中心落在路口区域（intersection_zones）内 ——地点在路口；
    #   ③ 车辆不在允许掉头车道（vehicle['lane'] 不在 allowed_turn_lanes 内）。
    #
    # 「判不准就不判」原则（与本文件其他函数一致）：
    #   没有 intersection_zones 就无法判定"是否在允许掉头的地点"，
    #   此时一律不判违规，只在 evidence 里标注 skipped 原因。
    # ==================================================================
    @staticmethod
    def _safe_center(entry: Dict):
        """从 history 元素里安全取中心点；只有 bbox 时用 bbox 中心兜底。"""
        if not isinstance(entry, dict):
            return None
        c = entry.get('center')
        if c and len(c) >= 2:
            try:
                return (float(c[0]), float(c[1]))
            except (TypeError, ValueError):
                pass
        bb = entry.get('bbox')
        if bb and len(bb) >= 4:
            try:
                return ((float(bb[0]) + float(bb[2])) / 2.0,
                        (float(bb[1]) + float(bb[3])) / 2.0)
            except (TypeError, ValueError):
                return None
        return None

    def _center_in_zones(self, center, zones) -> bool:
        """点是否落在任一区域里。兼容 bbox dict / 四元组 / 多边形顶点列表。"""
        if not zones or center is None:
            return False
        try:
            px, py = float(center[0]), float(center[1])
        except (TypeError, ValueError, IndexError):
            return False
        for zone in zones:
            if isinstance(zone, dict):
                try:
                    if (float(zone.get('x1', 0)) < px < float(zone.get('x2', float('inf')))
                            and float(zone.get('y1', 0)) < py < float(zone.get('y2', float('inf')))):
                        return True
                except (TypeError, ValueError):
                    continue
            elif isinstance(zone, (list, tuple)):
                if len(zone) >= 3 and all(isinstance(v, (list, tuple)) for v in zone):
                    if _point_in_polygon_local(px, py, zone):
                        return True
                elif len(zone) == 4 and all(isinstance(v, (int, float)) for v in zone):
                    # 扁平四元组 [x1, y1, x2, y2]
                    x1, x2 = sorted([float(zone[0]), float(zone[2])])
                    y1, y2 = sorted([float(zone[1]), float(zone[3])])
                    if x1 < px < x2 and y1 < py < y2:
                        return True
        return False

    @staticmethod
    def _heading_change_deg(points: List) -> Optional[float]:
        """由轨迹点估车头方向突变角度（度）。

        取「首段方向」与「末段方向」两个**稳健平均**方向求夹角，
        而不是拿相邻两帧求夹角 —— 实测 3fps 的检测抖动能让相邻帧方向
        跳 90°，直接用相邻帧会把正常变道判成掉头。
        做法：前 1/3 段平均速度矢量 vs 后 1/3 段平均速度矢量。
        """
        pts = [p for p in points if p]
        if len(pts) < 3:
            return None
        span = max(1, len(pts) // 3)
        head = pts[:span + 1]
        tail = pts[-span - 1:]

        def _mean_vec(seg):
            vx = vy = 0.0
            for i in range(1, len(seg)):
                vx += seg[i][0] - seg[i - 1][0]
                vy += seg[i][1] - seg[i - 1][1]
            return vx, vy

        v1x, v1y = _mean_vec(head)
        v2x, v2y = _mean_vec(tail)
        m1 = math.hypot(v1x, v1y)
        m2 = math.hypot(v2x, v2y)
        if m1 < 1e-6 or m2 < 1e-6:
            return None   # 某一段几乎没动 -> 方向不可信
        cos = (v1x * v2x + v1y * v2y) / (m1 * m2)
        cos = max(-1.0, min(1.0, cos))
        return math.degrees(math.acos(cos))

    @staticmethod
    def _heading_vector(history: List[Dict], tail_ratio: float = 0.34):
        """用轨迹尾段的平均速度矢量估车辆**当前**行驶方向。

        与 _heading_change_deg 同一套稳健做法：取后 1/3 段逐帧位移求平均，
        而不是末两帧相减 —— 低帧率下相邻帧抖动能让方向反 180°。

        返回单位向量 (dx, dy)（像素坐标系，y 向下）；方向判不出返回 None。
        """
        pts = []
        for h in history or []:
            c = BehaviorEngine._safe_center(h)
            if c:
                pts.append(c)
        if len(pts) < 2:
            return None
        span = max(2, int(round(len(pts) * tail_ratio)))
        seg = pts[-span:]
        vx = vy = 0.0
        for i in range(1, len(seg)):
            vx += seg[i][0] - seg[i - 1][0]
            vy += seg[i][1] - seg[i - 1][1]
        m = math.hypot(vx, vy)
        if m < 1e-6:
            return None
        return vx / m, vy / m

    @staticmethod
    def _in_forward_corridor(veh_center, ped_center, heading,
                             angle_deg: float = 45.0) -> bool:
        """行人是否位于车辆**行驶方向前方**的锥形走廊内。

        法规要求的是"行人正在通过人行横道"——车后方、横向车道、
        对向人行道上的人都不构成让行义务。实测误报里每帧有 4~14 个
        person 框，不加这道约束时规则总能找到"下一个候选"。

        heading 为 None（方向判不出）时返回 False —— 判不准就不判。
        """
        if not veh_center or not ped_center or not heading:
            return False
        ux = ped_center[0] - veh_center[0]
        uy = ped_center[1] - veh_center[1]
        d = math.hypot(ux, uy)
        if d <= 1e-6:
            return True                      # 中心重合：就在车所在位置
        ahead = ux * heading[0] + uy * heading[1]
        if ahead <= 0:
            return False                     # 在车后方
        cos_ang = ahead / d
        # +1e-9：正好落在角度边界上时浮点比较会差 1 ulp，不能因为精度丢判
        return cos_ang + 1e-9 >= math.cos(math.radians(max(1.0, float(angle_deg))))

    def analyze_illegal_turn(self, vehicle: Dict,
                             intersection_zones: Optional[List] = None,
                             allowed_turn_lanes: Optional[List] = None) -> BehaviorResult:
        history = vehicle.get('history', [])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))
        lane = vehicle.get('lane', '') or vehicle.get('lane_id', '')

        def _empty(evidence=None):
            return BehaviorResult(
                behavior_type='illegal_turn',
                behavior_type_cn=BEHAVIOR_TYPE_CN['illegal_turn'],
                confidence=0.0,
                is_violation=False,
                evidence=evidence or {},
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        if len(history) < self._get_config('min_trajectory_length', 5):
            return _empty({'skipped': 'trajectory_too_short',
                           'trajectory_length': len(history)})

        points = [self._safe_center(h) for h in history]
        angle = self._heading_change_deg(points)
        if angle is None:
            return _empty({'skipped': 'heading_undetermined',
                           'trajectory_length': len(history)})

        # 车以哪个点为"掉头发生处"？取轨迹中点（掉头的拐点大致在中段）
        mid_idx = len(points) // 2
        turn_center = points[mid_idx] or vehicle.get('center', (0, 0))
        in_intersection = self._center_in_zones(turn_center, intersection_zones)

        lane_str = str(lane).strip()
        in_allowed_lane = bool(allowed_turn_lanes) and lane_str in {
            str(x).strip() for x in allowed_turn_lanes if x is not None
        }

        angle_th = float(self._get_config('turn_angle_threshold', 150.0) or 150.0)
        angle_hit = angle > angle_th

        # 没有路口区域标注 -> 无法判断"地点是否允许"，一律不判（判不准就不判）
        if not intersection_zones:
            return _empty({
                'skipped': 'no_intersection_zones',
                'heading_change_deg': round(angle, 2),
                'angle_threshold': angle_th,
                'angle_hit': angle_hit,
                'lane': lane_str,
                'trajectory_length': len(history),
                'note': '未标注路口区域，无法判定是否在允许掉头的地点，不判违规'
            })

        is_violation = bool(angle_hit and in_intersection and not in_allowed_lane)

        confidence = 0.0
        if is_violation:
            # 角度越大越确定：150° 给 0.80，180° 给 0.95
            over = min(1.0, (angle - angle_th) / max(1e-6, 180.0 - angle_th))
            confidence = round(min(0.95, 0.80 + 0.15 * over), 4)

        return BehaviorResult(
            behavior_type='illegal_turn',
            behavior_type_cn=BEHAVIOR_TYPE_CN['illegal_turn'],
            confidence=confidence,
            is_violation=is_violation,
            evidence={
                'heading_change_deg': round(angle, 2),
                'angle_threshold': angle_th,
                'angle_hit': angle_hit,
                'in_intersection': in_intersection,
                'in_allowed_turn_lane': in_allowed_lane,
                'lane': lane_str,
                'allowed_turn_lanes': list(allowed_turn_lanes or []),
                'turn_point': [round(turn_center[0], 1), round(turn_center[1], 1)]
                              if turn_center else None,
                'trajectory_length': len(history),
                'legal_basis': '《道路交通安全法实施条例》第四十九条 + 《道路交通安全法》第三十八条',
            },
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    # ==================================================================
    # ★未礼让行人（2026-11-08 由 DSH/api.3 新增，补齐空壳行为）
    #
    # 交规依据：
    #   《中华人民共和国道路交通安全法》第四十七条：
    #     "机动车行经人行横道时，应当减速行驶；遇行人正在通过人行横道，
    #      应当停车让行。机动车行经没有交通信号的道路时，遇行人横过道路，
    #      应当避让。"
    #   —— 拆成两个可判定的动作要求：① 行经人行横道应**减速**；② 遇行人
    #      正在通过应**停车让行**。本条判的是"没做到①、也没做到②"。
    #
    # 判据（三条同时成立才判违规）：
    #   ① 行人 bbox 与车行道重叠（行人处于车行道范围内）；或行人中心落在
    #      人行横道区域（crosswalk_zones）内 —— 行人正在过街；
    #   ② 车辆未减速：末段平均速度 >= 首段平均速度 × ped_slowdown_ratio；
    #   ③ 车辆当前速度 > ped_min_speed —— 已经把车停住的不判（那是让行了）。
    #
    # 误判风险与对策：
    #   · 远处路人、对向人行道上的行人 → 用 ped_conflict_distance_ratio 卡
    #     "人车中心距必须足够近"，隔条马路的不算冲突；
    #   · 车辆本来就停着等灯 → ped_min_speed 拦掉；
    #   · 检测抖动造成"速度不降"的假象 → 用段平均速度比，不用相邻帧。
    # ==================================================================
    def analyze_pedestrian_crossing(self, vehicle: Dict,
                                    pedestrians: Optional[List[Dict]] = None,
                                    crosswalk_zones: Optional[List] = None) -> BehaviorResult:
        history = vehicle.get('history', [])
        track_id = vehicle.get('id', vehicle.get('track_id', 0))
        bbox = vehicle.get('bbox') or [0, 0, 0, 0]

        def _empty(evidence=None):
            return BehaviorResult(
                behavior_type='pedestrian_crossing',
                behavior_type_cn=BEHAVIOR_TYPE_CN['pedestrian_crossing'],
                confidence=0.0,
                is_violation=False,
                evidence=evidence or {},
                vehicle_id=track_id,
                timestamp=datetime.now().isoformat()
            )

        if len(history) < self._get_config('min_trajectory_length', 5):
            return _empty({'skipped': 'trajectory_too_short',
                           'trajectory_length': len(history)})
        if not pedestrians:
            return _empty({'skipped': 'no_pedestrians',
                           'trajectory_length': len(history)})

        # ---- 判据②：未减速 ------------------------------------------------
        speeds = []
        for i in range(1, len(history)):
            try:
                dt = float(history[i]['timestamp']) - float(history[i - 1]['timestamp'])
            except (KeyError, TypeError, ValueError):
                continue
            if dt <= 0:
                continue
            c0 = self._safe_center(history[i - 1])
            c1 = self._safe_center(history[i])
            if not c0 or not c1:
                continue
            speeds.append(math.hypot(c1[0] - c0[0], c1[1] - c0[1]) / dt)

        if len(speeds) < 2:
            return _empty({'skipped': 'speed_undetermined',
                           'trajectory_length': len(history)})

        span = max(1, len(speeds) // 3)
        head_speed = sum(speeds[:span]) / span
        tail_speed = sum(speeds[-span:]) / span
        cur_speed = speeds[-1]

        ratio = float(self._get_config('ped_slowdown_ratio', 0.85) or 0.85)
        min_speed = float(self._get_config('ped_min_speed', 1.0) or 1.0)

        # 减速 = 末段速度明显低于首段速度
        decelerating = tail_speed < head_speed * ratio
        stopped = cur_speed < min_speed
        not_yielding = (not decelerating) and (not stopped)

        # ---- 判据①③：行人正在过街 + 与车辆确实相遇 --------------------------
        frame_w = int((self._scene or {}).get('frame_width') or 0)
        if frame_w <= 0:
            bb = bbox if len(bbox) >= 4 else [0, 0, 1280, 720]
            frame_w = max(1280, int(bb[2]) * 2)
        conflict_dist = frame_w * float(
            self._get_config('ped_conflict_distance_ratio', 0.25) or 0.25)

        veh_center = self._safe_center(vehicle) or (
            ((bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0)
            if len(bbox) >= 4 else None)

        # ★2026-11-28：车辆当前行驶方向。行人必须在车**前方**才构成本车让行义务。
        #   背景：实测每帧 4~14 个 person 框，只靠"距离够近"时规则总能找到
        #   下一个候选；车后方、侧向、对向人行道的人本来就不该判。
        heading = self._heading_vector(history)
        if heading is None:
            return _empty({'skipped': 'heading_undetermined',
                           'trajectory_length': len(history)})
        forward_angle = float(self._get_config('ped_forward_angle_deg', 45.0) or 45.0)

        conflict_ped = None
        min_dist = None
        for ped in pedestrians or []:
            if not isinstance(ped, dict):
                continue
            ped_center = ped.get('center')
            if not ped_center:
                pb = ped.get('bbox')
                if pb and len(pb) >= 4:
                    ped_center = ((pb[0] + pb[2]) / 2.0, (pb[1] + pb[3]) / 2.0)
            if not ped_center or len(ped_center) < 2:
                continue
            try:
                pc = (float(ped_center[0]), float(ped_center[1]))
            except (TypeError, ValueError):
                continue

            # 行人在人行横道区域内？
            in_crosswalk = self._center_in_zones(pc, crosswalk_zones)

            # 行人 bbox 与车辆 bbox 有重叠（直接的空间冲突）
            overlap = 0.0
            pb = ped.get('bbox')
            if pb and len(pb) >= 4 and len(bbox) >= 4:
                try:
                    overlap = self._bbox_overlap(tuple(float(v) for v in bbox[:4]),
                                                 tuple(float(v) for v in pb[:4]))
                except (TypeError, ValueError):
                    overlap = 0.0

            # 人车距离必须够近（排除远处路人 / 对向人行道）
            dist = None
            if veh_center:
                dist = math.hypot(pc[0] - veh_center[0], pc[1] - veh_center[1])
            near = (dist is not None and dist <= conflict_dist)

            # 行人必须在车辆行驶方向前方（车后 / 侧后方不算冲突）
            forward = self._in_forward_corridor(
                veh_center, pc, heading, forward_angle)

            if (in_crosswalk or overlap > self._get_config('overlap_threshold', 0.1)) \
                    and near and forward:
                # 命中的取最近的那个行人
                if min_dist is None or (dist is not None and dist < min_dist):
                    conflict_ped = ped
                    min_dist = dist

        is_violation = bool(not_yielding and conflict_ped is not None)

        confidence = 0.0
        if is_violation:
            # 未减速越彻底、距离越近，越确定
            slow_ratio = (tail_speed / head_speed) if head_speed > 1e-6 else 1.0
            base = 0.78 + min(0.12, max(0.0, (slow_ratio - 1.0)) * 0.2)
            if min_dist is not None and conflict_dist > 0:
                base += 0.05 * (1.0 - min(1.0, min_dist / conflict_dist))
            confidence = round(min(0.95, base), 4)

        return BehaviorResult(
            behavior_type='pedestrian_crossing',
            behavior_type_cn=BEHAVIOR_TYPE_CN['pedestrian_crossing'],
            confidence=confidence,
            is_violation=is_violation,
            evidence={
                'decelerating': decelerating,
                'stopped': stopped,
                'not_yielding': not_yielding,
                'head_speed': round(head_speed, 2),
                'tail_speed': round(tail_speed, 2),
                'cur_speed': round(cur_speed, 2),
                'slowdown_ratio_threshold': ratio,
                'min_speed_threshold': min_speed,
                'pedestrian_count': len(pedestrians or []),
                'conflict_pedestrian': conflict_ped,
                'conflict_distance': round(min_dist, 1) if min_dist is not None else None,
                'conflict_distance_limit': round(conflict_dist, 1),
                'heading_vector': [round(heading[0], 4), round(heading[1], 4)],
                'forward_angle_deg': forward_angle,
                'trajectory_length': len(history),
                'legal_basis': '《道路交通安全法》第四十七条',
            },
            vehicle_id=track_id,
            timestamp=datetime.now().isoformat()
        )

    def analyze_all(self, vehicle: Dict, scene_config: Optional[Dict] = None) -> List[BehaviorResult]:
        results = []

        scene_config = scene_config or {}
        # 供 analyze_speeding 读取标定参数（2026-10-03 由 DSH 新增）
        # analyze_speeding 的签名不含 scene_config，用实例属性传递。
        self._scene = scene_config

        red_light_result = self.analyze_red_light(
            vehicle,
            self._light_state_for_vehicle(vehicle, scene_config,
                                          scene_config.get('traffic_light_state', '')),
            scene_config.get('stop_line_y', 400)
        )
        if red_light_result.is_violation:
            results.append(red_light_result)

        wrong_way_result = self.analyze_wrong_way(
            vehicle,
            scene_config.get('road_direction', '')
        )
        if wrong_way_result.is_violation:
            results.append(wrong_way_result)

        illegal_parking_result = self.analyze_illegal_parking(
            vehicle,
            scene_config.get('no_parking_zones', [])
        )
        if illegal_parking_result.is_violation:
            results.append(illegal_parking_result)

        speeding_result = self.analyze_speeding(vehicle)
        if speeding_result.is_violation:
            results.append(speeding_result)

        lane_departure_result = self.analyze_lane_departure(
            vehicle,
            scene_config.get('lane_lines', [])
        )
        if lane_departure_result.is_violation:
            results.append(lane_departure_result)

        running_yellow_result = self.analyze_running_yellow(
            vehicle,
            self._light_state_for_vehicle(vehicle, scene_config,
                                          scene_config.get('traffic_light_state', '')),
            scene_config.get('stop_line_y', 400)
        )
        if running_yellow_result.is_violation:
            results.append(running_yellow_result)

        # ---- 2026-11-08 由 DSH/api.3 新增：两类空壳行为接入调用链 --------
        illegal_turn_result = self.analyze_illegal_turn(
            vehicle,
            scene_config.get('intersection_zones', []),
            scene_config.get('allowed_turn_lanes', [])
        )
        if illegal_turn_result.is_violation:
            results.append(illegal_turn_result)

        pedestrian_crossing_result = self.analyze_pedestrian_crossing(
            vehicle,
            scene_config.get('pedestrians', []),
            scene_config.get('crosswalk_zones', [])
        )
        if pedestrian_crossing_result.is_violation:
            results.append(pedestrian_crossing_result)

        # 统一注入 vehicle_id（2026-10-03 由 DSH 新增）
        # 背景：BehaviorResult 本来就有 vehicle_id 字段，但各 analyze_* 方法
        # 从未填充它 -> 行为引擎产出的违规在实时链路上**没有车辆归属**
        # （实测 speeding / illegal_parking 全部落入"未归属"，前端右栏恒空）。
        # analyze_all 手上有 vehicle 对象，此处是唯一能可靠拿到 ID 的位置；
        # 源头写 ID 比事后按几何猜测可靠得多。
        try:
            vid = vehicle.get('id', vehicle.get('track_id', vehicle.get('vehicle_id')))
            if vid is not None:
                vid = int(vid)
                for r in results:
                    if not getattr(r, 'vehicle_id', None):
                        r.vehicle_id = vid
                    # evidence 里也补一份，便于下游/前端排查
                    if isinstance(getattr(r, 'evidence', None), dict):
                        r.evidence.setdefault('vehicle_id', vid)
        except (TypeError, ValueError, AttributeError):
            pass

        return results


def analyze_behavior(vehicle: Dict, scene_config: Optional[Dict] = None,
                     behavior_type: Optional[str] = None) -> Dict:
    engine = BehaviorEngine()

    if behavior_type:
        if behavior_type == 'red_light':
            result = engine.analyze_red_light(
                vehicle,
                scene_config.get('traffic_light_state', ''),
                scene_config.get('stop_line_y', 400)
            )
            return {
                'success': True,
                'behaviors': [result] if result.is_violation else [],
                'message': f'分析完成，检测到 {len([result] if result.is_violation else [])} 个违规行为'
            }
        elif behavior_type == 'wrong_way':
            result = engine.analyze_wrong_way(
                vehicle,
                scene_config.get('road_direction', '')
            )
            return {
                'success': True,
                'behaviors': [result] if result.is_violation else [],
                'message': f'分析完成，检测到 {len([result] if result.is_violation else [])} 个违规行为'
            }
        elif behavior_type == 'illegal_parking':
            result = engine.analyze_illegal_parking(
                vehicle,
                scene_config.get('no_parking_zones', [])
            )
            return {
                'success': True,
                'behaviors': [result] if result.is_violation else [],
                'message': f'分析完成，检测到 {len([result] if result.is_violation else [])} 个违规行为'
            }
        elif behavior_type == 'speeding':
            result = engine.analyze_speeding(vehicle)
            return {
                'success': True,
                'behaviors': [result] if result.is_violation else [],
                'message': f'分析完成，检测到 {len([result] if result.is_violation else [])} 个违规行为'
            }
        elif behavior_type == 'lane_departure':
            result = engine.analyze_lane_departure(
                vehicle,
                scene_config.get('lane_lines', [])
            )
            return {
                'success': True,
                'behaviors': [result] if result.is_violation else [],
                'message': f'分析完成，检测到 {len([result] if result.is_violation else [])} 个违规行为'
            }
        # ---- 2026-11-08 由 DSH/api.3 新增：两个空壳行为的单类型入口 ----
        elif behavior_type == 'illegal_turn':
            result = engine.analyze_illegal_turn(
                vehicle,
                scene_config.get('intersection_zones', []),
                scene_config.get('allowed_turn_lanes', [])
            )
            return {
                'success': True,
                'behaviors': [result] if result.is_violation else [],
                'message': f'分析完成，检测到 {len([result] if result.is_violation else [])} 个违规行为'
            }
        elif behavior_type == 'pedestrian_crossing':
            result = engine.analyze_pedestrian_crossing(
                vehicle,
                scene_config.get('pedestrians', []),
                scene_config.get('crosswalk_zones', [])
            )
            return {
                'success': True,
                'behaviors': [result] if result.is_violation else [],
                'message': f'分析完成，检测到 {len([result] if result.is_violation else [])} 个违规行为'
            }
        else:
            return {
                'success': False,
                'behaviors': [],
                'message': f'未知行为类型: {behavior_type}'
            }

    behaviors = engine.analyze_all(vehicle, scene_config)
    return {
        'success': True,
        'behaviors': behaviors,
        'count': len(behaviors),
        'message': f'行为分析完成，检测到 {len(behaviors)} 个违规行为'
    }


if __name__ == "__main__":
    test_vehicle = {
        'id': 1,
        'class_name': 'car',
        'confidence': 0.95,
        'bbox': [200, 300, 400, 500],
        'center': (300, 400),
        'direction': 'down',
        'speed': 25.0,
        'history': [
            {'center': (300, 100), 'bbox': [200, 0, 400, 200], 'timestamp': time.time() - 2.0},
            {'center': (300, 200), 'bbox': [200, 100, 400, 300], 'timestamp': time.time() - 1.5},
            {'center': (300, 300), 'bbox': [200, 200, 400, 400], 'timestamp': time.time() - 1.0},
            {'center': (300, 400), 'bbox': [200, 300, 400, 500], 'timestamp': time.time() - 0.5},
            {'center': (300, 500), 'bbox': [200, 400, 400, 600], 'timestamp': time.time()}
        ],
        'is_wrong_way': False,
        'first_seen': time.time() - 2.0,
        'last_seen': time.time(),
        'frame_count': 5
    }

    test_scene_config = {
        'traffic_light_state': 'red',
        'stop_line_y': 350,
        'road_direction': 'south',
        'speed_limit': 60,
        'pixel_per_meter': 10,
        'no_parking_zones': [{'x1': 0, 'y1': 400, 'x2': 1280, 'y2': 720}],
        'lane_lines': [{'class_name': 'white_line', 'bbox': [310, 0, 320, 720]}]
    }

    print("=== BehaviorEngine 测试 ===")

    engine = BehaviorEngine()

    print("\n1. 测试闯红灯检测（红灯+过线）")
    result = engine.analyze_red_light(test_vehicle, 'red', 350)
    print(f"   违规: {result.is_violation}, 置信度: {result.confidence}")

    print("\n2. 测试逆行检测（方向相反）")
    wrong_way_vehicle = test_vehicle.copy()
    wrong_way_vehicle['direction'] = 'up'
    result = engine.analyze_wrong_way(wrong_way_vehicle, 'south')
    print(f"   违规: {result.is_violation}, 置信度: {result.confidence}")

    print("\n3. 测试违规停车（禁停区域）")
    parked_vehicle = test_vehicle.copy()
    parked_vehicle['speed'] = 0.5
    parked_vehicle['direction'] = 'stationary'
    result = engine.analyze_illegal_parking(parked_vehicle, test_scene_config['no_parking_zones'])
    print(f"   违规: {result.is_violation}, 置信度: {result.confidence}")

    print("\n4. 测试超速检测")
    speeding_vehicle = test_vehicle.copy()
    speeding_vehicle['speed'] = 30.0
    result = engine.analyze_speeding(speeding_vehicle)
    print(f"   违规: {result.is_violation}, 置信度: {result.confidence}")

    print("\n5. 测试压线检测")
    lane_vehicle = test_vehicle.copy()
    lane_vehicle['bbox'] = [305, 300, 400, 500]
    result = engine.analyze_lane_departure(lane_vehicle, test_scene_config['lane_lines'])
    print(f"   违规: {result.is_violation}, 置信度: {result.confidence}")

    print("\n6. 测试抢黄灯检测")
    result = engine.analyze_running_yellow(test_vehicle, 'yellow', 350)
    print(f"   违规: {result.is_violation}, 置信度: {result.confidence}")

    print("\n7. 测试全行为分析")
    result = analyze_behavior(test_vehicle, test_scene_config)
    print(f"   检测到违规数: {result['count']}")
    for b in result['behaviors']:
        print(f"   - {b.behavior_type_cn}: 置信度 {b.confidence}")