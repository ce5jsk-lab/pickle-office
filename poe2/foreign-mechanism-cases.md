# 외국 빌드 메커니즘 케이스 20

영어권 빌드 소개글 20개를 읽고 완성 세팅은 버리고 핵심 메커니즘 부품과 맞물림만 분해한 정리다 (2026-12-21).
한국어명은 poe2db 정본으로 확인된 것만 썼고, 나머지는 영어 원문 + (한국어명 미확인)이다.
버전 표기가 옛 버전이거나 1.0 생존이 확인 안 된 케이스는 그렇게 표시했다. Maxroll 원문은 검색에서 직접 열리지 않아, Maxroll 루트를 따른다고 명시한 1.0 가이드 본문으로 대체한 케이스가 있다.

## 활·석궁

### 1. Lightning Arrow 연쇄-로드 (arpgdb, "Path of Exile 2 Lightning Arrow Deadeye Build (1.0)", https://arpgdb.com/path-of-exile-2/guides/lightning-arrow-deadeye-build/ , 1.0)
[Lightning Rod (한국어명 미확인) 연쇄 대상 설치] + [Lightning Arrow (한국어명 미확인) 명중 연쇄] + [Barrage (한국어명 미확인)/Tornado Shot (한국어명 미확인) 반복·복제] = 적이 적어도 로드끼리 연쇄가 이어지는 단일 대상 연쇄망
- 로드는 적이 없어도 연쇄가 닿을 지점을 공급하고, 연쇄를 받으면 충전 후 다시 폭발한다. Lightning Arrow는 그 지연을 줄여 서로 먹여준다.
- Barrage는 로드 밭을 한 번에 깔거나 Lightning Arrow를 몰아치고, Tornado Shot은 통과한 화살을 고리형 복제 투사체로 바꾼다.
- 보스 분기: Frost Bomb (한국어명 미확인)의 Elemental Exposure (한국어명 미확인)와 Voltaic Mark (한국어명 미확인)의 Electrocute (한국어명 미확인) 연계. 치명타가 아니라 평면 번개 피해 스케일링이라 활이 약하면 그대로 무너진다.

### 2. 얼음 화살 동결-저격 (arpgdb, "Path of Exile 2 Ice Shot Deadeye Build (1.0)", https://arpgdb.com/path-of-exile-2/guides/ice-shot-deadeye-build/ , 1.0, Maxroll aer0 가이드 추종 명시)
[얼음 화살 파편 분열+동결 축적] + [Tornado Shot (한국어명 미확인) 투사체 재분열] + [Barrage (한국어명 미확인) 강화 + 저격] = 동결을 자원처럼 쌓아 저격으로 소비하는 보스 킬
- 파편은 같은 적에게 여럿 겹쳐 맞고, 토네이도를 적 앞에 두면 안에서 다시 갈라져 히트 수가 는다. 동결 자체가 방어이자 저격의 전제 조건이다.
- 저격은 동결되지 않은 적에게 쓰지 않는 것이 규칙. Barrage가 저격을 강화 상태로 유지해 "강화 상태 필요" 보조 조건도 채운다.
- 맵핑에서는 Herald of Ice (한국어명 미확인)가 동결된 적을 산산조각 폭발로 바꿔 연쇄 정리한다. 약점은 저격 타이밍과 지속 피해.

### 3. Gas Grenade 독구름 (Mobalytics, "[0.5] Gas Grenade Pathfinder", https://mobalytics.gg/poe-2/builds/dreamcore-gas-grenade-pathfinder?weaponSet=set1&ws-ngf5-f7d82102-7e77-4a44-ad24-33b67e8ae7bf=activeVariantId,9 , 0.5·작성자가 1.0에서 죽은 빌드로 보인다고 명시)
[Gas Grenade (한국어명 미확인) 독구름 지면] + [Explosive Shot (한국어명 미확인) 즉시 기폭] + [Overwhelming Toxicity (한국어명 미확인) 중독 상한 2배] = 지면이 계속 중독을 바르고 상한이 높아 단일 대상까지 버티는 독밭
- 독구름은 안에 있는 적에게 상시 중독을 적용하고 넓어진다. 명중 판정을 우회해 정확도 스케일링이 필요 없다는 것이 작성자 설명이다.
- Explosive Shot은 도화선 대기를 없애는 선택 부품. 빼면 한 버튼이 되지만 피해가 늦게 들어간다.
- 예외: Ratha's Assault (한국어명 미확인)를 Explosive Shot에 연결하면 정상 재장전이 막혀 구르기로 재장전해야 한다.

