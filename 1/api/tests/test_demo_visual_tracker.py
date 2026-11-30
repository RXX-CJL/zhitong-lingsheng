import cv2
import numpy as np

from demo_visual_tracker import DemoVisualTracker


def _frame(x: int) -> np.ndarray:
    """Create a textured vehicle patch that can be followed between frames."""
    frame = np.zeros((180, 320, 3), dtype=np.uint8)
    cv2.rectangle(frame, (x, 65), (x + 75, 125), (170, 170, 170), -1)
    for px, py in ((8, 8), (24, 14), (45, 9), (60, 23), (14, 42), (39, 46), (66, 44)):
        cv2.circle(frame, (x + px, 65 + py), 3, (25, 25, 25), -1)
    return frame


def test_visual_tracker_moves_box_on_intermediate_frames_without_new_detection():
    tracker = DemoVisualTracker(max_age_seconds=1.0)
    detection = [{"track_id": 7, "bbox": [40, 65, 115, 125], "class_name": "car", "confidence": 0.92}]
    first = tracker.update(_frame(40), detection, frame_id=1, now=1.0)

    assert first[0]["bbox"][0] == 40
    for frame_id, x in enumerate((44, 48, 52, 56), start=2):
        result = tracker.update(_frame(x), frame_id=frame_id, now=1.0 + frame_id * 0.04)

    assert result[0]["track_id"] == 7
    assert result[0]["bbox"][0] >= 52
    assert result[0]["state"] == "tracked"


def test_visual_tracker_holds_short_misses_then_expires_target():
    tracker = DemoVisualTracker(max_age_seconds=1.0)
    detections = [{"track_id": 3, "bbox": [40, 65, 115, 125], "class_name": "car", "confidence": 0.9}]
    tracker.update(_frame(40), detections, frame_id=1, now=5.0)

    held = tracker.update(_frame(44), frame_id=2, now=5.5)
    expired = tracker.snapshot(now=6.1)

    assert [item["track_id"] for item in held] == [3]
    assert expired == []


def test_late_detection_reanchors_current_box_instead_of_jumping_back():
    """检测结果晚 1 秒到达时，只能用偏差修正当前框，不能把框拉回旧位置。"""
    tracker = DemoVisualTracker(max_age_seconds=5.0)
    detections = [{"track_id": 9, "bbox": [40, 65, 115, 125], "class_name": "car", "confidence": 0.9}]
    tracker.update(_frame(40), detections, frame_id=1, now=10.0)

    # 每帧向右 4px，跟踪器逐帧推进（40 -> 80）。
    for step in range(1, 11):
        tracker.update(_frame(40 + 4 * step), frame_id=1 + step, now=10.0 + 0.1 * step)

    # 源帧 10.2s 的检测此时才送达，框向右偏 2px（预测漂移 2px）。
    late = [{"track_id": 9, "bbox": [50, 65, 125, 125], "class_name": "car", "confidence": 0.9}]
    tracker.ingest_detections(late, detected_at=10.2, frame_id=3)

    out = tracker.update(_frame(84), frame_id=12, now=11.1)

    assert len(out) == 1
    assert out[0]["track_id"] == 9
    # 当前车辆在 x≈84；修正后仍应贴近当前位置，而不是跳回 x≈50。
    assert out[0]["bbox"][0] >= 75
    assert out[0]["state"] == "tracked"


def test_per_frame_flow_reports_vehicle_velocity():
    tracker = DemoVisualTracker(max_age_seconds=5.0)
    detections = [{"track_id": 5, "bbox": [40, 65, 115, 125], "class_name": "car", "confidence": 0.9}]
    tracker.update(_frame(40), detections, frame_id=1, now=20.0)

    result = []
    for step in range(1, 6):
        result = tracker.update(_frame(40 + 4 * step), frame_id=1 + step, now=20.0 + 0.1 * step)

    assert result[0]["state"] == "tracked"
    assert result[0]["vx_px_s"] > 20.0
