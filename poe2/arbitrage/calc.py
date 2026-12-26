#!/usr/bin/env python3
"""인게임 호가 기반 차익 계산기.

사용법 예:
  python3 calc.py --buy-div 9.9 --sell-ex 2400 --div-ex 347 --qty 1

--buy-div : 아이템 1개를 디바인으로 살 때 실제 지불하는 디바인 수
--sell-ex : 아이템 1개를 엑잘로 팔 때 실제 받는 엑잘 수
--div-ex  : 엑잘을 디바인으로 바꿀 때 1디바인당 필요한 엑잘 수 (실제 호가)
--gold    : 거래 1회당 골드 수수료 (선택, 골드 가치 환산은 별도)
"""
import argparse


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--buy-div", type=float, required=True)
    p.add_argument("--sell-ex", type=float, required=True)
    p.add_argument("--div-ex", type=float, required=True,
                   help="엑잘->디바인 실제 호가 (1디바인당 엑잘)")
    p.add_argument("--qty", type=int, default=1)
    p.add_argument("--gold", type=float, default=0)
    a = p.parse_args()

    cost_div = a.buy_div * a.qty
    revenue_ex = a.sell_ex * a.qty
    revenue_div = revenue_ex / a.div_ex
    profit_div = revenue_div - cost_div
    profit_pct = profit_div / cost_div * 100 if cost_div else 0
    breakeven_sell_ex = a.buy_div * a.div_ex

    print(f"수량 {a.qty}개")
    print(f"비용 {cost_div:.3f} 디바인")
    print(f"매출 {revenue_ex:,.0f} 엑잘 = {revenue_div:.3f} 디바인 (호가 {a.div_ex}엑잘/디바인)")
    print(f"순이익 {profit_div:+.3f} 디바인 ({profit_pct:+.1f}%)")
    print(f"손익분기 매도호가: 개당 {breakeven_sell_ex:,.0f} 엑잘 이상")
    if a.gold:
        print(f"골드 수수료 {a.gold:,.0f} (가치 환산 미반영)")
    print("판정:", "차익 후보" if profit_div > 0 else "차익 아님")


if __name__ == "__main__":
    main()
