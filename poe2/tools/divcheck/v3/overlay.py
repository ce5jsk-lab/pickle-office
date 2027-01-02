"""환차익 오버레이 v3 — 셰리 껍데기/엔진 + 톰 v2.0.1 검증 OCR + 품목명/방향 자동 차단.

실행 (Windows):
  pip install mss pillow winrt-Windows.Media.Ocr winrt-Windows.Graphics.Imaging winrt-Windows.Storage.Streams winrt-Windows.Globalization keyboard pystray
  python overlay.py

단축키 (settings.json에서 변경 가능 — Ctrl 충돌 0% · 펑션키 + 호가창 인박스 Alt+1/2/3 기본):
  F2           매수 고정 캡처 (누를 때마다 현재 팝업을 매수로 새로 저장·고정)
  F3           매도 비교 캡처 (저장된 매수는 유지하고 새 매도만 캡처해 즉시 계산·반복 비교)
  F6           숨김/보이기
  F8           편집 모드 전환 (기본 클릭 통과)
  F7           초기화
  F10          종료
  Alt+1        호가창 큐에 담기 ([담기]) — 화면의 화폐 교환 호버 팝업(체결 가능 거래 + 경쟁 거래 두 표)을
               직접 캡처·OCR 해 1건으로 담는다(캡처 불가 시 직전 F2/F3 OCR 1건 폴백). 같은 종목+통화쌍은
               최신으로 교체, 최대 15건
  Alt+2        호가창 묶음 올리기 ([올리기]) — orderbook-inbox 브랜치 latest_orderbooks.md 덮어쓰기, 성공 시 큐 비움
  Alt+3        호가창 큐 비우기 ([비우기])
  Alt+4        경로석(Waystone) 0.1초 가치 판독 — 게임에서 경로석 위에 마우스만 올리고 Alt+4 1번
               (Alt 를 꾹 누른 채 숫자 키만 떼고 다시 눌러도 매번 즉시 판독 · 설정에서 Alt+1 등으로 변경 가능):
               곧바로 자동 Ctrl+C 1회 전송(눌린 Alt 는 같은 배치 안에서 잠시 올렸다 복구) → 클립보드 시퀀스
               변경 감지(최대 ~0.26초, 변경 없으면 현재 클립보드 폴백) → 클립보드를 딱 1회만 읽어
               waystone_grader 로 실측 72규칙 판정 → 오버레이에 초슬림 2줄(배지+위험 키워드 · 5대 수치)만,
               아이템명·매칭 규칙·주의 옵션 전체는 콘솔 로그에 출력 (백그라운드 클립보드 감시 없음)
  (호가창 인박스 상세·파일 포맷·토큰 설정은 orderbook_inbox.py · README.md 참고)

[낚시] 모드 (편집 모드에서 하단 상시 바의 [낚시] 버튼으로 전환):
  F2           매수 대기 창 캡처 (기축 화폐 ↔ 템 · 정방향/역방향 모두) · 내가 1틱 앞 1위로 걸 호가 사다리
  F3           즉각 매도벽 캡처 (기축 화폐 ↔ 템 · 정방향/역방향 모두) · 사자마자 즉시 던질 매수벽
  두 캡처가 모두 있으면 maker_calc.analyze_maker 로 네 방향(CH→템→DIV · DIV→템→CH ·
  CH→템→CH · DIV→템→DIV)을 자동 판별해 '콘크리트 벽 앞' 정수 조합과 '현재 1위 제치기'
  최소 정수 주문을 예산별로 계산한다(예산은 매수 화폐별 D·카·엑 프리셋 자동 선택).
  '템 ← 화폐' 역방향 창도 라벨로 자동 판별하고, 품목 불일치·기축 화폐 미검출 캡처는
  방향 확인 필요로 막는다.
  버튼줄([낚시][공유][↻][⚙] · 편집 모드 배지)은 창 맨 밑 하단 상시 바에 고정.
  [공유] 버튼: 현재 분석 1줄을 captures.jsonl 에 JSONL 로 추가하고 백그라운드로 커밋·푸시.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import threading
import time

import maker_calc
import orderbook_inbox
import waystone_grader
from maker_calc import maker_capture_currency, maker_capture_orientation, maker_item_name
from engine import (
    CHAOS_NAME, DIVINE_NAME, EXALTED_NAME, SUPPORTED_CURRENCIES, CaptureMeta, EngineConfig, Row,
    canonical_currency, currency_unit, evaluate,
)
from ocr_bridge import capture_dual_once, capture_once, fetch_currency_rates, latest_digest_hour

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")
CAPTURE_PATH = os.path.join(BASE_DIR, "last_capture.png")
CAPTURES_PATH = os.path.join(BASE_DIR, "captures.jsonl")
CAPTURES_REL_PATH = "poe2/tools/divcheck/v3/captures.jsonl"
# v3 → divcheck → tools → poe2 → pickle-office (리포 루트)
REPO_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "..", "..", ".."))
SHARE_COMMIT_MSG = "captures: divcheck maker snapshot"

# ---- 왼쪽 세로형 · 큰 글씨 UI 레이아웃 상수 ----
# 화폐 교환 창 왼쪽 테두리는 화면 폭의 ~14.16% → 그보다 좁은 13.8%를 왼쪽 세로 기본 폭으로 잡아
# 1920×1080 ≈ 265px · 2560×1440 ≈ 353px — 창을 1픽셀도 가리지 않는다.
UI_LAYOUT = "sidebar-big-v2"
LEGACY_DEFAULT_WINDOW_W = 450     # 옛 기본 폭 — 이 값 그대로인 설정은 새 비율 기본 폭으로 1회 이전
DEFAULT_WIDTH_RATIO = 0.138
MIN_WINDOW_W, MAX_WINDOW_W = 250, 400
DEFAULT_WIDTH_FALLBACK = 340      # 화면 폭을 모를 때
MAX_HEIGHT_RATIO = 0.72           # 생명력 구슬(화면 높이 ~75% 아래) 위까지만 — 넘치면 마우스 휠 스크롤
MIN_MAX_HEIGHT = 320

INBOX_HOTKEY_LAYOUT = "alt123"   # 호가창 인박스 기본 키 세대 (Alt+1/Alt+2/Alt+3 · 구버전 F4/F5/F9 1회 이전 표시)

DEFAULT_SETTINGS = {
    "hotkey": "f2",          # 매수 고정 — 누를 때마다 새 매수로 저장 (2회 토글 아님)
    "sell_hotkey": "f3",     # 매도 비교 — 저장된 매수는 그대로, 매도만 새로 캡처해 즉시 계산
    "toggle_hotkey": "f6",
    "edit_hotkey": "f8",
    "reset_hotkey": "f7",
    "exit_hotkey": "f10",
    "inbox_add_hotkey": "alt+1",     # 호가창 큐에 담기 ([담기]) — Alt+1 (MOD_ALT + VK_1 0x31)
    "inbox_upload_hotkey": "alt+2",  # 호가창 묶음 올리기 ([올리기] → orderbook-inbox 브랜치) — Alt+2 (VK_2 0x32)
    "inbox_clear_hotkey": "alt+3",   # 호가창 큐 비우기 ([비우기]) — Alt+3 (VK_3 0x33)
    "waystone_hotkey": "alt+4",      # 경로석 0.1초 가치 판독 (자동 Ctrl+C 1회 → 클립보드 1회 읽기) — Alt+4 (VK_4 0x34)
    "inbox_hotkey_layout": INBOX_HOTKEY_LAYOUT,  # 인박스 키 기본값 세대 (구버전 F4/F5/F9 → Alt+1/2/3 1회 이전용)
    "auto_hide_sec": 60,
    "only_show_in_poe2": True,  # PoE2 창(또는 오버레이 자신)이 포그라운드일 때만 표시 — 다른 창(Alt+Tab)에선 자동 숨김
    "opacity": 0.94,
    "font_family": "Malgun Gothic",
    "font_size": 10,
    "window_x": 0,          # 왼쪽 세로 도킹(화면 왼쪽 가장자리)
    "window_y": 0,
    "window_w": 0,          # 0 = 화면 폭 비율(13.8%) 자동 — main()에서 해석
    "ui_layout": UI_LAYOUT,  # 레이아웃 세대 표시 (구버전 settings.json 1회 이전 판정용)
    "save_last_capture": False,
    "stock_unit_mode": "tom_v201",
    "trade_gold_per_cycle": 0,
    "stale_after_sec": 60.0,
    "rate_ex_per_div": None,   # 1디=엑 수동값(직접 지정할 때만 override). None이면 자동 환율(3쌍) 사용, 실패 시 경고 표시
    "rate_chaos_per_div": None,  # 1디=카 수동값(직접 지정할 때만 override). None이면 자동 환율 사용
    "maker_budgets": [5, 10, 20],  # [낚시] 매수 화폐=신성한 오브일 때 추천 예산(디바인, 쉼표 목록)
    "maker_budgets_ch": [100, 200, 400],  # [낚시] 매수 화폐=카오스 오브일 때 추천 예산(카오스)
    "maker_budgets_ex": [1000, 2000, 5000],  # [낚시] 매수 화폐=엑잘티드 오브일 때 추천 예산(엑잘티드)
}

# 단축키 설정 키 목록 (모두 서로 다른 키여야 한다 — 충돌 시 뒤쪽 키를 빈 펑션키로 자동 이동)
HOTKEY_KEYS = (
    "hotkey", "sell_hotkey", "toggle_hotkey", "edit_hotkey", "reset_hotkey", "exit_hotkey",
    "inbox_add_hotkey", "inbox_upload_hotkey", "inbox_clear_hotkey", "waystone_hotkey",
)
INBOX_HOTKEY_KEYS = ("inbox_add_hotkey", "inbox_upload_hotkey", "inbox_clear_hotkey")
WAYSTONE_DEFAULT_KEY = "alt+4"
WAYSTONE_FALLBACK_KEYS = ("alt+4", "alt+5", "alt+6", "alt+7", "alt+8", "alt+9", "alt+0", "f11", "f12")
INBOX_LEGACY_DEFAULTS = {             # 구버전 기본값 — 이 값 그대로인 설정만 새 기본값 Alt+1/2/3 으로 이전한다
    "inbox_add_hotkey": "f4",
    "inbox_upload_hotkey": "f5",
    "inbox_clear_hotkey": "f9",
}
INBOX_FREE_FUNCTION_KEYS = ("f4", "f5", "f9", "f11", "f12")


def normalize_hotkey(hotkey) -> str:
    """' Alt + 1 ' 같은 단축키 설정 문자열 → 'alt+1' (소문자 · '+' 주변 공백 제거).

    Win32 RegisterHotKey(parse_win_hotkey) · 비Windows keyboard fallback · 설정창 검증이
    모두 같은 소문자 형태를 쓰도록 통일한다.
    """
    return re.sub(r"\s*\+\s*", "+", str(hotkey or "").strip().lower())


def _ensure_unique_waystone_hotkey(settings: dict) -> dict:
    """경로석 판독 키(기본 Alt+4)가 다른 단축키와 겹치면 빈 인접 키로 자동 이동.

    기존 사용자 키는 절대 건드리지 않고 경로석 키만 Alt+4→Alt+5→…→F11/F12 순으로 옮긴다.
    """
    other = {normalize_hotkey(settings.get(k)) for k in HOTKEY_KEYS if k != "waystone_hotkey"}
    v = normalize_hotkey(settings.get("waystone_hotkey"))
    if v and v not in other:
        settings["waystone_hotkey"] = v
        return settings
    for cand in WAYSTONE_FALLBACK_KEYS:
        if cand not in other:
            settings["waystone_hotkey"] = cand
            break
    return settings


def _ensure_unique_inbox_hotkeys(settings: dict) -> dict:
    """기존 사용자 단축키(매수·매도 등)와 호가창 인박스 키가 겹치지 않게 자동 이동.

    사용자가 직접 바꾼 기존 키는 절대 건드리지 않고, 겹치는 인박스 키(기본 Alt+1/Alt+2/Alt+3 포함)만
    빈 펑션키(f4→f5→f9→f11→f12)로 옮긴다.
    """
    used = {normalize_hotkey(settings.get(k)) for k in HOTKEY_KEYS if k not in INBOX_HOTKEY_KEYS}
    for k in INBOX_HOTKEY_KEYS:
        v = normalize_hotkey(settings.get(k))
        if not v or v in used:
            for cand in INBOX_FREE_FUNCTION_KEYS:
                if cand not in used:
                    v = cand
                    break
        settings[k] = v
        used.add(v)
    return settings


def default_window_width(screen_w) -> int:
    """화면 폭 비율(13.8%) 기본 창 폭 — 1080p≈265px · 1440p≈353px (250~400 클램프)."""
    try:
        w = int(round(float(screen_w) * DEFAULT_WIDTH_RATIO))
    except (TypeError, ValueError):
        return DEFAULT_WIDTH_FALLBACK
    return max(MIN_WINDOW_W, min(MAX_WINDOW_W, w))


def max_panel_height(screen_h) -> int:
    """오버레이 최대 높이 — 생명력 구슬·화면 밖 침범 방지(화면 높이의 72%)."""
    try:
        h = int(round(float(screen_h) * MAX_HEIGHT_RATIO))
    except (TypeError, ValueError):
        h = 777
    return max(MIN_MAX_HEIGHT, h)


def font_sizes(base=10) -> dict:
    """기본 글자 크기(base pt)에서 읽기 편한 단계별 pt 크기 — 눈 피로 최소화용 큰 글씨."""
    try:
        b = max(8, int(base))
    except (TypeError, ValueError):
        b = 10
    return {
        "title": b + 5,      # 판정 헤더 (GO · 6바퀴) — 가장 크고 굵게
        "profit": b + 2,     # 핵심 수익 요약
        "action": b + 3,     # 매수·매도·환율 액션 박스
        "gold": b + 2,       # 골드 강조 박스 첫 줄
        "gold_sub": b + 1,   # 골드 강조 박스 보조 줄
        "body": b + 1,       # 상세 줄 (품목명·회차별)
        "small": b,          # 보조 정보 (버튼·시세·경과)
        "button": b + 1,     # 하단 버튼
    }

LEVEL_COLORS = {
    "ok": "#22c55e",
    "go": "#22c55e",
    "warn": "#eab308",
    "pass": "#ef4444",
    "blocked": "#ef4444",
    "stale": "#64748b",
    "idle": "#64748b",
}

# 환율 다이제스트: 매시 정각에 새 시간대가 열리므로 30초마다 시간대 변경을 확인해 자동 재조회한다.
RATE_REFRESH_POLL_MS = 30_000
RATE_RETRY_SEC = 120.0      # 조회 실패 시 같은 시간대 재시도 간격


def rate_refresh_due(rate_hour, tried_hour, tried_at, now: float, target: int) -> bool:
    """환율 재조회가 필요한지: 새 시간대면 즉시, 실패분은 RATE_RETRY_SEC 뒤 재시도."""
    if rate_hour == target:
        return False
    if tried_hour != target:
        return True
    try:
        last = float(tried_at or 0.0)
    except (TypeError, ValueError):
        last = 0.0
    return (now - last) >= RATE_RETRY_SEC


# ---- PoE2 포커스 자동 숨김 · 자동 숨김 타이머 (Tk 없는 순수 로직) ----
POE2_TITLE_MARKERS = ("path of exile 2", "path of exile ii", "패스 오브 엑자일 2")
BROWSER_TITLE_HINTS = ("chrome", "edge", "firefox", "whale", "웨일", "safari", "opera")
OVERLAY_WINDOW_TITLES = ("환차익 오버레이 v3", "환차익 오버레이 v3 설정")
FOCUS_POLL_MS = 250   # 포커스·자동 숨김 마감 폴링 주기(ms)


def is_poe2_foreground_title(title: str) -> bool:
    """포그라운드 창 제목이 PoE2 본창인지 — 대소문자 무시 부분 일치. 빈 문자열·다른 프로그램은 False.

    브라우저 탭 제목에 'Path of Exile 2'가 우연히 들어 있어도(위키 등) 브라우저 힌트가 있으면 False.
    """
    if not title or not isinstance(title, str):
        return False
    t = title.strip().lower()
    if not t:
        return False
    if any(h in t for h in BROWSER_TITLE_HINTS):
        return False
    return any(m in t for m in POE2_TITLE_MARKERS)


def is_overlay_own_title(title: str) -> bool:
    """오버레이 본체·⚙ 설정창 제목인지."""
    if not title or not isinstance(title, str):
        return False
    t = title.strip()
    return any(w in t for w in OVERLAY_WINDOW_TITLES)


def is_allowed_overlay_foreground(title: str, *, foreground_pid=None, own_pid=None) -> bool:
    """포그라운드가 오버레이를 보여도 되는 창인지: 오버레이 자신(PID 일치) · PoE2 본창 · 오버레이 제목."""
    if own_pid is not None and foreground_pid is not None:
        try:
            if int(foreground_pid) == int(own_pid):
                return True
        except (TypeError, ValueError):
            pass
    return is_poe2_foreground_title(title) or is_overlay_own_title(title)


def should_show_overlay(*, only_show_in_poe2: bool = True, focus_allowed: bool = True,
                        edit: bool = False, user_hidden: bool = False,
                        auto_hidden_by_time: bool = False, auto_hide_sec: float = 0.0,
                        hide_deadline: float | None = None, now: float = 0.0) -> bool:
    """지금 오버레이를 보여야 하는지 판정하는 순수 함수 (Tk 없음).

    우선순위: ① F8 편집 모드 = 항상 표시 ② 사용자 수동 숨김(F1/F6) = 표시 안 함
    ③ 시간 만료 숨김 = 표시 안 함(F1으로 다시 열 때 해제·타이머 리셋) ④ only_show_in_poe2인데
    포그라운드가 PoE2·오버레이 자신이 아니면 표시 안 함 ⑤ hide_deadline 경과 = 표시 안 함.
    """
    if edit:
        return True
    if user_hidden or auto_hidden_by_time:
        return False
    if only_show_in_poe2 and not focus_allowed:
        return False
    try:
        ad = float(auto_hide_sec or 0.0)
    except (TypeError, ValueError):
        ad = 0.0
    if ad > 0 and hide_deadline is not None and now >= float(hide_deadline):
        return False
    return True


def windows_foreground_info():
    """Windows 포그라운드 창 (hwnd, 제목, PID). 비-Windows·실패 시 None."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.GetForegroundWindow.restype = wintypes.HWND
        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.restype = ctypes.c_int
        user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetWindowTextW.restype = ctypes.c_int
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return None
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(max(1, int(n or 0)) + 2)
        user32.GetWindowTextW(hwnd, buf, len(buf))
        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return int(hwnd), buf.value, int(pid.value)
    except Exception:
        return None


