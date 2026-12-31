#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.26 패치 B — 전 몹 AI 풀세트 (Evade · Social Aggro · Threat · 페이즈/Telegraph · 오버레벨 감쇠)
   + 리니지W 밸런스 (리젠 표준 · 16초 틱 MP · 일반 몹 드롭 하향) (0 크레딧)"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[B:{label}] expected {n}, got {c} :: {old[:110]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ══════════════════════════════════════════════════════════════════════
#  B-0. AI 헬퍼 — v5626ThreatTarget · v5626AddThreatFromHeal · v5626Telegraph / Tick
#  (updateEnemyBattle 바로 위에 삽입)
# ══════════════════════════════════════════════════════════════════════
AI_HELPERS = r'''/* ═════════════ v5.6.26 [전 몹 AI 풀세트] — Evade · Social Aggro · Threat · 페이즈/Telegraph ═════════════
   · Evade: e._returning 복귀 중 받는 피해 0 + EVADE 플로터 · 도착 시 HP 100%·디버프·어그로 초기화
   · Social Aggro: 피격 시 반경 3.2 wu 내 같은 race 동료도 provoked (동시 어그로 상한 5)
   · Threat: e._threat = { [allyId]: score } — 딜/힐 기여도 누적 → 최고 위협 아군 타겟 전환 (검성 강제 어그로 최우선 유지)
   · Telegraph: 보스·정예 강타/범위기 전 1.0~1.4초 붉은 바닥 예고 장판 → 폭발 피해 */
const V5626_SOCIAL_R = 3.2, V5626_AGGRO_CAP = 5, V5626_THREAT_RANGE = 9.5;
const V5626_TELE = [];
function v5626ThreatTarget(e) {
  if (!e || e._returning) return null;
  const th = e._threat; if (!th) return null;
  let best = null, bs = 0;
  for (const u of partyUnits) {
    if (!u || !u.alive || !u.comp) continue;
    if (safeZoneAtWorld(u.x, u.z)) continue;
    const s = th[u.comp.id] || 0; if (!(s > 0)) continue;
    if (Math.hypot(u.x - e.x, u.z - e.z) > V5626_THREAT_RANGE) continue;
    if (e.target !== u && v5613AggroCapped(u, e)) continue;
    if (s > bs) { bs = s; best = u; }
  }
  return best;
}
function v5626AddThreat(e, cid, amount) {
  if (!e || !cid || !(amount > 0)) return;
  if (!e._threat) e._threat = {};
  e._threat[cid] = (e._threat[cid] || 0) + amount;
}
function v5626SocialAggro(e, u) {
  if (!e || !u || !u.comp || !e.enemyDef) return 0;
  const race = e.enemyDef.race; if (!race) return 0;
  let n = 0;
  for (const o of enemies) {
    if (o === e || !o || o.dying || o.hp <= 0 || o._returning) continue;
    if (o.enemyDef && (o.enemyDef.boss || o.contBoss)) continue;
    if (!o.enemyDef || o.enemyDef.race !== race) continue;
    if (Math.hypot(o.x - e.x, o.z - e.z) > V5626_SOCIAL_R) continue;
    if (o.provoked && o.target === u) continue;
    /* 동시 어그로 상한 5 — 이 아군을 이미 노리는 적이 5기면 사회적 어그로 제외 */
    let cnt = 0; for (const q of enemies) if (q && q !== o && q.target === u) cnt++;
    if (cnt >= V5626_AGGRO_CAP) continue;
    v5626AddThreat(o, u.comp.id, 1);
    if (!o.provoked) { o.provoked = true; o._socialFrom = e.id; n++; state.socialAggroN = (state.socialAggroN || 0) + 1; }
  }
  return n;
}
function v5626AddThreatFromHeal(u, amount) {
  if (!u || !u.comp || !(amount > 0)) return;
  for (const e of enemies) {
    if (!e || e.dying || e.hp <= 0 || e._returning) continue;
    if (Math.hypot(e.x - u.x, e.z - u.z) > 8) continue;
    v5626AddThreat(e, u.comp.id, amount * 0.5);
  }
}
function v5626OverlevelMul(lv, enemyLv) {
  const gap = (lv || 1) - (enemyLv || 1);
  return gap >= 11 ? 0.15 : (gap >= 8 ? 0.40 : (gap >= 5 ? 0.70 : 1));
}
function v5626Telegraph(e, x, z, radius, dur, dmgMul) {
  try {
    const geo = new THREE.CircleGeometry(radius, 40);
    const mat = new THREE.MeshBasicMaterial({ color: 0xff2a1a, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide });
    const disc = new THREE.Mesh(geo, mat); disc.rotation.x = -Math.PI / 2; disc.position.set(x, 0.035, z); disc.renderOrder = 3; disc.name = 'v5626_telegraph';
    const ringGeo = new THREE.RingGeometry(radius * 0.92, radius, 48);
    const ringMat = new THREE.MeshBasicMaterial({ color: 0xff5a3c, transparent: true, opacity: 0.8, depthWrite: false, side: THREE.DoubleSide });
    const ring = new THREE.Mesh(ringGeo, ringMat); ring.rotation.x = -Math.PI / 2; ring.position.set(x, 0.04, z); ring.renderOrder = 4;
    scene.add(disc); scene.add(ring);
    V5626_TELE.push({ e: e, x: x, z: z, radius: radius, dur: dur, t: 0, dmgMul: dmgMul || 1.35, disc: disc, ring: ring, geo: geo, ringGeo: ringGeo, mat: mat, ringMat: ringMat });
    e._casting = dur; e._teleCd = dur + 3.2;
    state.telegraphN = (state.telegraphN || 0) + 1;
    state.lastTelegraph = { kind: e.variant || e.kind, x: +x.toFixed(2), z: +z.toFixed(2), radius: radius, dur: +dur.toFixed(2), at: Date.now(), done: false };
    return true;
  } catch (err) { return false; }
}
function v5626TelegraphTick(dt) {
  if (!V5626_TELE.length) return;
  for (let i = V5626_TELE.length - 1; i >= 0; i--) {
    const T = V5626_TELE[i]; T.t += dt;
    const p = Math.min(1, T.t / T.dur);
    try { T.mat.opacity = 0.14 + 0.32 * p; T.ringMat.opacity = 0.55 + 0.45 * p; T.ring.scale.setScalar(0.5 + 0.5 * p); } catch (err) {}
    if (p >= 1) {
      try { scene.remove(T.disc); scene.remove(T.ring); T.geo.dispose(); T.ringGeo.dispose(); T.mat.dispose(); T.ringMat.dispose(); } catch (err) {}
      V5626_TELE.splice(i, 1);
      try {
        spawnRing(T.x, T.z, 0xff3b30, 0.2, T.radius * 1.6, 0.45, 0.04, 0.9);
        spawnBurst(T.x, 0.35, T.z, 0xff5a3c, 12, 1.1, 0.08, 0.5, 0.7);
        let hitN = 0;
        if (T.e && !T.e.dying) {
          const raw = (T.e.atk || 10) * T.dmgMul * rand(0.92, 1.08);
          for (const u of partyUnits) { if (!u || !u.alive) continue; if (Math.hypot(u.x - T.x, u.z - T.z) <= T.radius) { hitN++; try { damageAlly(u, raw); } catch (err) {} } }
          state.lastTelegraphHit = { kind: T.e.variant || T.e.kind, radius: T.radius, raw: Math.round(raw), hits: hitN, at: Date.now() };
        }
        if (state.lastTelegraph) state.lastTelegraph.done = true;
      } catch (err) {}
    }
  }
}
'''
rep("function updateEnemyBattle(e, dt, t) {", AI_HELPERS + "function updateEnemyBattle(e, dt, t) {", 1, 'ai-helpers')

