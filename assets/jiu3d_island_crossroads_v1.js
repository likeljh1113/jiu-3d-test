/* ============================================================================
   《JIU ONLINE》 v5.6.25 — ① 태초의 섬 스토리 갈림길 서사 팩 v1
   jiu3d_island_crossroads_v1.js  ·  VERSION 1.0.0  ·  의존성 0  ·  0 크레딧
   ────────────────────────────────────────────────────────────────────────────
   · 캐릭터는 레벨을 모른다 — 냄새·연기·소리·소문·성격만으로 다음 사냥터를 고른다.
   · 갈림길 7단계 (내부 triggerLv 2 · 3 · 4 · 5 · 6 · 7 · 9 / 제단 문 10)
   · ① 태초의 섬 v2 12 사냥터 + 2 보스룸 (continent_spawns_v1.json ID 그대로)
   · localStorage 영구 1회 발동 (seenKey) · 시트/아지트 열림 중 보류(deferWhenSheetOpen)
   · 보스룸(goblin_boss · boss_room)은 directConfirmRequired — 마스터님 직접 확인 필수
   · 10초 무응답 → autoPickByPersonality(리더 성향): 수호자·신중=안전 / 공세·호기심·대담=새 위험 / 탐욕·재물=소문·보물
   ────────────────────────────────────────────────────────────────────────────
   사용 예 (v5.6.25 연결):
     var r = Jiu3dIslandCrossroads.evaluate({ level: 4, zoneId: 'goblin_cave', sheetOpen: false });
     // r.action === 'show' → r.prompt 로 비차단 배너 표시 (블러 모달 금지)
     // 마스터님이 고르면:
     var c = Jiu3dIslandCrossroads.resolveChoice(r.crossroadId, 'opt_kobold_camp', { level: 4, zoneId: 'goblin_cave' });
     //   → { ok:true, zoneId:'kobold', reaction:'…', arrival:'…' }  ·  같은 갈림길은 다시 안 뜸
     // 10초 무응답이면:
     var a = Jiu3dIslandCrossroads.autoPickByPersonality(r.crossroadId, '수호자', { level: 4, zoneId: 'goblin_cave' });
     //   → { ok:true, zoneId:'goblin_cave', reaction:'…', decidedBy:'auto_persona' }
     // 보스 문은 autoPick 이 절대 열지 않는다 — resolveChoice(..., { bossConfirmed:true }) 만 통과.
   ============================================================================ */
