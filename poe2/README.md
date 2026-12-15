# 🏹 PoE2 1.0 린치 HC 스타터 — 파일 내려받기

> **이 폴더의 1.0 하드코어 빌드 2종**
> 1. 🏹 **린치 카오스 DoT** — 아래 본문(2026-12-12 작성, v2.1)
> 2. ❄️ **데드아이 얼음 화살(Ice Shot) + 얼음의 전령** — 맨 아래 새 섹션 (2026-12-13 추가)
>
> 두 빌드의 파일은 이름이 달라 서로 덮어쓰지 않습니다.

| 파일 | 내용 |
| --- | --- |
| [`poe2-1.0-lich-hc.filter`](poe2-1.0-lich-hc.filter) | 위치 → 리치 카오스 DoT(ED + Contagion + Decay/Soul Extraction) 하드코어 스타터 필터 · **v1.2** · 16,141 bytes · ASCII — 2026-12-12 BaseType/Class 1.0 명칭 전수 검증(불러오기 실패 수정) + **마법(파랑)/일반(흰회색) 색상 분리**(Rare 노랑 유지) |
| [`poe2-1.0-lich-hc-guide.md`](poe2-1.0-lich-hc-guide.md) | 같은 빌드의 **1.0 정식 오픈 기준 가이드 v2.2** · 94,336 bytes — 메커니즘 교실(부패 2단·전염 확산·위축·ES 재충전·기절 한계치·타락한 피·호신부 6칸) + 전직 시련 순서 + GGG 1.0 트리에서 재계산한 패시브 마일스톤 + **캠페인 4장을 지역 레벨 기준으로 전면 개정**(레벨별 젬·보조 순서, 액트 1~6 지역·보스·영구 보상 표, 1.0 리그 '정복자들') + **보조 젬 v2.2 재검증: 스킬별 지금→중반→엔드게임 표(8스킬, 신중한 시전·소진의 사술·제웅 툴사체 규칙)** + 장비·고유·HC 생존 규칙 + **레벨 순 체크리스트(8장)** |
| [`poe2-1.0-lich-hc-leveling.build`](poe2-1.0-lich-hc-leveling.build) | ⭐ **초반 1~44레벨 트리** — `"위치 리치 HC - 초반 (1~44)"`. 패시브 32 + 전직 8 = 40항목(ES 갈래 → 순수한 에너지 · 완화 방패 · 신속한 재충전 · 융합 · 통찰력 · 지속되는 공포 · 강령시종 · 자진한 금욕) · 17,518 bytes |
| [`poe2-1.0-lich-hc-endgame.build`](poe2-1.0-lich-hc-endgame.build) | ⭐ **엔드게임 45~100레벨 트리(최종형)** — `"위치 리치 HC - 엔드게임 (45~100)"`. 패시브 100 + 전직 8 = 108항목(가이드 3-2 표 19개 98p + 고행 2p), 초반 32p를 그대로 포함 · 21,436 bytes |
| [`poe2-1.0-lich-hc.build`](poe2-1.0-lich-hc.build) | 통합본(1~100) — 트리는 엔드게임과 같고, **젬 레벨 구간(`level_interval`)** 까지 한 파일에 담았습니다. 한 파일로 전체를 보고 싶을 때만 · 23,472 bytes |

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

성공하면 `poe2-1.0-lich-hc-leveling.build`(17,518) · `poe2-1.0-lich-hc-endgame.build`(21,436) · `poe2-1.0-lich-hc.build`(23,472)가 찍힙니다.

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

두 파일은 **겹쳐도 충돌하지 않습니다.** 초반 파일의 32포인트는 엔드게임 파일에 그대로 들어 있어서, 초반 트리를 찍고 나서 엔드게임 파일의 남은 노드를 이어 찍으면 됩니다(45레벨 리스펙 없음).

### 트리 설계 — v2.0에서 다시 짰습니다

v2.0은 구 `.build`의 노드를 그대로 옮기지 않고, **GGG 1.0 트리 데이터(`grindinggear/poe2-skilltree-export`, 트리 버전 1.0.0)** 에서 위치 시작점으로부터의 실제 경로·포인트를 다시 계산해 짰습니다. 세 파일의 모든 노드는 **위치 시작점에서 한 줄로 끊김 없이 이어지는지** 검사했고, 목록에 없는 노드·연결되지 않는 노드는 넣지 않았습니다.

