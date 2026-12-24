# 외국 빌드 메커니즘 케이스 20개 — 쉬운 정리

당연한 조합을 어떻게 비틀어서 어떤 상승 효과를 냈는지가 포인트다.

1. Poison 스택 + Necrotic Poison 변환 = 상한 밖으로 옮겨 상한 우회
2. Ice Shot 동결 + 상태이상 배율 환전 = 희석되는 flat을 배율로 바꾸기
3. Stormblast 기폭 + Mirage Archer 회피 발동 = 방어 동작이 기폭 버튼
4. Herald of Ice + Armour Explosion 경유 = 연쇄 금지 규칙 우회
5. Lightning Spear 소모 + Electrocute 공급 = 공격이 다음 자원을 스스로 공급
6. Parry 루프 + Greentusk 2자루 위치 분리 = 공급 단계 삭제
7. Herald of Chayula + 세트 분리 = Freeze가 점화 연료로 전환
8. Shield Wall + 분신 대리 설치 = 근접 벽의 원거리 자동화
9. Oro's Sacrifice 자해 + 상한 유지 = 자해가 Frenzy 공급기로 전환
10. Shockwave Totem 마나 비용 + Font of Mana 장착 = 비용 먹는 대리인이 공급원으로
11. Infernal Legion 자해 오라 + 무기 교체 = 교체가 소환수 전체 회복 버튼
12. Exsanguinate 생명 비용 + Zenith II 마나 조건 = 마나 조건 영구 켜짐
13. Essence Drain + bypass 25% + Eternal Life = 우회 피해 도착지 없어 삭제
14. Demon Form 자멸 스택 + 상한 제거 = 자멸 타이머가 회복 평형점으로
15. Spark + 냉기 변환 = 한 타격이 Freeze와 Shock 동시 공급
16. 식물 급수 + 치명타 재판정 = 확률을 확정으로 바꿔 버튼 삭제
17. Grim Pillars + Spell Totem 대리 시전 = 비용 지불 주체 교체로 비용 0
18. Spirit Walker 반려수 + 종류 수 상한 삭제 = 오라 중첩 동물원
19. Walking Calamity + 빈 부적 슬롯당 정신력 = 비워둘수록 자원 증가
20. Hammer of the Gods + 소비하지 않을 확률 100% = 자원 삭제

---

# 외국 빌드 메커니즘 케이스 v2 — 당연한 조합을 비튼 지점

기준: 당연한 조합을 버리는 게 아니다. 당연한 조합에 어떤 부품을 끼워 설계 의도와 다르게 쓰거나 비용·버튼·상한을 뒤집어 상승 효과를 냈는지가 포인트다.
이름은 영어 원문 유지 (한글화 패스 지시). 본문 설명은 한국어.

## 레인저/헌트리스/머서너리

### 1. 상한을 비우는 게 아니라, 상한 밖으로 옮겨서 다시 채우기
**[Gas Arrow / Toxic Growth로 Poison 스택 쌓기] + [Overwhelming Toxicity로 스택 상한 확대 + Acidic Concoction으로 Necrotic Poison 변환] = [보스에서 Poison 상한을 사실상 우회하는 누적 딜]**
공급은 Gas Arrow와 Toxic Growth 2회로 일반 Poison을 상한까지 채우는 쪽이고, 소비는 Acidic Concoction이 그 스택을 터뜨려 없애는 게 아니라 Necrotic Poison으로 바꿔 상한 계산 밖으로 빼는 쪽이다. 변환 후 일반 Poison 슬롯이 다시 비어 같은 순환을 반복할 수 있고, 보스 로테이션도 Gas Arrow → Toxic Growth x2 → Acidic Concoction 반복으로 짜여 있다. 맵핑은 Herald of Plague 확산으로 충분하지만 보스에서는 변환 순환이 핵심이며, 보스가 움직이면 처음부터 다시 깔아야 한다는 약점이 남는다.
- 출처: Poison pathfinder with gas arrow and Acidic concoction (Mobalytics, 1.0 명시, 2026-12-18 업데이트) https://mobalytics.gg/poe-2/profile/fresh-robot-jjh1h3/builds/0c164d3a-a0da-497f-8eea-d76baf4455e6

