"""호가창 인박스 — OCR 호가창 스냅샷을 메모리 큐에 모았다가 orderbook-inbox 브랜치에 일괄 업로드.

왜 별도 브랜치인가
  제리 GitHub 연동에 Gist 권한이 없다(viewer.gists: Resource not accessible by integration).
  `ce5jsk-lab/pickle-office` 의 `orderbook-inbox` 브랜치 안 `latest_orderbooks.md`
  (+ `latest_orderbooks.json`) 1쌍만 덮어쓰기로 저장한다 — `main` 에는 스냅샷을 절대 커밋하지 않는다.
  (레포에 `.github/workflows/` 가 없고 GitHub Pages 는 legacy `main` 소스라서
   `orderbook-inbox` 브랜치 push 는 Pages 배포·Actions 를 깨우지 않는다.)

조작 (오버레이 [낚시]/[스캘핑] 공통 · 알트탭 0번)
  단축키 A (기본 Alt+1) / [담기]   : 화면의 화폐 교환 호버 팝업(체결 가능 거래 + 경쟁 거래 위아래 두 표)을
                                   **직접 캡처·OCR** 해 1건으로 큐에 추가 → "담김 (현재 N건)"
                                   (화면 캡처 불가·빈 결과면 직전 F2/F3 OCR 1건으로 폴백)
                                   같은 종목+통화쌍은 최신 캡처로 교체(같은 자리 유지), 최대 15건
                                   16번째 새 쌍은 가장 오래된 1건을 밀어내고 추가(queue eviction)
  단축키 B (기본 Alt+2) / [올리기] : 큐 N건을 latest_orderbooks.md(+ .json) 로 묶어 orderbook-inbox 에
                                   덮어쓰기 업로드 → 성공 시 "N건 업로드됨" + 큐 자동 비움
                                   실패 시 큐 유지 + 이유 표시
  단축키 C (기본 Alt+3) / [비우기] : 큐 초기화 → "큐 비움 (0건)"
  [복사]                        : 렌더링된 latest_orderbooks.md 텍스트를 클립보드로

업로드 Markdown 형식 (짧고 정확하게, 추정 금지 — 읽지 못한 항목은 리터럴 `미확인`):
  # 최신 호가창 묶음 (2026-12-30 19:20 KST · 3건)

  ## 1. [절사의 징조 ← 신성한 오브] (19:18 KST)
  - 체결 가능(매도벽): 1:7.45 (200) / 1:7.50 (1,136) / 1:7.57 (21)
  - 경쟁 거래(매수벽): 1:7.40 (592) / 1:7.35 (397) / 1:7.33 (5,786)
  - 시장 비율: 1디=13.62카 · 1디=12.5엑 · 1카=0.92엑 / 골드 수수료: 받는 1개당 절사의 징조 800골드 · 신성한 오브 800골드

  · 시각은 전부 KST(UTC+9) · 재고는 콤마 포맷(1,136) · '<'·'>' 누적 행은 `<1:12.50 (496)` · `>1:4.50 (288)` 처럼 그대로 보존
  · Alt+1 [담기] 는 팝업의 **두 표를 한 번에** 읽는다(`ocr_bridge.capture_dual_once` → `glyph_ocr.parse_dual_popup_image`):
      - 위 표 '체결 가능 거래' → 팝업 방향이 템 ← 화폐면 매도벽(asks), 화폐 ← 템이면 매수벽(bids)
      - 아래 표 '경쟁 거래' → 그 반대쪽 벽
      - 한 표를 못 읽었으면 그 줄만 `미확인`. 팝업 방향을 판별 못 하면 담지 않는다(추정 금지).
      - 라이브 화면 캡처가 안 되는 환경(비Windows·시험)에서는 직전 F2/F3 캡처 1건을 담는다(기존 동작).

토큰 (코드·git 에 절대 저장하지 않는다)
  조회 순서: env GITHUB_TOKEN → env GH_TOKEN → gitignore 된 v3/.inbox_config.json
             ({"github_token": "..."}) → 로컬 `gh auth token` CLI(있을 때만).
  실패 메시지에는 토큰 값을 절대 넣지 않는다.

Tkinter·OCR 의존 없음. 네트워크 업로드는 호출부(overlay)가 백그라운드 스레드에서 부른다.
"""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable

from engine import SUPPORTED_CURRENCIES, canonical_currency
from gold_fees import gold_fee, resolve_fees_arg

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INBOX_CONFIG_PATH = os.path.join(BASE_DIR, ".inbox_config.json")

