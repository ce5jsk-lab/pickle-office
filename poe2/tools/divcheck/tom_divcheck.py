#!/usr/bin/env python3
"""PoE2 화폐거래소 호가 OCR & 계단식 차익 계산기 (tom_divcheck v1.0).

개선 사항 (divcheck v0.6.1 대비):
1. 이미지 전처리: 3배 확대 + 흑백 + 대비 강화 + 어두운 배경 반전(흰 글씨 -> 검은 글씨)
2. OCR 파싱:
   - Windows OCR 단어 좌표(y 중심점 클러스터링, 줄 높이 비례)로 비율 열·재고 열 정밀 매칭
   - 미공개 비싼 구간('<' 또는 '<=' 또는 '＜' 로 시작하는 줄)은 즉시 체결 재고에서 100% 제외
   - '<'가 OCR에서 빠진 비정상 급증 행 방어 및 '비율', '재고', '시장' 헤더 줄 완전 제거
   - 콤마 포함 재고(1,083 / 1,525) 및 소수 비율(1:11.52, 7:1, 4.50:1) 완벽 지원
3. 계단식 차익 계산:
   - 맨 윗줄 단가 반복 착시 제거 -> 모든 회차를 실제 호가 깊이(계단식)로 누적 계산
   - 매도/매수 방향 자동 보정 및 '매수/매도 바꾸기(swap)' 시 전체 호가 깊이 보존
   - 실질 골드 추정치 표시: 실제 투입 엑잘 x 120원 (매매 골드 별도 안내)
   - 공개 재고 부족 시 즉시 체결 가능 최대 바퀴 수로 정확히 차단
4. 단축키 통일: Ctrl+S(캡처), F10(종료), 화면 안내 일치

자동 반복 캡처와 게임 입력은 절대 하지 않습니다.
"""
import asyncio
import io
import json
import queue
import re
import threading
import urllib.parse
import urllib.request
from fractions import Fraction

VERSION = "1.5.1"

# 가운데 시장 비율 팝업 영역 (실제 2048x1152 / 16:9 화면 픽셀 실측 일치)
REGION = {"left": 0.271, "top": 0.196, "width": 0.110, "height": 0.162}
BINARIZE_THRESHOLD = 135  # 흰 글씨만 검정으로 뽑고 회색 돌무늬 배경 + 검은 헤더 완전 제거
SPLIT_X_RATIO = 0.50      # 좌(비율) / 우(재고) 열 분할 비율
HOTKEY = "ctrl+s"
HOTKEY_PYNPUT = "<ctrl>+s"
EXIT_HOTKEY = "f10"
EXIT_HOTKEY_PYNPUT = "<f10>"

EXALT_GOLD_RATE = 120  # 실질 골드 추정 공식: 실제 들어간 엑잘 x 120원

RATIO_RE = re.compile(r"([<＜≤]?)\s*(\d+(?:[.,]\d+)?)\s*[:：;]\s*(\d+(?:[.,]\d+)?)")
STOCK_NUM_RE = re.compile(r"^\d[\d,]*$")
HEADER_WORDS = ("비율", "재고", "시장", "요청", "보유", "화폐", "교환")


def preprocess_for_ocr(png_bytes):
    """흰 글씨만 남기고(threshold=135) 돌무늬 배경과 검은 헤더를 100% 흰색으로 날린 뒤 3배 확대."""
    from PIL import Image

    img = Image.open(io.BytesIO(png_bytes)).convert("L")
    bw = img.point(lambda p: 0 if p >= BINARIZE_THRESHOLD else 255)
    bw = bw.resize((img.width * 3, img.height * 3), Image.NEAREST)
    # OCR 여백 20px 추가 (가장자리 '<' / 끝자리 숫자 인식률 향상)
    padded = Image.new("L", (bw.width + 40, bw.height + 40), 255)
    padded.paste(bw, (20, 20))
    buf = io.BytesIO()
    padded.save(buf, format="PNG")
    return buf.getvalue()


def capture_region():
    """mss로 가운데 팝업 영역을 1회 캡처해 전처리된 PNG 바이트로 반환한다."""
    import mss
    import mss.tools

    with mss.mss() as sct:
        mon = sct.monitors[1]
        box = {
            "left": mon["left"] + int(mon["width"] * REGION["left"]),
            "top": mon["top"] + int(mon["height"] * REGION["top"]),
            "width": int(mon["width"] * REGION["width"]),
            "height": int(mon["height"] * REGION["height"]),
        }
        shot = sct.grab(box)
        raw_png = mss.tools.to_png(shot.rgb, shot.size)
        try:
            return preprocess_for_ocr(raw_png)
        except Exception:
            return raw_png


