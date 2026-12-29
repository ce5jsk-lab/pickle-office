"""divcheck v3 [낚시] (Maker sniper) 순수 계산 모듈.

기존 스캘핑 엔진(`engine.evaluate`)과 독립된, OCR 호가 행만 받아 계산하는 순수 함수 모음.
화면(Tkinter)·OCR·git 에 의존하지 않는다.

화폐 교환 "시장 비율" 팝업의 각 행(left:right)은 어느 방향의 창이든
  "보유 아이템 1개당 요청 화폐 = left / right"
로 읽는다 (요청 화폐 = 팝업 왼쪽 '요청 아이템', 보유 아이템 = 오른쪽 '보유 아이템').
  - DIV 대기 창 (요청=신성한 오브, 보유=템): `1:5` → 1개=0.20디(1디=5개)
    `1.50:1` → 1개=1.50디 (고가 템은 X:1 로 표시) — 두 표기 모두 left/right 로 통일된다.
  - CH 매도 창 (요청=카오스 오브, 보유=템): `5:1` → 1개=5카, `17.67:1` → 1개=17.67카,
    `1:5` → 1개=0.2카(=1카에 5개).

[낚시] 방향 뒤집힘 (역방향 창)
  사용자가 팝업을 반대 방향으로 캡처할 수 있다: `템 ← 신성한 오브`(요청=템, 보유=신성한 오브) 또는
  `템 ← 카오스 오브`(요청=템, 보유=카오스 오브). 이때 원문 비율 left:right 는
    - DIV 역방향: left = 아이템 개수, right = 디바인 개수 → `3.25:1` = 1디에 3.25개
    - CH  역방향: left = 아이템 개수, right = 카오스 개수 → `4:1`   = 1카에 4개
  로 읽어야 한다. `div_inverted=True` / `ch_inverted=True` 로 표시하면
    - 정규화 가격: per_item(단위화폐/개) = right/left, items_per_unit(개/단위화폐) = left/right
    - 게임 창의 위→아래 정렬 기준은 언제나 원문 비율 left/right 높은 순(view_ratio)
    - 화면에 보이는 원문 ratio_text(`3.25:1`)는 그대로 유지한다.

[낚시] 계산 규칙
1. CH 매도 호가에서 "콘크리트 벽"을 확정 매도가로 고른다:
   카오스/개 가격이 높은 순으로 보며 재고가 CH_WALL_MIN_STOCK 이상인 첫 행.
   그런 행이 없으면(전부 얇으면) 최고 호가를 쓰고 fallback=True 로 표시한다.
   최고 호가(top)도 따로 남겨 "더 비싼 얇은 호가"를 투명하게 보여 준다.
2. DIV 대기 호가 사다리에서 후보 벽을 고른다:
   개당 가격(디/개) 높은 순(= 시장 위→아래)으로,
   - primary : 재고가 DIV_WALL_MIN_STOCK 이상인 첫 행 (앞줄이 얇으면 건너뜀). 없으면 첫 행.
   - secondary : primary 바로 아래 행 하나 (있으면).
3. 각 후보 벽과 예산 D(디바인, 기본 5·10·20)에 대해 정수 아이템 조합 (items, D)을 만든다:
   벽의 비율 W = items_per_div(= right/left).
   n = floor(D*W) → n/D <= W (벽과 같거나 벽보다 앞 = 개당 가격이 아주 조금 더 비쌈).
   D*W 가 정수면 n 은 벽과 정확히 동률(tie):
     - 한 개 줄인 n-1 이 벽 대비 TIE_STEP_MAX_REL(기본 5%) 이내로만 낮아지면
       엄격히 앞(n-1, tie_wall=False)을 고른다.  예: 벽 1:5, 5D → 24개 (4.80:1)
     - 소액 예산이라 n-1 이 너무 크게 떨어지면(예: 벽 1:1.20, 5D → 5개=1.00:1, -17%)
       억지로 낮추지 않고 벽 비율 그대로 동률(tie_wall=True)로 둔다. 예: 6개 (1.20:1)
4. 각 옵션의 수익(환율 rate_chaos_per_div = 1디=카 기준):
     chaos_per_item = rate * D / n
     profit_chaos   = (sell_ch_per_item - chaos_per_item) * n
     profit_div     = profit_chaos / rate
     roi_pct        = profit_chaos / (D * rate) * 100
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


def maker_capture_orientation(kind: str, meta) -> tuple[bool | None, str]:
    """[낚시] 캡처 라벨의 팝업 방향 판정 → (inverted, 오류 안내문).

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
    """[낚시] 품목명 자동 채움 — 요청·보유 중 기준 화폐(신성한/카오스/엑잘티드 오브)가 아닌 쪽.

    역방향 창('승리의 운명 ← 신성한 오브')이면 요청 아이템이 품목명이 된다.
    """
    for raw in (getattr(meta, "request_item", "") or "", getattr(meta, "hold_item", "") or ""):
        s = raw.strip()
        if s and canonical_currency(s) not in BASE_CURRENCY_NAMES:
            return s
    return ""

