"""호가창 인박스(orderbook_inbox) 검수 — 큐 담기/중복 교체/상한 15/비우기 · Markdown·JSON 포맷 ·
orderbook-inbox 브랜치 업로드(모의 HTTP) · 토큰 조회 · overlay 배선 · Alt+1 이중 표(체결 가능 거래 +
경쟁 거래) 픽셀 OCR 회귀(실사용 스크린샷).

실행: python -m unittest test_orderbook_inbox -v
"""
import base64
import inspect
import io
import json
import os
import sys
import tempfile
import types
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import orderbook_inbox as oi
from engine import CaptureMeta, Row

KST = timezone(timedelta(hours=9))

# Alt+1 이중 표 OCR 회귀용 실사용 스크린샷 (2026-12-30 19:18 · 2048x1152 = 2560x1440 의 0.8배)
# — git 에는 커밋하지 않는다. 워크스페이스에 있으면 그대로 쓰고, 없으면 그 테스트만 건너뜀.
USER_SCREENSHOT_NAME = "photo-a6bad0bd2cba4366a7ae29b0a19f7b4c.jpg"


def _find_user_screenshot():
    cands = []
    env = os.environ.get("DIVCHECK_DUAL_SCREENSHOT")
    if env:
        cands.append(Path(env))
    here = Path(__file__).resolve()
    if len(here.parents) > 5:
        cands.append(here.parents[5] / "attachments" / "2026-12-30" / USER_SCREENSHOT_NAME)
    for p in cands:
        if p.is_file():
            return p
    return None


# 사용자 스크린샷 실제 값 (픽셀에서 직접 확인: 첨부 사진 2048x1152)
USER_FEASIBLE = [("1:10", 131), ("1:10.50", 2), ("1:11", 77), ("1:12", 103),
                 ("1:12.50", 4), ("<1:12.50", 496)]
USER_COMPETING = [("1:9", 432), ("1:7", 623), ("1:6", 414), ("1:5", 505),
                  ("1:4.50", 81), (">1:4.50", 288)]

# Alt+1 이중 표 OCR 회귀용 실사용 **1440p 원본 픽셀** 캡처 (2026-12-30 20:25 · 315x552 = 2560x1440 픽셀 그대로,
# 글자 높이 17px · 팝업 바깥 배경 숫자까지 포함된 사용자 크롭)
# — git 에는 커밋하지 않는다. 워크스페이스에 있으면 그대로 쓰고, 없으면 그 테스트만 건너뜀.
USER_SCREENSHOT_1440_NAME = "photo-d90828a083df42b18a657aa6f92541c2.jpg"


def _find_user_screenshot_1440():
    cands = []
    for env_name in ("DIVCHECK_DUAL_SCREENSHOT_1440", "DIVCHECK_DUAL_SCREENSHOT_1440P",
                     "DIVCHECK_DUAL_SCREENSHOT"):
        env = os.environ.get(env_name)
        if env:
            cands.append(Path(env))
    here = Path(__file__).resolve()
    if len(here.parents) > 5:
        cands.append(here.parents[5] / "attachments" / "2026-12-30" / USER_SCREENSHOT_1440_NAME)
    for p in cands:
        if p.is_file():
            return p
    return None


# 1440p 원본 픽셀 스크린샷 실제 값 (카오스 오브 ← 균열석 · 픽셀에서 직접 확인: 첨부 사진 315x552)
# — 2026-12-30 20:23 업로드 분에서 아래 표 3→8 오독 (`13`→`18`·`13.38`→`18.88`·`13.40`→`18.40`)과
#   헤더·배경 잡음 행(`4:4 (미확인)`)이 났던 바로 그 화면.
USER_1440_FEASIBLE = [("12:1", 120), ("11.50:1", 46), ("11.25:1", 450), ("11:1", 2211),
                      ("10:1", 240), ("<10:1", 1558)]
USER_1440_COMPETING = [("12.50:1", 4), ("12.90:1", 290), ("13:1", 325), ("13.38:1", 8),
                       ("13.40:1", 70), (">13.40:1", 1301)]


def ts(y, m, d, H, M):
    return datetime(y, m, d, H, M, tzinfo=KST).timestamp()


NOW = ts(2026, 12, 30, 19, 20)
CAP1 = ts(2026, 12, 30, 19, 18)


def meta(req, hold, at=CAP1):
    return CaptureMeta(request_item=req, hold_item=hold, captured_at=at)


def ask_snap(item="절사의 징조", cur="신성한 오브", rows=None, at=CAP1):
    if rows is None:
        rows = [Row(1, 7.45, 200), Row(1, 7.5, 1136), Row(1, 7.57, 21)]
    return oi.build_snapshot(rows, meta(item, cur, at), market_rates=None, fees_table={})


def bid_snap(item="절사의 징조", cur="신성한 오브", rows=None, at=CAP1):
    if rows is None:
        rows = [Row(1, 7.40, 592), Row(1, 7.35, 397), Row(1, 7.33, 5786)]
    return oi.build_snapshot(rows, meta(cur, item, at), market_rates=None, fees_table={})


