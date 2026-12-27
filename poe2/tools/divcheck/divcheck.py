#!/usr/bin/env python3
"""화폐거래소 호가 1회 캡처 시제품.

단축키(F9)를 누른 순간 화면을 1회 캡처해 가운데 시장 비율 목록에서
비율과 재고를 읽고 결과 창에 표시한다.
자동 반복 캡처와 게임 입력은 넣지 않는다.

기준 화면: 1776x999, 요청 아이템 왼쪽, 보유 아이템 오른쪽,
비율과 재고는 가운데 팝업.

비율 방향(요청:보유 순서)은 화면 라벨로 확정하기 전까지 미확인이다.
이 시제품은 읽은 비율을 그대로 표시만 하고 방향을 임의로 정하지 않는다.
"""
import asyncio
import re
import tkinter as tk
from fractions import Fraction

# 가운데 팝업 영역 (화면 비율 기준, 실제 화면으로 조정 필요)
REGION = {"left": 0.28, "top": 0.15, "width": 0.17, "height": 0.24}
HOTKEY = "<ctrl>+s"
EXIT_HOTKEY = "<f10>"
VERSION = "0.6.2"

RATIO_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[:：]\s*(\d+(?:\.\d+)?)")
STOCK_RE = re.compile(r"재고\D*([\d,]+)|([\d,]{1,7})\s*$")


def capture_region():
    """mss로 가운데 팝업 영역을 1회 캡처해 PNG 바이트로 반환한다."""
    import mss
    import mss.tools

    with mss.mss() as sct:
        mon = sct.monitors[1]
        box = {
            "left": mon["left"] + int(mon["width"] * REGION["left"]),
            "top": mon["top"] + int(mon["height"] * REGION["top"]),
            "width": int(mon["width"] * REGION["width"]),
            "height": int(mon["height"] * REGION["height"]),
        }
        shot = sct.grab(box)
        png = mss.tools.to_png(shot.rgb, shot.size)
        try:
            import io
            from PIL import Image
            img=Image.open(io.BytesIO(png)); img=img.resize((img.width*3,img.height*3),Image.LANCZOS)
            buf=io.BytesIO(); img.save(buf,format="PNG"); return buf.getvalue()
        except Exception:
            return png


async def ocr_windows(png_bytes):
    """Windows.Media.Ocr로 한국어 OCR. 언어 팩이 없으면 예외."""
    from winrt.windows.globalization import Language
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.storage.streams import DataWriter, InMemoryRandomAccessStream

    stream = InMemoryRandomAccessStream()
    writer = DataWriter(stream)
    writer.write_bytes(png_bytes)
    await writer.store_async()
    stream.seek(0)
    decoder = await BitmapDecoder.create_async(stream)
    bitmap = await decoder.get_software_bitmap_async()
    engine = OcrEngine.try_create_from_language(Language("ko-KR"))
    if engine is None:
        raise RuntimeError("한국어 OCR 언어 팩이 없습니다")
    result = await engine.recognize_async(bitmap)
    words=[]
    for line in result.lines:
        for w in line.words:
            r=w.bounding_rect
            words.append((r.y, r.x, w.text))
    return words


def ocr_tesseract(png_bytes):
    """대체 경로: Tesseract 숫자 화이트리스트."""
    import io

    import pytesseract
    from PIL import Image

    img = Image.open(io.BytesIO(png_bytes))
    text = pytesseract.image_to_string(
        img, lang="kor+eng", config="--psm 6 -c tessedit_char_whitelist=0123456789.:,재고"
    )
    return [ln for ln in text.splitlines() if ln.strip()]


