# -*- coding: utf-8 -*-
r"""CARLA benchmark 数据契约 / 匹配评测 / 可复现性 / 离线降级测试。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_carla_benchmark.py -v

这些测试**不需要 CARLA 服务**，也不加载 YOLO：
  - 纯数据结构、匹配指标、场景配置解析、seed/参数序列化；
  - run_session 用 FakeSource / FakePipeline 验证文件分区与降级路径；
  - CLI 只验证 --help 在无 CARLA 依赖时能退出 0。
"""
import json
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from carla_benchmark import (  # noqa: E402
    BenchmarkConfig,
    build_run_metadata,
    evaluate,
    load_scene_config,
    make_ground_truth_record,
    make_perception_record,
    maps_match,
    params_digest,
    read_jsonl,
    run_session,
    sanitize_run_id,
    scene_camera_override,
    transform_from_scene_dict,
)
from carla_source import CarlaSource  # noqa: E402

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 相机在 (0,0,5) 朝 +X 看，fov=90、1000x1000 -> f=500。
# 世界点 (10,0,0) -> 像素 (500,750)；(10,1,0) -> (550,750)。
CAMERA = {
    "x": 0.0, "y": 0.0, "z": 5.0,
    "pitch": 0.0, "yaw": 0.0, "roll": 0.0,
    "width": 1000, "height": 1000, "fov": 90.0,
}


def _actor(actor_id, actor_type, x, y, z=0.0, blueprint=None):
    return {
        "id": actor_id,
        "type": actor_type,
        "blueprint": blueprint or (
            "vehicle.tesla.model3" if actor_type == "vehicle"
            else "walker.pedestrian.0001"),
        "location": {"x": x, "y": y, "z": z},
        "rotation": {"pitch": 0.0, "yaw": 0.0, "roll": 0.0},
        "velocity": 0.0,
    }


def _det(class_name, bbox, confidence=0.9, track_id=None):
    det = {"class_name": class_name, "bbox": bbox, "confidence": confidence}
    if track_id is not None:
        det["track_id"] = track_id
    return det


def _frame(frame_id, dets, actors, sim_time=None):
    sim_time = frame_id * 0.05 if sim_time is None else sim_time
    return (
        make_perception_record(
            frame_id=frame_id, simulation_time=sim_time,
            detections=dets, tracked_vehicles=[], alignment="sync_camera_frame"),
        make_ground_truth_record(
            frame_id=frame_id, simulation_time=sim_time, world_frame=frame_id,
            actors=actors, traffic_lights=[]),
    )


# --------------------------------------------------------------------------- #
# 1. 数据结构分区
# --------------------------------------------------------------------------- #
def test_perception_and_ground_truth_have_disjoint_schemas():
    perception, ground_truth = _frame(
        1, [_det("car", [480, 720, 520, 780])], [_actor(7, "vehicle", 10, 0)])

    assert "detections" in perception and "tracked_vehicles" in perception
    assert "actors" not in perception and "traffic_lights" not in perception

    assert "actors" in ground_truth and "traffic_lights" in ground_truth
    assert "detections" not in ground_truth and "tracked_vehicles" not in ground_truth
    assert "bbox_world_vertices" in ground_truth["actors"][0]

    # 任何一方都不允许把另一方的字段夹带进来
    assert not set(perception).intersection({"actors", "traffic_lights"})
    assert not set(ground_truth).intersection({"detections", "tracked_vehicles"})


def test_perception_record_normalizes_numpy_like_values_to_json_types():
    class FakeNumber:
        def __float__(self):
            return 0.75

    perception = make_perception_record(
        frame_id=3, simulation_time=0.15,
        detections=[{"class_name": "car", "bbox": [1, 2, 3, 4],
                     "confidence": FakeNumber(), "source_model": "vehicle"}],
        tracked_vehicles=[])

    json.dumps(perception)  # 必须能直接序列化
    assert isinstance(perception["detections"][0]["bbox"][0], float)
    assert isinstance(perception["detections"][0]["confidence"], float)