class OverlayVisibility:
    """포커스(PoE2 전용 표시) · F1/F6 수동 토글 · 자동 숨김 타이머를 관리하는 Tk 없는 순수 상태 머신.

    숨김 사유를 세 가지로 분리한다:
      · user_hidden         — 사용자가 F1/F6으로 직접 숨김 (PoE2로 돌아와도 저절로 안 뜸)
      · auto_hidden_by_time — auto_hide_sec 만료로 숨김 (F1으로 다시 열면 타이머를 현재+auto_hide_sec로 리셋)
      · auto_hidden_by_focus — Alt+Tab 등 다른 창으로 이동해 숨김 (PoE2 복귀 시 자동 복귀)
    """

    def __init__(self, only_show_in_poe2: bool = True, auto_hide_sec: float = 60.0):
        self.only_show_in_poe2 = bool(only_show_in_poe2)
        try:
            self.auto_hide_sec = float(auto_hide_sec or 0.0)
        except (TypeError, ValueError):
            self.auto_hide_sec = 0.0
        self.user_hidden = False
        self.auto_hidden_by_time = False
        self.auto_hidden_by_focus = False
        self.hide_deadline: float | None = None
        self.shown = True

    def configure(self, *, only_show_in_poe2: bool, auto_hide_sec: float, now: float) -> None:
        """설정 변경 반영 — 자동 숨김 시간이 바뀌면 마감을 새로 계산한다."""
        self.only_show_in_poe2 = bool(only_show_in_poe2)
        try:
            self.auto_hide_sec = float(auto_hide_sec or 0.0)
        except (TypeError, ValueError):
            self.auto_hide_sec = 0.0
        if self.auto_hide_sec <= 0:
            self.auto_hidden_by_time = False
            self.hide_deadline = None
        elif not self.user_hidden and not self.auto_hidden_by_time:
            self.hide_deadline = now + self.auto_hide_sec

    def reset_timer(self, now: float) -> None:
        """자동 숨김 마감을 지금 + auto_hide_sec로 완전히 새로 시작 (0이면 끔)."""
        self.hide_deadline = (now + self.auto_hide_sec) if self.auto_hide_sec > 0 else None

    def touch(self, now: float) -> None:
        """새 캡처: 시간 만료·포커스 숨김을 해제하고 타이머를 새로 시작 (수동 숨김은 존중)."""
        if self.user_hidden:
            return
        self.auto_hidden_by_time = False
        self.auto_hidden_by_focus = False
        self.reset_timer(now)

    def on_toggle(self, now: float, *, focus_allowed: bool, edit: bool = False) -> bool:
        """F1/F6 토글. 표시 중이면 수동 숨김, 숨김 상태면 다시 표시하며 타이머를 새로 리셋."""
        if self.shown:
            self.user_hidden = True
            self.auto_hidden_by_focus = False
            return self.evaluate(now, focus_allowed, edit=edit)
        # 숨겨진 상태에서 다시 열기 — PoE2 밖에서 눌렀으면(only_show_in_poe2) 숨김 유지
        if self.only_show_in_poe2 and not (focus_allowed or edit):
            return self.evaluate(now, focus_allowed, edit=edit)
        self.user_hidden = False
        self.auto_hidden_by_time = False
        self.auto_hidden_by_focus = False
        self.reset_timer(now)   # ← 예전처럼 옛 captured_at 기준으로 1초 뒤 꺼지지 않게
        return self.evaluate(now, focus_allowed, edit=edit)

    def set_edit(self, editing: bool, now: float, *, focus_allowed: bool = True) -> bool:
        """F8 편집 모드 전환 — 편집 중엔 포커스·시간으로 숨지 않고, 나가면 타이머를 새로 시작."""
        if editing:
            self.user_hidden = False
            self.auto_hidden_by_time = False
            self.auto_hidden_by_focus = False
            self.hide_deadline = None
            return self.evaluate(now, focus_allowed, edit=True)
        return self.evaluate(now, focus_allowed, edit=False)

    def evaluate(self, now: float, focus_allowed: bool, *, edit: bool = False) -> bool:
        """현재 시각·포그라운드 상태를 반영해 플래그를 갱신하고 표시 여부(shown)를 돌려준다."""
        focus_ok = bool(edit or focus_allowed or not self.only_show_in_poe2)
        if edit:
            # 편집 중엔 시간 숨김을 멈춘다(마감이 남아 있으면 계속 뒤로 미룸)
            self.auto_hidden_by_focus = False
            if self.hide_deadline is not None:
                self.hide_deadline = (now + self.auto_hide_sec) if self.auto_hide_sec > 0 else None
        elif not focus_ok:
            if not self.user_hidden and not self.auto_hidden_by_time:
                self.auto_hidden_by_focus = True
        else:
            self.auto_hidden_by_focus = False

        if (not edit and self.auto_hide_sec > 0 and self.hide_deadline is not None
                and not self.user_hidden and not self.auto_hidden_by_time
                and now >= self.hide_deadline):
            self.auto_hidden_by_time = True

        if (not edit and not self.user_hidden and not self.auto_hidden_by_time
                and self.auto_hide_sec > 0 and self.hide_deadline is None):
            self.hide_deadline = now + self.auto_hide_sec

        self.shown = should_show_overlay(
            only_show_in_poe2=self.only_show_in_poe2, focus_allowed=focus_allowed,
            edit=edit, user_hidden=self.user_hidden,
            auto_hidden_by_time=self.auto_hidden_by_time,
            auto_hide_sec=self.auto_hide_sec, hide_deadline=self.hide_deadline, now=now,
        )
        return self.shown


def load_settings(path: str = SETTINGS_PATH) -> dict:
    s = dict(DEFAULT_SETTINGS)
    saved: dict = {}
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                saved = loaded
        except Exception:
            saved = {}
    if saved:
        # 구버전 settings.json(매도 비교 키 없음) 마이그레이션:
        # 매수 키가 옛 기본값 alt+1이면 새 기본 F2로 옮긴다 (직접 바꾼 매수 키는 그대로).
        # 매도 비교 키(sell_hotkey)는 DEFAULT_SETTINGS의 F3이 자동으로 채워진다.
        if "sell_hotkey" not in saved and normalize_hotkey(saved.get("hotkey")) == "alt+1":
            saved = dict(saved)
            saved["hotkey"] = DEFAULT_SETTINGS["hotkey"]
        s.update(saved)
        # 구버전 호가창 인박스 기본 키(F4/F5/F9)를 새 기본값(Alt+1/Alt+2/Alt+3)으로 1회 이전.
        # 예전 기본값 그대로인 키만 옮기고, 사용자가 직접 바꾼 키는 보존한다.
        if saved.get("inbox_hotkey_layout") != INBOX_HOTKEY_LAYOUT:
            for k in INBOX_HOTKEY_KEYS:
                if normalize_hotkey(s.get(k)) == INBOX_LEGACY_DEFAULTS[k]:
                    s[k] = DEFAULT_SETTINGS[k]
            s["inbox_hotkey_layout"] = INBOX_HOTKEY_LAYOUT
    if saved.get("ui_layout") != UI_LAYOUT:
        # 구버전 설정 → 왼쪽 세로형 · 큰 글씨 UI 기본값으로 1회 이전:
        #  · 옛 기본 폭(450) 그대로면 화면 폭 비율 기본 폭(0 = 자동)으로 옮긴다.
        #  · 사용자가 직접 바꿔 저장한 다른 폭은 그대로 존중한다.
        #  · 옛 기본 위치(20,20)에 그대로 있으면 왼쪽 가장자리(x=0)로 붙인다.
        try:
            old_w = int(saved.get("window_w", LEGACY_DEFAULT_WINDOW_W))
        except (TypeError, ValueError):
            old_w = LEGACY_DEFAULT_WINDOW_W
        if old_w <= 0 or old_w == LEGACY_DEFAULT_WINDOW_W:
            s["window_w"] = 0
        if saved.get("window_x") in (None, 20):
            s["window_x"] = 0
        s["ui_layout"] = UI_LAYOUT
    # 단축키 문자열은 소문자·'+' 주변 공백 제거 형태로 통일 (' Alt + 1 ' → 'alt+1')
    for k in HOTKEY_KEYS:
        s[k] = normalize_hotkey(s.get(k))
    # 새 호가창 인박스 단축키(Alt+1/Alt+2/Alt+3)가 구버전 settings.json 의 사용자 키와 겹치지 않게 정리
    s = _ensure_unique_inbox_hotkeys(s)
    # 경로석 판독 키(Alt+4)도 기존 사용자 키와 겹치면 빈 인접 키로 자동 이동
    s = _ensure_unique_waystone_hotkey(s)
    return s


def save_settings(settings: dict, path: str = SETTINGS_PATH) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def maybe_save_capture(png_bytes: bytes, settings: dict, path: str = CAPTURE_PATH) -> bool:
    if not settings.get("save_last_capture"):
        return False
    with open(path, "wb") as f:
        f.write(png_bytes)
    return True


def header_title_wraplength(window_w: int, fixed_w: int, pad_x: int = 20, min_w: int = 90) -> int:
    """헤더 제목 줄바꿈 폭 — 창 너비에서 고정폭(점·배지·버튼줄)을 뺀 남은 너비 (최소 min_w).

    제목이 아무리 길어도 하단 버튼줄([낚시]·[공유]·↻·⚙)이 밀리지 않도록, 제목을 남은 폭 안에서 줄바꿈한다.
    """
    return max(int(min_w), int(window_w) - int(pad_x) - int(fixed_w))


def parse_budgets(raw, default=(5, 10, 20)) -> list[int]:
    """'5,10,20' 또는 [5, 10, 20] → 양의 정수 예산 목록(정렬·중복 제거). 비면 default."""
    if isinstance(raw, str):
        parts = [p.strip() for p in raw.replace(" ", ",").replace("D", "").replace("d", "").split(",") if p.strip()]
    elif isinstance(raw, (list, tuple)):
        parts = list(raw)
    else:
        parts = []
    out: list[int] = []
    for p in parts:
        try:
            v = int(float(p))
        except (TypeError, ValueError):
            continue
        if v > 0 and v not in out:
            out.append(v)
    if not out:
        try:
            return sorted({int(float(d)) for d in (default or []) if int(float(d)) > 0})
        except (TypeError, ValueError):
            return [5, 10, 20]
    return sorted(out)


def append_capture_record(path: str, record: dict) -> int:
    """captures.jsonl 에 JSON 1줄을 추가한다. 실패 시 되돌릴 수 있도록 이전 파일 크기(바이트)를 돌려준다."""
    prev_size = os.path.getsize(path) if os.path.exists(path) else 0
    line = json.dumps(record, ensure_ascii=False, separators=(",", ":"))
    with open(path, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return prev_size


def rollback_capture_record(path: str, prev_size: int) -> None:
    """방금 추가한 1줄을 되돌린다 (커밋 전 실패 시 재시도가 중복을 만들지 않도록)."""
    try:
        if prev_size <= 0:
            if os.path.exists(path):
                os.remove(path)
        elif os.path.exists(path):
            with open(path, "r+b") as f:
                f.truncate(prev_size)
    except OSError:
        pass


def git_share_captures(repo_dir: str, rel_path: str = CAPTURES_REL_PATH,
                       run_fn=None, timeout: float = 60.0) -> tuple[bool, bool, str]:
    """captures.jsonl 만 커밋해 origin/main 에 올린다. (성공, 커밋됨, 메시지) 반환.

    실행 순서: git add <rel_path> → git commit -m "captures: divcheck maker snapshot"
              → git pull --rebase origin main → git push origin main
    Tk UI 가 멈추지 않도록 반드시 백그라운드 스레드에서 호출한다.
    """
    if run_fn is None:
        run_fn = subprocess.run

    def _run(args: list[str]):
        return run_fn(["git", "-C", repo_dir] + args, capture_output=True, text=True,
                      encoding="utf-8", errors="replace", timeout=timeout)

    def _txt(r) -> str:
        return ((getattr(r, "stderr", "") or "") + " " + (getattr(r, "stdout", "") or "")).strip()

    committed = False
    try:
        r = _run(["add", rel_path])
        if r.returncode != 0:
            return False, False, f"git add 실패: {_txt(r)[:120] or r.returncode}"
        r = _run(["commit", "-m", SHARE_COMMIT_MSG])
        out = _txt(r).lower()
        if r.returncode == 0:
            committed = True
        elif "nothing to commit" not in out and "nothing added to commit" not in out:
            return False, False, f"git commit 실패: {_txt(r)[:120] or r.returncode}"
        r = _run(["pull", "--rebase", "origin", "main"])
        if r.returncode != 0:
            # 반쯤 걸린 리베이스가 있으면 정리하고 실패를 알린다
            try:
                _run(["rebase", "--abort"])
            except Exception:
                pass
            return False, committed, f"git pull 실패: {_txt(r)[:140] or r.returncode}"
        r = _run(["push", "origin", "main"])
        if r.returncode != 0:
            return False, committed, f"git push 실패: {_txt(r)[:140] or r.returncode}"
        return True, committed, "커밋·푸시 완료"
    except Exception as err:
        return False, committed, f"{type(err).__name__}: {err}"


def validate_hotkey(hotkey: str) -> str | None:
    """단독 영문·숫자 키는 경고 · Win32 RegisterHotKey 로 해석 못 하는 형식은 거부한다."""
    h = normalize_hotkey(hotkey)
    if not h:
        return "단축키가 비어 있어요."
    if len(h) == 1 and h.isalnum():
        return "단독 글자 키는 게임 중 입력을 가로챌 수 있어요. 조합키를 권해요."
    if parse_win_hotkey(h) is None:
        return "해석할 수 없는 단축키예요. 예: alt+1 · alt+2 · alt+3 · alt+4 · ctrl+s · f2"
    return None


MOD_ALT, MOD_CONTROL, MOD_SHIFT = 0x0001, 0x0002, 0x0004
MOD_NOREPEAT = 0x4000


def parse_win_hotkey(hk: str) -> tuple[int, int] | None:
    """'f2' · 'ctrl+s' · 'alt+1' 같은 단축키 문자열 → (mods, vk) (Windows RegisterHotKey용).

    F1~F12 = VK_F1(0x70) + (n-1) → F2=0x71, F3=0x72.
    Alt+1/2/3/4 = MOD_ALT(0x0001) + VK_1/2/3/4(0x31/0x32/0x33/0x34). 해석 불가면 None.
    """
    parts = [p for p in normalize_hotkey(hk).split("+") if p]
    mods = MOD_NOREPEAT
    vk = None
    for p in parts:
        if p in ("ctrl", "control"):
            mods |= MOD_CONTROL
        elif p == "shift":
            mods |= MOD_SHIFT
        elif p == "alt":
            mods |= MOD_ALT
        elif len(p) == 1 and p.isalpha():
            vk = ord(p.upper())
        elif len(p) == 1 and p.isdigit():
            vk = ord(p)
        elif p.startswith("f") and p[1:].isdigit():
            fn = int(p[1:])
            if 1 <= fn <= 12:
                vk = 0x6F + fn  # VK_F1 = 0x70 (F3 = 0x72)
    return (mods, vk) if vk is not None else None


# ---- 경로석 자동 Ctrl+C 1회 + Alt 꾹 누른 채 연타 지원 (경로석 판독 전용) ----
# 흐름: 클립보드 시퀀스 기록 → Win32 SendInput 한 배치로 [눌린 Alt/Shift/Win 임시 key-up →
#       Ctrl+C 1회 → 물리적으로 아직 눌려 있으면 key-down 복구] → 시퀀스 번호 변경 대기(최대 ~0.26초)
#       → 클립보드 1회 읽기 → waystone_grader.analyze_clipboard.
# Alt 조합 단축키(alt+1·alt+4 …)는 기존 RegisterHotKey(WM_HOTKEY)에 더해 트리거 키 down 엣지
# 폴링(HotkeyEdgeWatcher)으로도 감지한다 — Alt 를 꾹 누른 채 숫자 키만 떼고 다시 눌러도 매번 1회씩
# 즉시 발동하고, 같은 물리 입력 1번은 HotkeyTriggerGate 로 두 번 발동하지 않는다.
# 상시 클립보드 폴링/감시 없음 — 핸들러가 실행되는 동안에만 클립보드 시퀀스를 짧게 확인한다.
WAYSTONE_CLIP_POLL_INTERVAL = 0.02  # 20ms 간격
WAYSTONE_CLIP_POLL_ATTEMPTS = 14    # 최대 14회 ≈ 0.26초
KEYEVENTF_KEYUP = 0x0002
VK_C = 0x43
VK_LCONTROL, VK_RCONTROL = 0xA2, 0xA3
VK_LMENU, VK_RMENU = 0xA4, 0xA5
VK_LSHIFT, VK_RSHIFT = 0xA0, 0xA1
VK_LWIN, VK_RWIN = 0x5B, 0x5C
VK_ALT_KEYS = (VK_LMENU, VK_RMENU)
VK_CTRL_KEYS = (VK_LCONTROL, VK_RCONTROL)
VK_SHIFT_KEYS = (VK_LSHIFT, VK_RSHIFT)
VK_WIN_KEYS = (VK_LWIN, VK_RWIN)
# Ctrl+C 의 의미를 바꾸는 수식어 (Ctrl+Alt+C = 상세 옵션 복사로 새는 것 방지) — Ctrl 자체는 그대로 둔다
VK_CTRL_C_BLOCKING_MODIFIERS = (VK_LMENU, VK_RMENU, VK_LSHIFT, VK_RSHIFT, VK_LWIN, VK_RWIN)

# Alt 조합 단축키 트리거 키 엣지 폴링 (Windows 전용)
HOTKEY_EDGE_POLL_INTERVAL = 0.012   # 12ms 간격으로 트리거 키·수식어의 물리 상태 확인
HOTKEY_EDGE_COOLDOWN = 0.04         # 같은 키 최소 재발동 간격(초) — 꾹 누름 반복 방지용 최소 디바운스
HOTKEY_TRIGGER_DEDUP_SEC = 0.06     # WM_HOTKEY 와 엣지 폴링이 같은 물리 입력 1번을 두 번 내지 않게


def _win_key_down(vk: int) -> bool:
    """GetAsyncKeyState — 그 키가 지금 물리적으로 눌려 있으면 True (비Windows·실패 False)."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        return bool(ctypes.windll.user32.GetAsyncKeyState(int(vk)) & 0x8000)
    except Exception:
        return False


def clipboard_sequence_number() -> int | None:
    """Windows GetClipboardSequenceNumber() — 클립보드 내용이 바뀔 때마다 증가. 비Windows/실패 None."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        return int(ctypes.windll.user32.GetClipboardSequenceNumber())
    except Exception:
        return None


def held_ctrl_c_blocking_modifiers(*, is_down=None) -> list[int]:
    """지금 물리적으로 눌려 있는 Ctrl+C 방해 수식어(Alt/Shift/Win L·R) VK 목록."""
    if is_down is None:
        is_down = _win_key_down
    held: list[int] = []
    for vk in VK_CTRL_C_BLOCKING_MODIFIERS:
        try:
            if is_down(vk):
                held.append(vk)
        except Exception:
            pass
    return held


def build_ctrl_c_events(held_modifiers=(), still_held=None) -> tuple[list[tuple[int, int]], list[int], list[int]]:
    """Ctrl+C 1회를 위한 (vk, flags) 키 이벤트 목록을 만든다.

    순서: [눌린 방해 수식어 key-up] → Ctrl down → C down → C up → Ctrl up
          → [still_held(vk) 가 True 인 수식어만 key-down 복구(누른 순서 역순)].
    still_held=None 이면 눌렸던 수식어를 모두 복구한다.
    반환: (events, released, restored).
    """
    released = [int(vk) for vk in held_modifiers]
    events: list[tuple[int, int]] = [(vk, KEYEVENTF_KEYUP) for vk in released]
    events.extend([
        (VK_LCONTROL, 0),
        (VK_C, 0),
        (VK_C, KEYEVENTF_KEYUP),
        (VK_LCONTROL, KEYEVENTF_KEYUP),
    ])
    if still_held is None:
        restored = list(released)
    else:
        restored = []
        for vk in released:
            try:
                if still_held(vk):
                    restored.append(vk)
            except Exception:
                restored.append(vk)
    for vk in reversed(restored):
        events.append((vk, 0))
    return events, released, restored


def wait_modifiers_released(*, is_down=None, max_wait: float = 0.15,
                            interval: float = 0.005,
                            now=time.monotonic, sleep=time.sleep,
                            vks=VK_CTRL_C_BLOCKING_MODIFIERS) -> bool:
    """(호환용) Alt/Shift/Win 수식어가 실제로 떼질 때까지 짧게 대기한다.

    이제 경로석 핸들러는 이 대기를 쓰지 않는다 — 발신부가 같은 SendInput 배치 안에서
    눌린 Alt 를 잠시 올렸다가 Ctrl+C 뒤 복구하므로 Alt 를 꾹 누른 채로도 즉시 발동한다.
    """
    if is_down is None:
        if os.name != "nt":
            return True
        is_down = _win_key_down
    deadline = now() + float(max_wait)
    while True:
        try:
            if not any(is_down(vk) for vk in vks):
                return True
        except Exception:
            return True
        remaining = deadline - now()
        if remaining <= 0:
            return False
        sleep(min(float(interval), remaining))


def send_ctrl_c_once(*, sender=None, is_windows: bool | None = None) -> bool:
    """Ctrl+C 키 이벤트를 딱 1회 전송한다 (Windows SendInput · 비Windows는 안전하게 False).

    물리 Alt 가 눌려 있어도 같은 SendInput 배치 안에서 Alt 를 잠시 key-up 했다가 Ctrl+C 뒤에
    다시 key-down 복구하므로 Ctrl+Alt+C(상세 옵션 복사)로 새지 않고, Alt 를 꾹 누른 상태도 유지된다.
    1회 호출 = Ctrl+C 1회 (Ctrl down → C down → C up → Ctrl up).
    """
    if sender is not None:
        return bool(sender())
    if is_windows is None:
        is_windows = os.name == "nt"
    if not is_windows:
        return False
    return _send_ctrl_c_win32()


def _send_ctrl_c_win32(*, is_down=None, emit=None) -> bool:
    """Win32 SendInput 으로 Ctrl+C 1회 전송. 구조체 크기는 Windows 헤더와 동일해야 한다.

    순서: [눌린 Alt/Shift/Win key-up] → Ctrl+C down/up → [아직 눌려 있으면 key-down 복구].
    is_down(vk)→bool · emit(events)→bool 은 테스트 주입구다(기본은 GetAsyncKeyState · SendInput).
    """
    if is_down is None:
        is_down = _win_key_down
    held = held_ctrl_c_blocking_modifiers(is_down=is_down)
    events, _released, _restored = build_ctrl_c_events(held, still_held=is_down)
    if emit is not None:
        try:
            return bool(emit(events))
        except Exception:
            return False
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        ULONG_PTR = ctypes.c_size_t

        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [
                ("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", ULONG_PTR),
            ]

        class MOUSEINPUT(ctypes.Structure):
            _fields_ = [
                ("dx", wintypes.LONG), ("dy", wintypes.LONG),
                ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR),
            ]

        class HARDWAREINPUT(ctypes.Structure):
            _fields_ = [
                ("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD),
                ("wParamH", wintypes.WORD),
            ]

        class _INPUTUNION(ctypes.Union):
            _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]

        class INPUT(ctypes.Structure):
            _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]

        INPUT_KEYBOARD = 1

        def _vsc(vk: int) -> int:
            try:
                return int(user32.MapVirtualKeyW(int(vk), 0)) & 0xFF
            except Exception:
                return 0

        # events: [(vk, flags), ...] — build_ctrl_c_events 가 만든 순서 그대로 한 배치로 보낸다
        # (Alt key-up → Ctrl+C → 아직 눌려 있으면 Alt key-down 복구)
        arr = (INPUT * len(events))()
        for i, (vk, flags) in enumerate(events):
            arr[i].type = INPUT_KEYBOARD
            arr[i].u.ki = KEYBDINPUT(vk, _vsc(vk), flags, 0, 0)
        sent = user32.SendInput(len(events), ctypes.byref(arr), ctypes.sizeof(INPUT))
        return int(sent) == len(events)
    except Exception:
        return False


