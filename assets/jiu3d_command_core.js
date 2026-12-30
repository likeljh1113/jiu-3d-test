/* ═══════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D (jiu3d_v5_save) — v90 «지휘» 코어 모듈
   jiu3d_command_core.js  ·  VERSION 1.0.0-v90  ·  의존성 0 (브라우저 / quickjs)

   구 2D 《지우 온라인》(v90 · work/aden-idle-rpg/parts) 의 «지휘» 시스템을
   그대로 추출한 **순수 로직 모듈**이다.

     · AUTO 3단 순환 (ON · 리더 점사 → ON · 각자 사냥 → OFF) + 지휘 targetAssist 1:1 동기화
     · 파티 사냥 범위 narrow(320px) / wide(560px·기본) + 3D 월드 단위 보정(3.7 / 6.5 wu)
     · 사냥터 레벨 기준 leader(기본) / avg(파티원 평균) / min(최저 레벨 동료 · 'lowest' 별칭)
       + 기준 Lv · 추천 사냥터 계산 (v90 recommendHuntZone 그대로)
     · 파티 경험치 분배 4단 (contrib 기여도 비례 · even 50:50 · leader70 · comp70)
     · 슬롯 1·2·3번 개별 자동 재사냥 + 복귀 사냥터 지정 (v90 jiu_pol_v1.m._rehunt_v1)
     · 동료 사망 시 행동 2가지 (return 마을 귀환 / solo 혼자 사냥) + 2번 슬롯 대기석 자동 재출격
     · 물약 사용 기준 HP% / MP% · 귀환 조건 (returnHpPct · returnTrigger · compRetreat · invReturnFree)
     · 성향 반응 한 줄 대사 훅 (v90 directiveReaction + RICH_TALK_PERS_GROUP 10톤)
     · 저장/불러오기 — 별도 키 `jiu3d_v5_command` (기본값 안전 복구 · 손상 JSON 폴백)

   ■ 저장 방식
     · 호스트가 `configure({ storage: <Storage형 객체> })` 로 브라우저 저장소를 주입한다.
       (모듈 소스에 브라우저 전역 문자열 0 — quickjs 정적 검사 통과. 주입 없으면 메모리 저장.)
     · 키 = STORAGE_KEY = 'jiu3d_v5_command' · `jiu3d_v5_save` 와 완전히 분리(수정 0).
     · 초기화:  Jiu3dCommand.configure({ storage: 저장소 }); Jiu3dCommand.load();
     · 변경 시 자동 저장(autoSave:true) · load() 는 모든 키를 sanitize → 잘못된 값은 기본값으로 복구.

   ■ 표기 규칙
     · `[v90 원본]` : parts/*.html 에서 그대로 옮긴 상수·공식·문구
     · `[3D 원본]`  : jiu-3d-test-ghpages/index.html (v5.4.x) 의 기존 값
     · `[3D 보강]`  : v90 에 없어 3D 이식을 위해 추가한 값·문구
     · `[제안값]`   : 3D 월드 단위 환산처럼 이식용으로 제안하는 수치
   ═══════════════════════════════════════════════════════════════════════════ */