- **출구 하나만** 씁니다 — 시작에서 ES 갈래 하나만 타고, 원소 갈래는 찍지 않습니다.
- 작은 내부 고리를 채우지 않고 **지능/속성 이동 노드로 곧장** 바깥 고리까지 올라갑니다.
- 새로 넣은 노드: **광기로의 추락**(카오스 29% + 방어도·회피·ES 20%) · **공허**(카오스 29% + 저주 적 카오스 저항 -3%) · **묵직한 완충**(ES 40%) · **거룩함**(ES 20% → 기절·상태이상 한계치) · **영혼 꽃**(재충전 시작 15% 가속)
- **뺀 노드**: **멸망의 속삭임**(전직 4차와 중복 + 저주 지연 2배) · **지속되는 속삭임**(무한 지속이라 지속시간 40%가 무효) · **고사**(고사시키는 존재와 중복) · **통제 구역**(저주를 한 번만 까는 빌드라 범위 가치가 낮음)
- **카오스 면역(CI) · 불굴의 의지 · 위축시키는 분해는 일부러 찍지 않습니다.** CI는 생명력이 1이 되어 ES가 깨지는 순간 즉사하고, 불굴의 의지는 ES→기절 한계치를 마나 기준으로 바꿔 한계치를 1/4로 줄이며, 위축시키는 분해는 지속피해를 0으로 만듭니다.
- **고행**은 기절 한계치를 ES의 30% 기준으로 바꾸는 노드라 **ES 3,500(생명력의 약 3.3배)을 넘은 뒤**에 찍습니다. 그래서 엔드게임 파일 맨 끝에 두었습니다.

### 이 파일이 보여 주는 것

| 구간 | 내용 |
| --- | --- |
| 전직 (항상) | 시련 순서대로 **영혼 없는 형상 → 영원한 생 → 영혼 파열 → 끊이지 않는 불협화음** (8포인트, 경로상 영혼 파열을 먼저 지납니다) |
| **1~44레벨** (초반) | ES 갈래 → 순수한 에너지 · 완화 방패 · 신속한 재충전 · 융합 · 통찰력 → 지속되는 공포 · 강령시종 → 자진한 금욕. **32포인트** |
| **45~100레벨** (엔드게임) | 초반 32포인트 유지 + 꿈포획자 · 광기로의 추락 · 공허 · 어둠의 등장 · 실추 · 일렁이는 신기루 · 거룩함 · 묵직한 완충 · 영혼 꽃 · 사술의 대가 · 참을성 있는 방어막 · 고행 = **100포인트** |
| 스킬 | 전염 · 정수 흡수 · **부정한 의식(22레벨)** · 영혼 추출(41레벨) · 절망 · 어둠의 제웅 · 쇠약화 · 고사시키는 존재 + 보조 젬 |
| 장비 | 마법봉/집중구/투구/갑옷/장갑/장화/벨트/목걸이/반지2/호신부/플라스크2 — 슬롯별 옵션 우선순위 |

> **v2.1 (2026-12-12)** — 가이드의 캠페인 장을 지역 레벨 데이터로 다시 썼습니다. `쇠약화`는 **액트 1(6레벨)** 이고, `.build` 파일의 `쇠약화` `level_interval`도 이미 `[6, 100]`이라 **빌드 파일은 고칠 것이 없었습니다**(3종 모두 `tree-export/validate.py` 통과). 액트 구간은 **액트2=지역 16~31·액트3=33~45**이며, `절망`·`어둠의 제웅`은 액트 2 최종(드레드노트), `영혼 추출`은 액트 3 후반(41)에 열립니다.
>
> 노드·젬 이름은 **poe2db.tw/kr 1.0 명칭**을 그대로 씁니다(예: Focus = **집중구**, Body Armour = **갑옷**). 2026-12-12에 `초점구`·`몸통` 표기를 공식 명칭으로 고쳤습니다.
> 통합본의 젬 `level_interval`은 **그 레벨에 추천되는 구간**이고, 두 갈래 파일에는 레벨 구간이 없습니다(파일 자체가 한 구간).
> 슬롯 id는 게임 `Inventories` 테이블 id만 씁니다. 플라스크는 **`Flask1` 하나에 `slot_x`로 칸을 나눕니다**(0=생명력, 1=마나) — `Flask2`는 없는 id라 인게임에서 `Unrecognised inventory_id: 'Flask2'` 오류가 났고, 2026-12-12에 고쳤습니다. 호신부도 같은 방식(`Charm1` + `slot_x`)입니다.