def wait_for_clipboard_change(before, *, seq_getter=None,
                              interval: float = WAYSTONE_CLIP_POLL_INTERVAL,
                              attempts: int = WAYSTONE_CLIP_POLL_ATTEMPTS,
                              now=time.monotonic, sleep=time.sleep) -> dict:
    """Ctrl+C 1회 후 클립보드 시퀀스 번호가 바뀔 때까지 짧게 확인한다 (최대 attempts회 · 검사 사이 interval초).

    before/seq가 None(비Windows·조회 실패)이면 감지 불가 → 변경 없음으로 즉시 반환
    (호출부가 현재 클립보드 그대로 폴백 판독).
    """
    started = now()
    if before is None or seq_getter is None:
        return {"changed": False, "seq": before, "polls": 0, "elapsed": 0.0}
    seq = before
    polls = 0
    total = max(1, int(attempts))
    for i in range(total):
        polls += 1
        try:
            cur = seq_getter()
        except Exception:
            cur = None
        if cur is not None:
            seq = cur
            if cur != before:
                return {"changed": True, "seq": cur, "polls": polls, "elapsed": now() - started}
        if i < total - 1:
            sleep(float(interval))
    return {"changed": False, "seq": seq, "polls": polls, "elapsed": now() - started}


def capture_clipboard_via_ctrl_c(read_clipboard, *, seq_getter=None,
                                 send_ctrl_c=None, now=time.monotonic, sleep=time.sleep) -> dict:
    """경로석 단축키 1회 동작 — 시퀀스 기록 → Ctrl+C 1회 → 시퀀스 변경 대기 → 클립보드 1회 읽기.

    Alt 를 꾹 누른 채 단축키를 눌러도 0.15초를 기다리지 않고 곧바로 Ctrl+C 를 보낸다 —
    발신부(send_ctrl_c_once)가 눌려 있는 Alt/Shift/Win 을 같은 SendInput 배치 안에서 잠시
    key-up 했다가 Ctrl+C 뒤 복구하므로 Ctrl+Alt+C(상세 옵션 복사)로 새지 않는다.

    read_clipboard: 텍스트를 돌려주는 0인자 콜러블(Tk 클립보드 읽기 등 · 예외 나면 빈 문자열).
    send_ctrl_c() -> bool.
    반환: text·sent·changed·seq_before·seq_after·polls·elapsed.
    """
    started = now()
    seq_getter = seq_getter or clipboard_sequence_number
    try:
        seq_before = seq_getter()
    except Exception:
        seq_before = None

    if send_ctrl_c is None:
        send_ctrl_c = send_ctrl_c_once

    try:
        sent = bool(send_ctrl_c())
    except Exception:
        sent = False

    changed, seq_after, polls = False, seq_before, 0
    if sent:
        poll = wait_for_clipboard_change(seq_before, seq_getter=seq_getter, now=now, sleep=sleep)
        changed, seq_after, polls = poll["changed"], poll["seq"], poll["polls"]

    try:
        text = read_clipboard()
    except Exception:
        text = ""
    if text is None:
        text = ""
    return {
        "text": str(text), "sent": sent, "changed": changed,
        "seq_before": seq_before, "seq_after": seq_after, "polls": polls,
        "elapsed": now() - started,
    }


def hotkey_uses_edge_poll(hk: str) -> bool:
    """Windows 에서 RegisterHotKey 와 함께 트리거 키 down 엣지 폴링을 쓸 단축키인가.

    Alt/Ctrl/Shift 조합(alt+1·alt+4 …)은 수식어를 꾹 누른 채 트리거 키만 떼고 다시 눌러도 매번
    즉시 발동해야 하므로 물리 키 상태(GetAsyncKeyState)의 down 엣지로도 감지한다.
    수식어 없는 펑션키(f2·f6·f10 등)는 기존 RegisterHotKey 만 쓴다.
    """
    parsed = parse_win_hotkey(hk)
    if not parsed:
        return False
    mods, _vk = parsed
    return bool(mods & (MOD_ALT | MOD_CONTROL | MOD_SHIFT))


class HotkeyTriggerGate:
    """같은 물리 입력 1번(WM_HOTKEY · 엣지 폴링)이 두 번 발동하지 않게 하는 최소 디바운스 게이트."""

    def __init__(self, dedup_sec: float = HOTKEY_TRIGGER_DEDUP_SEC, now=time.monotonic):
        self._dedup = float(dedup_sec)
        self._now = now
        self._last: dict[str, float] = {}
        self._lock = threading.Lock()

    def accept(self, key: str) -> bool:
        """직전에 발동한 지 dedup_sec 안이면 False(무시), 아니면 기록하고 True."""
        with self._lock:
            t = self._now()
            last = self._last.get(key)
            if last is not None and (t - last) < self._dedup:
                return False
            self._last[key] = t
            return True


class HotkeyEdgeWatcher:
    """물리 키 상태(GetAsyncKeyState)의 '트리거 키 down 엣지'로 단축키를 감지한다.

    - 트리거 키가 눌리는 순간(prev_down False → down True)에 핫키의 수식어가 모두 눌려 있고
      핫키에 없는 수식어(Ctrl/Shift/Win)가 눌려 있지 않으면 1회 발동한다.
    - Alt 를 꾹 누른 채 트리거 키만 떼었다가(down → up → down) 다시 누르면 매번 즉시 발동한다.
    - 트리거 키를 꾹 누르고 있어도(키 반복) 다시 발동하지 않는다 — 떼었다가 눌러야 다음 발동.
    - 수식어(Alt)가 떼져 있으면 발동하지 않는다.
    - 같은 키의 재발동은 최소 cooldown(디바운스) 안에서만 무시한다.
    """

    def __init__(self, bindings, *, is_down=None, cooldown: float = HOTKEY_EDGE_COOLDOWN,
                 now=time.monotonic):
        # bindings: [(hotkey_str, callback), ...]
        self._items: list[dict] = []
        for hk_str, cb in bindings:
            parsed = parse_win_hotkey(hk_str)
            if not parsed:
                continue
            mods, vk = parsed
            self._items.append({
                "hotkey": normalize_hotkey(hk_str), "mods": mods & ~MOD_NOREPEAT,
                "vk": vk, "cb": cb, "prev_down": False, "last_fire": None,
            })
        self._is_down = is_down if is_down is not None else _win_key_down
        self._cooldown = float(cooldown)
        self._now = now

    @staticmethod
    def _modifiers_match(down, mods: int) -> bool:
        alt_down = any(down(vk) for vk in VK_ALT_KEYS)
        ctrl_down = any(down(vk) for vk in VK_CTRL_KEYS)
        shift_down = any(down(vk) for vk in VK_SHIFT_KEYS)
        win_down = any(down(vk) for vk in VK_WIN_KEYS)
        return (alt_down == bool(mods & MOD_ALT)
                and ctrl_down == bool(mods & MOD_CONTROL)
                and shift_down == bool(mods & MOD_SHIFT)
                and not win_down)

    def poll_once(self) -> list:
        """키 상태를 한 번 읽어 이번 틱에 발동할 콜백 목록을 돌려준다."""
        fired = []
        cache: dict[int, bool] = {}

        def down(vk: int) -> bool:
            if vk not in cache:
                try:
                    cache[vk] = bool(self._is_down(vk))
                except Exception:
                    cache[vk] = False
            return cache[vk]

        t = self._now()
        for it in self._items:
            trig = down(it["vk"])
            prev = it["prev_down"]
            it["prev_down"] = trig
            if not trig or prev:
                continue                      # 떼져 있거나 꾹 누른 상태(키 반복) — 발동 안 함
            if not self._modifiers_match(down, it["mods"]):
                continue
            if it["last_fire"] is not None and (t - it["last_fire"]) < self._cooldown:
                continue                      # 최소 디바운스
            it["last_fire"] = t
            fired.append(it["cb"])
        return fired


def _pos_number(v) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f > 0 else None


def _fmt_amount(v) -> str:
    """화폐 금액 표시: 큰 값은 정수, 1 미만(디바인 단위 등)은 소수 자리까지 보존."""
    if v is None:
        return "—"
    x = float(v)
    a = abs(x)
    if a >= 100:
        s = f"{x:,.0f}"
    elif a >= 1:
        s = f"{x:.2f}"
    elif a >= 0.01:
        s = f"{x:.3f}"
    else:
        s = f"{x:.4f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s or "0"


def _fmt_signed(v) -> str:
    if v is None:
        return "—"
    return ("+" if float(v) >= 0 else "-") + _fmt_amount(abs(float(v)))


def _fmt_qty(v) -> str:
    """수량 표시: 정수면 그대로, 소수면 불필요한 0을 걷어낸다."""
    x = float(v)
    if x.is_integer():
        return f"{int(x):,}"
    return f"{x:,.4f}".rstrip("0").rstrip(".")


def _sell_ratio_text(req: float, items: float, unit_b: str) -> str:
    """매도 체결 비율을 말로: '1디당 11개' / '1개당 18엑' / '2개당 3카'."""
    if float(items) == 1:
        return f"1개당 {_fmt_amount(req)}{unit_b}"
    if float(req) == 1:
        return f"1{unit_b}당 {_fmt_qty(items)}개"
    return f"{_fmt_qty(items)}개당 {_fmt_amount(req)}{unit_b}"


def _format_rate_compare(result: dict | None) -> str | None:
    """교차 환전(A→X→B)일 때 시장 환율 vs 이번 실질 환율 한 줄 요약."""
    if not result or result.get("round_trip"):
        return None
    rate = result.get("rate_req_in_hold")
    best = result.get("best")
    if not rate or rate <= 0 or not best:
        return None
    bu = result.get("unit") or ""
    su = result.get("sell_unit") or ""
    if not bu or not su or bu == su:
        return None
    cycles = result.get("cycles") or []

    def _eff_vals(cost_a: float, rev_a: float) -> tuple[float, str, float, str] | None:
        if cost_a <= 0 or rev_a <= 0:
            return None
        rev_b = rev_a / rate
        if rev_b <= 0:
            return None
        if bu == "디":
            mkt = 1.0 / rate
            eff = rev_b / cost_a
            fmt = (lambda v: f"{v:,.0f}") if su == "엑" else (lambda v: f"{v:.2f}")
            return mkt, fmt(mkt), eff, fmt(eff)
        mkt = rate
        eff = cost_a / rev_b
        fmt = (lambda v: f"{v:,.0f}") if bu == "엑" else (lambda v: f"{v:.2f}")
        return mkt, fmt(mkt), eff, fmt(eff)

    tot = _eff_vals(best.get("cum_cost_ex") or 0, best.get("cum_rev_ex") or 0)
    if tot is None:
        return None
    mkt_v, mkt_s, tot_v, tot_s = tot
    unit_disp = su if bu == "디" else bu
    # 좌우 폭이 좁은 세로형(1080p에서 265px · 줄바꿈 폭 225px)에서도 12pt 굵은 글씨가
    # 한 줄에 들어가게 짧게 나눈다:
    #   환율 시장 16.66 → 1회 17.60카
    #   총 6회 17.45카 (+0.79카)
    prefix = (f"환율 시장 {mkt_s}" if bu == "디" or su == "디"
              else f"환율(1{su}) 시장 {mkt_s}{unit_disp}")
    diff = tot_v - mkt_v
    diff_s = f"{diff:+,.0f}{unit_disp}" if unit_disp == "엑" else f"{diff:+.2f}{unit_disp}"
    if best.get("cycle", 1) > 1 and cycles:
        c0 = cycles[0]
        c0_cost = c0.get("step_cost_ex") or 0
        c0_rev = c0_cost + (c0.get("step_profit_ex") or 0)
        one = _eff_vals(c0_cost, c0_rev)
        if one is not None:
            _, _, _one_v, one_s = one
            return (f"{prefix} → 1회 {one_s}{unit_disp}\n"
                    f"총 {best['cycle']}회 {tot_s}{unit_disp} ({diff_s})")
    return f"{prefix} → {tot_s}{unit_disp}\n({diff_s})"


def format_gold_text(result: dict | None) -> str:
    """상세줄 꼬리 골드 문구 (순수 함수 — Tkinter 없이 테스트 가능).

    - gold_fees.json 연동(gold_mode='fees'): `환전 골드 205,700 · 1만골드당 +0.18D (+3.1카)`
      (1만골드당 D = 10000 / 1D수익당 골드 · 카오스 괄호는 1D=카 환율이 있을 때만)
    - 기존 폴백: `골드 24,760 (1디≈5.7만)` (투입 엑잘×120 근사) / `골드 0 (환전 0)`
    - 미추정: `환전 골드 — (미추정)` (표에 없는 품목·화폐 — 지어내지 않음)
    """
    if not isinstance(result, dict):
        return "환전 골드 — (미추정)"
    gold = result.get("gold")
    gpd = result.get("gold_per_div")
    if gold is None:
        return "환전 골드 — (미추정)"
    if result.get("gold_mode") == "fees":
        txt = f"환전 골드 {gold:,.0f}"
        p10k = result.get("profit_per_10k_gold")
        if p10k is not None:
            txt += f" · 1만골드당 {p10k:+.2f}D"
            p10k_ch = result.get("profit_per_10k_gold_chaos")
            if p10k_ch is not None:
                txt += f" ({p10k_ch:+.1f}카)"
        return txt
    txt = f"골드 {gold:,.0f}"
    notes = []
    if result.get("round_trip"):
        notes.append("환전 0")
    elif gpd is not None:
        notes.append(f"1디≈{gpd / 10000:.1f}만")
    if notes:
        txt += f" ({', '.join(notes)})"
    return txt


def format_gold_box(result: dict | None) -> dict | None:
    """골드 강조 박스(큰 금색 글씨) 텍스트 — Tkinter 없이 동작하는 순수 함수.

    예전 맨 아래 회색 상세줄에 묻혀 있던 '환전 골드 · 1만골드당 수익'을 액션 박스 바로 아래
    전용 박스로 승격하기 위한 문구다.
      반환: None(숨김) 또는 {"kind", "head": 첫 줄(큰 글씨), "subs": [보조 줄...]}
      · gold_fees 연동: head="골드  176,520", subs=["1만골드당  +0.16D (+2.7카)"]
      · 미추정:        head="골드  — (미추정)"
      · 엑잘 근사 폴백: head="골드  24,760", subs=["1디≈5.7만"] / 환전 0: subs=["환전 0"]
    """
    if not isinstance(result, dict):
        return None
    gold = result.get("gold")
    if gold is None:
        return {"kind": "unknown", "head": "골드  — (미추정)", "subs": []}
    try:
        head = f"골드  {float(gold):,.0f}"
    except (TypeError, ValueError):
        return {"kind": "unknown", "head": "골드  — (미추정)", "subs": []}
    subs: list[str] = []
    if result.get("gold_mode") == "fees":
        p10k = result.get("profit_per_10k_gold")
        if p10k is not None:
            sub = f"1만골드당  {p10k:+.2f}D"
            p10k_ch = result.get("profit_per_10k_gold_chaos")
            if p10k_ch is not None:
                sub += f" ({p10k_ch:+.1f}카)"
            subs.append(sub)
        return {"kind": "fees", "head": head, "subs": subs}
    gpd = result.get("gold_per_div")
    if result.get("round_trip"):
        subs.append("환전 0")
    elif gpd is not None:
        subs.append(f"1디≈{gpd / 10000:.1f}만")
    return {"kind": "legacy", "head": head, "subs": subs}


def format_maker_gold_box(analysis: dict | None) -> dict | None:
    """[낚시] 모드 골드 강조 박스 텍스트 — 순수 함수.

    gold_note 가 없으면 None(표 파일 없음 등 — 기존처럼 골드 박스 숨김, 안전 폴백).
      · 예산별: head="골드  5D 27,600 (+0.72D)", subs=["10D 56,350 (+0.76D)", ..., "괄호 = 1만골드당 수익"]
        (매수 화폐 단위 자동 — D · 카 · 엑: 예) head="골드  100카 16,920 (+19.13카)")
      · 표에 없는 품목/화폐: head="골드  — (미추정)", subs=[사유]
    """
    if not isinstance(analysis, dict):
        return None
    note = analysis.get("gold_note")
    # [낚시] 내 단가(수동)가 유효하면 골드 박스도 내 단가 기준으로 — 벽 기준 숫자와 섞지 않는다
    manual = analysis.get("manual")
    if isinstance(manual, dict) and manual.get("ok"):
        mrows: list[str] = []
        for ent in (manual.get("by_budget") or {}).values():
            if not isinstance(ent, dict) or ent.get("gold_est") is None:
                continue
            u = ent.get("budget_unit") or manual.get("buy_unit") or "D"
            p10k = ent.get("profit_per_10k_gold")
            mrows.append(f"{ent['budget']}{u} {ent['gold_est']:,}"
                         + (f" ({p10k:+.2f}{u})" if p10k is not None else ""))
        if mrows:
            return {"kind": "fees", "head": f"골드  {mrows[0]}",
                    "subs": mrows[1:] + ["괄호 = 1만골드당 수익"]}
        if not str(note or "").startswith("환전 골드 미확인"):
            return None
    if not note:
        return None
    if str(note).startswith("환전 골드 미확인"):
        reason = str(note).replace("환전 골드 미확인 — ", "").strip()
        return {"kind": "unknown", "head": "골드  — (미추정)",
                "subs": [reason] if reason else []}
    primary = analysis.get("primary_by_budget") or {}
    rows: list[str] = []
    for b in analysis.get("budgets") or []:
        ob = primary.get(b)
        if ob is None:
            ob = primary.get(str(b))
        if not isinstance(ob, dict) or ob.get("gold_est") is None:
            continue
        u = ob.get("budget_unit") or "D"
        p10k = ob.get("profit_per_10k_gold")
        rows.append(f"{b}{u} {ob['gold_est']:,}" + (f" ({p10k:+.2f}{u})" if p10k is not None else ""))
    if not rows:
        return None
    return {"kind": "fees", "head": f"골드  {rows[0]}",
            "subs": rows[1:] + ["괄호 = 1만골드당 수익"]}


