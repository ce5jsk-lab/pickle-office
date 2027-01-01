"""경로석(Waystone) 0.1초 가치 판독기 — ce5jsk-lab/dlrjs `waystone.js` 100% 이식 (순수 로직).

원본: https://github.com/ce5jsk-lab/dlrjs `waystone.js`
  - MEASURED_RULES : POE2WAY 실측 가치 조건표 전문 (고유 72개 · 하한 P10 "X카부터" / 보통 P50 "보통 Y카")
  - parse_waystone : Ctrl+C · Ctrl+Alt+C 한글 복사본 파서 (5대 보상 eff·mr·ir·ws·ps 파싱)
  - DANGER_RULES   : 🔴 위험 6종 · 🟡 주의 6종 옵션 감지
  - grade_waystone : 실측 조건표 매칭 → 최고 보통가(P50) / 최고 하한가(P10) · 매칭 상위 3개 · 추천 액션

overlay.py `Alt+4` 단축키가 이 모듈을 호출한다 — 게임에서 경로석 위에 마우스만 올리고 Alt+4 1번:
overlay 가 Ctrl+C 1회를 대신 보내고 클립보드를 딱 1회만 읽는다(백그라운드 클립보드 감시 없음 · GGG 약관 준수).

이 모듈은 Tk/클립보드에 의존하지 않는 순수 로직이라 단위 테스트가 그대로 가능하다.
"""
from __future__ import annotations

import functools
import re

# ================================================================ 5대 보상 옵션 (key = brief 약칭 eff/mr/ir/ws/ps)
STATS = [
    {"key": "eff", "label": "몬스터 효율",       "compact": "효"},
    {"key": "mr",  "label": "몬스터 희귀도",     "compact": "희"},
    {"key": "ir",  "label": "아이템 희귀도",     "compact": "매"},
    {"key": "ws",  "label": "경로석 출현 확률", "compact": "경"},
    {"key": "ps",  "label": "무리 규모",         "compact": "무"},
]
STAT_BY_KEY = {s["key"]: s for s in STATS}
STAT_BY_LABEL = {s["label"]: s["key"] for s in STATS}
STAT_KEYS = tuple(s["key"] for s in STATS)

