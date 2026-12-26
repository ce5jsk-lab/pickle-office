#!/usr/bin/env python3
"""GGG 시간별 다이제스트 기반 통화 쌍 어긋남 스캐너.

어플 방식 재현: 품목-통화X, 품목-통화Y, 통화Y-통화X 쌍별 시장 데이터를
따로 받아 삼각 마진을 계산한다. poe.ninja처럼 최대 거래량 쌍 하나로
접지 않는다.

- 체결 평균 마진: 매도 수입(Y/품목) / 환전 비용(Y/X) / 매수 비용(X/품목) - 1
  각 비율은 거래량 가중 체결 평균(volume_traded 비율).
- 하한 마진: 매수 비용은 극값 중 가장 비싼 값, 매도 수입은 가장 싼 값,
  환전 비용은 가장 비싼 값을 쓴다. 극값은 이상 거래 하나로 정해질 수
  있어 과하게 보수적일 수 있다.
- 20% 기준은 하한 마진에 적용한다. 체결 평균 마진은 참고로 같이 표시.
- 거래량은 두 품목 시장의 품목 거래량 중 작은 쪽, 재고는 얇은 쪽 표시.
  재고 단위(거래 단위 수인지 품목 수인지)는 다이제스트 기준 미확인.
- 품목 이름은 Metadata 경로 그대로 표시한다. 한글명은 이름 사전으로
  확인한 뒤에만 붙인다.

자료: https://web.poecdn.com/api/currency-exchange/poe2/<지난 시간 유닉스 시각>
현재 시간은 공개되지 않고 지난 시간부터 나온다.
"""
import argparse
import datetime
import json
import time
import urllib.request
from fractions import Fraction

LEAGUE = "Conquerors of Wraeclast"
CURRENCIES = {
    "divine": "Metadata/Items/Currency/CurrencyModValues",
    "exalted": "Metadata/Items/Currency/CurrencyAddModToRare",
    "chaos": "Metadata/Items/Currency/CurrencyRerollRare",
}
BASE = "https://web.poecdn.com/api/currency-exchange/poe2"


