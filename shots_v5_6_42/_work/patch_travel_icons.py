#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 — #84521 여정 도착 = 구역 안 캠프 2.6wu 앞(안전구역 밖) / #84354 여정 휠 아이콘 webp 교체"""
P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, tag, cnt=1):
    global s
    n = s.count(old); assert n == cnt, f'[{tag}] {n} != {cnt} :: {old[:150]!r}'
    s = s.replace(old, new); print('ok', tag)

# ── 1) v5625TravelStep — 캠프 도착 판정 (#84521)
rep("""  const curId = v5625ZoneIdNow(); const dist = Math.hypot(T.x - u.x, T.z - u.z);
  const arriveR = T.kind === 'zone' ? 0.95 : 1.55;
  if (curId === T.zoneId || curId === T.gid || dist < arriveR) { v5625TravelFinish(true, 'arrived'); return false; }
  if ((state.gameT || 0) - T.gameT0 > T.timeoutGame) { v5625TravelFinish(false, 'timeout'); return false; }""",
"""  const curId = v5625ZoneIdNow();
  let arriveR = T.kind === 'zone' ? 0.95 : 1.55;
  /* v5.6.42 #84521: '싸우면서 가기'·'달려가기' 도착 = 구역 경계(마을 안전구역 모서리일 수 있음 → 몹 0 · AUTO 정지)가 아니라
     구역 안 «안전구역 밖 캠프 슬롯» 2.6wu 앞 (스폰 최소거리 2.0wu 밖 · 교전 인식 5.5wu 안) */
  if (T.campGoal) { arriveR = 2.6; T.x = T.campGoal.x; T.z = T.campGoal.z; }
  const dist = Math.hypot(T.x - u.x, T.z - u.z);
  let _tArrived = (curId === T.zoneId || curId === T.gid || dist < arriveR);
  if (T.campGoal) _tArrived = (dist < arriveR) && !safeZoneAtWorld(u.x, u.z);
  if (_tArrived) { v5625TravelFinish(true, 'arrived'); return false; }
  if ((state.gameT || 0) - T.gameT0 > T.timeoutGame) { v5625TravelFinish(false, 'timeout'); return false; }""", 'travel-step camp arrival')

# ── 2) v5625TravelToZone — T.campGoal + timeout 여유
rep("""    startedAt: Date.now(), gameT0: (state.gameT || 0), dist0: dist0, timeoutGame: Math.max(16, dist0 * 1.9 + 12), fights: 0, engaging: false,
    startX: karinaUnit.x, startZ: karinaUnit.z, travelled: 0, lastX: karinaUnit.x, lastZ: karinaUnit.z, kill0: (save && save.kills) || 0, stopGameT: 0, sprintMul: 1.42 };
  state.v5625Travel = T;""",
"""    startedAt: Date.now(), gameT0: (state.gameT || 0), dist0: dist0, timeoutGame: Math.max(16, dist0 * 1.9 + 12) + ((tgt && tgt.campArrival) ? 34 : 0), fights: 0, engaging: false,
    startX: karinaUnit.x, startZ: karinaUnit.z, travelled: 0, lastX: karinaUnit.x, lastZ: karinaUnit.z, kill0: (save && save.kills) || 0, stopGameT: 0, sprintMul: 1.42 };
  /* v5.6.42 #84521: 도착 목표 = 구역 안 캠프 슬롯 (안전구역 밖) */
  if (tgt && tgt.campArrival) T.campGoal = { x: tgt.x, z: tgt.z, slot: tgt.slotIdx != null ? tgt.slotIdx : null };
  state.v5625Travel = T;""", 'travel T campGoal')

# ── 3) 여정 휠 카테고리 아이콘 — 인라인 SVG → journey_{cat}.webp (#84354)
i0 = s.index("  const RW_ICO = {\n    hunt: '<svg")
i1 = s.index("  };\n  function rwGradeOf(x) {", i0)
new_ico = """  const RW_ICO = {
    hunt: '<img class="jw-im" src="assets/icons/journey_hunt.webp?v=5642" alt="" draggable="false">',
    boss: '<img class="jw-im" src="assets/icons/journey_boss.webp?v=5642" alt="" draggable="false">',
    dungeon: '<img class="jw-im" src="assets/icons/journey_dungeon.webp?v=5642" alt="" draggable="false">',
    npc: '<img class="jw-im" src="assets/icons/journey_npc.webp?v=5642" alt="" draggable="false">',
"""
s = s[:i0] + new_ico + s[i1:]
print('ok journey icons block')

rep("#rumorWheel .jw-node svg{width:34px;height:34px;display:block;filter:drop-shadow(0 1px 2px rgba(0,0,0,.9))}",
    "#rumorWheel .jw-node svg{width:34px;height:34px;display:block;filter:drop-shadow(0 1px 2px rgba(0,0,0,.9))}\n"
    "/* v5.6.42 #84354: 여정 휠 카테고리 무테 엠블럼 webp 4종 (256×256 RGBA) — --rc/--rg 글로우 유지 */\n"
    "#rumorWheel .jw-node .jw-im{width:36px;height:36px;display:block;object-fit:contain;pointer-events:none;user-select:none;-webkit-user-drag:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.85))}\n"
    "#rumorWheel .jw-node.top .jw-im{width:46px;height:46px}", 'journey icon css')

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
