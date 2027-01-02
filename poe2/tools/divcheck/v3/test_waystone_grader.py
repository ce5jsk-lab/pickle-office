"""경로석 0.1초 가치 판독기(waystone_grader) 검수 — ce5jsk-lab/dlrjs waystone.js 이식 검증.

  - 실측 72개 규칙(MEASURED_RULES) 전량·구조·체크섬 (waystone.js 원문과 동일)
  - 실제 인게임 표본 5장: 망가진 나침반 · 몽환의 궤적 · 어두운 길 · 괴로운 칼날 · 망가진 샛길
  - parse_waystone (Ctrl+C / Ctrl+Alt+C 양쪽 호환) · DANGER_RULES(🔴6 / 🟡6) · grade_waystone
  - 오버레이 초슬림 2줄(format_overlay_compact) · 콘솔 상세(format_console_detail) · 비경로석 안내
  - overlay Alt+4 단축키 배선 (클립보드 1회 읽기 · 백그라운드 감시 없음)
  - Alt 꾹 누른 채 숫자 키 연타(트리거 키 엣지 폴링 · Alt 임시 up→Ctrl+C→복구) 검증

실행: python -m unittest test_waystone_grader -v
"""
import hashlib
import inspect
import json
import os
import tempfile
import unittest
from collections import Counter

import waystone_grader as wg

# ---- 실제 인게임 표본 (Ctrl+Alt+C 복사 원문) ----
COMPASS = '아이템 종류: 경로석\n아이템 희귀도: 희귀\n망가진 나침반\n경로석 (15등급)\n--------\n몬스터 레벨: 79\n부활 횟수: 0 (augmented)\n무리 규모: +13% (augmented)\n몬스터 효율: +54% (augmented)\n경로석 출현 확률: +75% (augmented)\n--------\n아이템 레벨: 82\n--------\n{ 접두어 속성 부여 "충격적인" (등급: 1) }\n몬스터의 기절 축적 97(90-100)% 증가\n{ 접두어 속성 부여 "독성" (등급: 1) }\n몬스터가 명중 시 33(27-33)%의 확률로 중독 유발\n{ 접두어 속성 부여 "구멍을 뚫는" (등급: 1) }\n몬스터가 명중 시 18(15-20)%의 확률로 출혈 유발\n{ 접미어 속성 부여 "- 변함없는 자" (등급: 1) }\n몬스터의 상태 이상 한계치 71(70-79)% 증가\n몬스터의 기절 한계치 65(60-69)% 증가\n{ 접미어 속성 부여 "- 화염" (등급: 1) }\n지역에 점화 지대 존재\n{ 접미어 속성 부여 "- 회피" (등급: 1) }\n몬스터가 회피하는 몬스터\n--------\n지도 장치에서 사용하면 지도 안으로 이동할 수 있습니다. 경로석은 한 번만 사용할 수 있습니다.'

DREAM = '아이템 종류: 경로석\n아이템 희귀도: 희귀\n몽환의 궤적\n경로석 (15등급)\n--------\n몬스터 레벨: 79\n부활 횟수: 0 (augmented)\n아이템 희귀도: +27% (augmented)\n무리 규모: +15% (augmented)\n몬스터 효율: +26% (augmented)\n경로석 출현 확률: +85% (augmented)\n--------\n아이템 레벨: 80\n--------\n{ 접두어 속성 부여 "천둥 같은" (등급: 1) }\n몬스터가 피해의 19(15-19)%를 추가 번개 피해로 줌\n{ 접두어 속성 부여 "충격적인" (등급: 1) }\n몬스터의 기절 축적 94(90-100)% 증가\n{ 접두어 속성 부여 "구멍을 뚫는" (등급: 1) }\n몬스터가 명중 시 17(15-20)%의 확률로 출혈 유발\n{ 접미어 속성 부여 "- 감전" (등급: 1) }\n지역에 감전 지대 존재 — 변경이 불가능한 값\n{ 접미어 속성 부여 "- 분광기" (등급: 1) }\n몬스터의 원소 저항 +33(30-34)%\n{ 접미어 속성 부여 "- 침식" (등급: 1) }\n지역이 원소 약화 저주에 걸림 — 변경이 불가능한 값\n--------\n지도 장치에서 사용하면 지도 안으로 이동할 수 있습니다. 경로석은 한 번만 사용할 수 있습니다.'

DARK_ROAD = '아이템 종류: 경로석\n아이템 희귀도: 희귀\n어두운 길\n경로석 (15등급)\n--------\n몬스터 레벨: 79\n부활 횟수: 0 (augmented)\n아이템 희귀도: +36% (augmented)\n무리 규모: +14% (augmented)\n몬스터 희귀도: +23% (augmented)\n몬스터 효율: +29% (augmented)\n경로석 출현 확률: +110% (augmented)\n--------\n아이템 레벨: 80\n--------\n{ 접두어 속성 부여 "강인한" (등급: 1) }\n몬스터의 생명력 23(20-25)% 증폭\n{ 접두어 속성 부여 "정확한" (등급: 1) }\n몬스터의 정확도 38(30-40)% 증가\n{ 접두어 속성 부여 "지옥불의" (등급: 1) }\n몬스터가 피해의 15(15-19)%를 추가 화염 피해로 줌\n{ 접두어 속성 부여 "구멍을 뚫는" (등급: 1) }\n몬스터가 명중 시 18(15-20)%의 확률로 출혈 유발\n{ 접미어 속성 부여 "- 압도" (등급: 1) }\n몬스터의 원소 상태 이상 적용 115(100-119)% 증가\n{ 접미어 속성 부여 "- 가뭄" (등급: 1) }\n플레이어의 플라스크 충전량 31(35-30)% 감소\n{ 접미어 속성 부여 "- 사술 결계" (등급: 1) }\n몬스터에게 적용되는 저주 효과 49(50-40)% 감폭\n{ 접미어 속성 부여 "- 질식" (등급: 1) }\n플레이어의 생명력 및 에너지 보호막 회복 속도 38(40-36)% 감폭\n--------\n지도 장치에서 사용하면 지도 안으로 이동할 수 있습니다. 경로석은 한 번만 사용할 수 있습니다.\n--------\n타락\n이게 신비한 진전이였던 애고 \n아이템 종류: 경로석\n아이템 희귀도: 희귀\n구역질 나는 진로\n경로석 (15등급)\n--------\n몬스터 레벨: 79\n부활 횟수: 0 (augmented)\n아이템 희귀도: +53% (augmented)\n무리 규모: +15% (augmented)\n경로석 출현 확률: +100% (augmented)\n--------\n아이템 레벨: 80\n--------\n{ 접미어 속성 부여 "- 감전" (등급: 1) }\n지역에 감전 지대 존재 — 변경이 불가능한 값\n{ 접미어 속성 부여 "- 분광기" (등급: 1) }\n몬스터의 원소 저항 +33(30-34)%\n{ 접미어 속성 부여 "- 침식" (등급: 1) }\n지역이 원소 약화 저주에 걸림 — 변경이 불가능한 값\n{ 접미어 속성 부여 "- 질식" (등급: 1) }\n플레이어의 생명력 및 에너지 보호막 회복 속도 36(40-36)% 감폭\n{ 접미어 속성 부여 "- 압도" (등급: 1) }\n몬스터의 원소 상태 이상 적용 109(100-119)% 증가\n{ 접미어 속성 부여 "- 감속" (등급: 1) }\n지역이 시간의 사슬 저주에 걸림 — 변경이 불가능한 값\n--------\n지도 장치에서 사용하면 지도 안으로 이동할 수 있습니다. 경로석은 한 번만 사용할 수 있습니다.\n--------\n타락\n애가 몽환의 궤적이였던 앤데 방금 니 말 듣고 0카짜리는 그냥 바알을 바르는게 나을려나? 라는 생각에 해본거야 결과 알려줘'