# MEASURED_RULES — POE2WAY 실측 조건표 전문(1카 13 · 2카 10 · 3카 22 · 4카 19 · 5카 28 → 중복 조건 제거 후 고유 72개).
# p10 = 하한(매물 상위 90% 이상, "~카부터") / p50 = 보통(중앙값). 하나만 맞아도 매칭이다.
# 원본 waystone.js 의 MEASURED_RULES_RAW 와 id·p10·p50·conds 완전 동일 (누락·오타 0건).
_MEASURED_RULES_RAW = [
    {"id": 1, "p10": 10, "p50": 60, "conds": [["eff", 18], ["mr", 50]]},
    {"id": 2, "p10": 10, "p50": 60, "conds": [["eff", 20], ["mr", 50]]},
    {"id": 3, "p10": 15, "p50": 50, "conds": [["eff", 18], ["mr", 45], ["ps", 20]]},
    {"id": 4, "p10": 14, "p50": 50, "conds": [["eff", 10], ["mr", 50], ["ws", 105]]},
    {"id": 5, "p10": 5, "p50": 50, "conds": [["eff", 15], ["mr", 50]]},
    {"id": 6, "p10": 5, "p50": 50, "conds": [["eff", 14], ["mr", 50]]},
    {"id": 7, "p10": 2, "p50": 50, "conds": [["eff", 28], ["mr", 45]]},
    {"id": 8, "p10": 15, "p50": 45, "conds": [["eff", 30], ["mr", 30]]},
    {"id": 9, "p10": 16, "p50": 40, "conds": [["mr", 60], ["ws", 115]]},
    {"id": 10, "p10": 13, "p50": 40, "conds": [["mr", 50], ["ws", 110]]},
    {"id": 11, "p10": 6, "p50": 40, "conds": [["eff", 10], ["mr", 45], ["ir", 10], ["ws", 120]]},
    {"id": 12, "p10": 3, "p50": 40, "conds": [["eff", 10], ["mr", 65], ["ir", 10]]},
    {"id": 13, "p10": 6, "p50": 35, "conds": [["mr", 50], ["ws", 105]]},
    {"id": 14, "p10": 5, "p50": 35, "conds": [["eff", 10], ["mr", 50], ["ir", 20]]},
    {"id": 15, "p10": 9, "p50": 30, "conds": [["mr", 50], ["ir", 20], ["ws", 105]]},
    {"id": 16, "p10": 6, "p50": 30, "conds": [["eff", 18], ["mr", 30], ["ws", 115]]},
    {"id": 17, "p10": 5, "p50": 30, "conds": [["eff", 18], ["mr", 30], ["ws", 110]]},
    {"id": 18, "p10": 12, "p50": 25, "conds": [["eff", 30], ["ws", 115]]},
    {"id": 19, "p10": 12, "p50": 25, "conds": [["mr", 50], ["ws", 105], ["ps", 20]]},
    {"id": 20, "p10": 10, "p50": 25, "conds": [["mr", 50], ["ir", 35]]},
    {"id": 21, "p10": 6, "p50": 25, "conds": [["mr", 50], ["ps", 20]]},
    {"id": 22, "p10": 6, "p50": 25, "conds": [["eff", 20], ["mr", 25], ["ws", 120]]},
    {"id": 23, "p10": 5, "p50": 25, "conds": [["eff", 18], ["mr", 25], ["ws", 110]]},
    {"id": 24, "p10": 7, "p50": 20, "conds": [["eff", 30], ["ir", 30]]},
    {"id": 25, "p10": 4, "p50": 20, "conds": [["eff", 20], ["mr", 20], ["ws", 120]]},
    {"id": 26, "p10": 3, "p50": 20, "conds": [["eff", 18], ["mr", 30], ["ws", 100]]},
    {"id": 27, "p10": 2, "p50": 20, "conds": [["mr", 50]]},
    {"id": 28, "p10": 8, "p50": 19, "conds": [["mr", 45], ["ir", 45], ["ws", 110]]},
    {"id": 29, "p10": 5, "p50": 19, "conds": [["mr", 45], ["ir", 10], ["ws", 120], ["ps", 26]]},
    {"id": 30, "p10": 2, "p50": 19, "conds": [["eff", 28], ["mr", 20], ["ws", 105]]},
    {"id": 31, "p10": 2, "p50": 19, "conds": [["eff", 20], ["mr", 30], ["ir", 10], ["ws", 95]]},
    {"id": 32, "p10": 5, "p50": 18, "conds": [["mr", 45], ["ir", 45]]},
    {"id": 33, "p10": 5, "p50": 18, "conds": [["eff", 20], ["mr", 20], ["ir", 45]]},
    {"id": 34, "p10": 3, "p50": 18, "conds": [["eff", 32]]},
    {"id": 35, "p10": 3, "p50": 18, "conds": [["mr", 45], ["ir", 40]]},
    {"id": 36, "p10": 9, "p50": 16, "conds": [["eff", 30], ["ps", 28]]},
    {"id": 37, "p10": 3, "p50": 16, "conds": [["eff", 30]]},
    {"id": 38, "p10": 2, "p50": 16, "conds": [["eff", 18], ["mr", 25], ["ws", 100]]},
    {"id": 39, "p10": 5, "p50": 15, "conds": [["eff", 20], ["mr", 25], ["ir", 35]]},
    {"id": 40, "p10": 4, "p50": 15, "conds": [["eff", 18], ["mr", 25], ["ir", 30]]},
    {"id": 41, "p10": 4, "p50": 15, "conds": [["eff", 20], ["mr", 30], ["ir", 20], ["ws", 90]]},
    {"id": 42, "p10": 5, "p50": 14, "conds": [["eff", 18], ["mr", 20], ["ws", 130], ["ps", 25]]},
    {"id": 43, "p10": 3, "p50": 14, "conds": [["eff", 18], ["ir", 55]]},
    {"id": 44, "p10": 3, "p50": 14, "conds": [["eff", 18], ["mr", 30], ["ir", 20]]},
    {"id": 45, "p10": 2, "p50": 14, "conds": [["eff", 18], ["ws", 110]]},
    {"id": 46, "p10": 4, "p50": 13, "conds": [["ws", 135]]},
    {"id": 47, "p10": 4, "p50": 13, "conds": [["eff", 20], ["ir", 45], ["ws", 130]]},
    {"id": 48, "p10": 2, "p50": 13, "conds": [["eff", 15], ["mr", 40], ["ir", 35]]},
    {"id": 49, "p10": 3, "p50": 12, "conds": [["eff", 20], ["ir", 45], ["ws", 125]]},
    {"id": 50, "p10": 3, "p50": 11, "conds": [["eff", 18], ["ir", 45], ["ws", 110]]},
    {"id": 51, "p10": 2, "p50": 11, "conds": [["eff", 20], ["mr", 10], ["ir", 35], ["ws", 100]]},
    {"id": 52, "p10": 5, "p50": 10, "conds": [["ir", 70]]},
    {"id": 53, "p10": 5, "p50": 10, "conds": [["eff", 18], ["mr", 30], ["ps", 25]]},
    {"id": 54, "p10": 2, "p50": 10, "conds": [["ws", 130]]},
    {"id": 55, "p10": 7, "p50": 9, "conds": [["eff", 10], ["ir", 60], ["ps", 20]]},
    {"id": 56, "p10": 6, "p50": 9, "conds": [["ps", 40]]},
    {"id": 57, "p10": 5, "p50": 9, "conds": [["ir", 70], ["ps", 20]]},
    {"id": 58, "p10": 5, "p50": 9, "conds": [["eff", 18], ["mr", 30], ["ps", 20]]},
    {"id": 59, "p10": 1, "p50": 9, "conds": [["eff", 10], ["mr", 40], ["ir", 40]]},
    {"id": 60, "p10": 3, "p50": 8, "conds": [["ir", 60], ["ws", 125]]},
    {"id": 61, "p10": 3, "p50": 8, "conds": [["ir", 60], ["ws", 135], ["ps", 20]]},
    {"id": 62, "p10": 1, "p50": 8, "conds": [["eff", 18], ["ir", 35]]},
    {"id": 63, "p10": 3, "p50": 7, "conds": [["ps", 35]]},
    {"id": 64, "p10": 3, "p50": 7, "conds": [["ws", 110], ["ps", 35]]},
    {"id": 65, "p10": 3, "p50": 7, "conds": [["ws", 110], ["ps", 38]]},
    {"id": 66, "p10": 2, "p50": 7, "conds": [["mr", 20], ["ir", 60]]},
    {"id": 67, "p10": 2, "p50": 7, "conds": [["eff", 10], ["mr", 30], ["ir", 50], ["ws", 110]]},
    {"id": 68, "p10": 1, "p50": 7, "conds": [["ws", 115]]},
    {"id": 69, "p10": 2, "p50": 6, "conds": [["ir", 60], ["ws", 110]]},
    {"id": 70, "p10": 3, "p50": 5, "conds": [["ir", 60], ["ps", 26]]},
    {"id": 71, "p10": 1, "p50": 4, "conds": [["ws", 110], ["ps", 32]]},
    {"id": 72, "p10": 1, "p50": 4, "conds": [["mr", 25], ["ir", 50]]},
]


