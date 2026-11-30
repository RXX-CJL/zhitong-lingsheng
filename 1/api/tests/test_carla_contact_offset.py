import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import evaluate_carla_contact_offset as offset_eval

def _track_history(points):
    return [
        {"frame_id": index, "time": index * 0.2, "forward": forward, "right": right}
        for index, (forward, right) in enumerate(points)
    ]


def test_track_heading_estimator_uses_causal_ground_plane_track_history():
    history = _track_history([(0.0, 0.0), (0.4, 0.4), (0.8, 0.8), (1.2, 1.2), (1.6, 1.6)])
    result = offset_eval.estimate_track_heading(history, at_time=0.8)
    assert result["status"] == "estimated"
    assert result["heading_rad"] == pytest.approx(3.141592653589793 / 4)
    assert result["samples"] == 5


def test_track_heading_estimator_rejects_stationary_or_low_motion_tracks():
    history = _track_history([(3.0, 2.0), (3.01, 2.0), (3.0, 2.01), (3.0, 2.0), (3.0, 2.0)])
    result = offset_eval.estimate_track_heading(history, at_time=0.8)
    assert result["status"] == "low_motion"
    assert result["heading_rad"] is None


def test_track_heading_estimator_does_not_use_future_observations():
    history = _track_history([(0.0, 0.0), (0.4, 0.0), (0.8, 0.0), (1.2, 0.0), (1.6, 1.0)])
    result = offset_eval.estimate_track_heading(history, at_time=0.6)
    assert result["status"] == "estimated"
    assert result["heading_rad"] == pytest.approx(0.0)
    assert result["samples"] == 4


def test_track_heading_estimator_rejects_short_time_span():
    history = [
        {"frame_id": index, "time": index * 0.05, "forward": index * 0.2, "right": 0.0}
        for index in range(5)
    ]
    result = offset_eval.estimate_track_heading(history, at_time=0.2)
    assert result["status"] == "insufficient_duration"
    assert result["heading_rad"] is None



def test_ray_offset_without_heading_uses_half_length():
    corrected = offset_eval.ray_offset((10.0, 0.0), 4.5, 1.8, None)
    assert corrected == pytest.approx((12.25, 0.0))


def test_ray_offset_with_perpendicular_heading_uses_half_width():
    corrected = offset_eval.ray_offset((10.0, 0.0), 4.5, 1.8, 3.141592653589793 / 2)
    assert corrected == pytest.approx((10.9, 0.0))


def test_bbox_dimensions_from_actor_yaw():
    vertices = [
        {"x": x, "y": y, "z": z}
        for z in (0.0, 1.0)
        for x, y in ((-2.0, -1.0), (2.0, -1.0), (-2.0, 1.0), (2.0, 1.0))
    ]
    assert offset_eval.bbox_dimensions(vertices, 0.0) == pytest.approx((4.0, 2.0))


def test_class_key_maps_carla_blueprints():
    assert offset_eval.class_key("vehicle.tesla.model3") == "car"
    assert offset_eval.class_key("vehicle.carlamotors.carlacola") == "truck"
    assert offset_eval.class_key("vehicle.ninja") == "motorcycle"


def test_bbox_footprint_center_uses_four_lowest_vertices():
    vertices = [
        {"x": x, "y": y, "z": z}
        for z in (0.0, 1.5)
        for x, y in ((-2.0, -1.0), (2.0, -1.0), (-2.0, 1.0), (2.0, 1.0))
    ]
    assert offset_eval.bbox_footprint_center(vertices) == pytest.approx((0.0, 0.0))


def test_bbox_footprint_center_rejects_incomplete_geometry():
    assert offset_eval.bbox_footprint_center([{"x": 1, "y": 2, "z": 0}]) is None


def test_world_to_camera_local_matches_forward_right_axes():
    camera = {"x": 10.0, "y": 20.0, "yaw": 90.0}
    assert offset_eval.world_to_camera_local((10.0, 22.0), camera) == pytest.approx((2.0, 0.0))


def test_world_to_camera_local_requires_camera_pose():
    assert offset_eval.world_to_camera_local((1.0, 2.0), {"x": 0.0, "y": 0.0}) is None


def test_rectangle_polygon_area_matches_dimensions():
    polygon = offset_eval.rectangle_polygon((0.0, 0.0), 4.0, 2.0, 0.0)
    assert offset_eval.polygon_area(polygon) == pytest.approx(8.0)


def test_polygon_iou_for_identical_and_disjoint_squares():
    first = [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)]
    shifted = [(1.0, 0.0), (3.0, 0.0), (3.0, 2.0), (1.0, 2.0)]
    disjoint = [(3.0, 0.0), (5.0, 0.0), (5.0, 2.0), (3.0, 2.0)]
    assert offset_eval.polygon_iou(first, first) == pytest.approx(1.0)
    assert offset_eval.polygon_iou(first, shifted) == pytest.approx(1.0 / 3.0)
    assert offset_eval.polygon_iou(first, disjoint) == pytest.approx(0.0)
