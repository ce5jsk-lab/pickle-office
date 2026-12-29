"""PoE2 화폐거래소 환차익 엔진.

톰 tom_divcheck v2.0.1의 운용 규칙을 화면과 분리해 다시 구현한 모듈이다.
- 퍼센트 수수료 없음. 골드는 `poe2/dicts/gold_fees.json`(받는 1개당 고정 골드)이 있으면
  매수 획득 item 수량 × fee(item) + 매도 획득 sell_cur 수량 × fee(sell_cur).
  표에 없는 품목/화폐면 기존 규칙 폴백: 매매 골드(고정) + 투입 엑잘 x 120 (매수 보유가 엑잘티드일 때), 그 밖은 미추정.
- A → X → B 전 화폐 판별: 매수 보유 화폐 A · 매도 요청 화폐 B가
  엑잘티드/카오스/신성한 오브와 고액 준기축(상위·완벽한 엑잘티드/카오스 오브)이면
  어떤 조합이든 판정한다 (같은 화폐 왕복 포함 · 직접 시장 환율이 있을 때만, 교차 추론 없음).
- '<' 미공개 구간 제외, 계단식 호가 소비, 정수 아이템 체결(올림).
- 품목명·방향 불일치, 오래된 캡처, 환율 조회 실패는 판정을 막거나 경고한다.
- 재고 단위 해석은 실측 확정 전까지 설정으로 분리한다.
"""
from __future__ import annotations

import math
import re
import time
from dataclasses import dataclass, field

from gold_fees import gold_fee, resolve_fees_arg

EXALTED_NAME = "엑잘티드 오브"
CHAOS_NAME = "카오스 오브"
DIVINE_NAME = "신성한 오브"
GREATER_EXALTED_NAME = "상위 엑잘티드 오브"
GREATER_CHAOS_NAME = "상위 카오스 오브"
PERFECT_EXALTED_NAME = "완벽한 엑잘티드 오브"
PERFECT_CHAOS_NAME = "완벽한 카오스 오브"
SUPPORTED_CURRENCIES = (
    EXALTED_NAME, CHAOS_NAME, DIVINE_NAME,
    GREATER_EXALTED_NAME, GREATER_CHAOS_NAME,
    PERFECT_EXALTED_NAME, PERFECT_CHAOS_NAME,
)
CURRENCY_UNITS = {
    EXALTED_NAME: "엑", CHAOS_NAME: "카", DIVINE_NAME: "디",
    GREATER_EXALTED_NAME: "상엑", GREATER_CHAOS_NAME: "상카",
    PERFECT_EXALTED_NAME: "완엑", PERFECT_CHAOS_NAME: "완카",
}
# 고액 준기축(상위/완벽한 등급) — A/B에 끼면 환전 골드(수수료)를 추정하지 않고 —(미추정)으로 둔다
PREMIUM_CURRENCIES = (
    GREATER_EXALTED_NAME, GREATER_CHAOS_NAME,
    PERFECT_EXALTED_NAME, PERFECT_CHAOS_NAME,
)

# 자동 환율 캐시 키 (ocr_bridge.fetch_currency_rates 반환 dict와 동일)
# 값의 의미: 왼쪽 화폐 1개 = 오른쪽 화폐 몇 개
RATE_DIV_EX = "div_ex"          # 1 신성한 오브 = N 엑잘티드 오브
RATE_DIV_CHAOS = "div_chaos"    # 1 신성한 오브 = N 카오스 오브
RATE_CHAOS_EX = "chaos_ex"      # 1 카오스 오브 = N 엑잘티드 오브
RATE_DIV_GEX = "div_gex"        # 1 신성한 오브 = N 상위 엑잘티드 오브
RATE_DIV_GCH = "div_gch"        # 1 신성한 오브 = N 상위 카오스 오브
RATE_DIV_PEX = "div_pex"        # 1 신성한 오브 = N 완벽한 엑잘티드 오브
RATE_DIV_PCH = "div_pch"        # 1 신성한 오브 = N 완벽한 카오스 오브
RATE_EX_GEX = "ex_gex"          # 1 엑잘티드 오브 = N 상위 엑잘티드 오브
RATE_EX_GCH = "ex_gch"          # 1 엑잘티드 오브 = N 상위 카오스 오브
RATE_EX_PEX = "ex_pex"          # 1 엑잘티드 오브 = N 완벽한 엑잘티드 오브
RATE_EX_PCH = "ex_pch"          # 1 엑잘티드 오브 = N 완벽한 카오스 오브
RATE_CH_GEX = "ch_gex"          # 1 카오스 오브 = N 상위 엑잘티드 오브
RATE_CH_GCH = "ch_gch"          # 1 카오스 오브 = N 상위 카오스 오브
RATE_CH_PEX = "ch_pex"          # 1 카오스 오브 = N 완벽한 엑잘티드 오브
RATE_CH_PCH = "ch_pch"          # 1 카오스 오브 = N 완벽한 카오스 오브

