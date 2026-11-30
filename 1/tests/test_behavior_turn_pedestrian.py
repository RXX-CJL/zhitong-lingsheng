# -*- coding: utf-8 -*-
"""
behavior_engine 两类空壳行为（illegal_turn / pedestrian_crossing）单测

2026-11-08 由 DSH/api.3 新增。
对应任务：补齐 BEHAVIOR_TYPE_CN 里已定义但未实现的 8 类行为中缺失的 2 类。

跑法（在 E:/output/1 目录下）：
    python -m pytest tests/test_behavior_turn_pedestrian.py -v

设计原则：每个函数都配「正向 + 反向」两种样本。
只测正向（判出违规）不够 —— 一个永远返回 is_violation=True 的函数也能过。
所以每个判据至少有一个反向样本，证明它在不该判的时候确实不判。
"""

import os
import sys

import pytest

# 让 import behavior_engine 能找到 api/ 目录（不依赖 pytest 的 rootdir 推断）
_API_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'api')
if _API_DIR not in sys.path:
    sys.path.insert(0, _API_DIR)

from behavior_engine import BehaviorEngine, analyze_behavior  # noqa: E402


# ---------------------------------------------------------------------------
# 轨迹构造工具
# ---------------------------------------------------------------------------

def _mk_history(points, dt=0.3):
    """把 [(x, y), ...] 变成带 timestamp 的 history；bbox 由中心点推 40x40。"""
    hist = []
    for i, (x, y) in enumerate(points):
        hist.append({
            'center': (float(x), float(y)),
            'bbox': [float(x) - 20, float(y) - 20, float(x) + 20, float(y) + 20],
            'timestamp': i * dt,
        })
    return hist


def _mk_vehicle(history, **kwargs):
    last = history[-1]
    v = {
        'id': kwargs.pop('id', 7),
        'class_name': 'car',
        'confidence': 0.9,
        'center': last['center'],
        'bbox': last['bbox'],
        'history': history,
        'speed': kwargs.pop('speed', 20.0),
    }
    v.update(kwargs)
    return v


# U 形掉头轨迹：由下往上 → 拐 → 由上往下，首末段方向夹角 180°
U_TURN_POINTS = [
    (100, 600), (100, 550), (100, 500), (100, 450),
    (120, 400), (160, 385), (200, 400),
    (200, 450), (200, 500), (200, 550), (200, 600),
]

# 直线行驶轨迹（不拐弯）
STRAIGHT_POINTS = [
    (100, 400), (140, 400), (180, 400), (220, 400), (260, 400), (300, 400),
]

# 路口区域（把 U 形轨迹的拐点 160,385 包进去）
INTERSECTION_ZONE = [[100, 350], [300, 350], [300, 650], [100, 650]]

# 人行横道区域
CROSSWALK_ZONE = [[200, 350], [400, 350], [400, 450], [200, 450]]


# ---------------------------------------------------------------------------
# illegal_turn 违规掉头
# ---------------------------------------------------------------------------