# ---------------------------------------------------------------------------
# [낚시] 액션 박스 색상 계층 — Tk 없이 동작하는 순수 함수 (렌더링·테스트 공용)
# ---------------------------------------------------------------------------
MAKER_FG_MAIN = "#F8FAFC"      # 예산 + 입력 주문 (밝은 흰색 · 굵게)
MAKER_FG_MUTED = "#94A3B8"     # 비율·괄호 보조 (연한 회색)
MAKER_FG_ROI_HI = "#34D399"    # roi >= 15%       선명한 에메랄드 · 굵게
MAKER_FG_ROI_MID = "#A3E635"   # 5% <= roi < 15%  밝은 라임 · 굵게
MAKER_FG_ROI_LOW = "#CBD5E1"   # 0% <= roi < 5%   차분한 회백
MAKER_FG_ROI_NEG = "#F87171"   # roi < 0%         선명한 코랄 레드 · 굵게
MAKER_FG_SAME = "#5EEAD4"      # 1위 = 콘크리트 벽 동일 안내 (민트)
MAKER_FG_SECTION = "#CBD5E1"   # '콘크리트 벽 ... 앞' 섹션 라벨
MAKER_FG_WARN = "#FBBF24"      # ⚠ 경고 · 적자 라벨
MAKER_SAME_LINE = "✓ 1위 = 콘크리트 벽과 동일 (위 숫자 그대로 입력)"

# 태그 → (전경색, 글꼴 키). 글꼴 키: action_bold | action | body | body_bold
MAKER_TEXT_TAG_STYLE: dict[str, tuple[str, str]] = {
    "main": (MAKER_FG_MAIN, "action_bold"),
    "muted": (MAKER_FG_MUTED, "action"),
    "roi_hi": (MAKER_FG_ROI_HI, "action_bold"),
    "roi_mid": (MAKER_FG_ROI_MID, "action_bold"),
    "roi_low": (MAKER_FG_ROI_LOW, "action"),
    "roi_neg": (MAKER_FG_ROI_NEG, "action_bold"),
    "same": (MAKER_FG_SAME, "action_bold"),
    "section": (MAKER_FG_SECTION, "body"),
    "warn": (MAKER_FG_WARN, "body_bold"),
    "deficit": (MAKER_FG_WARN, "action_bold"),
}


def roi_tag(roi_pct: float | None) -> str:
    """수익률(%) → 색상 태그. None·숫자가 아니면 'muted'(보조 회색)."""
    try:
        v = float(roi_pct)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return "muted"
    if v != v:          # NaN
        return "muted"
    if v >= 15.0:
        return "roi_hi"
    if v >= 5.0:
        return "roi_mid"
    if v >= 0.0:
        return "roi_low"
    return "roi_neg"


def roi_color(roi_pct: float | None) -> str:
    """수익률 구간별 인라인 글자색 — 15%↑ 에메랄드 · 5%↑ 라임 · 0%↑ 회백 · 적자 코랄 레드."""
    return MAKER_TEXT_TAG_STYLE[roi_tag(roi_pct)][0]


# '(4.80:1, +39.9% / +1.99D · +0.20D)' 괄호 안 한 조각
_MAKER_INNER_RE = re.compile(
    r"^(?P<ratio>[^,]+?)"
    r"(?:,\s*(?P<roi>[+-]?\d+(?:\.\d+)?)%(?:\s*/\s*(?P<profit>[+-]?\d+(?:\.\d+)?\S*))?)?"
    r"(?:\s*·\s*(?P<extra>.+))?$"
)
_MAKER_BEAT_DEFICIT_RE = re.compile(
    r"^(?P<prefix>1위\([^)]*\)\s*제치면\s*적자\()(?P<roi>[+-]?\d+(?:\.\d+)?)%\)\s+(?P<core>.*)$")
_MAKER_BEAT_PREFIX_RE = re.compile(r"^(?P<prefix>1위\([^)]*\)\s*제치기)\s+(?P<core>.*)$")
_MAKER_NEXT_PREFIX_RE = re.compile(r"^(?P<prefix>다음 벽\s+\S+)\s*·\s*(?P<core>.*)$")
# [낚시] 내 단가 줄 — '내 단가 25.5카: 개당 +10.63카 (+41.7%)' ·
#   '내 단가 100카: 3개 → +31.88카 (+41.7%) · 골드 10,500 (+30.36카)'
_MANUAL_HEAD_RE = re.compile(
    r"^(?P<label>내 단가 [^:]+)(?P<sep>: 개당 )(?P<profit>[+-]\d+(?:\.\d+)?\S*) "
    r"\((?P<roi>[+-]\d+(?:\.\d+)?)%\)$")
_MANUAL_BUDGET_RE = re.compile(
    r"^(?P<label>내 단가 [^:]+)(?P<sep>: \d+개 → )(?P<profit>[+-]\d+(?:\.\d+)?\S*) "
    r"\((?P<roi>[+-]\d+(?:\.\d+)?)%\)(?P<rest>.*)$")


def _maker_core_tokens(core: str, head_tag: str = "main") -> list[tuple[str, str]]:
    """'5D: 24←5D (4.80:1, +39.9% / +1.99D)' 한 조각 → (텍스트, 태그) 토큰 목록."""
    idx = core.rfind(" (")
    if idx > 0 and core.endswith(")"):
        inner = core[idx + 2:-1]
        m = _MAKER_INNER_RE.match(inner)
        if m:
            out: list[tuple[str, str]] = [
                (core[:idx], head_tag), (" (", "muted"), (m.group("ratio"), "muted"),
            ]
            if m.group("roi") is not None:
                rtag = roi_tag(float(m.group("roi")))
                out.append((", ", "muted"))
                out.append((f"{m.group('roi')}%", rtag))
                if m.group("profit") is not None:
                    out.append((" / ", "muted"))
                    out.append((m.group("profit"), rtag))
            if m.group("extra") is not None:
                out.append((" · " + m.group("extra"), "muted"))
            out.append((")", "muted"))
            return out
    return [(core, head_tag)]


def tokenize_maker_line(line: str) -> list[tuple[str, str]]:
    """[낚시] 액션 박스 한 줄을 색상 태그가 붙은 토큰으로 분리한다.

    토큰 텍스트를 그대로 이어 붙이면 원문 한 줄과 같다(렌더링은 tk.Text 태그로 색을 입힌다).
    """
    s = str(line)
    if not s:
        return []
    if s.startswith("⚠"):
        return [(s, "warn")]
    if s == MAKER_SAME_LINE:
        return [(s, "same")]
    if s.startswith("내 단가 "):
        m = _MANUAL_HEAD_RE.match(s)
        if m:
            rtag = roi_tag(float(m.group("roi")))
            return [(m.group("label"), "main"), (m.group("sep"), "muted"),
                    (m.group("profit"), rtag), (" (", "muted"),
                    (f"{m.group('roi')}%", rtag), (")", "muted")]
        m = _MANUAL_BUDGET_RE.match(s)
        if m:
            rtag = roi_tag(float(m.group("roi")))
            toks: list[tuple[str, str]] = [
                (m.group("label"), "main"), (m.group("sep"), "main"),
                (m.group("profit"), rtag), (" (", "muted"),
                (f"{m.group('roi')}%", rtag), (")", "muted"),
            ]
            if m.group("rest"):
                toks.append((m.group("rest"), "muted"))
            return toks
        if ": 불가" in s:
            return [(s, "muted")]
    if s.startswith("콘크리트 벽"):
        return [(s, "section")]
    m = _MAKER_NEXT_PREFIX_RE.match(s)
    if m:
        return [(m.group("prefix"), "muted"), (" · ", "muted")] + _maker_core_tokens(m.group("core"))
    m = _MAKER_BEAT_DEFICIT_RE.match(s)
    if m:
        return [(m.group("prefix"), "deficit"),
                (f"{m.group('roi')}%", roi_tag(float(m.group("roi")))),
                (") ", "deficit")] + _maker_core_tokens(m.group("core"))
    if s.startswith("1위(") and " 제치기 = " in s:
        # (방어) 압축 전 '제치기 = 콘크리트 벽' 반복 줄이 들어와도 같은 규칙으로 색을 입힌다
        head, sep, rest = s.partition(" 앞: ")
        toks: list[tuple[str, str]] = [(head + sep, "muted")] if sep else []
        for i, seg in enumerate((rest if sep else s).split(" · ")):
            if i:
                toks.append((" · ", "muted"))
            toks.extend(_maker_core_tokens(seg))
        return toks
    m = _MAKER_BEAT_PREFIX_RE.match(s)
    if m:
        return [(m.group("prefix") + " ", "muted")] + _maker_core_tokens(m.group("core"))
    return _maker_core_tokens(s)


def build_maker_box_view(analysis: dict | None) -> list[str]:
    """[낚시] 액션 박스에 실제로 그릴 줄 목록.

    - 1위 제치기 줄이 '콘크리트 벽 앞' 예산 행과 완전히 같으면(matches_primary)
      긴 반복 줄 대신 짧은 확인 한 줄(MAKER_SAME_LINE)로 접는다.
    - 적자 경고가 붙은 제치기 줄은 접지 않는다(빨간 수익률 강조가 살아 있게).
    - maker_calc 의 banner_lines·box_lines 원본은 건드리지 않는다(불변).
    """
    if not isinstance(analysis, dict):
        return []
    raw = analysis.get("box_lines")
    if raw is None:
        raw = (analysis.get("banner_lines") or [])[1:]
    lines = [str(x) for x in raw]
    beats = [l for l in lines if l.startswith("1위(")]
    if not beats:
        return lines
    head = [l for l in lines if not l.startswith("1위(")]
    bt = analysis.get("beat_top") or {}
    if isinstance(bt, dict) and bt.get("matches_primary") and not any("적자" in l for l in beats):
        return head + [MAKER_SAME_LINE]
    return head + beats


def format_order_box(result: dict | None) -> dict:
    """주문 액션 박스(매수·매도 2줄) 텍스트 생성 — Tkinter 없이 동작하는 순수 함수.

    반환 dict:
      kind: "action"(GO/WARN 강조 박스) | "hold"(주문 보류 안내 1줄) | "none"
      buy_main / buy_sub / sell_main / sell_sub: 강조 박스 본문·보조줄
      notice: hold 일 때의 1줄 안내 ("주문 보류 — 이유")
      items / cost / receive: action 의 실제 합계 수치 (수량, A 화폐 총원가, B 화폐 총수취)
    """
    out = {"kind": "none", "buy_main": "", "buy_sub": "", "sell_main": "", "sell_sub": "",
           "notice": "", "items": 0, "cost": 0.0, "receive": 0.0}
    if not isinstance(result, dict):
        return out
    level = result.get("level") or ""
    banner = str(result.get("banner") or "")
    best = result.get("best")
    # GO/WARN 이면서 실제 추천 회차(best)가 있을 때만 주문 숫자를 보여준다.
    # OCR 오독 의심은 수치를 믿을 수 없으므로 보류한다.
    ocr_risk = "OCR 오독 의심" in banner
    if level in ("go", "warn") and best and not ocr_risk:
        pass
    else:
        reason = str(result.get("reason") or "")
        notice = banner or reason or "계산 불가"
        out["kind"] = "hold"
        out["notice"] = f"주문 보류 — {notice}"
        return out

    cycles = result.get("cycles") or []
    best_cycle = int(best.get("cycle") or 0)
    used = [c for c in cycles if int(c.get("cycle") or 0) <= best_cycle]
    if not used:
        out["kind"] = "hold"
        out["notice"] = "주문 보류 — 계산 회차 없음"
        return out
    unit_a = result.get("unit") or currency_unit(result.get("hold_currency") or "") or ""
    unit_b = currency_unit(result.get("req_currency") or "")

    items = sum(int(c.get("need_items") or 0) for c in used)
    cost = float(best.get("cum_cost_ex") or 0.0)
    receive = sum(float(c.get("sell_req") or 0.0) for c in used)

    # --- 매수: 회차별 호가 분할을 단가 기준으로 합산 ---
    lots: list[list] = []   # [per_item, qty]
    for c in used:
        for lot in c.get("buy_lots") or []:
            price = float(lot.get("per_item") or 0.0)
            qty = int(lot.get("qty") or 0)
            if qty <= 0 or price <= 0:
                continue
            for ex in lots:
                if abs(ex[0] - price) < 1e-6:
                    ex[1] += qty
                    break
            else:
                lots.append([price, qty])
    qty_txt = f"{_fmt_qty(items)}개"
    cost_txt = f"{_fmt_amount(cost)}{unit_a}"
    if len(lots) == 0:
        buy_main, buy_sub = f"총 {qty_txt} · {cost_txt}", ""
    elif len(lots) == 1:
        p, q = lots[0]
        if q == items and abs(p * q - cost) < 0.005:
            buy_main = f"{_fmt_qty(q)}개 × {_fmt_amount(p)}{unit_a} = {cost_txt}"
            buy_sub = ""
        else:
            # 엑잘 정수 올림 등으로 곱셈식이 총액과 딱 맞지 않으면 총액 + 호가 보조줄
            buy_main = f"총 {qty_txt} · {cost_txt}"
            buy_sub = f"{_fmt_amount(p)}×{_fmt_qty(q)}"
    else:
        buy_main = f"총 {qty_txt} · {cost_txt}"
        buy_sub = " · ".join(f"{_fmt_amount(p)}×{_fmt_qty(q)}" for p, q in lots)

    # --- 매도: 회차별 체결 비율(받는 B 수량 : 내주는 X 수량)을 묶어서 합산 ---
    groups: list[dict] = []
    for c in used:
        req = float(c.get("sell_req") or 0.0)
        sitems = float(c.get("sell_items") if c.get("sell_items") is not None else (c.get("need_items") or 0.0))
        for g in groups:
            if abs(g["req"] - req) < 1e-6 and abs(g["items"] - sitems) < 1e-6:
                g["count"] += 1
                g["total_items"] += sitems
                g["total_req"] += req
                break
        else:
            groups.append({"req": req, "items": sitems, "count": 1,
                           "total_items": sitems, "total_req": req})
    recv_txt = f"{_fmt_amount(receive)}{unit_b}"
    if len(groups) == 1:
        g = groups[0]
        sell_main = f"{_fmt_qty(items)}개 → {recv_txt}"
        sell_sub = _sell_ratio_text(g["req"], g["items"], unit_b)
    elif len(groups) == 0:
        sell_main, sell_sub = f"{_fmt_qty(items)}개 → {recv_txt}", ""
    else:
        sell_main = f"총 {_fmt_qty(items)}개 → {recv_txt}"
        sell_sub = " · ".join(
            f"{_sell_ratio_text(g['req'], g['items'], unit_b)} 주문 {g['count']}회" for g in groups)

    out.update({"kind": "action", "buy_main": buy_main, "buy_sub": buy_sub,
                "sell_main": sell_main, "sell_sub": sell_sub,
                "items": items, "cost": cost, "receive": receive})
    return out


def enable_dpi_awareness() -> None:
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def set_click_through(window, enabled: bool, opacity: float = 0.94) -> bool:
    """Windows 클릭 통과 토글. tkinter 창이 투명하게 사라지지 않도록 update + LayeredWindowAttributes를 보장한다."""
    try:
        import ctypes
        window.update_idletasks()
        user32 = ctypes.windll.user32
        hwnd = user32.GetParent(window.winfo_id()) or window.winfo_id()
        GWL_EXSTYLE = -20
        WS_EX_LAYERED = 0x80000
        WS_EX_TRANSPARENT = 0x20
        LWA_ALPHA = 0x2
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if enabled:
            style |= WS_EX_LAYERED | WS_EX_TRANSPARENT
        else:
            style = (style | WS_EX_LAYERED) & ~WS_EX_TRANSPARENT
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        alpha_byte = max(60, min(255, int(float(opacity) * 255)))
        user32.SetLayeredWindowAttributes(hwnd, 0, alpha_byte, LWA_ALPHA)
        return True
    except Exception:
        return False


