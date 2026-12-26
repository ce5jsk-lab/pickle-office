#!/usr/bin/env python3
"""PoE2 화폐 차익 후보 스캐너.

poe.ninja 교환 데이터에서 아이템 가격(디바인 기준)과
최대 거래량 통화 쌍의 실제 환율을 대조해, 통화 간 가격 불일치가
큰 후보를 찾는다. 후보일 뿐이며 실제 체결가는 인게임 교환소에서
확인해야 한다. 호가 차이와 골드 수수료는 반영되지 않는다.
"""
import json
import sys
import urllib.parse
import urllib.request

LEAGUE = "Conquerors of Wraeclast"
CATEGORIES = ["Currency", "Fragments", "Essences", "Runes", "SoulCores",
              "Delirium", "Ritual", "Expedition", "Breach", "Abyss"]
BASE = "https://poe.ninja/poe2/api/economy/exchange/current/overview"


def fetch(category):
    q = urllib.parse.urlencode({"league": LEAGUE, "type": category})
    req = urllib.request.Request(f"{BASE}?{q}",
                                 headers={"User-Agent": "poe2-arbitrage-scan/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    min_volume = float(sys.argv[1]) if len(sys.argv) > 1 else 50
    candidates = []
    for cat in CATEGORIES:
        try:
            data = fetch(cat)
        except Exception as e:
            print(f"# {cat}: 가져오기 실패 ({e})", file=sys.stderr)
            continue
        rates = data["core"]["rates"]  # 1 divine = rates[exalted] ex, rates[chaos] chaos
        names = {i["id"]: i["name"] for i in data.get("items", [])}
        for line in data.get("lines", []):
            div_price = line["primaryValue"]
            volume = line.get("volumePrimaryValue", 0)
            pair = line.get("maxVolumeCurrency")
            pair_rate = line.get("maxVolumeRate")
            if not pair or not pair_rate or volume < min_volume:
                continue
            # maxVolumeRate: pair 통화 1개당 아이템 개수
            # 예: 연금술 오브 쌍 chaos 12.41 = 카오스 1개로 연금술 12.41개
            if pair == "divine":
                actual = 1 / pair_rate
            elif pair in rates:
                actual = 1 / (pair_rate * rates[pair])
            else:
                continue
            implied = div_price
            if implied <= 0 or actual <= 0:
                continue
            gap = (actual - implied) / implied * 100
            candidates.append({
                "name": names.get(line["id"], line["id"]),
                "category": cat,
                "div_price": div_price,
                "pair": pair,
                "pair_rate": pair_rate,
                "pair_div": actual,
                "gap_pct": gap,
                "volume_div": volume,
            })
    candidates.sort(key=lambda c: abs(c["gap_pct"]), reverse=True)
    print(f"# 리그 {LEAGUE}, 거래량 {min_volume}디바인 이상, 후보 {len(candidates)}개")
    print("# gap 양수 = 최대 거래량 통화 쌍으로 팔 때 디바인 환산가가 더 높음")
    for c in candidates[:30]:
        print(f"{c['name']:40s} {c['category']:12s} "
              f"가격 {c['div_price']:.4f}div  쌍 {c['pair']} {c['pair_rate']} "
              f"(환산 {c['pair_div']:.4f}div)  차이 {c['gap_pct']:+.1f}%  "
              f"거래량 {c['volume_div']:.0f}div")


if __name__ == "__main__":
    main()
