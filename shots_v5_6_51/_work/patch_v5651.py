#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.51 통합 패치 — P0 납치 금지 · 리더 스핀 완치 · 전방 교전 ±75°/6.5wu · 팔로워 도로 안쪽 · 스폰 마진 · EXP×5 ·
최소 레벨 잠금 · 방문 지역(발도장) · 귀환 정비 순서+마을 20%/s · 5속성 3D 정령 · GCD 1.0초 · 그래픽 품질 4단."""
import os, sys, json, shutil, re

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = os.path.join(ROOT, 'shots_v5_6_51', '_work')
SRC = os.path.join(ROOT, 'index.html')
MOD = os.path.join(W, 'v5651_module.js')
BACKUP = os.path.join(W, 'index_v5650_BEFORE.html')
ELEM_SRC = '/workspace/work/aden-idle-rpg/tripo_20270102_cute_elementals_5/opt'

html = open(SRC, encoding='utf-8').read()
if not os.path.exists(BACKUP):
    shutil.copyfile(SRC, BACKUP)
log = []

def rep(old, new, n=1, tag=''):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit('PATCH FAIL [%s]: expected %d got %d :: %r' % (tag, n, c, old[:160]))
    html = html.replace(old, new)
    log.append('%s OK (%d) len+%d' % (tag, n, len(new) - len(old)))

def rep_span(start_marker, end_marker, new, tag=''):
    global html
    i = html.find(start_marker)
    if i < 0: raise SystemExit('SPAN FAIL [%s]: start not found %r' % (tag, start_marker[:80]))
    j = html.find(end_marker, i)
    if j < 0: raise SystemExit('SPAN FAIL [%s]: end not found %r' % (tag, end_marker[:80]))
    old = html[i:j]
    html = html[:i] + new + html[j:]
    log.append('%s OK (span len %d→%d)' % (tag, len(old), len(new)))

# 0) 5속성 정령 GLB 5종을 assets 로 복사 (0 크레딧 · 기존 자산 이동)
for k in ['fire', 'bolt', 'frost', 'holy', 'dark']:
    s = os.path.join(ELEM_SRC, 'elem_%s_h35_opt.glb' % k)
    d = os.path.join(ROOT, 'assets', 'elem_%s_h35_opt.glb' % k)
    if not os.path.exists(d) or os.path.getsize(d) != os.path.getsize(s):
        shutil.copyfile(s, d)
    log.append('asset elem_%s %d bytes' % (k, os.path.getsize(d)))

# ── 1) 버전 문자열 v5.6.50 → v5.6.51 ──
rep('<title>《JIU ONLINE》 3D · v5.6.50 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.51 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.50</span>', '<span class="hud-badge">3D · v5.6.51</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.50</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.51</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.50 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.50 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.51 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.51 · ' + label);", 1, 'title_fn')
c50 = html.count('?v=5650')
if c50 < 60: raise SystemExit('cachebust count too low: %d' % c50)
html = html.replace('?v=5650', '?v=5651')
log.append('cachebust ?v=5650→5651 OK (%d)' % c50)

# ── 2) MODELS — 5속성 귀요미 정령 전용 3D 5종 ──
elem_lines = (
"  elem_fire:   { key: 'elem_fire',   label: '화염 정령', short: '화염 정령', sex: 'f', grade: 'monster', cm: 125, base: 0.781, nativeH: 0.982, halfW: 0.374, rigged: true, eager: false, url: 'assets/elem_fire_h35_opt.glb?v=5651', bytes: 847176, tris: 19938 },   /* v5.6.51: 5속성 귀요미 정령 — Tripo H3.5 20k · 78본 · 0.81MB */\n"
"  elem_bolt:   { key: 'elem_bolt',   label: '번개 정령', short: '번개 정령', sex: 'm', grade: 'monster', cm: 125, base: 0.781, nativeH: 0.981, halfW: 0.283, rigged: true, eager: false, url: 'assets/elem_bolt_h35_opt.glb?v=5651', bytes: 806784, tris: 19840 },   /* v5.6.51: 번개 정령 · 78본 · 0.77MB */\n"
"  elem_frost:  { key: 'elem_frost',  label: '서리 정령', short: '서리 정령', sex: 'f', grade: 'monster', cm: 125, base: 0.781, nativeH: 0.980, halfW: 0.354, rigged: true, eager: false, url: 'assets/elem_frost_h35_opt.glb?v=5651', bytes: 834104, tris: 19630 },   /* v5.6.51: 서리 정령 · 78본 · 0.80MB */\n"
"  elem_holy:   { key: 'elem_holy',   label: '신성 정령', short: '신성 정령', sex: 'f', grade: 'monster', cm: 125, base: 0.781, nativeH: 0.980, halfW: 0.449, rigged: true, eager: false, url: 'assets/elem_holy_h35_opt.glb?v=5651', bytes: 811456, tris: 19712 },   /* v5.6.51: 신성 정령 · 31본 · 0.77MB */\n"
"  elem_dark:   { key: 'elem_dark',   label: '어둠 정령', short: '어둠 정령', sex: 'f', grade: 'monster', cm: 125, base: 0.781, nativeH: 0.981, halfW: 0.413, rigged: true, eager: false, url: 'assets/elem_dark_h35_opt.glb?v=5651', bytes: 756576, tris: 19290 },   /* v5.6.51: 어둠 정령 · 23본 · 0.72MB */\n")
rep("  white_yeti:          { key: 'white_yeti',", elem_lines + "  white_yeti:          { key: 'white_yeti',", 1, 'models_elem')
rep("'winter_boss_dragon', 'fire_dragon'];   // v5.6.42:",
    "'winter_boss_dragon', 'fire_dragon', 'elem_fire', 'elem_bolt', 'elem_frost', 'elem_holy', 'elem_dark'];   /* v5.6.51: 5속성 귀요미 정령 전용 3D 5종 */   // v5.6.42:", 1, 'model_keys')
rep("'abyssal_broodmother_boss', 'amber_queen_ant_boss'];   // v5.6.50 #89095:",
    "'abyssal_broodmother_boss', 'amber_queen_ant_boss', 'elem_fire', 'elem_bolt', 'elem_frost', 'elem_holy', 'elem_dark'];   /* v5.6.51: 5속성 귀요미 정령 3D(78/78/78/31/23본) */   // v5.6.50 #89095:", 1, 'rigged_keys')
rep("  frost_fang_wolf: 'beast', snowfield_kobold: 'beast', frost_crystal_golem: 'boss', snowfield_troll: 'boss', blizzard_spirit: 'boss', white_yeti: 'boss', lulu_v5: 'mage', winter_boss_dragon: 'boss', fire_dragon: 'boss', abyssal_broodmother_boss: 'boss', amber_queen_ant_boss: 'boss',",
    "  frost_fang_wolf: 'beast', snowfield_kobold: 'beast', frost_crystal_golem: 'boss', snowfield_troll: 'boss', blizzard_spirit: 'boss', white_yeti: 'boss', lulu_v5: 'mage', winter_boss_dragon: 'boss', fire_dragon: 'boss', abyssal_broodmother_boss: 'boss', amber_queen_ant_boss: 'boss', elem_fire: 'mage', elem_bolt: 'mage', elem_frost: 'mage', elem_holy: 'mage', elem_dark: 'mage',   /* v5.6.51: 5속성 정령 */", 1, 'motion_class')

# ── 3) EXP_TABLE_V5 — Lv.1~15 ×5배 (#90038) ──
m = re.search(r'const EXP_TABLE_V5 = \[([0-9, ]+)\];', html)
if not m: raise SystemExit('EXP_TABLE_V5 not found')
vals = [int(x) for x in m.group(1).split(',') if x.strip()]
assert len(vals) == 59, len(vals)
new_vals = [v * 5 for v in vals[:15]] + vals[15:]
rep('const EXP_TABLE_V5 = [%s];' % m.group(1), 'const EXP_TABLE_V5 = [%s];   /* v5.6.51 #90038: Lv.1~15 구간 ×5배 (Lv.1→2=100 · Lv.1→10≈21,365) */' % ', '.join(str(v) for v in new_vals), 1, 'exp_table')
log.append('EXP lv1to2=%d lv1to10=%d lv15=%d lv16=%d' % (new_vals[0], sum(new_vals[:9]), new_vals[14], new_vals[15]))

# ── 4) 마을 자연 회복 20%/s (HP·MP) ──
rep("  const _inCombat = !(u.outOfCombatT > 3.2);\n  if (!_inCombat) {\n    /* v4.7: 회복 정수(성향 regenAdd · 세공 옵션 regen/mpRegen) 반영 — HP 회복만 유지 */",
    "  const _inCombat = !(u.outOfCombatT > 3.2);\n  /* v5.6.51 #89981: 마을(안전구역) 자연 회복 20%/s — HP·MP 모두 최대 5초 만땅 */\n  const _inTown = !!(typeof safeZoneAtWorld === 'function' && safeZoneAtWorld(u.x, u.z));\n  if (_inTown) {\n    u.hp = Math.min(c.hpMax, u.hp + c.hpMax * 0.20 * dt);\n    u.mp = Math.min(c.mpMax, u.mp + c.mpMax * 0.20 * dt);\n    state.lastTownRegen = { id: c.id, hp: Math.round(u.hp), mp: Math.round(u.mp), at: Date.now() };\n    state.v5651TownRegenN = (state.v5651TownRegenN || 0) + 1;\n  }\n  if (!_inCombat && !_inTown) {\n    /* v4.7: 회복 정수(성향 regenAdd · 세공 옵션 regen/mpRegen) 반영 — HP 회복만 유지 */", 1, 'regen_head')
rep("  } else if (c.regen) {\n    u.hp = Math.min(c.hpMax, Math.max(1, u.hp + c.regen * c.hpMax * 0.005 * dt));",
    "  } else if (c.regen && !_inTown) {\n    u.hp = Math.min(c.hpMax, Math.max(1, u.hp + c.regen * c.hpMax * 0.005 * dt));", 1, 'regen_else')
rep("  if (u.mpTickT >= 16) {", "  if (u.mpTickT >= 16 && !_inTown) {", 1, 'regen_mp')

# ── 5) 싸우면서 가기 — 전방 ±75° · 6.5wu (#89973) ──
rep("const _fx = _tdx / _tdl, _fz = _tdz / _tdl, _cos65 = Math.cos(65 * Math.PI / 180);",
    "const _fx = _tdx / _tdl, _fz = _tdz / _tdl, _cos75 = Math.cos(75 * Math.PI / 180);   /* v5.6.51 #89973: 전방 ±75° 교전 인지 */", 1, 'percept_cos')
rep("        const _rad = (_cos >= _cos65) ? 6.0 : 1.8;", "        const _rad = (_cos >= _cos75) ? 6.5 : 1.8;   /* v5.6.51 #89973: 전방 ±75° · 6.5wu 교전 우선 (후방 1.8wu 유지) */", 1, 'percept_rad')
rep("state.lastV5644Percept = { at: Date.now(), fwd: 6.0, back: 1.8,", "state.lastV5644Percept = { at: Date.now(), fwd: 6.5, back: 1.8,", 1, 'percept_rec')

# ── 6) navFindPath — 근거리(교전 추격·추종)는 로컬 경로, 3단계 도로 우선은 장거리 전용 ──
rep("  /* v5.6.50 #89335/#89346/#89363: 3단계 도로 우선 A* — ① 숲/오프로드→최인접 도로 ② 도로 0.15× vs offroad 4.0× (지름길 컷팅 0) ③ 도로→최종 목적지 */\n  if (NAV_COST && NAV_READY && typeof v5650NavFindPath === 'function') { try { const _p50 = v5650NavFindPath(x0, z0, x1, z1, r); if (_p50 && _p50.length >= 2) return _p50; } catch (e50n) {} }",
    "  /* v5.6.51 P0: 3단계 도로 우선 A* 는 «장거리 이동(≥4.5wu)» 전용 — 교전 추격·동료 추종(근거리)은 직선/장애물 회피 로컬 경로(빙글빙글 스핀 0) */\n  const _v51d = Math.hypot(x1 - x0, z1 - z0);\n  if (NAV_READY && typeof window.v5651LocalPath === 'function' && !state.v5651RoadForce && _v51d < 4.5) {\n    const _lp51 = window.v5651LocalPath(x0, z0, x1, z1, r); if (_lp51 && _lp51.length >= 2) return _lp51;\n  }\n  /* v5.6.50 #89335/#89346/#89363: 3단계 도로 우선 A* — ① 숲/오프로드→최인접 도로 ② 도로 0.15× vs offroad 4.0× (지름길 컷팅 0) ③ 도로→최종 목적지 */\n  if (NAV_COST && NAV_READY && typeof v5650NavFindPath === 'function') { try { const _p50 = v5650NavFindPath(x0, z0, x1, z1, r); if (_p50 && _p50.length >= 2) return _p50; } catch (e50n) {} }", 1, 'navfindpath_head')

# ── 7) updateLeaderBattle — 스핀 락온 + 타겟 고정 ──
rep("    let cur = (uu.target && !uu.target.dying && uu.target.hp > 0) ? uu.target : null;\n    let near = null, nearScore = 1e9, nearD = 1e9;",
    "    let cur = (uu.target && !uu.target.dying && uu.target.hp > 0) ? uu.target : null;\n    if (cur && uu._v51LockT > 0) return cur;   /* v5.6.51 P0: 스핀 락온 0.7초 동안 타겟 고정(전환 진동 0) */\n    let near = null, nearScore = 1e9, nearD = 1e9;", 1, 'leader_tgt_lock')
old_leader_chase = ("  if (d > rng) {\n"
"    const sp = MOVE_SPD.leaderAuto * (c.moveSpdMul || 1) * greenMul() * (c.key === 'seiren' ? 1.08 : 1);\n"
"    const step = Math.min(sp * dt, d - rng + 0.02);\n"
"    const dx = tgt.x - u.x, dz = tgt.z - u.z;\n"
"    const mdir = navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);   // v5.1: A* 추격 (물/밑동 우회)\n"
"    u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);\n"
"    u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 11);\n"
"    u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;\n"
"  } else {\n"
"    u.moving = false; u.walkSpeed = 0; u.curSpd = 0;\n"
"    faceTarget(u, tgt.x, tgt.z, dt, 12);\n"
"    if (u.atkT <= 0 && u.attackT < 0) { u.atkT = allyAtkDelay(u); triggerAllyAttack(u, tgt); }\n"
"  }\n"
"}\n")
new_leader_chase = ("  if (d > rng) {\n"
"    const sp = MOVE_SPD.leaderAuto * (c.moveSpdMul || 1) * greenMul() * (c.key === 'seiren' ? 1.08 : 1);\n"
"    const step = Math.min(sp * dt, d - rng + 0.02);\n"
"    const dx = tgt.x - u.x, dz = tgt.z - u.z;\n"
"    if (u._v51LockT > 0) {\n"
"      /* v5.6.51 P0 #90118: 스핀 락온 — 내비 우회 무시, 타겟 직진으로 사거리 안착 (0.7초) */\n"
"      u._v51LockT = Math.max(0, u._v51LockT - dt);\n"
"      moveUnit(u, (dx / (d || 1)) * step, (dz / (d || 1)) * step, UNIT_COL_R);\n"
"      u.targetYaw = Math.atan2(dx, dz); u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 14);\n"
"      u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;\n"
"    } else {\n"
"      const mdir = navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);   // v5.1: A* 추격 (물/밑동 우회)\n"
"      u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);\n"
"      u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 11);\n"
"      u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;\n"
"      try { if (typeof window.v5651SpinTick === 'function') window.v5651SpinTick(u, dt); } catch (eSp51) {}   /* v5.6.51 P0: 0.5초 창 제자리 회전 감지 → 락온 */\n"
"    }\n"
"  } else {\n"
"    u.moving = false; u.walkSpeed = 0; u.curSpd = 0;\n"
"    if (u._v51LockT > 0 || u._v51LockN) { u._v51LockT = 0; u._v51LockN = 0; u.atkT = Math.min(u.atkT, 0.05); }   /* v5.6.51 P0: 락온 해제 = 즉시 시전 */\n"
"    faceTarget(u, tgt.x, tgt.z, dt, 12);\n"
"    if (u.atkT <= 0 && u.attackT < 0) { u.atkT = allyAtkDelay(u); triggerAllyAttack(u, tgt); }\n"
"  }\n"
"}\n")
rep(old_leader_chase, new_leader_chase, 1, 'leader_chase_spin')

# ── 8) v5625TravelStep(싸우면서 가기) — 교전 추격 스핀 락온 ──
old_travel_chase = ("      if (dd > rng) {\n"
"        const sp = MOVE_SPD.leaderAuto * pers * g * (c.key === 'seiren' ? 1.08 : 1);\n"
"        const step = Math.min(sp * dt, dd - rng + 0.02);\n"
"        const dx = tgt.x - u.x, dz = tgt.z - u.z;\n"
"        const mdir = navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);\n"
"        u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);\n"
"        u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 11);\n"
"        u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;\n"
"      } else {\n"
"        u.moving = false; u.walkSpeed = 0; u.curSpd = 0;\n"
"        faceTarget(u, tgt.x, tgt.z, dt, 12);\n"
"        if (u.atkT <= 0 && u.attackT < 0) { u.atkT = allyAtkDelay(u); triggerAllyAttack(u, tgt); }\n"
"      }\n"
"      T.stopGameT += dt;\n")
new_travel_chase = ("      if (dd > rng) {\n"
"        const sp = MOVE_SPD.leaderAuto * pers * g * (c.key === 'seiren' ? 1.08 : 1);\n"
"        const step = Math.min(sp * dt, dd - rng + 0.02);\n"
"        const dx = tgt.x - u.x, dz = tgt.z - u.z;\n"
"        if (u._v51LockT > 0) {\n"
"          u._v51LockT = Math.max(0, u._v51LockT - dt);\n"
"          moveUnit(u, (dx / (dd || 1)) * step, (dz / (dd || 1)) * step, UNIT_COL_R);\n"
"          u.targetYaw = Math.atan2(dx, dz); u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 14);\n"
"          u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;\n"
"        } else {\n"
"          const mdir = navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);\n"
"          u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);\n"
"          u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 11);\n"
"          u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;\n"
"          try { if (typeof window.v5651SpinTick === 'function') window.v5651SpinTick(u, dt); } catch (eSp51b) {}\n"
"        }\n"
"      } else {\n"
"        u.moving = false; u.walkSpeed = 0; u.curSpd = 0;\n"
"        if (u._v51LockT > 0 || u._v51LockN) { u._v51LockT = 0; u._v51LockN = 0; u.atkT = Math.min(u.atkT, 0.05); }\n"
"        faceTarget(u, tgt.x, tgt.z, dt, 12);\n"
"        if (u.atkT <= 0 && u.attackT < 0) { u.atkT = allyAtkDelay(u); triggerAllyAttack(u, tgt); }\n"
"      }\n"
"      T.stopGameT += dt;\n")
rep(old_travel_chase, new_travel_chase, 1, 'travel_chase_spin')

# ── 9) navSpinTick — 스핀 감지 시 몹 스킵(빙글빙글 유발) 대신 타겟 락온 ──
old_spin = ("  if (ns.spinAcc > Math.PI * 2 && ns.spinMove < 1.2) {\n"
"    ns.path = null; ns.t = 0; ns.force = true; ns.idx = 1;\n"
"    ns.skipId = (u && u.target && u.target.id != null) ? u.target.id : null;\n"
"    ns.skipUntil = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + 1600;\n"
"    state.navSpinGuards = (state.navSpinGuards || 0) + 1;\n"
"    state.lastNavSpin = { at: Date.now(), who: (u && u.comp && u.comp.name) || (u && u.kind) || 'u', acc: +ns.spinAcc.toFixed(2), move: +ns.spinMove.toFixed(2), skipId: ns.skipId };\n"
"    if (u && u.target) { u.target = null; if (u.atkT < 0.15) u.atkT = 0.25; }\n"
"    hit = true;\n"
"  }\n")
new_spin = ("  if (ns.spinAcc > Math.PI * 2 && ns.spinMove < 1.2) {\n"
"    /* v5.6.51 P0 #90118: 교전 중 스핀은 «몹 스킵» 대신 0.7초 타겟 락온(직진·즉시 공격) 으로 전환 — 빙글빙글 0회 */\n"
"    let _nearTgt = false; try { _nearTgt = !!(u && u.target && !u.target.dying && u.target.hp > 0 && Math.hypot(u.target.x - u.x, u.target.z - u.z) < 4.2); } catch (eNT) {}\n"
"    if (_nearTgt && typeof window.v5651SpinArm === 'function') {\n"
"      ns.path = null; ns.t = 0; ns.force = true; ns.idx = 1;\n"
"      window.v5651SpinArm(u, 'navSpinTick');\n"
"      state.navSpinGuards = (state.navSpinGuards || 0) + 1;\n"
"      if (u.atkT > 0.12) u.atkT = 0.12;\n"
"      hit = true;\n"
"    } else {\n"
"      ns.path = null; ns.t = 0; ns.force = true; ns.idx = 1;\n"
"      ns.skipId = (u && u.target && u.target.id != null) ? u.target.id : null;\n"
"      ns.skipUntil = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + 1600;\n"
"      state.navSpinGuards = (state.navSpinGuards || 0) + 1;\n"
"      state.lastNavSpin = { at: Date.now(), who: (u && u.comp && u.comp.name) || (u && u.kind) || 'u', acc: +ns.spinAcc.toFixed(2), move: +ns.spinMove.toFixed(2), skipId: ns.skipId };\n"
"      if (u && u.target) { u.target = null; if (u.atkT < 0.15) u.atkT = 0.25; }\n"
"      hit = true;\n"
"    }\n"
"  }\n")
rep(old_spin, new_spin, 1, 'navspintick')

# ── 10) 동료 팔로워 도로 안쪽 추종 (#3044) ──
rep("      p = found;\n    }\n  }\n  return p;\n}\n/* v5.1 아군(파티+소환수) 부드러운 분리",
    "      p = found;\n    }\n  }\n"
    "  /* v5.6.51 #3044: 리더가 도로 위면 팔로워도 «도로 안쪽 · 리더 바로 뒤» 로 좁게 — 수관·잔디로 빗겨 달림 0 */\n"
    "  try {\n"
    "    if (NAV_COST && NAV_READY && typeof navCellOf === 'function' && knownRoadCell(L.x, L.z) && (L === karinaUnit || L.isLeader)) {\n"
    "      const isRd51 = function (x, z) { const c = navCellOf(x, z); if (!c) return false; const k = c.j * NAV_W + c.i; return (NAV_COST[k] === 1 || NAV_COST[k] === 3) && !islandMaskBlocked(x, z, UNIT_COL_R) && !collidesAt(x, z, UNIT_COL_R); };\n"
    "      if (!isRd51(p.x, p.z)) {\n"
    "        const _bx = -Math.sin(L.yaw), _bz = -Math.cos(L.yaw);\n"
    "        const _d0 = 0.52 + ((slot || 0) % 4) * 0.26 + Math.floor((slot || 0) / 4) * 0.48;\n"
    "        const _lat = ((slot || 0) % 2 ? 0.10 : -0.10);\n"
    "        let found51 = null;\n"
    "        const _tries = [_d0, _d0 + 0.22, _d0 - 0.16, _d0 + 0.44, 0.42, 0.70];\n"
    "        for (let _t = 0; _t < _tries.length && !found51; _t++) {\n"
    "          const dd = _tries[_t];\n"
    "          const q = { x: L.x + _bx * dd + Math.cos(L.yaw) * _lat, z: L.z + _bz * dd - Math.sin(L.yaw) * _lat };\n"
    "          if (isRd51(q.x, q.z) && (typeof contZoneAtUV === 'function') && (function () { try { const za = contZoneAtUV(state.map, worldToBgU(L.x), bgVFromZ(L.z)), zb = contZoneAtUV(state.map, worldToBgU(q.x), bgVFromZ(q.z)); return !za || !zb || za.id === zb.id; } catch (eZ) { return true; } })()) found51 = q;\n"
    "        }\n"
    "        if (found51) p = found51;\n"
    "      }\n"
    "    }\n"
    "  } catch (eRd51) {}\n"
    "  return p;\n"
    "}\n"
    "function knownRoadCell(x, z) {\n"
    "  try { if (!NAV_COST || !NAV_READY) return false; const c = navCellOf(x, z); if (!c) return false; const k = c.j * NAV_W + c.i; return NAV_COST[k] === 1 || NAV_COST[k] === 3; } catch (e) { return false; }\n"
    "}\n"
    "/* v5.1 아군(파티+소환수) 부드러운 분리", 1, 'follow_road_inside')

# ── 11) 스폰 마진 — walk=0 물가/절벽 가장자리 스폰 금지 (#3042) ──
rep("  function v5642FlatOk(x, z) {\n    try {\n      if (ISLAND_MASK_ROWS && maskMapKey === state.map && islandMaskValueAt(x, z) !== 1) return false;",
    "  function v5642FlatOk(x, z) {\n    try {\n      if (typeof window.v5651NearBlocked === 'function' && window.v5651NearBlocked(x, z)) return false;   /* v5.6.51 #3042: walk=0 물가/절벽 가장자리 0.55wu 마진 — 스폰 금지 */\n      if (ISLAND_MASK_ROWS && maskMapKey === state.map && islandMaskValueAt(x, z) !== 1) return false;", 1, 'flatok_margin')
rep("function v5630WalkOk(x, z) {\n  try {\n    if (ISLAND_MASK_ROWS && maskMapKey === state.map) {\n      if (islandMaskValueAt(x, z) !== 1) return false;\n      if (islandMaskBlocked(x, z, 0.16)) return false;",
    "function v5630WalkOk(x, z) {\n  try {\n    if (typeof window.v5651NearBlocked === 'function' && window.v5651NearBlocked(x, z)) return false;   /* v5.6.51 #3042: 물가/절벽 가장자리 마진 0.55wu */\n    if (ISLAND_MASK_ROWS && maskMapKey === state.map) {\n      if (islandMaskValueAt(x, z) !== 1) return false;\n      if (islandMaskBlocked(x, z, 0.16)) return false;", 1, 'walkok_margin')
rep("if (islandMaskBlocked(px, pz, clear)) return false; if (collidesAt(px, pz, clear)) return false;",
    "if (islandMaskBlocked(px, pz, clear)) return false; if (typeof window.v5651NearBlocked === 'function' && window.v5651NearBlocked(px, pz)) return false; if (collidesAt(px, pz, clear)) return false;", 1, 'openspot_margin')

# ── 12) AUTO/레벨업 자동 맵 워프 납치 100% 금지 (#90110 · #3042 · #3048) ──
rep("function ccAutoTravelTick(force, reason) {\n  if (state.autoReturnActive) return null;",
    "function ccAutoTravelTick(force, reason) {\n"
    "  /* v5.6.51 P0 #90110·#3042·#3048: AUTO/레벨업/틱 중 타맵 자동 워프 납치 100% 금지 — 오직 사용자가 포탈·월드맵·여정 버튼(또는 지휘 «적용·출발»)을 눌렀을 때만 이동 */\n"
    "  state.v5651AutoWarpBlocked = (state.v5651AutoWarpBlocked || 0) + 1;\n"
    "  state.lastV5651AutoWarpBlock = { at: Date.now(), force: !!force, reason: reason || 'tick', map: state.map };\n"
    "  return null;\n"
    "  if (state.autoReturnActive) return null;", 1, 'ccAutoTravelTick_off')

# ── 13) 귀환 정비 순서 — ① HP·MP 100% 회복 → ② 구매(돈 없으면 스킵) → ③ 걸어서 원래 사냥터 ──
rep("    const m = v5629TownMerchantWorld(D.townId, 'potion');\n    if (!m) { v5629AutoReturnEnd('no_merchant'); return true; }",
    "    /* v5.6.51 #89989: ① 마을 도착 즉시 HP·MP 100% 만땅 회복 (구매·복귀보다 먼저) */\n"
    "    if (!ar._v51Healed) { ar._v51Healed = true; try { v5613HealPartyFull(); } catch (eH51) {} try { ar.data.events.push({ t: 0, type: 'v5651_full_heal', hp: '100%', mp: '100%' }); } catch (eH52) {} state.lastV5651ReturnHeal = { at: Date.now(), map: state.map, town: D.townName }; }\n"
    "    const m = v5629TownMerchantWorld(D.townId, 'potion');\n    if (!m) { v5629AutoReturnEnd('no_merchant'); return true; }", 1, 'ar_heal_first')
old_ar_back = ("      if (state.map !== hw.map) {\n"
"        ar.phase = 'backMap'; ar.timer = 0;\n"
"        fadeZoneSwitch(() => switchMap(hw.map, { force: true }).then(ok => {\n"
"          if (ok && karinaUnit && hw) placePartyAt(hw.x, hw.z);\n"
"          ar.data.events.push({ t: 0, type: 'return_map', map: hw.map });\n"
"          v5629AutoReturnEnd('returned');\n"
"          try { toast('직전 사냥터 복귀 완료 — ' + (D.spotLabel || hw.map), 'teal'); } catch (e) {}\n"
"          return ok;\n"
"        }), { to: hw.map, reason: 'auto_return_back' });\n"
"      } else {\n")
new_ar_back = ("      if (state.map !== hw.map) {\n"
"        ar.phase = 'backMap'; ar.timer = 0;\n"
"        fadeZoneSwitch(() => switchMap(hw.map, { force: true }).then(ok => {\n"
"          /* v5.6.51 #89989: 순간이동 placePartyAt 폐지 — 맵 입구에서 «걸어서» 원래 사냥터 복귀 (도로 우선 A*) */\n"
"          ar.data.events.push({ t: 0, type: 'return_map', map: hw.map, walkBack: true });\n"
"          v5629AutoReturnEnd('returned');\n"
"          if (ok && karinaUnit && hw && hw.x != null) {\n"
"            const _d0 = Math.hypot(karinaUnit.x - hw.x, karinaUnit.z - hw.z);\n"
"            if (_d0 > 0.9) { try { setAutoMoveDest({ x: hw.x, z: hw.z }, D.spotLabel || '직전 사냥터'); } catch (eWB) {} }\n"
"          }\n"
"          try { toast('직전 사냥터 복귀 — ' + (D.spotLabel || hw.map) + ' (걸어서 이동)', 'teal'); } catch (e) {}\n"
"          return ok;\n"
"        }), { to: hw.map, reason: 'auto_return_back' });\n"
"      } else {\n")
rep(old_ar_back, new_ar_back, 1, 'ar_walk_back')

rep("    ar.phase = 'travel'; ar.timer = 0; ar._switching = false; ar._stk = null; ar._stk2 = null;",
    "    ar._v51Healed = false;\n    ar.phase = 'travel'; ar.timer = 0; ar._switching = false; ar._stk = null; ar._stk2 = null;", 1, 'ar_heal_reset')
rep("      if (state.map !== hw.map) {", "      if (state.map !== hw.map) {", 0, 'noop') if False else None

# v5650BrokeGuard: 돈 없으면 «구매만 스킵» · 원래 사냥터 유지 (초급 사냥터 강제 이동 폐지)
rep("    /* ② Lv.1~3 안전 초급 사냥터로 우선 복귀 */\n    const b = v5650BeginnerSpot();\n    D.v5650Broke = { at: Date.now(), lumen: save.lumen || 0, potTotal: potTotal, healed: healedN, cd: 15, zoneId: b.zoneId, label: b.label, lvMin: b.lvMin, lvMax: b.lvMax, fromMap: (D.huntWorld && D.huntWorld.map) || null, fromZone: (D.huntWorld && D.huntWorld.zoneId) || null };\n    if (b.x != null) { D.huntWorld = { x: b.x, z: b.z, map: 'island', zoneId: b.zoneId }; }\n    else { D.huntWorld = { x: null, z: null, map: 'island', zoneId: b.zoneId }; }\n    D.spotLabel = b.label + ' (Lv.' + b.lvMin + '~' + b.lvMax + ')';",
    "    /* v5.6.51 #90005: 돈 없으면 «구매만 스킵» — 원래 사냥터로 걸어서 복귀 (초급 사냥터 강제 이동 폐지) */\n    const b = v5650BeginnerSpot();\n    D.v5650Broke = { at: Date.now(), lumen: save.lumen || 0, potTotal: potTotal, healed: healedN, cd: 15, skippedPurchase: true, fromMap: (D.huntWorld && D.huntWorld.map) || null, fromZone: (D.huntWorld && D.huntWorld.zoneId) || null };", 1, 'broke_skip_purchase')
rep("try { toast('루멘이 부족해 물약을 못 샀어요 — 마을에서 HP 100% 회복 · 15초 뒤 재시도 · ' + b.label + ' (Lv.' + b.lvMin + '~' + b.lvMax + ')로 이동', 'gold'); } catch (e4) {}",
    "try { toast('루멘이 부족해 물약·주문서 구매를 건너뜁니다 — HP·MP 100% 회복 · 15초 뒤 재시도 · 원래 사냥터로 걸어서 복귀', 'gold'); } catch (e4) {}", 1, 'broke_toast')
rep_span("function v5650BrokeGuardReturn(ar, D) {", "/* ── 6) 3단계 도로 우선 A*",
"function v5650BrokeGuardReturn(ar, D) {\n"
"  try {\n"
"    const brk = D && D.v5650Broke; if (!brk) return false;\n"
"    /* v5.6.51 #90005: 구매 스킵 후 «걸어서» 원래 사냥터 복귀 (순간이동 placePartyAt 폐지) */\n"
"    const hw = (D.huntWorld && D.huntWorld.map) ? D.huntWorld : { map: state.map, x: null, z: null };\n"
"    const finish = function () {\n"
"      try { v5629AutoReturnEnd('broke_skip'); } catch (e0) {}\n"
"      state.autoReturnCd = brk.cd || 15;\n"
"      try { if (state.v5650BrokeGuard) state.v5650BrokeGuard.endedAt = Date.now(); } catch (e1) {}\n"
"    };\n"
"    const startWalk = function () {\n"
"      try { v5613HealPartyFull(); } catch (eH) {}\n"
"      finish();\n"
"      if (karinaUnit && hw.x != null) {\n"
"        const far = Math.hypot(karinaUnit.x - hw.x, karinaUnit.z - hw.z) > 0.9;\n"
"        if (far) { try { setAutoMoveDest({ x: hw.x, z: hw.z }, D.spotLabel || '직전 사냥터'); } catch (e2) {} try { toast('원래 사냥터로 걸어서 복귀 — ' + (D.spotLabel || hw.map), 'teal'); } catch (e3) {} }\n"
"      }\n"
"      return hw;\n"
"    };\n"
"    if (state.map !== hw.map) {\n"
"      ar.phase = 'backMap'; ar.timer = 0;\n"
"      fadeZoneSwitch(function () { return switchMap(hw.map, { force: true }).then(function (ok) { ar.data.events.push({ t: 0, type: 'return_map', map: hw.map, walkBack: true, broke: true }); startWalk(); return ok; }); }, { to: hw.map, reason: 'auto_return_back' });\n"
"      return true;\n"
"    }\n"
"    startWalk();\n"
"    return true;\n"
"  } catch (e) { return false; }\n"
"}\n\n", 'broke_return_walk')

# ── 14) 5속성 정령 전용 3D 교체 ──
rep("    EL_MODEL: 'blizzard_spirit', EL_BASE_SCALE: 0.9, EL_RESPAWN_S: 15, EL_RANGE: 0.62, EL_MOVE_SPD: 1.31,",
    "    EL_MODEL: 'blizzard_spirit', EL_MODELS: { fire: 'elem_fire', lightning: 'elem_bolt', frost: 'elem_frost', holy: 'elem_holy', dark: 'elem_dark' }, EL_BASE_SCALE: 0.9, EL_RESPAWN_S: 15, EL_RANGE: 0.62, EL_MOVE_SPD: 1.31,   /* v5.6.51: 5속성 귀요미 정령 전용 3D 5종 — 원본 텍스처 유지(리컬러 OFF) */", 1, 'el_models_cfg')
rep("  function v5646SpawnSpiritUnit(c, el, ownerU) {\n    const mk = V5646.EL_MODEL; const M = MODELS[mk];",
    "  function v5646SpawnSpiritUnit(c, el, ownerU) {\n    const mk = (V5646.EL_MODELS && V5646.EL_MODELS[el]) || V5646.EL_MODEL; const M = MODELS[mk];   /* v5.6.51: 속성별 전용 3D 정령 */", 1, 'el_spawn_mk')
rep("    const tint = v5646StyleSpirit(su, el);",
    "    const tint = (mk === V5646.EL_MODEL) ? v5646StyleSpirit(su, el) : { applied: 0, el: el, dedicated: 'elem_' + el };   /* v5.6.51: 전용 3D 정령은 원본 텍스처 유지(리컬러 0) */", 1, 'el_tint_skip')
rep("      if (!state.loaded[V5646.EL_MODEL] || !RIG_TEMPLATES[V5646.EL_MODEL]) {\n        if (!state.v5646SpiritLoading) { state.v5646SpiritLoading = true; try { loadOne(V5646.EL_MODEL).then(function () { state.v5646SpiritLoading = false; }).catch(function () { state.v5646SpiritLoading = false; }); } catch (e0) { state.v5646SpiritLoading = false; } }\n        return null;\n      }",
    "      const _mk51 = (V5646.EL_MODELS && V5646.EL_MODELS[el]) || V5646.EL_MODEL;   /* v5.6.51: 속성별 전용 3D 정령 lazy 로드 */\n      if (!state.loaded[_mk51] || !RIG_TEMPLATES[_mk51]) {\n        if (!state.v5646SpiritLoading) { state.v5646SpiritLoading = true; try { loadOne(_mk51).then(function () { state.v5646SpiritLoading = false; }).catch(function () { state.v5646SpiritLoading = false; }); } catch (e0) { state.v5646SpiritLoading = false; } }\n        return null;\n      }", 1, 'el_ensure_load')
rep("        loadSpiritModel: function () { try { if (state.loaded[V5646.EL_MODEL] && RIG_TEMPLATES[V5646.EL_MODEL]) return Promise.resolve({ loaded: true }); return loadOne(V5646.EL_MODEL).then(function () { return { loaded: true, rig: !!RIG_TEMPLATES[V5646.EL_MODEL] }; }); } catch (e) { return Promise.resolve({ error: String(e && e.message || e) }); } },",
    "        loadSpiritModel: function (el) { try { const _ks = el ? [V5646.EL_MODELS[el] || V5646.EL_MODEL] : Object.keys(V5646.EL_MODELS).map(function (k) { return V5646.EL_MODELS[k]; }); return Promise.all(_ks.map(function (k) { return (state.loaded[k] && RIG_TEMPLATES[k]) ? Promise.resolve(true) : loadOne(k).catch(function () { return false; }); })).then(function () { const out = {}; _ks.forEach(function (k) { out[k] = !!(state.loaded[k] && RIG_TEMPLATES[k]); }); return { loaded: true, rig: true, models: out }; }); } catch (e) { return Promise.resolve({ error: String(e && e.message || e) }); } },   /* v5.6.51: 5속성 전용 3D 정령 로드 */", 1, 'el_load_api')
rep("modelLoaded: !!state.loaded[V5646.EL_MODEL], rig: !!RIG_TEMPLATES[V5646.EL_MODEL] }; } catch (e) { return { error: String(e && e.message || e) }; } },",
    "modelLoaded: !!state.loaded[(V5646.EL_MODELS && V5646.EL_MODELS[v5646ElementOf(c)]) || V5646.EL_MODEL], rig: !!RIG_TEMPLATES[(V5646.EL_MODELS && V5646.EL_MODELS[v5646ElementOf(c)]) || V5646.EL_MODEL], modelKey: (V5646.EL_MODELS && V5646.EL_MODELS[v5646ElementOf(c)]) || V5646.EL_MODEL }; } catch (e) { return { error: String(e && e.message || e) }; } },", 1, 'el_force_meta')

# floatBone — 루트 본 이름 후보 확장(BoneRoot · tripo::Root) + 본별 기준 쿼터니언(공유 _q0 버그 제거)
old_fb = ("  var _q0 = null, _dq = new THREE.Quaternion(), _e = new THREE.Euler();\n"
"  function floatBone(bones, t, opt) {\n"
"    opt = opt || {};\n"
"    var tilt = (opt.tiltDeg != null ? opt.tiltDeg : 6) * Math.PI / 180;\n"
"    var yaw = (opt.yawDeg != null ? opt.yawDeg : 20) * Math.PI / 180;\n"
"    var bob = opt.bobM != null ? opt.bobM : 0.03;\n"
"    var w = 2 * Math.PI / (opt.periodS != null ? opt.periodS : 3.0);\n"
"    var br = null;\n"
"    for (var i = 0; i < bones.length; i++) { if (bones[i].name === 'BoneRoot') { br = bones[i]; break; } }\n"
"    if (!br) return;\n"
"    if (!_q0) _q0 = br.quaternion.clone();\n"
"    _e.set(Math.sin(t * w) * tilt, Math.sin(t * w * 0.5) * yaw, 0, 'YXZ');\n"
"    _dq.setFromEuler(_e);\n"
"    br.quaternion.copy(_q0).premultiply(_dq);\n"
"    if (opt.root) opt.root.position.y = (opt.baseY || 0) + Math.sin(t * w * 0.5 + 1.1) * bob;\n"
"  }\n")
new_fb = ("  var _q0 = null, _dq = new THREE.Quaternion(), _e = new THREE.Euler();\n"
"  function floatBone(bones, t, opt) {\n"
"    opt = opt || {};\n"
"    var tilt = (opt.tiltDeg != null ? opt.tiltDeg : 6) * Math.PI / 180;\n"
"    var yaw = (opt.yawDeg != null ? opt.yawDeg : 20) * Math.PI / 180;\n"
"    var bob = (opt.bobM != null ? opt.bobM : 0.03) * (opt.bobScale != null ? opt.bobScale : 1);\n"
"    var w = 2 * Math.PI / (opt.periodS != null ? opt.periodS : 3.0);\n"
"    var br = null;\n"
"    /* v5.6.51: 루트 본 이름 후보 — 화염·번개·서리 'BoneRoot' / 신성·어둠 'tripo::Root' · 없으면 첫 본 */\n"
"    for (var i = 0; i < bones.length; i++) { var nm = String(bones[i].name || ''); if (nm === 'BoneRoot' || nm === 'tripo::Root' || nm === 'Root' || /(^|:)Root$/i.test(nm)) { br = bones[i]; break; } }\n"
"    if (!br && bones.length) br = bones[0];\n"
"    if (!br) return;\n"
"    if (!br._v5651q0) br._v5651q0 = br.quaternion.clone();   /* 본별 기준 자세(공유 _q0 제거 — 다중 정령 간섭 0) */\n"
"    _e.set(Math.sin(t * w) * tilt, Math.sin(t * w * 0.5) * yaw, 0, 'YXZ');\n"
"    _dq.setFromEuler(_e);\n"
"    br.quaternion.copy(br._v5651q0).premultiply(_dq);\n"
"    if (opt.root) opt.root.position.y = (opt.baseY || 0) + Math.sin(t * w * 0.5 + 1.1) * bob;\n"
"  }\n")
rep(old_fb, new_fb, 1, 'floatbone')

# ── 15) GCD 1.0초 + 등급 우선순위 큐 (#89416 · #89421 · #89426) ──
old_skill_sel = ("  let sk = null, knightCast = null, heroActive = null;\n"
"  u.castHeroSkill = null;\n"
"  if (target) {\n"
"    const cfg = skillCfgOf(c);\n"
"    for (const d of skillOrderedDefs(c)) {\n"
"      if (!cfg.on[d.id]) continue;\n"
"      if (d.id === 'main') {\n"
"        const _mmp = (c.key === 'sword_saint_v4') ? 58 : c.skillCost;   /* v5.6.43: 검성 고유 액티브 MP 58 */\n"
"        if (u.skillCd <= 0 && u.mp >= _mmp) { sk = d; break; }\n"
"      } else if (KS && ksState && KS.getSkill(d.id)) {\n"
"        const _now = Date.now();\n"
"        const _yaw = Math.atan2(target.x - u.x, target.z - u.z);\n"
"        const _cr = KS.cast(ksState, { cid: c.id, comp: c, skillId: d.id, mp: u.mp, x: u.x, z: u.z, yaw: _yaw, target: { x: target.x, z: target.z }, enemies: enemies, now: _now });\n"
"        if (_cr.ok) { knightCast = _cr; sk = d; u.mp = _cr.mpAfter; u.skillCd = 0.15; break; }\n"
"      } else if (HERO_ACTIVE_SKILLS[d.id]) {\n"
"        /* v5.6.18: 세이렌 전용 액티브 — 스킬별 쿨타임(heroCd) · MP 소모 · 전용 VFX */\n"
"        const hs = HERO_ACTIVE_SKILLS[d.id];\n"
"        if (!u.heroCd) u.heroCd = {};\n"
"        if ((u.heroCd[d.id] || 0) > 0) continue;\n"
"        if (u.mp < hs.mp) continue;\n"
"        u.heroCd[d.id] = (hs.cdMs / 1000) * (1 - (c.cdReduce || 0));   // v5.6.29: 참모/군사 오라 쿨 -2%/-5%\n"
"        u.mp -= hs.mp;\n"
"        sk = d; heroActive = hs; break;\n"
"      } else if (typeof v5631SkillDef === 'function' && v5631SkillDef(d.id)) {\n"
"        /* v5.6.31: 스킬북으로 습득한 공용 스킬 (일반·매직·희귀·영웅·전설) */\n"
"        const hs1 = v5631SkillDef(d.id);\n"
"        if (!u.heroCd) u.heroCd = {};\n"
"        if ((u.heroCd[d.id] || 0) > 0) continue;\n"
"        if (u.mp < hs1.mp) continue;\n"
"        u.heroCd[d.id] = (hs1.cdMs / 1000) * (1 - (c.cdReduce || 0));\n"
"        u.mp -= hs1.mp;\n"
"        sk = d; heroActive = hs1; break;\n"
"      }\n"
"    }\n"
"  }\n")
new_skill_sel = ("  let sk = null, knightCast = null, heroActive = null;\n"
"  u.castHeroSkill = null;\n"
"  if (target) {\n"
"    const cfg = skillCfgOf(c);\n"
"    /* v5.6.51 #89416·#89421·#89426: GCD 1.0초 + 등급 우선순위 큐(전설>영웅>희귀>매직>일반 → 슬롯 순) · 생존/힐 스킬은 GCD 무시 즉시 발동 */\n"
"    const _gnow = (typeof state !== 'undefined' && state.gameT) ? state.gameT : 0;\n"
"    const _gcdOn = (u.v5651GcdUntil != null) && (_gnow < u.v5651GcdUntil);\n"
"    const _cands = [];\n"
"    skillOrderedDefs(c).forEach(function (d, _ix) {\n"
"      if (!cfg.on[d.id]) return;\n"
"      let _rk = 0, _sv = false;\n"
"      try { if (typeof window.v5651SkillRank === 'function') { const _r = window.v5651SkillRank(d, c); _rk = _r.rank || 0; _sv = !!_r.survival; } } catch (eRK) {}\n"
"      _cands.push({ d: d, ix: _ix, rank: _rk, surv: _sv });\n"
"    });\n"
"    _cands.sort(function (a, b) { if (a.surv !== b.surv) return a.surv ? -1 : 1; return (b.rank - a.rank) || (a.ix - b.ix); });\n"
"    let _chosen = null;\n"
"    for (const it of _cands) {\n"
"      const d = it.d;\n"
"      if (_gcdOn && !it.surv) continue;\n"
"      if (d.id === 'main') {\n"
"        const _mmp = (c.key === 'sword_saint_v4') ? 58 : c.skillCost;   /* v5.6.43: 검성 고유 액티브 MP 58 */\n"
"        if (u.skillCd <= 0 && u.mp >= _mmp) { sk = d; _chosen = it; break; }\n"
"      } else if (KS && ksState && KS.getSkill(d.id)) {\n"
"        const _now = Date.now();\n"
"        const _yaw = Math.atan2(target.x - u.x, target.z - u.z);\n"
"        const _cr = KS.cast(ksState, { cid: c.id, comp: c, skillId: d.id, mp: u.mp, x: u.x, z: u.z, yaw: _yaw, target: { x: target.x, z: target.z }, enemies: enemies, now: _now });\n"
"        if (_cr.ok) { knightCast = _cr; sk = d; _chosen = it; u.mp = _cr.mpAfter; u.skillCd = 0.15; break; }\n"
"      } else if (HERO_ACTIVE_SKILLS[d.id]) {\n"
"        /* v5.6.18: 세이렌 전용 액티브 — 스킬별 쿨타임(heroCd) · MP 소모 · 전용 VFX */\n"
"        const hs = HERO_ACTIVE_SKILLS[d.id];\n"
"        if (!u.heroCd) u.heroCd = {};\n"
"        if ((u.heroCd[d.id] || 0) > 0) continue;\n"
"        if (u.mp < hs.mp) continue;\n"
"        u.heroCd[d.id] = (hs.cdMs / 1000) * (1 - (c.cdReduce || 0));   // v5.6.29: 참모/군사 오라 쿨 -2%/-5%\n"
"        u.mp -= hs.mp;\n"
"        sk = d; heroActive = hs; _chosen = it; break;\n"
"      } else if (typeof v5631SkillDef === 'function' && v5631SkillDef(d.id)) {\n"
"        /* v5.6.31: 스킬북으로 습득한 공용 스킬 (일반·매직·희귀·영웅·전설) */\n"
"        const hs1 = v5631SkillDef(d.id);\n"
"        if (!u.heroCd) u.heroCd = {};\n"
"        if ((u.heroCd[d.id] || 0) > 0) continue;\n"
"        if (u.mp < hs1.mp) continue;\n"
"        u.heroCd[d.id] = (hs1.cdMs / 1000) * (1 - (c.cdReduce || 0));\n"
"        u.mp -= hs1.mp;\n"
"        sk = d; heroActive = hs1; _chosen = it; break;\n"
"      }\n"
"    }\n"
"    /* GCD — 생존/힐 스킬은 GCD 무시 즉시 발동, 그 외 스킬은 1.0초 간격 순차 발동 */\n"
"    if (_chosen && !_chosen.surv) u.v5651GcdUntil = _gnow + 1.0;\n"
"    if (_chosen) {\n"
"      state.lastGcdCast = { at: _gnow, wallAt: Date.now(), cid: c.id || c.name, name: c.name, skillId: _chosen.d.id, skillName: (heroActive && heroActive.name) || (knightCast && knightCast.name) || _chosen.d.name || _chosen.d.id, rank: _chosen.rank, surv: !!_chosen.surv, gcdUntil: u.v5651GcdUntil || null, ignoredGcd: !!(_chosen.surv && _gcdOn) };\n"
"      if (!state.v5651CastLog) state.v5651CastLog = [];\n"
"      state.v5651CastLog.push(state.lastGcdCast); if (state.v5651CastLog.length > 40) state.v5651CastLog.shift();\n"
"    }\n"
"  }\n")
rep(old_skill_sel, new_skill_sel, 1, 'gcd_skill_sel')

# ── 16) 그래픽 품질 4단 — 설정 시트 + FPS 캡 + 부팅 no-AA(절전) + 저장 필드 ──
rep("  html += v5613SettingsHtml();   // v5.6.13: [픽미업 · 하드코어 모드] 토글 (기본값 OFF 안전)\n  sheetBody.innerHTML = html;",
    "  html += v5613SettingsHtml();   // v5.6.13: [픽미업 · 하드코어 모드] 토글 (기본값 OFF 안전)\n"
    "  /* v5.6.51 #89546·#89558·#89563: 그래픽 품질 1탭 4단 [자동 / 절전(1K) / 표준(2.5K) / 최고(4K)] */\n"
    "  (function () {\n"
    "    const cur = (save && save.gfxQual) || 'auto';\n"
    "    const opts = [['auto', '자동'], ['sleep', '절전(1K)'], ['standard', '표준(2.5K)'], ['high', '최고(4K)']];\n"
    "    const curG = (window.__JIU_V5651__ && window.__JIU_V5651__.gfx) ? window.__JIU_V5651__.gfx.current() : null;\n"
    "    html += '<div class=\"inv-meta\" style=\"margin-top:8px\"><span>그래픽 품질 — 폴드8 발열 최적화 1탭 설정</span><span>적용 중 <b>' + (curG ? curG.ko : '-') + '</b> · DPR ' + (curG ? curG.dpr : '-') + ' · ' + (curG ? curG.fpsCap : '-') + 'fps · 그림자 ' + (curG && curG.shadow ? 'ON(' + curG.shadowSize + ')' : 'OFF') + '</span></div>';\n"
    "    html += '<div class=\"chips\" style=\"flex-wrap:wrap;overflow:visible\" id=\"gfxQualChips\">' + opts.map(function (o) {\n"
    "      return '<button type=\"button\" class=\"chip sm' + (cur === o[0] ? ' on gold' : '') + '\" data-act=\"gfx-qual\" data-q=\"' + o[0] + '\" aria-pressed=\"' + (cur === o[0]) + '\">' + o[1] + '</button>';\n"
    "    }).join('') + '</div>';\n"
    "    html += '<div class=\"empty-small\" style=\"padding:6px;line-height:1.5\">· <b>자동</b> — 모바일=표준(2.5K) · PC=최고(4K)<br>· <b>절전(1K)</b> — DPR 1.0 · 30fps 캡 · 실시간 그림자 OFF · 파티클 축소<br>· <b>표준(2.5K)</b> — DPR ≤ 1.5 · 60fps 캡 · 그림자 경량(1024)<br>· <b>최고(4K)</b> — DPR ≤ 2.0 · 60fps · 풀옵션(그림자 2048)</div>';\n"
    "  })();\n"
    "  sheetBody.innerHTML = html;", 1, 'gfx_settings_html')
# (fps_gate 는 animate() 의 60fps 렌더 캡으로 이동 — 아래 perf 블록)
rep("function makeSafeRenderer(oldCanvas) {\n  const attempts = [",
    "function makeSafeRenderer(oldCanvas) {\n  let attempts = [", 1, 'renderer_let')
rep("  ];\n  const errs = [];\n  for (let i = 0; i < attempts.length; i++) {",
    "  ];\n  if (typeof window.__v5651NoAA === 'function' && window.__v5651NoAA()) { attempts = [attempts[1], attempts[2], attempts[0]]; }   /* v5.6.51: 절전(1K) — antialias 절감(부팅 시 no-AA 우선) */\n  const errs = [];\n  for (let i = 0; i < attempts.length; i++) {", 1, 'renderer_noaa')
rep("    skillCfg: {}, skillBooks: 0, lite: false,",
    "    skillCfg: {}, skillBooks: 0, lite: false, gfxQual: 'auto', visitedMaps: {}, visitedZones: {},   /* v5.6.51: 그래픽 품질 자동 · 방문 지역(발도장) */", 1, 'save_default')
rep("  if (typeof s.lite !== 'boolean') s.lite = false;",
    "  if (typeof s.lite !== 'boolean') s.lite = false;\n  /* v5.6.51: 그래픽 품질 4단 · 방문 지역(발도장) 기록 (구세이브 자동 기본값) */\n  if (s.gfxQual !== 'auto' && s.gfxQual !== 'sleep' && s.gfxQual !== 'standard' && s.gfxQual !== 'high') s.gfxQual = 'auto';\n  if (!s.visitedMaps || typeof s.visitedMaps !== 'object' || Array.isArray(s.visitedMaps)) s.visitedMaps = {};\n  if (!s.visitedZones || typeof s.visitedZones !== 'object' || Array.isArray(s.visitedZones)) s.visitedZones = {};", 1, 'save_load_fields')

# ── 17) 여정 휠 — 잠금 🔒 Lv.X 필요 · 미방문 🔒 순간이동 차단 ──
rep("    let acts = '';\n    if (it.isBossRumor) {",
    "    let acts = '';\n"
    "    /* v5.6.51: 지역 최소 레벨 잠금 · 발도장 미방문 순간이동 차단 표시 */\n"
    "    const _mk51 = it.mapKey || (function () { try { return zoneMapOf(it.zoneId); } catch (e) { return null; } })();\n"
    "    const _lk51 = (typeof window.v5651LockInfo === 'function') ? window.v5651LockInfo(_mk51) : null;\n"
    "    const _unv51 = (!it.isBossRumor && _lk51 && !_lk51.locked && typeof window.v5651IsVisitedMap === 'function' && !window.v5651IsVisitedMap(_mk51));\n"
    "    if (_lk51 && _lk51.locked) {\n"
    "      acts = '<button class=\"jw-act\" type=\"button\" disabled style=\"opacity:.55;cursor:not-allowed\">🔒 Lv.' + _lk51.need + ' 필요</button><div class=\"jw-confirm\"><span>' + esc(_lk51.name) + ' — Lv.' + _lk51.need + ' 이상부터 이동할 수 있습니다 (현재 Lv.' + _lk51.lv + ')</span></div>';\n"
    "    } else if (it.isBossRumor) {", 1, 'wheel_lock_ui')
rep("'<button class=\"jw-act tele\" type=\"button\" data-rw=\"go\" data-mode=\"teleport\">' + '순간이동' + '</button>';",
    "'<button class=\"jw-act tele\" type=\"button\" data-rw=\"go\" data-mode=\"teleport\"' + (_unv51 ? ' disabled style=\"opacity:.5\"' : '') + '>' + (_unv51 ? '🔒 미방문' : '순간이동') + '</button>';", 1, 'wheel_tele_ui')
rep("    const label = it.zoneName || it.zoneId;\n    RW.lastAct = {",
    "    const label = it.zoneName || it.zoneId;\n"
    "    try { if (typeof window.v5651CanEnter === 'function' && mapKey && !window.v5651CanEnter(mapKey, { reason: 'rumor_wheel' })) return; } catch (eLk51) {}\n"
    "    if (mode === 'teleport') { try { if (typeof window.v5651IsVisitedMap === 'function' && mapKey && !window.v5651IsVisitedMap(mapKey)) { toast('🔒 미방문 — ' + label + ' 은(는) 직접 걸어가 본 지역만 순간이동할 수 있습니다', ''); state.lastV5651Unvisited = { at: Date.now(), mapKey: mapKey, zoneId: it.zoneId, name: label }; return; } } catch (eUv51) {} }\n"
    "    RW.lastAct = {", 1, 'wheel_act_lock')

# ── 18) 대륙 포탈 — 최소 레벨 잠금 (포탈 통과 차단) ──
rep("  const p = near.p;\n  state.contPortalCd = 1.8; state.contPortalArmed = false;",
    "  const p = near.p;\n"
    "  try { const _t51 = p && (p.target || (p.kind === 'catacomb' ? 'catacomb' : (p.kind === 'spider_cave' ? 'spider_b1' : null))); if (_t51 && typeof window.v5651CanEnter === 'function' && !window.v5651CanEnter(_t51, { reason: 'portal' })) { state.contPortalCd = 1.8; state.contPortalArmed = false; return null; } } catch (eLk51) {}\n"
    "  state.contPortalCd = 1.8; state.contPortalArmed = false;", 1, 'portal_lock')


# ── 20) ROI TOP 5 발열·프레임 최적화 (audit_20270102_fold8_perf — v5.6.51 반영) ──
# ① 전 맵 시야 밖 몹 컷 — highway 전용이던 거리 컷을 전 맵 공용으로 (보스룸·결투장은 전원 유지)
rep("    if (state.map === 'highway') {\n"
    "      /* v5.6.9: 관문길 전역 148마리 — 카메라 시야 밖 먼 몬스터는 렌더·스킨 애니메이션 제외 (실기기·소프트웨어 GL 프레임 보호 · AI·스폰·미니맵 점은 그대로) */\n"
    "      const _hw = TAN_H * state.camDist * state.aspect + 1.1;\n"
    "      const _cx = state.camX, _cz = state.camZ;\n"
    "      for (const e of enemies) {\n"
    "        if (!e) continue;\n"
    "        if (Math.abs(e.x - _cx) <= _hw && (e.z - _cz) >= -8.6 && (e.z - _cz) <= 3.3) visSet.add(e);\n"
    "      }\n"
    "    } else for (const e of enemies) visSet.add(e);",
    "    /* v5.6.51 ROI①: 전 맵 시야 밖 몹 렌더·스키닝·섀도·가림계산 컷 (v5.6.9 관문길 공식 일반화) — dying·보스·중간보스·현재 타겟은 항상 유지 */\n"
    "    const _isBossView51 = state.map === 'boss_island' || state.map === 'boss_catacomb' || state.map === 'duel_arena';\n"
    "    if (_isBossView51) { for (const e of enemies) visSet.add(e); }\n"
    "    else {\n"
    "      const _hw = TAN_H * state.camDist * state.aspect + 1.5;      /* 화면 밖 1.5wu 여유(팝인 0) */\n"
    "      const _cx = state.camX, _cz = state.camZ;\n"
    "      for (const e of enemies) {\n"
    "        if (!e) continue;\n"
    "        const _keep = e.dying || (karinaUnit && e === karinaUnit.target) || (e.enemyDef && (e.enemyDef.boss || e.enemyDef.midBoss));\n"
    "        if (_keep || (Math.abs(e.x - _cx) <= _hw && (e.z - _cz) >= -9.2 && (e.z - _cz) <= 3.9)) visSet.add(e);\n"
    "      }\n"
    "    }", 1, 'roi1_vis_cut')
rep("  const list = partyUnits.concat(state.summonUnits || [], enemies);\n  for (const u of list) {\n    let target = 0;",
    "  /* v5.6.51 ROI①: 가시 몹만 가림(shade) 계산 — 화면 밖 몹 worldToBgU 비용 0 (party·summon·타겟·dying 은 유지) */\n"
    "  const list = partyUnits.concat(state.summonUnits || [], enemies.filter(function (e) { return e && ((e.root && e.root.visible !== false) || e.dying || (karinaUnit && e === karinaUnit.target)); }));\n  for (const u of list) {\n    let target = 0;", 1, 'roi1_occl_vis')

# ② 60fps 렌더 캡 (120Hz 패널 대응) — animate() 에서 간격 < 16.7-1.5ms 면 이번 rAF 스킵 (게임 시간은 rawDt 기반이라 계속 흐름)
rep("function animate(now) {\n  requestAnimationFrame(animate);\n  /* v5.3.1 안전가드: 프레임 본문에서 어떤 예외가 나도 루프·렌더가 영원히 멈추지 않는다 (오류는 최대 3회만 기록) */\n  try { animateFrame(now); }",
    "let __v51LastStep = 0;\n"
    "function animate(now) {\n"
    "  requestAnimationFrame(animate);\n"
    "  /* v5.6.51 ROI②: 렌더 프레임 캡 (표준/최고 60fps · 절전 30fps) — 120Hz 패널에서 초당 렌더 120→60(−50%/초) · 게임 시간은 rawDt(벽시계) 기반이라 계속 흐름(정지 금지 준수) */\n"
    "  const _cap51 = state.v5651FpsCap || 60;\n"
    "  const _stepMs51 = 1000 / _cap51;\n"
    "  if (__v51LastStep && (now - __v51LastStep) < (_stepMs51 - 1.5)) return;\n"
    "  __v51LastStep = now;\n"
    "  /* v5.3.1 안전가드: 프레임 본문에서 어떤 예외가 나도 루프·렌더가 영원히 멈추지 않는다 (오류는 최대 3회만 기록) */\n"
    "  try { animateFrame(now); }", 1, 'roi2_fps_cap')
# ③ 자동 해상도 강하 임계 26→48fps · 기본 dprCap 2→1.5 · onResize 캡 반영
rep("      if (state.fps > 0 && state.fps < 26) state.slowStreak++; else state.slowStreak = 0;",
    "      if (state.fps > 0 && state.fps < 48) state.slowStreak++; else state.slowStreak = 0;   /* v5.6.51 ROI③: 자동 강하 임계 26→48fps */", 1, 'roi3_slow_48')
rep("  state.dprCap = 2;\n  state.dpr = Math.min(window.devicePixelRatio || 1, state.dprCap);",
    "  state.dprCap = 1.5;   /* v5.6.51 ROI③: 기본 DPR 캡 2→1.5 (표준) — 최고(4K) 모드에서만 2.0, 절전은 1.0 */\n  state.dpr = Math.min(window.devicePixelRatio || 1, state.dprCap);", 1, 'roi3_dpr_cap')
rep("  state.dpr = Math.min(window.devicePixelRatio || 1, state.dprCap, state.dpr || 2);",
    "  state.dpr = Math.min(window.devicePixelRatio || 1, state.dprCap);   /* v5.6.51: 그래픽 품질 캡 반영 */", 1, 'roi3_onresize')
# ④ 그림자 경량 — 기본 PCF · 512 (최고 모드에서 PCFSoft · 2048)
rep("  renderer.shadowMap.type = THREE.PCFSoftShadowMap;", "  renderer.shadowMap.type = THREE.PCFShadowMap;   /* v5.6.51 ROI④: PCFSoft→PCF 경량 (최고 모드에서 PCFSoft 복원) */", 1, 'roi4_shadow_type')
rep("  keyLight.shadow.mapSize.set(1024, 1024);", "  keyLight.shadow.mapSize.set(512, 512);   /* v5.6.51 ROI④: 그림자 1024→512 경량 (최고 모드에서 2048) */", 1, 'roi4_shadow_size')
# ⑤ AnimationMixer 누수 — 제거 시 JiuUal.release(info)
rep("  scene.remove(u.root);\n  removePlate(u);\n  if (u.slash) u.slash.material.dispose();\n  if (u.rig && u.rig.cloned && u.rig.mats) {\n    // v4.4a: 복제된 리깅 동료",
    "  scene.remove(u.root);\n  try { if (u.rig && u.rig.info && window.JiuUal && JiuUal.release) JiuUal.release(u.rig.info); } catch (errM51) {}   /* v5.6.51 ROI⑤: AnimationMixer 누수 0 */\n  removePlate(u);\n  if (u.slash) u.slash.material.dispose();\n  if (u.rig && u.rig.cloned && u.rig.mats) {\n    // v4.4a: 복제된 리깅 동료", 1, 'roi5_rel_ally')
rep("  scene.remove(e.root);\n  removePlate(e);\n  if (e.slash) e.slash.material.dispose();\n  if (e.rig && e.rig.cloned && e.rig.mats) {\n    // v4.6: 리깅 몬스터",
    "  scene.remove(e.root);\n  try { if (e.rig && e.rig.info && window.JiuUal && JiuUal.release) JiuUal.release(e.rig.info); } catch (errM51) {}   /* v5.6.51 ROI⑤: AnimationMixer 누수 0 (죽은 몹 믹서 잔존 0) */\n  removePlate(e);\n  if (e.slash) e.slash.material.dispose();\n  if (e.rig && e.rig.cloned && e.rig.mats) {\n    // v4.6: 리깅 몬스터", 1, 'roi5_rel_enemy')
rep("  scene.remove(u.root);\n  if (u.slash) u.slash.material.dispose();\n  if (u.rig && u.rig.cloned && u.rig.mats) u.rig.mats.forEach(m => { if (m) m.dispose(); });",
    "  scene.remove(u.root);\n  try { if (u.rig && u.rig.info && window.JiuUal && JiuUal.release) JiuUal.release(u.rig.info); } catch (errM51) {}   /* v5.6.51 ROI⑤ */\n  if (u.slash) u.slash.material.dispose();\n  if (u.rig && u.rig.cloned && u.rig.mats) u.rig.mats.forEach(m => { if (m) m.dispose(); });", 1, 'roi5_rel_summon')
rep("function removeSeirenShadow(sh) {\n  if (!sh) return;\n  try { scene.remove(sh.root); } catch (e) {}",
    "function removeSeirenShadow(sh) {\n  if (!sh) return;\n  try { scene.remove(sh.root); } catch (e) {}\n  try { if (sh.rig && sh.rig.info && window.JiuUal && JiuUal.release) JiuUal.release(sh.rig.info); } catch (errM51) {}   /* v5.6.51 ROI⑤ */", 1, 'roi5_rel_shadow')
rep("        scene.remove(su.root);\n        /* GL 자원 정리 (유닛별 클론 재질 · 슬래시 · 스폰 fx) — 반복 소환 시 소프트웨어 GL 메모리 누수 0 */",
    "        scene.remove(su.root);\n        try { if (su.rig && su.rig.info && window.JiuUal && JiuUal.release) JiuUal.release(su.rig.info); } catch (errM51) {}   /* v5.6.51 ROI⑤ */\n        /* GL 자원 정리 (유닛별 클론 재질 · 슬래시 · 스폰 fx) — 반복 소환 시 소프트웨어 GL 메모리 누수 0 */", 1, 'roi5_rel_spirit')

# ── 19) v5.6.51 통합 모듈 삽입 (boot() 직전) ──
mod = open(MOD, encoding='utf-8').read()
rep("\n\nboot();\n})();\n</script>", "\n" + mod + "\nboot();\n})();\n</script>", 1, 'module_append')

open(SRC, 'w', encoding='utf-8').write(html)
open(os.path.join(W, 'patch_v5651_log.txt'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
print('\n'.join(log))
print('DONE len', len(html))
