/* ============================================================================
   《JIU ONLINE》 3D (jiu3d_v5_save) - v5.6.2 기사 / 검사 공용 4종 + 검성 «불멸의 서약»
   jiu3d_knight_skills_core.js  |  VERSION 1.0.0-v562  |  의존성 0 (브라우저 / quickjs)

   ■ 범위 (BIBLE #56365 / #56376 / #56381 / #56386 / #56389 / #56404 확정)
     1) 히든 고유 패시브 1종 «불멸의 서약» (#ffd25a, sword_saint_v4 전용)
        - 평시 : 기본 평타 5타마다 «황금 검기 파동» (전방 관통 추가 피해 + 황금 슬래시 아크 VFX)
        - 생존 : HP 0 순간 «봉인 3.0초» (무적 + 강제 어그로 - 주변 몹 평타 및 보스/정예 스킬
                 타겟 고정/쿨타임 흡수) -> 3.0초 뒤 황금 충격파 + HP = round(maxHp * 0.30) 부활
                 + 부활 후 1.0초 무적 (그 1.0초 동안 포션 AUTO/수동 허용)
        - 대가 : 발동 순간 12시간(43,200,000ms) 쿨타임 시작.
                 쿨타임 동안 «불멸의 서약» 전체(부활 + 5타 황금 검기 파동) 봉인.
                 12시간 경과 시 두 효과 모두 재활성화.
     2) 기사 / 검사 클래스 공용 액티브 4종 (스킬북 합성 3->1 연동)
        - 매직 (#5fe08a) steel_vortex   «강철 소용돌이» : 360도 회전 범위 베기 (mult 1.45, 반경 1.9u, 쿨 6.5s, MP 18)
        - 희귀 (#4aa2ff) sacred_slash    «성광 베기»     : 정면 관통 빛줄기 베기, 구 «섬광 검기» 계승
                                                          (mult 1.85, 사거리 4.2u, 쿨 8.0s, MP 28)
        - 영웅 (#ff4d57) judgment_drop   «심판의 낙하»   : 도약 후 대지 수직 강타 + 확산 충격 링
                                                          (mult 2.40, 반경 2.2u, hitstop 70ms, 쿨 12.0s, MP 45)
        - 전설 (#c07cff) fate_cut        «운명 절단»     : 발도 관통 돌진 -> 0.25초 지연 후 교차 황금/보라 폭발
                                                          (mult 3.20 = 1타 관통 1.20 + 2타 지연 폭발 2.00,
                                                           쿨 18.0s, MP 68)
     3) 스킬북 합성 3->1 연동 : SKILL_BOOK_POOL 4종 (등급 1~4 = 매직/희귀/영웅/전설)
        -> Jiu3dCodexSynth.configure({ books: buildSynthCatalog(...) }) 로 기존 카탈로그에 합류.

   ■ 저장 (v5.2 이후 규칙 - 새 저장 키 0)
     · 호스트의 jiu3d_v5_save 객체 안에 save.knightSkills 서브 객체 하나만 붙는다.
       (saveNow() 가 save 전체를 JSON 직렬화하므로 별도 키/별도 저장 불필요)
     · 초기화 : var ks = Jiu3dKnightSkills.init(save, Date.now());
     · 직렬화 : Jiu3dKnightSkills.serialize(ks) / deserialize(raw) / sanitize(raw)
     · 12시간 쿨타임은 epoch ms (cooldownUntil = 발동 시각 + 43200000) 그대로 저장되어
       재접속/오프라인에서도 시간 경과만으로 정확히 복구된다.

   ■ 표기 규칙
     · [확정]  : BIBLE / 브리프에 명시된 수치 - 그대로 사용
     · [제안값]: 브리프에 세부 수치가 없어 이식용으로 정한 값 - PORT_PLAN 문서에 표로 분리
   ■ 금지 준수 : 유니코드 이모지 0 (모든 아이콘은 단색 선형 SVG id 명세), 유료 호출 0,
                  work/jiu-3d-test-ghpages/ 수정 0.
   ============================================================================ */