### 4. Toxic Growth 사전 설치-기폭 + Herald 루프 (Mobalytics, "Pathfinder Poisonburst Build", https://mobalytics.gg/poe-2/builds/pathfinder-poisonburst-build , 버전 미표기·1.0 생존 미확인)
[Toxic Growth (한국어명 미확인) 14개 사전 설치] + [Gas Arrow (한국어명 미확인) 일괄 기폭] + [Herald of Blood (한국어명 미확인)+Bursting Plague (한국어명 미확인)+Bleed III (한국어명 미확인) 루프] = 미리 깐 폭발물을 한 번에 터뜨리고 맵핑에서는 출혈-전염이 서로 재점화하는 중독 연쇄
- 보스전은 Vine Arrow (한국어명 미확인) 3개와 Toxic Growth 14개를 먼저 깔고 보스가 나온 뒤 Gas Arrow로 전부 터뜨리는 순서가 핵심이다.
- 루프 연결 고리: Poison III (한국어명 미확인)가 있어야 Bursting Plague를 쓰고, Bleed III가 전염에 출혈을 붙이며, 출혈한 적에서 Herald of Blood가 다시 발동해 중독을 뿌린다.
- Plaguefinger (한국어명 미확인)가 있으면 중독 magnitude에 번개·냉기 피해까지 기여해 스케일링 축이 넓어진다.

### 5. Galvanic Shards 감전-충격폭발 석궁 (Mobalytics, "Deadeye Lightning Crossbow", https://mobalytics.gg/poe-2/builds/ben-deadeye-lightning-crossbow , 버전 미표기·1.0 생존 미확인)
[Galvanic Shards (한국어명 미확인) 맵핑+감전] + [Stormcaller Arrow (한국어명 미확인) 무기 스왑 감전 공급] + [Shockburst Rounds (한국어명 미확인) 감전 소비] = 감전을 거는 손과 터뜨리는 손을 무기와 스킬로 분리한 석궁 빌드
- 잡몹은 Galvanic Shards로 정리되고 대부분 감전까지 걸리지만, 강한 적은 활 스왑 세트로 감전 세기와 지속을 따로 확보한 뒤 Shockburst Rounds로 바꾼다.
- Deadeye의 +1 투사체는 맞히는 적 수를 두 배로 만드는 커버리지 배율로 작동한다는 것이 작성자 주장이다.
- 치명적 예외: 관통 확률이 조금이라도 있으면 Stormcaller Arrow가 작동하지 않는다. 스왑 화살통에 관통이 붙으면 감전 공급 축 전체가 끊긴다.

## 주문·소환수

### 6. 카오스 DoT 전염 확산 (Mobalytics, "[1.0] ED Contagion Lich League Starter", https://mobalytics.gg/poe-2/builds/chaos-dot-lich-starter-deadrabbit?weaponSet=set1&ws-ngf5-f7d82102-7e77-4a44-ad24-33b67e8ae7bf=activeVariantId,default-variant , 1.0)
[Contagion(전염)] + [Essence Drain (한국어명 미확인)] + [Dark Effigy(어둠의 제웅)+Despair(절망)] = 죽음이 옮기는 DoT 확산 + 토템 단일딜
- 전염을 약한 적 하나에 걸어 전파자로 만들고 같은 적에 Essence Drain의 강한 카오스 DoT를 얹는다. 그 적이 죽으면 전염과 다른 카오스 디버프가 주변으로 옮겨가므로 분기점은 첫 킬이다.
- 단일 대상에서는 전파가 안 되니 어둠의 제웅 토템이 대신 때리고 절망이 카오스 저항을 깎는다.
- 약점은 마나 소모로 가이드가 직접 명시했고, 캐스트 속도가 확산 시작 속도를 좌우한다.

