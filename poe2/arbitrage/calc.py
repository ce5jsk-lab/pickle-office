#!/usr/bin/env python3
"""인게임 호가 기반 화폐 차익 계산기 (v4, 왓슨 검토 반영).

전제 (정승권님 확인, 2026-12-26): 인게임 교환소는 비율 단위로만 체결된다.
비율보다 작은 단위 체결은 없다고 보고, 각 구간의 비율을 최소 거래 단위로
강제한다.

닫힌 순환으로 계산한다: 통화 A로 사기 -> 통화 B로 팔기 -> 통화 B를
통화 A로 환전하기. 기본값은 A=디바인, B=엑잘이며 --buy-currency와
--sell-currency로 바꿀 수 있다 (예: 카오스로 사서 디바인으로 팔기). 재고(품목·통화 B)가 남으면 닫힌 순환이 아니므로
차익을 단정하지 않는다. 남은 재고 가치는 미확인으로 둔다.

사용법 예:
  python3 calc.py --buy 99:10 --sell 1:2400 --convert 347:1 --qty 10

--buy     : 통화A:품목 비율 (통화 A 몇 개를 내면 품목 몇 개를 받는지)
--sell    : 품목:통화B 비율 (품목 몇 개를 내면 통화 B 몇 개를 받는지)
--convert : 통화B:통화A 비율 (통화 B 몇 개를 내면 통화 A 몇 개를 받는지)
--qty     : 사려는 품목 수량. 비율 단위에 맞춰 올림되며, 실제 매수
            수량이 다르면 경고가 표시된다.
--sell-stock : 매도 호가 잔량(거래 단위 수, 정승권님 확인). 미입력하면 전량 매도 가정이며
            그 가정은 미확인으로 표시된다.
--gold-buy / --gold-sell / --gold-convert : 각 구간의 골드 수수료.
            하나라도 미입력하면 총 골드는 미확인으로 표시된다.
            골드 가치는 임의로 환산하지 않고 손익분기 가치만 보여준다.
"""
import argparse
import math
import sys
from fractions import Fraction


def parse_ratio(text, name):
    # 인게임 표시처럼 소수 비율(예: 1.14:1, 1:25.20)도 받는다.
    # 분수로 바꿔 약분한 정수 쌍이 최소 거래 단위가 된다.
    try:
        pay_text, get_text = text.split(":")
        ratio = Fraction(pay_text) / Fraction(get_text)
    except (ValueError, ZeroDivisionError):
        sys.exit(f"{name} 비율은 '지불:받는' 숫자 쌍이어야 합니다: {text}")
    if ratio <= 0:
        sys.exit(f"{name} 비율은 양수여야 합니다: {text}")
    return ratio.numerator, ratio.denominator


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--buy", required=True, help="통화A:품목")
    p.add_argument("--buy-currency", default="디바인", help="매수 통화 이름")
    p.add_argument("--sell", required=True, help="품목:통화B")
    p.add_argument("--sell-currency", default="엑잘", help="매도 통화 이름")
    p.add_argument("--convert", required=True, help="통화B:통화A")
    p.add_argument("--qty", type=int, required=True, help="사려는 품목 수량")
    p.add_argument("--sell-stock", type=int, default=None,
                   help="매도 호가 잔량(거래 단위 수)")
    p.add_argument("--buy-stock", type=int, default=None,
                   help="매수 호가 잔량(거래 단위 수)")
    p.add_argument("--convert-stock", type=int, default=None,
                   help="환전 호가 잔량(거래 단위 수)")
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
    if a.buy_stock is not None and a.buy_stock < 0:
        sys.exit("--buy-stock은 0 이상이어야 합니다")
    if a.convert_stock is not None and a.convert_stock < 0:
        sys.exit("--convert-stock은 0 이상이어야 합니다")
    for name, gold in [("--gold-buy", a.gold_buy), ("--gold-sell", a.gold_sell),
                       ("--gold-convert", a.gold_convert)]:
        if gold is not None and gold < 0:
            sys.exit(f"{name}은 0 이상이어야 합니다")

    buy_pay, buy_get = parse_ratio(a.buy, "--buy")          # 통화A : 품목
    sell_pay, sell_get = parse_ratio(a.sell, "--sell")      # 품목 : 통화B
    conv_pay, conv_get = parse_ratio(a.convert, "--convert")  # 통화B : 통화A

    # 매수: 비율 단위로 올림하되, 잔량이 있으면 잔량 안의 단위까지만
    buy_lots = math.ceil(a.qty / buy_get)
    if a.buy_stock is not None:
        buy_lots = min(buy_lots, a.buy_stock)
    bought = buy_lots * buy_get
    cost_a = buy_lots * buy_pay

    # 매도: 잔량 안에서 비율 단위로 내림
    sell_lots = bought // sell_pay
    if a.sell_stock is not None:
        sell_lots = min(sell_lots, a.sell_stock)
    sold = sell_lots * sell_pay
    revenue_b = sell_lots * sell_get
    item_left = bought - sold

    # 환전: 비율 단위로 내림
    conv_lots = revenue_b // conv_pay
    if a.convert_stock is not None:
        conv_lots = min(conv_lots, a.convert_stock)
    revenue_a = conv_lots * conv_get
    b_left = revenue_b - conv_lots * conv_pay

    net_a = revenue_a - cost_a
    closed = item_left == 0 and b_left == 0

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
    if bought == 0:
        print("판정: 비율 단위와 잔량 조건에서 매수 체결 불가")
        return
    print(f"매수: {cost_a}{a.buy_currency} -> 품목 {bought}개 (비율 {a.buy})")
    if a.sell_stock is None:
        print("매도 잔량 미확인: 전량 매도 가정")
    print(f"매도: 품목 {sold}개 -> {revenue_b}{a.sell_currency} (비율 {a.sell})")
    print(f"환전: {conv_lots * conv_pay}{a.sell_currency} -> "
          f"{revenue_a}{a.buy_currency} (비율 {a.convert})")
    print(f"순현금흐름(골드 제외): {net_a:+}{a.buy_currency}")
    if not closed:
        print(f"남은 재고: 품목 {item_left}개, {a.sell_currency} {b_left}개 (가치 미확인)")

    if gold_known:
        print(f"총 골드 수수료: {total_gold}")
    else:
        print("총 골드 수수료: 미확인 (구간별 수수료 미입력)")

    if not closed:
        print("판정: 재고가 남아 닫힌 순환이 아님, 차익 단정 불가")
    elif net_a <= 0:
        print("판정: 골드와 무관하게 차익 아님")
    elif not gold_known:
        print("판정: 골드 제외 차익이나, 골드 수수료 미확인이라 최종 판정 불가")
    elif total_gold == 0:
        print("판정: 차익 (골드 수수료 0 입력 기준)")
    else:
        breakeven = net_a / total_gold
        print(f"판정: 골드 1개 가치가 {breakeven:.6f}{a.buy_currency}보다 낮으면 차익, "
              f"높으면 손해")


if __name__ == "__main__":
    main()
