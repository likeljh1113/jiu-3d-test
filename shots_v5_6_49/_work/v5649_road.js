/* ═════════════ v5.6.49 P0 #88977 · #88980 — 「최대한 길로 다니게끔 설계해줘 / 벽에 껴서 못가」 (3040 백은의 성채) ═════════════ */
/* ① A* 도로 우선 가중치 강화: 도로 정중앙(road=1) 0.15× (기존 0.45×) · 일반 바닥 1.0× · 벽(walk=0) 인접 1~2셀 ×2.0 페널티 · 벽 4셀+ 길 가운데 0.8× */
/* ② 벽 끼임 즉시 탈출 가드: walk=0 셀(또는 collidesAt) 즉시 스냅 + 이동 중 1.5초 전진 실패(Δ<0.15wu) 시 가장 가까운 도로 정중앙(walk=1 & road=1) 안전 셀로 스냅/리콜 */
const V5649_ROAD = { roadMul: 0.15, floorMul: 1.0, wallAdjMul: 2.0, centerMul: 0.80, heurMul: 0.15, segAvgMax: 0.60, stuckSec: 1.5, stuckDist: 0.15, ver: 'v5.6.49' };

/* 가장 가까운 «도로 정중앙» 안전 셀 (walk=1 & road=1) — 도로 비용 그리드가 없는 맵은 벽에서 가장 먼 열린 셀(cl>=3)로 폴백 */
function v5649NearestRoadCell(x, z, maxRing) {
  try {
    if (!NAV_READY || !ISLAND_MASK_ROWS) return null;
    const c = navCellOf(x, z); if (!c) return null;
    const nw = NAV_W, nh = NAV_H, mr = maxRing || 72;
    const hasRoad = !!NAV_COST;
    for (let rr = 1; rr <= mr; rr++) {
      let best = null, bd = 1e9, bestFb = null, bestFbCl = -1, bestFbD = 1e9;
      for (let dy = -rr; dy <= rr; dy++) for (let dx = -rr; dx <= rr; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== rr) continue;
        const ni = c.i + dx, nj = c.j + dy; if (ni < 0 || ni >= nw || nj < 0 || nj >= nh) continue;
        const k = nj * nw + ni;
        if (!NAV_OPEN[k] || (NAV_HARD && NAV_HARD[k])) continue;
        const cl = NAV_CLR ? NAV_CLR[k] : 9;
        const d = dx * dx + dy * dy;
        if (hasRoad) {
          if (NAV_COST[k] === 1 && cl >= 1) { if (d < bd) { bd = d; best = k; } }
        } else if (cl >= 3) {
          if (cl > bestFbCl || (cl === bestFbCl && d < bestFbD)) { bestFbCl = cl; bestFbD = d; bestFb = k; }
        }
      }
      if (best != null) { const w = navWorldOf(best % nw, (best - (best % nw)) / nw); return { x: clamp(w.x, state.island.xMin, state.island.xMax), z: clamp(w.z, WORLD_Z_MIN, WORLD_Z_MAX), mode: 'road1', cl: NAV_CLR ? NAV_CLR[best] : null }; }
      if (!hasRoad && bestFb != null) { const w = navWorldOf(bestFb % nw, (bestFb - (bestFb % nw)) / nw); return { x: clamp(w.x, state.island.xMin, state.island.xMax), z: clamp(w.z, WORLD_Z_MIN, WORLD_Z_MAX), mode: 'open-cl' + bestFbCl, cl: bestFbCl }; }
    }
    const n = navNearestOpen(c.i, c.j, 18);
    if (n) { const w = navWorldOf(n.i, n.j); return { x: clamp(w.x, state.island.xMin, state.island.xMax), z: clamp(w.z, WORLD_Z_MIN, WORLD_Z_MAX), mode: 'open', cl: null }; }
  } catch (e) {}
  return null;
}