MAX_QUEUE = 15
UNKNOWN = "미확인"
KST = timezone(timedelta(hours=9))

INBOX_REPO = "ce5jsk-lab/pickle-office"
INBOX_BRANCH = "orderbook-inbox"
INBOX_MD_PATH = "latest_orderbooks.md"
INBOX_JSON_PATH = "latest_orderbooks.json"
GITHUB_API = "https://api.github.com"
USER_AGENT = "divcheck-v3-orderbook-inbox/1.0"


# ---------------------------------------------------------------------------
# 표기 도우미 (순수 함수)
# ---------------------------------------------------------------------------

def _norm_name(name: Any) -> str:
    """종목·화폐 비교용 정규화 (공백 제거 + 소문자)."""
    return re.sub(r"\s+", "", str(name or "").strip()).casefold()


def _to_epoch(ts: Any) -> float:
    """epoch 초(또는 datetime) → float epoch. 실패/없음이면 0.0."""
    if isinstance(ts, datetime):
        dt = ts if ts.tzinfo is not None else ts.replace(tzinfo=KST)
        return float(dt.timestamp())
    try:
        v = float(ts)
    except (TypeError, ValueError):
        return 0.0
    return v if v > 0 else 0.0


def format_kst_minute(ts: Any, tz: timezone = KST) -> str | None:
    """'19:18 KST' (KST 분 단위). 시각이 없으면 None."""
    ep = _to_epoch(ts)
    if ep <= 0:
        return None
    return datetime.fromtimestamp(ep, tz).strftime("%H:%M") + " KST"


def format_kst_title(ts: Any, tz: timezone = KST) -> str | None:
    """'2026-12-30 19:20 KST' (KST 분 단위). 시각이 없으면 None."""
    ep = _to_epoch(ts)
    if ep <= 0:
        return None
    return datetime.fromtimestamp(ep, tz).strftime("%Y-%m-%d %H:%M") + " KST"


def format_kst_iso(ts: Any, tz: timezone = KST) -> str | None:
    """'2026-12-30T19:20:00+09:00'. 시각이 없으면 None."""
    ep = _to_epoch(ts)
    if ep <= 0:
        return None
    return datetime.fromtimestamp(ep, tz).isoformat(timespec="seconds")


def _fmt_ratio_num(v: Any) -> str:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return UNKNOWN
    if f <= 0:
        return UNKNOWN
    if f.is_integer():
        return str(int(f))
    return f"{f:g}"


def row_to_dict(row: Any, ratio_hint: str | None = None) -> dict:
    """engine.Row · dict(파서 원본) → 인박스 행 dict {ratio, stock, is_lt[, is_gt]}.

    OCR 원문 비율 문자열(ratio_hint, 예 '1:10.50')이 있으면 그대로 보존한다.
    재고를 읽지 못했으면 stock=None → 표기 시 `미확인`.
    `<`·`>` 누적 행은 ratio 에서 접두를 떼고 is_lt / is_gt 로 표시한다(is_gt 키는 참일 때만 넣는다).
    """
    if isinstance(row, dict):
        ratio = str(row.get("ratio") or "").strip()
        left = row.get("left")
        right = row.get("right")
        stock = row.get("stock", row.get("stock_units"))
        is_lt = bool(row.get("is_lt", False))
        is_gt = bool(row.get("is_gt", False))
    else:
        ratio = (ratio_hint or "").strip() or str(getattr(row, "ratio_text", "") or "").strip()
        left = getattr(row, "left", None)
        right = getattr(row, "right", None)
        stock = getattr(row, "stock", None)
        is_lt = bool(getattr(row, "is_lt", False))
        is_gt = bool(getattr(row, "is_gt", False))
    if not ratio or ":" not in ratio:
        l_txt, r_txt = _fmt_ratio_num(left), _fmt_ratio_num(right)
        if l_txt != UNKNOWN and r_txt != UNKNOWN:
            ratio = f"{l_txt}:{r_txt}"
    if ratio.startswith("<"):
        is_lt = True
        ratio = ratio[1:].strip()
    elif ratio.startswith(">"):
        is_gt = True
        ratio = ratio[1:].strip()
    stock_i: int | None
    try:
        stock_i = int(stock) if stock is not None else None
    except (TypeError, ValueError):
        stock_i = None
    out = {"ratio": ratio or UNKNOWN, "stock": stock_i, "is_lt": is_lt}
    if is_gt and not is_lt:
        out["is_gt"] = True
    return out


