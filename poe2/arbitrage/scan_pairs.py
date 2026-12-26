#!/usr/bin/env python3
"""poe2scout SnapshotPairs로 통화 쌍 삼각 차익 후보를 찾는다.

방식: 품목-디바인 쌍 가격으로 디바인 구매가, 품목-엑잘 쌍 가격으로
엑잘 판매가, 디바인-엑잘 쌍 환율로 비용을 환산해 마진을 계산한다.
poe.ninja처럼 최대 거래량 쌍 하나로 접지 않으므로 쌍 어긋남이 보인다.

주의: 체결가 기반 스냅샷이라 현재 호가와 다를 수 있다. 골드 수수료 미포함.
가격은 VolumeTraded 비율로 계산한다. RelativePrice 비율은 마진을 부풀려 쓰지 않는다.
후보 판정은 인게임 호가를 calc.py에 넣어 확정한다.
"""
import json
import urllib.parse
import urllib.request

BASE = "https://api.poe2scout.com/poe2"
LEAGUE = "Conquerors of Wraeclast"
MIN_VOLUME = 5000  # 양쪽 쌍 거래량 하한 (엑잘 환산)
MIN_MARGIN = 0.20


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "sheri research github ce5jsk-lab"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def sides(p):
    return [
        (p["CurrencyOne"]["ApiId"], p["CurrencyOne"]["Text"], p["CurrencyOneData"]),
        (p["CurrencyTwo"]["ApiId"], p["CurrencyTwo"]["Text"], p["CurrencyTwoData"]),
    ]


def main():
    pairs = get(f"{BASE}/Leagues/{urllib.parse.quote(LEAGUE)}/SnapshotPairs")
    div_ex = None
    item_div, item_ex = {}, {}
    for p in pairs:
        s = sides(p)
        ids = {x[0] for x in s}
        if ids == {"divine", "exalted"}:
            d = {x[0]: x[2] for x in s}
            div_ex = d["exalted"]["VolumeTraded"] / d["divine"]["VolumeTraded"]
        for a, b in [(s[0], s[1]), (s[1], s[0])]:
            if not a[2]["RelativePrice"] or not b[2]["RelativePrice"]:
                continue
            if b[0] == "divine" and a[0] not in ("exalted", "chaos"):
                item_div[a[0]] = (a[1], b[2]["VolumeTraded"] / a[2]["VolumeTraded"] if a[2]["VolumeTraded"] else 0, p["Volume"])
            if b[0] == "exalted" and a[0] not in ("divine", "chaos"):
                item_ex[a[0]] = (a[1], b[2]["VolumeTraded"] / a[2]["VolumeTraded"] if a[2]["VolumeTraded"] else 0, p["Volume"])

    print(f"# 리그 {LEAGUE}, 디바인-엑잘 환율 {div_ex:.1f}ex, 쌍 {len(pairs)}개")
    print(f"# 기준: 양쪽 거래량 {MIN_VOLUME}ex 이상, 마진 {MIN_MARGIN*100:.0f}% 이상, 골드 수수료 미포함")
    rows = []
    for i, (name, divprice, vol_d) in item_div.items():
        if i in item_ex and divprice > 0:
            _, exprice, vol_e = item_ex[i]
            margin = exprice / (divprice * div_ex) - 1
            if margin >= MIN_MARGIN and vol_d >= MIN_VOLUME and vol_e >= MIN_VOLUME:
                rows.append((margin, name, divprice, exprice, vol_d, vol_e))
    if not rows:
        print("후보 없음")
    for r in sorted(rows, reverse=True):
        print(f"{r[1]:35s} 마진 {r[0]*100:+.1f}% 구매 {r[2]:.3f}div 판매 {r[3]:.1f}ex "
              f"거래량 div쌍 {r[4]:.0f} ex쌍 {r[5]:.0f}")


if __name__ == "__main__":
    main()