def parse_lines(lines):
    """줄마다 비율과 재고를 뽑는다. 패턴에 안 맞는 줄은 버린다."""
    rows = []
    if lines and isinstance(lines[0], tuple):
        # y좌표로 줄 묶기, x좌표로 비율/재고 열 구분
        lines_sorted=sorted(lines)
        groups=[]
        for y,x,t in lines_sorted:
            if groups and abs(y-groups[-1][0])<75: groups[-1][1].append((x,t))
            else: groups.append([y,[(x,t)]])
        text_lines=[" ".join(t for x,t in sorted(g[1])) for g in groups]
        # 헤더 줄(재고 글자 포함) 제거
        lines=[l.replace("재고","") if ":" in l else l for l in text_lines if "재고" not in l or ":" in l]
    for line in lines:
        m = RATIO_RE.search(line)
        if not m:
            continue
        left, right = m.group(1), m.group(2)
        rest = line[m.end():]
        stock = None
        sm = re.search(r"([\d,]+)", rest)
        if sm:
            stock = int(sm.group(1).replace(",", ""))
        else:
            nums=re.findall(r"[\d,]+", line)
            if len(nums)>=3: stock=int(nums[-1].replace(",",""))
        frac = Fraction(left) / Fraction(right)
        rows.append(
            {
                "raw": line.strip(),
                "ratio": f"{left}:{right}",
                "fraction": f"{frac.numerator}:{frac.denominator}",
                "stock_units": stock,
            }
        )
    if not rows:
        for line in lines:
            ns=[float(x) if "." in x else int(x) for x in re.findall(r"\d+(?:\.\d+)?", line)]
            if len(ns)>=3 and ns[0]>=1:
                rows.append({"raw":line,"ratio":f"1:{ns[1]/ns[0]:g}","fraction":f"1:{ns[1]/ns[0]:g}","stock_units":int(ns[2])})
    if not rows:
        nums=[]
        for line in lines:
            nums += [float(x) if "." in x else int(x) for x in re.findall(r"\d+(?:\.\d+)?", line)]
        # OCR이 콜론을 잃으면 숫자 열이 따로 읽힌다: 1,1,1,1,1,224,225,...
        ones=[i for i,n in enumerate(nums) if n==1]
        if len(ones)>=2:
            k=len(ones)
            vals=[n for n in nums if n>9 and not any(str(m).startswith(str(n)) and m!=n for m in nums)]
            if len(vals)>k and vals[0] in vals[1:]: vals=vals[1:]
            stocks=nums[len(nums)-len(vals):] if vals else []
            for i,v in enumerate(vals[:k]):
                rows.append({"raw":"OCR 숫자열","ratio":f"1:{v}","fraction":f"1:{v}","stock_units":stocks[i] if i<len(stocks) else None})
    return rows



def calc_arbitrage(buy_price, sell_price, exchange_rate, qty, gold_per=0):
    """buy_price: 품목 1개 매수 통화량, sell_price: 품목 1개 매도 통화량,
    exchange_rate: 매도 통화 1개 = 매수 통화 몇 개"""
    cost = buy_price * qty
    revenue = sell_price * qty * exchange_rate
    profit = revenue - cost
    return {"cost": cost, "revenue": revenue, "profit": profit,
            "margin": profit / cost * 100 if cost else 0, "gold": gold_per * qty}

