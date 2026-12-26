#!/usr/bin/env python3
"""PoE2 화폐 차익 후보 스캐너.

poe.ninja 교환 데이터로 인게임 호가를 확인할 가치가 있는 품목을 추린다.
차익 예측이 아니다. 저가·고거래량 목록과 변동성 목록으로 나눠 보여주며,
실제 차익 여부는 인게임 호가를 calc.py에 넣어야만 판정된다.
호가 차이와 골드 수수료는 반영되지 않는다.
"""
import datetime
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
    min_volume = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    candidates = []
    for cat in CATEGORIES:
        try:
            data = fetch(cat)
        except Exception as e:
            print(f"# {cat}: 가져오기 실패 ({e})", file=sys.stderr)
            continue
        if data["core"].get("primary") != "divine":
            print(f"# {cat}: core.primary가 divine이 아님 ({data['core'].get('primary')}), 중단", file=sys.stderr)
            continue
        rates = data["core"]["rates"]  # 1 divine = rates[exalted] ex, rates[chaos] chaos
        names = {i["id"]: i["name"] for i in data.get("items", [])}
        for line in data.get("lines", []):
            div_price = line["primaryValue"]
            volume = line.get("volumePrimaryValue", 0)
            pair = line.get("maxVolumeCurrency")
            pair_rate = line.get("maxVolumeRate")
            if line["id"] in ("divine", "chaos", "exalted"):
                continue  # 환전 구간 통화 자체는 후보에서 제외
            if not pair or not pair_rate or volume < min_volume:
                continue
            # maxVolumeRate: pair 통화 1개당 아이템 개수.
            # 실제 값으로 검증(2026-12-26): exalted 쌍 divine 비율 351
            # (디바인 1개 = 엑잘 351개), divine 쌍 chaos 비율 0.03976
            # (카오스 1개 = 디바인 0.03976개). primaryValue와 일치한다.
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
            spark = (line.get("sparkline") or {}).get("totalChange") or 0
            candidates.append({
                "name": names.get(line["id"], line["id"]),
                "category": cat,
                "div_price": div_price,
                "pair": pair,
                "pair_rate": pair_rate,
                "pair_div": actual,
                "gap_pct": gap,
                "volume_div": volume,
                "spark_pct": spark,
                "volume_items": volume / div_price if div_price else 0,
            })
    print(f"# 가져온 시각 {__import__('datetime').datetime.now(__import__('datetime').timezone(__import__('datetime').timedelta(hours=9))):%Y-%m-%d %H:%M} KST, 데이터 나이 미확인")
    print("# 품목 이름은 영어 원문, 한글명은 보고 단계에서 이름 사전으로 확인")
    print(f"# 리그 {LEAGUE}, 거래량 {min_volume}디바인 이상, 후보 {len(candidates)}개")
    print("# 차익 예측이 아니라 인게임 호가 확인 가치 목록, 실제 차익은 인게임 호가로만 판정")
    print("# 예상 최소 거래 단위 비용은 poe.ninja로 알 수 없어 미확인, 개당 가격만 표시")

    def show(title, rows):
        print(f"\n[{title}]")
        for c in rows[:20]:
            print(f"{c['name']:40s} {c['category']:12s} 가격 {c['div_price']:.4f}div  "
                  f"변동 {c['spark_pct']:+.1f}%  거래량 {c['volume_div']:.0f}div/{c['volume_items']:,.0f}개  "
                  f"쌍 {c['pair']} {c['pair_rate']}  차이 {c['gap_pct']:+.1f}%")

    low = sorted([c for c in candidates if c["div_price"] < 0.1 and c["volume_items"] >= 10000],
                 key=lambda c: c["volume_items"], reverse=True)
    volatile = sorted([c for c in candidates if c["volume_div"] >= 1000],
                      key=lambda c: abs(c["spark_pct"]), reverse=True)
    show("저가·고거래량 (개당 0.1디바인 미만, 품목 개수 거래량 순)", low)
    show("변동성 (sparkline 변동 절댓값 순)", volatile)


if __name__ == "__main__":
    main()
