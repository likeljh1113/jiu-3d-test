#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 패치 (0 크레딧 · 기준 v5.6.8 aa76096)
  1. 관문길 몬스터 2.5~3배 증원 + 5구역 전역 균등 재배치(전역 통합 스폰 플랜 148슬롯 = 2.96×) + 리젠 단축 + AUTO 자동 순찰
  2. 상단 맵 탭 «관문 관문길» → «관문길» · 좌상단 미니 상태창 스킬 쿨타임 «2.1s» 아이콘 겹침 제거(아이콘 아래 별도 배지)
  3. 지휘 자동·권장 — highway(Lv.10~15) 정식 등록 · AUTO ON·레벨업·주기 체크 자동 이동 · 수동 맵 선택 존중
     (모션 교정은 patch_569_motion.py 에서 별도 적용)
  · 백업: shots_v5_6_9/backup/index_v568.html · jiu3d_command_core_v568.js
  · 새 localStorage 키 0 · 유니코드 이모지 신규 0
"""
import io

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
C = f'{ROOT}/assets/jiu3d_command_core.js'
s = io.open(P, encoding='utf-8').read()
c = io.open(C, encoding='utf-8').read()
n = 0


def rep(old, new, cnt=1):
    global s, n
    k = s.count(old)
    if k != cnt:
        raise SystemExit(f'REPLACE FAIL (count={k}, expected={cnt}): {old[:160]!r}')
    s = s.replace(old, new)
    n += 1


def repc(old, new, cnt=1):
    global c
    k = c.count(old)
    if k != cnt:
        raise SystemExit(f'CORE REPLACE FAIL (count={k}, expected={cnt}): {old[:160]!r}')
    c = c.replace(old, new)


# ══════ 1. 버전 문자열 ══════
rep('<title>《JIU ONLINE》 3D · v5.6.8 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.9 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.8</span>', '<span class="hud-badge">3D · v5.6.9</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.8</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.9</div>')
rep("  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.8 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.8 · ' + label);",
    "  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.9 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.9 · ' + label);")

# ══════ 2. 상단 맵 탭 — «관문 관문길» 중복 제거 → «관문길» ══════
rep('<button type="button" class="map-tab" data-map="highway" role="tab" aria-selected="false"><i>관문</i><span class="mt-full">관문길</span><span class="mt-short">관문길</span></button>',
    '<button type="button" class="map-tab" data-map="highway" role="tab" aria-selected="false"><span class="mt-full">관문길</span><span class="mt-short">관문길</span></button>')

# ══════ 3. CSS — 미니 상태창 스킬 쿨타임 배지(아이콘 겹침 0px) ══════
CSS_569 = (
    '\n/* ═════════════ v5.6.9 — 좌상단 미니 상태창 스킬 쿨타임 «2.1s» 겹침 수정 (2551) ═════════════\n'
    '   아이콘 위에 숫자를 얹지 않고 «아이콘 바로 아래 별도 배지 스트립» 으로 분리 — 아이콘과 겹침 0px · 폰트 7px(900×432 6px) · 골드 테두리 배지 */\n'
    '.ms-sk{overflow:visible}\n'
    '.ms-sk .jiu-lol{border-radius:3px}\n'
    '.ms-sk .ms-sweep{border-radius:3px}\n'
    '.ms-sk .ms-skt{position:absolute;inset:auto;top:calc(100% + 1px);left:50%;transform:translateX(-50%);z-index:3;display:block;height:8px;line-height:7px;padding:0 2px;border-radius:3px;\n'
    '  background:#05090f;border:1px solid rgba(242,206,110,.62);box-shadow:0 1px 2px rgba(0,0,0,.85);font-size:7px;font-weight:900;letter-spacing:-.02em;color:#ffe9a8;text-shadow:none;white-space:nowrap;pointer-events:none}\n'
    '.mini-status .ms-skills{padding-bottom:9px}\n'
    '.mini-status .ms-statline{margin-top:0}\n'
    '@media (max-height:480px){\n'
    '  .ms-sk .ms-skt{font-size:6px;height:7px;line-height:6px;padding:0 1.5px;top:calc(100% + 1px);border-radius:2.5px}\n'
    '  .mini-status .ms-skills{padding-bottom:8px}\n'
    '}\n'
    '@media (max-width:520px){.ms-sk .ms-skt{font-size:6.5px}}\n'
)
rep('\n</style>\n', CSS_569 + '\n</style>\n')

# ══════ 4. 관문길 5구역 균등 증원 — 전역 통합 스폰 플랜 (기존 구역당 10 = 총 50 → 148 = 2.96×) ══════
rep("""const HIGHWAY_ZONE_BY_ID = {};
HIGHWAY_ZONES.forEach(z => { HIGHWAY_ZONE_BY_ID[z.id] = z; });
function highwayZoneAtUV(u, v) {""",
"""const HIGHWAY_ZONE_BY_ID = {};
HIGHWAY_ZONES.forEach(z => { HIGHWAY_ZONE_BY_ID[z.id] = z; });
/* v5.6.9 (#61231 · #61242 · #61245): 관문길 몬스터 2.5~3배 대폭 증원 + 전 구역 균등 재배치
   · 캠프 수/크기를 구역 면적·동선에 맞춰 배분 — 서쪽 갈림길 35 · 원형 광장 29 · 지하묘지 성문 29 · 석조 아치교 23 · 성채 출구 32 = 148 슬롯 (기존 5×10=50 대비 2.96×)
   · 5구역 캠프를 «한 장의 전역 플랜» 으로 동시에 유지 → 원형 광장·성문 앞·아치교 양측·성채 출구까지 빈 구역 0 · 미니맵 전 구역 몬스터 점 분산 */
const HIGHWAY_SPAWN_PLANS = {
  hw_west:   [6, 5, 5, 4, 4, 3, 3, 3, 2],   // 35 · 9캠프
  hw_plaza:  [6, 5, 4, 4, 3, 3, 2, 2],      // 29 · 8캠프
  hw_gate:   [6, 5, 4, 4, 3, 3, 2, 2],      // 29 · 8캠프
  hw_bridge: [5, 4, 4, 3, 3, 2, 2],         // 23 · 7캠프
  hw_exit:   [6, 5, 4, 4, 3, 3, 3, 2, 2],   // 32 · 9캠프
};
const SPAWN_RULES_HW = { normalMin: 1.4, normalMax: 2.8, edgeWaitMax: 2, campMinDist: 0.40 };   // v5.6.9: 관문길 리젠 3~8초 → 1.4~2.8초 단축 · 화면 중앙 대기 2회
function highwayZoneAtUV(u, v) {""")

rep("""const spawner = { map: null, zoneId: null, camps: [], slots: [], planCount: 0 };""",
    """const spawner = { map: null, zoneId: null, camps: [], slots: [], planCount: 0, zoneCount: null };""")

# buildZoneSpawnPlan — sizes lookup + campMinDist
rep("""function buildZoneSpawnPlan(zone) {
  const sizes = ZONE_SPAWN_PLANS[zone.id] || [3, 2, 2, 2, 1];
  const total = sizes.reduce((a, b) => a + b, 0);""",
"""function buildZoneSpawnPlan(zone) {
  const sizes = ZONE_SPAWN_PLANS[zone.id] || (state.map === 'highway' ? HIGHWAY_SPAWN_PLANS[zone.id] : null) || [3, 2, 2, 2, 1];
  const total = sizes.reduce((a, b) => a + b, 0);""")

rep("""      if (!best || Math.sqrt(bd) < 0.55) break;   // 너무 좁아지면 중단""",
    """      if (!best || Math.sqrt(bd) < (state.map === 'highway' ? SPAWN_RULES_HW.campMinDist : 0.55)) break;   // 너무 좁아지면 중단 (v5.6.9: 관문길은 0.40 — 캠프 7~9개 균등 배치)""")

# 전역 통합 플랜 + initZoneSpawn
rep("""function resetFieldSpawner() { spawner.map = null; spawner.zoneId = null; spawner.camps = []; spawner.slots = []; spawnQueue.length = 0; }
function initZoneSpawn(zone) {
  const plan = buildZoneSpawnPlan(zone);
  if (!plan.slots.length) return false;   // 배경 매핑(bg)·마스크 준비 전이면 다음 프레임 재시도
  spawner.map = state.map; spawner.zoneId = zone.id; spawner.camps = plan.camps;
  spawner.planCount = plan.total;
  spawner.slots = plan.slots.map((sl, i) => ({ camp: sl.camp, x: sl.x, z: sl.z, aliveEnemy: null, respawnT: 0.3 + i * 0.34 + Math.random() * 0.3, waitN: 0, kind: null }));""",
"""function resetFieldSpawner() { spawner.map = null; spawner.zoneId = null; spawner.camps = []; spawner.slots = []; spawner.zoneCount = null; spawnQueue.length = 0; }
/* v5.6.9: 관문길 전역 통합 스폰 플랜 — 5구역 캠프를 한 번에 (슬롯마다 자기 구역 pool 로 몬스터 종 결정) */
function buildHighwayFieldPlan() {
  const camps = [], slots = []; let total = 0; const zoneCount = {};
  for (const z of HIGHWAY_ZONES) {
    const p = buildZoneSpawnPlan(z);
    const off = camps.length;
    p.camps.forEach(c2 => camps.push({ x: c2.x, z: c2.z, size: c2.size, zone: z.id }));
    p.slots.forEach(s2 => slots.push({ camp: s2.camp + off, x: s2.x, z: s2.z, zone: z.id }));
    zoneCount[z.id] = { camps: p.camps.length, slots: p.slots.length };
    total += p.total;
  }
  return { camps: camps, slots: slots, total: total, zoneCount: zoneCount };
}
function initZoneSpawn(zone) {
  const hwAll = state.map === 'highway';
  const plan = hwAll ? buildHighwayFieldPlan() : buildZoneSpawnPlan(zone);
  if (!plan.slots.length) return false;   // 배경 매핑(bg)·마스크 준비 전이면 다음 프레임 재시도
  spawner.map = state.map; spawner.zoneId = hwAll ? 'highway_all' : zone.id; spawner.camps = plan.camps;
  spawner.planCount = plan.total; spawner.zoneCount = plan.zoneCount || null;
  if (hwAll) {
    /* v5.6.9: 148슬롯 — 0.15초 간격으로 4초 안에 전 구역 캠프가 살아난다 */
    spawner.slots = plan.slots.map((sl, i) => ({ camp: sl.camp, x: sl.x, z: sl.z, zone: sl.zone || null, aliveEnemy: null, respawnT: 0.2 + (i % 26) * 0.15 + Math.random() * 0.25, waitN: 0, kind: null }));
    return true;
  }
  spawner.slots = plan.slots.map((sl, i) => ({ camp: sl.camp, x: sl.x, z: sl.z, zone: null, aliveEnemy: null, respawnT: 0.3 + i * 0.34 + Math.random() * 0.3, waitN: 0, kind: null }));""")

rep("""            spawner.slots.push({ camp: -1 - c, x: sx, z: sz, aliveEnemy: null, respawnT: 0.15 + added * 0.12 + Math.random() * 0.2, waitN: 0, kind: null, near: true });""",
    """            spawner.slots.push({ camp: -1 - c, x: sx, z: sz, zone: null, aliveEnemy: null, respawnT: 0.15 + added * 0.12 + Math.random() * 0.2, waitN: 0, kind: null, near: true });""")

# respawnDelayFor — highway 단축 리젠
rep("""function respawnDelayFor(E) {
  if (!E) return rand(SPAWN_RULES.normalMin, SPAWN_RULES.normalMax);
  if (E.boss) return state.map === 'boss_catacomb' ? BOSS_ROOM_CATACOMB.respawn : BOSS_ROOM.respawn;
  if (E.elite) return 3600;   // v5.6.2 (#57068): ★ 정예 리스폰 1시간 (v90 확정 쿨타임) — save.eliteCdUntil 절대시각 영속
  if (E.lucky) return rand(SPAWN_RULES.luckyMin, SPAWN_RULES.luckyMax);
  return rand(SPAWN_RULES.normalMin, SPAWN_RULES.normalMax);
}""",
"""function respawnDelayFor(E) {
  if (!E) return rand(SPAWN_RULES.normalMin, SPAWN_RULES.normalMax);
  if (E.boss) return state.map === 'boss_catacomb' ? BOSS_ROOM_CATACOMB.respawn : BOSS_ROOM.respawn;
  if (E.elite) return 3600;   // v5.6.2 (#57068): ★ 정예 리스폰 1시간 (v90 확정 쿨타임) — save.eliteCdUntil 절대시각 영속
  if (E.lucky) return rand(SPAWN_RULES.luckyMin, SPAWN_RULES.luckyMax);
  if (state.map === 'highway') return rand(SPAWN_RULES_HW.normalMin, SPAWN_RULES_HW.normalMax);   // v5.6.9: 관문길 리젠 단축
  return rand(SPAWN_RULES.normalMin, SPAWN_RULES.normalMax);
}""")

# updateSpawns — 전역 플랜 키 · 슬롯 구역 pool · 관문길 리젠/대기
rep("""  if (spawner.map !== state.map || spawner.zoneId !== zone.id) {
    // 구역 변경: 이전 구역의 필드 몹은 리더 근처(1.8)만 남기고 정리 후 새 캠프 플랜
    for (const e of enemies.slice()) {
      if (e.dying || (e.slotIdx == null || e.slotIdx < 0)) continue;
      if (Math.hypot(e.x - karinaUnit.x, e.z - karinaUnit.z) > 1.8) removeEnemy(e);
    }
    if (!initZoneSpawn(zone)) return;
  }
  if (!state.playing || state.view !== 'battle') return;
  const W = innerWidth, H = innerHeight;
  for (let i = 0; i < spawner.slots.length; i++) {
    const sl = spawner.slots[i];
    if (sl.aliveEnemy) {
      if (sl.aliveEnemy.dying || enemies.indexOf(sl.aliveEnemy) < 0) { sl.aliveEnemy = null; if (!(sl.respawnT > 0)) sl.respawnT = rand(SPAWN_RULES.normalMin, SPAWN_RULES.normalMax); }
      else continue;
    }
    if (sl.respawnT > 0) { sl.respawnT -= dt; if (sl.respawnT > 0) continue; }
    if (Math.hypot(sl.x - karinaUnit.x, sl.z - karinaUnit.z) < SPAWN_RULES.spawnMinDist) { sl.respawnT = 0.5; continue; }   // 코앞 즉시 팝업 금지
    const sp = worldToScreenRaw(sl.x, 0.35, sl.z);
    const central = !!(sp && sp.x > W * 0.2 && sp.x < W * 0.8 && sp.y > H * 0.2 && sp.y < H * 0.84);
    if (central && sl.waitN < SPAWN_RULES.edgeWaitMax) { sl.waitN++; sl.respawnT = 0.55; continue; }   // 시야 가장자리 우선
    sl.waitN = 0;
    const kind = weightedEnemyKind(Date.now() < (Number(save.eliteCdUntil) || 0));""",
"""  const planKey = state.map === 'highway' ? 'highway_all' : zone.id;   // v5.6.9: 관문길은 5구역 전역 플랜 유지(구역 경계마다 리셋 0)
  if (spawner.map !== state.map || spawner.zoneId !== planKey) {
    // 구역 변경: 이전 구역의 필드 몹은 리더 근처(1.8)만 남기고 정리 후 새 캠프 플랜
    for (const e of enemies.slice()) {
      if (e.dying || (e.slotIdx == null || e.slotIdx < 0)) continue;
      if (Math.hypot(e.x - karinaUnit.x, e.z - karinaUnit.z) > 1.8) removeEnemy(e);
    }
    if (!initZoneSpawn(zone)) return;
  }
  if (!state.playing || state.view !== 'battle') return;
  const W = innerWidth, H = innerHeight;
  const hwMap = state.map === 'highway';
  const rrMin = hwMap ? SPAWN_RULES_HW.normalMin : SPAWN_RULES.normalMin, rrMax = hwMap ? SPAWN_RULES_HW.normalMax : SPAWN_RULES.normalMax;
  const edgeMax = hwMap ? SPAWN_RULES_HW.edgeWaitMax : SPAWN_RULES.edgeWaitMax;
  for (let i = 0; i < spawner.slots.length; i++) {
    const sl = spawner.slots[i];
    if (sl.aliveEnemy) {
      if (sl.aliveEnemy.dying || enemies.indexOf(sl.aliveEnemy) < 0) { sl.aliveEnemy = null; if (!(sl.respawnT > 0)) sl.respawnT = rand(rrMin, rrMax); }
      else continue;
    }
    if (sl.respawnT > 0) { sl.respawnT -= dt; if (sl.respawnT > 0) continue; }
    if (Math.hypot(sl.x - karinaUnit.x, sl.z - karinaUnit.z) < SPAWN_RULES.spawnMinDist) { sl.respawnT = 0.5; continue; }   // 코앞 즉시 팝업 금지
    const sp = worldToScreenRaw(sl.x, 0.35, sl.z);
    const central = !!(sp && sp.x > W * 0.2 && sp.x < W * 0.8 && sp.y > H * 0.2 && sp.y < H * 0.84);
    if (central && sl.waitN < edgeMax) { sl.waitN++; sl.respawnT = 0.55; continue; }   // 시야 가장자리 우선
    sl.waitN = 0;
    const kind = weightedEnemyKind(Date.now() < (Number(save.eliteCdUntil) || 0), sl.zone || undefined);""")

# weightedEnemyKind — 슬롯 구역 pool
rep("""function weightedEnemyKind(noElite) {
  const def = MAP_DEFS[state.map] || MAP_DEFS.island;""",
    """function weightedEnemyKind(noElite, zoneOverride) {
  const def = MAP_DEFS[state.map] || MAP_DEFS.island;""")
rep("""  } else if (state.map === 'highway') {
    const z = zoneAtWorld(karinaUnit ? karinaUnit.x : 0, karinaUnit ? karinaUnit.z : 0) || HIGHWAY_ZONES[0];
    pool = z.pool;
  }
  let keys = Object.keys(pool).filter(k => ENEMY_DEFS[k]);""",
"""  } else if (state.map === 'highway') {
    const z = (zoneOverride && HIGHWAY_ZONE_BY_ID[zoneOverride]) || zoneAtWorld(karinaUnit ? karinaUnit.x : 0, karinaUnit ? karinaUnit.z : 0) || HIGHWAY_ZONES[0];
    pool = z.pool;
  }
  let keys = Object.keys(pool).filter(k => ENEMY_DEFS[k]);""")

# ══════ 5. AUTO 자동 순찰 — 탐색 반경(7.5) 내 몹 0이면 가까운 몬스터/다음 스폰 캠프로 이동 ══════
rep("""function updateLeaderBattle(dt, t) {
  const u = karinaUnit, c = u.comp;""",
"""/* v5.6.9 (#61242 · #61245): AUTO ON — 지금 반경(7.5) 안에 살아 있는 몬스터가 0이면 멈춰 서지 않고
   «가장 가까운 살아 있는 몬스터 → (없거나 너무 멀면) 다음 스폰 캠프/슬롯» 으로 자동 순찰·이동한다.
   · 관문길 5구역 전역 스폰과 맞물려 연속 교전이 끊기지 않는다 (세이렌 «처치 완료» 정지 현상 해소) */
function autoPatrolPick(u) {
  let best = null, bd = 1e18;
  for (const e of enemies) {
    if (!e || e.dying || e.hp <= 0) continue;
    if (Math.hypot(e.x - u.x, e.z - u.z) < 0.62) continue;   // 코앞은 이미 전투 대상
    const d = Math.hypot(e.x - u.x, e.z - u.z);
    if (d < bd) { bd = d; best = e; }
  }
  if (best && bd <= 26) return { x: best.x, z: best.z, kind: 'enemy', d: bd };
  let sx = null, sz = null, sd = 1e18;
  for (const sl of (spawner.slots || [])) {
    if (sl.aliveEnemy && !sl.aliveEnemy.dying) continue;
    const d = Math.hypot(sl.x - u.x, sl.z - u.z);
    if (d > 0.9 && d < sd) { sd = d; sx = sl.x; sz = sl.z; }
  }
  if (sx != null) return { x: sx, z: sz, kind: 'camp', d: sd };
  if (best) return { x: best.x, z: best.z, kind: 'enemy', d: bd };
  return null;
}
function autoPatrolStep(u, dt, c) {
  if (!u || !c) return false;
  if (state.map === 'duel_arena' || state.map === 'boss_island' || state.map === 'boss_catacomb') return false;
  if (!save || !save.auto) return false;
  const p = autoPatrolPick(u);
  if (!p || p.d < 0.85) { state.autoPatrol = null; return false; }
  const sp = MOVE_SPD.leaderAuto * (c.moveSpdMul || 1) * greenMul() * (c.key === 'seiren' ? 1.08 : 1);
  const step = Math.min(sp * dt, p.d - 0.55);
  if (step > 0) {
    const dx = p.x - u.x, dz = p.z - u.z;
    const mdir = navMoveTo(u, p.x, p.z, step, dt, UNIT_COL_R);
    u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);
    u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 9);
    u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;
  }
  state.autoPatrol = { at: Date.now(), x: +p.x.toFixed(2), z: +p.z.toFixed(2), kind: p.kind, d: +p.d.toFixed(2) };
  return true;
}
function updateLeaderBattle(dt, t) {
  const u = karinaUnit, c = u.comp;""")

rep("""  const prevTgt = u.target;
  const tgt = (u.target && !u.target.dying && u.target.hp > 0) ? u.target : nearestEnemy(u, 7.5);
  u.target = tgt;
  if (!tgt) { u.moving = false; u.walkSpeed = 0; return; }""",
"""  const prevTgt = u.target;
  const tgt = (u.target && !u.target.dying && u.target.hp > 0) ? u.target : nearestEnemy(u, 7.5);
  u.target = tgt;
  if (!tgt) {
    /* v5.6.9: 탐색 반경 내 몹 0 → 자동 순찰 (가까운 몬스터/다음 스폰 캠프로 이동) · 키보드/탭 수동 이동 중에는 위에서 이미 return */
    if (!autoPatrolStep(u, dt, c)) { u.moving = false; u.walkSpeed = 0; u.curSpd = 0; }
    return;
  }
  state.autoPatrol = null;""")

# ══════ 6. 지휘 자동·권장 — highway 정식 등록 + 호스트 자동 이동 ══════
rep("""function ccHostZoneForRecommendation(rec) {
  if (!rec || !rec.zone) return null;
  const band = Number(rec.recLv) || 1;
  const list = rec.zone === 'catacomb' ? CATACOMB_ZONES : ISLAND_ZONES;
  if (!list || !list.length) return null;
  let best = list[0], bd = 1e9;
  for (const z of list) {
    const mid = (z.lvMin + z.lvMax) / 2;
    const d = band < z.lvMin ? (z.lvMin - band) : (band > z.lvMax ? (band - z.lvMax) : 0);
    const score = d * 10 + Math.abs(mid - band);
    if (score < bd) { bd = score; best = z; }
  }
  return { map: rec.zone, zoneId: best.id, name: (best.idx ? best.idx + ' ' : '') + best.name, lvMin: best.lvMin, lvMax: best.lvMax, recLv: band, recLabel: rec.label || '' };
}""",
"""function ccHostZoneForRecommendation(rec) {
  if (!rec || !rec.zone) return null;
  const band = Number(rec.recLv) || 1;
  /* v5.6.9 (#61255 · #61270): 관문길(highway, Lv.10~15) 정식 등록 — 자동·권장 추천이 highway 면 HIGHWAY_ZONES 에서 구역 선택 */
  const list = rec.zone === 'catacomb' ? CATACOMB_ZONES : (rec.zone === 'highway' ? HIGHWAY_ZONES : ISLAND_ZONES);
  if (!list || !list.length) return null;
  let best = list[0], bd = 1e9;
  for (const z of list) {
    const mid = (z.lvMin + z.lvMax) / 2;
    const d = band < z.lvMin ? (z.lvMin - band) : (band > z.lvMax ? (band - z.lvMax) : 0);
    const score = d * 10 + Math.abs(mid - band);
    if (score < bd) { bd = score; best = z; }
  }
  const nm = rec.zone === 'highway' ? ('관문길 · ' + best.name) : ((best.idx ? best.idx + ' ' : '') + best.name);
  return { map: rec.zone, zoneId: best.id, name: nm, lvMin: best.lvMin, lvMax: best.lvMax, recLv: band, recLabel: rec.label || '' };
}""")

rep("""function ccTravelToHuntTarget(t) {
  if (!t || !t.map || !MAP_DEFS[t.map]) return Promise.resolve(false);
  const go = () => { try { return t.map === 'catacomb' ? teleportCatacombZone(t.zoneId) : teleportIslandZone(t.zoneId); } catch (e) { return false; } };
  if (state.map !== t.map) return switchMap(t.map, { force: true }).then((ok) => ok ? go() : false).catch(() => false);
  return Promise.resolve(go());
}""",
"""function ccTravelToHuntTarget(t) {
  if (!t || !t.map || !MAP_DEFS[t.map]) return Promise.resolve(false);
  const go = () => { try { return t.map === 'catacomb' ? teleportCatacombZone(t.zoneId) : (t.map === 'highway' ? teleportHighwayZone(t.zoneId) : teleportIslandZone(t.zoneId)); } catch (e) { return false; } };
  if (state.map !== t.map) return switchMap(t.map, { force: true }).then((ok) => ok ? go() : false).catch(() => false);
  return Promise.resolve(go());
}
/* ── v5.6.9 (#61255 · #61270): 지휘 «자동·권장» — ob-apply 클릭 때뿐 아니라 AUTO ON 전환 · 레벨업 · 주기 체크에서도
   현재 대표 레벨 기준 권장 사냥터가 «현재 맵과 다르면» 자동으로 이동/전환한다 (말섬 갇힘 해소 · Lv.23 → ② 잿빛 지하묘지 · Lv.10~15 → 관문길)
   · 사용자가 직접 탭/월드맵/나룻배/포탈로 다른 맵을 고르면 ccAutoHold 로 «수동 선택 존중» — 레벨업·AUTO OFF→ON·지휘 재적용 전까지 즉시 되끌지 않는다 */
function ccBasisLvNow() {
  try {
    const ids = mainPartyIds(), L = compById('karina'); const c2 = ids[1] ? compById(ids[1]) : null;
    const o = (CMD && CMD.state) ? (CMD.state().onboard || {}) : {};
    const b = CMD ? CMD.basisInfo(undefined, L ? L.lv : 1, c2 ? c2.lv : null, { risk: o.risk || 'balanced', traitKey: L ? L.trait : '' }) : null;
    return b ? b.lv : 1;
  } catch (e) { return 1; }
}
function ccMarkManualMap(reason) { if (!save || !save.auto) return; state.ccManualPending = { at: Date.now(), reason: reason || 'manual' }; }
function ccAutoTravelTick(force, reason) {
  if (!CMD || !save || !state.playing || !save.auto) return null;
  if (state.view !== 'battle' || state.fadeActive || mapSwitching) return null;
  if (state.map === 'duel_arena' || state.map === 'boss_island' || state.map === 'boss_catacomb') return null;
  const ob = CMD.state().onboard || {};
  if (String(ob.zone) !== 'auto') return null;
  let travel = null; try { travel = ccAutoRecommended(); } catch (e) { travel = null; }
  if (!travel || !travel.zoneId || !travel.map || !MAP_DEFS[travel.map]) return null;
  const hold = state.ccAutoHold || null;
  if (state.map === travel.map) { if (hold && hold.map === state.map) state.ccAutoHold = null; return null; }
  if (hold && hold.map === state.map && hold.lv === travel.lv) return null;   // 수동 선택 존중 (같은 레벨 동안 유지)
  if (hold && hold.map === state.map && hold.lv !== travel.lv) state.ccAutoHold = null;   // 레벨업 → 다시 권장 사냥터로
  const nowT = Date.now();
  if (state.ccAutoTryAt && nowT - state.ccAutoTryAt < (force ? 1200 : 3000)) return null;
  state.ccAutoTryAt = nowT;
  state.ccAutoHold = null;
  state.ccLastAuto = { at: nowT, map: travel.map, zoneId: travel.zoneId, name: travel.name, lv: travel.lv, recLv: travel.recLv, lvMin: travel.lvMin, lvMax: travel.lvMax, basis: travel.basis, arrived: null, reason: reason || 'tick' };
  Promise.resolve(ccTravelToHuntTarget(travel)).then((ok) => { try { if (state.ccLastAuto) { state.ccLastAuto.arrived = ok ? travel.zoneId : null; state.ccLastAuto.arrivedAt = Date.now(); state.ccLastAuto.ok = !!ok; } } catch (e) {} });
  toast('지휘 자동 이동 — 추천 ' + travel.name + ' (Lv.' + travel.lvMin + '~' + travel.lvMax + ')', 'gold');
  return travel;
}""")

# cycleAutoMode — AUTO ON 전환 시 자동 이동 트리거 (+ OFF→ON 이면 수동 선택 홀드 해제)
rep("""  const r = CMD.cycleAuto(save.auto);         // ★ 현재 save.auto 를 넣고 다음 상태를 돌려받는다
  save.auto = r.on;                           // 3D 엔진의 AUTO 플래그 (단일 진실: save.auto)
  if (!save.auto) { state.manualDest = null; state.manualT = 0; }
  saveNow(); updateHud(); unlockAudio();""",
"""  const wasAuto = !!save.auto;
  const r = CMD.cycleAuto(save.auto);         // ★ 현재 save.auto 를 넣고 다음 상태를 돌려받는다
  save.auto = r.on;                           // 3D 엔진의 AUTO 플래그 (단일 진실: save.auto)
  if (!save.auto) { state.manualDest = null; state.manualT = 0; }
  saveNow(); updateHud(); unlockAudio();
  if (save.auto && !wasAuto) { state.ccAutoHold = null; try { ccAutoTravelTick(true, 'auto_on'); } catch (e) {} }   // v5.6.9: AUTO ON 전환 → 권장 사냥터 자동 이동""")

# 지휘 패널 — highway 칩
rep("""  const ZSHORT = { auto: '자동', island: '① 섬', catacomb: '② 묘지' };""",
    """  const ZSHORT = { auto: '자동', island: '① 섬', highway: '관문길', catacomb: '② 묘지' };""")
rep("""      ['auto', 'island', 'catacomb'].map(z => '<button type="button" class="cc-btn cc-chip' + (String(o.zone) === z ? ' on' : '') + '" data-cc="ob" data-ob="zone" data-val="' + z + '">' + (z === 'auto' ? '자동·권장' : CMD.zoneMarkName(z)) + '</button>').join('') +""",
    """      ['auto', 'island', 'highway', 'catacomb'].map(z => '<button type="button" class="cc-btn cc-chip' + (String(o.zone) === z ? ' on' : '') + '" data-cc="ob" data-ob="zone" data-val="' + z + '">' + (z === 'auto' ? '자동·권장' : CMD.zoneMarkName(z)) + '</button>').join('') +""")

# ob-apply — 수동 홀드 해제
rep("""    const r = CMD.applyOnboard({ rehunt: !!o.rehunt, zone: o.zone, risk: o.risk, autoOn: true });
    save.auto = true; CMD.syncHostAuto(true); saveNow();""",
"""    const r = CMD.applyOnboard({ rehunt: !!o.rehunt, zone: o.zone, risk: o.risk, autoOn: true });
    save.auto = true; CMD.syncHostAuto(true); saveNow();
    state.ccAutoHold = null; state.ccAutoTryAt = 0;   // v5.6.9: 지휘 재적용 → 자동 이동 재개""")

# 주기 체크 1초 — 레벨업 포함 자동 이동
rep("""setInterval(function () {                      // v90 v77 — 자동 재사냥 대기 (200ms)""",
"""setInterval(function () {                      // v5.6.9 — 지휘 자동·권장: AUTO ON·레벨업·주기(1s) 체크로 권장 사냥터 자동 이동
  if (!CMD || !save || !state.playing) return;
  try { ccAutoTravelTick(false, 'tick'); } catch (e) {}
}, 1000);
setInterval(function () {                      // v90 v77 — 자동 재사냥 대기 (200ms)""")

# 수동 맵 선택 존중 — 탭 클릭 / 월드맵 / 나룻배·포탈 / 주문서
rep("""  if (b.dataset.map === state.map) return;
  unlockAudio();
  if (b.dataset.map === 'highway' && state.map === 'island') { travelIslandToHighway(); return; }   // v5.6.8: 나룻배 100 루멘 · 0.4초 페이드""",
"""  if (b.dataset.map === state.map) return;
  unlockAudio();
  ccMarkManualMap('tab');   // v5.6.9: 사용자가 직접 고른 맵 — 지휘 자동 이동이 곧바로 되끌지 않도록 존중
  if (b.dataset.map === 'highway' && state.map === 'island') { travelIslandToHighway(); return; }   // v5.6.8: 나룻배 100 루멘 · 0.4초 페이드""")

rep("""function worldMapGoZone(zoneId) {
  const all = (WORLD_ZONE_CHOICES[1] || []).concat(WORLD_ZONE_CHOICES[2] || [], WORLD_ZONE_CHOICES[10] || []);
  const c = all.find(x => x.id === zoneId);
  if (!c) return false;
  closeWorldMap();""",
"""function worldMapGoZone(zoneId) {
  const all = (WORLD_ZONE_CHOICES[1] || []).concat(WORLD_ZONE_CHOICES[2] || [], WORLD_ZONE_CHOICES[10] || []);
  const c = all.find(x => x.id === zoneId);
  if (!c) return false;
  closeWorldMap();
  ccMarkManualMap('worldmap');   // v5.6.9: 월드맵 수동 이동도 존중""")

rep("""function travelIslandToHighway() {
  if (state.map !== 'island' || state.fadeActive) return false;
  const have = (save && save.lumen) || 0;""",
"""function travelIslandToHighway() {
  if (state.map !== 'island' || state.fadeActive) return false;
  ccMarkManualMap('boat');
  const have = (save && save.lumen) || 0;""")
rep("""function travelHighwayToIsland() {
  if (state.map !== 'highway' || state.fadeActive) return false;
  const have = (save && save.lumen) || 0;""",
"""function travelHighwayToIsland() {
  if (state.map !== 'highway' || state.fadeActive) return false;
  ccMarkManualMap('boat');
  const have = (save && save.lumen) || 0;""")
rep("""function travelHighwayToCatacomb() {
  if (state.map !== 'highway' || state.fadeActive) return false;
  toast('② 잿빛 지하묘지 입구 — 석조 아치문으로 들어갑니다', 'gold');""",
"""function travelHighwayToCatacomb() {
  if (state.map !== 'highway' || state.fadeActive) return false;
  ccMarkManualMap('portal');
  toast('② 잿빛 지하묘지 입구 — 석조 아치문으로 들어갑니다', 'gold');""")

# applyMap 끝 — 수동 선택 홀드 기록
rep("""  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */
  if (key === 'duel_arena') { try { duelOnMapApplied(); } catch (e) { try { window.__errors.push('duelApply:' + (e && e.message)); } catch (e2) {} } }
}""",
"""  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */
  if (key === 'duel_arena') { try { duelOnMapApplied(); } catch (e) { try { window.__errors.push('duelApply:' + (e && e.message)); } catch (e2) {} } }
  /* v5.6.9: 사용자가 직접 고른 맵(탭·월드맵·나룻배·포탈)이면 «수동 선택» 홀드 — 레벨업·AUTO OFF→ON·지휘 재적용 전까지 지휘 자동 이동이 즉시 되끌지 않는다 */
  if (state.ccManualPending && Date.now() - state.ccManualPending.at < 6000) {
    state.ccAutoHold = { map: key, lv: ccBasisLvNow(), at: Date.now(), reason: state.ccManualPending.reason || 'manual' };
    state.ccManualPending = null;
  }
}""")

# teleportHighwayZone — 텔레포트 주문서·지휘 자동 이동용
rep("""const recentSpawnKinds = [];
function weightedEnemyKind(noElite, zoneOverride) {""",
"""/* v5.6.9: 관문길 구역 텔레포트 — 지휘 자동 이동(ccTravelToHuntTarget)에서 사용 · hw_west 등 5구역 스폰 지점으로 배치 */
function teleportHighwayZone(zoneId) {
  const zd = HIGHWAY_ZONE_BY_ID[zoneId] || HIGHWAY_ZONES[0];
  const go = () => {
    if (karinaUnit) { state.camX = karinaUnit.x; state.camDist = state.zoomDists[state.zoomIdx != null ? state.zoomIdx : 1]; }
    updateCamera(0.25, 0.25); updateCamera(0.25, 0.25);
    const p = highwayZoneWorldPos(zd.id) || highwayZoneWorldPos('hw_west');
    placePartyAt(p.x, p.z);
    toast('📍 관문길 · ' + zd.name + ' 이동', 'teal');
    return true;
  };
  if (state.map !== 'highway') return switchMap('highway', { force: true }).then(ok => ok ? go() : false);
  return Promise.resolve(go());
}

const recentSpawnKinds = [];
function weightedEnemyKind(noElite, zoneOverride) {""")

# A.setAuto — AUTO ON 전환 트리거
rep("""  A.setAuto = on => { save.auto = !!on; if (!save.auto) { state.manualDest = null; state.manualT = 0; } if (CMD) CMD.syncHostAuto(save.auto); saveNow(); updateHud(); };""",
    """  A.setAuto = on => { const was = !!save.auto; save.auto = !!on; if (!save.auto) { state.manualDest = null; state.manualT = 0; } if (CMD) CMD.syncHostAuto(save.auto); saveNow(); updateHud(); if (save.auto && !was) { state.ccAutoHold = null; try { ccAutoTravelTick(true, 'auto_on'); } catch (e) {} } };""")

# ══════ 7. 지휘 코어 — ZONES_3D 에 highway 등록 + 구간 포함 우선 추천 ══════
repc("""  var ZONES_3D = [
    { id: 'island',        mark: '①', name: '태초의 섬', hunt: true, recLv: 1, recMax: 13, stages: [{ key: 'entry', name: '', lv: [1, 13] }] },
    { id: 'catacomb',      mark: '②', name: '잿빛 지하묘지', hunt: true, recLv: 14, recMax: 28, stages: [{ key: 'entry', name: '', lv: [14, 28] }] },""",
"""  var ZONES_3D = [
    { id: 'island',        mark: '①', name: '태초의 섬', hunt: true, recLv: 1, recMax: 13, stages: [{ key: 'entry', name: '', lv: [1, 13] }] },
    /* v5.6.9 (#61255 · #61270): 관문길(highway, Lv.10~15) 정식 등록 — ① 다음 · ② 앞 */
    { id: 'highway',       mark: '',   name: '관문길', hunt: true, recLv: 10, recMax: 15, stages: [{ key: 'entry', name: '', lv: [10, 15] }] },
    { id: 'catacomb',      mark: '②', name: '잿빛 지하묘지', hunt: true, recLv: 14, recMax: 28, stages: [{ key: 'entry', name: '', lv: [14, 28] }] },""")

repc("""    var zones = activeZones(), best = null, first = null;
    for (var i = 0; i < zones.length; i++) {
      var z = zones[i];
      if (!isHuntDef(z)) continue;
      var st = zoneStagesOf(z); if (!st || !st.length) continue;
      if (!first) first = { zone: z.id, sub: 0, recLv: st[0].lv[0], recMax: st[0].lv[1], label: zoneLabel(z, st[0]) };
      for (var si = 0; si <= stageMax && si < st.length; si++) {
        if (basis >= st[si].lv[0] - margin) best = { zone: z.id, sub: si, recLv: st[si].lv[0], recMax: st[si].lv[1], label: zoneLabel(z, st[si]) };
      }
    }
    if (!best) best = first || { zone: null, sub: 0, recLv: 1, recMax: 7, label: '' };
    return best;""",
"""    var zones = activeZones(), best = null, first = null, contain = null;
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
    return best;""")

io.open(P, 'w', encoding='utf-8').write(s)
io.open(C, 'w', encoding='utf-8').write(c)
print('PATCH 569 OK · replacements', n)
