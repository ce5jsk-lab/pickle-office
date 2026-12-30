"""divcheck v3 [낚시] (Maker sniper) 순수 계산 모듈.

기존 스캘핑 엔진(`engine.evaluate`)과 독립된, OCR 호가 행만 받아 계산하는 순수 함수 모음.
화면(Tkinter)·OCR·git 에 의존하지 않는다.

화폐 교환 "시장 비율" 팝업의 각 행(left:right)은 어느 방향의 창이든
  "보유 아이템 1개당 요청 화폐 = left / right"
로 읽는다 (요청 화폐 = 팝업 왼쪽 '요청 아이템', 보유 아이템 = 오른쪽 '보유 아이템').
  - 정방향 창 (요청=화폐, 보유=템): `1:5` → 1개=0.20단위화폐(1단위=5개)
    `1.50:1` → 1개=1.50단위화폐 (고가 템은 X:1 로 표시) — 두 표기 모두 left/right 로 통일.
  - 역방향 창 (요청=템, 보유=화폐): `3.25:1` → 1화폐에 3.25개 (left=아이템, right=화폐)
  로 읽어야 한다. `div_inverted=True` / `ch_inverted=True` 로 표시하면
    - 정규화 가격: per_item(단위화폐/개) = right/left, items_per_unit(개/단위화폐) = left/right
    - 게임 창의 위→아래 정렬 기준은 언제나 원문 비율 left/right 높은 순(view_ratio)
    - 화면에 보이는 원문 ratio_text(`3.25:1`)는 그대로 유지한다.

[낚시] 양방향 (2026-12-30 확장) — F2 = 매수 대기 창, F3 = 즉각 매도벽 창
  - F2(`div_rows`)는 "내가 buy_cur 로 item 을 1틱 앞 1등에 걸어 사려는 호가 사다리",
    F3(`ch_rows`)는 "사자마자 item 을 sell_cur 로 즉시 던질 매수벽".
  - buy_cur / sell_cur 는 신성한 오브 · 카오스 오브 · 엑잘티드 오브 중 창 라벨(캡처 메타)에
    등장하는 기축 화폐로 자동 판별한다. 메타가 없으면(직접 호출·구버전 호출) 기존 호환을 위해
    F2=신성한 오브, F3=카오스 오브 로 본다.
  - 네 방향 모두 지원: DIV→템→CH(기존), CH→템→DIV, CH→템→CH, DIV→템→DIV (EX 조합 포함).
  - 품목(item)이 양쪽 캡처에서 불일치하거나 기축 화폐가 전혀 없으면 level='blocked' 로 막는다.
  - 기존 DIV→템→CH 호출의 banner_lines[0..4]·notes·필드 이름·값은 100% 그대로 유지한다.

[낚시] 계산 규칙
1. F3 즉각 매도벽: sell_cur/개 가격이 높은 순(= 시장 위→아래)으로 보며 재고가
   CH_WALL_MIN_STOCK(100) 이상인 첫 행 = "콘크리트 벽". 없으면(전부 얇으면) 최고 호가를
   쓰고 fallback=True 로 표시한다. 최고 호가(top)도 따로 남겨 투명하게 보여 준다.
2. F2 매수 대기 호가 사다리에서 후보 벽을 고른다:
   - primary("콘크리트 벽 앞") : 재고가 DIV_WALL_MIN_STOCK(20) 이상인 첫 행
     (앞줄이 얇으면 건너뜀). 없으면 첫 행.
   - secondary : primary 바로 아래 행 하나 (있으면).
   - beat_top("현재 1위 제치기") : 사다리 맨 위 1위 행(재고 무관)을 **엄격히 더 높은 단가**로
     제치는 최소 정수 주문(strict_front_items). 얇은 앞줄을 건너뛴 "콘크리트 벽 앞"과
     라벨을 분리하고, 적자면 "1위 제치면 적자(-X.X%)"로 정직하게 표시한다.
3. 각 후보 벽과 예산 b(buy_cur 단위)에 대해 정수 아이템 조합 (items, b)을 만든다:
   벽의 비율 W = items_per_unit(개/단위화폐).
   n = floor(b*W) → n/b <= W (벽과 같거나 벽보다 앞 = 개당 가격이 아주 조금 더 비쌈).
   b*W 가 정수면 n 은 벽과 정확히 동률(tie):
     - 한 개 줄인 n-1 이 벽 대비 TIE_STEP_MAX_REL(기본 5%) 이내로만 낮아지면
       엄격히 앞(n-1, tie_wall=False)을 고른다.  예: 벽 1:5, 5D → 24개 (4.80:1)
     - 소액 예산이라 n-1 이 너무 크게 떨어지면(예: 벽 1:1.20, 5D → 5개=1.00:1, -17%)
       억지로 낮추지 않고 벽 비율 그대로 동률(tie_wall=True)로 둔다. 예: 6개 (1.20:1)
   - beat_top 은 동률을 허용하지 않고 항상 n-1 (엄격히 앞)을 쓴다.
4. 각 옵션의 수익:
   - buy_cur == sell_cur (CH→템→CH 등): API 환율 없이 순수 매도총액 - 매수총액.
   - buy_cur != sell_cur: 직접 시장 쌍 환율(1D=카 · 1D=엑 · 1카=엑)로 동일 단위 비교,
     실질 환율(실질 1D=XX카)도 notes 에 표시.
   - profit_buy  = 수취(buy_cur 환산) - 원가(buy_cur)
   - profit_chaos = (개당 매도카오스 - 개당 원가카오스) × items
   - profit_div   = DIV 기준 순수익 (DIV↔CH/EX 환율이 있으면)
   - roi_pct      = profit_buy / 예산 × 100
   - gold_est     = items×fee(item) + 예상매도수령×fee(sell_cur)
   - profit_per_10k_gold = profit_buy / gold_est × 10000
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

from engine import (
    CHAOS_NAME, DIVINE_NAME, EXALTED_NAME, SUPPORTED_CURRENCIES, canonical_currency,
)
from gold_fees import gold_fee, resolve_fees_arg

BASE_CURRENCY_NAMES = (DIVINE_NAME, CHAOS_NAME, EXALTED_NAME)

# 예산 프리셋 — buy_cur 에 따라 자동 선택한다.
MAKER_DEFAULT_BUDGETS = (5, 10, 20)               # 신성한 오브 매수 (D)
MAKER_DEFAULT_BUDGETS_CH = (100, 200, 400)        # 카오스 오브 매수 (카)
MAKER_DEFAULT_BUDGETS_EX = (1000, 2000, 5000)     # 엑잘티드 오브 매수 (엑)
MAKER_DEFAULT_BUDGETS_BY_CUR = {
    DIVINE_NAME: MAKER_DEFAULT_BUDGETS,
    CHAOS_NAME: MAKER_DEFAULT_BUDGETS_CH,
    EXALTED_NAME: MAKER_DEFAULT_BUDGETS_EX,
}

# 화면 표기용 약어/단위 — DIV 는 기존 표기(D) 유지, CH=카, EX=엑
CURRENCY_TAGS = {DIVINE_NAME: "DIV", CHAOS_NAME: "CH", EXALTED_NAME: "EX"}
BUDGET_UNITS = {DIVINE_NAME: "D", CHAOS_NAME: "카", EXALTED_NAME: "엑"}

CH_WALL_MIN_STOCK = 100     # CH 확정 벽으로 볼 최소 재고
DIV_WALL_MIN_STOCK = 20     # 매수 대기 벽으로 볼 최소 재고 (더 얇은 앞줄은 건너뜀)
TIE_STEP_MAX_REL = 0.05     # 동률 대신 1개 줄여 엄격히 앞설 수 있는 최대 비율 하락폭(5%)

_RATIO_STR_RE = re.compile(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")
_KST = timezone(timedelta(hours=9))


def _cur_unit(cur: str | None) -> str:
    """예산·수익 표시 단위: 신성한 오브→D · 카오스 오브→카 · 엑잘티드 오브→엑."""
    return BUDGET_UNITS.get(cur or "", "D")


def default_budgets_for(buy_cur: str | None) -> tuple[int, ...]:
    """buy_cur 에 맞는 기본 예산 프리셋."""
    return MAKER_DEFAULT_BUDGETS_BY_CUR.get(buy_cur or "", MAKER_DEFAULT_BUDGETS)


@dataclass(frozen=True)
class MakerRow:
    left: float
    right: float
    stock: int | None = None
    is_lt: bool = False
    inverted: bool = False   # True = 팝업이 '템 ← 화폐' 역방향 (left=템, right=화폐)

    @property
    def ratio_text(self) -> str:
        """화면에 보이는 원문 비율(left:right) — 역방향이어도 그대로 유지한다."""
        def _f(v: float) -> str:
            return str(int(v)) if float(v).is_integer() else f"{v:g}"
        return f"{_f(self.left)}:{_f(self.right)}"

    @property
    def view_ratio(self) -> float:
        """원문 비율 left/right (= 요청/보유) — 게임 창의 위→아래 정렬 기준(높은 순)."""
        if self.left <= 0 or self.right <= 0:
            return 0.0
        return self.left / self.right

    @property
    def per_item(self) -> float:
        """보유 아이템 1개당 요청 화폐 가격. 정방향=left/right, 역방향=right/left."""
        if self.left <= 0 or self.right <= 0:
            return 0.0
        return (self.right / self.left) if self.inverted else (self.left / self.right)

    @property
    def items_per_unit(self) -> float:
        """요청 화폐 1개당 아이템 개수. 정방향=right/left, 역방향=left/right."""
        if self.left <= 0 or self.right <= 0:
            return 0.0
        return (self.left / self.right) if self.inverted else (self.right / self.left)


# ---------------------------------------------------------------------------
# 캡처 라벨 판별 (기축 화폐·방향·품목명)
# ---------------------------------------------------------------------------

def maker_capture_currency(meta) -> tuple[str | None, bool | None, str]:
    """[낚시] 캡처 라벨에서 기축 화폐와 팝업 방향을 판별한다 (F2·F3 양방향 공용).

    반환: (currency | None, inverted | None, 오류 안내문)
      - 한쪽에만 기축 화폐(신성한/카오스/엑잘티드 오브)가 있고 다른 쪽이 템이면
        (화폐 정식명, inverted, "") — 정방향(화폐가 요청=왼쪽)이면 False, 역방향(템←화폐)이면 True.
      - 화폐가 전혀 없거나(기축 화폐 미검출), 양쪽 다 화폐이거나, 지원 밖 화폐만 있으면
        (None, None, 안내문).
    """
    req_raw = (getattr(meta, "request_item", "") or "").strip()
    hold_raw = (getattr(meta, "hold_item", "") or "").strip()
    req = canonical_currency(req_raw)
    hold = canonical_currency(hold_raw)
    req_base = req if req in BASE_CURRENCY_NAMES else ""
    hold_base = hold if hold in BASE_CURRENCY_NAMES else ""
    req_cur = req in SUPPORTED_CURRENCIES
    hold_cur = hold in SUPPORTED_CURRENCIES
    if req_base and not hold_cur:
        return req_base, False, ""
    if hold_base and not req_cur:
        return hold_base, True, ""
    if req_cur or hold_cur:
        return None, None, (
            f"기축 화폐(신성한/카오스/엑잘티드 오브)와 템의 교환 창이 아니거나 지원하지 않는 화폐예요 "
            f"(요청 '{req_raw}' · 보유 '{hold_raw}')."
        )
    return None, None, "기축 화폐(신성한/카오스/엑잘티드 오브)를 라벨에서 찾지 못했어요."


def maker_capture_orientation(kind: str, meta) -> tuple[bool | None, str]:
    """[낚시] 캡처 라벨의 팝업 방향 판정 → (inverted, 오류 안내문). (구버전 호환 · 고정 화폐)

    kind='div' 기대 창: '신성한 오브 ← 템'(정방향) 또는 '템 ← 신성한 오브'(역방향)
    kind='ch'  기대 창: '카오스 오브 ← 템'(정방향) 또는 '템 ← 카오스 오브'(역방향)
      - 정방향: 요청 아이템이 기대 화폐 → (False, "")
      - 역방향: 보유 아이템이 기대 화폐이고 요청 아이템은 화폐가 아닌 일반 템 → (True, "")
      - 그 외(다른 화폐·화폐끼리 교환·라벨 미판독)는 (None, 안내문) → 저장·계산하지 않는다.
    """
    expected = DIVINE_NAME if kind == "div" else CHAOS_NAME
    req_raw = (getattr(meta, "request_item", "") or "").strip()
    hold_raw = (getattr(meta, "hold_item", "") or "").strip()
    req = canonical_currency(req_raw)
    hold = canonical_currency(hold_raw)
    if req == expected:
        if hold in SUPPORTED_CURRENCIES:
            return None, f"보유 아이템이 '{hold_raw}'로 읽혔어요. 화폐 교환이 아닌 템 창에서 눌러 주세요."
        return False, ""
    if hold == expected and req and req not in SUPPORTED_CURRENCIES:
        return True, ""
    if req in SUPPORTED_CURRENCIES:
        return None, f"요청 아이템이 '{req_raw}'로 읽혔어요."
    if hold in SUPPORTED_CURRENCIES:
        return None, f"보유 아이템이 '{hold_raw}'로 읽혔어요."
    return None, "요청·보유 아이템 라벨을 읽지 못했어요."


def maker_item_name(meta) -> str:
    """[낚시] 품목명 자동 채움 — 요청·보유 중 화폐(신성한/카오스/엑잘티드 등)가 아닌 쪽.

    역방향 창('승리의 운명 ← 신성한 오브')이면 요청 아이템이 품목명이 된다.
    """
    for raw in (getattr(meta, "request_item", "") or "", getattr(meta, "hold_item", "") or ""):
        s = raw.strip()
        if s and canonical_currency(s) not in SUPPORTED_CURRENCIES:
            return s
    return ""


def _norm_item(name: str) -> str:
    return re.sub(r"\s+", "", str(name or "")).casefold()


# ---------------------------------------------------------------------------
# 환율 (기축 화폐 3종 사이 · 직접 시장 쌍 우선, 없으면 DIV 기준 교차 유도)
# ---------------------------------------------------------------------------

def exchange_rate(from_cur: str | None, to_cur: str | None,
                  rate_chaos_per_div: float | None = None,
                  rate_div_ex: float | None = None,
                  rate_chaos_per_ex: float | None = None) -> float | None:
    """1 from_cur = N to_cur 환율. 같은 화폐면 1.0. 표에 없는 화폐·환율 없음이면 None.

    직접 시장 쌍: 1D=카(rate_chaos_per_div) · 1D=엑(rate_div_ex) · 1카=엑(rate_chaos_per_ex).
    직접 쌍이 없으면 1D=카 와 1D=엑(또는 1카=엑)으로 교차 유도한다.
    """
    if not from_cur or not to_cur:
        return None
    if from_cur == to_cur:
        return 1.0
    r = _to_positive_float(rate_chaos_per_div)
    de = _to_positive_float(rate_div_ex)
    ce = _to_positive_float(rate_chaos_per_ex)
    pair = {
        (DIVINE_NAME, CHAOS_NAME): r,
        (CHAOS_NAME, DIVINE_NAME): (1.0 / r) if r else None,
        (DIVINE_NAME, EXALTED_NAME): de,
        (EXALTED_NAME, DIVINE_NAME): (1.0 / de) if de else None,
        (CHAOS_NAME, EXALTED_NAME): ce,
        (EXALTED_NAME, CHAOS_NAME): (1.0 / ce) if ce else None,
    }
    v = pair.get((from_cur, to_cur))
    if v:
        return v
    # 교차 유도
    if r and de and {from_cur, to_cur} == {CHAOS_NAME, EXALTED_NAME}:
        return (de / r) if from_cur == CHAOS_NAME else (r / de)
    if r and ce:
        if from_cur == DIVINE_NAME and to_cur == EXALTED_NAME:
            return r * ce
        if from_cur == EXALTED_NAME and to_cur == DIVINE_NAME:
            return 1.0 / (r * ce)
    return None


# ---------------------------------------------------------------------------
# 입력 정규화 (engine.Row · glyph_ocr dict · 튜플 · 문자열 · 불량 행 방어)
# ---------------------------------------------------------------------------

def _to_positive_float(v) -> float | None:
    if isinstance(v, bool) or v is None:
        return None
    try:
        f = float(str(v).replace(",", "").strip()) if isinstance(v, str) else float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(f) or f <= 0:
        return None
    return f


def _to_stock(v) -> int | None:
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, str):
        s = v.replace(",", "").strip()
        if not s:
            return None
        try:
            return int(float(s))
        except ValueError:
            return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(f):
        return None
    return int(f)


def _coerce_one(item, inverted: bool = False) -> MakerRow | None:
    """Row / MakerRow / dict / ('1:5', 141) / (1, 5, 141) / '1:5 (141)' → MakerRow. 불량은 None."""
    if item is None:
        return None
    inv = bool(inverted)
    if isinstance(item, MakerRow):
        left, right, stock, is_lt = item.left, item.right, item.stock, item.is_lt
        inv = bool(item.inverted) or inv
    elif isinstance(item, str):
        s = item.strip()
        m = _RATIO_STR_RE.search(s)
        if not m:
            return None
        left = _to_positive_float(m.group(1))
        right = _to_positive_float(m.group(2))
        m_stock = re.search(r"\d[\d,]*", s[m.end():])
        stock = _to_stock(m_stock.group(0)) if m_stock else None
        is_lt = s.startswith("<") or s.startswith("〈")
    elif isinstance(item, dict):
        left = _to_positive_float(item.get("left"))
        right = _to_positive_float(item.get("right"))
        raw_stock = item.get("stock")
        if raw_stock is None:
            raw_stock = item.get("stock_units")
        stock = _to_stock(raw_stock)
        is_lt = bool(item.get("is_lt", False))
        inv = bool(item.get("inverted", inv))
    elif isinstance(item, (tuple, list)):
        if len(item) == 2 and isinstance(item[0], str):
            s = item[0].strip()
            m = _RATIO_STR_RE.search(s)
            if not m:
                return None
            left = _to_positive_float(m.group(1))
            right = _to_positive_float(m.group(2))
            stock = _to_stock(item[1])
            is_lt = s.startswith("<") or s.startswith("〈")
        elif len(item) >= 2:
            left = _to_positive_float(item[0])
            right = _to_positive_float(item[1])
            stock = _to_stock(item[2]) if len(item) >= 3 else None
            is_lt = bool(item[3]) if len(item) >= 4 else False
        else:
            return None
    else:
        # engine.Row 등 duck typing
        left = _to_positive_float(getattr(item, "left", None))
        right = _to_positive_float(getattr(item, "right", None))
        stock = _to_stock(getattr(item, "stock", None))
        is_lt = bool(getattr(item, "is_lt", False))
        inv = bool(getattr(item, "inverted", inv))
    if left is None or right is None:
        return None
    return MakerRow(left=left, right=right, stock=stock, is_lt=is_lt, inverted=inv)


def coerce_rows(rows: Iterable[Any] | None, include_lt: bool = False,
                inverted: bool = False) -> list[MakerRow]:
    """호가 행 목록을 MakerRow 로 정리한다. '<' 숨김 행은 기본 제외, 불량 행은 조용히 버린다.

    inverted=True 면 이 목록이 '템 ← 화폐' 역방향 창에서 읽힌 행임을 표시한다.
    """
    out: list[MakerRow] = []
    if rows is None:
        return out
    try:
        items = list(rows)
    except TypeError:
        return out
    for item in items:
        r = _coerce_one(item, inverted=inverted)
        if r is None:
            continue
        if r.is_lt and not include_lt:
            continue
        out.append(r)
    return out


def serialize_rows(rows: Iterable[Any] | None) -> list[dict]:
    """captures.jsonl 기록용 행 직렬화 ('<' 행 포함, 원래 순서 유지)."""
    out = []
    for r in coerce_rows(rows, include_lt=True):
        out.append({
            "ratio": r.ratio_text,
            "left": round(r.left, 6),
            "right": round(r.right, 6),
            "stock": int(r.stock) if r.stock is not None else None,
            "is_lt": bool(r.is_lt),
            "inverted": bool(r.inverted),
        })
    return out


# ---------------------------------------------------------------------------
# 벽 선택
# ---------------------------------------------------------------------------

def _ladder(rows) -> list[MakerRow]:
    """창 위→아래 순서(원문 비율 request/hold 높은 순) · 재고 > 0 인 행만."""
    usable = [r for r in coerce_rows(rows) if r.stock is not None and r.stock > 0]
    usable.sort(key=lambda r: (r.view_ratio, r.stock or 0), reverse=True)
    return usable


def select_ch_wall(rows, min_stock: int = CH_WALL_MIN_STOCK):
    """F3 즉각 매도 창 호가에서 확정 벽과 최고 호가를 고른다.

    반환: (wall | None, top | None, fallback: bool)
      - wall: sell_cur/개 높은 순(창 위→아래)으로 보며 재고 >= min_stock 인 첫 행.
      - 없으면 최고 호가 top 을 벽으로 쓰되 fallback=True.
    """
    usable = _ladder(rows)
    if not usable:
        return None, None, False
    top = usable[0]
    wall = next((r for r in usable if (r.stock or 0) >= min_stock), None)
    if wall is None:
        return top, top, True
    return wall, top, False


def select_div_walls(rows, min_stock: int = DIV_WALL_MIN_STOCK):
    """F2 매수 대기 호가 사다리에서 후보 벽 목록을 고른다.

    반환: (walls: list[MakerRow], skipped_front: list[MakerRow])
      - 창 위→아래 순서.
      - primary: 재고 >= min_stock 인 첫 행 (얇은 앞줄은 건너뜀). 없으면 첫 행.
      - secondary: primary 바로 아래 행 하나 (있으면).
    """
    usable = _ladder(rows)
    if not usable:
        return [], []
    idx = next((i for i, r in enumerate(usable) if (r.stock or 0) >= min_stock), 0)
    walls = [usable[idx]]
    if idx + 1 < len(usable):
        walls.append(usable[idx + 1])
    return walls, usable[:idx]


# ---------------------------------------------------------------------------
# 벽 앞 정수 조합 · 수익 계산
# ---------------------------------------------------------------------------

def front_items(div_cost: int, wall_items_per_div: float,
                tie_step_max_rel: float = TIE_STEP_MAX_REL) -> tuple[int | None, bool]:
    """벽 비율(items_per_unit) 바로 앞(또는 동률) 정수 아이템 수와 tie 여부.

    - n = floor(b*W) → n/b <= W (벽과 같거나 벽보다 앞 = 개당 가격이 아주 조금 비쌈).
    - b*W 가 정수면 n 은 벽과 정확히 동률: n-1 이 벽 대비 tie_step_max_rel 이내면 엄격히 앞(n-1).
      너무 크게 떨어지면(소액 예산) 벽 비율 그대로 동률(tie=True).
    반환: (items | None, tie_wall)
    """
    try:
        d = float(div_cost)
        w = float(wall_items_per_div)
    except (TypeError, ValueError):
        return None, False
    if not (math.isfinite(d) and math.isfinite(w)) or d <= 0 or w <= 0:
        return None, False
    exact = d * w
    n_floor = int(math.floor(exact + 1e-9))
    if n_floor < 1:
        return None, False
    if abs(exact - round(exact)) <= 1e-6:
        n_tie = int(round(exact))
        n_strict = n_tie - 1
        if n_strict >= 1 and (w - n_strict / d) / w <= tie_step_max_rel + 1e-12:
            return n_strict, False
        return n_tie, True
    return n_floor, False


def strict_front_items(budget: int, wall_items_per_unit: float) -> int | None:
    """'현재 1위 제치기' — 1위 벽을 **엄격히 더 높은 단가**로 제치는 최소 정수 아이템 수.

    동률(tie)을 허용하지 않는다: b*W 가 정수면 무조건 1개 줄인다(n-1).
    n/b < W  ⇔  개당 가격 b/n > 벽의 per_item (더 비싸게 불러 앞자리 1등을 먹는다).
    예산이 너무 작아 n>=1 이 안 되면 None.
    """
    try:
        b = float(budget)
        w = float(wall_items_per_unit)
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(b) and math.isfinite(w)) or b <= 0 or w <= 0:
        return None
    exact = b * w
    n = int(math.floor(exact + 1e-9))
    if abs(exact - round(exact)) <= 1e-6:
        n = int(round(exact)) - 1
    return n if n >= 1 else None


def ratio_label(items: int, div_cost: int, wall_div_per_item: float | None = None) -> str:
    """주문 비율 라벨 — 시장 호가 방향을 따른다.

    - 벽이 '1:X' (개당 1단위화폐 미만)이면 아이템/단위화폐 표기: 24←5D → '4.80:1'
    - 벽이 'X:1' (개당 1단위화폐 이상)이면 단위화폐/개 표기: 3←5D → '1.67:1'
    """
    if items <= 0 or div_cost <= 0:
        return "—"
    if wall_div_per_item is not None and wall_div_per_item >= 1.0:
        return f"{div_cost / items:.2f}:1"
    return f"{items / div_cost:.2f}:1"


def _make_option(wall: MakerRow, budget: int, items: int, tie_wall: bool,
                 *,
                 sell_price: float | None,
                 buy_cur: str,
                 sell_cur: str,
                 rate_chaos_per_div: float | None = None,
                 rate_div_ex: float | None = None,
                 rate_chaos_per_ex: float | None = None,
                 fee_item: int | None = None,
                 fee_sell: int | None = None,
                 role: str = "primary") -> dict:
    """예산 1개에 대한 옵션 dict. (필드 이름은 구버전 DIV→템→CH 호환을 위해 유지)"""
    bu = _cur_unit(buy_cur)
    ipd = items / budget
    dpi = budget / items
    opt = {
        "role": role,
        "wall_ratio": wall.ratio_text,
        "wall_items_per_div": round(wall.items_per_unit, 6),   # items per buy_cur (구버전 필드명)
        "wall_div_per_item": round(wall.per_item, 6),          # buy_cur per item (구버전 필드명)
        "wall_stock": int(wall.stock or 0),
        "budget_div": int(budget),
        "div_cost": int(budget),
        "budget_cur": buy_cur,
        "budget_unit": bu,
        "buy_cur": buy_cur,
        "sell_cur": sell_cur,
        "items": int(items),
        "items_per_div": round(ipd, 6),
        "div_per_item": round(dpi, 6),
        "ratio_label": ratio_label(items, budget, wall.per_item),
        "tie_wall": bool(tie_wall),
        "strict_front": not bool(tie_wall),
        "chaos_per_item": None,
        "sell_ch_per_item": None,
        "sell_per_item": round(sell_price, 4) if sell_price is not None else None,
        "profit_chaos": None,
        "profit_div": None,
        "profit_buy": None,
        "profit_sell": None,
        "roi_pct": None,
        "effective_rate_chaos_per_div": None,
        "gold_est": None,              # 예상 환전 골드 = items×fee(item) + 예상매도수령×fee(sell_cur)
        "profit_per_10k_gold": None,   # 1만골드당 수익(buy_cur) = profit_buy / gold_est × 10000
    }
    buy_to_sell = exchange_rate(buy_cur, sell_cur, rate_chaos_per_div, rate_div_ex, rate_chaos_per_ex)
    buy_chaos = exchange_rate(buy_cur, CHAOS_NAME, rate_chaos_per_div, rate_div_ex, rate_chaos_per_ex)
    sell_chaos = exchange_rate(sell_cur, CHAOS_NAME, rate_chaos_per_div, rate_div_ex, rate_chaos_per_ex)
    rate_r = _to_positive_float(rate_chaos_per_div)

    if sell_price is not None and sell_price > 0:
        # --- 같은/다른 화폐 공통: buy_cur 기준 순수익 ---
        if buy_to_sell is not None and buy_to_sell > 0:
            revenue_buy = items * sell_price / buy_to_sell
            profit_buy = revenue_buy - budget
            profit_sell = items * sell_price - budget * buy_to_sell
            opt["profit_buy"] = round(profit_buy, 4)
            opt["profit_sell"] = round(profit_sell, 4)
            opt["roi_pct"] = round(profit_buy / budget * 100.0, 2)
        # --- 카오스·디바인 기준 병기 (구버전 필드) ---
        cpi = (dpi * buy_chaos) if buy_chaos is not None else None
        spi = (sell_price * sell_chaos) if sell_chaos is not None else None
        if cpi is not None:
            opt["chaos_per_item"] = round(cpi, 4)
        if spi is not None:
            opt["sell_ch_per_item"] = round(spi, 4)
        if cpi is not None and spi is not None:
            profit_ch = (spi - cpi) * items
            opt["profit_chaos"] = round(profit_ch, 4)
            if rate_r is not None:
                opt["profit_div"] = round(profit_ch / rate_r, 4)
        if opt["profit_div"] is None:
            if buy_cur == DIVINE_NAME and opt["profit_buy"] is not None:
                opt["profit_div"] = opt["profit_buy"]
            elif sell_cur == DIVINE_NAME and opt["profit_sell"] is not None:
                opt["profit_div"] = opt["profit_sell"]
        # --- 실질 환율 (DIV↔CH 경로) ---
        if buy_cur == DIVINE_NAME and sell_cur == CHAOS_NAME:
            opt["effective_rate_chaos_per_div"] = round((items * sell_price) / budget, 4)
        elif buy_cur == CHAOS_NAME and sell_cur == DIVINE_NAME:
            opt["effective_rate_chaos_per_div"] = round(budget / (items * sell_price), 4)
    # --- 골드 수수료 (받는 1개당 고정) ---
    if fee_item is not None and fee_sell is not None and sell_price is not None:
        gold_est = items * fee_item + items * sell_price * fee_sell
        opt["gold_est"] = int(round(gold_est))
        if opt.get("profit_buy") is not None and gold_est > 0:
            opt["profit_per_10k_gold"] = round(opt["profit_buy"] / gold_est * 10000.0, 3)
    return opt


# ---------------------------------------------------------------------------
# 표시 포맷
# ---------------------------------------------------------------------------

def _fmt_price(v: float) -> str:
    s = f"{float(v):.2f}".rstrip("0").rstrip(".")
    if "." not in s:
        s += ".0"
    return s


def _fmt_rate(v: float) -> str:
    return f"{float(v):.2f}"


def _profit_tail(opt: dict, u: str) -> str:
    """' / +1.99D' 같은 수익 꼬리 — DIV 매수는 기존 그대로, 다른 화폐는 DIV 병기."""
    p = opt.get("profit_buy")
    if p is None:
        p = opt.get("profit_div")
    roi = opt.get("roi_pct")
    if roi is None or p is None:
        return ""
    s = f", {roi:+.1f}% / {p:+.2f}{u}"
    pd = opt.get("profit_div")
    if u != "D" and pd is not None and opt.get("buy_cur") != opt.get("sell_cur"):
        s += f" · {pd:+.2f}D"
    return s


def format_option_line(opt: dict | None, budget: int | None = None) -> str:
    """예산 행 한 줄: '5D: 24←5D (4.80:1, +39.9% / +1.99D)' · '100카: 9←100카 (11.11:1, +32.4% / +32.36카 · +2.42D)'"""
    b = int(budget if budget is not None else ((opt or {}).get("div_cost") or 0))
    u = (opt or {}).get("budget_unit") or "D"
    if not opt:
        return f"{b}{u}: —"
    txt = f"{b}{u}: {opt['items']}←{opt['div_cost']}{u} ({opt['ratio_label']}"
    txt += _profit_tail(opt, u)
    return txt + ")"


def format_beat_line(opt: dict | None, budget: int, top_row: MakerRow, buy_cur: str) -> str:
    """'현재 1위 제치기' 예산 행 한 줄.

    - 정상: '1위(11.1카) 제치기 100카: 9개←100카 (11.11:1, +32.4% / +32.36카 · +2.42D)'
    - 적자: '1위(0.91D) 제치면 적자(-7.8%) 5D: 5개←5D (1.00:1, -7.8% / -0.39D)'
    - 수익 미상: '1위(0.20D) 제치기 5D: 24개←5D (4.80:1)'
    - 예산 부족: '1위(11.1카) 제치기 100카: 불가(예산 부족)'
    """
    u = _cur_unit(buy_cur)
    b = int(budget)
    price = f"{_fmt_price(top_row.per_item)}{u}"
    head = f"1위({price})"
    if not opt:
        return f"{head} 제치기 {b}{u}: 불가(예산 부족)"
    roi = opt.get("roi_pct")
    if roi is not None and roi < 0:
        head += f" 제치면 적자({roi:+.1f}%)"
    else:
        head += " 제치기"
    body = f"{b}{u}: {opt['items']}개←{b}{u} ({opt['ratio_label']}"
    body += _profit_tail(opt, u)
    return f"{head} {body})"


# ---------------------------------------------------------------------------
# [낚시] 내 단가 (수동 매수 체결 단가) 재계산 — Tk·OCR 없이 도는 순수 함수
# ---------------------------------------------------------------------------

def parse_manual_price(raw) -> float | None:
    """입력칸 값(문자열/숫자) → 0보다 큰 유한한 단가. 비었거나 불량(0·음수·문자)이면 None(자동 모드)."""
    if isinstance(raw, bool) or raw is None:
        return None
    if isinstance(raw, str):
        s = raw.replace(",", "").strip()
        if not s:
            return None
        try:
            f = float(s)
        except ValueError:
            return None
    else:
        try:
            f = float(raw)
        except (TypeError, ValueError):
            return None
    if not math.isfinite(f) or f <= 0:
        return None
    return f


def _fmt_signed2(v: float) -> str:
    """부호 있는 소수 둘째 자리(+10.63 / -1.37) — 10.125 같은 .xx5 를 반올림(사사오입) 처리."""
    eps = 1e-9 if v >= 0 else -1e-9
    return f"{v + eps:+.2f}"


def evaluate_manual_buy_price(analysis: dict | None, manual_price) -> dict | None:
    """[낚시] '내 단가' — 실제 매수 체결 단가(1개당 buy_cur)로 다시 계산한 수익.

    - manual_price 가 None·0·음수·비숫자면 None (자동 모드 — 기존 동작 그대로).
    - 현재 F3 확정 매도단가(analysis['ch']['wall_ch_per_item']) · 환율(rate_chaos_per_div /
      rate_div_ex / rate_chaos_per_ex) · 고정 골드(fee_item · fee_sell)를 그대로 쓰고,
      buy_cur 예산 프리셋(analysis['budgets'])마다 floor(budget / 내 단가) 정수 수량의
      총 수익 · 총 골드 · 1만골드당 수익을 계산한다.
    - buy_cur == sell_cur 이면 환율 없이 순수 차익, 다르면 기존 환율을 적용하고 실질 환율
      (1D=XX카)도 notes 에 남긴다.

    반환 dict: ok · price · price_text · buy_cur/sell_cur · buy_unit/sell_unit · sell_price ·
      sell_in_buy · profit_per_item · roi_pct · headline · lines · by_budget ·
      effective_rate_chaos_per_div · notes · warnings
    """
    price = parse_manual_price(manual_price)
    if price is None or not isinstance(analysis, dict):
        return None
    if analysis.get("level") == "blocked":
        return None
    buy_c = analysis.get("buy_cur")
    sell_c = analysis.get("sell_cur")
    if buy_c not in BASE_CURRENCY_NAMES or sell_c not in BASE_CURRENCY_NAMES:
        return None
    buy_u = _cur_unit(buy_c)
    sell_u = _cur_unit(sell_c)
    price_txt = f"{_fmt_price(price)}{buy_u}"
    ch_info = analysis.get("ch") or {}
    sell_price = _to_positive_float(ch_info.get("wall_ch_per_item"))
    rate_r = _to_positive_float(analysis.get("rate_chaos_per_div"))
    rate_de = _to_positive_float(analysis.get("rate_div_ex"))
    rate_ce = _to_positive_float(analysis.get("rate_chaos_per_ex"))
    out: dict = {
        "ok": False,
        "price": price,
        "price_text": price_txt,
        "buy_cur": buy_c,
        "sell_cur": sell_c,
        "buy_unit": buy_u,
        "sell_unit": sell_u,
        "sell_price": sell_price,
        "sell_in_buy": None,
        "profit_per_item": None,
        "roi_pct": None,
        "headline": "",
        "lines": [],
        "by_budget": {},
        "effective_rate_chaos_per_div": None,
        "notes": [],
        "warnings": [],
    }
    if sell_price is None:
        msg = f"내 단가 {price_txt}: 매도벽(F3) 미확인 — 계산 불가"
        out["lines"] = [f"⚠ {msg}"]
        out["warnings"] = [msg]
        return out
    buy_to_sell = exchange_rate(buy_c, sell_c, rate_r, rate_de, rate_ce)
    if buy_to_sell is None or buy_to_sell <= 0:
        label = _pair_rate_label(buy_c, sell_c)
        msg = f"내 단가 {price_txt}: {label} 환율 미확정 — 계산 불가"
        out["lines"] = [f"⚠ {msg}"]
        out["warnings"] = [msg]
        return out

    # 개당 매도 수취를 buy_cur 로 환산 (= sell_price / (1 buy_cur = buy_to_sell sell_cur))
    sell_in_buy = sell_price / buy_to_sell
    profit_item = sell_in_buy - price
    roi = profit_item / price * 100.0
    headline = f"내 단가 {price_txt}: 개당 {_fmt_signed2(profit_item)}{buy_u} ({roi:+.1f}%)"

    profit_sell_item = sell_price - price * buy_to_sell
    # DIV 기준 개당 순수익 (기존 옵션과 같은 규칙)
    profit_div_item = None
    if buy_c == DIVINE_NAME:
        profit_div_item = profit_item
    elif sell_c == DIVINE_NAME:
        profit_div_item = profit_sell_item
    else:
        buy_chaos = exchange_rate(buy_c, CHAOS_NAME, rate_r, rate_de, rate_ce)
        sell_chaos = exchange_rate(sell_c, CHAOS_NAME, rate_r, rate_de, rate_ce)
        if buy_chaos is not None and sell_chaos is not None and rate_r is not None:
            profit_div_item = (sell_price * sell_chaos - price * buy_chaos) / rate_r

    fee_item = analysis.get("fee_item")
    fee_sell = analysis.get("fee_sell")

    def _budget_line(bi: int, n: int, p_buy: float, p_roi: float, gold: int | None,
                     p10k: float | None) -> str:
        seg = f"내 단가 {bi}{buy_u}: {n}개 → {_fmt_signed2(p_buy)}{buy_u} ({p_roi:+.1f}%)"
        if gold is not None:
            seg += f" · 골드 {gold:,}"
            if p10k is not None:
                seg += f" ({_fmt_signed2(p10k)}{buy_u})"
        return seg

    lines = [headline]
    by_budget: dict = {}
    for b in analysis.get("budgets") or []:
        try:
            bi = int(b)
        except (TypeError, ValueError):
            continue
        if bi <= 0:
            continue
        n = int(math.floor(bi / price + 1e-9))
        if n < 1:
            by_budget[bi] = None
            lines.append(f"내 단가 {bi}{buy_u}: 불가(예산 부족)")
            continue
        cost = n * price
        p_buy = n * profit_item
        p_roi = p_buy / cost * 100.0
        gold_est = None
        p10k = None
        if fee_item is not None and fee_sell is not None:
            gold_est = int(round(n * fee_item + n * sell_price * fee_sell))
            if gold_est > 0:
                p10k = p_buy / gold_est * 10000.0
        entry = {
            "budget": bi,
            "budget_unit": buy_u,
            "items": n,
            "cost": round(cost, 4),
            "revenue_buy": round(n * sell_in_buy, 4),
            "profit_buy": round(p_buy, 4),
            "profit_sell": round(n * profit_sell_item, 4),
            "profit_div": round(n * profit_div_item, 4) if profit_div_item is not None else None,
            "roi_pct": round(p_roi, 2),
            "gold_est": gold_est,
            "profit_per_10k_gold": round(p10k, 3) if p10k is not None else None,
        }
        entry["line"] = _budget_line(bi, n, p_buy, p_roi, gold_est, p10k)
        by_budget[bi] = entry
        lines.append(entry["line"])

    # 실질 환율 (DIV↔CH 경로만 · 내 단가 기준 손익분기 환율)
    if {buy_c, sell_c} == {DIVINE_NAME, CHAOS_NAME}:
        eff = (price / sell_price) if buy_c == CHAOS_NAME else (sell_price / price)
        out["effective_rate_chaos_per_div"] = round(eff, 4)
        if rate_r is not None:
            out["notes"].append(f"내 단가 기준 실질 1D={eff:.2f}카 (시장 {rate_r:.2f}카)")
        else:
            out["notes"].append(f"내 단가 기준 실질 1D={eff:.2f}카")

    out.update({
        "ok": True,
        "sell_in_buy": round(sell_in_buy, 4),
        "profit_per_item": round(profit_item, 4),
        "roi_pct": round(roi, 2),
        "headline": headline,
        "lines": lines,
        "by_budget": by_budget,
    })
    return out


def _has_negative_roi(by_budget: dict, b_list: list[int]) -> bool:
    for b in b_list:
        ob = by_budget.get(b)
        if ob is None:
            ob = by_budget.get(str(b))
        if isinstance(ob, dict) and ob.get("roi_pct") is not None and ob["roi_pct"] < 0:
            return True
    return False


# ---------------------------------------------------------------------------
# 메인 분석
# ---------------------------------------------------------------------------

def _parse_budget_list(budgets, buy_cur: str) -> list[int]:
    defaults = list(default_budgets_for(buy_cur))
    if budgets is None:
        return defaults
    b_list: list[int] = []
    try:
        raw_budgets = list(budgets)
    except TypeError:
        raw_budgets = defaults
    for b in raw_budgets:
        try:
            bi = int(b)
        except (TypeError, ValueError):
            continue
        if bi > 0 and bi not in b_list:
            b_list.append(bi)
    b_list.sort()
    return b_list or defaults


def _pair_rate_label(buy_cur: str, sell_cur: str) -> str:
    pair = {buy_cur, sell_cur}
    if pair == {DIVINE_NAME, CHAOS_NAME}:
        return "1디=카"
    if pair == {DIVINE_NAME, EXALTED_NAME}:
        return "1디=엑"
    if pair == {CHAOS_NAME, EXALTED_NAME}:
        return "1카=엑"
    return f"{_cur_unit(buy_cur)}↔{_cur_unit(sell_cur)}"


def analyze_maker(
    div_rows: Iterable[Any] | None,
    ch_rows: Iterable[Any] | None,
    rate_chaos_per_div: float | None = None,
    budgets: Iterable[int] | None = None,
    item_note: str = "",
    ch_min_stock: int = CH_WALL_MIN_STOCK,
    div_min_stock: int = DIV_WALL_MIN_STOCK,
    tie_step_max_rel: float = TIE_STEP_MAX_REL,
    div_inverted: bool = False,
    ch_inverted: bool = False,
    div_meta: Any = None,
    ch_meta: Any = None,
    gold_fees: Any = None,
    buy_cur: str | None = None,
    sell_cur: str | None = None,
    rate_div_ex: float | None = None,
    rate_chaos_per_ex: float | None = None,
    manual_buy_price: float | str | None = None,
) -> dict:
    """[낚시] 분석 전체. 어떤 입력에도 예외를 던지지 않고 level/ok/warnings 로 상태를 알린다.

    F2(div_rows) = 매수 대기 창(내가 buy_cur 로 item 을 1틱 앞 1위에 걸어 사려는 사다리)
    F3(ch_rows)  = 즉각 매도 창(사자마자 item 을 sell_cur 로 즉시 던질 벽)

    - buy_cur / sell_cur: 캡처 라벨 메타(div_meta/ch_meta)에서 기축 화폐(신성한/카오스/엑잘티드 오브)를
      자동 판별한다. 메타가 없는 구버전 호출은 F2=신성한 오브 · F3=카오스 오브 로 본다(기존 호환).
      명시 인자(buy_cur/sell_cur)가 주어지면 그것이 우선한다.
    - div_meta / ch_meta: 캡처 라벨(CaptureMeta)이 있으면 방향(inverted)을 다시 판정하고,
      품목 불일치·기축 화폐 미검출 캡처는 level='blocked' 로 막는다.
    - budgets: None 이면 buy_cur 프리셋(DIV [5,10,20] · CH [100,200,400] · EX [1000,2000,5000]).
    - rate_chaos_per_div = 1디=카, rate_div_ex = 1디=엑, rate_chaos_per_ex = 1카=엑.
      buy_cur == sell_cur 이면 환율 없이 순수 차익으로 계산한다.
    - gold_fees: None 이면 poe2/dicts/gold_fees.json 자동 로드, dict 면 그 표를 쓴다 ({} 면 연동 끔).
      gold_est = items×fee(item) + (items×매도단가)×fee(sell_cur).
    - level: 'ok' (F2 후보 벽·F3 벽·필요 환율 모두 있음) | 'warn' (일부 누락, 부분 결과)
           | 'blocked' (F2 호가 없음·캡처 방향/화폐/품목 오류 — 계산 불가)
    - manual_buy_price: '내 단가' — 실제 매수 체결 단가(1개당 buy_cur). >0 이면 그 단가로
      개당 순익·수익률·예산별 체결 수량/총 수익/총 골드/1만골드당 수익을 다시 계산해
      result['manual'] 에 담고, 그 줄을 box_lines·banner_lines 맨 위(배너 첫줄 다음)에 끼워 넣는다.
      None·0·음수·비숫자면 기존 결과와 100% 동일(manual=None).
    """
    rate = _to_positive_float(rate_chaos_per_div)
    rate_de = _to_positive_float(rate_div_ex)
    rate_ce = _to_positive_float(rate_chaos_per_ex)
    div_inv = bool(div_inverted)
    ch_inv = bool(ch_inverted)
    div_item = maker_item_name(div_meta) if div_meta is not None else ""
    ch_item = maker_item_name(ch_meta) if ch_meta is not None else ""

    # ---- 1) 기축 화폐·방향 자동 판별 ----
    if div_meta is not None:
        cur, inv, err = maker_capture_currency(div_meta)
        if cur is None:
            return _blocked_result(
                f"매수 대기(F2) 캡처 확인 필요 — {err} F2는 기축 화폐 ↔ 템 창에서 눌러 주세요.",
                rate=rate, budgets=budgets, item_note=item_note, div_rows=div_rows, ch_rows=ch_rows,
                div_inv=div_inv, ch_inv=ch_inv, sell_cur_hint=None)
        div_inv = bool(inv)
        buy_c = cur
    else:
        buy_c = DIVINE_NAME
    if ch_meta is not None:
        cur, inv, err = maker_capture_currency(ch_meta)
        if cur is None:
            return _blocked_result(
                f"즉각 매도(F3) 캡처 확인 필요 — {err} F3는 기축 화폐 ↔ 템 창에서 눌러 주세요.",
                rate=rate, budgets=budgets, item_note=item_note, div_rows=div_rows, ch_rows=ch_rows,
                div_inv=div_inv, ch_inv=ch_inv, buy_cur_hint=buy_c)
        ch_inv = bool(inv)
        sell_c = cur
    else:
        sell_c = CHAOS_NAME
    if buy_cur is not None:
        bc = canonical_currency(str(buy_cur))
        if bc not in BASE_CURRENCY_NAMES:
            return _blocked_result(
                f"매수 화폐 확인 필요 — '{buy_cur}'는 기축 화폐(신성한/카오스/엑잘티드 오브)가 아니에요.",
                rate=rate, budgets=budgets, item_note=item_note, div_rows=div_rows, ch_rows=ch_rows,
                div_inv=div_inv, ch_inv=ch_inv, buy_cur_hint="", sell_cur_hint=sell_c)
        buy_c = bc
    if sell_cur is not None:
        sc = canonical_currency(str(sell_cur))
        if sc not in BASE_CURRENCY_NAMES:
            return _blocked_result(
                f"매도 화폐 확인 필요 — '{sell_cur}'는 기축 화폐(신성한/카오스/엑잘티드 오브)가 아니에요.",
                rate=rate, budgets=budgets, item_note=item_note, div_rows=div_rows, ch_rows=ch_rows,
                div_inv=div_inv, ch_inv=ch_inv, buy_cur_hint=buy_c, sell_cur_hint="")
        sell_c = sc
    # ---- 2) 품목 불일치 ----
    if div_item and ch_item and _norm_item(div_item) != _norm_item(ch_item):
        return _blocked_result(
            f"품목 불일치 — F2 '{div_item}' ↔ F3 '{ch_item}' 가 서로 다른 품목이에요. 같은 품목의 두 창을 캡처해 주세요.",
            rate=rate, budgets=budgets, item_note=item_note, div_rows=div_rows, ch_rows=ch_rows,
            div_inv=div_inv, ch_inv=ch_inv, buy_cur_hint=buy_c, sell_cur_hint=sell_c)

    b_list = _parse_budget_list(budgets, buy_c)
    div_all = coerce_rows(div_rows, include_lt=True, inverted=div_inv)
    ch_all = coerce_rows(ch_rows, include_lt=True, inverted=ch_inv)

    usable = _ladder(div_all)
    top_row = usable[0] if usable else None
    wall_rows, skipped = select_div_walls(div_all, div_min_stock)
    ch_wall_row, ch_top_row, ch_fallback = select_ch_wall(ch_all, ch_min_stock)
    sell_price = ch_wall_row.per_item if ch_wall_row is not None else None

    buy_tag = CURRENCY_TAGS.get(buy_c, "DIV")
    sell_tag = CURRENCY_TAGS.get(sell_c, "CH")
    buy_u = _cur_unit(buy_c)
    sell_u = _cur_unit(sell_c)

    buy_to_sell = exchange_rate(buy_c, sell_c, rate, rate_de, rate_ce)
    buy_chaos = exchange_rate(buy_c, CHAOS_NAME, rate, rate_de, rate_ce)

    # 골드 수수료 표: 받는 1개당 고정 골드. 품목명은 입력칸(item_note) → 캡처 라벨의 비화폐 쪽 순으로 쓴다.
    fees = resolve_fees_arg(gold_fees)
    fee_item_name = (item_note or "").strip() or div_item or ch_item
    fee_item = gold_fee(fee_item_name, fees) if fees and fee_item_name else None
    fee_sell = gold_fee(sell_c, fees) if fees else None

    warnings: list[str] = []
    notes: list[str] = []
    if not wall_rows:
        if buy_c == DIVINE_NAME:
            warnings.append("DIV 대기 호가 없음 — '신성한 오브 ← 템' 또는 '템 ← 신성한 오브' 창을 F2로 캡처")
        else:
            warnings.append(f"{buy_tag} 매수 대기 호가 없음 — '{buy_c} ← 템' 또는 '템 ← {buy_c}' 창을 F2로 캡처")
    if ch_wall_row is None:
        if sell_c == CHAOS_NAME:
            warnings.append("CH 매도 벽 미확인 — '카오스 오브 ← 템' 또는 '템 ← 카오스 오브' 창을 F3로 캡처")
        else:
            warnings.append(f"{sell_tag} 즉각 매도벽 미확인 — '{sell_c} ← 템' 또는 '템 ← {sell_c}' 창을 F3로 캡처")
    elif ch_fallback:
        warnings.append(f"{sell_tag} 벽 재고가 모두 얇음({int(ch_wall_row.stock or 0):,}개) — 최고 호가 기준")
    if (ch_wall_row is not None and ch_top_row is not None
            and ch_top_row is not ch_wall_row
            and abs(ch_top_row.per_item - ch_wall_row.per_item) > 1e-9):
        top_label = "최저호가" if ch_inv else "최고호가"
        notes.append(
            f"{sell_tag} {top_label} {_fmt_price(ch_top_row.per_item)}{sell_u} ({int(ch_top_row.stock or 0):,}개) "
            f"→ 콘크리트 벽 {_fmt_price(ch_wall_row.per_item)}{sell_u} 기준"
        )
    if wall_rows and buy_to_sell is None:
        warnings.append(f"{_pair_rate_label(buy_c, sell_c)} 환율 미확정 — ⚙ 설정 또는 ↻ 새로고침")
    if skipped:
        notes.append("앞줄 얇아 건너뜀: " + " · ".join(
            f"{r.ratio_text} ({int(r.stock or 0)}개)" for r in skipped))
    # 실질 환율 (DIV↔CH 경로일 때만) — 원가·매도 벽 단가 기준(정수 반올림 전)
    if wall_rows and sell_price is not None and buy_to_sell is not None and rate is not None:
        wp = wall_rows[0].per_item
        if wp > 0 and sell_price > 0:
            if buy_c == DIVINE_NAME and sell_c == CHAOS_NAME:
                eff = sell_price / wp
                notes.append(f"실질 1D={eff:.2f}카 (시장 {rate:.2f}카)")
            elif buy_c == CHAOS_NAME and sell_c == DIVINE_NAME:
                eff = wp / sell_price
                notes.append(f"실질 1D={eff:.2f}카 (시장 {rate:.2f}카)")

    def _build_options(wr: MakerRow, role: str, strict: bool = False):
        opts: list[dict] = []
        by_b: dict[int, dict | None] = {}
        for b in b_list:
            if strict:
                n = strict_front_items(b, wr.items_per_unit)
                tie = False
            else:
                n, tie = front_items(b, wr.items_per_unit, tie_step_max_rel)
            if n is None:
                by_b[b] = None
                continue
            opt = _make_option(
                wr, b, n, tie,
                sell_price=sell_price, buy_cur=buy_c, sell_cur=sell_c,
                rate_chaos_per_div=rate, rate_div_ex=rate_de, rate_chaos_per_ex=rate_ce,
                fee_item=fee_item, fee_sell=fee_sell, role=role,
            )
            opts.append(opt)
            by_b[b] = opt
        return opts, by_b

    wall_entries: list[dict] = []
    for wi, wr in enumerate(wall_rows):
        role = "primary" if wi == 0 else "secondary"
        opts, by_b = _build_options(wr, role)
        wall_entries.append({
            "role": role,
            "wall_ratio": wr.ratio_text,
            "wall_items_per_div": round(wr.items_per_unit, 6),
            "wall_div_per_item": round(wr.per_item, 6),
            "wall_stock": int(wr.stock or 0),
            "inverted": div_inv,
            "options": [o for o in opts if o is not None],
            "by_budget": by_b,
        })

    primary = wall_entries[0] if wall_entries else None

    # ---- 현재 1위 제치기 (strict front of top row) ----
    beat_entry: dict | None = None
    beat_by_b: dict[int, dict | None] = {}
    beat_matches_primary = False
    if top_row is not None:
        beat_opts, beat_by_b = _build_options(top_row, "beat_top", strict=True)
        if primary is not None:
            beat_matches_primary = (
                primary["wall_ratio"] == top_row.ratio_text
                and int(primary["wall_stock"]) == int(top_row.stock or 0)
            )
            if beat_matches_primary:
                for b in b_list:
                    po = _by_budget(primary, b)
                    bo = beat_by_b.get(b)
                    if bo is None and po is None:
                        continue
                    if bo is None or po is None or int(bo["items"]) != int(po["items"]):
                        beat_matches_primary = False
                        break
        beat_entry = {
            "wall_ratio": top_row.ratio_text,
            "wall_price": round(top_row.per_item, 6),
            "wall_items_per_unit": round(top_row.items_per_unit, 6),
            "wall_stock": int(top_row.stock or 0),
            "is_skipped_thin": bool(skipped) and any(
                s.ratio_text == top_row.ratio_text and int(s.stock or 0) == int(top_row.stock or 0)
                for s in skipped),
            "same_as_primary": bool(
                primary is not None
                and primary["wall_ratio"] == top_row.ratio_text
                and int(primary["wall_stock"]) == int(top_row.stock or 0)
            ),
            "matches_primary": bool(beat_matches_primary),
            "by_budget": beat_by_b,
            "options": [o for o in beat_opts if o is not None],
        }

    # ---- 골드 수수료 한 줄 (품목명이 있는데 표에 없으면 '미확인'으로 정직 표시) ----
    gold_note = None
    if primary is not None and fee_item_name and fees:
        if fee_item is None or fee_sell is None:
            gold_note = f"환전 골드 미확인 — gold_fees.json에 수록되지 않은 품목/화폐 ({fee_item_name})"
        else:
            segs = []
            for b in b_list:
                ob = _by_budget(primary, b)
                if not isinstance(ob, dict) or ob.get("gold_est") is None:
                    continue
                p10k = ob.get("profit_per_10k_gold")
                segs.append(f"{b}{buy_u} {ob['gold_est']:,}" + (f" ({p10k:+.2f}{buy_u})" if p10k is not None else ""))
            if segs:
                gold_note = "환전 골드 " + " · ".join(segs) + " · 괄호=1만골드당 수익"
    if gold_note:
        notes.insert(0, gold_note)

    # ---- 배너·박스 문구 ----
    if ch_wall_row is not None:
        ch_txt = f"{_fmt_price(ch_wall_row.per_item)}{sell_u} (벽 {int(ch_wall_row.stock or 0):,}개)"
    else:
        ch_txt = "—"
    if buy_c == sell_c:
        rate_txt = f"동일 화폐({buy_u}) — 환율 불필요"
    elif {buy_c, sell_c} == {DIVINE_NAME, CHAOS_NAME}:
        rate_txt = f"1D={_fmt_rate(rate)}카" if rate is not None else "1D=—카"
    elif {buy_c, sell_c} == {DIVINE_NAME, EXALTED_NAME}:
        rate_txt = f"1D={_fmt_rate(rate_de)}엑" if rate_de is not None else "1D=—엑"
    else:
        rate_txt = f"1카={_fmt_rate(rate_ce)}엑" if rate_ce is not None else "1카=—엑"
    banner: list[str] = [f"{sell_tag} 확정: {ch_txt} | {rate_txt}"]

    budget_lines: list[str] = []
    next_line: str | None = None
    if primary is not None:
        for b in b_list:
            line = format_option_line(_by_budget(primary, b), b)
            budget_lines.append(line)
            banner.append(line)
        if len(wall_entries) > 1:
            sec = wall_entries[1]
            first_b = b_list[0]
            next_line = f"다음 벽 {sec['wall_ratio']} · " + format_option_line(_by_budget(sec, first_b), first_b)
            banner.append(next_line)
    else:
        banner.append("⚠ " + (warnings[0] if warnings else "분석 불가"))

    # 1위 제치기 줄 — 콘크리트 벽 앞과 라벨로 분리한다
    beat_lines: list[str] = []
    if beat_entry is not None and top_row is not None:
        compact_ok = (beat_matches_primary and not _has_negative_roi(beat_by_b, b_list)
                      and not any(beat_by_b.get(b) is None for b in b_list))
        if compact_ok:
            segs = []
            for b in b_list:
                ob = beat_by_b.get(b)
                seg = f"{b}{buy_u} {ob['items']}개←{b}{buy_u} ({ob['ratio_label']}"
                if ob.get("roi_pct") is not None:
                    seg += f", {ob['roi_pct']:+.1f}%"
                segs.append(seg + ")")
            beat_lines.append(
                f"1위({_fmt_price(top_row.per_item)}{buy_u}) 제치기 = 콘크리트 벽 {primary['wall_ratio']} 앞: "
                + " · ".join(segs))
        else:
            for b in b_list:
                beat_lines.append(format_beat_line(beat_by_b.get(b), b, top_row, buy_c))

    if beat_lines:
        banner.extend(beat_lines)

    # UI 박스용 줄 — 콘크리트 벽 앞 섹션 라벨을 붙여 1위 제치기와 헷갈리지 않게 한다
    box_lines: list[str] = []
    if primary is not None:
        box_lines.append(f"콘크리트 벽 {primary['wall_ratio']} ({primary['wall_stock']:,}개) 앞")
        box_lines.extend(budget_lines)
        if next_line:
            box_lines.append(next_line)
    box_lines.extend(beat_lines)

    if not wall_rows:
        level, ok = "blocked", False
    elif ch_wall_row is None or buy_to_sell is None:
        level, ok = "warn", True
    else:
        level, ok = "ok", True

    result = {
        "ok": ok,
        "level": level,
        "mode": "maker",
        "item_note": (item_note or "").strip(),
        "buy_cur": buy_c,
        "sell_cur": sell_c,
        "buy_unit": buy_u,
        "sell_unit": sell_u,
        "direction": f"{buy_tag} → 템 → {sell_tag}",
        "same_currency": buy_c == sell_c,
        "rate_chaos_per_div": rate,
        "rate_div_ex": rate_de,
        "rate_chaos_per_ex": rate_ce,
        "rate_ok": buy_to_sell is not None,
        "budgets": b_list,
        "div_inverted": div_inv,
        "ch_inverted": ch_inv,
        "ch": {
            "wall_ch_per_item": round(ch_wall_row.per_item, 6) if ch_wall_row is not None else None,
            "wall_stock": int(ch_wall_row.stock or 0) if ch_wall_row is not None else None,
            "wall_ratio": ch_wall_row.ratio_text if ch_wall_row is not None else "",
            "top_ch_per_item": round(ch_top_row.per_item, 6) if ch_top_row is not None else None,
            "top_stock": int(ch_top_row.stock or 0) if ch_top_row is not None else None,
            "top_ratio": ch_top_row.ratio_text if ch_top_row is not None else "",
            "fallback": bool(ch_fallback),
            "inverted": ch_inv,
            "cur": sell_c,
            "rows": serialize_rows(ch_all),
        },
        "div": {
            "rows": serialize_rows(div_all),
            "inverted": div_inv,
            "cur": buy_c,
            "primary_wall": wall_entries[0] if wall_entries else None,
            "secondary_wall": wall_entries[1] if len(wall_entries) > 1 else None,
            "skipped_front": [
                {"ratio": r.ratio_text, "stock": int(r.stock or 0), "div_per_item": round(r.per_item, 6)}
                for r in skipped
            ],
        },
        "walls": wall_entries,
        "primary_by_budget": (dict(primary["by_budget"]) if primary else {}),
        "options": [o for w in wall_entries for o in w["options"]],
        "beat_top": beat_entry,
        "warnings": warnings,
        "notes": notes,
        "gold_note": gold_note,
        "banner_lines": banner,
        "box_lines": box_lines,
        "fee_item": fee_item,
        "fee_sell": fee_sell,
        "manual": None,
    }
    # ---- 내 단가(수동 매수 체결 단가) 재계산 ----
    manual = evaluate_manual_buy_price(result, manual_buy_price)
    if manual is not None:
        result["manual"] = manual
        mlines = [str(x) for x in (manual.get("lines") or [])]
        if mlines:
            result["box_lines"] = mlines + list(result["box_lines"])
            blines = list(result["banner_lines"])
            result["banner_lines"] = ([blines[0]] + mlines + blines[1:]) if blines else mlines
        if manual.get("notes"):
            result["notes"] = list(result["notes"]) + list(manual["notes"])
    return result


def _blocked_result(msg: str, *, rate, budgets, item_note, div_rows, ch_rows,
                    div_inv: bool, ch_inv: bool,
                    buy_cur_hint: str | None = None, sell_cur_hint: str | None = None) -> dict:
    """[낚시] 캡처 방향·화폐·품목 오류 — 계산 불가(blocked) 결과를 표준 구조로 돌려준다."""
    div_c = coerce_rows(div_rows, include_lt=True, inverted=bool(div_inv))
    ch_c = coerce_rows(ch_rows, include_lt=True, inverted=bool(ch_inv))
    buy_c = buy_cur_hint if buy_cur_hint in BASE_CURRENCY_NAMES else None
    sell_c = sell_cur_hint if sell_cur_hint in BASE_CURRENCY_NAMES else None
    b_list: list[int] = []
    if budgets is not None:
        try:
            raw_budgets = list(budgets)
        except TypeError:
            raw_budgets = []
        for b in raw_budgets:
            try:
                bi = int(b)
            except (TypeError, ValueError):
                continue
            if bi > 0 and bi not in b_list:
                b_list.append(bi)
        b_list.sort()
    buy_u = _cur_unit(buy_c)
    sell_u = _cur_unit(sell_c)
    direction = (f"{CURRENCY_TAGS.get(buy_c, '?')} → 템 → {CURRENCY_TAGS.get(sell_c, '?')}"
                 if buy_c and sell_c else "")
    return {
        "ok": False,
        "level": "blocked",
        "mode": "maker",
        "item_note": (item_note or "").strip(),
        "buy_cur": buy_c,
        "sell_cur": sell_c,
        "buy_unit": buy_u,
        "sell_unit": sell_u,
        "direction": direction,
        "same_currency": bool(buy_c and sell_c and buy_c == sell_c),
        "rate_chaos_per_div": rate,
        "rate_div_ex": None,
        "rate_chaos_per_ex": None,
        "rate_ok": False,
        "budgets": b_list,
        "div_inverted": bool(div_inv),
        "ch_inverted": bool(ch_inv),
        "ch": {
            "wall_ch_per_item": None, "wall_stock": None, "wall_ratio": "",
            "top_ch_per_item": None, "top_stock": None, "top_ratio": "",
            "fallback": False, "inverted": bool(ch_inv), "cur": sell_c,
            "rows": serialize_rows(ch_c),
        },
        "div": {
            "rows": serialize_rows(div_c), "inverted": bool(div_inv), "cur": buy_c,
            "primary_wall": None, "secondary_wall": None, "skipped_front": [],
        },
        "walls": [],
        "primary_by_budget": {},
        "options": [],
        "beat_top": None,
        "warnings": [msg],
        "notes": [],
        "gold_note": None,
        "banner_lines": [f"⚠ {msg}"],
        "box_lines": [],
        "fee_item": None,
        "fee_sell": None,
        "manual": None,
    }


def _by_budget(wall_entry: dict, budget: int) -> dict | None:
    """wall_entry['by_budget'] 에서 예산 키(문자열/정수 모두) 옵션을 꺼낸다."""
    by = wall_entry.get("by_budget") or {}
    if budget in by:
        return by[budget]
    return by.get(str(budget))


# ---------------------------------------------------------------------------
# [공유] captures.jsonl 레코드
# ---------------------------------------------------------------------------

def kst_iso_now() -> str:
    """KST ISO-8601 타임스탬프 (예: 2026-12-29T18:52:31+09:00)."""
    return datetime.now(_KST).isoformat(timespec="seconds")


_OPTION_KEYS = (
    "budget_div", "items", "div_cost", "ratio_label", "items_per_div", "div_per_item",
    "tie_wall", "chaos_per_item", "sell_ch_per_item", "profit_chaos", "profit_div", "roi_pct",
    "gold_est", "profit_per_10k_gold",
    "budget_cur", "budget_unit", "buy_cur", "sell_cur", "sell_per_item",
    "profit_buy", "profit_sell", "effective_rate_chaos_per_div",
)


def _record_option(o: dict) -> dict:
    return {k: o.get(k) for k in _OPTION_KEYS}


def build_capture_record(analysis: dict | None, item_note: str | None = None,
                         timestamp: str | None = None) -> dict:
    """[공유] 버튼이 captures.jsonl 한 줄로 남길 레코드 (순수 dict, JSON 직렬화 가능)."""
    a = analysis if isinstance(analysis, dict) else {}
    ch = a.get("ch") or {}
    walls = []
    for w in a.get("walls") or []:
        walls.append({
            "role": w.get("role", ""),
            "wall_ratio": w.get("wall_ratio", ""),
            "wall_items_per_div": w.get("wall_items_per_div"),
            "wall_div_per_item": w.get("wall_div_per_item"),
            "wall_stock": w.get("wall_stock"),
            "options": [_record_option(o) for o in (w.get("options") or []) if isinstance(o, dict)],
        })
    bt = a.get("beat_top")
    beat_rec = None
    if isinstance(bt, dict):
        beat_rec = {
            "wall_ratio": bt.get("wall_ratio"),
            "wall_price": bt.get("wall_price"),
            "wall_stock": bt.get("wall_stock"),
            "is_skipped_thin": bt.get("is_skipped_thin"),
            "matches_primary": bt.get("matches_primary"),
            "options": [_record_option(o) for o in (bt.get("options") or []) if isinstance(o, dict)],
        }
    note = item_note if item_note is not None else (a.get("item_note") or "")
    manual = a.get("manual")
    manual_rec = None
    if isinstance(manual, dict) and manual.get("ok"):
        manual_rec = {
            "price": manual.get("price"),
            "buy_unit": manual.get("buy_unit"),
            "sell_in_buy": manual.get("sell_in_buy"),
            "profit_per_item": manual.get("profit_per_item"),
            "roi_pct": manual.get("roi_pct"),
            "headline": manual.get("headline"),
            "effective_rate_chaos_per_div": manual.get("effective_rate_chaos_per_div"),
            "by_budget": [
                {k: e.get(k) for k in ("budget", "items", "cost", "profit_buy", "roi_pct",
                                       "gold_est", "profit_per_10k_gold")}
                for e in (manual.get("by_budget") or {}).values() if isinstance(e, dict)
            ],
        }
    return {
        "timestamp": timestamp or kst_iso_now(),
        "mode": "maker",
        "item_note": str(note or "").strip(),
        "buy_cur": a.get("buy_cur"),
        "sell_cur": a.get("sell_cur"),
        "direction": a.get("direction"),
        "rate_chaos_per_div": a.get("rate_chaos_per_div"),
        "div_inverted": bool(a.get("div_inverted", False)),
        "ch_inverted": bool(a.get("ch_inverted", False)),
        "div_rows": (a.get("div") or {}).get("rows", []),
        "ch_rows": ch.get("rows", []),
        "ch_wall": {
            "ch_per_item": ch.get("wall_ch_per_item"),
            "stock": ch.get("wall_stock"),
            "ratio": ch.get("wall_ratio"),
        },
        "ch_top": {
            "ch_per_item": ch.get("top_ch_per_item"),
            "stock": ch.get("top_stock"),
            "ratio": ch.get("top_ratio"),
        },
        "recommendations": walls,
        "beat_top": beat_rec,
        "manual": manual_rec,
        "banner_lines": a.get("banner_lines") or [],
        "warnings": a.get("warnings") or [],
    }