PAINFUL_BLADE = '아이템 종류: 경로석\n아이템 희귀도: 희귀\n괴로운 칼날\n경로석 (15등급)\n--------\n몬스터 레벨: 79\n부활 횟수: 0 (augmented)\n아이템 희귀도: +41% (augmented)\n무리 규모: +15% (augmented)\n몬스터 희귀도: +23% (augmented)\n몬스터 효율: +29% (augmented)\n경로석 출현 확률: +130% (augmented)\n--------\n아이템 레벨: 81\n--------\n{ 접두어 속성 부여 "독성" (등급: 1) }\n몬스터가 명중 시 28(27-33)%의 확률로 중독 유발\n{ 접두어 속성 부여 "강인한" (등급: 1) }\n몬스터의 생명력 25(20-25)% 증폭\n{ 접두어 속성 부여 "구멍을 뚫는" (등급: 1) }\n몬스터가 명중 시 15(15-20)%의 확률로 출혈 유발\n{ 접두어 속성 부여 "관통의" (등급: 1) }\n몬스터 피해가 14(12-14)%의 원소 저항 관통\n{ 접미어 속성 부여 "- 침식" (등급: 1) }\n지역이 원소 약화 저주에 걸림 — 변경이 불가능한 값\n{ 접미어 속성 부여 "- 진눈깨비" (등급: 1) }\n지역에 얼음 지대 존재\n{ 접미어 속성 부여 "- 쇠약화" (등급: 1) }\n지역이 쇠약화 저주에 걸림 — 변경이 불가능한 값\n{ 접미어 속성 부여 "- 감속" (등급: 1) }\n지역이 시간의 사슬 저주에 걸림 — 변경이 불가능한 값\n--------\n지도 장치에서 사용하면 지도 안으로 이동할 수 있습니다. 경로석은 한 번만 사용할 수 있습니다.\n--------\n타락\n자사 용이였는데 타락에 역전성공이다 와'

BROKEN_PATH = '아이템 종류: 경로석\n아이템 희귀도: 희귀\n망가진 샛길\n경로석 (15등급)\n--------\n몬스터 레벨: 79\n부활 횟수: 0 (augmented)\n아이템 희귀도: +31% (augmented)\n무리 규모: +25% (augmented)\n몬스터 희귀도: +41% (augmented)\n몬스터 효율: +15% (augmented)\n경로석 출현 확률: +135% (augmented)\n--------\n아이템 레벨: 81\n--------\n{ 접두어 속성 부여 "쾌속" (등급: 1) }\n몬스터의 공격, 시전 및 이동 속도 14(10-15)% 증가\n{ 접두어 속성 부여 "강인한" (등급: 1) }\n몬스터의 생명력 24(20-25)% 증폭\n{ 접두어 속성 부여 "파멸적인" (등급: 1) }\n몬스터의 치명타 명중 확률 208(200-240)% 증가\n몬스터의 치명타 피해 보너스 +24(21-25)%\n{ 접두어 속성 부여 "관통의" (등급: 1) }\n몬스터 피해가 12(12-14)%의 원소 저항 관통\n{ 접미어 속성 부여 "- 화염" (등급: 1) }\n지역에 점화 지대 존재\n{ 접미어 속성 부여 "- 질식" (등급: 1) }\n플레이어의 생명력 및 에너지 보호막 회복 속도 39(40-36)% 감폭\n{ 접미어 속성 부여 "- 가뭄" (등급: 1) }\n플레이어의 플라스크 충전량 35(35-30)% 감소\n{ 접미어 속성 부여 "- 장애물" (등급: 1) }\n몬스터가 치명타 명중으로 받는 추가 피해 27(26-30)% 감소\n--------\n지도 장치에서 사용하면 지도 안으로 이동할 수 있습니다. 경로석은 한 번만 사용할 수 있습니다.\n--------\n타락\n방금 1카에 줏어온거 옵도 안보고 등록0초 보고 바로 가서 사옴'


def synth_waystone(stats=None, mods=None, tier=15, corrupted=False, name="합성 경로석"):
    """실제 인게임 복사본과 같은 형식의 합성 경로석 텍스트."""
    stats = stats or {}
    labels = {"eff": "몬스터 효율", "mr": "몬스터 희귀도", "ir": "아이템 희귀도",
              "ws": "경로석 출현 확률", "ps": "무리 규모"}
    lines = ["아이템 종류: 경로석", "아이템 희귀도: 희귀", name, f"경로석 ({tier}등급)", "--------",
             "몬스터 레벨: 79", "부활 횟수: 0 (augmented)"]
    for k, lab in labels.items():
        if k in stats:
            lines.append(f"{lab}: +{stats[k]}% (augmented)")
    lines += ["--------", "아이템 레벨: 80", "--------"]
    for i, m in enumerate(mods or []):
        lines.append('{ 접두어 속성 부여 "테스트%d" (등급: 1) }' % i)
        lines.append(m)
    lines += ["--------", "지도 장치에서 사용하면 지도 안으로 이동할 수 있습니다. 경로석은 한 번만 사용할 수 있습니다."]
    if corrupted:
        lines += ["--------", "타락"]
    return "\n".join(lines)