class TestFormatting(unittest.TestCase):
    def test_classify_pair_direction(self):
        # 템 ← 화폐: 체결 가능 = 매도벽(ask)
        self.assertEqual(oi.classify_pair("절사의 징조", "신성한 오브"), ("ask", "절사의 징조", "신성한 오브"))
        # 화폐 ← 템: 체결 가능 = 매수벽(bid)
        self.assertEqual(oi.classify_pair("신성한 오브", "절사의 징조"), ("bid", "절사의 징조", "신성한 오브"))
        # 화폐끼리 / 라벨 못 읽음 → 방향 미상(추정 금지)
        self.assertEqual(oi.classify_pair("카오스 오브", "신성한 오브")[0], None)
        self.assertEqual(oi.classify_pair("", "")[0], None)
        # 고액 준기축(상위/완벽한)도 화폐로 인식
        self.assertEqual(oi.classify_pair("절사의 징조", "완벽한 카오스 오브"),
                         ("ask", "절사의 징조", "완벽한 카오스 오브"))

    def test_build_snapshot_ask_and_bid(self):
        s_ask = oi.build_snapshot([Row(1, 7.45, 200), Row(1, 7.5, 1136)],
                                  meta("절사의 징조", "신성한 오브"),
                                  ratio_hints=["1:7.45", "1:7.50"], fees_table={})
        self.assertEqual(s_ask.side, "ask")
        self.assertIsNone(s_ask.bid_rows)
        self.assertEqual(s_ask.ask_rows[0], {"ratio": "1:7.45", "stock": 200, "is_lt": False})
        # ratio_hints 가 원문 '1:7.50' 을 그대로 보존한다
        self.assertEqual([r["ratio"] for r in s_ask.ask_rows], ["1:7.45", "1:7.50"])
        self.assertEqual(s_ask.key(), ("절사의징조", "신성한오브"))

        s_bid = oi.build_snapshot([Row(1, 7.4, 592)], meta("신성한 오브", "절사의 징조"), fees_table={})
        self.assertEqual(s_bid.side, "bid")
        self.assertIsNone(s_bid.ask_rows)
        self.assertEqual(s_bid.key(), s_ask.key())        # 방향이 뒤집혀도 같은 종목+통화쌍 키

        # 방향을 판별하지 못하면 어느 줄에도 넣지 않는다 (unclassified_rows)
        s_unknown = oi.build_snapshot([Row(1, 7.4, 592)], meta("카오스 오브", "신성한 오브"), fees_table={})
        self.assertIsNone(s_unknown.side)
        self.assertFalse(s_unknown.has_rows)
        self.assertEqual(len(s_unknown.unclassified_rows), 1)

    def test_markdown_exact_example_format(self):
        snap = oi.OrderbookSnapshot(
            request_item="절사의 징조", hold_item="신성한 오브", captured_at=CAP1,
            ask_rows=[{"ratio": "1:7.45", "stock": 200}, {"ratio": "1:7.50", "stock": 1136},
                      {"ratio": "1:7.57", "stock": 21}],
            bid_rows=[{"ratio": "1:7.40", "stock": 592}, {"ratio": "1:7.35", "stock": 397},
                      {"ratio": "1:7.33", "stock": 5786}],
            market_rates="1디=13.62카 · 1디=12.5엑 · 1카=0.92엑",
            gold_fees={"item_name": "절사의 징조", "item_fee": 800,
                       "currency_name": "신성한 오브", "currency_fee": 800},
        )
        md = oi.format_markdown([snap], generated_at=NOW)
        expected = (
            "# 최신 호가창 묶음 (2026-12-30 19:20 KST · 1건)\n"
            "\n"
            "## 1. [절사의 징조 ← 신성한 오브] (19:18 KST)\n"
            "- 체결 가능(매도벽): 1:7.45 (200) / 1:7.50 (1,136) / 1:7.57 (21)\n"
            "- 경쟁 거래(매수벽): 1:7.40 (592) / 1:7.35 (397) / 1:7.33 (5,786)\n"
            "- 시장 비율: 1디=13.62카 · 1디=12.5엑 · 1카=0.92엑 / 골드 수수료: 받는 1개당 절사의 징조 800골드 · 신성한 오브 800골드\n"
        )
        self.assertEqual(md, expected)

    def test_missing_fields_are_literal_unknown(self):
        snap = ask_snap(rows=[Row(1, 7.45, None)])
        md = oi.format_markdown([snap], generated_at=NOW)
        lines = md.splitlines()
        self.assertEqual(lines[2], "## 1. [절사의 징조 ← 신성한 오브] (19:18 KST)")
        self.assertEqual(lines[3], "- 체결 가능(매도벽): 1:7.45 (미확인)")
        self.assertEqual(lines[4], "- 경쟁 거래(매수벽): 미확인")
        self.assertEqual(lines[5], "- 시장 비율: 미확인 / 골드 수수료: 미확인")

        # 캡처 시각·라벨까지 없으면 전부 미확인 (추정 금지)
        bare = oi.OrderbookSnapshot(ask_rows=[{"ratio": "1:7.45", "stock": 200}])
        out = oi.format_snapshot_entry(2, bare)
        self.assertEqual(out.splitlines()[0], "## 2. [미확인 ← 미확인] (미확인)")

    def test_lt_row_keeps_prefix_and_stock_comma(self):
        snap = oi.build_snapshot([Row(1, 12.5, 496, is_lt=True)],
                                 meta("절사의 징조", "신성한 오브"),
                                 ratio_hints=["1:12.50"], fees_table={})
        self.assertEqual(oi.rows_text(snap.ask_rows), "<1:12.50 (496)")

    def test_three_entries_numbering_and_title_count(self):
        snaps = [ask_snap(at=CAP1), bid_snap(item="균열석", cur="카오스 오브", at=CAP1 + 60),
                 ask_snap(item="왕 알현", cur="신성한 오브", at=CAP1 + 120)]
        md = oi.format_markdown(snaps, generated_at=NOW)
        self.assertTrue(md.startswith("# 최신 호가창 묶음 (2026-12-30 19:20 KST · 3건)\n"))
        self.assertIn("## 1. [절사의 징조 ← 신성한 오브] (19:18 KST)", md)
        self.assertIn("## 2. [카오스 오브 ← 균열석] (19:19 KST)", md)
        self.assertIn("## 3. [왕 알현 ← 신성한 오브] (19:20 KST)", md)
        self.assertEqual(md.count("\n## "), 3)

    def test_market_rates_format(self):
        rates = {"div_ex": 12.5, "div_chaos": 13.62, "chaos_ex": 0.92}
        self.assertEqual(oi.format_market_rates(rates),
                         "1디=12.5엑 · 1디=13.62카 · 1카=0.92엑")
        # 수동 우선 + (수동) 표시
        self.assertEqual(oi.format_market_rates(rates, manual_div_ex=11, manual_div_chaos=14.2),
                         "1디=11엑(수동) · 1디=14.2카(수동) · 1카=0.92엑")
        self.assertIsNone(oi.format_market_rates({}))
        self.assertIsNone(oi.format_market_rates(None))

    def test_gold_fees_lookup_real_table(self):
        gf = oi.gold_fees_for_pair("절사의 징조", "신성한 오브")
        self.assertEqual(gf["item_name"], "절사의 징조")
        self.assertEqual(gf["item_fee"], 800)             # gold_fees.json 실측값
        self.assertEqual(gf["currency_name"], "신성한 오브")
        self.assertEqual(gf["currency_fee"], 800)
        self.assertEqual(oi.format_gold_fees(gf), "받는 1개당 절사의 징조 800골드 · 신성한 오브 800골드")
        # 표에 없는 품목 → 그 항목만 미확인 (추정 금지)
        gf2 = oi.gold_fees_for_pair("절대없는품목XYZ", "신성한 오브")
        self.assertIsNone(gf2["item_fee"])
        self.assertEqual(oi.format_gold_fees(gf2), "받는 1개당 절대없는품목XYZ 미확인 · 신성한 오브 800골드")
        # 표 연동 끔({}) 이면 수수료 없음
        self.assertIsNone(oi.gold_fees_for_pair("절사의 징조", "신성한 오브", fees={})["item_fee"])
        self.assertIsNone(oi.format_gold_fees(None))

    def test_json_output_clean_and_null_for_unknown(self):
        snaps = [ask_snap(), bid_snap(item="균열석", cur="카오스 오브")]
        js = oi.format_json(snaps, generated_at=NOW)
        obj = json.loads(js)
        self.assertEqual(obj["generated_at"], "2026-12-30T19:20:00+09:00")
        self.assertEqual(obj["generated_at_kst"], "2026-12-30 19:20 KST")
        self.assertEqual(obj["count"], 2)
        first = obj["orderbooks"][0]
        self.assertEqual(first["index"], 1)
        self.assertEqual(first["pair"], "절사의 징조 ← 신성한 오브")
        self.assertEqual(first["captured_at"], "2026-12-30T19:18:00+09:00")
        self.assertEqual([r["ratio"] for r in first["asks"]], ["1:7.45", "1:7.5", "1:7.57"])
        self.assertEqual([r["stock"] for r in first["asks"]], [200, 1136, 21])
        self.assertIsNone(first["bids"])          # 읽지 못한 쪽은 null
        self.assertIsNone(first["market_rates"])
        second = obj["orderbooks"][1]
        self.assertIsNone(second["asks"])
        self.assertEqual([r["stock"] for r in second["bids"]], [592, 397, 5786])
        # '<' 행은 is_lt: true
        lt = oi.build_snapshot([Row(1, 12.5, 496, is_lt=True)], meta("a", "신성한 오브"), fees_table={})
        d = json.loads(oi.format_json([lt], generated_at=NOW))["orderbooks"][0]
        self.assertEqual(d["asks"][0], {"ratio": "1:12.5", "stock": 496, "is_lt": True})


