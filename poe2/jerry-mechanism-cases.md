# [제리] PoE2 1.0 신규 '비틀기' 메커니즘 사례 — 기존 40종과 무중복분

작성: **제리** · 2026-12-22 · 패치 **1.0.0c** 기준 · 데이터 대조: **poe2db.tw (1.0 데이터)** · 리그: Conquerors of Wraeclast
수집 기준: 단순 스탯·단순 증폭 나열이 아니라 **`[A] + [B] = [비틀린 결과]`** — 평범한 부품이 다른 조건·스킬·노드와 맞물려 예상 밖의 상승효과를 내는 구조만 수록. 각 케이스의 단점·함정·예산 제약은 솔직하게 병기하고, 미확인은 미확인으로 표시한다.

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

## 3. '스킬 마나 코스트 → 물리 자기피해'를 Recoup로 되돌리는데, 방어력이 오히려 방해라 스스로 Vulnerabiltiy 저주로 방어력을 0으로 깎는다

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