# 직접 시장 페어 정의: (캐시 키, 기준 화폐, 표시 화폐) — 값 = 1 기준 화폐 = N 표시 화폐.
# 이 표에 있는 직접 쌍만 환율로 인정한다. 다른 쌍으로 억지 교차 추론하지 않는다.
RATE_PAIRS = (
    (RATE_DIV_EX, DIVINE_NAME, EXALTED_NAME),
    (RATE_DIV_CHAOS, DIVINE_NAME, CHAOS_NAME),
    (RATE_CHAOS_EX, CHAOS_NAME, EXALTED_NAME),
    (RATE_DIV_GEX, DIVINE_NAME, GREATER_EXALTED_NAME),
    (RATE_DIV_GCH, DIVINE_NAME, GREATER_CHAOS_NAME),
    (RATE_DIV_PEX, DIVINE_NAME, PERFECT_EXALTED_NAME),
    (RATE_DIV_PCH, DIVINE_NAME, PERFECT_CHAOS_NAME),
    (RATE_EX_GEX, EXALTED_NAME, GREATER_EXALTED_NAME),
    (RATE_EX_GCH, EXALTED_NAME, GREATER_CHAOS_NAME),
    (RATE_EX_PEX, EXALTED_NAME, PERFECT_EXALTED_NAME),
    (RATE_EX_PCH, EXALTED_NAME, PERFECT_CHAOS_NAME),
    (RATE_CH_GEX, CHAOS_NAME, GREATER_EXALTED_NAME),
    (RATE_CH_GCH, CHAOS_NAME, GREATER_CHAOS_NAME),
    (RATE_CH_PEX, CHAOS_NAME, PERFECT_EXALTED_NAME),
    (RATE_CH_PCH, CHAOS_NAME, PERFECT_CHAOS_NAME),
)

# 재고 단위 해석 (주인님·톰 인게임 실측으로 확정 예정)
STOCK_MODE_TOM_V201 = "tom_v201"      # 재고 = 아이템 개수(매수) / 디바인 개수(매도)
STOCK_MODE_TRADE_UNITS = "trade_units"  # 재고 = 거래 단위 수 (비율 앞 숫자를 곱함)


@dataclass
class Row:
    left: float          # 비율 앞 숫자 (예: 2:35의 2)
    right: float         # 비율 뒤 숫자 (예: 2:35의 35)
    stock: int | None    # 재고 (해석은 stock_unit_mode 따름)
    is_lt: bool = False  # '<' 미공개 비싼 구간
    repaired: bool = False       # OCR 보정(소수점 복원·두 자리 복제 등)이 들어간 행
    repair_kind: str = ""

    @property
    def ratio_text(self) -> str:
        def fmt(v: float) -> str:
            return str(int(v)) if float(v).is_integer() else f"{v:g}"
        return f"{fmt(self.left)}:{fmt(self.right)}"


@dataclass
class CaptureMeta:
    request_item: str = ""   # 요청 아이템명 (라벨 OCR)
    hold_item: str = ""      # 보유 아이템명 (라벨 OCR)
    captured_at: float = 0.0  # epoch seconds


@dataclass
class EngineConfig:
    stock_unit_mode: str = STOCK_MODE_TOM_V201
    exalt_gold_rate: int = 120          # 사전 환전 골드: 투입 엑잘 1개당
    trade_gold_per_cycle: int = 0       # 매매 골드 고정값 (실측 확정 전 설정값)
    stale_after_sec: float = 60.0
    go_profit_ex: float = 100.0
    go_gold_per_div: float = 150_000.0
    pass_profit_ex: float = 40.0
    pass_gold_per_div: float = 220_000.0


def _norm_name(name: str) -> str:
    return re.sub(r"\s+", "", (name or "").strip())


# 긴 이름 우선 매칭 — '완벽한 엑잘티드 오브'가 '엑잘티드 오브'로 잘리지 않게
_SUPPORTED_CURRENCIES_BY_LEN = tuple(
    sorted(SUPPORTED_CURRENCIES, key=lambda c: len(_norm_name(c)), reverse=True)
)
_PAIR_KEY_BY_NAMES = {
    (_norm_name(base), _norm_name(quote)): key for key, base, quote in RATE_PAIRS
}


def strip_currency_quantity_suffix(name: str) -> str | None:
    """지원 화폐명 뒤에 짧은 영숫자 OCR 노이즈(수량 배지·박스 경계 등)가 붙은 이름이면 화폐 정식명, 아니면 None.

    '신성한 오브 2' · '신성한 오브 8c' · '카오스 오브 1' · '엑잘티드 오브 12' · '완벽한 엑잘티드 오브 2'처럼
    지원 화폐명 전체가 앞에 그대로 있고 꼬리가 1~4자리 ASCII 영문·숫자(숫자 최소 1자리 포함)일 때만 인정한다.
    긴 이름을 먼저 매칭해 '완벽한 엑잘티드 오브'·'상위 카오스 오브'가 기본 화폐명으로 잘리지 않게 한다.
    한글이 붙은 다른 이름('신성한 오브 파편' 등)이나 숫자가 실제로 이름에 포함된 일반 품목명은 건드리지 않는다.
    """
    n = _norm_name(name)
    for canon in _SUPPORTED_CURRENCIES_BY_LEN:
        cc = _norm_name(canon)
        if n.startswith(cc):
            tail = n[len(cc):]
            if (tail and len(tail) <= 4 and tail.isascii() and tail.isalnum()
                    and any(ch.isdigit() for ch in tail)):
                return canon
    return None


def canonical_currency(name: str) -> str:
    """지원 화폐면 정식 한글명, 아니면 앞뒤 공백만 제거한 원문.

    지원 화폐명 뒤에 수량 배지·박스 경계 영숫자 노이즈가 붙은 OCR('신성한 오브 2', '신성한 오브 8c',
    '완벽한 엑잘티드 오브 12')도 화폐명으로 정규화한다(긴 이름 우선).
    """
    stripped = (name or "").strip()
    n = _norm_name(stripped)
    for canon in _SUPPORTED_CURRENCIES_BY_LEN:
        if n == _norm_name(canon):
            return canon
    return strip_currency_quantity_suffix(stripped) or stripped


def _currency_key(name: str) -> str:
    """지원 화폐(수량 배지 영숫자 꼬리 포함)면 정식명 compact, 아니면 입력 compact."""
    return _norm_name(canonical_currency(name))