### 7. Spark 동결 트리거 (Mobalytics, "[1.0] Spark/Comet CoA/Spellslinger", https://mobalytics.gg/poe-2/builds/crit-spark-starter-bigdaddy , 1.0)
[Cold Infusion (한국어명 미확인) 먹인 Spark (한국어명 미확인)] + [Cast on Elemental Ailment (한국어명 미확인)] + [Comet (한국어명 미확인)] = 번개 스킬로 얼려서 혜성을 자동 발사
- Spark는 번개지만 Cold Infusion의 추가 냉기 피해와 Embitter (한국어명 미확인) 보조로 동결을 노린다. Infusion 공급이 끊기면 동결도 끊긴다.
- Cast on Elemental Ailment는 동결이 에너지를 가장 많이 주므로 동결 성공률이 Comet 발사 빈도의 상한이다. 지도 옵션의 상태이상 역치 증가가 직접 카운터다.
- 보조 트리거 Spellslinger (한국어명 미확인)는 목걸이에서 얻으며, 예산 버전조차 100~200 디바인이라고 가이드가 밝힌 고투자 빌드다.

### 8. Ice Nova Infusion 소비 (vietrpg, "Ice Nova Chronomancer: PoE2 1.0 Sorceress Build Guide", https://www.vietrpg.com/en/guides/path-of-exile-2/builds/ice-nova-chronomancer-sorceress-build , 1.0)
[Frost Bomb (한국어명 미확인)] + [Cold Infusion (한국어명 미확인)] + [Ice Nova (한국어명 미확인)/Frost Wall (한국어명 미확인)] = 자원을 벌어 한 방을 약 3배로 키우는 소비형 노바
- Frost Bomb이 4초 뒤 터지며 Cold Infusion을 남기고 다음 Ice Nova가 이를 소비해 기본 피해가 대략 3배가 된다. 보유 상한 3개, 쿨다운 6초라 매 노바를 먹일 수 없어 공급 부품을 더한다.
- Frost Wall 수정은 자체 생명력을 가진 오브젝트라 노바 피해와 넉백으로 직접 터뜨려야 한다. 적이 먼저 부수면 피해가 80% 줄어드는 예외가 있다.
- Frostbolt (한국어명 미확인) 근처 시전으로 원거리 배달이 가능하지만 이 가이드는 22레벨 이후 Frostbolt를 빼므로 초반 전용 부품이다.

### 9. 소환수 가스 폭발 (Mobalytics, "1.0 Minion Witch (WIP)", https://mobalytics.gg/poe-2/builds/p4wnyhof-minion-witch , 1.0 표기이나 WIP·1.0 생존 미확인)
[Skeletal Sniper (한국어명 미확인) 가스 구름] + [Flame Wall (한국어명 미확인) 점화] + [Raging Spirits (한국어명 미확인)] = 소환수가 깔고 본체가 점화하는 폭발 + 점화 행위 자체가 추가 소환
- 가이드 주장: 가스 구름이 본체 피해원이고 Flame Wall이 점화해 폭발시키며, 폭발 피해는 소환수 피해·레벨로 스케일링된다. Flame Wall 시전마다 Raging Spirits가 소환된다.
- 상한은 정신력이다. Sniper 1기당 정신력 비용이 있어 정신력과 +소환수 레벨이 곧 가스 양이다.
- 주의: 댓글 다수가 1.0에서 Flame Wall이 가스 구름을 점화하지 않는다고 반박해 핵심 점화 메커니즘의 1.0 생존은 미확인이다.

### 10. Hexblast 저주 기폭 (codex-wiki, "HIGHEST DAMAGE HEXBLAST CHAOS BUILD IN 0.5!", https://exile.codex-wiki.com/builds/highest-damage-hexblast-chaos-build-in-0-5-poe-2-witch , 0.5·1.0 생존 미확인)
[Despair(절망)+Impending Doom (한국어명 미확인)] + [Thunderstorm (한국어명 미확인) 감전] + [Cast on Elemental Ailment (한국어명 미확인) 자동 Hexblast (한국어명 미확인)] = 저주가 도화선이자 연료인 자동 기폭 엔진
- Hexblast는 저주 걸린 대상에게만 제대로 작동하므로 절망 유지가 전제이고, Impending Doom을 연결하면 저주 자체도 폭발 피해를 낸다. 저주가 표식과 폭탄을 겸한다.
- 감전 공급은 Spellslinger (한국어명 미확인)로 돌리는 Thunderstorm이 보장하고, 그 감전이 트리거를 채워 Hexblast를 자동 발사한다.
- 분기점: Blasphemy (한국어명 미확인) 오라로 절망을 상시 적용할 수 있는지에 대해 가이드끼리 충돌한다. 1.0에서 어느 쪽이 맞는지는 미확인이다.

