# PoE2 작업 지침서 · 자산 목록

- 게임 버전: PoE2 1.0 (Conquerors of Wraeclast)
- 작업 시작 전 **이 파일만** 먼저 읽는다. **2KB 이내(한 화면)** 유지.

## 이름 사전 (영문-한글)
- `poe2/name-dictionary-passives.md` — 패시브 주목 1,064 + 핵심 38 (셰리)
- `poe2/name-dictionary-toodles.md` — 스킬·보조·고유템·룬·전직·키워드 **3,188개** (투들스, 제리 보완)
- 용도: 이름 번역. 없으면 지어내지 말고 `poe2db` 확인.

## 툴팁 사전 (기준: 20렙·퀄 0%, 출처 poe2db)
- `poe2/tooltips-skills.md` — 스킬 218 + 정신력·메타 73 (셰리)
- `poe2/tooltips-supports.md` — 보조 원 젬 572 → 계열 455 (셰리)
- `poe2/tooltips-passives-sheri.md` — 주목 앞 절반 532 + 핵심 38 (셰리)
- `poe2/tooltips-passives-toodles.md` — 주목 뒤 절반 532 (투들스)
- `poe2/tooltips-uniques.md` — 고유템 512 (투들스)
- `poe2/tooltips-ascendancy-runes.md` — 전직 주목 264 + 룬 226 (투들스)
- `poe2/tooltip-condition-index.md` — 조건 문구 색인 (투들스)
- 용도: 비틀 지점 찾기. 색인에서 후보 뽑고 해당 항목만 연다.

## 메커니즘 케이스 · 재조립
- `poe2/foreign-mechanism-cases-v2.md` — 외국 빌드 20개
- `poe2/mechanism-cases-dcinside.md` / `-detailed.md` — 디시 20개
- `poe2/jerry-mechanism-cases.md` — 제리 수집 53종 (215KB)
- `poe2/tom-mechanism-cases.md` — 톰 수집 145건 (292KB)
- `poe2/jerry-mechanism-combos.md` — 교차 조합 12선 (초기)
- `poe2/synergy-reassembly-v1.md` — '부산물→연료' 재조립 심사
- 용도: 빌드 해킹 뼈대. 새 후보와 기존 케이스 중복 대조.

- `poe2/greentusk-slicing-winds-mechanism.md` / `-summary.md` — 초록엄니+저미는 바람 무기 세트 충전·방어구 파괴 메커니즘 분해 (2026-12-23, 파동 무기 귀속 미확인)
- `poe2/rule-break-uniques-synergy.md` / `-summary.md` — 규칙 파손 문구 고유템 3종(공허한 포효·칭송받는 망자·경계 감개) 시너지 탐색 (2026-12-23)
- `poe2/honoured-dead-full-life.md` / `-summary.md` — 칭송받는 망자 풀피 조건부 전수·완전 파괴 유지·빌드 그림 3종 (2026-12-23, 간주 상호작용 가정)
- `poe2/patch-1-0-1-detailed-2026-12-24.md` / `patch-1-0-1-summary-2026-12-24.md` — 1.0.1 패치(2026-12-23) 쉽게 정리·빌드 영향

## 기준 빌드
- `poe2/comet-baseline-190.md` — Spark Comet Stormweaver 190판 해킹 기준 (2026-12-22)
- `poe2/tom-radiant-grief-ritualist.build` — [톰] 리추얼리스트 광휘 오토봄버 SC 18~100렙 `.build` (2026-12-23)

## 파밍 · 경제
- `poe2/magic-find-rarity-dcinside-494678.md` — 매찬 곱연산 구조·경로석 옵션별 증폭표 (디시 494678 정리, 수치 미검증)
- `poe2/autobomber-ritualist-analysis.md` — 리추얼리스트 오토봄버 가이드 분해·고정/자유 부위·약점 (2026-12-23)

## 사용 규칙 (한도 절약 · 실수 방지)
- 사전·대용량 케이스 파일(`tom`, `jerry` 포함)은 **통째로 열지 않는다.** `grep`으로 필요한 줄만 꺼낸다.
- 이름은 이름 사전 먼저, 없으면 `poe2db`. 지어내지 않는다.
- 툴팁은 `tooltip-condition-index.md`에서 먼저 찾고 해당 항목만 연다.
- **새 접합부 검증**: `poe2wiki`·공식 패치노트(배타 선택·무기 교체 버프 삭제·쿨타임) 먼저 확인.
- **수치·DPS 비교**: 브라우저 스샷 금지. 데이터 파일·수식으로 먼저 계산한다.
- 단점·미검증·제약을 장점보다 먼저 적는다.
- 새 파일 추가·개수 변경 시 이 목록도 같이 고친다.