---

## ❄️ 새 빌드: 레이더 → 데드아이 얼음 화살 HC (1.0) — 2026-12-13

**1.0 리그 '정복자들' / 하드코어 / 레인저 → 데드아이(Deadeye)**
얼음 화살(Ice Shot)의 **파편 7개**로 무리를 얼리고, **얼음의 전령(Herald of Ice)** 으로 부수는 빌드입니다.
인보커가 1.0에서 C티어(5개 리스트 전부)로 내려가, 같은 '얼음 파쇄' 손맛을 유지하면서 **1.0에서 검증되고 HC에 안전한** 최상위 후보로 데드아이를 골랐습니다(상세 근거는 가이드 0장).

| 파일 | 내용 |
| --- | --- |
| [`poe2-1.0-ice-shot-hc-guide.md`](poe2-1.0-ice-shot-hc-guide.md) | **완전 가이드 v3.2.1 (김김두부 저격 콤보 HC 믹스)** · 96,596 bytes — **0-5 실전 우선순위 장(주얼러 오브 1~4순위 표·정신력 30→120·미가공 젬 등급별 사용처·장비 교체 순서)** + 왜 데드아이인가(1.0 티어·HC 사망률 비교) + **0-4 믹스 장(원문 레벨 구간·보스 콤보·HC 보강 6곳)** + 메커니즘 교실(파쇄·전령 연쇄 0.2 이후 규칙·동결 소모 2/3회) + **HC 전직 순서(몰려드는 바람 1차)** + **1.0 트리에서 재계산한 27개 마일스톤(55p/112p) + 3-2b 레벨별 실제 포인트 표(퀘스트 보상 포함)** + **무기 세트 2 활용(3-2a)** + 액트 1~6 지역·레벨·보상 표 + **15레벨 전환 레벨링** + 등급별 HC 체크포인트 + 최종 링크표 + 정신력 예산 + 보스 콤보 6단계 + **14엑잘 장바구니(6-5)·상점 정규식(6-6)** + HC 생존 규칙·죽음 Top 8 + **7-3 저격 콤보 HC 안전 규칙** + 레벨 순 체크리스트 + 한↔영 대조 + 폴시르케른 판단(부록 C) + **부록 F 원문↔1.0 대조표** |
| [`poe2-1.0-ice-shot-hc-leveling.build`](poe2-1.0-ice-shot-hc-leveling.build) | ⭐ **초반 1~44레벨 트리** — `"레이더 데드아이 얼음 화살 HC - 초반 (1~44)"`. 패시브 **55**(레벨업 43 + 액트 1~3 퀘스트 12) + 전직 8 = 63항목 · 스킬 16 · 60,822 bytes |
| [`poe2-1.0-ice-shot-hc-endgame.build`](poe2-1.0-ice-shot-hc-endgame.build) | ⭐ **엔드게임 45~100레벨(최종형)** — `"레이더 데드아이 얼음 화살 HC - 엔드게임 (45~100)"`. 패시브 **112** + 전직 8 = 120항목, 초반 55p 그대로 포함 · 스킬 11 · 51,374 bytes |
| [`poe2-1.0-ice-shot-hc.build`](poe2-1.0-ice-shot-hc.build) | 통합본(1~100) — 트리는 엔드게임과 같고 **젬 레벨 구간**까지 한 파일에 · 스킬 17 · 66,864 bytes |

> 젬 `id`(metadata 경로)는 2026-12-14에 `poe2db.tw/kr` 1.0 데이터와 1:1 대조해 전수 확인했습니다. 같은 젬이라도 게임 안 경로가 `Metadata/Items/Gem/...`과 `Metadata/Items/Gems/...`로 갈려 있어, `회오리 사격`·`얼어붙는 포화`·`짧은 퓨즈 I`은 `Gem/`(단수)으로 고쳤습니다 — 인게임 `Unrecognised skill: ...` 오류의 원인이었습니다.