# ══════════════════════════════════════════════════════════════════════
#  B-1. dealAllyHit — Evade · Threat · Social Aggro · 페이즈 전환
# ══════════════════════════════════════════════════════════════════════
rep("""  if (!u.comp || !e || e.dying || e.hp <= 0) return;
  const c = u.comp;
  /* v4.7 각성자 — HP 30%↓ 각성: ATK +20%·치명타 +10%·공속 +15% */""",
"""  if (!u.comp || !e || e.dying || e.hp <= 0) return;
  const c = u.comp;
  /* v5.6.26 [전 몹 AI] Evade — 복귀 중(_returning) 몹은 피해 무효 + EVADE 플로터 */
  if (e._returning) {
    try { const _ehE = MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) * 0.62 : 0.6; spawnFloater(e.x + rand(-0.05, 0.05), _ehE, e.z, 'EVADE', 'miss', '#9fd8ff', e.id); } catch (err) {}
    state.evadeN = (state.evadeN || 0) + 1;
    return;
  }
  /* v4.7 각성자 — HP 30%↓ 각성: ATK +20%·치명타 +10%·공속 +15% */""", 1, 'dealAllyHit-evade')

rep("""  ccContribAdd(e, u.isLeader ? 'hero' : 'comp', Math.min(dmg, Math.max(0, e.hp)));   // v5.5: 지휘 경험치 분배 기여도(오버킬 제외)
  e.hp -= dmg;""",
"""  ccContribAdd(e, u.isLeader ? 'hero' : 'comp', Math.min(dmg, Math.max(0, e.hp)));   // v5.5: 지휘 경험치 분배 기여도(오버킬 제외)
  /* v5.6.26 [전 몹 AI] 어그로 테이블(Threat) 누적 + 동족 인식(Social Aggro · 반경 3.2wu · 상한 5) */
  try { v5626AddThreat(e, c.id, Math.min(dmg, Math.max(1, e.hpMax || dmg))); if (!e._returning) v5626SocialAggro(e, u); } catch (err) {}
  e.hp -= dmg;
  /* v5.6.26 [전 몹 AI] 보스·정예 페이즈 전환 (HP 70% / 30%) — 광폭화 오라 · 속도 강화 */
  try {
    if ((e.enemyDef.boss || e.enemyDef.elite || e.contBoss || e.enemyDef.midBoss) && e.hp > 0 && !e._returning) {
      const _pct = e.hp / Math.max(1, e.hpMax);
      const _np = _pct <= 0.30 ? 2 : (_pct <= 0.70 ? 1 : 0);
      if (_np > (e._phase || 0)) {
        e._phase = _np; e._enraged = true; e._phaseAt = Date.now();
        const _pc = _np === 2 ? 0xff3b30 : 0xffa53b;
        const _ehp = (MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) : 0.8);
        spawnRing(e.x, e.z, _pc, 0.35, 2.6, 0.7, 0.04, 0.92);
        spawnBurst(e.x, _ehp * 0.5, e.z, _pc, 14, 1.3, 0.1, 0.7, 0.9);
        spawnFloater(e.x, _ehp + 0.32, e.z, _np === 2 ? '광폭화!' : '격노!', 'skillname', '#ff9c8a', 6200 + (e.id || 0));
        state.lastPhase = { kind: e.variant || e.kind, phase: _np, hpPct: +(_pct * 100).toFixed(1), at: Date.now() };
      }
    }
  } catch (err) {}""", 1, 'dealAllyHit-threat-phase')

