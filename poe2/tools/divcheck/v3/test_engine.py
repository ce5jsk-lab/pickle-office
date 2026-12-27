"""환차익 엔진 고정 검수 케이스. 실행: python -m unittest test_engine -v

기준: 퍼센트 수수료 없음, 골드 = 매매 골드(고정) + 투입 엑잘 x 120,
정수 체결, 계단식 호가 소비, '<' 미공개 구간 제외.
"""
import unittest

from engine import (
    CaptureMeta, EngineConfig, Row, STOCK_MODE_TRADE_UNITS, evaluate,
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


if __name__ == "__main__":
    unittest.main()