def format_row_text(row: dict) -> str:
    """한 호가 행 → '1:7.45 (200)' · '<1:12.50 (496)' · '>1:4.50 (288)' · '1:8 (미확인)'."""
    ratio = str(row.get("ratio") or UNKNOWN)
    if row.get("is_lt") and not ratio.startswith("<"):
        ratio = "<" + ratio
    elif row.get("is_gt") and not ratio.startswith(">"):
        ratio = ">" + ratio
    stock = row.get("stock")
    try:
        stock_txt = f"{int(stock):,}" if stock is not None else UNKNOWN
    except (TypeError, ValueError):
        stock_txt = UNKNOWN
    return f"{ratio} ({stock_txt})"


def rows_text(rows: Iterable[dict] | None) -> str:
    """행 목록 → 'a / b / c'. 없거나 비었으면 `미확인`."""
    items = [format_row_text(r) for r in (rows or [])]
    return " / ".join(items) if items else UNKNOWN


def classify_pair(request_item: str, hold_item: str) -> tuple[str | None, str, str]:
    """팝업 라벨(요청 ← 보유) → (팝업 방향이 정하는 벽, 품목명, 화폐명).

    팝업 위 표 '체결 가능 거래' 가 어느 벽인지는 팝업 방향이 정한다(아래 표 '경쟁 거래' 는 반대쪽):
      - 요청=템, 보유=화폐 (템 ← 화폐): 체결 가능 = 매도벽 → side='ask'
      - 요청=화폐, 보유=템 (화폐 ← 템): 체결 가능 = 매수벽 → side='bid'
      - 그 밖(라벨 못 읽음·화폐끼리 교환 등): side=None (추정하지 않는다)
    """
    req = str(request_item or "").strip()
    hold = str(hold_item or "").strip()
    req_c = canonical_currency(req) if req else ""
    hold_c = canonical_currency(hold) if hold else ""
    req_is_cur = bool(req_c) and req_c in SUPPORTED_CURRENCIES
    hold_is_cur = bool(hold_c) and hold_c in SUPPORTED_CURRENCIES
    if hold_is_cur and not req_is_cur:
        return "ask", req, hold_c
    if req_is_cur and not hold_is_cur:
        return "bid", hold, req_c
    if req_is_cur and hold_is_cur:
        return None, "", req_c
    return None, "", ""


def format_market_rates(rates: dict | None, *, manual_div_ex: Any = None,
                        manual_div_chaos: Any = None) -> str | None:
    """시장 비율(환율) 한 줄 — overlay 환율 라벨과 같은 표기. 없으면 None → `미확인`."""
    rates = rates or {}
    parts: list[str] = []

    def _pos(v):
        try:
            f = float(v)
        except (TypeError, ValueError):
            return None
        return f if f > 0 else None

    m_de = _pos(manual_div_ex)
    de = m_de if m_de is not None else _pos(rates.get("div_ex"))
    if de is not None:
        parts.append(f"1디={de:g}엑" + ("(수동)" if m_de is not None else ""))
    m_dc = _pos(manual_div_chaos)
    dc = m_dc if m_dc is not None else _pos(rates.get("div_chaos"))
    if dc is not None:
        parts.append(f"1디={dc:g}카" + ("(수동)" if m_dc is not None else ""))
    ce = _pos(rates.get("chaos_ex"))
    if ce is not None:
        parts.append(f"1카={ce:g}엑")
    return " · ".join(parts) if parts else None


def gold_fees_for_pair(request_item: str, hold_item: str, fees: dict | None = None) -> dict | None:
    """품목·화폐의 받는 1개당 고정 골드. 표에 없으면 각각 None (추정하지 않는다)."""
    table = resolve_fees_arg(fees)
    _side, item_name, cur_name = classify_pair(request_item, hold_item)
    if not item_name and not cur_name:
        return None
    item_fee = gold_fee(item_name, table) if table and item_name else None
    cur_fee = gold_fee(cur_name, table) if table and cur_name else None
    return {
        "item_name": item_name,
        "item_fee": item_fee,
        "currency_name": cur_name,
        "currency_fee": cur_fee,
    }


def format_gold_fees(gf: dict | None) -> str | None:
    """골드 수수료 한 줄 — '받는 1개당 절사의 징조 800골드 · 신성한 오브 800골드'.

    두 수수료를 모두 못 찾았으면 None → 호출부가 리터럴 `미확인` 으로 쓴다.
    """
    if not isinstance(gf, dict):
        return None
    parts: list[str] = []
    any_known = False
    for name_key, fee_key in (("item_name", "item_fee"), ("currency_name", "currency_fee")):
        name = str(gf.get(name_key) or "").strip()
        fee = gf.get(fee_key)
        try:
            fee_i = int(fee) if fee is not None else None
        except (TypeError, ValueError):
            fee_i = None
        if fee_i is not None:
            any_known = True
        if not name and fee_i is None:
            continue
        nm = name or UNKNOWN
        parts.append(f"{nm} {fee_i:,}골드" if fee_i is not None else f"{nm} {UNKNOWN}")
    if not parts or not any_known:
        return None
    return "받는 1개당 " + " · ".join(parts)


