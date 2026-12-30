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


# ---------------------------------------------------------------- DB
def connect(db_path=DB_PATH):
    con = sqlite3.connect(str(db_path))
    con.execute("PRAGMA journal_mode=WAL")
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
def fetch_hour(ts, retries=5):
    """(status, data|None, note). 429는 지수 백오프, 404는 skip."""
    url = f"{BASE}/{ts}"
    delay = 2.0
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": "poe2-price-chart/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return "ok", json.loads(r.read().decode("utf-8")), ""
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return "skip404", None, "HTTP 404 (점검/미공개 시간대)"
            if e.code == 429 and attempt < retries:
                wait = delay
                retry_after = e.headers.get("Retry-After") if e.headers else None
                if retry_after and retry_after.isdigit():
                    wait = max(wait, int(retry_after))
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


def collect(db_path=DB_PATH, start=START_TS, end=None, limit=None, log=print):
    """증분 수집. 이미 ok/skip404로 기록된 시간대는 건너뛴다(error는 재시도)."""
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
    for i, ts in enumerate(todo):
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
        if (i + 1) % 20 == 0 or i + 1 == len(todo):
            log(f"  {i+1}/{len(todo)} 시간 처리 (ok {stats['ok']}, "
                f"404 {stats['skip404']}, 오류 {stats['error']})")
        if i + 1 < len(todo):
            time.sleep(SLEEP_SEC)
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
#summary{color:#bcd} #tip{position:absolute;background:#000d;border:1px solid #555;padding:8px;border-radius:6px;pointer-events:none;display:none;font-size:13px;white-space:pre}
.chip{background:#24304a;border-radius:12px;padding:3px 10px;cursor:pointer}
#legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:#cbd5e1;margin:4px 0 6px}
#legend .lg{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
#legend .sw{display:inline-block;width:20px;height:0;border-top:3px solid #fff}
#legend .swb{display:inline-block;width:14px;height:10px;border-radius:2px}
</style></head><body>
<h2>PoE2 화폐 교환소 시간별 시세 (Conquerors of Wraeclast)</h2>
<div class="row" style="position:relative">
 <input id="search" placeholder="아이템 한글/영문 부분 검색" autocomplete="off">
 <div id="results" style="display:none;top:38px"></div>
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
<script>
let ITEMS=[], picked=[], series={}, rateSeries=[];
const $=id=>document.getElementById(id);
const fmt=(v,d=4)=>v==null?'—':(+v).toLocaleString('ko-KR',{maximumFractionDigits:d});
const kst=ts=>new Date(ts*1000).toLocaleString('ko-KR',{timeZone:'Asia/Seoul',hour12:false});
async function loadItems(){ITEMS=await(await fetch('/api/items')).json();renderFavs();}
function nameOf(id){const it=ITEMS.find(x=>x.id===id);return it?it.ko+' ('+it.en+')':id.split('/').pop();}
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
$('search').oninput=e=>{
 const q=e.target.value.trim().toLowerCase(), box=$('results');
 currentHits=[]; activeIdx=-1;
 if(!q){box.innerHTML='';box.style.display='none';return;}
 currentHits=ITEMS.filter(x=>x.ko.toLowerCase().includes(q)||x.en.toLowerCase().includes(q)||x.id.toLowerCase().includes(q)).slice(0,30);
 box.innerHTML=currentHits.map((x,i)=>`<div data-id="${x.id}" data-i="${i}">${x.ko} · ${x.en}${x.fee!=null?' · 골드 '+x.fee.toLocaleString():''}</div>`).join('');
 box.style.display=currentHits.length?'block':'none';
 box.querySelectorAll('div').forEach((d,i)=>{
  d.onmousemove=()=>{if(activeIdx!==i)setActive(i,false);};
  d.onclick=ev=>chooseHit(i,ev.altKey);
 });
 if(currentHits.length)setActive(0,false);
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
 await loadSeries();
}
let range={from:0,to:9999999999};
document.querySelectorAll('[data-days]').forEach(b=>b.onclick=async()=>{
 document.querySelectorAll('[data-days]').forEach(x=>x.classList.remove('on'));b.classList.add('on');
 const d=+b.dataset.days, now=Math.floor(Date.now()/1000);
 range=d?{from:now-d*86400,to:now}:{from:0,to:now}; await loadSeries();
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
 const L=80,R=80,T=20,B=90,PW=W-L-R,PH=H-T-B;
 const tsAll=picked.flatMap(id=>(series[id]||[]).map(r=>r.ts));
 const t0=Math.min(...tsAll),t1=Math.max(...tsAll);
 const X=ts=>L+(t1===t0?PW/2:(ts-t0)/(t1-t0)*PW);
 const vals=(arr,k)=>arr.map(r=>r[k]).filter(v=>v!=null);
 const divV=picked.flatMap(id=>vals(series[id]||[],'div'));
 const chV=vals(main,'ch');
 if($('ovExt').checked){divV.push(...vals(main,'divLow'),...vals(main,'divHigh'));}
 const scale=v=>{v=v.filter(x=>isFinite(x));if(!v.length)return[0,1];
  let lo=Math.min(...v),hi=Math.max(...v);if(lo===hi){lo-=Math.abs(lo)*0.1||1;hi+=Math.abs(hi)*0.1||1;}
  const p=(hi-lo)*0.05;return[lo-p,hi+p];};
 const [dLo,dHi]=scale(divV),[cLo,cHi]=chV.length?scale(chV):[0,1];
 const YD=v=>T+PH-(v-dLo)/(dHi-dLo)*PH, YC=v=>T+PH-(v-cLo)/(cHi-cLo)*PH;
 ctx.strokeStyle='#333';ctx.fillStyle='#9ab';ctx.font='12px sans-serif';
 for(let i=0;i<=4;i++){const y=T+PH*i/4;ctx.beginPath();ctx.moveTo(L,y);ctx.lineTo(L+PW,y);ctx.stroke();
  ctx.fillText(fmt(dHi-(dHi-dLo)*i/4),8,y+4);ctx.fillText(fmt(cHi-(cHi-cLo)*i/4,2),L+PW+8,y+4);}
 ctx.fillText('DIV 평균가',8,T-6);ctx.fillText('CH 평균가',L+PW+8,T-6);
 for(let i=0;i<=4;i++){const ts=t0+(t1-t0)*i/4;ctx.fillText(kst(ts).slice(5,16),X(ts)-30,H-B+18);}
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
$('chart').onmousemove=e=>{
 if(!geom)return;const r=e.target.getBoundingClientRect();
 const x=(e.clientX-r.left)*e.target.width/r.width;
 const ts=geom.t0+(x-geom.L)/geom.PW*(geom.t1-geom.t0);
 const row=geom.main.reduce((a,b)=>Math.abs(b.ts-ts)<Math.abs(a.ts-ts)?b:a);
 let rate=rateSeries.reduce((a,b)=>!a||Math.abs(b.ts-row.ts)<Math.abs(a.ts-row.ts)?b:a,null);
 if(rate&&Math.abs(rate.ts-row.ts)>3600)rate=null;
 const it=ITEMS.find(x=>x.id===picked[0]);
 const tip=$('tip');tip.style.display='block';
 tip.style.left=(e.pageX+14)+'px';tip.style.top=(e.pageY+10)+'px';
 tip.textContent=`${kst(row.ts)}\nCH가 ${fmt(row.ch,2)} · DIV가 ${fmt(row.div)}\n`+
  `거래량 CH ${fmt(row.volCh,0)}개 · DIV ${fmt(row.volDiv,0)}개\n`+
  `1D→CH ${rate?fmt(rate.ch,1):'—'} · 골드 수수료 ${it&&it.fee!=null?it.fee.toLocaleString():'미확인'}`;
};
$('chart').onmouseleave=()=>$('tip').style.display='none';
$('collectBtn').onclick=async()=>{
 $('collectMsg').textContent='수집 중… (순차 요청, 시간당 약 0.35초+응답시간)';
 const r=await(await fetch('/api/collect',{method:'POST'})).json();
 $('collectMsg').textContent=r.busy?'이미 수집 중입니다.':`완료: ok ${r.ok}시간, 404 ${r.skip404}, 오류 ${r.error}`;
 await loadItems(); await loadSeries();
};
function favs(){try{return JSON.parse(localStorage.getItem('poe2favs')||'[]')}catch{return[]}}
function renderFavs(){$('favs').innerHTML=favs().map(id=>`<span class="chip" data-id="${id}">${nameOf(id)}</span>`).join(' ');
 $('favs').querySelectorAll('.chip').forEach(ch=>ch.onclick=()=>pick(ch.dataset.id,false));}
$('fav').onclick=()=>{if(!picked.length)return;let f=favs();
 f=f.includes(picked[0])?f.filter(x=>x!==picked[0]):[...f,picked[0]];
 localStorage.setItem('poe2favs',JSON.stringify(f));renderFavs();};
renderLegend();
loadItems();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    dictionary = {}

    def log_message(self, *a):
        pass

    def _json(self, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif u.path == "/api/items":
            con = connect()
            ids = [r[0] for r in con.execute(
                "SELECT DISTINCT item FROM prices ORDER BY item")]
            con.close()
            out = []
            for full in ids:
                e = self.dictionary.get(short_id(full), {})
                out.append({"id": full, "en": e.get("en", short_id(full)),
                            "ko": e.get("ko", short_id(full)), "fee": e.get("fee")})
            self._json(out)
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
        else:
            self.send_error(404)

    collect_lock = threading.Lock()

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path == "/api/collect":
            if not self.collect_lock.acquire(blocking=False):
                self._json({"ok": 0, "skip404": 0, "error": 0, "rows": 0,
                            "busy": True})
                return
            try:
                stats = collect(log=lambda *a: None)
            finally:
                self.collect_lock.release()
            self._json(stats)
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
