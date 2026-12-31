/* ============================================================================
   《JIU ONLINE》 3D · 리더 · 고유 영웅 · 성향별 전투 말풍선 대사팩 200줄+ (0 크레딧)
   leader_dialogue_pack_200.js · window.JIU3D_LEADER_DIALOGUE_PACK · 2026-12-31
   ────────────────────────────────────────────────────────────────────────────
   · 고유 영웅 5인 전용 — 세이렌(seiren) · 카리나(karina) · 검성(sword_saint_v4)
     · 엘린(elin) · 모르가스(morgas) — 각 15줄 · 상황 6종(start/kill/crisis/loot/win/lose)
   · 리더 공용 성향(persona) 4종 — aggressive · guardian · coward · free
     — index.html L14855~L14858 SPEECH_LINES 키 1:1 · 각 상황 6줄 (기존 2줄 → 6줄, 각 36줄)
   · 성향(trait) 시그니처 6종 — guardian · vanguard · berserkerblood · sage · immortal · transcendent
     — index.html TRAITS 키 1:1 · 각 3줄 (1:1 persona 매핑 traitPersonaMap 150종 포함)
   · 연속 중복 방지 헬퍼 pickNoRepeat(pool, lastLine) 포함 (window.pickNoRepeat · pack.pickNoRepeat)
   · 말풍선 가독성 18~26자(공백·문장부호 포함) · 중복 0 · 메타 용어 0 · 유니코드 이모지 0
   · 기존 index.html · work/jiu-3d-test-ghpages/ 쓰기 0 (독립 데이터 모듈 · 읽기 전용 대조)
   · 빌드: build_packs.py · 검증: validate_packs.py
   ============================================================================ */
