/* ============================================================================
   《JIU ONLINE》 관계망 200종 완전판 - 신규 히든 90종 확장 데이터 (0 크레딧, 의존성 0)
   jiu3d_rel_200_extension.js  |  VERSION 1.0.0  |  window.JIU_REL_200_EXTRA

   * 내용
     기준 110종 (work/aden-idle-rpg/REL_GRADES_102.md) 위에 얹는 신규 히든 90종.
       일반 (common)   +45  -> 100종 (50%)  개별 스탯 0, 10개 누적마다 HP +1 (최대 HP +20)
       매직 (uncommon) +27  ->  60종 (30%)  HP +2 (14) / MP +1 (13)
       희귀 (rare)     +11  ->  24종 (12%)  방 -1AC (5) / 명중 +1 (6)
       영웅 (epic)      +4  ->  10종 (5%)   공 +1
       전설 (legend)    +3  ->   6종 (3%)   공 +1·방 -1AC / 공 +1·마방 +1 / 공 +2
     합계 100 + 60 + 24 + 10 + 6 = 200종.

   * 비공개 원칙
     신규 90종은 전원 hidden. 미발성 시 이름/등급/보너스를 UI 에서 ??? 로 가린다.
     SECRET_TRIGGERS 의 secret_trigger { event, cond, tags } 는 개발/엔진 내부 전용이며
     게임 UI 에 절대 노출하지 않는다 (maskedCond(kind, achieved) 는 미발성 시 '???' 반환).

   * 보너스 키 (호스트 Jiu3dRelGrades / recalcComp 와 동일)
     atkAdd(공) · hpAdd(HP) · mpAdd(MP) · defAdd(방, +1 = AC -1) · hitAdd(명중) · mrAdd(마방)

   * 사용 예
     var ext = window.JIU_REL_200_EXTRA;
     ext.summary();                  // { total: 200, added: 90, byGrade: ... }
     ext.list('legend');             // 신규 전설 3종 이름
     ext.get('황혼의 쌍성');         // 엔트리 (mods, modsText, hidden, secret_trigger ...)
     ext.modsOf('혈맹');             // { hpAdd: 2 }
     ext.secretTrigger('혈맹');      // 개발/엔진 내부 전용
     ext.verifyAgainstBase(baseKinds); // 기존 110종과 중복 0 검증

   * 금지 준수 : 유니코드 이모지 0, 유료 호출 0, 기존 110종/기존 파일 무수정.
   ============================================================================ */