MAKER_DEFAULT_BUDGETS = (5, 10, 20)
CH_WALL_MIN_STOCK = 100     # CH 확정 벽으로 볼 최소 재고
DIV_WALL_MIN_STOCK = 20     # DIV 벽으로 볼 최소 재고 (더 얇은 앞줄은 건너뜀)
TIE_STEP_MAX_REL = 0.05     # 동률 대신 1개 줄여 엄격히 앞설 수 있는 최대 비율 하락폭(5%)

_RATIO_STR_RE = re.compile(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")
_KST = timezone(timedelta(hours=9))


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
        """보유 아이템 1개당 요청 화폐(디/카) 가격. 정방향=left/right, 역방향=right/left."""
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

def select_ch_wall(rows, min_stock: int = CH_WALL_MIN_STOCK):
    """CH 매도 호가에서 확정 벽과 최고 호가를 고른다.

    반환: (wall | None, top | None, fallback: bool)
      - wall: 카오스/개 높은 순으로 보며 재고 >= min_stock 인 첫 행.
      - 없으면 최고 호가 top 을 벽으로 쓰되 fallback=True.
    """
    usable = [r for r in coerce_rows(rows) if r.stock is not None and r.stock > 0]
    # 창 위→아래 = 원문 비율(request/hold) 높은 순 (역방향이어도 같은 기준)
    usable.sort(key=lambda r: (r.view_ratio, r.stock or 0), reverse=True)
    if not usable:
        return None, None, False
    top = usable[0]
    wall = next((r for r in usable if (r.stock or 0) >= min_stock), None)
    if wall is None:
        return top, top, True
    return wall, top, False


def select_div_walls(rows, min_stock: int = DIV_WALL_MIN_STOCK):
    """DIV 대기 호가에서 후보 벽 목록을 고른다.

    반환: (walls: list[MakerRow], skipped_front: list[MakerRow])
      - 시장 위→아래 = 디/개 가격 높은 순으로 정렬.
      - primary: 재고 >= min_stock 인 첫 행 (얇은 앞줄은 건너뜀). 없으면 첫 행.
      - secondary: primary 바로 아래 행 하나 (있으면).
    """
    usable = [r for r in coerce_rows(rows) if r.stock is not None and r.stock > 0]
    # 창 위→아래 = 원문 비율(request/hold) 높은 순 (역방향이어도 같은 기준)
    usable.sort(key=lambda r: (r.view_ratio, r.stock or 0), reverse=True)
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
    """벽 비율(items_per_div) 바로 앞(또는 동률) 정수 아이템 수와 tie 여부.

    - n = floor(D*W) → n/D <= W (벽과 같거나 벽보다 앞 = 개당 가격이 아주 조금 비쌈).
    - D*W 가 정수면 n 은 벽과 정확히 동률: n-1 이 벽 대비 tie_step_max_rel 이내면 엄격히 앞(n-1).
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


def ratio_label(items: int, div_cost: int, wall_div_per_item: float | None = None) -> str:
    """주문 비율 라벨 — 시장 호가 방향을 따른다.

    - 벽이 '1:X' (개당 1디 미만)이면 아이템/디 표기: 24←5D → '4.80:1'
    - 벽이 'X:1' (개당 1디 이상)이면 디/개 표기: 3←5D → '1.67:1'
    """
    if items <= 0 or div_cost <= 0:
        return "—"
    if wall_div_per_item is not None and wall_div_per_item >= 1.0:
        return f"{div_cost / items:.2f}:1"
    return f"{items / div_cost:.2f}:1"


def _make_option(wall: MakerRow, div_cost: int, items: int, tie_wall: bool,
                 rate: float | None, sell_ch_per_item: float | None, role: str) -> dict:
    ipd = items / div_cost
    dpi = div_cost / items
    opt = {
        "role": role,
        "wall_ratio": wall.ratio_text,
        "wall_items_per_div": round(wall.items_per_unit, 6),
        "wall_div_per_item": round(wall.per_item, 6),
        "wall_stock": int(wall.stock or 0),
        "budget_div": int(div_cost),
        "div_cost": int(div_cost),
        "items": int(items),
        "items_per_div": round(ipd, 6),
        "div_per_item": round(dpi, 6),
        "ratio_label": ratio_label(items, div_cost, wall.per_item),
        "tie_wall": bool(tie_wall),
        "strict_front": not bool(tie_wall),
        "chaos_per_item": None,
        "sell_ch_per_item": None,
        "profit_chaos": None,
        "profit_div": None,
        "roi_pct": None,
        "gold_est": None,              # 예상 환전 골드 = items×fee(item) + 수취 카오스×fee(카오스 오브)
        "profit_per_10k_gold": None,  # 1만골드당 수익(D) = profit_div / gold_est × 10000
    }
    if rate and rate > 0:
        cpi = dpi * rate
        opt["chaos_per_item"] = round(cpi, 4)
        if sell_ch_per_item is not None and sell_ch_per_item > 0:
            profit_ch = (sell_ch_per_item - cpi) * items
            profit_div = profit_ch / rate
            roi = profit_ch / (div_cost * rate) * 100.0
            opt["sell_ch_per_item"] = round(sell_ch_per_item, 4)
            opt["profit_chaos"] = round(profit_ch, 4)
            opt["profit_div"] = round(profit_div, 4)
            opt["roi_pct"] = round(roi, 2)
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


def format_option_line(opt: dict | None, budget: int | None = None) -> str:
    """'5D: 24←5D (4.80:1, +39.9% / +1.99D)' 형식 한 줄. 수익 정보가 없으면 괄호를 짧게."""
    b = int(budget if budget is not None else ((opt or {}).get("div_cost") or 0))
    if not opt:
        return f"{b}D: —"
    txt = f"{b}D: {opt['items']}←{opt['div_cost']}D ({opt['ratio_label']}"
    if opt.get("roi_pct") is not None and opt.get("profit_div") is not None:
        txt += f", {opt['roi_pct']:+.1f}% / {opt['profit_div']:+.2f}D"
    return txt + ")"


# ---------------------------------------------------------------------------
# 메인 분석
# ---------------------------------------------------------------------------

def analyze_maker(
    div_rows: Iterable[Any] | None,
    ch_rows: Iterable[Any] | None,
    rate_chaos_per_div: float | None = None,
    budgets: Iterable[int] | None = MAKER_DEFAULT_BUDGETS,
    item_note: str = "",
    ch_min_stock: int = CH_WALL_MIN_STOCK,
    div_min_stock: int = DIV_WALL_MIN_STOCK,
    tie_step_max_rel: float = TIE_STEP_MAX_REL,
    div_inverted: bool = False,
    ch_inverted: bool = False,
    div_meta: Any = None,
    ch_meta: Any = None,
    gold_fees: Any = None,
) -> dict:
    """[낚시] 분석 전체. 어떤 입력에도 예외를 던지지 않고 level/ok/warnings 로 상태를 알린다.

    div_inverted / ch_inverted: 팝업을 반대 방향('템 ← 신성한 오브' / '템 ← 카오스 오브')으로 캡처했을 때 True.
    원문 ratio_text 는 그대로 두고, 단위화폐/개 ↔ 개/단위화폐 해석만 뒤집는다 (기본값 False = 기존 동작).
    div_meta / ch_meta: 캡처 라벨(CaptureMeta)이 있으면 방향을 다시 판정하고, 기대 화폐(신성한/카오스 오브)가
    어느 쪽에도 없는 캡처는 level='blocked' 로 막는다 (예: F3를 DIV 역방향 창에서 누른 경우).
    gold_fees: None 이면 poe2/dicts/gold_fees.json 자동 로드, dict 면 그 표를 쓴다 ({} 면 연동 끔).
      품목명(item_note 또는 캡처 라벨의 비화폐 쪽)과 카오스 오브의 받는 1개당 골드가 있으면
      옵션마다 gold_est = items×fee(item) + (items×매도카오스)×fee(카오스 오브) 를 붙인다.
    level: 'ok' (DIV 벽·CH 벽·환율 모두 있음) | 'warn' (일부 누락, 부분 결과)
           | 'blocked' (DIV 대기 호가 없음·캡처 방향/화폐 오류 — 계산 불가)
    """
    rate = _to_positive_float(rate_chaos_per_div)
    div_inv = bool(div_inverted)
    ch_inv = bool(ch_inverted)

    b_list: list[int] = []
    try:
        raw_budgets = list(budgets) if budgets is not None else list(MAKER_DEFAULT_BUDGETS)
    except TypeError:
        raw_budgets = list(MAKER_DEFAULT_BUDGETS)
    for b in raw_budgets:
        try:
            bi = int(b)
        except (TypeError, ValueError):
            continue
        if bi > 0 and bi not in b_list:
            b_list.append(bi)
    b_list.sort()
    if not b_list:
        b_list = list(MAKER_DEFAULT_BUDGETS)

    # 라벨 메타가 주어지면 방향·화폐를 다시 검증한다 (잘못된 창을 캡처했으면 계산을 막는다)
    if div_meta is not None:
        inv, err = maker_capture_orientation("div", div_meta)
        if inv is None:
            return _blocked_orientation_result(
                "div", err, rate=rate, budgets=b_list, item_note=item_note,
                div_rows=div_rows, ch_rows=ch_rows, div_inv=div_inv, ch_inv=ch_inv)
        div_inv = inv
    if ch_meta is not None:
        inv, err = maker_capture_orientation("ch", ch_meta)
        if inv is None:
            return _blocked_orientation_result(
                "ch", err, rate=rate, budgets=b_list, item_note=item_note,
                div_rows=div_rows, ch_rows=ch_rows, div_inv=div_inv, ch_inv=ch_inv)
        ch_inv = inv

    div_all = coerce_rows(div_rows, include_lt=True, inverted=div_inv)
    ch_all = coerce_rows(ch_rows, include_lt=True, inverted=ch_inv)

    ch_wall_row, ch_top_row, ch_fallback = select_ch_wall(ch_all, ch_min_stock)
    wall_rows, skipped = select_div_walls(div_all, div_min_stock)
    sell_ch = ch_wall_row.per_item if ch_wall_row is not None else None

    # 골드 수수료 표: 받는 1개당 고정 골드. 품목명은 입력칸(item_note) → 캡처 라벨의 비화폐 쪽 순으로 쓴다.
    fees = resolve_fees_arg(gold_fees)
    fee_item_name = (item_note or "").strip()
    if not fee_item_name:
        for _meta in (div_meta, ch_meta):
            if _meta is not None:
                fee_item_name = maker_item_name(_meta)
                if fee_item_name:
                    break
    fee_item = gold_fee(fee_item_name, fees) if fees and fee_item_name else None
    fee_chaos = gold_fee(CHAOS_NAME, fees) if fees else None

    warnings: list[str] = []
    notes: list[str] = []
    if not wall_rows:
        warnings.append("DIV 대기 호가 없음 — '신성한 오브 ← 템' 또는 '템 ← 신성한 오브' 창을 F2로 캡처")
    if ch_wall_row is None:
        warnings.append("CH 매도 벽 미확인 — '카오스 오브 ← 템' 또는 '템 ← 카오스 오브' 창을 F3로 캡처")
    elif ch_fallback:
        warnings.append(f"CH 벽 재고가 모두 얇음({int(ch_wall_row.stock or 0):,}개) — 최고 호가 기준")
    if (ch_wall_row is not None and ch_top_row is not None
            and ch_top_row is not ch_wall_row
            and abs(ch_top_row.per_item - ch_wall_row.per_item) > 1e-9):
        top_label = "최저호가" if ch_inv else "최고호가"
        notes.append(
            f"CH {top_label} {_fmt_price(ch_top_row.per_item)}카 ({int(ch_top_row.stock or 0):,}개) "
            f"→ 콘크리트 벽 {_fmt_price(ch_wall_row.per_item)}카 기준"
        )
    if rate is None and wall_rows:
        warnings.append("1디=카 환율 미확정 — ⚙ 설정 또는 ↻ 새로고침")
    if skipped:
        notes.append("앞줄 얇아 건너뜀: " + " · ".join(
            f"{r.ratio_text} ({int(r.stock or 0)}개)" for r in skipped))

    wall_entries: list[dict] = []
    for wi, wr in enumerate(wall_rows):
        role = "primary" if wi == 0 else "secondary"
        opts: list[dict] = []
        by_b: dict[int, dict | None] = {}
        for b in b_list:
            n, tie = front_items(b, wr.items_per_unit, tie_step_max_rel)
            if n is None:
                by_b[b] = None
                opts.append(None)  # type: ignore[arg-type]
                continue
            opt = _make_option(wr, b, n, tie, rate, sell_ch, role)
            if fee_item is not None and fee_chaos is not None and sell_ch is not None:
                gold_est = n * fee_item + n * sell_ch * fee_chaos
                opt["gold_est"] = int(round(gold_est))
                if opt.get("profit_div") is not None and gold_est > 0:
                    opt["profit_per_10k_gold"] = round(opt["profit_div"] / gold_est * 10000.0, 3)
            opts.append(opt)
            by_b[b] = opt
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

    # --- 골드 수수료 한 줄 (품목명이 있는데 표에 없으면 '미확인'으로 정직 표시) ---
    primary = wall_entries[0] if wall_entries else None
    gold_note = None
    if primary is not None and fee_item_name and fees:
        if fee_item is None or fee_chaos is None:
            gold_note = f"환전 골드 미확인 — gold_fees.json에 수록되지 않은 품목/화폐 ({fee_item_name})"
        else:
            segs = []
            for b in b_list:
                ob = _by_budget(primary, b)
                if not isinstance(ob, dict) or ob.get("gold_est") is None:
                    continue
                p10k = ob.get("profit_per_10k_gold")
                segs.append(f"{b}D {ob['gold_est']:,}" + (f" ({p10k:+.2f}D)" if p10k is not None else ""))
            if segs:
                gold_note = "환전 골드 " + " · ".join(segs) + " · 괄호=1만골드당 수익"
    if gold_note:
        notes.insert(0, gold_note)

    # --- 배너 문구 ---
    ch_txt = (f"{_fmt_price(ch_wall_row.per_item)}카 (벽 {int(ch_wall_row.stock or 0):,}개)"
              if ch_wall_row is not None else "—")
    rate_txt = f"{_fmt_rate(rate)}카" if rate is not None else "—카"
    banner: list[str] = [f"CH 확정: {ch_txt} | 1D={rate_txt}"]
    if primary is not None:
        for b in b_list:
            banner.append(format_option_line(_by_budget(primary, b), b))
        if len(wall_entries) > 1:
            sec = wall_entries[1]
            first_b = b_list[0]
            banner.append(f"다음 벽 {sec['wall_ratio']} · "
                          + format_option_line(_by_budget(sec, first_b), first_b))
    else:
        banner.append("⚠ " + (warnings[0] if warnings else "분석 불가"))

    if not wall_rows:
        level, ok = "blocked", False
    elif ch_wall_row is None or rate is None:
        level, ok = "warn", True
    else:
        level, ok = "ok", True

    return {
        "ok": ok,
        "level": level,
        "mode": "maker",
        "item_note": (item_note or "").strip(),
        "rate_chaos_per_div": rate,
        "rate_ok": rate is not None,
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
            "rows": serialize_rows(ch_all),
        },
        "div": {
            "rows": serialize_rows(div_all),
            "inverted": div_inv,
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
        "warnings": warnings,
        "notes": notes,
        "gold_note": gold_note,
        "banner_lines": banner,
    }


def _blocked_orientation_result(kind: str, err: str, *, rate, budgets, item_note,
                                div_rows, ch_rows, div_inv: bool, ch_inv: bool) -> dict:
    """[낚시] 캡처 방향/화폐 오류 — 계산 불가(blocked) 결과를 표준 구조로 돌려준다."""
    side = "DIV" if kind == "div" else "CH"
    expect = DIVINE_NAME if kind == "div" else CHAOS_NAME
    hk = "F2" if kind == "div" else "F3"
    msg = (f"{side} 캡처 확인 필요 — {err} {hk}는 '{expect} ← 템' 또는 '템 ← {expect}' "
           f"창에서 눌러 주세요.")
    div_c = coerce_rows(div_rows, include_lt=True, inverted=bool(div_inv))
    ch_c = coerce_rows(ch_rows, include_lt=True, inverted=bool(ch_inv))
    return {
        "ok": False,
        "level": "blocked",
        "mode": "maker",
        "item_note": (item_note or "").strip(),
        "rate_chaos_per_div": rate,
        "rate_ok": rate is not None,
        "budgets": budgets,
        "div_inverted": bool(div_inv),
        "ch_inverted": bool(ch_inv),
        "ch": {
            "wall_ch_per_item": None, "wall_stock": None, "wall_ratio": "",
            "top_ch_per_item": None, "top_stock": None, "top_ratio": "",
            "fallback": False, "inverted": bool(ch_inv), "rows": serialize_rows(ch_c),
        },
        "div": {
            "rows": serialize_rows(div_c), "inverted": bool(div_inv),
            "primary_wall": None, "secondary_wall": None, "skipped_front": [],
        },
        "walls": [],
        "primary_by_budget": {},
        "options": [],
        "warnings": [msg],
        "notes": [],
        "banner_lines": [f"⚠ {msg}"],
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
)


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
            "options": [
                {k: o.get(k) for k in _OPTION_KEYS}
                for o in (w.get("options") or [])
                if isinstance(o, dict)
            ],
        })
    note = item_note if item_note is not None else (a.get("item_note") or "")
    return {
        "timestamp": timestamp or kst_iso_now(),
        "mode": "maker",
        "item_note": str(note or "").strip(),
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
        "banner_lines": a.get("banner_lines") or [],
        "warnings": a.get("warnings") or [],
    }