# 그림자 분신 타격도 Evade/Threat 무시 방지
rep("""function seirenShadowStrike(sh) {
  const e = sh.target;
  if (!e || e.dying || e.hp <= 0) return 0;
  const d = Math.hypot(e.x - sh.x, e.z - sh.z);
  if (d > SEIREN_SHADOW_AI.range + 0.6) return 0;""",
"""function seirenShadowStrike(sh) {
  const e = sh.target;
  if (!e || e.dying || e.hp <= 0) return 0;
  if (e._returning) { try { const _ehS = MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) * 0.62 : 0.6; spawnFloater(e.x, _ehS, e.z, 'EVADE', 'miss', '#9fd8ff', e.id); } catch (err) {} return 0; }   // v5.6.26 [전 몹 AI] 복귀 중 무적
  const d = Math.hypot(e.x - sh.x, e.z - sh.z);
  if (d > SEIREN_SHADOW_AI.range + 0.6) return 0;""", 1, 'shadow-evade')

# ══════════════════════════════════════════════════════════════════════
#  B-2. updateEnemyBattle — Telegraph 정지 · 복귀 도착 풀피 리셋 · Threat 타겟 · 페이즈 속도/공속 · Telegraph 발동
# ══════════════════════════════════════════════════════════════════════
rep("""  if (e.flashT > 0) e.flashT -= dt;
  if (e.punchT > 0) e.punchT -= dt;
  e.atkT -= dt;
  // v4.6 검증용 디버그 훅: 적 AI 정지 (기본값 비활성 — 포즈·비율 촬영용)""",
"""  if (e.flashT > 0) e.flashT -= dt;
  if (e.punchT > 0) e.punchT -= dt;
  e.atkT -= dt;
  /* v5.6.26 [전 몹 AI] 붉은 장판 예고(Telegraph) 중 정지 + 예고 쿨 */
  if (e._casting > 0) { e._casting -= dt; e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.runAmt = 0; return; }
  if (e._teleCd > 0) e._teleCd -= dt;
  // v4.6 검증용 디버그 훅: 적 AI 정지 (기본값 비활성 — 포즈·비율 촬영용)""", 1, 'enemy-tele-cast-guard')

