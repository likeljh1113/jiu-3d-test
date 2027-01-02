/* ═════════════ v5.6.49 — 리니지W급 Mixamo 65본 0크레딧 액션 모션 세트 (신규 17종) + 5등급 스킬 VFX 지름 표준 ═════════════ */
/* 2027-01-02 #88778 · #88812 (모션 17종) · #88791 (5등급 VFX 지름 표준) — Tripo 0 · images 0 · 0 크레딧 */
/* 이 블록의 주석은 전부 // 만 사용한다 (중첩 블록 주석 금지 규칙 준수). */

const V5649_VER = 'v5.6.49';
const V5649_H_WU = 0.71;   // 영웅 키 1.0H = 1.86m = 0.71wu
const V5649_DIAM = 2 * Math.PI / 180;

// ── 5등급 스킬 VFX 지름 표준 (#88791 확정) — 등급별 지름 배수(H) · wu 밴드 ──
const V5649_VFX_TIER = {
  common:   { idx: 0, grade: '일반', hMin: 0.8, hMax: 1.3, wuMin: 0.57, wuMax: 0.92 },
  uncommon: { idx: 1, grade: '매직', hMin: 1.2, hMax: 1.8, wuMin: 0.85, wuMax: 1.28 },
  rare:     { idx: 2, grade: '희귀', hMin: 1.6, hMax: 2.4, wuMin: 1.14, wuMax: 1.70 },
  epic:     { idx: 3, grade: '영웅', hMin: 2.2, hMax: 3.2, wuMin: 1.56, wuMax: 2.27 },
  legend:   { idx: 4, grade: '전설', hMin: 3.0, hMax: 4.5, wuMin: 2.13, wuMax: 3.20 },
};
// v5.6.48 플립북 호출부에 넘기던 명시 size(wu 지름) — BEFORE 설계값 재현용
const V5649_VFX_EXPLICIT = { steel_vortex: [3.2], sacred_slash: [3.4], judgment_drop: [3.6], fate_cut: [3.4, 3.6], cobalt_wave: [3.2], phantom_tri_slash: [3.6], shadow_step: [3.4, 3.2], twin_comet_volley: [3.8] };

// ── 신규 17종 모션 레지스트리 (영웅 10 · 몬스터 공용 5 · 보스 2) ──
const V5649_MOTIONS = [
  { key: 'cast',           name: 'Cast · 시전',                 en: 'Cast',           groups: ['hero'],           dur: 0.65, trigger: '아군 스킬 시전 (dealAllyHit isSkill)', note: '5대 직업별 전용 — 기사·검성 도약·내려찍기 / 마법사·성녀 양팔 벌려 하늘 영창 / 궁수 기울여 팽팽한 차지 사격 / 암살자 낮게 웅크린 교차 회전 참격 / 창병 뒤로 당겨 뻗는 돌진 찌르기' },
  { key: 'hit',            name: 'Hit · 피격',                  en: 'Hit',            groups: ['hero', 'monster'], dur: 0.22, trigger: 'punchT 피격', note: '상체 뒤로 젖힘 + 왼팔 가드 경직 ~0.22s' },
  { key: 'knockback',      name: 'Knockback · 강피격 밀려남',   en: 'Knockback',      groups: ['hero', 'monster'], dur: 0.35, trigger: 'kbT > 0 넉백', note: '몸이 뒤로 활처럼 젖히며 밀려남' },
  { key: 'stun',           name: 'Stun · 기절',                 en: 'Stun',           groups: ['hero', 'monster'], dur: 0,    trigger: 'stunT > 0', note: '비틀거림/숙임 루프' },
  { key: 'death',          name: 'Death · 쓰러짐',              en: 'Death',          groups: ['hero', 'monster'], dur: 1.0,  trigger: 'dying · !alive', note: '무릎 꺾이며 천천히 뒤로 쓰러짐' },
  { key: 'revive',         name: 'Revive · 부활',               en: 'Revive',         groups: ['hero'],           dur: 0.9,  trigger: 'reviveAlly', note: '부활 기상 모션' },
  { key: 'victory',        name: 'Victory / LevelUp · 환호',    en: 'Victory',        groups: ['hero'],           dur: 1.1,  trigger: 'levelUpFx · 보스 격파', note: '무기·손 번쩍 환호 바운스' },
  { key: 'dodge',          name: 'Dodge · 회피',                en: 'Dodge',          groups: ['hero'],           dur: 0.5,  trigger: '피격 회피 (EVADE)', note: '백스텝/기울임' },
  { key: 'drink_potion',   name: 'Drink Potion · 물약',         en: 'Drink Potion',   groups: ['hero'],           dur: 0.7,  trigger: 'usePotion', note: '오른팔 입가 동작' },
  { key: 'recall',         name: 'Recall · 귀환 영창',          en: 'Recall',         groups: ['hero'],           dur: 0.9,  trigger: '순간이동·귀환 주문서', note: '귀환/순간이동 주문서 영창 포즈' },
  { key: 'boss_telegraph', name: 'Boss Telegraph · 예고',       en: 'Boss Telegraph', groups: ['monster'],        dur: 1.2,  trigger: 'v5626Telegraph', note: '치켜들기/뒤로 젖히기' },
  { key: 'spawn_roar',     name: 'Spawn Roar · 등장 포효',      en: 'Spawn Roar',     groups: ['boss'],           dur: 1.3,  trigger: '보스 스폰 (spawnEnemy)', note: '상체 활처럼 젖히며 양팔 벌림' },
  { key: 'groggy',         name: 'Groggy / Phase Transition · 그로기', en: 'Groggy',  groups: ['boss'],           dur: 1.4,  trigger: '보스 페이즈 전환 (70% / 30%)', note: '그로기/페이즈 전환 숙임' },
];
const V5649_MOTION_BY_KEY = {};
V5649_MOTIONS.forEach(function (m) { V5649_MOTION_BY_KEY[m.key] = m; });

function v5649Clamp(x, a, b) { return x < a ? a : (x > b ? b : x); }
function v5649S(x) { x = v5649Clamp(x, 0, 1); return x * x * (3 - 2 * x); }
function v5649Bell(p, a, b, c, e) { return v5649S((p - a) / Math.max(1e-6, b - a)) * (1 - v5649S((p - c) / Math.max(1e-6, e - c))); }

