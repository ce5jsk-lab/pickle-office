"""환차익 엔진 고정 검수 케이스. 실행: python -m unittest test_engine -v

기준: 퍼센트 수수료 없음, 골드 = 매매 골드(고정) + 투입 엑잘 x 120,
정수 체결, 계단식 호가 소비, '<' 미공개 구간 제외.
"""
import unittest

from engine import (
    CaptureMeta, EngineConfig, Row, STOCK_MODE_TRADE_UNITS, evaluate,
    resolve_rate,
)
from overlay import format_gold_text, format_order_box

NOW = 1_800_000_000.0


def meta(req, hold, at=NOW):
    return CaptureMeta(request_item=req, hold_item=hold, captured_at=at)


GOOD_BUY = meta("신비한 합금", "엑잘티드 오브")
GOOD_SELL = meta("신성한 오브", "신비한 합금")


class TestEngine(unittest.TestCase):
    def test_simple_cycle_and_gold_formula(self):
        cfg = EngineConfig(trade_gold_per_cycle=1000)
        r = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, cfg,
                     GOOD_BUY, GOOD_SELL, now=NOW)
        c1 = r["cycles"][0]
        self.assertEqual(c1["step_cost_ex"], 198)          # 11개 x 18엑
        self.assertEqual(c1["step_profit_ex"], 152)        # 350 - 198
        # gold_fees.json 연동: 받는 쪽 1개당 고정 골드 — 매수 획득 item 11개×1,000 + 매도 획득 디 1개×800
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold_fee_item"], 1000)         # 신비한 합금
        self.assertEqual(r["gold_fee_sell"], 800)          # 신성한 오브
        self.assertEqual(c1["gold"], 1000 + 11 * 1000 + 1 * 800)
        self.assertEqual(r["level"], "go")

    def test_tiered_depth_not_top_row_repeat(self):
        buy = [Row(1, 10, 11), Row(1, 20, 100)]
        r = evaluate(buy, [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["cycles"][0]["step_cost_ex"], 110)   # 싼 구간 11개
        self.assertEqual(r["cycles"][1]["step_cost_ex"], 220)   # 다음 구간 단가 적용
        self.assertLess(r["cycles"][1]["step_profit_ex"],
                        r["cycles"][0]["step_profit_ex"])

    def test_lt_rows_excluded(self):
        buy = [Row(1, 1, 999, is_lt=True), Row(1, 18, 100)]
        r = evaluate(buy, [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["cycles"][0]["step_cost_ex"], 198)

    def test_integer_ceiling_and_stock_unit_modes(self):
        # 2:35, 재고 10. tom_v201 해석이면 아이템 10개뿐이라 11개 필요를 못 채움.
        r1 = evaluate([Row(2, 35, 10)], [Row(1, 11, 5)], 350, EngineConfig(),
                      GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r1["level"], "pass")
        self.assertEqual(r1["cycles"], [])
        # trade_units 해석이면 20개 확보, 비용 ceil(11 x 17.5) = 193엑.
        cfg = EngineConfig(stock_unit_mode=STOCK_MODE_TRADE_UNITS)
        r2 = evaluate([Row(2, 35, 10)], [Row(1, 11, 5)], 350, cfg,
                      GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r2["cycles"][0]["step_cost_ex"], 193)
        self.assertEqual(r2["cycles"][0]["step_profit_ex"], 157)

    def test_item_mismatch_blocked(self):
        sell = meta("신성한 오브", "재빠른 합금")
        r = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, sell, now=NOW)
        self.assertEqual(r["level"], "blocked")
        self.assertIn("품목 불일치", r["reason"])

    def test_direction_blocked(self):
        buy = meta("엑잘티드 오브", "신비한 합금")  # 방향 반대
        r = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     buy, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "blocked")

    def test_stale_capture(self):
        buy = meta("신비한 합금", "엑잘티드 오브", at=NOW - 61)
        r = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     buy, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "stale")
        self.assertTrue(r["stale"])

    def test_rate_failure_no_silent_fallback(self):
        r = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], None, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "warn")
        self.assertIn("환율 조회 실패", r["banner"])

    def test_missing_stock_and_empty_rows_no_crash(self):
        r = evaluate([Row(1, 18, None)], [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "warn")
        # 부분 재고 누락 시 누락 행만 제외하고 나머지 행으로 계산 계속 + 경고 표시
        r_part = evaluate([Row(1, 18, 100)], [Row(1, 11, None), Row(1, 12, 10)], 350, EngineConfig(),
                          GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertNotEqual(r_part["banner"], "재고 누락 · 재캡처")
        self.assertIn("재고 누락 1줄 제외", r_part["reason"] or "")
        r2 = evaluate([], [], 350, EngineConfig(), GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r2["level"], "pass")
        self.assertTrue(r2["reason"])

    def test_repaired_rows_surfaced(self):
        buy = [Row(1, 18, 100, repaired=True, repair_kind="소수점 복원")]
        r = evaluate(buy, [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(len(r["repaired_rows"]), 1)
        self.assertEqual(r["repaired_rows"][0].repair_kind, "소수점 복원")

    def test_loss_stops_and_shows_negative(self):
        r = evaluate([Row(1, 40, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "pass")
        self.assertLess(r["cycles"][0]["step_profit_ex"], 0)

    # ---- 전 화폐 자동 판별 (A → X → B) ----
    def test_supported_currency_combinations_not_blocked(self):
        from engine import validate_pair
        buy_x_div = meta("신비한 합금", "신성한 오브")
        sell_ex_x = meta("엑잘티드 오브", "신비한 합금")
        sell_ch_x = meta("카오스 오브", "신비한 합금")
        self.assertEqual(validate_pair(buy_x_div, sell_ex_x), [])   # 디→엑
        self.assertEqual(validate_pair(buy_x_div, sell_ch_x), [])   # 디→카
        self.assertEqual(validate_pair(GOOD_BUY, sell_ch_x), [])    # 엑→카
        self.assertEqual(validate_pair(meta("신비한 합금", "카오스 오브"), GOOD_SELL), [])  # 카→디
        self.assertEqual(validate_pair(meta("신비한 합금", "카오스 오브"), sell_ex_x), [])  # 카→엑
        self.assertEqual(validate_pair(GOOD_BUY, meta("엑잘티드 오브", "신비한 합금")), [])  # 엑→엑 왕복

    def test_unsupported_currency_blocked(self):
        buy = meta("신비한 합금", "신성한 오브")
        sell = meta("미러 오브", "신비한 합금")
        r = evaluate([Row(20, 1, 100)], [Row(18, 1, 100)], None, EngineConfig(),
                     buy, sell, now=NOW, rates={"div_ex": 350})
        self.assertEqual(r["level"], "blocked")
        self.assertIn("지원 화폐", r["reason"])

    def test_currency_quantity_suffix_normalized(self):
        # 실게임 스샷: '매도: 신성한 오브 2 ← 왕의 머리' — 수량 배지 숫자 꼬리가 붙어도 차단하지 않는다
        from engine import canonical_currency, validate_pair
        buy = meta("왕의 머리", "카오스 오브")
        sell = meta("신성한 오브 2", "왕의 머리")
        self.assertEqual(validate_pair(buy, sell), [])
        rates = {"div_ex": 350, "div_chaos": 23.46, "chaos_ex": 15.25}
        r = evaluate([Row(5, 1, 100)], [Row(1, 1, 100)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=rates)
        self.assertNotEqual(r["level"], "blocked")
        self.assertEqual(r["hold_currency"], "카오스 오브")
        self.assertEqual(r["req_currency"], "신성한 오브")
        self.assertEqual(r["unit"], "카")
        self.assertAlmostEqual(r["rate_req_in_hold"], 23.46)
        # 나머지 수량 꼬리 변형도 지원 화폐로 정규화
        for raw, canon in (("신성한 오브 2", "신성한 오브"), ("신성한 오브 1", "신성한 오브"),
                           ("신성한 오브2", "신성한 오브"), ("신성한 오브  3", "신성한 오브"),
                           ("신성한 오브 8c", "신성한 오브"), ("신성한 오브 80", "신성한 오브"),
                           ("신성한 오브 1x", "신성한 오브"), ("신성한 오브8c", "신성한 오브"),
                           ("카오스 오브 1", "카오스 오브"), ("카오스 오브 21", "카오스 오브"),
                           ("엑잘티드 오브 12", "엑잘티드 오브"), ("신성한오브 2", "신성한 오브"),
                           ("카오스오브1", "카오스 오브"), ("엑잘티드 오브 10", "엑잘티드 오브")):
            self.assertEqual(canonical_currency(raw), canon, raw)
        self.assertEqual(validate_pair(meta("왕의 머리", "엑잘티드 오브 10"), sell), [])
        self.assertEqual(validate_pair(buy, meta("카오스 오브 1", "왕의 머리")), [])
        # 추가 스샷: 매수 빛의 징조 ← 카오스 오브 | 매도 신성한 오브 8c ← 빛의 징조
        buy2 = meta("빛의 징조", "카오스 오브")
        self.assertEqual(validate_pair(buy2, meta("신성한 오브 8c", "빛의 징조")), [])
        r8 = evaluate([Row(5, 1, 100)], [Row(1, 1, 100)], None, EngineConfig(),
                      buy2, meta("신성한 오브 8c", "빛의 징조"), now=NOW, rates=rates)
        self.assertEqual((r8["level"], r8["req_currency"], r8["unit"]), (r["level"], "신성한 오브", "카"))
        self.assertAlmostEqual(r8["rate_req_in_hold"], 23.46)
        # 3번째 스샷: 매수 신성한 오브 2 ← 완벽한 엑잘티드 오브 | 매도 카오스 오브 21 ← 신성한 오브
        # '카오스 오브 21'의 수량 꼬리는 정규화하고, '완벽한 엑잘티드 오브'도 v3에서 지원 화폐로 개방됮다
        # (수량 꼬리 "신성한 오브 2" 와 "카오스 오브 21" 도 화폐명으로 읽힌다)
        self.assertEqual(canonical_currency("신성한 오브 2"), "신성한 오브")
        self.assertEqual(canonical_currency("카오스 오브 21"), "카오스 오브")
        self.assertEqual(canonical_currency("완벽한 엑잘티드 오브"), "완벽한 엑잘티드 오브")
        errs3 = validate_pair(meta("신성한 오브 2", "완벽한 엑잘티드 오브"),
                              meta("카오스 오브 21", "신성한 오브"))
        self.assertEqual(errs3, [])
        # 같은 화폐 왕복: '신성한 오브' ↔ '신성한 오브 2'도 환율 없이 1.0
        r2 = evaluate([Row(1, 2, 100)], [Row(1, 3, 10)], None, EngineConfig(),
                      meta("왕의 머리", "신성한 오브"), meta("신성한 오브 2", "왕의 머리"),
                      now=NOW, rates=None)
        self.assertTrue(r2["round_trip"])
        self.assertEqual(r2["rate_req_in_hold"], 1.0)
        self.assertEqual(r2["unit"], "디")
        # 비지원 화폐·일반 품목명은 숫자 꼬리를 떼지 않고 그대로 둔다(오차단 방지)
        for raw in ("미러 오브 2", "왕의 머리 2", "상위 신성한 오브 2",
                    "신성한 오브 2세대", "신성한 오브 II", "빛나는 오브 2", "신성한 오브 파편",
                    "완벽한 엑잘티드 오브 파편", "알 수 없는 오브", "알 수 없는 오브 2"):
            self.assertEqual(canonical_currency(raw), raw, raw)
        # 고액 준기축 4종도 지원 화폐명으로 정규화된다 (긴 이름 우선 — "엑잘티드 오브" 로 잘리지 않는다)
        for raw, canon in (("완벽한 엑잘티드 오브", "완벽한 엑잘티드 오브"),
                           ("완벽한 엑잘티드 오브 2", "완벽한 엑잘티드 오브"),
                           ("완벽한 엑잘티드 오브 12", "완벽한 엑잘티드 오브"),
                           ("상위 엑잘티드 오브", "상위 엑잘티드 오브"),
                           ("상위 엑잘티드 오브 5", "상위 엑잘티드 오브"),
                           ("완벽한 카오스 오브", "완벽한 카오스 오브"),
                           ("완벽한 카오스 오브 1", "완벽한 카오스 오브"),
                           ("상위 카오스 오브", "상위 카오스 오브"),
                           ("상위 카오스 오브 3", "상위 카오스 오브")):
            self.assertEqual(canonical_currency(raw), canon, raw)
        self.assertEqual(validate_pair(buy, meta("미러 오브 2", "왕의 머리"))[0].split(":")[0],
                         "2차 캡처 방향 오류")
        # 한글 접미 이름·비지원 화폐는 계속 지원 화폐 오류로 차단
        for raw in ("신성한 오브 파편", "알 수 없는 오브"):
            errs = validate_pair(buy, meta(raw, "왕의 머리"))
            self.assertTrue(any("2차 캡처 방향 오류" in e for e in errs), raw)
        # 지원 밖 다른 이름(있지도 않은 등급·미러 오브)은 보유·요청 어느 쪽이든 차단 유지
        errs_hold = validate_pair(meta("왕의 머리", "완벽한 신성한 오브"), meta("신성한 오브", "왕의 머리"))
        self.assertTrue(any("1차 캡처 방향 오류" in e and "완벽한 신성한 오브" in e for e in errs_hold))
        errs_req = validate_pair(buy, meta("미러 오브", "왕의 머리"))
        self.assertTrue(any("2차 캡처 방향 오류" in e for e in errs_req))
        errs_top = validate_pair(buy, meta("상위 신성한 오브", "왕의 머리"))
        self.assertTrue(any("2차 캡처 방향 오류" in e for e in errs_top))

    def test_div_to_ex_uses_reverse_rate_and_fractional_cost(self):
        # A=신성한 오브(디), B=엑잘티드 오브(엑): 1엑 = 1/350 디
        # 매수: 20:1 => 아이템 1개당 0.05디 / 매도: 18:1 => 아이템 1개당 18엑
        buy = meta("신비한 합금", "신성한 오브")
        sell = meta("엑잘티드 오브", "신비한 합금")
        rates = {"div_ex": 350, "div_chaos": 23.6, "chaos_ex": 15.3}
        r = evaluate([Row(20, 1, 100)], [Row(18, 1, 100)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=rates)
        self.assertAlmostEqual(r["rate_req_in_hold"], 1 / 350)
        self.assertEqual(r["unit"], "디")
        self.assertEqual(r["hold_currency"], "신성한 오브")
        self.assertEqual(r["req_currency"], "엑잘티드 오브")
        c1 = r["cycles"][0]
        self.assertAlmostEqual(c1["step_cost_ex"], 0.05)               # 정수 올림이 아닌 정확값
        self.assertAlmostEqual(c1["step_profit_ex"], 18 / 350 - 0.05)   # 1개 18엑 = 0.0514디
        self.assertEqual(len(r["cycles"]), 5)                          # 재고 100 // 18
        self.assertEqual(r["cycles"][-1]["cum_items"], 5)
        self.assertAlmostEqual(r["profit_ex_equiv"], 5 * (18 - 17.5))  # 엑잘 환산 2.5엑
        # fee 표 연동: 매수 획득 item 5개×1,000 + 매도 획득 엑 90개×120 = 15,800골드
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 5 * 1000 + 90 * 120)
        self.assertAlmostEqual(r["gold_per_div"], 15800 / r["profit_ex"])
        self.assertEqual(r["level"], "pass")

    def test_div_to_chaos_fee_gold_pass_low_gold_efficiency(self):
        # A=디, B=카: 1디=23.6카. 13카:10아이템 팔이(1아이템=1.3카) vs 매수 0.05디(=1.18카)
        buy = meta("신비한 합금", "신성한 오브")
        sell = meta("카오스 오브", "신비한 합금")
        rates = {"div_ex": 350, "div_chaos": 23.6, "chaos_ex": 15.3}
        r = evaluate([Row(20, 1, 100)], [Row(13, 10, 50)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=rates)
        self.assertAlmostEqual(r["rate_req_in_hold"], 1 / 23.6)
        self.assertEqual(r["unit"], "디")
        self.assertEqual(len(r["cycles"]), 3)                          # 50 // 13
        self.assertAlmostEqual(r["profit_ex_equiv"], r["profit_ex"] * 350, places=6)
        self.assertGreater(r["profit_ex_equiv"], 40)
        self.assertLess(r["profit_ex_equiv"], 100)
        # fee 표: 받는 item 30개×1,000 + 받는 카오스 39개×160 = 36,240골드
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 30 * 1000 + 39 * 160)
        self.assertAlmostEqual(r["gold_per_div"], r["gold"] / r["profit_ex"])
        self.assertGreater(r["gold_per_div"], EngineConfig().pass_gold_per_div)  # 1디 수익당 22만골드 초과
        self.assertEqual(r["level"], "pass")          # 기존 골드 임계값 규칙 그대로 적용 → PASS
        self.assertEqual(r["banner"], "PASS · 골드·수익 미달")

    def test_roundtrip_same_currency_rate_one_and_fee_gold(self):
        # A=카 → X → B=카 (동일 화폐 왕복): 환율 없이도 1.0. 골드는 받는 쪽 수수료로 계산된다
        buy = meta("신비한 합금", "카오스 오브")
        sell = meta("카오스 오브", "신비한 합금")
        rates = {"div_ex": 350, "div_chaos": 23.6, "chaos_ex": 15.3}
        r = evaluate([Row(10, 11, 100)], [Row(13, 10, 100)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=rates)
        self.assertEqual(r["rate_req_in_hold"], 1.0)
        self.assertTrue(r["round_trip"])
        self.assertEqual(r["unit"], "카")
        self.assertEqual(len(r["cycles"]), 7)          # 100 // 13
        self.assertAlmostEqual(r["cycles"][0]["step_cost_ex"], 11.0)
        self.assertAlmostEqual(r["cycles"][0]["step_profit_ex"], 2.0)
        self.assertAlmostEqual(r["profit_ex"], 14.0)
        self.assertAlmostEqual(r["profit_ex_equiv"], 14.0 * 15.3)
        # 받는 item 70개×1,000 + 받는 카오스 91개×160 = 84,560골드 (예전 '환전 0' 아님)
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 70 * 1000 + 91 * 160)
        self.assertAlmostEqual(r["gold_per_div"], r["gold"] / (14.0 / 23.6))
        self.assertLessEqual(r["gold_per_div"], EngineConfig().go_gold_per_div)   # 1디당 14.3만골드
        self.assertAlmostEqual(r["profit_per_10k_gold"], 10000 / r["gold_per_div"])
        self.assertEqual(r["level"], "go")
        self.assertIn("7바퀴", r["banner"])

    def test_roundtrip_without_any_rate_still_one(self):
        buy = meta("신비한 합금", "엑잘티드 오브")
        sell = meta("엑잘티드 오브", "신비한 합금")
        r = evaluate([Row(3, 2, 100)], [Row(5, 3, 15)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=None)
        self.assertEqual(r["rate_req_in_hold"], 1.0)
        self.assertEqual(r["level"], "pass")
        self.assertNotIn("환율 조회 실패", r["banner"])
        # 유청률이 없어도 fee 표(받는 쪽) 보고는 붙는다: item 9개×1,000 + 엑 15개×120 = 10,800
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 9 * 1000 + 15 * 120)
        self.assertIsNone(r["gold_per_div"])           # 환율이 없어 D 환산 불가 → 1디당 골드 없음
        self.assertAlmostEqual(r["profit_ex"], 9.0)    # 3회: 원가 2엑 -> 5엑

    def test_ex_to_chaos_direction_full_go(self):
        # A=엑, B=카: 1카 = 15.3엑. 매수 10엑/아이템, 매도 3카:2아이템
        buy = meta("신비한 합금", "엑잘티드 오브")
        sell = meta("카오스 오브", "신비한 합금")
        rates = {"div_ex": 350, "div_chaos": 23.6, "chaos_ex": 15.3}
        r = evaluate([Row(1, 10, 100)], [Row(3, 2, 30)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=rates)
        self.assertEqual(r["rate_req_in_hold"], 15.3)
        self.assertEqual(r["unit"], "엑")
        self.assertEqual(r["req_currency"], "카오스 오브")
        self.assertEqual(len(r["cycles"]), 10)          # 30 // 3
        c1 = r["cycles"][0]
        self.assertEqual(c1["step_cost_ex"], 20)          # 엑잘 단위는 기존 정수 올림 유지
        self.assertAlmostEqual(c1["step_profit_ex"], 3 * 15.3 - 20)
        self.assertEqual(c1["gold"], 2 * 1000 + 3 * 160)   # 받는 item 2개×1,000 + 받는 카오스 3개×160
        self.assertAlmostEqual(r["profit_ex"], 10 * (3 * 15.3 - 20))
        self.assertAlmostEqual(r["gold"], 20 * 1000 + 30 * 160)
        self.assertAlmostEqual(r["gold_per_div"], r["gold"] / (r["profit_ex"] / 350))
        self.assertAlmostEqual(r["profit_per_10k_gold"], 10000 / r["gold_per_div"])
        self.assertAlmostEqual(r["profit_per_10k_gold_chaos"], r["profit_per_10k_gold"] * 23.6)   # 1D=23.6카
        self.assertEqual(r["level"], "go")

    def test_missing_rate_pair_no_cross_inference(self):
        # 카오스↔엑 쌍이 없으면 다른 쌍으로 유추하지 않고 경고
        buy = meta("신비한 합금", "엑잘티드 오브")
        sell = meta("카오스 오브", "신비한 합금")
        r = evaluate([Row(1, 10, 100)], [Row(3, 2, 30)], None, EngineConfig(),
                     buy, sell, now=NOW, rates={"div_ex": 350, "div_chaos": 23.6})
        self.assertEqual(r["level"], "warn")
        self.assertIn("환율 조회 실패", r["banner"])

    def test_resolve_rate_directions_and_manual_override(self):
        rates = {"div_ex": 355.1, "div_chaos": 23.6, "chaos_ex": 15.3}
        self.assertEqual(resolve_rate("엑잘티드 오브", "신성한 오브", rates), 355.1)        # 1디=엑
        self.assertAlmostEqual(resolve_rate("신성한 오브", "엑잘티드 오브", rates), 1 / 355.1)  # 1엑=디 (역방향)
        self.assertEqual(resolve_rate("카오스 오브", "신성한 오브", rates), 23.6)         # 1디=카
        self.assertAlmostEqual(resolve_rate("신성한 오브", "카오스 오브", rates), 1 / 23.6)    # 1카=디
        self.assertEqual(resolve_rate("엑잘티드 오브", "카오스 오브", rates), 15.3)         # 1카=엑
        self.assertAlmostEqual(resolve_rate("카오스 오브", "엑잘티드 오브", rates), 1 / 15.3)  # 1엑=카
        # 수동값은 div↔ex 쌍만 override
        self.assertEqual(resolve_rate("엑잘티드 오브", "신성한 오브", rates, 350), 350)
        self.assertAlmostEqual(resolve_rate("신성한 오브", "엑잘티드 오브", rates, 350), 1 / 350)
        self.assertEqual(resolve_rate("카오스 오브", "신성한 오브", rates, 350), 23.6)
        self.assertEqual(resolve_rate("엑잘티드 오브", "카오스 오브", rates, 350), 15.3)
        # 수동값이 비었거나 0 이하면 자동 환율
        self.assertEqual(resolve_rate("엑잘티드 오브", "신성한 오브", rates, None), 355.1)
        self.assertEqual(resolve_rate("엑잘티드 오브", "신성한 오브", rates, 0), 355.1)
        # 동일 화폐 왕복은 1.0
        self.assertEqual(resolve_rate("카오스 오브", "카오스 오브", None), 1.0)
        # 교차 추론 금지
        self.assertIsNone(resolve_rate("엑잘티드 오브", "카오스 오브", {"div_chaos": 23.6, "div_ex": 355.1}))

    def test_rate_for_pair_wrapper_and_parse_currency_rates(self):
        import ocr_bridge
        rates = {"div_ex": 355.1, "div_chaos": 23.6, "chaos_ex": 15.3}
        self.assertEqual(ocr_bridge.rate_for_pair("엑잘티드 오브", "신성한 오브", rates),
                         (355.1, "자동 환율"))
        self.assertEqual(ocr_bridge.rate_for_pair("엑잘티드 오브", "신성한 오브", rates, 350),
                         (350, "수동 설정값"))
        self.assertEqual(ocr_bridge.rate_for_pair("카오스 오브", "신성한 오브", rates, 350),
                         (23.6, "자동 환율"))
        self.assertEqual(ocr_bridge.rate_for_pair("카오스 오브", "카오스 오브", None),
                         (1.0, "동일 화폐 왕복(환율 1.0)"))
        r, msg = ocr_bridge.rate_for_pair("엑잘티드 오브", "카오스 오브", {}, None)
        self.assertIsNone(r)
        self.assertIn("환율 없음", msg)

        div, ex, ch = ocr_bridge.DIVINE_ID, ocr_bridge.EXALT_ID, ocr_bridge.CHAOS_ID
        data = {"markets": [
            {"league": ocr_bridge.LEAGUE, "market_pair": [ch, div], "volume_traded": {ch: 236, div: 10}},
            {"league": ocr_bridge.LEAGUE, "market_pair": [div, ex], "volume_traded": {div: 10, ex: 3551}},
            {"league": ocr_bridge.LEAGUE, "market_pair": [ch, ex], "volume_traded": {ch: 100, ex: 1530}},
            {"league": "Standard", "market_pair": [ch, ex], "volume_traded": {ch: 1, ex: 99999}},
        ]}
        parsed = ocr_bridge.parse_currency_rates(data)
        self.assertEqual(parsed, {"div_ex": 355.1, "div_chaos": 23.6, "chaos_ex": 15.3})

    def test_fetch_failure_stays_loud(self):
        import urllib.error
        from unittest import mock
        import ocr_bridge
        with mock.patch.object(ocr_bridge.urllib.request, "urlopen",
                               side_effect=urllib.error.URLError("offline")):
            rates, msg = ocr_bridge.fetch_currency_rates(timeout=0.1)
            self.assertEqual(rates, {})
            self.assertIn("환율 조회 실패", msg)
            old_rate, old_msg = ocr_bridge.fetch_ex_per_div(timeout=0.1)
            self.assertIsNone(old_rate)
            self.assertIn("환율 조회 실패", old_msg)

    def test_digest_hour_and_rate_auto_refresh(self):
        from unittest import mock
        import ocr_bridge
        from overlay import RATE_RETRY_SEC, rate_refresh_due
        # 직전 정각 계산: 23:10 KST(1798382580) → 22:00 KST(1798376400), 정각 직후도 한 시간 전
        self.assertEqual(ocr_bridge.latest_digest_hour(1798382580), 1798376400)
        self.assertEqual(ocr_bridge.latest_digest_hour(1798380000), 1798376400)
        self.assertEqual(ocr_bridge.latest_digest_hour(1798379999), 1798372800)   # 22:59:59 → 21:00 KST

        # fetch가 현재 시각 기준 직전 정각 URL을 요청하고 메시지에 그 시각을 적는다
        div, ex, ch = ocr_bridge.DIVINE_ID, ocr_bridge.EXALT_ID, ocr_bridge.CHAOS_ID
        body = ('{"markets": ['
                '{"league": "%s", "market_pair": ["%s", "%s"], "volume_traded": {"%s": 236, "%s": 10}},'
                '{"league": "%s", "market_pair": ["%s", "%s"], "volume_traded": {"%s": 10, "%s": 3551}},'
                '{"league": "%s", "market_pair": ["%s", "%s"], "volume_traded": {"%s": 100, "%s": 1530}}]}'
                % (ocr_bridge.LEAGUE, ch, div, ch, div,
                   ocr_bridge.LEAGUE, div, ex, div, ex,
                   ocr_bridge.LEAGUE, ch, ex, ch, ex)).encode("utf-8")
        captured = {}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self, n=-1):
                return body

        def fake_urlopen(req, timeout=None):
            captured["url"] = getattr(req, "full_url", req)
            return FakeResp()

        # 오래 켜 둔 뒤(23:10) 조회하면 19:00(1798365600)이 아니라 22:00(1798376400)을 받는다
        with mock.patch.object(ocr_bridge.time, "time", return_value=1798382580), \
                mock.patch.object(ocr_bridge.urllib.request, "urlopen", side_effect=fake_urlopen):
            rates, msg = ocr_bridge.fetch_currency_rates(timeout=0.1)
        self.assertEqual(captured["url"], "https://web.poecdn.com/api/currency-exchange/poe2/1798376400")
        self.assertEqual(rates, {"div_ex": 355.1, "div_chaos": 23.6, "chaos_ex": 15.3})
        self.assertIn("1798376400 API 기준", msg)

        # 자동 재조회 판정: 같은 시간대 성공 → 불필요 · 시간대 변경 → 즉시 · 실패 → 재시도 간격 후
        h22, h23 = 1798376400, 1798380000
        self.assertFalse(rate_refresh_due(h22, h22, 1000.0, 1001.0, h22))
        self.assertTrue(rate_refresh_due(h22, h22, 1000.0, 1001.0, h23))
        self.assertFalse(rate_refresh_due(None, h22, 1000.0, 1000.0 + RATE_RETRY_SEC - 1, h22))
        self.assertTrue(rate_refresh_due(None, h22, 1000.0, 1000.0 + RATE_RETRY_SEC, h22))


class TestShellHelpers(unittest.TestCase):
    def test_settings_roundtrip_and_capture_toggle(self):
        import os, tempfile
        from overlay import load_settings, save_settings, maybe_save_capture, validate_hotkey
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "settings.json")
            s = load_settings(sp)
            s["window_x"], s["opacity"] = 123, 0.8
            save_settings(s, sp)
            s2 = load_settings(sp)
            self.assertEqual(s2["window_x"], 123)
            self.assertEqual(s2["opacity"], 0.8)
            cap = os.path.join(d, "last_capture.png")
            self.assertFalse(maybe_save_capture(b"png", s2, cap))   # 기본 끔
            self.assertFalse(os.path.exists(cap))
            s2["save_last_capture"] = True
            self.assertTrue(maybe_save_capture(b"png", s2, cap))
            self.assertTrue(os.path.exists(cap))
        self.assertIsNotNone(validate_hotkey("a"))
        self.assertIsNone(validate_hotkey("ctrl+s"))
        self.assertIsNone(validate_hotkey("alt+1"))
        self.assertIsNone(validate_hotkey(" Alt + 2 "))
        self.assertIsNone(validate_hotkey("alt+3"))
        self.assertIsNotNone(validate_hotkey("alt+"))

    def test_overlay_unit_amount_formatting(self):
        from overlay import _fmt_amount, _fmt_signed
        self.assertEqual(_fmt_amount(198), "198")
        self.assertEqual(_fmt_amount(0.05), "0.05")
        self.assertEqual(_fmt_amount(0.007142857), "0.0071")
        self.assertEqual(_fmt_amount(None), "—")
        self.assertEqual(_fmt_signed(-90), "-90")
        self.assertEqual(_fmt_signed(0.0014), "+0.0014")


class TestOcrNameBridge(unittest.TestCase):
    """v3 한글 품목명 OCR 붕괴 수정 검증.

    사전 로딩 · 3x/2단 전처리 · 1줄 우선→2줄 폴백 · 오독 복원/안전 보류 · 동종 아이템 오매칭 방지.
    """

    @staticmethod
    def _read_with(one_text, two_text):
        """1줄/2줄 영역 가짜 캡처로 _read_name을 실행한다."""
        from unittest import mock
        import ocr_bridge
        one_r, two_r = ocr_bridge.REQ_NAME_REGION, ocr_bridge.REQ_NAME_REGION_2LINE
        calls = []

        def grab(region):
            calls.append((region["top"], region["height"]))
            return (one_text if region is one_r else two_text).encode("utf-8")

        def resolve(raw_png):
            return ocr_bridge.match_name(raw_png.decode("utf-8"))

        with mock.patch.object(ocr_bridge, "_resolve_name_candidate", side_effect=resolve):
            m, src = ocr_bridge._read_name(grab, one_r, two_r)
        return m, src, calls

    def test_dictionary_loaded_count_and_entries(self):
        import ocr_bridge
        names = ocr_bridge._load_name_dictionary()
        self.assertEqual(len(names), 701)          # 표 행 702개, 동명 2종('분해의 수호하는 룬')은 1개로
        self.assertEqual(len(set(names)), 701)
        rows = [ln for ln in ocr_bridge._NAME_DICT_PATH.read_text(encoding="utf-8").splitlines()
                if ln.startswith("|") and ln.count("|") >= 3 and "영문" not in ln and "---" not in ln]
        self.assertEqual(len(rows), 702)
        for must in ("완벽한 철 룬", "분광 합금", "기초의 룬", "산산이 조각난 트리스켈리온",
                     "신비한 합금", "재빠른 합금", "상위 풍요의 에센스", "완벽한 풍요의 에센스",
                     "하위 철 룬", "상위 철 룬"):
            self.assertIn(must, names)

    def test_dictionary_path_any_cwd_and_missing_file_no_crash(self):
        import os, tempfile
        from unittest import mock
        import ocr_bridge
        old = os.getcwd()
        try:
            with tempfile.TemporaryDirectory() as d:
                os.chdir(d)
                ocr_bridge._reset_name_cache()
                self.assertEqual(len(ocr_bridge._load_name_dictionary()), 701)
                self.assertTrue(ocr_bridge.match_name("완벽한철룬").matched)
        finally:
            os.chdir(old)
            ocr_bridge._reset_name_cache()
        # 없는 파일 경로 → 빈 튜플 (크래시 없음)
        self.assertEqual(ocr_bridge._load_name_dictionary(path="/nonexistent/name-dictionary-currency.md"), ())
        # 사전이 아예 없어도 원문 그대로 반환 (기본 화폐 정규화는 유지)
        with mock.patch.object(ocr_bridge, "_load_name_dictionary", return_value=()):
            ocr_bridge._reset_name_cache()
            m = ocr_bridge.match_name("완벽한 철 룬")
            self.assertFalse(m.matched)
            self.assertEqual(m.canonical, "완벽한 철 룬")
            self.assertEqual(ocr_bridge.match_name("신성한 오브").canonical, "신성한 오브")
        ocr_bridge._reset_name_cache()

    def test_preprocess_name_scale3_and_thresholds(self):
        import io
        from PIL import Image
        import ocr_bridge
        img = Image.new("L", (4, 2), 0)
        px = img.load()
        px[0, 0] = 120   # 115 이상 → 115에선 글씨(검정), 135에선 배경(흰색)
        px[1, 0] = 130   # 135에선 배경
        px[2, 0] = 200   # 두 임계값 모두 글씨
        px[3, 0] = 110   # 두 임계값 모두 배경
        buf = io.BytesIO()
        img.save(buf, "PNG")
        raw = buf.getvalue()
        pre115 = Image.open(io.BytesIO(ocr_bridge._preprocess_name(raw)))
        pre135 = Image.open(io.BytesIO(ocr_bridge._preprocess_name(raw, threshold=135)))
        self.assertEqual(ocr_bridge.NAME_SCALE, 3)
        self.assertEqual(ocr_bridge.NAME_THRESHOLDS, (115, 135))
        self.assertEqual(pre115.size, (4 * 3 + 40, 2 * 3 + 40))   # 3배 확대(4배 아님) + 여백 40
        self.assertEqual(pre135.size, (4 * 3 + 40, 2 * 3 + 40))
        self.assertEqual(pre115.getpixel((21, 21)), 0)    # x=0 (120) → 글씨
        self.assertEqual(pre135.getpixel((21, 21)), 255)  # 120 < 135 → 배경
        self.assertEqual(pre115.getpixel((24, 21)), 0)    # x=1 (130) → 글씨
        self.assertEqual(pre135.getpixel((24, 21)), 255)  # 130 < 135 → 배경
        self.assertEqual(pre115.getpixel((27, 21)), 0)    # x=2 (200) → 글씨
        self.assertEqual(pre135.getpixel((27, 21)), 0)
        self.assertEqual(pre115.getpixel((30, 21)), 255)  # x=3 (110) → 배경
        self.assertEqual(pre135.getpixel((30, 21)), 255)

    def test_two_threshold_candidates_pick_better(self):
        from unittest import mock
        import ocr_bridge

        def fake_pre(raw, threshold=115, scale=3):
            return bytes([threshold])

        seen = []

        def fake_ocr(pre):
            seen.append(pre[0])
            return {115: "완벽하 치 루", 135: "완벽한 철 룬"}[pre[0]]   # 115는 보류, 135는 정확

        with mock.patch.object(ocr_bridge, "_preprocess_name", side_effect=fake_pre), \
                mock.patch.object(ocr_bridge, "_ocr_name_text", side_effect=fake_ocr):
            m = ocr_bridge._resolve_name_candidate(b"raw")
        self.assertEqual(seen, [115, 135])
        self.assertTrue(m.matched)
        self.assertEqual((m.kind, m.canonical, m.raw), ("exact", "완벽한 철 룬", "완벽한 철 룬"))

        # 115는 fuzzy(완벽하 철 룬→0.966), 135는 exact(1.0) → 점수 높은 135 채택
        seen.clear()
        def fake_ocr_b(pre):
            seen.append(pre[0])
            return {115: "완벽하 철 룬", 135: "완벽한 철 룬"}[pre[0]]
        with mock.patch.object(ocr_bridge, "_preprocess_name", side_effect=fake_pre), \
                mock.patch.object(ocr_bridge, "_ocr_name_text", side_effect=fake_ocr_b):
            m2 = ocr_bridge._resolve_name_candidate(b"raw")
        self.assertEqual(seen, [115, 135])
        self.assertEqual((m2.kind, m2.canonical, m2.score), ("exact", "완벽한 철 룬", 1.0))

        # 115에서 exact 확정 → 2차(135) 생략
        seen.clear()
        def fake_ocr_c(pre):
            seen.append(pre[0])
            return {115: "완벽한 철 룬", 135: "7조9훈"}[pre[0]]
        with mock.patch.object(ocr_bridge, "_preprocess_name", side_effect=fake_pre), \
                mock.patch.object(ocr_bridge, "_ocr_name_text", side_effect=fake_ocr_c):
            m3 = ocr_bridge._resolve_name_candidate(b"raw")
        self.assertEqual(seen, [115])
        self.assertEqual(m3.canonical, "완벽한 철 룬")

        # 둘 다 OCR 실패(예외) → 크래시 없이 빈 결과
        with mock.patch.object(ocr_bridge, "_preprocess_name", side_effect=RuntimeError("boom")):
            m4 = ocr_bridge._resolve_name_candidate(b"raw")
        self.assertEqual((m4.canonical, m4.matched), ("", False))

    def test_ocr_text_reads_two_lines_top_to_bottom(self):
        from unittest import mock
        import ocr_bridge
        # (y_center, x, height, text): 2줄 이름이 x 정렬로 뒤섞이지 않고 위→아래로 이어져야 한다
        words = [(10.0, 50, 20.0, "조각난"), (30.0, 10, 20.0, "트리스켈리온"),
                 (10.0, 10, 20.0, "산산이"), (10.0, 120, 20.0, "###")]
        with mock.patch.object(ocr_bridge.td, "ocr_windows", new=mock.AsyncMock(return_value=words)):
            text = ocr_bridge._ocr_name_text(b"pre")
        self.assertEqual(text, "산산이 조각난 트리스켈리온")
        m = ocr_bridge.match_name(text)
        self.assertEqual((m.matched, m.kind, m.canonical),
                         (True, "exact", "산산이 조각난 트리스켈리온"))

    def test_one_line_first_then_two_line_fallback(self):
        import ocr_bridge
        # 1) 1줄에서 확정 → 2줄 영역은 건드리지 않는다 (top 0.218, height 0.036)
        m, src, calls = self._read_with("완벽한 철 룬", "산산이 조각난 트리스켈리온")
        self.assertEqual(src, "1line")
        self.assertEqual(m.canonical, "완벽한 철 룬")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0], (0.218, 0.036))

        # 2) 1줄이 빈 문자열 → 2줄 영역(0.212, 0.052) 폴백
        m, src, calls = self._read_with("", "산산이 조각난 트리스켈리온")
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1], (0.212, 0.052))
        self.assertEqual((src, m.kind, m.canonical), ("2line", "exact", "산산이 조각난 트리스켈리온"))

        # 3) 1줄이 한글 없는 노이즈 → 폴백
        m, src, calls = self._read_with("1234", "분광 합금")
        self.assertEqual(len(calls), 2)
        self.assertEqual((src, m.kind, m.canonical), ("2line", "exact", "분광 합금"))

        # 4) 1줄은 사전 매칭 낮은 오독, 2줄은 정확 → 2줄 채택
        m, src, calls = self._read_with("완벽하 치 루", "완벽한 철 룬")
        self.assertEqual(len(calls), 2)
        self.assertEqual((src, m.matched, m.canonical), ("2line", True, "완벽한 철 룬"))

        # 5) 1줄(자모 0.815)이 2줄 쓰레기(7조9훈, 0.0)보다 나음 → 1줄 원문 유지
        m, src, calls = self._read_with("완벽하 치 루", "7조9훈")
        self.assertEqual(len(calls), 2)
        self.assertEqual((src, m.matched, m.canonical), ("1line", False, "완벽하 치 루"))

        # 6) 2줄 이름의 첫 줄 조각은 유일 접두어로 1줄에서 이미 복원
        m, src, calls = self._read_with("산산이 조각난", "")
        self.assertEqual(len(calls), 1)
        self.assertEqual((src, m.kind, m.canonical),
                         ("1line", "prefix", "산산이 조각난 트리스켈리온"))

    def test_misread_restore_and_safe_hold(self):
        import ocr_bridge
        # ① '완벽한철룬' → '완벽한 철 룬' (공백 제거 정확 일치, 1.0)
        m = ocr_bridge.match_name("완벽한철룬")
        self.assertEqual((m.matched, m.kind, m.canonical, m.score), (True, "exact", "완벽한 철 룬", 1.0))
        self.assertTrue(m.corrected)

        # ② 받침 1글자 오독은 자모 퍼지로 복원 (1위 0.966 vs 2위 0.828, 차 0.138 ≥ 0.08)
        m = ocr_bridge.match_name("완벽하 철 룬")
        self.assertEqual((m.matched, m.kind, m.canonical), (True, "fuzzy", "완벽한 철 룬"))
        self.assertAlmostEqual(m.score, 0.966, places=3)
        self.assertEqual(m.best_candidate, "완벽한 철 룬")

        # ③ '완벽하 치 루': 1위 '완벽한 철 룬' 0.815 vs 2위 '완벽한 투지 룬' 0.786 → 차 0.029 < 0.08 → 보정 보류(원문 유지)
        m = ocr_bridge.match_name("완벽하 치 루")
        self.assertFalse(m.matched)
        self.assertEqual(m.canonical, "완벽하 치 루")
        self.assertEqual(m.best_candidate, "완벽한 철 룬")
        self.assertAlmostEqual(m.score, 0.815, places=3)
        self.assertAlmostEqual(m.runner_up_score, 0.786, places=3)
        self.assertLess(m.score - m.runner_up_score, ocr_bridge.FUZZY_MIN_MARGIN)

        # ④ '기초의' → 유일 접두어 '기초의 룬' 복원
        m = ocr_bridge.match_name("기초의")
        self.assertEqual((m.matched, m.kind, m.canonical, m.score), (True, "prefix", "기초의 룬", 0.75))

        # ⑤ '7조9훈': 가까운 사전명 없음 → 보정 없음
        m = ocr_bridge.match_name("7조9훈")
        self.assertFalse(m.matched)
        self.assertEqual(m.canonical, "7조9훈")
        self.assertLess(m.score, ocr_bridge.FUZZY_MIN_SCORE)

        # ⑥ '분광 합금', 긴 2줄 이름은 그대로 정확 확정
        self.assertEqual(ocr_bridge.match_name("분광 합금").canonical, "분광 합금")
        self.assertEqual(ocr_bridge.match_name("분광합금").canonical, "분광 합금")
        m = ocr_bridge.match_name("산산이 조각난 트리스켈리온")
        self.assertEqual((m.matched, m.kind, m.canonical), (True, "exact", "산산이 조각난 트리스켈리온"))
        m = ocr_bridge.match_name("산산이 조각난")
        self.assertEqual((m.matched, m.kind, m.canonical), (True, "prefix", "산산이 조각난 트리스켈리온"))

        # ⑦ 사전에 없는 이름은 엉뚱한 아이템으로 덮어쓰지 않는다
        m = ocr_bridge.match_name("완벽한 영혼 핵")
        self.assertFalse(m.matched)
        self.assertEqual(m.canonical, "완벽한 영혼 핵")

        # ⑧ '신성한'은 사전 '신성한 꽃'과 기본 화폐 '신성한 오브' 둘 다의 접두어 → 보류(접두어 복원 안 함)
        m = ocr_bridge.match_name("신성한")
        self.assertFalse(m.matched)
        self.assertEqual(m.canonical, "신성한")

        # ⑨ 기본 화폐 1글자 오독 방어 유지 ('늬성한오브'→'신성한 오브'), 같은 길이만
        m = ocr_bridge.match_name("늬성한오브")
        self.assertEqual((m.matched, m.kind, m.canonical), (True, "currency", "신성한 오브"))
        self.assertAlmostEqual(m.score, 0.8, places=3)
        # '상위/완벽한 ~ 오브'는 기본 화폐로 뭉개지 않고 자기 이름으로 확정
        for name in ("상위 엑잘티드 오브", "완벽한 카오스 오브", "상위 카오스 오브"):
            m = ocr_bridge.match_name(name)
            self.assertEqual((m.matched, m.kind, m.canonical), (True, "exact", name))
        for name in ("엑잘티드 오브", "신성한 오브", "카오스 오브"):
            self.assertEqual(ocr_bridge.match_name(name).canonical, name)
            self.assertEqual(ocr_bridge.match_name(name.replace(" ", "")).canonical, name)

    def test_currency_quantity_suffix_in_match_name(self):
        import ocr_bridge
        # 실게임 스샷: 매도 요청 화폐가 '신성한 오브 2'로 읽혀 차단됐던 건
        for raw, canon in (("신성한 오브 2", "신성한 오브"), ("신성한 오브 1", "신성한 오브"),
                           ("신성한 오브2", "신성한 오브"), ("신성한 오브  3", "신성한 오브"),
                           ("신성한 오브 8c", "신성한 오브"), ("신성한 오브 80", "신성한 오브"),
                           ("신성한 오브 1x", "신성한 오브"), ("신성한 오브8c", "신성한 오브"),
                           ("카오스 오브 1", "카오스 오브"), ("카오스 오브 21", "카오스 오브"),
                           ("엑잘티드 오브 12", "엑잘티드 오브"), ("신성한오브 2", "신성한 오브"),
                           ("카오스오브1", "카오스 오브"), ("엑잘티드 오브 10", "엑잘티드 오브")):
            m = ocr_bridge.match_name(raw)
            self.assertEqual((m.matched, m.kind, m.canonical, m.score), (True, "currency", canon, 1.0), raw)
            self.assertTrue(m.corrected, raw)
        # 지원 화폐명 뒤 수량 꼬리 → 화폐명 (긴 이름 우선 — '완벽한 엑잘티드 오브 2' 가 '엑잘티드 오브'로 잘리지 않는다)
        for raw, canon in (("완벽한 엑잘티드 오브 2", "완벽한 엑잘티드 오브"),
                           ("완벽한 엑잘티드 오브 12", "완벽한 엑잘티드 오브"),
                           ("상위 엑잘티드 오브 5", "상위 엑잘티드 오브"),
                           ("완벽한 카오스 오브 1", "완벽한 카오스 오브"),
                           ("완벽한 카오스 오브8c", "완벽한 카오스 오브"),
                           ("상위 카오스 오브 3", "상위 카오스 오브")):
            m = ocr_bridge.match_name(raw)
            self.assertEqual((m.matched, m.kind, m.canonical, m.score), (True, "currency", canon, 1.0), raw)
            self.assertTrue(m.corrected, raw)
        self.assertEqual(ocr_bridge.match_name("상위 카오스 오브").canonical, "상위 카오스 오브")
        self.assertEqual(ocr_bridge.match_name("완벽한 엑잘티드 오브").canonical, "완벽한 엑잘티드 오브")
        self.assertEqual(ocr_bridge.match_name("완벽한 엑잘티드 오브 12").canonical, "완벽한 엑잘티드 오브")
        self.assertEqual(ocr_bridge.match_name("상위 카오스 오브 3").canonical, "상위 카오스 오브")
        for raw in ("미러 오브 2", "신성한 오브 2세대", "신성한 오브 II",
                    "신성한 오브 파편", "상위 신성한 오브 2", "알 수 없는 오브", "알 수 없는 오브 2"):
            m = ocr_bridge.match_name(raw)
            self.assertFalse(m.matched, raw)
            self.assertEqual(m.canonical, raw, raw)
        for raw in ("왕의 머리 2", "신성한 꽃 2"):
            m = ocr_bridge.match_name(raw)
            self.assertNotIn(m.canonical, ("신성한 오브", "카오스 오브", "엑잘티드 오브"), raw)

    def test_family_items_never_cross_matched(self):
        import ocr_bridge
        same_family = [
            ("신비한 합금", "재빠른 합금"),
            ("상위 풍요의 에센스", "완벽한 풍요의 에센스"),
            ("상위 풍요의 에센스", "하위 풍요의 에센스"),
            ("하위 풍요의 에센스", "완벽한 풍요의 에센스"),
            ("하위 철 룬", "상위 철 룬"),
            ("상위 철 룬", "완벽한 철 룬"),
            ("하위 철 룬", "완벽한 철 룬"),
            ("상위 풍요의 에센스", "풍요의 에센스"),
        ]
        for a, b in same_family:
            ma, mb = ocr_bridge.match_name(a), ocr_bridge.match_name(b)
            self.assertEqual((ma.matched, ma.kind, ma.canonical), (True, "exact", a), a)
            self.assertEqual((mb.matched, mb.kind, mb.canonical), (True, "exact", b), b)
            # 공백 없는 OCR 출력도 각자 자기 정본
            self.assertEqual(ocr_bridge.match_name(a.replace(" ", "")).canonical, a)
            self.assertEqual(ocr_bridge.match_name(b.replace(" ", "")).canonical, b)
        # 한 글자 오독이어도 다른 등급/접두어 아이템으로 넘어가지 않는다
        self.assertEqual(ocr_bridge.match_name("신비합금").canonical, "신비한 합금")
        self.assertEqual(ocr_bridge.match_name("신비한 합곰").canonical, "신비한 합금")
        self.assertEqual(ocr_bridge.match_name("재빠른 합곰").canonical, "재빠른 합금")
        for q, wrong in (("신비합금", "재빠른 합금"), ("재빠른 합곰", "신비한 합금")):
            self.assertNotEqual(ocr_bridge.match_name(q).canonical, wrong)

    def test_full_dictionary_corruption_no_cross_item_mismatch(self):
        """사전 702행(고유 701개) 전체 대상 오매칭 검증."""
        import ocr_bridge
        names = ocr_bridge._load_name_dictionary()
        self.assertEqual(len(names), 701)
        idx = ocr_bridge._name_index()

        def drop_finals(s):          # 모든 받침 증발 — 제보 증상과 같은 유형
            out = []
            for ch in s:
                code = ord(ch)
                if 0xAC00 <= code <= 0xD7A3:
                    out.append(chr(code - ((code - 0xAC00) % 28)))
                elif not ch.isspace():
                    out.append(ch)
            return "".join(out)

        def drop_last_syllable(s):   # 마지막 글자 탈락 — 잘린 이름(접두어) 경로
            c = "".join(s.split())
            return c[:-1] if len(c) >= 2 else c

        for label, corruptor in (("받침 증발", drop_finals), ("끝 글자 탈락", drop_last_syllable)):
            restored = unmatched = 0
            for name in names:
                q = corruptor(name)
                compact_name = "".join(name.split())
                compact_q = "".join(q.split())
                if compact_q == compact_name or not compact_q:
                    continue
                # 오염 결과가 다른 정본명과 '완전히 같은 문자열'이 된 우연 충돌은 판정 대상 제외
                if idx.exact.get(compact_q) not in (None, name):
                    continue
                m = ocr_bridge.match_name(q)
                if m.matched:
                    self.assertEqual(m.canonical, name,
                                     f"{label}: {name!r} → {q!r} → {m.canonical!r} ({m.kind})")
                    restored += 1
                else:
                    self.assertEqual(m.canonical, q)
                    self.assertFalse(m.corrected)
                    unmatched += 1
            self.assertGreater(restored, 300, label)

    def test_validate_pair_regression_after_correction(self):
        import ocr_bridge
        from engine import CaptureMeta, validate_pair
        # 보정된 이름으로도 매수↔매도 품목 일치 통과
        buy = CaptureMeta(request_item=ocr_bridge.match_name("완벽한철룬").canonical, hold_item="엑잘티드 오브")
        sell = CaptureMeta(request_item="신성한 오브", hold_item=ocr_bridge.match_name("완벽한 철룬").canonical)
        self.assertEqual(validate_pair(buy, sell), [])
        # 전 화폐 자동 판별(A → X → B) 회귀 없음
        self.assertEqual(validate_pair(
            CaptureMeta(request_item="완벽한 철 룬", hold_item="신성한 오브"),
            CaptureMeta(request_item="카오스 오브", hold_item="완벽한 철 룬")), [])
        self.assertEqual(validate_pair(
            CaptureMeta(request_item="완벽한 철 룬", hold_item="카오스 오브"),
            CaptureMeta(request_item="엑잘티드 오브", hold_item="완벽한 철 룬")), [])
        # 다른 합금(신비한 vs 재빠른)은 여전히 품목 불일치로 차단
        errors = validate_pair(
            CaptureMeta(request_item="신비한 합금", hold_item="신성한 오브"),
            CaptureMeta(request_item="신성한 오브", hold_item="재빠른 합금"))
        self.assertTrue(any("품목 불일치" in e for e in errors))
        # validate_pair 유사도 0.55 기준 유지: 0.55 미만은 차단
        from difflib import SequenceMatcher
        self.assertLess(SequenceMatcher(None, "신비한합금", "재빠른합금").ratio(), 0.55)


class TestOrderBox(unittest.TestCase):
    """주문 액션 박스(format_order_box) — 매수·매도 2줄 핵심 주문 표기."""

    RATES = {"div_ex": 350, "div_chaos": 23.6, "chaos_ex": 15.3}
    ESSENCE_BUY = meta("완벽한 가속의 에센스", "엑잘티드 오브")
    ESSENCE_SELL = meta("신성한 오브", "완벽한 가속의 에센스")

    def test_screenshot_three_round_multi_price_buy(self):
        # 승권 님 실게임 스샷 재현: 24×11 · 26×11 · 28×11 엑 매수 → 1디당 11개로 3회 매도
        # gold_fees.json 연동 뒤: 회차당 받는 item 11개×1,000 + 받는 디 1개×800 = 11,800골드 →
        # 3회 누적 35,400골드 · 1디 수익당 5.7만골드(≤15만) → 3바퀴 모두 GO 기준을 충족한다.
        r = evaluate([Row(1, 24, 11), Row(1, 26, 11), Row(1, 28, 11)], [Row(1, 11, 3)], 360,
                     EngineConfig(), self.ESSENCE_BUY, self.ESSENCE_SELL, now=NOW)
        self.assertEqual(r["level"], "go")
        self.assertIn("3바퀴", r["banner"])
        self.assertEqual(r["best"]["cum_cost_ex"], 858)
        self.assertAlmostEqual(r["profit_ex"], 222)
        self.assertEqual(r["gold"], 33 * 1000 + 3 * 800)
        self.assertLessEqual(r["gold_per_div"], EngineConfig().go_gold_per_div)
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["buy_main"], "총 33개 · 858엑")
        self.assertEqual(ob["buy_sub"], "24×11 · 26×11 · 28×11")
        self.assertEqual(ob["sell_main"], "33개 → 3디")
        self.assertEqual(ob["sell_sub"], "1디당 11개")
        self.assertEqual((ob["items"], ob["cost"], ob["receive"]), (33, 858.0, 3.0))
        self.assertEqual(ob["notice"], "")

    def test_single_price_warn_and_go_single_line(self):
        # 단일 호가 WARN (1바퀴): 23엑×11개 = 253엑 → 1디
        r = evaluate([Row(1, 23, 100)], [Row(1, 11, 1)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "warn")
        self.assertIn("1바퀴", r["banner"])
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["buy_main"], "11개 × 23엑 = 253엑")
        self.assertEqual(ob["buy_sub"], "")
        self.assertEqual(ob["sell_main"], "11개 → 1디")
        self.assertEqual(ob["sell_sub"], "1디당 11개")

        # 단일 호가 GO (9바퀴): 18엑×99개 = 1,782엑 → 9디
        r2 = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                      GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r2["level"], "go")
        ob2 = format_order_box(r2)
        self.assertEqual(ob2["kind"], "action")
        self.assertEqual(ob2["buy_main"], "99개 × 18엑 = 1,782엑")
        self.assertEqual(ob2["buy_sub"], "")
        self.assertEqual(ob2["sell_main"], "99개 → 9디")
        self.assertEqual(ob2["sell_sub"], "1디당 11개")

    def test_pass_blocked_no_order_numbers_only_hold_notice(self):
        # 적자 PASS
        r = evaluate([Row(1, 40, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "pass")
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "hold")
        self.assertEqual(ob["notice"], "주문 보류 — PASS · 적자")
        self.assertEqual((ob["buy_main"], ob["sell_main"], ob["buy_sub"], ob["sell_sub"]), ("", "", "", ""))
        self.assertEqual((ob["items"], ob["cost"], ob["receive"]), (0, 0.0, 0.0))

        # 골드·수익 미달 PASS (best 는 있지만 판정이 PASS → 숫자 미노출)
        r2 = evaluate([Row(1, 25, 100)], [Row(1, 11, 1)], 300, EngineConfig(),
                      GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r2["level"], "pass")
        self.assertIsNotNone(r2["best"])
        ob2 = format_order_box(r2)
        self.assertEqual(ob2["kind"], "hold")
        self.assertEqual(ob2["notice"], "주문 보류 — PASS · 골드·수익 미달")
        self.assertEqual(ob2["buy_main"], "")

        # 계산 불가 PASS (행 없음)
        r3 = evaluate([], [], 350, EngineConfig(), GOOD_BUY, GOOD_SELL, now=NOW)
        ob3 = format_order_box(r3)
        self.assertEqual(ob3["kind"], "hold")
        self.assertEqual(ob3["notice"], "주문 보류 — PASS · 계산 불가")

        # 품목 불일치 차단
        r4 = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                      GOOD_BUY, meta("신성한 오브", "재빠른 합금"), now=NOW)
        self.assertEqual(r4["level"], "blocked")
        ob4 = format_order_box(r4)
        self.assertEqual(ob4["kind"], "hold")
        self.assertEqual(ob4["notice"], "주문 보류 — 차단 · 품목/방향 확인")
        self.assertEqual(ob4["sell_main"], "")

    def test_stale_rate_fail_and_ocr_risk_hold(self):
        # 오래된 가격(stale) → best 가 있어도 주문 숫자 미노출
        r = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     meta("신비한 합금", "엑잘티드 오브", at=NOW - 61), GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "stale")
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "hold")
        self.assertEqual(ob["notice"], "주문 보류 — 오래된 가격 · 재캡처")
        self.assertEqual(ob["buy_main"], "")

        # 환율 조회 실패(warn, best 없음)
        r2 = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], None, EngineConfig(),
                      GOOD_BUY, GOOD_SELL, now=NOW)
        ob2 = format_order_box(r2)
        self.assertEqual(ob2["kind"], "hold")
        self.assertEqual(ob2["notice"], "주문 보류 — 환율 조회 실패 · 수동 입력 필요")

        # OCR 오독 의심(warn, 마진 500% 초과) → 숫자 미노출
        r3 = evaluate([Row(1, 1, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                      GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r3["level"], "warn")
        self.assertIn("OCR 오독 의심", r3["banner"])
        ob3 = format_order_box(r3)
        self.assertEqual(ob3["kind"], "hold")
        self.assertEqual(ob3["notice"], "주문 보류 — OCR 오독 의심 · 확인")
        self.assertEqual(ob3["buy_main"], "")

    def test_full_currency_units_action_text(self):
        rates = self.RATES
        # 엑 → 카 (보유 엑잘, 매도 요청 카오스): 10엑×20개 = 200엑 → 30카 (2개당 3카)
        r = evaluate([Row(1, 10, 100)], [Row(3, 2, 30)], None, EngineConfig(),
                     meta("신비한 합금", "엑잘티드 오브"), meta("카오스 오브", "신비한 합금"),
                     now=NOW, rates=rates)
        self.assertEqual(r["level"], "go")
        ob = format_order_box(r)
        self.assertEqual((ob["kind"], ob["buy_main"], ob["sell_main"], ob["sell_sub"]),
                         ("action", "20개 × 10엑 = 200엑", "20개 → 30카", "2개당 3카"))

        # 디 → 엑 (보유 신성한, 매도 요청 엑잘티드): 0.05디×2개 = 0.1디 → 100엑 (1개당 50엑)
        r2 = evaluate([Row(20, 1, 100)], [Row(50, 1, 100)], None, EngineConfig(),
                      meta("신비한 합금", "신성한 오브"), meta("엑잘티드 오브", "신비한 합금"),
                      now=NOW, rates=rates)
        self.assertEqual(r2["level"], "warn")
        self.assertEqual(r2["unit"], "디")
        ob2 = format_order_box(r2)
        self.assertEqual(ob2["kind"], "action")
        self.assertEqual(ob2["buy_main"], "2개 × 0.05디 = 0.1디")
        self.assertEqual(ob2["sell_main"], "2개 → 100엑")
        self.assertEqual(ob2["sell_sub"], "1개당 50엑")

        # 디 → 카 (보유 신성한, 매도 요청 카오스): 0.05디×30개 = 1.5디 → 39카 (10개당 13카)
        # 골드 표에 없는 품목명으로 기존 '골드 미추정' 경로의 액션 박스 표기를 검증한다
        r3 = evaluate([Row(20, 1, 100)], [Row(13, 10, 50)], None, EngineConfig(),
                      meta("표에없는 품목", "신성한 오브"), meta("카오스 오브", "표에없는 품목"),
                      now=NOW, rates=rates)
        self.assertEqual(r3["level"], "warn")
        self.assertIsNone(r3["gold"])
        self.assertIn("환전 골드 미추정", r3["reason"])
        ob3 = format_order_box(r3)
        self.assertEqual(ob3["kind"], "action")
        self.assertEqual(ob3["buy_main"], "30개 × 0.05디 = 1.5디")
        self.assertEqual(ob3["sell_main"], "30개 → 39카")
        self.assertEqual(ob3["sell_sub"], "10개당 13카")

        # 카 → 카 같은 화폐 왕복: 1.1카×70개 = 77카 → 91카 (10개당 13카)
        r4 = evaluate([Row(10, 11, 100)], [Row(13, 10, 100)], None, EngineConfig(),
                      meta("신비한 합금", "카오스 오브"), meta("카오스 오브", "신비한 합금"),
                      now=NOW, rates=rates)
        self.assertEqual(r4["level"], "go")
        ob4 = format_order_box(r4)
        self.assertEqual(ob4["buy_main"], "70개 × 1.1카 = 77카")
        self.assertEqual(ob4["sell_main"], "70개 → 91카")
        self.assertEqual(ob4["sell_sub"], "10개당 13카")

    def test_fractional_price_ceil_shows_total_plus_lot_sub(self):
        # 2:35 비율 → 17.5엑×11개 = 192.5엑 → 엑잘 정수 올림 193엑: 곱셈식 대신 총액 + 호가 보조줄
        cfg = EngineConfig(stock_unit_mode=STOCK_MODE_TRADE_UNITS)
        r = evaluate([Row(2, 35, 10)], [Row(1, 11, 5)], 350, cfg, GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "go")
        self.assertEqual(r["best"]["cum_cost_ex"], 193)
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["buy_main"], "총 11개 · 193엑")
        self.assertEqual(ob["buy_sub"], "17.5×11")
        self.assertEqual(ob["sell_main"], "11개 → 1디")
        self.assertEqual(ob["sell_sub"], "1디당 11개")

    def test_multi_sell_ratio_groups(self):
        # 매도 호가가 두 단: 1디당 11개 ×1회 + 1디당 12개 ×1회 → 23개 → 2디
        r = evaluate([Row(1, 10, 100)], [Row(1, 11, 1), Row(1, 12, 1)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "go")
        ob = format_order_box(r)
        self.assertEqual(ob["buy_main"], "23개 × 10엑 = 230엑")
        self.assertEqual(ob["sell_main"], "총 23개 → 2디")
        self.assertEqual(ob["sell_sub"], "1디당 11개 주문 1회 · 1디당 12개 주문 1회")
        self.assertEqual((ob["items"], ob["cost"], ob["receive"]), (23, 230.0, 2.0))

    def test_best_cycle_only_excludes_losing_extra_round(self):
        # 2회차는 적자(350-440) → cycles 에는 남지만 best=1 → 액션 박스는 1바퀴분만
        r = evaluate([Row(1, 10, 11), Row(1, 40, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "go")
        self.assertEqual(len(r["cycles"]), 2)
        self.assertEqual(r["best"]["cycle"], 1)
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["items"], 11)
        self.assertEqual(ob["cost"], 110.0)
        self.assertEqual(ob["buy_main"], "11개 × 10엑 = 110엑")
        self.assertEqual(ob["sell_main"], "11개 → 1디")

    def test_none_and_missing_cycles(self):
        self.assertEqual(format_order_box(None)["kind"], "none")
        self.assertEqual(format_order_box({})["kind"], "hold")
        ob = format_order_box({"level": "go", "banner": "GO", "best": {"cycle": 1}, "cycles": []})
        self.assertEqual(ob["kind"], "hold")
        self.assertEqual(ob["notice"], "주문 보류 — 계산 회차 없음")

    def test_cycle_exposes_buy_lots_and_sell_fields(self):
        # 액션 박스 근거가 되는 회차별 실수치 필드
        r = evaluate([Row(1, 24, 11), Row(1, 26, 11)], [Row(1, 11, 2)], 360, EngineConfig(),
                     self.ESSENCE_BUY, self.ESSENCE_SELL, now=NOW)
        c1, c2 = r["cycles"]
        self.assertEqual(c1["buy_lots"], [{"per_item": 24.0, "qty": 11, "ratio": "1:24"}])
        self.assertEqual(c2["buy_lots"], [{"per_item": 26.0, "qty": 11, "ratio": "1:26"}])
        self.assertEqual((c1["sell_req"], c1["sell_items"], c1["sell_ratio"]), (1, 11, "1:11"))


class TestSellDecimalRestore(unittest.TestCase):
    """2차 매도 비율 소수점 누락(2.33:1 → 233:1) 복원 — 실게임 +10899.5% 오독 재발 방지."""

    RATE = 350.0
    BUY_META = meta("완벽한 엑잘티드 오브", "엑잘티드 오브")
    SELL_META = meta("신성한 오브", "완벽한 엑잘티드 오브")

    def test_screenshot_buy_741_sell_233_restored_to_2_33_warn(self):
        # 실측 스샷: 매수 1:739/740/744 (5개 3,707엑) + 매도 OCR '233:1' (실제 2.33:1, 재고 1,165)
        buy_rows = [Row(1, 739, 1), Row(1, 740, 2), Row(1, 744, 2)]
        sell_rows = [Row(233, 1, 1165)]
        r = evaluate(buy_rows, sell_rows, self.RATE, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW)
        # GO로 확정하지 않고 WARN + ⚠ OCR 보정 행을 남긴다
        self.assertEqual(r["level"], "warn")
        self.assertIn("OCR 보정", r["banner"])
        self.assertNotIn("GO", r["banner"])
        self.assertEqual(len(r["repaired_rows"]), 1)
        self.assertEqual(r["repaired_rows"][0].ratio_text, "2.33:1")
        self.assertEqual(r["repaired_rows"][0].repair_kind, "소수점 복원")
        # 233디(×350 = 81,550엑) 오독이 아니라 2.33디(×350 = 815.5엑) 기준으로 계산
        self.assertEqual(len(r["cycles"]), 5)
        self.assertEqual(r["best"]["cycle"], 5)
        self.assertEqual(r["best"]["cum_cost_ex"], 3707)
        self.assertAlmostEqual(r["profit_ex"], 5 * (2.33 * 350 - 741.4), places=1)
        self.assertLess(r["margin_pct"], 20.0)
        self.assertGreater(r["margin_pct"], 0.0)
        self.assertIn("소수점 복원", r["reason"])
        # 원본 입력 Row는 건드리지 않는다
        self.assertEqual(sell_rows[0].left, 233)
        self.assertFalse(sell_rows[0].repaired)
        # 표시: 1개당 2.33디
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["sell_main"], "5개 → 11.65디")
        self.assertEqual(ob["sell_sub"], "1개당 2.33디")

    def test_normal_fractional_sell_2_33_not_touched(self):
        # 진짜 2.33:1 정상 입력은 보정 대상이 아니다 (repaired_rows 없음)
        r = evaluate([Row(1, 741, 5)], [Row(2.33, 1, 5)], self.RATE, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW)
        self.assertEqual(r["repaired_rows"], [])
        self.assertNotIn("OCR 보정", r["banner"])
        # gold_fees.json: 받는 item 2개×1,000 + 받는 디 4.66개×800 = 5,728골드 → 1디 수익당 1.3만골드 → GO
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 2 * 1000 + 4.66 * 800)
        self.assertEqual(r["level"], "go")
        self.assertIn("GO", r["banner"])
        self.assertAlmostEqual(r["margin_pct"], (2.33 * 350 - 741) / 741 * 100, places=1)

    def test_genuine_1_to_150_low_price_item_not_restored(self):
        # 진짜 '1디 → 150개' 매도(1:150): 매수 10엑 대비 적자 → 복원하지 않고 적자 PASS
        buy_rows = [Row(1, 10, 1000)]
        sell_rows = [Row(1, 150, 100)]
        r = evaluate(buy_rows, sell_rows, self.RATE, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["repaired_rows"], [])
        self.assertNotEqual(r["level"], "go")
        self.assertEqual(r["level"], "pass")
        self.assertLess(r["cycles"][0]["step_profit_ex"], 0)
        self.assertEqual(sell_rows[0].ratio_text, "1:150")

    def test_genuine_150_to_1_not_restored_when_candidate_out_of_range(self):
        # 큰 쪽 150:1(150디/개) — ÷100 후보 1.5:1도 매수 10엑 대비 +5,150%로 범위 밖 → 복원하지 않음
        buy_rows = [Row(1, 10, 100)]
        sell_rows = [Row(150, 1, 1500)]
        r = evaluate(buy_rows, sell_rows, self.RATE, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["repaired_rows"], [])
        self.assertEqual(r["level"], "warn")
        self.assertIn("OCR 오독 의심", r["banner"])
        self.assertEqual(sell_rows[0].left, 150)
        self.assertFalse(sell_rows[0].repaired)

    def test_restored_case_never_go_even_when_thresholds_pass(self):
        # 복원 후 수익·골드 기준을 충족해도 GO로 확정하지 않고 WARN으로 멈춘다
        r = evaluate([Row(1, 500, 10)], [Row(233, 1, 10)], self.RATE, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW)
        self.assertEqual(r["level"], "warn")
        self.assertIn("OCR 보정", r["banner"])
        self.assertEqual(len(r["repaired_rows"]), 1)
        self.assertEqual(r["repaired_rows"][0].ratio_text, "2.33:1")
        self.assertGreater(r["profit_ex_equiv"], EngineConfig().go_profit_ex)


class TestBuyDecimalRestore(unittest.TestCase):
    """1차 매수 비율 소수점 누락(1:2.44 → 1:244) 복원 — 실게임 -242디(-99.0%) 적자 오독 재발 방지."""

    # 실측 스샷 하단: 1디 = 350엑(수동) · 1디 = 23.22카 · 1카 = 16.6엑
    RATES = {"div_ex": 350, "div_chaos": 23.22, "chaos_ex": 16.6}
    BUY_META = meta("완벽한 엑잘티드 오브", "신성한 오브")          # A=디, X=완엑
    SELL_META = meta("카오스 오브", "완벽한 엑잘티드 오브")         # B=카, X=완엑

    def test_screenshot_buy_244_sell_55_chaos_restored_to_2_44_warn(self):
        # 실측 스샷: 매수 1:244(실제 1:2.44) + 매도 1개당 55카(1:55 비율의 합성 행)
        # 복원 전: 원가 244디 → 수취 55/23.22=2.37디 → 1바퀴 -242디 (-99.0%) "PASS · 적자"
        buy_rows = [Row(1, 244, 1)]
        sell_rows = [Row(55, 1, 55)]
        r = evaluate(buy_rows, sell_rows, 350, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW, rates=self.RATES)
        # 복원 뒤에도 소폭 적자(-2.9%)지만 GO가 아닌 WARN + ⚠ OCR 보정으로 멈춘다
        self.assertEqual(r["level"], "warn")
        self.assertIn("OCR 보정", r["banner"])
        self.assertNotIn("GO", r["banner"])
        self.assertEqual(len(r["repaired_rows"]), 1)
        self.assertEqual(r["repaired_rows"][0].ratio_text, "1:2.44")
        self.assertEqual(r["repaired_rows"][0].repair_kind, "소수점 복원")
        self.assertIn("매수 1:244 → 1:2.44 소수점 복원", r["reason"])
        self.assertIn("-0.071디 (-2.9%)", r["reason"])
        self.assertNotIn("-242", r["reason"])
        self.assertNotIn("-99.0%", r["reason"])
        # 244디(OCR)가 아니라 2.44디(복원) 기준으로 계산
        c1 = r["cycles"][0]
        self.assertEqual(len(r["cycles"]), 1)
        self.assertAlmostEqual(c1["cum_cost_ex"], 2.44, places=2)
        self.assertAlmostEqual(c1["cum_rev_ex"], 55 / 23.22, places=3)
        self.assertAlmostEqual(c1["cum_profit_ex"], 55 / 23.22 - 2.44, places=3)
        self.assertAlmostEqual(c1["cum_margin_pct"], (55 / 23.22 - 2.44) / 2.44 * 100, places=1)
        self.assertGreater(c1["cum_profit_ex"], -1.0)   # -242디가 아님
        self.assertIsNone(r["best"])                    # 여전히 적자라 추천 회차 없음
        self.assertEqual(r["unit"], "디")
        # 주문 박스: 잘못된 숫자(-242디)를 내놓지 않고 OCR 보정 안내로 보류
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "hold")
        self.assertEqual(ob["notice"], "주문 보류 — ⚠ OCR 보정 · 비율 눈으로 확인")
        self.assertEqual((ob["buy_main"], ob["sell_main"]), ("", ""))
        # 원본 입력 Row는 건드리지 않는다
        self.assertEqual(buy_rows[0].ratio_text, "1:244")
        self.assertFalse(buy_rows[0].repaired)
        self.assertEqual(sell_rows[0].ratio_text, "55:1")
        self.assertFalse(sell_rows[0].repaired)
        # 같은 건이 매도 쪽까지 동시 복원되지 않는다
        self.assertNotIn("매도 ", r["reason"])

    def test_restored_buy_profitable_still_warn_never_go(self):
        # 매수 1:2400(실제 1:24엑) + 매도 1디당 11개: 복원 전 -98.7% 적자, 복원 후 GO 기준 충족
        r = evaluate([Row(1, 2400, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "warn")
        self.assertIn("OCR 보정", r["banner"])
        self.assertNotIn("GO", r["banner"])
        self.assertEqual(len(r["repaired_rows"]), 1)
        self.assertEqual(r["repaired_rows"][0].ratio_text, "1:24")
        self.assertEqual(r["repaired_rows"][0].repair_kind, "소수점 복원")
        self.assertIn("매수 1:2400 → 1:24 소수점 복원", r["reason"])
        # 복원 후 수익·골드 기준은 GO 조건을 넘지만 WARN으로 멈춘다
        self.assertEqual(r["best"]["cycle"], 9)
        self.assertAlmostEqual(r["profit_ex"], 774.0, places=1)
        self.assertGreater(r["profit_ex_equiv"], EngineConfig().go_profit_ex)
        self.assertLessEqual(r["gold_per_div"], EngineConfig().go_gold_per_div)
        # 주문 박스 수치는 복원된 24엑 기준으로 정상 표시
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["buy_main"], "99개 × 24엑 = 2,376엑")
        self.assertEqual(ob["sell_main"], "99개 → 9디")
        self.assertEqual(ob["sell_sub"], "1디당 11개")

    def test_normal_fractional_buy_2_44_not_touched(self):
        # 진짜 1:2.44 정상 입력은 보정 대상이 아니다 (repaired_rows 없음, PASS · 적자)
        r = evaluate([Row(1, 2.44, 5)], [Row(55, 1, 55)], 350, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW, rates=self.RATES)
        self.assertEqual(r["repaired_rows"], [])
        self.assertNotIn("OCR 보정", r["banner"])
        self.assertEqual(r["level"], "pass")
        self.assertEqual(r["banner"], "PASS · 적자")
        self.assertAlmostEqual(r["cycles"][0]["cum_cost_ex"], 2.44, places=2)
        self.assertAlmostEqual(r["cycles"][0]["cum_margin_pct"], (55 / 23.22 - 2.44) / 2.44 * 100, places=1)

    def test_genuine_moderate_losses_not_restored(self):
        # 진짜 -30% · -70% 적자는 손대지 않고 PASS · 적자 유지
        # -30%: 매수 10엑 vs 매도 1디당 50개(1개 7엑)
        r = evaluate([Row(1, 10, 100)], [Row(1, 50, 100)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["repaired_rows"], [])
        self.assertEqual((r["level"], r["banner"]), ("pass", "PASS · 적자"))
        self.assertIn("-30.0%", r["reason"])
        # -70%: 매수 30엑 vs 매도 1디당 39개(1개 8.97엑)
        r2 = evaluate([Row(1, 30, 100)], [Row(1, 39, 100)], 350, EngineConfig(),
                      GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r2["repaired_rows"], [])
        self.assertEqual((r2["level"], r2["banner"]), ("pass", "PASS · 적자"))
        self.assertIn("-70.1%", r2["reason"])

    def test_div10_only_candidate_needs_minus_90_or_deeper(self):
        from engine import restore_buy_decimals
        ref = 3.0
        # 1:28 → -89.3%(> -90%): ÷100 후보 0.028은 범위 밖, ÷10 후보 2.8(+7%)은 있어도 채택하지 않는다
        rows_a, notes_a = restore_buy_decimals([Row(1, 28, 5)], ref)
        self.assertEqual(notes_a, [])
        self.assertEqual(rows_a[0].ratio_text, "1:28")
        self.assertFalse(rows_a[0].repaired)
        # 1:30 → -90.0%(매도 대비 10배): ÷10 후보 3(+0%) 채택 — 다만 evaluate 는 WARN 까지만
        rows_b, notes_b = restore_buy_decimals([Row(1, 30, 5)], ref)
        self.assertEqual(rows_b[0].ratio_text, "1:3")
        self.assertEqual(rows_b[0].repair_kind, "소수점 복원")
        self.assertEqual(len(notes_b), 1)
        self.assertIn("매수 1:30 → 1:3 소수점 복원", notes_b[0])

    def test_exact_10x_genuine_loss_never_go_only_warn(self):
        # 매수 100엑 vs 매도 10엑(-90.0%): ÷10 후보가 들어와도 GO 없이 WARN + 눈으로 확인뿐
        r = evaluate([Row(1, 100, 100)], [Row(1, 35, 100)], 350, EngineConfig(),
                     GOOD_BUY, GOOD_SELL, now=NOW)
        self.assertEqual(r["level"], "warn")
        self.assertIn("OCR 보정", r["banner"])
        self.assertNotIn("GO", r["banner"])
        self.assertEqual(len(r["repaired_rows"]), 1)
        self.assertEqual(r["repaired_rows"][0].ratio_text, "1:10")
        self.assertIn("눈으로 확인", r["reason"])
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "hold")
class TestPremiumCurrencySupport(unittest.TestCase):
    """고액 준기축(상위/완벽한 엑잘티드·카오스 오브)을 A/B로 개방 — 직접 API 페어만 사용 + 환전 골드 미추정."""

    # /api/currency-exchange/poe2/1798380000 (Conquerors of Wraeclast) 실측 volume_traded 비율
    RATES = {
        "div_ex": 364.6, "div_chaos": 23.22, "chaos_ex": 16.6,
        "div_gex": 54.1, "div_gch": 7.606, "div_pex": 0.4152, "div_pch": 0.3606,
        "ex_gex": 0.1461, "ex_gch": 0.02561, "ex_pex": 0.001464, "ex_pch": 0.001313,
        "ch_gex": 2.664, "ch_gch": 0.3446, "ch_pex": 0.01877, "ch_pch": 0.01618,
    }
    # 실사용: 매수 완벽한 카오스 오브 ← 신성한 오브 | 매도 완벽한 엑잘티드 오브 ← 완벽한 카오스 오브
    BUY_META = meta("완벽한 카오스 오브", "신성한 오브")           # A=디, X=완카
    SELL_META = meta("완벽한 엑잘티드 오브", "완벽한 카오스 오브")  # B=완엑, X=완카

    def test_user_case_perfect_chaos_to_perfect_exalted_direct_pair(self):
        from engine import validate_pair
        self.assertEqual(validate_pair(self.BUY_META, self.SELL_META), [])
        # 매수 1완카 = 2.5디 (10개) / 매도 1완카 → 1.15완엑 (재고 10)
        r = evaluate([Row(1, 2.5, 10)], [Row(1.15, 1, 10)], None, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW, rates=self.RATES)
        self.assertNotEqual(r["level"], "blocked")
        self.assertEqual(r["hold_currency"], "신성한 오브")
        self.assertEqual(r["req_currency"], "완벽한 엑잘티드 오브")
        self.assertEqual(r["unit"], "디")
        # A=디, B=완엑: API 직접 페어 div ↔ 완엑(div_pex = 0.4152 디/완엑)의 역방향
        self.assertAlmostEqual(r["rate_req_in_hold"], 1 / 0.4152)
        self.assertEqual(len(r["cycles"]), 8)                         # 재고 10 // 1.15
        c1 = r["cycles"][0]
        self.assertAlmostEqual(c1["step_cost_ex"], 2.5)
        self.assertAlmostEqual(c1["step_profit_ex"], 1.15 / 0.4152 - 2.5)
        self.assertAlmostEqual(r["profit_ex"], 8 * (1.15 / 0.4152 - 2.5))
        self.assertAlmostEqual(r["profit_ex_equiv"], r["profit_ex"] * 364.6)
        # 고액 준기축이 B → gold_fees.json 연동: 받는 완카 8개×1,500 + 받는 완엑 9.2개×1,000 = 21,200골드
        #   → 1디 수익당 9,824골드(≤15만) → 기존 임계값 규칙 그대로 GO
        self.assertEqual(r["gold_mode"], "fees")
        self.assertAlmostEqual(r["gold"], 8 * 1500 + 9.2 * 1000)
        self.assertAlmostEqual(r["gold_per_div"], 21200 / r["profit_ex"])
        self.assertLessEqual(r["gold_per_div"], EngineConfig().go_gold_per_div)
        self.assertEqual(r["level"], "go")
        self.assertIn("GO", r["banner"])
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["buy_main"], "8개 × 2.5디 = 20디")
        self.assertEqual(ob["sell_main"], "8개 → 9.2완엑")
        self.assertEqual(ob["sell_sub"], "1개당 1.15완엑")

    def test_long_name_noise_not_truncated_and_ocr_match(self):
        import ocr_bridge
        from engine import canonical_currency, currency_unit, strip_currency_quantity_suffix
        # '완벽한 엑잘티드 오브 2' → '완벽한 엑잘티드 오브' (기본 '엑잘티드 오브'로 절대 안 잘림)
        self.assertEqual(canonical_currency("완벽한 엑잘티드 오브 2"), "완벽한 엑잘티드 오브")
        self.assertEqual(canonical_currency("상위 카오스 오브 3"), "상위 카오스 오브")
        self.assertEqual(strip_currency_quantity_suffix("완벽한 엑잘티드 오브 2"), "완벽한 엑잘티드 오브")
        self.assertIsNone(strip_currency_quantity_suffix("완벽한 엑잘티드 오브"))
        self.assertIsNone(strip_currency_quantity_suffix("완벽한 엑잘티드 오브 파편"))
        self.assertEqual(currency_unit("완벽한 엑잘티드 오브"), "완엑")
        self.assertEqual(currency_unit("상위 엑잘티드 오브"), "상엑")
        self.assertEqual(currency_unit("상위 카오스 오브"), "상카")
        self.assertEqual(currency_unit("완벽한 카오스 오브"), "완카")
        for raw, canon in (("완벽한 엑잘티드 오브 2", "완벽한 엑잘티드 오브"),
                           ("상위 카오스 오브 3", "상위 카오스 오브"),
                           ("완벽한 카오스 오브 1", "완벽한 카오스 오브"),
                           ("상위 엑잘티드 오브 5", "상위 엑잘티드 오브")):
            m = ocr_bridge.match_name(raw)
            self.assertEqual((m.matched, m.kind, m.canonical), (True, "currency", canon), raw)
        # 잘린 긴 이름도 유일 접두어면 자기 화폐로 복원(기본 화폐로 뭉개지 않음)
        self.assertEqual(ocr_bridge.match_name("완벽한 엑잘티드").canonical, "완벽한 엑잘티드 오브")
        self.assertEqual(ocr_bridge.match_name("상위 엑잘티드").canonical, "상위 엑잘티드 오브")

    def test_direct_pair_missing_no_cross_inference_warn(self):
        from engine import resolve_rate
        legacy_only = {"div_ex": 364.6, "div_chaos": 23.22, "chaos_ex": 16.6}
        # 디↔완엑 직접 쌍이 없으면 디↔엑·디↔카로 억지 추론하지 않고 None
        self.assertIsNone(resolve_rate("신성한 오브", "완벽한 엑잘티드 오브", legacy_only))
        self.assertIsNone(resolve_rate("완벽한 엑잘티드 오브", "신성한 오브", legacy_only))
        rates_no_pex = {k: v for k, v in self.RATES.items() if k != "div_pex"}
        r = evaluate([Row(1, 2.5, 10)], [Row(1.15, 1, 10)], None, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW, rates=rates_no_pex)
        self.assertEqual(r["level"], "warn")
        self.assertIn("환율 조회 실패", r["banner"])
        self.assertIsNone(r["rate_req_in_hold"])
        self.assertEqual(r["cycles"], [])
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "hold")
        self.assertIn("환율 조회 실패", ob["notice"])
        # 0·음수 환율도 사용하지 않는다
        self.assertIsNone(resolve_rate("신성한 오브", "완벽한 엑잘티드 오브", {"div_pex": 0}))

    def test_parse_currency_rates_direct_pairs_and_zero_volume_skipped(self):
        import ocr_bridge
        d, e, c = ocr_bridge.DIVINE_ID, ocr_bridge.EXALT_ID, ocr_bridge.CHAOS_ID
        gex, gch = ocr_bridge.GREATER_EXALT_ID, ocr_bridge.GREATER_CHAOS_ID
        pex, pch = ocr_bridge.PERFECT_EXALT_ID, ocr_bridge.PERFECT_CHAOS_ID
        lg = ocr_bridge.LEAGUE
        data = {"markets": [
            {"league": lg, "market_pair": [d, e], "volume_traded": {d: 19430, e: 7084220}},
            {"league": lg, "market_pair": [c, d], "volume_traded": {c: 11001997, d: 473868}},
            {"league": lg, "market_pair": [c, e], "volume_traded": {c: 122144, e: 2027201}},
            {"league": lg, "market_pair": [d, pex], "volume_traded": {d: 28978, pex: 12031}},
            {"league": lg, "market_pair": [d, pch], "volume_traded": {d: 25323, pch: 9131}},
            {"league": lg, "market_pair": [c, pex], "volume_traded": {c: 625168, pex: 11735}},
            {"league": lg, "market_pair": [e, pex], "volume_traded": {e: 224695, pex: 329}},
            {"league": lg, "market_pair": [gex, pex], "volume_traded": {gex: 0, pex: 0}},   # 거래량 0 → 제외
            {"league": "Standard", "market_pair": [d, pex], "volume_traded": {d: 1, pex: 99999}},
        ]}
        parsed = ocr_bridge.parse_currency_rates(data)
        # 기존 3쌍은 반올림 자리 그대로
        self.assertEqual(parsed["div_ex"], 364.6)
        self.assertEqual(parsed["div_chaos"], 23.22)
        self.assertEqual(parsed["chaos_ex"], 16.6)
        # 신규 직접 쌍: volume_traded 비율 그대로 (작은 환율도 유효숫자 보존)
        self.assertAlmostEqual(parsed["div_pex"], 0.4152, places=4)
        self.assertAlmostEqual(parsed["div_pch"], 0.3606, places=4)
        self.assertAlmostEqual(parsed["ch_pex"], 0.01877, places=5)
        self.assertAlmostEqual(parsed["ex_pex"], 0.001464, places=6)
        self.assertNotIn("div_gex", parsed)          # 시장에 없는 쌍은 교차 추론해서 만들지 않는다
        self.assertFalse(any(k.endswith("_gex") or k.endswith("_gch") for k in parsed))
        # rate_for_pair: 직접 쌍 자동 환율 · 수동 1디=엑은 div↔ex만 override
        rate, src = ocr_bridge.rate_for_pair("신성한 오브", "완벽한 엑잘티드 오브", parsed, 350)
        self.assertEqual(src, "자동 환율")
        self.assertAlmostEqual(rate, 1 / 0.4152, places=6)
        self.assertEqual(ocr_bridge.rate_for_pair("신성한 오브", "완벽한 엑잘티드 오브", {"div_ex": 364.6}),
                         (None, "환율 없음: 1 완벽한 엑잘티드 오브 → 신성한 오브"))

    def test_exalt_hold_premium_request_fee_gold_go(self):
        # A=엑, B=완엑: gold_fees.json — 받는 item 100개×1,000 + 받는 완엑 50개×1,000 = 150,000골드
        buy = meta("신비한 합금", "엑잘티드 오브")
        sell = meta("완벽한 엑잘티드 오브", "신비한 합금")
        r = evaluate([Row(1, 330, 100)], [Row(1, 2, 50)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=self.RATES)
        self.assertAlmostEqual(r["rate_req_in_hold"], 1 / 0.001464)   # 1완엑 = 683엑 (ex↔완엑)
        self.assertEqual(r["unit"], "엑")
        self.assertGreater(r["profit_ex_equiv"], EngineConfig().go_profit_ex)
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 100 * 1000 + 50 * 1000)
        self.assertAlmostEqual(r["gold_per_div"], 150000 / (r["profit_ex"] / 364.6))
        self.assertLessEqual(r["gold_per_div"], EngineConfig().go_gold_per_div)
        self.assertEqual(r["level"], "go")
        self.assertIn("GO", r["banner"])

    def test_roundtrip_premium_currency_rate_one_fee_gold(self):
        # A=B=완엑 왕복: 환율 1.0 · 받는 쪽 수수료 = item 70개×1,000 + 완엑 91개×1,000 = 161,000골드
        buy = meta("신비한 합금", "완벽한 엑잘티드 오브")
        sell = meta("완벽한 엑잘티드 오브", "신비한 합금")
        rates = {"div_ex": 364.6, "ex_pex": 0.001464, "div_pex": 0.4152}  # 1D 환산용 직접 쌍 포함
        r = evaluate([Row(10, 11, 100)], [Row(13, 10, 100)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=rates)
        self.assertEqual(r["rate_req_in_hold"], 1.0)
        self.assertTrue(r["round_trip"])
        self.assertEqual(r["unit"], "완엑")
        self.assertEqual(len(r["cycles"]), 7)                  # 100 // 13
        self.assertAlmostEqual(r["profit_ex"], 14.0)          # 7바퀴 × 2완엑
        self.assertAlmostEqual(r["profit_ex_equiv"], 14.0 / 0.001464, places=0)
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 70 * 1000 + 91 * 1000)
        self.assertAlmostEqual(r["gold_per_div"], 161000 / (14.0 / 0.4152))
        self.assertLessEqual(r["gold_per_div"], EngineConfig().go_gold_per_div)
        self.assertEqual(r["level"], "go")

    def test_buy_decimal_restore_still_warns_with_premium_sell_currency(self):
        # 매수 1:244(실제 1:2.44) + 매도 1개당 1.15완엑(A=디, B=완엑) → 복원 후에도 GO 없이 WARN
        r = evaluate([Row(1, 244, 5)], [Row(1.15, 1, 5)], None, EngineConfig(),
                     self.BUY_META, self.SELL_META, now=NOW, rates=self.RATES)
        self.assertEqual(r["level"], "warn")
        self.assertIn("OCR 보정", r["banner"])
        self.assertNotIn("GO", r["banner"])
        self.assertEqual(len(r["repaired_rows"]), 1)
        self.assertEqual(r["repaired_rows"][0].ratio_text, "1:2.44")
        self.assertIn("매수 1:244 → 1:2.44 소수점 복원", r["reason"])
        # 주문 박스는 복원된 2.44디 기준으로 계산되고, GO 없이 WARN에서 멈춘다
        self.assertEqual(r["level"], "warn")
        ob = format_order_box(r)
        self.assertEqual(ob["kind"], "action")
        self.assertEqual(ob["buy_main"], "4개 × 2.44디 = 9.76디")
        self.assertEqual(ob["sell_sub"], "1개당 1.15완엑")


