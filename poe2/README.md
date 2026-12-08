# PoE2 1.0 린치 HC 스타터 — 파일 내려받기

| 파일 | 설명 |
| --- | --- |
| [`poe2-1.0-lich-hc.filter`](poe2-1.0-lich-hc.filter) | 위치/리치 카오스 DoT(ED + Contagion + Decay) 하드코어 스타터 필터 |
| [`poe2-1.0-lich-hc-guide.md`](poe2-1.0-lich-hc-guide.md) | 같은 빌드의 1.0 패치 반영 가이드(액트별 진행·젬·방어·필터 설계 근거) |

## PC에 바로 받기 (PowerShell)

**필터** → `Documents\My Games\Path of Exile 2\`

```powershell
$d="$env:USERPROFILE\Documents\My Games\Path of Exile 2"; New-Item -ItemType Directory -Force -Path $d | Out-Null; Invoke-WebRequest "https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.filter" -OutFile "$d\poe2-1.0-lich-hc.filter"
```

**가이드** → `Documents\`

```powershell
$d="$env:USERPROFILE\Documents"; Invoke-WebRequest "https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc-guide.md" -OutFile "$d\poe2-1.0-lich-hc-guide.md"
```

`Invoke-WebRequest`가 막히면 같은 줄에서 명령만 바꿔 쓰면 됩니다:

```powershell
curl.exe -L -o "$env:USERPROFILE\Documents\My Games\Path of Exile 2\poe2-1.0-lich-hc.filter" "https://raw.githubusercontent.com/ce5jsk-lab/pickle-office/main/poe2/poe2-1.0-lich-hc.filter"
```

## 인게임 적용

1. 게임 실행 → **Esc → Options → Game → Filters** → 목록 새로고침 후 **`poe2-1.0-lich-hc`** 선택
2. 필터 폴더는 `Documents\My Games\Path of Exile 2\` **바로 아래**여야 합니다(하위 `OnlineFilters` 폴더 아님).
3. 필터가 목록에 안 보이면 인게임에서 필터 드롭다운을 새로고침하거나 게임을 한 번 재시작하세요.

> 필터를 지우거나 바꿔도 캐릭터에는 영향이 없고, 인게임에서 필터를 **None**으로 되돌리면 원래대로 보입니다.
