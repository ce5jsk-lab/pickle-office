"""v3 OCR & 환율 브리지: tom_divcheck.py v2.0.1의 검증된 OCR 로직을 재사용하고
요청/보유 품목명 OCR 및 실시간 환율 조회(실패 시 조용한 폴백 없이 None 반환)를 붙인다.

품목명 OCR: 1줄 영역 우선 → 확정 실패 시에만 2줄 영역 폴백, 3배 확대 + threshold 115/135 2단 후보,
그리고 poe2/dicts/name-dictionary-currency.md 정본명 사전으로 한글 오독을 보수적으로 보정한다.
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import sys
import time
import urllib.request
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path
from typing import Callable, Sequence

# 상위 폴더의 검증된 tom_divcheck.py v2.0.1 재사용
_PARENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

import tom_divcheck as td  # noqa: E402
from engine import (  # noqa: E402
    CaptureMeta, CHAOS_NAME, DIVINE_NAME, EXALTED_NAME, GREATER_CHAOS_NAME, GREATER_EXALTED_NAME,
    PERFECT_CHAOS_NAME, PERFECT_EXALTED_NAME, RATE_PAIRS, SUPPORTED_CURRENCIES, Row,
    canonical_currency, resolve_rate, strip_currency_quantity_suffix,
)

# 2048x1144 인게임 화폐 교환소 실측 비율 (아이콘·테두리 제외 순수 텍스트만)
# 1줄 이름 기본 영역 — 먼저 시도한다. (코드 최초 실측값 그대로)
REQ_NAME_REGION = {"left": 0.160, "top": 0.218, "width": 0.130, "height": 0.036}
OFF_NAME_REGION = {"left": 0.422, "top": 0.218, "width": 0.115, "height": 0.036}
# 2줄 줄바꿈 긴 이름('산산이 조각난 트리스켈리온' 등) 폴백 영역 — 1줄 OCR이 확정에 실패했을 때만 쓴다.
REQ_NAME_REGION_2LINE = {"left": 0.160, "top": 0.212, "width": 0.130, "height": 0.052}
OFF_NAME_REGION_2LINE = {"left": 0.422, "top": 0.212, "width": 0.115, "height": 0.052}

# 전체 호가창 호버 팝업(체결 가능 거래 + 경쟁 거래 위아래 두 표) 캡처 영역 — Alt+1 [담기] 전용.
# 2026-12-30 실사용 스크린샷(2048x1152 = 2560x1440 의 0.8배) 실측:
#   팝업 내부 x 0.2813~0.3862 · 두 표 행 y 0.204~0.503 → 테두리 안쪽으로 크롭해 배경 숫자 유입 차단.
#   2560x1440 에서는 x 720..976 · y 201..755 (256x554px) — glyph_ocr 이중 표 인식기의 기준 폭(256)과 같다.
DUAL_POPUP_REGION = {"left": 0.2815, "top": 0.140, "width": 0.100, "height": 0.385}

DIVINE_ID = "Metadata/Items/Currency/CurrencyModValues"
EXALT_ID = "Metadata/Items/Currency/CurrencyAddModToRare"
CHAOS_ID = "Metadata/Items/Currency/CurrencyRerollRare"
# 고액 준기축 — poe2/dicts/name-dictionary-currency.md 정본 Metadata
GREATER_EXALT_ID = "Metadata/Items/Currency/CurrencyAddModToRare2"
PERFECT_EXALT_ID = "Metadata/Items/Currency/CurrencyAddModToRare3"
GREATER_CHAOS_ID = "Metadata/Items/Currency/CurrencyRerollRare2"
PERFECT_CHAOS_ID = "Metadata/Items/Currency/CurrencyRerollRare3"
LEAGUE = "Conquerors of Wraeclast"

_CURRENCY_IDS = {
    DIVINE_NAME: DIVINE_ID,
    EXALTED_NAME: EXALT_ID,
    CHAOS_NAME: CHAOS_ID,
    GREATER_EXALTED_NAME: GREATER_EXALT_ID,
    GREATER_CHAOS_NAME: GREATER_CHAOS_ID,
    PERFECT_EXALTED_NAME: PERFECT_EXALT_ID,
    PERFECT_CHAOS_NAME: PERFECT_CHAOS_ID,
}

# 자동 환율 캐시 직접 시장 쌍: (캐시 키, 기준 화폐 ID(1), 표시 화폐 ID(N))
# 키와 방향은 engine.RATE_PAIRS와 동일 (값 = 1 기준 화폐 = N 표시 화폐)
_CURRENCY_PAIR_SPECS = tuple(
    (key, _CURRENCY_IDS[base], _CURRENCY_IDS[quote]) for key, base, quote in RATE_PAIRS
)


def _grab_box_png(sct, mon: dict, region: dict) -> bytes:
    import mss.tools

    box = region_box(mon, region)
    shot = sct.grab(box)
    return mss.tools.to_png(shot.rgb, shot.size)


def region_box(mon: dict, region: dict) -> dict:
    """모니터 사각형(mon) + 비율 영역(region) → mss grab 픽셀 박스 (순수 함수, 테스트용)."""
    return {
        "left": mon["left"] + int(mon["width"] * region["left"]),
        "top": mon["top"] + int(mon["height"] * region["top"]),
        "width": int(mon["width"] * region["width"]),
        "height": int(mon["height"] * region["height"]),
    }


def dual_capture_box(mon: dict) -> dict:
    """Alt+1 이중 표 캡처의 픽셀 박스 (DUAL_POPUP_REGION 기준). 2560x1440 → 256x554."""
    return region_box(mon, DUAL_POPUP_REGION)


# ---------------------------------------------------------------------------
# 품목명 사전 보정 (한글 OCR 오독 복원)
# ---------------------------------------------------------------------------
# 화폐 이름 사전(한글 정본명) 마크다운 경로 — 이 파일 기준 상대 계산이라 어떤 cwd에서 실행해도 찾는다.
# (v3/ocr_bridge.py → parents[3] = poe2/)
_NAME_DICT_PATH = Path(__file__).resolve().parents[3] / "dicts" / "name-dictionary-currency.md"

NAME_SCALE = 3                 # 확대 배율 (4x는 얇은 받침이 깎여 3x로 복원)
NAME_THRESHOLDS = (115, 135)   # 이진화 2단: 115는 어두운 얇은 받침 보존, 135는 기존값
FUZZY_MIN_SCORE = 0.85         # 자모 유사도 하한
FUZZY_MIN_MARGIN = 0.08        # 1위-2위 점수차 하한 (접두어/등급만 다른 동종 아이템 오매칭 방지)
FUZZY_MIN_ANCHOR = 0.5         # 첫 글자 자모 Dice 하한 (등급·접두어가 다른 아이템 차단)
FUZZY_PREFILTER = 0.6          # 후보 거르기(자모 multiset 겹침 상한)
PREFIX_MIN_LEN = 2             # 잘린 이름 복원 최소 글자 수
PREFIX_MIN_COVERAGE = 0.5      # 원래 이름 대비 남은 비율 하한
CURRENCY_OCR_MIN_RATIO = 0.65  # 기본 화폐 3종 1글자 오독 방어 (같은 길이일 때만)

_CHOSEONG = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
_JUNGSEONG = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
_JONGSEONG = ("", "ㄱ", "ㄲ", "ㄳ", "ㄴ", "ㄵ", "ㄶ", "ㄷ", "ㄹ", "ㄺ", "ㄻ", "ㄼ", "ㄽ", "ㄾ", "ㄿ", "ㅀ",
              "ㅁ", "ㅂ", "ㅄ", "ㅅ", "ㅆ", "ㅇ", "ㅈ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ")


def _compact(text: str) -> str:
    return "".join((text or "").split())


def _hangul_count(text: str) -> int:
    return sum(1 for ch in (text or "") if "\uac00" <= ch <= "\ud7a3")


def _to_jamo(text: str) -> str:
    """한글을 초성·중성·종성 자모로 풀어 쓴다(비한글은 소문자 그대로, 공백 무시)."""
    out: list[str] = []
    for ch in text:
        if ch.isspace():
            continue
        code = ord(ch)
        if 0xAC00 <= code <= 0xD7A3:
            idx = code - 0xAC00
            out.append(_CHOSEONG[idx // 588])
            out.append(_JUNGSEONG[(idx % 588) // 28])
            jong = _JONGSEONG[idx % 28]
            if jong:
                out.append(jong)
        else:
            out.append(ch.lower())
    return "".join(out)


def _first_char_jamo_dice(a_compact: str, b_compact: str) -> float:
    """첫 글자의 자모 겹침(Dice). '상위/하위/완벽한'처럼 첫 글자가 다르거나 훼손되면 낮아진다."""
    if not a_compact or not b_compact:
        return 0.0
    ja = Counter(_to_jamo(a_compact[0]))
    jb = Counter(_to_jamo(b_compact[0]))
    if not ja or not jb:
        return 0.0
    inter = sum((ja & jb).values())
    return 2.0 * inter / (sum(ja.values()) + sum(jb.values()))


@dataclass(frozen=True)
class NameMatch:
    """품목명 OCR 1건의 판정 결과. 원문(raw)과 보정 결과(canonical)를 구분해 남긴다."""
    raw: str = ""
    canonical: str = ""
    matched: bool = False      # 사전·기본 화폐로 확정했는지
    kind: str = ""             # exact | prefix | currency | fuzzy | ""
    score: float = 0.0         # 1순위 유사도(0~1). exact=1.0, prefix=남은 글자 비율, fuzzy=자모 유사도
    best_candidate: str = ""   # 1순위 사전 후보 (확정이면 canonical과 같음)
    runner_up: str = ""        # 2순위 사전 후보 (진단용)
    runner_up_score: float = 0.0

    @property
    def corrected(self) -> bool:
        return bool(self.canonical) and self.canonical != (self.raw or "").strip()


def _parse_dictionary_markdown(text: str) -> tuple[str, ...]:
    """name-dictionary-currency.md 표에서 '한글' 열(2번째 열) 정본명만 뽑는다."""
    names: list[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        row = line.strip()
        if not row.startswith("|"):
            continue
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) < 2:
            continue
        english, korean = cells[0], cells[1]
        if not english or not korean or english == "영문" or set(english) <= set("-: "):
            continue
        if korean in seen:      # '분해의 수호하는 룬'은 동명 2종 → 1개로 합친다
            continue
        seen.add(korean)
        names.append(korean)
    return tuple(names)


_DICT_CACHE: tuple[str, ...] | None = None


def _load_name_dictionary(path: str | os.PathLike | None = None) -> tuple[str, ...]:
    """화폐 이름 사전(한글 정본명) 로드. 파일이 없으면 빈 튜플(크래시 없음)."""
    global _DICT_CACHE
    if path is not None:
        p = Path(path)
    else:
        if _DICT_CACHE is not None:
            return _DICT_CACHE
        p = _NAME_DICT_PATH
    try:
        names = _parse_dictionary_markdown(p.read_text(encoding="utf-8"))
    except OSError:
        names = ()
    if path is None:
        _DICT_CACHE = names
    return names


class _NameIndex:
    """사전명 compact·자모 인덱스 (lazy 1회 계산)."""
    __slots__ = ("names", "compact", "jamo", "jamo_counters", "jamo_len", "exact",
                 "prefix_pool_compact", "prefix_pool_name")

    def __init__(self, names: Sequence[str]):
        self.names = tuple(names)
        self.compact = tuple(_compact(n) for n in self.names)
        self.jamo = tuple(_to_jamo(c) for c in self.compact)
        self.jamo_counters = tuple(Counter(j) for j in self.jamo)
        self.jamo_len = tuple(len(j) for j in self.jamo)
        self.exact: dict[str, str] = {}
        for c, n in zip(self.compact, self.names):
            self.exact.setdefault(c, n)
        # 잘린 이름(접두어) 복원 후보: 사전 + 사전에 없는 기본 화폐(엑잘티드/카오스/신성한 오브).
        # 상위/완벽한 등급은 이미 사전에 있어 중복 추가하지 않는다(접두어 후보 유일성 유지).
        extra = tuple(c for c in SUPPORTED_CURRENCIES if _compact(c) not in self.exact)
        self.prefix_pool_compact = self.compact + tuple(_compact(c) for c in extra)
        self.prefix_pool_name = self.names + extra


_INDEX_CACHE: _NameIndex | None = None


def _name_index() -> _NameIndex:
    global _INDEX_CACHE
    if _INDEX_CACHE is None:
        _INDEX_CACHE = _NameIndex(_load_name_dictionary())
    return _INDEX_CACHE


def _reset_name_cache() -> None:
    """(테스트용) 사전·인덱스 캐시를 비운다."""
    global _DICT_CACHE, _INDEX_CACHE
    _DICT_CACHE = None
    _INDEX_CACHE = None


def _match_base_currency(compact_q: str) -> tuple[str | None, float]:
    """지원 화폐 7종 정확 일치 또는 '같은 길이'의 1글자 오독만 정본으로 되돌린다("늬성한오브"→"신성한 오브").
    길이가 다르면 '상위/완벽한 ~ 오브'를 기본 화폐로 잘못 붙일 수 있어 거부한다.
    """
    best_ratio, best_name = 0.0, None
    for canon in SUPPORTED_CURRENCIES:
        cc = _compact(canon)
        if compact_q == cc:
            return canon, 1.0
        if len(compact_q) == len(cc):
            ratio = SequenceMatcher(None, compact_q, cc).ratio()
            if ratio > best_ratio:
                best_ratio, best_name = ratio, canon
    if best_name is not None and best_ratio >= CURRENCY_OCR_MIN_RATIO:
        return best_name, best_ratio
    return None, best_ratio


def match_name(raw: str, names: Sequence[str] | None = None) -> NameMatch:
    """OCR 원문을 사전 정본명으로 보수적으로 보정한다.

    순서: ① 공백 제거 정확 일치 ② 지원 화폐 7종 정규화(같은 길이의 1글자 오독만) + 뒤 수량 꼬리 제거
    ③ 잘린 이름(접두어) 복원 — 사전+기본 화폐 후보가 유일할 때만
    ④ 자모 유사도 퍼지 — 1위 ≥ 0.85, 1·2위 차 ≥ 0.08, 첫 글자 자모 Dice ≥ 0.5를 모두 만족할 때만.
    확신이 없으면 원문 그대로 돌려준다(엉뚱한 아이템으로 덮어쓰지 않음).
    """
    text = (raw or "").strip()
    compact_q = _compact(text)
    if not compact_q:
        return NameMatch(raw=text, canonical=text)

    idx = _name_index() if names is None else _NameIndex(names)

    exact = idx.exact.get(compact_q)
    if exact is not None:
        return NameMatch(raw=text, canonical=exact, matched=True, kind="exact", score=1.0, best_candidate=exact)

    # 지원 화폐명 뒤에 수량 배지·박스 경계 영숫자 노이즈('신성한 오브 2', '신성한 오브 8c',
    # '완벽한 엑잘티드 오브 12')가 붙어 읽힌 경우 → 화폐명만 남긴다(긴 이름 우선).
    # 지원 밖 이름·한글 접미·일반 품목명은 그대로 둔다.
    qty_currency = strip_currency_quantity_suffix(text)
    if qty_currency is not None:
        return NameMatch(raw=text, canonical=qty_currency, matched=True, kind="currency",
                         score=1.0, best_candidate=qty_currency)

    cur_name, cur_ratio = _match_base_currency(compact_q)
    if cur_name is not None and cur_ratio >= 1.0:
        return NameMatch(raw=text, canonical=cur_name, matched=True, kind="currency", score=1.0, best_candidate=cur_name)

    if len(compact_q) >= PREFIX_MIN_LEN:
        hits = [i for i, c in enumerate(idx.prefix_pool_compact) if c.startswith(compact_q) and c != compact_q]
        if len(hits) == 1:
            hit = hits[0]
            coverage = len(compact_q) / len(idx.prefix_pool_compact[hit])
            if coverage >= PREFIX_MIN_COVERAGE:
                canonical = idx.prefix_pool_name[hit]
                kind = "currency" if hit >= len(idx.names) else "prefix"
                return NameMatch(raw=text, canonical=canonical, matched=True, kind=kind,
                                 score=round(coverage, 3), best_candidate=canonical)

    if cur_name is not None:
        # 같은 길이의 1글자 오독("늬성한오브" → "신성한 오브")만 여기까지 온다
        return NameMatch(raw=text, canonical=cur_name, matched=True, kind="currency",
                         score=round(cur_ratio, 3), best_candidate=cur_name)

    # 자모 유사도 퍼지: multiset 겹침 상한으로 후보를 거른 뒤 SequenceMatcher로 정밀 비교
    jamo_q = _to_jamo(compact_q)
    jlen_q = len(jamo_q)
    cnt_q = Counter(jamo_q)
    first: tuple[float, str] = (-1.0, "")
    second: tuple[float, str] = (-1.0, "")
    for i, n in enumerate(idx.names):
        inter = sum(min(v, idx.jamo_counters[i].get(k, 0)) for k, v in cnt_q.items())
        if 2.0 * inter / (jlen_q + idx.jamo_len[i]) < FUZZY_PREFILTER:
            continue
        ratio = SequenceMatcher(None, jamo_q, idx.jamo[i]).ratio()
        if ratio > first[0]:
            second, first = first, (ratio, n)
        elif ratio > second[0]:
            second = (ratio, n)
    if first[0] < 0:
        first = (0.0, "")
    if second[0] < 0:
        second = (0.0, "")
    currency_prefix = any(_compact(c).startswith(compact_q) and _compact(c) != compact_q
                          for c in SUPPORTED_CURRENCIES)
    if (first[1] and not currency_prefix
            and first[0] >= FUZZY_MIN_SCORE and (first[0] - second[0]) >= FUZZY_MIN_MARGIN
            and _first_char_jamo_dice(compact_q, _compact(first[1])) >= FUZZY_MIN_ANCHOR):
        return NameMatch(raw=text, canonical=first[1], matched=True, kind="fuzzy", score=round(first[0], 3),
                         best_candidate=first[1], runner_up=second[1], runner_up_score=round(second[0], 3))
    return NameMatch(raw=text, canonical=text, matched=False, kind="", score=round(first[0], 3),
                     best_candidate=first[1], runner_up=second[1], runner_up_score=round(second[0], 3))


def _preprocess_name(raw_png: bytes, threshold: int = NAME_THRESHOLDS[0], scale: int = NAME_SCALE) -> bytes:
    """검은 배경 순백 한글 이름 전용 이진화(기본 threshold=115) + 3배 확대 + 여백.

    threshold 이상 픽셀을 글씨(검정)로 뽑는다. 115는 어둡고 얇은 받침(ㄴ·ㄹ·ㅁ)까지 보존하며,
    4x 확대는 얇은 획을 깎아먹어 3x로 복원했다.
    """
    from PIL import Image

    img = Image.open(io.BytesIO(raw_png)).convert("L")
    bw = img.point(lambda p: 0 if p >= threshold else 255)
    bw = bw.resize((img.width * scale, img.height * scale), Image.NEAREST)
    padded = Image.new("L", (bw.width + 40, bw.height + 40), 255)
    padded.paste(bw, (20, 20))
    buf = io.BytesIO()
    padded.save(buf, format="PNG")
    return buf.getvalue()


def _ocr_name_text(pre_png: bytes) -> str:
    """전처리된 이름 이미지 1장을 Windows 한국어 OCR로 읽어 정리한 문자열.

    단어를 줄(y) 단위로 묶어 위→아래, 줄 안은 왼쪽→오른쪽으로 이어 2줄 이름 순서가 뒤섞이지 않는다.
    한글·영문·숫자·공백만 남겨 아이콘 테두리 노이즈를 제거한다.
    """
    words = asyncio.run(td.ocr_windows(pre_png))
    lines = td._group_words_to_lines(words)
    text = " ".join(lines)
    text = "".join(
        ch for ch in text
        if ("\uac00" <= ch <= "\ud7a3") or (ch.isascii() and (ch.isalnum() or ch == " "))
    ).strip()
    return " ".join(text.split())


def _candidate_rank(m: NameMatch) -> tuple[int, float, int, int]:
    """후보 비교 우선순위: 사전 확정 > 유사도 > 한글 글자 수 > 전체 길이."""
    return (1 if m.matched else 0, m.score, _hangul_count(m.raw), len(m.raw))


def _resolve_name_candidate(raw_png: bytes) -> NameMatch:
    """캡처 1장을 threshold 115→135 2단으로 OCR하고 사전 매칭 점수가 높은 후보를 채택.

    1차(115)에서 정확 일치로 확정되면 2차는 생략한다. 모두 실패하면 빈 NameMatch.
    """
    best: NameMatch | None = None
    for threshold in NAME_THRESHOLDS:
        try:
            text = _ocr_name_text(_preprocess_name(raw_png, threshold=threshold, scale=NAME_SCALE))
        except Exception:
            continue
        cand = match_name(text)
        if best is None or _candidate_rank(cand) > _candidate_rank(best):
            best = cand
        if best.matched and best.kind == "exact":
            break
    return best if best is not None else NameMatch()


def _ocr_name_sync(raw_png: bytes) -> str:
    """캡처 1장 → 최종 품목명(사전 보정 포함). 기존 시그니처 유지."""
    return _resolve_name_candidate(raw_png).canonical


def _read_name(grab_fn: Callable[[dict], bytes], region_one_line: dict, region_two_line: dict) -> tuple[NameMatch, str]:
    """1줄 영역 우선 OCR → 확정 실패(빈 문자열·한글 없음·사전 매칭 실패) 시에만 2줄 영역 폴백.

    둘 다 확정 못 하면 후보 우선순위가 높은 쪽을 남긴다. 반환: (NameMatch, "1line" | "2line")
    """
    m1 = _resolve_name_candidate(grab_fn(region_one_line))
    if m1.matched and _hangul_count(m1.canonical) > 0:
        return m1, "1line"
    m2 = _resolve_name_candidate(grab_fn(region_two_line))
    if _candidate_rank(m2) > _candidate_rank(m1):
        return m2, "2line"
    return m1, "1line"


def _to_engine_rows(parsed_rows: list[dict], lt_rows: list[dict]) -> list[Row]:
    """tom_divcheck 파싱 결과(dict)를 engine.Row 리스트로 변환."""
    out: list[Row] = []
    for r in parsed_rows:
        out.append(Row(
            left=float(r["left"]),
            right=float(r["right"]),
            stock=r.get("stock_units"),
            is_lt=bool(r.get("is_lt", False)),
            repaired=bool(r.get("repaired_decimal") or r.get("patched_stock")),
            repair_kind=r.get("repair_kind") or ("소수점 복원" if r.get("repaired_decimal") else ("재고 보정" if r.get("patched_stock") else "")),
        ))
    for r in lt_rows:
        out.append(Row(
            left=float(r.get("left", 1.0)),
            right=float(r.get("right", 0.0)),
            stock=r.get("stock_units"),
            is_lt=True,
        ))
    return out


def capture_once(save_png_fn: Callable[[bytes], None] | None = None) -> tuple[list[Row], CaptureMeta, dict]:
    """단축키 1회 → 팝업 비율/재고 + 요청/보유 아이템명 1회 캡처.

    반환: (rows, CaptureMeta, debug_info)
    자동 반복 캡처 없음.
    """
    import mss

    now = time.time()
    with mss.mss() as sct:
        mon = sct.monitors[1]

        def grab(region: dict) -> bytes:
            return _grab_box_png(sct, mon, region)

        raw_popup = grab(td.REGION)
        req_match, req_region = _read_name(grab, REQ_NAME_REGION, REQ_NAME_REGION_2LINE)
        off_match, off_region = _read_name(grab, OFF_NAME_REGION, OFF_NAME_REGION_2LINE)

    if save_png_fn is not None:
        save_png_fn(raw_popup)

    # 1순위: 픽셀 템플릿 매칭 (glyph_ocr.py) — 무손실 raw_popup에서 오독 원천 차단
    # 0행이거나 예외 시에만 기존 tom_divcheck OCR(td.run_once)로 폴백
    parsed, lt_rows = [], []
    reader_used = "glyph"
    try:
        import glyph_ocr
        parsed, lt_rows, _g_dbg = glyph_ocr.parse_popup_image(raw_popup)
        if parsed or lt_rows:
            print(f"[v3/glyph] {len(parsed)}행 인식 (제외 '<': {len(lt_rows)}행): "
                  + ", ".join(f"{r['ratio']}/{r['stock_units']}" for r in parsed), flush=True)
    except Exception as e:
        print(f"[v3/glyph] 예외 → OCR 폴백: {e}", flush=True)
        parsed, lt_rows = [], []
    if not parsed and not lt_rows:
        reader_used = "ocr_fallback"
        parsed, lt_rows = td.run_once()

    req_name = req_match.canonical
    off_name = off_match.canonical
    if req_match.corrected:
        print(f"[v3/ocr] 요청명 보정: {req_match.raw!r} → {req_match.canonical!r} "
              f"({req_match.kind} {req_match.score:.2f})", flush=True)
    if off_match.corrected:
        print(f"[v3/ocr] 보유명 보정: {off_match.raw!r} → {off_match.canonical!r} "
              f"({off_match.kind} {off_match.score:.2f})", flush=True)

    rows = _to_engine_rows(parsed, lt_rows)
    meta = CaptureMeta(request_item=req_name, hold_item=off_name, captured_at=now)
    info = {
        "req_name": req_name,
        "off_name": off_name,
        "req_name_raw": req_match.raw,
        "off_name_raw": off_match.raw,
        "req_match": req_match.kind,
        "off_match": off_match.kind,
        "req_score": req_match.score,
        "off_score": off_match.score,
        "req_region": req_region,
        "off_region": off_region,
        "req_corrected": req_match.corrected,
        "off_corrected": off_match.corrected,
        "parsed_count": len(parsed),
        "lt_count": len(lt_rows),
        "reader": reader_used,
        # OCR 원문 비율 문자열 — 행 순서는 rows 와 동일(parsed 뒤 lt_rows).
        # 호가창 인박스(orderbook_inbox)가 '1:10.50' 같은 표시 원문을 그대로 보존할 때 쓴다.
        "ratios": [str(r.get("ratio", "")) for r in parsed] + [str(r.get("ratio", "")) for r in lt_rows],
    }
    return rows, meta, info


def capture_dual_once(save_png_fn: Callable[[bytes], None] | None = None) -> tuple[list[dict], list[dict], CaptureMeta, dict]:
    """Alt+1 [담기] 1회 → 화폐 교환 호버 팝업 **전체**(체결 가능 거래 + 경쟁 거래 두 표) 캡처·OCR.

    반환: (feasible_rows, competing_rows, meta, info)
      - feasible_rows  : 위 표 '체결 가능 거래' 행 dict (glyph_ocr.parse_dual_popup_image 스키마)
      - competing_rows : 아래 표 '경쟁 거래' 행 dict (표가 안 보이거나 판독 실패면 [])
    비Windows · mss 없음 · 화면 접근 불가면 예외를 그대로 올린다 — 호출부(overlay)가 직전
    F2/F3 OCR 스냅샷(last_ocr_snap)으로 폴백한다. 자동 반복 캡처 없음.
    """
    import mss

    now = time.time()
    with mss.mss() as sct:
        mon = sct.monitors[1]

        def grab(region: dict) -> bytes:
            return _grab_box_png(sct, mon, region)

        raw_dual = grab(DUAL_POPUP_REGION)
        req_match, req_region = _read_name(grab, REQ_NAME_REGION, REQ_NAME_REGION_2LINE)
        off_match, off_region = _read_name(grab, OFF_NAME_REGION, OFF_NAME_REGION_2LINE)

    if save_png_fn is not None:
        save_png_fn(raw_dual)

    import glyph_ocr
    parsed = glyph_ocr.parse_dual_popup_image(raw_dual)
    feasible = list(parsed.get("feasible") or [])
    competing = list(parsed.get("competing") or [])
    print(f"[v3/dual] 체결 가능 {len(feasible)}행 · 경쟁 거래 {len(competing)}행 "
          f"(임계값 {parsed.get('threshold')}, 점수 {parsed.get('score')})", flush=True)

    meta = CaptureMeta(request_item=req_match.canonical, hold_item=off_match.canonical, captured_at=now)
    info = {
        "reader": "glyph_dual",
        "dual": True,
        "req_name": req_match.canonical,
        "off_name": off_match.canonical,
        "req_name_raw": req_match.raw,
        "off_name_raw": off_match.raw,
        "req_match": req_match.kind,
        "off_match": off_match.kind,
        "req_score": req_match.score,
        "off_score": off_match.score,
        "req_region": req_region,
        "off_region": off_region,
        "feasible_count": len(feasible),
        "competing_count": len(competing),
        "threshold": parsed.get("threshold"),
        "score": parsed.get("score"),
    }
    return feasible, competing, meta, info


_LEGACY_RATE_DECIMALS = {"div_ex": 1, "div_chaos": 2, "chaos_ex": 2}


def _round_market_rate(key: str, value: float) -> float:
    """시장 환율 반올림: 기존 3쌍은 기존 소수 자리 그대로, 신규 12쌍은 유효숫자 4자리(작은 환율 0.0014 등 보존)."""
    if key in _LEGACY_RATE_DECIMALS:
        return round(value, _LEGACY_RATE_DECIMALS[key])
    return float(f"{value:.4g}")


def parse_currency_rates(data: dict, league: str = LEAGUE) -> dict[str, float]:
    """GGG 직전 정각 다이제스트의 시장 목록에서 직접 시장 쌍 환율을 꺼낸다.

    기존 1디↔엑 공식과 동일하게 volume_traded 비율(표시 화폐 거래량 / 기준 화폐 거래량)로 계산한다.
      - 기존 3쌍: div_ex(1 신성한=N 엑잘, 소수 1자리) · div_chaos(2자리) · chaos_ex(2자리)
      - 신규 12쌍: 디/엑/카 ↔ 상위·완벽한 엑잘티드/카오스 (유효숫자 4자리)
    시장에 없는 쌍(거래량 0 포함)은 넣지 않는다 — 교차 추론하지 않고 resolve_rate가 None/경고로 처리.
    """
    markets = data.get("markets", []) if isinstance(data, dict) else []
    by_pair: dict[frozenset, dict] = {}
    for m in markets:
        if not isinstance(m, dict) or m.get("league") != league:
            continue
        mp = m.get("market_pair")
        if not isinstance(mp, list) or len(mp) != 2:
            continue
        by_pair.setdefault(frozenset(mp), m)
    out: dict[str, float] = {}
    for key, base_id, quote_id in _CURRENCY_PAIR_SPECS:
        m = by_pair.get(frozenset((base_id, quote_id)))
        if not m:
            continue
        vt = m.get("volume_traded") or {}
        b = vt.get(base_id, 0)
        q = vt.get(quote_id, 0)
        if b > 0 and q > 0:
            out[key] = _round_market_rate(key, q / b)
    return out


def latest_digest_hour(now: float | None = None) -> int:
    """직전에 발행 완료된 정각 다이제스트 타임스탬프(epoch 초).

    진행 중인 이번 시간대 다이제스트는 아직 404라서 한 시간 전 정각을 쓴다.
    (예: 23:10 KST 조회 → 22:00 KST 정각 = 1798376400)
    """
    t = time.time() if now is None else now
    return (int(t) // 3600 - 1) * 3600


def fetch_currency_rates(timeout: float = 6.0) -> tuple[dict[str, float], str]:
    """GGG 공식 직전 정각 다이제스트에서 직접 시장 쌍(디↔엑·디↔카·카↔엑 + 디/엑/카↔상위·완벽한 엑잘티드/카오스) 환율을 조회.
    실패 시 조용한 폴백 없이 ({}, 사유) 반환. 일부 쌍만 있으면 있는 것만 담는다.
    """
    hour = latest_digest_hour()
    url = f"https://web.poecdn.com/api/currency-exchange/poe2/{hour}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "poe2-fx-overlay-v3/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read(15_000_000))
    except Exception as err:
        return {}, f"환율 조회 실패: {type(err).__name__}"
    rates = parse_currency_rates(data)
    if not rates:
        return {}, "리그 환율 항목 없음"
    missing = [k for k, _, _ in _CURRENCY_PAIR_SPECS if k not in rates]
    msg = f"{hour} API 기준" + (f" · 누락 {','.join(missing)}" if missing else "")
    return rates, msg


def rate_for_pair(
    buy_hold: str,
    sell_req: str,
    rates: dict | None,
    manual_rate_ex_per_div: float | None = None,
) -> tuple[float | None, str]:
    """읽힌 (buy_hold, sell_req) 쌍에 맞는 환율 반환: 1 sell_req = N buy_hold.

    동일 화폐 왕복이면 1.0. 수동값(1디=엑)은 사용자가 직접 지정했을 때만 div↔ex를 override.
    직접 시장 쌍이 없는 화폐 조합은 조용히 추정하지 않고 (None, 사유)를 돌려준다.
    """
    a_raw = "".join((buy_hold or "").split())
    b_raw = "".join((sell_req or "").split())
    if not a_raw or not b_raw:
        return None, "화폐명 미확인"
    a = canonical_currency(buy_hold)
    b = canonical_currency(sell_req)
    if a == b:
        return 1.0, "동일 화폐 왕복(환율 1.0)"
    rate = resolve_rate(buy_hold, sell_req, rates, manual_rate_ex_per_div)
    if rate is None:
        return None, f"환율 없음: 1 {sell_req} → {buy_hold}"
    try:
        manual = float(manual_rate_ex_per_div) if manual_rate_ex_per_div is not None else 0.0
    except (TypeError, ValueError):
        manual = 0.0
    if manual > 0 and {a, b} == {DIVINE_NAME, EXALTED_NAME}:
        return rate, "수동 설정값"
    return rate, "자동 환율"


def fetch_ex_per_div(timeout: float = 6.0) -> tuple[float | None, str]:
    """(하위 호환) 1신성한 오브 = 몇 엑잘티드 오브인지 조회.
    실패 시 조용한 폴백 없이 (None, 사유) 반환!
    """
    rates, msg = fetch_currency_rates(timeout)
    rate = rates.get("div_ex")
    if rate is None:
        return None, msg
    return rate, msg
