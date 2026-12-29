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
from engine import Row
from overlay import (
    CAPTURES_REL_PATH, DEFAULT_SETTINGS, append_capture_record, git_share_captures,
    parse_budgets, rollback_capture_record,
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


if __name__ == "__main__":
    unittest.main()