class TestMeasuredRules(unittest.TestCase):
    def test_72_rules_and_checksum_match_waystone_js(self):
        rules = wg.MEASURED_RULES
        self.assertEqual(len(rules), 72)
        self.assertEqual([r["id"] for r in rules], list(range(1, 73)))
        # 옵션 수 분포: 1옵 9 · 2옵 28 · 3옵 28 · 4옵 7 (waystone.js 테스트와 동일)
        dist = Counter(r["cond_count"] for r in rules)
        self.assertEqual(dict(dist), {1: 9, 2: 28, 3: 28, 4: 7})
        # 중복 조건 세트 0 — 고유 72개
        sigs = [tuple(sorted(r["conds"])) for r in rules]
        self.assertEqual(len(set(sigs)), 72)
        # waystone.js MEASURED_RULES_RAW 72개 원문 체크섬 (데이터 누락·오타 0건 기계 검증)
        canon = ";".join(
            f"{r['id']}:{r['p10']}:{r['p50']}:" + ",".join(f"{k}{v}" for k, v in r["conds"])
            for r in rules
        )
        self.assertEqual(hashlib.sha256(canon.encode()).hexdigest(),
                         "f184ad21dcae5c94f896a8f20c1a378932900b0f0c4e6c6654c81fef28d20985")

    def test_rule_fields_text_p10_p50_short(self):
        r1 = wg.get_rule(1)
        self.assertEqual(r1["p10"], 10)
        self.assertEqual(r1["p50"], 60)
        self.assertEqual(r1["text"], "몬스터 효율 18%+ & 몬스터 희귀도 50%+")
        self.assertEqual(r1["short"], "eff 18+ & mr 50+")
        self.assertEqual(r1["from"], 10)
        self.assertEqual(r1["typical"], 60)
        r25 = wg.get_rule(25)
        self.assertEqual((r25["p10"], r25["p50"]), (4, 20))
        self.assertEqual(r25["text"], "몬스터 효율 20%+ & 몬스터 희귀도 20%+ & 경로석 출현 확률 120%+")
        r30 = wg.get_rule(30)
        self.assertEqual((r30["p10"], r30["p50"]), (2, 19))
        self.assertEqual(r30["conds"], [("eff", 28), ("mr", 20), ("ws", 105)])
        r46 = wg.get_rule(46)
        self.assertEqual((r46["p10"], r46["p50"]), (4, 13))
        self.assertEqual(r46["text"], "경로석 출현 확률 135%+")
        r72 = wg.get_rule(72)
        self.assertEqual((r72["p10"], r72["p50"]), (1, 4))
        self.assertIsNone(wg.get_rule(999))

    def test_5_stat_labels_and_keys(self):
        self.assertEqual([s["key"] for s in wg.STATS], ["eff", "mr", "ir", "ws", "ps"])
        self.assertEqual([s["label"] for s in wg.STATS],
                         ["몬스터 효율", "몬스터 희귀도", "아이템 희귀도", "경로석 출현 확률", "무리 규모"])


class TestParseWaystone(unittest.TestCase):
    def test_parse_compass_sample(self):
        items = wg.analyze_text(COMPASS)
        self.assertEqual(len(items), 1)
        it = items[0]
        self.assertEqual(it["name"], "망가진 나침반")
        self.assertEqual(it["type"], "경로석")
        self.assertEqual(it["tier"], 15)
        self.assertEqual(it["grade"], "15등급")
        self.assertEqual(it["rarity"], "희귀")
        self.assertEqual(it["monster_level"], 79)
        self.assertEqual(it["item_level"], 82)
        self.assertEqual(it["revives"], 0)
        self.assertFalse(it["corrupted"])
        self.assertEqual(it["stats"], {"eff": 54, "mr": None, "ir": None, "ws": 75, "ps": 13})
        self.assertEqual(len(it["options"]), 6)   # 접두 3 + 접미 3 (변함없는 자는 두 줄짜리 한 옵션)
        self.assertEqual(it["options"][3]["name"], "- 변함없는 자")
        self.assertEqual(len(it["options"][3]["lines"]), 2)
        self.assertIn("상태 이상 한계치", it["options"][3]["text"])
        self.assertIn("기절 한계치", it["options"][3]["text"])
        self.assertEqual(len(it["dangers"]), 0)
        self.assertEqual(sorted(c["key"] for c in it["cautions"]), ["ailment", "ailment", "ground"])
        self.assertTrue(any("중독 유발" in c["text"] for c in it["cautions"]))
        self.assertTrue(any("출혈 유발" in c["text"] for c in it["cautions"]))
        self.assertTrue(any("점화 지대" in c["text"] for c in it["cautions"]))

    def test_parse_dream_sample_tail_comment_stripped(self):
        d = wg.parse_waystone(DREAM)
        self.assertEqual(d["name"], "몽환의 궤적")
        self.assertEqual(d["tier"], 15)
        self.assertEqual(d["monster_level"], 79)
        self.assertEqual(d["item_level"], 80)
        self.assertEqual(d["revives"], 0)
        self.assertFalse(d["corrupted"])
        self.assertEqual(d["stats"], {"eff": 26, "mr": None, "ir": 27, "ws": 85, "ps": 15})
        self.assertEqual(len(d["options"]), 6)
        self.assertEqual(d["options"][3]["text"], "지역에 감전 지대 존재")       # "— 변경이 불가능한 값" 제거
        self.assertEqual(d["options"][5]["text"], "지역이 원소 약화 저주에 걸림")
        self.assertEqual([x["key"] for x in d["dangers"]], ["curse"])
        self.assertIn("원소 약화", d["dangers"][0]["text"])
        self.assertEqual(d["dangers"][0]["option"], "- 침식")
        self.assertEqual(sorted(c["key"] for c in d["cautions"]), ["ailment", "ground", "monsterRes"])
        self.assertTrue(any("원소 저항 +33" in c["text"] for c in d["cautions"]))

    def test_parse_corrupted_blade_and_broken_path(self):
        b = wg.parse_waystone(PAINFUL_BLADE)
        self.assertEqual(b["name"], "괴로운 칼날")
        self.assertTrue(b["corrupted"])   # 뒤쪽 -------- 타락 섹션 감지
        self.assertEqual(b["stats"], {"eff": 29, "mr": 23, "ir": 41, "ws": 130, "ps": 15})
        self.assertEqual([x["key"] for x in b["dangers"]],
                         ["penetration", "curse", "curse", "curse"])
        p = wg.parse_waystone(BROKEN_PATH)
        self.assertEqual(p["name"], "망가진 샛길")
        self.assertTrue(p["corrupted"])
        self.assertEqual(p["stats"], {"eff": 15, "mr": 41, "ir": 31, "ws": 135, "ps": 25})
        self.assertEqual([x["key"] for x in p["dangers"]], ["crit", "penetration"])
        self.assertEqual(sorted(c["key"] for c in p["cautions"]), ["flask", "ground"])
        # 샘플 끝에 붙은 유저 잡담("방금 1카에 줏어온거…")은 옵션으로 새지 않는다
        self.assertTrue(all("줏어온" not in o["text"] for o in p["options"]))

    def test_parse_ctrl_c_without_meta_headers(self):
        # Ctrl+C(메타 헤더 없는 간이 복사본)도 파싱 — 경로석 (N등급) 폴백
        text = "\n".join([
            "합성 경로석",
            "경로석 (15등급)",
            "--------",
            "몬스터 효율: +32%",
            "경로석 출현 확률: +110%",
            "--------",
            "몬스터가 피해의 15%의 원소 저항 관통",
        ])
        items = wg.analyze_text(text)
        self.assertEqual(len(items), 1)
        it = items[0]
        self.assertEqual(it["name"], "합성 경로석")
        self.assertEqual(it["stats"]["eff"], 32)
        self.assertEqual(it["stats"]["ws"], 110)

    def test_danger_and_caution_rules_all_12(self):
        mods = [
            "플레이어의 최대 원소 저항 8% 감소",
            "몬스터가 플레이어의 원소 저항을 16% 관통",
            "플레이어의 생명력 및 에너지 보호막 회복량 20% 감소",
            "몬스터의 치명타 확률 100% 증가",
            "몬스터가 추가 투사체를 발사함",
            "지역이 시간의 사슬 저주에 걸림",
        ]
        it = wg.parse_waystone(synth_waystone({"eff": 10}, mods))
        self.assertEqual([x["key"] for x in it["dangers"]],
                         ["maxres", "penetration", "recovery", "crit", "proj", "curse"])
        cmods = [
            "지역에 냉각 지대 존재", "플레이어의 플라스크 충전량 30% 감소",
            "몬스터에게 적용되는 저주 효과 40% 감폭", "몬스터의 원소 저항 +30%",
            "플레이어의 재사용 대기시간 회복 20% 감소", "몬스터가 명중 시 19%의 확률로 중독 유발",
        ]
        it2 = wg.parse_waystone(synth_waystone({"eff": 10}, cmods))
        self.assertEqual(len(it2["dangers"]), 0)
        self.assertEqual(sorted(x["key"] for x in it2["cautions"]),
                         ["ailment", "cooldown", "curseEffect", "flask", "ground", "monsterRes"])
        # DANGER_RULES 는 정확히 🔴 6종 · 🟡 6종
        self.assertEqual(len([r for r in wg.DANGER_RULES if r["level"] == "danger"]), 6)
        self.assertEqual(len([r for r in wg.DANGER_RULES if r["level"] == "caution"]), 6)


