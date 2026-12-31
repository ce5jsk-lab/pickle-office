# poe2/dicts — 화폐 사전 · 골드 수수료 표

## `gold_fees.json` — PoE2 1.0 화폐 거래소 고정 골드 수수료

- **경로**: `poe2/dicts/gold_fees.json`
- **출처**: poe2db.tw `Currency_Exchange` (us 본문 + kr 한글명 교차 확인, 728종) · 2026-12-30 추출
- **값의 의미**: 거래소에서 **받는** 아이템 1개당 고정 골드(`Gold cost per unit received`). 지급 통화에는 골드가 붙지 않는다.
- **수록 수**: `by_id` 728 · `by_en` 728 · `by_ko` 727 (한글 동명 2종 `분해의 수호하는 룬`은 수수료가 둘 다 1,000이라 값은 유일)

### 포맷

```json
{
  "meta": {
    "title": "...", "source": "...", "source_urls": ["..."],
    "fetched_at": "2026-12-30T00:04:44+09:00",
    "fee_semantics": "받는 1개당 고정 골드 ...",
    "counts": {"by_id": 728, "by_en": 728, "by_ko": 727},
    "verification": {...}, "discrepancies": [...], "ko_duplicates": [...], "notes": [...]
  },
  "by_id": {"CurrencyModValues": 800, "CurrencyRerollRare": 160, "...": 0},
  "by_en": {"Divine Orb": 800, "Chaos Orb": 160, "...": 0},
  "by_ko": {"신성한 오브": 800, "카오스 오브": 160, "...": 0}
}
```

- `by_id` 키 = `Metadata/Items/...` 경로의 **마지막 조각**(`name-dictionary-currency.md`의 백틱 ID와 같은 규칙). 예: `Metadata/Items/Currency/CurrencyModValues` → `CurrencyModValues`.
- `by_en` = 영문 정본명, `by_ko` = 한글 정본명(`name-dictionary-currency.md`와 poe2db kr 페이지 100% 일치).
- `meta.fetched_at`·`meta.discrepancies`(예: `Orb of Augmentation` poe2db 20 vs poewiki 200)에 출처와 불일치 메모.

### 읽는 법 (divcheck/v3 등에서)

`divcheck/v3`는 이제 이 파일을 `poe2/tools/divcheck/v3/gold_fees.py` 로더로 앱니다 (`engine.evaluate` · `maker_calc.analyze_maker`).
`load_gold_fees()` → `{meta, by_id, by_en, by_ko}`, `gold_fee(name)` → 한글명(`by_ko`) → 영문명(`by_en`) → 내부 ID(`by_id`) 순으로 받는 1개당 고정 골드(없으면 `None` → 화면은 기존처럼 `환전 골드 — (미추정)`/골드 줄 없음 폴백).

아래처럼 경로만 이어 쓰면 다른 도구에서도 바로 읽힌다.

```python
import json
from pathlib import Path

GOLD_FEES_PATH = Path(__file__).resolve().parents[3] / "dicts" / "gold_fees.json"  # poe2/dicts/gold_fees.json
gold_by_id = json.loads(GOLD_FEES_PATH.read_text(encoding="utf-8"))["by_id"]

fee = gold_by_id.get(item_scope)          # 없으면 None → "골드 미확인"으로 정직 표시
fee_out = gold_by_id.get("CurrencyModValues")   # 신성한 오브 800
# 왕복(buy → item → sell) 골드 = item_qty * fee(item) + out_qty * fee(y)
```

### `tom_scan_digest.py` 연동 (v0.7, 2026-12-30)

`poe2/arbitrage/tom_scan_digest.py`가 이 파일을 자동으로 읽어 모든 후보 entry에 아래를 추가한다.

| 필드 | 의미 |
|---|---|
| `est_gold_per_div` | 1D(디바인)어치 `buy_cur` x 투입 → item 매수 → y 매도 왕복의 예상 골드 수수료 = `item_qty * fee(item) + out_qty * fee(y)` (정수). 미등록이면 `null` |
| `profit_per_10k_gold` | 1만 골드당 수익, 단위 **DIV** = `(avg_margin/100) * 10000 / est_gold_per_div`. 미등록이면 `null` |
| `gold_note` | 정상 `""`, 미등록 `"골드 미확인"` |

- `item_qty = x_per_div / (x per item)`, `out_qty = item_qty * (y per item)` — 체결량 가중 평균 비율 기준. 환전 다리(y→x)의 골드 수수료는 포함하지 않는다.
- pending JSON 최상위 `gold_fees` 블록에 출처·`fetched_at`·계산식·`unknown_in_output`(출력 중 미확인 수)을 남긴다.
- `gold_fees.json`이 없거나 해당 품목이 없으면 숫자를 지어내지 않고 `null` / `골드 미확인`으로 표시한다.

## `exchange_categories.json` — 화폐 거래소 15개 카테고리 분류 (차트 탭용)

- **경로**: `poe2/dicts/exchange_categories.json`
- **출처**: poe2db.tw `Currency_Exchange` 본문의 h5 카테고리 15개(인게임 거래소 탭 순서) · 2027-01-01 재확인(페이지 내용 2026-12-30 스냅샷과 100% 동일)
- **수록 수**: `by_id` 728종 전부 카테고리 1개씩 — 미분류 0
- `meta.order` = `화폐 · 에센스 · 환영 · 균열 · 심연 · 앗지리의 사원 · 조각 · 룬 · 의식 · 영혼 핵 · 우상 · 미가공 젬 · 탐험 · 젬 · 정복자`
- `by_id` 키는 `gold_fees.json`과 같은 내부 ID(경로 마지막 조각). 카테고리별 종목 수는 `meta.counts`.
- 분류 근거: 페이지 h5 아래 각 품목의 한글명·수수료를 728종 전수 추출 → `gold_fees.json`의 ID↔영문명과 대조(영문명 중복 0, 한글명은 `name-dictionary-currency.md` 702종과 100% 일치).
- 이 파일에 없는 ID는 `price_chart.py`가 `기타`로 묶는다(임의 추정 없음).

## 다른 사전 파일

- `name-dictionary-currency.md` — 화폐·징조·룬·에센스 등 702종 영문/한글/내부 ID 사전
- `name-dictionary-passives.md`, `name-dictionary-toodles.md` — 패시브·보조 등 이름 사전