def currency_unit(name: str) -> str:
    """화폐 짧은 단위 표기 (엑/카/디). 지원 밖이면 빈 문자열."""
    return CURRENCY_UNITS.get(canonical_currency(name), "")


def _positive_number(v) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f > 0 else None


def resolve_rate(
    buy_hold: str,
    sell_req: str,
    rates: dict | None = None,
    rate_ex_per_div: float | None = None,
) -> float | None:
    """1 sell_req(매도 요청 화폐)가 몇 buy_hold(매수 보유 화폐)인지 환율 반환.

    - A → X → A 동일 화폐 왕복이면 1.0.
    - rate_ex_per_div(사용자가 직접 지정한 1디=엑 수동값)가 있으면 div↔ex 쌍만 우선 override.
    - 나머지는 rates 캐시(RATE_PAIRS의 직접 시장 쌍)에서 해당 쌍만 꺼내 쓴다.
      역방향 쌍은 1/환율. 직접 쌍이 없으면 교차 계산 없이 None(→ 경고).
    """
    a = canonical_currency(buy_hold)
    b = canonical_currency(sell_req)
    if a not in SUPPORTED_CURRENCIES or b not in SUPPORTED_CURRENCIES:
        return None
    if a == b:
        return 1.0
    manual = _positive_number(rate_ex_per_div)
    if manual and {a, b} == {DIVINE_NAME, EXALTED_NAME}:
        return manual if (b == DIVINE_NAME and a == EXALTED_NAME) else (1.0 / manual)
    r = rates if isinstance(rates, dict) else {}
    # 1 a(보유) = N b(요청) 쌍이면 → 1 b = 1/N a
    key_ab = _PAIR_KEY_BY_NAMES.get((_norm_name(a), _norm_name(b)))
    if key_ab is not None:
        v = _positive_number(r.get(key_ab))
        return (1.0 / v) if v else None
    # 1 b(요청) = N a(보유) 쌍이면 → 그대로 N
    key_ba = _PAIR_KEY_BY_NAMES.get((_norm_name(b), _norm_name(a)))
    if key_ba is not None:
        return _positive_number(r.get(key_ba))
    return None


def _convert_currency(
    amount: float,
    from_cur: str,
    to_cur: str,
    rates: dict | None = None,
    rate_ex_per_div: float | None = None,
) -> float | None:
    """amount(from_cur)를 to_cur로 환산. 같은 화폐면 그대로, 환율이 없으면 None."""
    if _norm_name(from_cur) == _norm_name(to_cur):
        return float(amount)
    n = resolve_rate(from_cur, to_cur, rates, rate_ex_per_div)  # 1 to_cur = N from_cur
    if n is None or n <= 0:
        return None
    return amount / n


def _fmt_signed(v: float) -> str:
    a = abs(float(v))
    if a >= 100:
        s = f"{a:,.0f}"
    elif a >= 1:
        s = f"{a:,.2f}".rstrip("0").rstrip(".")
    else:
        s = f"{a:.3f}".rstrip("0").rstrip(".") if a else "0"
    return ("+" if v >= 0 else "-") + s


def validate_pair(buy: CaptureMeta, sell: CaptureMeta) -> list[str]:
    """1차(매수)·2차(매도) 캡처의 품목명·방향을 검사한다. 오류 목록 반환.

    전 화폐 모드: buy.hold(A) · sell.req(B)가 지원 화폐(엑잘티드/카오스/신성한 +
    상위·완벽한 엑잘티드/카오스 오브)면 A → X → B 어떤 조합이든 허용한다.
    중간 품목 X(buy.req == sell.hold)만 일치하면 된다.
    """
    errors: list[str] = []
    buy_req, buy_hold = _currency_key(buy.request_item), _currency_key(buy.hold_item)
    sell_req, sell_hold = _currency_key(sell.request_item), _currency_key(sell.hold_item)

    if not buy_req or not buy_hold or not sell_req or not sell_hold:
        errors.append("품목 라벨을 읽지 못했어요. 요청·보유 아이템명을 확인하세요.")
        return errors
    supported = {_norm_name(c) for c in SUPPORTED_CURRENCIES}
    supported_txt = "/".join(SUPPORTED_CURRENCIES)
    if buy_hold not in supported:
        errors.append(f"1차 캡처 방향 오류: 보유 화폐가 지원 화폐({supported_txt})가 아니에요 ({buy.hold_item}).")
    if sell_req not in supported:
        errors.append(f"2차 캡처 방향 오류: 요청 화폐가 지원 화폐({supported_txt})가 아니에요 ({sell.request_item}).")
    if buy_req != sell_hold:
        from difflib import SequenceMatcher
        sim = SequenceMatcher(None, buy_req, sell_hold).ratio()
        if sim < 0.55:
            errors.append(
                f"품목 불일치: 매수 {buy.request_item} vs 매도 {sell.hold_item}. "
                "다른 합금이 섞였을 수 있어요."
            )
    return errors


def _buy_capacity_items(row: Row, mode: str) -> int:
    stock = int(row.stock or 0)
    if mode == STOCK_MODE_TRADE_UNITS:
        return int(math.floor(stock * row.left))
    return stock


def _sell_capacity_div(row: Row, mode: str) -> int:
    stock = int(row.stock or 0)
    if mode == STOCK_MODE_TRADE_UNITS:
        return int(math.floor(stock * row.left))
    return stock


