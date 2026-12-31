#!/usr/bin/env python3
"""PoE2 화폐 교환소 시즌 전체 시간별 시세 차트.

- 데이터: GGG 공식 공개 API https://web.poecdn.com/api/currency-exchange/poe2/{unix_ts}
- 수집: 순차 요청만, 요청 간 0.35초 sleep, 404는 skip 기록, 429는 지수 백오프 재시도
- 저장: 로컬 SQLite 1파일(poe2_prices.db), 이미 저장된 시간대는 건너뜀(증분 수집)
- UI: 표준 라이브러리만으로 로컬 웹 서버 + 단일 HTML(캔버스 차트). 추가 설치 없음.

사용법:
  python price_chart.py collect          # 시즌 시작부터 현재 정각까지 증분 수집
  python price_chart.py serve            # 브라우저 차트 열기 (기본 포트 8765)
  python price_chart.py status           # 수집 현황
"""
import argparse
import json
import math
import os
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LEAGUE = "Conquerors of Wraeclast"
BASE = "https://web.poecdn.com/api/currency-exchange/poe2"
START_TS = 1797022800  # 2026-12-12 06:00 KST
SLEEP_SEC = 0.35
HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "poe2_prices.db"
DICTS = HERE.parent.parent / "dicts"  # poe2/dicts
DIVINE = "Metadata/Items/Currency/CurrencyModValues"
CHAOS = "Metadata/Items/Currency/CurrencyRerollRare"
CUR_NAME = {DIVINE: "DIV", CHAOS: "CH"}
CAT_OTHER = "기타"
_CAT_CACHE = None


