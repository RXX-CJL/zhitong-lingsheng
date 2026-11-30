import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import evaluate_carla_projected_bbox_iou as evaluator


def _vertices(x1=10.0, y1=10.0, x2=20.0, y2=20.0):
    return [
        {"x": x, "y": y, "z": z}
        for z in (0.0, 1.0)
        for x, y in ((x1, y1), (x2, y1), (x1, y2), (x2, y2))
    ]


def test_bbox_iou_identical_and_disjoint():
    assert evaluator.bbox_iou([0, 0, 10, 10], [0, 0, 10, 10]) == pytest.approx(1.0)
    assert evaluator.bbox_iou([0, 0, 10, 10], [20, 20, 30, 30]) == 0.0


def test_projected_actor_bbox_clips_to_image():
    actor = {"bbox_world_vertices": _vertices(-5.0, -5.0, 10.0, 10.0)}

    def project(point, camera):
        return float(point[0]), float(point[1]), 12.0

    result = evaluator.projected_actor_bbox(
        actor, project, {}, width=100.0, height=100.0, max_depth_m=50.0
    )

    assert result is not None
    assert result[0] == [0.0, 0.0, 10.0, 10.0]
    assert result[1] == pytest.approx(12.0)


def test_evaluate_threshold_matches_projected_3d_bbox(monkeypatch):
    monkeypatch.setattr(
        evaluator,
        "_projector",
        lambda: (lambda point, camera: (float(point[0]), float(point[1]), 10.0)),
    )
    perception = [{
        "frame_id": 1,
        "simulation_time": 0.05,
        "detections": [{
            "class_name": "car",
            "bbox": [10.0, 10.0, 20.0, 20.0],
            "confidence": 0.9,
        }],
    }]
    ground_truth = [{
        "frame_id": 1,
        "simulation_time": 0.05,
        "actors": [{
            "id": 7,
            "type": "vehicle",
            "blueprint": "vehicle.tesla.model3",
            "bbox_world_vertices": _vertices(),
        }],
    }]

    result = evaluator.evaluate_threshold(
        perception, ground_truth,
        {"width": 100, "height": 100},
        threshold=0.5,
        max_depth_m=50.0,
    )

    assert result["summary"]["vehicle"]["tp"] == 1
    assert result["summary"]["vehicle"]["fp"] == 0
    assert result["summary"]["vehicle"]["fn"] == 0
    assert result["per_actor"]["7"]["recall"] == pytest.approx(1.0)
