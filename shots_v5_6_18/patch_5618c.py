#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.18 패치 C — 2645 고대비 VFX(외곽 실루엣+고채도 코어+바닥 룬 파동+스파크 ×~1.7) · 결투장 실제 스킬/MP/VFX + 분신/소환수 참전 · 검증 API (0 크레딧)"""
import sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
changes = []

def rep(old, new, label='', count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count}, found {n} :: {old[:160]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ═══════════════════════════ 1. updateFx — 바닥 룬 파동(runewave) 종류 추가 ═══════════════════════════
rep("""    } else if (f.kind === 'runering') {
      /* v5.6.2: 3D 바닥 원근 룬 마법진 — 회전하며 확산·소멸 */
      if (f.t < 0) { f.mat.opacity = 0; }
      else {
        const p2 = clamp(f.t / f.dur, 0, 1);
        f.mesh.rotation.z = f.t * 1.8 * f.spin;
        const sc = 0.70 + 0.55 * (1 - Math.pow(1 - p2, 2.2));
        f.mesh.scale.set(sc, sc, 1);
        f.mat.opacity = Math.sin(Math.min(1, p2 * 1.2) * Math.PI) * 0.85;
      }
    }
    if (p >= 1) {""",
"""    } else if (f.kind === 'runering') {
      /* v5.6.2: 3D 바닥 원근 룬 마법진 — 회전하며 확산·소멸 */
      if (f.t < 0) { f.mat.opacity = 0; }
      else {
        const p2 = clamp(f.t / f.dur, 0, 1);
        f.mesh.rotation.z = f.t * 1.8 * f.spin;
        const sc = 0.70 + 0.55 * (1 - Math.pow(1 - p2, 2.2));
        f.mesh.scale.set(sc, sc, 1);
        f.mat.opacity = Math.sin(Math.min(1, p2 * 1.2) * Math.PI) * 0.85;
      }
    } else if (f.kind === 'runewave') {
      /* v5.6.18 (2645 · #66373): 고대비 스킬 바닥 룬 파동 — 빠르게 퍼지고 천천히 멎는 충격 룬 */
      const ee = 1 - Math.pow(1 - p, 2.4);
      const sc = lerp(f.r0, f.r1, ee);
      f.mesh.scale.set(sc, sc, 1);
      f.mesh.rotation.z = (f.mesh.rotation.z || 0) + f.spin * dt * (1 - 0.55 * p);
      const fin = Math.min(1, p / 0.12);
      f.mat.opacity = f.op * fin * Math.pow(1 - Math.max(0, (p - 0.16) / 0.84), 1.45);
    }
    if (p >= 1) {""", 'fx-runewave')

# ═══════════════════════════ 2. VFX 업그레이드 (spawnSkillVfx 교체 + 신규 헬퍼) ═══════════════════════════
i0 = s.find('function spawnSkillVfx(u, e, c, hitY) {')
i1 = s.find('function spawnProjectile(x0, z0, y0, x1, z1, y1, colorHex, dur, onHit) {')
if i0 < 0 or i1 < 0:
    print('[FAIL] spawnSkillVfx block not found', i0, i1); sys.exit(1)

NEW_VFX = r'''/* ── v5.6.11: 스킬 전용 3D VFX — 직업별 페인팅 초승달 아크 + 스킬 AoE 1겹 링 + 2겹 코어 섬광 + 기둥/불티 ──
   v5.6.18 (2645 · #66373): 고대비 시인성 강화 — 밝은 낮 배경에서도 칼같이 읽히도록
   ① 어두운 외곽 실루엣(검은 아크/링 · NormalBlending) ② 고채도 코어 아크·스타버스트 ③ 바닥 룬 파동(runewave) ④ 스파크/3D 파편 · 크기 ~1.6~2.0×(K=1.7) */
let _runeWaveGeo = null;
function spawnRuneWave(x, z, colorHex, r0, r1, dur, y, op, spin) {
  try {
    const tex = getRuneAlphaTexture();
    if (!_runeWaveGeo) _runeWaveGeo = new THREE.PlaneGeometry(2, 2);
    const mat = new THREE.MeshBasicMaterial({ map: tex, color: colorHex, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, toneMapped: false, side: THREE.DoubleSide });
    const m = new THREE.Mesh(_runeWaveGeo, mat);
    m.rotation.x = -Math.PI / 2; m.rotation.z = rand(0, Math.PI * 2);
    m.position.set(x, y != null ? y : 0.03, z);
    m.scale.set(r0, r0, 1); m.renderOrder = 5;
    scene.add(m);
    fxList.push({ kind: 'runewave', mesh: m, mat, t: 0, dur: dur || 0.62, r0: r0 || 0.4, r1: r1 || 2.4, op: op != null ? op : 0.85, spin: spin != null ? spin : 1.8 });
  } catch (e) {}
}
/* 어두운 외곽 실루엣 — 바닥 검은 링 (일반 블렌딩 · 밝은 바닥에서도 스킬 영역이 칼같이 보이게) */
function spawnDarkRing(x, z, r0, r1, dur, y, op) {
  try {
    initFxGeo();
    const T = getVfxTex();
    const mat = new THREE.MeshBasicMaterial({ map: T.ringSoft, color: 0x0a0512, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.NormalBlending, side: THREE.DoubleSide, toneMapped: false });
    const m = new THREE.Mesh(_vfxPlaneGeo, mat);
    const rot0 = rand(0, Math.PI * 2);
    m.rotation.x = -Math.PI / 2; m.rotation.z = rot0;
    m.position.set(x, y != null ? y : 0.024, z); m.scale.set(Math.max(0.08, r0), Math.max(0.08, r0), 1); m.renderOrder = 5;
    scene.add(m);
    fxList.push({ kind: 'ring', mesh: m, mat, t: 0, dur: dur || 0.5, r0: r0, r1: r1, op: op != null ? op : 0.6, rot0: rot0, spin: 0, thin: false });
  } catch (e) {}
}
/* 어두운 외곽 실루엣 아크(14% 크게 · 일반 블렌딩) + 고채도 코어 아크(Additive) 한 쌍 */
function spawnArcPlusDark(x, y, z, colorHex, scale, rot, dur, dir, o) {
  o = o || {};
  const d = dir < 0 ? -1 : 1;
  try {
    const T = getVfxTex();
    const dmat = new THREE.SpriteMaterial({ map: d < 0 ? T.arcL : T.arcR, color: 0x07030f, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.NormalBlending, rotation: rot, toneMapped: false });
    const dsp = new THREE.Sprite(dmat); dsp.renderOrder = 7; dsp.position.set(x, y - 0.012, z); dsp.scale.set(scale * 1.16 * 0.62, scale * 1.16 * 0.62, 1);
    scene.add(dsp);
    fxList.push({ kind: 'arc', sprite: dsp, mat: dmat, t: 0, dur, s0: scale * 1.16 * 0.52, s1: scale * 1.16 * (o.grow || 1.16), r0: rot - d * 0.16, r1: rot + d * (o.sweep || 1.10), op: 0.62, sxK: 1, syK: 1, dark: true });
  } catch (e) {}
  spawnSlashArc(x, y, z, colorHex, scale, rot, dur, dir, o);
}
function spawnSkillVfx(u, e, c, hitY) {
  const mc = motionClassOf(c.key);
  const cx = e.x, cz = e.z;
  const fxHex = skillRingHex(c, mc);
  const K = 1.7;   // v5.6.18 (2645 · #66373): 크기 ~1.6~2.0× 강화
  /* ⓪ 어두운 외곽 실루엣 — 밝은 낮 배경에서도 읽히도록 검은 바닥 링 먼저 */
  spawnDarkRing(cx, cz, 0.6, 2.1 * K * 0.72, 0.5, 0.024, 0.6);
  /* ① 바닥 룬 파동 2겹 (주 색 + 밝은 코어 색) */
  spawnRuneWave(cx, cz, fxHex, 0.35, (skillAoeRadius(c, mc) + 0.45) * K, 0.66, 0.030, 0.85, 1.8);
  spawnRuneWave(cx, cz, lightenHex(fxHex, 0.5), 0.22, (skillAoeRadius(c, mc) + 0.25) * K * 0.72, 0.48, 0.034, 0.72, -2.4);
  /* ② 스킬 링 1겹 — 실제 스킬 사거리(AoE) ×K */
  spawnRing(cx, cz, fxHex, 0.24, (skillAoeRadius(c, mc) + 0.12) * K, 0.58, 0.038, 0.95);
  /* ③ 고채도 코어 섬광 + 스파크 */
  spawnSpark(cx, hitY, cz, fxHex, 0.95, 0.30);
  spawnSpark(cx, hitY, cz, lightenHex(fxHex, 0.55), 0.60, 0.20);
  for (let i = 0; i < 3; i++) spawnSpark(cx + rand(-0.5, 0.5), hitY + rand(-0.18, 0.30), cz + rand(-0.22, 0.22), lightenHex(fxHex, 0.40), 0.46, 0.24);
  /* ④ 직업별 스킬 아크 ×K — 어두운 외곽 실루엣 아크 + 고채도 코어 아크 */
  if (mc === 'saint') {
    spawnArcPlusDark(cx, hitY, cz, 0xffd25a, 1.98 * K, -0.9, 0.46, 1, { grow: 1.22, sweep: 1.18 });
    spawnArcPlusDark(cx, hitY + 0.08, cz, 0xffe9a8, 1.56 * K, 0.9, 0.40, -1, { grow: 1.18, sweep: 1.12 });
  } else if (mc === 'seiren') {
    spawnArcPlusDark(cx, hitY, cz, 0x8b5cf6, 2.06 * K, -0.7, 0.46, 1, { grow: 1.22, sweep: 1.20 });
    spawnArcPlusDark(cx, hitY + 0.05, cz, 0xa78bfa, 1.62 * K, 2.1, 0.40, -1, { grow: 1.18, sweep: 1.14 });
  } else if (mc === 'mage') {
    spawnArcPlusDark(cx, hitY, cz, fxHex, 1.94 * K, 0.0, 0.46, 1, { grow: 1.20, sweep: 1.15 });
    spawnBurst(cx, hitY, cz, lightenHex(fxHex, 0.35), state.lite ? 5 : 9, 1.15, 0.09, 0.38, 0.7);
  } else {
    spawnArcPlusDark(cx, hitY, cz, fxHex, 1.84 * K, -0.55, 0.44, 1, { grow: 1.20, sweep: 1.15 });
    if (c.key === 'karina' || c.key === 'kaien' || c.key === 'bea' || c.key === 'jade') spawnArcPlusDark(cx, hitY + 0.06, cz, lightenHex(fxHex, 0.5), 1.36 * K, 1.75, 0.36, -1, { grow: 1.14, sweep: 1.10 });
  }
  /* ⑤ 시전자 발밑 짧은 스킬 기둥 + 대상 불티 + 3D 파편 스파크 */
  spawnPillar(u.x, u.z, Math.max(0.75, uBase(u) * 0.95), fxHex, 0.34, 0.22);
  spawnBurst(cx, hitY, cz, fxHex, state.lite ? 7 : 16, 1.4, 0.10, 0.48, 0.75);
  try { spawnShards(cx, hitY, cz, fxHex, state.lite ? 4 : 8, 1.4, 0, 0); } catch (e) {}
}
/* v5.6.18 (2645 · #66373 · #66629 · #66693): 세이렌 4종 액티브 스킬별 고대비 VFX —
   어두운 외곽 실루엣 + 고채도 코어 + 바닥 룬 파동 2겹 + 스파크/3D 파편 · 크기 ~1.7× */
function spawnHeroSkillVfx(u, e, c, hitY, hs) {
  const cx = e.x, cz = e.z;
  const hex = parseInt(String((hs && hs.color) || '#c07cff').replace('#', ''), 16);
  const K = 1.75, kind = (hs && hs.kind) || 'flurry';
  /* ⓪ 어두운 외곽 실루엣 */
  spawnDarkRing(cx, cz, 0.6, 2.3 * K * 0.72, 0.5, 0.024, 0.64);
  /* ① 바닥 룬 파동 2겹 */
  spawnRuneWave(cx, cz, hex, 0.40, 2.2 * K * 0.72, 0.70, 0.030, 0.90, 2.0);
  spawnRuneWave(cx, cz, lightenHex(hex, 0.5), 0.25, 1.6 * K * 0.72, 0.50, 0.034, 0.76, -2.6);
  /* ② 스킬 AoE 링 ×K */
  const rad = kind === 'ultimate' ? 2.6 : (kind === 'assassinate' ? 2.0 : (kind === 'summon' ? 1.6 : 2.2));
  spawnRing(cx, cz, hex, 0.22, rad * K * 0.62, 0.58, 0.040, 0.95);
  /* ③ 고채도 코어 + 스파크 */
  spawnSpark(cx, hitY, cz, hex, 1.05, 0.32);
  spawnSpark(cx, hitY, cz, lightenHex(hex, 0.6), 0.70, 0.20);
  for (let i = 0; i < 4; i++) spawnSpark(cx + rand(-0.55, 0.55), hitY + rand(-0.2, 0.35), cz + rand(-0.25, 0.25), lightenHex(hex, 0.4), 0.46, 0.24);
  /* ④ 스킬별 아크 (어두운 외곽 실루엣 + 고채도 코어) */
  if (kind === 'flurry') {
    spawnArcPlusDark(cx, hitY, cz, hex, 2.5 * K * 0.66, -0.7, 0.46, 1, { grow: 1.22, sweep: 1.20 });
    spawnArcPlusDark(cx, hitY + 0.05, cz, lightenHex(hex, 0.25), 2.0 * K * 0.66, 2.1, 0.40, -1, { grow: 1.18, sweep: 1.14 });
    spawnArcPlusDark(cx, hitY + 0.02, cz, hex, 1.7 * K * 0.66, 1.2, 0.38, 1, { grow: 1.16, sweep: 1.10 });
  } else if (kind === 'assassinate') {
    spawnArcPlusDark(cx, hitY, cz, hex, 2.2 * K * 0.66, 0.0, 0.34, 1, { grow: 1.30, sweep: 0.50 });
    spawnArcPlusDark(cx, hitY + 0.04, cz, 0xffd0d4, 1.5 * K * 0.66, Math.PI, 0.30, -1, { grow: 1.28, sweep: 0.50 });
    spawnPillar(cx, cz, 0.95, hex, 0.30, 0.30);
  } else if (kind === 'ultimate') {
    spawnArcPlusDark(cx, hitY, cz, hex, 2.8 * K * 0.66, -0.9, 0.50, 1, { grow: 1.26, sweep: 1.22 });
    spawnArcPlusDark(cx, hitY + 0.08, cz, 0xffd25a, 2.3 * K * 0.66, 0.9, 0.46, -1, { grow: 1.22, sweep: 1.16 });
    spawnArcPlusDark(cx, hitY + 0.04, cz, 0xf2ce6e, 1.8 * K * 0.66, 2.4, 0.40, 1, { grow: 1.18, sweep: 1.10 });
    spawnPillar(cx, cz, 1.2, hex, 0.42, 0.32);
    spawnPillar(cx, cz, 1.0, 0xffd25a, 0.36, 0.24);
  } else {   /* summon — 그림자 분신 */
    spawnBurst(cx, hitY, cz, 0x1b1030, state.lite ? 7 : 14, 1.3, 0.11, 0.55, 0.9);
    spawnBurst(cx, hitY, cz, hex, state.lite ? 7 : 14, 1.35, 0.10, 0.55, 0.85);
    spawnArcPlusDark(cx, hitY, cz, hex, 2.0 * K * 0.66, -0.5, 0.42, 1, { grow: 1.20, sweep: 1.10 });
  }
  /* ⑤ 불티 + 3D 파편 스파크 */
  spawnBurst(cx, hitY, cz, hex, state.lite ? 8 : 18, 1.5, 0.10, 0.48, 0.8);
  try { spawnShards(cx, hitY, cz, hex, state.lite ? 4 : 9, 1.5, 0, 0); } catch (e) {}
}
'''
s = s[:i0] + NEW_VFX + s[i1:]
changes.append('vfx-upgrade')

# ═══════════════════════════ 3. 결투장 — 실제 스킬/MP/VFX + 분신/소환수 참전 (#66311 · #66328) ═══════════════════════════
# 3-1. enterDuel: 분신/소환수 모델 선로딩
rep("""  return Promise.all([loadOne(ca.key), loadOne(cb.key)]).catch(() => null)
    .then(() => switchMap('duel_arena', { force: true, duel: true }))""",
"""  const _extraLoads = [];
  for (const _c of [ca, cb]) {
    if (_c.key === 'seiren' && !state.loaded.seiren) _extraLoads.push(loadOne('seiren').catch(() => null));
    if (_c.key === 'karina' && !state.loaded[KARINA_SUMMON.model]) _extraLoads.push(loadOne(KARINA_SUMMON.model).catch(() => null));
  }
  return Promise.all([loadOne(ca.key), loadOne(cb.key)].concat(_extraLoads)).catch(() => null)
    .then(() => switchMap('duel_arena', { force: true, duel: true }))""", 'enterDuel-preload')

# 3-2. makeDuelistUnit: 결투 유닛 MP·스킬 쿨타임 상태
rep("""  u.duelist = true; u.isLeader = false; u.isEnemy = false;
  u._duelCd = 0.35; u._duelSkillT = 2.6 + rand(0.2, 1.2);
  return u;
}""",
"""  u.duelist = true; u.isLeader = false; u.isEnemy = false;
  u._duelCd = 0.35; u._duelSkillT = 2.6 + rand(0.2, 1.2);
  /* v5.6.18 (#66311): 결투장 실제 스킬/MP — 결투자별 MP·스킬 쿨타임·사용 기록 */
  u.mp = comp.mpMax || 0; u.duelCds = {}; u.duelSkill = null; u.duelSkillCount = 0; u.duelSkillsUsed = [];
  return u;
}""", 'makeDuelistUnit')

# 3-3. duelOnMapApplied: 동반 참전 소환
rep("""  D.phase = 'intro'; D.introT = 0.95; D.t = 0;
  updateDuelHudUi(true);
  toast('결투장 1호 입장 — ' + ca.name + ' vs ' + cb.name, 'gold');
}""",
"""  D.phase = 'intro'; D.introT = 0.95; D.t = 0;
  /* v5.6.18 (#66311 · #66328): 결투장 동반 참전 — 세이렌 그림자 분신(50:50 · 1기 70% or 2기 각 40%) · 카리나 영혼 소환수 2기 */
  try { duelSetupAuxAllies(); } catch (e) { v56Err('duelAuxSetup', e); }
  updateDuelHudUi(true);
  toast('결투장 1호 입장 — ' + ca.name + ' vs ' + cb.name, 'gold');
}""", 'duelOnMapApplied-aux')

# 3-4. duelDamage: 스킬 배율 + 분신 패시브 보너스
rep("""function duelDamage(att, def, isSkill) {
  const c = att.comp, d = def.comp;
  let base = isSkill ? (c.skillPow || c.atk * 1.6) : c.atk;
  if (!isSkill && att.comboStep === 2) base *= 1.25;""",
"""function duelDamage(att, def, isSkill, sk) {
  const c = att.comp, d = def.comp;
  let base = isSkill ? ((c.skillPow || c.atk * 1.6) * ((sk && sk.mult) || 1)) : c.atk;
  if (c.key === 'seiren') base += seirenCloneAtkBonus();   // v5.6.18 (#66693): 내장 패시브 — 활성 분신 1기당 공격력 +1
  if (!isSkill && att.comboStep === 2) base *= 1.25;""", 'duelDamage')

# 3-5. onDuelStrike: 스킬 이름 플로터 · 스킬별 VFX · 로그
rep("""  const isSkill = !!u.castSkill;
  const c = u.comp, d = other.comp;
  if (isSkill) {
    try { const hitY0 = MODELS[other.kind].nativeH * uBase(other) * 0.62; spawnSkillVfx(u, other, c, hitY0); } catch (e) {}
  }
  const r = duelDamage(u, other, isSkill);""",
"""  const isSkill = !!u.castSkill;
  const c = u.comp, d = other.comp;
  const sk = isSkill ? (u.duelSkill || null) : null;
  const hitY0 = MODELS[other.kind].nativeH * uBase(other) * 0.62;
  if (isSkill) {
    try {
      if (sk && sk.kind === 'hero' && sk.hero) spawnHeroSkillVfx(u, other, c, hitY0, sk.hero);
      else spawnSkillVfx(u, other, c, hitY0);
    } catch (e) {}
    /* v5.6.18 (#66311): 실제 스킬 이름 플로터 (보유/장착 스킬 이름 + 등급·스킬 색) */
    try {
      const nm = (sk && sk.name) || u.skillName || (skillFirstUsable(c) || {}).name || SKILL_NAME[c.key] || '스킬';
      const uH = MODELS[u.kind].nativeH * uBase(u);
      spawnFloater(u.x, uH + 0.30, u.z, nm + '!', 'skillname', (sk && sk.color) ? sk.color : GRADES[c.grade].color, 6000 + (u.id || 0));
    } catch (e) {}
    /* 그림자 분신 액티브 → 결투장 분신 소환 (없을 때 · 50:50 랜덤) */
    if (sk && sk.kind === 'hero' && sk.hero && sk.hero.kind === 'summon') { try { if (duelAliveClonesFor(u) <= 0) duelSpawnClonesFor(u); } catch (e) {} }
  }
  const r = duelDamage(u, other, isSkill, sk);""", 'onDuelStrike-skill')

rep("""  D.hits++; D.damage[D.units[0] === u ? 'a' : 'b'] += r.dmg;
  if (D.log.length < 60) D.log.push({ t: +D.t.toFixed(2), by: c.name, dmg: r.dmg, crit: r.crit, skill: isSkill, attHp: Math.round(u.hp), defHp: Math.round(other.hp) });
  u.castSkill = false;""",
"""  D.hits++; D.damage[D.units[0] === u ? 'a' : 'b'] += r.dmg;
  if (D.log.length < 120) D.log.push({ t: +D.t.toFixed(2), by: c.name, skillName: sk ? sk.name : null, mp: sk ? sk.mp : 0, dmg: r.dmg, crit: r.crit, skill: isSkill, attHp: Math.round(u.hp), defHp: Math.round(other.hp) });
  u.castSkill = false; u.duelSkill = null;""", 'onDuelStrike-log')

# 3-6. updateDuel — 스킬 선택/MP/쿨타임 + 동반 참전 틱
rep("""        u._duelCd = (u._duelCd == null ? 0.35 : u._duelCd) - dt;
        u._duelSkillT = (u._duelSkillT == null ? 2.8 + rand(0.2, 1.2) : u._duelSkillT) - dt;
        if (u._duelCd <= 0) {
          if (u._duelSkillT <= 0) { u.castSkill = true; u._duelSkillT = 3.8 + rand(0.4, 1.2); }
          triggerDuelAttack(u);
          u._duelCd = Math.max(0.55, (c.delay || 1.0) * 0.95) + rand(0, 0.12);
        }
      }
    }
    updateDuelHudUi();
    return;
  }
  if (D.phase === 'result') {
    D.resultT += dt;
    if (D.autoExit && D.resultT >= D.autoExit) { exitDuel(); return; }
    updateDuelHudUi();
  }
}""",
"""        u._duelCd = (u._duelCd == null ? 0.35 : u._duelCd) - dt;
        u._duelSkillT = (u._duelSkillT == null ? 2.8 + rand(0.2, 1.2) : u._duelSkillT) - dt;
        /* v5.6.18 (#66311): 결투장 MP 자연 회복 + 스킬별 쿨타임 */
        if (c.mpMax) u.mp = Math.min(c.mpMax, (u.mp || 0) + 1.8 * dt);
        if (u.duelCds) for (const _dk in u.duelCds) if (u.duelCds[_dk] > 0) u.duelCds[_dk] = Math.max(0, u.duelCds[_dk] - dt);
        if (u._duelCd <= 0) {
          if (u._duelSkillT <= 0) {
            u._duelSkillT = 3.8 + rand(0.4, 1.2);
            const _sk = duelPickSkill(u);
            if (_sk) {
              u.mp = Math.max(0, (u.mp || 0) - _sk.mp);
              if (!u.duelCds) u.duelCds = {};
              u.duelCds[_sk.id] = _sk.cdMs / 1000;
              u.duelSkill = _sk; u.castSkill = true;
              u.duelSkillCount = (u.duelSkillCount || 0) + 1;
              if (!Array.isArray(u.duelSkillsUsed)) u.duelSkillsUsed = [];
              if (u.duelSkillsUsed.indexOf(_sk.name) < 0) u.duelSkillsUsed.push(_sk.name);
            } else { u.castSkill = false; u.duelSkill = null; }
          } else if (u.attackT < 0) { u.castSkill = false; }
          triggerDuelAttack(u);
          u._duelCd = Math.max(0.55, (c.delay || 1.0) * 0.95) + rand(0, 0.12);
        }
      }
    }
    /* v5.6.18 (#66311 · #66328): 동반 참전 — 그림자 분신 · 영혼 소환수 틱 + 애니메이션 */
    try { updateDuelAux(dt, t); } catch (e) { v56Err('duelAuxTick', e); }
    updateDuelHudUi();
    return;
  }
  if (D.phase === 'result') {
    D.resultT += dt;
    for (const a of (D.aux || [])) { if (a && a.unit) { a.unit.moving = false; a.unit.walkSpeed = 0; a.unit.curSpd = 0; } }
    if (D.autoExit && D.resultT >= D.autoExit) { exitDuel(); return; }
    updateDuelHudUi();
  }
}""", 'updateDuel-skill')

# 3-7. buildDuelResult: 스킬/참전 요약 포함
rep("""    hits: D.hits, damage: { a: Math.round(D.damage.a), b: Math.round(D.damage.b) }, safePct: Math.round(D.safeStop * 100) };
}""",
"""    hits: D.hits, damage: { a: Math.round(D.damage.a), b: Math.round(D.damage.b) }, safePct: Math.round(D.safeStop * 100),
    skillCasts: D.units.map(u => ({ name: u.comp.name, count: u.duelSkillCount || 0, skills: (u.duelSkillsUsed || []).slice() })),
    aux: (D.auxSummary || []).map(a => ({ owner: a.owner, key: a.key, kind: a.kind, roll: a.roll, count: a.count, pctPct: a.pctPct })) };
}""", 'buildDuelResult-data')

rep("""    '<div class=\"dc-line\">타격 ' + r.hits + '회 · 누적 피해 ' + escHtml(r.winnerName) + ' ' + r.damage.a + ' / ' + escHtml(r.loserName) + ' ' + r.damage.b + '</div>' +""",
"""    '<div class=\"dc-line\">타격 ' + r.hits + '회 · 누적 피해 ' + escHtml(r.winnerName) + ' ' + r.damage.a + ' / ' + escHtml(r.loserName) + ' ' + r.damage.b + '</div>' +
    ((r.skillCasts && r.skillCasts.some(s => s.count > 0)) ? '<div class=\"dc-line\" id=\"duelSkillLine\">실제 스킬 · MP — ' + r.skillCasts.map(s => escHtml(s.name) + ' ' + (s.count || 0) + '회' + (s.skills && s.skills.length ? ' (' + s.skills.map(escHtml).join(' · ') + ')' : '')).join(' / ') + '</div>' : '') +
    ((r.aux && r.aux.length) ? '<div class=\"dc-line\" id=\"duelAuxLine\">동반 참전 — ' + r.aux.map(a => escHtml(a.owner) + ' ' + (a.kind === 'shadow' ? ('그림자 분신 ' + a.count + '기 (' + (a.roll === 1 ? '1기 롤 · 본체 70%' : '2기 롤 · 각 40%') + ')') : ('영혼 소환수 ' + a.count + '기'))).join(' / ') + '</div>' : '') +""", 'showDuelResult-lines')

# 3-8. exitDuel: aux 정리
rep("""  for (const u of D.units) { if (!u) continue; if (u._duelOwned) { try { removeAllyUnit(u); } catch (e) {} } else { try { u.slash.visible = false; } catch (e) {} } }
  const rt = D.returnTo || {};""",
"""  /* v5.6.18: 결투장 동반 참전(그림자 분신 · 영혼 소환수) 정리 */
  try { for (const a of (D.aux || [])) { if (!a || !a.unit) continue; if (a.kind === 'shadow') removeSeirenShadow(a.unit); else if (a.kind === 'summon') removeSummonUnit(a.unit); } } catch (e) {}
  D.aux = []; D.auxSummary = [];
  try { shadowState.perms.length = 0; shadowSyncPermAlias(); shadowState.respawnT = 0; shadowState.roll = 0; } catch (e) {}
  for (const u of D.units) { if (!u) continue; if (u._duelOwned) { try { removeAllyUnit(u); } catch (e) {} } else { try { u.slash.visible = false; } catch (e) {} } }
  const rt = D.returnTo || {};""", 'exitDuel-aux-cleanup')

# 3-9. 결투 동반 참전 함수군 (duelState 선언 뒤, makeDuelistUnit 앞) 삽입
rep("""/* ── 입장 · 배치 ── */
function makeDuelistUnit(comp, x, z, yaw) {""",
"""/* ═════════════ v5.6.18 (#66311 · #66328) — 결투장 실제 스킬 · MP · 동반 참전 (세이렌 그림자 분신 / 카리나 영혼 소환수) ═════════════ */
/* 결투자 스킬 선택 — 장착/보유 실제 스킬(전용 + 스킬북 / 기사·검사 KS / 그 외 전용 1종) · MP · 스킬별 쿨타임 */
function duelPickSkill(u) {
  if (!u || !u.comp) return null;
  const c = u.comp;
  if (!u.duelCds) u.duelCds = {};
  const now = Date.now();
  const hids = HERO_SKILL_ORDER[c.key];
  if (hids && hids.length) {
    for (const id of hids) {
      const d = HERO_ACTIVE_SKILLS[id];
      if (!d || !heroLearnedSkill(c, id)) continue;
      if ((u.duelCds[id] || 0) > 0) continue;
      if (id === 'seiren_clone' && duelAliveClonesFor(u) > 0) continue;
      if ((u.mp || 0) < d.mp) continue;
      return { id: d.id, name: d.name, mp: d.mp, cdMs: d.cdMs, color: d.color, mult: d.mult, kind: 'hero', hero: d };
    }
  }
  if (KS && ksState && KS.isKnightOrSwordsman(c)) {
    const all = KS.allActivesFor(c, ksState, c.id, now) || [];
    for (const a of all) {
      if (!a.learned) continue;
      if ((u.duelCds[a.id] || 0) > 0) continue;
      if ((u.mp || 0) < a.mp) continue;
      return { id: a.id, name: a.name, mp: a.mp, cdMs: a.cdMs, color: a.color, mult: 1.25, kind: 'knight' };
    }
  }
  if ((u.duelCds.main || 0) > 0) return null;
  const mp = c.skillCost != null ? c.skillCost : 20;
  if ((u.mp || 0) < mp) return null;
  const mk = motionClassOf(c.key);
  const cdMs = Math.round(((u.isLeader ? 10.0 : 9.0) / ((GRADES[c.grade] || GRADES.common).aspd || 1)) * 1000);
  return { id: 'main', name: (SKILL_NAME && SKILL_NAME[c.key]) || '기본 스킬', mp: mp, cdMs: cdMs, color: skillRingHex(c, mk), mult: 1.0, kind: 'main' };
}
function duelAliveClonesFor(ownerU) {
  const D = duelState;
  if (!D.aux || !D.aux.length) return 0;
  return D.aux.filter(a => a.kind === 'shadow' && a.ownerUnit === ownerU && a.unit && a.unit.alive).length;
}
/* 세이렌 그림자 분신 — 결투장 소환 (50:50 랜덤 · 1기 본체 70% vs 2기 각 40%) */
function duelSpawnClonesFor(u) {
  const D = duelState;
  if (!D.units || D.units.indexOf(u) < 0 || !RIG_TEMPLATES.seiren) return 0;
  if (!D.aux) D.aux = [];
  const roll = (Math.random() < SEIREN_SHADOW.chanceOne) ? 1 : 2;
  const pct = roll === 1 ? SEIREN_SHADOW.abilityPct : SEIREN_SHADOW.abilityPctTwo;
  const dir = (u === D.units[0]) ? -1 : 1;
  let n = 0;
  for (let i = 0; i < roll; i++) {
    const sh = makeSeirenShadow('seiren'); if (!sh) break;
    sh.pct = pct; sh.rollCount = roll; sh.duelAlly = true; sh.ownerUnit = u;
    const bp = clampPosAt(u.x + dir * (0.6 + i * 0.45), u.z + (i === 0 ? 0.35 : -0.3));
    sh.x = bp.x; sh.z = bp.z; sh.homeX = sh.x; sh.homeZ = sh.z;
    syncShadowStats(sh, u.comp, true);
    shadowState.perms.push(sh);
    D.aux.push({ kind: 'shadow', ownerUnit: u, ownerIdx: D.units.indexOf(u), unit: sh, atkT: 0.5 + i * 0.25, attackT: -1, attackDur: 0.4, hitDone: true, swingDir: 1 });
    n++;
    try { spawnRing(sh.x, sh.z, SHADOW_LOOK.ring, 0.15, 1.05, 0.55, 0.03, 0.75); spawnBurst(sh.x, 0.4, sh.z, SHADOW_LOOK.ring, 6, 0.7, 0.07, 0.4, 0.5); } catch (e) {}
  }
  shadowState.roll = roll; shadowSyncPermAlias();
  D.auxSummary = (D.auxSummary || []).filter(x => x.ownerUnit !== u);
  D.auxSummary.push({ ownerUnit: u, owner: u.comp.name, key: 'seiren', kind: 'shadow', roll: roll, count: n, pctPct: Math.round(pct * 100) });
  return n;
}
function duelSetupAuxAllies() {
  const D = duelState;
  if (!D.units || D.units.length < 2) return 0;
  if (D.aux && D.aux.length) { for (const old of D.aux) { try { if (old && old.unit) { if (old.kind === 'shadow') removeSeirenShadow(old.unit); else if (old.kind === 'summon') removeSummonUnit(old.unit); } } catch (e) {} } }
  D.aux = []; D.auxSummary = [];
  try { shadowState.perms.length = 0; shadowSyncPermAlias(); } catch (e) {}
  for (const u of D.units) {
    if (!u || !u.comp) continue;
    if (u.comp.key === 'seiren') { duelSpawnClonesFor(u); }
    else if (u.comp.key === 'karina') {
      const dir = (u === D.units[0]) ? -1 : 1; let n = 0;
      for (let i = 0; i < KARINA_SUMMON.count; i++) {
        const bp = clampPosAt(u.x + dir * (0.6 + i * 0.5), u.z - 0.35 + i * 0.35);
        const su = spawnKarinaSummon(bp.x, bp.z, i); if (!su) break;
        su.duelAlly = true; su.ownerUnit = u;
        su.atk = Math.max(5, Math.round(u.comp.atk * KARINA_SUMMON.atkRatio));
        su.hpMax = Math.max(30, Math.round(u.comp.hpMax * KARINA_SUMMON.hpRatio)); su.hp = su.hpMax;
        D.aux.push({ kind: 'summon', ownerUnit: u, ownerIdx: D.units.indexOf(u), unit: su, atkT: rand(0.25, 0.7), attackT: -1, attackDur: 0.62, hitDone: true, swingDir: 1 });
        n++;
      }
      D.auxSummary.push({ ownerUnit: u, owner: u.comp.name, key: 'karina', kind: 'summon', roll: n, count: n, pctPct: 0 });
    }
  }
  return D.aux.length;
}
/* 동반 참전 틱 — 상대 결투자를 추격·공격 (피해는 주인 몫 · HP 30% 안전 중단 판정 동일) */
function updateDuelAux(dt, t) {
  const D = duelState;
  if (!D.aux || !D.aux.length) return;
  for (let ai = D.aux.length - 1; ai >= 0; ai--) {
    const a = D.aux[ai]; const un = a && a.unit;
    if (!un) { D.aux.splice(ai, 1); continue; }
    const ownerU = a.ownerUnit; const tgt = D.units[1 - a.ownerIdx];
    if (!un.alive || !ownerU || ownerU.hp <= 0) continue;
    if (!tgt || !tgt.comp || tgt.hp <= 0) continue;
    const rng = a.kind === 'shadow' ? SEIREN_SHADOW_AI.range : (KARINA_SUMMON.range * 0.9);
    const dx = tgt.x - un.x, dz = tgt.z - un.z, d = Math.hypot(dx, dz) || 0.0001;
    a.atkT -= dt;
    if (a.attackT < 0) {
      if (d > rng) {
        const sp = a.kind === 'shadow' ? (MOVE_SPD.leaderAuto * SEIREN_SHADOW_AI.chaseMul) : KARINA_SUMMON.moveSpd;
        const step = Math.min(sp * dt, d - rng + 0.02);
        if (step > 0) {
          const np = clampPosAt(un.x + dx / d * step, un.z + dz / d * step);
          un.x = np.x; un.z = np.z;
          const ty = Math.atan2(dx, dz); un.targetYaw = ty; un.yaw += shortest(ty - un.yaw) * Math.min(1, dt * 12);
          un.moving = true; un.walkSpeed = 0.95; un.curSpd = sp;
        }
      } else {
        un.moving = false; un.walkSpeed = 0; un.curSpd = 0;
        const ty = Math.atan2(dx, dz); un.targetYaw = ty; un.yaw += shortest(ty - un.yaw) * Math.min(1, dt * 14);
        if (a.atkT <= 0) {
          a.attackT = 0; a.attackDur = a.kind === 'shadow' ? SEIREN_SHADOW_AI.attackDur : 0.62;
          a.hitDone = false; a.swingDir = Math.random() < 0.5 ? 1 : -1;
          a.atkT = a.kind === 'shadow' ? rand(SEIREN_SHADOW_AI.delayMin, SEIREN_SHADOW_AI.delayMax) : KARINA_SUMMON.delay;
          if (a.kind === 'shadow') { try { if (un.slash) { un.slash.visible = true; un.slash.material.opacity = 0; } } catch (e) {} }
        }
      }
    }
    let w = 0, k = 0;
    if (a.attackT >= 0) {
      a.attackT += dt;
      const p = a.attackT / a.attackDur;
      if (p >= 1) { a.attackT = -1; }
      else {
        w = envWind(p); k = envStrike(p);
        if (!a.hitDone && p >= 0.42) {
          a.hitDone = true;
          const atkVal = a.kind === 'shadow' ? (un.atk || 3) : (un.atk || 10);
          let dmg = Math.max(1, Math.round(atkVal * rand(0.92, 1.08) * (Math.random() < 12 ? 1.5 : 1)));
          tgt.hp = Math.max(0, tgt.hp - dmg); tgt.flashT = 0.06; tgt.punchT = 0.12;
          const hitY = MODELS[tgt.kind].nativeH * uBase(tgt) * 0.62;
          const colHex = a.kind === 'shadow' ? 0x8b5cf6 : 0x5ff0c0;
          try { spawnSpark(tgt.x, hitY, tgt.z, colHex, 0.30, 0.18); } catch (e) {}
          try { spawnSlashArc(tgt.x, hitY, tgt.z, colHex, 1.05, -0.8 + (a.swingDir || 1) * 0.5, 0.26, a.swingDir || 1); } catch (e) {}
          try { spawnFloater(tgt.x + rand(-0.06, 0.06), hitY, tgt.z, String(dmg), 'skill', a.kind === 'shadow' ? '#c4b5fd' : '#7dffe0', tgt.id); } catch (e) {}
          D.hits++; D.damage[a.ownerIdx === 0 ? 'a' : 'b'] += dmg;
          if (D.log.length < 120) D.log.push({ t: +D.t.toFixed(2), by: (a.kind === 'shadow' ? '그림자 분신' : '영혼 소환수') + '(' + ownerU.comp.name + ')', ally: true, dmg: dmg, crit: false, skill: false, attHp: Math.round(ownerU.hp), defHp: Math.round(tgt.hp) });
          if (tgt.hp / Math.max(1, tgt.comp.hpMax) <= D.safeStop + 1e-6) {
            tgt.hp = Math.max(1, Math.floor(tgt.comp.hpMax * D.safeStop));
            endDuel(ownerU.comp.id, 'safe');
            return;
          }
        }
      }
    }
    if (a.kind === 'shadow') {
      un.root.position.set(un.x, 0, un.z); un.root.rotation.y = un.yaw;
      un.inner.position.set(0, 0, (a.attackT >= 0 ? 0.16 * k : 0));
      if (un.rig && un.rig.info) { try { poseKarina(un.rig.info, t, un.moving, un.phase, un.moving ? 0.95 : 0, w, k, 'seiren', a.swingDir || 1, 0, 0, a.attackT >= 0 ? 1 : 0, (a.attackT >= 0 && a.attackDur > 0) ? clamp(a.attackT / a.attackDur, 0, 1) : -1); } catch (e) {} }
      if (un.ground && un.ground.userData) { const ud = un.ground.userData; ud.rm.opacity = 0.34 + 0.10 * Math.sin(t * 3.4 + (un.phase || 0)); ud.fm.opacity = 0.26 + 0.07 * Math.sin(t * 2.6 + (un.phase || 0) * 0.7); }
    }
  }
}

/* ── 입장 · 배치 ── */
function makeDuelistUnit(comp, x, z, yaw) {""", 'duel-aux-functions')

# ═══════════════════════════ 4. 검증 API (v5.6.18) ═══════════════════════════
rep("""  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)""",
"""  /* ═════════════ v5.6.18 검증 API — P0 롤백 · 2650 미니 HUD · 2×2 스킬 4칸 · 5종 아이콘 · 분신 50:50 + 내장 패시브 · 고대비 VFX · 결투장 스킬/MP/참전 ═════════════ */
  A.v5618 = () => {
    const q = id => document.getElementById(id);
    const cs = (el) => { if (!el) return null; const c = getComputedStyle(el); return { bg: c.backgroundColor, bgImage: c.backgroundImage, border: c.borderTopWidth + ' ' + c.borderTopColor, shadow: c.boxShadow, radius: c.borderRadius }; };
    const ms = q('miniStatus'), grid = q('msSkillGrid'), buffs = q('msBuffs'), name = q('msName'), lv = q('msLv'), stat = q('msStatLine');
    const slotEls = grid ? Array.from(grid.querySelectorAll('.ms-q')) : [];
    const slots = slotEls.map(e => { const r = e.getBoundingClientRect(); const im = e.querySelector('img.ms-qic'); return { q: e.getAttribute('data-q'), kind: e.getAttribute('data-kind'), cd: e.getAttribute('data-cd'), tip: e.getAttribute('data-tip'), img: im ? im.getAttribute('src') : null, lol: !!e.querySelector('.jiu-lol'), sec: e.querySelector('.ms-qs') ? e.querySelector('.ms-qs').textContent : null, hasLock: !!e.querySelector('.ms-qs svg'), hasSweep: !!e.querySelector('.ms-qsw'), cls: e.className, border: getComputedStyle(e).borderTopColor, rect: { x: +r.left.toFixed(1), y: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) } }; });
    const passives = buffs ? Array.from(buffs.querySelectorAll('.ms-bf')).map(e => { const r = e.getBoundingClientRect(); const im = e.querySelector('img.ms-pi'); const sv = e.querySelector('svg'); return { p: e.getAttribute('data-p'), tip: e.getAttribute('data-tip'), w: +r.width.toFixed(1), h: +r.height.toFixed(1), diag: +Math.hypot(r.width, r.height).toFixed(1), img: im ? im.getAttribute('src') : null, svg: !!sv, color: sv ? getComputedStyle(sv).color : null, border: getComputedStyle(e).borderTopColor }; }) : [];
    const bars = q('msHpN') ? q('msHpN').parentElement : null;
    const gridR = grid ? grid.getBoundingClientRect() : null, rootR = ms ? ms.getBoundingClientRect() : null, barsR = bars ? bars.getBoundingClientRect() : null;
    const R = RIG_TEMPLATES.seiren && RIG_TEMPLATES.seiren.info;
    const kc = compById('karina');
    return {
      version: 'v5.6.18', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, vw: innerWidth, vh: innerHeight,
      rollback: { hasRotateFn: (typeof rotateSeirenDaggersReverse !== 'undefined'), htmlHasCall: /rotateSeirenDaggersReverse\s*\(info\)/.test(document.documentElement.innerHTML), reverseGrip: R ? (R.seirenReverseGrip || null) : null, daggerRigid: R ? (R.daggerRigid || null) : null },
      mini: { root: rootR ? { w: +rootR.width.toFixed(1), h: +rootR.height.toFixed(1) } : null, name: name ? name.textContent : '', nameHtml: name ? name.innerHTML : '', nameHasTrait: name ? !!name.querySelector('.ms-traitname') : null, nameHasTag: name ? !!name.querySelector('.ms-tag') : null, traitName: name && name.querySelector('.ms-traitname') ? name.querySelector('.ms-traitname').textContent : null, lv: lv ? lv.textContent : '', lvHasSpeed: lv ? /이속/.test(lv.textContent || '') : null, traitRow: q('msTrait') ? getComputedStyle(q('msTrait')).display : 'removed', skillsRow: q('msSkills') ? getComputedStyle(q('msSkills')).display : 'removed',
        statline: stat ? Object.assign(cs(stat), { textShadow: getComputedStyle(stat).textShadow, text: stat.textContent, hasPill: (getComputedStyle(stat).backgroundColor !== 'rgba(0, 0, 0, 0)') || parseFloat(getComputedStyle(stat).borderTopWidth) > 0 }) : null,
        barsW: barsR ? +barsR.width.toFixed(1) : null, barsPct: (barsR && rootR) ? +(barsR.width / rootR.width * 100).toFixed(1) : null, grid: gridR ? { w: +gridR.width.toFixed(1), h: +gridR.height.toFixed(1) } : null,
        slots, passives, passivesText: buffs ? buffs.textContent.trim() : '', hasPotionIcons: !!document.querySelector('#msSkills .ms-cq, #miniStatus .ms-cq'), compRoot: q('miniStatusComp') ? !q('miniStatusComp').hidden : null },
      clone: { perms: (shadowState.perms || []).map(s => ({ alive: !!s.alive, pct: s.pct, roll: s.rollCount, atk: s.atk, hpMax: s.hpMax, hp: Math.round(s.hp) })), roll: shadowState.roll, rolls: shadowState.rolls, respawnT: +shadowState.respawnT.toFixed(2), aliveCount: seirenCloneAliveCount(), atkBonus: seirenCloneAtkBonus(), baseAtk: kc ? kc.atk : null, effAtk: kc ? kc.atk + seirenCloneAtkBonus() : null, chanceOne: SEIREN_SHADOW.chanceOne, pctOne: SEIREN_SHADOW.abilityPct, pctTwo: SEIREN_SHADOW.abilityPctTwo, respawnSec: SEIREN_SHADOW.respawnSec },
      skills: { learned: (save.heroSkills && save.heroSkills.karina) || {}, defs: kc ? skillDefsOf(kc).map(d => ({ id: d.id, name: d.name, mp: d.mp })) : [], slots: kc ? heroSkillSlots(kc, karinaUnit).map(s => ({ id: s.id, kind: s.kind, cd: s.cd != null ? +(+s.cd).toFixed(2) : null, ready: s.ready, icon: s.icon || null, tip: s.tip })) : [], icons: HERO_ICONS, iconVer: HERO_ICON_VER, order: HERO_SKILL_ORDER.seiren },
      vfx: { fxList: fxList.length, runeWaves: fxList.filter(f => f.kind === 'runewave').length, arcs: fxList.filter(f => f.kind === 'arc').length, darkArcs: fxList.filter(f => f.kind === 'arc' && f.dark).length, sparks: fxList.filter(f => f.kind === 'spark').length, shards: fxList.filter(f => f.kind === 'shard').length, rings: fxList.filter(f => f.kind === 'ring').length, hasHeroSkillVfx: typeof spawnHeroSkillVfx === 'function', hasRuneWave: typeof spawnRuneWave === 'function', hasDarkRing: typeof spawnDarkRing === 'function', hasArcPlusDark: typeof spawnArcPlusDark === 'function' },
      duel: { active: !!duelState.active, phase: duelState.phase, aId: duelState.aId, bId: duelState.bId, hits: duelState.hits, damage: { a: Math.round(duelState.damage.a), b: Math.round(duelState.damage.b) }, aux: (duelState.aux || []).map(a => ({ kind: a.kind, owner: a.ownerUnit && a.ownerUnit.comp ? a.ownerUnit.comp.id : null, alive: !!(a.unit && a.unit.alive), atk: a.unit ? a.unit.atk : null, pct: a.unit ? (a.unit.pct || null) : null, x: a.unit ? +a.unit.x.toFixed(2) : null, z: a.unit ? +a.unit.z.toFixed(2) : null })), auxSummary: (duelState.auxSummary || []).map(x => ({ owner: x.owner, key: x.key, kind: x.kind, roll: x.roll, count: x.count, pctPct: x.pctPct })), units: (duelState.units || []).map(u => u && u.comp ? { id: u.comp.id, name: u.comp.name, key: u.comp.key, hp: Math.round(u.hp), hpMax: u.comp.hpMax, mp: Math.round(u.mp || 0), mpMax: u.comp.mpMax || 0, skillCount: u.duelSkillCount || 0, skillsUsed: u.duelSkillsUsed || [], cds: Object.assign({}, u.duelCds || {}) } : null), log: (duelState.log || []).slice(-14), result: duelState.result || null },
      errors: (window.__errors || []).length, loopErrN: state.loopErrN || 0,
    };
  };
  A.v5618GrantBook = (bookId, n) => { try { CS.synth.addBook(bookId, n == null ? 1 : n); try { saveNow(); } catch (e) {} if (state.sheet === 'synth') renderSheet(); return CS.synth.bookCount(bookId); } catch (e) { return -1; } };
  A.v5618BookCount = (bookId) => { try { return CS.synth.bookCount(bookId); } catch (e) { return -1; } };
  A.v5618LearnBook = (bookId) => heroLearnBookSkill(compById('karina'), bookId);
  A.v5618CloneCast = () => { const n = seirenCloneCastSummon(); return { n: n, roll: shadowState.roll, alive: seirenCloneAliveCount(), bonus: seirenCloneAtkBonus() }; };
  A.v5618ForceRoll = (v) => { const _r = Math.random; if (v) Math.random = () => 0.001; else Math.random = () => 0.999; try { shadowState.roll = 0; shadowState.respawnT = 0; for (const sh of (shadowState.perms || []).slice()) removeSeirenShadow(sh); shadowState.perms.length = 0; shadowSyncPermAlias(); ensureSeirenShadow(); } finally { Math.random = _r; } return { roll: shadowState.roll, alive: seirenCloneAliveCount(), pct: (shadowState.perms[0] || {}).pct || null, atkBonus: seirenCloneAtkBonus(), perms: (shadowState.perms || []).map(s => ({ alive: !!s.alive, pct: s.pct, atk: s.atk, hpMax: s.hpMax })) }; };
  A.v5618ForceHeroSkill = (cid, sid) => { const u = partyUnits.find(x => x.comp && x.comp.id === cid); if (!u || !u.comp) return null; if (!u.heroCd) u.heroCd = {}; u.heroCd[sid] = 0; u.mp = u.comp.mpMax; u.attackT = -1; u.skillCd = 0; const e = nearestEnemy(u, 6); if (!e) return { error: 'no_target' }; const beforeMp = u.mp; triggerAllyAttack(u, e); return { castSkill: !!u.castSkill, skillId: u.castSkillId || null, skillName: u.skillName || null, mpBefore: beforeMp, mpAfter: Math.round(u.mp), heroCd: Object.assign({}, u.heroCd || {}) }; };
  A.v5618DuelDummy = (side) => { const D = duelState; const u = D.units[side === 'b' ? 1 : 0]; if (!u || !u.comp) return null; u.hp = u.comp.hpMax; if (u.comp.mpMax) u.mp = u.comp.mpMax; u.duelCds = {}; u._duelSkillT = 0; u._duelCd = 0; return { hp: Math.round(u.hp), mp: Math.round(u.mp || 0) }; };
  A.v5618ShotVfx = (cid, sid) => { const u = partyUnits.find(x => x.comp && x.comp.id === cid) || karinaUnit; if (!u) return null; const e = enemies.find(x => !x.dying && x.hp > 0) || { x: u.x + 1.0, z: u.z, kind: u.kind, id: 9999 }; const c = u.comp; const hitY = MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) * 0.62 : 0.6; const hs = HERO_ACTIVE_SKILLS[sid]; if (hs) spawnHeroSkillVfx(u, e, c, hitY, hs); else spawnSkillVfx(u, e, c, hitY); return { fx: fxList.length, runeWaves: fxList.filter(f => f.kind === 'runewave').length, arcs: fxList.filter(f => f.kind === 'arc').length, darkArcs: fxList.filter(f => f.kind === 'arc' && f.dark).length, x: +e.x.toFixed(2), z: +e.z.toFixed(2), hitY: +hitY.toFixed(2) }; };
  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)""", 'v5618-api')

open(P, 'w', encoding='utf-8').write(s)
print('OK patch_5618c —', len(changes), 'changes:', changes)
