/* ============================================================================
   《JIU ONLINE》 v5.6.25 — 대륙 나머지 5맵 스토리 갈림길 서사 팩 v1
   jiu3d_continent_crossroads_v1.js  ·  VERSION 1.0.0  ·  의존성 0  ·  0 크레딧
   ────────────────────────────────────────────────────────────────────────────
   · 캐릭터는 레벨을 모른다 — 냄새·연기·소리·소문·성격만으로 다음 사냥터를 고른다.
   · 끝없는 대교 · 1.5 관문길 · 백은의 성채 · 벚꽃길 · 요정의 안개숲 (5맵)
   · 갈림길 19단계 + 목적지 선택 직후 이동 방식(travelMode: fight | rush)
   · 사냥터 34 + 보스룸 4 + 던전 입구 1 = 39 구역 (continent_spawns_v1.json ID 그대로)
   · localStorage 영구 1회 발동 (seenKey) · 시트/아지트 열림 중 보류(deferWhenSheetOpen)
   · 보스룸(br_lighthouse · elite_arena · e_boss · fairy_boss)은 directConfirmRequired
     — 마스터님 직접 확인 필수. autoPickByPersonality 는 절대 열지 않는다.
   · 10초 무응답 → autoPickByPersonality(리더 성향) + 성향별 travelMode 기본값
   ────────────────────────────────────────────────────────────────────────────
   사용 예 (v5.6.25 연결):
     var r = Jiu3dContinentCrossroads.evaluate({ level: 12, map: 'bridge', zoneId: 'br_mideast', sheetOpen: false });
     // r.action === 'show' → r.prompt 로 비차단 배너 표시 (블러 모달 금지)
     // 마스터님이 목적지를 고르면 travelMode 와 함께:
     var c = Jiu3dContinentCrossroads.resolveChoice(r.crossroadId, 'opt_br_east', { level: 12, zoneId: 'br_mideast', travelMode: 'rush' });
     //   → { ok:true, zoneId:'br_east', travelMode:'rush', travelModeMeta:{…}, reaction:'…', arrival:'…' }
     // 10초 무응답이면:
     var a = Jiu3dContinentCrossroads.autoPickByPersonality(r.crossroadId, '수호자', { level: 12, zoneId: 'br_mideast' });
     //   → { ok:true, zoneId:'br_mideast', travelMode:'fight', decidedBy:'auto_persona' }
     // 보스 문은 autoPick 이 절대 열지 않는다 — resolveChoice(..., { bossConfirmed:true }) 만 통과.
   ============================================================================ */