class TestQueue(unittest.TestCase):
    def test_add_messages(self):
        q = oi.OrderbookQueue()
        r1 = q.add(ask_snap())
        self.assertTrue(r1.ok)
        self.assertEqual(r1.message, "담김 (현재 1건)")
        r2 = q.add(ask_snap(item="균열석", cur="카오스 오브"))
        self.assertEqual(r2.message, "담김 (현재 2건)")
        self.assertEqual(len(q), 2)

    def test_duplicate_pair_replaces_with_latest(self):
        q = oi.OrderbookQueue()
        q.add(ask_snap(at=CAP1))
        newer = oi.build_snapshot([Row(1, 7.40, 592)], meta("신성한 오브", "절사의 징조", at=CAP1 + 5),
                                  fees_table={})
        r = q.add(newer)
        self.assertTrue(r.ok)
        self.assertTrue(r.replaced)
        self.assertFalse(r.evicted)
        self.assertEqual(len(q), 1)
        self.assertEqual(r.message, "담김 (현재 1건)")
        # 같은 종목+통화쌍(방향이 뒤집혀도) → 최신 스냅샷으로 교체
        self.assertEqual(q.items()[0].captured_at, CAP1 + 5)
        self.assertEqual(q.items()[0].side, "bid")

    def test_replace_keeps_position(self):
        q = oi.OrderbookQueue()
        a = ask_snap(item="A")
        b = ask_snap(item="B")
        c = ask_snap(item="C")
        q.add(a); q.add(b); q.add(c)
        b2 = ask_snap(item="B", at=CAP1 + 99)
        q.add(b2)
        self.assertEqual([s.item_name for s in q.items()], ["A", "B", "C"])
        self.assertEqual(q.items()[1].captured_at, CAP1 + 99)

    def test_max_15_drops_oldest_deterministically(self):
        q = oi.OrderbookQueue()
        for i in range(1, 16):
            r = q.add(ask_snap(item=f"아이템{i}"))
            self.assertTrue(r.ok)
            self.assertFalse(r.evicted)
        self.assertEqual(len(q), 15)
        self.assertEqual(q.items()[-1].item_name, "아이템15")
        # 16번째 새 쌍 → 가장 오래된 1건(아이템1) 밀림 + 새 항목 끝에 추가
        r = q.add(ask_snap(item="아이템16"))
        self.assertTrue(r.ok)
        self.assertTrue(r.evicted)
        self.assertEqual(len(q), 15)
        self.assertEqual(r.message, "담김 (현재 15건) · 가장 오래된 1건 제외")
        names = [s.item_name for s in q.items()]
        self.assertEqual(names[0], "아이템2")
        self.assertEqual(names[-1], "아이템16")
        self.assertNotIn("아이템1", names)
        # 이미 있는 쌍은 상한에서도 밀어내지 않는다
        r2 = q.add(ask_snap(item="아이템5", at=CAP1 + 7))
        self.assertTrue(r2.replaced)
        self.assertFalse(r2.evicted)
        self.assertEqual(len(q), 15)

    def test_clear(self):
        q = oi.OrderbookQueue()
        q.add(ask_snap(item="A")); q.add(ask_snap(item="B"))
        self.assertEqual(q.clear(), 2)
        self.assertEqual(len(q), 0)
        self.assertEqual(q.clear(), 0)

    def test_rejects_without_rows_or_direction(self):
        q = oi.OrderbookQueue()
        r = q.add(None)
        self.assertFalse(r.ok)
        self.assertIn("담을 호가창 없음", r.reason)
        no_rows = oi.OrderbookSnapshot(request_item="절사의 징조", hold_item="신성한 오브")
        r2 = q.add(no_rows)
        self.assertFalse(r2.ok)
        self.assertIn("비율 행을 읽지 못했어요", r2.reason)
        unk = oi.build_snapshot([Row(1, 7.4, 592)], meta("카오스 오브", "신성한 오브"), fees_table={})
        r3 = q.add(unk)
        self.assertFalse(r3.ok)
        self.assertIn("방향을 판별할 수 없어요", r3.reason)
        self.assertEqual(len(q), 0)          # 거부 시 큐 유지


# ---------------------------------------------------------------------------
# 업로드 (모의 GitHub Contents API)
# ---------------------------------------------------------------------------

class FakeGitHub:
    """최소 GitHub Contents API 서버 흉내. 호출 기록을 남긴다."""

    def __init__(self, *, branch_exists=True, existing_files=None, put_status=200,
                 branch_create_status=201):
        self.branch_exists = branch_exists
        self.files = dict(existing_files or {})   # path -> sha
        self.put_status = put_status
        self.branch_create_status = branch_create_status
        self.calls = []                            # (method, path, payload, headers)
        self.uploads = {}                          # path -> decoded text

    def __call__(self, method, url, headers, body, timeout):
        path = url.split("api.github.com", 1)[1]
        payload = json.loads(body.decode("utf-8")) if body else None
        self.calls.append((method, path, payload, headers))
        p = path.split("?", 1)[0]
        if method == "GET" and p == f"/repos/{oi.INBOX_REPO}/branches/{oi.INBOX_BRANCH}":
            if self.branch_exists:
                return 200, {"name": oi.INBOX_BRANCH, "commit": {"sha": "b"}}
            return 404, {"message": "Branch not found"}
        if method == "GET" and p == f"/repos/{oi.INBOX_REPO}/git/ref/heads/main":
            return 200, {"ref": "refs/heads/main", "object": {"sha": "main-sha"}}
        if method == "POST" and p == f"/repos/{oi.INBOX_REPO}/git/refs":
            self.branch_exists = True
            return self.branch_create_status, {"ref": payload["ref"], "object": {"sha": payload["sha"]}}
        if method == "GET" and p.startswith(f"/repos/{oi.INBOX_REPO}/contents/"):
            name = p.rsplit("/", 1)[-1]
            if name in self.files:
                return 200, {"name": name, "sha": self.files[name]}
            return 404, {"message": "Not Found"}
        if method == "PUT" and p.startswith(f"/repos/{oi.INBOX_REPO}/contents/"):
            if self.put_status not in (200, 201):
                return self.put_status, {"message": "Resource not accessible by integration"}
            name = p.rsplit("/", 1)[-1]
            text = base64.b64decode(payload["content"]).decode("utf-8")
            self.uploads[name] = text
            self.files[name] = "sha-" + name
            return self.put_status, {"content": {"sha": "content-" + name},
                                     "commit": {"sha": "commit-abc123"}}
        return 500, {"message": f"unexpected {method} {path}"}


