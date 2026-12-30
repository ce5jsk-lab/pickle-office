"""[낚시] (Maker sniper) 계산 검수 + [공유] 헬퍼 테스트.

실행: python -m unittest test_maker_calc -v
실전 스샷 2026-12-29 (치명적인 운명 · 승리의 운명 · 코마키의 피 약병) 숫자 그대로 검증한다.
"""
import json
import os
import re
import tempfile
import unittest

import maker_calc as mc
from engine import CaptureMeta, Row
from overlay import (
    CAPTURES_REL_PATH, DEFAULT_SETTINGS, append_capture_record, git_share_captures,
    header_title_wraplength, maker_capture_orientation, maker_item_name, parse_budgets,
    rollback_capture_record,
)

# ---------------------------------------------------------------------------
# 2026-12-29 실전 스샷 데이터 (팝업 비율 행 = left:right, 재고)
# ---------------------------------------------------------------------------
FATAL_FATE_DIV = [(1, 5, 141), (1, 5.5, 12), (1, 7, 35)]          # 신성한 오브 ← 치명적인 운명
FATAL_FATE_CH = [(5, 1, 3530), (4, 1, 3776)]                       # 카오스 오브 ← 치명적인 운명
FATAL_FATE_RATE = 17.16

VICTORY_FATE_DIV = [(1, 4.5, 2), (1, 5, 84)]                       # 신성한 오브 ← 승리의 운명
VICTORY_FATE_CH = [(5, 1, 3915)]                                   # 카오스 오브 ← 승리의 운명
VICTORY_FATE_RATE = 17.47

KOMAKI_DIV = [(1, 1.10, 10), (1, 1.20, 252), (1, 1.25, 348)]       # 신성한 오브 ← 코마키의 피 약병
KOMAKI_CH = [(17.67, 1, 53), (17, 1, 17), (16, 1, 14384)]          # 카오스 오브 ← 코마키의 피 약병
KOMAKI_RATE = 17.35


class TestRealScreenshots(unittest.TestCase):
    """실전 스샷 3건 — 숫자·문구까지 고정."""

    def test_fatal_fate_front_5d_10d_and_banner(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE)
        self.assertTrue(a["ok"])
        self.assertEqual(a["level"], "ok")
        # CH 콘크리트 벽 = 5:1 (3,530개)
        self.assertAlmostEqual(a["ch"]["wall_ch_per_item"], 5.0)
        self.assertEqual(a["ch"]["wall_stock"], 3530)
        self.assertFalse(a["ch"]["fallback"])
        # DIV primary 벽 = 1:5 (141개), secondary = 1:5.5 (12개)
        self.assertEqual(a["walls"][0]["wall_ratio"], "1:5")
        self.assertEqual(a["walls"][0]["wall_stock"], 141)
        self.assertEqual(a["walls"][1]["wall_ratio"], "1:5.5")
        self.assertEqual(a["walls"][1]["wall_stock"], 12)

        o5 = a["primary_by_budget"][5]
        self.assertEqual((o5["items"], o5["div_cost"]), (24, 5))
        self.assertEqual(o5["ratio_label"], "4.80:1")
        self.assertFalse(o5["tie_wall"])
        self.assertAlmostEqual(o5["chaos_per_item"], 3.575, places=4)
        self.assertAlmostEqual(o5["sell_ch_per_item"], 5.0)
        self.assertAlmostEqual(o5["profit_chaos"], 34.2, places=4)
        self.assertAlmostEqual(o5["profit_div"], 1.993, places=2)
        self.assertAlmostEqual(o5["roi_pct"], 39.86, places=1)

        o10 = a["primary_by_budget"][10]
        self.assertEqual((o10["items"], o10["div_cost"]), (49, 10))
        self.assertEqual(o10["ratio_label"], "4.90:1")
        self.assertAlmostEqual(o10["profit_div"], 4.277, places=2)
        self.assertAlmostEqual(o10["roi_pct"], 42.77, places=1)

        o20 = a["primary_by_budget"][20]
        self.assertEqual((o20["items"], o20["div_cost"]), (99, 20))
        self.assertEqual(o20["ratio_label"], "4.95:1")

        # 다음 벽 1:5.5 5D → 27←5D (5.40:1, +57.3% / +2.87D)
        sec5 = a["walls"][1]["by_budget"][5]
        self.assertEqual(sec5["items"], 27)
        self.assertEqual(sec5["ratio_label"], "5.40:1")
        self.assertAlmostEqual(sec5["roi_pct"], 57.34, places=1)
        self.assertAlmostEqual(sec5["profit_div"], 2.867, places=2)

        lines = a["banner_lines"]
        self.assertEqual(lines[0], "CH 확정: 5.0카 (벽 3,530개) | 1D=17.16카")
        self.assertEqual(lines[1], "5D: 24←5D (4.80:1, +39.9% / +1.99D)")
        self.assertEqual(lines[2], "10D: 49←10D (4.90:1, +42.8% / +4.28D)")
        self.assertTrue(lines[3].startswith("20D: 99←20D (4.95:1"))
        self.assertTrue(any(l.startswith("다음 벽 1:5.5 · 5D: 27←5D") for l in lines))

    def test_victory_fate_skips_thin_front_row(self):
        a = mc.analyze_maker(VICTORY_FATE_DIV, VICTORY_FATE_CH, VICTORY_FATE_RATE)
        self.assertEqual(a["ch"]["wall_ch_per_item"], 5.0)
        self.assertEqual(a["ch"]["wall_stock"], 3915)
        # 얇은 1:4.5 (2개) 앞줄은 건너뛰고 벽 1:5 (84개) 기준
        self.assertEqual([s["ratio"] for s in a["div"]["skipped_front"]], ["1:4.5"])
        self.assertEqual(a["walls"][0]["wall_ratio"], "1:5")
        self.assertEqual(a["walls"][0]["wall_stock"], 84)
        self.assertEqual(len(a["walls"]), 1)

        o5 = a["primary_by_budget"][5]
        self.assertEqual(o5["items"], 24)
        self.assertEqual(o5["ratio_label"], "4.80:1")
        self.assertAlmostEqual(o5["roi_pct"], 37.38, places=1)
        self.assertAlmostEqual(o5["profit_div"], 1.869, places=2)
        o10 = a["primary_by_budget"][10]
        self.assertEqual(o10["items"], 49)
        self.assertEqual(o10["ratio_label"], "4.90:1")
        self.assertAlmostEqual(o10["roi_pct"], 40.24, places=1)
        self.assertAlmostEqual(o10["profit_div"], 4.024, places=2)

        self.assertEqual(a["banner_lines"][0], "CH 확정: 5.0카 (벽 3,915개) | 1D=17.47카")
        self.assertTrue(any("앞줄 얇아 건너뜀: 1:4.5 (2개)" in n for n in a["notes"]))

    def test_komaki_concrete_wall_16_and_120_front_combos(self):
        a = mc.analyze_maker(KOMAKI_DIV, KOMAKI_CH, KOMAKI_RATE, budgets=(5, 10, 16, 20))
        # CH: 17.67(53) · 17(17) 은 얇고 16(14,384) 이 콘크리트 벽
        self.assertEqual(a["ch"]["wall_ch_per_item"], 16.0)
        self.assertEqual(a["ch"]["wall_stock"], 14384)
        self.assertEqual(a["ch"]["top_ch_per_item"], 17.67)
        self.assertEqual(a["ch"]["top_stock"], 53)
        self.assertFalse(a["ch"]["fallback"])

        # DIV: 1:1.10(10) 얇아 건너뛰고 primary 1:1.20(252), secondary 1:1.25(348)
        self.assertEqual([s["ratio"] for s in a["div"]["skipped_front"]], ["1:1.1"])
        self.assertEqual(a["walls"][0]["wall_ratio"], "1:1.2")
        self.assertEqual(a["walls"][0]["wall_stock"], 252)
        self.assertEqual(a["walls"][1]["wall_ratio"], "1:1.25")

        o5 = a["primary_by_budget"][5]
        self.assertEqual((o5["items"], o5["div_cost"]), (6, 5))
        self.assertEqual(o5["ratio_label"], "1.20:1")
        self.assertTrue(o5["tie_wall"])              # 5D×1.20=6 정확히 동률
        self.assertAlmostEqual(o5["chaos_per_item"], 14.4583, places=3)
        self.assertAlmostEqual(o5["profit_chaos"], 9.25, places=2)
        self.assertAlmostEqual(o5["profit_div"], 0.533, places=2)
        self.assertAlmostEqual(o5["roi_pct"], 10.66, places=1)

        o16 = a["primary_by_budget"][16]
        self.assertEqual((o16["items"], o16["div_cost"]), (19, 16))
        self.assertEqual(o16["ratio_label"], "1.19:1")
        self.assertFalse(o16["tie_wall"])            # 19/16 = 1.1875 < 1.20 엄격히 앞
        self.assertAlmostEqual(o16["chaos_per_item"], 14.6105, places=3)
        self.assertAlmostEqual(o16["profit_chaos"], 26.4, places=2)
        self.assertAlmostEqual(o16["profit_div"], 1.522, places=2)
        self.assertAlmostEqual(o16["roi_pct"], 9.51, places=1)

        o10 = a["primary_by_budget"][10]
        self.assertEqual((o10["items"], o10["ratio_label"], o10["tie_wall"]), (12, "1.20:1", True))
        o20 = a["primary_by_budget"][20]
        self.assertEqual((o20["items"], o20["ratio_label"], o20["tie_wall"]), (23, "1.15:1", False))

        self.assertEqual(a["banner_lines"][0], "CH 확정: 16.0카 (벽 14,384개) | 1D=17.35카")
        self.assertTrue(any("17.67카 (53개)" in n for n in a["notes"]))


