/* ============================================================================
   《JIU ONLINE》 살아 있는 대사·이벤트 확장팩 1탄 — 200줄 (0 크레딧)
   독립 데이터 모듈  window.JIU_DIALOGUE_V1
   · destination_banter 40 · town_npc_banter 24 · defiance_duel 20
     · fatal_memorial 10 · camp_life 6 · level_rumors_100 100 = 200줄
   · 제4의 벽 보호: 대사 텍스트에 게임 메타 용어 0% · 유니코드 이모지 0
   · 기존 index.html · work/jiu-3d-test-ghpages/ 쓰기 0 (독립 모듈)
   · level_rumors_100: minLv · zone · targetMob · tone(rumor/relic_glow/tragedy/
     vengeance/duty/mystery) · originTown(npcZoneScope) · glow(등급 빛깔)
   · 빌드: build_pack.py · 검증: validate_pack.py
   ============================================================================ */
(function (global) {
  'use strict';
  /*__PACK_JSON_START__*/
  var JIU_DIALOGUE_V1 = {
  "meta": {
    "id": "jiu3d_dialogue_pack_v1_200",
    "version": "1.0.0",
    "title": "《JIU ONLINE》 살아 있는 대사·이벤트 확장팩 1탄 — 200줄",
    "date": "2026-12-30",
    "credit": 0,
    "emoji": 0,
    "wallRule": "no_meta_terms",
    "totalLines": 200,
    "categories": {
      "destination_banter": 40,
      "town_npc_banter": 24,
      "defiance_duel": 20,
      "fatal_memorial": 10,
      "camp_life": 6,
      "level_rumors_100": 100
    },
    "chatterboxRate": 0.4,
    "chatterboxRule": {
      "rate": 0.4,
      "rosterCount": 10,
      "chatterboxCount": 4,
      "chatterboxNpcIds": [
        "ti_potion",
        "sc_skillbook",
        "sc_broker",
        "ef_skillbook"
      ],
      "effect": "수다쟁이 상인은 대화·방문 시 level_rumors_100 소문(빛깔 무기·비극·복수·사명감 힌트)을 2배 자주 흘려준다. 일반 상인은 기본 빈도로 흘린다.",
      "rumorReactionBranch": "meta.rumorReactionBranch.byTrait — 수다쟁이 상인 소문 뒤 성향별 영웅 받아치기 6종"
    },
    "npcZoneScope": {
      "talking_island": {
        "townName": "① 태초 마을",
        "allowedZones": [
          "pier",
          "bridge",
          "waterfall",
          "plaza",
          "ruins",
          "mushroom",
          "north_gate",
          "orc_camp",
          "boss_island",
          "hw_west",
          "hw_plaza"
        ],
        "highwayFerryOnly": true,
        "note": "① 태초의 섬 8구역 + 태초의 거석 제단(카르툰) + 1.5 관문길 나룻배 소문(서쪽 갈림길·원형 광장)까지만. ② 잿빛 지하묘지 · ③ 백은의 성채 · ④ 요정의 안개숲 및 최종 우두머리 직접 유도 0%.",
        "finalBossSpreadAllowed": false
      },
      "silver_citadel": {
        "townName": "③ 백은 마을",
        "allowedZones": [
          "hw_west",
          "hw_plaza",
          "hw_gate",
          "hw_bridge",
          "hw_exit",
          "catacomb3",
          "catacomb2",
          "catacomb1",
          "catacomb_boss",
          "cit_gate",
          "cit_square",
          "cit_market",
          "cit_bridge",
          "cit_bossroad"
        ],
        "highwayFerryOnly": false,
        "note": "1.5 관문길 · ② 잿빛 지하묘지(②-3→②-2→②-1→모르가스 왕좌) · ③ 백은의 성채 5구역 소문.",
        "finalBossSpreadAllowed": false
      },
      "elf_outpost": {
        "townName": "④ 요정의 안개숲 초소",
        "allowedZones": [
          "elf_gate",
          "elf_petal",
          "elf_shrine",
          "elf_deep",
          "elf_boss"
        ],
        "highwayFerryOnly": false,
        "note": "④ 요정의 안개숲 동급·인접 구역 소문만.",
        "finalBossSpreadAllowed": false
      }
    },
    "glowGradeMap": {
      "초록빛": {
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "푸른빛": {
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "붉은빛": {
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "보랏빛": {
        "grade": "legend",
        "hex": "#c07cff"
      },
      "황금빛": {
        "grade": "hidden",
        "hex": "#ffd25a"
      }
    },
    "tones": [
      "rumor",
      "relic_glow",
      "tragedy",
      "vengeance",
      "duty",
      "mystery"
    ],
    "rumorReactionBranch": {
      "scope": "chatterbox_npc_rumor",
      "note": "수다쟁이 상인이 흘린 소문을 들은 파티 영웅이 성향에 따라 한 마디 받아치고 목적지로 이어진다. 각 소문 text 뒤에 아래 성향별 받아치기를 붙여 말풍선 2줄로 연출한다.",
      "byTrait": {
        "탐욕": {
          "key": "greed",
          "sample": "빛깔이 그렇다면 값나가는 물건이 틀림없어. 내가 먼저 가 보지.",
          "favor": [
            "relic_glow",
            "rumor"
          ]
        },
        "호전": {
          "key": "bellicose",
          "sample": "좋아, 그 녀석의 목을 먼저 보겠다. 앞장서지.",
          "favor": [
            "vengeance",
            "duty"
          ]
        },
        "냉정": {
          "key": "calm",
          "sample": "소문만으로는 부족해. 지형과 수부터 확인하고 움직이지.",
          "favor": [
            "mystery",
            "rumor"
          ]
        },
        "겁쟁이": {
          "key": "coward",
          "sample": "그, 그런 곳은 준비를 더 하고 가야 하지 않을까…",
          "favor": [
            "tragedy",
            "mystery"
          ]
        },
        "기사도": {
          "key": "chivalry",
          "sample": "사람이 죽어 나간다면 그냥 넘길 수 없지. 출발하자.",
          "favor": [
            "duty",
            "tragedy"
          ]
        },
        "학자": {
          "key": "scholar",
          "sample": "옛 기록과 맞아떨어지는군. 직접 확인해 볼 가치가 있어.",
          "favor": [
            "mystery",
            "relic_glow"
          ]
        }
      }
    },
    "engineHints": {
      "load": "script src=\"work/aden-idle-rpg/dialogue_pack_v1_100/jiu3d_dialogue_pack_v1_200.js\" → window.JIU_DIALOGUE_V1",
      "standalone": "기존 index.html · work/jiu-3d-test-ghpages/ 쓰기 0 (독립 모듈)",
      "levelRumorFlow": "level_rumors_100: minLv 도달 + originTown 마을 상인(수다쟁이 2배 빈도) 대화 → targetMob/targetZone 으로 출격 유도",
      "chatterboxField": "마을 상인 데이터의 chatterbox=true 상인만 소문 전령(2배 빈도). meta.chatterboxRule.chatterboxNpcIds 참조"
    }
  },
  "destination_banter": [
    {
      "id": "d01",
      "text": "코볼트 족장이 옛 기사의 명검을 숨겨 뒀다잖아. 그게 진짜면 오늘 우리 손에 들어오는 거야.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "island",
      "zone": "pier",
      "pair": "isl_pier_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "탐욕 성향 · 보물 소문에 먼저 반응",
      "category": "destination_banter"
    },
    {
      "id": "d02",
      "text": "그 명검은 주인을 백 년째 기다렸지. 제 발로 찾아가는 게 검의 예의다.",
      "speaker": "hero",
      "trait": "기사도",
      "stage": "island",
      "zone": "pier",
      "pair": "isl_pier_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "기사도 성향 · 유물의 예의를 중시",
      "category": "destination_banter"
    },
    {
      "id": "d03",
      "text": "폭포 여울 물소리가 유난히 맑아. 저 아래 바위에 옛 룬 문양이 잠겨 있다는 소문을 들었어.",
      "speaker": "hero",
      "trait": "학자",
      "stage": "island",
      "zone": "bridge",
      "pair": "isl_bridge_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "학자 성향 · 유적·룬 호기심",
      "category": "destination_banter"
    },
    {
      "id": "d04",
      "text": "물속은 발이 미끄러워. 룬을 꺼내기 전에 물가에 떠내려오는 것부터 살피자.",
      "speaker": "hero",
      "trait": "냉정",
      "stage": "island",
      "zone": "waterfall",
      "pair": "isl_bridge_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "냉정 성향 · 위험 먼저 점검",
      "category": "destination_banter"
    },
    {
      "id": "d05",
      "text": "세계수 광장 뿌리 틈마다 고블린이 우글거린다더라… 꼭 거기로 가야 해? 난 여기서도 충분한데.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "stage": "island",
      "zone": "plaza",
      "pair": "isl_plaza_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "겁쟁이 성향 · 위험 회피 발언",
      "category": "destination_banter"
    },
    {
      "id": "d06",
      "text": "도망칠 곳을 찾을 시간에 무기부터 고쳐 잡아. 광장 한가운데가 가장 시원하니까.",
      "speaker": "hero",
      "trait": "호전",
      "stage": "island",
      "zone": "plaza",
      "pair": "isl_plaza_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "호전 성향 · 겁쟁이를 다그침",
      "category": "destination_banter"
    },
    {
      "id": "d07",
      "text": "고대 유적 기둥에 태초의 글씨가 남아 있대. 세계수가 오염되기 전의 기록일지도 몰라.",
      "speaker": "hero",
      "trait": "학자",
      "stage": "island",
      "zone": "ruins",
      "pair": "isl_ruins_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "학자 성향 · 태초 기록 집착",
      "category": "destination_banter"
    },
    {
      "id": "d08",
      "text": "글씨가 금가루로 박혀 있으면 더 좋고 말야. 가서 직접 읽어 보자.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "island",
      "zone": "ruins",
      "pair": "isl_ruins_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "탐욕 성향 · 유적의 금빛에 반응",
      "category": "destination_banter"
    },
    {
      "id": "d09",
      "text": "버섯 숲에는 황금빛으로 빛나는 슬라임이 숨었다더군. 눈이 아플 만큼 반짝인대.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "island",
      "zone": "mushroom",
      "pair": "isl_mushroom_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "탐욕 성향 · 황금빛 먹잇감",
      "category": "destination_banter"
    },
    {
      "id": "d10",
      "text": "그 반짝이는 놈들 독이 묻어 있으면 어쩌려고… 손대기 전에 한 번 더 생각하자.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "stage": "island",
      "zone": "mushroom",
      "pair": "isl_mushroom_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "겁쟁이 성향 · 독 걱정",
      "category": "destination_banter"
    },
    {
      "id": "d11",
      "text": "북부 성문에는 고블린 대족장이 버티고 있대. 마을 사람들이 밤마다 그쪽을 보며 잠을 못 이룬다고.",
      "speaker": "hero",
      "trait": "기사도",
      "stage": "island",
      "zone": "north_gate",
      "pair": "isl_north_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "기사도 성향 · 마을 사람 걱정",
      "category": "destination_banter"
    },
    {
      "id": "d12",
      "text": "성문을 넘으면 오크 야영지가 이어져. 불빛이 촘촘하니 정면으로 밀기 전에 순서를 정하자.",
      "speaker": "hero",
      "trait": "냉정",
      "stage": "island",
      "zone": "orc_camp",
      "pair": "isl_north_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "냉정 성향 · 전열 정비",
      "category": "destination_banter"
    },
    {
      "id": "d13",
      "text": "관문길 서쪽 갈림길에는 오크 무리가 길목을 막고 있대. 길을 비켜 달라고 정중히 부탁하러 가자.",
      "speaker": "hero",
      "trait": "호전",
      "stage": "highway",
      "zone": "hw_west",
      "pair": "hw_west_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "호전 성향 · 권유를 빙자한 도전",
      "category": "destination_banter"
    },
    {
      "id": "d14",
      "text": "원형 광장 한가운데엔 옛 선봉대의 깃발이 꽂혀 있었다더군. 거기서 잠시 호흡을 고르자.",
      "speaker": "hero",
      "trait": "기사도",
      "stage": "highway",
      "zone": "hw_plaza",
      "pair": "hw_plaza_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "기사도 성향 · 옛 선봉대 추모",
      "category": "destination_banter"
    },
    {
      "id": "d15",
      "text": "지하묘지 성문은 해가 지면 저절로 열린다는 이야기가 있어. 해가 넘어가기 전에 도착해야 해.",
      "speaker": "hero",
      "trait": "학자",
      "stage": "highway",
      "zone": "hw_gate",
      "pair": "hw_gate_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "학자 성향 · 옛 전설 확인",
      "category": "destination_banter"
    },
    {
      "id": "d16",
      "text": "석조 아치교는 난간이 무너진 곳이 많아. 발밑을 보고 천천히 건너자.",
      "speaker": "hero",
      "trait": "냉정",
      "stage": "highway",
      "zone": "hw_bridge",
      "pair": "hw_bridge_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "냉정 성향 · 지형 점검",
      "category": "destination_banter"
    },
    {
      "id": "d17",
      "text": "성채 출구 길까지 가면 백은의 성채가 보인대. 성벽 아래에 버려진 보물 상자가 있다는 소문도 있어.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "highway",
      "zone": "hw_exit",
      "pair": "hw_exit_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "탐욕 성향 · 성채 보물 상자",
      "category": "destination_banter"
    },
    {
      "id": "d18",
      "text": "관문길을 넘으면 돌아가기 멀다더라… 물약은 넉넉한가? 하나씩 세어 보고 출발하자.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "stage": "highway",
      "zone": "hw_exit",
      "pair": "hw_exit_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "겁쟁이 성향 · 귀환 거리 불안",
      "category": "destination_banter"
    },
    {
      "id": "d19",
      "text": "6시 계단 묘역 동쪽 끝에 보물 석실이 숨겨져 있대. 관을 지키는 망령이 아직 잠들지 않았다더군.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "catacomb",
      "zone": "catacomb3",
      "pair": "catacomb3_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "탐욕 성향 · 비밀 보물 석실",
      "category": "destination_banter"
    },
    {
      "id": "d20",
      "text": "계단 아래에서 쇠사슬 끄는 소리가 난다던데… 밤에 혼자 내려가면 안 될 것 같아.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "stage": "catacomb",
      "zone": "catacomb3",
      "pair": "catacomb3_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "겁쟁이 성향 · 밤의 공포",
      "category": "destination_banter"
    },
    {
      "id": "d21",
      "text": "석교 대광장에서 저주받은 기사가 아직도 서 있다는 소문이 있어. 그를 편히 눕혀 드리는 것도 기사의 일이지.",
      "speaker": "hero",
      "trait": "기사도",
      "stage": "catacomb",
      "zone": "catacomb2",
      "pair": "catacomb2_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "기사도 성향 · 망자의 안식을 배려",
      "category": "destination_banter"
    },
    {
      "id": "d22",
      "text": "대광장은 바닥 돌이 빠진 곳이 많아. 해골 창병의 창끝보다 발밑이 먼저 위험해.",
      "speaker": "hero",
      "trait": "냉정",
      "stage": "catacomb",
      "zone": "catacomb2",
      "pair": "catacomb2_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "냉정 성향 · 발밑 지형 우선",
      "category": "destination_banter"
    },
    {
      "id": "d23",
      "text": "상층 예배당 회랑 벽화에 봉인의식이 그려져 있대. 모르가스의 약점이 거기 적혀 있을지도 몰라.",
      "speaker": "hero",
      "trait": "학자",
      "stage": "catacomb",
      "zone": "catacomb1",
      "pair": "catacomb1_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "학자 성향 · 봉인 벽화 해독",
      "category": "destination_banter"
    },
    {
      "id": "d24",
      "text": "예배당 회랑까지 올라왔으면 모르가스의 왕좌는 코앞이야. 숨 돌릴 시간은 그놈 목을 보면 정하자.",
      "speaker": "hero",
      "trait": "호전",
      "stage": "catacomb",
      "zone": "catacomb1",
      "pair": "catacomb1_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "호전 성향 · 우두머리전 기대",
      "category": "destination_banter"
    },
    {
      "id": "d25",
      "text": "모르가스의 왕좌 앞에는 저주받은 성직자들이 무릎을 꿇고 있다더라. 성스러운 자리를 더럽히는 건 용납 못 해.",
      "speaker": "hero",
      "trait": "기사도",
      "stage": "catacomb",
      "zone": "catacomb1",
      "pair": "catacomb_boss_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "기사도 성향 · 성역 수호",
      "category": "destination_banter"
    },
    {
      "id": "d26",
      "text": "왕좌 곁에 옛 왕실의 금장식이 묻혀 있대. 시체도 금을 가리지는 않는다더군.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "catacomb",
      "zone": "catacomb3",
      "pair": "catacomb_boss_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "탐욕 성향 · 왕실 금장식",
      "category": "destination_banter"
    },
    {
      "id": "d27",
      "text": "부러진 옛 성문은 한때 백은의 성채를 지키던 자리야. 무너진 문 앞에서 경의를 표하고 들어가자.",
      "speaker": "hero",
      "trait": "기사도",
      "stage": "citadel",
      "zone": "cit_gate",
      "pair": "cit_gate_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "기사도 성향 · 옛 성문 예우",
      "category": "destination_banter"
    },
    {
      "id": "d28",
      "text": "분수 광장의 물은 아직도 마르지 않았다더군. 성채가 무너진 뒤에도 그 물만은 맑다고 해.",
      "speaker": "hero",
      "trait": "학자",
      "stage": "citadel",
      "zone": "cit_square",
      "pair": "cit_gate_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "학자 성향 · 마르지 않는 분수",
      "category": "destination_banter"
    },
    {
      "id": "d29",
      "text": "시장 상점가 창고에는 주인이 사라진 상자들이 쌓여 있대. 봉인이 멀쩡한 것도 있겠지.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "citadel",
      "zone": "cit_market",
      "pair": "cit_market_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "탐욕 성향 · 봉인된 상자",
      "category": "destination_banter"
    },
    {
      "id": "d30",
      "text": "북동 관문 돌다리는 늑대인간 무리가 지키고 있대. 다리 위에서 마주치면 밀려날 수 있으니 앞쪽에서 끌어내자.",
      "speaker": "hero",
      "trait": "냉정",
      "stage": "citadel",
      "zone": "cit_bridge",
      "pair": "cit_market_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "냉정 성향 · 유인 작전",
      "category": "destination_banter"
    },
    {
      "id": "d31",
      "text": "백은의 성채 대성문 뒤에 다크엘프 수장이 앉아 있대. 저 문을 열고 위를 보여 주지.",
      "speaker": "hero",
      "trait": "호전",
      "stage": "citadel",
      "zone": "cit_bossroad",
      "pair": "cit_bossroad_1",
      "order": 1,
      "trigger": "zone_rumor",
      "relation_hint": "호전 성향 · 대성문 정면 돌파",
      "category": "destination_banter"
    },
    {
      "id": "d32",
      "text": "성채 안은 골목마다 그림자가 길다더라. 뒤에서 슬쩍 다가오는 게 제일 무서워.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "stage": "citadel",
      "zone": "cit_market",
      "pair": "cit_bossroad_1",
      "order": 2,
      "trigger": "zone_rumor",
      "relation_hint": "겁쟁이 성향 · 골목 그림자 공포",
      "category": "destination_banter"
    },
    {
      "id": "d33",
      "text": "성좌께서 저쪽으로 가자고 하셨으니 따르겠다. 서두르지 말고 대열을 갖춰 따라가자.",
      "speaker": "hero",
      "trait": "기사도",
      "stage": "any",
      "zone": "any",
      "pair": "master_accept_1",
      "order": 1,
      "trigger": "master_accept_10s",
      "relation_hint": "10초 안 마스터님 응답 수용 · 충성 반응",
      "category": "destination_banter"
    },
    {
      "id": "d34",
      "text": "성좌의 눈은 틀리지 않더군. 저쪽에 값나가는 게 있든 없든, 가 보면 알겠지.",
      "speaker": "hero",
      "trait": "탐욕",
      "stage": "any",
      "zone": "any",
      "pair": "master_accept_2",
      "order": 1,
      "trigger": "master_accept_10s",
      "relation_hint": "10초 안 마스터님 응답 수용 · 탐욕 반응",
      "category": "destination_banter"
    },
    {
      "id": "d35",
      "text": "흥, 성좌의 말씀도 좋지만 이 몸의 창이 더 빠르다. 이번 길은 내가 정하지.",
      "speaker": "hero",
      "trait": "오만",
      "stage": "any",
      "zone": "any",
      "pair": "master_reject_1",
      "order": 1,
      "trigger": "master_reject_10s",
      "relation_hint": "거역 전조 · 오만 성향 5~10% 거부 반응",
      "category": "destination_banter"
    },
    {
      "id": "d36",
      "text": "저, 성좌님… 저쪽은 위험해 보여요. 미안하지만 이번엔 다른 길로 돌아가요, 네?",
      "speaker": "hero",
      "trait": "겁쟁이",
      "stage": "any",
      "zone": "any",
      "pair": "master_reject_2",
      "order": 1,
      "trigger": "master_reject_10s",
      "relation_hint": "거역 전조 · 겁쟁이 성향 5~10% 거부 반응",
      "category": "destination_banter"
    },
    {
      "id": "d37",
      "text": "아니요, 성좌님. 저 길은 제 발이 먼저 거부하네요. 오늘은 제 고집대로 가겠습니다.",
      "speaker": "hero",
      "trait": "고집쟁이",
      "stage": "any",
      "zone": "any",
      "pair": "master_reject_3",
      "order": 1,
      "trigger": "master_reject_10s",
      "relation_hint": "거역 전조 · 고집쟁이 성향 5~10% 거부 반응",
      "category": "destination_banter"
    },
    {
      "id": "d38",
      "text": "성좌께서 답이 없으니 내가 정한다. 물약이 절반 아래로 줄었으니 가까운 마을에 들렀다 오자.",
      "speaker": "leader",
      "trait": "냉정",
      "stage": "any",
      "zone": "any",
      "pair": "leader_decide_1",
      "order": 1,
      "trigger": "leader_decide_10s",
      "relation_hint": "10초 미응답 · 리더가 물약 잔량 보고 귀환 결정",
      "category": "destination_banter"
    },
    {
      "id": "d39",
      "text": "성좌의 침묵은 우리를 믿는다는 뜻이겠지. 대열을 추스르고 앞 구역으로 가겠다.",
      "speaker": "leader",
      "trait": "기사도",
      "stage": "any",
      "zone": "any",
      "pair": "leader_decide_2",
      "order": 1,
      "trigger": "leader_decide_10s",
      "relation_hint": "10초 미응답 · 리더가 전진 결정",
      "category": "destination_banter"
    },
    {
      "id": "d40",
      "text": "결정이 늦어지면 기회도 늦어진다. 내가 앞장서니 모두 내 등 뒤로 붙어라.",
      "speaker": "leader",
      "trait": "호전",
      "stage": "any",
      "zone": "any",
      "pair": "leader_decide_3",
      "order": 1,
      "trigger": "leader_decide_10s",
      "relation_hint": "10초 미응답 · 리더가 선두 돌격 결정",
      "category": "destination_banter"
    }
  ],
  "town_npc_banter": [
    {
      "id": "t01",
      "text": "선생님, 주홍 물약 열 병만 챙겨 주세요. 단골값은 챙겨 주시고요.",
      "speaker": "hero",
      "npc_role": "potion",
      "npc_id": "ti_potion",
      "originTown": "talking_island",
      "pair": "npc_potion_1",
      "order": 1,
      "theme": "단골",
      "relation_hint": "rel_potion_01",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t02",
      "text": "단골님은 잔말 없이 잘 사 가시니 늘 특별히 드리지요. 큰 병에 따뜻하게 데워 마시면 더 좋답니다.",
      "speaker": "npc",
      "npc_role": "potion",
      "npc_id": "ti_potion",
      "originTown": "talking_island",
      "pair": "npc_potion_1",
      "order": 2,
      "theme": "단골",
      "relation_hint": "rel_potion_01",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t03",
      "text": "오늘은 루멘이 조금 모자라요. 외상 장부에 한 줄만 적어 주세요.",
      "speaker": "hero",
      "npc_role": "potion",
      "npc_id": "ti_potion",
      "originTown": "talking_island",
      "pair": "npc_potion_2",
      "order": 1,
      "theme": "외상",
      "relation_hint": "rel_potion_02",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t04",
      "text": "장부에 적어 두지요. 원정에서 살아 돌아오는 걸로 이자를 받으니 손해는 아니에요.",
      "speaker": "npc",
      "npc_role": "potion",
      "npc_id": "ti_potion",
      "originTown": "talking_island",
      "pair": "npc_potion_2",
      "order": 2,
      "theme": "외상",
      "relation_hint": "rel_potion_02",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t05",
      "text": "혹시 마음에 두신 분 계세요? 이렇게 예쁘신데.",
      "speaker": "hero",
      "npc_role": "potion",
      "npc_id": "ti_potion",
      "originTown": "talking_island",
      "pair": "npc_potion_3",
      "order": 1,
      "theme": "짝사랑",
      "relation_hint": "rel_potion_03",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t06",
      "text": "…웃으면서 물으시니 대답하기 어렵게 되네요. 대장간 쪽에 계신 분께 매일 물약을 서비스로 드리고 있어요.",
      "speaker": "npc",
      "npc_role": "potion",
      "npc_id": "ti_potion",
      "originTown": "talking_island",
      "pair": "npc_potion_3",
      "order": 2,
      "theme": "짝사랑",
      "relation_hint": "rel_potion_03",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t07",
      "text": "선생님, 오늘은 어떤 옛이야기가 궁금하세요? 마을 소문이라도 들려 드릴까요?",
      "speaker": "hero",
      "npc_role": "skillbook",
      "npc_id": "ti_skillbook",
      "originTown": "talking_island",
      "pair": "npc_skillbook_1",
      "order": 1,
      "theme": "말동무",
      "relation_hint": "rel_skillbook_01",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t08",
      "text": "우물가에 앉아 책을 읽다 보면 말동무가 없어 심심했지요. 마을 소문이라면 귀가 열립니다.",
      "speaker": "npc",
      "npc_role": "skillbook",
      "npc_id": "ti_skillbook",
      "originTown": "talking_island",
      "pair": "npc_skillbook_1",
      "order": 2,
      "theme": "말동무",
      "relation_hint": "rel_skillbook_01",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t09",
      "text": "이 책, 두껍고 무거워요. 글씨는 누가 쓴 거예요?",
      "speaker": "hero",
      "npc_role": "skillbook",
      "npc_id": "ti_skillbook",
      "originTown": "talking_island",
      "pair": "npc_skillbook_2",
      "order": 1,
      "theme": "장인과 제자",
      "relation_hint": "rel_skillbook_02",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t10",
      "text": "제 스승님께서 밤마다 필사하신 것이지요. 그분은 제가 글을 쓸 때마다 잉크 냄새를 맡고는 웃으셨습니다.",
      "speaker": "npc",
      "npc_role": "skillbook",
      "npc_id": "ti_skillbook",
      "originTown": "talking_island",
      "pair": "npc_skillbook_2",
      "order": 2,
      "theme": "장인과 제자",
      "relation_hint": "rel_skillbook_02",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t11",
      "text": "매일 들르는 손님이 있으면 좋겠어요. 마음에 드는 책이 있으면 꼭 사 가겠다고 약속할게요.",
      "speaker": "hero",
      "npc_role": "skillbook",
      "npc_id": "ti_skillbook",
      "originTown": "talking_island",
      "pair": "npc_skillbook_3",
      "order": 1,
      "theme": "단골",
      "relation_hint": "rel_skillbook_03",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t12",
      "text": "표지가 해진 책을 아껴 가져가시는 분이면 좋겠네요. 당신 이야기는 꽤 두꺼운 책만큼 재미있어요.",
      "speaker": "npc",
      "npc_role": "skillbook",
      "npc_id": "ti_skillbook",
      "originTown": "talking_island",
      "pair": "npc_skillbook_3",
      "order": 2,
      "theme": "단골",
      "relation_hint": "rel_skillbook_03",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t13",
      "text": "이 검 좀 봐 주세요. 어제 오크 무리한테 이가 나갔어요.",
      "speaker": "hero",
      "npc_role": "weapon",
      "npc_id": "ti_weapon",
      "originTown": "talking_island",
      "pair": "npc_weapon_1",
      "order": 1,
      "theme": "단골",
      "relation_hint": "rel_weapon_01",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t14",
      "text": "또 이가 나갔군. 수리할 때마다 자네 자루 솜씨가 늘고 있으니 좋은 일이지. 이리 가져와.",
      "speaker": "npc",
      "npc_role": "weapon",
      "npc_id": "ti_weapon",
      "originTown": "talking_island",
      "pair": "npc_weapon_1",
      "order": 2,
      "theme": "단골",
      "relation_hint": "rel_weapon_01",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t15",
      "text": "지금 루멘이 모자라요. 외상으로 한 자루만 챙겨 주세요.",
      "speaker": "hero",
      "npc_role": "weapon",
      "npc_id": "ti_weapon",
      "originTown": "talking_island",
      "pair": "npc_weapon_2",
      "order": 1,
      "theme": "외상",
      "relation_hint": "rel_weapon_02",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t16",
      "text": "외상 장부에 적어 두지. 살아서 돌아와 갚는 게 제일 좋은 값이야.",
      "speaker": "npc",
      "npc_role": "weapon",
      "npc_id": "ti_weapon",
      "originTown": "talking_island",
      "pair": "npc_weapon_2",
      "order": 2,
      "theme": "외상",
      "relation_hint": "rel_weapon_02",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t17",
      "text": "스승님 이야기 좀 해 주세요. 불 앞에서 어떤 가르침을 받으셨어요?",
      "speaker": "hero",
      "npc_role": "weapon",
      "npc_id": "ti_weapon",
      "originTown": "talking_island",
      "pair": "npc_weapon_3",
      "order": 1,
      "theme": "장인과 제자",
      "relation_hint": "rel_weapon_03",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t18",
      "text": "스승님은 늘 '쇠는 화난다고 이기는 게 아니다' 하고 말씀하셨지. 자네도 불 앞에 앉을 때마다 그 말을 새겨 들어.",
      "speaker": "npc",
      "npc_role": "weapon",
      "npc_id": "ti_weapon",
      "originTown": "talking_island",
      "pair": "npc_weapon_3",
      "order": 2,
      "theme": "장인과 제자",
      "relation_hint": "rel_weapon_03",
      "reusableTowns": [
        "talking_island",
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t19",
      "text": "집사님, 저는 아직 오두막 같은 작은 집밖에 어울리지 않을까요?",
      "speaker": "hero",
      "npc_role": "broker",
      "npc_id": "sc_broker",
      "originTown": "silver_citadel",
      "pair": "npc_broker_1",
      "order": 1,
      "theme": "오두막 꿈",
      "relation_hint": "rel_broker_01",
      "reusableTowns": [
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t20",
      "text": "오두막도 좋은 분양입니다. 처마 아래 놓일 꽃 한 분까지 제가 정성껏 골라 드리지요.",
      "speaker": "npc",
      "npc_role": "broker",
      "npc_id": "sc_broker",
      "originTown": "silver_citadel",
      "pair": "npc_broker_1",
      "order": 2,
      "theme": "오두막 꿈",
      "relation_hint": "rel_broker_01",
      "reusableTowns": [
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t21",
      "text": "직접 산 집이 없어요. 들를 때마다 남의 집 구경만 했네요.",
      "speaker": "hero",
      "npc_role": "broker",
      "npc_id": "sc_broker",
      "originTown": "silver_citadel",
      "pair": "npc_broker_2",
      "order": 1,
      "theme": "단골",
      "relation_hint": "rel_broker_02",
      "reusableTowns": [
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t22",
      "text": "분양 상담은 단골이 되어야 깊어지는 겁니다. 당신은 이미 세 번째 방문이시니 예습은 끝나신 셈이지요.",
      "speaker": "npc",
      "npc_role": "broker",
      "npc_id": "sc_broker",
      "originTown": "silver_citadel",
      "pair": "npc_broker_2",
      "order": 2,
      "theme": "단골",
      "relation_hint": "rel_broker_02",
      "reusableTowns": [
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t23",
      "text": "집사님은 이런 저택에 사시니까 모험가의 오두막이 우스워 보이시겠어요?",
      "speaker": "hero",
      "npc_role": "broker",
      "npc_id": "sc_broker",
      "originTown": "silver_citadel",
      "pair": "npc_broker_3",
      "order": 1,
      "theme": "오두막 꿈",
      "relation_hint": "rel_broker_03",
      "reusableTowns": [
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    },
    {
      "id": "t24",
      "text": "백은의 성채에 근무하기 전, 저도 처마가 새는 오두막에서 살았습니다. 좋은 집은 방 수가 아니라 함께 사는 사람으로 정해지는 법이지요.",
      "speaker": "npc",
      "npc_role": "broker",
      "npc_id": "sc_broker",
      "originTown": "silver_citadel",
      "pair": "npc_broker_3",
      "order": 2,
      "theme": "오두막 꿈",
      "relation_hint": "rel_broker_03",
      "reusableTowns": [
        "silver_citadel",
        "elf_outpost"
      ],
      "category": "town_npc_banter"
    }
  ],
  "defiance_duel": [
    {
      "id": "f01",
      "text": "성좌님이 정하신 길이야말로 내 검을 아껴 두는 길이지. 사양하겠습니다. 이 몸은 내가 정한 길로 갑니다.",
      "speaker": "hero",
      "trait": "오만",
      "event": "defiance",
      "relation_hint": "명령 거역 · 오만 성향",
      "category": "defiance_duel"
    },
    {
      "id": "f02",
      "text": "아니요, 성좌님. 저 벼랑길로는 못 갑니다. 제 고집이 그렇다고 하니 그냥 둘 수 없습니다.",
      "speaker": "hero",
      "trait": "고집쟁이",
      "event": "defiance",
      "relation_hint": "명령 거역 · 고집쟁이 성향",
      "category": "defiance_duel"
    },
    {
      "id": "f03",
      "text": "성좌여, 싸우지 않는 길을 택하라 하셨습니까? 나는 피를 보지 않고는 돌아가지 않습니다.",
      "speaker": "hero",
      "trait": "호전적",
      "event": "defiance",
      "relation_hint": "명령 거역 · 호전적 성향",
      "category": "defiance_duel"
    },
    {
      "id": "f04",
      "text": "저, 성좌님… 저쪽은 절대 안 돼요. 무슨 말을 하셔도, 저는 여기서 못 움직이겠어요.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "event": "defiance",
      "relation_hint": "명령 거역 · 겁쟁이 성향",
      "category": "defiance_duel"
    },
    {
      "id": "f05",
      "text": "어찌 됐든 길은 내가 옳았더군. 성좌님의 결정도 그리 나쁘지는 않았지만 말이지.",
      "speaker": "hero",
      "trait": "오만",
      "event": "defiance_success",
      "relation_hint": "거역 성공 · 우쭐",
      "category": "defiance_duel"
    },
    {
      "id": "f06",
      "text": "보셨습니까! 저 길로 가니 놈들이 두 배로 나왔고, 두 배로 시원했지.",
      "speaker": "hero",
      "trait": "호전적",
      "event": "defiance_success",
      "relation_hint": "거역 성공 · 우쭐",
      "category": "defiance_duel"
    },
    {
      "id": "f07",
      "text": "흥, 내 고집이 이번에도 틀리지 않았다. 다음에도 성좌님 말보다 내 발이 먼저 나설걸?",
      "speaker": "hero",
      "trait": "고집쟁이",
      "event": "defiance_success",
      "relation_hint": "거역 성공 · 우쭐",
      "category": "defiance_duel"
    },
    {
      "id": "f08",
      "text": "저… 제가 너무 겁을 냈네요. 성좌님 말씀대로 갔으면 아무 일 없었을 텐데, 죄송합니다.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "event": "defiance_fail_apology",
      "relation_hint": "거역 실패 · 머쓱한 사과",
      "category": "defiance_duel"
    },
    {
      "id": "f09",
      "text": "윽… 제가 너무 앞서 갔습니다. 성좌님께서 멈추라고 하셨을 때 들었어야 했는데.",
      "speaker": "hero",
      "trait": "호전적",
      "event": "defiance_fail_apology",
      "relation_hint": "거역 실패 · 머쓱한 사과",
      "category": "defiance_duel"
    },
    {
      "id": "f10",
      "text": "이번엔 내 판단이 짧았다. 인정하지. 다음 길은 성좌님이 정하시지.",
      "speaker": "hero",
      "trait": "오만",
      "event": "defiance_fail_apology",
      "relation_hint": "거역 실패 · 머쓱한 사과",
      "category": "defiance_duel"
    },
    {
      "id": "f11",
      "text": "마스터님 말씀에 토를 달아?! 그 혀를 고치기 전에는 어느 길도 못 간다. 내 앞에서 검을 들어라!",
      "speaker": "loyalist",
      "trait": "기사도",
      "event": "duel_challenge",
      "relation_hint": "충신의 분노 결투 신청",
      "category": "defiance_duel"
    },
    {
      "id": "f12",
      "text": "성좌님의 결정을 두고 입을 놀렸으면 그 목소리 값을 치러라. 결투를 신청한다!",
      "speaker": "loyalist",
      "trait": "충성",
      "event": "duel_challenge",
      "relation_hint": "충신의 분노 결투 신청",
      "category": "defiance_duel"
    },
    {
      "id": "f13",
      "text": "우리 모두 성좌님의 길을 따라 목숨을 걸었어. 그런데 네가 감히? 당장 내 손과 겨뤄 봐.",
      "speaker": "loyalist",
      "trait": "의리파",
      "event": "duel_challenge",
      "relation_hint": "충신의 분노 결투 신청",
      "category": "defiance_duel"
    },
    {
      "id": "f14",
      "text": "검을 뽑아라. 오늘 네 오만을 여기서 꺾어 놓고 다시 대열에 서겠다.",
      "speaker": "loyalist",
      "trait": "기사도",
      "event": "duel_challenge",
      "relation_hint": "충신의 분노 결투 신청",
      "category": "defiance_duel"
    },
    {
      "id": "f15",
      "text": "이겼다고 으스대는 게 아니다. 이제 와서 성좌님 앞에 무릎 꿇고 잘못을 빌어라.",
      "speaker": "loyalist",
      "trait": "기사도",
      "event": "duel_victory_lecture",
      "relation_hint": "승리 훈계",
      "category": "defiance_duel"
    },
    {
      "id": "f16",
      "text": "들었나? 성좌님의 말은 우리 모두의 길이다. 다시는 토를 달지 마라.",
      "speaker": "loyalist",
      "trait": "충성",
      "event": "duel_victory_lecture",
      "relation_hint": "승리 훈계",
      "category": "defiance_duel"
    },
    {
      "id": "f17",
      "text": "칼을 버리고 한 손을 잡아 주지. 동료의 손은 언제나 뻗어 있으니 다음엔 그걸 잡아라.",
      "speaker": "loyalist",
      "trait": "의리파",
      "event": "duel_victory_lecture",
      "relation_hint": "승리 훈계",
      "category": "defiance_duel"
    },
    {
      "id": "f18",
      "text": "…흠. 오늘은 내 칼이 짧았지. 성좌님의 말에 한 번 더 귀를 기울이겠다.",
      "speaker": "hero",
      "trait": "오만",
      "event": "duel_defeat_reflect",
      "relation_hint": "패배 반성",
      "category": "defiance_duel"
    },
    {
      "id": "f19",
      "text": "크윽… 멋진 한 방이었다. 이 정도로 내 주둥이를 막을 줄이야. 다음엔 내가 이긴다.",
      "speaker": "hero",
      "trait": "호전적",
      "event": "duel_defeat_reflect",
      "relation_hint": "패배 반성",
      "category": "defiance_duel"
    },
    {
      "id": "f20",
      "text": "으… 내가 무슨 짓을 한 거죠. 성좌님, 용서해 주세요. 다시는 이러지 않겠습니다.",
      "speaker": "hero",
      "trait": "겁쟁이",
      "event": "duel_defeat_reflect",
      "relation_hint": "패배 반성",
      "category": "defiance_duel"
    }
  ],
  "fatal_memorial": [
    {
      "id": "m01",
      "text": "…갈비뼈 사이로 바람이 지나가는군. 이 정도 상처는 숨기면 동료가 걱정할 테니, 아지트에서 며칠 눕겠습니다.",
      "speaker": "hero",
      "event": "duel_injury",
      "probability": "1.0%",
      "relation_hint": "일반 결투 부상 · 아지트 요양",
      "category": "fatal_memorial"
    },
    {
      "id": "m02",
      "text": "아지트 창가에 기대어 밖을 보니, 다친 덕에 하늘을 오랜만에 봤습니다. 물약은 두고 가시지요.",
      "speaker": "hero",
      "event": "recovery",
      "probability": "1.0%",
      "relation_hint": "요양 중 여운",
      "category": "fatal_memorial"
    },
    {
      "id": "m03",
      "text": "칼이 미끄러져 깊게 들어갔다… 미안하다. 네 요양비는 내 원정 수당에서 보태지.",
      "speaker": "loyalist",
      "event": "injury_apology",
      "probability": "1.0%",
      "relation_hint": "가해 동료의 사과 · 유대 회복",
      "category": "fatal_memorial"
    },
    {
      "id": "m04",
      "text": "이 결투는 훈련이 아니다. 한쪽의 숨이 멎을 때까지 — 목숨을 건 결투를 청한다.",
      "speaker": "hero",
      "event": "life_duel_declare",
      "probability": "rare",
      "relation_hint": "목숨을 건 결투(생사결) 선언",
      "category": "fatal_memorial"
    },
    {
      "id": "m05",
      "text": "…좋다. 두 사람의 명예가 걸린 일이니 성좌로서 결투를 허락하노라. 다만 서로의 숨을 끝까지 지켜보겠다.",
      "speaker": "leader",
      "event": "life_duel_permission",
      "probability": "rare",
      "relation_hint": "생사결 · 마스터님 2중 확인 [결투 허락]",
      "category": "fatal_memorial"
    },
    {
      "id": "m06",
      "text": "칼을 거두어라! 오늘 두 사람의 목숨은 성좌가 맡겠다. 원한은 시간이 갚게 두고, 지금은 동료로 서서 걸어가라.",
      "speaker": "leader",
      "event": "life_duel_mediation",
      "probability": "rare",
      "relation_hint": "생사결 · 마스터님 2중 확인 [중재한다]",
      "category": "fatal_memorial"
    },
    {
      "id": "m07",
      "text": "여기 잠든 이는 끝까지 동료 뒤에 서 있던 검객이다. 비석은 작아도 그 그림자는 우리가 대신 길게 지고 간다.",
      "speaker": "hero",
      "event": "memorial",
      "relation_hint": "추모비 영구 기록",
      "category": "fatal_memorial"
    },
    {
      "id": "m08",
      "text": "그의 묵은 검을 이어받았다. 무게가 달라질 때마다 그가 뒤에서 어깨를 붙잡아 주는 것 같군.",
      "speaker": "hero",
      "event": "keepsake_inherit",
      "relation_hint": "유품·인연 유산 계승",
      "category": "fatal_memorial"
    },
    {
      "id": "m09",
      "text": "…비석에 적을 글자가 이렇게 짧을 줄 몰랐지. 오늘 밤 한 잔은 이쪽에 먼저 부어 두겠다.",
      "speaker": "loyalist",
      "event": "memorial_comrade",
      "relation_hint": "동료 추모 · 추모비 잔 부기",
      "category": "fatal_memorial"
    },
    {
      "id": "m10",
      "text": "아직 식지 않았군… 이 검은 내가 거두지. 좋은 원료가 되겠어.",
      "speaker": "hero",
      "event": "corpse_collector",
      "trait": "시체수집가",
      "relation_hint": "시체수집가 전용 소름 대사 · 유품 수집",
      "category": "fatal_memorial"
    }
  ],
  "camp_life": [
    {
      "id": "c01",
      "text": "비가 내리니 갑옷 틈새로 물이 스며드네. 잠시 나무 밑에서 빗소리나 듣지.",
      "speaker": "hero",
      "mood": "rain",
      "category": "camp_life"
    },
    {
      "id": "c02",
      "text": "바람이 센 날이면 옛 전우들의 목소리가 들리는 것 같아. 흔들리는 풀만 봐도 마음이 아려.",
      "speaker": "hero",
      "mood": "wind",
      "category": "camp_life"
    },
    {
      "id": "c03",
      "text": "밤하늘의 별이 유난히 낮게 내려앉았군. 모닥불 옆에 앉아 누가 먼저 잠들지 내기라도 할까.",
      "speaker": "hero",
      "mood": "night",
      "category": "camp_life"
    },
    {
      "id": "c04",
      "text": "숨을 고르는 동안 빵 한 조각을 나누지. 배를 채워야 검이 무겁지 않은 법이니까.",
      "speaker": "hero",
      "mood": "rest",
      "category": "camp_life"
    },
    {
      "id": "c05",
      "text": "그 옛날 태초 마을 우물가에서 처음 만났을 때, 우리가 이렇게까지 올 줄 알았겠나.",
      "speaker": "hero",
      "mood": "memory",
      "category": "camp_life"
    },
    {
      "id": "c06",
      "text": "저 녀석, 아까부터 팔을 만지고 있더라. 상처를 감추는 버릇이 늘지… 내가 먼저 물어봐야겠어.",
      "speaker": "hero",
      "mood": "worry",
      "category": "camp_life"
    }
  ],
  "level_rumors_100": [
    {
      "id": "rumor_001",
      "text": "소문 들었어? 부두 초원 갯가에는 슬라임이 밤마다 몰려와 나룻배 밧줄을 갉아 먹는대. 아침마다 뱃사공들이 울상이라더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 1,
      "maxLv": 9,
      "band": "1-9",
      "zone": "pier",
      "zoneName": "부두 초원",
      "targetZone": "pier",
      "targetZoneName": "부두 초원",
      "targetMob": {
        "key": "slime",
        "name": "슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_002",
      "text": "부두 초원 고블린들이 주워 온 초록빛이 도는 반지를 끼고 다닌대. 강물에 반짝이는 걸 줍는 자가 임자라더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 1,
      "maxLv": 9,
      "band": "1-9",
      "zone": "pier",
      "zoneName": "부두 초원",
      "targetZone": "pier",
      "targetZoneName": "부두 초원",
      "targetMob": {
        "key": "goblin",
        "name": "고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_003",
      "text": "소문 들었어? 부두 초원 창고 뒤 코볼트 굴에서 푸른빛이 새어 나온대. 푸른빛이 도는 단검이 묻혀 있다는 말도 있어.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 1,
      "maxLv": 9,
      "band": "1-9",
      "zone": "pier",
      "zoneName": "부두 초원",
      "targetZone": "pier",
      "targetZoneName": "부두 초원",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_004",
      "text": "요즘 밤마다 부두 초원 등대 아래에서 황금빛 슬라임이 굴러다닌대. 잡으면 루멘이 쏟아진다는데 아무도 못 잡았다더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 1,
      "maxLv": 9,
      "band": "1-9",
      "zone": "pier",
      "zoneName": "부두 초원",
      "targetZone": "pier",
      "targetZoneName": "부두 초원",
      "targetMob": {
        "key": "gold_slime",
        "name": "황금 슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_005",
      "text": "부두 초원 고블린들이 마을 창고를 뒤지고 있대. 더 이상 마을 사람들이 밤잠을 설치면 안 돼. 우리가 나서서 쫓아내자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 1,
      "maxLv": 9,
      "band": "1-9",
      "zone": "pier",
      "zoneName": "부두 초원",
      "targetZone": "pier",
      "targetZoneName": "부두 초원",
      "targetMob": {
        "key": "goblin",
        "name": "고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_006",
      "text": "강 건너 상단이 코볼트 무리에게 짐을 다 털렸대. 수레꾼 아저씨가 그 길만 보면 눈물을 글썽여. 한 번쯤 혼내 줘야 하지 않겠어?",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 1,
      "maxLv": 9,
      "band": "1-9",
      "zone": "pier",
      "zoneName": "부두 초원",
      "targetZone": "pier",
      "targetZoneName": "부두 초원",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_007",
      "text": "소문 들었어? 대교 초원 다리 아래 고블린 보따리에서 초록빛이 번쩍이더래. 초록빛이 감도는 활줄이 들었다는 이야기도 돌아.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 2,
      "maxLv": 9,
      "band": "1-9",
      "zone": "bridge",
      "zoneName": "대교 초원",
      "targetZone": "bridge",
      "targetZoneName": "대교 초원",
      "targetMob": {
        "key": "goblin",
        "name": "고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_008",
      "text": "대교 초원에서 코볼트가 푸른빛이 도는 갑옷 조각을 등에 지고 다닌대. 저놈만 잡으면 푸른빛 보물을 챙길 수 있대.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 2,
      "maxLv": 9,
      "band": "1-9",
      "zone": "bridge",
      "zoneName": "대교 초원",
      "targetZone": "bridge",
      "targetZoneName": "대교 초원",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_009",
      "text": "대교 초원에서 고블린이 마을 아이의 점심 보따리를 빼앗아 갔대. 아이가 하루 종일 울어서 마음이 쓰여. 가서 되찾아 오자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "bridge",
      "zoneName": "대교 초원",
      "targetZone": "bridge",
      "targetZoneName": "대교 초원",
      "targetMob": {
        "key": "goblin",
        "name": "고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_010",
      "text": "대교 초원 풀숲에서 황금빛으로 빛나는 슬라임이 목격됐대. 어디로 굴러갔는지 아무도 못 봤다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "bridge",
      "zoneName": "대교 초원",
      "targetZone": "bridge",
      "targetZoneName": "대교 초원",
      "targetMob": {
        "key": "gold_slime",
        "name": "황금 슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_011",
      "text": "대교 초원에서 장사꾼 두 명이 오크에게 길을 막혔었대. 짐을 내려놓고 겨우 도망쳤다는데 한 명은 아직 다리를 다쳐 누워 있대.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "bridge",
      "zoneName": "대교 초원",
      "targetZone": "bridge",
      "targetZoneName": "대교 초원",
      "targetMob": {
        "key": "orc",
        "name": "오크",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_012",
      "text": "대교 초원에 코볼트가 너무 불어나서 마을 사람들이 장 보러 다니지도 못한대. 우리가 길을 열어 줘야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "bridge",
      "zoneName": "대교 초원",
      "targetZone": "bridge",
      "targetZoneName": "대교 초원",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_013",
      "text": "소문 들었어? 폭포 여울 위쪽 바위에 코볼트 둥지가 있어서 알을 지키는 놈들이 특히 사납다더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "waterfall",
      "zoneName": "폭포 여울",
      "targetZone": "waterfall",
      "targetZoneName": "폭포 여울",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_014",
      "text": "폭포 물안개가 걷히는 아침이면 여울 바닥에 초록빛이 반짝인대. 초록빛이 깃든 물약 병이 남아 있는 거라더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "waterfall",
      "zoneName": "폭포 여울",
      "targetZone": "waterfall",
      "targetZoneName": "폭포 여울",
      "targetMob": {
        "key": "slime",
        "name": "슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_015",
      "text": "폭포 여울 낚시꾼이 황금빛 슬라임을 낚아 올릴 뻔했대. 그날 밤 폭포 윗물이 금빛으로 번졌다더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "waterfall",
      "zoneName": "폭포 여울",
      "targetZone": "waterfall",
      "targetZoneName": "폭포 여울",
      "targetMob": {
        "key": "gold_slime",
        "name": "황금 슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_016",
      "text": "폭포 여울에서 물을 길던 아낙이 고블린에게서 달아나다 발목을 다쳤대. 어린 동생이 아직도 언니 곁을 떠나지 않는다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 4,
      "maxLv": 9,
      "band": "1-9",
      "zone": "waterfall",
      "zoneName": "폭포 여울",
      "targetZone": "waterfall",
      "targetZoneName": "폭포 여울",
      "targetMob": {
        "key": "goblin",
        "name": "고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_017",
      "text": "폭포 여울에 독 고블린이 물길을 더럽혀 아래 마을 우물까지 독이 번지고 있대. 더 퍼지기 전에 우리가 막아야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 4,
      "maxLv": 9,
      "band": "1-9",
      "zone": "waterfall",
      "zoneName": "폭포 여울",
      "targetZone": "waterfall",
      "targetZoneName": "폭포 여울",
      "targetMob": {
        "key": "poison_goblin",
        "name": "독 고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_018",
      "text": "폭포 여울에서 코볼트가 빨래하는 아낙들의 바구니를 물고 달아났대. 이번엔 빼앗긴 걸 그냥 넘기지 말자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 3,
      "maxLv": 9,
      "band": "1-9",
      "zone": "waterfall",
      "zoneName": "폭포 여울",
      "targetZone": "waterfall",
      "targetZoneName": "폭포 여울",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_019",
      "text": "세계수 광장 뿌리 아래 고블린 굴이 있는데, 안에 옛 모험가의 유품이 산처럼 쌓여 있다더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 5,
      "maxLv": 9,
      "band": "1-9",
      "zone": "plaza",
      "zoneName": "세계수 광장",
      "targetZone": "plaza",
      "targetZoneName": "세계수 광장",
      "targetMob": {
        "key": "goblin",
        "name": "고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_020",
      "text": "세계수 광장에 오크가 오면서 약초 캐던 할머니가 다치셨대. 그 뒤로 아무도 광장 곁 약초를 캐지 못한대.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 5,
      "maxLv": 9,
      "band": "1-9",
      "zone": "plaza",
      "zoneName": "세계수 광장",
      "targetZone": "plaza",
      "targetZoneName": "세계수 광장",
      "targetMob": {
        "key": "orc",
        "name": "오크",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_021",
      "text": "세계수 광장 아래 웅덩이에 산성 슬라임이 엉겨 있는데, 그 안에 초록빛이 은은하게 번지는 갑옷이 잠겨 있대.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 5,
      "maxLv": 9,
      "band": "1-9",
      "zone": "plaza",
      "zoneName": "세계수 광장",
      "targetZone": "plaza",
      "targetZoneName": "세계수 광장",
      "targetMob": {
        "key": "hard_slime",
        "name": "산성 슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_022",
      "text": "소문 들었어? 세계수 광장에서 독 고블린이 푸른빛이 일렁이는 창을 끌고 다닌대. 푸른빛이 번지는 창끝이 아주 날카롭다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 6,
      "maxLv": 9,
      "band": "1-9",
      "zone": "plaza",
      "zoneName": "세계수 광장",
      "targetZone": "plaza",
      "targetZoneName": "세계수 광장",
      "targetMob": {
        "key": "poison_goblin",
        "name": "독 고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_023",
      "text": "세계수 광장에서 태어난 놈들이 마을 쪽으로 자꾸 내려온대. 더 이상 마을 사람들이 희생되면 안 돼. 우리가 광장을 막아야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 5,
      "maxLv": 9,
      "band": "1-9",
      "zone": "plaza",
      "zoneName": "세계수 광장",
      "targetZone": "plaza",
      "targetZoneName": "세계수 광장",
      "targetMob": {
        "key": "orc",
        "name": "오크",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_024",
      "text": "요즘 세계수 열매에서 고블린이 태어난다는 말, 들어 봤어? 밤마다 광장 위에서 푸른빛 껍질이 터진다더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 6,
      "maxLv": 9,
      "band": "1-9",
      "zone": "plaza",
      "zoneName": "세계수 광장",
      "targetZone": "plaza",
      "targetZoneName": "세계수 광장",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_025",
      "text": "소문 들었어? 고대 유적 기둥에 태초의 글씨가 새겨져 있대. 광산 코볼트들이 그 돌을 캐다가 판에 팔고 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "ruins",
      "zoneName": "고대 유적",
      "targetZone": "ruins",
      "targetZoneName": "고대 유적",
      "targetMob": {
        "key": "mine_kobalt",
        "name": "광산 코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_026",
      "text": "고대 유적 지하 통로에서 광산 코볼트가 초록빛이 도는 곡괭이를 메고 나온대. 초록빛이 번지는 곡괭이날이 아주 단단하대.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "ruins",
      "zoneName": "고대 유적",
      "targetZone": "ruins",
      "targetZoneName": "고대 유적",
      "targetMob": {
        "key": "mine_kobalt",
        "name": "광산 코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_027",
      "text": "고대 유적 안쪽 홉고블린이 푸른빛이 일렁이는 철퇴를 들고 다닌대. 푸른빛을 뿜는 철퇴라니, 탐날 만하지?",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "ruins",
      "zoneName": "고대 유적",
      "targetZone": "ruins",
      "targetZoneName": "고대 유적",
      "targetMob": {
        "key": "hobgoblin",
        "name": "홉고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_028",
      "text": "고대 유적에서 돌을 나르던 인부들이 오크 무리에게 쫓겼대. 한 명은 돌계단에 넘어져 다리를 다쳤다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "ruins",
      "zoneName": "고대 유적",
      "targetZone": "ruins",
      "targetZoneName": "고대 유적",
      "targetMob": {
        "key": "orc",
        "name": "오크",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_029",
      "text": "고대 유적 통로마다 독 고블린이 독주머니를 걸어 놨대. 지나가는 모험가들이 줄줄이 쓰러지고 있어. 우리가 치워 줘야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "ruins",
      "zoneName": "고대 유적",
      "targetZone": "ruins",
      "targetZoneName": "고대 유적",
      "targetMob": {
        "key": "poison_goblin",
        "name": "독 고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_030",
      "text": "버섯 숲 깊은 곳에 사람 키만큼 큰 산성 슬라임이 있대. 그 밑에 옛 모험가의 약초 주머니가 굳어 있다더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "mushroom",
      "zoneName": "버섯 숲",
      "targetZone": "mushroom",
      "targetZoneName": "버섯 숲",
      "targetMob": {
        "key": "hard_slime",
        "name": "산성 슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_031",
      "text": "버섯 숲에서 광산 코볼트가 초록빛이 은은한 등불을 메고 다닌대. 초록빛이 비치는 쪽에 좋은 약초가 자란다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "mushroom",
      "zoneName": "버섯 숲",
      "targetZone": "mushroom",
      "targetZoneName": "버섯 숲",
      "targetMob": {
        "key": "mine_kobalt",
        "name": "광산 코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_032",
      "text": "버섯 숲 안개 사이로 황금빛이 번쩍이는 슬라임이 굴러다닌대. 황금빛이 감도는 것 중에 귀한 보물이 있다는 말도 있어.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "mushroom",
      "zoneName": "버섯 숲",
      "targetZone": "mushroom",
      "targetZoneName": "버섯 숲",
      "targetMob": {
        "key": "gold_slime",
        "name": "황금 슬라임",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "황금빛",
        "grade": "hidden",
        "hex": "#ffd25a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_033",
      "text": "버섯 숲에서 버섯을 따던 소녀가 독 고블린에게서 달아나다 독버섯 연기를 마셨대. 아직 기침이 멎지 않는다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "mushroom",
      "zoneName": "버섯 숲",
      "targetZone": "mushroom",
      "targetZoneName": "버섯 숲",
      "targetMob": {
        "key": "poison_goblin",
        "name": "독 고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_034",
      "text": "버섯 숲 가장자리 밭을 코볼트가 다 밟아 놓았대. 농부가 한 해 농사를 잃었어. 가서 길을 비켜 주지 않으면 안 되겠어.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "mushroom",
      "zoneName": "버섯 숲",
      "targetZone": "mushroom",
      "targetZoneName": "버섯 숲",
      "targetMob": {
        "key": "kobalt",
        "name": "코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_035",
      "text": "북부 성문에서 고블린 족장이 행상을 붙잡아 갔대. 짐마차도 통째로 사라졌어. 더 늦기 전에 구하러 가야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "north_gate",
      "zoneName": "북부 성문",
      "targetZone": "north_gate",
      "targetZoneName": "북부 성문",
      "targetMob": {
        "key": "goblin_chief",
        "name": "고블린 족장",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_036",
      "text": "북부 성문 앞 고블린 대족장이 마을을 내려다보고 있대. 더 이상 피해가 커지면 안 돼. 우리가 나서서 성문을 지켜야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "north_gate",
      "zoneName": "북부 성문",
      "targetZone": "north_gate",
      "targetZoneName": "북부 성문",
      "targetMob": {
        "key": "goblin_warchief",
        "name": "고블린 대족장",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_037",
      "text": "고블린 대족장이 붉은빛이 이글거리는 도끼를 들고 있대. 그 붉은빛이 번지는 도끼만 빼앗으면 성문을 지킬 수 있을지도 몰라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "north_gate",
      "zoneName": "북부 성문",
      "targetZone": "north_gate",
      "targetZoneName": "북부 성문",
      "targetMob": {
        "key": "goblin_warchief",
        "name": "고블린 대족장",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "붉은빛",
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_038",
      "text": "북부 성문 안 거석 제단에 카르툰이란 오크 우두머리가 앉아 있대. 놈에게 잡아간 마을 사람들이 아직 살아 있다는 소문도 있어. 우리가 구하러 가자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "north_gate",
      "zoneName": "북부 성문",
      "targetZone": "boss_island",
      "targetZoneName": "태초의 거석 제단",
      "targetMob": {
        "key": "kartoon",
        "name": "카르툰",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_039",
      "text": "오크 야영지에서 고블린 대족장이 붉은빛이 일렁이는 갑옷을 입고 다닌대. 붉은빛이 솟는 갑옷이라니, 눈이 번쩍 뜨이지.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "orc_camp",
      "zoneName": "오크 야영지",
      "targetZone": "orc_camp",
      "targetZoneName": "오크 야영지",
      "targetMob": {
        "key": "goblin_warchief",
        "name": "고블린 대족장",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "붉은빛",
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_040",
      "text": "소문 들었어? 오크 야영지 뒤편에 잡아먹힌 상단의 수레가 버려져 있대. 짐은 그대로 남아 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "orc_camp",
      "zoneName": "오크 야영지",
      "targetZone": "orc_camp",
      "targetZoneName": "오크 야영지",
      "targetMob": {
        "key": "orc",
        "name": "오크",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_041",
      "text": "오크 야영지 홉고블린 무리가 마을 가축을 자꾸 물어 간대. 목동이 울면서 소를 찾고 있어. 가서 무리를 흩어 놓자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "orc_camp",
      "zoneName": "오크 야영지",
      "targetZone": "orc_camp",
      "targetZoneName": "오크 야영지",
      "targetMob": {
        "key": "hobgoblin",
        "name": "홉고블린",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_042",
      "text": "요즘 밤마다 오크 야영지에서 커다란 북소리가 울린대. 대족장이 무슨 준비를 하는지 아무도 모른다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "orc_camp",
      "zoneName": "오크 야영지",
      "targetZone": "orc_camp",
      "targetZoneName": "오크 야영지",
      "targetMob": {
        "key": "goblin_warchief",
        "name": "고블린 대족장",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_043",
      "text": "관문길 서쪽 갈림길에는 오크 무리가 길목을 막고 있대. 상단이 줄줄이 발길을 돌리고 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 10,
      "maxLv": 15,
      "band": "10-15",
      "zone": "hw_west",
      "zoneName": "관문길 · 서쪽 갈림길",
      "targetZone": "hw_west",
      "targetZoneName": "관문길 · 서쪽 갈림길",
      "targetMob": {
        "key": "orc",
        "name": "오크",
        "planned": false
      },
      "originTown": "talking_island",
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_044",
      "text": "관문길 원형 광장에서 광산 코볼트가 초록빛이 도는 투구를 쓰고 돌아다닌대. 초록빛이 스며든 투구는 화살도 튕겨 낸다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 11,
      "maxLv": 15,
      "band": "10-15",
      "zone": "hw_plaza",
      "zoneName": "관문길 · 원형 광장",
      "targetZone": "hw_plaza",
      "targetZoneName": "관문길 · 원형 광장",
      "targetMob": {
        "key": "mine_kobalt",
        "name": "광산 코볼트",
        "planned": false
      },
      "originTown": "talking_island",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ti_potion",
        "ti_skillbook",
        "ti_weapon"
      ]
    },
    {
      "id": "rumor_045",
      "text": "관문길 지하묘지 성문에서 스켈레톤 병사가 빠져나와 길목으로 퍼지고 있대. 지나가는 행인들이 다치기 전에 우리가 막아야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 12,
      "maxLv": 15,
      "band": "10-15",
      "zone": "hw_gate",
      "zoneName": "관문길 · 지하묘지 성문",
      "targetZone": "hw_gate",
      "targetZoneName": "관문길 · 지하묘지 성문",
      "targetMob": {
        "key": "skeleton",
        "name": "스켈레톤",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_046",
      "text": "관문길 지하묘지 성문 앞에서 고블린 대족장이 성문지기를 덮쳤대. 성문지기의 가족이 아직 문 앞에서 기다리고 있더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 12,
      "maxLv": 15,
      "band": "10-15",
      "zone": "hw_gate",
      "zoneName": "관문길 · 지하묘지 성문",
      "targetZone": "hw_gate",
      "targetZoneName": "관문길 · 지하묘지 성문",
      "targetMob": {
        "key": "goblin_warchief",
        "name": "고블린 대족장",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_047",
      "text": "관문길 석조 아치교에서 화염 코볼트가 푸른빛이 타오르는 검을 물고 다닌대. 불꽃 속에서 푸른빛이 번쩍인다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 13,
      "maxLv": 15,
      "band": "10-15",
      "zone": "hw_bridge",
      "zoneName": "관문길 · 석조 아치교",
      "targetZone": "hw_bridge",
      "targetZoneName": "관문길 · 석조 아치교",
      "targetMob": {
        "key": "flame_kobalt",
        "name": "화염 코볼트",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_048",
      "text": "성채 출구 길에서 코볼트 두목이 붉은빛이 번쩍이는 창을 세워 두었대. 붉은빛이 흐르는 창끝은 성문 철문도 뚫는다더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 14,
      "maxLv": 15,
      "band": "10-15",
      "zone": "hw_exit",
      "zoneName": "관문길 · 성채 출구 길",
      "targetZone": "hw_exit",
      "targetZoneName": "관문길 · 성채 출구 길",
      "targetMob": {
        "key": "elite_kobalt",
        "name": "코볼트 두목",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "붉은빛",
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_049",
      "text": "소문 들었어? 6시 계단 묘역 동쪽 끝에 비밀 보물 석실이 있대. 보물지기가 황금 깃발을 들고 그 앞을 지킨다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "treasure_warden",
        "name": "보물지기",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_050",
      "text": "계단 묘역 관들 사이로 무덤 수호자가 초록빛이 스며든 방패를 들고 돌아다닌대. 초록빛이 감도는 방패라니 희한하지.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "tomb_warden",
        "name": "무덤 수호자",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_051",
      "text": "6시 계단 묘역 아래층에서 해골 창병이 푸른빛이 흐르는 창을 세워 두었대. 푸른빛이 번지는 창끝을 아직 아무도 꺾지 못했다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "skeleton_lancer",
        "name": "해골 창병",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_052",
      "text": "묘역 계단에서 실종된 모험가가 구울 무리에게 끌려갔대. 동료가 사흘째 계단 앞을 떠나지 못하고 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "ghoul",
        "name": "구울",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_053",
      "text": "계단 묘역에 맹독 구울이 번져서 동굴 물줄기까지 독이 탔대. 더 퍼지기 전에 우리가 막아야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "venom_ghoul",
        "name": "맹독 구울",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_054",
      "text": "요즘 밤마다 6시 계단 묘역에서 은빛 등불이 흔들린대. 저주받은 기사가 관을 하나씩 살피고 다닌다는 소문이 있어.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "cursed_knight",
        "name": "저주받은 기사",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_055",
      "text": "계단 묘역에 들어갔던 마을 사람 셋이 역병 좀비에게 물려 돌아오지 못했대. 그 가족들이 지금도 계단 위에서 기다려. 가서 원한을 갚아 주자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "plague_zombie",
        "name": "역병 좀비",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_056",
      "text": "보물 석실의 보물지기가 보랏빛이 피어오르는 황금 열쇠를 허리춤에 차고 있대. 보랏빛이 감도는 열쇠라니, 꼭 챙기고 싶어지잖아.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 14,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb3",
      "zoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetZone": "catacomb3",
      "targetZoneName": "잿빛 지하묘지 · 6시 계단 묘역",
      "targetMob": {
        "key": "treasure_warden",
        "name": "보물지기",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "보랏빛",
        "grade": "legend",
        "hex": "#c07cff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_057",
      "text": "석교 대광장에서 해골 창병 우두머리가 푸른빛이 일렁이는 투구를 쓰고 있대. 푸른빛이 도는 투구를 벗기면 대광장이 조용해진다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 19,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb2",
      "zoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetZone": "catacomb2",
      "targetZoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetMob": {
        "key": "skeleton_lancer",
        "name": "해골 창병",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_058",
      "text": "석교 대광장 물길에서 맹독 구울이 푸른빛이 번지는 단검을 물고 다닌대. 독기 속에서 푸른빛이 번쩍인다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 19,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb2",
      "zoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetZone": "catacomb2",
      "targetZoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetMob": {
        "key": "venom_ghoul",
        "name": "맹독 구울",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_059",
      "text": "석교 대광장에서 저주받은 기사가 붉은빛이 이글거리는 대검을 짚고 서 있대. 그를 눕히면 붉은빛 검을 얻을 수 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 19,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb2",
      "zoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetZone": "catacomb2",
      "targetZoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetMob": {
        "key": "cursed_knight",
        "name": "저주받은 기사",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "붉은빛",
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_060",
      "text": "석교 대광장 다리 밑에서 행상 가족이 구울에게 덮쳤대. 아버지는 도망쳤지만 두 아이는 아직 대광장에 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 19,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb2",
      "zoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetZone": "catacomb2",
      "targetZoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetMob": {
        "key": "ghoul",
        "name": "구울",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_061",
      "text": "대광장에 역병 좀비가 퍼지면서 위쪽 예배당까지 역병 기운이 번지고 있대. 우리가 막지 않으면 마을까지 갈 거야.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 19,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb2",
      "zoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetZone": "catacomb2",
      "targetZoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetMob": {
        "key": "plague_zombie",
        "name": "역병 좀비",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_062",
      "text": "요즘 대광장 석교 아래에서 푸른 불빛이 오르내린대. 옛 왕실의 행렬이 아직 그 다리를 건너는 게 아닌가 싶어.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 19,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb2",
      "zoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetZone": "catacomb2",
      "targetZoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetMob": {
        "key": "skeleton_soldier",
        "name": "스켈레톤 병사",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_063",
      "text": "대광장에서 해골 창병에게 동료를 잃은 기사가 아직 혼자 싸우고 있대. 우리가 가서 힘을 보태야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 19,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb2",
      "zoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetZone": "catacomb2",
      "targetZoneName": "잿빛 지하묘지 · 석교 대광장",
      "targetMob": {
        "key": "skeleton_lancer",
        "name": "해골 창병",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_064",
      "text": "상층 예배당 회랑 벽화에 봉인의식이 그려져 있대. 모르가스의 약점이 그 그림 속에 숨어 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 24,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb1",
      "zoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetZone": "catacomb1",
      "targetZoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetMob": {
        "key": "zombie",
        "name": "좀비",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_065",
      "text": "예배당 회랑 성가대 자리에 해골 병사가 초록빛이 은은한 성서를 안고 있대. 초록빛이 번지는 성서라니, 탐나지 않아?",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 24,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb1",
      "zoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetZone": "catacomb1",
      "targetZoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetMob": {
        "key": "skeleton_soldier",
        "name": "스켈레톤 병사",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_066",
      "text": "예배당 회랑 제단 뒤에서 구울이 푸른빛이 도는 반지를 꼈대. 푸른빛이 피어오르는 반지를 빼앗으면 좋겠는데.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 24,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb1",
      "zoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetZone": "catacomb1",
      "targetZoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetMob": {
        "key": "ghoul",
        "name": "구울",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_067",
      "text": "예배당 회랑에서 기도하던 수녀가 역병 좀비에게 목숨을 잃었대. 마지막까지 종을 잡고 계셨다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 24,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb1",
      "zoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetZone": "catacomb1",
      "targetZoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetMob": {
        "key": "plague_zombie",
        "name": "역병 좀비",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_068",
      "text": "상층 예배당 회랑 종이 한밤중에 저절로 울린대. 모르가스가 왕좌에서 눈을 뜬 신호라더라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 24,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb1",
      "zoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetZone": "catacomb1",
      "targetZoneName": "잿빛 지하묘지 · 상층 예배당 회랑",
      "targetMob": {
        "key": "skeleton",
        "name": "스켈레톤",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_069",
      "text": "피의 모르가스가 그동안 얼마나 많은 모험가를 삼켰는지 아나? 더 이상 사람이 죽으면 안 돼. 우리가 나서야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 28,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb_boss",
      "zoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetZone": "catacomb_boss",
      "targetZoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetMob": {
        "key": "morgas_boss",
        "name": "피의 모르가스",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_070",
      "text": "모르가스의 왕좌에 보랏빛이 시뻘겋게 피어오르는 왕관이 놓여 있대. 그 왕관을 깨뜨리는 자가 성채의 길을 연다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 28,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb_boss",
      "zoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetZone": "catacomb_boss",
      "targetZoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetMob": {
        "key": "morgas_boss",
        "name": "피의 모르가스",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "보랏빛",
        "grade": "legend",
        "hex": "#c07cff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_071",
      "text": "모르가스에게 가족을 잃은 자들이 왕좌 앞에 촛불을 켜 두었대. 오늘 그 촛불을 끄러 우리가 가는 거야.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 28,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb_boss",
      "zoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetZone": "catacomb_boss",
      "targetZoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetMob": {
        "key": "morgas_boss",
        "name": "피의 모르가스",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_072",
      "text": "모르가스의 왕좌 뒤편 검은 문 너머로 백은의 성채가 이어진대. 그 문을 지나면 성채의 진짜 주인이 기다린다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 28,
      "maxLv": 28,
      "band": "14-28",
      "zone": "catacomb_boss",
      "zoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetZone": "catacomb_boss",
      "targetZoneName": "잿빛 지하묘지 · 모르가스의 왕좌",
      "targetMob": {
        "key": "morgas_boss",
        "name": "피의 모르가스",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_073",
      "text": "소문 들었어? 백은의 성채 부러진 옛 성문 아래에 옛 수호대의 깃발이 묻혀 있대. 문을 넘은 자만 볼 수 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 28,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_gate",
      "zoneName": "백은의 성채 · 부러진 옛 성문",
      "targetZone": "cit_gate",
      "targetZoneName": "백은의 성채 · 부러진 옛 성문",
      "targetMob": {
        "key": "orc",
        "name": "오크",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_074",
      "text": "옛 성문 앞 광산 코볼트가 초록빛이 도는 투구를 쓰고 다닌대. 초록빛이 스며든 투구면 성문 돌을 잘 견디겠지.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 28,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_gate",
      "zoneName": "백은의 성채 · 부러진 옛 성문",
      "targetZone": "cit_gate",
      "targetZoneName": "백은의 성채 · 부러진 옛 성문",
      "targetMob": {
        "key": "mine_kobalt",
        "name": "광산 코볼트",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_075",
      "text": "옛 성문에 들어가던 상단이 스켈레톤에게 덮쳤대. 마부만 겨우 살아 돌아와 문 앞에서 울고 있더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 28,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_gate",
      "zoneName": "백은의 성채 · 부러진 옛 성문",
      "targetZone": "cit_gate",
      "targetZoneName": "백은의 성채 · 부러진 옛 성문",
      "targetMob": {
        "key": "skeleton",
        "name": "스켈레톤",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_076",
      "text": "분수 광장에서 라이칸이 푸른빛이 일렁이는 발톱을 번뜩인대. 푸른빛이 도는 발톱을 베어 내면 광장이 조용해진다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 28,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_square",
      "zoneName": "백은의 성채 · 분수 광장",
      "targetZone": "cit_square",
      "targetZoneName": "백은의 성채 · 분수 광장",
      "targetMob": {
        "key": "lycan",
        "name": "라이칸",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_077",
      "text": "분수 광장 바닥에 해골 병사가 초록빛이 번지는 방패를 버리고 다닌대. 초록빛이 도는 방패는 물어 오면 쓸모가 있겠지.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 28,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_square",
      "zoneName": "백은의 성채 · 분수 광장",
      "targetZone": "cit_square",
      "targetZoneName": "백은의 성채 · 분수 광장",
      "targetMob": {
        "key": "skeleton_soldier",
        "name": "스켈레톤 병사",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_078",
      "text": "분수 광장에서 고블린 대족장이 물을 마시러 온 주민을 덮쳤대. 광장 분수가 피로 물들었다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 28,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_square",
      "zoneName": "백은의 성채 · 분수 광장",
      "targetZone": "cit_square",
      "targetZoneName": "백은의 성채 · 분수 광장",
      "targetMob": {
        "key": "goblin_warchief",
        "name": "고블린 대족장",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_079",
      "text": "시장 상점가에서 다크엘프 전사가 푸른빛이 일렁이는 검을 들고 상인들을 쫓고 있대. 푸른빛 검을 빼앗으면 상점가가 조용해진다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 30,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_market",
      "zoneName": "백은의 성채 · 시장 상점가",
      "targetZone": "cit_market",
      "targetZoneName": "백은의 성채 · 시장 상점가",
      "targetMob": {
        "key": "dark_elf_warrior",
        "name": "다크엘프 전사",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_080",
      "text": "시장 상점가 창고 깊숙한 곳에 버그베어가 붉은빛이 이글거리는 도끼를 지키고 있대. 붉은빛 도끼라니, 가만히 있을 수 없지.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 30,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_market",
      "zoneName": "백은의 성채 · 시장 상점가",
      "targetZone": "cit_market",
      "targetZoneName": "백은의 성채 · 시장 상점가",
      "targetMob": {
        "key": "bugbear",
        "name": "버그베어",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "붉은빛",
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_081",
      "text": "시장 상점가에서 다크엘프 궁수가 상인 가족을 노리고 있대. 화살 한 대를 맞고 아직 상점 안에 갇혀 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 30,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_market",
      "zoneName": "백은의 성채 · 시장 상점가",
      "targetZone": "cit_market",
      "targetZoneName": "백은의 성채 · 시장 상점가",
      "targetMob": {
        "key": "dark_elf_archer",
        "name": "다크엘프 궁수",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_082",
      "text": "시장 상점가에 라이칸 무리가 들어와 남은 식량을 다 먹어 치우고 있대. 주민들이 굶고 있어. 우리가 나서야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 30,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_market",
      "zoneName": "백은의 성채 · 시장 상점가",
      "targetZone": "cit_market",
      "targetZoneName": "백은의 성채 · 시장 상점가",
      "targetMob": {
        "key": "lycan",
        "name": "라이칸",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_083",
      "text": "북동 관문 돌다리를 다크엘프 수호자가 붉은빛이 번쩍이는 방패로 막고 있대. 붉은빛 방패를 깨면 대성문 길이 열린다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 32,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_bridge",
      "zoneName": "백은의 성채 · 북동 관문 돌다리",
      "targetZone": "cit_bridge",
      "targetZoneName": "백은의 성채 · 북동 관문 돌다리",
      "targetMob": {
        "key": "dark_elf_guardian",
        "name": "다크엘프 수호자",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "붉은빛",
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_084",
      "text": "돌다리 위에서 오우거에게 아들을 잃은 목수가 있대. 동료들이 다리에 촛불을 켜 두었어. 원한을 갚아 주자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 32,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_bridge",
      "zoneName": "백은의 성채 · 북동 관문 돌다리",
      "targetZone": "cit_bridge",
      "targetZoneName": "백은의 성채 · 북동 관문 돌다리",
      "targetMob": {
        "key": "ogre",
        "name": "오우거",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_085",
      "text": "백은의 성채 대성문 뒤에 킹 버그베어가 보랏빛이 피어오르는 왕관을 쓰고 앉아 있대. 보랏빛 왕관을 빼앗으면 성채가 조용해진다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 35,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_bossroad",
      "zoneName": "백은의 성채 · 대성문",
      "targetZone": "cit_bossroad",
      "targetZoneName": "백은의 성채 · 대성문",
      "targetMob": {
        "key": "king_bugbear",
        "name": "킹 버그베어",
        "planned": false
      },
      "originTown": "silver_citadel",
      "glow": {
        "color": "보랏빛",
        "grade": "legend",
        "hex": "#c07cff"
      },
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_086",
      "text": "성채 대성문 앞에 다크엘프 마법사들이 줄지어 서 있대. 지나가는 자에게 주문을 퍼붓는다더군. 성채의 마지막 문을 열려면 그들을 뚫어야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 35,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_bossroad",
      "zoneName": "백은의 성채 · 대성문",
      "targetZone": "cit_bossroad",
      "targetZoneName": "백은의 성채 · 대성문",
      "targetMob": {
        "key": "dark_elf_mage",
        "name": "다크엘프 마법사",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_087",
      "text": "잔월의 심판관 모르가나가 성채 안쪽에서 달빛을 삼키고 있대. 그 여인이 지나간 자리엔 보랏빛 꽃이 핀다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 35,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "cit_bossroad",
      "zoneName": "백은의 성채 · 대성문",
      "targetZone": "cit_bossroad",
      "targetZoneName": "백은의 성채 · 대성문",
      "targetMob": {
        "key": "morgana_boss",
        "name": "잔월의 심판관 모르가나",
        "planned": false
      },
      "originTown": "silver_citadel",
      "originNpcIds": [
        "sc_potion",
        "sc_skillbook",
        "sc_weapon",
        "sc_broker"
      ]
    },
    {
      "id": "rumor_088",
      "text": "소문 들었어? 요정의 안개숲 입구에서 안개 요정이 밤마다 푸른 불빛을 들고 춤을 춘대. 안개 속에 옛 신목이 숨겨져 있다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "rumor",
      "minLv": 32,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_gate",
      "zoneName": "요정의 안개숲 · 입구",
      "targetZone": "elf_gate",
      "targetZoneName": "요정의 안개숲 · 입구",
      "targetMob": {
        "key": "mist_fae",
        "name": "안개 요정",
        "planned": true
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_089",
      "text": "안개숲 입구 수정 정령이 초록빛이 은은하게 빛나는 수정을 품고 있대. 초록빛이 번지는 수정을 얻으면 좋겠는데.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 32,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_gate",
      "zoneName": "요정의 안개숲 · 입구",
      "targetZone": "elf_gate",
      "targetZoneName": "요정의 안개숲 · 입구",
      "targetMob": {
        "key": "crystal_sprite",
        "name": "수정 정령",
        "planned": true
      },
      "originTown": "elf_outpost",
      "glow": {
        "color": "초록빛",
        "grade": "uncommon",
        "hex": "#5fe08a"
      },
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_090",
      "text": "안개숲 벚꽃길에서 안개 요정이 푸른빛이 흐르는 활을 들고 꽃잎 사이를 날아다닌대. 푸른빛이 번지는 활이라니, 눈이 부시겠어.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 34,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_petal",
      "zoneName": "요정의 안개숲 · 벚꽃길",
      "targetZone": "elf_petal",
      "targetZoneName": "요정의 안개숲 · 벚꽃길",
      "targetMob": {
        "key": "mist_fae",
        "name": "안개 요정",
        "planned": true
      },
      "originTown": "elf_outpost",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_091",
      "text": "벚꽃길을 걷던 연인이 가시 덩굴 골렘에게 길을 막혀 헤어졌대. 아직도 한 사람은 숲에서 나오지 못했다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 34,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_petal",
      "zoneName": "요정의 안개숲 · 벚꽃길",
      "targetZone": "elf_petal",
      "targetZoneName": "요정의 안개숲 · 벚꽃길",
      "targetMob": {
        "key": "briar_golem",
        "name": "가시 덩굴 골렘",
        "planned": true
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_092",
      "text": "고대 정령석 제단의 수정 정령이 푸른빛이 피어오르는 수정창을 지키고 있대. 푸른빛은 아주 오래된 힘이라더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 38,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_shrine",
      "zoneName": "요정의 안개숲 · 고대 정령석 제단",
      "targetZone": "elf_shrine",
      "targetZoneName": "요정의 안개숲 · 고대 정령석 제단",
      "targetMob": {
        "key": "crystal_sprite",
        "name": "수정 정령",
        "planned": true
      },
      "originTown": "elf_outpost",
      "glow": {
        "color": "푸른빛",
        "grade": "rare",
        "hex": "#4aa2ff"
      },
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_093",
      "text": "요즘 밤마다 안개숲 정령석에서 보랏빛과 푸른빛이 번갈아 번쩍인대. 정령들이 무언가를 경고하는 건지도 몰라.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 38,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_shrine",
      "zoneName": "요정의 안개숲 · 고대 정령석 제단",
      "targetZone": "elf_shrine",
      "targetZoneName": "요정의 안개숲 · 고대 정령석 제단",
      "targetMob": {
        "key": "crystal_sprite",
        "name": "수정 정령",
        "planned": true
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_094",
      "text": "안개숲 깊은 곳의 가시 덩굴 골렘이 숲길을 다 막아 버렸대. 안개숲 초소 사람들이 고립됐어. 우리가 길을 뚫어야 해.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 40,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_deep",
      "zoneName": "요정의 안개숲 · 깊은 숲",
      "targetZone": "elf_deep",
      "targetZoneName": "요정의 안개숲 · 깊은 숲",
      "targetMob": {
        "key": "briar_golem",
        "name": "가시 덩굴 골렘",
        "planned": true
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_095",
      "text": "깊은 숲의 가시 덩굴 골렘 몸속에 붉은빛이 이글거리는 검날이 박혀 있대. 붉은빛이 번지는 검을 뽑으면 골렘이 쓰러진다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 40,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_deep",
      "zoneName": "요정의 안개숲 · 깊은 숲",
      "targetZone": "elf_deep",
      "targetZoneName": "요정의 안개숲 · 깊은 숲",
      "targetMob": {
        "key": "briar_golem",
        "name": "가시 덩굴 골렘",
        "planned": true
      },
      "originTown": "elf_outpost",
      "glow": {
        "color": "붉은빛",
        "grade": "epic",
        "hex": "#ff4d57"
      },
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_096",
      "text": "숲의 수호자가 안개에 홀려 이성을 잃었대. 수호자를 편히 잠들게 하는 것도 우리가 할 일이야.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "duty",
      "minLv": 42,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_boss",
      "zoneName": "요정의 안개숲 · 신목 제단",
      "targetZone": "elf_boss",
      "targetZoneName": "요정의 안개숲 · 신목 제단",
      "targetMob": {
        "key": "grove_warden_boss",
        "name": "숲의 수호자",
        "planned": true
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_097",
      "text": "숲의 수호자 가슴 한가운데에 황금빛이 찬란하게 피어오르는 씨앗이 박혀 있대. 황금빛 씨앗을 되찾으면 안개가 걷힌다더군.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "relic_glow",
      "minLv": 42,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_boss",
      "zoneName": "요정의 안개숲 · 신목 제단",
      "targetZone": "elf_boss",
      "targetZoneName": "요정의 안개숲 · 신목 제단",
      "targetMob": {
        "key": "grove_warden_boss",
        "name": "숲의 수호자",
        "planned": true
      },
      "originTown": "elf_outpost",
      "glow": {
        "color": "황금빛",
        "grade": "hidden",
        "hex": "#ffd25a"
      },
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_098",
      "text": "안개숲에서 길을 잃고 숨진 모험가들의 이름이 신목에 새겨져 있대. 수호자를 깨워 그 이름들을 읽어 주자.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "vengeance",
      "minLv": 42,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_boss",
      "zoneName": "요정의 안개숲 · 신목 제단",
      "targetZone": "elf_boss",
      "targetZoneName": "요정의 안개숲 · 신목 제단",
      "targetMob": {
        "key": "grove_warden_boss",
        "name": "숲의 수호자",
        "planned": true
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_099",
      "text": "안개숲 너머 검은 계곡에 데스나이트란 놈이 그렇게 사람을 많이 죽였대. 우리가 나서야 해. 더 이상 죽으면 안 돼.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "tragedy",
      "minLv": 40,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_deep",
      "zoneName": "요정의 안개숲 · 깊은 숲",
      "targetZone": "elf_deep",
      "targetZoneName": "요정의 안개숲 · 깊은 숲",
      "targetMob": {
        "key": "death_knight",
        "name": "데스나이트",
        "planned": false
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    },
    {
      "id": "rumor_100",
      "text": "안개 걷힌 숲 가장자리에서 발록의 불길이 보인다는 말이 있어. 아직은 아무도 살아 돌아온 자가 없대.",
      "speaker": "hero",
      "trigger": "level_rumor",
      "tone": "mystery",
      "minLv": 40,
      "maxLv": 50,
      "band": "28-45+",
      "zone": "elf_deep",
      "zoneName": "요정의 안개숲 · 깊은 숲",
      "targetZone": "elf_deep",
      "targetZoneName": "요정의 안개숲 · 깊은 숲",
      "targetMob": {
        "key": "balrog",
        "name": "발록",
        "planned": false
      },
      "originTown": "elf_outpost",
      "originNpcIds": [
        "ef_potion",
        "ef_skillbook",
        "ef_weapon"
      ]
    }
  ]
};

  /*__PACK_JSON_END__*/
  global.JIU_DIALOGUE_V1 = JIU_DIALOGUE_V1;
  if (typeof module !== 'undefined' && module.exports) module.exports = JIU_DIALOGUE_V1;
})(typeof window !== 'undefined' ? window : globalThis);