class TestUpload(unittest.TestCase):
    def test_upload_success_overwrites_with_sha_and_branch(self):
        fake = FakeGitHub(existing_files={oi.INBOX_MD_PATH: "old-md-sha"})
        md, js = oi.serialize_inbox([ask_snap()], generated_at=NOW)
        res = oi.upload_orderbooks(md, js, token="tok-123", http_fn=fake,
                                   commit_message=oi.default_commit_message(1, NOW))
        self.assertTrue(res.ok, res.message)
        self.assertEqual(res.files, [oi.INBOX_MD_PATH, oi.INBOX_JSON_PATH])
        self.assertEqual(res.commit_sha, "commit-abc123")
        self.assertFalse(res.branch_created)
        self.assertEqual(fake.uploads[oi.INBOX_MD_PATH], md)
        self.assertEqual(fake.uploads[oi.INBOX_JSON_PATH], js)
        # PUT 두 건 모두 branch=orderbook-inbox, 기존 파일은 sha 포함, 새 파일은 sha 없음
        puts = [c for c in fake.calls if c[0] == "PUT"]
        self.assertEqual(len(puts), 2)
        md_put = [c for c in puts if c[1].endswith(oi.INBOX_MD_PATH)][0]
        self.assertEqual(md_put[2]["branch"], "orderbook-inbox")
        self.assertEqual(md_put[2]["sha"], "old-md-sha")
        self.assertIn("orderbook-inbox", md_put[2]["message"])
        js_put = [c for c in puts if c[1].endswith(oi.INBOX_JSON_PATH)][0]
        self.assertNotIn("sha", js_put[2])            # 없던 파일은 sha 없이 새로 생성
        self.assertIn("Authorization", md_put[3])
        self.assertNotIn("Pickle", md_put[3].get("User-Agent", ""))   # UA 에 서비스명 금지
        # 내용 인코딩 확인
        self.assertEqual(base64.b64decode(md_put[2]["content"]).decode("utf-8"), md)
        # GET contents 는 ref=orderbook-inbox 로 현재 sha 를 먼저 조회
        get_md = [c for c in fake.calls if c[0] == "GET" and oi.INBOX_MD_PATH in c[1]][0]
        self.assertIn("ref=orderbook-inbox", get_md[1])

    def test_upload_bootstraps_missing_branch_from_main_head(self):
        fake = FakeGitHub(branch_exists=False)
        md, js = oi.serialize_inbox([ask_snap()], generated_at=NOW)
        res = oi.upload_orderbooks(md, js, token="tok", http_fn=fake)
        self.assertTrue(res.ok, res.message)
        self.assertTrue(res.branch_created)
        post = [c for c in fake.calls if c[0] == "POST"][0]
        self.assertEqual(post[1], f"/repos/{oi.INBOX_REPO}/git/refs")
        self.assertEqual(post[2], {"ref": "refs/heads/orderbook-inbox", "sha": "main-sha"})

    def test_upload_403_returns_clear_reason(self):
        fake = FakeGitHub(put_status=403)
        md, js = oi.serialize_inbox([ask_snap()], generated_at=NOW)
        res = oi.upload_orderbooks(md, js, token="secret-tok-xyz", http_fn=fake)
        self.assertFalse(res.ok)
        self.assertIn("403", res.message)
        self.assertIn("권한", res.message)
        self.assertNotIn("secret-tok-xyz", res.message)   # 토큰 유출 금지

    def test_upload_network_error_and_missing_token(self):
        def boom(*_a, **_k):
            raise oi.UploadError("네트워크 오류: TimeoutError: timed out")

        md, _js = oi.serialize_inbox([ask_snap()], generated_at=NOW)
        res = oi.upload_orderbooks(md, token="t", http_fn=boom)
        self.assertFalse(res.ok)
        self.assertIn("네트워크 오류", res.message)
        res2 = oi.upload_orderbooks(md, token=None)
        self.assertFalse(res2.ok)
        self.assertIn("토큰 없음", res2.message)
        res3 = oi.upload_orderbooks("", token="t", http_fn=FakeGitHub())
        self.assertFalse(res3.ok)
        self.assertIn("업로드할 내용 없음", res3.message)

    def test_resolve_token_order_and_errors(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, ".inbox_config.json")
            self.assertEqual(oi.resolve_github_token({"GITHUB_TOKEN": "a", "GH_TOKEN": "b"},
                                                     config_path=cfg, allow_gh_cli=False),
                             ("a", "GITHUB_TOKEN"))
            self.assertEqual(oi.resolve_github_token({"GH_TOKEN": "b"}, config_path=cfg,
                                                     allow_gh_cli=False), ("b", "GH_TOKEN"))
            self.assertEqual(oi.resolve_github_token({"GITHUB_TOKEN": " ", "GH_TOKEN": ""},
                                                     config_path=cfg, allow_gh_cli=False)[0], None)
            with open(cfg, "w", encoding="utf-8") as f:
                json.dump({"github_token": "cfg-tok"}, f)
            self.assertEqual(oi.resolve_github_token({}, config_path=cfg, allow_gh_cli=False),
                             ("cfg-tok", ".inbox_config.json"))
            tok, why = oi.resolve_github_token({}, config_path=os.path.join(d, "none.json"),
                                               allow_gh_cli=False)
            self.assertIsNone(tok)
            self.assertIn("GITHUB_TOKEN", why)
            self.assertIn(".inbox_config.json", why)

    def test_upload_queue_success_clears_failure_preserves(self):
        q = oi.OrderbookQueue()
        q.add(ask_snap())
        q.add(ask_snap(item="균열석", cur="카오스 오브"))
        fake = FakeGitHub()
        res = oi.upload_queue(q, token="tok", generated_at=NOW, http_fn=fake)
        self.assertTrue(res.ok, res.message)
        self.assertEqual(res.uploaded_count, 2)
        self.assertEqual(len(q), 0)                    # 성공 → 큐 자동 비움
        self.assertIn("(2026-12-30 19:20 KST · 2건)", fake.uploads[oi.INBOX_MD_PATH])

        q2 = oi.OrderbookQueue()
        q2.add(ask_snap()); q2.add(ask_snap(item="균열석", cur="카오스 오브"))
        bad = FakeGitHub(put_status=403)
        res2 = oi.upload_queue(q2, token="tok", generated_at=NOW, http_fn=bad)
        self.assertFalse(res2.ok)
        self.assertEqual(len(q2), 2)                   # 실패 → 큐 유지
        self.assertEqual(res2.uploaded_count, 0)
        self.assertIn("403", res2.message)

        # 토큰 없는 실패도 큐 유지 + 이유
        q3 = oi.OrderbookQueue()
        q3.add(ask_snap())
        res3 = oi.upload_queue(q3, environ={}, config_path="/nonexistent/.inbox_config.json",
                               allow_gh_cli=False)
        self.assertFalse(res3.ok)
        self.assertIn("GITHUB_TOKEN", res3.message)
        self.assertEqual(len(q3), 1)
        # 빈 큐는 업로드하지 않는다
        res4 = oi.upload_queue(oi.OrderbookQueue(), token="tok", http_fn=fake)
        self.assertFalse(res4.ok)
        self.assertIn("0건", res4.message)