# --------------------------------------------------------------------------- #
# 2. 匹配指标边界
# --------------------------------------------------------------------------- #
def test_match_counts_tp_fp_fn_and_metrics():
    perception, ground_truth = _frame(
        1,
        dets=[
            _det("car", [480, 720, 520, 780]),   # 命中 GT 1
            _det("truck", [530, 720, 570, 780]), # 命中 GT 2
            _det("car", [700, 700, 740, 740]),   # 误检
        ],
        actors=[
            _actor(1, "vehicle", 10, 0),
            _actor(2, "vehicle", 10, 1),
        ])
    sample = evaluate([perception], [ground_truth], CAMERA)

    assert sample["status"] == "ok"
    overall = sample["summary"]["overall"]
    assert (overall["tp"], overall["fp"], overall["fn"]) == (2, 1, 0)
    assert overall["precision"] == pytest.approx(2 / 3)
    assert overall["recall"] == pytest.approx(1.0)
    assert overall["f1"] == pytest.approx(0.8)


def test_match_reports_missed_ground_truth_as_fn():
    perception, ground_truth = _frame(
        1, [_det("car", [480, 720, 520, 780])],
        [_actor(1, "vehicle", 10, 0), _actor(2, "vehicle", 10, 1)])
    sample = evaluate([perception], [ground_truth], CAMERA)

    overall = sample["summary"]["overall"]
    assert (overall["tp"], overall["fp"], overall["fn"]) == (1, 0, 1)
    assert overall["precision"] == pytest.approx(1.0)
    assert overall["recall"] == pytest.approx(0.5)


def test_ground_truth_outside_image_is_excluded_not_counted_as_fn():
    perception, ground_truth = _frame(
        1, [_det("car", [480, 720, 520, 780])],
        [
            _actor(1, "vehicle", 10, 0),
            _actor(2, "vehicle", 10, 20),   # u=1500，画面外
            _actor(3, "vehicle", -10, 0),   # 相机背后
        ])
    sample = evaluate([perception], [ground_truth], CAMERA)

    overall = sample["summary"]["overall"]
    assert overall["gt_in_view"] == 1
    assert overall["gt_out_of_view"] == 2
    assert (overall["tp"], overall["fp"], overall["fn"]) == (1, 0, 0)


def test_match_is_one_to_one():
    perception, ground_truth = _frame(
        1, [_det("car", [480, 700, 530, 800])],
        [_actor(1, "vehicle", 10, 0), _actor(2, "vehicle", 10, 0.2)])
    sample = evaluate([perception], [ground_truth], CAMERA)

    overall = sample["summary"]["overall"]
    assert (overall["tp"], overall["fp"], overall["fn"]) == (1, 0, 1)


def test_class_groups_do_not_cross_match():
    perception, ground_truth = _frame(
        1,
        dets=[
            _det("car", [480, 720, 520, 780]),
            _det("person", [480, 720, 520, 780], confidence=0.8),
        ],
        actors=[
            _actor(1, "vehicle", 10, 0),
            _actor(2, "walker", 10, 0),
        ])
    sample = evaluate([perception], [ground_truth], CAMERA)

    vehicle = sample["summary"]["vehicle"]
    pedestrian = sample["summary"]["pedestrian"]
    assert (vehicle["tp"], vehicle["fp"], vehicle["fn"]) == (1, 0, 0)
    assert (pedestrian["tp"], pedestrian["fp"], pedestrian["fn"]) == (1, 0, 0)


def test_no_camera_geometry_is_uncomputable_and_fabricates_nothing():
    perception, ground_truth = _frame(
        1, [_det("car", [480, 720, 520, 780])], [_actor(1, "vehicle", 10, 0)])
    sample = evaluate([perception], [ground_truth], None)

    assert sample["status"] == "uncomputable"
    assert sample["summary"] is None
    assert "camera" in sample["reason"].lower()


