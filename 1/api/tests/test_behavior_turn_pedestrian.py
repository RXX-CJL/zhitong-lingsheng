# -*- coding: utf-8 -*-
"""
T2 空壳行为补丁单测：analyze_illegal_turn / analyze_pedestrian_crossing

与 behavior_extensions.py 同级目录（api/），可直接运行：
    python tests/test_behavior_turn_pedestrian.py

覆盖：
  1. 违规掉头：方向突变 >150° + 在路口内 + 不在允许掉头车道 -> 判违规
  2. 违规掉头：在允许掉头车道 -> 不判
  3. 未礼让行人：行人在车前 + 车辆未减速（速度反升） -> 判违规
  4. 未礼让行人：车辆减速 -> 不判
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))          # api/tests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # api

from behavior_extensions import analyze_illegal_turn, analyze_pedestrian_crossing  # noqa: E402


def make_vehicle(vid, history, center, lane=None, bbox=None):
    return {
        'id': vid,
        'history': history,
        'center': center,
        'lane': lane,
        'bbox': bbox,
    }


INTERSECTION = [(0, 0), (0, 500), (500, 500), (500, 0)]
ALLOWED_TURN_LANES = ['turn_left', 'turn_right']


def test_illegal_turn_violation():
    """方向掉头（p0->p1->p2 夹角近 180°），在路口内，不在允许车道 -> 违规。"""
    v = make_vehicle(
        1,
        [
            {'center': (300, 100), 'timestamp': 0.0},
            {'center': (300, 200), 'timestamp': 1.0},
            {'center': (300, 150), 'timestamp': 2.0},
        ],
        center=(300, 150),
        lane='straight_only',
    )
    r = analyze_illegal_turn(
        v, intersection_zones=INTERSECTION, allowed_turn_lanes=ALLOWED_TURN_LANES
    )
    assert r.behavior_type == 'illegal_turn'
    assert r.behavior_type_cn == '违规掉头'
    assert r.is_violation is True
    assert r.confidence > 0
    assert r.evidence['heading_change_deg'] is not None
    assert r.evidence['in_intersection'] is True
    assert r.evidence['in_allowed_turn_lane'] is False


def test_illegal_turn_allowed_lane():
    """同一轨迹，但在允许掉头车道 -> 不判。"""
    v = make_vehicle(
        2,
        [
            {'center': (300, 100), 'timestamp': 0.0},
            {'center': (300, 200), 'timestamp': 1.0},
            {'center': (300, 150), 'timestamp': 2.0},
        ],
        center=(300, 150),
        lane='turn_left',
    )
    r = analyze_illegal_turn(
        v, intersection_zones=INTERSECTION, allowed_turn_lanes=ALLOWED_TURN_LANES
    )
    assert r.is_violation is False
    assert r.confidence == 0.0


def test_pedestrian_crossing_violation():
    """行人在车前 + 车辆速度反升（未减速） -> 违规。"""
    v = make_vehicle(
        3,
        [
            {'center': (100, 300), 'timestamp': 0.0},
            {'center': (200, 300), 'timestamp': 1.0},
            {'center': (350, 300), 'timestamp': 2.0},
        ],
        center=(350, 300),
        bbox=(300, 280, 400, 320),
    )
    peds = [{'bbox': (340, 290, 380, 330), 'center': (360, 310)}]
    r = analyze_pedestrian_crossing(v, pedestrians=peds)
    assert r.behavior_type == 'pedestrian_crossing'
    assert r.behavior_type_cn == '未礼让行人'
    assert r.is_violation is True
    assert r.confidence > 0
    assert r.evidence['decelerating'] is False
    assert r.evidence['conflict_pedestrian'] is not None


def test_pedestrian_crossing_decelerating():
    """行人在车前，但车辆减速 -> 不判。"""
    v = make_vehicle(
        4,
        [
            {'center': (100, 300), 'timestamp': 0.0},
            {'center': (200, 300), 'timestamp': 1.0},
            {'center': (280, 300), 'timestamp': 2.2},  # 速度下降
        ],
        center=(280, 300),
        bbox=(230, 280, 330, 320),
    )
    peds = [{'bbox': (270, 290, 310, 330), 'center': (290, 310)}]
    r = analyze_pedestrian_crossing(v, pedestrians=peds)
    assert r.is_violation is False
    assert r.confidence == 0.0


if __name__ == '__main__':
    test_illegal_turn_violation()
    print('1. illegal_turn 违规：通过')
    test_illegal_turn_allowed_lane()
    print('2. illegal_turn 允许车道：通过')
    test_pedestrian_crossing_violation()
    print('3. pedestrian_crossing 未减速：通过')
    test_pedestrian_crossing_decelerating()
    print('4. pedestrian_crossing 减速：通过')
    print('全部 4 个 case 通过')