class TestOverlayWiring(unittest.TestCase):
    def test_win_hotkey_parse_alt_digits(self):
        from overlay import parse_win_hotkey, normalize_hotkey, validate_hotkey
        MOD_ALT, MOD_NOREPEAT = 0x0001, 0x4000
        # Alt+1/2/3 = MOD_ALT + VK_1/2/3 (0x31/0x32/0x33)
        self.assertEqual(parse_win_hotkey("alt+1"), (MOD_NOREPEAT | MOD_ALT, 0x31))
        self.assertEqual(parse_win_hotkey("alt+2"), (MOD_NOREPEAT | MOD_ALT, 0x32))
        self.assertEqual(parse_win_hotkey("alt+3"), (MOD_NOREPEAT | MOD_ALT, 0x33))
        self.assertEqual(parse_win_hotkey(" Alt + 3 "), (MOD_NOREPEAT | MOD_ALT, 0x33))
        # 소문자 · '+' 주변 공백 제거 정규화 (keyboard fallback · 설정 검증 공통)
        self.assertEqual(normalize_hotkey(" Alt + 1 "), "alt+1")
        self.assertEqual(normalize_hotkey("CTRL + S"), "ctrl+s")
        for hk in ("alt+1", "alt+2", "alt+3", "ctrl+s", "f5"):
            self.assertIsNone(validate_hotkey(hk))
        self.assertIsNotNone(validate_hotkey("alt+"))
        self.assertIsNotNone(validate_hotkey("a"))
        # 기존 펑션키는 그대로 해석된다 (MOD_ALT 없음)
        for hk, vk in (("f4", 0x73), ("f5", 0x74), ("f9", 0x78), ("f10", 0x79)):
            self.assertEqual(parse_win_hotkey(hk), (MOD_NOREPEAT, vk))

    def test_default_hotkeys_no_conflict(self):
        from overlay import DEFAULT_SETTINGS, INBOX_HOTKEY_LAYOUT
        hsl = DEFAULT_SETTINGS
        self.assertEqual(hsl["inbox_add_hotkey"], "alt+1")
        self.assertEqual(hsl["inbox_upload_hotkey"], "alt+2")
        self.assertEqual(hsl["inbox_clear_hotkey"], "alt+3")
        self.assertEqual(hsl["inbox_hotkey_layout"], INBOX_HOTKEY_LAYOUT)
        keys = ["hotkey", "sell_hotkey", "toggle_hotkey", "edit_hotkey", "reset_hotkey",
                "exit_hotkey", "inbox_add_hotkey", "inbox_upload_hotkey", "inbox_clear_hotkey"]
        vals = [hsl[k] for k in keys]
        self.assertEqual(len(vals), len(set(vals)))          # 전부 서로 다름
        # 기존 키(F1/F2/F3/F6/F8 등)와 겹치지 않는다
        for avoid in ("f1", "f2", "f3", "f6", "f8"):
            self.assertNotIn(avoid, vals[6:])

    def test_old_settings_get_inbox_hotkeys_and_collision_shifts(self):
        from overlay import load_settings, HOTKEY_KEYS
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "settings.json")
            # 인박스 키가 없던 구버전 설정 → 새 기본값 Alt+1/Alt+2/Alt+3
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f3", "ui_layout": "sidebar-big-v2"}, f)
            s = load_settings(sp)
            self.assertEqual((s["inbox_add_hotkey"], s["inbox_upload_hotkey"], s["inbox_clear_hotkey"]),
                             ("alt+1", "alt+2", "alt+3"))
            # 사용자가 매도 키를 f4 로 바꿔 둔 경우 → 인박스 키와 겹치지 않고 사용자 선택 보존
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f4"}, f)
            s2 = load_settings(sp)
            vals = [s2[k] for k in HOTKEY_KEYS]
            self.assertEqual(len(vals), len(set(vals)))
            self.assertEqual(s2["sell_hotkey"], "f4")
            self.assertNotIn("f4", (s2["inbox_add_hotkey"], s2["inbox_upload_hotkey"],
                                    s2["inbox_clear_hotkey"]))
            # 사용자 키가 Alt+2 를 쓰는 경우 → 그 인박스 키만 빈 펑션키로 자동 이동 (중복 0)
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "alt+2"}, f)
            s3 = load_settings(sp)
            self.assertEqual(len([s3[k] for k in HOTKEY_KEYS]), len({s3[k] for k in HOTKEY_KEYS}))
            self.assertEqual(s3["sell_hotkey"], "alt+2")
            self.assertEqual(s3["inbox_add_hotkey"], "alt+1")
            self.assertEqual(s3["inbox_clear_hotkey"], "alt+3")
            self.assertEqual(s3["inbox_upload_hotkey"], "f4")   # 빈 펑션키로 자동 이동
            # 사용자 매수 키가 Alt+1 인 경우 → 담기 키만 빈 펑션키로 자동 이동
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "alt+1", "sell_hotkey": "f3"}, f)
            s4 = load_settings(sp)
            self.assertEqual(len([s4[k] for k in HOTKEY_KEYS]), len({s4[k] for k in HOTKEY_KEYS}))
            self.assertEqual(s4["hotkey"], "alt+1")
            self.assertEqual(s4["inbox_upload_hotkey"], "alt+2")
            self.assertEqual(s4["inbox_clear_hotkey"], "alt+3")
            self.assertEqual(s4["inbox_add_hotkey"], "f4")

    def test_legacy_inbox_defaults_f4_f5_f9_migrate_to_alt123(self):
        from overlay import load_settings, INBOX_HOTKEY_LAYOUT
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "settings.json")
            # 구버전이 저장해 둔 옛 기본값 F4/F5/F9 → Alt+1/Alt+2/Alt+3 로 1회 이전
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f3", "ui_layout": "sidebar-big-v2",
                           "inbox_add_hotkey": "f4", "inbox_upload_hotkey": "f5",
                           "inbox_clear_hotkey": "f9"}, f)
            s = load_settings(sp)
            self.assertEqual((s["inbox_add_hotkey"], s["inbox_upload_hotkey"], s["inbox_clear_hotkey"]),
                             ("alt+1", "alt+2", "alt+3"))
            self.assertEqual(s["inbox_hotkey_layout"], INBOX_HOTKEY_LAYOUT)
            # 사용자가 직접 바꾼 인박스 키(옛 기본값이 아닌 값)는 보존
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f3", "ui_layout": "sidebar-big-v2",
                           "inbox_add_hotkey": "f1", "inbox_upload_hotkey": "f5",
                           "inbox_clear_hotkey": "f9"}, f)
            s2 = load_settings(sp)
            self.assertEqual((s2["inbox_add_hotkey"], s2["inbox_upload_hotkey"], s2["inbox_clear_hotkey"]),
                             ("f1", "alt+2", "alt+3"))
            # 새 세대 표시가 있으면 F4 를 직접 골라 저장한 경우 다시 Alt+1 로 덮지 않는다
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f3", "ui_layout": "sidebar-big-v2",
                           "inbox_add_hotkey": "f4", "inbox_upload_hotkey": "alt+2",
                           "inbox_clear_hotkey": "alt+3",
                           "inbox_hotkey_layout": INBOX_HOTKEY_LAYOUT}, f)
            s3 = load_settings(sp)
            self.assertEqual((s3["inbox_add_hotkey"], s3["inbox_upload_hotkey"], s3["inbox_clear_hotkey"]),
                             ("f4", "alt+2", "alt+3"))

    def test_overlay_source_wiring(self):
        import overlay
        src = inspect.getsource(overlay.main)
        # 인박스 모듈 + 핸들러 배선
        self.assertIn("orderbook_inbox", inspect.getsource(overlay))
        for name in ("def on_inbox_add", "def on_inbox_upload", "def on_inbox_clear",
                     "def on_inbox_copy"):
            self.assertIn(name, src)
        # 버튼은 하단 상시 바(footer) 안 두 번째 줄에 있고 헤더에는 없다
        for label in ("[담기]", "[올리기]", "[비우기]", "[복사]"):
            self.assertIn(label, src)
        self.assertNotIn("tk.Button(header", src)
        self.assertIn("inbox_bar = tk.Frame(footer", src)
        # 상태 문구 (성공/비움/실패)
        self.assertIn("담김 (현재", inspect.getsource(overlay) + inspect.getsource(oi))
        self.assertIn("건 업로드됨", src)
        self.assertIn("큐 비움 (0건)", src)
        self.assertIn("업로드 실패", src)
        # 단축키 등록 (Alt+1/Alt+2/Alt+3 설정 키 사용)
        self.assertIn("inbox_add_hotkey", src)
        self.assertIn("inbox_upload_hotkey", src)
        self.assertIn("inbox_clear_hotkey", src)
        # 비Windows keyboard fallback 도 소문자 정규화된 키를 쓴다
        self.assertIn('kb.add_hotkey(normalize_hotkey(settings["inbox_add_hotkey"])', src)
        self.assertIn('kb.add_hotkey(normalize_hotkey(settings["inbox_upload_hotkey"])', src)
        self.assertIn('kb.add_hotkey(normalize_hotkey(settings["inbox_clear_hotkey"])', src)
        # 마지막 OCR 스냅샷 기록 + 담기
        self.assertIn("last_ocr_snap", src)
        # 설정창에도 새 키 3개(라벨 Alt+1/Alt+2/Alt+3)가 들어간다
        self.assertIn("호가창 담기 키 (Alt+1)", src)
        self.assertIn("호가창 올리기 키 (Alt+2)", src)
        self.assertIn("호가창 비우기 키 (Alt+3)", src)

    def test_gitignore_blocks_local_inbox_config(self):
        path = os.path.join(os.path.dirname(os.path.abspath(oi.__file__)), ".gitignore")
        with open(path, encoding="utf-8") as f:
            gj = f.read()
        self.assertIn(".inbox_config.json", gj.splitlines())