### 2. 갈라진 원소 피해를 버리지 않고 상태이상 크기로 환전하기
**[Ice Shot으로 얼리고 깨기] + [Periphery의 전 원소 피해 상태이상 기여 + Asphyxia's Wrath의 Chill Magnitude 비례 피해 증가 + Yoke of Suffering의 상태이상 종류 수 비례 + Leopold's Applause의 최대 -50% 저항 관통] = [활의 부족한 flat damage를 상태이상 스케일링으로 메우는 저예산 Ice Shot]**
보통 여러 원소 flat이 섞이면 한 원소에 집중되지 않아 희석되지만, Periphery는 모든 원소 피해가 Shock와 Freeze 같은 상태이상에 기여하게 만들어 그 희석을 상태이상 공급으로 바꾼다. Asphyxia's Wrath가 Chill Magnitude 자체를 받는 피해 증가로 바꾸고 Yoke of Suffering이 걸린 상태이상 종류 수만큼 다시 곱해주므로, Chill은 단순 둔화가 아니라 딜 배율이 된다. 최상위 구간에서는 이 고유템 조합을 고급 레어 장비로 교체한다는 점에서, 완성형이 아니라 비싼 활 없이 리그 초반을 건너는 다리로서의 비틀기다.
- 출처: 15-20D All Content Ice Shot Deadeye (Mobalytics, 2026-12-18 게시, 본문 버전 명시 미확인) https://mobalytics.gg/poe-2/builds/nickziri-cheap-tanky-ice-shot-deadeye

### 3. 회피 구르기가 기폭 버튼이 되고, 유탄은 토템이 대신 던지기
**[Stormblast Bolts를 미리 박아두고 Explosive Shot으로 터뜨리기] + [Explosive Shot을 Mirage Archer에 넣어 회피 구르기로 발동 + Oil Grenade를 Mortar Cannon 메타 젬 안에 넣어 대리 발사] = [본인은 유탄을 던지지 않으면서 유탄·기폭 딜을 얻는 석궁 빌드]**
공급은 본인이 Stormblast Bolts를 보스에 미리 장전하는 것이고, 기폭은 본인이 Explosive Shot을 쏘는 대신 회피 구르기로 Mirage Archer를 불러 그 분신이 쏘게 한다. 방어 동작이 공격 트리거로 뒤집힌 지점이다. Mortar Cannon도 같은 방향으로, Oil Grenade를 안에 넣어두면 포탑이 대신 발사해 노출을 걸고 어그로까지 가져가 유탄 버튼과 위치 선정 비용을 대리 개체가 떠안는다. Stormblast Bolts는 41레벨쯤부터 실전 가능하고, 보스 등장 직후 1~2초의 숨은 피해 감소 때문에 바로 터뜨리지 말고 기다리라고 글이 경고한다.
- 출처: Path of Exile 2 Crossbow Witchhunter Build (1.0) https://arpgdb.com/path-of-exile-2/guides/crossbow-witchhunter-build/

### 4. 자기 자신과 연쇄할 수 없는 Herald를, 중간 폭발을 끼워 연쇄시키기
**[Herald of Ice로 얼어붙은 적을 깨서 얼음 폭발 일으키기] + [Armour Break III + Armour Explosion + 무기에서 얻는 추가 Physical Damage + Cold Attunement] = [Herald of Ice가 자기 폭발로 다음 Herald of Ice를 부르는 자기 연쇄]**
원래 Herald는 자기 자신이나 다른 Herald와 연쇄할 수 없고 Herald of Ice 자체는 Freeze를 걸 수 없는데, 그 사이에 Armour Explosion을 끼워 넣는다. Herald 폭발에 Physical Damage를 실어 Armour Break를 일으키면 Armour Explosion이 터지고, 그 폭발이 Herald의 보조 젬 구성을 복사한다. 복사된 폭발에 Cold Attunement으로 Cold Damage가 섞여 있어 다시 적을 얼릴 수 있고, 얼어붙은 적이 죽으면 Herald of Ice가 다시 발동한다. 금지된 연쇄를 직접 하지 않고 허용된 중간 단계 하나를 경유해 우회한 것이다.
- 출처: TANKY Lightning Spear Amazon (Mobalytics, 0.4 기준 메모, 1.0 생존 미확인) https://mobalytics.gg/poe-2/builds/tanky-lightning-spear-amazon

