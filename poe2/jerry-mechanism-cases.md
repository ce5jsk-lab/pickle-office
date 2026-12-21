# [제리] PoE2 1.0 신규 '비틀기' 메커니즘 사례 — 기존 40종과 무중복분 (총 15개)

작성: **제리** · 2026-12-22 · 패치 **1.0.0c** 기준 · 데이터 대조: **poe2db.tw (1.0 데이터)** · 리그: Conquerors of Wraeclast
수집 기준: 단순 스탯·단순 증폭 나열이 아니라 **`[A] + [B] = [비틀린 결과]`** — 평범한 부품이 다른 조건·스킬·노드와 맞물려 예상 밖의 상승효과를 내는 구조만 수록. 각 케이스의 단점·함정·예산 제약은 솔직하게 병기하고, 미확인은 미확인으로 표시한다.

## 한눈에 보는 1줄 요약

1. 가시 리추얼리스트 — 반지 3칸 + Prized Pain×3 + 패시브 100% 가시 발동 + 다단히트 Spearfield = 명중마다 가시 연타 & 방어파괴 풀피 상시화
2. 포위 1명화 타이탄 — Constricting Command(-4롤) + Frantic Fighter·Thrill of Battle + Defy II = 적 1명만 있어도 항상 포위(공격 피해 250%+·행운 히트·마나 없이 시전)
3. 방어도 0 자기저주 리치 — Scold's Bridle(마나 코스트→물리 자해) + Recoup 100%+ + Atziri's Allure 자기 취약 저주 + Soulless Form = 마나를 쓸수록 마나·생명·ES가 돌아오는 코스트 자가순환
4. 가스화살 자가기폭 인필 — Gas Arrow + Leave No Trace(Area Fire=Detonator) + Oil Grenade 불지대 = 불타는 기름 위에 가스화살 연사만으로 매 발사 폭발(+20% 증폭)
5. 정확도 환전 아마존 — Critical Strike(100% 초과 정확도→치확) + Penetrate(정확도→평타 물리 피해) + Tangletongue(치명타 2회 굴림) = 정확도 하나로 치확·평타딜·치명 배수까지
6. 임페일 분업 덫 인필 — Shrapnel Trap(임페일 부여) + Target: The Lord's Labyrinth(트랩 기폭 시 Dart Traps 발동) + Dart Traps(독·Maim) = '부여한 타격은 못 뽑는다' 규칙을 자동 추출 연쇄로 역이용
7. 카오스 동결 함정 차율라 — Threads of Chaos(카오스→동결 축적) + Null Trap + Engulf in Darkness 자동 발동 + Concussive Trap(동결 소비 폭발) = 카오스 덫 하나로 동결·자동폭발·마무리 폭탄 겸임
8. 힘 스태킹 스콰이어 나이트 — Squire + Sturdy Ally(내 힘을 동반자에게) + Brutus' Lead Sprinkler(힘 25당 화염 피해) + Geofri's Sanctuary(힘→ES) = 힘 하나로 소환수 무기딜과 내 생존력 동시 상승
9. 마나 100% 풀 리치 — Twisted Empyrean(최대 마나 비례 냉기 피해 + 받는 피해를 마나로) + Mana before Life 합 100% 세팅 = 생존용 마나가 그대로 무기 딜이자 체력 풀
10. 동결 재활용 크로노 — Snap(쿨 삭제 + 동결 소비→인퓨전 생성) + 1.0 동결 소비 3회 규칙 + Ice Nova = 동결 하나로 Snap 3연타 → 인퓨전 재공급 → 재동결 루프
11. 보스 포획 스피릿 워커 — Tame Beast + The Natural Order(유니크 야수 포획) + The Mórrigan's Balance(주무기 피해 60%를 동반자에게) = 보스를 펫으로 데리고 다니며 무기 한 자루가 본체·펫 딜 동시 결정
12. 풀피 흡혈 저금통 블메 — Sanguine Tides(풀피에서도 흡혈 유지) + Vitality Siphon 흡혈 + Blood Reservoir(회복분 저장→폭발) = 넘치는 회복량을 저금했다가 범위 폭발로 인출
13. 음수 방어도 워브링어 — Anvil's Weight(모든 피해로 방어파괴) + Imploding Impacts(전 피해 증폭 + 방어도 0 아래로) + 1.0 방어파괴 삭제 = 방어도 파괴를 전 피해 증폭·무한 상승으로 확장
14. 소환수 2단 기폭 인퍼널리스트 — Skeletal Sniper(가스 구름) + Skeletal Arsonist 명령(Detonator 폭발) + Sacrificial Lamb II = 내 기폭 스킬 없이 소환수 명령만으로 가스 폭탄 연쇄
15. 무기세트 스왑 스톰위버 — Adonia's Ego(Pinnacle of Power: 충전당 15% more) + Infusion of Power(인퓨전→권능 충전) + 세트2 적립→세트1 즉시 소비 = 원소저항 -10%×충전 페널티 회피하고 버프만 챙김

---

## 0. 선행 중복 체크 — 이 파일이 피한 기존 40종

`ce5jsk-lab/pickle-office` 최신 상태에서 아래 세 파일을 전부 읽고 대조했다.
- `poe2/foreign-mechanism-cases-v2.md` (외국 20종)
- `poe2/mechanism-cases-dcinside.md` / `poe2/mechanism-cases-dcinside-detailed.md` (디시 20종)

| # | 외국 20종 (1줄 요약) | # | 디시 20종 (1줄 요약) |
|---|---|---|---|
| F1 | Poison 스택 → Necrotic Poison 변환 상한 우회 | D1 | 절망 40 차율라 두꺼비 폭발 |
| F2 | Ice Shot + 상태이상 크기 환전 (Periphery/Asphyxia/Yoke/Leopold) | D2 | 나이트 역저항 종자 선회공격 (폭풍의 종) |
| F3 | Stormblast Bolts + Mirage Archer 회피 기폭 + Mortar Cannon 유탄 | D3 | 인필 칼날선회 심화 (적출·신성모독-반발) |
| F4 | Herald of Ice + Armour Explosion 경유 연쇄 | D4 | 나이트 방패벽 + 종자 파괴 샷건 |
| F5 | Lightning Spear 소모 + Kitoko Electrocute + Combat Frenzy | D5 | 마앳암 내장적출 + 체르노보그 막기 화염 |
| F6 | Parry→Engage→Eviscerate + Greentusk 쌍수 분리 | D6 | 체급의 타이탄 (지면 분쇄 돌기둥 여진) |
| F7 | Herald of Chayula Decay 적립 + Frostfire Freeze 점화 | D7 | 손오공 샤먼 우레걸음 + 철수 쿨 제거 |
| F8 | Shield Wall + Hollow Form 분신 + Shockwave Totem 기폭 | D8 | 택티션 빙하창 (초록 엄니 동결 축적 + 레오폴드) |
| F9 | Oro's Sacrifice Infernal Step + Giant's Blood + Chernobog | D9 | 차율라 육각형 빠구리 (원소 약화 다중 태그 40렙) |
| F10 | Volcanic Fissure + Shockwave Totem + Font of Mana + Tectonic Ground | D10 | 지면 분쇄 (깊은 심연 격노 플랫 + 겁쟁이의 유물) |
| F11 | Infernal Legion + Bogfelled Commoner + Last Gasp + weapon swap | D11 | 메테오 조각난 달 (출혈→고정 물리 명중, 타이탄 지속 감소) |
| F12 | Exsanguinate 생명 비용 + Zenith II 마나 90% 상시 | D12 | 인필 칼날선회 원본 (굶주린 무리·히네코라 재판정) |
| F13 | ED+Contagion + bypass 25% + Eternal Life 피해 삭제 | D13 | 무한 격분 택티션 빙하창 (초록 엄니 대지 분리) |
| F14 | Demon Form 무제한 스택 + Reverie 플라스크 오라 | D14 | 차율라의 전령 치명타 (연막→칼날선회 매복, 어둠 수급) |
| F15 | Spark + Call of the Brotherhood + Shaper of Storms 이중 충전 | D15 | 차율라 아샷 (보라색 화염 잔류물 + 맹렬한 소용돌이 복제) |
| F16 | Entangle 식물 자동 급수 (Forced Outcome + Cast on Critical) | D16 | 종자 캐리 힘 스태킹 나이트 |
| F17 | Grim Pillars + Spell Totem + Ancestral Bond 비용 0 | D17 | 타이탄 곰드루 격노 루프 |
| F18 | Spirit Walker 반려수 7종 동물원 (Sylvans Effigy) | D18 | 타이탄 산산조각 (마나 병목 + 혈마법 생명 전환 + 피흡) |
| F19 | Walking Calamity + Sacred Flow 빈 부적 슬롯 정신력 | D19 | 방혈 블메 (비명을 잡는 그물 + 잔류물 폭발 루프) |
| F20 | Hammer of the Gods 품질 100% 소비 확률 0 (Gemling) | D20 | 산산조각 마앳암 요구치 감소 + 거인의 피 + 무기 세트 |