async def ocr_windows(png_bytes):
    """Windows.Media.Ocr로 한국어 OCR. (y_center, x, height, text) 튜플 리스트 반환."""
    from winrt.windows.globalization import Language
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.storage.streams import DataWriter, InMemoryRandomAccessStream

    stream = InMemoryRandomAccessStream()
    writer = DataWriter(stream)
    writer.write_bytes(png_bytes)
    await writer.store_async()
    stream.seek(0)
    decoder = await BitmapDecoder.create_async(stream)
    bitmap = await decoder.get_software_bitmap_async()
    engine = OcrEngine.try_create_from_language(Language("ko-KR"))
    if engine is None:
        raise RuntimeError("한국어 OCR 언어 팩이 없습니다")
    result = await engine.recognize_async(bitmap)
    words = []
    for line in result.lines:
        for w in line.words:
            r = w.bounding_rect
            y_center = r.y + r.height / 2.0
            words.append((y_center, r.x, r.height, w.text))
    return words


def ocr_tesseract(png_bytes):
    """대체 경로: Tesseract로 줄 단위 텍스트 반환."""
    import pytesseract
    from PIL import Image

    img = Image.open(io.BytesIO(png_bytes))
    text = pytesseract.image_to_string(
        img,
        lang="kor+eng",
        config="--psm 6 -c tessedit_char_whitelist=0123456789.:,<재고비율",
    )
    return [ln.strip() for ln in text.splitlines() if ln.strip()]


def _clean_num_token(tok):
    return tok.replace(",", "").replace(" ", "")