def show_result(rows, error=None):
    root = tk.Tk()
    root.title(f"호가 읽기 v{VERSION} | F9 캡처 | F10 종료")
    root.attributes("-topmost", True)
    if error:
        text = f"읽기 실패: {error}"
    elif not rows:
        text = "비율 줄을 찾지 못했습니다. 영역 좌표 조정이 필요합니다."
    else:
        lines = ["비율\t기약분수 단위\t재고(거래 단위)"]
        for r in rows:
            stock = r["stock_units"] if r["stock_units"] is not None else "미확인"
            lines.append(f"{r['ratio']}\t{r['fraction']}\t{stock}")
        lines.append("")
        lines.append("비율 방향은 화면 라벨 확정 전까지 미확인입니다.")
        text = "\n".join(lines)
    tk.Label(root, text=text, justify="left", font=("Malgun Gothic", 11)).pack(padx=16, pady=12)
    tk.Button(root, text="종료 (F10)", command=root.destroy).pack(pady=8)
    # 차익 계산 입력
    frame=tk.Frame(root); frame.pack(padx=16,pady=8)
    labels=["매수 단가","매도 단가","환율(매도통화1=매수통화)","수량","골드/개"]
    entries=[]
    for i,lab in enumerate(labels):
        tk.Label(frame,text=lab).grid(row=i,column=0,sticky="e")
        e=tk.Entry(frame,width=14); e.grid(row=i,column=1); entries.append(e)
    result=tk.Label(root,text="",justify="left",font=("Malgun Gothic",11)); result.pack(padx=16,pady=8)
    def do_calc():
        try:
            vals=[float(e.get() or 0) for e in entries]
            r=calc_arbitrage(vals[0],vals[1],vals[2],vals[3],vals[4])
            result.config(text=f"비용 {r['cost']:.1f} / 매출 {r['revenue']:.1f} / 이익 {r['profit']:.1f} ({r['margin']:.1f}%) / 골드 {r['gold']:.0f}" + ("\n차익 아님" if r['profit']<=0 else ""))
        except Exception as ex:
            result.config(text=f"입력 오류: {ex}")
    tk.Button(root,text="차익 계산",command=do_calc).pack(pady=4)
    root.mainloop()


def run_once():
    try:
        png = capture_region()
        try:
            lines = asyncio.run(ocr_windows(png))
        except Exception:
            lines = ocr_tesseract(png)
        open("last_capture.png","wb").write(png)
        print(lines); return parse_lines(lines)
    except Exception as e:
        print("캡처 실패:", e); return []



def fetch_rate():
    try:
        import json, urllib.request, urllib.parse
        q=urllib.parse.urlencode({"league":"Conquerors of Wraeclast","type":"Currency"})
        req=urllib.request.Request(f"https://poe.ninja/poe2/api/economy/exchange/current/overview?{q}",headers={"User-Agent":"divcheck"})
        data=json.load(urllib.request.urlopen(req,timeout=5))
        for line in data.get("lines",[]):
            if line.get("id")=="exalted":
                return round(line.get("maxVolumeRate",340))
    except Exception:
        pass
    return 340