def test_misaligned_frames_are_not_silently_evaluated():
    perception, _ = _frame(1, [_det("car", [480, 720, 520, 780])], [])
    _, ground_truth = _frame(
        2, [], [_actor(1, "vehicle", 10, 0)])
    sample = evaluate([perception], [ground_truth], CAMERA)

    assert sample["status"] == "uncomputable"
    assert sample["summary"] is None
    assert sample["alignment"]["frames_misaligned"] == 1
    assert "align" in sample["reason"].lower()


def test_empty_frames_report_no_data_without_fake_zero_metrics():
    perception, ground_truth = _frame(1, [], [])
    sample = evaluate([perception], [ground_truth], CAMERA)

    assert sample["status"] == "no_data"
    assert sample["summary"] is None


def test_matched_ground_truth_records_projection_for_audit():
    perception, ground_truth = _frame(
        1, [_det("car", [480, 720, 520, 780])], [_actor(1, "vehicle", 10, 0)])
    sample = evaluate([perception], [ground_truth], CAMERA)

    frame = sample["per_frame"][0]
    gt = frame["ground_truth"][0]
    assert gt["in_view"] is True
    assert gt["projected_px"] == pytest.approx([500.0, 750.0])
    assert frame["matches"][0]["gt_id"] == 1
    assert frame["matches"][0]["distance_px"] == pytest.approx(0.0)


# --------------------------------------------------------------------------- #
# 3. seed / 参数序列化 / 场景配置
# --------------------------------------------------------------------------- #
def _config(**overrides):
    base = dict(seed=20261126, frames=2, warmup_frames=0, sync=True, dt=0.05,
                town="Town03", models=("vehicle",), confidence_threshold=0.5,
                tracker_new_track_threshold=0.6, tracker_high_threshold=0.5,
                match_tolerance_px=20.0, max_depth_m=120.0)
    base.update(overrides)
    return BenchmarkConfig(**base)


def test_run_metadata_roundtrips_through_json():
    meta = build_run_metadata(
        run_id="run-1", config=_config(), camera_geom=CAMERA,
        scene_info={"map": "Town03"}, server_info={"server_version": "0.9.16"},
        created_at="2026-11-26T12:00:00")
    loaded = json.loads(json.dumps(meta, ensure_ascii=False))

    assert loaded == meta
    assert loaded["seed"]["python"] == 20261126
    assert loaded["simulation"]["frames_requested"] == 2
    assert loaded["camera"]["geom"]["width"] == 1000
    assert loaded["perception"]["tracker_new_track_threshold"] == pytest.approx(0.6)
    assert loaded["perception"]["tracker_high_threshold"] == pytest.approx(0.5)


def test_params_digest_is_stable_and_seed_sensitive():
    meta_a = build_run_metadata(
        run_id="run-1", config=_config(seed=1), camera_geom=CAMERA,
        created_at="2026-11-26T12:00:00")
    meta_b = build_run_metadata(
        run_id="run-1", config=_config(seed=1), camera_geom=CAMERA,
        created_at="2026-11-26T12:00:00")
    meta_c = build_run_metadata(
        run_id="run-1", config=_config(seed=2), camera_geom=CAMERA,
        created_at="2026-11-26T12:00:00")

    assert params_digest(meta_a) == params_digest(meta_b)
    assert params_digest(meta_a) != params_digest(meta_c)
    meta_d = build_run_metadata(
        run_id="run-1", config=_config(seed=1, tracker_new_track_threshold=0.3),
        camera_geom=CAMERA, created_at="2026-11-26T12:00:00")
    assert params_digest(meta_a) != params_digest(meta_d)
    meta_e = build_run_metadata(
        run_id="run-1", config=_config(seed=1, tracker_high_threshold=0.3),
        camera_geom=CAMERA, created_at="2026-11-26T12:00:00")
    assert params_digest(meta_a) != params_digest(meta_e)


