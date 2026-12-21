# 톰 — PoE2 1.0 메커니즘 시너지 사례 (신규분)

> 2026-12-22 수집. PoE2 1.0 정발(1.0.0~1.0.0C) 이후 유튜브·레딧·공식 포럼에서 실제로 돌아가는 사례만, 기존 두 목록과 겹치지 않는 것만. 형식: **제목 + 출처 + `A + B → 비틀린 상승효과 C` 핵심 구조**. 이름은 `poe2db.tw/kr` 정식 한국어명(영문명 병기).

## 기존 목록과 겹쳐서 제외한 것 (foreign v2 20종 + 디시 20종 + 제리분)
- 외국: 독 변환(Acidic Concoction→Necrotic), Ice Shot 상태이상 환전, Stormblast+Mirage Archer, Herald of Ice+Armour Explosion 연쇄, Lightning Spear+Kitoko Electrocute, Greentusk 2자루 Parry 삭제, Herald of Chayula Decay+Frostfire, Shield Wall 분신+Shockwave Totem, Oro's Sacrifice 자해 Frenzy, Shockwave Totem+Font of Mana, Infernal Legion+Bogfelled swap, Exsanguinate+Zenith II, ED bypass+Eternal Life, Demon Form 무한 스택, Spark+Call of the Brotherhood+Shaper of Storms, 식물 Oracle Forced Outcome, Grim Pillars Spell Totem, Sylvans Effigy 동물원, Walking Calamity+부적 빈 슬롯, Hammer of the Gods 품질 100%
- 디시: 절망 차율라 두꺼비, 종자 선회공격, 인필 칼날선회(적출 청산), 나이트 방패벽, 마앳암 내장적출, 체급 타이탄 지면분쇄, 손오공 샤먼, 택티션 빙하창(초록 엄니), 차율라 육각형 빠구리, 지면 분쇄, 메테오 조각난 달, 무한 격분 빙하창, 차율라 전령 치명타, 차율라 아샷, 종자 힘 스태킹 나이트, 타이탄 곰드루, 타이탄 산산조각, 방혈 블메, 산산조각 마앳암

---

## 케이스