rep("""    if (_hd < 0.8) {
      e._returning = false; e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.runAmt = 0; e.wtX = null; e.wtZ = null; e._leashDone = (e._leashDone || 0) + 1;
    } else {
      const _chase = E.speed * (E.chaseMul || 1.6);""",
"""    if (_hd < 0.8) {
      /* v5.6.26 [전 몹 AI] Evade 도착 — 풀피 100% 리셋 + 디버프·어그로·페이즈 초기화 */
      e._returning = false; e.hp = e.hpMax; e.provoked = false; e.target = null; e._threat = {}; e._phase = 0; e._enraged = false;
      e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.runAmt = 0; e.wtX = null; e.wtZ = null; e._leashDone = (e._leashDone || 0) + 1; e._atkCount = 0; e._teleCd = 0; e._casting = 0;
      state.lastEvadeReset = { kind: e.variant || e.kind, hp: e.hp, hpMax: e.hpMax, at: Date.now() };
    } else {
      const _chase = E.speed * (E.chaseMul || 1.6);""", 1, 'enemy-return-fullheal')

rep("""  else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4 && !v5613AggroCapped(e.target, e)) ? e.target : nearestAlly(e, E.aggro);   // v5.6.13: 동시 어그로 제한(5) · 한 점 다굴 0""",
"""  else {
    /* v5.6.26 [전 몹 AI] 어그로 테이블(Threat) — 최고 위협 아군 타겟 전환 (검성 강제 어그로는 아래에서 최우선) */
    const _thT = v5626ThreatTarget(e);
    if (_thT) tgt = _thT;
    else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4 && !v5613AggroCapped(e.target, e)) ? e.target : nearestAlly(e, E.aggro);   // v5.6.13: 동시 어그로 제한(5) · 한 점 다굴 0
  }""", 1, 'enemy-threat-target')

rep("""      /* v5.4: 어그로/타겟 감지 = 달려오기(추격) — 1.5~1.7× 순간 가속 + 상체 전경 포즈 */
      const chase = E.speed * (E.chaseMul || 1.6);""",
"""      /* v5.4: 어그로/타겟 감지 = 달려오기(추격) — 1.5~1.7× 순간 가속 + 상체 전경 포즈 · v5.6.26 페이즈 광폭화 속도 강화 */
      const chase = E.speed * (E.chaseMul || 1.6) * (e._phase === 2 ? 1.30 : (e._phase === 1 ? 1.15 : 1));""", 1, 'enemy-chase-phase')

rep("""      e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.runAmt = 0;
      faceTarget(e, tgt.x, tgt.z, dt, 8);
      if (e.atkT <= 0 && e.attackT < 0) { e.atkT = E.cd * rand(0.9, 1.1); triggerEnemyAttack(e, tgt); }
    }
    return;""",
"""      e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.runAmt = 0;
      faceTarget(e, tgt.x, tgt.z, dt, 8);
      if (e.atkT <= 0 && e.attackT < 0) {
        const _phA = e._phase === 2 ? 0.75 : (e._phase === 1 ? 0.88 : 1);
        let _teleDone = false;
        /* v5.6.26 [전 몹 AI] 보스·정예 Telegraph — 강타/범위기 전 1.0~1.4초 붉은 장판 예고 */
        if ((E.boss || E.elite || e.contBoss || E.midBoss) && !e._returning && (e._teleCd || 0) <= 0 && ((e._atkCount || 0) >= 2 || Math.random() < 0.35)) {
          const _dur = clamp(1.0 + Math.random() * 0.4, 1.0, 1.4);
          const _rad = (E.boss || e.contBoss) ? 2.0 : 1.5;
          _teleDone = v5626Telegraph(e, tgt.x, tgt.z, _rad, _dur, (E.boss || e.contBoss) ? 1.5 : 1.3);
          if (_teleDone) e._atkCount = 0;
        }
        if (!_teleDone) { e._atkCount = (e._atkCount || 0) + 1; e.atkT = E.cd * rand(0.9, 1.1) * _phA; triggerEnemyAttack(e, tgt); }
      }
    }
    return;""", 1, 'enemy-telegraph-trigger')