def test_scene_config_loader_accepts_workshop_v2_and_hashes(tmp_path):
    path = tmp_path / "scene.json"
    path.write_text(json.dumps({
        "format": "carla_creator_workshop_scene_v2",
        "map": "Town03",
        "weather": {"cloudiness": 10.0},
        "vehicles": [{"blueprint": "vehicle.tesla.model3",
                      "transform": {"location": {"x": 1, "y": 2, "z": 0.3},
                                    "rotation": {"pitch": 0, "yaw": 90, "roll": 0}},
                      "autopilot": False}],
        "camera": {"fov": 90.0, "image_size_x": 1280, "image_size_y": 720},
    }), encoding="utf-8")

    scene = load_scene_config(str(path))
    assert scene["map"] == "Town03"
    assert len(scene["sha256"]) == 64
    assert scene["vehicles"][0]["blueprint"] == "vehicle.tesla.model3"


def test_scene_config_loader_rejects_foreign_format(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"format": "something_else"}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_scene_config(str(path))


# --------------------------------------------------------------------------- #
# 4. run_session：文件分区 + 无 CARLA 降级（不启动仿真）
# --------------------------------------------------------------------------- #
class FakePipeline:
    def process(self, frame, simulation_time):
        return {
            "detections": [_det("car", [480, 720, 520, 780])],
            "tracked_vehicles": [{
                "id": 1, "track_id": 1, "class_name": "car",
                "bbox": [480, 720, 520, 780], "confidence": 0.9,
            }],
            "inference_ms": 3.0,
        }

    def model_info(self):
        return {"sequence": ["vehicle"], "paths": {"vehicle": "fake.pt"}}


class FakeSource:
    def __init__(self, connected=True):
        self.connected = connected
        self.frame = 0

    def is_connected(self):
        return self.connected

    def tick(self):
        self.frame += 1
        return True

    def get_world_frame(self):
        return self.frame

    def wait_for_frame(self, frame_id, timeout=5.0):
        return b"fake-frame", {
            "frame": frame_id, "timestamp": frame_id * 0.05,
            "width": 1000, "height": 1000,
        }

    def get_frame_with_meta(self):
        self.frame += 1
        return b"fake-frame", {
            "frame": self.frame, "timestamp": self.frame * 0.05,
            "width": 1000, "height": 1000,
        }

    def get_all_actors_state(self):
        return [_actor(1, "vehicle", 10, 0)]

    def get_traffic_lights(self):
        return []

    def get_camera_geom(self):
        return dict(CAMERA)

    def get_actor_counts(self):
        return {"vehicles": 1, "walkers": 0}

    def get_server_info(self):
        return {"server_version": "fake"}


def test_run_session_writes_partitioned_files(tmp_path):
    result = run_session(
        FakeSource(), _config(frames=2), str(tmp_path),
        pipeline_factory=lambda _cfg: FakePipeline())

    assert result["status"] == "completed"
    run_dir = result["run_dir"]
    for name in ("run.json", "perception.jsonl", "ground_truth.jsonl", "evaluation.json"):
        assert os.path.exists(os.path.join(run_dir, name)), name

    perception = read_jsonl(os.path.join(run_dir, "perception.jsonl"))
    ground_truth = read_jsonl(os.path.join(run_dir, "ground_truth.jsonl"))
    assert len(perception) == 2 and len(ground_truth) == 2
    assert "actors" not in perception[0]
    assert "detections" not in ground_truth[0]

    evaluation = json.load(open(os.path.join(run_dir, "evaluation.json"), encoding="utf-8"))
    assert evaluation["status"] == "ok"
    assert evaluation["summary"]["overall"]["tp"] == 2


def test_run_session_executes_and_resets_pipeline_during_warmup(tmp_path):
    class WarmupPipeline(FakePipeline):
        def __init__(self):
            self.process_calls = 0
            self.reset_after = None

        def process(self, frame, simulation_time):
            self.process_calls += 1
            return super().process(frame, simulation_time)

        def reset(self):
            self.reset_after = self.process_calls

    pipeline = WarmupPipeline()
    result = run_session(
        FakeSource(), _config(frames=1, warmup_frames=2), str(tmp_path),
        pipeline_factory=lambda _cfg: pipeline)

    assert result["status"] == "completed"
    assert pipeline.process_calls == 3
    assert pipeline.reset_after == 2


