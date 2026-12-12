# 🏹 PoE2 1.0 린치 HC 스타터 — 파일 내려받기

| 파일 | 내용 |
| --- | --- |
| [`poe2-1.0-lich-hc.filter`](poe2-1.0-lich-hc.filter) | 위치 → 리치 카오스 DoT(ED + Contagion + Decay/Soul Extraction) 하드코어 스타터 필터 · **v1.2** · 16,141 bytes · ASCII — 2026-12-12 BaseType/Class 1.0 명칭 전수 검증(불러오기 실패 수정) + **마법(파랑)/일반(흰회색) 색상 분리**(Rare 노랑 유지) |
| [`poe2-1.0-lich-hc-guide.md`](poe2-1.0-lich-hc-guide.md) | 같은 빌드의 **1.0 정식 오픈 기준 가이드** — 스킬·보조 젬·전직·호신부·지역명을 **인게임 한국어 명칭**으로 정리(액트별 진행·젬 링크·방어·필터 설계 근거·미확인 항목) |
| [`poe2-1.0-lich-hc-leveling.build`](poe2-1.0-lich-hc-leveling.build) | ⭐ **초반 1~44레벨 트리** — `"위치 리치 HC - 초반 (1~44)"`. 패시브 38 + 전직 8 = 46항목, 레벨 구간 없음(그대로 찍으면 됨) · 15,263 bytes |
| [`poe2-1.0-lich-hc-endgame.build`](poe2-1.0-lich-hc-endgame.build) | ⭐ **엔드게임 45~100레벨 트리(최종형)** — `"위치 리치 HC - 엔드게임 (45~100)"`. 패시브 97 + 전직 8 = 105항목, 초반 38포인트를 그대로 포함 · 19,663 bytes |
| [`poe2-1.0-lich-hc.build`](poe2-1.0-lich-hc.build) | 통합본(1~100) — 트리는 엔드게임과 같고, **젬 레벨 구간(`level_interval`) 주석**까지 한 파일에 담았습니다. 한 파일로 전체를 보고 싶을 때만 · 21,997 bytes |

- 받는 주소(브라우저에서 열어도 됨):
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc-leveling.build>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc-endgame.build>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.build>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.filter>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc-guide.md>

## PC에 바로 받기 (Windows PowerShell)

**한 줄로 빌드 파일 3개 모두** — 인게임 빌드 플래너 폴더로 들어갑니다.

```powershell
$b='https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2'; $d=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\Path of Exile 2\BuildPlanner'; [void][IO.Directory]::CreateDirectory($d); 'poe2-1.0-lich-hc-leveling.build','poe2-1.0-lich-hc-endgame.build','poe2-1.0-lich-hc.build' | ForEach-Object { Invoke-WebRequest "$b/$_" -OutFile (Join-Path $d $_) -UseBasicParsing }; Get-ChildItem "$d\*.build" | Select-Object Name,Length
```

성공하면 `poe2-1.0-lich-hc-leveling.build`(15,263) · `poe2-1.0-lich-hc-endgame.build`(19,663) · `poe2-1.0-lich-hc.build`(21,997)가 찍힙니다.

**필터 + 가이드** — 필터는 게임 폴더로, 가이드는 `Documents\PoE2`로 들어갑니다.

```powershell
$m=[Environment]::GetFolderPath('MyDocuments'); $f=Join-Path $m 'My Games\Path of Exile 2'; $g=Join-Path $m 'PoE2'; [void][IO.Directory]::CreateDirectory($f); [void][IO.Directory]::CreateDirectory($g); $b='https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2'; Invoke-WebRequest "$b/poe2-1.0-lich-hc.filter" -OutFile (Join-Path $f 'poe2-1.0-lich-hc.filter') -UseBasicParsing; Invoke-WebRequest "$b/poe2-1.0-lich-hc-guide.md" -OutFile (Join-Path $g 'poe2-1.0-lich-hc-guide.md') -UseBasicParsing; Get-ChildItem "$f\*.filter","$g\*.md" | Select-Object FullName,Length
```

`Invoke-WebRequest`가 막히면(사내망·프록시 등) 명령만 바꿔 같은 줄을 쓰면 됩니다:

```powershell
curl.exe -L --create-dirs -o "$env:USERPROFILE\Documents\My Games\Path of Exile 2\poe2-1.0-lich-hc.filter" https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.filter
```

## 인게임 적용 — 필터

