"""환차익 엔진 고정 검수 케이스. 실행: python -m unittest test_engine -v

기준: 퍼센트 수수료 없음, 골드 = 매매 골드(고정) + 투입 엑잘 x 120,
정수 체결, 계단식 호가 소비, '<' 미공개 구간 제외.
"""
import unittest

from engine import (
    CaptureMeta, EngineConfig, Row, STOCK_MODE_TRADE_UNITS, evaluate,
    resolve_rate,
)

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
        self.assertEqual(c1["gold"], 1000 + 198 * 120)     # 매매 골드 + 엑잘x120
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
        self.assertIsNone(r["gold"])                                   # 디 보유 → 환전 골드 미추정
        self.assertIsNone(r["gold_per_div"])
        self.assertEqual(r["level"], "pass")

    def test_div_to_chaos_profit_warn_gold_unknown(self):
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
        self.assertIsNone(r["gold"])
        self.assertEqual(r["level"], "warn")
        self.assertIn("환전 골드 미추정", r["reason"])

    def test_roundtrip_same_currency_rate_one_and_zero_exchange_gold(self):
        # A=카 → X → B=카 (동일 화폐 왕복): 환율 없이도 1.0, 환전 골드 0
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
        self.assertEqual(r["gold"], 0)                 # 매매 골드 0 + 환전 0
        self.assertEqual(r["gold_per_div"], 0.0)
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
        self.assertEqual(r["gold"], 0)
        self.assertEqual(r["gold_per_div"], 0.0)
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
        self.assertEqual(c1["gold"], 20 * 120)            # 엑잘 보유: 기존 공식 그대로
        self.assertAlmostEqual(r["profit_ex"], 10 * (3 * 15.3 - 20))
        self.assertAlmostEqual(r["gold_per_div"], (200 * 120) / (r["profit_ex"] / 350))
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

    def test_overlay_unit_amount_formatting(self):
        from overlay import _fmt_amount, _fmt_signed
        self.assertEqual(_fmt_amount(198), "198")
        self.assertEqual(_fmt_amount(0.05), "0.05")
        self.assertEqual(_fmt_amount(0.007142857), "0.0071")
        self.assertEqual(_fmt_amount(None), "—")
        self.assertEqual(_fmt_signed(-90), "-90")
        self.assertEqual(_fmt_signed(0.0014), "+0.0014")


if __name__ == "__main__":
    unittest.main()