function v5649Log(act, u) {
  try {
    const st = (typeof state !== 'undefined') ? state : null; if (!st) return;
    const ev = { act: act, kind: (u && (u.variant || u.kind)) || null, enemy: !!(u && u.isEnemy), at: Date.now() };
    st.v5649Last = ev;
    const L = st.v5649Events || (st.v5649Events = []); L.push(ev); if (L.length > 120) L.shift();
  } catch (e) {}
}

function v5649JobOfStyle(style) {
  if (style === 'mage') return 'mage';
  if (style === 'archer') return 'archer';
  if (style === 'seiren') return 'assassin';
  if (style === 'lancer') return 'lancer';
  if (style === 'melee' || style === 'saint') return 'knight';
  return null;
}
function v5649JobOf(u) {
  try { return v5649JobOfStyle(motionClassOf(motionKindOf(u))); } catch (e) { return null; }
}

// ── 트리거 (실게임 이벤트 → 모션 타이머) ──
function v5649TriggerCast(u) {
  try {
    if (!u) return;
    const job = v5649JobOf(u); if (!job) return;
    u.v5649CastT = 0.65; u.v5649CastDur = 0.65; u.v5649CastJob = job;
    v5649Log('cast:' + job, u);
  } catch (e) {}
}

// ── 유닛별 타이머 감소 + 피격/넉백/기절 엣지 검출 ──
function v5649TickUnit(u, dt) {
  if (!u || !(dt > 0)) return;
  if (u.v5649CastT > 0) u.v5649CastT = Math.max(0, u.v5649CastT - dt);
  if (u.v5649HitT > 0) u.v5649HitT = Math.max(0, u.v5649HitT - dt);
  if (u.punchT > 0 && !(u._v549PH > 0)) { u.v5649HitT = 0.22; v5649Log('hit', u); }
  u._v549PH = u.punchT > 0 ? u.punchT : 0;
  if (u.kbT > 0 && !(u._v549KB > 0)) { u.v5649KbDur = Math.max(0.25, u.kbT); v5649Log('knockback', u); }
  u._v549KB = u.kbT > 0 ? u.kbT : 0;
  if (u.stunT > 0 && !(u._v549ST > 0)) v5649Log('stun', u);
  u._v549ST = u.stunT > 0 ? u.stunT : 0;
  if (u._casting > 0 && !(u._v549TE > 0)) v5649Log('boss_telegraph', u);
  u._v549TE = u._casting > 0 ? u._casting : 0;
  if (u.v5649VictoryT > 0) u.v5649VictoryT = Math.max(0, u.v5649VictoryT - dt);
  if (u.v5649ReviveT > 0) u.v5649ReviveT = Math.max(0, u.v5649ReviveT - dt);
  if (u.v5649DodgeT > 0) u.v5649DodgeT = Math.max(0, u.v5649DodgeT - dt);
  if (u.v5649PotionT > 0) u.v5649PotionT = Math.max(0, u.v5649PotionT - dt);
  if (u.v5649RecallT > 0) u.v5649RecallT = Math.max(0, u.v5649RecallT - dt);
  if (u.v5649RoarT > 0) u.v5649RoarT = Math.max(0, u.v5649RoarT - dt);
  if (u.v5649GroggyT > 0) u.v5649GroggyT = Math.max(0, u.v5649GroggyT - dt);
  if (u.v5649TeleT > 0) u.v5649TeleT = Math.max(0, u.v5649TeleT - dt);
  if (u.alive) u.v5649DeadT = 0;
}

// ── 현재 재생할 액션 포즈 판정 (우선순위: 사망 > 보스연출 > 부활/환호/영창/물약/회피 > 기절 > 넉백 > 시전 > 피격) ──
function v5649ActOf(u, t) {
  try {
    if (!u) return null;
    const fz = (typeof state !== 'undefined' && state.__v5649Freeze) ? state.__v5649Freeze : null;
    if (fz && u.gallery && (!fz.key || fz.key === u.kind)) return { name: fz.act, p: fz.p == null ? 0.5 : fz.p, job: fz.job || null, hold: true };
    if (!u.gallery) {
      if (u.isEnemy && u.dying) return { name: 'death', p: v5649Clamp((u.dieT || 0) / 1.0, 0, 1) };
      if (!u.alive) return { name: 'death', p: v5649Clamp((u.v5649DeadT || 0) / 0.9, 0, 1) };
      if (u.v5649RoarT > 0) return { name: 'spawn_roar', p: 1 - u.v5649RoarT / (u.v5649RoarDur || 1.3) };
      if (u.v5649GroggyT > 0) return { name: 'groggy', p: 1 - u.v5649GroggyT / (u.v5649GroggyDur || 1.4) };
      if (u.v5649TeleT > 0) return { name: 'boss_telegraph', p: 1 - u.v5649TeleT / (u.v5649TeleDur || 1.2) };
      if (u.v5649ReviveT > 0) return { name: 'revive', p: 1 - u.v5649ReviveT / 0.9 };
      if (u.v5649VictoryT > 0) return { name: 'victory', p: 1 - u.v5649VictoryT / 1.1 };
      if (u.v5649RecallT > 0) return { name: 'recall', p: 1 - u.v5649RecallT / 0.9 };
      if (u.v5649PotionT > 0) return { name: 'drink_potion', p: 1 - u.v5649PotionT / 0.7 };
      if (u.v5649DodgeT > 0) return { name: 'dodge', p: 1 - u.v5649DodgeT / 0.5 };
      if (u.stunT > 0) return { name: 'stun', p: 0 };
      if (u.kbT > 0) return { name: 'knockback', p: 1 - v5649Clamp(u.kbT / (u.v5649KbDur || 0.35), 0, 1) };
      if (u.v5649CastT > 0) return { name: 'cast', p: 1 - u.v5649CastT / (u.v5649CastDur || 0.65), job: u.v5649CastJob || v5649JobOf(u) };
      if (u.v5649HitT > 0) return { name: 'hit', p: 1 - u.v5649HitT / 0.22 };
    }
    return null;
  } catch (e) { return null; }
}