# ---------------------------------------------------------------- 사전
def load_dictionary():
    """gold_fees.json(수수료) + name-dictionary-currency.md(영문=한글=ID)를 합친다.

    반환: {short_id: {"en":..., "ko":..., "fee": int|None}}
    사전 파일이 없으면 빈 dict (차트는 ID로 표시).
    """
    items = {}
    md = DICTS / "name-dictionary-currency.md"
    if md.exists():
        for line in md.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*`([^`]+)`", line)
            if m:
                en, ko, short = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
                items.setdefault(short, {"en": en, "ko": ko, "fee": None})
    # 기준 통화 자체는 이름 사전에 없어 여기서 보충 (수수료는 gold_fees.json에서)
    for short, en, ko in [("CurrencyModValues", "Divine Orb", "신성한 오브"),
                          ("CurrencyRerollRare", "Chaos Orb", "카오스 오브"),
                          ("CurrencyAddModToRare", "Exalted Orb", "엑잘티드 오브")]:
        items.setdefault(short, {"en": en, "ko": ko, "fee": None})
    gf = DICTS / "gold_fees.json"
    if gf.exists():
        try:
            data = json.loads(gf.read_text(encoding="utf-8"))
            for short, fee in (data.get("by_id") or {}).items():
                entry = items.setdefault(short, {"en": short, "ko": short, "fee": None})
                entry["fee"] = fee
        except (ValueError, OSError):
            pass
    return items


def load_categories():
    """poe2db 화폐 거래소 15개 카테고리 분류(exchange_categories.json) → (order, by_id).

    order: 인게임 거래소 탭 순서의 카테고리 이름 목록
    by_id: {short_id: 카테고리 이름}. 파일이 없으면 ([], {}) — 모든 품목이 '기타'가 된다.
    """
    global _CAT_CACHE
    if _CAT_CACHE is None:
        order, by_id = [], {}
        path = DICTS / "exchange_categories.json"
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                raw = data.get("by_id") if isinstance(data, dict) else None
                if isinstance(raw, dict):
                    by_id = {str(k): str(v) for k, v in raw.items() if str(v).strip()}
                meta = data.get("meta") if isinstance(data, dict) else None
                if isinstance(meta, dict):
                    order = [str(x) for x in (meta.get("order") or []) if str(x).strip()]
            except (ValueError, OSError, AttributeError, TypeError):
                order, by_id = [], {}
        _CAT_CACHE = (order, by_id)
    return _CAT_CACHE


def category_of(short):
    """short_id → 거래소 카테고리 이름. 분류 파일에 없으면 '기타'."""
    return load_categories()[1].get(short, CAT_OTHER)


# ---------------------------------------------------------------- DB
def connect(db_path=DB_PATH):
    con = sqlite3.connect(str(db_path), timeout=15)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=15000")
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS hours(
            ts INTEGER PRIMARY KEY,
            status TEXT NOT NULL,          -- ok | skip404 | error
            note TEXT,
            fetched_at INTEGER
        );
        CREATE TABLE IF NOT EXISTS prices(
            ts INTEGER NOT NULL,
            item TEXT NOT NULL,            -- Metadata 전체 경로
            cur TEXT NOT NULL,             -- DIV | CH
            avg REAL,                      -- 거래량 가중 평균가 (cur/개)
            low REAL,                      -- 비율 극값 중 낮은 쪽 (이상치 가능)
            high REAL,                     -- 비율 극값 중 높은 쪽 (이상치 가능)
            vol_item INTEGER,              -- 품목 거래 개수
            vol_cur INTEGER,               -- 통화 거래 개수
            PRIMARY KEY(ts, item, cur)
        );
        CREATE INDEX IF NOT EXISTS idx_prices_item ON prices(item, cur, ts);
        """
    )
    return con


def short_id(metadata_path):
    return metadata_path.rsplit("/", 1)[-1]


def parse_markets(data):
    """다이제스트 JSON에서 (item, cur, avg, low, high, vol_item, vol_cur) 행을 뽑는다.

    DIV/CH 쌍 시장만 저장한다. 평균가 = volume_traded[통화]/volume_traded[품목]
    (거래량 가중 체결 평균). 극값은 lowest/highest_ratio 두 비율 중 min/max.
    """
    rows = []
    for m in data.get("markets", []):
        if m.get("league") != LEAGUE:
            continue
        pair = m.get("market_pair") or []
        if len(pair) != 2:
            continue
        a, b = pair
        if a in CUR_NAME and b in CUR_NAME:
            item, cur_path = DIVINE, CHAOS  # 1D->CH 환율: item=DIV, cur=CH
        elif a in CUR_NAME:
            item, cur_path = b, a
        elif b in CUR_NAME:
            item, cur_path = a, b
        else:
            continue
        vol = m.get("volume_traded") or {}
        vi, vc = vol.get(item), vol.get(cur_path)
        if not vi or not vc:
            continue
        avg = vc / vi
        extremes = []
        for key in ("lowest_ratio", "highest_ratio"):
            r = m.get(key) or {}
            if r.get(item) and r.get(cur_path) is not None:
                extremes.append(r[cur_path] / r[item])
        low = min(extremes) if extremes else None
        high = max(extremes) if extremes else None
        rows.append((item, CUR_NAME[cur_path], avg, low, high, vi, vc))
        if item == DIVINE and cur_path == CHAOS and avg:
            rows.append((CHAOS, "DIV", 1 / avg,
                         1 / high if high else None, 1 / low if low else None, vc, vi))
            rows.append((DIVINE, "DIV", 1.0, 1.0, 1.0, vi, vi))
    return rows


# ---------------------------------------------------------------- 수집
def fetch_hour(ts, retries=2):
    """(status, data|None, note). 429는 지수 백오프, 404는 skip."""
    url = f"{BASE}/{ts}"
    delay = 1.5
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": "poe2-price-chart/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return "ok", json.loads(r.read().decode("utf-8")), ""
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return "skip404", None, "HTTP 404 (점검/미공개 시간대)"
            if e.code == 429 and attempt < retries:
                wait = delay
                retry_after = e.headers.get("Retry-After") if e.headers else None
                if retry_after and retry_after.isdigit():
                    wait = max(wait, int(retry_after))
                wait = min(wait, 15)
                time.sleep(wait)
                delay *= 2
                continue
            return "error", None, f"HTTP {e.code}"
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            if attempt < retries:
                time.sleep(delay)
                delay *= 2
                continue
            return "error", None, f"{type(e).__name__}: {e}"
    return "error", None, "재시도 소진"


def collect(db_path=DB_PATH, start=START_TS, end=None, limit=None, log=print, progress=None):
    """증분 수집. 이미 ok/skip404로 기록된 시간대는 건너뛴다(error는 재시도).

    progress(dict)가 주어지면 시간대마다 진행 스냅샷을 보낸다:
      {done, total, ok, skip404, error, rows, current_ts, note}
    """
    # 다이제스트는 지난 완료 시간만 공개되므로 현재 정각은 아직 없다
    latest = (int(time.time()) // 3600 - 1) * 3600
    end = latest if end is None else min(end, latest)
    con = connect(db_path)
    done = {r[0] for r in con.execute(
        "SELECT ts FROM hours WHERE status IN ('ok','skip404')")}
    todo = [ts for ts in range(start, end + 1, 3600) if ts not in done]
    if limit:
        todo = todo[:limit]
    log(f"수집 대상 {len(todo)}시간 (전체 {((end-start)//3600)+1}시간 중 미수집분)")
    stats = {"ok": 0, "skip404": 0, "error": 0, "rows": 0}
    total = len(todo)

    def emit(done_n, current_ts, note):
        if progress is not None:
            progress({"done": done_n, "total": total, "ok": stats["ok"],
                      "skip404": stats["skip404"], "error": stats["error"],
                      "rows": stats["rows"], "current_ts": current_ts,
                      "note": note})

    emit(0, None, "")
    try:
        for i, ts in enumerate(todo):
            emit(i, ts, "fetching")
            status, data, note = fetch_hour(ts)
            if status == "skip404" and ts > time.time() - 48 * 3600:
                status, note = "error", note + " (최근 시간대라 재시도 예정)"
            rows = parse_markets(data) if status == "ok" and data else []
            with con:
                con.execute("INSERT OR REPLACE INTO hours VALUES(?,?,?,?)",
                            (ts, status, note, int(time.time())))
                if status == "ok":
                    con.execute("DELETE FROM prices WHERE ts=?", (ts,))
                if rows:
                    con.executemany(
                        "INSERT OR REPLACE INTO prices VALUES(?,?,?,?,?,?,?,?)",
                        [(ts, *r) for r in rows])
            stats[status] += 1
            stats["rows"] += len(rows)
            emit(i + 1, ts, note or "")
            if (i + 1) % 20 == 0 or i + 1 == len(todo):
                log(f"  {i+1}/{len(todo)} 시간 처리 (ok {stats['ok']}, "
                    f"404 {stats['skip404']}, 오류 {stats['error']})")
            if i + 1 < len(todo):
                time.sleep(SLEEP_SEC)
    finally:
        con.close()
    log(f"완료: ok {stats['ok']}시간, 404 skip {stats['skip404']}시간, "
        f"오류 {stats['error']}시간, 가격 행 {stats['rows']:,}개")
    return stats


def status(db_path=DB_PATH):
    if not Path(db_path).exists():
        print("DB 없음. 먼저 collect를 실행하세요.")
        return
    con = connect(db_path)
    for st, n in con.execute("SELECT status, COUNT(*) FROM hours GROUP BY status"):
        print(f"{st}: {n}시간")
    row = con.execute("SELECT MIN(ts), MAX(ts), COUNT(*) FROM prices").fetchone()
    if row[2]:
        import datetime
        kst = datetime.timezone(datetime.timedelta(hours=9))
        f = lambda t: datetime.datetime.fromtimestamp(t, kst).strftime("%Y-%m-%d %H:%M KST")
        print(f"가격 행 {row[2]:,}개, 기간 {f(row[0])} ~ {f(row[1])}")
    print(f"DB 용량 {Path(db_path).stat().st_size/1e6:.1f} MB")
    con.close()


# ---------------------------------------------------------------- 우상향 랭킹 (로컬 DB 스캔)
RANK_MIN_PTS = {1: 12, 3: 30, 7: 60, 0: 96}
RANK_SORTS = ("score", "div_chg", "ch_chg", "r2", "mdd", "pb72", "vol")
_DICT_CACHE = None


def _default_dictionary():
    global _DICT_CACHE
    if _DICT_CACHE is None:
        _DICT_CACHE = load_dictionary()
    return _DICT_CACHE


def _sig(v, digits=4):
    """표시용 유효숫자 반올림 (아주 싼 화폐도 0으로 뭉개지지 않게)."""
    if v is None:
        return None
    try:
        return float(f"{v:.{digits}g}")
    except (TypeError, ValueError):
        return v


def _pullback_pct(last, peak):
    """72h 고점 대비 현재가 위치(%): 0=고점, 음수=눌림, 계산 불가면 None."""
    if last is None or not peak or peak <= 0 or last <= 0:
        return None
    v = (last / peak - 1.0) * 100.0
    if v > 0.0:
        v = 0.0
    return round(v, 2)


def compute_ranking(days=7, min_vol_d=10, both_up=1, sort="score", limit=30,
                    pullback=0, pb_base="div", db_path=None, dictionary=None,
                    cat=None, categories=None, show_all=0):
    """로컬 SQLite만 읽어 기간별 '우상향 랭킹'을 계산한다 (네트워크 호출 없음).

    - 기준 시각 end_ts = MAX(ts) (DB가 조금 오래돼 있어도 최근 구간 기준으로 동작)
    - days>0: end_ts - days*86400 ~ end_ts, days==0: DB 전체
    - 기준 화폐(DIVINE/CHAOS) 행은 제외
    - 시작/끝 가격은 각 3개 관측의 중위값(관측 6개 미만이면 첫/끝 값)으로 이상치 완화
    - 점수 = min(DIV 등락률, 500) * R2(로그가 선형회귀 결정계수) * max(0.2, 1-|MDD|/100)
      (기울기 <= 0 또는 DIV 등락률 <= 0 이면 0점)
    - pb72_div = (마지막 DIV가 / 최근 72시간 DIV 고점 - 1) * 100 (<= 0)
      pb72_ch  = (마지막 CH가  / 최근 72시간 CH 고점  - 1) * 100 (<= 0)
      각자 자기 통화의 market_pair 평균가로 계산하고, 기간과 무관하게 end_ts 기준
      최근 72시간 고점을 쓴다.
    - pb_base="div"(기본) 또는 "ch": 어느 통화 기준 pb72 를 pb72 필드·pullback 필터·
      sort="pb72" 정렬에 쓸지 고른다. 행에는 pb72Div·pb72Ch 를 둘 다 담고
      pb72 는 선택한 기준 값을 가리킨다.
    - cat: 거래소 카테고리 이름(예: "에센스"). 비우면 전체. categories 로 {short_id: 카테고리}
      맵을 주입할 수 있고, 없으면 poe2/dicts/exchange_categories.json 을 읽는다.
    - show_all=1: 카테고리 전량 표시 모드. DB에 등장한 해당 카테고리 품목 전부를 후보로 두고
      관측 부족·CH 전용·기간 내 무거래 품목도 행으로 낸다(없는 수치는 null). 이때도
      min_vol_d>0 / both_up=1 / pullback=1 을 주면 그 필터는 그대로 적용된다.
      limit<=0 은 무제한.
    """
    t0 = time.perf_counter()
    try:
        days = int(days)
    except (TypeError, ValueError):
        days = 7
    if days not in (0, 1, 3, 7):
        days = 7
    try:
        min_vol_d = max(0.0, float(min_vol_d))
    except (TypeError, ValueError):
        min_vol_d = 10.0
    both_up = 0 if str(both_up).strip().lower() in ("0", "false", "") else 1
    pullback = 0 if str(pullback).strip().lower() in ("0", "false", "") else 1
    show_all = 0 if str(show_all).strip().lower() in ("0", "false", "") else 1
    pb_base = "ch" if str(pb_base).strip().lower() == "ch" else "div"
    # 거래소 카테고리 필터: 빈 값/전체면 필터 없음(기존과 동일), 모르는 이름이면 결과 0개
    cat = str(cat or "").strip()
    if cat in ("전체", "all", "ALL", "*"):
        cat = ""
    if sort not in RANK_SORTS:
        sort = "score"
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        limit = 30
    # limit<=0 은 무제한(카테고리 전량 표시용), 그 외에는 최대 5000까지
    limit = 0 if limit <= 0 else min(5000, max(1, limit))

    con = connect(db_path or DB_PATH)
    try:
        min_ts, end_ts, total_rows = con.execute(
            "SELECT MIN(ts), MAX(ts), COUNT(*) FROM prices").fetchone()
        out_meta = {
            "days": days, "minVolD": min_vol_d, "bothUp": bool(both_up),
            "pullback": bool(pullback), "pbBase": pb_base.upper(),
            "cat": cat,
            "sort": sort, "limit": limit,
            "showAll": bool(show_all), "catTotal": 0,
            "windowStart": None, "windowEnd": None,
            "totalCandidates": 0, "matched": 0, "minPts": 0,
            "spanDays": 0.0, "totalRows": total_rows or 0,
        }
        if not total_rows or end_ts is None:
            out_meta["items"] = []
            out_meta["elapsedMs"] = round((time.perf_counter() - t0) * 1000, 1)
            return out_meta

        start_ts = end_ts - days * 86400 if days > 0 else min_ts
        win_start = max(start_ts, min_ts) if days > 0 else min_ts
        # 72h 고점 구간은 랭킹 기간과 무관하게 end_ts 기준 최근 72시간.
        # days=1 이어도 72시간을 한 번의 인덱스 스캔으로 함께 읽는다.
        pb_cut = end_ts - 72 * 3600
        fetch_start = min(win_start, max(min_ts, pb_cut))
        distinct_hours = con.execute(
            "SELECT COUNT(DISTINCT ts) FROM prices WHERE ts >= ? AND ts <= ?",
            (win_start, end_ts)).fetchone()[0] or 0
        if not distinct_hours:
            out_meta["windowStart"], out_meta["windowEnd"] = win_start, end_ts
            out_meta["items"] = []
            out_meta["elapsedMs"] = round((time.perf_counter() - t0) * 1000, 1)
            return out_meta

        base_min = RANK_MIN_PTS.get(days, 12)
        min_pts = max(3, min(base_min, int(distinct_hours * 0.5)))
        span_days = max(1.0 / 24.0, (end_ts - win_start) / 86400.0)
        log = math.log

        def summarize(kind, tsl, avgl, vll):
            # 72h 고점(peak72)은 DIV/CH 각각 조회 구간 전체에서, 랭킹 지표는 win_start 이후만 쓴다
            p = 0.0
            for i in range(len(tsl)):
                if tsl[i] >= pb_cut and avgl[i] > p:
                    p = avgl[i]
            peak72 = p if p > 0 else None
            i0 = 0
            nall = len(tsl)
            while i0 < nall and tsl[i0] < win_start:
                i0 += 1
            if i0:
                tsl = tsl[i0:]
                avgl = avgl[i0:]
                vll = vll[i0:]
            nn = len(tsl)
            if nn == 0:
                return {"n": 0, "chg": None, "vol": 0.0, "last": None,
                        "r2": 0.0, "slope": 0.0, "mdd": 0.0, "peak72": peak72}
            vsum = sum(vll)
            if nn >= 6:
                start_med = sorted(avgl[:3])[1]
                end_med = sorted(avgl[-3:])[1]
            else:
                start_med = avgl[0]
                end_med = avgl[-1]
            chg = (end_med / start_med - 1.0) * 100.0 if start_med > 0 else None
            res = {"n": nn, "chg": chg, "vol": vsum, "last": avgl[-1],
                   "peak72": peak72}
            if kind != "DIV":
                return res
            sx = sy = sxx = sxy = syy = 0.0
            peak = 0.0
            dd_min = 0.0
            for i in range(nn):
                x = (tsl[i] - end_ts) / 3600.0
                a = avgl[i]
                y = log(a)
                sx += x
                sy += y
                sxx += x * x
                sxy += x * y
                syy += y * y
                if a > peak:
                    peak = a
                dd = (a / peak - 1.0) * 100.0
                if dd < dd_min:
                    dd_min = dd
            denx = nn * sxx - sx * sx
            deny = nn * syy - sy * sy
            if denx > 1e-12 and deny > 1e-18:
                cov = nn * sxy - sx * sy
                slope = cov / denx
                r2 = (cov * cov) / (denx * deny)
                if r2 > 1.0:
                    r2 = 1.0
            else:
                slope = 0.0
                r2 = 0.0
            res.update(r2=r2, slope=slope, mdd=dd_min, peak72=peak72)
            return res

        # item, cur, ts 순으로 정렬된 스트림을 (item, cur) 그룹 단위로 소비한다
        # (idx_prices_item 을 그대로 타면 ORDER BY 임시 정렬(TEMP B-TREE) 없이 스트림된다)
        cur = con.execute(
            "SELECT item, cur, ts, avg, COALESCE(vol_cur, 0) FROM prices INDEXED BY idx_prices_item "
            "WHERE ts >= ? AND ts <= ? AND item NOT IN (?, ?) AND avg > 0 "
            "ORDER BY item, cur, ts",
            (fetch_start, end_ts, DIVINE, CHAOS))
        groups = {}
        g_item = None
        g_cur = None
        tsl = []
        avgl = []
        vll = []
        for item, kind, ts, avg, vc in cur:
            if item != g_item or kind != g_cur:
                if g_item is not None:
                    groups.setdefault(g_item, {})[g_cur] = summarize(
                        g_cur, tsl, avgl, vll)
                g_item, g_cur = item, kind
                tsl = []
                avgl = []
                vll = []
            tsl.append(ts)
            avgl.append(avg)
            vll.append(vc)
        if g_item is not None:
            groups.setdefault(g_item, {})[g_cur] = summarize(
                g_cur, tsl, avgl, vll)
        # 전량 표시 모드: 랭킹 루프의 후보를 기간 내 관측이 있는 품목이 아니라
        # DB에 등장한 전체 품목으로 잡는다(관측 0인 품목도 null 행으로).
        universe = None
        if show_all:
            universe = [r[0] for r in con.execute(
                "SELECT DISTINCT item FROM prices ORDER BY item")]
    finally:
        con.close()

    dic = dictionary if dictionary is not None else _default_dictionary()
    cat_map = None
    if cat:
        cat_map = categories if categories is not None else load_categories()[1]
    rows = []
    total_candidates = 0
    if show_all:
        # 카테고리 전량 표시: DB에 등장한 품목을 전부 후보로 두고(관측 0·CH 전용·저거래량·
        # 최소관측 미달 포함) 수치가 없는 값만 null 로 둔다.
        candidates = list(universe or [])
        if cat:
            candidates = [it for it in candidates
                          if cat_map.get(short_id(it), CAT_OTHER) == cat]
    else:
        candidates = list(groups.keys())

    for item in candidates:
        g = groups.get(item) or {}
        if show_all:
            d = g.get("DIV")
            ch = g.get("CH")
            has_d = bool(d and d.get("n", 0) > 0)
            has_ch = bool(ch and ch.get("n", 0) > 0)
            total_candidates += 1
            pts_div = d["n"] if d else 0
            pts_ch = ch["n"] if ch else 0
            div_chg = d["chg"] if has_d else None
            ch_chg = ch["chg"] if has_ch else None
            vol_d = (d["vol"] / span_days) if has_d else 0.0
            # 수동으로 켠 필터는 전량 표시 모드에서도 그대로 작동한다
            if min_vol_d > 0 and (not has_d or vol_d < min_vol_d):
                continue
            if both_up and not ((div_chg is not None and div_chg > 0) and
                                (ch_chg is not None and ch_chg > 0)):
                continue
            peak72_div = d.get("peak72") if has_d else None
            peak72_ch = ch.get("peak72") if has_ch else None
            pb72_div = _pullback_pct(d["last"], peak72_div) if has_d else None
            pb72_ch = _pullback_pct(ch["last"], peak72_ch) if has_ch else None
            if pb_base == "ch":
                pb72, peak72 = pb72_ch, peak72_ch
            else:
                pb72, peak72 = pb72_div, peak72_div
            if pullback and (pb72 is None or pb72 < -35.0 or pb72 > -7.0):
                continue
            if has_d and d["slope"] > 0 and d["chg"] > 0:
                gain = min(d["chg"], 500.0)
                hold = max(0.2, 1.0 - abs(d["mdd"]) / 100.0)
                score = gain * d["r2"] * hold
            elif has_d:
                score = 0.0
            else:
                score = None
            sid = short_id(item)
            e = dic.get(sid, {})
            rows.append({
                "id": item, "sid": sid,
                "ko": e.get("ko", sid), "en": e.get("en", sid), "fee": e.get("fee"),
                "lastDiv": _sig(d["last"]) if has_d else None,
                "lastCh": _sig(ch["last"]) if has_ch else None,
                "divChg": round(div_chg, 2) if div_chg is not None else None,
                "chChg": round(ch_chg, 2) if ch_chg is not None else None,
                "r2": round(d["r2"], 3) if has_d else None,
                "slope": round(d["slope"], 5) if has_d else None,
                "mdd": round(d["mdd"], 2) if has_d else None,
                "pb72": pb72,
                "pb72Div": pb72_div, "pb72Ch": pb72_ch,
                "pb72Base": pb_base.upper(),
                "peak72": _sig(peak72) if peak72 is not None else None,
                "peak72Div": _sig(peak72_div) if peak72_div is not None else None,
                "peak72Ch": _sig(peak72_ch) if peak72_ch is not None else None,
                "volDPerDay": round(vol_d, 1) if has_d else None,
                "volChPerDay": round(ch["vol"] / span_days, 1) if has_ch else None,
                "score": round(score, 2) if score is not None else None,
                "ptsDiv": pts_div, "ptsCh": pts_ch,
            })
            continue
        # ---------------- 기존 랭킹 경로 (전체 탭 기본값)
        if cat and cat_map.get(short_id(item), CAT_OTHER) != cat:
            continue
        d = g.get("DIV")
        if not d or d["n"] < min_pts or d["chg"] is None:
            continue
        total_candidates += 1
        ch = g.get("CH")
        ch_chg = ch["chg"] if ch and ch["n"] >= min_pts else None
        pts_ch = ch["n"] if ch else 0
        vol_d = d["vol"] / span_days
        if vol_d < min_vol_d:
            continue
        if d["chg"] <= 0:
            continue
        if both_up and not (ch_chg is not None and ch_chg > 0):
            continue
        peak72_div = d.get("peak72")
        peak72_ch = ch.get("peak72") if ch else None
        pb72_div = _pullback_pct(d["last"], peak72_div)
        pb72_ch = _pullback_pct(ch["last"], peak72_ch) if ch else None
        if pb_base == "ch":
            pb72, peak72 = pb72_ch, peak72_ch
        else:
            pb72, peak72 = pb72_div, peak72_div
        if pullback and (pb72 is None or pb72 < -35.0 or pb72 > -7.0):
            continue
        if d["slope"] > 0 and d["chg"] > 0:
            gain = min(d["chg"], 500.0)
            hold = max(0.2, 1.0 - abs(d["mdd"]) / 100.0)
            score = gain * d["r2"] * hold
        else:
            score = 0.0
        sid = short_id(item)
        e = dic.get(sid, {})
        last_ch = ch["last"] if ch else None
        vol_ch = (ch["vol"] / span_days) if ch else 0.0
        rows.append({
            "id": item, "sid": sid,
            "ko": e.get("ko", sid), "en": e.get("en", sid), "fee": e.get("fee"),
            "lastDiv": _sig(d["last"]),
            "lastCh": _sig(last_ch) if last_ch is not None else None,
            "divChg": round(d["chg"], 2),
            "chChg": round(ch_chg, 2) if ch_chg is not None else None,
            "r2": round(d["r2"], 3),
            "slope": round(d["slope"], 5),
            "mdd": round(d["mdd"], 2),
            "pb72": pb72,
            "pb72Div": pb72_div, "pb72Ch": pb72_ch,
            "pb72Base": pb_base.upper(),
            "peak72": _sig(peak72) if peak72 is not None else None,
            "peak72Div": _sig(peak72_div) if peak72_div is not None else None,
            "peak72Ch": _sig(peak72_ch) if peak72_ch is not None else None,
            "volDPerDay": round(vol_d, 1),
            "volChPerDay": round(vol_ch, 1),
            "score": round(score, 2),
            "ptsDiv": d["n"], "ptsCh": pts_ch,
        })
    matched = len(rows)

    # 정렬: null(계산 불가)은 항상 맨 뒤로
    def _big(v, default=-1e18):
        return v if v is not None else default

    if sort == "div_chg":
        rows.sort(key=lambda r: (r["divChg"] is not None, _big(r["divChg"]),
                                 _big(r["score"]), _big(r["r2"])), reverse=True)
    elif sort == "ch_chg":
        rows.sort(key=lambda r: (r["chChg"] is not None,
                                 _big(r["chChg"]),
                                 _big(r["score"])), reverse=True)
    elif sort == "r2":
        rows.sort(key=lambda r: (r["r2"] is not None, _big(r["r2"]),
                                 _big(r["score"])), reverse=True)
    elif sort == "mdd":
        rows.sort(key=lambda r: (r["mdd"] is not None, _big(r["mdd"]),
                                 _big(r["score"])), reverse=True)
    elif sort == "pb72":
        # 눌림이 깊은 순(오름차순: -32% → -8% → 0%), 계산 불가(None)는 맨 뒤
        rows.sort(key=lambda r: (r["pb72"] is None,
                                 r["pb72"] if r["pb72"] is not None else 0.0,
                                 r["score"] is None,
                                 -(r["score"] if r["score"] is not None else 0.0)))
    elif sort == "vol":
        rows.sort(key=lambda r: (r["volDPerDay"] is not None, _big(r["volDPerDay"]),
                                 _big(r["score"])), reverse=True)
    else:
        rows.sort(key=lambda r: (r["score"] is not None, _big(r["score"]),
                                 r["divChg"] is not None, _big(r["divChg"]),
                                 r["r2"] is not None, _big(r["r2"])), reverse=True)

    out_meta.update({
        "items": rows[:limit] if limit > 0 else rows,
        "windowStart": win_start, "windowEnd": end_ts,
        "totalCandidates": total_candidates, "matched": matched,
        "minPts": min_pts, "spanDays": round(span_days, 3),
        "showAll": bool(show_all),
        "catTotal": len(candidates) if show_all else 0,
        "elapsedMs": round((time.perf_counter() - t0) * 1000, 1),
    })
    return out_meta


# ---------------------------------------------------------------- 웹 UI
HTML = r"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<title>PoE2 화폐 시세 차트</title>
<style>
body{background:#14161a;color:#e6e6e6;font-family:'Malgun Gothic',sans-serif;margin:16px}
input,button,select{background:#1e2128;color:#e6e6e6;border:1px solid #3a3f4a;border-radius:6px;padding:6px 10px}
button{cursor:pointer} button.on{background:#2d4a7a}
#search{width:340px} #results{position:absolute;background:#1e2128;border:1px solid #3a3f4a;max-height:300px;min-width:340px;overflow:auto;z-index:9}
#results div{padding:6px 10px;cursor:pointer} #results div:hover{background:#2d4a7a} #results div.active{background:#2d4a7a;outline:1px solid #5c8ae0}
.row{margin:8px 0;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
#summary{color:#bcd} #tip{position:fixed;background:#000d;border:1px solid #555;padding:8px;border-radius:6px;pointer-events:none;display:none;font-size:13px;white-space:pre;z-index:20}
.chip{background:#24304a;border-radius:12px;padding:3px 10px;cursor:pointer}
#legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:#cbd5e1;margin:4px 0 6px}
#legend .lg{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
#legend .sw{display:inline-block;width:20px;height:0;border-top:3px solid #fff}
#legend .swb{display:inline-block;width:14px;height:10px;border-radius:2px}
#rankWrap{margin-top:16px}
#rankWrap h3{margin:18px 0 8px;font-size:17px}
#rankWrap h3 .sub{color:#889;font-size:12px;font-weight:normal}
.rlab{color:#889;font-size:12px;margin-left:6px}
.rsep{display:inline-block;width:1px;height:20px;background:#333;margin:0 4px}
#rankTable{width:100%;border-collapse:collapse;font-size:13px;margin-top:4px}
#rankTable th{background:#1e2128;color:#9ab;text-align:left;padding:8px;border-bottom:1px solid #3a3f4a;white-space:nowrap;user-select:none}
#rankTable th.num,#rankTable td.num{text-align:right;font-variant-numeric:tabular-nums}
#rankTable th[data-sort]{cursor:pointer}
#rankTable th[data-sort]:hover{color:#fff}
#rankTable th.active{color:#fff;background:#24304a}
#rankTable th.active::after{content:' ▼';font-size:10px}
#rankTable th[data-sort="pb72"].active::after{content:' ▲';font-size:10px}
#rankTable td.pb-sweet{color:#5eead4;font-weight:700;background:#173b3a}
#rankTable td.pb-none{color:#889}
#rankTable td .pb-alt{color:#889;font-size:11px;font-weight:400}
#rankTable td{padding:7px 8px;border-bottom:1px solid #23262d;white-space:nowrap}
#rankTable tbody tr{cursor:pointer}
#rankTable tbody tr:hover{background:#1e2430}
#rankTable td.rk-no{color:#889}
#rankTable .ko{font-weight:600}
#rankTable .en{color:#889;font-size:11px}
#rankTable .up{color:#7be495} #rankTable .dn{color:#ff8a8a} #rankTable .warn{color:#e8a33d} #rankTable .muted{color:#889}
#rankTable .rk-score{font-weight:700;color:#ffd479}
#rankTable .rk-empty{color:#889;text-align:center;padding:20px}
#rankNote{color:#889;font-size:12px;line-height:1.55;margin-top:8px}
#rkMeta{color:#889;font-size:12px}
#catRow{margin-top:6px;align-items:flex-start}
#catTabs{display:flex;flex-wrap:wrap;gap:6px;flex:1}
#catTabs button{padding:4px 11px;border-radius:14px;font-size:13px;border:1px solid #3a3f4a;background:#1a1d24;color:#cbd5e1}
#catTabs button:hover{background:#24304a;color:#fff}
#catTabs button.on{background:#2d4a7a;border-color:#5c8ae0;color:#fff;font-weight:700}
#catTabs button .cnt{font-size:11px;color:#8fa3c4;margin-left:5px;font-weight:400}
#catTabs button.on .cnt{color:#dbe7ff}
#catTabs button.zero{opacity:.45}
#catItems{max-width:320px}
</style></head><body>
<h2>PoE2 화폐 교환소 시간별 시세 (Conquerors of Wraeclast)</h2>
<div class="row" id="catRow">
 <span class="rlab">카테고리</span>
 <div id="catTabs" role="tablist" aria-label="거래소 카테고리"></div>
</div>
<div class="row" style="position:relative">
 <input id="search" placeholder="아이템 한글/영문 부분 검색" autocomplete="off">
 <div id="results" style="display:none;top:38px"></div>
 <select id="catItems" title="선택한 카테고리의 품목 목록"><option value="">품목 선택…</option></select>
 <span id="picked"></span>
 <button id="fav">☆ 즐겨찾기</button><span id="favs"></span>
</div>
<div class="row">
 <button data-days="1">24시간</button><button data-days="3">3일</button>
 <button data-days="7">7일</button><button data-days="0" class="on">시즌 전체</button>
 <input type="datetime-local" id="from"><input type="datetime-local" id="to">
 <button id="custom">직접 지정</button>
</div>
<div class="row">
 <label><input type="checkbox" id="ovRate"> 1D→CH 환율 오버레이</label>
 <label><input type="checkbox" id="ovExt"> 저가/고가 점선 (이상치 주의)</label>
 <label><input type="checkbox" id="ovMa"> 이동평균선 (24시간)</label>
 <button id="collectBtn">새 시간대 수집</button><span id="collectMsg"></span>
</div>
<div id="summary"></div>
<div id="legend"></div>
<canvas id="chart" width="1180" height="560" style="width:100%;background:#191c21;border:1px solid #333"></canvas>
<div id="tip"></div>
<p style="color:#889">평균가 = 거래량 가중 체결 평균(volume_traded 비율). 저가/고가는 비율 극값이라 이상 거래 하나로 튈 수 있습니다.
카오스 오브의 DIV가는 1D→CH 환율의 역수로 계산한 파생값입니다. 비교: 검색 결과에서 Alt+클릭하면 최대 3개까지 겹쳐 봅니다(비교선은 DIV가, 자체 축 정규화 없음).</p>
<div id="rankWrap">
<h3>📈 우상향 랭킹 <span class="sub">(로컬 DB 스캔 · 기간 안에 꾸준히 오르는 품목)</span></h3>
<div class="row">
 <span class="rlab">기간</span>
 <button data-rkdays="1">24시간</button><button data-rkdays="3">3일</button><button data-rkdays="7" class="on">7일</button><button data-rkdays="0">시즌 전체</button>
 <span class="rsep"></span>
 <span class="rlab">일 거래량</span>
 <button data-minvol="0">전체</button><button data-minvol="10" class="on">10D+/일</button><button data-minvol="50">50D+/일</button><button data-minvol="200">200D+/일</button>
 <span class="rsep"></span>
 <label><input type="checkbox" id="rkBoth" checked> DIV·CH 동반 상승만 (인플레 착시 제거)</label>
 <label><input type="checkbox" id="rPull"> 눌림목만 (-7~-35%)</label>
 <span class="rsep"></span>
 <span class="rlab">72h 눌림 기준</span>
 <button data-pbbase="div" class="on" title="DIV 가격 기준 최근 72시간 고점 대비 현재가">DIV</button><button data-pbbase="ch" title="CH 가격 기준 최근 72시간 고점 대비 현재가">CH</button>
 <button id="rkRefresh">↻ 새로고침</button>
</div>
<div class="row" style="margin-top:0"><span id="rkMeta"></span></div>
<div style="overflow-x:auto">
<table id="rankTable">
 <thead><tr>
  <th>#</th><th>아이템</th><th class="num">현재 DIV</th><th class="num">현재 CH</th>
  <th class="num" data-sort="div_chg">DIV 등락</th><th class="num" data-sort="ch_chg">CH 등락</th>
  <th class="num" data-sort="r2">꾸준함 R²</th><th class="num" data-sort="mdd">최대낙폭 MDD</th>
  <th class="num" data-sort="pb72" id="pbTh" title="최근 72시간 DIV 고점 대비 현재가 위치 (클릭 시 깊게 눌린 순)">72h 눌림 (DIV)</th>
  <th class="num" data-sort="vol">일거래량(DIV)</th><th class="num">수수료(골드)</th>
  <th class="num" data-sort="score">점수</th>
 </tr></thead>
 <tbody></tbody>
</table>
</div>
<div id="rankNote">점수 = min(DIV 등락률, 500%) × R²(로그가 선형회귀 결정계수: 우상향이 얼마나 곧은지) × 보유계수(1 − |MDD|/100, 최소 0.2). 기울기가 0 이하이거나 DIV 등락률이 0 이하면 0점. 시작·끝 가격은 각 3개 관측의 중위값으로 이상치를 완화하고, 기간 내 최소 관측 수(24시간 12·3일 30·7일 60·시즌 96개)를 못 채운 품목은 뺍니다. 72h 눌림 = 최근 72시간 <span id="pbNote">DIV</span> 고점 대비 현재가 (0%면 고점, -7~-35%가 눌림목 구간, 머리글 클릭 시 깊게 눌린 순, 셀 아래 작은 글씨는 다른 통화 기준 값).<br>※ 데이터는 왜 오르는지(패치·유행·너프)는 모르니, 상위 후보만 차트·호가창으로 직접 확인하세요. 전체 랭킹에서는 기준 화폐(DIV/CH) 제외. 카테고리 탭은 조건 없이 해당 카테고리 품목을 전량 표시합니다(관측 부족·CH 전용은 —, 정렬 시 하단). 행 클릭 = 보던 차트 기간 그대로 두고 종목만 변경 · Alt+클릭 = 비교 추가.</div>
</div>
<script>
let ITEMS=[], picked=[], series={}, rateSeries=[];
let CATS=[], catSel='';
const $=id=>document.getElementById(id);
const fmt=(v,d=4)=>v==null?'—':(+v).toLocaleString('ko-KR',{maximumFractionDigits:d});
const kst=ts=>new Date(ts*1000).toLocaleString('ko-KR',{timeZone:'Asia/Seoul',hour12:false});
async function loadItems(){ITEMS=await(await fetch('/api/items')).json();renderFavs();renderCatTabs();populateCatItems();}
function nameOf(id){const it=ITEMS.find(x=>x.id===id);return it?it.ko+' ('+it.en+')':id.split('/').pop();}
async function loadCats(){
 try{const d=await(await fetch('/api/categories')).json();CATS=(d&&Array.isArray(d.order))?d.order:[];}
 catch(e){CATS=[];}
 renderCatTabs();
}
function catCount(c){let n=0;for(const x of ITEMS)if(x.cat===c)n++;return n;}
function renderCatTabs(){
 const box=$('catTabs'); if(!box)return;
 let html=`<button data-cat="" class="${catSel===''?'on':''}">전체<span class="cnt">${ITEMS.length}</span></button>`;
 CATS.forEach(c=>{const n=catCount(c);
  html+=`<button data-cat="${esc(c)}" class="${catSel===c?'on':''}${(!n&&catSel!==c)?' zero':''}">${esc(c)}<span class="cnt">${n}</span></button>`;});
 const other=catCount('기타');
 if(other)html+=`<button data-cat="기타" class="${catSel==='기타'?'on':''}">기타<span class="cnt">${other}</span></button>`;
 box.innerHTML=html;
 box.querySelectorAll('button').forEach(b=>b.onclick=()=>setCat(b.dataset.cat));
}
function catPool(){return catSel?ITEMS.filter(x=>x.cat===catSel):ITEMS;}
function populateCatItems(){
 const sel=$('catItems'); if(!sel)return;
 const cur=picked[0]||'';
 const list=catPool().slice().sort((a,b)=>String(a.ko).localeCompare(String(b.ko),'ko'));
 sel.innerHTML=`<option value="">품목 선택… (${list.length})</option>`+
  list.map(x=>`<option value="${esc(x.id)}"${x.id===cur?' selected':''}>${esc(x.ko)} (${esc(x.en)})</option>`).join('');
}
function syncRankControls(){
 document.querySelectorAll('[data-minvol]').forEach(x=>x.classList.toggle('on',+x.dataset.minvol===rk.minVol));
 const b=$('rkBoth'); if(b)b.checked=!!rk.bothUp;
 const p=$('rPull'); if(p)p.checked=!!rk.pullback;
}
function setCat(c){
 catSel=c||'';
 renderCatTabs(); populateCatItems(); closeHits(); $('results').innerHTML='';
 if($('search').value.trim())searchNow();
 rk.cat=catSel;
 if(catSel){
  // 카테고리 탭 = 무조건 전량 표시: 동반상승·최소 거래량·눌림목 해제, limit 무제한, 데이터 부족·CH 전용도 행으로
  rk.minVol=0; rk.bothUp=0; rk.pullback=0; rk.limit=0; rk.showAll=1;
 }else{
  // 전체 탭 = 우상향 랭킹 기본값 복원
  rk.minVol=10; rk.bothUp=1; rk.pullback=0; rk.limit=30; rk.showAll=0;
 }
 syncRankControls();
 loadRanking();
}
let currentHits=[], activeIdx=-1;
function setActive(i,scroll=true){
 const rows=$('results').querySelectorAll('div'); if(!rows.length)return;
 activeIdx=Math.max(0,Math.min(rows.length-1,i));
 rows.forEach((d,j)=>d.classList.toggle('active',j===activeIdx));
 if(scroll)rows[activeIdx].scrollIntoView({block:'nearest'});
}
function closeHits(){$('results').style.display='none';activeIdx=-1;}
function chooseHit(i,add){
 const it=currentHits[i]; if(!it)return;
 $('search').value=it.ko;
 closeHits();
 pick(it.id,!!add);
}
$('search').oninput=searchNow;
function searchNow(){
 const q=$('search').value.trim().toLowerCase(), box=$('results');
 currentHits=[]; activeIdx=-1;
 if(!q){box.innerHTML='';box.style.display='none';return;}
 currentHits=catPool().filter(x=>x.ko.toLowerCase().includes(q)||x.en.toLowerCase().includes(q)||x.id.toLowerCase().includes(q)).slice(0,30);
 box.innerHTML=currentHits.map((x,i)=>`<div data-id="${x.id}" data-i="${i}">${x.ko} · ${x.en}${x.fee!=null?' · 골드 '+x.fee.toLocaleString():''}</div>`).join('');
 box.style.display=currentHits.length?'block':'none';
 box.querySelectorAll('div').forEach((d,i)=>{
  d.onmousemove=()=>{if(activeIdx!==i)setActive(i,false);};
  d.onclick=ev=>chooseHit(i,ev.altKey);
 });
 if(currentHits.length)setActive(0,false);
}
$('catItems').onchange=e=>{
 const id=e.target.value; if(!id)return;
 const it=ITEMS.find(x=>x.id===id);
 if(it)$('search').value=it.ko;
 closeHits(); return pick(id,false);
};
$('search').onkeydown=e=>{
 if(e.isComposing||e.keyCode===229)return;
 const box=$('results'), open=box.style.display!=='none'&&currentHits.length>0;
 if(e.key==='ArrowDown'){if(!open)return;e.preventDefault();setActive(activeIdx<0?0:(activeIdx+1)%currentHits.length);}
 else if(e.key==='ArrowUp'){if(!open)return;e.preventDefault();setActive(activeIdx<=0?currentHits.length-1:activeIdx-1);}
 else if(e.key==='Enter'){if(!open)return;e.preventDefault();chooseHit(activeIdx>=0?activeIdx:0,e.altKey);}
 else if(e.key==='Escape'){if(box.style.display!=='none'){e.preventDefault();closeHits();}}
};
document.addEventListener('mousedown',e=>{
 const t=e.target; if(t===$('search')||(t.closest&&t.closest('#results')))return;
 if($('results').style.display!=='none')closeHits();
});
async function pick(id,add){
 if(add){if(!picked.includes(id)&&picked.length<3)picked.push(id);}
 else picked=[id];
 $('picked').textContent=picked.map(nameOf).join('  vs  ');
 populateCatItems();
 await loadSeries();
}
let range={from:0,to:9999999999};
function applyChartDays(d){
 document.querySelectorAll('[data-days]').forEach(x=>x.classList.toggle('on',+x.dataset.days===d));
 const now=Math.floor(Date.now()/1000);
 range=d?{from:now-d*86400,to:now}:{from:0,to:now};
}
document.querySelectorAll('[data-days]').forEach(b=>b.onclick=async()=>{
 applyChartDays(+b.dataset.days); await loadSeries();
});
$('custom').onclick=async()=>{
 const f=$('from').value,t=$('to').value; if(!f||!t)return;
 range={from:Math.floor(new Date(f).getTime()/1000),to:Math.floor(new Date(t).getTime()/1000)};
 await loadSeries();
};
['ovRate','ovExt','ovMa'].forEach(id=>$(id).onchange=draw);
async function loadSeries(){
 series={};
 for(const id of picked)
   series[id]=await(await fetch(`/api/series?item=${encodeURIComponent(id)}&from=${range.from}&to=${range.to}`)).json();
 rateSeries=await(await fetch(`/api/series?item=${encodeURIComponent('Metadata/Items/Currency/CurrencyModValues')}&from=${range.from}&to=${range.to}`)).json();
 draw(); summarize();
}
function summarize(){
 if(!picked.length)return;
 const s=series[picked[0]]; if(!s||!s.length){$('summary').textContent='데이터 없음 — 먼저 수집하세요.';return;}
 const chg=(arr,k)=>{const v=arr.filter(r=>r[k]!=null);return v.length>1?(v[v.length-1][k]/v[0][k]-1)*100:null;};
 const ext=(k,fn)=>{const v=s.filter(r=>r[k]!=null);return v.length?v.reduce((a,r)=>fn(r[k],a[k])===r[k]?r:a):{div:null,ts:s[0].ts};};
 const lo=ext('div',Math.min),hi=ext('div',Math.max);
 const it=ITEMS.find(x=>x.id===picked[0]);
 $('summary').textContent=`기간 등락률 DIV ${fmt(chg(s,'div'),2)}% · CH ${fmt(chg(s,'ch'),2)}% | `+
  `최저 ${fmt(lo.div)} DIV (${kst(lo.ts)}) · 최고 ${fmt(hi.div)} DIV (${kst(hi.ts)}) | `+
  `고정 골드 수수료 ${it&&it.fee!=null?it.fee.toLocaleString()+'골드/개':'미확인'}`;
}
function ma(arr,k,hours){let lo=0,sum=0,cnt=0;return arr.map(r=>{
 while(arr[lo].ts<=r.ts-hours*3600){if(arr[lo][k]!=null){sum-=arr[lo][k];cnt--;}lo++;}
 if(r[k]!=null){sum+=r[k];cnt++;}return cnt?sum/cnt:null;});}
let geom=null;
function renderLegend(){
 const line=(c,dash)=>`<span class="sw" style="border-top:3px ${dash?'dashed':'solid'} ${c}"></span>`;
 const box=c=>`<span class="swb" style="background:${c}"></span>`;
 const lg=t=>`<span class="lg">${t}</span>`;
 const main=picked[0]&&ITEMS.find(x=>x.id===picked[0]);
 const cmp=['#ff6b9d','#7be495'];
 const out=[
  lg(line('#4da3ff')+(main?main.ko+' ':'')+'DIV 평균가 (좌측 축)'),
  lg(line('#e8a33d')+'CH 평균가 (우측 축)'),
  lg(box('#3a5a8a')+'거래량 (개수)'),
 ];
 picked.slice(1,3).forEach((id,i)=>{const it=ITEMS.find(x=>x.id===id);
  out.push(lg(line(cmp[i])+(it?it.ko:id.split('/').pop())+' DIV 평균가'));});
 if($('ovRate').checked)out.push(lg(line('#b48cff',true)+'1D→CH 환율'));
 if($('ovExt').checked)out.push(lg(line('#c66',true)+line('#6c6',true)+'저가 / 고가 (이상치 주의)'));
 if($('ovMa').checked)out.push(lg(line('#fff')+'24시간 이동평균 (DIV)'));
 $('legend').innerHTML=out.join('');
}
function draw(){
 renderLegend();
 const c=$('chart'),ctx=c.getContext('2d'),W=c.width,H=c.height;
 ctx.clearRect(0,0,W,H); if(!picked.length)return;
 const main=series[picked[0]]||[]; if(!main.length)return;
 const L=80,R=80,T=32,B=90,PW=W-L-R,PH=H-T-B;
 const tsAll=picked.flatMap(id=>(series[id]||[]).map(r=>r.ts));
 const t0=Math.min(...tsAll),t1=Math.max(...tsAll);
 const X=ts=>L+(t1===t0?PW/2:(ts-t0)/(t1-t0)*PW);
 const vals=(arr,k)=>arr.map(r=>r[k]).filter(v=>v!=null);
 const divV=picked.flatMap(id=>vals(series[id]||[],'div'));
 const chV=vals(main,'ch');
 if($('ovExt').checked){divV.push(...vals(main,'divLow'),...vals(main,'divHigh'));}
 const scale=v=>{v=v.filter(x=>isFinite(x));if(!v.length)return[0,1];
  let lo=Math.min(...v),hi=Math.max(...v);const nonneg=lo>=0;
  if(lo===hi){lo-=Math.abs(lo)*0.1||1;hi+=Math.abs(hi)*0.1||1;}
  const p=(hi-lo)*0.05;return[nonneg?Math.max(0,lo-p):lo-p,hi+p];};
 const [dLo,dHi]=scale(divV),[cLo,cHi]=chV.length?scale(chV):[0,1];
 const YD=v=>T+PH-(v-dLo)/(dHi-dLo)*PH, YC=v=>T+PH-(v-cLo)/(cHi-cLo)*PH;
 ctx.strokeStyle='#333';ctx.fillStyle='#9ab';ctx.font='12px sans-serif';
 for(let i=0;i<=4;i++){const y=T+PH*i/4;ctx.beginPath();ctx.moveTo(L,y);ctx.lineTo(L+PW,y);ctx.stroke();
  ctx.fillText(fmt(dHi-(dHi-dLo)*i/4),8,y+4);ctx.fillText(fmt(cHi-(cHi-cLo)*i/4,2),L+PW+8,y+4);}
 ctx.fillText('DIV 평균가',8,T-12);ctx.fillText('CH 평균가',L+PW+8,T-12);
 // X축 시각 라벨: 양 끝은 플롯 안쪽에 맞춰 정렬(마지막 라벨이 우측 Y축 눈금과 겹치지 않게), 우측 Y축 최하단 눈금과도 줄을 분리
 for(let i=0;i<=4;i++){const ts=t0+(t1-t0)*i/4,lbl=kst(ts).slice(5,16);
  if(i===0){ctx.textAlign='left';ctx.fillText(lbl,L,H-B+22);}
  else if(i===4){ctx.textAlign='right';ctx.fillText(lbl,L+PW,H-B+22);}
  else{ctx.textAlign='center';ctx.fillText(lbl,X(ts),H-B+22);}
 }
 ctx.textAlign='left';
 // 거래량 막대 (CH 시장 품목 개수, 없으면 DIV 시장)
 const vols=main.map(r=>r.volCh??r.volDiv??0),vMax=Math.max(...vols,1);
 ctx.fillStyle='#3a5a8a';
 main.forEach((r,i)=>{const v=vols[i],h=v/vMax*55;ctx.fillRect(X(r.ts)-1,H-30-h,2,h);});
 ctx.fillStyle='#9ab';ctx.fillText('거래량(개수)',L,H-8);
 const line=(arr,k,Y,color,dash=[])=>{ctx.strokeStyle=color;ctx.setLineDash(dash);ctx.beginPath();let pen=false;
  arr.forEach((r,i)=>{const v=typeof k==='function'?k(r,i):r[k];if(v==null){pen=false;return;}
   const x=X(r.ts),y=Y(v);pen?ctx.lineTo(x,y):ctx.moveTo(x,y);pen=true;});ctx.stroke();ctx.setLineDash([]);};
 if($('ovExt').checked){line(main,'divLow',YD,'#c66',[4,4]);line(main,'divHigh',YD,'#6c6',[4,4]);
  ctx.fillStyle='#e99';ctx.fillText('저가/고가 점선 — 이상치 주의',L+10,T+14);}
 line(main,'ch',YC,'#e8a33d');
 const colors=['#4da3ff','#ff6b9d','#7be495'];
 picked.forEach((id,i)=>line(series[id]||[],'div',YD,colors[i]));
 if($('ovMa').checked){const m=ma(main,'div',24);line(main,(r,i)=>m[i],YD,'#fff');}
 if($('ovRate').checked&&rateSeries.length){
  const rv=vals(rateSeries,'ch');const[rLo,rHi]=scale(rv);
  line(rateSeries,'ch',v=>T+PH-(v-rLo)/(rHi-rLo)*PH,'#b48cff',[2,3]);
  ctx.fillStyle='#b48cff';ctx.fillText('1D→CH '+fmt(rv[rv.length-1],1),L+10,T+30);}
 geom={main,X,t0,t1,L,PW};
}
// 툴팁을 커서 오른쪽/아래에 두되, 뷰포트·차트 영역 끝을 넘으면 왼쪽/위로 뒤집고 경계 안으로 고정한다.
// #tip은 position:fixed이므로 좌표는 clientX/clientY(뷰포트 기준)를 쓴다.
function placeTip(tip,cx,cy,rect){
 const pad=8,ox=14,oy=10;
 const vw=document.documentElement.clientWidth||window.innerWidth||0;
 const vh=document.documentElement.clientHeight||window.innerHeight||0;
 const tw=tip.offsetWidth,th=tip.offsetHeight;
 let minX=pad,maxX=vw-pad-tw,minY=pad,maxY=vh-pad-th;
 if(rect){
  minX=Math.max(minX,rect.left+pad);maxX=Math.min(maxX,rect.right-pad-tw);
  minY=Math.max(minY,rect.top+pad);maxY=Math.min(maxY,rect.bottom-pad-th);
 }
 let x=cx+ox,y=cy+oy;
 if(x>maxX)x=cx-tw-ox;
 if(y>maxY)y=cy-th-oy;
 x=Math.min(Math.max(x,minX),Math.max(minX,maxX));
 y=Math.min(Math.max(y,minY),Math.max(minY,maxY));
 x=Math.min(Math.max(x,pad),Math.max(pad,vw-pad-tw));
 y=Math.min(Math.max(y,pad),Math.max(pad,vh-pad-th));
 tip.style.left=Math.round(x)+'px';tip.style.top=Math.round(y)+'px';
}
$('chart').onmousemove=e=>{
 if(!geom)return;const r=e.target.getBoundingClientRect();
 const x=(e.clientX-r.left)*e.target.width/r.width;
 const ts=geom.t0+(x-geom.L)/geom.PW*(geom.t1-geom.t0);
 const row=geom.main.reduce((a,b)=>Math.abs(b.ts-ts)<Math.abs(a.ts-ts)?b:a);
 let rate=rateSeries.reduce((a,b)=>!a||Math.abs(b.ts-row.ts)<Math.abs(a.ts-row.ts)?b:a,null);
 if(rate&&Math.abs(rate.ts-row.ts)>3600)rate=null;
 const it=ITEMS.find(x=>x.id===picked[0]);
 const tip=$('tip');
 tip.textContent=`${kst(row.ts)}\nCH가 ${fmt(row.ch,2)} · DIV가 ${fmt(row.div)}\n`+
  `거래량 CH ${fmt(row.volCh,0)}개 · DIV ${fmt(row.volDiv,0)}개\n`+
  `1D→CH ${rate?fmt(rate.ch,1):'—'} · 골드 수수료 ${it&&it.fee!=null?it.fee.toLocaleString():'미확인'}`;
 tip.style.display='block';
 placeTip(tip,e.clientX,e.clientY,r);
};
$('chart').onmouseleave=()=>$('tip').style.display='none';
let collecting=false;
const kstYmd=ts=>new Date(ts*1000+9*3600*1000).toISOString().slice(0,16).replace('T',' ');
function collectMsgText(s){
 const cur=s.current_ts?` (${kstYmd(s.current_ts)} KST)`:'';
 let t=`수집 중… ${s.done||0}/${s.total||0}${cur} · ok ${s.ok||0} / 404 ${s.skip404||0} / 오류 ${s.error||0}`;
 if(s.note&&s.note!=='fetching')t+=` · ${s.note}`;
 return t;
}
function pollCollect(onFinish){
 if(collecting)return;
 collecting=true;
 $('collectBtn').disabled=true;
 const tick=async()=>{
  let s;
  try{
   s=await(await fetch('/api/sync-hours/status',{cache:'no-store'})).json();
  }catch(e){
   $('collectMsg').textContent='수집 상태 확인 실패: '+e;
   setTimeout(tick,1500);
   return;
  }
  if(s.running){
   $('collectMsg').textContent=collectMsgText(s);
   setTimeout(tick,600);
   return;
  }
  collecting=false;
  $('collectBtn').disabled=false;
  if(!onFinish)return;
  let msg=(s.total||0)===0?'추가할 새 시간대 없음':`완료: ok ${s.ok||0}시간, 404 ${s.skip404||0}, 오류 ${s.error||0}`;
  if(s.error_msg)msg+=' · 오류: '+s.error_msg;
  $('collectMsg').textContent=msg;
  await Promise.all([loadItems(),loadSeries(),loadRanking()]);
 };
 tick();
}
$('collectBtn').onclick=async()=>{
 if(collecting)return;
 $('collectMsg').textContent='수집 시작 중…';
 $('collectBtn').disabled=true;
 let r;
 try{
  r=await(await fetch('/api/sync-hours',{method:'POST',cache:'no-store',body:''})).json();
 }catch(e){
  $('collectBtn').disabled=false;
  $('collectMsg').textContent='수집 요청 실패: '+e;
  return;
 }
 if(r.state&&r.state.running)$('collectMsg').textContent=collectMsgText(r.state);
 pollCollect(true);
};
let rk={days:7,minVol:10,bothUp:1,sort:'score',pullback:0,pbBase:'div',cat:'',limit:30,showAll:0}, rankData=null;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtP=v=>{if(v==null)return '—';const a=Math.abs(v);
 if(a>=100)return (+v).toLocaleString('ko-KR',{maximumFractionDigits:2});
 if(a>=0.01)return (+v).toLocaleString('ko-KR',{maximumFractionDigits:4});
 return (+v).toPrecision(3);};
const pct=(v,d=1)=>v==null?'—':(v>0?'+':'')+(+v).toFixed(d)+'%';
async function loadRanking(){
 const tb=$('rankTable').querySelector('tbody');
 $('rkMeta').textContent='불러오는 중…';
 const q=new URLSearchParams({days:rk.days,min_vol_d:rk.minVol,both_up:rk.bothUp,pullback:rk.pullback,pb_base:rk.pbBase,sort:rk.sort,limit:rk.limit,show_all:rk.showAll});
 if(rk.cat)q.set('cat',rk.cat);
 try{
  const d=await(await fetch('/api/ranking?'+q.toString())).json();
  rankData=d; renderRanking(d);
 }catch(e){
  $('rkMeta').textContent='랭킹 불러오기 실패: '+e; tb.innerHTML='';
 }
}
function renderRanking(d){
 document.querySelectorAll('#rankTable th[data-sort]').forEach(th=>th.classList.toggle('active',th.dataset.sort===d.sort));
 document.querySelectorAll('[data-pbbase]').forEach(b=>b.classList.toggle('on',b.dataset.pbbase===rk.pbBase));
 const bb=(d.pbBase||'DIV').toUpperCase();
 $('pbTh').textContent='72h 눌림 ('+bb+')';
 $('pbTh').title=`최근 72시간 ${bb} 고점 대비 현재가 위치 (클릭 시 깊게 눌린 순)`;
 $('pbNote').textContent=bb;
 const fmtT=ts=>ts==null?'—':kst(ts).slice(0,16);
 const shown=(d.items||[]).length;
 const tail=`${d.pullback?` · 눌림목 -7~-35%만 (${bb})`:''} · 72h 기준 ${bb} · ${fmtT(d.windowStart)} ~ ${fmtT(d.windowEnd)} · ${d.elapsedMs}ms`;
 if(d.cat){
  const total=(d.catTotal!=null)?d.catTotal:(d.showAll?d.matched:d.totalCandidates);
  $('rkMeta').textContent=`카테고리 ${d.cat} · ${shown}/${total}개 표시`+
   (d.showAll?'':` · 조건 충족 ${d.matched}개 / 최소관측 통과 ${d.totalCandidates}개 (최소 ${d.minPts}관측)`)+tail;
 }else{
  $('rkMeta').textContent=`조건 충족 ${d.matched}개 / 최소관측 통과 ${d.totalCandidates}개 (최소 ${d.minPts}관측)`+tail;
 }
 const tb=$('rankTable').querySelector('tbody');
 if(!d.items||!d.items.length){
  tb.innerHTML=`<tr><td colspan="12" class="rk-empty">조건에 맞는 후보가 없습니다. — 거래량 기준을 낮추거나 'DIV·CH 동반 상승만'·'눌림목만' 체크를 풀어 보세요.</td></tr>`;
  return;
 }
 const ob=bb==='DIV'?'CH':'DIV';
 tb.innerHTML=d.items.map((it,i)=>{
  const dcls=it.divChg==null?'muted':(it.divChg>0?'up':'dn'), ccls=it.chChg==null?'muted':(it.chChg>0?'up':'dn');
  const mcls=it.mdd==null?'muted':(it.mdd<=-40?'dn':(it.mdd<0?'warn':'muted'));
  const pb72=it.pb72, pbsweet=pb72!=null&&pb72>=-35&&pb72<=-7;
  const pbcls=pbsweet?'num pb-sweet':(pb72==null?'num pb-none':'num');
  const pbOther=ob==='CH'?it.pb72Ch:it.pb72Div;
  const pbTitle=`${bb} 기준 ${pct(pb72,2)} · ${ob} 기준 ${pct(pbOther,2)}`;
  return `<tr data-id="${esc(it.id)}" data-ko="${esc(it.ko)}">
   <td class="rk-no">${i+1}</td>
   <td><div class="ko">${esc(it.ko)}</div><div class="en">${esc(it.en)}</div></td>
   <td class="num">${fmtP(it.lastDiv)}</td>
   <td class="num">${fmtP(it.lastCh)}</td>
   <td class="num ${dcls}">${pct(it.divChg)}</td>
   <td class="num ${ccls}">${pct(it.chChg)}</td>
   <td class="num">${it.r2==null?'—':(+it.r2).toFixed(2)}</td>
   <td class="num ${mcls}">${pct(it.mdd)}</td>
   <td class="${pbcls}" title="${esc(pbTitle)}"><div>${pct(pb72)}</div><div class="pb-alt">${ob} ${pct(pbOther)}</div></td>
   <td class="num">${it.volDPerDay==null?'—':Math.round(it.volDPerDay).toLocaleString('ko-KR')}</td>
   <td class="num">${it.fee!=null?it.fee.toLocaleString('ko-KR'):'—'}</td>
   <td class="num rk-score">${it.score==null?'—':(+it.score).toFixed(1)}</td>
  </tr>`;}).join('');
}
document.querySelectorAll('[data-rkdays]').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('[data-rkdays]').forEach(x=>x.classList.remove('on')); b.classList.add('on');
 rk.days=+b.dataset.rkdays; return loadRanking();
});
document.querySelectorAll('[data-minvol]').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('[data-minvol]').forEach(x=>x.classList.remove('on')); b.classList.add('on');
 rk.minVol=+b.dataset.minvol; return loadRanking();
});
$('rkBoth').onchange=()=>{rk.bothUp=$('rkBoth').checked?1:0; return loadRanking();};
$('rPull').onchange=()=>{rk.pullback=$('rPull').checked?1:0; return loadRanking();};
document.querySelectorAll('[data-pbbase]').forEach(b=>b.onclick=()=>{
 rk.pbBase=b.dataset.pbbase; return loadRanking();
});
$('rkRefresh').onclick=loadRanking;
document.querySelectorAll('#rankTable th[data-sort]').forEach(th=>th.onclick=()=>{
 rk.sort=th.dataset.sort; return loadRanking();
});
$('rankTable').querySelector('tbody').onclick=ev=>{
 const tr=ev.target.closest('tr'); if(!tr||!tr.dataset.id)return;
 const add=!!ev.altKey;
 if(!add)$('search').value=tr.dataset.ko||'';
 const p=pick(tr.dataset.id,add);
 $('chart').scrollIntoView({behavior:'smooth',block:'start'});
 return p;
};
function favs(){try{return JSON.parse(localStorage.getItem('poe2favs')||'[]')}catch{return[]}}
function renderFavs(){$('favs').innerHTML=favs().map(id=>`<span class="chip" data-id="${id}">${nameOf(id)}</span>`).join(' ');
 $('favs').querySelectorAll('.chip').forEach(ch=>ch.onclick=()=>pick(ch.dataset.id,false));}
$('fav').onclick=()=>{if(!picked.length)return;let f=favs();
 f=f.includes(picked[0])?f.filter(x=>x!==picked[0]):[...f,picked[0]];
 localStorage.setItem('poe2favs',JSON.stringify(f));renderFavs();};
renderLegend();
loadCats();
loadItems();
loadRanking();
(async()=>{
 try{
  const s=await(await fetch('/api/sync-hours/status',{cache:'no-store'})).json();
  if(s.running){$('collectMsg').textContent=collectMsgText(s);pollCollect(true);}
 }catch(e){}
})();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    dictionary = {}
    categories = None  # None이면 poe2/dicts/exchange_categories.json을 읽는다(테스트에서는 dict로 바꿔 꽂을 수 있음)
    collect_lock = threading.Lock()
    collect_state_lock = threading.Lock()
    collect_state = {
        "running": False, "done": 0, "total": 0, "ok": 0, "skip404": 0,
        "error": 0, "rows": 0, "current_ts": None, "note": "",
        "started_at": None, "finished_at": None, "error_msg": "",
    }

    @classmethod
    def _collect_snapshot(cls):
        with cls.collect_state_lock:
            return dict(cls.collect_state)

    def log_message(self, *a):
        pass

    def _json(self, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        self.wfile.write(body)

    def _drain_body(self):
        """Content-Length만큼 요청 본문을 읽어 버린다.

        본문을 남긴 채 소켓을 닫으면 Windows 루프백에서 TCP RST
        (WSAECONNRESET)가 생겨 Chrome이 POST를 'Failed to fetch'로 실패시킬 수 있다.
        """
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except (TypeError, ValueError):
            n = 0
        if n <= 0:
            return
        try:
            self.rfile.read(min(n, 65536))
        except Exception:  # noqa: BLE001 - 본문 소거 실패가 응답을 막지 않게
            pass

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            self.wfile.write(body)
        elif u.path == "/api/items":
            con = connect()
            ids = [r[0] for r in con.execute(
                "SELECT DISTINCT item FROM prices ORDER BY item")]
            con.close()
            cmap = self.categories if isinstance(self.categories, dict) else load_categories()[1]
            out = []
            for full in ids:
                e = self.dictionary.get(short_id(full), {})
                out.append({"id": full, "en": e.get("en", short_id(full)),
                            "ko": e.get("ko", short_id(full)), "fee": e.get("fee"),
                            "cat": cmap.get(short_id(full), CAT_OTHER)})
            self._json(out)
        elif u.path == "/api/categories":
            cmap = self.categories if isinstance(self.categories, dict) else load_categories()[1]
            order = load_categories()[0]
            if not order:
                order = sorted(set(cmap.values()))
            counts = {c: 0 for c in order}
            for v in cmap.values():
                counts[v] = counts.get(v, 0) + 1
            self._json({"order": order, "counts": counts, "total": len(cmap)})
        elif u.path == "/api/series":
            item = q.get("item", [""])[0]
            frm = int(q.get("from", ["0"])[0] or 0)
            raw_to = int(q.get("to", ["0"])[0] or 0)
            to = raw_to if raw_to > 0 else 9999999999
            con = connect()
            rows = con.execute(
                "SELECT ts,cur,avg,low,high,vol_item FROM prices "
                "WHERE item=? AND ts BETWEEN ? AND ? ORDER BY ts",
                (item, frm, to)).fetchall()
            con.close()
            by_ts = {}
            for ts, cur, avg, low, high, vol in rows:
                r = by_ts.setdefault(ts, {"ts": ts, "div": None, "ch": None,
                                           "divLow": None, "divHigh": None,
                                           "volDiv": None, "volCh": None})
                if cur == "DIV":
                    r.update(div=avg, divLow=low, divHigh=high, volDiv=vol)
                else:
                    r.update(ch=avg, volCh=vol)
            self._json([by_ts[k] for k in sorted(by_ts)])
        elif u.path == "/api/ranking":
            def _qi(key, default):
                try:
                    return int(float(q.get(key, [str(default)])[0]))
                except (TypeError, ValueError):
                    return default
            days = _qi("days", 7)
            min_vol = max(0, _qi("min_vol_d", 10))
            both_up = 0 if q.get("both_up", ["1"])[0].strip().lower() in (
                "0", "false", "") else 1
            pullback = 0 if q.get("pullback", ["0"])[0].strip().lower() in (
                "0", "false", "") else 1
            pb_base = "ch" if q.get("pb_base", ["div"])[0].strip().lower() == "ch" else "div"
            cat = q.get("cat", [""])[0].strip()
            sort = q.get("sort", ["score"])[0]
            limit = _qi("limit", 30)
            limit = 0 if limit <= 0 else max(1, min(5000, limit))
            show_all = 0 if q.get("show_all", ["0"])[0].strip().lower() in (
                "0", "false", "") else 1
            self._json(compute_ranking(
                days=days, min_vol_d=min_vol, both_up=both_up, sort=sort,
                limit=limit, pullback=pullback, pb_base=pb_base,
                dictionary=self.dictionary, cat=cat, categories=self.categories,
                show_all=show_all))
        elif u.path == "/api/sync-hours/status":
            self._json(self._collect_snapshot())
        else:
            self.send_error(404)

    def do_POST(self):
        self._drain_body()
        if urllib.parse.urlparse(self.path).path == "/api/sync-hours":
            print(f"[collect] {time.strftime('%H:%M:%S')} POST /api/sync-hours 수신",
                  flush=True)
            if not self.collect_lock.acquire(blocking=False):
                print("[collect] 이미 수집 중 — busy 응답", flush=True)
                self._json({"started": False, "busy": True,
                            "state": self._collect_snapshot()})
                return
            cls = type(self)
            with cls.collect_state_lock:
                cls.collect_state.clear()
                cls.collect_state.update({
                    "running": True, "done": 0, "total": 0, "ok": 0,
                    "skip404": 0, "error": 0, "rows": 0, "current_ts": None,
                    "note": "", "started_at": int(time.time()),
                    "finished_at": None, "error_msg": "",
                })

            def update_state(snap):
                with cls.collect_state_lock:
                    cls.collect_state.update({
                        "done": snap.get("done", 0),
                        "total": snap.get("total", 0),
                        "ok": snap.get("ok", 0),
                        "skip404": snap.get("skip404", 0),
                        "error": snap.get("error", 0),
                        "rows": snap.get("rows", 0),
                        "current_ts": snap.get("current_ts"),
                        "note": snap.get("note") or "",
                    })

            def runner():
                try:
                    collect(log=print, progress=update_state)
                except Exception as e:  # noqa: BLE001 - 스레드 예외를 상태로 보존
                    print(f"[collect] 오류: {type(e).__name__}: {e}", flush=True)
                    with cls.collect_state_lock:
                        cls.collect_state["error_msg"] = f"{type(e).__name__}: {e}"
                finally:
                    with cls.collect_state_lock:
                        cls.collect_state["running"] = False
                        cls.collect_state["finished_at"] = int(time.time())
                    cls.collect_lock.release()
                    print(f"[collect] {time.strftime('%H:%M:%S')} 완료", flush=True)

            threading.Thread(target=runner, daemon=True,
                             name="price-collect").start()
            print("[collect] 수집 시작", flush=True)
            self._json({"started": True, "busy": False,
                        "state": self._collect_snapshot()})
        else:
            self.send_error(404)


def serve(port=8765, open_browser=True):
    Handler.dictionary = load_dictionary()
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"차트 서버: {url}  (Ctrl+C 종료)")
    if open_browser:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    p = argparse.ArgumentParser(description="PoE2 화폐 시세 차트")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect", help="증분 수집")
    c.add_argument("--limit", type=int, help="최대 수집 시간 수(테스트용)")
    c.add_argument("--start", type=int, default=START_TS)
    c.add_argument("--end", type=int)
    s = sub.add_parser("serve", help="차트 웹 서버")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--no-browser", action="store_true")
    sub.add_parser("status", help="수집 현황")
    a = p.parse_args()
    if a.cmd == "collect":
        collect(start=a.start, end=a.end, limit=a.limit)
    elif a.cmd == "serve":
        serve(port=a.port, open_browser=not a.no_browser)
    else:
        status()


if __name__ == "__main__":
    main()