**장착 불가 보조 젬 전수 제거 (2026-12-15)** — 유저가 인게임에서 **`얼음의 전령`에 `얼음 쐐기`가 추천돼 있지만 장착이 안 된다**고 지적했습니다. poe2db `Herald_of_Ice`(지원 보조 195종)와 `Ice_Bite_I`로 확인한 결과: 전령 폭발은 `never freeze`라 동결을 유발하지 않고, 얼음 쐐기는 동결시킨 적에게 작용하는 보조라 애초에 붙일 수 없습니다. 같은 방식(poe2db 각 스킬 페이지의 `Supported By` 목록)으로 세 `.build`의 **보조 젬 369개를 전수 대조**해 4종을 정리했습니다.

| 스킬 | 제거·수정 | 이유 (poe2db 1.0, 2026-12-15 확인) |
| --- | --- | --- |
| **얼음의 전령** | `SupportGemIceBite` · `SupportGemIceBiteTwo` **삭제** (3파일) | `Herald_of_Ice` 스탯 `never freeze` + 지원 보조 목록에 `Ice_Bite_I/II` 없음. 남은 칸은 범위 확대·원소 병기 I/II·원소 집중·냉기 조율·원소 관통·정밀함·냉기 숙련으로 모두 유효 |
| **얼음 화살** | `SupportGemConcentratedEffect` **삭제** (3파일) | 얼음 화살 태그는 **공격·투사체·냉기·반복 가능**뿐(범위 아님)이라 `Concentrated_Area`가 지원 목록에 없음 — 부채꼴 파편은 투사체로 날아갑니다 |
| **전기 처형의 화살** | `SupportGemPrecision` **삭제** (통합·초반) | 정밀함은 **유지형 버프** 전용 보조 — 이 스킬의 지원 목록에 `Precision_I` 없음(전령·바람의 무희·전투 격분·춤추는 유령에는 그대로 유지) |
| **원소 관통 (9스킬 23곳)** | `SupportGemColdPenetration` → **`SupportGemFirePenetration`** ID 정정 | poe2db `Elemental_Penetration`의 ItemType이 `Metadata/Items/Gems/SupportGemFirePenetration`(BaseType 원소 관통 · Class 보조 젬 · 번개·냉기·화염 · 원소 저항 30% 관통). 1.0 보조 젬 목록에 '냉기 관통' 젬은 **없고**(`Cold_Penetration` 페이지는 패시브 노드), 2026-12-12에 근거로 썼던 `tree-export/baseitemtypes.json`은 **0.3 시점 덤프**라 1.0 id가 아닙니다 |
| **천둥의 전령** | `SupportGemColdPenetration` **삭제** (통합·초반) | 그 줄은 '2등급(아이템 16)'인데 스킬 구간이 `[10,15]`라 16레벨 전에 스킬이 끝나 **끼울 수 없는 줄**이었습니다(전령은 15레벨에 얼음의 전령으로 교체) |

검증: `poe2db-scrape/audit_supports.py`(레벨 1~100 × 스킬별 보이는 보조 젬 개수) → **FAIL 0**, `validate_build2.py`(JSON·보조 젬 id 대조·`Supported By` 일치·이모지) → **PASS**.

**보조 젬 칸 번호·실제 요구 레벨로 재구성 (2026-12-15 밤)** — 세 `.build` 파일의 보조 젬 구간을 **젬 자체의 요구 레벨**(1등급=1 / 2등급=16 / 3등급=33 / 4등급=45 / 5등급=55)로만 잡았습니다. 예전처럼 '3칸=33 / 4칸=45 / 5칸=65' 같은 **주얼러 오브 추측 레벨**로 잘라 두면, 26레벨처럼 소켓이 덜 뚫린 시점에 추천 보조 젬이 0개로 보였습니다(사용자 지적: 바람의 무희·동결의 징표·전투 격분).