class TestGradeWaystone(unittest.TestCase):
    def test_compass_3_from_18(self):
        res = wg.analyze_clipboard(COMPASS)
        j = res["judge"]
        self.assertTrue(j["verdict"]["matched"])
        self.assertEqual(j["verdict"]["source"], "measured")
        self.assertEqual(j["verdict"]["tag"], "실측 기준")
        self.assertEqual(j["verdict"]["badge"], "하한(90% 이상): 3카부터 · 보통(중간가): 18카")
        self.assertEqual((j["max_p10"], j["max_p50"]), (3, 18))
        self.assertEqual([m["text"] for m in j["matched"]], ["몬스터 효율 32%+", "몬스터 효율 30%+"])
        ev = j["best_by_p50"]["evidence"][0]
        self.assertEqual((ev["stat"], ev["min"], ev["value"], ev["ok"]), ("eff", 32, 54, True))
        self.assertIsNone(j["tier_note"])
        self.assertEqual(res["action"], "보통 18카 (판매/성채)")

    def test_dark_road_2_from_14_rule_matches_and_full_table_max_19(self):
        # 브리프 기대 "2부터 · 보통 14카" = #45(효율 18%+ & 경로석 110%+) 매칭.
        # 실측 72규칙 전문에는 #30(효율 28%+ & 몹희 20%+ & 경로석 105%+ · p10 2/p50 19)도 있어
        # waystone.js 원본 그대로의 최고 보통가는 19카다 (규칙 데이터는 원문 무변경).
        res = wg.analyze_clipboard(DARK_ROAD)
        it, j = res["item"], res["judge"]
        self.assertEqual(it["name"], "어두운 길")
        self.assertTrue(it["corrupted"])
        self.assertEqual(it["stats"], {"eff": 29, "mr": 23, "ir": 36, "ws": 110, "ps": 14})
        self.assertEqual(j["max_p10"], 2)
        m45 = [m for m in j["matched"] if m["rule_id"] == 45]
        self.assertEqual(len(m45), 1)
        self.assertEqual((m45[0]["p10"], m45[0]["p50"]), (2, 14))
        m30 = [m for m in j["matched"] if m["rule_id"] == 30]
        self.assertEqual(len(m30), 1)
        self.assertEqual((m30[0]["p10"], m30[0]["p50"]), (2, 19))
        self.assertEqual((j["max_p10"], j["max_p50"]), (2, 19))
        # 두 장이 한 텍스트에 있어도 첫 장(어두운 길)을 대표로 판정
        self.assertEqual(res["extra_count"], 1)

    def test_painful_blade_4_from_20_and_danger_compact(self):
        res = wg.analyze_clipboard(PAINFUL_BLADE)
        j = res["judge"]
        self.assertEqual((j["max_p10"], j["max_p50"]), (4, 20))
        self.assertEqual(j["verdict"]["matched_count"], 7)
        self.assertIn("🔴", res["action"])
        self.assertIn("되팔이 전용", res["action"])
        self.assertEqual(wg.format_overlay_compact(res),
                         ["🟢 4~20카 · 🔴관통·저주3", "효29 희23 매41 경130 무15"])

    def test_broken_path_4_from_13(self):
        res = wg.analyze_clipboard(BROKEN_PATH)
        j = res["judge"]
        self.assertEqual((j["max_p10"], j["max_p50"]), (4, 13))
        self.assertEqual([m["rule_id"] for m in j["matched"]][:1], [46])
        self.assertEqual(wg.format_overlay_compact(res)[0], "🟢 4~13카 · 🔴관통·치명")

    def test_dream_zero_ka_vaal(self):
        res = wg.analyze_clipboard(DREAM)
        j = res["judge"]
        self.assertFalse(j["verdict"]["matched"])
        self.assertEqual(j["verdict"]["source"], "none")
        self.assertEqual(j["verdict"]["badge"], "1카 미만 (자사용)")
        self.assertEqual(j["verdict"]["tag"], "실측 조건표 미해당")
        self.assertEqual(len(j["matched"]), 0)
        self.assertIsNone(j["max_p10"])
        self.assertIsNone(j["max_p50"])
        self.assertEqual(res["action"], "0카 → 바알 1방!")
        self.assertEqual(wg.format_overlay_compact(res), ["⚪ 0카 · 바알!", "효26 매27 경85 무15"])

    def test_zero_stat_omitted_and_hot_badge(self):
        # 10카+ 하한 → 🔥 배지 (예: #1 eff18 & mr50 → 10~60카)
        res = wg.analyze_clipboard(synth_waystone({"eff": 18, "mr": 50}))
        self.assertEqual((res["judge"]["max_p10"], res["judge"]["max_p50"]), (10, 60))
        line1 = wg.format_overlay_compact(res)[0]
        self.assertEqual(line1, "🔥 10~60카")
        # 0% 항목은 2줄에서 아예 생략
        res2 = wg.analyze_clipboard(synth_waystone({"eff": 10}))
        self.assertEqual(wg.format_overlay_compact(res2)[1], "효10")
        # 0카 + 타락이면 바알 대신 폐기
        res3 = wg.analyze_clipboard(synth_waystone({"eff": 5}, corrupted=True))
        self.assertEqual(wg.format_overlay_compact(res3)[0], "⚪ 0카 · 폐기")


