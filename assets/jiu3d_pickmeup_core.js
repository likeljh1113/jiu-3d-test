/* ═══════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D (jiu3d_v5_save) — v90 픽미업 코어 모듈
   jiu3d_pickmeup_core.js  ·  VERSION 1.0.0-v90  ·  의존성 0 (브라우저 / quickjs)

   구 2D 《지우 온라인》(v90 · work/aden-idle-rpg/parts) 의 살아 있는 AI / 픽미업
   핵심 시스템을 그대로 추출한 **순수 로직 모듈**이다.
     · 원정 (자율 팀 편성 · 원정 목표 15종 · 보상 · 부상/휴식 · 전몰 24h · 긴급 귀환)
     · 관계망 16종 (긍정 관계 자율 원정 시너지 · 적대 관계 폭주 결투)
     · 스토리 타임라인 (150건 · 필터 전체/대화/아이템/관계·결투/원정)
     · 스태미나 / 여관방 훈련장 회복 루프  (★ 스태미나는 v90 코드에 없음 → 제안값, STAMINA 주석 참고)
     · 쟁탈 어필 자동 위임(리더 판단 · v90 v11AppealPolicy/v11LeaderDecideAppeal 그대로)
     · 마스터 자연어 대화 지시 스키마 (v90 미구현 → v5.3 대비 인터페이스만 정리, BIBLE.md 확정 사양 기반)

   ■ 저장 방식 (v5.2 이식 규칙)
     · 새 저장 키를 만들지 않는다. 호스트의 `jiu3d_v5_save` 객체 안에
       `save.pickmeup` 서브 객체 하나만 붙는다. (saveNow() 가 Object.assign 으로 그대로 저장)
     · 초기화:  var pm = Jiu3dPickMeUp.init(save, Date.now());
     · 틱:      setInterval(function(){ Jiu3dPickMeUp.tick(save, Date.now()); }, 1200);
     · 원정으로 떠난 캐릭터는 `c.inExpedition=true · c.channel='expedition'` 로 표시되고,
       메인 3D 필드/파티 렌더링·타 유저 조우 대상에서 제외된다. (원정 전용 채널 원칙 #50334)
       → v5.2 렌더 루프는 `Jiu3dPickMeUp.mainChannelPartyIds(save)` / `shouldRenderOnField(save,id)` 사용.
     · 원정 진행은 이 모듈의 경량 백그라운드 시뮬레이션(타이머·확률 판정·보상 적립·로그)만
       돌고, 3D 오브젝트·드로우콜·물리 충돌은 0% 이다. 완료/귀환 시 채널 플래그를 되돌리고
       보상·관계·스토리를 반영한다.

   ■ 표기 규칙
     · `[v90 원본]`  : parts/*.html 에서 그대로 옮긴 상수·공식·문구
     · `[제안값]`    : v90 에서 찾지 못해 이식용으로 제안하는 수치 (PORT_PLAN_V52.md 에도 구분 표기)
   ═══════════════════════════════════════════════════════════════════════════ */