class TestXto1AndHighPriceItems(unittest.TestCase):
    """X:1 표기(개당 1디 이상 고가 템) · 기원 전기불꽃 / 영장류 우상."""

    def test_genesis_electric_spark_div_x_to_1_rows(self):
        div = [
            ("1.83:1", 11), ("1.65:1", 66), ("1.60:1", 176),
            ("1.54:1", 20), ("1.50:1", 1410), ("<1.50:1", 2226),
        ]
        ch = [("30:1", 4682), ("29:1", 2262)]
        a = mc.analyze_maker(div, ch, 17.35)
        # '<' 숨김 행 제외, 1.83:1(11개)은 얇아 건너뜀 → 벽 1.65:1 (66개)
        self.assertEqual(a["ch"]["wall_ch_per_item"], 30.0)
        self.assertEqual(a["ch"]["wall_stock"], 4682)
        self.assertEqual(a["walls"][0]["wall_ratio"], "1.65:1")
        self.assertEqual(a["walls"][0]["wall_stock"], 66)
        self.assertAlmostEqual(a["walls"][0]["wall_items_per_div"], 1 / 1.65, places=5)
        self.assertEqual([s["ratio"] for s in a["div"]["skipped_front"]], ["1.83:1"])
        # '<' 행은 직렬화에는 남되 계산에서는 빠진다
        self.assertTrue(any(r["is_lt"] for r in a["div"]["rows"]))
        # 5D: 5*(1/1.65)=3.03 → 3개; 개당 5/3 디 = 1.6667 → X:1(디/개) 라벨 '1.67:1'
        o5 = a["primary_by_budget"][5]
        self.assertEqual(o5["items"], 3)
        self.assertEqual(o5["ratio_label"], "1.67:1")
        self.assertAlmostEqual(o5["div_per_item"], 5 / 3, places=5)
        self.assertGreater(o5["div_per_item"], 1.65)      # 벽보다 비싸게(앞에) → 엄격히 앞
        self.assertFalse(o5["tie_wall"])
        self.assertAlmostEqual(o5["chaos_per_item"], 17.35 * 5 / 3, places=2)
        self.assertEqual(a["primary_by_budget"][10]["items"], 6)
        self.assertEqual(a["primary_by_budget"][20]["items"], 12)

    def test_primates_idol_div_x_to_1_all_thin_falls_back_to_top(self):
        div = [
            ("1.50:1", 12), ("1.44:1", 13), ("1.30:1", 13),
            ("1.20:1", 6), ("1.12:1", 9), ("<1.12:1", 554),
        ]
        ch = [("31.3:1", 2000)]
        a = mc.analyze_maker(div, ch, 17.16)
        # 모두 재고 20 미만 → 첫 행 1.50:1 (12개) 을 primary 로
        self.assertEqual(a["walls"][0]["wall_ratio"], "1.5:1")
        self.assertEqual(a["walls"][0]["wall_stock"], 12)
        self.assertEqual(a["walls"][1]["wall_ratio"], "1.44:1")
        self.assertAlmostEqual(a["walls"][0]["wall_div_per_item"], 1.50, places=5)
        o5 = a["primary_by_budget"][5]
        self.assertEqual(o5["items"], 3)               # floor(5/1.5)=3
        self.assertEqual(o5["ratio_label"], "1.67:1")
        self.assertAlmostEqual(o5["div_per_item"], 1.6667, places=3)
        o20 = a["primary_by_budget"][20]
        self.assertEqual(o20["items"], 13)             # floor(20/1.5)=13
        self.assertEqual(o20["ratio_label"], "1.54:1")
        self.assertEqual(a["ch"]["wall_ch_per_item"], 31.3)


class TestEdgeCasesAndSafety(unittest.TestCase):
    def test_front_items_tie_rule(self):
        self.assertEqual(mc.front_items(5, 5.0), (24, False))       # 25 동률 → 24 엄격히 앞
        self.assertEqual(mc.front_items(10, 5.0), (49, False))
        self.assertEqual(mc.front_items(20, 5.0), (99, False))
        self.assertEqual(mc.front_items(5, 5.5), (27, False))       # 27.5 → 27
        self.assertEqual(mc.front_items(10, 5.5), (54, False))      # 55 동률 → 54
        self.assertEqual(mc.front_items(5, 1.20), (6, True))        # 16.7% 하락 → 동률 유지
        self.assertEqual(mc.front_items(16, 1.20), (19, False))     # 19.2 → 19
        self.assertEqual(mc.front_items(10, 1.20), (12, True))      # 8.3% 하락 → 동률
        self.assertEqual(mc.front_items(5, 1.25), (6, False))
        self.assertEqual(mc.front_items(1, 0.5), (None, False))
        self.assertEqual(mc.front_items(5, 0), (None, False))
        self.assertEqual(mc.front_items(0, 5.0), (None, False))

    def test_empty_rows_no_crash_blocked(self):
        a = mc.analyze_maker([], [], 17.35)
        self.assertFalse(a["ok"])
        self.assertEqual(a["level"], "blocked")
        self.assertEqual(a["walls"], [])
        self.assertTrue(a["warnings"])
        self.assertIn("DIV 대기 호가 없음", a["warnings"][0])
        self.assertTrue(a["banner_lines"][0].startswith("CH 확정: —"))
        # 한쪽만 있어도 예외 없이 부분 결과
        a2 = mc.analyze_maker([], FATAL_FATE_CH, 17.35)
        self.assertFalse(a2["ok"])
        self.assertEqual(a2["level"], "blocked")
        a3 = mc.analyze_maker(FATAL_FATE_DIV, [], 17.35)
        self.assertTrue(a3["ok"])
        self.assertEqual(a3["level"], "warn")
        self.assertIsNone(a3["ch"]["wall_ch_per_item"])
        self.assertIsNone(a3["primary_by_budget"][5]["profit_chaos"])
        self.assertEqual(a3["banner_lines"][1], "5D: 24←5D (4.80:1)")

    def test_partial_missing_stock_rows_skipped(self):
        div = [(1, 5, None), (1, 5.5, 100), (1, 7, 0)]
        ch = [(5, 1, None), (4, 1, 500)]
        a = mc.analyze_maker(div, ch, 17.0)
        self.assertEqual(a["ch"]["wall_ch_per_item"], 4.0)
        self.assertEqual(a["ch"]["wall_stock"], 500)
        self.assertEqual(a["walls"][0]["wall_ratio"], "1:5.5")
        self.assertEqual(a["walls"][0]["wall_stock"], 100)
        o5 = a["primary_by_budget"][5]
        self.assertEqual(o5["items"], 27)               # floor(27.5)
        self.assertEqual(o5["ratio_label"], "5.40:1")
        # 전부 재고 없음 → 벽 없음
        a2 = mc.analyze_maker([(1, 5, None)], [(5, 1, None)], 17.0)
        self.assertFalse(a2["ok"])
        self.assertIsNone(a2["ch"]["wall_ch_per_item"])

    def test_malformed_rows_and_bad_inputs_never_raise(self):
        garbage = [None, 123, "not-a-ratio", "1:?", {"left": "x", "right": 5},
                   {"ratio": "1:5"}, (1, 0, 5), (0, 5, 5), ("abc", 10), [], (), object()]
        a = mc.analyze_maker(garbage, garbage, "abc", budgets=["x", -1, 0, 5])
        self.assertFalse(a["ok"])
        self.assertEqual(a["budgets"], [5])
        a2 = mc.analyze_maker(None, None, None, budgets=None)
        self.assertFalse(a2["ok"])
        # 공백 문자열·불량 튜플·dict 도 조용히 버림
        self.assertEqual(mc.coerce_rows(garbage), [])
        # 문자열·Row·dict·튜플 정규화
        rows = mc.coerce_rows([Row(1, 5, 141), {"left": 1, "right": 5.5, "stock_units": "12"},
                               ("1:7", "35"), "1:8 (1)", "<1:10 (99)"])
        self.assertEqual([(r.left, r.right, r.stock) for r in rows],
                         [(1.0, 5.0, 141), (1.0, 5.5, 12), (1.0, 7.0, 35), (1.0, 8.0, 1)])

    def test_missing_rate_warns_and_keeps_items_only(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, None)
        self.assertTrue(a["ok"])
        self.assertEqual(a["level"], "warn")
        self.assertFalse(a["rate_ok"])
        self.assertTrue(any("환율 미확정" in w for w in a["warnings"]))
        self.assertEqual(a["banner_lines"][0], "CH 확정: 5.0카 (벽 3,530개) | 1D=—카")
        o5 = a["primary_by_budget"][5]
        self.assertEqual(o5["items"], 24)
        self.assertIsNone(o5["profit_chaos"])
        self.assertIsNone(o5["roi_pct"])

    def test_ch_wall_fallback_when_all_thin(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, [(5, 1, 30), (4, 1, 80)], 17.16)
        self.assertTrue(a["ch"]["fallback"])
        self.assertEqual(a["ch"]["wall_ch_per_item"], 5.0)
        self.assertEqual(a["ch"]["wall_stock"], 30)
        self.assertTrue(any("얇음" in w for w in a["warnings"]))

    def test_lt_rows_ignored_in_analysis_but_kept_in_record_rows(self):
        div = [(1, 5, 100), ("<1:4", 999)]
        a = mc.analyze_maker(div, FATAL_FATE_CH, 17.16)
        self.assertEqual(a["walls"][0]["wall_ratio"], "1:5")
        self.assertEqual(a["walls"][0]["wall_stock"], 100)
        self.assertEqual(len(a["div"]["rows"]), 2)
        self.assertTrue(a["div"]["rows"][1]["is_lt"])

    def test_budgets_configurable(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, 17.16, budgets=(3, 8))
        self.assertEqual(a["budgets"], [3, 8])
        # 3D: 3×5=15 동률, 1개 줄이면 -6.7% 라 동률 유지 / 8D: 40 동률 → 39 엄격히 앞
        self.assertEqual((a["primary_by_budget"][3]["items"], a["primary_by_budget"][3]["tie_wall"]), (15, True))
        self.assertEqual((a["primary_by_budget"][8]["items"], a["primary_by_budget"][8]["tie_wall"]), (39, False))
        self.assertEqual([l.split(":")[0] for l in a["banner_lines"][1:3]], ["3D", "8D"])


