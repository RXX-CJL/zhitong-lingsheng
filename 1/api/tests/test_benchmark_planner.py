# -*- coding: utf-8 -*-
r"""CARLA 感知 benchmark -> 流量 -> Webster 配时规划的离线测试。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_benchmark_planner.py -v

这些测试全部使用 Fake run 目录，不需要 CARLA 服务、YOLO、OpenCV：
  - perception.jsonl 的 tracked_vehicles / detections -> TrackObservation
  - FlowCounter 去重、图像空间计数线、显式几何缺失降级
  - 短观测窗口、饱和流率缺失、车道缺失的 UNCOMPUTABLE / DEGRADED
  - ground_truth.jsonl 永远不被读取
"""
import builtins
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.benchmark_planner import (  # noqa: E402
    DEFAULT_MIN_OBSERVATION_S,
    DEFAULT_SATURATION_VPHPL,
    build_observations,
    geometry_template,
    parse_geometry_config,
    plan_from_run,
)

# ----------------------------------------------------------------------
# Fake run 目录
# ----------------------------------------------------------------------
def _veh(track_id, bbox, cls="car", confidence=0.9):
    x1, y1, x2, y2 = bbox
    return {
        "id": track_id,
        "track_id": track_id,
        "class_name": cls,
        "bbox": [float(x1), float(y1), float(x2), float(y2)],
        "center": [(x1 + x2) / 2.0, (y1 + y2) / 2.0],
        "confidence": float(confidence),
        "speed": 1.0,
        "direction": "up",
        "frame_count": 1,
        "last_seen": 0.0,
    }


def _rec(frame_id, sim_time, vehicles=None, detections=None):
    return {
        "schema_version": "1.0",
        "frame_id": int(frame_id),
        "simulation_time": float(sim_time),
        "alignment": "sync_camera_frame",
        "inference_ms": 1.0,
        "detections": list(detections or []),
        "tracked_vehicles": list(vehicles or []),
    }