## 근접

### 11. Stampede/Forge Hammer Warrior (Mobalytics, "[0.4] Woolie's FIREBRINGER", https://mobalytics.gg/poe-2/profile/rich-sun-qdp4z8/builds/0fe8530c-e624-4d77-9682-d8e5f5c483ad , 0.4·1.0 생존 미확인)
[Forge Hammer (한국어명 미확인) 설치] + [Infernal Cry (한국어명 미확인) 파쇄] + [Stampede (한국어명 미확인) 이동 타격] = 쿨다운마다 터뜨리는 망치를 축으로 굴러다니는 화염 슬램
- Forge Hammer는 던져 놓고 Infernal Cry로 shatter하는 소비 대상이고, Stampede는 그 사이를 이동하며 치는 주력이다. 착지 직후 구르기로 후딜을 끊는 게 전제다.
- 단일 대상 분기: Shockwave Totem (한국어명 미확인) 4개 + Ancestral Cry (한국어명 미확인)를 켜면 걷는 걸음마다 slam이 나가며, 작성자는 이때 걷는 쪽이 DPS가 높다고 한다.
- Sunder (한국어명 미확인)는 armour가 완전히 broken된 뒤에만 얹는 마무리다. 보스가 움직이면 단일 대상 세팅이 약 5초간 무용지물이 된다고 명시.

### 12. Shield Wall Smith (Mobalytics, "[1.0] Lundburgerr's Shield Wall Smith Leaguestarter", https://mobalytics.gg/poe-2/builds/warrior-league-start-lundburgerr?weaponSet=set1&ws-ngf5-f7d82102-7e77-4a44-ad24-33b67e8ae7bf=activeVariantId,7 , 1.0)
[Shield Wall (한국어명 미확인)] + [warcry/Shield Charge (한국어명 미확인) 기폭] + [방패 armour 수치] = 무기 피해가 아닌 방패 방어력이 곧 공격력인 벽 폭발
- Shield Wall 피해는 방패 armour 값에서 나오므로 업그레이드 우선순위가 방패 하나로 수렴한다. 벽을 깔고 터뜨리는 2버튼 구조다.
- Ahn's Citadel (한국어명 미확인) + Kaom's Madness (한국어명 미확인) 조합이 클리어 범위를 넓히는 분기점이고, 보스에서는 Close Combat II (한국어명 미확인)로 교체한다.
- Smith of Kitava (한국어명 미확인)의 Coal Stoker (한국어명 미확인)는 fire resistance를 쌓으면 다른 원소 저항까지 캡이 돼 자원이 rarity로 전환된다. 90레벨 이후 스케일링이 약하다고 명시.

### 13. Ice Strike Invoker (POE2FIX, "PoE 2 Ice Strike Invoker Build: Monk Endgame Setup", https://www.poe2fix.com/2026/12/poe-2-ice-strike-invoker-monk-build.html , 1.0)
[Ice Strike (한국어명 미확인) 동결] + [Combat Frenzy (한국어명 미확인)→Resonance (한국어명 미확인) 충전 변환] + [Falling Thunder (한국어명 미확인)/Charged Staff (한국어명 미확인) 소비] = 동결이 충전을 만들고 충전을 번개로 바꿔 쓰는 냉기·번개 순환
- Ice Strike는 물리 80%를 냉기로 전환하고 동결이 Herald of Ice (한국어명 미확인) 폭발과 Frenzy Charge 생성을 동시에 공급한다. 단 Combat Frenzy는 약 6~7초에 1회 내부 쿨다운이 상한이다.
- 핵심 우회: Power Charge를 직접 만들지 않고 Frenzy Charge를 Resonance로 변환해 받는다. 동결 어려운 보스는 무기 세트 2가 Parried 소비를 흉내 내 충전을 강제 생성한다.
- 소비처는 Charged Staff(충전당 6초 버프)와 Falling Thunder(충전당 투사체 3개)로 갈린다. Elemental Focus (한국어명 미확인)를 붙이면 동결이 죽어 순환 전체가 끊긴다.