1. 게임 실행 → **Esc → Options → Game → Filters** → 목록에서 **`poe2-1.0-lich-hc`** 선택
2. 필터는 `Documents\My Games\Path of Exile 2\` **바로 아래**에 있어야 합니다(`OnlineFilters` 하위 아님).
3. 목록에 안 보이면 필터 드롭다운을 새로고침하거나 게임을 한 번 재시작하세요. 그래도 안 보이면 파일이 `poe2-1.0-lich-hc.filter.txt`로 저장되지 않았는지 확인(탐색기에서 확장자 표시 켜기).

> 필터는 표시만 바꿉니다. 인게임에서 **None**으로 되돌리면 원래대로 보이고, 캐릭터·아이템에는 영향이 없습니다.

## 인게임 적용 — 빌드 플래너

1.0에는 GGG 공식 **빌드 플래너**가 있습니다. `.build` 파일을 아래 폴더에 넣으면 게임이 읽습니다.

- 폴더(필터 폴더와 다릅니다): `%userprofile%\Documents\My Games\Path of Exile 2\BuildPlanner`
- 인게임 **빌드 플래너** 패널에서 목록을 확인합니다. 파일을 새로 넣었으면 클라이언트를 한 번 재시작하세요(게임이 폴더를 감시하다가 다시 읽습니다).

### 어느 파일을 고르면 되나

| 상황 | 파일 |
| --- | --- |
| 캠페인 1~44레벨을 따라 찍는다 | `poe2-1.0-lich-hc-leveling.build` |
| 45레벨 이후 최종 트리(엔드게임)를 본다 | `poe2-1.0-lich-hc-endgame.build` |
| 젬 레벨 구간까지 한 파일에서 보고 싶다 | `poe2-1.0-lich-hc.build` |

두 파일은 **겹쳐도 충돌하지 않습니다.** 초반 파일의 38포인트는 엔드게임 파일에 그대로 들어 있어서, 초반 트리를 찍고 나서 엔드게임 파일의 남은 노드를 이어 찍으면 됩니다(45레벨 리스펙 없음).

### 트리 설계 — 왜 예전엔 시작 근처에서 끝나 보였나

예전 파일은 **위치 시작 노드에서 왼쪽(원소 피해·생명력 회수)과 오른쪽(ES) 두 갈래를 동시에** 타고, 시작 주변의 작은 고리들을 채우는 데 포인트를 썼습니다. 그래서 실제로 찍힌 노드가 대부분 시작 반경 2,000 안쪽에 머물렀고, 인게임 트리에서는 "짧게 끝난" 것처럼 보였습니다. (참고로 1.0 트리는 **모든 클래스가 중앙에서 시작해 바깥 고리로 뻗는** 구조라, 진짜 엔드게임 노드는 반경 8,000~10,000 바깥에 있습니다.)

바뀐 설계:

- **출구 하나만** 씁니다 — 시작에서 오른쪽 ES 갈래(`Energy Shield` 소형) 하나만 타고, 왼쪽 원소 갈래는 찍지 않습니다.
- 작은 내부 고리를 채우지 않고 **지능/속성 이동 노드로 곧장** 바깥 고리까지 올라갑니다.
- 도달하는 바깥 고리(공식 명칭은 poe2db.tw/kr 기준):
  **지속되는 공포**(카오스 29%·지속시간 15%) → **어둠의 등장**(모든 카오스 스킬 +1) → **멸망의 속삭임**(키스톤, 저주 +1) → **꿈포획자**(집중구 ES +75%) → **사술의 대가 / 지속되는 속삭임**(저주 강도) → **참을성 있는 방어막**(ES 50%) → **폭풍 몰이**(원소 피해 15% ES 회수) → **고사 / 실추 / 일렁이는 신기루**(위축 자동화 · ES→기절/상태이상 한계치)
- **카오스 무결점(Chaos Inoculation)은 일부러 찍지 않습니다.** 생명력이 1이 되는데, 리치의 `영원한 생`은 "ES가 있는 동안"만 생명력을 묶어 주므로 **ES가 깨지는 순간 즉사**합니다. HC에서는 ES 아래 생명력 한 줄을 남기는 쪽이 안전합니다.

### 이 파일이 보여 주는 것

| 구간 | 내용 |
| --- | --- |
| 전직 (항상) | 시련 순서대로 **영혼 없는 형상 → 영원한 생 → 영혼 파열 → 끊이지 않는 불협화음** (8포인트) |
| **1~44레벨** (초반) | 오른쪽 ES 갈래 → 순수한 에너지 · 완화 방패 · 신속한 재충전 · 융합 · 통찰력 → 지속되는 공포 · 강령시종 · 통제 구역. **38포인트** |
| **45~100레벨** (엔드게임) | 초반 38포인트 유지 + 바깥 고리 59포인트 = **97포인트**. 노드 툴팁에 HC 주의사항 |
| 스킬 | 전염 · 정수 흡수 · 쇠약화 · 고사시키는 존재 · 어둠의 제웅 · 절망 · 영혼 추출 + 보조 젬 15개 |
| 장비 | 마법봉/집중구/투구/갑옷/장갑/장화/벨트/목걸이/반지2/호신부/플라스크2 — 슬롯별 옵션 우선순위 |

> 노드·젬 이름은 **poe2db.tw/kr 1.0 명칭**을 그대로 씁니다(예: Focus = **집중구**, Body Armour = **갑옷**). 2026-12-12에 `초점구`·`몸통` 표기를 공식 명칭으로 고쳤습니다.
> 통합본의 젬 `level_interval`은 **그 레벨에 추천되는 구간**이고, 두 갈래 파일에는 레벨 구간이 없습니다(파일 자체가 한 구간).
> 슬롯 id는 게임 `Inventories` 테이블 id만 씁니다. 플라스크는 **`Flask1` 하나에 `slot_x`로 칸을 나눕니다**(0=생명력, 1=마나) — `Flask2`는 없는 id라 인게임에서 `Unrecognised inventory_id: 'Flask2'` 오류가 났고, 2026-12-12에 고쳤습니다. 호신부도 같은 방식(`Charm1` + `slot_x`)입니다.
