# -*- coding: utf-8 -*-
"""SinD 真实路口数据 → 俯瞰孪生窗口。

数据来源：
  F:\\AI\\SinD\\SinD-main\\SinD-main
    Data/<城市>/<记录>/Veh_smoothed_tracks.csv   地面坐标轨迹（10Hz）
    Data/<城市>/<记录>/TrafficLight_*.csv        8 路灯状态变化
    datasets/SinD_dataset/output_json/*_map.json  路口地面几何

边界（必须如实展示）：
  - 这是数据集真值轨迹，不是本系统 YOLO 检测结果。
  - 信号灯只按“同步变化”聚类为相位组，不猜测南北/东西。
  - 输出是离线回放和建议，不控制真实信号机。
  - SinD 数据集为非商业许可，使用需引用。
"""
from __future__ import annotations

import bisect
import csv
import json
import math
import os
from collections import defaultdict
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

DEFAULT_ROOT = r"F:\AI\SinD\SinD-main\SinD-main"
MAP_DIR_REL = os.path.join("datasets", "SinD_dataset", "output_json")
CITY_MAP = {
    "Tianjin": "tj_map.json",
    "Chongqing": "cqNR_map.json",
    "Changchun": "cc_map.json",
    "Xi'an": "xa_map.json",
    "Xian": "xa_map.json",
}

RAW_FPS = 10.0
QUEUE_SPEED_MPS = 0.5
QUEUE_RADIUS_M = 60.0
FLOW_RING_M = 25.0

LICENSE_NOTE = (
    "SinD Dataset (Tsinghua SOTIF) — 非商业用途；使用请引用 "
    "arXiv:2209.02297（SinD v1.0）或 arXiv:2607.16943（SinD v2.0）。"
)


def resolve_root(root: Optional[str] = None) -> str:
    path = root or os.environ.get("SIND_ROOT") or DEFAULT_ROOT
    path = os.path.abspath(path)
    if not os.path.isdir(path):
        raise FileNotFoundError(
            f"SinD 根目录不存在：{path}。可通过环境变量 SIND_ROOT 覆盖。")
    return path


def _city_abbr(city: str) -> str:
    return {
        "Tianjin": "tj", "Chongqing": "cq", "Changchun": "cc", "Xi'an": "xa",
        "Xian": "xa",
    }.get(city, city[:2].lower())


def _safe_key(city: str, name: str) -> str:
    raw = f"{_city_abbr(city)}_{name}"
    out = []
    for ch in raw:
        out.append(ch if (ch.isalnum() or ch in "_-") else "_")
    return "".join(out)[:80]


def _last_timestamp_s(path: str) -> float:
    """不读整个 36MB CSV，只读尾部估算记录时长。"""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - 16384))
            chunk = f.read().decode("utf-8", "ignore").splitlines()
        for line in reversed(chunk):
            parts = line.split(",")
            if len(parts) > 2:
                try:
                    return max(0.0, float(parts[2]) / 1000.0)
                except ValueError:
                    continue
    except OSError:
        pass
    return 0.0


def _line_count(path: str) -> Optional[int]:
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return max(0, sum(1 for _ in f) - 1)
    except OSError:
        return None


def _read_recording_meta(path: str) -> Dict:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        return rows[0] if rows else {}
    except OSError:
        return {}


def _parse_duration(value) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip().lower().replace("s", "")
    try:
        return float(text)
    except ValueError:
        return None


@lru_cache(maxsize=16)
def _load_vehicle_csv(path: str) -> Dict:
    """解析整段轨迹并缓存。129k 行约 20–40MB 内存，单次加载后复用。"""
    frames: Dict[int, List[Tuple]] = defaultdict(list)
    classes: Dict[int, str] = {}
    min_x = min_y = math.inf
    max_x = max_y = -math.inf
    max_ts = 0.0
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                fid = int(float(row["frame_id"]))
                tid = int(float(row["track_id"]))
                x = float(row["x"])
                y = float(row["y"])
            except (KeyError, TypeError, ValueError):
                continue
            cls = str(row.get("agent_type") or "unknown")
            try:
                vx = float(row.get("vx") or 0.0)
                vy = float(row.get("vy") or 0.0)
                yaw = float(row.get("yaw_rad") or 0.0)
                length = float(row.get("length") or 4.5)
                width = float(row.get("width") or 1.8)
                ts = float(row.get("timestamp_ms") or 0.0)
            except ValueError:
                vx = vy = yaw = 0.0
                length, width, ts = 4.5, 1.8, 0.0
            classes[tid] = cls
            frames[fid].append((tid, cls, x, y, vx, vy, yaw, length, width))
            min_x, max_x = min(min_x, x), max(max_x, x)
            min_y, max_y = min(min_y, y), max(max_y, y)
            max_ts = max(max_ts, ts)
    return {
        "frames": dict(frames),
        "bounds": {
            "min_x": min_x if math.isfinite(min_x) else -50.0,
            "max_x": max_x if math.isfinite(max_x) else 50.0,
            "min_y": min_y if math.isfinite(min_y) else -50.0,
            "max_y": max_y if math.isfinite(max_y) else 50.0,
        },
        "duration_s": max_ts / 1000.0,
        "vehicle_count": len(classes),
    }


