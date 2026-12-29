/* ============================================================================
   《JIU ONLINE》 3D (jiu3d_v5_save) - v5.6.3 관계망 110종(102 + 히든 8) 5등급 + 10개 누적 도감(상한 HP +20) + 호적수 3회+ 승격
   jiu3d_rel_grades_102.js  |  VERSION 1.0.0-v563  |  의존성 0 (브라우저 / quickjs)

   ■ 근거
     · 확정 등급표 : work/aden-idle-rpg/REL_GRADES_102.md (최신본 · 110종)
       일반 55 (50.0%) / 매직 33 (30.0%) / 희귀 13 (11.8%) / 영웅 6 (5.5%) / 전설 3 (2.7%) = 110종
       (#58338 · #58363 · #58376 · #58402 · #58416 · #58424 · #58685 · #58688)
     · 최종 보너스 표 : #58449 · #58460 (영웅 공 +1 · 전설 복합 · 운명 공동체 공 +2)
     · 결투 관계 승격 : 2503 · #58288 (1~2회 = 견제 대상, 3회+ = 호적수)
     · 도감 누적 보너스 / 중첩 확정 : #58607 · #58756 (전체 관계 누적 10개마다 HP +1, 상한 HP +20 · 동일 듀오 중첩 허용)
     · 비공개 원칙 : #58625 · #58661 (미발견 관계 ??? 히든 · 해금/승격 조건 문자열 UI 노출 금지)
     · 리더 적용 제외 : #58703~#58720 (리더는 개별 관계 보너스 0, 도감 HP +1×N 만 적용)
     · 기존 102종 이름 : work/jiu-3d-test-ghpages/assets/jiu_v54_data.js (JIU_V54.rel100, 102종) 과 100% 일치
       + 신규 히든 8종 : 새벽의 망치꾼 · 빈 병의 맹세 · 길 잃은 형제 · 빗속의 우산 (일반) /
                         피 묻은 물약 · 모닥불의 속삭임 (매직) / 거울 너머의 나 (희귀) / 불사조의 증인 (영웅)

   ■ 등급별 개별 보너스 (관계 1개 = 쌍 x 관계 종류 1개)
     · 일반 (common,  55종, 50.0%) : 개별 스탯 0
     · 매직 (uncommon, 33종, 30.0%) : HP +2 또는 MP +1
     · 희귀 (rare,    13종, 11.8%) : 방 -1AC (defAdd +1) 또는 명중 +1 (hitAdd +1)
     · 영웅 (epic,     6종,  5.5%) : 공 +1 (atkAdd +1)
     · 전설 (legend,   3종,  2.7%) : 세계수의 목격자(공 +1 · 방 -1AC) / 영혼의 단짝(공 +1 · 마방 +1) /
                                    운명 공동체(공 +2)

   ■ 도감 컬렉션 (#58607 · #58756 확정 — 동일 듀오 관계 여러 개 중첩 허용 · 전체 관계 누적 10개마다 HP +1, 상한 HP +20)
     · 전체 관계 누적 수 totalRelations = save.relCodex.relations 엔트리 수 (쌍 x 종류, 중첩 포함)
     · 보너스 : HP = Math.min(200, Math.floor(totalRelations / 5) * 5)
       10개 = HP +1 · 20개 = HP +2 · 30개 = HP +3 ... 200개 = HP +20 (상한, 20단계) · 200개 초과도 HP +20 유지

   ■ 적용 대상 (#58703~#58720 확정)
     · 일반 동료 / 파티원 : 개별 관계 보너스(매직~전설) + 도감 컬렉션 보너스 전부 적용.
     · 리더(불사 · 마스터의 축복) : 개별 관계 보너스 0, 도감 컬렉션 HP +1×N 만 적용.
       -> calcUnitRelBonus(save, uid, relations, charName, opt) 사용 (리더 판별은 CONFIG.leaderId = 'karina').

   ■ 비공개 원칙 (#58625 · #58661 — 성향 비공개 원칙과 동일)
     · 관계 해금/승격 조건 문자열(condText)은 게임 UI 에 절대 노출 금지 -> '???'. 실제 달성 시에만 공개.
     · 신규 히든 8종 : 미발성 시 publicEntry 가 이름·등급·모드를 '???' 로 가리고, 달성 시에만 공개.
     · duelResultFor / recordDuel 반환에도 승격까지 남은 횟수 같은 조건 힌트를 넣지 않는다.

   ■ 보너스 적용 키 (호스트 recalcComp 의 성향 mods 와 동일한 이름)
     · atkAdd(공) · hpAdd(HP) · mpAdd(MP) · defAdd(방, +1 = AC -1) · hitAdd(명중) · mrAdd(마방)

   ■ 저장 (v5.2 이후 규칙 - 새 저장 키 0)
     · 호스트의 jiu3d_v5_save 객체 안에 save.relCodex 서브 객체 하나만 붙는다.
     · { v: 1, relations: { 'a||b::친구': epochMs, ... }, duels: { 'a||b': { n, at } }, updatedAt }
     · 초기화 : var st = Jiu3dRelGrades.ensureState(save);
     · 동기화 : Jiu3dRelGrades.syncRelations(save, P.relationsAll(save), { withScores: true, minScore: P.REL_FORM_AT });
     · 결투   : Jiu3dRelGrades.recordDuel(save, idA, idB) -> { count, kind, promoted, ... }

   ■ 금지 준수 : 유니코드 이모지 0, 유료 호출 0, work/jiu-3d-test-ghpages/ 수정 0, 기존 v5.6.2 파일 수정 0.
   ============================================================================ */