def _build_rules(raw: list[dict]) -> list[dict]:
    out = []
    for r in raw:
        conds = [(c[0], c[1]) for c in r["conds"]]
        out.append({
            "id": r["id"],
            "p10": r["p10"],
            "p50": r["p50"],
            "conds": conds,
            "text": " & ".join(f"{STAT_BY_KEY[k]['label']} {v}%+" for k, v in conds),
            "cond_count": len(conds),
            "from": r["p10"],
            "typical": r["p50"],
            "short": " & ".join(f"{k} {v}+" for k, v in conds),
        })
    return out


MEASURED_RULES = _build_rules(_MEASURED_RULES_RAW)
VALUE_RULES = MEASURED_RULES


def get_rule(rule_id: int) -> dict | None:
    for r in MEASURED_RULES:
        if r["id"] == int(rule_id):
            return r
    return None


# ---------------------------------------------------------------- 위험·주의 옵션 키워드 (인게임 한글 문구 · waystone.js 동일)
DANGER_RULES = [
    {"level": "danger",  "key": "maxres",      "label": "최대 원소 저항 감소",            "rx": re.compile(r"최대 원소 저항")},
    {"level": "danger",  "key": "penetration", "label": "원소 저항 관통",                "rx": re.compile(r"관통")},
    {"level": "danger",  "key": "recovery",    "label": "생명력·에너지 보호막 회복량 감소", "rx": re.compile(r"생명력 및 에너지 보호막 회복량|생명력.*회복.*감소|에너지 보호막.*회복.*감소")},
    {"level": "danger",  "key": "crit",        "label": "치명타 확률/피해 보너스 증가",     "rx": re.compile(r"치명타 확률|치명타 피해 보너스")},
    {"level": "danger",  "key": "proj",        "label": "추가 투사체",                   "rx": re.compile(r"추가.*투사체")},
    {"level": "danger",  "key": "curse",       "label": "저주(시간의 사슬·쇠약화·원소 약화)", "rx": re.compile(r"주기적으로.*저주|시간의 사슬|쇠약화|원소 약화")},
    {"level": "caution", "key": "ground",      "label": "감전/점화/냉각 지대",          "rx": re.compile(r"감전 지대|점화 지대|냉각 지대")},
    {"level": "caution", "key": "flask",       "label": "플라스크 충전량 감소",          "rx": re.compile(r"플라스크 충전량")},
    {"level": "caution", "key": "curseEffect", "label": "저주 효과 감폭",               "rx": re.compile(r"저주 효과.*감폭")},
    {"level": "caution", "key": "monsterRes",  "label": "몬스터 원소 저항 증가",         "rx": re.compile(r"원소 저항 \+")},
    {"level": "caution", "key": "cooldown",    "label": "재사용 대기시간 회복",          "rx": re.compile(r"재사용 대기시간 회복")},
    {"level": "caution", "key": "ailment",     "label": "중독/출혈 유발",               "rx": re.compile(r"중독 유발|출혈 유발")},
]