// ── 무골격 9종(거미 4 · 개미 3 · 유충 1 · 슬라임 1) 안전 가드 — 스쿼시/틸트 폴백 (예외 0) ──
function v5649BeastFallback(act, t) {
  if (!act) return null;
  const p = act.p == null ? 0.5 : act.p;
  if (act.name === 'stun') { return { roll: Math.sin(t * 8.4) * 0.10, yaw: Math.sin(t * 5.1) * 0.16, lean: 0.06, squash: -0.035 }; }
  if (act.name === 'knockback') { const e = v5649Bell(p, 0, 0.2, 0.45, 1.0); return { lean: -0.24 * e, z: -0.14 * e, squash: 0.05 * e }; }
  if (act.name === 'boss_telegraph') { const w = v5649S(p / 0.55); return { lean: -0.18 * w, squash: 0.10 * w, roll: Math.sin(t * 30) * 0.012 * w }; }
  if (act.name === 'spawn_roar') { const r = v5649Bell(p, 0, 0.25, 0.72, 1.0); return { lean: -0.20 * r, squash: -0.08 * r, yaw: Math.sin(t * 36) * 0.02 * r }; }
  if (act.name === 'groggy') { const g = v5649Bell(p, 0, 0.2, 0.75, 1.0); return { lean: 0.22 * g, squash: -0.09 * g, roll: Math.sin(t * 2.4) * 0.05 * g }; }
  if (act.name === 'hit') { const e = v5649Bell(p, 0, 0.22, 0.55, 1.0); return { lean: -0.16 * e, z: -0.05 * e, squash: 0.04 * e }; }
  if (act.name === 'death') { const tp = v5649S((p - 0.26) / 0.60); return { squash: -0.04 * tp, lean: 0.06 * tp }; }
  return null;
}

