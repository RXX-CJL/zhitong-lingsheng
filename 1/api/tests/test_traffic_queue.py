# -*- coding: utf-8 -*-
r"""排队 / 停车时间指标单测（TDD 第二批）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_queue.py -v
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.contracts import (  # noqa: E402
    CameraCalibration,
    CountingLine,
    IntersectionGeometry,
    Lane,
    MetricStatus,
    Point2D as P,
    QualityFlag,
    TrackObservation,
)
from traffic.queue import QueueEstimator  # noqa: E402


def _geometry(validated=True):
    lane = Lane(
        lane_id="N_through_1", approach_id="N", movement="through",
        polygon=(P(0, 0), P(10, 0), P(10, 200), P(0, 200)),
        width_m=3.5, validated=validated, coordinate_space="ground",
    )
    stop = CountingLine(
        line_id="N_stop", approach_id="N", a=P(0, 100), b=P(10, 100),
        lane_id="N_through_1", coordinate_space="ground",
    )
    return IntersectionGeometry(
        intersection_id="I1", lanes=(lane,), counting_lines=(stop,),
        queue_zones={"N_through_1": lane.polygon},
        validated=True,
    )


def _calibrated():
    return CameraCalibration(
        camera_id="cam", frame_width=1280, frame_height=720,
        method="ground_points",
        homography_px_to_ground=(1, 0, 0, 0, 1, 0, 0, 0, 1),
        rms_m=0.5, calibrated=True, confidence=0.9,
    )


def _obs(track_id, ts, y, speed, confidence=0.9):
    return TrackObservation(
        track_id=track_id, ts=ts, frame_id=int(ts * 10), class_name="car",
        bbox=(4.0, 0.0, 6.0, 10.0), confidence=confidence,
        ground_xy=P(5, y), ground_confidence=0.9, speed_mps=speed,
    )


def _three_vehicles(estimator, t=1.0):
    for step in range(5):
        ts = t + step
        estimator.ingest([
            _obs(1, ts, 105, 0.0),
            _obs(2, ts, 112, 0.0),
            _obs(3, ts, 120, 0.0),
        ])
    return ts


# ----------------------------------------------------------------------
# 排队
# ----------------------------------------------------------------------
def test_queue_vehicles_and_length():
    est = QueueEstimator(_geometry(), _calibrated(),
                         stop_speed_mps=0.5, min_stop_s=3.0)
    ts = _three_vehicles(est)
    metrics = est.sample(ts)
    assert len(metrics) == 1
    m = metrics[0]
    assert m.lane_id == "N_through_1"
    assert m.vehicles == 3
    # 停止线在 y=100，最远排队车在 y=120 -> 20m
    assert m.length_m == pytest.approx(20.0, abs=1e-6)
    assert m.validity.status == MetricStatus.OK


def test_moving_vehicle_not_queued():
    est = QueueEstimator(_geometry(), _calibrated(),
                         stop_speed_mps=0.5, min_stop_s=3.0)
    for step in range(5):
        ts = 1.0 + step
        est.ingest([
            _obs(1, ts, 105, 0.0),
            _obs(2, ts, 112, 0.0),
            _obs(3, ts, 120, 8.0),   # 行驶中
        ])
    metrics = est.sample(ts)
    assert metrics[0].vehicles == 2
    assert metrics[0].length_m == pytest.approx(12.0, abs=1e-6)


def test_short_stop_not_queued():
    est = QueueEstimator(_geometry(), _calibrated(),
                         stop_speed_mps=0.5, min_stop_s=3.0)
    est.ingest([_obs(1, 1.0, 105, 0.0)])
    est.ingest([_obs(1, 2.0, 105, 0.0)])
    metrics = est.sample(2.0)
    assert metrics[0].vehicles == 0


def test_uncalibrated_length_is_none_and_degraded():
    est = QueueEstimator(_geometry(), calibration=None,
                         stop_speed_mps=0.5, min_stop_s=3.0)
    ts = _three_vehicles(est)
    metrics = est.sample(ts)
    assert metrics[0].vehicles == 3
    assert metrics[0].length_m is None
    assert metrics[0].validity.status == MetricStatus.DEGRADED
    assert QualityFlag.UNCALIBRATED in metrics[0].validity.flags


def test_unvalidated_lane_is_degraded():
    est = QueueEstimator(_geometry(validated=False), _calibrated())
    ts = _three_vehicles(est)
    metrics = est.sample(ts)
    assert metrics[0].validity.status == MetricStatus.DEGRADED


# ----------------------------------------------------------------------
# 停车时间
# ----------------------------------------------------------------------
def test_stop_time_metric_mean():
    est = QueueEstimator(_geometry(), _calibrated(),
                         stop_speed_mps=0.5, min_stop_s=3.0)
    ts = _three_vehicles(est)
    est.sample(ts)
    delays = est.stop_time_metrics(ts, window_s=60.0)
    assert len(delays) == 1
    d = delays[0]
    assert d.kind == "stop_time"
    assert d.sample_count == 3
    assert d.mean_s == pytest.approx(4.0, abs=1e-6)


def test_stop_time_metric_requires_lane_geometry():
    est = QueueEstimator(_geometry(validated=False), _calibrated())
    ts = _three_vehicles(est)
    est.sample(ts)
    delays = est.stop_time_metrics(ts, window_s=60.0)
    assert len(delays) == 1
    assert delays[0].validity.status == MetricStatus.DEGRADED