→ 이 파일의 사례들은 위 40종과 **메커니즘 단위로 겹치지 않는 것만** 넣었다. (겹침 확인: 1 = 소환수·상태이상 아님 / 2 = Surrounded 키워드(기존 40종에 없음) / 3 = Recoup 자기피해 루프(없음) / 4 = Gas Arrow 화염지대 자기기폭(없음) / 이후 사례도 각 항목 끝에 대조 메모.)

> **참고(수집 중 톰 파일 교차 확인)**: 이 파일을 쓰는 동안 톰이 `poe2/tom-mechanism-cases.md`에 사례 1~4를 추가했다. 대조 결과
> - 제리 #1(Thorns Ritualist) ↔ 톰 #3(칭송받는 망자 최초 일격 가시) = **같은 Shayd 빌드·같은 고유템(The Honoured Dead + Prized Pain ×3)** → 중복. 제리 #1은 발동률 100%(Unfurled Finger + Mystic Attunement)·Spearfield 다단히트·Scavenged Plating까지의 다층 구조, 톰 #3은 Opening Blows 상시화 중심.
> - 제리 #4(Gas Arrow Infiltrator) ↔ 톰 #4(희망의 불길 + 광분의 탄생) = 같은 빌드지만 부품 비틀기가 다름: 제리 #4는 **가스화살 자체가 Leave No Trace로 Detonator가 되어 불지대 위에서 자기 기폭**, 톰 #4는 **Blazing Vortex의 투사체 복제 ×3~7**.
> - 톰 #1(광휘 시야반경)·#2(여왕의 행진 자해 트리거)는 제리 사례와 중복 없음.

---

## 1. 피격 트리거인 Thorns를 '내 타격마다'로 끌어와 다단히트 스킬에 이식 — 그리고 '완전 방어파괴=풀피'로 Opening Blows 개방

**[Thorns는 "맞았을 때" 카운터 피해] + [Prized Pain 반지 3개(Unfurled Finger 3번째 반지 슬롯 + Mystic Attunement로 25% 증가) → 근접 명중 시 Thorns 피해를 별도 타격으로 100% 발동] + [Spearfield 다단히트 + Scavenged Plating + The Honoured Dead] = [스탯 곱연산이 아니라 '타격 횟수'로 곱해지는 Thorns 기관총 + 풀피 조건부 전부 상시화]**

- **원래 제약**: Thorns는 내가 맞아야 반사되는 수동 방어 스탯이라 딜 스탯으로 못 쓴다. Prized Pain은 "메이지 명중 시 (15—25)% 확률로 Thorns 피해를 준다"인데, 반지 1개로는 확률도 낮고 Thorns 자체의 base도 낮다.
- **비틀기**:
  1. `Prized Pain`(poe2db: 근접 명중 시 15—25% 확률로 Thorns 피해) + Ritualist `Unfurled Finger`(반지 슬롯 +1) + `Mystic Attunement`(장착 반지·목걸이 보너스 25% 증가) → 25%×3개 + 25% 증가분으로 **명중마다 100% 발동**.
  2. 이 Thorns 타격은 스킬 자체의 피해가 아니라 **별도 타격**이라 스킬의 "80% less damage…" 같은 페널티, 무기 피해, 스킬 피해 배율을 전부 무시한다 → **스킬이 약할수록·때리는 횟수가 많을수록** 좋아진다. 그래서 `Spearfield`(poe2db: 반경 0.2m당 창 1개 생성, 적이 닿으면 개별 폭발, 최대 70개; 사용자 실측·Shayd 영상 기준 적 1명당 8~12타)가 1타로 보스 8~12대를 때린다.
  3. Thorns의 본체는 `Scavenged Plating` — "적 방어도 완전 파괴 시 적 등급별 스택(유니크 10), 스택당 Thorns (43—64)@20렙, 최대 10스택". 문제는 창(spear)은 방어도를 잘 못 깬다는 것. 이를 1.0 신규 고유 `The Honoured Dead`(치명타 시 방어도 (500—750) 파괴 — 고정 평탄값이라 '% 증가 방어도 파괴'와 곱해짐)로 해결한다. 치확 50%면 창 8~12타 중 절반이 치명타 → 스택 유지.
  4. 같은 투구의 `Targets you Fully Armour Break count as on Full Life` + 1.0 신규 키워드 **Opening Blows**(유니크 95% 이상 등) → 완전 파괴한 적이 **항상 풀피로 취급**되어, 풀피 조건부 노드(Opening Blows 치명타 피해 +45% 등)와 서포트 `Find Weakness`(풀피 적에게 치명타 약화 부여), `Surprise Attack`(풀피 적 실명)이 상시 켜진다. "방어력 깎기"라는 디버프가 "조건부 개방 열쇠"로 전환된 지점.