def test_run_session_without_carla_writes_unavailable_and_stops(tmp_path):
    result = run_session(
        FakeSource(connected=False), _config(frames=2), str(tmp_path),
        pipeline_factory=lambda _cfg: FakePipeline())

    assert result["status"] == "unavailable"
    run_dir = result["run_dir"]
    run = json.load(open(os.path.join(run_dir, "run.json"), encoding="utf-8"))
    assert run["status"] == "unavailable"
    assert "CARLA" in run["reason"]
    assert not os.path.exists(os.path.join(run_dir, "perception.jsonl"))
    assert not os.path.exists(os.path.join(run_dir, "ground_truth.jsonl"))

def test_run_session_camera_tick_mismatch_is_not_evaluated(tmp_path):
    class LaggingSource(FakeSource):
        def wait_for_frame(self, frame_id, timeout=5.0):
            # 摄像头帧比当前 tick 多 1：不能拿它冒充对齐
            return b"stale-frame", {
                "frame": frame_id + 1, "timestamp": frame_id * 0.05,
                "width": 1000, "height": 1000,
            }

    result = run_session(
        LaggingSource(), _config(frames=1), str(tmp_path),
        pipeline_factory=lambda _cfg: FakePipeline())

    assert result["status"] == "completed"
    perception = read_jsonl(os.path.join(result["run_dir"], "perception.jsonl"))[0]
    ground_truth = read_jsonl(os.path.join(result["run_dir"], "ground_truth.jsonl"))[0]
    assert perception["simulation_time"] == pytest.approx(0.10)   # camera frame 2
    assert ground_truth["simulation_time"] == pytest.approx(0.05)  # world tick 1

    evaluation = json.load(open(
        os.path.join(result["run_dir"], "evaluation.json"), encoding="utf-8"))
    assert evaluation["status"] == "uncomputable"
    assert evaluation["summary"] is None
    assert evaluation["alignment"]["frames_misaligned"] == 1


def test_run_id_is_sanitized_for_windows_paths():
    assert sanitize_run_id("a/b:c d") == "a-b-c-d"
    assert sanitize_run_id("") != ""
    assert sanitize_run_id("...") != ""
    assert "/" not in sanitize_run_id("x/y")
    assert "\\" not in sanitize_run_id("x\\y")


def test_run_session_tick_failure_is_reported(tmp_path):
    class NoTickSource(FakeSource):
        def tick(self):
            return False

    result = run_session(
        NoTickSource(), _config(frames=1), str(tmp_path),
        pipeline_factory=lambda _cfg: FakePipeline())

    assert result["status"] == "failed"
    run = json.load(open(
        os.path.join(result["run_dir"], "run.json"), encoding="utf-8"))
    assert run["status"] == "failed"
    assert "tick" in run["reason"].lower()


def test_run_session_pipeline_init_failure_is_reported(tmp_path):
    def boom(_cfg):
        raise RuntimeError("model missing")

    result = run_session(
        FakeSource(), _config(frames=1), str(tmp_path), pipeline_factory=boom)

    assert result["status"] == "failed"
    run = json.load(open(
        os.path.join(result["run_dir"], "run.json"), encoding="utf-8"))
    assert run["status"] == "failed"
    assert "model missing" in run["reason"]
    assert not os.path.exists(
        os.path.join(result["run_dir"], "perception.jsonl"))


def test_async_session_is_recorded_but_not_evaluated(tmp_path):
    result = run_session(
        FakeSource(), _config(frames=1, sync=False), str(tmp_path),
        pipeline_factory=lambda _cfg: FakePipeline())

    evaluation = json.load(open(
        os.path.join(result["run_dir"], "evaluation.json"), encoding="utf-8"))
    assert evaluation["status"] == "uncomputable"
    assert "async" in evaluation["reason"].lower()
    assert len(read_jsonl(os.path.join(result["run_dir"], "perception.jsonl"))) == 1