// ── 포즈 적용 (P = poseKarina 로컬 각도 묶음 · 추가(delta) 방식) ──
function v5649PoseApply(act, P, t, style, sd, allyTeam) {
  if (!act || !P) return false;
  const name = act.name, p = v5649Clamp(act.p == null ? 0 : act.p, 0, 1);
  let e, w, s;

  if (name === 'hit') {
    // 피격 — 상체 뒤로 젖힘 + 왼팔 가드 경직 (~0.22s)
    e = v5649Bell(p, 0, 0.22, 0.55, 1.0);
    P.spX -= 0.16 * e; P.sp1X -= 0.085 * e; P.sp2X -= 0.055 * e; P.hdX -= 0.16 * e; P.nkX -= 0.05 * e;
    P.spY += 0.09 * e * sd; P.spZ += 0.04 * e * sd;
    P.lShX += -0.10 * e; P.lAx += -0.62 * e; P.lAz += 0.28 * e; P.lFx += -1.05 * e; P.lHx += -0.18 * e;
    P.rAx += 0.22 * e; P.rAz -= 0.14 * e; P.rFx += -0.25 * e;
    P.hipsRx -= 0.022 * e; P.hipsZ -= 0.03 * e; P.hipsY -= 0.02 * e;
    P.lUx += -0.08 * e; P.lLx += 0.16 * e; P.rUx += 0.05 * e; P.rLx += 0.10 * e; P.lFoot -= 0.08 * e; P.rFoot -= 0.10 * e;
    return true;
  }
  if (name === 'knockback') {
    // 강피격 — 몸이 뒤로 활처럼 젖혀지며 밀려남
    e = v5649Bell(p, 0, 0.18, 0.50, 1.0);
    P.spX -= 0.26 * e; P.sp1X -= 0.10 * e; P.sp2X -= 0.07 * e; P.hdX -= 0.22 * e; P.nkX -= 0.08 * e;
    P.hipsZ -= 0.10 * e; P.hipsY -= 0.03 * e; P.hipsRx -= 0.03 * e;
    P.lAx += -0.85 * e; P.lAz += -0.28 * e; P.rAx += -0.75 * e; P.rAz += 0.28 * e; P.lFx += -0.35 * e; P.rFx += -0.45 * e;
    P.lUx += -0.42 * e; P.lLx += 0.55 * e; P.lFoot -= 0.16 * e; P.rUx += 0.30 * e; P.rLx += 0.20 * e; P.rFoot -= 0.30 * e;
    return true;
  }
  if (name === 'stun') {
    // 기절 — 비틀거림/숙임 루프
    const sw = Math.sin(t * 3.4), sw2 = Math.sin(t * 2.1 + 0.6), dr = Math.sin(t * 1.3);
    P.spX += 0.16 + 0.03 * dr; P.sp1X += 0.07; P.sp2X += 0.05;
    P.spZ += 0.08 * sw; P.spY += 0.10 * sw2; P.hdX += 0.24 + 0.06 * dr; P.hdZ += 0.10 * sw; P.nkX += 0.06;
    P.hipsRz += 0.05 * sw; P.hipsRy += 0.07 * sw2; P.hipsY -= 0.055; P.hipsZ += 0.02 * sw2;
    P.lAx += 0.18 + 0.05 * dr; P.rAx += 0.18 - 0.04 * dr; P.lAz += 0.10; P.rAz -= 0.10; P.lFx += -0.18; P.rFx += -0.18;
    P.lUx += -0.10 + 0.05 * sw; P.rUx += 0.08 - 0.05 * sw; P.lLx += 0.26; P.rLx += 0.24; P.lFoot -= 0.12; P.rFoot -= 0.10;
    return true;
  }
  if (name === 'death') {
    // 쓰러짐 — 무릎 꺾임(c) → 상체 뒤로 젖히며 쓰러짐(전신 기울기는 animateKarina inner.rotation)
    const c = v5649S(p / 0.34); const f = v5649S((p - 0.28) / 0.60);
    P.hipsY -= 0.30 * c; P.lUx += -0.58 * c; P.lLx += 1.18 * c; P.rUx += -0.26 * c; P.rLx += 1.06 * c; P.lFoot -= 0.20 * c; P.rFoot -= 0.22 * c;
    P.spX -= 0.34 * f; P.sp1X -= 0.12 * f; P.sp2X -= 0.08 * f; P.hdX -= 0.26 * f; P.nkX -= 0.08 * f;
    P.lAx += -0.50 * f; P.lAz += -0.52 * f; P.rAx += -0.34 * f; P.rAz += 0.52 * f; P.lFx += -0.48 * f; P.rFx += -0.36 * f;
    return true;
  }
  if (name === 'revive') {
    // 부활 기상 — 누운 자세에서 무릎/팔로 일어섬
    const c = 1 - v5649S(p / 0.75); const u = v5649S((p - 0.55) / 0.45);
    P.hipsY -= 0.28 * c; P.lUx += -0.52 * c; P.lLx += 1.10 * c; P.rUx += -0.22 * c; P.rLx += 1.00 * c; P.lFoot -= 0.18 * c; P.rFoot -= 0.20 * c;
    P.spX += 0.28 * c - 0.08 * u; P.sp1X += 0.10 * c; P.sp2X += 0.06 * c; P.hdX += 0.20 * c - 0.12 * u; P.nkX -= 0.04 * u;
    P.lAx += -0.55 * c - 0.22 * u; P.rAx += -0.45 * c - 0.22 * u; P.lFx += -0.60 * c; P.rFx += -0.50 * c;
    return true;
  }
  if (name === 'victory') {
    // 승리 / 레벨업 — 무기·손 번쩍 환호 + 바운스
    w = v5649Bell(p, 0, 0.22, 0.82, 1.0); const bn = Math.abs(Math.sin(p * Math.PI * 3)) * w;
    P.rShX += -0.16 * w; P.rAx += -2.05 * w; P.rAz += 0.28 * w; P.rFx += -0.28 * w; P.rHx += -0.20 * w;
    P.lAx += -1.20 * w; P.lAz += -0.50 * w; P.lFx += -0.75 * w;
    P.spX += -0.14 * w; P.sp1X += -0.05 * w; P.sp2X += -0.03 * w; P.hdX += -0.26 * w; P.nkX += -0.06 * w;
    P.spY += 0.12 * Math.sin(p * Math.PI * 4) * w;
    P.hipsY += 0.035 * bn; P.lUx += -0.12 * bn; P.rUx += -0.12 * bn; P.lLx += 0.28 * bn; P.rLx += 0.28 * bn; P.lFoot -= 0.14 * bn; P.rFoot -= 0.14 * bn;
    return true;
  }
  if (name === 'dodge') {
    // 회피 — 백스텝/기울임
    e = v5649Bell(p, 0, 0.15, 0.40, 1.0);
    P.hipsZ -= 0.09 * e; P.hipsY -= 0.05 * e; P.spX -= 0.12 * e; P.spY += 0.22 * e * sd; P.spZ += 0.06 * e * sd; P.hdY += -0.18 * e * sd;
    P.lUx += -0.30 * e; P.lLx += 0.55 * e; P.rUx += 0.22 * e; P.rLx += 0.38 * e; P.lFoot -= 0.16 * e; P.rFoot -= 0.28 * e;
    P.lAx += 0.15 * e; P.rAx += 0.20 * e; P.lFx += -0.35 * e; P.rFx += -0.35 * e; P.lAz += 0.25 * e; P.rAz -= 0.25 * e;
    return true;
  }
  if (name === 'drink_potion') {
    // 물약 — 오른팔 입가 동작 + 고개 젖힘
    e = v5649Bell(p, 0, 0.20, 0.78, 1.0);
    const tip = Math.sin(Math.PI * v5649Clamp((p - 0.30) / 0.45, 0, 1));
    P.rShX += -0.12 * e; P.rAx += -1.00 * e; P.rAz += 0.24 * e; P.rFx += -1.52 * e; P.rHx += 0.30 * e; P.rHz += 0.18 * e;
    P.hdX += -0.14 * e - 0.20 * tip * e; P.nkX += -0.05 * tip * e; P.spX += -0.06 * e - 0.04 * tip * e;
    P.lAx += 0.10 * e; P.rUx += 0.05 * e; P.rLx += 0.08 * e;
    return true;
  }
  if (name === 'recall') {
    // 귀환/순간이동 주문서 영창 — 양손 앞으로 올려 문양을 그리며 부유
    e = v5649Bell(p, 0, 0.22, 0.80, 1.0); const fl = Math.sin(p * Math.PI * 4) * e;
    P.lAx += -1.15 * e; P.lAz += -0.28 * e; P.lFx += -0.45 * e + 0.12 * fl; P.lHx += -0.20 * e;
    P.rAx += -1.15 * e; P.rAz += 0.28 * e; P.rFx += -0.45 * e - 0.12 * fl; P.rHx += -0.20 * e;
    P.spX += -0.08 * e; P.sp1X += -0.04 * e; P.hdX += -0.18 * e; P.nkX += -0.05 * e;
    P.hipsY += 0.03 * e + 0.015 * Math.sin(p * 6.0) * e;
    return true;
  }
  if (name === 'boss_telegraph') {
    // 보스 예고 — 무기/양팔 치켜들고 뒤로 젖히며 떨림
    w = v5649S(p / 0.55); const sh = Math.sin(t * 34) * 0.012 * w;
    P.spX -= 0.20 * w; P.sp1X -= 0.08 * w; P.sp2X -= 0.06 * w;
    P.lAx += -1.90 * w; P.lAz += -0.25 * w; P.lFx += -0.45 * w; P.lHx += -0.20 * w;
    P.rAx += -2.00 * w; P.rAz += 0.25 * w; P.rFx += -0.45 * w; P.rHx += -0.20 * w;
    P.hdX += -0.30 * w; P.hipsY -= 0.06 * w; P.lUx += -0.16 * w; P.rUx += 0.10 * w; P.lLx += 0.30 * w; P.rLx += 0.26 * w; P.lFoot -= 0.12 * w; P.rFoot -= 0.18 * w;
    P.spZ += sh; P.hipsRx -= 0.02 * w;
    return true;
  }
  if (name === 'spawn_roar') {
    // 등장 포효 — 상체를 활처럼 젖히며 양팔 활짝
    const r = v5649Bell(p, 0, 0.25, 0.72, 1.0); const sh = Math.sin(t * 40) * 0.010 * r;
    P.spX -= 0.33 * r; P.sp1X -= 0.13 * r; P.sp2X -= 0.10 * r; P.hdX -= 0.38 * r; P.nkX += -0.10 * r;
    P.lAx += -1.18 * r; P.lAz += -1.18 * r; P.lFx += -0.42 * r; P.lHx += -0.25 * r;
    P.rAx += -1.18 * r; P.rAz += 1.08 * r; P.rFx += -0.42 * r; P.rHx += -0.25 * r;
    P.hipsY -= 0.085 * r; P.hipsZ += 0.05 * r; P.lUx += -0.20 * r; P.rUx += 0.16 * r; P.lLx += 0.40 * r; P.rLx += 0.36 * r; P.lFoot -= 0.20 * r; P.rFoot -= 0.22 * r;
    P.spY += sh; P.hdX += sh * 0.5;
    return true;
  }
  if (name === 'groggy') {
    // 그로기 / 페이즈 전환 — 깊게 숙이고 비틀거리며 떨림
    const g = v5649Bell(p, 0, 0.20, 0.75, 1.0); const sw = Math.sin(t * 2.2) * g;
    P.spX += 0.30 * g; P.sp1X += 0.12 * g; P.sp2X += 0.09 * g; P.hdX += 0.34 * g; P.nkX += 0.10 * g;
    P.spZ += 0.07 * sw + 0.02 * Math.sin(t * 11) * g; P.spY += 0.08 * sw;
    P.lAx += 0.25 * g; P.rAx += 0.25 * g; P.lAz += 0.14 * g; P.rAz -= 0.14 * g; P.lFx += -0.15 * g; P.rFx += -0.15 * g;
    P.hipsY -= 0.12 * g; P.hipsZ += 0.03 * g; P.lUx += -0.30 * g; P.rUx += 0.12 * g; P.lLx += 0.62 * g; P.rLx += 0.52 * g; P.lFoot -= 0.16 * g; P.rFoot -= 0.28 * g;
    return true;
  }
  if (name === 'cast') {
    // 시전 — 5대 직업별 전용 포즈
    const job = act.job || v5649JobOfStyle(style) || 'knight';
    if (job === 'knight') {
      // 기사·검성 — 도약·내려찍기
      const wr = v5649S((p - 0.0) / 0.32) * (1 - v5649S((p - 0.40) / 0.18));
      s = v5649S((p - 0.40) / 0.20) * (1 - v5649S((p - 0.74) / 0.26));
      const leap = Math.sin(Math.PI * v5649Clamp((p - 0.10) / 0.46, 0, 1));
      P.hipsY += 0.18 * leap - 0.12 * s;
      P.lUx += -0.34 * wr - 0.30 * leap - 0.45 * s; P.lLx += 0.40 * wr + 0.52 * leap + 0.70 * s; P.lFoot -= 0.24 * s;
      P.rUx += 0.10 * leap + 0.15 * s; P.rLx += 0.36 * leap + 0.55 * s; P.rFoot -= 0.28 * s;
      P.spX += -0.16 * wr + 0.20 * s; P.sp1X += -0.05 * wr + 0.07 * s; P.sp2X += -0.03 * wr + 0.04 * s;
      P.hdX += -0.20 * wr + 0.15 * s;
      P.rShX += -0.14 * wr - 0.14 * s; P.lShX += -0.12 * wr - 0.12 * s;
      P.rAx += -2.00 * wr + 1.50 * s; P.rAz += 0.25 * wr + 0.05 * s; P.rFx += -0.25 * wr + 0.35 * s; P.rHx += -0.20 * wr + 0.25 * s;
      P.lAx += -1.85 * wr + 1.40 * s; P.lAz += -0.25 * wr + 0.05 * s; P.lFx += -0.25 * wr + 0.30 * s;
      P.hipsZ += 0.07 * s; P.hipsRy += -0.10 * wr + 0.14 * s; P.spY += -0.12 * wr + 0.16 * s;
    } else if (job === 'mage') {
      // 마법사·성녀 — 양팔 벌려 하늘 영창
      w = v5649Bell(p, 0, 0.30, 0.72, 1.0); const pulse = Math.sin(p * Math.PI * 2) * 0.05 * w;
      P.lAx += -1.35 * w; P.lAz += -0.92 * w; P.lFx += 0.80 * w; P.lHx += -0.30 * w; P.lHz += 0.20 * w;
      P.rAx += -1.35 * w; P.rAz += 0.92 * w; P.rFx += 0.80 * w; P.rHx += -0.30 * w; P.rHz += -0.20 * w;
      P.spX += -0.15 * w; P.sp1X += -0.06 * w; P.sp2X += -0.04 * w; P.hdX += -0.28 * w; P.nkX += -0.07 * w;
      P.hipsY += 0.02 * w + pulse * 0.5; P.spY += pulse;
      P.lUx += -0.05 * w; P.rUx += 0.05 * w; P.lLx += 0.06 * w; P.rLx += 0.06 * w;
    } else if (job === 'archer') {
      // 궁수 — 몸 기울여 팽팽한 차지 사격 (V5626A 완전 당김 자세로 블렌드 + 떨림)
      w = v5649Bell(p, 0, 0.22, 0.78, 1.0);
      const D0 = V5626A.dr, S0 = V5626A.st;
      const tr = Math.sin(t * 38) * 0.012 * w;
      const ch = ['spX', 'spY', 'sp1Y', 'sp2Y', 'hipsRy', 'hipsY', 'hipsZ', 'hdX', 'hdY', 'lShX', 'lShZ', 'lAx', 'lAy', 'lAz', 'lFx', 'rShX', 'rShZ', 'rAx', 'rAy', 'rAz', 'rFx', 'rHx', 'rHz', 'lUx', 'lLx', 'lFoot', 'rUx', 'rLx', 'rFoot'];
      for (let i = 0; i < ch.length; i++) { const c = ch[i]; P[c] += (D0[c] - S0[c]) * w; }
      P.spX += 0.05 * w; P.lAx += tr; P.rAx += tr * 0.6; P.rFx += tr * 0.4; P.hipsY -= 0.015 * w;
    } else if (job === 'assassin') {
      // 암살자 — 낮게 웅크린 교차 회전 참격
      w = v5649Bell(p, 0, 0.25, 0.75, 1.0); const spin = v5649S((p - 0.28) / 0.42);
      P.hipsY -= 0.16 * w; P.spX += 0.20 * w; P.hdX += 0.10 * w - 0.14 * spin * w;
      P.lUx += -0.52 * w; P.lLx += 0.90 * w; P.rUx += 0.30 * w; P.rLx += 0.62 * w; P.lFoot -= 0.28 * w; P.rFoot -= 0.38 * w;
      P.spY += (-0.55 + 1.15 * spin) * w; P.sp1Y += (-0.18 + 0.36 * spin) * w; P.hipsRy += (-0.30 + 0.62 * spin) * w;
      P.spZ += (0.10 - 0.20 * spin) * w; P.hipsRz += (-0.04 + 0.08 * spin) * w;
      P.lAx += (-0.95 - 0.35 * spin) * w; P.rAx += (-0.95 - 0.35 * spin) * w;
      P.lAz += (0.45 - 1.35 * spin) * w; P.rAz += (-0.45 + 1.35 * spin) * w;
      P.lFx += (-0.85 + 0.55 * spin) * w; P.rFx += (-0.85 + 0.55 * spin) * w;
      P.lHx += 0.35 * w; P.rHx += 0.35 * w; P.lHz += 0.20 * w; P.rHz += -0.20 * w;
    } else if (job === 'lancer') {
      // 창병 — 뒤로 당겨 뻗는 돌진 찌르기
      const wr = v5649S((p - 0.0) / 0.30) * (1 - v5649S((p - 0.36) / 0.16));
      const th = v5649S((p - 0.36) / 0.20) * (1 - v5649S((p - 0.72) / 0.28));
      P.spY += (-0.40 * wr + 0.52 * th); P.sp1Y += (-0.14 * wr + 0.18 * th); P.sp2Y += (-0.10 * wr + 0.12 * th);
      P.spX += (0.05 * wr + 0.125 * th); P.hipsRy += (-0.18 * wr + 0.24 * th);
      P.hipsY += (-0.034 * wr - 0.074 * th); P.hipsZ += (-0.022 * wr + 0.088 * th); P.hipsRx += 0.016 * wr + 0.035 * th;
      P.hdY += (0.24 * wr - 0.18 * th); P.hdX += (0.04 * wr - 0.08 * th);
      P.rAx += 0.56 * wr - 1.70 * th; P.rAz += -0.60 * wr + 0.10 * th; P.rFx += -1.18 * wr + 1.04 * th; P.rHx += -0.40 * wr + 0.50 * th;
      P.lAx += 0.34 * wr - 1.52 * th; P.lAz += 0.22 * wr + 0.36 * th; P.lFx += -1.14 * wr + 0.98 * th; P.lHx += -0.34 * wr + 0.44 * th;
      P.rShX += 0.14 * wr - 0.18 * th; P.lShX += 0.12 * wr - 0.16 * th;
      P.lUx += -0.26 * wr - 0.72 * th; P.lLx += 0.32 * wr + 0.72 * th; P.lFoot += 0.20 * th;
      P.rUx += 0.18 * wr + 0.36 * th; P.rLx += 0.10 * wr + 0.06 * th; P.rFoot -= 0.26 * th;
    }
    return true;
  }
  return false;
}

