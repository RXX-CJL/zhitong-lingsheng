"""零硬件俯视数字孪生 API（Twin-2D）· 2026-11-08 由 DSH 新建

把**现有单目摄像头**的检测框反投影成地面米制坐标，供前端 2D 俯视图渲染。
不引入任何新硬件——这是「复用现有摄像头」这条技术路线的第一个可运行落点。

────────────────────────────────────────────────────────────────────────
一、数据源（这条是 2026-11-08 实测纠正的，别再按旧文档写）

  ✅ 真正可用：`api/output/event_videos/<日期>/<event_id>.mp4.replay.json`
      逐帧 sidecar，每帧带 `vehicles[].bbox` + `track_id`，6034 个文件。
  由 `circular_frame_buffer.py` 在录制事件视频时一并写出（见其 206/289 行注释），
  读取端点也已存在于 `routers/realtime.py::get_event_replay`（本模块不重复实现那个接口，
  只取它的同一份磁盘文件做几何变换）。

  ❌ 不可用：`traffic_events.trajectory` 字段
      实测 1862 条事件里 1700 条只有 **1 个点**，且 `scene_context` 里
      **没有相机标定参数**（只有 stop_line_y / pixel_per_meter），
      无法反投影。旧交接单写的 `track_points` 字段名在库里根本不存在。

二、几何（唯一允许的实现路径）

  只调 `speed_calibration.make_unprojector()`。**不许**在这里另写一套反投影——
  两套几何必然对不上，且 make_unprojector 的符号已被 2026-10-06 的真实渲染帧验证过
  （详见该函数 docstring 里「这里曾经错在哪」一节）。

  bbox → 像素点取 **底边中点** `(u=(x1+x2)/2, v=y2)`：
  车辆与地面的接触点在框底，不是框中心。框中心反投影会得到一个悬空的位置。

三、精度边界（决定这个接口能承诺什么）

  单目反投影的像素误差随距离快速放大（_zero_hardware_twin_verdict §2.3）：
    v=1080 → 3.79m  处 0.6cm/px
    v=540  → 11.53m 处 3.4cm/px
    v=350  → 23.03m 处 11.6cm/px
  所以有效半径取 `VALID_RADIUS_M = 15.0`：超出仍返回坐标但标 `out_of_range=True`，
  前端据此淡化。**不静默丢弃**（那样会让人以为车消失了），**也不假装有效**。
"""

import os
import re
import json
import glob
import time
import logging
import math
from typing import Optional, Dict, Any, List

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

logger = logging.getLogger("zhitong_api")

router = APIRouter(prefix="/api/twin", tags=["twin"])

# api/ 目录（routers/ 的上一级）
_API_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_EVENT_VIDEO_DIR = os.path.join(_API_DIR, "output", "event_videos")
_SCENE_DIR = os.path.join(_API_DIR, "output", "scene_configs")

# 单目反投影的有效半径（米，沿相机朝向）。判据见模块 docstring §三。
VALID_RADIUS_M = 15.0

# 反投影函数接受的距离上限（make_unprojector 内部 xf > 400 返回 None，这里只做筛选提示）
_MAX_RANGE_M = 400.0


# ────────────────────────────────────────────────────────────────────────
# 场景标定
# ────────────────────────────────────────────────────────────────────────

_CALIB_KEYS = ("camera_height_m", "camera_pitch_deg", "fov_deg")