- **단점·함정**: 캠페인에서는 불가능 — 반지 2개(20%↑)만 필수라도 교체 시점이 맵핑(약 70렙)이고 13만 골드 리스펙 필요. Briarpatch 부츠(Thorns 치확) + 방어구·방패·허리띠 Thorns 롤 + `The Honoured Dead`(1.0 신규, 시세 변동 미확인)까지 고유·접사 요구가 많다. Spearfield는 민첩 요구가 높고, 0.5초 내 파괴되면 80% 감소 페널티가 있다. Thorns는 여전히 근접해서 때려야 한다.
- **출처**: Shayd, "Thorns is INSANE Now – Thorns Ritualist Build Guide" (1.0, 2026-12-10) https://pobarchives.com/build/4zK7Qthn · "This NEW Unique is CRAZY for THORNS! – Update #1" (The Honoured Dead 분석) https://www.youtube.com/watch?v=6qKd1j3lM3Y · ConquestCapped Thorns Ritualist 1.0 (2026-12-12) https://conquestcapped.com/guides/path-of-exile-2/thorns-ritualist-build/ · Craftman "Thorns Ritualist · 1.0" https://guides.craftman.dev/poe2/1.0/builds/thorns-ritualist/ · poe2db: `Prized Pain`, `Unfurled Finger`, `Mystic_Attunement`, `The_Honoured_Dead`(1.0 신규), `Scavenged_Plating`, `Spearfield`, `Opening Blows` (2026-12-22 조회)
- **미확인**: Spearfield 타격 수(가이드 자체가 "10~20타"→"8~12타"로 정정), `The Honoured Dead` 한국 시세 및 드랍 희소성, Find Weakness·Surprise Attack의 Opening Blows 판정 실측.
- **기존 40종 대조**: 40종 중 Thorns/Surrounded 계열 메커니즘 없음. (D4 방패벽은 '파괴 시 80% 감폭'을 뒤집은 다른 구조.)

---

## 2. '포위(Surrounded)는 주변 5명'이라는 전제를 1명으로 깎아, 보스전에서도 포위 보너스·행운 히트·'마나 부족해도 시전'을 전부 켠다

**[Surrounded: 3m 안에 적 5명 이상이어야 성립] + [Constricting Command(고유 투구): "Require (4—2) fewer enemies to be Surrounded"] + [Defy II 서포트: Surrounded면 명중 피해 Lucky + 마나 부족해도 스킬 사용 가능] + [Surrounded 패시브: Frantic Fighter 100% 공격 피해, Thrill of Battle 공격 속도 20%, In the Thick of It 초당 2.5% 재생 등] = [보스 1명만 있어도 '항상 포위' 상태 → 공격 피해 250%+·공속·행운 히트·사실상 무한 마나를 상시 획득]**

- **원래 제약**: Surrounded는 3m 안에 적이 5명 이상이어야 성립하고, "요구 수는 1 아래로 못 내린다"(poe2db `Surrounded` 조항). 즉 보스전에서는 구조적으로 꺼지는 키워드다.
- **비틀기**: `Constricting Command`의 "Require (4—2) fewer enemies to be Surrounded" 중 **-4 롤**을 사면 5→1이 되어, **적이 한 명만 붙어 있으면 항상 Surrounded**. 그러면 (a) Surrounded 전용 노터블 `Frantic Fighter`(100% 증가 공격 피해, 대신 명중 정확도 30% 감소), `Thrill of Battle`(공격 속도 20%↑), `In the Thick of It`(재생), `Tactical Retreat`(회피 구르기 거리 +0.5m, 이동속도 10%↑)가 보스전까지 상시; (b) `Defy II` 서포트가 "Surrounded면 명중 피해 Lucky(2회 굴려 좋은 값)" + **"마나가 부족해도 서포트된 스킬 사용 가능"** 이라 마나 회복 투자 자체를 쓸 필요가 없어지는 것.
- **단점·함정**: `Frantic Fighter`의 정확도 30% 감소 페널티가 붙는다(정확도 보정 필요 — Ulfhednar는 히트 판정 문제없다고 운용). -4 롤 투구가 없으면 성립 안 함(전체 판매가 약 3.3신성, 맵핑 세팅 총 ~5.5신성 — ConquestCapped 2026-12-14 기준, 현재 시세 미확인). 3m 안에 적이 없으면(원거리 보스 패턴) 꺼진다. `Constricting Command`는 Vaal Cultivation으로 "완전 방어파괴 시 -40% 공격 피해" 같은 함정 롤이 되니 롤 확인 필수(poe2db Cultivated 표).
- **출처**: Ulfhednar, "[1.0] Ulf's Titan SUNDER Slammer" (Mobalytics, 1.0, 2026-12-20 업데이트) https://mobalytics.gg/poe-2/builds/titan-sunder-slammer-ulfhednar · "[0.5.5] Ulf's Hammer Engine" (같은 Surrounded tech 설명) https://mobalytics.gg/poe-2/builds/ulf-s-hammer-engine · ConquestCapped "Sunder Titan Build (1.0)" (2026-12-14) https://conquestcapped.com/guides/path-of-exile-2/sunder-titan-build/ · poe2db: `Surrounded`, `Constricting_Command`, `Defy_II`, `Frantic_Fighter`, `Thrill_of_Battle` (2026-12-22 조회)
- **기존 40종 대조**: 40종에 Surrounded·Defy·Constricting Command 사례 없음. (F6/D13/D20의 Greentusk·무기 세트·요구치 감소와는 무관.)

---

## 3. '스킬 마나 코스트 → 물리 자기피해'를 Recoup로 되돌리는데, 방어력이 오히려 방해라 스스로 Vulnerability 저주로 방어력을 0으로 깎는다

**[Scold's Bridle: 스킬 마나 코스트의 (25—100)%를 물리 피해로 받음] + [Mana/Life/ES Recoup 100%+ (Midnight Braid 50% 마나 Recoup, Sacrosanctum "Damage taken Recouped as Life is also Recouped as ES", Warmth 오라, Blood of the Warrior)] + [Atziri's Allure 서포트(Vulnerability가 자신에게 반사) + Incessant Cacophony(저주 지속시간 무한)로 자기 방어력 0 강제] + [Lich Soulless Form: 받는 피해 10%가 ES를 우회 → Life Recoup도 같이 돌게 함] = [마나를 쓰면 쓴 만큼 마나·생명·ES가 Recoup로 되돌아오는 '코스트 자가순환' 엔진]**

- **원래 제약**: Recoup은 "받은 피해의 X%를 8초에 걸쳐 회복"(poe2db `Recoup`). Scold's Bridle의 자기 물리 피해도 **방어도로 경감**되는데, 경감되면 "받은 피해"가 줄어 Recoup 회복량도 줄어든다. 가이드 산수로 마나 100 사용 → 방어도 ~900이면 실제 피해 약 50 → 100% Recoup으로는 50만 돌아와서 **200% Recoup이 필요**해진다.
- **비틀기**: 방어력이 높으면 손해라는 역설을 이용해, `Vulnerability`에 `Atziri's Allure`(저주를 시전자에게 반사)를 붙여 **자기 방어도를 평탄값으로 깎아 0으로 만든다**. 여기에 Lich `Incessant Cacophony`("내가 거는 저주는 지속시간 무한")로 맵당 1회 시전이면 끝. "방어도는 0 아래로 못 내려가니 물리 생존력이 사라지지도 않는다"는 게 저자 코멘트. 또 `Soulless Form`(10% ES 우회)은 원래 페널티지만, 우회분이 Life로 들어가 **Life Recoup과 ES Recoup이 동시에** 차도록 만든다(기존 F13처럼 피해를 지우는 게 아니라 회복 연료로 전환).
- **단점·함정**: 저자 본인이 코멘트에서 **"아직 리치를 키운 게 없어 1.0 인게임 실측은 안 했다. 0.5 크로노맨서에서 같은 장비로 돌아갔다"**고 밝힘 → 가설에 가까운 케이스. "Not cheap"·"원샷 또는 연타에 사망"·"맵마다 Vulnerability 1회 시전 필요"가 저자 명시 약점. Atziri's Allure는 1.0에서 '20% less Curse Effect' 패널티가 삭제됨(poe2db 버전 기록)이라 성립하지만, 자기 저주 = Curse 반사 판정은 실측 필요.
- **출처**: PaintMasterPoE, "[1.0] CoA Comet Recoup Lich" (Mobalytics, 1.0, 2026-12-21 업데이트) https://mobalytics.gg/poe-2/builds/paintmaster-lich-comet-recoup · poe2db: `Scolds_Bridle`, `Atziris_Allure`(1.0 변경 기록), `Incessant_Cacophony`, `Midnight_Braid`, `Soulless_Form`, `Recoup` (2026-12-22 조회)
- **기존 40종 대조**: F13(bypass 25% + Eternal Life로 피해 삭제)와 재료(Soulless Form)는 겹치나, 여기서는 bypass를 'Life Recoup 공급'으로 쓰고 핵심은 Scold's+Recoup+자기저주 방어도 0 — 다른 메커니즘. 40종에 Scold's Bridle·Recoup 사례 없음.

