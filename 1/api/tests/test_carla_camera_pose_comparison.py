import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import compare_carla_camera_poses as comparison


def _write(path: Path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_summarize_run_extracts_camera_and_far_actor(tmp_path):
    _write(tmp_path / "run.json", {
        "run_id": "camera-test",
        "camera": {
            "source": "scene",
            "geom": {
                "x": -10, "y": -20, "z": 8, "pitch": -30, "yaw": 202,
                "roll": 0, "width": 960, "height": 540, "fov": 90,
            },
        },
    })
    _write(tmp_path / "projected_bbox_iou_eval.json", {
        "comparisons": {
            "0.1": {
                "summary": {"vehicle": {"precision": 0.95, "recall": 0.9, "f1": 0.924, "tp": 90, "fp": 5, "fn": 10}},
                "per_actor": {
                    "1": {"blueprint": "vehicle.tesla.model3", "median_depth_m": 20, "recall": 1.0},
                    "2": {"blueprint": "vehicle.carlamotors.carlacola", "median_depth_m": 55, "recall": 0.8},
                },
            }
        }
    })
    _write(tmp_path / "contact_offset_eval.json", {
        "summary": {
            "raw_bottom_center": {"samples": 100, "median_error_m": 1.5, "p90_error_m": 1.8},
            "predicted_class_prior_half_scale_no_heading": {"median_error_m": 0.45, "p90_error_m": 0.7},
        }
    })
    _write(tmp_path / "world_projection_eval.json", {
        "track_speed_regression": {
            "1->GT1": {
                "ground_truth_trajectory_speed_mps": 5.0,
                "relative_error_pct_vs_ground_truth_trajectory": 2.0,
            }
        }
    })

    result = comparison.summarize_run(tmp_path)

    assert result["run_id"] == "camera-test"
    assert result["camera_pose"]["z"] == 8
    assert result["vehicle_detection"]["f1"] == 0.924
    assert result["farthest_actor"]["blueprint"] == "vehicle.carlamotors.carlacola"
    assert result["contact_offset"]["scaled_half_prior_median_error_m"] == 0.45
    assert result["speed_error_pct"] == 2.0


def test_render_markdown_includes_pose_and_metrics():
    record = {
        "run_id": "camera-test",
        "camera_pose": {"x": -10, "y": -20, "z": 8, "pitch": -30, "yaw": 202},
        "vehicle_detection": {"precision": 0.95, "recall": 0.9, "f1": 0.924},
        "farthest_actor": {"blueprint": "vehicle.truck", "recall": 0.8},
        "contact_offset": {
            "raw_median_error_m": 1.5,
            "scaled_half_prior_median_error_m": 0.45,
            "scaled_half_prior_p90_error_m": 0.7,
        },
        "speed_error_pct": 2.0,
    }
    markdown = comparison.render_markdown([record], 0.1)
    assert "camera-test" in markdown
    assert "99.5%" not in markdown
    assert "vehicle.truck" in markdown
    assert "1.50 → 0.45 m" in markdown