def main() -> None:
    enable_dpi_awareness()
    import tkinter as tk

    settings = load_settings()
    BG, MUTED, FG = "#111827", "#94a3b8", "#e2e8f0"
    DETAIL_FG = "#cbd5e1"          # 상세 줄 — 예전 #94a3b8 보다 밝게 (눈 피로 ↓)
    GOLD_BG, GOLD_BORDER = "#241a08", "#d97706"
    GOLD_FG, GOLD_SUB_FG = "#fcd34d", "#fde68a"
    fam = settings["font_family"]
    _base = int(settings["font_size"])
    _fs = font_sizes(_base)
    font = (fam, _base)                      # 설정창 · 입력칸 기본
    font_title = (fam, _fs["title"], "bold")        # 판정 헤더 (15pt 굵게)
    font_profit = (fam, _fs["profit"], "bold")      # 수익 요약 (12pt 굵게)
    font_act = (fam, _fs["action"], "bold")         # 액션 박스 (13pt 굵게)
    font_gold = (fam, _fs["gold"], "bold")          # 골드 박스 첫 줄 (12pt 굵게)
    font_gold_sub = (fam, _fs["gold_sub"], "bold")  # 골드 박스 보조 줄 (11pt 굵게)
    font_body = (fam, _fs["body"])                  # 상세줄 (11pt)
    font_sm = (fam, _fs["small"])                   # 보조 정보 (10pt)
    font_btn = (fam, _fs["button"])                 # 하단 버튼 (11pt)

    def _idle_title() -> str:
        if state.get("mode") == "maker":
            return f"낚시 대기 ({settings['hotkey'].upper()} 매수 대기 1등 · {settings['sell_hotkey'].upper()} 즉각 매도벽)"
        return f"대기 중 ({settings['hotkey'].upper()} 매수 · {settings['sell_hotkey'].upper()} 매도)"

    def _idle_body() -> str:
        hk = settings["hotkey"].upper()
        sk = settings["sell_hotkey"].upper()
        ek = settings["edit_hotkey"].upper()
        rk = settings["reset_hotkey"].upper()
        xk = settings["exit_hotkey"].upper()
        ak = settings["inbox_add_hotkey"].upper()
        uk = settings["inbox_upload_hotkey"].upper()
        ck = settings["inbox_clear_hotkey"].upper()
        wk = settings["waystone_hotkey"].upper()
        if state.get("mode") == "maker":
            return "\n".join([
                f"[낚시] {hk} 매수 대기 창 (1위 제치기 계산)",
                f"{sk} 즉각 매도벽 창 (사자마자 던질 가격)",
                f"호가창 담기 {ak} · 올리기 {uk} · 비우기 {ck}",
                f"경로석 판독 {wk} (경로석 위에 마우스만 올리고 {wk} 1번)",
                f"공유 [공유] · 편집 {ek} · 초기화 {rk} · 종료 {xk}",
            ])
        return "\n".join([
            f"{hk} 매수 · {sk} 매도",
            f"호가창 담기 {ak} · 올리기 {uk} · 비우기 {ck}",
            f"경로석 판독 {wk} (경로석 위에 마우스만 올리고 {wk} 1번)",
            f"숨김 {settings['toggle_hotkey'].upper()} · 편집 {ek} · 초기화 {rk} · 종료 {xk}",
        ])

    root = tk.Tk()
    root.configure(bg=BG)
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", float(settings["opacity"]))
    screen_w = int(root.winfo_screenwidth() or 1920)
    screen_h = int(root.winfo_screenheight() or 1080)
    try:
        win_w = int(settings.get("window_w") or 0)
    except (TypeError, ValueError):
        win_w = 0
    if win_w <= 0:
        win_w = default_window_width(screen_w)
    settings["window_w"] = win_w
    max_panel_h = max_panel_height(screen_h)
    root.geometry(f"{win_w}x240+{int(settings['window_x'])}+{int(settings['window_y'])}")
    root.title("환차익 오버레이 v3")
    try:
        save_settings(settings)   # 구버전 설정을 새 레이아웃(ui_layout·비율 폭)으로 정리해 저장
    except Exception:
        pass

    state: dict = {
        "edit": False,
        "hidden": False,
        "user_hidden": False,          # F1/F6로 사용자가 직접 숨김
        "auto_hidden_by_time": False,  # auto_hide_sec 만료로 숨김
        "auto_hidden_by_focus": False, # PoE2 포그라운드 이탈로 숨김
        "hide_deadline": None,         # 자동 숨김 마감(epoch) — 표시할 때마다 now+auto_hide_sec로 리셋
        "mode": "scalp",     # 'scalp' = 환차익 스캘핑 모드 | 'maker' = [낚시] 모드
        "step": 0,           # 0=대기(매수 대기), 1=매수 완료(매도 대기), 2=결과 표시
        "buy_rows": None,
        "buy_meta": None,
        "sell_rows": None,
        "sell_meta": None,
        "div_rows": None,    # [낚시] F2: 매수 대기 창 호가 사다리 (기축 화폐 ↔ 템)
        "div_meta": None,
        "div_inverted": False,  # [낚시] F2 창이 '템 ← 화폐' 역방향인지
        "ch_rows": None,     # [낚시] F3: 즉각 매도벽 창 호가 (기축 화폐 ↔ 템)
        "ch_meta": None,
        "ch_inverted": False,   # [낚시] F3 창이 '템 ← 화폐' 역방향인지
        "maker_analysis": None,
        "waystone_result": None,    # Alt+4 경로석 판독 결과 (초슬림 2줄 표시용)
        "manual_buy_price": None,   # [낚시] 내 단가(수동 매수 체결 단가) — 메모리 1회성
        "div_item_name": "",        # [낚시] 직전 F2 품목명 — 품목이 바뀌면 내 단가 자동 초기화
        "share_busy": False,
        "share_status": "",
        "last_ocr_snap": None,   # 직전 OCR 호가창 원본 {rows, meta, info} — [담기] 폴백용
        "inbox_add_busy": False,  # [담기] 화면 캡처·OCR 진행 중
        "inbox_busy": False,     # [올리기] 백그라운드 업로드 진행 중
        "captured_at": None,
        "rates": {},         # API 자동 환율 직접 시장 쌍 (engine.RATE_PAIRS 키)
        "manual_rate": settings.get("rate_ex_per_div"),  # 사용자가 직접 지정했을 때만 div↔ex override
        "manual_chaos_rate": settings.get("rate_chaos_per_div"),  # 사용자가 직접 지정했을 때만 div↔chaos override
        "rate_msg": "조회 중...",
        "rate_hour": None,        # 마지막으로 성공한 다이제스트 정각 타임스탬프
        "rate_tried_hour": None,  # 마지막 조회 시도 대상 정각 타임스탬프
        "rate_tried_at": 0.0,     # 마지막 조회 시도 시각(실패 재시도 판정용)
        "rate_busy": False,
        "busy": False,
    }

    # 하단 상시 바 — [낚시][공유][↻][⚙] · 편집 모드 배지 · 경과시간
    #  제목·배지가 아무리 길어도 버튼이 밀리거나 잘리지 않도록 창 맨 밑에 따로 둔다.
    footer = tk.Frame(root, bg=BG)
    footer.pack(side="bottom", fill="x", padx=10, pady=(2, 6))
    # 호가창 인박스 줄 — [담기][올리기][비우기][복사] + 상태 (footer 안 아랫줄 · 항상 보임)
    inbox_bar = tk.Frame(footer, bg=BG)
    inbox_bar.pack(side="bottom", fill="x", pady=(2, 0))
    inbox_btns = tk.Frame(inbox_bar, bg=BG)
    inbox_btns.pack(fill="x")
    inbox_add_btn = tk.Button(inbox_btns, text="[담기]", font=font_btn, bg=BG, fg="#a3e635",
                              activebackground="#1f2937", activeforeground=FG,
                              relief="flat", bd=0, padx=2, cursor="hand2")
    inbox_add_btn.pack(side="left", padx=(0, 2))
    inbox_upload_btn = tk.Button(inbox_btns, text="[올리기]", font=font_btn, bg=BG, fg="#38bdf8",
                                 activebackground="#1f2937", activeforeground=FG,
                                 relief="flat", bd=0, padx=2, cursor="hand2")
    inbox_upload_btn.pack(side="left", padx=(0, 2))
    inbox_clear_btn = tk.Button(inbox_btns, text="[비우기]", font=font_btn, bg=BG, fg=MUTED,
                                activebackground="#1f2937", activeforeground=FG,
                                relief="flat", bd=0, padx=2, cursor="hand2")
    inbox_clear_btn.pack(side="left", padx=(0, 2))
    inbox_copy_btn = tk.Button(inbox_btns, text="[복사]", font=font_btn, bg=BG, fg=MUTED,
                               activebackground="#1f2937", activeforeground=FG,
                               relief="flat", bd=0, padx=2, cursor="hand2")
    inbox_copy_btn.pack(side="left", padx=(0, 2))
    inbox_lbl = tk.Label(inbox_bar, text="호가창 큐 0건", font=font_sm, bg=BG, fg=MUTED, anchor="w",
                         justify="left", wraplength=max(120, win_w - 20))
    inbox_lbl.pack(fill="x", pady=(2, 0))
    inbox_queue = orderbook_inbox.OrderbookQueue(orderbook_inbox.MAX_QUEUE)
    inbox_status_seq = [0]
    mode_btn = tk.Button(footer, text="[낚시]", font=font_btn, bg=BG, fg=MUTED,
                         activebackground="#1f2937", activeforeground=FG,
                         relief="flat", bd=0, padx=3, cursor="hand2")
    mode_btn.pack(side="left", padx=(0, 2))
    share_btn = tk.Button(footer, text="[공유]", font=font_btn, bg=BG, fg="#38bdf8",
                          activebackground="#1f2937", activeforeground=FG,
                          relief="flat", bd=0, padx=3, cursor="hand2")
    refresh_btn = tk.Button(footer, text="↻", font=font_btn, bg=BG, fg=MUTED,
                            activebackground="#1f2937", activeforeground=FG,
                            relief="flat", bd=0, padx=4, cursor="hand2")
    refresh_btn.pack(side="left", padx=(0, 2))
    gear_btn = tk.Button(footer, text="⚙", font=font_btn, bg=BG, fg=MUTED,
                         activebackground="#1f2937", activeforeground=FG,
                         relief="flat", bd=0, padx=4, cursor="hand2")
    gear_btn.pack(side="left", padx=(0, 2))
    age_lbl = tk.Label(footer, text="", font=font_sm, bg=BG, fg=DETAIL_FG, anchor="e")
    age_lbl.pack(side="right")
    edit_badge = tk.Label(footer, text="", font=font_sm, bg=BG, fg="#fed7aa", padx=6)
    edit_badge.pack(side="right", padx=(0, 6))

    # 내용 영역 — 왼쪽 세로형: 내용이 길어지면 아래로 늘어나고,
    #  화면 높이의 72%(생명력 구슬 위)를 넘으면 창을 더 키우지 않고 마우스 휠로 스크롤한다.
    scroll = tk.Canvas(root, bg=BG, highlightthickness=0, bd=0, takefocus=0)
    scroll.pack(side="top", fill="both", expand=True)
    content = tk.Frame(scroll, bg=BG)
    content_id = scroll.create_window((0, 0), anchor="nw", window=content)
    wrap_body = max(120, win_w - 20)

    # 헤더: [●] [판정 제목(가장 큰 글씨) + 수익 요약]
    header = tk.Frame(content, bg=BG)
    header.pack(fill="x", padx=10, pady=(8, 2))
    dot = tk.Label(header, text="●", font=font_profit, bg=BG, fg=LEVEL_COLORS["idle"])
    dot.pack(side="left", anchor="n")
    ttl_col = tk.Frame(header, bg=BG)
    ttl_col.pack(side="left", fill="x", expand=True, padx=(6, 0))
    title = tk.Label(ttl_col, text=_idle_title(), font=font_title, bg=BG, fg=FG,
                     anchor="w", justify="left", wraplength=wrap_body - 26)
    title.pack(fill="x")
    profit_lbl = tk.Label(ttl_col, text="", font=font_profit, bg=BG, fg=FG,
                          anchor="w", justify="left", wraplength=wrap_body - 26)

    # [낚시] 전용 입력줄 — 품목명(선택) + 공유 상태
    maker_bar = tk.Frame(content, bg=BG)
    maker_row = tk.Frame(maker_bar, bg=BG)
    maker_row.pack(fill="x")
    note_lbl = tk.Label(maker_row, text="품목명", font=font_sm, bg=BG, fg=DETAIL_FG)
    note_lbl.pack(side="left")
    note_var = tk.StringVar(value="")
    note_entry = tk.Entry(maker_row, textvariable=note_var, font=font_sm, bg="#1f2937", fg=FG,
                          insertbackground=FG, relief="flat", width=16)
    note_entry.pack(side="left", padx=(6, 0))
    # [낚시] 내 단가 — 실제 매수 체결 단가를 넣으면 그 단가로 즉시 재계산 (F8 편집 모드에서 입력)
    manual_row = tk.Frame(maker_bar, bg=BG)
    manual_row.pack(fill="x", pady=(2, 0))
    manual_lbl = tk.Label(manual_row, text="내 단가", font=font_sm, bg=BG, fg=DETAIL_FG)
    manual_lbl.pack(side="left")
    manual_var = tk.StringVar(value="")
    manual_entry = tk.Entry(manual_row, textvariable=manual_var, font=font_sm, bg="#1f2937", fg=FG,
                            insertbackground=FG, relief="flat", width=8)
    manual_entry.pack(side="left", padx=(6, 0))
    manual_clear_btn = tk.Button(manual_row, text="X", font=font_sm, bg="#1f2937", fg=DETAIL_FG,
                                 activebackground="#334155", activeforeground=FG,
                                 relief="flat", bd=0, padx=5, cursor="hand2")
    manual_clear_btn.pack(side="left", padx=(4, 0))
    manual_hint = tk.Label(manual_row, text="(F8 입력)", font=font_sm, bg=BG, fg=MUTED)
    manual_hint.pack(side="left", padx=(4, 0))
    share_lbl = tk.Label(maker_bar, text="", font=font_sm, bg=BG, fg=DETAIL_FG, anchor="w",
                         justify="left", wraplength=wrap_body)

    # 주문 액션 박스 (매수·매도 2줄 · GO/WARN 일 때만 표시, 그 외엔 보류 안내 1줄 또는 숨김)
    box = tk.Frame(content, bg="#1e293b", highlightbackground="#475569", highlightthickness=1)

    # 골드 강조 박스 — 액션 박스 바로 아래, 큰 금색 글씨 (예전 맨 아래 회색 작은 글씨에서 승격)
    gold_box = tk.Frame(content, bg=GOLD_BG, highlightbackground=GOLD_BORDER, highlightthickness=1)

    body = tk.Label(
        content,
        text=_idle_body(),
        font=font_body, bg=BG, fg=DETAIL_FG, anchor="w", justify="left", wraplength=wrap_body,
    )
    body.pack(fill="x", padx=10, pady=(2, 4))

    rate_lbl = tk.Label(content, text="", font=font_sm, bg=BG, fg=DETAIL_FG, anchor="w",
                        justify="left", wraplength=wrap_body)
    rate_lbl.pack(fill="x", padx=10, pady=(0, 8))

    # 드래그 이동 + 위치 기억
    drag = [0, 0]
    def on_press(e):
        drag[0], drag[1] = e.x_root - root.winfo_x(), e.y_root - root.winfo_y()
    def on_drag(e):
        root.geometry(f"+{e.x_root - drag[0]}+{e.y_root - drag[1]}")
    def on_release(_e):
        settings["window_x"], settings["window_y"] = root.winfo_x(), root.winfo_y()
        save_settings(settings)
    def bind_drag(w):
        w.bind("<Button-1>", on_press)
        w.bind("<B1-Motion>", on_drag)
        w.bind("<ButtonRelease-1>", on_release)
    for w in (root, content, header, dot, ttl_col, title, profit_lbl, footer, age_lbl,
              body, rate_lbl, note_lbl, share_lbl, manual_lbl, manual_hint, inbox_lbl):
        bind_drag(w)

    scroll_state = {"content_h": 0, "view_h": 0}

    def fit_window() -> None:
        """제목 줄바꿈 폭을 다시 재고, 내용 높이에 맞춰 창 높이를 맞춘다.

        폭은 왼쪽 세로형 기본 폭(화면 폭 13.8%)을 그대로 두고 내용이 길면 아래로 늘어난다.
        화면 높이의 72%(생명력 구슬 위)를 넘으면 창을 더 키우지 않고 마우스 휠로 스크롤한다.
        버튼줄은 하단 상시 바(footer)에 따로 있어 제목이 아무리 길어도 밀리지 않는다.
        """
        try:
            root.update_idletasks()
            w = int(settings["window_w"])
            # 헤더에는 점·제목만 있으므로 제목은 창 너비에서 점 여백만 빼고 줄바꿈한다
            title.config(wraplength=header_title_wraplength(w, dot.winfo_reqwidth() + 16))
            profit_lbl.config(wraplength=header_title_wraplength(w, dot.winfo_reqwidth() + 16))
            body.config(wraplength=max(120, w - 20))
            rate_lbl.config(wraplength=max(120, w - 20))
            share_lbl.config(wraplength=max(120, w - 20))
            inbox_lbl.config(wraplength=max(120, w - 20))
            scroll.itemconfigure(content_id, width=w)
            root.update_idletasks()
            content_h = max(int(content.winfo_reqheight()), 60)
            footer_h = int(footer.winfo_reqheight()) + 8   # footer pack pady (2, 6)
            max_content_h = max(120, max_panel_h - footer_h)
            view_h = min(content_h, max_content_h)
            scroll.configure(scrollregion=(0, 0, w, content_h), width=w, height=view_h)
            root.update_idletasks()
            total_h = max(int(root.winfo_reqheight()), 100)
            root.geometry(f"{w}x{total_h}+{root.winfo_x()}+{root.winfo_y()}")
            scroll_state["content_h"], scroll_state["view_h"] = content_h, view_h
            scroll.yview_moveto(0)
        except Exception:
            pass

    def on_wheel(e) -> str | None:
        """내용이 화면 높이 상한(72%)을 넘을 때만 마우스 휠로 스크롤."""
        if scroll_state["content_h"] <= scroll_state["view_h"]:
            return None
        delta = getattr(e, "delta", 0) or 0
        scroll.yview_scroll(-2 if delta > 0 else 2, "units")
        return "break"

    root.bind("<MouseWheel>", on_wheel)

    def apply_title(text: str, fg: str) -> None:
        """판정 헤더(가장 큰 글씨)와 수익 요약(둘째 줄~)을 나눠 표시한다."""
        lines = str(text or "").split("\n")
        title.config(text=lines[0], fg=fg)
        sub = "\n".join(lines[1:]).strip()
        if sub:
            profit_lbl.config(text=sub, fg=fg)
            if not profit_lbl.winfo_manager():
                profit_lbl.pack(fill="x", pady=(2, 0))
        else:
            profit_lbl.config(text="")
            profit_lbl.pack_forget()

    def _set_share_text(msg: str, fg: str = DETAIL_FG) -> None:
        """[낚시] 공유 상태 줄 — 있을 때만 품목명 아래에 표시(좁은 폭에서 입력칸을 밀지 않게)."""
        share_lbl.config(text=msg, fg=fg)
        if msg and not share_lbl.winfo_manager():
            share_lbl.pack(fill="x", pady=(2, 0))
        elif not msg and share_lbl.winfo_manager():
            share_lbl.pack_forget()

    import tkinter.font as tkfont
    _font_cache: dict = {}

    def _measure(text: str, font_tuple) -> int:
        """현재 글꼴로 그 글자가 실제로 그려질 픽셀 폭 — 좁은 폭 줄바꿈 판단용."""
        key = tuple(font_tuple)
        f = _font_cache.get(key)
        if f is None:
            try:
                f = tkfont.Font(family=key[0], size=key[1],
                                weight=(key[2] if len(key) > 2 else "normal"))
            except Exception:
                f = None
            _font_cache[key] = f
        if f is not None:
            try:
                return int(f.measure(text))
            except Exception:
                pass
        return len(text) * int(key[1]) * 4 // 3

    def _pack_join(items: list, sep: str, width: int, font_tuple) -> list[str]:
        """항목들을 sep 로 이어 한 줄 폭(width) 안에서만 줄바꿈 — 항목 중간에서 잘리지 않게."""
        out: list[str] = []
        cur = ""
        for it in items:
            it = str(it)
            cand = it if not cur else cur + sep + it
            if cur and _measure(cand, font_tuple) > width:
                out.append(cur)
                cur = it
            else:
                cur = cand
        if cur:
            out.append(cur)
        return out

    def render_order_box(res: dict | None) -> str:
        """action: 강조 2줄 박스 · hold: 보류 1줄 · none: 숨김. kind 반환."""
        for ch in box.winfo_children():
            ch.destroy()
        info = format_order_box(res) if res is not None else {"kind": "none"}
        kind = info.get("kind", "none")
        if kind == "none":
            box.pack_forget()
            return kind
        wrap_all = max(120, int(settings["window_w"]) - 20 - 16 - 4)
        if kind == "hold":
            box.config(bg="#0f172a", highlightbackground="#334155", highlightthickness=1)
            lbl = tk.Label(box, text=info["notice"], font=(fam, _fs["body"], "bold"), bg="#0f172a",
                           fg="#f8fafc", anchor="w", justify="left", wraplength=wrap_all, padx=8, pady=6)
            lbl.pack(fill="x")
            bind_drag(lbl)
        else:
            lvl_color = LEVEL_COLORS.get((res or {}).get("level", ""), "#475569")
            box.config(bg="#1e293b", highlightbackground=lvl_color, highlightthickness=1)
            grid = tk.Frame(box, bg="#1e293b")
            grid.pack(fill="x", padx=8, pady=6)
            grid.columnconfigure(1, weight=1)
            # 왼쪽 '매수/매도' 태그(13pt 굵게, 2글자 ≈ 34px) + 간격을 뺀 값 칸 줄바꿈 폭
            val_wrap = max(110, int(settings["window_w"]) - 20 - 16 - 2 - 52)
            row = 0
            pairs = (
                ("매수", "#4ade80", info["buy_main"], "#fde047", info["buy_sub"]),
                ("매도", "#fb923c", info["sell_main"], "#f8fafc", info["sell_sub"]),
            )
            for idx, (tag_txt, tag_fg, val_txt, val_fg, sub_txt) in enumerate(pairs):
                top = 6 if idx else 0
                t = tk.Label(grid, text=tag_txt, font=font_act, bg="#1e293b", fg=tag_fg, anchor="nw")
                t.grid(row=row, column=0, sticky="nw", padx=(0, 8), pady=(top, 0))
                v = tk.Label(grid, text=val_txt, font=font_act, bg="#1e293b", fg=val_fg,
                             anchor="w", justify="left", wraplength=val_wrap)
                v.grid(row=row, column=1, sticky="w", pady=(top, 0))
                bind_drag(t)
                bind_drag(v)
                row += 1
                if sub_txt:
                    # 호가·주문 회차가 좁은 폭에서 중간에 잘리지 않게 항목 단위로 줄바꿈
                    sub_join = _pack_join(sub_txt.split(" · "), " · ", val_wrap, font_sm)
                    s = tk.Label(grid, text="\n".join(sub_join), font=font_sm, bg="#1e293b", fg=DETAIL_FG,
                                 anchor="w", justify="left", wraplength=val_wrap)
                    s.grid(row=row, column=1, sticky="w")
                    bind_drag(s)
                    row += 1
            rc_txt = _format_rate_compare(res)
            if rc_txt:
                # 환율 비교 줄은 12pt 굵게 — 1080p 265px에서도 한 줄에 들어간다
                rc_lbl = tk.Label(grid, text=rc_txt, font=font_profit, bg="#1e293b", fg="#38bdf8",
                                  anchor="w", justify="left", wraplength=wrap_all)
                rc_lbl.grid(row=row, column=0, columnspan=2, sticky="w", pady=(6, 1))
                bind_drag(rc_lbl)
                row += 1
        if not box.winfo_manager():
            box.pack(fill="x", padx=10, pady=(2, 4), before=body)
        return kind

    def render_gold_box(info: dict | None) -> None:
        """골드 강조 박스: 액션 박스 바로 아래 · 큰 금색 글씨. info=None 이면 숨김."""
        for ch in gold_box.winfo_children():
            ch.destroy()
        if not info or not str(info.get("head") or "").strip():
            gold_box.pack_forget()
            return
        gold_box.config(bg=GOLD_BG, highlightbackground=GOLD_BORDER, highlightthickness=1)
        inner = tk.Frame(gold_box, bg=GOLD_BG)
        inner.pack(fill="x", padx=8, pady=5)
        wrap = max(120, int(settings["window_w"]) - 20 - 16 - 6)
        head = tk.Label(inner, text=info["head"], font=font_gold, bg=GOLD_BG, fg=GOLD_FG,
                        anchor="w", justify="left", wraplength=wrap)
        head.pack(fill="x")
        bind_drag(head)
        for sub_txt in info.get("subs") or []:
            sl = tk.Label(inner, text=sub_txt, font=font_gold_sub, bg=GOLD_BG, fg=GOLD_SUB_FG,
                          anchor="w", justify="left", wraplength=wrap)
            sl.pack(fill="x")
            bind_drag(sl)
        if not gold_box.winfo_manager():
            anchor = maker_bar if maker_bar.winfo_manager() else body
            gold_box.pack(fill="x", padx=10, pady=(0, 4), before=anchor)

    def _update_rate_label() -> None:
        rates = state.get("rates") or {}
        manual = state.get("manual_rate")
        div_ex_eff = manual if _pos_number(manual) else rates.get("div_ex")
        parts = []
        if _pos_number(div_ex_eff):
            txt = f"1디 = {float(div_ex_eff):g}엑"
            if _pos_number(manual):
                txt += "(수동)"
            parts.append(txt)
        manual_ch = state.get("manual_chaos_rate")
        div_ch_eff = manual_ch if _pos_number(manual_ch) else rates.get("div_chaos")
        if _pos_number(div_ch_eff):
            txt_ch = f"1디 = {float(div_ch_eff):g}카"
            if _pos_number(manual_ch):
                txt_ch += "(수동)"
            parts.append(txt_ch)
        if _pos_number(rates.get("chaos_ex")):
            parts.append(f"1카 = {float(rates['chaos_ex']):g}엑")
        msg = state.get("rate_msg") or ""
        if parts and rates:
            rate_lbl.config(text=" · ".join(parts) + f"\n({msg})", fg=DETAIL_FG)
        elif parts:
            rate_lbl.config(text=" · ".join(parts) + f"\n⚠ 자동 환율 미확정 ({msg})", fg="#eab308")
        else:
            rate_lbl.config(text=f"⚠ 환율 미확정 ({msg}) — settings.json 또는 재조회 필요", fg="#eab308")

    def _fetch_rate_bg() -> None:
        target = latest_digest_hour()
        rates, msg = fetch_currency_rates()
        def apply():
            # 실패 시 옛 자동 환율을 남기지 않는다(조용한 폴백 금지)
            state["rates"] = rates if rates else {}
            state["rate_msg"] = msg
            state["rate_hour"] = target if rates else None
            state["rate_busy"] = False
            _update_rate_label()
            _recompute_maker_if_ready()
        root.after(0, apply)

    def _request_rate_refresh() -> bool:
        """백그라운드 환율 조회 시작 (이미 진행 중이면 False). 반드시 메인 스레드에서 호출."""
        if state.get("rate_busy"):
            return False
        state["rate_busy"] = True
        state["rate_tried_hour"] = latest_digest_hour()
        state["rate_tried_at"] = time.time()
        threading.Thread(target=_fetch_rate_bg, daemon=True).start()
        return True

    def _rate_refresh_tick() -> None:
        # 오래 켜 둬도 매시 새 다이제스트·실패분을 자동 재조회 (수동 새로고침 없이 고착 방지)
        now_t = time.time()
        if not state.get("rate_busy") and rate_refresh_due(
                state.get("rate_hour"), state.get("rate_tried_hour"),
                state.get("rate_tried_at"), now_t, latest_digest_hour(now_t)):
            _request_rate_refresh()
        root.after(RATE_REFRESH_POLL_MS, _rate_refresh_tick)

    vis = OverlayVisibility(
        only_show_in_poe2=bool(settings.get("only_show_in_poe2", True)),
        auto_hide_sec=float(settings.get("auto_hide_sec") or 0),
    )
    own_hwnds: set = set()

    def _own_overlay_hwnds() -> set:
        """오버레이 Tk 창 핸들(자식·부모) — 이 창이 포그라운드면 표시 허용."""
        if own_hwnds:
            return own_hwnds
        try:
            import ctypes
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            user32.GetParent.argtypes = [ctypes.c_void_p]
            user32.GetParent.restype = ctypes.c_void_p
            wid = int(root.winfo_id())
            parent = int(user32.GetParent(ctypes.c_void_p(wid)) or 0)
            own_hwnds.add(wid)
            if parent:
                own_hwnds.add(parent)
        except Exception:
            pass
        return own_hwnds

    def _foreground_allows_overlay() -> bool:
        """지금 포그라운드가 PoE2 본창·오버레이 자신/설정창인지. 비-Windows·판정 불가는 True(숨기지 않음)."""
        info = windows_foreground_info()
        if info is None:
            return True
        hwnd, title, pid = info
        if pid == os.getpid():
            return True   # 오버레이 본체·⚙ 설정창(같은 프로세스)
        if hwnd in _own_overlay_hwnds():
            return True
        return is_allowed_overlay_foreground(title, foreground_pid=pid, own_pid=os.getpid())

    def _focus_allowed_now() -> bool:
        if not settings.get("only_show_in_poe2", True):
            return True
        return _foreground_allows_overlay()

    def _apply_visible(show: bool) -> None:
        """vis.shown을 실제 Tk 창에 반영 — 상태가 바뀔 때만 withdraw/deiconify."""
        was_hidden = bool(state["hidden"])
        state["hidden"] = not show
        state["user_hidden"] = vis.user_hidden
        state["auto_hidden_by_time"] = vis.auto_hidden_by_time
        state["auto_hidden_by_focus"] = vis.auto_hidden_by_focus
        state["hide_deadline"] = vis.hide_deadline
        if show:
            if was_hidden:
                root.deiconify()
                try:
                    root.attributes("-topmost", True)
                except Exception:
                    pass
                root.lift()
                root.update()
                set_click_through(root, enabled=not state["edit"], opacity=float(settings["opacity"]))
        elif not was_hidden:
            root.withdraw()

    def _sync_visibility(now=None) -> None:
        now = time.time() if now is None else now
        show = vis.evaluate(now, _focus_allowed_now(), edit=bool(state["edit"]))
        _apply_visible(show)

    def toggle_visible() -> None:
        now = time.time()
        show = vis.on_toggle(now, focus_allowed=_focus_allowed_now(), edit=bool(state["edit"]))
        _apply_visible(show)

    def reveal_for_capture() -> None:
        """F2/F3: 캡처를 시작하면 사용자 숨김을 풀고 다시 보여 주며 자동 숨김 타이머를 새로 시작한다."""
        now = time.time()
        vis.user_hidden = False
        vis.touch(now)
        show = vis.evaluate(now, _focus_allowed_now(), edit=bool(state["edit"]))
        _apply_visible(show)

    def focus_sync() -> None:
        """250ms 폴링: PoE2 포그라운드 여부·자동 숨김 마감을 반영해 표시/숨김."""
        try:
            _sync_visibility()
        except Exception:
            pass
        root.after(FOCUS_POLL_MS, focus_sync)

    def set_edit_mode(on: bool) -> None:
        state["edit"] = on
        edit_badge.config(text="편집 모드" if on else "", bg="#7c2d12" if on else BG)
        if on:
            age_lbl.pack_forget()      # 좁은 폭에서 배지와 겹치지 않게 경과시간은 잠시 숨김
        elif not age_lbl.winfo_manager():
            age_lbl.pack(side="right")
        now = time.time()
        show = vis.set_edit(on, now, focus_allowed=_focus_allowed_now())
        _apply_visible(show)
        set_click_through(root, enabled=not on, opacity=float(settings["opacity"]))

    # ---- [낚시] (Maker sniper) 모드 ----
    def _effective_chaos_rate():
        """1디=카 유효 환율: ⚙ 수동값 우선, 없으면 자동 API rates['div_chaos']."""
        mc = state.get("manual_chaos_rate")
        if _pos_number(mc):
            return float(mc), "수동"
        rc = (state.get("rates") or {}).get("div_chaos")
        if _pos_number(rc):
            return float(rc), "자동"
        return None, ""

    def _maker_body_text(analysis: dict) -> str:
        lines: list[str] = []
        dm, cm = state.get("div_meta"), state.get("ch_meta")
        div_tag = " (역방향)" if analysis.get("div_inverted") else ""
        ch_tag = " (역방향)" if analysis.get("ch_inverted") else ""
        if dm:
            lines.append(f"매수  {dm.request_item or '?'} ← {dm.hold_item or '?'}{div_tag}")
        if cm:
            lines.append(f"매도  {cm.request_item or '?'} ← {cm.hold_item or '?'}{ch_tag}")
        if analysis.get("same_currency"):
            lines.append(f"같은 화폐({analysis.get('buy_unit') or analysis.get('buy_cur') or '?'}) 왕복 — 환율 불필요")
        else:
            rate, src = _effective_chaos_rate()
            if rate and analysis.get("rate_ok"):
                lines.append(f"환율  1디 = {rate:.2f}카 ({src})")
        for n in analysis.get("notes") or []:
            if str(n).startswith("환전 골드"):
                continue      # 골드 강조 박스로 승격해서 본문에서는 뺀다
            lines.append(n)
        for w in analysis.get("warnings") or []:
            lines.append(w if str(w).startswith("⚠") else f"⚠ {w}")
        if state.get("share_status"):
            lines.append(state["share_status"])
        return "\n".join(lines) or "낚시 대기"

    def _render_maker_box(lines: list[str], color: str):
        """[낚시] 액션 박스 — 줄마다 색·굵기를 나눈 read-only tk.Text 한 판.

        lines 는 build_maker_box_view() 결과(압축된 확인 줄 포함). 각 줄은 tokenize_maker_line()
        으로 (텍스트, 태그) 토큰이 되고 태그별 전경색·글꼴은 MAKER_TEXT_TAG_STYLE 을 따른다.
        """
        for ch in box.winfo_children():
            ch.destroy()
        if not lines:
            box.pack_forget()
            return
        box_bg = "#1e293b"
        box.config(bg=box_bg, highlightbackground=color, highlightthickness=1)
        inner = tk.Frame(box, bg=box_bg)
        inner.pack(fill="x", padx=8, pady=5)
        tag_fonts = {
            "action_bold": font_act,
            "action": (fam, _fs["action"]),
            "body": font_body,
            "body_bold": (fam, _fs["body"], "bold"),
        }
        txt = tk.Text(inner, bg=box_bg, fg=MAKER_FG_MAIN, font=font_act,
                      bd=0, highlightthickness=0, padx=0, pady=0,
                      width=1, height=max(1, len(lines)), wrap="word", cursor="arrow", takefocus=0,
                      spacing1=1, spacing3=1, insertwidth=0,
                      selectbackground=box_bg, selectforeground=MAKER_FG_MAIN)
        for tag, (fg, fkey) in MAKER_TEXT_TAG_STYLE.items():
            txt.tag_configure(tag, foreground=fg, font=tag_fonts[fkey])
        for i, line in enumerate(lines):
            if i:
                txt.insert("end", "\n")
            for chunk, tag in tokenize_maker_line(line):
                txt.insert("end", chunk, tag)
        txt.config(state="disabled")
        txt.pack(fill="x")
        bind_drag(txt)
        txt.bind("<MouseWheel>", on_wheel)
        if not box.winfo_manager():
            anchor = maker_bar if maker_bar.winfo_manager() else body
            box.pack(fill="x", padx=10, pady=(2, 4), before=anchor)
        return txt

    def _fit_maker_text_height(txt, n_lines: int) -> None:
        """창 폭이 정해진 뒤 실제로 줄바꿈된 표시 줄 수를 재서 Text 높이를 맞춘다(잘림·빈칸 없이)."""
        try:
            root.update_idletasks()
            n_disp = txt.count("1.0", "end", "displaylines")
            if isinstance(n_disp, (tuple, list)):
                n_disp = n_disp[0] if n_disp else 0
            n_disp = int(n_disp or 0)
        except Exception:
            n_disp = 0
        txt.configure(height=max(1, (n_disp + 1) if n_disp else n_lines))

    def _render_maker(analysis: dict) -> None:
        state["maker_analysis"] = analysis
        color = LEVEL_COLORS.get(analysis.get("level") or "warn", MUTED)
        dot.config(fg=color)
        blines = analysis.get("banner_lines") or []
        head_line = blines[0] if blines else "낚시 분석"
        # "CH 확정: 5.0카 (벽 3,530개) | 1D=17.16카" → 제목과 둘째 줄로 나눠 좁은 폭에서도 깔끔하게
        apply_title(head_line.replace(" | ", "\n", 1), color)
        # maker_calc 의 box_lines 원본은 그대로 두고, 표시용 줄만 build_maker_box_view() 가 가공한다
        # (None 이면 banner_lines[1:] 로 폴백).
        box_lines = analysis.get("box_lines")
        view = build_maker_box_view(analysis) if box_lines is not None else build_maker_box_view(
            {**analysis, "box_lines": blines[1:]})
        txt = _render_maker_box(view, color)
        render_gold_box(format_maker_gold_box(analysis))
        body.config(text=_maker_body_text(analysis), fg=FG)
        fit_window()
        if txt is not None:
            # 창 폭이 정해진 뒤 Text 높이를 실제 줄바꿈 수에 맞추고 창 높이를 다시 맞춘다
            _fit_maker_text_height(txt, len(view))
            fit_window()

    def _maker_budgets_for(buy_cur: str | None):
        """매수 화폐에 맞는 예산 프리셋 — D는 maker_budgets · 카는 maker_budgets_ch · 엑은 maker_budgets_ex."""
        if buy_cur == CHAOS_NAME:
            return parse_budgets(settings.get("maker_budgets_ch"), maker_calc.MAKER_DEFAULT_BUDGETS_CH)
        if buy_cur == EXALTED_NAME:
            return parse_budgets(settings.get("maker_budgets_ex"), maker_calc.MAKER_DEFAULT_BUDGETS_EX)
        return parse_budgets(settings.get("maker_budgets"), maker_calc.MAKER_DEFAULT_BUDGETS)

    def _compute_maker() -> dict | None:
        if not (state.get("div_rows") or state.get("ch_rows")):
            return None
        rate, _src = _effective_chaos_rate()
        rates = state.get("rates") or {}
        manual_ex = state.get("manual_rate")
        rate_div_ex = float(manual_ex) if _pos_number(manual_ex) else rates.get("div_ex")
        rate_chaos_ex = rates.get("chaos_ex")   # 1카 = N엑
        dm = state.get("div_meta")
        buy_cur = maker_calc.maker_capture_currency(dm)[0] if dm is not None else None
        budgets = _maker_budgets_for(buy_cur)
        analysis = maker_calc.analyze_maker(
            state.get("div_rows") or [], state.get("ch_rows") or [],
            rate_chaos_per_div=rate, budgets=budgets,
            item_note=(note_var.get() or "").strip(),
            div_inverted=bool(state.get("div_inverted")),
            ch_inverted=bool(state.get("ch_inverted")),
            div_meta=state.get("div_meta"),
            ch_meta=state.get("ch_meta"),
            rate_div_ex=rate_div_ex,
            rate_chaos_per_ex=rate_chaos_ex,
            manual_buy_price=state.get("manual_buy_price"),
        )
        _render_maker(analysis)
        return analysis

    def _recompute_maker_if_ready() -> None:
        if state.get("mode") == "maker" and state.get("div_rows") and state.get("ch_rows"):
            _compute_maker()

    def _apply_manual_entry() -> None:
        """[낚시] 내 단가 입력칸 적용 — <Return>/<FocusOut> 에서 즉시 재계산. 비거나 불량이면 자동 모드."""
        raw = (manual_var.get() or "").strip()
        val = maker_calc.parse_manual_price(raw)
        prev = state.get("manual_buy_price")
        if raw and val is None:
            # 0·음수·문자가 섞이면 자동 모드로 두고 안내 (입력값은 남겨 고칠 수 있게)
            if prev is not None:
                state["manual_buy_price"] = None
                _recompute_maker_if_ready()
            _share_status("⚠ 내 단가는 0보다 큰 숫자로 입력해 주세요", "#ef4444")
            return
        if prev == val:
            return
        state["manual_buy_price"] = val
        if str(state.get("share_status") or "").startswith("⚠ 내 단가"):
            _share_status("")
        _recompute_maker_if_ready()

    def _clear_manual_price(*_args) -> None:
        """[낚시] X 버튼 — 내 단가를 비우고 즉시 자동 모드로 복귀."""
        manual_var.set("")
        if str(state.get("share_status") or "").startswith("⚠ 내 단가"):
            _share_status("")
        if state.get("manual_buy_price") is not None:
            state["manual_buy_price"] = None
            _recompute_maker_if_ready()

    manual_entry.bind("<Return>", lambda _e: _apply_manual_entry())
    manual_entry.bind("<FocusOut>", lambda _e: _apply_manual_entry())
    manual_clear_btn.config(command=_clear_manual_price)

    def render(result: dict) -> None:
        color = LEVEL_COLORS.get(result["level"], MUTED)
        dot.config(fg=color)
        best = result.get("best")
        cycles = result.get("cycles") or []
        banner_txt = result["banner"]
        u = result.get("unit") or "엑"
        if best and result.get("profit_ex") is not None and result.get("margin_pct") is not None:
            tot_txt = f"총 {best['cycle']}회 {_fmt_signed(result['profit_ex'])}{u} ({result['margin_pct']:+.1f}%)"
            if best["cycle"] > 1 and cycles:
                c0 = cycles[0]
                p0 = c0.get("step_profit_ex")
                cost0 = c0.get("step_cost_ex") or 0
                if p0 is not None and cost0 > 0:
                    m0 = p0 / cost0 * 100.0
                    # 좁은 세로 폭에서 12pt 굵은 글씨로 한 줄씩 깔끔하게
                    banner_txt = f"{banner_txt}\n1회 {_fmt_signed(p0)}{u} ({m0:+.1f}%)\n{tot_txt}"
                else:
                    banner_txt = f"{banner_txt}\n{tot_txt}"
            else:
                banner_txt = f"{banner_txt}\n{_fmt_signed(result['profit_ex'])}{u} ({result['margin_pct']:+.1f}%)"
        elif cycles:
            c0 = cycles[0]
            p0 = c0.get("step_profit_ex")
            m0 = c0.get("cum_margin_pct")
            if p0 is not None and m0 is not None:
                banner_txt = f"{banner_txt}\n{_fmt_signed(p0)}{u} ({m0:+.1f}%)"
        apply_title(banner_txt, color)
        lines = []
        bm: CaptureMeta | None = state.get("buy_meta")
        sm: CaptureMeta | None = state.get("sell_meta")
        if bm:
            lines.append(f"매수  {bm.request_item or '?'} ← {bm.hold_item or '?'}")
        if sm:
            lines.append(f"매도  {sm.request_item or '?'} ← {sm.hold_item or '?'}")
        if result.get("reason"):
            lines.append(result["reason"])
        if best:
            unit = result.get("unit") or "엑"
            # 환전 골드·1만골드당 수익은 맨 아래 작은 회색 줄에서 분리해 골드 강조 박스로 승격
            lines.append(f"{best['cycle']}바퀴 · 원가 {_fmt_amount(best['cum_cost_ex'])}{unit} → {_fmt_amount(best['cum_rev_ex'])}{unit}")
            lines.append(f"수익 = {_fmt_signed(result['profit_ex'])}{unit} ({result['margin_pct']:+.1f}%)")
            def _fmt_cycle_pct(c: dict) -> str:
                p = c.get("step_profit_ex")
                cost = c.get("step_cost_ex") or 0
                if p is not None and cost > 0:
                    return f"{c['cycle']}회 {_fmt_signed(p)}({p / cost * 100.0:+.0f}%)"
                return f"{c['cycle']}회 {_fmt_signed(p)}"

            # 회차별 요약은 항목 단위로 줄바꿈 — 좁은 폭에서 "+0.504(+5%)" 같은 항목이 중간에 찍어지지 않게
            # 단위는 줄 앞 라벨에 붙인다(줄 끝 ' (디)' 만 다음 줄로 떨어지는 현상 방지)
            cyc_items = [_fmt_cycle_pct(c) for c in result["cycles"][:5]]
            cyc_rows = _pack_join(cyc_items, "  ·  ", max(120, int(settings["window_w"]) - 20), font_body)
            lines.append(f"회차별({unit})  " + cyc_rows[0])
            lines.extend(cyc_rows[1:])
        for r in result.get("repaired_rows", []):
            lines.append(f"⚠ OCR 보정 행 {r.ratio_text} ({r.repair_kind or '보정'}) — 눈으로 확인")
        kind = render_order_box(result)
        render_gold_box(format_gold_box(result))
        body.config(text="\n".join(lines) or "결과 없음",
                    fg=MUTED if result["level"] == "stale" else (DETAIL_FG if kind == "action" else FG))
        fit_window()

    def reset_state() -> None:
        state["step"] = 0
        state["buy_rows"] = None
        state["buy_meta"] = None
        state["sell_rows"] = None
        state["sell_meta"] = None
        state["div_rows"] = None
        state["div_meta"] = None
        state["div_inverted"] = False
        state["ch_rows"] = None
        state["ch_meta"] = None
        state["ch_inverted"] = False
        state["maker_analysis"] = None
        state["waystone_result"] = None
        state["manual_buy_price"] = None
        state["div_item_name"] = ""
        state["share_status"] = ""
        state["last_ocr_snap"] = None   # 초기화 — 다음 캡처 전까지 [담기] 대상 없음 (큐 자체는 유지)
        state["captured_at"] = None
        dot.config(fg=LEVEL_COLORS["idle"])
        apply_title(_idle_title(), FG)
        age_lbl.config(text="")
        body.config(text=_idle_body(), fg=DETAIL_FG)
        _set_share_text("")
        note_var.set("")
        manual_var.set("")
        render_order_box(None)
        render_gold_box(None)
        fit_window()

    def on_sell_hotkey() -> None:
        """F3: 매도 비교. 저장된 매수가 없으면 안내, 있으면 buy를 절대 덮어쓰지 않고 매도만 캡처해 즉시 비교."""
        if state.get("mode") == "maker":
            _start_maker_capture("ch")
            return
        sell_key = settings["sell_hotkey"].upper()
        if state["buy_rows"] is None or state["buy_meta"] is None:
            reveal_for_capture()
            dot.config(fg="#eab308")
            apply_title(f"먼저 {settings['hotkey'].upper()}로 매수를 찍으세요", "#eab308")
            body.config(text=f"매수 고정({settings['hotkey'].upper()}) 없이 {sell_key} 매도 비교를 할 수 없어요.", fg=DETAIL_FG)
            render_order_box(None)
            render_gold_box(None)
            fit_window()
            return
        _start_capture("sell")

    def on_buy_hotkey() -> None:
        """F2: 언제 눌러도 매수(buy)로 새로 저장·고정 (이전 매수는 교체, 매도 결과는 비움)."""
        if state.get("mode") == "maker":
            _start_maker_capture("div")
            return
        _start_capture("buy")

    def _start_capture(mode: str) -> None:
        reveal_for_capture()
        if state["busy"]:
            return
        state["busy"] = True
        apply_title(("매수 캡처 읽는 중..." if mode == "buy" else "매도 캡처 읽는 중..."), "#eab308")
        dot.config(fg="#eab308")
        render_order_box(None)
        render_gold_box(None)
        fit_window()

        def worker():
            try:
                rows, meta, _info = capture_once(
                    save_png_fn=lambda b: maybe_save_capture(b, settings)
                )
            except Exception as err:
                err_msg = f"{type(err).__name__}: {err}"
                def on_err(msg=err_msg):
                    state["busy"] = False
                    dot.config(fg="#ef4444")
                    apply_title("캡처/OCR 실패", "#ef4444")
                    body.config(text=msg, fg="#fca5a5")
                    render_order_box(None)
                    render_gold_box(None)
                    fit_window()
                root.after(0, on_err)
                return

            def on_ok():
                state["busy"] = False
                buy_key = settings["hotkey"].upper()
                sell_key = settings["sell_hotkey"].upper()
                if not rows:
                    now_key = buy_key if mode == "buy" else sell_key
                    dot.config(fg="#eab308")
                    apply_title(f"비율창 미감지 — 다시 {now_key}", "#eab308")
                    body.config(text="시장 비율 팝업을 열고 다시 눌러 주세요.", fg=DETAIL_FG)
                    render_order_box(None)
                    render_gold_box(None)
                    fit_window()
                    return

                if mode == "buy":
                    # F2: 언제 눌러도 매수로 새로 저장·고정 (이전 매수/매도 결과는 교체·초기화)
                    state["step"] = 1
                    state["buy_rows"] = rows
                    state["buy_meta"] = meta
                    state["sell_rows"] = None
                    state["sell_meta"] = None
                    state["captured_at"] = meta.captured_at
                    state["last_ocr_snap"] = {"rows": rows, "meta": meta, "info": _info or {}}
                    vis.touch(time.time())   # 새 캡처 결과 → 자동 숨김 타이머 새로 시작
                    dot.config(fg="#38bdf8")
                    apply_title(f"매수 고정됨 · {sell_key} 매도 비교", "#38bdf8")
                    body.config(
                        text=f"매수 고정됨: {meta.request_item or '?'} ← {meta.hold_item or '?'} · {sell_key}으로 매도 비교",
                        fg=FG,
                    )
                    render_order_box(None)
                    render_gold_box(None)
                    fit_window()
                else:
                    # F3: 저장된 buy는 절대 덮어쓰지 않는다 — 새 sell만으로 즉시 evaluate (반복 누르면 또 새 sell)
                    state["step"] = 2
                    state["sell_rows"] = rows
                    state["sell_meta"] = meta
                    state["captured_at"] = meta.captured_at
                    state["last_ocr_snap"] = {"rows": rows, "meta": meta, "info": _info or {}}
                    vis.touch(time.time())   # 새 캡처 결과 → 자동 숨김 타이머 새로 시작
                    cfg = EngineConfig(
                        stock_unit_mode=settings["stock_unit_mode"],
                        trade_gold_per_cycle=int(settings["trade_gold_per_cycle"]),
                        stale_after_sec=float(settings["stale_after_sec"]),
                    )
                    eff_rates = dict(state["rates"] or {})
                    if _pos_number(state.get("manual_chaos_rate")):
                        eff_rates["div_chaos"] = float(state["manual_chaos_rate"])
                    res = evaluate(
                        state["buy_rows"],
                        state["sell_rows"],
                        state["manual_rate"],   # 수동 1디=엑 (직접 지정했을 때만 override)
                        cfg,
                        state["buy_meta"],
                        state["sell_meta"],
                        now=time.time(),
                        rates=eff_rates,
                    )
                    render(res)
            root.after(0, on_ok)

        threading.Thread(target=worker, daemon=True).start()

    def _start_maker_capture(kind: str) -> None:
        """[낚시] 캡처: kind='div' (F2 · 매수 대기 창) / 'ch' (F3 · 즉각 매도벽 창)."""
        reveal_for_capture()
        if state["busy"]:
            return
        state["busy"] = True
        apply_title(("매수 대기(F2) 캡처 읽는 중..." if kind == "div" else "즉각 매도벽(F3) 캡처 읽는 중..."), "#eab308")
        dot.config(fg="#eab308")
        _render_maker_box([], MUTED)
        render_gold_box(None)
        fit_window()

        def worker():
            try:
                rows, meta, _info = capture_once(
                    save_png_fn=lambda b: maybe_save_capture(b, settings)
                )
            except Exception as err:
                err_msg = f"{type(err).__name__}: {err}"
                def on_err(msg=err_msg):
                    state["busy"] = False
                    dot.config(fg="#ef4444")
                    apply_title("캡처/OCR 실패", "#ef4444")
                    body.config(text=msg, fg="#fca5a5")
                    _render_maker_box([], MUTED)
                    render_gold_box(None)
                    fit_window()
                root.after(0, on_err)
                return
            root.after(0, lambda: _on_maker_captured(kind, rows, meta, _info))

        threading.Thread(target=worker, daemon=True).start()

    def _on_maker_captured(kind: str, rows, meta: CaptureMeta, info: dict | None = None) -> None:
        state["busy"] = False
        hk = settings["hotkey"].upper() if kind == "div" else settings["sell_hotkey"].upper()
        if not rows:
            dot.config(fg="#eab308")
            apply_title(f"비율창 미감지 — 다시 {hk}", "#eab308")
            body.config(text="화폐 교환 창의 시장 비율 팝업을 열고 다시 눌러 주세요.", fg=DETAIL_FG)
            _render_maker_box([], MUTED)
            render_gold_box(None)
            fit_window()
            return
        cur, inverted, orient_err = maker_capture_currency(meta)
        if cur is None or inverted is None:
            # 기축 화폐를 못 찾았거나 화폐끼리 교환 창이면 저장하지 않는다 (인게임 확인)
            state["maker_analysis"] = None   # 직전 분석을 이 오캡처의 결과처럼 공유하지 않는다
            dot.config(fg="#eab308")
            apply_title(f"방향 확인 필요 — {hk}", "#eab308")
            body.config(text=f"{orient_err} {hk}는 기축 화폐(신성한/카오스/엑잘티드 오브) ↔ 템 창에서 눌러 주세요.", fg=DETAIL_FG)
            _render_maker_box([], MUTED)
            render_gold_box(None)
            fit_window()
            return
        if kind == "div":
            # 품목이 바뀐 F2 새 캡처면 내 단가(메모리 1회성)를 자동 초기화
            prev_item = state.get("div_item_name") or ""
            new_item = maker_item_name(meta)
            if prev_item and new_item and prev_item.strip() != new_item.strip():
                manual_var.set("")
                state["manual_buy_price"] = None
            state["div_item_name"] = new_item
            state["div_rows"] = rows
            state["div_meta"] = meta
            state["div_inverted"] = bool(inverted)
        else:
            state["ch_rows"] = rows
            state["ch_meta"] = meta
            state["ch_inverted"] = bool(inverted)
        state["captured_at"] = meta.captured_at or time.time()
        state["last_ocr_snap"] = {"rows": rows, "meta": meta, "info": info or {}}
        vis.touch(time.time())   # 새 캡처 결과 → 자동 숨김 타이머를 지금부터 새로 시작
        state["share_status"] = ""
        _set_share_text("")
        item_name = maker_item_name(meta)
        if not note_var.get().strip() and item_name:
            note_var.set(item_name)
        if state.get("div_rows") and state.get("ch_rows"):
            _compute_maker()
            return
        dot.config(fg="#38bdf8")
        orient_txt = " (역방향)" if inverted else ""
        if kind == "div":
            apply_title(f"F2 매수 대기 고정됨({cur}) · {settings['sell_hotkey'].upper()} 즉각 매도벽 캡처", "#38bdf8")
            body.config(text=f"매수 대기: {meta.request_item or '?'} ← {meta.hold_item or '?'}{orient_txt} · {settings['sell_hotkey'].upper()}로 즉각 매도벽(화폐 ↔ 템) 캡처", fg=FG)
        else:
            apply_title(f"F3 즉각 매도벽 고정됨({cur}) · {settings['hotkey'].upper()} 매수 대기 캡처", "#38bdf8")
            body.config(text=f"즉각 매도벽: {meta.request_item or '?'} ← {meta.hold_item or '?'}{orient_txt} · {settings['hotkey'].upper()}로 매수 대기(화폐 ↔ 템) 캡처", fg=FG)
        render_order_box(None)
        render_gold_box(None)
        fit_window()

    def _share_status(msg: str, fg: str = DETAIL_FG) -> None:
        state["share_status"] = msg
        _set_share_text(msg, fg)
        if state.get("maker_analysis"):
            body.config(text=_maker_body_text(state["maker_analysis"]), fg=FG)
            fit_window()

    def on_share() -> None:
        """[공유]: 현재 [낚시] 분석 1건을 captures.jsonl 에 JSON 1줄로 남기고 백그라운드로 커밋·푸시."""
        analysis = state.get("maker_analysis")
        if not analysis or not (state.get("div_rows") or state.get("ch_rows")):
            _share_status("공유할 캡처 없음", "#eab308")
            return
        if state.get("share_busy"):
            return
        item_note = note_var.get().strip()
        try:
            record = maker_calc.build_capture_record(analysis, item_note=item_note)
            prev_size = append_capture_record(CAPTURES_PATH, record)
        except Exception as err:
            _share_status(f"기록 실패: {type(err).__name__}: {err}", "#ef4444")
            return
        state["share_busy"] = True
        share_btn.config(text="[전송중]", state="disabled")
        _share_status("전송 중...", "#eab308")

        def worker():
            ok, committed, msg = git_share_captures(REPO_DIR, CAPTURES_REL_PATH)
            def done():
                state["share_busy"] = False
                try:
                    share_btn.config(text="[공유]", state="normal")
                except Exception:
                    pass
                if ok:
                    _share_status("✅ 전송 완료", "#22c55e")
                else:
                    if not committed:
                        rollback_capture_record(CAPTURES_PATH, prev_size)
                    _share_status(f"⚠ {msg}", "#ef4444")
            root.after(0, done)

        threading.Thread(target=worker, daemon=True).start()

    # ---- 호가창 인박스 ([담기][올리기][비우기][복사]) ----
    def _inbox_summary() -> str:
        return f"호가창 큐 {len(inbox_queue)}건"

    def _set_inbox_status(msg: str, fg: str = DETAIL_FG, ttl_ms: int | None = None) -> None:
        """인박스 상태 줄 — ttl_ms 뒤에는 기본 요약(호가창 큐 N건)으로 돌아온다."""
        inbox_status_seq[0] += 1
        seq = inbox_status_seq[0]
        inbox_lbl.config(text=msg or _inbox_summary(), fg=fg)
        if ttl_ms:
            def _restore():
                if inbox_status_seq[0] != seq:
                    return   # 그 사이 새 상태가 찍혔으면 건드리지 않는다
                inbox_lbl.config(text=_inbox_summary(), fg=MUTED)
            root.after(ttl_ms, _restore)
        fit_window()

    def _current_market_rates_text() -> str | None:
        """현재 시장 비율(환율) 한 줄 — 수동 우선, 자동 API 값. 없으면 None → 미확인."""
        return orderbook_inbox.format_market_rates(
            state.get("rates") or {},
            manual_div_ex=state.get("manual_rate"),
            manual_div_chaos=state.get("manual_chaos_rate"),
        )

    def _snapshot_from_last_ocr():
        snap_src = state.get("last_ocr_snap")
        if not snap_src:
            return None
        info = snap_src.get("info") or {}
        hints = info.get("ratios") if isinstance(info, dict) else None
        return orderbook_inbox.build_snapshot(
            snap_src.get("rows") or [], snap_src.get("meta"),
            ratio_hints=hints if isinstance(hints, list) else None,
            market_rates=_current_market_rates_text(),
        )

    def _inbox_add_source(dual) -> tuple[object, bool, str]:
        """[담기] 재료 결정 — 라이브 이중 표 캡처 우선, 없으면 직전 F2/F3 OCR 스냅샷 폴백.

        반환: (snapshot 또는 None, 두 표 모두 읽었는지, 출처 'dual'|"last_ocr"|"")
        """
        if dual is not None:
            feasible, competing, meta, _info = dual
            if feasible or competing:
                snap = orderbook_inbox.build_dual_snapshot(
                    feasible, competing, meta,
                    market_rates=_current_market_rates_text(),
                )
                return snap, bool(feasible and competing), "dual"
        snap = _snapshot_from_last_ocr()
        if snap is not None:
            return snap, False, "last_ocr"
        return None, False, ""

    def on_inbox_add() -> None:
        """[담기] (Alt+1): 화면의 호가창 호버 팝업에서 **두 표**(체결 가능 거래 + 경쟁 거래)를 직접 캡처·OCR 해 담는다.

        라이브 캡처가 안 되거나(비Windows·시험) 빈 결과면 직전 F2/F3 OCR 한 표(last_ocr_snap)로 폴백.
        같은 종목+통화쌍은 최신으로 교체, 최대 15건. 캡처·OCR 은 백그라운드 스레드(창 안 멈춤).
        """
        if state.get("inbox_add_busy"):
            return
        state["inbox_add_busy"] = True
        _set_inbox_status("호가창 두 표 읽는 중...", "#eab308")

        def worker():
            dual = None
            try:
                dual = capture_dual_once(save_png_fn=lambda b: maybe_save_capture(b, settings))
            except Exception as err:
                print(f"[v3/dual] 라이브 캡처 불가 → 직전 캡처 폴백: {type(err).__name__}: {err}", flush=True)

            def done():
                state["inbox_add_busy"] = False
                snap, both, source = _inbox_add_source(dual)
                if snap is None:
                    _set_inbox_status("담을 호가창 없음 — 화폐 교환 팝업 열고 Alt+1 (또는 F2/F3 캡처 후 담기)",
                                      "#eab308", ttl_ms=5000)
                    return
                res = inbox_queue.add(snap)
                if res.ok:
                    suffix = " · 두 표" if both else (" · 직전 캡처" if source != "dual" else "")
                    _set_inbox_status(res.message + suffix, "#22c55e", ttl_ms=2500)
                else:
                    _set_inbox_status(f"⚠ {res.reason}", "#ef4444", ttl_ms=5000)

            root.after(0, done)

        threading.Thread(target=worker, daemon=True).start()

    def on_inbox_clear() -> None:
        """[비우기]: 호가창 큐 초기화."""
        inbox_queue.clear()
        _set_inbox_status("큐 비움 (0건)", "#eab308", ttl_ms=2500)

    def _render_inbox_payload() -> tuple[str, str]:
        now_ts = time.time()
        return orderbook_inbox.serialize_inbox(inbox_queue.items(), generated_at=now_ts)

    def on_inbox_copy() -> None:
        """[복사]: 렌더링한 latest_orderbooks.md 텍스트를 클립보드로."""
        n = len(inbox_queue)
        if n == 0:
            _set_inbox_status("복사할 호가창 없음 (0건)", "#eab308", ttl_ms=3000)
            return
        md, _js = _render_inbox_payload()
        try:
            root.clipboard_clear()
            root.clipboard_append(md)
            root.update()
        except Exception as err:
            _set_inbox_status(f"⚠ 복사 실패 — {type(err).__name__}: {err}", "#ef4444", ttl_ms=5000)
            return
        _set_inbox_status(f"복사됨 ({n}건)", "#22c55e", ttl_ms=2500)

    def on_inbox_upload() -> None:
        """[올리기]: 큐 N건을 latest_orderbooks.md(+json) 로 묶어 orderbook-inbox 브랜치에 덮어쓰기 업로드.

        성공 → "N건 업로드됨" + 큐 자동 비움 · 실패 → 큐 유지 + 이유 표시.
        토큰 조회(gh CLI 포함)와 네트워크는 백그라운드 스레드에서 — Tk 가 멈추지 않는다.
        """
        if state.get("inbox_busy"):
            return
        n = len(inbox_queue)
        if n == 0:
            _set_inbox_status("올릴 호가창 없음 (0건)", "#eab308", ttl_ms=3000)
            return
        now_ts = time.time()
        md, js = orderbook_inbox.serialize_inbox(inbox_queue.items(), generated_at=now_ts)
        commit_msg = orderbook_inbox.default_commit_message(n, now_ts)
        state["inbox_busy"] = True
        inbox_upload_btn.config(text="[전송중]", state="disabled")
        _set_inbox_status(f"업로드 중... ({n}건)", "#eab308")

        def worker():
            token, src = orderbook_inbox.resolve_github_token()
            if not token:
                res = orderbook_inbox.UploadResult(ok=False, message=src)
            else:
                res = orderbook_inbox.upload_orderbooks(md, js, token=token, commit_message=commit_msg)
            def done():
                state["inbox_busy"] = False
                try:
                    inbox_upload_btn.config(text="[올리기]", state="normal")
                except Exception:
                    pass
                if res.ok:
                    inbox_queue.clear()   # 성공 시에만 큐 비움 — 실패면 그대로 유지
                    _set_inbox_status(f"{n}건 업로드됨", "#22c55e", ttl_ms=4000)
                else:
                    _set_inbox_status(f"⚠ 업로드 실패 — {res.message}", "#ef4444")
            root.after(0, done)

        threading.Thread(target=worker, daemon=True).start()

    # ---- 경로석 0.1초 판독 (Alt+4 1번 → 자동 Ctrl+C 1회 → 클립보드 1회 읽기 · 백그라운드 감시 없음) ----
    def _waystone_color(heat: str) -> str:
        if heat == "error":
            return "#ef4444"
        if heat == "zero":
            return "#94a3b8"
        if heat == "hot":
            return "#f59e0b"
        return "#22c55e"

    def render_waystone_result(res: dict) -> None:
        """Alt+4 경로석 판독 — 오버레이는 초슬림 2줄만, 상세(아이템명·규칙·주의)는 콘솔 전용."""
        lines = waystone_grader.format_overlay_compact(res)
        color = _waystone_color(res.get("heat") or "error")
        state["waystone_result"] = res
        state["captured_at"] = time.time()
        dot.config(fg=color)
        apply_title("\n".join(lines), color)
        body.config(text="", fg=DETAIL_FG)
        render_order_box(None)
        render_gold_box(None)
        _render_maker_box([], MUTED)
        fit_window()

    def on_waystone_hotkey() -> None:
        """Alt+4(또는 사용자 설정 Alt+숫자) 1번: 곧바로 Ctrl+C 1회를 자동 전송하고(눌린 Alt 는 같은
        배치 안에서 잠시 올렸다 복구), 클립보드 시퀀스 번호가 바뀌면 즉시(최대 ~0.26초) 클립보드를
        딱 1회만 읽어 경로석 가치를 판정한다. Alt 를 꾹 누른 채 숫자 키만 떼고 다시 눌러도 매번 판독.

        GGG 약관 준수 — 수동 단축키 1회 → 단일 Ctrl+C 1회 → 클립보드 1회 읽기.
        백그라운드 클립보드 폴링/감시 없음. 상세는 콘솔 로그로, 오버레이에는 2줄 압축만 표시한다.
        """
        cap = capture_clipboard_via_ctrl_c(lambda: root.clipboard_get())
        res = waystone_grader.analyze_clipboard(cap.get("text") or "")
        try:
            print(waystone_grader.format_console_detail(res), flush=True)
        except Exception:
            pass
        if cap.get("sent") and not cap.get("changed"):
            print("[v3/경로석] ⚠ 클립보드 시퀀스 변경 감지 안 됨 — 현재 클립보드로 폴백 판독", flush=True)
        elif os.name == "nt" and not cap.get("sent"):
            print("[v3/경로석] ⚠ Ctrl+C 자동 전송 실패 — 게임이 관리자 권한이면 overlay도 관리자 권한으로 실행해 주세요.", flush=True)
        reveal_for_capture()
        vis.touch(time.time())
        render_waystone_result(res)

    def set_mode(mode: str) -> None:
        """[낚시] 토글: scalp ↔ maker. 모드를 바꾸면 캡처·결과를 초기화한다."""
        mode = "maker" if mode == "maker" else "scalp"
        state["mode"] = mode
        if mode == "maker":
            mode_btn.config(text="[낚시 ✓]", fg="#22c55e")
            if not share_btn.winfo_manager():
                share_btn.pack(side="left", padx=(0, 2), after=mode_btn)
            if not maker_bar.winfo_manager():
                maker_bar.pack(fill="x", padx=10, pady=(0, 2), before=body)
        else:
            mode_btn.config(text="[낚시]", fg=MUTED)
            share_btn.pack_forget()
            maker_bar.pack_forget()
        reset_state()

    def toggle_mode() -> None:
        set_mode("scalp" if state.get("mode") == "maker" else "maker")

    mode_btn.config(command=toggle_mode)
    share_btn.config(command=on_share)
    inbox_add_btn.config(command=on_inbox_add)
    inbox_upload_btn.config(command=on_inbox_upload)
    inbox_clear_btn.config(command=on_inbox_clear)
    inbox_copy_btn.config(command=on_inbox_copy)

    def on_capture_hotkey() -> None:
        # (하위 호환) 이전 이름 — 매수 고정과 동일
        on_buy_hotkey()

    def tick_age() -> None:
        if state["captured_at"]:
            age = time.time() - state["captured_at"]
            stale = age > float(settings["stale_after_sec"])
            age_lbl.config(
                text=(f"⚠ {age:.0f}초 전" if stale else f"{age:.0f}초 전"),
                fg="#94a3b8" if stale else DETAIL_FG,
            )
            # 사냥 방해 방지: 시간 만료 숨김은 focus_sync가 hide_deadline(표시 시각 + auto_hide_sec)으로
            # 처리한다 — captured_at 경과로 판정하면 F1으로 다시 열어도 1초 안에 또 꺼지던 버그.
        root.after(1000, tick_age)

    def toggle_edit() -> None:
        set_edit_mode(not state["edit"])

    # 단축키 등록: Windows 순정 RegisterHotKey (저수준 훅 0개 → 게임 Ctrl+클릭/입력 0% 간섭!)
    # + Alt/Ctrl/Shift 조합(alt+1·alt+4 …)은 트리거 키 down 엣지 폴링을 같이 돌린다 — Alt 를 꾹 누른 채
    #   숫자 키만 떼고 다시 눌러도 매번 1회씩 즉시 발동(RegisterHotKey 는 수식어 상태가 꼬이면 놓친다).
    # 다른 OS에서는 fallback으로 keyboard(suppress=False) 사용
    hk_stop = [None]

    def _start_win_hotkey_thread(bindings: list[tuple[int, str, object]]) -> tuple[bool, list[str]]:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        WM_HOTKEY = 0x0312
        WM_QUIT = 0x0012
        ready = threading.Event()
        ok_flag = [False]
        failed_box: list[str] = []
        tid_box = [0]
        stop_edge = threading.Event()
        gate = HotkeyTriggerGate()

        def _fire(hk_key: str, cb) -> None:
            # WM_HOTKEY 와 엣지 폴링이 같은 물리 입력 1번을 두 번 발동하지 않게 최소 디바운스
            if gate.accept(hk_key):
                root.after(0, cb)

        def loop():
            tid_box[0] = kernel32.GetCurrentThreadId()
            registered = []
            callbacks = {}
            edge_bindings: list[tuple[str, object]] = []
            failed: list[str] = []
            for hid, hk_str, cb in bindings:
                parsed = parse_win_hotkey(hk_str)
                if not parsed:
                    failed.append(f"{hk_str}(형식 오류)")
                    continue
                hk_key = normalize_hotkey(hk_str)
                if hotkey_uses_edge_poll(hk_str):
                    edge_bindings.append((hk_key, (lambda c=cb, k=hk_key: _fire(k, c))))
                mods, vk = parsed
                if user32.RegisterHotKey(None, hid, mods, vk):
                    registered.append(hid)
                    callbacks[hid] = (hk_key, cb)
                else:
                    failed.append(hk_str.upper())
            if edge_bindings:
                watcher = HotkeyEdgeWatcher(edge_bindings)  # 기본 is_down: GetAsyncKeyState

                def edge_loop():
                    while not stop_edge.is_set():
                        try:
                            for cb in watcher.poll_once():
                                cb()
                        except Exception:
                            pass
                        stop_edge.wait(HOTKEY_EDGE_POLL_INTERVAL)

                threading.Thread(target=edge_loop, daemon=True).start()
            failed_box.extend(failed)
            ok_flag[0] = bool(registered) or bool(edge_bindings)
            ready.set()
            if not registered:
                return
            msg = wintypes.MSG()
            try:
                while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                    if msg.message == WM_HOTKEY and msg.wParam in callbacks:
                        hk_key, cb = callbacks[msg.wParam]
                        _fire(hk_key, cb)
            finally:
                for hid in registered:
                    user32.UnregisterHotKey(None, hid)

        t = threading.Thread(target=loop, daemon=True)
        t.start()
        ready.wait(timeout=1.0)

        def _stop():
            stop_edge.set()
            try:
                if tid_box[0]:
                    user32.PostThreadMessageW(tid_box[0], WM_QUIT, 0, 0)
            except Exception:
                pass

        hk_stop[0] = _stop
        return ok_flag[0], list(failed_box)

    def apply_hotkeys() -> None:
        if hk_stop[0]:
            try:
                hk_stop[0]()
            except Exception:
                pass
            hk_stop[0] = None
        if os.name == "nt":
            try:
                ok, failed = _start_win_hotkey_thread([
                    (1, settings["hotkey"], on_buy_hotkey),        # F2(VK 0x71) 매수 고정
                    (2, settings["edit_hotkey"], toggle_edit),
                    (3, settings["reset_hotkey"], reset_state),
                    (4, settings["exit_hotkey"], root.destroy),
                    (5, settings["toggle_hotkey"], toggle_visible),
                    (6, settings["sell_hotkey"], on_sell_hotkey),  # F3(VK 0x72) 매도 비교
                    (7, settings["inbox_add_hotkey"], on_inbox_add),        # Alt+1 호가창 담기 (MOD_ALT + VK_1 0x31)
                    (8, settings["inbox_upload_hotkey"], on_inbox_upload),  # Alt+2 호가창 묶음 올리기 (VK_2 0x32)
                    (9, settings["inbox_clear_hotkey"], on_inbox_clear),    # Alt+3 호가창 큐 비우기 (VK_3 0x33)
                    (10, settings["waystone_hotkey"], on_waystone_hotkey),  # Alt+4 경로석 판독 (VK_4 0x34)
                ])
                if failed:
                    # 등록 실패해도 크래시 없이 계속 — 기존 [v3] 로그 패턴으로 안내
                    print(f"[v3] 단축키 등록 실패: {', '.join(failed)} — 다른 프로그램이 쓰고 있으면 settings.json에서 키를 바꿔 주세요.", flush=True)
                if not ok:
                    print("[v3] 단축키를 하나도 등록하지 못했어요 — settings.json의 단축키를 확인해 주세요.", flush=True)
            except Exception as err:
                print(f"[v3] 단축키 등록 오류: {type(err).__name__}: {err}", flush=True)
        else:
            try:
                import keyboard as kb
                kb.unhook_all_hotkeys()
                kb.add_hotkey(normalize_hotkey(settings["hotkey"]), lambda: root.after(0, on_buy_hotkey), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["sell_hotkey"]), lambda: root.after(0, on_sell_hotkey), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["edit_hotkey"]), lambda: root.after(0, toggle_edit), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["reset_hotkey"]), lambda: root.after(0, reset_state), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["exit_hotkey"]), lambda: root.after(0, root.destroy), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["inbox_add_hotkey"]), lambda: root.after(0, on_inbox_add), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["inbox_upload_hotkey"]), lambda: root.after(0, on_inbox_upload), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["inbox_clear_hotkey"]), lambda: root.after(0, on_inbox_clear), suppress=False)
                kb.add_hotkey(normalize_hotkey(settings["waystone_hotkey"]), lambda: root.after(0, on_waystone_hotkey), suppress=False)
            except Exception:
                pass

    apply_hotkeys()

    def open_settings() -> None:
        """심플 설정창: 단축키 10개 + 수동 환율(선택) + 낚시 예산 + 저장 즉시 적용."""
        win = tk.Toplevel(root)
        win.title("환차익 오버레이 v3 설정")
        win.configure(bg=BG)
        win.attributes("-topmost", True)
        win.geometry("390x620")
        win.resizable(False, False)

        fields = [
            ("매수 고정 키 (F2)", "hotkey"),
            ("매도 비교 키 (F3)", "sell_hotkey"),
            ("숨김/보이기 키", "toggle_hotkey"),
            ("편집 모드 키", "edit_hotkey"),
            ("초기화 키", "reset_hotkey"),
            ("종료 키", "exit_hotkey"),
            ("호가창 담기 키 (Alt+1)", "inbox_add_hotkey"),
            ("호가창 올리기 키 (Alt+2)", "inbox_upload_hotkey"),
            ("호가창 비우기 키 (Alt+3)", "inbox_clear_hotkey"),
            ("경로석 판독 키 (Alt+4)", "waystone_hotkey"),
            ("자동 숨김(초, 0=끔)", "auto_hide_sec"),
            ("1디=엑 수동(비우면 자동)", "rate_ex_per_div"),
            ("1디=카 수동(비우면 자동)", "rate_chaos_per_div"),
            ("낚시 예산 D(쉼표, 예: 5,10,20)", "maker_budgets"),
            ("낚시 예산 카(쉼표, 예: 100,200,400)", "maker_budgets_ch"),
        ]
        vars_map: dict[str, tk.StringVar] = {}
        msg_lbl = tk.Label(win, text="", font=font, bg=BG, fg="#eab308")

        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, font=font, bg=BG, fg=FG, anchor="w").grid(
                row=i, column=0, padx=(14, 8), pady=(10 if i == 0 else 5, 4), sticky="w"
            )
            if key in ("maker_budgets", "maker_budgets_ch"):
                raw_list = settings.get(key)
                if not isinstance(raw_list, list):
                    raw_list = DEFAULT_SETTINGS.get(key) or []
                val = ",".join(str(x) for x in raw_list)
            else:
                val = "" if settings.get(key) is None else str(settings.get(key))
            var = tk.StringVar(value=val)
            vars_map[key] = var
            tk.Entry(win, textvariable=var, font=font, bg="#1f2937", fg=FG,
                     insertbackground=FG, relief="flat", width=16).grid(
                row=i, column=1, padx=(0, 14), pady=(10 if i == 0 else 5, 4), sticky="e"
            )

        only_poe_var = tk.BooleanVar(value=bool(settings.get("only_show_in_poe2", True)))
        tk.Checkbutton(win, text="PoE2 창에 있을 때만 표시 (다른 창에선 자동 숨김)", variable=only_poe_var,
                       font=font, bg=BG, fg=FG, selectcolor="#1f2937", activebackground=BG,
                       activeforeground=FG, highlightthickness=0, anchor="w").grid(
            row=len(fields), column=0, columnspan=2, padx=10, pady=(6, 2), sticky="w"
        )
        msg_lbl.grid(row=len(fields) + 1, column=0, columnspan=2, padx=14, pady=(4, 2), sticky="w")

        def save_and_apply():
            for key in HOTKEY_KEYS:
                hv = normalize_hotkey(vars_map[key].get())
                warn = validate_hotkey(hv)
                if warn:
                    msg_lbl.config(text=f"⚠ {key}: {warn}", fg="#eab308")
                    return
                settings[key] = hv
            if settings["sell_hotkey"] == settings["hotkey"]:
                msg_lbl.config(text="⚠ 매수 고정 키와 매도 비교 키는 달라야 해요.", fg="#eab308")
                return
            seen_hk: dict[str, str] = {}
            for key in HOTKEY_KEYS:
                if settings[key] in seen_hk:
                    msg_lbl.config(text=f"⚠ 단축키 중복({settings[key].upper()}): {key} 와 {seen_hk[settings[key]]} 는 달라야 해요.", fg="#eab308")
                    return
                seen_hk[settings[key]] = key
            ah_raw = vars_map["auto_hide_sec"].get().strip()
            try:
                settings["auto_hide_sec"] = max(0, int(float(ah_raw or "0")))
            except ValueError:
                msg_lbl.config(text="⚠ 자동 숨김은 숫자(초)로 입력해 주세요.", fg="#ef4444")
                return
            rv = vars_map["rate_ex_per_div"].get().strip()
            if not rv:
                settings["rate_ex_per_div"] = None
                state["manual_rate"] = None
            else:
                try:
                    rv_f = float(rv)
                    if rv_f <= 0:
                        raise ValueError
                    settings["rate_ex_per_div"] = rv_f
                    state["manual_rate"] = rv_f
                except ValueError:
                    msg_lbl.config(text="⚠ 환율은 0보다 큰 숫자로 입력해 주세요.", fg="#ef4444")
                    return
            rcv = vars_map["rate_chaos_per_div"].get().strip()
            if not rcv:
                settings["rate_chaos_per_div"] = None
                state["manual_chaos_rate"] = None
            else:
                try:
                    rcv_f = float(rcv)
                    if rcv_f <= 0:
                        raise ValueError
                    settings["rate_chaos_per_div"] = rcv_f
                    state["manual_chaos_rate"] = rcv_f
                except ValueError:
                    msg_lbl.config(text="⚠ 카오스 환율은 0보다 큰 숫자로 입력해 주세요.", fg="#ef4444")
                    return
            mb_raw = vars_map["maker_budgets"].get().strip()
            parsed_budgets = parse_budgets(mb_raw, default=[])
            if not parsed_budgets:
                msg_lbl.config(text="⚠ 낚시 예산은 쉼표로 구분한 양의 정수로 입력해 주세요(예: 5,10,20).", fg="#ef4444")
                return
            settings["maker_budgets"] = parsed_budgets
            mbc_raw = vars_map["maker_budgets_ch"].get().strip()
            parsed_ch_budgets = parse_budgets(mbc_raw, default=[])
            if not parsed_ch_budgets:
                msg_lbl.config(text="⚠ 낚시 예산 카는 쉼표로 구분한 양의 정수로 입력해 주세요(예: 100,200,400).", fg="#ef4444")
                return
            settings["maker_budgets_ch"] = parsed_ch_budgets
            settings["only_show_in_poe2"] = bool(only_poe_var.get())
            save_settings(settings)
            apply_hotkeys()
            vis.configure(only_show_in_poe2=bool(settings.get("only_show_in_poe2", True)),
                          auto_hide_sec=float(settings.get("auto_hide_sec") or 0), now=time.time())
            _sync_visibility()
            _update_rate_label()
            if state.get("mode") == "maker":
                if state.get("div_rows") and state.get("ch_rows"):
                    _compute_maker()
                elif state["step"] == 0:
                    reset_state()
            elif state["step"] == 0:
                reset_state()
            msg_lbl.config(text="✅ 저장 & 즉시 적용 완료!", fg="#22c55e")

        btns = tk.Frame(win, bg=BG)
        btns.grid(row=len(fields) + 2, column=0, columnspan=2, pady=(8, 12))
        tk.Button(btns, text="저장 & 적용", command=save_and_apply, font=font,
                  bg="#22c55e", fg="#052e16", relief="flat", padx=14, pady=4, cursor="hand2").pack(side="left", padx=6)
        tk.Button(btns, text="닫기", command=win.destroy, font=font,
                  bg="#374151", fg=FG, relief="flat", padx=14, pady=4, cursor="hand2").pack(side="left", padx=6)

    gear_btn.config(command=open_settings)

    def manual_refresh_rates() -> None:
        if _request_rate_refresh():
            rate_lbl.config(text="환율 새로고침 중...", fg=MUTED)

    refresh_btn.config(command=manual_refresh_rates)

    # 트레이 아이콘 (pystray 있을 때만)
    try:
        import pystray
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (32, 32), "#111827")
        ImageDraw.Draw(img).ellipse((8, 8, 24, 24), fill="#22c55e")
        icon = pystray.Icon("fx-overlay-v3", img, "환차익 오버레이 v3", menu=pystray.Menu(
            pystray.MenuItem("숨김/보이기", lambda: root.after(0, toggle_visible)),
            pystray.MenuItem("설정", lambda: root.after(0, open_settings)),
            pystray.MenuItem("[낚시] 모드 전환", lambda: root.after(0, toggle_mode)),
            pystray.MenuItem("편집 모드 전환", lambda: root.after(0, toggle_edit)),
            pystray.MenuItem("환율 새로고침", lambda: root.after(0, _request_rate_refresh)),
            pystray.MenuItem("초기화", lambda: root.after(0, reset_state)),
            pystray.MenuItem("종료", lambda: root.after(0, root.destroy)),
        ))
        threading.Thread(target=icon.run, daemon=True).start()
    except Exception:
        pass

    _update_rate_label()
    # 수동 1디=엑이 설정돼 있어도 나머지 쌍(1디=카, 1카=엑) 자동 환율을 위해 항상 조회한다
    _request_rate_refresh()
    root.deiconify()
    root.lift()
    fit_window()
    root.update()
    # 창이 확실히 표시된 뒤 클릭 통과 적용 (LWA_ALPHA 유지)
    set_click_through(root, enabled=True, opacity=float(settings["opacity"]))
    print(f"[v3] 창 표시 완료 ({settings['window_x']}, {settings['window_y']}) · 단축키: {settings['hotkey'].upper()} 매수 / {settings['sell_hotkey'].upper()} 매도 / 호가창 {settings['inbox_add_hotkey'].upper()}/{settings['inbox_upload_hotkey'].upper()}/{settings['inbox_clear_hotkey'].upper()} / 경로석 {settings['waystone_hotkey'].upper()} / 편집 {settings['edit_hotkey'].upper()} / 종료 {settings['exit_hotkey'].upper()}", flush=True)
    tick_age()
    focus_sync()
    _rate_refresh_tick()
    root.mainloop()


if __name__ == "__main__":
    main()