/* ── 5등급 스킬 VFX 지름 표준 (#88791) — V5631_SKILLS 63종 전수 매핑 ── */
function v5649RawDia(sk) {
  const ss = Number(sk && sk.sheetSize) || 0;
  let raw = Math.max((ss || 1.0) * 2.2, (ss || 0.9));
  const ex = V5649_VFX_EXPLICIT[sk.id];
  if (ex) { for (let i = 0; i < ex.length; i++) if (ex[i] > raw) raw = ex[i]; }
  return raw;
}
let _v5649TierRaw = null;
function v5649TierRawRange(tier) {
  if (!_v5649TierRaw) {
    _v5649TierRaw = {};
    for (let i = 0; i < V5631_SKILLS.length; i++) {
      const sk = V5631_SKILLS[i], raw = v5649RawDia(sk);
      const R = _v5649TierRaw[sk.tier] || (_v5649TierRaw[sk.tier] = { min: Infinity, max: -Infinity });
      if (raw < R.min) R.min = raw; if (raw > R.max) R.max = raw;
    }
  }
  return _v5649TierRaw[tier] || { min: 1, max: 1 };
}
function v5649VfxCapRadius(sk) {
  const r = Number(sk && sk.radius) || 0; if (r > 0) return r;
  const T = V5649_VFX_TIER[sk && sk.tier] || V5649_VFX_TIER.common;
  return Math.max(0.9, T.wuMin / 2);   // 자기중심(radius 0) 스킬은 v5.6.48 규약 0.9wu 또는 등급 최소 반경
}
function v5649StdDia(sk) {
  if (!sk) return 0;
  const T = V5649_VFX_TIER[sk.tier] || V5649_VFX_TIER.common;
  const raw = v5649RawDia(sk), rg = v5649TierRawRange(sk.tier);
  const norm = (rg.max > rg.min) ? v5649Clamp((raw - rg.min) / (rg.max - rg.min), 0, 1) : 0;
  const want = T.wuMin + (T.wuMax - T.wuMin) * norm;
  const capDia = v5649VfxCapRadius(sk) * 2;
  return Math.max(Math.min(T.wuMin, capDia), Math.min(want, capDia));
}
function v5649FlipSide(id, rawSide, from) {
  try {
    const sk = (typeof V5631_BY_ID !== 'undefined') ? V5631_BY_ID[id] : null;
    if (!sk) return rawSide;
    const out = v5649StdDia(sk);
    if (typeof state !== 'undefined' && state) {
      const L = state.v5649FlipStd = state.v5649FlipStd || { n: 0, byId: {} };
      L.n++;
      const b = L.byId[id] || (L.byId[id] = { id: id, name: sk.name, tier: sk.tier, radius: sk.radius || 0, sheetSize: sk.sheetSize || 0, rawSide: +(Number(rawSide) || 0).toFixed(3), afterDiaWu: +out.toFixed(3), afterR: +(out / 2).toFixed(3), capR: +v5649VfxCapRadius(sk).toFixed(3), n: 0, from: from || null });
      b.n++;
    }
    return out;
  } catch (e) { return rawSide; }
}
function v5649VfxTable() {
  try {
    const rows = [];
    const tierStat = {};
    for (let i = 0; i < V5631_SKILLS.length; i++) {
      const sk = V5631_SKILLS[i], T = V5649_VFX_TIER[sk.tier] || V5649_VFX_TIER.common;
      const raw = v5649RawDia(sk);
      const capBefore = (Number(sk.radius) || 0) > 0 ? Number(sk.radius) : 0.9;   // v5.6.48 규약
      const beforeDia = Math.min(raw, capBefore * 2);
      const afterDia = v5649StdDia(sk);
      const capR = v5649VfxCapRadius(sk);
      const row = { id: sk.id, name: sk.name, tier: sk.tier, tierName: T.grade, radius: Number(sk.radius) || 0, sheetSize: Number(sk.sheetSize) || 0, sheet: sk.sheet || null,
        rawDiaWu: +raw.toFixed(3), beforeDiaWu: +beforeDia.toFixed(3), beforeH: +(beforeDia / V5649_H_WU).toFixed(2), beforeR: +(beforeDia / 2).toFixed(3),
        afterDiaWu: +afterDia.toFixed(3), afterH: +(afterDia / V5649_H_WU).toFixed(2), afterR: +(afterDia / 2).toFixed(3), capR: +capR.toFixed(3),
        bandMinWu: T.wuMin, bandMaxWu: T.wuMax, bandMinH: T.hMin, bandMaxH: T.hMax,
        inBandBefore: beforeDia >= T.wuMin - 1e-9 && beforeDia <= T.wuMax + 1e-9,
        inBandAfter: afterDia >= T.wuMin - 1e-9 && afterDia <= T.wuMax + 1e-9,
        overRadiusBefore: beforeDia / 2 > capBefore + 1e-9, overRadiusAfter: afterDia / 2 > capR + 1e-9 };
      rows.push(row);
      const S = tierStat[sk.tier] || (tierStat[sk.tier] = { tier: sk.tier, name: T.grade, n: 0, bandWu: [T.wuMin, T.wuMax], bandH: [T.hMin, T.hMax], before: { min: Infinity, max: -Infinity, sum: 0 }, after: { min: Infinity, max: -Infinity, sum: 0 }, outBefore: 0, outAfter: 0, overAfter: 0 });
      S.n++; S.before.sum += beforeDia; S.after.sum += afterDia;
      if (beforeDia < S.before.min) S.before.min = beforeDia; if (beforeDia > S.before.max) S.before.max = beforeDia;
      if (afterDia < S.after.min) S.after.min = afterDia; if (afterDia > S.after.max) S.after.max = afterDia;
      if (!row.inBandBefore) S.outBefore++; if (!row.inBandAfter) S.outAfter++; if (row.overRadiusAfter) S.overAfter++;
    }
    const tiers = Object.keys(tierStat).map(function (k) { const S = tierStat[k]; return { tier: S.tier, name: S.name, n: S.n, bandWu: S.bandWu, bandH: S.bandH,
      beforeMinWu: +S.before.min.toFixed(3), beforeMaxWu: +S.before.max.toFixed(3), beforeMeanWu: +(S.before.sum / S.n).toFixed(3),
      afterMinWu: +S.after.min.toFixed(3), afterMaxWu: +S.after.max.toFixed(3), afterMeanWu: +(S.after.sum / S.n).toFixed(3),
      outOfBandBefore: S.outBefore, outOfBandAfter: S.outAfter, overRadiusAfter: S.overAfter }; });
    return { ver: V5649_VER, hWu: V5649_H_WU, total: rows.length,
      inBandAfterN: rows.filter(function (r) { return r.inBandAfter; }).length,
      outOfBandBeforeN: rows.filter(function (r) { return !r.inBandBefore; }).length,
      outOfBandAfterN: rows.filter(function (r) { return !r.inBandAfter; }).length,
      overRadiusBeforeN: rows.filter(function (r) { return r.overRadiusBefore; }).length,
      overRadiusAfterN: rows.filter(function (r) { return r.overRadiusAfter; }).length,
      maxAfterR: Math.max.apply(null, rows.map(function (r) { return r.afterR; })),
      tiers: tiers, rows: rows };
  } catch (e) { return { error: String(e && e.message || e) }; }
}