class TestOverlayCompactAndConsole(unittest.TestCase):
    SAMPLES = [COMPASS, DREAM, DARK_ROAD, PAINFUL_BLADE, BROKEN_PATH]

    def test_compact_is_max_2_short_lines(self):
        for text in self.SAMPLES:
            lines = wg.format_overlay_compact(wg.analyze_clipboard(text))
            self.assertLessEqual(len(lines), 2)
            self.assertGreaterEqual(len(lines), 1)
            for ln in lines:
                self.assertNotIn("\n", ln)
                self.assertLessEqual(len(ln), 32, ln)
            # 2줄(수치)은 0%·미검출 항목을 표기하지 않는다 (효/희/매/경/무 중 >0 인 것만)
            if len(lines) == 2:
                item = wg.analyze_clipboard(text)["item"]
                expect_labels = {s["compact"] for s in wg.STATS
                                 if isinstance(item["stats"].get(s["key"]), (int, float))
                                 and item["stats"][s["key"]] > 0}
                self.assertEqual({ch[0] for ch in lines[1].split()}, expect_labels)
                self.assertEqual(len(lines[1].split()), len(expect_labels))

    def test_compact_danger_keywords_capped_at_2_with_curse_count(self):
        mods = [
            "플레이어의 최대 원소 저항 8% 감소",
            "몬스터가 플레이어의 원소 저항을 16% 관통",
            "몬스터의 치명타 확률 100% 증가",
            "지역이 시간의 사슬 저주에 걸림",
            "지역이 쇠약화 저주에 걸림",
        ]
        res = wg.analyze_clipboard(synth_waystone({"eff": 30}, mods))
        line1 = wg.format_overlay_compact(res)[0]
        self.assertEqual(line1, "🟢 3~16카 · 🔴최대저항·관통")
        self.assertEqual(wg.compact_danger_keywords(wg.parse_waystone(synth_waystone({"eff": 30}, mods))["dangers"]),
                         "최대저항·관통")
        # 저주 3종은 저주3 하나로 합쳐진다 (괴로운 칼날 예시와 동일)
        self.assertEqual(wg.compact_danger_keywords(
            wg.parse_waystone(PAINFUL_BLADE)["dangers"]), "관통·저주3")
        # 위험 없으면 꼬리표 생략
        no_danger = wg.analyze_clipboard(synth_waystone({"eff": 32}))
        self.assertEqual(wg.format_overlay_compact(no_danger)[0], "🟢 3~18카")

    def test_console_detail_has_item_rules_and_full_cautions(self):
        res = wg.analyze_clipboard(PAINFUL_BLADE)
        log = wg.format_console_detail(res)
        self.assertIn("[v3/경로석] 🟢 4~20카 · 🔴관통·저주3", log)
        self.assertIn("괴로운 칼날", log)
        self.assertIn("15등급", log)
        self.assertIn("타락", log)
        # 매칭 규칙 상위 3개까지
        self.assertIn("규칙 1) #25", log)
        self.assertIn("규칙 2) #30", log)
        self.assertIn("규칙 3) #45", log)
        self.assertNotIn("규칙 4)", log)
        # 🔴 위험 전체 · 🟡 주의 전체
        self.assertIn("원소 저항 관통", log)
        self.assertIn("원소 약화 저주", log)
        self.assertIn("쇠약화 저주", log)
        self.assertIn("시간의 사슬 저주", log)
        self.assertIn("중독 유발", log)
        self.assertIn("출혈 유발", log)
        self.assertIn("하한 4카부터 · 보통 20카", log)
        # 오버레이 2줄에는 콘솔 상세가 새지 않는다
        compact = "\n".join(wg.format_overlay_compact(res))
        self.assertNotIn("괴로운 칼날", compact)
        self.assertNotIn("규칙", compact)


class TestNonWaystoneAndClipboard(unittest.TestCase):
    def test_non_waystone_text_friendly_guide_only(self):
        res = wg.analyze_clipboard("이건 그냥 채팅 텍스트입니다\n아이템 종류: 화폐")
        self.assertFalse(res["ok"])
        self.assertEqual(res["kind"], "not_waystone")
        compact = wg.format_overlay_compact(res)
        self.assertEqual(len(compact), 2)
        self.assertIn("경로석이 아니에요", compact[0])
        self.assertIn("Alt+4", compact[1])
        self.assertIn("마우스", compact[1])
        self.assertNotIn("Ctrl+C", compact[1])   # 이제 Ctrl+C는 오버레이가 대신 1회 보낸다
        self.assertIn("경로석이 아니에요", wg.format_console_detail(res))

    def test_empty_clipboard(self):
        for val in ("", None, "   \n  "):
            res = wg.analyze_clipboard(val)
            self.assertFalse(res["ok"])
            self.assertEqual(res["kind"], "empty")
            compact = wg.format_overlay_compact(res)
            self.assertEqual(len(compact), 2)
            self.assertIn("클립보드", compact[0])

    def test_looks_like_waystone_either_marker(self):
        self.assertTrue(wg.looks_like_waystone("아이템 종류: 경로석\n아무거나"))
        self.assertTrue(wg.looks_like_waystone("이름\n경로석 (15등급)\n몬스터 효율: +10%"))
        self.assertFalse(wg.looks_like_waystone("아이템 종류: 화폐"))
        self.assertFalse(wg.looks_like_waystone("경로석 (등급없음)"))
        self.assertFalse(wg.looks_like_waystone(""))

    def test_no_tk_dependency_in_grader(self):
        src = inspect.getsource(wg)
        for bad in ("import tkinter", "clipboard_get", "pyperclip", "win32clipboard"):
            self.assertNotIn(bad, src)