### 1. 시야 반경이 곧 점화 딜이 되는 '광휘' — 찬란한 슬픔 + 솔레라이의 광휘
- 출처: Mathilification, "The RF of PoE 2 Is Here..." (YouTube, 2026-12-18) https://www.youtube.com/watch?v=eonrIw60Se0 / 후속 엔드게임 영상 https://www.youtube.com/watch?v=aYxBDyHPX98
- **[찬란한 슬픔 (Radiant Grief, 레이스 두건)] → 부여 스킬 광휘(Radiance): 2.4m 내 적을 1127~1690 화염 점화 + "시야 반경 증가/감소를 점화 강도에도 적용"** + **[솔레라이의 광휘 (Solerai's Radiance, 판금 허리띠)] → 맹렬한 섬광(Blazing Glare): 피격 시 발동해 주변 실명 + 실명 적에게 유발한 점화 피해 80~100% 가속** + **[정제의 불길 (Scouring Flame) 보조]: 비용 25%를 룬 수호로 내는 대가로 점화 강도 50% 증폭 → 광휘는 비용이 없어 룬 수호를 아예 내지 않음** → 시야 반경(비전투 유틸)이 광휘의 범위와 점화 배율을 동시에 올리는 딜 스탯으로 전환되고, 실명이 점화 가속으로 환전되어 버튼 없이 걷기만 해도 화면이 녹는다.

### 2. 달리기만 하면 자해가 폭발 트리거가 되는 '메뚜기 떼' — 여왕의 행진 + 그림자 환상
- 출처: Dreamcore, "Gloomswarm Ritualist ft. Fellflight Winter's Bite Tech | PoE2 1.0" (YouTube, 2026-12-18) https://www.youtube.com/watch?v=Maza3tAMkhc
- **[여왕의 행진 (Queen's Procession, 리추얼리스트 엔드게임 전직 '왕에 대한 헌신' 부여)]**: 달리면 메뚜기 떼로 변해 3m 내 모든 대상을 0.3초마다 타격(쿨회복이 타격 빈도에 적용)하지만, 떼가 뭔가에 명중하면 플레이어가 6~39/9~59 물리 피해를 받음** + **[순흑체 (Gloomform, 밀랍재질 재킷)] → 부여 스킬 그림자 환상(Shadow Illusion): 구르기로 만든 음영이 파괴되면 폭발하지만, "달리는 동안 플레이어가 명중당해도 같은 폭발이 발동" — 이 문장은 음영 생성 쿨다운(4초)에 묶여 있지 않음** → 적을 때릴 때마다 생기는 자기 물리 피해가 '명중'으로 판정되어 350~1268% 공격 피해 3m 폭발을 쿨다운 없이 매 틱 터뜨린다. 자해가 곧 공격 버튼이 되고, 쿨회복이 떼 타격 빈도(=폭발 횟수)를 곱한다.
- **[밤비늘 (Nightscale, 파우아비늘 장갑)] → 부여 스킬 사이렌의 비늘(Siren's Scales): 초당 마나 17.1 흡수, 명중으로 받는 물리·냉기 피해 -61** → 자기 명중 물리 피해가 고정 감산으로 거의 상쇄되지만, 여왕의 행진이 주는 '자기 명중 강력 기절 축적 100% 증폭'은 그대로 남는다.

### 3. 모든 적을 '최초 일격' 상태로 고정하는 가시 리추얼리스트 — 칭송받는 망자
> (제리 #1과 같은 Shayd 빌드 — 상세 엔진·발동률 100% 트릭은 `jerry-mechanism-cases.md` #1 참고. 여기서는 '칭송받는 망자 → 최초 일격 상시화' 부분만.)
- 출처: Shayd, "This NEW Unique is CRAZY for THORNS! - Thorns Ritualist League Starter Build Update #1 - PoE2 1.0" (YouTube, 2026-12-13) https://www.youtube.com/watch?v=6qKd1j3lM3Y
- **[칭송받는 망자 (The Honoured Dead, 폐쇄형 헬름)]: 치명타 명중 시 방어구 (500~750) 파괴 + "플레이어가 방어구를 완전히 파괴하는 적을 최대 생명력 상태로 간주"** + **[귀한 고통 (Prized Pain, 철제 반지) ×3]: 근접 공격 명중 시 15~25% 확률로 가시 피해** + **[창 다중 타격 + 치명타 확률 ~50%, 방어구 파괴 120% 증가]** → 창은 방어구 파괴가 약하지만 치명타 한 방의 고정 방어구 파괴가 그 약점을 덮어 모든 적을 '완전 방어구 파괴 = 최대 생명력' 상태로 고정. 1.0에서 만피 조건부가 재편된 **최초 일격(Opening Blows: 고유 95%·희귀 90%·일반 65% 기준)** 을 상시 성립시켜, 최초 일격 한정 치명타 피해 노드(선제 공격 +45%)와 **약점 찾기(Find Weakness: 최대 생명력 적 명중 시 치명타 약화 5중첩)** 보조를 가시 타격에도 묶는다 — 조건부 최대치가 상시 켜지는 구조.

### 4. 가스 화살을 소용돌이가 복제하게 만드는 인필트레이터 — 희망의 불길 + 광분의 탄생
- 출처: Fubgun, "Why I Swapped to Gas Arrow Infiltrator, Full 1.0 Build Guide" (YouTube, 2026-12-14) https://www.youtube.com/watch?v=hn118Bfq03c
- **[희망의 불길 (The Flame of Hope, 부족 활)] → 부여 스킬 맹렬한 소용돌이(Blazing Vortex): 3~7개의 투사체를 소용돌이로 빨아들여 고리 모양으로 복사 방출 + 복사 투사체는 다른 소용돌이로도 다시 복제됨** + **[인필트레이터 '흔적 없는 움직임(Leave No Trace)': 비-유지형 범위 화염 스킬이 기폭 장치, 기폭 장치로 기폭된 스킬 피해 20% 증폭 + 비-인스턴스 스킬 쿨다운 +1·쿨회복 45%]** + **[광분의 탄생 (Birth of Fury, 돌 각반) → 불길보행자: 가스 화살을 스킬 버튼 없이 자동 기폭]** → 가스 화살을 소용돌이에 쏟아 넣으면 1발이 3~7발로 늘고 그 전부가 광역 기폭으로 이어지는 'Fireball을 7갈래로 쪼개는' 구조. 단, 1.0.0C에서 "돌아오는 투사체는 복제 불가"가 패치되어 Drillneck(치명적 송곳) 회귀 루프는 봉인됐다.

### 5. 근접 회전이 화염 주문 발동기가 되는 '명중 시 화염 주문' — 회오리바람 + 칼날 도관
- 출처: Blazeworks TV, "This Cyclone League Starter Looks INSANE | Smith of Kitava (PoE 2 1.0)" (YouTube, 2026-12-10) https://www.youtube.com/watch?v=Lcu1vuKrutE
- **[회오리바람 (Cyclone, 검 등급 7)]: 초당 330% 공격 속도로 회전, 모래 태세로 쓰면 모래 원반을 0.15초마다 날리고 "원소 지대와 겹치면 그 원소를 띠어" 감전 지대의 감전 디버프를 명중마다 묻힘** + **[대장장이의 키타바 '화덕의 열기(Heat of the Forge)' → 명중 시 화염 주문(Fire Spell on Hit): 근접 명중으로 에너지를 모아 가득 차면 장착 화염 주문을 자동 발동, 1.0에서 장착 스킬 피해 20~400% 증가·비용 0]** + **[내부에 폭발(Detonate Dead) + 살아있는 폭탄(Living Bomb) 장착]** → 회전의 잦은 다중 타격이 에너지를 순식간에 채워, 근접 빌드가 자기 무기로 시체 폭발을 자동 시전하는 구조. 칼날 도관(Blade Conduit)이 남기는 3m 감전 지대를 회오리바람이 흡수해 번개 피해 50%를 얹는 것도 같은 원리(지대를 밟는 게 아니라 회전이 빨아들임).

### 6. 종자(Summon Squire)에게 내 스탯을 이식하는 3단 전환 — 거룩한 국왕 + 아이언그립/왕의 눈
- 출처: Ruetoo, "Whirling Assault Squire - PoE 2 Duelist Build Guide" (Mobalytics, 2026-12-21 업데이트) https://mobalytics.gg/poe-2/profile/ruetoo/builds/1-0-squirechair-autobomber
- **[종자 소환 (Summon Squire, 1.0 신규 메타 젬): 장착한 능력치 요구 젬 1개당 종자의 각 능력치 +25(단일 능력치 젬은 2배), 지난 8초 내 사용한 각기 다른 스킬 1개당 주는 피해 20% 증폭, 최대 생명력 증가가 강인함으로 치환]** + **[전직 패시브 Sturdy Ally: 플레이어의 힘을 종자에게 이전 + 아이언그립(Irongrasp) '의지의 힘': 힘 2당 주문 피해 1 + 종자가 착용한 왕의 눈(Crown of Eyes): 주문 피해 증가를 공격 피해로 전환]** → 내 힘이 '종자의 힘 → 주문 피해 → 종자의 공격 피해'로 3단 변환되어, 위치/바텀에 흩어진 소환수 노드를 버리고 힘 스태킹만으로 종자 딜이 완성된다. **[거룩한 국왕 (The Hallowed Monarch) → 신성 화염의 연결(Holyflame Link): 연결 대상 공격에 내 최대 생명력의 2% 추가 화염 피해]** 로 내 생명력까지 종자의 플랫 딜이 되어, 본체는 링크만 걸고 선회 공격(Whirling Assault)+폭풍의 종(Tempest Bell)을 쥔 종자가 화면을 지운다.

### 7. 서리 방벽을 '동결 소모'로 통째로 산산조각 — 얼음 폭발 + 돌발 (빙결 크로노맨서)
- 출처: Phalanx, "Shroud Nova Chronomancer: Day 2 Build Update | Path of Exile 2" (YouTube) https://www.youtube.com/watch?v=4gzJ0pe0lqI / 리그 스타터판 https://www.youtube.com/watch?v=evKWTr7Ky9o
- **[얼음 폭발 (Ice Nova, 등급 1): 냉기 주입을 소모해 얼음 지대를 남기고 동결 축적 100~157% 증폭]** + **[돌발 (Snap, 등급 3): 동결·감전·점화 적의 원소 에너지를 소모해 원소파 — 고유 적은 동결 1회당 최대 3번까지 소모 가능]** + **[서리 방벽 (Frost Wall): 1.0에서 사용 1회·쿨 3초로 너프, 결정이 "산산이 조각나면" 피해·범위 증폭, 2m 폭발]** → 보스 발밑에 서리 방벽을 깔고 돌발을 쏘면 벽 세그먼트 전체가 한 번의 동결 소모로 깨져 폭발이 겹치는 샷건(커뮤니티 검증 보스 체력 80~90%). 1.0.0c에서 주입 잔류물 원거리 수집이 너프돼 지대 밟고 모으는 동선이 길어졌다.

### 8. 생명력 플라스크를 꺼지지 않게 묶어 '초당 영광 10'을 뽑는 패스파인더 — 메기노드의 허리띠
- 출처: Skadoosh, "My Builds in Patch 1.0 - Path of Exile 2" (YouTube, 2026-12-10) https://www.youtube.com/watch?v=jkoebGSPbys / Palsteron, "Absolute Madness | PoE2 Uniques BUFFED for Patch 1.0" https://www.youtube.com/watch?v=aF2UHkJyMnc
- **[메기노드의 허리띠 (Meginord's Girdle, 생가죽 허리띠, 1.0 리워크): 최근 4초 이내 생명력 플라스크를 사용한 경우 '영광이 필요한 스킬'이 1초마다 영광 10 생성 + 힘이 200 이상이면 아무 생명력 플라스크 효과가 종료될 때 격노 (5~30) 획득]** + **[패스파인더 '지속되는 영액 (Enduring Elixirs)': 점유되지 않은 생명력이 찼을 때 생명력 플라스크 효과가 제거되지 않음]** → 힐이 풀로 차도 플라스크가 꺼지지 않아 '최근 4초 내 사용' 조건이 영구히 켜진다. 영광 수급이 초당 10으로 게임 내 최상위가 되어 영광 스킬(신들의 망치 등)을 일반 주문처럼 난사한다. Palsteron은 생명력 플라스크를 '사용할 수 없지만 항상 켜져 있는' 갑옷과도 같은 조합이 가능하다고 짚었다.

### 9. '현재 마나'와 '최대 마나'를 동시에 먹는 이중 마나 스택 — 화염술의 맹약 + 대마법사
- 출처: Onemanaleft, "Infernalist Arc-Mage" (Mobalytics, 2026-12-14 업데이트) https://mobalytics.gg/poe-2/profile/onemanaleft/builds/infernalist-arc-mage / Swedge, "[1.0] Mana Flare Infernalist, the Budget Mana Stacker" (YouTube, 2026-12-13) https://www.youtube.com/watch?v=q_q-aNZdJTo
- **[화염술의 맹약 (Pyromantic Pact, 인퍼널리스트 1.0 리워크): 비-집중 유지 주문이 '현재 마나' 100당 피해의 4%를 추가 화염 피해로 받고, 대신 '최대 마나'의 6.1~8%를 추가 소모 — 높은 마나 상태면 둘 다 2배]** + **[대마법사 (Archmage, 등급 14·정신력 100): 비-집중 유지 주문이 '최대 마나' 100당 피해의 4%를 추가 번개 피해로 받고 최대 마나의 6.1~6.7% 추가 소모]** + **[최대 마나·마나 회복 스태킹 + 명상(Clarity)·마나 잔류물로 항상 '높은 마나 상태(90%+)' 유지]** → 같은 주문이 현재 마나로는 화염을, 최대 마나로는 번개를 받는 이중 스택이 되어 현재 마나로는 제곱·최대 마나로는 세제곱 스케일링(Swedge). 핵심은 추가 소모 두 겹을 감당하면서 90% 이상 마나를 유지하는 회복 세팅이다.

### 10. '얼음 지대' 자체를 터뜨리는 원격 파열 — 나비라의 파열 + 스펙터/얼음 폭발
- 출처: Spud the King, "EASY Varashta Minion League Starter [1.0] Infinite ICE FRACTURING" (Mobalytics, 2026-12-10) https://mobalytics.gg/poe-2/builds/spud-the-king-varashta-minion-league-starter / YouTube https://www.youtube.com/watch?v=z2b-nSszCC4
- **[나비라의 파열 (Navira's Fracturing, 바라시타 제자 나비라 명령): 6m 내 '적이 서 있는 모든 얼음 지대'를 파열 — 냉각 200%·동결 축적 200% 증폭, 쿨 5초]** + **[얼음 폭발 (Ice Nova): 냉기 주입 소모 시 발밑에 얼음 지대를 남김]** + **[퀼 크랩(Quill Crab) Bind Spectre + 서리 구체·서리 폭탄: 얼어붙은 지대를 깔아 주는 공급원]** → 얼린 적 한 마리가 아니라 '지대'가 명령의 대상이라, 지대를 깔고 → 나비라가 원격에서 파열 → 다시 깔고의 무한 순환이 된다. 냉기 주입(잔류물)이 연료이며, 1.0.0c에서 주입 잔류물 원거리 수집·영구 정지가 너프됐다.

### 11. 제한 1개 폭풍을 3개로 — 배가되는 돌풍 + 주문투척 결투용 마법봉 + 야생쇄도 진언
- 출처: WesDesu, "PoE2 1.0: Firestorm Stormweaver Sorceress Day 2 Update" (YouTube, 2026-12-13) https://www.youtube.com/watch?v=c1EoSkFsIQ8 (PoB https://www.poebuilds.cc/poe2/build/c1EoSkFsIQ8)
- **[화염 폭풍 (Firestorm): 1.0에서 '화염 폭풍 1개로 제한', 원소 주입을 소모해 화염 주입 시 피해 100%·타격 빈도 100% 증가·폭풍 반경 +1.5m]** + **[스톰위버 '배가되는 돌풍 (Multiplying Squalls)': 원소 스킬 제한 +2]** + **[결투용 마법봉의 주문투척 (Spellslinger): 다른 주문 시전으로 모은 에너지로 장착된 화염 폭풍을 대신 발동(에너지가 충분하면 여러 번)]** → 1개 제한인 폭풍이 3개까지 동시에 깔리고, 폭풍이 내리는 동안 시전한 주문이 다음 폭풍의 에너지를 모으는 순환. 키스톤 **야생쇄도 진언 (Wildsurge Incantation): 폭풍·식물 주문 피해 50% 증폭·비용 50% 감폭·지속시간 75% 감폭**으로 '짧게, 싸게, 세게' 쪽으로 정체성을 뒤집는다.

### 12. 카오스 피해로 동결을 쌓아 덫으로 터뜨리는 차율라 함정술사 — 무의 덫 + 뇌진탕 덫
> (제리 #7과 같은 Jungroan 빌드 — 상세 구조는 `jerry-mechanism-cases.md` #7 참고. 여기서는 잔류물·스크랩 수급과 위축 전환 부분만.)
- 출처: Jungroan, "PoE 2 [1.0] Chaos Trapper Chayula League Starter" (Mobalytics, 2026-12-13 업데이트) https://mobalytics.gg/poe-2/builds/chaos-trapper-chayula-league-starter / YouTube https://www.youtube.com/watch?v=SPv5GkfT8Oc
- **[애컬라이트 오브 차율라 '깨어나는 꿈(Waking Dream)' + '자각몽(Lucid Dreaming, 보라 불꽃 선택): 잔류물 효과 50% 증가·50% 더 먼 곳에서 획득, 잔류물을 전부 카오스 불꽃으로] + [1.0 전직 노드: 카오스 피해가 동결 축적에 기여]** → 원래 냉기·번개만 걸던 동결을 카오스 명중인 **무의 덫 (Null Trap, 등급 11: 물리 100%→카오스 전환, 명중 시 '어둠의 장악' 발동)** 이 쌓게 되어, 지도에선 원버튼 동결 클리어, 보스에선 동결을 소모하는 **뇌진탕 덫 (Concussive Trap: 동결 적 명중 시 얼음장 산산조각 폭발)** 으로 마무리하는 2버튼 구조. 함정 쿨다운은 **고철 수집가 (Scrap Collector): 덫·수탄 폭발 시 고철 부품 → 4개로 다음 덫 추가 사용 횟수**와 그림자(Shroud) 쿨 초기화로 메우고, 키스톤 **위축시키는 분해 (Withering Disintegration): 위축이 받는 카오스 '명중' 피해도 증가(대신 DoT 0)** 로 위축을 명중 딜로 환전한다.

### 13. '근접 치명타 시 발동' 확률을 목걸이 하나로 100%로 고정 — 원소 표현 + 히네코라의 통찰력 (인보커)
- 출처: Palsteron, "10 New PoE2 Build Ideas for Patch 1.0" (YouTube, 12:06 구간) https://www.youtube.com/watch?v=hEI-yFzo_ng
- **[원소 표현 (Elemental Expression, 인보커): 0.25초 쿨, '근접 치명타 명중 시' 화염 폭발(95~296%)·얼음 파도(75~234%, 3투사체 관통)·번개 중 하나를 발동하는 공격 스킬 — 1.0에서 주문→공격으로 바뀌어 무기·공격 스탯으로 스케일]** + **[히네코라의 통찰력 (Hinekora's Sight, 별의 목걸이, 1.0 리워크): "필연적인 공격 치명타 명중" — 치명타 확률을 100%로 고정하는 대신 치명타 피해 보너스가 크게 깎임]** → 1.0에서 트리 치명타 확률이 거의 삭제된 상황에서, '치명타 확률을 올리는' 대신 '치명타 피해를 포기하고 발동률만 100%로 사는' 선택. 확률형 발동 엔진이 확정 발동으로 바뀌고, 4초에 4번(쿨 0.25초)씩 평균 260% 배율의 추가 공격이 공짜로 터진다. 같은 확정 치명타로 **드레드피스트(Dreadfist: 치명타 명중 시 임페일 부여, 치명타는 임페일을 추출하지 않음)** 를 쥐어주면 임페일 공급도 확정된다.

### 14. '일식'의 어둠 고갈을 잔류물로 되돌려 상시 은신 판정 유지 — 일식 + 어둠에 휩싸기 (차율라 단검 수도사)
- 출처: MisoxShiru, "HANDS DOWN My 1.0 League Starter - Perma Eclipse Shade Daggers | PoE 2" (YouTube, 2026-12-10) https://www.youtube.com/watch?v=FBdWcBhunqE / 데이1 후속 https://www.youtube.com/watch?v=oTZWJe-7uKQ / Mobalytics(2026-12-20 갱신) https://mobalytics.gg/poe-2/builds/perma-eclipse-shades-acolyte-of-chayula-league-starter
- **[일식 (Eclipse, 등급 13): 영광 100으로 발동, 지속 중 '모든 공격이 은신 상태로 판정' + 음영 지속시간 정지, 대신 어둠이 3초 후 초당 7.3씩 1초마다 100% 증가하며 고갈 — 활성화 중 획득하는 어둠은 80% 감폭]** + **[어둠에 휩싸기 (Engulf in Darkness): 밤의 칼날 등으로 디버프를 걸면 대상이 '죽거나 이동 불가 상태'가 될 때 폭발하고, 수집 시 어둠 3을 주는 잔류물을 남김]** + **[차율라 '자각몽(Lucid Dreaming)/선택의 힘': 잔류물 효과 50% 증가·50% 더 먼 곳에서 획득 + 카오스 피해의 동결 축적 선택(동결 = 이동 불가)]** → 때리기만 해도 동결된 적이 터지며 어둠 잔류물이 쏟아져, 80% 감폭을 잔류물 효과로 뚫고 어둠 탱크를 다시 채워 일식의 시한을 늘린다. 1.0 런칭 직후 핫픽스들로 어둠 수급(일식·어둠에 휩싸기·그림 같은 거래)이 너프돼 캠페인 상시 유지는 막혔지만, 맵핑에선 여전히 일식 가동률이 높다.

### 15. 점화를 '기름 지면'에 옮겨 붙여 번지게 하는 구조 — 기름 유탄 + 소이 사격 (젬링 리저네어, 추가: 약한 점화 차단)
- 출처: Redviles, "Oil Grenade Ignite Gemling Build Guide - PoE2 1.0" (YouTube, 2026-12-17) / 피해 개선편 https://www.youtube.com/watch?v=sAtE28mheuk (2026-12-20) / Mobalytics https://mobalytics.gg/poe-2/profile/redviles-imzuh6/builds/1-0-ignite-grenade-gemling-5d-1000-d
- **[기름 유탄 (Oil Grenade, 등급 9): 적과 지면에 6초 기름을 뿌림 — 기름=이동 -40%·노출로 총 원소 저항 -30% + "기폭 스킬 또는 점화 지대로 점화 가능"]** + **[소이 사격 (Incendiary Shot): 조각이 합쳐지는 화염 볼트 점화 — 1.0에서 점화 피해 200% 더 빠르게·조각 수만큼 점화 지속 +30%]** + **[도깨비불(Wildfire) 확산]** → 기름 자체는 배율이 낮은 소이 사격 대신 **기름 유탄(배율 약 700% vs 소이 52%)을 키워** 그 위의 점화가 기름을 타고 무리 전체로 번지게 한다. 핵심 비틀기: 불붙은 기름의 피해는 '가장 최근 점화'로 재계산돼 약한 점화가 덮어쓰므로, 곁다리 스킬에 **원소 집중 (Elemental Focus: 원소 상태이상 불가)** 을 박아 점화를 막고, 패시브 **결정화된 면역 (점화 면역)** 으로 내 점화가 기름으로 넘어가는 것까지 차단 — '상태이상 면역'이 딜을 지키는 방어 노드가 된다. **구원 (Redemption, 고유 쇠뇌): 유탄 사용마다 폭발적인 리듬 → 10중첩 시 10초간 유탄이 재사용 횟수를 안 쓰고 투사체 +1·즉시 폭발.**

### 16. 냉기 주문이 '점화'를 걸어 자동 혜성을 돌리는 순환 — 푸른불길 팔보호구 + 원소 상태 이상 시 시전
- 출처: PaintMasterPoE, "[1.0] CoA Comet Chronomancer" (Mobalytics) https://mobalytics.gg/poe-2/builds/cold-cast-on-crit-archmage-paintmaster / Game8 Cold Chronomancer 1.0 (2026-12-19 갱신) https://game8.co/games/Path-of-Exile-2/archives/494322 / conquestcapped "Cold Comet Chronomancer (1.0)" https://conquestcapped.com/guides/path-of-exile-2/cold-comet-chronomancer-build/
- **[푸른불길 팔보호구 (Blueflame Bracers): 화염 피해 100%→냉기 전환 + "명중의 냉기 피해가 인화성 및 점화 강도에도 반영"] → 냉기 주문이 점화를 걸게 됨** + **[서리불꽃 (Frostflame): 점화한 적에게 '폭발성 얼음'이 0.5초마다 명중 — 점화가 준 상태이상 한계치 1%당 동결 축적 초당 5% 증폭(점화 만료까지 재점화 불가)]** + **[원소 상태 이상 시 시전 (Cast on Elemental Ailment, 등급 14): 동결 적은 위세당 에너지 10, 점화·감전은 1 → 가득 차면 장착된 혜성(Comet) 자동 발동, 화염 주입 소모 시 피해 약 2배]** → 원래 냉기 빌드는 점화 에너지·화염 주입을 못 얻었는데, "냉기 명중이 점화에 기여" 한 줄로 냉기 빌드가 스스로 점화(에너지·화염 주입)와 동결(에너지 10배, 서리불꽃 가속)을 동시에 공급하는 자가 순환이 된다. 1.0에서 혜성 시전 시간이 2.4초로 정리돼 필요 에너지가 300→240으로 줄어 발동이 더 잦아졌다.

### 17. '강력 기절'을 원반 발사 버튼으로 바꾼다 — 사구의 모래 + 모래 휩쓸기 (마스터 앳 암즈)
- 출처: Plunder, "Plunder's SSF Sand Disk Duelist" (Mobalytics, 2026-12-18 갱신) https://mobalytics.gg/poe-2/builds/plunders-ssf-sand-disk-duelist / Medieval Marty, "1.0: Sand Master Duelist" https://mobalytics.gg/poe-2/builds/medieval-marty-duelist-sand-master / YouTube https://www.youtube.com/watch?v=wujOw4hFTOU
- **[사구의 모래 (Sand of the Dunes, 마스터 앳 암즈 전직): '적을 강력 기절시킬 때마다' 모래 원반 발동 — 0.15초마다 적중, 1.4초 지속, 지속시간에 걸쳐 범위 최대 150% 확장(원반은 기절 불가)]** + **[모래 휩쓸기 (Sand Scour): 실명 + 기절 준비 완료된 적 강력 기절, 격분 충전 1개를 소모해 원반 추가 발사, 누르고 있으면 모래 태세]** + **[폭주(Blood Rage)로 격노→격분 충전 / 천공(Perforate)을 모래 태세에서 쓰면 첫 명중마다 모래 원반]** → 세 경로(강력 기절·격분 충전 소모·천공 태세)에서 원반이 쏟아지고, 원반의 다단 타격이 다시 기절을 쌓아 다음 원반을 부른다. 원반은 '원반 피해' 전용 보조(침식하는 모래 등)로 스케일되고, 1.0.0c에서 원반 보조 젬 지원 버그가 고쳐졌다.

### 18. 출혈로 '저장'하고 질주로 '인출'하는 은행 구조 — 천공 + 찢는 질주 (마스터 앳 암즈)
- 출처: P4wnyhof, "Forget Cyclone, Perforate Is OP: Bleed Duelist Act 1 to 6" (YouTube, 2026-12-12) https://www.youtube.com/watch?v=2KAF4Pg7MzI / Volta's Grimoire https://pobarchives.com/build/AezNRy3X / POE2Fix https://www.poe2fix.com/2026/12/poe-2-perforate-bleed-duelist-leveling.html
- **[천공 (Perforate, 등급 5): 전방 3연격, 최후 타격이 드릴로 전방을 파며 빠른 추가 명중 + 출혈 — 준비 태세에서 쓰면 즉시 최후 타격, 핏빛 태세면 첫 명중이 '피 폭발'** + **[혈액상실(Blood Loss): 출혈이 쌓인 만큼 적 체력바에 검게 남는 물리 지속피해 — 그 자체로는 아무 일도 안 함]** + **[찢는 질주 (Rending Dash, 등급 5): 적의 '혈액상실을 소모'해 그 비율만큼 추가 생명력 상실 + 처치 시 격분 충전(고유 3)·마무리 타격]** + **[Blood of the Arena: 물리 피해 20%가 혈액상실 유발, 소비·처치 시 생명력 흡수]** → 출혈을 '쌓는 스킬(천공)'과 '인출하는 스킬(찢는 질주)'을 분리한 구조라, 천공으로 저장 → 질주로 인출 → 격분 충전으로 핏빛 태세 진입 → 천공 최후 타격(피 폭발)의 순환. 여기에 **크레센도 I(최후 타격 2회) + 조상 크레센도(최후 타격 조상 강화 → 조상 영령 2개가 에코) + 에코잉 스트라이크(격분 충전 소모 → 잔상)** 가 드릴 히트 수 자체를 불린다.

### 19. 마나 플라스크 충전을 '카오스 지속 피해 배율'로 환전하는 루프 — 끔찍한 성찬식 + 피의 요람 (ED/전염)
- 출처: OldRaven1909, "New way to scale the ED/Contagion using two new unique items - Gemling" (2026-12-20) https://www.youtube.com/watch?v=ADcZCy3oCog / PoB https://pobarchives.com/build/9FcCcYWN
- **[끔찍한 성찬식 (Vile Communion, 청금석 목걸이, 1.0 신규): 주문 시전 시 남은 충전이 최대치의 50%를 넘는 마나 플라스크를 50%로 맞추고, 그렇게 제거된 충전 1개당 그 주문의 카오스 지속 피해 2% 증폭 + 8초마다 권능 충전을 모두 소모해 충전 20 획득]** + **[피의 요람 (Cradle of Blood, 빈혈 플라스크, 1.0 신규): 마나 회복 불가 대신 "스킬 사용 시 그 스킬의 초기 비용 중 최대 생명력 1%당 충전 (2~5) 획득", 최대 충전 +200~400%]** → 지속 피해 주문(에센스 드레인·전염)의 비용을 마나가 아니라 생명력 쪽으로 몰아주면, 시전할 때마다 플라스크 충전이 대량으로 다시 차 250 충전 상태를 유지한다. 시전 1회에 초과분 125충전이 매번 제거되어 **주문마다 카오스 지속 피해 +250%** — 플라스크가 소모품이 아니라 '시전마다 다시 벌리는 곱연산 배율 자원'이 된다. (PoB 기준 ED DPS 약 2.8~2.9M, 저자 표현 "완벽한 피의 요람 롤이면 250% more".)

### 20. 주문 전용 '대마법사'를 활 공격에 이식한 마나 스태킹 활 — 마력 깃든 활시위 + 의회의 정신
- 출처: Gosu, "[1.0] Gemling Mana Stacking bow" (YouTube, 2026-12-16) https://pobarchives.com/build/HFmhwDFf / EXILEFILTER 정리 https://exilebuilds.com/builds/mana-stacking-bow-gemling-poe2-gosu-mana-stacking-bow-gemling/
- **[마력 깃든 활시위 (The Thaumic Draw, 기민한 화살통, 1.0 신규): '대마법사'와 '마나 폭풍' 부여 + "대마법사가 부여하는 혜택이 공격에도 적용" + 마나 흡수가 물리·번개 피해 기반으로 회복]** + **[의회의 정신 (Mind of the Council, 죽음 가면): 공격이 최대 마나의 6%를 추가 소모하고, 공격이 최대 마나의 6~9%와 동일한 추가 최대 번개 피해를 보유]** + **[최대 마나 스태킹(4천+ 마나) + 젬링]** → 원래 '비-집중 유지 주문' 전용인 대마법사(최대 마나 100당 피해의 4% 추가 번개, 최대 마나 6.1~6.7% 추가 소모)가 활 공격에 그대로 붙어, 공격이 최대 마나를 두 배로 먹고 그 배율만큼 번개 피해를 싣는다. 추가 소모는 번개 마나 흡수로 회수해 마나를 '전투 자원이자 공격 스탯'으로 이중 사용한다.

### 21. '완벽한 타이밍'을 못 맞추면 자해하는 검 — 마코토 + 완벽한 뽑기 (차율라 수도사/나이트)
- 출처: ケン, "POE2 1.0 Perfect Draw-Makoto Acolyte of Chayula Build Guide" (YouTube, 2026-12-19) https://pobarchives.com/build/6jDQTKii / Opulent Exile, "Makoto 'Dark' Knight Build Guide and Theory [PoE2 1.0]" (YouTube, 2026-12-20) https://www.poebuilds.cc/poe2/author/opulent-exile?league=conquerors
- **[마코토 (Makoto, 저주받은 칼날, 양손 검, 1.0 신규): 검 스킬이 물리 피해의 73%를 카오스로 전환 + 완벽한 뽑기(등급 부여) + "낮은 생명력 상태가 아닐 때 엔트로피 피폐 1당 1초마다 100 카오스 피해" + "최근 4초 안에 완벽한 타이밍 스킬을 쓰지 않으면 1초마다 엔트로피 피폐 +1", "완벽한 타이밍 스킬 사용 시 엔트로피 피폐 전부 상실"]** + **[완벽한 뽑기 (Perfect Draw, 생명력 비용·쿨 8초): 집중 유지로 명중을 막으며 '흘려보내기'를 유발하고 방출 시 돌진 — 완벽한 타이밍에 방출해야 베어내기 성공, 실패하면 쿨이 시작됨]** → 원래 '타이밍 실패 = 도트 자해'인 무기의 페널티를, 73% 카오스 전환 + 1.0 차율라의 Decay 적립(헤럴드)과 엮어 카오스 딜로 바꿔 쓰고, 완벽한 타이밍 성공으로 피폐를 전부 지우는 리듬 게임형 루프. 저생명력 판정(고유 허리띠 등)으로 가면 자해 자체가 꺼지는 것도 반전 포인트.

### 22. 권능 충전을 '주문 재시전 1회'로 환전 — 쿨레막의 간사 + 심연의 유령 (심연의 리치)
- 출처: ConquestCapped, "PoE 2 Abyssal Lich Ascendancy: How to Get, Nodes and Builds" (2026-12-15) https://conquestcapped.com/guides/path-of-exile-2/abyssal-lich-ascendancy/ / gamerstogether "Abyssal Lich Build Guide PoE2 1.0 – Frostbolt" https://poe2.gamerstogether.cz/en/build-guides/witch-abyssal-lich-expert/ / Dreamcore, Mobalytics Abyssal Lich guide https://mobalytics.gg/poe-2/guides/abyssal-lich
- **[심연의 리치 '쿨레막의 간사 (Steward of Kulemak)' → 심연의 유령 (Abyssal Apparition): 피해를 주는 주문을 시전하면 권능 충전을 소모해 유령이 '같은 주문을 한 번 더' 시전 (유령 주문 피해 50~60% 감폭)** + **[대상 제한: 채널링·쿨다운·발동형·아이템 부여·이미 권능 충전을 쓰는 주문은 불가 — 그래서 쿨 없는 반복 주문(프로스트볼트·에센스 드레인·전염)만 골라야 함]** + **[권능 충전 공급: 부정한 의식(Profane Ritual) + Thirst/Lust for Power + 소모 시 최근 4초 최대 ES 30% 증가]** → 본래 '권능 충전 소모 시 40% more'(힘의 대가)였던 노드를, 단발 피해 대신 **권능 충전 1개 = 추가 시전 1회**라는 재화로 바꿔 캐스팅 엔진을 2배로 만든다. 젬 레벨을 올릴수록 유령 감폭이 60→50%로 줄어 이득이 커진다.

### 23. 막기만 해도 전염이 터져 '카오스 점화'를 퍼뜨리는 AFK형 — 스발린 + 검은화염 (광휘 리추얼리스트 변형)
- 출처: KallTorak, "[1.0] Radiant Grief Ritualist - Leveling & End Game" (Mobalytics, 2026-12-20 갱신) https://mobalytics.gg/poe-2/builds/radiant-grief-righteous-fire-ritualist
- **[스발린 (Svalinn, 도가니 거대 방패): 막기 확률에 행운 적용 + 부여 스킬 '막기 시 시전'으로 전염(Contagion)을 자동 시전]** + **[검은화염 (Blackflame, 자수정 반지): 내가 유발하는 점화가 화염이 아닌 카오스 피해를 줌 + 점화 강도 80~100% 증가(지속시간 60~75% 감소) + "플레이어에 의해 점화된 적에게 적용되는 위축이 만료되지 않음"]** + **[광휘(Radiant Grief)가 반경 내 적을 계속 점화 → 막기 시 시전된 전염이 그 '카오스 점화'를 복제·확산]** + **[가호(Guard) 참 조합으로 2,000+ 가호 유지 + 정신 지배(Mind over Matter)]** → 내가 때리지 않고 막기만 해도 점화가 번지고, 위축이 영구 유지되며 카오스 점화가 스스로 커진다. 저자는 이 변형으로 T16 시뮬라크럼 AFK가 된다고 주장.

### 24. '소환수를 먹이는' 보조를 쓰려고 안 죽는 늑대 떼를 키우는 원샷 망치 — 초과 충전 강타 + 소환수 맹약 II
- 출처: KingKongor, "INSANE ONE SHOTS - Gemling Supercharged Slam BONKS" (YouTube) https://www.youtube.com/watch?v=dPAaLO2M5bs / Mobalytics https://mobalytics.gg/poe-2/profile/kingkongor/builds
- **[초과 충전 강타 (Supercharged Slam, 등급 11): 집중 유지로 단계를 쌓고(단계당 명중 피해 40% 증폭, 방출 시 단계당 여진 1개) — 품질이 최대 단계를 늘려 5단계가 정점, Fist of War III·전쟁의 주먹 III(긴 공격 시간에 증폭)와 겹침]** + **[소환수 맹약 II (Minion Pact II, 등급 4): 주변 소환수 생명력에서 '플레이어 최대 생명력의 150%'를 빼앗아 주는 피해 35% 증폭 — 사료가 될 만큼 생명력이 큰 소환수가 있어야만 발동]** + **[급습 (Pounce): 늑대인간 도약 + 포식자의 징표 + 품질로 '늑대 소환 +8' / Brutus' Brain으로 늑대가 잘 죽지 않게]** + **[젬링 '고급 마법학(Advanced Thaumaturgy)'로 스킬 레벨·품질 강화 + 사나운 포효로 모든 공격 강화]** → 소환수 빌드도 아닌 망치 빌드가 '보조 젬의 소모 비용'을 감당하려고 늑대 떼를 양산해 사료로 쓰고, 그 늑대들의 포식자 징표·추가 타격까지 겹쳐 초과 충전 강타 1방을 폭발적으로 키운다.

### 25. 소환수 주제에 '내 힘·민첩'이 곧 딜·범위가 되는 포병대 — 지원 사격 (택티션)
- 출처: KallTorak, "Supporting Fire Only Tact - One Button King - PoE 2 Mercenary Build Guide" (Mobalytics, 2026-12-09 갱신) https://mobalytics.gg/poe-2/builds/supporting-fire-only-tact-one-button-king / Alex(Adventurest Gaming) 1.0 정리 https://guides-factory.com/guides/poe2-tactician-supporting-fire-build / Fubgun, "What Class Should You Play in Path of Exile 2? - 1.0 Launch Guide" https://www.youtube.com/watch?v=HzcMq-aQDm4
- **[지원 사격 (Supporting Fire, 택티션 '지옥을 풀어라(Unleash Hell!)' 부여): 플레이어 뒤에 포병 소환수를 불러 명령 '하늘에서 내리는 죽음'으로 14m 광역에 0.75초 간격 6연사; 소환수 자체는 피해를 받지 않음]** + **[소환수 정보: "플레이어의 힘 1당 소환수 피해 1% 증가, 플레이어의 민첩 3당 소환수 효과 범위 1% 증가"]** → 소환수 스탯이 아니라 '내 능력치'가 딜·범위인 소환수라, 힘 스태킹(아스트라멘티스·1,000+ 힘)이 곧 포병 화력이 된다. 여기서 더 비틀린 지점은 **소환수 스탯을 위한 동료 소환수들(Muster: 서로 다른 부활 소환수 종류당 7% more)은 딜을 거의 안 하고 '지원 사격의 배율 부품'으로만 존재**한다는 것 — 1.0에서 Muster가 언데드 한정으로 바뀌어 이 부품 계획은 재검증이 필요하다.

### 26. 원소 피해가 출혈의 기반이 되는 반전 — 야생림 지속성 + 반지 3개 (원소 출혈 리추얼리스트)
- 출처: YUSA, "[PoE2 v1.0] League Day 3: Elemental Bleed Cyclone x Spear Ritualist" (note.com, 2026-12-15) https://note.com/pedx/n/nf1c26071ffbb
- **[야생림 지속성 (Wildwood Persistence, 리추얼리스트, 1.0 강화): "원소 피해가 출혈을 유발할 수 있음"(원소 피해가 출혈 강도에도 기여) + 타락한 피 면역]** + **[펼쳐진 손가락 (Unfurled Finger): 반지 슬롯 +1 + 신비한 조율 (Mystic Attunement): 반지·목걸이 보너스 25% 증가 → 반지 3개 = 일반 리추얼리스트 대비 3×1.25/2 = 1.875배]** → 보통 출혈은 물리 무기 DPS가 전부라 원소 추가 피해는 낭비지만, 이 전직 노드 한 줄로 **반지 3개의 '추가 원소 피해'가 곧 출혈의 기반 피해**가 된다(출혈 자체는 여전히 물리 속성). 그래서 물리 DPS 높은 무기 대신 원소 추가 피해가 높은 무기·반지를 고르는 반전이 일어나고, 회오리바람의 피의 파동 출혈 + 피의 전염 폭발, 보스는 창 무기 세트로 급속 강습 창끝을 쌓아 폭발성 창으로 터뜨린다. '타락한 피 면역'은 실라스의 굶주림(Silas' Hunger) 같은 보조 젬의 자해 페널티를 무효화하는 부품이 된다.
### 27. '고정(Pin)'시키면 적이 무해해지는 동시에 0.5초마다 비명이 터진다 — 방혈 + 비명을 잡는 그물 (블러드 메이지)
- 출처: Pohx, "Exsanguinate Blood Mage | Final Update | POE2" https://www.youtube.com/watch?v=CfpWUu6orgk / "Exsanguinate Blood Mage | Red Map build update | POE2 1.0" (2026-12-15) https://www.youtube.com/watch?v=mrcGil4YXKI / "Exsanguinate Blood Mage Leveling Feels Illegal | POE2 1.0" https://www.youtube.com/watch?v=wWVTBP2UpN4
- **[비명을 잡는 그물 (Screamcatcher, 포효하는 지팡이): "플레이어가 고정하는 적이 진정됨(Pacified)" + "대상 고정 시 영원한 비명 (Eternal Screams) 발동" + 모든 물리 주문 스킬 레벨 +3·고정 축적 50% 증가·주는 원소 피해 없음]** + **[영원한 비명: 고정된 적이 고정이 풀릴 때까지 0.5초마다 물리 피해를 받고, 명중 시 추가 꿰뚫기 최대 2회 추출]** + **[방혈 (Exsanguinate, 블러드 메이지 부여): 생명력 5%를 내고 전방 145° 부채꼴 연쇄 피 촉수 — 연쇄 1회당 명중 피해 20% 증폭, 명중 시 준 피해의 200%만큼 타락한 피 유발]** → 고정이 '적을 진정(Pacified)시켜 피해를 0으로 만드는 방어 스위치'이자 '0.5초 도트 비명 발사 버튼'이 되는 이중 구조. 1.0에서 바뀐 타락한 피(부패한 피에 걸린 적은 받는 피해만큼 추가 생명력 손실, 최대 부패한 피량)를 방혈로 계속 채워 넣어, 방혈이 못 하는 '터뜨리기'를 영원한 비명이 대신한다. 장갑(고정 임계치 100%→50% 조기 고정)과 고정된 적 상대 행운 치명타로 마무리.

### 28. 은신 중엔 덫이 스스로 터지지 않는다 — 연막 + 기폭 + 은폐 (인필트레이터 냉기 함정)
- 출처: Maxroll, "Freezing Trap Infiltrator" (2026-12-20 1.0 갱신) https://maxroll.gg/poe2/build-guides/freezing-trap-infiltrator / Craftman, "Freezing Trap Infiltrator · Conquerors of Wraeclast 1.0" https://guides.craftman.dev/poe2/1.0/builds/freezing-trap-infiltrator/
- **구조**: **[은신 (Stealth) 키워드: "덫과 징표는 은신을 풀지 않으며, 은신 중에는 덫이 적에 의해 발동하지 않음" + 은신 진입 시 덫 재사용 횟수 1회 회복]** + **[연막 (Shroud, 등급 1): 질주해 은신 진입·음영 생성, 은신 중이 아닐 때 적 처치 시 재사용 대기시간 초기화]** + **[기폭 (Detonate, 등급 9): 설치한 덫을 전부 설치 순서대로 발동 — "은신 상태에서 사용하면 모든 폭발이 매복으로 간주되고 플레이어의 어둠으로부터 피해를 획득"] + [은폐 (Conceal): 은신 진입 시 어둠 +10]** → 원래 적이 밟아야 터지는 함정이 은신 중에는 잠자코 기다리므로, 연막으로 은신한 뒤 덫을 전부 깔고 기폭 한 번으로 전부 '매복' 폭발로 터뜨린다. 연막 킬 리셋으로 은신→설치→기폭 사이클이 끊기지 않고, 은신에 들어갈 때마다 덫 충전도 1회씩 돌아온다.

### 29. 우물정령 '발사 간격'을 지속시간 압축으로 줄여 한꺼번에 쏟아내는 0마나 주문 — 그의 흩어 버리는 대재난 + 지속시간 압축 II (태어나지 않은 리치)
- 출처: NickZiri, "Machine Gun Bloodmage" (Mobalytics, 1.0) https://mobalytics.gg/poe-2/builds/machine-gun-bloodmage-nickziri / Craftman 1.0 검수 https://guides.craftman.dev/poe2/1.0/builds/his-scattering-calamity-blood-mage/ / poe2db.tw/kr `His_Scattering_Calamity`
- **구조**: **[태어나지 않은 리치 (The Unborn Lich, 굶주린 지팡이)의 훼손된 속성으로 얻는 그의 흩어 버리는 대재난 (His Scattering Calamity): 소모 마나 0, 우물정령을 최대 8~10마리 누적, 1.2초마다 순차 발사(3~4회 연쇄) + "이전에 순차 발사한 우물정령 하나당 피해 10% 증폭", 재시전 시 활성 우물정령 지속시간 초기화]** + **[시온의 성미 (Sione's Temper): 연속 시전 보상 + 지속시간 압축 II (Compressed Duration II)로 '발사 간격 1.2초'를 지속시간으로 취급해 단축]** → 3~5번 연타해 우물정령을 쌓아 두면, 압축된 간격 때문에 스프라이트가 거의 동시에 쏟아지며 뒤에 쌓인 우물정령일수록 +10%씩 커진 폭발이 겹친다. 마나 비용이 0이라 남는 마나는 전부 대마법사·물질보다 정신(Mind over Matter) 방어와 원소 상태 이상 시 시전 발동 재료로 돌린다.

### 30. 핀(Pin)을 '적 행동 불능'으로 바꾸는 택티션 — 제압 사격 + 우리가 원하는 그 위치 + 태풍 파열 볼트
- 출처: Maxroll (Cptn Garbage), "Stormblast Bolts Tactician" (1.0) https://maxroll.gg/poe2/build-guides/stormblast-bolts-tactician / poe2db.tw/kr `Suppressing_Fire`, `Right_Where_We_Want_Them`
- **구조**: **[제압 사격 (Suppressing Fire, 택티션): 이동 불가(Pin) 축적 40% 증폭]** + **[우리가 원하는 그 위치 (Right Where We Want Them, 택티션): "투사체 피해가 고정(Pin) 축적 · 고정된 적이 행동을 할 수 없음"]** + **[태풍 파열 볼트 (Stormblast Bolts): 바닥에 꽂히는 다수 볼트, 1.0에서 명중 피해 267~632%(9~20레벨)·기폭 시 30% 증폭]** → 두 전직 노드를 함께 찍으면 투사체 명중 하나하나가 고정 축적이 되어, 보스가 고정되는 순간 스킬과 이동을 전부 봉쇄당한다. 빙결·감전·강력 기절보다 축적이 빠르고 재적용 페널티가 낮아, CC를 별도 버튼이 아니라 주력 공격의 부산물로 바꾼 구조(셋째 시험에서 '지옥을 풀어라' 대신 이 두 노드를 같이 찍는다).

### 31. 방어구를 깨서 쌓이는 인내 충전을 공명으로 '격분 충전'으로 바꿔 나선 사격 공세의 탄약으로 — 공명 + 부식/방어구 파괴 III (패스파인더)
- 출처: Craftman, "Spiral Volley Poison Pathfinder · 1.0" https://guides.craftman.dev/poe2/1.0/builds/spiral-volley-poison-pathfinder/ (Maxroll Crouching_Tuna 가이드 기반) https://maxroll.gg/poe2/build-guides/spiral-volley-poison-pathfinder / poe2db.tw/kr `Resonance`, `Spiral_Volley`
- **구조**: **[공명 (Resonance) 키스톤: 인내 충전 대신 격분 충전 획득 / 격분 대신 권능 / 권능 대신 인내 — 충전 3종의 순환이 한 칸씩 밀림]** + **[부식 (Corrosion) + 방어구 파괴 III (Armour Break III)을 나선 사격 공세 (Spiral Volley)에 장착: 방어구를 깨면 인내 충전 획득]** + **[나선 사격 공세: 화살 25개, 격분 충전을 소모해 충전당 2회 연쇄·피해 60% 증폭, 소모 시 100% 증폭]** → 방어구를 깰수록 원래는 인내 충전이 쌓이지만, 공명이 그걸 곧바로 격분 충전으로 바꿔 다음 사격의 연쇄·증폭으로 환전한다. 여기에 압도적인 맹독성 (Overwhelming Toxicity)으로 독 상한을 2배로 열어, 사격할 때마다 독이 새로 겹치게 된다.

### 32. '가장 많이 장착한 보조 젬의 색'을 빨강으로 맞춰 치명타 면역을 사는 젬링 — 마석 징 + 여분 보조 젬 색 투표 (젬링 리저네어)
- 출처: Ulfhednar, "Ulf's Sunder Ground Slam Gemling" (Mobalytics, 1.0) https://mobalytics.gg/poe-2/builds/ulf-s-sunder-ground-slam-gemling / Craftman 1.0 검수 https://guides.craftman.dev/poe2/1.0/builds/sunder-gemling-legionnaire/ / poe2db.tw/kr `Gem_Studded`
- **구조**: **[마석 징 (Gem Studded, 젬링 리저네어): 가장 많이 장착한 보조 젬의 색에 따라 보상 — 빨강(힘)=플레이어에 대한 명중에 치명타 피해 보너스 없음(치명타 면역) / 파랑=스킬 비용 30% 감폭 / 초록=이동 중 스킬 시전 이동속도 페널티 40% 감폭]** + **[남는 보조 젬 홈에 빨간색·파란색 보조 젬을 일부러 박아 색 다수를 조작]** + **[Virtuous Barrier의 모트(피격 시 소실)를 회피·디플렉션·막기(Chernobog's Pillar)로 지키는 방어]** → 보조 젬을 딜 부품이 아니라 '색 표심'으로 쓰는 발상. 빨간 보조가 가장 많게 맞추면 딜 서포트를 포기하지 않고 치명타 면역을 통째로 얻어, 적의 치명타 변수를 지운다. 피해는 Sunder + Kaom's Madness의 절반 화면 슬램과, Forge Hammer 균열을 Infernal Cry·Ancestral Cry로 기폭하는 이중 구조.

### 33. 차율라의 보라 불꽃 추가 카오스를 소환수 전체가 먹게 — 백일몽 + 자각몽(힘의 선택) + 이타적인 잔류물 (애컬라이트 오브 차율라)
- 출처: Helm Breaker, "Minion Army Acolyte of Chayula Build Guide (1.0)" (Maxroll, 2026-12-19) https://maxroll.gg/poe2/build-guides/minion-army-acolyte-of-chayula-build-guide / Lightning Minion Acolyte 버전 https://maxroll.gg/poe2/build-guides/lightning-minion-acolyte-of-chayula-build-guide / poe2db.tw/kr `Waking_Dream`, `Lucid_Dreaming`, `Into_the_Breach`, `Selfless_Remnants`
- **구조**: **[백일몽 (Waking Dream) → 균열 속으로 (Into the Breach): 1.21초마다 8.5m 내에 차율라의 화염 출현 — 보라 불꽃은 '피해의 7%를 추가 카오스 피해'로(다른 불꽃은 생명력·마나 흡혈)]** + **[자각몽 (Lucid Dreaming) '힘의 선택': 내가 만드는 잔류물을 전부 보라 불꽃으로 고정 + 잔류물 효과 50% 증가·수집 반경 50% 증가]** + **[이타적인 잔류물 (Selfless Remnants, 등급 5 보조): 잔류물을 획득하면 플레이어 대신 그에게 접근해 있는 동료들이 효과를 받음]** → 내 몫이던 차율라의 추가 카오스 버프를 보조 젬 한 장으로 소환수 군단에 넘긴다. 소환수들이 불꽃을 직접 주워 각자 추가 카오스를 얹는 구조라, 소환수 빌드가 전직의 잔류물 자원을 소환수 스케일로 빌려 쓴다. (원조 '잔류물 스냅샷' — 지역 진입 순간에만 무기 세트 II의 잔류물 패시브를 켜 두고 세트 I로 되돌아오는 운용은 같은 가이드의 선택 항목.)

### 34. 소환수(종자)의 -45% 번개 저항을 '적의 번개 저항'으로 덮어쓰는 갑옷 — 도리아니의 프로토타입 + 종자 소환 (나이트 모래돌풍)
- 출처: Dr3adful, "Sandblast Knight Build Guide (1.0)" (Maxroll, 2026-12-16) https://maxroll.gg/poe2/build-guides/sandstorm-knight-build-guide / poe2db.tw/kr `Doryanis_Prototype`, `Summon_Squire`, `Sandblast`
- **구조**: **[도리아니의 프로토타입 (Doryani's Prototype, 미늘 갑옷): "접근해 있는 적이 플레이어와 동일한 번개 저항을 획득 — 번개 저항이 받는 번개 피해에 영향을 미치지 않음"]** + **[존경받는 스승 (Esteemed Mentor)이 주는 종자 소환 (Summon Squire): 종자는 내 저항을 물려받지 않아 번개 저항 -45% 고정]** → 종자에게 이 갑옷을 입히면 종자 곁에 있는 적 전부가 -45% 번개 저항으로 덮어씌워진다. 원소 약화·서리 폭탄·저항 관통을 통째로 아끼고, 모래돌풍 (Sandblast)의 번개 모래 폭풍이 그 -45% 위로 들어간다(단, 종자가 적 옆에 있어야 유지). 여기에 매장된 칼날 (Buried Blade)과 카루이 전기 (Karui Standard)가 보스용 폭딜을 보탠다.

### 35. 출혈을 '멀리서 박고 빠져나와 되돌아와 폭발시키는' 왕복 엔진 — 갈퀴질 + 철수 + 피의 사냥 + 피사냥개의 징표 (아마존)
- 출처: Craftman, "Bleed Rake Amazon · 1.0" https://guides.craftman.dev/poe2/1.0/builds/bleed-rake-amazon/ (Maxroll blead-rake-amazon-build-guide 기반) https://maxroll.gg/poe2/build-guides/bleed-rake-amazon-build-guide / poe2db.tw/kr `Rake`, `Disengage`, `Blood_Hunt`, `Bloodhounds_Mark`
- **구조**: **[갈퀴질 (Rake, 등급 3): 적에게 질주해 베기 — "이동한 거리에 따라 주는 피해 최대 100% 증폭" + 명중 시 항상 출혈]** + **[철수 (Disengage): 뒤로 도약하며 거리를 벌리는 이동기(다른 스킬 사용 중에도 사용 가능)]** + **[피의 사냥 (Blood Hunt, 등급 7): 혈액상실을 겪은 적을 명중하면 피의 폭발(170~487%)·출혈 소모, "소모한 혈액상실 1당 효과 범위 10% 증폭(최대 500%)" + 소모한 혈액상실의 25%만큼 생명력 상실]** + **[피사냥개의 징표 (Bloodhound's Mark): 혈액상실의 300%와 동일한 강력 기절 축적, 대상이 혈액상실을 겪는 동안 지속시간 만료 없음, 강력 기절 시 피 폭발]** → 멀리서 질주해 박은 출혈로 혈액상실을 쌓고 철수로 빠져 거리를 재며, 피의 사냥으로 그 혈액상실을 폭발·생명력 상실로 인출한다. 출혈이 끊기지 않는 동안 징표가 계속 기절을 쌓아, 출혈→기절→피 폭발의 순환이 단일 딜 엔진이 된다.

### 36. 회오리가 얼음 화살을 복제하고, 복제된 화살마다 파편이 다시 터진다 — 회오리 사격 + 얼음 화살 (데드아이)
- 출처: aer0, "Ice Shot Deadeye Build Guide (1.0)" (Maxroll, 2026-12-21 갱신) https://maxroll.gg/poe2/build-guides/ice-shot-deadeye-build-guide / Craftman 1.0 검수 https://guides.craftman.dev/poe2/1.0/builds/ice-shot-deadeye/ / poe2db.tw/kr `Ice_Shot`, `Tornado_Shot`
- **구조**: **[얼음 화살 (Ice Shot, 등급 5): 명중 시 부채꼴로 얼음 파편을 흩뿌림(파편이 같은 적에 겹중), 물리 피해 80%→냉기 전환, 동결 축적 25% 증폭]** + **[회오리 사격 (Tornado Shot, 등급 11): "회오리를 향해 발사되는 화살·창·석궁 볼트는 회오리로 빨려 들어가고, 회오리가 복제된 투사체를 고리 모양으로 방출 — 한 번 복제된 투사체는 다시 복제되지 않음"]** → 팩과 나 사이에 회오리를 세워 두고 얼음 화살을 통과시키면, 화살 1발이 고리 모양 여러 발로 복제되고 그 하나하나가 명중 시 부채꼴 파편을 다시 터뜨려 같은 영역에 파편이 겹쳐 꽂힌다. 파편마다 동결 축적이 따로 들어가 화면이 통째로 얼고, 보스는 동결의 징표 (Freezing Mark)를 먼저 얹은 뒤 저격 (Snipe)으로 소모해 마무리한다.

### 37. 화살 1발을 피뢰침 10개가 물고 재폭발하는 연쇄 회로 — 피뢰침 + 번개 화살 + 회오리 사격 (데드아이)
- 출처: Crouching_Tuna, "Lightning Arrow Deadeye Build Guide (1.0)" (Maxroll, 2026-12-20 갱신) https://maxroll.gg/poe2/build-guides/lightning-arrow-deadeye / poe2db.tw/kr `Lightning_Rod`, `Lightning_Arrow`, `Voltaic_Mark`
- **구조**: **[피뢰침 (Lightning Rod, 등급 1): 최대 10개까지 지면에 꽂히고 "모든 연쇄 번개 줄기가 이 화살로 연쇄 — 연쇄되면 잠시 충전됐다 한 번 더 번개 폭발", 번개 화살 스킬은 그 지연 시간을 줄여 폭발을 빨라지게 함]** + **[번개 화살 (Lightning Arrow): 명중 시 최대 3명에게 번개 줄기, 관통하면 지점마다 반복]** + **[회오리 사격 (Tornado Shot): 화살을 복제 방출해 피뢰침에 꽂히는 화살 수를 늘림 + 전도성 징표 (Voltaic Mark)]** → 보스 발밑에 피뢰침을 10개 깔고 번개 화살을 쏘면, 화살이 적→피뢰침으로 연쇄할 때마다 피뢰침이 충전됐다 재폭발해 "화살 1발이 만든 폭발이 피뢰침 수만큼 곱해진다". 피뢰침이 적을 맞히는 현재 위치와, 연쇄가 성립하도록 적·피뢰침을 한 무리에 몰아넣는 배치가 핵심.

### 38. 켈라리의 기만을 '연속으로' 쓸수록 커지는 분신 폭발 — 켈라리의 기만 + 연속 사용 스택 (바라시타의 제자)
- 출처: Helm Breaker, "Disciple of Varashta Minion Build Guide (1.0)" (Maxroll, 2026-12-19) https://maxroll.gg/poe2/build-guides/disciple-of-varashta-minion-build-guide / poe2db.tw/kr `Kelaris_Deception`
- **구조**: **[켈라리의 기만 (Kelari's Deception, 명령): 목표 지점에 주문 피해 돌풍 + 잠시 유지되는 분신, 충전 3회(재사용 5초)]** + **[분신이 살아 있는 동안 다시 사용하면 분신이 폭발(반경 2.5m) — "이전에 이 스킬을 연속으로 사용한 횟수 1회당 피해 50%씩, 최대 300%까지 증폭" + 분신 폭발 명중 시 치명타 약화 2중첩]** + **[켈라리의 잔혹함 (Kelari's Brutality): 표적 타격 + 치명타 약화 부여]** → 충전과 쿨이 있는 명령 스킬이지만, 쿨이 도는 사이에도 '연속 사용 횟수'가 누적되는 구조라 충전을 아껴 3연속으로 몰아 쓰면 마지막 폭발이 최대 300% 증폭 위로 터진다. 분신 폭발로 깔린 치명타 약화가 다음 명령과 소환수 딜을 다시 밀어 올려, 쿨을 끊지 않고 연속으로 쓰는 리듬 자체가 배율이 된다.

### 39. 적들의 운명을 연결해 한 대상의 카오스 피해를 전원에게 번지게 하는 함성 — 저주받은 자의 속삭임
- 출처: GhazzyTV, "Will this be as OP as he says in PoE2 1.0?" (YouTube) https://www.youtube.com/watch?v=VSjfiWedUM8 / poe2db.tw/kr `Whispers_of_the_Damned`
- **구조**: **[저주받은 자의 속삭임 (Whispers of the Damned, 등급 5 함성, 반경 6m): 6.5~8초간 적들의 운명을 연결 — "연결된 대상이 카오스 피해를 받으면 다른 연결된 대상들이 그 피해량의 25%와 동일한 생명력을 상실"(연결된 대상 하나당 10%씩, 최대 50% 감폭)]** + **[강화: 범위 내 적 위세 10당 공격 1회 강화, 강화된 공격이 피해의 34~49%를 추가 카오스로 획득 + "은신 상태를 풀지 않음"]** → 카오스 지속 피해(전염 등)나 광역 카오스 타격이 연결된 무리 전체로 재번져, 무리 밀도가 높을수록 총딜이 커진다. 은신을 풀지 않기 때문에 인필트레이터·애컬라이트 오브 차율라가 연막 은신 중에 써 두고 그대로 매복 폭발로 이어 갈 수 있다.

### 40. 최초 일격 한 방으로 얼리고 5중 꿰뚫기 — 겨울의 추위 + 최초 일격 + 차율라의 전령 (애컬라이트 오브 차율라)
- 출처: Moxsy, "1-SHOT PINNACLES! Best Dagger Build!? Decay Stacking Acolyte of Chayula // Path of Exile 2 1.0" (2026-12-15) https://www.youtube.com/watch?v=CieokYQStAg / poe2db.tw/kr `Winters_Bite`, `Opening_Blows`, `Herald_of_Chayula`, `Chaos_Incarnate`
- **구조**: **[겨울의 추위 (Winter's Bite, 유리 단도): "이 무기로 명중 시 동결된 적을 5번 꿰뚫음 · 꿰뚫기 강도 판정 시 냉기 피해를 물리 피해인 것처럼 간주 · 최초 일격 시 대상 동결"]** + **[최초 일격 (Opening Blows): 명중 피해가 적용되기 전 적 생명력이 기준 미만(고유 95%·희귀 90%·일반 65%)이면 최초 일격]** + **[차율라의 전령 (Herald of Chayula): 비-전령 공격 명중 시 부패(Decay) 부여 — 부패 1당 카오스 피해 1의 폭발(2m·회피 불가)을 최후의 일격/몽상가의 진노로 터뜨림]** → 최초 일격 한 방이 적을 얼리고, 얼어붙은 적에게 5중 꿰뚫기를 한 번에 박는다. 핵심은 일부러 딜을 낮추는 것: 칼날 선회 (Whirling Blades)·칼날 소용돌이 (Blade Vortex)의 피해를 거의 0으로 두어 적을 최초 일격 구간 밖으로 보내지 않고 계속 얼려 둔 채, 칼날 소용돌이가 꿰뚫기를 뽑아 수백 번의 타격으로 부패를 적립하고 수동 폭발로 터뜨린다. 무기 세트 2의 자애 (Benevolence, 지휘관 검)는 혼돈의 화신으로 공격 피해 100%를 카오스로 바꾸고 공격 점화까지 카오스로 돌린다.

### 41. 물리 피해가 곧 동결 축적이 되는 투구 — 어둠의 자취 + 방패의 벽 + 전쟁 소집자의 고함 (워브링어)
- 출처: LexD, "Are These Shield Warrior League Starters Still STRONG? | Path of Exile 2 1.0" (2026-12-12) https://www.youtube.com/watch?v=0Ny_T6jkJZ8 / Mobalytics "The Winter Warbringer" https://mobalytics.gg/poe-2/builds/warbringer-shield-wall-lexd / poe2db.tw/kr `Vestige_of_Darkness`, `Shield_Wall`, `Warcallers_Bellow`
- **구조**: **[어둠의 자취 (Vestige of Darkness, 어둑한 왕관): "명중의 물리 피해가 냉각 강도 및 동결 축적에 반영" + 접근해 있는 적 실명]** + **[방패의 벽 (Shield Wall, 등급 7): "방패의 방어도 15당 물리 피해 5~7 추가" — 방어도가 곧 물리 피해, 내 스킬로 파괴하면 100% 증폭, 벽 2개 제한]** + **[전쟁 소집자의 고함 (Warcaller's Bellow, 워브링어): 함성 쿨다운 무시로 파괴 담당 함성 연사]** → 냉기 피해를 하나도 올리지 않고 방어도만 쌓은 방패의 벽이, 투구 한 줄 때문에 통째로 '동결 폭탄'이 된다. 벽을 세워 함성으로 터뜨리면 화면이 얼고, 동결의 징표 (Freezing Mark)를 얹은 보스도 얼어붙어 다음 벽을 세울 시간이 벌린다.

### 42. 무기 세트 2의 단검은 '피해'가 아니라 '이동기'로만 — 연막의 킬 리셋을 위한 단검 (크로노맨서)
- 출처: Phalanx, "Shroud Nova Chronomancer: Day 2 Build Update | Path of Exile 2" (YouTube) https://www.youtube.com/watch?v=4gzJ0pe0lqI / Kami 정리 (2026-12-13) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-magicienne-ice-nova-chronomancer-saison-1-0/ / poe2db.tw/kr `Shroud`
- **구조**: **[연막 (Shroud, 단검 전용): 질주해 은신 진입·음영 생성 — "사용 횟수가 없고 은신 중이 아닐 때 적 처치 시 이 스킬의 재사용 대기시간이 초기화됨"]** + **[무기 세트 2에 스탯 무관 단검 한 자루 + 재사용 대기시간 회복 II·새로운 활력 II(Second Wind II)만 장착, 피해 주문은 전부 세트 1 지팡이에 배정]** → 단검은 딜에 1도 보태지 않고, '적 처치마다 리셋되는 연막'을 무한 이동기로 쓰기 위해서만 세트 2에 존재한다. 얼음 폭발로 무리를 얼리고 돌발로 부수면 연막 쿨이 돌아와 다음 무리로 곧장 질주한다. 은신 매복 피해에는 투자하지 않고 이동만 취하는 역발상 — 대신 '은신 중이 아닐 때 킬 시 쿨 리셋' 조건은 그대로 받는다.

### 43. 모든 공격 명중이 연계를 만들고, 연계를 권능 충전으로 바꿔 떨어지는 천둥의 탄약으로 — 무예 달인 + 고조 II + 아일리트의 종 (마셜 아티스트)
- 출처: Milkybk_, "Falling Thunder Martial Artist Build Guide (1.0)" (Maxroll, 2026-12-19) https://maxroll.gg/poe2/build-guides/falling-thunder-martial-artist-build-guide / poe2db.tw/kr `Martial_Master`, `Culmination_II`, `Ailiths_Chimes`
- **구조**: **[무예 달인 (Martial Master, 마셜 아티스트): "모든 공격 명중으로 연계 획득·스킬이 무기 세트와 상관없이 연계 축적 및 유지 가능"]** + **[고조 II (Culmination II, 보조): 다른 근접 공격으로 타격하면 연계 최대 10중첩, 사용 시 전부 소모해 소모한 연계 1당 피해 4% 증폭]** + **[아일리트의 종 (Ailith's Chimes, 혈통 보조): 연계를 소모할 때 권능 충전 +1]** → 아무 공격이나 때려 연계를 채우고, 고조 II가 붙은 떨어지는 천둥 (Falling Thunder) 한 방으로 연계를 전부 소모하면 그 타격이 증폭되면서 권능 충전이 벌어진다. 벌어들인 권능 충전은 다시 떨어지는 천둥이 소모해 큰 폭발로 바꾸므로, '연계→권능→천둥'의 두 자원 순환이 한 버튼 안에서 닫힌다. 보스전에서는 폭풍의 종 (Tempest Bell)이 연계 공급을 늘린다.

### 44. 스탯 없는 부적을 무기 세트 2에 꽂아 '버프 버튼'으로만 쓰기 — 분리(Rend) + 부적 세트 스왑 (마셜 아티스트)
- 출처: Milkybk_, "Falling Thunder Martial Artist Build Guide (1.0)" (Maxroll, 2026-12-19) https://maxroll.gg/poe2/build-guides/falling-thunder-martial-artist-build-guide / poe2db.tw/kr `Rend`
- **구조**: **[분리 (Rend, 부적 필요): 와이번으로 변신해 넓게 베기 — "가능하면 권능 충전을 소모하여 추가 번개 피해를 부여하는 버프 획득(피해의 50%를 번개 피해로, 10초·버프 동안 범위 150% 증폭)" · 소모 마나 0]** + **[아무 부적이나 무기 세트 2에 넣고 분리만 세트 2에 배정 → 버튼을 누르면 게임이 자동으로 부적으로 스왑]** → 부적의 스탯은 전혀 보지 않고, 보스 직전에 세트 2의 분리를 한 번 눌러 권능 충전 1개로 '피해의 50% 추가 번개' 버프만 챙긴 뒤 세트 1(육척봉)로 돌아와 떨어지는 천둥을 꽂는다. 무기 세트 스왑 자체가 버프 버튼이 되어, 주력 무기를 잃지 않고 분리의 버프만 빌려오는 구조.

### 45. 무기 세트마다 '다른 무기 숙련'을 공짜로 하나씩 — 다재다능한 대가 + 거인의 피 (마스터 앳 암즈)
- 출처: cArn_, "Eviscerate Master at Arms Build Guide (1.0)" (Maxroll, 2026-12-20) https://maxroll.gg/poe2/build-guides/eviscerate-master-at-arms-build-guide / poe2db.tw/kr `Manifold_Master`, `Ruin`, `Determination`
- **구조**: **[다재다능한 대가 (Manifold Master, 마스터 앳 암즈): 패시브 6포인트가 무기 세트 패시브로 전환 + 무기 세트 1개 추가 + "무기 세트 하나당 비용 없이 무기 숙련 1개 선택" + 무기 능력치 요구사항 20% 감소]** + **[세트 1 '파탄 (Ruin)': 내장 적출 (Eviscerate)에 광역 분열 / 세트 2 '결의 (Determination)': 흘려보내기 지속 +1초 및 교전 (Engage) 흡혈 강화 / 세트 3: 급습 (Pounce) 쿨다운 감소]** + **[거인의 피 (Giant's Blood) + 요구치 20% 감소로 양손검 두 자루 쌍수]** → 한 캐릭터가 세트를 바꿀 때마다 다른 전직 특화를 얹는 셈이 되어, 보스용 적출 세트와 충전·기동 세트를 서로의 스탯을 희생시키지 않고 운용한다. 여기에 방어 스타일 '풍요 (Abundance)'의 생명력 흡혈 초과분과 투기장의 피 (Blood of the Arena)가 맞물려, 출혈 흡혈이 최대 생명력을 넘겨 차오른다.

### 46. 스킬을 쓸 때마다 떨어지는 생명 잔류물을 '폭발 버튼'으로 — 혈액술 + 폭발성 변형 (블러드 메이지)
- 출처: Vodnarg (mgn.gg 1.0 위치 빌드 정리 "Exsanguinate and bone spells", 2026-12-10) https://mgn.gg/poe2/witch-builds-for-1-0 / poe2db.tw/kr `Sanguimancy`, `Life_Remnants`, `Explosive_Transmutation`
- **구조**: **[혈액술 (Sanguimancy, 블러드 메이지): 스킬에 기본 마나 소모와 동일한 기본 생명력 소모를 추가 + 생명 잔류물 (Life Remnants) 부여 — 적 처치 시 25% 확률, 명중 시 3초마다 1개 생성, 줍으면 생명력 회복(최대 생명력 초과 가능)]** + **[폭발성 변형 (Explosive Transmutation, 30 정신력 유지형): "활성화된 동안 잔류물을 획득하면 치명적인 폭발이 발동" — 잔류물 위치에 1.8m 물리 폭발(룬 수호 7~30 소모, 쿨 0.5초×5)]** → 생명을 비용으로 쓰며 싸우는 블러드 메이지가 잔류물을 주워 회복하는 행동 자체가, 잔류물마다 폭발성 변형의 물리 폭발을 터뜨리는 공격 동작이 된다. 방혈 (Exsanguinate)로 타락한 피를 묻히며 잔류물을 밟고 지나가면 회복과 폭발이 동시에 따라온다.

### 47. 냉기 스킬 서리 방벽이 번개 주입을 먹고 '번개 폭발'을 하나 더 터뜨린다 — 서리 방벽 + 번개 주입 + 주입 굴절 (스톰위버)
- 출처: Craftman, "Ice Nova Stormweaver · 1.0" (Lexyu 빌드) https://guides.craftman.dev/poe2/1.0/builds/ice-nova-stormweaver/ / poe2db.tw/kr `Frost_Wall`, `Refracted_Infusion`
- **구조**: **[서리 방벽 (Frost Wall, 등급 9): 얼음 결정 벽이 "파괴될 경우 가능하면 번개 주입을 소모하여 번개 폭발을 한 번 더 추가" + 내 스킬로 부수면 100% 증폭]** + **[폭풍 보주 (Orb of Storms) 등으로 번개 주입을 만들고 '주입 굴절 (Refracted Infusion)'로 주우면 다른 원소 주입까지 하나 더 획득]** → 냉기 주문인 서리 방벽이 번개 주입을 '추가 폭발 탄약'으로 소모해, 냉기 폭발 위에 번개 폭발이 한 번 더 얹힌다. 냉기 빌드가 번개 주입을 냉기 주입처럼 모아 보스 발밑에 벽을 세우고 얼음 폭발 (Ice Nova)·돌발 (Snap)로 부수는 것이 이 빌드의 최고 단일 딜(작성자 기준)이 된다. 번개 주입은 냉기 스킬과 직접 연관이 없어 보이지만, 서리 방벽 한 줄이 그 자원을 딜로 환전해 준다.

### 48. 핵심노드로 가는 길을 걷지 않고, 키스톤 하나만 찍어 그 주변 노터블을 텔레포트로 챙기기 — 뒤얽힌 현실 (오라클)
- 출처: Zen_M, "Frostbolt Cast On Crit Comet Oracle Build Guide (1.0)" (Maxroll, 2026-12-13) https://maxroll.gg/poe2/build-guides/frostbolt-cast-on-crit-comet-oracle / poe2db.tw/kr `Entwined_Realities`, `Forced_Outcome`, `The_Unseen_Path`
- **구조**: **[뒤얽힌 현실 (Entwined Realities, 오라클): "할당된 핵심노드 패시브의 중형 반경 내 비-핵심 패시브는 트리와 연결되지 않아도 할당 가능"]** + **[빌드에 아무 도움도 안 되는 핵심노드(야생쇄도 진언 등)를 일부러 찍어, 그 중형 반경 안의 강한 노터블만 경로 비용 없이 뽑아 먹기]** + **[보이지 않는 길 (The Unseen Path): 오라클만 볼 수 있는 숨은 패시브 경로 개방]** → 원래 키스톤은 주변 노터블과 함께 '길을 깔아' 찍어야 하지만, 여기서는 키스톤 1포인트를 지불하고 그 중형 반경 안의 노터블을 연결 없이 사 온다. 작성자는 이 방법으로 '야생쇄도 진언 (Wildsurge Incantation)'처럼 빌드에 아무 이득도 없는 키스톤조차 디딤돌로 찍어, 그 주변의 강한 노터블만 경로 비용 없이 챙긴다. 같은 원리로 '보이지 않는 길 (The Unseen Path)'이 열어 주는 오라클 전용 숨은 경로까지 합치면, 같은 패시브 포인트로 다른 전직이 못 짜는 노터블 조합이 나온다. (Frostbolt·Cast on Critical·혜성 조합 자체는 Jerry #41의 Snakepit 사례와 같은 빌드 — 이 사례의 비틀기는 패시브 트리 쪽에 있다.)

### 49. 종은 '항상 치명타·항상 기절 준비 완료·마무리 타격 가능' — 공허의 집중 + 격파 장법 (마셜 아티스트)
- 출처: Goratha, "Hollow Focus Storm Wave Martial Artist Build Guide (1.0)" (Maxroll, 2026-12-11) https://maxroll.gg/poe2/build-guides/hollow-focus-storm-wave-martial-artist-build-guide / poe2db.tw/kr `Hollow_Focus`, `Shattering_Palm`
- **구조**: **[공허의 집중 (Hollow Focus, 마셜 아티스트): 2.05~3초마다 3m 내에 실체 없는 종 등장(최대 3개·지속 21초) — "종은 항상 기절 준비 완료 상태이고 마무리 타격이 가능하며, 종에 대한 명중은 항상 치명타로 명중", 1회 명중에 파괴되며 주변 충격파(기절 준비 완료 적 강력 기절) + "재사용 대기시간 회복 속도 속성이 종 등장 빈도에도 적용"]** + **[격파 장법 (Shattering Palm): 질주 타격 + 3.8m 내 적에게 얼음 파편 부착 → 충분한 피해를 주면 파편이 산산조각나며 냉기 폭발]** → 종을 때리기만 하면 확정 치명타·확정 기절 준비 완료 판정이 터지고, 그 충격파가 기절 직전의 적을 강력 기절시킨다. 격파 장법이 붙인 얼음 파편과 폭발이 종과 화면의 적을 함께 부수며 빙결→산산조각 연쇄를 굴리고, 보스에는 폭풍 파동 (Storm Wave) 균열을 겹쳐 단일 딜을 낸다.

### 50. 장갑 한 짝이 전직 노드로 '전용 무기'로 변한다 — 돌주먹의 도 (마셜 아티스트)
- 출처: Goratha, "Hollow Focus Storm Wave Martial Artist Build Guide (1.0)" (Maxroll, 2026-12-11) https://maxroll.gg/poe2/build-guides/hollow-focus-storm-wave-martial-artist-build-guide / poe2db.tw/kr `Way_of_the_Stonefist`
- **구조**: **[돌주먹의 도 (Way of the Stonefist, 마셜 아티스트): "장갑을 장착하면 장착하고 있는 동안 기본 유형이 돌 주먹 (Stoneskin Fists)으로 변하고, 비고정 속성이 더 강력한 관련 속성으로 변함 + 장갑 장착에 필요한 능력치 무시"]** → 평범한 장갑 한 짝이 전직 노드 하나로 전용 무기급 부위로 승격된다. 장갑의 비고정 접사가 한 단계 강한 수치로 변환되고 능력치 요구까지 사라져, 장갑을 고르는 기준이 '접사가 가장 좋은 장갑'으로 바뀐다. 작성자 기준 1.0에서는 장갑 수치가 너프(치명타 +2, 공격 범위 22% 등)되어도 이 노드 하나 때문에 장갑이 캐릭터의 가장 중요한 장비가 된다.

### 51. 소환수에게 명령을 내릴 때마다 나와 그 소환수가 '불경한 힘'을 15초 — 쿠르갈의 가죽끈 + 바라시타의 제자 소환수 명령
- 출처: Goratha, "Disciple of Varashta Plant Build Guide (1.0)" (Maxroll, 2026-12-14) https://maxroll.gg/poe2/build-guides/disciple-of-varashta-plant-build-guide / poe2db.tw/kr `Kurgals_Leash`, `Unholy_Might`
- **구조**: **[쿠르갈의 가죽끈 (Kurgal's Leash, 혈통 보조): 명령 가능한 소환수에게 적용 — "플레이어가 보조 대상 소환수에게 명령을 내릴 때 플레이어와 소환수가 15초 동안 불경한 힘 획득"]** + **[불경한 힘 (Unholy Might): 모든 피해의 30%를 추가 카오스 피해로 획득하는 버프]** + **[바라시타의 제자 소환수 명령: 켈라리의 잔혹함·켈라리의 기만·루잔의 책략이 전부 '명령' 스킬]** → 소환수에게 명령을 내리는 행동 자체가 나와 그 소환수에게 30% 추가 카오스를 15초간 얹는다. 그래서 작성자는 켈라리의 잔혹함으로 치명타 약화를 쌓으면서 불경한 힘 시간을 계속 갱신한다. 명령 쿨을 끊지 않게 돌리는 것이 곧 버프 유지율이 되고, 명령을 안 쓰면 버프가 사라지는 구조.

### 52. 원거리 무기가 못 쌓는 격노를 '영원한 격노' 영구 버프로 공급해 광폭을 켠다 — 탄탄한 계획 + 영원한 격노 + 광폭 + 삼위일체 (택티션)
- 출처: Cptn Garbage, "Stormblast Bolts Tactician" (Maxroll, 1.0) https://maxroll.gg/poe2/build-guides/stormblast-bolts-tactician / poe2db.tw/kr `A_Solid_Plan`, `Eternal_Rage`, `Berserk`, `Trinity`
- **구조**: **[탄탄한 계획 (A Solid Plan, 택티션): 유지형 버프의 점유 50% 감폭]** + **[영원한 격노 (Eternal Rage, 100 정신력·양 무기 세트 활성): "활성화된 동안 지속적으로 격노 재생 — 초당 3.5~5" — 쇠뇌 같은 원거리 무기로는 사실상 못 쌓는 격노를 영구 공급]** + **[광폭 (Berserk, 30 정신력): 격노 효과 53~59% 증가, 대신 격노를 잃지 않는 동안 격노 1당 초당 생명력 0.1% 상실]** + **[삼위일체 (Trinity, 100 정신력): 명중한 가장 높은 원소 피해에 따라 친화력 축적, 친화력 30당 원소 피해 3~6% 증폭]** → 택티션의 정신력 절감 하나로 다른 전직이 감당 못 하는 고비용 영구 버프 3종을 동시에 켜, 작성자 기준 합산 195% 더 피해를 얻는다. 광폭이 요구하는 격노를 '쌓아서 쓰는 자원'이 아니라 '영구 버프가 계속 채워 주는 자원'으로 바꾼 것이 핵심이고, 광폭의 생명력 감소는 흡혈로 상쇄한다.

### 53. 보스 등장 전에 '종'을 먹어 권능 충전을 미리 채우는 와이번 — 포식 + 공허의 집중 + 기름 포화 (마셜 아티스트)
- 출처: Chrix, "Oil Barrage Martial Artist Build | Path of Exile 2 (1.0)" (RaidDex, 2026-12-15) https://raiddex.com/en/path-of-exile-2/builds/oil-barrage-wyvern-martial-artist / poe2db.tw/kr `Devour`, `Hollow_Focus`, `Oil_Barrage`
- **구조**: **[포식 (Devour, 부적/와이번): 시신 또는 마무리 타격 가능한 적과 주변 시신을 집어삼켜 — "집어삼킨 수에 따라 생명력 재생 및 권능 충전 획득"]** + **[공허의 집중 (Hollow Focus): "종은 항상 기절 준비 완료 상태이고 마무리 타격이 가능" — 3m 내에 종을 주기적으로 소환]** + **[기름 포화 (Oil Barrage, 부적/와이번): "가능하면 권능 충전을 소모하여 집중을 유지하며 기름을 퍼붓는다"]** → 보스가 등장하기 전, 공허의 집중이 내 주위에 띄운 '마무리 타격 가능한 종'을 포식으로 먹어 권능 충전을 미리 3개까지 채운다. 그 충전을 기름 포화에 태워 짧은 연사 버스트로 보스에게 꽂는다. 소환수도 시신도 아닌 '종'이 자원 공급원이 되는 구조.

### 54. 치명타가 곧 고정(Pin)이 되어 '고정된 적에게 주는 피해' 패시브를 상시 켠다 — 무덤의 손길 + 극통/골화 + 뼈 창살 (블러드 메이지)
- 출처: Chrix, "Bonestorm Blood Mage Build | Path of Exile 2 — Version 1.0.0" (RaidDex, 2026-12-13) https://raiddex.com/en/path-of-exile-2/builds/bonestorm-exsanguinate-blood-mage / poe2db.tw/kr `Touch_of_the_Grave`, `Bone_Cage`, `Excruciation`, `Ossification`
- **구조**: **[무덤의 손길 (Touch of the Grave): "물리 주문 치명타 명중 시 고정 축적"]** + **[뼈 창살 (Bone Cage): 적을 제자리에서 붙잡는 고정]** + **[극통 (Excruciation): "고정된 적에게 주는 명중 피해 30% 증가 + 내가 고정한 적의 꿰뚫기 강도 50% 증가" / 골화 (Ossification): "고정된 적에게 피해의 15%를 추가 물리 피해로 획득"]** → 원래 고정은 별도 투사체·함정 빌드의 CC인데, 물리 주문 치명타가 곧 고정이 되면서 본스톰 (Bonestorm) 치명타 한 번으로 대상을 붙잡고 '고정된 적 상대' 패시브를 상시 켠다. 고정된 적은 이동하지 못해 방혈 (Exsanguinate)의 타락한 피를 계속 맞히기 좋은 표적이 되고, 생명 잔류물을 주우며 회복하는 시간도 벌어 준다.

### 55. 격노가 저절로 차오르고, 마나 재생이 격노 재생이 된다 — 분개한 원천 + 걸어다니는 대재난 (샤먼)
- 출처: CaptainLance9, "Walking Calamity Bear Shaman Build Guide" https://www.youtube.com/watch?v=M2Z9CALQz3w (Mobalytics meteor-bear) / 9SKY (Ronarray 빌드 정리, 2026-12-14) https://ninthskygames.com/en/poe2/guides/rampage-bear-shaman-druid / poe2db.tw/kr `Furious_Wellspring`, `Walking_Calamity`
- **구조**: **[분개한 원천 (Furious Wellspring, 샤먼): "기본 격노 상실 없음 · 1초마다 격노 최대치의 6% 재생 · 마나 재생 속도 증가 및 감소 수치가 격노 재생 속도에도 적용 · 스킬의 격노 소모 +5 · 격노 최대치 +7"]** + **[걸어다니는 대재난 (Walking Calamity): "격노가 이미 최대인 동안 격노를 획득하여 영광을 축적" — 영광이 최대가 되면 발동해 곰 형상 동안 주위에 유성우, 플레이어가 화염 피해와 격노 재생 획득]** → 원래 격노는 때려서 쌓고 전투가 끝나면 사라지는 자원이지만, 샤먼은 격노가 줄지 않고 스스로 초당 6%씩 차오르며, 심지어 '마나 재생 증가'가 격노 재생으로 환산된다. 그래서 '최대 격노 상태에서 격노를 더 얻어야 영광이 쌓이는' 걸어다니는 대재난을 거의 자동으로 굴린다. 작성자는 마나 재생을 목걸이·반지·명상(Clarity)에 몰아 격노 재생 자체를 끌어올리고, 최대 격노를 올려 초당 재생량(최대치의 6%)의 바닥을 올린다.

### 56. 저주를 오라로 깔아 두면 적을 죽일 때마다 최대 생명력 1/4이 물리 폭발 — 살점 파열 + 신성 모독 (심연의 리치)
- 출처: Craftman, "Plants Abyssal Lich · 1.0" https://guides.craftman.dev/poe2/1.0/builds/plants-abyssal-lich/ / poe2db.tw/kr `Rupture_the_Flesh`, `Blasphemy`
- **구조**: **[살점 파열 (Rupture the Flesh, 심연의 리치): "플레이어 또는 접근해 있는 동료들이 처치한 저주받은 적이 33% 확률로 폭발하여 생명력 최대치의 1/4을 물리 피해로 줌"]** + **[신성 모독 (Blasphemy) + 저주: 저주를 오라로 상시 부여 → 시야 안의 적이 전부 '저주받은 적' 판정]** + **[식물(덩굴·뇌우) 주문은 물리 피해 비중이 높아 폭발 피해와 같은 스케일]** → 저주를 상시 걸어 두면 적을 죽일 때마다 1/3 확률로 최대 생명력 1/4의 물리 폭발이 터져, 한 마리가 터지면 그 옆이 죽고 다시 터지는 연쇄가 난다. 일반 리치의 '영혼 파열'이 카오스 폭발인 것을 물리 폭발로 바꾸는 노드라, 물리 식물 주문 빌드와 맞물린다(일반 리치에서 심연의 리치로 전환하는 숨은 전직).

### 57. 빙결 산산조각에 '처치 시 최대 생명력 100% 폭발'을 얹는다 — 열띤 이단 심문 + 서릿발탄·분열 탄환 (위치헌터)
- 출처: Craftman, "Permafrost Bolts Witchhunter · 1.0" https://guides.craftman.dev/poe2/1.0/builds/permafrost-bolts-witchhunter/ / poe2db.tw/kr `Zealous_Inquisition`, `Herald_of_Ice`
- **구조**: **[열띤 이단 심문 (Zealous Inquisition, 위치헌터): "플레이어가 처치한 적이 10% 확률로 폭발하여 해당 적 최대 생명력의 100%를 물리 피해로 줌 — 언데드 및 악마에게는 확률 2배"]** + **[서릿발탄 (Permafrost Bolts)으로 빙결 → 분열 탄환 (Fragmentation Rounds)으로 빙결 소모 폭발(희귀 2회·고유 3회까지 소모) + 얼음의 전령 (Herald of Ice)의 처치 폭발]** → 빙결→산산조각 연쇄로 잡몹을 쓸어내면서, 그 처치마다 '적 최대 생명력 100% 물리 폭발'이 추가로 터진다. 적의 생명력 총량이 큰 후반일수록 폭발 피해가 커지고, 언데드·악마 비중이 높은 지역에서는 발동 확률까지 2배(20%)가 된다. 빙결 폭발(고정 내성 스케일)과 처치 폭발(적 최대 생명력 스케일)이 독립적으로 겹치는 구조.

### 58. 화염 불씨가 번개 주입을 먹으면 '연쇄 번개 광선'으로 변한다 — 불씨 일제 사격 + 폭풍 보주 (스톰위버)
- 출처: Craftman, "Spark Stormweaver · 1.0" https://guides.craftman.dev/poe2/1.0/builds/spark-stormweaver/ / 9SKY "Spark Comet Stormweaver" (2026-12-14) https://ninthskygames.com/en/poe2/guides/spark-comet-stormweaver / poe2db.tw/kr `Ember_Fusillade`, `Orb_of_Storms`
- **구조**: **[불씨 일제 사격 (Ember Fusillade): 공중에 불씨를 띄워 적에게 날려보내는 화염 주문 — "가능하면 번개 주입을 소모하여 일제 사격 전체가 적들에게 연쇄되는 광선을 생성하게 함"]** + **[폭풍 보주 (Orb of Storms): 내가 근처에서 주문을 시전할 때마다 번개를 연쇄 발사, 만료 시 번개 주입 생성(1.0부터 거리 무관 자동 수집)]** → 원래 흩어져 떨어지는 화염 불씨 주문이, 번개 주입을 먹는 순간 일제 사격 전체가 적들을 연쇄하는 번개 광선으로 변한다. 폭풍 보주를 먼저 깔고 불씨를 모으는 동안 보주가 연쇄 번개로 주입을 만들어 주는 순환. 번개 주입이 없으면 그냥 화염 폭발이라, 보주와 끊기지 않게 번갈아 쓰는 리듬이 캠페인 캐리의 핵심.

### 59. 방어도가 곧 화염 점화 딜이 되고, 화염 저항만 챙기면 냉기·번개 저항이 따라온다 — 불의 화신 + 방패의 벽 + 석탄 때기 (키타바의 대장장이)
- 출처: LexD, "Avatar of Fire + Shield Wall Smith of Kitava" (Mobalytics, 1.0) https://mobalytics.gg/poe-2/builds/avatar-of-fire-smith-of-kitava-lexd / YouTube https://www.youtube.com/watch?v=0Ny_T6jkJZ8 / poe2db.tw/kr `Avatar_of_Fire`, `Shield_Wall`, `Coal_Stoker`
- **구조**: **[불의 화신 (Avatar of Fire) 키스톤: "피해의 75%를 화염 피해로 전환, 화염 피해만 줄 수 있음"]** + **[방패의 벽 (Shield Wall): 피해가 무기가 아니라 "방패의 방어도 15당 물리 피해 5~7 추가"로 정해짐 → 전환 후 방어도가 곧 화염 피해 = 점화 기반]** + **[석탄 때기 (Coal Stoker, 키타바의 대장장이): 화염 저항이 냉기·번개 저항에도 절반 값으로 적용]** → 방어도를 올리면 물리 피해가 커지는 방패의 벽을 불의 화신으로 화염 전환시켜, 방패 하나로 방어와 점화 딜을 동시에 해결한다. 방패의 벽은 '강타·함성·방패 돌진'으로 부수면 100% 증폭, 다른 개체가 0.5초 내 부수면 80% 감폭이므로 보강하는 함성 (Fortifying Cry)이나 지옥불 함성 (Infernal Cry)·천둥 망치 (Sunder)로 직접 기폭한다. 거기에 석탄 때기 때문에 불 저항만 챙기면 냉기·번개 저항이 반값으로 같이 올라가 장비 저항 접사 2종을 아낀다.

### 60. 에너지 보호막을 잠깐 벗고 생명력을 35% 아래로 떨어뜨려 '저생명력'을 영구 고정 — 영원한 생 + 아야의 얼굴 + 생명력 전환 + 앗지리의 멸시 (리치)
- 출처: DEADRABB1T, "ED Contagion Leveling and Endgame Build Guide - POE2 1.0 League Starter" https://www.youtube.com/watch?v=M1UwQt3jCCs / 9SKY "Essence Drain Lich Build Guide (PoE2 1.0)" (2026-12-12) https://ninthskygames.com/en/poe2/guides/essence-drain-lich / poe2db.tw/kr `Eternal_Life`, `Visage_of_Ayah`, `Atziris_Disdain`, `Final_Barrage`
- **구조**: **[영원한 생 (Eternal Life, 리치): "에너지 보호막이 있는 동안 생명력이 변경되지 않음"]** + **[아야의 얼굴 (Visage of Ayah)로 에너지 보호막을 벗고 → 생명력 전환 (Lifetap)을 붙인 스킬로 생명력을 35% 아래로 떨어뜨린 뒤 → 앗지리의 멸시 (Atziri's Disdain)를 다시 착용해 ES 복구와 동시에 생명력을 그 값에 고정]** → '저생명력'이 쓸 때마다 만드는 일시 상태가 아니라 영구 상태가 된다. 최후의 연발 사격 (Final Barrage: 저생명력 시전 속도 20% 증가), 테크로드의 응시 (Tecrod's Gaze: 저생명력 이동속도 10%), 처형 III (저생명력 30% 증폭 + 적 저생명력 시 추가 30% 증폭)가 상시 켜진다. 영원한 생은 ES를 우회하는 피해(영혼 없는 형상 10% + 앗지리의 멸시 10% + 묵직한 완충 5%)까지 지워 주어 방어력 25% 감소로도 작동한다.

### 61. 근처 적을 상시 냉각시키는 목걸이로 '얼음덩어리 추가 타격' 조건을 켜고, 동결된 적의 저항은 반대로 계산 — 대혼란 + 서리 화살침
- 출처: Palsteron, "10 New PoE2 Build Ideas for Patch 1.0" (07:59~09:06 구간) https://www.youtube.com/watch?v=hEI-yFzo_ng / Kami "DUELIST BOW MASTER AT ARMS BUILD (@JayTX) 1.0" (2026-12-13) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-duelliste-bow-master-at-arms-saison-1-0/ / poe2db.tw/kr `The_Pandemonius`, `Frost_Darts`, `Heart_of_Ice`
- **구조**: **[대혼란 (The Pandemonius, 청금석 목걸이, 1.0 리워크): "명중 시 동결된 적 몬스터의 원소 저항을 반대로 간주" + 냉각된 적 명중 시 실명 + 얼음의 심장 (Heart of Ice) 부여(근처 적 동결 임계치 감소·더 세게 냉각)]** + **[서리 화살침 (Frost Darts, 등급 3): "냉각되거나 동결된 대상에게 명중하는 투사체는 지면에 충돌하면 추가 피해를 주는 얼음덩어리를 생성" (냉기 주입 소모 시 각 투사체가 적중 후 폭발)]** → 대혼란의 '얼음의 심장'이 근처 적을 상시 냉각시켜, 서리 화살침이 따로 얼리지 않아도 얼음덩어리 추가 타격 조건을 만족한다. 동결된 적은 원소 저항이 반대로 계산되어(예: 냉기 저항 +30% → -30%) 관통·노출 없이도 피해가 급증한다. 작성자(JayTX)는 이 목걸이 하나로 저격 (Snipe) 피해가 40~50% 늘었다고 봤다.

### 62. 점화만 걸어도 방어구가 깎이고, 완전 방어구 파괴가 불타는 폭발로 이어진다 — 녹아내린 폭발 + 방어구 폭발
- 출처: Palsteron, "10 New PoE2 Build Ideas for Patch 1.0" (15:48~17:16 구간) https://www.youtube.com/watch?v=hEI-yFzo_ng / poe2db.tw/kr `Molten_Blast`, `Armour_Explosion`
- **구조**: **[녹아내린 폭발 (Molten Blast, 등급 5): "유발하는 점화가 점화 피해의 50%와 동일한 방어구 도 파괴" + 유발 인화성 강도 200% 증폭·점화 지속시간 100% 증폭 + 투사체 +1(쌍수 시 2배로 분열)]** + **[방어구 폭발 (Armour Explosion, 보조): "보조 대상 스킬이 적의 방어구를 완전히 파괴할 때 불타는 폭발 발동"(공격 피해 40~145%, 물리 100%→화염, 반경 1.6m)]** → 원래 '방어구 파괴 스킬 + 방어구 폭발 보조'가 한 쌍이어야 했는데, 녹아내린 폭발은 점화 피해의 절반이 곧 방어구 파괴라 점화 한 발로 방어구를 꽉 쥐어짜 '완전 방어구 파괴 → 폭발'을 연쇄시킨다. 인화성 200% 증폭 덕에 점화 자체가 잘 붙고, 1.0에서 방어구 폭발이 무기 스케일(145%)로 커져 딜까지 챙긴다.

### 63. 빙결할 때마다 격분 충전이 생기고, 연발 사격이 그 충전으로 '완벽한 저격'을 복제한다 — 전투 격분 + 연발 사격 + 저격 (데드아이 얼음 화살)
- 출처: Fubgun, "Ice Shot Deadeye Leveling Build Guide — PoE 2" (Exiled Ascendants, 2026-12-13) https://exiledascendants.com/poe2/leveling-guides/ranger-ice-shot / arpgcentral "Fubgun PoE 2 Ice Shot Deadeye (1.0)" https://www.arpgcentral.com/fubgun-path-of-exile-2-ice-shot-deadeye/ / poe2db.tw/kr `Combat_Frenzy`, `Barrage`, `Snipe`
- **구조**: **[전투 격분 (Combat Frenzy, 30 정신력): "적을 동결시키거나 전기 처형하거나 고정하면 격분 충전 획득(6.1~7.3초마다 1회)" — 얼음 화살의 빙결이 곧 충전 공급]** + **[연발 사격 (Barrage): "사용 시 격분 충전을 소모해 추가로 반복" — 강화 공격 반복 +2, 소모한 격분 충전 1당 +1회 반복(반복 시 피해 50% 감폭)]** + **[저격 (Snipe): 집중 유지 후 완벽한 타이밍에 발사하면 폭발하며 동결을 소모·강화]** → 얼려서 격분 충전을 모으고 → 연발 사격으로 충전을 태워 다음 궁술 공격의 반복 횟수를 늘린 뒤 → 완벽한 타이밍 저격을 꽂으면 그 한 발이 여러 번 반복된다. 얼음 화살로 다시 얼려 충전을 채우는 순환이 보스 로테이션(빙결의 징표 → 얼음 화살 빙결 → 연발 사격 → 저격)으로 고정된다.

### 64. 주문을 쓸 때마다 에너지 보호막 5%를 태워 30% 증폭을 켜되, 재충전은 끊기지 않게 — 섬뜩한 강화 + 결정화된 성구함 (리치)
- 출처: Craftman, "Essence Drain Contagion Lich · 1.0" https://guides.craftman.dev/poe2/1.0/builds/essence-drain-contagion-lich/ / poe2source "Essence Drain Contagion Lich (Endgame)" (2026-12-13) https://poe2source.com/build-guides/essence-drain-contagion-lich-endgame / poe2db.tw/kr `Eldritch_Empowerment`, `Crystalline_Phylactery`
- **구조**: **[섬뜩한 강화 (Eldritch Empowerment, 리치): "주문 시전 시 에너지 보호막 최대치의 5% 희생 — 희생을 마친 주문으로 주는 피해 30% 증폭 + 에너지 보호막을 희생해도 재충전이 중단되지 않음"]** + **[결정화된 성구함 (Crystalline Phylactery, 리치): 비-고유 기본 주얼 1개를 장착해 "장착된 주얼로 받는 보너스 효과 100% 증가"(단, ES가 없으면 마나 소모 50% 증폭)]** → 주문을 시전할 때마다 ES를 5%씩 태우는 대가를 '재충전 중단 없음' 한 줄이 상쇄해, ES가 차오르는 와중에도 30% 증폭이 계속 얹힌다. 여기에 기본 주얼 하나를 2배로 만들어 주는 성구함으로 ES·주문 피해 주얼을 하나 이중으로 먹고, ES가 큰 빌드라면 5% 소모 자체가 부담 없이 상쇄된다. (ES가 0이 되는 순간 성구함 패널티로 마나 소모가 50% 뛰므로, ES를 0으로 만드는 세팅과는 상극.)

### 65. '서로 다른 종류의 부활 언데드'를 한 마리씩만 채워 넣어 주력 소환수 전체를 7%씩 곱한다 — 결집 + 1.0 스펙터 정신력 감소 (인퍼널리스트)
- 출처: PoExile "Zero-Button Spectre Infernalist: PoE 2 1.0 build" (슈퍼노바TV 영상 정리, 1.0) https://poexile.com/builds/spectre-infernalist-supernova/ / poe2db.tw/kr `Muster`
- **구조**: **[결집 (Muster, 보조 등급 3·아이템 레벨 33): "소환해 둔 부활 언데드 소환수의 유형이 많을수록 해당 소환수들(보조 대상 언데드 소환수)이 주는 피해가 커집니다 — 유형 하나당 피해 7% 증폭"]** + **[1.0 변경: 약한 몬스터의 스펙터는 소환 정신력 최대 35% 감소, 스펙터 주문 피해는 하향·공격형 스펙터는 추가 피해 일부만 감소]** + **[빈 스킬 슬롯·남는 정신력마다 다른 종류의 부활 언데드 한 마리씩(해골 저격수·해골 강탈자·해골 전사 + 카오스 광신도·바알 근위병·역병 수확자 스펙터)]** → 결집은 '내가 때리는 소환수 수'가 아니라 '내가 소환해 둔 부활 언데드 유형 수'를 세는 보조 젬이라, 딜하지 않는 해골 한 마리·스펙터 한 마리를 종류만 다르게 추가해도 주력 스펙터 전부의 피해가 7%씩 곱연산으로 오른다. 1.0의 '약한 몬스터 스펙터 정신력 -35%'가 그 종류 채우기 비용을 낮춰 주고, 같은 빌드에서 악마 마구스·격노하는 영혼·지옥 사냥개까지 '0버튼'으로 함께 깐다.

### 66. 소환수의 점화를 '내 창의 출혈 가중'으로 함께 가중시킨다 — 사이타의 창 + 야수 길들이기 + 지옥 군단 (리치)
- 출처: PoExile "Infernal Legion Lich: no buttons for packs" (람하스 RAMHAS 영상 정리, 1.0.0c 대응) https://poexile.com/builds/infernal-legion-lich/ / poe2db.tw/kr `Saithas_Spear`, `Infernal_Legion`, `Trenchtimbre`
- **구조**: **[야수 길들이기 (Tame Beast)로 잡은 거대 말벌(동반자: 역병 수확자)에 지옥 군단 II (Infernal Legion II)를 붙여 주변을 계속 불태움]** + **[사이타의 창 (Saitha's Spear, 가시 돋친 창): "이 무기로 아무 출혈이나 가중시키면 대상에게 걸린 모든 점화도 가중" + "명중 시 25~40% 확률로 출혈 가중" + "명중 시 15~25% 확률로 출혈 유발"]** + **[참호목 (Trenchtimbre): "소환수 공격 속도의 증가·감소가 플레이어에게도 적용" + 소환수 스킬 레벨]** → 소환수가 붙인 점화는 가만히 두면 그대로 타는데, 무기 세트 2의 사이타의 창으로 창 투척 (Spear Throw)을 한 번 꽂아 출혈을 가중시키면 그 가중이 대상의 모든 점화(지옥 군단 불꽃 포함)까지 가중시켜 점화가 두 배 가까이 빨리 탄다. 소환수 공격 속도에 투자하면 참호목 한 줄로 내 창 투척 속도까지 올라가 가중을 더 자주 넣는다.

### 67. 직접 시전 주문 한 번에 '메아리 3회'와 '봉인 반복 5회'를 다른 축으로 겹친다 — 자로크의 절제 + 자로크의 봉기 (크로노맨서 혜성)
- 출처: PaintMasterPoE, "CoA Comet Chronomancer - PoE 2 Sorceress Build Guide" (Mobalytics, 2026-12-21 갱신) https://mobalytics.gg/poe-2/builds/cold-cast-on-crit-archmage-paintmaster / poe2db.tw/kr `Zarokhs_Refrain`, `Zarokhs_Revolt`
- **구조**: **[자로크의 절제 (Zarokh's Refrain, 혈통 보조·레벨 65): "직접 시전하는 연속 가능 주문이 3번 메아리치지만 재사용 대기시간 5초 생김 + 메아리 효과 범위 40% 증가"]** + **[자로크의 봉기 (Zarokh's Revolt, 보조): "직접 시전하는 반복 가능 주문이 시전 시간 50%마다 봉인 획득(최대 5개) — 시전 시 봉인이 파괴되고 파괴된 봉인 하나당 1회 반복(반복 시 피해 20% 감폭)"]** + **[혜성 (Comet)을 수동 시전 — 치명타 시 시전의 자동 혜성과 달리 '직접 시전' 조건을 만족]** → 둘 다 '직접 시전하는 주문'에만 붙는데 서로 다른 축(메아리 / 봉인·반복)이라, 혜성 한 번을 손으로 누르면 절제의 메아리가 3번 더 떨어지고 봉기로 쌓인 봉인이 한꺼번에 터지며 반복된다. 작성자는 초반 자본이 적을 때도 이 두 젬만으로 시전당 혜성이 대량으로 떨어진다고 설명한다. (둘 다 재사용 대기시간이 이미 있는 스킬에는 적용되지 않음.)

### 68. 깃발이 '방어도 1000당 원소 노출 2%'를 뿌리는 원소 노출 장치가 된다 — 예속 + 깃발 + 탄탄한 계획 (택티션)
- 출처: poe2builds.wiki "Galvanic Rounds Tactician — Mercenary / Tactician, Patch 1.0.0" (2026-12-14) https://poe2builds.wiki/builds/mercenary/galvanic-rounds-tactician/ / poe2db.tw/kr `Subjugation`, `A_Solid_Plan`
- **구조**: **[예속 (Subjugation, 보조 등급 5·추가 점유 10 정신력): 깃발 스킬에 적용 — "보조 대상 깃발의 반경 내 적들에게 플레이어 방어도 1000당 원소 노출 2% 적용, 최대 50%"]** + **[전쟁 깃발 (War Banner)·저항의 깃발 (Defiance Banner)을 깔고 함께 유지]** + **[탄탄한 계획 (A Solid Plan, 택티션): 유지형 버프 점유 50% 감폭 → 깃발과 유지 버프 다중 유지]** → 원소 노출은 보통 저주·특정 스킬로만 걸지만, 깃발 하나에 '예속'을 물리면 내 방어도가 노출 수치로 바뀐다. 방어도를 25,000까지 올리면 깃발 반경 안 모든 적에게 최대 50% 원소 노출이 상시 깔리고, 탄탄한 계획이 깃발 점유 부담을 절반으로 줄여 전쟁 깃발·저항의 깃발·유지 버프를 동시에 켜 둔다. 1.0에서 치명타 확률 스케일이 사라진 자리를 방어도 스케일 노출·감전 강도로 대신 채우는 구조.

### 69. '스킬 속도 ↔ 범위'를 60%씩 번갈아 주는 모래시계 아래에서, 얼음 폭발이 20% 확률로 메아리·반복까지 — 유사 모래시계 + 지금 또 다시 (크로노맨서)
- 출처: poe2builds.wiki "Ice Nova Chronomancer — Sorceress / Chronomancer, Patch 1.0.0" (2026-12-14) https://poe2builds.wiki/builds/sorceress/ice-nova-chronomancer/ / poe2db.tw/kr `Quicksand_Hourglass`, `Now_and_Again`
- **구조**: **[유사 모래시계 (Quicksand Hourglass, 크로노맨서): 시간의 모래 (Sands of Time) 부여 — "스킬 속도 최대 60% 증가와 범위 최대 60% 증가를 번갈아 적용"]** + **[지금 또 다시 (Now and Again, 크로노맨서): "연속 가능 주문은 20% 확률로 메아리 · 반복 가능 주문은 20% 확률로 추가 1회 반복"]** + **[1.0의 쿨다운 없는 등급 3 돌발 (Snap) + 전역 주입 수집(거리 무관) → 냉기 주입 얼음 폭발 (Ice Nova) 순환]** → 얼음 폭발 한 번이 메아리·반복으로 최대 세 번까지 번지고, 모래시계가 스킬 속도 구간에 들어오면 그 반복이 순식간에 쏟아진다. 범위 구간에서는 같은 얼음 폭발이 화면을 덮어 빙결→돌발 연쇄를 넓힌다. '스킬 속도와 범위가 동시에 최대가 되지 않는' 교대 제약을 메아리·반복이라는 제3의 배수로 메우는 구조. (보스에는 1.0에서 상향된 서리 폭탄 노출 + Second Wind를 물린 서리 방벽을 더한다.)

### 70. 비를 내려 '내 토템'을 과성장시킨다 — 뇌우 + 타호아의 과성장 + 선대의 전사 토템 (샤먼)
- 출처: RaidDex "Totem Shaman: Monk | Path of Exile 2 — Version 1.0.0" (Chrix, 2026-12-13) https://raiddex.com/en/path-of-exile-2/builds/totem-shaman / poe2db.tw/kr `Tawhoas_Overgrowth`, `Thunderstorm`, `Ancestral_Warrior_Totem`
- **구조**: **[타호아의 과성장 (Tawhoa's Overgrowth, 성유 노터블): "플레이어의 근접 토템이 과성장할 수 있음 — 과성장한 토템이 쓰는 스킬에 균열 1회 추가 파생 · 타격이 방사 피해 · 강타가 25% 확률로 추가 여진 1회 유발"]** + **[뇌우 (Thunderstorm): 비를 내려 주변 식물을 과성장시키는 주문 — 같은 '비' 판정이 토템에도 적용]** + **[선대의 전사 토템 (Ancestral Warrior Totem, 인내 충전 3개 소모·8초·최대 10개): 장착한 철퇴 스킬(천공 (Sunder))을 한 번씩 시전]** → 식물을 '물 주듯' 과성장시키는 뇌우를 토템 위에 내리면, 뿌리를 박은 토템이 식물처럼 과성장해 천공의 균열이 1개 더 파생하고 강타마다 25% 확률로 여진이 하나 더 터진다. 토템은 8초만 서므로 뇌우를 끊기지 않게 다시 내리는 리듬이 곧 토템 딜이 된다. 1.0에서 선대의 전사 토템 마나 비용이 70% 감소해 무리마다 깔아도 부담이 없다.

### 71. 내가 만든 격분 충전이 아니라 '종자가 만든 격분 충전'을 공유받는다 — 초록엄니 종자 + 록토니얼의 손길 (나이트)
- 출처: Zizaran, "Charged Slash Eviscerate Knight Build Guide (1.0)" (Maxroll, 2026-12-19) https://maxroll.gg/poe2/build-guides/charged-slash-eviscerate-knight-build-guide / poe2db.tw/kr `Greentusk`, `Lochtonial_Caress`, `Elysium`
- **구조**: **[종자 소환 (Summon Squire) + 종자에게 초록엄니 (Greentusk)를 보조 장비에 쥐여주기: "교전이 보조 장비일 경우 명중 시 흘려보내기 적용"] → 작성자 설명: 종자가 교전 (Engage)으로 적을 때리면 격분 충전이 생성됨** + **[록토니얼의 손길 (Lochtonial Caress, 단조한 미트): "플레이어에게 접근해 있는 동료들과 충전 공유" — 종자가 만든 격분 충전이 나에게도 주어짐]** + **[내장 적출 (Eviscerate)이 격분 충전을 소모해 연속 베기 · 충전 조절 (Charge Regulation)로 격분 충전 1개당 스킬 속도 상승]** → 나는 격분 충전을 직접 만들지 않는다. 종자가 적을 때려 만들어 낸 격분 충전이 '충전 공유' 한 줄로 내 충전 칸에 들어오고, 그걸 내장 적출과 칼바람 (Slicing Winds)에 태운다. 같은 종자에게 극락 (Elysium: "명중 시 방어구 100~150 파괴")을 쥐여 주면 방어구 파괴까지 대신 해 준다.

### 72. 장비에 붙은 '태그 개수'를 세어 단계 보너스를 주는 친화력 주얼 — 창백한 군주의 요구 + 소환수 태그 7부위 (미니언 리치·리추얼리스트)
- 출처: Helm Breaker, "Minion Army Lich Build Guide (1.0)" (Maxroll, 2026-12-19) https://maxroll.gg/poe2/build-guides/minion-army-lich-build-guide / Shayd "This NEW Unique Jewel is INSANE - Thorns Ritualist Update #2" (pobarchives, 2026-12-19) https://pobarchives.com/build/hKdDAFkg / poe2db.tw/kr `Pale_Sovereigns_Demand`
- **구조**: **[창백한 군주의 요구 (Pale Sovereign's Demand, 다이아몬드 주얼): "무작위 소·중·대 친화력 부여" — 친화력은 내가 장착한 아이템 중 해당 태그(소환수·화염·치명타 등)가 붙은 아이템 개수만큼 단계 보너스를 주는 속성]** + **[대 지도자 친화력 (Greater Leadership Affinity, 소환수 태그): 1개 소환수 모든 원소 저항 +20% → 2개 소환수 최대 생명력 16%↑ → 3개 소환수 피해 18%↑ → 5개 소환수가 생명력 0이 되어도 4초 후까지 안 죽음 → 7개 소환수가 방대함]** + **[소환수 접사가 붙은 장비 7부위(홀·투구·목걸이·반지 2·허리띠·코르부스 망토 (Corvus Mantle)) 채우기]** → 주얼 한 칸이 내 장비의 '소환수 태그 숫자'를 읽어 단계별로 보너스를 주고, 7부위를 모두 소환수 접사로 채우면 '소환수가 방대함'까지 열린다. 그래서 이 주얼을 끼면 반지·허리띠·갑옷까지 '소환수 접사가 있는가'만으로 장비를 고르게 되고, 코르부스 망토의 추가 소환수 접사가 마지막 7번째 칸을 채워 준다.

### 73. 같은 석궁을 양 무기 세트에 껴 두고, '오일 세트'에만 폭탄 피해 -80%·쿨회복 +40%를 몰아준다 — 특수 대포 + 기름 유탄 (젬링 리저네어)
- 출처: Volta's Grimoire, "THE WISE BROUGHT OIL - Oil Grenade Gemling Legionnaire (PoE2 1.0)" (pobarchives, 2026-12-16, poe.ninja 상위 젬링 30명 분석) https://pobarchives.com/build/cYrgc4tr / poe2db.tw/kr `Utility_Ordnance`, `Oil_Grenade`
- **구조**: **[특수 대포 (Utility Ordnance, 성유 노터블): "유탄 스킬의 재사용 대기시간 회복 속도 40% 증가 · 유탄 피해 80% 감소"]** + **[기름 유탄 (Oil Grenade): "기름이 적의 이동 속도를 40% 감속 · 노출을 적용해 총 원소 저항을 30% 낮춤 · 기폭 스킬 또는 점화 지대로 불붙음" — 작성자 정리: 오일에 불이 붙으면 그 점화에 유탄 화염 피해의 150%가 더해짐]** + **[석궁 한 자루를 무기 세트 1·2에 똑같이 끼우고, 세트 2(오일)에만 특수 대포·범위·쿨감 패시브를, 세트 1(화염)에는 점화 배율 패시브를 몰아준다]** → 기름 유탄은 '때리는 기술'이 아니라 '불붙일 기름을 뿌리는 준비 동작'이므로, 유탄 피해 80% 감소를 감수하고 쿨회복 +40%로 기름을 더 자주 뿌리는 쪽이 이득이다. 그래서 상위 30명 중 18명이 특수 대포를 찍되, 전부 세트 2(오일) 쪽에만 찍는다. 같은 석궁에 세트별 패시브만 다르게 물려 두 버튼의 역할을 분리하는 무기 세트 활용.

### 74. 시간선 분신이 대신 쓴 주문을 내가 바로 이어 쓰면 30% 증폭 — 운명 정렬 + 운명적인 환영 (오라클)
- 출처: 9SKY "Plant Oracle Druid Build Guide (PoE2 1.0)" (Raxxanterax 1.0 정리, 2026-12-13) https://ninthskygames.com/en/poe2/guides/plant-oracle-druid / Metaroad "Plants Cast on Critical Oracle Build Guide" (1.0, 2026-12-15 갱신) https://metaroad.gg/poe2/build-guides/plants-cast-on-critical-oracle-build-guide / poe2db.tw/kr `Align_Fate`, `Fateful_Vision`
- **구조**: **[운명 정렬 (Align Fate, 운명적인 환영 부여): 활성화형 — 대체 시간선의 내 상이 9.15~12초마다 나타나 "내 첫 번째 유효 무기 세트에서 내가 시전할 수 있는, 재사용 대기시간 없는 피해 주는 비-집중유지·비-버프 주문" 하나를 대신 시전]** + **[다음 상이 나타날 때까지 내가 그와 같은 주문을 시전하면 '운명이 정렬'되어 그 주문이 강화 — 강화된 주문이 주는 피해 30% 증폭]** + **[상이 시전할 수 있는 주문이 하나일 때마다 상 등장 빈도 25% 증폭 · 재사용 대기시간 회복 속도가 상 등장 빈도에 적용]** → 무기 세트 1에 쿨 없는 공격 주문을 여러 개 두면 상이 그중 하나를 골라 대신 쓰고, 내가 그 주문을 바로 이어 쓰면 그 한 방이 30% 강해진다. 상이 고를 후보가 많을수록 상이 자주 나타나므로, '몇 가지 주문을 굴리느냐'가 곧 강화 발동 빈도가 된다. 1.0에서 뒤얽힌 현실의 반경이 축소되자 오라클 최종 전직이 이쪽으로 옮겨 갔다.

### 75. '이동 불가 직전'인 적에게 노바를 쏘면 피해를 복제하는 상이 생긴다 — 취약성의 순간 + 하나로 모이는 길 (오라클)
- 출처: 9SKY "Plant Oracle Druid Build Guide (PoE2 1.0)" https://ninthskygames.com/en/poe2/guides/plant-oracle-druid / Mythras "Path of Exile 2 Druid Ascendancies: Oracle vs Shaman" (2026-12-18) https://gamertagmythras.com/blog/path-of-exile-2/path-of-exile-2-druid-ascendancies / poe2db.tw/kr `Moment_of_Vulnerability`, `Converging_Paths`
- **구조**: **[취약성의 순간 (Moment of Vulnerability, 하나로 모이는 길 부여): 4m 시간의 노바(쿨 1초·시전 0.65초·물리 1~30~2~46) — "기절·전기 처형·동결 준비 완료 상태의 적을 명중하면 적의 상이 나타남"]** + **[상은 그 이동 불가 유형이 원래 대상에게 적용됐을 때의 지속시간만큼 유지되고, "상에게 가해지는 피해의 60~98%(품질 +0~20%)가 원래 대상에게도 가해짐"]** + **[같은 적은 10초 지연 후 재적용 가능]** → 이동 불가 직전(준비 완료 — 일반 40%·마법 50%·희귀 60%·고유 70% 축적)인 적에게 노바를 쏘면 그 옆에 같은 대상의 '상'이 생겨, 상에게 넣는 광역 피해의 대부분이 원본에게도 복사된다. 그래서 동결·전기 처형·기절 축적을 임계치 '직전'에서 조절해 상을 계속 띄우는 것이 곧 2중 딜 스위치가 된다. 상의 수명이 원래 이동 불가 지속시간과 같으므로, 오래 묶는 유형(동결)일수록 상도 오래 남는다.

### 76. '격노 5당 최대 생명 1%'를 혼돈 면역(최대 생명 1)으로 공짜로 만들고 격노를 명중마다 채운다 — 메드베드의 벌목 (1.0 리워크)
- 출처: guides-factory "PoE2 Oil Barrage Martial Artist Build: Gems & Gear" (2026-12-07, 1.0.0 패치노트·poe2db 기준) https://guides-factory.com/guides/poe2-martial-artist-oil-barrage-build / Dads of Exile "Medved's Felling changes in PoE 2 1.0" https://dadsofexile.com/1-0/medveds-felling / poe2db.tw/kr `Medveds_Felling`, `Chaos_Inoculation`
- **구조**: **[메드베드의 벌목 (Medved's Felling, 혈통 보조·레벨 65, 1.0 리워크): "격노 5당 최대 생명 1%를 낼 수 있으면 '메드베드의 벌목' 획득 — 근접 명중 시 격노 최대치의 20% 획득 + 격노 5당 공격 속도 5% 증가"]** + **[혼돈 면역 (Chaos Inoculation) 키스톤: 최대 생명이 1 → 1% 비용이 사실상 0이라 이 '격노 기반 생명력 비용'을 낼 필요가 없어진다(작성자 추정 — 1.0 실측은 미확인)]** + **[격노 최대치를 올리면 명중 1회에 차는 격노(20%)와 공속(5%/5격노)이 함께 커진다]** → 0.5까지는 '스킬을 쓸 때마다 격노 5당 최대 생명 1% 상실'이 붙어 근접 격노 빌드의 발목을 잡았는데, 1.0에서는 "낼 수 있는가"를 먼저 묻는 조건부 획득으로 바뀌었다. 그래서 생명력이 1인 혼돈 면역 빌드에서는 페널티를 비워 두고, '명중 시 격노 20% 획득 + 격노 5당 공격 속도 5%'라는 두 줄만 챙길 수 있다. (공허의 집중의 '항상 치명타' 종을 때려 백열 치명타로 격노를 계속 채우는 용법도 같은 글에서 언급.)

### 77. 마나를 200 쓰면 '다음 식물 주문'이 스스로 과성장한다 — 생명의 가지 + 과성장 식물 (드루이드)
- 출처: DEADRABB1T, "Plants League Starter - Leveling and Endgame Build Guide for POE2 1.0" (YouTube, 2026-12-09) https://www.youtube.com/watch?v=88muNGdg6OU / poe2db.tw/kr `Lifesprig`
- **구조**: **[생명의 가지 (Lifesprig, 조율된 마법봉·레벨 2): "마나를 200 사용한 후 다음 식물 스킬이 과성장" + 모든 주문 스킬 레벨 +(1~3) + 최근 4초 내 주문을 시전했으면 1초마다 생명력 (5~10) 재생]** + **[식물 스킬의 과성장 (Overgrown): 과성장한 식물은 피해·범위가 커지고, 과성장을 일으키는 수단은 원래 비를 내리는 뇌우 (Thunderstorm)]** → 원래 식물을 과성장시키려면 뇌우를 그 위에 따로 떨어뜨려야 하는데, 이 지팡이는 '마나 200 사용'만으로 다음 식물 주문을 과성장 상태로 심게 해 준다. 덩굴 (Entangle)을 주력으로 굴리는 저레벨 캠페인 구간(2레벨부터 착용 가능)에서, 마나를 많이 쓰는 주문을 한두 번 섞은 뒤 덩굴을 놓으면 뇌우 한 방을 아낀 것과 같은 과성장 덩굴이 나온다. 주문 스킬 +1~3과 시전 후 생명력 재생이 캠페인 초반을 받쳐 준다.

### 78. 투구 하나로 주변 적을 전부 '실명'시켜 인필트레이터의 '훔친 시야'를 상시 켠다 — 어둠의 자취 + 훔친 시야 (인필트레이터)
- 출처: Goratha, "Goratha's Shrapnel Trapper Day 2 UPDATE - Found Some CRAZY Tech?! | PoE2 1.0" (YouTube, 2026-12-14) https://www.youtube.com/watch?v=DGbWltX1xkk / poe2db.tw/kr `Vestige_of_Darkness`, `Stolen_Sight`
- **구조**: **[어둠의 자취 (Vestige of Darkness, 어둑한 왕관): "접근해 있는 적들이 실명됨" — 시야 반경 안의 적을 상시 실명]** + **[훔친 시야 (Stolen Sight, 인필트레이터): "실명 상태의 적이 접근해 있는 동안 훔친 시야 획득 — 정확도 20% 증폭 · 회피 20% 증폭 · 치명타 명중 확률 30% 증가" + "실명 강도에 적용되는 속성이 훔친 시야 효과에도 적용"]** + **[같은 노드의 페널티: "플레이어가 실명시킨 적의 치명타 명중 확률 30% 감소"]** → 실명을 직접 거는 스킬을 쓰지 않아도, 어둠의 자취 투구 하나로 내 주변의 적이 전부 실명 상태가 되어 인필트레이터의 '훔친 시야' 버프가 상시 켜진다. 거기에 실명 강도 투자까지 얹으면 훔친 시야의 정확도·회피·치명타 확률 보너스가 같이 커지고, 반대로 내게 실명당한 적의 치명타 확률은 30% 깎인다. (같은 투구의 '물리 명중이 냉각 강도·동결 축적에 반영'은 별개 줄.)

### 79. 적을 저주해 두면 죽은 적이 15초 동안 내 소환수가 된다 — 피의 지배 + 지배 저주 (블러드 메이지)
- 출처: RaidDex "Curses: All Curses, Curse Limit and Scaling" (Version 1.0.0, 2026-12-14) https://raiddex.com/en/path-of-exile-2/guides/curses / poe2db.tw/kr `Dominion_of_Blood`, `Dominate`
- **구조**: **[피의 지배 (Dominion of Blood, 블러드 메이지): 스킬 부여 '지배 (Dominate)']** + **[지배 (Dominate, 주문·저주·소환수): "잠시 후 범위(1.5~3.1m) 내 모든 대상에게 저주를 걸어, 처치한 몬스터들을 짧은 시간 동안 소환하여 조종" — 1.5초 지연 후 저주(8~9초), 지배를 받는 소환수 15초 유지, 소환수 피해 50%]** + **[적을 죽이는 것이 곧 증원: 저주 걸린 적을 처치하면 그 자리에서 아군으로 부활해 적을 공격]** → 블러드 메이지의 '지배'는 저주가 곧 소환 스킬이라, 적 무리에 저주를 깔고 한 마리만 죽이면 그 몬스터가 15초 동안 내 편이 되어 싸운다. 저주 범위·지속과 '처치'가 핵심이라, 즉사 능력이 낮은 저레벨 구간보다는 깔아 둔 저주가 쉽게 번지는 구간에서 빛난다. (같은 1.0 3중 저주 세팅 — 신성 모독 (Blasphemy) 오라 + 저주 한도 — 과 함께 쓰면 저주를 손으로 다시 깔지 않아도 지배가 계속 발동한다.)

### 80. 토템을 다시 깔 때마다 격노가 차오르고, 격노 1당 토템 피해·기절 축적이 오른다 — 투코하마의 광분 + 선대의 전사 토템 (샤먼)
- 출처: POEGuy, "[PoE 2] - MY BUILD SLAPS! - DAY 1 & 2 UPDATE - POEGUY's AWT SHAMAN BUILD." (YouTube, 2026-12-14) https://www.youtube.com/watch?v=u-_zI-da6mc / arpgcentral "POEGuy PoE 2 Ancestral Warrior Totem Shaman (1.0)" https://www.arpgcentral.com/poeguy-path-of-exile-2-ancestral-warrior-totem-shaman/ / poe2db.tw/kr `Tukohamas_Fury`
- **구조**: **[투코하마의 광분 (Tukohama's Fury, 성유 노터블): "토템 소환 시 격노 3 획득 · 격노 1당 토템 피해도 1% 증가 · 격노 1당 토템 기절 축적 1% 증가"]** + **[선대의 전사 토템 (Ancestral Warrior Totem, 8초 지속·최대 10개): 8초마다, 그리고 무리마다 새로 깔아 준다 — 1.0에서 설치 마나 비용이 없어지고 토템이 칠 때만 비용을 낸다]** + **[격노 최대치 스태킹(최대 격노 +60~80)]** → 격노를 전투 중에 '때려서' 쌓는 대신, 죽어가던 토템을 새로 소환하는 행위 자체가 격노 3을 채우는 버튼이 된다. 작성자(POEGuy)는 12월 13일 가이드에서 격노 유지 문제로 예정했던 '분개한 원천'을 빼고, 이 노터블로 격노를 공급하는 쪽으로 바꿨다. 격노 1당 토템 피해 1%·기절 축적 1%가 최대 격노만큼 곱해지므로, 격노 최대치를 올리는 패시브·룬이 그대로 토템 딜·기절 축적이 된다.

### 81. 마나 플라스크를 '누르지 않아도' 상시 마나 회복으로 바꾸고, 플라스크 효과를 항상 켜 둔다 — 라비앙가의 혼백 (코EA 얼음 폭발 리치)
- 출처: Lexyu, "Fix Your Mana with the New Lavianga's Spirit Tech - CoEA Ice Nova Flameblast Build Update - PoE2 1.0" (YouTube, 2026-12-18) https://www.youtube.com/watch?v=SHH2DJxCrRU / poe-vault "Ice Nova Comet Chronomancer Endgame Build" (Lexyu, 1.0, 2026-12-18 갱신) https://www.poe-vault.com/poe2/sorceress/chronomancer/ice-nova-build-guide / poe2db.tw/kr `Laviangas_Spirits`
- **구조**: **[라비앙가의 혼백 (Lavianga's Spirits, 가르강튀아 마나 플라스크): "이 플라스크는 사용할 수 없지만 효과가 항상 적용됨 · 회복량 (70~80)% 감소" — 충전 소모 없이 마나를 상시 회복]** + **[플라스크 효과가 항상 켜져 있으므로 '플라스크 효과 중' 조건부 접사도 상시 발동]** + **[대신 플라스크를 직접 쓸 수 없어 '강력한 항구 (Potent Port)'·'천상의 조제' 같은 플라스크 사용 조건 패시브는 못 쓰므로 3포인트를 빼고, 벨트의 '창세 나무' 주문 접사로 주문 피해·시전 속도·마나 재생을 채운다]** → 주문을 연사해 마나가 마르는 빌드에서 마나 플라스크 버튼을 아예 없애고, 상시 마나 회복(과 항상 켜진 플라스크 효과)을 얻는 대신 회복량 70~80% 감소를 감수하는 거래. 작성자(Lexyu)는 "마법 최상급 마나 플라스크보다 회복량은 훨씬 적지만, 버튼을 안 눌러도 되어 게으른 플레이어에게는 최고"라고 정리한다.

### 82. '감전·냉각만 걸면 저항을 무한 관통' + 관통 하한 -50%를 열어 저항을 마이너스로 밀어 넣는다 — 윈드리퍼 + 레오폴드의 갈채 (데드아이 얼음 화살)
- 출처: ds_lily, "[1.0] Flame of Hope Ice Shot Deadeye - PoE 2 Ranger Build Guide" (Mobalytics, 2026-12-18 갱신) https://mobalytics.gg/poe-2/builds/flame-of-hope-deadeye / poe2db.tw/kr `Windripper`, `Leopolds_Applause`
- **구조**: **[윈드리퍼 (Windripper, 대궁, 1.0 신규): "이 무기 명중은 감전된 몬스터의 번개 저항을 무한 관통 · 냉각된 몬스터의 냉기 저항을 무한 관통" + 피해의 20~30%를 추가 번개·냉기로 획득 + 비-피해 상태이상 크기 30~50% 증가 + 스킬 부여 '완벽한 돌풍 (Perfect Squall)']** + **[레오폴드의 갈채 (Leopold's Applause, 수놓은 장갑): "피해가 10% 원소 저항 관통 + 플레이어의 명중이 원소 저항을 최저 -50%까지 관통"]** + **[얼음 화살·얼음 화살촉 (Ice-Tipped Arrows)로 먼저 '냉각'을 건다 — 작성자(ds_lily): "레오폴드의 갈채는 윈드리퍼를 쓸 때만 쓰라"]** → 원래 관통은 적 저항 0%에서 멈춰 마이너스로 내려가지 않는데, 레오폴드의 갈채가 하한을 -50%까지 열어 준다. 윈드리퍼의 '감전된 적 번개 저항·냉각된 적 냉기 저항 무한 관통'과 겹치면, 냉각·감전만 걸린 적에게 냉기·번개 저항이 -50% 취급되어 저항 스택 없이도 사실상 +50% 피해가 된다. 작성자는 고가 활 전까지 쓰는 가성비 조합으로 이 둘을 세트로 묶는다.

### 83. 주문을 쓸 때마다 그 자리에 '시간에 멈춘 모래 분신'이 쌓여, 4개가 차면 한꺼번에 주문을 발사한다 — 시간의 모래 + 시간 속 정지
- 출처: TuskDeluxe "Sands of Time + Shattered Moon Showcase | Oracle WIP Build POE2" (poebuilds.cc, 2026-12-18) https://www.poebuilds.cc/poe2/build/uf8Ur0ggvJ8 / poe2db.tw/kr `The_Sands_of_Time`, `Suspend_in_Time`
- **구조**: **[시간의 모래 (The Sands of Time, 시간 셉터, 1.0 신규): "정신력 70% 감소 · 최근 4초 내 시전한 각기 다른 비-즉시 시전 주문 하나당 시전 속도 (4~6)% 증가 · 점유되지 않은 정신력 10당 주문 피해 10% 증가 · 주문 시전 시 시간 속 정지 발동 · 덧없음 (Transience) 부여"]** + **[시간 속 정지 (Suspend in Time): 주문을 발동시킨 시점에 멈춘 '모래 모방물'을 1.5m 내에 생성(지속 5초·최대 4개) — "모래 모방물이 제한에 도달하면, 모방물이 모두 주문 시전을 완료한 후 사라짐" · 모방물 주문 피해 50% 감폭]** + **[여러 종류의 비-즉시 주문을 번갈아 시전 → 시전 속도 누적·정신력 절감으로 남는 미사용 정신력을 주문 피해로 환전]** → 주문을 하나 시전할 때마다 그 시점이 '시간에 멈춘 분신'으로 복제되어 4개까지 쌓이고, 4개가 차는 순간 분신들이 미뤄 둔 주문을 한꺼번에 터뜨린다. 같은 주문만 쓰면 '각기 다른 주문' 시전 속도 보너스가 안 쌓이므로, 주문을 여러 개 굴리며 분신 한도를 채우는 리듬이 곧 딜이 된다. (작성자 빌드는 이 지팡이와 조각난 달 (Shattered Moon)의 혈월 주문을 겹친다.)

### 84. '무한 지속'이어도 임시 소환수라 한도 증가가 그대로 먹는다 — 검은 눈물의 손 + 소모성 군대 / 언데스 대공 (좀비 인퍼널리스트)
- 출처: GhazzyTV "This is CRAZY for Zombie Minion Builds in PoE2" (YouTube) https://www.youtube.com/watch?v=_9SIlFLrcSM / POE2Fix "PoE 2 Zombie Build 1.0: Hand of Weeping Black Explained" https://www.poe2fix.com/2026/12/poe-2-zombie-build-1-0.html / Mattjestic Life "DAY 1: 1.0 League Start ZOMBIE Infernalist SPEED Leveling Build" (YouTube) https://www.youtube.com/watch?v=2aEYpuMzGOE / poe2db.tw/kr `Hand_of_Weeping_Black`
- **구조**: **[검은 눈물의 손 (Hand of Weeping Black, 덜컹대는 셉터): "혼백 없음(정신력 0) · 좀비 소환이 시신 또는 권능 충전을 소모하지 않음 · 좀비 소환 시 최대 생명력+최대 ES 합의 20% 물리 피해 · 소환된 좀비는 항상 강화 · 좀비 지속시간 무한"]** + **[소모성 군대 (Expendable Army): "임시 소환수 스킬의 최대 소환수 한도 +2 · 소환수 지속시간 20% 증가" — 무한 지속 좀비도 '임시 소환수'라서 한도가 10→12로 늘고, 언데스 대공 (Archon of Undeath)이 터지면 '임시 소환수 한도 100% 증가'로 두 배]** + **[강화 좀비의 이점: 받는 피해 30% 감소·명중 피해 253% 증가·이동 속도 25% 증가(20레벨 기준)]** → 좀비의 '무한 지속'은 영구 소환수로 바뀐 게 아니라 '지속시간이 무한인 임시 소환수'일 뿐이라, 임시 소환수 한도를 올리는 패시브·버프가 전부 적용된다. 그래서 시체·권능 충전 없이(대가는 시전당 최대 생명+ES의 20% 물리 자해) 보스를 만나기 전에 좀비를 한도까지 미리 깔아 두고, 명령 스킬로 언데스 대공·꼬마 인형사 (Puppet Master)를 터뜨려 한도를 두 배로 늘려 더 깔아 두는 '사전 부대 준비'가 성립한다.

### 85. 레벨이 오르면 절로 세지는 냉기 양손검 + 아그나의 송곳니가 세운 '얼음 결정 벽'을 강타로 부순다 — 아그나 + 무기 세트 2 모래 폭발 (나이트)
- 출처: Alkaizer, "[1.0] Alkaizer's Fangs of Agnar SSFHC" (Mobalytics, 2026-12-18 갱신) https://mobalytics.gg/poe-2/profile/alkaizerx/builds/1-0-alkaizer-s-master-at-arms-agnar-ssfhc / poe2note "PoE2 1.0 Agnar Master at Arms Second-Character Starter Complete Guide" (2026-12-16) https://note.com/poe2note/n/nf80259c50505 / poe2db.tw/kr `Agnar`, `Fangs_of_Agnar`
- **구조**: **[아그나 (Agnar, 뱀파이어 롱소드, 양손검·레벨 9): "이 무기 명중은 플레이어 레벨당 냉기 피해 (2~4)~(5~7) 추가 · 생명력 흡수가 물리 피해뿐 아니라 냉기 피해로도 회복 · 동결된 적에게 냉기 저항 50% 관통 · 이동 불가 축적 50~100% 증가 · 스킬 부여 아그나의 송곳니 (Fangs of Agnar)"]** + **[아그나의 송곳니: 좌우로 한 번씩 베어 전방에 송곳니 같은 얼음 결정 벽을 두 개 세우고 → 검에 얼음을 도포해 아래를 강타, 물리 70%→냉기 전환 피해로 범위 내 결정을 파괴 (강타 태그라 강타 연계 패시브 발동)]** + **[무기 세트 1 = 아그나 한 자루(냉기·동결) / 세트 2 = 강한 양손검 + 모래 폭발 (Sandblast) 고정]** → 아그나는 '레벨당 추가 냉기 피해'라 무기를 바꾸지 않아도 레벨만 오르면 피해가 오르고, 냉기 피해로도 생명력을 흡수해 저가 장비에서 생존이 닫힌다. 얼음 결정을 세워 부수는 송곳니가 동결을 유지시켜 '동결된 적 냉기 저항 50% 관통'을 상시로 만들고, 아그나가 못 하는 방어구 파괴·모래 디스크는 세트 2의 양손검 + 모래 폭발이 맡는다.

### 86. 내가 점화할 때마다 내가 피격당하고, 그 피격이 매초 화염 노바·실명을 터뜨린다 — 찬란한 슬픔 + 화염꽃 + 맹렬한 섬광 (리추얼리스트)
- 출처: KallTorak, "Radiant Grief Is Now a 0 Button Build | PoE 2 Ritualist Update" (YouTube, 2026-12-17) https://www.youtube.com/watch?v=kBviEuXiNhU / poe2db.tw/kr `Radiant_Grief`, `Fireflower`, `Blazing_Glare`, `Solerais_Radiance`, `Molten_Carapace`
- **구조**: **[찬란한 슬픔 (Radiant Grief, 레이스 두건): 부여 스킬 '광휘 (Radiance)'가 시야 반경 안의 적을 매초 점화]** + **[화염꽃 (Fireflower, 태양의 목걸이): "적 점화 시 100 화염 피해를 받음" + 모든 화염 스킬 레벨 +(1~4), 1.0 리추얼리스트는 +7까지]** + **[맹렬한 섬광 (Blazing Glare, 솔레라이의 광휘 부여 스킬): "명중 당하면 타오르는 복수의 폭발을 방출하여 주문 화염 피해 + 명중 당한 적을 실명 (재사용 대기시간 1초 · 피격 시 발동)"]** → 광휘가 매초 무언가를 점화하면 화염꽃이 나에게 100 화염 피해를 주고, 그 '피격'이 맹렬한 섬광을 발동시켜 1초마다 화염 노바가 터지며 주변을 실명시킨다. 실명시킨 적에게는 솔레라이의 광휘의 "실명된 대상에게 점화 피해 80~100% 빠르게"가 상시로 켜지고, 화염꽃의 자해로 붙는 점화는 녹아내린 갑각 (Molten Carapace: 점화 상태일 때 방어도 50%·최대 화염 저항 +2%)으로 방어한다. 작성자(KallTorak)는 이 업데이트로 잉시네이트·저주 시전을 다 빼고 버튼 0개의 빌드가 됐다고 한다.

### 87. '영광 보존 40%' 한손 철퇴 두 자루로 일식(Eclipse)을 거의 상시로 돌린다 — 일식 + 룬 아버지의 합금 철퇴 세트 (인필트레이터)
- 출처: Peuget2, "[1.0] ONE BUTTON Whirling Blades - League Start to Endgame" (Mobalytics, 2026-12-21 갱신) https://mobalytics.gg/poe-2/builds/pueget2-shadow-league-starter · YouTube "1 Button Shadow Build! New Eclipse Tech and EXPLOSIONS! - Deleting T16 Bosses | Path of Exile 2 1.0" (2026-12-15) https://www.youtube.com/watch?v=n31Glv3786w / ConquestCapped "PoE 2 Eclipse Dagger Chayula Build (1.0)" (2026-12-16) https://conquestcapped.com/guides/path-of-exile-2/eclipse-chayula-build/ / poe2db.tw/kr `Eclipse`, `The_Runefathers_Alloy`
- **구조**: **[일식 (Eclipse, 등급 13): 영광 100을 소모해 발동 — 지속 중 "모든 공격이 은신 상태로 판정되고 그림자는 만료되지 않지만", 어둠이 가속하며 타다 고갈되면 끝남]** + **[무기 세트 2에 '스킬 사용 시 40%의 영광 보존 확률 (60~75)%'이 붙은 저렙 한손 철퇴 두 자루 — 룬 아버지의 합금 (The Runefather's Alloy)으로 어픽스 부여]** + **[두 자루 확률 합이 100%를 넘으므로 일식 시전 직후 40%의 영광이 남는다]** → 일식이 끝나면 어둠을 100만큼 다시 채워 영광 100을 만들어야 했는데, 일식 자체에 40%만 남겨 두면 어둠 생성 스킬 몇 번으로 바로 다시 발동할 수 있다. 작성자(Peuget2)는 일식만 무기 세트 2에 두고, 평소엔 세트 1 단검을 쓰며, 세트 2 철퇴는 힘 요구치가 낮은 저렙 베이스로 사서 합금만 바르라고 강조한다(높은 힘 요구치 철퇴는 못 낀다).

### 88. 무기 피해를 아예 안 받는 플라스크 투척이 1.0에서 계수 4배가 되자, '점화된 적에게 미니 플라스크'가 본체 딜이 된다 — 폭발성 혼합물 + 화염꽃 (패스파인더)
- 출처: poe2builds.wiki "Explosive Concoction Pathfinder – PoE2 Build Guide" (Checked for Patch 1.0.0 · Updated 2026-12-14) https://poe2builds.wiki/builds/ranger/explosive-concoction-pathfinder/ / poe2db.tw/kr `Explosive_Concoction`, `Fireflower`, `Wildfire`
- **구조**: **[폭발성 혼합물 (Explosive Concoction, '혼합물 조제 (Brew Concoction)'로 해금): 마나 플라스크 충전 5를 소모해 폭발하는 플라스크를 던지는 비무장 공격 — 1.0에서 공격 피해 계수가 기본 수치의 (100→408)%로 오르고 폭발 반경 2m · "주변의 점화된 적에게 추가로 작은 플라스크를 던짐" · 유발하는 인화성 강도 100% 증폭 · "이 피해는 비무장 피해에 기반하지 않으므로 비무장 공격으로 간주되지 않음"]** + **[화염꽃 (Fireflower, 태양의 목걸이): 적을 점화할 때마다 100 화염 피해를 받음 — 자해를 안고 모든 화염 스킬 레벨 +(1~4)를 챙긴다]** + **[지속 가능 영업 (Sustainable Practices)·탈출 전략 (Escape Strategy): 플라스크를 돌리는 동안 회피도 100% 증가를 유지해 화염꽃의 자해 부담을 흡수]** → 무기 기본 피해와 무관한 스킬이라 '혼합물 조제' 하나만 뚫으면 무기 교체 없이 캠페인이 굴러가고, 먼저 점화시킨 적에게만 미니 플라스크가 추가로 날아가는 구조라 '점화 → 폭발성 혼합물' 순서 자체가 딜 증폭이 된다. 작성자들은 도깨비불 (Wildfire) 보조로 점화를 옆으로 번지게 해 원거리 무리까지 정리한다.

### 89. 시야 반경에 들어오는 순간 출혈이 격화되고, 시체가 딱정벌레로 부화해 방어구를 부순다 — 딱정벌레 이빨 (출혈 천공 마스터 앳 암스)
- 출처: P4wnyhof, "Bleed Perforate Master at Arms: PoE 2 1.0 build" (PoExile 정리, 1.0) https://poexile.com/builds/cyclone-master-at-arms-p4wnyhof/ / vtomes "PoE 2 1.0 Meta Builds" (2026-12-13) https://vtomes.com/poe2/guides/1-0-meta-builds/ / poe2db.tw/kr `Beetlebite`, `Beetle_Swarm`
- **구조**: **[딱정벌레 이빨 (Beetlebite, 실타래 신발·레벨 16): "접근 거리에 들어오는 적에게 적용되는 출혈 가중 (Aggravate Bleeding)" + "명중 시 50%의 확률로 출혈 중인 적을 밀어냄" + 스킬 부여 딱정벌레 무리 (Beetle Swarm)]** + **[딱정벌레 무리 (Beetle Swarm): 별도 조작 없이 딱정벌레 소환수를 2초마다 소환(최대 6~10마리) · 접근 범위의 시신을 1.2초마다 소모해 시신 하나당 2마리 추가 소환 — 딱정벌레는 적에게 달려들어 폭발하며 방어구를 파괴 (재사용 대기시간 회복 속도가 소환·시신 소모 빈도에도 적용)]** + **[출혈 천공 (Perforate) 베기: 출혈을 깔고 밀쳐내기로 적을 시야 밖으로 보내지 않으면서 출혈을 유지]** → 내가 출혈을 새로 거는 게 아니라도, 적이 내 접근 범위에 '들어오는 것'만으로 출혈이 격화된다. 게다가 내가 적을 죽여 남긴 시체가 그대로 딱정벌레가 되어 방어구를 부수므로, 출혈 물리 빌드가 부족한 '방어구 파괴'를 신발 하나로 보충한다. 작성자(P4wnyhof)는 보스전에서 출혈을 다시 걸고 쓴 뒤 렌딩 대시로 회수하는 순환에 이 신발의 딱정벌레를 얹는다.

### 90. 무기를 벗는 것이 곧 무기 업그레이드가 된다 — 공허의 손아귀 기술 (빈손 몽크 인보커)
- 출처: Spud the King, "PoE2 Ice Strike Invoker Build – Hollow Palm Leveling" (poe2builds.net, 1.0.0b Hotfix 2 · 2026-12-16) https://poe2builds.net/ice-strike-invoker-build / Rynze (9SKY 정리), "Glacial Cascade Monk Leveling Guide (PoE2 1.0): Act 1 to Atlas with Hollow Palm" (2026-12-14) https://ninthskygames.com/en/poe2/guides/glacial-cascade-monk / poe2db.tw/kr `Hollow_Palm_Technique`
- **구조**: **[공허의 손아귀 기술 (Hollow Palm Technique, 몽크 키스톤): 두 손 슬롯을 비운 채 몽크 지팡이 스킬을 쓸 수 있음 — 피해는 무기 기본 피해가 아니라 '근접 스킬 레벨'에서 나온다]** + **[같은 키스톤의 환산: "장착한 방어구의 아이템 회피도 75당 공격 속도 1% 증폭 · 장착한 방어구의 아이템 에너지 보호막 10당 기본 치명타 확률 +0.1%" — 캐릭터 시트 수치가 아니라 방어구에 찍힌 '아이템 수치' 기준]** + **[그래서 무기 쇼핑을 멈추고 '근접 스킬 +2'가 붙는 장갑·목걸이와 '아이템 회피·ES가 높은 방어구'를 산다]** → 보통은 무기를 갈아치워 딜을 올리는데, 이 키스톤을 켜면 방어구 업그레이드가 곧 공격 속도·치명타 업그레이드가 된다. 작성자들은 Act 1 끝에 지팡이를 벗자마자 딜이 크게 오르고, Act 4 이후 좋은 지팡이가 나오면(같은 장비로 10% 이내라면) 키스톤을 환불해 다시 지팡이로 돌아간다고 정리한다.

### 91. '부패'라는 저금통을 매초 쌓고, 영혼 추출로 한 번에 꺼내 보스딜로 바꾼다 — 영혼 추출 + 부패 (ED/역병 리치)
- 출처: Volta's Grimoire, "The Lich That Refuses to Die: ED Contagion League Starter | PoE2 1.0" (DEADRABB1T 빌드, pobarchives, 2026-12-17 갱신) https://pobarchives.com/build/QV8dBTRC / DEADRABB1T, "[1.0] ED Contagion Infernalist League Starter (Level 1 to Endgame)" (Mobalytics, 2026-12-11) https://mobalytics.gg/poe-2/builds/edc-blackflame-infernalist-league-starter-to-endgame / poe2db.tw/kr `Soul_Extraction`
- **구조**: **[영혼 추출 (Soul Extraction, 1.0 신규 카오스 주문·등급 11): 앞의 적 영혼을 채널로 뽑아 카오스 피해 — "대상의 부패 (Decay)를 제거하면 막대하게 증가된 피해" (레벨 20: 기본 초당 151.6, 부패 보유 시 초당 1,516 추가)]** + **[1.0에서 부패는 피해가 아니라 '비-피해 디버프' — 역병 (Contagion)·정수 흡수 (Essence Drain)·신성한 의식 (Profane Ritual)·썩은 저주 (Decaying Hex)가 초당 쌓기만 하고, 영혼 추출(Soul Extraction)·소울렌드 (Soulrend)만 이를 먹어 피해로 바꾼다]** + **[보스전 순환: 원한 (Despair) → 어둠의 허수아비 → 정수 흡수 → 역병 → 영혼 추출 채널 → 정수 흡수 갱신]** → 부패를 '미리 쌓아 둔 보스 전용 탄약'으로 쓰는 셈이다. 작성자(Volta 정리)는 '영혼 추출은 Act 4 이후 보스 마무리용, 그 전에는 뼈 폭풍으로 대신'이라고 안내한다.

### 92. 던지는 사이에 뛴 거리가 곧 탄약이 된다 — 번개 창 + 전압 보조 (아마존)
- 출처: poe2builds.wiki "Lightning Spear Amazon – PoE2 Build Guide" (Checked for Patch 1.0.0 · Updated 2026-12-14) https://poe2builds.wiki/builds/huntress/lightning-spear-amazon/ / Dads of Exile "Support gem changes in PoE 2 1.0" (Volt 강화) https://dadsofexile.com/1-0/supports / poe2db.tw/kr `Lightning_Spear`, `Volt`
- **구조**: **[전압 (Volt, 보조 등급 2·직접 사용하는 투사체 공격 전용, 1.0 강화): "이동하는 동안 보조 대상 스킬이 이동한 거리 1m당 전도성 충전 4를 최대 40까지 획득 → 사용 시 전부 소모해 소모한 충전 하나당 피해의 1%를 추가 번개 피해로 얻고, 40개 모아 쓰면 연쇄 1회 추가"]** + **[번개 창 (Lightning Spear, 창·등급 3): 적중 시 폭발하며 넓은 범위에 2차 벼락 투사체를 발사 — 가능하면 격분 충전을 소모해 투사체를 여러 개로 분열]** + **[그래서 '서서 난사'가 아니라 투척 사이에 약 10m를 뛰어야 전도성 충전 40이 차서 연쇄 1회·추가 번개 피해 40%가 붙는다]** → 이동 속도가 곧 화력으로 환산된다. 작성자(Crouching_Tuna·Opulent Exile 정리)는 "전압의 40 전하 보너스를 받으려면 던지고 던지기 사이에 10m 정도를 움직이라고, 제자리 연사는 이득이 없다"고 짚는다.

### 93. 한 번 터지고 끝날 덫을 토템이 2.5초마다(쿨회복 적용) 전부 다시 무장시켜 계속 터뜨린다 — 이자로의 프로토타입 + 위해 요소 (인필트레이터)
- 출처: Palsteron, "My PoE 2 Shadow Leaguestart Plans for Patch 1.0" (YouTube, 2026-12-10) https://www.youtube.com/watch?v=qxH1Yp_a9Vw / Allie, "[1.0] Allie's Spacebar Only Str Stacking Autobomber Infiltrator" (Mobalytics, 1.0 CoW, 2026-12-19 갱신) https://mobalytics.gg/poe-2/builds/allie-s-trapper-starting-guide / P4wnyhof, "The Infiltrator Fixes the Shadow's Biggest Problems" (2026-12-02) https://www.youtube.com/watch?v=PS4e3-JXwH0 / poe2db.tw/kr `Izaros_Prototype`, `Spearfield`, `Trail_of_Caltrops`, `Rearm_II`
- **구조**: **[이자로의 프로토타입 (Izaro's Prototype, 인필트레이터 '대도둑(The Grand Heist)' 보상 스킬): 토템을 세워 플레이어의 위해 요소(Hazard)를 정지시켜 적이 발동하지 못하게 하고, "주기적으로 파동을 방출해 위해 요소들을 발동시키고 재무장" — 파동 2.5초마다·반경 4m·"재사용 대기시간 회복 속도 속성이 파동 빈도에도 적용"(대가: 기폭된 위해 요소가 주는 피해 30% 감폭)]** + **[위해 요소로 분류되는 것들: 덫 전반(동결의 덫·뇌진탕 덫·집속 덫·전기 처형 덫), 창의 지대 (Spearfield, 창 지대 10초·최대 70개), 마름쇠의 발자취 (Trail of Caltrops, 구르기마다 마름쇠 살포), 도전의 룬 계열까지 포함]** + **[전문적인 계획 (Expert Planning, 인필트레이터): 재사용 대기시간 회복 속도 30% 증가 + "재사용 대기시간이 있는 비-즉시 시전 스킬의 재사용 횟수 +1" → 파동 빈도도 함께 빨라짐]** → 덫의 '충전이 없으면 못 쓴다'는 제약이 통째로 사라지고, 한 번 깔아 둔 덫이 파동마다 다시 무장해 반복 폭발한다. 토템을 겹쳐 세우면 한 파동에 모든 위해 요소가 각 토템만큼 중복 발동하고(작성자 P4wnyhof: 창의 지대까지 전부 게임), 덫에 붙는 **재무장 II (Rearm II, 보조 등급 5): 위해 요소가 발동 잠시 후 35% 확률로 스스로 재무장**까지 겹치면 덫을 거의 다시 안 던져도 된다.

### 94. 카오스 피해가 점화를 걸게 만들고, '동결 소모'로 그 점화를 2~4배로 불린다 — 자애(혼돈의 화신) + 서리화염 + 위축되는 분해 제거 (차율라 수도사)
- 출처: Moxsy, "1-SHOT THE SCREEN! Updated Decay Stacking Monk! // Path of Exile 2 1.0 Acolyte of Chayula" (YouTube, 2026-12-17) https://www.youtube.com/watch?v=8ZF6JhzVwTw / Kami-labs 정리 (2026-12-13) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-moine-decay-stacking-chayula-saison-1-0/ / POE2Fix "PoE 2 Decay Stacking Monk Build: Chayula Herald Guide" (2026-12-17) https://www.poe2fix.com/2026/12/poe-2-decay-stacking-chayula-monk-build.html / poe2db.tw/kr `Benevolence`, `Chaos_Incarnate`, `Frostfire`, `Withering_Disintegration`, `Redbeak`
- **구조**: **[자애 (Benevolence, 지휘관 검·무기 세트 2): 키스톤 혼돈의 화신 (Chaos Incarnate) 부여 — "공격 피해의 100%가 카오스로 전환 · 카오스 피해가 인화성 및 점화 강도에 반영 · 카오스로 유발된 점화가 화염 피해 대신 카오스 피해를 줌"]** + **[서리화염 (Frostfire, 보조 등급 3): "보조 대상 스킬이 동결된 대상을 점화할 때 동결을 완전히 소모해 점화 효과 향상 — 동결 상태 대상에게 유발하는 점화 강도 25% 증폭 · 소모한 동결 하나당 추가 증폭"과 "동결 또는 점화를 소모하는 스킬에는 적용되지 않음"]** + **[겨울의 추위 (Winter's Bite, 유리 단도·세트 1): 최초 일격 시 대상 동결 → 차율라의 전령 (Herald of Chayula) 폭발이 이 동결을 소모하며 점화로 전환]** + **[위축되는 분해 (Withering Disintegration) 키스톤을 빼야 한다 — "플레이어가 지속 피해를 주지 않음"이 점화까지 막는다(작성자: 가장 흔한 실수)]** → 원래 차율라의 전령 폭발은 카오스라 점화를 못 걸었는데, 세트 2의 자애가 '카오스 피해가 점화에 기여 + 점화가 카오스 피해'로 바꿔 폭발이 그대로 카오스 점화를 남긴다. 얼어붙은 적에게 폭발이 꽂히는 순간 서리화염이 남은 동결 횟수를 전부 먹어 일반 50%·희귀 75%·고유 100%로 점화를 증폭하므로, '얼리기(세트 1) → 폭발+카오스 점화(세트 2)'가 한 사이클로 묶인다. 셋 1의 +2 공격 스킬 레벨 단도는 부패 적립량만 올리고(153 vs 121), 폭발 피해는 레벨과 무관하게 부패 1당 카오스 1이므로 레벨 투자는 세트 1에만, 피해 증폭(붉은 부리 Redbeak: 낮은 생명력일 때 피해 100% 증가, "20초 이내 낮은 생명력에 도달했으면 낮은 생명력으로 간주")은 세트 2에만 몰아준다.

### 95. 카오스 유령이 얼음을 만들게 하는 셉터 — 죽음의 손길 + 얼음의 심장 (바인드 스펙터 인퍼널리스트)
- 출처: LugoHQ, "PoE 2 1.0 | Chaos Zealot & Vaal Guard Spectre Build | Early Endgame Guide" (YouTube, 2026-12-13) https://www.youtube.com/watch?v=pYXA_AS2A0M / poebuilds.cc 빌드 정리 https://www.poebuilds.cc/poe2/build/pYXA_AS2A0M / poe2db.tw/kr `Deaths_Hand`, `Heart_of_Ice`
- **구조**: **[죽음의 손길 (Death's Hand, 움켜쥔 셉터): 스킬 부여 '얼음의 심장 (Heart of Ice)' + "플레이어의 소환수가 주는 모든 피해가 동결 축적에 반영" + "소환수 부활 시 플레이어·소환수가 10초 동안 불경한 힘 획득" + 소환수 부활 속도 (15~25)% 가속]** + **[얼음의 심장 (Heart of Ice): 접근해 있는 모든 적을 냉각 + "접근해 있는 적들의 동결 한계치 (10~20)% 감폭" + 냉기 피해를 주는 것처럼 냉각]** + **[카오스 질럿 (Chaos Zealot)·바알 가드 등 냉기가 아닌 번개·카오스 중심 스펙터]** → 원래 동결 축적에는 냉기 피해만 기여해서 번개·카오스 스펙터는 아무리 때려도 얼리지 못했는데, 이 셉터 한 줄로 소환수의 '모든 피해'가 동결 축적에 반영된다. 여기에 얼음의 심장 오라가 주변을 항상 냉각시키고 적 동결 한계치를 10~20% 깎아, 냉기 스펙터가 아니어도 화면이 통째로 얼어붙는다. 소환수가 다시 살아날 때마다 나와 소환수 모두 불경한 힘(모든 피해 30% 추가 카오스)을 받으므로, 소환수 부활 속도를 올리는 것만으로 딜 버프가 상시로 갱신된다.

### 96. 종은 10대 맞으면 부서지는 게 규칙인데, 이 육척봉의 명중은 그 횟수에 카운트되지 않는다 — 아코의 대답 + 폭풍의 종 (마셜 아티스트)
- 출처: SnooBAE85, "[PoE2 1.0] Ancestral Shadow Bells Martial Artist - FULL GUIDE (and my league starter)" (YouTube) https://www.youtube.com/watch?v=2oCbRvTShaU / Mobalytics (1.0 CoW, 2026-12-17 갱신) https://mobalytics.gg/poe-2/builds/ancestral-shadow-bells-martial-artist / ConquestCapped "PoE 2 Martial Artist Build (1.0): Poison Daggers and Bells" (2026-12-13) https://conquestcapped.com/guides/path-of-exile-2/ancestral-martial-artist-build/ / poe2db.tw/kr `Akos_Answer`, `Tempest_Bell`
- **구조**: **[아코의 대답 (Ako's Answer, 방벽 육척봉·레벨 37): "종을 생성하는 타격 스킬이 선대의 힘으로 증폭 · 종을 생성하는 스킬의 제한 +2 · 플레이어가 만드는 종이 원소 상태 이상에 면역 · 이 무기 명중은 종이 파괴되는 명중 횟수에 반영되지 않음" + 모든 근접 스킬 레벨 +(1~3)·기절 축적 50]** + **[폭풍의 종 (Tempest Bell, 등급 3): 종 1~3개 제한·지속 6초·"종이 10회 명중 후 파괴됨"·충격 피해 122~408%·충격파 54~119% — 타격 스킬이라 선대의 힘으로 증폭 가능(보통은 보조 젬 하나를 내주고 3초 내부 쿨다운을 감수)]** + **[한 셋은 단검 은신 스킬, 다른 셋은 이 육척봉으로 굴리는 교차 연계 (전직 '무예 달인'이 무기 세트를 건너 연계를 공유) → 어느 세트로 때려도 종에 명중이 꽂히고, 단검 은신 스킬 '그림자 돌격 (Shadow Assault)'·'밤의 칼날 (Blade of Night)'이 한 번에 수십 대를 꽂는다]** → 종의 '10회 명중 후 파괴'는 초당 100대가 넘는 다단 타격 빌드에 맞춘 제한인데, 아코의 대답이 종을 칠 때만은 그 카운트를 지워 버려 6초 만료까지 종이 부서지지 않는다. 게다가 제한 +2로 동시에 3개까지, 선대의 힘이 자동으로 걸려 지원 소켓을 하나 빈다. 작성자(SnooBAE85)는 폭풍의 종·그림자 돌격을 번갈아 쓰는 두 버튼으로 보스 단일에서 초당 100대 이상의 공격이 나간다고 정리한다.

### 97. 무기 세트 2에서 쓴 징표·버프는 '그 세트의 지속시간'으로 굳어 세트 1로 돌아가도 유지된다 — 무기 세트 스냅샷 + 동결의 징표·정신력 젬 분리 (위치헌터)
- 출처: Pohx, "POE2 - 1.0 | Weapon Swapping Explained for new players" (YouTube, 2026-12-10) https://www.youtube.com/watch?v=IUxFmwgl79Y / Pohx, "[1.0] Pohx's Permafrost SSF Witchhunter" (Mobalytics, 1.0) https://mobalytics.gg/poe-2/builds/pohx-shatter-tactician / poe2wiki "Weapon set" (2026-12-14) https://www.poe2wiki.net/index.php?title=Weapon_set_passive_skill_points / poe2db.tw/kr `Freezing_Mark`, `Shard_Scavenger`, `Berserk`
- **구조**: **[무기 세트 규칙: "스킬 수정치(피해·지속시간·재사용 대기시간 등)는 스킬을 사용하는 순간 스냅샷된다" — 무기 한 자루를 양 세트에 고정(우클릭)하고 스킬에 세트를 배정하면 수동 스왑 없이 패시브 트리만 두 벌로 나눠 쓸 수 있다]** + **[동결의 징표 (Freezing Mark, 징표 지속 8초·버프 10초)를 지속시간 투자를 전부 몰아넣은 세트 2에 배정 → 표식과 버프가 약 10초 대신 18초로 늘어난다(작성자 Pohx)]** + **[정신력 젬도 세트별로 분리: 파편 청소부 (Shard Scavenger, 동결·감전·점화·방어구 완전파괴 소모 시 석궁 자동 재장전·유탄 재사용 횟수 회복)는 빙결을 실제로 먹는 분할 탄환 세트 2에만, 광폭 (Berserk)은 "격노를 잃지 않는 동안 격노 하나당 1초마다 생명력 0.1% 상실" 디젠 버프라 쓰지 않는 세트 2에만 둔다]** → 같은 스킬을 쓰면서도 '지속시간·버프가 유지되는 시간'과 '정신력 예산'을 서로 다른 세트에 배정해, 지속시간 투자와 피해 투자가 한 트리에서 자리를 다투지 않는다. 작성자(Pohx)는 이 구분으로 얼음창(파편)은 속도·재장전, 분할 탄환은 순수 피해 트리로 나눠 쓰며, 표식이 활성화된 동안에는 무기 세트를 바꿔도 늘어난 지속시간이 그대로 남는다고 정리한다.

### 98. 적의 '위세(Power)'를 두 배로 부풀려 보스 한 방 배율을 두 배로 만드는 보스용 무기 세트 — 역류(타살리오의 돌진) + 적검단 깃발 (마스터 앳 암스)
- 출처: Mordarim, "S-TIER CROSSBOW Duelist IS BUSTED! League Starter DELETES Everything - Winters Artillery Build" (Mobalytics 1.0 CoW, 2026-12-18 갱신) https://mobalytics.gg/poe-2/builds/mordarim-duelist-crossbow-league-starter / YouTube "S-Tier CROSSBOW Duelist Act 1 to Act 6 DELETS EVERYTHING!" https://www.youtube.com/watch?v=poi5Ui3TwwM / poe2db.tw/kr `Riptide`, `Tasalios_Charge`, `Redblade_Banner`
- **구조**: **[역류 (Riptide, 바다유리 창·1.0 신규): 스킬 부여 '타살리오의 돌진 (Tasalio's Charge)' — 동결된 적에게 달려들어 동결을 소모하며 내파(끌어모으기) 후 냉기 폭발, "대상의 위세 하나당 폭발이 주는 피해 3% 증폭"·이동 거리에 따라 최대 100% 증폭]** + **[적검단 깃발 (Redblade Banner, 전령 거대 방패): "접근해 있는 적들의 위세 2배" + 함성이 위세를 20 이상 계산하면 적검단의 흉포함 획득]** + **[그래서 타살리오의 돌진과 적검단 깃발을 같은 무기 세트 2에 묶는다(세트 1은 석궁으로 평타·맵핑)]** → 타살리오의 돌진은 위세 20짜리 보스에게 기본 60% 증폭밖에 주지 못하는데, 적검단 깃발이 배후에서 위세를 2배(40)로 만들면 같은 보스를 120% 증폭으로 때린다 — 작성자 Mordarim은 "위세 2배가 그대로 추가 배율"이라고 설명하며, 보스전 단일 딜을 보스용 세트의 타살리오의 돌진으로, 맵핑은 석궁의 얼음창(파편)으로 나눠 쓰는 구성을 쓴다. 위세에만 비례하는 스킬이라 무기 피해를 맞춘 창이 아니라 '스킬 레벨 높은 역류'를 사는 것이 중요하고, 석궁 피해 수정치는 창에 전혀 적용되지 않으므로 무기 세트 패시브도 셋트별로 따로 찍는다.

### 99. 강타가 위해 요소를 만들고, 위해 요소가 화살침 덫을 부르고, 덫과 강타가 모두 '힘 스태킹 폭발'을 부른다 — 가시나무 강타 + 화살침 덫 + 브루투스의 리드 스프링클러 (인필트레이터)
- 출처: Allie, "[1.0] Allie's Spacebar Only Str Stacking Autobomber Infiltrator" (Mobalytics, 1.0 CoW, 2026-12-19 갱신) https://mobalytics.gg/poe-2/builds/allie-s-trapper-starting-guide / Allie, "PoE 2 | The Coolest Autobomber Concept I've Ever Made - Strength Stacking Brutus Infiltrator Theory" (YouTube, 2026-12-06) https://www.youtube.com/watch?v=CZvr4mybgBU / poebuilds.cc Allie 팩록 https://www.poebuilds.cc/poe2/author/allie / poe2db.tw/kr `Brambleslam`, `Dart_Traps`, `Brutus_Lead_Sprinkler`, `Molten_Shower`, `Thunderstep`, `Thunderous_Impact`, `Trail_of_Caltrops`
- **구조**: **[가시나무 강타 (Brambleslam, 보조 등급 5 — 강타 스킬이 위해 요소인 가시나무를 발동)를 도약 강타 (Leap Slam)에 물림]** + **[인필트레이터 '대도둑 → 영주의 미궁 (The Lord's Labyrinth)'이 주는 화살침 덫 (Dart Traps): "플레이어의 위해 요소가 활성화될 때마다 이 스킬이 발동"하여 십자로 화살침 발사(0.3초 쿨·6회 충전)]** + **[브루투스의 리드 스프링클러 (Brutus' Lead Sprinkler, 모닝스타): "이 무기로 명중 시 힘 25당 5% 확률로 녹아내린 소나기 발동" — 힘 500이면 확률 100% + 힘 25당 화염 피해 5~10 추가] + [녹아내린 소나기 (Molten Shower): 명중한 적에게서 용암 투사체를 쏴 주변에 폭발 (물리 80%→화염 전환·0.25초 쿨)]** + **[우레걸음 (Thunderstep) 장화: "공중으로 도약하는 스킬이 착지 시 천둥 같은 충격 발동" — 천둥 같은 충격 (Thunderous Impact)도 강타 태그라 여기에 가시나무 강타를 또 물려 강타 한 번에 가시나무 2배]** → 도약 강타 → 가시나무(위해 요소) 생성 → 화살침 덫 자동 발동 → 화살침 명중 → 리드 스프링클러가 녹아내린 소나기 발동. 여기서 발을 굴리면 리드 스프링클러와 녹아내린 소나기의 모든 명중이 다시 위해 요소·강타로 이어지는 사슬이 돌고, 힘 한 스탯이 리드 스프링클러의 추가 화염·녹아내린 소나기 발동 확률을 동시에 키운다. 최종형은 마름쇠의 발자취 (Trail of Caltrops, 구르기마다 마름쇠 살포 — 위해 요소)만 깔고 구르기만 해도 같은 사슬이 돌아간다(작성자 표현 'Spacebar only').

### 100. 6초마다 증폭되는 회오리바람 + 8초 지속 맹공 → 증폭 주기가 맹공 지속시간보다 짧아 맹공이 영원히 꺼지지 않는다 — 무기 숙련: 결의 + 전투를 위하여 (마스터 앳 암스)
- 출처: Warlug, "PoE 2 Master at Arms LEVELING Build Guide Day 2 UPDATE - 1.0 Duelist!" (YouTube, 2026-12-12) https://www.youtube.com/watch?v=cXF9KrOWWgM / Mobalytics (2026-12-15 갱신) https://mobalytics.gg/poe-2/profile/warlug/builds/duelist-cyclone-leveling-guide / Kami-labs 정리 (2026-12-15) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-duelliste-cyclone-master-at-arms-leveling-saison-1-0/ / poe2db.tw/kr `For_Battle`, `Master_at_Arms`
- **구조**: **[다재다능한 대가 (Manifold Master, 마스터 앳 암스): "무기 세트 하나당 비용 없이 무기 숙련 1개 선택" → 회오리바람을 쓰는 세트 1에 무기 숙련: 결의 (Weapon Mastery: Determination) — "6초에 1번씩 플레이어의 타격이 흡혈귀의 힘으로 증폭됨"]** + **[흡혈귀의 힘으로 증폭된 스킬도 '증폭된 스킬 (Boosted Skill)'로 취급되어, 1.0 신규 노터블 전투를 위하여 (For Battle): "증폭된 스킬로 최후의 일격 시 8초 동안 맹공 획득"]** + **[맹공 (Onslaught): 스킬 속도 20% 증가·이동 속도 10% 증가]** → 증폭 주기 6초가 맹공 지속 8초보다 짧아서, 처치가 이어지는 한 맹공이 떨어지지 않는다. 회오리바람은 이동 속도 페널티가 큰 스킬이라 못 쓰기 전에 맹공의 스킬 속도·이동 속도가 플러스가 되는 셈이고, 다른 증폭(선대의 힘 등)이 없는 빌드에서도 '1.0에 새로 생긴 전투를 위하여'와 '무기 숙련: 결의' 두 부품만으로 영구 버프가 닫힌다. 작성자 Warlug는 이 루프를 "사이클론은 6초마다 증폭되고 맹공은 8초 지속하는데, 이 루프는 무한"이라고 정리한다.

### 101. 여진 확률을 100% 밖으로 밀어 한 번의 강타가 같은 피해로 여러 번 '반복'된다 — 여진 확률 스태킹 + 피의 대가 추가 물리 피해 (타이탄)
- 출처: Carnarius, "[1.0] Behemoth - Aftershock/Armour Stacking Titan" (Mobalytics 1.0 CoW, 2026-12-19 갱신) https://mobalytics.gg/poe-2/builds/carnarius-behemoth-aftershock-armour-stacking-titan / poe2db.tw/kr `Blood_Price`, `Xophs_Blood`, `Hulking_Form`, `Earthshatter`
- **구조**: **[1.0 여진(Aftershock) 규칙: 여진 확률은 100%를 넘길 수 있고, 확률이 넘친 만큼 한 번의 강타가 그 자리에서 같은 피해의 여진을 추가로 '반복'해 일으킨다]** + **[피의 대가 (Blood Price, 흉악한 대헬름·1.0 리워크): "공격이 생명력 소모의 (15~20)%와 동일한 추가 물리 피해 획득 · 혈마법 · 접근해 있는 적들이 최소 10%의 생명력 점유" + 생명력 최대치 +(180~220)]** + **[근접 스킬 레벨을 올리면 스킬의 생명력 소모(비용)도 올라가서 그만큼 추가 물리 피해가 커지므로, 양손 철퇴를 쌍수로 들어 양 무기 모두에 +근접 스킬 레벨을 챙긴다]** → 여진 확률을 100% 초과로 스태킹하면 지진(Earthshatter) 같은 강타 한 번이 본체 타격과 꼭 같은 피해의 여진을 여러 번 겹쳐 터뜨리는 곱연산이 된다. 여기에 '스킬 비용'을 공격력으로 바꿔 주는 피의 대가가 붙어, 스킬 레벨을 올릴수록 여진의 원본 피해와 추가 물리 피해가 동시에 커진다. 방어적으로는 1.0에서 '받는 모든 피해의 20%를 화염으로 전환'하는 조프의 피 (Xoph's Blood)와 방어도가 원소 피해에도 적용되는 키스톤을 겹쳐 방어도를 원소까지 늘린다.

### 102. 어쌔신이 동전으로 택티션의 노드를 '물리 피해 전체'로 도둑질해 온다 — 프로스페로의 칼날 + 프로스페로의 동전 두 줄 (어쌔신)
- 출처: MasterT, "[1.0] MasterT's BURNING ECLIPSE Assassin League Start Guide" (Mobalytics 1.0 CoW, 2026-12-19 갱신) https://mobalytics.gg/poe-2/profile/mastert/builds/my-build / ZiggyD Shadow Dagger Assassin 정리 (Kami-labs, 2026-12-13) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-ombre-dagues-assassin-saison-1-0/ / PoE2 Build Navi "PoE2 Pinning Eclipse Assassin Build" (2026-12-20) https://poe2-build-navi-jp.github.io/en/builds/shadow/pinning-eclipse-assassin/ / poe2db.tw/kr `Assassin`, `Prosperos_Blade`, `Prosperos_Coin`
- **구조**: **[프로스페로의 칼날 (Prospero's Blade, 어쌔신 전직 노드): "보스 처치 시 프로스페로의 동전이 떨어짐 · 프로스페로의 동전 최대 2개 장착 가능" — 동전은 타락된 상태로 떨어지고 접두 1줄+접미 1줄이 붙으며 재굴림 불가]** + **[동전 접미어 두 줄: "물리 피해가 고정 유발" + "고정된 적이 행동을 할 수 없음" — 원래는 택티션의 노터블 '우리가 원하는 그 위치 (Right Where We Want Them): 투사체 피해가 고정 축적 · 고정된 적이 행동을 할 수 없음'이었는데, 동전에서는 '투사체 피해'가 '물리 피해' 통째로 바뀜]** + **[둘은 서로 다른 접미어라 한 동전에 담을 수 없어 두 동전에 나눠 단다] + [일식 (Eclipse, 지속 중 모든 공격이 은신 판정·그림자 유지)과 그림자 분신 (Shade)이 같이 때린다]** → 어쌔신이 다른 직업의 노드를 물건으로 빌려와 '모든 물리 피해가 고정을 쌓는다'는 규칙을 만들어 버린다. 활이 아니어도 탈 수 있는 단검의 모든 물리 타격이 적을 고정시키고, 고정된 적은 행동 자체를 못 하므로 보스도 제자리에 못 박힌다. 작성자 MasterT는 "그냥 물리 피해를 쌓으면 모든 적을 무력화하고 기절시킬 수 있다"고 짚으며, 물리 피해가 너무 낮으면 고정이 안 걸린다는 점을 약점으로 든다.

### 103. 곰으로 변신하는 선딜 0.8초를 '포효가 곰을 세우는' 동작으로 건너뛰고, 무기 세트 2 부적으로 스킬 속도 30%를 상시 유지한다 — 사나운 포효 + 아모르 만드라고라 + 분개한 강타 (타이탄)
- 출처: Dreamcore, "[1.0] Ancestral Bear Titan" (Mobalytics 1.0 CoW, 2026-12-18 갱신) https://mobalytics.gg/poe-2/builds/dreamcore-bear-slams-titan / YouTube "Ancestral Bear Slams Titan Build Guide | Path of Exile 2: Conquerors of Wraeclast 1.0 Full Launch" (2026-12-09) https://www.youtube.com/watch?v=E-Wra_VO0bI / poebuilds.app 정리 https://poebuilds.app/builds/bear-slams-titan-dreamcore/ / poe2db.tw/kr `Amor_Mandragora`, `Druidic_Prowess`, `Ferocious_Roar`, `Furious_Slam`, `Unwavering_Stance`
- **구조**: **[아모르 만드라고라 (Amor Mandragora, 체인질링 부적·무기 세트 2): "소모한 총 격노 20당 드루이드의 기량 1 획득" — 드루이드의 기량 (Druidic Prowess)은 중첩당 스킬 속도 10% 증가·최대 3중첩(30%)이고 중첩마다 지속시간이 따로 돈다]** + **[사나운 포효 (Ferocious Roar, 곰 형태변신 함성)에 '격노 소모로 쿨다운을 우회하는 함성 보조'를 달아 세트 2 전용으로 두면, 매 함성마다 격노 20+를 써서 드루이드의 기량을 계속 새로 밟는다 → 항상 3중첩 30% 스킬 속도]** + **[분개한 강타 (Furious Slam): 곰으로 변신하는 순간 +0.4초, 곰이 일어서 있지 않을 때 +0.4초의 추가 사용 시간이 붙는데, 사나운 포효가 곰을 '일으켜 세우므로' 그 직후에 쓰는 분개한 강타는 두 지연을 모두 건너뛴다 — 그래서 무기 세트 패시브를 세트 2에만 함성 속도·스킬 속도로 몰고 세트 1은 강타 피해·범위로 나눈다]** + **[보너스: 1.0 변함없는 자세 (Unwavering Stance) = 약한 기절 불가 + "달리는 동안 받는 명중이 강력 기절 축적을 35%만 유발"(강력 기절 대신) + 달리기 속도 보너스 절반 → 1포인트로 기절 면역에 가깝게]** → 변신 강타 빌드의 최대 약점인 '변신 선딜과 느린 함성'을 무기 세트 2의 부적·패시브로 모조리 상쇄해, 매 사이클 사나운 포효 → 분개한 강타가 끝나지 않는 리듬으로 굴러간다. 작성자 Dreamcore는 1.0에서 타락시키는 비명 I이 새 '타락한 피'를 발라 주기 때문에 사나운 포효에 넣어 매 강타 전에 부여한다고 적는다.

### 104. '격노'를 최대치로 유지한 채 한 번 얼려 띄우는 냉기 추가 피해 버프 + 냉각을 동결로 간주해 얼음의 전령을 연쇄시킨다 — 바타이르의 복수 + 폴시르켈른 (샤먼)
- 출처: Ronarray의 1.0 가이드 / cptngarbage의 1.0 Maxroll 가이드 정리 (craftman 1.0 빌드 노트, 2026-12-14 최종 확인) https://guides.craftman.dev/poe2/1.0/builds/walking-calamity-bear-shaman/ / poe2db.tw/kr `Bhatairs_Vengeance`, `Lunar_Assault`, `Polcirkeln`, `Walking_Calamity`, `Furious_Wellspring`
- **구조**: **[바타이르의 복수 (Bhatair's Vengeance, 보조·'얼음 쐐기' 계열): "보조 대상 스킬로 대상을 동결시키면, 보유한 격노 2당 플레이어와 접근해 있는 동료가 15초 동안 피해의 1%를 냉기 피해로 획득" + 냉기 주입 공급]** + **[달의 공격 (Lunar Assault, 늑대인간 발톱 공격)을 무기 세트 2에 두고 지속시간 패시브를 세트 2에 몰아 넣어, 한 번 동결로 켜지는 버프를 15초 → 약 60초로 사전한다]** + **[분개한 원천 (Furious Wellspring, 샤먼): 기본 격노 상실 없음·초당 최대치의 6% 재생 → 격노를 사실상 최대치로 고정해 '격노 2당 추가 냉기 1%' 버프를 최대치로 받는다]** + **[폴시르켈른 (Polcirkeln, 사파이어 반지): "플레이어에게 명중되어 냉각된 적이 동결된 것처럼 산산이 조각남" → 냉각만 걸어도 얼음의 전령 (Herald of Ice)이 얼려 깨는 것처럼 연쇄 폭발]** → 한 번의 동결로 1분짜리 '최대 격노 비례 추가 냉기' 버프를 켜 두면, 그 냉기 피해로 적들이 냉각(refrigerated)되고, 폴시르켈른이 그 냉각을 동결 판정으로 바꿔 얼음의 전령 산산조각 연쇄를 돌린다. 같은 무기 세트 2 지속시간 투자는 이동하며 운석을 퍼뜨리는 걸어다니는 대재난 (Walking Calamity)의 지속시간도 약 30초로 늘려 주고, 그 사이 곰이 되어 램페이지로 돌진한다.

### 105. 칼날 소용돌이가 '독에 걸린 적의 꿰뚫기'에서만 독 칼날을 쓴다 — 꿰뚫기 자동 공급 + 칼날 소용돌이 + 독사의 이빨 (패스파인더)
- 출처: Ky, "[1.0] Ky's Poison Blade Vortex Pathfinder Level 1 to Endgame" (Mobalytics, 2026-12-20 갱신) https://mobalytics.gg/poe-2/builds/acidic-concoction-pathfinder / YouTube "Poison Blade Vortex Pathfinder Build Guide 1.0 - Path of Exile 2" (2026-12-15) https://www.youtube.com/watch?v=p9WM7maHHlo / POE2Fix "PoE 2 Poison Blade Vortex Pathfinder Build Guide (1.0)" (2026-12-16) https://www.poe2fix.com/2026/12/poe-2-poison-blade-vortex-pathfinder.html / poe2db.tw/kr `Blade_Vortex`, `Repulsion`, `Ravenous_Swarm`, `Vipers_Bite`, `Tacatis_Ire`
- **구조**: **[칼날 소용돌이 (Blade Vortex, 1.0 신규 단검 집중 유지·등급 11): 6m 내 적의 꿰뚫기 (Impale)를 주기적으로 추출해 회전하는 칼날을 만든다 — "꿰뚫기 유발 불가 · 쌍수 장착 시 공격 속도 30% 증폭 · 추출 횟수 한 번당 꿰뚫기에 당한 대상 하나를 명중하여 칼날 생성" + 칼날은 추출한 적의 상태에 따라 강화됨: "독에 걸린 적에게서 추출한 칼날은 적중 시 독을 500% 증폭된 피해로 유발", 꿰뚫기를 추가로 추출할 때마다 칼날 피해 +100%(품질 시 추출 1개당 추가 +30%)]** + **[꿰뚫기 공급은 버튼 없이: 신성 모독 (Blasphemy)에 넣은 반발 (Repulsion) 저주가 공격 명중 시 물리 폭발을 일으키고 거기에 꿰뚫기 보조·주문 파도를 달아 매 폭발이 꿰뚫기를 심게 한다. 굶주린 무리 (Ravenous Swarm)와 베리시움 현현 (Verisium Manifestations) 소환수도 물리 명중으로 꿰뚫기를 심는다]** + **[명중 시 꿰뚫기를 1회 추가로 추출하는 단검 베이스 두 자루를 쌍수 (추출 +2 = 칼날 피해 +200%), 보스에는 독사의 이빨 (Viper's Bite)로 독을 '카오스 독 (Necrotic Poison)'으로 바꿔 무한 중첩]** + **[타카티의 진노 (Tacati's Ire, 혈통 보조): 보조 스킬이 주는 독이 격노 1당 2% 더 빠르게 피해 — 격노 30이면 60% 빠르게, 격노는 독사의 이빨에 달린 격노 III이 채운다]** → 칼날 소용돌이는 스스로 꿰뚫기를 못 걸기만 엄밀하게 '누가 꿰뚫기를 심었는가'가 전부를 정하는데, 저주·소환수·주문 파도 폭발이 버튼 없이 꿰뚫기를 도배해 두면 회전하는 칼날 전부가 '독 500% 증폭 + 추출마다 +100%' 칼날로 돌아간다. 독칼날이 즉시 다시 적을 중독시키면 그 중독이 다시 꿰뚫기와 만나 독칼날을 만들기 때문에, 시작 한 번만 맞추면 무한히 굴러간다(작성자 Ky: "시작할 때만 굶주린 무리가 필요하다").

### 106. 방어구를 '깰 때'와 '이미 깨진 걸 소모할 때'를 다른 스킬에 나눠 맡긴다 — 방어구 폭발 + 재의 전령의 방어구 내파 (워브링어)
- 출처: PhaseShifter, "[1.0] Cyclone / Explosive Armour Breaker - Warbringer Warrior Build - League Starter" (Mobalytics 1.0 CoW, 2026-12-18 갱신) https://mobalytics.gg/poe-2/builds/cyclone-armour-break-warbringer-warrior-build-league-starter / lockit.gg 1.0 게임 데이터 "Armour Implosion" https://lockit.gg/poe2/wiki/gem/armour-implosion/ / poe2db.tw/kr `Armour_Implosion`, `Armour_Explosion`, `Imploding_Impacts`, `Herald_of_Ash`
- **구조**: **[내파하는 충격 (Imploding Impacts, 워브링어): "방어도 0 미만까지 적의 방어구를 파괴할 수 있음 · 플레이어가 유발하는 완전히 파괴된 방어구 효과가 대신 명중으로 받는 모든 피해를 증가시킴"]** + **[방어구 폭발 (Armour Explosion, 보조 등급 1 — 같은 '방어구 폭발' 유형): "공격이 적의 방어구를 완전히 파괴하면 화염 폭발이 발동"]을 주력 회오리바람에]** + **[방어구 내파 (Armour Implosion, 보조 등급 3 — 1.0 신규, 같은 유형이라 같은 스킬에 둘 다 못 씀): "명중 시 완전히 파괴된 방어구를 소모하여 내파 발동 (공격 피해 140%·고유 적에게 50% 증폭·반경 1.2m) — 대신 보조 대상 스킬은 방어구를 파괴하지 못함"을 재의 전령 (Herald of Ash)에 달아 둔다]** → 방어구 파괴를 '깨는 순간'(방어구 폭발, 화염)과 '이미 깨진 적을 다시 맞히는 순간'(방어구 내파, 재의 전령이 상시 공격이라 추적) 두 전용 스킬에 나눠 맡겨, 같은 '방어구 폭발' 유형끼리 한 스킬에 못 붙는 제약을 서로 다른 스킬로 우회한다. '내파하는 충격'이 방어도를 0 아래로 깎아 두면 완전 파괴 상태가 오래 유지되므로 내파가 반복 발동하고, 깨진 방어구가 명중으로 받는 피해 증폭도 계속 커진다.

### 107. 우상을 박은 개수가 그대로 반려수 피해가 되는 '우상 숭배' 스태킹 — 모리오르 인빅투스 + 여우 우상 결속 (스피릿 워커)
- 출처: Mattjestic의 「Idol Stacker Spirit Walker」 1.0 갱신 정리 (Guides Factory, 2026-12-07) https://guides-factory.com/guides/poe2-spirit-walker-idol-build / 9SKY "Primal Colossus Spirit Walker Build Guide (PoE2 1.0)" (2026-12-21) https://ninthskygames.com/en/poe2/guides/primal-colossus-spirit-walker / poe2db.tw/kr `Idolatry`, `Morior_Invictus`, `Fox_Idol`
- **구조**: **[우상 숭배 (Idolatry, 스피릿 워커): "장비에 장착된 우상 하나당 반려수가 주는 피해 10% 증가 · 우상 하나당 스킬 점유 효율 2% 증가 · 장비에 장착된 비-우상 증강물 하나당 모든 원소 저항 -4"** + **[모리오르 인빅투스 (Morior Invictus, 우수한 예복): (300~400)% 방어도·회피·ES 증가 + 소켓에 박은 우상 하나당 원소 저항 +8~10%·전능력치 +5~7·정신력 +10~14 (속성 3줄이 무작위) + 숨겨진 증강물 소켓 4개(타락하면 5개)]** + **[여우 우상 (Fox Idol): "이 아이템에 장착한 다른 우상이 결속된 속성의 혜택을 받음" — 첫 소켓에 박아야 모든 우상의 '결속됨' 속성이 켜진다 + 우상 종류당 1개 제한]** → 우상을 룬 대신 박을수록 우상 숭배의 '우상 1개당 반려수 피해 10%'가 선형으로 쌓이고(장비 전체 10개 이상이면 +100%), 비-우상 증강물(고대 증강물·룬)은 쓸수록 원소 저항을 -4%씩 깎지만 모리오르 한 벌이 소켓 수만큼 저항·정신력을 돌려 준다. 5소켓 모리오르면 저항 +40~50%·정신력 +50~70을 한 벌로 받으면서 반려수 피해 50%가 더 붙고, 그리고 여우 우상을 첫 소켓에 박으면 나머지 우상들의 '결속됨' 수정치까지 전부 켜진다.

### 108. 스킬트리에 없는 노터블이 두 노드를 찍는 순간 나타나고, 신성화 지대와 합치면 저주 면역이 된다 — 동혈수호자 + 상서로운 비탈 (크리프의 꿀기술)
- 출처: Kripparrian, "KRIPP'S TOP BUILD TECH TIPS! - Path of Exile 2" (YouTube) https://www.youtube.com/watch?v=6CLaSiOLLw0 / poe2db.tw/kr `The_Hollowkeeper`, `First_Principle_of_the_Hollow`, `First_Teachings_of_the_Keeper`, `Holy_Descent`, `Consecrated_Ground`
- **구조**: **[동혈수호자 (The Hollowkeeper, 숨겨진 노터블): "플레이어에게 적용되는 저주 효과 50% 감소 · 플레이어에게 적용되는 비-피해 상태 이상 효과 35% 감소" — 둘 다 찍기 전에는 트리에 보이지도 않다가, 텅 빈 자의 첫 번째 원칙 (First Principle of the Hollow) + 수호자의 첫 번째 가르침 (First Teachings of the Keeper)을 할당해야 모습을 드러낸다]** + **[신성화 지대 (Consecrated Ground): "지대에서 서 있으면 본인과 동료의 생명력이 1초당 최대 생명력의 5%씩 재생 + 적용되는 저주의 효과 50% 감소" — 상서로운 비탈 (Holy Descent) 보조를 도약 스킬에 달아 착지할 때마다 8초짜리 지대를 깖다]** + **[비-피해 상태 이상 35% 감소는 빙결에 겹치면 "행동 속도 100% 감소"가 65%로 줄어드는 것이라, 얼어도 멈추지 않고 구르기·이동이 된다(작성자 Kripparrian)]** → 저주 효과 감소를 두 곳(노터블 50% + 신성화 지대 50%)에 모으면 합이 100%가 되면서 저주가 사실상 무효화되고, 같은 노드가 함께 주는 얼음·감전·기절 둔화 감소는 '사망 직결면'인 빙결 락을 풀어 준다. 몬스터 레벨을 올리고 저항을 딱 맞춘 빌드에서 저주·얼음 한 방으로 무너지지 않게 하는 1포인트 방어구.

### 109. 바람 스킬이 1.0에서는 세 원소 지대의 보너스를 '동시에' 받는다 — 회오리바람 + 베렉 반지 3종/조련으로 세 지대를 강제 판정 (젬링·듀얼리스트)
- 출처: CCarbon, "Beyblade Gemling Goes BRRR | My PoE2 1.0 Cyclone League Start" (YouTube, 2026-12-09) https://www.youtube.com/watch?v=Hs4AbrLftBU / ronarray, "[PoE 2] Updated 1.0 Plans! Ele Cyclone DUELIST Build" (YouTube, 2026-12-08) https://www.youtube.com/watch?v=no-cyuiXpPU / P4wnyhof, "The 5 Duelist Builds That Dominate PoE 2 1.0" (YouTube, 2026-12-15) https://www.youtube.com/watch?v=j955VjOjKx8 / poe2db.tw/kr `Cyclone`, `Bereks_Grip`, `Bereks_Pass`, `Bereks_Respite`, `The_Taming`, `Birth_of_Fury`
- **구조**: **[회오리바람 (Cyclone, 등급 7·'바람' 태그): "원소 지대 효과와 겹치면 그 원소를 띠어, 명중하는 적들에게 해당 원소 지대 효과의 디버프를 부여" + 피해의 50%를 그 원소로 얹음]** + **[1.0 규칙: 바람 스킬은 이제 점화·감전·얼음 지대 보너스를 한꺼번에(세 원소 모두) 받을 수 있고, 부족한 지대는 아이템이 '지대 판정'으로 대신 채운다: 베렉의 유예 (Berek's Respite) = 점화 지대, 베렉의 손아귀 (Berek's Grip) = 감전 지대, 베렉의 길 (Berek's Pass) = 얼음 지대, 조련 (The Taming) = 세 지대 각각 25~50% 확률, 광분의 탄생 (Birth of Fury) 장화의 불길보행자 = 매 걸음 점화 지대]** + **[그래서 회오리바람은 언제나 세 원소 지대 판정을 전부 켠 채로 돌며, 삼위일체 (Trinity)의 세 원소 균형과 '지대 효과로 향상된 바람 스킬' 조건을 동시에 만족한다]** → 원소 지대를 직접 밝아야 했던 바람 스킬의 조건이 1.0에 '동시 적용'으로 풀리자, 장비 2~3부위만으로 세 원소 지대를 전부 강제해 평소에도 물리 피해의 일정 비율이 화염·냉기·번개로 함께 붙는다. 작성자 CCarbon은 "아무 지대나 밟는 게 아니라 세 지대를 동시에 얹어 회전한다"고 설명하고, ronarray는 저예산판으로 베렉의 손아귀 두 짝(감전·얼음)으로 삼위일체를 켠다고 적는다.

### 110. '최대는 올리고 최소는 깎는' 허리띠를 '행운(두 번 굴려 높은 쪽)'으로 상쇄해 기대값을 뽑아낸다 — 리슬라사의 감개 + 무기 숙련: 신념 (마스터 앳 암스)
- 출처: P4wnyhof, "The 5 Duelist Builds That Dominate PoE 2 1.0" (YouTube, 2026-12-15) https://www.youtube.com/watch?v=j955VjOjKx8 (ronarray의 1.0 회오리바람) / ronarray, "[PoE 2] Updated 1.0 Plans! Ele Cyclone DUELIST Build" (YouTube, 2026-12-08) https://www.youtube.com/watch?v=no-cyuiXpPU / poe2db.tw/kr `Ryslathas_Coil`, `Master_at_Arms`
- **구조**: **[리슬라사의 감개 (Ryslatha's Coil, 화려한 허리띠): "최대 물리 공격 피해 (30~40)% 증폭 · 최소 물리 피해 30% 감폭" + 생명력 최대치 +(80~100)·플라스크 생명력 회복 속도 (30~50)% 증가]** + **[마스터 앳 암스의 무기 숙련: 신념 (Weapon Mastery: Conviction)에서 고르는 줄 하나: "명중의 물리 피해에 행운 (Lucky) 적용" — 주사위를 두 번 굴려 높은 값을 쓴다]** + **[변동 폭이 크고 느린 한 방이 주력인 회오리바람(또는 천공·철퇴 강타)에 묶어 한 방의 상한을 최대로 밀어 올린다]** → 리슬라사의 감개는 평균은 거의 그대로 두고 피해 범위만 넓히는 물건이라, 작은 주사위가 나올 때마다 손해를 본다. 거기에 '물리 피해에 행운'을 붙이면 두 번 굴려 높은 쪽이 남으므로 낮은 값이 나올 확률이 제곱으로 줄어들고, 상한(최대 피해 +40%) 쪽에 확률이 몰린다. 작성자 P4wnyhof는 이 조합을 "큰 한 방이 더 커지고 작은 한 방은 사라진다"고 설명한다.

### 111. 보스가 '강력 기절 직전'과 '환상에 대고 때리는 순간'이 전부 권능 충전이 된다 — 날개 돌풍 + 지속되는 환상 + 포식 + 기름 포화 (와이번 오라클)
- 출처: HundeHause, "[1.0] UPDATED BECOME THE DRAGON: Crit Wyvern Oracle Druid (Leveling to Endgame)" (Mobalytics 1.0 CoW, 2026-12-19 갱신) https://mobalytics.gg/poe-2/builds/papavonfrey-crit-wyvern-oracle-druid / poe2db.tw/kr `Devour`, `Wing_Blast`, `Lingering_Illusion`, `Oil_Barrage`, `Forced_Outcome`
- **구조**: **[지속되는 환상 (Lingering Illusion, 정신력 30 예약): "구르기를 사용하면 단명하는 환상 복제물이 생기고, 적에게 파괴되면 얻으면 권능 충전을 주는 잔류물 (5초 지속)을 떨어뜨린다" — 보스의 큰 공격을 구르기로 흘려 환상에 대신 맞힐 수 있다]** + **[날개 돌풍 (Wing Blast, 와이번): "강력 기절 준비가 된 적을 기절시키며 충격파를 방출하고 일정 확률로 권능 충전을 부여 (강력 기절 시 권능 충전 부여 초과 확률 15%)" — 기절 준비 완료 상태인 보스에게만 충전이 나온다]** + **[포식 (Devour, 와이번): 시신 또는 마무리 타격 가능한 적을 먹어치워 생명력 재생 + 권능 충전 획득 (생명력이 낮은 적은 살아 있어도 먹이)** + **[기름 포화 (Oil Barrage): 권능 충전을 먹여 강화되는 집중 유지 스킬 — "강화된 기름 포화를 채널링하는 동안에는 권능 충전을 얻을 수 없다" → 충전을 모은 뒤 채널로 한 번에 쏟아붓는 이중 구조]** + **[강제적인 결과 (Forced Outcome, 오라클): 피할 수 없는 치명타 → 확률 대신 치명타 피해 보너스만 쌓는다]** → 보스전의 세 가지 자원 공급원이 전부 다른 행동에 묶여 있다: 강력 기절 준비(날개 돌풍) → 권능 충전, 시신/반피(포식) → 권능 충전, 보스 공격(구르기→환상→잔류물) → 권능 충전. 이 세 경로로 충전을 모아 기름 포화 채널에 부어 넣고, 채널 중에는 충전이 더 안 쌓인다는 제약 덕분에 '모으기 → 쏟아붓기 → 다시 모으기'의 사이클이 자연스럽게 강제된다.

### 112. 적에게 걸린 '저주 개수'가 그대로 추가 카오스 피해가 되고, 저주받은 적에게는 투사체 수 제한 없이 연쇄한다 — 경계 감개 + 똬리를 트는 볼트 + 신성 모독 (블러드 메이지)
- 출처: PaintMasterPoE, "[1.0] Crit Liminal Coil Blood Mage" (Mobalytics 1.0 CoW, 2026-12-21 갱신) https://mobalytics.gg/poe-2/builds/paintmaster-liminal-coil-blood-mage / PixelNitro 정리 (2026-12-09) https://pixelnitro.com/best-blood-mage-builds-in-path-of-exile-2-version-1-0-2026-complete-league-starter-to-endgame-guide/ / poe2db.tw/kr `Liminal_Coil`, `Coiling_Bolts`, `Threaded_Light`
- **구조**: **[경계 감개 (Liminal Coil, 뒤틀린 마법봉): 스킬 부여 '똬리를 트는 볼트' + "주문 명중이 대상에게 걸린 저주 하나당 피해의 (23~31)%를 추가 카오스 피해로 획득" + 주문 피해 (43~53)% 증폭·시전 속도 (7~13)% 증가]** + **[똬리를 트는 볼트 (Coiling Bolts): 물리 투사체 하나와 카오스 투사체 하나를 동시에 발사 — "이 투사체들은 저주받은 대상에게 대상의 수 제한 없이 연쇄될 수 있습니다" (마나 소모 0)]** + **[신성 모독 (Blasphemy)에 저주 2개를 넣어 주변을 항상 저주 상태로 + 보스에는 저주 2개를 직접 더 걸어 총 4중 저주]** + **[실오라기 같은 빛 (Threaded Light): 정신력 10당 주문 피해 (8~12)% 증가 — 신성 모독 예약에 필요한 정신력을 그대로 주문 피해로 환산]** → 저주를 '디버프'가 아니라 '증폭기'로 쓰는 구조다. 경계 감개는 적에게 걸린 저주 하나를 추가 카오스 피해 (23~31)%로 바꾸고, 똬리를 트는 볼트는 저주받은 대상에게는 연쇄 횟수 제한이 사라져 신성 모독 범위 안의 모든 저주받은 적을 향해 튀어간다. 두 저주만 깔아도 추가 카오스 46~62%, 보스에 수동 저주 2개를 더하면 4중으로 불어나며, 연쇄할 대상이 늘어난다.

### 113. 톡톡 막을 때마다 '방어도의 2%'가 ES로 돌아온다 — 비호의 오로라 방어도 스태킹 (젬링 탱커)
- 출처: emiracle, "'Immortal' in PoE 2. Aegis Aurora" (PoB Archives, 2026-12-15) https://pobarchives.com/build/kH9taGHJ / vaal.tools Shields 데이터 https://vaal.tools/mechanics/shields/ / poe2db.tw/kr `Aegis_Aurora`, `Virtuous_Barrier`
- **구조**: **[비호의 오로라 (Aegis Aurora, 신격화된 문양 방패): "막아낼 시 4초에 걸쳐 방어도의 2%와 동일한 에너지 보호막 회복" + 방어도·에너지 보호막 (200~300)% 증가 + 냉기 저항 최대치 +5% + 모든 원소 저항 +(15~25)]** + **[이 회복량은 에너지 보호막이 아니라 '방어도'로 스케일된다 — 작성자 emiracle의 젬링은 방어도 26,400대를 찍어 막기 한 번마다 ES 520대가 4초에 걸쳐 차오른다]** + **[고결한 방어막 (Virtuous Barrier, 젬링 군단병): 보유 스킬의 능력치 요구에 비례해 보석 티끌 최대치가 늘고(단일 능력치 스킬은 티끌 최대치 2배), 티끌 하나당 생명력 최대치 +2%·지능 티끌은 생명력·마나 재생 +5%·민첩 티끌은 방어도·회피·ES 보강]** → 보통 ES 회복 수단은 ES 값을 올려야 하지만, 비호의 오로라는 **막기 이벤트 → 방어도 2% ES 회복**으로 연결되어 있어 방어도를 올리는 행동 하나가 '받는 피해 감소'와 '막을 때마다 차는 꼬리물기 ES 회복'을 동시에 만든다. 젬링이면 방어도·저항·티끌을 함께 챙기고, 걷기만 하면 광휘가 녹이는 빌드라 막기 판정이 끊김 없이 돌아간다.

### 114. 맹독성 종양 농포는 '맞은 독 피해'만큼 강해지고 빨리 터진다 — 가스 화살의 카오스 독으로 먹이기 (패스파인더)
- 출처: raiddex "Poison Ranger Build: Poisonburst Arrow" 1.0 플래너 https://raiddex.com/en/path-of-exile-2/builds/poisonburst-arrow-pathfinder / craftman 1.0 빌드 노트 https://guides.craftman.dev/poe2/1.0/builds/poisonburst-arrow-pathfinder/ / arpgdb "Poisonburst Arrow Pathfinder Build (1.0)" (2026-12-15) https://arpgdb.com/path-of-exile-2/guides/poisonburst-arrow-pathfinder-build/ / poe2db.tw/kr `Toxic_Growth`, `Gas_Arrow`, `Poisonburst_Arrow`, `Herald_of_Plague`, `Overwhelming_Toxicity`
- **구조**: **[맹독성 종양 (Toxic Growth, 등급 5·식물): "공중으로 맹독성 농포를 비처럼 발사 — 농포는 일정 시간 후 기폭 (기본 15초) 되고, 농포는 중독될 수도 있으며 이 경우 더 빠르고 더 격렬하게 기폭된다" · 농포 4개 발사·최대 12개]** + **[기본 15초 대기를 줄이고 증폭하는 공식: 독 피해를 받을수록 "기폭 1% 빨라짐(독 피해 3.52당) · 폭발 범위 최대 +1.5m · 독 피해를 받으면 최대 300% 증폭 · 총 독 피해 2,071을 받으면 보너스 최대치" — 즉 농포에 독을 부어주면 15초를 기다리지 않고 즉시 프리미엄 폭탄이 된다]** + **[먹이는 방법: 가스 화살 (Gas Arrow)의 구름은 1.0에서 '카오스 독 (Necrotic Poison)'을 입히는데 이는 일반 독 제한에 포함되지 않아, 구름 안에 선 농포가 게임 내내 독을 맞는다 (1.0 가스 화살 폭발 피해도 307~876%로 상향)]** + **[보조 견인: 압도적인 맹독성 (Overwhelming Toxicity)이 독 최대 중첩을 2배로(지속시간 패널티), 독 폭발 화살 (Poisonburst Arrow)이 적을 자동으로 독 상태로 만든다]** → 일종의 '지연 폭발'인 농포가 독 피해를 '맞는' 횟수와 개수만큼 빨라지고 커진다. 가스 화살 구름을 중심에 깔다가 독 폭발 화살로 넓게 칠하면, 농포가 맥동하는 동안 가스 구름이 계속 독 틱을 넣어 15초 기다리지 않고 바로 기폭 단계에 도달한다. 거기에 역병의 전령 (Herald of Plague)은 1.0에서 죽은 적의 독을 주변 적에게 각각 나눠 전염시키므로, 폭사한 무리에서 남은 독도 다시 농포 밭을 만들어 준다.

### 115. 1.0에서는 '기폭' 태그만 가스 구름을 터뜨리고, 소환수의 명령이 그 태그를 달고 있다 — 해골 저격수 가스 화살 + 해골 방화범 기폭 (인퍼널리스트)
- 출처: Chrix, "Minion Infernalist: Skeletons and Hellhounds" (raiddex, 2026-12-16 갱신·1.0 검수) https://raiddex.com/en/path-of-exile-2/builds/minion-infernalist-skeletons / craftman "Minion Army Infernalist 1.0" (2026-12-14) https://guides.craftman.dev/poe2/1.0/builds/minion-army-infernalist/ / poe2db.tw/kr `Skeletal_Sniper`, `Skeletal_Arsonist`, `Detonate_Dead`, `Infernal_Hound`, `Loyal_Pack`, `Vassal_of_KTash`, `Sacrificial_Lamb_II`
- **구조**: **[해골 저격수 (Skeletal Sniper, 명령: 가스 화살): 명령을 내리면 가스 화살을 발사해 가연성 가스 구름을 만든다 — 1.0에서 명령 쿨다운이 6초→4초, 폭발 피해가 147~281% → 307~876%로 강화]** + **[1.0 규칙: 가스 구름은 점화된 적과 닿아도 자동으로 폭발하지 않는다.『기폭 (Detonator)' 태그가 있는 스킬만 터뜨릴 수 있다 — 화염의 벽·화산·지옥불 사냥개는 기폭제가 아니고, 해골 방화범 (Skeletal Arsonist)의 명령과 시체 폭발 (Detonate Dead)이 기폭제다]** + **[해골 방화범의 명령: 자기 해골 전사 하나를 폭사시키며, 그 전사가 구름 속에 서 있으면 가스도 함께 터진다 — 희생양 II (Sacrificial Lamb II)를 달면 반피가 아닌 전사도 언제나 폭사시킬 수 있고 소환수는 7.5초 뒤 부활한다]** + **[보조 소환수: 충성스러운 지옥사냥개 + 충성스러운 무리 (Loyal Pack)로 최대 3마리의 지옥불 사냥개 (Infernal Hound)가 명령 시 돌진해 폭발, 크타쉬의 봉신 (Vassal of K'Tash)의 악마 마구스는 박아둔 주문(원소 약화)을 스스로 외워 저항을 깎는다]** → 1.0에서 가스 구름의 방아쇠가 '태그'로 명문화되자, 플레이어가 아니라 소환수의 명령이 가스 화살 발사와 기폭을 둘 다 맡는 2단 구조가 오히려 깔끔해졌다. 해골 저격수가 구름을 깔다 → 해골 방화범이 전사를 폭사시켜 기폭 → 7.5초 뒤 전사 부활 → 반복. 마구스의 원소 약화가 화염 저항을 깎은 위에 307~876% 폭발이 겹친다.

---

## 한 줄 요약 (A + B → 비틀린 C)
1. 광휘(찬란한 슬픔)+시야 반경→점화 강도 / 솔레라이의 광휘(실명→점화 가속) / 정제의 불길(룬 수호 비용 면제) → 걷기만 해도 점화가 도는 무버튼 빌드
2. 여왕의 행진(달리면 자기 물리 명중) + 그림자 환상(달리는 중 명중당하면 폭발·쿨 무관) + 사이렌의 비늘(고정 감산) → 달리기가 폭발 버튼
3. 칭송받는 망자(완전 방어구 파괴=풀피) + 귀한 고통×3 + 창 치명타 → 모든 적이 '최초 일격' 조건부 상시
4. 맹렬한 소용돌이(투사체 복제) + 인필트레이터 흔적 없는 움직임/쿨감 + 광분의 탄생 기폭 → 가스화살 1발이 여러 발로 폭발(1.0.0c 회귀 복제 봉인)
5. 회오리바람(다중 타격·원소 지대 흡수) + 명중 시 화염 주문(20~400%) + 칼날 도관 → 근접 회전이 화염 주문·시체 폭발 자동화
6. 종자 소환(능력치 요구 젬→능력치) + Sturdy Ally/아이언그립/왕의 눈(힘→주문→공격) + 신성 화염의 연결(생명력 2%→화염) → 힘·생명력이 종자 딜로
7. 얼음 폭발 + 돌발(동결 소모 3회) + 서리 방벽(산산조각 증폭) → 벽 전체 샷건
8. 메기노드의 허리띠(최근 생명력 플라스크→초당 영광 10) + 지속되는 영액(플라스크 안 꺼짐) → 영광 무한
9. 화염술의 맹약(현재 마나→화염, 높은 마나 2배) + 대마법사(최대 마나→번개) → 현재/최대 마나 이중 스택
10. 나비라의 파열(얼음 지대 파열) + 얼음 폭발(지대 생성) + 퀼 크랩 → 지대를 깔고 원격 파열하는 무한 순환
11. 화염 폭풍(1개 제한) + 배가되는 돌풍(+2 제한) + 주문투척 마법봉 + 야생쇄도 진언 → 폭풍 3개, 짧게·세게
12. 무의 덫(카오스→동결 축적) + 뇌진탕 덫(동결 소모 폭발) + 자각몽 카오스 불꽃 + 고철 수집가 → 카오스 함정이 얼리고 터뜨림
13. 원소 표현(근접 치명타 시 발동) + 히네코라의 통찰력(공격 확정 치명타) → 확률 발동을 100%로
14. 일식(모든 공격 은신 판정·어둠 고갈) + 어둠에 휩싸기(폭발 잔류물→어둠 3) + 자각몽 → 잔류물로 일식 연장
15. 기름 유탄(기름에 점화 옮겨붙음) + 소이 사격 + 원소 집중·결정화된 면역(약한 점화 차단) + 구원 → 기름을 키우는 점화 번짐
16. 푸른불길 팔보호구(냉기 명중→점화 기여) + 서리불꽃 + 원소 상태 이상 시 시전 혜성 → 냉기 빌드가 자체 점화·동결 순환
17. 사구의 모래(강력 기절→모래 원반) + 모래 휩쓸기(격분 소모·태세) + 폭주 + 천공(모래 태세) → 기절·격분·태세가 원반 발사 버튼
18. 천공(출혈·혈액상실 저장) + 찢는 질주(혈액상실 인출·격분) + Blood of the Arena → 출혈 은행 루프
19. 끔찍한 성찬식(플라스크 충전 1당 카오스 DoT 2% 증폭) + 피의 요람(생명력 비용 비례 충전 회복) → 시전마다 카오스 DoT +250%
20. 마력 깃든 활시위(대마법사→공격 적용) + 의회의 정신(공격이 최대 마나 6% 소모·추가 번개) → 마나가 공격 스탯
21. 마코토(73% 카오스 전환 + 타이밍 실패 자해) + 완벽한 뽑기(타이밍 성공 시 피폐 제거) + 차율라 Decay → 자해 페널티를 리듬 보상으로
22. 쿨레막의 간사(권능 충전 소모→심연의 유령이 같은 주문 재시전) + 부정한 의식 → 권능 충전 = 추가 시전 1회
23. 스발린(막기 시 시전 전염) + 검은화염(점화→카오스, 위축 영구) + 광휘 → 막기만 해도 카오스 점화 확산
24. 초과 충전 강타(단계 증폭) + 소환수 맹약 II(소환수 생명력 소모→35% 증폭) + 급습 늑대 +8 → 늑대를 사료로 쓰는 원샷
25. 지원 사격(힘 1당 피해·민첩 3당 범위) + 힘 스태킹 + Muster용 동료 소환수 → 소환수인데 내 스탯이 딜
26. 야생림 지속성(원소 피해→출혈) + 펼쳐진 손가락·신비한 조율(반지 3개 1.875배) → 반지 원소 추가 피해가 출혈 기반
27. 고정(Pin)→진정(Pacified)=적 피해 0 + 0.5초마다 영원한 비명 / 방혈(타락한 피 200% 부여, 연쇄당 20% 증폭) → 고정이 방어 스위치이자 비명 발사 버튼
28. 은신 중 덫 비발동·은신 진입 시 덫 충전 1회 회복 + 연막(킬 시 쿨 리셋) + 기폭(은신 중 사용 시 전부 매복·어둠 피해) + 은폐(어둠 +10) → 깔아둔 덫을 전부 매복 폭탄으로
29. 태어나지 않은 리치의 그의 흩어 버리는 대재난(0마나·우물정령 누적·하나당 10% 증폭) + 발사 간격 1.2초를 지속시간 압축 II로 단축 + 시온의 성미 → 우물정령 한꺼번에 폭발
30. 제압 사격(핀 축적 40%↑) + 우리가 원하는 그 위치(고정된 적 행동 불능) + 태풍 파열 볼트 → 투사체 명중이 곧 핀, 보스 무력화
31. 공명(인내→격분 충전 환전) + 부식·방어구 파괴 III로 깬 방어구 → 인내 대신 격분 충전 → 나선 사격 공세(충전당 연쇄 2·60% 증폭)
32. 마석 징(최다 보조 젬 색 보상) + 여분 빨간 보조 젬으로 색 다수 조작 → 치명타 면역
33. 백일몽 보라 불꽃(추가 카오스) + 자각몽 힘의 선택(전부 보라) + 이타적인 잔류물(잔류물 효과를 동료에게) → 소환수 군단이 추가 카오스 획득
34. 도리아니의 프로토타입(적이 내 번개 저항을 따름) + 종자 소환(저항 -45% 고정) → 종자 곁의 적 전부 번개 저항 -45%
35. 갈퀴질(질주 거리→피해·출혈) + 철수(도약 리셋) + 피의 사냥(혈액상실 폭발·생명력 상실·AoE 최대 500%) + 피사냥개의 징표(혈액상실 300% 강력 기절) → 왕복 출혈 엔진
36. 회오리 사격(화살을 회오리로 빨아 고리 모양 복제) + 얼음 화살(명중 시 부채꼴 파편, 파편 겹중) → 화살 1발이 복제→파편 다중 적중
37. 피뢰침(연쇄 번개가 피뢰침에 연쇄 시 재폭발) + 번개 화살(3인 연쇄·관통 반복) + 회오리 사격 복제 → 화살 1발이 피뢰침 10개를 재폭발
38. 켈라리의 기만(명령·분신·충전 3회) + 연속 사용 1회당 피해 50%씩 최대 300% 증폭 + 분신 폭발 치명타 약화 2 → 몰아 쓰는 명령이 최대 배율
39. 저주받은 자의 속삭임(적 운명 연결 → 연결 대상이 받은 카오스 피해의 25%를 다른 연결 대상이 상실 + 강화 공격에 추가 카오스 34~49% + 은신 유지) → 카오스 피해가 무리 전체로 번짐
40. 겨울의 추위(최초 일격 시 동결 + 동결 적 5중 꿰뚫기 + 냉기를 물리로 간주) + 일부러 딜을 낮춘 칼날 선회·칼날 소용돌이로 최초 일격 동결 유지 + 차율라의 전령 부패 폭발 → 얼리고 도배한 뒤 수동 폭발
41. 어둠의 자취(물리 명중이 냉각·동결 축적에 반영) + 방패의 벽(방패 방어도 15당 물리 5~7 추가) + 전쟁 소집자의 고함(함성 쿨 무시) → 방어도만 쌓아 화면을 얼리는 방패 벽
42. 연막(단검 전용·킬 시 쿨 리셋) + 무기 세트 2에 단검 한 자루·재사용 대기시간 회복 II·Second Wind II, 딜은 세트 1 지팡이 → 단검을 이동기 전용으로
43. 무예 달인(모든 공격 명중→연계) + 고조 II(연계 소모 1당 4% 증폭) + 아일리트의 종(연계 소모 시 권능 충전 +1) → 연계→권능→떨어지는 천둥 순환
44. 분리(부적 스킬·권능 충전 소모→10초간 피해의 50% 추가 번개)를 무기 세트 2 부적으로 배정 → 보스 직전 버프만 챙기고 세트 1 육척봉으로 복귀
45. 다재다능한 대가(세트당 무기 숙련 1개 무료 + 세 번째 세트 + 요구치 20% 감소) + 세트별 파탄/결의/쿨감 배분 + 거인의 피 양손검 쌍수 → 세트마다 다른 전문화
46. 혈액술(스킬이 생명력 소모 + 생명 잔류물 생성) + 폭발성 변형(잔류물 획득 시 발동하는 1.8m 물리 폭발) → 잔류물 줍기가 곧 공격
47. 서리 방벽(파괴 시 번개 주입 소모→번개 폭발 추가) + 폭풍 보주 번개 주입 + 주입 굴절(주우면 다른 주입 추가) → 냉기 빌드의 보스 단일 딜
48. 뒤얽힌 현실(할당된 핵심노드의 중형 반경 안 비-핵심 패시브를 트리 연결 없이 할당) + 쓸모없는 키스톤(야생쇄도 진언 등)을 디딤돌로 + 보이지 않는 길 → 경로 비용 없이 주변 노터블 사 오기 (오라클)
49. 공허의 집중(종이 항상 치명타·기절 준비 완료·마무리 타격 가능 + 쿨회복이 등장 빈도) + 격파 장법(얼음 파편 부착→폭발) → 종 부수기가 확정 치명타·기절 방아쇠
50. 돌주먹의 도(장갑이 돌 주먹 기본 유형으로 변하고 비고정 속성이 더 강력한 속성으로 변환 + 요구치 무시) → 장갑이 곧 무기
51. 쿠르갈의 가죽끈(명령 시 나와 소환수가 15초 불경한 힘) + 불경한 힘(모든 피해의 30% 추가 카오스) + 바라시타 소환수 명령 → 명령 한 번이 곧 카오스 버프 갱신
52. 탄탄한 계획(유지형 버프 점유 50% 감폭) + 영원한 격노(초당 격노 3.5~5 재생·양 세트) + 광폭(격노 효과 53~59%↑) + 삼위일체 → 원거리 빌드가 격노 기반 광폭을 상시 가동(작성자 기준 합산 195% more)
53. 공허의 집중(마무리 타격 가능한 종 소환)을 포식(시신·마무리 가능 대상 삼켜 권능 충전 획득)으로 먹어 보스 전 충전 3개 확보 → 기름 포화 버스트
54. 무덤의 손길(물리 주문 치명타가 고정 축적) + 뼈 창살 고정 + 극통(고정 적 명중 피해 30%·꿰뚫기 50%) + 골화(고정 적에 추가 물리 15%) → 치명타가 고정을 걸어 조건부 패시브 상시화
55. 분개한 원천(격노 상실 없음·초당 최대치 6% 재생·마나 재생이 격노 재생으로 환산) + 걸어다니는 대재난(최대 격노 중 추가 격노→영광→유성우) → 마나 재생 투자가 유성우 연료
56. 살점 파열(저주받은 적 처치 시 33% 확률로 최대 생명력 1/4 물리 폭발) + 신성 모독(저주 오라) + 물리 식물 주문 → 처치 연쇄 폭발
57. 열띤 이단 심문(처치 시 10% 확률로 적 최대 생명력 100% 물리 폭발·언데드/악마 2배) + 서릿발탄 빙결→분열 탄환 산산조각 + 얼음의 전령 → 처치 폭발 이중 연쇄
58. 불씨 일제 사격(번개 주입 소모 시 일제 사격 전체가 연쇄 번개 광선 생성) + 폭풍 보주(시전 시 연쇄 번개·만료 시 번개 주입) → 화염 주문이 번개 연쇄로 변신
59. 불의 화신(피해 75% 화염 전환) + 방패의 벽(방패 방어도 15당 물리 5~7 추가 → 화염 점화) + 석탄 때기(화염 저항이 냉기·번개 저항에도 절반 적용) → 방어도가 점화 딜, 불 저항 하나로 3저항
60. 영원한 생(ES 있는 동안 생명력 고정) + 아야의 얼굴로 ES 벗고 생명력 전환으로 35% 아래로 낙하 + 앗지리의 멸시 재착용 → 저생명력 영구 고정(최후의 연발 사격 20%·처형 III 상시)
61. 대혼란(동결된 적 원소 저항 반전 + 얼음의 심장으로 근처 적 냉각) + 서리 화살침(냉각·동결 적 명중 시 얼음덩어리 추가 타격) → 얼리지 않아도 조건 성립 + 저항 반전
62. 녹아내린 폭발(점화가 점화 피해 50%만큼 방어구 파괴 + 인화성 200% 증폭) + 방어구 폭발(완전 방어구 파괴 시 불타는 폭발, 145% 무기 스케일) → 점화가 방어구 파괴·폭발 연쇄를 겸임
63. 전투 격분(동결 시 격분 충전) + 연발 사격(격분 충전 소모로 반복 +1/충전) + 저격(완벽한 타이밍 빙결 소모 폭발) → 얼려 모은 충전으로 완벽한 저격 반복
64. 섬뜩한 강화(주문 시 ES 5% 희생 → 그 주문 30% 증폭, 희생해도 ES 재충전 유지) + 결정화된 성구함(기본 주얼 1개 효과 100% 증가) → ES를 연료로 30% 증폭 상시
65. 결집(부활 언데드 유형 하나당 보조 대상 소환수 피해 7% 증폭) + 1.0 약한 스펙터 정신력 -35% + 서로 다른 언데드 종류 채우기 → 종류 수만 늘려도 주력 소환수 전체 증폭
66. 야수 길들이기 거대 말벌 + 지옥 군단 II(주변 점화) + 사이타의 창(출혈을 가중시키면 대상의 모든 점화도 가중, 명중 시 출혈 가중 25~40%) → 내 창 한 방으로 소환수 점화 가속(참호목으로 소환수 공속=내 공속)
67. 자로크의 절제(직접 시전 연속 가능 주문 3번 메아리) + 자로크의 봉기(직접 시전 반복 가능 주문 봉인 최대 5개→시전 시 반복) + 수동 혜성 → 한 번 누르면 메아리×반복으로 혜성 대량
68. 예속(깃발 범위 적에게 방어도 1000당 원소 노출 2%·최대 50%) + 전쟁·저항의 깃발 + 탄탄한 계획(점유 50% 감폭) → 깃발이 방어도 스케일 원소 노출 장치 (택티션)
69. 유사 모래시계(스킬 속도 60%↔범위 60% 교대) + 지금 또 다시(20% 메아리·20% 반복) + 쿨 없는 돌발 → 얼음 폭발이 메아리·반복으로 여러 번 터진다 (크로노맨서)
70. 타호아의 과성장(근접 토템이 과성장 가능: 균열 +1·방사 피해·강타 25% 확률로 추가 여진) + 뇌우(비로 과성장) + 선대의 전사 토템 → 토템에 물을 주면 천공 균열·여진 추가
71. 종자 소환 + 보조 장비에 초록엄니 쥔 종자가 교전으로 격분 충전 생성 + 록토니얼의 손길(접근한 동료와 충전 공유) → 종자가 만든 격분 충전을 내가 받아 내장 적출에 소모
72. 창백한 군주의 요구(무작위 소·중·대 친화력 주얼) + 대 지도자 친화력(소환수 태그 아이템 개수로 1~7단계 보너스, 7개면 소환수가 방대함) + 소환수 접사 7부위 → 장비 태그 개수가 곧 딜·생존 단계
73. 특수 대포(유탄 쿨회복 +40%·유탄 피해 -80%) + 기름 유탄(이동 -40%·원소 노출 -30%·점화 시 유탄 화염 피해 150% 추가)을 무기 세트 2(오일)에만 몰고, 세트 1(화염)엔 점화 패시브 → 같은 석궁·두 세트 역할 분리
74. 운명 정렬(상이 첫 무기 세트의 쿨 없는 주문 하나를 대신 시전→같은 주문을 이어 쓰면 30% 증폭, 후보 주문 1개당 등장 빈도 25%↑, 쿨회복도 빈도에 적용) → 주문 수가 곧 강화 빈도 (오라클)
75. 취약성의 순간(기절·전기 처형·동결 '준비 완료' 적에게 노바→그 적의 상 생성, 상이 받은 피해의 60~98%를 원본에게 전달, 10초 재적용 제한) + 하나로 모이는 길 → 이동 불가 직전에 상을 띄워 광역 피해 복제 (오라클)
76. 메드베드의 벌목(1.0: 격노 5당 최대 생명 1%를 낼 수 있으면 명중 시 격노 최대치 20% 획득 + 격노 5당 공속 5%) + 혼돈 면역(최대 생명 1 → 비용 0) → 생명력 페널티 없이 격노·공속 자가 공급
77. 생명의 가지(마나 200 사용 후 다음 식물 스킬 과성장 + 주문 스킬 +1~3 + 시전 후 생명력 재생) + 과성장 식물 → 뇌우 없이 마나 소모만으로 다음 덩굴을 과성장
78. 어둠의 자취(접근한 적 실명) + 훔친 시야(실명 적이 근접해 있는 동안 정확도·회피 20% 증폭·치명타 확률 30%↑, 실명 강도 속성도 적용) → 실명 스킬 없이 버프 상시 (인필트레이터)
79. 피의 지배(스킬 부여: 지배) + 지배(1.5초 지연 저주, 저주 걸린 적 처치 시 15초 동안 소환수가 되어 조종·소환수 피해 50%) → 적 처치가 곧 증원 (블러드 메이지)
80. 투코하마의 광분(토템 소환 시 격노 3 획득 + 격노 1당 토템 피해·기절 축적 1% 증가) + 선대의 전사 토템을 8초마다 재소환 + 격노 최대치 스태킹 → 토템 깔기가 곧 격노 충전 버튼 (샤먼)
81. 라비앙가의 혼백(사용 불가·효과 항상 적용, 회복량 -70~80%) → 충전 없이 상시 마나 회복 + 플라스크 효과 상시 발동, 대신 플라스크 사용 조건 패시브 포기 (Lexyu CoEA 얼음 폭발)
82. 윈드리퍼(감전 적 번개 저항·냉각 적 냉기 저항 무한 관통 + 추가 번개·냉기 20~30%) + 레오폴드의 갈채(원소 저항을 최저 -50%까지 관통) → 냉각·감전만 걸면 저항 -50% 취급
83. 시간의 모래(정신력 70% 감소·다른 주문 1종당 시전 속도 +4~6%·미사용 정신력 10당 주문 피해 10%↑·주문 시 시간 속 정지 발동) + 시간 속 정지(모래 모방물 최대 4개, 한도 도달 시 일제 시전) → 주문 로테이션이 곧 분신 탄약
84. 검은 눈물의 손(정신력 0·시신 없이 좀비 소환, 항상 강화·무한 지속, 대가 최대 생명+ES 20% 자해) + 소모성 군대(임시 소환수 한도 +2) / 언데스 대공(임시 소환수 한도 100%↑) → 무한 지속이어도 임시 소환수라 한도 증가가 적용
85. 아그나(레벨당 추가 냉기 피해·냉기 피해로도 생명력 흡수·동결 적 냉기 저항 50% 관통·이동 불가 축적) + 아그나의 송곳니(얼음 결정 벽 2개→강타로 파괴) + 무기 세트 2 양손검 모래 폭발 → 냉기·동결과 방어구 파괴를 세트로 분리
86. 찬란한 슬픔(광휘가 매초 점화) + 화염꽃(적 점화 시 100 화염 피해 받음) + 맹렬한 섬광(피격 시 화염 폭발+실명, 쿨 1초) → 점화→자해 피격→매초 노바·실명 (리추얼리스트 0버튼)
87. 일식(영광 100 소모·어둠 고갈로 종료) + 무기 세트 2에 '40% 영광 보존 확률' 한손 철퇴 2자루(룬 아버지의 합금) → 확률 100% 초과로 일식 재시전이 거의 즉시 (인필트레이터)
88. 폭발성 혼합물(충전 5 소모·비무장 공격·1.0에서 계수 100→408%·점화된 적에게 미니 플라스크 추가) + 화염꽃(점화 시 자해, 화염 스킬 레벨↑) + 지속 가능 영업/탈출 전략(회피도 100%) → 무기 없이 점화 순서가 딜 (패스파인더)
89. 딱정벌레 이빨(접근 거리에 들어오는 적 출혈 격화 + 출혈 적 50% 밀쳐내기 + 딱정벌레 무리 부여) + 딱정벌레 무리(시신 먹으면 딱정벌레 2마리씩 부화→폭발로 방어구 파괴) → 출혈 빌드에 방어구 파괴 자동 보충 (출혈 천공)
90. 공허의 손아귀 기술(두 손 비우고 지팡이 스킬·피해는 근접 스킬 레벨, 방어구 아이템 회피 75당 공속 1% 증폭·아이템 ES 10당 기본 치명타 +0.1%) → 방어구가 무기를 대신한다 (빈손 몽크)
91. 영혼 추출(1.0 신규: 대상의 부패를 제거해 막대한 추가 카오스 피해, 레벨20 초당 +1,516) + 부패 쌓기(역병·정수 흡수·신성한 의식·썩은 저주) → 부패가 보스전 탄약으로 (ED/역병 리치)
92. 번개 창(적중 시 2차 벼락 투사체·격분 충전 소모 시 투사체 분열) + 전압 보조(이동 1m당 전도성 충전 4·최대 40, 40개 소모 시 추가 번개 피해 40%·연쇄 +1) → 던지는 사이 이동 거리가 탄약 (아마존)
93. 이자로의 프로토타입(위해 요소 정지→2.5초마다 파동으로 발동+재무장, 쿨회복이 파동 빈도에 적용, 기폭 피해 30% 감폭) + 위해 요소(덫·창의 지대·마름쇠의 발자취) + 전문적인 계획(쿨회복 30%·재사용 횟수 +1) + 재무장 II(35% 자가 재무장) → 덫 충전 제약을 없애고 계속 터지는 함정 폭격기 (인필트레이터)
94. 자애/혼돈의 화신(공격의 100% 카오스 전환·카오스가 점화 유발·점화가 카오스 피해) + 서리화염(동결된 대상 점화 시 동결 전부 소모해 점화 강도 25%+증폭, 일반 50%·고유 100%) + 겨울의 추위 동결 → 차율라의 전령 폭발이 카오스 점화로 변신(위축되는 분해 키스톤은 제거) · 셋1은 부패 적립용 +스킬 레벨, 셋2는 피해 증폭
95. 죽음의 손길(소환수의 모든 피해가 동결 축적에 반영·소환수 부활 시 불경한 힘·부활 가속) + 얼음의 심장(접근한 적 전부 냉각·동결 한계치 10~20% 감폭) → 번개·카오스 스펙터가 화면을 얼리고 부활할 때마다 추가 카오스 버프
96. 아코의 대답(종 생성 타격 스킬 선대 강화·종 제한 +2·종 원소 상태 이상 면역·이 무기 명중은 종 파괴 횟수 미반영) + 폭풍의 종(10회 명중 후 파괴·1~3개 제한) + 무예 달인 교차 연계 → 종이 부서지지 않아 6초 내내 두들겨 패는 종 폭격 (마셜 아티스트)
97. 무기 세트 스냅샷(스킬 수정치·지속시간은 사용 순간의 세트로 고정) + 동결의 징표를 지속시간 트리 세트 2에 배정 → 표식·버프 지속시간 10→18초, 파편 청소부·광폭 같은 정신력 젬도 세트별 분리로 예산 이중 사용 (위치헌터)
98. 역류의 타살리오의 돌진(대상의 위세 하나당 폭발 피해 3% 증폭) + 적검단 깃발(접근한 적의 위세 2배) → 위세 20 보스가 40이 되어 배율 60%→120%, 보스 전용 무기 세트로 분리 (마스터 앳 암스)
99. 가시나무 강타(강타가 위해 요소 가시나무 발동) + 화살침 덫(위해 요소 활성화마다 발동) + 브루투스의 리드 스프링클러(힘 25당 5%로 녹아내린 소나기 발동, 힘 500=100%) + 우레걸음(도약 착지 시 천둥 같은 충격 강타) → 힘 스태킹 연쇄 자동폭격기 (인필트레이터)
100. 무기 숙련: 결의(6초마다 타격이 흡혈귀의 힘으로 증폭) + 전투를 위하여(증폭된 스킬로 최후의 일격 시 8초 동안 맹공) → 증폭 주기 6초 < 맹공 8초라 처치가 이어지면 맹공 영구 유지 (마스터 앳 암스)
101. 여진 확률 100% 초과 스태킹(강타 한 번이 같은 피해의 여진을 여러 번 반복) + 피의 대가(생명력 소모의 15~20%만큼 추가 물리 피해 + 혈마법) + 양손 철퇴 쌍수로 근접 스킬 레벨 스태킹 → 스킬 레벨이 여진 원본 피해와 추가 물리 피해를 동시에 키운다 (타이탄)
102. 프로스페로의 칼날(보스 처치 시 타락 동전 낙하·최대 2개) + 동전 두 접미어('물리 피해가 고정 유발'·'고정된 적 행동 불능') → 택티션의 '우리가 원하는 그 위치'를 물리 피해 전체로 확장, 모든 물리 타격이 적을 무력화 (어쌔신)
103. 아모르 만드라고라(격노 20 소모당 드루이드의 기량 1중첩·중첩당 스킬 속도 10%, 최대 30%) + 사나운 포효 세트 2 전용(격노 소모로 매번 중첩 갱신·곰을 일으켜 세움) + 분개한 강타(변신·미기립 +0.4초+0.4초 선딜을 건너뜀) → 무기 세트 2로 선딜과 속도를 통째로 해결 (타이탄)
104. 바타이르의 복수(동결 시 격노 2당 피해의 1% 추가 냉기·15초) + 달의 공격을 세트 2 지속시간으로 ~60초 연장 + 분개한 원천(격노 상실 없음·재생) + 폴시르켈른(냉각된 적을 동결처럼 산산조각) → 냉각만으로 얼음의 전령 연쇄 (샤먼)
105. 칼날 소용돌이(6m 내 꿰뚫기 추출→칼날 생성, 독에 걸린 적에서 뽑으면 독 500% 증폭·추출 1개당 피해 +100%) + 신성 모독 반발 저주·굶주린 무리·베리시움 현현(버튼 없이 꿰뚫기 도배) + 추가 꿰뚫기 추출 단검 쌍수 + 독사의 이빨(카오스 독 무한 중첩) → 회전하는 독칼날 연쇄 (패스파인더)
106. 내파하는 충격(방어도 0 미만까지 파괴·완전 파괴 적 명중 피해 증가) + 방어구 폭발(깰 때 화염 폭발)을 주력기에, 방어구 내파(깨진 방어구 소모 시 140% 내파·고유 50% 증폭)를 재의 전령에 → 같은 '방어구 폭발' 유형 충돌을 스킬 분리로 우회 (워브링어)
107. 우상 숭배(장비의 우상 1개당 반려수 피해 10%·점유 효율 2%, 비-우상 증강물 1개당 원소 저항 -4%) + 모리오르 인빅투스(소켓 4~5개·소켓마다 저항·능력치·정신력) + 여우 우상(다른 우상에 결속 속성 부여) → 우상을 박은 개수가 그대로 반려수 딜·예산이 되는 빌드 (스피릿 워커)
108. 동혈수호자(숨겨진 노터블: 저주 효과 50% 감소·비-피해 상태 이상 35% 감소, 두 선행 노드를 찍어야 등장) + 신성화 지대(초당 5% 재생·저주 효과 50% 감소) → 저주 100% 면역 + 빙결 둔화만 남아 얼어도 구르기 가능 (1포인트 방어 기술)
109. 바람 스킬 1.0 동시 적용 규칙(회오리바람: 원소 지대와 겹치면 그 원소를 띠어 50% 추가) + 베렉의 유예/손아귀/길·조련·광분의 탄생으로 세 원소 지대 판정 강제 → 세 원소를 동시에 얹어 삼위일체·지대 향상 조건 동시 충족 (젬링·듀얼리스트)
110. 리슬라사의 감개(최대 물리 공격 피해 +30~40%·최소 물리 피해 -30%) + 무기 숙련: 신념(명중의 물리 피해에 행운 = 두 번 굴려 높은 쪽) → 낮은 값이 나올 확률이 제곱으로 줄어 상한에 확률이 몰린다 (마스터 앳 암스)
111. 날개 돌풍(강력 기절 준비 적 기절 시 권능 충전) + 지속되는 환상(구르기→환상이 맞으면 잔류물→권능 충전) + 포식(시신·빈사 적→권능 충전) + 기름 포화(권능 충전을 먹여 강화·채널 중 충전 획득 차단) + 강제적인 결과(확정 치명타) → 세 가지 경로로 모은 충전을 채널에 쏟아붓는 와이번 오라클
112. 경계 감개(적에게 걸린 저주 1개당 피해의 23~31% 추가 카오스) + 똬리를 트는 볼트(저주받은 대상에게는 대상 수 제한 없이 연쇄) + 신성 모독 2저주 + 보스 2저주 추가 + 실오라기 같은 빛(정신력 10당 주문 피해 8~12%) → 저주 개수가 곧 딜·연쇄 반경 (블러드 메이지)
113. 비호의 오로라(막아낼 시 4초에 걸쳐 방어도의 2%만큼 ES 회복) + 방어도 스태킹(26,400) + 고결한 방어막(능력치 티끌로 생명력·재생·방어도 보강) → 방어도를 올리면 방어력과 막기-기반 ES 회복이 동시에 커진다 (젬링)
114. 맹독성 종양(농포가 독 피해를 받을수록 빨리 기폭·최대 300% 증폭·범위 +1.5m, 2,071 독 피해 시 최대) + 가스 화살 구름의 카오스 독(독 제한 외 무제한 틱) + 독 폭발 화살·역병의 전령 → 먹이면 커지는 지연 폭발 농포 (패스파인더)
115. 해골 저격수 명령 가스 화살(쿨 4초·폭발 307~876%) + 1.0 '기폭' 태그 규칙(해골 방화범 명령·시체 폭발만 가스 구름 기폭) + 희생양 II(반피 전사도 폭사·7.5초 부활) + 지옥불 사냥개 3마리 명령 폭발 + 크타쉬의 봉신 마구스 저주 → 소환수 명령만으로 2단 기폭 루프 (인퍼널리스트)
