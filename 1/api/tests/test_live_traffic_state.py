import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.live_state import LiveTrafficState  # noqa: E402


def test_live_state_counts_tracked_vehicle_crossing_with_source_metadata():
    state = LiveTrafficState(window_s=60)
    scene = {
        "frame_width": 1280,
        "frame_height": 720,
        "lane_lines": [
            [[300, 700], [300, 100]],
            [[500, 700], [500, 100]],
            [[700, 700], [700, 100]],
        ],
        "stop_line_y": 300,
    }

    for frame_id, bottom_y in enumerate((330, 320, 310, 300, 290), 1):
        state.ingest(
            tracked_vehicles={7: {
                "track_id": 7,
                "class_name": "car",
                "confidence": 0.95,
                "bbox": [350, bottom_y - 20, 370, bottom_y],
                "speed": 20,
            }},
            scene=scene,
            source_type="carla",
            camera_id="camera-A",
            frame_id=frame_id,
            ts=frame_id * 0.5,
        )

    snapshot = state.snapshot(ts=2.5)
    assert snapshot["source_type"] == "carla"
    assert snapshot["camera_id"] == "camera-A"
    assert snapshot["tracked_vehicle_count"] == 1
    assert state._last["observations"][0].camera_id == "camera-A"
    assert snapshot["world_state"]["fusion"]["mode"] == "single"
    assert snapshot["world_state"]["coordinate_frame"]["unit"] == "px"
    assert snapshot["world_state"]["road_users"][0]["track_key"] == "camera-A:track:7"

    assert len(snapshot["flow_counts"]) == 1
    assert snapshot["flow_counts"][0]["count"] == 1
    assert snapshot["flow_counts"][0]["validity"]["status"] == "degraded"
    assert len(snapshot["queue_metrics"]) == 1
    assert snapshot["queue_metrics"][0]["length_m"] is None
    assert snapshot["reason"]


def test_live_state_reports_uncomputable_when_scene_has_no_counting_line():
    state = LiveTrafficState()
    state.ingest(
        tracked_vehicles={}, scene={}, source_type="video",
        camera_id="video-A", frame_id=10, ts=1.0,
    )

    snapshot = state.snapshot(ts=1.0)
    assert snapshot["flow_status"] == "uncomputable"
    assert "停止线" in snapshot["reason"]
    assert snapshot["flow_counts"] == []


def test_live_snapshot_reports_only_the_latest_window():
    state = LiveTrafficState(window_s=10)
    scene = {"frame_width": 100, "frame_height": 100, "stop_line_y": 50}
    for frame_id, (ts, y) in enumerate(((1, 60), (2, 40), (11, 60), (12, 40)), 1):
        state.ingest({frame_id: {
            "track_id": frame_id, "class_name": "car", "confidence": 0.9,
            "bbox": [20, y - 5, 30, y],
        }}, scene, "video", "cam-1", frame_id, ts)

    snapshot = state.snapshot(ts=12)
    assert len(snapshot["flow_counts"]) == 1
    assert snapshot["flow_counts"][0]["window_start"] == 10
