import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import evaluate_carla_world_projection as projection_eval


def test_tracker_trajectory_projection_uses_all_tracks_without_ground_truth_input():
    calls = []

    def unproject(u, v):
        calls.append((u, v))
        return (u / 10.0, v / 10.0)

    records = [
        {
            "frame_id": 12,
            "simulation_time": 0.6,
            "tracked_vehicles": [
                {"track_id": 7, "class_name": "car", "bbox": [10, 20, 30, 50]},
                {"id": 8, "class_name": "truck", "bbox": [40, 10, 60, 70]},
            ],
        }
    ]

    observations = projection_eval.project_tracker_trajectories(records, unproject)

    assert len(observations) == 2
    assert [item["track_id"] for item in observations] == ["7", "8"]
    assert observations[0]["tracker_forward_m"] == 2.0
    assert observations[0]["tracker_right_m"] == 5.0
    assert observations[1]["tracker_forward_m"] == 5.0
    assert observations[1]["tracker_right_m"] == 7.0
    assert calls == [(20.0, 50.0), (50.0, 70.0)]


def test_tracker_trajectory_projection_skips_invalid_or_unprojectable_boxes():
    def unproject(u, v):
        return None if u < 20 else (u, v)

    records = [
        {
            "frame_id": 1,
            "simulation_time": 0.0,
            "tracked_vehicles": [
                {"track_id": 1, "bbox": [1, 2, 3]},
                {"track_id": 2, "bbox": ["bad", 2, 30, 40]},
                {"track_id": 3, "bbox": [1, 2, 10, 40]},
                {"track_id": 4, "bbox": [20, 2, 40, 40]},
            ],
        }
    ]

    observations = projection_eval.project_tracker_trajectories(records, unproject)

    assert len(observations) == 1
    assert observations[0]["track_id"] == "4"
    assert observations[0]["tracker_forward_m"] == 30.0
    assert observations[0]["tracker_right_m"] == 40.0
