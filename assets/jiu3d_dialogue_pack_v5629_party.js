/* ============================================================================
   《JIU ONLINE》 3D · 파티원 대사팩 300줄+ (0 크레딧)
   party_dialogue_pack_300.js · window.JIU3D_PARTY_DIALOGUE_PACK · 2026-12-31
   ────────────────────────────────────────────────────────────────────────────
   · 상황 6종: ① battle_cheer(응원·호응) ② ally_worry(피격·위기 걱정) ③ boss_alert(보스·정예 경보)
     ④ loot_cheer(전리품 축하) ⑤ morgas_fear(모르가스 합류 공포 반응)
     ⑥ hideout_chat(아지트·훈련장 수다 — 일상 50% : 소문·홍보 50% · #71035)
   · 성향별 리더 반응 6종 (#72402): react_flatter(아부·충성) · react_praise(칭찬·감탄)
     · react_scold(지적·잔소리) · react_joke(장난·농담) · react_timid(소심·걱정) · react_analysis(냉정·분석)
   · 신규 서포트 성향: tactics_military(군사 military_advisor 🟠 전설 · 전술 조언/분석)
     · tactics_staff(참모 staff_advisor 희귀 · 공손한 실무 전술 조언 + 든든한 매니저/비서 톤)
   · 모든 trait = index.html TRAITS 150종 키 1:1 · persona = SPEECH_LINES 키 1:1 (traitPersona 규칙)
   · 연속 중복 방지 헬퍼 pickNoRepeat(pool, lastLine) 포함 · 말풍선 가독성 18~26자 · 중복 0 · 메타 용어 0
   · 기존 index.html · work/jiu-3d-test-ghpages/ 쓰기 0 (독립 데이터 모듈 · 읽기 전용 대조)
   · 빌드: build_packs.py · 검증: validate_packs.py
   ============================================================================ */
