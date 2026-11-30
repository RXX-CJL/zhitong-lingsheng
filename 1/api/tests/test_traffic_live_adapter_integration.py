# -*- coding: utf-8 -*-
"""真实 VehicleTracker 输出到交通流量计数器的轻量集成测试。

该测试不启动摄像头、模型推理或 CARLA，只验证生产 ByteTrack 轨迹结构
能否通过现有 adapter 进入 FlowCounter，并在穿越计数线时只计数一次。
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vehicle_tracker import VehicleTracker  # noqa: E402
from traffic.adapter import (  # noqa: E402
    flow_counter_for_scene,
    observations_from_tracked_vehicles,
)


def test_bytetrack_output_flows_through_adapter_into_flow_counter():
    tracker = VehicleTracker(use_bytetrack=True)
    if not tracker.available:
        pytest.skip("ultralytics ByteTrack is unavailable in this environment")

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
    counter = flow_counter_for_scene(scene)
    crossing_events = []

    # 车辆底边中点从停止线下方逐步移动到上方，保持连续且可跟踪。
    for frame_id, bottom_y in enumerate(range(330, 274, -5), start=1):
        detections = [{
            "bbox": [350, bottom_y - 20, 370, bottom_y],
            "confidence": 0.95,
            "class_name": "car",
        }]
        tracked = tracker.update(
            detections, 1280, 720, frame_ts=frame_id * 0.5
        )
        observations = observations_from_tracked_vehicles(
            tracked,
            calibration=None,
            frame_id=frame_id,
            ts=frame_id * 0.5,
            scene=scene,
        )
        crossing_events.extend(counter.ingest(observations))

    assert tracker.available is True
    assert len(crossing_events) == 1
    snapshot = counter.snapshot()
    assert len(snapshot) == 1
    assert snapshot[0].count == 1
