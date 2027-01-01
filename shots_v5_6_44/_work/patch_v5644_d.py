#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 패치 D — 2단계 도로 우선 길찾기(Snap-to-Road First #85667) + 토스트·파티 합류 배너 겹침 제거(2949)."""
import io, os, json

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:140]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# ── 1) 토스트(#banner) ↔ 파티 합류 배너(#appealBar) 겹침 제거 ────────────────
rep('banner.css', "body #banner.show{transform:translate(-50%,0)}", """body #banner.show{transform:translate(-50%,0)}
/* v5.6.44 2949: 파티 합류 배너(#appealBar)가 떠 있으면 스킬 토스트(#banner)를 그 위로 올려 겹침 0 */
body.v5644-appeal-open #banner{bottom:calc(env(safe-area-inset-bottom,0px) + 168px)!important}
@media (max-width:699px){body.v5644-appeal-open #banner{bottom:calc(env(safe-area-inset-bottom,0px) + 128px)!important}}
@media (max-height:480px){body.v5644-appeal-open #banner{bottom:calc(env(safe-area-inset-bottom,0px) + 104px)!important}}""")

rep('appeal.hide', "function hideAppeal() { if (appealEl) appealEl.hidden = true; state.appeal = null; clearTimeout(_appealTimer); }",
    "function hideAppeal() { if (appealEl) appealEl.hidden = true; try { document.body.classList.remove('v5644-appeal-open'); } catch (e) {} state.appeal = null; clearTimeout(_appealTimer); }")
rep('appeal.show', "  appealEl.hidden = false;\n  clearTimeout(_appealTimer);",
    "  appealEl.hidden = false;\n  try { document.body.classList.add('v5644-appeal-open'); } catch (e) {}   /* v5.6.44 2949: 토스트 겹침 방지 */\n  clearTimeout(_appealTimer);")

# ── 2) 2단계 도로 우선 길찾기 (Snap-to-Road First #85667) ────────────────────
rep('roadsnap.helper', """/* A* (8방향 옥타일 · 모서리 대각 금지 · 스탬프 재사용) → 단순화된 웨이포인트 [start, ...simplified..., goal] */
function navFindPath(x0, z0, x1, z1, r) {""", """/* v5.6.44 #85667: 구간 평균 도로 비용 (도로 0.45 / 풀밭 1.0 / 위험 3.0) — 스트링 풀링이 도로를 벗어나는 단축을 거부 */
function navSegAvgCost(ax, az, bx, bz) {
  if (!NAV_COST) return 0;
  const dx = bx - ax, dz = bz - az, d = Math.hypot(dx, dz);
  const n = Math.max(1, Math.ceil(d / 0.45));
  let sum = 0, cnt = 0;
  for (let k = 0; k <= n; k++) { const t = k / n; const cc = navCellOf(ax + dx * t, az + dz * t); if (!cc) continue; const v = NAV_COST[cc.j * NAV_W + cc.i]; sum += (NAV_COST_VAL[v] || 1.0); cnt++; }
  return cnt ? sum / cnt : 0;
}
/* A* (8방향 옥타일 · 모서리 대각 금지 · 스탬프 재사용) → 단순화된 웨이포인트 [start, ...simplified..., goal] */
function navFindPath(x0, z0, x1, z1, r) {""")

rep('roadsnap.astar', """  const start = s.j * NAV_W + s.i, goal = g.j * NAV_W + g.i;
  if (start === goal) return [{ x: x0, z: z0 }, { x: x1, z: z1 }];
  const nw = NAV_W, nh = NAV_H, open = NAV_OPEN;""", """  const start = s.j * NAV_W + s.i, goal = g.j * NAV_W + g.i;
  if (start === goal) return [{ x: x0, z: z0 }, { x: x1, z: z1 }];
  const nw = NAV_W, nh = NAV_H, open = NAV_OPEN;
  /* v5.6.44 #85667: 2단계 도로 우선 (Snap-to-Road First)
     ① 현위치가 도로(0.45×) 밖이면 → 보행 가능한 «가장 가까운 도로 셀»로 먼저 스냅(시야 열린 것만)
     ② 도로 위에서 도로 0.45× + 클리어런스 비용 A* → 목적지 최근접 도로 → 마지막 구간만 목적지(캠프/NPC) 진입 */
  let roadSnap = null;
  if (NAV_COST) {
    const _isRoad = (idx) => !!(NAV_COST[idx] === 1 || NAV_COST[idx] === 3) && open[idx] && !(NAV_HARD && NAV_HARD[idx]);
    if (!_isRoad(start)) {
      let best = -1, bd = 1e18;
      const sI = start % nw, sJ = (start - sI) / nw;
      for (let rr0 = 1; rr0 <= 48 && best < 0; rr0++) {
        for (let dy = -rr0; dy <= rr0; dy++) for (let dx = -rr0; dx <= rr0; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== rr0) continue;
          const ni = sI + dx, nj = sJ + dy; if (ni < 0 || ni >= nw || nj < 0 || nj >= nh) continue;
          const k = nj * nw + ni; if (!_isRoad(k) || NAV_COMP[k] !== NAV_COMP[start]) continue;
          const w = navWorldOf(ni, nj);
          if (!navSegClear(x0, z0, w.x, w.z, r || UNIT_COL_R)) continue;
          const d = dx * dx + dy * dy; if (d < bd) { bd = d; best = k; }
        }
      }
      if (best >= 0) roadSnap = best;
    }
  }
  const aStart = (roadSnap != null) ? roadSnap : start;""")