# --------------------------------------------------------------------------- #
# 5. CLI 在无 CARLA 依赖时可用
# --------------------------------------------------------------------------- #
def test_modules_import_and_connect_degrades_when_carla_package_missing():
    code = r'''
import sys

class Blocker:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "carla" or fullname.startswith("carla."):
            raise ImportError("blocked by offline test")
        return None

sys.meta_path.insert(0, Blocker())
import carla_source
import carla_benchmark

assert carla_source._CARLA_AVAILABLE is False
src = carla_source.CarlaSource()
assert src.connect("127.0.0.1", 2000) is False
assert src.get_frame() is None
print("offline-import-ok")
'''
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [os.path.join(PROJECT_ROOT, "api"), PROJECT_ROOT, env.get("PYTHONPATH", "")])
    completed = subprocess.run(
        [sys.executable, "-c", code], cwd=PROJECT_ROOT, env=env,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=60)

    assert completed.returncode == 0, completed.stderr
    assert "offline-import-ok" in completed.stdout


def test_cli_help_works_without_carla_server():
    script = os.path.join(PROJECT_ROOT, "scripts", "run_carla_benchmark.py")
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [os.path.join(PROJECT_ROOT, "api"), PROJECT_ROOT, env.get("PYTHONPATH", "")])
    completed = subprocess.run(
        [sys.executable, script, "--help"],
        cwd=PROJECT_ROOT, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=60)

    assert completed.returncode == 0, completed.stderr
    assert "CARLA" in completed.stdout
    assert "--seed" in completed.stdout
    assert "--tracker-new-track-threshold" in completed.stdout
    assert "--tracker-high-threshold" in completed.stdout


# --------------------------------------------------------------------------- #
# 6. CarlaSource 最小扩展：帧号对齐 / 世界真值 / TM seed / 场景相机
# --------------------------------------------------------------------------- #
from types import SimpleNamespace  # noqa: E402


class _FakeImage:
    def __init__(self, frame=42, timestamp=2.1, width=2, height=2):
        self.raw_data = bytes(range(width * height * 4))
        self.frame = frame
        self.timestamp = timestamp
        self.width = width
        self.height = height


class _FakeTransform:
    def __init__(self, x=1.0, y=2.0, z=0.0, yaw=90.0):
        self.location = SimpleNamespace(x=x, y=y, z=z)
        self.rotation = SimpleNamespace(pitch=0.0, yaw=yaw, roll=0.0)


class _FakeActor:
    def __init__(self, actor_id, type_id, x=1.0, y=2.0):
        self.id = actor_id
        self.type_id = type_id
        self.is_alive = True
        self._tf = _FakeTransform(x=x, y=y)
        self._velocity = SimpleNamespace(x=3.0, y=4.0, z=0.0)

    def get_transform(self):
        return self._tf

    def get_velocity(self):
        return self._velocity


class _FakeActorList(list):
    def filter(self, pattern):
        import fnmatch
        return _FakeActorList(
            [a for a in self if fnmatch.fnmatch(a.type_id, pattern)])


class _FakeWorld:
    def __init__(self, actors=None, weather=None):
        self._actors = _FakeActorList(actors or [])
        self.weather = weather or SimpleNamespace(cloudiness=0.0, precipitation=0.0)

    def get_actors(self):
        return self._actors

    def get_weather(self):
        return self.weather

    def set_weather(self, weather):
        self.weather = weather

    def get_snapshot(self):
        return SimpleNamespace(frame=99)


class _FakeTM:
    def __init__(self):
        self.seed = None

    def set_random_device_seed(self, seed):
        self.seed = int(seed)


class _FakeClient:
    def __init__(self):
        self.tm = _FakeTM()

    def get_trafficmanager(self, port):
        return self.tm


def test_carla_source_stores_camera_frame_and_tick_meta():
    source = CarlaSource()
    source._on_camera_image(_FakeImage(frame=42, timestamp=2.1))

    frame, meta = source.get_frame_with_meta()
    assert frame.shape == (2, 2, 3)
    assert meta["frame"] == 42
    assert meta["timestamp"] == pytest.approx(2.1)
    assert meta["width"] == 2 and meta["height"] == 2


