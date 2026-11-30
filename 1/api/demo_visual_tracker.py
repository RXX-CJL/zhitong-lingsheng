"""Display-only optical-flow tracks refreshed by YOLO observations.

The returned boxes are presentation data. Callers must not feed these
predictions into traffic rules, event decisions, or persisted evidence.
"""
from __future__ import annotations

import os
import threading
import time
from typing import Any, Iterable, Optional

import cv2
import numpy as np


class DemoVisualTracker:
    """Follow detected boxes on every source frame with sparse LK flow.

    2026-11-28 修复"检测框滞后/漂移"：#1 采集线程以前每帧推进本跟踪器，
    检测 worker 完成后再用更旧的检测帧推进同一实例，帧序可能倒退；上一版
    干脆删掉了采集线程的推进，结果光流只在两次检测之间算一次（低帧率下
    位移过大，LK 全部丢失，速度恒为 0）。现在恢复"采集线程每帧推进"，
    检测结果通过 `ingest_detections()` 异步排队，在下一次 update 时按检测
    时刻的历史框做**偏差修正**，既不倒退帧序，也不会把框拉回旧位置。
    """

    def __init__(self, max_age_seconds: float = 1.8,
                 align_tolerance_s: float = 0.45) -> None:
        self.max_age_seconds = max(0.2, float(max_age_seconds))
        self.align_tolerance_s = max(0.05, float(align_tolerance_s))
        self._lock = threading.RLock()
        self._previous_gray: Optional[np.ndarray] = None
        self._frame_id: Optional[int] = None
        self._tracks: dict[str, dict[str, Any]] = {}
        # 检测结果晚于采集帧到达：worker 只入队，由采集线程按帧序消费。
        self._pending: list[tuple[float, list[dict[str, Any]], Optional[int]]] = []
        self._max_pending = 8
        # 每个 track 上一次检测（源坐标 + 检测时刻），用于跨检测估计速度。
        self._last_detection: dict[str, dict[str, Any]] = {}

    @staticmethod
    def _seed_points(gray: np.ndarray, bbox: list[float]) -> Optional[np.ndarray]:
        height, width = gray.shape[:2]
        x1, y1, x2, y2 = bbox
        left = max(0, min(width - 1, int(x1)))
        top = max(0, min(height - 1, int(y1)))
        right = max(left + 1, min(width, int(x2)))
        bottom = max(top + 1, min(height, int(y2)))
        roi = gray[top:bottom, left:right]
        if roi.size == 0:
            return None
        points = cv2.goodFeaturesToTrack(
            roi, maxCorners=32, qualityLevel=0.015, minDistance=4,
            blockSize=5, useHarrisDetector=False,
        )
        if points is None:
            return None
        points[:, 0, 0] += left
        points[:, 0, 1] += top
        return points.astype(np.float32)

    def ingest_detections(self, detections: Optional[Iterable[dict[str, Any]]],
                          *, detected_at: float,
                          frame_id: Optional[int] = None) -> None:
        """检测 worker 专用入口：只入队，不推进光流参考帧。

        `detected_at` 必须是**检测帧被采集的墙钟时间**（不是检测完成时间），
        这样下一次 update 才能把检测和当时的历史框对齐。
        """
        try:
            detected_at = float(detected_at)
        except (TypeError, ValueError):
            return
        batch = list(detections or [])
        with self._lock:
            self._pending.append((detected_at, batch, frame_id))
            if len(self._pending) > self._max_pending:
                self._pending = self._pending[-self._max_pending:]

    @staticmethod
    def _center(bbox: list[float]) -> tuple[float, float]:
        return (bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0

    def _closest_history(self, track: dict[str, Any],
                         at: float) -> Optional[list[float]]:
        best: Optional[list[float]] = None
        best_dt = self.align_tolerance_s
        for ts, bbox in track.get("history") or []:
            dt = abs(float(ts) - at)
            if dt <= best_dt:
                best_dt = dt
                best = bbox
        return best

    @staticmethod
    def _shift_track(track: dict[str, Any], offset: list[float],
                     scale: float, since: float) -> None:
        """把框（和光流点、晚于检测时刻的历史样本）整体平移 offset。"""
        track["bbox"] = [float(track["bbox"][i]) + offset[i] for i in range(4)]
        points = track.get("points")
        if points is not None and len(points):
            shifted = np.array(points, copy=True)
            shifted[:, 0, 0] += offset[0] / max(1e-6, scale)
            shifted[:, 0, 1] += offset[1] / max(1e-6, scale)
            track["points"] = shifted.astype(np.float32)
        history = track.get("history") or []
        for item in history:
            if float(item[0]) >= since - 1e-6:
                item[1][0] += offset[0]
                item[1][1] += offset[1]
                item[1][2] += offset[0]
                item[1][3] += offset[1]

    def _apply_detections(self, gray: np.ndarray,
                          detections: Iterable[dict[str, Any]],
                          detected_at: float, now: float,
                          scale: float,
                          frame_id: Optional[int] = None) -> None:
        """把迟到的检测对齐到当前帧：用检测时刻的历史框算偏差并修正。"""
        for detection in detections:
            if not isinstance(detection, dict):
                continue
            track_id = detection.get("track_id", detection.get("id"))
            raw_box = detection.get("bbox")
            if track_id is None or not isinstance(raw_box, (list, tuple)) or len(raw_box) < 4:
                continue
            try:
                det_bbox = [float(value) for value in raw_box[:4]]
            except (TypeError, ValueError):
                continue
            if det_bbox[2] <= det_bbox[0] or det_bbox[3] <= det_bbox[1]:
                continue
            key = str(track_id)
            previous = self._last_detection.get(key) or {}
            det_vx = det_vy = 0.0
            try:
                dt_det = detected_at - float(previous.get("at"))
                if 0.05 <= dt_det <= 10.0:
                    old_cx, old_cy = self._center(previous["bbox"])
                    new_cx, new_cy = self._center(det_bbox)
                    det_vx = (new_cx - old_cx) / dt_det
                    det_vy = (new_cy - old_cy) / dt_det
            except (TypeError, ValueError, KeyError):
                pass
            age = max(0.0, now - detected_at)
            # 外推位移按画面尺寸兜底，避免错误速度把框甩出画面。
            source_w = float(gray.shape[1]) * max(1e-6, scale)
            source_h = float(gray.shape[0]) * max(1e-6, scale)
            shift_x = max(-0.35 * source_w, min(0.35 * source_w, det_vx * age))
            shift_y = max(-0.35 * source_h, min(0.35 * source_h, det_vy * age))
            track = self._tracks.get(key)
            if track is None:
                # 新轨迹：把检测框按检测间速度外推到当前帧，避免一出现就滞后。
                bbox = [det_bbox[0] + shift_x, det_bbox[1] + shift_y,
                        det_bbox[2] + shift_x, det_bbox[3] + shift_y]
                points = self._seed_points(gray, [value / scale for value in bbox])
                self._tracks[key] = {
                    "track_id": track_id,
                    "class_name": str(detection.get("class_name") or "vehicle"),
                    "confidence": float(detection.get("confidence") or 0.0),
                    "bbox": bbox,
                    "points": points,
                    "detected_at": now,
                    "updated_at": now,
                    "vx_px_s": det_vx,
                    "vy_px_s": det_vy,
                    "state": "detected",
                    "frame_id": frame_id,
                    "history": [],
                }
                self._last_detection[key] = {"at": detected_at, "bbox": det_bbox}
                continue

            sample = self._closest_history(track, detected_at)
            if sample is not None:
                offset = [det_bbox[i] - float(sample[i]) for i in range(4)]
                width = max(1.0, float(sample[2]) - float(sample[0]))
                height = max(1.0, float(sample[3]) - float(sample[1]))
                limit = max(48.0, 1.5 * float((width * width + height * height) ** 0.5))
                if float((offset[0] ** 2 + offset[1] ** 2) ** 0.5) <= limit:
                    self._shift_track(track, offset, scale, detected_at)
                else:
                    # 偏差过大：视为光流跟错目标，直接用检测外推位置重置。
                    sample = None
            if sample is None:
                track["bbox"] = [det_bbox[0] + shift_x, det_bbox[1] + shift_y,
                                 det_bbox[2] + shift_x, det_bbox[3] + shift_y]
                track["points"] = self._seed_points(
                    gray, [value / scale for value in track["bbox"]])
            track["class_name"] = str(detection.get("class_name") or track["class_name"])
            track["confidence"] = float(detection.get("confidence") or track["confidence"])
            track["detected_at"] = now
            track["updated_at"] = now
            if track.get("points") is None or len(track["points"]) < 3:
                track["points"] = self._seed_points(
                    gray, [value / scale for value in track["bbox"]])
            # 框修正后夹回画面内，避免“框到画面外/空气”。
            bx1 = max(0.0, min(source_w, float(track["bbox"][0])))
            by1 = max(0.0, min(source_h, float(track["bbox"][1])))
            bx2 = max(0.0, min(source_w, float(track["bbox"][2])))
            by2 = max(0.0, min(source_h, float(track["bbox"][3])))
            if bx2 - bx1 >= 2 and by2 - by1 >= 2:
                track["bbox"] = [bx1, by1, bx2, by2]
            if track.get("state") == "lost":
                track["points"] = self._seed_points(
                    gray, [value / scale for value in track["bbox"]])
                track["state"] = "tracked"
            if abs(float(track.get("vx_px_s") or 0.0)) < 1e-3 and abs(det_vx) >= 1e-3:
                track["vx_px_s"] = det_vx
                track["vy_px_s"] = det_vy
            self._last_detection[key] = {"at": detected_at, "bbox": det_bbox}

        for key, item in list(self._last_detection.items()):
            if now - float(item.get("at") or now) > 8.0:
                self._last_detection.pop(key, None)

    def update(
        self,
        frame: np.ndarray,
        detections: Optional[Iterable[dict[str, Any]]] = None,
        *,
        frame_id: Optional[int] = None,
        now: Optional[float] = None,
    ) -> list[dict[str, Any]]:
        """Advance visual tracks on one frame; detections reset matching boxes."""
        if frame is None or getattr(frame, "size", 0) == 0:
            return []
        now = time.time() if now is None else float(now)
        source_height, source_width = frame.shape[:2]
        # 先缩彩色再转灰度：4K 直接 cvtColor 再 resize 要付两次全尺寸遍历，
        # 实测在检测线程争 GIL 时单帧能涨到 100ms+。默认流分辨率 960。
        try:
            flow_width = int(os.environ.get("DEMO_FLOW_WIDTH", "960") or 960)
        except (TypeError, ValueError):
            flow_width = 960
        flow_width = max(160, min(flow_width, source_width))
        scale = source_width / max(1, flow_width)
        if scale > 1.0:
            flow_height = max(1, round(source_height / scale))
            gray = cv2.cvtColor(
                cv2.resize(frame, (flow_width, flow_height), interpolation=cv2.INTER_AREA),
                cv2.COLOR_BGR2GRAY,
            )
        else:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        with self._lock:
            previous = self._previous_gray
            if previous is not None and previous.shape == gray.shape and self._tracks:
                for track in self._tracks.values():
                    points = track.get("points")
                    if points is None or len(points) < 3:
                        track["state"] = "lost"
                        continue
                    moved, status, error = cv2.calcOpticalFlowPyrLK(
                        previous, gray, points, None,
                        winSize=(21, 21), maxLevel=2,
                        criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 20, 0.03),
                    )
                    if moved is None or status is None:
                        track["state"] = "lost"
                        continue
                    valid = status.reshape(-1).astype(bool)
                    if error is not None:
                        valid &= error.reshape(-1) < 40.0
                    old = points.reshape(-1, 2)[valid]
                    new = moved.reshape(-1, 2)[valid]
                    if len(new) < 3:
                        track["state"] = "lost"
                        continue
                    delta = np.median(new - old, axis=0) * scale
                    bbox = track["bbox"]
                    dx, dy = float(delta[0]), float(delta[1])
                    shifted = [bbox[0] + dx, bbox[1] + dy, bbox[2] + dx, bbox[3] + dy]
                    # LK may stay numerically valid after its features drift onto
                    # the road/background. Keep only points still supporting the
                    # proposed vehicle box; otherwise stop drawing this prediction.
                    margin_x = max(4.0, (shifted[2] - shifted[0]) * 0.2)
                    margin_y = max(4.0, (shifted[3] - shifted[1]) * 0.2)
                    scaled_points = new * scale
                    inside = (
                        (scaled_points[:, 0] >= shifted[0] - margin_x)
                        & (scaled_points[:, 0] <= shifted[2] + margin_x)
                        & (scaled_points[:, 1] >= shifted[1] - margin_y)
                        & (scaled_points[:, 1] <= shifted[3] + margin_y)
                    )
                    if int(inside.sum()) < 3 or inside.mean() < 0.4:
                        track["state"] = "lost"
                        continue
                    if (shifted[2] <= 0 or shifted[3] <= 0
                            or shifted[0] >= source_width or shifted[1] >= source_height):
                        track["state"] = "lost"
                        continue
                    track["bbox"] = shifted
                    dt = max(1e-3, now - float(track.get("updated_at", now)))
                    track["vx_px_s"] = dx / dt
                    track["vy_px_s"] = dy / dt
                    track["updated_at"] = now
                    track["points"] = new[inside].reshape(-1, 1, 2).astype(np.float32)
                    track["state"] = "tracked"
                    if len(track["points"]) < 8:
                        track["points"] = self._seed_points(gray, [v / scale for v in track["bbox"]])

            # 消费 worker 排队的检测（可能来自 1~3 秒前的帧）。
            pending, self._pending = self._pending, []
            for detected_at, batch, det_frame_id in pending:
                self._apply_detections(gray, batch, detected_at, now, scale,
                                       frame_id=det_frame_id)

            if detections is not None:
                for detection in detections:
                    if not isinstance(detection, dict):
                        continue
                    track_id = detection.get("track_id", detection.get("id"))
                    raw_box = detection.get("bbox")
                    if track_id is None or not isinstance(raw_box, (list, tuple)) or len(raw_box) < 4:
                        continue
                    try:
                        bbox = [float(value) for value in raw_box[:4]]
                    except (TypeError, ValueError):
                        continue
                    if bbox[2] <= bbox[0] or bbox[3] <= bbox[1]:
                        continue
                    key = str(track_id)
                    points = self._seed_points(gray, [v / scale for v in bbox])
                    previous_track = self._tracks.get(key) or {}
                    self._tracks[key] = {
                        "track_id": track_id,
                        "class_name": str(detection.get("class_name") or "vehicle"),
                        "confidence": float(detection.get("confidence") or 0.0),
                        "bbox": bbox,
                        "points": points,
                        "detected_at": now,
                        "updated_at": now,
                        "vx_px_s": float(previous_track.get("vx_px_s") or 0.0),
                        "vy_px_s": float(previous_track.get("vy_px_s") or 0.0),
                        "state": "detected",
                        "frame_id": frame_id,
                        "history": [],
                    }

            for track in self._tracks.values():
                history = track.setdefault("history", [])
                history.append((now, list(track["bbox"])))
                while history and now - float(history[0][0]) > 4.0:
                    history.pop(0)

            for key, track in list(self._tracks.items()):
                if now - float(track.get("detected_at", now)) > self.max_age_seconds:
                    self._tracks.pop(key, None)

            self._previous_gray = gray
            self._frame_id = frame_id
            return [
                {
                    "track_id": track["track_id"],
                    "class_name": track["class_name"],
                    "confidence": round(float(track["confidence"]), 3),
                    "bbox": [round(float(value), 2) for value in track["bbox"]],
                    "state": track["state"],
                    "detection_age_ms": round(max(0.0, now - track["detected_at"]) * 1000, 1),
                    "vx_px_s": round(float(track.get("vx_px_s") or 0.0), 2),
                    "vy_px_s": round(float(track.get("vy_px_s") or 0.0), 2),
                }
                for track in self._tracks.values()
                if track["state"] != "lost"
            ]

    def snapshot(self, now: Optional[float] = None) -> list[dict[str, Any]]:
        now = time.time() if now is None else float(now)
        with self._lock:
            expired = [
                key for key, track in self._tracks.items()
                if now - float(track.get("detected_at", now)) > self.max_age_seconds
            ]
            for key in expired:
                self._tracks.pop(key, None)
            return [
                {
                    "track_id": track["track_id"],
                    "class_name": track["class_name"],
                    "confidence": round(float(track["confidence"]), 3),
                    "bbox": [round(float(value), 2) for value in track["bbox"]],
                    "state": track["state"],
                    "detection_age_ms": round(max(0.0, now - track["detected_at"]) * 1000, 1),
                    "vx_px_s": round(float(track.get("vx_px_s") or 0.0), 2),
                    "vy_px_s": round(float(track.get("vy_px_s") or 0.0), 2),
                }
                for track in self._tracks.values()
                if track["state"] != "lost"
            ]

    def reset(self) -> None:
        with self._lock:
            self._previous_gray = None
            self._frame_id = None
            self._tracks.clear()
            self._pending.clear()
            self._last_detection.clear()

