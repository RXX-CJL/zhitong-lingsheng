# -*- coding: utf-8 -*-
r"""几何工具单测（TDD 第一批）。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_geometry.py -v

纯标准库，不依赖 numpy/cv2。
"""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from traffic.contracts import Point2D  # noqa: E402
from traffic.geometry import (  # noqa: E402
    Crossing,
    SimilarityTransform,
    line_crossing,
    point_in_polygon,
    polygon_area,
    project_homography,
    segment_side,
)


# ----------------------------------------------------------------------
# 多边形
# ----------------------------------------------------------------------
def test_point_in_polygon_inside_outside_boundary():
    poly = (Point2D(0, 0), Point2D(10, 0), Point2D(10, 10), Point2D(0, 10))
    assert point_in_polygon(Point2D(5, 5), poly) is True
    assert point_in_polygon(Point2D(15, 5), poly) is False
    # 边界算在内，避免车道边缘的轨迹被系统性丢掉
    assert point_in_polygon(Point2D(0, 5), poly) is True


def test_polygon_area():
    poly = (Point2D(0, 0), Point2D(10, 0), Point2D(10, 10), Point2D(0, 10))
    assert polygon_area(poly) == pytest.approx(100.0)


# ----------------------------------------------------------------------
# 有向线段
# ----------------------------------------------------------------------
def test_segment_side_sign():
    a, b = Point2D(0, 0), Point2D(10, 0)  # 线沿 +x
    assert segment_side(a, b, Point2D(5, 5)) > 0
    assert segment_side(a, b, Point2D(5, -5)) < 0
    assert segment_side(a, b, Point2D(5, 0)) == pytest.approx(0.0)


def test_line_crossing_direction_and_point():
    a, b = Point2D(0, 0), Point2D(0, 10)  # 线沿 +y
    c = line_crossing(Point2D(1, 5), Point2D(-1, 5), a, b)
    assert isinstance(c, Crossing)
    assert c.direction == "neg_to_pos"
    assert c.point.x == pytest.approx(0.0)
    assert c.point.y == pytest.approx(5.0)


def test_line_crossing_reverse():
    a, b = Point2D(0, 0), Point2D(0, 10)
    c = line_crossing(Point2D(-1, 5), Point2D(1, 5), a, b)
    assert c.direction == "pos_to_neg"


def test_line_crossing_outside_segment_is_none():
    a, b = Point2D(0, 0), Point2D(0, 10)
    # 线段延长线上穿越，但不在 a->b 范围内
    assert line_crossing(Point2D(1, 20), Point2D(-1, 20), a, b) is None


def test_no_crossing_when_same_side():
    a, b = Point2D(0, 0), Point2D(0, 10)
    assert line_crossing(Point2D(1, 2), Point2D(1, 8), a, b) is None


def test_zero_side_does_not_fire_crossing():
    a, b = Point2D(0, 0), Point2D(0, 10)
    assert line_crossing(Point2D(1, 5), Point2D(0, 5), a, b) is None


# ----------------------------------------------------------------------
# 单应矩阵
# ----------------------------------------------------------------------
def test_project_homography_identity():
    H = (1, 0, 0, 0, 1, 0, 0, 0, 1)
    p = project_homography(H, 3, 4)
    assert (p.x, p.y) == pytest.approx((3.0, 4.0))


def test_project_homography_scale():
    H = (2, 0, 0, 0, 2, 0, 0, 0, 1)
    p = project_homography(H, 3, 4)
    assert (p.x, p.y) == pytest.approx((6.0, 8.0))


def test_project_homography_perspective_divide():
    H = (1, 0, 0, 0, 1, 0, 0.1, 0.2, 1)
    p = project_homography(H, 3, 4)
    # w = 0.1*3 + 0.2*4 + 1 = 2.1
    assert (p.x, p.y) == pytest.approx((3.0 / 2.1, 4.0 / 2.1))


def test_project_homography_degenerate_returns_none():
    H = (0, 0, 0, 0, 0, 0, 0, 0, 0)
    assert project_homography(H, 1, 1) is None


# ----------------------------------------------------------------------
# 相似变换
# ----------------------------------------------------------------------
def test_similarity_identity():
    t = SimilarityTransform()
    p = t.apply(Point2D(1, 2))
    assert (p.x, p.y) == pytest.approx((1.0, 2.0))


def test_similarity_scale_rotate_translate():
    # 先旋转 90°，再放大 2 倍，再平移 (10, 0)
    t = SimilarityTransform(scale=2.0, rotation_deg=90.0, tx=10.0, ty=0.0)
    p = t.apply(Point2D(1, 0))
    # 旋转 90°: (0, 1)，放大: (0, 2)，平移: (10, 2)
    assert (p.x, p.y) == pytest.approx((10.0, 2.0))


def test_similarity_from_two_points():
    # 相机地面 x 轴对应路口 +y 轴，原点偏移 (100, 200)
    t = SimilarityTransform.from_two_points(
        src_a=Point2D(0, 0), dst_a=Point2D(100, 200),
        src_b=Point2D(10, 0), dst_b=Point2D(100, 210),
    )
    p = t.apply(Point2D(5, 0))
    assert (p.x, p.y) == pytest.approx((100.0, 205.0))
