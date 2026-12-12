# 🏹 PoE2 1.0 린치 HC 스타터 — 파일 내려받기

| 파일 | 내용 |
| --- | --- |
| [`poe2-1.0-lich-hc.filter`](poe2-1.0-lich-hc.filter) | 위치 → 리치 카오스 DoT(ED + Contagion + Decay/Soul Extraction) 하드코어 스타터 필터 · **v1.1** · 13,933 bytes · ASCII — 2026-12-12 BaseType/Class 1.0 명칭 전수 검증(불러오기 실패 수정) |
| [`poe2-1.0-lich-hc-guide.md`](poe2-1.0-lich-hc-guide.md) | 같은 빌드의 **1.0 정식 오픈 기준 가이드** — 스킬·보조 젬·전직·호신부·지역명을 **인게임 한국어 명칭**으로 정리(액트별 진행·젬 링크·방어·필터 설계 근거·미확인 항목) |

- 받는 주소(브라우저에서 열어도 됨):
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.filter>
  - <https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc-guide.md>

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