def _write_run(tmp_path, records, *, dt=1.0, evaluation=None,
               poison_ground_truth=True, run_status="completed",
               params_digest="digest-abc123", run_id="run-test"):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    run_meta = {
        "schema_version": "1.0",
        "run_id": run_id,
        "status": run_status,
        "params_digest": params_digest,
        "simulation": {
            "sync": True,
            "fixed_delta_seconds": float(dt),
            "frames_requested": len(records),
        },
        "camera": {
            "width": 1280,
            "height": 720,
            "fov": 90.0,
            "geom": {"x": 0.0, "y": 0.0, "z": 5.0,
                     "pitch": 0.0, "yaw": 0.0, "roll": 0.0,
                     "width": 1280, "height": 720, "fov": 90.0},
        },
        "scene": {"sha256": "scene-sha"},
    }
    (run_dir / "run.json").write_text(
        json.dumps(run_meta, ensure_ascii=False), encoding="utf-8")
    with open(run_dir / "perception.jsonl", "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    if evaluation is not None:
        (run_dir / "evaluation.json").write_text(
            json.dumps(evaluation, ensure_ascii=False), encoding="utf-8")
    if poison_ground_truth:
        # 如果规划器误读 ground_truth.jsonl，会因非法 JSON 直接失败。
        (run_dir / "ground_truth.jsonl").write_text(
            "THIS IS NOT VALID JSON { actor: ground-truth-value }\n",
            encoding="utf-8")
    return run_dir


def _north_geometry(**overrides):
    geom = {
        "schema_version": "planner-geometry/1.0",
        "intersection_id": "I1",
        "frame_width": 1280,
        "frame_height": 720,
        "coordinate_space": "image",
        "counting_lines": [{
            "line_id": "north_count",
            "approach_id": "north",
            "a": {"x": 0.0, "y": 300.0},
            "b": {"x": 1280.0, "y": 300.0},
            "allowed_direction": None,
            "coordinate_space": "image",
        }],
        "lanes": [{
            "lane_id": "north_1",
            "approach_id": "north",
            "movement": "through",
            "polygon": [{"x": 0.0, "y": 0.0}, {"x": 1280.0, "y": 0.0},
                        {"x": 1280.0, "y": 360.0}, {"x": 0.0, "y": 360.0}],
            "validated": True,
            "coordinate_space": "image",
        }],
        "phases": [{
            "phase_id": "P_north",
            "approach_ids": ["north"],
            "saturation_flow_vphpl": 1800.0,
            "saturation_source": "manual_test_reference",
        }],
        "saturation_flow_vphpl": 1800.0,
        "saturation_source": "manual_test_reference",
    }
    geom.update(overrides)
    return geom


def _two_approach_geometry(**overrides):
    geom = _north_geometry()
    geom["counting_lines"] = [
        {"line_id": "north_count", "approach_id": "north",
         "a": {"x": 0.0, "y": 300.0}, "b": {"x": 1280.0, "y": 300.0},
         "coordinate_space": "image"},
        {"line_id": "south_count", "approach_id": "south",
         "a": {"x": 0.0, "y": 500.0}, "b": {"x": 1280.0, "y": 500.0},
         "coordinate_space": "image"},
    ]
    geom["lanes"] = [
        {"lane_id": "north_1", "approach_id": "north", "movement": "through",
         "polygon": [{"x": 0.0, "y": 0.0}, {"x": 1280.0, "y": 0.0},
                     {"x": 1280.0, "y": 360.0}, {"x": 0.0, "y": 360.0}],
         "validated": True, "coordinate_space": "image"},
        {"lane_id": "south_1", "approach_id": "south", "movement": "through",
         "polygon": [{"x": 0.0, "y": 360.0}, {"x": 1280.0, "y": 360.0},
                     {"x": 1280.0, "y": 720.0}, {"x": 0.0, "y": 720.0}],
         "validated": True, "coordinate_space": "image"},
    ]
    geom["phases"] = [
        {"phase_id": "P_north", "approach_ids": ["north"],
         "saturation_flow_vphpl": 1800.0},
        {"phase_id": "P_south", "approach_ids": ["south"],
         "saturation_flow_vphpl": 1800.0},
    ]
    geom.update(overrides)
    return geom


def _crossing_records(*, frames=400, dt=1.0, cross_frame=10,
                      track_id=1, start_y=320.0, end_y=280.0,
                      second_line=False, second_cross_frame=200,
                      second_track_id=2, second_start_y=520.0,
                      second_end_y=480.0):
    records = []
    for frame in range(frames):
        t = frame * dt
        vehicles = []
        y = start_y if frame < cross_frame else end_y
        vehicles.append(_veh(track_id, (40.0, y - 20.0, 60.0, y)))
        if second_line:
            y2 = second_start_y if frame < second_cross_frame else second_end_y
            vehicles.append(_veh(second_track_id, (140.0, y2 - 20.0, 160.0, y2)))
        records.append(_rec(frame, t, vehicles=vehicles))
    return records


# ----------------------------------------------------------------------
# 1. perception.jsonl -> TrackObservation
# ----------------------------------------------------------------------
def test_frame_observation_uses_bbox_bottom_center_and_real_fields():
    record = _rec(7, 3.25, vehicles=[_veh(11, (40.0, 280.0, 60.0, 320.0),
                                          cls="truck", confidence=0.73)])
    frames, stats = build_observations([record])

    assert stats["frames"] == 1
    assert stats["observations"] == 1
    obs = frames[0]["observations"][0]
    assert obs.frame_id == 7
    assert obs.ts == pytest.approx(3.25)
    assert obs.track_id == 11
    assert obs.class_name == "truck"
    assert obs.confidence == pytest.approx(0.73)
    assert obs.image_xy.x == pytest.approx(50.0)
    assert obs.image_xy.y == pytest.approx(320.0)   # bbox 底边中点


def test_detections_with_track_id_are_fallback_when_tracked_empty():
    record = _rec(1, 1.0, detections=[{
        "track_id": 7, "class_name": "car",
        "bbox": [10.0, 20.0, 30.0, 40.0], "confidence": 0.8,
    }])
    frames, stats = build_observations([record])

    assert stats["source_counts"] == {"detections": 1}
    obs = frames[0]["observations"][0]
    assert obs.track_id == 7
    assert obs.image_xy.x == pytest.approx(20.0)
    assert obs.image_xy.y == pytest.approx(40.0)


def test_observations_without_track_id_or_valid_bbox_are_counted_as_skipped():
    record = _rec(
        1, 1.0,
        vehicles=[{"id": None, "class_name": "car",
                   "bbox": [0.0, 0.0, 10.0, 10.0], "confidence": 0.5},
                  {"track_id": 2, "class_name": "car",
                   "bbox": [0.0, 0.0], "confidence": 0.5}],
    )
    frames, stats = build_observations([record])

    assert frames[0]["observations"] == []
    assert stats["skipped_no_track_id"] == 1
    assert stats["skipped_invalid_bbox"] == 1


def test_explicit_homography_projects_contact_point_to_ground():
    geom = _north_geometry(
        coordinate_space="ground",
        calibration={"homography_px_to_ground": [1.0, 0.0, 0.0,
                                                 0.0, 1.0, 0.0,
                                                 0.0, 0.0, 1.0],
                     "confidence": 0.8},
        counting_lines=[{
            "line_id": "g_count", "approach_id": "north",
            "a": {"x": 0.0, "y": 300.0}, "b": {"x": 1280.0, "y": 300.0},
            "coordinate_space": "ground"}],
        lanes=[{
            "lane_id": "g_1", "approach_id": "north", "movement": "through",
            "polygon": [{"x": 0.0, "y": 0.0}, {"x": 1280.0, "y": 0.0},
                        {"x": 1280.0, "y": 720.0}, {"x": 0.0, "y": 720.0}],
            "validated": True, "coordinate_space": "ground"}],
    )
    parsed = parse_geometry_config(geom)
    record = _rec(0, 0.0, vehicles=[_veh(1, (40.0, 280.0, 60.0, 320.0))])
    frames, _stats = build_observations([record], parsed.calibration)

    obs = frames[0]["observations"][0]
    assert obs.ground_xy is not None
    assert obs.ground_xy.x == pytest.approx(50.0)
    assert obs.ground_xy.y == pytest.approx(320.0)
    assert obs.ground_confidence == pytest.approx(0.8)


# ----------------------------------------------------------------------
# 2. 几何缺失 / 计数线缺失
# ----------------------------------------------------------------------
def test_missing_geometry_returns_geometry_required_and_template(tmp_path):
    records = _crossing_records(frames=20)
    run_dir = _write_run(tmp_path, records)

    result = plan_from_run(str(run_dir), geometry=None)

    assert result["status"] == "geometry_required"
    assert result["plan"] is None
    assert result["validity"]["status"] == "uncomputable"
    assert "geometry" in result["reason"].lower() or "几何" in result["reason"]
    assert result["geometry_template"]["counting_lines"] == []
    assert result["source_files"]["ground_truth"] == "not_read"


def test_geometry_without_counting_lines_is_geometry_required(tmp_path):
    records = _crossing_records(frames=20)
    run_dir = _write_run(tmp_path, records)
    geom = _north_geometry(counting_lines=[])

    result = plan_from_run(str(run_dir), geometry=geom)

    assert result["status"] == "geometry_required"
    assert result["plan"] is None
    assert "计数线" in result["reason"]


def test_geometry_template_is_editable_and_has_no_fake_lines():
    template = geometry_template()
    assert template["counting_lines"] == []
    assert template["lanes"] == []
    assert template["phases"] == []
    assert template["calibration"]["method"] == "none"
    assert template["saturation_flow_vphpl"] is None
    assert "instructions" in template["_comment"].lower() or \
        "说明" in template["_comment"]


# ----------------------------------------------------------------------
# 3. 计数：图像空间、去重
# ----------------------------------------------------------------------
def test_image_space_counting_line_counts_without_calibration_but_degrades(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    assert result["status"] == "degraded"
    assert result["plan"] is not None
    assert result["approaches"][0]["count"] == 1
    assert result["flow_validity"]["status"] == "degraded"
    assert "uncalibrated" in result["flow_validity"]["flags"]
    assert result["queue"]["length_m"] is None
    assert result["queue"]["status"] == "degraded"


def test_same_track_jitter_across_line_is_counted_once(tmp_path):
    records = []
    for frame in range(400):
        t = float(frame)
        # 10->11 穿线，12 抖回去，13 再穿回来
        y = {10: 320.0, 11: 280.0, 12: 320.0, 13: 280.0}.get(frame, 280.0)
        records.append(_rec(frame, t, vehicles=[_veh(1, (40.0, y - 20.0, 60.0, y))]))
    run_dir = _write_run(tmp_path, records)

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    assert result["approaches"][0]["count"] == 1
    assert result["rejected_samples"]["flow_counter_rejected"] >= 1


# ----------------------------------------------------------------------
# 4. 观测窗口
# ----------------------------------------------------------------------
def test_short_window_is_degraded_trial(tmp_path):
    records = _crossing_records(frames=15, cross_frame=5)
    run_dir = _write_run(tmp_path, records)

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    assert result["status"] == "degraded"
    assert result["observation_window"]["trial"] is True
    assert result["observation_window"]["duration_s"] < DEFAULT_MIN_OBSERVATION_S
    assert result["plan"] is not None          # 只输出试算建议
    assert any("300" in w or "样本不足" in w for w in result["warnings"])


def test_full_window_builds_webster_and_maps_flows(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    assert result["status"] in ("ok", "degraded")
    assert result["observation_window"]["duration_s"] == pytest.approx(400.0)
    assert result["observation_window"]["trial"] is False
    assert result["approaches"][0]["count"] == 1
    assert result["approaches"][0]["flow_vph"] == pytest.approx(9.0)

    phase = result["phases"][0]
    assert phase["phase_id"] == "P_north"
    assert phase["design_flow_vph"] == pytest.approx(9.0)
    assert phase["lanes"] == 1
    assert phase["saturation_flow_vphpl"] == pytest.approx(1800.0)
    assert phase["saturation_source"] == "manual_test_reference"

    plan = result["plan"]
    assert plan["source"] == "webster"
    assert plan["cycle_s"] >= 40.0
    assert plan["phases"][0]["green_s"] > 0
    assert plan["phases"][0]["yellow_s"] == pytest.approx(3.0)
    assert plan["phases"][0]["all_red_s"] == pytest.approx(1.0)
    total = sum(p["green_s"] + p["yellow_s"] + p["all_red_s"]
                for p in plan["phases"])
    assert total == pytest.approx(plan["cycle_s"], abs=1e-6)


def test_two_approach_flows_are_mapped_to_two_phases(tmp_path):
    records = _crossing_records(frames=400, cross_frame=100,
                                second_line=True, second_cross_frame=200)
    run_dir = _write_run(tmp_path, records)

    result = plan_from_run(str(run_dir), geometry=_two_approach_geometry())

    counts = {a["approach_id"]: a["count"] for a in result["approaches"]}
    assert counts == {"north": 1, "south": 1}
    by_phase = {p["phase_id"]: p for p in result["phases"]}
    assert by_phase["P_north"]["design_flow_vph"] == pytest.approx(9.0)
    assert by_phase["P_south"]["design_flow_vph"] == pytest.approx(9.0)
    assert len(result["plan"]["phases"]) == 2
    assert result["plan"]["cycle_s"] == pytest.approx(40.0)


# ----------------------------------------------------------------------
# 5. 饱和流率 / 车道
# ----------------------------------------------------------------------
def test_missing_saturation_flow_is_uncomputable(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)
    geom = _north_geometry()
    geom["saturation_flow_vphpl"] = None
    geom["saturation_source"] = None
    geom["phases"] = [{"phase_id": "P_north", "approach_ids": ["north"]}]

    result = plan_from_run(str(run_dir), geometry=geom)

    assert result["status"] == "uncomputable"
    assert result["plan"] is None
    assert "饱和流率" in result["reason"]
    assert result["saturation_flow"]["status"] == "missing"


def test_assumed_default_saturation_requires_explicit_confirmation(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)
    geom = _north_geometry()
    geom["saturation_flow_vphpl"] = None
    geom["saturation_source"] = None
    geom["phases"] = [{"phase_id": "P_north", "approach_ids": ["north"]}]

    refused = plan_from_run(str(run_dir), geometry=geom)
    assert refused["plan"] is None

    accepted = plan_from_run(
        str(run_dir), geometry=geom, allow_assumed_saturation=True)
    assert accepted["plan"] is not None
    detail = accepted["saturation_flow"]["phases"]["P_north"]
    assert detail["value"] == pytest.approx(DEFAULT_SATURATION_VPHPL)
    assert detail["source"] == "assumed_default"
    assert detail["confirmed"] is True
    assert any("假设" in w for w in accepted["warnings"])


def test_missing_valid_lane_count_is_uncomputable(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)
    geom = _north_geometry(lanes=[])

    result = plan_from_run(str(run_dir), geometry=geom)

    assert result["status"] == "uncomputable"
    assert result["plan"] is None
    assert "车道" in result["reason"]
    # 流量本身仍可输出，只是不能进入 Webster
    assert result["approaches"][0]["count"] == 1


def test_derived_phases_are_marked_degraded(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)
    geom = _north_geometry()
    geom["phases"] = []

    result = plan_from_run(str(run_dir), geometry=geom)

    assert result["phase_source"] == "derived_one_per_approach"
    assert result["status"] == "degraded"
    assert any("相位分组" in w for w in result["warnings"])
    assert result["plan"] is not None


def test_no_perception_frames_is_uncomputable(tmp_path):
    run_dir = _write_run(tmp_path, [])

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    assert result["status"] == "uncomputable"
    assert result["plan"] is None
    assert "感知" in result["reason"] or "帧" in result["reason"]


# ----------------------------------------------------------------------
# 6. ground truth 隔离
# ----------------------------------------------------------------------
def test_ground_truth_file_is_never_opened(tmp_path, monkeypatch):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records, poison_ground_truth=True)

    opened = []
    real_open = builtins.open

    def spy(file, *args, **kwargs):
        opened.append(os.path.basename(str(file)))
        return real_open(file, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", spy)
    result = plan_from_run(str(run_dir), geometry=_north_geometry())
    monkeypatch.undo()

    assert result["plan"] is not None
    assert not any("ground_truth" in name for name in opened)
    assert result["ground_truth_usage"] == "not_read"


def test_evaluation_context_is_attached_but_not_used_as_plan_input(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    evaluation = {
        "status": "ok",
        "reason": None,
        "summary": {
            "vehicle": {"precision": 0.9, "recall": 0.8, "f1": 0.847,
                        "tp": 80, "fp": 9, "fn": 20},
            "overall": {"precision": 0.9, "recall": 0.8, "f1": 0.847},
        },
        "alignment": {"frames_total": 400, "frames_matched": 400,
                      "frames_misaligned": 0, "mode": "sync"},
        "limitations": ["occlusion_not_modeled"],
    }
    run_dir = _write_run(tmp_path, records, evaluation=evaluation)

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    ctx = result["perception_quality_context"]
    assert ctx["status"] == "ok"
    assert ctx["summary"]["vehicle"]["f1"] == pytest.approx(0.847)
    assert "not" in ctx["note"].lower() or "未参与" in ctx["note"]
    # 计划输入仍只来自 perception.jsonl：1 次穿越 / 400 秒
    assert result["approaches"][0]["count"] == 1
    assert result["approaches"][0]["flow_vph"] == pytest.approx(9.0)


def test_uncomputable_evaluation_is_reported_as_unavailable_context(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    evaluation = {"status": "uncomputable",
                  "reason": "camera geometry unavailable",
                  "summary": None}
    run_dir = _write_run(tmp_path, records, evaluation=evaluation)

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    assert result["perception_quality_context"]["status"] == "uncomputable"
    assert result["perception_quality_context"]["summary"] is None
    assert result["plan"] is not None


# ----------------------------------------------------------------------
# 7. 场景工坊信号分组元数据
# ----------------------------------------------------------------------
def test_signal_group_metadata_is_saved_but_not_applied(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)
    scene = {
        "format": "carla_creator_workshop_scene_v2",
        "traffic_lights": [{
            "group_id": "NS",
            "group_actor_ids": [101, 102],
            "durations": {"green": 30.0, "yellow": 3.0, "red": 1.0},
            "custom_timing": {"green": 30.0},
        }],
    }

    result = plan_from_run(str(run_dir), geometry=_north_geometry(),
                           scene_config=scene)

    meta = result["signal_group_metadata"]
    assert meta["applied"] is False
    assert meta["groups"][0]["actor_ids"] == [101, 102]
    assert meta["groups"][0]["durations"]["green"] == pytest.approx(30.0)
    assert "下一阶段" in meta["note"] or "未应用" in meta["note"]


# ----------------------------------------------------------------------
# 8. 输出契约
# ----------------------------------------------------------------------
def test_signal_plan_contains_required_audit_fields(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)

    result = plan_from_run(str(run_dir), geometry=_north_geometry())

    for key in (
        "schema_version", "status", "validity", "reason",
        "source_run_id", "source_params_digest", "geometry_config_sha256",
        "observation_window", "approaches", "lane_flows", "crossing_events",
        "rejected_samples", "saturation_flow", "phases",
        "webster_parameters", "plan", "constraints", "warnings",
        "signal_group_metadata", "perception_quality_context",
        "ground_truth_usage", "limitations", "source_files",
    ):
        assert key in result, f"缺字段 {key}"

    assert result["source_run_id"] == "run-test"
    assert result["source_params_digest"] == "digest-abc123"
    assert len(result["geometry_config_sha256"]) == 64
    assert result["source_files"] == {
        "run": "run.json",
        "perception": "perception.jsonl",
        "evaluation": "not_available",
        "ground_truth": "not_read",
    }


# ----------------------------------------------------------------------
# 9. CLI（无 CARLA / 无 YOLO）
# ----------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
CLI_PATH = os.path.join(PROJECT_ROOT, "scripts", "plan_carla_signals.py")


def _run_cli(*args):
    import subprocess
    return subprocess.run(
        [sys.executable, CLI_PATH, *args],
        capture_output=True, text=True, encoding="utf-8",
        cwd=PROJECT_ROOT, timeout=60,
    )


def test_cli_help_exits_zero():
    finished = _run_cli("--help")
    assert finished.returncode == 0
    assert "run-dir" in finished.stdout


def test_cli_without_geometry_writes_plan_and_template(tmp_path):
    records = _crossing_records(frames=20)
    run_dir = _write_run(tmp_path, records)

    finished = _run_cli("--run-dir", str(run_dir))
    assert finished.returncode == 3

    plan_path = run_dir / "signal_plan.json"
    template_path = run_dir / "geometry.template.json"
    assert plan_path.is_file()
    assert template_path.is_file()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    assert plan["status"] == "geometry_required"
    assert plan["plan"] is None
    template = json.loads(template_path.read_text(encoding="utf-8"))
    assert template["counting_lines"] == []


def test_cli_with_geometry_writes_plan(tmp_path):
    records = _crossing_records(frames=400, cross_frame=10)
    run_dir = _write_run(tmp_path, records)
    geom_path = tmp_path / "geometry.json"
    geom_path.write_text(json.dumps(_north_geometry(), ensure_ascii=False),
                         encoding="utf-8")

    finished = _run_cli("--run-dir", str(run_dir),
                        "--geometry", str(geom_path))
    assert finished.returncode == 0, finished.stderr

    plan = json.loads((run_dir / "signal_plan.json").read_text(encoding="utf-8"))
    assert plan["status"] == "degraded"
    assert plan["plan"] is not None
    assert plan["approaches"][0]["flow_vph"] == pytest.approx(9.0)
