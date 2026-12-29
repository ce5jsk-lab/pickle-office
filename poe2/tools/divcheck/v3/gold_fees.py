"""PoE2 1.0 화폐 거래소 고정 골드 수수료 표(`poe2/dicts/gold_fees.json`) 로더.

값의 의미: 거래소에서 '받는' 아이템 1개당 고정 골드 (지급 통화에는 붙지 않는다).
왕복(buy_cur → item → sell_cur) 골드 = 매수 획득 item 수량 × fee(item)
                                     + 매도 획득 sell_cur 수량 × fee(sell_cur).

표 파일이 없거나 해당 품목·화폐가 수록되어 있지 않으면 None 을 돌려주고,
호출부(engine / maker_calc / overlay)가 '미추정'으로 정직 표시한다.
화면·OCR·Tkinter 에 의존하지 않는 순수 로더다.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

# v3 → divcheck → tools → poe2 → poe2/dicts/gold_fees.json
GOLD_FEES_PATH = Path(__file__).resolve().parents[3] / "dicts" / "gold_fees.json"

# 뒤로 갈수록 우선순위가 높다 (한글명이 최우선 · 영문명 · 내부 ID fallback)
_SECTIONS = ("by_id", "by_en", "by_ko")

_LOAD_CACHE: dict[str, tuple[float, dict | None]] = {}
_INDEX_CACHE: dict[int, tuple[dict, dict[str, int]]] = {}


def _norm(name) -> str:
    return re.sub(r"\s+", "", str(name or "").strip()).casefold()


def load_gold_fees(path=None) -> dict | None:
    """gold_fees.json 로드 ({meta, by_id, by_en, by_ko}). 없거나 깨졌으면 None (예외 없음)."""
    p = Path(path) if path is not None else GOLD_FEES_PATH
    try:
        key = str(p.resolve())
        mtime = p.stat().st_mtime
    except OSError:
        return None
    hit = _LOAD_CACHE.get(key)
    if hit is not None and hit[0] == mtime:
        return hit[1]
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("by_id"), dict):
        return None
    _LOAD_CACHE[key] = (mtime, data)
    return data


def _fee_index(data: dict) -> dict[str, int]:
    """정규화된 이름/ID → 수수료 통합 색인 (by_id < by_en < by_ko 우선)."""
    cached = _INDEX_CACHE.get(id(data))
    if cached is not None and cached[0] is data:
        return cached[1]
    idx: dict[str, int] = {}
    for section in _SECTIONS:
        table = data.get(section)
        if not isinstance(table, dict):
            continue
        for name, fee in table.items():
            if isinstance(fee, bool) or not isinstance(fee, (int, float)):
                continue
            k = _norm(name)
            if k:
                idx[k] = int(fee)
    _INDEX_CACHE[id(data)] = (data, idx)
    return idx


def gold_fee(name, fees: dict | None = None, item_id: str = "") -> int | None:
    """받는 1개당 고정 골드. 한글명(by_ko) → 영문명(by_en) → 내부 ID(by_id) 순 조회.

    fees 를 생략하면 poe2/dicts/gold_fees.json 을 읽는다. 표에 없으면 None.
    """
    data = load_gold_fees() if fees is None else fees
    if not isinstance(data, dict) or not data:
        return None
    idx = _fee_index(data)
    for key in (name, item_id):
        k = _norm(key)
        if k and k in idx:
            return idx[k]
    return None


def resolve_fees_arg(gold_fees=None) -> dict | None:
    """evaluate / analyze_maker 인자 정리.

    - None  → poe2/dicts/gold_fees.json 자동 로드 (없으면 None)
    - dict  → 그대로 사용 ({} 는 수수료 연동 끔 — 파일 없음과 같은 fallback 검증용)
    - 그 외 → None
    """
    if gold_fees is None:
        return load_gold_fees()
    if isinstance(gold_fees, dict) and gold_fees:
        return gold_fees
    return None
