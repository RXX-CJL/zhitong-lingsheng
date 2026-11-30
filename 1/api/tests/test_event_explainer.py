# -*- coding: utf-8 -*-
"""R2 EventExplainer 单测。

运行：
    cd E:/output/1/api && python -m pytest tests/test_event_explainer.py -v

不依赖数据库、不依赖 cv2、不读文件。纯函数测试。
"""
import os
import sys

import pytest

# 让 tests/ 能 import 上级目录的 event_explainer
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from event_explainer import (  # noqa: E402
    BEHAVIOR_TYPE_CN,
    EventExplainer,
    FrameObservation,
)

# ---- 旧链路最典型的问题句式，必须一个都不许出现 ----
FORBIDDEN_MARKERS = ['---分析结果---', '第一步', '第二步', '第三步', '第四步']


def assert_contract(out: dict):
    """schema 不变量（见 docs/EVENT_EXPLAINER_SCHEMA.md §4）"""
    assert isinstance(out, dict)
    # 1 非空且够长
    assert isinstance(out['explanation'], str) and len(out['explanation']) >= 15
    # 2 无四步外壳
    for m in FORBIDDEN_MARKERS:
        assert m not in out['explanation'], f'解释里出现了旧链路外壳: {m}'
    # 3 alternative 非空
    assert isinstance(out['alternative'], str) and len(out['alternative']) >= 10
    # 4 severity 合法
    assert out['severity'] in ('低', '中', '高')
    # 5 key_frames 是 list
    assert isinstance(out['key_frames'], list)
    # 6 warnings 是 list
    assert isinstance(out['warnings'], list)
    return out


# ======================================================================
# Case 1：闯红灯 + 三帧时序（核心场景，验证"用上多帧"）
# ======================================================================
def test_case1_red_light_with_multi_frame_timeline():
    event = {
        'event_type': 'red_light',
        'vehicle_info': {'class_name': 'car', 'color': '红色', 'speed': 36.7},
        'scene_context': {'traffic_light_state': 'red', 'speed_limit': 60,
                          'road_direction': 'south'},
        'rule_judgment': {'evidence': {'light_state': 'red',
                                       'crossed_stop_line': True,
                                       'speed_at_crossing': 36.7}},
        'key_frames': ['f0.jpg', 'f1.jpg', 'f2.jpg'],
        'confidence': 0.92,
    }
    frames = [
        FrameObservation(0, bbox=[800, 500, 880, 560], light_state='red'),
        FrameObservation(1, bbox=[800, 545, 880, 605], light_state='red'),
        FrameObservation(2, bbox=[800, 590, 880, 650], light_state='red'),
    ]

    out = assert_contract(EventExplainer().explain(event, frames))

    # 主体识别正确
    assert '红色轿车' in out['explanation']
    assert '闯红灯' in out['explanation']
    # ★ 关键：必须用上三帧时序，而不是说"单帧无法判断"
    assert '3 帧' in out['explanation']
    assert '单帧' not in out['explanation'] or '共 3 帧' in out['explanation']
    # 灯态与越线都写进来了
    assert '红灯' in out['explanation']
    assert '越过停止线' in out['explanation']
    # 严重度：闯红灯基础就是高
    assert out['severity'] == '高'
    # alternative 必须给得出反证条件
    assert '绿灯' in out['alternative'] or '黄灯' in out['alternative']
    # key_frames 原样透传
    assert out['key_frames'] == ['f0.jpg', 'f1.jpg', 'f2.jpg']
    # 无警告（这条数据是齐的）
    assert out['warnings'] == []


# ======================================================================
# Case 2：超速，超 150% → severity 上调；同时验证限速缺失时的降级
# ======================================================================
def test_case2_speeding_severity_escalation_and_missing_limit():
    # 2a: 有完整限速，速度超 1.5 倍
    event_ok = {
        'event_type': 'speeding',
        'vehicle_info': {'class_name': 'truck', 'speed': 172.5},
        'scene_context': {'speed_limit': 60},
        'rule_judgment': {'evidence': {'avg_speed': 172.5, 'speed_limit': 60}},
        'key_frames': ['a.jpg', 'b.jpg'],
        'confidence': 0.88,
    }
    out_ok = assert_contract(EventExplainer().explain(event_ok, []))
    assert '172.5' in out_ok['explanation']
    assert '60' in out_ok['explanation']
    assert '超出' in out_ok['explanation']
    # 超速基础=高，已到顶，不再上调
    assert out_ok['severity'] == '高'

    # 2b: 限速缺失 → 必须自陈缺什么，不能假装算出来
    event_bad = {
        'event_type': 'speeding',
        'vehicle_info': {'class_name': 'car', 'speed': 88.0},
        'scene_context': {},
        'rule_judgment': {'evidence': {'avg_speed': 88.0}},
        'key_frames': ['a.jpg'],
        'confidence': 0.7,
    }
    out_bad = assert_contract(EventExplainer().explain(event_bad, []))
    assert any('限速值缺失' in w for w in out_bad['warnings']), out_bad['warnings']
    assert '未见限速值' in out_bad['explanation']