class TestReversedOrientation(unittest.TestCase):
    """2026-12-29 20:41 실전 스샷 버그 — '승리의 운명 ← 신성한 오브' 역방향 창 회귀 테스트.

    스샷(역방향을 정방향으로 잘못 읽은 기존 출력):
      CH 확정: 4.0카 (벽 4,176개) | 1D=16.62카
      5D: 1←5D (5.00:1, -95.2% / -4.76D) · 10D: 3←10D (3.33:1, -92.8% / -9.28D)
      20D: 6←20D (3.33:1, -92.8% / -18.56D) · 다음 벽 2.95:1
      앞줄 얇아 건너뜀: 3.25:1 (13개) · 품목명 '신성한 오브'(오기)
    """
    SCREEN_DIV = [(3.25, 1, 13), (3.0, 1, 40), (2.95, 1, 50)]   # 승리의 운명 ← 신성한 오브
    SCREEN_CH = [(4.5, 1, 9), (4.0, 1, 4176)]                    # 카오스 오브 ← 승리의 운명
    RATE = 16.62

    def test_buggy_forward_reading_reproduces_screenshot_numbers(self):
        a = mc.analyze_maker(self.SCREEN_DIV, self.SCREEN_CH, self.RATE)
        lines = a["banner_lines"]
        self.assertEqual(lines[0], "CH 확정: 4.0카 (벽 4,176개) | 1D=16.62카")
        self.assertEqual(lines[1], "5D: 1←5D (5.00:1, -95.2% / -4.76D)")
        self.assertEqual(lines[2], "10D: 3←10D (3.33:1, -92.8% / -9.28D)")
        self.assertEqual(lines[3], "20D: 6←20D (3.33:1, -92.8% / -18.56D)")
        self.assertEqual(lines[4], "다음 벽 2.95:1 · 5D: 1←5D (5.00:1, -95.2% / -4.76D)")
        self.assertIn("앞줄 얇아 건너뜀: 3.25:1 (13개)", a["notes"])
        self.assertIn("CH 최고호가 4.5카 (9개) → 콘크리트 벽 4.0카 기준", a["notes"])

    def test_inverted_screen_data_uses_items_per_div_math(self):
        a = mc.analyze_maker(self.SCREEN_DIV, self.SCREEN_CH, self.RATE,
                             div_inverted=True, item_note="승리의 운명")
        self.assertEqual(a["level"], "ok")
        self.assertTrue(a["div_inverted"])
        self.assertFalse(a["ch_inverted"])
        self.assertTrue(a["div"]["inverted"])
        self.assertFalse(a["ch"]["inverted"])
        # 원문 비율 텍스트는 화면 그대로 유지 (3.25:1 = 1디에 3.25개)
        self.assertEqual(a["walls"][0]["wall_ratio"], "3:1")
        self.assertEqual(a["walls"][0]["wall_stock"], 40)
        self.assertEqual(a["walls"][1]["wall_ratio"], "2.95:1")
        self.assertAlmostEqual(a["walls"][0]["wall_items_per_div"], 3.0, places=6)
        self.assertAlmostEqual(a["walls"][0]["wall_div_per_item"], 1 / 3.0, places=6)
        # 창 맨 위 얇은 3.25:1 (13개) 만 건너뛴다
        self.assertEqual([s["ratio"] for s in a["div"]["skipped_front"]], ["3.25:1"])
        self.assertEqual(a["div"]["skipped_front"][0]["stock"], 13)
        self.assertAlmostEqual(a["div"]["skipped_front"][0]["div_per_item"], 1 / 3.25, places=6)

        o5 = a["primary_by_budget"][5]          # 5×3.0=15 동률, 1개 줄이면 -6.7% → 동률 유지
        self.assertEqual((o5["items"], o5["div_cost"], o5["tie_wall"]), (15, 5, True))
        self.assertEqual(o5["ratio_label"], "3.00:1")
        self.assertAlmostEqual(o5["div_per_item"], 5 / 15, places=5)
        self.assertAlmostEqual(o5["chaos_per_item"], 16.62 * 5 / 15, places=4)
        self.assertAlmostEqual(o5["profit_chaos"], 15 * (4.0 - 16.62 * 5 / 15), places=4)
        self.assertAlmostEqual(o5["roi_pct"], -27.8, places=1)     # 스샷 -95.2% 가 아니다

        o10 = a["primary_by_budget"][10]        # 30 동률 → 29 엄격히 앞 (-3.3%)
        self.assertEqual((o10["items"], o10["ratio_label"], o10["tie_wall"]), (29, "2.90:1", False))
        o20 = a["primary_by_budget"][20]        # 60 동률 → 59 엄격히 앞
        self.assertEqual((o20["items"], o20["ratio_label"], o20["tie_wall"]), (59, "2.95:1", False))

        lines = a["banner_lines"]
        self.assertEqual(lines[0], "CH 확정: 4.0카 (벽 4,176개) | 1D=16.62카")
        self.assertEqual(lines[1], "5D: 15←5D (3.00:1, -27.8% / -1.39D)")
        self.assertEqual(lines[2], "10D: 29←10D (2.90:1, -30.2% / -3.02D)")
        self.assertEqual(lines[3], "20D: 59←20D (2.95:1, -29.0% / -5.80D)")
        self.assertEqual(lines[4], "다음 벽 2.95:1 · 5D: 14←5D (2.80:1, -32.6% / -1.63D)")
        self.assertIn("앞줄 얇아 건너뜀: 3.25:1 (13개)", a["notes"])

    def test_two_row_screenshot_case_primary_2_95(self):
        div = [(3.25, 1, 13), (2.95, 1, 50)]
        a = mc.analyze_maker(div, [(4.0, 1, 4176)], 16.62, div_inverted=True)
        self.assertEqual(a["walls"][0]["wall_ratio"], "2.95:1")
        self.assertEqual(a["walls"][0]["wall_stock"], 50)
        self.assertEqual(len(a["walls"]), 1)
        self.assertEqual([s["ratio"] for s in a["div"]["skipped_front"]], ["3.25:1"])
        o5 = a["primary_by_budget"][5]          # floor(5×2.95)=14
        self.assertEqual((o5["items"], o5["ratio_label"]), (14, "2.80:1"))
        self.assertAlmostEqual(o5["profit_chaos"], 14 * (4.0 - 16.62 * 5 / 14), places=4)  # -27.1
        self.assertAlmostEqual(o5["roi_pct"], -32.6, places=1)
        o10 = a["primary_by_budget"][10]        # floor(10×2.95)=29
        self.assertEqual((o10["items"], o10["ratio_label"]), (29, "2.90:1"))
        o20 = a["primary_by_budget"][20]        # 59 동률 → 5% 이내 58 엄격히 앞
        self.assertEqual((o20["items"], o20["ratio_label"], o20["tie_wall"]), (58, "2.90:1", False))
        self.assertEqual(a["banner_lines"][0], "CH 확정: 4.0카 (벽 4,176개) | 1D=16.62카")
        self.assertEqual(a["banner_lines"][1], "5D: 14←5D (2.80:1, -32.6% / -1.63D)")

    def test_inverted_primary_3_25_when_stock_deep(self):
        div = [(3.25, 1, 50), (2.95, 1, 50)]
        a = mc.analyze_maker(div, self.SCREEN_CH, 16.62, div_inverted=True)
        self.assertEqual(a["walls"][0]["wall_ratio"], "3.25:1")
        self.assertEqual(a["div"]["skipped_front"], [])
        o5 = a["primary_by_budget"][5]          # floor(5×3.25)=16
        self.assertEqual((o5["items"], o5["ratio_label"]), (16, "3.20:1"))
        self.assertAlmostEqual(o5["chaos_per_item"], 16.62 * 5 / 16, places=4)
        self.assertAlmostEqual(o5["profit_chaos"], 16 * (4.0 - 16.62 * 5 / 16), places=4)  # -19.1
        self.assertAlmostEqual(o5["roi_pct"], -23.0, places=1)
        o10 = a["primary_by_budget"][10]
        self.assertEqual((o10["items"], o10["ratio_label"]), (32, "3.20:1"))
        o20 = a["primary_by_budget"][20]        # 65 동률 → 64 엄격히 앞
        self.assertEqual((o20["items"], o20["ratio_label"], o20["tie_wall"]), (64, "3.20:1", False))
        self.assertEqual(a["banner_lines"][1], "5D: 16←5D (3.20:1, -23.0% / -1.15D)")
        self.assertTrue(any(l.startswith("다음 벽 2.95:1 · 5D: 14←5D") for l in a["banner_lines"]))

    def test_ch_inverted_orientation(self):
        # '승리의 운명 ← 카오스 오브' = 1카에 아이템 N개 → ch_per_item = right/left
        ch = [("4.5:1", 9), ("4:1", 4176)]
        a = mc.analyze_maker(FATAL_FATE_DIV, ch, 17.16, ch_inverted=True)
        self.assertTrue(a["ch_inverted"])
        self.assertFalse(a["div_inverted"])
        self.assertEqual(a["ch"]["wall_ratio"], "4:1")
        self.assertEqual(a["ch"]["wall_stock"], 4176)
        self.assertAlmostEqual(a["ch"]["wall_ch_per_item"], 0.25, places=6)
        self.assertEqual(a["ch"]["top_ratio"], "4.5:1")
        self.assertAlmostEqual(a["ch"]["top_ch_per_item"], 1 / 4.5, places=5)
        self.assertEqual(a["banner_lines"][0], "CH 확정: 0.25카 (벽 4,176개) | 1D=17.16카")
        self.assertIn("CH 최저호가 0.22카 (9개) → 콘크리트 벽 0.25카 기준", a["notes"])
        # 정방향 DIV 쪽은 그대로 (1:5, 141개) → 5D: 24←5D (4.80:1)
        self.assertEqual(a["walls"][0]["wall_ratio"], "1:5")
        o5 = a["primary_by_budget"][5]
        self.assertEqual((o5["items"], o5["ratio_label"]), (24, "4.80:1"))
        self.assertAlmostEqual(o5["sell_ch_per_item"], 0.25, places=6)
        self.assertAlmostEqual(o5["profit_chaos"], 24 * (0.25 - 17.16 * 5 / 24), places=4)

    def test_default_flags_match_explicit_false(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE)
        b = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE,
                             div_inverted=False, ch_inverted=False)
        self.assertEqual(a, b)
        self.assertFalse(a["div_inverted"])
        self.assertFalse(a["ch_inverted"])
        self.assertFalse(a["div"]["inverted"])
        self.assertFalse(a["ch"]["inverted"])

    def test_maker_row_inverted_properties_and_serialization(self):
        rows = mc.coerce_rows([("3.25:1", 13), {"left": 2.95, "right": 1, "stock": 50}],
                              inverted=True)
        self.assertEqual([r.ratio_text for r in rows], ["3.25:1", "2.95:1"])
        self.assertAlmostEqual(rows[0].per_item, 1 / 3.25, places=6)
        self.assertAlmostEqual(rows[0].items_per_unit, 3.25, places=6)
        self.assertAlmostEqual(rows[0].view_ratio, 3.25, places=6)
        self.assertTrue(all(r.inverted for r in rows))
        ser = mc.serialize_rows(rows)
        self.assertEqual(ser[0]["ratio"], "3.25:1")
        self.assertEqual(ser[0]["left"], 3.25)
        self.assertTrue(ser[0]["inverted"])
        # 기본(coerce_rows)은 정방향 그대로
        normal = mc.coerce_rows([(1, 5, 141)])[0]
        self.assertFalse(normal.inverted)
        self.assertAlmostEqual(normal.per_item, 0.2, places=6)

    def test_capture_record_records_orientation_flags(self):
        a = mc.analyze_maker(self.SCREEN_DIV, self.SCREEN_CH, self.RATE,
                             div_inverted=True, item_note="승리의 운명")
        rec = mc.build_capture_record(a, timestamp="2026-12-29T20:41:00+09:00")
        self.assertEqual(rec["item_note"], "승리의 운명")
        self.assertTrue(rec["div_inverted"])
        self.assertFalse(rec["ch_inverted"])
        self.assertEqual([r["ratio"] for r in rec["div_rows"]], ["3.25:1", "3:1", "2.95:1"])
        self.assertTrue(rec["div_rows"][0]["inverted"])
        self.assertEqual(rec["recommendations"][0]["wall_ratio"], "3:1")
        self.assertEqual(rec["recommendations"][0]["options"][0]["items"], 15)
        self.assertIn("5D: 15←5D (3.00:1", rec["banner_lines"][1])
        line = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
        self.assertNotIn("\n", line)

    def test_meta_drives_orientation_automatically(self):
        # 라벨 메타만 넘겨도 '승리의 운명 ← 신성한 오브' 를 역방향으로 알아서 판정한다
        meta = CaptureMeta("승리의 운명", "신성한 오브")
        a = mc.analyze_maker(self.SCREEN_DIV, self.SCREEN_CH, self.RATE, div_meta=meta)
        self.assertTrue(a["div_inverted"])
        self.assertFalse(a["ch_inverted"])
        self.assertEqual(a["level"], "ok")
        self.assertEqual(a["walls"][0]["wall_ratio"], "3:1")
        self.assertEqual(a["primary_by_budget"][5]["items"], 15)
        self.assertEqual(a["banner_lines"][1], "5D: 15←5D (3.00:1, -27.8% / -1.39D)")

    def test_same_currency_double_capture_now_calculates_round_trip(self):
        # 2026-12-30 양방향 확장: "F3는 반드시 카오스 오브" 제한이 없어졌다.
        # 같은 라벨의 두 캡처(예: 템 ← 신성한 오브 둘 다)는 이제 DIV → 템 → DIV 같은 화폐 왕복으로 계산된다.
        ch_meta = CaptureMeta("그루스트의 우상", "신성한 오브")
        a = mc.analyze_maker(self.SCREEN_DIV, [(4.5, 1, 3)], self.RATE,
                             div_meta=CaptureMeta("그루스트의 우상", "신성한 오브"), ch_meta=ch_meta)
        self.assertTrue(a["ok"])
        self.assertEqual(a["level"], "ok")     # 같은 화폐(DIV→템→DIV)라 환율 필요 없음
        self.assertEqual(a["buy_cur"], "신성한 오브")
        self.assertEqual(a["sell_cur"], "신성한 오브")
        self.assertTrue(a["same_currency"])
        self.assertEqual(a["direction"], "DIV → 템 → DIV")
        # F2를 CH 창에서 눌러 DIV에 '카오스 오브'만 나온 경우도 이제 CH → 템 → CH 로 계산된다
        b = mc.analyze_maker(self.SCREEN_DIV, self.SCREEN_CH, self.RATE,
                             div_meta=CaptureMeta("그루스트의 우상", "카오스 오브"))
        self.assertEqual(b["level"], "ok")
        self.assertTrue(b["ok"])
        self.assertEqual(b["buy_cur"], "카오스 오브")
        self.assertEqual(b["sell_cur"], "카오스 오브")
        self.assertEqual(b["budgets"], list(mc.MAKER_DEFAULT_BUDGETS_CH))   # 카오스 프리셋 자동
        # 정상 캡처면 같은 데이터로 정상 계산된다 (기존 회귀 유지)
        ok = mc.analyze_maker(self.SCREEN_DIV, self.SCREEN_CH, self.RATE,
                              div_meta=CaptureMeta("승리의 운명", "신성한 오브"),
                              ch_meta=CaptureMeta("카오스 오브", "승리의 운명"))
        self.assertEqual(ok["level"], "ok")
        self.assertTrue(ok["ok"])
        # 구버전 고정 화폐 판정 함수(maker_capture_orientation)는 그대로 남아 있다
        inv, msg = maker_capture_orientation("ch", CaptureMeta("그루스트의 우상", "신성한 오브"))
        self.assertIsNone(inv)
        self.assertIn("신성한 오브", msg)


