# PoE2 작업 지침서 · 자산 목록

- 게임 버전: PoE2 1.0 (Conquerors of Wraeclast)
- 작업 시작 전 **이 파일만** 먼저 읽는다. **2KB 이내(한 화면)** 유지.
- 폴더: `dicts/`(사전·툴팁) · `builds/`(빌드 가이드·`.build`) · `mechanisms/`(메커니즘·시너지) · `notes/`(패치·매찬) · `filters/`(아이템 필터)

## 이름 사전 (영문-한글) — `poe2/dicts/`
- `poe2/dicts/name-dictionary-currency.md` — 화폐 이름 사전 702개 (다이제스트 후보 품목, Metadata 조각으로 grep)
- `poe2/dicts/name-dictionary-passives.md` — 패시브 주목 1,064 + 핵심 38 (셰리)
- `poe2/dicts/name-dictionary-toodles.md` — 스킬·보조·고유템·룬·전직·키워드 **3,188개** (투들스, 제리 보완)
- `poe2/dicts/atlas-nodes-ko.md` — 아틀라스·균열 트리 노드 한글 공식 명칭 (왓슨, 2026-12-26, 확인된 것만·전체 목록 아님)
- 용도: 이름 번역. 없으면 지어내지 말고 `poe2db` 확인.

## 툴팁 사전 (기준: 20렙·퀄 0%, 출처 poe2db) — `poe2/dicts/`
- `poe2/dicts/tooltips-skills.md` — 스킬 218 + 정신력·메타 73 (셰리)
- `poe2/dicts/tooltips-supports.md` — 보조 원 젬 572 → 계열 455 (셰리)
- `poe2/dicts/tooltips-passives-sheri.md` — 주목 앞 절반 532 + 핵심 38 (셰리)
- `poe2/dicts/tooltips-passives-toodles.md` — 주목 뒤 절반 532 (투들스)
- `poe2/dicts/tooltips-uniques.md` — 고유템 512 (투들스)
- `poe2/dicts/tooltips-ascendancy-runes.md` — 전직 주목 264 + 룬 226 (투들스)
- `poe2/dicts/tooltip-condition-index.md` — 조건 문구 색인 (투들스)
- 용도: 비틀 지점 찾기. 색인에서 후보 뽑고 해당 항목만 연다.

## 메커니즘 케이스 · 재조립 — `poe2/mechanisms/`
- `poe2/mechanisms/foreign-mechanism-cases-v2.md` — 외국 빌드 20개
- `poe2/mechanisms/mechanism-cases-dcinside.md` / `poe2/mechanisms/mechanism-cases-dcinside-detailed.md` — 디시 20개
- `poe2/mechanisms/jerry-mechanism-cases.md` — 제리 수집 53종 (215KB)
- `poe2/mechanisms/tom-mechanism-cases.md` — 톰 수집 145건 (292KB)
- `poe2/mechanisms/jerry-mechanism-combos.md` — 교차 조합 12선 (초기)
- `poe2/mechanisms/synergy-reassembly-v1.md` — '부산물→연료' 재조립 심사
- `poe2/mechanisms/greentusk-slicing-winds-mechanism.md` / `poe2/mechanisms/greentusk-slicing-winds-mechanism-summary.md` — 초록엄니+저미는 바람 무기 세트 충전·방어구 파괴 메커니즘 분해 (2026-12-23, 파동 무기 귀속 미확인)
- `poe2/mechanisms/rule-break-uniques-synergy.md` / `poe2/mechanisms/rule-break-uniques-synergy-summary.md` — 규칙 파손 문구 고유템 3종(공허한 포효·칭송받는 망자·경계 감개) 시너지 탐색 (2026-12-23)
- `poe2/mechanisms/honoured-dead-full-life.md` / `poe2/mechanisms/honoured-dead-full-life-summary.md` — 칭송받는 망자 풀피 조건부 전수·완전 파괴 유지·빌드 그림 3종 (2026-12-23, 간주 상호작용 가정)
- `poe2/mechanisms/autobomber-ritualist-analysis.md` — 리추얼리스트 오토봄버 가이드 분해·고정/자유 부위·약점 (2026-12-23)
- `poe2/mechanisms/dcinside-build-study.md` — 디시 빌드글 9개 템플릿 섹션·15개 패턴 정리
- 용도: 빌드 해킹 뼈대. 새 후보와 기존 케이스 중복 대조.

