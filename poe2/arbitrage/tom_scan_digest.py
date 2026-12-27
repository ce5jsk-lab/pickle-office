#!/usr/bin/env python3
"""[톰] PoE2 화폐 차익 스캐너 독립 사본 (v0.5)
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
MAX_AVG_MARGIN = 100.0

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

# 이름 사전 위치 후보 (저장소 배치 · 단독 실행 사본 배치 모두 대응)
DICT_CANDIDATES = (
    Path(__file__).resolve().parent / "dict.md",
    Path(__file__).resolve().parent / "name-dictionary-currency.md",
    Path(__file__).resolve().parent.parent / "dicts" / "name-dictionary-currency.md",
    Path("dict.md"),
    Path("poe2/dicts/name-dictionary-currency.md"),
)
DICT_ROW_RE = re.compile(r"^\|\s*[^|]+\|\s*([^|]+?)\s*\|\s*`([^`]+)`")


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

    items = set()
    for pair in markets:
        items.update(pair)
    items -= set(CURRENCIES.values())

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
                if y_name == "divine":
                    sell_stock_div = float(sell_m["lowest_stock"].get(y, 0))
                    items_per_div = float(1 / sell[0])
                else:
                    yd = mkt(y, CURRENCIES["divine"])
                    yd_ratio = ratio_values(yd, CURRENCIES["divine"], y) if yd else None
                    sell_stock_div = float(Fraction(sell_m["lowest_stock"].get(y, 0)) * yd_ratio[0]) if yd_ratio else 0.0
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

                entry = {
                    "item": item,
                    "buy_cur": x_name,
                    "sell_cur": y_name,
                    "avg_margin": round(avg_margin, 1),
                    "low_margin": round(low_margin, 1),
                    "volume": volume,
                    "stock": int(max_qty),
                    "width": round(width, 2),
                    "sell_stock_div": round(sell_stock_div, 1),
                    "items_per_div": round(items_per_div, 1) if items_per_div is not None else None,
                    "persist_hours": persist_hours,
                    "est_ex_conv_gold": est_ex_conv_gold,
                }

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
                ):
                    low_qty_hits.append(entry)

    # ── 고단가 알짜 트랙 (>= 0.2디/개 = 1디당 <= 5개) 별도 섹션 ──
    # 기존 루프·필터·카운트는 건드리지 않고, 같은 마켓 데이터로 따로 계산한다.
    # EX->DIV / CH->DIV(DIV 매도)의 두 다리 직행 거래다. 환전 다리 없이
    # 각 통화의 1디바인 환산(체결량 가중 평균)으로 마진을 계산한다.
    name_dict = load_name_dictionary()
    cd_m = mkt(CURRENCIES["chaos"], CURRENCIES["divine"])
    cd_r = ratio_values(cd_m, CURRENCIES["chaos"], CURRENCIES["divine"]) if cd_m else None
    ch_per_div = float(cd_r[0]) if cd_r else None
    ex_rate = float(ed_r[0]) if ed_r else None

    hp_ex_pass, hp_ex_ref, hp_ch_pass = [], [], []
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
        scope = item.rsplit("/", 1)[-1]
        name_ko = name_dict.get(scope, scope)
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
            entry = {
                "item": item,
                "scope": scope,
                "name_ko": name_ko,
                "buy_cur": x_name,
                "sell_cur": "divine",
                "div_per_item": round(float(s_avg), 3),
                "items_per_div": round(1.0 / float(s_avg), 1),
                "buy_avg": round(float(buy[0]), 2),
                "avg_margin": round(avg_m, 1),
                "low_margin": round(low_m, 1),
                "high_margin": round(high_m, 1),
                "buy_volume": b_vol,
                "sell_volume": s_vol,
                "persist_hours": persist_hours,
                "quote_warn": quote_warn,
                "warn": "[호가주의]" if quote_warn else "",
            }
            entry["display"] = (
                f"{'[호가주의] ' if quote_warn else ''}{name_ko} ({scope}) "
                f"개당 {entry['div_per_item']}디 (1디당 {entry['items_per_div']}개) · "
                f"{unit} 평균 {entry['buy_avg']}개/개 · "
                f"평균 {avg_m:+.1f}% / 하한 {low_m:+.1f}% · "
                f"거래량 매수 {b_vol:,} / 매도 {s_vol:,} · {persist_hours}시간 연속"
            )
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
    hp_ex_total, hp_ex_ref_total, hp_ch_total = len(hp_ex_pass), len(hp_ex_ref), len(hp_ch_pass)
    hp_ex_pass = hp_ex_pass[:HP_MAX_EX]
    hp_ex_ref = hp_ex_ref[:HP_MAX_EX_REF]
    hp_ch_pass = hp_ch_pass[:HP_MAX_CH]

    stage1 = [r for r in results if r["low_margin"] >= MIN_MARGIN]
    stage2 = [r for r in stage1 if r["stock"] >= MIN_STOCK]
    stage3 = [r for r in stage2 if r["width"] <= MAX_WIDTH]
    stage4 = [r for r in stage3 if r["sell_stock_div"] >= MIN_SELL_STOCK_DIV]

    # 개선안 1: avg_margin > 100% 버리지 않고 별도 우선 확인 섹션으로 분리
    hits = sorted(
        [r for r in stage4 if r["avg_margin"] <= MAX_AVG_MARGIN],
        key=lambda r: (-r["persist_hours"], -r["low_margin"], -r["volume"]),
    )
    priority_anomalies = sorted(
        [r for r in stage4 if r["avg_margin"] > MAX_AVG_MARGIN],
        key=lambda r: (-r["persist_hours"], -r["low_margin"], -r["volume"]),
    )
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

    if not hits and not priority_anomalies and not low_qty_hits and not hp_ex_pass and not hp_ch_pass:
        if not os.environ.get("SCAN_HOUR_OVERRIDE"):
            save({"last_seen_hour": hour})
        sys.exit(1)

    high_price = {
        "criteria": {
            "min_div_per_item": 0.2,
            "min_buy_volume": HP_MIN_BUY_VOLUME,
            "min_sell_volume": HP_MIN_SELL_VOLUME,
            "ex_to_div": f"avg_margin >= {HP_EX_MIN_AVG_MARGIN:g}% and low_margin >= {HP_EX_MIN_LOW_MARGIN:g}%",
            "ch_to_div": f"avg_margin >= {HP_CH_MIN_AVG_MARGIN:g}% and low_margin >= {HP_CH_MIN_LOW_MARGIN:g}% (low_margin < 0% -> [호가주의])",
        },
        "counts": {
            "ex_div": hp_ex_total,
            "ex_div_shown": len(hp_ex_pass),
            "ex_div_ref_low_negative": hp_ex_ref_total,
            "ex_div_ref_shown": len(hp_ex_ref),
            "ch_div": hp_ch_total,
            "ch_div_shown": len(hp_ch_pass),
            "ch_div_quote_warn": sum(1 for r in hp_ch_pass if r["quote_warn"]),
        },
        "ex_div": hp_ex_pass,
        "ex_div_ref": hp_ex_ref,
        "ch_div": hp_ch_pass,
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
            "priority_anomalies": len(priority_anomalies),
            "low_qty_hits": len(low_qty_hits),
            "high_price_ex_div": hp_ex_total,
            "high_price_ex_div_ref": hp_ex_ref_total,
            "high_price_ch_div": hp_ch_total,
        },
        "priority_anomalies": priority_anomalies[:5],
        "low_qty_hits": low_qty_hits[:6],
        "hits": hits[:5],
        "high_price": high_price,
    }
    if not os.environ.get("SCAN_HOUR_OVERRIDE"):
        save({"last_seen_hour": hour, "pending": pending})
    print(json.dumps(pending, ensure_ascii=False))
    sys.exit(0)
except (OSError, ValueError, TypeError, KeyError, ZeroDivisionError) as err:
    print(f"poe2 digest check failed: {err}", file=sys.stderr)
    sys.exit(2)
