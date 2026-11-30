# -*- coding: utf-8 -*-
"""二维几何工具。

- 有向线段侧别 / 穿越检测
- 点在多边形内（边界算内）
- 3x3 单应矩阵投影
- 二维相似变换（缩放 + 旋转 + 平移）

纯标准库，不依赖 numpy / cv2。
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

from .contracts import Point2D


EPS = 1e-9


@dataclass(frozen=True)
class Crossing:
    """一次有向穿越。"""

    point: Point2D
    direction: str          # pos_to_neg | neg_to_pos
    side_prev: float
    side_cur: float


def _as_point(p) -> Point2D:
    if isinstance(p, Point2D):
        return p
    return Point2D(float(p[0]), float(p[1]))


def _on_segment(a: Point2D, b: Point2D, p: Point2D) -> bool:
    cross = (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)
    if abs(cross) > EPS:
        return False
    dot = (p.x - a.x) * (p.x - b.x) + (p.y - a.y) * (p.y - b.y)
    return dot <= EPS


def point_in_polygon(p: Point2D, polygon: Sequence[Point2D]) -> bool:
    """射线法。边界上的点算在内部。"""
    p = _as_point(p)
    poly = tuple(_as_point(q) for q in polygon)
    n = len(poly)
    if n < 3:
        return False
    inside = False
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        if _on_segment(a, b, p):
            return True
        if (a.y > p.y) != (b.y > p.y):
            x_cross = a.x + (p.y - a.y) * (b.x - a.x) / (b.y - a.y)
            if p.x < x_cross:
                inside = not inside
    return inside


def polygon_area(polygon: Sequence[Point2D]) -> float:
    poly = tuple(_as_point(q) for q in polygon)
    if len(poly) < 3:
        return 0.0
    s = 0.0
    for i in range(len(poly)):
        a = poly[i]
        b = poly[(i + 1) % len(poly)]
        s += a.x * b.y - b.x * a.y
    return abs(s) / 2.0


def segment_side(a: Point2D, b: Point2D, p: Point2D) -> float:
    """叉积：a->b 左侧为正，右侧为负（标准数学坐标系）。"""
    a, b, p = _as_point(a), _as_point(b), _as_point(p)
    return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)


def line_crossing(p_prev: Point2D, p_cur: Point2D,
                  a: Point2D, b: Point2D) -> Optional[Crossing]:
    """判断轨迹段 p_prev->p_cur 是否穿过有向线段 a->b。

    - 任一端点落在线上（side≈0）不触发穿越，避免抖动被重复计数。
    - 交点必须落在线段 a->b 内，延长线上的穿越不算。
    """
    p_prev, p_cur, a, b = _as_point(p_prev), _as_point(p_cur), _as_point(a), _as_point(b)
    s_prev = segment_side(a, b, p_prev)
    s_cur = segment_side(a, b, p_cur)
    if abs(s_prev) <= EPS or abs(s_cur) <= EPS:
        return None
    if s_prev * s_cur > 0:
        return None

    t = s_prev / (s_prev - s_cur)
    if not (0.0 <= t <= 1.0):
        return None
    point = Point2D(
        p_prev.x + t * (p_cur.x - p_prev.x),
        p_prev.y + t * (p_cur.y - p_prev.y),
    )
    abx, aby = b.x - a.x, b.y - a.y
    denom = abx * abx + aby * aby
    if denom <= EPS:
        return None
    u = ((point.x - a.x) * abx + (point.y - a.y) * aby) / denom
    if not (0.0 <= u <= 1.0):
        return None

    direction = "pos_to_neg" if s_prev > 0 else "neg_to_pos"
    return Crossing(point=point, direction=direction,
                    side_prev=s_prev, side_cur=s_cur)


def project_homography(H: Sequence[float], u: float, v: float) -> Optional[Point2D]:
    """3x3 单应矩阵（行优先 9 个数）投影像素点。

    返回 None 表示退化或结果非有限。
    """
    if H is None or len(H) != 9:
        return None
    h = [float(x) for x in H]
    x = h[0] * u + h[1] * v + h[2]
    y = h[3] * u + h[4] * v + h[5]
    w = h[6] * u + h[7] * v + h[8]
    if abs(w) <= EPS:
        return None
    X, Y = x / w, y / w
    if not (math.isfinite(X) and math.isfinite(Y)):
        return None
    return Point2D(X, Y)


@dataclass(frozen=True)
class SimilarityTransform:
    """二维相似变换：先缩放、再旋转、再平移。"""

    scale: float = 1.0
    rotation_deg: float = 0.0
    tx: float = 0.0
    ty: float = 0.0

    def __post_init__(self) -> None:
        if not math.isfinite(float(self.scale)) or self.scale == 0:
            raise ValueError("scale 必须是有限非零数")

    def apply(self, p: Point2D) -> Point2D:
        p = _as_point(p)
        rad = math.radians(self.rotation_deg)
        c, s = math.cos(rad), math.sin(rad)
        x = p.x * self.scale
        y = p.y * self.scale
        return Point2D(x * c - y * s + self.tx,
                       x * s + y * c + self.ty)

    @classmethod
    def from_two_points(cls, src_a: Point2D, dst_a: Point2D,
                        src_b: Point2D, dst_b: Point2D) -> "SimilarityTransform":
        """由两个对应点解相似变换。"""
        src_a, dst_a = _as_point(src_a), _as_point(dst_a)
        src_b, dst_b = _as_point(src_b), _as_point(dst_b)
        sv = (src_b.x - src_a.x, src_b.y - src_a.y)
        dv = (dst_b.x - dst_a.x, dst_b.y - dst_a.y)
        slen = math.hypot(*sv)
        dlen = math.hypot(*dv)
        if slen <= EPS:
            raise ValueError("源点不能重合")
        scale = dlen / slen
        rot = math.degrees(math.atan2(dv[1], dv[0]) - math.atan2(sv[1], sv[0]))
        base = cls(scale=scale, rotation_deg=rot)
        # 平移：dst_a - R*scale*src_a
        rotated = base.apply(src_a)
        return cls(scale=scale, rotation_deg=rot,
                   tx=dst_a.x - rotated.x, ty=dst_a.y - rotated.y)
