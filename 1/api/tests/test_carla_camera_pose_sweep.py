import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_carla_camera_pose_sweep as sweep


def test_generate_factorial_grid_returns_all_unique_combinations():
    base = {
        "camera": {
            "transform": {
                "location": {"x": 1, "y": 2, "z": 3},
                "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
            }
        }
    }
    poses = sweep.generate_factorial_grid(base, [5.7, 8.0], [-20, -30], [180, 202], [0, 2.5])
    assert len(poses) == 16
    assert len({pose["pose_id"] for pose in poses}) == 16
    assert poses[0]["location"] == {"x": 1.0, "y": 2.0, "z": 5.7}
    assert poses[-1]["location"]["y"] == 4.5


def test_build_pose_scene_config_changes_only_camera_transform_and_adds_provenance():
    base = {
        "format": "carla_creator_workshop_scene_v2",
        "map": "Town10HD_Opt",
        "camera": {
            "fov": 90,
            "transform": {
                "location": {"x": 1, "y": 2, "z": 3},
                "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
            },
        },
        "vehicles": [{"blueprint": "vehicle.tesla.model3", "autopilot": True}],
    }
    pose = {
        "pose_id": "test_pose",
        "label": "Test",
        "location": {"x": -10, "y": -20, "z": 8},
        "rotation": {"pitch": -30, "yaw": 202.3, "roll": 0},
    }

    result = sweep.build_pose_scene_config(base, pose)

    assert result["camera"]["transform"]["location"]["z"] == 8.0
    assert result["camera"]["transform"]["rotation"]["yaw"] == 202.3
    assert result["vehicles"] == base["vehicles"]
    assert base["camera"]["transform"]["location"]["z"] == 3
    assert "camera_pose_sweep" not in base

def test_track_continuity_penalizes_fragmented_actor_tracks_and_reports_purity():
    projection = {
        "track_to_actor": {
            "10": {"actor_id": 1, "matched_observations": 60, "dominant_actor_observations": 60},
            "11": {"actor_id": 1, "matched_observations": 20, "dominant_actor_observations": 18},
            "12": {"actor_id": 2, "matched_observations": 80, "dominant_actor_observations": 80},
        }
    }
    bbox_iou = {
        "comparisons": {
            "0.1": {
                "per_actor": {
                    "1": {"gt_frames": 100},
                    "2": {"gt_frames": 100},
                }
            }
        }
    }

    result = sweep.track_continuity_metrics(projection, bbox_iou)

    assert result["track_continuity"] == 0.7
    assert result["track_id_purity"] == 158 / 160
    assert result["actors_with_multiple_track_ids"] == 1


def test_pareto_front_keeps_non_dominated_camera_poses():
    rows = [
        {
            "pose_id": "balanced",
            "vehicle_recall": 0.95,
            "farthest_actor_recall": 0.90,
            "track_id_purity": 1.0,
            "track_continuity": 0.90,
            "heading_coverage": 0.85,
            "footprint_iou_estimated_heading": 0.68,
            "contact_error_corrected_median_m": 0.45,
        },
        {
            "pose_id": "high_recall",
            "vehicle_recall": 0.99,
            "farthest_actor_recall": 1.0,
            "track_id_purity": 1.0,
            "track_continuity": 0.80,
            "heading_coverage": 0.80,
            "footprint_iou_estimated_heading": 0.66,
            "contact_error_corrected_median_m": 0.50,
        },
        {
            "pose_id": "dominated",
            "vehicle_recall": 0.90,
            "farthest_actor_recall": 0.80,
            "track_id_purity": 0.95,
            "track_continuity": 0.80,
            "heading_coverage": 0.70,
            "footprint_iou_estimated_heading": 0.60,
            "contact_error_corrected_median_m": 0.60,
        },
    ]

    assert set(sweep.pareto_front(rows)) == {"balanced", "high_recall"}


def test_pareto_front_excludes_runs_with_missing_objectives():
    row = {
        "pose_id": "no_motion",
        "vehicle_recall": 1.0,
        "farthest_actor_recall": 1.0,
        "track_id_purity": 1.0,
        "track_continuity": 1.0,
        "heading_coverage": None,
        "footprint_iou_estimated_heading": None,
        "contact_error_corrected_median_m": 0.2,
    }
    assert sweep.pareto_front([row]) == []