class TestOverlayAlt4Wiring(unittest.TestCase):
    def test_default_and_parse_alt4(self):
        import overlay
        self.assertEqual(overlay.DEFAULT_SETTINGS["waystone_hotkey"], "alt+4")
        self.assertIn("waystone_hotkey", overlay.HOTKEY_KEYS)
        MOD_ALT, MOD_NOREPEAT = 0x0001, 0x4000
        self.assertEqual(overlay.parse_win_hotkey("alt+4"), (MOD_NOREPEAT | MOD_ALT, 0x34))
        vals = [overlay.DEFAULT_SETTINGS[k] for k in overlay.HOTKEY_KEYS]
        self.assertEqual(len(vals), len(set(vals)))   # 기존 Alt+1~3 포함 충돌 0

    def test_load_settings_keeps_alt4_and_shifts_on_collision(self):
        from overlay import load_settings, HOTKEY_KEYS
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "settings.json")
            # 구버전 설정(waystone 키 없음) → Alt+4 자동 채움
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f3"}, f)
            s = load_settings(sp)
            self.assertEqual(s["waystone_hotkey"], "alt+4")
            self.assertEqual((s["inbox_add_hotkey"], s["inbox_upload_hotkey"], s["inbox_clear_hotkey"]),
                             ("alt+1", "alt+2", "alt+3"))
            # 사용자가 매도 키를 Alt+4 로 쓰고 있으면 → 경로석 키만 Alt+5 로 이동 (사용자 키 보존)
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "alt+4"}, f)
            s2 = load_settings(sp)
            self.assertEqual(s2["sell_hotkey"], "alt+4")
            self.assertEqual(s2["waystone_hotkey"], "alt+5")
            vals = [s2[k] for k in HOTKEY_KEYS]
            self.assertEqual(len(vals), len(set(vals)))
            # 사용자가 직접 바꾼 경로석 키는 보존
            with open(sp, "w", encoding="utf-8") as f:
                json.dump({"hotkey": "f2", "sell_hotkey": "f3", "waystone_hotkey": "alt+7"}, f)
            self.assertEqual(load_settings(sp)["waystone_hotkey"], "alt+7")

    def test_overlay_source_wiring_single_clipboard_read(self):
        import overlay
        src = inspect.getsource(overlay.main)
        self.assertIn("import waystone_grader", inspect.getsource(overlay))
        for needle in ('def on_waystone_hotkey', 'def render_waystone_result',
                       'root.clipboard_get()',
                       'waystone_grader.analyze_clipboard(',
                       'waystone_grader.format_overlay_compact(',
                       'waystone_grader.format_console_detail(',
                       '(10, settings["waystone_hotkey"], on_waystone_hotkey)',
                       'kb.add_hotkey(normalize_hotkey(settings["waystone_hotkey"])',
                       '"경로석 판독 키 (Alt+4)", "waystone_hotkey"'):
            self.assertIn(needle, src)
        # 클립보드 읽기는 Alt+4 핸들러 안 1곳뿐 — 백그라운드 감시/폴링 없음
        self.assertEqual(inspect.getsource(overlay).count("clipboard_get"), 1)
        # Alt+4 핸들러는 결과를 오버레이 2줄 + 콘솔 상세로만 넘긴다
        hsrc = src[src.index("def on_waystone_hotkey"):src.index("def set_mode(")]
        self.assertIn("print(", hsrc)
        self.assertIn("render_waystone_result(res)", hsrc)
        self.assertNotIn("after(", hsrc)   # 폴링 예약 없음
        # 자동 Ctrl+C 1회 연동 — 핸들러는 capture_clipboard_via_ctrl_c 하나만 호출한다
        self.assertIn("capture_clipboard_via_ctrl_c(lambda: root.clipboard_get())", hsrc)
        full = inspect.getsource(overlay)
        for needle in ("def clipboard_sequence_number", "GetClipboardSequenceNumber",
                       "def held_ctrl_c_blocking_modifiers", "def build_ctrl_c_events",
                       "def wait_modifiers_released", "GetAsyncKeyState",
                       "def send_ctrl_c_once", "SendInput",
                       "def wait_for_clipboard_change", "def capture_clipboard_via_ctrl_c",
                       "def hotkey_uses_edge_poll", "class HotkeyTriggerGate",
                       "class HotkeyEdgeWatcher", "HOTKEY_EDGE_POLL_INTERVAL"):
            self.assertIn(needle, full)
        # Alt 꾹 누른 채 연타 — Alt/Ctrl/Shift 조합은 트리거 키 엣지 폴링으로도 감지하고,
        # WM_HOTKEY 와 엣지 폴링이 같은 물리 입력 1번을 두 번 발동하지 않게 게이트를 거친다
        for needle in ("if hotkey_uses_edge_poll(hk_str):",
                       "HotkeyEdgeWatcher(edge_bindings)",
                       "gate.accept(hk_key)"):
            self.assertIn(needle, src)
        # 경로석 핸들러는 수식어(Alt) 해제를 기다리지 않는다 — Alt 꾹 눌러도 즉시 발동
        self.assertNotIn("wait_released", hsrc)
        self.assertNotIn("wait_modifiers_released", hsrc)