# updateBattle 안에서 TelegraphTick 호출
rep("""  updateSpawns(dt);
  autoGreenTick();
  updateLeaderBattle(dt, t);""",
"""  updateSpawns(dt);
  try { v5626TelegraphTick(dt); } catch (e) {}
  autoGreenTick();
  updateLeaderBattle(dt, t);""", 1, 'telegraph-tick-call')

# ══════════════════════════════════════════════════════════════════════
#  B-3. 오버레벨 EXP · 드롭 감쇠 (+5~7 70% · +8~10 40% · +11+ 15%)
# ══════════════════════════════════════════════════════════════════════
rep("""    const Lc = karinaUnit && karinaUnit.comp;
    const xpMul = Lc ? zoneXpDeltaMul(Lc.lv, zK) : 0;
    if (alive.length && xpMul > 0) {""",
"""    const Lc = karinaUnit && karinaUnit.comp;
    /* v5.6.26 [전 몹 AI] 오버레벨 EXP 감쇠 — 플레이어 Lv − 몹 Lv +5~7 = 70% · +8~10 = 40% · +11+ = 15% */
    const _ovXpMul = Lc ? v5626OverlevelMul(Lc.lv, e.enemyLvl) : 1;
    const xpMul = Lc ? zoneXpDeltaMul(Lc.lv, zK) * _ovXpMul : 0;
    if (alive.length && xpMul > 0) {""", 1, 'overlevel-exp-cmd')

rep("""  } else {
    for (const u of partyUnits) { if (u.alive && u.comp) addExp(u, baseExp, zK); }
  }
  const lumenGain = lootMul <= 0 ? 0 : Math.max(1, Math.round(baseLumen * lootMul * (killer && killer.comp ? killer.comp.lumenMul : 1)));""",
"""  } else {
    for (const u of partyUnits) { if (u.alive && u.comp) addExp(u, baseExp * v5626OverlevelMul(u.comp.lv, e.enemyLvl), zK); }
  }
  const lumenGain = lootMul <= 0 ? 0 : Math.max(1, Math.round(baseLumen * lootMul * (killer && killer.comp ? killer.comp.lumenMul : 1)));""", 1, 'overlevel-exp-plain')

rep("""  const pct = (v, cap) => Math.min(cap, v * lootMul * dropM);
  // 확정 보상 (정예/보스/황금 슬라임 등)""",
"""  /* v5.6.26 [전 몹 AI] 오버레벨 드롭 감쇠 (+5~7 70% · +8~10 40% · +11+ 15%) — 확정 드롭·도감 정수는 유지 */
  const _ovDrop = v5626OverlevelMul((killer && killer.comp) ? (killer.comp.lv || 1) : 1, e.enemyLvl);
  const pct = (v, cap) => Math.min(cap, v * lootMul * dropM * _ovDrop);
  /* v5.6.26 [리니지W 밸런스] 일반 몹 드롭 하향 — 장비 ×0.45 (0.5~1.0% 상한) · 주문서/강화석 ×0.33 (주문서 0.17~0.33% · 강화석 0.10~0.27%) · 물약·정예/보스 확정 유지 */
  const _isNormMob = !(E.elite || E.boss || E.lucky || E.midBoss || e.contBoss);
  const _normGear = v => _isNormMob ? Math.min(1.0, v * 0.45) : v;
  const _normScroll = v => _isNormMob ? Math.min(0.33, v * 0.33) : v;
  const _normStone = v => _isNormMob ? Math.min(0.27, v * 0.33) : v;
  // 확정 보상 (정예/보스/황금 슬라임 등)""", 1, 'rollLoot-multipliers')

rep("""  if (X.gearPct && Math.random() * 100 < pct(X.gearPct, DROP_CAPS.gearPctMax)) addGear(rollRarityFromTable(table));
  if (X.scrollPct && Math.random() * 100 < pct(X.scrollPct, DROP_CAPS.scrollPctMax)) addScroll();""",
"""  if (X.gearPct && Math.random() * 100 < pct(_normGear(X.gearPct), DROP_CAPS.gearPctMax)) addGear(rollRarityFromTable(table));
  if (X.scrollPct && Math.random() * 100 < pct(_normScroll(X.scrollPct), DROP_CAPS.scrollPctMax)) addScroll();""", 1, 'rollLoot-extra')

