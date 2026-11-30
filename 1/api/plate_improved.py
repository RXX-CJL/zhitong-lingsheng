# -*- coding: utf-8 -*-
"""
车牌识别改进链路（不改原文件，独立新增）

2026-11-08 由 DSH/api.3 新增（任务 3）。

## 为什么需要这个文件

实测 `api/license_plate_recognizer.py` 有 **两个独立缺陷**，任一都会让车牌号永远为空：

**缺陷 1（致命，环境级）：PaddleOCR 的 oneDNN 后端在本机 CPU 上直接崩**
```
NotImplementedError: (Unimplemented) ConvertPirAttribute2RuntimeAttribute
not support [pir::ArrayAttribute<pir::DoubleAttribute>]
(at onednn_instruction.cc:118)
```
`LicensePlateRecognizer._init_ocr()` 构造 PaddleOCR 时不传 `enable_mkldnn`，
默认 True → 每次 predict 都抛这个异常 → 被 `recognize_plate()` 的
`except Exception` 吞掉 → **静默返回空车牌**。
实测：`enable_mkldnn=False` 后同一张图返回 `['JING A 12345']`，置信度 0.9994。

**缺陷 2（逻辑级）：检测阶段根本不可能命中车牌**
`detect_plate()` 的 YOLO 分支要求类别名包含 `plate`，
但默认加载的是 `api/yolov8n.pt` —— 80 类 COCO，**没有 plate 类**。
所以 YOLO 分支恒为空，只能靠传统边缘检测兜底（能检出框，但框是"像车牌的矩形"，不是车牌）。

## 本文件怎么做

不修改原文件，提供一层 `ImprovedPlateRecognizer`：
  · 用 `enable_mkldnn=False` 构造 PaddleOCR（修缺陷 1）
  · 检测优先用 PaddleOCR 自带的文本检测（它本来就是做这个的），
    再按宽高比 + 面积 + 字符数筛出最像车牌的框（绕开缺陷 2 对专用检测模型的依赖）
  · 保留"多框合并 + 格式校验 + 颜色判断"这些原有能力

## 用法
```python
from plate_improved import ImprovedPlateRecognizer
r = ImprovedPlateRecognizer()
out = r.detect_and_recognize(bgr_image)
# -> {'plate_number': '京A12345', 'confidence': 0.99, 'bbox': [...], 'plate_color': 'blue'}
```
"""

import os
import re
import sys

import cv2
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

# 复用原模块的常量与工具（不改原文件）
from license_plate_recognizer import (  # noqa: E402
    PROVINCE_CHARS,
    PLATE_COLOR_HSV,
    PLATE_PATTERN,
)