class TestAlt4AutoCtrlC(unittest.TestCase):
    """Alt+4 1번 → 수식어 해제 대기 → 자동 Ctrl+C 1회 → 시퀀스 변경 대기 → 클립보드 1회 읽기 (모킹)."""

    @staticmethod
    def _clock():
        state = {"t": 0.0}
        def now():
            return state["t"]
        def sleep(s):
            state["t"] += s
        return state, now, sleep

    def test_send_ctrl_c_once_non_windows_is_safe_false(self):
        import overlay
        self.assertFalse(overlay.send_ctrl_c_once(is_windows=False))

    def test_send_ctrl_c_once_calls_sender_exactly_once(self):
        import overlay
        calls = []
        def sender():
            calls.append(1)
            return True
        self.assertTrue(overlay.send_ctrl_c_once(sender=sender))
        self.assertEqual(calls, [1])             # 호출 1회 = Ctrl+C 1회

    def test_send_ctrl_c_event_order_alt_held_temp_up_then_restore(self):
        import overlay
        held = {overlay.VK_LMENU}
        emitted = []
        ok = overlay._send_ctrl_c_win32(is_down=lambda vk: vk in held,
                                        emit=lambda ev: emitted.append(list(ev)) or True)
        self.assertTrue(ok)
        self.assertEqual(len(emitted), 1)        # SendInput 한 배치
        self.assertEqual(emitted[0], [
            (overlay.VK_LMENU, overlay.KEYEVENTF_KEYUP),     # 1) 눌린 Alt 임시 key-up
            (overlay.VK_LCONTROL, 0),
            (overlay.VK_C, 0),
            (overlay.VK_C, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LCONTROL, overlay.KEYEVENTF_KEYUP),  # 2) Ctrl+C 1회
            (overlay.VK_LMENU, 0),                          # 3) 물리 Alt 아직 눌려 있음 → 복구
        ])

    def test_send_ctrl_c_no_modifier_held_is_plain_ctrl_c(self):
        import overlay
        emitted = []
        ok = overlay._send_ctrl_c_win32(is_down=lambda vk: False,
                                        emit=lambda ev: emitted.append(list(ev)) or True)
        self.assertTrue(ok)
        self.assertEqual(emitted[0], [
            (overlay.VK_LCONTROL, 0),
            (overlay.VK_C, 0),
            (overlay.VK_C, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LCONTROL, overlay.KEYEVENTF_KEYUP),
        ])

    def test_send_ctrl_c_alt_released_before_restore_does_not_restore(self):
        import overlay
        calls = {"lmenu": 0}
        def is_down(vk):
            if vk == overlay.VK_LMENU:
                calls["lmenu"] += 1
                return calls["lmenu"] == 1    # 첫 확인 땐 눌림, 복구 확인 때땐 이미 뗌
            return False
        emitted = []
        ok = overlay._send_ctrl_c_win32(is_down=is_down,
                                        emit=lambda ev: emitted.append(list(ev)) or True)
        self.assertTrue(ok)
        self.assertEqual(emitted[0], [
            (overlay.VK_LMENU, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LCONTROL, 0),
            (overlay.VK_C, 0),
            (overlay.VK_C, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LCONTROL, overlay.KEYEVENTF_KEYUP),
        ])                                       # Alt 가 이미 뗌 → key-down 복구 안 함(늘어붙음 방지)

    def test_send_ctrl_c_right_alt_and_shift_release_and_restore_reversed(self):
        import overlay
        held = {overlay.VK_RMENU, overlay.VK_LSHIFT}
        emitted = []
        ok = overlay._send_ctrl_c_win32(is_down=lambda vk: vk in held,
                                        emit=lambda ev: emitted.append(list(ev)) or True)
        self.assertTrue(ok)
        self.assertEqual(emitted[0], [
            (overlay.VK_RMENU, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LSHIFT, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LCONTROL, 0),
            (overlay.VK_C, 0),
            (overlay.VK_C, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LCONTROL, overlay.KEYEVENTF_KEYUP),
            (overlay.VK_LSHIFT, 0),
            (overlay.VK_RMENU, 0),
        ])

    def test_build_ctrl_c_events_restores_only_still_held(self):
        import overlay
        events, released, restored = overlay.build_ctrl_c_events(
            [overlay.VK_LMENU, overlay.VK_LSHIFT],
            still_held=lambda vk: vk == overlay.VK_LMENU)
        self.assertEqual(released, [overlay.VK_LMENU, overlay.VK_LSHIFT])
        self.assertEqual(restored, [overlay.VK_LMENU])
        self.assertEqual(events[0], (overlay.VK_LMENU, overlay.KEYEVENTF_KEYUP))
        self.assertEqual(events[1], (overlay.VK_LSHIFT, overlay.KEYEVENTF_KEYUP))
        self.assertEqual(events[-1], (overlay.VK_LMENU, 0))
        self.assertEqual(len(events), 7)          # 수식어 2 up + Ctrl+C 4 + 복구 1

    def test_wait_modifiers_released_polls_until_up(self):
        import overlay
        _st, now, sleep = self._clock()
        states = iter([True, True, False])
        checks = []
        def is_down(vk):
            v = next(states)
            checks.append(v)
            return v
        ok = overlay.wait_modifiers_released(is_down=is_down, max_wait=0.15, interval=0.005,
                                             now=now, sleep=sleep)
        self.assertTrue(ok)
        self.assertEqual(len(checks), 3)      # 세 번째 확인에서 Alt 해제
        self.assertAlmostEqual(now(), 0.010, places=6)

    def test_wait_modifiers_released_times_out(self):
        import overlay
        _st, now, sleep = self._clock()
        ok = overlay.wait_modifiers_released(is_down=lambda vk: True, max_wait=0.15,
                                             interval=0.005, now=now, sleep=sleep)
        self.assertFalse(ok)
        self.assertGreaterEqual(now(), 0.15)
        self.assertLessEqual(now(), 0.156)

    def test_wait_for_clipboard_change_detects_change_immediately(self):
        import overlay
        _st, now, sleep = self._clock()
        seq = iter([10, 11])
        res = overlay.wait_for_clipboard_change(10, seq_getter=lambda: next(seq, 11),
                                                interval=0.02, attempts=14, now=now, sleep=sleep)
        self.assertTrue(res["changed"])
        self.assertEqual(res["seq"], 11)
        self.assertEqual(res["polls"], 2)       # 검사 2번째에 바뀜 → 즉시 진행
        self.assertAlmostEqual(res["elapsed"], 0.02, places=6)

    def test_wait_for_clipboard_change_timeout_returns_unchanged(self):
        import overlay
        _st, now, sleep = self._clock()
        res = overlay.wait_for_clipboard_change(7, seq_getter=lambda: 7, interval=0.02, attempts=14,
                                                now=now, sleep=sleep)
        self.assertFalse(res["changed"])
        self.assertEqual(res["polls"], 14)
        self.assertEqual(res["seq"], 7)
        self.assertAlmostEqual(res["elapsed"], 13 * 0.02, places=6)   # 마지막 검사 뒤 sleep 없음
        self.assertLessEqual(res["elapsed"], 0.35)                     # 브리프 최대 0.25~0.35초

    def test_wait_for_clipboard_change_none_seq_skips_polling(self):
        import overlay
        res = overlay.wait_for_clipboard_change(None, seq_getter=lambda: 1)
        self.assertFalse(res["changed"])
        self.assertEqual(res["polls"], 0)

    def test_capture_sends_single_ctrl_c_then_reads_clipboard_once(self):
        import overlay
        _st, now, sleep = self._clock()
        events = []
        seqs = iter([100, 100, 101])
        reads = []
        def read_clipboard():
            reads.append(1)
            events.append(("read",))
            return "아이템 종류: 경로석\n경로석 (15등급)"
        def seq_getter():
            v = next(seqs, 101)
            events.append(("seq", v))
            return v
        def sender():
            events.append(("send",))
            return True
        cap = overlay.capture_clipboard_via_ctrl_c(
            read_clipboard, seq_getter=seq_getter,
            send_ctrl_c=sender, now=now, sleep=sleep)
        self.assertTrue(cap["sent"])
        self.assertTrue(cap["changed"])
        self.assertEqual(cap["seq_before"], 100)
        self.assertEqual(cap["seq_after"], 101)
        self.assertEqual(cap["polls"], 2)
        self.assertIn("경로석 (15등급)", cap["text"])
        self.assertEqual(len(reads), 1)          # 클립보드 읽기 딱 1회
        sends = [e for e in events if e[0] == "send"]
        self.assertEqual(sends, [("send",)])     # Ctrl+C 딱 1회
        # 순서: 시퀀스 기록 → Ctrl+C 1회 → 시퀀스 확인 → 클립보드 읽기 (수식어 해제 대기 없음)
        kinds = [e[0] for e in events]
        self.assertEqual(kinds[0], "seq")
        self.assertEqual(kinds[1], "send")
        self.assertEqual(kinds[-1], "read")
        self.assertEqual(kinds.count("send"), 1)
        self.assertEqual(kinds.count("read"), 1)

    def test_capture_sends_ctrl_c_immediately_without_waiting_for_alt_release(self):
        import overlay
        _st, now, sleep = self._clock()
        events = []
        seqs = iter([50, 51])
        def sender():
            events.append("send")
            return True
        cap = overlay.capture_clipboard_via_ctrl_c(
            lambda: "텍스트", seq_getter=lambda: next(seqs, 51),
            send_ctrl_c=sender, now=now, sleep=sleep)
        self.assertTrue(cap["sent"])
        self.assertTrue(cap["changed"])
        self.assertEqual(events, ["send"])
        # 예전 0.15초 Alt 해제 대기 없이 곧바로 전송·감지 (시퀀스 첫 확인에 바로 바뀜 → 추가 sleep 0)
        self.assertEqual(cap["elapsed"], 0.0)

    def test_capture_unchanged_sequence_falls_back_to_current_clipboard(self):
        import overlay
        _st, now, sleep = self._clock()
        reads = []
        def read_clipboard():
            reads.append(1)
            return "현재 클립보드 그대로"
        cap = overlay.capture_clipboard_via_ctrl_c(
            read_clipboard, seq_getter=lambda: 555,
            send_ctrl_c=lambda: True, now=now, sleep=sleep)
        self.assertTrue(cap["sent"])
        self.assertFalse(cap["changed"])
        self.assertEqual(cap["polls"], overlay.WAYSTONE_CLIP_POLL_ATTEMPTS)
        self.assertEqual(cap["seq_after"], 555)
        self.assertEqual(cap["text"], "현재 클립보드 그대로")
        self.assertEqual(len(reads), 1)
        self.assertAlmostEqual(cap["elapsed"], 13 * 0.02, places=6)

    def test_capture_no_sequence_number_non_windows_reads_once(self):
        import overlay
        _st, now, sleep = self._clock()
        reads = []
        def read_clipboard():
            reads.append(1)
            return "이미 복사된 텍스트"
        cap = overlay.capture_clipboard_via_ctrl_c(
            read_clipboard, seq_getter=lambda: None,
            send_ctrl_c=lambda: False, now=now, sleep=sleep)
        self.assertFalse(cap["sent"])
        self.assertFalse(cap["changed"])
        self.assertEqual(cap["polls"], 0)
        self.assertEqual(cap["text"], "이미 복사된 텍스트")
        self.assertEqual(len(reads), 1)

    def test_capture_clipboard_read_error_gives_empty_text(self):
        import overlay
        _st, now, sleep = self._clock()
        def read_clipboard():
            raise RuntimeError("TclError: no clipboard")
        cap = overlay.capture_clipboard_via_ctrl_c(
            read_clipboard, seq_getter=lambda: None,
            send_ctrl_c=lambda: False, now=now, sleep=sleep)
        self.assertEqual(cap["text"], "")
        res = wg.analyze_clipboard(cap["text"])
        self.assertEqual(res["kind"], "empty")