var Jiu3dPickMeUp = (function () {
  'use strict';

  var VERSION = '1.0.0-v90';
  var SCHEMA = 'jiu3d_pickmeup_v1';
  var SUBKEY = 'pickmeup';
  var MAIN_CHANNEL = 'main';
  var EXPEDITION_CHANNEL = 'expedition';

  /* ─────────────────────────────────────────────────────────────────────────
     0. 설정 (호스트가 configure 로 주입 가능 · 전부 선택)
     ───────────────────────────────────────────────────────────────────────── */
  var CONFIG = {
    now: null,            /* function(){ return ms }  (없으면 Date.now) */
    rng: null,            /* function(){ return 0..1 } (없으면 Math.random) */
    expNeed: null,        /* function(lv){ return need } (없으면 v90 EXP_NEED_TABLE) */
    getPower: null,       /* function(save, char){ return number } (없으면 combatPower 폴백) */
    hooks: {}             /* makeGear / grantGear / canEquip / addLumen / addTickets / addPotions / onLevelUp / onChannelChange / onFallen / onFallenExpire / onLog */
  };
  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = cfg.now;
    if (cfg.rng !== undefined) CONFIG.rng = cfg.rng;
    if (cfg.expNeed !== undefined) CONFIG.expNeed = cfg.expNeed;
    if (cfg.getPower !== undefined) CONFIG.getPower = cfg.getPower;
    if (cfg.hooks) { Object.keys(cfg.hooks).forEach(function (k) { CONFIG.hooks[k] = cfg.hooks[k]; }); }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.rng = null; CONFIG.expNeed = null; CONFIG.getPower = null; CONFIG.hooks = {};
  }
  function nowOf(opt) { return (opt && typeof opt.now === 'number') ? opt.now : (CONFIG.now ? CONFIG.now() : Date.now()); }
  function rngOf(opt) { return (opt && typeof opt.rng === 'function') ? opt.rng : (CONFIG.rng || Math.random); }
  function hook(name) { var h = CONFIG.hooks && CONFIG.hooks[name]; return (typeof h === 'function') ? h : null; }

  /* ─────────────────────────────────────────────────────────────────────────
     1. [v90 원본] 관계망 16종 · 스토리 · 원정 · 여관 · 결투 상수
     ───────────────────────────────────────────────────────────────────────── */
  var REL_KINDS = ['친구', '죽마고우', '원수', '경계대상', '연인', '애인', '전우', '사제', '라이벌', '동경', '의형제', '빚진 사이', '앙숙', '짝사랑', '보호 대상', '호위'];
  var REL_POSITIVE = { '친구': 1, '죽마고우': 1, '연인': 1, '애인': 1, '전우': 1, '사제': 1, '동경': 1, '의형제': 1, '빚진 사이': 1, '보호 대상': 1, '호위': 1, '짝사랑': 1 };
  var REL_HOSTILE = { '원수': 1, '앙숙': 1, '경계대상': 1 };
  var REL_META = {
    '친구':      { icon: '🤝', color: '#8fe6a6', memo: '같이 원정 다니며 쌓은 우정 — 같은 팀 제안 우선' },
    '죽마고우':  { icon: '🫂', color: '#7dffcf', memo: '어릴 적부터 함께한 듯한 단짝 — 같은 팀 제안 최우선' },
    '원수':      { icon: '🔥', color: '#ff4d4d', memo: '되돌릴 수 없는 원한 — 만나면 폭주 결투 위험' },
    '경계대상':  { icon: '👁', color: '#ffa04a', memo: '서로를 경계하는 사이 — 폭주해도 10% 미만 부상까지' },
    '연인':      { icon: '💞', color: '#ff8ac8', memo: '서로가 서로에게 설레는 사이 — 같은 팀 제안 우선' },
    '애인':      { icon: '💘', color: '#ff6ab0', memo: '연인을 넘어선 애인 — 같은 팀 제안 최우선' },
    '전우':      { icon: '🛡', color: '#6fc4ff', memo: '같은 원정에서 생사를 건 전우 — 같은 팀 제안 우선' },
    '사제':      { icon: '📖', color: '#e8c97a', memo: '훈련장에서 함께 수련한 사제 — 같은 팀 제안 우선' },
    '라이벌':    { icon: '⚔', color: '#9fc7ff', memo: '서로를 이기려는 라이벌 — 결투로 단련되는 사이' },
    '동경':      { icon: '✨', color: '#c9a2e8', memo: '닮고 싶고 따라가고 싶은 동경의 대상 — 같은 팀 우선' },
    '의형제':    { icon: '🍶', color: '#d8a86a', memo: '피보다 진한 의형제 — 같은 팀 우선' },
    '빚진 사이': { icon: '🧾', color: '#c7c28a', memo: '신세를 진 사이 — 은혜를 갚으려 같이 다님' },
    '앙숙':      { icon: '😤', color: '#ff7a5a', memo: '만나기만 하면 티격태격 앙숙 — 폭주 결투 위험' },
    '짝사랑':    { icon: '🌙', color: '#ffb3d6', memo: '짝사랑하는 마음 — 같은 팀 제안 우선' },
    '보호 대상': { icon: '🕊', color: '#9fe6b0', memo: '꼭 지켜 주고 싶은 보호 대상 — 같은 팀 제안 우선' },
    '호위':      { icon: '🛡', color: '#8fd3ff', memo: '전담 호위 — 같은 팀 제안 우선' }
  };
  var REL_FORM_AT = 12;   /* [v90 원본] 이 점수 이상부터 관계 성립 */

  var STORY_CATS = [
    { id: 'all',  name: '전체',      icon: '📖' },
    { id: 'talk', name: '대화',      icon: '💬' },
    { id: 'item', name: '아이템',    icon: '🎁' },
    { id: 'rel',  name: '관계·결투', icon: '⚔' },
    { id: 'exped',name: '원정',      icon: '🎒' }
  ];
  var STORY_MAX = 150;      /* [v90 원본] 최신 150건 */
  var STORY_TEXT_MAX = 400; /* [v90 원본] text slice(0,400) */
  var STORY_ACTORS_MAX = 4; /* [v90 원본] actors slice(0,4) */
  var STORY_DISPLAY_MAX = 120; /* [v90 원본] renderStoryPanel filtered.slice(0,120) */

  var EXPED_MAX_TEAMS = 2;                  /* [v90 원본] 최대 2팀 동시 */
  var EXPED_TEAM_SIZE = 1;                  /* [v90 원본] 최소 1명 — 혼자서도 원정 출발 */
  var EXPED_TEAM_MAX = 3;                   /* [v90 원본] 1~3명 */
  var EXPED_REST_MS = 10 * 60000;           /* [v90 원본] 귀환/사고 후 10분 휴식 */
  var EXPED_REQUEST_MIN_MS = 40 * 60000;    /* [v90 원본] 40~90분에 최대 2팀 요청 */
  var EXPED_REQUEST_MAX_MS = 90 * 60000;
  var EXPED_PENDING_TTL_MS = 90000;         /* [v90 원본] 카드 무시 판정 90초 */
  var EXPED_DUR_FLOOR_MIN = 60;             /* [v90 원본] 최소 1시간 */
  var EXPED_DUR_CEIL_MIN = 36 * 60;         /* [v90 원본] 최대 36시간 */
  var EXPED_DUR_CHOICES = [60, 180, 360, 720, 1440, 2160]; /* [v90 원본] 1h·3h·6h·12h·24h·36h */
  var EXPED_ACC_BASE = 25, EXPED_GREAT = 15;/* [v90 원본] 사고 25% / 대성공 15% / 성공 나머지 */
  var EXPED_INJURY_MS = 24 * 3600 * 1000;   /* [v90 원본] 부상 24시간 휴식 */
  var FALLEN_MS = 24 * 3600 * 1000;         /* [v90 원본] 전몰 24시간 유예 */
  var V11_FALLEN_MS = FALLEN_MS;
  var V11_INJURY_MS = EXPED_INJURY_MS;
  var EXPED_DUR_FACTOR_MIN = 0.6, EXPED_DUR_FACTOR_MAX = 1.8; /* [v90 원본] 리더 성향·야망·전투력 시간 보정 */
  var EXPED_DUR_PERS_BIAS = { /* [v90 원본] 리더 성향별 시간 편향 */
    passion: 0.24, hotblooded: 0.28, greedy: 0.22, honor: 0.20, competitive: 0.18, selfish: 0.14, collector: 0.10, spendthrift: 0.08,
    chatty: 0.06, playful: 0.06, tsundere: 0.04, perfectionist: 0.04, cold: 0.0, silent: -0.04, possessive: -0.06, ascetic: -0.08,
    practical: -0.10, frugal: -0.12, cautious: -0.18, lazy: -0.24,
    devout: -0.02, strategist: -0.06, brave: 0.18, timid: -0.16, stubborn: 0.04, romantic: 0.04, cheerful: 0.10, sharp: 0.02,
    sturdy: 0.0, swift: 0.16, studious: -0.02, mercenary: 0.14, guardian: -0.08, sly: 0.08, wild: 0.22, principled: -0.06,
    wanderer: 0.10, mystic: -0.04, vengeful: 0.16, fatalist: 0.06, liar: 0.02, traitor: 0.12, coward: -0.22
  };
  var EXPED_SOLO_PERS = { cautious: 1, cold: 1, silent: 1, tsundere: 0.6, perfectionist: 0.7, ascetic: 0.8, practical: 0.7, frugal: 0.6, selfish: 0.5, possessive: 0.45, timid: 0.9, studious: 0.6, mystic: 0.7, principled: 0.6, stubborn: 0.5, coward: 0.6, traitor: 0.4, liar: 0.3 };
  var EXPED_SOCIAL_PERS = { chatty: 1, playful: 1, honor: 0.9, passion: 0.85, hotblooded: 0.7, competitive: 0.6, spendthrift: 0.55, greedy: 0.5, collector: 0.4, cheerful: 1, romantic: 0.7, brave: 0.5, mercenary: 0.5, wanderer: 0.6, liar: 0.7, traitor: 0.3, coward: 0.2 };
  var EXPED_BOLD_PERS = { hotblooded: 1, passion: 0.8, competitive: 0.7, honor: 0.6, greedy: 0.6, tsundere: 0.25, selfish: 0.3, brave: 0.9, wild: 0.8, vengeful: 0.6, stubborn: 0.4, mercenary: 0.4, traitor: 0.5, liar: 0.2 };
  var EXPED_TIMID_PERS = { cautious: 1, lazy: 1, cold: 0.8, silent: 0.7, practical: 0.6, frugal: 0.6, perfectionist: 0.5, ascetic: 0.4, timid: 1, principled: 0.4, studious: 0.4, guardian: 0.5, coward: 1.3 };

  var MOB_EXP_MUL = 1.5; /* [v90 원본] 03_data.html */
  var EXPED_EXP_MULT_BY_ZONE = { 1: 10, 2: 6, 3: 4, 4: 3, 5: 2.5, 6: 2, 7: 6, 8: 3, 9: 4, 10: 3, 11: 1.8 }; /* [v90 원본 · v90 신규 3지역 append 포함] */
  var V90_HUNT_ORDER = [1, 2, 9, 3, 10, 4, 5, 6, 11]; /* [v90 원본] 9지역 스토리 순서 */
  var V90_ZP = { 1: 1, 2: 2, 9: 2.5, 3: 3, 10: 3.5, 4: 4, 5: 5, 6: 6, 11: 7, 7: 2, 8: 4 }; /* [v90 원본] 지역 파워 오디널 */
  var V90_TIER = { 1: 1, 2: 2, 9: 3, 3: 3, 10: 4, 4: 4, 5: 5, 6: 6, 11: 7, 7: 2, 8: 4 }; /* [v90 원본] */
  /* [v90 원본] ZONES — 원정이 쓰는 필드 데이터(이름·권장 Lv·단계 Lv·offline 보상 원본) */
  var ZONES = {
    1:  { id: 1,  mark: '①', name: '말하는 섬 들판', recLv: 1,  recMax: 7,  offline: { aden: 260, exp: 680 },
          stages: [{ key: 'entry', name: '초입', lv: [1, 2] }, { key: 'mid', name: '중입', lv: [3, 4] }, { key: 'deep', name: '말입', lv: [5, 7] }] },
    2:  { id: 2,  mark: '②', name: '글루디오 던전', recLv: 8, recMax: 16, offline: { aden: 750, exp: 1950 },
          stages: [{ key: 'entry', name: '초입', lv: [8, 10] }, { key: 'mid', name: '중입', lv: [11, 13] }, { key: 'deep', name: '말입', lv: [14, 16] }] },
    9:  { id: 9,  mark: '③', name: '개미굴', recLv: 17, recMax: 26, offline: { aden: 1100, exp: 2800 },
          stages: [{ key: 'entry', name: '초입', lv: [17, 19] }, { key: 'mid', name: '중입', lv: [20, 23] }, { key: 'deep', name: '말입', lv: [24, 26] }] },
    3:  { id: 3,  mark: '④', name: '기란 성채 폐허', recLv: 17, recMax: 28, offline: { aden: 2200, exp: 5800 },
          stages: [{ key: 'entry', name: '초입', lv: [17, 20] }, { key: 'mid', name: '중입', lv: [21, 24] }, { key: 'deep', name: '말입', lv: [25, 28] }] },
    10: { id: 10, mark: '⑤', name: '요정의 안개숲', recLv: 27, recMax: 40, offline: { aden: 3200, exp: 8500 },
          stages: [{ key: 'entry', name: '초입', lv: [27, 30] }, { key: 'mid', name: '중입', lv: [31, 35] }, { key: 'deep', name: '말입', lv: [36, 40] }] },
    4:  { id: 4,  mark: '⑥', name: '용의 계곡', recLv: 29, recMax: 43, offline: { aden: 6500, exp: 17500 },
          stages: [{ key: 'entry', name: '초입', lv: [29, 33] }, { key: 'mid', name: '중입', lv: [34, 38] }, { key: 'deep', name: '말입', lv: [39, 43] }] },
    5:  { id: 5,  mark: '⑦', name: '오만의 탑', recLv: 44, recMax: 58, offline: { aden: 19000, exp: 51000 },
          stages: [{ key: 'entry', name: '초입', lv: [44, 48] }, { key: 'mid', name: '중입', lv: [49, 53] }, { key: 'deep', name: '말입', lv: [54, 58] }] },
    6:  { id: 6,  mark: '⑧', name: '심연의 제단', recLv: 59, recMax: 75, offline: { aden: 47500, exp: 128000 },
          stages: [{ key: 'entry', name: '초입', lv: [59, 63] }, { key: 'mid', name: '중입', lv: [64, 68] }, { key: 'deep', name: '말입', lv: [69, 75] }] },
    11: { id: 11, mark: '⑨', name: '붉은 안개 협곡', recLv: 76, recMax: 92, offline: { aden: 82000, exp: 220000 },
          stages: [{ key: 'entry', name: '초입', lv: [76, 81] }, { key: 'mid', name: '중입', lv: [82, 87] }, { key: 'deep', name: '말입', lv: [88, 92] }] },
    /* 보스 전용존 2개 — v90 expedPickZoneStage 대상에서 제외 (자율 원정은 V90_HUNT_ORDER 9지역만) */
    7:  { id: 7, mark: '💀', name: '오크 부족 회랑', recLv: 6, recMax: 10, bossOnly: true, offline: { aden: 750, exp: 1950 }, stages: null },
    8:  { id: 8, mark: '💀', name: '대패왕의 투기장', recLv: 17, recMax: 24, bossOnly: true, offline: { aden: 6500, exp: 17500 }, stages: null }
  };
  var RARITY_RANK = { common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4, hidden: 5 };
  var RARITY_NAME = { common: '일반', uncommon: '매직', rare: '희귀', epic: '영웅', legend: '전설', hidden: '히든' };
  var GEAR_SLOT_NAMES = { weapon: '주무기', subweapon: '보조무기', helm: '투구', armor: '갑옷', boots: '신발', cloak: '망토', necklace: '목걸이', ring: '반지', earring: '귀걸이', belt: '벨트' };
  var GEAR_GOAL_SLOTS = ['weapon', 'armor', 'helm', 'boots', 'cloak', 'necklace', 'ring', 'earring', 'belt']; /* [v90 원본] expedGoal gear 슬롯 목록 */
  var GEAR_SLOT_KEYS = ['weapon', 'subweapon', 'helm', 'armor', 'boots', 'cloak', 'necklace', 'ring', 'earring', 'belt'];

  /* [v90 원본] 여관방 아지트 6등급 · 방 10개 */
  var V11_TIERS = [
    { idx: 0, region: '지방', regionKey: 'local',  city: '말하는 섬', grade: 'common',   gradeName: '일반', tag: '보급', pyeong: 10, basePrice: 0,         marketMult: 1.0, rooms: 2,  color: '#cfd6e2', desc: '공동 숙소 1 · 식당', buff: '기본 보급 여관 — 무료' },
    { idx: 1, region: '지방', regionKey: 'local',  city: '말하는 섬', grade: 'uncommon', gradeName: '매직', tag: '',     pyeong: 18, basePrice: 500000,    marketMult: 1.0, rooms: 4,  color: '#5fe08a', desc: '+ 개인 숙소 2 · ⚔ 훈련장 해금', buff: '훈련장 자율 수련 EXP 해금' },
    { idx: 2, region: '경기', regionKey: 'gyeonggi', city: '글루디오', grade: 'rare',   gradeName: '희귀', tag: '',     pyeong: 28, basePrice: 3000000,   marketMult: 1.0, rooms: 6,  color: '#4aa2ff', desc: '+ 개인 숙소 3 · 휴식 라운지', buff: '휴식 라운지 — 부상 회복 +20%' },
    { idx: 3, region: '경기', regionKey: 'gyeonggi', city: '기란',    grade: 'epic',    gradeName: '영웅', tag: '',     pyeong: 38, basePrice: 15000000,  marketMult: 1.0, rooms: 8,  color: '#ff4d57', desc: '+ 대장간/장비실 · 서고/스킬 수련실', buff: '수련 EXP +20%' },
    { idx: 4, region: '서울', regionKey: 'seoul',  city: '아덴 성',   grade: 'legend',  gradeName: '전설', tag: '',     pyeong: 48, basePrice: 80000000,  marketMult: 1.0, rooms: 9,  color: '#c07cff', desc: '+ 작전실/회의실', buff: '원정·결투 보상 +15%' },
    { idx: 5, region: '서울', regionKey: 'seoul',  city: '아덴 성',   grade: 'hidden',  gradeName: '히든', tag: '',     pyeong: 60, basePrice: 300000000, marketMult: 1.0, rooms: 10, color: '#ffd25a', desc: '+ 특실/펜트하우스 (방 10개 풀개방)', buff: '최상급 버프 — 전 능력 +10% · 수련 EXP +50%' }
  ];
  var V11_ROOMS = [
    { n: 1,  name: '공동 숙소 1',      icon: '🛏', grade: 'common',   gradeName: '일반', unlock: 0, eff: '부상 아바타 휴식 자리' },
    { n: 2,  name: '식당',            icon: '🍽', grade: 'common',   gradeName: '일반', unlock: 0, eff: '여관 생활 대화 발생' },
    { n: 3,  name: '개인 숙소 2',      icon: '🛏', grade: 'uncommon', gradeName: '매직', unlock: 1, eff: '휴식 자리 +1' },
    { n: 4,  name: '훈련장',          icon: '⚔', grade: 'uncommon', gradeName: '매직', unlock: 1, eff: '자율 수련 — 원정 안 간 대기 아바타가 주기적으로 +EXP' },
    { n: 5,  name: '개인 숙소 3',      icon: '🛏', grade: 'rare',     gradeName: '희귀', unlock: 2, eff: '휴식 자리 +1' },
    { n: 6,  name: '휴식 라운지',      icon: '🛁', grade: 'rare',     gradeName: '희귀', unlock: 2, eff: '부상 회복 +20%' },
    { n: 7,  name: '대장간/장비실',    icon: '🔨', grade: 'epic',     gradeName: '영웅', unlock: 3, eff: '수련 EXP +20%' },
    { n: 8,  name: '서고/스킬 수련실', icon: '📚', grade: 'epic',     gradeName: '영웅', unlock: 3, eff: '수련 EXP +20%' },
    { n: 9,  name: '작전실/회의실',    icon: '🗺', grade: 'legend',   gradeName: '전설', unlock: 4, eff: '원정 보상 +15%' },
    { n: 10, name: '특실/펜트하우스',  icon: '👑', grade: 'hidden',   gradeName: '히든', unlock: 5, eff: '최상급 버프 — 전 능력 +10% · 수련 EXP +50%' }
  ];
  var INN_TRAIN_TICK_MS = 12000; /* [v90 원본] 훈련장 자율 수련 틱 12초 */
  var INN_TRAIN_SHOW_MS = 16000; /* [v90 원본] 수련중 표시 16초 */

  /* [v90 원본] 쟁탈 어필 자동 위임 · 결투 안전 규칙 */
  var APPEAL_DELEGATE_MS = 45000;        /* 일반·매직 쟁탈 어필 — 이 시간 지나면 리더가 자동 판정 */
  var APPEAL_LEGACY_MS = 9000;           /* 단일 후보 — 기존 9초 유지 */
  var DUEL_SAFE_STOP_PCT = 30;           /* 일반 결투·PVP 아레나·리더 도전: HP 30% 도달 시 안전 중단 */
  var DUEL_INJURY_LINE_PCT = 10;         /* 원한 결투: 패배자 잔여 HP 10% 미만 → 부상 / 0% → 전몰 */
  var DUEL_BERSERK_BASE_PCT = 30;        /* 적대 관계 폭주 기본 확률 30% */
  var DUEL_BERSERK_MIN_PCT = 5;
  var DUEL_BERSERK_MAX_PCT = 65;

  /* [v90 원본] 성향 궁합 행렬 (PERS_ORDER 64종 · 20×20 원본 + hash 채움) */
  var PERS_ORDER = ['passion', 'cautious', 'greedy', 'lazy', 'perfectionist', 'hotblooded', 'chatty', 'cold', 'playful', 'silent', 'selfish', 'collector', 'frugal', 'honor', 'practical', 'spendthrift', 'possessive', 'ascetic', 'competitive', 'tsundere',
    'devout', 'strategist', 'brave', 'timid', 'stubborn', 'romantic', 'cheerful', 'sharp', 'sturdy', 'swift', 'studious', 'mercenary', 'guardian', 'sly', 'wild', 'principled', 'wanderer', 'mystic', 'vengeful', 'fatalist', 'liar', 'traitor', 'coward',
    'celibate', 'solomania', 'misfit', 'psychopath', 'corpsecollector', 'killurge', 'justicar', 'villain', 'devilworshiper', 'awakened', 'immortal', 'fatelord', 'transcendent', 'goddessenvoy',
    'heroic', 'unbroken', 'benevolent', 'vanguard', 'sage', 'sageking', 'destroyer', 'santa'];
  var CHEM_MATRIX_SEED = [
    'GNNXNXGXGNNNXGNGNXGN', 'NGNGGXNGNGXGGNGXGGXN', 'NNGGXNGNGNGNNGNNNNGG', 'XGGGXNGNGGGNNXNNNNXN', 'NGXXGXNGNGNGGNGXGNNG',
    'XXNNXGGXGXGNXNXNXXGN', 'GNGGNGGNGXGNNNNGNXNN', 'XGNNGXNGNGXGGNGXGGXN', 'GNGGNGGNGNGNNNNGNXNN', 'NGNGGXXGNGNGGNGXGGXG',
    'NXGGNGGXGNNNNGNGNXGN', 'NGNNGNNGNGNGGGGNGGNG', 'XGNNGXNGNGNGGNGXGGNG', 'GNGXNNNNNNGGNGNNNNGG', 'NGNNGXNGNGNGGNGNGGNG',
    'GXNNXNGXGXGNXNNGNXNN', 'NGNNGXNGNGNGGNGNGGNG', 'XGNNNXXGXGXGGNGXGGXN', 'GXGXNGNXNXGNNGNNNXGN', 'NNGNGNNNNGNGGGGNGNNG'
  ];
  var CHEM_INFO = {
    G: { key: 'great',   name: '찰떡궁합', short: '찰떡', desc: '서로 믿고 챙기는 최고의 호흡! 공격력 +5%, 아덴 획득 +5% 시너지.' },
    N: { key: 'neutral', name: '무난함',   short: '무난', desc: '나쁘지도 좋지도 않은 평범한 호흡.' },
    X: { key: 'clash',   name: '삐걱거림', short: '삐걱', desc: '성향이 안 맞아 자주 티격태격해요. 시너지는 없습니다.' }
  };
  var PERS_NEMESIS = { devilworshiper: 'goddessenvoy', goddessenvoy: 'devilworshiper' }; /* [v90 원본] 숙적 */
  var CHEM_MATRIX = (function () {
    var n = PERS_ORDER.length, old = CHEM_MATRIX_SEED, rows = [];
    for (var i = 0; i < n; i++) {
      var s = '';
      for (var j = 0; j < n; j++) {
        if (i < old.length && j < (old[i] || '').length) { s += old[i].charAt(j); continue; }
        if (i === j) { s += 'G'; continue; }
        var a = PERS_ORDER[i], b = PERS_ORDER[j];
        var key = (a < b) ? (a + '|' + b) : (b + '|' + a);
        var h = hash01('chem40|' + key);
        s += (h < 0.22 ? 'G' : (h >= 0.80 ? 'X' : 'N'));
      }
      rows.push(s);
    }
    return rows;
  })();

  /* [v90 원본] 경험치표 — 3D 호스트는 configure({expNeed: expNeed}) 로 EXP_TABLE_V5 주입 (기본은 v90 표) */
  var EXP_NEED_TABLE = [0,
    125, 175, 200, 250, 546, 1105, 1695, 2465, 3439, 4641,
    6095, 7825, 9855, 12209, 14911, 17985, 21455, 25345, 29679, 34481,
    39775, 45585, 51935, 58849, 66351, 74465, 83215, 92625, 102719, 113521,
    125055, 137345, 150415, 164289, 178991, 194545, 210975, 228305, 246559, 265761,
    285935, 307105, 329295, 352529, 729360, 1508416, 3495263, 9912189
  ];
  var EXP_NEED_LV49_PLUS = 36065092;
  function defaultExpNeed(lv) {
    lv = Math.max(1, Math.floor(lv || 1));
    if (lv >= 49) return EXP_NEED_LV49_PLUS;
    return EXP_NEED_TABLE[lv] || EXP_NEED_LV49_PLUS;
  }
  function expNeedOf(lv) { return CONFIG.expNeed ? CONFIG.expNeed(lv) : defaultExpNeed(lv); }

  /* ─────────────────────────────────────────────────────────────────────────
     2. [제안값 — v90 미발견] 스태미나 (BIBLE.md 25행: CON·STR·WIS 기반)
        v90 parts/*.html 에는 STAMINA 구현이 전혀 없다(BIBLE 한 줄만 존재).
        → 이식 v5.2 에서 바로 쓸 수 있게 아래 수치를 "제안값"으로 고정한다.
        모든 값은 STAMINA 객체 하나에서 조정 가능.
     ───────────────────────────────────────────────────────────────────────── */
  var STAMINA = {
    proposal: true,               /* v90 미발견 · 제안값 표시 */
    base: 60,                     /* 최대 스태미나 = 60 + CON×4 + STR×2 + WIS×3 */
    conMul: 4,
    strMul: 2,
    wisMul: 3,
    min: 40,
    max: 600,
    expedPerHour: 8,              /* 원정: 시간당 8 소모 (1h=8 · 3h=24 · 6h=48 · 12h=96 · 24h=192 · 36h=288) */
    trainPerHour: 2,              /* 훈련장 자율 수련: 시간당 2 소모 ("최소한으로만") */
    recoverBasePerHour: 20,       /* 여관 침대·휴식 라운지 휴식 회복: 시간당 20 + 등급당 4 */
    recoverTierPerHour: 4,
    restLoungeMul: 1.2,           /* 희귀(2등급)+ 휴식 라운지 — 회복 +20% (v90 방 효과 문구와 동일) */
    autoRestAtZero: true          /* 바닥(0) → 자동 휴식 전환 */
  };

  /* ─────────────────────────────────────────────────────────────────────────
     3. 유틸
     ───────────────────────────────────────────────────────────────────────── */
  function hash01(str) { /* [v90 원본 05_engine hash01] FNV-1a */
    var h = 2166136261, s = String(str || '');
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return (h % 10000) / 10000;
  }
  function clamp(v, a, b) { v = Number(v); if (!isFinite(v)) v = a; return Math.max(a, Math.min(b, v)); }
  function clampInt(v, a, b) { v = Math.round(Number(v) || 0); return Math.max(a, Math.min(b, v)); }
  function pick(arr, rng) { return arr[Math.floor((rng ? rng() : Math.random()) * arr.length) % arr.length]; }
  function fmtNum(n) { n = Math.round(Number(n) || 0); return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function clone(o) { try { return JSON.parse(JSON.stringify(o)); } catch (e) { return null; } }
  function isObj(x) { return !!x && typeof x === 'object' && !Array.isArray(x); }
  function num(v, d) { v = Number(v); return isFinite(v) ? v : d; }
  function charList(save) { return (save && Array.isArray(save.owned)) ? save.owned : []; }
  function charById(save, id) {
    if (id == null) return null;
    var list = charList(save), sid = String(id);
    for (var i = 0; i < list.length; i++) { var c = list[i]; if (c && String(c.id) === sid) return c; }
    return null;
  }
  function charName(save, id) { var c = charById(save, id); return c ? (c.name || '?') : ''; }
  function charPers(c) { return (c && (c.pers || c.trait)) || ''; }
  function charRarity(c) { return (c && (c.rarity || c.grade)) || 'common'; }
  function charJob(c) { return (c && (c.job || c.title || c.key)) || ''; }
  function charPower(save, c) {
    if (!c) return 0;
    if (CONFIG.getPower) { try { return Math.max(0, Math.round(Number(CONFIG.getPower(save, c)) || 0)); } catch (e) {} }
    if (typeof c.combatPower === 'number' && isFinite(c.combatPower)) return Math.max(0, Math.round(c.combatPower));
    if (typeof c.power === 'number' && isFinite(c.power)) return Math.max(0, Math.round(c.power));
    var lv = Math.max(1, c.lv || 1);
    return Math.round((Number(c.atk) || 12) * 2.5 + (Number(c.hpMax) || 120) * 0.12 + (Number(c.def) || 0) * 4 + lv * 5);
  }
  function persRarityOf(actor) {
    var k = actor && (actor.persRarity || (actor.char && actor.char.persRarity));
    return (k && PERS_RARITY_MUL[k]) ? k : 'common';
  }
  var PERS_RARITY_MUL = { common: 1.00, uncommon: 1.25, rare: 1.55, epic: 2.00, legend: 2.60, hidden: 3.40 }; /* [v90 원본] */
  function persBehaviorProfile(persKey, prKey) { /* [v90 원본 · 04_dialogue] */
    var pr = PERS_RARITY_MUL[prKey] ? prKey : 'common';
    var extra = PERS_RARITY_MUL[pr] - 1;
    function r2(v) { return Math.round(v * 100) / 100; }
    return {
      key: persKey, pr: pr, mul: PERS_RARITY_MUL[pr],
      challengeMul: r2(1 + extra * 0.35),
      greedMul: r2(1 + extra * 0.30),
      expedMul: r2(1 + extra * 0.40),
      focusMul: r2(1 + extra * 0.25),
      loyaltyMul: r2(1 + extra * 0.20)
    };
  }
  function persNemesisPair(a, b) { return !!(a && b && PERS_NEMESIS[a] === b); }
  function chemKey(a, b) { /* [v90 원본] */
    var i = PERS_ORDER.indexOf(a), j = PERS_ORDER.indexOf(b);
    if (i < 0 || j < 0) return 'N';
    return (CHEM_MATRIX[i] && CHEM_MATRIX[i].charAt(j)) || 'N';
  }
  function chemInfo(code) { return CHEM_INFO[code] || CHEM_INFO.N; }
  /* [v90 원본] 찰떡궁합(G) 시너지: 공격력 +5% · 아덴 +5 (compStats/heroStats 에서 chemG 일 때) */
  function chemSynergy(persA, persB) {
    var code = chemKey(persA, persB);
    if (code === 'G') return { code: code, name: CHEM_INFO.G.name, atkPct: 5, adenPct: 5 };
    return { code: code, name: chemInfo(code).name, atkPct: 0, adenPct: 0 };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     4. 상태(save.pickmeup) 초기화 · 멤버
     ───────────────────────────────────────────────────────────────────────── */
  function defaultState(now) {
    now = now || nowOf();
    return {
      v: 1, schema: SCHEMA, createdAt: now, updatedAt: now, lastTickAt: now,
      seq: { team: 1, result: 1, story: 1, appeal: 1, order: 1, gear: 1 },
      members: {},
      expeds: {
        teams: [null, null],        /* 최대 2팀 (EXPED_MAX_TEAMS) */
        pending: null,              /* { at, expireAt, teams:[...] } */
        results: [],                /* 최근 8건 (v90 slice(-8)) */
        nextReqAt: 0,
        restUntil: {}               /* id -> ts (10분 휴식) */
      },
      relations: { v: 1, pairs: {} },
      story: { v: 1, seq: 0, items: [] },
      inn: { tier: 0, leaderBacker: false, trainers: {}, trainCount: 0, lastTrainAt: 0, nextHostileAt: 0, sales: {} },
      appeal: { cur: null },
      orders: { v: 1, items: [] },  /* v5.3 마스터 자연어 지시 (jiu_orders_v1) 인터페이스 */
      pendingRivalChallenge: null,
      metrics: {
        expedsApproved: 0, expedsDone: 0, expedsSuccess: 0, expedsGreat: 0, expedsAccidents: 0,
        expedsInjuries: 0, expedsFallen: 0, expedsRecalls: 0, expedsUnauth: 0, expedsRareMaster: 0,
        expedsGoalHits: 0, expedsGoalJudge: 0, expedsRetrieves: 0,
        hostileDuels: 0, hostileFallen: 0, hostileInjured: 0,
        trainCount: 0, appealsDelegated: 0
      },
      settings: { expedPermit: 'ask', autoHostile: true, staminaEnabled: true }
    };
  }
  function normalizeState(m, now) { /* 누락 필드 보정 (구/부분 저장 호환) */
    if (!isObj(m)) return defaultState(now);
    var d = defaultState(now);
    if (m.v !== 1) m.v = 1;
    if (m.schema !== SCHEMA) m.schema = SCHEMA;
    if (typeof m.createdAt !== 'number') m.createdAt = now;
    if (typeof m.updatedAt !== 'number') m.updatedAt = now;
    if (typeof m.lastTickAt !== 'number') m.lastTickAt = now;
    if (!isObj(m.seq)) m.seq = d.seq;
    ['team', 'result', 'story', 'appeal', 'order', 'gear'].forEach(function (k) { if (typeof m.seq[k] !== 'number' || m.seq[k] < 1) m.seq[k] = 1; });
    if (!isObj(m.members)) m.members = {};
    if (!isObj(m.expeds)) m.expeds = d.expeds;
    if (!Array.isArray(m.expeds.teams)) m.expeds.teams = [null, null];
    while (m.expeds.teams.length < EXPED_MAX_TEAMS) m.expeds.teams.push(null);
    m.expeds.teams = m.expeds.teams.slice(0, EXPED_MAX_TEAMS);
    if (!Array.isArray(m.expeds.results)) m.expeds.results = [];
    if (m.expeds.results.length > 8) m.expeds.results = m.expeds.results.slice(-8);
    if (!isObj(m.expeds.restUntil)) m.expeds.restUntil = {};
    if (typeof m.expeds.nextReqAt !== 'number' || !m.expeds.nextReqAt) m.expeds.nextReqAt = now + (40 + Math.floor(Math.random() * 51)) * 60000;
    if (m.expeds.pending !== undefined && m.expeds.pending !== null && !isObj(m.expeds.pending)) m.expeds.pending = null;
    if (!isObj(m.relations) || !isObj(m.relations.pairs)) m.relations = { v: 1, pairs: {} };
    if (!isObj(m.story) || !Array.isArray(m.story.items)) m.story = { v: 1, seq: 0, items: [] };
    if (typeof m.story.seq !== 'number') m.story.seq = 0;
    if (m.story.items.length > STORY_MAX) m.story.items = m.story.items.slice(m.story.items.length - STORY_MAX);
    if (!isObj(m.inn)) m.inn = d.inn;
    ['tier', 'trainCount', 'lastTrainAt', 'nextHostileAt'].forEach(function (k) { if (typeof m.inn[k] !== 'number') m.inn[k] = d.inn[k]; });
    if (!isObj(m.inn.trainers)) m.inn.trainers = {};
    if (!isObj(m.inn.sales)) m.inn.sales = {};
    if (typeof m.inn.leaderBacker !== 'boolean') m.inn.leaderBacker = !!m.inn.leaderBacker;
    if (!isObj(m.appeal)) m.appeal = { cur: null };
    if (!isObj(m.orders) || !Array.isArray(m.orders.items)) m.orders = { v: 1, items: [] };
    if (!isObj(m.metrics)) m.metrics = d.metrics;
    Object.keys(d.metrics).forEach(function (k) { if (typeof m.metrics[k] !== 'number') m.metrics[k] = 0; });
    if (!isObj(m.settings)) m.settings = d.settings;
    if (typeof m.settings.expedPermit !== 'string') m.settings.expedPermit = 'ask';
    if (typeof m.settings.autoHostile !== 'boolean') m.settings.autoHostile = true;
    if (typeof m.settings.staminaEnabled !== 'boolean') m.settings.staminaEnabled = true;
    return m;
  }
  function init(save, now, opts) {
    now = (typeof now === 'number') ? now : nowOf(opts);
    if (!save || typeof save !== 'object') throw new Error('Jiu3dPickMeUp.init(save): save 객체가 필요합니다');
    var m = save[SUBKEY];
    if (!isObj(m)) m = save[SUBKEY] = defaultState(now);
    else normalizeState(m, now);
    if (!m.expeds.nextReqAt) m.expeds.nextReqAt = now + rndExpedInterval(opts);
    /* 저장된 팀이 없어졌거나 채널 플래그가 어긋난 경우 자가 복구 */
    repairChannels(save, m, now);
    m.updatedAt = now;
    return m;
  }
  function stateOf(save, now, opts) {
    if (!save) return null;
    if (!isObj(save[SUBKEY])) return init(save, now, opts);
    var m = save[SUBKEY];
    if (m.schema !== SCHEMA) normalizeState(m, now != null ? now : nowOf(opts));
    return m;
  }
  function ensureMember(save, id, now) {
    var m = stateOf(save, now);
    var key = String(id);
    var mem = m.members[key];
    if (!isObj(mem)) {
      mem = m.members[key] = {
        id: key, stamina: null, injuredUntil: 0, fallenAt: 0, fallenUntil: 0, fallenExpired: false,
        fallenCause: '', fallenWhere: '', resting: false, autoRest: false, restUntil: 0,
        inExpedition: false, channel: MAIN_CHANNEL, expeditionId: null, teamNo: 0,
        ambition: 3, loyalty: null, greed: 3, trainingUntil: 0
      };
    }
    if (typeof mem.ambition !== 'number') mem.ambition = 3;
    if (typeof mem.greed !== 'number') mem.greed = 3;
    if (typeof mem.channel !== 'string') mem.channel = MAIN_CHANNEL;
    if (typeof mem.inExpedition !== 'boolean') mem.inExpedition = false;
    return mem;
  }
  function memberOf(save, id) { var m = stateOf(save); return m.members[String(id)] || null; }
  function actorOf(save, id) {
    var c = charById(save, id); if (!c) return null;
    var mem = ensureMember(save, c.id);
    return {
      key: String(c.id), id: String(c.id), name: c.name || '?', lv: Math.max(1, c.lv || 1),
      pers: charPers(c), rarity: charRarity(c), ambition: clampInt(mem.ambition || 3, 1, 5),
      power: charPower(save, c), job: charJob(c), stats: c.effStats || c.stats || {}, char: c, member: mem
    };
  }
  function ambitionOf(save, id) { var mem = memberOf(save, id); return mem ? clampInt(mem.ambition || 3, 1, 5) : 3; }
  function loyaltyOf(save, id) {
    var c = charById(save, id); if (!c) return 60;
    var mem = ensureMember(save, c.id);
    if (typeof mem.loyalty === 'number' && isFinite(mem.loyalty)) return clampInt(mem.loyalty, 0, 100);
    var seed = hash01(String(c.id) + '|loy');
    var loy = 55 + Math.floor(seed * 20);
    var pers = charPers(c);
    if (pers === 'traitor') loy = Math.max(15, loy - 22);
    else if (pers === 'coward') loy = Math.min(95, loy + 8);
    else if (pers === 'liar') loy = Math.max(20, loy - 6);
    mem.loyalty = clampInt(loy, 0, 100);
    return mem.loyalty;
  }
  function loyaltyAdd(save, id, d) { /* [v90 원본] loyaltyAdd(c,d) + 성향 등급 보정 */
    var c = charById(save, id); if (!c) return 0;
    var mem = ensureMember(save, c.id);
    var before = loyaltyOf(save, c.id);
    var lm = 1;
    try { lm = persBehaviorProfile(charPers(c), persRarityOf(c)).loyaltyMul || 1; } catch (e) { lm = 1; }
    var dd = (d > 0) ? Math.round(d * lm) : -Math.round(Math.abs(d) / Math.max(1, lm));
    mem.loyalty = clampInt(before + dd, 0, 100);
    return mem.loyalty - before;
  }
  function leaderLoyalty(save, opts) { /* [v90 원본] partyLoyaltyAvg 대응 */
    if (opts && opts.leaderId) return loyaltyOf(save, opts.leaderId);
    var ids = mainChannelIds(save);
    if (!ids.length) return 60;
    var s = 0; ids.forEach(function (id) { s += loyaltyOf(save, id); });
    return Math.round(s / ids.length);
  }

  /* ─────────────────────────────────────────────────────────────────────────
     5. 원정 전용 채널 분리 (#50334 — 마스터 확정)
        · 원정 팀 멤버는 c.inExpedition=true · c.channel='expedition' · c.expeditionId
        · 메인 3D 필드/파티 렌더링·타 유저 조우 대상에서 완전 제외
        · 완료/귀환 시 채널 플래그 제거 → 메인 채널 복귀
     ───────────────────────────────────────────────────────────────────────── */
  function applyChannelFlags(save, id, on, team) {
    var c = charById(save, id); var mem = ensureMember(save, id);
    if (on) {
      mem.inExpedition = true; mem.channel = EXPEDITION_CHANNEL; mem.expeditionId = team ? team.id : null; mem.teamNo = team ? team.no : 0; mem.resting = false;
      if (c) { c.inExpedition = true; c.channel = EXPEDITION_CHANNEL; c.expeditionId = team ? team.id : null; c.expeditionTeamNo = team ? team.no : 0; c.expeditionUntil = team ? team.until : 0; }
    } else {
      mem.inExpedition = false; mem.channel = MAIN_CHANNEL; mem.expeditionId = null; mem.teamNo = 0;
      if (c) { delete c.inExpedition; c.channel = MAIN_CHANNEL; delete c.expeditionId; delete c.expeditionTeamNo; delete c.expeditionUntil; }
    }
    mem.restUntil = Math.max(0, Number(mem.restUntil) || 0);
  }
  function repairChannels(save, m, now) {
    now = now || nowOf();
    m = m || stateOf(save, now);
    var active = {};
    (m.expeds.teams || []).forEach(function (t) { if (t && Array.isArray(t.slots)) t.slots.forEach(function (id) { active[String(id)] = t; }); });
    Object.keys(m.members).forEach(function (id) {
      var mem = m.members[id]; if (!mem) return;
      if (mem.inExpedition && !active[id]) applyChannelFlags(save, id, false);
      if (active[id] && !mem.inExpedition) applyChannelFlags(save, id, true, active[id]);
    });
    /* 채널 플래그만 남고 멤버 레코드가 없어진 캐릭터도 복구 */
    charList(save).forEach(function (c) {
      if (!c) return;
      var id = String(c.id);
      if (c.inExpedition && !active[id]) { delete c.inExpedition; c.channel = MAIN_CHANNEL; delete c.expeditionId; delete c.expeditionTeamNo; delete c.expeditionUntil; }
      if (!active[id] && !m.members[id] && c.channel === EXPEDITION_CHANNEL) c.channel = MAIN_CHANNEL;
    });
  }
  function isFallen(save, id) {
    var mem = memberOf(save, id);
    return !!(mem && ((mem.fallenUntil && mem.fallenUntil > nowOf()) || mem.fallenExpired));
  }
  function isInjured(save, id, now) {
    var mem = memberOf(save, id);
    return !!(mem && mem.injuredUntil && mem.injuredUntil > (now != null ? now : nowOf()));
  }
  function isInExpedition(save, id) {
    id = String(id);
    var mem = memberOf(save, id); var c = charById(save, id);
    if (mem && mem.inExpedition) return true;
    if (c && c.inExpedition === true) return true;
    return false;
  }
  function expeditionMemberIds(save) {
    var out = [], seen = {};
    var m = stateOf(save);
    m.expeds.teams.forEach(function (t) { if (t && Array.isArray(t.slots)) t.slots.forEach(function (id) { id = String(id); if (!seen[id]) { seen[id] = 1; out.push(id); } }); });
    Object.keys(m.members).forEach(function (id) { if (m.members[id] && m.members[id].inExpedition && !seen[id]) { seen[id] = 1; out.push(id); } });
    return out;
  }
  function isFieldEligible(save, id, now) { /* 메인 채널: 원정 중·부상 24h·전몰 유예·만료 캐릭터는 제외 */
    now = (typeof now === 'number') ? now : nowOf();
    if (isInExpedition(save, id)) return false;
    var mem = memberOf(save, id);
    if (!mem) return true;
    if (mem.fallenUntil && mem.fallenUntil > now) return false;
    if (mem.fallenExpired) return false;
    if (mem.injuredUntil && mem.injuredUntil > now) return false;
    return true;
  }
  function mainChannelIds(save, now) {
    var out = [], n = (typeof now === 'number') ? now : nowOf();
    charList(save).forEach(function (c) { if (c && isFieldEligible(save, c.id, n)) out.push(String(c.id)); });
    return out;
  }
  function mainChannelPartyIds(save, now) { /* 3D 필드 파티([카리나, ...save.party]) 를 메인 채널 기준으로 필터 */
    var party = ['karina'].concat(Array.isArray(save && save.party) ? save.party : []);
    var out = [], seen = {}, n = (typeof now === 'number') ? now : nowOf();
    party.forEach(function (id) { id = String(id); if (seen[id]) return; seen[id] = 1; if (isFieldEligible(save, id, n)) out.push(id); });
    return out;
  }
  function shouldRenderOnField(save, id, now) { return isFieldEligible(save, id, now); }
  function isEncounterTarget(save, id, now) { return isFieldEligible(save, id, now); } /* 원정 중·부상·전몰은 타 유저 조우 대상에서 제외 */

  /* ─────────────────────────────────────────────────────────────────────────
     6. [제안값] 스태미나
     ───────────────────────────────────────────────────────────────────────── */
  function statsOfChar(c) {
    var st = (c && (c.effStats || c.stats)) || {};
    return {
      con: num(st.con, 12), str: num(st.str, 12), dex: num(st.dex, 12),
      int: num(st.int, 11), wis: num(st.wis, 10), cha: num(st.cha, 10), luk: num(st.luk, 10)
    };
  }
  function staminaMaxFor(save, id) {
    var c = charById(save, id); if (!c) return STAMINA.min;
    var st = statsOfChar(c);
    var max = STAMINA.base + st.con * STAMINA.conMul + st.str * STAMINA.strMul + st.wis * STAMINA.wisMul;
    return Math.round(clamp(max, STAMINA.min, STAMINA.max));
  }
  function getStamina(save, id) {
    var mem = ensureMember(save, id);
    var max = staminaMaxFor(save, id);
    if (typeof mem.stamina !== 'number' || !isFinite(mem.stamina)) mem.stamina = max;
    mem.stamina = clamp(mem.stamina, 0, max);
    return mem.stamina;
  }
  function setStamina(save, id, v) {
    var mem = ensureMember(save, id);
    var max = staminaMaxFor(save, id);
    mem.stamina = clamp(Number(v) || 0, 0, max);
    if (STAMINA.autoRestAtZero) {
      if (mem.stamina <= 0) mem.autoRest = true;
      else if (mem.autoRest && mem.stamina >= max) mem.autoRest = false;
    }
    return mem.stamina;
  }
  function spendStamina(save, id, amount) {
    var before = getStamina(save, id);
    var after = setStamina(save, id, before - Math.max(0, Number(amount) || 0));
    return { before: before, after: after, spent: before - after, max: staminaMaxFor(save, id), autoRest: !!ensureMember(save, id).autoRest };
  }
  function recoverStamina(save, id, amount) {
    var before = getStamina(save, id);
    var after = setStamina(save, id, before + Math.max(0, Number(amount) || 0));
    return { before: before, after: after, gained: after - before, max: staminaMaxFor(save, id) };
  }
  function isResting(save, id, now) {
    now = now != null ? now : nowOf();
    var mem = memberOf(save, id); if (!mem) return false;
    if (mem.inExpedition || isInExpedition(save, id)) return false;
    if (mem.fallenUntil && mem.fallenUntil > now) return false;
    if (mem.injuredUntil && mem.injuredUntil > now) return true;
    if (mem.autoRest || mem.resting) return true;
    if (mem.restUntil && mem.restUntil > now) return true;
    return false;
  }
  function staminaRecoveryPerHour(tier) { /* [제안값] 평수·등급·휴식 라운지 높을수록 회복↑ (BIBLE 25행) */
    tier = clampInt(tier || 0, 0, V11_TIERS.length - 1);
    var rate = STAMINA.recoverBasePerHour + tier * STAMINA.recoverTierPerHour;
    if (tier >= 2) rate *= STAMINA.restLoungeMul; /* 희귀(2등급)+ 휴식 라운지 — +20% */
    return Math.round(rate * 100) / 100;
  }
  function tickStamina(save, now, dtMs) {
    now = (typeof now === 'number') ? now : nowOf();
    var m = stateOf(save);
    var tier = m.inn.tier || 0;
    var rate = staminaRecoveryPerHour(tier);
    var dtH = Math.max(0, Math.min(48 * 3600000, Number(dtMs) || 0)) / 3600000;
    var changed = [];
    charList(save).forEach(function (c) {
      if (!c) return;
      var id = String(c.id);
      var mem = ensureMember(save, id);
      var max = staminaMaxFor(save, id);
      var st = getStamina(save, id);
      if (dtH > 0 && isResting(save, id, now) && st < max && m.settings.staminaEnabled !== false) {
        var after = setStamina(save, id, st + rate * dtH);
        if (after !== st) changed.push({ id: id, before: st, after: after });
      } else if (mem.autoRest && st >= max) {
        mem.autoRest = false;
      }
    });
    return { ratePerHour: rate, dtMs: dtMs, changed: changed };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     7. 관계망 16종 (jiu_rel_v1 → save.pickmeup.relations)
     ───────────────────────────────────────────────────────────────────────── */
  function pairKey(a, b) { a = String(a); b = String(b); return a < b ? (a + '||' + b) : (b + '||' + a); }
  function relRecompute(rec) { /* [v90 원본] */
    var prev = rec.dom, best = '', bestScore = 0;
    REL_KINDS.forEach(function (k) {
      var sc = rec.s[k] || 0;
      if (sc >= REL_FORM_AT && (sc > bestScore || (sc === bestScore && k === prev))) { best = k; bestScore = sc; }
    });
    rec.dom = best;
    return { prev: prev, dom: best, score: bestScore };
  }
  function relAdd(save, idA, idB, kind, delta, opt) { /* [v90 원본 v11RelAdd] */
    opt = opt || {};
    if (REL_KINDS.indexOf(kind) < 0) return null;
    var A = actorOf(save, idA), B = actorOf(save, idB);
    if (!A || !B || A.key === B.key) return null;
    var nem = persNemesisPair(A.pers, B.pers);
    if (nem && delta > 0) { if (REL_HOSTILE[kind]) delta = Math.round(delta * 2.2); else if (REL_POSITIVE[kind]) delta = Math.max(1, Math.round(delta * 0.4)); }
    var m = stateOf(save);
    var pk = pairKey(A.key, B.key);
    var pairs = m.relations.pairs;
    var rec = pairs[pk] || (pairs[pk] = { s: {}, dom: '', at: 0 });
    if (!isObj(rec.s)) rec.s = {};
    rec.s[kind] = Math.max(0, Math.min(100, (rec.s[kind] || 0) + Math.round(delta)));
    rec.at = (opt.t != null ? opt.t : nowOf(opt));
    var rc = relRecompute(rec);
    if (rc.dom !== rc.prev && rc.dom) {
      var act = [{ name: A.name, rarity: A.rarity }, { name: B.name, rarity: B.rarity }];
      if (!rc.prev) pushStory(save, 'rel', '💞 ' + A.name + ' ↔ ' + B.name + ' — ‘' + rc.dom + '’ 관계 형성!', act, { t: opt.t, now: opt.now });
      else pushStory(save, 'rel', '💞 ' + A.name + ' ↔ ' + B.name + ' — ‘' + rc.prev + '’ → ‘' + rc.dom + '’로 관계가 깊어졌습니다', act, { t: opt.t, now: opt.now });
      if (!opt.silent && hook('onToast')) { try { hook('onToast')('💞 ' + A.name + ' ↔ ' + B.name + ' — ' + rc.dom + ' 관계' + (rc.prev ? ' (‘' + rc.prev + '’ → ‘' + rc.dom + '’)' : ' 형성')); } catch (e) {} }
    }
    return { dom: rc.dom, prev: rc.prev, score: rc.score };
  }
  function relSeed(save, idA, idB, kind, score, opt) { /* [v90 원본 v11RelSeed] */
    opt = opt || {};
    if (REL_KINDS.indexOf(kind) < 0) return null;
    var A = actorOf(save, idA), B = actorOf(save, idB);
    if (!A || !B || A.key === B.key) return null;
    var m = stateOf(save);
    var pk = pairKey(A.key, B.key);
    var rec = m.relations.pairs[pk] || (m.relations.pairs[pk] = { s: {}, dom: '', at: 0 });
    rec.s[kind] = Math.max(0, Math.min(100, Math.round(score != null ? score : 40)));
    rec.at = nowOf(opt);
    var rc = relRecompute(rec);
    if (rc.dom && rc.dom !== rc.prev) {
      var act = [{ name: A.name, rarity: A.rarity }, { name: B.name, rarity: B.rarity }];
      pushStory(save, 'rel', '💞 ' + A.name + ' ↔ ' + B.name + ' — ‘' + rc.dom + '’ 관계' + (rc.prev ? ' (‘' + rc.prev + '’ → ‘' + rc.dom + '’)' : ' 형성!'), act, { t: opt.t, now: opt.now });
    } else if (!opt.silent) {
      pushStory(save, 'rel', '💞 ' + A.name + ' ↔ ' + B.name + ' — ‘' + kind + '’ ' + rec.s[kind], [{ name: A.name, rarity: A.rarity }, { name: B.name, rarity: B.rarity }], { t: opt.t, now: opt.now });
    }
    return { dom: rc.dom, score: rc.score };
  }
  function relDominant(save, idA, idB) {
    var A = actorOf(save, idA), B = actorOf(save, idB);
    if (!A || !B || A.key === B.key) return null;
    var m = stateOf(save);
    var rec = m.relations.pairs[pairKey(A.key, B.key)];
    if (!rec || !rec.dom) return null;
    return { kind: rec.dom, score: rec.s[rec.dom] || 0 };
  }
  function relForActor(save, id) { /* [v90 원본 v11RelationsForActor] */
    var A = actorOf(save, id); if (!A) return [];
    var m = stateOf(save), out = [];
    Object.keys(m.relations.pairs).forEach(function (pk) {
      var rec = m.relations.pairs[pk]; if (!rec || !rec.dom) return;
      var parts = pk.split('||'); if (parts.length !== 2) return;
      if (parts[0] !== A.key && parts[1] !== A.key) return;
      var otherKey = parts[0] === A.key ? parts[1] : parts[0];
      var other = actorOf(save, otherKey); if (!other) return;
      var meta = REL_META[rec.dom] || {};
      out.push({ kind: rec.dom, score: rec.s[rec.dom] || 0, other: { id: other.id, key: other.key, name: other.name, rarity: other.rarity, lv: other.lv, pers: other.pers }, memo: meta.memo || '', color: meta.color || '#e8e2d2', icon: meta.icon || '' });
    });
    out.sort(function (a, b) { return b.score - a.score; });
    return out;
  }
  function relExpedPhrase(kind, name) { /* [v90 원본 v11RelExpedPhrase] */
    var n = name || '동료';
    if (kind === '죽마고우') return '죽마고우끼리 같이 다녀올게요!';
    if (kind === '연인') return '연인과 함께 원정 가고 싶어요!';
    if (kind === '애인') return '애인인 ' + n + '랑 같이 다녀올게요!';
    if (kind === '친구') return '친구인 ' + n + '랑 같이 다녀올게요!';
    if (kind === '전우') return '전우와 함께라면 든든해요!';
    if (kind === '사제') return '사제와 함께 수련 겸 다녀오겠습니다!';
    if (kind === '동경') return '동경하는 ' + n + '와(과) 함께 가고 싶어요!';
    if (kind === '의형제') return '의형제끼리 의리로 같이 다녀오겠습니다!';
    if (kind === '빚진 사이') return '빚진 게 있어서 이번엔 ' + n + '랑 같이 다녀올게요!';
    if (kind === '보호 대상') return '제가 지켜야 할 ' + n + ', 같이 다녀오겠습니다!';
    if (kind === '호위') return n + '를 호위하며 같이 다녀오겠습니다!';
    if (kind === '짝사랑') return '…짝사랑하는 ' + n + '와(과) 같이 다녀오고 싶어요!';
    return n + '랑 같이 다녀올게요!';
  }
  function teamRelInfo(save, ids) { /* [v90 원본 v11ExpedTeamRelInfo] */
    var pos = null, hos = null;
    var ss = (ids || []).map(String);
    for (var i = 0; i < ss.length; i++) for (var j = i + 1; j < ss.length; j++) {
      var rel = relDominant(save, ss[i], ss[j]); if (!rel) continue;
      var A = actorOf(save, ss[i]), B = actorOf(save, ss[j]);
      if (REL_POSITIVE[rel.kind] && !pos) pos = { kind: rel.kind, aId: ss[i], bId: ss[j], a: A ? A.name : '', b: B ? B.name : '', score: rel.score };
      if (REL_HOSTILE[rel.kind] && !hos) hos = { kind: rel.kind, aId: ss[i], bId: ss[j], a: A ? A.name : '', b: B ? B.name : '', score: rel.score };
    }
    return { pos: pos, hos: hos };
  }
  function relationsAll(save) {
    var m = stateOf(save), out = [];
    Object.keys(m.relations.pairs).forEach(function (pk) {
      var rec = m.relations.pairs[pk]; if (!rec || !rec.dom) return;
      var parts = pk.split('||'); if (parts.length !== 2) return;
      var A = actorOf(save, parts[0]), B = actorOf(save, parts[1]);
      out.push({ aId: parts[0], bId: parts[1], a: A ? A.name : parts[0], b: B ? B.name : parts[1], kind: rec.dom, score: rec.s[rec.dom] || 0, at: rec.at || 0, scores: clone(rec.s) || {} });
    });
    out.sort(function (x, y) { return (y.at || 0) - (x.at || 0); });
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     8. 스토리 타임라인 (jiu_story_v1 → save.pickmeup.story)
     ───────────────────────────────────────────────────────────────────────── */
  function storyIsTalkExpSpam(it) { /* [v90 원본 v11StoryIsTalkExpSpam] */
    if (!it || it.cat !== 'talk') return false;
    var t = String(it.text || '');
    return (/자율\s*수련/.test(t) || /\bEXP\b/.test(t) || /경험치/.test(t) || /레벨\s*업|레벨업/.test(t));
  }
  function storyActor(a) {
    if (!a) return null;
    if (a.name) return { n: String(a.name).slice(0, 24), r: a.rarity || 'common' };
    if (a.n) return { n: String(a.n).slice(0, 24), r: a.r || 'common' };
    return null;
  }
  function pushStory(save, cat, text, actors, opt) { /* [v90 원본 pushStory] */
    opt = opt || {};
    if (!text) return null;
    var m = stateOf(save, opt.now, opt);
    if (!STORY_CATS.some(function (c) { return c.id === cat; })) cat = 'talk';
    if (cat === 'talk' && storyIsTalkExpSpam({ cat: 'talk', text: text })) return null;
    var item = {
      id: (m.story.seq = (m.story.seq || 0) + 1),
      t: (opt.t != null ? opt.t : (opt.now != null ? opt.now : nowOf(opt))),
      cat: cat,
      text: String(text).slice(0, STORY_TEXT_MAX),
      actors: (actors || []).map(storyActor).filter(Boolean).slice(0, STORY_ACTORS_MAX)
    };
    m.story.items.push(item);
    if (m.story.items.length > STORY_MAX) m.story.items = m.story.items.slice(m.story.items.length - STORY_MAX);
    return item;
  }
  function getStory(save, filter, limit) { /* [v90 원본 renderStoryPanel 필터] 최신순 */
    var m = stateOf(save);
    var items = m.story.items.filter(function (it) { return !storyIsTalkExpSpam(it); });
    filter = filter || 'all';
    var filtered = (filter === 'all') ? items : items.filter(function (it) { return it.cat === filter; });
    var out = filtered.slice().reverse();
    if (typeof limit === 'number' && limit > 0) out = out.slice(0, limit);
    return { total: items.length, count: filtered.length, filter: filter, items: out };
  }
  function clearStory(save) { var m = stateOf(save); m.story.items = []; return m.story; }

  /* ─────────────────────────────────────────────────────────────────────────
     9. 원정 계획 · 목표 15종 (v90 exped* 그대로)
     ───────────────────────────────────────────────────────────────────────── */
  function rndExpedInterval(opt) { return (40 + Math.floor(rngOf(opt)() * 51)) * 60000; } /* [v90 원본] 40~90분 */
  function zoneDef(zi) { return ZONES[Number(zi)] || null; }
  function zoneRecLabel(zi) { var z = zoneDef(zi); return z ? ('Lv.' + (z.recLv || 1) + '~' + (z.recMax || '?')) : ''; }
  function zoneStages(zi) { var z = zoneDef(zi); return (z && Array.isArray(z.stages)) ? z.stages : null; }
  function expedDurText(durMin) { /* [v90 원본] */
    durMin = Math.max(0, Math.round(Number(durMin) || 0));
    if (durMin >= 60) { var h = Math.floor(durMin / 60), mm = durMin % 60; return h + '시간' + (mm ? ' ' + mm + '분' : ''); }
    return durMin + '분';
  }
  function durWhyFor(factor) { /* [v90 원본 expedDurWhyFor] */
    var f = Number(factor) || 1;
    if (f < 0.8) return '짧게 보고 올게요!';
    if (f < 1.15) return '적당히 다녀올게요!';
    if (f < 1.45) return '조금 길게 다녀올게요!';
    return '큰 거 노리고 길게 다녀올게요!';
  }
  function rewardMulFor(factor) { /* [v90 원본 expedRewardMulFor] 0.92~1.16 · 기본 1.0 */
    var f = Math.max(EXPED_DUR_FACTOR_MIN, Math.min(EXPED_DUR_FACTOR_MAX, Number(factor) || 1));
    return Math.round((0.92 + ((f - EXPED_DUR_FACTOR_MIN) / (EXPED_DUR_FACTOR_MAX - EXPED_DUR_FACTOR_MIN)) * 0.24) * 100) / 100;
  }
  function durLine(t) { /* [v90 원본] */
    if (!t) return '';
    var why = t.durWhy || durWhyFor(t.durFactor || 1);
    return '이번 원정 ' + expedDurText(t.durMin || 0) + ' — \'' + why + '\'';
  }
  function expedLeaderLabel(t) { return '👑 리더: ' + ((t && (t.leaderName || (t.names && t.names[0]))) || ''); }
  function expectedPower(avgLv) { return 60 * Math.pow(Math.max(2, avgLv || 1), 1.35); } /* [v90 원본] */
  function accidentProbFor(zoneId, avgLv) { /* [v90 원본 expedAccidentProbFor] */
    var z = zoneDef(zoneId) || ZONES[1];
    var rec = z.recLv || 1;
    return Math.max(15, Math.min(55, EXPED_ACC_BASE + Math.max(0, (rec - avgLv - 2)) * 3));
  }
  function expedPersProfile(pers, prKey) { /* [v90 원본 expedPersProfile] */
    var inten = 1;
    try { inten = persBehaviorProfile(pers, prKey || 'common').expedMul || 1; } catch (e) { inten = 1; }
    return { solo: (EXPED_SOLO_PERS[pers] || 0) * inten, social: (EXPED_SOCIAL_PERS[pers] || 0) * inten, bold: (EXPED_BOLD_PERS[pers] || 0) * inten, timid: (EXPED_TIMID_PERS[pers] || 0) * inten };
  }
  function soloChance(save, id) { /* [v90 원본 expedSoloChance] */
    var c = charById(save, id); var pr = expedPersProfile(charPers(c), persRarityOf(c)), amb = ambitionOf(save, id);
    return Math.max(0.06, Math.min(0.86, 0.16 + pr.solo * 0.46 - pr.social * 0.30 + (3 - amb) * 0.07));
  }
  function threeChance(save, id) { /* [v90 원본 expedThreeChance] */
    var c = charById(save, id); var pr = expedPersProfile(charPers(c), persRarityOf(c)), amb = ambitionOf(save, id);
    return Math.max(0.08, Math.min(0.72, 0.22 + pr.social * 0.34 - pr.solo * 0.28 + Math.max(0, amb - 3) * 0.09));
  }
  function zoneBoldness(save, id) { /* [v90 원본 expedZoneBoldness] */
    var c = charById(save, id); var pr = expedPersProfile(charPers(c), persRarityOf(c)), amb = ambitionOf(save, id);
    return amb + pr.bold * 1.4 - pr.timid * 1.4;
  }
  function timeFactorFor(save, leaderId, avgLv) { /* [v90 원본 expedTimeFactorFor] */
    var c = charById(save, leaderId);
    var pers = c ? charPers(c) : 'cautious';
    var persBias = (EXPED_DUR_PERS_BIAS[pers] !== undefined) ? EXPED_DUR_PERS_BIAS[pers] : 0;
    if (c) { try { persBias *= (persBehaviorProfile(pers, persRarityOf(c)).expedMul || 1); } catch (e) {} }
    var amb = ambitionOf(save, leaderId);
    var ambBias = (amb - 3) * 0.12;
    var ratio = charPower(save, c) / expectedPower(avgLv);
    var powBias = Math.max(-0.18, Math.min(0.32, Math.log(Math.max(0.2, Math.min(5, ratio))) * 0.22));
    var factor = 1.0 + persBias + ambBias + powBias;
    return Math.max(EXPED_DUR_FACTOR_MIN, Math.min(EXPED_DUR_FACTOR_MAX, Math.round(factor * 100) / 100));
  }
  function pickLeaderId(save, ids, overrideId) { /* [v90 원본 expedPickLeaderSlot] */
    if (overrideId && ids && ids.map(String).indexOf(String(overrideId)) >= 0) return String(overrideId);
    var best = null, bestP = -1, bestAmb = -1;
    (ids || []).forEach(function (id) {
      var c = charById(save, id); if (!c) return;
      var p = charPower(save, c), amb = ambitionOf(save, id);
      if (p > bestP || (p === bestP && amb > bestAmb)) { bestP = p; bestAmb = amb; best = String(id); }
    });
    return best || ((ids && String(ids[0])) || null);
  }
  function teamPlan(save, ids, zoneId, avgLv, baseDur, leaderOverrideId, opt) { /* [v90 원본 expedTeamPlan] */
    var list = (ids || []).map(String);
    var rng = rngOf(opt);
    var leaderId = pickLeaderId(save, list, leaderOverrideId);
    var leader = leaderId ? charById(save, leaderId) : null;
    if (!avgLv) {
      var ls = 0, n = 0;
      list.forEach(function (id) { var c = charById(save, id); if (c) { ls += (c.lv || 1); n++; } });
      avgLv = Math.max(1, Math.round(ls / Math.max(1, n)));
    }
    var base = (baseDur && Number(baseDur) > 0) ? Math.round(Number(baseDur)) : EXPED_DUR_CHOICES[Math.floor(rng() * EXPED_DUR_CHOICES.length)];
    base = Math.max(EXPED_DUR_FLOOR_MIN, Math.min(EXPED_DUR_CEIL_MIN, base));
    var factor = timeFactorFor(save, leaderId, avgLv);
    var durMin = Math.round(base * factor);
    if (durMin > EXPED_DUR_FLOOR_MIN) durMin = Math.round(durMin / 5) * 5;
    durMin = Math.max(EXPED_DUR_FLOOR_MIN, Math.min(EXPED_DUR_CEIL_MIN, durMin));
    return {
      leaderId: leaderId, leaderName: leader ? (leader.name || '') : '', leaderPower: charPower(save, leader), leaderPers: leader ? charPers(leader) : '',
      baseDur: base, durFactor: factor, durMin: durMin, durWhy: durWhyFor(factor), rewardMul: rewardMulFor(factor)
    };
  }
  function pickZoneStage(save, avgLv, usedZones, leaderId, opt) { /* [v90 원본 expedPickZoneStage + v90 9지역 확장] */
    var rng = rngOf(opt);
    var bold = leaderId ? zoneBoldness(save, leaderId) : 3;
    var wantLv = avgLv + (bold - 3.4) * 3.2;
    var best = 0, bestD = 1e9;
    V90_HUNT_ORDER.forEach(function (z) {
      if ((usedZones || []).map(Number).indexOf(Number(z)) >= 0) return;
      var zz = ZONES[z], st = zoneStages(z);
      if (!zz || !st) return;
      var rl = st[0].lv[0], rh = st[st.length - 1].lv[1];
      var d;
      if (wantLv < rl) d = (rl - wantLv) * 1.5 + ((bold < 3.4) ? -0.5 : 0);
      else if (wantLv > rh) d = (wantLv - rh) * 1.2 + ((bold >= 3.4) ? 1.2 : 0);
      else d = Math.abs(((rl + rh) / 2) - wantLv) * 0.5;
      d += rng() * 1.4;
      if (d < bestD) { bestD = d; best = z; }
    });
    var z2 = best || V90_HUNT_ORDER[0], stArr = zoneStages(z2), sidx = 0;
    if (stArr) {
      var bd = 1e9;
      stArr.forEach(function (sd, i) {
        var mid = (sd.lv[0] + sd.lv[1]) / 2, dd = Math.abs(mid - Math.min(wantLv, Math.max(avgLv, sd.lv[0])));
        if (dd < bd) { bd = dd; sidx = i; }
      });
    }
    var stageName = stArr ? stArr[sidx].name : '';
    return { zone: z2, stageIdx: sidx, stageName: stageName, zoneName: ZONES[z2].name, label: ZONES[z2].name + (stageName ? ' ' + stageName : '') };
  }
  function stageForZone(zi, avgLv) { /* [v90 원본 expedStageForZone] */
    var stArr = zoneStages(zi), sidx = 0;
    if (stArr) {
      var bd = 1e9;
      stArr.forEach(function (sd, i) {
        var mid = (sd.lv[0] + sd.lv[1]) / 2, dd = Math.abs(mid - avgLv);
        if (dd < bd) { bd = dd; sidx = i; }
      });
    }
    return { stageIdx: sidx, stageName: stArr ? stArr[sidx].name : '' };
  }

  /* ── 원정 목표 15종 [v90 원본 EXPED_GOALS] ── */
  function goalPersIn(ctx, keys) { return keys.indexOf(ctx.pers) >= 0; }
  function goalAdenTarget(zoneId, durMin, durMul) { /* [v90 원본 expedGoalAdenTarget] */
    var z = zoneDef(zoneId) || ZONES[1];
    var est = Math.max(20, (z.offline ? z.offline.aden : 50) * Math.max(0.08, (durMin || 15) / 60) * 0.5 * (durMul || 1));
    var t = est * 1.12;
    var mag = Math.pow(10, Math.max(1, Math.floor(Math.log(Math.max(10, t)) / Math.LN10) - 1));
    return Math.max(50, Math.round(t / mag) * mag);
  }
  var EXPED_GOALS = [
    { id: 'levelup', name: '레벨업', icon: '⬆️',
      weight: function (c) { return 1.0 + (c.amb >= 4 ? 0.5 : 0) + (goalPersIn(c, ['passion', 'competitive', 'hotblooded', 'perfectionist', 'ascetic']) ? 0.85 : 0); },
      build: function (c) { var targetLv = c.avgLv + 1 + (c.amb >= 4 ? 1 : 0); return { targetLv: targetLv, text: '이번엔 Lv.' + targetLv + ' 찍어서 돌아올게요!' }; },
      judge: function (res, g) { var hit = (res.levels || []).some(function (l) { return (l.to || 0) >= g.targetLv; }); return { ok: hit, verdict: hit ? ('목표 달성! Lv.' + g.targetLv + ' 달성') : ('Lv.' + g.targetLv + '에는 못 미쳤어요') }; },
      bonus: { exp: 0.08 } },
    { id: 'gear', name: '장비 쟁취', icon: '🎽',
      weight: function (c) { return 1.0 + (goalPersIn(c, ['greedy', 'collector', 'perfectionist', 'practical']) ? 0.8 : 0) + (c.amb >= 4 ? 0.3 : 0); },
      build: function (c, rng) { var sl = GEAR_GOAL_SLOTS[Math.floor((rng ? rng() : Math.random()) * GEAR_GOAL_SLOTS.length)]; return { targetSlot: sl, targetSlotName: (GEAR_SLOT_NAMES[sl] || sl), text: (GEAR_SLOT_NAMES[sl] || sl) + ' 하나는 꼭 구해 오겠습니다!' }; },
      judge: function (res, g) { var hit = !!(res.gearItem && res.gearItem.slot === g.targetSlot); return { ok: hit, verdict: hit ? ('목표 달성! ' + g.targetSlotName + ' 획득') : (g.targetSlotName + '은(는) 얻지 못했어요') }; },
      onSuccess: function (save, res) { var id = res.leaderId; if (id) loyaltyAdd(save, id, 2); return '총성도 +2'; } },
    { id: 'aden', name: '아덴 벌이', icon: '💰',
      weight: function (c) { return 0.9 + (goalPersIn(c, ['greedy', 'frugal', 'collector', 'practical', 'spendthrift']) ? 0.8 : 0); },
      build: function (c) { var t = goalAdenTarget(c.zone, c.durMin, c.rewardMul); return { targetAden: t, text: fmtNum(t) + ' 아덴 두둑하게 벌어 올게요!' }; },
      judge: function (res, g) { var hit = (res.aden || 0) >= g.targetAden; return { ok: hit, verdict: hit ? ('목표 달성! 아덴 ' + fmtNum(res.aden) + ' 획득') : ('아덴 ' + fmtNum(res.aden) + ' 모금 — 목표 ' + fmtNum(g.targetAden) + '에 못 미쳤어요') }; },
      bonus: { aden: 0.10 } },
    { id: 'scout', name: '안전 정찰', icon: '🧭',
      weight: function (c) { return 0.8 + (goalPersIn(c, ['cautious', 'practical', 'cold', 'silent', 'frugal', 'perfectionist']) ? 0.9 : 0); },
      build: function () { return { text: '사냥터 길 안전하게 정찰하고 올게요!' }; },
      judge: function (res) { return { ok: res.outcome !== 'accident', verdict: res.outcome === 'accident' ? '정찰 중 변을 당했어요' : '목표 달성! 무사히 길을 익히고 돌아왔어요' }; },
      bonus: { exp: 0.03 } },
    { id: 'boss', name: '우두머리 사냥', icon: '💀',
      weight: function (c) { return 0.7 + (goalPersIn(c, ['hotblooded', 'competitive', 'honor', 'passion']) ? 1.0 : 0) + (c.amb >= 4 ? 0.5 : 0); },
      build: function () { return { text: '거기 우두머리 녀석 한 번 혼내주고 오겠습니다!' }; },
      judge: function (res) { var hit = res.outcome === 'great'; return { ok: hit, verdict: hit ? '목표 달성! 우두머리급 사냥을 해냈어요' : '우두머리까지는 닿지 못했어요' }; },
      bonus: { exp: 0.10 } },
    { id: 'rare', name: '희귀 전리품', icon: '✨',
      weight: function (c) { return 0.7 + (goalPersIn(c, ['collector', 'greedy', 'playful']) ? 0.9 : 0); },
      build: function () { return { text: '희귀한 전리품·스킬북 꼭 찾아올게요!' }; },
      judge: function (res) { var rk = res.gearItem && RARITY_RANK[res.gearItem.rarity] != null ? RARITY_RANK[res.gearItem.rarity] : 0; var hit = rk >= 2 || (res.scroll || 0) > 0; return { ok: hit, verdict: hit ? '목표 달성! 귀한 전리품을 챙겼어요' : '희귀한 전리품은 찾지 못했어요' }; },
      bonus: { exp: 0.05 } },
    { id: 'oath_lv', name: '각오의 레벨', icon: '🔥',
      weight: function (c) { return (c.amb >= 4 ? 0.9 : 0.2) + (goalPersIn(c, ['hotblooded', 'passion', 'competitive', 'perfectionist']) ? 0.8 : 0); },
      build: function (c) { var targetLv = c.avgLv + 2; return { targetLv: targetLv, text: 'Lv.' + targetLv + ' 되기 전엔 돌아오지 않겠습니다!' }; },
      judge: function (res, g) { var hit = (res.levels || []).some(function (l) { return (l.to || 0) >= g.targetLv; }); return { ok: hit, verdict: hit ? ('목표 달성! Lv.' + g.targetLv + ' 달성') : ('Lv.' + g.targetLv + '에는 못 미쳤어요') }; },
      bonus: { exp: 0.12 } },
    { id: 'bond', name: '팀 호흡', icon: '🤝',
      weight: function (c) { return 0.7 + (goalPersIn(c, ['chatty', 'playful', 'honor', 'passion', 'tsundere', 'spendthrift']) ? 0.9 : 0) + ((c.teamSize || 1) >= 2 ? 0.4 : 0); },
      build: function () { return { text: '동료들이랑 호흡 제대로 맞춰 오겠습니다!' }; },
      judge: function (res) { return { ok: res.outcome !== 'accident', verdict: res.outcome === 'accident' ? '호흡을 맞추기 전에 사고가 났어요' : '목표 달성! 팀 호흡이 한층 좋아졌어요' }; },
      onSuccess: function (save, res) { (res.slots || []).forEach(function (id) { loyaltyAdd(save, id, 3); }); return '총성도 +3 (전원)'; } },
    { id: 'safe', name: '무사 귀환', icon: '🛡️',
      weight: function (c) { return 0.8 + (goalPersIn(c, ['cautious', 'lazy', 'frugal', 'possessive', 'tsundere']) ? 1.0 : 0); },
      build: function () { return { text: '다치지 않고 무사히 돌아오는 게 목표입니다!' }; },
      judge: function (res) { return { ok: res.outcome !== 'accident', verdict: res.outcome === 'accident' ? '무사히 돌아오지 못했어요' : '목표 달성! 다치지 않고 무사히 돌아왔어요' }; },
      onSuccess: function (save, res) { if (res.leaderId) loyaltyAdd(save, res.leaderId, 2); return '총성도 +2'; } },
    { id: 'revenge', name: '앙갚음', icon: '⚔️',
      weight: function (c, save) { var m = stateOf(save); var prevAcc = (m.metrics && m.metrics.expedsAccidents) ? 0.8 : 0; return 0.45 + prevAcc + (goalPersIn(c, ['hotblooded', 'competitive', 'tsundere', 'selfish', 'possessive']) ? 0.8 : 0); },
      build: function () { return { text: '지난번에 당한 놈들, 이번엔 꼭 갚아 줄게요!' }; },
      judge: function (res) { var hit = res.outcome === 'great'; return { ok: hit, verdict: hit ? '목표 달성! 한 방 셈을 확실히 갚았어요' : '복수는 다음 기회에…' }; },
      bonus: { exp: 0.10 } },
    { id: 'be_strongest', name: '최강자', icon: '👑',
      weight: function (c) { return 0.5 + (c.amb >= 4 ? 0.7 : 0) + (goalPersIn(c, ['hotblooded', 'passion', 'competitive', 'honor', 'perfectionist']) ? 0.9 : 0); },
      build: function () { return { text: '누구보다 강해져서 돌아올게요!' }; },
      judge: function (res) { var leveled = (res.levels || []).some(function (l) { return (l.to || 0) > (l.from || 0); }); var hit = res.outcome === 'great' || leveled; return { ok: hit, verdict: hit ? '목표 달성! 한층 강해져서 돌아왔어요' : '성장이 조금 부족했어요' }; },
      bonus: { exp: 0.10 },
      onSuccess: function (save, res) { if (!res.leaderId) return ''; var mem = ensureMember(save, res.leaderId); mem.ambition = Math.min(5, (mem.ambition || 3) + 1); loyaltyAdd(save, res.leaderId, 2); return '야망 +1 · 총성도 +2'; } },
    { id: 'rival_surpass', name: '라이벌 추월', icon: '🏆',
      weight: function (c) { return 0.7 + (c.amb >= 4 ? 0.6 : 0) + (goalPersIn(c, ['competitive', 'hotblooded', 'tsundere', 'selfish', 'passion']) ? 1.0 : 0); },
      build: function (c, rng, rivals) { if (!rivals || !rivals.length) return null; var r = rng ? rng() : Math.random(); var rv = rivals[Math.floor(r * Math.min(2, rivals.length)) % Math.min(2, rivals.length)]; return { rivalId: rv.id, rivalName: rv.name, rivalPower: rv.power, text: rv.name + '보다 쎄져서 돌아올게요!' }; },
      judge: function (save, res, g) {
        var leader = charById(save, res.leaderId);
        var lp = charPower(save, leader);
        var rivalNow = 0; try { rivalNow = charPower(save, charById(save, g.rivalId)); } catch (e) {}
        var baseGap = Math.max(1, (g.rivalPower || 0) - lp);
        var gained = (charPower(save, leader) - lp);
        var hit = (charPower(save, leader) > rivalNow) || (gained >= baseGap * 0.6);
        return { ok: hit, verdict: hit ? (g.rivalName + ' 추월 달성!') : (g.rivalName + '에게 아직 부족해요') };
      },
      onSuccess: function (save, res, g) {
        if (res.leaderId) { var mem = ensureMember(save, res.leaderId); mem.ambition = Math.min(5, (mem.ambition || 3) + 1); loyaltyAdd(save, res.leaderId, 3); }
        stateOf(save).pendingRivalChallenge = { rivalId: g.rivalId, rivalName: g.rivalName, leaderId: res.leaderId, at: nowOf() };
        return '야망 +1 · 총성도 +3';
      } },
    { id: 'protect_buddy', name: '동료 보호', icon: '🫂',
      weight: function (c) { if ((c.teamSize || 1) < 2) return 0; return 0.8 + (goalPersIn(c, ['honor', 'passion', 'tsundere', 'cautious', 'possessive']) ? 1.0 : 0); },
      build: function (c, rng) { var mates = (c.memberNames || []).filter(function (n, i) { return i > 0; }); if (!mates.length) return null; var nm = mates[Math.floor((rng ? rng() : Math.random()) * mates.length) % mates.length]; return { buddyName: nm, text: nm + '만큼은 꼭 살려서 데려올게요!' }; },
      judge: function (res, g) { var fallen = (res.fallen || []).some(function (f) { return f.name === g.buddyName; }); var hit = res.outcome !== 'accident' && !fallen; return { ok: hit, verdict: hit ? ('목표 달성! ' + g.buddyName + ' 무사히 귀환') : (g.buddyName + '을(를) 지키지 못했어요') }; },
      onSuccess: function (save, res, g) {
        (res.slots || []).forEach(function (id, i) { if ((res.names || [])[i] === g.buddyName) loyaltyAdd(save, id, 4); });
        return '총성도 +4 (' + g.buddyName + ')';
      } },
    { id: 'prove_worth', name: '실력 증명', icon: '🌟',
      weight: function (c) { return 0.6 + (c.amb >= 4 ? 0.6 : 0) + (goalPersIn(c, ['competitive', 'perfectionist', 'hotblooded', 'tsundere', 'selfish']) ? 0.9 : 0); },
      build: function () { return { text: '마스터님께 제 실력 제대로 보여 드리고 오겠습니다!' }; },
      judge: function (res) { var leveled = (res.levels || []).some(function (l) { return (l.to || 0) > (l.from || 0); }); var hit = res.outcome === 'great' || leveled; return { ok: hit, verdict: hit ? '목표 달성! 마스터님께 실력을 확실히 보여 드렸어요' : '아직 실력을 다 보여 드리지 못했어요' }; },
      bonus: { exp: 0.06 },
      onSuccess: function (save, res) { if (res.leaderId) { var mem = ensureMember(save, res.leaderId); mem.ambition = Math.min(5, (mem.ambition || 3) + 1); loyaltyAdd(save, res.leaderId, 3); } return '야망 +1 · 총성도 +3'; } },
    { id: 'treasure_hunt', name: '숨은 보물', icon: '🗺️',
      weight: function (c) { return 0.6 + (goalPersIn(c, ['greedy', 'playful', 'spendthrift', 'collector', 'possessive']) ? 1.0 : 0); },
      build: function () { return { text: '남들이 못 찾은 숨겨진 보물 하나 챙겨 올게요!' }; },
      judge: function (res) { var hit = !!(res.gearItem || (res.scroll || 0) > 0 || (res.adenBonus || 0) > 0); return { ok: hit, verdict: hit ? '목표 달성! 숨은 보물을 챙겨왔어요' : '보물은 찾지 못했어요' }; },
      bonus: { exp: 0.04 } }
  ];
  function goalDef(id) { for (var i = 0; i < EXPED_GOALS.length; i++) if (EXPED_GOALS[i].id === id) return EXPED_GOALS[i]; return null; }
  function rivalCandidates(save, leaderId) { /* [v90 원본 expedRivalCandidates] */
    var selfP = charPower(save, charById(save, leaderId)), out = [];
    charList(save).forEach(function (c) {
      if (!c || String(c.id) === String(leaderId)) return;
      var p = charPower(save, c);
      if (p > selfP) out.push({ id: String(c.id), name: c.name, power: p });
    });
    out.sort(function (a, b) { return a.power - b.power; });
    return out;
  }
  function pickGoal(save, ctx, opt) { /* [v90 원본 expedPickGoal] */
    var rng = rngOf(opt);
    var rivals = (opt && opt.rivals) ? opt.rivals : rivalCandidates(save, ctx.leaderId);
    function eligible(g) { if (g.id === 'protect_buddy' && (ctx.teamSize || 1) < 2) return false; if (g.id === 'rival_surpass' && !rivals.length) return false; return true; }
    var list = EXPED_GOALS.filter(eligible);
    var ws = list.map(function (g) { var w = 0; try { w = Math.max(0, g.weight(ctx, save) || 0); } catch (e) { w = 0; } return w; });
    var tot = ws.reduce(function (a, b) { return a + b; }, 0);
    if (tot <= 0) { list = EXPED_GOALS.filter(function (g) { return g.id === 'levelup'; }); ws = [1]; tot = 1; }
    var r = rng() * tot, acc = 0, chosen = list[0];
    for (var i = 0; i < list.length; i++) { acc += ws[i]; if (r <= acc) { chosen = list[i]; break; } }
    var built = null;
    try { built = chosen.build(ctx, rng, rivals); } catch (e) { built = null; }
    if (!built && chosen.id !== 'levelup') { chosen = goalDef('be_strongest'); built = chosen.build(ctx, rng, rivals); }
    if (!built) { chosen = goalDef('levelup'); built = chosen.build(ctx, rng, rivals); }
    var goal = { id: chosen.id, name: chosen.name, icon: chosen.icon, text: built.text };
    Object.keys(built).forEach(function (k) { if (k !== 'text') goal[k] = built[k]; });
    return goal;
  }
  function goalPlanAdjust(goal, plan, accProb) { /* [v90 원본 expedGoalPlanAdjust] */
    var durMin = plan.durMin, rewardMul = plan.rewardMul, acc = accProb;
    if (goal) {
      if (goal.id === 'oath_lv') durMin = Math.max(EXPED_DUR_FLOOR_MIN, Math.min(EXPED_DUR_CEIL_MIN, Math.round(durMin * 1.25 / 5) * 5));
      if (goal.id === 'scout') acc = Math.max(8, acc - 6);
      if (goal.id === 'safe') acc = Math.max(8, acc - 8);
      if (goal.id === 'aden') { goal.targetAden = goalAdenTarget(plan.zone || 1, durMin, rewardMul); goal.text = fmtNum(goal.targetAden) + ' 아덴 두둑하게 벌어 올게요!'; }
    }
    return { durMin: durMin, rewardMul: rewardMul, accProb: acc };
  }
  function goalLine(t) { return (t && t.goal && t.goal.text) ? ('🎯 목표: ' + t.goal.text) : ''; }
  function applyGoalResult(save, res, team, opt) { /* [v90 원본 expedApplyGoalResult] */
    var g = res.goal; if (!g) return null;
    var def = goalDef(g.id);
    var leader = res.leaderId ? actorOf(save, res.leaderId) : null;
    var ctx = { leader: leader ? leader.char : null, pers: leader ? leader.pers : '', amb: leader ? leader.ambition : 3, avgLv: team.avgLv, zone: team.zone, teamSize: (team.slots || []).length };
    var gd = null;
    try { gd = def ? def.judge(save, res, g, ctx) : null; } catch (e) { gd = null; }
    if (res.outcome === 'accident') gd = { ok: false, verdict: '사고로 원정이 중단됐어요' };
    if (!gd) gd = { ok: false, verdict: '아쉽게 미달' };
    var bonusText = '';
    var m = stateOf(save);
    if (gd.ok) {
      var b = (def && def.bonus) || {};
      var behG = { expedMul: 1 };
      try { if (leader) behG = persBehaviorProfile(leader.pers, persRarityOf(leader)); } catch (eG) {}
      var expMulG = behG.expedMul || 1;
      if (b.exp && res.exp > 0) {
        var be = Math.round(res.exp * b.exp * expMulG);
        if (be > 0) {
          res.exp += be;
          (res.slots || []).forEach(function (id) {
            var rr = grantExp(save, id, be, opt); if (!rr) return;
            var found = false;
            (res.levels || []).forEach(function (l) { if (String(l.id) === String(id) || l.slot === id) { found = true; l.exp = (l.exp || 0) + be; if (rr.to > l.to) l.text = 'Lv.' + l.from + ' → Lv.' + rr.to; l.to = rr.to; } });
            if (!found) res.levels.push({ slot: id, id: id, name: charName(save, id), from: rr.from, to: rr.to, text: rr.leveled ? ('Lv.' + rr.from + ' → Lv.' + rr.to) : '', exp: be });
          });
          bonusText += '경험치 +' + fmtNum(be);
        }
      }
      if (b.aden && res.aden > 0) {
        var ba = Math.round(res.aden * b.aden * expMulG);
        if (ba > 0) { res.aden += ba; addLumen(save, ba); bonusText += (bonusText ? ' · ' : '') + '아덴 +' + fmtNum(ba); }
      }
      if (def && typeof def.onSuccess === 'function') { try { var t2 = def.onSuccess(save, res, g, ctx); if (t2) bonusText += (bonusText ? ' · ' : '') + t2; } catch (e) {} }
      m.metrics.expedsGoalHits = (m.metrics.expedsGoalHits || 0) + 1;
    }
    m.metrics.expedsGoalJudge = (m.metrics.expedsGoalJudge || 0) + 1;
    res.goalResult = { ok: !!gd.ok, verdict: gd.verdict || (gd.ok ? '목표 달성!' : '아쉽게 미달'), bonusText: bonusText };
    logLine(save, '[원정]', res.teamNo + '팀 🎯 목표: ' + g.text + ' → ' + (gd.ok ? '✅ ' : '') + res.goalResult.verdict + (bonusText ? ' (' + bonusText + ')' : ''));
    return res.goalResult;
  }
  function logLine(save, tag, text, kind) {
    var h = hook('onLog');
    if (h) { try { h(save, tag, text, kind || 'sys'); return; } catch (e) {} }
  }

  /* ─────────────────────────────────────────────────────────────────────────
     10. 보상 지급 헬퍼 (3D jiu3d_v5_save 기본 필드에 그대로 맞춤)
         · 2D 아덴 → 3D 루멘(save.lumen)
         · 2D 소환권 일반/고급(addScroll 'normal'/'high') → 3D tickets / ticketsG
         · 3D 세공석(stones) 은 v90 원정 드랍에 없음 → hooks 로만 선택 지급
     ───────────────────────────────────────────────────────────────────────── */
  function addLumen(save, n) {
    n = Math.max(0, Math.round(Number(n) || 0)); if (!n) return 0;
    var h = hook('addLumen'); if (h) { try { var r = h(save, n); if (typeof r === 'number') return r; } catch (e) {} }
    save.lumen = Math.max(0, Math.round(Number(save.lumen) || 0) + n);
    return n;
  }
  function addTickets(save, kind, n) { /* kind: 'normal' | 'high' | 'rare' */
    n = Math.max(0, Math.floor(Number(n) || 0)); if (!n) return 0;
    var h = hook('addTickets'); if (h) { try { h(save, kind, n); return n; } catch (e) {} }
    if (kind === 'high') save.ticketsG = Math.max(0, Math.floor(Number(save.ticketsG) || 0) + n);
    else if (kind === 'rare') save.ticketsR = Math.max(0, Math.floor(Number(save.ticketsR) || 0) + n);
    else save.tickets = Math.max(0, Math.floor(Number(save.tickets) || 0) + n);
    return n;
  }
  function addPotions(save, n) {
    n = Math.max(0, Math.floor(Number(n) || 0)); if (!n) return 0;
    var h = hook('addPotions'); if (h) { try { h(save, n); return n; } catch (e) {} }
    if (!isObj(save.pots)) save.pots = { red: 0, blue: 0 };
    save.pots.red = Math.max(0, Math.floor(Number(save.pots.red) || 0) + n);
    return n;
  }
  function grantExp(save, id, gain, opt) { /* [v90 원본 expedAddExp] — expNeed 는 CONFIG.expNeed(3D=v5 EXP_TABLE_V5) */
    var c = charById(save, id); if (!c) return null;
    var lv0 = Math.max(1, Math.floor(c.lv || 1));
    c.exp = Math.max(0, Math.floor(c.exp || 0)) + Math.max(0, Math.round(gain));
    var leveled = false, guard = 0;
    while (guard++ < 200) {
      var need = expNeedOf(c.lv);
      if (!(need > 0)) break;
      if (c.exp >= need) { c.exp -= need; c.lv = (c.lv || 1) + 1; leveled = true; } else break;
    }
    if (leveled) { var h = hook('onLevelUp'); if (h) { try { h(save, c, lv0, c.lv); } catch (e) {} } }
    return { from: lv0, to: c.lv, leveled: leveled, gain: gain };
  }
  function rollGearRarity(kind, rng) { /* [v90 원본 expedRollGearRarity] */
    var probs = kind === 'great'
      ? [['rare', 72], ['epic', 24], ['legend', 4]]
      : [['common', 62], ['uncommon', 33], ['rare', 5]];
    var sum = probs.reduce(function (a, p) { return a + p[1]; }, 0), r = rng() * sum, acc = 0;
    for (var i = 0; i < probs.length; i++) { acc += probs[i][1]; if (r < acc) return probs[i][0]; }
    return probs[0][0];
  }
  function outcomeFromRoll(acc, roll, greatBonus) { /* [v90 원본 expedOutcomeFromRoll] */
    if (roll < acc) return 'accident';
    if (roll < acc + EXPED_GREAT + (greatBonus || 0)) return 'great';
    return 'success';
  }
  function unauthPct(save, id) { /* [v90 원본 expedUnauthPct] — 제멋대로 성향 허락 없는 착용 */
    var c = charById(save, id); if (!c) return 0;
    var pers = charPers(c), pct = 0;
    if (pers === 'selfish') pct = 30;
    else if (pers === 'greedy' || pers === 'playful' || pers === 'hotblooded') pct = 24;
    else if (pers === 'passion') pct = 20;
    var mem = memberOf(save, id); var gr = (mem && typeof mem.greed === 'number') ? mem.greed : 3;
    if (gr >= 4) pct = Math.max(pct, 24); if (gr >= 5) pct = Math.max(pct, 28);
    var kws = (c.keywords && Array.isArray(c.keywords)) ? c.keywords : [];
    var free = ['반항기', '능글맞음', '겁없음', '호탕함', '장난기', '게으름', '제멋대로'];
    for (var i = 0; i < free.length; i++) if (kws.indexOf(free[i]) >= 0) { pct = Math.max(pct, 22); break; }
    return Math.max(0, Math.min(30, pct));
  }
  function canEquipChar(save, c, g) {
    if (!c || !g) return false;
    var h = hook('canEquip'); if (h) { try { return !!h(save, c, g); } catch (e) { return false; } }
    return true;
  }
  function makeGearDescriptor(save, slot, rarity, ilvl, opt) {
    var h = hook('makeGear');
    if (h) { try { var g = h(save, slot, rarity, ilvl, opt); if (g) return g; } catch (e) {} }
    var m = stateOf(save);
    var gid = 'pmg' + (m.seq.gear++);
    return { id: gid, name: (RARITY_NAME[rarity] || rarity) + ' ' + (GEAR_SLOT_NAMES[slot] || slot) + ' (원정)', slot: slot, rarity: rarity, ilvl: ilvl, stats: {} };
  }
  function grantGearToChar(save, id, g, opt) {
    var c = charById(save, id); if (!c) return { ok: false };
    var h = hook('grantGear');
    if (h) { try { var r = h(save, c, g, opt) || {}; return { ok: r.ok !== false, note: r.note || ((c.name || '') + ' 장착'), owner: String(id), bag: !!r.bag, raw: r }; } catch (e) { return { ok: false, note: 'grantGear 오류', owner: '', bag: false }; } }
    return { ok: false, note: '장비 지급 보류 — v5.2 hooks.grantGear 필요', owner: '', bag: true };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     11. 자율 원정 제안 · 승인 · 출발
     ───────────────────────────────────────────────────────────────────────── */
  function mainPartySet(save) {
    var set = { karina: 1 };
    (Array.isArray(save && save.party) ? save.party : []).forEach(function (id) { set[String(id)] = 1; });
    return set;
  }
  function expedCandidates(save, now, opt) { /* [v90 원본 expedCandidates] — 3D 에서는 '대기'(메인 파티 제외) 캐릭터 */
    now = (typeof now === 'number') ? now : nowOf(opt);
    var m = stateOf(save, now, opt), out = [], party = mainPartySet(save);
    charList(save).forEach(function (c) {
      if (!c) return;
      var id = String(c.id);
      if (!(opt && opt.includeParty) && party[id]) return; /* 메인 파티는 필드에 있으므로 대기석만 원정 후보 */
      var mem = ensureMember(save, id, now);
      if (mem.fallenUntil && mem.fallenUntil > now) return;
      if (mem.fallenExpired) return;
      if (mem.injuredUntil && mem.injuredUntil > now) return;
      if (isInExpedition(save, id)) return;
      if ((m.expeds.restUntil[id] || 0) > now) return;
      if (mem.autoRest) return; /* [제안] 스태미나 바닥 → 자동 휴식 중 */
      if (getStamina(save, id) <= 0) return;
      out.push({ id: id, c: c, mem: mem });
    });
    return out;
  }
  function pickPartners(save, leaderId, others, maxN, opt) { /* [v90 원본 + v11 관계망 가중치 패치] */
    var LC = charById(save, leaderId);
    var scored = (others || []).map(function (o) {
      var OC = o.c || charById(save, o.id);
      var ck = chemKey(charPers(LC), charPers(OC)), s = ck === 'G' ? 3 : (ck === 'N' ? 1 : -1.2);
      if (charJob(OC) !== charJob(LC)) s += 0.4;
      s -= Math.abs(ambitionOf(save, o.id) - ambitionOf(save, leaderId)) * 0.25;
      s -= Math.abs((OC.lv || 1) - (LC.lv || 1)) * 0.02;
      var rel = null; try { rel = relDominant(save, leaderId, o.id); } catch (e) {}
      if (rel && REL_POSITIVE[rel.kind]) s += 8 + Math.min(20, (rel.score || 0) / 5);
      else if (rel && REL_HOSTILE[rel.kind]) s -= 14;
      return { o: o, s: s };
    }).sort(function (a, b) { return b.s - a.s; });
    return scored.slice(0, maxN).map(function (x) { return x.o; });
  }
  function proposalQuote(save, leaderId, members, pr, opt) { /* [v90 원본 + v11 관계 대사 패치] */
    var LC = charById(save, leaderId), nm = (LC && LC.name) || '용병';
    var amb = ambitionOf(save, leaderId), rng = rngOf(opt);
    if (members && members.length) {
      var bestPos = null, bestHost = null;
      members.forEach(function (m) {
        var rel = relDominant(save, leaderId, m.id); if (!rel) return;
        var MC = m.c || charById(save, m.id);
        if (REL_POSITIVE[rel.kind] && (!bestPos || rel.score > bestPos.score)) bestPos = { kind: rel.kind, name: MC ? MC.name : '', score: rel.score };
        if (REL_HOSTILE[rel.kind] && !bestHost) bestHost = { kind: rel.kind, name: MC ? MC.name : '', score: rel.score };
      });
      if (bestPos) return nm + ' — "' + relExpedPhrase(bestPos.kind, bestPos.name) + '"';
      if (bestHost) return nm + ' — "' + bestHost.name + '랑은 ' + bestHost.kind + ' 사이지만… 이번만 어쩔 수 없이 같이 다녀오겠습니다."';
    }
    var pers = charPers(LC) || '';
    if (!members || !members.length) {
      var soloPools = {
        cautious: ['혼자 조용히 정찰하고 오겠습니다.', '혼자 가야 발이 가볍습니다. 다녀오겠습니다.'],
        cold: ['혼자 길을 짚어 보고 오겠습니다.', '혼잣말이 편합니다. 다녀오겠습니다.'],
        silent: ['…혼자 다녀오겠습니다.', '조용히 혼자 정찰하고 오겠습니다.'],
        lazy: ['혼자 느긋하게 다녀오겠습니다.', '여럿이면 피곤합니다. 혼자 다녀올게요.'],
        practical: ['혼자 움직이는 편이 빠릅니다. 다녀오겠습니다.', '혼자 효율적으로 돌고 오겠습니다.'],
        hotblooded: ['혼자서도 충분합니다! 큰 거 노리고 다녀오겠습니다.', '혼자 앞장서서 다녀오겠습니다!'],
        passion: ['혼자 정면으로 돌파하고 오겠습니다!', '혼자서도 뜨겁게 다녀오겠습니다!'],
        competitive: ['혼자서도 이길 수 있습니다. 다녀오겠습니다.', '혼자 정면 승부하고 오겠습니다.']
      };
      if (soloPools[pers]) return pick(soloPools[pers], rng);
      if (pr && pr.timid > 0) return pick(['혼자 조심조심 다녀오겠습니다.', '혼자 가볍게 둘러보고 오겠습니다.'], rng);
      return pick(['혼자 다녀오겠습니다.', '혼자 가서 정찰하고 오겠습니다.'], rng);
    }
    var pal = (members[0].c ? members[0].c.name : charName(save, members[0].id)) + (members.length > 1 ? ', ' + (members[1].c ? members[1].c.name : charName(save, members[1].id)) : '');
    var ambWord = amb >= 4 ? '큰 거 노려보려고요!' : (amb <= 2 ? '안전하게 다녀오려고요!' : '같이 다녀오려고요!');
    if (pr && pr.social > 0) return nm + ' — "' + pal + '이랑 호흡이 잘 맞아서 ' + ambWord + '"';
    if (pr && pr.solo > 0) return nm + ' — "' + pal + '이랑은 발이 맞아서 이번만 같이 다녀오겠습니다.' + (amb >= 4 ? ' 큰 거 노려보죠!' : '') + '"';
    return nm + ' — "' + pal + '이랑 같이 ' + (amb >= 4 ? '큰 거 노려보려고요!' : '무사히 다녀오려고요!') + '"';
  }
  function planProposals(save, maxNew, opt) { /* [v90 원본 expedPlanProposals] */
    opt = opt || {};
    var rng = rngOf(opt), now = nowOf(opt);
    var cands = expedCandidates(save, now, opt);
    if (!cands.length || maxNew < 1) return [];
    var pool = cands.slice();
    var m = stateOf(save, now, opt);
    var usedZones = expedActiveTeams(save).map(function (t) { return t.zone; });
    var out = [], noBase = nextTeamNo(save);
    for (var ti = 0; ti < maxNew && pool.length; ti++) {
      var lead = null, leadSc = -1;
      pool.forEach(function (x) {
        var pr = expedPersProfile(charPers(x.c), persRarityOf(x.c));
        var sc = ambitionOf(save, x.id) * 10 + Math.min(30, charPower(save, x.c) / 14) + pr.social * 8 + pr.bold * 8 - pr.timid * 3 + rng() * 6;
        if (sc > leadSc) { leadSc = sc; lead = x; }
      });
      if (!lead) break;
      var prL = expedPersProfile(charPers(lead.c), persRarityOf(lead.c));
      var others = pool.filter(function (x) { return x.id !== lead.id; });
      var group = [lead];
      if (others.length) {
        var r = rng(), pSolo = soloChance(save, lead.id), pThree = threeChance(save, lead.id);
        var wantN = (r < pSolo) ? 1 : ((r < pSolo + pThree) ? 3 : 2);
        wantN = Math.min(wantN, 1 + others.length);
        if (wantN >= 2) group = [lead].concat(pickPartners(save, lead.id, others, wantN - 1, opt));
      }
      pool = pool.filter(function (x) { return group.indexOf(x) < 0; });
      var no = Math.min(EXPED_MAX_TEAMS, noBase + out.length);
      var lvSum = 0; group.forEach(function (p) { lvSum += (p.c.lv || 1); });
      var avgLv = Math.round(lvSum / group.length);
      var zs = pickZoneStage(save, avgLv, usedZones, lead.id, opt);
      usedZones.push(zs.zone);
      var gIds = group.map(function (p) { return p.id; });
      var plan = teamPlan(save, gIds, zs.zone, avgLv, null, null, opt);
      var quote = proposalQuote(save, plan.leaderId || lead.id, group.slice(1), prL, opt);
      var ldrC = charById(save, plan.leaderId) || lead.c;
      var gCtx = { leaderId: plan.leaderId, leader: ldrC, pers: charPers(ldrC), amb: ambitionOf(save, plan.leaderId || lead.id), avgLv: avgLv, zone: zs.zone, teamSize: group.length, durMin: plan.durMin, rewardMul: plan.rewardMul, memberNames: group.map(function (p) { return p.c.name; }) };
      var goal = pickGoal(save, gCtx, opt);
      var adj = goalPlanAdjust(goal, { zone: zs.zone, durMin: plan.durMin, rewardMul: plan.rewardMul }, accidentProbFor(zs.zone, avgLv));
      plan.durMin = adj.durMin; plan.rewardMul = adj.rewardMul;
      out.push({
        no: no, slots: gIds, ids: group.map(function (p) { return String(p.c.id || ''); }), names: group.map(function (p) { return p.c.name; }),
        zone: zs.zone, zoneName: zs.zoneName, stageIdx: zs.stageIdx, stageName: zs.stageName, label: zs.label,
        durMin: plan.durMin, avgLv: avgLv, accProb: adj.accProb,
        leaderSlot: plan.leaderId, leaderId: plan.leaderId, leaderName: plan.leaderName, leaderPower: plan.leaderPower,
        baseDur: plan.baseDur, durFactor: plan.durFactor, durWhy: plan.durWhy, rewardMul: plan.rewardMul,
        quote: quote, teamSize: group.length, goal: goal
      });
    }
    return out;
  }
  function requestProposals(save, opt) { /* [v90 원본 maybeExpedRequest] — 자율 제안 요청 */
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now, opt);
    var force = !!opt.force;
    if (m.expeds.pending) return { ok: false, reason: 'pending' };
    if (!force && now < (m.expeds.nextReqAt || 0)) return { ok: false, reason: 'not_due' };
    var permit = opt.permit || m.settings.expedPermit || 'ask';
    var maxNew = Math.min(EXPED_MAX_TEAMS - expedActiveTeams(save).length, 2);
    if (maxNew < 1 || permit === 'never') { m.expeds.nextReqAt = now + rndExpedInterval(opt); return { ok: false, reason: maxNew < 1 ? 'max_teams' : 'never' }; }
    var cands = expedCandidates(save, now, opt);
    if (!cands.length) { m.expeds.nextReqAt = now + rndExpedInterval(opt); return { ok: false, reason: 'no_members' }; }
    var teams = planProposals(save, maxNew, opt);
    if (!teams.length) { m.expeds.nextReqAt = now + rndExpedInterval(opt); return { ok: false, reason: 'no_plan' }; }
    if (permit === 'always') return approvePending(save, { teams: teams, auto: true, now: now, rng: opt.rng, t: opt.t });
    m.expeds.pending = { at: now, expireAt: now + EXPED_PENDING_TTL_MS, teams: teams };
    logLine(save, '[원정]', '원정 허가 요청 — ' + teams.map(function (t) {
      return t.no + '팀: ' + t.names.join('·') + ' (' + expedLeaderLabel(t) + ') → ' + t.label + ' · ' + durLine(t) + (t.goal ? ' · 🎯 ' + t.goal.text : '');
    }).join(' / '));
    return { ok: true, pending: m.expeds.pending };
  }
  function approvePending(save, opt) { /* [v90 원본 expedApprove + v11OnExpedTeams] */
    opt = opt || {};
    var now = nowOf(opt), rng = rngOf(opt), m = stateOf(save, now, opt);
    var list = opt.teams || (m.expeds.pending ? m.expeds.pending.teams : null);
    if (!list || !list.length) return { ok: false, reason: 'no_pending' };
    var made = [];
    list.forEach(function (p) {
      var valid = (p.slots || []).map(String).filter(function (id) {
        if (!charById(save, id)) return false;
        var mem = ensureMember(save, id, now);
        if (mem.fallenUntil && mem.fallenUntil > now) return false;
        if (mem.injuredUntil && mem.injuredUntil > now) return false;
        if (mem.autoRest || getStamina(save, id) <= 0) return false;
        return true;
      });
      if (valid.length < EXPED_TEAM_SIZE || valid.length > EXPED_TEAM_MAX) return;
      if (valid.some(function (id) { return isInExpedition(save, id); })) return;
      var plan;
      if (p.leaderId && p.durWhy) {
        plan = { leaderId: p.leaderId, leaderName: p.leaderName || '', leaderPower: p.leaderPower || 0, baseDur: p.baseDur || p.durMin || 60, durFactor: (typeof p.durFactor === 'number' ? p.durFactor : 1), durMin: p.durMin, durWhy: p.durWhy, rewardMul: (typeof p.rewardMul === 'number' ? p.rewardMul : rewardMulFor(p.durFactor || 1)) };
      } else {
        plan = teamPlan(save, valid, p.zone, p.avgLv, p.baseDur || p.durMin || null, p.leaderOverrideId || null, opt);
      }
      var team = {
        id: 'tm' + (m.seq.team++), no: p.no, quote: p.quote || '', slots: valid.slice(),
        ids: valid.slice(), names: valid.map(function (id) { return charName(save, id); }),
        zone: p.zone, zoneName: p.zoneName, stageIdx: (typeof p.stageIdx === 'number' ? p.stageIdx : -1), stageName: p.stageName || '', label: p.label,
        durMin: plan.durMin, avgLv: p.avgLv, accProb: p.accProb,
        leaderId: plan.leaderId, leaderSlot: plan.leaderId, leaderName: plan.leaderName, leaderPower: plan.leaderPower,
        baseDur: plan.baseDur, durFactor: plan.durFactor, durWhy: plan.durWhy, rewardMul: plan.rewardMul,
        startAt: now, until: now + plan.durMin * 60000, goal: p.goal || null,
        channel: EXPEDITION_CHANNEL
      };
      /* ★ 원정 전용 채널 분리: 이 시점에 팀원 전원을 메인 채널에서 제외한다 */
      valid.forEach(function (id) { applyChannelFlags(save, id, true, team); });
      /* [제안값] 스태미나 소모 — 원정 시간에 비례 */
      team.staminaCost = {};
      valid.forEach(function (id) {
        var cost = Math.ceil((plan.durMin / 60) * STAMINA.expedPerHour);
        var sp = spendStamina(save, id, cost);
        team.staminaCost[id] = cost;
        /* 원정 중에는 휴식 회복을 멈춘다 */
        ensureMember(save, id, now).inExpedition = true;
        if (sp.after <= 0) ensureMember(save, id, now).autoRest = true;
      });
      m.expeds.teams[Math.max(0, Math.min(EXPED_MAX_TEAMS - 1, team.no - 1))] = team;
      made.push(team);
      valid.forEach(function (id) { loyaltyAdd(save, id, 3); }); /* [v90 원본] 허락 시 총성도 +3 */
    });
    if (!made.length) { m.expeds.pending = null; return { ok: false, reason: 'invalid' }; }
    m.expeds.pending = null;
    m.expeds.nextReqAt = now + rndExpedInterval(opt);
    m.metrics.expedsApproved = (m.metrics.expedsApproved || 0) + made.length;
    made.forEach(function (t) { onExpedTeams(save, [t], opt); });
    var hch = hook('onChannelChange'); if (hch) { try { hch(save, made.map(function (t) { return t.slots; }), EXPEDITION_CHANNEL); } catch (e) {} }
    /* v90 expedApprove 메시지 */
    var msg = '🎒 원정 출발 — ' + made.map(function (t) { return t.no + '팀 ' + t.names.join('·') + ' (' + expedLeaderLabel(t) + ') → ' + t.label + ' · ' + durLine(t) + (t.goal ? ' · 🎯 ' + t.goal.text : ''); }).join(' / ');
    logLine(save, '[원정]', msg + ' — 총성도 +3');
    return { ok: true, teams: made, auto: !!opt.auto };
  }
  function declinePending(save, opt) { /* [v90 원본 expedApplyDecline] */
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now, opt);
    var pending = opt.pending || m.expeds.pending;
    if (!pending || !pending.teams) return { ok: false };
    pending.teams.forEach(function (p) { (p.slots || []).forEach(function (id) { loyaltyAdd(save, id, -2); }); });
    m.expeds.pending = null;
    m.expeds.nextReqAt = now + rndExpedInterval(opt);
    var why = opt.reason || 'decline';
    logLine(save, '[원정]', '원정 허가 ' + (why === 'ignore' ? '무시' : '거절') + ' — ' + pending.teams.map(function (t) { return t.names.join('·'); }).join(', ') + ' 총성도 -2');
    return { ok: true };
  }
  function startExpedition(save, ids, zoneId, opt) { /* [v90 원본 expedManualLaunch] — 수동 1~3인 팀 원정 출발 */
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now, opt);
    try {
      var uniq = [];
      (ids || []).forEach(function (id) { id = String(id); if (uniq.indexOf(id) < 0 && charById(save, id)) uniq.push(id); });
      if (uniq.length < EXPED_TEAM_SIZE) return { ok: false, reason: 'need_more' };
      if (uniq.length > EXPED_TEAM_MAX) return { ok: false, reason: 'too_many' };
      for (var i = 0; i < uniq.length; i++) {
        var c = charById(save, uniq[i]);
        if (!c) return { ok: false, reason: 'empty_slot' };
        var mem = ensureMember(save, uniq[i], now);
        if (mem.fallenUntil && mem.fallenUntil > now) return { ok: false, reason: 'fallen' };
        if (mem.injuredUntil && mem.injuredUntil > now) return { ok: false, reason: 'injured' };
        if (isInExpedition(save, uniq[i])) return { ok: false, reason: 'busy' };
        if (mem.autoRest || getStamina(save, uniq[i]) <= 0) return { ok: false, reason: 'resting' }; /* [제안] 스태미나 바닥 → 자동 휴식 중 */
      }
      zoneId = parseInt(zoneId, 10) || 0;
      var z = ZONES[zoneId];
      if (!z || z.bossOnly || z.safe) return { ok: false, reason: 'bad_zone' };
      var no = parseInt(opt.teamNo, 10) || nextTeamNo(save);
      if (no < 1 || no > EXPED_MAX_TEAMS) return { ok: false, reason: 'max_teams' };
      if (m.expeds.teams[no - 1]) return { ok: false, reason: 'team_busy' };
      var lvSum = 0; uniq.forEach(function (id) { lvSum += (charById(save, id).lv || 1); });
      var avgLv = Math.round(lvSum / uniq.length);
      var stg = stageForZone(zoneId, avgLv);
      var plan = teamPlan(save, uniq, zoneId, avgLv, (opt.baseDur && Number(opt.baseDur) > 0) ? Number(opt.baseDur) : null, opt.leaderId || null, opt);
      var ldr = charById(save, plan.leaderId);
      var gCtx = { leaderId: plan.leaderId, leader: ldr, pers: charPers(ldr), amb: ambitionOf(save, plan.leaderId), avgLv: avgLv, zone: zoneId, teamSize: uniq.length, durMin: plan.durMin, rewardMul: plan.rewardMul, memberNames: uniq.map(function (id) { return charName(save, id); }) };
      var goal = pickGoal(save, gCtx, opt);
      var adj = goalPlanAdjust(goal, { zone: zoneId, durMin: plan.durMin, rewardMul: plan.rewardMul }, accidentProbFor(zoneId, avgLv));
      plan.durMin = adj.durMin; plan.rewardMul = adj.rewardMul;
      var p = {
        no: no, slots: uniq, ids: uniq.slice(), names: uniq.map(function (id) { return charName(save, id); }),
        zone: zoneId, zoneName: z.name, stageIdx: stg.stageIdx, stageName: stg.stageName, label: z.name + (stg.stageName ? ' ' + stg.stageName : ''),
        durMin: plan.durMin, avgLv: avgLv, accProb: adj.accProb,
        leaderId: plan.leaderId, leaderSlot: plan.leaderId, leaderName: plan.leaderName, leaderPower: plan.leaderPower,
        baseDur: plan.baseDur, durFactor: plan.durFactor, durWhy: plan.durWhy, rewardMul: plan.rewardMul,
        goal: goal, quote: opt.quote || ''
      };
      var res = approvePending(save, { teams: [p], auto: true, now: now, rng: opt.rng, t: opt.t, permit: 'always' });
      if (!res || !res.ok) return { ok: false, reason: 'approve_failed' };
      var team = res.teams[0];
      return { ok: true, teamNo: team.no, team: team, durMin: team.durMin, durFactor: team.durFactor, durWhy: team.durWhy, baseDur: team.baseDur, rewardMul: team.rewardMul, leaderId: team.leaderId, leaderName: team.leaderName, leaderPower: team.leaderPower, label: team.label, accProb: team.accProb, goal: goal };
    } catch (e) { return { ok: false, reason: 'error', err: String(e && e.message || e) }; }
  }
  function expedActiveTeams(save) { var out = []; (stateOf(save).expeds.teams || []).forEach(function (t) { if (t) out.push(t); }); return out; }
  function nextTeamNo(save) {
    var used = {}; expedActiveTeams(save).forEach(function (t) { used[t.no] = 1; });
    for (var n = 1; n <= EXPED_MAX_TEAMS; n++) if (!used[n]) return n;
    return 0;
  }
  function onExpedTeams(save, teams, opt) { /* [v90 원본 v11OnExpedTeams] */
    (teams || []).forEach(function (t) {
      try {
        var info = teamRelInfo(save, t.slots);
        var names = (t.names || []).join('·');
        var extra = '';
        if (info.pos) extra = ' — ' + info.pos.kind + ' ' + info.pos.a + '·' + info.pos.b + ': "' + relExpedPhrase(info.pos.kind, info.pos.b) + '"';
        else if (info.hos) extra = ' — 😤 ' + info.hos.kind + ' ' + info.hos.a + '·' + info.hos.b + ': "사이가 안 좋지만… 이번만 어쩔 수 없이 같이 다녀오겠습니다."';
        var actors = (t.slots || []).map(function (id) { var a = actorOf(save, id); return a ? { name: a.name, rarity: a.rarity } : null; }).filter(Boolean);
        pushStory(save, 'exped', '🎒 원정 출발 — ' + names + ' → ' + (t.label || t.zoneName || '') + ' · ' + (t.durMin || 0) + '분' + extra, actors, opt);
      } catch (e) {}
    });
  }
  function onExpedResult(save, res, opt) { /* [v90 원본 v11OnExpedResult] */
    if (!res) return;
    try {
      var actors = (res.slots || []).map(function (id) { var a = actorOf(save, id); return a ? { name: a.name, rarity: a.rarity } : null; }).filter(Boolean);
      var head = '🎒 ' + ((res.names || []).join('·') || '원정대') + ' — ' + (res.label || res.zoneName || '원정') + ' ';
      if (res.outcome === 'accident') {
        if (res.fallen && res.fallen.length) pushStory(save, 'exped', head + '💀 사고 — ' + res.fallen.map(function (f) { return f.name; }).join('·') + ' 전몰(24시간 유예)', actors, opt);
        else if (res.injured && res.injured.length) pushStory(save, 'exped', head + '🩹 사고 — ' + res.injured.map(function (x) { return x.name; }).join('·') + ' 부상(24시간 휴식)', actors, opt);
        else pushStory(save, 'exped', head + '💥 사고로 중단', actors, opt);
      } else {
        var lvs = (res.levels || []).filter(function (l) { return l.text; }).map(function (l) { return l.name + ' ' + l.text; }).join(', ');
        pushStory(save, 'exped', head + (res.outcome === 'great' ? '대성공' : '성공') + ' — EXP +' + fmtNum(res.exp || 0) + ' · 아덴 +' + fmtNum(res.aden || 0) + (lvs ? ' · ' + lvs : '') + (res.gearItem ? ' · 장비 [' + res.gearItem.name + ']' : ''), actors, opt);
      }
      /* [v90 원본] 팀원끼리 관계 상승: 전우 +10 · 친구 +6 · 랜덤 긍정 +3 · 사고 시 전우 +6 */
      var ss = (res.slots || []).map(String);
      for (var i = 0; i < ss.length; i++) for (var j = i + 1; j < ss.length; j++) {
        relAdd(save, ss[i], ss[j], '전우', 10, { silent: true, t: opt && opt.t });
        relAdd(save, ss[i], ss[j], '친구', 6, { silent: true, t: opt && opt.t });
        var flavor = pick(['죽마고우', '의형제', '연인', '애인', '짝사랑', '동경', '보호 대상', '호위', '사제', '빚진 사이', '친구'], rngOf(opt));
        relAdd(save, ss[i], ss[j], flavor, 3, { silent: true, t: opt && opt.t });
        if (res.outcome === 'accident') relAdd(save, ss[i], ss[j], '전우', 6, { silent: true, t: opt && opt.t });
      }
    } catch (e) {}
  }

  /* ─────────────────────────────────────────────────────────────────────────
     12. 원정 완료(보상 정산) · 틱 · 결과 수령 · 긴급 귀환
     ───────────────────────────────────────────────────────────────────────── */
  function finishTeam(save, team, opt) { /* [v90 원본 expedFinishTeam + v11OnExpedResult] */
    opt = opt || {};
    var now = nowOf(opt), rng = rngOf(opt), m = stateOf(save, now, opt);
    var z = zoneDef(team.zone) || ZONES[1];
    var res = {
      id: 'ex' + (m.seq.result++), teamNo: team.no, slots: (team.slots || []).slice(), names: (team.names || []).slice(),
      zone: team.zone, zoneName: team.zoneName || z.name, stageName: team.stageName || '', label: team.label || (team.zoneName || z.name),
      durMin: team.durMin || 0, at: now, outcome: '', exp: 0, aden: 0, scroll: 0, scrollKind: '', gearItem: null, gearNote: '', gearOwner: '',
      levels: [], fallen: [], injured: [], rarePending: false, rareResolved: '', unauth: null, unauthLeft: false,
      leaderSlot: team.leaderId || ((team.slots || [])[0] || ''), leaderId: team.leaderId || '', leaderName: team.leaderName || ((team.names || [])[0] || ''), leaderPower: team.leaderPower || 0,
      baseDur: team.baseDur || team.durMin || 0, durFactor: (typeof team.durFactor === 'number' ? team.durFactor : 1), durWhy: team.durWhy || durWhyFor(team.durFactor || 1),
      rewardMul: (typeof team.rewardMul === 'number' ? team.rewardMul : rewardMulFor(team.durFactor || 1)), goal: team.goal || null, goalResult: null
    };
    var acc = typeof team.accProb === 'number' ? team.accProb : EXPED_ACC_BASE;
    var greatBonus = (team.goal && team.goal.id === 'revenge') ? 8 : 0;
    var roll = (opt.outcomeRoll != null) ? Number(opt.outcomeRoll) : (rng() * 100);
    res.outcome = outcomeFromRoll(acc, roll, greatBonus);
    if (res.outcome === 'accident') {
      /* [v90 원본] 사고 — 보상 없음. 50% 부상(24h 휴식) / 50% 전몰(24h 유예) */
      var injuredTeam = (opt.injuredTeam != null) ? !!opt.injuredTeam : (rng() < 0.5);
      res.injured = res.injured || [];
      (team.slots || []).forEach(function (id) {
        var c = charById(save, id); if (!c) return;
        var mem = ensureMember(save, id, now);
        if (injuredTeam) {
          mem.injuredUntil = now + EXPED_INJURY_MS;
          res.injured.push({ slot: id, id: id, name: c.name, until: mem.injuredUntil, rar: charRarity(c) });
        } else {
          mem.fallenAt = now; mem.fallenUntil = now + FALLEN_MS; mem.fallenCause = '원정 중 사고'; mem.fallenWhere = res.zoneName;
          /* 2D addFallen: 대기 칸에서 제거 → 3D 에서는 파티에서 제거 + 메인 채널 제외 */
          var pi = (Array.isArray(save.party) ? save.party : []).map(String).indexOf(String(id));
          if (pi >= 0) { mem.partyIndexBefore = pi; save.party.splice(pi, 1); }
          res.fallen.push({ slot: id, id: id, name: c.name, expireAt: mem.fallenUntil, rar: charRarity(c) });
          var hf = hook('onFallen'); if (hf) { try { hf(save, c, res); } catch (e) {} }
        }
      });
      res.accidentKind = injuredTeam ? 'injured' : 'fallen';
      if (injuredTeam) { m.metrics.expedsInjuries = (m.metrics.expedsInjuries || 0) + 1; }
      else { m.metrics.expedsFallen = (m.metrics.expedsFallen || 0) + 1; }
      m.metrics.expedsAccidents = (m.metrics.expedsAccidents || 0) + 1;
    } else {
      var durH = Math.max(1, Math.min(36, (team.durMin || 60) / 60)); /* [v90 원본] 1~36시간 비례 */
      var eff = res.outcome === 'great' ? 0.6 : 0.5;              /* [v90 원본] 파티 사냥의 40~60% 효율 */
      var durMul = (typeof team.rewardMul === 'number' && team.rewardMul > 0) ? team.rewardMul : rewardMulFor(team.durFactor || 1);
      res.rewardMul = durMul;
      var baseExp = Math.max(10, Math.round((z.offline ? z.offline.exp : 100) * MOB_EXP_MUL * durH * eff * durMul * (EXPED_EXP_MULT_BY_ZONE[team.zone] || 1)));
      var baseAden = Math.max(5, Math.round((z.offline ? z.offline.aden : 50) * durH * eff * durMul * 2));   /* v5.6.30 (#73715): 원정 루멘 ×2 */
      res.exp = baseExp; res.aden = baseAden;
      addLumen(save, baseAden);
      (team.slots || []).forEach(function (id) {
        var c = charById(save, id); if (!c) return;
        var gain = res.outcome === 'great' ? Math.round(baseExp * 1.15) : baseExp;
        var rr = grantExp(save, id, gain, opt);
        if (rr) res.levels.push({ slot: id, id: id, name: c.name, from: rr.from, to: rr.to, text: rr.leveled ? ('Lv.' + rr.from + ' → Lv.' + rr.to) : '', exp: gain });
      });
      /* [v90 원본] 소환권(주문서) — 대성공: 일반 2~4 확정 + 고급 20% 1장 / 성공: 30% 일반 1~2 */
      var scrollsOut = { normal: 0, high: 0 };
      if (res.outcome === 'great') {
        var n1 = 2 + Math.floor(rng() * 3); addTickets(save, 'normal', n1); res.scroll += n1; scrollsOut.normal += n1; res.scrollKind = 'normal';
        if (rng() < 20) { addTickets(save, 'high', 1); res.scroll += 1; scrollsOut.high += 1; res.scrollKind = scrollsOut.normal ? 'mixed' : 'high'; }
      } else if (rng() < 30) {
        var n2 = 1 + Math.floor(rng() * 2); addTickets(save, 'normal', n2); res.scroll += n2; scrollsOut.normal += n2; res.scrollKind = 'normal';
      }
      res.scrollsOut = scrollsOut;
      /* [v90 원본] 장비 — 일반~매직 자동착용, 희귀 이상 매스터 허락(또는 제멋대로 성향 허락 없이 착용) */
      var g = null;
      var gChanceUp = team.goal ? ({ treasure_hunt: 22, rare: 16, gear: 26 }[team.goal.id] || 0) : 0;
      if (res.outcome === 'great' || rng() < (30 + gChanceUp)) {
        var rar = (team.goal && team.goal.id === 'rare') ? rollGearRarity('great', rng) : rollGearRarity(res.outcome, rng);
        var gslot = (team.goal && team.goal.id === 'gear' && rng() < 0.6 && GEAR_SLOT_NAMES[team.goal.targetSlot]) ? team.goal.targetSlot : pick(GEAR_SLOT_KEYS, rng);
        g = makeGearDescriptor(save, gslot, rar, Math.round((V90_ZP[team.zone] != null ? V90_ZP[team.zone] : (Number(team.zone) || 1)) * 6 + 2), opt);
        if (team.goal && team.goal.id === 'treasure_hunt') res.adenBonus = Math.round((z.offline ? z.offline.aden : 50) * 0.4 * 2);   /* v5.6.30: 원정 보물 목표 루멘 ×2 */
      }
      if (g) {
        res.gearItem = g;
        var gRank = RARITY_RANK[g.rarity] != null ? RARITY_RANK[g.rarity] : 0;
        var cands = (team.slots || []).filter(function (id) { var c = charById(save, id); return c && canEquipChar(save, c, g); });
        if (gRank <= 1) {
          if (cands.length) {
            var gr = grantGearToChar(save, cands[0], g, opt);
            if (gr.ok) { res.gearOwner = cands[0]; res.gearNote = gr.note || (charName(save, cands[0]) + ' 장착'); if (gr.bag) res.gearPending = true; }
            else { res.gearPending = true; res.gearNote = gr.note; }
          } else { res.gearPending = true; res.gearNote = '가방 보관 (착용 가능한 사람 없음)'; }
        } else {
          var hit = null;
          for (var ui = 0; ui < cands.length; ui++) {
            var pct = unauthPct(save, cands[ui]);
            if (pct > 0 && rng() * 100 < pct) { hit = cands[ui]; break; }
          }
          if (hit) {
            var gr2 = grantGearToChar(save, hit, g, opt);
            if (gr2.ok) {
              g.unauth = { slot: hit, id: hit, name: charName(save, hit), at: now };
              g.unauthAck = false;
              res.unauth = { slot: hit, id: hit, name: charName(save, hit), item: g.name, gearId: g.id };
              res.gearOwner = hit; res.gearNote = gr2.note || (charName(save, hit) + ' 장착');
              m.metrics.expedsUnauth = (m.metrics.expedsUnauth || 0) + 1;
            } else { res.rarePending = true; res.gearNote = gr2.note; }
          } else {
            res.rarePending = true; /* 매스터 판단 대기 (v90 expedApplyRare) */
          }
        }
      }
      m.metrics.expedsSuccess = (m.metrics.expedsSuccess || 0) + (res.outcome === 'great' ? 1 : 0);
      m.metrics.expedsGreat = (m.metrics.expedsGreat || 0) + (res.outcome === 'great' ? 1 : 0);
      m.metrics.expedsDone = (m.metrics.expedsDone || 0) + 1;
    }
    /* 🎯 목표 판정 + 달성 보너스 (레벨업 반영 후) */
    try { applyGoalResult(save, res, team, opt); } catch (e) {}
    (res.levels || []).forEach(function (l) { if (l.text) logLine(save, '[원정]', res.teamNo + '팀 ' + l.name + ' — ' + l.text); });
    logLine(save, '[원정]', res.teamNo + '팀 원정 결과 — ' + ({ success: '성공', great: '대성공', accident: '사고' }[res.outcome] || res.outcome) + ' · ' + expedLeaderLabel(res) + ' · ' + durLine(res) + (res.goal ? ' · 🎯 ' + res.goal.text + ' → ' + (res.goalResult ? (res.goalResult.ok ? '✅ ' : '') + res.goalResult.verdict : '') : ''));
    /* ★ 완료/귀환 → 메인 채널 복귀 + 10분 휴식 */
    (team.slots || []).forEach(function (id) {
      applyChannelFlags(save, id, false);
      ensureMember(save, id, now).restUntil = now + EXPED_REST_MS;
      m.expeds.restUntil[id] = now + EXPED_REST_MS;
    });
    /* [v90 원본] v11OnExpedResult: 스토리 + 관계 상승 */
    onExpedResult(save, res, opt);
    return res;
  }
  function pushResult(save, res) { var m = stateOf(save); m.expeds.results.push(res); if (m.expeds.results.length > 8) m.expeds.results = m.expeds.results.slice(-8); }
  function forceFinish(save, teamNo, opt) { /* 테스트·디버그용: 지정 팀을 즉시 완료 */
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now, opt);
    for (var i = 0; i < m.expeds.teams.length; i++) {
      var t = m.expeds.teams[i];
      if (t && (!teamNo || t.no === teamNo)) {
        var res = finishTeam(save, t, opt);
        m.expeds.teams[i] = null;
        pushResult(save, res);
        var hch = hook('onChannelChange'); if (hch) { try { hch(save, t.slots, MAIN_CHANNEL); } catch (e) {} }
        return { ok: true, res: res };
      }
    }
    return { ok: false, reason: 'no_team' };
  }
  function tick(save, now, opt) { /* [v90 원본 updateExpeditionRealtime + v11InnStep(훈련) + 스태미나(제안)] */
    opt = opt || {};
    now = (typeof now === 'number') ? now : nowOf(opt);
    var m = stateOf(save, now, opt), rng = rngOf(opt);
    var out = { ok: true, changed: false, completed: [], trained: null, stamina: null, hostileDue: null, pendingExpired: false };
    var dt = (typeof opt.dtMs === 'number') ? opt.dtMs : Math.max(0, now - (m.lastTickAt || now));
    /* 1) 스태미나 회복 · 자동 휴식 */
    out.stamina = tickStamina(save, now, dt);
    if (out.stamina.changed && out.stamina.changed.length) out.changed = true;
    /* 2) 훈련장 자율 수련 (12초 틱) */
    if ((m.inn.tier || 0) >= 1 && !opt.noTrain) {
      if (!m.inn.lastTrainAt) m.inn.lastTrainAt = now;
      else if (now - m.inn.lastTrainAt >= INN_TRAIN_TICK_MS) {
        out.trained = trainTick(save, now, { force: opt.forceTrain === true, now: now, rng: opt.rng });
        if (out.trained && out.trained.ok) out.changed = true;
      }
    }
    /* 3) 원정 제안 만료(90초 무시) */
    if (m.expeds.pending && now > (m.expeds.pending.expireAt || 0)) {
      var p = m.expeds.pending; m.expeds.pending = null; out.changed = true; out.pendingExpired = true;
      declinePending(save, { pending: p, reason: 'ignore', now: now, rng: opt.rng });
    }
    /* 4) 원정 팀 완료 */
    for (var i = 0; i < m.expeds.teams.length; i++) {
      var t = m.expeds.teams[i]; if (!t) continue;
      if (now >= (t.until || 0)) {
        var res = finishTeam(save, t, { now: now, rng: opt.rng, outcomeRoll: opt.outcomeRoll, injuredTeam: opt.injuredTeam });
        m.expeds.teams[i] = null;
        pushResult(save, res);
        out.completed.push(res);
        out.changed = true;
      }
    }
    if (out.completed.length) {
      out.changed = true;
      var hch = hook('onChannelChange'); if (hch) { try { hch(save, out.completed.map(function (r) { return r.slots; }), MAIN_CHANNEL); } catch (e) {} }
    }
    /* 5) 전몰 유예 만료 → 영구 소멸 후처리 */
    Object.keys(m.members).forEach(function (id) {
      var mem = m.members[id]; if (!mem || !mem.fallenUntil) return;
      if (mem.fallenUntil <= now && !mem.fallenExpired) {
        mem.fallenExpired = true; mem.fallenUntil = 0; out.changed = true;
        var hfe = hook('onFallenExpire'); if (hfe) { try { hfe(save, charById(save, id), mem); } catch (e) {} }
        logLine(save, '[소멸]', charName(save, id) + ' — 24시간이 지나 영원히 떠났습니다');
      }
    });
    /* 6) 자율 원정 제안 (다음 요청 시각 도달 · 결과 모달/대기 없음) */
    if (!m.expeds.pending && !out.completed.length && now >= (m.expeds.nextReqAt || 0) && !opt.noRequest) {
      try { out.request = requestProposals(save, { now: now, rng: opt.rng, permit: opt.permit }); } catch (e) {}
    }
    /* 7) 적대 관계 자율 원한 결투 — v90 은 5~10분 간격으로 '예약'. 3D 에서는 이벤트만 반환(전투는 3D 엔진/호스트 판정) */
    if (m.settings.autoHostile !== false && !opt.noHostile && now >= (m.inn.nextHostileAt || 0)) {
      m.inn.nextHostileAt = now + 300000 + rng() * 300000;
      var pairs = hostilePairsInRoster(save, now);
      if (pairs.length) { var pr = pairs[Math.floor(rng() * pairs.length) % pairs.length]; out.hostileDue = pr; out.changed = true; }
    }
    m.lastTickAt = now;
    m.updatedAt = now;
    return out;
  }
  function claimResult(save, opt) { /* [v90 원본 expedResultNext] */
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now, opt);
    if (!m.expeds.results.length) return { ok: true, done: true };
    var res = m.expeds.results[0];
    if (res.rarePending) return { ok: false, reason: 'rare_pending' };
    if (res.unauth && !res.unauthLeft) {
      if (charById(save, res.unauth.slot || res.unauth.id)) { loyaltyAdd(save, res.unauth.slot || res.unauth.id, 2); res.unauthLeft = true; }
      if (res.gearItem) res.gearItem.unauthAck = true;
    }
    var g = res.gearItem;
    m.expeds.results.shift();
    if (res.rareResolved === 'bag' && g) return { ok: true, needGearChoice: true, gear: g, res: res, more: m.expeds.results.length > 0 };
    return { ok: true, more: m.expeds.results.length > 0, res: res, done: m.expeds.results.length === 0 };
  }
  function applyRareDecision(save, action, id, opt) { /* [v90 원본 expedApplyRare] 희귀 이상 장비 — 매스터 결정 */
    opt = opt || {};
    var m = stateOf(save, opt.now, opt);
    var res = m.expeds.results[0];
    if (!res || !res.rarePending) return { ok: false };
    var g = res.gearItem; if (!g) return { ok: false };
    if (action === 'equip') {
      var cid = id || (res.slots && res.slots[0]);
      var gr = grantGearToChar(save, cid, g, opt);
      if (!gr.ok) return { ok: false, reason: 'grant_failed', note: gr.note };
      res.rarePending = false; res.rareResolved = 'equip'; res.gearOwner = cid; res.gearNote = gr.note || (charName(save, cid) + ' 착용 (매스터 허락)');
      logLine(save, '[원정]', '매스터 허락 — [' + g.name + '] → ' + charName(save, cid), 'loot');
    } else if (action === 'bag') {
      var h = hook('grantGearBag');
      if (h) { try { h(save, g); } catch (e) {} }
      res.rarePending = false; res.rareResolved = 'bag'; res.gearNote = '가방 보관 (매스터 선택)';
      logLine(save, '[원정]', '매스터 선택 — [' + g.name + '] 가방 보관', 'loot');
    } else return { ok: false };
    m.metrics.expedsRareMaster = (m.metrics.expedsRareMaster || 0) + 1;
    return { ok: true, resolved: res.rareResolved, gear: g.name };
  }
  function recallRatio(team, now) { /* [v90 원본 expedRecallRatio] 5%~100% */
    var t0 = (team && team.startAt) ? team.startAt : ((now || nowOf()) - 1);
    var t1 = (team && team.until) ? team.until : (now || nowOf());
    var total = Math.max(1, t1 - t0), elapsed = Math.max(0, (now || nowOf()) - t0);
    return Math.max(0.05, Math.min(1.0, elapsed / total));
  }
  function emergencyRecall(save, teamNo, opt) { /* [v90 원본 expedEmergencyRecall] 긴급 귀환 — 사고 0% · 경과 비율 비례 정산 */
    opt = opt || {};
    var now = nowOf(opt), rng = rngOf(opt), m = stateOf(save, now, opt);
    var idx = -1, i;
    for (i = 0; i < m.expeds.teams.length; i++) { var tt = m.expeds.teams[i]; if (tt && (teamNo == null || !teamNo || tt.no === teamNo)) { idx = i; break; } }
    var team = idx >= 0 ? m.expeds.teams[idx] : null;
    if (!team) return { ok: false, reason: 'no_team' };
    var ratio = recallRatio(team, now), pct = Math.round(ratio * 100);
    var z = zoneDef(team.zone) || ZONES[1];
    var durH = Math.max(0.08, (team.durMin || 15) / 60);
    var eff = 0.5; /* 정상 성공 보상 기준 — 사고·대성공 주사위 없음 */
    var durMul = (typeof team.rewardMul === 'number' && team.rewardMul > 0) ? team.rewardMul : rewardMulFor(team.durFactor || 1);
    var zoneMul = (EXPED_EXP_MULT_BY_ZONE[team.zone] || 1);
    var baseExp = Math.max(10, Math.round((z.offline ? z.offline.exp : 100) * MOB_EXP_MUL * durH * eff * durMul * zoneMul));
    var baseAden = Math.max(5, Math.round((z.offline ? z.offline.aden : 50) * durH * eff * durMul * 2));   /* v5.6.30 (#73715): 원정 루멘 ×2 */
    var expGain = Math.max(1, Math.round(baseExp * ratio));
    var adenGain = Math.max(1, Math.round(baseAden * ratio));
    var res = {
      id: 'ex' + (m.seq.result++), teamNo: team.no, slots: (team.slots || []).slice(), names: (team.names || []).slice(),
      zone: team.zone, zoneName: team.zoneName || z.name, stageName: team.stageName || '', label: team.label || (team.zoneName || z.name),
      durMin: team.durMin || 0, at: now, outcome: 'recall', exp: expGain, aden: adenGain, scroll: 0, scrollKind: '', gearItem: null, gearNote: '', gearOwner: '',
      levels: [], fallen: [], injured: [], rarePending: false, rareResolved: '', unauth: null, unauthLeft: false,
      leaderSlot: team.leaderId || ((team.slots || [])[0] || ''), leaderId: team.leaderId || '', leaderName: team.leaderName || ((team.names || [])[0] || ''), leaderPower: team.leaderPower || 0,
      baseDur: team.baseDur || team.durMin || 0, durFactor: (typeof team.durFactor === 'number' ? team.durFactor : 1), durWhy: team.durWhy || durWhyFor(team.durFactor || 1),
      rewardMul: durMul, goal: team.goal || null, goalResult: null,
      recall: { ratio: Math.round(ratio * 1000) / 1000, pct: pct, elapsedMin: Math.round((now - (team.startAt || now)) / 60000), totalMin: Math.round(((team.until || now) - (team.startAt || now)) / 60000), potions: 0, note: '긴급 귀환 정산(' + pct + '% 진행)' }
    };
    addLumen(save, adenGain);
    (team.slots || []).forEach(function (id) {
      var c = charById(save, id); if (!c) return;
      var rr = grantExp(save, id, expGain, opt);
      if (rr) res.levels.push({ slot: id, id: id, name: c.name, from: rr.from, to: rr.to, text: rr.leveled ? ('Lv.' + rr.from + ' → Lv.' + rr.to) : '', exp: expGain });
    });
    if (rng() < 0.30 * ratio) { addTickets(save, 'normal', 1); res.scroll = 1; res.scrollKind = 'normal'; }
    if (ratio >= 0.5) { var potG = 1 + (ratio >= 0.9 ? 1 : 0); addPotions(save, potG); res.recall.potions = potG; }
    else if (rng() < ratio) { addPotions(save, 1); res.recall.potions = 1; }
    if (rng() < 0.30 * ratio) {
      var rar = rng() < 0.65 ? 'common' : 'uncommon';
      var g = makeGearDescriptor(save, pick(GEAR_SLOT_KEYS, rng), rar, Math.round((V90_ZP[team.zone] != null ? V90_ZP[team.zone] : (Number(team.zone) || 1)) * 6 + 2), opt);
      var cands = (team.slots || []).filter(function (id) { var c = charById(save, id); return c && canEquipChar(save, c, g); });
      res.gearItem = g;
      if (cands.length) { var gr = grantGearToChar(save, cands[0], g, opt); if (gr.ok) { res.gearOwner = cands[0]; res.gearNote = gr.note; } else { res.gearPending = true; res.gearNote = gr.note; } }
      else { res.gearPending = true; res.gearNote = '가방 보관 (착용 가능한 사람 없음)'; }
    }
    if (ratio >= 0.5 && !res.gearItem && res.scroll <= 0) { addTickets(save, 'normal', 1); res.scroll = 1; res.scrollKind = 'normal'; }
    m.expeds.teams[idx] = null;
    (team.slots || []).forEach(function (id) {
      applyChannelFlags(save, id, false);
      m.expeds.restUntil[id] = now + EXPED_REST_MS;
      ensureMember(save, id, now).restUntil = now + EXPED_REST_MS;
    });
    m.expeds.results.unshift(res);
    if (m.expeds.results.length > 8) m.expeds.results.length = 8;
    var msg = '🚨 ' + res.teamNo + '팀 긴급 귀환 정산(' + pct + '% 진행) — ' + res.names.join(' · ') + ' · 경험치 +' + fmtNum(expGain) + ' · 아덴 +' + fmtNum(adenGain) + (res.scroll ? ' · 주문서 +' + res.scroll : '') + (res.gearItem ? ' · [' + res.gearItem.name + ']' : '') + (res.recall.potions ? ' · 물약 +' + res.recall.potions : '');
    logLine(save, '[원정]', msg);
    if (opt.story !== false) pushStory(save, 'exped', '🚨 ' + res.teamNo + '팀 긴급 귀환(' + pct + '% 진행) — ' + res.names.join('·') + ' → ' + res.label + ' · 경험치 +' + fmtNum(expGain) + ' · 아덴 +' + fmtNum(adenGain), (team.slots || []).map(function (id) { var a = actorOf(save, id); return a ? { name: a.name, rarity: a.rarity } : null; }).filter(Boolean), { t: opt.t, now: now });
    m.metrics.expedsRecalls = (m.metrics.expedsRecalls || 0) + 1;
    var hch = hook('onChannelChange'); if (hch) { try { hch(save, team.slots, MAIN_CHANNEL); } catch (e) {} }
    return { ok: true, res: res, pct: pct, ratio: Math.round(ratio * 1000) / 1000, exp: expGain, aden: adenGain, levels: res.levels, scroll: res.scroll, gear: res.gearItem ? res.gearItem.name : null, potions: res.recall.potions };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     13. 여관방 · 훈련장 자율 수련
     ───────────────────────────────────────────────────────────────────────── */
  function innTierDef(idx) { return V11_TIERS[Math.max(0, Math.min(V11_TIERS.length - 1, Math.round(Number(idx) || 0)))]; }
  function innTierPrice(t) { t = t || V11_TIERS[0]; return Math.round((t.basePrice || 0) * (t.marketMult || 1)); }
  function tierPrice(idx) { var t = V11_TIERS[clampInt(idx, 0, V11_TIERS.length - 1)]; return Math.round((t.basePrice || 0) * (t.marketMult || 1)); }
  function roomUnlocked(tier, room) { return (tier || 0) >= (room && room.unlock || 0); }
  function trainMul(tier) { return tier >= 5 ? 1.5 : (tier >= 3 ? 1.2 : 1.0); } /* [v90 원본 v11TrainMul] */
  function trainerPct(c) { /* [v90 원본 v11TrainerPct] */
    var p = charPers(c);
    if (p === 'lazy') return 0.15;
    if (['hotblooded', 'passion', 'competitive', 'brave', 'honor', 'stubborn', 'wild', 'vengeful', 'ascetic', 'perfectionist', 'studious', 'principled'].indexOf(p) >= 0) return 0.85;
    if (['coward', 'timid', 'cautious', 'silent', 'practical', 'frugal', 'spendthrift', 'playful', 'chatty', 'romantic'].indexOf(p) >= 0) return 0.35;
    return 0.55;
  }
  function innRoster(save, now) { /* [v90 원본 v11InnRoster] — 3D: 대기 캐릭터(메인 파티 제외) · 원정 중 제외 */
    now = (typeof now === 'number') ? now : nowOf();
    var out = [], party = mainPartySet(save), m = stateOf(save, now);
    charList(save).forEach(function (c) {
      if (!c) return;
      var id = String(c.id);
      if (party[id]) return;
      var mem = ensureMember(save, id, now);
      if ((mem.fallenUntil && mem.fallenUntil > now) || mem.fallenExpired) return;
      if (isInExpedition(save, id)) return;
      var state = 'idle';
      if (mem.injuredUntil && mem.injuredUntil > now) state = 'rest';
      else if ((m.inn.tier || 0) >= 1 && m.inn.trainers && m.inn.trainers[id] && m.inn.trainers[id] > now) state = 'train';
      else if (mem.autoRest || mem.resting || mem.restUntil > now) state = 'rest';
      out.push({ id: id, c: c, state: state });
    });
    return out;
  }
  function innStepRelations(save, now, opt) { /* [v90 원본 v11InnStep 여관방 30초 관계 이벤트] */
    opt = opt || {};
    var m = stateOf(save, now, opt);
    var roster = innRoster(save, now);
    var out = { relEvent: null };
    if (roster.length >= 2 && now - (m.inn.relAt || 0) >= 30000) {
      m.inn.relAt = now;
      var rng = rngOf(opt);
      var idle = roster.filter(function (p) { return p.state !== 'rest'; });
      if (idle.length >= 2) {
        var a = idle[Math.floor(rng() * idle.length) % idle.length], bb = idle[Math.floor(rng() * idle.length) % idle.length];
        if (a.id !== bb.id) {
          var kind = pick(['친구', '전우', '동경', '친구', '사제'], rng);
          var rr = relAdd(save, a.id, bb.id, kind, 2, { silent: true, t: opt.t, now: now });
          out.relEvent = { a: a.id, b: bb.id, kind: kind, res: rr };
          if (rr && rr.dom !== rr.prev && rr.dom) pushStory(save, 'rel', '🏠 여관방 생활 — ' + a.c.name + ' ↔ ' + bb.c.name + ' ‘' + rr.dom + '’ 관계', [{ name: a.c.name, rarity: charRarity(a.c) }, { name: bb.c.name, rarity: charRarity(bb.c) }], { t: opt.t, now: now });
        }
      }
    }
    return out;
  }
  function trainTick(save, now, opt) { /* [v90 원본 v11TrainTick + [제안] 스태미나 최소 소모] */
    opt = opt || {};
    now = (typeof now === 'number') ? now : nowOf(opt);
    var rng = rngOf(opt), m = stateOf(save, now, opt);
    if ((m.inn.tier || 0) < 1) return { ok: false, reason: 'locked', need: V11_TIERS[1].region + ' · ' + V11_TIERS[1].gradeName + ' ' + V11_TIERS[1].pyeong + '평 (훈련장 해금)' };
    var gained = [];
    var roster = innRoster(save, now);
    roster.forEach(function (p) {
      var id = p.id, c = p.c, mem = ensureMember(save, id, now);
      if (p.state === 'rest' || (mem.injuredUntil && mem.injuredUntil > now)) return;
      if (mem.autoRest || getStamina(save, id) <= 0) { mem.autoRest = true; return; }
      var go = (opt.force === true || opt.force === 'all') || rng() < trainerPct(c);
      if (!go) return;
      /* [제안] 훈련장은 최소한으로만 소모 */
      var cost = STAMINA.trainPerHour * (INN_TRAIN_TICK_MS / 3600000);
      if (m.settings.staminaEnabled !== false) spendStamina(save, id, cost);
      var base = Math.max(4, Math.round(expNeedOf(c.lv || 1) * 0.012)); /* [v90 원본] */
      var gain = Math.max(1, Math.round(base * trainMul(m.inn.tier || 0))); /* [v90 원본] */
      var lv0 = c.lv || 1;
      var rr = grantExp(save, id, gain, opt);
      if (!rr) return;
      m.inn.trainers[id] = now + INN_TRAIN_SHOW_MS;
      gained.push({ slot: id, id: id, name: c.name, rarity: charRarity(c), gain: gain, lv0: lv0, lv1: c.lv, lvUp: rr.leveled });
    });
    m.inn.lastTrainAt = now;
    if (gained.length) {
      m.inn.trainCount = (m.inn.trainCount || 0) + gained.length;
      m.metrics.trainCount = (m.metrics.trainCount || 0) + gained.length;
      /* [v90 원본] 함께 수련한 아바타끼리 사제 · 동경 · 친구 관계 상승 (+4) */
      for (var i = 0; i < gained.length; i++) for (var j = i + 1; j < gained.length; j++) {
        var kind = pick(['사제', '동경', '친구'], rng);
        var rr2 = relAdd(save, gained[i].id, gained[j].id, kind, 4, { silent: true, t: opt.t, now: now });
        if (rr2 && rr2.dom !== rr2.prev && rr2.dom) pushStory(save, 'rel', '⚔ 훈련장 — ' + gained[i].name + ' ↔ ' + gained[j].name + ' ‘' + rr2.dom + '’ 관계', [{ name: gained[i].name, rarity: gained[i].rarity }, { name: gained[j].name, rarity: gained[j].rarity }], { t: opt.t, now: now });
      }
      var line = gained.map(function (g) { return g.name + ' +' + g.gain + (g.lvUp ? ' (Lv.' + g.lv1 + '!)' : ''); }).join(', ');
      var tx = '⚔ 훈련장 자율 수련 — ' + line + ' EXP';
      logLine(save, '[수련]', tx);
      /* [v90 원본 v38] 훈련장 자율 수련 EXP 수치 로그는 스토리 `대화`에 기록하지 않는다 (순수 대화만) */
    }
    return { ok: true, tier: m.inn.tier, gained: gained, mul: trainMul(m.inn.tier || 0), count: m.inn.trainCount || 0 };
  }
  function setBacker(save, on, opt) { /* [v90 원본 v11SetBacker] */
    var m = stateOf(save, opt && opt.now, opt);
    m.inn.leaderBacker = !!on;
    var loy = leaderLoyalty(save);
    var txt = '👑 리더 적극 지지 ' + (m.inn.leaderBacker ? 'ON' : 'OFF') + ' — 희귀 쟁탈 어필을 리더가 자동 판정' + (m.inn.leaderBacker ? '합니다' : '하지 않습니다');
    logLine(save, '[지지]', txt);
    pushStory(save, 'item', '👑 마스터가 리더 적극 지지를 ' + (m.inn.leaderBacker ? '켰습니다' : '껐습니다') + ' (리더 신임도 ' + loy + ')', null, { t: opt && opt.t });
    return { ok: true, leaderBacker: m.inn.leaderBacker, loyalty: loy };
  }
  function innBuy(save, idx, opt) { /* [v90 원본 v11InnBuy] — 아덴(→3D 루멘)으로 아지트 등급 순차 구매 */
    opt = opt || {};
    var m = stateOf(save, opt.now, opt);
    idx = Math.round(Number(idx));
    var t = V11_TIERS[idx];
    if (!t) return { ok: false, reason: 'bad_tier' };
    if (idx <= (m.inn.tier || 0)) return { ok: false, reason: 'already', tier: m.inn.tier || 0 };
    if (idx !== (m.inn.tier || 0) + 1) return { ok: false, reason: 'order', need: (m.inn.tier || 0) + 1 };
    var cost = tierPrice(idx);
    if ((Number(save.lumen) || 0) < cost) return { ok: false, reason: 'aden', cost: cost, have: Number(save.lumen) || 0 };
    save.lumen = (Number(save.lumen) || 0) - cost;
    m.inn.tier = idx;
    var extra = '';
    if (idx === 1) extra = ' · ⚔ 훈련장 해금!';
    else if (idx === 2) extra = ' · 🛁 휴식 라운지 해금';
    else if (idx === 3) extra = ' · 🔨 대장간/장비실 · 📚 서고 해금';
    else if (idx === 4) extra = ' · 🗺 작전실/회의실 해금';
    else if (idx === 5) extra = ' · 👑 특실/펜트하우스 — 방 10개 풀개방!';
    var msg = '🏠 아지트 구매 — ' + t.region + ' · ' + t.gradeName + ' ' + t.pyeong + '평 (' + fmtNum(cost) + ' 아덴)' + extra;
    logLine(save, '[아지트]', msg);
    pushStory(save, 'item', msg, null, { t: opt.t });
    return { ok: true, tier: m.inn.tier, cost: cost, aden: save.lumen };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     14. 적대 관계 폭주 결투 · 쟁탈 어필 자동 위임 (리더 판단)
     ───────────────────────────────────────────────────────────────────────── */
  function berserkUpCheck(pers, trait, kws) { /* [v90 원본 v11BerserkUpCheck] */
    var p = pers || '', tr = trait || '', k = kws || [];
    var prob = DUEL_BERSERK_BASE_PCT;
    var upP = ['hotblooded', 'vengeful', 'wild', 'competitive', 'selfish', 'liar', 'traitor', 'stubborn'];
    var dnP = ['cautious', 'coward', 'timid', 'silent', 'ascetic', 'practical', 'lazy'];
    if (upP.indexOf(p) >= 0) prob += 15;
    else if (dnP.indexOf(p) >= 0) prob -= 15;
    if (['brute', 'duelist', 'zealot'].indexOf(tr) >= 0) prob += 10;
    var upK = ['호전적', '다혈질', '승부욕', '반항기', '겁없음', '제멋대로', '호탕함', '집착', '탐욕', '거만'];
    var dnK = ['게으름', '소심', '신중', '냉철함', '상냥함', '겸손', '다정함'];
    var upHit = 0, dnHit = 0;
    k.forEach(function (w) { if (upK.indexOf(w) >= 0) upHit++; if (dnK.indexOf(w) >= 0) dnHit++; });
    prob += Math.min(15, upHit * 5) - Math.min(15, dnHit * 5);
    return prob;
  }
  function berserkProb(save, id, relation) { /* [v90 원본 v11BerserkProb] */
    var c = charById(save, id) || {};
    var kws = (c.keywords && Array.isArray(c.keywords)) ? c.keywords : [];
    var prob = berserkUpCheck(charPers(c), c.traitType || '', kws);
    if (relation === '원수') prob += 5;
    return Math.max(DUEL_BERSERK_MIN_PCT, Math.min(DUEL_BERSERK_MAX_PCT, Math.round(prob)));
  }
  function hostilePairsInRoster(save, now) { /* [v90 원본 v11HostilePairsInRoster] */
    now = (typeof now === 'number') ? now : nowOf();
    var out = [], roster = innRoster(save, now);
    for (var i = 0; i < roster.length; i++) for (var j = i + 1; j < roster.length; j++) {
      var rel = relDominant(save, roster[i].id, roster[j].id);
      if (rel && REL_HOSTILE[rel.kind]) out.push({ a: roster[i].id, b: roster[j].id, kind: rel.kind });
    }
    return out;
  }
  function resolveHostileDuel(save, aId, bId, opt) { /* [v90 원본 v11StartHostileDuel + v11OnContestFinalize(grudge)] 간이 판정 */
    opt = opt || {};
    var now = nowOf(opt), rng = rngOf(opt), m = stateOf(save, now, opt);
    var A = actorOf(save, aId), B = actorOf(save, bId);
    if (!A || !B || A.key === B.key) return { ok: false, reason: 'no_actor' };
    var rel = relDominant(save, aId, bId);
    if (!rel || !REL_HOSTILE[rel.kind]) return { ok: false, reason: 'not_hostile', relation: rel ? rel.kind : '' };
    var probA = berserkProb(save, aId, rel.kind), probB = berserkProb(save, bId, rel.kind);
    var prob = Math.round((probA + probB) / 2);
    var berserk;
    if (opt.forceBerserk === true) berserk = true;
    else if (opt.forceBerserk === false) berserk = false;
    else berserk = rng() * 100 < prob;
    var fatal = false;
    if (berserk) {
      if (rel.kind === '경계대상') fatal = false; /* 경계대상: 10% 미만 부상까지만 · 0% 방어 */
      else if (opt.forceFatal === true) fatal = true;
      else if (opt.forceFatal === false) fatal = false;
      else fatal = rng() < (rel.kind === '원수' ? 0.7 : 0.5);
    }
    /* 승자: opt.winnerId 또는 전투력 비교(동률 rng) */
    var wId, lId;
    if (opt.winnerId && (String(opt.winnerId) === A.key || String(opt.winnerId) === B.key)) { wId = String(opt.winnerId); lId = (wId === A.key) ? B.key : A.key; }
    else if (A.power > B.power) { wId = A.key; lId = B.key; }
    else if (B.power > A.power) { wId = B.key; lId = A.key; }
    else { wId = rng() < 0.5 ? A.key : B.key; lId = (wId === A.key) ? B.key : A.key; }
    var hpPct;
    if (opt.finalHpPct != null) hpPct = Math.max(0, Math.min(100, Number(opt.finalHpPct)));
    else if (!berserk) hpPct = DUEL_SAFE_STOP_PCT; /* 30% 안전 중단 */
    else if (fatal && rel.kind !== '경계대상') hpPct = 0;
    else if (rel.kind === '경계대상') hpPct = 1 + Math.floor(rng() * 9); /* 10% 미만 부상까지 */
    else hpPct = (rng() < 0.5) ? (1 + Math.floor(rng() * 9)) : (10 + Math.floor(rng() * 20));
    var accident = null;
    if (berserk && hpPct <= 0 && rel.kind !== '경계대상') accident = 'fallen';
    else if (berserk && hpPct < DUEL_INJURY_LINE_PCT) accident = 'injured';
    var wC = charById(save, wId), lC = charById(save, lId);
    var extraLine = '';
    if (accident === 'fallen') {
      var lm = ensureMember(save, lId, now);
      lm.fallenAt = now; lm.fallenUntil = now + V11_FALLEN_MS; lm.fallenCause = '원한 결투 사고'; lm.fallenWhere = '여관방 아지트';
      var pi = (Array.isArray(save.party) ? save.party : []).map(String).indexOf(String(lId));
      if (pi >= 0) { lm.partyIndexBefore = pi; save.party.splice(pi, 1); }
      m.metrics.hostileFallen = (m.metrics.hostileFallen || 0) + 1;
      extraLine = '💀 ' + lC.name + ', ' + wC.name + '와의 원한 결투 끝에 HP 0% — 전몰 유예 명단 등록(24시간 내 부활 주문서로 복구 가능)';
      var hf = hook('onFallen'); if (hf) { try { hf(save, lC, { outcome: 'fallen', zoneName: '여관방 아지트' }); } catch (e) {} }
    } else if (accident === 'injured') {
      var lm2 = ensureMember(save, lId, now);
      lm2.injuredUntil = now + V11_INJURY_MS;
      m.metrics.hostileInjured = (m.metrics.hostileInjured || 0) + 1;
      extraLine = '🩹 ' + lC.name + ', ' + wC.name + '와의 원한 결투 끝에 HP ' + hpPct + '% — 10% 미만 중상(24시간 휴식)';
    } else {
      extraLine = (berserk ? '🔥 폭주까지 갔지만 ' : '✋ ') + 'HP 30% 안전 중단 — 사고 없음 (' + rel.kind + ' · 폭주 판정 ' + prob + '%)';
    }
    m.metrics.hostileDuels = (m.metrics.hostileDuels || 0) + 1;
    var act = [{ name: wC.name, rarity: charRarity(wC) }, { name: lC.name, rarity: charRarity(lC) }];
    pushStory(save, 'rel', '🔥 [원한 결투 사고] ' + extraLine + ' — ' + wC.name + ' vs ' + lC.name + ' (' + rel.kind + ')', act, { t: opt.t, now: now });
    relAdd(save, aId, bId, '원수', 6, { silent: true, t: opt.t, now: now }); /* [v90 원본] 원한 결투 후 원수 +6 */
    logLine(save, '[원한 결투 사고]', extraLine);
    logLine(save, '[원한 결투]', wC.name + ' 승리 — ' + rel.kind + ' (폭주 ' + (berserk ? '발동' : '미발동') + ')');
    return { ok: true, relation: rel.kind, berserkProb: prob, berserk: !!berserk, fatal: !!fatal, winnerId: wId, loserId: lId, finalHpPct: hpPct, accident: accident, extraLine: extraLine };
  }
  function reviveFallen(save, id, opt) { /* 부활 주문서/성녀 부활 대응 */
    var m = stateOf(save, opt && opt.now, opt);
    var mem = ensureMember(save, id);
    if (!mem.fallenUntil && !mem.fallenExpired) return { ok: false, reason: 'not_fallen' };
    mem.fallenUntil = 0; mem.fallenAt = 0; mem.fallenExpired = false; mem.autoRest = true; /* 부활 직후 휴식 */
    if (Array.isArray(save.party) && typeof mem.partyIndexBefore === 'number' && save.party.length <= 5 && save.party.map(String).indexOf(String(id)) < 0) {
      save.party.splice(Math.min(mem.partyIndexBefore, save.party.length), 0, String(id));
    }
    delete mem.partyIndexBefore;
    pushStory(save, 'exped', '✨ 부활 — ' + charName(save, id) + '이(가) 다시 일어섰습니다', [{ name: charName(save, id), rarity: charRarity(charById(save, id)) }], { t: opt && opt.t });
    return { ok: true };
  }
  function recordNormalDuel(save, winnerId, loserId, opt) { /* [v90 원본 v11OnContestFinalize 일반 결투] 라이벌 +4 · 앙숙 +1 · 경계대상 +1 */
    opt = opt || {};
    var W = actorOf(save, winnerId), L = actorOf(save, loserId);
    if (!W || !L) return { ok: false };
    relAdd(save, winnerId, loserId, '라이벌', 4, { silent: true, t: opt.t });
    relAdd(save, winnerId, loserId, '앙숙', 1, { silent: true, t: opt.t });
    relAdd(save, winnerId, loserId, '경계대상', 1, { silent: true, t: opt.t });
    var kindTxt = opt.kindText || '⚔ 결투';
    var note = opt.safeStop ? ' · 🛑 30% 안전 중단 판정' : '';
    pushStory(save, 'rel', kindTxt + ' — ' + W.name + ' 승리 vs ' + L.name + note, [{ name: W.name, rarity: W.rarity }, { name: L.name, rarity: L.rarity }], { t: opt.t });
    return { ok: true };
  }

  /* ── 쟁탈 어필 자동 위임 (리더 판단) [v90 원본 v11AppealPolicy / v11LeaderDecideAppeal] ── */
  function itemRank(item) { /* [v90 원본] 숨김 히든 5 · RARITIES rank */
    if (!item) return 0;
    if (item.hidden || item.rarity === 'hidden') return 5;
    return RARITY_RANK[item.rarity] != null ? RARITY_RANK[item.rarity] : 0;
  }
  function appealPolicy(item, entry, ctx) { /* [v90 원본 v11AppealPolicy] */
    ctx = ctx || {};
    if (!item) return { mode: 'wait', rank: 0, reason: 'no_item' };
    var rank = itemRank(item);
    var candsN = (entry && entry.cands) ? entry.cands.length : 0;
    if (candsN < 2) return { mode: 'legacy', rank: rank, reason: '단일 후보 — 기존 9초 유지' };
    if (rank <= 1) return { mode: 'delegate', rank: rank, rule: 'always', reason: '일반·매직 — 항상 리더가 자동 판정' };
    if (rank === 2) {
      if (ctx.backer) return { mode: 'delegate', rank: rank, rule: 'backer', reason: '희귀 — 마스터 적극 지지 ON' };
      var loy = (typeof ctx.loyalty === 'number') ? ctx.loyalty : 0;
      if (loy >= 80) return { mode: 'delegate', rank: rank, rule: 'loyalty', reason: '희귀 — 리더 신임도 ' + loy + ' (≥80)' };
      return { mode: 'wait', rank: rank, reason: '희귀 — 마스터 판단 대기 (지지 OFF · 신임도 ' + loy + ')' };
    }
    return { mode: 'wait', rank: rank, reason: '영웅·전설·히든 — 무조건 마스터 판단 대기 (자동 처리 금지)' };
  }
  function leaderPersGroup(pers) { /* [v90 원본 v11LeaderPersGroup] */
    var p = pers || '';
    if (['hotblooded', 'brave', 'competitive', 'passion', 'wild', 'vengeful', 'honor', 'stubborn'].indexOf(p) >= 0) return 'duel';
    if (['selfish', 'greedy', 'mercenary', 'collector', 'spendthrift', 'traitor', 'sly', 'liar'].indexOf(p) >= 0) return 'self';
    if (['studious', 'principled', 'perfectionist', 'ascetic', 'cold', 'cautious', 'practical', 'frugal', 'silent'].indexOf(p) >= 0) return 'fair';
    return 'rps';
  }
  function recordAppealDecision(save, itemName, winnerId, reason, extra, opt) { /* [v90 원본 v11AppealRecordDecision] */
    opt = opt || {};
    var leaderId = opt.leaderId || 'karina';
    var lname = charName(save, leaderId) || '리더';
    var txt = winnerId
      ? ('👑 리더 판단 (' + lname + ') — [' + itemName + '] → ' + charName(save, winnerId) + ' · ' + reason + (extra ? ' · ' + extra : ''))
      : ('👑 리더 판단 (' + lname + ') — [' + itemName + '] · ' + reason + (extra ? ' · ' + extra : ''));
    logLine(save, '[리더 판단]', txt, 'loot');
    var W = winnerId ? actorOf(save, winnerId) : null;
    pushStory(save, 'item', txt, W ? [{ name: W.name, rarity: W.rarity }] : null, { t: opt.t });
    return txt;
  }
  function decideAppeal(save, entry, ctx) { /* [v90 원본 v11LeaderDecideAppeal] */
    ctx = ctx || {};
    if (!entry || !entry.item) return { ok: false };
    var g = entry.item;
    var leaderId = String(ctx.leaderId || 'karina');
    var leaderC = charById(save, leaderId) || {};
    var lname = leaderC.name || '리더';
    var cands = (entry.cands || []).map(function (c) { return { who: String(c.who), delta: Number(c.delta) || 0 }; });
    var leaderCand = cands.filter(function (c) { return c.who === leaderId; })[0] || null;
    var compCand = cands.filter(function (c) { return c.who !== leaderId; })[0] || null;
    var pol = ctx.policy || appealPolicy(g, entry, { backer: ctx.backer, loyalty: ctx.loyalty != null ? ctx.loyalty : leaderLoyalty(save, { leaderId: leaderId }) });
    if (!leaderCand || !compCand) {
      var only = leaderCand || compCand; if (!only) return { ok: false };
      var grp0 = leaderPersGroup(charPers(leaderC));
      var lab0 = { duel: '호전형', self: '이기심·탐욕형', fair: '공정형·학구파', rps: '우호형' }[grp0];
      recordAppealDecision(save, g.name, only.who, pol.reason + ' (' + lab0 + ' 리더)', '', { leaderId: leaderId });
      return { ok: true, decision: 'equip', who: only.who, reason: pol.reason };
    }
    var rel = relDominant(save, leaderId, compCand.who);
    var group = leaderPersGroup(charPers(leaderC));
    var lab = { duel: '호전형', self: '이기심·탐욕형', fair: '공정형·학구파', rps: '우호형' }[group];
    var decision = group, reason = lab + ' 리더 판단 — ' + pol.reason;
    if (rel && REL_HOSTILE[rel.kind]) { decision = 'duel'; reason = '관계망 ‘' + rel.kind + '’ — 리더가 결투를 지시'; }
    if (decision === 'duel' || decision === 'rps') {
      /* 결투/가위바위보 진행은 3D 결투 엔진이 담당 — 모듈은 판정 지시 + 기록 메타를 반환 */
      recordAppealDecision(save, g.name, null, reason, decision === 'duel' ? '⚔ 결투로 판정 시작' : '✊ 가위바위보로 판정 시작', { leaderId: leaderId });
      return { ok: true, decision: decision, started: true, aId: leaderId, bId: compCand.who, reason: reason, itemName: g.name };
    }
    if (decision === 'self' && leaderCand) {
      recordAppealDecision(save, g.name, leaderId, reason + ' — 본인 수령', '리더가 직접 챙겼습니다', { leaderId: leaderId });
      return { ok: true, decision: 'self', who: leaderId, reason: reason };
    }
    if (decision === 'self' && !leaderCand && compCand) {
      recordAppealDecision(save, g.name, compCand.who, reason + ' — 주사위/대리 수령', '', { leaderId: leaderId });
      return { ok: true, decision: 'self', who: compCand.who, reason: reason };
    }
    var sorted = cands.slice().sort(function (a, b) {
      var da = Math.max(0, a.delta || 0), db = Math.max(0, b.delta || 0);
      if (db !== da) return db - da;
      return charPower(save, charById(save, b.who)) - charPower(save, charById(save, a.who));
    });
    var pickC = sorted[0];
    recordAppealDecision(save, g.name, pickC.who, (reason || '공정형·학구파 리더 판단') + ' — 더 잘 맞는 ' + charName(save, pickC.who) + '에게 양보', '', { leaderId: leaderId });
    return { ok: true, decision: 'fair', who: pickC.who, reason: reason };
  }
  function recordAppealContestResult(save, meta, winnerId, opt) { /* 자동 위임된 결투/가위바위보 종료 시 기록 */
    opt = opt || {};
    if (!meta) return null;
    var lname = meta.leaderName || charName(save, meta.leaderId) || '리더';
    var txt2 = '👑 리더 판단 (' + lname + ') — ' + meta.reason + ' → ' + (meta.decision === 'duel' ? '⚔ 결투' : '✊ 가위바위보') + ' ' + charName(save, winnerId) + ' 승리, [' + meta.itemName + '] 획득';
    logLine(save, '[리더 판단]', txt2, 'loot');
    var W = actorOf(save, winnerId);
    pushStory(save, 'item', txt2, W ? [{ name: W.name, rarity: W.rarity }] : null, { t: opt.t });
    return txt2;
  }
  function appealRegister(save, entry, ctx) { /* [v90 원본 v11ScheduleAppealTimer] 45초 타이머 대신 deadlineAt 저장 */
    ctx = ctx || {};
    var now = nowOf(ctx), m = stateOf(save, now, ctx);
    var pol = appealPolicy(entry && entry.item, entry, { backer: ctx.backer, loyalty: ctx.loyalty != null ? ctx.loyalty : leaderLoyalty(save, { leaderId: ctx.leaderId }) });
    entry.policy = pol;
    entry.leaderId = String(ctx.leaderId || 'karina');
    entry.waitingMaster = false;
    if (pol.mode === 'delegate') entry.deadlineAt = now + APPEAL_DELEGATE_MS;
    else if (pol.mode === 'legacy') entry.deadlineAt = now + APPEAL_LEGACY_MS;
    else { entry.deadlineAt = 0; entry.waitingMaster = true; }
    m.appeal.cur = { entry: entry, policy: pol, at: now, deadlineAt: entry.deadlineAt };
    return pol;
  }
  function appealTick(save, now, opt) { /* 등록된 어필의 45초(또는 9초) 경과 처리 */
    opt = opt || {};
    now = (typeof now === 'number') ? now : nowOf(opt);
    var m = stateOf(save, now, opt);
    var cur = m.appeal.cur; if (!cur || !cur.entry) return { ok: true, action: 'none' };
    if (!cur.deadlineAt || now < cur.deadlineAt) return { ok: true, action: 'wait', remainMs: Math.max(0, (cur.deadlineAt || 0) - now) };
    var entry = cur.entry, pol = cur.policy || appealPolicy(entry.item, entry, {});
    if (pol.mode === 'legacy') { m.appeal.cur = null; return { ok: true, action: 'legacy_timeout' }; }
    if (pol.mode === 'delegate') {
      var r = decideAppeal(save, entry, { leaderId: cur.entry.leaderId || 'karina', policy: pol, loyalty: opt.loyalty, backer: opt.backer, t: opt.t });
      m.metrics.appealsDelegated = (m.metrics.appealsDelegated || 0) + 1;
      m.appeal.cur = null;
      var autoMeta = (r && r.started) ? { reason: r.reason, leaderName: charName(save, cur.entry.leaderId || 'karina'), itemName: entry.item.name, decision: r.decision, leaderId: cur.entry.leaderId || 'karina', aId: r.aId, bId: r.bId, at: now } : null;
      if (entry) entry.autoMeta = autoMeta;
      return { ok: true, action: 'delegate', result: r, autoMeta: autoMeta };
    }
    entry.waitingMaster = true;
    return { ok: true, action: 'wait_master' };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     15. 마스터 자연어 대화 지시 스키마 (jiu_orders_v1) — v5.3 인터페이스
         · v90 parts/*.html 에는 구현이 없고 BIBLE.md 14행 사양에만 존재
         · 여기서는 저장 스키마 + 지시 등록/조회 + 간단 파서(제안)만 깔끔히 제공한다.
         · 지시 내용 → 실제 AI 행동 규칙(protectTarget · focus · rest/train · reconcile)
     ───────────────────────────────────────────────────────────────────────── */
  var ORDER_FOCUS = ['levelup', 'aden', 'safe', 'boss'];
  function issueOrder(save, order, opt) { /* { actorId|targetName, targetIds, text, focus, protectTarget, rest, train, reconcile } */
    opt = opt || {};
    var now = nowOf(opt), m = stateOf(save, now, opt);
    order = order || {};
    var item = {
      id: 'ord' + (m.seq.order++), at: now, raw: String(order.raw || order.text || '').slice(0, 300),
      actorId: order.actorId != null ? String(order.actorId) : '', targetIds: (order.targetIds || order.protectTarget || []).map(String),
      focus: ORDER_FOCUS.indexOf(order.focus) >= 0 ? order.focus : '',
      protectTarget: (order.protectTarget || []).map(String),
      rest: !!order.rest, train: !!order.train, reconcile: !!order.reconcile,
      active: order.active !== false, reply: String(order.reply || ''), status: 'issued', issuedAt: now, doneAt: 0
    };
    m.orders.items.push(item);
    if (m.orders.items.length > 50) m.orders.items = m.orders.items.slice(-50);
    if (item.raw) pushStory(save, 'talk', '🗣 마스터 지시 — ' + item.raw + (item.actorId && charName(save, item.actorId) ? ' (' + charName(save, item.actorId) + ')' : ''), item.actorId ? [{ name: charName(save, item.actorId), rarity: charRarity(charById(save, item.actorId)) }] : null, { t: opt.t, now: now });
    return item;
  }
  function getActiveOrders(save, actorId) {
    var m = stateOf(save); var id = actorId != null ? String(actorId) : null;
    return m.orders.items.filter(function (o) { return o && o.active !== false && o.status !== 'done' && (!id || o.actorId === id || o.protectTarget.indexOf(id) >= 0); });
  }
  function fulfillOrder(save, orderId, opt) {
    var m = stateOf(save, opt && opt.now, opt);
    for (var i = 0; i < m.orders.items.length; i++) if (m.orders.items[i].id === orderId) { m.orders.items[i].status = 'done'; m.orders.items[i].active = false; m.orders.items[i].doneAt = nowOf(opt); return { ok: true, order: m.orders.items[i] }; }
    return { ok: false };
  }
  function cancelOrder(save, orderId) {
    var m = stateOf(save);
    for (var i = 0; i < m.orders.items.length; i++) if (m.orders.items[i].id === orderId) { m.orders.items[i].active = false; m.orders.items[i].status = 'cancelled'; return { ok: true }; }
    return { ok: false };
  }
  function parseOrderText(text, chars) { /* [제안값 — v90 미구현] 간단 규칙 파서 (BIBLE 14행 예시: "여신아 로웬 안 죽게 잘 챙겨서 렙업 좀 많이 시켜줘") */
    var raw = String(text || '');
    var out = { raw: raw, actorId: '', targetIds: [], protectTarget: [], focus: '', rest: false, train: false, reconcile: false };
    var list = Array.isArray(chars) ? chars : [];
    var found = [];
    list.forEach(function (c) {
      if (!c || !c.name) return;
      var idx = raw.indexOf(c.name);
      if (idx >= 0) found.push({ c: c, idx: idx, name: c.name });
    });
    found.sort(function (a, b) { return a.idx - b.idx; });
    /* 호격 "이름아 / 이름야" → 지시 받는 아바타 */
    for (var i = 0; i < found.length; i++) {
      var f = found[i]; var after = raw.charAt(f.idx + f.name.length);
      if (after === '아' || after === '야') { out.actorId = String(f.c.id); break; }
    }
    if (!out.actorId && found.length) out.actorId = String(found[0].c.id);
    found.forEach(function (f) { if (String(f.c.id) !== out.actorId) out.targetIds.push(String(f.c.id)); });
    if (/렙업|레벨\s*업|레벨을|렙을/.test(raw)) out.focus = 'levelup';
    else if (/아덴|루멘|돈|벌이/.test(raw)) out.focus = 'aden';
    else if (/보스|우두머리/.test(raw)) out.focus = 'boss';
    else if (/안\s*전|조심|살려|안\s*죽게|죽지/.test(raw)) out.focus = 'safe';
    if (/쉬어|휴식|쉬게/.test(raw)) out.rest = true;
    if (/수련|훈련/.test(raw)) out.train = true;
    if (/화해|사이\s*좋게|풀어/.test(raw)) out.reconcile = true;
    if (/안\s*죽게|지켜|챙겨|보호|데려와/.test(raw) && out.targetIds.length) out.protectTarget = out.targetIds.slice();
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     16. 직렬화 · 검증 · 스냅샷
     ───────────────────────────────────────────────────────────────────────── */
  function serialize(save) { var m = stateOf(save); return JSON.stringify(m); }
  function deserialize(json, save) {
    var m = null; try { m = JSON.parse(json); } catch (e) { m = null; }
    m = normalizeState(m, nowOf());
    if (save) save[SUBKEY] = m;
    return m;
  }
  function snapshot(save, now) { /* 진단용 요약 */
    now = (typeof now === 'number') ? now : nowOf();
    var m = stateOf(save, now);
    var teams = m.expeds.teams.map(function (t) { return t ? { id: t.id, no: t.no, ids: t.slots.slice(), names: t.names.slice(), zone: t.zone, label: t.label, durMin: t.durMin, startAt: t.startAt, until: t.until, leaderId: t.leaderId, accProb: t.accProb, goal: t.goal, channel: t.channel || EXPEDITION_CHANNEL } : null; });
    var members = {};
    charList(save).forEach(function (c) {
      var id = String(c.id);
      var mem = ensureMember(save, id, now);
      members[id] = { name: c.name, lv: c.lv || 1, stamina: getStamina(save, id), staminaMax: staminaMaxFor(save, id), injuredUntil: mem.injuredUntil || 0, fallenUntil: mem.fallenUntil || 0, autoRest: !!mem.autoRest, inExpedition: isInExpedition(save, id), channel: mem.channel, restUntil: m.expeds.restUntil[id] || 0, ambition: mem.ambition, loyalty: loyaltyOf(save, id) };
    });
    return {
      version: VERSION, schema: m.schema, now: now,
      teams: teams, pending: m.expeds.pending ? { at: m.expeds.pending.at, expireAt: m.expeds.pending.expireAt, count: (m.expeds.pending.teams || []).length } : null,
      results: m.expeds.results.length, nextReqAt: m.expeds.nextReqAt,
      members: members, expeditionIds: expeditionMemberIds(save), mainChannelIds: mainChannelIds(save), mainChannelPartyIds: mainChannelPartyIds(save),
      relations: Object.keys(m.relations.pairs).length, story: m.story.items.length, storySeq: m.story.seq,
      inn: { tier: m.inn.tier, leaderBacker: !!m.inn.leaderBacker, trainCount: m.inn.trainCount || 0, lastTrainAt: m.inn.lastTrainAt || 0 },
      metrics: clone(m.metrics), settings: clone(m.settings), orders: m.orders.items.length
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     17. 공개 API
     ───────────────────────────────────────────────────────────────────────── */
  return {
    VERSION: VERSION, SCHEMA: SCHEMA, SUBKEY: SUBKEY, MAIN_CHANNEL: MAIN_CHANNEL, EXPEDITION_CHANNEL: EXPEDITION_CHANNEL,
    /* 데이터(읽기 전용 · v90 원본) */
    REL_KINDS: REL_KINDS, REL_POSITIVE: REL_POSITIVE, REL_HOSTILE: REL_HOSTILE, REL_META: REL_META, REL_FORM_AT: REL_FORM_AT,
    STORY_CATS: STORY_CATS, STORY_MAX: STORY_MAX, STORY_TEXT_MAX: STORY_TEXT_MAX, STORY_ACTORS_MAX: STORY_ACTORS_MAX, STORY_DISPLAY_MAX: STORY_DISPLAY_MAX,
    EXPED_MAX_TEAMS: EXPED_MAX_TEAMS, EXPED_TEAM_SIZE: EXPED_TEAM_SIZE, EXPED_TEAM_MAX: EXPED_TEAM_MAX, EXPED_REST_MS: EXPED_REST_MS,
    EXPED_REQUEST_MIN_MS: EXPED_REQUEST_MIN_MS, EXPED_REQUEST_MAX_MS: EXPED_REQUEST_MAX_MS, EXPED_PENDING_TTL_MS: EXPED_PENDING_TTL_MS,
    EXPED_DUR_FLOOR_MIN: EXPED_DUR_FLOOR_MIN, EXPED_DUR_CEIL_MIN: EXPED_DUR_CEIL_MIN, EXPED_DUR_CHOICES: EXPED_DUR_CHOICES,
    EXPED_ACC_BASE: EXPED_ACC_BASE, EXPED_GREAT: EXPED_GREAT, EXPED_INJURY_MS: EXPED_INJURY_MS, FALLEN_MS: FALLEN_MS, V11_FALLEN_MS: V11_FALLEN_MS, V11_INJURY_MS: V11_INJURY_MS,
    EXPED_DUR_FACTOR_MIN: EXPED_DUR_FACTOR_MIN, EXPED_DUR_FACTOR_MAX: EXPED_DUR_FACTOR_MAX, EXPED_DUR_PERS_BIAS: EXPED_DUR_PERS_BIAS,
    EXPED_SOLO_PERS: EXPED_SOLO_PERS, EXPED_SOCIAL_PERS: EXPED_SOCIAL_PERS, EXPED_BOLD_PERS: EXPED_BOLD_PERS, EXPED_TIMID_PERS: EXPED_TIMID_PERS,
    MOB_EXP_MUL: MOB_EXP_MUL, EXPED_EXP_MULT_BY_ZONE: EXPED_EXP_MULT_BY_ZONE, V90_HUNT_ORDER: V90_HUNT_ORDER, V90_ZP: V90_ZP, V90_TIER: V90_TIER, ZONES: ZONES,
    RARITY_RANK: RARITY_RANK, RARITY_NAME: RARITY_NAME, GEAR_SLOT_NAMES: GEAR_SLOT_NAMES, GEAR_SLOT_KEYS: GEAR_SLOT_KEYS,
    EXPED_GOALS: EXPED_GOALS, V11_TIERS: V11_TIERS, V11_ROOMS: V11_ROOMS, INN_TRAIN_TICK_MS: INN_TRAIN_TICK_MS, INN_TRAIN_SHOW_MS: INN_TRAIN_SHOW_MS,
    APPEAL_DELEGATE_MS: APPEAL_DELEGATE_MS, APPEAL_LEGACY_MS: APPEAL_LEGACY_MS,
    DUEL_SAFE_STOP_PCT: DUEL_SAFE_STOP_PCT, DUEL_INJURY_LINE_PCT: DUEL_INJURY_LINE_PCT, DUEL_BERSERK_BASE_PCT: DUEL_BERSERK_BASE_PCT, DUEL_BERSERK_MIN_PCT: DUEL_BERSERK_MIN_PCT, DUEL_BERSERK_MAX_PCT: DUEL_BERSERK_MAX_PCT,
    PERS_ORDER: PERS_ORDER, CHEM_INFO: CHEM_INFO, STAMINA: STAMINA, EXP_NEED_TABLE: EXP_NEED_TABLE,
    /* 설정 */
    configure: configure, resetConfig: resetConfig,
    /* 상태 */
    defaultState: defaultState, init: init, stateOf: stateOf, serialize: serialize, deserialize: deserialize, snapshot: snapshot, repairChannels: repairChannels,
    ensureMember: ensureMember, memberOf: memberOf, actorOf: actorOf, charById: charById, charPower: charPower, ambitionOf: ambitionOf,
    loyaltyOf: loyaltyOf, loyaltyAdd: loyaltyAdd, leaderLoyalty: leaderLoyalty,
    /* 채널 분리 (#50334) */
    isInExpedition: isInExpedition, expeditionMemberIds: expeditionMemberIds, mainChannelIds: mainChannelIds, mainChannelPartyIds: mainChannelPartyIds,
    shouldRenderOnField: shouldRenderOnField, isEncounterTarget: isEncounterTarget, isFieldEligible: isFieldEligible,
    isInjured: isInjured, isFallen: isFallen, reviveFallen: reviveFallen,
    /* 스태미나 [제안값] */
    staminaMaxFor: staminaMaxFor, getStamina: getStamina, setStamina: setStamina, spendStamina: spendStamina, recoverStamina: recoverStamina,
    isResting: isResting, staminaRecoveryPerHour: staminaRecoveryPerHour, tickStamina: tickStamina,
    /* 관계망 16종 */
    pairKey: pairKey, relRecompute: relRecompute, relAdd: relAdd, relSeed: relSeed, relDominant: relDominant, relForActor: relForActor,
    relationsAll: relationsAll, relExpedPhrase: relExpedPhrase, teamRelInfo: teamRelInfo,
    chemKey: chemKey, chemInfo: chemInfo, chemSynergy: chemSynergy, persBehaviorProfile: persBehaviorProfile, persNemesisPair: persNemesisPair,
    /* 스토리 */
    pushStory: pushStory, getStory: getStory, clearStory: clearStory, storyIsTalkExpSpam: storyIsTalkExpSpam,
    /* 원정 계획 */
    zoneDef: zoneDef, zoneRecLabel: zoneRecLabel, zoneStages: zoneStages, accidentProbFor: accidentProbFor, expectedPower: expectedPower,
    durWhyFor: durWhyFor, rewardMulFor: rewardMulFor, expedDurText: expedDurText, durLine: durLine, expedLeaderLabel: expedLeaderLabel,
    soloChance: soloChance, threeChance: threeChance, zoneBoldness: zoneBoldness, persProfile: function (pers, pr) { return expedPersProfile(pers, pr); },
    pickLeaderId: pickLeaderId, teamPlan: teamPlan, pickZoneStage: pickZoneStage, stageForZone: stageForZone,
    goalDef: goalDef, goalPlanAdjust: goalPlanAdjust, goalLine: goalLine, applyGoalResult: applyGoalResult, rivalCandidates: rivalCandidates,
    pickGoal: pickGoal, pickPartners: pickPartners, proposalQuote: proposalQuote, planProposals: planProposals,
    requestProposals: requestProposals, approvePending: approvePending, declinePending: declinePending,
    /* 원정 실행 */
    expedActiveTeams: expedActiveTeams, nextTeamNo: nextTeamNo, startExpedition: startExpedition,
    finishTeam: finishTeam, forceFinish: forceFinish, tick: tick, claimResult: claimResult, applyRareDecision: applyRareDecision,
    emergencyRecall: emergencyRecall, recallRatio: recallRatio, outcomeFromRoll: outcomeFromRoll, rollGearRarity: rollGearRarity, unauthPct: unauthPct,
    grantExp: grantExp, addLumen: addLumen, addTickets: addTickets, addPotions: addPotions,
    /* 여관 · 훈련장 */
    innTierDef: innTierDef, tierPrice: tierPrice, roomUnlocked: roomUnlocked, trainMul: trainMul, trainerPct: trainerPct,
    innRoster: innRoster, innStepRelations: innStepRelations, trainTick: trainTick, setBacker: setBacker, innBuy: innBuy,
    /* 결투 · 어필 */
    berserkUpCheck: berserkUpCheck, berserkProb: berserkProb, hostilePairsInRoster: hostilePairsInRoster,
    resolveHostileDuel: resolveHostileDuel, recordNormalDuel: recordNormalDuel,
    itemRank: itemRank, appealPolicy: appealPolicy, leaderPersGroup: leaderPersGroup, decideAppeal: decideAppeal,
    recordAppealDecision: recordAppealDecision, recordAppealContestResult: recordAppealContestResult, appealRegister: appealRegister, appealTick: appealTick,
    /* 마스터 자연어 지시 (v5.3 인터페이스) */
    ORDER_FOCUS: ORDER_FOCUS, issueOrder: issueOrder, getActiveOrders: getActiveOrders, fulfillOrder: fulfillOrder, cancelOrder: cancelOrder, parseOrderText: parseOrderText
  };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = Jiu3dPickMeUp;
