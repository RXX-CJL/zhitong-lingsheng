# -*- coding: utf-8 -*-
r"""SinD 真实路口孪生数据层测试（合成小数据，不读 36MB 真文件）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_sind_twin.py -v
"""
import csv
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sind_data import (  # noqa: E402
    _suggestions,
    list_recordings,
    load_window,
)

VEH_HEADER = [
    "track_id", "frame_id", "timestamp_ms", "agent_type", "x", "y",
    "vx", "vy", "yaw_rad", "heading_rad", "length", "width",
    "ax", "ay", "v_lon", "v_lat", "a_lon", "a_lat",
]
LIGHT_HEADER = ["RawFrameID", "timestamp(ms)"] + [f"Traffic light {i}" for i in range(1, 9)]


def _write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def _fixture(tmp_path):
    root = tmp_path / "SinD"
    rec = root / "Data" / "Tianjin" / "rec1"
    rec.mkdir(parents=True)

    rows = []
    for frame in range(11):
        ts = frame * 100.0
        # 1 号车：停在 +x 方向，排队
        rows.append([1, frame, ts, "car", 30, 0, 0, 0, 0, 0, 4.5, 1.8, 0, 0, 0, 0, 0, 0])
        # 2 号车：-x 方向行驶
        rows.append([2, frame, ts, "car", -30 - frame * 0.5, 0, -5, 0, 0, 0, 4.5, 1.8, 0, 0, 0, 0, 0, 0])
        # 3 号车：从 +x 外侧穿过 25m 环
        rows.append([3, frame, ts, "car", 40 - frame * 3, 0, -5, 0, 0, 0, 4.5, 1.8, 0, 0, 0, 0, 0, 0])
    _write_csv(rec / "Veh_smoothed_tracks.csv", VEH_HEADER, rows)

    _write_csv(rec / "Veh_tracks_meta.csv",
               ["trackId", "initialFrame", "finalFrame", "Frame_nums",
                "width", "length", "class", "CrossType",
                "Signal_Violation_Behavior"],
               [[1, 0, 10, 11, 1.8, 4.5, "car", "StraightCross", "No violation of traffic lights"],
                [2, 0, 10, 11, 1.8, 4.5, "car", "StraightCross", "No violation of traffic lights"],
                [3, 0, 10, 11, 1.8, 4.5, "car", "StraightCross", "No violation of traffic lights"]])

    _write_csv(rec / "TrafficLight_rec1.csv", LIGHT_HEADER, [
        [0, 0, 1, 0, 0, 1, 1, 0, 0, 1],
        [30, 3000, 0, 1, 1, 0, 0, 1, 1, 0],
    ])

    _write_csv(rec / "recording_metas.csv",
               ["RecordingID", "City", "Record weekday", "Record time period",
                "Weather", "Raw frame rate", "Record duration", "Tps_num",
                "car", "truck", "bus", "bicycle", "motorcycle", "tricycle",
                "pedestrian"],
               [[1, "Tianjin", "Monday", "9:00-10:00", "sunny", 29.97,
                 "1.0s", 3, 3, 0, 0, 0, 0, 0, 0]])

    map_path = root / "datasets" / "SinD_dataset" / "output_json" / "tj_map.json"
    map_path.parent.mkdir(parents=True)
    with open(map_path, "w", encoding="utf-8") as f:
        json.dump({
            "drivable_area": [[[-50, -50], [50, -50], [50, 50], [-50, 50]]],
            "road_divider": [[[-50, 0], [50, 0]]],
            "pedestrian_area": [],
        }, f)
    return str(root)


# ----------------------------------------------------------------------
# 记录列表
# ----------------------------------------------------------------------
def test_list_recordings(tmp_path):
    root = _fixture(tmp_path)
    recs = list_recordings(root=root)
    assert len(recs) == 1
    r = recs[0]
    assert r["key"] == "tj_rec1"
    assert r["city"] == "Tianjin"
    assert r["duration_s"] == pytest.approx(1.0)
    assert r["vehicle_count"] == 3
    assert r["has_video"] is False
    # 不把内部路径暴露给前端
    assert "path" not in r


def test_missing_root_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        list_recordings(root=str(tmp_path / "nope"))


# ----------------------------------------------------------------------
# 时间窗
# ----------------------------------------------------------------------
def test_load_window_frames_and_stats(tmp_path):
    root = _fixture(tmp_path)
    data = load_window("tj_rec1", start_s=0, duration_s=1.0, fps=5, root=root)
    assert data["window"]["frame_count"] == 6
    assert len(data["frames"]) == 6
    assert data["frames"][0]["t"] == 0.0
    assert len(data["frames"][0]["vehicles"]) == 3

    stats = data["stats"]
    # 1 号车停在 +x 且速度 0 -> 排队
    assert stats["queue_by_region"]["+x"] == 1
    assert stats["vehicle_count"] == 3
    # 3 号车从 40m 向内穿过 25m 环 -> +x 流量 1
    assert stats["flow_by_region"]["+x"] == 1
    assert stats["signal_groups"][0]["state"] == "green"
    assert data["map"]["drivable_area"]
    assert data["suggestions"]
    assert data["limitations"]
    assert "SinD" in data["license_note"]


def test_signal_state_changes_with_time(tmp_path):
    root = _fixture(tmp_path)
    data = load_window("tj_rec1", start_s=0, duration_s=4.0, fps=1, root=root)
    # t=4 时已经过了 3s 的状态切换：A 红、B 绿
    groups = {g["id"]: g["state"] for g in data["stats"]["signal_groups"]}
    assert groups == {"A": "red", "B": "green"}


def test_unknown_recording_raises(tmp_path):
    root = _fixture(tmp_path)
    with pytest.raises(ValueError):
        load_window("nope", root=root)


# ----------------------------------------------------------------------
# 建议规则
# ----------------------------------------------------------------------
def test_suggestion_warns_on_long_queue():
    stats = {
        "vehicle_count": 20,
        "queue_by_region": {"+x": 10, "-x": 1, "+y": 0, "-y": 0},
        "avg_speed_by_region": {"+x": 0.2, "-x": 6.0, "+y": 6.0, "-y": 6.0},
        "flow_by_region": {"+x": 5, "-x": 1, "+y": 0, "-y": 0},
    }
    out = _suggestions(stats)
    assert any("排队" in s["text"] for s in out)
    assert any(s["level"] == "warning" for s in out)


def test_suggestion_handles_empty_window():
    stats = {
        "vehicle_count": 0,
        "queue_by_region": {"+x": 0, "-x": 0, "+y": 0, "-y": 0},
        "avg_speed_by_region": {"+x": 0, "-x": 0, "+y": 0, "-y": 0},
        "flow_by_region": {"+x": 0, "-x": 0, "+y": 0, "-y": 0},
    }
    out = _suggestions(stats)
    assert len(out) == 1
    assert "没有车辆" in out[0]["text"]


# ----------------------------------------------------------------------
# 路由
# ----------------------------------------------------------------------
def test_router_endpoints(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from routers.sind_twin import router

    root = _fixture(tmp_path)
    monkeypatch.setenv("SIND_ROOT", root)
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    r = client.get("/api/twin/sind/recordings")
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert body["recordings"][0]["key"] == "tj_rec1"

    r = client.get("/api/twin/sind/tracks", params={
        "recording": "tj_rec1", "duration_s": 1.0, "fps": 5,
    })
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert body["window"]["frame_count"] == 6
    assert body["stats"]["queue_by_region"]["+x"] == 1

    r = client.get("/api/twin/sind/tracks", params={"recording": "nope"})
    assert r.status_code == 400