DANGER_SHORT = {
    "maxres": "최대저항",
    "penetration": "관통",
    "recovery": "회복감폭",
    "crit": "치명",
    "proj": "투사체",
    "curse": "저주",
}
DANGER_ORDER = ("maxres", "penetration", "recovery", "crit", "proj", "curse")


# ================================================================ 파서 (waystone.js parseWaystone 동일)
def clean_lines(text) -> list[str]:
    return [
        l.strip()
        for l in str("" if text is None else text)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u00a0", " ")
        .split("\n")
    ]


def split_waystones(text) -> list[str]:
    """`아이템 종류: 경로석` 블록 단위로 분리 (여러 장 연속 붙여넣기 지원)."""
    lines = clean_lines(text)
    blocks: list[str] = []
    cur: list[str] | None = None
    for l in lines:
        if re.match(r"^아이템 종류:\s*경로석\s*$", l):
            if cur is not None:
                blocks.append("\n".join(cur))
            cur = [l]
        elif cur is not None:
            cur.append(l)
    if cur is not None:
        blocks.append("\n".join(cur))
    if not blocks:
        joined = "\n".join(lines)
        if joined.strip() and (
            re.search(r"경로석\s*\(\d+\s*등급\)", joined)
            or re.search(r"^몬스터 레벨:", joined, re.M)
        ):
            blocks.append(joined)
    return [b for b in blocks if b.strip()]