class TestOverlayOrientationHelpers(unittest.TestCase):
    """overlay 의 방향 판정 · 품목명 자동 채움 헬퍼."""

    def test_maker_capture_orientation_normal_and_inverted(self):
        self.assertEqual(maker_capture_orientation("div", CaptureMeta("신성한 오브", "승리의 운명")), (False, ""))
        self.assertEqual(maker_capture_orientation("div", CaptureMeta("승리의 운명", "신성한 오브")), (True, ""))
        self.assertEqual(maker_capture_orientation("ch", CaptureMeta("카오스 오브", "승리의 운명")), (False, ""))
        self.assertEqual(maker_capture_orientation("ch", CaptureMeta("승리의 운명", "카오스 오브")), (True, ""))
        # OCR 공백·수량 배지 꼬리 정규화
        self.assertEqual(maker_capture_orientation("div", CaptureMeta(" 신성한 오브 2 ", "승리의 운명")), (False, ""))
        self.assertEqual(maker_capture_orientation("ch", CaptureMeta("승리의 운명", "카오스 오브 1")), (True, ""))

    def test_maker_capture_orientation_blocks_wrong_or_unreadable(self):
        inv, msg = maker_capture_orientation("div", CaptureMeta("카오스 오브", "승리의 운명"))
        self.assertIsNone(inv)
        self.assertIn("카오스 오브", msg)
        inv, msg = maker_capture_orientation("div", CaptureMeta("엑잘티드 오브", "신성한 오브"))
        self.assertIsNone(inv)
        self.assertIn("엑잘티드 오브", msg)
        inv, msg = maker_capture_orientation("ch", CaptureMeta("신성한 오브", "승리의 운명"))
        self.assertIsNone(inv)
        self.assertIn("신성한 오브", msg)
        inv, msg = maker_capture_orientation("div", CaptureMeta("", ""))
        self.assertIsNone(inv)
        self.assertTrue(msg)
        inv, msg = maker_capture_orientation("div", CaptureMeta("", "신성한 오브"))
        self.assertIsNone(inv)
        self.assertTrue(msg)

    def test_maker_item_name_picks_non_currency_side(self):
        self.assertEqual(maker_item_name(CaptureMeta("승리의 운명", "신성한 오브")), "승리의 운명")
        self.assertEqual(maker_item_name(CaptureMeta("신성한 오브", "승리의 운명")), "승리의 운명")
        self.assertEqual(maker_item_name(CaptureMeta("카오스 오브", "승리의 운명")), "승리의 운명")
        self.assertEqual(maker_item_name(CaptureMeta("승리의 운명", "카오스 오브")), "승리의 운명")
        self.assertEqual(maker_item_name(CaptureMeta("신성한 오브 2", "치명적인 운명")), "치명적인 운명")
        self.assertEqual(maker_item_name(CaptureMeta("신성한 오브", "")), "")
        self.assertEqual(maker_item_name(CaptureMeta("엑잘티드 오브", "카오스 오브")), "")


class TestLayoutRegression(unittest.TestCase):
    """헤더 긴 제목이 버튼을 밀어내지 못하도록 하단 상시 바·제목 줄바꿈을 고정한다."""

    def test_title_wraplength_helper(self):
        self.assertEqual(header_title_wraplength(450, 50), 380)
        self.assertEqual(header_title_wraplength(450, 300), 130)
        # 고정폭이 아무리 커도 최소 폭은 보장 (0 이하로 떨어지지 않는다)
        self.assertEqual(header_title_wraplength(450, 999), 90)

    def test_controls_live_in_bottom_footer_not_header(self):
        import inspect
        import overlay
        src = inspect.getsource(overlay.main)
        # 하단 상시 바(footer)가 창 맨 밑(side="bottom")에 고정되고,
        self.assertIn('footer = tk.Frame(root, bg=BG)', src)
        self.assertIn('footer.pack(side="bottom", fill="x"', src)
        #  낚시·공유·↻·⚙ 버튼과 편집 모드 배지가 모두 footer 안에 있다.
        for widget in ("mode_btn = tk.Button(footer", "share_btn = tk.Button(footer",
                       "refresh_btn = tk.Button(footer", "gear_btn = tk.Button(footer",
                       "edit_badge = tk.Label(footer"):
            self.assertIn(widget, src)
        # 헤더에는 버튼을 두지 않는다 (예전처럼 제목이 길면 버튼이 밀려 사라지는 버그 방지)
        self.assertNotIn("tk.Button(header", src)
        self.assertNotIn("tk.Button(controls", src)
        # 제목 줄바꿈 폭은 fit_window 가 매번 다시 계산한다
        self.assertIn("title.config(wraplength=header_title_wraplength(", src)
        # [공유]는 [낚시] 바로 뒤에 붙는다
        self.assertIn("after=mode_btn", src)


class TestShareRecordAndOverlayHelpers(unittest.TestCase):
    def test_capture_record_json_line_contents(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE)
        rec = mc.build_capture_record(a, item_note="치명적인 운명", timestamp="2026-12-29T18:52:31+09:00")
        self.assertEqual(rec["timestamp"], "2026-12-29T18:52:31+09:00")
        self.assertEqual(rec["mode"], "maker")
        self.assertEqual(rec["item_note"], "치명적인 운명")
        self.assertAlmostEqual(rec["rate_chaos_per_div"], 17.16)
        self.assertEqual([r["ratio"] for r in rec["div_rows"]], ["1:5", "1:5.5", "1:7"])
        self.assertEqual([r["stock"] for r in rec["div_rows"]], [141, 12, 35])
        self.assertEqual([r["ratio"] for r in rec["ch_rows"]], ["5:1", "4:1"])
        self.assertEqual([r["stock"] for r in rec["ch_rows"]], [3530, 3776])
        self.assertEqual(rec["ch_wall"], {"ch_per_item": 5.0, "stock": 3530, "ratio": "5:1"})
        self.assertEqual(rec["recommendations"][0]["role"], "primary")
        opt5 = rec["recommendations"][0]["options"][0]
        self.assertEqual((opt5["items"], opt5["div_cost"], opt5["ratio_label"]), (24, 5, "4.80:1"))
        self.assertIn("5D: 24←5D", rec["banner_lines"][1])
        line = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
        self.assertNotIn("\n", line)
        self.assertEqual(json.loads(line)["mode"], "maker")

    def test_kst_iso_now_format(self):
        ts = mc.kst_iso_now()
        self.assertRegex(ts, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+09:00$")

    def test_parse_budgets(self):
        self.assertEqual(parse_budgets("5, 10,20"), [5, 10, 20])
        self.assertEqual(parse_budgets("5D, 16D"), [5, 16])
        self.assertEqual(parse_budgets([10, 5, 5, "x"]), [5, 10])
        self.assertEqual(parse_budgets("", default=[]), [])
        self.assertEqual(parse_budgets("abc"), [5, 10, 20])
        self.assertEqual(DEFAULT_SETTINGS["maker_budgets"], [5, 10, 20])
        self.assertEqual(CAPTURES_REL_PATH, "poe2/tools/divcheck/v3/captures.jsonl")

    def test_maker_budget_presets_and_settings_wiring(self):
        self.assertEqual(mc.MAKER_DEFAULT_BUDGETS_CH, (100, 200, 400))
        self.assertEqual(mc.MAKER_DEFAULT_BUDGETS_EX, (1000, 2000, 5000))
        self.assertEqual(DEFAULT_SETTINGS["maker_budgets_ch"], [100, 200, 400])
        self.assertEqual(DEFAULT_SETTINGS["maker_budgets_ex"], [1000, 2000, 5000])
        self.assertEqual(mc.default_budgets_for("신성한 오브"), (5, 10, 20))
        self.assertEqual(mc.default_budgets_for("카오스 오브"), (100, 200, 400))
        self.assertEqual(mc.default_budgets_for("엑잘티드 오브"), (1000, 2000, 5000))
        # 오버레이 본문이 새 설정 열·박스 줄·회차별 단위 앞붙임을 쓰는지 (Tk 없이 소스 검사)
        import inspect
        import overlay
        src = inspect.getsource(overlay.main)
        self.assertIn("maker_budgets_ch", src)
        self.assertIn("maker_budgets_ex", src)
        self.assertIn("box_lines", src)
        self.assertIn("회차별({unit})", src)
        self.assertNotIn('회차별  " + cyc_rows[0] + f"  ({unit})', src)

    def test_append_and_rollback_capture_line(self):
        rec = {"timestamp": "2026-12-29T18:52:31+09:00", "mode": "maker", "item_note": "테스트"}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "captures.jsonl")
            prev = append_capture_record(p, rec)
            self.assertEqual(prev, 0)
            with open(p, encoding="utf-8") as f:
                lines = f.read().splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0]), rec)
            prev2 = append_capture_record(p, rec)
            self.assertGreater(prev2, 0)
            rollback_capture_record(p, prev2)
            with open(p, encoding="utf-8") as f:
                self.assertEqual(len(f.read().splitlines()), 1)
            rollback_capture_record(p, 0)     # 파일이 없던 상태로 복원
            self.assertFalse(os.path.exists(p))

    def test_git_share_captures_command_sequence(self):
        calls = []

        class R:
            def __init__(self, rc=0, out="", err=""):
                self.returncode, self.stdout, self.stderr = rc, out, err

        def fake_run(args, **kwargs):
            calls.append(args)
            return R(0)

        ok, committed, msg = git_share_captures("/repo", CAPTURES_REL_PATH, run_fn=fake_run)
        self.assertTrue(ok)
        self.assertTrue(committed)
        self.assertEqual(calls[0], ["git", "-C", "/repo", "add", "poe2/tools/divcheck/v3/captures.jsonl"])
        self.assertEqual(calls[1], ["git", "-C", "/repo", "commit", "-m", "captures: divcheck maker snapshot"])
        self.assertEqual(calls[2], ["git", "-C", "/repo", "pull", "--rebase", "origin", "main"])
        self.assertEqual(calls[3], ["git", "-C", "/repo", "push", "origin", "main"])

    def test_git_share_captures_failures(self):
        calls = []

        class R:
            def __init__(self, rc=0, out="", err=""):
                self.returncode, self.stdout, self.stderr = rc, out, err

        def make_run(responses):
            def fake(args, **kwargs):
                calls.append(args)
                return responses(len(calls) - 1, args)
            return fake

        # add 실패 → 즉시 중단, 커밋 없음
        calls.clear()
        ok, committed, msg = git_share_captures(
            "/repo", run_fn=make_run(lambda i, a: R(1, "", "fatal: pathspec")))
        self.assertFalse(ok)
        self.assertFalse(committed)
        self.assertIn("git add 실패", msg)
        self.assertEqual(len(calls), 1)

        # pull 실패 → rebase --abort 시도, 커밋은 됐음
        calls.clear()
        ok, committed, msg = git_share_captures(
            "/repo", run_fn=make_run(lambda i, a: R(1, "", "conflict") if i == 2 else R(0)))
        self.assertFalse(ok)
        self.assertTrue(committed)
        self.assertIn("git pull 실패", msg)
        self.assertTrue(any("rebase" in a for a in calls[-1]))

        # nothing to commit 은 실패가 아님
        calls.clear()
        ok, committed, msg = git_share_captures(
            "/repo", run_fn=make_run(lambda i, a: R(1, "nothing to commit, working tree clean") if i == 1 else R(0)))
        self.assertTrue(ok)
        self.assertFalse(committed)

        # push 실패
        calls.clear()
        ok, committed, msg = git_share_captures(
            "/repo", run_fn=make_run(lambda i, a: R(1, "", "rejected") if i == 3 else R(0)))
        self.assertFalse(ok)
        self.assertTrue(committed)
        self.assertIn("git push 실패", msg)

        # 예외도 크래시 없이 메시지로
        def boom(args, **kwargs):
            raise OSError("git not found")
        ok, committed, msg = git_share_captures("/repo", run_fn=boom)
        self.assertFalse(ok)
        self.assertFalse(committed)
        self.assertIn("git not found", msg)
