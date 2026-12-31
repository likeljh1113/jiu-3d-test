#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.25 — 추가 지시(#69502·#69514) 몬스터 스폰 자리 어그로 해제·복귀(leash) 패치 (0 크레딧)"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[{label}] expected {n}, got {c} :: {old[:100]!r}'
    s = s.replace(old, new)
    log.append((label or old[:40], n))


rep("""  const E = e.enemyDef;
  if (safeZoneAtWorld(e.x, e.z)) { safeZoneEjectEnemy(e); return; }   // v5.6.12: 마을 안전구역 침입 몹 즉시 반발 + 타겟 해제
  let tgt;""",
"""  const E = e.enemyDef;
  if (safeZoneAtWorld(e.x, e.z)) { safeZoneEjectEnemy(e); return; }   // v5.6.12: 마을 안전구역 침입 몹 즉시 반발 + 타겟 해제
  /* v5.6.25 (#69502·#69514): 몬스터 스폰 자리(homeX·homeZ) 리시 — 플레이어가 도망가도 대륙 끝까지 추격하지 않는다
     · 리시 반경: 보스 12.0 / 정예 10.0 / 일반 8.0 wu · 초과(또는 복귀 중) → 어그로 해제 + home 으로 A* 빠른 복귀(chase 속도) · 도착(0.8) 시 _returning=false */
  const leashR = (e.contBoss || E.isBoss || E.boss) ? 12.0 : (E.elite ? 10.0 : 8.0);
  const _homeDist = Math.hypot(e.x - (e.homeX || 0), e.z - (e.homeZ || 0));
  if (e._returning || _homeDist > leashR) {
    e.target = null; e.provoked = false; e._returning = true;
    e._leashBroke = (e._leashBroke || 0) + ((_homeDist > leashR) ? 1 : 0);
    const _hx = (e.homeX || 0), _hz = (e.homeZ || 0), _hd = Math.hypot(_hx - e.x, _hz - e.z);
    if (_hd < 0.8) {
      e._returning = false; e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.runAmt = 0; e.wtX = null; e.wtZ = null; e._leashDone = (e._leashDone || 0) + 1;
    } else {
      const _chase = E.speed * (E.chaseMul || 1.6);
      const _step = Math.min(_chase * dt, _hd);
      const _dx = _hx - e.x, _dz = _hz - e.z;
      const _m = navMoveTo(e, _hx, _hz, _step, dt, 0.16);
      e.targetYaw = Math.atan2(_m ? _m.x : _dx, _m ? _m.z : _dz);
      e.yaw += shortest(e.targetYaw - e.yaw) * Math.min(1, dt * 8);
      e.moving = true; e.walkSpeed = 0.9; e.curSpd = _chase; e.runAmt = 1;
    }
    return;
  }
  let tgt;""", 1, 'enemy-leash')

rep("    autoFill: (by) => v5616AutoFillParty(by),",
"""    leash: () => enemies.filter(e => e && !e.dying).map(e => { const E = e.enemyDef || {}; const r = (e.contBoss || E.isBoss || E.boss) ? 12.0 : (E.elite ? 10.0 : 8.0); const hx = e.homeX || 0, hz = e.homeZ || 0;
      return { kind: e.variant || e.kind, x: +e.x.toFixed(2), z: +e.z.toFixed(2), homeX: +hx.toFixed(2), homeZ: +hz.toFixed(2), homeDist: +Math.hypot(e.x - hx, e.z - hz).toFixed(2), leashR: r, returning: !!e._returning, brokeCount: e._leashBroke || 0, doneCount: e._leashDone || 0, target: e.target ? (e.target.comp ? e.target.comp.name : (e.target.kind || 'ally')) : null, provoked: !!e.provoked, hp: Math.round(e.hp) }; }),
    enemyDefs: (k) => { const E = ENEMY_DEFS[k]; return E ? { name: E.name, lv: E.lv, aggro: E.aggro, speed: E.speed, range: E.range, elite: !!E.elite, boss: !!E.boss, passive: !!E.passive } : null; },
    autoFill: (by) => v5616AutoFillParty(by),""", 1, 'leash-api')

io.open(P, 'w', encoding='utf-8').write(s)
print('PATCH-B OK  %d -> %d chars (+%d)' % (orig, len(s), len(s) - orig))
for l, n in log: print('  %-20s x%d' % (l, n))
