"""PoE2 화폐거래소 비율 팝업 전용 픽셀 템플릿 숫자 인식기 (glyph_ocr.py).

- Windows.Media.Ocr(ko-KR)이 2:1 -> 12:1, 1:6 -> 1:16 등으로 숫자 '1'을 끼워 넣거나
  소수점('.')을 증발시키는 문제를 원천 차단한다.
- 추가 패키지 불필요 (Pillow만 사용).
- 글자 템플릿: 같은 폴더의 glyphs.json (0~9, :, ., ,, <, > 15글자, 높이 17px 정규화).
  '>' 는 '<' 의 좌우 반전(같은 폰트의 대칭 글리프)이다 — 경쟁 거래 표 마지막 행 `> 1:4.50` 용.
- 해상도가 달라져도 행 높이(h)를 17px로 자동 스케일링해 비교한다.

두 가지 진입점:
  · parse_popup_image(png)        — 기존 F2/F3 경로. '체결 가능 거래' 표 1개(REGION 크롭) 전용.
  · parse_dual_popup_image(png)   — Alt+1([담기]) 경로. 팝업 **전체**(체결 가능 거래 + 경쟁 거래
    위아래 두 표) 크롭에서 두 표를 모두 읽어 {'feasible': [...], 'competing': [...]} 로 돌려준다.
    원본 이미지에서 잰 **행 피치**를 기준(DUAL_REF_PITCH=30.8px · 글자 높이 17px)과 비교해 배율을
    정한다(1440p 원본 픽셀 캡처는 무변환 · 2048x1152 스샷 크롭은 ∓1.26배). 전체 폭 1차 판독으로
    표 내용(비율·재고)의 **열 창**을 먼저 재고, 그 창 안에서만 행 밴드를 잡는다 — 팝업 밖 게임 화면
    글자가 행 간격을 메워 두 행을 합치거나(행 소실) 헤더와 첫 행을 붙여 가짜 행을 만들지 않게.
    이진화 임계값 후보(DUAL_THRESHOLDS)마다 읽어 **총 일치점수가 가장 높은 결과**를 채택한다.
    숫자 글리프는 관측·템플릿을 **원래 폭 그대로 둔 채 가로±1px·세로±1px 이동 정렬**로 비교한다
    ('3'→'8' 오독 방지 — 2026-12-30 실사용 스크린샷 `13`→`18`·`13.38`→`18.88` 사고).
    표 구분은 행 간격의 최대 공백(두 표 사이 제목+헤더 구간 ≈ 행 간격의 3배)으로 판정한다.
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
RATIO_RE = re.compile(r"([<>]?)\s*(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")

# ---- 이중 표(체결 가능 거래 + 경쟁 거래) 인식기 기본값 ----
DUAL_REF_WIDTH = 256            # 2560x1440 실측 캡처(화면폭×0.100)의 팝업 크롭 폭(px)
DUAL_GLYPH_H = 17.0             # 기준 글자 높이(px) — glyphs.json 템플릿과 같은 크기
DUAL_REF_PITCH = 30.8           # 기준 크롭(256폭)에서의 행 간격(px) — 실측 2048 스샷 크롭(256폭) 30.8
DUAL_PROBE_THRESHOLD = 140      # 표 내용 열 범위(창)를 먼저 잴 때 쓰는 이진화 임계값
DUAL_THRESHOLDS = (125, 130, 135, 140, 148, 158)   # 이진화 임계값 후보 (총 일치점수 최댓값 채택)
DUAL_GAP_RATIO = 0.82           # 열 묶음 분리 간격 = 글자 높이 × 이 비율 (비율 칸 ↔ 재고 칸)
DUAL_TABLE_GAP_FACTOR = 2.2     # 두 표 사이 세로 간격 > 행 간격 × 이 배수 → 표 경계
DUAL_LEFT_CHARS = "0123456789:.<>"
DUAL_RIGHT_CHARS = "0123456789,"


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


if hasattr(int, "bit_count"):          # Python 3.10+
    def _popcount(v: int) -> int:
        return v.bit_count()
else:                                   # 3.8/3.9 호환
    def _popcount(v: int) -> int:
        return bin(v).count("1")


def _bits_from_template(data: list[list[float]], thr: float = 0.5) -> tuple[list[int], int]:
    """템플릿 행렬 → 행별 비트마스크(bit x = 그 열에 잉크) + 잉크 픽셀 수."""
    rows = []
    on = 0
    for row in data:
        v = 0
        for x, val in enumerate(row):
            if val >= thr:
                v |= 1 << x
        rows.append(v)
        on += _popcount(v)
    return rows, on


def _bits_from_sub(sub: list[list[int]]) -> tuple[list[int], int]:
    rows = []
    on = 0
    for row in sub:
        v = 0
        for x, val in enumerate(row):
            if val:
                v |= 1 << x
        rows.append(v)
        on += _popcount(v)
    return rows, on


def _match_char(sub: list[list[int]], glyphs: dict, allowed: str) -> tuple[str, float]:
    """픽셀 템플릿 최적 문자 매칭 (반환: (char, score 0~1)).

    숫자 글리프는 **템플릿·관측 글리프를 원래 폭 그대로 둔 채 가로 ±1px·세로 ±1px 이동만
    시도해 가장 잘 겹치는 위치의 불일치율(XOR/면적)로 채점**한다.
    (예전처럼 관측 글리프를 템플릿 폭으로 압축(리샘플)하면, 화면 렌더링 반투명 가장자리 때문에
    1~2px 넓어진 '3'(12px)이 12px 템플릿인 '8'과 거의 동점이 되어 '3'→'8' 오독이 났다 —
    2026-12-30 실사용 1440p 스샷 `13`→`18`, `13.38`→`18.88` 사고. 원폭 정렬 비교로 분리한다.)
    """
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

    s_bits, s_on = _bits_from_sub(sub)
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
        t_bits = t.get("bits")
        if t_bits is None:
            t_bits, t_on = _bits_from_template(t["data"])
            t["bits"], t["bits_on"] = t_bits, t_on
        else:
            t_on = t["bits_on"]
        # 공통 캔버스: 양쪽 원폭 유지·가운데 정렬. 관측 글리프는 (가로 1px 여백, 세로 중앙).
        H = max(sh, th)
        W = max(sw, tw) + 2
        oy0 = (H - sh) // 2
        a_rows = [0] * H
        for y in range(sh):
            a_rows[oy0 + y] = s_bits[y] << 1
        dya = (0,) if sh == th else (0, -1, 1)
        area = float(H * W)
        best_mae = 2.0
        for dy in dya:
            oy = oy0 + dy
            if oy < 0 or oy + th > H:
                continue
            for dx in (-1, 0, 1):
                ox = 1 + dx
                if ox < 0:
                    continue
                overlap = 0
                for y in range(th):
                    tr = t_bits[y] << ox
                    if tr:
                        overlap += _popcount(a_rows[oy + y] & tr)
                mae = (s_on + t_on - 2 * overlap) / area
                if mae < best_mae:
                    best_mae = mae
        score = 1.0 - best_mae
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
            if hi <= lo:
                # 너무 좁은 덩어리는 분할 지점이 없다 — 그대로 매칭 (IndexError 방지)
                fixed.append((a, b, sub))
                continue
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
        prefix = m.group(1) or ("<" if left_txt.startswith("<") else (">" if left_txt.startswith(">") else ""))
        is_lt = prefix == "<"
        is_gt = prefix == ">"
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
            "is_gt": is_gt,
        }
        if is_lt:
            excluded.append(entry)
        else:
            rows.append(entry)

    return rows, excluded, debug


# ---------------------------------------------------------------------------
# 이중 표(체결 가능 거래 + 경쟁 거래) 인식 — Alt+1 [담기] 전용
# ---------------------------------------------------------------------------

def _find_dual_bands(bw: list[list[int]], w: int, h: int, min_h: int) -> list[tuple[int, int]]:
    """밝은 글씨 행(밴드)을 위→아래로 찾는다. 상단 헤더 건너뛰기 없음(팝업 전체 크롭)."""
    on = max(4, int(w * 0.018))
    off = max(2, int(w * 0.008))
    bands: list[tuple[int, int]] = []
    in_b = False
    start = 0
    for y in range(h - 2):
        s = sum(bw[y])
        if s >= on and not in_b:
            in_b = True
            start = y
        elif s < off and in_b:
            in_b = False
            if y - start >= min_h:
                bands.append((start, y))
    if in_b and h - start >= min_h:
        bands.append((start, h))
    return bands


def _merge_spans_to_clusters(spans: list[tuple[int, int]], gap: float) -> list[tuple[int, int]]:
    """글자 조각(열 span)들을 간격 gap 이하이면 묶는다 — 비율 칸 / 재고 칸 두 덩어리로 나뉜다."""
    clusters: list[tuple[int, int]] = []
    for a, b in spans:
        if clusters and a - clusters[-1][1] <= gap:
            clusters[-1] = (clusters[-1][0], b)
        else:
            clusters.append((a, b))
    return clusters


def _decode_dual_band(band: list[list[int]], w: int, band_h: int, y_mid: float, glyphs: dict,
                      gap: float) -> tuple[dict | None, list[tuple], tuple | None]:
    """행 밴드 1개 → (행 dict 또는 None, 디버그 클러스터 목록, 사용한 열 구간).

    밴드 안의 열 span 을 gap 으로 묶어 클러스터로 나눈 뒤, ':' 를 포함해 RATIO_RE 에 맞는
    클러스터를 비율 칸으로, 그 오른쪽 첫 클러스터를 재고 칸으로 읽는다(재고는 숫자·쉼표 전용
    글리프 집합으로 다시 읽어 '1'/'<' 오독을 막는다). 팝업 밖 배경 숫자(예: 뒤에 보이는 주문
    수량)는 별도 클러스터로 떨어져 있어 무시된다.

    세 번째 반환값은 이 행이 실제로 쓴 클러스터의 열 구간 (비율 c0, c1, 재고 s0, s1) —
    표 내용 열 범위(테이블 창)를 재는 데 쓴다. 재고 클러스터가 없으면 s0/s1 은 None.
    """
    cols = [1 if any(band[y][x] for y in range(band_h)) else 0 for x in range(w)]
    spans: list[tuple[int, int]] = []
    in_c = False
    a = 0
    for x in range(w):
        if cols[x] and not in_c:
            in_c = True
            a = x
        elif not cols[x] and in_c:
            in_c = False
            spans.append((a, x))
    if in_c:
        spans.append((a, w))
    clusters = _merge_spans_to_clusters(spans, gap)
    debug: list[tuple] = []
    decoded: list[tuple[int, int, str, float, str, float]] = []
    for c0, c1 in clusters:
        try:
            left_txt, left_sc = _decode_side(band, c0, c1, glyphs, DUAL_LEFT_CHARS)
        except Exception:
            left_txt, left_sc = "", 0.0
        try:
            right_txt, right_sc = _decode_side(band, c0, c1, glyphs, DUAL_RIGHT_CHARS)
        except Exception:
            right_txt, right_sc = "", 0.0
        decoded.append((c0, c1, left_txt, left_sc, right_txt, right_sc))
        debug.append((c0, c1, left_txt, round(left_sc, 2), right_txt, round(right_sc, 2)))

    for i, (c0, c1, left_txt, left_sc, _rt, _rs) in enumerate(decoded):
        m = RATIO_RE.search(left_txt)
        if not m or ":" not in left_txt:
            continue
        prefix = m.group(1) or ("<" if left_txt.startswith("<") else (">" if left_txt.startswith(">") else ""))
        left_s, right_s = m.group(2), m.group(3)
        try:
            left_f, right_f = float(left_s), float(right_s)
            if left_f <= 0 or right_f <= 0:
                continue
        except ValueError:
            continue
        stock = None
        stock_txt = ""
        right_sc = 0.0
        s0 = s1 = None
        if i + 1 < len(decoded):
            s0, s1, _lt, _ls, stock_txt, right_sc = decoded[i + 1]
            digits = re.sub(r"\D", "", stock_txt)
            stock = int(digits) if digits else None
        frac = Fraction(left_s) / Fraction(right_s)
        entry = {
            "y": y_mid,
            "raw": f"{left_txt} {stock_txt}".strip(),
            "ratio": f"{left_s}:{right_s}",
            "prefix": prefix,
            "left": left_f,
            "right": right_f,
            "per_item": right_f / left_f,
            "fraction": f"{frac.numerator}:{frac.denominator}",
            "stock_units": stock,
            "is_lt": prefix == "<",
            "is_gt": prefix == ">",
            "left_score": round(left_sc, 3),
            "right_score": round(right_sc, 3),
        }
        return entry, debug, (c0, c1, s0, s1)
    return None, debug, None


def _parse_dual_at(img: Image.Image, threshold: int, *, gap: float, min_h: int,
                   glyphs: dict, x_range: tuple[int, int] | None = None
                   ) -> tuple[list[dict], list[dict]]:
    """한 임계값으로 크롭 전체를 읽어 (행들, 디버그) 반환.

    x_range=(x0, x1) 를 주면 **그 열 구간 안에서만** 밝기 합을 세어 행 밴드를 찾는다 —
    팝업 밖 게임 화면의 다른 글자(주문 수량 숫자 등)가 행 간격을 메워 두 행을 한 밴드로
    합치거나(→ 첫 행·마지막 행 소실) 가짜 행을 만드는 것을 막는다.
    """
    w, h, bw = _img_to_bw(img, threshold)
    x0, x1 = x_range if x_range is not None else (0, w)
    x0 = max(0, min(w, x0))
    x1 = max(x0, min(w, x1))
    win_w = x1 - x0
    if win_w <= 0:
        return [], []
    win = [row[x0:x1] for row in bw]
    rows: list[dict] = []
    debug: list[dict] = []
    for by0, by1 in _find_dual_bands(win, win_w, h, min_h):
        band = win[by0:by1]
        row, clusters, used = _decode_dual_band(band, win_w, by1 - by0, (by0 + by1) / 2.0, glyphs, gap)
        debug.append({"y": (by0, by1), "clusters": clusters, "row": row})
        if row is not None:
            rows.append(row)
            if used is not None:
                debug[-1]["used"] = (used[0] + x0, used[1] + x0,
                                     None if used[2] is None else used[2] + x0,
                                     None if used[3] is None else used[3] + x0)
    return rows, debug


def _table_x_window(debug: list[dict], w: int, pad_left: int, pad_right: int) -> tuple[int, int] | None:
    """행 밴드 디버그에서 표 내용(비율·재고 클러스터)의 열 구간을 재어 창을 만든다.

    왼쪽에는 `<`/`>` 접두 글리프 자리(글리프 높이의 약 1.15배)를 더 주고, 오른쪽은 재고 끝
    에서 조금만 넓힌다 — 게임 배경 숫자(팝업 밖)는 들어오지 않고 접두 글리프는 들어온다.
    읽은 행이 하나도 없으면 None(창 없이 전체 폭으로 시도).
    """
    xs0: list[int] = []
    xs1: list[int] = []
    for d in debug:
        used = d.get("used")
        if not used or d.get("row") is None:
            continue
        xs0.append(used[0])
        xs1.append(used[3] if used[3] is not None else used[1])
    if not xs0:
        return None
    x0 = max(0, min(xs0) - pad_left)
    x1 = min(w, max(xs1) + pad_right)
    return (x0, x1) if x1 - x0 > 0 else None


def split_dual_tables(rows: list[dict], *, gap_factor: float = DUAL_TABLE_GAP_FACTOR) -> tuple[list[dict], list[dict]]:
    """y 순서로 정렬된 행들을 위 표(체결 가능 거래) / 아래 표(경쟁 거래)로 나눈다.

    두 표 사이에는 '경쟁 거래' 제목 + '비율/재고' 헤더가 있어 행 간격이 크게 벌어진다.
    가장 큰 세로 간격이 나머지 간격 중앙값의 gap_factor 배를 넘으면 그 자리를 표 경계로 본다.
    (경계가 없으면 모두 위 표로 보고 아래 표는 빈 목록 — 단일 표 팝업·아래 표 판독 실패.)
    """
    if len(rows) < 2:
        return list(rows), []
    ys = sorted(float(r.get("y", 0.0)) for r in rows)
    steps = [ys[i + 1] - ys[i] for i in range(len(ys) - 1)]
    k = max(range(len(steps)), key=lambda i: steps[i])
    rest = [s for i, s in enumerate(steps) if i != k]
    if not rest:
        return list(rows), []
    rest_sorted = sorted(rest)
    med = rest_sorted[len(rest_sorted) // 2]
    if steps[k] > med * gap_factor:
        cut_y = (ys[k] + ys[k + 1]) / 2.0
        upper = [r for r in rows if float(r.get("y", 0.0)) < cut_y]
        lower = [r for r in rows if float(r.get("y", 0.0)) >= cut_y]
        return upper, lower
    return list(rows), []


def _estimate_row_pitch(img: Image.Image) -> float | None:
    """원본 해상도 그대로 행 밴드를 잡아 이웃 행 밴드 시작점 간격(행 피치, px)의 중앙값을 잰다.

    스크린샷마다 캡처가 기준 크롭(256폭 = 1440p 원본 픽셀)보다 줄거나 늘어나 있을 수 있다 —
    (예: 2048x1152 스샷 크롭은 204폭 = 기준의 0.8배, 사용자 캡처는 315폭에 글자 17px 그대로).
    폭이 아니라 **실제 행 간격**을 기준(DUAL_REF_PITCH)과 비교해야 배율이 맞는다.
    """
    w, h = img.size
    if w <= 0 or h <= 0:
        return None
    diffs: list[int] = []
    min_h = max(4, int(h * 0.012))
    for thr in (120, 135, 150):
        _, _, bw = _img_to_bw(img, thr)
        bands = _find_dual_bands(bw, w, h, min_h)
        for (a0, _b0), (a1, _b1) in zip(bands, bands[1:]):
            d = a1 - a0
            if d > 0:
                diffs.append(d)
    if len(diffs) < 2:
        return None
    diffs.sort()
    med = diffs[len(diffs) // 2]
    kept = [d for d in diffs if 0.6 * med <= d <= 1.5 * med]
    if not kept:
        return None
    return sum(kept) / len(kept)


def parse_dual_popup_image(png_bytes: bytes,
                           thresholds: tuple[int, ...] = DUAL_THRESHOLDS,
                           gap_ratio: float = DUAL_GAP_RATIO) -> dict:
    """팝업 전체(체결 가능 거래 + 경쟁 거래 위아래 두 표) PNG → 두 표의 모든 행.

    **스케일**: 폭이 아니라 원본 이미지에서 잰 행 피치(DUAL_REF_PITCH=30.8px 기준)로 배율을 정해
    기준 크기(글자 높이 17px·행 간격 30.8px)로 맞춘다. 1440p 원본 픽셀 캡처(폭 256이든 315든)는
    배율≈1 → 무변환, 2048x1152 스샷 크롭(204폭)은 1.26배 확대.
    (예전엔 무조건 폭을 256으로 정규화해서, 1440p 원본 픽셀인 315폭 사용자 캡처가 0.81배로
    줄어 글자가 뭉개지고 `12.50:1`·`13.40:1` 행이 합쳐지며 `3`→`8` 오독이 났다.)
    **열 창**: 먼저 전체 폭으로 한 번 읽어 표 내용(비율·재고 클러스터)의 열 범위를 재고, 그 안에서만
    행 밴드를 잡는다 — 팝업 밖 게임 화면 글자가 행 간격을 메워 밴드를 합치거나 가짜 행을 만들지 않게.
    **임계값**: thresholds 각각으로 읽어 (비율+재고) 일치점수 합이 가장 큰 결과를 채택한다.

    반환: {
      'feasible':  [행...]   # 위 표 — 체결 가능 거래,
      'competing': [행...]   # 아래 표 — 경쟁 거래 (안 보이면 []),
      'rows':      feasible + competing (y 순),
      'threshold': 채택된 임계값, 'score': 총 점수,
      'attempts':  [(threshold, score, 행 수)...], 'debug': [...],
    }
    행 스키마: y, raw, ratio('1:10'), prefix(''|'<'|'>'), left, right, per_item, fraction,
               stock_units(int|None), is_lt, is_gt, left_score, right_score.
    판독 실패 행은 넣지 않는다(추정 금지).
    """
    glyphs = load_glyphs()
    img = Image.open(io.BytesIO(png_bytes)).convert("L")
    w0, h0 = img.size
    if w0 <= 0 or h0 <= 0:
        return {"feasible": [], "competing": [], "rows": [], "threshold": None, "score": 0.0,
                "attempts": [], "debug": [], "scale": 1.0, "x_window": None}
    pitch = _estimate_row_pitch(img)
    scale = (DUAL_REF_PITCH / pitch) if pitch else 1.0
    if abs(scale - 1.0) > 0.03:
        img = img.resize((max(1, int(round(w0 * scale))), max(1, int(round(h0 * scale)))), Image.LANCZOS)
    w, h = img.size
    # 행 피치를 기준(30.8px)에 맞춘 뒤이므로 글자 높이도 기준값(17px) 그대로다 — 폭에 비례시키지 않는다.
    gh = DUAL_GLYPH_H
    gap = gh * gap_ratio
    min_h = max(6, int(gh * 0.55))

    # 1차: 전체 폭으로 한 번 읽어 표 내용의 열 범위를 잰다 → 그 창 안에서만 행 밴드를 잡는다.
    _prow, probe_debug = _parse_dual_at(img, DUAL_PROBE_THRESHOLD, gap=gap, min_h=min_h, glyphs=glyphs)
    pad_left = max(6, int(round(gh * 1.15)))     # `<`/`>` 접두 글리프 자리
    pad_right = max(4, int(round(gh * 0.35)))
    x_window = _table_x_window(probe_debug, w, pad_left, pad_right)

    best = None
    attempts: list[tuple] = []
    for thr in thresholds:
        rows, debug = _parse_dual_at(img, thr, gap=gap, min_h=min_h, glyphs=glyphs, x_range=x_window)
        total = sum(r["left_score"] + r["right_score"] for r in rows)
        attempts.append((thr, round(total, 3), len(rows)))
        if rows and (best is None or total > best[0]):
            best = (total, thr, rows, debug)
    if best is None:
        return {"feasible": [], "competing": [], "rows": [], "threshold": None, "score": 0.0,
                "attempts": attempts, "debug": [], "scale": round(scale, 4), "x_window": x_window}
    total, thr, rows, debug = best
    rows = sorted(rows, key=lambda r: r["y"])
    feasible, competing = split_dual_tables(rows)
    return {
        "feasible": feasible,
        "competing": competing,
        "rows": rows,
        "threshold": thr,
        "score": round(total, 3),
        "attempts": attempts,
        "debug": debug,
        "scale": round(scale, 4),
        "x_window": x_window,
    }
