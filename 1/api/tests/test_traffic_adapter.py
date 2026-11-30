# -*- coding: utf-8 -*-
r"""现有 tracker / scene_annotation → 新契约的适配器单测。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_adapter.py -v
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.adapter import (  # noqa: E402
    _speed_mps_from_vehicle,
    calibration_from_scene,
    flow_counter_for_scene,
    geometry_from_scene,
    observations_from_tracked_vehicles,
)
from traffic.contracts import (  # noqa: E402
    CameraCalibration,
    MetricStatus,
    Point2D,
    QualityFlag,
    TrackObservation,
)


def _scene():
    return {
        "frame_width": 1280,
        "frame_height": 720,
        "lane_lines": [
            [[300, 700], [300, 100]],
            [[500, 700], [500, 100]],
            [[700, 700], [700, 100]],
        ],
        "stop_line_y": 300,
    }


def _identity_calibration():
    return CameraCalibration(
        camera_id="cam", frame_width=1280, frame_height=720,
        method="ground_points",
        homography_px_to_ground=(1, 0, 0, 0, 1, 0, 0, 0, 1),
        rms_m=0.0, calibrated=True, confidence=0.9,
    )


# ----------------------------------------------------------------------
# 场景几何
# ----------------------------------------------------------------------
def test_geometry_from_scene_builds_lanes_and_counting_line():
    geom = geometry_from_scene(_scene())
    assert len(geom.lanes) == 2
    assert len(geom.counting_lines) == 1
    assert geom.counting_lines[0].coordinate_space == "image"
    assert geom.counting_lines[0].allowed_direction is None
    v = geom.validity_for_flow(calibration=None)
    assert v.status == MetricStatus.DEGRADED
    assert QualityFlag.UNCALIBRATED in v.flags


def test_geometry_without_stop_line_is_uncomputable():
    scene = _scene()
    scene.pop("stop_line_y")
    geom = geometry_from_scene(scene)
    assert geom.counting_lines == ()
    v = geom.validity_for_flow(calibration=None)
    assert v.status == MetricStatus.UNCOMPUTABLE


def test_geometry_with_stop_line_only_has_no_lanes():
    scene = {"frame_width": 1280, "frame_height": 720, "stop_line_y": 400}
    geom = geometry_from_scene(scene)
    assert geom.lanes == ()
    assert len(geom.counting_lines) == 1
    v = geom.validity_for_flow(calibration=None)
    assert v.status == MetricStatus.DEGRADED
    assert QualityFlag.NO_LANE_GEOMETRY in v.flags


# ----------------------------------------------------------------------
# 标定
# ----------------------------------------------------------------------
def test_calibration_uncalibrated_without_params():
    cal = calibration_from_scene({"frame_width": 1280, "frame_height": 720})
    assert cal.calibrated is False
    assert cal.method == "none"


# ----------------------------------------------------------------------
# tracker → TrackObservation
# ----------------------------------------------------------------------
def test_observations_project_bottom_center_to_ground():
    vehicles = [{
        "track_id": 7,
        "bbox": [100, 200, 140, 260],
        "confidence": 0.8,
        "class_name": "car",
        "speed": 10.0,
        "history": [{"timestamp": 1.5, "center": [120, 230]}],
    }]
    obs = observations_from_tracked_vehicles(
        vehicles, calibration=_identity_calibration(), frame_id=1)
    assert len(obs) == 1
    o = obs[0]
    assert o.track_id == 7
    assert o.ts == pytest.approx(1.5)
    assert o.image_xy == Point2D(120.0, 260.0)
    assert o.ground_xy == Point2D(120.0, 260.0)
    assert o.speed_mps is None       # 没有场景 ppm，不伪造米/秒


def test_observations_without_calibration_have_no_ground_point():
    obs = observations_from_tracked_vehicles(
        [{"track_id": 1, "bbox": [0, 0, 10, 20], "confidence": 0.5}],
        calibration=None, frame_id=1)
    assert obs[0].ground_xy is None
    assert obs[0].image_xy == Point2D(5.0, 20.0)
    assert QualityFlag.UNCALIBRATED in obs[0].flags


class _DummySpeedCalibrator:
    calibrated = True

    def px_speed_to_kmh(self, px_speed, y):
        return float(px_speed) * 3.6


def test_speed_conversion_uses_passed_calibrator():
    # 36 km/h = 10 m/s；适配器只应复用传入的校准器，不应每辆车新建
    got = _speed_mps_from_vehicle(
        {"speed": 10.0}, _DummySpeedCalibrator(), True, [0, 0, 10, 20])
    assert got == pytest.approx(10.0)


# ----------------------------------------------------------------------
# 适配器 + 流量计数闭环
# ----------------------------------------------------------------------
def test_flow_counter_for_scene_counts_image_crossing():
    counter = flow_counter_for_scene(_scene())
    counter.ingest([TrackObservation(
        track_id=1, ts=1.0, frame_id=1, class_name="car",
        bbox=(350, 0, 370, 320), confidence=0.9,
        image_xy=Point2D(360, 320),
    )])
    events = counter.ingest([TrackObservation(
        track_id=1, ts=3.0, frame_id=2, class_name="car",
        bbox=(350, 0, 370, 280), confidence=0.9,
        image_xy=Point2D(360, 280),
    )])
    assert len(events) == 1
    assert counter.snapshot()[0].count == 1