function v5649RoadSnapUnit(u, tx, tz, reason, st) {
  try {
    if (!u) return;
    const ox = u.x, oz = u.z;
    u.x = clamp(tx, state.island.xMin, state.island.xMax); u.z = clamp(tz, WORLD_Z_MIN, WORLD_Z_MAX);
    if (u.target && !u.isEnemy) u.target = null;
    u.moving = false; u.curSpd = 0; u.walkSpeed = 0; u.runAmt = 0;
    try { if (u.slash) u.slash.visible = false; } catch (e0) {}
    const ns = u._nav; if (ns) { ns.path = null; ns.t = 0; ns.force = true; ns.idx = 1; ns.winT = 0; ns.winD = 0; ns.wx = u.x; ns.wz = u.z; ns.stuck = 0; ns.gx = null; ns.spinT = 0; ns.spinAcc = 0; ns.spinMove = 0; }
    try { u._v5644Mov = null; } catch (e1) {}
    if (st) { st.x = u.x; st.z = u.z; st.t = 0; st.movingT = 0; }
    try { spawnRing(u.x, u.z, 0xffe08a, 0.10, 0.7, 0.30, 0.035, 0.85); } catch (e2) {}
    try { if (u.isLeader) { state.camX = u.x; state.camZ = u.z; if (typeof snapCamToLeader === 'function') snapCamToLeader(); } } catch (e3) {}
    navStats.escape = (navStats.escape || 0) + 1;
    const rec = state.v5649RoadEscapes = state.v5649RoadEscapes || { n: 0, byReason: {}, last: null };
    rec.n++; rec.byReason[reason] = (rec.byReason[reason] || 0) + 1;
    rec.last = { at: Date.now(), who: (u.comp && u.comp.name) || (u.isLeader ? 'leader' : u.kind), isLeader: !!u.isLeader, map: state.map, reason: reason, from: [+ox.toFixed(2), +oz.toFixed(2)], to: [+u.x.toFixed(2), +u.z.toFixed(2)] };
    v5649Log('road_escape:' + reason, u);
  } catch (e) {}
}

/* 매 프레임(전투 뷰) 가드 — ① 벽 안 즉시 스냅 ② 이동 중 1.5초 전진 실패(Δ<0.15wu) 시 도로 정중앙 안전 셀로 스냅 */
function v5649RoadGuardTick(dt) {
  try {
    if (!navMapOn() || !ISLAND_MASK_ROWS || !state.playing || state.view !== 'battle') return;
    if (state.fadeActive || (typeof mapSwitching !== 'undefined' && mapSwitching) || state.map === 'duel_arena') return;
    if (maskMapKey !== state.map) return;
    const list = [];
    for (let i = 0; i < partyUnits.length; i++) { const u = partyUnits[i]; if (u && u.alive && u.comp) list.push(u); }
    for (const u of (state.summonUnits || [])) if (u && u.alive) list.push(u);
    const R = UNIT_COL_R;
    for (let i = 0; i < list.length; i++) {
      const u = list[i];
      if (u.ghostPass) continue;   // 영혼 소환수는 사물 통과(ghost) 설계 — 가드 제외
      if (u.sealed) continue;
      const st = u._v549RG || (u._v549RG = { x: u.x, z: u.z, t: 0 });
      /* ① walk=0 셀 · 소품 내부 끼임 → 즉시 도로 정중앙 안전 셀 스냅 */
      if (islandMaskBlocked(u.x, u.z, R) || collidesAt(u.x, u.z, R)) {
        const safe = v5649NearestRoadCell(u.x, u.z, 72) || navNearestOpenWorld(u.x, u.z);
        v5649RoadSnapUnit(u, safe.x, safe.z, 'inside_wall', st);
        continue;
      }
      /* ② 이동 명령(u.moving) 중 1.5초 이상 전진 실패(Δ<0.15wu) → 도로 정중앙 안전 셀로 스냅/리콜 */
      if (u.moving) {
        st.t += dt;
        if (st.t >= V5649_ROAD.stuckSec) {
          const disp = Math.hypot(u.x - st.x, u.z - st.z);
          if (disp < V5649_ROAD.stuckDist) {
            const safe = v5649NearestRoadCell(u.x, u.z, 72) || navNearestOpenWorld(u.x, u.z);
            if (safe) v5649RoadSnapUnit(u, safe.x, safe.z, 'stuck_1.5s', st);
            continue;
          }
          st.t = 0; st.x = u.x; st.z = u.z;
        }
      } else { st.t = 0; st.x = u.x; st.z = u.z; }
    }
  } catch (eRG) {}
}