- 모든 보조 젬 `additional_text` 맨 앞에 **칸 번호**를 붙였습니다: `[1~2칸]` / `[3칸 · 하위 쥬얼러]` / `[4칸 · 상위 쥬얼러]` / `[5칸 · 완벽한 쥬얼러]`.
- 메인 추천 외에 **`[대안]`** 보조 젬도 함께 넣어, 어떤 레벨에서도 빈칸이 없습니다. 26레벨 통합본 화면은 얼음 화살 7개 · 저격 6개 · 동결의 징표 4개 · 연발 사격 4개 · 얼음의 전령 5개 · 전투 격분 3개 · 바람의 무희 5개 · 탈출 사격 6개입니다.
- 같은 계열 I→II는 구간을 잘라 자연 교체되게 했습니다(예: 원소 병기 I [1~15] → II [16~], 빠른 공격 I [~44] → II [45~], 지속시간 연장 I [~32] → II [33~], 효율 I [~44] → II [45~], 기회의 창 I [~54] → II [55~], 넘치는 충전 I [~54] → II [55~], 식인 I [33~44] → II [45~]).
- **바람의 무희**는 [1~2칸] 고정(1등급) · 기습 공격(2등급·16), [3칸] 밀어내기(33), [4칸] 식인 I→II, [대안] 범위 확대 I · 정밀함 I · 힘줄 절단 · 꿰뚫기로 바뀌었습니다. 기존 파일의 `SupportGemBlind`를 '실명 I(33)'로 적어 둔 것이 오기였고, 1.0에서 이 id는 **기습 공격(2등급·아이템 16)** 입니다.
- 검증: `poe2db-scrape/audit_supports.py`(레벨 1~100 × 스킬별 보이는 보조 젬 개수) → **3개 파일 FAIL 0**, `validate_build2.py`(JSON·id 대조·이모지) → **PASS**.

**패시브 찍는 순서 번호 (2026-12-15 밤)** — 통합본·엔드게임 파일에 30p(산의 정수) 이후 주요 패시브 16개의 순서를 넣었습니다. `description` 맨 위에 1~3단계 요약(1단계 액트2 후반~3막, 2단계 액트3~5막, 3단계 6막~맵핑)을 넣고, 각 노드 `additional_text` 첫 줄에 `[후반 N번 · X단계 · Pp]` 형식으로 번호와 그 시점 누적 포인트를 적었습니다(예: `[후반 3번 · 1단계 · 57p] 다가오는 대재난`). 착취만 번호 없이 `[후반 2단계 · 77p]`로 두고 '마나가 부족하면 [9]보다 먼저'라고 적었습니다.

**보조 젬 설명·구간 전수 보완 (2026-12-15)** — 세 `.build` 파일의 **모든 스킬·보조 젬**을 훑어 ① `additional_text`가 빈 보조 젬을 한글 이름·등급·효과로 채우고 ② `level_interval`을 **등급(아이템 레벨)과 칸이 열리는 레벨**에 맞춰 고쳤습니다(예: 동결의 징표 22레벨 2칸 = 지속시간 연장 I + 효율 I, 기회의 창 I은 3칸이 열리는 33). ③ 모든 스킬에 **주얼러 오브 몇 순위**인지 한 줄씩 넣었습니다.

**초반 트리 55p 확장 (2026-12-15)** — 초반 파일은 "1~44"라고 표기돼 있었지만 패시브가 **30p**뿐이었습니다. 그런데 44레벨이면 레벨업 43p + 액트 1~3 퀘스트 보상 12p = **55p**라, 퀘스트 보상을 챙긴 유저는 **26레벨에 이미 트리를 다 찍고** 더 찍을 노드가 없었습니다. 그래서 초반 파일을 **55p**로 늘렸습니다 — 엔드게임 파일의 경로 그대로 이어 붙인 연속 경로이고, 추가된 것은 **탈출 속도(37p) · 화살 장인(40p) · 열린 사고의 마음가짐(42p) · 기만의 가면(48p)** 과 그 사이 경로 노드(민첩·회피·전령 피해 소형)입니다. 다음 노드는 액트 4에서 **다가오는 대재난(57p)**. 가이드 3-2b에 **레벨별 실제 보유 포인트 표**를 새로 넣었습니다.

> ⚠️ 1.0 인게임 한글명 정정: **하위 / 상위 / 완벽한 쥬얼러 오브**(하급·상급 아님), `SupportGemFirePenetration`의 표기는 **원소 관통**(‘냉기 관통’ 아님 · 2026-12-15 ID 재확인). 보조 젬 이름은 poe2db 보조 젬 페이지 `ItemType`으로 1:1 대조했습니다(2026-12-15): `SupportGemBlind` = **기습 공격**(2등급·아이템 16), `SupportGemBlindTwo` = **눈부신 효력**(5등급·55), `SupportGemPrimalArmament` = 원소 병기 I, `SupportGemMartialTempo` = 빠른 공격 I, `SupportGemGlaciation` = 동결, `SupportGemPersistence` = 지속시간 연장 I, `SupportGemInspiration` = 효율 I, `SupportGemMagnifiedEffect` = 범위 확대 I, `SupportGemConcentratedEffect` = 범위 집중, `SupportGemBludgeon` = 밀어내기, `SupportGemProfusion` = 넘치는 충전 I, `SupportGemColdInfusion` = 냉기 조율.

