"""PoE2 화폐거래소 비율 팝업 전용 픽셀 템플릿 숫자 인식기 (glyph_ocr.py).

- Windows.Media.Ocr(ko-KR)이 2:1 -> 12:1, 1:6 -> 1:16 등으로 숫자 '1'을 끼워 넣거나
  소수점('.')을 증발시키는 문제를 원천 차단한다.
- 추가 패키지 불필요 (Pillow만 사용).
- 글자 템플릿: 같은 폴더의 glyphs.json (0~9, :, ., ,, < 14글자, 높이 17px 정규화).
- 해상도가 달라져도 행 높이(h)를 17px로 자동 스케일링해 비교한다.
"""
from __future__ import annotations

import io
import json
import os
import re
from fractions import Fraction
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GLYPHS_PATH = os.path.join(BASE_DIR, "glyphs.json")

_GLYPHS_CACHE: dict | None = None
BRIGHT_THRESHOLD = 158
RATIO_RE = re.compile(r"([<]?)\s*(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")


def load_glyphs(path: str = GLYPHS_PATH) -> dict:
    global _GLYPHS_CACHE
    if _GLYPHS_CACHE is not None and path == GLYPHS_PATH:
        return _GLYPHS_CACHE
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    loaded = {}
    for ch, info in raw.items():
        w, h = int(info["w"]), int(info["h"])
        flat = [float(v) for row in info["data"] for v in row]
        loaded[ch] = {"w": w, "h": h, "flat": flat, "data": info["data"]}
    if path == GLYPHS_PATH:
        _GLYPHS_CACHE = loaded
    return loaded


def _img_to_bw(img: Image.Image, thr: int = BRIGHT_THRESHOLD) -> tuple[int, int, list[list[int]]]:
    g = img.convert("L")
    w, h = g.size
    px = list(g.getdata())
    rows = [[1 if px[y * w + x] >= thr else 0 for x in range(w)] for y in range(h)]
    return w, h, rows


def _find_bands(bw: list[list[int]], w: int, h: int) -> list[tuple[int, int]]:
    # 헤더('비율'/'재고') 건너뛰기: 상단 14% 이후 탐색
    min_on = max(6, int(w * 0.025))
    off_on = max(3, int(w * 0.012))
    min_h = max(8, int(h * 0.035))
    bands = []
    in_b = False
    start = 0
    for y in range(int(h * 0.14), h - 3):
        s = sum(bw[y])
        if s >= min_on and not in_b:
            in_b = True
            start = y
        elif s < off_on and in_b:
            in_b = False
            if y - start >= min_h:
                bands.append((start, y))
    if in_b and h - start >= min_h:
        bands.append((start, h))
    return bands


def _segment_spans(band: list[list[int]], x0: int, x1: int) -> list[tuple[int, int, list[list[int]]]]:
    bh = len(band)
    spans = []
    in_c = False
    s = 0
    for x in range(x0, x1):
        col_sum = sum(band[y][x] for y in range(bh))
        if col_sum > 0 and not in_c:
            in_c = True
            s = x
        elif col_sum == 0 and in_c:
            in_c = False
            spans.append((s, x))
    if in_c:
        spans.append((s, x1))

    out = []
    for a, b in spans:
        sub = [band[y][a:b] for y in range(bh)]
        # 극소 노이즈(1x1) 제거
        total_on = sum(sum(r) for r in sub)
        if total_on <= 1:
            continue
        out.append((a, b, sub))
    return out


def _resize_mask(sub: list[list[int]], tw: int, th: int) -> list[float]:
    sh = len(sub)
    sw = len(sub[0]) if sh else 0
    if sh == th and sw == tw:
        return [float(v) for row in sub for v in row]
    im = Image.new("L", (sw, sh))
    im.putdata([255 if v else 0 for row in sub for v in row])
    res = im.resize((tw, th), Image.BILINEAR)
    return [v / 255.0 for v in res.getdata()]