rep("""  if (D.gearPct && Math.random() * 100 < pct(D.gearPct, DROP_CAPS.gearPctMax)) addGear(rollRarityFromTable(table));
  if (D.scrollPct && Math.random() * 100 < pct(D.scrollPct, DROP_CAPS.scrollPctMax)) addScroll();
  if (D.stonePct && Math.random() * 100 < pct(D.stonePct, DROP_CAPS.stonePctMax)) { save.stones++; gotStone++; }""",
"""  if (D.gearPct && Math.random() * 100 < pct(_normGear(D.gearPct), DROP_CAPS.gearPctMax)) addGear(rollRarityFromTable(table));
  if (D.scrollPct && Math.random() * 100 < pct(_normScroll(D.scrollPct), DROP_CAPS.scrollPctMax)) addScroll();
  if (D.stonePct && Math.random() * 100 < pct(_normStone(D.stonePct), DROP_CAPS.stonePctMax)) { save.stones++; gotStone++; }""", 1, 'rollLoot-normal')

# ══════════════════════════════════════════════════════════════════════
#  B-4. 리니지W 리젠 표준 — 일반 12~20초 · 핫플/던전 8~14초 · 정예 240~360초 · 황금 슬라임 30~60초 · 캠프 전멸 6~10초 가속 · 0.5초 페이드인/지면 상승
# ══════════════════════════════════════════════════════════════════════
rep("const SPAWN_RULES_HW = { normalMin: 1.4, normalMax: 2.8, edgeWaitMax: 2, campMinDist: 0.40 };   // v5.6.9: 관문길 리젠 3~8초 → 1.4~2.8초 단축 · 화면 중앙 대기 2회",
    "const SPAWN_RULES_HW = { normalMin: 8, normalMax: 14, edgeWaitMax: 2, campMinDist: 0.40 };   // v5.6.26 [리니지W 리젠 표준]: 핫플/던전 8~14초 (v5.6.9 1.4~2.8초 과속 폐기)", 1, 'spawn-rules-hw')
rep("const SPAWN_RULES_CIT = { normalMin: 1.4, normalMax: 2.8, edgeWaitMax: 2, campMinDist: 0.42 };",
    "const SPAWN_RULES_CIT = { normalMin: 8, normalMax: 14, edgeWaitMax: 2, campMinDist: 0.42 };   // v5.6.26 [리니지W 리젠 표준]: 던전 8~14초", 1, 'spawn-rules-cit')
rep("const SPAWN_RULES = { normalMin: 3, normalMax: 6, eliteMin: 24, eliteMax: 48, luckyMin: 20, luckyMax: 34, spawnMinDist: 1.25, edgeWaitMax: 4, campMinDist: 0.92 };",
    "const SPAWN_RULES = { normalMin: 12, normalMax: 20, eliteMin: 240, eliteMax: 360, luckyMin: 30, luckyMax: 60, campWipeMin: 6, campWipeMax: 10, spawnMinDist: 2.0, edgeWaitMax: 4, campMinDist: 0.92 };   // v5.6.26 [리니지W 리젠 표준]: 일반 12~20초 · 정예/네임드 4~6분 · 황금 슬라임 30~60초 · 캠프 전멸 6~10초 가속 · 코앞 최소 2.0wu", 1, 'spawn-rules')

rep("""function respawnDelayFor(E) {
  if (!E) return rand(SPAWN_RULES.normalMin, SPAWN_RULES.normalMax);
  if (E.boss) return state.map === 'boss_catacomb' ? BOSS_ROOM_CATACOMB.respawn : BOSS_ROOM.respawn;
  if (E.elite) return 3600;   // v5.6.2 (#57068): ★ 정예 리스폰 1시간 (v90 확정 쿨타임) — save.eliteCdUntil 절대시각 영속
  if (E.lucky) return rand(SPAWN_RULES.luckyMin, SPAWN_RULES.luckyMax);""",
"""function respawnDelayFor(E) {
  if (!E) return rand(SPAWN_RULES.normalMin, SPAWN_RULES.normalMax);
  if (E.boss) return state.map === 'boss_catacomb' ? BOSS_ROOM_CATACOMB.respawn : BOSS_ROOM.respawn;
  if (E.elite) return rand(SPAWN_RULES.eliteMin, SPAWN_RULES.eliteMax);   // v5.6.26 [리니지W 리젠 표준]: 정예/네임드 240~360초 (4~6분 · v5.6.2 1시간 폐기)
  if (E.lucky) return rand(SPAWN_RULES.luckyMin, SPAWN_RULES.luckyMax);""", 1, 'respawn-elite')