class TestDualTableCapture(unittest.TestCase):
    """Alt+1: 팝업 전체(체결 가능 거래 + 경쟁 거래 두 표) 캡처·OCR."""

    def test_dual_capture_box_matches_screenshot_geometry(self):
        import ocr_bridge
        self.assertEqual(ocr_bridge.DUAL_POPUP_REGION,
                         {"left": 0.2815, "top": 0.140, "width": 0.100, "height": 0.385})
        # 2560x1440 실사용 해상도 → 256x554 (glyph_ocr 이중 표 기준 폭 256과 일치)
        self.assertEqual(ocr_bridge.dual_capture_box({"left": 0, "top": 0, "width": 2560, "height": 1440}),
                         {"left": 720, "top": 201, "width": 256, "height": 554})
        # 첨부 스크린샷(2048x1152)에서도 팝업 내부만 잘라낸다
        self.assertEqual(ocr_bridge.dual_capture_box({"left": 0, "top": 0, "width": 2048, "height": 1152}),
                         {"left": 576, "top": 161, "width": 204, "height": 443})

    def test_gt_glyph_template_is_mirror_of_lt(self):
        import glyph_ocr
        g = glyph_ocr.load_glyphs()
        self.assertIn(">", g)
        self.assertEqual((g[">"]["w"], g[">"]["h"]), (g["<"]["w"], g["<"]["h"]))
        # 좌우 반전 확인 — '<' 왼쪽 끝 행의 1이 '>' 오른쪽 끝으로 간다
        lt, gt = g["<"]["data"], g[">"]["data"]
        for r in range(len(lt)):
            self.assertEqual(gt[r], list(reversed(lt[r])))

    def _capture_from_screenshot(self):
        path = _find_user_screenshot()
        if path is None:
            self.skipTest(f"실사용 스크린샷 없음: {USER_SCREENSHOT_NAME} (env DIVCHECK_DUAL_SCREENSHOT 로 지정)")
        from PIL import Image
        import ocr_bridge
        im = Image.open(path).convert("RGB")
        mon = {"left": 0, "top": 0, "width": im.width, "height": im.height}
        box = ocr_bridge.dual_capture_box(mon)
        crop = im.crop((box["left"], box["top"], box["left"] + box["width"], box["top"] + box["height"]))
        buf = io.BytesIO()
        crop.save(buf, format="PNG")
        return buf.getvalue()

    def test_user_screenshot_both_tables_exact(self):
        """사용자 실사용 스크린샷(발작의 에센스 ← 카오스 오브) — 두 표 12행 전부 정확히."""
        import glyph_ocr
        png = self._capture_from_screenshot()
        res = glyph_ocr.parse_dual_popup_image(png)
        self.assertEqual(len(res["feasible"]), 6)
        self.assertEqual(len(res["competing"]), 6)

        def _fmt(rows):
            return [(r["prefix"] + r["ratio"], r["stock_units"]) for r in rows]

        self.assertEqual(_fmt(res["feasible"]), USER_FEASIBLE)
        self.assertEqual(_fmt(res["competing"]), USER_COMPETING)
        # '<' 누적 행 · '>' 누적 행 플래그
        self.assertTrue(res["feasible"][-1]["is_lt"])
        self.assertFalse(res["feasible"][-1]["is_gt"])
        self.assertTrue(res["competing"][-1]["is_gt"])
        self.assertFalse(res["competing"][-1]["is_lt"])
        self.assertFalse(any(r["is_lt"] or r["is_gt"] for r in res["feasible"][:-1]))
        self.assertFalse(any(r["is_lt"] or r["is_gt"] for r in res["competing"][:-1]))
        # 값 검증 (숫자)
        self.assertEqual(res["feasible"][1]["left"], 1.0)
        self.assertEqual(res["feasible"][1]["right"], 10.5)
        self.assertEqual(res["competing"][5]["right"], 4.5)
        self.assertGreater(res["score"], 15.0)   # 12행 × (비율+재고) 일치점수 합

    def test_user_screenshot_renders_both_markdown_lines(self):
        import glyph_ocr
        png = self._capture_from_screenshot()
        res = glyph_ocr.parse_dual_popup_image(png)
        meta_u = CaptureMeta(request_item="발작의 에센스", hold_item="카오스 오브", captured_at=CAP1)
        snap = oi.build_dual_snapshot(res["feasible"], res["competing"], meta_u,
                                      market_rates="1디=13.62카 · 1디=12.5엑 · 1카=0.92엑",
                                      fees_table={})
        self.assertEqual(snap.side, "both")
        md = oi.format_markdown([snap], generated_at=NOW)
        lines = md.splitlines()
        self.assertEqual(lines[2], "## 1. [발작의 에센스 ← 카오스 오브] (19:18 KST)")
        self.assertEqual(
            lines[3],
            "- 체결 가능(매도벽): 1:10 (131) / 1:10.50 (2) / 1:11 (77) / 1:12 (103) / 1:12.50 (4) / <1:12.50 (496)")
        self.assertEqual(
            lines[4],
            "- 경쟁 거래(매수벽): 1:9 (432) / 1:7 (623) / 1:6 (414) / 1:5 (505) / 1:4.50 (81) / >1:4.50 (288)")
        self.assertEqual(lines[5], "- 시장 비율: 1디=13.62카 · 1디=12.5엑 · 1카=0.92엑 / 골드 수수료: 미확인")
        # JSON 에도 is_lt / is_gt 가 남는다
        obj = json.loads(oi.format_json([snap], generated_at=NOW))
        ob = obj["orderbooks"][0]
        self.assertEqual(ob["asks"][-1], {"ratio": "1:12.50", "stock": 496, "is_lt": True})
        self.assertEqual(ob["bids"][-1], {"ratio": "1:4.50", "stock": 288, "is_gt": True})
        self.assertEqual(len(ob["asks"]), 6)
        self.assertEqual(len(ob["bids"]), 6)

    def test_user_screenshot_1440p_native_crop_exact(self):
        """사용자 실사용 1440p 원본 픽셀 캡처(카오스 오브 ← 균열석 · 315x552) — 두 표 12행 전부 정확히.

        예전엔 315폭을 기준 256폭으로 줄겨 글자가 뭉개지며 아래 표 `13`→`18`·`13.38`→`18.88`·
        `13.40`→`18.40`(3→8 오독)과 헤더·배경 잡음 행(`4:4 (미확인)`)이 나왔다.
        """
        path = _find_user_screenshot_1440()
        if path is None:
            self.skipTest(f"실사용 1440p 스크린샷 없음: {USER_SCREENSHOT_1440_NAME} "
                          f"(env DIVCHECK_DUAL_SCREENSHOT_1440 로 지정)")
        import glyph_ocr
        res = glyph_ocr.parse_dual_popup_image(path.read_bytes())
        self.assertEqual(len(res["feasible"]), 6)
        self.assertEqual(len(res["competing"]), 6)
        self.assertEqual(len(res["rows"]), 12)          # 가짜 헤더/배경 잡음 행 없음

        def _fmt(rows):
            return [(r["prefix"] + r["ratio"], r["stock_units"]) for r in rows]

        self.assertEqual(_fmt(res["feasible"]), USER_1440_FEASIBLE)
        self.assertEqual(_fmt(res["competing"]), USER_1440_COMPETING)
        # '<' 누적 행 · '>' 누적 행 플래그, 나머지 행은 접두 없음
        self.assertTrue(res["feasible"][-1]["is_lt"])
        self.assertFalse(res["feasible"][-1]["is_gt"])
        self.assertTrue(res["competing"][-1]["is_gt"])
        self.assertFalse(res["competing"][-1]["is_lt"])
        self.assertFalse(any(r["is_lt"] or r["is_gt"] for r in res["feasible"][:-1]))
        self.assertFalse(any(r["is_lt"] or r["is_gt"] for r in res["competing"][:-1]))
        # 원문 비율 문자열 보존(소수점 둘째 자리) · 1글자 재고(4, 8)도 살아 있다
        self.assertEqual(res["feasible"][1]["ratio"], "11.50:1")
        self.assertEqual(res["competing"][3]["ratio"], "13.38:1")
        self.assertEqual(res["competing"][0]["stock_units"], 4)
        self.assertEqual(res["competing"][3]["stock_units"], 8)
        self.assertEqual(res["feasible"][4]["stock_units"], 240)
        self.assertGreater(res["score"], 20.0)

        # 실제 Alt+1 캡처와 같은 256폭으로 잘라도(팝업 테두리 안쪽만) 12/12 그대로
        from PIL import Image
        im = Image.open(path)
        crop = im.crop((24, 0, 24 + 256, im.height))
        buf = io.BytesIO()
        crop.save(buf, format="PNG")
        res2 = glyph_ocr.parse_dual_popup_image(buf.getvalue())
        self.assertEqual(_fmt(res2["feasible"]), USER_1440_FEASIBLE)
        self.assertEqual(_fmt(res2["competing"]), USER_1440_COMPETING)

    def test_user_screenshot_reversed_label_swaps_walls(self):
        import glyph_ocr
        png = self._capture_from_screenshot()
        res = glyph_ocr.parse_dual_popup_image(png)
        meta_rev = CaptureMeta(request_item="카오스 오브", hold_item="발작의 에센스", captured_at=CAP1)
        snap = oi.build_dual_snapshot(res["feasible"], res["competing"], meta_rev, fees_table={})
        # 화폐 ← 템: 체결 가능 거래 = 매수벽(bids), 경쟁 거래 = 매도벽(asks)
        self.assertEqual(snap.ask_rows[0]["ratio"], "1:9")
        self.assertEqual(snap.bid_rows[0]["ratio"], "1:10")
        self.assertIn(">1:4.50 (288)", oi.rows_text(snap.ask_rows))
        self.assertIn("<1:12.50 (496)", oi.rows_text(snap.bid_rows))

    def test_build_dual_snapshot_missing_table_is_unknown_only_for_that_line(self):
        meta_u = meta("발작의 에센스", "카오스 오브")
        feasible = [{"ratio": "1:10", "stock_units": 131}, {"ratio": "1:12.50", "stock_units": 496, "is_lt": True}]
        # 아래 표를 못 읽은 경우 → 경쟁 거래 줄만 미확인
        s1 = oi.build_dual_snapshot(feasible, [], meta_u, fees_table={})
        self.assertEqual(s1.side, "ask")
        self.assertIsNone(s1.bid_rows)
        lines = oi.format_snapshot_entry(1, s1).splitlines()
        self.assertEqual(lines[1], "- 체결 가능(매도벽): 1:10 (131) / <1:12.50 (496)")
        self.assertEqual(lines[2], "- 경쟁 거래(매수벽): 미확인")
        # 위 표를 못 읽은 경우 → 체결 가능 줄만 미확인 (남은 경쟁 거래 행만 bid_rows 에 있다)
        s2 = oi.build_dual_snapshot([], [{"ratio": "1:9", "stock_units": 432}], meta_u, fees_table={})
        self.assertEqual(s2.side, "bid")
        self.assertIsNone(s2.ask_rows)
        lines2 = oi.format_snapshot_entry(1, s2).splitlines()
        self.assertEqual(lines2[1], "- 체결 가능(매도벽): 미확인")
        self.assertEqual(lines2[2], "- 경쟁 거래(매수벽): 1:9 (432)")
        # 방향을 판별 못 하면 어느 줄에도 넣지 않는다 → 담기 거부 (추정 금지)
        s3 = oi.build_dual_snapshot(feasible, [{"ratio": "1:9", "stock_units": 432}],
                                    meta("카오스 오브", "신성한 오브"), fees_table={})
        self.assertIsNone(s3.side)
        self.assertFalse(s3.has_rows)
        q = oi.OrderbookQueue()
        r = q.add(s3)
        self.assertFalse(r.ok)
        self.assertIn("방향을 판별할 수 없어요", r.reason)
        self.assertEqual(len(q), 0)

    def test_gt_prefix_roundtrip(self):
        d = oi.row_to_dict({"ratio": ">1:4.50", "stock_units": 288, "is_gt": True})
        self.assertEqual(d, {"ratio": "1:4.50", "stock": 288, "is_lt": False, "is_gt": True})
        self.assertEqual(oi.format_row_text(d), ">1:4.50 (288)")
        self.assertEqual(oi.format_row_text({"ratio": "1:12.50", "stock": 496, "is_lt": True}),
                         "<1:12.50 (496)")
        self.assertEqual(oi.format_row_text({"ratio": "1:4.50", "stock": None, "is_gt": True}),
                         ">1:4.50 (미확인)")
        # 일반 행에는 is_gt 키가 붙지 않는다 (기존 스키마 보존)
        self.assertEqual(oi.row_to_dict({"ratio": "1:10", "stock_units": 131}),
                         {"ratio": "1:10", "stock": 131, "is_lt": False})
        snap = oi.build_dual_snapshot([{"ratio": "1:10", "stock_units": 1}],
                                      [{"ratio": ">1:4.50", "stock_units": 288, "is_gt": True}],
                                      meta("발작의 에센스", "카오스 오브"), fees_table={})
        ob = json.loads(oi.format_json([snap], generated_at=NOW))["orderbooks"][0]
        self.assertEqual(ob["bids"][0], {"ratio": "1:4.50", "stock": 288, "is_gt": True})

    def test_split_dual_tables_by_gap(self):
        import glyph_ocr
        rows = [{"y": 92.5}, {"y": 123.0}, {"y": 153.5}, {"y": 184.0}, {"y": 214.5}, {"y": 245.0},
                {"y": 353.0}, {"y": 383.5}, {"y": 414.0}, {"y": 444.5}, {"y": 475.0}, {"y": 505.5}]
        up, down = glyph_ocr.split_dual_tables(rows)
        self.assertEqual(len(up), 6)
        self.assertEqual(len(down), 6)
        # 한 표만 보이면 모두 위 표 (아래 표는 빈 목록 → 미확인)
        up2, down2 = glyph_ocr.split_dual_tables(rows[:6])
        self.assertEqual(len(up2), 6)
        self.assertEqual(down2, [])
        # 중간에 한 행이 빠져 간격이 2배가 되어도 표 경계로 보지 않는다 (경계 ≈ 3배)
        gapped = [{"y": y} for y in (92.5, 123.0, 184.0, 214.5, 245.0, 353.0, 383.5)]
        up3, down3 = glyph_ocr.split_dual_tables(gapped)
        self.assertEqual(len(up3), 5)
        self.assertEqual(len(down3), 2)
        self.assertEqual(glyph_ocr.split_dual_tables([]), ([], []))

    def test_capture_dual_once_flow_with_fake_screen(self):
        """capture_dual_once: 스크린샷을 화면처럼 grab 해 두 표 + 라벨을 읽어 돌려준다."""
        path = _find_user_screenshot()
        if path is None:
            self.skipTest(f"실사용 스크린샷 없음: {USER_SCREENSHOT_NAME}")
        from PIL import Image
        import ocr_bridge
        im = Image.open(path).convert("RGB")
        mon = {"left": 0, "top": 0, "width": im.width, "height": im.height}

        def fake_grab(sct, m, region):
            box = ocr_bridge.region_box(m, region)
            crop = im.crop((box["left"], box["top"], box["left"] + box["width"], box["top"] + box["height"]))
            buf = io.BytesIO()
            crop.save(buf, format="PNG")
            return buf.getvalue()

        class FakeSct:
            monitors = [None, mon]

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        fake_mss = types.ModuleType("mss")
        fake_mss.mss = FakeSct

        names = iter([ocr_bridge.NameMatch(raw="발작의 에센스", canonical="발작의 에센스", matched=True,
                                          kind="exact", score=1.0),
                      ocr_bridge.NameMatch(raw="카오스 오브", canonical="카오스 오브", matched=True,
                                          kind="exact", score=1.0)])
        with mock.patch.dict(sys.modules, {"mss": fake_mss}), \
                mock.patch.object(ocr_bridge, "_grab_box_png", side_effect=fake_grab), \
                mock.patch.object(ocr_bridge, "_read_name", side_effect=lambda *a, **k: (next(names), "1line")):
            feasible, competing, cm, info = ocr_bridge.capture_dual_once()
        self.assertEqual([(r["prefix"] + r["ratio"], r["stock_units"]) for r in feasible], USER_FEASIBLE)
        self.assertEqual([(r["prefix"] + r["ratio"], r["stock_units"]) for r in competing], USER_COMPETING)
        self.assertEqual(cm.request_item, "발작의 에센스")
        self.assertEqual(cm.hold_item, "카오스 오브")
        self.assertGreater(cm.captured_at, 0)
        self.assertEqual(info["reader"], "glyph_dual")
        self.assertEqual((info["feasible_count"], info["competing_count"]), (6, 6))
        # 이 결과를 그대로 스냅샷 → 큐 담기까지
        snap = oi.build_dual_snapshot(feasible, competing, cm, fees_table={})
        q = oi.OrderbookQueue()
        r = q.add(snap)
        self.assertTrue(r.ok)
        self.assertEqual(r.message, "담김 (현재 1건)")
        self.assertEqual(q.items()[0].side, "both")

    def test_overlay_wiring_dual_capture_and_fallback(self):
        import overlay
        import ocr_bridge
        src = inspect.getsource(overlay.main)
        full = inspect.getsource(overlay)
        # Alt+1 [담기] 는 라이브 이중 표 캡처 우선 · 실패/빈 결과면 last_ocr_snap 폴백
        self.assertIn("capture_dual_once", full)
        self.assertIn("def _inbox_add_source", src)
        self.assertIn("build_dual_snapshot", src)
        self.assertIn("inbox_add_busy", src)
        self.assertIn("_snapshot_from_last_ocr()", src)
        self.assertIn("두 표", src)
        # ocr_bridge 쪽 진입점
        self.assertTrue(callable(ocr_bridge.capture_dual_once))
        sig = inspect.signature(ocr_bridge.capture_dual_once)
        self.assertEqual(list(sig.parameters), ["save_png_fn"])


if __name__ == "__main__":
    unittest.main()