class TestIllegalTurn:
    """违规掉头的 3 条判据：角度突变 > 150° + 在路口内 + 不在允许掉头车道。"""

    def test_u_turn_in_intersection_not_allowed_lane_is_violation(self):
        """正向：U 形掉头 + 在路口内 + 走直行车道 -> 判违规。"""
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(U_TURN_POINTS), lane='straight')

        result = engine.analyze_illegal_turn(
            vehicle,
            intersection_zones=[INTERSECTION_ZONE],
            allowed_turn_lanes=['uturn_lane'],
        )

        assert result.behavior_type == 'illegal_turn'
        assert result.behavior_type_cn == '违规掉头'
        assert result.is_violation is True
        # 角度必须是"显著掉头"级别，而不是把正常转弯算进来
        assert result.evidence['heading_change_deg'] > 150
        assert result.evidence['in_intersection'] is True
        assert result.evidence['in_allowed_turn_lane'] is False
        assert 0.5 < result.confidence <= 0.95
        # 交规依据要落进 evidence，便于前端/复核展示
        assert '第四十九条' in result.evidence['legal_basis']

    def test_u_turn_in_allowed_lane_is_not_violation(self):
        """反向（关键）：同样的掉头动作，但走允许掉头车道 -> 不判违规。

        这一条防的是"只要掉头就报违规"的粗暴实现。
        """
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(U_TURN_POINTS), lane='uturn_lane')

        result = engine.analyze_illegal_turn(
            vehicle,
            intersection_zones=[INTERSECTION_ZONE],
            allowed_turn_lanes=['uturn_lane'],
        )

        assert result.is_violation is False
        assert result.confidence == 0.0
        assert result.evidence['in_allowed_turn_lane'] is True

    def test_straight_driving_within_intersection_is_not_violation(self):
        """反向：直行穿过路口（方向没突变）-> 不判违规。

        这一条防的是"在路口就报违规"，也验证角度判据确实在起作用。
        """
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(STRAIGHT_POINTS), lane='straight')

        result = engine.analyze_illegal_turn(
            vehicle,
            intersection_zones=[INTERSECTION_ZONE],
            allowed_turn_lanes=['uturn_lane'],
        )

        assert result.is_violation is False
        assert result.evidence['heading_change_deg'] < 30
        assert result.evidence['angle_hit'] is False

    def test_no_intersection_zones_skips_judgement(self):
        """兜底：没有路口标注就无法判断"地点是否允许掉头" -> 一律不判。

        这里刻意让角度和车道都满足违规条件，只有 zones 缺失。
        若不判违规结论成立，说明"判不准就不判"的原则真的生效了。
        """
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(U_TURN_POINTS), lane='straight')

        result = engine.analyze_illegal_turn(
            vehicle,
            intersection_zones=[],
            allowed_turn_lanes=['uturn_lane'],
        )

        assert result.is_violation is False
        assert result.evidence['skipped'] == 'no_intersection_zones'
        # 即便不判，证据也要留全，方便事后排查
        assert result.evidence['angle_hit'] is True

    def test_short_history_is_not_violation(self):
        """边界：轨迹不足 min_trajectory_length -> 不判（避免开局误报）。"""
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(U_TURN_POINTS[:3]), lane='straight')

        result = engine.analyze_illegal_turn(
            vehicle,
            intersection_zones=[INTERSECTION_ZONE],
            allowed_turn_lanes=['uturn_lane'],
        )

        assert result.is_violation is False
        assert result.evidence['skipped'] == 'trajectory_too_short'


# ---------------------------------------------------------------------------
# pedestrian_crossing 未礼让行人
# ---------------------------------------------------------------------------

# 匀速通过（不减速）：速度恒定 80 px/s
CONST_SPEED_POINTS = [
    (100, 400), (140, 400), (180, 400), (220, 400), (260, 400), (300, 400),
]

# 明显减速（礼让）：速度 200 -> 120 -> 80 -> 40 -> 10
DECEL_POINTS = [
    (100, 400), (200, 400), (260, 400), (300, 400), (320, 400), (325, 400),
]

# 完全停住（停车让行）：末速 0.5 px/s
STOPPED_POINTS = [
    (100, 400), (180, 400), (240, 400), (280, 400), (300, 400), (300.25, 400),
]


def _ped_in_crosswalk():
    """一个正在人行横道内、离车很近的行人。"""
    return [{
        'id': 99,
        'class_name': 'person',
        'center': (250.0, 400.0),
        'bbox': [240.0, 370.0, 260.0, 430.0],
    }]