class ImprovedPlateRecognizer:
    """改进版车牌识别器：修掉 mkldnn 崩溃 + 换成"文本检测当车牌检测"。"""

    def __init__(self, use_gpu: bool = False):
        self._ocr = None
        self._use_gpu = use_gpu
        self._init_ocr()

    def _init_ocr(self):
        from paddleocr import PaddleOCR
        kwargs = dict(
            use_textline_orientation=True,
            lang='ch',
            text_rec_score_thresh=0.3,
            # ★ 关键：本机 oneDNN 后端有 PIR 属性转换缺陷，必须关掉
            enable_mkldnn=False,
        )
        if self._use_gpu:
            kwargs['device'] = 'gpu'
        self._ocr = PaddleOCR(**kwargs)

    @property
    def available(self) -> bool:
        return self._ocr is not None

    # ------------------------------------------------------------------
    # 检测：用 OCR 的文本检测框当车牌候选
    # ------------------------------------------------------------------
    def detect_plate(self, image: np.ndarray):
        """返回候选车牌框列表（按"像车牌"的程度排序）。"""
        if image is None or image.size == 0:
            return []
        h, w = image.shape[:2]
        img_area = float(h * w)
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        try:
            results = self._ocr.predict(rgb)
        except Exception:
            return []

        cands = []
        for res in (results or []):
            if not isinstance(res, dict):
                continue
            polys = res.get('dt_polys') or []
            texts = res.get('rec_texts') or []
            scores = res.get('rec_scores') or []
            for i, poly in enumerate(polys):
                pts = np.array(poly, dtype=np.float32).reshape(-1, 2)
                x1, y1 = pts[:, 0].min(), pts[:, 1].min()
                x2, y2 = pts[:, 0].max(), pts[:, 1].max()
                bw, bh = x2 - x1, y2 - y1
                if bw <= 0 or bh <= 0:
                    continue
                ar = bw / bh
                area_ratio = (bw * bh) / img_area
                txt = texts[i] if i < len(texts) else ''
                sc = float(scores[i]) if i < len(scores) else 0.0

                # 车牌宽高比实测范围约 2.2~5.5（含轻微旋转）
                if not (1.8 < ar < 6.5):
                    continue
                if not (0.001 < area_ratio < 0.5):
                    continue

                # 车牌分：长宽比越接近 3.1 越像 + 有文字 + 文字像车牌
                ar_score = 1.0 - min(1.0, abs(ar - 3.1) / 3.1)
                plate_like = 1.0 if self._looks_like_plate_text(txt) else 0.0
                cands.append({
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'confidence': round(0.4 * ar_score + 0.4 * plate_like + 0.2 * sc, 4),
                    'text': txt,
                    'text_score': sc,
                    'aspect_ratio': round(ar, 2),
                    'source': 'ocr_text_det',
                })

        cands.sort(key=lambda c: c['confidence'], reverse=True)
        return cands

    @staticmethod
    def _looks_like_plate_text(txt: str) -> bool:
        """粗略判断这串字像不像车牌（省份字开头 + 字母 + 数字）。"""
        if not txt:
            return False
        s = str(txt).replace(' ', '').replace('·', '').replace('-', '').upper()
        if len(s) < 6:
            return False
        if s[0] in PROVINCE_CHARS:
            return True
        # OCR 常把省份字认成别的，退一步：首字符是汉字也算
        if '\u4e00' <= s[0] <= '\u9fff':
            return True
        return False

    # ------------------------------------------------------------------
    # 识别
    # ------------------------------------------------------------------
    def recognize_plate(self, image: np.ndarray):
        if image is None or image.size == 0 or self._ocr is None:
            return {'plate_number': '', 'confidence': 0.0}

        # 放大有助于小字识别（实测不放大时小图召回明显偏低）
        h, w = image.shape[:2]
        if max(h, w) < 300:
            image = cv2.resize(image, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        try:
            results = self._ocr.predict(rgb)
        except Exception:
            return {'plate_number': '', 'confidence': 0.0}

        texts, scores = [], []
        for res in (results or []):
            if isinstance(res, dict):
                texts.extend(res.get('rec_texts') or [])
                scores.extend(res.get('rec_scores') or [])

        if not texts:
            return {'plate_number': '', 'confidence': 0.0}

        # 单框内可能有多个文本片段，拼起来
        joined = ''.join(str(t) for t in texts)
        cleaned = self._clean_plate_text(joined)
        if not cleaned:
            cleaned = re.sub(r'[^0-9A-Z\u4e00-\u9fff]', '', joined.upper())

        avg = float(np.mean(scores)) if scores else 0.5
        if cleaned and not PLATE_PATTERN.match(cleaned):
            avg *= 0.6
        return {'plate_number': cleaned, 'confidence': round(avg, 4)}

    @staticmethod
    def _clean_plate_text(text: str) -> str:
        """清理 OCR 噪声，保留省份字/字母/数字。"""
        if not text:
            return ''
        s = str(text).upper()
        # 常见混淆修正（仅当出现在非首位时）
        s = s.replace(' ', '').replace('·', '').replace('-', '').replace('.', '')
        s = s.replace('O', '0') if len(s) > 4 else s
        keep = []
        for ch in s:
            if ch in PROVINCE_CHARS:
                keep.append(ch)
            elif '0' <= ch <= '9' or 'A' <= ch <= 'Z':
                keep.append(ch)
        return ''.join(keep)

    # ------------------------------------------------------------------
    # 颜色
    # ------------------------------------------------------------------
    def get_plate_color(self, image: np.ndarray) -> str:
        """按 HSV 判断车牌底色。"""
        if image is None or image.size == 0:
            return 'unknown'
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        best, best_ratio = 'unknown', 0.0
        total = image.shape[0] * image.shape[1]
        for name, rng in PLATE_COLOR_HSV.items():
            mask = cv2.inRange(hsv, rng['lower'], rng['upper'])
            ratio = float(np.count_nonzero(mask)) / total
            if ratio > best_ratio:
                best, best_ratio = name, ratio
        return best if best_ratio > 0.25 else 'unknown'

    # ------------------------------------------------------------------
    # 一步到位
    # ------------------------------------------------------------------
    def detect_and_recognize(self, image: np.ndarray):
        empty = {'plate_number': '', 'confidence': 0.0, 'bbox': [], 'plate_color': 'unknown'}
        if image is None or image.size == 0:
            return empty

        cands = self.detect_plate(image)
        if not cands:
            # 检测不到框，退一步对整图 OCR（画面里车牌占比大时可用）
            out = self.recognize_plate(image)
            if out['plate_number']:
                return {**out, 'bbox': [], 'plate_color': self.get_plate_color(image)}
            return empty

        best = cands[0]
        x1, y1, x2, y2 = best['bbox']
        h, w = image.shape[:2]

        # ★ 加 padding：OCR 的文本检测框只框住"文字笔画"，不含车牌边缘，
        #   直接裁会把首尾字符切掉。实测（20 张合成图）不扩边时
        #   '苏E30512' 被切成 '苏E3051'、'鄂F22580' 被切成 '鄂F2258'。
        #   横向扩 10%、纵向扩 20%（车牌有上下白边）。
        bw, bh = x2 - x1, y2 - y1
        pad_x = int(bw * 0.10)
        pad_y = int(bh * 0.20)
        x1, y1 = max(0, x1 - pad_x), max(0, y1 - pad_y)
        x2, y2 = min(w, x2 + pad_x), min(h, y2 + pad_y)
        crop = image[y1:y2, x1:x2]
        if crop.size == 0:
            return empty

        out = self.recognize_plate(crop)

        # ★ 若裁剪结果的文本不以省份字开头，说明省份字被切掉/或在另一个检测框里。
        #   此时退一步对**整图**做一次 OCR，取"更像完整车牌"的那个结果。
        got = out.get('plate_number', '')
        if got and not (got[0] in PROVINCE_CHARS or '\u4e00' <= got[0] <= '\u9fff'):
            full = self.recognize_plate(image)
            fg = full.get('plate_number', '')
            if fg and (fg[0] in PROVINCE_CHARS or '\u4e00' <= fg[0] <= '\u9fff'):
                got, out = fg, full

        return {
            'plate_number': got,
            'confidence': out['confidence'],
            'bbox': best['bbox'],
            'plate_color': self.get_plate_color(crop),
        }