/* ── 검증 API — window.__JIU3D__.v5649 경로/가드 실측 ── */
function v5649RoadAudit() {
  try {
    const out = { map: state.map, navReady: !!NAV_READY, hasRoadGrid: !!NAV_COST, costVals: NAV_COST_VAL.slice(), params: Object.assign({}, V5649_ROAD), navStats: { escape: navStats.escape, stuck: navStats.stuck, astar: navStats.astar, snaps: navStats.snaps } };
    if (NAV_COST) {
      const cnt = [0, 0, 0, 0, 0, 0];
      for (let k = 0; k < NAV_COST.length; k++) cnt[NAV_COST[k]]++;
      out.costCounts = { blocked: cnt[0], road: cnt[1], floor: cnt[2], roadDanger: cnt[3], floorDanger: cnt[4], boss: cnt[5] };
    }
    if (NAV_CLR) {
      const c = { le2: 0, eq3: 0, ge4: 0 };
      for (let k = 0; k < NAV_CLR.length; k++) { if (!NAV_OPEN[k]) continue; if (NAV_CLR[k] <= 2) c.le2++; else if (NAV_CLR[k] === 3) c.eq3++; else c.ge4++; }
      out.openByClearance = c;
    }
    return out;
  } catch (e) { return { error: String(e && e.message || e) }; }
}
function v5649PathProbe(x0, z0, x1, z1) {
  try {
    const t0 = performance.now();
    const p = navFindPath(Number(x0), Number(z0), Number(x1), Number(z1), UNIT_COL_R);
    if (!p) return { ok: false, len: 0 };
    let roadN = 0, floorN = 0, otherN = 0, sumCost = 0, sumClr = 0, n = 0, offRoadLen = 0, totLen = 0;
    for (let i = 0; i < p.length - 1; i++) {
      const ax = p[i].x, az = p[i].z, bx = p[i + 1].x, bz = p[i + 1].z, d = Math.hypot(bx - ax, bz - az);
      const steps = Math.max(1, Math.ceil(d / 0.45));
      for (let k = 0; k <= steps; k++) {
        const t = k / steps, c = navCellOf(ax + (bx - ax) * t, az + (bz - az) * t); if (!c) continue;
        const idx = c.j * NAV_W + c.i, v = NAV_COST ? NAV_COST[idx] : -1;
        n++; sumCost += navCellCost(idx); sumClr += (NAV_CLR ? NAV_CLR[idx] : 0);
        if (v === 1) roadN++; else if (v === 2 || v === -1) floorN++; else otherN++;
        totLen += d / steps; if (v !== 1 && NAV_COST) offRoadLen += d / steps;
      }
    }
    return { ok: true, waypoints: p.length, samples: n, roadPct: n ? +(roadN / n * 100).toFixed(1) : 0, floorPct: n ? +(floorN / n * 100).toFixed(1) : 0, otherPct: n ? +(otherN / n * 100).toFixed(1) : 0, avgCost: n ? +(sumCost / n).toFixed(3) : null, avgClr: n ? +(sumClr / n).toFixed(2) : null, pathLenWu: +totLen.toFixed(2), offRoadWu: +offRoadWuSafe(offRoadLen), ms: +(performance.now() - t0).toFixed(2), pts: p.map(function (q) { return [+q.x.toFixed(2), +q.z.toFixed(2)]; }) };
  } catch (e) { return { error: String(e && e.message || e) }; }
}
function offRoadWuSafe(v) { return +Number(v || 0).toFixed(2); }
function v5649RoadGuardDemo(which) {
  try {
    const u = karinaUnit; if (!u) return { error: 'no_leader' };
    if (which === 'find_wall') {
      const c = navCellOf(u.x, u.z); if (!c) return { error: 'no_cell' };
      for (let rr = 1; rr <= 24; rr++) for (let dy = -rr; dy <= rr; dy++) for (let dx = -rr; dx <= rr; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== rr) continue;
        const ni = c.i + dx, nj = c.j + dy; if (ni < 0 || ni >= NAV_W || nj < 0 || nj >= NAV_H) continue;
        const k = nj * NAV_W + ni; if (NAV_OPEN[k] || (NAV_HARD && NAV_HARD[k])) continue;
        const w = navWorldOf(ni, nj); return { x: +w.x.toFixed(2), z: +w.z.toFixed(2), i: ni, j: nj, open: false };
      }
      return { error: 'no_wall_cell' };
    }
    if (which === 'sim_wall') {
      const wc = v5649RoadGuardDemo('find_wall'); if (wc.error) return wc;
      const prev = { x: u.x, z: u.z };
      u.x = wc.x; u.z = wc.z; u._v549RG = null;
      v5649RoadGuardTick(0.016);
      const c2 = navCellOf(u.x, u.z), k = c2 ? (c2.j * NAV_W + c2.i) : -1;
      const res = { from: prev, forcedTo: wc, after: [+u.x.toFixed(2), +u.z.toFixed(2)], cellAfter: k >= 0 ? { open: !!NAV_OPEN[k], cost: NAV_COST ? NAV_COST[k] : null, cl: NAV_CLR ? NAV_CLR[k] : null } : null, last: state.v5649RoadEscapes && state.v5649RoadEscapes.last };
      return res;
    }
    if (which === 'sim_stuck') {
      u._v549RG = { x: u.x, z: u.z, t: 1.49 };
      const keepMoving = u.moving; u.moving = true;
      v5649RoadGuardTick(0.02);
      u.moving = keepMoving;
      return { after: [+u.x.toFixed(2), +u.z.toFixed(2)], last: state.v5649RoadEscapes && state.v5649RoadEscapes.last };
    }
    return { error: 'bad_which' };
  } catch (e) { return { error: String(e && e.message || e) }; }
}

try { if (window.__JIU_V5649__) { window.__JIU_V5649__.roadAudit = v5649RoadAudit; window.__JIU_V5649__.pathProbe = v5649PathProbe; window.__JIU_V5649__.roadGuardDemo = v5649RoadGuardDemo; window.__JIU_V5649__.roadParams = V5649_ROAD; } } catch (eRA) {}
