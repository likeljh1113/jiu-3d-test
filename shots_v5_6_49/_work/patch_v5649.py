#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.49 패치 — index.html 에 (1) 세아 성역 장판 v2 드롭인 (2) 17종 액션 모션 세트 (3) 5등급 스킬 VFX 지름 표준 반영."""
import os, sys, shutil, re, datetime

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = os.path.join(ROOT, 'shots_v5_6_49', '_work')
SRC = os.path.join(ROOT, 'index.html')
MOD = os.path.join(W, 'v5649_module.js')

html = open(SRC, encoding='utf-8').read()
orig_len = len(html)
log = []


def rep(old, new, n=1, tag=''):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit('PATCH FAIL [%s]: expected %d got %d :: %r' % (tag, n, c, old[:120]))
    html = html.replace(old, new)
    log.append('%s OK (%d)' % (tag, n))


# ── 1) 버전 문자열 v5.6.48 → v5.6.49 (표시 4곳) ──
rep('<title>《JIU ONLINE》 3D · v5.6.48 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.49 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.48</span>', '<span class="hud-badge">3D · v5.6.49</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.48</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.49</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.48 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.48 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.49 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.49 · ' + label);", 1, 'title_fn')

# ── 2) 세아 성역 장판 v2 드롭인 (코드 수정 0줄 호환 · 경로/캐시버스트만 v5649) ──
rep("EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v5648.webp?v=5648',",
    "EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v5649.webp?v=5649',", 1, 'aura_art')
v2src = '/workspace/work/aden-idle-rpg/art_20270102_sea_sanctuary_aura_v2/sea_aura_v2_rgba.webp'
v2dst = os.path.join(ROOT, 'assets/vfx/sea_sanctuary_aura_v5649.webp')
shutil.copyfile(v2src, v2dst)
log.append('aura v2 webp copied → %s (%d bytes)' % (v2dst, os.path.getsize(v2dst)))

# ── 3) 전체 에셋 캐시버스트 ?v=5648 → ?v=5649 ──
c48 = html.count('?v=5648')
if c48 < 50:
    raise SystemExit('cachebust count too low: %d' % c48)
html = html.replace('?v=5648', '?v=5649')
log.append('cachebust ?v=5648→5649 OK (%d)' % c48)

# ── 4) v5.6.49 모듈 삽입 (v5.6.48 블록 직전 · 상위 스코프 함수 선언) ──
mod = open(MOD, encoding='utf-8').read()
# 중첩 블록 주석 금지 검사: 모듈 자체에 /* 안에 /* 가 없는지
depth = 0
i = 0
while i < len(mod) - 1:
    if mod[i:i + 2] == '/*':
        if depth > 0:
            raise SystemExit('NESTED BLOCK COMMENT in module at %d' % i)
        depth += 1; i += 2; continue
    if mod[i:i + 2] == '*/':
        if depth == 0:
            raise SystemExit('STRAY */ in module at %d' % i)
        depth -= 1; i += 2; continue
    i += 1
if depth != 0:
    raise SystemExit('UNCLOSED BLOCK COMMENT in module')
anchor48 = '/* ═════════════ v5.6.48 — 3009 스탯 줄 잘림 해소 · 3026 휠 GPU 가속 CSS · 성향 201종/세아 서사·인연 검증 · 스킬북 종류별 ×1 체험 지급 ═════════════ */'
rep(anchor48, mod + '\n' + anchor48, 1, 'module_insert')

# ── 5) poseKarina 시그니처에 act 파라미터 추가 ──
rep('function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam) {',
    'function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam, act) {', 1, 'pose_sig')

