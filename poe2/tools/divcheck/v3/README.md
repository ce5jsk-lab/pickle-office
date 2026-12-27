# 환차익 오버레이 v3 (`poe2/tools/divcheck/v3/`)

셰리 껍데기/엔진(`engine.py` · `overlay.py` · `test_engine.py`) + 톰 `v2.0.1` 검증 OCR(`ocr_bridge.py` → `../tom_divcheck.py` 재사용) 통합판.

## 실행 (Windows)

```powershell
cd poe2\tools\divcheck\v3
python overlay.py
```

- **단축키 (`Ctrl` 충돌 0% 기본값 · 설정창에서 자유 변경!)**:
  - `Alt+1` — 1회 캡처 (`1/2 매수` → `2/2 매도` 자동 판정)
  - `F8` — 편집 모드 전환 (기본 클릭 통과, 편집 중 `⚙` 버튼으로 설정창 오픈)
  - `F7` — 초기화
  - `F10` — 종료
- **자동 안전장치**:
  - 품목명·방향 OCR 자동 차단 (`신비한 합금` + `재빠른 합금` 혼합 방지)
  - `<` 미공개 구간 제외 · 계단식 호가 소비 · 정수 올림
  - 골드 공식: `매매 골드(설정값) + 실제 투입 엑잘 × 120원`
  - 신선도 60초 초과 회색 경고
  - 환율 자동 조회 실패 시 폴백 없이 경고
  - OCR 보정 행 `⚠` 표시 · `last_capture.png` 저장 토글 기본 끔
- **단독 테스트**:
  ```powershell
  python -m unittest test_engine -v
  ```
