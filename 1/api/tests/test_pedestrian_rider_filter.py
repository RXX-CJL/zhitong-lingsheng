# -*- coding: utf-8 -*-
"""骑手组合过滤单测：_split_riders

背景（2026-11-28）：未礼让行人 315 条事件里，"冲突行人"与车辆是同一个
track_id、人车中心距 30~45 px、person 框嵌在车辆框内部；被判车辆 100%
是 car（电瓶车常被检成 car）。这是 YOLO 对同一辆两轮车同时输出 person
和车辆两个框，person 类本身包含骑车人。

用例坐标取自落库真实事件（violation_evidences.id / traffic_events.id），
不是构造的理想数据。

直接运行：
    python tests/test_pedestrian_rider_filter.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from realtime_detector import RealtimeViolationDetector  # noqa: E402


def _det(cls, bbox):
    return {'class_name': cls, 'bbox': bbox, 'confidence': 0.8}


def split(person_dets, all_dets):
    """绕过 __init__ 直接调用实例方法（只依赖类属性阈值）。"""
    obj = object.__new__(RealtimeViolationDetector)
    return obj._split_riders(person_dets, all_dets)


# ---- 落库真实事件：被判"未礼让行人"的形态 -------------------------------

def test_event_7116_rider_inside_car_is_excluded():
    """traffic_events 7116：person 框嵌在 car 框内、中心距 30.7 px。"""
    car = _det('car', [2047.198, 575.288, 2165.413, 651.660])
    person = _det('person', [2074.099, 534.948, 2148.013, 631.288])
    kept, riders = split([person], [car])
    assert kept == []
    assert riders == [person]


def test_event_7113_rider_inside_car_is_excluded():
    """traffic_events 7113：中心距 29.7 px。"""
    car = _det('car', [2211.977, 558.848, 2332.834, 641.026])
    person = _det('person', [2228.261, 524.889, 2296.102, 619.138])
    kept, riders = split([person], [car])
    assert kept == []
    assert len(riders) == 1


def test_event_7110_rider_above_car_is_excluded():
    """traffic_events 7110：person 框比车框还高（骑手形态），中心距 38.5 px。"""
    car = _det('car', [1325.643, 764.661, 1503.622, 871.275])
    person = _det('person', [1362.571, 719.664, 1450.731, 841.036])
    kept, riders = split([person], [car])
    assert kept == []
    assert len(riders) == 1


# ---- 不应误伤的正常行人 -------------------------------------------------

def test_pedestrian_far_from_vehicle_is_kept():
    car = _det('car', [0, 0, 100, 100])
    person = _det('person', [500, 500, 550, 650])
    kept, riders = split([person], [car])
    assert kept == [person]
    assert riders == []


def test_marginal_overlap_below_ratio_is_kept():
    """轻微重叠（约 3%），中心在车框外 —— 是过街路人，不是骑手。"""
    car = _det('car', [0, 0, 100, 100])
    person = _det('person', [90, 90, 130, 170])
    kept, riders = split([person], [car])
    assert kept == [person]
    assert riders == []


def test_no_vehicle_keeps_all_pedestrians():
    p1 = _det('person', [10, 10, 60, 160])
    p2 = _det('person', [200, 10, 250, 160])
    kept, riders = split([p1, p2], [_det('traffic light', [0, 0, 20, 20])])
    assert kept == [p1, p2]
    assert riders == []


def test_empty_inputs():
    assert split([], []) == ([], [])
    assert split([], [_det('car', [0, 0, 10, 10])]) == ([], [])


def test_mixed_riders_and_pedestrians_split_correctly():
    car = _det('car', [100, 100, 300, 300])
    rider = _det('person', [150, 80, 250, 280])      # 中心 (200,180) 在车内
    walker = _det('person', [600, 500, 650, 640])    # 远处行人
    kept, riders = split([rider, walker], [car])
    assert kept == [walker]
    assert riders == [rider]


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