# ── 6) poseKarina 액션 포즈 블록 (궁수 활 손목 보정 직전 = 모든 스타일 클램프 뒤) ──
anchor_bow = '  /* ═══ v5.6.26: 궁수(5종 공통) «활 수직 유지» 손목 보정 — 왼손 3축(lHx,lHy,lHz)을 역산 ═══'
pose_block = r'''  /* ═══ v5.6.49 — 리니지W급 액션 모션 세트 (신규 17종) 적용: 기본 스타일 포즈 뒤에 추가(delta) ═══ */
  if (act && act.name && typeof v5649PoseApply === 'function') {
    const _P49 = { spX: spX, spY: spY, spZ: spZ, sp1X: sp1X, sp1Y: sp1Y, sp2X: sp2X, sp2Y: sp2Y, hipsRx: hipsRx, hipsRy: hipsRy, hipsRz: hipsRz, hipsY: hipsY, hipsZ: hipsZ, nkX: nkX, hdX: hdX, hdY: hdY, hdZ: hdZ,
      lShX: lShX, lShZ: lShZ, lAx: lAx, lAy: lAy, lAz: lAz, lFx: lFx, lFz: lFz, lHx: lHx, lHy: lHy, lHz: lHz,
      rShX: rShX, rShZ: rShZ, rAx: rAx, rAy: rAy, rAz: rAz, rFx: rFx, rFz: rFz, rHx: rHx, rHz: rHz,
      lUx: lUx, lUz: lUz, lLx: lLx, lFoot: lFoot, rUx: rUx, rUz: rUz, rLx: rLx, rFoot: rFoot };
    let _applied49 = false;
    try { _applied49 = v5649PoseApply(act, _P49, t, style, sd, allyTeam); } catch (e49p) {}
    if (_applied49) {
      spX = _P49.spX; spY = _P49.spY; spZ = _P49.spZ; sp1X = _P49.sp1X; sp1Y = _P49.sp1Y; sp2X = _P49.sp2X; sp2Y = _P49.sp2Y;
      hipsRx = _P49.hipsRx; hipsRy = _P49.hipsRy; hipsRz = _P49.hipsRz; hipsY = _P49.hipsY; hipsZ = _P49.hipsZ; nkX = _P49.nkX; hdX = _P49.hdX; hdY = _P49.hdY; hdZ = _P49.hdZ;
      lShX = _P49.lShX; lShZ = _P49.lShZ; lAx = _P49.lAx; lAy = _P49.lAy; lAz = _P49.lAz; lFx = _P49.lFx; lFz = _P49.lFz; lHx = _P49.lHx; lHy = _P49.lHy; lHz = _P49.lHz;
      rShX = _P49.rShX; rShZ = _P49.rShZ; rAx = _P49.rAx; rAy = _P49.rAy; rAz = _P49.rAz; rFx = _P49.rFx; rFz = _P49.rFz; rHx = _P49.rHx; rHz = _P49.rHz;
      lUx = _P49.lUx; lUz = _P49.lUz; lLx = _P49.lLx; lFoot = _P49.lFoot; rUx = _P49.rUx; rUz = _P49.rUz; rLx = _P49.rLx; rFoot = _P49.rFoot;
    }
  }
'''
rep(anchor_bow, pose_block + anchor_bow, 1, 'pose_block')

# ── 7) animateKarina 머리 — 틱 + 리깅 사망/부활 Death·Revive 모션 ──
old_head = '''function animateKarina(u, dt, t, s) {
  if (u.isEnemy && u.dying) return;   // v4.6: 리깅 몬스터 사망 연출은 updateEnemyBattle 담당 (inner 변환 덮어쓰기 방지)
  if (!u.alive) {
    // 쓰러짐 자세
    u.inner.position.set(0, 0.05, 0);
    u.inner.rotation.set(-1.32, 0, 0);
    u.inner.scale.setScalar(s);
    u.slash.visible = false;
    return;
  }
'''
new_head = '''function animateKarina(u, dt, t, s) {
  /* v5.6.49: 모션 타이머 감소(피격/넉백/기절 엣지 포함) */
  try { v5649TickUnit(u, dt); } catch (e49t) {}
  if (u.isEnemy && u.dying) {
    /* v5.6.49 Death — 리깅 몬스터: 무릎 꺾임(본 포즈) + 천천히 뒤로 쓰러짐(inner 기울기). 무골격 9종은 updateEnemyBattle 폴백 유지 */
    const _p49d = clamp((u.dieT || 0) / 1.0, 0, 1), _tip49 = smooth01(clamp((_p49d - 0.26) / 0.60, 0, 1));
    u.inner.position.set(0, 0.05 - 0.08 * _p49d, 0);
    u.inner.rotation.set(-1.38 * _tip49, 0, 0);
    u.inner.scale.setScalar(s * (1 - 0.08 * _p49d));
    u.slash.visible = false;
    if (u.rig && u.rig.info) { try { poseKarina(u.rig.info, t, false, 0, 0, 0, 0, motionKindOf(u), 1, 0, 0, 0, -1, true, { name: 'death', p: _p49d }); } catch (e49e) {} }
    return;
  }
  if (!u.alive) {
    // v5.6.49 Death — 아군 리깅: 무릎 꺾이며 천천히 뒤로 쓰러짐 (0.9초)
    try { u.v5649DeadT = (u.v5649DeadT || 0) + dt; } catch (e49c) {}
    const _p49a = clamp((u.v5649DeadT || 0) / 0.9, 0, 1), _tip49a = smooth01(clamp((_p49a - 0.25) / 0.65, 0, 1));
    u.inner.position.set(0, 0.05 - 0.06 * _p49a, 0);
    u.inner.rotation.set(-1.38 * _tip49a, 0, 0);
    u.inner.scale.setScalar(s);
    u.slash.visible = false;
    if (u.rig && u.rig.info) { try { poseKarina(u.rig.info, t, false, 0, 0, 0, 0, motionKindOf(u), 1, 0, 0, 0, -1, false, { name: 'death', p: _p49a }); } catch (e49a) {} }
    return;
  }
'''
rep(old_head, new_head, 1, 'animateKarina_head')