class TestAltHeldEdgeTrigger(unittest.TestCase):
    """Alt 를 꾹 누른 채 트리거 키만 down→up→down 반복해도 매번 1회씩 즉시 발동하는지 (GetAsyncKeyState 모킹)."""

    @staticmethod
    def _world(hotkeys=(('alt+1', None),)):
        import overlay
        clock = {"t": 0.0}
        keys = {overlay.VK_LMENU: True, 0x31: False}
        def is_down(vk):
            return bool(keys.get(vk, False))
        def now():
            return clock["t"]
        fired = []
        bindings = [(hk, (lambda h=hk: fired.append(h))) for hk, _ in hotkeys]
        watcher = overlay.HotkeyEdgeWatcher(bindings, is_down=is_down, now=now)

        def tick():
            for cb in watcher.poll_once():
                cb()

        return overlay, clock, keys, fired, tick

    def test_alt_held_trigger_tap_fires_each_time(self):
        overlay, clock, keys, fired, tick = self._world()
        ALT, ONE = overlay.VK_LMENU, 0x31
        # Alt 꾹 누른 상태에서 1만 톡 누름
        keys[ONE] = True
        clock["t"] = 0.000
        tick()
        self.assertEqual(fired, ["alt+1"])
        # 1을 꾹 누르고 있어도(키 반복) 추가 발동 없음
        for _ in range(5):
            clock["t"] += 0.012
            tick()
        self.assertEqual(fired, ["alt+1"])
        # 1만 뗌 — Alt 는 그대로 눌림
        keys[ONE] = False
        clock["t"] += 0.012
        tick()
        self.assertEqual(fired, ["alt+1"])
        self.assertTrue(keys[ALT])
        # Alt 는 꾹 누른 채 1만 다시 누름 → 즉시 2번째 발동
        keys[ONE] = True
        clock["t"] += 0.06
        tick()
        self.assertEqual(fired, ["alt+1", "alt+1"])
        # 한 번 더: 또 떼었다 눌러도 3번째 발동
        keys[ONE] = False
        clock["t"] += 0.012
        tick()
        keys[ONE] = True
        clock["t"] += 0.06
        tick()
        self.assertEqual(fired, ["alt+1", "alt+1", "alt+1"])

    def test_trigger_held_long_fires_only_once(self):
        overlay, clock, keys, fired, tick = self._world()
        keys[0x31] = True
        for _ in range(100):          # 1.2초 동안 꾹 누름(12ms 틱 100번)
            tick()
            clock["t"] += 0.012
        self.assertEqual(fired, ["alt+1"])     # 무한 연사 없음 — 1회만

    def test_trigger_without_alt_does_not_fire(self):
        overlay, clock, keys, fired, tick = self._world()
        keys[overlay.VK_LMENU] = False
        keys[0x31] = True
        clock["t"] = 0.0
        tick()
        self.assertEqual(fired, [])              # Alt 없이 1만 누르면 발동 안 됨
        keys[overlay.VK_LMENU] = True            # 나중에 Alt 를 눌러도 새 엣지가 아니라 발동 안 됨
        clock["t"] += 0.02
        tick()
        self.assertEqual(fired, [])
        keys[0x31] = False                       # 1을 뗐다가
        clock["t"] += 0.02
        tick()
        keys[0x31] = True                        # Alt 누른 채 다시 누르면 발동
        clock["t"] += 0.02
        tick()
        self.assertEqual(fired, ["alt+1"])

    def test_extra_modifier_held_blocks_hotkey(self):
        overlay, clock, keys, fired, tick = self._world()
        keys[0x31] = True
        keys[overlay.VK_LCONTROL] = True         # alt+1 에 없는 Ctrl 이 같이 눌림
        tick()
        self.assertEqual(fired, [])
        keys[overlay.VK_LCONTROL] = False
        clock["t"] += 0.02
        keys[0x31] = False
        tick()
        keys[0x31] = True
        clock["t"] += 0.02
        tick()
        self.assertEqual(fired, ["alt+1"])

    def test_fast_double_edge_within_cooldown_is_debounced(self):
        overlay, clock, keys, fired, tick = self._world()
        keys[0x31] = True
        clock["t"] = 0.0
        tick()
        keys[0x31] = False
        clock["t"] = 0.005
        tick()
        keys[0x31] = True
        clock["t"] = 0.010                       # 쿨다운(40ms) 안의 재입력 → 무시
        tick()
        self.assertEqual(fired, ["alt+1"])
        keys[0x31] = False
        clock["t"] = 0.020
        tick()
        keys[0x31] = True
        clock["t"] = 0.100                       # 쿨다운 지난 입력 → 발동
        tick()
        self.assertEqual(fired, ["alt+1", "alt+1"])

    def test_multiple_alt_digit_bindings_fire_independently(self):
        overlay, clock, keys, fired, tick = self._world(
            hotkeys=(('alt+1', None), ('alt+4', None)))
        keys[0x31] = True                         # Alt+1
        clock["t"] = 0.0
        tick()
        keys[0x31] = False
        clock["t"] = 0.02
        tick()
        keys[0x34] = True                         # Alt+4 (Alt 꾹 누른 채)
        clock["t"] = 0.04
        tick()
        self.assertEqual(fired, ["alt+1", "alt+4"])

    def test_trigger_gate_dedups_wm_hotkey_and_edge_poll_same_press(self):
        import overlay
        clock = {"t": 0.0}
        gate = overlay.HotkeyTriggerGate(dedup_sec=0.06, now=lambda: clock["t"])
        self.assertTrue(gate.accept("alt+1"))     # WM_HOTKEY 가 먼저 발동
        clock["t"] = 0.012                       # 12ms 뒤 엣지 폴링이 같은 입력을 감지
        self.assertFalse(gate.accept("alt+1"))    # 두 번 발동 방지
        clock["t"] = 0.150                       # 다음 실제 탭은 통과
        self.assertTrue(gate.accept("alt+1"))
        clock["t"] = 0.150
        self.assertTrue(gate.accept("alt+4"))     # 다른 키는 독립

    def test_hotkey_uses_edge_poll_only_for_modifier_hotkeys(self):
        import overlay
        for hk in ("alt+1", "alt+4", "ctrl+s", "shift+2"):
            self.assertTrue(overlay.hotkey_uses_edge_poll(hk), hk)
        for hk in ("f2", "f3", "f6", "f10", "f11"):
            self.assertFalse(overlay.hotkey_uses_edge_poll(hk), hk)
        self.assertFalse(overlay.hotkey_uses_edge_poll("alt+"))   # 해석 불가

    def test_edge_watcher_ignores_unparseable_binding(self):
        import overlay
        w = overlay.HotkeyEdgeWatcher([("alt+", lambda: None)], is_down=lambda vk: True)
        self.assertEqual(w.poll_once(), [])


if __name__ == "__main__":
    unittest.main()