def parse_waystone(block) -> dict | None:
    raw = str("" if block is None else block)
    lines = [l for l in clean_lines(raw) if l]
    if not lines:
        return None
    item = {
        "raw": raw, "type": "", "name": "", "tier": None, "grade": None, "rarity": "",
        "monster_level": None, "item_level": None, "revives": None, "corrupted": False,
        "stats": {k: None for k in STAT_KEYS},
        "options": [], "risks": [], "dangers": [], "cautions": [],
    }

    # ---------- 구분선(--------)으로 섹션 분리
    sections: list[list[str]] = [[]]
    for l in lines:
        if re.match(r"^-{4,}$", l):
            sections.append([])
        else:
            sections[-1].append(l)
    header = sections[0] if sections else []

    for l in header:
        m = re.match(r"^아이템 종류:\s*(.+)$", l)
        if m:
            item["type"] = m.group(1).strip()
            continue
        m = re.match(r"^아이템 희귀도:\s*([^+\-\d][^()]*)$", l)
        if m:
            item["rarity"] = m.group(1).strip()
            continue
        if re.match(r"^타락", l):
            item["corrupted"] = True
    tier_idx = -1
    for i, l in enumerate(header):
        tm = re.match(r"^경로석\s*\((\d+)\s*등급\)$", l)
        if tm:
            tier_idx = i
            item["tier"] = int(tm.group(1))
            item["grade"] = tm.group(1) + "등급"
            break
    if tier_idx > 0:
        item["name"] = header[tier_idx - 1]

    # ---------- 메타·요약 수치 스캔 (모든 줄 대상, 앵커 기반이라 옵션 줄과 충돌 없음)
    for l in lines:
        m = re.match(r"^몬스터 레벨:\s*(\d+)", l)
        if m:
            if item["monster_level"] is None:
                item["monster_level"] = int(m.group(1))
            continue
        m = re.match(r"^아이템 레벨:\s*(\d+)", l)
        if m:
            item["item_level"] = int(m.group(1))
            continue
        m = re.match(r"^부활 횟수:\s*(\d+)", l)
        if m:
            item["revives"] = int(m.group(1))
            continue
        m = re.match(r"^([^:]+):\s*([+-]?\d+(?:\.\d+)?)\s*%", l)
        if m:
            key = STAT_BY_LABEL.get(m.group(1).strip())
            if key:
                try:
                    item["stats"][key] = float(m.group(2))
                except ValueError:
                    pass
            continue
        if re.match(r"^타락", l):
            item["corrupted"] = True

    # ---------- 옵션(명시적 속성) 섹션: "지도 장치에서 사용하면…" 안내 바로 앞 섹션
    help_idx = -1
    for s_idx, sec in enumerate(sections):
        for l in sec:
            if re.match(r"^지도 장치에서 사용하면", l):
                help_idx = s_idx
                break
        if help_idx >= 0:
            break
    mod_lines: list[str] | None = None
    if help_idx > 0:
        mod_lines = sections[help_idx - 1]
    elif len(sections) >= 4:
        mod_lines = sections[3]
    if mod_lines is None:
        mod_lines = [
            l for l in lines
            if not re.match(
                r"^(아이템 종류|아이템 희귀도|경로석\s*\(|몬스터 레벨|부활 횟수|아이템 레벨|지도 장치에서 사용하면|타락)",
                l,
            )
            and not re.match(r"^[^:]+:\s*[+-]?\d+(?:\.\d+)?\s*%", l)
            and not re.match(r"^-{4,}$", l)
        ]

    cur_opt: dict | None = None
    for l in mod_lines:
        if re.match(r"^\{.*\}$", l):
            nm = re.search(r'"([^"]+)"', l)
            kind = "prefix" if "접두" in l else ("suffix" if "접미" in l else "")
            cur_opt = {"kind": kind, "name": nm.group(1) if nm else "", "lines": [], "text": ""}
            item["options"].append(cur_opt)
            continue
        text = re.sub(r"\s+—\s+.*$", "", l).strip()
        if not text:
            continue
        if cur_opt is not None:
            cur_opt["lines"].append(text)
            continue
        # Ctrl+C(메타 줄 없음): 한 줄을 한 옵션으로 기록
        item["options"].append({"kind": "", "name": "", "lines": [text], "text": text})
    for o in item["options"]:
        o["text"] = " / ".join(o["lines"])

    # ---------- 위험/주의 옵션 감지 (옵션 줄 단위 · 원본 DANGER_RULES 순서 그대로)
    for o in item["options"]:
        for text in o["lines"]:
            for dr in DANGER_RULES:
                if dr["rx"].search(text):
                    risk = {
                        "level": dr["level"], "key": dr["key"], "label": dr["label"],
                        "text": text, "option": o["name"] or "",
                    }
                    item["risks"].append(risk)
                    if dr["level"] == "danger":
                        item["dangers"].append(risk)
                    else:
                        item["cautions"].append(risk)
    return item


# ================================================================ 실측 조건표 판별 (waystone.js gradeWaystone 동일)
def eval_rule(rule: dict, stats: dict) -> dict:
    evidence = []
    missing = []
    ok_all = True
    for key, min_v in rule["conds"]:
        v = stats.get(key)
        has = isinstance(v, (int, float)) and v == v  # NaN 제외
        ok = bool(has and v >= min_v)
        ev = {
            "stat": key, "label": STAT_BY_KEY[key]["label"], "min": min_v,
            "value": v if has else None, "ok": ok,
        }
        evidence.append(ev)
        if not ok:
            ok_all = False
            missing.append({
                "stat": key, "label": STAT_BY_KEY[key]["label"], "min": min_v,
                "value": v if has else None,
            })
    return {"ok": ok_all, "evidence": evidence, "missing": missing}