rep('''  let moving = u.moving && state.view === 'battle';
  const isEnemyU = !!u.isEnemy;''',
    '''  let moving = u.moving && state.view === 'battle';
  const isEnemyU = !!u.isEnemy;
  let _v49act = null; try { _v49act = v5649ActOf(u, t); } catch (e49act) {}''', 1, 'animateKarina_act')

rep('''  u.inner.position.set(0, 0, lunge);
  u.inner.rotation.set(0, 0, 0);''',
    '''  u.inner.position.set(0, 0, lunge);
  u.inner.rotation.set(0, 0, 0);
  /* v5.6.49 — Death/Revive 전신 기울기 + Knockback/Dodge 밀려남 보정 */
  if (_v49act) {
    try {
      const _an49 = _v49act.name, _ap49 = _v49act.p == null ? 0 : _v49act.p;
      if (_an49 === 'death') { const _tp = smooth01(clamp((_ap49 - 0.26) / 0.60, 0, 1)); u.inner.rotation.x = -1.38 * _tp; u.inner.position.y = 0.05 - 0.08 * _ap49; }
      else if (_an49 === 'revive') { u.inner.rotation.x = -1.38 * (1 - smooth01(clamp(_ap49 / 0.75, 0, 1))); u.inner.position.y = 0.05 * (1 - smooth01(clamp(_ap49 / 0.5, 0, 1))); }
      else if (_an49 === 'knockback') { u.inner.position.z = lunge - 0.07 * v5649Bell(_ap49, 0, 0.2, 0.45, 1.0); }
      else if (_an49 === 'dodge') { u.inner.position.z = lunge - 0.09 * v5649Bell(_ap49, 0, 0.15, 0.4, 1.0); }
    } catch (e49i) {}
  }''', 1, 'animateKarina_inner')

rep("  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, ph, ws, w, k, motionKindOf(u), u.swingDir || 1, flinch, run, u.comboStep || 0, (u.attackT >= 0 && u.attackDur > 0) ? clamp(u.attackT / u.attackDur, 0, 1) : (_frz ? _frz.p : (_mf ? _mfPp : -1)), isEnemyU);",
    "  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, ph, ws, w, k, motionKindOf(u), u.swingDir || 1, flinch, run, u.comboStep || 0, (u.attackT >= 0 && u.attackDur > 0) ? clamp(u.attackT / u.attackDur, 0, 1) : (_frz ? _frz.p : (_mf ? _mfPp : -1)), isEnemyU, _v49act);", 1, 'animateKarina_call')