# ---------------------------------------------------------------------------
# 스냅샷 · 큐
# ---------------------------------------------------------------------------

@dataclass
class OrderbookSnapshot:
    """OCR 호가창 1건. 읽지 못한 쪽은 None → Markdown 에 리터럴 `미확인`."""

    request_item: str = ""
    hold_item: str = ""
    captured_at: float = 0.0
    ask_rows: list[dict] | None = None      # 체결 가능(매도벽)
    bid_rows: list[dict] | None = None      # 경쟁 거래(매수벽)
    market_rates: str | None = None         # 시장 비율 (환율) 한 줄
    gold_fees: dict | None = None           # gold_fees_for_pair() 결과
    unclassified_rows: list[dict] | None = None   # 방향 판별 실패로 담지 못한 행 (진단용)

    @property
    def side(self) -> str | None:
        has_a, has_b = bool(self.ask_rows), bool(self.bid_rows)
        if has_a and has_b:
            return "both"
        if has_a:
            return "ask"
        if has_b:
            return "bid"
        return None

    @property
    def has_rows(self) -> bool:
        return bool(self.ask_rows or self.bid_rows)

    @property
    def item_name(self) -> str:
        _side, item, _cur = classify_pair(self.request_item, self.hold_item)
        return item or (self.request_item or self.hold_item or "").strip()

    @property
    def currency_name(self) -> str:
        _side, _item, cur = classify_pair(self.request_item, self.hold_item)
        return cur

    @property
    def pair_label(self) -> str:
        """'[절사의 징조 ← 신성한 오브]' — 팝업 라벨 그대로(요청 ← 보유)."""
        req = str(self.request_item or "").strip() or UNKNOWN
        hold = str(self.hold_item or "").strip() or UNKNOWN
        return f"{req} ← {hold}"

    def key(self) -> tuple[str, str]:
        """같은 종목+통화쌍 판정 키 — 팝업 방향(요청/보유)이 뒤집혀도 같은 키."""
        _side, item, cur = classify_pair(self.request_item, self.hold_item)
        if item and cur:
            return _norm_name(item), _norm_name(cur)
        return _norm_name(self.request_item), _norm_name(self.hold_item)


def build_snapshot(rows: Iterable[Any] | None, meta: Any, *, ratio_hints: list[str] | None = None,
                   market_rates: str | None = None, gold_fees: dict | None = None,
                   fees_table: dict | None = None, captured_at: Any = None) -> OrderbookSnapshot:
    """직전 OCR 캡처(rows, meta) → OrderbookSnapshot.

    rows: engine.Row 리스트(또는 파서 dict 리스트) · meta: CaptureMeta
    ratio_hints: capture_once 의 info['ratios'] (OCR 원문 비율 문자열, 행 순서 동일)
    gold_fees 를 주지 않으면 gold_fees.json 에서 품목·화폐 수수료를 조회한다(없으면 None).
    """
    req = str(getattr(meta, "request_item", "") or "").strip()
    hold = str(getattr(meta, "hold_item", "") or "").strip()
    ts = _to_epoch(getattr(meta, "captured_at", 0))
    if ts <= 0:
        ts = _to_epoch(captured_at)
    side, _item, _cur = classify_pair(req, hold)
    row_dicts: list[dict] = []
    for i, r in enumerate(list(rows or [])):
        hint = ratio_hints[i] if (ratio_hints and i < len(ratio_hints)) else None
        row_dicts.append(row_to_dict(r, hint))
    gf = gold_fees if gold_fees is not None else gold_fees_for_pair(req, hold, fees=fees_table)
    snap = OrderbookSnapshot(
        request_item=req, hold_item=hold, captured_at=ts,
        market_rates=market_rates, gold_fees=gf,
    )
    if side == "ask":
        snap.ask_rows = row_dicts
    elif side == "bid":
        snap.bid_rows = row_dicts
    else:
        snap.unclassified_rows = row_dicts
    return snap