---

## 4. 'Detonator가 쳐야 터지는' Gas Arrow 구름을 스스로 Detonator로 만들어, Oil 불지대 위에 가스화살만 연사하면 폭발이 끊기지 않는다

**[Gas Arrow: 착지한 가스 구름은 Detonator 스킬에 맞거나 불타는 지면에 닿아야 폭발] + [Infiltrator 전직 NOTABLE 'Leave No Trace': Non-Persistent Area Fire 스킬은 Detonator가 됨 + Detonator로 기폭된 스킬은 20% more 피해] + [Oil Grenade: 불이 붙으면 6초 유지되는 Oil 지면(1.0 기준, 비영속)] = [가스화살 자체가 기폭 스킬이 되어, 불 붙은 기름 위에 가스화살을 쏘는 것만으로 매 발사 폭발 + 20% 증폭]**

- **원래 제약**: Gas Arrow(poe2db: Projectile, AoE, Fire, Chaos, Duration, Repeatable / 착지 시 4초 가스 구름, "Detonator Skill에 맞으면 폭발")는 기폭 버튼이 따로 필요(화염주문·수류탄 등). Oil Grenade는 Detonator 스킬 또는 불타는 지면으로만 점화된다.
- **비틀기**: `Leave No Trace`는 "비영속(非持續) Area Fire 스킬은 전부 Detonator"로 바꾼다(poe2db 원문 확인). Gas Arrow는 Fire + AoE 태그의 비영속 스킬 → **Gas Arrow가 곧 Detonator**. Oil Grenade로 깐 기름에 한 번 불이 붙으면 6초간 불타는 지면이 남고, 그 위에 Gas Arrow를 쏠 때마다 구름이 즉시 기폭(기폭된 스킬은 20% more)된다. 게다가 Oil Ground는 "점화되면 이 공격의 화염 피해 150%를 Ignite에 범위 불가 피해로 추가" — 폭발의 불씨가 다음 점화 연료가 된다. 저자(tsunoken)는 X에 "무한 루프의 정체는 불타는 지면, 의도된 동작이니 너프하지 말아달라"고 적음.
- **단점·함정**: 기름 점화를 유지해야 하므로 Oil Grenade를 주기적으로 재장전(쿨 4초, 3회)하거나 불 타는 장화(고유, Flamewalker 부여)가 필요. 보스처럼 좁은 단일 표적은 미라지(Projected Mirage)+Mortar Cannon을 추가해야 화력이 산다. 소형 폭발은 겹쳐도 데미지가 누적되지 않는다(FlameLitt 해석) → 분열(희망의 불길/Blazing Vortex)로 시간차를 만드는 게 포인트. "희망의 불길" 고유 활은 스트리머 언급 후 시세 급등 주의(가이드도 비필수라고 함). 런칭 직후 작성돼 PoB WIP·미완성.
- **출처**: FlameLitt (2026-12-14, tsunoken 영상·X 요약) https://flamelitt.com/articles/poe2-gas-arrow-infiltrator-infinite-loop-build/ · Fubgun Gas Arrow Shadow 가이드(Mobalytics — 기사 언급, 1.0) · poe2db: `Infiltrator`(Leave No Trace), `Gas_Arrow`, `Oil_Grenade` (2026-12-22 조회)
- **미확인**: Gas Arrow 폭발이 다시 '불타는 지면'을 점화시켜 연쇄가 자가 유지되는지의 정확한 판정(기사는 "기폭 스킬의 폭발이 근처 가스·기름에 다시 불을 붙인다"고 해석/추정). 한국 시세 미확인.
- **기존 40종 대조**: F3는 Stormblast Bolts를 Mirage Archer 회피로 기폭 + Mortar Cannon 유탄이라 '회피=기폭 버튼'이 핵심. 여기는 **Gas Arrow 자체가 Detonator가 되는 전직 노드** — 겹치지 않음.

---

## 5. 트리에서 치확이 사라진 1.0에서, '정확도 100% 초과분'을 치확·평타 피해로 환전하는 Amazon

**[1.0: 패시브 트리에서 증가 치명타 확률 거의 삭제] + [Amazon `Critical Strike`: 명중 확률 100% 초과 가능, 초과분의 25%를 추가 치명타 확률로] + [Amazon `Penetrate`: 무기 정확도의 25%를 추가 물리 피해로] + [Tangletongue: 치명타를 2회 굴림(Bifurcates Critical Hits)] = [정확도 하나가 치확·평타 피해·치명타 피해 2배 판정까지 끌고 가는 단일 스탯 엔진]**

- **핵심 구조**: 정확도는 원래 빗나감 방지용이라 100% 넘으면 낭비였는데, 아마존은 초과분을 치명타 확률로 환전(약 8,000 정확도 → +5.17% base crit, Crouching_Tuna 산수)하고, 같은 정확도를 Penetrate로 평타 물리 피해에 더하고, Tangletongue의 'Bifurcates Critical Hits'가 치명타를 2회 굴려 둘 다 성공하면 치명타 피해 보너스가 2배가 된다. 1.0이 트리 치확을 지워서 아마존 노드의 가치가 커진 케이스.
- **단점·함정**: 정확도 3티어 이상 롤 창이 사실상 필수라 무기 선택지가 좁다. Tangletongue 치확 롤은 1.0에서 +4~6%로 너프(이전 +5~8%, poe2db 페이지는 구수치). 치확 자체는 여전히 낮다. 'Bifurcates' 동작 설명은 Crouching_Tuna 영상 설명 기준(툴팁 원문은 한 줄뿐).
- **출처**: Craftman "Lightning Spear Amazon · Conquerors of Wraeclast 1.0" (2026-12-14) https://guides.craftman.dev/poe2/1.0/builds/lightning-spear-amazon/ · Crouching_Tuna "Lightning Spear Amazon – League Start Guide POE2 1.0" (2026-12-09) https://www.youtube.com/watch?v=tvTnTHMBb9E · Mobalytics Amazon guide https://mobalytics.gg/poe-2/guides/amazon · poe2db `Tangletongue` (1.0 변경 기록), poexile Amazon 1.0 트리 (2026-12-22 조회)
- **기존 40종 대조**: 40종에 명중/정확도 환전 사례 없음.