def fetch(hour):
    req = urllib.request.Request(f"{BASE}/{hour}",
                                 headers={"User-Agent": "poe2-arbitrage-scan/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ratio_values(market, numerator, denominator):
    """시장에서 numerator/denominator 비율의 (체결 평균, 극값 목록)을 반환."""
    vol = market["volume_traded"]
    if not vol.get(numerator) or not vol.get(denominator):
        return None
    avg = Fraction(vol[numerator], vol[denominator])
    extremes = []
    for key in ("lowest_ratio", "highest_ratio"):
        r = market[key]
        if r.get(numerator) and r.get(denominator):
            extremes.append(Fraction(r[numerator], r[denominator]))
    if not extremes:
        return None
    return avg, extremes


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--min-volume", type=int, default=50,
                   help="품목 거래량 하한(두 시장 중 작은 쪽)")
    p.add_argument("--min-margin", type=float, default=20.0,
                   help="하한 마진 기준(%)")
    p.add_argument("--hour", type=int, help="다이제스트 시각(유닉스, 시간 단위)")
    a = p.parse_args()

    hour = a.hour or (int(time.time()) // 3600 - 1) * 3600
    data = fetch(hour)
    markets = {}
    for m in data["markets"]:
        if m["league"] != LEAGUE:
            continue
        markets[frozenset(m["market_pair"])] = m

    def market(x, y):
        return markets.get(frozenset((x, y)))

    items = set()
    for pair in markets:
        items.update(pair)
    items -= set(CURRENCIES.values())

    results = []
    for item in items:
        for x_name, x in CURRENCIES.items():
            for y_name, y in CURRENCIES.items():
                if x == y:
                    continue
                buy_m, sell_m, conv_m = market(item, x), market(item, y), market(x, y)
                if not (buy_m and sell_m and conv_m):
                    continue
                buy = ratio_values(buy_m, x, item)      # X/품목
                sell = ratio_values(sell_m, y, item)    # Y/품목
                conv = ratio_values(conv_m, y, x)       # Y/X
                if not (buy and sell and conv):
                    continue
                volume = min(buy_m["volume_traded"].get(item, 0),
                             sell_m["volume_traded"].get(item, 0))
                if volume < a.min_volume:
                    continue
                avg_margin = sell[0] / conv[0] / buy[0] - 1
                low_margin = min(sell[1]) / max(conv[1]) / max(buy[1]) - 1
                # 최대 수량(품목 개수): 매수 시장 품목 재고,
                # 매도 통화 재고/매도 하한 가격,
                # 환전 시장 매수 통화 재고*환전 상한 비율/매도 하한 가격 중 최소.
                sell_low = min(sell[1])
                max_qty = min(
                    Fraction(buy_m["lowest_stock"].get(item, 0)),
                    Fraction(sell_m["lowest_stock"].get(y, 0)) / sell_low,
                    Fraction(conv_m["lowest_stock"].get(x, 0)) * max(conv[1]) / sell_low,
                )
                if max_qty <= 0:
                    continue
                # 비율 극값 폭(최대/최소), 세 시장 모두
                width = max(max(buy[1]) / min(buy[1]),
                            max(sell[1]) / min(sell[1]),
                            max(conv[1]) / min(conv[1]))
                # 매도 통화 재고의 디바인 환산: 통화-디바인 체결 평균 사용
                if y_name == "divine":
                    sell_stock_div = Fraction(sell_m["lowest_stock"].get(y, 0))
                else:
                    yd = market(y, CURRENCIES["divine"])
                    yd_ratio = ratio_values(yd, CURRENCIES["divine"], y) if yd else None
                    sell_stock_div = (Fraction(sell_m["lowest_stock"].get(y, 0)) * yd_ratio[0]
                                      if yd_ratio else Fraction(0))
                results.append({
                    "item": item, "buy_cur": x_name, "sell_cur": y_name,
                    "avg_margin": float(avg_margin) * 100,
                    "low_margin": float(low_margin) * 100,
                    "volume": volume, "stock": float(max_qty),
                    "width": float(width), "sell_stock_div": float(sell_stock_div),
                })

    kst = datetime.timezone(datetime.timedelta(hours=9))
    when = datetime.datetime.fromtimestamp(hour, kst)
    print(f"# 다이제스트 시각 {when:%Y-%m-%d %H:%M} KST (지난 시간 자료, 현재 호가 아님)")
    print(f"# 리그 {LEAGUE}, 품목 거래량 {a.min_volume}개 이상, 하한 마진 {a.min_margin}% 이상만 후보")
    print("# 재고 단위 미확인, 극값 하한은 이상 거래로 과하게 보수적일 수 있음")
    print("# 전제: 최대 수량 0인 건은 단계 집계 전에 제외")
    print("# 품목 이름은 Metadata 경로, 한글명은 이름 사전 확인 후 표시")
    stage1 = [r for r in results if r["low_margin"] >= a.min_margin]
    stage2 = [r for r in stage1 if r["stock"] >= 32]
    stage3 = [r for r in stage2 if r["width"] <= 3]
    stage4 = [r for r in stage3 if r["sell_stock_div"] >= 5]
    hits = [r for r in stage4 if r["avg_margin"] <= 100]
    anomalies = [r for r in stage4 if r["avg_margin"] > 100]
    print(f"# 거름 단계: 하한 {a.min_margin}% 이상 {len(stage1)}건 -> 최대수량 32개 이상 {len(stage2)}건 "
          f"-> 극값 폭 3배 이하 {len(stage3)}건 -> 매도 재고 5디바인 이상 {len(stage4)}건 "
          f"-> 평균 마진 100% 이하 {len(hits)}건 (이상 신호 {len(anomalies)}건)")
    hits.sort(key=lambda r: r["low_margin"], reverse=True)
    if not hits:
        print("후보 없음: 하한 마진 기준을 넘는 품목이 없습니다.")
        # 참고: 체결 평균 마진 상위만 표시(후보 아님)
        top = sorted(results, key=lambda r: r["avg_margin"], reverse=True)[:5]
        for r in top:
            print(f"참고 {r['item']} {r['buy_cur']}->{r['sell_cur']} "
                  f"평균 {r['avg_margin']:+.1f}% 하한 {r['low_margin']:+.1f}% "
                  f"거래량 {r['volume']} 최대수량 {r['stock']:.0f}")
        return
    for r in hits:
        print(f"{r['item']} {r['buy_cur']}->{r['sell_cur']} "
              f"하한 {r['low_margin']:+.1f}% 평균 {r['avg_margin']:+.1f}% "
              f"거래량 {r['volume']} 최대수량 {r['stock']:.0f}")


if __name__ == "__main__":
    main()