(function (global) {
  'use strict';
  /*__PARTY_JSON_START__*/
  var JIU3D_PARTY_DIALOGUE_PACK = {
  "meta": {
    "id": "jiu3d_party_dialogue_pack_300",
    "version": "1.0.0",
    "title": "《JIU ONLINE》 3D 파티원 대사팩 300줄+ — 상황 6종 · 성향별 리더 반응 6종 · 군사/참모",
    "date": "2026-12-31",
    "credit": 0,
    "emoji": 0,
    "wallRule": "no_meta_terms",
    "totalLines": 392,
    "categories": {
      "battle_cheer": 36,
      "ally_worry": 32,
      "boss_alert": 32,
      "loot_cheer": 28,
      "morgas_fear": 28,
      "hideout_chat": 60,
      "react_flatter": 20,
      "react_praise": 20,
      "react_scold": 20,
      "react_joke": 20,
      "react_timid": 20,
      "react_analysis": 20,
      "tactics_military": 28,
      "tactics_staff": 28
    },
    "hideoutSplit": {
      "daily": 30,
      "promo": 30,
      "dailyPct": 50,
      "promoPct": 50,
      "rule": "아지트·훈련장 수다 = 일상 50% : 아지트·훈련장 소문/홍보 50% (#71035)"
    },
    "reactionCategories": [
      "react_flatter",
      "react_praise",
      "react_scold",
      "react_joke",
      "react_timid",
      "react_analysis"
    ],
    "supportTraits": {
      "military_advisor": {
        "name": "군사",
        "grade": "legend",
        "idStatus": "확정 — #72414·#72420 (🟠 전설 · 軍師)"
      },
      "staff_advisor": {
        "name": "참모",
        "grade": "rare",
        "idStatus": "제안 키 — #72450 희귀 · 참모 (v5.6.29 TRAITS 등록 시 실제 id로 1줄 별칭)"
      }
    },
    "charLen": {
      "min": 18,
      "max": 26,
      "mean": 22.41,
      "rule": "18~26자 (공백·문장부호 포함)"
    },
    "duplicates": 0,
    "forbiddenHits": 0,
    "traitKeyRule": "모든 trait = index.html TRAITS 150종 키 1:1 (military_advisor 제외 — #72414/#72420 확정 신규 전설)",
    "indexRefs": {
      "speechLines": "index.html L14855~L14858 SPEECH_LINES — persona 키 1:1",
      "traitPersonaRule": "index.html L19623 traitPersona(c) 1:1 — party 각 줄의 persona 필드가 규칙과 일치",
      "fearTrigger": "모르가스 합류 공포 반응 — #72390 (예: \"으악! 해골이다!\", \"모, 몬스터다!\")",
      "military": "군사 military_advisor 🟠 전설 — #72414 · #72420 · #72467",
      "staff": "참모 staff_advisor (제안 키) 희귀 — #72450 · #72467 · #72479 (매니저/비서 톤)",
      "hideout": "#71035 \"홍보반 일상반 정도\" — 일상 30 : 소문/홍보 30"
    }
  },
  "categoriesOrder": [
    "battle_cheer",
    "ally_worry",
    "boss_alert",
    "loot_cheer",
    "morgas_fear",
    "hideout_chat",
    "react_flatter",
    "react_praise",
    "react_scold",
    "react_joke",
    "react_timid",
    "react_analysis",
    "tactics_military",
    "tactics_staff"
  ],
  "categoryMeta": {
    "battle_cheer": {
      "key": "battle_cheer",
      "name": "전투 중 리더 응원·호응",
      "trigger": "battle",
      "count": 36
    },
    "ally_worry": {
      "key": "ally_worry",
      "name": "아군 피격·위기 걱정",
      "trigger": "ally_hurt",
      "count": 32
    },
    "boss_alert": {
      "key": "boss_alert",
      "name": "보스·정예 경보",
      "trigger": "boss_sighting",
      "count": 32
    },
    "loot_cheer": {
      "key": "loot_cheer",
      "name": "전리품 축하",
      "trigger": "loot_drop",
      "count": 28
    },
    "morgas_fear": {
      "key": "morgas_fear",
      "name": "모르가스 합류 공포 반응",
      "trigger": "morgas_party_join",
      "count": 28
    },
    "hideout_chat": {
      "key": "hideout_chat",
      "name": "아지트·훈련장 수다",
      "trigger": "hideout_idle",
      "count": 60,
      "daily": 30,
      "promo": 30
    },
    "react_flatter": {
      "key": "react_flatter",
      "name": "리더 반응 — 아부·충성",
      "trigger": "leader_feat",
      "count": 20
    },
    "react_praise": {
      "key": "react_praise",
      "name": "리더 반응 — 칭찬·감탄",
      "trigger": "leader_feat",
      "count": 20
    },
    "react_scold": {
      "key": "react_scold",
      "name": "리더 반응 — 지적·잔소리",
      "trigger": "leader_mistake",
      "count": 20
    },
    "react_joke": {
      "key": "react_joke",
      "name": "리더 반응 — 장난·농담",
      "trigger": "leader_idle",
      "count": 20
    },
    "react_timid": {
      "key": "react_timid",
      "name": "리더 반응 — 소심·걱정",
      "trigger": "leader_danger",
      "count": 20
    },
    "react_analysis": {
      "key": "react_analysis",
      "name": "리더 반응 — 냉정·분석",
      "trigger": "leader_feat",
      "count": 20
    },
    "tactics_military": {
      "key": "tactics_military",
      "name": "군사(전설) 전술 조언·분석",
      "trigger": "battle_advice",
      "count": 28,
      "trait": "military_advisor"
    },
    "tactics_staff": {
      "key": "tactics_staff",
      "name": "참모(희귀) 전술 조언 + 매니저 톤",
      "trigger": "battle_advice",
      "count": 28,
      "trait": "staff_advisor"
    }
  },
  "battle_cheer": [
    {
      "id": "cheer_01",
      "trait": "passion",
      "traitName": "열혈",
      "grade": "rare",
      "persona": "aggressive",
      "text": "역시 리더님! 오늘 칼끝이 남다르세요!"
    },
    {
      "id": "cheer_02",
      "trait": "heroic",
      "traitName": "영웅호걸",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님, 방금 그 일격 진짜 멋있었어요!"
    },
    {
      "id": "cheer_03",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님 뒤는 제가 받칩니다. 마음껏 베세요!"
    },
    {
      "id": "cheer_04",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "와아, 리더님! 그거 진짜 멋져요!"
    },
    {
      "id": "cheer_05",
      "trait": "competitive",
      "traitName": "승부욕",
      "grade": "rare",
      "persona": "aggressive",
      "text": "리더님, 저도 뒤지지 않을게요! 가자!"
    },
    {
      "id": "cheer_06",
      "trait": "brave",
      "traitName": "대담함",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님이 앞에 계시니 두렵지가 않네요!"
    },
    {
      "id": "cheer_07",
      "trait": "thrillseeker",
      "traitName": "자극 추구",
      "grade": "rare",
      "persona": "aggressive",
      "text": "이 박자! 리더님, 한 번 더 가시죠!"
    },
    {
      "id": "cheer_08",
      "trait": "vanguard",
      "traitName": "선봉장",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님이 길을 여세요. 제가 옆에 붙죠!"
    },
    {
      "id": "cheer_09",
      "trait": "guardianheart",
      "traitName": "수호 본능",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님 등은 제게 맡기세요. 앞만 보시죠!"
    },
    {
      "id": "cheer_10",
      "trait": "justicar",
      "traitName": "정의사도",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님의 검이 옳습니다. 박수 보내 드려요!"
    },
    {
      "id": "cheer_11",
      "trait": "benevolent",
      "traitName": "자애로움",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 무리하지 마시고 숨도 고르세요!"
    },
    {
      "id": "cheer_12",
      "trait": "devout",
      "traitName": "광신",
      "grade": "legend",
      "persona": "free",
      "text": "리더님 계시면 천 명도 물러서지 않습니다!"
    },
    {
      "id": "cheer_13",
      "trait": "oathblade",
      "traitName": "맹세의 검",
      "grade": "rare",
      "persona": "guardian",
      "text": "맹세대로 리더님 곁을 지키겠습니다. 가시죠!"
    },
    {
      "id": "cheer_14",
      "trait": "chivalrous",
      "traitName": "의협심",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님의 그 자세, 진짜 기사 같으세요!"
    },
    {
      "id": "cheer_15",
      "trait": "charger",
      "traitName": "돌격대장",
      "grade": "uncommon",
      "persona": "aggressive",
      "text": "돌격입니다! 리더님 따라 저도 달립니다!"
    },
    {
      "id": "cheer_16",
      "trait": "combatinstinct",
      "traitName": "전투 본능",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님, 지금입니다! 이 틈을 놓치지 마세요!"
    },
    {
      "id": "cheer_17",
      "trait": "killurge",
      "traitName": "살인욕구",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님, 저 녀석은 제게 맡겨 주세요!"
    },
    {
      "id": "cheer_18",
      "trait": "vengeful",
      "traitName": "복수심",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님, 그 녀석 제가 꼭 끝내겠습니다!"
    },
    {
      "id": "cheer_19",
      "trait": "prodigy",
      "traitName": "천재",
      "grade": "epic",
      "persona": "guardian",
      "text": "방금 흐름, 완벽했습니다! 계속 그대로요!"
    },
    {
      "id": "cheer_20",
      "trait": "witty",
      "traitName": "재치꾼",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 오늘 폼 미쳤어요! 어록 남기겠어요!"
    },
    {
      "id": "cheer_21",
      "trait": "playful",
      "traitName": "장난꾸러기",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님 멋있어요! 나중에 한 번 배워 주세요!"
    },
    {
      "id": "cheer_22",
      "trait": "curious",
      "traitName": "호기심",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 방금 그 동작 어떻게 하신 거예요?"
    },
    {
      "id": "cheer_23",
      "trait": "keeneye",
      "traitName": "눈썰미",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 방금 빈틈을 정확히 찌르셨어요!"
    },
    {
      "id": "cheer_24",
      "trait": "reliable",
      "traitName": "든든함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님이 계시면 든든합니다. 계속 가시죠!"
    },
    {
      "id": "cheer_25",
      "trait": "ironwill",
      "traitName": "강철 멘탈",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님, 한 번 더 밀어붙입니다!"
    },
    {
      "id": "cheer_26",
      "trait": "unbroken",
      "traitName": "불굴의 의지",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 아직 안 꺾였습니다. 저도 갑니다!"
    },
    {
      "id": "cheer_27",
      "trait": "bloodplay",
      "traitName": "피의 유희",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님, 피가 도는 게 보입니다! 좋아요!"
    },
    {
      "id": "cheer_28",
      "trait": "destroyer",
      "traitName": "파멸자",
      "grade": "legend",
      "persona": "aggressive",
      "text": "리더님, 그 힘으로 밀어 붙이세요!"
    },
    {
      "id": "cheer_29",
      "trait": "berserkerblood",
      "traitName": "광전사의 피",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님, 그 기세 저도 끓어오릅니다!"
    },
    {
      "id": "cheer_30",
      "trait": "awakened",
      "traitName": "각성자",
      "grade": "hidden",
      "persona": "free",
      "text": "리더님, 눈이 번쩍 뜨이네요! 저도 각성합니다!"
    },
    {
      "id": "cheer_31",
      "trait": "fatelord",
      "traitName": "운명의 주인",
      "grade": "hidden",
      "persona": "free",
      "text": "리더님, 오늘 운이 리더님 편이에요!"
    },
    {
      "id": "cheer_32",
      "trait": "transcendent",
      "traitName": "초월자",
      "grade": "hidden",
      "persona": "free",
      "text": "리더님의 칼은 다른 차원이네요. 감탄했습니다!"
    },
    {
      "id": "cheer_33",
      "trait": "shadowsovereign",
      "traitName": "그림자 군주",
      "grade": "legend",
      "persona": "aggressive",
      "text": "리더님, 그림자처럼 따라붙겠습니다!"
    },
    {
      "id": "cheer_34",
      "trait": "warlord",
      "traitName": "패왕의 기질",
      "grade": "legend",
      "persona": "aggressive",
      "text": "리더님, 그 위엄에 제가 눌렸습니다!"
    },
    {
      "id": "cheer_35",
      "trait": "sageking",
      "traitName": "성군",
      "grade": "legend",
      "persona": "guardian",
      "text": "리더님, 그 다스림을 옆에서 보고 싶습니다!"
    },
    {
      "id": "cheer_36",
      "trait": "ironbastion",
      "traitName": "철벽의 방패",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 제 방패가 옆에 있습니다!"
    }
  ],
  "ally_worry": [
    {
      "id": "worry_01",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 피가 너무 줄었어요! 물약 드세요!"
    },
    {
      "id": "worry_02",
      "trait": "benevolent",
      "traitName": "자애로움",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 상처가 깊어요. 제가 감싸 드릴게요!"
    },
    {
      "id": "worry_03",
      "trait": "worrier",
      "traitName": "걱정쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "리더님, 손이 떨리고 있어요… 괜찮으세요?"
    },
    {
      "id": "worry_04",
      "trait": "softhearted",
      "traitName": "마음이 여림",
      "grade": "common",
      "persona": "coward",
      "text": "리더님, 아프신 거 보니까 제가 다 아파요…"
    },
    {
      "id": "worry_05",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "히익, 피예요…! 리더님, 치료부터 해요!"
    },
    {
      "id": "worry_06",
      "trait": "timid",
      "traitName": "소심함",
      "grade": "common",
      "persona": "coward",
      "text": "리더님, 얼굴이 창백해요… 잠깐 쉬어요…"
    },
    {
      "id": "worry_07",
      "trait": "crybaby",
      "traitName": "울보",
      "grade": "common",
      "persona": "coward",
      "text": "리더님, 다치셨잖아요… 저는 어떡해요…"
    },
    {
      "id": "worry_08",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 지금은 물러서는 게 좋겠습니다."
    },
    {
      "id": "worry_09",
      "trait": "guardianheart",
      "traitName": "수호 본능",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님, 제가 대신 맞을게요. 뒤로 가세요!"
    },
    {
      "id": "worry_10",
      "trait": "ironbastion",
      "traitName": "철벽의 방패",
      "grade": "epic",
      "persona": "guardian",
      "text": "뒤로 물러나세요. 제 방패가 앞을 막습니다!"
    },
    {
      "id": "worry_11",
      "trait": "reliable",
      "traitName": "든든함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 버티세요. 제가 옆에서 받치고 있어요!"
    },
    {
      "id": "worry_12",
      "trait": "kindly",
      "traitName": "친절함",
      "grade": "common",
      "persona": "guardian",
      "text": "리더님, 여기 손수건이에요. 일단 눌러 주세요!"
    },
    {
      "id": "worry_13",
      "trait": "attentive",
      "traitName": "살뜰함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 발목을 다치셨죠? 다 보이는데요?"
    },
    {
      "id": "worry_14",
      "trait": "lifetender",
      "traitName": "생명의 손길",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 물러나세요. 제가 감아 드리겠습니다!"
    },
    {
      "id": "worry_15",
      "trait": "mendinghand",
      "traitName": "보살핌",
      "grade": "rare",
      "persona": "guardian",
      "text": "상처를 봐야 해요. 잠깐만 멈춰 주세요!"
    },
    {
      "id": "worry_16",
      "trait": "guardian",
      "traitName": "수호자",
      "grade": "legend",
      "persona": "guardian",
      "text": "여긴 제가 막겠습니다. 먼저 빠지세요!"
    },
    {
      "id": "worry_17",
      "trait": "justicar",
      "traitName": "정의사도",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 몸부터 추스르세요. 싸움은 둘째입니다!"
    },
    {
      "id": "worry_18",
      "trait": "chivalrous",
      "traitName": "의협심",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 그런 얼굴로 계속 싸우시면 안 돼요!"
    },
    {
      "id": "worry_19",
      "trait": "brave",
      "traitName": "대담함",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님, 겁먹지 마세요. 제가 함께 맞습니다!"
    },
    {
      "id": "worry_20",
      "trait": "unbroken",
      "traitName": "불굴의 의지",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 아직 버틸 수 있어요. 제가 받칠게요!"
    },
    {
      "id": "worry_21",
      "trait": "devout",
      "traitName": "광신",
      "grade": "legend",
      "persona": "free",
      "text": "리더님, 아프시면 제가 다 받겠습니다!"
    },
    {
      "id": "worry_22",
      "trait": "sturdy",
      "traitName": "강골",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 제 어깨에 기대세요. 버텨 드릴게요!"
    },
    {
      "id": "worry_23",
      "trait": "cold",
      "traitName": "냉철함",
      "grade": "rare",
      "persona": "free",
      "text": "피 손실이 반을 넘었습니다. 물약 드세요."
    },
    {
      "id": "worry_24",
      "trait": "sharp",
      "traitName": "예리함",
      "grade": "rare",
      "persona": "free",
      "text": "리더님, 팔이 안 올라가시죠. 보입니다."
    },
    {
      "id": "worry_25",
      "trait": "tactician",
      "traitName": "야전 지휘관",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님, 지금 후퇴하면 되돌아올 수 있습니다."
    },
    {
      "id": "worry_26",
      "trait": "strategist",
      "traitName": "책략가",
      "grade": "rare",
      "persona": "free",
      "text": "리더님, 물러나 재정비하는 게 이득입니다."
    },
    {
      "id": "worry_27",
      "trait": "nostalgic",
      "traitName": "향수병",
      "grade": "common",
      "persona": "free",
      "text": "리더님… 옛날에도 그렇게 무리하셨잖아요."
    },
    {
      "id": "worry_28",
      "trait": "restless",
      "traitName": "안절부절",
      "grade": "common",
      "persona": "aggressive",
      "text": "리더님, 가만히 계실 수 없죠… 제가 붙을게요!"
    },
    {
      "id": "worry_29",
      "trait": "quickwitted",
      "traitName": "눈치 빠름",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 물약이 바닥이에요. 제 걸 드세요!"
    },
    {
      "id": "worry_30",
      "trait": "thrifty",
      "traitName": "알뜰살뜰",
      "grade": "uncommon",
      "persona": "free",
      "text": "물약을 아껴야 해요. 지금 바로 드시면 돼요."
    },
    {
      "id": "worry_31",
      "trait": "principled",
      "traitName": "원칙주의",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 규칙입니다. 부상자는 물러나요."
    },
    {
      "id": "worry_32",
      "trait": "possessive",
      "traitName": "애물단지",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님은 제가 지킵니다. 한 발도 못 지나가요!"
    }
  ],
  "boss_alert": [
    {
      "id": "alert_01",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "저, 저건… 해골 군주 모르가스잖아요!"
    },
    {
      "id": "alert_02",
      "trait": "brave",
      "traitName": "대담함",
      "grade": "epic",
      "persona": "aggressive",
      "text": "모르가스다! 대형부터 흩어져라, 어서!"
    },
    {
      "id": "alert_03",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "잔월의 심판관이에요. 달빛을 조심하세요!"
    },
    {
      "id": "alert_04",
      "trait": "tactician",
      "traitName": "야전 지휘관",
      "grade": "rare",
      "persona": "guardian",
      "text": "저 자세는 우두머리급입니다. 대열을 갖춰요!"
    },
    {
      "id": "alert_05",
      "trait": "keeneye",
      "traitName": "눈썰미",
      "grade": "uncommon",
      "persona": "free",
      "text": "오우거입니다! 팔뚝 굵기 좀 보세요!"
    },
    {
      "id": "alert_06",
      "trait": "passion",
      "traitName": "열혈",
      "grade": "rare",
      "persona": "aggressive",
      "text": "킹 버그베어가 왔다! 밀지 말고 돌아라!"
    },
    {
      "id": "alert_07",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "저, 저 등대지기 눈이 빨개요… 무서워요!"
    },
    {
      "id": "alert_08",
      "trait": "heroic",
      "traitName": "영웅호걸",
      "grade": "epic",
      "persona": "aggressive",
      "text": "데스나이트가 앞을 막는다! 제가 먼저 갑니다!"
    },
    {
      "id": "alert_09",
      "trait": "worrier",
      "traitName": "걱정쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "리더님, 저주받은 기사가 버티고 있어요…!"
    },
    {
      "id": "alert_10",
      "trait": "cold",
      "traitName": "냉철함",
      "grade": "rare",
      "persona": "free",
      "text": "발록입니다. 불길 사거리 밖으로 벗어나세요."
    },
    {
      "id": "alert_11",
      "trait": "sharp",
      "traitName": "예리함",
      "grade": "rare",
      "persona": "free",
      "text": "라이칸이 풀숲에 숨어 있어요. 느낌이 온다!"
    },
    {
      "id": "alert_12",
      "trait": "hotblooded",
      "traitName": "다혈질",
      "grade": "epic",
      "persona": "aggressive",
      "text": "저놈들이 정예다! 먼저 대장부터 베자!"
    },
    {
      "id": "alert_13",
      "trait": "justicar",
      "traitName": "정의사도",
      "grade": "epic",
      "persona": "guardian",
      "text": "무덤 수호자가 내려옵니다. 자리를 잡으세요."
    },
    {
      "id": "alert_14",
      "trait": "strategist",
      "traitName": "책략가",
      "grade": "rare",
      "persona": "free",
      "text": "보물지기 뒤에 우두머리가 있어요. 차례대로요."
    },
    {
      "id": "alert_15",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 모르가나의 달이 뜹니다. 조심하세요!"
    },
    {
      "id": "alert_16",
      "trait": "curious",
      "traitName": "호기심",
      "grade": "uncommon",
      "persona": "free",
      "text": "저 거미, 몸집이 심연의 어미거미 아니에요?"
    },
    {
      "id": "alert_17",
      "trait": "restless",
      "traitName": "안절부절",
      "grade": "common",
      "persona": "aggressive",
      "text": "저 큰 놈들! 어디서부터 손대야 하죠?"
    },
    {
      "id": "alert_18",
      "trait": "composed",
      "traitName": "침착함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "정예입니다. 한 명씩 끊어야 해요."
    },
    {
      "id": "alert_19",
      "trait": "vanguard",
      "traitName": "선봉장",
      "grade": "epic",
      "persona": "aggressive",
      "text": "우두머리급 셋! 제가 첫 번째를 막겠습니다!"
    },
    {
      "id": "alert_20",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "고블린 대족장이에요. 도끼 각도 봐요!"
    },
    {
      "id": "alert_21",
      "trait": "brave",
      "traitName": "대담함",
      "grade": "epic",
      "persona": "aggressive",
      "text": "해골 창병 대열이다! 창끝을 넘지 마세요!"
    },
    {
      "id": "alert_22",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "으악! 저, 저거 뼈가 조립되고 있어요…!"
    },
    {
      "id": "alert_23",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "오! 정예 셋이 한꺼번에 나왔어요!"
    },
    {
      "id": "alert_24",
      "trait": "practical",
      "traitName": "실용주의",
      "grade": "common",
      "persona": "free",
      "text": "정예는 지원부터 끊습니다. 뒤로 가세요!"
    },
    {
      "id": "alert_25",
      "trait": "studious",
      "traitName": "학구파",
      "grade": "rare",
      "persona": "free",
      "text": "숲의 수호자는 껍질이 단단합니다. 속을 노려요."
    },
    {
      "id": "alert_26",
      "trait": "vengeful",
      "traitName": "복수심",
      "grade": "epic",
      "persona": "aggressive",
      "text": "저 놈이 우리를 노렸어! 해골 군주도 물러서라!"
    },
    {
      "id": "alert_27",
      "trait": "ironwill",
      "traitName": "강철 멘탈",
      "grade": "rare",
      "persona": "guardian",
      "text": "어마어마한 기세다! 그래도 밀리지 않아요!"
    },
    {
      "id": "alert_28",
      "trait": "nimble",
      "traitName": "날렵함",
      "grade": "uncommon",
      "persona": "free",
      "text": "발록 불길이 보인다! 옆으로 흩어져요!"
    },
    {
      "id": "alert_29",
      "trait": "duelist",
      "traitName": "결투가",
      "grade": "rare",
      "persona": "free",
      "text": "저 기사와는 제가 1대1로 붙겠습니다!"
    },
    {
      "id": "alert_30",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "어미거미가 천장에 있어요. 위를 봐요!"
    },
    {
      "id": "alert_31",
      "trait": "innocent",
      "traitName": "천진난만",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "우와… 저 왕관 반짝여요… 무섭게 반짝여요…"
    },
    {
      "id": "alert_32",
      "trait": "devout",
      "traitName": "광신",
      "grade": "legend",
      "persona": "free",
      "text": "리더님 뒤로 모이세요! 정예가 셋입니다!"
    }
  ],
  "loot_cheer": [
    {
      "id": "loot_01",
      "trait": "greedy",
      "traitName": "욕심쟁이",
      "grade": "rare",
      "persona": "free",
      "text": "오! 빛나는 검이다! 이건 제가 갖죠!"
    },
    {
      "id": "loot_02",
      "trait": "treasurehunter",
      "traitName": "보물사냥꾼",
      "grade": "rare",
      "persona": "free",
      "text": "역시 제 감이 맞았어요. 보물이 터졌네요!"
    },
    {
      "id": "loot_03",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "와아! 또 나왔어요! 오늘 운 좋은데요!"
    },
    {
      "id": "loot_04",
      "trait": "curious",
      "traitName": "호기심",
      "grade": "uncommon",
      "persona": "free",
      "text": "이 돌, 빛깔이 어때요? 뭔가 달라요!"
    },
    {
      "id": "loot_05",
      "trait": "thrifty",
      "traitName": "알뜰살뜰",
      "grade": "uncommon",
      "persona": "free",
      "text": "아껴 두면 값이 더 오를 거예요!"
    },
    {
      "id": "loot_06",
      "trait": "pennywise",
      "traitName": "짠돌이",
      "grade": "common",
      "persona": "free",
      "text": "이건 비싸게 팔면 루멘이 꽤 되겠는데요!"
    },
    {
      "id": "loot_07",
      "trait": "collector",
      "traitName": "수집벽",
      "grade": "uncommon",
      "persona": "free",
      "text": "수집품이 또 하나 늘었네요. 좋아요!"
    },
    {
      "id": "loot_08",
      "trait": "romantic",
      "traitName": "낭만파",
      "grade": "common",
      "persona": "free",
      "text": "이 보석, 달빛을 담은 것 같네요!"
    },
    {
      "id": "loot_09",
      "trait": "innocent",
      "traitName": "천진난만",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "우와, 반짝반짝해요! 저 주워도 돼요?"
    },
    {
      "id": "loot_10",
      "trait": "playful",
      "traitName": "장난꾸러기",
      "grade": "uncommon",
      "persona": "free",
      "text": "전리품 등장! 누가 먼저 가질까요?"
    },
    {
      "id": "loot_11",
      "trait": "witty",
      "traitName": "재치꾼",
      "grade": "uncommon",
      "persona": "free",
      "text": "이건 길드에 가서 자랑해야겠는데요?"
    },
    {
      "id": "loot_12",
      "trait": "keeneye",
      "traitName": "눈썰미",
      "grade": "uncommon",
      "persona": "free",
      "text": "이 검, 칼자루에 문양이 있어요. 진품이네요."
    },
    {
      "id": "loot_13",
      "trait": "scavenger",
      "traitName": "약탈 본능",
      "grade": "rare",
      "persona": "free",
      "text": "어라, 좋아 보이는걸요! 제가 챙겼습니다!"
    },
    {
      "id": "loot_14",
      "trait": "fortunechosen",
      "traitName": "황금 손길",
      "grade": "epic",
      "persona": "free",
      "text": "오늘은 제 손이 황금빛으로 빛나네요!"
    },
    {
      "id": "loot_15",
      "trait": "mercenary",
      "traitName": "용병 근성",
      "grade": "uncommon",
      "persona": "free",
      "text": "이걸 팔면 루멘이 쏠쏠하겠는데요!"
    },
    {
      "id": "loot_16",
      "trait": "benevolent",
      "traitName": "자애로움",
      "grade": "epic",
      "persona": "guardian",
      "text": "필요한 분이 있으면 먼저 가져가세요!"
    },
    {
      "id": "loot_17",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 좋은 건 리더님께 먼저 드려야죠!"
    },
    {
      "id": "loot_18",
      "trait": "gambler",
      "traitName": "승부사",
      "grade": "rare",
      "persona": "free",
      "text": "이 운으로 한 번 더 노려 볼까요?"
    },
    {
      "id": "loot_19",
      "trait": "artisan",
      "traitName": "장인 정신",
      "grade": "uncommon",
      "persona": "free",
      "text": "이 재료, 좋은 물건을 만들 수 있겠어요."
    },
    {
      "id": "loot_20",
      "trait": "practical",
      "traitName": "실용주의",
      "grade": "common",
      "persona": "free",
      "text": "쓸 만한 거군요. 어디에 쓸지 정해요."
    },
    {
      "id": "loot_21",
      "trait": "hotblooded",
      "traitName": "다혈질",
      "grade": "epic",
      "persona": "aggressive",
      "text": "좋아! 이런 게 나와야 사는 맛이지!"
    },
    {
      "id": "loot_22",
      "trait": "attentive",
      "traitName": "살뜰함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "이거 누가 떨어뜨린 건가요? 주인 있어요?"
    },
    {
      "id": "loot_23",
      "trait": "diligent",
      "traitName": "성실함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "꾸준히 벌면 이렇게 쌓입니다. 좋네요!"
    },
    {
      "id": "loot_24",
      "trait": "possessive",
      "traitName": "애물단지",
      "grade": "uncommon",
      "persona": "free",
      "text": "이건 제 거예요! 누구도 못 가져가요!"
    },
    {
      "id": "loot_25",
      "trait": "schemer",
      "traitName": "모략가",
      "grade": "uncommon",
      "persona": "free",
      "text": "이건 적당히 숨겨 두어야겠는데요."
    },
    {
      "id": "loot_26",
      "trait": "composed",
      "traitName": "침착함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "진정하세요. 나눌 몫부터 정하죠."
    },
    {
      "id": "loot_27",
      "trait": "braggart",
      "traitName": "허세쟁이",
      "grade": "common",
      "persona": "aggressive",
      "text": "역시 제 발로 찾아낸 거예요! 봤죠?"
    },
    {
      "id": "loot_28",
      "trait": "resolute",
      "traitName": "우직함",
      "grade": "uncommon",
      "persona": "free",
      "text": "좋은 물건이다. 오늘 수고는 헛되지 않았어."
    }
  ],
  "morgas_fear": [
    {
      "id": "fear_01",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "으악! 해골이다! 리더님, 저거 봐요!"
    },
    {
      "id": "fear_02",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "모, 몬스터다! 어디서 들어온 거예요?"
    },
    {
      "id": "fear_03",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "안광이… 방금 저를 봤어요! 움직였어요!"
    },
    {
      "id": "fear_04",
      "trait": "timid",
      "traitName": "소심함",
      "grade": "common",
      "persona": "coward",
      "text": "저, 저 뼈가… 삐걱거리는데 이유가 뭐예요?"
    },
    {
      "id": "fear_05",
      "trait": "crybaby",
      "traitName": "울보",
      "grade": "common",
      "persona": "coward",
      "text": "히이잉… 무서워요… 촛불 좀 켜 주세요…"
    },
    {
      "id": "fear_06",
      "trait": "worrier",
      "traitName": "걱정쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "리더님, 저 안광은 꺼지지 않아요… 어떡해요?"
    },
    {
      "id": "fear_07",
      "trait": "softhearted",
      "traitName": "마음이 여림",
      "grade": "common",
      "persona": "coward",
      "text": "저… 아픈 곳은 없으세요…? 전 괜찮고요…"
    },
    {
      "id": "fear_08",
      "trait": "restless",
      "traitName": "안절부절",
      "grade": "common",
      "persona": "aggressive",
      "text": "숨을 안 쉬잖아요! 저거 진짜 살아 있어요?"
    },
    {
      "id": "fear_09",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "한 발 물러서세요… 안광이 따라오고 있어요."
    },
    {
      "id": "fear_10",
      "trait": "brave",
      "traitName": "대담함",
      "grade": "epic",
      "persona": "aggressive",
      "text": "흥, 해골이라서 어쩌라고요. 김칫국 마세요."
    },
    {
      "id": "fear_11",
      "trait": "tsundere",
      "traitName": "츤데레",
      "grade": "common",
      "persona": "guardian",
      "text": "뭐, 뼈뿐이라 별거 아니잖아요… 안 무서워요."
    },
    {
      "id": "fear_12",
      "trait": "curious",
      "traitName": "호기심",
      "grade": "uncommon",
      "persona": "free",
      "text": "안광이 어떻게 번쩍이는 거예요? 신기하다…"
    },
    {
      "id": "fear_13",
      "trait": "keeneye",
      "traitName": "눈썰미",
      "grade": "uncommon",
      "persona": "free",
      "text": "투구 속에 불이 보여요. 저게 눈이에요?"
    },
    {
      "id": "fear_14",
      "trait": "blunt",
      "traitName": "무뚝뚝함",
      "grade": "common",
      "persona": "free",
      "text": "솔직히 무섭습니다. 그래도 옆에는 서지요."
    },
    {
      "id": "fear_15",
      "trait": "chivalrous",
      "traitName": "의협심",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "부디 그 안광을 우리 쪽으로 돌리지 마세요."
    },
    {
      "id": "fear_16",
      "trait": "cynic",
      "traitName": "냉소가",
      "grade": "rare",
      "persona": "guardian",
      "text": "해골 군주라니… 농담이 지나치시네요."
    },
    {
      "id": "fear_17",
      "trait": "cold",
      "traitName": "냉철함",
      "grade": "rare",
      "persona": "free",
      "text": "뼈를 감출 필요는 없습니다. 거리는 둡시다."
    },
    {
      "id": "fear_18",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "안녕하세요…? 뼈가 반짝이시네요! 신기해요!"
    },
    {
      "id": "fear_19",
      "trait": "innocent",
      "traitName": "천진난만",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "저 도깨비불인 줄 알았어요! 해골이었구나!"
    },
    {
      "id": "fear_20",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님 결정이면 따르겠습니다. 다만… 가까이요."
    },
    {
      "id": "fear_21",
      "trait": "obsessive",
      "traitName": "집착증",
      "grade": "uncommon",
      "persona": "aggressive",
      "text": "저 안광이 자꾸 저를 따라옵니다…!"
    },
    {
      "id": "fear_22",
      "trait": "clumsy",
      "traitName": "덜렁이",
      "grade": "common",
      "persona": "free",
      "text": "으악, 촛불 떨어뜨렸어요… 죄송해요…"
    },
    {
      "id": "fear_23",
      "trait": "solomania",
      "traitName": "솔플매니아",
      "grade": "rare",
      "persona": "free",
      "text": "저는 거리 두고 다니겠습니다… 혼자요."
    },
    {
      "id": "fear_24",
      "trait": "warlord",
      "traitName": "패왕의 기질",
      "grade": "legend",
      "persona": "aggressive",
      "text": "해골 군주를 부하라니… 등에 태우지 맙시다."
    },
    {
      "id": "fear_25",
      "trait": "witty",
      "traitName": "재치꾼",
      "grade": "uncommon",
      "persona": "free",
      "text": "아침에 뵈면 더 무섭겠는데요? 낮에도요."
    },
    {
      "id": "fear_26",
      "trait": "gossip",
      "traitName": "소문꾼",
      "grade": "common",
      "persona": "free",
      "text": "이 소문 나면 동네가 난리 나겠어요!"
    },
    {
      "id": "fear_27",
      "trait": "hotblooded",
      "traitName": "다혈질",
      "grade": "epic",
      "persona": "aggressive",
      "text": "어… 저 안광 마음에 듭니다! 멋있어요!"
    },
    {
      "id": "fear_28",
      "trait": "fatalist",
      "traitName": "운명론",
      "grade": "uncommon",
      "persona": "free",
      "text": "피할 수 없는 건 피할 수 없는 거죠…"
    }
  ],
  "hideout_chat": [
    {
      "id": "hide_01",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "여기 벽난로 진짜 따뜻하네요! 행복해요!",
      "mode": "daily"
    },
    {
      "id": "hide_02",
      "trait": "lazy",
      "traitName": "게으름뱅이",
      "grade": "common",
      "persona": "free",
      "text": "이 소파… 한번 눕시다… 눕시다…",
      "mode": "daily"
    },
    {
      "id": "hide_03",
      "trait": "sleepyhead",
      "traitName": "잠꾸러기",
      "grade": "common",
      "persona": "coward",
      "text": "여기서 조금만 눈 붙이면 안 될까요…",
      "mode": "daily"
    },
    {
      "id": "hide_04",
      "trait": "glutton",
      "traitName": "먹보",
      "grade": "common",
      "persona": "free",
      "text": "저녁 뭐예요? 냄새가 벌써 좋은데요!",
      "mode": "daily"
    },
    {
      "id": "hide_05",
      "trait": "sweettooth",
      "traitName": "단것 마니아",
      "grade": "common",
      "persona": "free",
      "text": "디저트 남은 거 있나요? 하나만요!",
      "mode": "daily"
    },
    {
      "id": "hide_06",
      "trait": "earlybird",
      "traitName": "아침형",
      "grade": "common",
      "persona": "free",
      "text": "아침에 일어났더니 벌써 해가 반짝이네요!",
      "mode": "daily"
    },
    {
      "id": "hide_07",
      "trait": "nightowl",
      "traitName": "야행성",
      "grade": "common",
      "persona": "free",
      "text": "밤이 조용해졌네요. 이게 진짜 좋아요.",
      "mode": "daily"
    },
    {
      "id": "hide_08",
      "trait": "chatty",
      "traitName": "수다쟁이",
      "grade": "common",
      "persona": "free",
      "text": "오늘 있었던 일부터 얘기해요! 아무거나요.",
      "mode": "daily"
    },
    {
      "id": "hide_09",
      "trait": "silent",
      "traitName": "묵묵함",
      "grade": "common",
      "persona": "free",
      "text": "…이 차, 향이 좋네요. 한 잔 더 주세요.",
      "mode": "daily"
    },
    {
      "id": "hide_10",
      "trait": "romantic",
      "traitName": "낭만파",
      "grade": "common",
      "persona": "free",
      "text": "창밖 별이 유난히 많네요. 좋은 밤이에요.",
      "mode": "daily"
    },
    {
      "id": "hide_11",
      "trait": "nostalgic",
      "traitName": "향수병",
      "grade": "common",
      "persona": "free",
      "text": "이 의자 냄새, 고향 집 생각이 나네요.",
      "mode": "daily"
    },
    {
      "id": "hide_12",
      "trait": "neatfreak",
      "traitName": "깔끔쟁이",
      "grade": "common",
      "persona": "guardian",
      "text": "누가 신발을 반대로 놨어요? 정리할게요.",
      "mode": "daily"
    },
    {
      "id": "hide_13",
      "trait": "clumsy",
      "traitName": "덜렁이",
      "grade": "common",
      "persona": "free",
      "text": "아앗… 발이 걸려서 넘어질 뻔했어요…",
      "mode": "daily"
    },
    {
      "id": "hide_14",
      "trait": "worrier",
      "traitName": "걱정쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "밖에 비 오나요? 빨래 걱정되네요…",
      "mode": "daily"
    },
    {
      "id": "hide_15",
      "trait": "daydreamer",
      "traitName": "몽상가",
      "grade": "common",
      "persona": "free",
      "text": "저기 저 구름, 용처럼 생기지 않았어요?",
      "mode": "daily"
    },
    {
      "id": "hide_16",
      "trait": "playful",
      "traitName": "장난꾸러기",
      "grade": "uncommon",
      "persona": "free",
      "text": "숨바꼭질 어때요? 제가 찾아 드릴게요!",
      "mode": "daily"
    },
    {
      "id": "hide_17",
      "trait": "tsundere",
      "traitName": "츤데레",
      "grade": "common",
      "persona": "guardian",
      "text": "뭐, 따뜻한 건… 나쁘지 않네요.",
      "mode": "daily"
    },
    {
      "id": "hide_18",
      "trait": "stubborn",
      "traitName": "고집불통",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "저는 여기 자리가 마음에 듭니다. 안 바꿔요.",
      "mode": "daily"
    },
    {
      "id": "hide_19",
      "trait": "practical",
      "traitName": "실용주의",
      "grade": "common",
      "persona": "free",
      "text": "쓸 데 없는 건 버리고 필요한 것만 남겨요.",
      "mode": "daily"
    },
    {
      "id": "hide_20",
      "trait": "frugal",
      "traitName": "검소",
      "grade": "common",
      "persona": "free",
      "text": "불을 한 칸만 줄여도 이만큼 따뜻해요.",
      "mode": "daily"
    },
    {
      "id": "hide_21",
      "trait": "spendthrift",
      "traitName": "낭비벽",
      "grade": "common",
      "persona": "free",
      "text": "오늘 루멘 많이 썼는데… 기분은 좋아요!",
      "mode": "daily"
    },
    {
      "id": "hide_22",
      "trait": "greedy",
      "traitName": "욕심쟁이",
      "grade": "rare",
      "persona": "free",
      "text": "루멘 냄새가 나는데요? 어디 숨겨 두셨죠?",
      "mode": "daily"
    },
    {
      "id": "hide_23",
      "trait": "thrillseeker",
      "traitName": "자극 추구",
      "grade": "rare",
      "persona": "aggressive",
      "text": "내일은 어디로 갈까요? 가슴이 벌써 뛰어요.",
      "mode": "daily"
    },
    {
      "id": "hide_24",
      "trait": "diligent",
      "traitName": "성실함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "오늘 훈련은 끝났어요? 저는 더 할게요.",
      "mode": "daily"
    },
    {
      "id": "hide_25",
      "trait": "kindly",
      "traitName": "친절함",
      "grade": "common",
      "persona": "guardian",
      "text": "차 한 잔 드릴게요. 몸이 녹이죠.",
      "mode": "daily"
    },
    {
      "id": "hide_26",
      "trait": "mendinghand",
      "traitName": "보살핌",
      "grade": "rare",
      "persona": "guardian",
      "text": "손이 차가우시네요. 제가 감싸 드릴게요.",
      "mode": "daily"
    },
    {
      "id": "hide_27",
      "trait": "witty",
      "traitName": "재치꾼",
      "grade": "uncommon",
      "persona": "free",
      "text": "이 집에서 제일 좋은 건… 바로 저예요.",
      "mode": "daily"
    },
    {
      "id": "hide_28",
      "trait": "ascetic",
      "traitName": "무욕",
      "grade": "common",
      "persona": "free",
      "text": "이 정도면 충분합니다. 욕심은 없어요.",
      "mode": "daily"
    },
    {
      "id": "hide_29",
      "trait": "curious",
      "traitName": "호기심",
      "grade": "uncommon",
      "persona": "free",
      "text": "저 문 뒤에는 뭐가 있어요? 열어 봐도 돼요?",
      "mode": "daily"
    },
    {
      "id": "hide_30",
      "trait": "composed",
      "traitName": "침착함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "다들 차분하네요. 좋은 저녁이에요.",
      "mode": "daily"
    },
    {
      "id": "hide_31",
      "trait": "gossip",
      "traitName": "소문꾼",
      "grade": "common",
      "persona": "free",
      "text": "집이 넓어지면 훈련장이 생긴대요! 들어 봤어요?",
      "mode": "promo"
    },
    {
      "id": "hide_32",
      "trait": "daydreamer",
      "traitName": "몽상가",
      "grade": "common",
      "persona": "free",
      "text": "훈련장에 목인장이 있대요. 쳐 보고 싶어요!",
      "mode": "promo"
    },
    {
      "id": "hide_33",
      "trait": "competitive",
      "traitName": "승부욕",
      "grade": "rare",
      "persona": "aggressive",
      "text": "다음 집은 훈련장 있는 곳으로 갑시다. 저도요!",
      "mode": "promo"
    },
    {
      "id": "hide_34",
      "trait": "glutton",
      "traitName": "먹보",
      "grade": "common",
      "persona": "free",
      "text": "새 집에는 식당도 딸려 온대요! 꽤 넓다던데요.",
      "mode": "promo"
    },
    {
      "id": "hide_35",
      "trait": "curious",
      "traitName": "호기심",
      "grade": "uncommon",
      "persona": "free",
      "text": "성채 쪽에 빈 석조 저택이 있대요. 진짜래요?",
      "mode": "promo"
    },
    {
      "id": "hide_36",
      "trait": "greedy",
      "traitName": "욕심쟁이",
      "grade": "rare",
      "persona": "free",
      "text": "2층짜리 아지트는 아덴이 어마어마하대요.",
      "mode": "promo"
    },
    {
      "id": "hide_37",
      "trait": "strategist",
      "traitName": "책략가",
      "grade": "rare",
      "persona": "free",
      "text": "넓은 아지트는 쉬는 동안에도 힘이 붙는대요.",
      "mode": "promo"
    },
    {
      "id": "hide_38",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 다음 분양은 저희도 같이 봐 주세요!",
      "mode": "promo"
    },
    {
      "id": "hide_39",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "훈련장 러닝머신 진짜 신나 보이던데요!",
      "mode": "promo"
    },
    {
      "id": "hide_40",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "부동산 중계인께 물었어요. 왕실 저택도 있대요.",
      "mode": "promo"
    },
    {
      "id": "hide_41",
      "trait": "artisan",
      "traitName": "장인 정신",
      "grade": "uncommon",
      "persona": "free",
      "text": "대장간 방이 있으면 무기 손질이 훨씬 빠르대요.",
      "mode": "promo"
    },
    {
      "id": "hide_42",
      "trait": "studious",
      "traitName": "학구파",
      "grade": "rare",
      "persona": "free",
      "text": "서고 방이 있으면 밤새 책을 볼 수 있대요.",
      "mode": "promo"
    },
    {
      "id": "hide_43",
      "trait": "chatty",
      "traitName": "수다쟁이",
      "grade": "common",
      "persona": "free",
      "text": "여관방이 넓어지면 휴식 라운지도 생긴대요!",
      "mode": "promo"
    },
    {
      "id": "hide_44",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "집이 크면… 그만큼 무서울 것도 많겠죠…?",
      "mode": "promo"
    },
    {
      "id": "hide_45",
      "trait": "brave",
      "traitName": "대담함",
      "grade": "epic",
      "persona": "aggressive",
      "text": "다음엔 큰 집으로 갑시다! 지금은 좀 좁아요.",
      "mode": "promo"
    },
    {
      "id": "hide_46",
      "trait": "mercenary",
      "traitName": "용병 근성",
      "grade": "uncommon",
      "persona": "free",
      "text": "집값 올라가는 거 보셨어요? 지금이 살 때예요.",
      "mode": "promo"
    },
    {
      "id": "hide_47",
      "trait": "thrifty",
      "traitName": "알뜰살뜰",
      "grade": "uncommon",
      "persona": "free",
      "text": "아덴부터 모아 둬야 해요. 큰 집이 기다려요.",
      "mode": "promo"
    },
    {
      "id": "hide_48",
      "trait": "romantic",
      "traitName": "낭만파",
      "grade": "common",
      "persona": "free",
      "text": "벽난로 있는 거실에서 차 마시는 게 꿈이에요.",
      "mode": "promo"
    },
    {
      "id": "hide_49",
      "trait": "vanguard",
      "traitName": "선봉장",
      "grade": "epic",
      "persona": "aggressive",
      "text": "넓은 훈련장에서 같이 단련하면 좋겠습니다!",
      "mode": "promo"
    },
    {
      "id": "hide_50",
      "trait": "composed",
      "traitName": "침착함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "이 집도 나쁘지 않지만, 더 넓으면 좋겠네요.",
      "mode": "promo"
    },
    {
      "id": "hide_51",
      "trait": "kindly",
      "traitName": "친절함",
      "grade": "common",
      "persona": "guardian",
      "text": "새로 온 동료들도 같이 살 집이 필요하잖아요.",
      "mode": "promo"
    },
    {
      "id": "hide_52",
      "trait": "witty",
      "traitName": "재치꾼",
      "grade": "uncommon",
      "persona": "free",
      "text": "부동산 중계인께서 벌써 반갑다고 하시더군요.",
      "mode": "promo"
    },
    {
      "id": "hide_53",
      "trait": "nostalgic",
      "traitName": "향수병",
      "grade": "common",
      "persona": "free",
      "text": "여기 작은 방, 떠나려니 좀 아쉽네요.",
      "mode": "promo"
    },
    {
      "id": "hide_54",
      "trait": "spendthrift",
      "traitName": "낭비벽",
      "grade": "common",
      "persona": "free",
      "text": "큰 집은 값이 세지만 그만한 값어치가 있죠!",
      "mode": "promo"
    },
    {
      "id": "hide_55",
      "trait": "honor",
      "traitName": "명예욕",
      "grade": "rare",
      "persona": "guardian",
      "text": "집 하나쯤은 당당하게 가져야 하지 않겠어요?",
      "mode": "promo"
    },
    {
      "id": "hide_56",
      "trait": "cynic",
      "traitName": "냉소가",
      "grade": "rare",
      "persona": "guardian",
      "text": "아지트 소문이 너무 좋은데… 수상한데요?",
      "mode": "promo"
    },
    {
      "id": "hide_57",
      "trait": "attentive",
      "traitName": "살뜰함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "계단이 있는 집이 좋아요. 전망이 있잖아요.",
      "mode": "promo"
    },
    {
      "id": "hide_58",
      "trait": "passion",
      "traitName": "열혈",
      "grade": "rare",
      "persona": "aggressive",
      "text": "훈련장에서 목인장 치면 소리가 찰지대요!",
      "mode": "promo"
    },
    {
      "id": "hide_59",
      "trait": "prodigy",
      "traitName": "천재",
      "grade": "epic",
      "persona": "guardian",
      "text": "방을 나눠 쓰면 훈련 집중도가 오른대요.",
      "mode": "promo"
    },
    {
      "id": "hide_60",
      "trait": "reliable",
      "traitName": "든든함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "가족 같은 아지트죠. 다음은 더 크게 갑시다!",
      "mode": "promo"
    }
  ],
  "react_flatter": [
    {
      "id": "flat_01",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "역시 리더님! 백 번 들어도 멋지십니다!"
    },
    {
      "id": "flat_02",
      "trait": "devout",
      "traitName": "광신",
      "grade": "legend",
      "persona": "free",
      "text": "리더님이 계신 곳이 제가 설 자리입니다."
    },
    {
      "id": "flat_03",
      "trait": "guardianheart",
      "traitName": "수호 본능",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님 곁을 지키는 게 제 천직이죠."
    },
    {
      "id": "flat_04",
      "trait": "justicar",
      "traitName": "정의사도",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님의 판단은 언제나 옳습니다."
    },
    {
      "id": "flat_05",
      "trait": "oathblade",
      "traitName": "맹세의 검",
      "grade": "rare",
      "persona": "guardian",
      "text": "맹세드립니다. 이 검은 리더님께 바칩니다."
    },
    {
      "id": "flat_06",
      "trait": "integrity",
      "traitName": "절개",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님의 절개는 제가 가장 존경하는 점입니다."
    },
    {
      "id": "flat_07",
      "trait": "chivalrous",
      "traitName": "의협심",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님은 진짜 기사의 본을 보여 주십니다."
    },
    {
      "id": "flat_08",
      "trait": "benevolent",
      "traitName": "자애로움",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님의 자애로움이 저희를 살립니다."
    },
    {
      "id": "flat_09",
      "trait": "reliable",
      "traitName": "든든함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님이 계시면 어디든 갈 수 있습니다."
    },
    {
      "id": "flat_10",
      "trait": "principled",
      "traitName": "원칙주의",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님은 원칙을 지키십니다. 그게 좋습니다."
    },
    {
      "id": "flat_11",
      "trait": "heroic",
      "traitName": "영웅호걸",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님이야말로 진짜 영웅이신데요!"
    },
    {
      "id": "flat_12",
      "trait": "vanguard",
      "traitName": "선봉장",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님이 앞에 서시는 모습이 가장 멋집니다!"
    },
    {
      "id": "flat_13",
      "trait": "sageking",
      "traitName": "성군",
      "grade": "legend",
      "persona": "guardian",
      "text": "리더님의 다스림에 모두가 따릅니다."
    },
    {
      "id": "flat_14",
      "trait": "worldtreesentinel",
      "traitName": "세계수의 파수꾼",
      "grade": "legend",
      "persona": "guardian",
      "text": "리더님을 지키는 것이 곧 세계수를 지키는 길."
    },
    {
      "id": "flat_15",
      "trait": "worldtreeheart",
      "traitName": "세계수의 심장",
      "grade": "hidden",
      "persona": "guardian",
      "text": "리더님의 심장은 세계수처럼 크십니다."
    },
    {
      "id": "flat_16",
      "trait": "crusader",
      "traitName": "성전의 기수",
      "grade": "epic",
      "persona": "aggressive",
      "text": "리더님의 깃발 아래라면 어디든 갑니다!"
    },
    {
      "id": "flat_17",
      "trait": "constellvoice",
      "traitName": "성좌의 대변자",
      "grade": "legend",
      "persona": "guardian",
      "text": "성좌의 뜻을 리더님께서 대신 전하십니다."
    },
    {
      "id": "flat_18",
      "trait": "loyal",
      "traitName": "의리파",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님 말씀만 있으면 물불 가리지 않습니다!"
    },
    {
      "id": "flat_19",
      "trait": "attentive",
      "traitName": "살뜰함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 옷깃이 틀어졌어요. 고쳐 드릴게요."
    },
    {
      "id": "flat_20",
      "trait": "kindly",
      "traitName": "친절함",
      "grade": "common",
      "persona": "guardian",
      "text": "리더님 덕분에 오늘도 웃습니다. 감사해요."
    }
  ],
  "react_praise": [
    {
      "id": "prai_01",
      "trait": "curious",
      "traitName": "호기심",
      "grade": "uncommon",
      "persona": "free",
      "text": "방금 그 일격, 어떻게 그리 빠르죠?"
    },
    {
      "id": "prai_02",
      "trait": "romantic",
      "traitName": "낭만파",
      "grade": "common",
      "persona": "free",
      "text": "리더님의 그 포즈… 그림 같았어요."
    },
    {
      "id": "prai_03",
      "trait": "innocent",
      "traitName": "천진난만",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "우와! 리더님은 어떻게 그렇게 잘해요?"
    },
    {
      "id": "prai_04",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "리더님 최고예요! 박수 짝짝 보내 드려요!"
    },
    {
      "id": "prai_05",
      "trait": "witty",
      "traitName": "재치꾼",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 그거 어디서 배우셨어요? 저도요!"
    },
    {
      "id": "prai_06",
      "trait": "competitive",
      "traitName": "승부욕",
      "grade": "rare",
      "persona": "aggressive",
      "text": "리더님처럼 되려면 저도 더 봐야겠네요."
    },
    {
      "id": "prai_07",
      "trait": "brave",
      "traitName": "대담함",
      "grade": "epic",
      "persona": "aggressive",
      "text": "그 담대함… 정말 부러워요. 저도 그렇게요."
    },
    {
      "id": "prai_08",
      "trait": "heroic",
      "traitName": "영웅호걸",
      "grade": "epic",
      "persona": "aggressive",
      "text": "정말 영웅답게 하시네요! 감탄했습니다."
    },
    {
      "id": "prai_09",
      "trait": "prodigy",
      "traitName": "천재",
      "grade": "epic",
      "persona": "guardian",
      "text": "타고나신 재주네요. 따라갈 수가 없어요."
    },
    {
      "id": "prai_10",
      "trait": "keeneye",
      "traitName": "눈썰미",
      "grade": "uncommon",
      "persona": "free",
      "text": "역시 눈썰미가 다르시더군요. 정말요."
    },
    {
      "id": "prai_11",
      "trait": "honor",
      "traitName": "명예욕",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님의 명예가 오늘 더 빛났습니다."
    },
    {
      "id": "prai_12",
      "trait": "thrillseeker",
      "traitName": "자극 추구",
      "grade": "rare",
      "persona": "aggressive",
      "text": "그 타이밍, 저 손이 떨릴 정도였어요!"
    },
    {
      "id": "prai_13",
      "trait": "chivalrous",
      "traitName": "의협심",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "그 한 수, 기사도 그 자체였습니다."
    },
    {
      "id": "prai_14",
      "trait": "playful",
      "traitName": "장난꾸러기",
      "grade": "uncommon",
      "persona": "free",
      "text": "헉, 리더님 반칙 아닌가요? 너무 멋져요!"
    },
    {
      "id": "prai_15",
      "trait": "sharp",
      "traitName": "예리함",
      "grade": "rare",
      "persona": "free",
      "text": "방금 그 판단, 정말 날카로웠습니다."
    },
    {
      "id": "prai_16",
      "trait": "softhearted",
      "traitName": "마음이 여림",
      "grade": "common",
      "persona": "coward",
      "text": "그렇게 지켜 주시니 마음이 놓여요."
    },
    {
      "id": "prai_17",
      "trait": "passion",
      "traitName": "열혈",
      "grade": "rare",
      "persona": "aggressive",
      "text": "와! 그걸 해내시네요! 최고예요!"
    },
    {
      "id": "prai_18",
      "trait": "daydreamer",
      "traitName": "몽상가",
      "grade": "common",
      "persona": "free",
      "text": "리더님 보면서 꿈이 생겼어요. 진짜로요!"
    },
    {
      "id": "prai_19",
      "trait": "benevolent",
      "traitName": "자애로움",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님처럼 다정하게 해 주셔서 감사해요."
    },
    {
      "id": "prai_20",
      "trait": "ironwill",
      "traitName": "강철 멘탈",
      "grade": "rare",
      "persona": "guardian",
      "text": "그 끈질김, 정말 감탄했습니다. 대단해요."
    }
  ],
  "react_scold": [
    {
      "id": "scold_01",
      "trait": "principled",
      "traitName": "원칙주의",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "방금은 좀 무모했어요, 앞 좀 보세요!"
    },
    {
      "id": "scold_02",
      "trait": "blunt",
      "traitName": "무뚝뚝함",
      "grade": "common",
      "persona": "free",
      "text": "그렇게 덤비면 방패부터 부서집니다."
    },
    {
      "id": "scold_03",
      "trait": "cold",
      "traitName": "냉철함",
      "grade": "rare",
      "persona": "free",
      "text": "쉽게 건드리지 마세요. 흐름이 끊깁니다."
    },
    {
      "id": "scold_04",
      "trait": "sharp",
      "traitName": "예리함",
      "grade": "rare",
      "persona": "free",
      "text": "그 자세, 허리가 열려 있어요. 고치세요."
    },
    {
      "id": "scold_05",
      "trait": "perfectionist",
      "traitName": "완벽주의",
      "grade": "rare",
      "persona": "free",
      "text": "한 번만 더 정확하게 해 주셨어야죠."
    },
    {
      "id": "scold_06",
      "trait": "stubborn",
      "traitName": "고집불통",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "안 된다니까요, 그 길은 막혔어요."
    },
    {
      "id": "scold_07",
      "trait": "responsible",
      "traitName": "책임감",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님이 쓰러지면 다들 끝장이에요."
    },
    {
      "id": "scold_08",
      "trait": "punctual",
      "traitName": "시간 엄수",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "때를 놓쳤어요. 지금은 물러설 때예요."
    },
    {
      "id": "scold_09",
      "trait": "truthteller",
      "traitName": "바른말",
      "grade": "common",
      "persona": "guardian",
      "text": "솔직히 방금 건 운이 좋았던 거예요."
    },
    {
      "id": "scold_10",
      "trait": "cynic",
      "traitName": "냉소가",
      "grade": "rare",
      "persona": "guardian",
      "text": "그 판단대로면 또 다치는 거예요."
    },
    {
      "id": "scold_11",
      "trait": "tactician",
      "traitName": "야전 지휘관",
      "grade": "rare",
      "persona": "guardian",
      "text": "대열을 흐트러뜨리지 마세요. 흐름 탑니다."
    },
    {
      "id": "scold_12",
      "trait": "strategist",
      "traitName": "책략가",
      "grade": "rare",
      "persona": "free",
      "text": "먼저 뒤를 봐야죠. 순서가 틀렸어요."
    },
    {
      "id": "scold_13",
      "trait": "hasty",
      "traitName": "성급함",
      "grade": "common",
      "persona": "free",
      "text": "급하게 드시지 마세요, 물약이 아까워요."
    },
    {
      "id": "scold_14",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "조심하세요! 바로 옆이 위험해요."
    },
    {
      "id": "scold_15",
      "trait": "justicar",
      "traitName": "정의사도",
      "grade": "epic",
      "persona": "guardian",
      "text": "그건 수가 아닙니다. 다시 하세요."
    },
    {
      "id": "scold_16",
      "trait": "misfit",
      "traitName": "사회부적응자",
      "grade": "rare",
      "persona": "free",
      "text": "다들 보시죠. 리더님이 또 그러셨습니다."
    },
    {
      "id": "scold_17",
      "trait": "frugal",
      "traitName": "검소",
      "grade": "common",
      "persona": "free",
      "text": "물약을 그렇게 쓰시면 남는 게 없어요."
    },
    {
      "id": "scold_18",
      "trait": "stoic",
      "traitName": "과묵한 칼날",
      "grade": "rare",
      "persona": "free",
      "text": "지금 그 생각, 당장 버리세요. 위험합니다."
    },
    {
      "id": "scold_19",
      "trait": "keeneye",
      "traitName": "눈썰미",
      "grade": "uncommon",
      "persona": "free",
      "text": "발밑 봐요! 거의 밟을 뻔했어요."
    },
    {
      "id": "scold_20",
      "trait": "diligent",
      "traitName": "성실함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "루틴을 지키세요. 그게 제일 빨라요."
    }
  ],
  "react_joke": [
    {
      "id": "joke_01",
      "trait": "playful",
      "traitName": "장난꾸러기",
      "grade": "uncommon",
      "persona": "free",
      "text": "이대로면 월급 올려 주셔야 하는 거 아닌가요?"
    },
    {
      "id": "joke_02",
      "trait": "witty",
      "traitName": "재치꾼",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 지금 포즈에서 훈장 나올 것 같아요."
    },
    {
      "id": "joke_03",
      "trait": "tsundere",
      "traitName": "츤데레",
      "grade": "common",
      "persona": "guardian",
      "text": "칭찬은 아니고… 딱히 안 멋진 건 아니에요."
    },
    {
      "id": "joke_04",
      "trait": "liar",
      "traitName": "거짓말쟁이",
      "grade": "rare",
      "persona": "free",
      "text": "방금 저 혼자 다 해결했어요. 정말이에요."
    },
    {
      "id": "joke_05",
      "trait": "braggart",
      "traitName": "허세쟁이",
      "grade": "common",
      "persona": "aggressive",
      "text": "리더님보다 제가 더 멋졌죠? 아무도 안 묻네요."
    },
    {
      "id": "joke_06",
      "trait": "shameless",
      "traitName": "뻔뻔함",
      "grade": "common",
      "persona": "free",
      "text": "저 오늘 밥값은 리더님 내시는 거죠?"
    },
    {
      "id": "joke_07",
      "trait": "gossip",
      "traitName": "소문꾼",
      "grade": "common",
      "persona": "free",
      "text": "동네 다 퍼졌어요. 리더님이 역대급이래요!"
    },
    {
      "id": "joke_08",
      "trait": "tomboy",
      "traitName": "말괄량이",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 한 판 놀아 볼까요? 스무고개 어때요?"
    },
    {
      "id": "joke_09",
      "trait": "cheerful",
      "traitName": "쾌활함",
      "grade": "common",
      "persona": "guardian",
      "text": "리더님 웃는 얼굴 보니까 저도 신나요!"
    },
    {
      "id": "joke_10",
      "trait": "innocent",
      "traitName": "천진난만",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 저는 상 받으면 어디에 걸까요?"
    },
    {
      "id": "joke_11",
      "trait": "sly",
      "traitName": "교활함",
      "grade": "epic",
      "persona": "free",
      "text": "흠흠, 리더님도 숨기는 게 있으시네요?"
    },
    {
      "id": "joke_12",
      "trait": "restless",
      "traitName": "안절부절",
      "grade": "common",
      "persona": "aggressive",
      "text": "가만히 있으니 몸이 근질거려요. 놀죠!"
    },
    {
      "id": "joke_13",
      "trait": "spiteful",
      "traitName": "심술쟁이",
      "grade": "common",
      "persona": "aggressive",
      "text": "헤헤, 옆 사람 발 좀 밟아 볼까요?"
    },
    {
      "id": "joke_14",
      "trait": "chatty",
      "traitName": "수다쟁이",
      "grade": "common",
      "persona": "free",
      "text": "리더님, 옛날 얘기해 주세요. 재밌겠어요!"
    },
    {
      "id": "joke_15",
      "trait": "cynic",
      "traitName": "냉소가",
      "grade": "rare",
      "persona": "guardian",
      "text": "와, 방금 그 실수, 일부러 하신 거죠?"
    },
    {
      "id": "joke_16",
      "trait": "competitive",
      "traitName": "승부욕",
      "grade": "rare",
      "persona": "aggressive",
      "text": "리더님, 내기할까요? 지면 한 턱이에요!"
    },
    {
      "id": "joke_17",
      "trait": "benevolent",
      "traitName": "자애로움",
      "grade": "epic",
      "persona": "guardian",
      "text": "리더님, 농담인데도 귀엽게 들려요."
    },
    {
      "id": "joke_18",
      "trait": "schemer",
      "traitName": "모략가",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 제가 작전 하나 짰는데 들어 보실래요?"
    },
    {
      "id": "joke_19",
      "trait": "lazy",
      "traitName": "게으름뱅이",
      "grade": "common",
      "persona": "free",
      "text": "오늘은 그냥 누워 있으면 안 될까요? 농담이죠."
    },
    {
      "id": "joke_20",
      "trait": "blunt",
      "traitName": "무뚝뚝함",
      "grade": "common",
      "persona": "free",
      "text": "농담이 아니고요, 진짜 배고파요."
    }
  ],
  "react_timid": [
    {
      "id": "timid_01",
      "trait": "coward",
      "traitName": "겁쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "저, 너무 깊게 들어간 거 아니에요…?"
    },
    {
      "id": "timid_02",
      "trait": "timid",
      "traitName": "소심함",
      "grade": "common",
      "persona": "coward",
      "text": "리더님… 저 먼저 나가면 안 돼요…?"
    },
    {
      "id": "timid_03",
      "trait": "worrier",
      "traitName": "걱정쟁이",
      "grade": "common",
      "persona": "coward",
      "text": "리더님, 저기 뭐가 움직였어요… 맞죠?"
    },
    {
      "id": "timid_04",
      "trait": "crybaby",
      "traitName": "울보",
      "grade": "common",
      "persona": "coward",
      "text": "히잉, 저는 아직도 겁이 나요… 어떡해요…"
    },
    {
      "id": "timid_05",
      "trait": "softhearted",
      "traitName": "마음이 여림",
      "grade": "common",
      "persona": "coward",
      "text": "혹시 다치신 데는 없으세요…? 정말로요…?"
    },
    {
      "id": "timid_06",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "리더님, 한 걸음만 천천히 가요…"
    },
    {
      "id": "timid_07",
      "trait": "restless",
      "traitName": "안절부절",
      "grade": "common",
      "persona": "aggressive",
      "text": "뒤에서 뭔가 보는 것 같아요…! 확인해 봐요…"
    },
    {
      "id": "timid_08",
      "trait": "sleepyhead",
      "traitName": "잠꾸러기",
      "grade": "common",
      "persona": "coward",
      "text": "졸려요… 근데 무서워서 못 자요…"
    },
    {
      "id": "timid_09",
      "trait": "cynic",
      "traitName": "냉소가",
      "grade": "rare",
      "persona": "guardian",
      "text": "어차피 또 큰일 날 거예요… 그쵸…?"
    },
    {
      "id": "timid_10",
      "trait": "hasty",
      "traitName": "성급함",
      "grade": "common",
      "persona": "free",
      "text": "리더님, 저 방금 실수했어요… 어떡해요…"
    },
    {
      "id": "timid_11",
      "trait": "kindly",
      "traitName": "친절함",
      "grade": "common",
      "persona": "guardian",
      "text": "저는… 뒤에서 조용히 있을게요… 괜찮죠…?"
    },
    {
      "id": "timid_12",
      "trait": "clumsy",
      "traitName": "덜렁이",
      "grade": "common",
      "persona": "free",
      "text": "손이 떨려서… 무기를 놓칠 뻔했어요…"
    },
    {
      "id": "timid_13",
      "trait": "guardianheart",
      "traitName": "수호 본능",
      "grade": "rare",
      "persona": "guardian",
      "text": "리더님, 그 앞은 위험해 보여요…"
    },
    {
      "id": "timid_14",
      "trait": "mendinghand",
      "traitName": "보살핌",
      "grade": "rare",
      "persona": "guardian",
      "text": "다치면 안 돼요… 제가 붙어 있을게요…"
    },
    {
      "id": "timid_15",
      "trait": "possessive",
      "traitName": "애물단지",
      "grade": "uncommon",
      "persona": "free",
      "text": "리더님, 저 두고 가지 마세요… 무서워요…"
    },
    {
      "id": "timid_16",
      "trait": "ascetic",
      "traitName": "무욕",
      "grade": "common",
      "persona": "free",
      "text": "저는 그냥 참을게요… 욕심 안 부릴래요…"
    },
    {
      "id": "timid_17",
      "trait": "misfit",
      "traitName": "사회부적응자",
      "grade": "rare",
      "persona": "free",
      "text": "저 여기 있어도 되는 건가요…? 자리 있어요…?"
    },
    {
      "id": "timid_18",
      "trait": "daydreamer",
      "traitName": "몽상가",
      "grade": "common",
      "persona": "free",
      "text": "도망가는 상상만 자꾸 나요… 제 탓일까요…"
    },
    {
      "id": "timid_19",
      "trait": "nostalgic",
      "traitName": "향수병",
      "grade": "common",
      "persona": "free",
      "text": "집 생각이 나요… 따뜻한 이불이 그리워요…"
    },
    {
      "id": "timid_20",
      "trait": "fatalist",
      "traitName": "운명론",
      "grade": "uncommon",
      "persona": "free",
      "text": "어차피 무서운 건 피할 수 없겠죠…"
    }
  ],
  "react_analysis": [
    {
      "id": "anal_01",
      "trait": "cold",
      "traitName": "냉철함",
      "grade": "rare",
      "persona": "free",
      "text": "효율은 좋은데 체력 관리도 하세요."
    },
    {
      "id": "anal_02",
      "trait": "sharp",
      "traitName": "예리함",
      "grade": "rare",
      "persona": "free",
      "text": "방금 빈틈, 오른쪽이었습니다. 거기를 노리세요."
    },
    {
      "id": "anal_03",
      "trait": "strategist",
      "traitName": "책략가",
      "grade": "rare",
      "persona": "free",
      "text": "적은 셋, 우리는 둘. 각을 줄이죠."
    },
    {
      "id": "anal_04",
      "trait": "tactician",
      "traitName": "야전 지휘관",
      "grade": "rare",
      "persona": "guardian",
      "text": "사거리 안입니다. 한 발 물러서세요."
    },
    {
      "id": "anal_05",
      "trait": "stoic",
      "traitName": "과묵한 칼날",
      "grade": "rare",
      "persona": "free",
      "text": "말은 줄이고, 손부터 움직이시죠."
    },
    {
      "id": "anal_06",
      "trait": "sage",
      "traitName": "현자",
      "grade": "legend",
      "persona": "free",
      "text": "흐름을 보면 답은 이미 나와 있습니다."
    },
    {
      "id": "anal_07",
      "trait": "studious",
      "traitName": "학구파",
      "grade": "rare",
      "persona": "free",
      "text": "기록해 두었습니다. 같은 패턴입니다."
    },
    {
      "id": "anal_08",
      "trait": "perfectionist",
      "traitName": "완벽주의",
      "grade": "rare",
      "persona": "free",
      "text": "동작이 세 박자 늦었습니다. 다음엔 빠르게요."
    },
    {
      "id": "anal_09",
      "trait": "composed",
      "traitName": "침착함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "차분히 보면 길이 보입니다. 서두르지 마세요."
    },
    {
      "id": "anal_10",
      "trait": "cynic",
      "traitName": "냉소가",
      "grade": "rare",
      "persona": "guardian",
      "text": "기대는 마시죠. 계획대로 안 됩니다."
    },
    {
      "id": "anal_11",
      "trait": "interpreter",
      "traitName": "해석자",
      "grade": "rare",
      "persona": "guardian",
      "text": "저 움직임, 저는 다르게 읽힙니다."
    },
    {
      "id": "anal_12",
      "trait": "prodigy",
      "traitName": "천재",
      "grade": "epic",
      "persona": "guardian",
      "text": "구도가 보입니다. 지금이 기회예요."
    },
    {
      "id": "anal_13",
      "trait": "keeneye",
      "traitName": "눈썰미",
      "grade": "uncommon",
      "persona": "free",
      "text": "오른쪽 발만 봐도 다음 수가 보입니다."
    },
    {
      "id": "anal_14",
      "trait": "attentive",
      "traitName": "살뜰함",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "숨소리가 달라졌어요. 지쳤다는 뜻입니다."
    },
    {
      "id": "anal_15",
      "trait": "principled",
      "traitName": "원칙주의",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "규칙대로라면 지금 후퇴가 답입니다."
    },
    {
      "id": "anal_16",
      "trait": "silent",
      "traitName": "묵묵함",
      "grade": "common",
      "persona": "free",
      "text": "…앞의 하나는 제가 맡겠습니다. 가시죠."
    },
    {
      "id": "anal_17",
      "trait": "practical",
      "traitName": "실용주의",
      "grade": "common",
      "persona": "free",
      "text": "값을 따지면 지금이 가장 쌉니다."
    },
    {
      "id": "anal_18",
      "trait": "schemer",
      "traitName": "모략가",
      "grade": "uncommon",
      "persona": "free",
      "text": "이득을 보려면 저쪽부터 흔들어야 합니다."
    },
    {
      "id": "anal_19",
      "trait": "cautious",
      "traitName": "신중",
      "grade": "uncommon",
      "persona": "guardian",
      "text": "이 속도라면 다음 수는 왼쪽입니다. 조심하세요."
    },
    {
      "id": "anal_20",
      "trait": "ascetic",
      "traitName": "무욕",
      "grade": "common",
      "persona": "free",
      "text": "다른 건 잊으세요. 지금은 이것뿐입니다."
    }
  ],
  "tactics_military": [
    {
      "id": "mil_01",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "포진을 좁히세요. 벌어지면 둘씩 잘립니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_02",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "지금이 승부처입니다. 물러서면 다시 없습니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_03",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "방금 판단은 70점입니다. 후퇴가 늦었습니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_04",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "오른쪽 둘부터 끊으세요. 피해가 반으로 줍니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_05",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "적의 수는 셋입니다. 셋째를 먼저 베십시오.",
      "tone": "tactics"
    },
    {
      "id": "mil_06",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "발밑 붉은 원은 피하세요. 한 발짝이면 됩니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_07",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "물약이 셋 남았습니다. 지금부터 아끼십시오.",
      "tone": "tactics"
    },
    {
      "id": "mil_08",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "장판이 깔리는 순간이 반격 신호입니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_09",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "앞을 빼고 뒤를 치십시오. 사각이 보입니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_10",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "대열을 벌리지 마세요. 벽을 등지지도 마세요.",
      "tone": "tactics"
    },
    {
      "id": "mil_11",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "적 하나가 이탈했습니다. 먼저 잡으십시오.",
      "tone": "tactics"
    },
    {
      "id": "mil_12",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "다굴 각입니다. 벽을 등지지 마십시오.",
      "tone": "tactics"
    },
    {
      "id": "mil_13",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "뒤의 궁수부터 끊으세요. 그게 순서입니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_14",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "지금은 밀지 마세요. 한 파도만 버티면 됩니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_15",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "후퇴는 패배가 아닙니다. 다음 수를 준비하세요.",
      "tone": "tactics"
    },
    {
      "id": "mil_16",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "큰 놈의 숨이 가빠집니다. 지금이 기회입니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_17",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "물약은 절반 아래로 떨어졌습니다. 아끼십시오.",
      "tone": "tactics"
    },
    {
      "id": "mil_18",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "셋이 몰려오면 뒤로 빠지십시오. 제가 막습니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_19",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "왼쪽은 약합니다. 거기를 뚫으면 끝납니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_20",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "지금이 승부처입니다. 모두 한 걸음만 더.",
      "tone": "tactics"
    },
    {
      "id": "mil_21",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "붉은 원이 둘입니다. 겹치지 말고 흩어지세요.",
      "tone": "tactics"
    },
    {
      "id": "mil_22",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "명령은 하나입니다. 지금은 물러서 재정비합니다.",
      "tone": "tactics"
    },
    {
      "id": "mil_23",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "점수는 65점입니다. 먼저 뒤를 봤어야 합니다.",
      "tone": "analysis"
    },
    {
      "id": "mil_24",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "기록상 손실이 큽니다. 물약이 부족합니다.",
      "tone": "analysis"
    },
    {
      "id": "mil_25",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "승률은 절반입니다. 무리한 진입이 원인입니다.",
      "tone": "analysis"
    },
    {
      "id": "mil_26",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "적의 약점은 왼쪽 어깨입니다. 거기를 노리세요.",
      "tone": "analysis"
    },
    {
      "id": "mil_27",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "지금 속도라면 셋을 감당할 수 없습니다.",
      "tone": "analysis"
    },
    {
      "id": "mil_28",
      "trait": "military_advisor",
      "traitName": "군사",
      "grade": "legend",
      "persona": "military_advisor",
      "text": "명령이 두 갈래입니다. 하나만 고르십시오.",
      "tone": "analysis"
    }
  ],
  "tactics_staff": [
    {
      "id": "stf_01",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 오른쪽 둘부터 끊는 게 좋겠습니다.",
      "tone": "tactics"
    },
    {
      "id": "stf_02",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 물약이 30% 아래예요. 숨 고르세요.",
      "tone": "tactics"
    },
    {
      "id": "stf_03",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "바닥에 붉은 원이 보여요. 한 발짝만 빠지세요.",
      "tone": "tactics"
    },
    {
      "id": "stf_04",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "다굴 각이에요. 벽 쪽으로는 가지 마세요.",
      "tone": "tactics"
    },
    {
      "id": "stf_05",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "지금 필살기 아끼셨다가 큰 놈에게 쓰세요.",
      "tone": "tactics"
    },
    {
      "id": "stf_06",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 적이 셋이에요. 하나씩 끊어 가시죠.",
      "tone": "tactics"
    },
    {
      "id": "stf_07",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 지금이 들어갈 타이밍이에요!",
      "tone": "tactics"
    },
    {
      "id": "stf_08",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "뒤쪽 궁수를 먼저 봐 주세요. 위험해요.",
      "tone": "tactics"
    },
    {
      "id": "stf_09",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 한 박자만 쉬세요. 제가 사이를 봐요.",
      "tone": "tactics"
    },
    {
      "id": "stf_10",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "발밑 장판이 남았어요. 한 걸음만 옆으로요.",
      "tone": "tactics"
    },
    {
      "id": "stf_11",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 왼쪽이 비었어요. 거기로 빠지시죠.",
      "tone": "tactics"
    },
    {
      "id": "stf_12",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "적의 표적이 리더님께 쏠렸어요. 주의하세요.",
      "tone": "tactics"
    },
    {
      "id": "stf_13",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 큰 놈 숨이 가빠요. 지금 밀어붙이죠.",
      "tone": "tactics"
    },
    {
      "id": "stf_14",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 지금은 버티는 게 이득이에요.",
      "tone": "tactics"
    },
    {
      "id": "stf_15",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "적 둘 사이로 들어가시면 안 돼요. 좁혀요.",
      "tone": "tactics"
    },
    {
      "id": "stf_16",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 합을 맞춰요. 제가 먼저 던질게요.",
      "tone": "tactics"
    },
    {
      "id": "stf_17",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 오늘 물약 많이 쓰셨어요! 보충할까요?",
      "tone": "manager"
    },
    {
      "id": "stf_18",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "가방 슬슬 정리하실 타이밍이에요.",
      "tone": "manager"
    },
    {
      "id": "stf_19",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "잠깐 숨 돌리고 가실까요? 제가 지켜볼게요.",
      "tone": "manager"
    },
    {
      "id": "stf_20",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "장비 손질 체크해 보실래요? 제가 맡아 볼게요.",
      "tone": "manager"
    },
    {
      "id": "stf_21",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 오늘 무리하셨어요. 쉬어 가시죠.",
      "tone": "manager"
    },
    {
      "id": "stf_22",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "루멘 내역 정리해 두었어요. 한번 보실래요?",
      "tone": "manager"
    },
    {
      "id": "stf_23",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "점심 드실 시간 놓치셨어요. 뭐라도 드세요.",
      "tone": "manager"
    },
    {
      "id": "stf_24",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "일정표 정리해 뒀어요. 다음은 쉬는 시간이에요.",
      "tone": "manager"
    },
    {
      "id": "stf_25",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 잡동사니는 제가 정리해 둘게요.",
      "tone": "manager"
    },
    {
      "id": "stf_26",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "오늘 손익은 좋아요. 다만 몸이 문제예요.",
      "tone": "manager"
    },
    {
      "id": "stf_27",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "리더님, 물 한 잔 드세요. 목이 쉬셨어요.",
      "tone": "manager"
    },
    {
      "id": "stf_28",
      "trait": "staff_advisor",
      "traitName": "참모",
      "grade": "rare",
      "persona": "staff_advisor",
      "text": "다음 원정 준비물, 제가 챙겨 두었어요.",
      "tone": "manager"
    }
  ]
};

  /*__PARTY_JSON_END__*/

  function _textOf(item) {
    if (item == null) return '';
    if (typeof item === 'string') return item;
    return (typeof item.text === 'string') ? item.text : '';
  }
  function pickNoRepeat(pool, lastLine) {
    if (!pool || !pool.length) return null;
    var last = _textOf(lastLine);
    var cand = [], i;
    for (i = 0; i < pool.length; i++) { if (_textOf(pool[i]) !== last) cand.push(pool[i]); }
    if (!cand.length) cand = pool.slice();
    return cand[Math.floor(Math.random() * cand.length)];
  }
  function pickNoRepeatText(pool, lastLine) { return _textOf(pickNoRepeat(pool, lastLine)); }

  var Q = JIU3D_PARTY_DIALOGUE_PACK;
  Q.textOf = _textOf;
  Q.pickNoRepeat = pickNoRepeat;
  Q.pickNoRepeatText = pickNoRepeatText;

  /* 카테고리 전체에서 한 줄(객체) 반환 */
  Q.pickPartyLine = function (category, lastLine) {
    var pool = Q[category]; if (!pool || !pool.length) return null;
    return pickNoRepeat(pool, lastLine);
  };
  Q.pickPartyText = function (category, lastLine) { return _textOf(Q.pickPartyLine(category, lastLine)); };

  /* 성향(trait) 필터 — 해당 성향 줄이 없으면 카테고리 전체로 폴백 */
  Q.pickByTrait = function (category, traitId, lastLine) {
    var pool = Q[category]; if (!pool || !pool.length) return null;
    var sub = [], i;
    for (i = 0; i < pool.length; i++) { if (pool[i].trait === traitId) sub.push(pool[i]); }
    if (!sub.length) sub = pool;
    return pickNoRepeat(sub, lastLine);
  };

  /* hideout_chat 전용 — mode: 'daily' | 'promo' (50:50) */
  Q.pickByMode = function (mode, lastLine) {
    var pool = Q.hideout_chat || [], sub = [], i;
    for (i = 0; i < pool.length; i++) { if (pool[i].mode === mode) sub.push(pool[i]); }
    return pickNoRepeat(sub.length ? sub : pool, lastLine);
  };

  /* 카테고리에 등장하는 성향 id 목록 */
  Q.traitsIn = function (category) {
    var pool = Q[category] || [], seen = {}, out = [], i;
    for (i = 0; i < pool.length; i++) { if (!seen[pool[i].trait]) { seen[pool[i].trait] = 1; out.push(pool[i].trait); } }
    return out;
  };

  /* 화자별 마지막 대사를 기억하는 파티 픽커 */
  Q.createPicker = function () {
    var last = {};
    return {
      pick: function (category, opts) {
        opts = opts || {};
        var k = category + '|' + (opts.trait || opts.mode || '*');
        var line = null, o;
        if (category === 'hideout_chat' && opts.mode) line = Q.pickByMode(opts.mode, last[k]);
        else if (opts.trait) line = Q.pickByTrait(category, opts.trait, last[k]);
        else line = Q.pickPartyLine(category, last[k]);
        if (line) last[k] = _textOf(line);
        return line;
      },
      lastOf: function (category, opts) { opts = opts || {}; var k = category + '|' + (opts.trait || opts.mode || '*'); return last[k] || null; },
      reset: function () { last = {}; }
    };
  };

  global.JIU3D_PARTY_DIALOGUE_PACK = Q;
  if (typeof global.pickNoRepeat !== 'function') global.pickNoRepeat = pickNoRepeat;
  if (typeof module !== 'undefined' && module.exports) module.exports = Q;
})(typeof window !== 'undefined' ? window : globalThis);