class TestMakerGoldFees(unittest.TestCase):
    """[낚시] gold_fees.json 연동 — 옵션별 예상 환전 골드·1만골드당 수익."""

    def test_fatal_fate_gold_est_and_note(self):
        # 치명적인 운명 fee=350 · 카오스 오브 fee=160 · CH 벽 5.0카
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE, item_note="치명적인 운명")
        o5 = a["primary_by_budget"][5]
        # 24개 받음 24×350 + 수취 카오스 120개×160 = 27,600골드
        self.assertEqual(o5["gold_est"], 24 * 350 + 120 * 160)
        self.assertEqual(o5["gold_est"], 27600)
        self.assertAlmostEqual(o5["profit_per_10k_gold"], 1.993 / 27600 * 10000, places=2)
        o10 = a["primary_by_budget"][10]
        self.assertEqual(o10["gold_est"], 49 * 350 + 245 * 160)      # 56,350
        o20 = a["primary_by_budget"][20]
        self.assertEqual(o20["gold_est"], 99 * 350 + 495 * 160)      # 113,850
        self.assertEqual(a["gold_note"],
                         "환전 골드 5D 27,600 (+0.72D) · 10D 56,350 (+0.76D) · 20D 113,850 (+0.78D) · 괄호=1만골드당 수익")
        self.assertEqual(a["notes"][0], a["gold_note"])
        # 기존 배너·옵션 문구는 그대로 (레이아웃 불변)
        self.assertEqual(a["banner_lines"][1], "5D: 24←5D (4.80:1, +39.9% / +1.99D)")

    def test_item_name_from_capture_meta_when_note_empty(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE,
                             div_meta=CaptureMeta("신성한 오브", "치명적인 운명"))
        self.assertEqual(a["primary_by_budget"][5]["gold_est"], 27600)

    def test_missing_fee_table_is_silent_fallback(self):
        # gold_fees={} (파일 없음과 같은 fallback) → 골드 미표시, 기존 문구·배너 그대로
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE,
                             item_note="치명적인 운명", gold_fees={})
        self.assertIsNone(a["gold_note"])
        self.assertIsNone(a["primary_by_budget"][5]["gold_est"])
        self.assertFalse(any("환전 골드" in n for n in a["notes"]))
        self.assertEqual(a["banner_lines"][1], "5D: 24←5D (4.80:1, +39.9% / +1.99D)")
        # 품목명이 아예 없으면(입력칸 비고 라벨도 없음) 골드 줄을 만들지 않는다
        a2 = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE)
        self.assertIsNone(a2["gold_note"])
        self.assertIsNone(a2["primary_by_budget"][5]["gold_est"])

    def test_unregistered_item_reports_unconfirmed_gold(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE, item_note="사전에 없는 품목")
        self.assertIsNone(a["primary_by_budget"][5]["gold_est"])
        self.assertIn("환전 골드 미확인", a["gold_note"])
        self.assertIn("사전에 없는 품목", a["gold_note"])
        self.assertEqual(a["notes"][0], a["gold_note"])

    def test_capture_record_carries_gold_fields(self):
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE, item_note="치명적인 운명")
        rec = mc.build_capture_record(a, timestamp="2026-12-30T02:00:00+09:00")
        opt5 = rec["recommendations"][0]["options"][0]
        self.assertEqual(opt5["gold_est"], 27600)
        self.assertIsNotNone(opt5["profit_per_10k_gold"])
        line = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
        self.assertNotIn("\n", line)


class TestMakerGoldBox(unittest.TestCase):
    """[낚시] 모드 골드 강조 박스 텍스트 (overlay.format_maker_gold_box — 순수 함수)."""

    def test_maker_gold_box_budgets(self):
        from overlay import format_maker_gold_box
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE, item_note="치명적인 운명")
        box = format_maker_gold_box(a)
        self.assertEqual(box["kind"], "fees")
        self.assertEqual(box["head"], "골드  5D 27,600 (+0.72D)")
        self.assertEqual(box["subs"], ["10D 56,350 (+0.76D)", "20D 113,850 (+0.78D)",
                                        "괄호 = 1만골드당 수익"])

    def test_maker_gold_box_hidden_without_fee_table(self):
        from overlay import format_maker_gold_box
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE,
                             item_note="치명적인 운명", gold_fees={})
        self.assertIsNone(format_maker_gold_box(a))   # 안전 폴백 — 골드 줄 없음
        self.assertIsNone(format_maker_gold_box(None))

    def test_maker_gold_box_unknown_item(self):
        from overlay import format_maker_gold_box
        note = "환전 골드 미확인 — gold_fees.json에 수록되지 않은 품목/화폐 (사전에 없는 품목)"
        box = format_maker_gold_box({"gold_note": note})
        self.assertEqual(box["kind"], "unknown")
        self.assertEqual(box["head"], "골드  — (미추정)")
        self.assertEqual(box["subs"], ["gold_fees.json에 수록되지 않은 품목/화폐 (사전에 없는 품목)"])