def _cmp_rule(a: dict, b: dict):
    return (
        (b["p50"] - a["p50"])
        or (b["p10"] - a["p10"])
        or (a["cond_count"] - b["cond_count"])
        or (a["rule_id"] - b["rule_id"])
    )


def grade_waystone(item: dict) -> dict:
    """실측 조건표(MEASURED_RULES)로 경로석 가치를 판정한다.

    - matched: 만족한 모든 규칙 (보통가 p50 내림차순 → 하한 p10 내림차순 → 옵션 수 오름차순 → 번호)
    - best_by_p50 / max_p50: 매칭 규칙 중 최고 보통가(중앙값)
    - best_by_p10 / max_p10: 매칭 규칙 중 최고 하한가(매물 상위 90% 이상 "~카부터")
    - verdict.badge: "하한(90% 이상): X카부터 · 보통(중간가): Y카" / 미해당이면 "1카 미만 (자사용)"
    - near_misses: 조건이 딱 1개만 부족한 규칙 (아쉬운 점)
    """
    stats = (item or {}).get("stats") or {}
    matched: list[dict] = []
    near: list[dict] = []
    for r in MEASURED_RULES:
        e = eval_rule(r, stats)
        if e["ok"]:
            matched.append({
                "rule_id": r["id"], "p10": r["p10"], "p50": r["p50"],
                "from": r["p10"], "typical": r["p50"], "cond_count": r["cond_count"],
                "text": r["text"], "short": r["short"], "conds": r["conds"],
                "evidence": e["evidence"],
            })
        elif len(e["missing"]) == 1:
            near.append({
                "rule_id": r["id"], "p10": r["p10"], "p50": r["p50"],
                "from": r["p10"], "typical": r["p50"], "cond_count": r["cond_count"],
                "text": r["text"], "short": r["short"],
                "missing": e["missing"][0],
            })
    matched.sort(key=lambda x: (-x["p50"], -x["p10"], x["cond_count"], x["rule_id"]))
    near.sort(key=functools.cmp_to_key(_cmp_rule))

    best_by_p50 = matched[0] if matched else None
    by_p10 = sorted(matched, key=lambda x: (-x["p10"], -x["p50"], x["cond_count"], x["rule_id"]))
    best_by_p10 = by_p10[0] if by_p10 else None
    max_p50 = best_by_p50["p50"] if best_by_p50 else None
    max_p10 = best_by_p10["p10"] if best_by_p10 else None

    zero_stats = [
        STAT_BY_KEY[k]["label"] for k in STAT_KEYS
        if not (isinstance(stats.get(k), (int, float)) and stats.get(k) > 0)
    ]
    gaps: list[str] = []
    if zero_stats:
        gaps.append("·".join(zero_stats) + " 0%")
    seen_gap: set[str] = set()
    gap_n = 0
    for n in near:
        if gap_n >= 3:
            break
        miss = n["missing"]
        sig = f"{miss['stat']}:{miss['min']}"
        if sig in seen_gap:
            continue
        seen_gap.add(sig)
        gap_n += 1
        cur = "없음" if miss["value"] is None else f"{miss['value']}%"
        gaps.append(f"#{n['rule_id']} {miss['label']} {miss['min']}%+ 미달 (현재 {cur})")

    tier_note = None
    if item and isinstance(item.get("tier"), (int, float)) and item["tier"] < 15:
        tier_note = f"{int(item['tier'])}등급 — 15등급 미만이라 시세가 낮게 형성됩니다(참고용)"

    if best_by_p50:
        verdict = {
            "source": "measured", "matched": True,
            "rule_id": best_by_p50["rule_id"],
            "best_p50_rule_id": best_by_p50["rule_id"],
            "best_p10_rule_id": best_by_p10["rule_id"],
            "p10": max_p10, "p50": max_p50, "floor": max_p10, "typical": max_p50,
            "badge": f"하한(90% 이상): {max_p10}카부터 · 보통(중간가): {max_p50}카",
            "tag": "실측 기준", "matched_count": len(matched),
        }
    else:
        verdict = {
            "source": "none", "matched": False, "rule_id": None,
            "best_p50_rule_id": None, "best_p10_rule_id": None,
            "p10": None, "p50": None, "floor": None, "typical": None, "matched_count": 0,
            "badge": "1카 미만 (자사용)", "tag": "실측 조건표 미해당",
        }
    return {
        "matched": matched, "top": matched[:5], "best": best_by_p50,
        "best_by_p50": best_by_p50, "best_by_p10": best_by_p10,
        "max_p50": max_p50, "max_p10": max_p10, "verdict": verdict,
        "near_misses": near, "zero_stats": zero_stats, "gaps": gaps, "tier_note": tier_note,
    }


