# [제리] PoE2 1.0 신규 '비틀기' 메커니즘 사례 — 기존 40종·톰 사례와 무중복분 (총 53개 = 1차 15 + 2차 8 + 3차 30)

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

**2차 (2026-12-22 추가)**
16. [Archon of Chayula 토네이도 스프링클러] — Archon of Chayula(브리치 과제로 해금되는 숨은 전직 노드: 3초마다 무기 공격 피해 토네이도) + Brutus' Lead Sprinkler(이 무기 명중 시 힘 25당 5% 확률로 Molten Shower) + 힘 500+ = 내가 안 때려도 토네이도가 무기 명중 판정으로 Molten Shower를 자동 연발
17. [Lundara's Gale 원버튼 토네이도] — Lundara's Gale(1.0 신규 Lineage 서포트: 스톰 스킬이 2.5초마다 Gale 발동 → Twister 5발 스펠 피해) + 쿨다운 회복이 Gale 발동 빈도에도 적용 + Tornado(원소 지면 흡수) = Tornado 한 번으로 Twister를 대리 발사
18. [Atmospheric Mana 무한 트리거] — Atmospheric Mana(최근 Low Mana면 마나 부족해도 시전·트리거 가능) + Mana Remnants(상태이상 적 처치·치명타로 마나 잔류물) + Stormweaver Storm's Recollection(재등장·수집 반경) = 마나 0이 '공짜 시전' 조건이 되는 무한 순환
19. [Snap→Comet 소켓 순서 × Elemental Equilibrium] — Cast on Elemental Ailment에 Snap을 Comet보다 앞에 소켓(소켓 순서대로 발동) + EE가 Snap의 냉기 인퓨전을 화염으로 색 변환 + Comet이 화염 인퓨전 소비(Fire-Infused) = 한 트리거에서 인퓨전 생성→소비가 맞물리는 무한 Fire Comet
20. [Incinerate 복리 점화 리셋] — Incinerate(채널 점화 복리 중첩) + Frostflame Nova(활성 점화 지속시간만 새로 채우고 빠른 동결) + Time Freeze·Time Snap + Oil Grenade 기름 지면(점화 이어받아 6초 광역) = 채널로 키운 점화 하나를 보스에 통째로 태운다
21. [Weaver's Trap 이중 Cluster Trap] — Weaver's Trap(1.0 신규 메타 트랩: 소켓 트랩 전부를 한 번에 던지고 소켓 순서대로 발동) + '같은 스킬 2장 불가' 우회(소켓된 건 실제 스킬이 Weaver's Trap) + Expert Planning = 맵핑용·보스용 Cluster Trap 2장을 원버튼으로
22. [자기 실명 반전 회피] — Decree of Acuity(You are Blind + 자신의 실명 효과 반전) + Sand in the Eyes(적에게 건 실명이 나에게도) + 인필트레이터 실명 효과 투자 = 20% less 실명이 20% more 회피·정확도(제작자 계산 44% more 회피)로 역전
23. [Eclipse Glory 반환 메이스] — Eclipse(1.0 신규, 100 Glory: 모든 공격이 은신 판정) 품질 25% + The Runefather's Alloy 메이스 접사(60~75%로 Glory 40% 유지) + Eclipse를 무기 세트 2(메이스) 전용 배정 = 누를 때마다 ~99%로 Glory 40% 반환 → 순소모 60로 줄어 거의 끊김 없이 재발동

**3차 (2026-12-22 추가)**
24. [Iron Ward 자가발전 방화] — Birth of Fury(Flamewalker 점화 지면) + Fireflower(적 점화 시 나도 화염 100) + The Rat Cage(화염 Hit 100%를 물리로) → 방어도로 걸러진 물리 피해를 Iron Ward가 160~480% 저장 → 6m 노바(점화) = 걷기만 해도 차오르는 자기발전 폭발
25. [Zerphi's Infamy 체력→Glory Ancestral Cry] — Zerphi's Infamy(지원 스킬에 50 Glory 요구, 다른 스킬에 쓴 생명력 5%를 Glory로) + Animus Exchange(생명력 800 소모→Runic Ward 70%) + Ancestral Cry(슬램 판정: 걸으면 Volcanic Steps 발동) + Brambleslam(슬램이 가시 덤불 생성, 가시 증가가 적용) = 걸을 때마다 가시 덤불 트레일
26. [빈 부적 5칸 이중 먹기] — Shaman Sacred Flow(빈 부적당 +40 Spirit) + Magnum Opus(빈 부적당 부적 효과 +100%=5칸 6배) + Ruby Charm Guard 450+ + Oro's Sacrifice/Infernal Step 자가 화염 + Threaded Light(정신력당 주문 피해)·Crown of Eyes(주문→공격) = 부적 5칸이 정신력 200·가드 2800·공격 피해 360%를 동시에
27. [빙결 3회 소모 크로스보우 자동재장전] — Permafrost Bolts(빙결 축적 200~504%↑) + Fragmentation Rounds(빙결 소모 350~1429%, 유니크 동결당 3회) + Shard Scavenger(빙결 소모 시 즉시 재장전+수류탄 1회 반환+3초 무탄약) = 수동 재장전을 지운 빙결 샷건
28. [독 임페일 추출 폭발] — Whirling Blades(다단히트로 임페일 20중첩) + Viper Strike(피독 적의 임페일 추출 → 1.5m 폭발 + 상처 20중첩으로 독 효과 40% more) + Shroud/Ambush = 회전으로 박고 한 방에 뽑는 보스 삭제
29. [보라 불꽃 10중첩 + 토네이도 농포 기폭] — Waking Dream/Lucid Dreaming Choice of Power(모든 불꽃이 7% 추가 카오스×10중첩, Remnant 50%↑) + Archon of Chayula(카오스 토네이도가 Toxic Growth 농포를 생성 즉시 폭발) = 포이즌 보우의 자동 기폭·카오스 스택
30. [Temporal Rift 마나 리와인드] — Temporal Rift(4~5초 전으로 돌아가 생명·마나·ES를 그때 값으로, 0.25초마다 잔상) + Atmospheric Mana(저마나여도 시전 가능) + 주문 난사 = 마나를 시간을 되돌려 공짜로 쓴다
31. [Blood-Enhanced Cyclone 나선 출혈] — Sevira's Devotion(공격 명중 시 Blood Nova → Blood Ground) + Herald of Blood(처치 폭발) + Cyclone(Blood Ground 위를 회전하면 Blood-Enhanced: 115~218%·출혈·0.62초마다 2.5m 나선 파동) = 회전만으로 출혈 파동이 화면을 채움
32. [Repulsion 0버튼 자동폭발] — Wind Dancer(피격 시) + Blasphemy-Repulsion(Fragility 저주→명중 시 폭발) + Living Lightning II·Brutus' Lead Sprinkler ×2의 Molten Shower가 서로를 다시 발동 = 주변에 적이 있으면 끝나지 않는 힘 스태킹 자기순환
33. [Enduring Legacy 깃발 오라 + Inspiring Leader] — The Fallen Formation(Enduring Legacy: 소켓 깃발 3장을 나를 포함한 오라로) + Inspiring Leader(깃발이 영향 대상에게 모든 원소 저항 +25) = 깃발이 '나에게 적용'되어 저항 +75까지 적립
34. [Volcanic Fissure 자가 여진 중첩] — 1.0 변경(균열 여진이 같은 대상을 여러 번 적중) + Aftershock II(35%)·무기 접사로 65% 자가 여진 + Marauding Mace(명중당 방어구 150~250 파괴) = 슬램 한 방에 8균열 겹침 → 보스 완전 방어구 파괴
35. [Sand Disk 방어구 파괴 → 화염 취약] — Sandblast(1.0 신규, 3m 샌드 디스크 10초·0.15초 타격) + Eroding Sands(1.0 신규, 디스크 명중 시 방어구 1~820 파괴 — 스킬 레벨 비례) + The Molten One's Gift(완전 파괴가 화염 명중 피해 증가) = 1.5초 완전 파괴로 화염 딜 +34%
36. [Decompose 스펙터 무한 혜성] — Corpsewade식 '걷기 트리거 Decompose' + Sacrifice(소환수를 시체 대신 사용) + Cast on Minion Death(소환수 사망 에너지 → Comet·Living Bomb) + Grim Feast(사망 시 잔류물→즉시 부활) = 걷기만 하면 스펙터가 죽고 다시 살아나며 혜성이 쏟아짐
37. [Sunder+Shroud 무한 질주 클론] — Sunder(2화면 균열·충격파) + Shroud(처치 시 쿨 리셋·분신 생성, 양 무기 세트 체크) → Shroud의 Shades가 Sunder를 대신 시전(50% less) = 균열을 따라 질주하며 분신 3명이 함께 시전
38. [Demon Magus 화염 주문 → Raging Spirits → 임페일 추출] — Demon Magus(소켓 주문을 소환수가 대신 시전, 비용 50%↓) + 1.0.0C '마구스의 화염 주문도 Raging Spirits 소환' + Raging Spirits에 Impale + Ravenous Swarm에 Excision(추출 +1) = 소환수의 만빙 임페일을 스웜이 뽑아 방어구를 갈아 깎는다
39. [자기 저주 Temporal Chains로 신전 버프 80초] — The Hammer of Faith ×2(10초마다 20초짜리 Shrine 버프) + Atziri's Allure 저주 반사 + Cospri's Will(저주 무한 지속) + Wanderlust(둔화 무시) + '효과 만료 75% 느려짐' = 신전 버프를 늘려 쥐는 메이스 크로노
40. [Echoing Strikes 사이클론 잔상] — Echoing Strikes(격분 충전 전부 소모 → 다음 Strike 강화, 잔상 1+충전당 1개가 추가 위치에서 Echo 반복) + Cyclone(Strike 태그 채널링) + Engage/격분 충전 + Gladiator's Prowess = 강화된 사이클론이 벌리는 잔상이 지속 회전 반복
41. [Snakepit 포크 폭발 → CoC 혜성] — Snakepit(왼쪽 반지: 주문 투사체 관통 불가·포크) + Frostbolt(관통 투사체가 포크 후 폭발) + Frost Wall 빙정 파괴 치명타 → Cast on Critical(Comet + Living Bomb) = 프로스트볼트 한 줄이 빙벽을 부수며 혜성을 자동 발사

42. [격분 충전 먹인 빙결 창 → 파편 폭발 + 미라지 복제] — Glacial Lance(격분 충전 소모 시 첫 투사체가 남긴 빙결 파편이 1초 후 2.6m 폭발 314~755%) + Mirage Deadeye·Projected Mirage(회피 구르기 분신이 같은 창 시전) + Barrage(격분 충전 소모·반복) + Idol of Eramir(충전 생성 2배) = 충전을 먹일 때마다 파편이 터지고 분신들이 같은 창을 더 꽂는다
43. [마크 활성화 → Curtain Call 재은신 + Shades] — Pounce(늑대 도약, 소켓한 Sniper's Mark를 대신 Trigger) + Cross Slash(마크 대상 양 발톱 적중 시 마크 Activate) + Fidelio(1.0 신규 투구: 마크 활성화 시 Curtain Call → 3m 실명 연기·재은신·Shade 생성) + Prospero's Due(Shade 생성 시 권능 충전 소모 → 충전당 Shade 추가) = 마크를 굴리는 것만으로 은신과 분신이 차오른다 (제작자 자체 경고: 실험적·일부 미검증)
44. [참 6칸 = 상시 Wildwood Empowerment + 걷기 점화 지면] — Pragmatism(1.0 리워크: 참 사용 불가 + 장착한 참마다 Wildwood Empowerment 상시 부여, 참 칸 +1~3 → 최대 6칸) + Beira's Anguish의 Wildwood 보너스('걸으면 8초 점화 지면') + Gas Arrow = Birth of Fury 신발 없이도 가스 구름이 스스로 기폭되고, 6개 참이 전부 상시 고유 버프로 환전된다

45. [플라스크 키 = 간헐천 공격 키] — Keelhaul(1.0 리워크: 플라스크 사용 시 Geyser 발동·부여) + Cradle of Blood(1.0 신규 마나 플라스크: 충전 없이 사용 가능, 1.0.0C 초당 1회 제한) + Original Sin(원소→카오스, 적 카오스 저항 0) + Withering Disintegration(위축이 카오스 명중 피해도 증가) = 마나 플라스크만 연타하면 발밑에 간헐천이 수십 개 쌓여 화면을 녹인다
46. [혈액 부채(Corrupted Blood)를 못 갚게 막고 핀으로 이자 받기] — Exsanguinate(명중 시 피해 200%의 Corrupted Blood 부여 = 다음 생명력 상실 2배) + Bushwhack(물리 피해가 Pin을 걸음) + Screamcatcher(핀 걸면 Eternal Screams 발동·핀 적 Pacified) + Dominus' Grasp(체인 100% more) = 부여한 타격이 아닌 '따로 오는 영창 타격'이 부채를 갚아 2배 생명력 상실을 캐시로 바꾼다
47. [착지할 때마다 천둥 충격 + '달린 적' 판정을 착지로 대신] — Thunderstep(점프 스킬 착지 시 Thunderous Impact 발동 — 무기 비례·스프린트 최근 시 여진 +1~2·범위 32~70% more) + Surefooted Sigil(점프 착지 시 Agility → 스프린트 없이 '달린 적' 판정) + 스킬레벨 브레이크포인트(21·31) + Buried Blade + Coward's Legacy = 점프만 반복해도 여진이 겹치는 낙뢰가 쏟아진다

48. [확정 치명타가 방어구를 깎고 '풀피 대상' 판정을 위조한다] — Hinekora's Sight(공격 확정 치명타) + The Honoured Dead(1.0 신규: 치명타가 500~750 방어구 파괴, 내가 완전 파괴한 대상은 '최대 생명력'으로 간주) + Armour Explosion = 확정 치명타로 매 타격 방어구를 부수고, 완전 파괴된 적은 '풀피 조건'을 상시 충족한다
49. [자해 투구로 분신 공장을 자동 가동, 깨진 적에게 다중 적중] — Scold's Bridle(스킬 사용 시 마나 비용의 일부를 물리 자해) + Perfect Crime의 Scapegoat(피격 시 Shade 생성) + Winter's Bite(동결 적 5중 임페일·Opening Blows 동결) + Blade of Night(Engulfed in Darkness 임페일 시 어둠 수급, 행동불능 적에게 다중 적중) = 스킬을 누르는 것만으로 Shades가 자동으로 차오르고 Eclipse가 상시 유지된다

50. [걸어 밟기만 해도 권능 충전이 차는 신발] — Powertread(1.0: Power Leylines 부여 — 지면의 레이라인을 0.7초 서 있으면 소멸하며 권능 충전 1, 6초 후 재등장; Remnant 20%가 권능 충전 잔류물로) + Falling Thunder(권능 충전 소모: 충전당 50% more·충전당 투사체 3개) = 밟기만으로 충전이 자라나 떨어지는 천둥이 무한히 발사된다
51. [내가 만든 가장 큰 출혈을 '결정'으로 복제해 터뜨린다] — Perforate(드릴로 거대 출혈) + Haemocrystals(출혈 대상 명중 시 4개[격노 시 6개] 혈정 결정 → 1.5초 후 남은 출혈의 8% 폭발; 부여 스킬에는 출혈 불가) + Sandblast 디스크(초당 ~6회 적중으로 결정 도배) + Gladiator's Prowess(격분 충전 시 Blood·Sand 태세 동시)+Vaal Artefacts(10% 격노화) = 출혈 하나를 수십 개 결정으로 환전
52. [이동속도가 공속이 되고, 달린 만큼 40% 더 때린다] — Stampede(1.0: 선딜 약 70% 감소·공속 영향 삭제 → 이동속도가 공속) + Momentum(2m 달린 뒤 40% more) + Earthbreaker·Aftershock(여진 확률 200%로 두 번) + Embitter(추가 피해→냉기)+Polcirkeln+Herald of Ice = 뛰어 넘으며 쓸어버리는 한 버튼 타이탄

53. [마나 플라스크 한 모금 = 1200 가드] — Master at Arms Karui Artefacts(1.0: 마나 플라스크 사용 시 회복량 100%의 Guard 4초; 생명력 비용 공격에 15% 추가 물리) + Uhtred's Chalice(회복량 +200~300%·총 855~1140 마나) + 유동적 방어(Guard는 생명·ES보다 먼저 피해 흡수) = 마나 플라스크를 '방어 버튼'으로 쓰는 근접 결투사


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

> **2차 추가분(16–23) 대조 메모 (2026-12-22, 톰 파일 #1–23 최신본까지 대조)**
> - 톰 #12(무의 덫+뇌진탕 덫 함정술사) = 제리 #7과 같은 Jungroan 빌드(서로 보완 메모). 톰 #5(회오리바람+화염 주문)·#7(서리 방벽+돌발)·#8(메기노드)·#9(화염술의 맹약+대마법사)·#10(나비라의 파열)·#11(배가되는 돌풍)·#13(원소 표현+히네코라)·#17(사구의 모래)·#18(천공+찢는 질주)·#19(끔찍한 성찬식+피의 요람)·#20(마력 깃든 활시위)·#21(마코토)·#22(심연의 유령)·#23(스발린+검은화염)과 2차분은 메커니즘 겹침 없음.
> - 톰 #14(일식 + 어둠에 휩싸기)와 제리 #23은 같은 '일식(Eclipse)' 스킬이지만, 톰은 **잔류물로 어둠을 되채워 시한 연장**, #23은 **메이스 합금 접사로 Glory 반환** — 다른 비틀기.
> - 톰 #15(기름 유탄 + 소이 사격 점화 번짐, 젬링)와 제리 #20(Ignatius)은 둘 다 기름 지면에 점화를 옮기는 재료를 쓰지만, 톰은 **기름 지면의 점화 재계산·약한 점화 차단**이 핵심이고 #20은 **Incinerate 복리 점화를 Frostflame Nova로 지속시간 리셋**하는 보스 점화 엔진 — #20의 클리어용 기름 지면 부분은 톰 #15와 재료가 같음을 명시해 둠.
> - 톰 #16(푸른불길 팔보호구 냉기→점화 + 원소 상태이상 시 시전 Comet)과 제리 #19(Snap→Comet 소켓 순서 + EE 색 변환)는 같은 Cast on Elemental Ailment + Comet을 쓰지만, 톰은 **냉기 명중이 점화에 기여하게 만드는 팔보호구**가 핵심이고 #19는 **소켓 순서·EE 인퓨전 변환**이 핵심. (서리불꽃/Frostflame도 톰 #16은 동결 공급원, 제리 #20은 점화 지속시간 리셋용 — 용도가 다름.)
> - 제리 #17(Lundara's Gale로 Tornado가 Twister를 대리 발사)와 #20(Ignatius의 Tornado + Morgana's Tempest로 불붙은 지면을 지고 다니기)은 같은 Tornado를 쓰지만 각각 다른 파츠·다른 목적.
> - 제리 #18(Atmospheric Mana 마나 순환)과 #19(Snap→Comet 소켓 순서 + EE)는 같은 animeprincess 빌드·가이드지만, 비틀기 지점이 달라 별도 번호로 분리.
> - 제리 #21(Weaver's Trap)은 #6(Shrapnel Trap 임페일 + Dart Traps)과 같은 인필트레이터 임페일 트랩 축이지만, 비틀기는 **메타 트랩으로 '같은 스킬 2장 불가' 규칙 우회** 그 자체 — 섞이지 않게 주의.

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

---

## 16. 무기 '명중 시 발동'을 내가 아니라 '숨은 전직 노드의 토네이도'가 대신 터뜨린다 — Archon of Chayula × Brutus' Lead Sprinkler (Acolyte of Chayula)

**[Archon of Chayula(브리치 엔드게임 과제로 해금되는 숨은 전직 노드: 카오스 피해로 Glory 100을 쌓아 발동 → 3초마다 무기 공격 피해 45~163%의 카오스 토네이도 소환, 8초 유지·0.2초마다 타격) + Brutus' Lead Sprinkler(이 무기 명중 시 힘 25당 5% 확률로 Molten Shower 발동 + 힘 25당 화염 피해 5~10 추가) + 힘 500+ 스태킹] = [내가 메이스 스킬을 안 눌러도, 토네이도 타격이 '이 무기의 명중'으로 판정돼 Molten Shower가 자동으로 연발된다 — 걷기만 하는 빌드]**

- **원래 제약**: Brutus' Lead Sprinkler의 Molten Shower는 "Hits with this Weapon have 5% chance to Trigger Molten Shower per 25 Strength" — 즉 이 메이스를 들고 **내가 직접 때려야** 발동한다. 힘 25당 5%라 힘 500이면 100%. 거기에 "5 to 10 Added Attack Fire Damage per 25 Strength"는 global modifier라 모든 Attack에 붙는다.
- **비틀기**:
  1. 1.0에서 Sustained 태그가 붙은(poe2db 1.0.0 변경 기록) `Archon of Chayula`는 "카오스 명중 또는 카오스 DoT 부여 시 몬스터 Power의 100%를 Glory로 획득", 발동 중 물리·카오스 피해 20% more, 명중 시 25% 확률로 위축. 그리고 **3초마다 `Chayula's Will` 자동 발동** — 적을 추격·감속시키는 카오스 토네이도(반경 2.8m, 8초, 공격 간격 200ms, 공격 피해 45~163%, 물리의 70%를 카오스로 전환).
  2. 이 토네이도가 **Attack Damage로 적을 때리므로** Sprinkler의 "Hits with this Weapon…" 조건을 그대로 만족한다 → 내가 메이스 스킬을 쓸 필요가 사라진다. 힘 스태킹으로 Sprinkler의 평탄 화염 피해와 Molten Shower 발동률을 동시에 올린다.
  3. **사이클**: 가이드에 따르면 Glory는 Archon 버프가 꺼져 있을 때만 쌓인다 → 직전 사이클의 토네이도가 적을 때리는 동안 Glory가 차올라 ~25초마다 Archon을 다시 누른다. 적이 없어 마른 구간엔 Molten Blast 한 번. 이동용 Pounce는 세트2(단검), Archon·Molten Blast·Sprinkler는 세트1.
  4. 부가: Dominion 아노인트(Contempt→Suffering→Isolation), Heroic Tragedy(보라나 seed → Black Scythe Training 키스톤), Original Sin(적 카오스 저항 0 고정 → Despair 불필요), Perfect Flux로 부여 스킬 Molten Shower 18→20렙(~7.5% more).
- **단점·함정**: **엔드게임 전용** — 브리치 엔드게임 과제로 해금되는 숨은 노드 + 전직 8포인트 + 최소 80렙 권장 + 핵심 고유 다수. "가장 빠르지 않음", 회피기 없이 닷지롤 위주, 맞으면 물몸. 1.0 변경: Irongrasp +100 힘은 좋아졌지만 Refutation 삭제, Repulsion 코스트 개편(폭발당 비용) 등 다른 파츠는 너프. "Glory는 버프 비활성 중에만" 문장은 가이드 설명(poe2db 툴팁엔 명시 없음).
- **출처**: Dreamcore, "[1.0] Tornado Sprinkler Acolyte of Chayula" (Mobalytics, Verified, 2026-12-19 업데이트) https://mobalytics.gg/poe-2/builds/dreamcore-tornado-sprinkler · poe2db: `Archon_of_Chayula`(1.0.0 Sustained 태그), `Brutus_Lead_Sprinkler` (2026-12-22 조회)
- **미확인**: 한국 시세(Original Sin, Heroic Tragedy, Perfect Flux), "Glory는 버프 비활성 중에만"의 툴팁 문구, 토네이도 타격에 "Hits with this Weapon"이 100% 적용되는지의 인게임 판정(제작자 검증 영상 기반).
- **기존 대조**: #8과 톰 #6은 같은 Brutus' Lead Sprinkler를 **종자(Squire)에게 쥐여주는** 구조, D16도 종자 힘 스태킹. 여기는 **Acolyte of Chayula의 숨은 노드 토네이도가 '내 무기의 명중'을 대신하는** 구조 — 겹치지 않음. 톰 #14(일식)와 같은 차율라 계열이지만 메커니즘 무관.

---

## 17. 던져놓은 Tornado 하나가 Twister를 계속 뿜는다 — Lundara's Gale(1.0 신규 Lineage 서포트) + 쿨다운 회복 = 발동 빈도

**[Lundara's Gale(1.0 신규 Lineage 서포트, 캐릭터당 1개: 스톰 스킬이 지속시간 내내 2.5초마다 Gale 재발동 → 5개의 Twister 투사체를 2.2초간 발사, 스펠 피해·같은 발동 Twister는 같은 대상에 0.66초당 1회만 타격) + '지원 스킬의 쿨다운 회복 속도 증가'가 Gale 발동 빈도에도 적용(숨은 스케일링) + Tornado(원소 지면 표면을 흡수해 그 원소 피해를 초당 추가; Gale Twister는 지나가는 표면 또는 '발동시킨 스톰이 이미 머금은 원소'의 피해를 50% 더함)] = [Tornado를 한 번 깔면 끝 — 내가 Twister를 쏘지 않아도 토네이도가 Twister를 반복 발사]**

- **1.0 신규 확인**: poe2db "New Lineage Support: Lundara's Gale"(1.0.0), 요구 레벨 65, Cost Multiplier 140%, Lineage(캐릭터당 1개), Storm 스킬만 지원(Tornado, Firestorm, Icestorm, Thunderstorm, Mana Tempest, Archon of Chayula, Storm Caster 등). Gale은 소켓된 젬의 레벨을 따라간다.
- **Gale 수치**: lvl 1–20에서 7–180 to 10–271 Physical Damage(스펠 피해), 투사체 5개·전부 관통·반경 0.5m·지속 2초·2.2초에 걸쳐 발사·치확 7%, "Elemental twisters Gain 50% of damage as damage of the corresponding Type".
- **왜 비틀기**: 평소 Twister는 창 스킬(Whirling Slash 3스택 선행 + 어택 스케일, 1.0에서 65–171%·같은 대상 1초 타격 제한으로 너프)인데, Lundara's Gale을 조준하면 **스톰 스킬 하나만 깔아도 스펠 피해로 스케일되는 Twister**가 스톰 지속시간 동안 공짜로 나온다. 버튼·스택이 없다. 게다가 "Modifiers to Cooldown Recovery Rate of Supported Skills also apply to Gale Trigger frequency" — 쿨다운 회복이 곧 Gale 공격 속도가 되는, 대부분이 놓치는 스케일 층이 열린다.
- **Tornado 연동**: Tornado는 지면 표면을 흡수하면 그 디버프를 안의 적에게 적용하고 흡수한 원소 피해를 초당 추가(20렙 72.9–219.1 물리 + 원소 종류당 72.9–292.2 dps). Gale Twister는 "지나가는 표면 또는 발동시킨 스톰이 이미 머금은 원소"에서 50%를 더 받으므로 Tornado가 먼저 표면(예: 감전 지면)을 머금으면 Twister가 그 원소를 얹는다. 원소 지면 공급 예: Wake of Destruction(이동 시 감전 지면).
- **단점·함정**: Lineage 서포트(캐릭터당 1개) + 레벨 65 필요(드랍 레벨 52). Gale의 Twister는 스펠 피해라 창·활 어택 빌드에는 못 얹는다(스톰 스킬 캐스터 강제). 같은 발동 Twister의 단일 대상 타격 상한 0.66초 → 보스 단일 딜은 겹치지 않게 설계해야 함. Twister 반경 0.5m. 원소 지면 공급원이 사실상 필수.
- **출처**: aer0, "INSANE New Tech: Lundara's Gale Makes Tornado ONE BUTTON | PoE2 1.0" (YouTube, 2026-12-18) https://www.youtube.com/watch?v=C1eKUtuMGdE · poe2db: `Lundaras_Gale`, `Tornado` (2026-12-22 조회) · Twister 1.0 너프 수치는 ExileWatch/poe2-build-navi 1.0 자료 대조
- **미확인**: 실제 매핑·보스 DPS 수치와 한국 시세(공개 자료에 금액 없음). 작성된 가이드 없이 영상(2026-12-18)만 있음.
- **기존 대조**: 톰 #5(회오리바람+화염 주문 발동)는 '내 근접 명중이 주문을 발동', F3(Stormblast+Mirage Archer)은 '회피가 기폭 버튼'. 여기는 **스톰 스킬이 Gale을 반복 발동해 투사체를 대리 발사** — 기존 55종에 Gale/Lineage 서포트 사례 없음. (같은 Tornado를 쓰는 #20은 'Tornado로 불붙은 지면을 지고 다니며 점화를 옮기는' 다른 비틀기.)

---

## 18. 마나가 0이 되는 순간이 '공짜 트리거' 조건이 되는 무한 순환 — Atmospheric Mana + Mana Remnants (Stormweaver)

**[Atmospheric Mana(1.0 신규 서포트, 30 Spirit, 지속 버프에 장착: '최근 Low Mana(최대 마나 35%) 도달' 상태면 마나 부족이 시전·트리거를 막지 못함) + Mana Remnants(30 Spirit: 원소 상태이상이 걸린 적 처치 시 25% 확률, 그 적을 치명타로 명중하면 2초마다 잔류물 생성 → 줍기 시 마나 47~281 회복, 최대 마나 초과 가능) + Stormweaver `Storm's Recollection`(잔류물은 주운 뒤 3초 후 한 번 재등장, 수집 반경 50%↑)] = [마나를 다 써서 0이 되면 오히려 '공짜 시전' 창이 열리고, 잔류물을 주워 다시 차오르면 또 비워서 창을 갱신하는 0마나 무한 엔진]**

- **1.0 신규**: `Atmospheric Mana` — Tier 5(ilvl 55), 30 Spirit, 지속 버프 지원. "Insufficient Mana doesn't prevent casting or Triggering Spells if you reached Low Mana Recently while a Supported Skill is active". Low Mana는 최대 마나의 35%, 창은 4초(가이드·영상 기준; 툴팁은 "for a short duration"). 1.0.0에서 추가.
- **Mana Remnants**(Tier 4, 30 Spirit): 원소 상태이상이 걸린 적 처치 시 25% 확률로 잔류물 생성, 상태이상 적을 치명타로 맞히면 2초에 1회까지 생성. 8초 유지, 줍으면 47–281 마나(레벨 4–20)이며 **최대 마나를 초과해 채울 수 있다**.
- **Stormweaver**: `Storm's Recollection` — 내가 만든 잔류물이 주운 뒤 3초 후 한 번 재등장 + 50% 더 먼 곳에서 수집. `Refracted Infusion` — 인퓨전을 주우면 다른 원소의 인퓨전을 하나 더 얻음(Spark·Comet 인퓨전 공급).
- **순환**: Cast on Elemental Ailment에 Comet(20렙 173 마나) + Spell Cascade(트리거 1회당 Comet 3발·Snap 3발) → 3발이면 500+ 마나. Atmospheric Mana가 이 비용을 4초간 무시하게 해 주고, 잔류물이 다시 채운다 → Low Mana에 다시 도달해 4초 창이 갱신된다. "마나 회복용 Efficiency 서포트 자리를 딜 서포트로 바꾸는" 효율→딜 환전.
- **단점·함정**: 30 Spirit×2로 정신력 압박. 창이 끝나기 전에 잔류물이 안 주워지면 순환이 끊긴다 → 마나 플라스크에 **Instant Recovery**를 붙여 두라고 가이드가 명시. Low Mana를 실제로 한 번 찍지 않으면 아무 일도 안 일어난다. 다른 전직은 잔류물 재등장·수집 반경이 없어 순환 안정성이 떨어짐. 가이드 스스로 "엔드게임 전용, 리그스타터 아님" 명시.
- **출처**: animeprincess, "[1.0] SPARK COMET Stormweaver – Ultimate Endgame Guide" (Mobalytics, Verified, 2026-12-17 업데이트) https://mobalytics.gg/poe-2/builds/spark-comet-stormweaver-endgame-guide · Kami-lab 요약(2026-12-13) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-magicienne-spark-comet-stormweaver-saison-1-0/ · Zen_M "Day 1 Of Cast On Crit Comet Oracle Testing" (2026-12-13) https://www.youtube.com/watch?v=NX1q6KvOP5U · Chronomancer Temporal Rift 변형 메모(PaintMasterPoE) https://mobalytics.gg/poe-2/builds/cold-cast-on-crit-archmage-paintmaster · poe2db: `Atmospheric_Mana`(1.0.0 신규), `Mana_Remnants`, `Stormweaver` (2026-12-22 조회)
- **미확인**: 4초 창의 정확한 수치는 툴팁이 아닌 가이드·영상 기준. 한국 시세.
- **기존 대조**: F15·#15(Adonia's Ego)는 '인퓨전·권능 충전' 축, #10은 Snap 동결 소비 루프. 여기는 **Low Mana를 조건으로 비용을 무시하는 서포트 + 잔류물 공급** — 기존 55종에 Atmospheric Mana 사례 없음.

---

## 19. 메타 젬의 '소켓 순서'가 발동 순서를 정한다 — Snap을 Comet 앞에 꽂고, Elemental Equilibrium으로 인퓨전 색을 바꿔 화염 Comet을 먹인다

**[Cast on Elemental Ailment(소켓한 주문을 왼쪽부터 순서대로 발동) + Snap(얼어붙은 적에게 쓰면 그 원소, 즉 냉기 인퓨전 잔류물을 생성) + Elemental Equilibrium 키스톤(냉기 인퓨전 대신 화염 인퓨전을 만들게 색을 바꿈) + Comet(화염 인퓨전을 소비해 Fire-Infused: 화염 피해·폭발 반경 2.8→3.4m) + Spark가 동결·감전 공급(Stormweaver)] = [한 번의 트리거 안에서 'Snap이 냉기→화염 인퓨전을 만들고 → Comet이 그걸 먹는' 순서가 맞아떨어져 Fire-Infused Comet이 무한히 떨어진다]**

- **규칙**: 가이드가 강조하는 "IMPORTANT: Socket Snap BEFORE Comet!" — 트리거된 주문은 **소켓 순서대로** 발동하므로, Snap의 인퓨전 생성이 Comet의 소비보다 먼저 일어나게 순서를 고정한다.
- **Snap(1.0 변경)**: Tier 3(6렙으로 하향), **쿨다운 삭제**, 캐스팅 0.75초(이전 0.5초). "Frozen, Shocked or Ignited 적의 원소 에너지를 소비해 폭발 + 그 원소의 Infusion Remnant를 남김" → Frozen 적에게 쓰면 냉기 잔류물. 1.0에서 Rare 2회·Unique 3회 동결 소비 가능. (Frost Bomb·Orb of Storms·Living Bomb의 인퓨전은 1.0부터 거리 무관 자동 수집이지만 Snap 잔류물은 해당 없음 → 발동 순서로 즉시 소비.)
- **Elemental Equilibrium**: "Create Lightning Infusion instead of Fire / Cold instead of Lightning / **Fire instead of Cold**" → Snap의 냉기 잔류물이 화염 인퓨전으로 바뀐다.
- **Comet**: "Consumes a Fire Infusion if possible to cause a devastating blast of ice and fire" — Fire-Infused: 20렙 787–1181 화염, 반경 3.4m(기본 2.8m). Spell Cascade로 트리거 1회에 Comet 3발·Snap 3발.
- **Elemental Focus on Comet**: "트리거된 주문이 건 상태이상은 그 주문 자신의 트리거 에너지에 기여하지 못한다"는 규칙 때문에 Comet이 동결을 뺏지 않고 Spark가 동결·감전을 전담(반복 동결로 임계치가 오르는 낭비도 방지).
- **단점·함정**: EE는 키스톤이라 냉기 인퓨전을 쓰는 다른 냉기 주문(Ice Nova 등)과 병용하면 역효과. Comet 173 마나@20렙 + Cast on Elemental Ailment·Spell Cascade·Stormweaver 정신력 투자 필요. Snap 캐스팅 0.75초라 빙결 타임이 빡빡. 가이드도 엔드게임 세팅으로 분류.
- **출처**: animeprincess 가이드(위 URL)의 "Infinite Comets & Infinite Infusions" 절 · poe2db: `Snap`(1.0.0 변경 기록), `Comet`, `Elemental_Equilibrium`, `Elemental_Focus` (2026-12-22 조회)
- **미확인**: EE로 바뀐 화염 인퓨전이 같은 트리거 안에서 Comet 발동 전에 실제로 소비되는 타이밍(제작자 영상 기반). 한국 시세.
- **기존 대조**: #10(ChronoNova)은 Snap→Ice Nova 냉기 인퓨전 자가순환, #15(Adonia's Ego)는 인퓨전 소비→권능 충전, 톰 #7은 Frost Wall 동결 소비 파쇄, 톰 #16은 Blueflame Bracers로 냉기 명중을 점화에 기여시키는 구조(같은 Cast on Elemental Ailment + Comet 재료). 여기는 **메타 젬 소켓 순서 + EE로 인퓨전 속성 변환** — 기존 55종에 EE 사례 없음. (#18과 같은 빌드·가이드지만 비틀기 지점이 달라 별도 번호.)

---

## 20. 채널로 복리로 불린 점화를 새로 굴리지 않고 '지속시간만 다시 채우는' 보스 점화 엔진 — Frostflame Nova + Time Freeze + Oil Ground (Chronomancer)

**[Incinerate(채널 중 '한 번의 시전에서 나온 점화는 복리(Compound)로 중첩' — 오래 채널할수록 점화가 커짐; 단 Ignited Ground에서 나온 점화는 제외) + Frostflame Nova(점화된 적의 활성 점화 지속시간을 가득 새로 채우고 0.5초마다 빠르게 동결 — 새 점화를 덮어쓰지 않음) + Time Freeze 3초·Time Snap(쿨 초기화)로 보스를 묶고 채널 + Oil Grenade(점화된 기름 지면이 6초간 그 점화를 광역으로 태움)] = [1.0에서 5초로 늘어난 점화 지속시간을 Time Freeze 동안 채널로 키우고 → Frostflame Nova로 통째로 리필해 한 점화로 보스를 태운다]**

- **1.0 변경**: Incinerate 직접 DPS 57.6→201.5@20렙(약 3.5배, 이동속도 페널티 70→50%); 점화 기본 지속시간 4→5초(전역); Snap 쿨다운 삭제·Tier 3 하향; Frost Bomb·Orb of Storms·Living Bomb의 인퓨전 거리 무관 자동 수집. Ignatius는 "Incinerate의 직접 DPS 버프는 복리(Compounding) DPS에는 영향이 없다"고 짚음 — 보스 딜을 바꾼 건 전역 점화 지속시간 5초 + Frostflame Nova 리셋.
- **Incinerate(poe2db)**: "Ignites from a single use of this Skill Compound if not from Ignited Ground"; "flames grow stronger the longer you Channel"; 연료는 내가 쓴 마나로만 쌓임(최대 5초분), "Cannot gain fuel while using this skill" → 보스 전에 저주 한 번 써서 미리 충전. 불 인퓨전이 있으면 Ignited Ground(8초)도 같이 생성.
- **Frostflame Nova(poe2db)**: Kalguuran 스킬(0.5.0 추가), 비용은 Runic Ward. "이 파도는 피해를 주지 않지만, 점화된 적에게 얼음이 달라붙어 활성 점화의 지속시간을 갱신하고 빠르게 동결시키며, 점화가 끝날 때까지 그 적은 다시 점화될 수 없다." Volatile Ice: 0.5초마다 타격, "적의 상태이상 임계치 대비 그 점화가 초당 주는 피해 1%당 동결 축적 10% more" → 채널로 키운 점화가 클수록 더 빨리 얼고, 점화는 끝나지 않는다. 가이드는 "지속시간을 2배로 늘린다"고 표현(남은 시간 + 새 5초).
- **Oil Grenade(poe2db 1.0)**: 기름 6초·이동 -40%·원소 노출 -30%; "Once Ignited, Oil Ground adds 150% of this Attack's Fire Damage as unscalable Damage to the Ignite". Ignatius 설명: 점화된 대상이 생기면 기름 지면이 그 점화를 이어받아 6초간 광역으로 태우고, 더 큰 점화가 들어오면 갈아타며, 만료 직전 새 수류탄을 던지면 그 지면이 이전 지면을 곧바로 물려받는다.
- **Time Freeze·Time Snap(poe2db)**: Time Freeze는 3초 정지, "지난 30초 안에 동결됐던 횟수마다 지속시간 절반"(반복 시 1.5→0.75초), 쿨 55.5–65초. Chronomancer의 Time Snap은 다른 스킬들의 쿨다운을 초기화(쿨 32.4–40초) → 가이드는 아이템·서포트로 시간정지를 늘리고 Time Snap으로 반복.
- **후반 전환**: Blackflame Covenant 키스톤(화염 주문이 화염 100%→카오스 변환, 화염 주문 카오스가 화염 취약·점화 강도에 기여, 점화가 화염 대신 카오스 피해)으로 갈아탐. 클리어는 Tornado + Morgana's Tempest(스톰 +1 limit·이동·25% less AoE, 1.0에서 35% less Damage 삭제)로 불붙은 지면을 지고 지나가며 정리.
- **단점·함정**: 고정형 콘텐츠 특화(가이드 명시 — Ritual·Expedition·보스에서 강함; 움직이는 적·다중 타겟 정리는 별도 세팅). 채널 중 연료를 못 채움 → 사전 충전 로테이션 필수("VERY IMPORTANT TO NOTE THE BOSS ROTATION OR YOU WILL FAIL"). Frostflame Nova는 Runic Ward를 소모 — Ward 없으면 못 씀. Time Freeze는 반복할수록 지속시간 반토막.
- **출처**: Ignatius, "[1.0] Incinerate Chronomancer — Comprehensive Guide (Oil Grenade + Frostflame Nova)" (Mobalytics 2026-12-11 · YouTube https://www.youtube.com/watch?v=-jWpG9u5ZDg) https://mobalytics.gg/poe-2/builds/incinerate-frostflame-nova-oil-grenade-chronomancer · poe2db: `Incinerate`, `Frostflame_Nova`, `Oil_Grenade`, `Time_Freeze`, `Time_Snap`, `Morganas_Tempest`, `Blackflame_Covenant` (2026-12-22 조회)
- **미확인**: Frostflame Nova의 점화 '갱신(refresh)'이 정확히 지속시간만 채우는지, 남은 시간에 새 5초를 더하는지(poe2db 문구는 '갱신'). 기름 지면이 이전 지면의 점화를 즉시 물려받는 판정은 제작자 설명. 한국 시세.
- **기존 대조**: Jerry #4·F3에서 Oil Grenade는 '가스화살·유탄 기폭용 불씨'로 쓰임 — 여기서는 **기름 지면에 점화를 옮겨 태우는 저장 매체**. 톰 #15는 기름 지면의 점화 번짐 자체가 핵심(젬링, 약한 점화 차단) — 여기서는 클리어용 보조 재료이며 핵심은 **Incinerate 복리 점화 + Frostflame Nova 지속시간 리셋**. 톰 #16은 Frostflame을 동결 공급원으로 쓰지만 여기서는 **점화 지속시간 리셋**용. Incinerate/Frostflame Nova/Time Freeze 사례는 기존 55종에 없음.

---

## 21. '같은 스킬은 두 번 못 쓴다'를 메타 젬으로 우회한다 — Weaver's Trap + Cluster Trap 2장 (Infiltrator)

**[Weaver's Trap(1.0 신규 메타 트랩, Tier 13: 소켓한 트랩을 한 번에 전부 던지고 각각의 쿨다운을 소모 — 즉시 발동 트랩은 소켓 순서(왼→오)대로, 쿨이 없으면 다음 트랩으로) + '같은 스킬 2장 장착 불가' 규칙: 소켓된 Cluster Trap은 '진짜 스킬'이 Weaver's Trap이라 별개로 1장 더 장착 가능 + Expert Planning(쿨다운 있는 비-즉시 스킬 사용 횟수 +1, 쿨회복 +30%)] = [맵핑용 넓은 Cluster Trap은 Weaver's Trap 안에, 보스용 딜 Cluster Trap은 단독으로 — 보조 젬을 서로 다르게 쓴 채 원버튼 운용]**

- **poe2db 확인**: `Weaver's Trap` — Tier 13(52렙), "Cost 0 Mana", 기본 비용 = 소켓한 스킬 기본 비용 합의 70%, 소켓 스킬들의 쿨다운 회복 속도 증가(레벨 13–20), 품질: "Socketed Traps have (0—10)% Surpassing Chance to Rearm". "If a Socketed Skill has no Cooldowns available or this Skill throws more Traps than the number of Socketed Skills, the next Trap in order is thrown."
- **빌드(Palsteron 1.0 트랩 인필트레이터 2일차)**: Shrapnel Trap이 임페일 공급 → Dart Traps(+Living Lightning II)가 지속 추출 → Cluster Trap + Fire Trap을 Weaver's Trap에 소켓해 한 버튼에 던짐. 단독 Cluster Trap(보스용, 딜 서포트)과 소켓 Cluster Trap(맵핑용, 넓은 범위 서포트)이 공존 — "같은 스킬은 두 번 못 쓴다" 규칙에서 소켓된 건 실제 스킬이 Weaver's Trap이라 예외. 쿨다운은 공유하므로 악용 여지는 없다(가이드). Catalytic Trigger(처치한 적의 상태이상 수만큼 트랩 쿨 회복 확률).
- **단점·함정**: 제작자 Palsteron이 12-14 "트랩으로 만족스러울 수 없다"며 리롤 — 고유 트랩 없음, 트랩 스탯 확장 불가, Concussive Trap 엔드게임 부적합, 장갑 시간 고정. GGG는 12-16 "트랩 변경 예고(Multiple Traps 리워크, 더 빠른 폭발, Fire Trap→Cluster Trap 폭발 지연 제거)" → 1.0.0d 패치로 바뀔 수 있음. 렙 52(Weaver's Trap)·약 60(임페일 리스펙) 전환 필요, Despair 렙 18 요구.
- **출처**: Palsteron 1.0 트랩 인필트레이터(2026-12-12 Day1 영상 https://www.youtube.com/watch?v=s_wNRrr9zoo, 12-14 리롤 영상) 정리: Kami-lab(2026-12-14) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-ombre-impale-trap-infiltrator-saison-1-0/ · PoExile(2026-12-14) https://poexile.com/news/2026-12-14-easybabi-infiltrator-weaver-trap/ · poebuilds.app(2026-12-16) https://poebuilds.app/builds/trap-shadow/ · poe2db `Weavers_Trap`, `Infiltrator` (2026-12-22 조회)
- **미확인**: 패치 예고 이후 트랩 밸런스, 소켓 스킬 쿨회복 수치(poe2db 레벨 효과 표기가 뒤집혀 표시됨), 한국 시세.
- **기존 대조**: Jerry #6(Shrapnel Trap + Lord's Labyrinth Dart Traps), 톰 #12(차율라 트랩)와 인필트레이터 임페일 트랩을 공유하지만, 그 둘의 비틀기는 '임페일 부여/추출 분업'이고 여기는 **메타 트랩으로 같은 스킬 2장 제한 우회·소켓 순서** — 다른 케이스. (Palsteron 빌드 자체는 #6과 같은 임페일 트랩 축이라, 비틀기 지점이 메타 젬 규칙에만 있음에 유의.)

---

## 22. '자신이 실명'을 20% more 회피·정확도로 뒤집고, 적에게 건 실명까지 나에게 되돌린다 — Decree of Acuity + Sand in the Eyes

**[Decree of Acuity(고유 투구, Ancient Visor: "You are Blind" + "자신에게 걸린 실명 효과는 반전" → 실명의 20% less 정확도·회피가 20% more로 뒤집힘) + Sand in the Eyes(노터블: 명중으로 적에게 거는 실명이 나에게도 적용) + 인필트레이터의 실명 효과 투자(제작자 계산 약 +120%)] = [적에게 실명을 거는 순간 '강화된 실명'이 나에게도 걸리지만 반전 판정이라 — 20% more 회피·정확도가 실명 효과만큼 곱해져 상시 44% more 회피(제작자 계산)]**

- **poe2db 확인**: `Blind` — "Being Blinded causes 20% less Accuracy Rating and Evasion Rating, lasts for 4 seconds unless otherwise specified." `Decree of Acuity`(Ancient Visor, 65렙, 0.5.0 고유, The Arbiter of Divinity 드랍): +(25–35) Dexterity; (150–250)% increased Armour and Evasion; Gain (15–30)% of Evasion Rating as extra Armour; You are Blind; The Effect of Blind on you is reversed. `Sand in the Eyes` 노터블(아노인트: Liquid Despair ×3): 9% increased Attack Speed; Blind you inflict with Hits against Enemies is also applied to You.
- **비틀기 핵심**: (1) 투구의 'You are Blind'는 반전돼서 그 자체로 20% more 정확도·회피(사실상 버프). (2) 그러나 투구가 거는 실명은 패시브 트리의 '실명 효과 증가'를 못 받음 → Sand in the Eyes로 '내가 적에게 건 실명'을 나에게도 옮기면, 그 실명은 내 실명 효과 투자를 타고 돌아온다. DevilCat: "20% more Evasion × 2.2 = 44% more Evasion", 회피/디플렉션 약 30k.
- **같이 쓰인 1.0 변경**: `Rakiata's Flow`가 1.0에서 "Empowered 주문·공격만 지원"으로 변경(poe2db 1.0.0 기록) → Crescent Dagger("Ambushing Strikes are Lunaris Boosted")를 한 손에 + 원소 Blade of Night으로 성립. (제작자는 Lunar empowerment가 Empower 효과로 취급되어 물리 100%→냉기 변환된다고 설명 — 미확인.)
- **단점·함정**: 투구 슬롯 고정 + 노터블 아노인트(Liquid Despair ×3) 1개 필요. 실명은 4초라 적을 계속 때려야 강화분이 유지(투구 자체의 반전 실명은 상시). 실명 효과 ×2.2는 제작자 계산. 1.0.0c에는 Feral 관련 버그 수정만 있고 Decree 변경 없음.
- **출처**: DevilCat, "1.0 Elemental Blade of Night & Shadow Assault Infiltrator" (2026-12-17) https://devilcatpoe.com/en/builds/demoncat-elemental-blade-of-night-infiltrator · poe2db: `Decree_of_Acuity`, `Sand_in_the_Eyes`, `Blind`, `Infiltrator`, `Rakiatas_Flow` (2026-12-22 조회)
- **미확인**: '실명 효과 증가'가 Sand in the Eyes로 반사된 실명에 곱해지는지(제작자 실측 주장), 인필트레이터 실명 효과 합계 +120%의 출처(poe2db 전직 소노드엔 15% 하나 확인), 한국 시세.
- **기존 대조**: 기존 55종에 Blind/실명 반전 사례 없음.

---

## 23. Eclipse의 'Glory 40% 반환'을 메이스 합금 접사에서 빌려 와 — 발동할 때마다 40%를 돌려받는 상시 은신 (Acolyte of Chayula)

**[Eclipse(1.0 신규 등급 13 스킬, 100 Glory: 지속 중 모든 공격이 '은신 판정' + 그림자 지속시간 정지, 대신 어둠이 3초 뒤 가속 고갈) + Eclipse 품질: 25% 확률로 사용 시 Glory 40% 유지 + The Runefather's Alloy(메이스 전용 Verisium 합금 접사): (60~75)% 확률로 스킬 사용 시 Glory 40% 유지 → 스킬 패널에서 Eclipse를 무기 세트 2(메이스 세트) 전용으로 배정] = [확률 합산 최대 ~99%로 Eclipse를 누를 때마다 Glory 40%를 돌려받아 순소모가 60로 줄어, 한 팩만 쓸어도 Eclipse를 거의 끊김 없이 다시 켤 수 있다]**

- **poe2db 확인**: `Eclipse`(1.0.0 신규) — Tier 13, 65–116 마나, 0.75초 시전, "Requires 100 Glory to use", "Build Glory by gaining Darkness", 지속 중 "every Attack you make counts as being used from Stealth and your Shades cannot expire", "After the first 3 seconds, drains (8—7.3) Darkness per second, increasing by 100% each second", "80% less Darkness gained while active", 품질: "(0—25)% chance to retain 40% of Glory on use".
- **The Runefather's Alloy(poe2db)**: Verisium 합금 통화(드랍 레벨 65) — 희귀 아이템의 랜덤 접사 1개를 지우고 보장 접사 부여. 메이스(한손·양손): "(60—75)% chance for Skills to retain 40% of Glory on use"; 쿼터스태프: Tempest Bell 추가 타격 4–5; 스피어: 무기 범위 +8–10; 탈리스만: 번개 명중이 화염 취약·점화 강도에 기여. US 렐름 24h 시세: 1개 ≈ 3.08 카오스 / 33.7 엑잘 / 1 디바인 ≈ 2.85개.
- **조합·운용**: Eclipse 품질 25% + 제작자 메이스 롤 74% = 약 99% → "누를 때마다 거의 확실히 40% Glory 반환". 무기 세트 2에 이 메이스를 두고 스킬 패널에서 Eclipse만 세트 II로 체크 → Eclipse 시전 시 세트 II로 스왑되며 메이스 접사가 적용된다(제작자 설명). 부가: Ancestral Cry는 무기 세트 I·II를 둘 다 체크해 두고 **Eclipse 먼저, 그 다음 Ancestral Cry**(Ancestral Cry 중엔 무기 교체 불가). 원소 Blade of Night로 점화를 걸 수 있어 Ancestral Cry 조건 충족.
- **단점·함정**: "제작자 실측 기준" — 스킬의 무기 세트 배정만으로 다른 세트 무기 접사가 Eclipse에 적용되는지, 두 'Glory 유지' 확률이 합산되는지는 공식 툴팁이 아닌 사용 관찰. 메이스에 합금으로 접사 부여 + 확률 롤(60–75%) 필요. Eclipse는 Acolyte of Chayula 전용(어둠·그림자 메커니즘). Ancestral Cry는 세트 I·II 동시 배정으로 세팅 복잡, 전환 중 무기 교체 불가. 한국 시세 미확인.
- **출처**: DevilCat(위 URL, 2026-12-17) · poe2db: `Eclipse`(1.0.0 신규), `The_Runefathers_Alloy`(경제 시세 포함), `Ancestral_Cry` (2026-12-22 조회)
- **미확인**: 확률 합산 방식(25%+74%), 무기 세트 배정만으로 메이스 접사가 Eclipse에 전달되는 판정, 한국 시세.
- **기존 대조**: 톰 #14도 Eclipse를 쓰지만 비틀기는 '일식의 어둠 고갈을 잔류물로 되돌리기(상시 은신)' — 여기는 **메이스 합금 접사로 Glory 반환**이라 다른 케이스. #15(Adonia's Ego)는 무기 세트로 '저항 페널티 회피', 여기는 무기 세트로 '다른 세트의 접사를 빌려오기' — 결과도 다름.

---

## 24. 내가 입힌 '화염'을 일부러 물리로 바꿔 방어도로 걸러낸 뒤, 그 감소분을 저축했다가 폭발시키는 자기발전 방화 — Fireflower + The Rat Cage + Iron Ward (Chronomancer)

**[Birth of Fury(1.0 리워크 → Flamewalker: 걸으면 Ignited Ground, 거기서 난 점화는 Spread) + Fireflower(적을 점화할 때마다 나도 100 화염 피해를 받음) + The Rat Cage(받는 화염 Hit 피해 100%를 물리 피해로 전환) + Iron Ward(영구 버프: 방어도 등으로 막아낸 물리 피해의 160~480%를 저장·최대 22,886, 사용 시 6m 노바 — 저장량만큼 AoE 최대 200% more) + Fire Attunement·Scouring Flame(노바에 화염 부여·증폭) + Chronomancer] = [방어도가 '내가 입는 화염'을 물리로 받아 걸러낸 만큼이 그대로 Iron Ward 탄약이 되고, 그 노바가 다시 점화를 번뜩여 Fireflower 자해를 재발생시키는 걷기만 하는 방화 루프]**

- **원래 제약**: Iron Ward는 "내가 받은 물리 피해 중 방어도·피해 감소로 막아낸 양"만 저장하므로, 화염 100% 피해에는 아무것도 차지 않는다. Fireflower의 100 화염 자해는 원래 순수 페널티다.
- **비틀기**: 1.0에서 Birth of Fury가 `Flamewalker`(걸으면 Ignited Ground를 남기고, 그 스킬이 유발한 점화는 전파 가능)로 리워크되어, **걷기만 해도 적이 점화**된다 → `Fireflower`가 "적을 점화할 때마다 100 화염 피해"를 나에게 준다 → `The Rat Cage`가 "받는 화염 Hit 피해의 100%를 물리 피해로 전환"하므로 그 자해가 물리 Hit가 된다 → 방어도가 경감한 양이 전부 `Iron Ward`에 적립된다 → Iron Ward를 누르면 6m 노바(피해량에 비례해 AoE 최대 200% more)가 터지고, 여기에 Fire Attunement로 화염을 얹으면 노바가 다시 적을 점화해 사이클이 이어진다. Chronomancer는 쿨타임·시간 특성으로 이 반복을 받쳐 준다.
- **poe2db 1.0 확인**: `Iron Ward` — Tier 4, 30 Spirit 영구 버프, 160~480% 저장/296~22,886, 6m 노바, "can perform skill while moving", 1.0.0 변경 기록(Iron Ward가 0 마나 코스트 트리거 계열로 비용 없음). `Birth of Fury` 1.0.0 리워크(Flamewalker 부여, +25% 방어도가 화염 피해에도 적용, Flammability 면역). `Fireflower` — "Take 100 Fire Damage when you Ignite an Enemy"(변동 없음). `The Rat Cage` — "100% of Fire Damage from Hits taken as Physical Damage".
- **단점·함정**: 고유 3종(Birth of Fury·Fireflower·Rat Cage)이 루프의 전부라 세팅 진입 장벽이 있다. 1.0에서 옛 '자기 점화(Self Immolation)' 보조가 사라져 PoExile이 Commiserate→Magnified Area II 교체를 명시 — 위 루프는 Flamewalker 점화 기반으로만 성립. "큰 화염 피해·방어도 파괴 시 사망"이 저자 명시 약점이고, Rat Cage는 회피 갑옷이라 방어도는 따로 챙겨야 한다. PoExile은 "1.0 데이터와 대조했지만 직접 플레이 검증은 안 함"으로 표기.
- **출처**: Baumi, PoE2 공식 포럼 가이드 https://www.pathofexile.com/forum/view-thread/3958663 · PoExile 1.0 리뷰(2026-12-11 이후) https://poexile.com/builds/iron-ward-chronomancer-baumi/ · YouTube https://www.youtube.com/watch?v=WTfZrBuGOo0 · poe2db: `Iron_Ward`, `Birth_of_Fury`(1.0.0 리워크), `Fireflower`, `The_Rat_Cage` (2026-12-22 조회)
- **미확인**: Fireflower의 "받는 화염 피해"가 Hit 판정인지(poe2db 문구는 Hit 화염 전환에 맞물림 — 0.1.1 버그 수정 기록은 '점화 시 화염 피해'로만 표기), Iron Ward 저장 상한 22,886을 실제로 채우는 속도, 한국 시세.
- **기존 대조**: #3(Scold's 자기 물리→Recoup)은 받은 피해를 **회복**으로 돌리고, 여기는 받은 화염을 물리로 바꿔 **방어도 경감분을 저장**한다 — 방향이 반대. #12(Blood Reservoir 저장→폭발)는 흡혈 저장이지만 화염→물리 전환·Iron Ward 재료가 전혀 다름. F9(Oro's Sacrifice 오라)와는 무관.

---

## 25. 100 Glory를 요구하는 Ancestral Cry를 '체력 지불'로 대체 영양하고, 그 Cry의 슬램 판정으로 걸을 때마다 가시 덤불 트레일이 깔린다 — Zerphi's Infamy + Animus Exchange + Ancestral Cry + Brambleslam (Ritualist)

**[Zerphi's Infamy(1.0 Lineage 서포트, Warcry: 지원 스킬에 50 Glory 요구 + '다른 스킬에 쓴 생명력의 5%'를 Glory로 획득 + 50% more 피해 + 50% 증가 AoE) + Animus Exchange(생명력 최대 800 소모 → 소모량의 70%를 Runic Ward로, 쿨 4초) + Lifetap·Second Wind III(Animus Exchange 생명력 비용을 80~90%까지 부풀림) + Ancestral Cry(100 Glory: Kaom 화신 — 이동 시 1.2m마다 Volcanic Steps 발동, 태그에 Slam 포함; Brambleslam을 지원) + Brambleslam(슬램이 Hazardous Brambles를 소환: 가시 피해 증가·감소가 이 스킬의 명중 피해에 적용, 0.15초 쿨 6회, 최대 20개, 지속 8초) + 주 무브 세트는 Volcanic Fissure] = [적을 점화하지 않아도 'Animus Exchange 두 번 → Ancestral Cry'로 켜지고, 이후 걷는 동선 전체에 가시 스케일링 덤불이 깔리며, 각 덤불 타격이 Prized Pain을 재발동시킨다]**

- **원래 제약**: Ancestral Cry는 "적을 점화해 얻은 Glory 100"을 요구한다(poe2db: "Requires 100 Glory to use", "generates 100% of Monster Power as Glory when you Ignite a target"). 화염 없는 세팅·보스전에서는 Glory가 없어 못 쓴다. Brambleslam은 "Slams"만 지원한다.
- **비틀기**: `Zerphi's Infamy`는 지원 스킬의 Glory 수급 문장을 "지원 스킬이 *다른 스킬에 쓴 생명력*의 5%를 Glory로 획득"으로 덮는다 → `Animus Exchange`로 생명력을 태우면 그게 Glory가 된다. `Lifetap` + `Second Wind III`로 Animus Exchange 비용을 불려 **한 번에 ~50 Glory**, 두 번이면 조건 충족. 게다가 `Ancestral Cry`는 poe2db 타입에 **Slam**을 포함하고 있어(지원 가능 젬 목록에 Brambleslam이 들어 있음), Kaom 화신 중 이동할 때마다 발동하는 `Volcanic Steps`(1.2m마다, 슬램)까지 Brambleslam을 트리거 → **Ancestral Cry를 켜고 걸으면 가시 피해 배율이 붙은 덤불이 줄줄이 깔리고, 각 덤불이 Prized Pain(근접 명중 시 확률로 가시 타격)을 100% 발동 조건으로 다시 굴린다**. 무기 세트는 세트 II에 Animus Exchange(+Glory 생성 패시브), Ancestral Cry는 두 세트 모두, Volcanic Fissure는 세트 I에 배치해 1타로 복귀.
- **poe2db 1.0 확인**: `Zerphis_Infamy`(Lineage, 65렙, Atziri 드랍: 50 Glory 요구 / 생명력 소모의 5% Glory / 50% more damage / 50% 증가 AoE — 1.0.0 문구 다수정), `Ancestral_Cry`(Slam 태그, 100 Glory, Volcanic Steps 1.2m마다·245% 공격 피해), `Brambleslam`(1.0.0 변경: 트리거된 Bramble의 공격 피해가 지원 스킬 젬 레벨을 따라 50~109% 무기 피해@20으로 상승), `Animus Exchange`(생명력 최대 800 소모 → 70% Runic Ward, 쿨 4초).
- **단점·함정**: Animus Exchange가 생명력의 80~90%를 한 번에 날려 '잠깐 저생명력'이 된다. 가이드가 근거로 들던 `Invigorating Grandeur`(Ancestral Cry 사용 시 Glory 소모량만큼 생명력 회복)는 1.0 트리 데이터에 없다고 검수(guides.craftman.dev)가 지적 — 대체 노드 없이 그 1초를 버텨야 하므로 생명력 회복·유혈 대비가 필요하다. Bramble은 0.5초 내 남이 부수면 80% 감소, 반경 1m, 최대 20개. Zerphi's Infamy는 Lineage(캐릭터당 1개). Crouching_Tuna의 'Thorns Autobomber' 변형은 같은 Animus Exchange+Zerphi's로 **Sandblast**를 돌리며 "Sandblast가 Strike로도 판정돼 Ancestral Cry의 강화를 받고 Volcanic Eruption 화염구가 추가 타격"을 뽑는다.
- **출처**: Shayd, "Thorns Ritualist Build Guide (1.0)" https://maxroll.gg/poe2/build-guides/thorns-ritualist · guides.craftman.dev 1.0 검수(2026-12-14) https://guides.craftman.dev/poe2/1.0/builds/thorns-ritualist/ · pobarchives 1.0 PoB https://pobarchives.com/build/4zK7Qthn · Crouching_Tuna, "Thorns 'Autobomber' Ritualist Build Guide" https://www.youtube.com/watch?v=tuEK3JlLMfs · poe2db: `Zerphis_Infamy`, `Ancestral_Cry`, `Brambleslam`, `Animus_Exchange` (2026-12-22 조회)
- **미확인**: Animus Exchange 두 번의 정확한 Glory 값(~50씩)과 저생명력 구간 생존, `Invigorating Grandeur` 부재를 가이드가 아직 수정하지 않은 점, 한국 시세.
- **기존 대조**: #1과 같은 Shayd 가시 리추얼리스트 빌드의 **다른 축**(#1=Spearfield·Prized Pain·The Honoured Dead, 여기=Glory 워크라이·덤불 트레일). F11(Oro's Sacrifice 자해 → 격노)은 자해로 충전을 만들지만 여기는 생명력 지불로 Glory를 만들어 슬램 워크라이를 켜는 구조 — 재료·결과 모두 다름.

---

## 26. 빈 부적 5칸이 '정신력 +200'과 '부적 효과 ×6'을 동시에 주는 이중 먹기 — Sacred Flow + Magnum Opus + Ruby Charm + Oro's Sacrifice (Shaman)

**[Shaman `Sacred Flow`(빈 부적 칸당 +40 Spirit → 5칸 비우면 +200 Spirit) + `Magnum Opus`(아노인트: '나에게 적용되는 부적 효과가 빈 부적 칸당 100% 증가' → 5칸 = 600%, 즉 ×6) + Ruby Charm(화염 Hit를 받으면 발동, 4초, 접사 'Also grants 355~500 Guard' — 450+ 롤) + `Oro's Sacrifice` → Infernal Step(사용 시 Sacrificial Flame 1 획득 후 '그 수치만큼 400 화염 피해'를 나도 받음 — 3스택=1200 자해를 방어도 대신 Guard가 흡수) + `Threaded Light`(정신력 10당 주문 피해 8~12% 증가) + `Crown of Eyes`(주문 피해 증가·감소가 공격에도 적용) + Giant's Blood(양손검을 한 손으로) ] = [부적 5칸을 비우는 같은 선택 하나로 정신력 200·부적 효과 6배(Guard ~2800)·정신력→주문→공격 피해 360~600%를 한꺼번에 챙기고, Oro's의 자기 화염 피해를 Guard로 무효화해 피킹 자해를 상쇄한다]**

- **원래 제약**: 부적은 벨트 슬롯 수만큼만 착용되고, 빈 칸은 아무 이득이 없다. Ruby Charm은 "화염 Hit를 받을 때만" 발동하므로 평소엔 차지가 남아돈다. Oro's Sacrifice의 Infernal Step은 강력한 대신 매 사용마다 누적 자기 화염 피해(3스택 1200)를 준다.
- **비틀기**: 빈 부적 칸을 정면으로 노린 두 노선을 겹친다 — (1) `Sacred Flow`로 빈 5칸 = Spirit +200; (2) `Magnum Opus`로 같은 5칸이 **부적 효과 +500%**를 주어, 단 하나 끼운 고롤 Ruby Charm(기본 +25% 화염 저항 + Guard 450~500)이 ~2800 Guard·4초짜리 방어막이 된다. 여기서 `Oro's Sacrifice`가 `Infernal Step`을 주고, 이 스킬의 "사용 시 400 화염 피해(스택당)"가 **Ruby Charm 발동 트리거**이자 그대로 Guard가 흡수하는 자해가 된다(가이드: "歐羅的自傷甚至會先扣守護"). 남은 Spirit은 `Threaded Light`의 "정신력 10당 주문 피해 (8~12)%"를 통해 300 Spirit = +360%, 400 Spirit = +600% 주문 피해가 되고, `Crown of Eyes`가 이를 공격 피해로 돌려 플리커 스트라이크 딜이 된다.
- **poe2db 1.0 확인**: `Shaman` 전직 `Sacred_Flow`("+40 to Spirit for each of your empty Charm slots"), `Magnum_Opus`(Anoint: "Charms applied to you have 100% increased Effect per empty Charm slot"), `Threaded_Light`(Woven Focus, 정신력 10당 주문 피해 8~12%), `Crown_of_Eyes`(주문 피해 증감이 공격에도 적용), `Oros_Sacrifice`(Infernal Step 부여, 1.0.0 버전 기록), `Infernal_Step`("gain 1 Sacrificial Flame then take 400 Fire Damage per Sacrificial Flame"). Ruby Charm(화염 Hit 시 발동, 4초, Guard 355~500 접사 — 1.0 데이터).
- **단점·함정**: 고유 6종(Oro's·Threaded Light·Crown of Eyes·Cloak of Flame·Bijouborne(부적 칸 벨트)·Treefingers)으로 예산 5D 시작·15D T15(가이드). 회피·방어도·에너지 실드·블록이 전부 0인 '맷집' 세팅이라 회복·보호막 관리가 전부다. `Medved's Felling`(플리커 보조)이 생명력을 직접 깎아 Guard를 우회한다. 부적 차지는 처치로만 차서 보스전엔 두세 번 쓰면 바닥. 가이드도 빙결 대처는 미확인으로 남겼다. 6번째 부적 칸을 위한 '버그 장비(Oro's 룬 홀)'는 권장하지 않는다고 명시.
- **출처**: DevilCat Exile Codex(제보: 十狂怒/TenFrenzy), 2026-12-21 갱신 https://devilcatpoe.com/en/builds/tenfrenzy-oro-flicker-shaman · YouTube https://www.youtube.com/watch?v=5W6c3rgyNtY · poe2db: `Shaman`, `Magnum_Opus`, `Threaded_Light`, `Crown_of_Eyes`, `Oros_Sacrifice`, `Infernal_Step` (2026-12-22 조회) · Ruby Charm 접사 데이터(ExileDB/POE2WAY)
- **미확인**: Guard 450×6의 정확한 수치(가이드 ~2800)와 'Guard가 자해를 먼저 받는다'의 판정 순서, 빈 부적 칸 5개에서 Spirit 200의 실제 상한, 한국 시세.
- **기존 대조**: F19(Walking Calamity + Sacred Flow 빈 부적 정신력)는 Sacred Flow로 **Spirit만** 챙겼고, 여기는 같은 빈 칸에서 Magnum Opus의 부적 6배·Ruby Charm Guard까지 겹친다. Jerry #8·톰 #6은 종자(Squire)에게 Crown of Eyes를 씌우는 구조지만, 여기는 **내가 Crown of Eyes를 써서 Threaded Light의 정신력 스케일을 공격으로 바꾸는** 별개 구조. #23(Runefather's Alloy)·톰 #19·#21과 무관.

---

## 27. 빙결을 3번씩 먹는 '재장전 없는' 크로스보우 샷건 — Permafrost Bolts + Fragmentation Rounds + Shard Scavenger (Witchhunter)

**[Permafrost Bolts(Tier 1: 10갈래 파편, 빙결 축적 200~504% more, 물리 80%→냉기, 관통 2~4, 임팩트 시 2.7m 콘) + Fragmentation Rounds(Tier 1: 빙결 적에게 350~1429% 공격 피해, 물리 100%→냉기, 2m 폭발, 빙결을 소모; '보조 폭발은 빙결을 소모하지 못함'; 희귀 2회·유니크는 빙결당 3회까지 소모) + Shard Scavenger(30 Spirit: 빙결/감전/점화/완전 방어파괴를 소모하면 크로스보우 즉시 재장전 + 수류탄 쿨 1회 복원 + 3초간 크로스보우 공격이 탄약을 소모하지 않음, 내부 쿨 6.65~6.05초) + Arjun's Medal(엔드게임: 수동 재장전 대부분 생략)] = [빙결을 만들고 → 그 빙결을 '자원'으로 Fragment Rounds가 터뜨리면 → Shard Scavenger가 크로스보우를 자동 재장전해 주는 '탄창 없는' 빙결 샷건 루프]**

- **원래 제약**: 크로스보우는 탄창을 다 쓰면 수동 재장전이 필요하고, Fragment Rounds는 "얼어붙은 적"에게만 폭발을 일으킨다. 1.0 크로스보우 개편으로 탄약은 백그라운드에서 재장전되지만 여전히 수동 재장전 구간이 병목.
- **비틀기**: `Permafrost Bolts`가 10파편으로 화면을 빙결시켜 두고, `Fragmentation Rounds`가 그 빙결을 소모해 2m 폭발 + 350~1429%의 대형 타격을 넣는다(poe2db: "Secondary explosions cannot Consume Freeze" → 주 명중 1회가 소모, 보조 폭발은 빙결을 남겨 둬 유니크가 빙결 1회에 3번까지 소모 가능). 1.0에서 빙결을 여러 번 소모할 수 있게 되면서 **빙결 하나가 Fragment Rounds의 탄약**이 되고, 그 소모가 `Shard Scavenger`를 발동시켜 "크로스보우 즉시 재장전 + 수류탄 1회 복원 + 3초 무탄약"을 준다. 내부 쿨(20레벨 6.05초) 안에 다음 빙결 소모를 준비하면 재장전이 사실상 사라진다. Witchhunter는 `Pitiless Killer`(처형)와 `Judge, Jury, and Executioner`(첫 명중 시 적 체력 5~30% 삭제 → 처형 사거리로 밀어 넣음)로 마무리를 맡긴다.
- **poe2db 1.0 확인**: `Permafrost_Bolts`(Tier 1, 10 fragments, 200~504% more Freeze Buildup, 관통 2~4, 품질: 파편 +2), `Fragmentation_Rounds`(Tier 1, vs Frozen 350~1429%, "Consumes Freeze on enemies Hit… Secondary explosions cannot Consume Freeze", 1.0.0B 버전 링크), `Shard_Scavenger`(30 Spirit, 조건·효과·내부 쿨 6.05초@20 전부 1.0 데이터).
- **단점·함정**: 크로스보우 조작(재장전 리듬·조준)이 호불호. 보스는 빙결 후 "짧은 동안 빙결 임계치가 오르므로" Fragment Rounds 사이에 Explosive Grenade로 때워야 한다. 근접 거리에서 쏘지 않으면 파편이 분산돼 빙결이 약해지고, 위치 선정이 나쁘면 둘러싸여 죽는다(가이드 명시). PoExile은 이 가이드의 패시브 트리를 "0.5.5판"으로 표기하지만 arpgdb/poebuilds.app는 12-15 저장 플래너가 1.0 트리라고 기록 — 최신 상태는 수시 확인 필요. 고유는 필수 아님(Hyrri's Ire·Sine Aequo·Yoke of Suffering 권장).
- **출처**: aer0, "Permafrost Bolt Witchhunter Build Guide (1.0)" https://maxroll.gg/poe2/build-guides/permafrost-bolt-witchhunter-build-guide (12-11 1.0 갱신, 12-14 수정) · 요약 https://poebuilds.app/builds/permafrost-bolt-witchhunter/ · arpgdb 정리(2026-12-15) https://arpgdb.com/path-of-exile-2/guides/permafrost-bolt-witchhunter-build/ · PoExile https://poexile.com/builds/permafrost-bolts-witchhunter/ · DevilCat 1.0 十字弩 레벨링 빌드 https://devilcatpoe.com/en/builds/demoncat-permafrost-fragmentation-crossbow-leveling · poe2db: `Permafrost_Bolts`, `Fragmentation_Rounds`, `Shard_Scavenger` (2026-12-22 조회)
- **미확인**: Shard Scavenger의 "수류탄 쿨 복원"이 같은 세트의 수류탄에도 적용되는지, Arjun's Medal의 정확한 1.0 수치, PoExile의 0.5.5 트리 표기와 최신 플래너의 불일치, 한국 시세.
- **기존 대조**: #10(ChronoNova Snap→Ice Nova)과 톰 #7(Frost Wall·Snap)은 마법사 빙결 소모 축이고, 여기는 **크로스보우 탄약·재장전 시스템**과 Shard Scavenger가 핵심. 기존 55종+톰 #27까지 크로스보우 빙결 소모·Shard Scavenger 사례 없음.

---

## 28. 1.0에서 '피독된 적의 임페일을 뽑으면 폭발+상처'가 생겼다 — Whirling Blades로 임페일을 도배하고 Viper Strike로 한 번에 뽑는 보스 삭제 (Infiltrator)

**[Whirling Blades(다단히트 회전으로 임페일 20중첩 적립·치명타 시 추가 부여 — 최대치가 1.0에서 60→20으로 줄었지만 '부여자체가 추출 불가' 규칙 덕에 도배 가능) + Viper Strike(Shroud/Ambush로 들어가 독을 얹은 적의 임페일을 추출 → 1.0 신규: 저장 피해 20%만큼 1.5m 물리 폭발 + Festering Wounds 8초 중첩, 중첩당 독 2% more 최대 20중첩=40% more) + Blade Vortex(주변의 임페일을 뽑아 나선 칼날로 회수) + Eclipse/Shroud(은신 명중을 Ambush로) ] = [회전으로 임페일과 독을 동시에 박아 두고, 의식 칼날 한 방으로 '임페일 저장 피해가 더해진 큰 치명타 + 폭발 + 독 40% more'를 한꺼번에 터뜨린다]**

- **원래 제약**: 1.0에서 임페일은 적중을 겹쳐서 쌓을 수는 있어도 "임페일을 부여하는 적중은 임페일을 추출할 수 없다"는 규칙 때문에 같은 스킬로는 부여와 추출을 겸할 수 없다. 또한 임페일 하나당 추출은 1회, 20중첩이 한계다.
- **비틀기**: 1.0 패치로 **"Extracting Impale from a Poisoned target now causes an explosion … (저장 피해의 20%) … and inflicting Festering Wounds"**가 추가되었다. 그래서 (1) `Whirling Blades`로 피를 흘리며 회전해 임페일을 가득 박고, (2) `Shroud`→`Viper Strike`로 은신(Ambush) 상태에서 독을 묻히며 임페일을 추출하면, 추출된 임페일의 미경감 피해가 그 명중에 합산되고(→ 일반 독 공식상 그만큼 큰 독이 얹힘) 동시에 1.5m 폭발 + `Festering Wounds`(대상 최대 20중첩, 독 효과 2% more/중첩, 1.0.0B 지속 8초)가 전부 맞은 적에게 묻어 후속 독이 40% 더 세진다. 추출 히트가 여러 번이면 중첩이 금방 20에 찬다. `Blade Vortex`는 주변의 임페일을 뽑아 오비탈 블레이드로 돌려 맵핑을 맡는다. Infiltrator는 `Target: Maligaro's Workshop`→`Maligaro's Perfection`(추출 +1)로 한 번에 더 많이 뽑는다.
- **poe2db 1.0 확인**: `Impale` — "Extracting Impale from a Poisoned target also causes the Poison coursing through them to erupt, dealing unscalable Physical damage equal to 20% of the stored damage to the target and all other targets within 1.5 metres and inflicting Festering Wounds…"; 1.0.0 기본 상한 20(이전 60); 1.0.0B Festering Wounds 8초. `Festering_Wounds` — "Poison has 2% more Effect on targets per Festering Wound… up to 20… 8 seconds". `Viper_Strike`·`Whirling_Blades`·`Blade_Vortex` 1.0 데이터 확인.
- **단점·함정**: 2026-12-16 GGG가 Blade Vortex의 이동속도 감소·칼날 지속을 완화 예고. 빌드 작성자 본인은 "2자루 좋은 단검 필요", "초반 물몸", "근접"을 약점으로 명시. 글 후반부 댓글은 "T8 즙 맵부터 둔화"라고 지적. Whirling Blades 자체가 괴물 밀집에 취약하고, 피독을 먼저 묻히지 않으면 폭발·상처가 안 생긴다. SSF에서 T15 클리어 확인(제작자 본인 검증).
- **출처**: Screamheart, "1 SHOT T16 BOSSES! Shadow/Daggers League Starter for 1.0" (Mobalytics Verified, 2026-12-20) https://mobalytics.gg/poe-2/builds/screamhearts-shadow-daggers-build-guide · poe2db: `Impale`, `Festering_Wounds`, `Viper_Strike`, `Whirling_Blades`, `Blade_Vortex` (2026-12-22 조회) · 1.0 패치 노트(Impale 항목, poe2k)
- **미확인**: `Target: Maligaro's Workshop`·`Maligaro's Perfection`의 정확한 1.0 툴팁 수치, 한국 시세.
- **기존 대조**: Jerry #6(Shrapnel Trap 임페일 부여→Lord's Labyrinth로 Dart Trap 추출)과 톰 #12(차율라 빙결 트랩) 및 F/D 케이스 중 임페일 축(D5·D12·D20 등)은 **임페일 부여·추출 분업**이 핵심이고, 여기는 **1.0 신규 '피독 적 임페일 추출 = 폭발 + Festering Wounds'** 자체와 '부여 스킬은 추출 불가' 규칙을 두 스킬로 우회하는 구조 — 겹치지 않음.

---

## 29. 모든 불꽃을 보라색으로 고정하고, Archon의 카오스 토네이도가 Toxic Growth 농포를 '생기자마자' 터뜨린다 — Waking Dream + Archon of Chayula + Toxic Growth (Acolyte of Chayula)

**[Waking Dream(Into the Breach: 1.21초마다 Flame of Chayula 발생 — 보라 불꽃 = 8초 지속 스택형 '피해의 7%를 추가 카오스로', 최대 10중첩) + Lucid Dreaming(1.0: Remnant 효과 50% 증가·수집 반경 50%↑ + Choice of Power로 **모든 불꽃이 보라색**) + Remnant 효과 장갑·반지·목걸이 → 10중첩을 항시 유지] + [Archon of Chayula(100 Glory: 물리·카오스 20% more, 명중 시 25% 위축, 3초마다 2.8m 카오스 토네이도 소환) + Toxic Growth(1.0: 공격당 농포 4개·최대 12개, 지연 후 폭발; '독에 맞으면 더 빨리·더 세게 폭발'; Explosion 0.8m·100% 중독)] = [Archon을 켜면 카오스 토네이도가 농포를 생성 즉시 기폭해 Toxic Growth를 '설치→대기'가 아니라 '연사 즉발'로 변질시키고, 보라 불꽃 10중첩이 포이즌빌드 전체 피해의 50%↑를 카오스 추가 피해로 깔아준다]**

- **원래 제약**: Toxic Growth 농포는 기본 폭발 대기시간이 15초이고, 독을 맞아야 빨리 커진다 → 보스전 페이즈가 길고, 다시 쓰면 먼저 놓은 농포가 덮어쓰기된다. Into the Breach의 불꽃은 세 종류가 무작위로 나와 체력/마나 류가 섞인다.
- **비틀기**: 1.0에서 `Lucid Dreaming`이 3갈래 중 `Choice of Power`로 '모든 불꽃을 보라색'으로 고정하고, 50% Remnant 효과·수집 반경을 자체 부여한다(0.5 이전에는 Into the Breach 지원 스킬 퀄리티가 불꽃 확률을 굴렸다). 장비의 'Remnant effect'까지 더해 보라 불꽃 10중첩을 띄우면 **피해의 70% 이상이 추가 카오스**가 된다. 그 뒤 `Archon of Chayula`의 카오스 토네이도가 0.2초마다 주변을 긁으면서 **Toxic Growth 농포에 독을 묻히고 즉시 기폭**해 준다 — 가이드 표현으로 "Archon의 토네이도가 농포를 생기는 대로 터뜨려서 Gas Arrow 없이 Toxic Growth만 번갈아 써도 된다". Poisonburst Arrow의 포이즌 폭발은 `Herald of Plague`·`Bursting Plague`에 맡긴다.
- **poe2db 1.0 확인**: `Archon_of_Chayula`(1.0.0 Sustained 태그; 100 Glory, 20% more Phys/Chaos, 25% Wither, 3초마다 카오스 토네이도 45~163%·2.8m·8초·200ms 간격), `Toxic_Growth`(1.0.0: 4개/공격, 상한 12, 15초 폭발, 'Poison damage taken grants up to 300% more damage… 최대 보너스까지 (38~2071) 독 피해'), `Waking_Dream`·`Lucid_Dreaming`·`Choice_of_Power`(1.0 트리 데이터), `Into_the_Breach`(1.21초@20, 불꽃 효과 50%↑).
- **단점·함정**: Archon of Chayula는 Tul·Esh 엔드게임 브리치 과제로 해금되는 숨은 노드. Archon 종료 후 20초 재사용 잠금(도미니언 아노인트로 해제 가능하지만 버프 약화). 농포가 독 피해를 못 받으면 새 Toxic Growth가 덮어써서 손해. Remnant가 발밑에 떨어져 줍는 동선 필요. Chayula's Gift(물리 피해 20%를 카오스로)가 방어의 절반을 맡는다.
- **출처**: Goratha, "Poisonburst Arrow Acolyte of Chayula (1.0)" Maxroll 가이드(12-10 1.0 갱신, 12-14 수정) · 요약·검수 https://metaroad.gg/poe2/build-guides/poisonburst-arrow-acolyte-of-chayula-build-guide · https://conquestcapped.com/guides/path-of-exile-2/poisonburst-chayula-build/ (2026-12-11) · https://poebuilds.app/builds/poisonburst-arrow-acolyte/ · poe2db: `Archon_of_Chayula`, `Toxic_Growth`, `Waking_Dream`, `Lucid_Dreaming`, `Into_the_Breach` (2026-12-22 조회)
- **미확인**: 보라 불꽃 수치(7%)가 0.5 표기였고 1.0 데이터에 별도 문구가 없다는 지적(poe2source) — Remnant 효과 50%가 스택 수치에 곱해지는지 실측 필요. 한국 시세.
- **기존 대조**: Jerry #16도 Archon of Chayula를 쓰지만 **Brutus' Lead Sprinkler의 '무기 명중 시 Molten Shower'를 토네이도가 대신 터뜨리는** 구조이고, 여기는 **Toxic Growth 농포 기폭 + 보라 불꽃 10중첩**. F7(헤럴드 Decay 적립 + Frostfire)과 톰 #14(일식)와 무관. Waking Dream/Lucid Dreaming 사례는 기존 55종+톰 #27에 없음.

---

## 30. 시간을 4초 전으로 되돌려 '마나를 쓴 만큼 돌려받는' 무한 마나 — Temporal Rift + Atmospheric Mana (Chronomancer)

**[Temporal Rift(Chronomancer: 0.25초마다 과거 잔상 기록, 최대 16개 → 시전 시 가장 오래된 잔상으로 순간이동하며 생명·마나·ES를 그 시점 값으로 되돌림, 쿨 5.1~7초) + Atmospheric Mana(1.0 신규 서포트: 최근 Low Mana 도달 시 마나 부족해도 시전·트리거 가능) + Comet·Frostbolt·Ice Nova 등 고비용 주문 난사 + Snap/Ice Nova 인퓨전 순환] = [4초간 마나를 전부 털어 Comet을 퍼붓고, Temporal Rift를 누르면 마나가 4초 전 '가득 찬 값'으로 되돌아와 곧바로 다시 퍼붓는다 — 마나 회복 스탯을 딜 서포트로 교체]**

- **원래 제약**: Cast on Elemental Ailment + Spell Cascade로 Comet 3발을 1트리거에 터뜨리면 마나 소모가 감당이 안 되고, 회복 통계·Efficiency 서포트에 투자해야 한다. Temporal Rift도 "생명·마나·ES를 과거 값으로 되돌리는" 생존기로만 쓰였다.
- **비틀기**: `Temporal Rift`의 문장이 "…resetting your Life, Mana and Energy Shield to the values they had at the time"이라, **마나를 최대로 유지한 채 시작해 4초간 전부 쓴 뒤 리프트**하면 마나가 통째로 복구된다. 가이드가 덧붙인 `Atmospheric Mana` 조합이 이를 완성한다 — 4초 사이에 마나를 완전히 비워 Low Mana 조건을 만들면, 리프트 쿨이 오기 전까지 '마나 0으로도 시전'이 가능해져 낭비되는 시간이 사라진다(Temporal Rift 쿨을 터치며 굴리고, 마나 플라스크/잔류물로 다시 차오른다). 저자는 "Temporal Rift 반복 마나 수급이 마나 스태킹 붕괴 이후 가장 안정적"이라며 Recoup 버전이 Lich로 옮겨간 뒤에도 이 빌드를 Chrono의 본체로 유지한다.
- **poe2db 1.0 확인**: `Temporal_Rift`(0.25초마다 잔상, 최대 16, 쿨 5.1초@20, 0.10초 시전, "reset your Life, Mana and Energy Shield…", Phased Form 지연 피해 제거; 1.0.0 버그 수정), `Atmospheric_Mana`(1.0.0 신규, Low Mana 최근 도달 시 부족 마나 무시), `Comet`, `Snap` (2026-12-22 조회).
- **단점·함정**: Temporal Rift는 4초 전 '위치'로도 돌아가므로 뒤로 튕겨나간다(보스 패턴 회피에 취약). 쿨이 5.1초라 4초 계약이 빡빡하고, 저자는 "으로 난사가 4초보다 빨라지면 리프트 타이밍을 기다려야 한다"고 명시. Low Mana를 한 번도 안 찍으면 Atmospheric Mana는 무용지물. 저자는 Recoup 중심 변형이 Lich로 이관됐다고 공지.
- **출처**: PaintMasterPoE, "[1.0] CoA Comet Chronomancer" (Mobalytics Verified, 2026-12-21 업데이트) https://mobalytics.gg/poe-2/builds/cold-cast-on-crit-archmage-paintmaster · poe2db: `Temporal_Rift`, `Atmospheric_Mana`, `Comet`, `Snap` (2026-12-22 조회)
- **미확인**: 리프트 후 마나 회복이 실제로 '가득 찬 값'까지 돌아가는지(가이드 주장), Atmospheric Mana와 Temporal Rift를 함께 놓은 뒤의 실전 DPS, 한국 시세.
- **기존 대조**: Jerry #18(Atmospheric Mana + Mana Remnants, Stormweaver)는 **잔류물로 마나를 재충전**하는 루프이고, 여기는 **시간을 되돌려 마나를 회수**하는 Chronomancer 전용 구조 — 같이 쓰이는 부품은 Atmospheric Mana 하나뿐, 순환 원리가 다름.

---

## 31. Blood Ground 위를 회전하면 Cyclone이 '나선 출혈 파동'으로 변질된다 — Sevira's Devotion + Herald of Blood + Cyclone (Master at Arms)

**[Sevira's Devotion(1.0 Lineage 서포트, 65렙, Strength: 공격이 적중하면 그 적에게서 Blood Nova 발동 — 쿨 4초, 현재 생명력 25%를 소모해 무기 무관 물리 공격 피해, 회피 불가, 반경 2m, 4초간 Blood Ground 1.6m 남김) + Cyclone(1.0: Blood/Sand 태세에서 쓰면 피의 파동·모래 원판이 날아가고, **"spinning over Blood Ground causes it to become Blood-Enhanced"** — Blood-Enhanced: 공격 피해 115~218%, 출혈 부여, 0.62초마다 반경 2.5m 나선 파동, 공격 속도 증가가 파동 생성률에도 적용) + Herald of Blood(적 처치 시 피의 폭발) + Blood Price(1.0 리워크: Blood Magic으로 마나 문제 해결)] = [Sevira가 적중마다 피를 뿌려 Blood Ground를 남기고, 그 위를 Cyclone으로 회전하면 그 자리에서 Blood-Enhanced로 전환되어 출혈 나선 파동이 끊이지 않는다]**

- **원래 제약**: Cyclone은 기본 29~56% 공격 피해의 회전 공격이고, Blood/Sand 태세 강화는 사용 시작 후 6초만 유지된다. Blood Ground는 그동안 아무 스킬도 강화하지 않는 장식이었다.
- **비틀기**: 1.0 패치의 Cyclone 문장 **"spinning over Blood Ground causes it to become Blood-Enhanced"**가 열쇠다. `Sevira's Devotion`을 `Herald of Blood`(또는 아무 공격)에 꽂아 두면 명중 때마다 Blood Nova가 터지고(쿨 4초, 현재 생명력 25% 소모) 그 자리에 **Blood Ground가 깔린다**. Cyclone으로 그 지대를 지나가기만 해도 Blood-Enhanced 상태가 되면서 **115~218%의 출혈 회전 + 0.62초마다 2.5m 나선 파동**(공격 속도가 파동 생성률에도 적용)이 나온다. 작성자는 맵핑에서 Sevira가 몹을 자동 폭발시키며 Blood Ground를 남기고, Cyclone이 그걸 밟는 것만으로 Blood-Enhanced가 켜져 사실상 원버튼이라고 설명한다(보스전만 Greentusk+Engage+Gladiator's Prowess 콤보).
- **poe2db 1.0 확인**: `Cyclone`(1.0.0C 링크; Tier 7, 330% 공격 속도, "Overlapping an Elemental Ground Surface…", "spinning over Blood Ground causes it to become Blood-Enhanced", Blood-Enhanced 115~218%·출혈·Wave radius 2.5m·0.62초마다), `Seviras_Devotion`(Lineage, 65렙, Blood Nova 쿨 4초, 현재 생명력 25% 소모, Blood Ground 1.6m·4초), `Herald_of_Blood`, `Bloodied_Blade` (2026-12-22 조회).
- **단점·함정**: Sevira's Devotion은 매 발동마다 현재 생명력 25%를 먹는다(자해물). Lineage라 캐릭터당 1개. 새 계열 1.0 저자가 "Cyclone이 초반엔 약하다"며 Charged Slash로 레벨링 후 전환을 권장(가이드 WIP). Greentusk 콤보는 보스전 전용이고, Cyclone 자체는 곧 버프 예고(GGG)되어 본문 수치가 바뀔 수 있다. 장비 요구가 높다(무기 2자루/양손, Ryslatha's Coil 등).
- **출처**: Ronarray, "[1.0] Cyclone / Charged Slash - Master at Arms Duelist" (Mobalytics Verified, 2026-12-20) https://mobalytics.gg/poe-2/builds/cyclone-duelist-build-leveling-starter · poe2db: `Cyclone`, `Seviras_Devotion`, `Herald_of_Blood`, `Bloodied_Blade`, `Charged_Slash` (2026-12-22 조회)
- **미확인**: Blood Ground가 지속 4초·반경 1.6m라 실제 전투중 비는 구간, Blood-Enhanced 전환 판정(밟는 순간 전체 전환인지 지속 중 유지인지)의 실측, 한국 시세.
- **기존 대조**: 톰 #5(회오리바람+화염 주문 발동, 칼날 도관 감전 지대 흡수)는 Cyclone이 **원소 지대를 흡수해 원소 피해 50%를 얻는** 구조이고, 여기는 **Blood Ground를 밟아 Blood-Enhanced 출혈 파동으로 변질**시키는 다른 지대 상호작용 — 결과 방식 모두 다름. Jerry #1·#25·톰 #25·#26의 출혈 축과도 무관(Sevira's Devotion은 기존 55종+톰 #27에 없음).

---

## 32. 맞으면 켜지고, 폭발이 폭발을 부르는 0버튼 자기순환 — Wind Dancer + Repulsion(Blasphemy) + Living Lightning II + Brutus' Lead Sprinkler ×2 (Oracle/Titan, 힘 스태킹)

**[Wind Dancer(1.0: 피격 시 반응 체계) → Blasphemy로 묶인 Repulsion(Verisium Rune 저주: 적에게 Fragility 20 부여, 저주에 걸린 적을 명중하면 저주를 지우고 1.5m 물리 폭발·넉백, 쿨 0.5초×5) → 그 폭발이 적중이 되어 Living Lightning II(번개 명중 시 Living Lightning 소환, 0.2초 쿨×8, 최대 8개, 각각 3발 체인 빔)와 양손에 든 Brutus' Lead Sprinkler ×2의 'Hits with this Weapon → Molten Shower'를 발동 → 그 Molten Shower 명중이 다시 Repulsion 저주를 터뜨림 + Augury/Cannonade 등 힘 25당 화염 플랫] = [한 번 맞는 순간부터 'Repulsion 폭발 → 트리거 연쇄 → Repulsion 재발동'이 주변에 적이 있는 한 스스로 돌아가는 0버튼 힘 스태킹 폭탄]**

- **원래 제약**: Repulsion은 "적을 저주로 건 뒤 그 적을 때려야remove되어 터지는" 수동 견제 스킬이고, 쿨 0.5초×5회, 무엇보다 **적의 레벨이 젬 레벨 상한을 넘으면 저주가 아예 안 걸린다**(poe2db: `Curse does not apply to enemies above level (20—0)`). Living Lightning과 Molten Shower는 각각 "번개 명중", "이 무기 명중"을 발동 조건으로 기다리는 트리거 스킬이다.
- **비틀기**: `Blasphemy`가 Repulsion을 오라 저주로 바꾸고, `Wind Dancer`가 피격을 계기로 루프에 불을 붙인다. Repulsion의 폭발은 "적중" 취급이라 `Living Lightning II`를 부르고, 거기서 나온 체인 번개 빔과 두 자루의 `Brutus' Lead Sprinkler`(힘 25당 5% 확률로 Molten Shower 발동) 명중이 다시 저주에 걸린 적을 때려 다음 Repulsion 폭발을 터뜨린다. 그래서 가이드 표현 그대로 **"주변에 대상이 있는 한 이 루프는 멈추지 않는다"**. 딜은 힘 스태킹 — Sprinkler의 "힘 25당 공격 화염 피해 5~10 추가"와 Molten Shower 발동률이 같은 힘 하나로 함께 오른다.
- **poe2db 1.0 확인**: `Repulsion` — Spell(Attack/Trigger/AoE/Physical/Curse), **비용 (6~32) Ward**, "Spend Runic Ward to Curse enemies with a Verisium Rune, inflicting them with Fragility. Hitting these enemies removes the Curse to Trigger an explosion…", 저주 지연 1.5초, 쿨 0.5초(5회), Repulsion Wave 50~204%·반경 1.5m. `Living_Lightning_II` — Tier 4, +5 Int, "Supported Skill Triggers Living Lightning on dealing Lightning Damage Hits", 0.2초 쿨(8회), 최대 8개, 지속 30초, 각 3발 체인. `Wind_Dancer`, `Blasphemy`·`Brutus_Lead_Sprinkler` (2026-12-22 조회).
- **단점·함정**: **1.0 핵심 변경 — Repulsion이 폭발 발동마다 Runic Ward를 소모**하게 되어(가이드: "Repulsion will cost runic ward on each explosion trigger"), Ward 회복·최대치에 투자해야 한다(기본 재생 5%/초, `Remnants of Kalguur`로 수급, 가이드 기준 300+ Ward면 Sustain 해결). 젬 레벨 18 이전에는 고레벨 적에게 저주가 안 걸려 루프가 안 돈다. 적이 주변에 없으면 정지하며 보스전엔 Shockwave Totem·Forge Hammer·Infernal Cry·Armour Breaker 등 버튼을 더 쓴다. 저자는 1.0 기준 "다른 클래스, Titan이 안전"이라고 수정. 큰 물리 한 방에는 취약.
- **출처**: UncleJay, "REPULSION AUTOBOMBER - Strength Stack 0 button Oracle" (Mobalytics, 1.0 갱신 2026-12-19) https://mobalytics.gg/poe-2/builds/repulsion-autobomber-strength-stack-unclejay · poe2db: `Repulsion`, `Living_Lightning_II`, `Wind_Dancer`, `Blasphemy`, `Brutus_Lead_Sprinkler` (2026-12-22 조회)
- **미확인**: 1.0 실전 캐릭터(UncRacle, 80레벨 Oracle)의 폭발 빈도·Ward 소모량 수치, Wind Dancer가 루프에 정확히 어떻게 기여하는지(가이드 요약은 "피격 1회 후 발동"), 한국 시세.
- **기존 대조**: Jerry #16(Archon of Chayula 토네이도 × Sprinkler)도 Sprinkler의 '무기 명중 시 Molten Shower'를 쓰지만, 거긴 **브리치 과제로 해금되는 토네이도**가 발동원이고, 여기는 **Blasphemy-Repulsion 저주 폭발 ↔ Molten Shower/Living Lightning의 자기순환** — 다른 비틀기. 기존 55종+톰 #27에 Repulsion·Living Lightning II 사례 없음.

---

## 33. 오라로 변한 깃발이 '나 자신도 영향 대상'이라 Inspiring Leader의 저항 +25가 내게도 적립된다 — The Fallen Formation(Enduring Legacy) + Inspiring Leader (Master at Arms)

**[The Fallen Formation(1.0 리워크 체갑옷: +60 Spirit, 13레벨 `Enduring Legacy` 부여) → Enduring Legacy(메타 버프: 소켓한 Banner 스킬들의 오라를 깃발을 설치하지 않고 항상 '나와 주변 아군'에게 적용; 깃발당 60 Spirit 예약, 깃발 아우라 효과 50%↓·범위 42%↓@20) + Inspiring Leader(아노인트 노터블: "Banners also grant +25% to all Elemental Resistances for affected targets") + War/Defiance/Dread Banner 소켓 + Inspiring Leader 자체가 '깃발의 영향 대상'에 나를 포함] = [깃발을 바닥에 발는 번거로운 버프가 아니라 항상 켜지는 자기 오라로 바꾸고, 그 깃발이 나에게 적용된다는 점을 이용해 Inspiring Leader의 모든 원소 저항 +25를 3중으로 챙긴다]**

- **원래 제약**: Banner 스킬은 바닥에 겂으며 그 안에 서야 효과를 받는 설치형 버프라, 전열을 옮기는 동안 오라가 끊기고 Inspiring Leader(+25 all res for affected targets)도 '깃발에 영향을 받는 대상'이 있어야만 의미가 있다. The Fallen Formation은 원래 방어구 계열 보조 스킬만 줬다.
- **비틀기**: 1.0에서 `The Fallen Formation`이 `Enduring Legacy`를 부여하도록 리워크되었다. 이 메타 버프는 **"Applies the Auras of socketed Banner Skills around you, affecting you and nearby allies constantly without placing the Banners"**라, 깃발이 '나를 포함해' 常시 오라로 작동한다. 여기에 `Inspiring Leader`를 아노인트하면, 깃발의 '영향을 받는 대상'이 하나라도 있으면 모든 원소 저항 +25가 붙는데 — 깃발이 오라로 나 자신을 상대로 적용되므로 **나도 대상**이 된다. 작성자(FGKorbyn21)는 깃발 2장+Inspiring Leader로 3회분, **모든 원소 저항 +75**를 받는다고 보고한다(동시에 War Banner 계열의 12% more damage·12% 공속·정확도 25%·방어/회피 15% more·이동속도 15% 등). 방어구에 +60 Spirit이 내장돼 깃발 1장분 Spirit을 상쇄하고, 품질다 올리면(가이드: 품질이 예약 효율을 올림 — 버그 가능성 명시) 부담이 줄어든다.
- **poe2db 1.0 확인**: `The_Fallen_Formation` — Lamellar Mail, 13레벨 `Enduring Legacy` 부여, +60 Spirit, 1.0.0 버전 기록 있음. `Enduring_Legacy` — "Applies the Auras of socketed Banner Skills around you, affecting you and nearby allies constantly without placing the Banners", 깃발당 60 Spirit 예약, `Socketed Banner Skills have (69— 50)% less Aura Magnitudes`, `(60— 41)% less Area of Effect`, 품질: 예약 효율 (0—10)%↑. `Inspiring_Leader` — 아노인트(NOTABLE): "Banners also grant +25% to all Elemental Resistances for affected targets" (2026-12-22 조회).
- **단점·함정**: 깃발 2장이면 120 Spirit 예약(+60 내장 → 부족분 60은 목걸이 Spirit 등으로 메워야 함). 깃발 오라 효과·범위가 절반 가까이 깎이므로 생 Bare 깃발만큼 강하지 않다. 품질로 예약 효율을 올리는 건 작성자도 "버그일 수 있다"고 명시. 저자는 "수백만 골드 장비 업그레이드" 버전 얘기라 저예산도 가능한지는 별개. Inspiring Leader 아노인트 재료(Liquid Paranoia + Diluted Greed×2) 필요.
- **출처**: FGKorbyn21, "Eviscerate gets Stronger!?! - NEW TECH - HUGE Build Update" (YouTube, 2026-12-17) https://www.youtube.com/watch?v=IVPeXBKNT2A · poe2db: `The_Fallen_Formation`, `Enduring_Legacy`, `Inspiring_Leader` (2026-12-22 조회)
- **미확인**: "모든 원소 저항 +75"가 깃발 3장분인지 영향 대상 수 계산인지(가이드 구두 설명), Self가 'affected target'에 포함되는지의 인게임 판정, 품질 예약 효율의 버그 여부, 한국 시세.
- **기존 대조**: 기존 40종·Jerry 23종·톰 27종 중 깃발(Banner)·Enduring Legacy·Inspiring Leader 사례 없음.

---

## 34. 1.0에서 '균열 여진이 같은 대상을 여러 번 때리는' 규칙이 풀리자, 자가 여진 한 방으로 8균열이 겹쳤다 — Volcanic Fissure + Aftershock II + Marauding Mace (Knight)

**[Volcanic Fissure(1.0.0 변경: "Aftershocks of Molten Fissures can now hit the same target multiple times if multiple fissures aftershock underneath them at the same time" — 분기 균열은 같은 균열로 취급, 상한 8개·지속 12초) + Aftershock II(지원 슬램에 35% Surpassing chance to cause an Aftershock) + 무기 접사 'Surpassing chance to cause an Aftershock'·패시브로 65% + Marauding Mace(1.0 신규 엔드게임 원픈 메이스: 명중당 방어구 (150~250) 파괴 — % 방어구 파괴와 곱해짐)] = ["다른 슬램으로 균열을 다시 때려야 여진이 난다"는 제약을 자가 여진으로 없앤 뒤, 8균열 여진이 한 보스에 전부 겹치며 슬램 한 방에 보스 방어구를 완전 파괴한다]**

- **원래 제약**: Volcanic Fissure의 여진은 **"Using a different Slam on a Molten Fissure creates a spreading Aftershock"**라 균열을 다른 슬램으로 다시 때려야 났고, 여진 하나는 보통 한 대상에 한 번만 들어갔다. 1.0에서 VF의 자체 피해는 너프됐지만 이 규칙 변경이 남았다.
- **비틀기**: 1.0.0에서 Molten Fissure 여진은 **"같은 대상에 여러 번 적중할 수 있다"**로 바뀌었다. `Aftershock II`의 35%에 무기 접사의 여진 확률(+30%)을 더해 65%로 **내 슬램이 스스로 여진을 만들게** 하고, 패시브·무기 세트 포인트로 더 올린다. 그러면 균열 8개(상한)에 이미 여진이 끼어 있고, `Marauding Mace`의 **"Breaks (150~250) Armour on Hit"**가 균열·여진의 모든 다중 적중마다 평탄값으로 방어구를 깎아 % 증가 방어구 파괴와 곱해져 보스 방어구를 한 방에 완전 파괴한다(제목의 "Fully break boss armour in a SINGLE swing"). `Seismic Upheaval`로 균열 수를 늘리고, Knight는 `Summon Squire`·Shockwave Totem·Earthquake를 겹쳐 쓴다.
- **poe2db 1.0 확인**: `Volcanic_Fissure` — 1.0.0 변경: "Aftershocks of Molten Fissures… can now hit the same target multiple times…", 공속 100%·0.15초 추가 공격 시간, 80% 물리→화염, 여진 70% less, 균열 상한 8·지속 12초·분기 2회, 품질: (0—20)% Surpassing chance to cause an Aftershock. `Aftershock_II` — Tier 4, "35% Surpassing chance to cause an Aftershock". `Marauding_Mace` — 77레벨 원픈 메이스, "Breaks (150— 250) Armour on Hit" (2026-12-22 조회)
- **단점·함정**: VF의 자체 피해량은 1.0에서 너프됨(제작자: "이 테크와는 무관"). 여진 하나가 한 대상에 70% less라 "8균열 여진 전부가 풀 피해로 꽂히는" 건 아니고 적중 횟수가 늘어나는 셈. 65% 자가 여진은 `Aftershock II` + 무기 접사 + 소량의 패시브가 필요. 균열 12초·상한 8개라 2~3슬램을 미리 깔아야 하고, `Marauding Mace`는 77레벨 드랍(1H 메이스)
- **출처**: Path of Chores, "[PoE2] New 1.0 tech - Fully break boss armour in a SINGLE swing with this level ONE gem" (pobarchives DLPBXHny, 2026-12-18) https://pobarchives.com/build/DLPBXHny · YouTube https://youtu.be/GM6iCYxc9B8 · poe2db: `Volcanic_Fissure`, `Aftershock_II`, `Marauding_Mace`, `Seismic_Upheaval` (2026-12-22 조회)
- **미확인**: 8균열 여진이 실제로 한 보스에 몇 회적중하는지의 실측, Marauding Mace 국내 시세, 정확한 자가 여진 확률 합산.
- **기존 대조**: F10(Volcanic Fissure + Shockwave Totem + Font of Mana + Tectonic Ground)과 D6/D10(지면 분쇄 돌기둥)은 VF를 쓰지만 음열을 "다른 스킬로 발동"시키거나 지대 딜이 핵심이었고, 여기는 **1.0 변경 '여진 단일 대상 다중 적중' + Aftershock II 자가 여진 + Marauding Mace 완전 방어구 파괴**가 핵심. Jerry #25의 VF는 이동 중 덤불 트리거용 — 무관.

---

## 35. 샌드 디스크가 박는 고정 방어구 파괴 820을 '대상이 받는 화염 피해 증가'로 환전 — Sandblast + Eroding Sands + The Molten One's Gift

**[Sandblast(1.0 신규 Tier 13 검 스킬: 공격 명중으로 Glory를 쌓아 100에서 사용 → 내 주위 3m Sand Disk 10초 유지·0.15초 간격 물리 타격, 재사용으로 지속 연장) + Eroding Sands(1.0 신규 Tier 1 서포트: 'Sand Disk를 만드는 스킬'에게만, 샌드 디스크 명중 시 방어구 (1~820) 파괴 — **지원 스킬 젬 레벨의 영향을 받는다**) + The Molten One's Gift(아노인트: "Fully Broken Armour you inflict also increases Fire Damage Taken from Hits" + 완전 파괴 효과 15%↑) + 근접 스킬 레벨 목걸이·장갑] = [1.5초 안에 모든 적을 완전 방어구 파괴 상태로 만들어, '받는 화염 명중 피해'를 34%까지 띄우는 지속형 화염 취약 장판]**

- **원래 제약**: 완전 방어구 파괴는 보통 한 번에 큰 방어구 파괴를 박는 무빙·광역 방어구 파괴 스킬이 필요하고, The Molten One's Gift의 "완전 파괴가 화염 명중 피해를 올린다"는 조건을 보스에 상시 유지하기 어렵다.
- **비틀기**: `Eroding Sands`의 방어구 파괴가 **상수처럼 보이지만 실제로는 지원 스킬 젬 레벨을 따라 1→820으로 커진다** — 목걸이·장갑의 "+ 근접 스킬 레벨"이 `Sandblast`를 타고 들어가면 `Eroding Sands`의 방어구 파괴가 급등한다. `Sandblast`는 Glory가 차면 3m 디스크를 10초간 내 주변에 그리고 **0.15초마다 자동 타격**하니, 작성자 기준 일반 몹 1.5초·금 몹 0.5초 안에 완전 방어구 파괴가 걸린다. 여기에 `The Molten One's Gift`를 아노인트하면 완전 방어구 파괴가 "받는 화염 명중 피해 증가"로 바뀌어(가이드: 완전 파괴 효과 35% 투자 시 +34% 화염 피해), 같은 빌드의 화염 딜(Oro's Sacrifice/Infernal Step 등)이 곱해서 공합니다. 보너스로 `Ancestral Cry`의 강화를 받은 Sandblast는 "Strike로도 판정돼" Volcanic Eruption 화염구가 추가 타격을 한다(Crouching_Tuna).
- **poe2db 1.0 확인**: `Sandblast`(1.0.0 신규, Tier 13, 100 Glory, Sand Disk 23~36%·반경 3m·10초·0.15초, 품질: 지속 +3초·반경 +1m), `Eroding_Sands`(1.0.0 신규 서포트 Tier 1, "Supports Skills which create Sand Disks, causing those Sand Disks to Break Armour on Hit — (1~820) Armour"), `The_Molten_Ones_Gift`(아노인트 노터블: "+10% 화염 저항 / 완전 방어구 파괴 효과 15% 증가 / Fully Broken Armour you inflict also increases Fire Damage Taken from Hits") (2026-12-22 조회)
- **단점·함정**: 완전 방어구 파괴가 전제라 보스 방어구·방어구 파괴 저항에 따라 시간이 길어질 수 있다. Sandblast는 **Glory 100을 공격 명중으로 직접 쌓아야** 하고 유니크 몬스터에게는 생성량 50% 감소. 디스크가 3m로 추적형이라 근접전에서 유리하고, 1.5초의 사전 시간이 필요. The Molten One's Gift는 아노인트(재료 필요). 본인 빌드(#26)는 Shaman 트리라 Sacred Flow와 포인트 경합.
- **출처**: DevilCat Exile Codex 유입 제안 十狂怒 (2026-12-21) https://devilcatpoe.com/en/builds/tenfrenzy-oro-flicker-shaman · Crouching_Tuna, "Thorns 'Autobomber' Ritualist Build Guide" https://www.youtube.com/watch?v=tuEK3JlLMfs (Ancestral Cry-Sandblast 상호작용) · poe2db: `Sandblast`, `Eroding_Sands`, `The_Molten_Ones_Gift` (2026-12-22 조회)
- **미확인**: "1.5초 안에 완전 파괴"·"+34% 화염 피해" 수치는 작성자 인게임 관찍 기준, 한국 시세.
- **기존 대조**: Jerry #13(Warbringer)은 방어구 파괴가 **내 모든 피해 증폭·음수 방어도**로 바뀌는 구조이고, 여기는 **대상이 받는 '화염 명중 피해' 증가** + 1.0 신규 Sandblast/Eroding Sands 샌드 디스크 엔진이 핵심 — 다른 케이스. Sandblast·Eroding Sands 사례는 기존 55종+톰 #27에 없음.

---

## 36. 스펙터가 '내 발소리'에 죽고 다시 살아나며 혜성을 쏟는다 — Decompose 트리거 신발 + Sacrifice + Cast on Minion Death + Grim Feast (Blood Mage)

**[Decompose(신발에 붙은 'Grants Skill: Decompose' — 1.0 Conquerors 신발 접사 'of Blood', 또는 Corpsewade 고유의 '1.2m 이동마다 Decompose 발동'이 대표) + Sacrifice(60 Spirit Tier 14: "your Undead Reviving Minions can be used in place of Corpses by your skills") + Blood Elemental 스펙터 ×3(각 58 Spirit) + Cast on Minion Death(지속 소환수가 죽을 때마다 50 기본 에너지×1.57 → max에서 소켓 주문 발동: Comet + Living Bomb + Spell Cascade) + Grim Feast(30 Spirit: Reviving Minion 사망 시 최대 생명의 35%를 Grim Remnant로 저장 → Grim Resurrection으로 저장된 생명만큼 즉시 부활, 쿨 1초)] = [걸을 때마다 Decompose가 스펙터를 '시체'로서 소모해 죽이고, 그 죽음이 Comet을 부르고, Grim Feast가 그 혜성을 또 사각주사로 되살려 반복 — 걷기만 하는 혜성 비]**

- **원래 제약**: Decompose는 "주변의 시체 하나를 소모"하는 스킬이라 사체가 없으면 못 쓰고, Cast on Minion Death는 "지속 소환수가 죽을 때"만 에너지를 주고, 죽은 소환수는 오래 기다려야 돌아온다.
- **비틀기**: `Sacrifice`가 "언데드 Reviving Minion을 시체 대신 사용 가능하게" 해주는 한 줄로 Decompose의 '시체'를 스펙터로 바꿔치기한다 — 그러면 Decompose가 걸을 때마다 스펙터를 소모해 죽이고, 그 죽음이 `Cast on Minion Death`의 에너지(소환수 Power 비례)로 들어가 `Comet`·`Living Bomb`을 발동시킨다. 그러면 `Grim Feast`가 죽을 때마다 쌓아둔 잔류물(최대 66,124 생명)로 `Grim Resurrection`(쿨 1초)을 부르면 스펙터를 즉시 전원 부활 → Decompose가 다시 죽임 → 다음 Comet. 그래서 **Grim Feast의 쿨타임 회복이 곧 혜성 딜량**이 된다. 스펙터는 Spirit당 소환수 Power가 가장 높은 Blood Elemental(58 Spirit)을 쓴다.
- **poe2db 1.0 확인**: `Decompose`(Spell, AoE, Fire, Chaos, Duration — "Consume a Corpse…", Corpsewade 고유 "Trigger Decompose every 1.2 metres travelled", Conquerors 신발 접사 "Grants Skill: Decompose" 1.0 데이터), `Sacrifice`(Tier 14, 60 Spirit, "…your Undead Reviving Minions can be used in place of Corpses by your skills, but your Minions Revive more slowly"), `Cast_on_Minion_Death`(Tier 8, 30 Spirit, "Gains 50 base Energy when a Minion is killed… (21—57)% increased Energy gained"), `Grim_Feast`(Tier 4, 30 Spirit, "Reviving Minions store 35% of maximum Life in Remnants on death… Grim Resurrection 1초 쿨, 66,124@20", 1.0.0 'increased effect of remnants now scales stored life' 버그 수정) (2026-12-22 조회)
- **단점·함정**: **17일 핫픽스: 런포저드(Runeforged) 신발을 신으면 Decompose가 동작하지 않음** — 작성자 핀고정. 스펙터가 없으면 무한 루프가 깨지며, 스펙터는 Act 4 Aggorat에서 사제가 기둥을 든 소환수도(Goliath)를 변환시켜야만 잡을 수 있는 Blood Elemental(모두 일반 몹이어야 함). 1.0에서 Comet 에너지 요구치가 240으로 올라가 스펙터 강화가 필요하고, 18일자 코멘트 기준 Spirit ~372(Blood Elemental3 + 메타). 마나 연소 맵 변동은 MoM 빌드 직격. 포탑 변경으로 랩포저드 신발 등 개선본이 필요. Blood Mage의 Sanguimancy(생명 비용) + Vitality Siphon으로 비용을 판다.
- **출처**: 디넬(DNEL, Korean streamer, 96 Blood Mage 1.0) — 9SKY 정리(2026-12-18, 1.0·17일 핫픽스 반영) https://ninthskygames.com/en/poe2/guides/infinite-comet-blood-mage · poe.ninja 캐릭터 https://poe.ninja/poe2/profile/DNEL-7382/conquerorsofwraeclast/character/DNEL · poe2db: `Decompose`, `Corpsewade`, `Sacrifice`, `Cast_on_Minion_Death`, `Grim_Feast` (2026-12-22 조회)
- **미확인**: Comet 240 에너지·Blood Elemental 최강 스펙터는 작성자 주장(9SKY도 미측정 표기), 한국 시세.
- **기존 대조**: Jerry #14·F11(소환수 기폭용)과 톰 #24(소환수 맹약으로 늑대를 사료로)는 **적을 폭파**하는 구조이고, 여기는 **내 소환수의 '죽음'과 '재소환'을 주문 트리거 연료로** 쓰는 반복 룬 — 무관. 기존 55종+톰 #27에 Cast on Minion Death·Grim Feast·Decompose 사례 없음.

---

## 37. Sunder의 균열을 따라 질주하면, 거점을 지운 킬이 Shroud를 되돌리고 분신 3명도 함께 Sunder를 찍는다 — Sunder + Shroud (Titan)

**[Sunder(Tier 9, 2화면짜리 균열이 전방을 순차로 갈며 적들을 때리고, 맞은 적 수만큼 최대 7개 충격파를 방출 — 추가 AoE 없이도 화면을 넘는 사거리) + Shroud(1.0 신규 단검 이동기: 표적 방향으로 질주하며 Stealth 진입 + 출발지에 Shade 생성; "Killing an enemy resets this Skill's Cooldown if it has no uses available and you are not in Stealth") + Shroud를 무기 세트 1·2 모두에 체크(안 하면 분신이 Sunder를 못 쏘고 사라짐) + 2세트 단검(빠른 공속)+방패, 1세트 Giant's Blood로 양손 메이스+방패 — The Vertex의 '능력치 요구 없음'으로 Giant's Blood 성립] = [Sunder의 긴 균열이 적을 죽일 때마다 Shroud가 돌아와 균열 속도와 같은 속도로 계속 질주하고, 남기는 Shades가 내가 Stealth에서 쓰는 Sunder를 50% less로 그대로 따라 찍어 화면 밖까지 갈린다]**

- **원래 제약**: Shroud는 9초 쿨(쿨 사용 횟수 기반), "Stealth 중이 아닐 때 적을 처치하면 쿨 초기화" — 즉 직접 피격·즉시 처치가 없으면 한 번 쓰고 9초를 서 있어야 한다. Sunder는 한 자리에 서서 캐스팅해야 하는 슬램이다.
- **비틀기**: `Sunder`의 균열이 화면을 훑으며 다단히트로 몹을 지우기 때문에, **내가 Sunder를 쏠 때 생기는 처치들도 Shroud의 '처치 시 쿨 리셋'을 발동**시킨다(셀프 캐스팅과 동시에 제자리에 서 있지 않고 질주). 그래서 Sunder를 꽂고 바로 Shroud로 질주하면 균열이 계속 적을 죽이며 Shroud가 다시 차고, 균열 속도와 질주 속도가 비슷해 균열을 따라 함께 달리게 된다. "Shroud로 Sunder의 후딜을 캔슬"하는 것이 고속 루프. 또 Shroud가 남기는 Shade는 Stealth에서 쓴 근절 공격을 50% less로 따라 하므로, Shroud를 양 무기 세트에 켜 둬야 **Shades 3명이 각자 AI로 Sunder를 쏜다**. Giant's Blood + The Vertex로 2세트 단검+방패를 유지하며 1세트 양손 메이스 Sunder를 쓴다.
- **poe2db 1.0 확인**: `Sunder`(1.0.0 링크; Tier 9, 309~653%·파도 0.9m·홈마다 +0.2m·최대 5단계, "Wave causes Shockwaves from up to 7 Enemies in each Area", 편수험 제한), `Shroud`(1.0.0C 링크; 단검 요구, 쿨 9초, Stealth 진입·Shades 생성, "Killing an enemy resets this Skill's Cooldown if it has no uses available and you are not in Stealth") (2026-12-22 조회)
- **단점·함정**: **1.0.0c(12-17) 패치: 'Shroud 자신의 피해가 적을 죽일 때 쿨이 초기화되는 것'을 버그로 보고 수정** — 다른 스킬(Sunder)로 죽인 킬이 여전히 쿨을 리셋하는지는 패치노트에 명시 없음(9SKY도 미검증 표기). 단일 대상에는 Sunder가 약해 보스는 Earthshatter로 따로 처리(제작자: "클리어 강한 건 보스 약하고 반대도"). 분신이 Sunder를 따라 하려면 Shroud를 두 무기 세트 모두 체크해야 하고(댓글 다수가 이 함정에 걸림), 2세트에 단검을 넣어야 해서 속성·방어구 요구가 빡빡. Giga 탱키 희귀 몹을 한꺼번에 상대하면 흐름이 끊긴다.
- **출처**: XTheFarmerX, "My Favorite Build of 1.0 | Speedy Sunder Titan" (YouTube, 2026-12-17) https://www.youtube.com/watch?v=iDO04LsirCM · Mobalytics 가이드(2026-12-20) https://mobalytics.gg/poe-2/builds/xthefarmerx-sunder-shroud-titan-slammer · Kami 요역 https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-guerrier-sunder-shroud-titan-saison-1-0/ · 9SKY 1.0.0c 노트 https://ninthskygames.com/en/poe2/guides/sunder-titan · poe2db: `Sunder`, `Shroud` (2026-12-22 조회)
- **미확인**: 1.0.0c 패치 후 'Sunder 킬'이 Shroud 쿨을 되돌리는지 여부(가이드 12-20 갱신이라 아직 성립으로 보이지만 패치노트 문구만으로는 미확정), 한국 시세.
- **기존 대조**: Jerry #16·#32·톰 #14의 Shades/Ambush 활용과도 무관(전자들은 Stealth 분신 자체가 주제가 아님). 기존 40종·Jerry 23종·톰 27종에 Sunder × Shroud 사례 없음.

---

## 38. 마구스가 시전한 화염 주문이 Raging Spirits를 그리고 그 '만빙 임페일'을 스웜이 뽑아 방어구를 깎는다 — Demon Magus + Raging Spirits + Impale + Ravenous Swarm(Excision) (Infernalist)

**[Demon Magus(1.0 Infernalist 'Vassal of K'Tash' 부여: 소켓 주문을 Reviving Demon Magus가 대신 시전 — 내가 비용을 내지만 소환수 주문 비용 50% 감소, 소켓 스킬 종류당 15% more) + Raging Spirits(1.0.0c 변경: "Fire spells cast by your Demon Magus can now create spirits from Raging Spirits" — 화염 주문 사용 시 1.5m 반지름당 스피릿·화염 투사체 적중당 스피릿, 최대 10개) + Raging Spirits에 Impale 지원(소환수 명중이 임페일 부여) + Ravenous Swarm에 Excision(1.0.0 신규: 임페일 추가 추출 +1) + Vaal Guard 스펙터 수류탄이 가스·점화 지대를 기폭] = [마구스가 똑박똑박 시전하는 Living Bomb·Flame Wall·Fireball이 Raging Spirits를 공급하고, 그 스피릿이 박은 임페일을 끊임없이 뽑아 방어구를 갈아, Skeletal Sniper의 가스 회랑을 Vaal Guard 수류탄이 자동 기폭]**

- **원래 제약**: Ravenous Swarm은 산성·방어구 파괴용 벌퇴이지만 임페일을 쌓을 수단을 스스로 가질 았고, 부여 스킬은 "부여하는 적중은 추출 불가" 규칙으로 같은 스킬이 부여와 추출을 겸할 수 없다.
- **비틀기**: 1.0.0c 버그 수정으로 `Demon Magus`가 소켓한 화염 주문(Living Bomb·Flame Wall·Fireball)을 시전하면 그 자체로 `Raging Spirits`가 쏟아지게 되었다. 마구스는 4~5번째 소켓에 Vulnerability·Frost Bomb까지 가지며 지속적으로 화염 주문을 반복 → Raging Spirits 상한 10을 늘 채운다. 스피릿에 `Impale`을 붙여 두면 적에 임페일이 쌓이고, 별개 스킬인 `Ravenous Swarm`에 1.0 신규 `Excision`("Supported Skills extract 1 additional Impale on Hit")을 넣으면 스웜이 임페일을 자동으로 뽑아 추가 피해·파열 + 방어구 파괴를 빠르게 쌓는다. 본체는 `Skeletal Sniper`의 명령 스킬(Gas Arrow 구름)과 `Vaal Guard` 스펙터 수류탄(구름 기폭 + 점화 지대)으로 단일을 채운다. Raging Spirits는 언데드라 `Muster` 서로 다른 소환수 종류 보너스도 받는다.
- **poe2db 1.0 확인**: `Demon_Magus`(1.0.0 추가 + 1.0.0C "Fire spells cast by your Demon Magus can now create spirits from Raging Spirits and Spirits of Solerai"; 비용 50%↓, 소켓 스킬 수당 15% more), `Raging_Spirits`(Tier 4, 30 Spirit, 최대 10, 5초, "Fire Spells you or your Meta Minions use will also summon Raging Spirits"; 1.0.0C 링크), `Excision`(1.0.0 신규, Tier 3, "extract 1 additional Impale on Hit"), `Ravenous_Swarm`(1.0 데이터·Excision 지원 목록 포함) (2026-12-22 조회)
- **단점·함정**: 제작자(Mynriath) 강점으로는 검색 저렴·Act 1부터 성립(SSF/HC 태그), 약점은 느릴 이동속도와 **젬 교환의 번거로움**. Demon Magus는 어센던시 첫 선택(Spirit 불요)이고, 1.0.0c 전에는 Raging Spirits를 못 소환해지므로 반증필수. Skeletal Sniper3·Vaal Guard 스펙터·Brute 등 소환수 종류와 Spirit 배분이 빡빡. `Muster`는 1.0에서 언데드 한정. `Excision`을 레이븐스 스웜에 넣고 스피릿에 `Impale`을 넣어야 해 가이드의 주력 구성과 세부 서포트가 다를 수 있음.
- **출처**: Mynriath, "Minion Commander Infernalist (1.0)" Mobalytics 가이드(2026-12-17 갱신) 요역 https://poebuilds.app/builds/infernalist-commander-mynriath/ · YouTube 데모 https://www.youtube.com/watch?v=P_emXNs6-n4 · poe2db: `Demon_Magus`, `Raging_Spirits`, `Excision`, `Ravenous_Swarm` (2026-12-22 조회)
- **미확인**: Excision을 Ravenous Swarm에 넣은 구성에서 스웜이 임페일을 실제로 추출한다는 인게임 테스트(poebuilds.app는 가이드 텍스트를 전한 것), 한국 시세.
- **기존 대조**: Jerry #14·F14(소환수 기폭)·톰 #24(소환수 사료)와 무관, Jerry #28(본체 Viper Strike 임페일 추출)·#32(Repulsion 자동폭발)과도 다른 구조. 기존 55종+톰 #27에 Demon Magus 사례 없음.

---

## 39. 내게 걸린 Temporal Chains이 내 '신전 버프'까지 늘려준다 — The Hammer of Faith ×2 + Atziri's Allure + Cospri's Will + Wanderlust (Chronomancer)

**[The Hammer of Faith(양손 메이스, 61렙: "Every 10 seconds, gain a random non-damaging Shrine buff for 20 seconds" — 두 자루라면 10초마다 20초 버프 2개(×2) + Temporal Chains(저주받은 대상의 다른 효과가 25% 더 느리게 만료됨) + Atziri's Allure(1.0: 20% less curse effect 삭제; 내가 시전하는 저주를 시전자에게 반사) + Cospri's Will("Curses you inflict have infinite Duration" → 한 번 시전으로 맵 내내 유지) + Wanderlust(둔화 무시) + Chronomancer 패시브 20% + 패시브 10% = 효과 만료 75% 지연 상한] = [내게 걸린 저주가 적에게 걸 저주를 나 자신에게 돌리고, 그 Temporal Chains이 던전 버프/신전 버프의 '만료'를 최대 75%까지 늘려 20초짜리 Shrine 버프가 ~80초간 유지된다]**

- **원래 제약**: The Hammer of Faith의 Shrine 버프는 20초짜리 무작위 비병킷 버프라 두 자루를 들어도 끊기는 시간이 길다. Temporal Chains은 「적」을 둔화시키는 저주이지 내 버프 지속시간을 늘려주는 수단이 아니다.
- **비틀기**: `Atziri's Allure`가 "시전한 저주가 나에게도 반사됨" → `Temporal Chains`이 나에게 걸린다. 저주 문장 "대상의 다른 효과가 25% 더 느리게 만료"는 **내 Shrine 버프에도 적용**이고, Chronomancer의 '효과 만료 75%까지 둔화' 상한과 만나면 20초가 ~80초로 늘어난다. `Cospri's Will`은 저주 지속시간을 무한으로 만들어 맵당 1회 시전으로 끝나게 하고, `Wanderlust`로 저주의 59% 둔화는 무시한다(둔화 면역) — 느린 만료만 받는다. `Soul Tether`로 Lee일과 재생 초과학을 ES로 돌려 버틴다.
- **poe2db 1.0 확인**: `The_Hammer_of_Faith`(양손 메이스, "Every 10 seconds, gain a random non-damaging Shrine buff for 20 seconds"), `Atziris_Allure`(1.0.0 변경: "No longer has Supported Skills have 20% Less Curse Effect", "Curses inflicted by Supported Skills are reflected back to you"), `Cospris_Will`("Curses you inflict have infinite Duration", "Curses you inflict can affect Hexproof Enemies"), `Temporal_Chains`(Tier 7, "Curse makes other effects on targets expire 25% slower", 46~59% 둔화), `Wanderlust`, `Soul_Tether` (2026-12-22 조회)
- **단점·함정**: 제작자(PaintMasterPoE) 스스로 "어렵게 시작하는 빌드, 저유니크가 비싸다"며 경고. **The Hammer of Faith 두 자루** 필요(제작자도 이게 그렇게 비쌀 줄 몰랐다고 언급). Rigwald's Ferocity 서포트 50디바인. **Temporal Chains 모드 맵에서는 저주가 덮어쓰여지므로 피해야** 하고, **무기 교체 시 Shrine 버프가 전부 지워진다**. Chronomancer가 셈인 전탄 약질: Giant's Blood로 생명이 반으로 줄어 ES 처리가 까다롭다. 레벨링은 시전자로 하다 Act 2 첫 보스 이후(≈18렙) 양손 메이스로 전환(제작자는 Act 1~2만 테스트).
- **출처**: PaintMasterPoE, "Melee Shrine Stacker Chronomancer" Mobalytics(1.0, 2026-12-13 갱신) 요역 https://poebuilds.app/builds/melee-chronomancer/ · YouTube https://www.youtube.com/watch?v=bPMquLcqU-g · poe2db: `The_Hammer_of_Faith`, `Atziris_Allure`, `Cospris_Will`, `Temporal_Chains`, `Wanderlust`, `Soul_Tether` (2026-12-22 조회)
- **미확인**: Shrine 버프 '20초 → ~80초' 산수(20%+10%+25% 등 합산 방식), 한국 시세.
- **기존 대조**: Jerry #3(Scold's + Atziri's Allure 자기 취약으로 방어도 0)과 Atziri's Allure를 쓰지만, 거긴 **방어도 0 강제**이고 여기는 **자기 Temporal Chains로 버프 만료 지연(Shrine 80초)** — 다른 결과. 톰 #8(메기노드 허리띠로 플라스크 무한)과도 무관. 기존 55종+톰 #27에 Shrine·Atziri's Allure 자기 TC 사례 없음.
---

## 40. 격분 충전을 다 먹인 다음 'Strike'인 사이클론을 쓰면, 잔상이 여러 위치에서 사이클론을 반복한다 — Echoing Strikes + Cyclone (Knight)

**[Echoing Strikes(Tier 9 주문, 검 요구: 격분 충전을 전부 소모해 다음 Strike를 강화 — 강화된 Strike가 "fleeting afterimages of yourself"를 만들어 추가 위치에서 그 Strike를 Echo 반복; 잔상 1개 + 소모한 격분 충전당 +1개, 최소 1충전 요구, 쿨 9초@20) + Cyclone(공격 태그에 **Strike**를 달고 있는 채널링 스킬) + Engage(초록 엄니 2세트로 격분 충전 공급) + Gladiator's Prowess + Burgeon II/Rage III] = ["다음 Strike 강화" 버프가 Strike 태그를 가진 사이클론에 붙어, 잔상들이 각자 회전을 되풀이해 화면을 여러 겹으로 갈아버린다]**

- **원래 제약**: Echoing Strikes는 "next Strike" 하나를 희생시켜 잔상을 남기는 단발성 버프다. 한 번 쓰이고 잔상이 한 대 치고 사라지는 게 정상이다.
- **비틀기**: `Cyclone`은 이름은 회전이지만 태그에 `Strike`가 달린 채널링 스킬이라 Echoing Strikes의 "다음 Strike 강화"를 받는다. 채널링 동안 강화 판정이 유지되면서 잔상이 한 번 베고 사라지지 않고 **계속 회전**하고, 격분 충전을 많이 모아 소모할수록 잔상 수가 늘어난다(1 + 소모 충전수). 그래서 보스전 루틴이 "Engage로 격분 충전 → Gladiator's Prowess → Echoing Strikes로 충전 전부 소모 → Cyclone"이 되고, 평시에는 Engage와 Gladiator's Prowess로 스탠스를 오가며 Cyclone을 돌린다. 가이드 제목 자체가 Echoing Cyclone. 1.0 16일 업데이트로 Cyclone의 최소 채널 시간이 줄고 기본 피해가 약 +28% 늘었다.
- **poe2db 1.0 확인**: `Echoing_Strikes`(1.0.0 링크; "Consume all Frenzy Charges to Empower your next Strike… creates 1 afterimage, plus 1 additional afterimage per Frenzy Charge Consumed", 검 요구, 쿨 9.00s@20), `Cyclone`(Strike 태그 채널링), `Greentusk`(Engage로 격분 충전 생성), `Gladiator's Prowess`, `Culmination II` (2026-12-22 조회)
- **단점·함정**: 제작자(Big Ducks)가 약점으로 "**최소 2버튼 빌드**"를 적어놓음(Engage·Echoing Strikes·Cyclone). **Cyclone이 현재 Giant's Blood + 방패 조합에서 동작하지 않는다**고 작성자가 버그로 신고(1.0). 후반에는 Svalinn과 시너지 때문에 Eviscerate 전환 가능성 언급. Greentusk나 Engage/Gladiator's Prowess 등 세팅이 비쌀 수 있음(거래 선호).
- **출처**: Big Ducks, "Echoing Strikes Cyclone Knight" Mobalytics(1.0, 2026-12-17 갱신, 5단계) 요역 https://poebuilds.app/builds/echoing-strikes-cyclone-knight/ · YouTube day 3 https://www.youtube.com/watch?v=YbP_w2RM0KY · GGG 12-16 발표(pathofexile2.com/community/post/11223) · poe2db: `Echoing_Strikes`, `Cyclone`, `Greentusk` (2026-12-22 조회)
- **미확인**: 잔상이 회전을 계속한다는 실제 프레임·지속 방식(가이드 서술 기준), 한국 시세.
- **기존 대조**: F6·D5·D13(초록 엄니 Engage→격분→Eviscerate)은 **격분 충전을 Eviscerate에 직접 쓰는** 구조이고, 여기는 **Echoing Strikes로 충전을 태워 'Strike 태그' 사이클론의 잔상을 늘리는** 구조 — 다른 결과. 톰 #5(사이클론+화염 주문+블레이드 도관)와도 무관. 기존 55종+톰 #37에 Echoing Strikes 사례 없음.

---

## 41. Snakepit을 왼손에 끼우면 프로스트볼트가 관통 대신 포크하고, 빙벽 빙정을 부순 치명타가 혜성을 부른다 — Snakepit + Frostbolt + Frost Wall + Cast on Critical Comet (Oracle)

**[Snakepit(진주 반지, **왼쪽 반지 칸**: "Left ring slot: Projectiles from Spells Fork", "cannot Pierce") + Frostbolt(원래는 "Pierces all Targets"인 느린 관통 투사체 — Snakepit의 '관통 불가'로 인해 포크로 전환되어 포크 후 겹치는 폭발로 터짐) + Frost Wall 빙정(적 근처에 소환해 Frostbolt로 파괴 → 치명타 다수 적중) + Cast on Critical(100 Spirit, 치명타 명중 에너지 → 만수 시 소켓 주문 발동: Comet + Living Bomb) + Forced Outcome(오라클: 빗나간 뒤 확정 치명타) ] = [프로스트볼트 한 발이 포크되며 폭발해 화면을 덮고, 보스에선 빙벽 빙정을 부수는 치명타가 Cast on Critical을 차서 혜성을 자동으로 떨어뜨린다]**

- **원래 제약**: Frostbolt는 모든 대상을 관통하는 한 줄기 투사체라 단일·광역 모두 한 방향만 맞는다. Cast on Critical은 1.0에서 보조 에너지 배율이 삭제되고 치명타 확률 보너스가 20%→10%로 줄고 패시브 트리의 치명타 노드 대부분이 사라져 "예전처럼 즉발 연사"가 불가능해졌다.
- **비틀기**: `Snakepit`을 왼쪽 반지 칸에 끼우면 "주문 투사체는 관통 불가·포크"로 바뀌며, **원래 관통하는 Frostbolt가 강제로 포크**하게 되어 두 갈래로 갈라진 끝에서 폭발(2.4m)이 겹친다. 보스에서는 `Frost Wall`의 빙정을 적 위에 소환해 `Frostbolt`로 부수면 **빙정 파괴의 다수 치명타**가 `Cast on Critical` 에너지를 채워 `Comet`+`Living Bomb`을 자동 발동. 오라클의 `Forced Outcome` 확정 치명타가 치명타 확률 투자 부족을 보완한다. 치명타 확률 30~40%를 노리고 원소 균형(EE)·Atmospheric Mana로 마나를 해결.
- **poe2db 1.0 확인**: `Snakepit`(진주 반지, 32렙, 왼쪽 칸 Fork·오른쪽 칸 Chain +1, "Projectiles from Spells cannot Pierce", "Left ring slot: Projectiles from Spells Fork"), `Frostbolt`(1.0.0 링크; "Fire a slow-moving Piercing Projectile… explodes on colliding with terrain", 폭발 반경 2.4m, 1.0 품질에 "10% chance to fire 8 additional projectiles in a circle"), `Cast_on_Critical`(1.0.0 변경: "Now has Buff grants 10% Increased Critical Hit Chance" — 20%→10%), `Frost_Wall`, `Comet` (2026-12-22 조회)
- **단점·함정**: 1.0에서 Cast on Critical의 숨은 에너지 배율이 삭제돼 예전 연사가 막혔고(Frostbolt+Snakepit의 "포크 후 폭발" 서술은 여러 1.0 가이드가 확증하나, CoC 트리거 효율은 빙결 기반 Cast on Elemental Ailment 대안보다 약할 수 있음 — 1.0 후반 다수 가이드는 CoA로 이동했고 zen_m은 CoC 유지). **Frost Wall은 1.0에서 쿨 사용 3→1회, 쿨 5→3초로 너프**. Snakepit 없이는 32렙 전까지 Frostbolt를 못 씀(그 전엔 Ice Nova/Frost Darts). 보스전 마나 부족 상시. Maxroll 티어 C(리그 스타터).
- **출처**: zen_m, "Frostbolt Cast on Critical Comet Oracle" Maxroll(1.0, 12-11·13일 갱신) 요역 https://poebuilds.app/builds/frostbolt-coc-comet-oracle/ · Maxroll https://maxroll.gg/poe2/build-guides/frostbolt-cast-on-crit-comet-oracle · planner https://maxroll.gg/poe2/planner/pm39d0py · 보조 정리 https://poe2-build-navi-jp.github.io/en/builds/druid/frostbolt-comet-oracle/ · poe2db: `Snakepit`, `Frostbolt`, `Cast_on_Critical` (2026-12-22 조회)
- **미확인**: 1.0에서 Frostbolt가 포크 직후 '충돌 지형' 없이 폭발하는 코드 경로(가이드 서술과 poe2db 문구 간 차이), 한국 시세.
- **기존 대조**: Jerry #19(Snap→Comet 소켓 순서 + EE)은 Cast on Elemental Ailment에 Snap을 꽂는 구조이고, 여기는 **Snakepit으로 Frostbolt를 포크 폭발로 바꾸고 Cast on Critical + 빙벽 빙정으로 트리거**하는 전혀 다른 엔진. Tom #7(Frost Wall + Snap)과도 무관. 기존 55종+톰 #37에 Snakepit 사례 없음.
---

## 42. 격분 충전을 먹일 때만 빙결 파편이 터지고, 미라지 분신들은 공짜로 같은 창을 더 던진다 — Glacial Lance + Mirage Deadeye + Barrage (Deadeye)

**[Glacial Lance(Tier 7 창 공격: 관통하는 얼음 창을 던져 지나간 자리에 빙결 파편을 남김 — "Consumes a Frenzy Charge if possible to cause the glacial fragments created by the first Projectile to explode outwards after a short duration", 폭발 314~755%·길이 2.6m; Frenzy-Charged 파편 지속 1초, 일반 파편 6초; "Number of Projectiles cannot be modified", 관통·포크·분할 불가) + Mirage Deadeye(데드아이 전직 분신) + Projected Mirage(회피 구르기 때마다 링크한 스킬을 쏘는 미라지) + Barrage(격분 충전을 소모해 공격을 반복) + Idol of Eramir(셉터에 소켓해 충전 생성 실질 2배) + Thaumaturgic Generator 아노인트] = [격분 충전이 있을 때마다 첫 창의 파편이 1초 뒤 겹폭발하고, 분신·미라지가 같은 창을 더 던져 창 수 제한·프로젝타일 제한을 우회한다]**

- **원래 제약**: Glacial Lance는 "Number of Projectiles cannot be modified"라 투사체를 늘릴 수 없고, 파편 폭발은 **격분 충전이 있을 때만** 일어난다. 반면 Barrage는 격분 충전을 먹는 스킬이라 둘은 충전을 두고 경합한다.
- **비틀기**: 격분 충전을 먹인 **첫 발**만 파편을 폭발시키고, 이후 Barrage가 같은 공격을 반복할 때마다 파편이 다시 폭발(가이드: "Barrage spends Frenzy Charges to repeat the attack"; Rakiata's Flow는 Barrage가 강화한 동안만 동작). 프로젝타일 수를 늘릴 수 없는 대신, `Mirage Deadeye`와 `Projected Mirage`가 **같은 Glacial Lance를 별도 시전**해 창 숫자를 채운다. `Idol of Eramir`(셉터 소켓)이 충전 생성을 2배로, `Thaumaturgic Generator` 아노인트가 권능·인내 충전까지 공급. 1.0: Frostbolt 등과 달리 Glacial Lance는 창 1발 + 파편 폭발이 핵심.
- **poe2db 1.0 확인**: `Glacial_Lance`(1.0.0 링크; 60% 공속, 213~405%·폭발 314~755%·길이 2.6m, 80% 물리→냉기, 냉기/동결 축적 118~157% more, "Consumes a Frenzy Charge if possible…") (2026-12-22 조회)
- **단점·함정**: 가이드(aer0)는 1.0 12-11에 갱신됐지만 "**엔드게임 부분을 중심으로 아직 전면 갱신 중**"이고 **영상은 0.5.5**. 제작자 약점: 보스 얼리기(페이스탱크)용으로 만들지 않음, 딥 엔드게임은 장비 필요. Maxroll 리그 스타터 B. Idol of Eramir·라인리지(Rakiata's Flow) 등 가격.
- **출처**: aer0, "Glacial Lance Deadeye" Maxroll(1.0, 2026-12-11 갱신) 요역 https://poebuilds.app/builds/glacial-lance-deadeye/ · Maxroll https://maxroll.gg/poe2/build-guides/glacial-lance-deadeye · planner https://maxroll.gg/poe2/planner/4h6gzj0x · poe2db: `Glacial_Lance` (2026-12-22 조회)
- **미확인**: 1.0 실전에서 Barrage 반복타가 '파편 폭발'을 매번 재발동하는지(가이드 서술 기준), 한국 시세.
- **기존 대조**: 톰 #36·#37(회오리 사격 복제 + 얼음 화살/피뢰침)은 활 투사체 복제 구조이고, 여기는 **창 1발 고정 + 격분 충전 조건부 파편 폭발 + 미라지 분신 시전** — 다른 스킬군. 기존 55종+톰 #42에 Glacial Lance 사례 없음.

---

## 43. 마크를 굴리면 투구가 연무를 부르고, 연무가 다시 은신과 분신을 만든다 — Pounce + Cross Slash + Fidelio(Curtain Call) + Prospero's Due (Infiltrator)

**[Pounce(늑대 변신 도약: 소켓한 마크 젬을 Trigger — Predator's Mark 대신 "that Mark will be Triggered") + Cross Slash(늑대 변신 후퇴 베기: "Hitting a Marked enemy with both gouges will Activate the Mark") + Fidelio(1.0 신규 Shaded Mask 투구: "Trigger Curtain Call when your Marks Activate"; "Surprise enemies in your Presence when you break Stealth"; Stealth가 깨진 직후 Deflect 판정 Lucky) → Curtain Call(0.5초 쿨: "a burst of smoke which Blinds… grants you Stealth, and leaves a Shade where you stood", 3m 실명, 2초 은신 불검지) + Prospero's Due(아노인트 전용: Shade 생성 시 권능 충전을 전부 소모해 충전당 Shade 추가 생성, Shade가 죽으면 20%로 충전 회복) + Pounce에 Sniper's Mark + 패시브 Resonance(마크 활성화 시 권능 충전) + Perfect Crime(Scapegoat: 피격 시 Shade)] = [마크 활성화 한 번이 연무→재은신→새 Shade로 이어지고, 그 Shade가 Ambush 공격을 50% less로 복제하며, 권능 충전이 Shade로 환전된다]**

- **원래 제약**: Shades(분신)는 은신에서 나오는 근접 공격(Ambush)을 50% less로 따라하는 것뿐인데, 은신 진입 수단(Shroud)은 쿨이 길고 직접 공격해야 한다. Curtain Call은 "마크가 활성화"될 때만 터진다.
- **비틀기**: 보통 마크는 대상이 죽을 때·특정 조건에 활성화되는데, `Cross Slash`로 마크 대상에 양 발톱을 맞히면 바로 Activate되고, `Pounce`는 소켓한 마크 젬(Sniper's Mark)을 대신 Trigger해 마크를 적용한다. 그러면 `Fidelio`가 `Curtain Call`을 자동 발동 — 3m 실명 + 즉시 은신 + 출발지에 Shade 생성. `Stolen Sight`(근처 실명 적이 있으면 명중·회피·치명타 상승)가 상시로 켜지고, `Perfect Crime`의 Scapegoat로 피격 시에도 Shade가 쌓인다. 후반에는 `Prospero's Due` 아노인트로 "Shade 생성 시 권능 충전 전부 소모 → 충전당 Shade 추가" + Pounce에 꿰어 둔 Sniper's Mark + `Resonance`(마크 활성화 시 권능 충전)로 충전을 순환하고, `Quipolatl's Thesis`로 Glory를 꾸준히 확보해 `Eclipse`(모든 공격이 Ambush 판정·Shade 만료 방지)를 상시 유지.
- **poe2db 1.0 확인**: `Fidelio`(1.0.0 신규, 54렙 Shaded Mask, "Grants Skill: Level 13 Curtain Call", "Trigger Curtain Call when your Marks Activate"), `Curtain_Call`("Triggers when your Marks activate to create a burst of smoke which Blinds… grants you Stealth, and leaves a Shade"; 0.5s 쿨, 3m 실명, 2초 비검지), `Pounce`("if a Mark gem is socketed into this Skill, that Mark will be Triggered"; 탈리스만 요구), `Cross_Slash`("Hitting a Marked enemy with both gouges will Activate the Mark"), `Prosperos_Due`(아노인트), `Sniper's_Mark`, `Eclipse` (2026-12-22 조회)
- **단점·함정**: **제작자(Dreamcore) 본인이 "EXTREMELY EXPERIMENTAL BUILD, CONTAINS SEVERAL UNTESTED MECHANICS & INTERACTIONS. DO NOT FOLLOW UNLESS YOU LIKE PROBLEM SOLVING!"라고 대문짝 경고** — 1.0(12-11) 등재이지만 **미검증 상호작용 포함**. poe2db상 Pounce·Cross Slash는 **탈리스만 요구**인데 가이드 본문엔 요건 우회 설명이 없음(무기 세트2 탈리스만 등 추정 — 미확인). Shades는 최대 3(나이트워커 +2), 6초 지속.
- **출처**: Dreamcore, "[1.0] Wolfshade Infiltrator" Mobalytics(1.0, 2026-12-11) https://mobalytics.gg/poe-2/profile/dreamcore/builds/1-0-wolfshade-infiltrator · 공개 소개 영상 https://youtu.be/EbDVFY13mvw · poe2db: `Fidelio`, `Curtain_Call`, `Pounce`, `Cross_Slash`, `Prosperos_Due` (2026-12-22 조회)
- **미확인**: 위 실험적 상호작용 전반(제작자도 미검증), 마크 활성화가 어떤 마크(Sniper's Mark 등)에서도 Curtain Call을 발동하는지의 세부.
- **기존 대조**: Jerry #23·톰 #14(Eclipse/Blade of Night)·#42/제리 #37(Shroud 이동기)와 달리, 여기는 **Fidelio의 '마크 활성화 → Curtain Call' 트리거로 은신과 Shades를 자급**하는 것이 핵심. 1.0 신규 투구 Fidelio 사례는 기존 55종+톰 #42에 없음.

---

## 44. 참을 '쓸 수 없게' 만든 대신 6칸이 전부 상시 고유 버프가 된다 — Pragmatism + Wildwood Empowerment(Beira's Anguish) + Gas Arrow (Infiltrator)

**[Pragmatism(1.0.0 리워크 Maji Platemail: "+(1—3) Charm Slots", "Charms cannot be Used", "Grants Wildwood Empowerment Bonuses based on your Charms"; 200~260% 방어도·회피, +17% 카오스 저항; The King in the Mists 드롭) + Wildwood Empowerment(참마다 다른 상시 보너스, 유니크 참은 별도 보너스; 같은 보너스는 중복 불가 — 예: Beira's Anguish "Drop Ignited Ground while moving, which lasts 8 seconds and Ignites as though dealing Fire damage equal to 20% of your maximum Life"; Thawing 75% 빙결 지속 감소; Stone +1000 기절 임계치; Golden "Damage of Rare and Unique enemies Hitting you is Unlucky"; Valako's Roar 10초마다 격분 충전; Breath of the Mountains 10초마다 권능 충전) + Gas Arrow(가스 구름)] = [참 6칸을 '능동 사용' 대신 '영구 패시브'로 바꿔, Beira's Anguish가 걸으면 점화 지면을 상시로 깔아 Gas Arrow를 스스로 기폭시키고 신발 슬롯을 비운다]**

- **원래 제약**: Charms은 '발동하면 끝'인 소모품이고, 참 칸은 기본 3칸(벨트 등으로 늘림)이다. Gas Arrow는 구름을 터뜨릴 점화 지면(예: Birth of Fury 신발의 Flamewalker)이 따로 필요했다.
- **비틀기**: `Pragmatism`의 Wildwood Empowerment는 참을 **쓰지 않는 대신**(Charms cannot be Used) 장착한 참마다 상시 보너스를 준다. Beira's Anguish를 꿰면 그 상시 보너스가 **"걸으면 8초짜리 점화 지면을 깔며 최대 생명 20% 화염 피해로 점화"**라서, Birth of Fury 신발 없이도 이동만으로 Gas Arrow의 가스 구름이 자가 기폭한다(Fubgun 1.0 Gas Arrow 인필 엔드게임 변형, 12-17 추가). 남는 신발 슬롯은 일반 방어/이동 신발로, 나머지 5칸은 상시 고유 버프로 환전(75% 빙결/둔화 감소, 처치 시 Onslaught/ES 재충전, 참의 10초 충전 등). +1~3 참 칸으로 최대 6칸.
- **poe2db 1.0 확인**: `Pragmatism`(1.0.0 리워크 문구 전문), `Wildwood_Empowerment`(상시 보너스 목록 — Beira's Anguish 포함 전문 확인), `Beiras_Anguish`(참 자체 효과는 '사용 시' 4초 지면; Wildwood 보너스는 '이동 중 8초 지면'으로 별개), `Gas_Arrow` (2026-12-22 조회)
- **단점·함정**: **참을 아예 쓸 수 없으므로** '필요할 때 터지는' 참 사용 효과를 포기해야 한다(참의 Wildwood 상시 보너스로 갈음). 같은 Wildwood 보너스 중복 불가. 유니크 참의 Wildwood 보너스는 참 자체 효과와 다르다. Gas Arrow 변형은 **Birth of Fury의 기존 바디가 1.0 리워크를 안 받은 물건일 수 있으니 확인 필요**(1.0 노트)이며, Gas Arrow 인필 자체는 1.0 핫픽스로 'Blazing Vortex가 복제한 반환 투사체 데미지'가 막혔지만 구름 폭발 딜은 유지. 제작자(Fubgun)는 Pragmatism을 '딜은 안 올려주지만 유틸·방어가 막대한 아이템'이라고 평가.
- **출처**: Fubgun, "[1.0] Fubgun Gas Arrow Shadow" Mobalytics(1.0, 2026-12-19 갱신) https://mobalytics.gg/poe-2/builds/gas-arrow-shadow · ARPG Central Fubgun/Tsunoken 정리(12-14, 12-17 변형 추가) https://www.arpgcentral.com/tsunoken-sanba-path-of-exile-2-gas-arrow-blazing-vortex-infiltrator/ · Pragmatism 표 https://exalted.gg/poe2/Pragmatism · poe2db: `Pragmatism`, `Wildwood_Empowerment`, `Beiras_Anguish` (2026-12-22 조회)
- **미확인**: Wildwood Empowerment의 Beira's Anguish 점화 수치(최대 생명 20%)가 실제 기폭에 충분한지, 한국 시세.
- **기존 대조**: Jerry #4는 `Leave No Trace`(Area Fire = Detonator) + Oil Grenade로 가스화살을 기폭했고, 여기는 **Pragmatism의 Wildwood 상시 보너스(Beira's Anguish)가 점화 지면을 공급**하는 전혀 다른 기폭 수단. #24의 Birth of Fury(Flamewalker 신발)를 **신발에서 빼**주는 변형. 기존 55종+톰 #42에 Pragmatism 사례 없음.

---

## 45. 지금까지 누른 적 없는 주력기가 '마나 플라스크 연타'로 발밑에 수십 개 깔린다 — Keelhaul + Cradle of Blood + Original Sin (Assassin)

**[Keelhaul(벨트, 1렙: "Grants Skill: Level 1 Geyser", "Trigger Geyser Skill when you use a Flask"; 플라스크 회복률 50% 감소, 라이프·마나 플라스크 초당 1~2 충전) + Cradle of Blood(1.0 신규 Anemic Flask, 60렙: "Requires no charge to use", "Consumes all charges when used to grant Bloodwell for (8—12) seconds", 마나 회복 없음; **1.0.0C: 1초에 1회 넘게 사용 불가**) + Geyser(0.15초마다 타격·1.2m·6초·최대 15개; 동결 축적 100% more) + Original Sin(원소 피해 → 카오스 전환, 내 Presence의 적 카오스 저항 0) + Withering Touch·Withering Disintegration(위축이 카오스 명중 피해까지 증가) + Assassin's Mark + Cross Slash(2세트 Changeling Talisman)] = [주력 스킬 버튼 자체가 없고, 플라스크 키를 누르면 Keelhaul이 Geyser를 발동시켜 발밑에 간헐천을 쌓는다 — 카오스 전환 + 위축으로 화면 전체가 녹는다]**

- **원래 제약**: Geyser는 Keelhaul 벨트가 부여하는 스킬이라 직접 시전하면 마나·쿨·상한(15개)이 걸리는 일반 주문이고, 플라스크는 충전이 떨어지면 못 쓴다.
- **비틀기**: 1.0 리워크 `Keelhaul`이 "플라스크를 쓸 때마다 Geyser 발동"으로 바뀌었고, 새 유니크 `Cradle of Blood`는 **"충전 없이 사용 가능"**이라 키를 꾹 누르는 만큼 매번 Geyser가 터진다(제작자 영상: 최대 40개까지 유지 가능하다고 언급, poe2db상 Geyser 상한 15개·0.15초 타격·6초 지속). 마나 플라스크라 마나도 안 오르지만, 그 대가로 Bloodwell이 붙는다. 카오스 전환은 `Original Sin`이 원소→카오스 + Presence 적 카오스 저항 0으로 해결하고, Geyser가 0.15초마다 때리므로 `Withering Touch`의 위축이 순식간에 쌓이고 `Withering Disintegration` 패시브로 '위축 = 카오스 명중 피해 증가'까지 붙는다. 보스는 `Assassin's Mark`를 건 뒤 2세트 Changeling Talisman으로 `Cross Slash`(늑대 변신 두 발톱 모두 마크 대상 적중 시 마크 활성화 → Critical Weakness 10중)로 터뜨린다.
- **poe2db 1.0 확인**: `Keelhaul`("Trigger Geyser Skill when you use a Flask"), `Cradle_of_Blood`(1.0.0 신규 + 1.0.0C 초당 1회 제한, "Requires no charge to use"), `Geyser`(0.15초·1.2m·6초·상한 15), `Original_Sin`, `Withering_Disintegration`, `Cross_Slash`, `Assassins_Mark` (2026-12-22 조회)
- **단점·함정**: **1.0.0C 패치로 Cradle of Blood는 1초에 1회 초과 사용 불가**(툴팁에는 추후 반영) — 연사 속도 상한이 생겼다. 필수 유니크 3종(Keelhaul·Cradle of Blood·Original Sin)이 준고가(거래 선호). 9SKY 검증표: Keelhaul 1.0 레벨 요건은 제작자 아이템·영상 기준으로 미확인. 'Geyser 40개'는 제작자 영상 서술(상한 15와 충돌 — 미확인). 1.0.0C의 Shroud/Hotfix 관련은 이 빌드와 직접 무관.
- **출처**: 춘삼(Choonsam, 한국 플레이어, lv92 인필춘삼) — 9SKY 정리(1.0, 2026-12-15) https://ninthskygames.com/en/poe2/guides/keelhaul-geyser-assassin · YouTube 춘삼 본인 가이드 · poe2db: `Keelhaul`, `Cradle_of_Blood`, `Geyser`, `Original_Sin`, `Withering_Disintegration`, `Cross_Slash` (2026-12-22 조회)
- **미확인**: Keelhaul 1.0 레벨 요건, Geyser 동시 상한(15 vs 40), 한국 시세.
- **기존 대조**: Jerry #4·#46(가스화살 자가기폭)과 달리 **플라스크 사용으로 공격 스킬을 트리거**하는 엔진. 톰 #8(메기노드 허리띠+지속 영액으로 영광 무한)과도 무관. 기존 55종+톰 #54에 Keelhaul·Geyser 사례 없음.

---

## 46. '혈액 부채(Corrupted Blood)'는 넣은 타격이 갚지 못한다 — 핀으로 묶고 따로 오는 영창(Eternal Screams)이 대신 갚게 한다 (Blood Mage)

**[Exsanguinate(5% Life 비용, 3대상·2연쇄 혈관: "Inflicts Corrupted Blood on Hit equal to 200% of Damage Dealt") + Corrupted Blood(규칙: "Losing Life due to taking damage removes an equal amount of Corrupted Blood to double the amount of Life lost", 최대 생명력 절반까지, **"Hits that inflict Corrupted Blood cannot also remove Corrupted Blood"** — 부여 타격은 회수 불가) + Bushwhack(부츠 33렙: "Physical Damage is Pinning") + Screamcatcher(지팡이 49렙: "Trigger Eternal Screams when you Pin a target", "Enemies Pinned by you are Pacified", "50% increased Pin Buildup", "Deal no Elemental Damage") + Eternal Screams(핀 대상에게 0.5초마다 물리 타격 — 핀 지속 동안) + Dominus' Grasp(Lineage: "Supported Skills Chain 100% more times" → Exsanguinate 2연쇄→4연쇄, 연쇄마다 20% more)] = [Exsanguinate로 blood 부채를 쓴 뒤 물리 핀으로 못을 박아, 별개 타격인 Eternal Screams가 0.5초마다 반복해서 부채를 '2배 생명력 상실'로 회수한다]**

- **원래 제약**: Corrupted Blood는 다음 생명력 상실을 2배로 만들지만, **그 부여 타격 자신은 회수할 수 없다**. Exsanguinate는 연쇄로 여러 적에게 부채를 남겨도 혼자선 갚을 수 없다. 게다가 부여 타격이 아닌 다른 타격은 계속 때려야 하는데 지속적으로 들어가는 스킬이 없다.
- **비틀기**: `Bushwhack`의 "물리 피해가 곧 Pin" 덕에 Exsanguinate의 모든 혈관이 핀을 쌓고, `Screamcatcher`가 **핀을 걸 때마다 Eternal Screams를 자동 발동**시켜 "Hits affected enemies every 0.5 seconds until the affected Pin expires" — **부여 타격이 아닌 별개의 Hit이므로 부채를 갚을 수 있다**. 핀이 오래 갈수록 영창이 더 많이 때리므로 핀 지속시간이 곧 캐시 횟수. `Dominus' Grasp`으로 Exsanguinate 연쇄를 2배(4연쇄·연쇄당 20% more)로 늘려 부채를 더 크게 써놓고, `Bone Shrapnel`을 Eternal Screams에 정인다. 영창에 쓰면 "Supported Skills cannot cause Pin buildup"이라 안 되니 반드시 Exsanguinate 쪽에 핀(물리)을 돌린다. 핀 걸린 적은 Pacified(공격 불가)까지.
- **poe2db 1.0 확인**: `Exsanguinate`(1.0.0C 링크; "Inflicts Corrupted Blood on Hit equal to 200% of Damage Dealt", 2연쇄·3대상), `Corrupted_Blood`(문서 전문: 부여 타격은 회수 불가, 회수 시 생명력 상실 2배), `Screamcatcher`(1.0.0 링크; "Trigger Eternal Screams when you Pin a target" 등), `Eternal_Screams`(0.5초·핀 만료까지, "Can Extract Impale"), `Bushwhack`("Physical Damage is Pinning"), `Dominus_Grasp`("Chain 100% more times") (2026-12-22 조회)
- **단점·함정**: 필수 유니크는 저렴(볼타 정리: 부츠·지팡이 둘 다 1일차 1카오스 수준). 그러나 **Exsanguinate에 Bone Shrapnel을 넣으면 핀 축적 불가로 루프가 죽는다**. 1.0에서 Bleed·Poison 보조 젬이 사라져 화염·번개 피해 비중은 포기(또 Screamcatcher가 "Deal no Elemental Damage"). Mind Over Matter로 피해를 마나로 받고, Exsanguinate 비용은 생명력 5%(Blood Barbs). Pohx의 1.0 방혈 빌드도 같은 축(Screamcatcher 필수 언급). 피격은 Blasphemy+Vulnerability·Crypt Keeper·Ravenous Swarm 방어구 파괴로 보조.
- **출처**: Langkatlegenda — Volta's Grimoire 정리(1.0, 2026-12-13, pobarchives) https://pobarchives.com/build/aKkMUTip · Pohx 1.0 Exsanguinate Blood Mage https://mobalytics.gg/ko/poe-2/profile/pohx/builds/1-0-pohx-exsanguinate-bloodmage · poe2db: `Exsanguinate`, `Corrupted_Blood`, `Screamcatcher`, `Eternal_Screams`, `Bushwhack`, `Dominus_Grasp` (2026-12-22 조회)
- **미확인**: Screamcatcher의 Eternal Screams가 실제로 0.5초마다 부채를 회수해 2배 상실을 발동하는지 인게임 실측, 한국 시세.
- **기존 대조**: F12(Exsanguinate 생명 비용 + Zenith II 마나 90% 상시)와 D19(방혈 블메 = 비명을 잡는 그물 + 잔류물 폭발 루프)은 다른 축이고, 여기는 **Corrupted Blood '부채' 규칙 + Pin + Screamcatcher 트리거**가 핵심. 톰 #46(혈액술+폭발성 변형)과도 무관. 기존 55종+톰 #54에 Screamcatcher·Eternal Screams·Corrupted Blood 사례 없음.

---

## 47. 스프린트를 안 해도 '달린 적' 판정은 착지로 대신 채우고, 점프만 반복하면 낙뢰 여진이 겹친다 — Thunderstep + Surefooted Sigil + Coward's Legacy (Master at Arms)

**[Thunderstep(1.0 리워크 부츠 28렙: "Grants Skill: Level 8 Thunderous Impact", "Skills which leap into the air Trigger Thunderous Impact when you land") + Thunderous Impact(2.2m 슬램: "dealing attack damage which isn't based on your equipped weapon"; "Causes (1—2) additional Aftershocks if you've Sprinted Recently"; "(32—70)% more Area of Effect if you've Sprinted Recently"; Shock Ground 8초; 스킬 레벨 21·31에서 여진 +1 브레이크포인트) + Surefooted Sigil(아뮬: "Skills which leap into the air grant Agility when you land" — 착지 시 Agility로 'Sprinted Recently' 판정을 채움) + Thunderous Leap(점프)+Buried Blade·Conduit of the Stormy Seas·Blades of the Blackguard + Coward's Legacy(풀피에서도 Low Life 판정) + Sunsplinter(+2 번개 스킬)] = [점프로 착지할 때마다 '달린 적' 판정이 켜진 Thunderous Impact가 터지고, 거기에 여진이 1~2개 더 붙어 스킬 레벨만 올리면 화면이 낙뢰로 덮인다]**

- **원래 제약**: Thunderous Impact는 **무기 공격력이 아니라 자기 기본 피해(스킬 레벨 비례)** 로 때리고, 강한 조건부(여진 +1~2, 범위 32~70% more)가 전부 "**최근에 달린 적(Sprinted Recently)**"에만 붙는다. 즉 달리면서 싸워야 하는데 달리면 점프를 못 한다.
- **비틀기**: `Thunderstep`이 "점프 스킬 착지 시 Thunderous Impact 발동"으로 1.0에 리워크되면서, 점프만 반복해도 슬램이 쏟아진다. 여기에 `Surefooted Sigil`이 **점프 착지 시 Agility를 부여**해 '달린 적' 판정을 대신 채워 — 실제 스프린트 없이도 Thunderous Impact의 여진 +1~2개·범위 more가 상시 켜진다. 무기 비례가 아니라 스킬 레벨 비례이므로 **+스킬 레벨을 몰아넣어** 21·31레벨 브레이크포인트(여진 +1)를 넘긴다: 19렙 젬 + Sunsplinter(+2 번개) + 장갑 +2 + 번개 마스터리 +1 + 오염된 Surefooted Sigil +1 등. `Thunderous Leap`이 Buried Blade를 남기고 `Blades of the Blackguard`·`Conduit of the Stormy Seas`가 번개 여진을 보태며, `Coward's Legacy`로 풀피에서도 Low Life 판정을 받아 딜·방어를 올린다.
- **poe2db 1.0 확인**: `Thunderstep`(1.0.0 리워크: "Grants Skill: Level 8 Thunderous Impact", "Skills which leap into the air Trigger Thunderous Impact when you land"), `Thunderous_Impact`(1.0.0 링크; "attack damage which isn't based on your equipped weapon", 여진 1—2, 32—70% more AoE, Shock Ground 8초), `Surefooted_Sigil`("Skills which leap into the air grant Agility when you land"), `Coward's_Legacy` (2026-12-22 조회)
- **단점·함정**: 제작자(Mordarim) 약점: **유니크 여러 개 필수**, 단일 대상은 세팅이 필요, **"화면을 아예 못 본다 — 바닥 효과가 최대의 적"**, Berserk 생명력 소모와 Coward's Legacy의 Despair 저주 관리 필요. 거래 선호. 1.0.0C 노트: Thunderstep 1.0 레벨 요건·수치는 poe2db 기준.
- **출처**: Mordarim, "Electric Feet, Super Speed - Thundersteps Headcrusher Duelist" Mobalytics(1.0, 2026-12-18) https://mobalytics.gg/poe-2/builds/mordarim-duelist-thundersteps · 9SKY Thunderous Impact Titan Guide(2026-12-19, 동일 부품의 Titan 변형) https://ninthskygames.com/en/poe2/guides · poe2db: `Thunderstep`, `Thunderous_Impact`, `Surefooted_Sigil`, `Coward's_Legacy` (2026-12-22 조회)
- **미확인**: Agility가 실제로 'Sprinted Recently' 플래그를 켜는지의 코드 판정(제작자 서술 기준), 한국 시세.
- **기존 대조**: Jerry #34(Volcanic Fissure 자가 여진 중첩)은 **스킬 자체의 여진 확률**을 쌓는 것이고, 여기는 **부츠가 점프 착지 시 발동하는 별도 스킬 + 착지로 스프린트 판정 위조** — 다른 부품. D17·D6(타이탄 곰드루/지면 분쇄)와도 무관. 기존 55종+톰 #54에 Thunderstep·Thunderous Impact 사례 없음.

---

## 48. 확정 치명타를 '방어구 500~750 파괴'로 환전하면, 완전 파괴된 적이 전부 '최대 생명력'으로 취급된다 — Hinekora's Sight + The Honoured Dead + Armour Explosion

**[Hinekora's Sight(아뮬: "Inevitable Attack Critical Hits" — 공격이 무조건 치명타) + The Honoured Dead(1.0 신규 Closed Helm: "Critical Hits Break (500—750) Armour"; "Targets you Fully Armour Break count as on Full Life"; 10% 이동속도) + Armour Explosion(방어구가 깨지면 폭발) + Earthquake/Sunder(1.0: Sunder가 완전 파괴된 적에게 Sundered Armour — "causing 25% additional increased Physical damage taken") + Caged Mammoth(폭발 시간 감소)] = [확정 치명타로 '치명타가 방어구 파괴'를 매 타격 발동시켜 방어구를 자동으로 부수고, 완전 파괴된 적은 '최대 생명력' 판정을 받아 풀피 조건부를 상시 켠다]**

- **원래 제약**: 1.0에서 패시브 트리의 방어구 파괴(원소) 노드가 대거 삭제됐고, 치명타 확률 노드도 사라졌다 — 방어구를 빠르게 완전 파괴하면서 동시에 치명타를 챙기는 게 어렵다. "대상이 최대 생명력일 때" 붙는 각종 조건부(예: 'On Full Life' 계열)는 보스전에서 거의 발동하지 않는다.
- **비틀기**: `Hinekora's Sight`의 "Inevitable Attack Critical Hits"로 **모든 공격이 치명타**가 되니, `The Honoured Dead`의 "Critical Hits Break (500—750) Armour"가 투자 없이 매 타격 발동한다 → 방어구가 눈 깜짝할 사이 완전 파괴되고, 같은 투구의 "**Targets you Fully Armour Break count as on Full Life**"가 **완전 파괴된 적을 '최대 생명력 상태'로 판정**해 풀피 조건부를 상시로 켠다. 부수된 방어구는 `Armour Explosion`(1.0: 공격 피해 40~145%·무기 비례)이 폭발로 바꾸고, `Sunder`는 완전 파괴된 적에게 Sundered Armour(추가 물리 피해 25% 증가)를 얹는다. Palsteron은 렙업 계획(45렙+)에 이 조합을 넣어 "둘이 함께면 Armour Explosion·방어구 파괴가 항상 발동, 방어구가 깨진 보스에게 Sunder 한 방"이라고 정리. Palsteron은 "치명타를 치팅하는" 부분과 'On Full Life' 활용처를 따로 장에 두고 소개(일부 미검증).
- **poe2db 1.0 확인**: `The_Honoured_Dead`(1.0.0 신규: "Critical Hits Break (500—750) Armour", "Targets you Fully Armour Break count as on Full Life"), `Hinekoras_Sight`("Inevitable Attack Critical Hits"), `Sunder`("Hitting an enemy with Fully Broken Armour applies Sundered Armour… 25% additional increased Physical damage taken"), `Armour_Explosion` (2026-12-22 조회)
- **단점·함정**: Palsteron 본인이 "완전히 테스트하진 않았다(미검증)"로 소개. 투구 출처는 세계 드롭(Orb of Chance로 Closed Helm; 고유 보스 없음). 방어구 파괴량 500~750은 고정이라 고레벨 방어구에는 반복 타격 필요. 1.0에서 원소 방어구 파괴 보조 젬이 삭제돼 대체 엔진이 이 조합이라는 점. Palsteron의 렙업 계획은 트윙(유니크 8개 선구매) 전제.
- **출처**: Palsteron, "The Most Underrated Unique Item in PoE2 Patch 1.0 — The Honoured Dead"(YouTube, 2026-12-14) https://www.youtube.com/watch?v=3svY1QnC1mw · PoE 2 1.0 Twink levelling Titan(45렙+ The Honoured Dead + Hinekora's Sight 장비) https://poebuilds.app/builds/earthquake-warrior-twink-levelling-palsteron/ · ExileWatch 요약 https://exile-watch.com/en · poe2db: `The_Honoured_Dead`, `Hinekoras_Sight`, `Sunder`, `Armour_Explosion` (2026-12-22 조회)
- **미확인**: 'On Full Life' 조건부를 실제로 어떤 스킬·패시브에 얹어 쓰는지의 세부(Palsteron 영상 소개 기준 — 인게임 미검증), 한국 시세.
- **기존 대조**: Tom #13(Hinekora's Sight + Elemental Expression, 원소 표현 100% 발동)은 **확정 치명타로 확률 발동을 100%로** 만드는 것이고, 여기는 **확정 치명타로 방어구 파괴·'풀피 판정'을 위조**하는 것 — 다른 결과. Jerry #34·#35(여진·샌드 디스크 방어구 파괴)와도 무관. 기존 55종+톰 #54에 The Honoured Dead 사례 없음.

---

## 49. 스킬을 누르면 투구가 나를 때리고, 그 공격이 분신을 만들며, 깨진 적을 때리면 어둠이 차오른다 — Scold's Bridle + Perfect Crime(Scapegoat) + Winter's Bite + Blade of Night (Infiltrator)

**[Scold's Bridle(투구: "Take (25—100)% of Mana Costs you pay for Skills as Physical Damage") + Perfect Crime(Infiltrator: 피격 시 Shade를 만드는 Persistent Trigger 스킬 Scapegoat 부여, 가까운 Shade가 피해 20% 대신 부담) + Winter's Bite(단검: "Hits with this Weapon Impale Frozen Enemies 5 times", "Treat Cold Damage as though it was Physical for determining Impale Magnitude", "Freezes targets with Opening Blows") + Blade of Night("Engulfed in Darkness" 부여 — 그 적을 임페일하면 Darkness 1 획득, 행동불능/동결 적에게 다중 적중) + Eclipse(100 Glory: 그동안 모든 공격이 Ambush 판정·Shades 만료 안 됨)] = [스킬을 쓸 때마다 자해 → Scapegoat 발동 → Shades 자동 생성; Winter's Bite로 얼려 5중 임페일 → Blade of Night이 다중 적중하며 Darkness·Glory를 채워 Eclipse를 거의 상시 유지]**

- **원래 제약**: Blade of Night는 스스로 Shade를 만들지 않아, Shades를 유지하려면 Shadow Assault·Shroud·Nightmare 같은 별도 버튼이 필요하고('2~3버튼' 피로감), Eclipse는 100 Glory가 필요하며 그 Glory는 Darkness 획득에서만 쌓인다.
- **비틀기**: `Scold's Bridle`이 **스킬을 쓸 때마다 마나 비용의 일부를 물리 자해**로 바꿔, `Perfect Crime`의 `Scapegoat`(피격 시 Shade 생성, 짧은 쿨)을 내가 버튼만 눌러도 계속 발동시켜 **Shades를 자동으로 유지**한다. Darkness·Glory는 `Winter's Bite`가 먼저 얼려(Opening Blows로 동결 보장) 5중 임페일을 박고, `Blade of Night`의 Engulfed in Darkness 적을 임페일 + 행동불능(동결 포함) 적 다중 적중으로 빠르게 쌓는다. Shroud 이동만으로도 Shades가 차고, 처치하면 Shroud 쿨이 리셋돼 지도 주파. 보스는 2세트의 `Shadow Assault`(최종 타격이 Shade를 만들고 다른 Shades 전원이 대상에게 순간이동해 대시 반복)를 Eclipse와 함께 연사. 제작자 KingPinUwU는 이 빌드로 1.0 리더보드 2위.
- **poe2db 1.0 확인**: `Scolds_Bridle`("Take (25—100)% of Mana Costs you pay for Skills as Physical Damage"), `Winters_Bite`("Hits with this Weapon Impale Frozen Enemies 5 times", "Freezes targets with Opening Blows"), `Eclipse`, `Blade_of_Night`/`Shadow_Assault`(Mobalytics 1.0 DB), Perfect Crime·Scapegoat(어센던시) (2026-12-22 조회 — Eclipse·Scapegoat 세부 문구는 가이드·DB 인용)
- **단점·함정**: 제작자 스스로 약점: 저예산에선 유리 대포, 보스전은 저예산에서 번거로움, "1.5버튼(0·1버튼 아님)", **Grand Expedition은 비추천**. Scold's Bridle 자해를 버티려 방어도가 좀 필요. Shroud 핫픽스(1.0.0c) 이후 쿨 리셋 조건 변화 주의(다른 스킬 킬은 여전히 리셋으로 가이드 12-20 갱신).
- **출처**: KingPinUwU, "[POE2 1.0] Infinite Eclipse, Blade of Night SpeedFarmer" Mobalytics(1.0, 2026-12-20 갱신) https://mobalytics.gg/poe-2/builds/infinite-eclipse-blade-of-night-speedfarmer · poe2db: `Scolds_Bridle`, `Winters_Bite` (2026-12-22 조회)
- **미확인**: Scapegoat 쿨·자해 빈도(가이드 서술 기준), 한국 시세.
- **기존 대조**: Jerry #23(Eclipse Glory 반환 메이스)·톰 #14(일식+어둠에 휩싸이기+자각몽 잔류물)과 같은 Eclipse를 쓰지만, 여기는 **Scold's Bridle 자해 → Scapegoat로 Shades 자동 공장 + Winter's Bite 5중 임페일·동결 → Blade of Night 다중 적중으로 Darkness 수급**이 비틀기 지점 — 다른 엔진. 톰 #40(겨울의 추위+최초 일격+차율라 전령)과도 무관. 기존 55종+톰 #54에 Scold's Bridle→Scapegoat 사례 없음.

---

## 50. 지면에 깔린 빛줄기를 밟으면 권능 충전이 저절로 차고, 그 충전을 떨어지는 천둥이 먹는다 — Powertread(Power Leylines) + Falling Thunder (Acolyte of Chayula)

**[Powertread(1.0.0 리워크 부츠 33렙: "Grants Skill: Level 9 Power Leylines", "+1 to Maximum Power Charges", "20% chance when you spawn a Remnant for it to be a Power Charge Remnant instead") + Power Leylines(지속 버프: 1.6m 반지름의 레이라인 — "Standing over the area for the full duration causes the energy to dissipate and grants you a Power Charge", 0.7초 서 있으면 소멸·6초 후 재등장) + Falling Thunder(권능 충전 소모: "50% more Damage per Power Charge Consumed", "Fires 3 Projectiles per Power Charge Consumed") + Into the Breach(잔류물 다수) + Perpetual Charge(충전 소모 시 확률로 안 사라짐)] = [지나가다 레이라인 위에 0.7초 서 있으면 권능 충전이 차고, 그 충전을 Falling Thunder가 전부 소모해 투사체를 쏟아낸다 — 권능 충전 수급이 '스탠딩 패시브'가 된다]**

- **원래 제약**: Falling Thunder는 권능 충전을 먹는 주력기인데, 권능 충전은 처치·치명타·특정 스킬로 수급해야 해서 보스에서는 비어 있다. 1.0에서 패시브 트리의 치명타 확률 노드가 사라져 '치명타로 충전 수급'이 더 어려워졌다.
- **비틀기**: 1.0 리워크 `Powertread`가 "Power Leylines"를 부여한다. 레이라인은 눈에 보이는 지면 영역이고, 그 위에 **0.7초 서 있으면 소멸하며 권능 충전 1**을 주고 6초 뒤 다시 생긴다. 즉 누르는 스킬 없이 걸어다니며 밟기만 하면 권능 충전이 무한 공급된다. 여기에 Powertread의 "Remnant 20%가 권능 충전 Remnant"가 Into the Breach·Remnants와 겹치고, `Perpetual Charge` 서포트가 소모 시 확률로 충전을 지켜주어 `Falling Thunder`(충전당 50% more·투사체 3개)를 반복 발사한다. TovaDough가 1.0 Day 1에 "Powertreads Falling Thunder Chayula — Passive Power charge generation"으로 소개.
- **poe2db 1.0 확인**: `Powertread`(1.0.0 리워크 문구 전문), `Power_Leylines`(1.0.0 링크; "Standing over the area for the full duration … grants you a Power Charge"; 0.7초@20·6초 재등장·1.6m), `Falling_Thunder`(“50% more Damage per Power Charge Consumed”, “3 Projectiles per Power Charge Consumed”), `Perpetual_Charge` (2026-12-22 조회)
- **단점·함정**: 레이라인 위에 0.7초를 서야 해서 보스전에서는 '밟고 → 넘어가 → 다시 밟기' 리듬이 필요하고, 레이라인 밀도·배치가 랜덤. Falling Thunder가 권능 충전을 전부 소모하는 스킬이라 Perpetual Charge·충전 최대치·재생이 핵심. 소개 글이 짧아(poebuilds.cc/poe2/build/kNUg8mmZhCk, TovaDough 12-12 영상) 세부 세팅은 creator 영상 확인 필요. 공개 캐릭터는 lv78·DPS 32k.
- **출처**: TovaDough, "Falling Thunder Acolyte of Chayula Build — PoE 2 1.0"(2026-12-12) https://www.poebuilds.cc/poe2/build/kNUg8mmZhCk · poe2db: `Powertread`, `Power_Leylines`, `Falling_Thunder`, `Perpetual_Charge` (2026-12-22 조회)
- **미확인**: 레이라인 밟기의 실제 체감 빈도(랜덤 배치), 한국 시세.
- **기존 대조**: Jerry #15(Stormweaver 무기세트 스왑 Infusion of Power → 권능 충전)과는 **지면 밟기로 충전을 만드는 Powertread** — 완전히 다른 수급원. 톰 #43(Culmination II + Ailith's Chimes → 권능 충전)과도 무관. 기존 55종+톰 #54에 Powertread 사례 없음.

---

## 51. 가장 큰 출혈 하나를 '결정'으로 복제해 쏟아붓는다 — Perforate + Haemocrystals + Sandblast 디스크 + Gladiator's Prowess (Master at Arms)

**[Perforate(1.0 신규: 3번 찌르고 드릴로 출혈 — 드릴 출혈이 훨씬 강함) + Haemocrystals(지원 젬: "Supported Skills Trigger Haemocrystals when they Hit a Bleeding target", "Fires 4 Projectiles", "Deals unscalable Physical Damage equal to 8% of the highest expected remaining Damage of Bleeding on target", 1.5초 후 2m 폭발; "+2 Projectiles if Bleeding on target is Aggravated"; **"Supported Skills cannot inflict Bleeding"**; 동시 최대 20개) + Sandblast 디스크(초당 ~6회 적중으로 결정을 보스 발치에 도배) + Gladiator's Prowess(격분 충전 소모 시 "Blood explosions on Hit, send out Sand Disks on use, and automatically enter Blood and Sand Stance" — 두 태세 동시) + Vaal Artefacts(10% Aggravate)] = [Perforate로 큰 출혈 하나를 써놓고, 출혈을 못 거는 대신 결정을 쏟아내는 스킬들(샌드 디스크·글래디에이터의 프라웃스)로 그 출혈의 8%를 수십 번 복제해 터뜨린다]**

- **원래 제약**: Haemocrystals는 강력한 대신 **지원받은 스킬이 직접 출혈을 걸 수 없다**. 그리고 한 대상의 '가장 큰 남은 출혈'에서만 8%를 뽑으므로, 출혈 자체가 커야 결정이 아프다.
- **비틀기**: 출혈을 못 거는 대신 **출혈을 못 거는 스킬에 Haemocrystals를 박아 두고, 출혈은 Perforate가 따로 걸게** 한다. `Perforate`는 드릴 타격으로 큰 출혈 하나를 만들고, `Sandblast`의 모래 원반은 0.15초마다(초당 ~6회) 적중해 **매 적중마다 결정 4개(격노화 시 6개)** 를 터뜨린다 — 개발자(P4wnyhof) 계산으로 보스 발치에 20~50개가 동시에 깔린다. 결정은 물리 피해라 Blood Loss를 쌓아 Herald of Blood 폭발과 Rending Dash로 이어지고, Vaal Artefacts의 10% 격노화가 원반 연타로 상시 유지되어 결정이 6개씩 나온다. `Gladiator's Prowess`는 격분 충전이 있으면 **Blood·Sand 태세를 동시에** 열어 가장 큰 출혈을 만들고, 원반까지 보낸다.
- **poe2db 1.0 확인**: `Haemocrystals`(Tier 2, 1.0 데이터: "Supported Skills cannot inflict Bleeding", "Trigger Haemocrystals on Hitting a Bleeding target", "4 Projectiles", "8% of the highest expected remaining Damage of Bleeding on target", "global maximum fragments limit 20", "+2 Projectiles if Bleeding on target is Aggravated"), `Gladiators_Prowess`(1.0.0 링크; "Consumes a Frenzy Charge if possible to cause Blood explosions on Hit, send out Sand Disks on use, and automatically enter Blood and Sand Stance"), `Perforate`, `Sandblast` (2026-12-22 조회)
- **단점·함정**: 제작자(P4wnyhof) 12-19 업데이트: 초반 계획에서 Haemorrhage를 빼고 Haemocrystals로 대체(결정이 출혈을 터뜨려줌). **3번째 무기 세트에서 Rending Dash가 약해지는 버그** — 서포트 하나를 뺐다 넣거나, 무기를 꼈다 빼야 함. 저예산(5디바인 미만)이되 근접·다버튼(레어/보스 6버튼) 피로감. 1.0에서 출혈·독 보조 젬이 트리에서 삭제되어 출혈 기본 magnitute(30%/s)·지속(8초)에 기대는 구조.
- **출처**: P4wnyhof, "1.0 Explosive Bleed Master At Arms Duelist" Mobalytics(1.0, 2026-12-19 갱신) https://mobalytics.gg/poe-2/builds/p4wnyhofs-explosive-bleed-master-at-arms-duelist · ARPG Central 정리(12-19) https://www.arpgcentral.com/p4wnyhof-path-of-exile-2-perforate-bleed-master-at-arms/ · poe2db: `Haemocrystals`, `Gladiators_Prowess` (2026-12-22 조회)
- **미확인**: Haemocrystals 결정이 현재 가이드대로 20~50개 동시 유지되는지(상한 20 제한과 충돌 소지), 한국 시세.
- **기존 대조**: 톰 #35·#18(출혈 왕복/혈액상실 은행)·#59(방어도→화염 점화)와 달리, 여기는 **출혈을 '결정 폭발의 원본'으로 복제**하는 Haemocrystals 엔진. 기존 55종+톰 #54에 Haemocrystals 사례 없음.

---

## 52. 1.0에서 스탬피드의 선딜이 70% 줄고 공속을 무시하게 되자, '달린 거리'가 곧 공격력이 됐다 — Stampede + Momentum + Embitter + Polcirkeln (Titan)

**[Stampede(1.0.0: 달려서 돌진한 뒤 착지 슬램 — "선딜 약 70% 단축, 공속 영향 삭제" → 이동속도가 공속) + Momentum(2m 달린 뒤 40% more) + Earthbreaker(35% Surpassing) + Aftershock II·여진 노드로 여진 확률 200%(초과분은 두 번째 여진 확률) + Embitter("Gain as extra" 화염 피해를 냉기로 전환) + Chernobog's Pillar(화염 추가) + Polcirkeln(냉기로 인한 처치 시 산산조각) + Herald of Ice] = [빠를수록 빨리 발사되는 Stampede가 매 착지마다 여진 두 번을 터뜨리고, Embitter로 냉기 전환된 충격이 Polcirkeln+Herald of Ice로 화면 전체를 얼려 깨뜨린다]**

- **원래 제약**: Stampede는 긴 선딜 때문에 답답했고, 공격 속도를 올려도 선딜이 줄지 않았다(Path of Exile 2의 "Added Attack Time" 규칙). 슬램은 여진 확률 100%가 상한이면 그만이었다.
- **비틀기**: 1.0.0에서 Stampede의 달리기 전 대기시간이 **약 70% 줄고 공속의 영향을 받지 않게** 바뀌었다 → 공속 대신 **이동속도**(신발 30~35%, 각종 이동속도)가 곧 공속이 되고, `Momentum` 서포트("2m 달린 뒤 40% more")가 상시로 켜진다(PoExile: "첫날 바꿀 단 하나의 변경"). 게다가 1.0에서 'Surpassing chance' 규칙으로 (확률이 100%를 넘으면 무조건 1회 여진 + 초과분은 2번째 여진 확률) 바뀌어, Earthbreaker 35% + Aftershock II + 노드로 **여진 확률 200% → 매 슬램 2회 여진**이 가능해졌다. `Embitter`로 Chernobog's Pillar 등의 화염 추가 피해를 냉기로 돌리면 `Polcirkeln`(냉기 처치 시 빙결 파괴) + `Herald of Ice`가 깨진다.
- **poe2db 1.0 확인**: Stampede(1.0.0 변경: 선딜 ~70% 감소·공속 무관), `Herald_of_Ice`, `Aftershock_II`, `Greatwolfs_Bane`(Polcirkeln 개명 여부 확인 필요), `Embitter` (2026-12-22 조회)
- **단점·함정**: **1.0에서 보스전이 확실히 약해졌다** — 1.0.0b에서 Forge Hammer 균열의 여진이 '여진 벌점 무시' 버그였음이 밝혀져 균열 데미지가 크게 깎였고(습격전 32~40렙 최대 2/5 하락), 트리에서 방어구 파괴 소스가 사라졌다. PoExile은 "1.0에서 금이 간(damaged) 것 중 하나, 신중 시작"으로 표기. 41~59렙 마나 부족, 맵에서 하나의 여진이 2-9% 약해짐(단 비중은 상승). 1.0.0에서 Forge Hammer 균열이 여러 균열 밑에 터지면 같은 대상을 여러 번 때릴 수 있게 됨.
- **출처**: Path of Evening, "Stampede Titan" PoExile(1.0) https://poexile.com/builds/stampede-titan/ · Conquest Capped "Stampede Titan Build (1.0)" https://conquestcapped.com/guides/path-of-exile-2/stampede-titan-build/ · poe2db: `Herald_of_Ice`, `Aftershock_II` (2026-12-22 조회)
- **미확인**: PoExile는 "not tested here yet" — 1.0 실전 (스탠드가 "약해진 상태").
- **기존 대조**: Jerry #34(Volcanic Fissure 자가 여진)·#47(Thunderstep 착지 낙뢰)과 달리, 여기는 **Stampede의 '이동속도=공속' + Momentum + 200% 여진**이 핵심. D6·D10·F10(지면 분쇄·지진 토템)과도 무관. 기존 55종+톰 #54에 Stampede 사례 없음.

---

## 53. 1.0 결투사 전직 노드가 마나 플라스크를 '1200 가드 버튼'으로 바꾼다 — Karui Artefacts + Uhtred's Chalice (Master at Arms)

**[Karui Artefacts(1.0.0 신규 Master at Arms 전직 소형 노드: "+200 to maximum Life", "Attacks gain added Physical damage equal to 15% of their Life Cost", "Using a Mana Flask grants Guard equal to 100% of Flask's recovery amount for 4 seconds") + Uhtred's Chalice(Transcendent Mana Flask: "Recovers (855—1140) Mana over 3.5 Second", "(200—300)% increased Amount Recovered", "70% reduced Recovery rate"; 단 "Lose 5% Life per second while you have no Runic Ward during Effect" — 룬 수호 필요) + Guard 규칙(단일 Guard만 유지, 생명·ES보다 먼저 피해를 흡수, 최대 200% 최대 생명)] = [마나 플라스크를 마시면 회복량 100%가 Guard가 되어, Uhtred's Chalice 한 모금으로 ~1200 크기의 4초 방어막이 뜬다]**

- **원래 제약**: Guard는 "피해를 먼저 받아내는 임시 보호막"이지만 주로 스킬·전직 노드(Encas in Jade 등)로만 뜨고, 마나 플라스크는 말 그대로 마나를 채우는 물건이다.
- **비틀기**: Master at Arms의 `Karui Artefacts`가 "**마나 플라스크 사용 시 회복량의 100%를 Guard로 4초**"로 마나 플라스크를 순수한 방어 쿨다운으로 만든다. 여기에 `Uhtred's Chalice`는 회복량 +200~300%(총 855~1140 마나)라 한 모금이 곧 ~1200 Guard. 같은 노드의 "공격이 생명력 비용의 15%를 추가 물리 피해로"는 생명력 비용 공격(Atalui's Bloodletting·Lifetap·Blood Price 등)과 묶여 딜도 올려준다. Ronarray의 Cyclone Master at Arms(1.0, Verified)는 이 노드를 'Karui Ward'로 찍고 Uhtred's Chalice를 써서 "1200 가드"를 얻는다(댓글 답변).
- **poe2db 1.0 확인**: Karui Artefacts(Master at Arms 전직 노드, 1.0.0 신규 — vaal.tools·Exile Nexus·pathofmuffins 전부 동일 문구), `Uhtreds_Chalice`(회복량 855~1140·+200~300% 회복·"Lose 5% Life per second while you have no Runic Ward" — 1.0 데이터), `Guard` 규칙(생명·ES보다 먼저 흡수·최대 200% 최대 생명·단일 버프) (2026-12-22 조회)
- **단점·함정**: Uhtred's Chalice는 **룬 수호(Runic Ward)가 없으면 지속 중 초당 5% 생명 상실** — 룬포지 장비(Ward)로 받쳐야 한다. 회복률 70% 감소라 '순간 회복'보다는 Guard 발동용. Guard는 **최대 200% 최대 생명** 상한, 겹쳐도 높은 쪽만 유지. 마나 플라스크 재사용 대기·충전 관리 필요. 전직 노드 한 칸을 쓰는 대가.
- **출처**: Ronarray, "[1.0] Cyclone / Charged Slash - Master At Arms Duelist" Mobalytics(1.0, 2026-12-20 갱신) https://mobalytics.gg/poe-2/builds/cyclone-duelist-build-leveling-starter · Karui Artefacts 데이터 https://vaal.tools/ascendancies/master_at_arms/ · Guard 규칙 https://vaal.tools/mechanics/guard/ · poe2db: `Uhtreds_Chalice` (2026-12-22 조회)
- **미확인**: 실제 Guard 수치(~1200)는 제작자/댓글 언급 기준(플라스크 롤·회복량 증가에 따라 다름), 한국 시세.
- **기존 대조**: Jerry #26(Sacred Flow·Magnum Opus·Oro's 자해의 Guard 활용)은 **Guard를 화염 자해 트리거로** 쓰는 구조이고, 여기는 **마나 플라스크가 Guard를 만들어주는 방어 엔진** — 다른 방향. 톰 #8(메기노드 허리띠 영광 무한)과도 무관. 기존 55종+톰 #64에 Karui Artefacts 사례 없음.
