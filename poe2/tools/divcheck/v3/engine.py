"""PoE2 화폐거래소 환차익 엔진.

톰 tom_divcheck v2.0.1의 운용 규칙을 화면과 분리해 다시 구현한 모듈이다.
- 퍼센트 수수료 없음. 골드 = 매매 골드(고정, 설정값) + 투입 엑잘 x 120.
- '<' 미공개 구간 제외, 계단식 호가 소비, 정수 아이템 체결(올림).
- 품목명·방향 불일치, 오래된 캡처, 환율 조회 실패는 판정을 막거나 경고한다.
- 재고 단위 해석은 실측 확정 전까지 설정으로 분리한다.
"""
from __future__ import annotations

import math
import re
import time
from dataclasses import dataclass, field

EXALTED_NAME = "엑잘티드 오브"
CHAOS_NAME = "카오스 오브"
DIVINE_NAME = "신성한 오브"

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


def validate_pair(buy: CaptureMeta, sell: CaptureMeta) -> list[str]:
    """1차(매수)·2차(매도) 캡처의 품목명·방향을 검사한다. 오류 목록 반환."""
    errors: list[str] = []
    buy_req, buy_hold = _norm_name(buy.request_item), _norm_name(buy.hold_item)
    sell_req, sell_hold = _norm_name(sell.request_item), _norm_name(sell.hold_item)

    if not buy_req or not buy_hold or not sell_req or not sell_hold:
        errors.append("품목 라벨을 읽지 못했어요. 요청·보유 아이템명을 확인하세요.")
        return errors
    if buy_hold not in (_norm_name(EXALTED_NAME), _norm_name(CHAOS_NAME)):
        errors.append(f"1차 캡처 방향 오류: 보유가 {EXALTED_NAME}/{CHAOS_NAME}가 아니에요 ({buy.hold_item}).")
    if sell_req != _norm_name(DIVINE_NAME):
        errors.append(f"2차 캡처 방향 오류: 요청이 {DIVINE_NAME}가 아니에요 ({sell.request_item}).")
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