@lru_cache(maxsize=16)
def _load_signals(path: str) -> Tuple[Tuple[float, Tuple[int, ...]], ...]:
    if not path or not os.path.exists(path):
        return ()
    rows: List[Tuple[float, Tuple[int, ...]]] = []
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            return ()
        light_idx = [i for i, h in enumerate(header)
                     if "traffic light" in h.lower()]
        for row in reader:
            if len(row) <= max(light_idx or [1]):
                continue
            try:
                t = float(row[1]) / 1000.0
                states = tuple(int(float(row[i])) for i in light_idx)
            except (ValueError, IndexError):
                continue
            rows.append((t, states))
    rows.sort(key=lambda item: item[0])
    return tuple(rows)


@lru_cache(maxsize=16)
def _load_map(path: Optional[str]) -> Dict:
    if not path or not os.path.exists(path):
        return {"drivable_area": [], "road_divider": [], "pedestrian_area": []}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {"drivable_area": [], "road_divider": [], "pedestrian_area": []}

    def _polys(key):
        out = []
        for poly in (data.get(key) or []):
            pts = []
            for p in poly:
                try:
                    pts.append([float(p[0]), float(p[1])])
                except (TypeError, ValueError, IndexError):
                    continue
            if len(pts) >= 2:
                out.append(pts)
        return out

    return {
        "drivable_area": _polys("drivable_area"),
        "road_divider": _polys("road_divider"),
        "pedestrian_area": _polys("pedestrian_area"),
    }


def _collect_recordings(root: str) -> List[Dict]:
    data_dir = os.path.join(root, "Data")
    if not os.path.isdir(data_dir):
        raise FileNotFoundError(f"SinD Data 目录不存在：{data_dir}")
    out: List[Dict] = []
    for city in sorted(os.listdir(data_dir)):
        city_dir = os.path.join(data_dir, city)
        if not os.path.isdir(city_dir):
            continue
        for name in sorted(os.listdir(city_dir)):
            rec_dir = os.path.join(city_dir, name)
            veh = os.path.join(rec_dir, "Veh_smoothed_tracks.csv")
            if not os.path.isfile(veh):
                continue
            meta = _read_recording_meta(os.path.join(rec_dir, "recording_metas.csv"))
            duration = _parse_duration(meta.get("Record duration"))
            if duration is None:
                duration = _last_timestamp_s(veh)
            meta_veh = os.path.join(rec_dir, "Veh_tracks_meta.csv")
            vehicle_count = _line_count(meta_veh)
            signal_path = None
            for fn in os.listdir(rec_dir):
                if fn.lower().startswith("trafficlight") or fn == "Traffic_Lights.csv":
                    signal_path = os.path.join(rec_dir, fn)
                    break
            map_name = CITY_MAP.get(city)
            map_path = os.path.join(root, MAP_DIR_REL, map_name) if map_name else None
            out.append({
                "key": _safe_key(city, name),
                "city": city,
                "name": name,
                "path": veh,
                "signal_path": signal_path,
                "map_path": map_path,
                "duration_s": round(float(duration or 0.0), 1),
                "vehicle_count": vehicle_count,
                "raw_fps": RAW_FPS,
                "has_video": False,
            })
    return out


def list_recordings(root: Optional[str] = None) -> List[Dict]:
    root = resolve_root(root)
    return [
        {k: v for k, v in rec.items() if k not in ("path", "signal_path", "map_path")}
        for rec in _collect_recordings(root)
    ]


def _find_recording(root: str, key: str) -> Dict:
    for rec in _collect_recordings(root):
        if rec["key"] == key:
            return rec
    raise ValueError(f"未知 SinD 记录：{key}")