### 14. Tempest Flurry Acolyte (Mobalytics, "Tempest Flurry - CI - ES/EV - Acolyte of Chayula", https://mobalytics.gg/poe-2/profile/silent-key-a5taf5/builds/2010d08c-807d-47b2-8c68-978782abdd1e , 버전 미표기·1.0 생존 미확인)
[Tempest Flurry (한국어명 미확인) 연타 combo 축적] + [Tempest Bell (한국어명 미확인) 소비] + [Herald of Ice/Herald of Thunder (한국어명 미확인) 연쇄 폭발] = 빠른 연타를 종 타격으로 증폭하는 콤보 소비형
- Tempest Flurry를 눌러 둔 채 combo가 차는 즉시 Tempest Bell을 다시 까는 것이 보스전 전부다. 가이드 본문이 얇아 combo 상한·소비량은 확인되지 않았다.
- 클리어는 본체 타격이 아니라 두 Herald의 연쇄 폭발이 담당하는 구조로 서술된다.
- 방어 분기는 Chaos Inoculation (한국어명 미확인)으로 chaos resistance를 버리고 energy shield/evasion에만 투자하는 것이다.

### 15. Flicker Strike Monk (Mobalytics, "1.0: Flicker Strike Monk Endgame", https://mobalytics.gg/poe-2/builds/flicker-strike-monk-endgame-medieval-marty , 1.0)
[Whirling Assault (한국어명 미확인) Power Charge 생성] + [Charged Staff (한국어명 미확인) 버프] + [Flicker Strike (한국어명 미확인)/Falling Thunder (한국어명 미확인) 소비] = 충전 모아 화면을 건너뛰며 지우는 순간이동 연타
- 먼저 Charged Staff를 켜 60초 버프를 확보한 뒤 다시 Whirling Assault로 충전을 채워 Flicker Strike에 쓰는 2단계 순서가 핵심이다. Falling Thunder는 무작위 이동이 위험할 때의 대체 소비처다.
- 전직 노드가 combo 획득량을 늘리고 모든 스킬에서 combo를 얻게 해 충전 공급을 보조한다.
- 예외·미확인: 댓글에서 1.0 Power Charge 6개 가능 여부와 충전 부족으로 Flicker Strike가 끊긴다는 반박이 다수 확인됐다. 공급이 소비를 따라가는지는 확정할 수 없다.

## 나머지 계열·특이 메커니즘

### 16. Grenade Tactician (Mobalytics, "1.0 Grenade Mercenary", https://mobalytics.gg/poe-2/builds/p4wnyhof-grenade-mercenary , 1.0)
[Explosive Grenade (한국어명 미확인) + Multishot I (한국어명 미확인)] + [Supporting Fire (한국어명 미확인)/Mortar Cannon (한국어명 미확인) 대리 투척] + [Oil Grenade (한국어명 미확인)·War Banner (한국어명 미확인) 노출/버프] = 본인은 이동하며 수류탄과 대리물이 겹쳐 터지는 비치명타 광역 화력
- Multishot I로 수류탄 1개가 3개가 되어 무기 flat damage가 3번 적용된다. 치명타를 버리고 flat·물리%·원소 피해에 몰빵하는 구조다.
- 분기점: 1.0에서 수류탄은 발사된 수류탄마다 쿨다운을 소비하도록 바뀌어 추가 투사체가 공짜가 아니며, Mortar Cannon도 쿨다운을 공유한다.
- 신관 지연이 약점이라 즉발 스킬로 메우고, Supporting Fire는 소환수 스킬이라 +소환수 레벨로 스케일되지만 시전 중 구르기가 불가하다.

### 17. Lightning Spear Amazon (arpgdb, "Lightning Spear Amazon Build (1.0)", https://arpgdb.com/path-of-exile-2/guides/lightning-spear-amazon-build/ , 1.0, Maxroll Crouching_Tuna 기반 명시)
[Lightning Spear (한국어명 미확인) 2차 투사체 아크] + [Storm Lance (한국어명 미확인) 3개 설치 + Explosive Spear (한국어명 미확인) 기폭] + [Frenzy Charge 공급/소비 + Amazon Penetrate (한국어명 미확인)] = 맵은 아크 연쇄, 보스는 설치-기폭 버스트, 정확도가 곧 피해
- Lightning Spear 본체가 명중 시 2차 투사체로 쪼개져 주변 전체에 번개 아크를 뿌리는 게 클리어 엔진이다. Storm Lance는 상한 3개, 4개째는 가장 오래된 것을 교체하므로 과투척 금지다.
- Frenzy Charge는 초반 Parry→Disengage (한국어명 미확인), 후반 Sniper's Mark (한국어명 미확인)로 공급해 Storm Lance에 소비한다.
- Amazon Penetrate가 무기 Accuracy Rating을 피해로 전환해 정확도 높은 창이 최우선 업그레이드가 되는 역전 스케일링이다.