def evaluate(
    buy_rows: list[Row],
    sell_rows: list[Row],
    rate_ex_per_div: float | None,
    config: EngineConfig | None = None,
    buy_meta: CaptureMeta | None = None,
    sell_meta: CaptureMeta | None = None,
    now: float | None = None,
) -> dict:
    """환차익 판정. 어떤 입력에서도 예외를 던지지 않고 level로 상태를 알린다."""
    cfg = config or EngineConfig()
    now = time.time() if now is None else now
    repaired = [r for r in buy_rows + sell_rows if r.repaired]
    base = {
        "cycles": [],
        "best": None,
        "repaired_rows": repaired,
        "stale": False,
        "age_sec": None,
        "gap_sec": None,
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

    if rate_ex_per_div is None or rate_ex_per_div <= 0:
        return {**base, "level": "warn", "banner": "환율 조회 실패 · 수동 입력 필요",
                "reason": "자동 조회에 실패했어요. 옛 환율로 조용히 계산하지 않습니다."}

    usable_buy = [r for r in buy_rows if not r.is_lt]
    usable_sell = [r for r in sell_rows if not r.is_lt]
    missing = sum(1 for r in usable_buy + usable_sell if r.stock is None)
    if missing:
        return {**base, "level": "warn", "banner": "재고 누락 · 재캡처",
                "reason": f"재고를 읽지 못한 행 {missing}줄이 있어 판정을 멈췄어요."}

    buy_tiers = [
        {"per_item": r.right / r.left, "remain": _buy_capacity_items(r, cfg.stock_unit_mode)}
        for r in usable_buy if (r.stock or 0) > 0 and r.left > 0
    ]
    sell_tiers = [
        {"need_exact": r.right / r.left, "remain_div": _sell_capacity_div(r, cfg.stock_unit_mode)}
        for r in usable_sell if (r.stock or 0) > 0 and r.left > 0
    ]
    if not buy_tiers or not sell_tiers:
        return {**base, "level": "pass", "banner": "PASS · 계산 불가",
                "reason": "공개 재고 부족 (비율/재고 확인 필요)"}

    cycles: list[dict] = []
    cum_items = cum_cost = 0
    cycle_no = 0
    for tier in sell_tiers:
        while tier["remain_div"] > 0:
            need_items = int(math.ceil(tier["need_exact"]))
            # 매수 호가 싼 구간부터 정수 아이템 소비
            remain_need = need_items
            cost_exact = 0.0
            snapshot = [t["remain"] for t in buy_tiers]
            for bt in buy_tiers:
                if remain_need <= 0:
                    break
                take = min(remain_need, bt["remain"])
                if take > 0:
                    cost_exact += take * bt["per_item"]
                    bt["remain"] -= take
                    remain_need -= take
            if remain_need > 0:
                for bt, rem in zip(buy_tiers, snapshot):
                    bt["remain"] = rem
                tier["remain_div"] = 0
                break
            tier["remain_div"] -= 1
            cycle_no += 1
            step_cost = int(math.ceil(cost_exact))
            cum_items += need_items
            cum_cost += step_cost
            cum_rev = cycle_no * rate_ex_per_div
            cum_profit = cum_rev - cum_cost
            gold = cfg.trade_gold_per_cycle * cycle_no + cum_cost * cfg.exalt_gold_rate
            cycles.append({
                "cycle": cycle_no,
                "need_items": need_items,
                "cum_items": cum_items,
                "step_cost_ex": step_cost,
                "step_profit_ex": rate_ex_per_div - step_cost,
                "cum_cost_ex": cum_cost,
                "cum_rev_ex": cum_rev,
                "cum_profit_ex": cum_profit,
                "cum_margin_pct": (cum_profit / cum_cost * 100.0) if cum_cost else 0.0,
                "gold": gold,
            })
            if cycles[-1]["step_profit_ex"] <= 0:
                tier["remain_div"] = 0
                break
        if cycles and cycles[-1]["step_profit_ex"] <= 0:
            break

    if not cycles:
        return {**base, "level": "pass", "banner": "PASS · 계산 불가",
                "reason": "공개 재고로 1바퀴를 채울 수 없어요."}

    profitable = [c for c in cycles if c["step_profit_ex"] > 0]
    best = max(profitable, key=lambda c: c["cum_profit_ex"]) if profitable else None
    base["cycles"] = cycles
    base["best"] = best

    if best is None:
        c1 = cycles[0]
        return {**base, "level": "pass", "banner": "PASS · 적자",
                "reason": f"1바퀴 {c1['cum_profit_ex']:+.0f}엑 ({c1['cum_margin_pct']:+.1f}%)"}

    profit = best["cum_profit_ex"]
    pct = best["cum_margin_pct"]
    div_eq = profit / rate_ex_per_div if rate_ex_per_div > 0 else 0.0
    gold_per_div = (best["gold"] / div_eq) if div_eq > 0 else float("inf")
    base.update({"profit_ex": profit, "margin_pct": pct, "gold": best["gold"],
                 "gold_per_div": gold_per_div})

    if pct > 500:
        return {**base, "level": "warn", "banner": "OCR 오독 의심 · 확인",
                "reason": f"마진 {pct:+.0f}%는 소수점 누락 가능성이 커요."}
    if base["stale"]:
        return {**base, "level": "stale", "banner": "오래된 가격 · 재캡처",
                "reason": f"가격 나이 {base['age_sec']:.0f}초, 캡처 간격 {base['gap_sec']:.0f}초."}
    if profit >= cfg.go_profit_ex and gold_per_div <= cfg.go_gold_per_div:
        level, banner = "go", f"GO · {best['cycle']}바퀴 ({best['cum_items']}개 사기)"
    elif profit <= cfg.pass_profit_ex or gold_per_div > cfg.pass_gold_per_div:
        level, banner = "pass", "PASS · 골드·수익 미달"
    else:
        level, banner = "warn", f"애매 · {best['cycle']}바퀴 확인"
    return {**base, "level": level, "banner": banner, "reason": None}