rep('roadsnap.init', """  navG[start] = 0; navCame[start] = -1; navSeen[start] = stamp; navClosed[start] = 0;
  push(start, heur(start));""", """  navG[aStart] = 0; navCame[aStart] = -1; navSeen[aStart] = stamp; navClosed[aStart] = 0;
  push(aStart, heur(aStart));""")

rep('roadsnap.recon', """  const cells = [];
  for (let c = goal; c !== -1; c = navCame[c]) { cells.push(c); if (c === start) break; if (cells.length > 2200) break; }
  cells.reverse();
  const raw = [{ x: x0, z: z0 }];
  for (let k = 0; k < cells.length; k++) {
    const ci = cells[k] % nw, cj = (cells[k] - ci) / nw;
    const w = navWorldOf(ci, cj); raw.push({ x: w.x, z: w.z });
  }
  raw[raw.length - 1] = { x: x1, z: z1 };   // 실제 목표(열린 땅)로 마무리
  // 스트링 풀링(단순화) — 시야가 열린 먼 웨이포인트까지 당긴다
  const rr = r || UNIT_COL_R;
  const out = [raw[0]];
  let i = 0;
  while (i < raw.length - 1) {
    let j = raw.length - 1;
    while (j > i + 1 && !navSegClear(raw[i].x, raw[i].z, raw[j].x, raw[j].z, rr)) j--;
    out.push(raw[j]); i = j;
  }""", """  const cells = [];
  for (let c = goal; c !== -1; c = navCame[c]) { cells.push(c); if (c === aStart) break; if (cells.length > 2200) break; }
  cells.reverse();
  const raw = [{ x: x0, z: z0 }];
  for (let k = 0; k < cells.length; k++) {
    const ci = cells[k] % nw, cj = (cells[k] - ci) / nw;
    const w = navWorldOf(ci, cj); raw.push({ x: w.x, z: w.z });
  }
  raw[raw.length - 1] = { x: x1, z: z1 };   // 실제 목표(열린 땅)로 마무리
  // 스트링 풀링(단순화) — 시야가 열린 먼 웨이포인트까지 당긴다
  const rr = r || UNIT_COL_R;
  const out = [raw[0]];
  let i = 0;
  const _snapIdx = (roadSnap != null) ? 1 : -1;
  while (i < raw.length - 1) {
    /* v5.6.44 #85667: 시작이 도로 밖이면 첫 구간은 반드시 도로 스냅 셀까지만 (도로로 올라탄 뒤부터 도로 우선 풀링) */
    let j = (i === 0 && _snapIdx === 1) ? Math.min(raw.length - 1, 1) : (raw.length - 1);
    while (j > i + 1) {
      if (!navSegClear(raw[i].x, raw[i].z, raw[j].x, raw[j].z, rr)) { j--; continue; }
      /* 도로 우선: 풀링 직선이 도로(0.45×)를 벗어나 풀밭/위험을 가로지르면 거부 — 마지막 목적지 진입 구간(j === last)만 허용 */
      if (NAV_COST && j < raw.length - 1 && navSegAvgCost(raw[i].x, raw[i].z, raw[j].x, raw[j].z) > 0.95) { j--; continue; }
      break;
    }
    out.push(raw[j]); i = j;
  }
  state.lastRoadSnap = { at: Date.now(), used: roadSnap != null, startOnRoad: (roadSnap == null), from: [+x0.toFixed(2), +z0.toFixed(2)], to: [+x1.toFixed(2), +z1.toFixed(2)], snap: roadSnap != null ? (function () { const w = navWorldOf(roadSnap % nw, (roadSnap - (roadSnap % nw)) / nw); return [+w.x.toFixed(2), +w.z.toFixed(2)]; })() : null, pathLen: out.length };""")

io.open(P, 'w', encoding='utf-8').write(s)
print('OK', len(LOG), LOG)
json.dump(LOG, open(os.path.dirname(os.path.abspath(__file__)) + '/patch_v5644_d.json', 'w'), ensure_ascii=False, indent=1)