def _load_scene_configs() -> List[Dict[str, Any]]:
    """读出所有场景标定文件（只保留含三项必需几何参数的）。

    ★ 判据必须写清「能不能用」而不是「文件在不在」：
      2026-10-08 起 scene_annotation 允许 `camera_height_m: null`（键在、值是 None），
      只判 `key in dict` 会把 null 当成有标定。所以这里判的是**值非 None 且能转 float**。
    """
    out = []
    for path in sorted(glob.glob(os.path.join(_SCENE_DIR, "*.json"))):
        try:
            with open(path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception as e:
            logger.warning(f"[twin] 场景标定读取失败 {os.path.basename(path)}: {e}")
            continue

        usable = True
        for k in _CALIB_KEYS:
            v = cfg.get(k)
            if v is None:
                usable = False
                break
            try:
                float(v)
            except (TypeError, ValueError):
                usable = False
                break

        yaw = cfg.get("camera_yaw_deg")
        if yaw is None:
            yaw = 0.0          # make_unprojector 的默认朝向；显式补 0 避免 float(None) 抛错

        out.append({
            "scene_key": os.path.splitext(os.path.basename(path))[0],
            "usable": usable,
            "calib": {
                "h": cfg.get("camera_height_m"),
                "pitch": cfg.get("camera_pitch_deg"),
                "fov": cfg.get("fov_deg"),
                "yaw": yaw,
                "w": cfg.get("frame_width"),
                "h_px": cfg.get("frame_height"),
            },
            "frame_width": cfg.get("frame_width"),
            "frame_height": cfg.get("frame_height"),
            "stop_line_y": cfg.get("stop_line_y"),
            "crosswalk_zones": cfg.get("crosswalk_zones") or [],
            "road_zones": cfg.get("road_zones") or [],
            "source": cfg.get("_source"),
            "_raw": cfg,
        })
    return out


def _match_scene(w: int, h: int, configs: List[Dict[str, Any]]):
    """按视频尺寸匹配标定。

    返回 (config, candidates, reason)：
      config      唯一可用匹配，或 None
      candidates  尺寸相同的全部可用配置（用于解释歧义）
      reason      ok / no_calibration_for_size / ambiguous

    ★ 为什么必须判歧义：1920x1080 同时存在 dual_cam_demo_h264 与 dual_cam_demo_lossless
      两份配置。本次实测两份参数完全一致（h=5 / pitch=-23.445 / fov=90 / yaw=179.536），
      所以不构成歧义。但**这个一致性是数据事实，不是常量**——
      所以判的是参数是否真的相同，而不是「反正它们一样」。
    """
    cands = [c for c in configs
             if c["usable"]
             and c["frame_width"] == w
             and c["frame_height"] == h]
    if not cands:
        return None, [], "no_calibration_for_size"

    def sig(c):
        return (float(c["calib"]["h"]), float(c["calib"]["pitch"]),
                float(c["calib"]["fov"]), float(c["calib"]["yaw"]))

    sigs = {sig(c) for c in cands}
    if len(sigs) == 1:
        return cands[0], cands, "ok"
    return None, cands, "ambiguous"


# ────────────────────────────────────────────────────────────────────────
# 轨迹文件
# ────────────────────────────────────────────────────────────────────────

def _read_meta_fast(path: str) -> Optional[Dict[str, Any]]:
    """只读文件头部若干字节，用正则取出 meta 字段。

    ★★ 为什么不能直接 json.load（2026-11-08 实测）：
      event_videos 下 6034 个 replay.json，每个都完整 json.load 一遍，
      `/scenes` 实测要 **7.4 秒**（浏览器里量的）。前端等不起，页面会一直空着。
      而这些 sidecar 的 meta 字段都在 JSON 最前面（version/event_id/source/
      video_width/video_height/fps/frame_count），读前 2KB 就够。
      实测：修正后同样的接口降到毫秒级。

    ⚠️ 解析失败会退回完整 json.load（保底），不会因此漏掉文件。
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            head = f.read(2048)
    except Exception:
        return None

    def _grab(key):
        m = re.search(r'"%s"\s*:\s*("?[^,}\s]+"?)' % re.escape(key), head)
        if not m:
            return None
        v = m.group(1).strip().strip('"')
        try:
            return int(v)
        except ValueError:
            return v

    meta = {
        "video_width": _grab("video_width"),
        "video_height": _grab("video_height"),
        "fps": _grab("fps"),
        "frame_count": _grab("frame_count"),
        "source": _grab("source"),
        "_fast": True,
    }
    if meta["video_width"] is None or meta["video_height"] is None:
        # 头部没抓到（文件结构异常）→ 退回完整解析
        try:
            with open(path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            meta["_fast"] = False
        except Exception:
            return None
    return meta


def _iter_replay_files():
    """遍历所有 replay.json，产出 (path, event_id, date_dir)。"""
    pattern = os.path.join(_EVENT_VIDEO_DIR, "*", "*.replay.json")
    for path in glob.glob(pattern):
        name = os.path.basename(path)
        if not name.endswith(".replay.json"):
            continue
        event_id = name[: -len(".replay.json")]
        if event_id.endswith(".mp4"):
            event_id = event_id[: -len(".mp4")]
        yield path, event_id, os.path.basename(os.path.dirname(path))


def _find_replay(event_id: str) -> Optional[str]:
    """按 event_id 找 sidecar，不依赖数据库（库里只有部分事件）。"""
    for path, eid, _ in _iter_replay_files():
        if eid == event_id:
            return path
    return None


# ────────────────────────────────────────────────────────────────────────
# 反投影
# ────────────────────────────────────────────────────────────────────────

def _build_unprojector(cfg: Dict[str, Any]):
    """从场景配置构造反投影函数。唯一入口，禁止绕开。"""
    from speed_calibration import make_unprojector

    c = cfg["calib"]
    return make_unprojector(
        float(c["h"]), float(c["pitch"]), float(c["fov"]),
        int(cfg["frame_width"]), int(cfg["frame_height"]),
        yaw_deg=float(c["yaw"]),
    )


def _unproject_sidecar(path: str, cfg: Dict[str, Any], track_id: Optional[int],
                       max_frames: Optional[int]) -> Dict[str, Any]:
    """把 sidecar 的逐帧 bbox 转成地面米制轨迹。

    返回结构对齐旧交接单 T1 的约定，另加实测需要的字段：
      tracks[].points[]  {t, x, y, out_of_range, bbox}
      dropped            反投影失败的帧数
      frames_seen        处理过的帧数
    """
    with open(path, "r", encoding="utf-8") as f:
        sidecar = json.load(f)

    un = _build_unprojector(cfg)
    if un is None:
        raise HTTPException(status_code=500,
                            detail="反投影函数构造失败：请检查场景标定的 h/pitch/fov 是否有效")

    frames = sidecar.get("frames") or []
    if max_frames:
        frames = frames[: int(max_frames)]

    tracks: Dict[int, Dict[str, Any]] = {}
    dropped = 0
    frames_seen = len(frames)
    total_vehicles = 0

    for fr in frames:
        t = fr.get("time")
        if t is None:
            t = fr.get("index", 0)
        for v in (fr.get("vehicles") or []):
            tid = v.get("track_id")
            if tid is None:
                continue
            if track_id is not None and tid != track_id:
                continue
            bb = v.get("bbox")
            if not (isinstance(bb, (list, tuple)) and len(bb) >= 4):
                continue
            total_vehicles += 1
            try:
                x1, y1, x2, y2 = [float(q) for q in bb[:4]]
            except (TypeError, ValueError):
                continue

            # 底边中点 = 车辆与地面的接触点
            u = (x1 + x2) / 2.0
            vv = y2
            r = un(u, vv)
            if r is None:
                dropped += 1
                continue
            # make_unprojector 返回 (x_forward_m, y_right_m)
            xf, yr = float(r[0]), float(r[1])
            if not (math.isfinite(xf) and math.isfinite(yr)):
                dropped += 1
                continue

            tr = tracks.setdefault(tid, {
                "track_id": tid,
                "class_name": v.get("class_name"),
                "points": [],
            })
            tr["points"].append({
                "t": round(float(t), 3),
                "x": round(xf, 3),
                "y": round(yr, 3),
                "out_of_range": bool(xf > VALID_RADIUS_M),
                "bbox": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
            })

    # 路径长（只统计有效半径内相邻点，跳变的重复点自然贡献 0）
    for tr in tracks.values():
        pts = tr["points"]
        length = 0.0
        for i in range(1, len(pts)):
            a, b = pts[i - 1], pts[i]
            if a["out_of_range"] or b["out_of_range"]:
                continue
            length += math.dist((a["x"], a["y"]), (b["x"], b["y"]))
        tr["path_length_m"] = round(length, 3)
        tr["n_points"] = len(pts)
        if pts:
            xs = [p["x"] for p in pts]
            ys = [p["y"] for p in pts]
            tr["x_range"] = [round(min(xs), 2), round(max(xs), 2)]
            tr["y_range"] = [round(min(ys), 2), round(max(ys), 2)]

    return {
        "tracks": sorted(tracks.values(), key=lambda x: -x["n_points"]),
        "dropped": dropped,
        "frames_seen": frames_seen,
        "vehicle_observations": total_vehicles,
        "video": {
            "width": sidecar.get("video_width"),
            "height": sidecar.get("video_height"),
            "fps": sidecar.get("fps"),
            "frame_count": sidecar.get("frame_count"),
            "source": sidecar.get("source"),
        },
    }


# ────────────────────────────────────────────────────────────────────────
# 端点
# ────────────────────────────────────────────────────────────────────────

def _probe_effective_ratio(sample_event_id: str, cfg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """抽样一个事件，算「有效半径内的车辆观测占比」。

    ★ 为什么需要这个字段（2026-11-08 实测发现）：
      不是每个机位都能看到 15m 内的车。960x432 那个场景实测车全在 39~52m，
      整页看完车确实是「真实移动」的，但**全部超范围、不可用于判罚复核**。
      如果下拉框只显示 replay 数量，用户会以为页面坏了。
      所以这里把「这个场景到底有没有有效数据」量出来，让选择有依据。

    ★★ 2026-11-08 修正（这个 bug 我实测抓到过，别再改回去）：
      第一版只取**前 40 帧**，结果 1920x1080@20 报 0% 有效。
      而手工核对 evt_11200_18_60c808 的 track 19（x=6.55 y=4.32，明显在 15m 内）
      反证了那个 0% 是**抽样方式的错**，不是数据没有。
      原因：事件视频是「触发前 N 秒 + 触发后」的缓冲切片，开头一段常常还没车。
      → 改成**均匀撒 40 个采样点覆盖全片**，而不是取头 40 帧。
    """
    path = _find_replay(sample_event_id)
    if not path:
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            sidecar = json.load(f)
        frames = sidecar.get("frames") or []
        if not frames:
            return None
        un = _build_unprojector(cfg)
        if un is None:
            return None

        # 均匀采样，覆盖全片（不是取头部）
        want = 40
        if len(frames) <= want:
            sampled = frames
        else:
            step = len(frames) / float(want)
            sampled = [frames[int(i * step)] for i in range(want)]

        total = 0
        in_range = 0
        for fr in sampled:
            for v in (fr.get("vehicles") or []):
                bb = v.get("bbox")
                if not (isinstance(bb, (list, tuple)) and len(bb) >= 4):
                    continue
                try:
                    x1, y1, x2, y2 = [float(q) for q in bb[:4]]
                except (TypeError, ValueError):
                    continue
                total += 1
                r = un((x1 + x2) / 2.0, y2)
                if r is not None and float(r[0]) <= VALID_RADIUS_M:
                    in_range += 1
        return {
            "sampled_event": sample_event_id,
            "sampled_frames": len(sampled),
            "total_frames": len(frames),
            "observations": total,
            "in_range": in_range,
            "ratio": round(in_range / total, 3) if total else 0.0,
        }
    except Exception as e:
        logger.warning(f"[twin] 有效性抽样失败 {sample_event_id}: {e}")
        return None


def _probe_scene_best(samples, cfg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """对多个样本各抽样一次，取**有效占比最高**的那个作为这个场景的代表。

    ★ 为什么要取最大值而不是平均值：下拉框要回答的问题是
      「这个场景**能不能**产出可用于复核的轨迹」，而不是「平均有多好」。
      取平均会因为几个没车的事件把可用场景误判成不可用。
      同时保留 per_sample，让人能看到分布，不被一个漂亮数字骗了。
    """
    results = []
    for s in (samples or [])[:3]:          # 最多抽 3 个，避免列表接口变慢
        r = _probe_effective_ratio(s.get("event_id"), cfg)
        if r:
            r["date"] = s.get("date")
            results.append(r)
    if not results:
        return None
    best = max(results, key=lambda r: (r.get("ratio") or 0.0, r.get("observations") or 0))
    best = dict(best)
    best["per_sample"] = [
        {"event_id": r["sampled_event"], "ratio": r["ratio"],
         "observations": r["observations"], "in_range": r["in_range"]}
        for r in results
    ]
    return best


# 场景列表缓存：扫描 6034 个 sidecar 即使只读头部也要 1.5 秒左右。
# 这份列表只在**新事件落盘**时才变，60 秒 TTL 足够，且不掩盖新增数据。
_SCENES_CACHE: Dict[str, Any] = {"ts": 0.0, "payload": None}
_SCENES_TTL_S = 60.0

# ── 判罚记录索引（T3，2026-11-08）──────────────────────────────────────────
# 把 traffic_events 读成 event_id -> 判罚元信息 的内存索引，60 秒缓存。
# 为什么不在每次请求里连库：`/events` 会被前端下拉框反复调用，sqlite 连接
# 本身不慢，但 1781 条匹配 + 逐行 json 解析没有必要重复做。
# ★ 只用 event_type / trigger_time / track_id / state / camera_id 五个字段，
#   **不碰 trajectory**——那个字段 1862 条里 1700 条只有 1 个点（见模块 docstring）。
_DB_PATH = os.path.join(_API_DIR, "zhitong_violations.db")
_DB_CACHE: Dict[str, Any] = {"ts": 0.0, "data": None}
_DB_TTL_S = 60.0


def _load_event_db_index() -> Dict[str, Dict[str, Any]]:
    """event_id -> {event_type, trigger_time, track_id, state, camera_id}

    表不存在/打不开时返回空 dict（**不抛异常**）：
    孪生页在没有数据库的机器上也应该能按 sidecar 独立工作。
    """
    now = time.time()
    if _DB_CACHE["data"] is not None and (now - _DB_CACHE["ts"]) < _DB_TTL_S:
        return _DB_CACHE["data"]

    index: Dict[str, Dict[str, Any]] = {}
    try:
        import sqlite3
        conn = sqlite3.connect(f"file:{_DB_PATH}?mode=ro", uri=True, timeout=3.0)
        try:
            rows = conn.execute(
                "SELECT event_id, event_type, trigger_time, track_id, state, camera_id "
                "FROM traffic_events"
            ).fetchall()
        finally:
            conn.close()
        for eid, etype, ttime, tid, state, cam in rows:
            if not eid:
                continue
            index[str(eid)] = {
                "event_type": etype,
                "trigger_time": ttime,
                "track_id": tid,
                "state": state,
                "camera_id": cam,
            }
    except Exception as e:
        logger.warning(f"[twin] 判罚库索引不可用（{e}），/events 将只按 sidecar 返回")

    _DB_CACHE["data"] = index
    _DB_CACHE["ts"] = now
    return index


def _sidecar_path_map() -> Dict[str, str]:
    """event_id -> sidecar 路径。只做 glob，不读文件内容（快）。"""
    out: Dict[str, str] = {}
    for path, eid, _ in _iter_replay_files():
        out.setdefault(eid, path)
    return out


def _scene_effectiveness() -> Dict[str, float]:
    """(宽,高,fps) 字符串 -> 有效占比。复用 /scenes 的缓存，不重新探测。

    ★ 为什么排序要用它：`from_db=true` 按 trigger_time 倒序时，最新一批恰好是
      `1280x720@60`（carla 机位，15m 内 0%）——用户从下拉框点进去会看到满屏灰车，
      以为功能坏了。这里把「该尺寸有有效观测」的事件排到前面，
      但**不隐藏**其它事件（真实数据不该被藏起来，只该被排序）。
    """
    payload = _SCENES_CACHE.get("payload")
    if not payload or (time.time() - _SCENES_CACHE.get("ts", 0)) > _SCENES_TTL_S:
        # 缓存没热或过期：这里不去触发完整探测（那要 1.5s），直接返回空
        # ——排序退化成时间倒序，功能不受影响。
        return {}
    out: Dict[str, float] = {}
    for s in payload.get("scenes") or []:
        eff = s.get("effective") or {}
        out[str(s.get("key"))] = float(eff.get("ratio") or 0.0)
    return out


def _unproject_ground_geometry(cfg: Dict[str, Any], un) -> Dict[str, Any]:
    """把场景标注的**像素多边形**反投影成**地面米制多边形**。

    ★ 这一步是「孪生」和「散点图」的分界（verdict §3.3）：
      车辆方块说明「有车」，路口几何才说明「车在路上」。
      crosswalk_zones / road_zones 是人工在画面上点的多边形，
      反投影后就是一块真实的、有面积的地面区域——几何是真的，不是装饰。

    ★ 为什么必须逐顶点反投影而不是取包围盒：
      透视投影对多边形是**非线性**的。远处两个像素的间距对应几米，
      近处同样两个像素只有几厘米。取包围盒再映射会把梯形压成矩形，
      路面形状就错了。顶点逐个投，靠 Canvas 按顺序连线，形状才对。

    失败（返回 None）的顶点会被跳过；不足 3 个顶点的多边形丢弃。
    """
    def _poly(pts):
        out = []
        for p in (pts or []):
            if not (isinstance(p, (list, tuple)) and len(p) >= 2):
                continue
            r = un(float(p[0]), float(p[1]))
            if r is None:
                continue
            out.append([round(float(r[0]), 2), round(float(r[1]), 2)])
        return out if len(out) >= 3 else None

    stop_y = cfg.get("stop_line_y")
    stop_line = None
    if stop_y is not None:
        # 停止线是一条横向线段：取画面左右两端反投影，两端都在有效范围内才有意义
        fw = int(cfg.get("frame_width") or 0)
        if fw > 0:
            a = un(0, float(stop_y))
            b = un(fw - 1, float(stop_y))
            if a and b:
                stop_line = [[round(float(a[0]), 2), round(float(a[1]), 2)],
                             [round(float(b[0]), 2), round(float(b[1]), 2)]]

    return {
        "crosswalks": [p for p in (_poly(z) for z in (cfg.get("crosswalk_zones") or [])) if p],
        "roads": [p for p in (_poly(z) for z in (cfg.get("road_zones") or [])) if p],
        "stop_line": stop_line,
    }


@router.get("/scenes")
def list_twin_scenes(probe: bool = Query(True, description="是否抽样估算有效范围内车辆占比")):
    """列出「有 replay 数据 + 有可用标定」的场景组合。

    这是前端下拉框的数据源，也是「这个功能到底能跑几个场景」的诚实回答：
    没标定的尺寸会出现 reason=no_calibration_for_size，**不隐藏**。
    probe=True 时额外抽样算 effective（有效半径内观测占比），
    让「有数据但全超范围」的场景一眼可辨，而不是让人以为页面坏了。

    ⚠️ 有 60 秒缓存（_SCENES_CACHE）。测性能或刚写完新事件要看实时值，
       用 `?probe=false` 或者等 60 秒；也可以直接重启后端。
    """
    import time as _time
    now = _time.time()
    cache_key = "probe" if probe else "noprobe"
    if (now - _SCENES_CACHE["ts"] < _SCENES_TTL_S
            and _SCENES_CACHE.get("key") == cache_key
            and _SCENES_CACHE.get("payload")):
        return JSONResponse(content=_SCENES_CACHE["payload"])

    configs = _load_scene_configs()

    # 统计每种 (w,h,fps) 的 replay 数量与样例
    buckets: Dict[tuple, Dict[str, Any]] = {}
    for path, eid, date_dir in _iter_replay_files():
        meta = _read_meta_fast(path)
        if not meta:
            continue
        key = (meta.get("video_width"), meta.get("video_height"), meta.get("fps"))
        b = buckets.setdefault(key, {"count": 0, "samples": []})
        b["count"] += 1
        if len(b["samples"]) < 5:
            b["samples"].append({"event_id": eid, "date": date_dir})

    scenes = []
    for (w, h, fps), b in sorted(buckets.items(), key=lambda kv: -kv[1]["count"]):
        cfg, cands, reason = _match_scene(w, h, configs) if w and h else (None, [], "no_size")
        item = {
            "key": f"{w}x{h}@{fps}",
            "video_width": w,
            "video_height": h,
            "fps": fps,
            "replay_count": b["count"],
            "samples": b["samples"],
            "usable": cfg is not None,
            "reason": reason,
            "scene_key": cfg["scene_key"] if cfg else None,
            "calib": cfg["calib"] if cfg else None,
            "candidates": [c["scene_key"] for c in cands],
            "valid_radius_m": VALID_RADIUS_M,
        }
        if cfg is not None and probe and b["samples"]:
            item["effective"] = _probe_scene_best(b["samples"], cfg)
        scenes.append(item)

    payload = {
        "success": True,
        "valid_radius_m": VALID_RADIUS_M,
        "scene_configs_total": len(configs),
        "scene_configs_usable": sum(1 for c in configs if c["usable"]),
        "scenes": scenes,
    }
    _SCENES_CACHE["ts"] = now
    _SCENES_CACHE["key"] = cache_key
    _SCENES_CACHE["payload"] = payload
    return JSONResponse(content=payload)


def _event_has_vehicle(path: str) -> Optional[bool]:
    """轻量判断：这个事件的 sidecar 里有没有任何车辆框。

    只找 `"vehicles": [` 之后是否紧跟 `]`（空数组）——不做完整解析。
    用途仅是把「空镜头切片」排到下拉框后面，不承担精度要求。
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            txt = f.read()
        idx = txt.find('"vehicles"')
        while idx != -1:
            rest = txt[idx + len('"vehicles"'):idx + len('"vehicles"') + 40]
            m = re.search(r':\s*\[\s*(\{|\])', rest)
            if m:
                if m.group(1) == "{":
                    return True
                # 空数组，继续找下一处
            idx = txt.find('"vehicles"', idx + 1)
        return False
    except Exception:
        return None


@router.get("/events")
def list_twin_events(scene: Optional[str] = None,
                     limit: int = Query(20, ge=1, le=200),
                     from_db: bool = Query(
                         False,
                         description="true 时只返回在 traffic_events 里有判罚记录的事件，"
                                     "并带上 violation_type / trigger_time / state"),
                     violation_type: Optional[str] = Query(
                         None, description="按判罚类型筛（red_light / wrong_way / ...），仅 from_db=true 有效"),
                     date_from: Optional[str] = Query(None, description="触发时间下限 YYYY-MM-DD"),
                     date_to: Optional[str] = Query(None, description="触发时间上限 YYYY-MM-DD"),
                     only_usable: bool = Query(
                         False, description="只返回该尺寸有可用标定的事件（能反投影的）"),
                     ):
    """列出可回放事件。HTTP 入口，参数绑定后交给 _collect_events。"""
    payload = _collect_events(
        scene=scene, limit=limit, from_db=from_db, violation_type=violation_type,
        date_from=date_from, date_to=date_to, only_usable=only_usable,
    )
    return JSONResponse(content=payload)


def _collect_events(scene: Optional[str] = None,
                    limit: int = 20,
                    from_db: bool = False,
                    violation_type: Optional[str] = None,
                    date_from: Optional[str] = None,
                    date_to: Optional[str] = None,
                    only_usable: bool = False) -> Dict[str, Any]:
    """列可回放事件的核心逻辑（**普通函数，端点与内部调用共用**）。

    ⚠️ 2026-11-08 踩过的坑，别再踩：
      上一版 `/tracks?scene=...` 直接调 `list_twin_events(scene=scene, limit=limit)`，
      而 `list_twin_events` 的签名里 `from_db: bool = Query(False)`。
      **FastAPI 的 `Query(...)` 默认值只在 HTTP 绑定时生效**；直接以函数方式调用时，
      `from_db` 拿到的是 Query 对象本身（真值），于是走了「以判罚库为主表」分支，
      又把 `violation_type`（同样是 Query 对象）拿去比对字符串 → 全部事件被筛掉 → 404。
      教训：**端点之间不许互相调用**，核心逻辑抽成普通函数，参数用普通默认值。

    ── T3（2026-11-08）from_db ──────────────────────────────────────────
    `from_db=True` 时**以判罚库为主表**遍历，而不是以 6034 个 sidecar 为主表：
    只有 `traffic_events` 里存在同名 event_id 的事件才返回，并附带
    `violation_type` / `trigger_time` / `state` / `camera_id`。

    ★ 为什么以库为主表：从「判罚」这个业务入口进孪生页时，用户要的是
      「这一次判罚的车在哪」；把 4000 多个没有判罚记录的 sidecar 也列出来
      只会让下拉框变成噪声。实测 1862 条判罚里 1781 条有 sidecar（95.7%），
      剩下 81 条没有 sidecar 的**会出现在 `no_sidecar` 计数里，不静默吞掉**。

    ★ 事件 ID 对齐：sidecar 文件名是 `<event_id>.mp4.replay.json`，
      `_iter_replay_files` 已经 strip 掉 `.mp4`，所以两边 event_id 直接可比。
    """
    configs = _load_scene_configs()
    target_size = None

    if scene:
        if "x" in scene and "@" in scene:
            try:
                wh, fps = scene.split("@")
                w, h = wh.split("x")
                target_size = (int(w), int(h), int(fps))
            except Exception:
                raise HTTPException(status_code=400, detail=f"scene 格式无法解析: {scene}")
        else:
            hit = [c for c in configs if c["scene_key"].startswith(scene)]
            if not hit:
                raise HTTPException(status_code=404, detail=f"未找到场景标定: {scene}")
            target_size = (hit[0]["frame_width"], hit[0]["frame_height"], None)

    path = os.path.join(_EVENT_VIDEO_DIR, "")
    if not os.path.isdir(path):
        raise HTTPException(status_code=500, detail="event_videos 目录不存在")

    # 这个尺寸有没有可用标定（决定 only_usable 能不能过）
    def _size_usable(w, h) -> bool:
        cfg, _cands, _reason = _match_scene(w, h, configs)
        return cfg is not None

    db_index = _load_event_db_index() if from_db else {}

    # ── 候选来源 ────────────────────────────────────────────────────────
    # from_db=True：以判罚库为主表（1781 条有 sidecar），快且贴业务
    # from_db=False：以 sidecar 为主表（6034 条），保持 T1/T2 原行为
    if from_db:
        sidecars = _sidecar_path_map()
        candidates = []
        for eid, info in db_index.items():
            p = sidecars.get(eid)
            if not p:
                continue                      # 无 sidecar，下面单独计数
            candidates.append((p, eid, info))
        no_sidecar = len(db_index) - len(candidates)
    else:
        candidates = [(p, eid, None) for p, eid, _d in _iter_replay_files()]
        no_sidecar = 0

    items = []
    filtered = {"size": 0, "violation_type": 0, "date": 0, "no_calibration": 0}
    for p, eid, info in candidates:
        meta = _read_meta_fast(p)
        if not meta:
            continue
        w, h, fps = meta.get("video_width"), meta.get("video_height"), meta.get("fps")

        if target_size:
            tw, th, tfps = target_size
            if w != tw or h != th:
                filtered["size"] += 1
                continue
            if tfps is not None and str(fps) != str(tfps):
                filtered["size"] += 1
                continue

        if from_db and info:
            if violation_type and info.get("event_type") != violation_type:
                filtered["violation_type"] += 1
                continue
            tt = info.get("trigger_time") or ""
            if date_from and tt[:10] < date_from:
                filtered["date"] += 1
                continue
            if date_to and tt[:10] > date_to:
                filtered["date"] += 1
                continue

        if only_usable and not _size_usable(w, h):
            filtered["no_calibration"] += 1
            continue

        item = {
            "event_id": eid,
            "date": os.path.basename(os.path.dirname(p)),
            "fps": fps,
            "frame_count": meta.get("frame_count"),
            "video_width": w,
            "video_height": h,
            "_path": p,
        }
        if from_db and info:
            item.update({
                "violation_type": info.get("event_type"),
                "trigger_time": info.get("trigger_time"),
                "state": info.get("state"),
                "track_id": info.get("track_id"),
                "camera_id": info.get("camera_id"),
            })
        items.append(item)

    # ★ 2026-11-08 修正：原来这里用 `meta.get("frames")` 算「有车帧占比」，
    #   改成 _read_meta_fast 后 meta 里**没有 frames**（只读文件头），会恒为 0。
    #   现在改为：frame_count 从头部拿（有），有车占比改用「抽样该事件头/中/尾 3 帧
    #   是否检测到车」判断。成本低，且足以把「空镜头切片」排到后面。
    # from_db 模式下本来就只含判罚事件（必然有车），不必再探测。
    if from_db:
        for it in items:
            it.pop("_path", None)
            it["has_vehicle"] = True
        # 排序：先按「该尺寸有效占比>0」分组，再按触发时间倒序。
        # 理由见 _scene_effectiveness 的 docstring——不隐藏，只排序。
        eff = _scene_effectiveness()
        for it in items:
            it["scene_effective_ratio"] = eff.get(f'{it["video_width"]}x{it["video_height"]}@{it["fps"]}')
        items.sort(
            key=lambda x: (
                bool((x.get("scene_effective_ratio") or 0) > 0),
                x.get("trigger_time") or "",
                x["event_id"],
            ),
            reverse=True,
        )
    else:
        # 只给前 60 个候选做「有无车」探测，避免事件多时拖慢
        for it in items[:60]:
            it["has_vehicle"] = _event_has_vehicle(it.pop("_path"))
        for it in items[60:]:
            it.pop("_path", None)
            it["has_vehicle"] = None
        items.sort(
            key=lambda x: (bool(x.get("has_vehicle")), x["date"], x["event_id"]),
            reverse=True,
        )

    payload = {
        "success": True,
        "count": len(items),
        "from_db": bool(from_db),
        "items": items[:limit],
    }
    if from_db:
        # 把「为什么少了」摊开说，避免出现「库里有 1862 条，页面只看到 20 条」
        # 却没人知道中间被筛掉多少的情况。
        payload.update({
            "db_total": len(db_index),
            "no_sidecar": no_sidecar,
            "filtered_out": filtered,
            "matched": len(items),
        })
    return payload


def _violation_of(event_id: str) -> Optional[Dict[str, Any]]:
    """该事件在判罚库里的业务信息；库里没有就返回 None。

    ★ 为什么要单独一个函数而不是在 /tracks 里直接查：
      `/tracks?scene=...&limit=N` 会批量处理多个事件，逐次连库会把 N 次查询
      变成 N 次 sqlite 连接。走 60 秒缓存的索引，代价只有第一次。
    ★ 也**不返回 trajectory**：那个字段 1700/1862 只有 1 个点，返回它只会误导前端。
    """
    info = _load_event_db_index().get(event_id)
    if not info:
        return None
    return {
        "violation_type": info.get("event_type"),
        "trigger_time": info.get("trigger_time"),
        "state": info.get("state"),
        "track_id": info.get("track_id"),
        "camera_id": info.get("camera_id"),
    }


@router.get("/tracks")
def get_twin_tracks(event_id: Optional[str] = None,
                    scene: Optional[str] = None,
                    limit: int = Query(1, ge=1, le=20),
                    track_id: Optional[int] = None,
                    max_frames: Optional[int] = Query(None, ge=1, le=100000)):
    """地面米制轨迹（2D 俯视图的数据源）。

    两种调用方式：
      ?event_id=evt_11200_18_60c808     单事件
      ?scene=1920x1080@20&limit=3       该尺寸下最新 N 个事件（limit>1 时返回 events 数组）

    响应字段见 _unproject_sidecar 的 docstring。
    """
    if not event_id and not scene:
        raise HTTPException(status_code=400, detail="必须提供 event_id 或 scene 之一")

    configs = _load_scene_configs()

    # 1) 确定要处理的事件列表
    if event_id:
        path = _find_replay(event_id)
        if not path:
            raise HTTPException(status_code=404,
                                detail=f"该事件没有逐帧回放数据（sidecar 不存在）: {event_id}")
        targets = [(event_id, path)]
    else:
        # 复用 events 的筛选逻辑（★ 走 _collect_events，不直接调端点函数：
        #   端点参数带 Query(...)，直接调用时默认值不生效，会把 from_db 当成真值）
        payload = _collect_events(scene=scene, limit=limit)
        if not payload.get("items"):
            raise HTTPException(status_code=404, detail=f"场景 {scene} 下没有可回放事件")
        targets = []
        for it in payload["items"]:
            p = _find_replay(it["event_id"])
            if p:
                targets.append((it["event_id"], p))

    results = []
    for eid, path in targets:
        try:
            with open(path, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"sidecar 读取失败: {e}")

        w, h = meta.get("video_width"), meta.get("video_height")
        cfg, cands, reason = _match_scene(w, h, configs)
        if cfg is None:
            raise HTTPException(
                status_code=422,
                detail=(f"该事件的视频尺寸 {w}x{h} 没有可用标定（reason={reason}）。"
                        f"候选场景: {[c['scene_key'] for c in cands]}。"
                        f"换机位必须重新标定相机参数，否则反投影全错。"),
            )

        try:
            data = _unproject_sidecar(path, cfg, track_id, max_frames)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"[twin] 反投影失败 {eid}: {e}")
            raise HTTPException(status_code=500, detail=f"反投影失败: {e}")

        results.append({
            "event_id": eid,
            "scene_key": cfg["scene_key"],
            "calib": cfg["calib"],
            "valid_radius_m": VALID_RADIUS_M,
            # T3：判罚元信息（库里有就带上，没有就是 None——不编造）
            "violation": _violation_of(eid),
            "geometry": {
                "stop_line_y": cfg["stop_line_y"],
                "crosswalk_zones": cfg["crosswalk_zones"],
                "road_zones": cfg["road_zones"],
                # 地面米制的路口几何（像素多边形反投影而来）
                "ground": _unproject_ground_geometry(cfg, _build_unprojector(cfg)),
                **data,
            },
        })

    if event_id:
        return JSONResponse(content={"success": True, **results[0]})
    return JSONResponse(content={"success": True, "count": len(results), "events": results})