# ---- 비율 소수점 누락 복원 (v3) ----------------------------------------------
# 매도: OCR이 '2.33:1'의 소수점을 놓쳐 '233:1'로 읽으면 매도 수익이 100배로 부풀려진다.
# 매수: OCR이 '1:2.44'의 소수점을 놓쳐 '1:244'로 읽으면 매수 원가가 100배로 부풀려져 -99% 적자로 보인다.
# tom_divcheck의 1차 복원은 행이 1줄이면(이웃 없음) 건너뛰므로, 상대쪽 단가·환율 문맥이 있는
# 엔진에서 한 번 더 검사한다. 무조건 줄이지 않는다:
#   - 매도: 매수 단가 대비 현재 마진이 500% 이하이면 손대지 않는다 (진짜 1디→150개 같은 저가 아이템 1:150 등).
#   - 큰 쪽(정수 10 이상)을 ÷100(우선)·÷10 한 후보의 마진이 -50% ~ +300%에 드는 첫 후보만 채택한다.
#   - 매수: 매도 품목 1개당 최고 수취(A 환산) 대비 원가 마진이 -85% 이하일 때만 검사한다.
#     ÷100 후보가 먼저 들어오면 채택하고, ÷10 후보만 맞는 경우는 원가가 매도 대비 10배 이상(-90% 이하)일 때만 채택한다.
#     후보 마진은 -50% ~ +150% 범위.
#   - 복원한 행은 repaired=True / repair_kind='소수점 복원'으로 남기고 evaluate는 GO 대신 WARN으로 멈춘다.
DECIMAL_RESTORE_TRIGGER_MARGIN_PCT = 500.0
DECIMAL_RESTORE_CAND_MIN_PCT = -50.0
DECIMAL_RESTORE_CAND_MAX_PCT = 300.0
DECIMAL_RESTORE_MIN_VALUE = 10.0
DECIMAL_RESTORE_DIVISORS = (100.0, 10.0)

BUY_RESTORE_TRIGGER_MARGIN_PCT = -85.0        # 원가가 매도 수취의 약 6.7배 이상
BUY_RESTORE_CAND_MIN_PCT = -50.0
BUY_RESTORE_CAND_MAX_PCT = 150.0
BUY_RESTORE_DIV10_TRIGGER_MARGIN_PCT = -90.0  # ÷10 후보만 맞는 경우는 원가 ≥ 매도×10일 때만

OCR_REPAIR_BANNER = "⚠ OCR 보정 · 비율 눈으로 확인"


def _margin_pct(unit_rev: float, unit_cost: float) -> float:
    return ((unit_rev - unit_cost) / unit_cost * 100.0) if unit_cost else 0.0


def restore_sell_decimals(
    sell_rows: list[Row],
    buy_cost_ref: float | None,
    rate: float | None,
) -> tuple[list[Row], list[str]]:
    """매도 호가 비율의 소수점 누락(예: 2.33:1 → 233:1)을 매수 단가·환율 문맥으로 복원한다.

    방향: 매도 행 left:right = (받는 B 화폐 left) : (내주는 X 개수 right).
    품목 1개당 수취(B) = left / right, 매수 원가(A) = buy_cost_ref.
    반환: (복원 반영한 매도 행 목록, 복원 안내 문구 목록). 원본 Row는 바꾸지 않는다.
    """
    if not sell_rows or not buy_cost_ref or buy_cost_ref <= 0 or not rate or rate <= 0:
        return list(sell_rows), []
    out: list[Row] = []
    notes: list[str] = []
    for r in sell_rows:
        if r.is_lt or r.left <= 0 or r.right <= 0:
            out.append(r)
            continue
        cur_margin = _margin_pct((r.left / r.right) * rate, buy_cost_ref)
        if (
            cur_margin <= DECIMAL_RESTORE_TRIGGER_MARGIN_PCT
            and cur_margin > BUY_RESTORE_TRIGGER_MARGIN_PCT
        ):
            out.append(r)
            continue
        restored: tuple[float, float, float] | None = None
        for div in DECIMAL_RESTORE_DIVISORS:
            cands: list[tuple[float, float]] = []
            if cur_margin > DECIMAL_RESTORE_TRIGGER_MARGIN_PCT:
                if r.left >= DECIMAL_RESTORE_MIN_VALUE and float(r.left).is_integer():
                    cands.append((r.left / div, r.right))
            else:
                if r.right >= DECIMAL_RESTORE_MIN_VALUE and float(r.right).is_integer():
                    cands.append((r.left, r.right / div))
            for c_left, c_right in cands:
                if c_left <= 0 or c_right <= 0:
                    continue
                cand_margin = _margin_pct((c_left / c_right) * rate, buy_cost_ref)
                if DECIMAL_RESTORE_CAND_MIN_PCT <= cand_margin <= DECIMAL_RESTORE_CAND_MAX_PCT:
                    restored = (c_left, c_right, cand_margin)
                    break
            if restored is not None:
                break
        if restored is None:
            out.append(r)
            continue
        c_left, c_right, cand_margin = restored
        nr = Row(left=c_left, right=c_right, stock=r.stock, is_lt=r.is_lt,
                 repaired=True, repair_kind="소수점 복원")
        out.append(nr)
        notes.append(
            f"매도 {r.ratio_text} → {nr.ratio_text} 소수점 복원(가정 마진 {cand_margin:+.0f}%)"
        )
    return out, notes


def sell_payout_reference(sell_rows: list[Row], rate: float | None) -> float | None:
    """매도 호가 중 품목 1개당 최고 수취액(B→A 환산). 매수 소수점 복원의 기준값."""
    if not rate or rate <= 0:
        return None
    vals = [(r.left / r.right) * rate for r in sell_rows
            if not r.is_lt and r.left > 0 and r.right > 0 and (r.stock or 0) > 0]
    return max(vals) if vals else None