(function (root) {
  'use strict';

  var VERSION = '1.0.0';
  var SCHEMA = 'jiu3d_rel_200_extra_v1';
  var TARGET_TOTAL = 200;
  var BASE_TOTAL = 110;
  var ADDED_TOTAL = 90;
  var GRADE_ORDER = ['common', 'uncommon', 'rare', 'epic', 'legend'];
  var STAT_KEYS = ['atkAdd', 'hpAdd', 'mpAdd', 'defAdd', 'hitAdd', 'mrAdd'];
  var CONDITION_MASK = '???';

  var GRADES = {
    common: { key: 'common', name: '일반', rank: 0, color: '#cfd6e2', hex: 0xcfd6e2, pct: 50, count: 100, baseCount: 55, addedCount: 45, rule: "개별 스탯 0 · 전체 관계 10개 누적마다 HP +1 (최대 HP +20, 동일 듀오 중첩 허용)" },
    uncommon: { key: 'uncommon', name: '매직', rank: 1, color: '#5fe08a', hex: 0x5fe08a, pct: 30, count: 60, baseCount: 33, addedCount: 27, rule: "HP +2 또는 MP +1" },
    rare: { key: 'rare', name: '희귀', rank: 2, color: '#4aa2ff', hex: 0x4aa2ff, pct: 12, count: 24, baseCount: 13, addedCount: 11, rule: "방 -1AC(defAdd +1) 또는 명중 +1(hitAdd +1)" },
    epic: { key: 'epic', name: '영웅', rank: 3, color: '#ff4d57', hex: 0xff4d57, pct: 5, count: 10, baseCount: 6, addedCount: 4, rule: "공 +1(atkAdd +1)" },
    legend: { key: 'legend', name: '전설', rank: 4, color: '#c07cff', hex: 0xc07cff, pct: 3, count: 6, baseCount: 3, addedCount: 3, rule: "공 +1·방 -1AC / 공 +1·마방 +1 / 공 +2" }
  };

  var KINDS_BY_GRADE = {
    "common": [
      "옆자리 동료",
      "같은 골목 사람",
      "장터 단골",
      "대장간 이웃",
      "약초를 나눠 준 사이",
      "빵을 나눠 먹은 사이",
      "우연히 세 번 만난 사람",
      "이름만 아는 얼굴",
      "문 앞에서 마주친 사이",
      "길을 물어본 사이",
      "말을 걸지 못한 사이",
      "멍하니 같이 앉은 사이",
      "어색하게 웃는 사이",
      "같이 지각한 사이",
      "같이 물에 빠진 사이",
      "편지의 답장을 기다린 사이",
      "약속에 늦은 사이",
      "먼저 웃어 준 사이",
      "같은 줄을 서 본 사이",
      "처음 마주친 눈빛",
      "스쳐 간 얼굴",
      "소문의 주인공",
      "거짓말을 들킨 사이",
      "같이 바람을 맞은 사이",
      "한 번 빌려 간 책",
      "같은 처방을 받은 사이",
      "먼저 손 내민 사이",
      "먼저 밥값을 낸 사이",
      "도망친 닭을 같이 쫓은 사이",
      "같이 소원을 빈 사이",
      "무덤가의 술잔",
      "촛불이 꺼진 밤",
      "돌아오지 않은 약속",
      "비어 있는 자리",
      "남겨진 편지",
      "깨진 나침반",
      "종이 울린 뒤",
      "문이 잠긴 방",
      "돌아온 사람",
      "이름을 바꾼 사람",
      "닫힌 문 앞의 약속",
      "사라진 지도 조각",
      "녹슨 투구의 주인",
      "잃어버린 반지",
      "흙에 남은 이름"
    ],
    "uncommon": [
      "혈맹",
      "한솥밥을 나눈 사이",
      "거적 하나를 덮은 사이",
      "상처를 꿰맨 사이",
      "같은 사슬에 묶인 사이",
      "잿벌에서 살아 돌아온 사이",
      "같은 칼자국을 가진 사이",
      "물 한 사발을 나눈 사이",
      "같은 망토를 덮은 사이",
      "한쪽 팔을 빌려준 사이",
      "밤샘을 같이 버틴 사이",
      "병상을 지킨 사이",
      "같이 도망친 사이",
      "같이 혼난 사이",
      "혼을 나눈 사이",
      "같은 노래를 부르는 사이",
      "등불을 나눠 든 사이",
      "기도를 나눈 사이",
      "눈빛만으로 통하는 사이",
      "별명을 지어 준 사이",
      "침묵을 나눈 사이",
      "별을 읽어 준 사이",
      "지도에 없는 길을 그린 사이",
      "폭풍 전날의 술잔",
      "상처의 이야기를 나눈 사이",
      "약속의 끈을 묶은 사이",
      "진짜 이름을 부른 사이"
    ],
    "rare": [
      "성문을 함께 막은 사이",
      "다리가 무너지던 밤",
      "맹독을 반으로 나눈 사이",
      "불길 속에서 손을 놓지 않은 사이",
      "북풍을 함께 견딘 사이",
      "그림자에 숨을 나눈 사이",
      "표적을 반으로 나눈 사이",
      "맹수의 어금니를 뽑은 사이",
      "비수를 품은 동행",
      "함정을 함께 밟은 사이",
      "어둠 속의 두 그림자"
    ],
    "epic": [
      "사슬을 끊은 사이",
      "여명을 불러온 사이",
      "사신의 문을 부순 사이",
      "성검을 함께 든 사이"
    ],
    "legend": [
      "용의 심장을 나눈 사이",
      "마지막 성역을 지킨 사이",
      "황혼의 쌍성"
    ]
  };

  var MODS_BY_KIND = {
    "옆자리 동료": {},
    "같은 골목 사람": {},
    "장터 단골": {},
    "대장간 이웃": {},
    "약초를 나눠 준 사이": {},
    "빵을 나눠 먹은 사이": {},
    "우연히 세 번 만난 사람": {},
    "이름만 아는 얼굴": {},
    "문 앞에서 마주친 사이": {},
    "길을 물어본 사이": {},
    "말을 걸지 못한 사이": {},
    "멍하니 같이 앉은 사이": {},
    "어색하게 웃는 사이": {},
    "같이 지각한 사이": {},
    "같이 물에 빠진 사이": {},
    "편지의 답장을 기다린 사이": {},
    "약속에 늦은 사이": {},
    "먼저 웃어 준 사이": {},
    "같은 줄을 서 본 사이": {},
    "처음 마주친 눈빛": {},
    "스쳐 간 얼굴": {},
    "소문의 주인공": {},
    "거짓말을 들킨 사이": {},
    "같이 바람을 맞은 사이": {},
    "한 번 빌려 간 책": {},
    "같은 처방을 받은 사이": {},
    "먼저 손 내민 사이": {},
    "먼저 밥값을 낸 사이": {},
    "도망친 닭을 같이 쫓은 사이": {},
    "같이 소원을 빈 사이": {},
    "무덤가의 술잔": {},
    "촛불이 꺼진 밤": {},
    "돌아오지 않은 약속": {},
    "비어 있는 자리": {},
    "남겨진 편지": {},
    "깨진 나침반": {},
    "종이 울린 뒤": {},
    "문이 잠긴 방": {},
    "돌아온 사람": {},
    "이름을 바꾼 사람": {},
    "닫힌 문 앞의 약속": {},
    "사라진 지도 조각": {},
    "녹슨 투구의 주인": {},
    "잃어버린 반지": {},
    "흙에 남은 이름": {},
    "혈맹": {
      "hpAdd": 2
    },
    "한솥밥을 나눈 사이": {
      "hpAdd": 2
    },
    "거적 하나를 덮은 사이": {
      "hpAdd": 2
    },
    "상처를 꿰맨 사이": {
      "hpAdd": 2
    },
    "같은 사슬에 묶인 사이": {
      "hpAdd": 2
    },
    "잿벌에서 살아 돌아온 사이": {
      "hpAdd": 2
    },
    "같은 칼자국을 가진 사이": {
      "hpAdd": 2
    },
    "물 한 사발을 나눈 사이": {
      "hpAdd": 2
    },
    "같은 망토를 덮은 사이": {
      "hpAdd": 2
    },
    "한쪽 팔을 빌려준 사이": {
      "hpAdd": 2
    },
    "밤샘을 같이 버틴 사이": {
      "hpAdd": 2
    },
    "병상을 지킨 사이": {
      "hpAdd": 2
    },
    "같이 도망친 사이": {
      "hpAdd": 2
    },
    "같이 혼난 사이": {
      "hpAdd": 2
    },
    "혼을 나눈 사이": {
      "mpAdd": 1
    },
    "같은 노래를 부르는 사이": {
      "mpAdd": 1
    },
    "등불을 나눠 든 사이": {
      "mpAdd": 1
    },
    "기도를 나눈 사이": {
      "mpAdd": 1
    },
    "눈빛만으로 통하는 사이": {
      "mpAdd": 1
    },
    "별명을 지어 준 사이": {
      "mpAdd": 1
    },
    "침묵을 나눈 사이": {
      "mpAdd": 1
    },
    "별을 읽어 준 사이": {
      "mpAdd": 1
    },
    "지도에 없는 길을 그린 사이": {
      "mpAdd": 1
    },
    "폭풍 전날의 술잔": {
      "mpAdd": 1
    },
    "상처의 이야기를 나눈 사이": {
      "mpAdd": 1
    },
    "약속의 끈을 묶은 사이": {
      "mpAdd": 1
    },
    "진짜 이름을 부른 사이": {
      "mpAdd": 1
    },
    "성문을 함께 막은 사이": {
      "defAdd": 1
    },
    "다리가 무너지던 밤": {
      "defAdd": 1
    },
    "맹독을 반으로 나눈 사이": {
      "defAdd": 1
    },
    "불길 속에서 손을 놓지 않은 사이": {
      "defAdd": 1
    },
    "북풍을 함께 견딘 사이": {
      "defAdd": 1
    },
    "그림자에 숨을 나눈 사이": {
      "hitAdd": 1
    },
    "표적을 반으로 나눈 사이": {
      "hitAdd": 1
    },
    "맹수의 어금니를 뽑은 사이": {
      "hitAdd": 1
    },
    "비수를 품은 동행": {
      "hitAdd": 1
    },
    "함정을 함께 밟은 사이": {
      "hitAdd": 1
    },
    "어둠 속의 두 그림자": {
      "hitAdd": 1
    },
    "사슬을 끊은 사이": {
      "atkAdd": 1
    },
    "여명을 불러온 사이": {
      "atkAdd": 1
    },
    "사신의 문을 부순 사이": {
      "atkAdd": 1
    },
    "성검을 함께 든 사이": {
      "atkAdd": 1
    },
    "용의 심장을 나눈 사이": {
      "atkAdd": 2
    },
    "마지막 성역을 지킨 사이": {
      "atkAdd": 1,
      "defAdd": 1
    },
    "황혼의 쌍성": {
      "atkAdd": 1,
      "mrAdd": 1
    }
  };

  var SECRET_TRIGGERS = {
    "옆자리 동료": {
      "event": "common_seat_neighbor",
      "cond": "여관방 식탁에서 옆자리에 나란히 앉았을 때",
      "tags": [
        "inn"
      ]
    },
    "같은 골목 사람": {
      "event": "common_same_alley",
      "cond": "같은 골목에서 마주쳐 인사를 나눴을 때",
      "tags": [
        "town"
      ]
    },
    "장터 단골": {
      "event": "common_market_regular",
      "cond": "장터에서 같은 노점을 세 번 이상 찾았을 때",
      "tags": [
        "town"
      ]
    },
    "대장간 이웃": {
      "event": "common_smith_neighbor",
      "cond": "대장간에서 장비를 고치며 옆자리에 서 있었을 때",
      "tags": [
        "town"
      ]
    },
    "약초를 나눠 준 사이": {
      "event": "common_share_herb",
      "cond": "채집한 약초를 반으로 나눠 줬을 때",
      "tags": [
        "item"
      ]
    },
    "빵을 나눠 먹은 사이": {
      "event": "common_share_bread",
      "cond": "식량이 부족한 날 빵 한 덩이를 나눠 먹었을 때",
      "tags": [
        "meal"
      ]
    },
    "우연히 세 번 만난 사람": {
      "event": "common_three_meetings",
      "cond": "원정지에서 우연히 세 번 마주쳤을 때",
      "tags": [
        "chance"
      ]
    },
    "이름만 아는 얼굴": {
      "event": "common_name_only",
      "cond": "서로의 이름만 알고 지나쳤을 때",
      "tags": [
        "chance"
      ]
    },
    "문 앞에서 마주친 사이": {
      "event": "common_door_meet",
      "cond": "여관방 문 앞에서 동시에 마주쳤을 때",
      "tags": [
        "inn"
      ]
    },
    "길을 물어본 사이": {
      "event": "common_ask_way",
      "cond": "지도를 들고 길을 물어본 적이 있을 때",
      "tags": [
        "chance"
      ]
    },
    "말을 걸지 못한 사이": {
      "event": "common_too_shy",
      "cond": "같은 방에 있으면서 말을 걸지 못했을 때",
      "tags": [
        "quiet"
      ]
    },
    "멍하니 같이 앉은 사이": {
      "event": "common_idle_sit",
      "cond": "아무것도 안 하고 나란히 멍하니 앉아 있었을 때",
      "tags": [
        "quiet"
      ]
    },
    "어색하게 웃는 사이": {
      "event": "common_awkward_smile",
      "cond": "마주칠 때마다 어색하게 웃어 넘겼을 때",
      "tags": [
        "comic"
      ]
    },
    "같이 지각한 사이": {
      "event": "common_late_together",
      "cond": "같은 약속에 나란히 지각했을 때",
      "tags": [
        "comic"
      ]
    },
    "같이 물에 빠진 사이": {
      "event": "common_fell_water",
      "cond": "얕은 물에서 둘 다 미끄러져 빠졌을 때",
      "tags": [
        "comic"
      ]
    },
    "편지의 답장을 기다린 사이": {
      "event": "common_wait_reply",
      "cond": "보낸 편지의 답장을 함께 기다렸을 때",
      "tags": [
        "letter"
      ]
    },
    "약속에 늦은 사이": {
      "event": "common_late_promise",
      "cond": "서로를 기다리다 약속 시간을 넘겼을 때",
      "tags": [
        "promise"
      ]
    },
    "먼저 웃어 준 사이": {
      "event": "common_first_smile",
      "cond": "먼저 다가가 웃어 준 적이 있을 때",
      "tags": [
        "bond"
      ]
    },
    "같은 줄을 서 본 사이": {
      "event": "common_same_queue",
      "cond": "같은 대기 줄에 나란히 섰을 때",
      "tags": [
        "town"
      ]
    },
    "처음 마주친 눈빛": {
      "event": "common_first_glance",
      "cond": "처음 만난 순간 눈이 마주쳤을 때",
      "tags": [
        "chance"
      ]
    },
    "스쳐 간 얼굴": {
      "event": "common_pass_by",
      "cond": "원정지에서 스쳐 지나가기만 했을 때",
      "tags": [
        "chance"
      ]
    },
    "소문의 주인공": {
      "event": "common_rumor_subject",
      "cond": "여관방 소문의 주인공이 서로일 때",
      "tags": [
        "rumor"
      ]
    },
    "거짓말을 들킨 사이": {
      "event": "common_caught_lie",
      "cond": "사소한 거짓말을 서로에게 들켰을 때",
      "tags": [
        "comic"
      ]
    },
    "같이 바람을 맞은 사이": {
      "event": "common_caught_wind",
      "cond": "맑은 날 갑자기 바람을 같이 맞았을 때",
      "tags": [
        "weather"
      ]
    },
    "한 번 빌려 간 책": {
      "event": "common_borrowed_book",
      "cond": "책 한 권을 빌려 주고 돌려받았을 때",
      "tags": [
        "item"
      ]
    },
    "같은 처방을 받은 사이": {
      "event": "common_same_recipe",
      "cond": "약방에서 같은 처방을 받았을 때",
      "tags": [
        "town"
      ]
    },
    "먼저 손 내민 사이": {
      "event": "common_first_hand",
      "cond": "넘어진 상대에게 먼저 손을 내밀었을 때",
      "tags": [
        "bond"
      ]
    },
    "먼저 밥값을 낸 사이": {
      "event": "common_first_treat",
      "cond": "여관 식당에서 먼저 밥값을 냈을 때",
      "tags": [
        "meal"
      ]
    },
    "도망친 닭을 같이 쫓은 사이": {
      "event": "common_chase_chicken",
      "cond": "마을에서 도망친 닭을 둘이 같이 쫓았을 때",
      "tags": [
        "comic",
        "town"
      ]
    },
    "같이 소원을 빈 사이": {
      "event": "common_make_wish",
      "cond": "같은 샘가에서 나란히 소원을 빌었을 때",
      "tags": [
        "quiet"
      ]
    },
    "무덤가의 술잔": {
      "event": "common_grave_toast",
      "cond": "전몰한 동료의 무덤가에서 술잔을 나눴을 때",
      "tags": [
        "death",
        "toast"
      ]
    },
    "촛불이 꺼진 밤": {
      "event": "common_candle_out",
      "cond": "여관방 촛불이 꺼진 어둠 속에서 서로의 숨소리를 들었을 때",
      "tags": [
        "night",
        "inn"
      ]
    },
    "돌아오지 않은 약속": {
      "event": "common_unkept_promise",
      "cond": "약속한 자리가 비어 있어도 기다린 적이 있을 때",
      "tags": [
        "promise"
      ]
    },
    "비어 있는 자리": {
      "event": "common_empty_seat",
      "cond": "식탁의 빈자리가 서로에게 남아 있었을 때",
      "tags": [
        "loss"
      ]
    },
    "남겨진 편지": {
      "event": "common_left_letter",
      "cond": "떠난 동료가 남기고 간 편지를 함께 읽었을 때",
      "tags": [
        "letter",
        "loss"
      ]
    },
    "깨진 나침반": {
      "event": "common_broken_compass",
      "cond": "깨진 나침반 하나를 나눠 들고 길을 찾았을 때",
      "tags": [
        "item",
        "explore"
      ]
    },
    "종이 울린 뒤": {
      "event": "common_after_bell",
      "cond": "마을 종이 울린 뒤에도 함께 남아 있었을 때",
      "tags": [
        "town"
      ]
    },
    "문이 잠긴 방": {
      "event": "common_locked_room",
      "cond": "문이 잠긴 방에서 둘이 하룻밤을 보냈을 때",
      "tags": [
        "inn"
      ]
    },
    "돌아온 사람": {
      "event": "common_returned_one",
      "cond": "사라졌던 동료가 살아 돌아와 서로를 확인했을 때",
      "tags": [
        "loss",
        "return"
      ]
    },
    "이름을 바꾼 사람": {
      "event": "common_renamed_one",
      "cond": "이름을 바꾸고 새로 태어난 동료와 마주했을 때",
      "tags": [
        "name"
      ]
    },
    "닫힌 문 앞의 약속": {
      "event": "common_door_promise",
      "cond": "출입이 막힌 문 앞에서 다음에 함께 열기로 약속했을 때",
      "tags": [
        "promise"
      ]
    },
    "사라진 지도 조각": {
      "event": "common_lost_map_piece",
      "cond": "찢어진 지도 조각을 서로 맞춰 본 적이 있을 때",
      "tags": [
        "map"
      ]
    },
    "녹슨 투구의 주인": {
      "event": "common_rusty_helm",
      "cond": "녹슨 투구를 주워 서로의 주인을 찾아줬을 때",
      "tags": [
        "item"
      ]
    },
    "잃어버린 반지": {
      "event": "common_lost_ring",
      "cond": "잃어버린 반지를 둘이 같이 찾아냈을 때",
      "tags": [
        "item"
      ]
    },
    "흙에 남은 이름": {
      "event": "common_name_in_dirt",
      "cond": "마른 땅에 서로의 이름을 나란히 적어 봤을 때",
      "tags": [
        "quiet"
      ]
    },
    "혈맹": {
      "event": "magic_blood_oath",
      "cond": "서로의 피를 나눠 마시는 맹세를 했을 때",
      "tags": [
        "oath",
        "bond"
      ]
    },
    "한솥밥을 나눈 사이": {
      "event": "magic_share_pot",
      "cond": "여관방에서 같은 솥밥을 나눠 먹었을 때",
      "tags": [
        "meal",
        "inn"
      ]
    },
    "거적 하나를 덮은 사이": {
      "event": "magic_share_blanket",
      "cond": "추운 밤 거적 하나를 나눠 덮고 잤을 때",
      "tags": [
        "rest",
        "inn"
      ]
    },
    "상처를 꿰맨 사이": {
      "event": "magic_stitch_wound",
      "cond": "서로의 상처를 직접 꿰매 주었을 때",
      "tags": [
        "heal",
        "care"
      ]
    },
    "같은 사슬에 묶인 사이": {
      "event": "magic_bound_together",
      "cond": "같은 포로 사슬에 묶여 하룻밤을 보냈을 때",
      "tags": [
        "captive",
        "bond"
      ]
    },
    "잿벌에서 살아 돌아온 사이": {
      "event": "magic_ashfield_return",
      "cond": "잿빛 지하묘지 원정에서 둘만 살아 돌아왔을 때",
      "tags": [
        "expedition",
        "survive"
      ]
    },
    "같은 칼자국을 가진 사이": {
      "event": "magic_same_scar",
      "cond": "같은 원정에서 같은 자리에 부상을 입었을 때",
      "tags": [
        "injury",
        "bond"
      ]
    },
    "물 한 사발을 나눈 사이": {
      "event": "magic_share_water",
      "cond": "물이 떨어진 원정에서 마지막 물 한 사발을 나눴을 때",
      "tags": [
        "expedition",
        "share"
      ]
    },
    "같은 망토를 덮은 사이": {
      "event": "magic_share_cloak",
      "cond": "비 오는 밤 망토 하나를 함께 뒤집어썼을 때",
      "tags": [
        "rain",
        "rest"
      ]
    },
    "한쪽 팔을 빌려준 사이": {
      "event": "magic_lend_arm",
      "cond": "부상 입은 동료를 업고 귀환한 적이 있을 때",
      "tags": [
        "rescue",
        "expedition"
      ]
    },
    "밤샘을 같이 버틴 사이": {
      "event": "magic_all_nighter",
      "cond": "여관방 경계를 둘이 밤새 함께 섰을 때",
      "tags": [
        "watch",
        "inn"
      ]
    },
    "병상을 지킨 사이": {
      "event": "magic_bedside_vigil",
      "cond": "부상으로 누운 동료의 병상을 지켜 간병했을 때",
      "tags": [
        "care",
        "injury"
      ]
    },
    "같이 도망친 사이": {
      "event": "magic_flee_together",
      "cond": "추격을 받던 중 둘이 함께 도망쳐 살아남았을 때",
      "tags": [
        "escape",
        "survive"
      ]
    },
    "같이 혼난 사이": {
      "event": "magic_scolded_together",
      "cond": "같은 실수로 나란히 혼이 났을 때",
      "tags": [
        "inn",
        "comic"
      ]
    },
    "혼을 나눈 사이": {
      "event": "magic_share_soul",
      "cond": "서로의 혼 일부를 나눠 마법을 나눠 썼을 때",
      "tags": [
        "soul",
        "magic"
      ]
    },
    "같은 노래를 부르는 사이": {
      "event": "magic_sing_together",
      "cond": "여관 불가에서 같은 노래를 함께 불렀을 때",
      "tags": [
        "song",
        "inn"
      ]
    },
    "등불을 나눠 든 사이": {
      "event": "magic_share_lamp",
      "cond": "어둠 원정에서 등불 하나를 번갈아 들었을 때",
      "tags": [
        "light",
        "expedition"
      ]
    },
    "기도를 나눈 사이": {
      "event": "magic_share_prayer",
      "cond": "전투 전 같은 기도를 함께 올렸을 때",
      "tags": [
        "prayer",
        "faith"
      ]
    },
    "눈빛만으로 통하는 사이": {
      "event": "magic_silent_understanding",
      "cond": "말 없이도 같은 적을 동시에 노렸을 때",
      "tags": [
        "combat",
        "trust"
      ]
    },
    "별명을 지어 준 사이": {
      "event": "magic_give_nickname",
      "cond": "서로에게 별명을 지어 불렀을 때",
      "tags": [
        "play",
        "bond"
      ]
    },
    "침묵을 나눈 사이": {
      "event": "magic_share_silence",
      "cond": "아무 말 없이 밤하늘을 함께 바라봤을 때",
      "tags": [
        "quiet",
        "bond"
      ]
    },
    "별을 읽어 준 사이": {
      "event": "magic_read_stars",
      "cond": "한쪽이 밤하늘의 별자리를 읽어 주었을 때",
      "tags": [
        "star",
        "lore"
      ]
    },
    "지도에 없는 길을 그린 사이": {
      "event": "magic_draw_path",
      "cond": "둘이 지도에 없는 지름길을 찾아냈을 때",
      "tags": [
        "explore",
        "map"
      ]
    },
    "폭풍 전날의 술잔": {
      "event": "magic_storm_toast",
      "cond": "폭풍 전날 밤 술잔을 부딪치며 내일을 약속했을 때",
      "tags": [
        "toast",
        "calm"
      ]
    },
    "상처의 이야기를 나눈 사이": {
      "event": "magic_share_story",
      "cond": "서로의 과거를 처음으로 이야기했을 때",
      "tags": [
        "story",
        "trust"
      ]
    },
    "약속의 끈을 묶은 사이": {
      "event": "magic_tie_cord",
      "cond": "출정 전 손목에 같은 약속의 끈을 묶었을 때",
      "tags": [
        "oath",
        "bond"
      ]
    },
    "진짜 이름을 부른 사이": {
      "event": "magic_true_name",
      "cond": "서로의 진짜 이름을 처음 불러 주었을 때",
      "tags": [
        "name",
        "trust"
      ]
    },
    "성문을 함께 막은 사이": {
      "event": "rare_hold_gate",
      "cond": "성역 방어전에서 성문이 무너지기 직전까지 둘이 함께 버텼을 때",
      "tags": [
        "defense",
        "bond"
      ]
    },
    "다리가 무너지던 밤": {
      "event": "rare_bridge_collapse",
      "cond": "무너지는 다리 위에서 서로를 붙잡고 건너왔을 때",
      "tags": [
        "escape",
        "bond"
      ]
    },
    "맹독을 반으로 나눈 사이": {
      "event": "rare_split_poison",
      "cond": "독이 든 물약 한 병을 반으로 나눠 마시고 둘 다 살아남았을 때",
      "tags": [
        "poison",
        "survive"
      ]
    },
    "불길 속에서 손을 놓지 않은 사이": {
      "event": "rare_fire_hold",
      "cond": "불길 지대에서 서로의 손을 놓지 않고 빠져나왔을 때",
      "tags": [
        "fire",
        "escape"
      ]
    },
    "북풍을 함께 견딘 사이": {
      "event": "rare_blizzard_endure",
      "cond": "설원에서 둘이 같은 밤을 함께 견뎌냈을 때",
      "tags": [
        "cold",
        "survive"
      ]
    },
    "그림자에 숨을 나눈 사이": {
      "event": "rare_shadow_stealth",
      "cond": "어둠 지대 잠행에서 서로의 숨을 맞추고 적을 지나쳤을 때",
      "tags": [
        "stealth",
        "dark"
      ]
    },
    "표적을 반으로 나눈 사이": {
      "event": "rare_split_target",
      "cond": "같은 적에게 마지막 일격을 번갈아 넣어 함께 처치했을 때",
      "tags": [
        "combat",
        "aim"
      ]
    },
    "맹수의 어금니를 뽑은 사이": {
      "event": "rare_break_fang",
      "cond": "맹수형 보스의 약점인 어금니를 둘이 협공으로 부쉈을 때",
      "tags": [
        "boss",
        "aim"
      ]
    },
    "비수를 품은 동행": {
      "event": "rare_hidden_dagger",
      "cond": "배신의 기미를 보인 동료를 죽이지 않고 살려 두었을 때",
      "tags": [
        "betrayal",
        "mercy"
      ]
    },
    "함정을 함께 밟은 사이": {
      "event": "rare_trap_together",
      "cond": "지하묘지의 함정을 둘이 동시에 밟고 둘 다 살아 나왔을 때",
      "tags": [
        "trap",
        "survive"
      ]
    },
    "어둠 속의 두 그림자": {
      "event": "rare_dark_pair",
      "cond": "빛이 없는 구역에서 둘만 남아 적진을 통과했을 때",
      "tags": [
        "stealth",
        "dark"
      ]
    },
    "사슬을 끊은 사이": {
      "event": "epic_break_chains",
      "cond": "포로가 된 두 사람이 함께 사슬을 끊고 탈출했을 때",
      "tags": [
        "escape",
        "bond"
      ]
    },
    "여명을 불러온 사이": {
      "event": "epic_bring_dawn",
      "cond": "심연의 밤을 끝까지 버텨 동이 트는 순간까지 함께 살아남았을 때",
      "tags": [
        "survive",
        "dawn"
      ]
    },
    "사신의 문을 부순 사이": {
      "event": "epic_break_reaper_gate",
      "cond": "전몰 직전의 동료를 전투 중에 되살려 함께 사신의 문을 부쉈을 때",
      "tags": [
        "revive",
        "boss"
      ]
    },
    "성검을 함께 든 사이": {
      "event": "epic_dual_holy_blade",
      "cond": "성검 유물 두 자루를 나눠 들고 같은 보스를 함께 베었을 때",
      "tags": [
        "relic",
        "boss"
      ]
    },
    "용의 심장을 나눈 사이": {
      "event": "legend_share_dragon_heart",
      "cond": "최상위 보스(사멸의 기사)를 함께 처치하고 마지막 일격과 전리품을 나눴을 때",
      "tags": [
        "boss",
        "bond",
        "legend"
      ]
    },
    "마지막 성역을 지킨 사이": {
      "event": "legend_last_sanctuary",
      "cond": "성역 방어전에서 둘만 남아 마지막 물결을 막아냈을 때",
      "tags": [
        "defense",
        "bond",
        "legend"
      ]
    },
    "황혼의 쌍성": {
      "event": "legend_twin_stars",
      "cond": "같은 날 황혼에 두 사람이 각자 별자리 각성을 완성했을 때",
      "tags": [
        "awakening",
        "fate",
        "legend"
      ]
    }
  };

  var ENTRIES = [
    {"kind": "옆자리 동료", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_seat_neighbor", "cond": "여관방 식탁에서 옆자리에 나란히 앉았을 때", "tags": ["inn"]}},
    {"kind": "같은 골목 사람", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_same_alley", "cond": "같은 골목에서 마주쳐 인사를 나눴을 때", "tags": ["town"]}},
    {"kind": "장터 단골", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_market_regular", "cond": "장터에서 같은 노점을 세 번 이상 찾았을 때", "tags": ["town"]}},
    {"kind": "대장간 이웃", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_smith_neighbor", "cond": "대장간에서 장비를 고치며 옆자리에 서 있었을 때", "tags": ["town"]}},
    {"kind": "약초를 나눠 준 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_share_herb", "cond": "채집한 약초를 반으로 나눠 줬을 때", "tags": ["item"]}},
    {"kind": "빵을 나눠 먹은 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_share_bread", "cond": "식량이 부족한 날 빵 한 덩이를 나눠 먹었을 때", "tags": ["meal"]}},
    {"kind": "우연히 세 번 만난 사람", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_three_meetings", "cond": "원정지에서 우연히 세 번 마주쳤을 때", "tags": ["chance"]}},
    {"kind": "이름만 아는 얼굴", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_name_only", "cond": "서로의 이름만 알고 지나쳤을 때", "tags": ["chance"]}},
    {"kind": "문 앞에서 마주친 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_door_meet", "cond": "여관방 문 앞에서 동시에 마주쳤을 때", "tags": ["inn"]}},
    {"kind": "길을 물어본 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_ask_way", "cond": "지도를 들고 길을 물어본 적이 있을 때", "tags": ["chance"]}},
    {"kind": "말을 걸지 못한 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_too_shy", "cond": "같은 방에 있으면서 말을 걸지 못했을 때", "tags": ["quiet"]}},
    {"kind": "멍하니 같이 앉은 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_idle_sit", "cond": "아무것도 안 하고 나란히 멍하니 앉아 있었을 때", "tags": ["quiet"]}},
    {"kind": "어색하게 웃는 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_awkward_smile", "cond": "마주칠 때마다 어색하게 웃어 넘겼을 때", "tags": ["comic"]}},
    {"kind": "같이 지각한 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_late_together", "cond": "같은 약속에 나란히 지각했을 때", "tags": ["comic"]}},
    {"kind": "같이 물에 빠진 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_fell_water", "cond": "얕은 물에서 둘 다 미끄러져 빠졌을 때", "tags": ["comic"]}},
    {"kind": "편지의 답장을 기다린 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_wait_reply", "cond": "보낸 편지의 답장을 함께 기다렸을 때", "tags": ["letter"]}},
    {"kind": "약속에 늦은 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_late_promise", "cond": "서로를 기다리다 약속 시간을 넘겼을 때", "tags": ["promise"]}},
    {"kind": "먼저 웃어 준 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_first_smile", "cond": "먼저 다가가 웃어 준 적이 있을 때", "tags": ["bond"]}},
    {"kind": "같은 줄을 서 본 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_same_queue", "cond": "같은 대기 줄에 나란히 섰을 때", "tags": ["town"]}},
    {"kind": "처음 마주친 눈빛", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_first_glance", "cond": "처음 만난 순간 눈이 마주쳤을 때", "tags": ["chance"]}},
    {"kind": "스쳐 간 얼굴", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_pass_by", "cond": "원정지에서 스쳐 지나가기만 했을 때", "tags": ["chance"]}},
    {"kind": "소문의 주인공", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_rumor_subject", "cond": "여관방 소문의 주인공이 서로일 때", "tags": ["rumor"]}},
    {"kind": "거짓말을 들킨 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_caught_lie", "cond": "사소한 거짓말을 서로에게 들켰을 때", "tags": ["comic"]}},
    {"kind": "같이 바람을 맞은 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_caught_wind", "cond": "맑은 날 갑자기 바람을 같이 맞았을 때", "tags": ["weather"]}},
    {"kind": "한 번 빌려 간 책", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_borrowed_book", "cond": "책 한 권을 빌려 주고 돌려받았을 때", "tags": ["item"]}},
    {"kind": "같은 처방을 받은 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_same_recipe", "cond": "약방에서 같은 처방을 받았을 때", "tags": ["town"]}},
    {"kind": "먼저 손 내민 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_first_hand", "cond": "넘어진 상대에게 먼저 손을 내밀었을 때", "tags": ["bond"]}},
    {"kind": "먼저 밥값을 낸 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_first_treat", "cond": "여관 식당에서 먼저 밥값을 냈을 때", "tags": ["meal"]}},
    {"kind": "도망친 닭을 같이 쫓은 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_chase_chicken", "cond": "마을에서 도망친 닭을 둘이 같이 쫓았을 때", "tags": ["comic", "town"]}},
    {"kind": "같이 소원을 빈 사이", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_make_wish", "cond": "같은 샘가에서 나란히 소원을 빌었을 때", "tags": ["quiet"]}},
    {"kind": "무덤가의 술잔", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_grave_toast", "cond": "전몰한 동료의 무덤가에서 술잔을 나눴을 때", "tags": ["death", "toast"]}},
    {"kind": "촛불이 꺼진 밤", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_candle_out", "cond": "여관방 촛불이 꺼진 어둠 속에서 서로의 숨소리를 들었을 때", "tags": ["night", "inn"]}},
    {"kind": "돌아오지 않은 약속", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_unkept_promise", "cond": "약속한 자리가 비어 있어도 기다린 적이 있을 때", "tags": ["promise"]}},
    {"kind": "비어 있는 자리", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_empty_seat", "cond": "식탁의 빈자리가 서로에게 남아 있었을 때", "tags": ["loss"]}},
    {"kind": "남겨진 편지", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_left_letter", "cond": "떠난 동료가 남기고 간 편지를 함께 읽었을 때", "tags": ["letter", "loss"]}},
    {"kind": "깨진 나침반", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_broken_compass", "cond": "깨진 나침반 하나를 나눠 들고 길을 찾았을 때", "tags": ["item", "explore"]}},
    {"kind": "종이 울린 뒤", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_after_bell", "cond": "마을 종이 울린 뒤에도 함께 남아 있었을 때", "tags": ["town"]}},
    {"kind": "문이 잠긴 방", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_locked_room", "cond": "문이 잠긴 방에서 둘이 하룻밤을 보냈을 때", "tags": ["inn"]}},
    {"kind": "돌아온 사람", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_returned_one", "cond": "사라졌던 동료가 살아 돌아와 서로를 확인했을 때", "tags": ["loss", "return"]}},
    {"kind": "이름을 바꾼 사람", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_renamed_one", "cond": "이름을 바꾸고 새로 태어난 동료와 마주했을 때", "tags": ["name"]}},
    {"kind": "닫힌 문 앞의 약속", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_door_promise", "cond": "출입이 막힌 문 앞에서 다음에 함께 열기로 약속했을 때", "tags": ["promise"]}},
    {"kind": "사라진 지도 조각", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_lost_map_piece", "cond": "찢어진 지도 조각을 서로 맞춰 본 적이 있을 때", "tags": ["map"]}},
    {"kind": "녹슨 투구의 주인", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_rusty_helm", "cond": "녹슨 투구를 주워 서로의 주인을 찾아줬을 때", "tags": ["item"]}},
    {"kind": "잃어버린 반지", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_lost_ring", "cond": "잃어버린 반지를 둘이 같이 찾아냈을 때", "tags": ["item"]}},
    {"kind": "흙에 남은 이름", "grade": "common", "gradeName": "일반", "color": "#cfd6e2", "rank": 0, "hidden": true, "mods": {}, "modsText": "", "desc": "개별 스탯 0 · 관계 10개 누적마다 HP +1", "secret_trigger": {"event": "common_name_in_dirt", "cond": "마른 땅에 서로의 이름을 나란히 적어 봤을 때", "tags": ["quiet"]}},
    {"kind": "혈맹", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_blood_oath", "cond": "서로의 피를 나눠 마시는 맹세를 했을 때", "tags": ["oath", "bond"]}},
    {"kind": "한솥밥을 나눈 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_share_pot", "cond": "여관방에서 같은 솥밥을 나눠 먹었을 때", "tags": ["meal", "inn"]}},
    {"kind": "거적 하나를 덮은 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_share_blanket", "cond": "추운 밤 거적 하나를 나눠 덮고 잤을 때", "tags": ["rest", "inn"]}},
    {"kind": "상처를 꿰맨 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_stitch_wound", "cond": "서로의 상처를 직접 꿰매 주었을 때", "tags": ["heal", "care"]}},
    {"kind": "같은 사슬에 묶인 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_bound_together", "cond": "같은 포로 사슬에 묶여 하룻밤을 보냈을 때", "tags": ["captive", "bond"]}},
    {"kind": "잿벌에서 살아 돌아온 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_ashfield_return", "cond": "잿빛 지하묘지 원정에서 둘만 살아 돌아왔을 때", "tags": ["expedition", "survive"]}},
    {"kind": "같은 칼자국을 가진 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_same_scar", "cond": "같은 원정에서 같은 자리에 부상을 입었을 때", "tags": ["injury", "bond"]}},
    {"kind": "물 한 사발을 나눈 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_share_water", "cond": "물이 떨어진 원정에서 마지막 물 한 사발을 나눴을 때", "tags": ["expedition", "share"]}},
    {"kind": "같은 망토를 덮은 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_share_cloak", "cond": "비 오는 밤 망토 하나를 함께 뒤집어썼을 때", "tags": ["rain", "rest"]}},
    {"kind": "한쪽 팔을 빌려준 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_lend_arm", "cond": "부상 입은 동료를 업고 귀환한 적이 있을 때", "tags": ["rescue", "expedition"]}},
    {"kind": "밤샘을 같이 버틴 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_all_nighter", "cond": "여관방 경계를 둘이 밤새 함께 섰을 때", "tags": ["watch", "inn"]}},
    {"kind": "병상을 지킨 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_bedside_vigil", "cond": "부상으로 누운 동료의 병상을 지켜 간병했을 때", "tags": ["care", "injury"]}},
    {"kind": "같이 도망친 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_flee_together", "cond": "추격을 받던 중 둘이 함께 도망쳐 살아남았을 때", "tags": ["escape", "survive"]}},
    {"kind": "같이 혼난 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"hpAdd": 2}, "modsText": "HP +2", "desc": "HP +2", "secret_trigger": {"event": "magic_scolded_together", "cond": "같은 실수로 나란히 혼이 났을 때", "tags": ["inn", "comic"]}},
    {"kind": "혼을 나눈 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_share_soul", "cond": "서로의 혼 일부를 나눠 마법을 나눠 썼을 때", "tags": ["soul", "magic"]}},
    {"kind": "같은 노래를 부르는 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_sing_together", "cond": "여관 불가에서 같은 노래를 함께 불렀을 때", "tags": ["song", "inn"]}},
    {"kind": "등불을 나눠 든 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_share_lamp", "cond": "어둠 원정에서 등불 하나를 번갈아 들었을 때", "tags": ["light", "expedition"]}},
    {"kind": "기도를 나눈 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_share_prayer", "cond": "전투 전 같은 기도를 함께 올렸을 때", "tags": ["prayer", "faith"]}},
    {"kind": "눈빛만으로 통하는 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_silent_understanding", "cond": "말 없이도 같은 적을 동시에 노렸을 때", "tags": ["combat", "trust"]}},
    {"kind": "별명을 지어 준 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_give_nickname", "cond": "서로에게 별명을 지어 불렀을 때", "tags": ["play", "bond"]}},
    {"kind": "침묵을 나눈 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_share_silence", "cond": "아무 말 없이 밤하늘을 함께 바라봤을 때", "tags": ["quiet", "bond"]}},
    {"kind": "별을 읽어 준 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_read_stars", "cond": "한쪽이 밤하늘의 별자리를 읽어 주었을 때", "tags": ["star", "lore"]}},
    {"kind": "지도에 없는 길을 그린 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_draw_path", "cond": "둘이 지도에 없는 지름길을 찾아냈을 때", "tags": ["explore", "map"]}},
    {"kind": "폭풍 전날의 술잔", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_storm_toast", "cond": "폭풍 전날 밤 술잔을 부딪치며 내일을 약속했을 때", "tags": ["toast", "calm"]}},
    {"kind": "상처의 이야기를 나눈 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_share_story", "cond": "서로의 과거를 처음으로 이야기했을 때", "tags": ["story", "trust"]}},
    {"kind": "약속의 끈을 묶은 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_tie_cord", "cond": "출정 전 손목에 같은 약속의 끈을 묶었을 때", "tags": ["oath", "bond"]}},
    {"kind": "진짜 이름을 부른 사이", "grade": "uncommon", "gradeName": "매직", "color": "#5fe08a", "rank": 1, "hidden": true, "mods": {"mpAdd": 1}, "modsText": "MP +1", "desc": "MP +1", "secret_trigger": {"event": "magic_true_name", "cond": "서로의 진짜 이름을 처음 불러 주었을 때", "tags": ["name", "trust"]}},
    {"kind": "성문을 함께 막은 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"defAdd": 1}, "modsText": "방 -1AC", "desc": "방 -1AC", "secret_trigger": {"event": "rare_hold_gate", "cond": "성역 방어전에서 성문이 무너지기 직전까지 둘이 함께 버텼을 때", "tags": ["defense", "bond"]}},
    {"kind": "다리가 무너지던 밤", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"defAdd": 1}, "modsText": "방 -1AC", "desc": "방 -1AC", "secret_trigger": {"event": "rare_bridge_collapse", "cond": "무너지는 다리 위에서 서로를 붙잡고 건너왔을 때", "tags": ["escape", "bond"]}},
    {"kind": "맹독을 반으로 나눈 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"defAdd": 1}, "modsText": "방 -1AC", "desc": "방 -1AC", "secret_trigger": {"event": "rare_split_poison", "cond": "독이 든 물약 한 병을 반으로 나눠 마시고 둘 다 살아남았을 때", "tags": ["poison", "survive"]}},
    {"kind": "불길 속에서 손을 놓지 않은 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"defAdd": 1}, "modsText": "방 -1AC", "desc": "방 -1AC", "secret_trigger": {"event": "rare_fire_hold", "cond": "불길 지대에서 서로의 손을 놓지 않고 빠져나왔을 때", "tags": ["fire", "escape"]}},
    {"kind": "북풍을 함께 견딘 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"defAdd": 1}, "modsText": "방 -1AC", "desc": "방 -1AC", "secret_trigger": {"event": "rare_blizzard_endure", "cond": "설원에서 둘이 같은 밤을 함께 견뎌냈을 때", "tags": ["cold", "survive"]}},
    {"kind": "그림자에 숨을 나눈 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"hitAdd": 1}, "modsText": "명중 +1", "desc": "명중 +1", "secret_trigger": {"event": "rare_shadow_stealth", "cond": "어둠 지대 잠행에서 서로의 숨을 맞추고 적을 지나쳤을 때", "tags": ["stealth", "dark"]}},
    {"kind": "표적을 반으로 나눈 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"hitAdd": 1}, "modsText": "명중 +1", "desc": "명중 +1", "secret_trigger": {"event": "rare_split_target", "cond": "같은 적에게 마지막 일격을 번갈아 넣어 함께 처치했을 때", "tags": ["combat", "aim"]}},
    {"kind": "맹수의 어금니를 뽑은 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"hitAdd": 1}, "modsText": "명중 +1", "desc": "명중 +1", "secret_trigger": {"event": "rare_break_fang", "cond": "맹수형 보스의 약점인 어금니를 둘이 협공으로 부쉈을 때", "tags": ["boss", "aim"]}},
    {"kind": "비수를 품은 동행", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"hitAdd": 1}, "modsText": "명중 +1", "desc": "명중 +1", "secret_trigger": {"event": "rare_hidden_dagger", "cond": "배신의 기미를 보인 동료를 죽이지 않고 살려 두었을 때", "tags": ["betrayal", "mercy"]}},
    {"kind": "함정을 함께 밟은 사이", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"hitAdd": 1}, "modsText": "명중 +1", "desc": "명중 +1", "secret_trigger": {"event": "rare_trap_together", "cond": "지하묘지의 함정을 둘이 동시에 밟고 둘 다 살아 나왔을 때", "tags": ["trap", "survive"]}},
    {"kind": "어둠 속의 두 그림자", "grade": "rare", "gradeName": "희귀", "color": "#4aa2ff", "rank": 2, "hidden": true, "mods": {"hitAdd": 1}, "modsText": "명중 +1", "desc": "명중 +1", "secret_trigger": {"event": "rare_dark_pair", "cond": "빛이 없는 구역에서 둘만 남아 적진을 통과했을 때", "tags": ["stealth", "dark"]}},
    {"kind": "사슬을 끊은 사이", "grade": "epic", "gradeName": "영웅", "color": "#ff4d57", "rank": 3, "hidden": true, "mods": {"atkAdd": 1}, "modsText": "공 +1", "desc": "공 +1", "secret_trigger": {"event": "epic_break_chains", "cond": "포로가 된 두 사람이 함께 사슬을 끊고 탈출했을 때", "tags": ["escape", "bond"]}},
    {"kind": "여명을 불러온 사이", "grade": "epic", "gradeName": "영웅", "color": "#ff4d57", "rank": 3, "hidden": true, "mods": {"atkAdd": 1}, "modsText": "공 +1", "desc": "공 +1", "secret_trigger": {"event": "epic_bring_dawn", "cond": "심연의 밤을 끝까지 버텨 동이 트는 순간까지 함께 살아남았을 때", "tags": ["survive", "dawn"]}},
    {"kind": "사신의 문을 부순 사이", "grade": "epic", "gradeName": "영웅", "color": "#ff4d57", "rank": 3, "hidden": true, "mods": {"atkAdd": 1}, "modsText": "공 +1", "desc": "공 +1", "secret_trigger": {"event": "epic_break_reaper_gate", "cond": "전몰 직전의 동료를 전투 중에 되살려 함께 사신의 문을 부쉈을 때", "tags": ["revive", "boss"]}},
    {"kind": "성검을 함께 든 사이", "grade": "epic", "gradeName": "영웅", "color": "#ff4d57", "rank": 3, "hidden": true, "mods": {"atkAdd": 1}, "modsText": "공 +1", "desc": "공 +1", "secret_trigger": {"event": "epic_dual_holy_blade", "cond": "성검 유물 두 자루를 나눠 들고 같은 보스를 함께 베었을 때", "tags": ["relic", "boss"]}},
    {"kind": "용의 심장을 나눈 사이", "grade": "legend", "gradeName": "전설", "color": "#c07cff", "rank": 4, "hidden": true, "mods": {"atkAdd": 2}, "modsText": "공 +2", "desc": "공 +2", "secret_trigger": {"event": "legend_share_dragon_heart", "cond": "최상위 보스(사멸의 기사)를 함께 처치하고 마지막 일격과 전리품을 나눴을 때", "tags": ["boss", "bond", "legend"]}},
    {"kind": "마지막 성역을 지킨 사이", "grade": "legend", "gradeName": "전설", "color": "#c07cff", "rank": 4, "hidden": true, "mods": {"atkAdd": 1, "defAdd": 1}, "modsText": "공 +1 · 방 -1AC", "desc": "공 +1 · 방 -1AC", "secret_trigger": {"event": "legend_last_sanctuary", "cond": "성역 방어전에서 둘만 남아 마지막 물결을 막아냈을 때", "tags": ["defense", "bond", "legend"]}},
    {"kind": "황혼의 쌍성", "grade": "legend", "gradeName": "전설", "color": "#c07cff", "rank": 4, "hidden": true, "mods": {"atkAdd": 1, "mrAdd": 1}, "modsText": "공 +1 · 마방 +1", "desc": "공 +1 · 마방 +1", "secret_trigger": {"event": "legend_twin_stars", "cond": "같은 날 황혼에 두 사람이 각자 별자리 각성을 완성했을 때", "tags": ["awakening", "fate", "legend"]}}
  ];

  var BY_KIND = {};
  var HIDDEN_KINDS = [];
  (function () {
    for (var i = 0; i < ENTRIES.length; i++) {
      BY_KIND[ENTRIES[i].kind] = ENTRIES[i];
      if (ENTRIES[i].hidden) HIDDEN_KINDS.push(ENTRIES[i].kind);
    }
  })();

  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function clone(o) { return JSON.parse(JSON.stringify(o)); }

  function formatMods(mods) {
    if (!mods) return '';
    var p = [];
    if (mods.atkAdd) p.push('공 ' + (mods.atkAdd > 0 ? '+' : '-') + Math.abs(mods.atkAdd));
    if (mods.hpAdd) p.push('HP ' + (mods.hpAdd > 0 ? '+' : '-') + Math.abs(mods.hpAdd));
    if (mods.mpAdd) p.push('MP ' + (mods.mpAdd > 0 ? '+' : '-') + Math.abs(mods.mpAdd));
    if (mods.defAdd) p.push('방 ' + (mods.defAdd > 0 ? '-' : '+') + Math.abs(mods.defAdd) + 'AC');
    if (mods.hitAdd) p.push('명중 ' + (mods.hitAdd > 0 ? '+' : '-') + Math.abs(mods.hitAdd));
    if (mods.mrAdd) p.push('마방 ' + (mods.mrAdd > 0 ? '+' : '-') + Math.abs(mods.mrAdd));
    return p.join(' · ');
  }

  function all() { return clone(ENTRIES); }
  function list(grade) { return (KINDS_BY_GRADE[grade] || []).slice(); }
  function allKinds() { return ENTRIES.map(function (e) { return e.kind; }); }
  function get(kind) { return has(BY_KIND, kind) ? clone(BY_KIND[kind]) : null; }
  function hasKind(kind) { return has(BY_KIND, kind); }
  function modsOf(kind) { return has(BY_KIND, kind) ? clone(BY_KIND[kind].mods) : {}; }
  function modsText(kind) { return has(BY_KIND, kind) ? BY_KIND[kind].modsText : ''; }
  function secretTrigger(kind) { return has(SECRET_TRIGGERS, kind) ? clone(SECRET_TRIGGERS[kind]) : null; }
  /* UI 용 조건 문자열: 미발성 시 '???' (내부 secret_trigger 는 노출하지 않는다) */
  function maskedCond(kind, achieved) {
    if (!achieved) return CONDITION_MASK;
    return has(SECRET_TRIGGERS, kind) ? SECRET_TRIGGERS[kind].cond : '';
  }

  function summary() {
    var byGrade = {}, total = 0;
    for (var i = 0; i < GRADE_ORDER.length; i++) {
      var g = GRADE_ORDER[i];
      var n = (KINDS_BY_GRADE[g] || []).length;
      byGrade[g] = { name: GRADES[g].name, added: n, full: GRADES[g].count, pct: GRADES[g].pct, color: GRADES[g].color };
      total += n;
    }
    return { version: VERSION, total: TARGET_TOTAL, base: BASE_TOTAL, added: total, byGrade: byGrade, hidden: HIDDEN_KINDS.length };
  }

  /* 기존 110종 목록과 대조: 중복 0 / 누락 0 검증 */
  function verifyAgainstBase(baseKinds) {
    var base = {}, dup = [], i;
    if (Array.isArray(baseKinds)) {
      for (i = 0; i < baseKinds.length; i++) {
        var k = (typeof baseKinds[i] === 'string') ? baseKinds[i] : (baseKinds[i] && baseKinds[i].kind);
        if (k) base[k] = true;
      }
    }
    for (i = 0; i < ENTRIES.length; i++) if (has(base, ENTRIES[i].kind)) dup.push(ENTRIES[i].kind);
    var counts = {};
    for (i = 0; i < GRADE_ORDER.length; i++) counts[GRADE_ORDER[i]] = (KINDS_BY_GRADE[GRADE_ORDER[i]] || []).length;
    return {
      ok: dup.length === 0 && ENTRIES.length === ADDED_TOTAL && BASE_TOTAL + ENTRIES.length === TARGET_TOTAL,
      baseCount: Object.keys(base).length, added: ENTRIES.length, duplicateWithBase: dup, byGrade: counts
    };
  }

  var API = {
    VERSION: VERSION, SCHEMA: SCHEMA,
    TARGET_TOTAL: TARGET_TOTAL, BASE_TOTAL: BASE_TOTAL, ADDED_TOTAL: ADDED_TOTAL,
    GRADE_ORDER: GRADE_ORDER, GRADES: GRADES, STAT_KEYS: STAT_KEYS,
    KINDS_BY_GRADE: KINDS_BY_GRADE, MODS_BY_KIND: MODS_BY_KIND, SECRET_TRIGGERS: SECRET_TRIGGERS,
    ENTRIES: ENTRIES, HIDDEN_KINDS: HIDDEN_KINDS, CONDITION_MASK: CONDITION_MASK,
    all: all, list: list, allKinds: allKinds, get: get, hasKind: hasKind,
    modsOf: modsOf, modsText: modsText, formatMods: formatMods,
    secretTrigger: secretTrigger, maskedCond: maskedCond,
    summary: summary, verifyAgainstBase: verifyAgainstBase
  };

  if (typeof window !== 'undefined') window.JIU_REL_200_EXTRA = API;
  if (typeof module !== 'undefined' && module.exports) module.exports = API;
  if (root && typeof root === 'object') root.JIU_REL_200_EXTRA = API;
})(typeof window !== 'undefined' ? window : (typeof globalThis !== 'undefined' ? globalThis : this));