## 기준 빌드 · 빌드 가이드 — `poe2/builds/`
- `poe2/builds/comet-baseline-190.md` — Spark Comet Stormweaver 190판 해킹 기준 (2026-12-22)
- `poe2/builds/tom-radiant-grief-ritualist.build` — [톰] 리추얼리스트 광휘 오토봄버 SC 18~100렙 `.build` (2026-12-23)
- `poe2/builds/tom-sandblast-no-ae-master-at-arms.build` — [톰] 톰과제리의모험(마스터 앳 암즈) 사구의 모래 방폭 제거판 `.build` · 2027-01-02 재정리 (중복 53건 제거, 세트 1/2/3 순서 반영)
- `poe2/builds/sheri-ice-shot-sc-43-100.build` / `poe2/builds/sheri-ice-shot-sc-43-100-close.build` / `poe2/builds/sheri-ice-shot-sc-43-100-long.build` — 셰리 아이스샷 `.build` 3종
- 가이드: `poe2/builds/jerry-grasp-blood-mage-guide.md` · `poe2/builds/sheri-ice-shot-guide.md` · `poe2/builds/sheri-lich-guide.md` · `poe2/builds/toodles-ice-snipe-guide.md` · `poe2/builds/toodles-spinehail-guide.md` · `poe2/builds/tom-talisman-wolf-heatshiver-guide.md`

## 메모 — `poe2/notes/`
- `poe2/notes/magic-find-rarity-dcinside-494678.md` — 매찬 곱연산 구조·경로석 옵션별 증폭표 (디시 494678 정리, 수치 미검증)
- `poe2/notes/farming-trending-2026-12-26.md` — 최근 1~2일 유행 돈벌이 5개 정리 (왓슨, 수익은 보고치·미검증)
- `poe2/notes/farming-trending-2026-12-27.md` — 아침 파밍 확인, 새 방법 없음·시세 교차 확인 (왓슨, 수익은 보고치·미검증)
- `poe2/notes/patch-1-0-1-detailed-2026-12-24.md` / `poe2/notes/patch-1-0-1-summary-2026-12-24.md` — 1.0.1 패치(2026-12-23) 쉽게 정리·빌드 영향

## 아이템 필터 — `poe2/filters/`
- `poe2/filters/tom-radiance-early-map.filter` — [톰] 초반 맵핑(T1–T5, 64렙 리추얼리스트 오토봄버) 오버레이. NeverSink 2 – 1.0.3 – 2-SEMI-STRICT 베이스에 TOM 커스텀 Show 블록만 추가 (START..END 삭제 시 원본 복원)

## 화폐 차익 — `poe2/arbitrage/`
- `poe2/arbitrage/scan.py` — poe.ninja 통화 쌍 차이 20% 이상만 후보, 없으면 후보 없음 출력 (셰리)
- `poe2/arbitrage/scan_digest.py` — GGG 시간별 다이제스트 기반 삼각 차익 스캐너 (하한 마진·최대 수량)
- `poe2/arbitrage/tom_scan_digest.py` — [톰] 독립 사본 v0.4 (이상 신호 분리·3시간 연속 유지·거래량 100/마진 40%·엑잘 환전 추정 골드 115/개 반영)
- `poe2/arbitrage/scan_pairs.py` — poe2scout 쌍별 데이터 스캐너
- `poe2/arbitrage/calc.py` — 인게임 호가 비율 단위 강제 닫힌 순환 계산기 (통화 쌍 일반화, 소수 비율·거래 단위 잔량 지원)

## 도구 — `poe2/tools/divcheck/`
- `poe2/tools/divcheck/tom_divcheck.py` — [톰] v2.0.1 화폐거래소 호가 OCR & 계단식 차익 계산기 (`<` 줄 제외·이진화 135·1자리 복제·좌우 소수점 복원·`엑잘×120` 골드 추정·`KeyError` 수정)
- `poe2/tools/divcheck/v3/` — [합체판] 셰리 껍데기/엔진(`engine.py`·`overlay.py`·`test_engine.py`, 12/12 OK) + 톰 v2.0.1 검증 OCR(`ocr_bridge.py`·품목명/방향 자동 차단·실시간 환율 조회 실패 경고) + `README.md`

## 사용 규칙 (한도 절약 · 실수 방지)
- 사전·대용량 케이스 파일(`tom`, `jerry` 포함)은 **통째로 열지 않는다.** `grep`으로 필요한 줄만 꺼낸다.
- 이름은 이름 사전 먼저, 없으면 `poe2db`. 지어내지 않는다.
- 툴팁은 `poe2/dicts/tooltip-condition-index.md`에서 먼저 찾고 해당 항목만 연다.
- **새 접합부 검증**: `poe2wiki`·공식 패치노트(배타 선택·무기 교체 버프 삭제·쿨타임) 먼저 확인.
- **수치·DPS 비교**: 브라우저 스샷 금지. 데이터 파일·수식으로 먼저 계산한다.
- 단점·미검증·제약을 장점보다 먼저 적는다.
- 새 파일 추가·개수 변경 시 이 목록도 같이 고친다.