class TestBidirectionalDirections(unittest.TestCase):
    """2026-12-30 양방향 확장 — CH→템→DIV · CH→템→CH · EX · blocked."""

    SIRIUS_DIV = [("11.10:1", 250), ("11.00:1", 500)]   # 매수 대기: 카오스 오브 ← 시리우스의 우상
    SIRIUS_CH = [("1.10:1", 300), ("1.05:1", 50)]        # 즉각 매도벽: 신성한 오브 ← 시리우스의 우상
    SIRIUS_RATE = 13.37

    def test_ch_to_sirius_idol_to_div(self):
        from overlay import format_maker_gold_box
        a = mc.analyze_maker(
            self.SIRIUS_DIV, self.SIRIUS_CH, self.SIRIUS_RATE,
            div_meta=CaptureMeta("카오스 오브", "시리우스의 우상"),
            ch_meta=CaptureMeta("신성한 오브", "시리우스의 우상"))
        self.assertTrue(a["ok"])
        self.assertEqual(a["level"], "ok")
        self.assertEqual(a["buy_cur"], "카오스 오브")
        self.assertEqual(a["sell_cur"], "신성한 오브")
        self.assertEqual(a["direction"], "CH → 템 → DIV")
        self.assertFalse(a["same_currency"])
        self.assertEqual(a["budgets"], [100, 200, 400])       # 카오스 프리셋 자동
        self.assertEqual(a["ch"]["wall_ch_per_item"], 1.1)
        self.assertEqual(a["ch"]["wall_stock"], 300)
        # 11.10카 1위 벽 앞 1틱: 100카 → 9개 (100/9 = 11.11카 > 11.10카)
        o = a["primary_by_budget"][100]
        self.assertEqual((o["items"], o["div_cost"]), (9, 100))
        self.assertEqual(o["budget_cur"], "카오스 오브")
        self.assertEqual(o["budget_unit"], "카")
        self.assertEqual(o["ratio_label"], "11.11:1")
        self.assertAlmostEqual(o["sell_per_item"], 1.10, places=6)
        self.assertAlmostEqual(o["chaos_per_item"], 100 / 9, places=3)
        self.assertAlmostEqual(o["profit_buy"], 32.363, places=3)
        self.assertAlmostEqual(o["profit_div"], 2.4206, places=3)
        self.assertAlmostEqual(o["profit_sell"], 2.4206, places=3)
        self.assertAlmostEqual(o["roi_pct"], 32.36, places=2)
        self.assertAlmostEqual(o["effective_rate_chaos_per_div"], 10.101, places=2)
        # 골드: 9개×시리우스의 우상(1,000) + 9×1.10D×신성한 오브(800) = 16,920
        self.assertEqual(o["gold_est"], 9 * 1000 + int(round(9 * 1.10 * 800)))
        self.assertAlmostEqual(o["profit_per_10k_gold"], 19.127, places=2)
        self.assertEqual(a["gold_note"],
                         "환전 골드 100카 16,920 (+19.13카) · 200카 33,840 (+19.13카) · "
                         "400카 67,680 (+19.13카) · 괄호=1만골드당 수익")
        self.assertIn("실질 1D=10.09카 (시장 13.37카)", a["notes"])
        self.assertEqual(a["banner_lines"][0], "DIV 확정: 1.1D (벽 300개) | 1D=13.37카")
        self.assertEqual(a["banner_lines"][1],
                         "100카: 9←100카 (11.11:1, +32.4% / +32.36카 · +2.42D)")
        # 1위 제치기 요약 — 1위 벽(11.10카)이 곧 콘크리트 벽이라 라벨과 함께 압축 요약
        self.assertEqual(a["beat_top"]["wall_ratio"], "11.1:1")
        self.assertTrue(a["beat_top"]["matches_primary"])
        self.assertEqual(a["banner_lines"][-1],
                         "1위(11.1카) 제치기 = 콘크리트 벽 11.1:1 앞: 100카 9개←100카 (11.11:1, +32.4%) · "
                         "200카 18개←200카 (11.11:1, +32.4%) · 400카 36개←400카 (11.11:1, +32.4%)")
        self.assertEqual(a["box_lines"][0], "콘크리트 벽 11.1:1 (250개) 앞")
        # 골드 강조 박스도 카오스 단위로
        gb = format_maker_gold_box(a)
        self.assertEqual(gb["head"], "골드  100카 16,920 (+19.13카)")
        self.assertEqual(gb["subs"], ["200카 33,840 (+19.13카)", "400카 67,680 (+19.13카)",
                                        "괄호 = 1만골드당 수익"])

    def test_ch_to_jeolsa_omen_to_ch_same_currency_no_rate(self):
        div = [("84.50:1", 120)]   # 매수 대기: 카오스 오브 ← 절사의 징조 (84.50카/개)
        ch = [("94.50:1", 500)]    # 즉각 매도벽: 카오스 오브 ← 절사의 징조 (94.50카/개)
        a = mc.analyze_maker(div, ch, None, budgets=(1000, 2000),
                             div_meta=CaptureMeta("카오스 오브", "절사의 징조"),
                             ch_meta=CaptureMeta("카오스 오브", "절사의 징조"))
        self.assertTrue(a["ok"])
        self.assertEqual(a["level"], "ok")            # 같은 화폐 → 환율 없이도 ok
        self.assertTrue(a["rate_ok"])
        self.assertTrue(a["same_currency"])
        self.assertEqual(a["direction"], "CH → 템 → CH")
        self.assertEqual(a["warnings"], [])
        o = a["primary_by_budget"][1000]
        self.assertEqual((o["items"], o["div_cost"]), (11, 1000))   # floor(1000/84.5)=11
        self.assertEqual(o["ratio_label"], "90.91:1")
        # 환율 무관 순수 차익: 11×94.5 - 1000 = 39.5카
        self.assertAlmostEqual(o["profit_buy"], 39.5, places=4)
        self.assertAlmostEqual(o["profit_chaos"], 39.5, places=4)
        self.assertIsNone(o["profit_div"])                           # 환율 없이 DIV 환산 없음
        self.assertAlmostEqual(o["roi_pct"], 3.95, places=2)
        self.assertEqual(o["gold_est"], 11 * 800 + int(round(11 * 94.50 * 160)))   # 175,120
        self.assertAlmostEqual(o["profit_per_10k_gold"], 2.256, places=2)
        self.assertEqual(a["banner_lines"][0],
                         "CH 확정: 94.5카 (벽 500개) | 동일 화폐(카) — 환율 불필요")
        self.assertEqual(a["banner_lines"][1],
                         "1000카: 11←1000카 (90.91:1, +4.0% / +39.50카)")
        # budgets=None 이면 카오스 프리셋 자동 · F3 메타가 없으면 기존 호환 기본 CH
        b = mc.analyze_maker(div, ch, None, div_meta=CaptureMeta("카오스 오브", "절사의 징조"))
        self.assertEqual(b["budgets"], [100, 200, 400])
        self.assertEqual(b["sell_cur"], "카오스 오브")
        self.assertTrue(b["same_currency"])

    def test_exalted_buy_default_budget_and_div_ex_rate(self):
        div = [("10:1", 500)]      # 엑잘티드 오브 ← 시리우스의 우상 : 10엑/개
        ch = [("0.10:1", 300)]     # 신성한 오브 ← 시리우스의 우상 : 0.10D/개
        a = mc.analyze_maker(div, ch, None,
                             div_meta=CaptureMeta("엑잘티드 오브", "시리우스의 우상"),
                             ch_meta=CaptureMeta("신성한 오브", "시리우스의 우상"),
                             rate_div_ex=190)
        self.assertEqual(a["level"], "ok")
        self.assertEqual(a["direction"], "EX → 템 → DIV")
        self.assertEqual(a["budgets"], [1000, 2000, 5000])   # 엑잘티드 폴백 프리셋
        o = a["primary_by_budget"][1000]
        self.assertEqual((o["items"], o["ratio_label"], o["budget_unit"]), (99, "10.10:1", "엑"))
        self.assertAlmostEqual(o["profit_buy"], 881.0, places=2)   # 99×(19엑-1000/99엑)
        self.assertAlmostEqual(o["profit_div"], 4.6368, places=3)  # 881엑 ÷ 190엑/D
        self.assertAlmostEqual(o["roi_pct"], 88.1, places=1)
        self.assertEqual(a["banner_lines"][0], "DIV 확정: 0.1D (벽 300개) | 1D=190.00엑")

    def test_item_mismatch_and_missing_base_currency_blocked(self):
        # 품목 불일치
        a = mc.analyze_maker([("11.10:1", 250)], [("1.10:1", 300)], 13.37,
                             div_meta=CaptureMeta("카오스 오브", "시리우스의 우상"),
                             ch_meta=CaptureMeta("신성한 오브", "절사의 징조"))
        self.assertFalse(a["ok"])
        self.assertEqual(a["level"], "blocked")
        self.assertEqual(a["walls"], [])
        self.assertEqual(a["primary_by_budget"], {})
        self.assertIn("품목 불일치", a["warnings"][0])
        self.assertIn("시리우스의 우상", a["warnings"][0])
        self.assertIn("절사의 징조", a["warnings"][0])
        self.assertTrue(a["banner_lines"][0].startswith("⚠"))
        # 기축 화폐 미검출 (라벨 양쪽 모두 일반 템)
        b = mc.analyze_maker([("11.10:1", 250)], [("1.10:1", 300)], 13.37,
                             div_meta=CaptureMeta("그루스트의 우상", "승리의 운명"))
        self.assertEqual(b["level"], "blocked")
        self.assertFalse(b["ok"])
        self.assertIn("매수 대기(F2)", b["warnings"][0])
        self.assertIn("기축 화폐", b["warnings"][0])
        # 화폐끼리 교환 창(F3 라벨 양쪽 다 화폐)
        c = mc.analyze_maker([("11.10:1", 250)], [("1.10:1", 300)], 13.37,
                             div_meta=CaptureMeta("카오스 오브", "시리우스의 우상"),
                             ch_meta=CaptureMeta("신성한 오브", "카오스 오브"))
        self.assertEqual(c["level"], "blocked")
        self.assertIn("즉각 매도(F3)", c["warnings"][0])
        # 명시 화폐 인자 검증
        d = mc.analyze_maker([("11.10:1", 250)], [("1.10:1", 300)], 13.37, buy_cur="그루스트의 우상")
        self.assertEqual(d["level"], "blocked")
        self.assertIn("매수 화폐 확인 필요", d["warnings"][0])
        # blocked 경로에서도 불량 budgets 에 예외를 던지지 않는다
        e = mc.analyze_maker([], [], "abc", budgets="abc",
                             div_meta=CaptureMeta("그루스트의 우상", "승리의 운명"))
        self.assertEqual(e["level"], "blocked")
        self.assertEqual(e["budgets"], [])


class TestBeatCurrentTop(unittest.TestCase):
    """주인님 추가 요청 — '현재 1위를 제치려면 얼마에 걸어야 하는지' (엄격 제치기)."""

    def test_strict_front_items_never_ties(self):
        self.assertEqual(mc.strict_front_items(5, 5.0), 24)          # 25 동률 → 24
        self.assertEqual(mc.strict_front_items(5, 1.2), 5)           # front_items 는 6 동률이지만 엄격 제치기는 5
        self.assertEqual(mc.front_items(5, 1.2), (6, True))
        self.assertEqual(mc.strict_front_items(5, 1.1), 5)           # 5.5 → floor 5
        self.assertEqual(mc.strict_front_items(100, 1 / 11.10), 9)   # 9.009 → 9
        self.assertIsNone(mc.strict_front_items(1, 0.5))
        self.assertIsNone(mc.strict_front_items(5, 0))

    def test_beat_top_skips_thin_and_labels_vs_concrete_wall(self):
        # 승리의 운명: 맨 위 1:4.5 (2개, 얇음) = 현재 1위 / 콘크리트 벽은 1:5 (84개)
        a = mc.analyze_maker(VICTORY_FATE_DIV, VICTORY_FATE_CH, VICTORY_FATE_RATE)
        bt = a["beat_top"]
        self.assertEqual(bt["wall_ratio"], "1:4.5")
        self.assertEqual(bt["wall_stock"], 2)
        self.assertTrue(bt["is_skipped_thin"])
        self.assertFalse(bt["same_as_primary"])
        self.assertFalse(bt["matches_primary"])
        b5 = bt["by_budget"][5]
        self.assertEqual(b5["items"], 22)              # floor(5×4.5)=22 → 4.40:1 (1:4.5 보다 엄격히 높은 단가)
        self.assertEqual(b5["ratio_label"], "4.40:1")
        self.assertAlmostEqual(b5["roi_pct"], 25.93, places=1)
        self.assertEqual(a["primary_by_budget"][5]["items"], 24)    # 콘크리트 벽 앞은 다른 숫자
        self.assertEqual(a["box_lines"][0], "콘크리트 벽 1:5 (84개) 앞")
        self.assertEqual(a["box_lines"][4],
                         "1위(0.22D) 제치기 5D: 22개←5D (4.40:1, +25.9% / +1.30D)")
        self.assertEqual(a["banner_lines"][1], "5D: 24←5D (4.80:1, +37.4% / +1.87D)")
        self.assertIn("1위(0.22D) 제치기 5D: 22개←5D (4.40:1, +25.9% / +1.30D)", a["banner_lines"])

    def test_beat_top_deficit_wording(self):
        # 코마키의 피 약병: 1위 1:1.1(10개, 얇음) 제치기 5D = 5←5D (1.00:1) → 이미 적자
        a = mc.analyze_maker(KOMAKI_DIV, KOMAKI_CH, KOMAKI_RATE)
        bt = a["beat_top"]
        self.assertEqual(bt["wall_ratio"], "1:1.1")
        b5 = bt["by_budget"][5]
        self.assertEqual((b5["items"], b5["ratio_label"]), (5, "1.00:1"))
        self.assertAlmostEqual(b5["roi_pct"], -7.78, places=1)
        self.assertIn("1위(0.91D) 제치면 적자(-7.8%) 5D: 5개←5D (1.00:1, -7.8% / -0.39D)",
                      a["banner_lines"])
        # 콘크리트 벽 앞(1:1.2)은 흑자 — 두 숫자가 섞이지 않는다
        self.assertEqual(a["primary_by_budget"][5]["items"], 6)
        self.assertGreater(a["primary_by_budget"][5]["roi_pct"], 0)

    def test_beat_top_strict_differs_from_tie_tolerant_wall(self):
        # 1위 = 콘크리트 벽 1:1.2 (252개) 이고 앞줄이 없는 경우: 동률 허용 벽은 6←5D(1.20:1),
        # 1위 엄격 제치기는 5←5D(1.00:1) → 라벨과 숫자를 분리하고 5D 는 적자로 표시한다
        a = mc.analyze_maker([(1, 1.20, 252)], [(16, 1, 1000)], 17.35)
        self.assertTrue(a["beat_top"]["same_as_primary"])
        self.assertFalse(a["beat_top"]["matches_primary"])
        self.assertEqual(a["primary_by_budget"][5]["items"], 6)
        self.assertTrue(a["primary_by_budget"][5]["tie_wall"])
        self.assertEqual(a["beat_top"]["by_budget"][5]["items"], 5)
        self.assertEqual(a["beat_top"]["by_budget"][10]["items"], 11)
        self.assertIn("1위(0.83D) 제치면 적자(-7.8%) 5D: 5개←5D (1.00:1, -7.8% / -0.39D)",
                      a["banner_lines"])
        self.assertIn("1위(0.83D) 제치기 10D: 11개←10D (1.10:1, +1.4% / +0.14D)",
                      a["banner_lines"])
        self.assertEqual(a["box_lines"][0], "콘크리트 벽 1:1.2 (252개) 앞")

    def test_beat_top_compact_when_identical_to_concrete_wall(self):
        # 치명적인 운명: 1위 1:5 == 콘크리트 벽 → 숫자가 같으므로 라벨 붙인 압축 요약 한 줄
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE)
        self.assertTrue(a["beat_top"]["matches_primary"])
        self.assertEqual(a["banner_lines"][-1],
                         "1위(0.2D) 제치기 = 콘크리트 벽 1:5 앞: 5D 24개←5D (4.80:1, +39.9%) · "
                         "10D 49개←10D (4.90:1, +42.8%) · 20D 99개←20D (4.95:1, +44.2%)")
        self.assertEqual(a["box_lines"][0], "콘크리트 벽 1:5 (141개) 앞")
        # 레거시 예산 행은 그대로
        self.assertEqual(a["banner_lines"][1], "5D: 24←5D (4.80:1, +39.9% / +1.99D)")

    def test_capture_record_carries_beat_top(self):
        a = mc.analyze_maker(VICTORY_FATE_DIV, VICTORY_FATE_CH, VICTORY_FATE_RATE, item_note="승리의 운명")
        rec = mc.build_capture_record(a, timestamp="2026-12-30T10:00:00+09:00")
        self.assertEqual(rec["direction"], "DIV → 템 → CH")
        self.assertEqual(rec["beat_top"]["wall_ratio"], "1:4.5")
        self.assertTrue(rec["beat_top"]["is_skipped_thin"])
        opt5 = rec["beat_top"]["options"][0]
        self.assertEqual((opt5["items"], opt5["ratio_label"], opt5["budget_unit"]), (22, "4.40:1", "D"))
        line = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
        self.assertNotIn("\n", line)