def analyze_text(text) -> list[dict]:
    """텍스트(1장 이상) → [{ ...item, 'judge': grade_waystone(item) }]."""
    out: list[dict] = []
    for b in split_waystones(text):
        item = parse_waystone(b)
        if not item:
            continue
        item["judge"] = grade_waystone(item)
        out.append(item)
    return out


# ================================================================ 클립보드 1회 판독 · 액션 추천
NOT_WAYSTONE_MSG = "경로석이 아니에요 — 경로석 위에 마우스를 두고 Alt+4 1번"
EMPTY_CLIPBOARD_MSG = "클립보드가 비어 있어요 — 경로석 위에 마우스를 두고 Alt+4 1번"


def looks_like_waystone(text) -> bool:
    """경로석 복사본인지: `아이템 종류: 경로석` 또는 `경로석 (N등급)` 둘 중 하나라도 있으면 True."""
    s = str("" if text is None else text)
    return bool(
        re.search(r"아이템 종류:\s*경로석", s)
        or re.search(r"경로석\s*\(\d+\s*등급\)", s)
    )


def recommend_action(item: dict, judge: dict) -> str:
    """추천 액션 1줄 — 0카(바알 1방/폐기) · 🔴 지옥옵(되팔이 전용) · 판매가."""
    matched = bool(judge["verdict"]["matched"])
    if not matched:
        if item.get("corrupted"):
            return "0카 → 폐기/자사용"
        return "0카 → 바알 1방!"
    p50 = judge["max_p50"]
    if item.get("dangers"):
        return f"🔴 지옥옵 → 되팔이 전용! (보통 {p50}카)"
    if p50 >= 10:
        return f"보통 {p50}카 (판매/성채)"
    return f"보통 {p50}카 (판매)"


def compact_danger_keywords(dangers: list[dict], max_n: int = 2) -> str:
    """🔴 위험 옵션을 짧은 키워드 최대 2개로 압축 — 예: `관통·저주3` · `관통·치명`.

    저주(curse)는 발생한 저주 옵션 개수를 세어 `저주N` 으로 합친다 (원소 약화+쇠약화+시간의 사슬 → 저주3).
    키워드 순서는 DANGER_RULES 순서(최대저항 → 관통 → 회복감폭 → 치명 → 투사체 → 저주).
    """
    curse_count = sum(1 for d in dangers if d.get("key") == "curse")
    seen: list[str] = []
    for key in DANGER_ORDER:
        if key == "curse":
            if curse_count:
                seen.append(f"저주{curse_count}")
        elif any(d.get("key") == key for d in dangers):
            seen.append(DANGER_SHORT[key])
    return "·".join(seen[:max_n])


def _stat_line(item: dict) -> str:
    """2줄: `효29 희23 매41 경130 무15` — 0%·미검출 항목은 생략."""
    stats = item.get("stats") or {}
    parts: list[str] = []
    for s in STATS:
        v = stats.get(s["key"])
        if isinstance(v, (int, float)) and v > 0:
            iv = int(v) if float(v).is_integer() else v
            parts.append(f"{s['compact']}{iv}")
    return " ".join(parts)


def analyze_clipboard(text) -> dict:
    """Alt+4 1회용: 클립보드 텍스트 → 경로석 판독 결과 dict (순수 함수, Tk 무관)."""
    s = str("" if text is None else text)
    if not s.strip():
        return {"ok": False, "kind": "empty", "message": EMPTY_CLIPBOARD_MSG, "heat": "error"}
    if not looks_like_waystone(s):
        return {"ok": False, "kind": "not_waystone", "message": NOT_WAYSTONE_MSG, "heat": "error"}
    items = analyze_text(s)
    if not items:
        return {"ok": False, "kind": "not_waystone", "message": NOT_WAYSTONE_MSG, "heat": "error"}
    item = items[0]
    judge = item["judge"]
    matched = bool(judge["verdict"]["matched"])
    if not matched:
        heat = "zero"
    elif (judge["max_p10"] or 0) >= 10:
        heat = "hot"
    else:
        heat = "normal"
    return {
        "ok": True, "kind": "waystone", "item": item, "judge": judge,
        "items": items, "extra_count": max(0, len(items) - 1),
        "action": recommend_action(item, judge), "heat": heat,
    }