# ── 8) updateEnemyBattle 사망 분기 — 리깅 몬스터는 animateKarina Death 포즈가 inner 담당 ──
rep('''    e.inner.scale.setScalar(uBase(e) * (1 - 0.55 * p) * (1 - 0.20 * ez));
    e.inner.rotation.x = p * 1.22;
    e.root.position.y = -0.14 * p;''',
    '''    if (e.rig && e.rig.info) {
      /* v5.6.49: 리깅 몬스터 Death(무릎 꺾임 + 뒤로 쓰러짐)는 animateKarina 가 inner 변환 담당 */
      e.root.position.y = -0.14 * p;
    } else {
      e.inner.scale.setScalar(uBase(e) * (1 - 0.55 * p) * (1 - 0.20 * ez));
      e.inner.rotation.x = p * 1.22;
      e.root.position.y = -0.14 * p;
    }''', 1, 'enemy_death_branch')

# ── 9) animateBeast — 무골격 9종 스쿼시/틸트 폴백 (예외 0) ──
rep('  u.inner.position.set(xShift, bob, zLunge);',
    '''  /* v5.6.49 무골격 9종 안전 가드 — 본 없는 유닛은 스쿼시/틸트 폴백 (예외 0) */
  try {
    if (!u.rig && typeof v5649ActOf === 'function') {
      v5649TickUnit(u, dt);
      const _fa49 = v5649ActOf(u, t);
      if (_fa49) { const _fb49 = v5649BeastFallback(_fa49, t); if (_fb49) { lean += _fb49.lean || 0; roll += _fb49.roll || 0; squash += _fb49.squash || 0; yawTwist += _fb49.yaw || 0; zLunge += _fb49.z || 0; bob += _fb49.bob || 0; } }
    }
  } catch (eBF49) {}
  u.inner.position.set(xShift, bob, zLunge);''', 1, 'beast_fallback')

# ── 10) 5등급 VFX 지름 표준 적용 — 플립북 매칭 + 공용 시전 ──
rep("    const size = v5648ClampFlipSide(id, _rawSize, 'v5644SkillFlipMatch');   /* v5.6.48 #88727: 시각 반경 ≤ 판정 radius 클램핑 */",
    "    /* v5.6.49 #88791: 5등급 VFX 지름 표준 적용 (몬스터 예고 마법 enemy_magic 은 v5.6.48 판정 반경 클램프 유지) */\n    const size = (o.tag === 'enemy_magic') ? v5648ClampFlipSide(id, _rawSize, 'v5644SkillFlipMatch') : v5649FlipSide(id, _rawSize, 'v5644SkillFlipMatch');", 1, 'flipmatch_std')
rep("      var fx = v5630Flip({ sheet: 'v5631_' + sk.id, x: e.x, z: e.z, size: v5648ClampFlipSide(sk.id, sk.sheetSize || 0.9, 'sharedCast'), delay: 0, dur: 16 / 24, gain: 1.05 });   /* v5.6.48 #88727: 시각 반경 ≤ 판정 radius */",
    "      var fx = v5630Flip({ sheet: 'v5631_' + sk.id, x: e.x, z: e.z, size: v5649FlipSide(sk.id, sk.sheetSize || 0.9, 'sharedCast'), delay: 0, dur: 16 / 24, gain: 1.05 });   /* v5.6.49 #88791: 5등급 VFX 지름 표준 (시각 반경 ≤ 판정 radius 유지) */", 1, 'sharedcast_std')

# ── 11) 모션 트리거 배선 ──
rep("function dealAllyHit(u, e, isSkill, dmgScale) {\n  if (u && e && (safeZoneAtWorld(u.x, u.z) || safeZoneAtWorld(e.x, e.z))) return;   // v5.6.12: 마을 안전구역 안 전투 피해 0 (평화)",
    "function dealAllyHit(u, e, isSkill, dmgScale) {\n  if (u && e && (safeZoneAtWorld(u.x, u.z) || safeZoneAtWorld(e.x, e.z))) return;   // v5.6.12: 마을 안전구역 안 전투 피해 0 (평화)\n  if (isSkill) { try { v5649TriggerCast(u); } catch (eC49) {} }   /* v5.6.49 Cast — 5대 직업별 전용 시전 포즈 */", 1, 'trig_cast')

rep("    e._casting = dur; e._teleCd = dur + 3.2;",
    "    e._casting = dur; e._teleCd = dur + 3.2;\n    try { e.v5649TeleT = dur; e.v5649TeleDur = dur; v5649Log('boss_telegraph', e); } catch (eT49) {}   /* v5.6.49 Boss Telegraph */", 1, 'trig_tele')

