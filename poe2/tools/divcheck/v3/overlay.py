"""환차익 오버레이 v3 — 셰리 껍데기/엔진 + 톰 v2.0.1 검증 OCR + 품목명/방향 자동 차단.

실행 (Windows):
  pip install mss pillow winrt-Windows.Media.Ocr winrt-Windows.Graphics.Imaging winrt-Windows.Storage.Streams winrt-Windows.Globalization keyboard pystray
  python overlay.py

단축키 (settings.json에서 변경 가능 — Ctrl 충돌 0% 펑션키 기본):
  F9           1회 캡처 (1/2 매수 → 2/2 매도 자동 판정)
  F8           편집 모드 전환 (기본 클릭 통과)
  F7           초기화
  F10          종료
"""

from __future__ import annotations

import json
import os
import threading
import time

from engine import CaptureMeta, EngineConfig, Row, evaluate
from ocr_bridge import capture_once, fetch_currency_rates

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")
CAPTURE_PATH = os.path.join(BASE_DIR, "last_capture.png")

DEFAULT_SETTINGS = {
    "hotkey": "alt+1",
    "toggle_hotkey": "f6",
    "edit_hotkey": "f8",
    "reset_hotkey": "f7",
    "exit_hotkey": "f10",
    "auto_hide_sec": 60,
    "opacity": 0.94,
    "font_family": "Malgun Gothic",
    "font_size": 10,
    "window_x": 20,
    "window_y": 20,
    "window_w": 450,
    "save_last_capture": False,
    "stock_unit_mode": "tom_v201",
    "trade_gold_per_cycle": 0,
    "stale_after_sec": 60.0,
    "rate_ex_per_div": None,   # 1디=엑 수동값(직접 지정할 때만 override). None이면 자동 환율(3쌍) 사용, 실패 시 경고 표시
}

LEVEL_COLORS = {
    "go": "#22c55e",
    "warn": "#eab308",
    "pass": "#ef4444",
    "blocked": "#ef4444",
    "stale": "#64748b",
    "idle": "#64748b",
}


def load_settings(path: str = SETTINGS_PATH) -> dict:
    s = dict(DEFAULT_SETTINGS)
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                saved = json.load(f)
            if isinstance(saved, dict):
                s.update(saved)
        except Exception:
            pass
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


