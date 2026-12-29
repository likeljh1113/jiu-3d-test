/* ===========================================================================
   《JIU ONLINE》 3D (jiu3d_v5_save) — v90 아지트 / 여관방 코어 모듈
   jiu3d_agit_core.js  ·  VERSION 1.0.0-v90  ·  의존성 0 (브라우저 / quickjs)

   구 2D 《지우 온라인》(v90 · work/aden-idle-rpg/parts) 의 여관방 아지트
   시스템을 그대로 추출한 **순수 로직 모듈**이다. (유니코드 이모지 0 · SVG 아이콘만)

     · 부동산 6등급 (지방 말하는 섬 -> 경기 글루디오/기란 -> 서울 아덴 성)
       평수 10/18/28/38/48/60 · 방 2/4/6/8/9/10 · 가격 0 / 50만 / 300만 / 1,500만 / 8,000만 / 3억
     · 방 10개 (공동 숙소 1 · 식당 · 개인 숙소 2 · 훈련장 · 개인 숙소 3 · 휴식 라운지 ·
                  대장간/장비실 · 서고/스킬 수련실 · 작전실/회의실 · 특실/펜트하우스) + 체류(occupancy)
     · 훈련장 자율 수련 (12초 틱 · 성향별 확률 · 16초 '수련중' 표시 · 등급 배율 1.0 / 1.2 / 1.5)
     · 리더 적극 지지 (leaderBacker) + 쟁탈 어필 자동 위임 정책 (v11AppealPolicy / v11LeaderDecideAppeal)
     · 아지트 분양 6등급 · 1차 한정 17채 (선착순 재고 · 루멘 차감 · 등급 개방)
     · [제안값] 스태미나 최대치 · 등급별 회복 · 자동 휴식 (v90 에는 구현이 없음 — STAMINA 주석 참고)
     · 미니 상태창 버프 줄(buffsFor) · 등급별 버프 배율 요약 · SVG 아이콘 세트

   ■ 저장 방식 (v5.2/v5.5 이식 규칙 — 새 저장 키 0)
     · 호스트의 `jiu3d_v5_save` 객체 안에 `save.agit` 서브 객체 하나만 붙는다.
       (saveNow() 가 Object.assign 으로 그대로 저장 · 별도 저장 키 없음)
     · 초기화:  var ag = Jiu3dAgit.init(save, Date.now());
     · 틱:      setInterval(function(){ Jiu3dAgit.tick(save, Date.now(), {}); }, 1200);
     · v5.2 픽미업 코어의 `save.pickmeup.inn` 과 스태미나(members[id].stamina)가 이미 있으면
       init() 이 1회 승계한다(migrateFromPickMeUp). 승계 후 중복 처리를 막으려면
       pickmeup tick 에 `{ noTrain: true }` 를 넘기고 `save.pickmeup.settings.staminaEnabled = false` 로 둔다.
     · 관계 상승(사제/동경/친구)은 훅 `relAdd` / `relDominant` 가 있으면 그대로 쓰고,
       없으면 `save.pickmeup.relations.pairs` 를 같은 형식으로 직접 갱신한다.

   ■ 표기 규칙
     · `[v90 원본]`  : parts/*.html (05b_v11_engine.html 등) 에서 그대로 옮긴 상수·공식·문구
     · `[제안값]`    : v90 에서 찾지 못해 이식용으로 제안하는 수치 (AGIT_PORT_PLAN_V56.md 에도 구분 표기)
     · `[3D 확장]`   : 3D 성향 150종 id 를 v90 리더 판단 그룹에 잇기 위한 보조 표
   =========================================================================== */
