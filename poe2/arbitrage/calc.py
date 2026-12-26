#!/usr/bin/env python3
"""인게임 호가 기반 화폐 차익 계산기 (v3, 왓슨 검토 반영).

전제 (정승권님 확인, 2026-12-26): 인게임 교환소는 비율 단위로만 체결된다.
비율보다 작은 단위 체결은 없다고 보고, 각 구간의 비율을 최소 거래 단위로
강제한다.

닫힌 순환으로 계산한다: 디바인으로 사기 -> 엑잘로 팔기 -> 엑잘을
디바인으로 환전하기. 재고(품목·엑잘)가 남으면 닫힌 순환이 아니므로
차익을 단정하지 않는다. 남은 재고 가치는 미확인으로 둔다.

사용법 예:
  python3 calc.py --buy 99:10 --sell 1:2400 --convert 347:1 --qty 10

--buy     : 디바인:품목 비율 (디바인 몇 개를 내면 품목 몇 개를 받는지)
--sell    : 품목:엑잘 비율 (품목 몇 개를 내면 엑잘 몇 개를 받는지)
--convert : 엑잘:디바인 비율 (엑잘 몇 개를 내면 디바인 몇 개를 받는지)
--qty     : 사려는 품목 수량. 비율 단위에 맞춰 올림되며, 실제 매수
            수량이 다르면 경고가 표시된다.
--sell-stock : 매도 호가 잔량(품목 수). 미입력하면 전량 매도 가정이며
            그 가정은 미확인으로 표시된다.
--gold-buy / --gold-sell / --gold-convert : 각 구간의 골드 수수료.
            하나라도 미입력하면 총 골드는 미확인으로 표시된다.
            골드 가치는 임의로 환산하지 않고 손익분기 가치만 보여준다.
"""
import argparse
import math
import sys


def parse_ratio(text, name):
    try:
        pay, get = text.split(":")
        pay, get = int(pay), int(get)
    except ValueError:
        sys.exit(f"{name} 비율은 '지불:받는' 정수 쌍이어야 합니다: {text}")
    if pay <= 0 or get <= 0:
        sys.exit(f"{name} 비율은 양의 정수여야 합니다: {text}")
    return pay, get


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--buy", required=True, help="디바인:품목")
    p.add_argument("--sell", required=True, help="품목:엑잘")
    p.add_argument("--convert", required=True, help="엑잘:디바인")
    p.add_argument("--qty", type=int, required=True, help="사려는 품목 수량")
    p.add_argument("--sell-stock", type=int, default=None,
                   help="매도 호가 잔량(품목 수)")
    p.add_argument("--gold-buy", type=int, default=None)
    p.add_argument("--gold-sell", type=int, default=None)
    p.add_argument("--gold-convert", type=int, default=None)
    p.add_argument("--item", default=None, help="품목 이름(표시용)")
    p.add_argument("--checked-at", default=None, help="호가 확인 시각(표시용)")
    a = p.parse_args()

    if a.qty <= 0:
        sys.exit("--qty는 양의 정수여야 합니다")
    if a.sell_stock is not None and a.sell_stock < 0:
        sys.exit("--sell-stock은 0 이상이어야 합니다")
    for name, gold in [("--gold-buy", a.gold_buy), ("--gold-sell", a.gold_sell),
                       ("--gold-convert", a.gold_convert)]:
        if gold is not None and gold < 0:
            sys.exit(f"{name}은 0 이상이어야 합니다")

    buy_pay, buy_get = parse_ratio(a.buy, "--buy")          # 디바인 : 품목
    sell_pay, sell_get = parse_ratio(a.sell, "--sell")      # 품목 : 엑잘
    conv_pay, conv_get = parse_ratio(a.convert, "--convert")  # 엑잘 : 디바인

    # 매수: 비율 단위로 올림
    buy_lots = math.ceil(a.qty / buy_get)
    bought = buy_lots * buy_get
    cost_div = buy_lots * buy_pay

    # 매도: 잔량 안에서 비율 단위로 내림
    sellable = bought if a.sell_stock is None else min(bought, a.sell_stock)
    sell_lots = sellable // sell_pay
    sold = sell_lots * sell_pay
    revenue_ex = sell_lots * sell_get
    item_left = bought - sold

    # 환전: 비율 단위로 내림
    conv_lots = revenue_ex // conv_pay
    revenue_div = conv_lots * conv_get
    ex_left = revenue_ex - conv_lots * conv_pay

    net_div = revenue_div - cost_div
    closed = item_left == 0 and ex_left == 0

    golds = [a.gold_buy, a.gold_sell, a.gold_convert]
    gold_known = all(g is not None for g in golds)
    total_gold = sum(golds) if gold_known else None

    if a.item:
        print(f"품목: {a.item}")
    if a.checked_at:
        print(f"호가 확인 시각: {a.checked_at}")
    if bought != a.qty:
        print(f"경고: 요청 {a.qty}개와 실제 매수 {bought}개가 다릅니다. "
              f"아래 계산과 판정은 매수 {bought}개 기준입니다.")
    print(f"매수: {cost_div}디바인 -> 품목 {bought}개 (비율 {a.buy})")
    if a.sell_stock is None:
        print("매도 잔량 미확인: 전량 매도 가정")
    print(f"매도: 품목 {sold}개 -> {revenue_ex}엑잘 (비율 {a.sell})")
    print(f"환전: {conv_lots * conv_pay}엑잘 -> {revenue_div}디바인 "
          f"(비율 {a.convert})")
    print(f"순현금흐름(골드 제외): {net_div:+}디바인")
    if not closed:
        print(f"남은 재고: 품목 {item_left}개, 엑잘 {ex_left}개 (가치 미확인)")

    if gold_known:
        print(f"총 골드 수수료: {total_gold}")
    else:
        print("총 골드 수수료: 미확인 (구간별 수수료 미입력)")

    if not closed:
        print("판정: 재고가 남아 닫힌 순환이 아님, 차익 단정 불가")
    elif net_div <= 0:
        print("판정: 골드와 무관하게 차익 아님")
    elif not gold_known:
        print("판정: 골드 제외 차익이나, 골드 수수료 미확인이라 최종 판정 불가")
    elif total_gold == 0:
        print("판정: 차익 (골드 수수료 0 입력 기준)")
    else:
        breakeven = net_div / total_gold
        print(f"판정: 골드 1개 가치가 {breakeven:.6f}디바인보다 낮으면 차익, "
              f"높으면 손해")


if __name__ == "__main__":
    main()