def build_dual_snapshot(feasible_rows: Iterable[Any] | None, competing_rows: Iterable[Any] | None,
                        meta: Any, *, market_rates: str | None = None, gold_fees: dict | None = None,
                        fees_table: dict | None = None, captured_at: Any = None) -> OrderbookSnapshot:
    """Alt+1 이중 표 캡처 → OrderbookSnapshot (체결 가능 거래·경쟁 거래 **둘 다**).

    feasible_rows  = 팝업 위 표 '체결 가능 거래', competing_rows = 아래 표 '경쟁 거래' (파서 dict·engine.Row).
    팝업 방향(classify_pair)으로 어느 쪽이 매도벽인지 정한다:
      - 템 ← 화폐(ask): 체결 가능 → ask_rows, 경쟁 거래 → bid_rows
      - 화폐 ← 템(bid): 체결 가능 → bid_rows, 경쟁 거래 → ask_rows
    한 표를 못 읽었으면 그쪽은 None → Markdown 에 리터럴 `미확인` (추정 금지).
    방향을 판별 못 하면(라벨 미확인·화폐끼리) 어느 줄에도 넣지 않는다(unclassified_rows, 담기 거부).
    """
    req = str(getattr(meta, "request_item", "") or "").strip()
    hold = str(getattr(meta, "hold_item", "") or "").strip()
    ts = _to_epoch(getattr(meta, "captured_at", 0))
    if ts <= 0:
        ts = _to_epoch(captured_at)
    side, _item, _cur = classify_pair(req, hold)
    feasible = [row_to_dict(r) for r in (feasible_rows or [])]
    competing = [row_to_dict(r) for r in (competing_rows or [])]
    gf = gold_fees if gold_fees is not None else gold_fees_for_pair(req, hold, fees=fees_table)
    snap = OrderbookSnapshot(
        request_item=req, hold_item=hold, captured_at=ts,
        market_rates=market_rates, gold_fees=gf,
    )
    if side == "ask":
        snap.ask_rows = feasible or None
        snap.bid_rows = competing or None
    elif side == "bid":
        snap.ask_rows = competing or None
        snap.bid_rows = feasible or None
    else:
        snap.unclassified_rows = (feasible + competing) or None
    return snap


def snapshot_to_json_dict(index: int, snap: OrderbookSnapshot, tz: timezone = KST) -> dict:
    """JSON 1건 — 읽지 못한 값은 null (추정 금지)."""
    def _rows(rows):
        if rows is None:
            return None
        out = []
        for r in rows:
            d = {"ratio": r.get("ratio"), "stock": r.get("stock")}
            if r.get("is_lt"):
                d["is_lt"] = True
            if r.get("is_gt"):
                d["is_gt"] = True
            out.append(d)
        return out

    gf = snap.gold_fees if isinstance(snap.gold_fees, dict) else None
    return {
        "index": index,
        "request_item": snap.request_item or None,
        "hold_item": snap.hold_item or None,
        "pair": snap.pair_label,
        "captured_at": format_kst_iso(snap.captured_at, tz),
        "captured_at_unix": snap.captured_at if snap.captured_at > 0 else None,
        "asks": _rows(snap.ask_rows),
        "bids": _rows(snap.bid_rows),
        "market_rates": snap.market_rates or None,
        "gold_fees": gf,
    }


def format_snapshot_entry(index: int, snap: OrderbookSnapshot, tz: timezone = KST) -> str:
    """Markdown 항목 1건 (## 1. [..] (19:18 KST) + 3줄)."""
    when = format_kst_minute(snap.captured_at, tz) or UNKNOWN
    lines = [f"## {index}. [{snap.pair_label}] ({when})"]
    lines.append(f"- 체결 가능(매도벽): {rows_text(snap.ask_rows)}")
    lines.append(f"- 경쟁 거래(매수벽): {rows_text(snap.bid_rows)}")
    rates_txt = str(snap.market_rates or "").strip() or UNKNOWN
    fees_txt = format_gold_fees(snap.gold_fees) or UNKNOWN
    lines.append(f"- 시장 비율: {rates_txt} / 골드 수수료: {fees_txt}")
    return "\n".join(lines)


def format_markdown(snapshots: Iterable[OrderbookSnapshot], *, generated_at: Any = None,
                    tz: timezone = KST) -> str:
    """큐 전체 → latest_orderbooks.md 본문 (KST 시각 · 마지막 줄바꿈 포함)."""
    snaps = list(snapshots)
    ts = _to_epoch(generated_at) if generated_at is not None else time.time()
    title_time = format_kst_title(ts, tz) or UNKNOWN
    out = [f"# 최신 호가창 묶음 ({title_time} · {len(snaps)}건)"]
    for i, snap in enumerate(snaps, 1):
        out.append("")
        out.append(format_snapshot_entry(i, snap, tz))
    return "\n".join(out).rstrip() + "\n"