**보조 젬 전수 보완 (2026-12-14 2차)** — 김김두부 원문의 **빌드 플래너 export 파일(액트 1~6 + 맵핑 초입/후반, 6개)** 을 직접 받아 우리 `.build`와 레벨 구간별로 1:1 대조했습니다. 그 결과 빠져 있던 보조 젬을 전부 채웠습니다.

| 스킬 | 채운 보조 (원문 근거) |
| --- | --- |
| **피뢰침** | **원소 병기 I** ← (액트 1 원문: 범위 집중 + 원소 병기 I) |
| 번개 화살 / 탈출 사격 / 천둥의 전령 | 원문과 동일 조합 확인 — 탈출 사격에 빠른 공격 I, 천둥의 전령에 범위 집중·원소 병기 I 추가 |
| **얼음 화살** | **빠른 공격 I→II · 원소 병기 II · 얼음 쐐기 II · 동결 · 갈래** (기존 원거리 사격 II 오기 제거) |
| 저격 | 원소 병기 II · 기회의 창 I→II · 원소 집중 · 근접 전투 II |
| 동결의 징표 | 효율 I→II 추가 (기존 '착취의 징표' 오기 제거) |
| 얼음의 전령 | 원소 병기 II · 원소 집중 추가 (원거리 사격 오기 제거) |
| **얼음촉 화살** | 원소 병기 II · 원소 집중 · 원거리 사격 II |
| **회오리 사격** | **내구도 · 빠른 공격 II** 추가 (원문 최종 4칸 완성) |
| 연발 사격 | 빠른 시전 I→II 추가 (영속적인 충전은 HC용 자체 추가로 유지) |
| 바람의 무희 | **실명 I→II** · 밀어내기 |
| **초반 파일 누락 스킬** | **전기 처형의 화살**(14~44) · **얼음촉 화살**(31) · **회오리 사격**(41) 추가, **얼음의 전령 15레벨 전환**으로 시점 수정 |

> 원문 export에만 있던 3종(`SupportGemBlind`·`SupportGemBlindTwo`·`SupportGemColdPenetration`)은 `poe2db 1.0 보조 젬 목록`에는 아직 없지만, **GGG 1.0 BaseItemTypes 덤프**(`tree-export/baseitemtypes.json`: `SupportGemBlind`=Blind, `SupportGemColdPenetration`=Cold Penetration)와 **원문 export 경로**로 확인해 넣었습니다. *(2026-12-15 정정: 위 덤프는 0.3 시점 데이터였습니다. `SupportGemBlind`/`SupportGemBlindTwo`는 poe2db 1.0에서도 각각 기습 공격·눈부신 효력으로 확인되지만, `SupportGemColdPenetration`은 1.0에 없는 id라 `SupportGemFirePenetration`(원소 관통)으로 교체했습니다 — 위 '장착 불가 보조 젬 전수 제거' 참고.)* 원문 후반 전용 스킬 `마나 잔재`·`신기루 명사수` 링크는 가이드에 없어 넣지 않았습니다. 새로 넣은 id는 poe2db 또는 GGG 덤프·원문 export로 전부 대조했습니다.
- 받는 주소(브라우저에서 열어도 됨):
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-ice-shot-hc-leveling.build>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-ice-shot-hc-endgame.build>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-ice-shot-hc.build>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-ice-shot-hc-guide.md>

### PC에 바로 받기 (Windows PowerShell)

**한 줄로 빌드 파일 3개 모두** — 인게임 빌드 플래너 폴더로 들어갑니다.

```powershell
$b='https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2'; $d=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\Path of Exile 2\BuildPlanner'; [void][IO.Directory]::CreateDirectory($d); 'poe2-1.0-ice-shot-hc-leveling.build','poe2-1.0-ice-shot-hc-endgame.build','poe2-1.0-ice-shot-hc.build' | ForEach-Object { Invoke-WebRequest "$b/$_" -OutFile (Join-Path $d $_) -UseBasicParsing }; Get-ChildItem "$d\*.build" | Select-Object Name,Length
```

성공하면 `poe2-1.0-ice-shot-hc-leveling.build`(60,822) · `poe2-1.0-ice-shot-hc-endgame.build`(51,374) · `poe2-1.0-ice-shot-hc.build`(66,864)가 찍힙니다.