var Jiu3dCommand = (function () {
  'use strict';

  var VERSION = '1.0.0-v90';
  var SCHEMA = 'jiu3d_v5_command';
  var STORAGE_KEY = 'jiu3d_v5_command';   /* 별도 키 — jiu3d_v5_save / jiu_pol_v1 과 무관 */

  /* ─────────────────────────────────────────────────────────────────────────
     0. 설정 (호스트가 configure 로 주입 · 전부 선택)
     ───────────────────────────────────────────────────────────────────────── */
  var CONFIG = {
    now: null,        /* function(){ return ms } (없으면 Date.now) */
    storage: null,    /* { getItem(k), setItem(k,v), removeItem(k) } (없으면 메모리) */
    zones: null,      /* 활성 지역 목록 (없으면 ZONES_3D) */
    hooks: {},        /* toast / say / log / deployBench / recommendHuntZone / setRisk / onDirective / onAutoMode */
    autoSave: true
  };
  var MEM_STORE = {};
  var S = null;       /* 현재 지휘 상태 */

  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = cfg.now;
    if (cfg.storage !== undefined) CONFIG.storage = cfg.storage;
    if (cfg.zones !== undefined) CONFIG.zones = cfg.zones;
    if (cfg.autoSave !== undefined) CONFIG.autoSave = !!cfg.autoSave;
    if (cfg.hooks) { Object.keys(cfg.hooks).forEach(function (k) { CONFIG.hooks[k] = cfg.hooks[k]; }); }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.storage = null; CONFIG.zones = null; CONFIG.hooks = {}; CONFIG.autoSave = true;
    MEM_STORE = {}; S = null;
  }
  function nowOf(opt) { return (opt && typeof opt.now === 'number') ? opt.now : (CONFIG.now ? CONFIG.now() : Date.now()); }
  function hook(name) { var h = CONFIG.hooks && CONFIG.hooks[name]; return (typeof h === 'function') ? h : null; }
  function clone(o) { return o == null ? o : JSON.parse(JSON.stringify(o)); }
  function round3(n) { return Math.round(n * 1000) / 1000; }

  function storageGet(k) {
    if (CONFIG.storage && typeof CONFIG.storage.getItem === 'function') { try { return CONFIG.storage.getItem(k); } catch (e) { return null; } }
    return Object.prototype.hasOwnProperty.call(MEM_STORE, k) ? MEM_STORE[k] : null;
  }
  function storageSet(k, v) {
    if (CONFIG.storage && typeof CONFIG.storage.setItem === 'function') { try { CONFIG.storage.setItem(k, v); return true; } catch (e) { return false; } }
    MEM_STORE[k] = v; return true;
  }
  function storageRemove(k) {
    if (CONFIG.storage && typeof CONFIG.storage.removeItem === 'function') { try { CONFIG.storage.removeItem(k); return true; } catch (e) { return false; } }
    delete MEM_STORE[k]; return true;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     1. [v90 원본] 지휘 상수 — 키·옵션·기본값 그대로
     ───────────────────────────────────────────────────────────────────────── */

  /* v90 parts/03_data.html POL2_DEFAULTS (지휘 범위 키만) + 3D potCfg.mp (potionMpPct)
     · autoHunt        v90 POL2_DEFAULTS.autoHunt = true
     · targetAssist    v90 POL2_DEFAULTS.targetAssist = 'leader'  (leader 리더 점사 / free 각자 판단)
     · partyFormation  v90 v49 POL2_DEFAULTS.partyFormation = 'wide' (narrow 320px / wide 560px. 레거시 together·split→wide)
     · partyExpSplit   v90 v58 POL2_DEFAULTS.partyExpSplit = 'contrib'
     · zoneLvBasis     v90 v20 POL2_DEFAULTS.zoneLvBasis = 'leader' (leader / avg / min — 'lowest' 는 'min' 별칭)
     · zoneLvMargin    v90 POL2_DEFAULTS.zoneLvMargin = 'auto'
     · zoneStageMax    v90 POL2_DEFAULTS.zoneStageMax = 2
     · potionHpPct     v90 POL2_DEFAULTS.potionHpPct = 55 (0=OFF / 30 / 40 / 50 / 55 / 70 — applyDirective 허용표)
     · potionMpPct     [3D 원본] jiu3d_v5_save.potCfg.mp = 50 (clamp 10..90) — v90 엔 MP 물약 % 지시 없음
     · returnHpPct     v90 POLICY_DEFAULTS.returnHpPct = 20 (0 / 20 / 30 / 40)
     · returnTrigger   v90 POL2_DEFAULTS.returnTrigger = 'potion0' (potion0 / hp30 / pot2)
     · retreatEngaged  v90 POL2_DEFAULTS.retreatEngaged = 0 (0 / 2 / 3 / 4)
     · compRetreat     v90 POLICY_DEFAULTS.compRetreat = true (동료 HP 25% 이하 긴급 귀환)
     · potionRestock   v90 POLICY_DEFAULTS.potionRestock = true (물약 떨어지면 복귀·구매)
     · potionBuyCap    v90 POL2_DEFAULTS.potionBuyCap = 50 (10 / 30 / 50 / 100 / 999)
     · invReturnFree   v90 POL2_DEFAULTS.invReturnFree = 0 (0 / 3 / 5 / 10)
     · zoneMinPotions  v90 POL2_DEFAULTS.zoneMinPotions = 'auto' ('auto' / 0 / 3 / 5 / 8 / 12) */
  var POL2_DEFAULTS = {
    autoHunt: true,
    targetAssist: 'leader',
    partyFormation: 'wide',
    partyExpSplit: 'contrib',
    zoneLvBasis: 'leader',
    zoneLvMargin: 'auto',
    zoneStageMax: 2,
    potionHpPct: 55,
    potionMpPct: 50,
    returnHpPct: 20,
    returnTrigger: 'potion0',
    retreatEngaged: 0,
    compRetreat: true,
    potionRestock: true,
    potionBuyCap: 50,
    invReturnFree: 0,
    zoneMinPotions: 'auto'
  };

  /* [v90 원본] parts/03_data.html 라벨 상수 (v90 원문 그대로 — 이모지 포함) */
  var POL2_TARGET_ASSIST_LABELS = { leader: '리더 대상', free: '각자 판단' };
  var POL2_PARTY_FORMATION_LABELS = { narrow: '📍 좁은 범위 (≈320px)', wide: '🌐 넓은 범위 (≈560px)', together: '🌐 넓은 범위 (≈560px)', split: '🌐 넓은 범위 (≈560px)' };
  var POL2_EXP_SPLIT_LABELS = { contrib: '공격량 비례 (기본)', even: '균등 50 : 50', leader70: '리더 70% · 파티 30%', comp70: '리더 30% · 파티 70%' };
  var POL2_ZONE_BASIS_LABELS = { leader: '리더 기준', avg: '파티원 평균 기준', min: '최저 레벨 동료 기준' };
  var POL2_POTION_CAP_LABELS = { 10: '10개', 30: '30개', 50: '50개', 100: '100개', 999: '최대' };
  var POL2_SAINT_COND_LABELS = { death: '동료 사망 즉시', crisis: '파티 위기 시', manual: '수동' };
  var RISK_MODE_KEYS = ['safe', 'balanced', 'bold', 'allin'];
  var RISK_MODE_LABELS_V90 = { safe: '🛡️ 안전 추구', balanced: '⚖️ 적당한 모험', bold: '🔥 과감한 모험', allin: '💀 목숨 걸고 도전' };

  /* [3D 보강] UI 표기용 — 3D 는 화면 안 유니코드 이모지 0 규칙이므로 이모지 없는 라벨을 함께 제공 */
  var LABELS = {
    targetAssist: { leader: '리더 점사', free: '각자 사냥' },
    partyFormation: { narrow: '좁은 범위 · 320px', wide: '넓은 범위 · 560px' },
    partyExpSplit: { contrib: '공격량 비례 (기본)', even: '균등 50 : 50', leader70: '리더 70% · 파티 30%', comp70: '리더 30% · 파티원 70%' },
    zoneLvBasis: { leader: '리더 기준', avg: '파티원 평균 기준', min: '최저 레벨 동료 기준' },
    potionHp: { 0: 'OFF', 30: 'HP 30%', 40: 'HP 40%', 50: 'HP 50%', 55: 'HP 55%', 70: 'HP 70%' },
    potionMp: { 0: 'OFF', 30: 'MP 30%', 50: 'MP 50%', 55: 'MP 55%', 70: 'MP 70%' },
    returnHp: { 0: '안 함', 20: 'HP 20%', 30: 'HP 30%', 40: 'HP 40%' },
    returnTrigger: { potion0: '물약 0 + HP 위험', hp30: 'HP 30% 이하', pot2: '물약 2개 이하' },
    retreatEngaged: { 0: '안 함', 2: '2마리 이상', 3: '3마리 이상', 4: '4마리 이상' },
    potionBuyCap: { 10: '10개', 30: '30개', 50: '50개', 100: '100개', 999: '최대' },
    invReturnFree: { 0: '안 함', 3: '3칸 남음', 5: '5칸 남음', 10: '10칸 남음' },
    zoneMinPotions: { auto: '성향대로', 0: '무관', 3: '3개 이상', 5: '5개 이상', 8: '8개 이상', 12: '12개 이상' },
    zoneLvMargin: { auto: '성향대로', '-2': '-2', 0: '0', 2: '+2', 5: '+5', 99: '상한 없음' },
    compDeath: { return: '마을 귀환', solo: '혼자 사냥' },
    autoMode: { off: 'OFF', leader: 'ON · 리더 점사', free: 'ON · 각자 사냥' },
    risk: { safe: '안전 추구', balanced: '적당한 모험', bold: '과감한 모험', allin: '목숨 걸고 도전' },
    bool: { true: 'ON', false: 'OFF' },
    rehuntSlot: { '1': '리더', '2': '파티원', '3': '대기석 1순위' }
  };

  /* [v90 원본] parts/05_engine.html — 파티 사냥 범위 (px)
     PARTY_HUNT_RADIUS = { narrow: 320, wide: 560 } · 기본 wide · 레거시 together/split → wide
     · 범위 밖 몬스터는 동료 타겟 제외 · 동료가 범위 밖으로 나가면 자동 리더 합류 · 바닥 점선 원 없음 */
  var PARTY_HUNT_RADIUS = { narrow: 320, wide: 560 };
  var ASSIST_MAX_DIST = 320;        /* [v90 원본] 리더 대상 점사 거리 상한(px) — pickCombatTarget dstL <= 320 */
  var PARTY_RANGE_MARGIN = 24;      /* [v90 원본] compOutOfPartyRange = dist > radius + 24 */
  var SPLIT_LEADER_PENALTY = 160;   /* [v90 원본] 각자 사냥 — 리더가 치는 몹 점수 +160 회피 */

  /* [제안값] 3D 월드 단위(wu) 환산 — 3D updateCompanionBattle(v5.4.1) 의 기존 사냥 반경 6.5wu = wide(560px)
     비율 320/560 = 0.571 → narrow 3.7 · 24px → 6.5×24/560 ≈ 0.28 → 0.3 · 320px → 3.7 */
  var PARTY_HUNT_RADIUS_3D = { narrow: 3.7, wide: 6.5 };
  var ASSIST_MAX_DIST_3D = 3.7;
  var PARTY_RANGE_MARGIN_3D = 0.3;

  /* [v90 원본] 자동 재사냥 · 사망 · 귀환 상수 */
  var REHUNT_DELAY_MS = 3000;        /* v77.rehunt.delayMs — HP 회복 후 3초 뒤 복귀 */
  var REHUNT_HP_READY = 0.5;         /* v77RehuntTick hpPct < 0.5 → HP 회복 대기 */
  var REHUNT_SLOTS = ['1', '2', '3'];
  var COMP_RETURN_DELAY_MS = 3200;   /* v83.comp.rehunt.at = now + 3200 */
  var COMP_RETURN_HP_READY = 0.55;   /* v83CompRehuntTick hpPct < 0.55 → 대기 */
  var COMP_RETURN_MAX_TRIES = 90;    /* 90틱 × 600ms ≈ 54초 후 포기 */
  var COMP_RETREAT_HP_PCT = 0.25;    /* COMP_RETREAT_HP_PCT — 동료 HP 25% 이하 긴급 귀환 */
  var RISK_ALLIN_LV_MARGIN = 7;      /* RISK_ALLIN_LV_MARGIN — 목숨 걸고 도전 +7레벨 */
  var RISK_ALLIN_RETURN_PCT = 0.12;  /* RISK_ALLIN_RETURN_PCT — 귀환을 HP 12% 까지 지연 */
  var POTION_NOHEAL_MS = 2200;       /* noHealRecently — 마지막 물약 2.2초 경과 */
  var REHUNT_ZONES_V90 = [1, 2, 3, 4, 5, 6]; /* [v90 원본] V77_REHUNT_ZONES (v90 UI 선택지 1~6 — 9·10·11 은 v90 UI 에서도 빠져 있었음) */

  var COMP_DEATH_MODES = ['return', 'solo'];
  var COMP_DEATH_DEFAULT = 'solo';   /* [v90 원본] v83CompDeathMode() default 'solo' */

  /* [v90 원본] v90 최종 9지역 (V90_HUNT_ORDER 순서 · stages lv = 04zi_v90 / 03_data 원문) */
  var V90_HUNT_ORDER = [1, 2, 9, 3, 10, 4, 5, 6, 11];
  var V90_ZONES = [
    { id: 1,  mark: '①', name: '말하는 섬 들판', hunt: true, recLv: 1,  recMax: 7,  stages: [{ key: 'entry', name: '초입', lv: [1, 2] }, { key: 'mid', name: '중입', lv: [3, 4] }, { key: 'deep', name: '말입', lv: [5, 7] }] },
    { id: 2,  mark: '②', name: '글루디오 던전', hunt: true, recLv: 8,  recMax: 16, stages: [{ key: 'entry', name: '초입', lv: [8, 10] }, { key: 'mid', name: '중입', lv: [11, 13] }, { key: 'deep', name: '말입', lv: [14, 16] }] },
    { id: 9,  mark: '③', name: '개미굴', hunt: true, recLv: 17, recMax: 26, stages: [{ key: 'entry', name: '초입', lv: [17, 19] }, { key: 'mid', name: '중입', lv: [20, 23] }, { key: 'deep', name: '말입', lv: [24, 26] }] },
    { id: 3,  mark: '④', name: '기란 성채 폐허', hunt: true, recLv: 17, recMax: 28, stages: [{ key: 'entry', name: '초입', lv: [17, 20] }, { key: 'mid', name: '중입', lv: [21, 24] }, { key: 'deep', name: '말입', lv: [25, 28] }] },
    { id: 10, mark: '⑤', name: '요정의 안개숲', hunt: true, recLv: 27, recMax: 40, stages: [{ key: 'entry', name: '초입', lv: [27, 30] }, { key: 'mid', name: '중입', lv: [31, 35] }, { key: 'deep', name: '말입', lv: [36, 40] }] },
    { id: 4,  mark: '⑥', name: '용의 계곡', hunt: true, recLv: 29, recMax: 43, stages: [{ key: 'entry', name: '초입', lv: [29, 33] }, { key: 'mid', name: '중입', lv: [34, 38] }, { key: 'deep', name: '말입', lv: [39, 43] }] },
    { id: 5,  mark: '⑦', name: '오만의 탑', hunt: true, recLv: 44, recMax: 58, stages: [{ key: 'entry', name: '초입', lv: [44, 48] }, { key: 'mid', name: '중입', lv: [49, 53] }, { key: 'deep', name: '말입', lv: [54, 58] }] },
    { id: 6,  mark: '⑧', name: '심연의 제단', hunt: true, recLv: 59, recMax: 75, stages: [{ key: 'entry', name: '초입', lv: [59, 63] }, { key: 'mid', name: '중입', lv: [64, 68] }, { key: 'deep', name: '말입', lv: [69, 75] }] },
    { id: 11, mark: '⑨', name: '붉은 안개 협곡', hunt: true, recLv: 76, recMax: 92, stages: [{ key: 'entry', name: '초입', lv: [76, 81] }, { key: 'mid', name: '중입', lv: [82, 87] }, { key: 'deep', name: '말입', lv: [88, 92] }] },
    { id: 0,  mark: '',   name: '아덴 마을', hunt: false, safe: true, recLv: 1, recMax: 99 },
    { id: 7,  mark: '',   name: '오크 부족 회랑', hunt: false, bossOnly: true, recLv: 6, recMax: 10 },
    { id: 8,  mark: '',   name: '대패왕의 투기장', hunt: false, bossOnly: true, recLv: 17, recMax: 24 }
  ];

  /* [3D 원본 + 보정] 3D v5.4.x 지역 — MAP_DEFS 의 island / catacomb(보스룸 제외) · ISLAND_ZONES lvMin 1~lvMax 13 · CATACOMB_ZONES lvMin 14~lvMax 28 */
  var ZONES_3D = [
    { id: 'island',        mark: '①', name: '태초의 섬', hunt: true, recLv: 1, recMax: 13, stages: [{ key: 'entry', name: '', lv: [1, 13] }] },
    /* v5.6.9 (#61255 · #61270): 관문길(highway, Lv.10~15) 정식 등록 — ① 다음 · ② 앞 */
    { id: 'highway',       mark: '',   name: '관문길', hunt: true, recLv: 10, recMax: 15, stages: [{ key: 'entry', name: '', lv: [10, 15] }] },
    { id: 'catacomb',      mark: '②', name: '잿빛 지하묘지', hunt: true, recLv: 14, recMax: 28, stages: [{ key: 'entry', name: '', lv: [14, 28] }] },
    { id: 'boss_island',   mark: '①-보스룸', name: '태초의 거석 제단', hunt: false, bossOnly: true, recLv: 16, recMax: 20 },
    { id: 'boss_catacomb', mark: '②-보스룸', name: '모르가스의 왕좌', hunt: false, bossOnly: true, recLv: 28, recMax: 32 }
  ];

  /* [v90 원본] RICH_TALK_PERS_GROUP — 64성향 → 10개 말투 그룹 (04_dialogue.html 1069) */
  var PERS_GROUP = {
    passion: 'passion', cautious: 'cautious', greedy: 'greedy', lazy: 'lazy', perfectionist: 'perfectionist', hotblooded: 'hotblooded', chatty: 'chatty', cold: 'cold', playful: 'playful', silent: 'silent',
    selfish: 'greedy', collector: 'greedy', frugal: 'cautious', honor: 'hotblooded', practical: 'cautious', spendthrift: 'chatty', possessive: 'greedy', ascetic: 'silent', competitive: 'hotblooded', tsundere: 'playful',
    devout: 'cold', strategist: 'perfectionist', brave: 'hotblooded', timid: 'cautious', stubborn: 'silent', romantic: 'chatty', cheerful: 'chatty', sharp: 'perfectionist', sturdy: 'silent', swift: 'hotblooded',
    studious: 'perfectionist', mercenary: 'greedy', guardian: 'cautious', sly: 'playful', wild: 'hotblooded', principled: 'cold', wanderer: 'lazy', mystic: 'cold', vengeful: 'hotblooded', fatalist: 'lazy',
    liar: 'playful', traitor: 'playful', coward: 'cautious',
    celibate: 'celibate', solomania: 'solomania', misfit: 'misfit', psychopath: 'psychopath', corpsecollector: 'corpsecollector', killurge: 'killurge', justicar: 'justicar', villain: 'villain', devilworshiper: 'devilworshiper',
    awakened: 'awakened', immortal: 'immortal', fatelord: 'fatelord', transcendent: 'transcendent', goddessenvoy: 'goddessenvoy',
    heroic: 'brave', unbroken: 'stubborn', benevolent: 'devout', vanguard: 'brave', sage: 'studious', sageking: 'devout', destroyer: 'psychopath'
  };
  /* [3D 보강] 10톤 말투 접두 한 마디 — 지휘 한 줄 반응 앞에 성향 톤을 붙인다 (v90 directiveReaction 문장 자체는 그대로) */
  var TONE_PREFIX = {
    passion: '좋아, 맡겨 둬! ', cautious: '확인했어. ', greedy: '좋지, 그렇게 해 주지. ', lazy: '아… 알았다. ',
    perfectionist: '차근차근 해내지. ', hotblooded: '좋아! 당장 해 주지! ', chatty: '그래그래, 알았어! ', cold: '…알겠다. ',
    playful: '흥, 재밌겠네. ', silent: '…안다. '
  };

  /* [v90 보강] 성향별 리더 점사 이탈 — v90 compAssistDeviationPct (충성·깐깐·정의·집착 0% / 자유분방 10~25%) 를 3D 성향 id 로 근사 */
  var LOYAL_TRAITS = { guardian: 1, principled: 1, justicar: 1, possessive: 1, devout: 1, heroic: 1, vanguard: 1, honor: 1, sageking: 1, benevolent: 1, perfectionist: 1 };
  var FREE_TRAITS = { selfish: 1, playful: 1, lazy: 1, wild: 1, traitor: 1, liar: 1, sly: 1, misfit: 1, solomania: 1 };
  var CAUTIOUS_TRAITS = { cautious: 1, cold: 1, silent: 1, perfectionist: 1, coward: 1, awakened: 1 }; /* v90 heroIsCautious */
  var WILD_TRAITS = { hotblooded: 1, passion: 1, playful: 1, greedy: 1, traitor: 1 };                 /* v90 heroIsWild */

  /* 지시 kind → policy 키 */
  var KIND_TO_KEY = {
    targetAssist: 'targetAssist', partyFormation: 'partyFormation', partyExpSplit: 'partyExpSplit', zoneLvBasis: 'zoneLvBasis',
    potionHp: 'potionHpPct', potionMp: 'potionMpPct', returnHp: 'returnHpPct', returnTrigger: 'returnTrigger',
    retreatEngaged: 'retreatEngaged', compRetreat: 'compRetreat', potionRestock: 'potionRestock', potionBuyCap: 'potionBuyCap',
    invReturnFree: 'invReturnFree', zoneMinPotions: 'zoneMinPotions', zoneLvMargin: 'zoneLvMargin', zoneStageMax: 'zoneStageMax',
    autoHunt: 'autoHunt'
  };

  /* ─────────────────────────────────────────────────────────────────────────
     2. 정규화 · 기본 상태 · sanitize
     ───────────────────────────────────────────────────────────────────────── */
  function normBool(v) {
    if (v === true || v === 1 || v === '1' || v === 'true' || v === 'on') return true;
    if (v === false || v === 0 || v === '0' || v === 'false' || v === 'off') return false;
    return undefined;
  }
  /* 유효하면 정규화 값, 아니면 undefined (sanitize 는 기본값으로, applyDirective 는 거절) */
  function normalizeStrict(key, val) {
    if (val === undefined || val === null) return undefined;
    switch (key) {
      case 'autoHunt': case 'compRetreat': case 'potionRestock': return normBool(val);
      case 'targetAssist': return (val === 'free' || val === 'leader') ? val : undefined;
      case 'partyFormation':
        if (val === 'narrow' || val === 'wide') return val;
        if (val === 'together' || val === 'split') return 'wide';  /* v90 레거시 → wide */
        return undefined;
      case 'partyExpSplit': return (val === 'contrib' || val === 'even' || val === 'leader70' || val === 'comp70') ? val : undefined;
      case 'zoneLvBasis': return (val === 'leader' || val === 'avg' || val === 'min' || val === 'lowest') ? (val === 'lowest' ? 'min' : val) : undefined;
      case 'potionHpPct': { if (val === '') return undefined; var a = Number(val); return [0, 30, 40, 50, 55, 70].indexOf(a) >= 0 ? a : undefined; }
      case 'potionMpPct': { if (val === '') return undefined; var b = Number(val); if (!isFinite(b)) return undefined; b = Math.round(b); return (b === 0 || (b >= 10 && b <= 90)) ? b : undefined; }
      case 'returnHpPct': { if (val === '') return undefined; var c = Number(val); return [0, 20, 30, 40].indexOf(c) >= 0 ? c : undefined; }
      case 'returnTrigger': return (val === 'potion0' || val === 'hp30' || val === 'pot2') ? val : undefined;
      case 'retreatEngaged': { if (val === '') return undefined; var d = Number(val); return [0, 2, 3, 4].indexOf(d) >= 0 ? d : undefined; }
      case 'potionBuyCap': { if (val === '') return undefined; var e = Number(val); return [10, 30, 50, 100, 999].indexOf(e) >= 0 ? e : undefined; }
      case 'invReturnFree': { if (val === '') return undefined; var f = Number(val); return [0, 3, 5, 10].indexOf(f) >= 0 ? f : undefined; }
      case 'zoneMinPotions': { if (val === 'auto') return 'auto'; if (val === '') return undefined; var g = Number(val); return [0, 3, 5, 8, 12].indexOf(g) >= 0 ? g : undefined; }
      case 'zoneLvMargin': { if (val === 'auto') return 'auto'; if (val === 'any') return 99; if (val === '') return undefined; var h = Number(val); if (!isFinite(h)) return undefined; return h >= 99 ? 99 : h; }
      case 'zoneStageMax': { if (val === '') return undefined; var i = Number(val); return [0, 1, 2].indexOf(i) >= 0 ? i : undefined; }
    }
    return undefined;
  }

  function defaults(now) {
    var p = {};
    Object.keys(POL2_DEFAULTS).forEach(function (k) { p[k] = POL2_DEFAULTS[k]; });
    return {
      v: 1, schema: SCHEMA, updatedAt: now || 0,
      policy: p,
      rehunt: { v: 1, slots: { '1': { on: false, zone: 'auto' }, '2': { on: false, zone: 'auto' }, '3': { on: false, zone: 'auto' } } },
      compDeath: COMP_DEATH_DEFAULT,
      onboard: { done: false, open: false, risk: 'balanced', zone: 'auto', rehunt: false },
      pendingRehunt: null,
      pendingCompReturn: null,
      stats: { rehunts: 0, autoRedeploys: 0, autoSolo: 0, autoDeploys: 0, deathAutoOff: 0, reactions: 0, modeCycles: 0, lastRehunt: null, lastReaction: null }
    };
  }

  function sanitizePendingRehunt(p) {
    if (!p || typeof p !== 'object') return null;
    var slot = Number(p.slot);
    if (slot !== 1 && slot !== 2 && slot !== 3) return null;
    var zi = normHuntZoneId(p.zone);
    if (zi === undefined) return null;
    var at = Number(p.at); if (!isFinite(at)) return null;
    return { slot: slot, at: at, zone: zi, sub: normSub(p.sub), why: String(p.why || ''), reason: String(p.reason || '') };
  }
  function sanitizePendingCompReturn(p) {
    if (!p || typeof p !== 'object') return null;
    var zi = normHuntZoneId(p.zone);
    if (zi === undefined) return null;
    var at = Number(p.at); if (!isFinite(at)) return null;
    var tries = Number(p.tries); tries = (isFinite(tries) && tries > 0) ? Math.floor(tries) : 0;
    return { zone: zi, sub: normSub(p.sub), boss: !!p.boss, at: at, tries: tries };
  }
  function sanitize(raw) {
    var out = defaults(CONFIG.now ? CONFIG.now() : Date.now());
    if (!raw || typeof raw !== 'object') return out;
    var rp = (raw.policy && typeof raw.policy === 'object') ? raw.policy : {};
    Object.keys(POL2_DEFAULTS).forEach(function (k) {
      var nv = normalizeStrict(k, rp[k]);
      out.policy[k] = (nv === undefined) ? POL2_DEFAULTS[k] : nv;
    });
    out.compDeath = (raw.compDeath === 'return' || raw.compDeath === 'solo') ? raw.compDeath : COMP_DEATH_DEFAULT;

    var rr = (raw.rehunt && typeof raw.rehunt === 'object') ? raw.rehunt : null;
    REHUNT_SLOTS.forEach(function (sk) {
      var src = (rr && rr.slots && typeof rr.slots === 'object') ? rr.slots[sk] : null;
      var o = { on: false, zone: 'auto' };
      if (src && typeof src === 'object') {
        o.on = normBool(src.on) === true;
        var nz = normHuntZoneId(src.zone);
        if (nz !== undefined) o.zone = nz;   /* 'auto' 는 normHuntZoneId 가 'auto' 로 통과 */
      }
      out.rehunt.slots[sk] = o;
    });

    var ob = (raw.onboard && typeof raw.onboard === 'object') ? raw.onboard : {};
    var obZone = normHuntZoneId(ob.zone);
    out.onboard = {
      done: !!ob.done, open: !!ob.open,
      risk: (RISK_MODE_KEYS.indexOf(ob.risk) >= 0) ? ob.risk : 'balanced',
      zone: (obZone === undefined) ? 'auto' : obZone,
      rehunt: !!ob.rehunt
    };

    out.pendingRehunt = sanitizePendingRehunt(raw.pendingRehunt);
    out.pendingCompReturn = sanitizePendingCompReturn(raw.pendingCompReturn);

    var rs = (raw.stats && typeof raw.stats === 'object') ? raw.stats : {};
    ['rehunts', 'autoRedeploys', 'autoSolo', 'autoDeploys', 'deathAutoOff', 'reactions', 'modeCycles'].forEach(function (k) {
      var n = Number(rs[k]); out.stats[k] = (isFinite(n) && n > 0) ? Math.floor(n) : 0;
    });
    if (rs.lastRehunt && typeof rs.lastRehunt === 'object') {
      out.stats.lastRehunt = { slot: Number(rs.lastRehunt.slot) || 0, zone: normHuntZoneId(rs.lastRehunt.zone) !== undefined ? normHuntZoneId(rs.lastRehunt.zone) : null, sub: normSub(rs.lastRehunt.sub), why: String(rs.lastRehunt.why || ''), at: Number(rs.lastRehunt.at) || 0 };
    }
    if (rs.lastReaction && typeof rs.lastReaction === 'object') {
      out.stats.lastReaction = { kind: String(rs.lastReaction.kind || ''), value: rs.lastReaction.value, text: String(rs.lastReaction.text || ''), at: Number(rs.lastReaction.at) || 0 };
    }
    if (typeof raw.updatedAt === 'number' && isFinite(raw.updatedAt)) out.updatedAt = raw.updatedAt;
    if (raw.schema === SCHEMA || raw.v === 1) { out.v = 1; out.schema = SCHEMA; }
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     3. 지역(zone) 헬퍼 — 활성 목록(CONFIG.zones || ZONES_3D)
     ───────────────────────────────────────────────────────────────────────── */
  function activeZones() { return (Array.isArray(CONFIG.zones) && CONFIG.zones.length) ? CONFIG.zones : ZONES_3D; }
  function zoneDefOf(id) {
    var zs = activeZones();
    for (var i = 0; i < zs.length; i++) { if (String(zs[i].id) === String(id)) return zs[i]; }
    return null;
  }
  function isHuntDef(z) { return !!(z && z.hunt !== false && !z.safe && !z.bossOnly); }
  function normHuntZoneId(id) {   /* 'auto' | 유효한 사냥터 id | undefined */
    if (id === 'auto' || id === undefined || id === null || id === '') return 'auto';
    var z = zoneDefOf(id);
    if (!z || !isHuntDef(z)) return undefined;
    return z.id;
  }
  function isHuntZone(id) { return normHuntZoneId(id) !== 'auto' && normHuntZoneId(id) !== undefined; }
  function normSub(sub) { var s = Number(sub); return (s === 1 || s === 2) ? s : 0; }
  function defaultHuntZoneId() {
    var zs = activeZones();
    for (var i = 0; i < zs.length; i++) if (isHuntDef(zs[i])) return zs[i].id;
    return zs.length ? zs[0].id : null;
  }
  function zoneStagesOf(z) {
    if (!z) return null;
    if (Array.isArray(z.stages) && z.stages.length) return z.stages;
    if (z.recLv != null) return [{ key: 'entry', name: '', lv: [z.recLv, z.recMax != null ? z.recMax : z.recLv] }];
    return null;
  }
  function zoneLabel(z, stage) {
    if (!z) return '';
    var sn = stage && stage.name ? String(stage.name) : '';
    return sn ? (z.name + ' ' + sn) : z.name;
  }
  function zoneName(id) { var z = zoneDefOf(id); return z ? z.name : String(id); }
  function zoneMarkName(id) { var z = zoneDefOf(id); if (!z) return String(id); return (z.mark ? z.mark + ' ' : '') + z.name; }
  function rehuntZoneLabel(zone) {
    if (zone === 'auto' || zone === undefined || zone === null || zone === '') return '자동·권장';
    var z = zoneDefOf(zone);
    return z ? ((z.mark ? z.mark + ' ' : '') + z.name) : '자동·권장';
  }

  /* ─────────────────────────────────────────────────────────────────────────
     4. 저장 / 불러오기 — 키 'jiu3d_v5_command' · 기본값 안전 복구
     ───────────────────────────────────────────────────────────────────────── */
  function load(opts) {
    opts = opts || {};
    var raw = (opts.raw !== undefined) ? opts.raw : storageGet(STORAGE_KEY);
    var parsed = null;
    if (raw != null && raw !== '') {
      if (typeof raw === 'string') { try { parsed = JSON.parse(raw); } catch (e) { parsed = null; } }
      else if (typeof raw === 'object') parsed = raw;
    }
    S = sanitize(parsed);
    if (parsed && parsed.updatedAt) S.updatedAt = parsed.updatedAt;
    return S;
  }
  function deserialize(raw) {
    var parsed = null;
    if (raw != null && raw !== '') {
      if (typeof raw === 'string') { try { parsed = JSON.parse(raw); } catch (e) { parsed = null; } }
      else if (typeof raw === 'object') parsed = raw;
    }
    return sanitize(parsed);
  }
  function serialize(state) { return JSON.stringify(state || S || defaults(0)); }
  function persist() {
    if (!S) return false;
    S.updatedAt = nowOf(null);
    if (!CONFIG.autoSave) return false;
    try { return storageSet(STORAGE_KEY, JSON.stringify(S)); } catch (e) { return false; }
  }
  function save() { return persist(); }
  function ensure() { if (!S) load(); return S; }
  function state() { return ensure(); }
  function snapshot() { return clone(ensure()); }
  function reset(now) {
    var d = defaults((typeof now === 'number') ? now : nowOf(null));
    S = d; persist(); return S;
  }
  function removeStored() { return storageRemove(STORAGE_KEY); }
  function policy(key) { var s = ensure(); if (key === undefined) return s.policy; return s.policy[key]; }

  /* ─────────────────────────────────────────────────────────────────────────
     5. AUTO 3단 순환 (v90 v57 #25198 cycleAutoHuntMode · 06_ui 6916~6927)
        OFF → ON · 리더 점사 → ON · 각자 사냥 → OFF ...
        · hostAuto 인자 = 호스트의 현재 AUTO 상태 (3D 는 save.auto)
        · 지휘 패널의 targetAssist 와 1:1 동기화: 둘 다 state.policy.targetAssist 하나만 본다.
     ───────────────────────────────────────────────────────────────────────── */
  function autoMode(hostAuto) {
    var st = ensure();
    var on = (hostAuto === undefined || hostAuto === null) ? (st.policy.autoHunt !== false) : !!hostAuto;
    if (!on) return 'off';
    return (st.policy.targetAssist === 'free') ? 'free' : 'leader';
  }
  function autoLabel(hostAuto) { return LABELS.autoMode[autoMode(hostAuto)]; }
  function cycleAuto(hostAuto, ctx) {
    var st = ensure();
    var now = nowOf(ctx);
    var curOn = (hostAuto === undefined || hostAuto === null) ? (st.policy.autoHunt !== false) : !!hostAuto;
    var curFree = st.policy.targetAssist === 'free';
    var nextOn, nextFree;
    if (!curOn) { st.policy.targetAssist = 'leader'; st.policy.autoHunt = true; nextOn = true; nextFree = false; }
    else if (!curFree) { st.policy.targetAssist = 'free'; st.policy.autoHunt = true; nextOn = true; nextFree = true; }
    else { st.policy.autoHunt = false; nextOn = false; nextFree = true; }
    var mode = nextOn ? (nextFree ? 'free' : 'leader') : 'off';
    st.stats.modeCycles = (st.stats.modeCycles || 0) + 1;
    var logLine = 'AUTO 모드 — ' + (nextOn ? (nextFree ? 'ON · 각자 사냥' : 'ON · 리더 점사') : 'OFF (휴식)');
    var sayLine = nextOn ? (nextFree ? 'AUTO · 각자 사냥 — 각자 가까운 적을 노려 싸운다!' : 'AUTO · 리더 점사 — 동료가 내가 노리는 대상을 함께 친다!') : '잠시 쉬겠다. AUTO를 다시 누르면 리더 점사부터 다시 시작한다.';
    persist();
    var lg = hook('log'); if (lg) { try { lg('[AUTO]', logLine, 'sys'); } catch (e) {} }
    var sy = hook('say'); if (sy) { try { sy(sayLine, nextOn ? 'excited' : 'calm'); } catch (e) {} }
    var om = hook('onAutoMode'); if (om) { try { om(nextOn, st.policy.targetAssist, mode); } catch (e) {} }
    return { ok: true, on: nextOn, mode: mode, targetAssist: st.policy.targetAssist, label: LABELS.autoMode[mode], logLine: logLine, sayLine: sayLine, at: now };
  }
  /* 호스트 AUTO 상태(save.auto)를 바꾼 뒤 미러만 맞추고 싶을 때 */
  function syncHostAuto(hostAuto) { var st = ensure(); if (hostAuto !== undefined && hostAuto !== null) st.policy.autoHunt = !!hostAuto; persist(); return st.policy.autoHunt; }
  /* 부팅 시 3D 기존 필드(save.auto · save.potCfg.hp/mp)를 지휘 상태로 흡수 — 반응·통계 없이 조용히 반영 */
  function syncFromHost(host) {
    var st = ensure(); host = host || {}; var changed = false;
    if (host.auto !== undefined) { var a = normBool(host.auto); if (a !== undefined && st.policy.autoHunt !== a) { st.policy.autoHunt = a; changed = true; } }
    if (host.hp !== undefined) { var hp = normalizeStrict('potionHpPct', host.hp); if (hp !== undefined && st.policy.potionHpPct !== hp) { st.policy.potionHpPct = hp; changed = true; } }
    if (host.mp !== undefined) { var mp = normalizeStrict('potionMpPct', host.mp); if (mp !== undefined && st.policy.potionMpPct !== mp) { st.policy.potionMpPct = mp; changed = true; } }
    if (changed) persist();
    return st.policy;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     6. 지시(applyDirective) + 한 줄 반응 대사 (+성향 톤 훅)
     ───────────────────────────────────────────────────────────────────────── */
  function traitPrefix(traitKey) {
    if (!traitKey) return '';
    var g = PERS_GROUP[traitKey];
    return (g && TONE_PREFIX[g]) ? TONE_PREFIX[g] : '';
  }
  /* v90 directiveReaction (05_engine 15480~15516) 원문 — 3D UI 이모지 0 규칙상 📍/🌐 만 제거 */
  function reactionCore(kind, val, ctx) {
    ctx = ctx || {};
    var v = String(val);
    switch (kind) {
      case 'zoneLvBasis': {
        var zk = (v === 'avg' || v === 'min' || v === 'lowest') ? (v === 'lowest' ? 'min' : v) : 'leader';
        var lv = zoneBasisLv(zk, ctx.leaderLv != null ? ctx.leaderLv : 1, ctx.compLv);
        var rz = recommendHuntZone(lv, ctx);
        return '명령 접수! 사냥터 레벨 기준 — ' + (POL2_ZONE_BASIS_LABELS[zk] || '리더 기준') + ' (기준 Lv.' + lv + ' → 추천 ' + rz.label + ')';
      }
      case 'potionHp': return '명령 접수! 물약은 HP ' + Number(v) + '% 이하에서 마시겠습니다.';
      case 'potionMp': return '명령 접수! 물약은 MP ' + Number(v) + '% 이하에서 마시겠습니다.';   /* [3D 보강] */
      case 'returnHp': return '명령 접수! 위험 시 자동 귀환 — ' + (Number(v) > 0 ? 'HP ' + Number(v) + '%' : '안 함') + '.';
      case 'returnTrigger': return '명령 접수! 귀환 기준 — ' + ({ potion0: '물약 0 + HP 위험', hp30: 'HP 30% 이하', pot2: '물약 2개 이하' }[v] || '') + '.';
      case 'retreatEngaged': return '명령 접수! 몬스터가 ' + (Number(v) > 0 ? Number(v) + '마리 붙으면' : '여럿 붙어도') + ' 후퇴' + (Number(v) > 0 ? '하겠습니다.' : '는 안 하겠습니다.');
      case 'compRetreat': return '명령 접수! 동료 위험 시 귀환 — ' + (normBool(val) ? 'ON' : 'OFF') + '.';
      case 'potionRestock': return '명령 접수! 물약 복귀·자동 구매 — ' + (normBool(val) ? 'ON' : 'OFF') + '.';
      case 'potionBuyCap': return '명령 접수! 물약 자동 구매 상한 — ' + (POL2_POTION_CAP_LABELS[Number(v)] || (v + '개')) + '.';
      case 'invReturnFree': return '명령 접수! 가방이 ' + (Number(v) > 0 ? Number(v) + '칸 남으면 귀환하겠습니다.' : '가득 차면 분해하겠습니다.');
      case 'zoneMinPotions': return '명령 접수! 물약이 ' + (v === 'auto' ? '성향 기준으로 충분할 때' : (Number(v) > 0 ? Number(v) + '개 이상일 때' : '없어도')) + ' 더 깊은 곳으로 가겠습니다.';
      case 'zoneLvMargin': return '명령 접수! 권장 레벨 ' + (v === 'auto' ? '성향대로' : (Number(v) >= 99 ? '상한 없이' : (Number(v) > 0 ? '+' + v + '까지' : (Number(v) < 0 ? v + ' (여유 있는 곳만)' : '딱 맞춰')))) + ' 사냥터를 고르겠습니다.';
      case 'zoneStageMax': return '명령 접수! 앞으로는 ' + ({ 0: '초입까지만', 1: '중입까지만', 2: '말입까지' }[Number(v)] || '말입까지') + ' 들어가겠습니다.';
      case 'partyFormation':
        return v === 'narrow'
          ? '명령 접수! 파티 사냥 범위 — 좁은 범위 (≈320px). 리더 곁에서 촘촘히 같이 싸우겠습니다!'
          : '명령 접수! 파티 사냥 범위 — 넓은 범위 (≈560px). 이 범위 안에서 각자 가까운 몬스터를 노리겠습니다!';
      case 'partyExpSplit':
        return '명령 접수! 파티 경험치 분배 — ' + (POL2_EXP_SPLIT_LABELS[v] || '공격량 비례') +
          (v === 'contrib' ? '. 입힌 공격량 비율로 나누고 소환수·분신 딜은 주인 몫으로 치겠습니다!'
            : (v === 'even' ? '. 공격량과 무관하게 반반 나누겠습니다!'
              : (v === 'leader70' ? '. 리더 70% · 파티원 30%로 몰아 드리겠습니다!'
                : '. 리더 30% · 파티원 70%로 파티원을 키우겠습니다!')));
      case 'targetAssist':   /* [3D 보강] v90 directiveReaction 에 전용 문장이 없어 기본 '명령 접수!' 로 떨어지던 것 */
        return v === 'free'
          ? '명령 접수! 타겟 — 각자 사냥. 각자 가까운 적을 노리겠습니다!'
          : '명령 접수! 타겟 — 리더 점사. 내가 노리는 대상을 함께 치겠습니다!';
      case 'compDeath':      /* [3D 보강] */
        return v === 'return'
          ? '명령 접수! 동료가 쓰러지면 마을로 귀환해 회복한 뒤 다시 출발하겠습니다.'
          : '명령 접수! 동료가 쓰러져도 혼자 이 사냥터에서 계속 싸우겠습니다.';
      case 'autoHunt': return normBool(val) ? '명령 접수! AUTO ON — 다시 알아서 사냥하겠습니다.' : '명령 접수! AUTO OFF — 잠시 쉬겠습니다.';
      default: return '명령 접수!';
    }
  }
  function reactionFor(kind, val, ctx) {
    ctx = ctx || {};
    var base = reactionCore(kind, val, ctx);
    if (ctx.traitKey && ctx.traitVoice !== false) {
      var pre = traitPrefix(ctx.traitKey);
      if (pre) return pre + base;
    }
    return base;
  }
  /* v5.6.3 — [성향대로] 위임: 권장 레벨·상위 물약을 모두 'auto'(성향 판단)로 넘긴다 (v90 지휘 모달 위임 버튼) */
  function delegateTrait(ctx) {
    ctx = ctx || {};
    var a = applyDirective('zoneLvMargin', 'auto', ctx);
    if (!a.ok) return a;
    var b = applyDirective('zoneMinPotions', 'auto', ctx);
    return { ok: true, kind: 'delegateTrait', key: 'zoneLvMargin', value: 'auto', margin: a.value, minPotions: b.value, reaction: a.reaction, at: a.at };
  }
  function applyDirective(kind, val, ctx) {
    var st = ensure();
    ctx = ctx || {};
    kind = String(kind);
    var now = nowOf(ctx);
    var value, key = null;
    if (kind === 'compDeath') {
      if (COMP_DEATH_MODES.indexOf(val) < 0) return { ok: false, kind: kind, reason: 'invalid' };
      value = val; st.compDeath = value;
    } else if (kind === 'risk') {
      if (RISK_MODE_KEYS.indexOf(val) < 0) return { ok: false, kind: kind, reason: 'invalid' };
      value = val; st.onboard.risk = value;
      var sr = hook('setRisk'); if (sr) { try { sr(value); } catch (e) {} }
    } else {
      key = KIND_TO_KEY[kind];
      if (!key || !Object.prototype.hasOwnProperty.call(POL2_DEFAULTS, key)) return { ok: false, kind: kind, reason: 'unknown' };
      var nv = normalizeStrict(key, val);
      if (nv === undefined) return { ok: false, kind: kind, reason: 'invalid' };
      value = nv; st.policy[key] = nv;
    }
    var reaction = reactionFor(kind, value, ctx);
    st.stats.reactions = (st.stats.reactions || 0) + 1;
    st.stats.lastReaction = { kind: kind, value: value, text: reaction, at: now };
    persist();
    var od = hook('onDirective'); if (od) { try { od(kind, value, reaction); } catch (e) {} }
    var lg = hook('log'); if (lg) { try { lg('[지시]', reaction, 'sys'); } catch (e) {} }
    var sy = hook('say'); if (sy) { try { sy(reaction, 'calm'); } catch (e) {} }
    return { ok: true, kind: kind, key: key, value: value, reaction: reaction, at: now };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     7. 사냥터 레벨 기준 (zoneLvBasis) + 추천 사냥터
     ───────────────────────────────────────────────────────────────────────── */
  function zoneBasisKey(pol) {
    var v = (pol && pol.zoneLvBasis);
    return (v === 'avg' || v === 'min') ? v : (v === 'lowest' ? 'min' : 'leader');
  }
  /* v90 zoneBasisLv — leader: 리더 / avg: round((리더+동행)/2) / min: min(리더, 동행) · 동행 없으면 리더 */
  function zoneBasisLv(basis, leaderLv, compLv) {
    var k = (basis === 'avg') ? 'avg' : ((basis === 'min' || basis === 'lowest') ? 'min' : 'leader');
    var lv0 = Math.max(1, Math.round(Number(leaderLv) || 1));
    if (compLv === undefined || compLv === null) return lv0;
    var cl = Math.max(1, Math.round(Number(compLv) || 1));
    if (k === 'avg') return Math.max(1, Math.round((lv0 + cl) / 2));
    if (k === 'min') return Math.max(1, Math.min(lv0, cl));
    return lv0;
  }
  function zoneBasisLvFor(pol, leaderLv, compLv) { return zoneBasisLv(zoneBasisKey(pol), leaderLv, compLv); }
  function isCautiousTrait(traitKey) { return !!(traitKey && CAUTIOUS_TRAITS[traitKey]); }
  function isWildTrait(traitKey) { return !!(traitKey && WILD_TRAITS[traitKey] && !(traitKey === 'awakened')); }
  /* v90 effLvMargin — zoneLvMargin(auto) 이면 모험 성향·성향으로 결정 */
  function effLvMargin(pol, risk, traitKey) {
    pol = pol || (S && S.policy) || POL2_DEFAULTS;
    var m = pol.zoneLvMargin;
    if (m !== 'auto' && m !== undefined && m !== null) { var n = Number(m); if (isNaN(n)) return 0; return n >= 99 ? 999 : n; }
    var r = risk || 'balanced';
    if (r === 'allin') return RISK_ALLIN_LV_MARGIN;
    var base = r === 'bold' ? 1 : 0;
    if (isCautiousTrait(traitKey)) return base;
    if (isWildTrait(traitKey)) return base + 1;
    return base;
  }
  /* v90 recommendHuntZone (04zi_v90) — V90_HUNT_ORDER 순서로 stages 를 훑어 basis >= lv[0]-margin 인 마지막 칸 */
  function recommendHuntZone(basisLv, opts) {
    opts = opts || {};
    var pol = opts.policy || (S && S.policy) || POL2_DEFAULTS;
    var basis = (typeof basisLv === 'number' && isFinite(basisLv)) ? basisLv : 1;
    var margin = (opts.margin !== undefined && opts.margin !== null) ? Number(opts.margin)
      : (pol.zoneLvMargin === 'auto' ? effLvMargin(pol, opts.risk || 'balanced', opts.traitKey || '') : (Number(pol.zoneLvMargin) >= 99 ? 0 : Number(pol.zoneLvMargin)));
    if (margin >= 90) margin = 0;
    var stageMax = Math.max(0, Math.min(2, Number(opts.stageMax !== undefined && opts.stageMax !== null ? opts.stageMax : (pol.zoneStageMax !== undefined ? pol.zoneStageMax : 2))));
    var zones = activeZones(), best = null, first = null, contain = null;
    for (var i = 0; i < zones.length; i++) {
      var z = zones[i];
      if (!isHuntDef(z)) continue;
      var st = zoneStagesOf(z); if (!st || !st.length) continue;
      if (!first) first = { zone: z.id, sub: 0, recLv: st[0].lv[0], recMax: st[0].lv[1], label: zoneLabel(z, st[0]) };
      for (var si = 0; si <= stageMax && si < st.length; si++) {
        if (basis >= st[si].lv[0] - margin) best = { zone: z.id, sub: si, recLv: st[si].lv[0], recMax: st[si].lv[1], label: zoneLabel(z, st[si]) };
        /* v5.6.9: 구간이 겹치면(① 1~13 · 관문길 10~15 · ② 14~28) «기준 레벨을 품는 가장 좁은 구간» 우선 → Lv.10~15 는 관문길 · Lv.16+ 는 잿빛 지하묘지 */
        if (basis >= st[si].lv[0] && basis <= st[si].lv[1]) {
          var wd = st[si].lv[1] - st[si].lv[0];
          if (!contain || wd < contain.wd) contain = { wd: wd, zone: z.id, sub: si, recLv: st[si].lv[0], recMax: st[si].lv[1], label: zoneLabel(z, st[si]) };
        }
      }
    }
    if (contain) best = { zone: contain.zone, sub: contain.sub, recLv: contain.recLv, recMax: contain.recMax, label: contain.label };
    if (!best) best = first || { zone: null, sub: 0, recLv: 1, recMax: 7, label: '' };
    return best;
  }
  function basisInfo(basisKey, leaderLv, compLv, opts) {
    opts = opts || {};
    var k = (basisKey === 'avg' || basisKey === 'min' || basisKey === 'lowest') ? (basisKey === 'lowest' ? 'min' : basisKey) : zoneBasisKey((S && S.policy) || POL2_DEFAULTS);
    var lv = zoneBasisLv(k, leaderLv, compLv);
    var rec = recommendHuntZone(lv, opts);
    return { key: k, label: POL2_ZONE_BASIS_LABELS[k], lv: lv, rec: rec, line: '현재 기준: ' + POL2_ZONE_BASIS_LABELS[k] + ' Lv.' + lv + ' → 추천 사냥터: ' + rec.label + ' (권장 Lv.' + rec.recLv + '~' + rec.recMax + ')' };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     8. 파티 경험치 분배 4단 (v90 v58 #25308 · #25317 · 05_engine 9463~9510)
     ───────────────────────────────────────────────────────────────────────── */
  function partyExpSplitMode(pol) {
    var v = pol ? pol.partyExpSplit : ((S && S.policy) ? S.policy.partyExpSplit : 'contrib');
    return (v === 'even' || v === 'leader70' || v === 'comp70') ? v : 'contrib';
  }
  /* partyExpShares — v90 원문 그대로.
     contrib: 몬스터에 입힌 공격량(hero/comp · 소환수·분신 딜은 주인 귀속) 비율. 둘 다 0이면 50:50 fallback. */
  function partyExpShares(mode, opts) {
    opts = opts || {};
    var compPresent = opts.compPresent !== false;   /* v90: comp 전역 (동행 있음) */
    var m = (mode === 'even' || mode === 'leader70' || mode === 'comp70' || mode === 'contrib') ? mode : partyExpSplitMode();
    if (!compPresent) return { hero: 1, comp: 0, mode: m };
    if (m === 'even') return { hero: 0.5, comp: 0.5, mode: m };
    if (m === 'leader70') return { hero: 0.7, comp: 0.3, mode: m };
    if (m === 'comp70') return { hero: 0.3, comp: 0.7, mode: m };
    var eb = opts.contrib || {};
    var hd = Number(eb.hero) || 0, cd = Number(eb.comp) || 0, tot = hd + cd;
    if (tot <= 0) return { hero: 0.5, comp: 0.5, mode: 'contrib', fallback: true, dmg: { hero: 0, comp: 0 } };
    return { hero: hd / tot, comp: cd / tot, mode: 'contrib', dmg: { hero: Math.round(hd), comp: Math.round(cd) } };
  }
  /* v90 killMonster — heroExpGain = round(expGain × heroShare) · compExpGain = expGain − heroExpGain */
  function splitExp(expGain, opts) {
    opts = opts || {};
    var total = Math.max(0, Math.round(Number(expGain) || 0));
    var compPresent = opts.compPresent !== false;
    var mode = (opts.mode !== undefined) ? opts.mode : partyExpSplitMode(opts.policy);
    var sh = partyExpShares(mode, { compPresent: compPresent, contrib: opts.contrib });
    var heroExp = Math.round(total * sh.hero);
    var compExp = compPresent ? Math.max(0, total - heroExp) : 0;
    return { mode: sh.mode, heroShare: round3(sh.hero), compShare: round3(compPresent ? sh.comp : 0), totalExp: total, heroExp: heroExp, compExp: compExp, dmg: sh.dmg || null, fallback: !!sh.fallback };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     9. 파티 사냥 범위 · 동료 타겟 점수 (v90 v49 · v57 · pickCombatTarget 11387~11465)
     ───────────────────────────────────────────────────────────────────────── */
  function partyFormation(pol) {
    var v = pol ? pol.partyFormation : ((S && S.policy) ? S.policy.partyFormation : 'wide');
    return v === 'narrow' ? 'narrow' : 'wide';
  }
  function partyHuntRangePx(pol) { return PARTY_HUNT_RADIUS[partyFormation(pol)] || PARTY_HUNT_RADIUS.wide; }
  function partyHuntRadius(units, pol) {
    return (units === '3d') ? (PARTY_HUNT_RADIUS_3D[partyFormation(pol)] || PARTY_HUNT_RADIUS_3D.wide) : partyHuntRangePx(pol);
  }
  function partySplitHunt(pol) { return (pol ? pol.targetAssist : ((S && S.policy) ? S.policy.targetAssist : 'leader')) === 'free'; }
  /* v90 compHuntRangeOk — 리더→몬스터 거리(반지름 차감)가 파티 사냥 범위 안인가 */
  function compHuntRangeOk(leader, enemy, opts) {
    opts = opts || {};
    var radius = (opts.radius !== undefined) ? opts.radius : partyHuntRadius(opts.units, opts.policy);
    var d = Math.hypot(leader.x - enemy.x, leader.z - enemy.z) - (Number(enemy.r) || 0);
    return d <= radius;
  }
  /* v90 compOutOfPartyRange — 동료가 리더에서 radius + margin 밖으로 나갔나 (밖이면 리더 곁 합류) */
  function compOutOfPartyRange(actor, leader, opts) {
    opts = opts || {};
    var is3d = opts.units === '3d';
    var radius = (opts.radius !== undefined) ? opts.radius : partyHuntRadius(opts.units, opts.policy);
    var margin = (opts.margin !== undefined) ? opts.margin : (is3d ? PARTY_RANGE_MARGIN_3D : PARTY_RANGE_MARGIN);
    return Math.hypot(actor.x - leader.x, actor.z - leader.z) > radius + margin;
  }
  /* pickCompanionTarget — v90 pickCombatTarget 의 동료 분기(점사 · 각자 사냥 · 범위 밖 · 성녀 제외 · 정예 게이트)
       opts = {
         policy, units:'px'|'3d', radius, margin, assistMaxDist, splitPenalty, forceInRange,
         actor:{x,z}, leader:{x,z,hp,dead,targetUid}, isSaintess / jobKey:'saintess',
         enemies:[{uid,x,z,r,dead,sealed,isElite,eliteOk}]
       }
       반환 { target, source:'assist'|'nearest'|'stay'|'out_of_range', score, penalty } */
  function pickCompanionTarget(opts) {
    opts = opts || {};
    var pol = opts.policy || (S && S.policy) || POL2_DEFAULTS;
    var targetAssist = opts.targetAssist || pol.targetAssist || 'leader';
    var formation = opts.formation || opts.partyFormation || pol.partyFormation || 'wide';
    var is3d = opts.units === '3d';
    var optPol = { targetAssist: targetAssist, partyFormation: formation };
    var radius = (opts.radius !== undefined) ? opts.radius : partyHuntRadius(opts.units, optPol);
    var margin = (opts.margin !== undefined) ? opts.margin : (is3d ? PARTY_RANGE_MARGIN_3D : PARTY_RANGE_MARGIN);
    var assistMax = (opts.assistMaxDist !== undefined) ? opts.assistMaxDist : (is3d ? ASSIST_MAX_DIST_3D : ASSIST_MAX_DIST);
    var penalty = (opts.splitPenalty !== undefined) ? opts.splitPenalty : SPLIT_LEADER_PENALTY;
    var actor = opts.actor || { x: 0, z: 0 };
    var leader = opts.leader || { x: 0, z: 0, hp: 1 };
    var enemies = opts.enemies || [];
    var dist = function (a, b) { return Math.hypot(a.x - b.x, a.z - b.z); };

    /* 1) 파티 사냥 범위 밖으로 나간 동료 → 타겟 없음(리더 곁으로 합류) */
    if (!opts.forceInRange && dist(actor, leader) > radius + margin) return { target: null, source: 'out_of_range', score: null, penalty: 0 };

    var free = targetAssist === 'free';
    var saintess = !!(opts.isSaintess || opts.jobKey === 'saintess');
    var leaderAlive = !leader.dead && !(typeof leader.hp === 'number' && leader.hp <= 0);

    /* 2) 리더 점사 — 리더가 때리는 대상을 같은 대상으로 (성녀 제외 · 봉인 보스 제외 · 320px 이내일 때만) */
    if (!free && !saintess && leaderAlive && leader.targetUid) {
      var lt = null;
      for (var i = 0; i < enemies.length; i++) { if (enemies[i] && enemies[i].uid === leader.targetUid) { lt = enemies[i]; break; } }
      if (lt && !lt.dead && !lt.sealed) {
        var dl = dist(actor, lt) - (Number(lt.r) || 0);
        if (dl <= assistMax) return { target: lt, source: 'assist', score: round3(dl), penalty: 0 };
      }
    }

    /* 3) 가까운 몹 — 파티 사냥 범위 안(리더→몹 거리 - r <= radius) · 정예 게이트(eliteOk) · 각자 사냥이면 리더 대상 +160 */
    var best = null, bestScore = Infinity, bestPen = 0;
    for (var j = 0; j < enemies.length; j++) {
      var m = enemies[j];
      if (!m || m.dead || m.sealed) continue;
      if (m.isElite && m.eliteOk === false) continue;
      if (dist(leader, m) - (Number(m.r) || 0) > radius) continue;
      var d = dist(actor, m) - (Number(m.r) || 0);
      var pen = (free && leader.targetUid && m.uid === leader.targetUid) ? penalty : 0;
      var sc = d + pen;
      if (sc < bestScore) { bestScore = sc; best = m; bestPen = pen; }
    }
    if (best) return { target: best, source: 'nearest', score: round3(bestScore), penalty: bestPen };
    return { target: null, source: 'stay', score: null, penalty: 0 };
  }
  /* [3D 보강] v90 compAssistDeviationPct 근사 — 점사 중 가끔 다른 몹을 치는 자유분방 성향 확률(%) */
  function assistDeviationPct(traitKey) {
    if (!traitKey) return 0;
    if (LOYAL_TRAITS[traitKey]) return 0;
    if (FREE_TRAITS[traitKey]) return 10;
    return 0;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     10. 물약 기준 · 귀환 조건 (v90 updateAutoReturnScroll 9107~9138 · 물약 11080)
     ───────────────────────────────────────────────────────────────────────── */
  function potionThresholds(pol) {
    pol = pol || (S && S.policy) || POL2_DEFAULTS;
    return { hp: Number(pol.potionHpPct) || 0, mp: Number(pol.potionMpPct) || 0 };
  }
  /* 물약 자동 복용 판단: hpPct <= potionHpPct/100 (0=OFF) · mpPct <= potionMpPct/100 (0=OFF) */
  function shouldDrink(ctx) {
    ctx = ctx || {};
    var t = potionThresholds(ctx.policy);
    var hp = t.hp > 0 && typeof ctx.hpPct === 'number' && ctx.hpFull !== true && ctx.hpPct <= t.hp / 100 && (ctx.red === undefined || ctx.red > 0);
    var mp = t.mp > 0 && typeof ctx.mpPct === 'number' && ctx.mpFull !== true && ctx.mpPct <= t.mp / 100 && (ctx.blue === undefined || ctx.blue > 0);
    return { hp: !!hp, mp: !!mp, hpThreshold: t.hp, mpThreshold: t.mp };
  }
  /* 위험 시 자동 귀환 — v90 updateAutoReturnScroll 규칙 그대로 (반환: {return, reason, threshold, ...})
     ctx = { hpPct, compHpPct, hasComp, potTotal, returnScrolls, now, lastPotAt, risk:'balanced'|'safe'|'bold'|'allin',
             traitKey:'coward', invCount, invCap } */
  function evaluateReturn(ctx) {
    ctx = ctx || {};
    var pol = ctx.policy || (S && S.policy) || POL2_DEFAULTS;
    var hpPct = (typeof ctx.hpPct === 'number') ? ctx.hpPct : 1;
    var risk = ctx.risk || 'balanced';
    var traitKey = ctx.traitKey || '';
    var allin = risk === 'allin';
    var thr = (Number(pol.returnHpPct) || 0) / 100;
    if (allin && thr > 0) thr = Math.min(thr, RISK_ALLIN_RETURN_PCT);           /* allin — HP 12% 극한까지 지연 */
    if (traitKey === 'coward' && thr > 0) thr = Math.min(0.5, thr + 0.15);      /* 겁쟁이 — +15%p (상한 50%) */
    var potTotal = (typeof ctx.potTotal === 'number') ? ctx.potTotal : 0;
    var now = nowOf(ctx);
    var lastPotAt = (ctx.lastPotAt === undefined || ctx.lastPotAt === null) ? -99999 : ctx.lastPotAt;
    var noHeal = (now - lastPotAt) > POTION_NOHEAL_MS;
    var base = { return: false, reason: '', threshold: round3(thr), allin: allin, noHealRecently: noHeal };

    /* 가방 여유 귀환 — v90 invReturnFree (2026 자동귀환) */
    var invFree = Number(pol.invReturnFree) || 0;
    if (invFree > 0 && ctx.invCap != null && ctx.invCount != null && ctx.invCount >= ctx.invCap - invFree) {
      base.return = true; base.reason = 'inv_free'; return base;
    }
    /* 동료 위험 긴급 귀환 — COMP_RETREAT_HP_PCT 0.25 */
    if (pol.compRetreat && ctx.hasComp && typeof ctx.compHpPct === 'number' && ctx.compHpPct <= COMP_RETREAT_HP_PCT) {
      base.return = true; base.reason = 'comp_retreat'; return base;
    }
    /* 귀환 주문서 게이트 — v90 updateAutoReturnScroll 첫 줄 `returnScrolls < 1 → return`.
       3D 에는 주문서 개념이 없어 returnScrolls 미지정 = 주문서 있음(스크롤 귀환 가능)으로 본다. */
    var hasScroll = (ctx.returnScrolls === undefined || ctx.returnScrolls === null) ? true : (Number(ctx.returnScrolls) >= 1);
    /* 💀 목숨 걸고 도전 — 물약 완전 바닥 + HP 12% 극한 + 회복 없을 때만 */
    if (allin) {
      if (hasScroll && potTotal <= 0 && hpPct <= RISK_ALLIN_RETURN_PCT && noHeal) { base.return = true; base.reason = 'allin_extreme'; }
      return base;
    }
    if (hasScroll) {
      /* 귀환 트리거 (v90 pol2 returnTrigger) */
      if (pol.returnTrigger === 'hp30' && hpPct <= 0.30 && noHeal) { base.return = true; base.reason = 'trigger_hp30'; return base; }
      if (pol.returnTrigger === 'pot2' && potTotal <= 2 && noHeal && (potTotal <= 0 || hpPct <= 0.35)) { base.return = true; base.reason = 'trigger_pot2'; return base; }
      if (thr <= 0) return base;
      if (hpPct > thr) return base;
      if (potTotal <= 0 || (potTotal <= 1 && noHeal) || (hpPct <= 0.12 && noHeal)) { base.return = true; base.reason = 'hp_low'; return base; }
      return base;
    }
    /* 주문서 없음 — v90 9138 의도: 물약이 바닥나고 '물약 떨어지면 마을 복귀' 정책이면 마을로 */
    if (thr > 0 && hpPct <= thr && potTotal <= 0 && pol.potionRestock) { base.return = true; base.reason = 'restock_no_pot'; return base; }
    return base;
  }
  /* v90 orderedRetreat 중 후퇴 조건(지휘 retreatEngaged) — 몬스터가 N마리 붙으면 후퇴 */
  function retreatNeeded(ctx) {
    ctx = ctx || {};
    var pol = ctx.policy || (S && S.policy) || POL2_DEFAULTS;
    var n = Number(pol.retreatEngaged) || 0;
    var engaged = Number(ctx.engagedCount) || 0;
    return { retreat: n > 0 && engaged >= n, engaged: engaged, limit: n };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     11. 슬롯 1~3번 자동 재사냥 (v90 v77 #32061 · 04s_v77 174~470)
     ───────────────────────────────────────────────────────────────────────── */
  function getRehunt() { return ensure().rehunt; }
  function rehuntSlot(n) { return ensure().rehunt.slots[String(n)] || null; }
  function setRehunt(slot, on, zone) {
    var st = ensure();
    var k = String(slot);
    if (REHUNT_SLOTS.indexOf(k) < 0) return null;
    var cur = st.rehunt.slots[k];
    if (on !== undefined && on !== null) cur.on = normBool(on) === true;
    if (zone !== undefined && zone !== null) {
      var nz = normHuntZoneId(zone);
      cur.zone = (nz === undefined) ? 'auto' : nz;   /* 잘못된 지역 → 'auto'(자동·권장) 안전 복구 */
    }
    persist();
    return { slot: Number(k), on: cur.on, zone: cur.zone };
  }
  function basisLvForCtx(ctx) {
    ctx = ctx || {};
    if (typeof ctx.basisLv === 'number') return ctx.basisLv;
    var st = ensure();
    return zoneBasisLvFor(st.policy, ctx.leaderLv != null ? ctx.leaderLv : 1, ctx.compLv);
  }
  /* v90 v77ResolveRehuntZone — 지정 사냥터(유효·안전지대 아님) → 기본값 → 자동·권장(recommendHuntZone) */
  function resolveRehuntZone(zone, dflt, ctx) {
    ctx = ctx || {};
    var nz = normHuntZoneId(zone);
    if (nz !== 'auto' && nz !== undefined) return { zone: nz, sub: 0, why: '지정' };
    if (dflt && dflt.zone !== undefined && dflt.zone !== null) {
      var dz = normHuntZoneId(dflt.zone);
      if (dz !== 'auto' && dz !== undefined) return { zone: dz, sub: normSub(dflt.sub), why: dflt.why || '지정' };
    }
    var basis = basisLvForCtx(ctx);
    var rz = null;
    var hr = hook('recommendHuntZone');
    if (hr) { try { rz = hr(basis, ctx); } catch (e) { rz = null; } }
    if (!rz) rz = recommendHuntZone(basis, ctx);
    return { zone: rz.zone, sub: rz.sub || 0, why: '자동·권장' };
  }
  function scheduleRehunt(slotNo, reason, ctx) {
    var st = ensure();
    ctx = ctx || {};
    var k = String(slotNo);
    var cfg = st.rehunt.slots[k];
    if (!cfg || !cfg.on) return null;
    var t = resolveRehuntZone(cfg.zone, null, ctx);
    var now = nowOf(ctx);
    st.pendingRehunt = { slot: Number(k), at: now + REHUNT_DELAY_MS, zone: t.zone, sub: t.sub, why: t.why, reason: reason || '' };
    persist();
    var zn = zoneMarkName(t.zone);
    var ht = hook('toast'); if (ht) { try { ht(k + '번 슬롯 자동 재사냥 ON — HP 회복 후 ' + zn + ' 복귀 대기'); } catch (e) {} }
    var hl = hook('log'); if (hl) { try { hl('[자동 재사냥]', k + '번 슬롯 자동 재사냥 예약 — ' + Math.round(REHUNT_DELAY_MS / 1000) + '초·HP 회복 후 ' + zn + ' (' + t.why + ')', 'sys'); } catch (e) {} }
    return st.pendingRehunt;
  }
  function tryDeployBench(slotNo, ctx) {
    var fn = (ctx && typeof ctx.deployBench === 'function') ? ctx.deployBench : hook('deployBench');
    if (typeof fn !== 'function') return { ok: false, reason: 'no_hook' };
    try {
      var r = fn(Number(slotNo), ctx);
      if (r && r.ok) return { ok: true, name: String(r.name || ''), slot: r.slot || '', via: r.via || '' };
      return { ok: false, reason: (r && r.reason) || 'none' };
    } catch (e) { return { ok: false, reason: 'error' }; }
  }
  /* v90 v77DoRehunt — 3번 ON + 파티원 빈 자리면 대기석 1순위 투입(3번 지정 사냥터 우선) → 복귀 + AUTO ON */
  function doRehunt(p, ctx) {
    var st = ensure();
    ctx = ctx || {};
    p = p || {};
    var zi = normHuntZoneId(p.zone);
    var sub = normSub(p.sub);
    if (zi === 'auto' || zi === undefined) { zi = defaultHuntZoneId(); sub = 0; }
    var deployed = null;
    var cfg3 = st.rehunt.slots['3'];
    if (cfg3 && cfg3.on && !ctx.hasComp) {
      var dep = tryDeployBench(3, ctx);
      if (dep && dep.ok) {
        deployed = dep;
        st.stats.autoDeploys = (st.stats.autoDeploys || 0) + 1;
        var ht0 = hook('toast'); if (ht0) { try { ht0('3번 슬롯 자동 재사냥 — 대기석 1순위 ' + dep.name + ' 자동 투입!'); } catch (e) {} }
        var hl0 = hook('log'); if (hl0) { try { hl0('[자동 재사냥]', '3번 슬롯 자동 재사냥 — 대기석 1순위 ' + dep.name + ' 자동 투입', 'sys'); } catch (e) {} }
        if (cfg3.zone && cfg3.zone !== 'auto') {
          var t3 = resolveRehuntZone(cfg3.zone, null, ctx);
          zi = t3.zone; sub = t3.sub;
        }
      }
    }
    st.stats.rehunts = (st.stats.rehunts || 0) + 1;
    st.stats.lastRehunt = { slot: Number(p.slot) || 1, zone: zi, sub: sub, why: String(p.why || ''), at: nowOf(ctx) };
    persist();
    var zn = zoneMarkName(zi);
    var sayLine = '다시 간다! ' + zoneName(zi) + '으로 복귀!';
    var ht = hook('toast'); if (ht) { try { ht((p.slot || 1) + '번 슬롯 자동 재사냥 — ' + zn + '으로 복귀 · AUTO ON'); } catch (e) {} }
    var hl = hook('log'); if (hl) { try { hl('[자동 재사냥]', (p.slot || 1) + '번 슬롯 — ' + zn + ' 자동 복귀 + AUTO ON (' + (p.why || '') + ')', 'sys'); } catch (e) {} }
    var sy = hook('say'); if (sy) { try { sy(sayLine, 'excited'); } catch (e) {} }
    return { ok: true, action: 'rehunt', slot: Number(p.slot) || 1, zone: zi, sub: sub, autoOn: true, deployed: deployed, why: p.why || '', reason: p.reason || '', sayLine: sayLine };
  }
  /* v90 v77RehuntTick (200ms 틱) — 마을 대기 중 실제 시각 기준 · HP 50% 이상 · 오버레이 없음 → 복귀 */
  function tickRehunt(ctx) {
    var st = ensure();
    ctx = ctx || {};
    var p = st.pendingRehunt;
    if (!p) return { action: 'none' };
    if (ctx.started === false || ctx.dead) return { action: 'wait', why: 'not_live' };
    if (ctx.onField === true) { st.pendingRehunt = null; persist(); return { action: 'cancel', why: 'left_base' }; }   /* 수동으로 떠났으면 취소 */
    if (nowOf(ctx) < p.at) return { action: 'wait', why: 'time' };
    if (typeof ctx.hpPct === 'number' && ctx.hpPct < REHUNT_HP_READY) return { action: 'wait', why: 'hp' };
    if (ctx.overlay) return { action: 'wait', why: 'overlay' };
    st.pendingRehunt = null;
    return doRehunt(p, ctx);
  }
  /* 리더 사망 귀환 (v90 v76 reviveHero AUTO OFF + v77 1번 슬롯 예약)
       ctx = { wasInField:true, leaderLv, compLv, risk, traitKey } */
  function onLeaderDown(ctx) {
    var st = ensure();
    ctx = ctx || {};
    var now = nowOf(ctx);
    var out = { autoOff: false, pending: null, toasts: [], logs: [], at: now };
    if (ctx.wasInField !== false) {
      /* v76 #32053 — 사망 귀환 시 AUTO OFF 기본 안전 */
      if (st.policy.autoHunt !== false) {
        st.policy.autoHunt = false; st.stats.deathAutoOff = (st.stats.deathAutoOff || 0) + 1; out.autoOff = true;
        out.toasts.push('AUTO OFF — 마을에서 대기');
        out.logs.push('[AUTO] AUTO OFF (사망 귀환)');
      }
      /* v77 1번 슬롯 ON 이면 HP 회복 + 3초 뒤 자동 재사냥 예약 */
      var cfg1 = st.rehunt.slots['1'];
      if (cfg1 && cfg1.on) {
        out.pending = scheduleRehunt(1, 'death', ctx);
      } else { st.pendingRehunt = null; }
    }
    persist();
    var ht = hook('toast'); out.toasts.forEach(function (t) { if (ht) { try { ht(t); } catch (e) {} } });
    var hl = hook('log'); out.logs.forEach(function (l) { if (hl) { try { hl('[AUTO]', l, 'sys'); } catch (e) {} } });
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     12. 동료 사망 시 행동 2가지 (v90 v83 ⑨ #33297 · 04y_v83 672~765)
           return : 마을 귀환 → 회복·부활 후 지정 사냥터 재출발 (pendingCompReturn)
           solo   : 혼자 현재 사냥터에서 계속
         + 2번 슬롯 자동 재사냥 (v77) : 파티원 전몰 시 대기석 자동 재출격 + 2번 지정 사냥터
     ───────────────────────────────────────────────────────────────────────── */
  function compDeathMode() { return ensure().compDeath; }
  function setCompDeath(mode) {
    var st = ensure();
    if (COMP_DEATH_MODES.indexOf(mode) < 0) return { ok: false, reason: 'invalid', mode: st.compDeath };
    st.compDeath = mode; persist();
    return { ok: true, mode: mode };
  }
  /* ctx = { prevZone, prevSub, prevBoss, curZone, hasComp:false, leaderLv, compLv, risk, traitKey } */
  function onCompanionDown(ctx) {
    var st = ensure();
    ctx = ctx || {};
    var now = nowOf(ctx);
    var out = { mode: st.compDeath, action: 'solo', deployed: null, pending: null, zone: null, sub: 0, toasts: [], logs: [], at: now };
    var cfg2 = st.rehunt.slots['2'];
    var slot2on = !!(cfg2 && cfg2.on);
    if (st.compDeath === 'solo') {
      st.pendingCompReturn = null;
      if (slot2on) {
        var r = tryDeployBench(2, ctx);
        if (r && r.ok) {
          out.deployed = r; out.action = 'redeploy';
          st.stats.autoRedeploys = (st.stats.autoRedeploys || 0) + 1;
          out.toasts.push('2번 슬롯 자동 재사냥 — 대기석 ' + r.name + ' 자동 재출격!');
          out.logs.push('[자동 재사냥] 2번 슬롯 자동 재사냥 — 대기석 ' + r.name + ' 자동 재출격');
          if (cfg2.zone && cfg2.zone !== 'auto') {
            var t2 = resolveRehuntZone(cfg2.zone, null, ctx);
            if (ctx.curZone === undefined || String(t2.zone) !== String(ctx.curZone)) { out.zone = t2.zone; out.sub = t2.sub; out.action = 'redeploy_travel'; }
          }
        } else {
          st.stats.autoSolo = (st.stats.autoSolo || 0) + 1; out.action = 'solo';
          out.toasts.push('2번 슬롯 자동 재사냥 — 대기 동료 없음, 혼자 사냥 계속');
          out.logs.push('[자동 재사냥] 2번 슬롯 자동 재사냥 — 대기 동료 없음 · 혼자 사냥 계속');
        }
      } else {
        out.toasts.push('동료가 쓰러졌습니다 — 혼자 사냥 계속');
        out.logs.push('[동료] 동료가 쓰러졌습니다 — 혼자 사냥 계속');
      }
    } else {
      /* return — 마을 귀환 후 회복·부활 → 3.2초 뒤 지정 사냥터 재출발 예약 */
      out.action = 'village_return';
      var pz = (ctx.prevZone !== undefined && ctx.prevZone !== null && isHuntZone(ctx.prevZone)) ? normHuntZoneId(ctx.prevZone)
        : ((ctx.curZone !== undefined && ctx.curZone !== null && isHuntZone(ctx.curZone)) ? normHuntZoneId(ctx.curZone) : defaultHuntZoneId());
      st.pendingCompReturn = { zone: pz, sub: normSub(ctx.prevSub), boss: !!ctx.prevBoss, at: now + COMP_RETURN_DELAY_MS, tries: 0 };
      out.pending = st.pendingCompReturn;
      out.toasts.push('동료가 쓰러졌습니다 — 마을로 귀환해 회복한 뒤 다시 출발합니다');
      out.logs.push('[동료] 동료가 쓰러졌습니다 — 마을 귀환 후 복귀 예약');
      /* v83: 귀환 모드에서도 대기석 자동 투입을 한 번 시도 */
      var rd = tryDeployBench(2, ctx);
      if (rd && rd.ok) { out.deployed = rd; st.stats.autoDeploys = (st.stats.autoDeploys || 0) + 1; }
    }
    persist();
    var ht = hook('toast'); out.toasts.forEach(function (t) { if (ht) { try { ht(t); } catch (e) {} } });
    var hl = hook('log'); out.logs.forEach(function (l) { if (hl) { try { hl('[동료]', l, 'sys'); } catch (e) {} } });
    return out;
  }
  /* v90 v83CompRehuntTick (600ms 틱) — 마을(base)에 있고 · 오버레이 없음 · HP 55% 이상 → 복귀 */
  function tickCompReturn(ctx) {
    var st = ensure();
    ctx = ctx || {};
    var pr = st.pendingCompReturn; if (!pr) return { action: 'none' };
    var now = nowOf(ctx);
    if (now < pr.at) return { action: 'wait', why: 'time' };
    pr.tries = (pr.tries || 0) + 1;
    if (pr.tries > COMP_RETURN_MAX_TRIES) { st.pendingCompReturn = null; persist(); return { action: 'cancel', why: 'max_tries' }; }
    if (ctx.started === false) return { action: 'wait', why: 'not_live' };
    if (ctx.overlay || ctx.deathOpen) return { action: 'wait', why: 'overlay' };
    if (ctx.onField === true) return { action: 'wait', why: 'not_in_base' };   /* v90: zone.cur !== 0 → 아직 귀환 안 함 */
    if (typeof ctx.hpPct === 'number' && ctx.hpPct < COMP_RETURN_HP_READY) return { action: 'wait', why: 'hp' };
    st.pendingCompReturn = null;
    return doRehunt({ slot: 1, zone: pr.zone, sub: pr.sub, why: '동료 사망 후 복귀', reason: 'comp_death' }, ctx);
  }

  /* ─────────────────────────────────────────────────────────────────────────
     13. 첫 출발 세팅 (v90 v77 #32069 — 새 게임 시작 시 지휘 창 1회 자동 오픈)
     ───────────────────────────────────────────────────────────────────────── */
  function needsOnboard() { return !ensure().onboard.done; }
  function openOnboard() { var st = ensure(); st.onboard.open = true; persist(); return st.onboard; }
  function closeOnboard() { var st = ensure(); st.onboard.open = false; persist(); return st.onboard; }
  function applyOnboard(opts) {
    var st = ensure();
    opts = opts || {};
    var risk = (RISK_MODE_KEYS.indexOf(opts.risk) >= 0) ? opts.risk : 'balanced';
    var nz = normHuntZoneId(opts.zone);
    var zone = (nz === undefined) ? 'auto' : nz;
    st.rehunt.slots['1'] = { on: !!opts.rehunt, zone: zone };
    st.policy.autoHunt = (opts.autoOn !== false);
    st.onboard.done = true; st.onboard.open = false; st.onboard.risk = risk; st.onboard.zone = zone; st.onboard.rehunt = !!opts.rehunt;
    persist();
    var sr = hook('setRisk'); if (sr) { try { sr(risk); } catch (e) {} }
    var toastText = '첫 출발 세팅 적용 — 자동 재사냥 ' + (opts.rehunt ? 'ON' : 'OFF') + ' · ' + LABELS.risk[risk] + ' · ' + rehuntZoneLabel(zone);
    var ht = hook('toast'); if (ht) { try { ht(toastText); } catch (e) {} }
    var hl = hook('log'); if (hl) { try { hl('[지휘]', '첫 출발 세팅 — 자동 재사냥 ' + (opts.rehunt ? 'ON' : 'OFF') + ' · ' + risk + ' · ' + rehuntZoneLabel(zone), 'sys'); } catch (e) {} }
    return { ok: true, slot1: clone(st.rehunt.slots['1']), zone: zone, risk: risk, autoOn: st.policy.autoHunt, toast: toastText };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     14. 패널 렌더용 옵션 목록 (v5.5 지휘 패널이 그대로 순회)
     ───────────────────────────────────────────────────────────────────────── */
  var OPTION_VALUES = {
    targetAssist: ['leader', 'free'],
    partyFormation: ['narrow', 'wide'],
    partyExpSplit: ['contrib', 'even', 'leader70', 'comp70'],
    zoneLvBasis: ['leader', 'avg', 'min'],
    potionHp: [0, 30, 40, 50, 55, 70],
    potionMp: [0, 30, 50, 55, 70],
    returnHp: [0, 20, 30, 40],
    returnTrigger: ['potion0', 'hp30', 'pot2'],
    retreatEngaged: [0, 2, 3, 4],
    potionBuyCap: [10, 30, 50, 100, 999],
    invReturnFree: [0, 3, 5, 10],
    zoneMinPotions: ['auto', 0, 3, 5, 8, 12],
    zoneLvMargin: ['auto', -2, 0, 2, 5, 99],
    compDeath: ['return', 'solo'],
    compRetreat: [true, false],
    potionRestock: [true, false],
    autoHunt: [true, false]
  };
  function optionsFor(kind) {
    var vals = OPTION_VALUES[kind] || [];
    var lab = (vals.length && typeof vals[0] === 'boolean') ? LABELS.bool : (LABELS[kind] || LABELS[KIND_TO_KEY[kind]] || {});
    return vals.map(function (v) { return { value: v, label: (lab[v] !== undefined ? lab[v] : String(v)) }; });
  }
  /* 현재 값 (패널 버튼 is-on 판정용) */
  function valueOf(kind) {
    var st = ensure();
    if (kind === 'compDeath') return st.compDeath;
    var key = KIND_TO_KEY[kind];
    return key ? st.policy[key] : undefined;
  }
  /* 패널용 요약 문장 (v90 policyPickHtml say* 문구 — 이모지 없이) */
  function summary() {
    var st = ensure(), p = st.policy;
    var eb = partyExpSplitMode(p);
    var sayExpSplit = eb === 'even' ? '공격량과 상관없이 리더·파티원 50 : 50 균등 분배합니다.'
      : eb === 'leader70' ? '무조건 리더 70% · 파티원 30% — 리더 몰빵용(리더 육성)입니다.'
        : eb === 'comp70' ? '무조건 리더 30% · 파티원 70% — 파티원 육성용입니다.'
          : '몬스터 경험치를 리더·파티원이 입힌 공격량(기여도) 비율로 분배합니다 — 소환수·분신이 넣은 피해는 주인 몫!';
    return {
      autoMode: autoMode(),
      autoLabel: autoLabel(),
      targetAssist: LABELS.targetAssist[p.targetAssist === 'free' ? 'free' : 'leader'],
      partyFormation: LABELS.partyFormation[partyFormation(p)],
      partyRangePx: partyHuntRangePx(p),
      partyRange3D: partyHuntRadius('3d', p),
      partyExpSplit: LABELS.partyExpSplit[eb],
      partyExpSplitNote: sayExpSplit,
      zoneLvBasis: POL2_ZONE_BASIS_LABELS[zoneBasisKey(p)],
      potionHp: p.potionHpPct > 0 ? ('HP ' + p.potionHpPct + '% 이하') : 'OFF',
      potionMp: p.potionMpPct > 0 ? ('MP ' + p.potionMpPct + '% 이하') : 'OFF',
      returnHp: p.returnHpPct > 0 ? ('HP ' + p.returnHpPct + '%') : '안 함',
      returnTrigger: LABELS.returnTrigger[p.returnTrigger],
      compDeath: LABELS.compDeath[st.compDeath],
      rehunt: clone(st.rehunt.slots)
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     15. 내보내기
     ───────────────────────────────────────────────────────────────────────── */
  return {
    VERSION: VERSION, SCHEMA: SCHEMA, STORAGE_KEY: STORAGE_KEY,
    configure: configure, resetConfig: resetConfig,
    POL2_DEFAULTS: POL2_DEFAULTS, OPTION_VALUES: OPTION_VALUES, LABELS: LABELS,
    POL2_TARGET_ASSIST_LABELS: POL2_TARGET_ASSIST_LABELS, POL2_PARTY_FORMATION_LABELS: POL2_PARTY_FORMATION_LABELS,
    POL2_EXP_SPLIT_LABELS: POL2_EXP_SPLIT_LABELS, POL2_ZONE_BASIS_LABELS: POL2_ZONE_BASIS_LABELS,
    POL2_POTION_CAP_LABELS: POL2_POTION_CAP_LABELS, POL2_SAINT_COND_LABELS: POL2_SAINT_COND_LABELS,
    RISK_MODE_KEYS: RISK_MODE_KEYS, RISK_MODE_LABELS_V90: RISK_MODE_LABELS_V90,
    PARTY_HUNT_RADIUS: PARTY_HUNT_RADIUS, PARTY_HUNT_RADIUS_3D: PARTY_HUNT_RADIUS_3D,
    ASSIST_MAX_DIST: ASSIST_MAX_DIST, ASSIST_MAX_DIST_3D: ASSIST_MAX_DIST_3D,
    PARTY_RANGE_MARGIN: PARTY_RANGE_MARGIN, PARTY_RANGE_MARGIN_3D: PARTY_RANGE_MARGIN_3D, SPLIT_LEADER_PENALTY: SPLIT_LEADER_PENALTY,
    REHUNT_DELAY_MS: REHUNT_DELAY_MS, REHUNT_HP_READY: REHUNT_HP_READY, REHUNT_SLOTS: REHUNT_SLOTS, REHUNT_ZONES_V90: REHUNT_ZONES_V90,
    COMP_RETURN_DELAY_MS: COMP_RETURN_DELAY_MS, COMP_RETURN_HP_READY: COMP_RETURN_HP_READY, COMP_RETURN_MAX_TRIES: COMP_RETURN_MAX_TRIES,
    COMP_RETREAT_HP_PCT: COMP_RETREAT_HP_PCT, RISK_ALLIN_LV_MARGIN: RISK_ALLIN_LV_MARGIN, RISK_ALLIN_RETURN_PCT: RISK_ALLIN_RETURN_PCT,
    POTION_NOHEAL_MS: POTION_NOHEAL_MS, V90_HUNT_ORDER: V90_HUNT_ORDER, V90_ZONES: V90_ZONES, ZONES_3D: ZONES_3D,
    PERS_GROUP: PERS_GROUP, TONE_PREFIX: TONE_PREFIX, KIND_TO_KEY: KIND_TO_KEY,

    /* 저장 */
    load: load, save: save, reset: reset, removeStored: removeStored, serialize: serialize, deserialize: deserialize, sanitize: sanitize,
    defaults: defaults, state: state, snapshot: snapshot, policy: policy,
    /* AUTO */
    autoMode: autoMode, autoLabel: autoLabel, cycleAuto: cycleAuto, syncHostAuto: syncHostAuto, syncFromHost: syncFromHost,
    /* 지시 */
    applyDirective: applyDirective, delegateTrait: delegateTrait, reactionFor: reactionFor, directiveReaction: reactionCore, traitPrefix: traitPrefix,
    /* 레벨 기준 */
    zoneBasisKey: zoneBasisKey, zoneBasisLv: zoneBasisLv, zoneBasisLvFor: zoneBasisLvFor, effLvMargin: effLvMargin,
    recommendHuntZone: recommendHuntZone, basisInfo: basisInfo, isHuntZone: isHuntZone, zoneDefOf: zoneDefOf, zoneName: zoneName, zoneMarkName: zoneMarkName,
    /* 경험치 분배 */
    partyExpSplitMode: partyExpSplitMode, partyExpShares: partyExpShares, splitExp: splitExp,
    /* 범위 · 타겟 */
    partyFormation: partyFormation, partyHuntRangePx: partyHuntRangePx, partyHuntRadius: partyHuntRadius, partySplitHunt: partySplitHunt,
    compHuntRangeOk: compHuntRangeOk, compOutOfPartyRange: compOutOfPartyRange, pickCompanionTarget: pickCompanionTarget, assistDeviationPct: assistDeviationPct,
    /* 물약 · 귀환 */
    potionThresholds: potionThresholds, shouldDrink: shouldDrink, evaluateReturn: evaluateReturn, retreatNeeded: retreatNeeded,
    /* 자동 재사냥 */
    getRehunt: getRehunt, rehuntSlot: rehuntSlot, setRehunt: setRehunt, rehuntZoneLabel: rehuntZoneLabel,
    resolveRehuntZone: resolveRehuntZone, scheduleRehunt: scheduleRehunt, tickRehunt: tickRehunt, doRehunt: doRehunt, onLeaderDown: onLeaderDown,
    /* 동료 사망 */
    compDeathMode: compDeathMode, setCompDeath: setCompDeath, onCompanionDown: onCompanionDown, tickCompReturn: tickCompReturn,
    /* 첫 출발 세팅 */
    needsOnboard: needsOnboard, openOnboard: openOnboard, closeOnboard: closeOnboard, applyOnboard: applyOnboard,
    /* 패널 도우미 */
    optionsFor: optionsFor, valueOf: valueOf, summary: summary
  };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = Jiu3dCommand;
