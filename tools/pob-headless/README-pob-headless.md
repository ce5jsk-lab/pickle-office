# PoB headless 사용법 (투들스 세팅, 2026-12-20)

화면 없이 Path of Building(PoE2) 계산 엔진만 돌려 빌드 XML의 수치를 뽑는 방법.
사용자가 GitHub에서 받은 PoB 코드 실행을 2026-12-20 13:21 KST에 명시 승인함.

## 구성 (이미 세팅됨, ~/workspace/pob/)

- `PathOfBuilding-PoE2/` — 공식 저장소 sparse 클론(src만), 커밋 `f32fc1e` (dev)
- `tools/luajit/bin/luajit` — LuaJIT 2.1 (사용자 공간 소스 빌드)
- `tools/lua/` — 런타임 라이브러리
  - `xml.lua`, `dkjson.lua`, `base64.lua`, `sha1.lua`: 저장소의 `runtime-win32.zip` 안 `lua/`에서 추출
  - `lua-utf8.lua`: 순수 Lua 대체 구현 (PoB는 reverse/gsub/find/sub/match/next만 사용)
  - `sha2.lua`: **스텁**. PoB는 PoE OAuth 로그인에만 쓰므로 계산에는 영향 없음. 실제 인증에 쓰지 말 것
- `probe.lua` — 빌드 XML을 로드해 핵심 수치를 출력하는 스크립트
- `run-pob.sh` — 실행 래퍼

## 실행

```bash
~/workspace/pob/run-pob.sh ~/workspace/pob/falling-thunder.xml
```

출력: AverageDamage, TotalDPS, CombinedDPS, Speed, PowerCharges(Max),
ProjectileCount, RemovablePowerCharges, 메인 소켓 그룹 젬 목록 등.
한 번 실행에 약 6초. **stdin은 반드시 `/dev/null`로 닫을 것** — 오류 시
HeadlessWrapper가 `io.read`로 입력을 기다리며 멈춘다 (래퍼가 처리함).

## 빌드 코드 → XML

pobb.in 코드는 base64url + zlib 압축된 XML이다. 풀어서 `.xml`로 저장하면 된다.
예시 파일: `falling-thunder.xml` (TovaDough, pobb.in/aGcKH4xoJMP_)

## 변형 실험 방법

XML을 복사해 속성만 바꿔 다시 돌리면 된다. 검증된 예:

- 젬 퀄리티 토글: 해당 `<Gem ... nameSpec="Falling Thunder" quality="20">`의
  quality를 0으로 → `falling-thunder-q0.xml`
- 충전 수 고정: Config에 `<Input name="overridePowerCharges" number="5"/>` 추가
  (usePowerCharges가 켜져 있어야 함) → `ft-c5-q20.xml` 등

주의: `statSetIndex`/`statSetIndexCalcs`를 바꿔도 이 빌드에선 수치가 안 변했다.
어느 부위(근접/투사체) 수치인지는 `probe.lua`가 출력하는 skillCfg flags로 판정한다
(ModFlag.Projectile=0x400, Melee=0x100 — `src/Data/Global.lua` 참조).

## 함정 (세팅하며 겪은 것)

1. 진입 파일 7개가 `#@ SimpleGraphic` 마커로 시작해 LuaJIT가 파싱 못 함
   → `probe.lua`가 dofile/loadfile을 감싸 첫 줄을 걷어냄. 저장소 파일은 수정하지 않음.
2. `xml` 등 런타임 라이브러리가 src에 없음 → 위 `tools/lua/` 필요.
3. PoB가 전역 `arg`를 덮어씀 → 인자는 로드 전에 저장해야 함.
4. 트리 노드 missing 경고가 몇 개 뜨지만 계산은 원본 수치와 정확히 일치함.

## 재세팅이 필요하면

```bash
git clone --depth 1 --branch dev --filter=blob:none --sparse \
  https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2.git
cd PathOfBuilding-PoE2 && git sparse-checkout set src
# luajit 소스 빌드 후 tools/luajit 에 설치, runtime-win32.zip에서 lua/*.lua 추출
```
