# -*- coding: utf-8 -*-
r"""交通状态数据契约单测（TDD 第一批）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_contracts.py -v

不依赖数据库、不依赖 cv2、不读文件。
"""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.contracts import (  # noqa: E402
    CameraCalibration,
    CountingLine,
    DelayMetric,
    ExperimentRun,
    IntersectionGeometry,
    Lane,
    MetricStatus,
    MovementCount,
    Phase,
    Point2D,
    QualityFlag,
    QueueMetric,
    SignalPlan,
    TrackObservation,
    Validity,
    to_jsonable,
)


# ----------------------------------------------------------------------
# Validity：状态必须显式，UNCOMPUTABLE 必须给原因
# ----------------------------------------------------------------------
def test_uncomputable_requires_reason():
    with pytest.raises(ValueError):
        Validity(MetricStatus.UNCOMPUTABLE)


def test_uncomputable_with_reason_serializes():
    v = Validity(MetricStatus.UNCOMPUTABLE, reason="no counting lines")
    d = v.to_dict()
    assert d["status"] == "uncomputable"
    assert d["reason"] == "no counting lines"
    assert d["confidence"] == 0.0


def test_confidence_out_of_range_rejected():
    with pytest.raises(ValueError):
        Validity(MetricStatus.OK, confidence=1.5)
    with pytest.raises(ValueError):
        Validity(MetricStatus.OK, confidence=-0.1)


def test_flags_are_serialized_as_strings():
    v = Validity(MetricStatus.DEGRADED, confidence=0.4,
                 flags=(QualityFlag.UNCALIBRATED, QualityFlag.LOW_CONFIDENCE))
    d = v.to_dict()
    assert d["flags"] == ["uncalibrated", "low_confidence"]


# ----------------------------------------------------------------------
# CameraCalibration：没有矩阵不许说已标定
# ----------------------------------------------------------------------
def test_calibrated_without_homography_rejected():
    with pytest.raises(ValueError):
        CameraCalibration(camera_id="cam", frame_width=1280, frame_height=720,
                          method="ground_points", calibrated=True, confidence=0.9)


def test_uncalibrated_is_degraded_not_ok():
    cal = CameraCalibration.uncalibrated("cam", 1280, 720)
    assert cal.calibrated is False
    assert cal.method == "none"
    v = cal.validity()
    assert v.status == MetricStatus.DEGRADED
    assert QualityFlag.UNCALIBRATED in v.flags


def test_calibrated_confidence_from_rms():
    cal = CameraCalibration(
        camera_id="cam", frame_width=1280, frame_height=720,
        method="ground_points",
        homography_px_to_ground=(1, 0, 0, 0, 1, 0, 0, 0, 1),
        rms_m=0.5, calibrated=True, confidence=0.9,
    )
    assert cal.validity().status == MetricStatus.OK
    assert cal.validity().confidence == pytest.approx(0.9)


# ----------------------------------------------------------------------
# Lane / CountingLine / IntersectionGeometry
# ----------------------------------------------------------------------
def _lane():
    return Lane(
        lane_id="N_through_1", approach_id="N", movement="through",
        polygon=(Point2D(0, 0), Point2D(10, 0), Point2D(10, 100), Point2D(0, 100)),
        width_m=3.5, validated=True, coordinate_space="ground",
    )


def test_lane_contains_point():
    lane = _lane()
    assert lane.contains(Point2D(5, 50)) is True
    assert lane.contains(Point2D(15, 50)) is False


def test_lane_without_polygon_returns_none():
    lane = Lane(lane_id="L", approach_id="N", movement="through")
    assert lane.contains(Point2D(1, 1)) is None


def test_geometry_without_counting_lines_is_uncomputable():
    geom = IntersectionGeometry(intersection_id="I1", lanes=(), counting_lines=())
    v = geom.validity_for_flow(calibration=None)
    assert v.status == MetricStatus.UNCOMPUTABLE
    assert v.reason


def test_image_space_line_without_calibration_is_degraded():
    line = CountingLine(
        line_id="C1", approach_id="N",
        a=Point2D(0, 300), b=Point2D(100, 300),
        coordinate_space="image",
    )
    geom = IntersectionGeometry(intersection_id="I1", lanes=(_lane(),),
                                counting_lines=(line,))
    v = geom.validity_for_flow(calibration=None)
    assert v.status == MetricStatus.DEGRADED
    assert QualityFlag.UNCALIBRATED in v.flags