var Jiu3dRelGrades = (function () {
  'use strict';

  var VERSION = '1.0.0-v563';
  var SCHEMA = 'jiu3d_rel_grades_v563';
  var SUBKEY = 'relCodex';

  /* ─────────────────────────────────────────────────────────────────────────
     0. 설정 (호스트가 configure 로 주입 - 전부 선택)
     ───────────────────────────────────────────────────────────────────────── */
  var CONFIG = {
    now: null,          /* function(){ return ms } (없으면 Date.now) */
    leaderId: 'karina', /* 리더 슬롯 id (호스트 관례 'karina') - #58703 */
    isLeaderFn: null,   /* function(save, uid) -> bool (선택 · 있으면 우선) */
    hooks: {}           /* onRegister(res, save) · onMilestone(tier, save) · onDuelPromote(res, save) · applyRelation(save, a, b, kind, res) */
  };
  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = (typeof cfg.now === 'function') ? cfg.now : null;
    if (cfg.leaderId !== undefined) CONFIG.leaderId = (cfg.leaderId == null) ? '' : String(cfg.leaderId);
    if (cfg.isLeaderFn !== undefined) CONFIG.isLeaderFn = (typeof cfg.isLeaderFn === 'function') ? cfg.isLeaderFn : null;
    if (cfg.hooks) {
      for (var k in cfg.hooks) if (has(cfg.hooks, k)) CONFIG.hooks[k] = cfg.hooks[k];
    }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.leaderId = 'karina'; CONFIG.isLeaderFn = null; CONFIG.hooks = {};
  }
  function hook(name) {
    var h = CONFIG.hooks && CONFIG.hooks[name];
    return (typeof h === 'function') ? h : null;
  }
  function callHook(name, a, b) {
    var h = hook(name);
    if (!h) return;
    try { h(a, b); } catch (e) {}
  }
  function nowMs(opt) {
    if (opt && typeof opt.now === 'number' && isFinite(opt.now)) return opt.now;
    if (CONFIG.now) return Number(CONFIG.now());
    return Date.now();
  }

  /* ─────────────────────────────────────────────────────────────────────────
     1. 공통 유틸
     ───────────────────────────────────────────────────────────────────────── */
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function isObj(x) { return !!x && typeof x === 'object' && !Array.isArray(x); }
  function sign(n) { return (n > 0 ? '+' : '') + n; }
  function clone(o) {
    if (o == null || typeof o !== 'object') return o;
    var out = Array.isArray(o) ? [] : {};
    for (var k in o) if (has(o, k)) out[k] = clone(o[k]);
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     2. 5등급 표 (호스트 GRADES 컬러 통일 : common/uncommon/rare/epic/legend)
     ───────────────────────────────────────────────────────────────────────── */
  var GRADE_ORDER = ['common', 'uncommon', 'rare', 'epic', 'legend'];
  var GRADES = {
    common:   { key: 'common',   name: '일반', rank: 0, color: '#cfd6e2', hex: 0xcfd6e2, pct: 50,   count: 55, rule: '개별 스탯 0 · 관계 10개 누적마다 HP +1' },
    uncommon: { key: 'uncommon', name: '매직', rank: 1, color: '#5fe08a', hex: 0x5fe08a, pct: 30,   count: 33, rule: 'HP +2 또는 MP +1' },
    rare:     { key: 'rare',     name: '희귀', rank: 2, color: '#4aa2ff', hex: 0x4aa2ff, pct: 11.8, count: 13, rule: '방 -1AC 또는 명중 +1' },
    epic:     { key: 'epic',     name: '영웅', rank: 3, color: '#ff4d57', hex: 0xff4d57, pct: 5.5,  count: 6,  rule: '공 +1' },
    legend:   { key: 'legend',   name: '전설', rank: 4, color: '#c07cff', hex: 0xc07cff, pct: 2.7,  count: 3,  rule: '공 +1 · 방 -1AC / 공 +1 · 마방 +1 / 공 +2' }
  };
  var STAT_KEYS = ['atkAdd', 'hpAdd', 'mpAdd', 'defAdd', 'hitAdd', 'mrAdd'];

  /* ─────────────────────────────────────────────────────────────────────────
     3. 110종 등급 분류 (REL_GRADES_102.md 최신본 그대로 · 이름 100% 일치)
     ───────────────────────────────────────────────────────────────────────── */
  var KINDS_BY_GRADE = {
    common: [
      "친구",
      "경계대상",
      "동경",
      "빚진 사이",
      "짝사랑",
      "질투 상대",
      "거래 파트너",
      "술친구",
      "앙앙대는 견원지간",
      "관찰 대상",
      "무관심한 동행",
      "약점 알고 있는 사이",
      "냉전",
      "불신",
      "책임 떠넘긴 사이",
      "오해 쌓인 사이",
      "험담 상대",
      "견제 대상",
      "묵시적 적",
      "자존심 싸움",
      "빚 떼인 사이",
      "밀고 의심",
      "호감",
      "설렘",
      "밀고 당기기",
      "짝사랑의 그림자",
      "고백 망설이는 사이",
      "어긋난 마음",
      "기다리는 사이",
      "마음에 걸리는 사람",
      "말동무",
      "길동무",
      "훈련 파트너",
      "책 읽는 사이",
      "고향 사람",
      "편한 사이",
      "격려하는 사이",
      "밥친구",
      "내기 상대",
      "잔소리꾼",
      "단순 콤비",
      "사고 치는 콤비",
      "돈 빌린 사이",
      "물건 뺏긴 기억",
      "이름 자꾸 헷갈리는 사이",
      "잠버릇 아는 사이",
      "장난치는 사이",
      "악연",
      "인정",
      "선두 경쟁자",
      "헤어진 연인",
      "새벽의 망치꾼",
      "빈 병의 맹세",
      "길 잃은 형제",
      "빗속의 우산"
    ],
    uncommon: [
      "죽마고우",
      "전우",
      "사제",
      "라이벌",
      "보호 대상",
      "호위",
      "애인",
      "연인",
      "원수",
      "앙숙",
      "소꿉친구",
      "비밀 공유자",
      "후견인",
      "전선 동지",
      "방패막이",
      "검을 겨눈 기억",
      "살려 둔 적",
      "구조 약속",
      "원한",
      "든든한 선배",
      "믿음직한 후배",
      "같은 성좌 의리",
      "속정 깊은 사이",
      "존경하는 사람",
      "가르침 준 사이",
      "기대는 사이",
      "같은 꿈을 꾸는 사이",
      "유적의 증인",
      "저주 나눈 사이",
      "오래된 연인",
      "첫사랑",
      "피 묻은 물약",
      "모닥불의 속삭임"
    ],
    rare: [
      "의형제",
      "애증",
      "배신자",
      "사선 생존자",
      "포위 돌파 동지",
      "피로 맺은 화해",
      "마지막 증인",
      "복수의 맹세",
      "철천지",
      "기억 공유자",
      "호적수",
      "등 맡긴 사이",
      "거울 너머의 나"
    ],
    epic: [
      "생명의 은인",
      "구원자",
      "목숨 건 약속",
      "별자리의 인연",
      "불구대천",
      "불사조의 증인"
    ],
    legend: [
      "영혼의 단짝",
      "운명 공동체",
      "세계수의 목격자"
    ]
  };

  /* 신규 히든 8종 (#58685 · #58688) : 미발견 시 ??? 히든 도감 */
  var HIDDEN_KINDS = [
    "새벽의 망치꾼",
    "빈 병의 맹세",
    "길 잃은 형제",
    "빗속의 우산",
    "피 묻은 물약",
    "모닥불의 속삭임",
    "거울 너머의 나",
    "불사조의 증인"
  ];
  var HIDDEN_KIND_MAP = {};
  for (var _hi = 0; _hi < HIDDEN_KINDS.length; _hi++) HIDDEN_KIND_MAP[HIDDEN_KINDS[_hi]] = true;
  var BASE_KIND_COUNT = 102;

  /* 등급별 개별 보너스 (일반은 개별 스탯 0 -> 표에 없음) */
  var MODS_BY_KIND = {
    "죽마고우": { hpAdd: 2 },
    "전우": { hpAdd: 2 },
    "라이벌": { hpAdd: 2 },
    "보호 대상": { hpAdd: 2 },
    "호위": { hpAdd: 2 },
    "원수": { hpAdd: 2 },
    "앙숙": { hpAdd: 2 },
    "소꿉친구": { hpAdd: 2 },
    "전선 동지": { hpAdd: 2 },
    "방패막이": { hpAdd: 2 },
    "검을 겨눈 기억": { hpAdd: 2 },
    "살려 둔 적": { hpAdd: 2 },
    "구조 약속": { hpAdd: 2 },
    "원한": { hpAdd: 2 },
    "든든한 선배": { hpAdd: 2 },
    "믿음직한 후배": { hpAdd: 2 },
    "피 묻은 물약": { hpAdd: 2 },
    "사제": { mpAdd: 1 },
    "애인": { mpAdd: 1 },
    "연인": { mpAdd: 1 },
    "비밀 공유자": { mpAdd: 1 },
    "후견인": { mpAdd: 1 },
    "같은 성좌 의리": { mpAdd: 1 },
    "속정 깊은 사이": { mpAdd: 1 },
    "존경하는 사람": { mpAdd: 1 },
    "가르침 준 사이": { mpAdd: 1 },
    "기대는 사이": { mpAdd: 1 },
    "같은 꿈을 꾸는 사이": { mpAdd: 1 },
    "유적의 증인": { mpAdd: 1 },
    "저주 나눈 사이": { mpAdd: 1 },
    "오래된 연인": { mpAdd: 1 },
    "첫사랑": { mpAdd: 1 },
    "모닥불의 속삭임": { mpAdd: 1 },
    "의형제": { defAdd: 1 },
    "사선 생존자": { defAdd: 1 },
    "포위 돌파 동지": { defAdd: 1 },
    "피로 맺은 화해": { defAdd: 1 },
    "마지막 증인": { defAdd: 1 },
    "등 맡긴 사이": { defAdd: 1 },
    "애증": { hitAdd: 1 },
    "배신자": { hitAdd: 1 },
    "복수의 맹세": { hitAdd: 1 },
    "철천지": { hitAdd: 1 },
    "기억 공유자": { hitAdd: 1 },
    "호적수": { hitAdd: 1 },
    "거울 너머의 나": { hitAdd: 1 },
    "생명의 은인": { atkAdd: 1 },
    "구원자": { atkAdd: 1 },
    "목숨 건 약속": { atkAdd: 1 },
    "별자리의 인연": { atkAdd: 1 },
    "불구대천": { atkAdd: 1 },
    "불사조의 증인": { atkAdd: 1 },
    "세계수의 목격자": { atkAdd: 1, defAdd: 1 },
    "영혼의 단짝": { atkAdd: 1, mrAdd: 1 },
    "운명 공동체": { atkAdd: 2 }
  };

  function formatMods(mods) {
    if (!mods) return '';
    var p = [];
    if (mods.atkAdd) p.push('공 ' + sign(mods.atkAdd));
    if (mods.hpAdd) p.push('HP ' + sign(mods.hpAdd));
    if (mods.mpAdd) p.push('MP ' + sign(mods.mpAdd));
    if (mods.defAdd) p.push('방 ' + (mods.defAdd > 0 ? '-' : '+') + Math.abs(mods.defAdd) + 'AC');
    if (mods.hitAdd) p.push('명중 ' + sign(mods.hitAdd));
    if (mods.mrAdd) p.push('마방 ' + sign(mods.mrAdd));
    return p.join(' · ');
  }
  function sumMods(list) {
    var out = {};
    for (var i = 0; i < list.length; i++) {
      var m = list[i] || {};
      for (var k = 0; k < STAT_KEYS.length; k++) {
        var key = STAT_KEYS[k];
        if (m[key]) out[key] = (out[key] || 0) + m[key];
      }
    }
    return out;
  }
  function addMods(a, b) {
    var list = [];
    if (a) list.push(a);
    if (b) list.push(b);
    return sumMods(list);
  }
  function cloneMods(m) {
    var out = {};
    if (!m) return out;
    for (var k = 0; k < STAT_KEYS.length; k++) {
      var key = STAT_KEYS[k];
      if (m[key]) out[key] = m[key];
    }
    return out;
  }

  var TABLE = [];
  var BY_KIND = {};
  (function build() {
    for (var g = 0; g < GRADE_ORDER.length; g++) {
      var gk = GRADE_ORDER[g], list = KINDS_BY_GRADE[gk] || [];
      for (var i = 0; i < list.length; i++) {
        var kind = list[i];
        var mods = cloneMods(MODS_BY_KIND[kind]);
        var entry = {
          kind: kind, grade: gk, gradeName: GRADES[gk].name, color: GRADES[gk].color, rank: GRADES[gk].rank,
          hidden: !!HIDDEN_KIND_MAP[kind],
          mods: mods, modsText: formatMods(mods),
          desc: formatMods(mods) || ('개별 스탯 0 · 관계 10개 누적마다 HP +1')
        };
        TABLE.push(entry);
        BY_KIND[kind] = entry;
      }
    }
  })();

  /* ─────────────────────────────────────────────────────────────────────────
     4. 도감 컬렉션 (#58607 · #58756 확정)
        · 전체 관계 누적 10개마다 HP +1 : HP = min(20, floor(totalRelations / 10) * 1)
        · 상한 HP +20 (20단계 = 200개 누적) · 동일 듀오 중첩 허용 (엔트리 = 쌍 x 관계 종류)
     ───────────────────────────────────────────────────────────────────────── */
  var MILESTONE_STEP = 10;
  var MILESTONE_HP = 1;
  var MILESTONE_HP_CAP = 20;
  var MILESTONE_MAX_TIER = MILESTONE_HP_CAP / MILESTONE_HP;   /* v5.6.5: 20단계 = 200개 · 10개 누적마다 HP +1 */

  function milestoneTierOfCount(count) {
    return Math.floor(Math.max(0, Number(count) || 0) / MILESTONE_STEP);
  }
  function codexBonusForCount(count) {
    var hp = Math.min(MILESTONE_HP_CAP, milestoneTierOfCount(count) * MILESTONE_HP);
    return hp > 0 ? { hpAdd: hp } : {};
  }
  /* tier n = totalRelations n*5 도달 시점의 '누적' 보너스 (기본 20단계 = 상한 HP +20 까지) */
  function milestoneTiers(limit) {
    var n = (limit == null) ? MILESTONE_MAX_TIER : Math.floor(Number(limit));
    if (!(n >= 0)) n = MILESTONE_MAX_TIER;
    var out = [];
    for (var t = 1; t <= n; t++) {
      var hp = Math.min(MILESTONE_HP_CAP, t * MILESTONE_HP);
      out.push({ tier: t, at: t * MILESTONE_STEP, bonus: { hpAdd: hp }, label: 'HP +' + hp, capped: t >= MILESTONE_MAX_TIER });
    }
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     5. 조회 API
     ───────────────────────────────────────────────────────────────────────── */
  function all() { return TABLE.map(function (e) { return clone(e); }); }
  function allKinds() { return TABLE.map(function (e) { return e.kind; }); }
  function list(grade) {
    if (!grade) return TABLE.map(function (e) { return e.kind; });
    return (KINDS_BY_GRADE[grade] || []).slice();
  }
  function get(kind) { var e = BY_KIND[kind]; return e ? clone(e) : null; }
  function hasKind(kind) { return !!BY_KIND[kind]; }
  function isHiddenKind(kind) { return !!HIDDEN_KIND_MAP[kind]; }
  function hiddenKinds() { return HIDDEN_KINDS.slice(); }
  function gradeOf(kind) { var e = BY_KIND[kind]; return e ? e.grade : null; }
  function gradeInfo(grade) { return GRADES[grade] ? clone(GRADES[grade]) : null; }
  function modsOf(kind) { var e = BY_KIND[kind]; return e ? cloneMods(e.mods) : {}; }
  function descOf(kind) { var e = BY_KIND[kind]; return e ? e.desc : ''; }
  function modsText(mods) { return formatMods(mods || {}); }

  /* ── 비공개 조건 (#58625 · #58661) : 조건 문자열은 UI 에서 '???' 마스킹, 달성 시에만 공개 ── */
  var CONDITION_MASK = '???';
  var COND_TEXT = {
    '견제 대상': '결투로 1~2회 맞대결하면 형성된다',
    '호적수': '3회 이상 맞대결(또는 팽팽한 접전) 시 승격된다',
    '거울 너머의 나': '모르가나(영웅)가 보스로 조우했을 때',
    '불사조의 증인': '검성의 불멸의 서약 부활을 목격했을 때'
  };
  var EXT_COND = {};
  function condTextRaw(kind) { return has(COND_TEXT, kind) ? COND_TEXT[kind] : (has(EXT_COND, kind) ? EXT_COND[kind] : ''); }
  function achieved(save, kind) {
    if (!BY_KIND[kind] || !save || typeof save !== 'object') return false;
    var st = ensureState(save);
    var suffix = '::' + kind;
    for (var k in st.relations) {
      if (has(st.relations, k) && k.length >= suffix.length && k.slice(k.length - suffix.length) === suffix) return true;
    }
    return false;
  }
  function condText(save, kind) {
    var raw = condTextRaw(kind);
    if (!raw && !HIDDEN_KIND_MAP[kind]) return '';
    return achieved(save, kind) ? raw : CONDITION_MASK;
  }
  /* UI 용 안전 조회 : 미달성 히든 8종은 이름·등급·모드를 '???' 로 가린다 */
  function publicEntry(save, kind) {
    var e = BY_KIND[kind];
    if (!e) return null;
    var ach = achieved(save, kind);
    var rawCond = condTextRaw(kind);
    if (e.hidden && !ach) {
      return { kind: CONDITION_MASK, masked: true, hidden: true, achieved: false, grade: null, gradeName: '', color: null, rank: null,
        mods: {}, modsText: '', desc: '', condText: CONDITION_MASK };
    }
    return {
      kind: e.kind, masked: false, hidden: e.hidden, achieved: ach, grade: e.grade, gradeName: e.gradeName, color: e.color, rank: e.rank,
      mods: cloneMods(e.mods), modsText: e.modsText, desc: e.desc,
      condText: condText(save, kind), condHidden: (!!rawCond || e.hidden) && !ach
    };
  }
  function summary() {
    var byGrade = {}, total = 0;
    for (var g = 0; g < GRADE_ORDER.length; g++) {
      var gk = GRADE_ORDER[g], n = (KINDS_BY_GRADE[gk] || []).length;
      byGrade[gk] = { key: gk, name: GRADES[gk].name, count: n, pct: GRADES[gk].pct, color: GRADES[gk].color };
      total += n;
    }
    return { total: total, byGrade: byGrade, grades: GRADE_ORDER.slice(), base: BASE_KIND_COUNT, hidden: HIDDEN_KINDS.length };
  }
  /* 이름 목록과 100% 일치 검증 (문자열 배열 또는 {kind} 배열 허용 · opt.base102=true 면 기존 102종 부분집합만 대조) */
  function verifyKinds(names, opt) {
    opt = opt || {};
    var given = [], seen = {}, dup = [];
    var arr = Array.isArray(names) ? names : [];
    for (var i = 0; i < arr.length; i++) {
      var x = arr[i];
      var k = (typeof x === 'string') ? x : (x && typeof x === 'object' ? x.kind : '');
      k = String(k == null ? '' : k);
      if (!k) continue;
      given.push(k);
      if (seen[k]) { if (dup.indexOf(k) < 0) dup.push(k); }
      seen[k] = true;
    }
    var target = [], allowed = {};
    for (var j = 0; j < TABLE.length; j++) {
      var kind = TABLE[j].kind;
      if (opt.base102 && HIDDEN_KIND_MAP[kind]) continue;
      target.push(kind);
      allowed[kind] = true;
    }
    var missing = [], extra = [];
    for (var m = 0; m < target.length; m++) if (!seen[target[m]]) missing.push(target[m]);
    for (var kk in seen) if (has(seen, kk) && !allowed[kk]) extra.push(kk);
    return {
      ok: missing.length === 0 && extra.length === 0 && dup.length === 0 && given.length === target.length,
      total: target.length, given: given.length, uniqueGiven: Object.keys(seen).length,
      missing: missing, extra: extra, dup: dup
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     6. 관계 목록 확장 (쌍 x 종류 엔트리 · 동일 듀오 중첩 허용)
        입력 항목 : '친구' 문자열 | { aId, bId, a, b, kind } | { ..., kinds: [...] } |
                    { ..., scores: { kind: score } } (opt.withScores 시 opt.minScore 이상)
     ───────────────────────────────────────────────────────────────────────── */
  function pairKey(a, b) {
    a = String(a); b = String(b);
    return a < b ? (a + '||' + b) : (b + '||' + a);
  }
  var KIND_ONLY_PAIR = '~';
  function entryKey(pk, kind) { return String(pk) + '::' + String(kind); }
  function parseEntryKey(key) {
    var s = String(key == null ? '' : key);
    var i = s.lastIndexOf('::');
    if (i < 0) return null;
    return { pair: s.slice(0, i), kind: s.slice(i + 2) };
  }
  function expandRelations(relations, opt) {
    opt = opt || {};
    var out = [];
    var list = Array.isArray(relations) ? relations : [];
    var minScore = (opt.minScore != null && isFinite(Number(opt.minScore))) ? Number(opt.minScore) : 1;
    for (var i = 0; i < list.length; i++) {
      var r = list[i];
      if (typeof r === 'string') {
        if (BY_KIND[r]) out.push({ aId: '', bId: '', a: '', b: '', pair: KIND_ONLY_PAIR, kind: r, kindOnly: true });
        continue;
      }
      if (!r || typeof r !== 'object') continue;
      var aId = (r.aId != null) ? String(r.aId) : (r.a != null ? String(r.a) : '');
      var bId = (r.bId != null) ? String(r.bId) : (r.b != null ? String(r.b) : '');
      var a = (r.a != null) ? String(r.a) : aId;
      var b = (r.b != null) ? String(r.b) : bId;
      var pair = r.pair ? String(r.pair) : ((aId && bId) ? pairKey(aId, bId) : '');
      var kinds = [], seen = {};
      var raw = [];
      if (Array.isArray(r.kinds)) raw = raw.concat(r.kinds);
      if (typeof r.kind === 'string') raw.push(r.kind);
      if (opt.withScores && isObj(r.scores)) {
        for (var sk in r.scores) if (has(r.scores, sk) && Number(r.scores[sk]) >= minScore) raw.push(sk);
      }
      for (var q = 0; q < raw.length; q++) {
        var k = String(raw[q] == null ? '' : raw[q]);
        if (!k || !BY_KIND[k] || seen[k]) continue;
        seen[k] = 1; kinds.push(k);
      }
      for (var w = 0; w < kinds.length; w++) {
        out.push({ aId: aId, bId: bId, a: a, b: b, pair: pair, kind: kinds[w], kindOnly: !pair });
      }
    }
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     7. 상태 · 저장 (save.relCodex)
     ───────────────────────────────────────────────────────────────────────── */
  function defaultState() { return { v: 1, relations: {}, duels: {}, updatedAt: 0 }; }
  function sanitizeState(raw) {
    var st = defaultState();
    if (!isObj(raw)) return st;
    if (isObj(raw.relations)) {
      for (var k in raw.relations) {
        if (!has(raw.relations, k)) continue;
        var pe = parseEntryKey(k);
        if (!pe || !BY_KIND[pe.kind]) continue;
        var at = Number(raw.relations[k]);
        st.relations[k] = (isFinite(at) && at > 0) ? at : 1;
      }
    } else if (isObj(raw.found)) {
      /* 이전 초안(found: kind -> at) 호환 : 종류별 1개 엔트리로 승격 */
      for (var fk in raw.found) {
        if (!has(raw.found, fk) || !BY_KIND[fk]) continue;
        var fat = Number(raw.found[fk]);
        st.relations[entryKey(KIND_ONLY_PAIR, fk)] = (isFinite(fat) && fat > 0) ? fat : 1;
      }
    }
    if (isObj(raw.duels)) {
      for (var pk in raw.duels) {
        if (!has(raw.duels, pk)) continue;
        var rec = raw.duels[pk];
        var n = (rec && typeof rec === 'object') ? Math.floor(Number(rec.n) || 0) : Math.floor(Number(rec) || 0);
        if (!(n > 0)) continue;
        if (n > 9999) n = 9999;
        var t = (rec && typeof rec === 'object' && isFinite(Number(rec.at)) && Number(rec.at) > 0) ? Number(rec.at) : 0;
        st.duels[pk] = { n: n, at: t };
      }
    }
    var u = Number(raw.updatedAt);
    st.updatedAt = (isFinite(u) && u > 0) ? u : 0;
    return st;
  }
  function ensureState(save) {
    if (!save || typeof save !== 'object') return defaultState();
    var cur = save[SUBKEY];
    if (!isObj(cur) || cur.v !== 1 || !isObj(cur.relations) || !isObj(cur.duels)) {
      save[SUBKEY] = sanitizeState(cur);
      cur = save[SUBKEY];
    }
    /* 가벼운 제자리 정리 : 잘못된 관계 엔트리 · 비정상 duel 카운트 제거 (유효 값은 건드리지 않음) */
    for (var k in cur.relations) {
      if (!has(cur.relations, k)) continue;
      var pe = parseEntryKey(k);
      if (!pe || !BY_KIND[pe.kind]) delete cur.relations[k];
    }
    for (var pk in cur.duels) {
      if (!has(cur.duels, pk)) continue;
      var rec = cur.duels[pk];
      var n = (rec && typeof rec === 'object') ? Math.floor(Number(rec.n) || 0) : Math.floor(Number(rec) || 0);
      if (!(n > 0)) { delete cur.duels[pk]; continue; }
      if (n > 9999) n = 9999;
      if (rec && typeof rec === 'object') { rec.n = n; } else { cur.duels[pk] = { n: n, at: 0 }; }
    }
    return cur;
  }
  function stateOf(save) { return ensureState(save); }
  function serialize(saveOrState) {
    var st = (saveOrState && typeof saveOrState === 'object' && has(saveOrState, SUBKEY)) ? saveOrState[SUBKEY] : saveOrState;
    return JSON.stringify(sanitizeState(st));
  }
  function deserialize(raw) {
    if (typeof raw === 'string') { try { raw = JSON.parse(raw); } catch (e) { raw = null; } }
    return sanitizeState(raw);
  }
  function hasRelation(save, idA, idB, kind) {
    if (!BY_KIND[kind] || idA == null || idB == null) return false;
    var st = ensureState(save);
    return !!st.relations[entryKey(pairKey(idA, idB), kind)];
  }
  function hasKindEntry(save, kind) {
    if (!BY_KIND[kind]) return false;
    var st = ensureState(save);
    return !!st.relations[entryKey(KIND_ONLY_PAIR, kind)];
  }
  function totalRelations(save) {
    var st = ensureState(save), n = 0;
    for (var k in st.relations) if (has(st.relations, k)) n++;
    return n;
  }
  function foundCount(save) { return totalRelations(save); }
  function relationsByGrade(save) {
    var st = ensureState(save), out = {};
    for (var g = 0; g < GRADE_ORDER.length; g++) out[GRADE_ORDER[g]] = 0;
    for (var k in st.relations) {
      if (!has(st.relations, k)) continue;
      var pe = parseEntryKey(k); if (!pe) continue;
      var e = BY_KIND[pe.kind]; if (!e) continue;
      out[e.grade]++;
    }
    return out;
  }
  function foundByGrade(save) { return relationsByGrade(save); }
  function codexBonus(save) { return codexBonusForCount(totalRelations(save)); }
  function codexProgress(save) {
    var count = totalRelations(save);
    var tier = milestoneTierOfCount(count);
    var capped = tier >= MILESTONE_MAX_TIER;
    var nextAt = capped ? null : (tier + 1) * MILESTONE_STEP;
    var nextHp = capped ? null : Math.min(MILESTONE_HP_CAP, (tier + 1) * MILESTONE_HP);
    return {
      count: count, tier: tier, maxTier: MILESTONE_MAX_TIER, capped: capped, hpCap: MILESTONE_HP_CAP,
      nextAt: nextAt, nextNeeded: capped ? 0 : (nextAt - count),
      nextBonus: capped ? null : { hpAdd: nextHp }, nextLabel: capped ? '' : ('HP +' + nextHp),
      bonus: codexBonusForCount(count), byGrade: relationsByGrade(save)
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     8. 도감 등록 (관계 1개 = 쌍 x 종류 1개 엔트리 · 중첩 허용)
     ───────────────────────────────────────────────────────────────────────── */
  function registerEntry(save, pk, sa, sb, kind, opt) {
    var e = BY_KIND[kind];
    var st = ensureState(save);
    var key = entryKey(pk, kind);
    var before = totalRelations(save);
    var added = false;
    if (!st.relations[key]) {
      var t = (opt && typeof opt.now === 'number' && isFinite(opt.now)) ? opt.now : nowMs(opt);
      st.relations[key] = t > 0 ? t : 1;
      st.updatedAt = t;
      added = true;
    }
    var after = totalRelations(save);
    var beforeTier = milestoneTierOfCount(before), afterTier = milestoneTierOfCount(after);
    var newTiers = [];
    if (added && afterTier > beforeTier) {
      var maxAdd = MILESTONE_MAX_TIER - beforeTier;
      for (var tt = beforeTier + 1; tt <= afterTier && tt <= MILESTONE_MAX_TIER; tt++) {
        var hp = Math.min(MILESTONE_HP_CAP, tt * MILESTONE_HP);
        newTiers.push({ tier: tt, at: tt * MILESTONE_STEP, bonus: { hpAdd: hp }, label: 'HP +' + hp, capped: tt >= MILESTONE_MAX_TIER });
      }
    }
    var res = {
      ok: true, pairKey: pk, entryKey: key, aId: sa, bId: sb, kind: kind, grade: e.grade, gradeName: e.gradeName,
      mods: cloneMods(e.mods), desc: e.desc,
      added: added, beforeCount: before, totalRelations: after, newTiers: newTiers, bonus: codexBonusForCount(after)
    };
    if (added) {
      callHook('onRegister', res, save);
      for (var j = 0; j < newTiers.length; j++) callHook('onMilestone', newTiers[j], save);
    }
    return res;
  }
  function registerRelation(save, idA, idB, kind, opt) {
    kind = String(kind == null ? '' : kind);
    if (!BY_KIND[kind]) return { ok: false, error: 'UNKNOWN_KIND', kind: kind, added: false, totalRelations: save ? totalRelations(save) : 0 };
    if (!save || typeof save !== 'object') return { ok: false, error: 'NO_SAVE', kind: kind, added: false, totalRelations: 0 };
    if (idA == null || idB == null) return { ok: false, error: 'BAD_PAIR', kind: kind, added: false, totalRelations: totalRelations(save) };
    var sa = String(idA), sb = String(idB);
    if (sa === '' || sb === '' || sa === sb) return { ok: false, error: 'BAD_PAIR', kind: kind, added: false, totalRelations: totalRelations(save) };
    return registerEntry(save, pairKey(sa, sb), sa, sb, kind, opt);
  }
  /* 쌍 정보 없이 관계 종류 하나만 누적 (단독 사용 · 테스트) */
  function registerKind(save, kind, opt) {
    kind = String(kind == null ? '' : kind);
    if (!BY_KIND[kind]) return { ok: false, error: 'UNKNOWN_KIND', kind: kind, added: false, totalRelations: save ? totalRelations(save) : 0 };
    if (!save || typeof save !== 'object') return { ok: false, error: 'NO_SAVE', kind: kind, added: false, totalRelations: 0 };
    return registerEntry(save, KIND_ONLY_PAIR, '', '', kind, opt);
  }
  function syncRelations(save, relations, opt) {
    if (!save || typeof save !== 'object') return { ok: false, error: 'NO_SAVE', added: [], totalRelations: 0, changed: false, bonus: {} };
    ensureState(save);
    var out = { ok: true, added: [], totalRelations: 0, changed: false, bonus: {} };
    var entries = expandRelations(relations, opt);
    for (var i = 0; i < entries.length; i++) {
      var en = entries[i];
      var rr = en.kindOnly ? registerKind(save, en.kind, opt) : registerRelation(save, en.aId, en.bId, en.kind, opt);
      if (rr.ok && rr.added) out.added.push({ pair: rr.pairKey, kind: rr.kind, entryKey: rr.entryKey });
    }
    out.totalRelations = totalRelations(save);
    out.changed = out.added.length > 0;
    out.bonus = codexBonus(save);
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     9. 결투 관계 승격 (1~2회 = 견제 대상 · 3회+ = 호적수, #58288)
     ───────────────────────────────────────────────────────────────────────── */
  var DUEL_PROMOTE_AT = 3;
  var DUEL_BASE_KIND = '견제 대상';
  var DUEL_PROMOTED_KIND = '호적수';

  function duelKindFor(count) {
    return (Number(count) || 0) >= DUEL_PROMOTE_AT ? DUEL_PROMOTED_KIND : DUEL_BASE_KIND;
  }
  function duelResultFor(count) {
    var n = Math.max(0, Math.floor(Number(count) || 0));
    var kind = duelKindFor(n);
    var e = BY_KIND[kind];
    /* #58625 : 승격까지 남은 횟수 같은 조건 힌트는 반환하지 않는다 */
    return {
      count: n, kind: kind, grade: e.grade, gradeName: e.gradeName,
      promoted: kind === DUEL_PROMOTED_KIND,
      mods: cloneMods(e.mods), desc: e.desc
    };
  }
  function duelCount(save, idA, idB) {
    if (!save || typeof save !== 'object') return 0;
    if (idA == null || idB == null) return 0;
    var st = ensureState(save);
    var rec = st.duels[pairKey(idA, idB)];
    return rec ? Math.max(0, Math.floor(Number(rec.n) || 0)) : 0;
  }
  function duelInfo(save, idA, idB) { return duelResultFor(duelCount(save, idA, idB)); }
  /* 결투 1회 기록. opt.tough === true => 팽팽한 접전 보정으로 +1 추가 누적 (기본 꺼짐) */
  function recordDuel(save, idA, idB, opt) {
    opt = opt || {};
    if (!save || typeof save !== 'object') return { ok: false, error: 'NO_SAVE' };
    if (idA == null || idB == null) return { ok: false, error: 'BAD_PAIR' };
    var sa = String(idA), sb = String(idB);
    if (sa === '' || sb === '' || sa === sb) return { ok: false, error: 'BAD_PAIR' };
    var st = ensureState(save);
    var pk = pairKey(sa, sb);
    var rec = st.duels[pk];
    if (!rec || typeof rec !== 'object') rec = st.duels[pk] = { n: 0, at: 0 };
    var before = Math.max(0, Math.floor(Number(rec.n) || 0));
    var inc = (opt.tough === true) ? 2 : 1;
    var after = before + inc;
    var t = (typeof opt.now === 'number' && isFinite(opt.now)) ? opt.now : nowMs(opt);
    rec.n = after; rec.at = t; st.updatedAt = t;
    var info = duelResultFor(after);
    var reg = registerRelation(save, sa, sb, info.kind, opt);
    var res = {
      ok: true, pairKey: pk, count: after, increment: inc, kind: info.kind, grade: info.grade, gradeName: info.gradeName,
      promoted: info.promoted, firstPromotion: info.promoted && before < DUEL_PROMOTE_AT,
      mods: info.mods, desc: info.desc,
      registered: !!(reg.ok && reg.added), entryKey: reg.ok ? reg.entryKey : '', totalRelations: totalRelations(save), bonus: codexBonus(save)
    };
    if (res.firstPromotion) callHook('onDuelPromote', res, save);
    var apply = (typeof opt.apply === 'function') ? opt.apply : hook('applyRelation');
    if (apply) {
      try { res.applied = apply(save, sa, sb, info.kind, res) !== false; } catch (e) { res.applied = false; }
    }
    return res;
  }
  function resetDuel(save, idA, idB) {
    if (!save || typeof save !== 'object') return false;
    var st = ensureState(save);
    var pk = pairKey(idA, idB);
    if (!st.duels[pk]) return false;
    delete st.duels[pk];
    return true;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     10. 캐릭터 보너스 합산 · 리더 규칙 (#58703~#58720)
        · 리더(불사 · 마스터의 축복) : 개별 관계 보너스 0 · 도감 HP +1×N 만 적용
        · 일반 동료/파티원 : 개별 관계 보너스(중첩 합산) + 도감 컬렉션 보너스 전부
     ───────────────────────────────────────────────────────────────────────── */
  function isLeader(save, uid) {
    if (CONFIG.isLeaderFn) {
      try { return !!CONFIG.isLeaderFn(save, uid); } catch (e) { return false; }
    }
    return uid != null && CONFIG.leaderId !== '' && String(uid) === String(CONFIG.leaderId);
  }
  function pairIncludes(en, charId, charName) {
    var cid = (charId == null) ? '' : String(charId);
    var nm = (charName == null) ? '' : String(charName);
    if (cid) {
      if (en.aId !== '' && String(en.aId) === cid) return true;
      if (en.bId !== '' && String(en.bId) === cid) return true;
      if (en.a !== '' && String(en.a) === cid) return true;
      if (en.b !== '' && String(en.b) === cid) return true;
    }
    if (nm) {
      if (en.a !== '' && String(en.a) === nm) return true;
      if (en.b !== '' && String(en.b) === nm) return true;
    }
    return false;
  }
  function charMods(relations, charId, charName, opt) {
    var entries = expandRelations(relations, opt);
    var mods = [];
    for (var i = 0; i < entries.length; i++) {
      var en = entries[i];
      if (!pairIncludes(en, charId, charName)) continue;
      var e = BY_KIND[en.kind];
      if (e && e.mods && Object.keys(e.mods).length) mods.push(e.mods);
    }
    return sumMods(mods);
  }
  /* calcUnitRelBonus(save, uid, relations, charName, opt) :
     리더 -> 도감 HP +1×N 만 · 그 외 -> 개별 관계 보너스 + 도감 컬렉션 보너스 */
  function calcUnitRelBonus(save, uid, relations, charName, opt) {
    var cb = codexBonus(save);
    if (isLeader(save, uid)) return cb;
    var cm = charMods(relations, uid, charName, opt);
    return addMods(cm, cb);
  }
  function totalMods(save, relations, charId, charName, opt) {
    return calcUnitRelBonus(save, charId, relations, charName, opt);
  }
  function formatTotal(mods) { return formatMods(mods || {}); }

  /* ─────────────────────────────────────────────────────────────────────────
     10b. v5.6.3 — 200종 완전판 확장(신규 히든 90종 · JIU_REL_200_EXTRA) 병합
         · 기존 110종 위에 90종을 더해 총 200종 (일반 100 · 매직 60 · 희귀 24 · 영웅 10 · 전설 6)
         · 신규 90종은 전원 hidden — 미발견 시 이름·등급·모드·조건 전부 '???' 마스킹
     ───────────────────────────────────────────────────────────────────────── */
  var _extAttached = false;
  function attachExtension(ext) {
    if (!ext) return { ok: false, reason: 'no_ext' };
    if (_extAttached) return { ok: false, reason: 'already', total: TABLE.length };
    var entries = (typeof ext.all === 'function') ? ext.all() : (ext.ENTRIES || []);
    var trig = ext.SECRET_TRIGGERS || {};
    var added = 0, skipped = 0;
    for (var i = 0; i < entries.length; i++) {
      var e = entries[i];
      if (!e || !e.kind || BY_KIND[e.kind]) { skipped++; continue; }
      var g = e.grade;
      if (!KINDS_BY_GRADE[g]) { skipped++; continue; }
      KINDS_BY_GRADE[g].push(e.kind);
      var mods = cloneMods(e.mods);
      if (e.mods && Object.keys(e.mods).length) MODS_BY_KIND[e.kind] = e.mods;
      var hidden = !!e.hidden;
      if (hidden) { HIDDEN_KINDS.push(e.kind); HIDDEN_KIND_MAP[e.kind] = true; }
      var entry = {
        kind: e.kind, grade: g, gradeName: GRADES[g].name, color: GRADES[g].color, rank: GRADES[g].rank,
        hidden: hidden, mods: mods, modsText: formatMods(mods),
        desc: e.desc || (formatMods(mods) || '개별 스탯 0 · 관계 10개 누적마다 HP +1')
      };
      TABLE.push(entry);
      BY_KIND[e.kind] = entry;
      var st = e.secret_trigger || trig[e.kind];
      if (st && st.cond) EXT_COND[e.kind] = st.cond;
      added++;
    }
    GRADES.common.count = 100; GRADES.uncommon.count = 60; GRADES.rare.count = 24; GRADES.epic.count = 10; GRADES.legend.count = 6;
    GRADES.common.pct = 50; GRADES.uncommon.pct = 30; GRADES.rare.pct = 12; GRADES.epic.pct = 5; GRADES.legend.pct = 3;
    _extAttached = true;
    return { ok: true, added: added, skipped: skipped, total: TABLE.length, hidden: HIDDEN_KINDS.length };
  }
  function extAttached() { return _extAttached; }

  /* ─────────────────────────────────────────────────────────────────────────
     11. 공개 API
     ───────────────────────────────────────────────────────────────────────── */
  return {
    VERSION: VERSION, SCHEMA: SCHEMA, SUBKEY: SUBKEY,
    GRADE_ORDER: GRADE_ORDER, GRADES: GRADES, STAT_KEYS: STAT_KEYS,
    KINDS_BY_GRADE: KINDS_BY_GRADE, TABLE: TABLE,
    HIDDEN_KINDS: HIDDEN_KINDS, BASE_KIND_COUNT: BASE_KIND_COUNT,
    MILESTONE_STEP: MILESTONE_STEP, MILESTONE_HP: MILESTONE_HP, MILESTONE_HP_CAP: MILESTONE_HP_CAP, MILESTONE_MAX_TIER: MILESTONE_MAX_TIER,
    DUEL_PROMOTE_AT: DUEL_PROMOTE_AT, DUEL_BASE_KIND: DUEL_BASE_KIND, DUEL_PROMOTED_KIND: DUEL_PROMOTED_KIND,
    KIND_ONLY_PAIR: KIND_ONLY_PAIR,
    configure: configure, resetConfig: resetConfig, isLeader: isLeader,
    /* 조회 */
    all: all, allKinds: allKinds, list: list, get: get, hasKind: hasKind, isHiddenKind: isHiddenKind, hiddenKinds: hiddenKinds,
    gradeOf: gradeOf, gradeInfo: gradeInfo,
    modsOf: modsOf, descOf: descOf, modsText: modsText, formatMods: formatMods, summary: summary, verifyKinds: verifyKinds,
    /* 비공개 조건 (#58625 · #58661) */
    CONDITION_MASK: CONDITION_MASK, condText: condText, achieved: achieved, publicEntry: publicEntry,
    /* 도감 컬렉션 */
    milestoneTiers: milestoneTiers, milestoneTierOfCount: milestoneTierOfCount, codexBonusForCount: codexBonusForCount,
    /* 상태 · 저장 */
    defaultState: defaultState, sanitizeState: sanitizeState, ensureState: ensureState, stateOf: stateOf,
    serialize: serialize, deserialize: deserialize, expandRelations: expandRelations,
    entryKey: entryKey, parseEntryKey: parseEntryKey, pairKey: pairKey,
    /* 관계 누적 */
    hasRelation: hasRelation, hasKindEntry: hasKindEntry, totalRelations: totalRelations, foundCount: foundCount,
    relationsByGrade: relationsByGrade, foundByGrade: foundByGrade, codexBonus: codexBonus, codexProgress: codexProgress,
    registerRelation: registerRelation, registerKind: registerKind, syncRelations: syncRelations,
    /* 결투 승격 */
    duelKindFor: duelKindFor, duelResultFor: duelResultFor,
    duelCount: duelCount, duelInfo: duelInfo, recordDuel: recordDuel, resetDuel: resetDuel,
    /* 캐릭터 합산 · 리더 규칙 */
    charMods: charMods, calcUnitRelBonus: calcUnitRelBonus, totalMods: totalMods, formatTotal: formatTotal,
    /* v5.6.3 200종 확장 */
    attachExtension: attachExtension, extAttached: extAttached
  };
})();
if (typeof window !== 'undefined') window.JIU_REL_GRADES = Jiu3dRelGrades;
if (typeof module !== 'undefined' && module.exports) module.exports = Jiu3dRelGrades;
