# -*- coding: utf-8 -*-
r"""车道级流量计数单测（TDD 第一批）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_flow.py -v

纯标准库，不依赖数据库/视频。
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.contracts import (  # noqa: E402
    CountingLine,
    IntersectionGeometry,
    Lane,
    MetricStatus,
    Point2D as P,
    QualityFlag,
    TrackObservation,
)
from traffic.flow_counter import FlowCounter  # noqa: E402


def _geometry(validated=True, line_direction="pos_to_neg", image_space=False):
    if image_space:
        lane = Lane(
            lane_id="N_through_1", approach_id="N", movement="through",
            polygon=(P(0, 0), P(100, 0), P(100, 720), P(0, 720)),
            validated=validated, coordinate_space="image",
        )
        line = CountingLine(
            line_id="N_count", approach_id="N",
            a=P(0, 300), b=P(100, 300),
            lane_id="N_through_1", allowed_direction=line_direction,
            coordinate_space="image",
        )
    else:
        lane = Lane(
            lane_id="N_through_1", approach_id="N", movement="through",
            polygon=(P(0, 0), P(10, 0), P(10, 200), P(0, 200)),
            width_m=3.5, validated=validated, coordinate_space="ground",
        )
        line = CountingLine(
            line_id="N_count", approach_id="N",
            a=P(0, 100), b=P(10, 100),
            lane_id="N_through_1", allowed_direction=line_direction,
            coordinate_space="ground",
        )
    return IntersectionGeometry(
        intersection_id="I1", lanes=(lane,), counting_lines=(line,),
        validated=True,
    )


def _obs(track_id, ts, y, confidence=0.9, image=False, frame_id=1):
    kw = dict(track_id=track_id, ts=ts, frame_id=frame_id, class_name="car",
              bbox=(4.0, 0.0, 6.0, 10.0), confidence=confidence)
    if image:
        kw["image_xy"] = P(50, y)
    else:
        kw["ground_xy"] = P(5, y)
    return TrackObservation(**kw)


def _cross_once(counter, track_id=1, t0=1.0, t1=3.0, start=120, end=80):
    counter.ingest([_obs(track_id, t0, start)])
    return counter.ingest([_obs(track_id, t1, end)])


# ----------------------------------------------------------------------
# 基本穿越
# ----------------------------------------------------------------------
def test_crossing_counted_once_with_lane_and_movement():
    counter = FlowCounter(_geometry())
    events = _cross_once(counter)
    assert len(events) == 1
    ev = events[0]
    assert ev.track_id == 1
    assert ev.line_id == "N_count"
    assert ev.direction == "pos_to_neg"
    assert ev.approach_id == "N"
    assert ev.lane_id == "N_through_1"
    assert ev.confidence > 0.5

    counts = counter.snapshot()
    assert len(counts) == 1
    mc = counts[0]
    assert mc.count == 1
    assert mc.movement == "through"
    assert mc.validity.status == MetricStatus.OK


def test_same_track_does_not_count_again():
    counter = FlowCounter(_geometry())
    _cross_once(counter)
    events = counter.ingest([_obs(1, 5.0, 60)])
    assert events == []
    assert sum(c.count for c in counter.snapshot()) == 1


def test_reverse_crossing_rejected():
    counter = FlowCounter(_geometry(line_direction="pos_to_neg"))
    counter.ingest([_obs(2, 1.0, 80)])          # 负侧
    events = counter.ingest([_obs(2, 3.0, 120)])  # 负 -> 正，反向
    assert events == []
    assert counter.rejected_count == 1
    assert sum(c.count for c in counter.snapshot()) == 0


def test_bidirectional_line_accepts_both_directions():
    counter = FlowCounter(_geometry(line_direction=None))
    _cross_once(counter, track_id=1, start=120, end=80)
    _cross_once(counter, track_id=2, start=80, end=120)
    assert sum(c.count for c in counter.snapshot()) == 2


def test_jitter_near_line_does_not_double_count():
    counter = FlowCounter(_geometry(), dedupe_s=2.0)
    counter.ingest([_obs(3, 1.0, 120)])
    counter.ingest([_obs(3, 2.0, 80)])          # 穿越
    counter.ingest([_obs(3, 2.5, 101)])         # 抖动回另一侧
    counter.ingest([_obs(3, 2.7, 99)])          # 又穿回来
    assert sum(c.count for c in counter.snapshot()) == 1


# ----------------------------------------------------------------------
# 轨迹 ID 切换接力
# ----------------------------------------------------------------------
def test_track_switch_inherits_counted_state():
    counter = FlowCounter(_geometry(), track_switch_link=True)
    _cross_once(counter, track_id=1, t0=1.0, t1=3.0, start=120, end=80)
    # 同一辆车丢 ID 后以 track 2 出现在附近，并继续向前
    events = counter.ingest([_obs(2, 4.0, 78)])
    assert events == []                          # 新轨迹还没有自己的首次侧值
    assert counter.track_links == [(2, 1)]       # 已判定为接力
    # 即使它再往前穿过线，也不应重复计数
    events = counter.ingest([_obs(2, 5.0, 60)])
    assert events == []
    assert sum(c.count for c in counter.snapshot()) == 1


def test_ambiguous_track_switch_does_not_link():
    counter = FlowCounter(_geometry(), track_switch_link=True)
    counter.ingest([_obs(1, 1.0, 120)])
    counter.ingest([_obs(1, 2.0, 80)])
    counter.ingest([_obs(4, 1.0, 118)])
    counter.ingest([_obs(4, 2.0, 82)])
    # 两条轨迹都停在附近，新轨迹无法唯一判断 -> 不接力
    counter.ingest([_obs(5, 3.0, 80)])
    assert counter.track_links == []


# ----------------------------------------------------------------------
# 分窗口
# ----------------------------------------------------------------------
def test_snapshot_groups_by_window():
    counter = FlowCounter(_geometry(), window_s=60.0)
    _cross_once(counter, track_id=1, t0=10.0, t1=10.5, start=120, end=80)
    _cross_once(counter, track_id=2, t0=70.0, t1=70.5, start=120, end=80)
    counts = sorted(counter.snapshot(), key=lambda c: c.window_start)
    assert [c.window_start for c in counts] == [0.0, 60.0]
    assert [c.count for c in counts] == [1, 1]


# ----------------------------------------------------------------------
# 未标定 / 缺车道
# ----------------------------------------------------------------------
def test_image_space_without_calibration_is_degraded_but_counts():
    counter = FlowCounter(_geometry(image_space=True), calibration=None)
    counter.ingest([_obs(1, 1.0, 320, image=True)])
    events = counter.ingest([_obs(1, 3.0, 280, image=True)])
    assert len(events) == 1
    mc = counter.snapshot()[0]
    assert mc.count == 1
    assert mc.validity.status == MetricStatus.DEGRADED
    assert QualityFlag.UNCALIBRATED in mc.validity.flags


def test_unvalidated_lane_outputs_unknown_movement():
    counter = FlowCounter(_geometry(validated=False))
    counter.ingest([_obs(1, 1.0, 120)])
    counter.ingest([_obs(1, 3.0, 80)])
    mc = counter.snapshot()[0]
    assert mc.lane_id is None
    assert mc.movement == "unknown"
    assert mc.validity.status == MetricStatus.DEGRADED
    assert QualityFlag.NO_LANE_GEOMETRY in mc.validity.flags


# ----------------------------------------------------------------------
# 导出
# ----------------------------------------------------------------------
def test_export_csv_has_required_columns(tmp_path):
    counter = FlowCounter(_geometry())
    _cross_once(counter)
    path = tmp_path / "flow.csv"
    counter.export_csv(str(path))
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1
    for col in ("window_start", "window_end", "approach_id", "lane_id",
                "movement", "count", "valid_track_count", "rejected_count",
                "status", "confidence", "flags"):
        assert col in rows[0]
    assert rows[0]["count"] == "1"