(function (global, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(global);
  else global.Jiu3dIslandCrossroads = factory(global);
})(typeof globalThis !== 'undefined' ? globalThis : this, function (global) {
  'use strict';

  var VERSION = '1.0.0';
  var SCHEMA = 'island_crossroads_v1';
  var STORAGE_KEY = 'jiu3d_island_xr_v1';
  var AUTO_PICK_MS = 10000;
  var PERSONA_KEYS = ['guardian', 'bold', 'greed'];
  var PERSONA_EN_ALIAS = {
    guardian: 'guardian', safe: 'guardian', guard: 'guardian', defender: 'guardian', tank: 'guardian', protect: 'guardian',
    bold: 'bold', attack: 'bold', offense: 'bold', aggressive: 'bold', curious: 'bold', brave: 'bold', daring: 'bold', explorer: 'bold',
    greed: 'greed', gold: 'greed', treasure: 'greed', loot: 'greed', greedy: 'greed'
  };
  var RISK_RANK = { low: 0, mid: 1, high: 2 };

  var DATA = /*__ISLAND_CROSSROADS_JSON_START__*/{"schema":"island_crossroads_v1","version":"1.0.0","title":"《JIU ONLINE》 ① 태초의 섬 — 스토리 갈림길 서사 팩 v1","generated":"2026-12-31","credit":0,"locale":"ko-KR","source":{"spawnsFile":"work/aden-idle-rpg/continent_spawns_v1/continent_spawns_v1.json","spawnsSchema":"continent_spawns_v1","islandKey":"maps.island","huntZoneCount":12,"bossZoneCount":2,"note":"① 태초의 섬 v2 사냥존은 원본 기준 12곳(세계수 성지 포함) + 보스룸 2곳 = 14개 ID를 그대로 사용한다. 구역 이름·몬스터 구성·선공 비율은 원본 실측값만 옮겼고, 인게임 문구에는 숫자·시스템 표기를 쓰지 않는다."},"rules":{"wallRule":"캐릭터는 숫자·수치·시스템을 모른다. 냄새·연기·소리·소문·성격만으로 다음 사냥터를 고른다.","seenOnce":"갈림길마다 localStorage 영구 1회 발동(seenKey). 지나온 단계는 다시 묻지 않는다.","deferWhenSheetOpen":true,"bossDirectConfirmZones":["goblin_boss","boss_room"],"autoPickMs":10000,"autoPickNeverBoss":true,"skipOlderOnResolve":true,"personaDefault":"guardian"},"personas":{"guardian":{"key":"guardian","name":"수호자·신중","rule":"안전한 쪽 우선 — 익숙한 곳, 돌아나가기 쉬운 곳","traits":["수호자","수호","신중","겁쟁이","냉정","충성","의리파","기사도","비극적 기사도","성기사","방패","치유","절제","인내","책임"],"keywords":["수호","신중","겁","냉정","충성","의리","기사도","방패","치유","자애","절제","인내","책임","파수"]},"bold":{"key":"bold","name":"공세·호기심·대담","rule":"새 위험 구역 우선 — 아직 가보지 못한 곳, 더 험한 곳","traits":["공세","공격형","호전","호전적","호기심","대담","모험가","모험","오만","고집쟁이","광신","광기","살인자","학자","도전","개척"],"keywords":["공세","공격","호전","호기심","대담","모험","도전","개척","광기","광신","살인","오만","고집","학자","탐구"]},"greed":{"key":"greed","name":"탐욕·재물","rule":"드롭·황금 슬라임·보물 소문 쪽 우선","traits":["탐욕","재물","수집가","상인","욕심","황금","보물","노획","탐색"],"keywords":["탐욕","재물","수집","상인","욕심","황금","보물","노획","탐색","벼락"]}},"zones":{"pier_meadow":{"id":"pier_meadow","name":"부두 초원","code":"P1","kind":"hunt","band":[1,3],"aggressiveSharePct":0.0,"monsters":["슬라임","고블린","코볼트","황금 슬라임"],"note":"부두 선착장 곁의 시작 갯가. 모닥불 자리 넷."},"west_coast":{"id":"west_coast","name":"서부 해안가","code":"P0","kind":"hunt","band":[1,3],"aggressiveSharePct":0.0,"monsters":["슬라임","고블린","코볼트","황금 슬라임"],"note":"절벽 아래 젖은 모래밭. 2조각의 작은 해안."},"goblin_cave":{"id":"goblin_cave","name":"고블린 동굴 입구","code":"G","kind":"hunt","band":[3,5],"aggressiveSharePct":0.0,"monsters":["고블린","코볼트","슬라임","황금 슬라임"],"note":"고블린 동굴 제단 앞 1조각 입구."},"waterfall":{"id":"waterfall","name":"폭포 여울","code":"F","kind":"hunt","band":[3,6],"aggressiveSharePct":0.0,"monsters":["코볼트","슬라임","고블린","황금 슬라임"],"note":"물안개가 서린 3조각 여울."},"bridge_meadow":{"id":"bridge_meadow","name":"대교 초원","code":"M","kind":"hunt","band":[3,6],"aggressiveSharePct":0.0,"monsters":["고블린","코볼트","슬라임","황금 슬라임"],"note":"석조 대교 북단 너머의 넓은 초원. 4조각."},"kobold":{"id":"kobold","name":"코볼트 야영지","code":"K","kind":"hunt","band":[4,7],"aggressiveSharePct":12.0,"monsters":["코볼트","고블린","오크","독 고블린","산성 슬라임","황금 슬라임"],"note":"첫 선공 몬스터(독 고블린)가 섞인 야영지. 2조각."},"sanctuary":{"id":"sanctuary","name":"세계수 성지","code":"W","kind":"hunt","band":[5,8],"aggressiveSharePct":15.0,"monsters":["코볼트","고블린","독 고블린","오크","산성 슬라임"],"note":"세계수의 뿌리 광장. 12조각."},"goblin_boss":{"id":"goblin_boss","name":"고블린 동굴 제단","code":"GX","kind":"boss","band":[8,8],"boss":"고블린 대족장","aggressiveSharePct":0.0,"monsters":["고블린 대족장"],"note":"미니 보스 아레나 1조각. 마스터님 직접 확인 필수."},"ruins":{"id":"ruins","name":"고대 유적","code":"RU","kind":"hunt","band":[6,9],"aggressiveSharePct":24.0,"monsters":["오크","코볼트","광산 코볼트","독 고블린","홉고블린"],"note":"무너진 석주와 옛 광산 굴. 5조각."},"mushroom":{"id":"mushroom","name":"버섯 숲","code":"MU","kind":"hunt","band":[7,10],"aggressiveSharePct":14.0,"monsters":["코볼트","오크","슬라임","산성 슬라임","독 고블린","광산 코볼트","황금 슬라임"],"note":"안개 짙은 북동쪽 숲. 6조각."},"fairy_falls":{"id":"fairy_falls","name":"요정 폭포","code":"FF","kind":"hunt","band":[7,10],"aggressiveSharePct":17.3,"monsters":["산성 슬라임","코볼트","광산 코볼트","오크","독 고블린","황금 슬라임"],"note":"은빛 물보라가 부서지는 동쪽 폭포. 4조각."},"north_meadow":{"id":"north_meadow","name":"북부 성문 초원","code":"N","kind":"hunt","band":[9,11],"aggressiveSharePct":25.3,"monsters":["오크","홉고블린","코볼트","광산 코볼트","코볼트 두목","고블린 족장"],"note":"잿빛 지하묘지 성문으로 이어지는 성문 진입로. 5조각."},"orc_forest":{"id":"orc_forest","name":"오크 숲","code":"O","kind":"hunt","band":[10,12],"aggressiveSharePct":37.9,"monsters":["오크","홉고블린","광산 코볼트","고블린 족장"],"note":"섬에서 가장 험한 숲. 8조각."},"boss_room":{"id":"boss_room","name":"태초의 거석 제단","code":"BR","kind":"boss","band":[12,12],"boss":"카르툰","aggressiveSharePct":0.0,"monsters":["카르툰"],"note":"지역 보스 카르툰의 심리스 아레나 4조각. 마스터님 직접 확인 필수."}},"crossroads":[{"id":"xr01_pier_fork","stage":1,"triggerLv":2,"sceneZone":"pier_meadow","seenKey":"jiu3d_island_xr_v1:seen:xr01_pier_fork","deferWhenSheetOpen":true,"title":"부두 갈림길 — 서쪽 바닷길","cues":{"smell":"젖은 밧줄과 소금기 밴 바람. 서쪽 절벽 너머에서는 파도가 바위를 갈아내는 냄새가 넘어온다.","sound":"갯가의 슬라임들이 철썩거리고, 멀리서 갈매기 울음이 바람을 타고 지나간다.","sight":"부두 왼쪽 절벽 아래, 젖은 모래로 난 좁은 길이 서쪽으로 굽어 있다."},"openLine":"갯가에 슬라임 흔적이 몇 점 남았다. 모닥불 연기가 바람에 눕고, 절벽 그림자가 서쪽으로 길게 드리운다.","rumor":{"speaker":"부두의 뱃사공","text":"서부 해안가는 사람 발길이 뜸해서 물가가 그대로야. 해 질 녘이면 금빛으로 번쩍이는 놈이 숨는다는 말도 있고… 다만 절벽 그림자가 빨리 깔려서 발 디딜 데를 잘 봐야 해."},"question":"슬라임은 이제 손풀기도 안 되네. 저쪽 서쪽 바닷바람은 아직 가보지 못한 냄새인데… 좀 더 여기서 버틸까, 아니면 서쪽 물가로 가 볼까?","personaPick":{"guardian":"opt_stay_pier","bold":"opt_west_coast","greed":"opt_west_coast"},"options":[{"id":"opt_west_coast","label":"서쪽 물가로 간다","zoneId":"west_coast","zoneName":"서부 해안가","hint":"젖은 모래 · 발길 드문 해안","tags":["new","shore","gold_rumor"],"risk":"low","directConfirmRequired":false,"reaction":"바람이 젖어 있다. 저쪽 물가에 발을 딛는 순간부터가 진짜 사냥이지.","arrival":"절벽 그림자가 드리운 젖은 모래밭. 발소리보다 파도 소리가 먼저 들려온다."},{"id":"opt_stay_pier","label":"여기서 한 바퀴 더 돈다","zoneId":"pier_meadow","zoneName":"부두 초원","hint":"익숙한 갯가 · 모닥불이 가깝다","tags":["stay","safe"],"risk":"low","directConfirmRequired":false,"reaction":"그래, 이 갯가는 아직 발이 편해. 모닥불 곁에서 숨 한 번 고르고 다시 돌자.","arrival":"익숙한 부두 초원. 슬라임 울음이 어제와 다를 것 없이 갯가를 채운다."}]},{"id":"xr02_three_roads","stage":2,"triggerLv":3,"sceneZone":"pier_meadow","seenKey":"jiu3d_island_xr_v1:seen:xr02_three_roads","deferWhenSheetOpen":true,"title":"세 갈래 길목 — 물소리, 동굴, 석교","cues":{"smell":"바람 한 줄기는 물안개 냄새를, 다른 한 줄기는 축축한 흙과 짐승 기름 냄새를 싣고 온다.","sound":"낮게 깔린 폭포 소리. 등 뒤 석교 쪽에서는 사람 오가는 발소리가 잦아들고 있다.","sight":"왼쪽 바위틈에 검은 동굴 입구가 벌어져 있고, 오른쪽 능선 너머로 오래된 석조 대교의 아치가 보인다."},"openLine":"갯가 길이 끝나는 자리, 세 갈래 바람이 한꺼번에 불어온다.","rumor":{"speaker":"부두의 사공","text":"폭포 여울은 물안개가 시원하고 코볼트가 물가로 자주 내려와. 동굴 입구는 고블린이 드나드는 길목이고, 석교 너머 대교 초원은 길이 넓어서 발 돌릴 데가 많다고 하더라. 여울 아래엔 뭔가 반짝이는 것도 자주 굴러내려온다나."},"question":"슬라임은 이제 손풀기도 안 되네. 저쪽 폭포 소리 시원하던데… 아님 동굴 안쪽이 더 궁금한가? 석교 너머 초원도 풀 냄새가 좋다고 하던데.","personaPick":{"guardian":"opt_bridge_meadow","bold":"opt_goblin_cave","greed":"opt_waterfall"},"options":[{"id":"opt_waterfall","label":"폭포 여울로 간다","zoneId":"waterfall","zoneName":"폭포 여울","hint":"물안개 · 여울에 굴러내려온 반짝임","tags":["new","gold_rumor"],"risk":"low","directConfirmRequired":false,"reaction":"물소리에 섞여 뭔가 반짝이는 소리가 들린다. 여울 아래부터 훑어 보자.","arrival":"쏟아지는 물줄기 아래 여울이 하얗게 부서진다. 물가 모래에 코볼트 발자국이 찍혀 있다."},{"id":"opt_goblin_cave","label":"동굴 입구로 간다","zoneId":"goblin_cave","zoneName":"고블린 동굴 입구","hint":"축축한 흙 · 고블린 발자국","tags":["new","cave"],"risk":"low","directConfirmRequired":false,"reaction":"동굴 냄새가 코끝을 찌른다. 저 어둠 속에 뭐가 숨어 있는지 직접 보자고.","arrival":"바위틈 검은 입구에서 축축한 흙 냄새가 밀려온다. 안쪽 어딘가에서 부스럭거리는 소리가 난다."},{"id":"opt_bridge_meadow","label":"석교 너머 초원으로 간다","zoneId":"bridge_meadow","zoneName":"대교 초원","hint":"넓은 풀밭 · 마을 북문이 가깝다","tags":["new","safe"],"risk":"low","directConfirmRequired":false,"reaction":"석교만 지나면 넓은 풀밭이다. 발 돌릴 곳이 넓으니 길게 싸워도 괜찮겠어.","arrival":"오래된 석교를 건너니 바람이 확 트인다. 넓은 초원 너머로 마을 북문 지붕이 아스라이 보인다."}]},{"id":"xr03_cave_or_kobold","stage":3,"triggerLv":4,"sceneZone":"goblin_cave","seenKey":"jiu3d_island_xr_v1:seen:xr03_cave_or_kobold","deferWhenSheetOpen":true,"title":"동굴 입구 — 독 냄새와 횃불 연기","cues":{"smell":"바람을 타고 매캐한 독 냄새와 타는 장작 연기가 넘어온다. 그 사이에 고기 굽는 냄새도 섞여 있다.","sound":"동굴 안은 쥐 죽은 듯 조용하다. 대신 북서쪽 능선 너머에서 둔탁한 북소리가 가끔 울린다.","sight":"동굴 앞에는 발자국이 어지럽게 얽혀 있고, 북서쪽 하늘에 가느다란 연기 줄기가 올라간다."},"openLine":"동굴 입구의 바람이 방향을 바꿨다. 안쪽 냄새가 아니라, 능선 너머 냄새가 밀려온다.","rumor":{"speaker":"동굴 앞의 늙은 사냥꾼","text":"코볼트들이 북서쪽 야영지에 모여 뭔가 훔쳐 온 걸 쌓아 둔대. 독 풀을 다루는 놈들이 섞여 있어서 먼저 덤비면 위험하다더라. 야영지 목책 안쪽은 횃불이 밤새 꺼지지 않는다고 했어."},"question":"동굴 앞은 조용해졌어. 근데 바람 타고 독 냄새랑 횃불 연기가 넘어와. 코볼트 야영지 쪽에서 뭔가 벌이는 모양인데… 가 볼래?","personaPick":{"guardian":"opt_hold_cave","bold":"opt_kobold_camp","greed":"opt_kobold_camp"},"options":[{"id":"opt_kobold_camp","label":"야영지 정찰하러 간다","zoneId":"kobold","zoneName":"코볼트 야영지","hint":"횃불 연기 · 독 고블린 주의","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"횃불 연기 쪽이다. 발소리 죽이고 올라가서 저들이 모아 둔 걸 먼저 보자.","arrival":"야영지 목책 너머로 횃불이 흔들린다. 코볼트들이 창을 들고 일어선다."},{"id":"opt_hold_cave","label":"동굴에서 더 버틴다","zoneId":"goblin_cave","zoneName":"고블린 동굴 입구","hint":"익숙한 동굴 앞 · 독기 피해 싸운다","tags":["stay","safe"],"risk":"low","directConfirmRequired":false,"reaction":"독 안개는 능선 바람을 타고 온다. 동굴 앞에 발을 고정하고 기다리자.","arrival":"동굴 입구는 여전히 조용하다. 고블린 몇 마리가 어슬렁거리다 이쪽을 본다."}]},{"id":"xr04_sanctuary_or_altar","stage":4,"triggerLv":5,"sceneZone":"sanctuary","seenKey":"jiu3d_island_xr_v1:seen:xr04_sanctuary_or_altar","deferWhenSheetOpen":true,"title":"세계수의 뿌리 — 돌문 너머의 북소리","cues":{"smell":"풀과 젖은 이끼 냄새 사이로, 돌문 틈에서 비릿한 쇠 냄새가 새어 나온다.","sound":"잎이 흔들리는 소리 사이에, 땅을 울리는 낮은 북소리가 한 박자씩 섞인다.","sight":"하늘을 덮은 세계수의 잎 사이로 빛줄기가 쏟아지고, 굵은 뿌리가 계단처럼 이어져 있다."},"openLine":"세계수의 뿌리가 광장처럼 펼쳐졌다. 그 너머 돌문 뒤에서, 무언가가 숨을 쉰다.","rumor":{"speaker":"성지의 늙은 순례자","text":"동굴 깊은 제단에 고블린 대족장이 자리를 잡았어. 북을 칠 때마다 땅이 떨린다고 하더군. 세계수 성지 쪽은 독 고블린만 조심하면 발 디딜 곳이 넓어."},"question":"세계수 쪽은 숨이 트이고, 독 고블린만 조심하면 될 것 같아. 반대로 돌문 너머에서는 북소리가… 그 큰 놈이 아직 깨어 있는 모양이야.","personaPick":{"guardian":"opt_sanctuary","bold":"opt_sanctuary","greed":"opt_sanctuary"},"options":[{"id":"opt_sanctuary","label":"세계수 성지로 간다","zoneId":"sanctuary","zoneName":"세계수 성지","hint":"넓은 뿌리 광장 · 독 고블린 주의","tags":["new","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"이끼 냄새가 숨을 트이게 한다. 뿌리 광장을 한 바퀴 돌면서 발을 풀자.","arrival":"빛줄기 아래 코볼트와 오크가 어슬렁거린다. 멀리 돌문 쪽에서 북소리가 한 번 더 울린다."},{"id":"opt_goblin_altar","label":"제단 문 앞까지 가 본다","zoneId":"goblin_boss","zoneName":"고블린 동굴 제단","hint":"돌문 너머의 북소리 · 대족장의 기척","tags":["boss"],"risk":"high","directConfirmRequired":true,"bossName":"고블린 대족장","confirmLine":"돌문 저편에서 큰 무언가가 숨을 쉬고 있다. 고블린 대족장의 제단이다. 정말 문을 밀까?","reaction":"북소리가 이렇게 가까이서 들리다니. 문을 열면 바로 싸움이다. 마음 단단히 먹어.","arrival":"돌문 안쪽, 횃불이 꽂힌 제단이 한눈에 들어온다. 짐승 가죽을 두른 고블린 대족장이 의자를 박차고 일어선다."}]},{"id":"xr05_ruins_rumor","stage":5,"triggerLv":6,"sceneZone":"sanctuary","seenKey":"jiu3d_island_xr_v1:seen:xr05_ruins_rumor","deferWhenSheetOpen":true,"title":"서쪽 바람 — 고대 유적의 소문","cues":{"smell":"메마른 흙바람에 오래된 돌가루 냄새가 섞여 있다.","sound":"바람이 성긴 풀을 스칠 때마다, 바위틈에서 낮고 맑은 울림이 한 번씩 새어 나온다.","sight":"서쪽 하늘 아래, 무너진 석주와 녹슨 쇠사슬이 바람에 흔들리는 것이 아스라이 보인다."},"openLine":"숲이 드문드문 비고, 서쪽에서 돌가루 섞인 바람이 밀려온다.","rumor":{"speaker":"주점 할머니","text":"서쪽 고대 유적엔 옛 광산으로 이어지는 굴이 있어. 거기 광산 코볼트가 곡괭이를 쥔 채 돌아다니고, 홉고블린도 섞여 있단다. 먼저 덤비는 놈은 없다고 하니… 대신 녀석들 주머니엔 캐낸 광석이 가득하다더라."},"question":"바람에서 돌가루 냄새가 난다. 고대 유적 너머에 아직 아무도 캐 보지 않은 광산이 있다더라… 세계수에서 숨을 고를까, 유적으로 발길을 돌릴까?","personaPick":{"guardian":"opt_sanctuary_rest","bold":"opt_ruins","greed":"opt_ruins"},"options":[{"id":"opt_ruins","label":"고대 유적으로 간다","zoneId":"ruins","zoneName":"고대 유적","hint":"무너진 석주 · 홉고블린 주의","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"돌가루 냄새가 진해진다. 저 무너진 석주 뒤에 뭐가 남아 있는지 보자.","arrival":"무너진 석주 사이로 바람이 지나간다. 광산 코볼트가 곡괭이를 끌며 부스럭거린다."},{"id":"opt_sanctuary_rest","label":"세계수 성지에서 숨을 고른다","zoneId":"sanctuary","zoneName":"세계수 성지","hint":"익숙한 뿌리 광장 · 넓은 발자리","tags":["stay","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"서두를 것 없어. 세계수 아래서 숨을 고른 뒤에 움직이자.","arrival":"익숙한 세계수 성지. 풀 냄새가 마음을 가라앉힌다."}]},{"id":"xr06_mushroom_or_fairy","stage":6,"triggerLv":7,"sceneZone":"ruins","seenKey":"jiu3d_island_xr_v1:seen:xr06_mushroom_or_fairy","deferWhenSheetOpen":true,"title":"안개와 반짝임 — 북쪽 버섯 숲, 동쪽 요정 폭포","cues":{"smell":"축축한 버섯 냄새와 비누처럼 달큰한 꽃향기가 바람을 갈라 각각 불어온다.","sound":"북쪽 안개 속에서 뚝, 뚝 물방울 떨어지는 소리가 들리고, 동쪽에선 잔잔한 물소리가 노래처럼 흐른다.","sight":"북쪽 하늘은 낮게 깔린 안개로 뿌옇고, 동쪽 능선 너머로는 은빛 물보라가 번쩍인다."},"openLine":"길이 둘로 갈린다. 한쪽은 안개, 한쪽은 물보라.","rumor":{"speaker":"주점 할머니","text":"북쪽 버섯 숲은 안개가 짙어. 독 고블린이 안개 속에서 낄낄대니 조심하고. 동쪽 요정 폭포엔 반짝이는 게 떨어진다는 말도 있고… 해 질 무렵이면 금빛으로 번쩍이는 놈이 물속에 숨는다고도 하더라."},"question":"마을 주점 할머니가 그러더라. 북쪽 버섯 숲은 안개가 짙고, 동쪽 요정 폭포엔 반짝이는 게 떨어진대. 어디로 발걸음을 돌릴까?","personaPick":{"guardian":"opt_mushroom","bold":"opt_fairy_falls","greed":"opt_fairy_falls"},"options":[{"id":"opt_mushroom","label":"버섯 숲으로 간다","zoneId":"mushroom","zoneName":"버섯 숲","hint":"짙은 안개 · 독 고블린 주의","tags":["new","safe"],"risk":"mid","directConfirmRequired":false,"reaction":"안개가 짙어도 발밑만 보면 돼. 조심조심, 버섯 그늘 아래로 들어가자.","arrival":"안개가 발목을 감싼다. 버섯 그늘 사이로 독 고블린의 낄낄거림이 새어 나온다."},{"id":"opt_fairy_falls","label":"요정 폭포로 간다","zoneId":"fairy_falls","zoneName":"요정 폭포","hint":"은빛 물보라 · 반짝이는 것들","tags":["new","gold_rumor"],"risk":"mid","directConfirmRequired":false,"reaction":"반짝이는 게 떨어졌다더라. 물보라 아래부터 뒤져 보자.","arrival":"물보라가 무지갯빛으로 부서진다. 여울 아래 반짝이는 물건들이 수초 사이에 박혀 있다."}]},{"id":"xr07_north_or_orc","stage":7,"triggerLv":9,"sceneZone":"north_meadow","seenKey":"jiu3d_island_xr_v1:seen:xr07_north_or_orc","deferWhenSheetOpen":true,"title":"북부 능선 — 땅이 우는 소리","cues":{"smell":"마른 돌과 피 냄새가 섞인 바람이 북서쪽에서 넘어온다.","sound":"발바닥으로 땅이 울린다. 낮고 긴 울림이 한 번, 또 한 번 — 북서쪽 거석 제단에서 새어 나온다.","sight":"북쪽 성문 위로 검은 깃발이 보이고, 동쪽 오크 숲은 숲 전체가 흔들릴 만큼 시끄럽다."},"openLine":"능선에 올라서니 섬이 한눈에 들어온다. 그러나 발밑이 조용하지 않다.","rumor":{"speaker":"늙은 순례자","text":"북서쪽 거석 제단에 잠들어 있던 카르툰이 다시 깨어났어. 오크 숲에는 고블린 족장이 깃발을 세웠고, 북부 성문 초원은 성문으로 가는 길목이라 홉고블린이 들끓는다더군. 성문 너머는… 잿빛 지하묘지로 이어진다고 했어."},"question":"저기 땅 울리는 소리 들려? 오크 숲 너머 제단에서 큰 놈이 깨어난 것 같아… 북부 성문 초원이 그나마 길이 보여. 아니면 오크 숲을 뚫고 제단으로 갈 수도 있고.","personaPick":{"guardian":"opt_north_meadow","bold":"opt_orc_forest","greed":"opt_orc_forest"},"options":[{"id":"opt_north_meadow","label":"북부 성문 초원으로 간다","zoneId":"north_meadow","zoneName":"북부 성문 초원","hint":"성문 진입로 · 홉고블린이 들끓는다","tags":["new","safe"],"risk":"high","directConfirmRequired":false,"reaction":"성문 길이라도 발 디딜 곳은 있어. 한 걸음씩, 흩어지지 말고 가자.","arrival":"성문 앞 초원에 홉고블린의 낄낄거림이 가득하다. 멀리 북서쪽 하늘에서 검은 연기가 피어오른다."},{"id":"opt_orc_forest","label":"오크 숲을 뚫는다","zoneId":"orc_forest","zoneName":"오크 숲","hint":"오크 무리 · 고블린 족장의 깃발","tags":["new","gold_rumor"],"risk":"high","directConfirmRequired":false,"reaction":"오크 냄새가 바람에 가득하다. 깃발이 보이면 그 아래 족장이 있다는 뜻이지.","arrival":"오크가 우글거리는 숲이 펼쳐진다. 어딘가에서 고블린 족장의 깃발이 펄럭인다."},{"id":"opt_boss_room","label":"거석 제단으로 간다","zoneId":"boss_room","zoneName":"태초의 거석 제단","hint":"땅이 울린다 · 카르툰의 기척","tags":["boss"],"risk":"high","gateLv":10,"directConfirmRequired":true,"bossName":"카르툰","confirmLine":"거석 제단 위에서 거대한 그림자가 천천히 일어선다. 카르툰이다. 정말 마주하시겠습니까?","reaction":"저 그림자가 움직이면 지금부터가 마지막 싸움이다. 숨 한 번 고르고 문을 열자.","arrival":"거석 제단 위로 검은 그림자가 솟아오른다. 카르툰이 천천히 고개를 든다."}]}],"verification":{"dialogueStrings":130,"bannedTermHits":0,"bannedTermHitsAllStrings":0,"extendedMetaHits":0,"emojiHits":0,"zoneIdsUsed":14,"zoneIdsTotal":14,"crossroads":7,"stages":7,"options":16,"maxReactionChars":45,"maxLabelChars":15,"passed":true}}/*__ISLAND_CROSSROADS_JSON_END__*/;

  /* ── 파생 상수 ─────────────────────────────────────────────────────────── */
  var ISLAND_HUNT_ZONES = [];
  var BOSS_ZONES = [];
  var ISLAND_ZONES_ALL = [];
  (function () {
    var zs = DATA.zones || {};
    for (var id in zs) {
      if (!Object.prototype.hasOwnProperty.call(zs, id)) continue;
      ISLAND_ZONES_ALL.push(id);
      if (zs[id].kind === 'boss') BOSS_ZONES.push(id);
      else ISLAND_HUNT_ZONES.push(id);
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
  function getZone(zoneId) { return DATA.zones && DATA.zones[zoneId] ? clone(DATA.zones[zoneId]) : null; }
  function getZones() { return clone(DATA.zones); }
  function getData() { return clone(DATA); }
  function personaInfo(key) { return DATA.personas && DATA.personas[key] ? clone(DATA.personas[key]) : null; }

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
  function isOnIsland(zoneId) {
    if (zoneId == null) return true;              /* 구역을 모르면 섬 안으로 본다 */
    return ISLAND_HUNT_ZONES.indexOf(zoneId) >= 0; /* 마을·항구·보스룸·다른 맵에선 발동 안 함 */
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
      title: cr.title,
      openLine: cr.openLine,
      cues: clone(cr.cues),
      rumor: clone(cr.rumor),
      question: cr.question,
      options: out,
      autoPickMs: AUTO_PICK_MS,
      seenKey: cr.seenKey
    };
  }

  /* ── 발동 판정: 이번에 떠야 할 갈림길 하나 ──────────────────────────────── */
  /* 조건: 아직 안 본 갈림길 중 · 내부 triggerLv 충족 · 섬 사냥터에 있음.
     여러 개가 동시에 걸리면 가장 뒤(높은 단계) 하나만 반환 — 지나온 단계는 해소 시 함께 기록. */
  function evaluate(ctx) {
    ctx = ctx || {};
    var pick = null;
    for (var i = 0; i < DATA.crossroads.length; i++) {
      var cr = DATA.crossroads[i];
      if (isSeen(cr)) continue;
      if (!isLevelMet(cr, ctx.level)) continue;
      if (!isOnIsland(ctx.zoneId)) continue;
      pick = cr;
    }
    if (!pick) return { action: 'none', crossroad: null, crossroadId: null, prompt: null, reason: 'no_crossroad' };
    if (shouldDefer(pick, ctx)) {
      return { action: 'defer', crossroad: clone(pick), crossroadId: pick.id, stage: pick.stage, seenKey: pick.seenKey, prompt: null, reason: 'sheet_open' };
    }
    return { action: 'show', crossroad: clone(pick), crossroadId: pick.id, stage: pick.stage, seenKey: pick.seenKey, prompt: getPrompt(pick.id, ctx), reason: 'ok' };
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

  /* ── resolveChoice — 마스터님 직접 선택 ────────────────────────────────── */
  function resolveChoice(crossroadId, optionId, ctx) {
    ctx = ctx || {};
    var cr = getCrossroad(crossroadId);
    if (!cr) return { ok: false, reason: 'unknown_crossroad', crossroadId: crossroadId };
    if (isSeen(cr)) return { ok: false, reason: 'already_seen', crossroadId: cr.id, seenKey: cr.seenKey };
    if (shouldDefer(cr, ctx)) return { ok: false, reason: 'deferred_sheet_open', deferred: true, crossroadId: cr.id, seenKey: cr.seenKey };
    if (!isLevelMet(cr, ctx.level)) return { ok: false, reason: 'not_yet', crossroadId: cr.id };
    if (!isOnIsland(ctx.zoneId)) return { ok: false, reason: 'outside_island', crossroadId: cr.id };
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
    var skipped = (ctx.dryRun === true) ? [] : commitSeen(cr, ctx);
    return {
      ok: true, crossroadId: cr.id, stage: cr.stage, optionId: opt.id,
      zoneId: opt.zoneId, zoneName: opt.zoneName, zone: getZone(opt.zoneId),
      reaction: opt.reaction, arrival: opt.arrival,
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
    if (!isOnIsland(ctx.zoneId)) return { ok: false, reason: 'outside_island', crossroadId: cr.id };

    var m = matchPersona(personality);
    var pickId = cr.personaPick ? cr.personaPick[m.persona] : null;
    var opt = pickId ? findOption(cr, pickId) : null;
    var fallback = false;
    if (!opt || opt.directConfirmRequired || !isOptionAvailable(opt, ctx)) {
      opt = pickSafeOption(cr, ctx);
      fallback = true;
    }
    if (!opt) return { ok: false, reason: 'no_auto_option', crossroadId: cr.id };
    var skipped = (ctx.dryRun === true) ? [] : commitSeen(cr, ctx);
    return {
      ok: true, crossroadId: cr.id, stage: cr.stage, optionId: opt.id,
      zoneId: opt.zoneId, zoneName: opt.zoneName, zone: getZone(opt.zoneId),
      reaction: opt.reaction, arrival: opt.arrival,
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
    ISLAND_HUNT_ZONES: ISLAND_HUNT_ZONES,
    BOSS_ZONES: BOSS_ZONES,
    ISLAND_ZONES_ALL: ISLAND_ZONES_ALL,
    getData: getData,
    getCrossroad: getCrossroad,
    listCrossroads: listCrossroads,
    getZone: getZone,
    getZones: getZones,
    personaInfo: personaInfo,
    seenKey: seenKey,
    isSeen: isSeen,
    markSeen: markSeen,
    resetSeen: resetSeen,
    exportSeen: exportSeen,
    importSeen: importSeen,
    isOnIsland: isOnIsland,
    isLevelMet: isLevelMet,
    shouldDefer: shouldDefer,
    visibleOptions: visibleOptions,
    getPrompt: getPrompt,
    evaluate: evaluate,
    resolveChoice: resolveChoice,
    autoPickByPersonality: autoPickByPersonality,
    resolvePersona: resolvePersona,
    matchPersona: matchPersona,
    configure: configure
  };
  return api;
});