def _states_at(signals: Sequence[Tuple[float, Tuple[int, ...]]],
               t: float) -> Tuple[int, ...]:
    if not signals:
        return ()
    times = [item[0] for item in signals]
    idx = bisect.bisect_right(times, t) - 1
    if idx < 0:
        idx = 0
    return signals[idx][1]


def _state_name(value: int) -> str:
    return {0: "red", 1: "green", 3: "yellow"}.get(value, "unknown")


def _group_lights(signals: Sequence[Tuple[float, Tuple[int, ...]]]) -> List[Dict]:
    if not signals:
        return []
    n = len(signals[0][1])
    signatures: Dict[Tuple[int, ...], List[int]] = defaultdict(list)
    for i in range(n):
        signature = tuple(states[i] for _, states in signals)
        signatures[signature].append(i + 1)
    groups = []
    for idx, (_sig, lights) in enumerate(sorted(signatures.items(),
                                                key=lambda item: item[1][0])):
        groups.append({"id": chr(65 + idx), "lights": lights})
    return groups


def _region(x: float, y: float) -> str:
    if abs(x) >= abs(y):
        return "+x" if x >= 0 else "-x"
    return "+y" if y >= 0 else "-y"


_REGION_LABEL = {
    "+x": "东侧进口（+x）",
    "-x": "西侧进口（-x）",
    "+y": "北侧进口（+y）",
    "-y": "南侧进口（-y）",
}


def _bounds_with_map(bounds: Dict, map_data: Dict) -> Dict:
    min_x, max_x = bounds["min_x"], bounds["max_x"]
    min_y, max_y = bounds["min_y"], bounds["max_y"]
    for key in ("drivable_area", "road_divider", "pedestrian_area"):
        for poly in (map_data.get(key) or []):
            for x, y in poly:
                min_x, max_x = min(min_x, x), max(max_x, x)
                min_y, max_y = min(min_y, y), max(max_y, y)
    return {"min_x": round(min_x, 2), "max_x": round(max_x, 2),
            "min_y": round(min_y, 2), "max_y": round(max_y, 2)}


def _vehicle_dict(v: Tuple) -> Dict:
    tid, cls, x, y, vx, vy, yaw, length, width = v
    return {
        "track_id": tid,
        "class": cls,
        "x": round(x, 3),
        "y": round(y, 3),
        "vx": round(vx, 3),
        "vy": round(vy, 3),
        "yaw": round(yaw, 4),
        "length": round(length, 2),
        "width": round(width, 2),
        "speed": round(math.hypot(vx, vy), 3),
    }


def _compute_stats(frames: List[Dict], raw_frames: Dict[int, List[Tuple]],
                   signals: Sequence[Tuple[float, Tuple[int, ...]]],
                   groups: List[Dict], start_s: float, end_s: float) -> Dict:
    queue_by_region = {k: 0 for k in _REGION_LABEL}
    speed_sum = {k: 0.0 for k in _REGION_LABEL}
    speed_count = {k: 0 for k in _REGION_LABEL}
    flow_by_region = {k: 0 for k in _REGION_LABEL}
    seen_tracks = set()

    for frame in frames:
        for v in frame["vehicles"]:
            seen_tracks.add(v["track_id"])
            r = _region(v["x"], v["y"])
            speed_sum[r] += v["speed"]
            speed_count[r] += 1

    if frames:
        for v in frames[-1]["vehicles"]:
            if v["speed"] < QUEUE_SPEED_MPS and math.hypot(v["x"], v["y"]) <= QUEUE_RADIUS_M:
                queue_by_region[_region(v["x"], v["y"])] += 1

    prev_dist: Dict[int, float] = {}
    for frame in frames:
        for v in frame["vehicles"]:
            tid = v["track_id"]
            dist = math.hypot(v["x"], v["y"])
            old = prev_dist.get(tid)
            if old is not None and old > FLOW_RING_M >= dist:
                flow_by_region[_region(v["x"], v["y"])] += 1
            prev_dist[tid] = dist

    avg_speed = {
        r: round(speed_sum[r] / speed_count[r], 2) if speed_count[r] else 0.0
        for r in _REGION_LABEL
    }
    latest_states = _states_at(signals, end_s)
    group_states = []
    for g in groups:
        idx = g["lights"][0] - 1
        value = latest_states[idx] if idx < len(latest_states) else 0
        group_states.append({"id": g["id"], "lights": g["lights"],
                             "state": _state_name(value)})

    return {
        "vehicle_count": len(seen_tracks),
        "queue_by_region": queue_by_region,
        "avg_speed_by_region": avg_speed,
        "flow_by_region": flow_by_region,
        "signal_groups": group_states,
        "window": {"start_s": round(start_s, 2), "end_s": round(end_s, 2)},
    }


