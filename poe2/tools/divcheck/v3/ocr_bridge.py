"""v3 OCR & 환율 브리지: tom_divcheck.py v2.0.1의 검증된 OCR 로직을 재사용하고
요청/보유 품목명 OCR 및 실시간 환율 조회(실패 시 조용한 폴백 없이 None 반환)를 붙인다.
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import sys
import time
import urllib.request
from typing import Callable

# 상위 폴더의 검증된 tom_divcheck.py v2.0.1 재사용
_PARENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

import tom_divcheck as td  # noqa: E402
from engine import CaptureMeta, Row  # noqa: E402

# 2048x1144 인게임 화폐 교환소 실측 비율 (아이콘·테두리 제외 순수 텍스트만)
# 2048x1144 인게임 화폐 교환소 실측 비율 (2줄 줄바꿈 긴 이름 '산산이 조각난 트리스켈리온'까지 커버!)
REQ_NAME_REGION = {"left": 0.160, "top": 0.212, "width": 0.130, "height": 0.052}
OFF_NAME_REGION = {"left": 0.422, "top": 0.212, "width": 0.115, "height": 0.052}

DIVINE_ID = "Metadata/Items/Currency/CurrencyModValues"
EXALT_ID = "Metadata/Items/Currency/CurrencyAddModToRare"
LEAGUE = "Conquerors of Wraeclast"


def _grab_box_png(sct, mon: dict, region: dict) -> bytes:
    import mss.tools

    box = {
        "left": mon["left"] + int(mon["width"] * region["left"]),
        "top": mon["top"] + int(mon["height"] * region["top"]),
        "width": int(mon["width"] * region["width"]),
        "height": int(mon["height"] * region["height"]),
    }
    shot = sct.grab(box)
    return mss.tools.to_png(shot.rgb, shot.size)


def _preprocess_name(raw_png: bytes) -> bytes:
    """검은 배경 순백 한글 이름 전용 이진화(threshold=135) + 3배 확대 + 여백."""
    from PIL import Image

    img = Image.open(io.BytesIO(raw_png)).convert("L")
    bw = img.point(lambda p: 0 if p >= 135 else 255)
    bw = bw.resize((img.width * 4, img.height * 4), Image.NEAREST)
    padded = Image.new("L", (bw.width + 40, bw.height + 40), 255)
    padded.paste(bw, (20, 20))
    buf = io.BytesIO()
    padded.save(buf, format="PNG")
    return buf.getvalue()


def _ocr_name_sync(raw_png: bytes) -> str:
    """Windows 한국어 OCR로 요청/보유 아이템 이름 1줄을 읽는다."""
    pre = _preprocess_name(raw_png)
    words = asyncio.run(td.ocr_windows(pre))
    words.sort(key=lambda w: w[1])
    text = " ".join(w[3].strip() for w in words if w[3].strip())
    # 한글·영문·숫자·공백만 남김 (아이콘 테두리에서 튀어나온 한자 노이즈 제거)
    text = "".join(
        ch for ch in text
        if ("\uac00" <= ch <= "\ud7a3") or (ch.isascii() and (ch.isalnum() or ch == " "))
    ).strip()
    cleaned = " ".join(text.split())
    # 핵심 화폐명 정규화 (OCR 1글자 오독 방어: '늬성한오브' -> '신성한 오브')
    from difflib import SequenceMatcher
    compact = cleaned.replace(" ", "")
    for canon in ("엑잘티드 오브", "신성한 오브", "카오스 오브"):
        c_compact = canon.replace(" ", "")
        if canon in cleaned or c_compact in compact or SequenceMatcher(None, compact, c_compact).ratio() >= 0.65:
            return canon
    return cleaned


def _to_engine_rows(parsed_rows: list[dict], lt_rows: list[dict]) -> list[Row]:
    """tom_divcheck 파싱 결과(dict)를 engine.Row 리스트로 변환."""
    out: list[Row] = []
    for r in parsed_rows:
        out.append(Row(
            left=float(r["left"]),
            right=float(r["right"]),
            stock=r.get("stock_units"),
            is_lt=bool(r.get("is_lt", False)),
            repaired=bool(r.get("repaired_decimal") or r.get("patched_stock")),
            repair_kind=r.get("repair_kind") or ("소수점 복원" if r.get("repaired_decimal") else ("재고 보정" if r.get("patched_stock") else "")),
        ))
    for r in lt_rows:
        out.append(Row(
            left=float(r.get("left", 1.0)),
            right=float(r.get("right", 0.0)),
            stock=r.get("stock_units"),
            is_lt=True,
        ))
    return out


def capture_once(save_png_fn: Callable[[bytes], None] | None = None) -> tuple[list[Row], CaptureMeta, dict]:
    """단축키 1회 → 팝업 비율/재고 + 요청/보유 아이템명 1회 캡처.

    반환: (rows, CaptureMeta, debug_info)
    자동 반복 캡처 없음.
    """
    import mss

    now = time.time()
    with mss.mss() as sct:
        mon = sct.monitors[1]
        raw_popup = _grab_box_png(sct, mon, td.REGION)
        raw_req = _grab_box_png(sct, mon, REQ_NAME_REGION)
        raw_off = _grab_box_png(sct, mon, OFF_NAME_REGION)

    if save_png_fn is not None:
        save_png_fn(raw_popup)

    # 검증된 tom_divcheck.py v2.0.1의 run_once() 그대로 재사용 (2-tuple 반환)
    # (threshold=135 이진화, 3배 확대, 1자리 복제 OCR, 좌우 소수점 복원, '<' 제외)
    parsed, lt_rows = td.run_once()

    req_name = ""
    off_name = ""
    try:
        req_name = _ocr_name_sync(raw_req)
    except Exception:
        pass
    try:
        off_name = _ocr_name_sync(raw_off)
    except Exception:
        pass

    rows = _to_engine_rows(parsed, lt_rows)
    meta = CaptureMeta(request_item=req_name, hold_item=off_name, captured_at=now)
    info = {
        "req_name": req_name,
        "off_name": off_name,
        "parsed_count": len(parsed),
        "lt_count": len(lt_rows),
    }
    return rows, meta, info


def fetch_ex_per_div(timeout: float = 6.0) -> tuple[float | None, str]:
    """GGG 공식 직전 정각 다이제스트에서 1신성한 오브 = 몇 엑잘티드 오브인지 조회.
    실패 시 조용한 폴백 없이 (None, 사유) 반환!
    """
    hour = (int(time.time()) // 3600 - 1) * 3600
    url = f"https://web.poecdn.com/api/currency-exchange/poe2/{hour}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "poe2-fx-overlay-v3/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read(15_000_000))
        for m in data.get("markets", []):
            mp = m.get("market_pair")
            if m.get("league") == LEAGUE and isinstance(mp, list) and set(mp) == {DIVINE_ID, EXALT_ID}:
                vt = m.get("volume_traded") or {}
                d = vt.get(DIVINE_ID, 0)
                e = vt.get(EXALT_ID, 0)
                if d > 0 and e > 0:
                    return round(e / d, 1), f"{hour} API 기준"
        return None, "리그 환율 항목 없음"
    except Exception as err:
        return None, f"환율 조회 실패: {type(err).__name__}"