class TestBuySellHotkeyDefaults(unittest.TestCase):
    """F2 매수 고정 / F3 매도 비교 단축키 기본값·VK 코드."""

    def test_default_hotkeys_f2_buy_f3_sell(self):
        from overlay import DEFAULT_SETTINGS
        self.assertEqual(DEFAULT_SETTINGS["hotkey"], "f2")
        self.assertEqual(DEFAULT_SETTINGS["sell_hotkey"], "f3")
        self.assertEqual(DEFAULT_SETTINGS["toggle_hotkey"], "f6")

    def test_win_hotkey_parse_vk_codes(self):
        from overlay import parse_win_hotkey
        MOD_ALT, MOD_NOREPEAT = 0x0001, 0x4000
        self.assertEqual(parse_win_hotkey("f2"), (MOD_NOREPEAT, 0x71))
        self.assertEqual(parse_win_hotkey("f3"), (MOD_NOREPEAT, 0x72))   # VK_F3
        self.assertEqual(parse_win_hotkey("F3"), (MOD_NOREPEAT, 0x72))
        self.assertEqual(parse_win_hotkey("alt+1"), (MOD_NOREPEAT | MOD_ALT, 0x31))
        self.assertEqual(parse_win_hotkey("alt+2"), (MOD_NOREPEAT | MOD_ALT, 0x32))
        self.assertEqual(parse_win_hotkey("alt+3"), (MOD_NOREPEAT | MOD_ALT, 0x33))
        self.assertEqual(parse_win_hotkey(" Alt + 1 "), (MOD_NOREPEAT | MOD_ALT, 0x31))
        self.assertIsNone(parse_win_hotkey(""))
        self.assertIsNone(parse_win_hotkey("f13"))

    def test_old_settings_migrates_alt1_to_f2_and_adds_f3(self):
        import json, os, tempfile
        from overlay import load_settings
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "settings.json")
            # 구버전: sell_hotkey 없음 + hotkey 옛 기본값 alt+1 → F2 매수 / F3 매도로 이전
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "alt+1", "toggle_hotkey": "f6", "window_x": 77}, f)
            s = load_settings(sp)
            self.assertEqual((s["hotkey"], s["sell_hotkey"]), ("f2", "f3"))
            self.assertEqual(s["window_x"], 77)
            # 매수 키가 alt+1 에서 F2 로 비운 뒤에는 인박스 담기 키가 Alt+1 / Alt+2 / Alt+3 로 채워진다
            self.assertEqual((s["inbox_add_hotkey"], s["inbox_upload_hotkey"], s["inbox_clear_hotkey"]),
                             ("alt+1", "alt+2", "alt+3"))
            # 직접 바꾼 매수 키는 보존하고 F3만 추가
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "ctrl+m"}, f)
            s2 = load_settings(sp)
            self.assertEqual((s2["hotkey"], s2["sell_hotkey"]), ("ctrl+m", "f3"))
            # 이미 sell_hotkey가 있으면 그대로
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f4"}, f)
            s3 = load_settings(sp)
            self.assertEqual((s3["hotkey"], s3["sell_hotkey"]), ("f2", "f4"))