var Jiu3dKnightSkills = (function () {
  'use strict';

  var VERSION = '1.0.0-v562';
  var SCHEMA = 'jiu3d_knight_skills_v562';
  var SUBKEY = 'knightSkills';

  /* ─────────────────────────────────────────────────────────────────────────
     0. 설정 (호스트가 configure 로 주입 - 전부 선택)
     ───────────────────────────────────────────────────────────────────────── */
  var CONFIG = {
    now: null,             /* function(){ return ms } (없으면 Date.now) */
    includeKarina: false,  /* karina(구 카리나, MOTION_CLASS melee) 포함 옵션 - 기본 제외 */
    motionClassOf: null,   /* function(key){ return 'melee'|'saint'|... } (호스트 MOTION_CLASS 조회) */
    motionClassMap: null,  /* { key: 'melee'|'saint'|... } 직접 주입용 */
    hooks: {}              /* onChange(state, meta) 등 (선택) */
  };
  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = (typeof cfg.now === 'function') ? cfg.now : null;
    if (cfg.includeKarina !== undefined) CONFIG.includeKarina = !!cfg.includeKarina;
    if (cfg.motionClassOf !== undefined) CONFIG.motionClassOf = (typeof cfg.motionClassOf === 'function') ? cfg.motionClassOf : null;
    if (cfg.motionClassMap !== undefined) CONFIG.motionClassMap = (cfg.motionClassMap && typeof cfg.motionClassMap === 'object') ? cfg.motionClassMap : null;
    if (cfg.hooks) { for (var k in cfg.hooks) if (Object.prototype.hasOwnProperty.call(cfg.hooks, k)) CONFIG.hooks[k] = cfg.hooks[k]; }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.includeKarina = false; CONFIG.motionClassOf = null; CONFIG.motionClassMap = null; CONFIG.hooks = {};
  }
  function hook(name) { var h = CONFIG.hooks && CONFIG.hooks[name]; return (typeof h === 'function') ? h : null; }
  function timeOf(ctx) {
    if (ctx && typeof ctx === 'object' && typeof ctx.now === 'number' && isFinite(ctx.now)) return ctx.now;
    return CONFIG.now ? Number(CONFIG.now()) : Date.now();
  }
  function normNow(now) {
    if (typeof now === 'number' && isFinite(now)) return now;
    return CONFIG.now ? Number(CONFIG.now()) : Date.now();
  }

  /* ─────────────────────────────────────────────────────────────────────────
     1. 공통 상수 · 등급 색 (BIBLE 확정)
     ───────────────────────────────────────────────────────────────────────── */
  var COLORS = {
    common: '#cfd6e2', uncommon: '#5fe08a', rare: '#4aa2ff', epic: '#ff4d57', legend: '#c07cff', hidden: '#ffd25a', gold: '#ffd25a'
  };
  var HEX = {
    common: 0xcfd6e2, uncommon: 0x5fe08a, rare: 0x4aa2ff, epic: 0xff4d57, legend: 0xc07cff, hidden: 0xffd25a, gold: 0xffd25a
  };
  var GRADE_NAMES = { common: '일반', uncommon: '매직', rare: '희귀', epic: '영웅', legend: '전설', hidden: '히든' };
  var BOOK_GRADE_KEY = { 0: 'common', 1: 'uncommon', 2: 'rare', 3: 'epic', 4: 'legend' };
  var CLASS_MOTION = ['melee', 'saint'];

  /* 대상 클래스 (브리프 명시 + 기존 MOTION_CLASS 'melee' | 'saint' 매핑 참고)
     · 기본 포함 9종 = MOTION_CLASS 의 melee / saint 전부에서 karina(옵션) 제외
     · karina = 3D MOTION_CLASS 는 'melee'(구 카리나 에셋) 이지만 직업 정체성은 히든 네크로맨서(영혼 소환 패시브)
       -> «기사 · 검사» 공용 풀에서 기본 제외. opts.includeKarina === true 또는 CONFIG.includeKarina 로 포함 가능. */
  var CLASS_KEYS = ['sword_saint_v4', 'normal01_m', 'normal02_f', 'rare01_m_lord', 'rare02_f_lord', 'bea', 'serena', 'rowen', 'garent'];
  var OPTIONAL_KEYS = ['karina'];
  var SWORD_SAINT_KEY = 'sword_saint_v4';

  /* ─────────────────────────────────────────────────────────────────────────
     2. «불멸의 서약» 상수 [확정 + 제안값]
     ───────────────────────────────────────────────────────────────────────── */
  var VOW = {
    key: SWORD_SAINT_KEY,
    name: '불멸의 서약',
    color: '#ffd25a',
    hex: 0xffd25a,
    iconId: 'ks_ic_immortal_vow',
    waveEvery: 5,              /* [확정] 기본 평타 5타마다 황금 검기 파동 */
    waveMult: 1.25,            /* [제안값] 황금 검기 파동 1인당 추가 피해 = ATK * 1.25 */
    waveRange: 4.0,            /* [제안값] 전방 관통 사거리 (u) */
    waveHalfWidth: 0.8,        /* [제안값] 전방 관통 반폭 (u) */
    sealMs: 3000,              /* [확정] 봉인 3.0초 */
    sealSec: 3.0,
    reviveHpPct: 0.30,         /* [확정] 부활 HP 30% */
    postReviveInvulnMs: 1000,  /* [확정] 부활 후 1.0초 무적 */
    postReviveInvulnSec: 1.0,
    cooldownMs: 43200000,      /* [확정] 12시간 = 43,200초 = 43,200,000ms */
    cooldownSec: 43200
  };

  /* ─────────────────────────────────────────────────────────────────────────
     3. SVG 선형 아이콘 (단색 - 등급색/골드 currentColor) - 유니코드 이모지 0
     ───────────────────────────────────────────────────────────────────────── */
  var SVG_PATHS = {
    ks_ic_steel_vortex:
      '<path d="M16 4a12 12 0 0 1 11.2 7.6"/><path d="M28 16a12 12 0 0 1-7.6 11.2"/>' +
      '<path d="M16 28a12 12 0 0 1-11.2-7.6"/><path d="M4 16a12 12 0 0 1 7.6-11.2"/>' +
      '<path d="M16 8v13"/><path d="M12.5 21h7"/><path d="M14.5 21v4h3v-4"/>' +
      '<circle cx="16" cy="16" r="1.2" fill="currentColor" stroke="none"/>',
    ks_ic_sacred_slash:
      '<path d="M6 26L25 7"/><path d="M10 22l4 4"/><path d="M17.5 10.5l4 4"/>' +
      '<path d="M23.5 5v7"/><path d="M20 8.5h7"/><path d="M8.5 6v5"/><path d="M6 8.5h5"/>' +
      '<path d="M7 20l4-1.6"/>',
    ks_ic_judgment_drop:
      '<path d="M16 3l3.2 4.4V17h-6.4V7.4z"/><path d="M11.2 19h9.6"/><path d="M14.8 19v5.4h2.4V19"/>' +
      '<path d="M5 24c4.4 4.2 17.6 4.2 22 0"/><path d="M8 28c3.2 2.2 12.8 2.2 16 0"/>' +
      '<path d="M8.6 21l2 2"/><path d="M23.4 21l-2 2"/>',
    ks_ic_fate_cut:
      '<path d="M5.5 5.5L13 13"/><path d="M19 19l7.5 7.5"/><path d="M26.5 5.5L19 13"/><path d="M13 19l-7.5 7.5"/>' +
      '<path d="M16 11.5v9"/><path d="M11.5 16h9"/>' +
      '<circle cx="16" cy="16" r="1.5" fill="currentColor" stroke="none"/>' +
      '<path d="M22 10l3-3"/><path d="M10 22l-3 3"/>',
    ks_ic_immortal_vow:
      '<path d="M16 4l2.6 3.8V17h-5.2V7.8z"/><path d="M10.8 19h10.4"/><path d="M14.8 19v6h2.4v-6"/>' +
      '<path d="M5.5 22c3.2-5.6 17.8-5.6 21 0"/><path d="M7 8.5a10 10 0 0 1 18 0"/>' +
      '<circle cx="16" cy="21" r="1.4" fill="currentColor" stroke="none"/>',
    ks_ic_golden_wave:
      '<path d="M5 9.5c9.6 1.4 15.6 6 19.4 15.5"/><path d="M8.5 6.5c9 2 14.2 6.4 17.2 13.5"/>' +
      '<path d="M24 5.5v6"/><path d="M21 8.5h6"/><path d="M13 12.5c4.6 1.4 7.6 4 9.6 8"/>'
  };
  var ICON_COLORS = {
    ks_ic_steel_vortex: COLORS.uncommon,
    ks_ic_sacred_slash: COLORS.rare,
    ks_ic_judgment_drop: COLORS.epic,
    ks_ic_fate_cut: COLORS.legend,
    ks_ic_immortal_vow: COLORS.gold,
    ks_ic_golden_wave: COLORS.gold
  };
  function buildSvg(inner) {
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + inner + '</svg>';
  }
  var SVG_ICONS = {};
  for (var _ik in SVG_PATHS) if (Object.prototype.hasOwnProperty.call(SVG_PATHS, _ik)) SVG_ICONS[_ik] = buildSvg(SVG_PATHS[_ik]);
  function iconSvg(id) { return SVG_ICONS[id] || ''; }
  function spriteMarkup() {
    var out = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">';
    for (var id in SVG_PATHS) if (Object.prototype.hasOwnProperty.call(SVG_PATHS, id)) out += '<symbol id="' + id + '" viewBox="0 0 32 32">' + SVG_PATHS[id] + '</symbol>';
    return out + '</svg>';
  }

  /* ─────────────────────────────────────────────────────────────────────────
     4. VFX 타임라인 · 모션 명세 (0 크레딧 Three.js 순수 연출용 절대 ms)
     ───────────────────────────────────────────────────────────────────────── */
  var VFX = {
    vowSeal: {
      color: COLORS.gold, hex: HEX.gold,
      motionKey: 'vow_seal_kneel',
      absorbSkill: { color: COLORS.gold, hex: HEX.gold, type: 'golden_absorb_ring', radius: 1.1, durationMs: 260 },
      revive: { color: COLORS.gold, hex: HEX.gold, type: 'golden_shockwave', fromRadius: 0.4, toRadius: 3.2, durationMs: 450, burst: 18 },
      timeline: [
        { at: 0, dur: 420, type: 'sword_ground_pillar', color: '#ffd25a', radius: 0.35, height: 2.6 },
        { at: 0, dur: 3000, type: 'rune_seal_ring', color: '#ffd25a', radius: 1.15, pulseMs: 600 },
        { at: 0, dur: 3000, type: 'golden_aura', color: '#ffd25a' },
        { at: 3000, dur: 450, type: 'shockwave_ring', color: '#ffd25a', fromRadius: 0.4, toRadius: 3.2 },
        { at: 3000, dur: 350, type: 'burst', color: '#ffe9a8', count: 18 },
        { at: 3000, dur: 1000, type: 'post_revive_shield_ring', color: '#ffd25a', radius: 1.0 }
      ]
    },
    goldenWave: {
      color: COLORS.gold, hex: HEX.gold,
      timeline: [
        { at: 0, dur: 260, type: 'slash_arc', color: '#ffd25a', range: 4.0, halfWidth: 0.8, thickness: 0.14 },
        { at: 0, dur: 120, type: 'blade_flash', color: '#fff3c4' },
        { at: 40, dur: 220, type: 'pierce_streak', color: '#ffd25a', range: 4.0 },
        { at: 120, dur: 180, type: 'fade', color: '#ffd25a' }
      ]
    },
    postRevive: {
      color: COLORS.gold, hex: HEX.gold, durationMs: 1000,
      type: 'post_revive_shield_ring', radius: 1.0,
      absorb: { color: COLORS.gold, hex: HEX.gold, type: 'golden_shield_ring', radius: 1.0, durationMs: 220 }
    }
  };

  var MOTION_SPEC = {
    vowSeal: {
      key: 'vow_seal_kneel',
      desc: '검을 땅에 꽂고 무릎 꿇는 황금 봉인 실루엣',
      durationMs: 3000,
      pose: { hipsDrop: 0.42, kneeBend: 1.15, spinePitch: 0.35, rightArmDown: 1.25, swordVertical: true, headBow: 0.30 },
      color: '#ffd25a'
    },
    steel_vortex: { key: 'steel_vortex_spin', spinTurns: 2, durationMs: 360 },
    sacred_slash: { key: 'sacred_slash_thrust', thrustForward: 0.55, durationMs: 300 },
    judgment_drop: { key: 'judgment_drop_leap_slam', leapHeight: 1.1, leapMs: 260, durationMs: 600 },
    fate_cut: { key: 'fate_cut_iai_dash', dashMs: 140, delayMs: 250, durationMs: 520 }
  };

  /* ─────────────────────────────────────────────────────────────────────────
     5. 기사 / 검사 공용 액티브 4종 [확정 + 제안값]
     ───────────────────────────────────────────────────────────────────────── */
  var ACTIVE_SKILLS = {
    steel_vortex: {
      id: 'steel_vortex', name: '강철 소용돌이', en: 'Steel Vortex',
      grade: 'uncommon', gradeName: GRADE_NAMES.uncommon, color: COLORS.uncommon, hex: HEX.uncommon,
      bookGrade: 1, bookId: 'book_steel_vortex', iconId: 'ks_ic_steel_vortex',
      targeting: 'self_aoe', shape: 'circle',
      mult: 1.45, radius: 1.9,                     /* [확정] */
      mp: 18, cdMs: 6500, cdSec: 6.5,              /* [확정] */
      hitstopMs: 0, hitAtMs: 80, vfxMs: 380,
      desc: '360도 회전 범위 베기',
      motion: MOTION_SPEC.steel_vortex,
      vfx: {
        color: COLORS.uncommon, hex: HEX.uncommon, iconId: 'ks_ic_steel_vortex',
        timeline: [
          { at: 0, dur: 360, type: 'spin_slash_ring', color: '#5fe08a', radius: 1.9, turns: 2 },
          { at: 0, dur: 360, type: 'afterimage_ring', color: '#b8ffd0', radius: 1.9 },
          { at: 80, dur: 240, type: 'burst', color: '#5fe08a', count: 10 },
          { at: 320, dur: 120, type: 'fade', color: '#5fe08a' }
        ]
      }
    },
    sacred_slash: {
      id: 'sacred_slash', name: '성광 베기', en: 'Sacred Slash', legacyName: '섬광 검기',
      grade: 'rare', gradeName: GRADE_NAMES.rare, color: COLORS.rare, hex: HEX.rare,
      bookGrade: 2, bookId: 'book_sacred_slash', iconId: 'ks_ic_sacred_slash',
      targeting: 'forward_line', shape: 'line',
      mult: 1.85, range: 4.2, halfWidth: 0.9,      /* range [확정] · halfWidth [제안값] */
      mp: 28, cdMs: 8000, cdSec: 8.0,              /* [확정] */
      hitstopMs: 0, hitAtMs: 60, vfxMs: 420,
      desc: '정면 관통 빛줄기 베기 (구 섬광 검기 계승)',
      motion: MOTION_SPEC.sacred_slash,
      vfx: {
        color: COLORS.rare, hex: HEX.rare, iconId: 'ks_ic_sacred_slash',
        timeline: [
          { at: 0, dur: 300, type: 'light_beam_slash', color: '#4aa2ff', coreColor: '#e8f4ff', range: 4.2, width: 1.8 },
          { at: 0, dur: 180, type: 'hilt_flash', color: '#e8f4ff' },
          { at: 60, dur: 260, type: 'pierce_streak', color: '#4aa2ff', range: 4.2 },
          { at: 220, dur: 200, type: 'fade', color: '#4aa2ff' }
        ]
      }
    },
    judgment_drop: {
      id: 'judgment_drop', name: '심판의 낙하', en: 'Judgment Drop',
      grade: 'epic', gradeName: GRADE_NAMES.epic, color: COLORS.epic, hex: HEX.epic,
      bookGrade: 3, bookId: 'book_judgment_drop', iconId: 'ks_ic_judgment_drop',
      targeting: 'leap_aoe', shape: 'circle',
      mult: 2.40, radius: 2.2, hitstopMs: 70,      /* [확정] */
      castRange: 3.0, leapMs: 260,                 /* [제안값] 돌진 상한 / 도약 시간 */
      mp: 45, cdMs: 12000, cdSec: 12.0,            /* [확정] */
      hitAtMs: 260, vfxMs: 660,
      desc: '도약 후 대지 수직 강타 + 확산 충격 링',
      motion: MOTION_SPEC.judgment_drop,
      vfx: {
        color: COLORS.epic, hex: HEX.epic, iconId: 'ks_ic_judgment_drop',
        timeline: [
          { at: 0, dur: 260, type: 'leap_arc', color: '#ff4d57', height: 1.1 },
          { at: 260, dur: 400, type: 'shock_ring', color: '#ff4d57', fromRadius: 0.3, toRadius: 2.2 },
          { at: 260, dur: 300, type: 'impact_pillar', color: '#ff8a90', radius: 0.45, height: 2.8 },
          { at: 260, dur: 160, type: 'hitstop', color: '#ffffff', ms: 70 },
          { at: 300, dur: 340, type: 'debris_burst', color: '#ff4d57', count: 14 },
          { at: 420, dur: 220, type: 'fade', color: '#ff4d57' }
        ]
      }
    },
    fate_cut: {
      id: 'fate_cut', name: '운명 절단', en: 'Fate Cut',
      grade: 'legend', gradeName: GRADE_NAMES.legend, color: COLORS.legend, hex: HEX.legend,
      bookGrade: 4, bookId: 'book_fate_cut', iconId: 'ks_ic_fate_cut',
      targeting: 'dash_pierce_delay_cross', shape: 'line_cross',
      mult: 3.20, firstMult: 1.20, secondMult: 2.00, delayMs: 250,   /* [확정] */
      range: 4.5, halfWidth: 1.0,                  /* [제안값] 돌진 관통 사거리 / 반폭 */
      crossHalfLength: 2.2, crossHalfWidth: 0.6,   /* [제안값] 교차 폭발 팔 길이 / 반폭 */
      mp: 68, cdMs: 18000, cdSec: 18.0,            /* [확정] */
      hitstopMs: 45, hitAtMs: 0, vfxMs: 700,
      colors: ['#ffd25a', '#c07cff'],
      desc: '발도 관통 돌진 -> 0.25초 지연 후 교차 황금/보라 폭발',
      motion: MOTION_SPEC.fate_cut,
      vfx: {
        color: COLORS.legend, hex: HEX.legend, iconId: 'ks_ic_fate_cut',
        timeline: [
          { at: 0, dur: 140, type: 'dash_afterimage', color: '#ffd25a', range: 4.5 },
          { at: 0, dur: 140, type: 'pierce_line', color: '#ffd25a', range: 4.5, halfWidth: 1.0 },
          { at: 250, dur: 300, type: 'cross_slash', colors: ['#ffd25a', '#c07cff'], armLength: 4.4, armWidth: 0.18 },
          { at: 250, dur: 360, type: 'shock_ring', color: '#c07cff', fromRadius: 0.25, toRadius: 2.2 },
          { at: 250, dur: 300, type: 'burst', color: '#ffd25a', count: 16 },
          { at: 450, dur: 250, type: 'fade', color: '#c07cff' }
        ]
      }
    }
  };
  var SKILL_IDS = ['steel_vortex', 'sacred_slash', 'judgment_drop', 'fate_cut'];
  function getSkill(id) { return (id && ACTIVE_SKILLS[id]) ? ACTIVE_SKILLS[id] : null; }

  /* 스킬북 풀 (Jiu3dCodexSynth CONFIG.books 호환: {id,name,skill,grade,price}) - [확정 등급 / 제안 가격] */
  var SKILL_BOOK_POOL = [
    { id: 'book_steel_vortex',  name: '강철 소용돌이 스킬북', skill: 'steel_vortex',  skillName: '강철 소용돌이', grade: 1, gradeKey: 'uncommon', gradeName: GRADE_NAMES.uncommon, color: COLORS.uncommon, price: 900,  iconId: 'ks_ic_steel_vortex',  classes: ['기사', '검사'] },
    { id: 'book_sacred_slash',  name: '성광 베기 스킬북',     skill: 'sacred_slash',  skillName: '성광 베기',     grade: 2, gradeKey: 'rare',     gradeName: GRADE_NAMES.rare,     color: COLORS.rare,     price: 1500, iconId: 'ks_ic_sacred_slash',  classes: ['기사', '검사'] },
    { id: 'book_judgment_drop', name: '심판의 낙하 스킬북',   skill: 'judgment_drop', skillName: '심판의 낙하',   grade: 3, gradeKey: 'epic',     gradeName: GRADE_NAMES.epic,     color: COLORS.epic,     price: 3200, iconId: 'ks_ic_judgment_drop', classes: ['기사', '검사'] },
    { id: 'book_fate_cut',      name: '운명 절단 스킬북',     skill: 'fate_cut',      skillName: '운명 절단',     grade: 4, gradeKey: 'legend',   gradeName: GRADE_NAMES.legend,   color: COLORS.legend,   price: 5600, iconId: 'ks_ic_fate_cut',      classes: ['기사', '검사'] }
  ];
  function skillBookPool() { return clone(SKILL_BOOK_POOL); }
  function bookById(id) {
    for (var i = 0; i < SKILL_BOOK_POOL.length; i++) if (SKILL_BOOK_POOL[i].id === id) return SKILL_BOOK_POOL[i];
    return null;
  }
  function bookByGrade(grade) {
    var g = Number(grade);
    for (var i = 0; i < SKILL_BOOK_POOL.length; i++) if (SKILL_BOOK_POOL[i].grade === g) return SKILL_BOOK_POOL[i];
    return null;
  }
  function bookToSkillId(bookId) { var b = bookById(bookId); return b ? b.skill : null; }
  function isSkillBookId(id) { return !!bookById(id); }
  /* 기존 합성 카탈로그(29종 등) 뒤에 이 4종을 중복 id 없이 합류시킨 새 카탈로그 반환 */
  function buildSynthCatalog(baseBooks) {
    var out = [], seen = {};
    if (isArr(baseBooks)) {
      for (var i = 0; i < baseBooks.length; i++) {
        var b = baseBooks[i];
        if (!b || !b.id || seen[b.id]) continue;
        seen[b.id] = true; out.push(clone(b));
      }
    }
    for (var j = 0; j < SKILL_BOOK_POOL.length; j++) {
      var nb = SKILL_BOOK_POOL[j];
      if (seen[nb.id]) continue;
      seen[nb.id] = true; out.push(clone(nb));
    }
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     6. 유틸
     ───────────────────────────────────────────────────────────────────────── */
  function isObj(v) { return v != null && typeof v === 'object'; }
  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function numOr(v, def) { var n = Number(v); return isFinite(n) ? n : def; }
  function intOr(v, def) { var n = Number(v); return isFinite(n) ? Math.floor(n) : def; }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function clone(o) { return o == null ? o : JSON.parse(JSON.stringify(o)); }
  function keyOf(x) {
    if (!x) return '';
    if (typeof x === 'string') return x;
    if (typeof x === 'object') {
      if (x.comp && typeof x.comp === 'object') { var ck = keyOf(x.comp); if (ck) return ck; }
      if (typeof x.key === 'string' && x.key) return x.key;
      if (typeof x.kind === 'string' && x.kind) return x.kind;
      if (typeof x.compKey === 'string' && x.compKey) return x.compKey;
    }
    return '';
  }
  function cidOf(x) {
    if (!x) return '';
    if (typeof x === 'string') return x;
    if (typeof x === 'object') {
      if (x.comp && typeof x.comp === 'object' && x.comp.id != null) return String(x.comp.id);
      if (x.compId != null) return String(x.compId);
      if (x.cid != null) return String(x.cid);
      if (x.id != null) return String(x.id);
    }
    return '';
  }
  function enemyAlive(e) {
    if (!e) return false;
    if (e.alive === false || e.dying === true) return false;
    if (typeof e.hp === 'number' && e.hp <= 0) return false;
    return true;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     7. 클래스 판별
     ───────────────────────────────────────────────────────────────────────── */
  function isSwordSaint(x) { return keyOf(x) === SWORD_SAINT_KEY; }
  function isKnightOrSwordsman(x, opts) {
    opts = opts || {};
    var k = keyOf(x);
    if (!k) return false;
    if (k === 'karina') return !!(opts.includeKarina || CONFIG.includeKarina);
    if (CLASS_KEYS.indexOf(k) >= 0) return true;
    if (OPTIONAL_KEYS.indexOf(k) >= 0) return false;
    var job = '';
    if (isObj(x)) {
      if (typeof x.job === 'string') job = x.job;
      else if (x.comp && typeof x.comp.job === 'string') job = x.comp.job;
    }
    if (opts.useJob !== false && (job === '기사' || job === '검사' || job === '성기사' || job === '군주')) return true;
    if (opts.useMotionClass !== false) {
      var mc = null;
      if (isObj(x)) { if (typeof x.motionClass === 'string') mc = x.motionClass; else if (typeof x.mc === 'string') mc = x.mc; }
      if (!mc && CONFIG.motionClassOf) { try { mc = CONFIG.motionClassOf(k); } catch (e) {} }
      if (!mc && CONFIG.motionClassMap) mc = CONFIG.motionClassMap[k];
      if (mc && CLASS_MOTION.indexOf(mc) >= 0) return true;
    }
    return false;
  }
  function isKnightOrSwordsmanKey(key, opts) { return isKnightOrSwordsman(key, opts); }

  /* ─────────────────────────────────────────────────────────────────────────
     8. 상태 · 직렬화
     ───────────────────────────────────────────────────────────────────────── */
  function emptySaint() {
    return {
      hitCount: 0, cooldownUntil: 0, sealedUntil: 0, postReviveUntil: 0, sealMaxHp: 0,
      reviveCount: 0, lastVowAt: 0, lastReviveAt: 0, lastHitAt: 0, lastWaveAt: 0, lastPostEndAt: 0,
      absorbedSkills: 0, absorbedBasic: 0, absorbedDamage: 0
    };
  }
  function emptyStats() {
    return { vowTriggers: 0, waves: 0, skillsCast: 0, absorbedEnemySkills: 0, absorbedBasic: 0, absorbedDamage: 0, revives: 0 };
  }
  function defaultState(now) {
    return {
      v: 1, schema: SCHEMA,
      swordSaint: {}, learned: {}, cooldowns: {}, pending: [], seq: 0,
      stats: emptyStats(), updatedAt: numOr(now, 0)
    };
  }
  function ensureSaint(state, cid) {
    if (!state) return null;
    if (!isObj(state.swordSaint)) state.swordSaint = {};
    var cur = state.swordSaint[cid];
    if (!isObj(cur)) cur = state.swordSaint[cid] = {};
    var base = emptySaint();
    for (var k in base) if (cur[k] === undefined || typeof cur[k] !== 'number' || !isFinite(cur[k])) cur[k] = base[k];
    cur.hitCount = clamp(Math.floor(cur.hitCount), 0, VOW.waveEvery - 1);
    return cur;
  }
  function saintOf(state, cid) {
    if (!state || !isObj(state.swordSaint) || cid == null) return null;
    var e = state.swordSaint[String(cid)];
    return isObj(e) ? e : null;
  }
  function sanitizePendingOne(p) {
    if (!isObj(p)) return null;
    var sid = (typeof p.skillId === 'string' && (p.skillId === 'fate_cut' || p.skillId === 'judgment_drop')) ? p.skillId : null;
    if (!sid) return null;
    var fireAt = numOr(p.fireAt, 0);
    if (!(fireAt > 0)) return null;
    var kind = (p.kind === 'fate_cut_explosion' || p.kind === 'judgment_impact') ? p.kind : (sid === 'fate_cut' ? 'fate_cut_explosion' : 'judgment_impact');
    var out = {
      id: String(p.id != null ? p.id : ('kp' + Math.floor(fireAt))),
      cid: String(p.cid != null ? p.cid : ''),
      skillId: sid, kind: kind, fireAt: fireAt,
      x: numOr(p.x, 0), z: numOr(p.z, 0), yaw: numOr(p.yaw, 0),
      shape: (p.shape === 'cross' || kind === 'fate_cut_explosion') ? 'cross' : 'circle',
      radius: Math.max(0, numOr(p.radius, kind === 'judgment_impact' ? ACTIVE_SKILLS.judgment_drop.radius : 0)),
      halfLength: Math.max(0, numOr(p.halfLength, ACTIVE_SKILLS.fate_cut.crossHalfLength)),
      halfWidth: Math.max(0, numOr(p.halfWidth, kind === 'fate_cut_explosion' ? ACTIVE_SKILLS.fate_cut.crossHalfWidth : 0)),
      mult: Math.max(0, numOr(p.mult, kind === 'fate_cut_explosion' ? ACTIVE_SKILLS.fate_cut.secondMult : ACTIVE_SKILLS.judgment_drop.mult)),
      power: Math.max(0, numOr(p.power, 0)),
      hitstopMs: Math.max(0, numOr(p.hitstopMs, 0)),
      colors: isArr(p.colors) ? p.colors.slice(0, 4) : null,
      vfx: null
    };
    if (!isArr(out.colors)) delete out.colors;
    return out;
  }
  function sanitize(raw) {
    var st = defaultState(0);
    if (typeof raw === 'string') { try { raw = JSON.parse(raw); } catch (e) { return st; } }
    if (!isObj(raw)) return st;
    st.updatedAt = Math.max(0, numOr(raw.updatedAt, 0));
    st.seq = Math.max(0, intOr(raw.seq, 0));
    if (isObj(raw.swordSaint)) {
      var ids = Object.keys(raw.swordSaint);
      for (var i = 0; i < ids.length; i++) {
        var cid = String(ids[i]), e = raw.swordSaint[ids[i]];
        if (!isObj(e)) continue;
        var base = emptySaint();
        var ne = {};
        for (var k in base) ne[k] = Math.max(0, numOr(e[k], 0));
        ne.hitCount = clamp(Math.floor(ne.hitCount), 0, VOW.waveEvery - 1);
        st.swordSaint[cid] = ne;
      }
    }
    if (isObj(raw.learned)) {
      var lids = Object.keys(raw.learned);
      for (var li = 0; li < lids.length; li++) {
        var lc = String(lids[li]), m = raw.learned[lids[li]];
        if (!isObj(m)) continue;
        var clean = {};
        for (var si = 0; si < SKILL_IDS.length; si++) if (m[SKILL_IDS[si]] === true) clean[SKILL_IDS[si]] = true;
        if (Object.keys(clean).length) st.learned[lc] = clean;
      }
    }
    if (isObj(raw.cooldowns)) {
      var cids = Object.keys(raw.cooldowns);
      for (var ci = 0; ci < cids.length; ci++) {
        var cc = String(cids[ci]), cm = raw.cooldowns[cids[ci]];
        if (!isObj(cm)) continue;
        var cleanCd = {};
        for (var sj = 0; sj < SKILL_IDS.length; sj++) {
          var sid = SKILL_IDS[sj];
          if (cm[sid] != null) { var u = Math.max(0, numOr(cm[sid], 0)); if (u > 0) cleanCd[sid] = u; }
        }
        if (Object.keys(cleanCd).length) st.cooldowns[cc] = cleanCd;
      }
    }
    if (isArr(raw.pending)) {
      for (var pi = 0; pi < raw.pending.length && st.pending.length < 32; pi++) {
        var sp = sanitizePendingOne(raw.pending[pi]);
        if (sp) st.pending.push(sp);
      }
    }
    if (isObj(raw.stats)) {
      for (var sk in st.stats) st.stats[sk] = Math.max(0, numOr(raw.stats[sk], 0));
    }
    return st;
  }
  function init(save, now) {
    if (!isObj(save)) return defaultState(now);
    var cur = save[SUBKEY];
    /* 이미 정상 스키마면 같은 객체 참조를 유지(호스트가 들고 있는 ks 참조와 어긋나지 않게) */
    if (isObj(cur) && cur.schema === SCHEMA) {
      if (!isObj(cur.swordSaint)) cur.swordSaint = {};
      if (!isObj(cur.learned)) cur.learned = {};
      if (!isObj(cur.cooldowns)) cur.cooldowns = {};
      if (!isArr(cur.pending)) cur.pending = [];
      if (!isObj(cur.stats)) cur.stats = emptyStats();
      if (typeof cur.seq !== 'number' || !isFinite(cur.seq)) cur.seq = 0;
      if (typeof cur.v !== 'number' || !isFinite(cur.v)) cur.v = 1;
      if (typeof cur.updatedAt !== 'number' || !isFinite(cur.updatedAt) || !cur.updatedAt) cur.updatedAt = numOr(now, 0);
      return cur;
    }
    var st = sanitize(cur);
    if (!st.updatedAt) st.updatedAt = numOr(now, 0);
    save[SUBKEY] = st;
    return st;
  }
  function stateOf(save) {
    if (!isObj(save)) return null;
    if (save.schema === SCHEMA && isObj(save.swordSaint)) return save;
    return (isObj(save[SUBKEY]) && save[SUBKEY].schema === SCHEMA) ? save[SUBKEY] : null;
  }
  function serialize(state, space) {
    var clean = sanitize(state);
    return space != null ? JSON.stringify(clean, null, space) : JSON.stringify(clean);
  }
  function deserialize(raw) { return sanitize(raw); }
  function snapshot(target, now) {
    now = normNow(now);
    var st = null;
    if (isObj(target) && target.schema === SCHEMA) st = target;
    else if (isObj(target) && isObj(target[SUBKEY])) st = target[SUBKEY];
    if (!st) return { version: VERSION, schema: SCHEMA, state: null };
    var vows = {}, ids = Object.keys(st.swordSaint || {});
    for (var i = 0; i < ids.length; i++) vows[ids[i]] = vowStatus(st, ids[i], now);
    var learned = clone(st.learned || {});
    var pending = [];
    for (var pi = 0; pi < (st.pending || []).length; pi++) {
      var p = st.pending[pi];
      pending.push({ id: p.id, cid: p.cid, skillId: p.skillId, kind: p.kind, fireAt: p.fireAt, remainMs: Math.max(0, p.fireAt - now), x: p.x, z: p.z });
    }
    return {
      version: VERSION, schema: SCHEMA, updatedAt: st.updatedAt || 0,
      vow: vows, learned: learned, pending: pending, pendingCount: pending.length,
      stats: clone(st.stats || emptyStats())
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     9. «불멸의 서약» - 상태 조회
     ───────────────────────────────────────────────────────────────────────── */
  function vowStatus(state, cid, now) {
    now = normNow(now);
    cid = cid != null ? String(cid) : '';
    var e = saintOf(state, cid);
    if (!e) {
      return {
        cid: cid || null, active: true, sealed: false, sealedRemainMs: 0, onCooldown: false, cooldownRemainMs: 0,
        postReviveInvuln: false, postReviveRemainMs: 0, invulnerable: false, forcedAggro: false, canUsePotion: true,
        hitCount: 0, hitsUntilWave: VOW.waveEvery, reviveCount: 0, cooldownUntil: 0, sealedUntil: 0, postReviveUntil: 0
      };
    }
    var sealed = e.sealedUntil > now;
    var cooldown = e.cooldownUntil > now;
    var post = e.postReviveUntil > now;
    var active = !sealed && !cooldown;
    return {
      cid: cid, active: active, sealed: sealed,
      sealedRemainMs: sealed ? e.sealedUntil - now : 0,
      onCooldown: cooldown, cooldownRemainMs: cooldown ? e.cooldownUntil - now : 0,
      postReviveInvuln: post, postReviveRemainMs: post ? e.postReviveUntil - now : 0,
      invulnerable: sealed || post, forcedAggro: sealed,
      canUsePotion: !sealed,
      hitCount: active ? e.hitCount : 0,
      hitsUntilWave: active ? (VOW.waveEvery - e.hitCount) : VOW.waveEvery,
      reviveCount: e.reviveCount, cooldownUntil: e.cooldownUntil, sealedUntil: e.sealedUntil, postReviveUntil: e.postReviveUntil
    };
  }
  function isVowActive(state, cid, now) { return vowStatus(state, cid, now).active; }
  function isSealed(state, cid, now) { now = normNow(now); var e = saintOf(state, cid); return !!(e && e.sealedUntil > now); }
  function isPostRevive(state, cid, now) { now = normNow(now); var e = saintOf(state, cid); return !!(e && e.postReviveUntil > now); }
  function isInvulnerable(state, cid, now) { now = normNow(now); var e = saintOf(state, cid); return !!(e && (e.sealedUntil > now || e.postReviveUntil > now)); }
  function isForcedAggro(state, cid, now) { return isSealed(state, cid, now); }
  /* 부활 후 1.0초 무적 동안 포션(AUTO + 수동) 허용. 3.0초 봉인 중에는 불가. */
  function canUsePotion(state, cid, now) {
    now = normNow(now);
    var e = saintOf(state, cid);
    if (e && e.sealedUntil > now) return false;
    if (e && e.postReviveUntil > now) return true;
    return true;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     10. «불멸의 서약» - 5타 황금 검기 파동
     ───────────────────────────────────────────────────────────────────────── */
  function makeHit(e, i, mult, power, skillId, phase) {
    var dmg = (power != null && isFinite(power) && power > 0) ? Math.max(1, Math.round(power * mult)) : 0;
    return {
      index: i, id: (e && e.id != null) ? e.id : null,
      x: numOr(e && e.x, 0), z: numOr(e && e.z, 0),
      mult: mult, damage: dmg, skillId: skillId || null, phase: phase || null
    };
  }
  function collectCircleHits(enemies, cx, cz, radius, mult, power, skillId, phase) {
    var out = [];
    if (!isArr(enemies)) return out;
    var r2 = radius * radius;
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (!enemyAlive(e)) continue;
      var dx = numOr(e.x, 0) - cx, dz = numOr(e.z, 0) - cz;
      if (dx * dx + dz * dz <= r2) out.push(makeHit(e, i, mult, power, skillId, phase));
    }
    return out;
  }
  function collectLineHits(enemies, x, z, yaw, range, halfWidth, mult, power, skillId, phase) {
    var out = [];
    if (!isArr(enemies)) return out;
    var sy = Math.sin(yaw), cy = Math.cos(yaw);
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (!enemyAlive(e)) continue;
      var dx = numOr(e.x, 0) - x, dz = numOr(e.z, 0) - z;
      var f = dx * sy + dz * cy;
      var l = dx * cy - dz * sy;
      if (f < 0 || f > range) continue;
      if (Math.abs(l) > halfWidth) continue;
      out.push(makeHit(e, i, mult, power, skillId, phase));
    }
    return out;
  }
  function collectCrossHits(enemies, cx, cz, yaw, halfLength, halfWidth, mult, power, skillId, phase) {
    var out = [];
    if (!isArr(enemies)) return out;
    var sy = Math.sin(yaw), cy = Math.cos(yaw);
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (!enemyAlive(e)) continue;
      var dx = numOr(e.x, 0) - cx, dz = numOr(e.z, 0) - cz;
      var f = dx * sy + dz * cy;
      var l = dx * cy - dz * sy;
      var af = Math.abs(f), al = Math.abs(l);
      if ((af <= halfLength && al <= halfWidth) || (al <= halfLength && af <= halfWidth)) out.push(makeHit(e, i, mult, power, skillId, phase));
    }
    return out;
  }
  function wavePowerOf(ctx) {
    if (!ctx) return 0;
    if (ctx.atk != null && isFinite(Number(ctx.atk))) return Number(ctx.atk);
    if (ctx.power != null && isFinite(Number(ctx.power))) return Number(ctx.power);
    if (ctx.comp) {
      if (ctx.comp.atk != null && isFinite(Number(ctx.comp.atk))) return Number(ctx.comp.atk);
      if (ctx.comp.skillPow != null && isFinite(Number(ctx.comp.skillPow))) return Number(ctx.comp.skillPow);
    }
    return 0;
  }
  function recordBasicHit(state, ctx) {
    ctx = ctx || {};
    var now = timeOf(ctx);
    var cid = ctx.cid != null ? String(ctx.cid) : cidOf(ctx.comp);
    var key = ctx.key || keyOf(ctx.comp);
    if (!isSwordSaint(key)) return { counted: false, wave: false, reason: 'not_sword_saint', hitCount: 0, remain: VOW.waveEvery };
    if (ctx.isBasic === false || ctx.kind === 'skill' || ctx.fromSkill === true) {
      var ecur = saintOf(state, cid);
      return { counted: false, wave: false, reason: 'not_basic', hitCount: ecur ? ecur.hitCount : 0, remain: ecur ? (VOW.waveEvery - ecur.hitCount) : VOW.waveEvery };
    }
    if (!state) return { counted: false, wave: false, reason: 'no_state', hitCount: 0, remain: VOW.waveEvery };
    var e = ensureSaint(state, cid);
    if (now < e.sealedUntil) return { counted: false, wave: false, reason: 'sealed', hitCount: e.hitCount, remain: VOW.waveEvery - e.hitCount };
    if (now < e.postReviveUntil) return { counted: false, wave: false, reason: 'post_revive_invuln', hitCount: e.hitCount, remain: VOW.waveEvery - e.hitCount };
    if (now < e.cooldownUntil) return { counted: false, wave: false, reason: 'vow_cooldown', hitCount: 0, remain: VOW.waveEvery, cooldownRemainMs: e.cooldownUntil - now };
    e.hitCount = (e.hitCount + 1);
    e.lastHitAt = now;
    var wave = false;
    if (e.hitCount >= VOW.waveEvery) { e.hitCount = 0; wave = true; e.lastWaveAt = now; }
    state.updatedAt = now;
    var out = { counted: true, wave: wave, hitCount: e.hitCount, remain: VOW.waveEvery - e.hitCount, at: now, cid: cid };
    if (wave) {
      if (!isObj(state.stats)) state.stats = emptyStats();
      state.stats.waves = (state.stats.waves || 0) + 1;
      out.event = { type: 'golden_wave', cid: cid, at: now, hitIndex: VOW.waveEvery, mult: VOW.waveMult, range: VOW.waveRange, halfWidth: VOW.waveHalfWidth, vfx: VFX.goldenWave };
    }
    return out;
  }
  function resolveGoldenWave(state, ctx) {
    ctx = ctx || {};
    var now = timeOf(ctx);
    var cid = ctx.cid != null ? String(ctx.cid) : cidOf(ctx.comp);
    var key = ctx.key || keyOf(ctx.comp);
    if (!isSwordSaint(key)) return { ok: false, reason: 'not_sword_saint', hits: [] };
    if (state && !isVowActive(state, cid, now)) return { ok: false, reason: 'vow_inactive', hits: [] };
    var x = numOr(ctx.x, 0), z = numOr(ctx.z, 0);
    var yaw = (ctx.yaw != null && isFinite(Number(ctx.yaw))) ? Number(ctx.yaw) : 0;
    var power = wavePowerOf(ctx);
    var hits = collectLineHits(ctx.enemies || [], x, z, yaw, VOW.waveRange, VOW.waveHalfWidth, VOW.waveMult, power, 'golden_wave', 'wave');
    return {
      ok: true, cid: cid, at: now, mult: VOW.waveMult, range: VOW.waveRange, halfWidth: VOW.waveHalfWidth,
      power: power, hits: hits, vfx: VFX.goldenWave,
      event: { type: 'golden_wave', cid: cid, at: now, hitIndex: VOW.waveEvery, mult: VOW.waveMult, range: VOW.waveRange, halfWidth: VOW.waveHalfWidth }
    };
  }
  function onBasicAttackLanded(state, ctx) {
    ctx = ctx || {};
    var rec = recordBasicHit(state, ctx);
    var out = {
      counted: rec.counted, wave: rec.wave, hitCount: rec.hitCount, remain: rec.remain, reason: rec.reason || null,
      hits: [], vfx: null, mult: null, range: null, halfWidth: null, power: null, at: rec.at || timeOf(ctx)
    };
    if (!rec.wave) return out;
    var r = resolveGoldenWave(state, ctx);
    if (!r.ok) { out.wave = false; out.reason = r.reason; return out; }
    out.hits = r.hits; out.vfx = r.vfx; out.mult = r.mult; out.range = r.range; out.halfWidth = r.halfWidth; out.power = r.power;
    out.event = r.event;
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     11. «불멸의 서약» - HP 0 가로채기 · 강제 어그로 · 적 스킬 흡수
     ───────────────────────────────────────────────────────────────────────── */
  function interceptLethal(state, ctx) {
    ctx = ctx || {};
    var now = timeOf(ctx);
    var cid = ctx.cid != null ? String(ctx.cid) : cidOf(ctx.comp);
    var key = ctx.key || keyOf(ctx.comp);
    if (!isSwordSaint(key)) return { intercepted: false, reason: 'not_sword_saint' };
    if (!cid) return { intercepted: false, reason: 'no_cid' };
    var hpAfter = null;
    if (ctx.hpAfter != null) hpAfter = Number(ctx.hpAfter);
    else if (ctx.hp != null) hpAfter = Number(ctx.hp) - numOr(ctx.damage, 0);
    if (hpAfter == null || !(hpAfter <= 0)) return { intercepted: false, reason: 'not_lethal' };
    if (!state) return { intercepted: false, reason: 'no_state' };
    var e0 = saintOf(state, cid);
    if (e0) {
      if (now < e0.sealedUntil) return { intercepted: false, reason: 'already_sealed', remainMs: e0.sealedUntil - now };
      if (now < e0.postReviveUntil) return { intercepted: false, reason: 'invulnerable', remainMs: e0.postReviveUntil - now };
      if (now < e0.cooldownUntil) return { intercepted: false, reason: 'vow_cooldown', cooldownRemainMs: e0.cooldownUntil - now };
    }
    var maxHp = numOr(ctx.maxHp, (ctx.comp && ctx.comp.hpMax != null) ? ctx.comp.hpMax : 0);
    if (!(maxHp > 0)) return { intercepted: false, reason: 'bad_max_hp' };
    var e = ensureSaint(state, cid);
    e.sealedUntil = now + VOW.sealMs;
    e.cooldownUntil = now + VOW.cooldownMs;
    e.postReviveUntil = e.sealedUntil + VOW.postReviveInvulnMs;
    e.sealMaxHp = maxHp;
    e.hitCount = 0;
    e.lastVowAt = now;
    e.lastReviveAt = 0;
    e.lastPostEndAt = 0;
    e.reviveCount = (e.reviveCount || 0) + 1;
    if (!isObj(state.stats)) state.stats = emptyStats();
    state.stats.vowTriggers = (state.stats.vowTriggers || 0) + 1;
    state.updatedAt = now;
    var reviveHp = Math.round(maxHp * VOW.reviveHpPct);
    return {
      intercepted: true, cid: cid, key: key,
      sealed: true, sealMs: VOW.sealMs, sealUntil: e.sealedUntil, sealedRemainMs: VOW.sealMs,
      cooldownUntil: e.cooldownUntil, cooldownMs: VOW.cooldownMs,
      postReviveUntil: e.postReviveUntil, postReviveInvulnMs: VOW.postReviveInvulnMs, postReviveInvulnSec: VOW.postReviveInvulnSec,
      sealSec: VOW.sealSec, invulnerable: true, forcedAggro: true, canUsePotion: false, hp: 0,
      maxHp: maxHp, reviveHp: reviveHp, reviveHpPct: VOW.reviveHpPct, reviveAt: e.sealedUntil, power: 0,
      damage: 0, absorbed: true,
      vfx: VFX.vowSeal, motion: MOTION_SPEC.vowSeal,
      event: { type: 'vow_seal_start', cid: cid, at: now, sealUntil: e.sealedUntil, cooldownUntil: e.cooldownUntil, forcedAggro: true, invulnerable: true }
    };
  }
  function resolveIncomingDamage(state, ctx) {
    ctx = ctx || {};
    var now = timeOf(ctx);
    var cid = ctx.cid != null ? String(ctx.cid) : (cidOf(ctx.target) || cidOf(ctx.ally));
    var amount = numOr(ctx.amount != null ? ctx.amount : ctx.damage, 0);
    if (!state || !cid) return { prevented: false, damage: amount, cid: cid || null };
    var e = saintOf(state, cid);
    if (!e) return { prevented: false, damage: amount, cid: cid };
    if (e.sealedUntil > now) {
      return { prevented: true, absorbed: true, damage: 0, rawDamage: amount, cid: cid, reason: 'vow_sealed', invulnerable: true, forcedAggro: true, canUsePotion: false };
    }
    if (e.postReviveUntil > now) {
      return { prevented: true, absorbed: true, damage: 0, rawDamage: amount, cid: cid, reason: 'post_revive_invuln', invulnerable: true, forcedAggro: false, canUsePotion: true };
    }
    return { prevented: false, damage: amount, cid: cid };
  }
  function forcedAggroAlly(state, allies, now) {
    if (!state || !isArr(allies)) return null;
    now = normNow(now);
    for (var i = 0; i < allies.length; i++) {
      var a = allies[i];
      if (!a) continue;
      if (a.alive === false) continue;
      if (a.comp && a.comp.alive === false) continue;
      if (!isSwordSaint(a)) continue;
      var cid = cidOf(a);
      if (cid && isSealed(state, cid, now)) return a;
    }
    return null;
  }
  function forcedAggroCid(state, allies, now) { var a = forcedAggroAlly(state, allies, now); return a ? cidOf(a) : null; }
  /* 몬스터/보스 스킬 타겟 픽 - 봉인 중인 검성이 있으면 무조건 그 검성으로 고정 */
  function pickEnemySkillTarget(state, ctx) {
    ctx = ctx || {};
    var now = timeOf(ctx);
    var forced = forcedAggroAlly(state, ctx.allies || [], now);
    if (forced) return forced;
    return (ctx.defaultTarget !== undefined) ? ctx.defaultTarget : null;
  }
  /* 보스/정예 스킬(또는 평타)이 검성에게 닿을 때 - 무적이면 0 피해 + 스킬 쿨타임 소모/흡수 */
  function absorbEnemySkill(state, ctx) {
    ctx = ctx || {};
    var now = timeOf(ctx);
    var target = ctx.target || ctx.ally || null;
    var cid = ctx.targetCid != null ? String(ctx.targetCid) : (ctx.cid != null ? String(ctx.cid) : cidOf(target));
    var amount = numOr(ctx.amount != null ? ctx.amount : ctx.damage, 0);
    var isSkill = ctx.isSkill === true || ctx.kind === 'skill' || ctx.kind === 'boss_skill' || ctx.kind === 'elite_skill' || !!ctx.skill || ctx.source === 'boss_skill' || ctx.source === 'elite_skill';
    var r = resolveIncomingDamage(state, { cid: cid, amount: amount, now: now });
    if (!r.prevented) {
      return { absorbed: false, prevented: false, damage: amount, targetCid: cid || null, reason: r.reason || 'not_invulnerable', enemyCooldownConsumed: false, cooldownConsumed: false };
    }
    var e = saintOf(state, cid);
    if (e) {
      if (isSkill) { e.absorbedSkills = (e.absorbedSkills || 0) + 1; }
      else { e.absorbedBasic = (e.absorbedBasic || 0) + 1; }
      e.absorbedDamage = (e.absorbedDamage || 0) + amount;
    }
    if (!isObj(state.stats)) state.stats = emptyStats();
    if (isSkill) state.stats.absorbedEnemySkills = (state.stats.absorbedEnemySkills || 0) + 1;
    else state.stats.absorbedBasic = (state.stats.absorbedBasic || 0) + 1;
    state.stats.absorbedDamage = (state.stats.absorbedDamage || 0) + amount;
    state.updatedAt = now;
    var reason = r.reason;
    return {
      absorbed: true, prevented: true, damage: 0, rawDamage: amount,
      targetCid: cid, targetKey: keyOf(target) || SWORD_SAINT_KEY,
      sealed: reason === 'vow_sealed', postRevive: reason === 'post_revive_invuln',
      invulnerable: true, forcedAggro: reason === 'vow_sealed',
      enemyCooldownConsumed: isSkill, cooldownConsumed: isSkill, cooldownReset: isSkill,
      kind: isSkill ? 'skill' : 'basic',
      enemyId: (ctx.enemy && (ctx.enemy.id != null ? ctx.enemy.id : ctx.enemy.kind)) || ctx.enemyId || null,
      skillId: (ctx.skill && (ctx.skill.id || ctx.skill.name)) || ctx.skillId || null,
      vfx: reason === 'vow_sealed' ? VFX.vowSeal.absorbSkill : VFX.postRevive.absorb,
      event: { type: isSkill ? 'enemy_skill_absorbed' : 'enemy_basic_absorbed', cid: cid, at: now, enemyId: (ctx.enemy && (ctx.enemy.id != null ? ctx.enemy.id : ctx.enemy.kind)) || ctx.enemyId || null, skillId: (ctx.skill && (ctx.skill.id || ctx.skill.name)) || ctx.skillId || null }
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     12. 틱 (봉인 종료 -> 부활, 부활 후 무적 종료, 12h 재활성화, 지연 폭발)
     ───────────────────────────────────────────────────────────────────────── */
  function resolvePendingHits(p, ctx) {
    if (!isObj(p)) return [];
    ctx = ctx || {};
    var enemies = isArr(ctx.enemies) ? ctx.enemies : [];
    var power = (ctx.power != null && isFinite(Number(ctx.power))) ? Number(ctx.power) : p.power;
    if (p.shape === 'cross' || p.kind === 'fate_cut_explosion') {
      return collectCrossHits(enemies, p.x, p.z, p.yaw, p.halfLength, p.halfWidth, p.mult, power, p.skillId, 'second');
    }
    return collectCircleHits(enemies, p.x, p.z, p.radius, p.mult, power, p.skillId, 'impact');
  }
  function firePending(p, now, opts) {
    var enemies = null;
    if (opts.enemiesOf) { try { enemies = opts.enemiesOf(p.cid); } catch (e1) {} }
    if (!isArr(enemies) && opts.enemies) enemies = opts.enemies;
    var power = (p.power != null && isFinite(Number(p.power))) ? Number(p.power) : 0;
    if (opts.powerOf) { try { var po = Number(opts.powerOf(p.cid, p.skillId)); if (isFinite(po)) power = po; } catch (e2) {} }
    var hits = null;
    if (isArr(enemies)) hits = resolvePendingHits(p, { enemies: enemies, power: power });
    var base = {
      cid: p.cid, skillId: p.skillId, pendingId: p.id, at: now, dueAt: p.fireAt, lateMs: Math.max(0, now - p.fireAt),
      mult: p.mult, power: power, hits: hits, deferred: hits === null, geometry: clone(p),
      hitstopMs: p.hitstopMs || 0, vfx: p.vfx || null
    };
    if (p.kind === 'fate_cut_explosion') {
      base.type = 'fate_cut_explosion'; base.phase = 'second';
      base.colors = isArr(p.colors) ? p.colors.slice() : ['#ffd25a', '#c07cff'];
    } else if (p.kind === 'judgment_impact') {
      base.type = 'judgment_impact'; base.radius = p.radius; base.hitstopMs = p.hitstopMs || 70;
    } else {
      base.type = p.kind || 'pending_hit';
    }
    return base;
  }
  function tick(state, now, opts) {
    if (!state || !isObj(state)) return { now: normNow(now), events: [] };
    now = normNow(now);
    opts = opts || {};
    var events = [];
    var ids = isObj(state.swordSaint) ? Object.keys(state.swordSaint) : [];
    for (var i = 0; i < ids.length; i++) {
      var cid = String(ids[i]), e = state.swordSaint[ids[i]];
      if (!e) continue;
      if (e.sealedUntil > 0 && now >= e.sealedUntil) {
        var due = e.sealedUntil;
        if (!(e.lastReviveAt >= due)) {
          e.lastReviveAt = due;
          if (!(e.postReviveUntil >= due)) e.postReviveUntil = due + VOW.postReviveInvulnMs;
          var maxHp = e.sealMaxHp || 0;
          if (opts.maxHpOf) { try { var mo = Number(opts.maxHpOf(cid)); if (isFinite(mo) && mo > 0) maxHp = mo; } catch (e3) {} }
          var hp = Math.round(maxHp * VOW.reviveHpPct);
          e.sealedUntil = 0;
          if (!isObj(state.stats)) state.stats = emptyStats();
          state.stats.revives = (state.stats.revives || 0) + 1;
          var invRem = Math.max(0, e.postReviveUntil - now);
          events.push({
            type: 'vow_revive', cid: cid, at: now, dueAt: due, lateMs: Math.max(0, now - due),
            hp: hp, hpPct: VOW.reviveHpPct, maxHp: maxHp,
            invulnRemainMs: invRem, postReviveUntil: e.postReviveUntil,
            cooldownRemainMs: Math.max(0, e.cooldownUntil - now), cooldownUntil: e.cooldownUntil,
            invulnerable: invRem > 0, forcedAggro: false, canUsePotion: true,
            vfx: VFX.vowSeal.revive, motion: MOTION_SPEC.vowSeal
          });
        }
      }
      if (e.postReviveUntil > 0 && now >= e.postReviveUntil) {
        if (!(e.lastPostEndAt >= e.postReviveUntil)) {
          var dueP = e.postReviveUntil;
          e.lastPostEndAt = dueP;
          e.postReviveUntil = 0;
          events.push({ type: 'post_revive_end', cid: cid, at: now, dueAt: dueP, lateMs: Math.max(0, now - dueP) });
        }
      }
      if (e.cooldownUntil > 0 && now >= e.cooldownUntil) {
        var dueC = e.cooldownUntil;
        e.cooldownUntil = 0;
        events.push({ type: 'vow_reactivated', cid: cid, at: now, dueAt: dueC, lateMs: Math.max(0, now - dueC) });
      }
    }
    if (isArr(state.pending) && state.pending.length) {
      var keep = [];
      for (var pi = 0; pi < state.pending.length; pi++) {
        var p = state.pending[pi];
        if (!isObj(p) || !(p.fireAt > 0)) continue;
        if (now < p.fireAt) { keep.push(p); continue; }
        events.push(firePending(p, now, opts));
      }
      state.pending = keep;
    }
    if (events.length) state.updatedAt = now;
    return { now: now, events: events };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     13. 액티브 4종 - 학습 · 쿨타임 · 시전 · 판정
     ───────────────────────────────────────────────────────────────────────── */
  function learnSkill(state, cid, skillId) {
    if (!state) return { ok: false, reason: 'no_state' };
    var skill = getSkill(skillId);
    if (!skill) return { ok: false, reason: 'unknown_skill' };
    cid = cid != null ? String(cid) : '';
    if (!cid) return { ok: false, reason: 'no_cid' };
    if (!isObj(state.learned)) state.learned = {};
    if (!isObj(state.learned[cid])) state.learned[cid] = {};
    var already = !!state.learned[cid][skill.id];
    state.learned[cid][skill.id] = true;
    state.updatedAt = timeOf(null);
    return { ok: true, cid: cid, skillId: skill.id, name: skill.name, already: already, learned: true };
  }
  function hasSkill(state, cid, skillId) {
    if (!state || !isObj(state.learned) || cid == null) return false;
    var m = state.learned[String(cid)];
    return !!(m && m[skillId] === true);
  }
  function learnFromBook(state, cid, bookId, compOrKey) {
    var book = bookById(bookId);
    if (!book) return { ok: false, reason: 'unknown_book', bookId: bookId || null };
    if (compOrKey != null && !isKnightOrSwordsman(compOrKey)) return { ok: false, reason: 'not_knight_swordsman', bookId: book.id };
    var r = learnSkill(state, cid, book.skill);
    if (!r.ok) return r;
    r.bookId = book.id; r.bookName = book.name; r.grade = book.grade;
    return r;
  }
  function cooldownUntilOf(state, cid, skillId) {
    if (!state || !isObj(state.cooldowns) || cid == null) return 0;
    var m = state.cooldowns[String(cid)];
    if (!m || !isObj(m)) return 0;
    return Math.max(0, numOr(m[skillId], 0));
  }
  function setCooldown(state, cid, skillId, until) {
    if (!state) return;
    if (!isObj(state.cooldowns)) state.cooldowns = {};
    cid = String(cid);
    if (!isObj(state.cooldowns[cid])) state.cooldowns[cid] = {};
    state.cooldowns[cid][skillId] = until;
  }
  function cooldownRemainMs(state, cid, skillId, now) {
    now = normNow(now);
    return Math.max(0, cooldownUntilOf(state, cid, skillId) - now);
  }
  function checkCast(state, ctx) {
    ctx = ctx || {};
    var now = timeOf(ctx);
    var cid = ctx.cid != null ? String(ctx.cid) : cidOf(ctx.comp);
    var comp = ctx.comp || null;
    var key = ctx.key || keyOf(comp);
    var skill = getSkill(ctx.skillId);
    if (!state) return { ok: false, reason: 'no_state' };
    if (!skill) return { ok: false, reason: 'unknown_skill' };
    if (!cid) return { ok: false, reason: 'no_cid' };
    if (!isKnightOrSwordsman(comp || key, ctx.classOpts)) return { ok: false, reason: 'not_knight_swordsman' };
    if (!hasSkill(state, cid, skill.id)) return { ok: false, reason: 'not_learned' };
    if (isSealed(state, cid, now)) return { ok: false, reason: 'sealed', sealRemainMs: saintOf(state, cid).sealedUntil - now };
    var cdUntil = cooldownUntilOf(state, cid, skill.id);
    if (now < cdUntil) return { ok: false, reason: 'cooldown', remainMs: cdUntil - now, cooldownUntil: cdUntil };
    var mp = (ctx.mp != null) ? Number(ctx.mp) : ((comp && comp.mp != null) ? Number(comp.mp) : null);
    if (mp == null || !isFinite(mp)) return { ok: false, reason: 'no_mp' };
    if (mp < skill.mp) return { ok: false, reason: 'insufficient_mp', need: skill.mp, have: mp };
    return { ok: true, now: now, cid: cid, skill: skill, mp: mp, key: key };
  }
  function canCast(state, ctx) {
    var ctx0 = ctx || {};
    var r = checkCast(state, ctx0);
    var sid = (getSkill(ctx0.skillId) || {}).id || ctx0.skillId || null;
    if (!r.ok) {
      return { ok: false, reason: r.reason, skillId: sid, remainMs: r.remainMs || 0, need: r.need != null ? r.need : null, have: r.have != null ? r.have : null, sealRemainMs: r.sealRemainMs || 0 };
    }
    return { ok: true, skillId: r.skill.id, mpCost: r.skill.mp, mpAfter: r.mp - r.skill.mp, cooldownUntil: cooldownUntilOf(state, r.cid, r.skill.id), now: r.now };
  }
  function nextPendingId(state) {
    state.seq = Math.max(0, intOr(state.seq, 0)) + 1;
    return 'kp' + state.seq;
  }
  function impactPointFor(x, z, yaw, target, castRange) {
    var defaultLeap = 2.0;   /* [제안값] 대상이 없을 때 정면 도약 거리 */
    if (target) {
      var dx = target.x - x, dz = target.z - z, d = Math.sqrt(dx * dx + dz * dz);
      if (d > 0.0001) {
        var tyaw = Math.atan2(dx, dz);
        var dist = Math.min(castRange, d);
        return { x: x + Math.sin(tyaw) * dist, z: z + Math.cos(tyaw) * dist, yaw: tyaw, dist: dist };
      }
    }
    return { x: x + Math.sin(yaw) * defaultLeap, z: z + Math.cos(yaw) * defaultLeap, yaw: yaw, dist: defaultLeap };
  }
  function cast(state, ctx) {
    ctx = ctx || {};
    var chk = checkCast(state, ctx);
    if (!chk.ok) {
      return {
        ok: false, reason: chk.reason, skillId: (getSkill(ctx.skillId) || {}).id || ctx.skillId || null,
        remainMs: chk.remainMs || 0, need: chk.need != null ? chk.need : null, have: chk.have != null ? chk.have : null,
        sealRemainMs: chk.sealRemainMs || 0
      };
    }
    var now = chk.now, cid = chk.cid, skill = chk.skill, mp = chk.mp, comp = ctx.comp || null;
    var power = (ctx.power != null) ? Number(ctx.power) : ((comp && comp.skillPow != null) ? Number(comp.skillPow) : ((comp && comp.atk != null) ? Number(comp.atk) * 2.3 : 0));
    if (!isFinite(power)) power = 0;
    var x = numOr(ctx.x, (comp && comp.x != null) ? comp.x : 0);
    var z = numOr(ctx.z, (comp && comp.z != null) ? comp.z : 0);
    var yaw = (ctx.yaw != null && isFinite(Number(ctx.yaw))) ? Number(ctx.yaw) : 0;
    var enemies = isArr(ctx.enemies) ? ctx.enemies : [];
    var target = null;
    if (isObj(ctx.target) && isFinite(Number(ctx.target.x)) && isFinite(Number(ctx.target.z))) target = { x: Number(ctx.target.x), z: Number(ctx.target.z) };

    var out = {
      ok: true, cid: cid, skillId: skill.id, name: skill.name, grade: skill.grade, gradeName: skill.gradeName,
      color: skill.color, hex: skill.hex, at: now,
      mpCost: skill.mp, mpBefore: mp, mpAfter: mp - skill.mp, mult: skill.mult, power: power,
      cdMs: skill.cdMs, cdSec: skill.cdSec, cooldownUntil: now + skill.cdMs,
      hits: [], pending: [], events: [], vfx: skill.vfx, motion: skill.motion || null,
      hitstopMs: skill.hitstopMs || 0, iconId: skill.iconId, yaw: yaw
    };

    if (skill.id === 'steel_vortex') {
      out.hits = collectCircleHits(enemies, x, z, skill.radius, skill.mult, power, skill.id, 'vortex');
      out.shape = 'circle'; out.radius = skill.radius; out.center = { x: x, z: z }; out.hitsAtMs = skill.hitAtMs; out.range = skill.radius;
    } else if (skill.id === 'sacred_slash') {
      out.hits = collectLineHits(enemies, x, z, yaw, skill.range, skill.halfWidth, skill.mult, power, skill.id, 'beam');
      out.shape = 'line'; out.range = skill.range; out.halfWidth = skill.halfWidth; out.hitsAtMs = skill.hitAtMs;
    } else if (skill.id === 'judgment_drop') {
      var imp = impactPointFor(x, z, yaw, target, skill.castRange);
      out.yaw = imp.yaw;
      var pend1 = {
        id: nextPendingId(state), cid: cid, skillId: skill.id, kind: 'judgment_impact',
        fireAt: now + skill.leapMs, x: imp.x, z: imp.z, yaw: imp.yaw,
        shape: 'circle', radius: skill.radius, mult: skill.mult, power: power,
        hitstopMs: skill.hitstopMs, vfx: null
      };
      if (!isArr(state.pending)) state.pending = [];
      state.pending.push(pend1);
      out.shape = 'circle'; out.radius = skill.radius; out.center = { x: imp.x, z: imp.z }; out.leapMs = skill.leapMs; out.hitsAtMs = skill.leapMs;
      out.end = { x: imp.x, z: imp.z }; out.pending.push(clone(pend1)); out.delayed = clone(pend1);
    } else if (skill.id === 'fate_cut') {
      var dist = skill.range;
      if (target) {
        var tdx = target.x - x, tdz = target.z - z, td = Math.sqrt(tdx * tdx + tdz * tdz);
        if (td > 0.0001) { yaw = Math.atan2(tdx, tdz); dist = Math.min(skill.range, td); }
      }
      var endX = x + Math.sin(yaw) * dist, endZ = z + Math.cos(yaw) * dist;
      out.yaw = yaw;
      out.hits = collectLineHits(enemies, x, z, yaw, dist, skill.halfWidth, skill.firstMult, power, skill.id, 'first');
      out.shape = 'line_cross'; out.range = dist; out.halfWidth = skill.halfWidth; out.end = { x: endX, z: endZ }; out.firstMult = skill.firstMult; out.secondMult = skill.secondMult;
      var pend2 = {
        id: nextPendingId(state), cid: cid, skillId: skill.id, kind: 'fate_cut_explosion',
        fireAt: now + skill.delayMs, x: endX, z: endZ, yaw: yaw,
        shape: 'cross', halfLength: skill.crossHalfLength, halfWidth: skill.crossHalfWidth,
        mult: skill.secondMult, power: power, hitstopMs: skill.hitstopMs,
        colors: skill.colors.slice(), vfx: null
      };
      if (!isArr(state.pending)) state.pending = [];
      state.pending.push(pend2);
      out.delayMs = skill.delayMs; out.delayed = clone(pend2); out.pending.push(clone(pend2));
    }

    setCooldown(state, cid, skill.id, now + skill.cdMs);
    if (!isObj(state.stats)) state.stats = emptyStats();
    state.stats.skillsCast = (state.stats.skillsCast || 0) + 1;
    state.updatedAt = now;
    out.events.push({ type: 'skill_cast', cid: cid, skillId: skill.id, at: now, name: skill.name, color: skill.color });
    var h = hook('onCast');
    if (h) { try { h(state, out); } catch (e4) {} }
    return out;
  }
  function allActivesFor(compOrKey, state, cid, now) {
    if (!isKnightOrSwordsman(compOrKey)) return [];
    now = normNow(now);
    cid = cid != null ? String(cid) : cidOf(compOrKey);
    var out = [];
    for (var i = 0; i < SKILL_IDS.length; i++) {
      var s = ACTIVE_SKILLS[SKILL_IDS[i]];
      var learned = state ? hasSkill(state, cid, s.id) : false;
      var cdUntil = state ? cooldownUntilOf(state, cid, s.id) : 0;
      var rem = Math.max(0, cdUntil - now);
      out.push({
        id: s.id, name: s.name, grade: s.grade, gradeName: s.gradeName, color: s.color, mp: s.mp, mult: s.mult,
        cdMs: s.cdMs, cdSec: s.cdSec, iconId: s.iconId, bookId: s.bookId,
        learned: learned, cooldownUntil: cdUntil, cooldownRemainMs: rem, ready: learned && rem <= 0
      });
    }
    return out;
  }
  function learnedActivesFor(compOrKey, state, cid, now) {
    var all = allActivesFor(compOrKey, state, cid, now), out = [];
    for (var i = 0; i < all.length; i++) if (all[i].learned) out.push(all[i]);
    return out;
  }
  function decorateComp(comp, state, now) {
    if (!isObj(comp)) return null;
    now = normNow(now);
    var eligible = isKnightOrSwordsman(comp);
    var ss = isSwordSaint(comp);
    var cid = comp.id != null ? String(comp.id) : '';
    var info = {
      eligible: eligible, isSwordSaint: ss, isKnightOrSwordsman: eligible,
      vow: ss ? vowStatus(state, cid, now) : null,
      actives: eligible ? allActivesFor(comp, state, cid, now) : []
    };
    comp.knightInfo = info;
    return info;
  }
  function forgetAllOf(state, cid) {
    if (!state || cid == null) return false;
    cid = String(cid);
    var changed = false;
    if (isObj(state.learned) && state.learned[cid]) { delete state.learned[cid]; changed = true; }
    if (isObj(state.cooldowns) && state.cooldowns[cid]) { delete state.cooldowns[cid]; changed = true; }
    if (isObj(state.swordSaint) && state.swordSaint[cid]) { delete state.swordSaint[cid]; changed = true; }
    if (isArr(state.pending)) {
      var keep = [];
      for (var i = 0; i < state.pending.length; i++) if (state.pending[i] && String(state.pending[i].cid) !== cid) keep.push(state.pending[i]);
      if (keep.length !== state.pending.length) { state.pending = keep; changed = true; }
    }
    if (changed) state.updatedAt = timeOf(null);
    return changed;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     14. 공개 API
     ───────────────────────────────────────────────────────────────────────── */
  return {
    VERSION: VERSION, SCHEMA: SCHEMA, SUBKEY: SUBKEY,
    COLORS: COLORS, HEX: HEX, GRADE_NAMES: GRADE_NAMES, BOOK_GRADE_KEY: BOOK_GRADE_KEY,
    CLASS_MOTION: CLASS_MOTION, CLASS_KEYS: CLASS_KEYS, OPTIONAL_KEYS: OPTIONAL_KEYS, SWORD_SAINT_KEY: SWORD_SAINT_KEY,
    VOW: VOW, VFX: VFX, MOTION_SPEC: MOTION_SPEC,
    ACTIVE_SKILLS: ACTIVE_SKILLS, SKILL_IDS: SKILL_IDS, SKILL_BOOK_POOL: SKILL_BOOK_POOL,
    SVG_PATHS: SVG_PATHS, SVG_ICONS: SVG_ICONS, ICON_COLORS: ICON_COLORS,
    /* 설정 */
    configure: configure, resetConfig: resetConfig,
    /* 클래스 */
    isSwordSaint: isSwordSaint, isKnightOrSwordsman: isKnightOrSwordsman, isKnightOrSwordsmanKey: isKnightOrSwordsmanKey,
    /* 상태 · 저장 */
    defaultState: defaultState, sanitize: sanitize, init: init, stateOf: stateOf,
    serialize: serialize, deserialize: deserialize, snapshot: snapshot,
    /* 패시브 : 불멸의 서약 */
    vowStatus: vowStatus, isVowActive: isVowActive, isSealed: isSealed, isPostRevive: isPostRevive,
    isInvulnerable: isInvulnerable, isForcedAggro: isForcedAggro, canUsePotion: canUsePotion,
    recordBasicHit: recordBasicHit, resolveGoldenWave: resolveGoldenWave, onBasicAttackLanded: onBasicAttackLanded,
    interceptLethal: interceptLethal, resolveIncomingDamage: resolveIncomingDamage,
    forcedAggroAlly: forcedAggroAlly, forcedAggroCid: forcedAggroCid, pickEnemySkillTarget: pickEnemySkillTarget,
    absorbEnemySkill: absorbEnemySkill, tick: tick, resolvePendingHits: resolvePendingHits,
    /* 액티브 4종 */
    getSkill: getSkill, canCast: canCast, cast: cast, cooldownUntilOf: cooldownUntilOf, cooldownRemainMs: cooldownRemainMs,
    learnSkill: learnSkill, hasSkill: hasSkill, learnFromBook: learnFromBook, forgetAllOf: forgetAllOf,
    allActivesFor: allActivesFor, learnedActivesFor: learnedActivesFor, decorateComp: decorateComp,
    /* 스킬북 풀 (합성 3->1) */
    skillBookPool: skillBookPool, bookById: bookById, bookByGrade: bookByGrade, bookToSkillId: bookToSkillId,
    isSkillBookId: isSkillBookId, buildSynthCatalog: buildSynthCatalog,
    /* SVG */
    iconSvg: iconSvg, spriteMarkup: spriteMarkup
  };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = Jiu3dKnightSkills;
