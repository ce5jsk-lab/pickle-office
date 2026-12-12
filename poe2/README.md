# 🏹 PoE2 1.0 린치 HC 스타터 — 파일 내려받기

| 파일 | 내용 |
| --- | --- |
| [`poe2-1.0-lich-hc.filter`](poe2-1.0-lich-hc.filter) | 위치 → 리치 카오스 DoT(ED + Contagion + Decay/Soul Extraction) 하드코어 스타터 필터 · **v1.1** · 13,933 bytes · ASCII — 2026-12-12 BaseType/Class 1.0 명칭 전수 검증(불러오기 실패 수정) |
| [`poe2-1.0-lich-hc-guide.md`](poe2-1.0-lich-hc-guide.md) | 같은 빌드의 **1.0 정식 오픈 기준 가이드** — 스킬·보조 젬·전직·호신부·지역명을 **인게임 한국어 명칭**으로 정리(액트별 진행·젬 링크·방어·필터 설계 근거·미확인 항목) |
| [`poe2-1.0-lich-hc.build`](poe2-1.0-lich-hc.build) | 같은 빌드의 **인게임 빌드 플래너 파일** — GGG 공식 `.build` 규격(JSON). 패시브 항목 101개(전직 8 · 초반 46 · 엔드게임 전용 47, 초반 43개는 엔드게임에도 유지 → 엔드게임 90포인트), 스킬 7링크, 장비 13칸 안내를 한국어 툴팁으로. **1~44레벨 초반용 / 45레벨 리스펙 이후 엔드게임용**을 `level_interval`로 분리 · 2026-12-12 인게임 불러오기 실패 수정(`Flask2` → `Flask1` + `slot_x: 1`) |

- 받는 주소(브라우저에서 열어도 됨):
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.filter>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc-guide.md>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.build>

## PC에 바로 받기 (Windows PowerShell)

**한 줄로 두 파일 모두** — 필터는 게임 폴더로, 가이드는 `Documents\PoE2`로 들어갑니다.

```powershell
$m=[Environment]::GetFolderPath('MyDocuments'); $f=Join-Path $m 'My Games\Path of Exile 2'; $g=Join-Path $m 'PoE2'; [void][IO.Directory]::CreateDirectory($f); [void][IO.Directory]::CreateDirectory($g); $b='https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2'; Invoke-WebRequest "$b/poe2-1.0-lich-hc.filter" -OutFile (Join-Path $f 'poe2-1.0-lich-hc.filter') -UseBasicParsing; Invoke-WebRequest "$b/poe2-1.0-lich-hc-guide.md" -OutFile (Join-Path $g 'poe2-1.0-lich-hc-guide.md') -UseBasicParsing; Get-ChildItem "$f\*.filter","$g\*.md" | Select-Object FullName,Length
```

성공하면 마지막 줄에 `poe2-1.0-lich-hc.filter`(13,933)와 `poe2-1.0-lich-hc-guide.md`(37,875)가 찍힙니다.

`Invoke-WebRequest`가 막히면(사내망·프록시 등) 명령만 바꿔 같은 줄을 쓰면 됩니다:

```powershell
curl.exe -L --create-dirs -o "$env:USERPROFILE\Documents\My Games\Path of Exile 2\poe2-1.0-lich-hc.filter" https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.filter
```

## 인게임 적용

1. 게임 실행 → **Esc → Options → Game → Filters** → 목록에서 **`poe2-1.0-lich-hc`** 선택
2. 필터는 `Documents\My Games\Path of Exile 2\` **바로 아래**에 있어야 합니다(`OnlineFilters` 하위 아님).
3. 목록에 안 보이면 필터 드롭다운을 새로고침하거나 게임을 한 번 재시작하세요. 그래도 안 보이면 파일이 `poe2-1.0-lich-hc.filter.txt`로 저장되지 않았는지 확인(탐색기에서 확장자 표시 켜기).

> 필터는 표시만 바꿉니다. 인게임에서 **None**으로 되돌리면 원래대로 보이고, 캐릭터·아이템에는 영향이 없습니다.

## 인게임 빌드 플래너 적용 (`poe2-1.0-lich-hc.build`)

1.0에는 GGG 공식 **빌드 플래너**가 있습니다. `.build` 파일을 아래 폴더에 넣으면 게임이 읽습니다.

- 폴더(필터 폴더와 다릅니다): `%userprofile%\Documents\My Games\Path of Exile 2\BuildPlanner`
- 인게임 **빌드 플래너** 패널에서 목록을 확인합니다. 파일을 새로 넣었으면 클라이언트를 한 번 재시작하세요(게임이 폴더를 감시하다가 다시 읽습니다).

```powershell
$b='https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2'; $d=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\Path of Exile 2\BuildPlanner'; [void][IO.Directory]::CreateDirectory($d); Invoke-WebRequest "$b/poe2-1.0-lich-hc.build" -OutFile (Join-Path $d 'poe2-1.0-lich-hc.build') -UseBasicParsing; Get-ChildItem "$d\*.build" | Select-Object FullName,Length
```

성공하면 `poe2-1.0-lich-hc.build`(24,656)가 찍힙니다.

> 슬롯 id는 게임 `Inventories` 테이블 id만 씁니다. 플라스크는 **`Flask1` 하나에 `slot_x`로 칸을 나눕니다**(0=생명력, 1=마나) — `Flask2`는 없는 id라 인게임에서 `Unrecognised inventory_id: 'Flask2'` 오류가 났고, 2026-12-12에 고쳤습니다. 호신부도 같은 방식(`Charm1` + `slot_x`)입니다.

### 이 파일이 보여 주는 것

| 구간 | 내용 |
| --- | --- |
| 전직 (항상) | 시련 순서대로 **영혼 없는 형상 → 영원한 생 → 영혼 파열 → 끊이지 않는 불협화음** (8포인트) |
| **1~44레벨** (초반) | ES·생명력·기절 한계치·ES 재충전·생명력 회수 + 핵심 카오스/주문 피해. 46포인트. 노드 툴팁에 HC 주의사항 |
| **45~100레벨** (엔드게임) | 45레벨 리스펙 뒤 카오스·부패·저주·ES 트리. 엔드게임 90포인트 |
| 스킬 | 전염 · 정수 흡수 · 쇠약화 · 고사시키는 존재 · 어둠의 제웅 · 절망 · 영혼 추출 + 보조 젬 15개 |
| 장비 | 마법봉/초점구/투구/몸통/장갑/장화/벨트/목걸이/반지2/호신부/플라스크2 — 슬롯별 옵션 우선순위 |

> 초반 전용 노드 3개(원소의 힘 계열)는 **45레벨 리스펙에서 정리**하고 그 포인트를 카오스 쪽으로 돌립니다. 그 외 초반 노드는 엔드게임에도 그대로 쓰입니다.
> 레벨 구간(`level_interval`)은 **그 레벨에 추천되는 구간**이고, 구간이 끝나면 트리에서 강조가 사라집니다. 파일을 직접 열어 숫자만 고치면 순서를 바꿀 수 있습니다.