def restore_buy_decimals(
    buy_rows: list[Row],
    sell_payout_ref: float | None,
) -> tuple[list[Row], list[str]]:
    """매수 호가 비율의 소수점 누락(예: 1:2.44 → 1:244)을 매도 수취 문맥으로 복원한다.

    방향: 매수 행 left:right = (내는 A 화폐 left) : (받는 X 개수 right).
    품목 1개당 원가(A) = right / left, 매도 품목 1개당 수취(A 환산) = sell_payout_ref.
    발동: 현재 마진이 -85% 이하(원가가 매도 수취의 약 6.7배 이상)인 명백한 누락 구간만.
    후보: 큰 쪽(정수 10 이상)을 ÷100(우선)·÷10 한 결과의 마진이 -50% ~ +150%에 드는 첫 후보.
      ÷10 후보만 맞는 경우(÷100 후보가 범위 밖)는 원가가 매도 대비 10배 이상(-90% 이하)일 때만 채택한다.
    반환: (복원 반영한 매수 행 목록, 복원 안내 문구 목록). 원본 Row는 바꾸지 않는다.
    """
    if not buy_rows or not sell_payout_ref or sell_payout_ref <= 0:
        return list(buy_rows), []
    out: list[Row] = []
    notes: list[str] = []
    for r in buy_rows:
        if r.is_lt or r.left <= 0 or r.right <= 0:
            out.append(r)
            continue
        cur_margin = _margin_pct(sell_payout_ref, r.right / r.left)
        if cur_margin > BUY_RESTORE_TRIGGER_MARGIN_PCT:
            out.append(r)
            continue
        restored: tuple[float, float, float] | None = None
        for div in DECIMAL_RESTORE_DIVISORS:
            if div == 10.0 and cur_margin > BUY_RESTORE_DIV10_TRIGGER_MARGIN_PCT:
                continue
            cands: list[tuple[float, float]] = []
            # 큰 쪽부터 ÷해 본다 (직관적 순서: 1:244 → 2.44 쪽)
            for val, side in sorted(((r.left, "left"), (r.right, "right")), key=lambda s: s[0], reverse=True):
                if val >= DECIMAL_RESTORE_MIN_VALUE and float(val).is_integer():
                    if side == "left":
                        cands.append((r.left / div, r.right))
                    else:
                        cands.append((r.left, r.right / div))
            for c_left, c_right in cands:
                if c_left <= 0 or c_right <= 0:
                    continue
                cand_margin = _margin_pct(sell_payout_ref, c_right / c_left)
                if BUY_RESTORE_CAND_MIN_PCT <= cand_margin <= BUY_RESTORE_CAND_MAX_PCT:
                    restored = (c_left, c_right, cand_margin)
                    break
            if restored is not None:
                break
        if restored is None:
            out.append(r)
            continue
        c_left, c_right, cand_margin = restored
        nr = Row(left=c_left, right=c_right, stock=r.stock, is_lt=r.is_lt,
                 repaired=True, repair_kind="소수점 복원")
        out.append(nr)
        notes.append(
            f"매수 {r.ratio_text} → {nr.ratio_text} 소수점 복원(가정 마진 {cand_margin:+.0f}%)"
        )
    return out, notes


def _restore_eye_hint(buy_notes: list[str], sell_notes: list[str]) -> str:
    if buy_notes and sell_notes:
        side = "매수·매도 비율을"
    elif buy_notes:
        side = "매수 비율을"
    else:
        side = "매도 비율을"
    return f"소수점 복원 가정이니 {side} 눈으로 확인하세요."