class TestMakerBoxColorHierarchy(unittest.TestCase):
    """[낚시] 액션 박스 색상 계층 — roi_color · tokenize_maker_line · build_maker_box_view (Tk 없이)."""

    def test_roi_color_thresholds(self):
        from overlay import roi_color
        self.assertEqual(roi_color(15.0), "#34D399")
        self.assertEqual(roi_color(99.9), "#34D399")
        self.assertEqual(roi_color(14.99), "#A3E635")
        self.assertEqual(roi_color(5.0), "#A3E635")
        self.assertEqual(roi_color(4.99), "#CBD5E1")
        self.assertEqual(roi_color(0.0), "#CBD5E1")
        self.assertEqual(roi_color(-0.01), "#F87171")
        self.assertEqual(roi_color(None), "#94A3B8")      # 수익률 미상 → 보조 회색

    def test_tokenize_budget_line_colors(self):
        from overlay import tokenize_maker_line
        line = "5D: 24←5D (4.80:1, +39.9% / +1.99D)"
        toks = tokenize_maker_line(line)
        self.assertEqual("".join(t for t, _ in toks), line)
        self.assertEqual(toks[0], ("5D: 24←5D", "main"))   # 예산+주문 = 흰색 굵게
        self.assertIn((" (", "muted"), toks)
        self.assertIn(("4.80:1", "muted"), toks)         # 비율 = 연회색
        self.assertIn(("+39.9%", "roi_hi"), toks)        # 15%↑ 에메랄드
        self.assertIn(("+1.99D", "roi_hi"), toks)

    def test_tokenize_ch_profit_tail_muted_div_extra(self):
        from overlay import tokenize_maker_line
        line = "100카: 7←100카 (14.29:1, +2.9% / +2.90카 · +0.20D)"
        toks = tokenize_maker_line(line)
        self.assertEqual("".join(t for t, _ in toks), line)
        self.assertEqual(toks[0], ("100카: 7←100카", "main"))
        self.assertIn(("+2.9%", "roi_low"), toks)        # 0~5% 차분한 회백
        self.assertIn(("+2.90카", "roi_low"), toks)      # 핵심 수익 숫자
        self.assertIn((" · +0.20D", "muted"), toks)      # D 병기 꼬리는 연회색

    def test_tokenize_next_wall_and_deficit_beat(self):
        from overlay import tokenize_maker_line
        nxt = "다음 벽 1:5.5 · 5D: 27←5D (5.40:1, +57.3% / +2.87D)"
        toks = tokenize_maker_line(nxt)
        self.assertEqual("".join(t for t, _ in toks), nxt)
        self.assertEqual(toks[:2], [("다음 벽 1:5.5", "muted"), (" · ", "muted")])
        self.assertIn(("5.40:1", "muted"), toks)
        self.assertIn(("+57.3%", "roi_hi"), toks)
        self.assertIn(("+2.87D", "roi_hi"), toks)

        d = "1위(0.91D) 제치면 적자(-7.8%) 5D: 5개←5D (1.00:1, -7.8% / -0.39D)"
        toks = tokenize_maker_line(d)
        self.assertEqual("".join(t for t, _ in toks), d)
        self.assertEqual(toks[0], ("1위(0.91D) 제치면 적자(", "deficit"))
        self.assertEqual([t for t, g in toks if g == "roi_neg"], ["-7.8%", "-7.8%", "-0.39D"])
        self.assertIn(("5D: 5개←5D", "main"), toks)

    def test_tokenize_plain_and_warn_lines(self):
        from overlay import tokenize_maker_line
        self.assertEqual(tokenize_maker_line("5D: —"), [("5D: —", "main")])
        self.assertEqual(tokenize_maker_line("⚠ 환율 미확정"), [("⚠ 환율 미확정", "warn")])
        self.assertEqual(tokenize_maker_line(""), [])

    def test_build_box_view_compresses_identical_beat_top(self):
        import overlay
        a = mc.analyze_maker(FATAL_FATE_DIV, FATAL_FATE_CH, FATAL_FATE_RATE)
        self.assertTrue(a["beat_top"]["matches_primary"])
        banner_before, box_before = list(a["banner_lines"]), list(a["box_lines"])
        view = overlay.build_maker_box_view(a)
        # 긴 반복 줄은 짧은 민트 확인 한 줄로 압축
        self.assertEqual(view[-1], overlay.MAKER_SAME_LINE)
        self.assertFalse(any(l.startswith("1위(") for l in view))
        self.assertEqual(view[:-1], box_before[:-1])
        self.assertIn("5D: 24←5D (4.80:1, +39.9% / +1.99D)", view)
        # maker_calc 원본 banner_lines·box_lines 는 불변
        self.assertEqual(a["banner_lines"], banner_before)
        self.assertEqual(a["box_lines"], box_before)
        self.assertIn("1위(0.2D) 제치기 = 콘크리트 벽 1:5 앞:", box_before[-1])
        # 확인 줄은 민트 한 색으로 토큰화
        self.assertEqual(overlay.tokenize_maker_line(view[-1]),
                         [(overlay.MAKER_SAME_LINE, "same")])
        self.assertEqual(overlay.MAKER_TEXT_TAG_STYLE["same"][0], "#5EEAD4")
        # 모든 표시 줄은 토큰을 이어 붙이면 원문 그대로
        for line in view:
            self.assertEqual("".join(t for t, _ in overlay.tokenize_maker_line(line)), line)

    def test_build_box_view_keeps_beat_lines_when_different(self):
        import overlay
        a = mc.analyze_maker(KOMAKI_DIV, KOMAKI_CH, KOMAKI_RATE)
        self.assertFalse(a["beat_top"]["matches_primary"])
        view = overlay.build_maker_box_view(a)
        self.assertNotIn(overlay.MAKER_SAME_LINE, view)
        beats = [l for l in view if l.startswith("1위(")]
        self.assertEqual(beats, [l for l in a["box_lines"] if l.startswith("1위(")])
        self.assertTrue(beats)
        for line in view:
            toks = overlay.tokenize_maker_line(line)
            self.assertEqual("".join(t for t, _ in toks), line)
            if "제치면 적자" in line:
                self.assertIn("roi_neg", [g for _, g in toks])

    def test_build_box_view_victory_per_budget_beat_lines_stay(self):
        import overlay
        a = mc.analyze_maker(VICTORY_FATE_DIV, VICTORY_FATE_CH, VICTORY_FATE_RATE)
        view = overlay.build_maker_box_view(a)
        beats = [l for l in view if l.startswith("1위(")]
        self.assertEqual(len(beats), len(a["budgets"]))
        self.assertIn("roi_hi", [g for _, g in overlay.tokenize_maker_line(beats[0])])
        self.assertEqual(overlay.build_maker_box_view(None), [])