(function (global, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(global);
  else global.Jiu3dContinentCrossroads = factory(global);
})(typeof globalThis !== 'undefined' ? globalThis : this, function (global) {
  'use strict';

  var VERSION = '1.0.0';
  var SCHEMA = 'continent_crossroads_v1';
  var STORAGE_KEY = 'jiu3d_continent_xr_v1';
  var AUTO_PICK_MS = 10000;
  var PERSONA_KEYS = ['guardian', 'bold', 'greed'];
  var PERSONA_EN_ALIAS = {
    guardian: 'guardian', safe: 'guardian', guard: 'guardian', defender: 'guardian', tank: 'guardian', protect: 'guardian',
    bold: 'bold', attack: 'bold', offense: 'bold', aggressive: 'bold', curious: 'bold', brave: 'bold', daring: 'bold', explorer: 'bold',
    greed: 'greed', gold: 'greed', treasure: 'greed', loot: 'greed', greedy: 'greed'
  };
  var RISK_RANK = { low: 0, mid: 1, high: 2 };

  var DATA = /*__CONTINENT_CROSSROADS_JSON_START__*/{"schema":"continent_crossroads_v1","version":"1.0.0","title":"《JIU ONLINE》 대륙 나머지 5맵 — 스토리 갈림길 서사 팩 v1","generated":"2026-12-31","credit":0,"locale":"ko-KR","source":{"spawnsFile":"work/aden-idle-rpg/continent_spawns_v1/continent_spawns_v1.json","spawnsSchema":"continent_spawns_v1","mapsIncluded":["bridge","gateway","silver","cherry","fairy"],"mapAliasesFromBrief":{"bridge":"bridge","highway":"gateway","silver_citadel":"silver","cherry_path":"cherry","fairy_forest":"fairy"},"huntZoneCount":34,"bossZoneCount":4,"dungeonGateZoneCount":1,"zoneCount":39,"note":"브리프의 맵 별칭(highway·silver_citadel·cherry_path·fairy_forest)은 continent_spawns_v1.json 실제 맵 키(gateway·silver·cherry·fairy)로 맞췄다. 구역 이름·몬스터 구성·선공 비율·구역별 범위는 원본 실측값만 옮겼고, 인게임 문구에는 숫자·시스템 표기를 쓰지 않는다. 관문길의 녹주석 거미 회랑 입구(spider_gate)는 원본 kind 가 portal_only 라 dungeon_gate 로 따로 세었다."},"rules":{"wallRule":"캐릭터는 숫자·수치·시스템을 모른다. 냄새·연기·소리·소문·성격만으로 다음 사냥터를 고른다.","seenOnce":"갈림길마다 localStorage 영구 1회 발동(seenKey). 지나온 단계는 다시 묻지 않는다.","deferWhenSheetOpen":true,"bossDirectConfirmZones":["br_lighthouse","elite_arena","e_boss","fairy_boss"],"autoPickMs":10000,"autoPickNeverBoss":true,"skipOlderOnResolve":true,"personaDefault":"guardian","mapScope":"갈림길은 그 맵의 사냥터에 있을 때만 뜬다. 안전구역·보스룸·던전 입구·다른 맵에서는 뜨지 않는다.","travelModeRule":"목적지를 고른 직후, 가는 길을 어떻게 지날지 고른다. 수호자·신중은 잡으면서 가기가 기본이고, 공세·탐욕은 그냥 달려가기가 기본이지만 어느 성향이든 둘 다 고를 수 있다.","travelModeDefault":"fight","travelModeByPersona":{"guardian":"fight","bold":"rush","greed":"rush"},"travelModes":[{"id":"fight","label":"잡으면서 가기","desc":"가는 길에 만나는 몬스터와 교전하며 이동","icon":"sword"},{"id":"rush","label":"그냥 달려가기","desc":"교전을 피하고 최단 경로로 빠르게 질주","icon":"run"}]},"personas":{"guardian":{"key":"guardian","name":"수호자·신중","rule":"안전한 쪽 우선 — 익숙한 곳, 돌아나가기 쉬운 곳","traits":["수호자","수호","신중","겁쟁이","냉정","충성","의리파","기사도","비극적 기사도","성기사","방패","치유","절제","인내","책임"],"keywords":["수호","신중","겁","냉정","충성","의리","기사도","방패","치유","자애","절제","인내","책임","파수"]},"bold":{"key":"bold","name":"공세·호기심·대담","rule":"새 위험 구역 우선 — 아직 가보지 못한 곳, 더 험한 곳","traits":["공세","공격형","호전","호전적","호기심","대담","모험가","모험","오만","고집쟁이","광신","광기","살인자","학자","도전","개척"],"keywords":["공세","공격","호전","호기심","대담","모험","도전","개척","광기","광신","살인","오만","고집","학자","탐구"]},"greed":{"key":"greed","name":"탐욕·재물","rule":"드롭·보물·정예의 값나가는 소문 쪽 우선","traits":["탐욕","재물","수집가","상인","욕심","황금","보물","노획","탐색"],"keywords":["탐욕","재물","수집","상인","욕심","황금","보물","노획","탐색","벼락"]}},"zones":{"br_west":{"id":"br_west","name":"대교 서단","code":"BR-W","map":"bridge","kind":"hunt","band":[10,11],"aggressiveSharePct":44.0,"monsters":["오크","광산 코볼트","독 고블린","홉고블린","화염 코볼트"],"tiles":2,"camps":3,"note":"다리 서쪽 끝 두 조각. 오크·광산 코볼트 곁에 독 고블린·홉고블린·화염 코볼트가 섞인다. 무리 자리 3."},"br_midwest":{"id":"br_midwest","name":"대교 중서","code":"BR-MW","map":"bridge","kind":"hunt","band":[10,11],"aggressiveSharePct":52.0,"monsters":["오크","광산 코볼트","홉고블린","독 고블린","화염 코볼트"],"tiles":3,"camps":3,"note":"상판 세 조각. 홉고블린과 독 고블린 비중이 늘고 화염 코볼트가 끼어든다. 무리 자리 3."},"br_lighthouse":{"id":"br_lighthouse","name":"원형 등대 광장","code":"BR-C6","map":"bridge","kind":"boss","band":[13,13],"aggressiveSharePct":0.0,"monsters":[],"tiles":1,"camps":0,"note":"가운데 원형 계단 광장 한 조각. 봉화를 든 등대지기가 홀로 선다. 마스터님 직접 확인 필수.","boss":"등대지기","bossRole":"mid_boss"},"br_mideast":{"id":"br_mideast","name":"대교 중동","code":"BR-ME","map":"bridge","kind":"hunt","band":[11,12],"aggressiveSharePct":58.0,"monsters":["홉고블린","광산 코볼트","오크","화염 코볼트","독 고블린"],"tiles":3,"camps":4,"note":"등대 광장 동쪽 상판 세 조각. 홉고블린이 가장 많고 광산 코볼트·오크·화염 코볼트가 뒤따른다. 무리 자리 4."},"br_east":{"id":"br_east","name":"대교 동단","code":"BR-E","map":"bridge","kind":"hunt","band":[11,12],"aggressiveSharePct":58.0,"monsters":["홉고블린","오크","광산 코볼트","화염 코볼트","독 고블린"],"tiles":2,"camps":3,"note":"관문길로 내려서는 동단 두 조각. 홉고블린·오크·화염 코볼트가 길을 막는다. 무리 자리 3."},"meadow_w":{"id":"meadow_w","name":"관문 초원","code":"GM","map":"gateway","kind":"hunt","band":[10,12],"aggressiveSharePct":28.0,"monsters":["오크","광산 코볼트","고블린","독 고블린","홉고블린"],"tiles":22,"camps":5,"note":"관문길 첫 사냥터, 스물두 조각. 오크·광산 코볼트·고블린이 많고 독 고블린·홉고블린이 섞인다. 무리 자리 5."},"meadow_nw":{"id":"meadow_nw","name":"북서 초원","code":"NW","map":"gateway","kind":"hunt","band":[12,15],"aggressiveSharePct":56.2,"monsters":["오크","홉고블린","광산 코볼트","화염 코볼트","스켈레톤"],"tiles":21,"camps":5,"note":"북서 초원 스물한 조각. 홉고블린과 화염 코볼트, 스켈레톤이 늘었다. 무리 자리 5."},"spider_gate":{"id":"spider_gate","name":"녹주석 거미 회랑","code":"SP","map":"gateway","kind":"dungeon_gate","band":[22,26],"aggressiveSharePct":0.0,"monsters":[],"tiles":4,"camps":0,"note":"북서 끝 모퉁이 녹주석 거미 회랑 던전 입구 네 조각. 이 맵에는 몬스터가 없다. 사람이 직접 고를 때만 간다."},"woods_ne":{"id":"woods_ne","name":"동북 숲언덕","code":"EF","map":"gateway","kind":"hunt","band":[15,19],"aggressiveSharePct":100.0,"monsters":["홉고블린","스켈레톤","화염 코볼트","스켈레톤 병사","구울","코볼트 두목"],"tiles":13,"camps":5,"note":"동북 숲언덕 열세 조각. 홉고블린·스켈레톤·화염 코볼트·스켈레톤 병사·구울과 코볼트 두목. 무리 자리 5."},"ruins":{"id":"ruins","name":"요새 폐허","code":"RU","map":"gateway","kind":"hunt","band":[14,18],"aggressiveSharePct":100.0,"monsters":["스켈레톤","스켈레톤 병사","홉고블린","구울","화염 코볼트","코볼트 두목"],"tiles":4,"camps":3,"note":"대로가 관통하는 요새 폐허 네 조각. 스켈레톤·스켈레톤 병사·홉고블린·구울·화염 코볼트와 코볼트 두목. 무리 자리 3."},"guard_post":{"id":"guard_post","name":"관문 경비초소","code":"GP","map":"gateway","kind":"hunt","band":[12,14],"aggressiveSharePct":72.2,"monsters":["오크","홉고블린","스켈레톤","화염 코볼트"],"tiles":2,"camps":2,"note":"대로 남변의 작은 초소 두 조각. 오크·홉고블린·스켈레톤·화염 코볼트. 무리 자리 2."},"elite_arena":{"id":"elite_arena","name":"정예 거점 투기장","code":"EL","map":"gateway","kind":"boss","band":[20,24],"aggressiveSharePct":0.0,"monsters":[],"tiles":4,"camps":0,"note":"정예 거점 한 화면 투기장 네 조각. 버그베어 우두머리가 철제 낙하문 안에 버틴다. 마스터님 직접 확인 필수.","boss":"버그베어 우두머리","bossRole":"mid_boss"},"palisade":{"id":"palisade","name":"버그베어 목책","code":"BB","map":"gateway","kind":"hunt","band":[18,23],"aggressiveSharePct":100.0,"monsters":["구울","역병 좀비","스켈레톤 병사","해골 창병","라이칸","버그베어"],"tiles":4,"camps":3,"note":"북동 끝 모퉁이 버그베어 목책 네 조각. 구울·역병 좀비·스켈레톤 병사·해골 창병·라이칸·버그베어. 무리 자리 3."},"altar_moon":{"id":"altar_moon","name":"달빛 제단","code":"MO","map":"gateway","kind":"hunt","band":[16,20],"aggressiveSharePct":100.0,"monsters":["구울","스켈레톤 병사","역병 좀비","라이칸","화염 코볼트","저주받은 기사"],"tiles":4,"camps":3,"note":"남동 끝 모퉁이의 달빛 제단 네 조각. 구울·스켈레톤 병사·역병 좀비·라이칸·화염 코볼트와 저주받은 기사. 무리 자리 3."},"meadow_s":{"id":"meadow_s","name":"남부 초원","code":"SM","map":"gateway","kind":"hunt","band":[13,16],"aggressiveSharePct":78.9,"monsters":["홉고블린","오크","화염 코볼트","스켈레톤","스켈레톤 병사","코볼트 두목"],"tiles":15,"camps":5,"note":"남부 초원 열다섯 조각. 홉고블린이 앞장서고 오크·스켈레톤·화염 코볼트가 뒤따른다. 무리 자리 5."},"east_road":{"id":"east_road","name":"동쪽 백은 관문 도로","code":"ER","map":"gateway","kind":"hunt","band":[12,15],"aggressiveSharePct":76.8,"monsters":["홉고블린","오크","화염 코볼트","스켈레톤","스켈레톤 병사","코볼트 두목"],"tiles":12,"camps":5,"note":"백은 성채로 이어지는 동쪽 대로 열두 조각. 홉고블린·오크·화염 코볼트·스켈레톤과 코볼트 두목. 무리 자리 5."},"w_spider":{"id":"w_spider","name":"북서 바위 언덕","code":"W1","map":"silver","kind":"hunt","band":[26,35],"aggressiveSharePct":100.0,"monsters":["다크엘프 전사","버그베어","다크엘프 궁수","다크엘프 마법사","라이칸","다크엘프 수호자"],"tiles":9,"camps":4,"note":"북서 바위 언덕 아홉 조각, 녹주석 거미 회랑 입구 곁. 다크엘프 전사·버그베어·다크엘프 궁수·마법사·라이칸과 다크엘프 수호자. 무리 자리 4."},"w_meadow":{"id":"w_meadow","name":"서부 초원 옛 성벽 터","code":"W2","map":"silver","kind":"hunt","band":[15,18],"aggressiveSharePct":100.0,"monsters":["홉고블린","스켈레톤","화염 코볼트","스켈레톤 병사","라이칸"],"tiles":6,"camps":4,"note":"서부 초원 옛 성벽 터 여섯 조각. 홉고블린·스켈레톤·화염 코볼트·스켈레톤 병사·라이칸. 무리 자리 4."},"w_highway":{"id":"w_highway","name":"서문 앞 관문 진입로","code":"W3","map":"silver","kind":"hunt","band":[10,14],"aggressiveSharePct":38.0,"monsters":["오크","고블린","홉고블린","광산 코볼트","화염 코볼트","스켈레톤"],"tiles":6,"camps":4,"note":"서문 앞 관문 진입로 여섯 조각. 오크·고블린·홉고블린·광산 코볼트·화염 코볼트·스켈레톤. 무리 자리 4."},"w_bugbear":{"id":"w_bugbear","name":"버그베어 목책 본거지","code":"W4","map":"silver","kind":"hunt","band":[24,28],"aggressiveSharePct":100.0,"monsters":["라이칸","버그베어","해골 창병","다크엘프 전사","다크엘프 궁수","오우거"],"tiles":6,"camps":4,"note":"버그베어 목책 본거지 여섯 조각. 라이칸·버그베어·해골 창병·다크엘프 전사·궁수·오우거. 무리 자리 4."},"w_moon":{"id":"w_moon","name":"달빛 제단 광장 진입로","code":"W5","map":"silver","kind":"hunt","band":[21,25],"aggressiveSharePct":100.0,"monsters":["라이칸","스켈레톤 병사","구울","역병 좀비","해골 창병","저주받은 기사"],"tiles":3,"camps":3,"note":"달빛 제단 광장 진입로 세 조각. 라이칸·스켈레톤 병사·구울·역병 좀비·해골 창병과 저주받은 기사. 무리 자리 3."},"s_moon":{"id":"s_moon","name":"달빛 제단 여울","code":"W5b","map":"silver","kind":"hunt","band":[21,25],"aggressiveSharePct":100.0,"monsters":["라이칸","스켈레톤 병사","구울","역병 좀비","해골 창병","저주받은 기사"],"tiles":3,"camps":3,"note":"달빛 제단 여울 세 조각. 제단 진입로와 같은 몬스터에 저주받은 기사가 섞인다. 무리 자리 3."},"e_boss":{"id":"e_boss","name":"킹 버그베어 보스 성문","code":"E1","map":"silver","kind":"boss","band":[40,40],"aggressiveSharePct":0.0,"monsters":[],"tiles":6,"camps":0,"note":"킹 버그베어 보스 성문·심리스 아레나 여섯 조각. 왕좌 위의 킹 버그베어. 마스터님 직접 확인 필수.","boss":"킹 버그베어","bossRole":"region_boss"},"e_boss_approach":{"id":"e_boss_approach","name":"보스 성문 앞 전정","code":"E1a","map":"silver","kind":"hunt","band":[30,38],"aggressiveSharePct":100.0,"monsters":["다크엘프 전사","다크엘프 궁수","다크엘프 마법사","오우거","버그베어","다크엘프 수호자"],"tiles":3,"camps":2,"note":"보스 성문 앞 전정 세 조각. 다크엘프 전사·궁수·마법사·오우거·버그베어와 다크엘프 수호자. 무리 자리 2."},"e_meadow":{"id":"e_meadow","name":"동문 밖 초원","code":"E2","map":"silver","kind":"hunt","band":[19,22],"aggressiveSharePct":100.0,"monsters":["스켈레톤 병사","라이칸","구울","역병 좀비","화염 코볼트"],"tiles":3,"camps":3,"note":"동문 밖 초원 세 조각. 스켈레톤 병사·라이칸·구울·역병 좀비·화염 코볼트. 무리 자리 3."},"e_cherry":{"id":"e_cherry","name":"동부 벚꽃 외곽 언덕","code":"E3","map":"silver","kind":"hunt","band":[19,22],"aggressiveSharePct":100.0,"monsters":["라이칸","스켈레톤 병사","구울","역병 좀비","다크엘프 궁수","저주받은 기사"],"tiles":9,"camps":5,"note":"동부 벚꽃 외곽 언덕 아홉 조각. 라이칸·스켈레톤 병사·구울·역병 좀비·다크엘프 궁수와 저주받은 기사. 무리 자리 5."},"e_ogre":{"id":"e_ogre","name":"오우거 가마솥 야영지","code":"E4","map":"silver","kind":"hunt","band":[22,35],"aggressiveSharePct":100.0,"monsters":["오우거","버그베어","다크엘프 전사","라이칸","다크엘프 궁수","다크엘프 마법사","다크엘프 수호자"],"tiles":9,"camps":6,"note":"폐허 관문 오우거 가마솥 야영지 아홉 조각. 오우거·버그베어·다크엘프 전사·라이칸·궁수·마법사와 다크엘프 수호자. 무리 자리 6."},"s_temple":{"id":"s_temple","name":"이끼 낀 기사 석상 신전","code":"E5","map":"silver","kind":"hunt","band":[21,26],"aggressiveSharePct":100.0,"monsters":["해골 창병","역병 좀비","라이칸","구울","저주받은 기사"],"tiles":3,"camps":3,"note":"이끼 낀 기사 석상 신전·오우거 폭포 세 조각. 해골 창병·역병 좀비·라이칸·구울과 저주받은 기사. 무리 자리 3."},"s_southroad":{"id":"s_southroad","name":"남문 외곽 초원","code":"S1","map":"silver","kind":"hunt","band":[10,15],"aggressiveSharePct":38.0,"monsters":["오크","고블린","홉고블린","광산 코볼트","화염 코볼트","스켈레톤"],"tiles":5,"camps":4,"note":"남문 외곽 초원·대로·시냇물 아치교 다섯 조각. 오크·고블린·홉고블린·광산 코볼트·화염 코볼트·스켈레톤. 무리 자리 4."},"cherry_south":{"id":"cherry_south","name":"벚꽃길 하단","code":"CH-S","map":"cherry","kind":"hunt","band":[22,26],"aggressiveSharePct":100.0,"monsters":["라이칸","해골 창병","다크엘프 궁수","버그베어","구울","홉고블린"],"tiles":6,"camps":3,"note":"벚꽃길 하단 여섯 조각, 은빛 성문 앞. 라이칸·해골 창병·다크엘프 궁수·버그베어·구울·홉고블린. 무리 자리 3."},"cherry_mid":{"id":"cherry_mid","name":"벚꽃 초원","code":"CH-M","map":"cherry","kind":"hunt","band":[26,31],"aggressiveSharePct":100.0,"monsters":["다크엘프 전사","다크엘프 궁수","다크엘프 마법사","라이칸","버그베어","오우거"],"tiles":8,"camps":3,"note":"벚꽃 초원 여덟 조각, 시냇물과 쉼터. 다크엘프 전사·궁수·마법사·라이칸·버그베어·오우거. 무리 자리 3."},"cherry_north":{"id":"cherry_north","name":"안개숲 문턱","code":"CH-N","map":"cherry","kind":"hunt","band":[31,36],"aggressiveSharePct":100.0,"monsters":["오우거","다크엘프 전사","다크엘프 마법사","버그베어","다크엘프 수호자"],"tiles":6,"camps":3,"note":"안개숲 문턱 여섯 조각, 이끼 고목. 오우거·다크엘프 전사·마법사·버그베어와 다크엘프 수호자. 무리 자리 3."},"fairy_north":{"id":"fairy_north","name":"북부 안개숲","code":"F-N","map":"fairy","kind":"hunt","band":[35,38],"aggressiveSharePct":62.9,"monsters":["안개 요정","수정 정령","가시 덩굴 골렘"],"tiles":6,"camps":4,"note":"북부 안개숲 여섯 조각. 안개 요정·수정 정령·가시 덩굴 골렘. 무리 자리 4."},"fairy_west":{"id":"fairy_west","name":"서부 숲 폭포 길","code":"F-W","map":"fairy","kind":"hunt","band":[36,40],"aggressiveSharePct":68.6,"monsters":["안개 요정","수정 정령","가시 덩굴 골렘"],"tiles":6,"camps":3,"note":"서부 숲 폭포 길 여섯 조각. 안개 요정·수정 정령·가시 덩굴 골렘. 무리 자리 3."},"fairy_spring":{"id":"fairy_spring","name":"샘물 정령석 언덕","code":"F-SP","map":"fairy","kind":"hunt","band":[38,42],"aggressiveSharePct":55.9,"monsters":["수정 정령","안개 요정","가시 덩굴 골렘"],"tiles":4,"camps":3,"note":"샘물·정령석 언덕 네 조각. 수정 정령이 가장 많고 안개 요정·가시 덩굴 골렘이 섞인다. 무리 자리 3."},"fairy_east":{"id":"fairy_east","name":"동부 목책 밖 숲","code":"F-E","map":"fairy","kind":"hunt","band":[38,42],"aggressiveSharePct":76.5,"monsters":["안개 요정","가시 덩굴 골렘","수정 정령"],"tiles":3,"camps":3,"note":"동부 목책 밖 숲 세 조각. 안개 요정·가시 덩굴 골렘·수정 정령. 무리 자리 3."},"fairy_south":{"id":"fairy_south","name":"남부 거목 터널","code":"F-S","map":"fairy","kind":"hunt","band":[40,43],"aggressiveSharePct":75.8,"monsters":["가시 덩굴 골렘","안개 요정","수정 정령"],"tiles":3,"camps":3,"note":"남부 거목 터널 길 세 조각. 가시 덩굴 골렘·안개 요정·수정 정령. 무리 자리 3."},"fairy_southeast":{"id":"fairy_southeast","name":"남동 연못 수정 늪","code":"F-SE","map":"fairy","kind":"hunt","band":[42,45],"aggressiveSharePct":74.3,"monsters":["가시 덩굴 골렘","안개 요정","수정 정령"],"tiles":4,"camps":3,"note":"남동 연못·수정 늪 네 조각. 가시 덩굴 골렘·안개 요정·수정 정령. 무리 자리 3."},"fairy_boss":{"id":"fairy_boss","name":"보스 성소","code":"F-B","map":"fairy","kind":"boss","band":[46,46],"aggressiveSharePct":0.0,"monsters":[],"tiles":1,"camps":0,"note":"남서 모퉁이 보스 성소 한 조각, 기둥석 여덟 기와 제단 결정. 숲의 수호자가 홀로 선다. 마스터님 직접 확인 필수.","boss":"숲의 수호자","bossRole":"region_boss"}},"crossroads":[{"id":"cr01_bridge_west","stage":1,"map":"bridge","triggerLv":10,"sceneZone":"br_west","seenKey":"jiu3d_continent_xr_v1:seen:cr01_bridge_west","deferWhenSheetOpen":true,"title":"대교 서단 — 바다 위 첫 상판","cues":{"smell":"짠 바다 냄새 사이로, 상판 돌 틈에서 그을린 냄새가 스친다. 불꽃을 다루는 것이 이 다리 위에 산다는 뜻이다.","sound":"발밑 돌상판이 낮게 울린다. 그 아래로 파도가 부서지고, 멀리서 무언가를 끄는 듯한 긁는 소리가 들려온다.","sight":"긴 석조 상판이 수평선까지 곧게 뻗었다. 한참 떨어진 가운데 언덕 위로, 작은 등대 불빛 하나가 깜빡인다."},"openLine":"섬 쪽 포탈을 뒤로하고 상판에 발을 디뎠다. 다리 위로 바람이 거세게 가로지른다.","rumor":{"speaker":"대교의 뱃사공","text":"이 다리 위엔 발 디딜 상판만 있고, 좌우로는 바다뿐이야. 서단은 아직 오크와 광산 코볼트가 많고, 안쪽으로 갈수록 홉고블린이 늘어나지. 화염 코볼트 녀석들은 돌 틈에서 불을 뿜으니 발밑을 조심해."},"question":"상판이 끝없이 이어져 있네. 바람이 세게 부는데… 여기서 발을 묶을까, 아니면 저 등대 불빛 쪽으로 걸어가 볼까?","personaPick":{"guardian":"opt_br_west","bold":"opt_br_midwest","greed":"opt_br_midwest"},"options":[{"id":"opt_br_midwest","label":"등대 불빛 쪽으로 간다","zoneId":"br_midwest","zoneName":"대교 중서","hint":"상판 안쪽 · 화염 코볼트 주의","tags":["new","bridge"],"risk":"mid","directConfirmRequired":false,"reaction":"저 불빛도 멀지 않아. 발소리를 죽이고 상판 안쪽으로 걸어가 보자.","arrival":"상판이 조금씩 넓어지고, 앞쪽에서 홉고블린의 낄낄거림이 바람을 타고 온다."},{"id":"opt_br_west","label":"서단 상판에서 버틴다","zoneId":"br_west","zoneName":"대교 서단","hint":"익숙한 서단 · 돌아가기 쉽다","tags":["stay","safe"],"risk":"low","directConfirmRequired":false,"reaction":"아직은 서단이 발에 익어. 여기서 오크나 광산 코볼트를 상대로 발을 풀자.","arrival":"서단 상판. 파도 소리와 함께 오크 발자국이 어지럽게 찍혀 있다."}]},{"id":"cr02_bridge_midwest","stage":2,"map":"bridge","triggerLv":11,"sceneZone":"br_midwest","seenKey":"jiu3d_continent_xr_v1:seen:cr02_bridge_midwest","deferWhenSheetOpen":true,"title":"대교 중서 — 바람이 꺾이는 자리","cues":{"smell":"등대 쪽에서 탄 기름 냄새가 섞여 온다. 바람이 상판 모서리에서 꺾이며 그 냄새를 실어 나른다.","sound":"멀리서 낮게 울리는 종소리 같은 것이 바람에 섞여 들린다. 등대 광장 쪽이 분명하다.","sight":"앞쪽 상판 가운데, 원형 계단이 있고 그 위에 고대 석조 등대가 서 있다. 그 너머로 상판이 다시 이어진다."},"openLine":"상판 한가운데가 가까워졌다. 등대 불빛이 파도에 흔들리며 길을 가리킨다.","rumor":{"speaker":"등대 관리인","text":"가운데 원형 광장에 고대 석조 등대가 서 있지. 봉화를 든 등대지기가 아직 그 불을 지키고 있는데, 불빛을 보고 놈들이 광장으로 몰려든다고 하더군. 등대를 지나 동쪽 상판으로 나가면 홉고블린이 훨씬 많아져. 화염 코볼트도 그쪽에 자주 보이고."},"question":"등대 광장이 코앞이야. 동쪽 상판으로 넘어갈까, 아니면 여기 중서 상판에서 한 바퀴 더 돌까?","personaPick":{"guardian":"opt_br_midwest_r2","bold":"opt_br_mideast","greed":"opt_br_mideast"},"options":[{"id":"opt_br_mideast","label":"동쪽 상판으로 넘어간다","zoneId":"br_mideast","zoneName":"대교 중동","hint":"등대 너머 · 홉고블린이 많다","tags":["new","bridge"],"risk":"mid","directConfirmRequired":false,"reaction":"등대를 지나면 숨이 더 거칠어질 거야. 상판 끝까지 한 번 뚫어 보자.","arrival":"등대 광장을 지나 동쪽 상판에 올랐다. 홉고블린 무리가 몽둥이를 고쳐 들고 이쪽을 본다."},{"id":"opt_br_midwest_r2","label":"중서 상판에서 버틴다","zoneId":"br_midwest","zoneName":"대교 중서","hint":"익숙한 상판 · 등대가 가깝다","tags":["stay","safe"],"risk":"low","directConfirmRequired":false,"reaction":"등대 불빛이 닿는 곳이야. 여기서 오크와 광산 코볼트를 더 상대하자.","arrival":"중서 상판. 돌 틈마다 그을음이 남아 있고, 광산 코볼트가 곡괭이를 끌고 다닌다."}]},{"id":"cr03_bridge_lighthouse","stage":3,"map":"bridge","triggerLv":12,"sceneZone":"br_mideast","seenKey":"jiu3d_continent_xr_v1:seen:cr03_bridge_lighthouse","deferWhenSheetOpen":true,"title":"등대 광장 앞 — 꺼지지 않는 봉화","cues":{"smell":"탄 기름 냄새가 진해진다. 등대 쪽에서 불길이 일렁일 때마다 바람에 그을음이 실려 온다.","sound":"원형 계단 위에서 낮은 숨소리 같은 것이 들린다. 봉화가 타닥거리는 소리와 겹쳐 들린다.","sight":"원형 계단 광장 위로 고대 석조 등대가 우뚝하다. 그 기단 남쪽에, 봉화를 든 사람 그림자가 서 있다."},"openLine":"등대 광장이 한눈에 들어온다. 동쪽 상판은 아직 멀고, 광장 위에는 봉화가 꺼지지 않는다.","rumor":{"speaker":"등대 아래의 늙은 어부","text":"저 등대지기는 원래 이 다리를 지키던 마지막 파수꾼이었어. 지금은 봉화만 들고 서서, 가까이 가는 것을 다 막아선다더군. 동단 상판은 관문길로 내려서는 길목이라 홉고블린과 화염 코볼트가 유난히 많아."},"question":"등대 불빛 아래에 봉화를 든 그림자가 서 있어. 동단까지 건너갈까… 아니면 저 등대 문을 두드려 볼까?","personaPick":{"guardian":"opt_br_mideast_r3","bold":"opt_br_east","greed":"opt_br_east"},"options":[{"id":"opt_br_east","label":"동단까지 건너간다","zoneId":"br_east","zoneName":"대교 동단","hint":"동단 상판 · 관문길로 내려선다","tags":["new","bridge"],"risk":"mid","directConfirmRequired":false,"reaction":"동단만 지나면 관문길이야. 다리 끝까지 한 번에 건너가자.","arrival":"동단 상판 끝, 관문길로 내려가는 석계단이 보인다. 홉고블린과 화염 코볼트가 계단을 막고 서 있다."},{"id":"opt_br_mideast_r3","label":"등대 그늘에서 버틴다","zoneId":"br_mideast","zoneName":"대교 중동","hint":"광장 동쪽 상판 · 홉고블린이 많다","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"등대 불빛이 미치는 곳까진 발이 익어. 광장 동쪽 상판에서 한 바퀴 더 돌자.","arrival":"광장 동쪽 상판. 홉고블린과 화염 코볼트가 재를 밟으며 어슬렁거린다."},{"id":"opt_br_lighthouse","label":"등대 문을 두드린다","zoneId":"br_lighthouse","zoneName":"원형 등대 광장","hint":"봉화를 든 파수꾼 · 등대지기","tags":["boss"],"risk":"high","directConfirmRequired":true,"reaction":"봉화가 이렇게 가까이서 일렁이다니. 문을 열면 바로 싸움이다. 마음 단단히 먹어.","arrival":"원형 계단 광장. 봉화를 든 등대지기가 계단 위에서 천천히 고개를 돌린다.","gateLv":13,"bossName":"등대지기","confirmLine":"원형 계단 위, 봉화를 든 그림자가 천천히 돌아선다. 등대지기다. 정말 마주하시겠습니까?"}]},{"id":"cr04_gateway_meadow","stage":4,"map":"gateway","triggerLv":10,"sceneZone":"meadow_w","seenKey":"jiu3d_continent_xr_v1:seen:cr04_gateway_meadow","deferWhenSheetOpen":true,"title":"관문 초원 — 대교를 내려선 흙길","cues":{"smell":"상판의 소금기 대신 풀과 젖은 흙 냄새가 코를 친다. 멀리서 짐수레 기름 냄새도 섞여 있다.","sound":"초원 바람에 풀잎이 쓸리고, 동쪽 큰길에서 수레바퀴가 돌아가는 소리가 간간이 들린다.","sight":"넓은 흙길이 동쪽으로 뻗어 있고, 길가에 오래된 초소 하나가 서 있다. 멀리 동쪽 하늘 아래로 은빛 성벽이 아스라이 보인다."},"openLine":"대교에서 내려선 흙길이 초원을 가로지른다. 길은 동쪽 백은 성채 쪽으로 이어진다.","rumor":{"speaker":"대상 상인","text":"이 길이 백은 성채로 가는 관문길이야. 동쪽 도로로 나가면 짐수레가 오가는데, 요즘은 코볼트 두목이 길목에 눌러앉아 짐을 털고 다닌다더군. 길가 경비초소 쪽은 오크가 대로까지 내려와서 여관도 붐비지."},"question":"대교를 내려오니 큰길이 보이네. 동쪽 백은으로 가는 길로 갈까, 길가 경비초소로 발을 돌릴까, 아니면 초원에서 발을 풀까?","personaPick":{"guardian":"opt_meadow_w","bold":"opt_guard_post","greed":"opt_east_road"},"options":[{"id":"opt_east_road","label":"동쪽 백은 도로로 간다","zoneId":"east_road","zoneName":"동쪽 백은 관문 도로","hint":"큰길 · 코볼트 두목이 노린다","tags":["new","road","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"짐수레가 오가는 길이라더라. 코볼트 두목의 주머니를 먼저 털어 보자.","arrival":"큰길이 동쪽으로 곧게 뻗었다. 길가 덤불에서 코볼트 두목이 창을 고쳐 쥔다."},{"id":"opt_guard_post","label":"대로변 경비초소로 간다","zoneId":"guard_post","zoneName":"관문 경비초소","hint":"작은 초소 · 오크가 내려온다","tags":["new","road"],"risk":"mid","directConfirmRequired":false,"reaction":"길가에 초소가 하나 있지. 오크가 대로까지 내려온다니 발을 풀어 볼 만해.","arrival":"오래된 초소 앞. 오크와 홉고블린이 대로를 따라 어슬렁거린다."},{"id":"opt_meadow_w","label":"관문 초원에서 발을 고른다","zoneId":"meadow_w","zoneName":"관문 초원","hint":"넓은 흙길 초원 · 돌아가기 쉽다","tags":["stay","safe"],"risk":"low","directConfirmRequired":false,"reaction":"여긴 길이 넓어. 초원에서 오크와 고블린 상대로 발을 고르자.","arrival":"넓은 관문 초원. 오크와 광산 코볼트가 풀숲 사이를 거닐고 있다."}]},{"id":"cr05_gateway_guard_post","stage":5,"map":"gateway","triggerLv":12,"sceneZone":"guard_post","seenKey":"jiu3d_continent_xr_v1:seen:cr05_gateway_guard_post","deferWhenSheetOpen":true,"title":"관문 경비초소 — 북서 초원과 남부 초원","cues":{"smell":"초소 담벽에 밴 화약과 쇠 냄새가 바람에 씻겨 내려간다. 북쪽은 풀 냄새, 남쪽은 젖은 흙 냄새.","sound":"북쪽 초원에서 풀잎이 한꺼번에 쓸리는 소리가 들리고, 남쪽에서도 낮은 발굽 소리가 섞여 온다.","sight":"북서쪽으로 완만한 초원이 펼쳐지고, 남쪽으로는 대로가 초원을 가로질러 이어진다."},"openLine":"경비초소 벽에 기대어 숨을 고른다. 길은 북서쪽과 남쪽으로 갈라진다.","rumor":{"speaker":"관문 초소의 병사","text":"북서 초원은 홉고블린과 화염 코볼트가 섞여 있어. 남쪽 초원도 만만치 않은데, 거긴 코볼트 두목이 깃발을 세우고 부하들을 모은다더군. 녀석 옷자락엔 값나가는 물건이 잔뜩 달려 있다고 했어."},"question":"초소에서 길이 갈리네. 북서 초원으로 올라가 볼까, 남쪽 초원으로 내려가 볼까? 아니면 여기 초소 곁에서 버틸까?","personaPick":{"guardian":"opt_guard_post_r5","bold":"opt_meadow_nw","greed":"opt_meadow_s"},"options":[{"id":"opt_meadow_s","label":"남부 초원으로 내려간다","zoneId":"meadow_s","zoneName":"남부 초원","hint":"대로 남쪽 초원 · 코볼트 두목 깃발","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"남쪽엔 코볼트 두목이 깃발을 세웠다더라. 그 깃발부터 꺾어 보자.","arrival":"남부 초원. 홉고블린 떼 사이로 코볼트 두목의 깃발이 펄럭인다."},{"id":"opt_meadow_nw","label":"북서 초원으로 올라간다","zoneId":"meadow_nw","zoneName":"북서 초원","hint":"완만한 초원 · 홉고블린과 화염 코볼트","tags":["new","meadow"],"risk":"mid","directConfirmRequired":false,"reaction":"북서쪽 풀 냄새가 진하네. 화염 코볼트가 숨은 풀숲을 헤쳐 보자.","arrival":"북서 초원. 홉고블린이 풀숲에서 창을 들고 일어서고, 화염 코볼트가 불씨를 튀긴다."},{"id":"opt_guard_post_r5","label":"초소 곁에서 버틴다","zoneId":"guard_post","zoneName":"관문 경비초소","hint":"익숙한 초소 · 대로가 가깝다","tags":["stay","safe"],"risk":"low","directConfirmRequired":false,"reaction":"초소 담벽이 등 뒤에 있으니 마음이 놓여. 여기서 한 바퀴 더 돌자.","arrival":"관문 경비초소. 오크와 스켈레톤이 대로를 따라 지나간다."}]},{"id":"cr06_gateway_nw_ruins","stage":6,"map":"gateway","triggerLv":14,"sceneZone":"meadow_nw","seenKey":"jiu3d_continent_xr_v1:seen:cr06_gateway_nw_ruins","deferWhenSheetOpen":true,"title":"북서 초원 — 폐허와 숲언덕","cues":{"smell":"마른 돌가루 냄새와 축축한 숲 흙 냄새가 바람을 갈라 불어온다.","sound":"동북쪽 숲에서 뼈가 부딪히는 듯한 소리가 들리고, 한가운데 폐허 쪽에서 쇠가 긁히는 소리가 섞인다.","sight":"동북쪽으로 수관이 무성한 숲언덕이 솟았고, 그 앞 폐허에 무너진 성벽 틈이 보인다."},"openLine":"북서 초원 너머로 폐허의 성벽과 숲언덕이 나란히 서 있다.","rumor":{"speaker":"길 위의 순례자","text":"동북 숲언덕은 홉고블린과 스켈레톤이 그늘에 숨어 있다가 한꺼번에 달려들어. 요새 폐허는 대로가 관통하는데, 코볼트 두목이 성벽 틈에 둥지를 틀고 부하들 몫을 챙긴다더군."},"question":"동북 숲언덕은 그늘이 짙고, 앞의 요새 폐허는 성벽이 무너져 있네. 어디로 발을 옮길까?","personaPick":{"guardian":"opt_meadow_nw_r6","bold":"opt_woods_ne","greed":"opt_ruins"},"options":[{"id":"opt_ruins","label":"요새 폐허로 간다","zoneId":"ruins","zoneName":"요새 폐허","hint":"무너진 성벽 · 코볼트 두목이 둥지","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"성벽 틈에 둥지를 틀었다더라. 폐허 안쪽부터 차례로 훑어 주자.","arrival":"무너진 요새 성벽 사이로 길이 뚫려 있다. 성벽 그늘에서 코볼트 두목이 고개를 내민다."},{"id":"opt_woods_ne","label":"동북 숲언덕으로 간다","zoneId":"woods_ne","zoneName":"동북 숲언덕","hint":"무성한 수관 · 한꺼번에 달려든다","tags":["new","woods"],"risk":"high","directConfirmRequired":false,"reaction":"숲 그늘에 숨은 놈들이 한꺼번에 달려든다니… 수풀 속으로 먼저 들어가 보자.","arrival":"수관이 하늘을 덮은 숲언덕. 그늘 사이로 홉고블린과 스켈레톤이 일제히 일어선다."},{"id":"opt_meadow_nw_r6","label":"북서 초원에서 버틴다","zoneId":"meadow_nw","zoneName":"북서 초원","hint":"익숙한 초원 · 길이 넓다","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"초원이 아직 발에 익어. 여기서 한 바퀴 더 돌며 숨을 고르자.","arrival":"북서 초원. 오크와 스켈레톤이 풀밭 여기저기 흩어져 있다."}]},{"id":"cr07_gateway_ruins_altar","stage":7,"map":"gateway","triggerLv":16,"sceneZone":"ruins","seenKey":"jiu3d_continent_xr_v1:seen:cr07_gateway_ruins_altar","deferWhenSheetOpen":true,"title":"요새 폐허 — 달빛 제단 가는 샛길","cues":{"smell":"폐허 돌벽에 밴 화염 냄새 사이로, 남동쪽에서 차가운 촛불 냄새가 스며든다.","sound":"성벽 틈으로 바람이 지날 때마다, 남동쪽에서 낮은 기도 소리 같은 것이 섞여 들린다.","sight":"남동쪽 모퉁이 너머, 달빛을 머금은 듯 흰 제단이 바위 위에 세워져 있는 것이 보인다."},"openLine":"폐허를 지나 남동쪽으로 길이 튼다. 그 끝에 달빛 제단이 있다.","rumor":{"speaker":"달빛 제단을 오가던 순례자","text":"달빛 제단엔 저주받은 기사가 가끔 서 있다더군. 갑옷이 녹슬지 않아서, 그 한 벌만 챙겨도 값이 꽤 나간다고 했어. 달빛이 비칠 때만 모습을 드러내니, 제단에 닿으면 발소리를 죽여야 해."},"question":"저 앞에 달빛 제단이 보여. 저주받은 기사가 서 있다더라… 제단으로 가 볼까, 아니면 폐허에서 한 바퀴 더 돌까?","personaPick":{"guardian":"opt_ruins_r7","bold":"opt_altar_moon","greed":"opt_altar_moon"},"options":[{"id":"opt_altar_moon","label":"달빛 제단으로 간다","zoneId":"altar_moon","zoneName":"달빛 제단","hint":"흰 제단 · 저주받은 기사가 선다","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"녹슬지 않은 갑옷이라더라. 제단 위의 기사를 먼저 보자.","arrival":"달빛이 머문 흰 제단. 제단 곁에 선 저주받은 기사가 천천히 검을 든다."},{"id":"opt_ruins_r7","label":"폐허에서 한 바퀴 더 돈다","zoneId":"ruins","zoneName":"요새 폐허","hint":"익숙한 폐허 · 성벽 틈이 많다","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"폐허 골목이 아직 발에 익어. 여기서 스켈레톤과 홉고블린을 더 상대하자.","arrival":"요새 폐허. 스켈레톤 병사가 무너진 성벽 틈에서 기어 나온다."}]},{"id":"cr08_gateway_moon_and_gate","stage":8,"map":"gateway","triggerLv":18,"sceneZone":"altar_moon","seenKey":"jiu3d_continent_xr_v1:seen:cr08_gateway_moon_and_gate","deferWhenSheetOpen":true,"title":"남동 끝 — 버그베어 목책과 녹주석 거미 회랑","cues":{"smell":"짐승 가죽과 피 냄새가 바람을 타고 북동쪽에서 넘어온다. 서늘한 돌 냄새도 섞여 있다.","sound":"북동쪽에서 낮은 으르렁거림이 가끔 들리고, 북서쪽 절벽 쪽에서 바람이 좁은 틈을 통과하는 소리가 난다.","sight":"북동쪽 모퉁이에 나무 목책이 빽빽하고, 북서쪽 끝 절벽 아래로 검은 동굴 입구가 보인다."},"openLine":"제단 너머로 구역 끝 모퉁이들이 보인다. 목책이 있는가 하면, 동굴 입구도 있다.","rumor":{"speaker":"버그베어 목책에서 도망친 사냥꾼","text":"북동 끝 목책은 버그베어들의 아지트야. 구울과 역병 좀비까지 섞여 있어서 한 화면이면 뼈도 못 추릴 지경이고. 북서 끝 모퉁이엔 녹주석 거미 회랑 입구가 있는데, 그 안쪽은 아직 아무도 못 훑었다더라. 남쪽 한가운데 투기장에선 버그베어 우두머리가 철제 낙하문을 걸어 잠그고 앉아 있고."},"question":"이제 구역 끝이야. 버그베어 목책으로 갈까, 북서 끝 녹주석 거미 회랑 입구로 갈까? 아니면 남쪽 투기장의 우두머리를 마주할까?","personaPick":{"guardian":"opt_altar_moon_r8","bold":"opt_palisade","greed":"opt_palisade"},"options":[{"id":"opt_palisade","label":"버그베어 목책으로 간다","zoneId":"palisade","zoneName":"버그베어 목책","hint":"목책 아지트 · 구울과 역병 좀비","tags":["new","lair"],"risk":"high","directConfirmRequired":false,"reaction":"버그베어 아지트라니. 목책 문부터 하나씩 뜯어 보자.","arrival":"빽빽한 나무 목책. 그 위로 역병 좀비와 해골 창병이 썩은 손을 내민다."},{"id":"opt_spider_gate","label":"녹주석 거미 회랑 입구로","zoneId":"spider_gate","zoneName":"녹주석 거미 회랑","hint":"북서 끝 동굴 입구 · 안쪽은 미지","tags":["new","dungeon_gate"],"risk":"high","directConfirmRequired":false,"reaction":"녹주석이 박힌 동굴이라더군. 안은 아무도 못 훑었으니… 먼저 들여다보는 건 우리지.","arrival":"북서 끝 절벽 아래, 녹주석 빛이 새어 나오는 동굴 입구가 입을 벌리고 있다."},{"id":"opt_altar_moon_r8","label":"달빛 제단에서 버틴다","zoneId":"altar_moon","zoneName":"달빛 제단","hint":"익숙한 제단 · 달빛이 머문다","tags":["stay","safe"],"risk":"high","directConfirmRequired":false,"reaction":"제단이 아직 발에 익어. 달빛이 머무는 동안 여기서 한 바퀴 더 돌자.","arrival":"달빛 제단. 스켈레톤 병사와 라이칸이 제단 주위를 어슬렁거린다."},{"id":"opt_elite_arena","label":"정예 거점 투기장 문을 연다","zoneId":"elite_arena","zoneName":"정예 거점 투기장","hint":"철제 낙하문 · 버그베어 우두머리","tags":["boss"],"risk":"high","directConfirmRequired":true,"reaction":"낙하문이 올라가면 바로 싸움이다. 곤봉 소리를 잘 들어 두어.","arrival":"철제 낙하문이 무겁게 올라간다. 투기장 한가운데서 버그베어 우두머리가 곤봉을 치켜든다.","gateLv":19,"bossName":"버그베어 우두머리","confirmLine":"철제 낙하문 너머, 커다란 그림자가 곤봉을 바닥에 끌며 일어선다. 버그베어 우두머리다. 정말 문을 올리시겠습니까?"}]},{"id":"cr09_silver_west_gate","stage":9,"map":"silver","triggerLv":10,"sceneZone":"w_highway","seenKey":"jiu3d_continent_xr_v1:seen:cr09_silver_west_gate","deferWhenSheetOpen":true,"title":"백은 서문 앞 — 은빛 성벽 아래","cues":{"smell":"성벽에 밴 석회 냄새와, 길가 초원에서 밀려오는 풀 냄새가 섞인다.","sound":"성벽 안쪽에서 인마 소리와 대장간 망치 소리가 띄엄띄엄 들려온다.","sight":"은빛으로 빛나는 성벽이 솟아 있고, 서문 아치 앞으로 넓은 석조 도로가 초원까지 이어진다."},"openLine":"관문길을 다 내려와 은빛 성벽 앞에 섰다. 성문 안쪽이 마을이고, 길은 남과 서로 갈린다.","rumor":{"speaker":"백은 경비병","text":"서문 앞 진입로는 오크와 고블린이 아직 들끓어. 서부 초원은 옛 성벽 터를 따라 홉고블린과 스켈레톤이 늘어섰고, 남문 대로는 상인들 짐수레가 오가는 길이라 길가에 떨어진 물건도 간간이 보인다더군."},"question":"드디어 백은 성문 앞이야. 서부 초원으로 갈까, 남문 대로로 돌아 나갈까? 아니면 이 진입로에서 버틸까?","personaPick":{"guardian":"opt_w_highway","bold":"opt_w_meadow","greed":"opt_s_southroad"},"options":[{"id":"opt_w_meadow","label":"서부 초원 옛 성벽 터로","zoneId":"w_meadow","zoneName":"서부 초원 옛 성벽 터","hint":"옛 성벽 터 · 홉고블린과 스켈레톤","tags":["new","ruins"],"risk":"mid","directConfirmRequired":false,"reaction":"옛 성벽 터라니. 성벽 그림자 아래부터 훑어 보자.","arrival":"무너진 옛 성벽 터. 그 위로 홉고블린과 스켈레톤이 줄지어 서 있다."},{"id":"opt_s_southroad","label":"남문 대로로 돌아 나간다","zoneId":"s_southroad","zoneName":"남문 외곽 초원","hint":"대로 · 짐수레가 오가고 아치교가 있다","tags":["new","road"],"risk":"low","directConfirmRequired":false,"reaction":"대로엔 상인 짐수레가 오간다더라. 길가에 떨어진 것부터 주워 보자.","arrival":"남문 밖 대로. 시냇물 석조 아치교 아래로 오크와 고블린이 어슬렁거린다."},{"id":"opt_w_highway","label":"서문 앞 진입로에서 버틴다","zoneId":"w_highway","zoneName":"서문 앞 관문 진입로","hint":"성문 앞 · 돌아가기 가장 쉽다","tags":["stay","safe"],"risk":"low","directConfirmRequired":false,"reaction":"성문이 코앞이야. 여기서 오크와 고블린을 상대로 발을 고르자.","arrival":"서문 앞 석조 도로. 오크와 광산 코볼트가 길가를 따라 어슬렁거린다."}]},{"id":"cr10_silver_west_meadow","stage":10,"map":"silver","triggerLv":15,"sceneZone":"w_meadow","seenKey":"jiu3d_continent_xr_v1:seen:cr10_silver_west_meadow","deferWhenSheetOpen":true,"title":"서부 초원 — 동문 밖과 벚꽃 언덕","cues":{"smell":"바람이 돌아 동쪽에서 온다. 멀리서 달콤한 꽃향기가 실려 오는 듯하다.","sound":"성벽 너머 동쪽에서 희미한 꽃잎 바스락거림이 섞여 들린다.","sight":"성벽을 넘어 동쪽 하늘 아래로, 분홍빛 언덕과 꽃잎길이 어렴풋이 보인다."},"openLine":"서부 초원 너머로 성벽이 길게 뻗었고, 그 너머 동쪽에 꽃잎이 흩날린다.","rumor":{"speaker":"백은 성벽 아래의 노점 상인","text":"동문 밖 초원엔 라이칸과 스켈레톤 병사가 많아. 그 너머 동부 벚꽃 외곽 언덕엔 저주받은 기사가 꽃잎 사이에 서 있다더군. 녹슬지 않은 갑옷 조각이 꽤 값이 나간다고 했어."},"question":"성벽 동쪽이 궁금해지네. 동문 밖 초원으로 갈까, 아니면 꽃잎 흩날리는 벚꽃 언덕으로 가 볼까?","personaPick":{"guardian":"opt_w_meadow_r10","bold":"opt_e_meadow","greed":"opt_e_cherry"},"options":[{"id":"opt_e_cherry","label":"동부 벚꽃 외곽 언덕으로","zoneId":"e_cherry","zoneName":"동부 벚꽃 외곽 언덕","hint":"꽃잎길 · 저주받은 기사가 서 있다","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"꽃잎 사이에 녹슬지 않은 갑옷이라… 그 기사부터 찾아가 보자.","arrival":"꽃잎이 눈처럼 쏟아지는 언덕. 꽃잎 사이에서 저주받은 기사가 검을 끌고 일어선다."},{"id":"opt_e_meadow","label":"동문 밖 초원으로 간다","zoneId":"e_meadow","zoneName":"동문 밖 초원","hint":"옛 성벽 터 · 라이칸과 스켈레톤","tags":["new","meadow"],"risk":"mid","directConfirmRequired":false,"reaction":"동문 밖 초원이라니. 라이칸과 스켈레톤 병사를 상대로 발을 풀어 보자.","arrival":"동문 밖 초원. 라이칸 무리가 옛 성벽 터 위를 뛰어다닌다."},{"id":"opt_w_meadow_r10","label":"서부 초원에서 버틴다","zoneId":"w_meadow","zoneName":"서부 초원 옛 성벽 터","hint":"익숙한 옛 성벽 터 · 길이 넓다","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"여긴 발이 익어. 서부 초원에서 한 바퀴 더 돌며 숨을 고르자.","arrival":"서부 초원 옛 성벽 터. 홉고블린이 성벽 틈에서 창을 내민다."}]},{"id":"cr11_silver_east_meadow","stage":11,"map":"silver","triggerLv":19,"sceneZone":"e_meadow","seenKey":"jiu3d_continent_xr_v1:seen:cr11_silver_east_meadow","deferWhenSheetOpen":true,"title":"동문 밖 초원 — 달빛 제단과 기사 석상 신전","cues":{"smell":"바람이 남서쪽에서 촛불 냄새를, 남쪽에서 이끼 냄새를 갈라 싣고 온다.","sound":"남서쪽에서 낮은 종소리, 남쪽에서 물 떨어지는 소리가 겹쳐 들린다.","sight":"남서쪽 하늘 아래 달빛을 머금은 제단이 빛나고, 남쪽에는 이끼 낀 석상들이 늘어선 신전이 보인다."},"openLine":"동문 밖 초원 한복판에서 길이 남서쪽과 남쪽으로 갈린다.","rumor":{"speaker":"백은 대도시의 약초 장수","text":"남서쪽 달빛 제단 광장 진입로엔 라이칸과 해골 창병이 넘쳐. 남쪽 신전은 이끼 낀 기사 석상이 늘어선 곳인데, 저주받은 기사가 그 사이에 섞여 있다더군. 녀석 갑옷에 밴 이끼가 약재로도 값이 나가."},"question":"달빛 제단 진입로는 남서쪽, 이끼 낀 신전은 남쪽이야. 어디로 발을 옮길까?","personaPick":{"guardian":"opt_e_meadow_r11","bold":"opt_w_moon","greed":"opt_s_temple"},"options":[{"id":"opt_s_temple","label":"이끼 낀 기사 석상 신전으로","zoneId":"s_temple","zoneName":"이끼 낀 기사 석상 신전","hint":"석상 신전 · 저주받은 기사가 섞여 있다","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"이끼 밴 갑옷이 값이 나간다더라. 석상 사이의 기사를 먼저 보자.","arrival":"이끼가 뒤덮인 기사 석상들이 늘어선 신전. 그 사이에서 저주받은 기사가 검을 든다."},{"id":"opt_w_moon","label":"달빛 제단 광장 진입로로","zoneId":"w_moon","zoneName":"달빛 제단 광장 진입로","hint":"제단 입구 · 라이칸과 해골 창병","tags":["new","altar"],"risk":"high","directConfirmRequired":false,"reaction":"제단으로 드는 길이라 더 험해. 해골 창병을 뚫고 들어가 보자.","arrival":"달빛 제단 광장으로 드는 길. 해골 창병과 라이칸이 길을 막고 서 있다."},{"id":"opt_e_meadow_r11","label":"동문 밖 초원에서 버틴다","zoneId":"e_meadow","zoneName":"동문 밖 초원","hint":"익숙한 초원 · 성벽이 가깝다","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"성벽이 가까워 돌아가기 쉬워. 초원에서 한 바퀴 더 돌자.","arrival":"동문 밖 초원. 스켈레톤 병사가 풀숲을 헤치고 걸어 나온다."}]},{"id":"cr12_silver_moon_altar","stage":12,"map":"silver","triggerLv":21,"sceneZone":"w_moon","seenKey":"jiu3d_continent_xr_v1:seen:cr12_silver_moon_altar","deferWhenSheetOpen":true,"title":"달빛 제단 입구 — 시냇물 상류와 오우거 야영지","cues":{"smell":"촛불 냄새와 함께, 남동쪽에서 타는 가마솥 냄새가 진하게 넘어온다.","sound":"남동쪽에서 가마솥이 끓는 소리와 으르렁거림이 들리고, 서쪽 시냇물이 돌을 넘는 소리가 섞인다.","sight":"남동쪽 모퉁이에 오우거 야영지의 불빛이 번쩍이고, 남서쪽 시냇물 상류는 달빛에 하얗게 빛난다."},"openLine":"달빛 제단 입구 한쪽에서 시냇물이, 다른 한쪽에서 가마솥 연기가 피어오른다.","rumor":{"speaker":"달빛 제단의 늙은 사제","text":"달빛 제단 여울은 시냇물 상류라 달빛이 물에 어려. 거기선 저주받은 기사가 물가에 서서 달빛을 받는다더군. 남동쪽 오우거 야영지엔 가마솥이 밤새 끓는데, 다크엘프 수호자가 그 곁을 지키고 있어 만만치 않아."},"question":"여울로 갈까, 아니면 가마솥 냄새 나는 오우거 야영지로 갈까? 이 입구에서 한 바퀴 더 돌아도 좋고.","personaPick":{"guardian":"opt_w_moon_r12","bold":"opt_e_ogre","greed":"opt_s_moon"},"options":[{"id":"opt_s_moon","label":"달빛 제단 여울로 간다","zoneId":"s_moon","zoneName":"달빛 제단 여울","hint":"시냇물 상류 · 저주받은 기사가 물가에","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"달빛이 물에 어리는 여울이라더라. 물가의 기사부터 보자.","arrival":"달빛이 어린 시냇물 상류. 물가에 선 저주받은 기사가 검을 들어 올린다."},{"id":"opt_e_ogre","label":"오우거 가마솥 야영지로","zoneId":"e_ogre","zoneName":"오우거 가마솥 야영지","hint":"가마솥 불빛 · 다크엘프 수호자가 지킨다","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"가마솥 냄새가 코를 찌르네. 오우거와 다크엘프 수호자를 한꺼번에 상대할 셈이야.","arrival":"폐허 관문 너머, 가마솥이 끓는 오우거 야영지. 다크엘프 수호자가 창을 들고 앞을 막는다."},{"id":"opt_w_moon_r12","label":"달빛 제단 입구에서 버틴다","zoneId":"w_moon","zoneName":"달빛 제단 광장 진입로","hint":"익숙한 진입로 · 제단이 가깝다","tags":["stay","safe"],"risk":"high","directConfirmRequired":false,"reaction":"제단 입구가 아직 발에 익어. 여기서 한 바퀴 더 돌며 숨을 고르자.","arrival":"달빛 제단 광장 진입로. 라이칸과 구울이 길을 어슬렁거린다."}]},{"id":"cr13_silver_ogre_camp","stage":13,"map":"silver","triggerLv":24,"sceneZone":"e_ogre","seenKey":"jiu3d_continent_xr_v1:seen:cr13_silver_ogre_camp","deferWhenSheetOpen":true,"title":"오우거 가마솥 야영지 — 버그베어 목책과 바위 언덕","cues":{"smell":"타는 가마솥 냄새 속에서, 북서쪽 바위 언덕의 서늘한 바람 냄새가 섞여 온다.","sound":"북서쪽 바위 능선에서 쇠 부딪히는 소리가 들리고, 북동쪽에서 목책 두드리는 소리가 섞인다.","sight":"북서쪽 바위 언덕 위로 녹주석 빛이 스치고, 북동쪽 모퉁이에 버그베어 목책 지붕이 보인다."},"openLine":"가마솥 곁에서 북쪽을 올려다보니, 바위 언덕과 목책이 나란히 서 있다.","rumor":{"speaker":"백은 대도시의 대장장이","text":"북동쪽 버그베어 목책 본거지엔 버그베어와 라이칸이 함께 산다더군. 거기 해골 창병이 끌고 다니는 창은 죄다 좋은 쇠야. 북서 바위 언덕엔 다크엘프 수호자가 서 있는데, 녀석 활과 갑옷이 이 근방에서 제일 값나간다고 했어."},"question":"북서 바위 언덕의 다크엘프 수호자, 북동 버그베어 목책 본거지… 어디로 갈까? 아니면 가마솥 곁에서 버틸까?","personaPick":{"guardian":"opt_e_ogre_r13","bold":"opt_w_bugbear","greed":"opt_w_spider"},"options":[{"id":"opt_w_spider","label":"북서 바위 언덕으로 간다","zoneId":"w_spider","zoneName":"북서 바위 언덕","hint":"녹주석 거미 회랑 곁 · 다크엘프 수호자가 지킨다","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"다크엘프 수호자의 갑옷이 제일 값나간다더라. 바위 언덕을 올라가 보자.","arrival":"바위 언덕 위, 녹주석 빛이 스치는 절벽. 다크엘프 수호자가 창을 고쳐 쥐고 돌아선다."},{"id":"opt_w_bugbear","label":"버그베어 목책 본거지로","zoneId":"w_bugbear","zoneName":"버그베어 목책 본거지","hint":"목책 본거지 · 버그베어와 라이칸","tags":["new","lair"],"risk":"high","directConfirmRequired":false,"reaction":"버그베어와 라이칸이 한 목책에 산다더라. 목책 문부터 뜯어 보자.","arrival":"버그베어 목책 본거지. 라이칸 무리가 목책 위로 뛰어오르고, 버그베어가 곤봉을 내리친다."},{"id":"opt_e_ogre_r13","label":"가마솥 곁에서 버틴다","zoneId":"e_ogre","zoneName":"오우거 가마솥 야영지","hint":"익숙한 야영지 · 불빛이 밝다","tags":["stay","safe"],"risk":"high","directConfirmRequired":false,"reaction":"가마솥 불빛이 밝아 발밑이 보여. 여기서 한 바퀴 더 돌자.","arrival":"오우거 가마솥 야영지. 오우거가 국자를 휘두르며 고개를 돌린다."}]},{"id":"cr14_silver_boss_gate","stage":14,"map":"silver","triggerLv":30,"sceneZone":"e_boss_approach","seenKey":"jiu3d_continent_xr_v1:seen:cr14_silver_boss_gate","deferWhenSheetOpen":true,"title":"보스 성문 앞 전정 — 철제 낙하문","cues":{"smell":"짐승 털과 피 냄새가 코를 찌른다. 바람이 성벽 위에서 내려와 등을 민다.","sound":"성벽 너머에서 낮고 무거운 숨소리가 규칙적으로 들린다. 철문이 가끔 쇠를 긁는다.","sight":"높은 성벽에 철제 낙하문이 박혀 있고, 그 뒤로 거대한 그림자의 윤곽이 어른거린다."},"openLine":"성벽 아래 전정에 섰다. 철제 낙하문 너머에서 무거운 숨소리가 새어 나온다.","rumor":{"speaker":"백은 성문의 노병","text":"저 낙하문 안에 킹 버그베어가 왕좌를 차지하고 앉아 있지. 놈이 내뿜는 숨소리만 들어도 성벽이 운다고 했어. 전정에도 다크엘프 수호자와 오우거가 버티고 있으니 발을 풀고 들어가야 해. 북서 바위 언덕은 아직 다크엘프 수호자가 녹주석을 지키고 있고."},"question":"철제 낙하문이 저기 있네. 북서 바위 언덕으로 돌아가 발을 다질까… 아니면 문을 열어 볼까?","personaPick":{"guardian":"opt_e_boss_approach","bold":"opt_w_spider_r14","greed":"opt_w_spider_r14"},"options":[{"id":"opt_e_boss_approach","label":"전정에서 발을 고른다","zoneId":"e_boss_approach","zoneName":"보스 성문 앞 전정","hint":"성문 앞 전정 · 다크엘프와 오우거가 버틴다","tags":["new","safe"],"risk":"high","directConfirmRequired":false,"reaction":"문 앞에서 숨부터 고르자. 다크엘프와 오우거를 상대로 발을 풀어야 해.","arrival":"보스 성문 앞 전정. 다크엘프 전사와 오우거가 낙하문 앞을 지키고 선다."},{"id":"opt_w_spider_r14","label":"북서 바위 언덕으로 되돌아간다","zoneId":"w_spider","zoneName":"북서 바위 언덕","hint":"다크엘프 수호자 · 녹주석 거미 회랑 곁","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"다크엘프 수호자가 지키는 녹주석이라… 발을 다질 겸 거기부터 다녀오자.","arrival":"북서 바위 언덕. 다크엘프 궁수가 바위 그늘에서 화살을 당긴다."},{"id":"opt_e_boss","label":"철제 낙하문을 올려다본다","zoneId":"e_boss","zoneName":"킹 버그베어 보스 성문","hint":"왕좌 위의 킹 버그베어","tags":["boss"],"risk":"high","directConfirmRequired":true,"reaction":"낙하문이 올라가면 곧바로 왕좌까지 뚫어야 해. 숨 한 번 고르고 문을 열자.","arrival":"철제 낙하문이 무겁게 올라간다. 왕좌 위에서 킹 버그베어가 곤봉을 바닥에 내리친다.","gateLv":31,"bossName":"킹 버그베어","confirmLine":"철제 낙하문 너머, 왕좌 위의 거대한 그림자가 천천히 일어선다. 킹 버그베어다. 정말 문을 올리시겠습니까?"}]},{"id":"cr15_cherry_south","stage":15,"map":"cherry","triggerLv":22,"sceneZone":"cherry_south","seenKey":"jiu3d_continent_xr_v1:seen:cr15_cherry_south","deferWhenSheetOpen":true,"title":"벚꽃길 하단 — 은빛 성문 앞","cues":{"smell":"성벽 냄새가 바람에 씻기고, 달콤한 벚꽃 향이 길 위로 내려앉는다.","sound":"꽃잎이 해자 석교 위를 스치는 소리와, 멀리서 나뭇가지가 흔들리는 소리가 들린다.","sight":"해자 석교를 지나면 벚꽃 가로수가 끝없이 이어지고, 꽃잎이 눈처럼 흩날린다."},"openLine":"은빛 성채 동문을 등지고 벚꽃길에 들어섰다. 꽃잎이 바람에 길을 덮고 있다.","rumor":{"speaker":"벚꽃 나그네","text":"이 길은 벚꽃 가로수가 하단과 상단까지 이어져. 하단엔 버그베어와 해골 창병이 섞여 있고, 중간 초원은 다크엘프 전사와 마법사가 꽃나무 그늘에 숨어 있다더군. 꽃잎이 바람에 날리면 놈들이 뒤에서 다가와."},"question":"벚꽃이 이렇게 쏟아지다니. 길을 따라 벚꽃 초원으로 올라가 볼까, 아니면 이 하단에서 한 바퀴 더 돌까?","personaPick":{"guardian":"opt_cherry_south","bold":"opt_cherry_mid","greed":"opt_cherry_mid"},"options":[{"id":"opt_cherry_mid","label":"벚꽃 초원으로 올라간다","zoneId":"cherry_mid","zoneName":"벚꽃 초원","hint":"꽃나무 그늘 · 다크엘프가 숨어 있다","tags":["new","cherry"],"risk":"mid","directConfirmRequired":false,"reaction":"꽃잎이 날리면 뒤에서 다가온다니… 발소리를 들어 가며 올라가 보자.","arrival":"꽃잎이 흩날리는 벚꽃 초원. 꽃나무 그늘에서 다크엘프 전사가 창을 들고 나온다."},{"id":"opt_cherry_south","label":"하단에서 한 바퀴 더 돈다","zoneId":"cherry_south","zoneName":"벚꽃길 하단","hint":"익숙한 하단 · 성문이 가깝다","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"성문이 가까워 돌아가기 쉬워. 하단부터 한 바퀴 더 돌자.","arrival":"벚꽃길 하단. 버그베어가 꽃잎을 밟으며 걸어 나온다."}]},{"id":"cr16_cherry_mid","stage":16,"map":"cherry","triggerLv":26,"sceneZone":"cherry_mid","seenKey":"jiu3d_continent_xr_v1:seen:cr16_cherry_mid","deferWhenSheetOpen":true,"title":"벚꽃 초원 — 시냇물을 건너 안개숲 문턱으로","cues":{"smell":"꽃향기 사이로 축축한 이끼 냄새와 발광 버섯 냄새가 섞여 온다.","sound":"시냇물이 돌을 넘는 소리 뒤로, 먼 안개 속에서 낮은 으르렁거림이 한 번씩 섞인다.","sight":"북쪽으로 이끼 낀 고목이 늘어선 길이 보이고, 그 너머 안개가 짙게 깔려 있다."},"openLine":"벚꽃 초원이 끝나는 자리, 시냇물 건너로 안개숲 문턱이 열린다.","rumor":{"speaker":"꽃잎길의 짐꾼","text":"북쪽 안개숲 문턱은 이끼 고목 사이로 오우거가 드나들어. 거기엔 다크엘프 수호자도 섞여 있어서 녀석 활과 갑옷을 노리는 사냥꾼들이 꽤 많다고 했어. 안개숲으로 넘어가는 길목도 그 문턱에 있어."},"question":"안개가 저 앞까지 내려앉았네. 안개숲 문턱으로 올라가 볼까, 아니면 벚꽃 초원에서 버틸까?","personaPick":{"guardian":"opt_cherry_mid_r16","bold":"opt_cherry_north","greed":"opt_cherry_north"},"options":[{"id":"opt_cherry_north","label":"안개숲 문턱으로 올라간다","zoneId":"cherry_north","zoneName":"안개숲 문턱","hint":"이끼 고목 · 다크엘프 수호자가 섞여 있다","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"다크엘프 수호자의 갑옷이라더라. 이끼 고목 사이를 뚫어 보자.","arrival":"이끼 낀 고목 사이로 발광 버섯이 길을 밝힌다. 그 너머에서 다크엘프 수호자가 활을 든다."},{"id":"opt_cherry_mid_r16","label":"벚꽃 초원에서 버틴다","zoneId":"cherry_mid","zoneName":"벚꽃 초원","hint":"익숙한 초원 · 시냇물과 쉼터","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"벚꽃 초원이 아직 발에 익어. 여기서 한 바퀴 더 돌며 숨을 고르자.","arrival":"벚꽃 초원. 다크엘프 마법사가 꽃나무 뒤에서 주문을 읊조린다."}]},{"id":"cr17_fairy_south_arch","stage":17,"map":"fairy","triggerLv":35,"sceneZone":"fairy_south","seenKey":"jiu3d_continent_xr_v1:seen:cr17_fairy_south_arch","deferWhenSheetOpen":true,"title":"안개숲 남단 — 부서진 아치","cues":{"smell":"짙은 안개에 젖은 이끼 냄새가 가득하다. 어딘가에서 달큰한 꽃 냄새가 섞여 온다.","sound":"안개가 발목을 스칠 때마다 잎이 바스락거린다. 멀리서 작은 종소리 같은 것이 한 번씩 들린다.","sight":"부서진 아치 너머로 안개가 벽처럼 서 있고, 그 사이로 거목들이 그림자처럼 솟아 있다."},"openLine":"안개숲 남단의 부서진 아치 앞에 섰다. 안개가 숨을 삼킬 듯 짙다.","rumor":{"speaker":"요정 약초꾼","text":"여기 안개숲에선 발밑이 잘 안 보여. 마을을 지나 북쪽으로 가면 안개 요정이 먼저 덤비고, 서쪽 폭포 길엔 가시 덩굴 골렘이 사는 거야. 샘물 정령석 언덕엔 수정 정령이 수정을 품고 있는데, 먼저 덤비지 않는 놈들이라 욕심내면 수정을 캐낼 수 있다더라."},"question":"안개가 이렇게 짙을 수가. 마을을 지나 북부 안개숲으로 갈까, 서쪽 폭포 길로 돌까, 아니면 정령석 언덕으로 갈까?","personaPick":{"guardian":"opt_fairy_north","bold":"opt_fairy_west","greed":"opt_fairy_spring"},"options":[{"id":"opt_fairy_spring","label":"샘물 정령석 언덕으로 간다","zoneId":"fairy_spring","zoneName":"샘물 정령석 언덕","hint":"수정 정령이 수정을 품고 있다 · 먼저 덤비지 않는다","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"먼저 덤비지 않는 수정 정령이라더라. 수정부터 캐낼 수 있는지 보자.","arrival":"징검다리를 건너 샘물 너머 언덕에 올랐다. 수정 정령들이 수정을 품은 채 떠 있다."},{"id":"opt_fairy_west","label":"서쪽 폭포 길로 돈다","zoneId":"fairy_west","zoneName":"서부 숲 폭포 길","hint":"폭포 길 · 가시 덩굴 골렘이 산다","tags":["new","woods"],"risk":"high","directConfirmRequired":false,"reaction":"가시 덩굴 골렘이 산다니. 안개 요정에게 들키지 않게 폭포 길로 돌자.","arrival":"폭포 소리가 안개를 뚫고 들린다. 정령석 원길 가운데서 가시 덩굴 골렘이 몸을 일으킨다."},{"id":"opt_fairy_north","label":"마을을 지나 북부 안개숲으로","zoneId":"fairy_north","zoneName":"북부 안개숲","hint":"마을 지척 · 돌아가기 가장 쉽다","tags":["new","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"마을에서 가까운 북쪽부터 발을 풀자. 안개 요정이 먼저 덤빈다니 조심해야 해.","arrival":"안개 연못을 지나 북부 안개숲에 들어섰다. 안개 요정이 안개 속에서 웃음을 흘린다."}]},{"id":"cr18_fairy_north","stage":18,"map":"fairy","triggerLv":38,"sceneZone":"fairy_north","seenKey":"jiu3d_continent_xr_v1:seen:cr18_fairy_north","deferWhenSheetOpen":true,"title":"북부 안개숲 — 동부 목책 밖과 수정 늪","cues":{"smell":"안개 연못의 축축한 냄새와 함께, 동쪽에서 달큰한 꽃 냄새가 짙게 밀려온다.","sound":"동쪽 목책 밖에서 가시가 긁히는 소리가 들리고, 남동쪽 물가에서 종소리가 잦아들며 들린다.","sight":"동쪽으로 세로로 선 목책 너머 수풀이 흔들리고, 남동쪽 연못에 수정 빛이 깜빡인다."},"openLine":"안개 연못을 지나 북부 안개숲 깊숙이 들어왔다. 목책 밖이 동쪽, 수정 늪이 남동쪽이다.","rumor":{"speaker":"안개숲의 약초꾼","text":"동쪽 목책 밖 숲엔 안개 요정과 가시 덩굴 골렘이 가시처럼 둘러 있어. 남동 연못은 수정 늪이라, 가시 덩굴 골렘과 안개 요정이 둥지를 틀고 수정 정령이 그 사이에 섞여 있지. 녀석들 수정을 캐면 꽤 짭짤하다더군."},"question":"목책 밖으로 나가는 길이 동쪽, 수정 늪이 남동쪽이야. 어디로 발을 옮길까? 북부 안개숲에서 한 바퀴 더 돌아도 좋고.","personaPick":{"guardian":"opt_fairy_north_r18","bold":"opt_fairy_east","greed":"opt_fairy_southeast"},"options":[{"id":"opt_fairy_southeast","label":"남동 연못 수정 늪으로","zoneId":"fairy_southeast","zoneName":"남동 연못 수정 늪","hint":"수정 늪 · 가시 덩굴 골렘과 안개 요정","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"수정 늪이라더라. 수정 정령 곁의 수정부터 노려 보자.","arrival":"수정 늪의 연못가. 가시 덩굴 골렘이 물을 차며 몸을 일으키고, 안개 요정이 웃음을 터뜨린다."},{"id":"opt_fairy_east","label":"동부 목책 밖 숲으로 간다","zoneId":"fairy_east","zoneName":"동부 목책 밖 숲","hint":"목책 밖 숲 · 안개 요정과 골렘이 가시다","tags":["new","woods"],"risk":"high","directConfirmRequired":false,"reaction":"목책 밖은 놈들이 더 들끓는다더라. 안개 요정의 웃음을 뚫어 보자.","arrival":"목책 밖 숲. 안개 요정이 안개 위로 떠오르고, 가시 덩굴 골렘이 덩굴을 늘어뜨린다."},{"id":"opt_fairy_north_r18","label":"북부 안개숲에서 버틴다","zoneId":"fairy_north","zoneName":"북부 안개숲","hint":"익숙한 북부 · 마을이 가깝다","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"마을이 가까워 돌아가기 쉬워. 여기서 한 바퀴 더 돌자.","arrival":"북부 안개숲. 안개 요정이 연못 위를 떠다니며 이쪽을 본다."}]},{"id":"cr19_fairy_boss_sanctuary","stage":19,"map":"fairy","triggerLv":42,"sceneZone":"fairy_south","seenKey":"jiu3d_continent_xr_v1:seen:cr19_fairy_boss_sanctuary","deferWhenSheetOpen":true,"title":"남부 거목 터널 — 남서 모퉁이의 보스 성소","cues":{"smell":"젖은 거목 냄새 사이로, 남서쪽에서 오래된 돌과 이끼 냄새가 무겁게 내려앉는다.","sound":"거목 뿌리 사이로 바람이 지날 때마다, 남서쪽에서 낮고 긴 나무 울림이 한 번씩 번진다.","sight":"남서쪽 모퉁이에 여덟 기둥돌이 둘러싼 제단이 있고, 그 위에 거대한 결정이 어른거린다."},"openLine":"남부 거목 터널을 지나니, 남서쪽 모퉁이에 기둥석이 둘러선 제단이 보인다.","rumor":{"speaker":"요정 마을의 늙은 약초꾼","text":"저기 남서 모퉁이 보스 성소엔 숲의 수호자가 잠들어 있지. 기둥석 여덟 기가 둘러선 제단 결정 곁을 벗어나지 않는다더군. 가시 덩굴 골렘이 널린 남동 연못과 남부 거목 터널은 아직 발 돌릴 데가 있어. 다만 제단에 발을 들이면 안개가 전부 걷힌다고 했어."},"question":"기둥석 사이로 결정이 빛나고 있네. 터널에서 한 바퀴 더 돌까, 아니면 제단으로 들어가 볼까?","personaPick":{"guardian":"opt_fairy_south","bold":"opt_fairy_southeast_r19","greed":"opt_fairy_southeast_r19"},"options":[{"id":"opt_fairy_southeast_r19","label":"남동 연못 수정 늪으로 간다","zoneId":"fairy_southeast","zoneName":"남동 연못 수정 늪","hint":"수정 늪 · 숲에서 가장 험한 곳","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"숲에서 가장 험한 곳이라니. 수정부터 챙기고 제단으로 가자.","arrival":"수정 늪. 가시 덩굴 골렘의 덩굴이 물 위로 솟아오른다."},{"id":"opt_fairy_south","label":"거목 터널에서 버틴다","zoneId":"fairy_south","zoneName":"남부 거목 터널","hint":"익숙한 터널 · 보스 성소가 가깝다","tags":["stay","safe"],"risk":"high","directConfirmRequired":false,"reaction":"터널이 아직 발에 익어. 여기서 숨을 고르고 제단을 마주하자.","arrival":"남부 거목 터널. 가시 덩굴 골렘이 뿌리 사이에서 기어 나온다."},{"id":"opt_fairy_boss","label":"기둥석 사이 제단으로 들어간다","zoneId":"fairy_boss","zoneName":"보스 성소","hint":"기둥석 8기 · 제단 결정","tags":["boss"],"risk":"high","directConfirmRequired":true,"reaction":"제단에 발을 들이면 안개가 걷힌다더라. 숨 한 번 고르고 들어가자.","arrival":"기둥석이 하나하나 울린다. 제단 결정 위로 숲의 수호자가 거대한 몸을 일으킨다.","gateLv":43,"bossName":"숲의 수호자","confirmLine":"기둥석 여덟 기가 둘러선 제단 위, 결정이 눈부시게 빛난다. 숲의 수호자가 깨어난다. 정말 발을 들이시겠습니까?"}]}],"verification":{"dialogueStrings":474,"bannedTermHits":0,"bannedTermHitsAllStrings":0,"extendedMetaHits":0,"emojiHits":0,"zoneIdsUsed":39,"zoneIdsTotal":39,"huntZones":34,"bossZones":4,"dungeonGateZones":1,"crossroads":19,"stages":19,"options":53,"bossOptions":4,"speakers":19,"travelModes":["fight","rush"],"maxReactionChars":46,"maxLabelChars":16,"maxHintChars":29,"passed":true}}/*__CONTINENT_CROSSROADS_JSON_END__*/;

  /* ── 파생 상수 ─────────────────────────────────────────────────────────── */
  var MAP_IDS = [];
  var HUNT_ZONES = [];
  var BOSS_ZONES = [];
  var DUNGEON_GATE_ZONES = [];
  var PACK_ZONES_ALL = [];
  var ZONE_MAP = {};          /* 사냥터 zoneId → map (보스룸·던전 입구·안전구역은 없음) */
  var TRAVEL_MODES = (DATA.rules && DATA.rules.travelModes) || [];
  var TRAVEL_MODE_DEFAULT = (DATA.rules && DATA.rules.travelModeDefault) || 'fight';
  var TRAVEL_MODE_IDS = [];
  (function () {
    var i;
    for (i = 0; i < TRAVEL_MODES.length; i++) TRAVEL_MODE_IDS.push(TRAVEL_MODES[i].id);
    var srcMaps = (DATA.source && DATA.source.mapsIncluded) || [];
    var seen = {};
    for (i = 0; i < srcMaps.length; i++) { if (!seen[srcMaps[i]]) { seen[srcMaps[i]] = true; MAP_IDS.push(srcMaps[i]); } }
    var zs = DATA.zones || {};
    for (var id in zs) {
      if (!Object.prototype.hasOwnProperty.call(zs, id)) continue;
      var z = zs[id];
      PACK_ZONES_ALL.push(id);
      if (z.map && !seen[z.map]) { seen[z.map] = true; MAP_IDS.push(z.map); }
      if (z.kind === 'boss') BOSS_ZONES.push(id);
      else if (z.kind === 'dungeon_gate') DUNGEON_GATE_ZONES.push(id);
      else { HUNT_ZONES.push(id); ZONE_MAP[id] = z.map; }
    }
  })();

  /* ── 저장소 (localStorage · 실패 시 메모리) ─────────────────────────────── */
  var _storage = null;
  var _mem = {};
  var _now = function () { return (typeof Date !== 'undefined' && Date.now) ? Date.now() : new Date().getTime(); };

  function store() {
    if (_storage) return _storage;
    try {
      if (global && global.localStorage) {
        var probe = STORAGE_KEY + ':probe';
        global.localStorage.setItem(probe, '1');
        global.localStorage.removeItem(probe);
        return global.localStorage;
      }
    } catch (e) { /* 사생활 보호 모드 등 — 메모리 폴백 */ }
    return null;
  }
  function rawGet(key) {
    var s = store();
    if (s) { try { var v = s.getItem(key); if (v != null) return v; } catch (e) {} }
    return (_mem[key] !== undefined) ? _mem[key] : null;
  }
  function rawSet(key, val) {
    _mem[key] = val;
    var s = store();
    if (s) { try { s.setItem(key, val); } catch (e) {} }
  }
  function rawDel(key) {
    delete _mem[key];
    var s = store();
    if (s) { try { s.removeItem(key); } catch (e) {} }
  }

  function configure(opts) {
    opts = opts || {};
    if (opts.storage !== undefined) _storage = opts.storage;
    if (typeof opts.now === 'function') _now = opts.now;
    if (opts.resetMemory) _mem = {};
    return api;
  }

  /* ── 기본 조회 ─────────────────────────────────────────────────────────── */
  function clone(o) { return o == null ? o : JSON.parse(JSON.stringify(o)); }
  function findById(list, id) {
    if (!list) return null;
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }
  function getCrossroad(idOrStage) {
    if (typeof idOrStage === 'number') {
      for (var i = 0; i < DATA.crossroads.length; i++) if (DATA.crossroads[i].stage === idOrStage) return DATA.crossroads[i];
      return null;
    }
    return findById(DATA.crossroads, idOrStage);
  }
  function findOption(cr, optionId) { return (cr && cr.options) ? findById(cr.options, optionId) : null; }
  function listCrossroads() { return clone(DATA.crossroads); }
  function listCrossroadsByMap(mapId) {
    var out = [];
    for (var i = 0; i < DATA.crossroads.length; i++) if (DATA.crossroads[i].map === mapId) out.push(clone(DATA.crossroads[i]));
    return out;
  }
  function getZone(zoneId) { return DATA.zones && DATA.zones[zoneId] ? clone(DATA.zones[zoneId]) : null; }
  function getZones() { return clone(DATA.zones); }
  function getZoneMap(zoneId) { return (zoneId != null && ZONE_MAP[zoneId]) ? ZONE_MAP[zoneId] : null; }
  function getMap(mapId) {
    var zs = DATA.zones || {}, out = [], i, id;
    for (id in zs) if (Object.prototype.hasOwnProperty.call(zs, id) && zs[id].map === mapId) out.push(clone(zs[id]));
    if (!out.length) return null;
    return { id: mapId, zones: out, crossroadIds: listCrossroadsByMap(mapId).map(function (c) { return c.id; }) };
  }
  function getMaps() { return MAP_IDS.slice(); }
  function getData() { return clone(DATA); }
  function personaInfo(key) { return DATA.personas && DATA.personas[key] ? clone(DATA.personas[key]) : null; }

  /* ── 이동 방식(travelMode) ──────────────────────────────────────────────── */
  function getTravelModes() { return clone(TRAVEL_MODES); }
  function travelModeInfo(id) {
    for (var i = 0; i < TRAVEL_MODES.length; i++) if (TRAVEL_MODES[i].id === id) return clone(TRAVEL_MODES[i]);
    return null;
  }
  /* 'fight' | 'rush' | 한글 라벨('잡으면서 가기'·'그냥 달려가기')·영문 별칭 → 정규 id, 모르면 null */
  function normalizeTravelMode(input) {
    if (input == null) return null;
    if (input && typeof input === 'object' && input.id != null) input = input.id;
    var s = String(input).replace(/^\s+|\s+$/g, '');
    if (!s) return null;
    var low = s.toLowerCase();
    if (TRAVEL_MODE_IDS.indexOf(low) >= 0) return low;
    for (var i = 0; i < TRAVEL_MODES.length; i++) {
      if (TRAVEL_MODES[i].label === s) return TRAVEL_MODES[i].id;
    }
    if (low === 'kill' || low === 'fight_through' || low === 'battle' || low === 'sweep') return 'fight';
    if (low === 'dash' || low === 'run' || low === 'sprint' || low === 'hurry') return 'rush';
    for (var j = 0; j < TRAVEL_MODES.length; j++) {
      if (s.indexOf(TRAVEL_MODES[j].label) >= 0) return TRAVEL_MODES[j].id;
    }
    return null;
  }
  /* 성향별 기본 이동 방식 (수호자·신중 = fight / 공세·탐욕 = rush) */
  function defaultTravelModeForPersona(persona) {
    var key = (persona && DATA.personas && DATA.personas[persona]) ? persona : resolvePersona(persona);
    var byPersona = (DATA.rules && DATA.rules.travelModeByPersona) || {};
    var m = byPersona[key];
    return (m && TRAVEL_MODE_IDS.indexOf(m) >= 0) ? m : TRAVEL_MODE_DEFAULT;
  }
  function resolveTravelModeChoice(explicit, personaDefault) {
    var id = normalizeTravelMode(explicit);
    if (id) return { id: id, fallback: false, source: 'explicit' };
    var fb = (personaDefault && TRAVEL_MODE_IDS.indexOf(personaDefault) >= 0) ? personaDefault : TRAVEL_MODE_DEFAULT;
    return { id: fb, fallback: explicit != null, source: 'default' };
  }

  /* ── seenKey — localStorage 영구 1회 ────────────────────────────────────── */
  function seenKey(idOrObj) {
    var cr = (idOrObj && typeof idOrObj === 'object') ? idOrObj : getCrossroad(idOrObj);
    if (cr && cr.seenKey) return cr.seenKey;
    return STORAGE_KEY + ':seen:' + (cr ? cr.id : String(idOrObj));
  }
  function isSeen(idOrObj) { return !!rawGet(seenKey(idOrObj)); }
  function markSeen(idOrObj, when) {
    var cr = (idOrObj && typeof idOrObj === 'object') ? idOrObj : getCrossroad(idOrObj);
    var key = seenKey(cr || idOrObj);
    rawSet(key, String(when == null ? _now() : when));
    return key;
  }
  function resetSeen() {
    for (var i = 0; i < DATA.crossroads.length; i++) rawDel(DATA.crossroads[i].seenKey);
    return true;
  }
  function exportSeen() {
    var out = {};
    for (var i = 0; i < DATA.crossroads.length; i++) {
      var cr = DATA.crossroads[i];
      var v = rawGet(cr.seenKey);
      if (v != null) out[cr.id] = Number(v) || v;
    }
    return out;
  }
  function importSeen(map) {
    if (!map || typeof map !== 'object') return 0;
    var n = 0;
    for (var i = 0; i < DATA.crossroads.length; i++) {
      var cr = DATA.crossroads[i];
      if (map[cr.id] != null) { rawSet(cr.seenKey, String(map[cr.id])); n++; }
    }
    return n;
  }

  /* ── 조건 판정 (내부 triggerLv 는 조건값으로만 쓴다) ─────────────────────── */
  function isPackHuntZone(zoneId) { return zoneId != null && !!ZONE_MAP[zoneId]; }
  /* mapId 없이: 이 팩의 5맵 사냥터(또는 미지정)면 true.
     mapId 있으면: 그 맵의 사냥터(또는 zone 미지정)면 true — 'ruins' 처럼 섬과 겹치는 ID 도 map 으로 갈린다. */
  function isOnMap(mapId, zoneId) {
    if (mapId == null || mapId === '') return zoneId == null ? true : !!ZONE_MAP[zoneId];
    if (MAP_IDS.indexOf(mapId) < 0) return false;
    if (zoneId == null) return true;
    return ZONE_MAP[zoneId] === mapId;
  }
  function inCrossroadScope(cr, ctx) {
    ctx = ctx || {};
    var zid = ctx.zoneId;
    if (ctx.map != null && ctx.map !== '') {
      if (ctx.map !== cr.map) return false;
      if (zid != null && ZONE_MAP[zid] !== cr.map) return false;
      return true;
    }
    if (zid == null) return true;
    return ZONE_MAP[zid] === cr.map;
  }
  function isLevelMet(cr, level) { return level == null || level >= cr.triggerLv; }
  function shouldDefer(cr, ctx) { return !!(cr && cr.deferWhenSheetOpen && ctx && ctx.sheetOpen); }
  function isOptionAvailable(opt, ctx) {
    if (!opt) return false;
    if (opt.gateLv == null) return true;
    return !!(ctx && ctx.level != null && ctx.level >= opt.gateLv);
  }
  function visibleOptions(crOrId, ctx) {
    var out = [];
    var cr = (crOrId && typeof crOrId === 'object') ? crOrId : getCrossroad(crOrId);
    if (!cr || !cr.options) return out;
    for (var i = 0; i < cr.options.length; i++) {
      if (isOptionAvailable(cr.options[i], ctx)) out.push(clone(cr.options[i]));
    }
    return out;
  }

  /* ── UI용 프롬프트 ─────────────────────────────────────────────────────── */
  function getPrompt(idOrStage, ctx) {
    var cr = getCrossroad(idOrStage);
    if (!cr) return null;
    var opts = visibleOptions(cr, ctx);
    var out = [];
    for (var i = 0; i < opts.length; i++) {
      var o = opts[i];
      out.push({
        id: o.id,
        label: o.label,
        hint: o.hint,
        risk: o.risk,
        zoneId: o.zoneId,
        isBoss: !!o.directConfirmRequired,
        confirmLine: o.confirmLine || null
      });
    }
    return {
      crossroadId: cr.id,
      stage: cr.stage,
      map: cr.map,
      title: cr.title,
      openLine: cr.openLine,
      cues: clone(cr.cues),
      rumor: clone(cr.rumor),
      question: cr.question,
      options: out,
      travelModes: clone(TRAVEL_MODES),
      defaultTravelMode: TRAVEL_MODE_DEFAULT,
      autoPickMs: AUTO_PICK_MS,
      seenKey: cr.seenKey
    };
  }

  /* ── 발동 판정: 이번에 떠야 할 갈림길 하나 ──────────────────────────────── */
  /* 조건: 아직 안 본 갈림길 중 · 내부 triggerLv 충족 · 그 갈림길의 맵 사냥터에 있음. */
  function evaluate(ctx) {
    ctx = ctx || {};
    var pick = null;
    for (var i = 0; i < DATA.crossroads.length; i++) {
      var cr = DATA.crossroads[i];
      if (isSeen(cr)) continue;
      if (!isLevelMet(cr, ctx.level)) continue;
      if (!inCrossroadScope(cr, ctx)) continue;
      pick = cr;
    }
    if (!pick) return { action: 'none', crossroad: null, crossroadId: null, map: null, prompt: null, reason: 'no_crossroad' };
    if (shouldDefer(pick, ctx)) {
      return { action: 'defer', crossroad: clone(pick), crossroadId: pick.id, stage: pick.stage, map: pick.map, seenKey: pick.seenKey, prompt: null, reason: 'sheet_open' };
    }
    return { action: 'show', crossroad: clone(pick), crossroadId: pick.id, stage: pick.stage, map: pick.map, seenKey: pick.seenKey, prompt: getPrompt(pick.id, ctx), reason: 'ok' };
  }

  /* 선택 확정 후: 이 갈림길 + 지나온 앞 단계를 seen 으로 (skipOlder 기본 true) */
  function commitSeen(cr, ctx) {
    markSeen(cr, ctx && ctx.now);
    if (ctx && ctx.skipOlder === false) return [cr.id];
    var also = [];
    for (var i = 0; i < DATA.crossroads.length; i++) {
      var other = DATA.crossroads[i];
      if (other.stage < cr.stage && !isSeen(other)) { markSeen(other, ctx && ctx.now); also.push(other.id); }
    }
    return also;
  }

  /* ── 성격 → 자동 선택 ───────────────────────────────────────────────────── */
  function matchPersona(input) {
    if (input && typeof input === 'object') {
      if (Array.isArray(input)) {
        for (var i = 0; i < input.length; i++) {
          var r = matchPersona(input[i]);
          if (r.matched) return r;   /* 배열은 리더가 첫 번째 */
        }
        return { persona: DATA.rules.personaDefault || 'guardian', matched: null, exact: false };
      }
      if (input.persona && DATA.personas[input.persona]) return { persona: input.persona, matched: input.persona, exact: true };
      if (input.trait) return matchPersona(input.trait);
      if (input.traits) return matchPersona(input.traits);
      return { persona: DATA.rules.personaDefault || 'guardian', matched: null, exact: false };
    }
    if (input == null) return { persona: DATA.rules.personaDefault || 'guardian', matched: null, exact: false };
    var s = String(input).replace(/^\s+|\s+$/g, '');
    if (!s) return { persona: DATA.rules.personaDefault || 'guardian', matched: null, exact: false };
    var low = s.toLowerCase();
    if (PERSONA_EN_ALIAS[low]) return { persona: PERSONA_EN_ALIAS[low], matched: s, exact: true };

    var k, p, i;
    for (k = 0; k < PERSONA_KEYS.length; k++) {
      p = DATA.personas[PERSONA_KEYS[k]];
      if (p && p.traits && p.traits.indexOf(s) >= 0) return { persona: p.key, matched: s, exact: true };
    }
    for (k = 0; k < PERSONA_KEYS.length; k++) {
      p = DATA.personas[PERSONA_KEYS[k]];
      if (!p || !p.keywords) continue;
      for (i = 0; i < p.keywords.length; i++) {
        if (s.indexOf(p.keywords[i]) >= 0) return { persona: p.key, matched: p.keywords[i], exact: false };
      }
    }
    return { persona: DATA.rules.personaDefault || 'guardian', matched: null, exact: false };
  }
  function resolvePersona(input) { return matchPersona(input).persona; }

  function pickSafeOption(cr, ctx) {
    var opts = visibleOptions(cr, ctx);
    var best = null, bestRank = 99;
    for (var i = 0; i < opts.length; i++) {
      var o = opts[i];
      if (o.directConfirmRequired) continue;      /* 보스 문은 자동 선택 제외 */
      var r = RISK_RANK[o.risk] == null ? 1 : RISK_RANK[o.risk];
      if (r < bestRank) { bestRank = r; best = o; }
    }
    return best;
  }

  /* ── resolveChoice — 마스터님 직접 선택 (+ travelMode) ──────────────────── */
  function resolveChoice(crossroadId, optionId, ctx) {
    ctx = ctx || {};
    var cr = getCrossroad(crossroadId);
    if (!cr) return { ok: false, reason: 'unknown_crossroad', crossroadId: crossroadId };
    if (isSeen(cr)) return { ok: false, reason: 'already_seen', crossroadId: cr.id, seenKey: cr.seenKey };
    if (shouldDefer(cr, ctx)) return { ok: false, reason: 'deferred_sheet_open', deferred: true, crossroadId: cr.id, seenKey: cr.seenKey };
    if (!isLevelMet(cr, ctx.level)) return { ok: false, reason: 'not_yet', crossroadId: cr.id };
    if (!inCrossroadScope(cr, ctx)) return { ok: false, reason: 'outside_map', crossroadId: cr.id, map: cr.map };
    var opt = findOption(cr, optionId);
    if (!opt) return { ok: false, reason: 'unknown_option', crossroadId: cr.id, optionId: optionId };
    if (!isOptionAvailable(opt, ctx)) return { ok: false, reason: 'gate_not_met', crossroadId: cr.id, optionId: opt.id, zoneId: opt.zoneId };
    if (opt.directConfirmRequired && !ctx.bossConfirmed) {
      return {
        ok: false, reason: 'boss_confirm_required', requiresMasterConfirm: true,
        crossroadId: cr.id, optionId: opt.id, zoneId: opt.zoneId, zoneName: opt.zoneName,
        bossName: opt.bossName || null, confirmLine: opt.confirmLine || null, seenKey: cr.seenKey
      };
    }
    var tm = resolveTravelModeChoice(ctx.travelMode, TRAVEL_MODE_DEFAULT);
    var skipped = (ctx.dryRun === true) ? [] : commitSeen(cr, ctx);
    return {
      ok: true, crossroadId: cr.id, stage: cr.stage, map: cr.map, optionId: opt.id,
      zoneId: opt.zoneId, zoneName: opt.zoneName, zone: getZone(opt.zoneId),
      reaction: opt.reaction, arrival: opt.arrival,
      travelMode: tm.id, travelModeMeta: travelModeInfo(tm.id) || null,
      travelModeFallback: tm.fallback, travelModeSource: tm.source,
      directConfirmRequired: !!opt.directConfirmRequired, decidedBy: 'master',
      skippedOlder: skipped, seenKey: cr.seenKey
    };
  }

  /* ── autoPickByPersonality — 10초 무응답 시 성격 자동 선택 ─────────────── */
  function autoPickByPersonality(crossroadId, personality, ctx) {
    ctx = ctx || {};
    var cr = getCrossroad(crossroadId);
    if (!cr) return { ok: false, reason: 'unknown_crossroad', crossroadId: crossroadId };
    if (isSeen(cr)) return { ok: false, reason: 'already_seen', crossroadId: cr.id, seenKey: cr.seenKey };
    if (shouldDefer(cr, ctx)) return { ok: false, reason: 'deferred_sheet_open', deferred: true, crossroadId: cr.id, seenKey: cr.seenKey };
    if (!isLevelMet(cr, ctx.level)) return { ok: false, reason: 'not_yet', crossroadId: cr.id };
    if (!inCrossroadScope(cr, ctx)) return { ok: false, reason: 'outside_map', crossroadId: cr.id, map: cr.map };

    var m = matchPersona(personality);
    var pickId = cr.personaPick ? cr.personaPick[m.persona] : null;
    var opt = pickId ? findOption(cr, pickId) : null;
    var fallback = false;
    if (!opt || opt.directConfirmRequired || !isOptionAvailable(opt, ctx)) {
      opt = pickSafeOption(cr, ctx);
      fallback = true;
    }
    if (!opt) return { ok: false, reason: 'no_auto_option', crossroadId: cr.id };
    var tm = resolveTravelModeChoice(ctx.travelMode, defaultTravelModeForPersona(m.persona));
    var skipped = (ctx.dryRun === true) ? [] : commitSeen(cr, ctx);
    return {
      ok: true, crossroadId: cr.id, stage: cr.stage, map: cr.map, optionId: opt.id,
      zoneId: opt.zoneId, zoneName: opt.zoneName, zone: getZone(opt.zoneId),
      reaction: opt.reaction, arrival: opt.arrival,
      travelMode: tm.id, travelModeMeta: travelModeInfo(tm.id) || null,
      travelModeFallback: tm.fallback, travelModeSource: tm.source,
      travelModeIsPersonaDefault: tm.source === 'default',
      directConfirmRequired: false, decidedBy: 'auto_persona',
      persona: m.persona, personaName: (DATA.personas[m.persona] || {}).name || m.persona,
      matchedTrait: m.matched, fallback: fallback, autoPickMs: AUTO_PICK_MS,
      skippedOlder: skipped, seenKey: cr.seenKey
    };
  }

  var api = {
    VERSION: VERSION,
    SCHEMA: SCHEMA,
    STORAGE_KEY: STORAGE_KEY,
    AUTO_PICK_MS: AUTO_PICK_MS,
    MAP_IDS: MAP_IDS,
    HUNT_ZONES: HUNT_ZONES,
    BOSS_ZONES: BOSS_ZONES,
    DUNGEON_GATE_ZONES: DUNGEON_GATE_ZONES,
    PACK_ZONES_ALL: PACK_ZONES_ALL,
    TRAVEL_MODES: TRAVEL_MODES,
    TRAVEL_MODE_DEFAULT: TRAVEL_MODE_DEFAULT,
    getData: getData,
    getCrossroad: getCrossroad,
    listCrossroads: listCrossroads,
    listCrossroadsByMap: listCrossroadsByMap,
    getZone: getZone,
    getZones: getZones,
    getZoneMap: getZoneMap,
    getMap: getMap,
    getMaps: getMaps,
    personaInfo: personaInfo,
    seenKey: seenKey,
    isSeen: isSeen,
    markSeen: markSeen,
    resetSeen: resetSeen,
    exportSeen: exportSeen,
    importSeen: importSeen,
    isPackHuntZone: isPackHuntZone,
    isOnMap: isOnMap,
    isLevelMet: isLevelMet,
    shouldDefer: shouldDefer,
    visibleOptions: visibleOptions,
    getPrompt: getPrompt,
    evaluate: evaluate,
    resolveChoice: resolveChoice,
    autoPickByPersonality: autoPickByPersonality,
    resolvePersona: resolvePersona,
    matchPersona: matchPersona,
    getTravelModes: getTravelModes,
    travelModeInfo: travelModeInfo,
    normalizeTravelMode: normalizeTravelMode,
    defaultTravelModeForPersona: defaultTravelModeForPersona,
    resolveTravelMode: normalizeTravelMode,
    configure: configure
  };
  return api;
});