# ======================================================================
# Case 3：违规停车，证据自相矛盾 → 必须记 warning 而不是照单全收
# ======================================================================
def test_case3_illegal_parking_contradictory_evidence():
    event = {
        'event_type': 'illegal_parking',
        'vehicle_info': {'class_name': 'car', 'color': '白色'},
        'scene_context': {},
        'rule_judgment': {'evidence': {'is_stationary': False,
                                       'in_no_parking_zone': False}},
        'key_frames': ['p0.jpg', 'p1.jpg'],
        'confidence': 0.75,
    }
    out = assert_contract(EventExplainer().explain(event, []))

    # 证据说"没静止""不在禁停区"，却判违规停车 → 两个矛盾都要报
    assert any('is_stationary=False' in w for w in out['warnings'])
    assert any('in_no_parking_zone=False' in w for w in out['warnings'])
    # 解释里要如实写出"不在禁停区"，不能替规则引擎圆场
    assert '不在禁停区内' in out['explanation']
    # illegal_parking 基础严重度 = 低
    assert out['severity'] == '低'
    # 反证条件必须提到临时上下客/允许停放
    assert '临时上下客' in out['alternative'] or '允许' in out['alternative']


# ======================================================================
# Case 4：极端输入 —— 全空记录，必须不抛异常且给出可读解释
# ======================================================================
def test_case4_empty_record_does_not_raise():
    out = assert_contract(EventExplainer().explain({}, []))
    # 没有任何字段时，仍要给出行为名（未知）和反证条件
    assert out['key_frames'] == []
    # 必须自陈缺了什么，且不止一条
    assert len(out['warnings']) >= 2, out['warnings']
    assert any('关键帧' in w for w in out['warnings'])
    # severity 兜底为"中"，不许崩
    assert out['severity'] == '中'
    # alternative 有兜底文案
    assert len(out['alternative']) > 0


# ======================================================================
# Case 5：8 类行为全覆盖 + 别名兼容 + 无随机性（同输入同输出）
# ======================================================================
def test_case5_all_behavior_types_covered_and_deterministic():
    samples = {
        'red_light': {'light_state': 'red', 'crossed_stop_line': True},
        'running_yellow': {'light_state': 'yellow', 'crossed_stop_line': True},
        'wrong_way': {'is_wrong_way': True, 'vehicle_direction': 'up',
                      'road_direction': 'down'},
        'speeding': {'avg_speed': 90, 'speed_limit': 60},
        'illegal_parking': {'is_stationary': True, 'duration': 30, 'max_duration': 5,
                            'in_no_parking_zone': True},
        'lane_departure': {'has_wrong_way': True, 'lane_line_count': 2},
        'illegal_turn': {'turn_direction': 'uturn'},
        'pedestrian_crossing': {'pedestrian_in_lane': True, 'min_distance': 1.2},
    }
    # 8 类必须与实际 behavior_engine 完全一致
    assert set(samples.keys()) == set(BEHAVIOR_TYPE_CN.keys())
    assert len(BEHAVIOR_TYPE_CN) == 8

    ex = EventExplainer()
    for btype, evidence in samples.items():
        rec = {
            'event_type': btype,
            'vehicle_info': {'class_name': 'car', 'color': '黑色'},
            'scene_context': {'speed_limit': 60},
            'rule_judgment': {'evidence': evidence},
            'key_frames': ['x.jpg', 'y.jpg'],
            'confidence': 0.8,
        }
        out1 = assert_contract(ex.explain(rec, []))
        assert out1['behavior_type'] == btype
        assert out1['behavior_type_cn'] == BEHAVIOR_TYPE_CN[btype]
        # 解释里必须有该行为的中文名
        assert BEHAVIOR_TYPE_CN[btype] in out1['explanation']
        # 确定性：同输入两次结果完全相同
        out2 = ex.explain(rec, [])
        assert out1 == out2, f'{btype} 两次调用结果不一致'

    # 历史别名 illegal_park → illegal_parking
    alias_out = ex.explain({'event_type': 'illegal_park'}, [])
    assert alias_out['behavior_type'] == 'illegal_parking'
    assert alias_out['behavior_type_cn'] == '违规停车'