### 5. 번개 피해를 Shock가 아닌 Electrocute로 돌려, 소모 자원을 스스로 공급하기
**[Lightning Spear / Storm Lance가 Frenzy Charge를 소모해 강해지기] + [Kitoko's Current로 번개 타격이 Electrocution Buildup에 기여 + Combat Frenzy] = [공격 자체가 다음 공격의 소모 자원을 만드는 자기 공급 루프]**
공급과 소비가 같은 스킬 안에 있다. Lightning Spear의 번개 타격이 Kitoko's Current 때문에 Electrocute를 쌓고, Combat Frenzy가 그 Electrocute를 Frenzy Charge로 바꾸며, 다음 Lightning Spear나 Storm Lance가 그걸 소모한다. 별도 충전 수단 버튼이 사라지는 지점이다. 대가는 고유템 페널티로, Kitoko's Current에는 10~15% reduced Attack and Cast Speed가 붙어 있어 속도 손해를 감수하고 충전 공급을 사는 구조다.
- 출처: [Nerfed] Lightning Spear Amazon (Mobalytics, 버전 명시 없음, 1.0 생존 미확인) https://mobalytics.gg/poe-2/builds/fubgun-lightning-spear-amazon

## 몽크/워리어/듀얼리스트

### 6. Parry를 기다리지 않고 스스로 Parried를 만들고 소비하기
**[Parry → Engage로 Frenzy Charge 획득 → Eviscerate로 소비] + [Greentusk 2자루의 손 위치별 효과 + 무기 세트 분리] = [Parry 버튼과 타이밍 판정이 사라진 2버튼 루프]**
원래는 적 공격을 Parry해서 Parried를 붙인 뒤 Engage가 그걸 소비해야 Frenzy Charge가 생긴다. 그런데 Greentusk는 왼손에 들면 Engage 명중 시 Parried를 적용하고, 오른손에 들면 모든 명중이 Parried를 소비한 것으로 취급되면서도 디버프를 지우지 않는다. 두 자루를 같이 들면 Engage 한 번이 적용과 소비를 동시에 일으켜, 적이 공격해 주길 기다리는 공급 단계 자체가 삭제된다. Engage 전용 세트와 Eviscerate 전용 세트를 분리하면 충전용 무기의 약한 피해와 소비용 무기의 강한 피해를 서로 희생시키지 않는다.
- 출처: PoE 2 Eviscerate Build: 2-Button Master at Arms Guide (1.0) https://www.poe2fix.com/2026/12/poe-2-eviscerate-master-at-arms-build.html

### 7. Decay를 쌓는 세트와 터뜨리는 세트를 분리하고, Freeze를 점화 연료로 먹기
**[Herald of Chayula로 Decay 누적 → Dreamer's Wrath/처치로 폭발] + [무기 세트 1은 명중 횟수, 세트 2는 폭발 피해 전담 + Frostfire] = [무기 피해와 무관한 폭발이 Freeze까지 소비해 점화를 증폭]**
폭발 피해는 무기 피해가 아니라 소비한 Decay 1당 카오스 피해 1로 정해지므로, 세트 1의 단검은 피해가 아니라 공격 속도와 명중 횟수만 담당하고 Herald 폭발과 Dreamer's Wrath를 세트 2에 묶어 그쪽 패시브·장비를 폭발 피해 전용으로 쓴다. 공급과 소비를 서로 다른 무기 세트에 배정해 한 세트에서 양립할 수 없는 스탯을 동시에 최대화한 것이다. Frostfire가 남은 Freeze 소비 횟수를 전부 먹어 점화 위력을 키우므로, 적을 묶어 두는 방어 상태인 Freeze가 폭발 순간 점화 배율로 전환되는 소모 자원이 된다.
- 출처: PoE 2 Decay Stacking Monk Build: Chayula Herald Guide (1.0) https://www.poe2fix.com/2026/12/poe-2-decay-stacking-chayula-monk-build.html

### 8. 분신이 벽을 세우고, 토템이 대신 터뜨리기
**[Shield Wall을 세우고 Slam/Warcry로 깨서 폭발] + [Hollow Form 분신 대리 시전 + Shockwave Totem 기폭 + 단검/타워 실드 역할 분리] = [본인은 멀리서, 벽 설치와 기폭이 자동화된 원거리 방패 빌드]**
Shield Wall은 본인이 적 앞에 서서 세우고 직접 깨야 하는 근접 스킬인데, Hollow Form 안에 넣으면 분신들이 적 옆에 나타나 벽을 대신 세운다. 기폭도 본인이 하지 않고 Shockwave Totem이 대신 깨는데, 벽은 설치 후 0.5초 안에 깨면 피해가 80% 감소하므로 토템을 먼저 깔아 두고 벽이 그 시간 창을 지난 뒤 터지게 순서를 뒤집은 것이다. 피해는 무기 공격력이 아니라 방패 방어력 15당 추가 피해로 정해지므로 타워 실드가 사실상 무기이고, 단검은 피해가 아니라 속도만 공급하는 부품이다.
- 출처: Hollow Form Martial Artist Build: Monk (1.0) http://raiddex.com/en/path-of-exile-2/builds/hollow-form-martial-artist

### 9. 자해 페널티를 상한까지 밀어 충전 공급기로 바꾸기
**[Oro's Sacrifice의 Infernal Step으로 순간이동 연타] + [Giant's Blood로 양손검+방패 동시 장착 + Sacrificial Flame 상한 유지 + Heatproofing] = [자해가 Frenzy Charge 자동 공급과 방패 피해 전환으로 뒤집힘]**
Infernal Step은 쓸 때마다 Sacrificial Flame이 쌓이고 그만큼 타격 횟수와 피해가 늘지만 본인도 Flame당 화염 피해 400을 받는다. 보통은 페널티라 상한을 피하려 하지만 이 빌드는 반대로 Flame 3을 상시 유지한다. 상한에서는 Oro's Sacrifice가 초당 Frenzy Charge 1개를 주기 때문에 페널티 스택이 충전 공급기로 전환되고, 그 충전을 Echoing Strikes가 소비해 분신 타격을 늘린다. Giant's Blood는 요구 능력치를 3배로 만드는 대가로 양손검을 한 손에 들게 해 방패 슬롯을 여는데, 그 방패를 Chernobog's Pillar로 바꾸면 막기 확률 1%당 추가 화염 피해로 방어 스탯이 공격 스탯이 된다.
- 출처: Flicker Strike Is Back, and It's On Fire | Infernal Step Endgame Build (PoE2 1.0) https://pobarchives.com/build/nkmGhDtX

### 10. 토템이 공짜 대리가 아니라 마나를 먹는 대리인이라, 토템에게 마나를 벌어오게 하기
**[Volcanic Fissure/Earthquake로 지형을 깔고 Shockwave Totem이 그 위를 쳐서 Aftershock 유발] + [Font of Mana를 토템에 장착 + Tectonic Ground] = [비용을 먹는 대리인이 비용을 벌어오는 공급원으로 전환되고, 지형 설치 버튼까지 삭제]**
1.0에서는 토템 설치가 아니라 토템이 칠 때마다 본인 마나를 지불하므로, 토템을 늘리거나 공격 속도를 올릴수록 본인이 마른다. 그래서 Font of Mana를 토템에 붙여 토템 명중이 4m 안의 본인에게 마나를 흡혈해 오게 만든다. 비용 발생 지점과 비용 회수 지점을 같은 대리인에게 겹친 것이다. 지형 쪽도 루프가 닫혀서, Volcanic Fissure에 Tectonic Ground를 넣으면 Aftershock 자체가 Jagged Ground를 만들어 토템이 자기 연료를 스스로 재생하므로 Earthquake 버튼이 루프에서 빠진다.
- 출처: Totem Warbringer Build: Warrior (1.0) http://raiddex.com/en/path-of-exile-2/builds/totem-warbringer

## 위치/소서리스

### 11. 무기 세트 교체가 소환수 전체 회복 버튼이 되는 경우
**[Infernal Legion으로 소환수를 불태워 주변 적에게 Ignite 피해] + [Bogfelled Commoner의 높은 Life + Last Gasp + weapon swap] = [소환수가 자기 Life를 태우는 단점을 상시 풀피로 뒤집음]**
Infernal Legion 피해는 소환수 Life 기반이라 체력이 극단적으로 높은 Bogfelled Commoner를 Spectre로 쓰면 소환수 자체가 화염 오라 본체가 된다. 문제는 소환수도 같이 타죽는 것인데, 무기 세트마다 다른 Bind Spectre 젬을 배치하거나 2번 세트를 비워 두고 swap을 두 번 누르면 소환수가 새로 나와 사실상 전체 회복이 된다. Last Gasp가 버티는 몇 초 안에 swap해야 부활 페널티를 피하고, 이미 죽은 소환수는 swap해도 돌아오지 않는다.
- 출처: Kripp's Infernal Legion Infernalist (Mobalytics, 0.4 기준, 1.0 생존 미확인) https://mobalytics.gg/poe-2/builds/kripp-infernal-legion-infernalist

### 12. 비용을 생명력으로 내서 "마나 가득" 조건이 영구히 켜지는 경우
**[Exsanguinate 연쇄 타격] + [Zenith II: Mana 90% 이상일 때 30% more damage] = [조건부 보조 젬이 상시 30% more로 고정]**
보통 Zenith는 시전할수록 Mana가 빠져 스스로 조건을 깨는 구조인데, Exsanguinate는 Mana가 아니라 Life 5%를 비용으로 낸다. 그래서 아무리 연사해도 Mana는 가득 찬 채로 남아 조건이 꺼지지 않는다. 같은 Zenith II를 Screamcatcher가 발동시키는 Eternal Screams에도 달아 본체 타격과 자동 타격 양쪽에 상시 배율을 건다. Mind Over Matter를 찍으면 피격 시 Mana가 먼저 빠져 배율이 꺼지므로, 가이드는 방어 키스톤을 일부러 버린다. 비용 전환이 방어 선택까지 강제하는 케이스다.
- 출처: PoE 2 Exsanguinate Blood Mage Build: Witch 1.0 Guide (POE2FIX, 1.0.0c 기준) https://www.poe2fix.com/2026/12/poe-2-exsanguinate-blood-mage-build.html

### 13. "Energy Shield를 우회하는 피해"라는 페널티를 피해 삭제 장치로 쓰는 경우
**[Essence Drain + Contagion 카오스 지속피해] + [Soulless Form 10% + Heavy Buffer 5% + Atziri's Disdain 10%의 bypass + Eternal Life] = [받는 피해의 25%가 그냥 사라짐]**
bypass는 원래 Energy Shield를 무시하고 Life를 직접 깎는 페널티인데, Eternal Life는 Energy Shield가 남아 있는 동안 Life가 변하지 않는다고 선언한다. 우회한 피해가 도착할 곳이 없어져 25%가 통째로 무효화된다. Atziri's Disdain은 최대 Life 일부를 추가 Energy Shield로도 바꿔 주므로 Life를 올리면 방패도 커지고 삭제되는 비율의 기반도 유지되는 이중 이득이 된다. 방패가 0이 되는 순간 Eternal Life가 꺼지는 게 상한이자 약점이다.
- 출처: The Lich That Refuses to Die: ED Contagion League Starter (Path of Muffins, 1.0 표기이나 PoB 트리는 0.5 변환) https://pathofmuffins.com/build/hJoMvr5aU0

### 14. 스택 상한을 지우고 플라스크를 상시 오라로 바꿔 자멸 버프를 무한히 쌓는 경우
**[Demon Form: Demonflame 스택당 3% more spell damage, 대신 Life 소모 가속] + [Mastered Darkness로 상한 10 제거 + Reverie로 Life Flask 상시 적용] = [자멸 타이머가 회복량과의 줄다리기로 바뀌어 200스택 이상 주장]**
원래 Demonflame은 10스택 상한에 Life 소모가 늘어나는 시한부 버프인데, Mastered Darkness가 상한을 지우면 제한은 오직 회복이 소모를 따라잡는가 하나로 바뀐다. Reverie는 Life Flask를 직접 마실 수 없게 하는 대신 그 회복을 상시 적용한다. 페널티인 60~70% less Life Flask Recovery를 플라스크 회복 노드·Rawhide Belt·플라스크 옵션으로 메우는 구조라, 플라스크가 소모품에서 고정 회복 오라로 성격이 바뀐다. 실질 상한은 회복 평형점이며 장비 의존도가 크다.
- 출처: [1.0] Uncapped Demon Form - Plants - Infernalist League Starter (Mobalytics, 1.0) https://mobalytics.gg/poe-2/profile/funkehchicken/builds/1-0-wip-uncapped-demon-form-infernalist?ws-ngf5-f7d82102-7e77-4a44-ad24-33b67e8ae7bf=activeVariantId,9

### 15. 속성 변환으로 잃어야 할 상태이상을 전직 노드가 되살려 한 타격이 두 배로 충전하는 경우
**[Spark + Orb of Storms 번개 타격으로 Cast on Elemental Ailment 충전] + [Call of the Brotherhood로 번개 피해 100%를 냉기로 변환 + Shaper of Storms] = [같은 타격이 Freeze와 Shock를 동시에 공급해 Comet 자동 발동]**
변환의 당연한 대가는 원래 속성의 상태이상을 잃는 것인데, Shaper of Storms가 모든 피해가 Shock를 일으킬 수 있다고 열어 줘서 냉기로 바뀐 타격이 Freeze를 쌓으면서 Shock도 그대로 건다. Cast on Elemental Ailment 에너지는 Freeze가 Shock의 10배를 주므로, 번개 빌드가 냉기 변환 한 번으로 충전 속도의 자릿수를 바꾼다. Call of the Brotherhood 없이는 Freeze 공급이 없고, 메타 젬을 돌릴 Spirit이 모이는 58레벨 전후에야 엔진이 완성된다.
- 출처: [1.0] SKYFALL: Comet Stormweaver Sorceress (Mobalytics, 1.0.0c 기준) https://mobalytics.gg/poe-2/profile/papavonfrey-uie8qe/builds/8575d4e3-b396-464a-83a2-2c8e71643b92

## 드루이드/특이 빌드

### 16. 식물 자동 급수 — 확률을 확정으로 바꾸는 대가 지불
**[Entangle + Thunderstorm으로 식물에 물 주기] + [Oracle 전직 Forced Outcome + Cast on Critical] = [수동 급수 버튼 삭제, 원버튼 자동화]**
당연한 조합은 식물을 깔고 Thunderstorm을 직접 얹어 Overgrown시키는 것이다. 여기에 Forced Outcome을 끼우면 치명타가 나올 때까지 재판정해 사실상 매 시전이 치명타가 되고, 그 치명타가 Cast on Critical 속 Thunderstorm을 자동으로 터뜨려 식물이 스스로 물을 먹는다. 공짜가 아니라 재판정에 실패할 때마다 치명타 피해 보너스가 깎이며, 1.0에서는 그 페널티가 실패당 50% less로 커졌다. 그래서 기본 치명타 확률을 약 50%까지 올려 재판정 횟수 자체를 줄여야 엔진이 성립한다. 치명타 확률을 피해 스탯이 아니라 자동화 공급원으로 재정의하고 그 비용을 치명타 피해로 지불하는 구조다.
- 출처: Plant Oracle Build (1.0) https://arpgdb.com/path-of-exile-2/guides/plant-oracle-build/

### 17. 토템 대리 결제 — 비용을 내는 주체를 바꿔 공짜로 만들기
**[Grim Pillars로 얼음 기둥 깔고 파괴해 폭발] + [Spell Totem에 넣어 대리 시전 + Ancestral Bond] = [자원 비용 0 + 토템 상한 돌파]**
Grim Pillars는 원래 본인이 자원을 내고 기둥을 세우는 스킬인데, Spell Totem에 넣으면 토템은 마나도 생명도 그 자원도 소비하지 않아 비용이 통째로 사라진 채 무한 반복된다. Ancestral Bond가 토템 상한을 두 배로 늘리고 충전 소비까지 제거해 정신력 약 400으로 토템 6개를 상시 유지한다. 폭발 방아쇠도 비틀려 있어, 기둥 체력을 깎는 대신 동결을 소모하는 Biting Frost I를 단 1레벨 Entangle로 한 번 긁으면 기둥이 즉시 연쇄 폭발한다. Spell Totem은 정확히 14레벨에서 토템이 1개에서 2개로 늘어나는 지점이라 그 이상 올리는 건 낭비다.
- 출처: Druid Grim Pillars Totem Build (@Palsteron, 0.5 글, 1.0 생존 미확인/부정적) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-druide-grim-pillars-totem-saison-5/

### 18. 동물원 — 종류 수 제한 자체를 고유템으로 삭제
**[Spirit Walker의 반려수 소환] + [고유 홀 Sylvans Effigy] = [서로 다른 반려수 7종 동시 운용, 각자 오라 보유]**
반려수 빌드의 당연한 제약은 동시에 데리고 다닐 수 있는 반려수의 종류 수 상한이다. Sylvans Effigy는 그 상한 자체를 제거하고 Azmerian Wolf까지 추가로 얹어 7종이 각자 오라를 들고 다니는 동물원이 된다. 상승 효과는 단순히 머릿수가 아니라 오라 중첩과 Minion Splash II의 범위화로 화면 전체가 지워지는 데 있다. 무기 Tyranny's Grip을 본인 공격용이 아니라 무기 피해 일부가 반려수 피해로 넘어가는 규칙 때문에 순수하게 반려수 스탯 공급원으로 쓰는 것도 비틀림이다. 구조 전체가 이 홀 하나에 걸려 있다는 게 단점이다.
- 출처: Harambe Zoo (@Barczi POE2, 0.5 글, 1.0 생존 미확인) https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-chasseresse-companion-spirit-walker-saison-4/

### 19. 빈 슬롯이 자원 — 비워둘수록 정신력이 늘어나는 역전
**[곰 형태 Walking Calamity로 걸어 다니며 운석 비] + [Shaman 전직 Sacred Flow + 예약 순서 조작] = [부적 슬롯을 비울수록 정신력 증가, 최대 분노 초과분이 Glory로 전환]**
Sacred Flow는 빈 부적 슬롯 하나당 정신력 +40을 준다. 부적을 채우는 게 당연한 슬롯을 비워두는 쪽이 자원이 되는 역전이며, 1.0에서 부적 슬롯이 최대 6개까지 늘어나 이론상 +240까지 간다. 운용법도 비틀려 있어 정신력 스킬을 먼저 예약한 뒤 부적을 착용하는 순서로 쓰라고 안내한다. 여기에 두 번째 전환이 겹쳐, 최대 분노 상태에서 분노를 더 얻을 때 그 초과분이 Glory로 쌓이므로 상한에 닿은 자원이 버려지지 않고 다음 자원의 공급원이 된다.
- 출처: Walking Calamity Shaman Build (1.0, 2026-12-12 업데이트) https://conquestcapped.com/guides/path-of-exile-2/walking-calamity-shaman-build/

### 20. 품질 스택으로 소비 확률을 100%까지 밀어 자원 삭제
**[Hammer of the Gods — Glory를 모아 한 방] + [Gemling 전직 Advanced Thaumaturgy의 품질 효과 + Everlasting Glory] = [Glory를 소비하지 않을 확률 100%, 무한 망치]**
Hammer of the Gods의 당연한 제약은 Glory를 쌓아야 한 번 쓸 수 있다는 쿨다운성 자원 구조다. Gemling의 품질 효과는 이 스킬에 Glory를 소비하지 않을 확률을 붙이는데, 타락으로 품질 23%를 만든 젬에 전직·아이돌·목걸이 등에서 품질을 계속 얹고 Everlasting Glory 패시브 15%를 더하면 그 확률이 100%에 닿아 자원 소비 자체가 사라진다. 공급 쪽도 비틀려 있어, 원래 Glory는 기절로 얻는 게 정석이지만 Zerphi's Infamy와 생명력 비용을 단 저주를 spam해 Glory를 채우는 우회로를 쓴다. 분기점은 품질 총합이 100%에 닿는 지점이며 그 아래에서는 확률적으로 끊긴다.
- 출처: Unlimited Hammers - Gemling - Destroyed by GGG (Mobalytics, 0.5 빌드, 1.0 생존 부정적/미확인) https://mobalytics.gg/poe-2/builds/unlimited-hammers-gemling