def format_json(snapshots: Iterable[OrderbookSnapshot], *, generated_at: Any = None,
                tz: timezone = KST) -> str:
    """큐 전체 → latest_orderbooks.json 본문 (작고 깔끔하게, UTF-8)."""
    snaps = list(snapshots)
    ts = _to_epoch(generated_at) if generated_at is not None else time.time()
    obj = {
        "generated_at": format_kst_iso(ts, tz),
        "generated_at_kst": format_kst_title(ts, tz),
        "count": len(snaps),
        "orderbooks": [snapshot_to_json_dict(i, s, tz) for i, s in enumerate(snaps, 1)],
    }
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def serialize_inbox(snapshots: Iterable[OrderbookSnapshot], *, generated_at: Any = None,
                    tz: timezone = KST) -> tuple[str, str]:
    """(latest_orderbooks.md, latest_orderbooks.json) 본문 한 쌍."""
    snaps = list(snapshots)
    ts = _to_epoch(generated_at) if generated_at is not None else time.time()
    return format_markdown(snaps, generated_at=ts, tz=tz), format_json(snaps, generated_at=ts, tz=tz)


@dataclass
class AddResult:
    ok: bool
    count: int
    replaced: bool = False
    evicted: bool = False
    reason: str = ""
    message: str = ""


class OrderbookQueue:
    """호가창 스냅샷 메모리 큐 (최대 15건 · 같은 종목+통화쌍은 최신으로 교체)."""

    def __init__(self, max_size: int = MAX_QUEUE):
        try:
            self.max_size = max(1, int(max_size))
        except (TypeError, ValueError):
            self.max_size = MAX_QUEUE
        self._items: list[OrderbookSnapshot] = []

    def __len__(self) -> int:
        return len(self._items)

    def items(self) -> list[OrderbookSnapshot]:
        return list(self._items)

    def clear(self) -> int:
        n = len(self._items)
        self._items.clear()
        return n

    def add(self, snapshot: OrderbookSnapshot | None) -> AddResult:
        """1건 담기. 같은 종목+통화쌍이면 같은 자리에서 최신으로 교체.

        - 방향(매도벽/매수벽)을 판별한 행이 없으면 거부(추정 금지) — 큐 유지.
        - 새 쌍인데 이미 max_size 건이면 가장 오래된 1건을 밀어내고 끝에 추가한다.
        """
        n = len(self._items)
        if snapshot is None:
            return AddResult(False, n, reason="담을 호가창 없음 — 먼저 F2/F3로 캡처")
        if not snapshot.has_rows:
            if snapshot.unclassified_rows:
                return AddResult(False, n, reason="담지 못함 — 요청/보유 라벨에서 화폐 방향을 판별할 수 없어요")
            return AddResult(False, n, reason="담을 호가 없음 — 비율 행을 읽지 못했어요")
        key = snapshot.key()
        for i, old in enumerate(self._items):
            if old.key() == key:
                self._items[i] = snapshot
                return AddResult(True, len(self._items), replaced=True,
                                 message=f"담김 (현재 {len(self._items)}건)")
        evicted = False
        if len(self._items) >= self.max_size:
            self._items.pop(0)
            evicted = True
        self._items.append(snapshot)
        msg = f"담김 (현재 {len(self._items)}건)"
        if evicted:
            msg += " · 가장 오래된 1건 제외"
        return AddResult(True, len(self._items), evicted=evicted, message=msg)


# ---------------------------------------------------------------------------
# 토큰 조회 (절대 로그·메시지·git 에 남기지 않는다)
# ---------------------------------------------------------------------------

def load_inbox_config(path: str = INBOX_CONFIG_PATH) -> dict:
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def resolve_github_token(environ: dict | None = None, config_path: str = INBOX_CONFIG_PATH, *,
                         allow_gh_cli: bool = True) -> tuple[str | None, str]:
    """(토큰, 출처) 또는 (None, 안내문). 조회 순서: env GITHUB_TOKEN → GH_TOKEN →
    gitignore 된 .inbox_config.json → `gh auth token` CLI(있을 때만)."""
    env = os.environ if environ is None else environ
    for name in ("GITHUB_TOKEN", "GH_TOKEN"):
        v = str(env.get(name) or "").strip()
        if v:
            return v, name
    cfg = load_inbox_config(config_path)
    for key in ("github_token", "token", "GITHUB_TOKEN"):
        v = str(cfg.get(key) or "").strip()
        if v:
            return v, ".inbox_config.json"
    if allow_gh_cli:
        try:
            r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=5)
            if r.returncode == 0 and (r.stdout or "").strip():
                return r.stdout.strip(), "gh cli"
        except Exception:
            pass
    return None, ("토큰 없음 — 환경변수 GITHUB_TOKEN/GH_TOKEN 또는 "
                  "v3/.inbox_config.json(gitignore됨, {\"github_token\":\"...\"})에 토큰을 넣어 주세요")