class TestPedestrianCrossing:
    """未礼让行人的 3 条判据：行人在过街 + 车辆未减速 + 车辆还没停。"""

    def test_constant_speed_with_pedestrian_on_crosswalk_is_violation(self):
        """正向：行人正在人行横道内 + 车辆匀速不减速 -> 判违规。"""
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(CONST_SPEED_POINTS),
                             bbox=[280, 380, 320, 420])

        result = engine.analyze_pedestrian_crossing(
            vehicle,
            pedestrians=_ped_in_crosswalk(),
            crosswalk_zones=[CROSSWALK_ZONE],
        )

        assert result.behavior_type == 'pedestrian_crossing'
        assert result.behavior_type_cn == '未礼让行人'
        assert result.is_violation is True
        assert result.evidence['decelerating'] is False
        assert result.evidence['stopped'] is False
        assert result.evidence['not_yielding'] is True
        assert result.evidence['conflict_pedestrian'] is not None
        assert 0.5 < result.confidence <= 0.95
        assert '第四十七条' in result.evidence['legal_basis']

    def test_decelerating_before_crosswalk_is_not_violation(self):
        """反向（关键）：车确实在减速 -> 已履行"减速行驶"义务 -> 不判违规。

        这一条防的是"有行人就报违规"，那会把所有礼让的车全打成违规。
        """
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(DECEL_POINTS),
                             bbox=[300, 380, 340, 420])

        result = engine.analyze_pedestrian_crossing(
            vehicle,
            pedestrians=_ped_in_crosswalk(),
            crosswalk_zones=[CROSSWALK_ZONE],
        )

        assert result.is_violation is False
        assert result.evidence['decelerating'] is True
        assert result.evidence['not_yielding'] is False

    def test_stopped_for_pedestrian_is_not_violation(self):
        """反向：车已经停住（停车让行）-> 不判违规。

        这一条单测 ped_min_speed：停住的车速度低于阈值，即使没"减速趋势"也算让行。
        """
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(STOPPED_POINTS),
                             bbox=[280, 380, 320, 420])

        result = engine.analyze_pedestrian_crossing(
            vehicle,
            pedestrians=_ped_in_crosswalk(),
            crosswalk_zones=[CROSSWALK_ZONE],
        )

        assert result.is_violation is False
        assert result.evidence['stopped'] is True

    def test_no_pedestrians_is_not_violation(self):
        """边界：画面里没行人 -> 不判。"""
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(CONST_SPEED_POINTS),
                             bbox=[280, 380, 320, 420])

        result = engine.analyze_pedestrian_crossing(
            vehicle, pedestrians=[], crosswalk_zones=[CROSSWALK_ZONE]
        )

        assert result.is_violation is False
        assert result.evidence['skipped'] == 'no_pedestrians'

    def test_pedestrian_far_away_is_not_violation(self):
        """反向：行人在画面另一头（隔条马路）-> 不算冲突，不判违规。

        这一条防的是"行人只要在画面里就算"的过度触发。
        画面宽 1280 时冲突距离上限 = 1280*0.25 = 320px；
        这里把行人放到 x=1100，距离车(x≈300) 约 800px，远超上限。
        """
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(CONST_SPEED_POINTS),
                             bbox=[280, 380, 320, 420])
        far_ped = [{
            'id': 98,
            'center': (1100.0, 400.0),
            'bbox': [1090.0, 370.0, 1110.0, 430.0],
        }]

        result = engine.analyze_pedestrian_crossing(
            vehicle, pedestrians=far_ped, crosswalk_zones=[CROSSWALK_ZONE]
        )

        assert result.is_violation is False
        assert result.evidence['conflict_pedestrian'] is None


# ---------------------------------------------------------------------------
# 接入调用链验证
# ---------------------------------------------------------------------------

class TestAnalyzeAllIntegration:
    """证明两条新行为真的接进了 analyze_all / analyze_behavior，不是写了没人调。"""

    def test_analyze_all_includes_illegal_turn(self):
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(U_TURN_POINTS), lane='straight')

        results = engine.analyze_all(vehicle, {
            'intersection_zones': [INTERSECTION_ZONE],
            'allowed_turn_lanes': ['uturn_lane'],
            'frame_width': 1280,
            'frame_height': 720,
        })

        types = [r.behavior_type for r in results]
        assert 'illegal_turn' in types, f'analyze_all 未调用违规掉头，实际输出：{types}'

    def test_analyze_all_includes_pedestrian_crossing(self):
        engine = BehaviorEngine()
        vehicle = _mk_vehicle(_mk_history(CONST_SPEED_POINTS),
                             bbox=[280, 380, 320, 420])

        results = engine.analyze_all(vehicle, {
            'pedestrians': _ped_in_crosswalk(),
            'crosswalk_zones': [CROSSWALK_ZONE],
            'frame_width': 1280,
            'frame_height': 720,
        })

        types = [r.behavior_type for r in results]
        assert 'pedestrian_crossing' in types, \
            f'analyze_all 未调用未礼让行人，实际输出：{types}'

    def test_analyze_behavior_single_type_entry(self):
        """单类型入口也要通（前端按类型查询时走这条）。"""
        vehicle = _mk_vehicle(_mk_history(U_TURN_POINTS), lane='straight')

        out = analyze_behavior(
            vehicle,
            {
                'intersection_zones': [INTERSECTION_ZONE],
                'allowed_turn_lanes': ['uturn_lane'],
                'frame_width': 1280,
            },
            behavior_type='illegal_turn',
        )

        assert out['success'] is True
        assert len(out['behaviors']) == 1
        assert out['behaviors'][0].behavior_type == 'illegal_turn'

    def test_all_eight_behavior_types_have_implementation(self):
        """8 类行为必须全部有 analyze_* 实现（这条是任务验收的核心断言）。"""
        engine = BehaviorEngine()
        expected = [
            'red_light', 'wrong_way', 'illegal_parking', 'lane_departure',
            'speeding', 'running_yellow', 'illegal_turn', 'pedestrian_crossing',
        ]
        missing = [t for t in expected if not hasattr(engine, f'analyze_{t}')]
        assert missing == [], f'这些行为类型仍无实现：{missing}'