### 18. Rake/Bleed Huntress (MMOSO, "PoE 2 1.0 Bleed Huntress Leveling Build Guide", https://www.mmoso.com/news/path-of-exile-2-bleed-huntress-leveling-build-guide , 1.0 표기·통화 판매 사이트라 수치 신뢰도 낮음)
[Rake (한국어명 미확인) 확정 출혈] + [Blood Loss (한국어명 미확인) 축적 대기] + [Blood Hunt (한국어명 미확인) 소비 폭발 / Herald of Blood (한국어명 미확인) 연쇄 폭발] = 찌르고 빠져서 출혈을 저축한 뒤 한 번에 인출하는 히트앤런
- Rake는 확률 없이 출혈을 확정 부여하고 거리에서 쓸수록 강한 출혈이 걸린다. 가이드의 1.0 변경 수치는 미검증이다.
- Blood Hunt는 축적된 Blood Loss와 출혈 자체를 소비하므로 출혈 직후 쓰면 손해다. 빠져서 축적을 기다리는 타이밍이 곧 DPS다.
- 팩 클리어는 Herald of Blood 폭발이 담당하고, 정지한 보스에게는 Aggravate (한국어명 미확인)로 이동 시 추가 출혈 피해를 인위적으로 켜는 게 분기점이다.

### 19. Exsanguinate Blood Mage (Raegrok, "PoE 2 1.0 Exsanguinate Blood Mage", https://www.raegrok.com/guides/poe2-exsanguinate-blood-mage/ , 1.0)
[Exsanguinate (한국어명 미확인) 생명 코스트 연쇄] + [Vitality Siphon (한국어명 미확인) 흡혈 + Life Remnants (한국어명 미확인) 초과 회복] + [Bushwhack (한국어명 미확인) Pin + Screamcatcher (한국어명 미확인) 무력화] = 생명력을 연료로 태우며 적을 고정시켜 일방적으로 갈아버리는 구조
- Exsanguinate는 마나 0·생명 5% 코스트에 기본 치명타 15%이고, Vitality Siphon 흡혈이 코스트를 상쇄하며 Life Remnants가 생명을 100% 이상으로 초과시켜 풀 생명 조건 보조가 상시 켜진다.
- Bushwhack이 모든 물리 피해를 Pin으로 만들고 Screamcatcher가 Pin된 적을 Pacify하며 추가 타격을 발동한다. 방어와 추가 피해가 같은 상태이상에서 나온다.
- Crimson Power (한국어명 미확인)는 몸통 방어구 에너지 보호막을 최대 생명에 더해 ES 장비가 곧 생명 장비가 된다. Pin 불가·회복 감소 지도 옵션에서 엔진이 직접 무너진다.

### 20. Time Freeze Flameblast Chronomancer (GamersTogether, "Chronomancer Build Guide PoE2 1.0 – Flameblast (Expert)", https://poe2.gamerstogether.cz/en/build-guides/sorceress-chronomancer-expert/ , 1.0)
[Flameblast (한국어명 미확인) 10단계 채널링] + [Time Freeze (한국어명 미확인) 정지 창] + [Astral Projection (한국어명 미확인) 원격 기폭] = 채널링의 무방비 시간을 시간 정지로 사서 최대 단계 폭발을 꽂는 구조
- Flameblast는 채널링 단계가 쌓일수록 범위·피해가 커지지만 그만큼 제자리 무방비다. Time Freeze로 적을 멈춘 창 안에서 풀차지를 완성하는 게 핵심 교환이다.
- Astral Projection으로 폭발 위치를 조준점으로 옮겨 거리를 확보한다. 1.0에서 Flameblast 쿨다운이 삭제돼 반복 충전이 가능하다.
- 상한: 같은 적에게 Time Freeze를 반복하면 지속이 짧아져 보스전 자원 관리가 필요하고, 정지 창 밖에서는 빠른 적에게 채널링이 끊긴다.