# ---------------------------------------------------------------------------
# 업로드 (GitHub Contents API — orderbook-inbox 브랜치 덮어쓰기)
# ---------------------------------------------------------------------------

class UploadError(Exception):
    """네트워크 오류 등 업로드 중단 사유 (토큰은 담지 않는다)."""


@dataclass
class UploadResult:
    ok: bool
    message: str
    branch: str = INBOX_BRANCH
    files: list[str] = field(default_factory=list)
    branch_created: bool = False
    commit_sha: str | None = None
    uploaded_count: int = 0


def _parse_json_bytes(raw: bytes) -> Any:
    if not raw:
        return {}
    try:
        return json.loads(raw.decode("utf-8", errors="replace"))
    except ValueError:
        return {"message": raw[:200].decode("utf-8", errors="replace")}


def default_http(method: str, url: str, headers: dict, body: bytes | None,
                 timeout: float) -> tuple[int, Any]:
    """urllib 기반 요청 1회 → (status, json). 네트워크 실패는 UploadError."""
    req = urllib.request.Request(url, data=body, method=method)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return int(getattr(resp, "status", 200) or 200), _parse_json_bytes(raw)
    except urllib.error.HTTPError as err:
        raw = b""
        try:
            raw = err.read()
        except Exception:
            pass
        return int(err.code), _parse_json_bytes(raw)
    except Exception as err:  # URLError · TimeoutError · OSError 등
        raise UploadError(f"네트워크 오류: {type(err).__name__}: {err}") from None


def _api_error_text(action: str, status: int, data: Any) -> str:
    msg = ""
    if isinstance(data, dict) and data.get("message"):
        msg = str(data.get("message"))[:120]
    if status == 401:
        return f"{action} 실패 — 토큰 인증 실패(401): 토큰이 만료됐거나 잘못됐어요"
    if status == 403:
        return f"{action} 실패 — 권한 부족(403): 토큰에 contents 쓰기 권한이 필요해요" + (f" ({msg})" if msg else "")
    if status == 404:
        return f"{action} 실패 — 저장소/파일 접근 불가(404)" + (f" ({msg})" if msg else "")
    if status == 409:
        return f"{action} 실패 — 충돌(409): 잠시 후 다시 시도해 주세요"
    if status == 422:
        return f"{action} 실패 — 요청 거부(422)" + (f" ({msg})" if msg else "")
    return f"{action} 실패 — HTTP {status}" + (f" ({msg})" if msg else "")


