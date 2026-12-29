#!/usr/bin/env python3
"""[톰] PoE2 화폐 차익 스캐너 독립 사본 (v0.6)
- 2026-12-27 02:00 KST 실전 검증 및 제리 개선안 4가지 반영:
  1) avg_margin > 100% 버리지 않고 priority_anomalies로 분리 출력
  2) 직전 2시간(총 3시간) 연속 유지(persist_hours) 판별
  3) 거래량 하한 50->100, 하한 마진 20%->40% (1디≤3개 초고단가만 50 허용)
  4) div->ex 사전 환전 추정 골드(엑잘 1개≈115골드) 병기
- v0.5 (2026-12-28): 고단가 알짜 트랙(>= 0.2디/개 = 1디당 <= 5개) 별도 섹션 `high_price` 추가.
  기존 섹션·필터·카운트는 그대로 두고, 원본 API 구조(ratio_values·fetch_digest)와
  이름 사전(poe2/dicts/name-dictionary-currency.md)을 재사용한다.
  · EX -> DIV: avg_margin >= 40% AND low_margin >= 0% (low_margin < 0% 대형은 참고 최대 3건 ex_div_ref)
  · CH -> DIV: avg_margin >= 15% AND low_margin >= -10% (low_margin < 0%는 [호가주의] 경고)
- v0.6 (2026-12-28): 100% 상한 해제 + 진짜 DIV 매수벽(DIV매수대기) 필수 + 틈새 `niche` 섹션.
  · MAIN: avg_margin > 100% 항목을 더 이상 메인에서 빼지 않는다. stage4 전부 `hits`에 두고
    `extreme_margin`/`tag="[초고마진/호가확인]"`만 부착. `priority_anomalies`는 이제
    진짜 DIV 매수벽이 없거나(sell_stock_div < 5디) DIV 유동성이 모자란(div_vol < 5디/h)
    후보만 담는 제외·경고 버킷(메인 hits 미포함)이다.
  · 모든 후보에 `div_stock`(DIV매수대기) · `item_stock`(매도대기) · `div_vol`(DIV/h) · `display` 문장 추가.
    (기존 키는 그대로 유지 — 추가만 한다.)
  · low_qty_hits에도 sell_stock_div >= 5디 & div_vol >= 5디/h 필수(DIV대기 0~3디 누수 차단).
  · high_price도 div_stock >= 5디 & div_vol >= 5디/h를 실제 행동 조건으로 요구, 실패분은
    excluded_no_div_wall로 분리. 모든 entry에 div_stock·item_stock·div_vol·gold_friendly 추가.
  · `niche` 섹션 신설: 1디당 20개 이하(gold_friendly, >= 0.05디/개) & DIV매수대기 >= 5디 &
    DIV >= 5디/h & 매수 품목 거래량 >= 20 인 EX -> DIV / CH -> DIV 틈새 후보
    (EX: avg >= 40%, low >= 0% / CH: avg >= 15%, low >= -10%, low < 0%는 [호가주의]).
- v0.7 (2026-12-30): `poe2/dicts/gold_fees.json`(poe2db 화폐 거래소 고정 골드 수수료, 728종) 연동.
  · 모든 후보 entry에 `est_gold_per_div`(1D어치 buy_cur 투입 → item 매수 → y 매도 왕복의
    예상 골드 수수료 = item_qty * fee(item) + out_qty * fee(y)) · `profit_per_10k_gold`
    (1만 골드당 수익, 단위 DIV = avg_margin/100 * 10000 / est_gold_per_div) · `gold_note` 추가.
  · 골드 수수료 미등록 품목은 null + gold_note="골드 미확인"으로 정직 표시(추측값 없음).
  · pending 최상위에 `gold_fees` 메타 블록(출처·기준·계산식·미확인 수) 추가. 기존 키/스키마 불변.
사용: python3 tom_scan_digest.py  (또는 SCAN_HOUR_OVERRIDE=<epoch> python3 tom_scan_digest.py)
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

LEAGUE = "Conquerors of Wraeclast"
CURRENCIES = {
    "divine": "Metadata/Items/Currency/CurrencyModValues",
    "exalted": "Metadata/Items/Currency/CurrencyAddModToRare",
    "chaos": "Metadata/Items/Currency/CurrencyRerollRare",
}
BASE = "https://web.poecdn.com/api/currency-exchange/poe2"
STATE = Path("state/state.json")

# 2026-12-27 02:00 KST 실전 검증 + 제리 개선안 4가지 반영
MIN_VOLUME = 100              # 50 -> 100 (저유동성 평균 왜곡 제거)
MIN_MARGIN = 40.0             # 20% -> 40% (1시간 지연 중 닫히는 얇은 마진 제거)
MIN_STOCK = 32
MAX_WIDTH = 3.0
MIN_SELL_STOCK_DIV = 5.0
MAX_AVG_MARGIN = 100.0        # 2026-12-28 v0.6: 상한 폐지 — 초과분도 hits에 유지하고 [초고마진/호가확인] 태그만 부착
MIN_DIV_VOLUME = 5.0          # DIV 시간당 거래량(DIV/h) 하한 — 실제 매수벽 유동성 판별

# 소량·고단가 (골드 절약) 기준
HQ_MAX_ITEMS_PER_DIV = 20.0
HQ_MIN_VOLUME = 100           # 20 -> 100
HQ_ULTRA_MIN_VOLUME = 50      # 1디당 3개 이하 초고단가만 50 허용
HQ_MIN_LOW_MARGIN = 40.0
HQ_MIN_AVG_MARGIN = 60.0

# 직전 2시간 연속 유지 판별 기준
PERSIST_AVG_MARGIN = 30.0
EX_CONV_GOLD_PER_EX = 115     # 정바람 님 실측: 엑잘 1개 ≈ 110~120골드

# ── 고단가 알짜 트랙 (1개당 >= 0.2디바인 = 1디당 <= 5개, 별도 섹션 high_price) ──
HP_MIN_DIV_PER_ITEM = Fraction(1, 5)   # 매도 평균(체결량 가중) >= 0.2디바인/개
HP_MIN_BUY_VOLUME = 100             # 매수 통화(엑잘/카오스) 시장 품목 거래량
HP_MIN_SELL_VOLUME = 100            # 매도 통화(디바인) 시장 품목 거래량
HP_EX_MIN_AVG_MARGIN = 40.0         # EX -> DIV 평균 마진 하한
HP_EX_MIN_LOW_MARGIN = 0.0          # EX -> DIV 하한 마진 하한
HP_CH_MIN_AVG_MARGIN = 15.0         # CH -> DIV 평균 마진 하한
HP_CH_MIN_LOW_MARGIN = -10.0        # CH -> DIV 하한 마진 하한 (미만은 제외, 0 미만은 [호가주의])
HP_MAX_EX = 5                       # 섹션 출력 상한
HP_MAX_CH = 5
HP_MAX_EX_REF = 3                   # EX -> DIV low_margin < 0 참고용 상한

# ── 틈새(골드 절약) 트랙: 1디당 20개 이하(>= 0.05디/개), 진짜 DIV 매수벽(DIV_stock>=5, DIV_vol>=5) ──
NICHE_MAX_ITEMS_PER_DIV = 20.0      # 1디당 20개 이하 = 골드 절약(gold_friendly)
NICHE_MIN_DIV_STOCK = 5.0           # DIV매수대기(lowest_stock[DIV]) 하한 — 0이면 maker-only 대기열
NICHE_MIN_DIV_VOLUME = 5.0          # DIV 시간당 거래량(DIV/h) 하한
NICHE_MIN_BUY_VOLUME = 20           # 매수 통화(EX/CH) 시장 품목 거래량 하한 (1~2건 노이즈 컷)
NICHE_EX_MIN_AVG_MARGIN = 40.0      # EX -> DIV 평균 마진 하한
NICHE_EX_MIN_LOW_MARGIN = 0.0       # EX -> DIV 하한 마진 하한 (미만은 ex_div_ref 참고)
NICHE_CH_MIN_AVG_MARGIN = 15.0      # CH -> DIV 평균 마진 하한
NICHE_CH_MIN_LOW_MARGIN = -10.0     # CH -> DIV 하한 마진 하한 (미만은 제외, 0 미만은 [호가주의])
NICHE_MAX_EX = 8                    # 섹션 출력 상한
NICHE_MAX_CH = 8
NICHE_MAX_EX_REF = 3
NICHE_MAX_NO_WALL = 5               # DIV매수벽 없음(제외) 표시 상한

# 이름 사전 위치 후보 (저장소 배치 · 단독 실행 사본 배치 모두 대응)
DICT_CANDIDATES = (
    Path(__file__).resolve().parent / "dict.md",
    Path(__file__).resolve().parent / "name-dictionary-currency.md",
    Path(__file__).resolve().parent.parent / "dicts" / "name-dictionary-currency.md",
    Path("dict.md"),
    Path("poe2/dicts/name-dictionary-currency.md"),
)
DICT_ROW_RE = re.compile(r"^\|\s*[^|]+\|\s*([^|]+?)\s*\|\s*`([^`]+)`")

# 골드 수수료 표 위치 후보 (저장소 배치 · 단독 실행 사본 배치 모두 대응)
GOLD_FEES_CANDIDATES = (
    Path(__file__).resolve().parent / "gold_fees.json",
    Path(__file__).resolve().parent.parent / "dicts" / "gold_fees.json",
    Path("gold_fees.json"),
    Path("poe2/dicts/gold_fees.json"),
)


def load_gold_fees():
    """poe2/dicts/gold_fees.json: {meta, by_id, by_en, by_ko}. 없으면 None."""
    for path in GOLD_FEES_CANDIDATES:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and isinstance(data.get("by_id"), dict):
            return data
    return None


def gold_metrics(gold_fees, scope, x_name, y_name, buy_per_item, sell_per_item, x_per_div, margin_pct):
    """왕복 buy -> item -> sell 골드 수수료와 1만골드당 수익(DIV).

    1D(디바인)어치 buy_cur x를 투입하는 기준:
      item_qty = x_per_div / (x per item)  (받는 아이템 수)
      out_qty  = item_qty * (y per item)   (받는 y 수 = out)
      est_gold_per_div = item_qty * fee(item) + out_qty * fee(y)
      profit_per_10k_gold = (margin_pct/100) * 10000 / est_gold_per_div  (단위 DIV)
    미등록 품목은 (None, None, "골드 미확인").
    """
    if not gold_fees or x_per_div is None:
        return None, None, "골드 미확인"
    by_id = gold_fees.get("by_id") or {}
    fee_item = by_id.get(scope)
    fee_out = by_id.get(CURRENCIES[y_name].rsplit("/", 1)[-1])
    if fee_item is None or fee_out is None:
        return None, None, "골드 미확인"
    try:
        qty = float(x_per_div) / float(buy_per_item)
        out_qty = qty * float(sell_per_item)
        gold = qty * fee_item + out_qty * fee_out
    except (TypeError, ValueError, ZeroDivisionError):
        return None, None, "골드 미확인"
    if gold <= 0:
        return None, None, "골드 미확인"
    profit_per_10k = (float(margin_pct) / 100.0) * 10000.0 / gold
    return int(round(gold)), round(profit_per_10k, 3), ""


def format_gold_suffix(e):
    """골드 수수료·1만골드당 수익 한 줄 꼬리표 (미확인은 정직 표시)."""
    g = e.get("est_gold_per_div")
    p = e.get("profit_per_10k_gold")
    if g is None or p is None:
        return " · 골드 미확인"
    return f" · 예상 골드 {g:,}/1D · 1만골드당 {p:+.3f}D"


def load_name_dictionary():
    """화폐 이름 사전: Metadata 마지막 조각(scope) -> 한글 공식명."""
    for path in DICT_CANDIDATES:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        names = {}
        for line in text.splitlines():
            m = DICT_ROW_RE.match(line)
            if m:
                names[m.group(2).split(",")[0].strip()] = m.group(1)
        if names:
            return names
    return {}


def format_main_display(e):
    """메인 파이프라인 후보(entry) 한 줄 표시 — DIV매수대기·매도대기·DIV/h 포함."""
    prefix = f"{e['tag']} " if e.get("tag") else ""
    ipd = e.get("items_per_div")
    ipd_txt = f" · 1디당 {ipd}개" if ipd is not None else ""
    name = e.get("name_ko") or e["item"].rsplit("/", 1)[-1]
    return (
        f"{prefix}{name} ({e.get('scope', '')}) {e['buy_cur']}→{e['sell_cur']} · "
        f"평균 {e['avg_margin']:+.1f}% / 하한 {e['low_margin']:+.1f}% · "
        f"DIV매수대기 {e['div_stock']}디 · 매도대기 {e['item_stock']}개 · DIV {e['div_vol']}디/h{ipd_txt} · "
        f"거래량 {e['volume']:,} · {e['persist_hours']}시간 연속{format_gold_suffix(e)}"
    )


def format_high_display(e, unit):
    """고단가·틈새 트랙(entry) 한 줄 표시 — DIV매수대기·매도대기·DIV/h 포함."""
    prefix = ""
    if e.get("tag"):
        prefix += f"{e['tag']} "
    if e.get("warn"):
        prefix += f"{e['warn']} "
    return (
        f"{prefix}{e['name_ko']} ({e['scope']}) "
        f"개당 {e['div_per_item']}디 (1디당 {e['items_per_div']}개) · "
        f"{unit} 평균 {e['buy_avg']}개/개 · "
        f"평균 {e['avg_margin']:+.1f}% / 하한 {e['low_margin']:+.1f}% · "
        f"DIV매수대기 {e['div_stock']}디 · 매도대기 {e['item_stock']}개 · DIV {e['div_vol']}디/h · "
        f"거래량 매수 {e['buy_volume']:,} / 매도 {e['sell_volume']:,} · {e['persist_hours']}시간 연속{format_gold_suffix(e)}"
    )


def save(value):
    STATE.parent.mkdir(exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, STATE)


def fetch_digest(hour):
    url = f"{BASE}/{hour}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Accept-Encoding": "identity",
            "User-Agent": "poe2-arbitrage-scan/0.4",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            if resp.headers.get("Content-Encoding", "identity") != "identity":
                raise ValueError("unsupported content-encoding")
            raw = resp.read(20_000_000)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("markets"), list):
        raise ValueError("unexpected digest schema")
    markets = {}
    for m in data["markets"]:
        if m.get("league") == LEAGUE and isinstance(m.get("market_pair"), list):
            markets[frozenset(m["market_pair"])] = m
    return markets


def ratio_values(market, numerator, denominator):
    vol = market.get("volume_traded") or {}
    if not vol.get(numerator) or not vol.get(denominator):
        return None
    avg = Fraction(vol[numerator], vol[denominator])
    extremes = []
    for key in ("lowest_ratio", "highest_ratio"):
        r = market.get(key) or {}
        if r.get(numerator) and r.get(denominator):
            extremes.append(Fraction(r[numerator], r[denominator]))
    if not extremes:
        return None
    return avg, extremes


def avg_margins_for_hour(markets):
    """Return {(item, buy_cur, sell_cur): avg_margin_pct} for persistence check."""
    out = {}
    def mkt(a, b):
        return markets.get(frozenset((a, b)))
    items = set()
    for pair in markets:
        items.update(pair)
    items -= set(CURRENCIES.values())
    for item in items:
        for x_name, x in CURRENCIES.items():
            for y_name, y in CURRENCIES.items():
                if x == y:
                    continue
                bm, sm, cm = mkt(item, x), mkt(item, y), mkt(x, y)
                if not (bm and sm and cm):
                    continue
                buy = ratio_values(bm, x, item)
                sell = ratio_values(sm, y, item)
                conv = ratio_values(cm, y, x)
                if not (buy and sell and conv):
                    continue
                out[(item, x_name, y_name)] = float(sell[0] / conv[0] / buy[0] - 1) * 100
    return out


try:
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"last_seen_hour": 0}
    if not isinstance(state, dict) or not isinstance(state.get("last_seen_hour"), int):
        raise ValueError("invalid state format")

    if state.get("pending"):
        print(json.dumps(state["pending"], ensure_ascii=False))
        sys.exit(0)

    hour = int(os.environ.get("SCAN_HOUR_OVERRIDE") or ((int(time.time()) // 3600 - 1) * 3600))
    if not os.environ.get("SCAN_HOUR_OVERRIDE") and hour <= state["last_seen_hour"]:
        sys.exit(1)

    markets = fetch_digest(hour)
    if markets is None:
        sys.exit(1)

    # 직전 1~2시간 다이제스트로 연속 유지 여부 체크
    prev_maps = []
    for delta in (3600, 7200):
        pm = fetch_digest(hour - delta)
        if pm is not None:
            prev_maps.append(avg_margins_for_hour(pm))

    def mkt(a, b):
        return markets.get(frozenset((a, b)))

    ed_m = mkt(CURRENCIES["exalted"], CURRENCIES["divine"])
    ed_r = ratio_values(ed_m, CURRENCIES["exalted"], CURRENCIES["divine"]) if ed_m else None
    ex_per_div = float(ed_r[0]) if ed_r else 380.0
    cd_m = mkt(CURRENCIES["chaos"], CURRENCIES["divine"])
    cd_r = ratio_values(cd_m, CURRENCIES["chaos"], CURRENCIES["divine"]) if cd_m else None
    ch_per_div = float(cd_r[0]) if cd_r else None
    ex_rate = float(ed_r[0]) if ed_r else None
    x_per_div_map = {"divine": 1.0, "exalted": ex_per_div, "chaos": ch_per_div}

    items = set()
    for pair in markets:
        items.update(pair)
    items -= set(CURRENCIES.values())

    name_dict = load_name_dictionary()
    gold_fees_data = load_gold_fees()

    results = []
    low_qty_hits = []

    for item in items:
        for x_name, x in CURRENCIES.items():
            for y_name, y in CURRENCIES.items():
                if x == y:
                    continue
                buy_m, sell_m, conv_m = mkt(item, x), mkt(item, y), mkt(x, y)
                if not (buy_m and sell_m and conv_m):
                    continue
                buy = ratio_values(buy_m, x, item)
                sell = ratio_values(sell_m, y, item)
                conv = ratio_values(conv_m, y, x)
                if not (buy and sell and conv):
                    continue
                volume = min(buy_m["volume_traded"].get(item, 0), sell_m["volume_traded"].get(item, 0))
                if volume < HQ_ULTRA_MIN_VOLUME:
                    continue
                avg_margin = float(sell[0] / conv[0] / buy[0] - 1) * 100
                low_margin = float(min(sell[1]) / max(conv[1]) / max(buy[1]) - 1) * 100
                sell_low = min(sell[1])
                max_qty = min(
                    Fraction(buy_m["lowest_stock"].get(item, 0)),
                    Fraction(sell_m["lowest_stock"].get(y, 0)) / sell_low,
                    Fraction(conv_m["lowest_stock"].get(x, 0)) * max(conv[1]) / sell_low,
                )
                if max_qty <= 0:
                    continue
                width = float(max(
                    max(buy[1]) / min(buy[1]),
                    max(sell[1]) / min(sell[1]),
                    max(conv[1]) / min(conv[1]),
                ))
                item_stock = int(sell_m["lowest_stock"].get(item, 0))
                if y_name == "divine":
                    sell_stock_div = float(sell_m["lowest_stock"].get(y, 0))
                    div_vol = float(sell_m["volume_traded"].get(y, 0))
                    items_per_div = float(1 / sell[0])
                else:
                    yd = mkt(y, CURRENCIES["divine"])
                    yd_ratio = ratio_values(yd, CURRENCIES["divine"], y) if yd else None
                    sell_stock_div = float(Fraction(sell_m["lowest_stock"].get(y, 0)) * yd_ratio[0]) if yd_ratio else 0.0
                    div_vol = float(Fraction(sell_m["volume_traded"].get(y, 0)) * yd_ratio[0]) if yd_ratio else 0.0
                    items_per_div = None

                # 직전 2시간 연속 유지 횟수 (현재 포함 1~3시간)
                key = (item, x_name, y_name)
                persist_hours = 1
                for pmap in prev_maps:
                    if pmap.get(key, -999) >= PERSIST_AVG_MARGIN:
                        persist_hours += 1

                # 엑잘 매수 시 사전 디→엑 환전 추정 골드 (1디바인어치 매수 기준)
                est_ex_conv_gold = None
                if x_name == "exalted" and y_name == "divine":
                    est_ex_needed = ex_per_div / (1.0 + avg_margin / 100.0)
                    est_ex_conv_gold = int(round(est_ex_needed * EX_CONV_GOLD_PER_EX, -2))

                scope = item.rsplit("/", 1)[-1]
                entry = {
                    "item": item,
                    "scope": scope,
                    "name_ko": name_dict.get(scope, scope),
                    "buy_cur": x_name,
                    "sell_cur": y_name,
                    "avg_margin": round(avg_margin, 1),
                    "low_margin": round(low_margin, 1),
                    "volume": volume,
                    "stock": int(max_qty),
                    "width": round(width, 2),
                    "sell_stock_div": round(sell_stock_div, 1),
                    "div_stock": round(sell_stock_div, 1),
                    "item_stock": item_stock,
                    "div_vol": round(div_vol, 1),
                    "items_per_div": round(items_per_div, 1) if items_per_div is not None else None,
                    "gold_friendly": bool(items_per_div is not None and items_per_div <= HQ_MAX_ITEMS_PER_DIV),
                    "persist_hours": persist_hours,
                    "est_ex_conv_gold": est_ex_conv_gold,
                }
                entry["extreme_margin"] = entry["avg_margin"] > MAX_AVG_MARGIN
                entry["tag"] = "[초고마진/호가확인]" if entry["extreme_margin"] else ""
                eg, p10k, gnote = gold_metrics(
                    gold_fees_data, scope, x_name, y_name, buy[0], sell[0],
                    x_per_div_map.get(x_name), avg_margin,
                )
                entry["est_gold_per_div"] = eg
                entry["profit_per_10k_gold"] = p10k
                entry["gold_note"] = gnote

                if volume >= MIN_VOLUME:
                    results.append(entry)

                min_hq_vol = HQ_ULTRA_MIN_VOLUME if (items_per_div is not None and items_per_div <= 3.0) else HQ_MIN_VOLUME
                if (
                    y_name == "divine"
                    and items_per_div is not None
                    and 0 < items_per_div <= HQ_MAX_ITEMS_PER_DIV
                    and volume >= min_hq_vol
                    and entry["low_margin"] >= HQ_MIN_LOW_MARGIN
                    and entry["avg_margin"] >= HQ_MIN_AVG_MARGIN
                    and entry["stock"] >= 1
                    and entry["sell_stock_div"] >= MIN_SELL_STOCK_DIV
                    and entry["div_vol"] >= MIN_DIV_VOLUME
                ):
                    low_qty_hits.append(entry)

    # ── 고단가 알짜 트랙 (>= 0.2디/개 = 1디당 <= 5개) 별도 섹션 ──
    # 기존 루프·필터·카운트는 건드리지 않고, 같은 마켓 데이터로 따로 계산한다.
    # EX->DIV / CH->DIV(DIV 매도)의 두 다리 직행 거래다. 환전 다리 없이
    # 각 통화의 1디바인 환산(체결량 가중 평균)으로 마진을 계산한다.
    # v0.6: div_stock(DIV매수대기) >= 5디 & div_vol >= 5디/h 를 실제 행동 조건으로 요구.
    # (cd_m/cd_r/ch_per_div/ex_rate 는 메인 루프 앞에서 계산해 둔 값을 그대로 쓴다.)
    hp_ex_pass, hp_ex_ref, hp_ch_pass, hp_no_wall = [], [], [], []
    for item in items:
        sell_m = mkt(item, CURRENCIES["divine"])
        if not sell_m:
            continue
        sell = ratio_values(sell_m, CURRENCIES["divine"], item)   # DIV/개
        if not sell or sell[0] < HP_MIN_DIV_PER_ITEM:
            continue
        s_avg, s_lo, s_hi = sell[0], min(sell[1]), max(sell[1])
        s_vol = sell_m["volume_traded"].get(item, 0)
        if s_vol < HP_MIN_SELL_VOLUME:
            continue
        div_stock = int(sell_m["lowest_stock"].get(CURRENCIES["divine"], 0))
        item_stock = int(sell_m["lowest_stock"].get(item, 0))
        div_vol = int(sell_m["volume_traded"].get(CURRENCIES["divine"], 0))
        scope = item.rsplit("/", 1)[-1]
        name_ko = name_dict.get(scope, scope)
        items_per_div_raw = 1.0 / float(s_avg)
        items_per_div = round(items_per_div_raw, 1)
        gold_friendly = items_per_div_raw <= NICHE_MAX_ITEMS_PER_DIV
        for x_name, rate in (("exalted", ex_rate), ("chaos", ch_per_div)):
            if rate is None:
                continue
            buy_m = mkt(item, CURRENCIES[x_name])
            if not buy_m:
                continue
            buy = ratio_values(buy_m, CURRENCIES[x_name], item)     # EX(또는 CH)/개
            if not buy:
                continue
            b_vol = buy_m["volume_traded"].get(item, 0)
            if b_vol < HP_MIN_BUY_VOLUME:
                continue
            avg_m = (float(s_avg) * rate / float(buy[0]) - 1.0) * 100.0
            low_m = (float(s_lo) * rate / float(max(buy[1])) - 1.0) * 100.0
            high_m = (float(s_hi) * rate / float(min(buy[1])) - 1.0) * 100.0
            need_avg = HP_EX_MIN_AVG_MARGIN if x_name == "exalted" else HP_CH_MIN_AVG_MARGIN
            if avg_m < need_avg:
                continue
            # 직전 2시간 연속 유지 횟수 (현재 포함 1~3시간, 트랙 기준 평균 마진 사용)
            key = (item, x_name, "divine")
            persist_hours = 1
            for pmap in prev_maps:
                if pmap.get(key, -999) >= need_avg:
                    persist_hours += 1
            quote_warn = low_m < 0.0
            unit = "EX" if x_name == "exalted" else "CH"
            extreme = round(avg_m, 1) > MAX_AVG_MARGIN
            entry = {
                "item": item,
                "scope": scope,
                "name_ko": name_ko,
                "buy_cur": x_name,
                "sell_cur": "divine",
                "div_per_item": round(float(s_avg), 3),
                "items_per_div": items_per_div,
                "buy_avg": round(float(buy[0]), 2),
                "avg_margin": round(avg_m, 1),
                "low_margin": round(low_m, 1),
                "high_margin": round(high_m, 1),
                "buy_volume": b_vol,
                "sell_volume": s_vol,
                "div_stock": div_stock,
                "item_stock": item_stock,
                "div_vol": div_vol,
                "gold_friendly": gold_friendly,
                "persist_hours": persist_hours,
                "quote_warn": quote_warn,
                "extreme_margin": extreme,
                "tag": "[초고마진/호가확인]" if extreme else "",
                "warn": "[호가주의]" if quote_warn else "",
            }
            eg, p10k, gnote = gold_metrics(
                gold_fees_data, scope, x_name, "divine", buy[0], s_avg, rate, avg_m,
            )
            entry["est_gold_per_div"] = eg
            entry["profit_per_10k_gold"] = p10k
            entry["gold_note"] = gnote
            entry["display"] = format_high_display(entry, unit)
            if div_stock < MIN_SELL_STOCK_DIV or div_vol < MIN_DIV_VOLUME:
                hp_no_wall.append(entry)   # DIV 매수벽 없음/얇음 → 즉시 매도 불가, 제외 버킷
                continue
            if x_name == "exalted":
                if low_m >= HP_EX_MIN_LOW_MARGIN:
                    hp_ex_pass.append(entry)
                else:
                    hp_ex_ref.append(entry)   # 대형이지만 호가 하한 음수: 참고용
            elif low_m >= HP_CH_MIN_LOW_MARGIN:
                hp_ch_pass.append(entry)

    hp_ex_pass.sort(key=lambda r: (-r["avg_margin"], -r["low_margin"], -r["buy_volume"]))
    hp_ex_ref.sort(key=lambda r: (-r["avg_margin"], -r["low_margin"], -r["buy_volume"]))
    # CH->DIV는 low_margin >= 0 통과분을 먼저, 그다음 [호가주의](음수) 순으로 정렬
    hp_ch_pass.sort(key=lambda r: (
        0 if r["low_margin"] >= 0.0 else 1,
        -r["avg_margin"],
        -r["low_margin"],
        -r["buy_volume"],
    ))
    hp_no_wall.sort(key=lambda r: (-r["avg_margin"], -r["low_margin"], -r["div_stock"]))
    for r in hp_no_wall:
        r["excluded_reason"] = "div_stock<5" if r["div_stock"] < MIN_SELL_STOCK_DIV else "div_vol<5"
        r["tag"] = "[DIV매수벽부족/제외]"
        r["display"] = format_high_display(r, "EX" if r["buy_cur"] == "exalted" else "CH")
    hp_ex_total, hp_ex_ref_total, hp_ch_total, hp_no_wall_total = (
        len(hp_ex_pass), len(hp_ex_ref), len(hp_ch_pass), len(hp_no_wall)
    )
    hp_ex_pass = hp_ex_pass[:HP_MAX_EX]
    hp_ex_ref = hp_ex_ref[:HP_MAX_EX_REF]
    hp_ch_pass = hp_ch_pass[:HP_MAX_CH]
    hp_no_wall = hp_no_wall[:HP_MAX_EX_REF]

    # ── 틈새(골드 절약) 트랙: 1디당 20개 이하 & 진짜 DIV 매수벽(DIV매수대기>=5디, DIV>=5디/h) ──
    # EX->DIV / CH->DIV 직행. 고단가 트랙보다 완화: 1디당 20개 이하(>=0.05디/개), 매수 품목 거래량 20+.
    niche_ex_pass, niche_ex_ref, niche_ch_pass, niche_no_wall = [], [], [], []
    for item in items:
        sell_m = mkt(item, CURRENCIES["divine"])
        if not sell_m:
            continue
        sell = ratio_values(sell_m, CURRENCIES["divine"], item)   # DIV/개
        if not sell:
            continue
        s_avg, s_lo, s_hi = sell[0], min(sell[1]), max(sell[1])
        ipd_raw = 1.0 / float(s_avg)
        if ipd_raw > NICHE_MAX_ITEMS_PER_DIV:
            continue                                  # 1디당 20개 초과 → 골드 과다
        div_vol = int(sell_m["volume_traded"].get(CURRENCIES["divine"], 0))
        if div_vol < NICHE_MIN_DIV_VOLUME:
            continue                                  # DIV 유동성 실패(DIV 5디/h 미만)
        div_stock = int(sell_m["lowest_stock"].get(CURRENCIES["divine"], 0))
        item_stock = int(sell_m["lowest_stock"].get(item, 0))
        s_vol = int(sell_m["volume_traded"].get(item, 0))
        scope = item.rsplit("/", 1)[-1]
        name_ko = name_dict.get(scope, scope)
        for x_name, rate in (("exalted", ex_rate), ("chaos", ch_per_div)):
            if rate is None:
                continue
            buy_m = mkt(item, CURRENCIES[x_name])
            if not buy_m:
                continue
            buy = ratio_values(buy_m, CURRENCIES[x_name], item)
            if not buy:
                continue
            b_vol = int(buy_m["volume_traded"].get(item, 0))
            if b_vol < NICHE_MIN_BUY_VOLUME:
                continue
            avg_m = (float(s_avg) * rate / float(buy[0]) - 1.0) * 100.0
            low_m = (float(s_lo) * rate / float(max(buy[1])) - 1.0) * 100.0
            high_m = (float(s_hi) * rate / float(min(buy[1])) - 1.0) * 100.0
            need_avg = NICHE_EX_MIN_AVG_MARGIN if x_name == "exalted" else NICHE_CH_MIN_AVG_MARGIN
            if avg_m < need_avg:
                continue
            key = (item, x_name, "divine")
            persist_hours = 1
            for pmap in prev_maps:
                if pmap.get(key, -999) >= need_avg:
                    persist_hours += 1
            quote_warn = low_m < 0.0
            unit = "EX" if x_name == "exalted" else "CH"
            extreme = round(avg_m, 1) > MAX_AVG_MARGIN
            entry = {
                "item": item,
                "scope": scope,
                "name_ko": name_ko,
                "buy_cur": x_name,
                "sell_cur": "divine",
                "div_per_item": round(float(s_avg), 3),
                "items_per_div": round(ipd_raw, 1),
                "buy_avg": round(float(buy[0]), 2),
                "avg_margin": round(avg_m, 1),
                "low_margin": round(low_m, 1),
                "high_margin": round(high_m, 1),
                "buy_volume": b_vol,
                "sell_volume": s_vol,
                "div_stock": div_stock,
                "item_stock": item_stock,
                "div_vol": div_vol,
                "gold_friendly": True,
                "persist_hours": persist_hours,
                "quote_warn": quote_warn,
                "extreme_margin": extreme,
                "tag": "[초고마진/호가확인]" if extreme else "",
                "warn": "[호가주의]" if quote_warn else "",
            }
            eg, p10k, gnote = gold_metrics(
                gold_fees_data, scope, x_name, "divine", buy[0], s_avg, rate, avg_m,
            )
            entry["est_gold_per_div"] = eg
            entry["profit_per_10k_gold"] = p10k
            entry["gold_note"] = gnote
            entry["display"] = format_high_display(entry, unit)
            if div_stock < NICHE_MIN_DIV_STOCK:
                niche_no_wall.append(entry)   # DIV매수대기 0~4디 → maker-only 대기열, 제외
                continue
            if x_name == "exalted":
                if low_m >= NICHE_EX_MIN_LOW_MARGIN:
                    niche_ex_pass.append(entry)
                else:
                    niche_ex_ref.append(entry)
            elif low_m >= NICHE_CH_MIN_LOW_MARGIN:
                niche_ch_pass.append(entry)

    niche_ex_pass.sort(key=lambda r: (-r["avg_margin"], -r["low_margin"], -r["div_vol"]))
    niche_ex_ref.sort(key=lambda r: (-r["avg_margin"], -r["low_margin"], -r["div_vol"]))
    niche_ch_pass.sort(key=lambda r: (
        0 if r["low_margin"] >= 0.0 else 1,
        -r["avg_margin"],
        -r["low_margin"],
        -r["div_vol"],
    ))
    niche_no_wall.sort(key=lambda r: (-r["avg_margin"], -r["low_margin"], -r["div_stock"]))
    for r in niche_no_wall:
        r["excluded_reason"] = "div_stock<5" if r["div_stock"] < NICHE_MIN_DIV_STOCK else "div_vol<5"
        r["tag"] = "[DIV매수벽부족/제외]"
        r["display"] = format_high_display(r, "EX" if r["buy_cur"] == "exalted" else "CH")
    niche_ex_total, niche_ex_ref_total, niche_ch_total, niche_no_wall_total = (
        len(niche_ex_pass), len(niche_ex_ref), len(niche_ch_pass), len(niche_no_wall)
    )
    niche_ex_pass = niche_ex_pass[:NICHE_MAX_EX]
    niche_ex_ref = niche_ex_ref[:NICHE_MAX_EX_REF]
    niche_ch_pass = niche_ch_pass[:NICHE_MAX_CH]
    niche_no_wall = niche_no_wall[:NICHE_MAX_NO_WALL]

    stage1 = [r for r in results if r["low_margin"] >= MIN_MARGIN]
    stage2 = [r for r in stage1 if r["stock"] >= MIN_STOCK]
    stage3 = [r for r in stage2 if r["width"] <= MAX_WIDTH]
    stage4 = [
        r for r in stage3
        if r["sell_stock_div"] >= MIN_SELL_STOCK_DIV and r["div_vol"] >= MIN_DIV_VOLUME
    ]

    # 2026-12-28 v0.6: avg_margin 상한(100%) 폐지 — stage4 전부 메인 hits.
    # avg_margin > MAX_AVG_MARGIN 항목은 extreme_margin/tag([초고마진/호가확인])만 달고 그대로 노출한다.
    hits = sorted(
        stage4,
        key=lambda r: (-r["persist_hours"], -r["low_margin"], -r["volume"]),
    )
    for r in hits:
        r["display"] = format_main_display(r)
    # 진짜 DIV 매수벽(DIV매수대기 < 5디) 또는 DIV 유동성(< 5디/h)이 없어 제외된 후보만 경고 버킷에 남긴다.
    priority_anomalies = sorted(
        [r for r in stage3 if r["sell_stock_div"] < MIN_SELL_STOCK_DIV or r["div_vol"] < MIN_DIV_VOLUME],
        key=lambda r: (-r["persist_hours"], -r["low_margin"], -r["volume"]),
    )
    for r in priority_anomalies:
        r["excluded_reason"] = "div_stock<5" if r["sell_stock_div"] < MIN_SELL_STOCK_DIV else "div_vol<5"
        r["tag"] = "[DIV매수벽부족/제외]"
        r["display"] = format_main_display(r)
    for r in low_qty_hits:
        r["display"] = format_main_display(r)
    low_qty_hits.sort(
        key=lambda r: (
            0 if r["persist_hours"] >= 2 else 1,
            0 if r["buy_cur"] == "chaos" else 1,
            -r["low_margin"],
            -r["volume"],
        )
    )

    kst = datetime.timezone(datetime.timedelta(hours=9))
    when_str = datetime.datetime.fromtimestamp(hour, kst).strftime("%Y-%m-%d %H:%M KST")

    if (
        not hits and not priority_anomalies and not low_qty_hits
        and not hp_ex_pass and not hp_ch_pass
        and not niche_ex_pass and not niche_ch_pass
    ):
        if not os.environ.get("SCAN_HOUR_OVERRIDE"):
            save({"last_seen_hour": hour})
        sys.exit(1)

    high_price = {
        "criteria": {
            "min_div_per_item": 0.2,
            "min_buy_volume": HP_MIN_BUY_VOLUME,
            "min_sell_volume": HP_MIN_SELL_VOLUME,
            "min_div_stock": MIN_SELL_STOCK_DIV,
            "min_div_volume": MIN_DIV_VOLUME,
            "ex_to_div": f"avg_margin >= {HP_EX_MIN_AVG_MARGIN:g}% and low_margin >= {HP_EX_MIN_LOW_MARGIN:g}%",
            "ch_to_div": f"avg_margin >= {HP_CH_MIN_AVG_MARGIN:g}% and low_margin >= {HP_CH_MIN_LOW_MARGIN:g}% (low_margin < 0% -> [호가주의])",
            "div_wall": f"div_stock >= {MIN_SELL_STOCK_DIV:g} and div_vol >= {MIN_DIV_VOLUME:g} (failing -> excluded_no_div_wall)",
        },
        "counts": {
            "ex_div": hp_ex_total,
            "ex_div_shown": len(hp_ex_pass),
            "ex_div_ref_low_negative": hp_ex_ref_total,
            "ex_div_ref_shown": len(hp_ex_ref),
            "ch_div": hp_ch_total,
            "ch_div_shown": len(hp_ch_pass),
            "ch_div_quote_warn": sum(1 for r in hp_ch_pass if r["quote_warn"]),
            "excluded_no_div_wall": hp_no_wall_total,
            "excluded_no_div_wall_shown": len(hp_no_wall),
        },
        "ex_div": hp_ex_pass,
        "ex_div_ref": hp_ex_ref,
        "ch_div": hp_ch_pass,
        "excluded_no_div_wall": hp_no_wall,
    }

    niche = {
        "criteria": {
            "max_items_per_div": NICHE_MAX_ITEMS_PER_DIV,
            "min_div_stock": NICHE_MIN_DIV_STOCK,
            "min_div_volume": NICHE_MIN_DIV_VOLUME,
            "min_buy_volume": NICHE_MIN_BUY_VOLUME,
            "ex_to_div": f"avg_margin >= {NICHE_EX_MIN_AVG_MARGIN:g}% and low_margin >= {NICHE_EX_MIN_LOW_MARGIN:g}% (low_margin < 0% -> ex_div_ref)",
            "ch_to_div": f"avg_margin >= {NICHE_CH_MIN_AVG_MARGIN:g}% and low_margin >= {NICHE_CH_MIN_LOW_MARGIN:g}% (low_margin < 0% -> [호가주의])",
        },
        "counts": {
            "ex_div": niche_ex_total,
            "ex_div_shown": len(niche_ex_pass),
            "ex_div_ref_low_negative": niche_ex_ref_total,
            "ex_div_ref_shown": len(niche_ex_ref),
            "ch_div": niche_ch_total,
            "ch_div_shown": len(niche_ch_pass),
            "ch_div_quote_warn": sum(1 for r in niche_ch_pass if r["quote_warn"]),
            "excluded_no_div_wall": niche_no_wall_total,
            "excluded_no_div_wall_shown": len(niche_no_wall),
        },
        "ex_div": niche_ex_pass,
        "ex_div_ref": niche_ex_ref,
        "ch_div": niche_ch_pass,
        "excluded_no_div_wall": niche_no_wall,
    }

    # 골드 수수료 메타(출처·계산식·출력 중 미확인 수). 기존 키 추가만 한다.
    gold_meta = (gold_fees_data or {}).get("meta", {})
    gold_out_entries = {
        id(r): r for r in (
            hits + priority_anomalies + low_qty_hits
            + hp_ex_pass + hp_ex_ref + hp_ch_pass + hp_no_wall
            + niche_ex_pass + niche_ex_ref + niche_ch_pass + niche_no_wall
        )
    }
    gold_fees_block = {
        "loaded": bool(gold_fees_data),
        "items_by_id": len((gold_fees_data or {}).get("by_id", {})),
        "source_urls": gold_meta.get("source_urls"),
        "fetched_at": gold_meta.get("fetched_at"),
        "basis": "1D(디바인)어치 buy_cur x 투입 → item 매수 → y 매도 왕복",
        "formula_est_gold_per_div": "item_qty * fee(item) + out_qty * fee(y); item_qty = x_per_div / (x per item), out_qty = item_qty * (y per item). 환전 다리(y→x) 골드 제외.",
        "formula_profit_per_10k_gold": "(avg_margin/100) * 10000 / est_gold_per_div",
        "profit_per_10k_gold_unit": "DIV",
        "unknown_in_output": sum(
            1 for r in gold_out_entries.values() if r.get("est_gold_per_div") is None
        ),
    }

    pending = {
        "hour": hour,
        "when_kst": when_str,
        "prev_hours_loaded": len(prev_maps),
        "counts": {
            "stage1": len(stage1),
            "stage2": len(stage2),
            "stage3": len(stage3),
            "stage4": len(stage4),
            "hits": len(hits),
            "hits_extreme_margin": sum(1 for r in hits if r["extreme_margin"]),
            "priority_anomalies": len(priority_anomalies),
            "excluded_no_div_wall": len(priority_anomalies),
            "low_qty_hits": len(low_qty_hits),
            "high_price_ex_div": hp_ex_total,
            "high_price_ex_div_ref": hp_ex_ref_total,
            "high_price_ch_div": hp_ch_total,
            "high_price_excluded_no_div_wall": hp_no_wall_total,
            "niche_ex_div": niche_ex_total,
            "niche_ex_div_ref": niche_ex_ref_total,
            "niche_ch_div": niche_ch_total,
            "niche_excluded_no_div_wall": niche_no_wall_total,
        },
        "priority_anomalies": priority_anomalies[:5],
        "low_qty_hits": low_qty_hits[:6],
        "hits": hits[:5],
        "high_price": high_price,
        "niche": niche,
        "gold_fees": gold_fees_block,
    }
    if not os.environ.get("SCAN_HOUR_OVERRIDE"):
        save({"last_seen_hour": hour, "pending": pending})
    print(json.dumps(pending, ensure_ascii=False))
    sys.exit(0)
except (OSError, ValueError, TypeError, KeyError, ZeroDivisionError) as err:
    print(f"poe2 digest check failed: {err}", file=sys.stderr)
    sys.exit(2)
