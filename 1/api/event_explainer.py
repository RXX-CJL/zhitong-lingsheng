# -*- coding: utf-8 -*-
"""R2 事件解释器：把一条事件记录 + 关键帧，翻译成「能脱离图看懂」的自然语言解释。

设计要点（全部来自 A-explain-quality.md 的实测结论）：

1. **不写四步外壳。** 实测 1416/1441 条旧解释都是「---分析结果---/第一步…第四步」，
   读者拿不到一句人话。这里输出 2-3 句连续叙述。

2. **必须用多帧时序。** 实测 288 条旧解释说「单帧无法判断」，176 条连"有三帧"都不知道。
   本模块强制接收 frames 列表，逐帧比对位置变化，并把变化写进解释里。

3. **必须给 alternative（反证条件）。** 旧解释从不说明"什么情况下这个判定会错"。
   这是本模块与旧链路最大的差别。

4. **只新增文件，不接 app.py、不改 behavior_engine.py / database.py / image_recognizer.py。**

对齐：behavior_engine.BEHAVIOR_TYPE_CN 的 8 类行为。
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

# ---- 与 behavior_engine.BEHAVIOR_TYPE_CN 对齐（8 类，不新增不删减）----
BEHAVIOR_TYPE_CN: Dict[str, str] = {
    'red_light': '闯红灯',
    'wrong_way': '逆行',
    'illegal_parking': '违规停车',
    'lane_departure': '压线行驶',
    'speeding': '超速',
    'running_yellow': '抢黄灯',
    'illegal_turn': '违规掉头',
    'pedestrian_crossing': '未礼让行人',
}

# 严重度：低/中/高。
#
# ⚠️ 出处声明（2026-11-08 实测，别把它当权威值）：
#   本项目**没有**既有的严重度口径。全库 `grep -rn "severity" api/` 零命中；
#   `docs/BEHAVIOR_RULES.md`（api.3 产出的判据全表）只有交规条款、误判风险、置信度分级，
#   **没有严重度分级**；`models.py` 里也只有 confidence，没有 severity。
#   下面这张表是**本模块自定的映射**，不是交规条款推导，也不是项目既有约定。
#
#   自定依据（排序逻辑，可被推翻）：是否直接威胁他人人身 > 是否可能造成冲突 > 仅秩序问题。
#   如果后端或前端将来定出正式口径，**以他们为准，这里必须让位**。
_SEVERITY_BY_TYPE: Dict[str, str] = {
    'red_light': '高',
    'running_yellow': '中',
    'wrong_way': '高',
    'speeding': '高',
    'illegal_parking': '低',
    'lane_departure': '中',
    'illegal_turn': '中',
    'pedestrian_crossing': '高',
}

# 每类行为的"什么情况下这个判定会错"（反证条件）。
# 这是旧解释完全缺失的部分，也是本模块的核心价值。
_ALTERNATIVE_BY_TYPE: Dict[str, str] = {
    'red_light': '若车辆越过停止线时该方向信号灯实际为绿灯或黄灯（例如信号灯故障、'
                 '或画面里看到的是对向车道灯），则不构成闯红灯。',
    'running_yellow': '若车辆通过停止线时黄灯尚未亮起（仍是绿灯），或车辆在黄灯亮起前'
                      '已完全越过停止线，则不构成抢黄灯。',
    'wrong_way': '若该路段为双向通行、或车辆正在执行经批准的临时借道/施工绕行，'
                 '则记录到的反向运动不构成逆行。',
    'speeding': '若限速值取自与当前路段不符的标志（如抓拍的是相邻路段或对向车道的限速牌），'
                '或速度来自跨帧位移估算而标定比例有误，则超速结论不成立。',
    'illegal_parking': '若车辆处于临时上下客、故障停车、或该区域实际允许限时停放'
                       '（如夜间泊位），则不算违规停车。',
    'lane_departure': '若车辆是避让障碍物、非机动车或行人而短暂压线，'
                      '或该处为允许变道的虚线区段，则不构成压线行驶。',
    'illegal_turn': '若该路口允许掉头（有掉头标志或未设禁止掉头标线），'
                    '或车辆实为左转而判定有误，则不算违规掉头。',
    'pedestrian_crossing': '若行人尚未进入机动车道、或已完全通过该车道，'
                           '或车辆已采取有效制动且未危及行人，则不构成未礼让行人。',
}

# 各行为的"关键证据字段"：解释里应当逐项交代
_KEY_EVIDENCE: Dict[str, Tuple[str, ...]] = {
    'red_light': ('light_state', 'crossed_stop_line', 'speed_at_crossing'),
    'running_yellow': ('light_state', 'crossed_stop_line', 'speed_at_crossing'),
    'wrong_way': ('is_wrong_way', 'vehicle_direction', 'road_direction'),
    'speeding': ('avg_speed', 'speed_limit'),
    'illegal_parking': ('is_stationary', 'duration', 'max_duration', 'in_no_parking_zone'),
    'lane_departure': ('has_wrong_way', 'lane_line_count'),
    'illegal_turn': ('turn_direction', 'allowed'),
    'pedestrian_crossing': ('pedestrian_in_lane', 'min_distance'),
}


@dataclass
class FrameObservation:
    """单帧观测结果（由调用方填入；本模块不自己跑检测）"""
    index: int
    bbox: Optional[Sequence[float]] = None      # [x1, y1, x2, y2]
    vehicle_count: Optional[int] = None
    light_state: Optional[str] = None           # red / yellow / green / unknown
    note: str = ''


@dataclass
class ExplainResult:
    explanation: str
    alternative: str
    key_frames: List[str]
    severity: str
    behavior_type: str
    behavior_type_cn: str
    confidence: float
    evidence_used: Dict[str, Any] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'explanation': self.explanation,
            'alternative': self.alternative,
            'key_frames': list(self.key_frames),
            'severity': self.severity,
            'behavior_type': self.behavior_type,
            'behavior_type_cn': self.behavior_type_cn,
            'confidence': self.confidence,
            'evidence_used': dict(self.evidence_used),
            'warnings': list(self.warnings),
        }


class EventExplainer:
    """事件解释器。

    用法::

        ex = EventExplainer()
        out = ex.explain(event_record, frames)
        # out 是 dict，含 explanation / alternative / key_frames / severity

    event_record 期望的键（缺哪个都能跑，只是解释里少一句，并记一条 warning）：
        - event_type / violation_type : str   行为类型（8 类之一）
        - vehicle_info : dict   {class_name, speed, plate_number, direction, bbox}
        - scene_context : dict  {traffic_light_state, speed_limit, road_direction,
                                 stop_line_y, pixel_per_meter}
        - rule_judgment : dict  {evidence: {...}}  规则引擎的结构化证据
        - key_frames : list[str]   帧的相对路径
        - confidence : float

    frames 参数：
        - list[str]          帧路径 / base64
        - list[FrameObservation]  已解析的逐帧观测（推荐——只有它能生成真正的时序描述）
        两者都接受；只给路径时，时序描述会退化为"共 N 帧"（并在 warnings 里说明）。
    """

    def __init__(self, severity_overrides: Optional[Dict[str, str]] = None):
        self._severity = dict(_SEVERITY_BY_TYPE)
        if severity_overrides:
            self._severity.update(severity_overrides)

    # ------------------------------------------------------------------
    # 公开入口
    # ------------------------------------------------------------------
    def explain(self, event_record: Dict[str, Any], frames: Any) -> Dict[str, Any]:
        event_record = event_record or {}
        btype = self._behavior_type(event_record)
        btype_cn = BEHAVIOR_TYPE_CN.get(btype, btype or '未知行为')

        warnings: List[str] = []
        vehicle = self._as_dict(event_record.get('vehicle_info'))
        scene = self._as_dict(event_record.get('scene_context'))
        evidence = self._extract_evidence(event_record)

        frame_paths = self._frame_paths(event_record, frames)
        obs = self._frame_observations(frames)
        if not obs and frame_paths:
            warnings.append('只提供了帧路径、没有逐帧观测，时序描述退化为帧计数')

        confidence = self._confidence(event_record, evidence)

        parts: List[str] = []
        parts.append(self._sentence_scene(btype_cn, vehicle, scene, frame_paths, obs, warnings))
        parts.append(self._sentence_evidence(btype, btype_cn, evidence, vehicle, scene, warnings))
        timeline = self._sentence_timeline(obs, vehicle)
        if timeline:
            parts.append(timeline)

        explanation = ''.join(p for p in parts if p)

        alternative = _ALTERNATIVE_BY_TYPE.get(
            btype, '若关键证据（信号灯状态、车辆与标线的相对位置）与实际不符，则该判定不成立。')

        severity = self._severity.get(btype, '中')
        severity = self._adjust_severity(severity, vehicle, scene, evidence)

        return ExplainResult(
            explanation=explanation,
            alternative=alternative,
            key_frames=frame_paths,
            severity=severity,
            behavior_type=btype,
            behavior_type_cn=btype_cn,
            confidence=confidence,
            evidence_used=evidence,
            warnings=warnings,
        ).to_dict()

    # ------------------------------------------------------------------
    # 内部：取字段（全部容错）
    # ------------------------------------------------------------------
    @staticmethod
    def _as_dict(v: Any) -> Dict[str, Any]:
        if isinstance(v, dict):
            return v
        if isinstance(v, str) and v.strip():
            try:
                d = json.loads(v)
                return d if isinstance(d, dict) else {}
            except Exception:
                return {}
        return {}

    @staticmethod
    def _as_list(v: Any) -> List[Any]:
        if isinstance(v, list):
            return v
        if isinstance(v, str) and v.strip():
            try:
                d = json.loads(v)
                return d if isinstance(d, list) else []
            except Exception:
                return []
        return []

    def _behavior_type(self, rec: Dict[str, Any]) -> str:
        t = rec.get('event_type') or rec.get('violation_type') or ''
        t = str(t).strip()
        # 兼容历史别名
        return {'illegal_park': 'illegal_parking'}.get(t, t)

    def _extract_evidence(self, rec: Dict[str, Any]) -> Dict[str, Any]:
        rj = self._as_dict(rec.get('rule_judgment'))
        ev = rj.get('evidence')
        if isinstance(ev, dict):
            return dict(ev)
        # 也允许直接把 evidence 挂在 additional_info 里
        ai = self._as_dict(rec.get('additional_info'))
        ev2 = ai.get('evidence')
        return dict(ev2) if isinstance(ev2, dict) else {}

    def _confidence(self, rec: Dict[str, Any], evidence: Dict[str, Any]) -> float:
        for k in ('confidence', 'final_confidence', 'ai_confidence'):
            v = rec.get(k)
            if isinstance(v, (int, float)):
                return round(float(v), 4)
        v = evidence.get('vehicle_confidence')
        if isinstance(v, (int, float)):
            return round(float(v), 4)
        return 0.0

    def _frame_paths(self, rec: Dict[str, Any], frames: Any) -> List[str]:
        kf = self._as_list(rec.get('key_frames'))
        if kf:
            return [str(x) for x in kf]
        if isinstance(frames, (list, tuple)):
            out = []
            for f in frames:
                if isinstance(f, str):
                    out.append(f)
                elif isinstance(f, FrameObservation) or hasattr(f, 'index'):
                    continue
            if out:
                return out
        return []

    def _frame_observations(self, frames: Any) -> List[FrameObservation]:
        if not isinstance(frames, (list, tuple)):
            return []
        obs = [f for f in frames if isinstance(f, FrameObservation)]
        return sorted(obs, key=lambda o: o.index)

    # ------------------------------------------------------------------
    # 内部：三个句子
    # ------------------------------------------------------------------
    def _sentence_scene(self, btype_cn, vehicle, scene, frame_paths, obs, warnings) -> str:
        n = len(obs) if obs else len(frame_paths)
        car = self._vehicle_phrase(vehicle)
        if not car:
            warnings.append('vehicle_info 缺车型/颜色，主体描述退化为「一辆车」')
            car = '一辆车'

        where = ''
        road = scene.get('road_direction')
        if road:
            rd = {'south': '南北向', 'north': '南北向', 'east': '东西向', 'west': '东西向'}.get(
                str(road).lower())
            if rd:
                where = f'在{rd}路口'

        if n >= 2:
            return f'{car}{where}被连续 {n} 帧记录到疑似「{btype_cn}」。'
        if n == 1:
            return f'{car}{where}的单帧画面中识别到疑似「{btype_cn}」。'
        warnings.append('没有任何关键帧，解释缺少画面依据')
        return f'系统在没有可用画面的情况下记录了疑似「{btype_cn}」。'

    def _sentence_evidence(self, btype, btype_cn, evidence, vehicle, scene, warnings) -> str:
        keys = _KEY_EVIDENCE.get(btype, ())
        bits: List[str] = []

        if btype in ('red_light', 'running_yellow'):
            ls = evidence.get('light_state') or scene.get('traffic_light_state')
            ls_cn = {'red': '红灯', 'yellow': '黄灯', 'green': '绿灯'}.get(str(ls).lower())
            if ls_cn:
                bits.append(f'通过停止线时本方向为{ls_cn}')
            else:
                warnings.append('信号灯状态缺失，无法确认判定前提')
                bits.append('信号灯状态未能读到')
            crossed = evidence.get('crossed_stop_line')
            if crossed is True:
                bits.append('车辆已越过停止线')
            elif crossed is False:
                bits.append('车辆未越过停止线')

        elif btype == 'speeding':
            sp = evidence.get('avg_speed')
            if sp is None:
                sp = vehicle.get('speed')
            lim = evidence.get('speed_limit') or scene.get('speed_limit')
            try:
                if sp is not None and lim is not None:
                    over = float(sp) - float(lim)
                    bits.append(f'测得车速 {float(sp):.1f} km/h，该路段限速 {float(lim):.0f} km/h，'
                                f'{"超出" if over > 0 else "未超出"} {abs(over):.1f} km/h')
                elif sp is not None:
                    bits.append(f'测得车速 {float(sp):.1f} km/h，但未见限速值')
                    warnings.append('限速值缺失，超速结论缺少比对基准')
            except (TypeError, ValueError):
                warnings.append('速度字段不是数值，无法计算超出量')

        elif btype == 'illegal_parking':
            if evidence.get('is_stationary') is True:
                dur = evidence.get('duration')
                mx = evidence.get('max_duration')
                if dur is not None and mx is not None:
                    try:
                        bits.append(f'车辆静止 {float(dur):.1f} 秒，超过允许时长 {float(mx):.1f} 秒')
                    except (TypeError, ValueError):
                        bits.append('车辆处于静止状态')
                else:
                    bits.append('车辆处于静止状态')
            elif evidence.get('is_stationary') is False:
                bits.append('车辆并非静止，停车判定存疑')
                warnings.append('is_stationary=False 与违规停车判定冲突')
            if evidence.get('in_no_parking_zone') is True:
                bits.append('位置落在禁停区内')
            elif evidence.get('in_no_parking_zone') is False:
                bits.append('位置不在禁停区内')
                warnings.append('in_no_parking_zone=False 与违规停车判定冲突')

        elif btype == 'wrong_way':
            if evidence.get('is_wrong_way') is True:
                bits.append('运动方向与路段规定方向相反')
            elif evidence.get('is_wrong_way') is False:
                bits.append('运动方向与规定方向一致')
                warnings.append('is_wrong_way=False 与逆行判定冲突')
            vd, rd = evidence.get('vehicle_direction'), evidence.get('road_direction')
            if vd and rd:
                bits.append(f'车辆朝 {vd}、路段应为 {rd}')

        elif btype == 'lane_departure':
            if evidence.get('has_wrong_way') is True:
                bits.append('车轮越过车道分界线')
            llc = evidence.get('lane_line_count')
            if isinstance(llc, int) and llc > 0:
                bits.append(f'画面中识别到 {llc} 条车道线可作参照')
            elif llc == 0:
                warnings.append('未识别到车道线，压线判定缺少参照物')

        elif btype == 'illegal_turn':
            td = evidence.get('turn_direction')
            if td:
                bits.append(f'掉头方向为 {td}')

        elif btype == 'pedestrian_crossing':
            if evidence.get('pedestrian_in_lane') is True:
                bits.append('行人已进入本车道')
            dist = evidence.get('min_distance')
            if isinstance(dist, (int, float)):
                bits.append(f'与行人最近距离约 {float(dist):.1f} 米')

        if not bits:
            warnings.append(f'{btype_cn} 缺结构化证据，解释只能给出行为名称')
            return f'判定依据为系统记录的「{btype_cn}」事件，具体证据字段缺失。'

        return '；'.join(bits) + '。'

    def _sentence_timeline(self, obs: List[FrameObservation], vehicle) -> str:
        """把逐帧观测压成一句时序描述——这是旧解释完全缺失的部分。"""
        if len(obs) < 2:
            return ''

        moves: List[str] = []
        prev = None
        for o in obs:
            if o.bbox and len(o.bbox) >= 4 and prev and len(prev) >= 4:
                dx = ((o.bbox[0] + o.bbox[2]) - (prev[0] + prev[2])) / 2.0
                dy = ((o.bbox[1] + o.bbox[3]) - (prev[1] + prev[3])) / 2.0
                if abs(dx) + abs(dy) >= 1.0:
                    d = []
                    if abs(dy) >= 1.0:
                        d.append('下移' if dy > 0 else '上移')
                    if abs(dx) >= 1.0:
                        d.append('右移' if dx > 0 else '左移')
                    moves.append(f'第{o.index + 1}帧' + '、'.join(d) +
                                 f'约 {abs(dx) if abs(dx) >= abs(dy) else abs(dy):.0f} 像素')
            if o.bbox:
                prev = o.bbox

        lights = [o.light_state for o in obs if o.light_state]
        light_change = ''
        if len(set(lights)) > 1:
            seq = '→'.join({'red': '红', 'yellow': '黄', 'green': '绿'}.get(str(x).lower(),
                                                                    str(x)) for x in lights)
            light_change = f'信号灯在多帧间发生变化（{seq}）'

        head = f'逐帧比对：共 {len(obs)} 帧'
        if moves:
            head += '，' + '，'.join(moves[:4])
        else:
            head += '，车辆位置无明显位移'
        if light_change:
            head += '；' + light_change
        return head + '。'

    # ------------------------------------------------------------------
    # 内部：小工具
    # ------------------------------------------------------------------
    @staticmethod
    def _vehicle_phrase(vehicle: Dict[str, Any]) -> str:
        color = vehicle.get('color') or ''
        cls = vehicle.get('class_name') or ''
        cls_cn = {'car': '轿车', 'truck': '货车', 'bus': '客车', 'motorcycle': '摩托车',
                  'bicycle': '自行车', 'person': '行人'}.get(str(cls).lower(), cls)
        if color and cls_cn:
            return f'一辆{color}{cls_cn}'
        if cls_cn:
            return f'一辆{cls_cn}'
        if vehicle.get('plate_number'):
            return f'车牌 {vehicle["plate_number"]} 的车辆'
        return ''

    def _adjust_severity(self, base: str, vehicle, scene, evidence) -> str:
        """上调一档的两种情形，均为本模块自定阈值（出处同 _SEVERITY_BY_TYPE 注释）：
            ① 实测速度 ≥ 限速 × 1.5（1.5 为自定，非交规）
            ② evidence['pedestrian_in_lane'] is True（涉及行人）
        缺限速或速度时不上调，也不假装算出来。
        """
        order = ['低', '中', '高']
        if base not in order:
            base = '中'
        idx = order.index(base)

        try:
            sp = evidence.get('avg_speed')
            if sp is None:
                sp = vehicle.get('speed')
            lim = evidence.get('speed_limit') or scene.get('speed_limit')
            if sp is not None and lim is not None and float(lim) > 0:
                if float(sp) >= float(lim) * 1.5:
                    idx = min(len(order) - 1, idx + 1)
        except (TypeError, ValueError):
            pass

        if evidence.get('pedestrian_in_lane') is True:
            idx = min(len(order) - 1, idx + 1)

        return order[idx]