def upload_orderbooks(md_text: str, json_text: str | None = None, *, token: str | None = None,
                      repo: str = INBOX_REPO, branch: str = INBOX_BRANCH,
                      api_base: str = GITHUB_API, timeout: float = 15.0,
                      http_fn: Callable | None = None,
                      commit_message: str | None = None) -> UploadResult:
    """latest_orderbooks.md(+ .json)를 orderbook-inbox 브랜치에 덮어쓰기 업로드.

    - 브랜치가 없으면 main 의 HEAD 로 만든다(bootstrap).
    - 파일이 이미 있으면 현재 sha 를 먼저 조회해 PUT 에 넣는다.
    - 네트워크·권한 실패는 ok=False + 사람이 읽을 이유(message). 토큰 값은 메시지에 넣지 않는다.
    """
    if not (token or "").strip():
        return UploadResult(False, "토큰 없음 — GITHUB_TOKEN 또는 .inbox_config.json 설정 필요")
    if not (md_text or "").strip():
        return UploadResult(False, "업로드할 내용 없음 (0건)")
    http = http_fn or default_http
    base = api_base.rstrip("/")
    headers = {
        "Authorization": f"Bearer {token.strip()}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": USER_AGENT,
        "Content-Type": "application/json",
    }

    def call(method: str, path: str, payload: dict | None = None) -> tuple[int, Any]:
        url = base + path
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        return http(method, url, dict(headers), body, timeout)

    try:
        # 1) 브랜치 확인 → 없으면 main HEAD 로 생성
        branch_created = False
        st, data = call("GET", f"/repos/{repo}/branches/{urllib.parse.quote(branch)}")
        if st == 404:
            st_main, data_main = call("GET", f"/repos/{repo}/git/ref/heads/main")
            if st_main != 200:
                return UploadResult(False, _api_error_text("브랜치 생성(main HEAD 조회)", st_main, data_main))
            main_sha = ""
            if isinstance(data_main, dict):
                main_sha = str((data_main.get("object") or {}).get("sha") or data_main.get("sha") or "")
            if not main_sha:
                return UploadResult(False, "브랜치 생성 실패 — main HEAD 커밋을 찾지 못했어요")
            st_new, data_new = call("POST", f"/repos/{repo}/git/refs",
                                    {"ref": f"refs/heads/{branch}", "sha": main_sha})
            if st_new in (200, 201):
                branch_created = True
            elif st_new == 422 and "already exists" in json.dumps(data_new, ensure_ascii=False).lower():
                branch_created = False   # 경합으로 이미 생김
            else:
                return UploadResult(False, _api_error_text("브랜치 생성", st_new, data_new))
        elif st != 200:
            return UploadResult(False, _api_error_text("브랜치 확인", st, data))

        # 2) 파일별 덮어쓰기 (있으면 sha 먼저 조회)
        files: list[tuple[str, str]] = [(INBOX_MD_PATH, md_text)]
        if json_text is not None:
            files.append((INBOX_JSON_PATH, json_text))
        msg = commit_message or "orderbook-inbox: 호가창 묶음 업데이트"
        uploaded: list[str] = []
        last_commit = None
        for path, text in files:
            qref = urllib.parse.quote(branch)
            st_get, data_get = call("GET", f"/repos/{repo}/contents/{path}?ref={qref}")
            sha = None
            if st_get == 200 and isinstance(data_get, dict):
                sha = data_get.get("sha")
            elif st_get != 404:
                return UploadResult(False, _api_error_text(f"{path} 현재 버전 조회", st_get, data_get),
                                    branch=branch, files=uploaded, branch_created=branch_created)
            content_b64 = base64.b64encode(text.encode("utf-8")).decode("ascii")
            payload = {"message": msg, "content": content_b64, "branch": branch}
            if sha:
                payload["sha"] = sha
            st_put, data_put = call("PUT", f"/repos/{repo}/contents/{path}", payload)
            if st_put not in (200, 201):
                return UploadResult(False, _api_error_text(f"{path} 업로드", st_put, data_put),
                                    branch=branch, files=uploaded, branch_created=branch_created)
            uploaded.append(path)
            if isinstance(data_put, dict):
                c = data_put.get("commit") or {}
                last_commit = c.get("sha") or last_commit
        return UploadResult(True, "업로드 완료", branch=branch, files=uploaded,
                            branch_created=branch_created, commit_sha=last_commit)
    except UploadError as err:
        return UploadResult(False, str(err))
    except Exception as err:  # 예상 밖 — 토큰이 메시지에 섞이지 않게 타입만 남긴다
        return UploadResult(False, f"업로드 오류: {type(err).__name__}")


def default_commit_message(count: int, generated_at: Any = None) -> str:
    stamp = format_kst_title(generated_at if generated_at is not None else time.time()) or UNKNOWN
    return f"orderbook-inbox: 최신 호가창 묶음 {count}건 ({stamp})"


def upload_queue(queue: OrderbookQueue, *, token: str | None = None, generated_at: Any = None,
                 repo: str = INBOX_REPO, branch: str = INBOX_BRANCH, timeout: float = 15.0,
                 http_fn: Callable | None = None, config_path: str = INBOX_CONFIG_PATH,
                 environ: dict | None = None, allow_gh_cli: bool = True) -> UploadResult:
    """큐 N건을 직렬화해 업로드. 성공하면 큐를 비우고, 실패하면 큐를 그대로 둔다."""
    n = len(queue)
    if n == 0:
        return UploadResult(False, "올릴 호가창 없음 (0건)", branch=branch)
    tok = (token or "").strip()
    if not tok:
        tok, src = resolve_github_token(environ=environ, config_path=config_path,
                                        allow_gh_cli=allow_gh_cli)
        if not tok:
            return UploadResult(False, src, branch=branch)
    ts = _to_epoch(generated_at) if generated_at is not None else time.time()
    md, js = serialize_inbox(queue.items(), generated_at=ts)
    res = upload_orderbooks(md, js, token=tok, repo=repo, branch=branch, timeout=timeout,
                            http_fn=http_fn, commit_message=default_commit_message(n, ts))
    if res.ok:
        res.uploaded_count = n
        queue.clear()
    return res
