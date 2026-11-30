import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.contracts import CameraCalibration, Point2D, TrackObservation  # noqa: E402
from traffic.world_state import build_single_camera_world_state  # noqa: E402


def _observation(track_id=7, ground_xy=None, camera_id="north-cam"):
    return TrackObservation(
        track_id=track_id,
        ts=1.25,
        frame_id=25,
        class_name="car",
        bbox=(10, 20, 30, 40),
        confidence=0.93,
        ground_xy=ground_xy,
        image_xy=Point2D(20, 40),
        ground_confidence=0.8 if ground_xy else 0.0,
        speed_mps=3.2,
        camera_id=camera_id,
    )


def _calibration():
    return CameraCalibration(
        camera_id="north-cam",
        frame_width=1280,
        frame_height=720,
        method="test_identity",
        homography_px_to_ground=(1, 0, 0, 0, 1, 0, 0, 0, 1),
        rms_m=0.1,
        calibrated=True,
        confidence=0.8,
    )


def test_world_state_keeps_camera_scoped_identity_and_unknown_uncertainty():
    state = build_single_camera_world_state(
        source_type="carla",
        camera_id="north-cam",
        frame_id=25,
        ts=1.25,
        time_source="media",
        observations=[_observation(ground_xy=Point2D(12.5, 4.0))],
        calibration=_calibration(),
        traffic={"flow_status": "degraded"},
    )

    assert state["schema"] == "intersection_world_state"
    assert state["fusion"]["mode"] == "single"
    assert state["clock"] == "media"
    assert state["coordinate_frame"]["id"] == "camera_ground_local"
    assert state["road_users"][0]["track_key"] == "north-cam:track:7"
    assert state["road_users"][0]["position"] == {"x": 12.5, "y": 4.0}
    assert state["road_users"][0]["position_uncertainty_m"] is None
    assert state["road_users"][0]["localization_confidence"] is None
    assert state["cameras"][0]["calibration_confidence"] == 0.8
    assert state["road_users"][0]["heading_rad"] is None
    assert state["signals"]["status"] == "not_mapped"
    assert state["traffic"]["flow_status"] == "degraded"
    assert "CROSS_CAMERA_FUSION_INACTIVE" in state["quality"]["flags"]


def test_world_state_does_not_invent_metric_position_without_calibration():
    state = build_single_camera_world_state(
        source_type="camera",
        camera_id="north-cam",
        frame_id=26,
        ts=2.0,
        time_source="arrival",
        observations=[_observation(ground_xy=Point2D(12.5, 4.0))],
        calibration=None,
    )

    user = state["road_users"][0]
    assert state["coordinate_frame"]["id"] == "image_pixel"
    assert state["coordinate_frame"]["unit"] == "px"
    assert user["position"] is None
    assert user["image_position"] == {"x": 20.0, "y": 40.0}
    assert user["localization_confidence"] is None
    assert state["quality"]["status"] == "uncomputable"
    assert "UNCALIBRATED" in state["quality"]["flags"]


def test_world_state_namespaces_duplicate_local_ids_by_camera():
    left = _observation(track_id=7, ground_xy=Point2D(1, 2))
    right = _observation(track_id=7, ground_xy=Point2D(3, 4), camera_id="south-cam")
    state = build_single_camera_world_state(
        source_type="camera",
        camera_id="north-cam",
        frame_id=27,
        ts=3.0,
        observations=[left, right],
        calibration=_calibration(),
    )

    assert [item["track_key"] for item in state["road_users"]] == [
        "north-cam:track:7", "south-cam:track:7"
    ]