var Jiu3dAgit = (function () {
  'use strict';

  var VERSION = '1.0.0-v90';
  var SCHEMA = 'jiu3d_agit_v1';
  var SUBKEY = 'agit';

  /* -------------------------------------------------------------------------
     0. 설정 (호스트가 configure 로 주입 가능 · 전부 선택)
     ------------------------------------------------------------------------- */
  var CONFIG = {
    now: null,            /* function(){ return ms }  (없으면 Date.now) */
    rng: null,            /* function(){ return 0..1 } (없으면 Math.random) */
    expNeed: null,        /* function(lv){ return need } (없으면 v90 EXP_NEED_TABLE) */
    hooks: {}             /* grantExp / getPower / getLoyalty / relAdd / relDominant /
                             appealEquip / startContest / onLeaderDecision / onTrained /
                             onToast / onLog / onStory / onChange / persGroupOf */
  };
  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = cfg.now;
    if (cfg.rng !== undefined) CONFIG.rng = cfg.rng;
    if (cfg.expNeed !== undefined) CONFIG.expNeed = cfg.expNeed;
    if (cfg.hooks) { Object.keys(cfg.hooks).forEach(function (k) { CONFIG.hooks[k] = cfg.hooks[k]; }); }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.rng = null; CONFIG.expNeed = null; CONFIG.hooks = {};
  }
  function nowOf(opt) { return (opt && typeof opt.now === 'number') ? opt.now : (CONFIG.now ? CONFIG.now() : Date.now()); }
  function rngOf(opt) { return (opt && typeof opt.rng === 'function') ? opt.rng : (CONFIG.rng || Math.random); }
  function hook(name) { var h = CONFIG.hooks && CONFIG.hooks[name]; return (typeof h === 'function') ? h : null; }
  function callHook(name) {
    var h = hook(name); if (!h) return undefined;
    var args = Array.prototype.slice.call(arguments, 1);
    try { return h.apply(null, args); } catch (e) { return undefined; }
  }

  /* -------------------------------------------------------------------------
     1. [v90 원본] 상수 · 데이터 (05b_v11_engine.html 18~81행 그대로 · 이모지만 제거)
     ------------------------------------------------------------------------- */
  var GRADE_KEYS = ['common', 'uncommon', 'rare', 'epic', 'legend', 'hidden'];
  var GRADE_RANK = { common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4, hidden: 5 };
  var GRADE_NAME = { common: '일반', uncommon: '매직', rare: '희귀', epic: '영웅', legend: '전설', hidden: '히든' };
  var GRADE_HEX = { common: '#cfd6e2', uncommon: '#5fe08a', rare: '#4aa2ff', epic: '#ff4d57', legend: '#c07cff', hidden: '#ffd25a' };

  /* 부동산 6등급 — 지방 -> 경기 -> 서울 · 초고가 아덴(->3D 루멘) 싱크 */
  var V11_TIERS = [
    { idx: 0, region: '지방', regionKey: 'local', city: '말하는 섬', grade: 'common', gradeName: '일반', tag: '보급', pyeong: 10, basePrice: 0, marketMult: 1.0, rooms: 2, color: '#cfd6e2', desc: '공동 숙소 1 · 식당', buff: '기본 보급 여관 — 무료' },
    { idx: 1, region: '지방', regionKey: 'local', city: '말하는 섬', grade: 'uncommon', gradeName: '매직', tag: '', pyeong: 18, basePrice: 500000, marketMult: 1.0, rooms: 4, color: '#5fe08a', desc: '+ 개인 숙소 2 · 훈련장 해금', buff: '훈련장 자율 수련 EXP 해금' },
    { idx: 2, region: '경기', regionKey: 'gyeonggi', city: '글루디오', grade: 'rare', gradeName: '희귀', tag: '', pyeong: 28, basePrice: 3000000, marketMult: 1.0, rooms: 6, color: '#4aa2ff', desc: '+ 개인 숙소 3 · 휴식 라운지', buff: '휴식 라운지 — 부상 회복 +20%' },
    { idx: 3, region: '경기', regionKey: 'gyeonggi', city: '기란', grade: 'epic', gradeName: '영웅', tag: '', pyeong: 38, basePrice: 15000000, marketMult: 1.0, rooms: 8, color: '#ff4d57', desc: '+ 대장간/장비실 · 서고/스킬 수련실', buff: '수련 EXP +20%' },
    { idx: 4, region: '서울', regionKey: 'seoul', city: '아덴 성', grade: 'legend', gradeName: '전설', tag: '', pyeong: 48, basePrice: 80000000, marketMult: 1.0, rooms: 9, color: '#c07cff', desc: '+ 작전실/회의실', buff: '원정·결투 보상 +15%' },
    { idx: 5, region: '서울', regionKey: 'seoul', city: '아덴 성', grade: 'hidden', gradeName: '히든', tag: '', pyeong: 60, basePrice: 300000000, marketMult: 1.0, rooms: 10, color: '#ffd25a', desc: '+ 특실/펜트하우스 (방 10개 풀개방)', buff: '최상급 버프 — 전 능력 +10% · 수련 EXP +50%' }
  ];

  /* 방 10개 — icon 은 SVG 아이콘 이름(SVG_PATHS 키) · v90 의 이모지 아이콘을 그대로 대체 */
  var V11_ROOMS = [
    { n: 1,  name: '공동 숙소 1',      icon: 'bed',       type: 'lodging',   grade: 'common',   gradeName: '일반', unlock: 0, eff: '부상 아바타 휴식 자리' },
    { n: 2,  name: '식당',            icon: 'dining',    type: 'dining',    grade: 'common',   gradeName: '일반', unlock: 0, eff: '여관 생활 대화 발생' },
    { n: 3,  name: '개인 숙소 2',      icon: 'bed',       type: 'lodging',   grade: 'uncommon', gradeName: '매직', unlock: 1, eff: '휴식 자리 +1' },
    { n: 4,  name: '훈련장',          icon: 'training',  type: 'training',  grade: 'uncommon', gradeName: '매직', unlock: 1, eff: '자율 수련 — 원정 안 간 대기 아바타가 주기적으로 +EXP' },
    { n: 5,  name: '개인 숙소 3',      icon: 'bed',       type: 'lodging',   grade: 'rare',     gradeName: '희귀', unlock: 2, eff: '휴식 자리 +1' },
    { n: 6,  name: '휴식 라운지',      icon: 'lounge',    type: 'lounge',    grade: 'rare',     gradeName: '희귀', unlock: 2, eff: '부상 회복 +20%' },
    { n: 7,  name: '대장간/장비실',    icon: 'smithy',    type: 'smithy',    grade: 'epic',     gradeName: '영웅', unlock: 3, eff: '수련 EXP +20%' },
    { n: 8,  name: '서고/스킬 수련실', icon: 'archive',   type: 'archive',   grade: 'epic',     gradeName: '영웅', unlock: 3, eff: '수련 EXP +20%' },
    { n: 9,  name: '작전실/회의실',    icon: 'warroom',   type: 'warroom',   grade: 'legend',   gradeName: '전설', unlock: 4, eff: '원정 보상 +15%' },
    { n: 10, name: '특실/펜트하우스',  icon: 'penthouse', type: 'penthouse', grade: 'hidden',   gradeName: '히든', unlock: 5, eff: '최상급 버프 — 전 능력 +10% · 수련 EXP +50%' }
  ];

  /* 아지트 분양 — 1차 한정 17채 · 선착순 · 재고는 save.agit.sales 에 저장 (새 키 0) */
  var APT_PRESALE = [
    { id: 'island_old',  grade: 'common',   gradeName: '일반', region: '지방', name: '말하는 섬 구옥',      pyeong: 10, total: 5, price: 500000,     tier: 0, teams: 1, mates: 2,  rooms: 0, icon: 'houseOld' },
    { id: 'gludio_row',  grade: 'uncommon', gradeName: '매직', region: '지방', name: '글루디오 연립',      pyeong: 18, total: 4, price: 1000000,    tier: 1, teams: 2, mates: 4,  rooms: 0, icon: 'houseRow' },
    { id: 'giran_town',  grade: 'rare',     gradeName: '희귀', region: '경기', name: '기란 타운하우스',    pyeong: 26, total: 3, price: 2000000,    tier: 2, teams: 3, mates: 5,  rooms: 1, icon: 'houseTown' },
    { id: 'heine_river', grade: 'epic',     gradeName: '영웅', region: '경기', name: '하이네 리버뷰',      pyeong: 36, total: 2, price: 20000000,   tier: 3, teams: 4, mates: 6,  rooms: 2, icon: 'houseTower' },
    { id: 'aden_royal',  grade: 'legend',   gradeName: '전설', region: '서울', name: '아덴 로열팰리스',    pyeong: 48, total: 2, price: 100000000,  tier: 4, teams: 5, mates: 8,  rooms: 4, icon: 'city' },
    { id: 'omen_pent',   grade: 'hidden',   gradeName: '히든', region: '서울', name: '오만 더 펜트하우스', pyeong: 60, total: 1, price: 2000000000, tier: 5, teams: 6, mates: 10, rooms: 5, icon: 'crown' }
  ];
  var APT_PRESALE_NOTE = '온라인화(멀티플레이)되면 새 아파트 단지가 순차 건설·분양됩니다 (거래·시세 변동 예정)';

  /* 훈련장 자율 수련 · 리더 지지 타이밍 */
  var INN_TRAIN_TICK_MS = 12000;    /* [v90 원본] 12초 틱 */
  var INN_TRAIN_SHOW_MS = 16000;    /* [v90 원본] '수련중' 표시 16초 */
  var APPEAL_DELEGATE_MS = 45000;   /* [v90 원본] 일반·매직 쟁탈 어필 자동 위임 대기 45초 */
  var INN_REL_EVERY_MS = 30000;     /* [v90 원본] 여관방 생활 관계 이벤트 30초 주기 */
  var INN_REL_DELTA = 2;            /* [v90 원본] 여관방 생활 관계 +2 */
  var INN_TRAIN_REL_DELTA = 4;      /* [v90 원본] 함께 수련한 아바타끼리 사제/동경/친구 +4 */
  var REL_FORM_AT = 12;             /* [v90 원본] 이 점수 이상부터 관계 성립 */
  var EVENTS_MAX = 30;              /* [3D 확장] 최근 이벤트 로그 보관 수 */
  var TIER_EXTRA = {
    1: ' · 훈련장 해금!', 2: ' · 휴식 라운지 해금', 3: ' · 대장간/장비실 · 서고 해금',
    4: ' · 작전실/회의실 해금', 5: ' · 특실/펜트하우스 — 방 10개 풀개방!'
  };

  /* 리더 판단 그룹 [v90 원본 v11LeaderPersGroup] */
  var GROUP_DUEL = ['hotblooded', 'brave', 'competitive', 'passion', 'wild', 'vengeful', 'honor', 'stubborn'];
  var GROUP_SELF = ['selfish', 'greedy', 'mercenary', 'collector', 'spendthrift', 'traitor', 'sly', 'liar'];
  var GROUP_FAIR = ['studious', 'principled', 'perfectionist', 'ascetic', 'cold', 'cautious', 'practical', 'frugal', 'silent'];
  /* [3D 확장] 3D 성향 150종 중 v90 세 목록에 없는 성향의 보조 분류 (v90 목록이 항상 우선) */
  var GROUP_3D_DUEL = ['heroic', 'vanguard', 'unbroken', 'berserkerblood', 'killurge', 'psychopath', 'destroyer', 'devilworshiper',
    'brawler', 'charger', 'pursuer', 'combatinstinct', 'braggart', 'restless', 'duelist', 'quickdraw', 'resolute', 'spiteful',
    'obsessive', 'thrillseeker', 'bloodplay', 'doomsdaysurvivor', 'warlord', 'shadowsovereign'];
  var GROUP_3D_SELF = ['villain', 'misfit', 'corpsecollector', 'opportunist', 'gambler', 'scavenger', 'gossip', 'shameless', 'schemer',
    'mastermind', 'trapper', 'orator', 'quickwitted', 'pennywise', 'thrifty', 'treasurehunter', 'fortunechosen', 'mindbreaker'];
  var GROUP_3D_FAIR = ['diligent', 'punctual', 'reliable', 'loyal', 'ironwill', 'tactician', 'guardianheart', 'ironbastion', 'eternalsoul',
    'chivalrous', 'responsible', 'oathblade', 'integrity', 'crusader', 'worldtreesentinel', 'worldtreeheart', 'truthteller', 'composed',
    'cynic', 'interpreter', 'prodigy', 'constellvoice', 'latecomer', 'mystic', 'devout', 'sage', 'celibate', 'awakened', 'immortal',
    'fatelord', 'transcendent', 'starborn', 'arcanesovereign', 'sageking', 'guardian', 'justicar', 'goddessenvoy', 'benevolent',
    'mendinghand', 'lifetender', 'attentive', 'innocent', 'worrier', 'crybaby'];
  var GROUP_MAP = { duel: {}, self: {}, fair: {} };
  GROUP_DUEL.concat(GROUP_3D_DUEL).forEach(function (k) { GROUP_MAP.duel[k] = 1; });
  GROUP_SELF.concat(GROUP_3D_SELF).forEach(function (k) { GROUP_MAP.self[k] = 1; });
  GROUP_FAIR.concat(GROUP_3D_FAIR).forEach(function (k) { GROUP_MAP.fair[k] = 1; });
  var GROUP_LABELS = { duel: '호전형', self: '이기심·탐욕형', fair: '공정형·학구파', rps: '우호형' };

  /* 관계망 (v90 16종 중 이 모듈이 쓰는 부분) */
  var REL_KINDS = ['친구', '죽마고우', '원수', '경계대상', '연인', '애인', '전우', '사제', '라이벌', '동경', '의형제', '빚진 사이', '앙숙', '짝사랑', '보호 대상', '호위'];
  var REL_POSITIVE = { '친구': 1, '죽마고우': 1, '연인': 1, '애인': 1, '전우': 1, '사제': 1, '동경': 1, '의형제': 1, '빚진 사이': 1, '보호 대상': 1, '호위': 1, '짝사랑': 1 };
  var REL_HOSTILE = { '원수': 1, '앙숙': 1, '경계대상': 1 };

  /* 스태미나 [제안값 — v90 parts/*.html 에는 구현이 전혀 없음 (BIBLE 한 줄만 존재)] */
  var STAMINA = {
    proposal: true,
    base: 60,                 /* 최대 스태미나 = 60 + CON×4 + STR×2 + WIS×3 */
    conMul: 4,
    strMul: 2,
    wisMul: 3,
    min: 40,
    max: 600,
    expedPerHour: 8,          /* 원정: 시간당 8 소모 */
    trainPerHour: 2,          /* 훈련장 자율 수련: 시간당 2 소모 ("최소한으로만") */
    recoverBasePerHour: 20,   /* 여관 휴식 회복: 시간당 20 + 등급당 4 */
    recoverTierPerHour: 4,
    restLoungeMul: 1.2,       /* 희귀(2등급)+ 휴식 라운지 — 회복 +20% (v90 방 효과 문구와 동일) */
    autoRestAtZero: true,     /* 바닥(0) -> 자동 휴식 전환 */
    maxOfflineHours: 48       /* 1회 틱 회복 계산 상한 48시간 [제안값] */
  };

  /* v90 경험치표 (기본값 — 3D 호스트는 configure({ expNeed: expNeed }) 로 EXP_TABLE_V5 주입) */
  var EXP_NEED_TABLE = [0,
    125, 175, 200, 250, 546, 1105, 1695, 2465, 3439, 4641,
    6095, 7825, 9855, 12209, 14911, 17985, 21455, 25345, 29679, 34481,
    39775, 45585, 51935, 58849, 66351, 74465, 83215, 92625, 102719, 113521,
    125055, 137345, 150415, 164289, 178991, 194545, 210975, 228305, 246559, 265761,
    285935, 307105, 329295, 352529, 729360, 1508416, 3495263, 9912189];
  var EXP_NEED_LV49_PLUS = 36065092;
  function defaultExpNeed(lv) {
    lv = Math.max(1, Math.floor(lv || 1));
    if (lv >= 49) return EXP_NEED_LV49_PLUS;
    return EXP_NEED_TABLE[lv] || EXP_NEED_LV49_PLUS;
  }
  function expNeedOf(lv) { return CONFIG.expNeed ? Number(CONFIG.expNeed(lv)) || 0 : defaultExpNeed(lv); }

  /* [v90 원본 v41] 매직 이상 아지트 18평 v2 좌표 (left/top % · 아바타 bottom-center) */
  var V11_REST_SPOTS = [[21, 45], [13, 54], [87, 50]];
  var V11_TRAIN_SPOTS = [[48, 58], [55, 65], [41, 66]];
  var V11_IDLE_BOUNDS = { x: [24, 80], y: [46, 88] };
  var V11_INN_V2_REST_SPOTS = { B: [[19, 68], [25, 56], [30, 46], [32, 39]], A: [[20, 62], [28, 53], [35, 45], [40, 38]] };
  var V11_INN_V2_TRAIN_SPOTS = { B: [[15, 88], [20, 92], [22, 86]], A: [[15, 88], [20, 92], [23, 86]] };
  var V11_INN_V2_IDLE_BOUNDS = { B: { x: [32, 68], y: [46, 92] }, A: { x: [40, 68], y: [46, 92] } };

  /* -------------------------------------------------------------------------
     2. 텍스트 라벨 (유니코드 이모지 0) · SVG 아이콘 세트 (단색 선형)
     ------------------------------------------------------------------------- */
  var LABELS = {
    title: '아지트 · 여관방',
    tierLine: ['여관', '매직 아지트', '희귀 아지트', '영웅 아지트', '전설 아지트', '히든 아지트'],
    roomLocked: '잠김', roomOpen: '해금',
    backerOn: '리더 적극 지지 ON', backerOff: '리더 적극 지지 OFF',
    backerToastOn: '리더 적극 지지 ON — 희귀 쟁탈 어필을 리더가 자동 판정합니다',
    backerToastOff: '리더 적극 지지 OFF — 희귀 쟁탈 어필을 리더가 자동 판정하지 않습니다',
    trainLocked: '훈련장은 매직 아지트(등급 1) 이상에서 열립니다',
    presaleTitle: '아지트 분양', presaleSoldOut: '품절', presaleSoldOutMsg: '이미 품절입니다',
    presaleBuy: '분양', tierBuy: '구매',
    staminaAutoRest: '스태미나 자동 휴식', staminaRecover: '여관 휴식 — 스태미나 회복',
    training: '훈련장 자율 수련 중', buffAllStat: '전 능력 +10%', buffTrain: '수련 EXP', buffLounge: '휴식 회복',
    buffWarroom: '원정·결투 보상 +15%'
  };

  /* 단색 선형 SVG (stroke currentColor) — 방 아이콘 · 분양 아이콘 · 버프 아이콘 공용 */
  var SVG_PATHS = {
    bed: '<path d="M3.5 18.5V6.5"/><path d="M3.5 18.5h17"/><path d="M20.5 18.5v-4.2a2.3 2.3 0 0 0-2.3-2.3H11v3.5"/><circle cx="7" cy="10.8" r="1.7"/>',
    dining: '<path d="M4 4.5v6.2a2.5 2.5 0 0 0 5 0V4.5"/><path d="M6.5 4.5v15"/><path d="M15.8 19.5v-6.2a3.1 3.1 0 0 1 3.1-3.1V4.5c0 2 1 3.6 1 5.7"/><path d="M18.9 14.6v4.9"/>',
    training: '<path d="M6.5 6.5l11 11"/><path d="M4.2 8.8l4.6-4.6"/><path d="M15.2 19.8l4.6-4.6"/><path d="M17.1 4.1l2.8 2.8"/><path d="M4.1 17.1l2.8 2.8"/>',
    lounge: '<path d="M4 13.5h16v3.4a1.6 1.6 0 0 1-1.6 1.6H5.6A1.6 1.6 0 0 1 4 16.9z"/><path d="M6.5 13.5V8.2a1.7 1.7 0 0 1 3.4 0v5.3"/><path d="M8.2 5.2c0-1 .8-1.2.8-2"/><path d="M13.5 5.2c0-1 .8-1.2.8-2"/><path d="M17 6.3c0-.8.6-1 .6-1.7"/>',
    smithy: '<path d="M14.2 4.5l5.3 5.3-2.1 2.1-5.3-5.3z"/><path d="M12.6 9.1l-8 8a1.4 1.4 0 0 0 2 2l8-8"/>',
    archive: '<path d="M5 4.5h9.5a2.5 2.5 0 0 1 2.5 2.5v12.5H7.5A2.5 2.5 0 0 1 5 17z"/><path d="M5 17a2.5 2.5 0 0 1 2.5-2.5H17"/><path d="M8.8 8.2h5"/>',
    warroom: '<path d="M3.5 6.5l5.5-2 6 2 5.5-2v13l-5.5 2-6-2-5.5 2z"/><path d="M9 4.5v13"/><path d="M15 6.5v13"/>',
    penthouse: '<path d="M4 17.5l1.6-9 4.4 3 2-6 2 6 4.4-3 1.6 9z"/><path d="M5.2 20h13.6"/>',
    home: '<path d="M4 11.2L12 4.5l8 6.7"/><path d="M6 9.8V19.5h12V9.8"/><path d="M10 19.5v-4.6h4v4.6"/>',
    crown: '<path d="M4 17.5l1.6-9 4.4 3 2-6 2 6 4.4-3 1.6 9z"/><path d="M4.6 19.8h14.8"/>',
    moon: '<path d="M18.6 14.2A7 7 0 0 1 9.8 5.4a7.2 7.2 0 1 0 8.8 8.8z"/>',
    stamina: '<path d="M13.2 3.5L6 13.2h5.2l-1 7.3 7.8-10h-5.4z"/>',
    houseOld: '<path d="M4 11.5L12 5l8 6.5"/><path d="M6 10.2V19.5h12v-9.3"/><path d="M9.5 19.5v-5h5v5"/>',
    houseRow: '<path d="M3 19.5V10l4.5-3.5L12 10v9.5z"/><path d="M12 19.5V10l4.5-3.5L21 10v9.5z"/><path d="M7 19.5v-4.5h3v4.5"/><path d="M15.5 19.5v-4.5h3v4.5"/>',
    houseTown: '<path d="M5 19.5V7.5l7-4 7 4v12z"/><path d="M9 19.5V13h6v6.5"/><path d="M9.5 10h5"/>',
    houseTower: '<path d="M6 19.5V6.5h12v13z"/><path d="M6 6.5h12"/><path d="M10 19.5v-4h4v4"/><path d="M10 9.2h4M10 12h4"/>',
    city: '<path d="M3.5 19.5V11h5v8.5"/><path d="M8.5 19.5V6.5h6.5v13"/><path d="M15 19.5V9h5.5v10.5"/><path d="M11 9.5h2M11 12.5h2M11 15.5h2"/>',
    flag: '<path d="M6 20.5V4"/><path d="M6 4.8h10.5l-2.2 3.5 2.2 3.5H6"/>'
  };
  var ICON_NAMES = Object.keys(SVG_PATHS);
  function svgIcon(name) {
    var p = SVG_PATHS[name] || SVG_PATHS.home;
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + p + '</svg>';
  }

  /* -------------------------------------------------------------------------
     3. 유틸
     ------------------------------------------------------------------------- */
  function hash01(str) { /* [v90 원본 05_engine hash01] FNV-1a */
    var h = 2166136261, s = String(str || '');
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return (h % 10000) / 10000;
  }
  function clamp(v, a, b) { v = Number(v); if (!isFinite(v)) v = a; return Math.max(a, Math.min(b, v)); }
  function clampInt(v, a, b) { v = Math.round(Number(v) || 0); return Math.max(a, Math.min(b, v)); }
  function num(v, d) { v = Number(v); return isFinite(v) ? v : d; }
  function isObj(x) { return !!x && typeof x === 'object' && !Array.isArray(x); }
  function clone(o) { try { return JSON.parse(JSON.stringify(o)); } catch (e) { return null; } }
  function pick(arr, rng) { return arr[Math.floor((rng ? rng() : Math.random()) * arr.length) % arr.length]; }
  function fmtNum(n) { n = Math.round(Number(n) || 0); return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function r4(v) { return Math.round((Number(v) || 0) * 10000) / 10000; }

  function charList(save) { return (save && Array.isArray(save.owned)) ? save.owned : []; }
  function charById(save, id) {
    if (id == null) return null;
    var list = charList(save), sid = String(id);
    for (var i = 0; i < list.length; i++) { var c = list[i]; if (c && String(c.id) === sid) return c; }
    return null;
  }
  function charName(save, id) { var c = charById(save, id); return c ? (c.name || '?') : ''; }
  function charPers(c) { return (c && (c.pers || c.trait)) ? String(c.pers || c.trait) : ''; }
  function charRarity(c) { return (c && (c.rarity || c.grade)) || 'common'; }
  function charStats(c) {
    var st = (c && (c.effStats || c.stats)) || {};
    return { con: num(st.con, 12), str: num(st.str, 12), dex: num(st.dex, 12), int: num(st.int, 11), wis: num(st.wis, 10), cha: num(st.cha, 10), luk: num(st.luk, 10) };
  }
  function isFieldMember(save, id) { /* 3D 필드 파티 = 리더 'karina' + save.party */
    id = String(id);
    if (id === 'karina') return true;
    var party = (save && Array.isArray(save.party)) ? save.party : [];
    for (var i = 0; i < party.length; i++) if (String(party[i]) === id) return true;
    return false;
  }
  function pmMember(save, id) {
    var pm = save && save.pickmeup;
    if (pm && isObj(pm.members)) { var m = pm.members[String(id)]; if (isObj(m)) return m; }
    return null;
  }
  function memberFlags(save, id, now) { /* pickmeup(원정/부상/전몰/휴식) 상태 호환 */
    now = num(now, nowOf());
    var m = pmMember(save, id), c = charById(save, id);
    var inExp = !!(m && (m.inExpedition || m.channel === 'expedition')) || !!(c && c.inExpedition);
    var injuredUntil = (m && typeof m.injuredUntil === 'number') ? m.injuredUntil : 0;
    var fallenUntil = (m && typeof m.fallenUntil === 'number') ? m.fallenUntil : 0;
    var fallenExpired = !!(m && m.fallenExpired);
    return {
      inExp: inExp, injured: injuredUntil > now, injuredUntil: injuredUntil,
      fallen: (fallenUntil > now) && !fallenExpired, fallenUntil: fallenUntil,
      resting: !!(m && m.resting), pmAutoRest: !!(m && m.autoRest),
      restUntil: (m && typeof m.restUntil === 'number') ? m.restUntil : 0
    };
  }

  /* -------------------------------------------------------------------------
     4. 상태 (save.agit = jiu3d_agit_v1) 초기화 · 정규화 · 직렬화
     ------------------------------------------------------------------------- */
  function defaultMetrics() {
    return { trains: 0, trainExp: 0, tiersBought: 0, presales: 0, staminaSpent: 0, staminaRecovered: 0, leaderDecisions: 0, backerToggles: 0, relEvents: 0 };
  }
  function defaultState(now) {
    now = num(now, nowOf());
    return {
      v: 1, schema: SCHEMA, createdAt: now, updatedAt: now, lastTickAt: now,
      tier: 0, leaderBacker: false, trainers: {}, trainCount: 0, lastTrainAt: 0, relAt: 0,
      sales: {}, staminaEnabled: true, stamina: {}, metrics: defaultMetrics(), events: []
    };
  }
  function pushEvent(m, now, kind, text) {
    if (!m) return;
    if (!Array.isArray(m.events)) m.events = [];
    m.events.push({ t: num(now, nowOf()), kind: String(kind || 'event').slice(0, 24), text: String(text || '').slice(0, 200) });
    if (m.events.length > EVENTS_MAX) m.events = m.events.slice(m.events.length - EVENTS_MAX);
  }
  function sanitizeStaminaEntry(e) {
    if (!isObj(e)) return null;
    var cur = e.cur;
    if (typeof cur !== 'number' || !isFinite(cur)) cur = null; else cur = Math.max(0, cur);
    return { cur: cur, autoRest: !!e.autoRest, resting: !!e.resting, restUntil: Math.max(0, Math.floor(num(e.restUntil, 0))) };
  }
  function normalizeState(m, now) {
    now = num(now, nowOf());
    if (!isObj(m)) return defaultState(now);
    var d = defaultState(now);
    var salesSrc = isObj(m.sales) ? m.sales : null; /* 원본 sales 는 아래에서 m.sales 를 비우기 전에 확보 */
    if (m.v !== 1) m.v = 1;
    if (m.schema !== SCHEMA) m.schema = SCHEMA;
    if (typeof m.createdAt !== 'number') m.createdAt = now;
    if (typeof m.updatedAt !== 'number') m.updatedAt = now;
    if (typeof m.lastTickAt !== 'number') m.lastTickAt = now;
    m.tier = clampInt(m.tier, 0, V11_TIERS.length - 1);
    m.leaderBacker = !!m.leaderBacker;
    if (!isObj(m.trainers)) m.trainers = {};
    Object.keys(m.trainers).forEach(function (k) {
      var t = Math.floor(num(m.trainers[k], 0));
      if (t > now) m.trainers[k] = t; else delete m.trainers[k];
    });
    m.trainCount = Math.max(0, Math.floor(num(m.trainCount, 0)));
    m.lastTrainAt = Math.max(0, Math.floor(num(m.lastTrainAt, 0)));
    m.relAt = Math.max(0, Math.floor(num(m.relAt, 0)));
    m.sales = {};
    if (salesSrc) {
      APT_PRESALE.forEach(function (x) {
        var v = clampInt(salesSrc[x.id], 0, x.total);
        if (v > 0) m.sales[x.id] = v;
      });
    }
    m.staminaEnabled = (typeof m.staminaEnabled === 'boolean') ? m.staminaEnabled : true;
    if (!isObj(m.stamina)) m.stamina = {};
    var stOut = {};
    Object.keys(m.stamina).forEach(function (id) {
      var e = sanitizeStaminaEntry(m.stamina[id]);
      if (e) stOut[String(id)] = e;
    });
    m.stamina = stOut;
    if (!isObj(m.metrics)) m.metrics = defaultMetrics();
    var dm = defaultMetrics();
    Object.keys(dm).forEach(function (k) { if (typeof m.metrics[k] !== 'number' || !isFinite(m.metrics[k])) m.metrics[k] = 0; });
    if (!Array.isArray(m.events)) m.events = [];
    m.events = m.events.slice(-EVENTS_MAX).filter(function (e) { return isObj(e) && typeof e.text === 'string'; }).map(function (e) {
      return { t: Math.floor(num(e.t, 0)), kind: String(e.kind || 'event').slice(0, 24), text: e.text.slice(0, 200) };
    });
    return m;
  }
  /* 정규화 진입점 */
  function normalizeInPlace(m, now) { return normalizeState(m, now); }

  /* v5.2 픽미업(save.pickmeup.inn · members[id].stamina) 1회 승계 */
  function migrateFromPickMeUp(save, now) {
    var m = save && save[SUBKEY];
    var pm = save && save.pickmeup;
    if (!isObj(m) || !isObj(pm) || !isObj(pm.inn)) return false;
    var old = pm.inn, adopted = false;
    if (typeof old.tier === 'number' && old.tier > 0) { m.tier = clampInt(old.tier, 0, V11_TIERS.length - 1); adopted = true; }
    if (old.leaderBacker) { m.leaderBacker = true; adopted = true; }
    if (isObj(old.sales)) {
      APT_PRESALE.forEach(function (d) {
        var v = clampInt(old.sales[d.id], 0, d.total);
        if (v > 0) { m.sales[d.id] = v; adopted = true; }
      });
    }
    if (isObj(old.trainers)) {
      Object.keys(old.trainers).forEach(function (k) {
        var t = Math.floor(num(old.trainers[k], 0));
        if (t > now) { m.trainers[k] = t; adopted = true; }
      });
    }
    if (typeof old.trainCount === 'number' && old.trainCount > 0) { m.trainCount = Math.floor(old.trainCount); adopted = true; }
    if (typeof old.lastTrainAt === 'number' && old.lastTrainAt > 0) { m.lastTrainAt = Math.floor(old.lastTrainAt); adopted = true; }
    if (isObj(pm.members)) {
      Object.keys(pm.members).forEach(function (id) {
        var mm = pm.members[id]; if (!isObj(mm)) return;
        if (typeof mm.stamina === 'number' && isFinite(mm.stamina)) { setStamina(save, id, mm.stamina); adopted = true; }
        if (mm.autoRest) { var e = staminaEntry(save, id); e.autoRest = true; adopted = true; }
      });
    }
    if (adopted) pushEvent(m, now, 'migrate', '픽미업 여관방 설정을 아지트로 승계');
    return adopted;
  }

  function init(save, now, opt) {
    now = (typeof now === 'number') ? now : nowOf(opt);
    if (!save || typeof save !== 'object') throw new Error('Jiu3dAgit.init(save): save 객체가 필요합니다');
    var created = false;
    if (!isObj(save[SUBKEY])) { save[SUBKEY] = defaultState(now); created = true; }
    normalizeInPlace(save[SUBKEY], now);
    var m = save[SUBKEY];
    if (created) migrateFromPickMeUp(save, now);
    m.updatedAt = now;
    return m;
  }
  function stateOf(save, now, opt) {
    if (!save || typeof save !== 'object') return null;
    if (!isObj(save[SUBKEY])) return init(save, now, opt);
    return save[SUBKEY];
  }
  function ensure(save, now) { return stateOf(save, now); }
  function resetState(save, now) {
    if (!save || typeof save !== 'object') return null;
    save[SUBKEY] = defaultState(num(now, nowOf()));
    return save[SUBKEY];
  }
  function serialize(save) { var m = stateOf(save); return m ? JSON.stringify(m) : null; }
  function deserialize(json, now) {
    now = num(now, nowOf());
    var o = null;
    try { o = (typeof json === 'string') ? JSON.parse(json) : json; } catch (e) { o = null; }
    if (!isObj(o)) return defaultState(now);
    return normalizeInPlace(o, now);
  }
  function cloneState(save) { var m = stateOf(save); return m ? clone(m) : null; }

  function pushEventAndBroadcast(save, now, kind, text) {
    var m = stateOf(save, now);
    pushEvent(m, now, kind, text);
    return text;
  }

  /* -------------------------------------------------------------------------
     5. 부동산 등급 · 방
     ------------------------------------------------------------------------- */
  function tierOf(save) { return clampInt(stateOf(save).tier, 0, V11_TIERS.length - 1); }
  function tierDef(idx) { return V11_TIERS[clampInt(idx, 0, V11_TIERS.length - 1)]; }
  function tierPrice(v) {
    var t = (v && typeof v === 'object') ? v : V11_TIERS[clampInt(v, 0, V11_TIERS.length - 1)];
    return Math.round((t.basePrice || 0) * (t.marketMult || 1));
  }
  function roomUnlocked(tier, room) { return (tier || 0) >= ((room && room.unlock) || 0); }
  function unlockedRoomCount(tier) {
    tier = clampInt(tier, 0, V11_TIERS.length - 1);
    var n = 0; V11_ROOMS.forEach(function (r) { if (roomUnlocked(tier, r)) n++; });
    return n;
  }
  function roomById(n) { for (var i = 0; i < V11_ROOMS.length; i++) if (V11_ROOMS[i].n === Number(n)) return V11_ROOMS[i]; return null; }

  /* 방 체류 배치 [v90 원본 v11RoomOccupancy] — 숙소 1/3/5 = 휴식 분산(i % 3) · 식당 = 대기 · 훈련장 = 수련 */
  function roomOccupancy(save, room, roster, now) {
    roster = roster || innRoster(save, now);
    if (!room) return [];
    if (room.n === 4) return roster.filter(function (p) { return p.state === 'train'; }).map(function (p) { return p.c.name; });
    if (room.n === 1 || room.n === 3 || room.n === 5) {
      var rest = roster.filter(function (p) { return p.state === 'rest'; }).map(function (p) { return p.c.name; });
      var idxIn = room.n === 1 ? 0 : (room.n === 3 ? 1 : 2);
      return rest.filter(function (n, i) { return i % 3 === idxIn; });
    }
    if (room.n === 2) return roster.filter(function (p) { return p.state === 'idle'; }).map(function (p) { return p.c.name; });
    return [];
  }
  function roomsState(save, now) {
    now = num(now, nowOf());
    var m = stateOf(save, now), tier = m.tier || 0;
    var roster = innRoster(save, now);
    return V11_ROOMS.map(function (r) {
      var un = roomUnlocked(tier, r);
      var occ = un ? roomOccupancy(save, r, roster, now) : [];
      return {
        n: r.n, name: r.name, icon: r.icon, type: r.type, grade: r.grade, gradeName: r.gradeName,
        color: GRADE_HEX[r.grade] || '#cfd6e2', unlocked: un, unlockTier: r.unlock, occupancy: occ, eff: r.eff
      };
    });
  }
  /* v90 v11InnBuy — 아덴(->3D 루멘)으로 다음 등급 순차 구매 */
  function buyTier(save, idx, opt) {
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now);
    idx = Math.round(Number(idx));
    var t = V11_TIERS[idx];
    if (!t) return { ok: false, reason: 'bad_tier', msg: '알 수 없는 아지트 등급' };
    if (!save || !Array.isArray(save.owned) || !save.owned.length) return { ok: false, reason: 'not_started', msg: '게임을 시작한 뒤에 구매할 수 있습니다' };
    var cur = m.tier || 0;
    if (idx <= cur) return { ok: false, reason: 'already', tier: cur, msg: '이미 보유한 아지트 등급입니다' };
    if (idx !== cur + 1) {
      var next = V11_TIERS[cur + 1];
      return { ok: false, reason: 'order', need: cur + 1, msg: '부동산은 순서대로만 구매할 수 있습니다 — 다음 단계: ' + next.region + ' · ' + next.gradeName };
    }
    var cost = tierPrice(idx), have = num(save.lumen, 0);
    if (have < cost) {
      return { ok: false, reason: 'aden', cost: cost, have: have, msg: '아덴(루멘)이 부족합니다 — ' + t.region + ' · ' + t.gradeName + ' ' + t.pyeong + '평 · ' + fmtNum(cost) + ' 아덴 필요 (보유 ' + fmtNum(have) + ')' };
    }
    save.lumen = have - cost;
    m.tier = idx;
    m.updatedAt = now;
    m.metrics.tiersBought = (m.metrics.tiersBought || 0) + 1;
    var extra = TIER_EXTRA[idx] || '';
    var msg = '아지트 구매 — ' + t.region + ' · ' + t.gradeName + ' ' + t.pyeong + '평 (' + fmtNum(cost) + ' 아덴)' + extra;
    pushEvent(m, now, 'tier', msg);
    callHook('onLog', '[아지트]', msg);
    callHook('onStory', 'item', msg, null);
    callHook('onChange', save);
    return { ok: true, tier: idx, cost: cost, aden: save.lumen, lumen: save.lumen, extra: extra, msg: msg };
  }

  /* -------------------------------------------------------------------------
     6. 아지트 분양 6등급 · 1차 한정 17채 (v90 v28/v60 원문 그대로)
     ------------------------------------------------------------------------- */
  function aptPresaleDef(id) { for (var i = 0; i < APT_PRESALE.length; i++) if (APT_PRESALE[i].id === id) return APT_PRESALE[i]; return null; }
  function aptPresaleTotalAll() { return APT_PRESALE.reduce(function (a, x) { return a + x.total; }, 0); }
  function aptPresaleSold(save, id) {
    var d = aptPresaleDef(id); if (!d) return 0;
    var m = stateOf(save);
    var v = (m && isObj(m.sales) && m.sales[id]) ? Math.floor(Number(m.sales[id]) || 0) : 0;
    return Math.max(0, Math.min(d.total, v));
  }
  function aptPresaleRemain(save, id) { var d = aptPresaleDef(id); return d ? Math.max(0, d.total - aptPresaleSold(save, id)) : 0; }
  function aptPresaleList(save) {
    return APT_PRESALE.map(function (d) {
      var sold = aptPresaleSold(save, d.id);
      return {
        id: d.id, grade: d.grade, gradeName: d.gradeName, color: GRADE_HEX[d.grade] || '#cfd6e2', region: d.region, name: d.name,
        pyeong: d.pyeong, total: d.total, sold: sold, remain: Math.max(0, d.total - sold), price: d.price, tier: d.tier,
        teams: d.teams, mates: d.mates, rooms: d.rooms, icon: d.icon, soldout: sold >= d.total
      };
    });
  }
  function aptPresaleBuy(save, id, opt) {
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now);
    var d = aptPresaleDef(id);
    if (!d) return { ok: false, reason: 'bad', msg: '알 수 없는 분양 단지' };
    var sold = aptPresaleSold(save, id);
    if (sold >= d.total) return { ok: false, reason: 'soldout', id: id, msg: d.name + '은(는) ' + LABELS.presaleSoldOutMsg };
    var have = num(save.lumen, 0);
    if (have < d.price) return { ok: false, reason: 'aden', id: id, need: d.price, have: have, msg: '아덴(루멘)이 부족합니다 — ' + fmtNum(d.price) + ' 아덴 필요 (보유 ' + fmtNum(have) + ')' };
    save.lumen = have - d.price;
    m.sales = isObj(m.sales) ? m.sales : {};
    m.sales[id] = sold + 1;
    var tierUp = false;
    if (typeof d.tier === 'number' && d.tier > (m.tier || 0)) { m.tier = d.tier; tierUp = true; }
    m.metrics.presales = (m.metrics.presales || 0) + 1;
    m.updatedAt = now;
    var remain = aptPresaleRemain(save, id);
    var msg = d.region + ' · ' + d.name + ' 분양 완료 — ' + fmtNum(d.price) + ' 아덴 (잔여 ' + remain + '/' + d.total + '채)' + (tierUp ? ' · 아지트 등급 개방!' : '');
    pushEvent(m, now, 'presale', msg);
    callHook('onLog', '[아지트 분양]', msg);
    callHook('onStory', 'item', msg, null);
    callHook('onChange', save);
    return { ok: true, id: id, price: d.price, aden: save.lumen, lumen: save.lumen, remain: remain, total: d.total, tier: m.tier, tierUp: tierUp, msg: msg };
  }

  /* -------------------------------------------------------------------------
     7. 대원(대기 아바타) 상태 · 방 체류
     ------------------------------------------------------------------------- */
  function innRoster(save, now) { /* [v90 원본 v11InnRoster] — 3D: 필드 파티(리더 + save.party) 제외 = 아지트 대기 */
    now = num(now, nowOf());
    var out = [];
    charList(save).forEach(function (c) {
      if (!c) return;
      var id = String(c.id);
      if (isFieldMember(save, id)) return;
      var fl = memberFlags(save, id, now);
      if (fl.fallen || fl.inExp) return;
      out.push({ id: id, slot: id, c: c, state: personState(save, c, now, fl) });
    });
    return out;
  }
  function personState(save, c, now, fl) { /* [v90 원본 v11InnPersonState] */
    if (!c) return 'idle';
    var m = stateOf(save, now);
    now = num(now, nowOf());
    fl = fl || memberFlags(save, String(c.id), now);
    if (fl.injured) return 'rest';
    var id = String(c.id);
    if ((m.tier || 0) >= 1 && isObj(m.trainers) && m.trainers[id] && m.trainers[id] > now) return 'train';
    if (fl.resting || fl.pmAutoRest || fl.restUntil > now || autoRestOf(save, id)) return 'rest';
    return 'idle';
  }

  /* -------------------------------------------------------------------------
     8. [제안값] 스태미나 — 최대치 · 소모 · 회복 · 자동 휴식
     ------------------------------------------------------------------------- */
  function staminaEntry(save, id, now) {
    var m = stateOf(save, now); id = String(id);
    if (!isObj(m.stamina)) m.stamina = {};
    var e = m.stamina[id];
    if (!isObj(e)) e = m.stamina[id] = { cur: null, autoRest: false, resting: false, restUntil: 0 };
    return e;
  }
  function autoRestOf(save, id) {
    var m = stateOf(save); var e = (m && isObj(m.stamina)) ? m.stamina[String(id)] : null;
    return !!(e && e.autoRest);
  }
  function staminaMaxFor(save, id) {
    var c = charById(save, id); if (!c) return STAMINA.min;
    var st = charStats(c);
    var max = STAMINA.base + st.con * STAMINA.conMul + st.str * STAMINA.strMul + st.wis * STAMINA.wisMul;
    return Math.round(clamp(max, STAMINA.min, STAMINA.max));
  }
  function getStamina(save, id) {
    var e = staminaEntry(save, id), max = staminaMaxFor(save, id);
    if (typeof e.cur !== 'number' || !isFinite(e.cur)) e.cur = max;
    e.cur = clamp(e.cur, 0, max);
    return e.cur;
  }
  function setStamina(save, id, v) {
    var e = staminaEntry(save, id), max = staminaMaxFor(save, id);
    e.cur = clamp(Number(v) || 0, 0, max);
    if (STAMINA.autoRestAtZero) {
      if (e.cur <= 0) e.autoRest = true;
      else if (e.autoRest && e.cur >= max) e.autoRest = false;
    }
    return e.cur;
  }
  function spendStamina(save, id, amount) {
    var before = getStamina(save, id);
    var after = setStamina(save, id, before - Math.max(0, Number(amount) || 0));
    var m = stateOf(save); m.metrics.staminaSpent = r4((m.metrics.staminaSpent || 0) + (before - after));
    return { before: before, after: after, spent: before - after, max: staminaMaxFor(save, id), autoRest: autoRestOf(save, id) };
  }
  function recoverStamina(save, id, amount) {
    var before = getStamina(save, id);
    var after = setStamina(save, id, before + Math.max(0, Number(amount) || 0));
    var m = stateOf(save); m.metrics.staminaRecovered = r4((m.metrics.staminaRecovered || 0) + (after - before));
    return { before: before, after: after, gained: after - before, max: staminaMaxFor(save, id) };
  }
  function isResting(save, id, now) {
    now = num(now, nowOf());
    id = String(id);
    var fl = memberFlags(save, id, now);
    if (fl.inExp || fl.fallen) return false;
    if (fl.injured) return true;
    var m = stateOf(save);
    var e = (m && isObj(m.stamina)) ? m.stamina[id] : null;
    if (e && (e.autoRest || e.resting || e.restUntil > now)) return true;
    if (!isFieldMember(save, id)) return true; /* 아지트 대기(비출전) 캐릭터는 여관에서 휴식 */
    return false;
  }
  function staminaRecoveryPerHour(tier) { /* [제안값] 등급·휴식 라운지 높을수록 회복↑ */
    tier = clampInt(tier, 0, V11_TIERS.length - 1);
    var rate = STAMINA.recoverBasePerHour + tier * STAMINA.recoverTierPerHour;
    if (tier >= 2) rate *= STAMINA.restLoungeMul;
    return Math.round(rate * 100) / 100;
  }
  function tickStamina(save, now, dtMs) {
    now = num(now, nowOf());
    var m = stateOf(save, now);
    var tier = m.tier || 0, rate = staminaRecoveryPerHour(tier);
    var dtH = Math.max(0, Math.min(STAMINA.maxOfflineHours * 3600000, Number(dtMs) || 0)) / 3600000;
    var changed = [];
    if (dtH > 0 && m.staminaEnabled !== false) {
      charList(save).forEach(function (c) {
        if (!c) return;
        var id = String(c.id);
        if (!isResting(save, id, now)) return;
        var max = staminaMaxFor(save, id), st = getStamina(save, id);
        if (st >= max) { if (autoRestOf(save, id)) setStamina(save, id, st); return; }
        var after = setStamina(save, id, st + rate * dtH);
        if (after > st) {
          changed.push({ id: id, before: st, after: after, max: max });
          m.metrics.staminaRecovered = r4((m.metrics.staminaRecovered || 0) + (after - st));
        }
      });
    }
    return { ratePerHour: rate, dtMs: Number(dtMs) || 0, changed: changed };
  }

  /* -------------------------------------------------------------------------
     9. 훈련장 자율 수련 (v90 v11TrainerPct / v11TrainMul / v11TrainTick)
     ------------------------------------------------------------------------- */
  var TRAIN_HIGH = ['hotblooded', 'passion', 'competitive', 'brave', 'honor', 'stubborn', 'wild', 'vengeful', 'ascetic', 'perfectionist', 'studious', 'principled'];
  var TRAIN_LOW = ['coward', 'timid', 'cautious', 'silent', 'practical', 'frugal', 'spendthrift', 'playful', 'chatty', 'romantic'];
  function trainerPct(c) {
    var p = charPers(c);
    if (p === 'lazy') return 0.15;
    if (TRAIN_HIGH.indexOf(p) >= 0) return 0.85;
    if (TRAIN_LOW.indexOf(p) >= 0) return 0.35;
    return 0.55;
  }
  function trainMul(tier) {
    if (tier && typeof tier === 'object') tier = tier.tier;
    tier = clampInt(tier, 0, V11_TIERS.length - 1);
    return tier >= 5 ? 1.5 : (tier >= 3 ? 1.2 : 1.0);
  }
  function trainBaseExp(lv) { return Math.max(4, Math.round(expNeedOf(Math.max(1, Math.floor(lv || 1))) * 0.012)); }
  function trainGainFor(lv, tier) { return Math.max(1, Math.round(trainBaseExp(lv) * trainMul(tier))); }

  function defaultGrantExp(save, c, gain) {
    if (!c) return null;
    var lv0 = Math.max(1, Math.floor(c.lv || 1));
    var need0 = expNeedOf(lv0);
    if (!(need0 > 0)) return { from: lv0, to: lv0, leveled: false, gain: 0, capped: true };
    c.exp = Math.max(0, Math.floor(Number(c.exp) || 0)) + Math.max(0, Math.round(gain));
    var leveled = false, guard = 0;
    while (guard++ < 500) {
      var nd = expNeedOf(Math.max(1, Math.floor(c.lv || 1)));
      if (!(nd > 0)) { c.exp = 0; break; }
      if (c.exp >= nd) { c.exp -= nd; c.lv = Math.max(1, Math.floor(c.lv || 1)) + 1; leveled = true; } else break;
    }
    return { from: lv0, to: Math.max(1, Math.floor(c.lv || 1)), leveled: leveled, gain: Math.max(0, Math.round(gain)) };
  }
  function grantExp(save, c, gain, opt) {
    var h = hook('grantExp');
    if (h) {
      var hr = null;
      try { hr = h(save, c, gain, opt); } catch (e) { hr = null; }
      if (hr) return hr;
    }
    return defaultGrantExp(save, c, gain);
  }

  function trainTick(save, now, opt) { /* [v90 원본 v11TrainTick + [제안] 스태미나 최소 소모] */
    opt = opt || {};
    now = num(now, nowOf(opt));
    var m = stateOf(save, now), rng = rngOf(opt);
    if ((m.tier || 0) < 1) {
      return { ok: false, reason: 'locked', need: V11_TIERS[1].region + ' · ' + V11_TIERS[1].gradeName + ' ' + V11_TIERS[1].pyeong + '평 (훈련장 해금)', msg: LABELS.trainLocked };
    }
    var gained = [], skipped = [];
    var roster = innRoster(save, now);
    roster.forEach(function (p) {
      var id = p.id, c = p.c;
      if (p.state === 'rest') { skipped.push({ id: id, reason: 'rest' }); return; }
      if (m.staminaEnabled !== false && (autoRestOf(save, id) || getStamina(save, id) <= 0)) {
        staminaEntry(save, id).autoRest = true;
        skipped.push({ id: id, reason: 'stamina' });
        return;
      }
      var go = (opt.force === true || opt.force === 'all') || rng() < trainerPct(c);
      if (!go) { skipped.push({ id: id, reason: 'roll' }); return; }
      /* [제안] 훈련장은 최소한으로만 소모 — 시간당 2 × (12초 / 1시간) */
      var cost = STAMINA.trainPerHour * (INN_TRAIN_TICK_MS / 3600000);
      if (m.staminaEnabled !== false) spendStamina(save, id, cost);
      var lv0 = Math.max(1, Math.floor(c.lv || 1));
      var gain = trainGainFor(lv0, m.tier || 0); /* [v90 원본] max(4, round(expNeed*0.012)) × 배율 */
      var rr = grantExp(save, c, gain, opt);
      if (!rr) { skipped.push({ id: id, reason: 'no_exp' }); return; }
      if (rr.capped || !(rr.gain > 0)) { skipped.push({ id: id, reason: 'max_level' }); return; }
      m.trainers[id] = now + INN_TRAIN_SHOW_MS;
      gained.push({ id: id, slot: id, name: c.name || '?', rarity: charRarity(c), gain: rr.gain, lv0: lv0, lv1: Math.max(1, Math.floor(c.lv || lv0)), lvUp: !!rr.leveled });
      if (rr.leveled) callHook('onLevelUp', save, c, rr);
    });
    m.lastTrainAt = now;
    m.updatedAt = now;
    if (gained.length) {
      m.trainCount = (m.trainCount || 0) + gained.length;
      m.metrics.trains = (m.metrics.trains || 0) + gained.length;
      var tot = 0; gained.forEach(function (g) { tot += g.gain; });
      m.metrics.trainExp = (m.metrics.trainExp || 0) + tot;
      /* [v90 원본] 함께 수련한 아바타끼리 사제 · 동경 · 친구 관계 상승 (+4) */
      for (var i = 0; i < gained.length; i++) for (var j = i + 1; j < gained.length; j++) {
        var kind = pick(['사제', '동경', '친구'], rng);
        relAddCompat(save, gained[i].id, gained[j].id, kind, INN_TRAIN_REL_DELTA, { silent: true, now: now });
      }
      var line = gained.map(function (g) { return g.name + ' +' + g.gain + (g.lvUp ? ' (Lv.' + g.lv1 + '!)' : ''); }).join(', ');
      var tx = '훈련장 자율 수련 — ' + line + ' EXP';
      pushEvent(m, now, 'train', tx);
      callHook('onLog', '[수련]', tx);
      callHook('onToast', tx);
      callHook('onTrained', save, gained, now);
    }
    callHook('onChange', save);
    return { ok: true, tier: m.tier, gained: gained, skipped: skipped, mul: trainMul(m.tier || 0), count: m.trainCount || 0 };
  }

  /* -------------------------------------------------------------------------
     10. 관계 상승 호환 (사제 · 동경 · 친구) — 훅 또는 save.pickmeup.relations 직접 갱신
     ------------------------------------------------------------------------- */
  function pairKey(a, b) { a = String(a); b = String(b); return a < b ? (a + '||' + b) : (b + '||' + a); }
  function relRecompute(rec) {
    var prev = rec.dom, best = '', bestScore = 0;
    REL_KINDS.forEach(function (k) {
      var sc = rec.s[k] || 0;
      if (sc >= REL_FORM_AT && (sc > bestScore || (sc === bestScore && k === prev))) { best = k; bestScore = sc; }
    });
    rec.dom = best;
    return { prev: prev, dom: best, score: bestScore };
  }
  function relAddCompat(save, idA, idB, kind, delta, opt) {
    opt = opt || {};
    var h = hook('relAdd');
    if (h) { try { var hr = h(save, idA, idB, kind, delta, opt); if (hr !== undefined) return hr; } catch (e) {} }
    var pm = save && save.pickmeup;
    if (!pm || !isObj(pm.relations) || !isObj(pm.relations.pairs)) return null;
    idA = String(idA); idB = String(idB);
    if (idA === idB) return null;
    if (REL_KINDS.indexOf(kind) < 0) return null;
    var pairs = pm.relations.pairs, pk = pairKey(idA, idB);
    var rec = pairs[pk] || (pairs[pk] = { s: {}, dom: '', at: 0 });
    if (!isObj(rec.s)) rec.s = {};
    rec.s[kind] = Math.max(0, Math.min(100, (rec.s[kind] || 0) + Math.round(delta)));
    rec.at = (opt && typeof opt.now === 'number') ? opt.now : nowOf();
    var rc = relRecompute(rec);
    if (rc.dom !== rc.prev && rc.dom) {
      var A = charById(save, idA), B = charById(save, idB);
      var an = A ? (A.name || '?') : idA, bn = B ? (B.name || '?') : idB;
      var tx = (rc.prev ? ('관계 변화 — ' + an + ' ↔ ' + bn + ' ‘' + rc.prev + '’ -> ‘' + rc.dom + '’') : ('관계 형성 — ' + an + ' ↔ ' + bn + ' ‘' + rc.dom + '’'));
      callHook('onStory', 'rel', tx, [{ name: an, rarity: charRarity(A) }, { name: bn, rarity: charRarity(B) }]);
    }
    return { dom: rc.dom, prev: rc.prev, score: rc.score };
  }
  function relDominantCompat(save, idA, idB) {
    var h = hook('relDominant');
    if (h) { try { var hr = h(save, idA, idB); if (hr !== undefined) return hr; } catch (e) {} }
    var pm = save && save.pickmeup;
    if (!pm || !isObj(pm.relations) || !isObj(pm.relations.pairs)) return null;
    var rec = pm.relations.pairs[pairKey(idA, idB)];
    if (!rec || !rec.dom) return null;
    return { kind: rec.dom, score: (rec.s && rec.s[rec.dom]) || 0 };
  }
  function innRelationStep(save, now, opt) { /* [v90 원본 v11InnStep 여관방 생활 30초 관계 이벤트] */
    opt = opt || {};
    now = num(now, nowOf(opt));
    var m = stateOf(save, now);
    var out = { relEvent: null };
    var roster = innRoster(save, now);
    if (roster.length >= 2 && now - (m.relAt || 0) >= INN_REL_EVERY_MS) {
      m.relAt = now;
      var rng = rngOf(opt);
      var pool = roster.filter(function (p) { return p.state !== 'rest'; });
      if (pool.length >= 2) {
        var ia = Math.floor(rng() * pool.length) % pool.length;
        var ib = Math.floor(rng() * pool.length) % pool.length;
        if (ia === ib) ib = (ib + 1) % pool.length;
        var a = pool[ia], b = pool[ib];
        var kind = pick(['친구', '전우', '동경', '친구', '사제'], rng);
        var rr = relAddCompat(save, a.id, b.id, kind, INN_REL_DELTA, { silent: true, now: now });
        out.relEvent = { a: a.id, b: b.id, kind: kind, res: rr };
        m.metrics.relEvents = (m.metrics.relEvents || 0) + 1;
      }
    }
    return out;
  }

  /* -------------------------------------------------------------------------
     11. 틱 (스태미나 회복 + 자율 수련 + 여관 생활 관계)
     ------------------------------------------------------------------------- */
  function tick(save, now, opt) {
    opt = opt || {};
    now = num(now, nowOf(opt));
    var m = stateOf(save, now);
    var out = { ok: true, changed: false, trained: null, stamina: null, relEvent: null };
    var dt = (typeof opt.dtMs === 'number') ? opt.dtMs : Math.max(0, now - (m.lastTickAt || now));
    out.stamina = tickStamina(save, now, dt);
    if (out.stamina.changed.length) out.changed = true;
    m.lastTickAt = now;
    if ((m.tier || 0) >= 1 && !opt.noTrain) {
      if (!m.lastTrainAt) { m.lastTrainAt = now; }
      else if (now - m.lastTrainAt >= INN_TRAIN_TICK_MS) {
        var force = (opt.forceTrain === true || opt.force === true || opt.force === 'all');
        out.trained = trainTick(save, now, { force: force, rng: opt.rng, now: now });
        if (out.trained && out.trained.ok && out.trained.gained && out.trained.gained.length) out.changed = true;
      }
    }
    if (!opt.noRel) {
      var rs = null;
      try { rs = innRelationStep(save, now, opt); } catch (e) { rs = null; }
      out.relEvent = (rs && rs.relEvent) ? rs.relEvent : null;
      if (out.relEvent) out.changed = true;
    }
    m.updatedAt = now;
    if (out.changed || out.trained) callHook('onChange', save);
    return out;
  }

  /* -------------------------------------------------------------------------
     12. 리더 적극 지지 · 쟁탈 어필 자동 위임 (v90 v11SetBacker / v11AppealPolicy / v11LeaderDecideAppeal)
     ------------------------------------------------------------------------- */
  function leaderLoyalty(save) { /* v90 v11LeaderLoyalty — 파티(+대기석) 총성도 평균, 없으면 60 */
    var h = hook('getLoyalty');
    if (h) { try { var hv = Number(h(save)); if (isFinite(hv) && hv > 0) return clampInt(hv, 0, 100); } catch (e) {} }
    var followers = charList(save).filter(function (c) { return c && String(c.id) !== 'karina'; });
    if (!followers.length) return 60;
    var sum = 0, n = 0;
    followers.forEach(function (c) {
      var id = String(c.id), loy = null;
      var mm = pmMember(save, id);
      if (mm && typeof mm.loyalty === 'number' && isFinite(mm.loyalty)) loy = clampInt(mm.loyalty, 0, 100);
      else {
        var seed = hash01(id + '|loy'); loy = 55 + Math.floor(seed * 20);
        var pers = charPers(c);
        if (pers === 'traitor') loy = Math.max(15, loy - 22);
        else if (pers === 'coward') loy = Math.min(95, loy + 8);
        else if (pers === 'liar') loy = Math.max(20, loy - 6);
      }
      sum += loy; n++;
    });
    var avg = n ? Math.round(sum / n) : 0;
    return avg > 0 ? avg : 60;
  }
  function setBacker(save, on, opt) {
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now);
    m.leaderBacker = !!on;
    m.updatedAt = now;
    m.metrics.backerToggles = (m.metrics.backerToggles || 0) + 1;
    var loy = leaderLoyalty(save);
    var txt = m.leaderBacker ? LABELS.backerToastOn : LABELS.backerToastOff;
    pushEvent(m, now, 'backer', txt);
    callHook('onLog', '[지지]', txt);
    callHook('onToast', txt);
    callHook('onStory', 'item', '마스터가 리더 적극 지지를 ' + (m.leaderBacker ? '켰습니다' : '껐습니다') + ' (리더 신임도 ' + loy + ')', null);
    callHook('onChange', save);
    return { ok: true, leaderBacker: m.leaderBacker, loyalty: loy, msg: txt };
  }
  function toggleBacker(save, opt) { return setBacker(save, !stateOf(save).leaderBacker, opt); }

  function leaderPersGroup(pers) { /* [v90 원본 v11LeaderPersGroup + 3D 확장] */
    var p = String(pers || '');
    if (GROUP_MAP.duel[p]) return 'duel';
    if (GROUP_MAP.self[p]) return 'self';
    if (GROUP_MAP.fair[p]) return 'fair';
    var h = hook('persGroupOf');
    if (h) { try { var g = h(p); if (g === 'duel' || g === 'self' || g === 'fair' || g === 'rps') return g; } catch (e) {} }
    return 'rps';
  }
  function appealPolicy(save, g, entry) { /* [v90 원본 v11AppealPolicy] */
    entry = entry || null;
    if (!g) return { mode: 'wait', rank: 0, reason: 'no_item' };
    var rank = (g.hidden || g.rarity === 'hidden') ? 5 : (GRADE_RANK[g.rarity] != null ? GRADE_RANK[g.rarity] : 0);
    var candsN = (entry && Array.isArray(entry.cands)) ? entry.cands.length : 0;
    if (candsN < 2) return { mode: 'legacy', rank: rank, reason: '단일 후보 — 기존 9초 유지' };
    if (rank <= 1) return { mode: 'delegate', rank: rank, rule: 'always', reason: '일반·매직 — 항상 리더가 자동 판정' };
    var m = stateOf(save);
    if (rank === 2) {
      if (m.leaderBacker) return { mode: 'delegate', rank: rank, rule: 'backer', reason: '희귀 — 마스터 적극 지지 ON' };
      var loy = leaderLoyalty(save);
      if (loy >= 80) return { mode: 'delegate', rank: rank, rule: 'loyalty', reason: '희귀 — 리더 신임도 ' + loy + ' (80 이상)' };
      return { mode: 'wait', rank: rank, reason: '희귀 — 마스터 판단 대기 (지지 OFF · 신임도 ' + loy + ')' };
    }
    return { mode: 'wait', rank: rank, reason: '영웅·전설·히든 — 무조건 마스터 판단 대기 (자동 처리 금지)' };
  }
  function candPower(save, cand, entry) {
    if (!cand) return 0;
    var id = null;
    if (cand.who === 'hero') id = 'karina';
    else if (cand.who === 'comp') id = (cand.id != null) ? cand.id : ((entry && entry.compId != null) ? entry.compId : ((save.party && save.party[0]) || null));
    else if (cand.id != null) id = cand.id;
    if (id == null) return Math.max(0, Number(cand.power) || 0);
    var c = charById(save, id);
    if (!c) return 0;
    var h = hook('getPower');
    if (h) { try { var hv = Number(h(save, c)); if (isFinite(hv)) return Math.max(0, hv); } catch (e) {} }
    if (typeof c.combatPower === 'number' && isFinite(c.combatPower)) return Math.max(0, c.combatPower);
    return Math.round((Number(c.atk) || 12) * 2.5 + (Number(c.hpMax) || 120) * 0.12 + (Number(c.def) || 0) * 4 + Math.max(1, c.lv || 1) * 5);
  }
  function recordDecision(save, g, winnerWho, reason, extra, now) {
    var m = stateOf(save, now);
    m.metrics.leaderDecisions = (m.metrics.leaderDecisions || 0) + 1;
    var leader = charById(save, 'karina') || {};
    var compId = (winnerWho === 'comp') ? ((save.party && save.party[0]) || null) : (winnerWho && winnerWho !== 'hero' ? winnerWho : null);
    var W = winnerWho ? charById(save, winnerWho === 'hero' ? 'karina' : compId) : null;
    var wname = W ? (W.name || '') : '';
    var txt = winnerWho
      ? ('리더 판단 (' + (leader.name || '리더') + ') — [' + (g && g.name ? g.name : '장비') + '] -> ' + wname + ' · ' + reason + (extra ? ' · ' + extra : ''))
      : ('리더 판단 (' + (leader.name || '리더') + ') — [' + (g && g.name ? g.name : '장비') + '] · ' + reason + (extra ? ' · ' + extra : ''));
    pushEvent(m, now, 'decide', txt);
    callHook('onLog', '[리더 판단]', txt);
    callHook('onStory', 'item', txt, W ? [{ name: W.name, rarity: charRarity(W) }] : null);
    callHook('onLeaderDecision', save, g, winnerWho, reason, extra);
    callHook('onChange', save);
    return txt;
  }
  function leaderDecideAppeal(save, entry, pol, opt) { /* [v90 원본 v11LeaderDecideAppeal] */
    opt = opt || {};
    if (!entry || !entry.g) return { ok: false, reason: 'no_item' };
    var now = nowOf(opt);
    var g = entry.g;
    var cands = Array.isArray(entry.cands) ? entry.cands : [];
    pol = pol || appealPolicy(save, g, entry);
    var heroC = null, compC = null;
    cands.forEach(function (c) {
      if (!c) return;
      if (c.who === 'hero' && !heroC) heroC = c;
      else if (c.who === 'comp' && !compC) compC = c;
    });
    var leader = charById(save, 'karina') || null;
    var lname = (leader && leader.name) || '리더';
    var group = leaderPersGroup(leader ? charPers(leader) : '');
    var lab = GROUP_LABELS[group] || GROUP_LABELS.rps;
    if (!heroC || !compC) {
      var only = heroC || compC;
      if (!only) return { ok: false, reason: 'no_cand' };
      callHook('appealEquip', save, only.who);
      var reason0 = (pol.reason || '') + ' (' + lab + ' 리더)';
      recordDecision(save, g, only.who, reason0, '', now);
      return { ok: true, decision: 'equip', who: only.who, reason: reason0 };
    }
    var compId = (entry.compId != null) ? entry.compId : ((compC && compC.id != null) ? compC.id : ((save.party && save.party[0]) || null));
    var rel = compId != null ? relDominantCompat(save, 'karina', compId) : null;
    var decision = group, reason = lab + ' 리더 판단 — ' + (pol.reason || '');
    if (rel && REL_HOSTILE[rel.kind]) { decision = 'duel'; reason = '관계망 ‘' + rel.kind + '’ — 리더가 결투를 지시'; }
    if (decision === 'duel' || decision === 'rps') {
      var kind = decision === 'duel' ? 'duel' : 'rps';
      var kr = null, h = hook('startContest');
      if (h) { try { kr = h(save, kind, entry); } catch (e) { kr = null; } }
      if (!kr || !kr.ok) decision = 'fair';
      else {
        var note = (kind === 'duel' ? '결투로 판정 시작' : '가위바위보로 판정 시작');
        recordDecision(save, g, null, reason, note, now);
        return { ok: true, decision: kind, started: true, contest: kr, reason: reason, leaderName: lname };
      }
    }
    if (decision === 'self' && heroC) {
      callHook('appealEquip', save, 'hero');
      var rs = reason + ' — 본인 수령';
      recordDecision(save, g, 'hero', rs, '리더가 직접 챙겼습니다', now);
      return { ok: true, decision: 'self', who: 'hero', reason: rs };
    }
    /* 공정형·학구파: 더 잘 맞는(delta) · 전투력 높은 쪽에 양보 */
    var sorted = cands.slice().sort(function (a, b) {
      var da = Math.max(0, Number(a && a.delta) || 0), db = Math.max(0, Number(b && b.delta) || 0);
      if (db !== da) return db - da;
      var pa = candPower(save, a, entry), pb = candPower(save, b, entry);
      return pb - pa;
    });
    var pickC = sorted[0];
    var pickName = pickC.who === 'hero' ? lname : ((compId != null && (charById(save, compId) || {}).name) || '동료');
    callHook('appealEquip', save, pickC.who);
    var rf = (reason || (lab + ' 리더 판단')) + ' — 더 잘 맞는 ' + pickName + '에게 양보';
    recordDecision(save, g, pickC.who, rf, '', now);
    return { ok: true, decision: 'fair', who: pickC.who, reason: rf };
  }

  /* -------------------------------------------------------------------------
     13. 등급별 버프 배율 · 미니 상태창 버프 줄 (buffsFor)
     ------------------------------------------------------------------------- */
  function restLoungeMul(tier) { /* v90 방 효과 문구 '부상 회복 +20%' — [제안 적용] 휴식·스태미나 회복 +20% */
    return clampInt(tier, 0, V11_TIERS.length - 1) >= 2 ? STAMINA.restLoungeMul : 1.0;
  }
  function expedRewardMul(tier) { /* v90 방 효과 문구 '원정 보상 +15%' — v90 코드에 적용 지점 미발견 (표시·3D 적용용) */
    return clampInt(tier, 0, V11_TIERS.length - 1) >= 4 ? 1.15 : 1.0;
  }
  function allStatMul(tier) { /* v90 방 효과 문구 '전 능력 +10%' — v90 코드에 적용 지점 미발견 (표시·3D 적용용) */
    return clampInt(tier, 0, V11_TIERS.length - 1) >= 5 ? 1.10 : 1.0;
  }
  function buffSummary(save) {
    var t = tierOf(save);
    return {
      tier: t, def: tierDef(t), trainExpMul: trainMul(t), restRecoverMul: restLoungeMul(t),
      expedRewardMul: expedRewardMul(t), allStatMul: allStatMul(t), unlockedRooms: unlockedRoomCount(t),
      restRecoverPct: Math.round((restLoungeMul(t) - 1) * 100), trainExpPct: Math.round((trainMul(t) - 1) * 100)
    };
  }
  /* 미니 상태창 '◇ 패시브 | ▢ 지속 버프' 줄에 그대로 끼워 넣을 항목 목록 (이모지 0) */
  function buffsFor(save, id, now) {
    now = num(now, nowOf());
    var m = stateOf(save, now), t = clampInt(m.tier, 0, V11_TIERS.length - 1), td = tierDef(t);
    var out = [];
    out.push({ id: 'agit:tier', kind: 'dm', state: 'on', icon: 'home', label: td.gradeName, remainSec: 0,
      tip: '아지트 — ' + td.region + ' · ' + td.gradeName + ' ' + td.pyeong + '평 (방 ' + unlockedRoomCount(t) + '/10)' });
    if (t >= 1) out.push({ id: 'agit:train', kind: 'dm', state: t >= 3 ? 'on' : 'dim', icon: 'training', label: LABELS.buffTrain + ' +' + Math.round((trainMul(t) - 1) * 100) + '%', remainSec: 0,
      tip: '훈련장 자율 수련 — 수련 EXP +' + Math.round((trainMul(t) - 1) * 100) + '% (아지트 등급 ' + t + ')' });
    if (t >= 2) out.push({ id: 'agit:lounge', kind: 'dm', state: 'on', icon: 'lounge', label: LABELS.buffLounge + ' +' + Math.round((restLoungeMul(t) - 1) * 100) + '%', remainSec: 0,
      tip: '휴식 라운지 — 부상·스태미나 회복 +' + Math.round((restLoungeMul(t) - 1) * 100) + '%' });
    if (t >= 4) out.push({ id: 'agit:warroom', kind: 'dm', state: 'on', icon: 'warroom', label: LABELS.buffWarroom, remainSec: 0,
      tip: '작전실/회의실 — 원정·결투 보상 +15%' });
    if (t >= 5) out.push({ id: 'agit:pent', kind: 'dm', state: 'on', icon: 'penthouse', label: LABELS.buffAllStat, remainSec: 0,
      tip: '특실/펜트하우스 — 전 능력 +10% · 수련 EXP +50%' });
    if (id != null) {
      id = String(id);
      var until = (isObj(m.trainers) && m.trainers[id]) ? m.trainers[id] : 0;
      if (t >= 1 && until > now) {
        var rem = Math.max(0, Math.ceil((until - now) / 1000));
        out.push({ id: 'agit:training', kind: 'sq', state: 'on', icon: 'training', label: '', remainSec: rem,
          tip: LABELS.training + ' — 남은 시간 ' + rem + '초' });
      }
      var max = staminaMaxFor(save, id), cur = getStamina(save, id);
      if (autoRestOf(save, id)) out.push({ id: 'agit:autorest', kind: 'sq', state: 'on', icon: 'stamina', label: '', remainSec: 0,
        tip: LABELS.staminaAutoRest + ' — 회복 후 복귀 (' + Math.round(cur) + '/' + max + ')' });
      else if (isResting(save, id, now) && cur < max) out.push({ id: 'agit:rest', kind: 'sq', state: 'on', icon: 'moon', label: '', remainSec: 0,
        tip: LABELS.staminaRecover + ' — 시간당 ' + staminaRecoveryPerHour(t) + ' (' + Math.round(cur) + '/' + max + ')' });
    }
    return out;
  }
  function activeBuffs(save, now) { return buffsFor(save, null, now); }

  /* -------------------------------------------------------------------------
     14. 아지트 인테리어 변형 · 좌표 (v90 v41 원문)
     ------------------------------------------------------------------------- */
  function aptHouseNoFor(save, tier) {
    var m = stateOf(save); var t = (tier != null) ? tier : (m.tier || 0);
    var apt = null;
    for (var i = 0; i < APT_PRESALE.length; i++) if (APT_PRESALE[i].tier === t) { apt = APT_PRESALE[i]; break; }
    if (!apt) return 0;
    return (isObj(m.sales) && m.sales[apt.id]) ? Math.max(0, Math.floor(Number(m.sales[apt.id]) || 0)) : 0;
  }
  function innMagicVariant(save, tier, override) {
    if (override === 'A' || override === 'B') return override;
    var m = stateOf(save); var t = (tier != null) ? tier : (m.tier || 0);
    var apt = null;
    for (var i = 0; i < APT_PRESALE.length; i++) if (APT_PRESALE[i].tier === t) { apt = APT_PRESALE[i]; break; }
    var id = apt ? apt.id : ('tier' + t), h = 0;
    for (var j = 0; j < id.length; j++) h = (h * 31 + id.charCodeAt(j)) % 997;
    return (((h + aptHouseNoFor(save, t)) % 2) === 1) ? 'A' : 'B';
  }
  function innIsMagic(save) { return tierOf(save) >= 1; }
  function innSpotSet(save) {
    var t = tierOf(save);
    if (t >= 1) {
      var v = innMagicVariant(save, t);
      return { rest: V11_INN_V2_REST_SPOTS[v], train: V11_INN_V2_TRAIN_SPOTS[v], bounds: V11_INN_V2_IDLE_BOUNDS[v], variant: v, magic: true };
    }
    return { rest: V11_REST_SPOTS, train: V11_TRAIN_SPOTS, bounds: V11_IDLE_BOUNDS, variant: 'normal', magic: false };
  }

  /* -------------------------------------------------------------------------
     15. 요약 스냅샷 (UI · 테스트 · __jiu 진단 훅)
     ------------------------------------------------------------------------- */
  function snapshot(save, now) {
    now = num(now, nowOf());
    var m = stateOf(save, now);
    var t = m.tier || 0;
    var roster = innRoster(save, now);
    return {
      schema: SCHEMA, tier: t, tierDef: tierDef(t), tierPrice: tierPrice(t), nextTierCost: t < V11_TIERS.length - 1 ? tierPrice(t + 1) : null,
      rooms: roomsState(save, now), unlockedRooms: unlockedRoomCount(t),
      roster: roster.map(function (p) { return { id: p.id, name: p.c.name || '?', state: p.state, stamina: r4(getStamina(save, p.id)), staminaMax: staminaMaxFor(save, p.id), autoRest: autoRestOf(save, p.id) }; }),
      stamina: { proposal: true, recoverPerHour: staminaRecoveryPerHour(t), enabled: m.staminaEnabled !== false },
      train: { count: m.trainCount || 0, lastTrainAt: m.lastTrainAt || 0, tickMs: INN_TRAIN_TICK_MS, showMs: INN_TRAIN_SHOW_MS, mul: trainMul(t) },
      leaderBacker: !!m.leaderBacker, loyalty: leaderLoyalty(save),
      sales: aptPresaleList(save), presaleTotalAll: aptPresaleTotalAll(),
      buffs: buffSummary(save),
      variant: { magic: t >= 1, variant: t >= 1 ? innMagicVariant(save, t) : 'normal', houseNo: aptHouseNoFor(save, t) },
      metrics: clone(m.metrics), events: clone(m.events), updatedAt: m.updatedAt
    };
  }

  /* -------------------------------------------------------------------------
     16. 내보내기
     ------------------------------------------------------------------------- */
  return {
    VERSION: VERSION, SCHEMA: SCHEMA, SUBKEY: SUBKEY,
    configure: configure, resetConfig: resetConfig,

    /* 데이터 상수 */
    GRADE_KEYS: GRADE_KEYS, GRADE_RANK: GRADE_RANK, GRADE_NAME: GRADE_NAME, GRADE_HEX: GRADE_HEX,
    V11_TIERS: V11_TIERS, V11_ROOMS: V11_ROOMS, APT_PRESALE: APT_PRESALE, APT_PRESALE_NOTE: APT_PRESALE_NOTE,
    INN_TRAIN_TICK_MS: INN_TRAIN_TICK_MS, INN_TRAIN_SHOW_MS: INN_TRAIN_SHOW_MS, APPEAL_DELEGATE_MS: APPEAL_DELEGATE_MS,
    INN_REL_EVERY_MS: INN_REL_EVERY_MS, INN_REL_DELTA: INN_REL_DELTA, INN_TRAIN_REL_DELTA: INN_TRAIN_REL_DELTA,
    REL_FORM_AT: REL_FORM_AT, EVENTS_MAX: EVENTS_MAX, TIER_EXTRA: TIER_EXTRA,
    REL_KINDS: REL_KINDS, REL_POSITIVE: REL_POSITIVE, REL_HOSTILE: REL_HOSTILE,
    STAMINA: STAMINA, EXP_NEED_TABLE: EXP_NEED_TABLE, EXP_NEED_LV49_PLUS: EXP_NEED_LV49_PLUS,
    GROUP_DUEL: GROUP_DUEL, GROUP_SELF: GROUP_SELF, GROUP_FAIR: GROUP_FAIR, GROUP_LABELS: GROUP_LABELS,
    V11_REST_SPOTS: V11_REST_SPOTS, V11_TRAIN_SPOTS: V11_TRAIN_SPOTS, V11_IDLE_BOUNDS: V11_IDLE_BOUNDS,
    V11_INN_V2_REST_SPOTS: V11_INN_V2_REST_SPOTS, V11_INN_V2_TRAIN_SPOTS: V11_INN_V2_TRAIN_SPOTS, V11_INN_V2_IDLE_BOUNDS: V11_INN_V2_IDLE_BOUNDS,
    LABELS: LABELS, SVG_PATHS: SVG_PATHS, ICON_NAMES: ICON_NAMES, svgIcon: svgIcon,

    /* 유틸 */
    hash01: hash01, defaultExpNeed: defaultExpNeed, expNeedOf: expNeedOf, fmtNum: fmtNum,

    /* 상태 */
    init: init, stateOf: stateOf, ensure: ensure, resetState: resetState, defaultState: defaultState,
    normalizeState: normalizeState, sanitizeStaminaEntry: sanitizeStaminaEntry,
    serialize: serialize, deserialize: deserialize, cloneState: cloneState, snapshot: snapshot,
    migrateFromPickMeUp: migrateFromPickMeUp,

    /* 등급 · 방 */
    tierOf: tierOf, tierDef: tierDef, tierPrice: tierPrice, roomUnlocked: roomUnlocked, unlockedRoomCount: unlockedRoomCount,
    roomById: roomById, roomOccupancy: roomOccupancy, roomsState: roomsState, buyTier: buyTier,

    /* 분양 */
    aptPresaleDef: aptPresaleDef, aptPresaleTotalAll: aptPresaleTotalAll, aptPresaleSold: aptPresaleSold,
    aptPresaleRemain: aptPresaleRemain, aptPresaleList: aptPresaleList, aptPresaleBuy: aptPresaleBuy,

    /* 대원 · 방 체류 */
    innRoster: innRoster, personState: personState, memberFlags: memberFlags, isFieldMember: isFieldMember,

    /* 스태미나 [제안값] */
    staminaMaxFor: staminaMaxFor, getStamina: getStamina, setStamina: setStamina, spendStamina: spendStamina,
    recoverStamina: recoverStamina, isResting: isResting, autoRestOf: autoRestOf, staminaRecoveryPerHour: staminaRecoveryPerHour,
    tickStamina: tickStamina,

    /* 자율 수련 */
    trainerPct: trainerPct, trainMul: trainMul, trainBaseExp: trainBaseExp, trainGainFor: trainGainFor,
    trainTick: trainTick, tick: tick, defaultGrantExp: defaultGrantExp, grantExp: grantExp,

    /* 관계 호환 */
    pairKey: pairKey, relAddCompat: relAddCompat, relDominantCompat: relDominantCompat, innRelationStep: innRelationStep,

    /* 리더 지지 · 어필 */
    leaderLoyalty: leaderLoyalty, setBacker: setBacker, toggleBacker: toggleBacker,
    leaderPersGroup: leaderPersGroup, appealPolicy: appealPolicy, leaderDecideAppeal: leaderDecideAppeal, candPower: candPower,

    /* 버프 */
    restLoungeMul: restLoungeMul, expedRewardMul: expedRewardMul, allStatMul: allStatMul, buffSummary: buffSummary,
    buffsFor: buffsFor, activeBuffs: activeBuffs,

    /* 인테리어 변형 */
    aptHouseNoFor: aptHouseNoFor, innMagicVariant: innMagicVariant, innIsMagic: innIsMagic, innSpotSet: innSpotSet
  };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = Jiu3dAgit;