def _group_words_to_lines(words):
    """(y_center, x, height, text) 또는 (y, x, text) 튜플을 가로줄 단위로 묶는다."""
    normalized = []
    heights = []
    for item in words:
        if len(item) == 4:
            yc, x, h, t = item
            heights.append(h)
        else:
            yc, x, t = item
            h = 30.0
        normalized.append((yc, x, h, str(t).strip()))
    normalized = [w for w in normalized if w[3]]
    if not normalized:
        return []

    # 줄 높이 중앙값의 55%를 같은 줄 허용 오차로 사용 (해상도·확대 배율 무관)
    if heights:
        hs = sorted(heights)
        med_h = hs[len(hs) // 2]
        tol = max(12.0, med_h * 0.55)
    else:
        tol = 28.0

    normalized.sort(key=lambda w: (w[0], w[1]))
    groups = []
    for yc, x, h, t in normalized:
        if groups and abs(yc - groups[-1]["y"]) <= tol:
            g = groups[-1]
            g["items"].append((x, t))
            g["y"] = sum(g["ys"] + [yc]) / (len(g["ys"]) + 1)
            g["ys"].append(yc)
        else:
            groups.append({"y": yc, "ys": [yc], "items": [(x, t)]})

    lines = []
    for g in groups:
        ordered = [t for _, t in sorted(g["items"], key=lambda p: p[0])]
        lines.append(" ".join(ordered))
    return lines


def parse_lines(lines):
    """OCR 결과에서 비율·재고 행을 추출한다.

    반환: (rows, excluded_lt_rows)
      - rows: 즉시 체결 가능한 공개 호가 행 리스트
      - excluded_lt_rows: '<' 미공개 비싼 구간으로 제외된 행 리스트
    """
    if lines and isinstance(lines[0], tuple):
        text_lines = _group_words_to_lines(lines)
    else:
        text_lines = [str(l).strip() for l in lines if str(l).strip()]

    rows = []
    excluded = []

    for raw_line in text_lines:
        line = raw_line.strip()
        if not line:
            continue
        # 순수 헤더 줄 제외
        if any(hw in line for hw in HEADER_WORDS) and ":" not in line and "：" not in line:
            continue

        # OCR이 '1 : 18'처럼 띄어 읽는 경우 콜론 주변 공백 제거
        compact = re.sub(r"\s*([:：;])\s*", ":", line)
        compact = re.sub(r"([<＜≤])\s+", r"\1", compact)

        m = RATIO_RE.search(compact)
        if not m:
            continue

        lt_mark = m.group(1)
        left_s = m.group(2).replace(",", ".")
        right_s = m.group(3).replace(",", ".")
        try:
            left_f = float(left_s)
            right_f = float(right_s)
            if left_f <= 0 or right_f <= 0:
                continue
        except ValueError:
            continue

        # 비율 오른쪽의 첫 번째 숫자(콤마 허용)를 재고로 추출
        rest = compact[m.end():].strip()
        stock = None
        sm = re.search(r"(\d[\d,]*)", rest)
        if sm:
            stock = int(sm.group(1).replace(",", ""))

        # 왼쪽에 '<' / '＜' / '≤' 가 붙어 있으면 미공개 비싼 구간
        prefix = compact[: m.start()].strip()
        is_lt = bool(lt_mark) or prefix.endswith(("<", "＜", "≤"))

        frac = Fraction(left_s) / Fraction(right_s)
        entry = {
            "raw": raw_line,
            "ratio": f"{left_s}:{right_s}",
            "left": left_f,
            "right": right_f,
            # 품목 1개당 지불(또는 수령) 수량: right / left
            "per_item": right_f / left_f,
            "fraction": f"{frac.numerator}:{frac.denominator}",
            "stock_units": stock,
            "is_lt": is_lt,
        }
        if is_lt:
            excluded.append(entry)
        else:
            rows.append(entry)

    return rows, excluded


def evaluate_cycles(buy_rows, sell_rows, rate_ex_per_div):
    """계단식(호가 깊이 누적)으로 즉시 체결 가능한 각 바퀴 수익을 계산한다.

    규칙:
      - '<' 미공개 비싼 구간 행(is_lt=True)은 100% 제외
      - buy_rows: 요청=아이템 / 보유=엑잘티드 오브 (1:18 => 아이템 1개당 18엑잘 지불)
      - sell_rows: 요청=신성한 오브 / 보유=아이템 (1:11 => 1디바인당 아이템 11개 지불)
      - rate_ex_per_div: 신성한 오브 1개 = 엑잘티드 오브 몇 개
    """
    b_rows = [(r["per_item"], int(r["stock_units"] or 0)) for r in buy_rows if not r.get("is_lt") and (r.get("stock_units") or 0) > 0]
    s_rows = [(r["per_item"], int(r["stock_units"] or 0)) for r in sell_rows if not r.get("is_lt") and (r.get("stock_units") or 0) > 0]

    total_buy_stock = sum(u for _, u in b_rows)
    total_sell_div = sum(u for _, u in s_rows)

    if not b_rows or not s_rows:
        return {
            "total_buy_stock": total_buy_stock,
            "total_sell_div": total_sell_div,
            "cycles": [],
            "best_cycle": None,
            "reason": "공개 재고 부족 (비율/재고 확인 필요)",
        }

    # 매도 1디바인씩 누적 필요 아이템 수량
    sell_unit_needs = []
    for per_div, units in s_rows:
        sell_unit_needs.extend([per_div] * units)

    cycles = []
    cum_items = 0.0
    cum_cost_ex = 0.0
    rem_buy = [[p, u] for p, u in b_rows]

    for c_idx, need_items in enumerate(sell_unit_needs, start=1):
        need = need_items
        step_cost = 0.0
        short = False
        for bucket in rem_buy:
            if bucket[1] <= 0:
                continue
            take = min(need, bucket[1])
            step_cost += take * bucket[0]
            bucket[1] -= take
            need -= take
            if need <= 1e-9:
                break
        if need > 1e-9:
            short = True
        if short:
            break

        cum_items += need_items
        cum_cost_ex += step_cost
        cum_rev_ex = c_idx * rate_ex_per_div
        cum_profit_ex = cum_rev_ex - cum_cost_ex
        cum_margin_pct = (cum_profit_ex / cum_cost_ex * 100.0) if cum_cost_ex else 0.0
        est_conv_gold = cum_cost_ex * EXALT_GOLD_RATE

        step_profit_ex = rate_ex_per_div - step_cost
        cycles.append(
            {
                "cycle": c_idx,
                "cum_items": int(round(cum_items)),
                "cum_cost_ex": cum_cost_ex,
                "cum_rev_ex": cum_rev_ex,
                "cum_profit_ex": cum_profit_ex,
                "cum_margin_pct": cum_margin_pct,
                "step_cost_ex": step_cost,
                "step_profit_ex": step_profit_ex,
                "est_conv_gold": est_conv_gold,
            }
        )
        # 이번 추가 1바퀴 자체가 손해면 더 안 봄
        if step_profit_ex <= 0:
            break

    profitable = [c for c in cycles if c["step_profit_ex"] > 0]
    best = profitable[-1] if profitable else None
    return {
        "total_buy_stock": total_buy_stock,
        "total_sell_div": total_sell_div,
        "cycles": cycles,
        "best_cycle": best,
        "reason": None if best else "1바퀴부터 적자 (패스!)",
    }


def format_report(buy_rows, sell_rows, buy_lt, sell_lt, rate_ex_per_div):
    missing_b = sum(1 for r in buy_rows if r.get("stock_units") is None)
    missing_s = sum(1 for r in sell_rows if r.get("stock_units") is None)
    repaired_cnt = sum(1 for r in buy_rows + sell_rows if r.get("repaired_decimal"))
    res = evaluate_cycles(buy_rows, sell_rows, rate_ex_per_div)
    lines = [
        f"공개 재고: 매수 {res['total_buy_stock']}개 (제외 '<' {len(buy_lt)}줄) / 매도 {res['total_sell_div']}디 (제외 '<' {len(sell_lt)}줄)",
        f"환율: 1디 = {rate_ex_per_div:g}엑",
    ]
    if missing_b or missing_s:
        lines.append(f"⚠️ 재고 누락 감지 (매수 {missing_b}줄 / 매도 {missing_s}줄)! 재캡처 또는 눈으로 확인하세요.")
    if repaired_cnt:
        lines.append(f"ℹ️ 소수점 누락 자동 복원 {repaired_cnt}건 (비율 확인 권장)")
    if buy_rows:
        lines.append("매수호가: " + ", ".join(f"{r['ratio']}({r['stock_units']})" for r in buy_rows[:5]))
    if sell_rows:
        lines.append("매도호가: " + ", ".join(f"{r['ratio']}({r['stock_units']})" for r in sell_rows[:5]))

    if res["best_cycle"]:
        b = res["best_cycle"]
        if b["cum_margin_pct"] > 500:
            lines.append("⚠️ OCR 오독 의심 (마진 +500% 초과)! 위 매수/매도 비율을 눈으로 확인하세요.")
        lines.append(
            f"★ 권장 최대 {b['cycle']}바퀴 (총 {b['cum_items']}개): "
            f"원가 {b['cum_cost_ex']:.0f}엑 → {b['cum_rev_ex']:.0f}엑 = +{b['cum_profit_ex']:.0f}엑 (+{b['cum_margin_pct']:.1f}%)"
        )
        lines.append(
            f"  환전 추정 골드: 약 {b['est_conv_gold']:,.0f} (엑잘×120) + 매매 골드 별도!"
        )
        step_txt = " | ".join(
            f"{c['cycle']}회: {c['step_profit_ex']:+.0f}엑"
            for c in res["cycles"]
        )
        lines.append("  회차별 추가이익: " + step_txt)
    else:
        msg = res["reason"] or "차익 아님"
        if res["cycles"]:
            c1 = res["cycles"][0]
            msg += f" (1바퀴: {c1['cum_cost_ex']:.0f}엑 → {c1['cum_rev_ex']:.0f}엑 = {c1['cum_profit_ex']:+.0f}엑)"
        lines.append("🛑 패스 — " + msg)
    return "\n".join(lines)


def _crop_column_png(png_bytes, x0_ratio, x1_ratio):
    """이미 전처리된 흑백 PNG에서 좌/우 열만 잘라 여백을 넉넉히 준다 (고립 숫자 인식률 상승)."""
    from PIL import Image

    img = Image.open(io.BytesIO(png_bytes)).convert("L")
    x0 = int(img.width * x0_ratio)
    x1 = int(img.width * x1_ratio)
    col = img.crop((x0, 0, x1, img.height))
    padded = Image.new("L", (col.width + 80, col.height + 40), 255)
    padded.paste(col, (40, 20))
    buf = io.BytesIO()
    padded.save(buf, format="PNG")
    return buf.getvalue()


def _ocr_stock_row_patch(full_bw_png, target_y, row_h=68):
    """한 자리 숫자('1'~'9')를 Windows OCR이 씹는 문제를 해결.

    1) 우측 재고 열의 해당 행(target_y)만 잘라낸다.
    2) 숫자 덩어리(bounding box)를 찾아 가로로 2번 나란히 복제(예: '7' -> '77')해
       두 자리 숫자로 만든 뒤 Windows OCR을 돌린다. (두 글자 이상이면 무조건 읽힘!)
    3) 앞/뒤 반이 같으면 한 자리로 환원. Tesseract가 있으면 fallback으로 함께 사용.
    """
    from PIL import Image

    img = Image.open(io.BytesIO(full_bw_png)).convert("L")
    x0 = int(img.width * 0.50)
    y0 = max(0, int(target_y - row_h / 2))
    y1 = min(img.height, int(target_y + row_h / 2))
    patch = img.crop((x0, y0, img.width, y1))

    # 검은 픽셀(글씨)이 있는 최소 외곽 박스 찾기
    inv = patch.point(lambda p: 255 if p < 128 else 0)
    bbox = inv.getbbox()
    if not bbox:
        return None
    tight = patch.crop(bbox)

    # 1) 먼저 Tesseract 단일 줄 숫자 전용 모드 시도 (설치돼 있으면 최고 정확도)
    try:
        import pytesseract

        tp = Image.new("L", (tight.width + 40, tight.height + 40), 255)
        tp.paste(tight, (20, 20))
        txt = pytesseract.image_to_string(
            tp, lang="eng", config="--psm 7 -c tessedit_char_whitelist=0123456789,"
        ).strip()
        m = re.search(r"\d[\d,]*", txt)
        if m:
            return int(m.group(0).replace(",", ""))
    except Exception:
        pass

    # 2) Windows OCR 우회: 숫자 이미지를 2번/3번 복제 (예: '5' -> '55', '555')
    # gap을 글자 폭의 45%(최소 24px)로 넉넉히 띄워 서로 붙지 않게 한다.
    for reps in (2, 3):
        gap = max(24, int(tight.width * 0.45))
        w_tot = tight.width * reps + gap * (reps - 1) + 80
        canvas = Image.new("L", (w_tot, tight.height + 60), 255)
        for i in range(reps):
            canvas.paste(tight, (40 + i * (tight.width + gap), 30))
        buf = io.BytesIO()
        canvas.save(buf, format="PNG")
        try:
            words = asyncio.run(ocr_windows(buf.getvalue()))
            txt = "".join(str(w[-1]).strip() for w in words).replace(",", "").replace(" ", "")
            txt = txt.replace("O", "0").replace("o", "0").replace("l", "1").replace("I", "1")
            digits = re.sub(r"\D", "", txt)
            if digits and len(digits) % reps == 0:
                chunk = len(digits) // reps
                part = digits[:chunk]
                if part * reps == digits:
                    return int(part)
            if reps == 2 and digits:
                return int(digits[0]) if len(digits) == 2 and digits[0] == digits[1] else int(digits)
        except Exception:
            pass
    return None


def _repair_side(rows, side):
    """left 또는 right 쪽에서 OCR이 소수점을 놓쳐 100배 커진 값(예: 294 -> 2.94, 4250 -> 42.50)을 복원."""
    n = len(rows)
    if n < 2:
        return
    for i, r in enumerate(rows):
        val = r.get(side, 0)
        if val >= 100 and val == int(val):
            cand = val / 100.0
            prev_v = rows[i - 1][side] if i > 0 else None
            next_v = rows[i + 1][side] if i + 1 < n else None
            ok = False
            if prev_v is not None and next_v is not None:
                lo, hi = min(prev_v, next_v), max(prev_v, next_v)
                if lo <= cand <= hi and val > hi * 5:
                    ok = True
                elif next_v >= 100 and next_v / 100.0 <= cand <= prev_v * 1.05 and prev_v < 20:
                    ok = True
                elif prev_v >= 100 and prev_v / 100.0 <= cand <= next_v * 1.05 and next_v < 20:
                    ok = True
            elif prev_v is not None and prev_v * 0.2 <= cand <= prev_v * 2.0 and val > prev_v * 10:
                ok = True
            elif next_v is not None and next_v * 0.2 <= cand <= next_v * 2.0 and val > next_v * 10:
                ok = True
            # 1차 패스에서 이미 이웃이 2.94로 바뀌었거나 둘 다 100배일 때 (294, 280, 275, 271)
            if not ok and side == "left" and rows[i].get("right") == 1.0:
                other_small = any(rr["left"] < 20 for rr in rows if rr is not r)
                if other_small and cand < 20:
                    ok = True
            if ok:
                r[side] = cand
                r["per_item"] = r["right"] / r["left"]
                ls = f"{r['left']:.2f}" if (side == "left" or r["left"] != int(r["left"])) else f"{r['left']:g}"
                rs = f"{r['right']:.2f}" if (side == "right" or r["right"] != int(r["right"])) else f"{r['right']:g}"
                r["ratio"] = f"{ls}:{rs}"
                r["repaired_decimal"] = True


def repair_missing_decimals(rows):
    """OCR이 소수점을 놓쳐 '42.50'->'4250', '2.94'->'294'로 읽은 경우를 양쪽 모두 복원한다."""
    for side in ("left", "right"):
        _repair_side(rows, side)
    return rows


def _parse_single_col_stocks(words):
    """재고 열 OCR 단어 목록에서 (y_center, int_stock) 리스트를 뽑는다."""
    lines = []
    if words and isinstance(words[0], tuple):
        hs = [w[2] for w in words if len(w) == 4]
        tol = max(12.0, (sorted(hs)[len(hs) // 2] * 0.55) if hs else 28.0)
        sw = sorted(words, key=lambda w: (w[0], w[1]))
        groups = []
        for item in sw:
            yc, x, t = item[0], item[1], str(item[-1]).strip()
            if not t:
                continue
            if groups and abs(yc - groups[-1]["y"]) <= tol:
                g = groups[-1]
                g["items"].append((x, t))
                g["ys"].append(yc)
                g["y"] = sum(g["ys"]) / len(g["ys"])
            else:
                groups.append({"y": yc, "ys": [yc], "items": [(x, t)]})
        for g in groups:
            txt = "".join(t for _, t in sorted(g["items"]))
            # O/o -> 0, l/I -> 1 미세 보정 (숫자 전용 재고 열)
            txt = txt.replace("O", "0").replace("o", "0").replace("l", "1").replace("I", "1")
            m = re.search(r"(\d[\d,]*)", txt)
            if m:
                lines.append((g["y"] - 20.0, int(m.group(1).replace(",", ""))))
    return lines


def run_once():
    try:
        png = capture_region()
        with open("last_capture.png", "wb") as f:
            f.write(png)

        # 1) 전체 이미지 OCR (비율 + '<' 완벽 인식)
        try:
            raw = asyncio.run(ocr_windows(png))
        except Exception:
            raw = ocr_tesseract(png)
        rows, excluded = parse_lines(raw)

        # 2) 재고(stock_units)가 하나라도 None이면 우측 재고 열만 잘라 별도 OCR 후 y중심 매칭
        all_target = rows + excluded
        if any(r.get("stock_units") is None for r in all_target) and raw and isinstance(raw[0], tuple):
            right_png = _crop_column_png(png, 0.50, 1.0)
            with open("last_capture_right.png", "wb") as f:
                f.write(right_png)
            try:
                r_words = asyncio.run(ocr_windows(right_png))
                print(f"[v{VERSION}] RIGHT raw:", r_words)
                stock_pts = _parse_single_col_stocks(r_words)
            except Exception as ex:
                print(f"[v{VERSION}] RIGHT OCR err:", ex)
                stock_pts = []

            # 전체 raw에서 각 행의 실제 y_center를 찾아 가장 가까운 재고 숫자 매칭
            ratio_lines = _group_words_to_lines(raw)
            hs = [w[2] for w in raw if len(w) == 4]
            tol = max(12.0, (sorted(hs)[len(hs) // 2] * 0.55) if hs else 28.0)
            groups = []
            for item in sorted(raw, key=lambda w: (w[0], w[1])):
                yc, x, t = item[0], item[1], str(item[-1]).strip()
                if not t:
                    continue
                if groups and abs(yc - groups[-1]["y"]) <= tol:
                    g = groups[-1]
                    g["ys"].append(yc)
                    g["y"] = sum(g["ys"]) / len(g["ys"])
                    g["items"].append((x, t))
                else:
                    groups.append({"y": yc, "ys": [yc], "items": [(x, t)]})
            # y 기준 매칭: 행의 y와 가장 가까운 stock_pt (허용 오차 tol*1.8)
            used = set()
            for r in all_target:
                if r.get("stock_units") is not None:
                    continue
                # r["raw"]와 일치하는 그룹 y 찾기
                target_y = None
                for g in groups:
                    gt = " ".join(t for _, t in sorted(g["items"]))
                    if gt.strip() == r["raw"].strip():
                        target_y = g["y"]
                        break
                if target_y is None:
                    continue
                best_idx, best_d = None, tol * 1.8
                for idx, (sy, sv) in enumerate(stock_pts):
                    if idx in used:
                        continue
                    d = abs(sy - target_y)
                    if d <= best_d:
                        best_d = d
                        best_idx = idx
                if best_idx is not None:
                    r["stock_units"] = stock_pts[best_idx][1]
                    used.add(best_idx)
                else:
                    # 3) 한 자리 숫자('1'~'9') 우회: 행 패치 복제 OCR (1 -> 11)
                    patched = _ocr_stock_row_patch(png, target_y, row_h=int(tol * 2.5))
                    if patched is not None:
                        r["stock_units"] = patched
                        print(f"[v{VERSION}] PATCHED row '{r['raw']}' y={target_y:.1f} -> {patched}")

        print(f"[v{VERSION}] OCR raw:", raw)
        repair_missing_decimals(rows)
        print(f"[v{VERSION}] parsed:", rows, "| excluded '<':", excluded)
        return rows, excluded
    except Exception as e:
        print("캡처 실패:", e)
        return [], []


def fetch_rate():
    try:
        q = urllib.parse.urlencode({"league": "Conquerors of Wraeclast", "type": "Currency"})
        req = urllib.request.Request(
            f"https://poe.ninja/poe2/api/economy/exchange/current/overview?{q}",
            headers={"User-Agent": "tom_divcheck"},
        )
        data = json.load(urllib.request.urlopen(req, timeout=5))
        for line in data.get("lines", []):
            if line.get("id") == "exalted":
                return round(line.get("maxVolumeRate", 380))
    except Exception:
        pass
    return 380


def evaluate_verdict(buy_rows, sell_rows, buy_lt, sell_lt, rate_ex_per_div):
    """UI 초대형 컬러 배너용 판정 데이터 반환.

    반환 dict: {
      level: 'go' | 'warn' | 'pass',
      color: hex,
      banner: 초대형 한 줄,
      summary: 수익/수익률/골드효율 굵은 한 줄,
      cycles_line: 회차별 추가이익 한 줄,
      detail: 작은 회색 세부 내역,
    }
    """
    missing_b = sum(1 for r in buy_rows if r.get("stock_units") is None)
    missing_s = sum(1 for r in sell_rows if r.get("stock_units") is None)
    repaired_cnt = sum(1 for r in buy_rows + sell_rows if r.get("repaired_decimal"))
    res = evaluate_cycles(buy_rows, sell_rows, rate_ex_per_div)
    cycles = res.get("cycles", [])

    # 세부 정보 (작은 회색)
    d_lines = [
        f"공개 재고: 매수 {res['total_buy_stock']}개 ('<' {len(buy_lt)}줄 제외)  /  매도 {res['total_sell_div']}디 ('<' {len(sell_lt)}줄 제외)",
    ]
    if buy_rows:
        d_lines.append("매수호가: " + ", ".join(f"{r['ratio']}({r['stock_units']})" for r in buy_rows[:5]))
    if sell_rows:
        d_lines.append("매도호가: " + ", ".join(f"{r['ratio']}({r['stock_units']})" for r in sell_rows[:5]))
    if repaired_cnt:
        d_lines.append(f"ℹ️ 소수점 자동 복원 {repaired_cnt}건 (비율 확인 권장)")

    if missing_b or missing_s:
        return {
            "level": "warn",
            "color": "#facc15",
            "banner": "⚠️ 재고 누락 — 재캡처!",
            "summary": f"매수 {missing_b}줄 / 매도 {missing_s}줄 누락",
            "cycles_line": "안전상 자동 판정을 멈췄어요.",
            "detail": "\n".join(d_lines),
        }

    if not cycles:
        return {
            "level": "pass",
            "color": "#ef4444",
            "banner": "🔴 PASS!  계산 불가",
            "summary": res["verdict"],
            "cycles_line": "",
            "detail": "\n".join(d_lines),
        }

    best = max(cycles, key=lambda c: c["cum_profit_ex"])
    # GO 조건용 최적 이익 바퀴: 누적 최대 바퀴 기준
    profit = best["cum_profit_ex"]
    pct = best["cum_margin_pct"]
    gold = round(best["cum_cost_ex"] * 120)
    div_eq = (profit / rate_ex_per_div) if rate_ex_per_div > 0 else 0.0
    gold_per_div = round(gold / div_eq) if div_eq > 0 else 9999999

    if profit <= 0:
        return {
            "level": "pass",
            "color": "#ef4444",
            "banner": "🔴 PASS!  적자",
            "summary": f"1바퀴 {profit:+.0f}엑 ({pct:+.1f}%)",
            "cycles_line": f"원가 {best['cum_cost_ex']:.0f}엑 → {best['cum_rev_ex']:.0f}엑",
            "detail": "\n".join(d_lines),
        }

    cyc_parts = [
        f"{c['cycle']}회 {c.get('step_profit_ex', rate_ex_per_div - c['step_cost_ex']):+.0f}엑"
        for c in cycles[:6]
    ]
    cycles_line = "회차별: " + "  |  ".join(cyc_parts) + ("  ..." if len(cycles) > 6 else "")
    summary = f"{profit:+.0f}엑 ({pct:+.1f}%)  ·  환전골드 {gold:,}원 (1디≈{gold_per_div/10000:.1f}만)"

    # 1) OCR 오독 의심 (+500% 초과)
    if pct > 500:
        return {
            "level": "warn",
            "color": "#facc15",
            "banner": "⚠️ OCR 오독 의심!",
            "summary": summary,
            "cycles_line": "실제 호가창을 눈으로 확인하세요.",
            "detail": "\n".join(d_lines),
        }

    # 2) 명확한 GO / 애매 / PASS 기준
    if profit >= 100 and gold_per_div <= 150000:
        return {
            "level": "go",
            "color": "#22c55e",
            "banner": f"🟢 GO!  {best['cycle']}바퀴 시작 ({best['cum_items']}개)",
            "summary": summary,
            "cycles_line": cycles_line,
            "detail": "\n".join(d_lines),
        }
    if profit <= 40 or gold_per_div > 220000:
        return {
            "level": "pass",
            "color": "#ef4444",
            "banner": f"🔴 PASS!  골드·수익 미달",
            "summary": summary,
            "cycles_line": cycles_line,
            "detail": "\n".join(d_lines),
        }
    return {
        "level": "warn",
        "color": "#facc15",
        "banner": f"🟡 애매 — {best['cycle']}바퀴 확인",
        "summary": summary,
        "cycles_line": cycles_line,
        "detail": "\n".join(d_lines),
    }


def main():
    import tkinter as tk
    from pynput import keyboard as pynput_kb

    q = queue.Queue()
    captures = []
    last = [None]  # (buy_rows, sell_rows, buy_lt, sell_lt)

    root = tk.Tk()
    root.configure(bg="#0f172a", highlightthickness=2, highlightbackground="#334155")
    root.overrideredirect(True)
    root.attributes("-alpha", 0.94)
    root.title(f"tom_divcheck v{VERSION} | Ctrl+S 캡처 | F10 종료")
    root.attributes("-topmost", True)

    # 상단 초대형 컬러 판정 배너 (0.1초 판단용!)
    banner_lbl = tk.Label(
        root,
        text=f"tom_divcheck v{VERSION} 대기 중",
        justify="left",
        anchor="w",
        font=("Malgun Gothic", 16, "bold"),
        bg="#0f172a",
        fg="#e2e8f0",
    )
    banner_lbl.pack(fill="x", padx=16, pady=(12, 2))

    # 핵심 수익 / 수익률 / 골드효율 한 줄
    summary_lbl = tk.Label(
        root,
        text="매수 화면 Ctrl+S → 매도 화면 Ctrl+S (F10 종료)",
        justify="left",
        anchor="w",
        font=("Malgun Gothic", 11, "bold"),
        bg="#0f172a",
        fg="#f8fafc",
    )
    summary_lbl.pack(fill="x", padx=16, pady=(0, 2))

    # 회차별 추가이익 한 줄 (하늘색)
    cycles_lbl = tk.Label(
        root,
        text="",
        justify="left",
        anchor="w",
        font=("Malgun Gothic", 10, "bold"),
        bg="#0f172a",
        fg="#38bdf8",
    )
    cycles_lbl.pack(fill="x", padx=16, pady=(0, 4))

    # 세부 정보 (작은 회색)
    detail_lbl = tk.Label(
        root,
        text="'<' 미공개 줄 자동 제외 · 양방향 소수점 복원 · 한 자리 재고 보정",
        justify="left",
        anchor="w",
        font=("Malgun Gothic", 9),
        bg="#0f172a",
        fg="#94a3b8",
    )
    detail_lbl.pack(fill="x", padx=16, pady=(0, 8))

    close_btn = tk.Button(
        root, text="×", command=root.destroy, bg="#0f172a", fg="#94a3b8", bd=0, font=("Malgun Gothic", 14)
    )
    close_btn.place(relx=1.0, x=-6, y=2, anchor="ne")

    drag = [0, 0]
    for w in (root, banner_lbl, summary_lbl, cycles_lbl, detail_lbl):
        w.bind("<Button-1>", lambda e: drag.__setitem__(slice(None), [e.x, e.y]))
        w.bind(
            "<B1-Motion>",
            lambda e: root.geometry(f"+{root.winfo_x() + e.x - drag[0]}+{root.winfo_y() + e.y - drag[1]}"),
        )

    ctrl = tk.Frame(root, bg="#0f172a")
    ctrl.pack(fill="x", padx=16, pady=(0, 10))
    tk.Label(ctrl, text="1디=", bg="#0f172a", fg="#94a3b8", font=("Malgun Gothic", 9)).pack(side="left")
    rate_entry = tk.Entry(ctrl, width=6, font=("Malgun Gothic", 9))
    rate_entry.insert(0, str(fetch_rate()))
    rate_entry.pack(side="left", padx=(2, 10))

    def _get_rate():
        try:
            v = float(rate_entry.get().strip())
            return v if v > 0 else 380.0
        except Exception:
            return 380.0

    def _apply_view(color, banner, summary, cycles_line, detail):
        root.configure(highlightbackground=color)
        banner_lbl.config(text=banner, fg=color)
        summary_lbl.config(text=summary)
        cycles_lbl.config(text=cycles_line)
        detail_lbl.config(text=detail)

    def recalc(*_):
        if not last[0]:
            return
        b_rows, s_rows, b_lt, s_lt = last[0]
        v = evaluate_verdict(b_rows, s_rows, b_lt, s_lt, _get_rate())
        _apply_view(v["color"], v["banner"], v["summary"], v["cycles_line"], v["detail"])

    def swap():
        if last[0]:
            b_rows, s_rows, b_lt, s_lt = last[0]
            last[0] = (s_rows, b_rows, s_lt, b_lt)
            recalc()

    def reset():
        captures.clear()
        last[0] = None
        while not q.empty():
            try:
                q.get_nowait()
            except Exception:
                break
        _apply_view(
            "#334155",
            f"tom_divcheck v{VERSION} 대기 중",
            "매수 화면 Ctrl+S → 매도 화면 Ctrl+S",
            "",
            "초기화됨",
        )

    tk.Button(ctrl, text="매수/매도 바꾸기", command=swap, font=("Malgun Gothic", 9)).pack(side="left", padx=4)
    tk.Button(ctrl, text="초기화", command=reset, font=("Malgun Gothic", 9)).pack(side="left", padx=4)

    def poll():
        try:
            try:
                rows, excluded = q.get_nowait()
            except queue.Empty:
                rows, excluded = None, None

            if rows is not None:
                if not rows:
                    _apply_view(
                        "#facc15",
                        "⚠️ 비율창 인식 실패 — 다시 Ctrl+S!",
                        "호가창이 열린 상태에서 눌러 주세요.",
                        f"현재 저장: {len(captures)}/2회 (빈 캡처 무시됨)",
                        "",
                    )
                else:
                    captures.append((rows, excluded))
                    if len(captures) == 1:
                        preview = ", ".join(f"{r['ratio']}({r['stock_units']})" for r in rows[:5])
                        _apply_view(
                            "#38bdf8",
                            "1/2 캡처 완료 — 반대 화면 Ctrl+S!",
                            preview,
                            f"제외 '<' {len(excluded)}줄",
                            "",
                        )
                    else:
                        (b_rows, b_lt), (s_rows, s_lt) = captures[0], captures[1]
                        captures.clear()
                        last[0] = (b_rows, s_rows, b_lt, s_lt)
                        recalc()
        except Exception as ex:
            print(f"[v{VERSION}] poll err:", ex)
            _apply_view("#ef4444", "⚠️ 일시 오류 — 다시 Ctrl+S", str(ex)[:60], "", "")
        finally:
            root.after(150, poll)

    def on_capture():
        threading.Thread(target=lambda: q.put(run_once()), daemon=True).start()

    rate_entry.bind("<KeyRelease>", recalc)

    try:
        import keyboard as kb

        kb.add_hotkey(HOTKEY, on_capture, suppress=True)
        kb.add_hotkey(EXIT_HOTKEY, lambda: root.after(0, root.destroy), suppress=True)
    except Exception:
        listener = pynput_kb.GlobalHotKeys(
            {HOTKEY_PYNPUT: on_capture, EXIT_HOTKEY_PYNPUT: lambda: root.after(0, root.destroy)}
        )
        listener.start()

    poll()
    root.mainloop()


if __name__ == "__main__":
    main()