def test_carla_source_camera_geom_is_a_copy():
    source = CarlaSource()
    source._camera_geom = dict(CAMERA)

    geom = source.get_camera_geom()
    geom["width"] = 1

    assert source.get_camera_geom()["width"] == 1000


def test_carla_source_world_truth_includes_only_vehicles_and_walkers():
    source = CarlaSource()
    source._connected = True
    source._world = _FakeWorld([
        _FakeActor(1, "vehicle.tesla.model3"),
        _FakeActor(2, "walker.pedestrian.0001"),
        _FakeActor(3, "traffic.traffic_light"),
    ])

    states = source.get_all_actors_state()

    assert [s["type"] for s in states] == ["vehicle", "walker"]
    assert states[0]["blueprint"] == "vehicle.tesla.model3"
    assert states[0]["velocity"] == pytest.approx(5.0)


def test_carla_source_captures_world_bounding_box_vertices():
    class _FakeBoundingBox:
        def get_world_vertices(self, transform):
            return [SimpleNamespace(x=float(i), y=float(i + 1), z=float(i + 2))
                    for i in range(8)]

    actor = _FakeActor(9, "vehicle.tesla.model3")
    actor.bounding_box = _FakeBoundingBox()
    source = CarlaSource()
    source._connected = True
    source._world = _FakeWorld([actor])

    state = source.get_all_actors_state()[0]

    assert len(state["bbox_world_vertices"]) == 8
    assert state["bbox_world_vertices"][0] == {"x": 0.0, "y": 1.0, "z": 2.0}


def test_carla_source_traffic_manager_seed_reports_applied():
    source = CarlaSource()
    source._connected = True
    source._world = _FakeWorld([])
    source._client = _FakeClient()

    result = source.set_traffic_manager_seed(7)

    assert result["applied"] is True
    assert result["seed"] == 7
    assert source._client.tm.seed == 7

def test_carla_source_applies_weather_fields():
    source = CarlaSource()
    source._connected = True
    source._world = _FakeWorld([])

    ok = source.apply_weather(
        {"cloudiness": 55.0, "precipitation": 10.0, "unknown": 1.0})

    assert ok is True
    assert source._world.weather.cloudiness == pytest.approx(55.0)
    assert source._world.weather.precipitation == pytest.approx(10.0)
    assert not hasattr(source._world.weather, "unknown")


def test_scene_camera_override_reads_workshop_camera_block():
    scene = {
        "camera": {
            "fov": 80.0, "image_size_x": 640, "image_size_y": 480,
            "transform": {
                "location": {"x": 1.0, "y": 2.0, "z": 3.0},
                "rotation": {"pitch": -20.0, "yaw": 180.0, "roll": 0.0},
            },
        },
    }
    override = scene_camera_override(scene)

    assert override["width"] == 640 and override["height"] == 480
    assert override["fov"] == pytest.approx(80.0)
    assert override["env"]["CARLA_CAM_X"] == pytest.approx(1.0)
    assert override["env"]["CARLA_CAM_YAW"] == pytest.approx(180.0)


def test_maps_match_skips_reloading_the_current_map():
    assert maps_match("Town10HD_Opt", "Town10HD_Opt") is True
    assert maps_match("/Game/Carla/Maps/Town03", "Town03") is True
    assert maps_match("Town10HD_Opt", "Town03") is False
    assert maps_match(None, "Town03") is False


def test_transform_from_scene_dict_normalizes_numbers():
    t = transform_from_scene_dict({
        "location": {"x": "1", "y": 2, "z": 0},
        "rotation": {"pitch": 0, "yaw": "90", "roll": 0},
    })
    assert t["location"] == {"x": 1.0, "y": 2.0, "z": 0.0}
    assert t["rotation"]["yaw"] == pytest.approx(90.0)

    with pytest.raises(ValueError):
        transform_from_scene_dict({"location": {"x": 1}})