(function (global) {
  'use strict';
  /*__LEADER_JSON_START__*/
  var JIU3D_LEADER_DIALOGUE_PACK = {
  "meta": {
    "id": "jiu3d_leader_dialogue_pack_200",
    "version": "1.0.0",
    "title": "《JIU ONLINE》 3D 리더 · 고유 영웅 · 성향별 전투 말풍선 대사팩 200줄+",
    "date": "2026-12-31",
    "credit": 0,
    "emoji": 0,
    "wallRule": "no_meta_terms",
    "situations": [
      "start",
      "kill",
      "crisis",
      "loot",
      "win",
      "lose"
    ],
    "totalLines": 237,
    "counts": {
      "heroes": 75,
      "personas": 144,
      "traitSignature": 18
    },
    "heroCounts": {
      "seiren": 15,
      "karina": 15,
      "sword_saint_v4": 15,
      "elin": 15,
      "morgas": 15
    },
    "personaCounts": {
      "aggressive": 36,
      "guardian": 36,
      "coward": 36,
      "free": 36
    },
    "heroSituationCounts": {
      "start": 10,
      "kill": 15,
      "crisis": 10,
      "loot": 10,
      "win": 15,
      "lose": 15
    },
    "personaSituationCounts": {
      "start": 24,
      "kill": 24,
      "crisis": 24,
      "loot": 24,
      "win": 24,
      "lose": 24
    },
    "charLen": {
      "min": 18,
      "max": 26,
      "mean": 21.9,
      "rule": "18~26자 (공백·문장부호 포함)"
    },
    "duplicates": 0,
    "forbiddenHits": 0,
    "indexRefs": {
      "speechLines": "index.html L14855~L14858 SPEECH_LINES — persona 키 1:1 (aggressive · guardian · coward · free)",
      "guardianKillBefore": "index.html L14857 guardian.kill — ['길을 열었습니다.', '처치 완료.'] 2줄 → 각 상황 6줄로 확장",
      "heroKeys": "comp.key 1:1 — seiren · karina · sword_saint_v4 · elin · morgas (전설 플레이어블 모르가스, 보스 모델 morgas_boss와 구분)",
      "traitIds": "index.html TRAITS 1:1 — guardian · vanguard · berserkerblood · sage · immortal · transcendent (brief 'berserker'의 실키는 berserkerblood)",
      "situations": "sayBubble(u, key) 호출 키 1:1 — start(L14891) · kill(L14459) · crisis(L14687) · loot(L5135/L18478) · win/lose(L19174~19175)",
      "noRepeat": "index.html L14880 pool[Math.floor(Math.random()*pool.length)] 자리를 pickNoRepeat(pool, lastLine)로 교체",
      "traitPersonaRule": "index.html L19623 traitPersona(c) 로직 그대로 150종 성향 → 4 persona 매핑 (traitPersonaMap 150개 1:1 검증)"
    }
  },
  "situations": [
    "start",
    "kill",
    "crisis",
    "loot",
    "win",
    "lose"
  ],
  "heroes": {
    "seiren": {
      "key": "seiren",
      "name": "세이렌",
      "title": "그림자 군주",
      "grade": "히든",
      "gradeKey": "hidden",
      "voice": "냉정 · 낮은 목소리 · 발소리 셋 · 그림자와 티격태격",
      "start": [
        "촛불을 꺼. 어둠이 타 버리면 내가 화내니까.",
        "발소리를 세었어. 셋째에는 이미 늦었지만."
      ],
      "kill": [
        "그림자도 오늘은 내 편이었어. 다음은 너야.",
        "칼끝이 아니라 어둠을 봐. 그게 내 요령이야.",
        "단검 자루를 두 번 톡톡 쳤어. 끝이야."
      ],
      "crisis": [
        "그림자가 내 몸을 노려. 아직은 내가 붙잡아.",
        "어둠이 날 삼키려 해. 내 등은 맡길게."
      ],
      "loot": [
        "필요한 자가 가져. 나는 어둠만 있으면 돼.",
        "빛 좋은 물건이네. 내 그림자가 탐내겠어."
      ],
      "win": [
        "어둠은 내가 붙잡아. 등은 맡겨도 괜찮아.",
        "끝났어. 촛불을 끄고, 다음 어둠으로 가자.",
        "그림자가 고개를 끄덕였어. 오늘은 내 편이야."
      ],
      "lose": [
        "그림자가 오늘은 내 말을 안 들었어. 물러나.",
        "물러서자. 다음엔 어둠이 먼저 움직이게 할게.",
        "어둠에 시간을 너무 줬어. 다음에 받아 내지."
      ]
    },
    "karina": {
      "key": "karina",
      "name": "카리나",
      "title": "유일한 밤의 지배자",
      "grade": "히든",
      "gradeKey": "hidden",
      "voice": "느릿하고 다정 · 학자 · 이름을 불러 줌 · 해골 장식 관",
      "start": [
        "다들 제 뒤에 서요. 밤이 길어질 테니까요.",
        "해가 졌네요. 이름을 부를 시간이 돌아왔어요."
      ],
      "kill": [
        "한 이름을 더 불렀어요. 부디 편히 잠드세요.",
        "밤이 조금 짧아졌네요. 다음 분은 누구세요.",
        "제 관을 고쳐 쓰고, 그대의 이름을 세겠어요."
      ],
      "crisis": [
        "제 등 뒤로 오세요. 밤은 아직 남아 있답니다.",
        "숨을 낮추세요. 제가 이름을 불러 드릴게요."
      ],
      "loot": [
        "이 물건도 주인이 있겠지요. 이제 우리 것이죠.",
        "빛이 고운 물건이네요. 이름을 붙여 드릴까요."
      ],
      "win": [
        "밤이 끝났네요. 다들 무사해서 정말 다행이에요.",
        "오늘 부를 이름을 다 세지 않아 다행이에요.",
        "해가 뜨기 전에 끝나서 좋네요. 함께 돌아가요."
      ],
      "lose": [
        "제 밤이 짧았나 봐요. 다음엔 크게 부를게요.",
        "해가 먼저 떴네요. …다음 밤을 기약하지요.",
        "괜찮아요. 이름은 제가 기억하고 있을 테니까요."
      ]
    },
    "sword_saint_v4": {
      "key": "sword_saint_v4",
      "name": "검성",
      "title": "불멸의 검성",
      "grade": "히든",
      "gradeKey": "hidden",
      "voice": "느리고 묵직 · 기사도 · 검은 거짓말을 하지 않는다 · 술잔",
      "start": [
        "검을 뽑기 전에 길을 두 번 봤다. 막아서라.",
        "물러설 곳은 내 등 뒤뿐이다. …검을 뽑아라."
      ],
      "kill": [
        "죽고도 일어선 검이다. 이 정도로는 흔들리지.",
        "칼집을 쓸어내리고 검이 말했다. 아직 빠르다고.",
        "검은 거짓말을 않는다. 방금도 정직하게 베었지."
      ],
      "crisis": [
        "내 등 뒤로 물러서라. 아직 갚을 빚이 남았다.",
        "숨을 늦게 쉬어라. 내가 한 박자 벌어 주겠다."
      ],
      "loot": [
        "검은 거짓말을 않는다. 이 물건도 그렇겠지.",
        "쓸 만한 물건이군. 술잔만큼은 값이 있어야지."
      ],
      "win": [
        "길은 아직 막혀 있다. 다음 자를 기다리지.",
        "검을 거두지 않겠다. 이 길은 내가 지킨다.",
        "봤는가. 이기는 건 서두르지 않는 법이다."
      ],
      "lose": [
        "한 번 죽은 검은 두 번은 앉아서 지지 않는다.",
        "빚은 아직 남았다. 일어나 내 등 뒤로 모여라.",
        "이 늙은이도 배운다. 다시 검을 쓸어내리지."
      ]
    },
    "elin": {
      "key": "elin",
      "name": "엘린",
      "title": "달빛 순찰자",
      "grade": "전설",
      "gradeKey": "legend",
      "voice": "과묵하지만 사근사근 · 기사도 · 이름을 세 번 부름 · 달빛",
      "start": [
        "숨을 고르세요. 화살은 이름을 부른 뒤 날아요.",
        "안개가 짙어도 괜찮아요. 제가 길을 비출게요."
      ],
      "kill": [
        "한 이름을 더 불렀네요. 달빛이 기억할 거예요.",
        "화살은 잊지 않아요. 다음 이름을 부를게요.",
        "숨을 두 번 멈췄어요. 그 사이에 끝났네요."
      ],
      "crisis": [
        "발밑 달빛을 따라와요. 제 화살이 길을 열게요.",
        "벚꽃잎처럼 가볍게 빠지세요. 제가 덮을게요."
      ],
      "loot": [
        "이 물건에 이름이 남아 있네요. 소중히 챙겨요.",
        "달빛이 고운 물건이네요. 주인을 잘 만났어요."
      ],
      "win": [
        "달이 아직 높아요. 다들 무사해서 다행이에요.",
        "길이 대답했어요. 다들 제자리로 돌아가요.",
        "이름을 다 세었네요. 잃은 사람 없이 끝났어요."
      ],
      "lose": [
        "안개가 짙었네요. 다음엔 이름을 세 번 불러요.",
        "길을 잃었어요… 달이 차오르면 나서겠어요.",
        "화살이 짧았어요. 다음엔 더 멀리서 지킬게요."
      ]
    },
    "morgas": {
      "key": "morgas",
      "name": "모르가스",
      "title": "피의 모르가스",
      "grade": "전설",
      "gradeKey": "legend",
      "voice": "…시끄럽다 · 투구 안광 침묵 · 왕좌를 버린 해골 군주",
      "start": [
        "…시끄럽다. 왕좌는 이미 버렸다. 길을 비켜라.",
        "촛불을 끄지 마라. 내 안광이 너희를 보게."
      ],
      "kill": [
        "…한 줌 재가 되었군. 다음 놈이나 와라.",
        "왕좌 없이도 남은 것은 이 검과 안광뿐이다.",
        "…약하다. 내 왕좌가 부르던 자들보다."
      ],
      "crisis": [
        "…뼈가 아직 꺾이지 않았다. 물러서지 마라.",
        "…시끄럽다. 내 안광은 아직 꺼지지 않았다."
      ],
      "loot": [
        "…탐나면 가져라. 나는 뼈만 남았다.",
        "…왕관 대신 빛나는 걸 줍는군. 마음대로 해라."
      ],
      "win": [
        "…끝났군. 촛불은 두라. 어둠이 날 못 찾게.",
        "…왕좌보다 너희 등이 단단하군. 나쁘지 않다.",
        "…안광을 거두마. 오늘 이긴 건 내가 아니다."
      ],
      "lose": [
        "…뼈는 부서져도 안광은 남는다. 일어나라.",
        "…시끄럽다. 이번엔 내가 너무 서둘렀군.",
        "…왕좌를 버린 자에겐 패배도 익숙하다. 간다."
      ]
    }
  },
  "personas": {
    "aggressive": {
      "key": "aggressive",
      "name": "다혈질·호전",
      "desc": "선제 돌진 · 적진 깊숙이 · 짧고 뜨거운 말투",
      "start": [
        "좋아, 내가 먼저 달려간다. 다들 따라와라!",
        "기다릴 이유가 없지. 내가 앞장선다!",
        "저 놈들 눈이 마주쳤다. 먼저 박아 버려!",
        "심장이 뛰네. 오늘 제대로 놀아 보자고!",
        "도망칠 곳은 없어. 내가 길부터 막는다!",
        "누가 먼저 잡나 내기하자. 난 벌써 뛴다!"
      ],
      "kill": [
        "하나! 아직 손이 시원하지가 않네.",
        "시원하게 베었다. 다음 놈 누구냐!",
        "이 정도로는 부족해. 더 나와라!",
        "칼끝이 아직 뜨겁다. 계속 가자!",
        "몸이 풀린다. 이 맛에 싸우는 거지!",
        "하나 잡았다. 열까지 세어 볼까?"
      ],
      "crisis": [
        "물러설 순 없어. 난 여기서 버틴다!",
        "숨이 차도 아직 안 죽었어. 계속 간다!",
        "아직 팔이 움직여. 물러서지 않는다!",
        "위기라고? 이런 게 오히려 더 재밌지!",
        "피가 나도 상관없어. 밀어붙인다!",
        "내가 버틴다. 등 뒤는 못 지나가!"
      ],
      "loot": [
        "그거 내 거다! 아무도 손대지 마라!",
        "좋은 물건이군. 이건 내가 가지겠다!",
        "오, 이거 제법인데? 내가 가져도 되나?",
        "내가 베었으니 내 몫이다. 받는다!",
        "탐나네. 누가 나한테 이기나 보자.",
        "전리품은 빠르게 챙겨야지. 가자!"
      ],
      "win": [
        "해냈다! 역시 내가 이기는 날이야!",
        "이 정도는 기본이지. 더 세게 와라!",
        "기분이 좋네. 오늘은 내 날이야!",
        "봤지? 내가 앞장서면 못 이기는 법이 없어!",
        "이겼다! 숨 좀 돌리고 또 가자!",
        "칼만 있으면 못 베는 게 없는 법이야!"
      ],
      "lose": [
        "한 번 더 붙자! 이번엔 안 진다!",
        "내가 부족했다. 다음엔 내가 이긴다!",
        "이럴 리가 없는데… 한 번만 더 붙자!",
        "젠장, 아직 안 끝났다. 다시 붙어!",
        "이번엔 방심했다. 다음은 다르다!",
        "흥, 한 번 이겼다고 끝이 아니야!"
      ]
    },
    "guardian": {
      "key": "guardian",
      "name": "수호자·신중",
      "desc": "곁을 지킴 · HP 낮으면 후퇴 · 정중하고 단단한 말투",
      "start": [
        "길을 열겠습니다. 제 뒤를 지키세요.",
        "먼저 상대의 수를 봅시다. 서두르지 마세요.",
        "제가 앞을 막겠습니다. 정하고 움직이죠.",
        "숨을 고르세요. 제가 자리를 지킵니다.",
        "한 명씩 차분하게. 서두르지 않아도 됩니다.",
        "등 뒤는 제가 봅니다. 앞만 보세요."
      ],
      "kill": [
        "길을 열었습니다. 다음 분은 누구세요.",
        "처치 완료했습니다. 무리 없으신가요?",
        "하나 정리했습니다. 아직 방심은 이릅니다.",
        "제가 지켰습니다. 상처는 없으십니까.",
        "빈틈없이 정리했습니다. 다음은 누구죠.",
        "자리는 지켰습니다. 다들 괜찮으세요?"
      ],
      "crisis": [
        "위험합니다. 한 걸음 뒤로 물러나세요.",
        "지금은 버텨야 합니다. 버틸 만하십니까.",
        "숨을 가다듬으세요. 제가 막겠습니다.",
        "상처가 깊습니다. 숨을 고르세요.",
        "물러나세요. 제가 시간을 벌겠습니다.",
        "여기까지입니다. 한 박자만 참으세요."
      ],
      "loot": [
        "필요하신 분께 먼저 돌아가야 합니다.",
        "쓸 분이 가져가세요. 제 몫은 됩니다.",
        "좋은 물건입니다. 잘 간수하세요.",
        "제가 지켰으니 안전합니다. 하나요.",
        "값이 있어 보입니다. 소중히 다루세요.",
        "분배는 공정하게. 제 몫은 마지막에."
      ],
      "win": [
        "다들 무사하십니까. 그걸로 충분합니다.",
        "지켜 냈습니다. 모두 수고 많으셨습니다.",
        "성벽은 무너지지 않았습니다. 안심하세요.",
        "자리를 지켰습니다. 다음도 맡겨 주세요.",
        "이긴 것보다 무사한 게 낫습니다.",
        "지금은 다들 무사합니다. 그걸로 됐습니다."
      ],
      "lose": [
        "제 힘이 모자랐습니다. 죄송합니다.",
        "지키지 못했습니다. 다음엔 다르겠습니다.",
        "제 한계였습니다. 뼈저리게 배웁니다.",
        "물러서겠습니다. 다시 정비할 필요가 있습니다.",
        "제 판단이 짧았습니다. 다시 준비하겠습니다.",
        "한 걸음 물러납니다. 다음엔 지키겠습니다."
      ]
    },
    "coward": {
      "key": "coward",
      "name": "겁쟁이",
      "desc": "HP 낮으면 회피 · 물약 조기 복용 · 벌벌 떠는 말투",
      "start": [
        "조, 조심해야 해요… 뒤에서 돕겠습니다…",
        "런, 뭔가 아주 많아 보여요… 정말요…!",
        "저 먼저 가면 안 돼요? 아니, 갈게요…",
        "손이, 손이 떨려요… 그래도 해 볼게요…",
        "숨 좀 돌리고 가면 안 될까요… 조금만요…",
        "왜, 왜 저렇게 많아요… 아니면 말고요…"
      ],
      "kill": [
        "앗, 잡았다…! 제가 해냈어요…?",
        "으악! …아, 제가 잡은 거네요…",
        "하, 하나 잡았어요… 이제 그만 가요…!",
        "제가 베었어요… 진짜로요…? 손이 떨려요…",
        "방금 건 우연이에요… 절대 기대 마세요…",
        "히잉, 잡긴 잡았는데… 너무 무서워요…"
      ],
      "crisis": [
        "살려 주세요…! 이쪽은 위험해요…!",
        "아, 아파요…! 누가 좀 도와주세요…!",
        "이, 이건 너무해요… 뛰어야 해요…!",
        "다리부터 도망치고 싶어요… 어떡해요…",
        "숨이 안 쉬어져요… 제가 여기 있을게요…",
        "히익, 이러다 큰일 나요… 물러나요…!"
      ],
      "loot": [
        "저, 저도 하나만요… 조금만 양보해 주세요…",
        "이거… 가져도 되나요? 진짜요…?",
        "으아, 빛나는 게 나왔어요… 근데 무서워요…",
        "저는, 저는 구석에 있는 거 주울게요…",
        "혹시… 저 조금 받아도 되나요…?",
        "누가, 누가 놓친 거면 제가 주울게요…"
      ],
      "win": [
        "이, 이겼어요…? 정말로 이긴 거예요…?!",
        "해냈어요…! 안 죽어서 다행이에요…",
        "어, 어때요… 제가 좀 도운 거 맞죠…?",
        "살아 있네요… 오늘도 살아 있어요…",
        "이겼어요… 근데 좀 쉬면 안 될까요…",
        "히어, 이럴 수가… 아직 심장이 뛰어요…"
      ],
      "lose": [
        "역시… 무리였어요… 다음엔 안 돼요…",
        "다, 다음엔 이길게요… 일단 살아 있어요…",
        "으앙… 아파요… 다시는 안 할래요…",
        "제, 제 탓이 아니에요…? 아닌가요…",
        "도, 도망쳐요… 다음엔 더 조심하죠…",
        "숨이… 숨이 안 쉬어져요… 물러나요…"
      ]
    },
    "free": {
      "key": "free",
      "name": "자유분방",
      "desc": "독자 행동 확률 ↑ · 붙잡을 수 없는 여유 · 농담 섞인 말투",
      "start": [
        "흥, 가보실까. 누가 이기나 보자고.",
        "되는대로 가는 거지. 계획은 어려워.",
        "내 마음대로 간다. 다들 눈치껏 따라와.",
        "재미있겠군. 적어도 지루하진 않겠어.",
        "갈 데가 거기면 가는 거지. 뭐.",
        "내 식대로 놀아 보자. 시간은 짧아."
      ],
      "kill": [
        "쉬웠어. 이 정도는 정말 별거 아니네.",
        "흥, 이 정도는 눈 감고도 하지.",
        "하나 정리. 다음은 알아서들 해.",
        "제법 쓸 만한 팔이로군. 마음에 들어.",
        "별거 아니네. 팔이 조금 풀렸다.",
        "봐라, 되는대로 해도 되는 거잖아."
      ],
      "crisis": [
        "이쪽은 내가 빠진다. 알아서들 해.",
        "흠, 판이 안 좋군. 나는 빠져야겠어.",
        "이럴 줄 알았지. 한 발 물러난다.",
        "내가 왜 여기 있었을까. 뒤로 간다.",
        "재미없어졌네. 잠시 뒤에서 빠져 있지.",
        "위험한 건 사양이야. 몸은 하나니까."
      ],
      "loot": [
        "오, 이거 탐나는데. 내가 주워 가지.",
        "제법인데? 오늘은 운이 좀 따르는군.",
        "이건 내 눈에 띄었으니 내 거다.",
        "쓸 만한 게 나왔네. 잘 챙겨 두라고.",
        "공짜로 얻는 건 언제나 기분이 좋지.",
        "값을 매기면 제법 나가는 물건이야."
      ],
      "win": [
        "별거 아니네. 다음에도 불러 주지.",
        "이 정도는 기본이지. 칭찬은 됐다.",
        "흥, 재미있었어. 다음 상대는 누구지?",
        "이겼네. 오늘은 운이 좋은 날이군.",
        "하나 끝났군. 이제 쉬러 가야지.",
        "그럭저럭 해냈어. 다음엔 더 크게 놀죠."
      ],
      "lose": [
        "흥, 재미있었어. 한 수 배웠군.",
        "이번엔 내가 얕봤네. 다음엔 다를 거야.",
        "졌네. 근데 뭔가 손해 본 기분이야.",
        "한 번 더 붙어도 되는데. …됐다.",
        "괜찮아, 이기는 날도 있을 거야.",
        "이번엔 접어 두지. 다음 판을 기약해."
      ]
    }
  },
  "traitSignature": {
    "guardian": {
      "trait": "guardian",
      "traitName": "수호자",
      "grade": "legend",
      "persona": "guardian",
      "voice": "성벽처럼 서는 전설의 수호자 — 지킨다는 말을 가장 짧게",
      "lines": [
        {
          "situation": "kill",
          "text": "성벽은 오늘도 그대로입니다. 다음 분이 오세요."
        },
        {
          "situation": "crisis",
          "text": "피가 흘러도 자리는 지킵니다. 물러서지 마세요."
        },
        {
          "situation": "win",
          "text": "아무도 잃지 않았습니다. 그걸로 충분합니다."
        }
      ]
    },
    "vanguard": {
      "trait": "vanguard",
      "traitName": "선봉장",
      "grade": "epic",
      "persona": "aggressive",
      "voice": "깃발을 든 선봉 — 내가 연 길을 따라오라고 말한다",
      "lines": [
        {
          "situation": "start",
          "text": "창끝은 내가 맞는다. 다들 뒤따라오라."
        },
        {
          "situation": "kill",
          "text": "선봉이 뚫었다. 다음 놈들도 어서 오라지."
        },
        {
          "situation": "win",
          "text": "내가 연 길이다. 걸어 들어오면 된다."
        }
      ]
    },
    "berserkerblood": {
      "trait": "berserkerblood",
      "traitName": "광전사의 피",
      "grade": "epic",
      "persona": "aggressive",
      "voice": "피가 끓는 광전사 — 이성을 놓치기 직전의 짧은 신음",
      "lines": [
        {
          "situation": "start",
          "text": "피 냄새가 난다… 먼저 베게 해 다오."
        },
        {
          "situation": "kill",
          "text": "하나 더! 아직 목이 마르다, 더 내놔라!"
        },
        {
          "situation": "crisis",
          "text": "이 피가 끓는데 내가 물러날 이유가 있나?"
        }
      ]
    },
    "sage": {
      "trait": "sage",
      "traitName": "현자",
      "grade": "legend",
      "persona": "free",
      "voice": "수를 세는 현자 — 적의 다음 수를 먼저 말한다",
      "lines": [
        {
          "situation": "start",
          "text": "적의 수를 셌습니다. 셋, 둘, 하나."
        },
        {
          "situation": "kill",
          "text": "예상한 흐름입니다. 다음 수를 봅시다."
        },
        {
          "situation": "loot",
          "text": "이 물건은 쓸 곳이 있습니다. 제게 주세요."
        }
      ]
    },
    "immortal": {
      "trait": "immortal",
      "traitName": "불멸자",
      "grade": "hidden",
      "persona": "free",
      "voice": "죽음을 한 번 넘긴 자 — 쓰러짐을 쓰러짐이라 부르지 않는다",
      "lines": [
        {
          "situation": "crisis",
          "text": "한 번은 더 일어섭니다. 그게 제 성향이니."
        },
        {
          "situation": "kill",
          "text": "죽음은 한 번이면 족합니다. 두 번은 사양이죠."
        },
        {
          "situation": "lose",
          "text": "쓰러지지 않았습니다. 아직 끝이 아닙니다."
        }
      ]
    },
    "transcendent": {
      "trait": "transcendent",
      "traitName": "초월자",
      "grade": "hidden",
      "persona": "free",
      "voice": "한 걸음 너머를 보는 초월자 — 승패도 멀리서 본다",
      "lines": [
        {
          "situation": "start",
          "text": "모두가 보는 법을 넘어서 봅시다."
        },
        {
          "situation": "crisis",
          "text": "이 몸이 아직 버티는 데는 이유가 있습니다."
        },
        {
          "situation": "win",
          "text": "승리도 한 걸음 너머에서 보았습니다."
        }
      ]
    }
  },
  "traitPersonaMap": {
    "lazy": "free",
    "chatty": "free",
    "silent": "free",
    "frugal": "free",
    "practical": "free",
    "spendthrift": "free",
    "timid": "coward",
    "romantic": "free",
    "cheerful": "guardian",
    "wanderer": "free",
    "tsundere": "guardian",
    "ascetic": "free",
    "coward": "coward",
    "cautious": "guardian",
    "playful": "free",
    "possessive": "free",
    "collector": "free",
    "sturdy": "guardian",
    "swift": "free",
    "mercenary": "free",
    "fatalist": "free",
    "principled": "guardian",
    "stubborn": "guardian",
    "passion": "aggressive",
    "greedy": "free",
    "cold": "free",
    "sharp": "free",
    "honor": "guardian",
    "strategist": "free",
    "competitive": "aggressive",
    "mystic": "free",
    "studious": "free",
    "celibate": "free",
    "solomania": "free",
    "misfit": "free",
    "perfectionist": "free",
    "liar": "free",
    "hotblooded": "aggressive",
    "selfish": "free",
    "sly": "free",
    "wild": "aggressive",
    "vengeful": "aggressive",
    "brave": "aggressive",
    "psychopath": "aggressive",
    "corpsecollector": "aggressive",
    "killurge": "aggressive",
    "justicar": "guardian",
    "villain": "aggressive",
    "devilworshiper": "aggressive",
    "heroic": "aggressive",
    "unbroken": "guardian",
    "benevolent": "guardian",
    "vanguard": "aggressive",
    "devout": "free",
    "traitor": "aggressive",
    "guardian": "guardian",
    "sage": "free",
    "sageking": "guardian",
    "destroyer": "aggressive",
    "awakened": "free",
    "immortal": "free",
    "fatelord": "free",
    "transcendent": "free",
    "goddessenvoy": "guardian",
    "earlybird": "free",
    "nightowl": "free",
    "sweettooth": "free",
    "neatfreak": "guardian",
    "daydreamer": "free",
    "blunt": "free",
    "kindly": "guardian",
    "clumsy": "free",
    "glutton": "free",
    "forgetful": "free",
    "nostalgic": "free",
    "hasty": "free",
    "softhearted": "coward",
    "pennywise": "free",
    "punctual": "guardian",
    "diligent": "guardian",
    "curious": "free",
    "reliable": "guardian",
    "witty": "free",
    "thrifty": "free",
    "keeneye": "free",
    "nimble": "free",
    "resolute": "free",
    "loyal": "guardian",
    "opportunist": "free",
    "artisan": "free",
    "ironwill": "guardian",
    "quickdraw": "free",
    "treasurehunter": "free",
    "gambler": "free",
    "duelist": "free",
    "tactician": "guardian",
    "stoic": "free",
    "scavenger": "free",
    "guardianheart": "guardian",
    "arcaneeye": "free",
    "berserkerblood": "aggressive",
    "windwalker": "free",
    "ironbastion": "guardian",
    "mindbreaker": "aggressive",
    "fortunechosen": "free",
    "warlord": "aggressive",
    "shadowsovereign": "aggressive",
    "eternalsoul": "guardian",
    "arcanesovereign": "free",
    "starborn": "free",
    "sleepyhead": "coward",
    "worrier": "coward",
    "crybaby": "coward",
    "truthteller": "guardian",
    "braggart": "aggressive",
    "restless": "aggressive",
    "gossip": "free",
    "shameless": "free",
    "latecomer": "guardian",
    "spiteful": "aggressive",
    "innocent": "guardian",
    "attentive": "guardian",
    "chivalrous": "guardian",
    "responsible": "guardian",
    "charger": "aggressive",
    "tomboy": "free",
    "schemer": "free",
    "quickwitted": "free",
    "composed": "guardian",
    "obsessive": "aggressive",
    "mendinghand": "guardian",
    "oathblade": "guardian",
    "integrity": "guardian",
    "brawler": "aggressive",
    "pursuer": "aggressive",
    "trapper": "free",
    "orator": "free",
    "cynic": "guardian",
    "interpreter": "guardian",
    "thrillseeker": "aggressive",
    "lifetender": "guardian",
    "crusader": "aggressive",
    "combatinstinct": "aggressive",
    "mastermind": "free",
    "prodigy": "guardian",
    "bloodplay": "aggressive",
    "worldtreesentinel": "guardian",
    "constellvoice": "guardian",
    "doomsdaysurvivor": "aggressive",
    "worldtreeheart": "guardian"
  }
};

  /*__LEADER_JSON_END__*/

  /* ── 연속 중복 방지 헬퍼 — pool(문자열 배열 또는 {text} 배열)에서 lastLine과 다른 항목을 균등 추첨 ── */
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

  var P = JIU3D_LEADER_DIALOGUE_PACK;
  function _sit(k) { return (P.situations.indexOf(k) >= 0) ? k : 'kill'; }

  P.textOf = _textOf;
  P.pickNoRepeat = pickNoRepeat;
  P.pickNoRepeatText = pickNoRepeatText;

  /* 고유 영웅 전용 한 줄 (heroKey = comp.key) */
  P.pickHeroLine = function (heroKey, situation, lastLine) {
    var h = P.heroes[heroKey]; if (!h) return null;
    var pool = h[_sit(situation)]; if (!pool || !pool.length) return null;
    return pickNoRepeatText(pool, lastLine);
  };
  /* 성향(persona) 공용 한 줄 — index.html SPEECH_LINES 키 1:1 */
  P.pickPersonaLine = function (persona, situation, lastLine) {
    var p = P.personas[persona]; if (!p) return null;
    var pool = p[_sit(situation)]; if (!pool || !pool.length) return null;
    return pickNoRepeatText(pool, lastLine);
  };
  /* 성향(trait) 시그니처 한 줄 — index.html TRAITS 키 1:1 (6종) */
  P.pickTraitLine = function (traitId, situation, lastLine) {
    var t = P.traitSignature[traitId]; if (!t) return null;
    var sit = _sit(situation), pool = [], i;
    for (i = 0; i < t.lines.length; i++) { if (t.lines[i].situation === sit) pool.push(t.lines[i].text); }
    if (!pool.length) return null;
    return pickNoRepeatText(pool, lastLine);
  };
  /* 150종 성향 → persona (index.html traitPersona 로직 1:1) */
  P.personaOf = function (traitId) { return P.traitPersonaMap[traitId] || null; };

  /* 통합 진입점: 고유 영웅 → trait 시그니처 + persona 공용 풀 순으로 한 줄 반환 */
  P.pickLeaderLine = function (opts) {
    opts = opts || {};
    var sit = _sit(opts.situation), trait = opts.trait || null, line = null, i;
    if (opts.heroKey && P.heroes[opts.heroKey]) {
      line = P.pickHeroLine(opts.heroKey, sit, opts.lastLine);
      if (line) return line;
    }
    var persona = opts.persona || (trait ? P.personaOf(trait) : null) || 'free';
    var pool = (P.personas[persona] && P.personas[persona][sit]) ? P.personas[persona][sit].slice() : [];
    if (trait && P.traitSignature[trait]) {
      var tl = P.traitSignature[trait].lines;
      for (i = 0; i < tl.length; i++) { if (tl[i].situation === sit) pool.push(tl[i].text); }
    }
    if (!pool.length) return null;
    return pickNoRepeatText(pool, opts.lastLine);
  };

  /* 화자별 마지막 대사를 기억하는 픽커 — 연속 중복 0 보장 */
  P.createPicker = function () {
    var last = {};
    return {
      pick: function (opts) {
        opts = opts || {};
        var k = opts.heroKey || opts.trait || opts.persona || 'any';
        var o = {}, key;
        for (key in opts) { if (Object.prototype.hasOwnProperty.call(opts, key)) o[key] = opts[key]; }
        o.lastLine = last[k];
        var t = P.pickLeaderLine(o);
        if (t) last[k] = t;
        return t;
      },
      lastOf: function (k) { return last[k || 'any'] || null; },
      reset: function () { last = {}; }
    };
  };

  global.JIU3D_LEADER_DIALOGUE_PACK = P;
  if (typeof global.pickNoRepeat !== 'function') global.pickNoRepeat = pickNoRepeat;
  if (typeof module !== 'undefined' && module.exports) module.exports = P;
})(typeof window !== 'undefined' ? window : globalThis);