def test_validate_pose_definitions_normalizes_numbers_and_rejects_non_finite_values():
    poses = [{
        "pose_id": "valid_pose",
        "location": {"x": "1", "y": 2, "z": 8},
        "rotation": {"pitch": -30, "yaw": 202.3},
    }]
    result = sweep.validate_pose_definitions(poses)
    assert result[0]["location"] == {"x": 1.0, "y": 2.0, "z": 8.0}
    assert result[0]["rotation"] == {"pitch": -30.0, "yaw": 202.3, "roll": 0.0}
    poses[0]["location"]["z"] = float("nan")
    try:
        sweep.validate_pose_definitions(poses)
    except ValueError as exc:
        assert "有限数值" in str(exc)
    else:
        raise AssertionError("non-finite camera coordinates must be rejected")


def test_write_progress_artifacts_checkpoints_metrics_and_manifest(tmp_path):
    pose = {
        "pose_id": "pose_a", "label": "A",
        "location": {"x": 0.0, "y": 0.0, "z": 5.0},
        "rotation": {"pitch": -20.0, "yaw": 180.0, "roll": 0.0},
    }
    metrics = {
        "pose_id": "pose_a", "vehicle_recall": 0.9, "farthest_actor_recall": 0.8,
        "track_continuity": 0.9, "track_id_purity": 1.0, "heading_coverage": 0.8,
        "footprint_iou_estimated_heading": 0.6, "contact_error_corrected_median_m": 0.4,
    }
    manifest = {
        "schema_version": "1.1", "sweep_id": "test", "poses": [{"pose_id": "pose_a"}],
        "base_scene": "fixture.json", "base_scene_sha256": "0" * 64,
        "seed": 1, "frames": 20,
    }
    state = {"status": "running", "poses": {"pose_a": {"status": "completed", "result": metrics}}}
    payload = sweep.write_progress_artifacts(tmp_path, manifest, state, [pose])
    assert payload["status"] == "completed"
    assert payload["successful_runs"] == 1
    saved = json.loads((tmp_path / "sweep_results.json").read_text(encoding="utf-8"))
    assert saved["results"][0]["pose_id"] == "pose_a"
    saved_manifest = json.loads((tmp_path / "sweep_config.json").read_text(encoding="utf-8"))
    assert saved_manifest["completed_pose_ids"] == ["pose_a"]
    assert (tmp_path / "sweep_report.md").is_file()
    assert (tmp_path / "sweep_results.csv").is_file()


def test_validate_pose_definitions_rejects_non_object_entries():
    try:
        sweep.validate_pose_definitions(["not-a-pose"])
    except ValueError as exc:
        assert "必须是对象" in str(exc)
    else:
        raise AssertionError("non-object pose entries must be rejected")


def test_validate_resume_configs_rejects_tampered_scene(tmp_path):
    scene = {
        "camera": {"transform": {
            "location": {"x": 1.0, "y": 2.0, "z": 8.0},
            "rotation": {"pitch": -30.0, "yaw": 202.3, "roll": 0.0},
        }},
        "camera_pose_sweep": {"pose_id": "pose_a"},
    }
    path = tmp_path / "pose.json"
    path.write_text(json.dumps(scene), encoding="utf-8")
    pose = {"pose_id": "pose_a", "location": {"x": 1.0, "y": 2.0, "z": 8.0},
            "rotation": {"pitch": -30.0, "yaw": 202.3, "roll": 0.0}}
    record = {"pose_id": "pose_a", "pose": pose, "config_path": str(path), "config_sha256": sweep.sha256_file(path)}
    assert sweep.validate_resume_configs([record]) == [record]
    scene["camera_pose_sweep"]["pose_id"] = "other_pose"
    path.write_text(json.dumps(scene), encoding="utf-8")
    record["config_sha256"] = sweep.sha256_file(path)
    try:
        sweep.validate_resume_configs([record])
    except ValueError as exc:
        assert "pose_id" in str(exc)
    else:
        raise AssertionError("resume must reject a scene whose embedded pose id changed")

    scene["camera_pose_sweep"]["pose_id"] = "pose_a"
    path.write_text(json.dumps(scene), encoding="utf-8")
    record["config_sha256"] = sweep.sha256_file(path)
    path.write_text(json.dumps({"camera": {"transform": {}}}), encoding="utf-8")
    try:
        sweep.validate_resume_configs([record])
    except ValueError as exc:
        assert "SHA256" in str(exc)
    else:
        raise AssertionError("tampered resume config must be rejected")