def main():
    import queue, threading
    from pynput import keyboard
    q=queue.Queue(); captures=[]; last=[None]
    root=tk.Tk(); root.configure(bg="#0f172a"); root.overrideredirect(True); root.attributes("-alpha",0.92); root.title(f"호가 읽기 v{VERSION} | F9 캡처 | F10 종료"); root.attributes("-topmost",True)
    label=tk.Label(root,text="매수 화면에서 F9, 매도 화면에서 F9를 누르세요.",justify="left",font=("Malgun Gothic",12),bg="#0f172a",fg="#e2e8f0")
    label.pack(padx=16,pady=12)
    close_btn=tk.Button(root,text="×",command=root.destroy,bg="#0f172a",fg="#e2e8f0",bd=0,font=("Malgun Gothic",14))
    close_btn.place(relx=1.0,x=-6,y=2,anchor="ne")
    drag=[0,0]
    def start_drag(e): drag[0],drag[1]=e.x,e.y
    def do_drag(e): root.geometry(f"+{root.winfo_x()+e.x-drag[0]}+{root.winfo_y()+e.y-drag[1]}")
    root.bind("<Button-1>",start_drag); root.bind("<B1-Motion>",do_drag)
    tk.Label(root,text="환율(디바인1=엑잘)",bg="#0f172a",fg="#94a3b8").pack()
    rate_entry=tk.Entry(root,width=14); rate_entry.insert(0,str(fetch_rate())); rate_entry.pack()
    recalc=lambda *_: None
    def poll():
        try:
            rows=q.get_nowait()
            captures.append(rows)
            txt=f"캡처 {len(captures)}회: " + ", ".join(f"{r['ratio']} 재고{r['stock_units']}" for r in rows[:3])
            if len(captures)>=2:
                buy=float(captures[0][0]['ratio'].split(':')[1]); sell=float(captures[1][0]['ratio'].split(':')[1])
                rate=float(rate_entry.get() or 340)
                r=calc_arbitrage(buy,1/sell,rate,sell)
                txt+=f"\n매수 1:{buy:g} / 매도 1:{sell:g} / 환율 {rate:g}"
                txt+=f"\n{sell:g}개 비용 {r['cost']:.0f} / 매출 {r['revenue']:.0f} / 이익 {r['profit']:.0f} ({r['margin']:.1f}%)"
                if r['profit']<=0: txt+="\n차익 아님"
                last[0]=(buy,sell,captures[0][0]['stock_units'],captures[1][0]['stock_units'],captures[0],captures[1]); captures.clear(); root.after(10,recalc)
            label.config(text=txt)
        except queue.Empty: pass
        root.after(200,poll)
    def on_f9():
        threading.Thread(target=lambda: q.put(run_once()),daemon=True).start()
    def _recalc(*_):
        if last[0]:
            buy,sell,bs,ss=last[0][:4] if len(last[0])>2 else (*last[0],None,None); rate=float(rate_entry.get() or 340)
            r=calc_arbitrage(buy,1/sell,rate,sell)
            cycles=0; cycle_profits=[]
            if len(last[0])>4:
                buy_rows=[(float(r['ratio'].split(':')[1]),r['stock_units'] or 0) for r in last[0][4]]
                sell_rows=[(float(r['ratio'].split(':')[1]),r['stock_units'] or 0) for r in last[0][5]]
                # 매도 재고 단위만큼 사이클, 매수 비용은 호가 깊이 평균
                total_sell_units=sell_rows[0][1] if sell_rows else 0
                sell_prices=[]
                for price,units in sell_rows: sell_prices += [price]*units
                for c in range(1,total_sell_units+1):
                    need=sum(sell_prices[:c]); cost=0; rem=need
                    for price,units in buy_rows:
                        take=min(rem,units); cost+=take*price; rem-=take
                        if rem<=0: break
                    if rem>0 or c*rate-cost<=0: break
                    cycles=c; cycle_profits.append((c*rate-cost)/cost*100 if cost else 0)
            warn="\n"+" / ".join(f"{i+1}회 {v:.0f}%" for i,v in enumerate(cycle_profits))+f" / 골드 약 {r['cost']*120:,.0f}" if cycle_profits else "\n한 사이클 불가" if cycles else "\n한 사이클 불가"
            label.config(text=f"매수 1:{buy:g} 재고{bs} / 매도 1:{sell:g} 재고{ss} / 환율 {rate:g}\n{sell:g}개 비용 {r['cost']:.0f} / 매출 {r['revenue']:.0f} / 이익 {r['profit']:.0f} ({r['margin']:.1f}%){warn}")
    recalc=_recalc
    rate_entry.bind("<KeyRelease>",recalc)
    def swap():
        if last[0]: last[0]=(last[0][1],last[0][0],last[0][3],last[0][2]) if len(last[0])>2 else (last[0][1],last[0][0]); recalc()
    tk.Button(root,text="매수/매도 바꾸기",command=swap).pack(pady=4)
    expanded=[True]
    def toggle():
        expanded[0]=not expanded[0]
        for w in [label,rate_entry]:
            w.pack() if expanded[0] else w.pack_forget()
    menu_btn=tk.Button(root,text="메뉴",command=toggle,bg="#38bdf8",fg="#0f172a",bd=0,font=("Malgun Gothic",11,"bold"),padx=14,pady=4)
    menu_btn.pack(pady=6)
    try:
        import keyboard as kb
        kb.add_hotkey("ctrl+s",on_f9,suppress=True)
        kb.add_hotkey("f10",lambda: root.after(0,root.destroy),suppress=True)
        listener=None
    except Exception:
        listener=keyboard.GlobalHotKeys({HOTKEY:on_f9,"<f10>":lambda: root.after(0,root.destroy)})
        listener.start()
    poll(); root.mainloop()

if __name__ == "__main__":
    main()