rep("  enemies.push(e);",
    "  enemies.push(e);\n  if (E && (E.boss || e.contBoss)) { try { e.v5649RoarT = 1.3; e.v5649RoarDur = 1.3; v5649Log('spawn_roar', e); } catch (eR49) {} }   /* v5.6.49 Spawn Roar — 보스 등장 포효 */", 1, 'trig_roar')

rep("        state.lastPhase = { kind: e.variant || e.kind, phase: _np, hpPct: +(_pct * 100).toFixed(1), at: Date.now() };",
    "        state.lastPhase = { kind: e.variant || e.kind, phase: _np, hpPct: +(_pct * 100).toFixed(1), at: Date.now() };\n        try { e.v5649GroggyT = 1.4; e.v5649GroggyDur = 1.4; v5649Log('groggy', e); } catch (eG49) {}   /* v5.6.49 Groggy / Phase Transition */", 1, 'trig_groggy')

rep("  u.alive = true; u.hp = Math.round(c.hpMax * 0.5); u.mp = Math.max(u.mp, Math.round(c.mpMax * 0.3));",
    "  u.alive = true; u.hp = Math.round(c.hpMax * 0.5); u.mp = Math.max(u.mp, Math.round(c.mpMax * 0.3));\n  try { u.v5649ReviveT = 0.9; u.v5649DeadT = 0; v5649Log('revive', u); } catch (eRv49) {}   /* v5.6.49 Revive */", 1, 'trig_revive')

rep("  spawnFloater(u.x, h + 0.44, u.z, 'LEVEL UP!', 'lvup');\n  try { sfxPlay('levelup'); } catch (e) {}\n}",
    "  spawnFloater(u.x, h + 0.44, u.z, 'LEVEL UP!', 'lvup');\n  try { sfxPlay('levelup'); } catch (e) {}\n  try { if (u) { u.v5649VictoryT = 1.1; v5649Log('victory', u); } } catch (eV49) {}   /* v5.6.49 Victory / LevelUp */\n}", 1, 'trig_victory_lv')

rep("  const lv = e.enemyLvl, E = e.enemyDef;",
    "  const lv = e.enemyLvl, E = e.enemyDef;\n  if (E && (E.boss || E.contBoss || E.midBoss)) { try { if (karinaUnit) { karinaUnit.v5649VictoryT = 1.2; v5649Log('victory', karinaUnit); } } catch (eW49) {} }   /* v5.6.49 Victory — 보스 격파 환호 */", 1, 'trig_victory_boss')

rep("'EVADE', 'miss', '#9fd8ff', u.id); } catch (err) {}\n    state.evadeAllyN = (state.evadeAllyN || 0) + 1;\n    return;",
    "'EVADE', 'miss', '#9fd8ff', u.id); } catch (err) {}\n    state.evadeAllyN = (state.evadeAllyN || 0) + 1;\n    try { u.v5649DodgeT = 0.5; v5649Log('dodge', u); } catch (eD49) {}   /* v5.6.49 Dodge */\n    return;", 1, 'trig_dodge')

rep("  save.pots[kind]--;",
    "  save.pots[kind]--;\n  try { u.v5649PotionT = 0.7; v5649Log('drink_potion', u); } catch (eP49) {}   /* v5.6.49 Drink Potion */", 1, 'trig_potion')

rep("  save.teleportScrolls = have - 1;\n  saveNow();",
    "  save.teleportScrolls = have - 1;\n  try { if (L) { L.v5649RecallT = 0.9; v5649Log('recall', L); } } catch (eRc49) {}   /* v5.6.49 Recall — 순간이동 주문서 */\n  saveNow();", 1, 'trig_recall_tele')

rep("      save.returnScrolls -= 1;",
    "      save.returnScrolls -= 1;\n      try { if (karinaUnit) { karinaUnit.v5649RecallT = 0.9; v5649Log('recall', karinaUnit); } } catch (eRc49b) {}   /* v5.6.49 Recall — 귀환 주문서 */", 1, 'trig_recall_ret')

open(SRC, 'w', encoding='utf-8').write(html)
log.append('written %s (%d → %d chars)' % (SRC, orig_len, len(html)))
# 로그 저장
with open(os.path.join(W, 'patch_v5649_log.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(log) + '\n')
print('\n'.join(log))
