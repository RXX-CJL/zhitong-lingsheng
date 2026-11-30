# -*- coding: utf-8 -*-
"""未礼让行人「前方走廊」判据单测（behavior_engine 主链路）

背景（2026-11-28）：实测每帧有 4~14 个 person 框，只靠"距离够近"时
规则总能找到下一个候选——315 条误报里，剔掉骑手后 99.7% 仍会误报。
法规要求的是"行人正在通过人行横道"，车后方 / 侧面 / 对向人行道上
的人不构成本车让行义务。

注意：test_behavior_turn_pedestrian.py 测的是 behavior_extensions.py
那份旧实现，不是主链路；本文件直接测 behavior_engine。

直接运行：
    python tests/test_pedestrian_forward_corridor.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from behavior_engine import BehaviorEngine  # noqa: E402


def make_vehicle(center=(400, 300), bbox=(340, 240, 470, 350)):
    """匀速向右（+x）行驶的车：5 个轨迹点，100 px/s。"""
    return {
        'id': 1,
        'center': center,
        'bbox': bbox,
        'history': [
            {'center': (200, 300), 'timestamp': 0.0},
            {'center': (250, 300), 'timestamp': 0.5},
            {'center': (300, 300), 'timestamp': 1.0},
            {'center': (350, 300), 'timestamp': 1.5},
            {'center': (400, 300), 'timestamp': 2.0},
        ],
    }


def ped(center, bbox):
    return {'center': center, 'bbox': bbox}


def judge(person):
    engine = BehaviorEngine()
    return engine.analyze_pedestrian_crossing(
        make_vehicle(), pedestrians=[person])


# ---- 正面用例 -----------------------------------------------------------

def test_pedestrian_ahead_is_violation():
    """行人在车正前方 -> 判违规（基线，确认判据没把正常判定挡掉）。"""
    r = judge(ped((470, 300), (430, 270, 510, 330)))
    assert r.is_violation is True
    assert r.evidence.get('heading_vector') == [1.0, 0.0]


def test_pedestrian_ahead_30deg_is_violation():
    """车前方偏 30°（锥内）-> 判。"""
    r = judge(ped((470, 340), (430, 310, 510, 370)))
    assert r.is_violation is True


# ---- 应排除的方位 -------------------------------------------------------

def test_pedestrian_behind_is_not_violation():
    """车后方 -> 不判（车已经驶过，不构成让行义务）。"""
    r = judge(ped((330, 300), (290, 270, 370, 330)))
    assert r.is_violation is False
    assert r.confidence == 0.0


def test_pedestrian_side_is_not_violation():
    """车正侧面 90° -> 不判。"""
    r = judge(ped((400, 355), (360, 320, 440, 390)))
    assert r.is_violation is False


def test_pedestrian_ahead_60deg_is_not_violation():
    """车前方偏 60°（锥外）-> 不判。"""
    r = judge(ped((430, 352), (390, 322, 470, 382)))
    assert r.is_violation is False


# ---- 方向判不出时不判 ---------------------------------------------------

def test_heading_undetermined_skips():
    """车没动（方向不可判定）-> skipped，不判。"""
    v = make_vehicle()
    v['history'] = [{'center': (400, 300), 'timestamp': t} for t in (0, .5, 1, 1.5, 2)]
    engine = BehaviorEngine()
    r = engine.analyze_pedestrian_crossing(
        v, pedestrians=[ped((470, 300), (430, 270, 510, 330))])
    assert r.is_violation is False
    assert r.evidence.get('skipped') == 'heading_undetermined'


# ---- 辅助函数边界 -------------------------------------------------------

def test_forward_corridor_boundary_exact_45deg():
    """正好 45° 边界不能因浮点误差丢判（1 ulp 问题）。"""
    ok = BehaviorEngine._in_forward_corridor(
        (0, 0), (10, 10), (1.0, 0.0), 45.0)
    assert ok is True


def test_heading_vector_uses_tail_segment():
    """转弯后应反映末段方向，而不是整段平均。"""
    history = [
        {'center': (0, 0)}, {'center': (0, 50)}, {'center': (0, 100)},
        {'center': (50, 100)}, {'center': (100, 100)},
    ]
    hx, hy = BehaviorEngine._heading_vector(history)
    assert hx > 0.9 and abs(hy) < 0.1


if __name__ == '__main__':
    import traceback
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try:
                fn()
                print(f'PASS {name}')
            except Exception:
                failed += 1
                print(f'FAIL {name}')
                traceback.print_exc()
    sys.exit(1 if failed else 0)