rep("""  if (e.slotIdx != null && e.slotIdx >= 0 && spawner.slots[e.slotIdx] && spawner.slots[e.slotIdx].aliveEnemy === e) {
    const sl = spawner.slots[e.slotIdx];
    sl.aliveEnemy = null; sl.respawnT = respawnDelayFor(E); sl.kind = null;
    if (E && E.elite) { try { save.eliteCdUntil = Date.now() + 3600 * 1000; sl.respawnT = 3600; saveNow(); } catch (e2) {} }   // v5.6.2: ★ 정예 1시간 쿨타임 영속
  }""",
"""  if (e.slotIdx != null && e.slotIdx >= 0 && spawner.slots[e.slotIdx] && spawner.slots[e.slotIdx].aliveEnemy === e) {
    const sl = spawner.slots[e.slotIdx];
    let _rd = respawnDelayFor(E);
    /* v5.6.26 [리니지W 리젠 표준] 캠프 전멸 시 6~10초 가속 리젠 (일반 몹만) */
    if (!(E && (E.elite || E.boss || E.lucky || E.midBoss || e.contBoss))) {
      let _aliveInCamp = 0;
      for (const s2 of spawner.slots) { if (s2 === sl) continue; if (s2.camp === sl.camp && s2.aliveEnemy && !s2.aliveEnemy.dying) _aliveInCamp++; }
      if (_aliveInCamp === 0) { _rd = rand(SPAWN_RULES.campWipeMin, SPAWN_RULES.campWipeMax); state.lastCampWipe = { camp: sl.camp, at: Date.now(), respawn: +_rd.toFixed(2) }; }
    }
    sl.aliveEnemy = null; sl.respawnT = _rd; sl.kind = null;
    if (E && E.elite) { try { const _eDel = rand(SPAWN_RULES.eliteMin, SPAWN_RULES.eliteMax); save.eliteCdUntil = Date.now() + _eDel * 1000; sl.respawnT = _eDel; saveNow(); } catch (e2) {} }   // v5.6.26: 정예 4~6분 쿨타임 영속
  }""", 1, 'killEnemy-respawn-campwipe')

rep("""    e.fieldSpawn = true; e.fadeT = 0; e.fadeDur = 0.9;""",
    """    e.fieldSpawn = true; e.fadeT = 0; e.fadeDur = 0.5;   // v5.6.26: 0.5초 페이드인 + 지면 상승 등장 연출""", 1, 'field-spawn-fade05')

# animateUnit — 페이드인 + 지면 상승
rep("""  } else {
    u.root.position.set(u.x, 0, u.z); u.root.rotation.y = u.yaw;
  }
  // Contact AO · 등급 오라 스케일 (v4.6: 전투 필드 시각 스케일 반영)""",
"""  } else {
    /* v5.6.26: 필드 몹 0.5초 페이드인 — 지면 아래(-0.30)에서 스르륵 올라오며 등장 */
    const _riseY = (u.isEnemy && u.fadeT != null && u.fadeT < 1) ? (-0.30 * Math.pow(1 - u.fadeT, 2)) : 0;
    u.root.position.set(u.x, _riseY, u.z); u.root.rotation.y = u.yaw;
  }
  // Contact AO · 등급 오라 스케일 (v4.6: 전투 필드 시각 스케일 반영)""", 1, 'animate-rise')