def validate_hotkey(hotkey: str) -> str | None:
    """단독 영문·숫자 키는 게임 입력을 가로챌 수 있어 경고한다."""
    h = (hotkey or "").strip().lower()
    if not h:
        return "단축키가 비어 있어요."
    if len(h) == 1 and h.isalnum():
        return "단독 글자 키는 게임 중 입력을 가로챌 수 있어요. 조합키를 권해요."
    return None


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
    font = (settings["font_family"], int(settings["font_size"]))
    font_b = (settings["font_family"], int(settings["font_size"]) + 3, "bold")

    root = tk.Tk()
    root.configure(bg=BG)
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", float(settings["opacity"]))
    root.geometry(f"{settings['window_w']}x172+{settings['window_x']}+{settings['window_y']}")
    root.title("환차익 오버레이 v3")

    state: dict = {
        "edit": False,
        "hidden": False,
        "step": 0,           # 0=대기(매수 대기), 1=매수 완료(매도 대기), 2=결과 표시
        "buy_rows": None,
        "buy_meta": None,
        "sell_rows": None,
        "sell_meta": None,
        "captured_at": None,
        "rates": {},         # API 자동 환율 3쌍 (div_ex / div_chaos / chaos_ex)
        "manual_rate": settings.get("rate_ex_per_div"),  # 사용자가 직접 지정했을 때만 div↔ex override
        "rate_msg": "조회 중...",
        "busy": False,
    }

    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=10, pady=(8, 2))
    dot = tk.Label(header, text="●", font=font_b, bg=BG, fg=LEVEL_COLORS["idle"])
    dot.pack(side="left")
    title = tk.Label(header, text=f"대기 중 ({settings['hotkey'].upper()})", font=font_b, bg=BG, fg=FG, anchor="w")
    title.pack(side="left", padx=(6, 0))
    edit_badge = tk.Label(header, text="", font=font, bg=BG, fg="#fed7aa", padx=6)
    edit_badge.pack(side="left", padx=(8, 0))
    age_lbl = tk.Label(header, text="", font=font, bg=BG, fg=MUTED)
    age_lbl.pack(side="right")
    gear_btn = tk.Button(header, text="⚙", font=font, bg=BG, fg=MUTED,
                         activebackground="#1f2937", activeforeground=FG,
                         relief="flat", bd=0, padx=4, cursor="hand2")
    gear_btn.pack(side="right", padx=(0, 4))

    body = tk.Label(
        root,
        text=f"캡처 {settings['hotkey']} · 편집 {settings['edit_hotkey']} · 초기화 {settings['reset_hotkey']} · 종료 {settings['exit_hotkey']}",
        font=font, bg=BG, fg=MUTED, anchor="w", justify="left", wraplength=430,
    )
    body.pack(fill="x", padx=10, pady=(2, 4))

    rate_lbl = tk.Label(root, text="", font=(settings["font_family"], max(8, int(settings["font_size"]) - 1)),
                        bg=BG, fg=MUTED, anchor="w")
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
    for w in (root, header, title, body, rate_lbl):
        w.bind("<Button-1>", on_press)
        w.bind("<B1-Motion>", on_drag)
        w.bind("<ButtonRelease-1>", on_release)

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
        if _pos_number(rates.get("div_chaos")):
            parts.append(f"1디 = {float(rates['div_chaos']):g}카")
        if _pos_number(rates.get("chaos_ex")):
            parts.append(f"1카 = {float(rates['chaos_ex']):g}엑")
        msg = state.get("rate_msg") or ""
        if parts and rates:
            rate_lbl.config(text=f"{' · '.join(parts)} ({msg})", fg=MUTED)
        elif parts:
            rate_lbl.config(text=f"{' · '.join(parts)} · ⚠ 자동 환율 미확정 ({msg})", fg="#eab308")
        else:
            rate_lbl.config(text=f"⚠ 환율 미확정 ({msg}) — settings.json 또는 재조회 필요", fg="#eab308")

    def _fetch_rate_bg() -> None:
        rates, msg = fetch_currency_rates()
        def apply():
            # 실패 시 옛 자동 환율을 남기지 않는다(조용한 폴백 금지)
            state["rates"] = rates if rates else {}
            state["rate_msg"] = msg
            _update_rate_label()
        root.after(0, apply)

    def set_hidden(hide: bool) -> None:
        state["hidden"] = hide
        if hide:
            root.withdraw()
        else:
            root.deiconify()
            root.lift()
            root.update()
            set_click_through(root, enabled=not state["edit"], opacity=float(settings["opacity"]))

    def toggle_visible() -> None:
        set_hidden(not state["hidden"])

    def set_edit_mode(on: bool) -> None:
        if on and state["hidden"]:
            set_hidden(False)
        state["edit"] = on
        edit_badge.config(text="편집 모드" if on else "", bg="#7c2d12" if on else BG)
        set_click_through(root, enabled=not on, opacity=float(settings["opacity"]))

    def render(result: dict) -> None:
        color = LEVEL_COLORS.get(result["level"], MUTED)
        dot.config(fg=color)
        title.config(text=result["banner"], fg=color)
        lines = []
        bm: CaptureMeta | None = state.get("buy_meta")
        sm: CaptureMeta | None = state.get("sell_meta")
        if bm and sm:
            lines.append(f"매수: {bm.request_item or '?'} ← {bm.hold_item or '?'}  |  매도: {sm.request_item or '?'} ← {sm.hold_item or '?'}")
        if result.get("reason"):
            lines.append(result["reason"])
        best = result.get("best")
        if best:
            unit = result.get("unit") or "엑"
            gold = result.get("gold")
            gpd = result.get("gold_per_div")
            if gold is None:
                gold_txt = "환전 골드 — (미추정)"
            else:
                gold_txt = f"골드 {gold:,.0f}"
                notes = []
                if result.get("round_trip"):
                    notes.append("환전 0")
                elif gpd is not None:
                    notes.append(f"1디≈{gpd / 10000:.1f}만")
                if notes:
                    gold_txt += f" ({', '.join(notes)})"
            lines.append(
                f"{best['cycle']}바퀴 · 원가 {_fmt_amount(best['cum_cost_ex'])}{unit} → {_fmt_amount(best['cum_rev_ex'])}{unit} "
                f"= {_fmt_signed(result['profit_ex'])}{unit} ({result['margin_pct']:+.1f}%) · {gold_txt}"
            )
            lines.append("회차별: " + " | ".join(
                f"{c['cycle']}회 {_fmt_signed(c['step_profit_ex'])}" for c in result["cycles"][:5]) + f" {unit}")
        for r in result.get("repaired_rows", []):
            lines.append(f"⚠ OCR 보정 행 {r.ratio_text} ({r.repair_kind or '보정'}) — 눈으로 확인")
        body.config(text="\n".join(lines) or "결과 없음",
                    fg=MUTED if result["level"] == "stale" else FG)

    def reset_state() -> None:
        state["step"] = 0
        state["buy_rows"] = None
        state["buy_meta"] = None
        state["sell_rows"] = None
        state["sell_meta"] = None
        state["captured_at"] = None
        dot.config(fg=LEVEL_COLORS["idle"])
        title.config(text=f"대기 중 ({settings['hotkey'].upper()})", fg=FG)
        age_lbl.config(text="")
        body.config(
            text=f"캡처 {settings['hotkey']} · 편집 {settings['edit_hotkey']} · 초기화 {settings['reset_hotkey']} · 종료 {settings['exit_hotkey']}",
            fg=MUTED,
        )

    def on_capture_hotkey() -> None:
        if state["hidden"]:
            set_hidden(False)
        if state["busy"]:
            return
        state["busy"] = True
        title.config(text="캡처 읽는 중...", fg="#eab308")
        dot.config(fg="#eab308")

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
                    title.config(text="캡처/OCR 실패", fg="#ef4444")
                    body.config(text=msg, fg="#fca5a5")
                root.after(0, on_err)
                return

            def on_ok():
                state["busy"] = False
                if not rows:
                    dot.config(fg="#eab308")
                    title.config(text=f"비율창 미감지 — 다시 {settings['hotkey'].upper()}", fg="#eab308")
                    body.config(text="시장 비율 팝업을 열고 다시 눌러 주세요.", fg=MUTED)
                    return

                if state["step"] in (0, 2):
                    state["step"] = 1
                    state["buy_rows"] = rows
                    state["buy_meta"] = meta
                    state["sell_rows"] = None
                    state["sell_meta"] = None
                    state["captured_at"] = meta.captured_at
                    dot.config(fg="#38bdf8")
                    title.config(text=f"1/2 매수 완료 → 매도 {settings['hotkey'].upper()}", fg="#38bdf8")
                    body.config(
                        text=f"읽힌 품목: {meta.request_item or '?'} ← {meta.hold_item or '?'} ({len(rows)}줄)",
                        fg=FG,
                    )
                else:
                    state["step"] = 2
                    state["sell_rows"] = rows
                    state["sell_meta"] = meta
                    state["captured_at"] = meta.captured_at
                    cfg = EngineConfig(
                        stock_unit_mode=settings["stock_unit_mode"],
                        trade_gold_per_cycle=int(settings["trade_gold_per_cycle"]),
                        stale_after_sec=float(settings["stale_after_sec"]),
                    )
                    res = evaluate(
                        state["buy_rows"],
                        state["sell_rows"],
                        state["manual_rate"],   # 수동 1디=엑 (직접 지정했을 때만 override)
                        cfg,
                        state["buy_meta"],
                        state["sell_meta"],
                        now=time.time(),
                        rates=state["rates"],
                    )
                    render(res)
            root.after(0, on_ok)

        threading.Thread(target=worker, daemon=True).start()

    def tick_age() -> None:
        if state["captured_at"]:
            age = time.time() - state["captured_at"]
            stale = age > float(settings["stale_after_sec"])
            age_lbl.config(
                text=f"가격 {age:.0f}초 전" + (" · 오래됨" if stale else ""),
                fg="#64748b" if stale else MUTED,
            )
            # 사냥 방해 방지: 편집 모드가 아니고 auto_hide_sec 초과 시 자동 숨김 (Alt+1 / F6으로 즉시 복귀)
            ah = float(settings.get("auto_hide_sec") or 0)
            if ah > 0 and not state["edit"] and not state["hidden"] and age >= ah:
                set_hidden(True)
        root.after(1000, tick_age)

    def toggle_edit() -> None:
        set_edit_mode(not state["edit"])

    # 단축키 등록: Windows 순정 RegisterHotKey (저수준 훅 0개 → 게임 Ctrl+클릭/입력 0% 간섭!)
    # 다른 OS에서는 fallback으로 keyboard(suppress=False) 사용
    def _parse_win_hotkey(hk: str) -> tuple[int, int] | None:
        MOD_ALT, MOD_CONTROL, MOD_SHIFT = 0x0001, 0x0002, 0x0004
        MOD_NOREPEAT = 0x4000
        parts = [p.strip().lower() for p in (hk or "").split("+") if p.strip()]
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
                    vk = 0x6F + fn  # VK_F1 = 0x70
        return (mods, vk) if vk is not None else None

    hk_stop = [None]

    def _start_win_hotkey_thread(bindings: list[tuple[int, str, object]]) -> bool:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        WM_HOTKEY = 0x0312
        WM_QUIT = 0x0012
        ready = threading.Event()
        ok_flag = [False]
        tid_box = [0]

        def loop():
            tid_box[0] = kernel32.GetCurrentThreadId()
            registered = []
            callbacks = {}
            for hid, hk_str, cb in bindings:
                parsed = _parse_win_hotkey(hk_str)
                if not parsed:
                    continue
                mods, vk = parsed
                if user32.RegisterHotKey(None, hid, mods, vk):
                    registered.append(hid)
                    callbacks[hid] = cb
            ok_flag[0] = bool(registered)
            ready.set()
            if not registered:
                return
            msg = wintypes.MSG()
            try:
                while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                    if msg.message == WM_HOTKEY and msg.wParam in callbacks:
                        root.after(0, callbacks[msg.wParam])
            finally:
                for hid in registered:
                    user32.UnregisterHotKey(None, hid)

        t = threading.Thread(target=loop, daemon=True)
        t.start()
        ready.wait(timeout=1.0)
        hk_stop[0] = lambda: (user32.PostThreadMessageW(tid_box[0], WM_QUIT, 0, 0) if tid_box[0] else None)
        return ok_flag[0]

    def apply_hotkeys() -> None:
        if hk_stop[0]:
            try:
                hk_stop[0]()
            except Exception:
                pass
            hk_stop[0] = None
        if os.name == "nt":
            try:
                _start_win_hotkey_thread([
                    (1, settings["hotkey"], on_capture_hotkey),
                    (2, settings["edit_hotkey"], toggle_edit),
                    (3, settings["reset_hotkey"], reset_state),
                    (4, settings["exit_hotkey"], root.destroy),
                    (5, settings["toggle_hotkey"], toggle_visible),
                ])
            except Exception:
                pass
        else:
            try:
                import keyboard as kb
                kb.unhook_all_hotkeys()
                kb.add_hotkey(settings["hotkey"], lambda: root.after(0, on_capture_hotkey), suppress=False)
                kb.add_hotkey(settings["edit_hotkey"], lambda: root.after(0, toggle_edit), suppress=False)
                kb.add_hotkey(settings["reset_hotkey"], lambda: root.after(0, reset_state), suppress=False)
                kb.add_hotkey(settings["exit_hotkey"], lambda: root.after(0, root.destroy), suppress=False)
            except Exception:
                pass

    apply_hotkeys()

    def open_settings() -> None:
        """심플 설정창: 단축키 4개 + 수동 환율(선택) + 저장 즉시 적용."""
        win = tk.Toplevel(root)
        win.title("환차익 오버레이 v3 설정")
        win.configure(bg=BG)
        win.attributes("-topmost", True)
        win.geometry("390x315")
        win.resizable(False, False)

        fields = [
            ("캡처 단축키", "hotkey"),
            ("숨김/보이기 키", "toggle_hotkey"),
            ("편집 모드 키", "edit_hotkey"),
            ("초기화 키", "reset_hotkey"),
            ("종료 키", "exit_hotkey"),
            ("자동 숨김(초, 0=끔)", "auto_hide_sec"),
            ("1디=엑 수동(비우면 자동)", "rate_ex_per_div"),
        ]
        vars_map: dict[str, tk.StringVar] = {}
        msg_lbl = tk.Label(win, text="", font=font, bg=BG, fg="#eab308")

        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, font=font, bg=BG, fg=FG, anchor="w").grid(
                row=i, column=0, padx=(14, 8), pady=(10 if i == 0 else 5, 4), sticky="w"
            )
            val = "" if settings.get(key) is None else str(settings.get(key))
            var = tk.StringVar(value=val)
            vars_map[key] = var
            tk.Entry(win, textvariable=var, font=font, bg="#1f2937", fg=FG,
                     insertbackground=FG, relief="flat", width=16).grid(
                row=i, column=1, padx=(0, 14), pady=(10 if i == 0 else 5, 4), sticky="e"
            )

        msg_lbl.grid(row=len(fields), column=0, columnspan=2, padx=14, pady=(4, 2), sticky="w")

        def save_and_apply():
            for key in ("hotkey", "toggle_hotkey", "edit_hotkey", "reset_hotkey", "exit_hotkey"):
                hv = vars_map[key].get().strip().lower()
                warn = validate_hotkey(hv)
                if warn:
                    msg_lbl.config(text=f"⚠ {key}: {warn}", fg="#eab308")
                    return
                settings[key] = hv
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
            save_settings(settings)
            apply_hotkeys()
            _update_rate_label()
            if state["step"] == 0:
                reset_state()
            msg_lbl.config(text="✅ 저장 & 즉시 적용 완료!", fg="#22c55e")

        btns = tk.Frame(win, bg=BG)
        btns.grid(row=len(fields) + 1, column=0, columnspan=2, pady=(8, 12))
        tk.Button(btns, text="저장 & 적용", command=save_and_apply, font=font,
                  bg="#22c55e", fg="#052e16", relief="flat", padx=14, pady=4, cursor="hand2").pack(side="left", padx=6)
        tk.Button(btns, text="닫기", command=win.destroy, font=font,
                  bg="#374151", fg=FG, relief="flat", padx=14, pady=4, cursor="hand2").pack(side="left", padx=6)

    gear_btn.config(command=open_settings)

    # 트레이 아이콘 (pystray 있을 때만)
    try:
        import pystray
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (32, 32), "#111827")
        ImageDraw.Draw(img).ellipse((8, 8, 24, 24), fill="#22c55e")
        icon = pystray.Icon("fx-overlay-v3", img, "환차익 오버레이 v3", menu=pystray.Menu(
            pystray.MenuItem("숨김/보이기", lambda: root.after(0, toggle_visible)),
            pystray.MenuItem("설정", lambda: root.after(0, open_settings)),
            pystray.MenuItem("편집 모드 전환", lambda: root.after(0, toggle_edit)),
            pystray.MenuItem("환율 새로고침", lambda: threading.Thread(target=_fetch_rate_bg, daemon=True).start()),
            pystray.MenuItem("초기화", lambda: root.after(0, reset_state)),
            pystray.MenuItem("종료", lambda: root.after(0, root.destroy)),
        ))
        threading.Thread(target=icon.run, daemon=True).start()
    except Exception:
        pass

    _update_rate_label()
    # 수동 1디=엑이 설정돼 있어도 나머지 쌍(1디=카, 1카=엑) 자동 환율을 위해 항상 조회한다
    threading.Thread(target=_fetch_rate_bg, daemon=True).start()
    root.deiconify()
    root.lift()
    root.update()
    # 창이 확실히 표시된 뒤 클릭 통과 적용 (LWA_ALPHA 유지)
    set_click_through(root, enabled=True, opacity=float(settings["opacity"]))
    print(f"[v3] 창 표시 완료 ({settings['window_x']}, {settings['window_y']}) · 단축키: {settings['hotkey'].upper()} / 편집 {settings['edit_hotkey'].upper()} / 종료 {settings['exit_hotkey'].upper()}", flush=True)
    tick_age()
    root.mainloop()


if __name__ == "__main__":
    main()