**가이드만** `Documents\PoE2`로:

```powershell
$g=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'PoE2'; [void][IO.Directory]::CreateDirectory($g); Invoke-WebRequest 'https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-ice-shot-hc-guide.md' -OutFile (Join-Path $g 'poe2-1.0-ice-shot-hc-guide.md') -UseBasicParsing; Get-ChildItem "$g\poe2-1.0-ice-shot-hc-guide.md" | Select-Object FullName,Length
```

`Invoke-WebRequest`가 막히면(사내망·프록시 등):

```powershell
curl.exe -L --create-dirs -o "$env:USERPROFILE\Documents\My Games\Path of Exile 2\BuildPlanner\poe2-1.0-ice-shot-hc-endgame.build" https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-ice-shot-hc-endgame.build
```

### 어느 파일을 고르면 되나 (새 빌드)

| 상황 | 파일 |
| --- | --- |
| 캠페인 1~44레벨을 따라 찍는다 | `poe2-1.0-ice-shot-hc-leveling.build` |
| 45레벨 이후 최종 트리(112p)를 본다 | `poe2-1.0-ice-shot-hc-endgame.build` |
| 젬 레벨 구간까지 한 파일에서 보고 싶다 | `poe2-1.0-ice-shot-hc.build` |

두 파일은 **겹쳐도 충돌하지 않습니다.** 초반 55포인트는 엔드게임 112포인트에 그대로 들어 있어서, 초반 트리를 찍고 나서 엔드게임 파일의 남은 노드를 이어 찍으면 됩니다(리스펙 없음).

### 이 빌드에서 놓치면 안 되는 4가지 (v3.0 믹스)

1. **15레벨 전환** — 1~14레벨은 **번개 화살 + 피뢰침**, 15레벨에 **얼음 화살 · 연발 사격 · 전기 처형의 화살**(등급 5) 깎고, 천둥의 전령 → **얼음의 전령**(정신력 30).
2. **22레벨 1차 전직 = 몰려드는 바람(순풍)** — 회피·이동·스킬 속도(10스택 = 회피 +100%). 원문/Fubgun과 **순서를 바꿤 것**입니다(선택 노드는 **ⓑ 장거리 사격**).
3. **보스는 동결 → 연발 사격 → 완벽한 저격** — 1.0은 고유 보스 동결을 **3번**까지 소모합니다. 단 **저격 채딩 중에는 이동이 못 되므로**, 동결 걸린 순간에만(가이드 7-3).
4. **폴시르케른은 필수가 아닙니다.** 1.0 1티어 세팅에 없습니다(아이스 샷이 스스로 열림). 초반 편의용으로만 — 가이드 부록 C.

> **원문:** 김김두부 「[1.0] 데드아이 얼음화살 저격 스타터 (Lv.1~94)」 — <https://mobalytics.gg/poe-2/profile/rusty-crown-y0ynsm/builds/4b6f85fe-1140-40cc-96f5-db79b9ce69f6> (영상 <https://www.youtube.com/watch?v=Wk_osg2zfVI>)
> **이름 검증:** 가이드에 나오는 모든 스킬·보조 젬·전직 노드·고유 아이템은 **poe2db.tw/kr 1.0에서 직접 확인**했습니다(2026-12-14). 대조표는 가이드 **부록 F**.

### 검증 상태

- `.build` 3종: JSON 스키마 · **레인저 시작점(50459)에서 전직/패시브 사슬이 끊김 없이 이어지는지** · GGG 1.0 트리 export 교차 확인 · 인벤토리 id 중복/`Flask2` 부재 · 초반 파일이 엔드게임의 접두부인지 — **전부 통과**(`tree-export/validate_ranger.py`). 초반 파일은 **55p(전직 8 + 패시브 55 = 63항목)** 입니다.
- 젬·보조 젬 ID는 poe2db.tw/kr 1.0 페이지와 실제 배포되는 Fubgun `.build` 파일에서 추출했습니다.
- 보조 젬 구성은 김김두부 원문 **빌드 플래너 export 6개 파일**과 레벨 구간별(14·22·33·44·45·63·81) 1:1 대조했습니다 — **초반·엔드게임 파일은 누락 0건**, 통합본은 최종 등급 기준(`poe2db-scrape/compare_gems.py`).
- 인게임 미확인 항목은 가이드 부록 D에 모아 두었습니다.