class TestManualBuyPrice(unittest.TestCase):
    """[낚시] 내 단가(수동 매수 체결 단가) 재계산 — 실제 체결한 단가로 다시 계산."""

    # 완벽한 철 룬: 매수 대기 카오스 오브 ← 완벽한 철 룬 (26:1 · 25.5:1), 즉각 매도벽 신성한 오브 ← 완벽한 철 룬 2.5:1
    RUNE_DIV = [("26:1", 40), ("25.5:1", 300)]
    RUNE_CH = [("2.5:1", 300)]
    RUNE_META_DIV = CaptureMeta("카오스 오브", "완벽한 철 룬")
    RUNE_META_CH = CaptureMeta("신성한 오브", "완벽한 철 룬")
    RUNE_RATE = 14.45

    def _rune(self, manual=None, ch=None, rate=RUNE_RATE):
        return mc.analyze_maker(
            self.RUNE_DIV, self.RUNE_CH if ch is None else ch, rate,
            div_meta=self.RUNE_META_DIV, ch_meta=self.RUNE_META_CH,
            manual_buy_price=manual)

    def test_ch_to_div_manual_25_5_and_26_0(self):
        a = self._rune(25.5)
        self.assertEqual(a["level"], "ok")
        self.assertEqual((a["buy_cur"], a["sell_cur"]), ("카오스 오브", "신성한 오브"))
        self.assertEqual(a["budgets"], [100, 200, 400])
        m = a["manual"]
        self.assertTrue(m["ok"])
        self.assertEqual(m["price"], 25.5)
        self.assertEqual(m["price_text"], "25.5카")
        self.assertAlmostEqual(m["sell_in_buy"], 36.125, places=4)     # 2.5D × 14.45
        self.assertAlmostEqual(m["profit_per_item"], 10.625, places=4)
        self.assertAlmostEqual(m["roi_pct"], 41.67, places=2)
        self.assertEqual(m["headline"], "내 단가 25.5카: 개당 +10.63카 (+41.7%)")
        self.assertAlmostEqual(m["effective_rate_chaos_per_div"], 10.2, places=4)  # 25.5 / 2.5
        self.assertIn("내 단가 기준 실질 1D=10.20카 (시장 14.45카)", a["notes"])

        # 예산 프리셋 100/200/400카 — 체결 가능 정수 수량 floor(예산 / 내 단가)
        b100 = m["by_budget"][100]
        self.assertEqual(b100["items"], 3)                              # floor(100/25.5)
        self.assertAlmostEqual(b100["cost"], 76.5, places=4)
        self.assertAlmostEqual(b100["profit_buy"], 31.875, places=4)
        self.assertAlmostEqual(b100["roi_pct"], 41.67, places=2)
        self.assertEqual(b100["gold_est"], 3 * 1500 + int(round(3 * 2.5 * 800)))   # 10,500
        self.assertAlmostEqual(b100["profit_per_10k_gold"], 30.357, places=2)
        self.assertEqual(m["by_budget"][200]["items"], 7)              # floor(200/25.5)
        self.assertEqual(m["by_budget"][400]["items"], 15)             # floor(400/25.5)

        # 액션 박스 맨 위 + 배너 첫줄(제목) 다음에 내 단가 줄이 끼어든다
        self.assertEqual(a["box_lines"][0], m["headline"])
        self.assertEqual(a["box_lines"][1],
                         "내 단가 100카: 3개 → +31.88카 (+41.7%) · 골드 10,500 (+30.36카)")
        self.assertEqual(a["box_lines"][2],
                         "내 단가 200카: 7개 → +74.38카 (+41.7%) · 골드 24,500 (+30.36카)")
        self.assertEqual(a["box_lines"][3],
                         "내 단가 400카: 15개 → +159.38카 (+41.7%) · 골드 52,500 (+30.36카)")
        # 원본 벽 기준 줄은 그대로 아래에 이어진다
        self.assertTrue(a["box_lines"][4].startswith("콘크리트 벽"))
        self.assertEqual(a["banner_lines"][0], "DIV 확정: 2.5D (벽 300개) | 1D=14.45카")
        self.assertEqual(a["banner_lines"][1], m["headline"])

        # 26.0카 — 정확한 계산 (36.125-26)/26 = 38.94% → 표시 +38.9%
        a26 = self._rune(26.0)
        m26 = a26["manual"]
        self.assertAlmostEqual(m26["profit_per_item"], 10.125, places=4)
        self.assertAlmostEqual(m26["roi_pct"], 38.94, places=2)
        self.assertEqual(m26["headline"], "내 단가 26.0카: 개당 +10.13카 (+38.9%)")

        # 별도 순수 함수 evaluate_manual_buy_price(analysis, manual_price) 도 같은 결과
        base = self._rune(None)
        ev = mc.evaluate_manual_buy_price(base, 25.5)
        self.assertEqual(ev["headline"], m["headline"])
        self.assertEqual(ev["by_budget"][100]["items"], 3)
        self.assertIsNone(base["manual"])

    def test_ch_to_ch_same_currency_no_rate(self):
        div = [("84.50:1", 120)]   # 카오스 오브 ← 절사의 징조
        ch = [("94.50:1", 500)]    # 카오스 오브 ← 절사의 징조
        a = mc.analyze_maker(div, ch, None, budgets=(1000, 2000),
                             div_meta=CaptureMeta("카오스 오브", "절사의 징조"),
                             ch_meta=CaptureMeta("카오스 오브", "절사의 징조"),
                             manual_buy_price=84.5)
        self.assertTrue(a["same_currency"])
        self.assertEqual(a["level"], "ok")
        m = a["manual"]
        self.assertTrue(m["ok"])
        # 환율 없이 순수 차익: 94.5 - 84.5 = 10카
        self.assertAlmostEqual(m["profit_per_item"], 10.0, places=4)
        self.assertAlmostEqual(m["roi_pct"], 11.83, places=2)
        self.assertEqual(m["headline"], "내 단가 84.5카: 개당 +10.00카 (+11.8%)")
        self.assertIsNone(m["effective_rate_chaos_per_div"])
        self.assertFalse(any("실질" in n for n in a["notes"]))
        b1000 = m["by_budget"][1000]
        self.assertEqual(b1000["items"], 11)                        # floor(1000/84.5)
        self.assertAlmostEqual(b1000["cost"], 929.5, places=4)
        self.assertAlmostEqual(b1000["profit_buy"], 110.0, places=4)
        self.assertAlmostEqual(b1000["roi_pct"], 11.83, places=2)
        self.assertEqual(b1000["gold_est"], 175_120)                # 기존 옵션과 같은 골드 (11개)
        self.assertAlmostEqual(b1000["profit_per_10k_gold"], 6.281, places=2)
        self.assertEqual(m["by_budget"][2000]["items"], 23)
        self.assertEqual(a["box_lines"][0], m["headline"])
        self.assertEqual(a["box_lines"][1],
                         "내 단가 1000카: 11개 → +110.00카 (+11.8%) · 골드 175,120 (+6.28카)")

    def test_deficit_manual_price_red(self):
        from overlay import tokenize_maker_line
        # 매도벽 1.67D × 14.45 = 24.13카 < 내 단가 25.5카 → 적자
        a = self._rune(25.5, ch=[("1.67:1", 300)])
        m = a["manual"]
        self.assertTrue(m["ok"])
        self.assertAlmostEqual(m["sell_in_buy"], 24.1315, places=4)
        self.assertAlmostEqual(m["profit_per_item"], -1.3685, places=4)
        self.assertAlmostEqual(m["roi_pct"], -5.37, places=2)
        self.assertEqual(m["headline"], "내 단가 25.5카: 개당 -1.37카 (-5.4%)")
        b100 = m["by_budget"][100]
        self.assertEqual(b100["items"], 3)
        self.assertAlmostEqual(b100["profit_buy"], -4.1055, places=4)
        self.assertEqual(b100["gold_est"], 3 * 1500 + int(round(3 * 1.67 * 800)))
        self.assertLess(b100["profit_per_10k_gold"], 0)
        toks = tokenize_maker_line(m["headline"])
        self.assertEqual("".join(t for t, _ in toks), m["headline"])
        self.assertEqual(toks[0], ("내 단가 25.5카", "main"))
        self.assertEqual([t for t, g in toks if g == "roi_neg"], ["-1.37카", "-5.4%"])

    def test_invalid_manual_ignored_keeps_auto_behavior(self):
        base = self._rune(None)
        for bad in (None, 0, 0.0, -5, -0.01, "", "   ", "abc", "nan", "inf", True):
            a = self._rune(bad)
            self.assertIsNone(a["manual"], f"bad={bad!r}")
            self.assertEqual(a["box_lines"], base["box_lines"], f"bad={bad!r}")
            self.assertEqual(a["banner_lines"], base["banner_lines"], f"bad={bad!r}")
            self.assertEqual(a["notes"], base["notes"], f"bad={bad!r}")
        self.assertEqual(mc.parse_manual_price("25.5"), 25.5)
        self.assertEqual(mc.parse_manual_price(" 1,025.5 "), 1025.5)
        self.assertEqual(mc.parse_manual_price("25"), 25.0)
        for bad in (None, "", " ", "0", "-3", "abc", "nan", "inf", True, 0, -1):
            self.assertIsNone(mc.parse_manual_price(bad), f"bad={bad!r}")
        # 기준 결과(내 단가 없음)는 기존과 동일: 박스 0번 줄은 콘크리트 벽 섹션
        self.assertTrue(base["box_lines"][0].startswith("콘크리트 벽"))
        self.assertEqual(base["banner_lines"][0], "DIV 확정: 2.5D (벽 300개) | 1D=14.45카")
        self.assertEqual(base["banner_lines"][1], "100카: 3←100카 (33.33:1, +8.4% / +8.38카 · +0.58D)")

    def test_manual_missing_rate_warns(self):
        from overlay import tokenize_maker_line
        a = self._rune(25.5, rate=None)
        self.assertEqual(a["level"], "warn")
        m = a["manual"]
        self.assertFalse(m["ok"])
        self.assertEqual(m["lines"], ["⚠ 내 단가 25.5카: 1디=카 환율 미확정 — 계산 불가"])
        self.assertEqual(a["box_lines"][0], m["lines"][0])
        self.assertEqual(tokenize_maker_line(m["lines"][0])[0][1], "warn")

    def test_overlay_manual_tokens_and_gold_box(self):
        import overlay
        a = self._rune(25.5)
        view = overlay.build_maker_box_view(a)
        self.assertEqual(view[0], "내 단가 25.5카: 개당 +10.63카 (+41.7%)")
        for line in view:
            toks = overlay.tokenize_maker_line(line)
            self.assertEqual("".join(t for t, _ in toks), line)
        head_toks = overlay.tokenize_maker_line(view[0])
        self.assertEqual(head_toks[0], ("내 단가 25.5카", "main"))
        self.assertIn(("+10.63카", "roi_hi"), head_toks)     # 15%↑ 에메랄드
        self.assertIn(("+41.7%", "roi_hi"), head_toks)
        b_toks = overlay.tokenize_maker_line(view[1])
        self.assertEqual(b_toks[0], ("내 단가 100카", "main"))
        self.assertIn(("+31.88카", "roi_hi"), b_toks)
        self.assertIn((" · 골드 10,500 (+30.36카)", "muted"), b_toks)
        # 골드 강조 박스도 내 단가 기준으로 (벽 기준 숫자와 섞지 않는다)
        gb = overlay.format_maker_gold_box(a)
        self.assertEqual(gb["head"], "골드  100카 10,500 (+30.36카)")
        self.assertEqual(gb["subs"], ["200카 24,500 (+30.36카)", "400카 52,500 (+30.36카)",
                                        "괄호 = 1만골드당 수익"])
        # [공유] 레코드에도 내 단가 결과가 실린다
        rec = mc.build_capture_record(a, item_note="완벽한 철 룬", timestamp="2026-12-30T12:00:00+09:00")
        self.assertEqual(rec["manual"]["price"], 25.5)
        self.assertEqual(rec["manual"]["headline"], "내 단가 25.5카: 개당 +10.63카 (+41.7%)")
        self.assertEqual([e["items"] for e in rec["manual"]["by_budget"]], [3, 7, 15])
        # 내 단가가 없으면 레코드 manual 은 None (기존과 동일)
        base_rec = mc.build_capture_record(self._rune(None))
        self.assertIsNone(base_rec["manual"])
        json.loads(json.dumps(rec, ensure_ascii=False))   # 직렬화 가능


if __name__ == "__main__":
    unittest.main()