def _suggestions(stats: Dict) -> List[Dict]:
    queue = stats["queue_by_region"]
    flow = stats["flow_by_region"]
    avg_speed = stats["avg_speed_by_region"]
    out: List[Dict] = []

    if stats["vehicle_count"] == 0:
        return [{"level": "info", "text": "当前时间窗内没有车辆，暂不生成配时建议。",
                 "basis": "vehicle_count=0"}]

    hottest = max(queue, key=lambda r: queue[r])
    hottest_n = queue[hottest]
    total_queue = sum(queue.values())
    if hottest_n >= 8:
        out.append({
            "level": "warning",
            "text": f"{_REGION_LABEL[hottest]} 排队 {hottest_n} 辆，建议评估延长该方向绿灯。",
            "basis": f"queue={hottest_n}, speed={avg_speed[hottest]} m/s",
        })

    positives = [v for v in queue.values() if v > 0]
    if len(positives) >= 2 and max(positives) >= 2 * min(positives) + 3:
        out.append({
            "level": "info",
            "text": "各进口排队不均衡，建议检查绿灯分配是否与需求匹配。",
            "basis": f"queue={queue}",
        })

    if total_queue <= 2 and max(avg_speed.values() or [0]) > 5:
        out.append({
            "level": "info",
            "text": "当前需求较低、车辆基本畅通，可评估缩短周期以减少等待。",
            "basis": f"total_queue={total_queue}",
        })

    if not out:
        out.append({
            "level": "info",
            "text": "当前排队和速度均处于正常范围，暂不需要调整。",
            "basis": f"queue={queue}, edge_flow={flow}",
        })
    return out


def load_window(recording_key: str, start_s: float = 0.0,
                duration_s: float = 60.0, fps: int = 5,
                root: Optional[str] = None) -> Dict:
    root = resolve_root(root)
    rec = _find_recording(root, recording_key)
    data = _load_vehicle_csv(rec["path"])
    map_data = _load_map(rec["map_path"])
    signals = _load_signals(rec["signal_path"] or "")
    groups = _group_lights(signals)

    duration_s = max(1.0, min(float(duration_s), 300.0))
    fps = max(1, min(int(fps), 10))
    start_s = max(0.0, float(start_s))
    end_s = start_s + duration_s

    step = max(1, int(round(RAW_FPS / fps)))
    start_fid = int(round(start_s * RAW_FPS))
    end_fid = int(round(end_s * RAW_FPS))
    frames: List[Dict] = []
    raw_frames: Dict[int, List[Tuple]] = {}

    for fid in range(start_fid, end_fid + 1, step):
        raw = list(data["frames"].get(fid, ()))[:200]
        raw_frames[fid] = raw
        t = fid / RAW_FPS
        states = _states_at(signals, t)
        group_states = []
        for g in groups:
            idx = g["lights"][0] - 1
            value = states[idx] if idx < len(states) else 0
            group_states.append({"id": g["id"], "state": _state_name(value)})
        frames.append({
            "t": round(t, 3),
            "vehicles": [_vehicle_dict(v) for v in raw],
            "signals": group_states,
            "raw_lights": list(states),
        })

    stats = _compute_stats(frames, raw_frames, signals, groups, start_s, end_s)
    bounds = _bounds_with_map(data["bounds"], map_data)

    return {
        "recording": {
            "key": rec["key"],
            "city": rec["city"],
            "name": rec["name"],
            "duration_s": round(data["duration_s"], 1),
            "vehicle_count": data["vehicle_count"],
            "raw_fps": RAW_FPS,
            "has_video": False,
        },
        "window": {"start_s": round(start_s, 2), "end_s": round(end_s, 2),
                   "fps": fps, "frame_count": len(frames)},
        "bounds": bounds,
        "map": map_data,
        "frames": frames,
        "stats": stats,
        "suggestions": _suggestions(stats),
        "limitations": [
            "轨迹来自 SinD 数据集（无人机俯拍标注的真值），不是本系统 YOLO 检测结果。",
            "信号灯按“同步变化”自动聚类为相位组，未映射到具体进口；不猜测南北/东西。",
            "建议是离线规则分析，不控制真实信号机。",
            "当前只回放一个时间窗；尚未接入实时视频流。",
        ],
        "license_note": LICENSE_NOTE,
    }