# ----------------------------------------------------------------------
# TrackObservation
# ----------------------------------------------------------------------
def _obs(**kw):
    base = dict(track_id=1, ts=1.0, frame_id=10, class_name="car",
                bbox=(0.0, 0.0, 10.0, 20.0), confidence=0.9)
    base.update(kw)
    return TrackObservation(**base)


def test_track_observation_point_supports_ground_and_image():
    o = _obs(ground_xy=Point2D(1, 2))
    assert o.point("ground") == Point2D(1, 2)
    assert o.point("image") is None


def test_track_observation_contact_point_is_bbox_bottom_center():
    o = _obs()
    p = o.contact_point()
    assert (p.x, p.y) == (5.0, 20.0)


def test_track_observation_rejects_bad_bbox():
    with pytest.raises(ValueError):
        _obs(bbox=(0, 0, 10))


def test_track_observation_confidence_clamped():
    with pytest.raises(ValueError):
        _obs(confidence=1.2)


# ----------------------------------------------------------------------
# 指标契约
# ----------------------------------------------------------------------
def test_movement_count_serializes():
    mc = MovementCount(
        window_start=0.0, window_end=60.0, approach_id="N", lane_id="N_through_1",
        movement="through", count=12, valid_track_count=12, rejected_count=1,
        validity=Validity(MetricStatus.OK, confidence=0.9),
    )
    d = mc.to_dict()
    assert d["count"] == 12
    assert d["validity"]["status"] == "ok"
    json.dumps(d, ensure_ascii=False)


def test_queue_metric_uncalibrated_has_no_length():
    q = QueueMetric(
        ts=10.0, approach_id="N", lane_id="N_through_1", vehicles=3,
        length_m=None, method="count_only",
        validity=Validity(MetricStatus.DEGRADED, confidence=0.4,
                          flags=(QualityFlag.UNCALIBRATED,)),
    )
    d = q.to_dict()
    assert d["length_m"] is None
    assert d["validity"]["status"] == "degraded"


def test_delay_metric_kind_is_restricted():
    with pytest.raises(ValueError):
        DelayMetric(window_start=0, window_end=60, approach_id="N",
                    kind="average_delay", mean_s=1.0, sample_count=1,
                    validity=Validity(MetricStatus.OK))
    ok = DelayMetric(window_start=0, window_end=60, approach_id="N",
                     kind="stop_time", mean_s=1.0, sample_count=1,
                     validity=Validity(MetricStatus.OK))
    assert ok.to_dict()["kind"] == "stop_time"


# ----------------------------------------------------------------------
# SignalPlan
# ----------------------------------------------------------------------
def test_signal_plan_cycle_must_match_phases():
    p = Phase("P1", green_s=20, yellow_s=3, all_red_s=1,
              served_movements=(("N", "through"),))
    plan = SignalPlan("plan", phases=(p,), cycle_s=24)
    assert plan.validate().status == MetricStatus.OK
    bad = SignalPlan("bad", phases=(p,), cycle_s=99)
    v = bad.validate()
    assert v.status == MetricStatus.UNCOMPUTABLE
    assert v.reason


def test_phase_rejects_non_positive_duration():
    with pytest.raises(ValueError):
        Phase("P1", green_s=0, yellow_s=3, all_red_s=1, served_movements=())


# ----------------------------------------------------------------------
# ExperimentRun
# ----------------------------------------------------------------------
def test_experiment_run_is_json_serializable():
    run = ExperimentRun(
        run_id="r1", scenario_id="balanced", seed=1, warmup_s=120.0,
        duration_s=600.0, demand_vph=1200.0, perception_condition="degraded",
        method="corrected", plan_id="plan", metrics={"avg_delay_s": 12.3},
        status="completed",
    )
    text = json.dumps(run.to_dict(), ensure_ascii=False)
    assert "avg_delay_s" in text


def test_to_jsonable_handles_enum_and_tuple():
    assert to_jsonable(MetricStatus.OK) == "ok"
    assert to_jsonable((1, 2)) == [1, 2]
    assert to_jsonable(Point2D(1, 2)) == {"x": 1, "y": 2}