def evaluate(
    buy_rows: list[Row],
    sell_rows: list[Row],
    rate_ex_per_div: float | None,
    config: EngineConfig | None = None,
    buy_meta: CaptureMeta | None = None,
    sell_meta: CaptureMeta | None = None,
    now: float | None = None,
    rates: dict | None = None,
    gold_fees: dict | None = None,
) -> dict:
    """환차익 판정. 어떤 입력에서도 예외를 던지지 않고 level로 상태를 알린다.

    A → X → B 전 화폐 판별:
      - A = buy.hold(매수 보유 화폐), B = sell.req(매도 요청 화폐): 엑잘티드/카오스/신성한 오브
      - 기존 필드(*_ex, profit_ex, gold 등) 이름은 호환성을 위해 유지하되 단위는 A다.
        짧은 단위 표기는 result["unit"] (엑/카/디).
      - 환율은 1 B = N A 로 환산(resolve_rate). A == B 왕복이면 1.0.

    gold_fees: None 이면 poe2/dicts/gold_fees.json 자동 로드, dict 를 주면 그 표를 쓴다.
      {} (빈 dict) 면 연동을 끄고 기존 규칙(엑잘×120 근사 · 미추정)으로 폴백한다.
    """
    cfg = config or EngineConfig()
    now = time.time() if now is None else now
    repaired = [r for r in buy_rows + sell_rows if r.repaired]
    a_norm = _currency_key(buy_meta.hold_item) if buy_meta is not None else _norm_name(EXALTED_NAME)
    b_norm = _currency_key(sell_meta.request_item) if sell_meta is not None else _norm_name(DIVINE_NAME)
    a_norm = a_norm or _norm_name(EXALTED_NAME)
    b_norm = b_norm or _norm_name(DIVINE_NAME)
    round_trip = a_norm == b_norm
    base = {
        "cycles": [],
        "best": None,
        "repaired_rows": repaired,
        "stale": False,
        "age_sec": None,
        "gap_sec": None,
        "unit": currency_unit(a_norm),
        "sell_unit": currency_unit(b_norm),
        "hold_currency": canonical_currency(a_norm),
        "req_currency": canonical_currency(b_norm),
        "round_trip": round_trip,
        "rate_req_in_hold": None,
        "gold_mode": None,        # "fees" | "exalted" | "none" | "unknown"
        "gold_fee_item": None,    # 받는 item 1개당 고정 골드 (fees 모드)
        "gold_fee_sell": None,    # 받는 sell_cur 1개당 고정 골드 (fees 모드)
    }

    if buy_meta is not None and sell_meta is not None:
        errors = validate_pair(buy_meta, sell_meta)
        if errors:
            return {**base, "level": "blocked", "banner": "차단 · 품목/방향 확인",
                    "reason": " ".join(errors)}
        stamps = [t for t in (buy_meta.captured_at, sell_meta.captured_at) if t > 0]
        if stamps:
            base["age_sec"] = now - min(stamps)
            base["gap_sec"] = abs(buy_meta.captured_at - sell_meta.captured_at)
            base["stale"] = base["age_sec"] > cfg.stale_after_sec or base["gap_sec"] > cfg.stale_after_sec

    # 1 B(매도 요청 화폐) = N A(매수 보유 화폐). 동일 화폐 왕복은 1.0
    rate = resolve_rate(a_norm, b_norm, rates, rate_ex_per_div)
    base["rate_req_in_hold"] = rate
    if rate is None or rate <= 0:
        return {**base, "level": "warn", "banner": "환율 조회 실패 · 수동 입력 필요",
                "reason": "이 화폐쌍의 환율이 없어요. 옛 환율로 조용히 계산하지 않습니다."}

    usable_buy_all = [r for r in buy_rows if not r.is_lt]
    usable_sell_all = [r for r in sell_rows if not r.is_lt]
    usable_buy = [r for r in usable_buy_all if r.stock is not None]
    usable_sell = [r for r in usable_sell_all if r.stock is not None]
    missing_buy = len(usable_buy_all) - len(usable_buy)
    missing_sell = len(usable_sell_all) - len(usable_sell)
    missing = missing_buy + missing_sell
    if (usable_buy_all and not usable_buy) or (usable_sell_all and not usable_sell):
        return {**base, "level": "warn", "banner": "재고 누락 · 재캡처",
                "reason": f"재고를 읽지 못한 행 {missing}줄이 있어 판정을 멈췄어요."}
    missing_note = f"⚠ 재고 누락 {missing}줄 제외 — 눈으로 확인" if missing else None

    # 0차: 매도 행 중 우측이 3~4자리 정수(예: 1:2281)인 소수점 누락 의심 행이 있으면
    #      sell_payout_ref가 1/100로 쪼그라들어 매수 복원이 1:20 → 1:0.2로 오복원된다.
    #      이 경우 매도 소수점 복원을 먼저 수행한다.
    buy_cost_raw = min((r.right / r.left for r in usable_buy if (r.stock or 0) > 0 and r.left > 0), default=None)
    has_sell_right_drop = any(
        (not r.is_lt) and r.left > 0 and r.right >= 100 and float(r.right).is_integer()
        and (buy_cost_raw is not None)
        and _margin_pct((r.left / r.right) * rate, buy_cost_raw) <= BUY_RESTORE_TRIGGER_MARGIN_PCT
        for r in usable_sell
    )
    buy_restore_notes: list[str] = []
    sell_restore_notes: list[str] = []
    if has_sell_right_drop:
        usable_sell, sell_restore_notes = restore_sell_decimals(usable_sell, buy_cost_raw, rate)
        if not sell_restore_notes:
            sell_payout_ref = sell_payout_reference(usable_sell, rate)
            usable_buy, buy_restore_notes = restore_buy_decimals(usable_buy, sell_payout_ref)
    else:
        # 1차 매수 비율 소수점 누락(1:2.44 ← 1:244) 복원
        sell_payout_ref = sell_payout_reference(usable_sell, rate)
        usable_buy, buy_restore_notes = restore_buy_decimals(usable_buy, sell_payout_ref)
    buy_tiers = [
        {"per_item": r.right / r.left, "remain": _buy_capacity_items(r, cfg.stock_unit_mode),
         "ratio": r.ratio_text}
        for r in usable_buy if (r.stock or 0) > 0 and r.left > 0
    ]
    # 2차 매도 비율 소수점 누락(233:1 ← 2.33:1) 복원: 매수 최저 단가 대비 500% 초과 마진일 때만 후보 검사.
    buy_cost_ref = min((t["per_item"] for t in buy_tiers if t["remain"] > 0), default=None)
    if not buy_restore_notes and not sell_restore_notes:
        usable_sell, sell_restore_notes = restore_sell_decimals(usable_sell, buy_cost_ref, rate)
    restore_notes = buy_restore_notes + sell_restore_notes
    if restore_notes:
        base["repaired_rows"] = ([r for r in usable_buy + usable_sell if r.repaired]
                                + [r for r in list(buy_rows) + list(sell_rows) if r.is_lt and r.repaired])
    sell_tiers = []
    for r in usable_sell:
        if (r.stock or 0) <= 0 or r.left <= 0:
            continue
        cap_req = _sell_capacity_div(r, cfg.stock_unit_mode)  # 요청 화폐(B) 기준 재고
        sell_tiers.append({
            "unit_req": r.left,                     # 1회 체결로 받는 B 개수 (예: 18:1 → 18)
            "unit_items": r.right,                  # 1회 체결에 내주는 X 개수 (예: 18:1 → 1)
            "remain_exec": int(cap_req // r.left),  # 남은 체결 횟수
            "ratio": r.ratio_text,
        })
    if not buy_tiers or not sell_tiers:
        return {**base, "level": "pass", "banner": "PASS · 계산 불가",
                "reason": "공개 재고 부족 (비율/재고 확인 필요)"}

    # 골드 산정 방식
    #  1순위(검증된 표): poe2/dicts/gold_fees.json — 거래소에서 '받는' 아이템 1개당 고정 골드.
    #     왕복 골드 = (매수 획득 item 수량 × fee(item)) + (매도 획득 sell_cur=B 수량 × fee(B))
    #     A==B 왕복·고액 준기축도 받는 쪽 수수료는 동일하게 붙는다(지급 통화 A에는 골드 없음).
    #  2순위(표에 품목/화폐가 없을 때 기존 규칙 그대로 — 안전 폴백):
    #     - A == B 왕복: 환전 골드 0 (매매 골드만)
    #     - 고액 준기축(A 또는 B가 상위/완벽한 엑잘티드/카오스) 관여: 미추정(None)
    #     - A == 엑잘티드: 매매 골드 + 투입 엑잘 × 120
    #     - A == 카오스/신성한: 미추정(None)
    fees = resolve_fees_arg(gold_fees)
    item_name = ""
    if buy_meta is not None:
        item_name = (buy_meta.request_item or "").strip()
    if not item_name and sell_meta is not None:
        item_name = (sell_meta.hold_item or "").strip()
    fee_item = gold_fee(item_name, fees) if fees and item_name else None
    fee_sell = gold_fee(canonical_currency(b_norm), fees) if fees else None
    premium_norms = {_norm_name(c) for c in PREMIUM_CURRENCIES}
    if fee_item is not None and fee_sell is not None:
        gold_mode = "fees"
    elif round_trip:
        gold_mode = "none"
    elif a_norm in premium_norms or b_norm in premium_norms:
        gold_mode = "unknown"
    elif a_norm == _norm_name(EXALTED_NAME):
        gold_mode = "exalted"
    else:
        gold_mode = "unknown"
    base["gold_mode"] = gold_mode
    base["gold_fee_item"] = fee_item if gold_mode == "fees" else None
    base["gold_fee_sell"] = fee_sell if gold_mode == "fees" else None
    # 매수 보유가 엑잘티드 오브면 기존처럼 정수 엑잘 체결(올림) — 골드 산정 방식과 별개 규칙
    exalt_unit = a_norm == _norm_name(EXALTED_NAME)

    cycles: list[dict] = []
    cum_items = 0
    cum_cost: float = 0
    cum_rev: float = 0.0
    cum_req_b: float = 0.0        # 매도로 받는 B(요청 화폐) 누적 수량 — 골드는 '받는' 쪽에 붙는다
    cycle_no = 0
    for tier in sell_tiers:
        while tier["remain_exec"] > 0:
            need_items = int(math.ceil(tier["unit_items"]))
            # 매수 호가 싼 구간부터 정수 아이템 소비
            remain_need = need_items
            cost_exact = 0.0
            buy_lots: list[dict] = []       # 이번 회차에 실제로 사는 호가 단(들): 단가·수량·원문 비율
            snapshot = [t["remain"] for t in buy_tiers]
            for bt in buy_tiers:
                if remain_need <= 0:
                    break
                take = min(remain_need, bt["remain"])
                if take > 0:
                    cost_exact += take * bt["per_item"]
                    buy_lots.append({"per_item": bt["per_item"], "qty": take, "ratio": bt.get("ratio", "")})
                    bt["remain"] -= take
                    remain_need -= take
            if remain_need > 0:
                for bt, rem in zip(buy_tiers, snapshot):
                    bt["remain"] = rem
                tier["remain_exec"] = 0
                break
            tier["remain_exec"] -= 1
            cycle_no += 1
            if exalt_unit:
                # 기존 엑잘 단위 계산: 정수 엑잘 체결(올림) 그대로 유지
                step_cost = int(math.ceil(cost_exact))
                cum_cost = cum_cost + step_cost
            else:
                # 카오스/디바인 단위는 비율 자체가 소수 단위 거래를 포함 → 정확값 유지
                step_cost = round(cost_exact, 2)
                cum_cost = round(cum_cost + step_cost, 2)
            unit_rev = tier["unit_req"] * rate
            cum_rev += unit_rev
            cum_items += need_items
            cum_profit = cum_rev - cum_cost
            step_profit = unit_rev - step_cost
            trade_gold = cfg.trade_gold_per_cycle * cycle_no
            if gold_mode == "fees":
                cum_req_b += tier["unit_req"]
                gold = trade_gold + int(round(cum_items * fee_item + cum_req_b * fee_sell))
            elif gold_mode == "exalted":
                gold = trade_gold + int(cum_cost) * cfg.exalt_gold_rate
            elif gold_mode == "none":
                gold = trade_gold
            else:
                gold = None
            cycles.append({
                "cycle": cycle_no,
                "need_items": need_items,
                "cum_items": cum_items,
                "buy_lots": buy_lots,              # 이 회차 매수 호가 분할 (주문 액션 박스용)
                "sell_req": tier["unit_req"],      # 이 회차 매도로 받는 B 수량
                "sell_items": need_items,          # 이 회차 매도로 내주는 X 수량
                "sell_ratio": tier.get("ratio", ""),
                "step_cost_ex": step_cost,
                "step_profit_ex": step_profit,
                "cum_cost_ex": cum_cost,
                "cum_rev_ex": cum_rev,
                "cum_profit_ex": cum_profit,
                "cum_margin_pct": (cum_profit / cum_cost * 100.0) if cum_cost else 0.0,
                "gold": gold,
                "unit": base["unit"],
            })
            if cycles[-1]["step_profit_ex"] <= 0:
                tier["remain_exec"] = 0
                break
        if cycles and cycles[-1]["step_profit_ex"] <= 0:
            break

    if not cycles:
        return {**base, "level": "pass", "banner": "PASS · 계산 불가",
                "reason": "공개 재고로 1바퀴를 채울 수 없어요."}

    profitable = [c for c in cycles if c["step_profit_ex"] > 0]
    base["cycles"] = cycles
    unit = base["unit"] or ""
    def _with_missing_note(msg: str | None) -> str | None:
        if not missing_note:
            return msg
        return f"{msg} · {missing_note}" if msg else missing_note

    if not profitable:
        base["best"] = None
        c1 = cycles[0]
        loss_txt = f"1바퀴 {_fmt_signed(c1['cum_profit_ex'])}{unit} ({c1['cum_margin_pct']:+.1f}%)"
        if restore_notes:
            # 복원 뒤에도 적자 — 원래 수치(-99% 등) 대신 복원 후 수치를 보여주되 GO가 아닌 WARN으로 멈춘다
            return {**base, "level": "warn", "banner": OCR_REPAIR_BANNER,
                    "reason": _with_missing_note(" · ".join(restore_notes) + " · " + loss_txt + " — "
                              + _restore_eye_hint(buy_restore_notes, sell_restore_notes))}
        return {**base, "level": "pass", "banner": "PASS · 적자", "reason": _with_missing_note(loss_txt)}

    def _score_cycle(cand: dict) -> dict:
        c_profit = cand["cum_profit_ex"]
        c_pct = cand["cum_margin_pct"]
        c_profit_ex_eq = _convert_currency(c_profit, a_norm, _norm_name(EXALTED_NAME), rates, rate_ex_per_div)
        c_div_eq = _convert_currency(c_profit, a_norm, _norm_name(DIVINE_NAME), rates, rate_ex_per_div)
        c_gold = cand["gold"]
        if c_gold is not None and c_gold == 0:
            c_gpd = 0.0
        elif c_gold is None or c_div_eq is None or c_div_eq <= 0:
            c_gpd = None
        else:
            c_gpd = c_gold / c_div_eq
        if c_profit_ex_eq is None:
            rank = 0
        elif c_profit_ex_eq >= cfg.go_profit_ex and c_gpd is not None and c_gpd <= cfg.go_gold_per_div:
            rank = 3  # GO
        elif c_profit_ex_eq <= cfg.pass_profit_ex or (c_gpd is not None and c_gpd > cfg.pass_gold_per_div):
            rank = 1  # PASS
        else:
            rank = 2  # WARN(애매)
        return {
            "cycle": cand,
            "profit": c_profit,
            "pct": c_pct,
            "profit_ex_equiv": c_profit_ex_eq,
            "gold": c_gold,
            "gold_per_div": c_gpd,
            "rank": rank,
        }

    scored = [_score_cycle(c) for c in profitable]
    # 찌꺼기 회차(+5엑 등)가 붙어 PASS로 떨어지지 않도록: GO > 애매 > PASS 우선, 같은 등급 안에서 누적 이익 최대.
    best_scored = max(scored, key=lambda s: (s["rank"], s["profit"]))
    best = best_scored["cycle"]
    base["best"] = best

    profit = best_scored["profit"]
    pct = best_scored["pct"]
    profit_ex_equiv = best_scored["profit_ex_equiv"]
    gold = best_scored["gold"]
    gold_per_div = best_scored["gold_per_div"]
    # 1만골드당 수익(D) = 10000 / (1D 수익당 골드) · 카오스 환산은 rates['div_chaos'] 가 있을 때만
    profit_per_10k_gold = None
    profit_per_10k_gold_chaos = None
    if gold is not None and gold_per_div is not None and gold_per_div > 0:
        profit_per_10k_gold = 10000.0 / gold_per_div
        div_chaos = _positive_number((rates or {}).get(RATE_DIV_CHAOS)) if isinstance(rates, dict) else None
        if div_chaos:
            profit_per_10k_gold_chaos = profit_per_10k_gold * div_chaos
    base.update({"profit_ex": profit, "margin_pct": pct, "gold": gold,
                 "gold_per_div": gold_per_div, "profit_ex_equiv": profit_ex_equiv,
                 "profit_per_10k_gold": profit_per_10k_gold,
                 "profit_per_10k_gold_chaos": profit_per_10k_gold_chaos})

    if pct > 500:
        return {**base, "level": "warn", "banner": "OCR 오독 의심 · 확인",
                "reason": f"마진 {pct:+.0f}%는 소수점 누락 가능성이 커요."}
    if restore_notes:
        # 소수점 복원은 추정이다 — GO로 확정하지 않고 반드시 WARN + ⚠ OCR 보정 행 표시로 멈춘다
        return {**base, "level": "warn", "banner": OCR_REPAIR_BANNER,
                "reason": " · ".join(restore_notes) + " — "
                          + _restore_eye_hint(buy_restore_notes, sell_restore_notes)}
    if base["stale"]:
        return {**base, "level": "stale", "banner": "오래된 가격 · 재캡처",
                "reason": f"가격 나이 {base['age_sec']:.0f}초, 캡처 간격 {base['gap_sec']:.0f}초."}
    if profit_ex_equiv is None:
        return {**base, "level": "warn", "banner": "환율 일부 누락 · 확인",
                "reason": "엑잘 환산 환율이 없어 수익·골드 기준 판정을 못 해요."}

    profit_ok_go = profit_ex_equiv >= cfg.go_profit_ex
    if profit_ok_go and gold_per_div is not None and gold_per_div <= cfg.go_gold_per_div:
        level, banner, reason = "go", f"GO · {best['cycle']}바퀴 ({best['cum_items']}개 사기)", None
    elif profit_ex_equiv <= cfg.pass_profit_ex or (gold_per_div is not None and gold_per_div > cfg.pass_gold_per_div):
        level, banner, reason = "pass", "PASS · 골드·수익 미달", None
    else:
        level, banner = "warn", f"애매 · {best['cycle']}바퀴 확인"
        if gold_per_div is None:
            reason = ("환전 골드 미추정(—) — GO 판정 보류" if gold is None
                      else "1디 환산 불가 — 골드 기준 보류")
        else:
            reason = None
    return {**base, "level": level, "banner": banner, "reason": _with_missing_note(reason)}