# ================================================================ 표시 포맷 (오버레이 초슬림 2줄 · 콘솔 상세)
def format_overlay_compact(result: dict) -> list[str]:
    """오버레이 전용 초슬림 표시 — 최대 2줄 (큰 글씨 0.1초 판독).

    1줄: 등급 배지 + 위험 아이콘만 — `🟢 4~20카 · 🔴관통·저주3` · `🔥 10~60카` · `⚪ 0카 · 바알!`
    2줄: 핵심 5대 수치 — `효29 희23 매41 경130 무15` (0% 항목 생략 · 없으면 생략)
    """
    if not result or not result.get("ok"):
        msg = (result or {}).get("message") or NOT_WAYSTONE_MSG
        head, _, tail = msg.partition(" — ")
        return ["⚠ " + (head or "경로석 판독 실패"), tail or "경로석 위에 마우스를 두고 Alt+4 1번"]

    item = result["item"]
    judge = result["judge"]
    matched = bool(judge["verdict"]["matched"])
    if not matched:
        tail = "폐기" if item.get("corrupted") else "바알!"
        line1 = f"⚪ 0카 · {tail}"
    else:
        p10, p50 = judge["max_p10"], judge["max_p50"]
        badge = "🔥" if (p10 or 0) >= 10 else "🟢"
        kw = compact_danger_keywords(item.get("dangers") or [])
        line1 = f"{badge} {p10}~{p50}카"
        if kw:
            line1 += f" · 🔴{kw}"
    lines = [line1]
    stats_line = _stat_line(item)
    if stats_line:
        lines.append(stats_line)
    return lines[:2]


def format_console_detail(result: dict) -> str:
    """콘솔 전용 상세 로그 — 아이템명·매칭 규칙 3개·주의 옵션 전체까지 여기에만 출력."""
    if not result or not result.get("ok"):
        msg = (result or {}).get("message") or NOT_WAYSTONE_MSG
        return f"[v3/경로석] ⚠ {msg}"

    item = result["item"]
    judge = result["judge"]
    verdict = judge["verdict"]
    compact = format_overlay_compact(result)
    lines = [f"[v3/경로석] {' / '.join(compact)}"]

    meta = []
    name = item.get("name") or "(이름 없음)"
    meta.append(name)
    if item.get("grade"):
        meta.append(item["grade"])
    if item.get("corrupted"):
        meta.append("타락")
    if item.get("monster_level") is not None:
        meta.append(f"몬스터Lv {item['monster_level']}")
    if item.get("item_level") is not None:
        meta.append(f"아이템Lv {item['item_level']}")
    if item.get("revives") is not None:
        meta.append(f"부활 {item['revives']}")
    if result.get("extra_count"):
        meta.append(f"외 {result['extra_count']}장")
    lines.append("  아이템: " + " · ".join(meta))

    if verdict["matched"]:
        value_txt = f"하한 {judge['max_p10']}카부터 · 보통 {judge['max_p50']}카 (매칭 {verdict['matched_count']}개)"
    else:
        value_txt = "1카 미만 (자사용 · 실측 조건표 미해당)"
    lines.append(f"  판정: {value_txt} · 추천: {result.get('action') or recommend_action(item, judge)}")
    if judge.get("tier_note"):
        lines.append(f"  참고: {judge['tier_note']}")
    for i, m in enumerate(judge.get("top", [])[:3], 1):
        lines.append(f"  규칙 {i}) #{m['rule_id']} {m['text']} → {m['p10']}부터 · 보통 {m['p50']}카")
    if not judge.get("matched"):
        for g in judge.get("gaps", [])[:4]:
            lines.append(f"  아쉬움: {g}")

    dangers = item.get("dangers") or []
    if dangers:
        # 같은 키워드(예: 저주 여러 옵션)도 원문 옵션을 전부 보여 준다 — 상세는 콘솔 전용
        labels = [f"{d['label']} — {d['text']}" for d in dangers]
        lines.append(f"  🔴 위험({len(dangers)}): " + " / ".join(labels))
    cautions = item.get("cautions") or []
    if cautions:
        lines.append("  🟡 주의: " + " / ".join(f"{c['label']} — {c['text']}" for c in cautions))
    return "\n".join(lines)