/* ── 검증 API — window.__JIU3D__.v5649 ── */
(function () {
  'use strict';
  function v5649Finite(o) { if (o == null) return true; if (typeof o === 'number') return isFinite(o); if (typeof o === 'object') { for (const k in o) { if (Object.prototype.hasOwnProperty.call(o, k) && !v5649Finite(o[k])) return false; } return true; } return true; }
  function v5649PoseAudit() {
    const variants = [
      { name: 'cast', job: 'knight', label: 'Cast · 기사/검성 (도약·내려찍기)' },
      { name: 'cast', job: 'mage', label: 'Cast · 마법사/성녀 (양팔 벌려 하늘 영창)' },
      { name: 'cast', job: 'archer', label: 'Cast · 궁수 (기울여 차지 사격)' },
      { name: 'cast', job: 'assassin', label: 'Cast · 암살자 (웅크린 교차 회전 참격)' },
      { name: 'cast', job: 'lancer', label: 'Cast · 창병 (당겨 뻗는 돌진 찌르기)' },
      { name: 'hit', label: 'Hit · 피격 가드 경직' },
      { name: 'knockback', label: 'Knockback · 강피격 밀려남' },
      { name: 'stun', label: 'Stun · 기절 루프' },
      { name: 'death', label: 'Death · 무릎 꺾임 쓰러짐' },
      { name: 'revive', label: 'Revive · 부활 기상' },
      { name: 'victory', label: 'Victory / LevelUp · 환호' },
      { name: 'dodge', label: 'Dodge · 회피 백스텝' },
      { name: 'drink_potion', label: 'Drink Potion · 물약' },
      { name: 'recall', label: 'Recall · 귀환 영창' },
      { name: 'boss_telegraph', label: 'Boss Telegraph · 예고 치켜들기' },
      { name: 'spawn_roar', label: 'Spawn Roar · 등장 포효' },
      { name: 'groggy', label: 'Groggy / Phase · 그로기 숙임' },
    ];
    const out = [], bad = [];
    for (let i = 0; i < variants.length; i++) {
      const v = variants[i];
      const P = { spX: 0, spY: 0, spZ: 0, sp1X: 0, sp1Y: 0, sp2X: 0, sp2Y: 0, hipsRx: 0, hipsRy: 0, hipsRz: 0, hipsY: 0, hipsZ: 0, nkX: 0, hdX: 0, hdY: 0, hdZ: 0,
        lShX: 0, lShZ: 0, lAx: 0, lAy: 0, lAz: 0, lFx: 0, lFz: 0, lHx: 0, lHy: 0, lHz: 0,
        rShX: 0, rShZ: 0, rAx: 0, rAy: 0, rAz: 0, rFx: 0, rFz: 0, rHx: 0, rHz: 0,
        lUx: 0, lUz: 0, lLx: 0, lFoot: 0, rUx: 0, rUz: 0, rLx: 0, rFoot: 0 };
      let ok = false;
      try { ok = v5649PoseApply({ name: v.name, p: 0.5, job: v.job || null }, P, 1.234, v.job === 'mage' ? 'mage' : (v.job === 'archer' ? 'archer' : (v.job === 'assassin' ? 'seiren' : (v.job === 'lancer' ? 'lancer' : 'melee'))), 1, true); } catch (e) {}
      let maxAbs = 0, maxK = null, nz = 0; const ch = {};
      for (const k in P) { const a = Math.abs(P[k]); if (!isFinite(P[k])) bad.push(v.name + ':' + k); if (a > 0.0005) { nz++; ch[k] = +P[k].toFixed(3); } if (a > maxAbs) { maxAbs = a; maxK = k; } }
      out.push({ key: v.name, job: v.job || null, label: v.label, applied: !!ok, maxAbsRad: +maxAbs.toFixed(4), maxAbsDeg: +(maxAbs * 180 / Math.PI).toFixed(2), maxChannel: maxK, nonzeroChannels: nz, channels: ch });
    }
    return { variants: out.length, finiteOk: bad.length === 0, bad: bad, results: out };
  }
  function v5649RigAudit() {
    const rigged = [], non = [];
    for (const k in MODELS) {
      if (!Object.prototype.hasOwnProperty.call(MODELS, k)) continue;
      if (RIGGED_KEYS.indexOf(k) >= 0) rigged.push(k); else non.push(k);
    }
    const acts = ['hit', 'knockback', 'stun', 'death', 'boss_telegraph', 'spawn_roar', 'groggy'];
    let ex = 0; const fb = [];
    for (let i = 0; i < non.length; i++) {
      for (let j = 0; j < acts.length; j++) {
        try { const r = v5649BeastFallback({ name: acts[j], p: 0.5 }, 0.7); if (r != null && !v5649Finite(r)) ex++; } catch (e) { ex++; }
      }
      fb.push({ key: non[i], hasRig: false });
    }
    return { riggedN: rigged.length, nonRiggedN: non.length, nonRigged: non, fallbackActs: acts, nonRiggedFallback: fb, exceptions: ex };
  }
  function v5649BoneReport(key) {
    try {
      const gu = galleryUnits[key]; if (!gu || !gu.rig || !gu.rig.info) return null;
      const info = gu.rig.info, out = {}; let maxDeg = 0, maxBone = null;
      const q = new THREE.Quaternion();
      for (let i = 0; i < RIG_NAMES.length; i++) {
        const nm = RIG_NAMES[i], b = info.bones[nm], rest = info.rest[nm]; if (!b || !rest) continue;
        q.copy(b.quaternion);
        const dot = Math.abs(q.x * rest.x + q.y * rest.y + q.z * rest.z + q.w * rest.w);
        const ang = 2 * Math.acos(Math.min(1, dot)), deg = ang * 180 / Math.PI;
        if (deg > 0.05) out[nm] = { deg: +deg.toFixed(2), rad: +ang.toFixed(4) };
        if (deg > maxDeg) { maxDeg = deg; maxBone = nm; }
      }
      return { key: key, act: (info._lp && info._lp.act) || null, actP: (info._lp && info._lp.actP != null) ? info._lp.actP : null, maxBone: maxBone, maxDeg: +maxDeg.toFixed(2), bones: out };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  window.__JIU_V5649__ = {
    ver: V5649_VER,
    motions: function () {
      const hero = V5649_MOTIONS.filter(function (m) { return m.groups.indexOf('hero') >= 0; });
      const mon = V5649_MOTIONS.filter(function (m) { return m.groups.indexOf('monster') >= 0; });
      const boss = V5649_MOTIONS.filter(function (m) { return m.groups.indexOf('boss') >= 0; });
      return { newCount: hero.length + mon.length + boss.length, heroNew: hero.length, monsterNew: mon.length, bossNew: boss.length,
        heroTotal: 3 + hero.length, monsterTotal: 3 + mon.length, bossTotal: 3 + mon.length + boss.length,
        list: V5649_MOTIONS.map(function (m) { return { key: m.key, name: m.name, en: m.en, groups: m.groups.slice(), dur: m.dur, trigger: m.trigger, note: m.note }; }) };
    },
    vfxTable: v5649VfxTable,
    flipStdRec: function () { try { return state.v5649FlipStd || null; } catch (e) { return null; } },
    freeze: function (key, act, p, job) { try { state.__v5649Freeze = { key: key || null, act: act, p: p == null ? 0.5 : Number(p), job: job || null }; return state.__v5649Freeze; } catch (e) { return { error: String(e && e.message || e) }; } },
    unfreeze: function () { try { state.__v5649Freeze = null; } catch (e) {} return true; },
    boneReport: v5649BoneReport,
    events: function () { try { return (state.v5649Events || []).slice(); } catch (e) { return []; } },
    clearEvents: function () { try { state.v5649Events = []; state.v5649Last = null; } catch (e) {} return true; },
    last: function () { try { return state.v5649Last || null; } catch (e) { return null; } },
    poseAudit: v5649PoseAudit,
    rigAudit: v5649RigAudit,
    fire: function (act, p) {
      try {
        const u = karinaUnit; if (!u) return { error: 'no_leader' };
        if (act === 'cast') { v5649TriggerCast(u); return { ok: true, castJob: u.v5649CastJob }; }
        if (act === 'victory') u.v5649VictoryT = 1.1;
        else if (act === 'dodge') u.v5649DodgeT = 0.5;
        else if (act === 'drink_potion') u.v5649PotionT = 0.7;
        else if (act === 'recall') u.v5649RecallT = 0.9;
        else if (act === 'revive') u.v5649ReviveT = 0.9;
        else if (act === 'hit') u.v5649HitT = 0.22;
        else if (act === 'knockback') { u.kbT = 0.35; u.v5649KbDur = 0.35; }
        else if (act === 'stun') u.stunT = 1.5;
        v5649Log(act, u);
        return { ok: true, act: act };
      } catch (e) { return { error: String(e && e.message || e) }; }
    },
    info: function () {
      try {
        const mt = window.__JIU_V5649__.motions();
        return { ver: V5649_VER, title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
          motions: { newCount: mt.newCount, heroNew: mt.heroNew, monsterNew: mt.monsterNew, bossNew: mt.bossNew, heroTotal: mt.heroTotal, monsterTotal: mt.monsterTotal, bossTotal: mt.bossTotal },
          clock: (window.JIU_V5646_CONFIG && window.JIU_V5646_CONFIG.EL_AURA_ART) ? window.JIU_V5646_CONFIG.EL_AURA_ART : null,
          freeze: (typeof state !== 'undefined' && state.__v5649Freeze) || null,
          events: (typeof state !== 'undefined' && state.v5649Events) ? state.v5649Events.length : 0,
          errors: (window.__errors || []).length };
      } catch (e) { return { error: String(e && e.message || e) }; }
    }
  };
  function attach() { try { if (window.__JIU3D__) window.__JIU3D__.v5649 = window.__JIU_V5649__; } catch (e) {} }
  attach(); setTimeout(attach, 0); setTimeout(attach, 600); setTimeout(attach, 2200);
})();