# ══════════════════════════════════════════════════════════════════════
#  B-5. 16초 틱 MP 회복 (전투 기본 +2.5/16초 + mpRegen 1당 +1/16초 · 비전투 1.8×) — 결투장 동일
# ══════════════════════════════════════════════════════════════════════
rep("""  if (u.outOfCombatT > 3.2) {
    /* v4.7: 회복 정수(성향 regenAdd · 세공 옵션 regen/mpRegen) 반영 */
    u.hp = Math.min(c.hpMax, u.hp + c.hpMax * 0.05 * dt * (c.healMul || 1) + (c.regen || 0) * c.hpMax * 0.005 * dt);
    u.mp = Math.min(c.mpMax, u.mp + c.mpMax * 0.045 * dt * (c.mpRegenMul || 1) + (c.mpRegen || 0) * 0.8 * dt);
  } else {
    u.mp = Math.min(c.mpMax, u.mp + 0.44 * (c.mpRegenMul || 1) * dt + (c.mpRegen || 0) * 0.8 * dt);
    if (c.regen) u.hp = Math.min(c.hpMax, Math.max(1, u.hp + c.regen * c.hpMax * 0.005 * dt));
  }""",
"""  const _inCombat = !(u.outOfCombatT > 3.2);
  if (!_inCombat) {
    /* v4.7: 회복 정수(성향 regenAdd · 세공 옵션 regen/mpRegen) 반영 — HP 회복만 유지 */
    u.hp = Math.min(c.hpMax, u.hp + c.hpMax * 0.05 * dt * (c.healMul || 1) + (c.regen || 0) * c.hpMax * 0.005 * dt);
  } else if (c.regen) {
    u.hp = Math.min(c.hpMax, Math.max(1, u.hp + c.regen * c.hpMax * 0.005 * dt));
  }
  /* v5.6.26 [리니지W 밸런스] 16초 틱 MP 회복 — 전투 중 기본 +2.5/16초 + c.mpRegen 1당 +1/16초 (mpRegenMul) · 비전투 1.8× (기존 초당 4.5% 과회복 제거!) */
  u.mpTickT = (u.mpTickT || 0) + dt;
  if (u.mpTickT >= 16) {
    u.mpTickT -= 16;
    const _mpBase = _inCombat ? 2.5 : 4.5;
    const _mpGain = (_mpBase + (c.mpRegen || 0)) * (c.mpRegenMul || 1);
    u.mp = Math.min(c.mpMax, u.mp + _mpGain);
    state.lastMpTick = { id: c.id, name: c.name, inCombat: _inCombat, gain: +_mpGain.toFixed(2), mp: Math.round(u.mp), at: Date.now() };
  }""", 1, 'mp-16s-tick')

rep("""        /* v5.6.18 (#66311): 결투장 MP 자연 회복 + 스킬별 쿨타임 */
        if (c.mpMax) u.mp = Math.min(c.mpMax, (u.mp || 0) + 1.8 * dt);""",
"""        /* v5.6.18 (#66311): 결투장 MP 회복 + 스킬별 쿨타임 · v5.6.26: 16초 틱 통일 (기본 +2.5 + mpRegen) */
        if (c.mpMax) { u._mpTick = (u._mpTick || 0) + dt; if (u._mpTick >= 16) { u._mpTick -= 16; u.mp = Math.min(c.mpMax, (u.mp || 0) + 2.5 + (c.mpRegen || 0)); } }""", 1, 'duel-mp-tick')

# 물약 회복 시 힐 어그로 누적 (usePotion · 자동 물약)
rep("""  const healed = potionHealValue(kind, c);
  if (!isMp) u.hp = Math.min(c.hpMax, u.hp + healed); else u.mp = Math.min(c.mpMax, u.mp + healed);""",
"""  const healed = potionHealValue(kind, c);
  if (!isMp) u.hp = Math.min(c.hpMax, u.hp + healed); else u.mp = Math.min(c.mpMax, u.mp + healed);
  try { if (!isMp) v5626AddThreatFromHeal(u, healed); } catch (e) {}   // v5.6.26 [전 몹 AI] 힐 기여도 → 어그로 테이블 누적""", 1, 'potion-threat')

rep("""      save.pots.red--;
      const healed = potionHealValue('red', c);
      u.hp = Math.min(c.hpMax, u.hp + healed);
      u.potCdHp = 0.8;""",
"""      save.pots.red--;
      const healed = potionHealValue('red', c);
      u.hp = Math.min(c.hpMax, u.hp + healed);
      try { v5626AddThreatFromHeal(u, healed); } catch (e) {}
      u.potCdHp = 0.8;""", 1, 'autopot-red-threat')

rep("""      save.pots.hi--;
      const healed = potionHealValue('hi', c);
      u.hp = Math.min(c.hpMax, u.hp + healed);
      u.potCdHp = 0.8;""",
"""      save.pots.hi--;
      const healed = potionHealValue('hi', c);
      u.hp = Math.min(c.hpMax, u.hp + healed);
      try { v5626AddThreatFromHeal(u, healed); } catch (e) {}
      u.potCdHp = 0.8;""", 1, 'autopot-hi-threat')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)