---

## 6. '임페일을 거는 타격은 임페일을 뽑을 수 없다'는 1.0 규칙을, 함정이 폭발시켜 자동으로 뽑게 하기 (Shrapnel Trap Infiltrator)

**[1.0 규칙: Impale을 부여할 수 있는 타격은 Impale을 Extraction(뽑기)하지 못한다] + [Shrapnel Trap: 0 마나, 쿨 3초 4회, 명중 시 3~5회 Impale + 150% more Impale Magnitude, Hazard 태그] + [Infiltrator `Target: The Lord's Labyrinth`: 내 Hazard가 기폭될 때마다 Dart Traps 발동(모든 트랩=Hazard)] + [Dart Traps: 부채꼴 4발, 명중 시 독·Maim] = [임페일 공급과 '독 걸린 적에서의 임페일 추출 → 1.5m 폭발(저장된 임페일 피해의 20%) + Festering Wounds'를 트랩 하나로 자동 분업]**

- **핵심 구조**: Shrapnel Trap은 임페일을 거는 쪽이라 스스로 추출하지 못한다. 그런데 트랩이 터질 때마다 Dart Traps가 자동 발동해 **같은 발동에서 독을 걸고 임페일을 추출** → "독 걸린 적에게서 임페일 추출 시 폭발 + Festering Wounds(적이 받는 독 효과 증가)"가 연쇄. 2차 전직 `Target: Maligaro's Workshop`을 찍으면 임페일이 Spectral(카오스)이 되어 추출 카오스 범위 피해가 Neurotoxin을 남겨 점점 느려지고, `Living Lightning II`(Dart Traps에 번개 피해 시)가 임페일을 계속 추출하는 번개 정령을 소환한다. "부여=못 뽑음" 제약이 오히려 두 트랩의 역할 분리를 강제해 한 버튼 연쇄가 된다.
- **단점·함정**: 1.0에서 임페일 상한이 60→20으로 축소. 트리에서 임페일 소스가 삭제돼 장비·젬으로만 공급. Dart Traps 너프 가능성(가이드들 경고). 폭발 피해는 '저장된 임페일 피해의 20%'라 비확장(unscalable). 2차 전직 전엔 엔진이 약하다.
- **출처**: ConquestCapped "Shrapnel Trap Build (1.0): Dart Trap Infiltrator" (2026-12-14, Goratha 빌드 기반) https://conquestcapped.com/guides/path-of-exile-2/shrapnel-trap-infiltrator-build/ · Craftman "Cluster Trap Infiltrator · 1.0" (2026-12-14) https://guides.craftman.dev/poe2/1.0/builds/cluster-trap-infiltrator/ · poe2db `Shrapnel_Trap`, `Impale`(1.0 변경 기록), `Infiltrator` (2026-12-22 조회)
- **기존 40종 대조**: F3/D3(칼날선회 적출)·D3(인필 칼날선회)는 '소환수가 청산' 구조나, 여기는 **트랩/Hazard 발동 트리거 + 1.0 임페일 추출 규칙** — 겹치지 않음.

---

## 7. 카오스 피해도 동결 축적에 기여한다(1.0 Threads of Chaos) → 카오스 함정이 얼리고, 그 적중이 Engulf in Darkness를 자동으로 덮고, Concussive Trap이 그 동결을 먹는다

**[1.0 `Threads of Chaos`: 카오스 명중 피해가 Freeze Buildup·Shock Chance·Flammability/Ignite Magnitude에 기여] + [Null Trap(카오스 함정)] + [`Engulf in Darkness`: 카오스 스킬 적중 시 발동, 사망·구속(Immobilised)·소비 시 폭발 + Darkness 3 잔류물] + [Concussive Trap: 동결을 소비해 303~1217% 냉기 폭발] = ['카오스는 못 얼린다'는 전제가 깨져, 한 종류의 덫이 동결·자동폭발·단일 소비를 전부 겸임]**

- **핵심 구조**: 원래 카오스 피해는 동결을 못 쌓아 카오스 빌드는 동결 계열 '보상기'를 못 쓴다. 1.0의 Threads of Chaos가 카오스 명중도 동결 축적에 기여하게 만들었고, `Engulf in Darkness`는 '카오스 스킬 적중 시 자동 발동'이라 별도 버튼 없이 Null Trap만 던져도 디버프가 붙는다(필드 정리용 폭발 + 어둠 수급). 보스는 동결이 걸리는 순간 `Concussive Trap`이 그 동결을 소비해 얼음 폭발로 마무리. 전직 순서도 운영상 Herald of the Dreamer → Lucid Dreaming(보라 불꽃, Chaos)로 찍고 Herald를 리스펙하는 식으로 꼬여 있다.
- **단점·함정**: 가이드에 회전법·세부 설명이 부족해 댓글에서 "로테이션을 모르겠다"는 불만이 나오고, "POB 미업데이트·전반적으로 부실" 평도 있다. 레벨링은 Shadow 트랩스타터보다 약하고(초반 카오스 스킬 의존), Prospero Coins 드랍 불가 페널티. 트랩 자체가 다음 패치에서 조정 예고.
- **출처**: Jungroan, "[1.0] Chaos Trapper Chayula League Starter" (Mobalytics, 1.0, 2026-12-13 업데이트) https://mobalytics.gg/poe-2/builds/chaos-trapper-chayula-league-starter · poe2db `Acolyte_of_Chayula`(Threads of Chaos), `Engulf_in_Darkness`, `Concussive_Trap` (2026-12-22 조회)
- **기존 40종 대조**: Chayula를 쓰지만 F7(Decay+Frostfire)·D14(은신 매복)·D15(아샷 잔류물)와 재료·효과가 다름. '카오스→동결 축적' 키워드 자체는 기존 40종에 없음.

---

## 8. 내 힘을 소환수에게 넘기는 Squire에 '힘 25당 화염 피해' 무기를 쥐여, 한 스탯(힘)이 소환수 딜·내 ES·파티 버프를 동시에 키우게 하기 (Strength Stacking Squire Knight)

**[Knight의 Squire + 패시브 `Sturdy Ally`: Companions gain your Strength] + [Brutus' Lead Sprinkler: 힘 25당 공격 화염 피해 5~10 추가(소환수가 들어도 적용)] + [Squire는 Minion이자 Companion → 두 버프군 모두 적용, Chronal Sceptre의 아군 공속·피해 증가도 받음] + [Geofri's Sanctuary: 내 최대 ES = 힘의 200~300% / Aegis Aurora: 막을 때 방어도 기반 ES 회복] = [힘 하나로 소환수 무기딜·내 생존력·막기 회복이 같이 오르는 이중 스케일]**