def _match_char(sub: list[list[int]], glyphs: dict, allowed: str) -> tuple[str, float]:
    """정규화 L1/MSE 기반 최적 문자 매칭 (반환: (char, score 0~1))."""
    sh = len(sub)
    sw = len(sub[0]) if sh else 0
    if sh == 0 or sw == 0:
        return "", 0.0
    # 높이 17px 기준 비율 폭
    norm_w = sw * (17.0 / sh)
    # 얇은 문장부호(':', '.', ',') 우선 처리 — 점 개수/위치로 100% 구분
    if norm_w <= 3.8:
        # 2개 이상 수직 점 분리 여부
        row_on = [1 if any(r) else 0 for r in sub]
        groups = 0
        prev = 0
        for v in row_on:
            if v and not prev:
                groups += 1
            prev = v
        if groups >= 2:
            return ":", 0.99
        # 단일 점의 세로 중심: 위/아래
        ys = [y for y in range(sh) for x in range(sw) if sub[y][x]]
        if not ys:
            return "", 0.0
        span_h = max(ys) - min(ys) + 1
        # 콤마(',')는 allowed에 있을 때만 판별 (비율 칸은 항상 소수점 '.')
        if "," in allowed and (span_h >= 4 or max(ys) >= sh - 1):
            return ",", 0.95
        return ".", 0.95

    best_ch = ""
    best_score = -1.0
    for ch in allowed:
        if ch in (":", ".", ",") or ch not in glyphs:
            continue
        t = glyphs[ch]
        tw, th = t["w"], t["h"]
        # 폭 차이가 너무 큰 후보 제외 (예: 0/4/8 vs 1)
        if abs(norm_w - tw) > 4.2:
            continue
        vec = _resize_mask(sub, tw, th)
        tf = t["flat"]
        n = len(tf)
        # 부드러운 일치도: 1 - 평균절대오차(MAE)
        mae = sum(abs(vec[i] - tf[i]) for i in range(n)) / n
        # 폭 차이 미세 패널티
        score = (1.0 - mae) - abs(norm_w - tw) * 0.015
        if score > best_score:
            best_score = score
            best_ch = ch
    return best_ch, max(0.0, best_score)


def _decode_side(band: list[list[int]], x0: int, x1: int, glyphs: dict, allowed: str) -> tuple[str, float]:
    spans = _segment_spans(band, x0, x1)
    if not spans:
        return "", 0.0
    # 폭이 너무 넓은 덩어리(글자 2개가 살짝 붙은 경우)는 중앙 최소 골에서 1회 분할
    fixed = []
    for a, b, sub in spans:
        sh = len(sub)
        sw = b - a
        norm_w = sw * (17.0 / sh) if sh else 0
        if norm_w >= 14.5:
            # 좁은 점('.' 등)이 숫자 옆에 붙은 경우도 대비해 20~80% 구간에서 최소 골 분할
            lo = max(2, int(sw * 0.20))
            hi = min(sw - 2, int(sw * 0.80))
            split_k = min(range(lo, hi), key=lambda k: sum(sub[y][k] for y in range(sh)))
            fixed.append((a, a + split_k, [r[:split_k] for r in sub]))
            fixed.append((a + split_k, b, [r[split_k:] for r in sub]))
        else:
            fixed.append((a, b, sub))

    chars = []
    scores = []
    for _, _, sub in fixed:
        ch, sc = _match_char(sub, glyphs, allowed)
        if ch and sc >= 0.48:
            chars.append(ch)
            scores.append(sc)
    text = "".join(chars)
    avg_sc = sum(scores) / len(scores) if scores else 0.0
    return text, avg_sc


def parse_popup_image(png_bytes: bytes, split_ratio: float = 0.48) -> tuple[list[dict], list[dict], list[dict]]:
    """원본(이진화 전) 비율 팝업 PNG를 픽셀 템플릿 매칭으로 읽는다.

    반환: (rows, excluded_lt, debug_rows)
    - rows / excluded_lt 스키마는 tom_divcheck.parse_lines()와 100% 동일.
    """
    glyphs = load_glyphs()
    img = Image.open(io.BytesIO(png_bytes))
    w, h, bw = _img_to_bw(img)
    bands = _find_bands(bw, w, h)
    # 혹시 JPEG/배경 밝기가 살짝 어두운 경우 1회 낮은 임계값 재시도
    if len(bands) < 1:
        w, h, bw = _img_to_bw(img, thr=140)
        bands = _find_bands(bw, w, h)

    split_x = int(w * split_ratio)
    rows = []
    excluded = []
    debug = []

    for by0, by1 in bands:
        band = bw[by0:by1]
        left_txt, l_sc = _decode_side(band, 0, split_x, glyphs, "0123456789:.<")
        right_txt, r_sc = _decode_side(band, split_x, w, glyphs, "0123456789,")
        debug.append({"y": (by0, by1), "left": left_txt, "l_sc": round(l_sc, 3), "right": right_txt, "r_sc": round(r_sc, 3)})

        m = RATIO_RE.search(left_txt)
        if not m:
            continue
        is_lt = bool(m.group(1)) or left_txt.startswith("<")
        left_s, right_s = m.group(2), m.group(3)
        try:
            left_f, right_f = float(left_s), float(right_s)
            if left_f <= 0 or right_f <= 0:
                continue
        except ValueError:
            continue

        stock_digits = re.sub(r"\D", "", right_txt)
        stock = int(stock_digits) if stock_digits else None
        frac = Fraction(left_s) / Fraction(right_s)
        entry = {
            "raw": f"{left_txt} {right_txt}",
            "ratio": f"{left_s}:{right_s}",
            "left": left_f,
            "right": right_f,
            "per_item": right_f / left_f,
            "fraction": f"{frac.numerator}:{frac.denominator}",
            "stock_units": stock,
            "is_lt": is_lt,
        }
        if is_lt:
            excluded.append(entry)
        else:
            rows.append(entry)

    return rows, excluded, debug