class TestGoldFees(unittest.TestCase):
    """poe2/dicts/gold_fees.json 연동 — 받는 1개당 고정 골드 + 1만골드당 수익 표시.

    검산 기준(승권 님 2026-12-30 01:4x 실전 스샷): 매수 퀴폴라틀의 명제 ← 신성한 오브,
    매도 카오스 오브 ← 퀴폴라틀의 명제 · 1D=16.53카 · 1D=373.9엑.
      퀴폴라틀의 명제 fee=1,500 · 카오스 오브 fee=160 · 신성한 오브 fee=800.
    """

    RATES = {"div_ex": 373.9, "div_chaos": 16.53, "chaos_ex": 24.32}
    BUY = meta("퀴폴라틀의 명제", "신성한 오브")
    SELL = meta("카오스 오브", "퀴폴라틀의 명제")

    def test_gold_fees_file_and_lookup_by_ko_en_id(self):
        import gold_fees
        self.assertTrue(gold_fees.GOLD_FEES_PATH.is_file())
        data = gold_fees.load_gold_fees()
        self.assertIsInstance(data, dict)
        for section in ("by_id", "by_en", "by_ko"):
            self.assertIsInstance(data[section], dict)
        self.assertEqual(gold_fees.gold_fee("퀴폴라틀의 명제"), 1500)          # by_ko
        self.assertEqual(gold_fees.gold_fee("Quipolatl's Thesis"), 1500)      # by_en
        self.assertEqual(gold_fees.gold_fee("CurrencyModValues"), 800)        # by_id
        self.assertEqual(gold_fees.gold_fee("  신성한  오브 "), 800)            # 공백 정규화
        self.assertEqual(gold_fees.gold_fee("이름 없음", item_id="CurrencyRitualBossFragment"), 1500)
        self.assertIsNone(gold_fees.gold_fee("사전에 없는 품목"))
        self.assertIsNone(gold_fees.gold_fee("퀴폴라틀의 명제", fees={}))          # 빈 표 = 연동 끔

    def test_quipolatl_one_cycle_gold_29660_and_per_10k_gold(self):
        # 1개 ← 10D → 176카: 1,500 + 28,160 = 29,660골드
        r = evaluate([Row(1, 10, 1)], [Row(176, 1, 176)], None, EngineConfig(),
                     self.BUY, self.SELL, now=NOW, rates=self.RATES)
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold_fee_item"], 1500)
        self.assertEqual(r["gold_fee_sell"], 160)
        self.assertEqual(r["best"]["cycle"], 1)
        self.assertEqual(r["gold"], 1500 + 176 * 160)
        self.assertEqual(r["gold"], 29660)
        self.assertAlmostEqual(r["profit_per_10k_gold"], 0.218, places=3)
        self.assertAlmostEqual(r["profit_per_10k_gold_chaos"], 0.218 * 16.53, places=2)
        self.assertEqual(r["level"], "go")
        self.assertEqual(format_gold_text(r), "환전 골드 29,660 · 1만골드당 +0.22D (+3.6카)")

    def test_quipolatl_seven_cycle_screenshot_fee_gold_go(self):
        # 스샷 재현: 매수 7개×10D / 매도 176(1)·175(3)·174(1)·173(1)·172(1) = 1,220카 · 7바퀴
        buy = [Row(1, 10, 7)]
        sell = [Row(176, 1, 176), Row(175, 1, 525), Row(174, 1, 174),
                Row(173, 1, 173), Row(172, 1, 172)]
        r = evaluate(buy, sell, None, EngineConfig(), self.BUY, self.SELL, now=NOW, rates=self.RATES)
        self.assertEqual(len(r["cycles"]), 7)
        self.assertEqual(r["gold"], 7 * 1500 + 1220 * 160)
        self.assertEqual(r["gold"], 205700)
        self.assertAlmostEqual(r["profit_ex"], 1220 / 16.53 - 70, places=3)
        self.assertAlmostEqual(r["gold_per_div"], 205700 / r["profit_ex"], places=1)
        # 기존 임계값(1디 수익당 15만골드 이하 ─ 5.4만)을 충족 → GO, '미추정 — GO 판정 보류' 해소
        self.assertEqual(r["level"], "go")
        self.assertEqual(r["banner"], "GO · 7바퀴 (7개 사기)")
        self.assertIsNone(r["reason"])
        self.assertEqual(format_gold_text(r), "환전 골드 205,700 · 1만골드당 +0.18D (+3.1카)")

    def test_english_item_name_lookup_in_evaluate(self):
        buy = meta("Quipolatl's Thesis", "신성한 오브")
        sell = meta("카오스 오브", "Quipolatl's Thesis")
        r = evaluate([Row(1, 10, 1)], [Row(176, 1, 176)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=self.RATES)
        self.assertEqual(r["gold_mode"], "fees")
        self.assertEqual(r["gold"], 29660)

    def test_missing_fee_table_falls_back_to_legacy_behavior(self):
        import gold_fees
        self.assertIsNone(gold_fees.load_gold_fees("/nonexistent/gold_fees.json"))
        # 빈 표(파일 없음과 같은 fallback) → 예전 규칙: 디 보유 교차 거래는 미추정
        r = evaluate([Row(1, 10, 1)], [Row(176, 1, 176)], None, EngineConfig(),
                     self.BUY, self.SELL, now=NOW, rates=self.RATES, gold_fees={})
        self.assertEqual(r["gold_mode"], "unknown")
        self.assertIsNone(r["gold"])
        self.assertEqual(r["level"], "warn")
        self.assertIn("환전 골드 미추정", r["reason"])
        self.assertEqual(format_gold_text(r), "환전 골드 — (미추정)")
        # 엑잘 보유는 예전 엑잘×120 근사로 폴백 (기존과 동일)
        r2 = evaluate([Row(1, 18, 100)], [Row(1, 11, 10)], 350, EngineConfig(),
                      GOOD_BUY, GOOD_SELL, now=NOW, gold_fees={})
        self.assertEqual(r2["gold_mode"], "exalted")
        self.assertEqual(r2["cycles"][0]["gold"], 198 * 120)

    def test_unregistered_item_falls_back_to_unknown_gold(self):
        buy = meta("사전에 없는 품목", "신성한 오브")
        sell = meta("카오스 오브", "사전에 없는 품목")
        r = evaluate([Row(1, 10, 1)], [Row(176, 1, 176)], None, EngineConfig(),
                     buy, sell, now=NOW, rates=self.RATES)
        self.assertEqual(r["gold_mode"], "unknown")
        self.assertIsNone(r["gold"])
        self.assertIsNone(r["gold_per_div"])
        self.assertEqual(r["level"], "warn")
        self.assertIn("환전 골드 미추정", r["reason"])
        self.assertNotIn("GO", r["banner"])
        self.assertEqual(format_gold_text(r), "환전 골드 — (미추정)")

    def test_format_gold_text_legacy_and_fee_variants(self):
        self.assertEqual(format_gold_text(None), "환전 골드 — (미추정)")
        self.assertEqual(format_gold_text({"gold": None}), "환전 골드 — (미추정)")
        self.assertEqual(format_gold_text({"gold": 0, "gold_mode": "none", "round_trip": True}),
                         "골드 0 (환전 0)")
        self.assertEqual(format_gold_text({"gold": 24760, "gold_mode": "exalted",
                                           "gold_per_div": 57000.0}),
                         "골드 24,760 (1디≈5.7만)")
        # 1D=카 환율이 없으면 카오스 괄호는 생략 (D만 표시)
        self.assertEqual(format_gold_text({"gold": 29660, "gold_mode": "fees",
                                           "profit_per_10k_gold": 0.218}),
                         "환전 골드 29,660 · 1만골드당 +0.22D")


class TestSidebarBigFontUI(unittest.TestCase):
    """왼쪽 세로형 · 큰 글씨 UI — 비율 기본 폭 · 높이 상한 · 글자 크기 단계 · 골드 강조 박스 · 설정 이전."""

    def test_default_width_never_covers_currency_exchange_window(self):
        from overlay import default_window_width, MIN_WINDOW_W, MAX_WINDOW_W, DEFAULT_WIDTH_FALLBACK
        # 화폐 교환 창 왼쪽 테두리는 화면 폭의 ~14.16% → 기본 폭은 13.8%
        self.assertEqual(default_window_width(1920), 265)
        self.assertEqual(default_window_width(2560), 353)
        self.assertLess(default_window_width(1920), 1920 * 0.1416)
        self.assertLess(default_window_width(2560), 2560 * 0.1416)
        self.assertEqual(default_window_width(1024), MIN_WINDOW_W)   # 좁은 화면은 최소 250
        self.assertEqual(default_window_width(3840), MAX_WINDOW_W)   # 큰 화면은 최대 400
        self.assertEqual(default_window_width(None), DEFAULT_WIDTH_FALLBACK)

    def test_max_panel_height_above_life_orb(self):
        from overlay import max_panel_height
        self.assertEqual(max_panel_height(1080), 778)     # 0.72 * 1080
        self.assertEqual(max_panel_height(1440), 1037)
        self.assertLessEqual(max_panel_height(1080), 1080 * 0.75)   # 생명력 구슬 상단(~75%) 위
        self.assertGreaterEqual(max_panel_height(300), 320)          # 아주 작은 화면 최소값

    def test_font_sizes_are_bigger_than_old_defaults(self):
        from overlay import font_sizes
        fs = font_sizes(10)
        self.assertEqual(fs["title"], 15)   # 판정 헤더 — 예전 13 → 15 bold
        self.assertEqual(fs["profit"], 12)  # 수익 요약 — 별도 12 bold 줄
        self.assertEqual(fs["action"], 13)  # 액션 박스 — 예전 12 → 13 bold
        self.assertEqual(fs["gold"], 12)
        self.assertEqual(fs["gold_sub"], 11)
        self.assertEqual(fs["body"], 11)    # 상세줄 — 예전 9~10 → 11
        self.assertEqual(fs["small"], 10)   # 보조 — 예전 9 → 10
        self.assertEqual(fs["button"], 11)
        self.assertEqual(font_sizes("x")["title"], 15)   # 이상값은 기본 10pt로 폴백

    def test_gold_box_fees_variant_matches_screenshot(self):
        from overlay import format_gold_box, _format_rate_compare
        # 승권 님 2026-12-30 02시 스샷: 퀴폴라틀의 명제 6바퀴 · 1,047카 · 1D=16.66카
        #   → 환전 골드 176,520 · 1만골드당 +0.16D (+2.7카) · 1회 +0.564디 / 총 6회 +2.85디
        buy = meta("퀴폴라틀의 명제", "신성한 오브")
        sell = meta("카오스 오브", "퀴폴라틀의 명제")
        r = evaluate([Row(1, 10, 6)],
                     [Row(176, 1, 176), Row(175, 1, 525), Row(174, 1, 174), Row(172, 1, 172)],
                     None, EngineConfig(), buy, sell, now=NOW,
                     rates={"div_ex": 381.5, "div_chaos": 16.66, "chaos_ex": 25.04})
        self.assertEqual(r["banner"], "GO · 6바퀴 (6개 사기)")
        self.assertEqual(format_gold_box(r),
                         {"kind": "fees", "head": "골드  176,520",
                          "subs": ["1만골드당  +0.16D (+2.7카)"]})
        # 환율 비교 줄은 좁은 폭(1080p 265px)용 두 줄 단축 표기
        self.assertEqual(_format_rate_compare(r),
                         "환율 시장 16.66 → 1회 17.60카\n총 6회 17.45카 (+0.79카)")
        for line_part in _format_rate_compare(r).split("\n"):
            self.assertLessEqual(len(line_part), 24)

    def test_gold_box_other_variants(self):
        from overlay import format_gold_box
        self.assertIsNone(format_gold_box(None))
        self.assertEqual(format_gold_box({"gold": None}),
                         {"kind": "unknown", "head": "골드  — (미추정)", "subs": []})
        self.assertEqual(format_gold_box({"gold": 29660, "gold_mode": "fees",
                                          "profit_per_10k_gold": 0.218}),
                         {"kind": "fees", "head": "골드  29,660", "subs": ["1만골드당  +0.22D"]})
        self.assertEqual(format_gold_box({"gold": 24760, "gold_mode": "exalted",
                                          "gold_per_div": 57000.0}),
                         {"kind": "legacy", "head": "골드  24,760", "subs": ["1디≈5.7만"]})
        self.assertEqual(format_gold_box({"gold": 0, "gold_mode": "none", "round_trip": True}),
                         {"kind": "legacy", "head": "골드  0", "subs": ["환전 0"]})

    def test_settings_migrate_old_default_width_to_ratio(self):
        import json, os, tempfile
        from overlay import load_settings, save_settings, DEFAULT_SETTINGS, UI_LAYOUT
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "settings.json")
            # 구버전 기본값(폭 450 · 위치 20,20) → 비율 자동 폭(0) · 왼쪽 도킹(x=0)으로 1회 이전
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f3",
                           "window_x": 20, "window_y": 20, "window_w": 450}, f)
            s = load_settings(sp)
            self.assertEqual(s["window_w"], 0)
            self.assertEqual(s["window_x"], 0)
            self.assertEqual(s["ui_layout"], UI_LAYOUT)
            # 사용자가 직접 바꾼 폭·위치는 그대로 존중
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"window_x": 40, "window_y": 5, "window_w": 310}, f)
            s2 = load_settings(sp)
            self.assertEqual((s2["window_w"], s2["window_x"], s2["window_y"]), (310, 40, 5))
            self.assertEqual(s2["ui_layout"], UI_LAYOUT)
            # 이미 새 레이아웃으로 저장된 설정은 다시 이전하지 않는다
            save_settings(s2, sp)
            s2["window_w"] = 280
            save_settings(s2, sp)
            self.assertEqual(load_settings(sp)["window_w"], 280)
        self.assertEqual(DEFAULT_SETTINGS["window_w"], 0)
        self.assertEqual(DEFAULT_SETTINGS["window_x"], 0)

    def test_layout_regression_big_font_sidebar_widgets(self):
        import inspect
        import overlay
        src = inspect.getsource(overlay.main)
        for needle in ('scroll = tk.Canvas(root', 'content_id = scroll.create_window',
                       'gold_box = tk.Frame(content', 'def render_gold_box(',
                       'def fit_window(', 'max_panel_height(screen_h)',
                       'default_window_width(screen_w)', 'font_sizes(_base)',
                       'root.bind("<MouseWheel>", on_wheel)', 'def apply_title('):
            self.assertIn(needle, src)