- **핵심 구조**: 일반 소환수 빌드라면 '소환수 피해 스탯'과 '내 생존 스탯'이 분리되는데, Sturdy Ally가 내 힘을 Squire에게 통째로 넘기고, Brutus' Lead Sprinkler가 힘 25당 화염 피해를 더하므로 **내 힘 투자 = 소환수 무기딜**. 동시에 Geofri's Sanctuary가 내 힘을 ES로 바꿔 같은 힘이 나를 tanky하게 만든다. 오프핸드에는 Irongrasp(1.0에서 +100 힘 내장) + Crown of Eyes 조합으로 Iron Will(힘→주문 피해)을 Attack에도 적용시켜 Squire에 얹는다.
- **단점·함정**: 필수 고유템이 많다(Brutus' Lead Sprinkler 2자루 포함 — "Depends on Unique Items"). Brutus의 Molten Shower 발동은 Squire에게 쥐여도 터지지 않음(추가 화염 피해만 적용 — Game8 명시). Irongrasp의 Iron Grip으로 힘이 Life를 못 올려 Kaom's Roots/Trampletoe로 보완. 소환수 AI 불안정, 클리어 느림.
- **출처**: Game8 "PoE 2 1.0 Strength Stacking Squire Knight Duelist Build" (Jorgen 빌드, 2026-12-13) https://game8.co/games/Path-of-Exile-2/archives/649690 · Jorgen "The STRONGEST Strength Stacking SQUIRE Knight! Build Update 2" (2026-12-13) https://www.youtube.com/watch?v=qKyh2W4DeB0 · poe2db `Sturdy_Ally`, `Brutus_Lead_Sprinkler` (2026-12-22 조회)
- **기존 40종 대조**: D16(종자 캐리 힘 스태킹 나이트)과 이름은 비슷하나 D16은 '종자(Seed) 소환물 + 셉터 힘 전달 + 브루투스 쌍수'로 종자에 스탯을 싣는 구조이고, 이건 **Knight의 Squire(용병 동반자) + Sturdy Ally + Geofri's Sanctuary로 내 ES까지** — 다른 케이스. (D16과의 차이를 모르면 중복으로 오해할 수 있으니 유의)

---

## 9. '받는 피해의 일부를 마나가 대신 받음'을 100%까지 채워, 마나를 공격력과 생명력을 동시에 겸하는 풀(Pool)로 만들기 (Twisted Empyrean Lich)

**[Twisted Empyrean: 이 무기 공격에 최대 마나의 (6~8)%~(10~12)% 냉기 피해 추가 + 최대 마나 +300~400 + 받는 피해의 (10~20)%를 생명력 대신 마나로] + [트리 42% + Greatwolf's Rune of Willpower 15% + 주얼 2개 18% + 무기·Feathered Raiment 25% = 'Mana before Life' 정확히 100%] + [5~7천 마나 + ~900 재생 + ~90% 마나 Recoup] = [마나 스택 하나가 '무기 냉기 피해 증가 + 모든 피격을 마나가 대신 받는 체력 풀'로 이중 전환]**

- **핵심 구조**: 평소 'Mana before Life'는 보조 생존 스탯인데, 100%로 맞추면 사실상 생명력 바가 마나 바가 된다. 그런데 Twisted Empyrean은 최대 마나의 6~12%를 공격 냉기 피해로 바꿔 주므로 **생존을 위해 올린 마나가 그대로 무기 딜**이 된다. Lich의 Soulless Form(재생의 6%만큼 마나 회복)까지 붙으면 마나 회복이 생명 회복을 대신한다.
- **단점·함정**: 무기 요구 레벨 70(힘 163). 저자는 1.0 리그스타트 때 1렙부터 마체로 키우다 실패했다고 적음(18렙까지 일반 위치 빌드 → 액트2 첫 보스 후 전환 권장). 느린 편. 여러 소스의 %를 정확히 100%로 맞춰야 한다. 한국 시세 미확인.
- **출처**: PaintMasterPoE "[1.0] Twisted Empyrean Lich" (Mobalytics, 1.0, 2026-12-21 업데이트) https://mobalytics.gg/poe-2/builds/twisted-empyrean-lich · poe2db `Twisted_Empyrean` (2026-12-22 조회)
- **기존 40종 대조**: 40종에 Mana before Life 스택·마나→무기 피해 사례 없음.

---

## 10. '동결 소비는 1회'라는 제약이 1.0에서 3회로 풀리자, Snap 하나가 동결을 먹어 인퓨전을 다시 만들어 동결을 재공급하는 루프 (Ice Nova Chronomancer)

**[1.0 Snap: 쿨다운 삭제, 티어 3(6렙), Frozen/Shocked/Ignited 적의 원소 에너지를 소비해 폭발 + 해당 원소 Infusion Remnant 생성] + [1.0: 동결 소비 스킬을 적 등급별로 1/2/3회(일반·매직/레어/유니크) 사용 가능] + [Ice Nova: 냉기 인퓨전을 소비해 강화 + Snap으로 얼린 적을 다시 얼림] + [Chronomancer Quicksand Hourglass: 10초 주기로 스킬 속도 60% ↔ 범위 60% 교대] = [동결 1회 = Snap 3연타 + 냉기 인퓨전 재공급 → Ice Nova 강화 → 재동결; Stormweaver의 인퓨전 우위(Refracted Infusion + Storm's Recollection 4배)가 1.0 변경으로 무의미해짐]**

- **핵심 구조**: 원래 동결은 강력한 보스 제어이자 '1회성 소비 자원'이라 Snap이 한 번 먹으면 끝이었다. 1.0이 동결 소비를 유니크 3회까지 허용 + Snap 쿨다운 삭제 + Frost Bomb·Orb of Storms의 인퓨전을 거리 무관 자동 획득으로 바꿔, '동결 → Snap×3(폭발 3회 + 인퓨전) → Ice Nova 강화 → 재동결'의 자가 순환이 된다. 또 Snap은 모든 원소로 취급되어 Rising Tempest(8초 내 사용 원소 종류당 12% more) 3원소 36% more를 혼자 채운다.
- **단점·함정**: Snap 시전 0.75초(이전 0.5초)로 길어져 빙결 중 딜 타임이 빡빡함. Frost Wall 1회 충전으로 너프. 보스는 재동결이 안 되는 구간이 있어 로테이션이 복잡(OperatorOtter가 '피아노 연주'에 비유). 1.0 트리 치확 삭제로 치명타 대신 인퓨전·동결 위주 세팅 강제.
- **출처**: OperatorOtter "[1.0] S Tier – ChronoNova Campaign Guide" (Mobalytics, 2026-12-07) https://mobalytics.gg/poe-2/builds/chrononova-campaign-guide-operatorotter · raiddex "Ice Nova Chronomancer: League Starter 1.0.0" (2026-12-12) https://raiddex.com/en/path-of-exile-2/builds/ice-nova-chronomancer-league-starter · poe2db `Snap` (1.0 변경 기록) · poe2db `Chronomancer` (Quicksand Hourglass) (2026-12-22 조회)
- **기존 40종 대조**: F15(Spark+Call of the Brotherhood+Shaper of Storms 이중 충전)와 스톰위버/인퓨전 소재가 일부 겹치나, 여기는 **동결 소비 3회 + Snap 쿨다운 삭제 자가순환** — 다른 케이스.

---

## 11. 'Tame Beast는 레어 몹만' 제약을 전직으로 뚫어 보스 자체를 펫으로, 거기에 '내 무기 피해 60%를 동반자에게'를 얹기 (Spirit Walker)

**[Tame Beast: 레어 야수를 엔티티로 감싸 처치 시 젬이 그 야수를 소환하는 동반자로 변환] + [Spirit Walker `The Natural Order`: Tame Beast가 유니크 야수(=보스) 포획 가능, 최대 1마리, 20초마다 Azmeri 영혼에 빙의돼 변함] + [`The Mórrigan's Balance`: 동반자는 내 주무기 피해의 60%에 해당하는 공격 피해를 추가로 받음] = [보스를 펫으로 데리고 다니며, 내 주무기 한 자루가 본인과 펫의 딜을 동시에 결정]**

- **핵심 구조**: Tame Beast는 원래 레어 야수만 잡는다. The Natural Order가 유니크 야수(보스)까지 잡게 해 주고, 1.0에서 고화력 공격형 야수(예: Mighty Silverfist)에 '추가 피해 +363% more' 보정이 붙음(단 1.0에서 기본 치확 25%→15%, 치명 보너스 삭제). 여기에 The Mórrigan's Balance를 찍으면 내 주무기의 60%가 동반자 공격 피해로 넘어가, **고물리 무기 한 자루(+ Giant's Blood로 양손무기)를 들면 본인과 펫이 같이 센다**. Wild Protector 곰은 피해 10% 경감을 걸고, Idolatry는 장착 우상 1개당 동반자 피해 +10%(대신 우상 아닌 각인마다 원소 저항 -4%)라는 리스크-보상 구조를 만든다.
- **단점·함정**: Tame Beast가 티어 7(22렙)이라 초반은 Twister 등으로 키워 액트3 이후 2차 시험 후 전환(리스펙 ~2만 골드). 동반자 부활 15초(1.0에서 7.5→15), AI가 엉뚱한 적을 무는 경우 있어 무기 세트 스왑·이동기로 위치 조정 필요. Idolatry를 우상 없이 먼저 찍으면 저항이 무너짐. 1.0에서 Monkey(실버피스트) 너프, Loyalty 중첩 불가(1개만).
- **출처**: CaptainLance9 "[1.0] Spirit Walker Beast Master" (Mobalytics, 1.0, 2026-12-09 업데이트) https://mobalytics.gg/poe-2/builds/spirit-walker-beast-master · Craftman "Wild Protector Companion Spirit Walker · 1.0" (2026-12-14) https://guides.craftman.dev/poe2/1.0/builds/companion-spirit-walker/ · poe2db `Spirit_Walker`, `Tame_Beast` (2026-12-22 조회)
- **기존 40종 대조**: F18(Spirit Walker 반려수 7종 동물원 — Sylvans Effigy로 종류 상한 삭제)과 같은 전직이나, 여기는 **유니크 야수 포획 + 주무기 피해 60% 전이**로 완전히 다른 메커니즘.

---

## 12. 풀피가 되면 꺼져 버리던 '흡혈'을 풀피에서도 돌게 해, 버려지던 초과 회복분을 저금했다가 폭발딜로 인출하기 (Blood Reservoir Blood Mage)

**[Blood Mage `Sanguine Tides`: Unreserved Life가 가득 차도 Life Leech 효과가 제거되지 않음 + `Blood Reservoir` 부여] + [Vitality Siphon: 주문 피해의 20%를 생명력으로 흡혈] + [Blood Reservoir: 흡혈로 회복한 생명의 100%(+ Life Remnants 회복분의 200%)를 blood로 저장, 최대 20,343, 사용 시 3m·4초간 저장량에 비례한 물리 피해] = ['이미 풀피'라는 상태가 저금통으로 바뀌어, 남는 회복량이 범위 폭발 자원으로 환전]**

- **핵심 구조**: 원래 흡혈은 생명이 가득 차면 효과가 사라져 오버힐이 그냥 증발한다. Sanguine Tides가 '풀피에서도 흡혈 유지'로 바꿔 주고, Blood Reservoir가 그 회복분을 100% 저금한다. Exsanguinate로 체력 코스트를 쓰며 흡혈 → 풀피여도 계속 차오르는 양을 저장 → 보스에 붙어 저장분을 한 번에 터뜨리는 '수도물 터뜨리기' 구조(저장량이 많을수록 지속시간도 최대 100% more). 1.0에서 Exsanguinate(Blood Barbs)·Blood Reservoir 둘 다 새로 생긴 스킬.
- **단점·함정**: Blood Reservoir 피해는 'unscalable Physical'(배율 확장 불가). 단독 보스전에서는 흡혈할 대상이 없으면 저장이 느림(저자 코멘트). 모든 주문이 생명력 코스트(그리고 생명의 5%가 나가는 Exsanguinate)라 위험. 1.0에서 Gore Spike 삭제, Blood Barbs/Sanguine Tides가 액티브 스킬로 바뀌어 구(old) 세팅은 안 돌아감.
- **출처**: metabot "Blood Mage Build Guide 1.0 – Exsanguinate (1.0.0b, 2026-12-11)" https://metabot.gg/en/path-of-exile-2/builds/blood-mage · EverGet "Blood Mage rework: Corrupted Blood, Exsanguinate and Blood Reservoir" (2026-12-11) https://everget.net/en/posts/path-of-exile-2-10-blood-mage-rework-corrupted-blood-exsanguinate-and-blood-reservoir/ · poe2db `Blood_Reservoir`, `Sanguine_Tides`, `Vitality_Siphon` (2026-12-22 조회)
- **기존 40종 대조**: D19(방혈 블메)는 '비명을 잡는 그물 + 잔류물 폭발 루프 + 북극성'이고 F12는 'Exsanguinate+Zenith II 마나 90%' — 여기는 **풀피 흡혈 유지 → 저장(save) → 폭발**이라 다른 케이스.

---

## 13. '완전 방어파괴 = 물리 피해 증폭'을 **전 피해 증폭 + 음수 방어도까지**로 확장하고, 1.0에서 트리·서포트에서 사라진 방어파괴를 전직의 '모든 피해가 방어도 파괴'로 해결 (Warbringer)

**[1.0: 트리·서포트에서 Armour Break 삭제, 대신 완전 파괴 25%↑·Sundered Armour 25%↑] + [Warbringer `Anvil's Weight`: 완전 방어파괴를 내가 주는 모든 피해로 가능(서포트 불필요)] + [`Imploding Impacts`: 완전 방어파괴한 적은 '모든' 피해를 더 받음 + 적 방어도를 0 아래(원래 값의 음수까지) 깎을 수 있음] = [방어도 파괴가 물리 한정에서 전 원소·카오스 증폭으로 넓어지고, 0 아래로 계속 깎아 증폭이 계속 커지는 구조]**

- **핵심 구조**: 원래 1.0의 완전 방어파괴는 '물리 피해 25% 증가'인데, Imploding Impacts가 "increases all Damage Taken from Hits instead"로 바꾼다 → 물리 빌드가 아닌 원소·카오스 파티도 증폭을 받는다. 게다가 "You can Break Enemy Armour to below 0"이라 방어도가 음수가 될 때까지 깎을 수 있어, 1.0에서 방어파괴 경로를 다 지운 뒤 '전직 노드 하나'로 파괴 공급(Anvil's Weight)과 상한 확장(Imploding)을 같이 세우는 구조. 같은 Warbringer의 Wooden Wall은 피격 피해 30%를 가장 가까운 토템의 생명력이 대신 받게 해 토템을 방어 자원으로 쓴다.
- **단점·함정**: Warrior 전용이라 원소 딜러는 강제 세팅이 어렵고, 방어도 0 아래까지 깎는 시간이 길어 빠른 맵핑보다 보스/강적용. Warbringer는 인구가 적고(역사적으로 저픽) 1.0에서 토템이 내 쿨다운·코스트를 쓰게 바뀌어 토템 보조마저 비용이 생겼다.
- **출처**: ConquestCapped "Shield Wall Warbringer Build (1.0)" (2026-12-11) https://conquestcapped.com/guides/path-of-exile-2/shield-wall-warbringer-build/ · Mobalytics Warbringer 가이드 (2026-12-11 업데이트) https://mobalytics.gg/poe-2/guides/warbringer · poe2db `Imploding_Impacts`, `Anvil's_Weight`, `Version_1.0.0` (2026-12-22 조회)
- **기존 40종 대조**: F8/D4의 방패벽은 '벽 파괴 데미지'가 핵심이고, 여기는 **방어도 파괴의 증폭 타입·상한 확장(음수)**이라 다름. 40종에 Imploding Impacts/음수 방어도 사례 없음.

---

## 14. 기폭 스킬이 아예 없어도, '소환수의 기폭 명령'이 다른 소환수를 터뜨려 Gas Arrow 구름을 기폭하는 2단 명령 폭탄 (Infernalist Sniper+Arsonist)

**[1.0: 가스 구름은 'Detonator' 태그 스킬만 기폭(점화된 적 접촉 기폭 삭제)] + [Skeletal Sniper 명령: 4초 쿨, Gas Arrow를 떨어뜨려 8초 가스 구름·폭발 (1.0 폭발 피해 307~876%로 2배↑)] + [Skeletal Arsonist(Detonator 태그) 명령 `Explosive Demise`: 체력이 낮은 아군 소환수를 터뜨려 주변 폭발(소환수 최대 생명의 8% 추가 화염)] + [Sacrificial Lamb II: 체력 조건 없이 언제든 터뜨림 → 7.5초 후 부활] = [내가 기폭 스킬을 배우지 않아도, 소환수 두 마리의 '명령'만으로 가스 폭탄이 연쇄 기폭]**

- **핵심 구조**: 1.0이 '점화된 적이 가스에 닿으면 기폭'을 없애고 Detonator 태그 스킬만 기폭하게 막았다. 이를 정면으로 푸는 대신 Arsonist의 명령이 Detonator라는 성질을 이용한다. Sniper가 가스를 뿌리고 → 그 안에 서 있는 Skeletal Warrior를 Arsonist가 터뜨리면 그 폭발이 Detonator로 판정돼 구름이 기폭. 명령 2개가 버튼이 되는 셈이고, Demon Magus(1.0 신규)가 저주를 대신 걸어 준다. War Guidance와 특성 'At your Command'·Energy Shield on kill 등으로 명령 자체를 강화하는 방향.
- **단점·함정**: 명령을 다시 눌러야 해서 실제로는 2버튼 로테이션. Spirit이 빡빡해 Sniper·Arsonist·Warrior를 채우면 나머지가 없다. 소환수 부활 7.5초. Covenant of Beidat는 언데드를 다 희생해 스켈레톤 군단과 안 맞음. 1.0에서 Hound는 동반자→소환수로 바뀌어 'Loyal Pack' 없이는 1마리.
- **출처**: raiddex "Minion Infernalist Build: League Starter 1.0.0" (2026-12-09) https://raiddex.com/en/path-of-exile-2/builds/minion-infernalist-skeletons · Ghost Pack Demon Magus 가이드(2026-12-16) https://ghostpack.games/poe2/demon-magus · poe2db `Skeletal_Sniper`, `Skeletal_Arsonist`, `Version_1.0.0` (2026-12-22 조회)
- **기존 40종 대조**: F3(Stormblast+Mirage Archer)·F11(Infernal Legion+Bogfelled)은 플레이어 트리거/소환수 희생이지만, 여기는 **가스 구름 'Detonator 태그' 규칙 + 소환수 명령 2단 기폭** — 겹치지 않음.

---

## 15. 무기 세트 2에서만 '권능 충전'을 적립하고 세트 1에서 즉시 소비해, '충전 보유 시 원소 저항 -10%×n' 페널티를 회피하면서 15% more × n 버프를 챙기기 (Adonia's Ego Stormweaver)

**[Adonia's Ego: 부여 스킬 `Pinnacle of Power` — 최대 권능 충전일 때만 사용 가능, 모든 충전을 소비해 충전당 15% more 원소 피해 + 12초간 '모든 원소 피해가 점화/감전/동결에 기여'] + [같은 완드: 권능 충전 1개당 모든 원소 저항 -10%] + [패시브 `Infusion of Power`(세트 2 트리): 원소 인퓨전을 소비할 때마다 권능 충전 +1 — Firestorm이 3종 인퓨전을 한 번에 소비] + [무기 세트 스왑] = [세트 2에서 인퓨전→권능 충전을 쌓고, 세트 1로 스왑해 즉시 Pinnacle으로 전부 소비 → 저항 페널티는 사라지고 15%×충전수 버프만 남음]**

- **핵심 구조**: Pinnacle of Power의 '모든 원소 피해가 모든 상태이상에 기여' 덕분에 Spark(번개)만 쏴도 얼리고 감전을 걸어 Cast on Elemental Ailment로 혼성이 자동 발사된다(의형제의 부름 같은 변환 반지가 불필요). 대가는 완드의 "충전 1개당 원소 저항 -10%"인데, 충전을 **세트 2에서만** 쌓고 세트 1로 넘어와 곧바로 Pinnacle로 전부 소비하면 충전이 0이 돼 페널티가 사라진다. '강한 충전 = 저항 깎임'이라는 제약을 세트 분리로 우회하고, 그 세트 분리가 1.0에서 더 중요해졌다(Pinnacle 지속시간이 충전당 5초→고정 12초로 바뀌어 스왑 루프를 자주 돌려야 함).
- **단점·함정**: 1.0에서 트리의 최대 권능 충전 노드가 +2→+1만 남아 7충전 적립이 어려워짐(가이드도 "1.0에서 몇 충전까지 되는지 미확인" 명시). 시전 속도·치명타 세팅이 비싸고(Mekuna 기준 약 10신성), 완드 하나 금액이 큼. 1.0에서 Cast on Critical의 숨은 에너지 배율 삭제·Spark 동일 대상 초당 1회 제한으로 약화. 리그스타터 불가, 환전 후 쓰는 후반 세팅.
- **출처**: guides-factory "PoE2 Stormweaver Build: Budget Adonia's Ego (1.0)" (2026-11-17 게시, 1.0.0 기준 업데이트) https://guides-factory.com/guides/poe2-stormweaver-build · poe2db `Adonias_Ego`, `Pinnacle_of_Power`(1.0 변경 기록), `Infusion_of_Power` (2026-12-22 조회)
- **기존 40종 대조**: F15(Spark + Call of the Brotherhood + Shaper of Storms)와 같은 '번개로 얼리고 감전' 결과는 같지만, 여기는 **완드 페널티(저항 -10%×충전)를 무기 세트 스왑으로 회피 + 인퓨전→권능 충전 환전**이라는 다른 비틀기. 인퓨전 소비로 충전을 얻는 조합은 40종에 없음.
