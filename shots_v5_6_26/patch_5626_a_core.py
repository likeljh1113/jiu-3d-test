#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.25 → v5.6.26 패치 A — 버전 · [P0 #1] 결투 패배 복귀 · [P0 #2] 6맵 A* 게이트·비등방 거리장 (0 크레딧)"""
import io, json

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[A:{label}] expected {n}, got {c} :: {old[:110]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ── 1. 버전 문자열 v5.6.25 → v5.6.26 (UI 4곳) ─────────────────────────
rep('<title>《JIU ONLINE》 3D · v5.6.25 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.26 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.25</span>', '<span class="hud-badge">3D · v5.6.26</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.25</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.26</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.25 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.25 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.26 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.26 · ' + label);", 1, 'doctitle')

# ── 2. leaderCompOf 헬퍼 (P0 #1) — compById 정의 바로 뒤 ───────────────
rep("function compById(id) { return save.owned.find(c => c.id === id) || null; }",
    "function compById(id) { return save.owned.find(c => c.id === id) || null; }\n"
    "/* v5.6.26 [P0 #1] (#69988 · 2765): 실제 리더 컴패니언 — 리더 슬롯 id 는 'karina' 고정이지만 key 는 seiren / sword_saint_v4 등으로 바뀐다 */\n"
    "function leaderCompOf() { if (!save || !Array.isArray(save.owned)) return null; return save.owned.find(c => c && c.id === 'karina') || save.owned[0] || null; }",
    1, 'leaderCompOf')

# ── 3. [P0 #1] exitDuel — 실제 리더 기준 원복 + 복귀 콜백 HUD/미니 상태창 강제 복원 ──
OLD_EXIT = """  D.units = []; D.result = null;
  /* 리더 유닛 상태 원복 + 메인 채널 파티 재구성 (쟁탈 결투가 save.party 를 바꿨을 수 있음) */
  const kar = compById('karina');
  if (karinaUnit && kar) {
    karinaUnit.alive = true; karinaUnit.hp = kar.hpMax; karinaUnit.mp = kar.mpMax;
    karinaUnit.target = null; karinaUnit.attackT = -1; karinaUnit.moving = false; karinaUnit.walkSpeed = 0; karinaUnit.curSpd = 0;
    karinaUnit.occlK = 0; karinaUnit.shadeK = 0; karinaUnit.flashT = 0; karinaUnit.punchT = 0; karinaUnit.isLeader = true; karinaUnit.duelist = false;
  }
  partyUnits = [karinaUnit];
  try { rebuildParty(); } catch (e) {}
  const opts = { force: true };
  if ((retMap === 'island' || retMap === 'catacomb' || retMap === 'highway' || retMap === 'silver_citadel') && rx != null && rz != null) { opts.restoreX = rx; opts.restoreZ = rz; }
  return switchMap(retMap, opts).then((ok) => {
    try { saveNow(); } catch (e) {}
    state.lastDuelExit = { at: Date.now(), map: retMap, x: rx, z: rz, pos: karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2) } : null, mapNow: state.map, zone: state.zoneDef ? state.zoneDef.id : null };
    toast('결투장 1호 종료 — 원래 사냥 자리로 복귀', 'teal');
    return { ok: !!ok, map: retMap, x: rx, z: rz, pos: state.lastDuelExit.pos };
  });
}"""

NEW_EXIT = """  D.units = []; D.result = null;
  /* v5.6.26 [P0 #1] (#69988 · 2765): compById('karina') 하드코딩 제거 — 실제 리더 컴패니언(leaderCompOf · key = seiren / sword_saint_v4 / karina) 기준으로 원복.
     결투 중 리더 유닛(karinaUnit)에 남은 duelist · attackT · pose · cast 플래그를 전부 초기화해야 세이렌이 필드에서 굳지 않는다. */
  const leaderComp = leaderCompOf() || compById('karina');
  const leaderU = karinaUnit;
  if (leaderU && leaderComp) {
    leaderU.comp = leaderComp;
    leaderU.alive = true; leaderU.dead = false; leaderU.dying = false;
    leaderU.hp = leaderComp.hpMax; leaderU.mp = leaderComp.mpMax;
    leaderU.target = null; leaderU.attackT = -1; leaderU.attackDur = 0.72; leaderU.hitDone = true;
    leaderU.castSkill = false; leaderU.castSkillId = null; leaderU.castHeroSkill = null; leaderU.skillLabelPending = false; leaderU.knightCast = null;
    leaderU.moving = false; leaderU.walkSpeed = 0; leaderU.curSpd = 0; leaderU.runAmt = 0;
    leaderU.duelist = false; leaderU.isLeader = true; leaderU.duelCds = {}; leaderU.duelSkill = null; leaderU.duelSkillCount = 0; leaderU._duelCd = 0; leaderU._duelSkillT = 0;
    leaderU.occlK = 0; leaderU.shadeK = 0; leaderU.flashT = 0; leaderU.punchT = 0; leaderU.kbT = 0; leaderU.kbvx = 0; leaderU.kbvz = 0;
    leaderU.invulnT = 0; leaderU.shieldT = 0; leaderU.downT = 0; leaderU.dieT = 0; leaderU.sealed = false; leaderU.outOfCombatT = 9;
    leaderU.comboStep = 0; leaderU.comboT = 0; leaderU.atkT = 0.4; leaderU.skillCd = 1.2; leaderU._bubble = null;
    leaderU.root.visible = true;
    try { if (leaderU.inner) { leaderU.inner.position.set(0, 0, 0); leaderU.inner.rotation.set(0, 0, 0); leaderU.inner.scale.setScalar(1); } } catch (e) {}
    try { if (leaderU.slash) { leaderU.slash.visible = false; leaderU.slash.material.opacity = 0; } } catch (e) {}
    try { poseKarina(leaderU.rig.info, 0, false, leaderU.phase || 0, 0, 0, 0, leaderU.kind, 1, 0, 0, 0, -1); } catch (e) {}
  }
  partyUnits = leaderU ? [leaderU] : [];
  try { rebuildParty(); } catch (e) {}
  const opts = { force: true };
  const _contRet = (typeof isContMap === 'function' && isContMap(retMap));   // v5.6.26: 끝없는 대교 · 벚꽃길 · 안개숲 복귀 좌표도 복원
  if ((retMap === 'island' || retMap === 'catacomb' || retMap === 'highway' || retMap === 'silver_citadel' || _contRet) && rx != null && rz != null) { opts.restoreX = rx; opts.restoreZ = rz; }
  return switchMap(retMap, opts).then((ok) => {
    /* v5.6.26 [P0 #1]: 복귀 콜백 — rebuildParty + updateHud + 미니 상태창 hidden/display 강제 복원 */
    try { rebuildParty(); } catch (e) {}
    try { updateHud(); } catch (e) {}
    try { updateMiniStatus(); } catch (e) {}
    try {
      const msRoot = document.getElementById('miniStatus');
      if (msRoot) { msRoot.hidden = false; if (msRoot.style.display === 'none') msRoot.style.display = ''; }
      const mcRoot = document.getElementById('miniStatusComp');
      if (mcRoot) { mcRoot._top = null; if (partyUnits.length <= 1) mcRoot.hidden = true; }
      if (typeof layoutMiniCards === 'function') layoutMiniCards();
    } catch (e) {}
    try { saveNow(); } catch (e) {}
    state.lastDuelExit = { at: Date.now(), map: retMap, x: rx, z: rz, pos: leaderU ? { x: +leaderU.x.toFixed(2), z: +leaderU.z.toFixed(2) } : null, mapNow: state.map, zone: state.zoneDef ? state.zoneDef.id : null,
      leaderKey: leaderComp ? leaderComp.key : null, miniShown: (() => { try { const m = document.getElementById('miniStatus'); return !!(m && !m.hidden && getComputedStyle(m).display !== 'none'); } catch (e) { return null; } })(),
      unit: leaderU ? { alive: !!leaderU.alive, duelist: !!leaderU.duelist, isLeader: !!leaderU.isLeader, attackT: leaderU.attackT, moving: !!leaderU.moving, walkSpeed: leaderU.walkSpeed, curSpd: leaderU.curSpd } : null };
    toast('결투장 1호 종료 — 원래 사냥 자리로 복귀', 'teal');
    return { ok: !!ok, map: retMap, x: rx, z: rz, pos: state.lastDuelExit.pos };
  });
}"""
rep(OLD_EXIT, NEW_EXIT, 1, 'exitDuel-rewrite')

# ── 4. [P0 #2] A* · 스턱탈출 · 열린셀 스냅 · 추종 보정 6게이트 → isContMap 포함 ──
rep("function isContMap(m) { return CONT_KEYS.indexOf(m) >= 0; }",
    "function isContMap(m) { return CONT_KEYS.indexOf(m) >= 0; }\n"
    "/* v5.6.26 [P0 #2] (#69723 · #69732): A*·스턱탈출·열린셀 스냅·추종 보정 적용 맵 — 기존 4맵 + 대륙 6맵(대교·벚꽃길·안개숲) 포함 */\n"
    "function navMapOn() { return state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel' || isContMap(state.map); }",
    1, 'navMapOn')

rep("(state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway' && state.map !== 'silver_citadel')", "!navMapOn()", 5, 'nav-gates-5')
rep("const useNav = (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel') && NAV_READY;",
    "const useNav = navMapOn() && NAV_READY;", 1, 'nav-gate-useNav')
rep("  if ((state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel') && ISLAND_MASK_ROWS) {",
    "  if (navMapOn() && ISLAND_MASK_ROWS) {", 1, 'nav-gate-follow')
rep("    if ((state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') && ISLAND_MASK_ROWS && islandMaskBlocked(nx, nz, 0.16)) continue;",
    "    if (navMapOn() && ISLAND_MASK_ROWS && islandMaskBlocked(nx, nz, 0.16)) continue;", 1, 'nav-gate-wander')

# ── 5. [P0 #2] buildNavGrid — 비등방(가로/세로 분리) 거리장 ─────────────
OLD_GRID = """  NAV_DS = NAV_DS_BY_MAP[maskMapKey] || 8;
  NAV_CLEAR = NAV_CLEAR_BY_MAP[maskMapKey] || 7;
  /* v5.3: 2464×1386 마스크 → DS2 반해상도(1232×693 ≈ 0.85M) 거리장으로 BFS (모바일 부담 최소화) */
  const W2 = Math.ceil(MASK_W / 2), H2 = Math.ceil(MASK_H / 2), N2 = W2 * H2;
  const dist = new Uint16Array(N2); dist.fill(65535);
  const q = new Int32Array(N2); let qh = 0, qt = 0;
  for (let y2 = 0; y2 < H2; y2++) { const row = ISLAND_MASK_ROWS[Math.min(MASK_H - 1, y2 * 2)]; for (let x2 = 0; x2 < W2; x2++) if (row.charCodeAt(Math.min(MASK_W - 1, x2 * 2)) === 48) { const i = y2 * W2 + x2; dist[i] = 0; q[qt++] = i; } }
  while (qh < qt) {
    const i = q[qh++], d = dist[i] + 1, x = i % W2, y = (i - x) / W2;
    for (let dy = -1; dy <= 1; dy++) { const ny = y + dy; if (ny < 0 || ny >= H2) continue;
      for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; const nx = x + dx; if (nx < 0 || nx >= W2) continue;
        const j = ny * W2 + nx; if (dist[j] > d) { dist[j] = d; q[qt++] = j; } } }
  }
  const nw = Math.ceil(MASK_W / NAV_DS), nh = Math.ceil(MASK_H / NAV_DS);
  const open = new Uint8Array(nw * nh);
  const shadeV = new Uint8Array(nw * nh);
  for (let j = 0; j < nh; j++) for (let i = 0; i < nw; i++) {
    const cx = i * NAV_DS + 4, cy = j * NAV_DS + 4;
    if (cx >= MASK_W || cy >= MASK_H) continue;
    if (ISLAND_SHADE_ROWS) shadeV[j * nw + i] = Math.min(255, _rowVal(ISLAND_SHADE_ROWS, Math.min(MASK_W - 1, cx), Math.min(MASK_H - 1, cy)) * 28);   // 0..252 (0..9 → 0..255)
    const c2x = Math.min(W2 - 1, cx >> 1), c2y = Math.min(H2 - 1, cy >> 1);
    if (dist[c2y * W2 + c2x] < NAV_CLEAR) continue;
    let ok = true;
    for (let oy = 0; oy <= NAV_DS && ok; oy += NAV_DS) {
      const yy = Math.min(H2 - 1, (j * NAV_DS + oy) >> 1);
      for (let ox = 0; ox <= NAV_DS; ox += NAV_DS) {
        const xx = Math.min(W2 - 1, (i * NAV_DS + ox) >> 1);
        if (dist[yy * W2 + xx] < NAV_CLEAR - 1) { ok = false; break; }
      }
    }
    if (ok && ISLAND_MASK_ROWS[Math.min(MASK_H - 1, cy)].charCodeAt(Math.min(MASK_W - 1, cx)) !== 48) open[j * nw + i] = 1;
  }"""

NEW_GRID = """  NAV_DS = NAV_DS_BY_MAP[maskMapKey] || 8;
  NAV_CLEAR = NAV_CLEAR_BY_MAP[maskMapKey] || 7;
  /* v5.6.26 [P0 #2] (#69723 · #69732): 비등방 거리장 — 가로(x) half-res 클리어런스 · 세로(z) half-res 클리어런스 분리.
     기존 등방 8방향 체스보드 거리장은 ① 태초의 섬의 세로로 좁은 길·돌다리 북단에서 A* 격자를 4덩어리로 갈랐다(세로 반경 1.76 master px 에 4.5배 과요구).
     → 가로 ≥ NAV_CLEAR_H(4 half-res, 벚꽃 6 · 안개숲 8) / 세로 ≥ NAV_CLEAR_V(1 half-res, 벚꽃·안개숲 2) */
  const NAV_CLEAR_H = NAV_CLEAR_H_BY_MAP[maskMapKey] || 4;
  const NAV_CLEAR_V = NAV_CLEAR_V_BY_MAP[maskMapKey] || 1;
  NAV_CLEAR = NAV_CLEAR_H;
  const W2 = Math.ceil(MASK_W / 2), H2 = Math.ceil(MASK_H / 2), N2 = W2 * H2;
  const distX = new Uint16Array(N2), distY = new Uint16Array(N2);
  const dist = new Uint16Array(N2); dist.fill(65535);
  const q = new Int32Array(N2); let qh = 0, qt = 0;
  for (let y2 = 0; y2 < H2; y2++) { const row = ISLAND_MASK_ROWS[Math.min(MASK_H - 1, y2 * 2)]; for (let x2 = 0; x2 < W2; x2++) if (row.charCodeAt(Math.min(MASK_W - 1, x2 * 2)) === 48) { const i = y2 * W2 + x2; dist[i] = 0; q[qt++] = i; } }
  while (qh < qt) {
    const i = q[qh++], d = dist[i] + 1, x = i % W2, y = (i - x) / W2;
    for (let dy = -1; dy <= 1; dy++) { const ny = y + dy; if (ny < 0 || ny >= H2) continue;
      for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; const nx = x + dx; if (nx < 0 || nx >= W2) continue;
        const j = ny * W2 + nx; if (dist[j] > d) { dist[j] = d; q[qt++] = j; } } }
  }
  /* 가로 1D 클리어런스(같은 행의 막힌 셀까지 half-res 거리) */
  for (let y2 = 0; y2 < H2; y2++) {
    let last = -1; const base = y2 * W2;
    for (let x2 = 0; x2 < W2; x2++) { if (dist[base + x2] === 0) { distX[base + x2] = 0; last = x2; } else distX[base + x2] = (last >= 0) ? (x2 - last) : 65535; }
    last = -1;
    for (let x2 = W2 - 1; x2 >= 0; x2--) { if (dist[base + x2] === 0) { last = x2; } else { const d2 = (last >= 0) ? (last - x2) : 65535; if (d2 < distX[base + x2]) distX[base + x2] = d2; } }
  }
  /* 세로 1D 클리어런스(같은 열의 막힌 셀까지 half-res 거리) */
  for (let x2 = 0; x2 < W2; x2++) {
    let last = -1;
    for (let y2 = 0; y2 < H2; y2++) { const i = y2 * W2 + x2; if (dist[i] === 0) { distY[i] = 0; last = y2; } else distY[i] = (last >= 0) ? (y2 - last) : 65535; }
    last = -1;
    for (let y2 = H2 - 1; y2 >= 0; y2--) { const i = y2 * W2 + x2; if (dist[i] === 0) { last = y2; } else { const d2 = (last >= 0) ? (last - y2) : 65535; if (d2 < distY[i]) distY[i] = d2; } }
  }
  const nw = Math.ceil(MASK_W / NAV_DS), nh = Math.ceil(MASK_H / NAV_DS);
  const open = new Uint8Array(nw * nh);
  const shadeV = new Uint8Array(nw * nh);
  const _hClr = (px, py) => { const xx = Math.min(W2 - 1, Math.max(0, px >> 1)), yy = Math.min(H2 - 1, Math.max(0, py >> 1)); return distX[yy * W2 + xx]; };
  const _vClr = (px, py) => { const xx = Math.min(W2 - 1, Math.max(0, px >> 1)), yy = Math.min(H2 - 1, Math.max(0, py >> 1)); return distY[yy * W2 + xx]; };
  for (let j = 0; j < nh; j++) for (let i = 0; i < nw; i++) {
    const cx = i * NAV_DS + 4, cy = j * NAV_DS + 4;
    if (cx >= MASK_W || cy >= MASK_H) continue;
    if (ISLAND_SHADE_ROWS) shadeV[j * nw + i] = Math.min(255, _rowVal(ISLAND_SHADE_ROWS, Math.min(MASK_W - 1, cx), Math.min(MASK_H - 1, cy)) * 28);   // 0..252 (0..9 → 0..255)
    if (_hClr(cx, cy) < NAV_CLEAR_H || _vClr(cx, cy) < NAV_CLEAR_V) continue;
    let ok = true;
    for (let oy = 0; oy <= NAV_DS && ok; oy += NAV_DS) {
      const py = j * NAV_DS + oy;
      for (let ox = 0; ox <= NAV_DS; ox += NAV_DS) {
        const px = i * NAV_DS + ox;
        if (_hClr(px, py) < NAV_CLEAR_H - 1 || _vClr(px, py) < NAV_CLEAR_V - 1) { ok = false; break; }
      }
    }
    if (ok && ISLAND_MASK_ROWS[Math.min(MASK_H - 1, cy)].charCodeAt(Math.min(MASK_W - 1, cx)) !== 48) open[j * nw + i] = 1;
  }
  state._navClear = { map: maskMapKey, h: NAV_CLEAR_H, v: NAV_CLEAR_V, open: open.reduce((a, b) => a + b, 0) };"""
rep(OLD_GRID, NEW_GRID, 1, 'buildNavGrid-aniso')

# NAV_CLEAR_H/V_BY_MAP 상수 — NAV_CLEAR_BY_MAP 바로 뒤
rep("const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 10, fairy_forest: 10 };",
    "const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 10, fairy_forest: 10 };\n"
    "/* v5.6.26 [P0 #2]: 비등방 클리어런스 — 가로 half-res rx/2 (island·bridge·highway·silver 4 · cherry 6 · fairy 8) / 세로 ry/2 (1 · cherry·fairy 2) · catacomb·duel_arena 는 기존 등방 유지 */\n"
    "const NAV_CLEAR_H_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 6, fairy_forest: 8 };\n"
    "const NAV_CLEAR_V_BY_MAP = { island: 1, catacomb: 10, duel_arena: 6, highway: 1, silver_citadel: 1, bridge: 1, cherry_path: 2, fairy_forest: 2 };",
    1, 'nav-clear-hv-maps')

# ── 6. v5625? — v5626 검증 API (이어서 B/C 패치에서 채움) ──────────────
io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)
