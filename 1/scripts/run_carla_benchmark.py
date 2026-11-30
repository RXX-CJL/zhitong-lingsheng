# -*- coding: utf-8 -*-
"""CARLA 感知 benchmark：智瞳真实视觉检测 + CARLA 真值独立评测。

和旧 ``run_carla_demo.py`` 的区别：

  - **检测只看 CARLA 摄像头画面**，走生产入口
    ``image_recognizer.multi_model_detect`` + ``VehicleTracker``；
    不再用 CARLA actor 的速度/位置/灯态直接判违规。
  - CARLA actor 世界状态单独写 ``ground_truth.jsonl``，只用于评测。
  - 同步模式下用摄像头 ``image.frame`` 与 world tick 对齐；
    没有对齐或没有相机几何时，evaluation 明确写 ``uncomputable``。

用法::

    py -3 scripts/run_carla_benchmark.py --town Town03 --seed 20261126 --frames 300
    py -3 scripts/run_carla_benchmark.py --scene-config path/to/scene.json --camera-from-scene
    py -3 scripts/run_carla_benchmark.py --preflight

CARLA 未启动时：脚本不会加载 UE 场景，只写一份 ``status=unavailable`` 的
run.json 并以退出码 3 结束。默认输出目录：
``api/output/carla_experiments/<timestamp>-<town>-seed<seed>-<uuid>/``。
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import time

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_API_DIR = os.path.join(_PROJECT_ROOT, "api")
for _path in (_PROJECT_ROOT, _API_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

# Windows 控制台默认可能是 GBK；中文帮助/日志统一走 UTF-8，避免乱码。
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

from carla_session import CarlaWorldLease  # noqa: E402

from carla_benchmark import (  # noqa: E402
    BenchmarkConfig,
    load_scene_config,
    maps_match,
    run_session,
    scene_camera_override,
    transform_from_scene_dict,
)

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CARLA 感知 benchmark：智瞳视觉检测 + CARLA 真值独立评测",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--host", default="127.0.0.1", help="CARLA 服务器地址")
    parser.add_argument("--port", type=int, default=2000, help="CARLA 服务器端口")
    parser.add_argument("--town", default="Town03", help="地图名（有 --scene-config 时以配置为准）")
    parser.add_argument("--scene-config", default=None,
                        help="复用 carla_creator_workshop 保存的场景 JSON（v1/v2）")
    parser.add_argument("--camera-from-scene", action="store_true",
                        help="使用场景配置里的相机位姿/分辨率（否则用 CLI/CARLA_CAM_* 环境变量）")
    parser.add_argument("--seed", type=int, default=20261126, help="Python/NumPy/TrafficManager 随机种子")
    parser.add_argument("--frames", type=int, default=300, help="记录帧数（不含 warmup）")
    parser.add_argument("--warmup-frames", type=int, default=5,
                        help="记录前空跑帧数，用于模型/交通预热（不写入结果）")
    parser.add_argument("--dt", type=float, default=0.05, help="同步模式固定步长（秒）")
    parser.add_argument("--sync", dest="sync", action="store_true", default=True,
                        help="同步模式（默认；评测需要 tick 对齐）")
    parser.add_argument("--async", dest="sync", action="store_false",
                        help="异步模式（只记录数据，evaluation 会标记 uncomputable）")
    parser.add_argument("--vehicles", type=int, default=None,
                        help="随机车流数量；无场景配置时默认 20")
    parser.add_argument("--walkers", type=int, default=None,
                        help="随机行人数量；无场景配置时默认 10")
    parser.add_argument("--width", type=int, default=None, help="摄像头宽度")
    parser.add_argument("--height", type=int, default=None, help="摄像头高度")
    parser.add_argument("--fov", type=float, default=None, help="摄像头视场角")
    parser.add_argument("--models", default="vehicle",
                        help="逗号分隔：vehicle,traffic_light,helmet,lane（vehicle 始终保留）")
    parser.add_argument("--confidence", type=float, default=None,
                        help="检测置信度阈值；默认取 api/config.py 的 CONFIDENCE_THRESHOLD")
    parser.add_argument("--tracker-new-track-threshold", type=float, default=0.6,
                        help="ByteTrack 新轨迹创建阈值；用于单独评估低置信度轨迹召回")
    parser.add_argument("--tracker-high-threshold", type=float, default=0.5,
                        help="ByteTrack 高置信度关联阈值；与 new-track 阈值共同决定新轨迹门槛")
    parser.add_argument("--match-tolerance-px", type=float, default=20.0,
                        help="投影真值点到检测框的最大匹配距离（像素）")
    parser.add_argument("--max-depth-m", type=float, default=120.0,
                        help="只评测相机前方该深度内的真值")
    parser.add_argument("--frame-timeout-s", type=float, default=5.0,
                        help="同步模式等待摄像头帧的超时")
    parser.add_argument("--save-frames", action="store_true", help="额外保存摄像头原始帧 JPEG")
    parser.add_argument("--out-dir", default=os.path.join(_API_DIR, "output", "carla_experiments"),
                        help="实验结果根目录（每次运行自动建唯一子目录）")
    parser.add_argument("--run-id", default=None, help="覆盖自动生成的 run 目录名")
    parser.add_argument("--preflight", action="store_true",
                        help="只连接 CARLA 并打印版本/地图，不加载场景、不跑检测")
    return parser


def _parse_models(raw: str):
    wanted = [item.strip().lower() for item in str(raw or "").split(",") if item.strip()]
    allowed = {"vehicle", "traffic_light", "helmet", "lane"}
    unknown = [item for item in wanted if item not in allowed]
    if unknown:
        raise ValueError(f"未知模型: {unknown}，可选 {sorted(allowed)}")
    ordered = ["vehicle"] + [item for item in ("traffic_light", "helmet", "lane")
                             if item in wanted and item != "vehicle"]
    return tuple(dict.fromkeys(ordered))


def _scene_summary(scene):
    if not scene:
        return None
    return {
        "format": scene.get("format"),
        "path": scene.get("_source_path"),
        "sha256": scene.get("sha256"),
        "map": scene.get("map"),
        "vehicle_count": len(scene.get("vehicles") or []),
        "prop_count": len(scene.get("props") or []),
        "has_weather": bool(scene.get("weather")),
        "has_camera": bool(scene.get("camera")),
    }


def _apply_scene(source, scene, setup):
    """复用工坊配置：地图 / 天气 / 车辆 / 相机；不重建场景编辑器。"""
    requested = 0
    spawned = 0
    for item in scene.get("vehicles") or []:
        requested += 1
        try:
            transform = transform_from_scene_dict(item.get("transform") or {})
        except ValueError as exc:
            setup.setdefault("scene_vehicle_errors", []).append(
                f"{item.get('blueprint')}: {exc}")
            continue
        actor_id = source.spawn_vehicle_from_config(
            item.get("blueprint") or "vehicle.tesla.model3",
            transform, bool(item.get("autopilot", True)))
        if actor_id is not None:
            spawned += 1
    setup["scene_vehicles_requested"] = requested
    setup["scene_vehicles_spawned"] = spawned
    setup["scene_vehicle_fields_applied"] = ["blueprint", "transform", "autopilot"]
    setup["scene_vehicle_fields_ignored"] = [
        "behavior_mode", "target_speed_kmh", "ignore_lights_percent"]
    setup["weather_applied"] = bool(
        source.apply_weather(scene.get("weather") or {}))
    setup["traffic_lights_applied"] = False
    if scene.get("traffic_lights"):
        setup["traffic_lights_note"] = "工坊自定义配时未在本轮应用（第一阶段只做感知评测）"


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    # 固定 Python / NumPy 随机源；TrafficManager 在其创建后再固定。
    random.seed(int(args.seed))
    try:
        import numpy as np
        np.random.seed(int(args.seed) & 0xFFFFFFFF)
    except Exception:
        pass

    scene = None
    if args.scene_config:
        try:
            scene = load_scene_config(args.scene_config)
        except Exception as exc:
            print(f"[benchmark] 场景配置读取失败: {exc}", file=sys.stderr)
            return 2

    models = _parse_models(args.models)
    confidence = args.confidence
    if confidence is None:
        try:
            from config import Config  # type: ignore
            confidence = float(Config.CONFIDENCE_THRESHOLD)
        except Exception:
            confidence = 0.5

    config = BenchmarkConfig(
        seed=int(args.seed),
        frames=int(args.frames),
        warmup_frames=int(args.warmup_frames),
        sync=bool(args.sync),
        dt=float(args.dt),
        host=args.host,
        port=int(args.port),
        town=str((scene or {}).get("map") or args.town),
        models=models,
        confidence_threshold=float(confidence),
        tracker_new_track_threshold=float(args.tracker_new_track_threshold),
        tracker_high_threshold=float(args.tracker_high_threshold),
        match_tolerance_px=float(args.match_tolerance_px),
        max_depth_m=float(args.max_depth_m),
        frame_timeout_s=float(args.frame_timeout_s),
        save_frames=bool(args.save_frames),
        scene=_scene_summary(scene),
        run_id=args.run_id,
    )

    from carla_source import CarlaSource  # 延迟导入：--help 不触发 carla 依赖

    lease = CarlaWorldLease(
        args.host, int(args.port), owner="carla-benchmark"
    )
    if not lease.acquire():
        print(
            f"[benchmark] CARLA {args.host}:{args.port} 正被另一个智瞳会话占用；"
            "请先停止该会话或断开连接。",
            file=sys.stderr,
        )
        return 4

    source = None
    try:
        source = CarlaSource()
        connected = source.connect(args.host, int(args.port))
        if not connected:
            print(
                "[benchmark] 无法连接 CARLA。请先启动 CarlaUE4，再运行本脚本。",
                file=sys.stderr,
            )
            result = run_session(source, config, args.out_dir)
            print(
                f"[benchmark] 已写入降级 run.json: {result['run_dir']}",
                file=sys.stderr,
            )
            return 3

        server_info = source.get_server_info()
        print(f"[benchmark] 已连接 CARLA {args.host}:{args.port} "
              f"server={server_info.get('server_version')} "
              f"map={server_info.get('map')}")

        if args.preflight:
            print("[benchmark] preflight OK（未加载场景、未跑检测）")
            return 0

        target_map = (scene or {}).get("map") or args.town
        current_map = server_info.get("map")
        if maps_match(current_map, target_map):
            print(f"[benchmark] 已在目标地图 {target_map}，跳过重复 load_world")
        elif not source.load_town(target_map):
            print(f"[benchmark] 加载地图失败: {target_map}", file=sys.stderr)
            return 1
        if config.sync:
            if not source.set_synchronous_mode(config.dt):
                print("[benchmark] 同步模式开启失败", file=sys.stderr)
                return 1

        setup = {"map": target_map}
        tm_seed = source.set_traffic_manager_seed(config.seed)
        setup["traffic_manager_seed"] = tm_seed

        if scene is not None:
            _apply_scene(source, scene, setup)
            extra_vehicles = int(args.vehicles or 0)
            extra_walkers = int(args.walkers or 0)
        else:
            extra_vehicles = 20 if args.vehicles is None else int(args.vehicles)
            extra_walkers = 10 if args.walkers is None else int(args.walkers)

        if extra_vehicles > 0:
            ids = source.spawn_vehicles(extra_vehicles)
            setup["random_vehicles_requested"] = extra_vehicles
            setup["random_vehicles_spawned"] = len(ids)
        if extra_walkers > 0:
            ids = source.spawn_walkers(extra_walkers)
            setup["walkers_requested"] = extra_walkers
            setup["walkers_spawned"] = len(ids)

        setup["actors"] = {
            "scene_vehicles_requested": setup.get("scene_vehicles_requested", 0),
            "scene_vehicles_spawned": setup.get("scene_vehicles_spawned", 0),
            "random_vehicles_requested": setup.get("random_vehicles_requested", 0),
            "random_vehicles_spawned": setup.get("random_vehicles_spawned", 0),
            "walkers_requested": setup.get("walkers_requested", 0),
            "walkers_spawned": setup.get("walkers_spawned", 0),
            "initial_counts": source.get_actor_counts(),
        }

        cam = scene_camera_override(scene) if (scene and args.camera_from_scene) else {}
        width = int(args.width or cam.get("width") or 1280)
        height = int(args.height or cam.get("height") or 720)
        fov = float(args.fov or cam.get("fov") or 90.0)
        camera_source = "cli"
        if args.camera_from_scene and cam.get("env"):
            for key, value in cam["env"].items():
                os.environ[key] = str(value)
            camera_source = "scene"
        elif args.width or args.height or args.fov:
            camera_source = "cli"
        else:
            camera_source = "env_default"
        setup["camera_source"] = camera_source
        setup["camera_requested"] = {"width": width, "height": height, "fov": fov}

        if not source.attach_camera(width, height, fov, mount_on_vehicle=False):
            print("[benchmark] 摄像头挂载失败", file=sys.stderr)
            return 1

        config.setup_info = setup
        config.scene = _scene_summary(scene)
        result = run_session(source, config, args.out_dir)

        print(f"[benchmark] 状态={result['status']} 帧数={result.get('frames_captured')} "
              f"评测={result.get('evaluation_status')}")
        print(f"[benchmark] 输出目录: {result['run_dir']}")
        print("[benchmark]   run.json / perception.jsonl / ground_truth.jsonl / evaluation.json")
        return 0 if result["status"] in ("completed", "degraded") else 1
    finally:
        try:
            if source is not None:
                source.disconnect()
        finally:
            lease.release()

if __name__ == "__main__":
    sys.exit(main())