class TestPoe2FocusAutoHide(unittest.TestCase):
    """PoE2 포커스 자동 숨김 · F1 재표시 시 자동 숨김 타이머 리셋 (Tk 없는 순수 로직)."""

    def test_is_poe2_foreground_title(self):
        from overlay import is_poe2_foreground_title
        self.assertTrue(is_poe2_foreground_title("Path of Exile 2"))
        self.assertTrue(is_poe2_foreground_title("PATH OF EXILE 2 (KR)"))
        self.assertTrue(is_poe2_foreground_title("패스 오브 엑자일 2"))
        # 다른 프로그램·빈 문자열·1편은 False
        self.assertFalse(is_poe2_foreground_title(""))
        self.assertFalse(is_poe2_foreground_title("   "))
        self.assertFalse(is_poe2_foreground_title(None))
        self.assertFalse(is_poe2_foreground_title("Path of Exile"))
        self.assertFalse(is_poe2_foreground_title("C:\\Windows\\explorer.exe"))
        self.assertFalse(is_poe2_foreground_title("카카오톡"))
        # 브라우저 탭 제목에 우연히 'Path of Exile 2'가 있어도 브라우저면 False
        self.assertFalse(is_poe2_foreground_title("Path of Exile 2 Wiki - Google Chrome"))
        self.assertFalse(is_poe2_foreground_title("Path of Exile 2 거래소 - Microsoft\u200b Edge"))
        self.assertFalse(is_poe2_foreground_title("Path of Exile 2 — Mozilla Firefox"))

    def test_is_allowed_overlay_foreground(self):
        from overlay import is_allowed_overlay_foreground, is_overlay_own_title
        self.assertTrue(is_overlay_own_title("환차익 오버레이 v3"))
        self.assertTrue(is_overlay_own_title("환차익 오버레이 v3 설정"))
        self.assertFalse(is_overlay_own_title("Path of Exile 2"))
        # 오버레이 자신·설정창(같은 PID)은 제목이 뭐든 허용
        self.assertTrue(is_allowed_overlay_foreground("아무 제목", foreground_pid=1234, own_pid=1234))
        self.assertTrue(is_allowed_overlay_foreground("Path of Exile 2", foreground_pid=99, own_pid=1234))
        self.assertTrue(is_allowed_overlay_foreground("환차익 오버레이 v3 설정", foreground_pid=99, own_pid=1234))
        self.assertFalse(is_allowed_overlay_foreground("Chrome", foreground_pid=99, own_pid=1234))
        self.assertFalse(is_allowed_overlay_foreground("", foreground_pid=None, own_pid=1234))

    def test_should_show_overlay_pure_matrix(self):
        from overlay import should_show_overlay
        # 기본: PoE2 포커스 + 여유 있음 → 표시
        self.assertTrue(should_show_overlay(only_show_in_poe2=True, focus_allowed=True,
                                            hide_deadline=160.0, now=100.0, auto_hide_sec=60))
        # Alt+Tab: 포커스 이탈 → 숨김
        self.assertFalse(should_show_overlay(only_show_in_poe2=True, focus_allowed=False,
                                             hide_deadline=160.0, now=100.0, auto_hide_sec=60))
        # 설정을 끄면(only_show_in_poe2=False) 다른 창이어도 표시
        self.assertTrue(should_show_overlay(only_show_in_poe2=False, focus_allowed=False,
                                            hide_deadline=160.0, now=100.0, auto_hide_sec=60))
        # 사용자 수동 숨김(F1) → 포커스가 돌아와도 숨김
        self.assertFalse(should_show_overlay(focus_allowed=True, user_hidden=True,
                                             hide_deadline=160.0, now=100.0, auto_hide_sec=60))
        # 시간 만료 숨김 → 숨김
        self.assertFalse(should_show_overlay(focus_allowed=True, auto_hidden_by_time=True,
                                             hide_deadline=160.0, now=100.0, auto_hide_sec=60))
        # 마감 경과 → 숨김, 마감 전이면 표시
        self.assertFalse(should_show_overlay(focus_allowed=True, hide_deadline=160.0, now=160.0,
                                             auto_hide_sec=60))
        self.assertTrue(should_show_overlay(focus_allowed=True, hide_deadline=160.0, now=159.9,
                                            auto_hide_sec=60))
        # auto_hide_sec=0이면 시간으로 안 숨음
        self.assertTrue(should_show_overlay(focus_allowed=True, hide_deadline=160.0, now=999.0,
                                            auto_hide_sec=0))
        # F8 편집 모드는 항상 표시
        self.assertTrue(should_show_overlay(focus_allowed=False, edit=True, user_hidden=True,
                                            auto_hidden_by_time=True, hide_deadline=1.0, now=999.0,
                                            auto_hide_sec=60))

    def test_alt_tab_hides_and_poe2_return_reshows(self):
        from overlay import OverlayVisibility
        v = OverlayVisibility(only_show_in_poe2=True, auto_hide_sec=60)
        self.assertTrue(v.evaluate(0.0, focus_allowed=True))
        # Alt+Tab → 자동 숨김
        self.assertFalse(v.evaluate(1.0, focus_allowed=False))
        self.assertTrue(v.auto_hidden_by_focus)
        self.assertFalse(v.user_hidden or v.auto_hidden_by_time)
        # PoE2 복귀 → 자동 재표시 (포커스 숨김 플래그 해제)
        self.assertTrue(v.evaluate(2.0, focus_allowed=True))
        self.assertFalse(v.auto_hidden_by_focus)
        # 다른 창에서 F1을 눌러도(수동 숨김 아님) 뜨지 않고, 돌아오면 다시 뜬다
        self.assertFalse(v.evaluate(3.0, focus_allowed=False))
        self.assertFalse(v.on_toggle(4.0, focus_allowed=False))
        self.assertFalse(v.user_hidden)
        self.assertTrue(v.evaluate(5.0, focus_allowed=True))

    def test_f1_manual_hide_stays_hidden_after_return_to_poe2(self):
        from overlay import OverlayVisibility
        v = OverlayVisibility(only_show_in_poe2=True, auto_hide_sec=60)
        self.assertTrue(v.evaluate(0.0, focus_allowed=True))
        self.assertFalse(v.on_toggle(10.0, focus_allowed=True))   # F1: 직접 숨김
        self.assertTrue(v.user_hidden)
        # PoE2에 그대로 있어도, 다른 창 갔다 돌아와도 저절로 안 뜸
        self.assertFalse(v.evaluate(11.0, focus_allowed=True))
        self.assertFalse(v.evaluate(12.0, focus_allowed=False))
        self.assertFalse(v.evaluate(13.0, focus_allowed=True))
        # 다시 F1 → 표시 + 타이머 리셋
        self.assertTrue(v.on_toggle(20.0, focus_allowed=True))
        self.assertFalse(v.user_hidden)
        self.assertEqual(v.hide_deadline, 80.0)

    def test_time_expired_then_f1_reshow_resets_timer_not_1sec_bug(self):
        from overlay import OverlayVisibility
        v = OverlayVisibility(only_show_in_poe2=True, auto_hide_sec=60)
        self.assertTrue(v.evaluate(100.0, focus_allowed=True))
        self.assertEqual(v.hide_deadline, 160.0)
        # 60초 만료 → 시간 숨김
        self.assertFalse(v.evaluate(160.0, focus_allowed=True))
        self.assertTrue(v.auto_hidden_by_time)
        # 2초 뒤 F1로 다시 열기 → 마감이 지금 + 60초로 완전히 새로 시작
        self.assertTrue(v.on_toggle(162.0, focus_allowed=True))
        self.assertFalse(v.auto_hidden_by_time)
        self.assertEqual(v.hide_deadline, 222.0)
        # 예전 버그(captured_at 경과로 1초 안에 또 꺼짐) 회귀 방지: 이후 1~2초 지나도 표시 유지
        for t in (163.0, 164.0, 170.0, 221.9):
            self.assertTrue(v.evaluate(t, focus_allowed=True), f"t={t}에서 재숨김(버그)")
        # 그리고 새 마감에서 정확히 숨김
        self.assertFalse(v.evaluate(222.0, focus_allowed=True))
        self.assertTrue(v.auto_hidden_by_time)

    def test_edit_mode_no_hide_and_timer_restarts_on_exit(self):
        from overlay import OverlayVisibility
        v = OverlayVisibility(only_show_in_poe2=True, auto_hide_sec=60)
        self.assertTrue(v.evaluate(0.0, focus_allowed=True))
        # F8 편집 진입 → 포커스 이탈·시간 경과에도 유지
        self.assertTrue(v.set_edit(True, 10.0, focus_allowed=False))
        self.assertTrue(v.evaluate(500.0, focus_allowed=False, edit=True))
        # 편집 종료 → 타이머 새로 시작 (지금 + 60초)
        self.assertTrue(v.set_edit(False, 510.0, focus_allowed=True))
        self.assertEqual(v.hide_deadline, 570.0)
        self.assertTrue(v.evaluate(560.0, focus_allowed=True))
        self.assertFalse(v.evaluate(570.0, focus_allowed=True))

    def test_new_capture_touch_restarts_timer_and_clears_time_hide(self):
        from overlay import OverlayVisibility
        v = OverlayVisibility(only_show_in_poe2=True, auto_hide_sec=60)
        v.evaluate(0.0, focus_allowed=True)
        self.assertFalse(v.evaluate(61.0, focus_allowed=True))
        self.assertTrue(v.auto_hidden_by_time)
        v.touch(70.0)
        self.assertFalse(v.auto_hidden_by_time)
        self.assertEqual(v.hide_deadline, 130.0)
        self.assertTrue(v.evaluate(71.0, focus_allowed=True))

    def test_only_show_in_poe2_default_and_old_settings_merge(self):
        import json, os, tempfile
        from overlay import DEFAULT_SETTINGS, load_settings
        self.assertIs(DEFAULT_SETTINGS["only_show_in_poe2"], True)
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "settings.json")
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "toggle_hotkey": "f1", "auto_hide_sec": 60}, f)
            s = load_settings(sp)
            self.assertIs(s["only_show_in_poe2"], True)   # 기존 설정 파일에도 자동 병합
            self.assertEqual(s["toggle_hotkey"], "f1")     # 사용자가 바꾼 키는 보존
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"only_show_in_poe2": False}, f)
            self.assertIs(load_settings(sp)["only_show_in_poe2"], False)

    def test_source_regressions_for_focus_poll_and_tick_age(self):
        import inspect
        import overlay
        src = inspect.getsource(overlay.main)
        # 250ms 포커스 폴링이 연결돼 있다
        self.assertIn("def focus_sync()", src)
        self.assertIn("root.after(FOCUS_POLL_MS, focus_sync)", src)
        self.assertIn("focus_sync()", src)
        # 예전 tick_age의 captured_at 경과 자동 숨김은 제거됐다 (F1 재표시 1초 버그 원인)
        self.assertNotIn("age >= ah", src)
        self.assertNotIn("if state[\"hidden\"]:\n                set_hidden(False)", src)
        # 설정창 체크박스
        self.assertIn("only_poe_var", src)
        self.assertEqual(overlay.FOCUS_POLL_MS, 250)


if __name__ == "__main__":
    unittest.main()
