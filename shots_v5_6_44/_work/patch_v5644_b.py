#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 패치 B — 스킬 ON/OFF 토글 복구(#85615/#85624) · 이속 계단/추월 금지(#85264~) · A* 도로비용/클리어런스/보스999/스핀가드(#84571/#85383) · 비대칭 인지(#85644) · 브리지 마스크 ver."""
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


# ── 1) bridge 마스크 ver 5644 ───────────────────────────────────────────────
rep('mask.bridge', "bridge:     { dir: 'assets/maps/bridge_v1/',  meta: 'mask_meta.json', ver: '5643', w: 4224, h: 2376 },",
    "bridge:     { dir: 'assets/maps/bridge_v1/',  meta: 'mask_meta.json', ver: '5644', w: 4224, h: 2376 },   /* v5.6.44 #85602/#85605 (2975): 아트 픽셀 기반 재베이킹 — 동/서 아크 난간·화로·바다 침범 0px */")

# ── 2) 스킬 슬롯 ON/OFF 토글 복구 (#85615/#85624) ───────────────────────────
rep('slotcfg.fn', """function moveSkillOrder(cid, skillId, dir) {""", """/* v5.6.44 #85615/#85624: 미니 상태창 스킬 슬롯 id ↔ 실제 자동 시전 설정(cfg.order) id 매핑
   검성 = ss_flash_blade→main(십검 일제 파열) · ss_steel_vortex→steel_vortex · ss_judgment_drop→judgment_drop · ss_fate_cut→fate_cut / 카리나 = karina_harvest→main */
function v5644SlotCfgId(c, sid) {
  if (!sid) return sid;
  if (sid === 'ss_flash_blade') return 'main';
  if (sid.indexOf('ss_') === 0) return sid.slice(3);
  if (sid === 'karina_harvest') return 'main';
  return sid;
}
function moveSkillOrder(cid, skillId, dir) {""")

rep('msgrid.offstate', """    let _autoOff = false; try { const _cf = skillCfgOf(c); _autoOff = !!(_cf && _cf.on && _cf.on[sp.id] === false); } catch (eAO) {}
    return '<span class="' + cls + (_autoOff ? ' auto-off' : '') + '" data-q="' + escHtml(sp.id) + '" data-kind="' + k + '" data-cd="' + (sp.cd || 0).toFixed(2) + '" data-auto="' + (_autoOff ? 'off' : 'on') + '" data-tip="' + escHtml(sp.tip || sp.name) + '">' + inner + sweep + badge + (_autoOff ? '<span class="ms-qoff">OFF</span>' : '') + '</span>';""",
    """    /* v5.6.44 #85615/#85624: 슬롯 id(ss_* · karina_harvest)를 실제 자동 시전 cfg id 로 매핑해 ON/OFF 상태 표시 */
    let _autoOff = false; try { const _cf = skillCfgOf(c); const _cid = (typeof v5644SlotCfgId === 'function') ? v5644SlotCfgId(c, sp.id) : sp.id; _autoOff = !!(_cf && _cf.on && _cf.on[_cid] === false); } catch (eAO) {}
    return '<span class="' + cls + (_autoOff ? ' auto-off' : '') + '" data-q="' + escHtml(sp.id) + '" data-kind="' + k + '" data-cd="' + (sp.cd || 0).toFixed(2) + '" data-auto="' + (_autoOff ? 'off' : 'on') + '" data-tip="' + escHtml(sp.tip || sp.name) + '">' + inner + sweep + badge + (_autoOff ? '<span class="ms-qoff">OFF</span>' : '') + '</span>';""")

rep('skillauto.fn', """  window.v5635SkillAuto = function (cid, skillId, on) {
    const c = compById(cid); if (!c) return null;
    let r;
    const cf0 = skillCfgOf(c);
    const inOrder = cf0.order.indexOf(skillId) >= 0;
    if (inOrder && typeof setSkillOn === 'function') r = setSkillOn(cid, skillId, on);
    else { cf0.on[skillId] = on == null ? !(cf0.on[skillId] !== false) : !!on; try { saveNow(); } catch (e) {} r = cf0.on[skillId] !== false;
      try { toast(c.name + ' — 「' + skillId + '」 자동 사용 ' + (r ? 'ON' : 'OFF'), r ? 'teal' : ''); } catch (eT) {} }
    try { updateMiniStatus(); } catch (e) {}
    try { if (state.sheet === 'gear' || state.sheet === 'bag') renderSheet(); } catch (e2) {}
    return r;
  };""", """  window.v5635SkillAuto = function (cid, skillId, on) {
    /* v5.6.44 #85615/#85624: 슬롯 id → 실제 자동 시전 cfg id 매핑(검성 ss_* · 카리나 karina_harvest) 후 토글 — OFF 는 실제 시전 루프에서 차단된다 */
    const c = compById(cid); if (!c) return null;
    const cfgId = (typeof v5644SlotCfgId === 'function') ? v5644SlotCfgId(c, skillId) : skillId;
    const cf0 = skillCfgOf(c);
    if (cf0.order.indexOf(cfgId) < 0) { try { toast('아직 습득하지 않은 스킬입니다', ''); } catch (e0) {} return null; }
    let r = null;
    if (typeof setSkillOn === 'function') r = setSkillOn(cid, cfgId, on);
    if (r == null) {
      cf0.on[cfgId] = on == null ? !(cf0.on[cfgId] !== false) : !!on; r = cf0.on[cfgId] !== false;
      try { saveNow(); } catch (e) {}
      try { toast(c.name + ' — 「' + ((skillDefsOf(c).find(function (x) { return x.id === cfgId; }) || {}).name || cfgId) + '」 자동 사용 ' + (r ? 'ON' : 'OFF'), r ? 'teal' : ''); } catch (eT) {}
    }
    try { updateMiniStatus(); } catch (e) {}
    try { if (state.sheet === 'gear' || state.sheet === 'bag') renderSheet(); } catch (e2) {}
    state.lastSkillAuto = { cid: c.id, skillId: cfgId, slotId: skillId, on: !!r, at: Date.now() };
    return r;
  };""")

rep('grid.bind', """        if (Math.abs(dx) >= 22 && Math.abs(dx) > Math.abs(dy) * 1.2) {
          /* 옆으로 스와이프 = 자동 시전 ON/OFF (→ ON · ← OFF) */
          e.preventDefault(); e.stopPropagation();
          const u = isComp ? (partyUnits.length > 1 ? partyUnits[1] : null) : karinaUnit;
          const c = u && u.comp; if (!c) return;
          const on = dx > 0;
          const res = window.v5635SkillAuto(c.id, sid, on);
          state.lastSkillSwipe = { cid: c.id, skillId: sid, dir: on ? 'right' : 'left', on: !!res, dx: Math.round(dx), at: Date.now() };
          try { const el = document.querySelector('#' + gridId + ' .ms-q[data-q="' + sid + '"]'); if (el) showMsTip(el); } catch (et) {}
        } else if (!moved) {
          /* 단순 탭 = 스킬 설명 팝오버만 (수동 시전·토글 없음) */
          const el = e.target && e.target.closest ? e.target.closest('.ms-q') : null;
          if (el) { e.preventDefault(); e.stopPropagation(); showMsTip(el); state.lastSkillTap = { skillId: sid, at: Date.now() }; }
        }""", """        if (Math.abs(dx) >= 22 && Math.abs(dx) > Math.abs(dy) * 1.2) {
          /* 옆으로 스와이프 = 자동 시전 ON/OFF (→ ON · ← OFF) — v5.6.44 #85615 잠금 슬롯은 제외 */
          e.preventDefault(); e.stopPropagation();
          const qel0 = e.target && e.target.closest ? e.target.closest('.ms-q') : null;
          if (qel0 && (qel0.classList.contains('locked') || qel0.classList.contains('empty'))) return;
          const u = isComp ? (partyUnits.length > 1 ? partyUnits[1] : null) : karinaUnit;
          const c = u && u.comp; if (!c) return;
          const on = dx > 0;
          const res = window.v5635SkillAuto(c.id, sid, on);
          state.lastSkillSwipe = { cid: c.id, skillId: sid, on: !!res, dx: Math.round(dx), at: Date.now() };
          try { const el = document.querySelector('#' + gridId + ' .ms-q[data-q="' + sid + '"]'); if (el) showMsTip(el); } catch (et) {}
        } else if (!moved) {
          /* v5.6.44 #85615/#85624: 단순 탭 = 자동 시전 ON/OFF 토글 (+설명 팁) — 미니 상태창 1×4 스킬 슬롯 */
          const el = e.target && e.target.closest ? e.target.closest('.ms-q') : null;
          if (el) {
            e.preventDefault(); e.stopPropagation();
            const locked = el.classList.contains('locked') || el.classList.contains('empty');
            if (!locked) {
              const u2 = isComp ? (partyUnits.length > 1 ? partyUnits[1] : null) : karinaUnit;
              const c2 = u2 && u2.comp;
              if (c2) {
                const res2 = window.v5635SkillAuto(c2.id, sid, null);
                state.lastSkillTap = { cid: c2.id, skillId: sid, toggled: true, on: !!res2, at: Date.now() };
                try { const el2 = document.querySelector('#' + gridId + ' .ms-q[data-q="' + sid + '"]'); if (el2) showMsTip(el2); } catch (et2) {}
              }
            } else { showMsTip(el); state.lastSkillTap = { skillId: sid, toggled: false, locked: true, at: Date.now() }; }
          }
        }""")

# 시각 표시 강화 (OFF 어둡게 + OFF 라벨 + ON 금테)
rep('toggle.css', "      '.mini-status .ms-q[data-auto=\"on\"]{border-color:rgba(242,206,110,.92);box-shadow:0 0 0 1px rgba(242,206,110,.22),0 1px 4px rgba(0,0,0,.7)}',",
    "      '.mini-status .ms-q[data-auto=\"on\"]{border-color:rgba(242,206,110,.92);box-shadow:0 0 0 1px rgba(242,206,110,.22),0 1px 4px rgba(0,0,0,.7)}',\n      /* v5.6.44 #85615: OFF 슬롯 시각 표시 강화 — 어둡게 + OFF 배지 + 회색 테두리 */\n      '.mini-status .ms-q.auto-off{filter:saturate(.18) brightness(.5);border-color:rgba(150,150,160,.5)!important;box-shadow:none!important}',\n      '.mini-status .ms-q.auto-off .ms-qoff{background:rgba(8,8,12,.78);border-radius:0 0 5px 5px;color:#ffd0c8;bottom:0;padding:1px 0}',\n      '.mini-status .ms-q.auto-off::after{content:\"\";position:absolute;inset:0;border-radius:inherit;background:rgba(4,6,10,.22);pointer-events:none;z-index:2}',")

# ── 3) 등급별 이속 계단 (#85264~#85287) ─────────────────────────────────────
rep('speed.tiers', "const GRADE_MOVE_SPD = { common: 1.00, uncommon: 1.04, rare: 1.08, epic: 1.12, legend: 1.16, hidden: 1.20 };",
    "const GRADE_MOVE_SPD = { common: 1.00, uncommon: 1.04, rare: 1.08, epic: 1.12, legend: 1.18, hidden: 1.25 };   /* v5.6.44 #85264~#85287: 등급별 이속 계단 (촐기 1.33× 곱연산 유지) */")

# ── 4) 대형 1.2~2.0wu + 리더 4wu 이상만 복귀 가속 + 앞 추월 금지 ──────────────
rep('form.slots', "const FORM_SLOTS = [[-0.84, -0.40], [0.84, -0.40], [-1.30, 0.16], [1.30, 0.16], [0.0, -1.00]];   // v4.1 광활 시야에 맞춰 대형 간격 확장",
    "const FORM_SLOTS = [[-1.26, -0.60], [1.26, -0.60], [-1.95, 0.24], [1.95, 0.24], [0.0, -1.50]];   /* v5.6.44 #85264: 리더 뒤/옆 1.2~2.0wu 대형 (기존 0.93~1.31 ×1.5) · 앞 추월 금지 */")

rep('follow.speed', """  const p = followPointFor(u, L, u.slot);   // v5.1: 대형 슬롯이 물/밑동이면 리더 쪽으로 당김
  const dx = p.x - u.x, dz = p.z - u.z, d = Math.hypot(dx, dz);
  if (d > 0.14) {
    const sp = Math.min(MOVE_SPD.companionFollow * (c.moveSpdMul || 1) * greenMul(), d * 3.2);
    const mdir = navMoveTo(u, p.x, p.z, sp * dt, dt, UNIT_COL_R);   // v5.1: A* 추종 (다리 횡단 포함)""", """  const p = followPointFor(u, L, u.slot);   // v5.1: 대형 슬롯이 물/밑동이면 리더 쪽으로 당김
  const dx = p.x - u.x, dz = p.z - u.z, d = Math.hypot(dx, dz);
  /* v5.6.44 #85264~#85287: 리더 4wu 이상 이탈일 때만 복귀 가속 · 평소엔 1.2~2.0wu 뒤/옆 대형 유지 (리더 앞 추월 금지) */
  const _dL = Math.hypot(u.x - L.x, u.z - L.z);
  const _fwd = (u.x - L.x) * Math.sin(L.yaw) + (u.z - L.z) * Math.cos(L.yaw);
  const _catch = _dL >= 4.0;
  const _fmul = _catch ? 1.25 : 1.0;
  if (_fwd > 0.15 && _dL < 6.0) {   /* 리더 앞으로 나서 있으면 대형 자리로 복귀(추월 금지) */
    u._v5644Over = (u._v5644Over || 0) + dt;
  } else u._v5644Over = 0;
  if (d > 0.14) {
    const sp = Math.min(MOVE_SPD.companionFollow * _fmul * (c.moveSpdMul || 1) * greenMul(), (d * 3.2 + (u._v5644Over > 0.05 ? 2.0 : 0)));
    const mdir = navMoveTo(u, p.x, p.z, sp * dt, dt, UNIT_COL_R);   // v5.1: A* 추종 (다리 횡단 포함)""")

rep('follow.rush', """    if (dR > 0.14) {
      const spR = Math.min(MOVE_SPD.companionFollow * (c.moveSpdMul || 1) * greenMul() * 1.25, dR * 4.2);""", """    if (dR > 0.14) {
      /* v5.6.44 #85264: 질주 중에도 리더 4wu 이상 이탈일 때만 복귀 가속 */
      const _dLr = Math.hypot(u.x - karinaUnit.x, u.z - karinaUnit.z);
      const _catchR = _dLr >= 4.0;
      const spR = Math.min(MOVE_SPD.companionFollow * (_catchR ? 1.25 : 1.0) * (c.moveSpdMul || 1) * greenMul(), dR * 4.2);""")

# ── 5) 비대칭 방향 인지 (#85644) — v5625TravelStep fight ────────────────────
rep('travel.percept', """    let tgt = null;
    if (!safeZoneAtWorld(u.x, u.z)) tgt = nearestEnemy(u, 5.2);
    if (tgt) {
      if (!T.engaging) { T.engaging = true; T.fights++; }""", """    let tgt = null;
    if (!safeZoneAtWorld(u.x, u.z)) {
      /* v5.6.44 #85644: 비대칭 방향 인지 — 진행 방향 기준 전방(cosθ ≥ cos65°) 6.0wu / 후방·측후방 1.8wu (뒤쪽 몹 U턴 핑퐁 제거) */
      const _tdx = T.x - u.x, _tdz = T.z - u.z, _tdl = Math.hypot(_tdx, _tdz) || 1;
      const _fx = _tdx / _tdl, _fz = _tdz / _tdl, _cos65 = Math.cos(65 * Math.PI / 180);
      let _best = null, _bd = 1e9;
      for (const e of enemies) {
        if (!e || e.dying || e.hp <= 0 || e._returning) continue;
        if (safeZoneAtWorld(e.x, e.z)) continue;
        const _ex = e.x - u.x, _ez = e.z - u.z, _ed = Math.hypot(_ex, _ez);
        if (_ed < 1e-4) continue;
        const _cos = (_ex * _fx + _ez * _fz) / _ed;
        const _rad = (_cos >= _cos65) ? 6.0 : 1.8;
        if (_ed > _rad) continue;
        const _sc = _ed + (e.provoked ? -0.2 : 0);
        if (_sc < _bd) { _bd = _sc; _best = e; }
      }
      tgt = _best;
      state.lastV5644Percept = { at: Date.now(), fwd: 6.0, back: 1.8, tgt: tgt ? (tgt.variant || tgt.kind) : null, d: tgt ? +Math.hypot(tgt.x - u.x, tgt.z - u.z).toFixed(2) : null };
    }
    if (tgt) {
      if (!T.engaging) { T.engaging = true; T.fights++; }""")

# ── 6) A* — 도로 비용·클리어런스·보스 하드어보이드·휴리스틱 0.45·스핀 가드 ─────
rep('nav.vars', "let NAV_MAIN_CID = 0;   // v5.6.26: 주요 A* 컴포넌트 id (포켓 스냅 폴백용)",
    """let NAV_MAIN_CID = 0;   // v5.6.26: 주요 A* 컴포넌트 id (포켓 스냅 폴백용)
/* v5.6.44 #84571·#85034~#85062·#85383: 도로 우선 비용 그리드 + 클리어런스 거리장 + 보스 999× 하드어보이드 + 스핀 방지 */
let NAV_COST = null;        // Uint8Array: 0 차단 / 1 도로0.45 / 2 풀밭1.0 / 3 도로×위험1.35 / 4 풀밭×위험3.0 / 5 보스999
let NAV_CLR = null;         // Uint8Array: 막힌 셀까지 Chebyshev 거리(셀 단위)
let NAV_HARD = null;        // Uint8Array: 1 = 하드어보이드(보스 어그로 원)
const NAV_COST_VAL = [0, 0.45, 1.0, 1.35, 3.0, 999];
function navCellCost(idx) {
  if (NAV_HARD && NAV_HARD[idx]) return 999;
  let c = NAV_COST ? (NAV_COST_VAL[NAV_COST[idx]] || 1.0) : 1.0;
  const cl = NAV_CLR ? NAV_CLR[idx] : 9;
  if (cl <= 1) c *= 2.4; else if (cl === 2) c *= 1.7; else if (cl === 3) c *= 1.25;   /* 2~3셀 벽/난간/나무/바위/기둥/물가 여유 페널티 */
  return c;
}""")

rep('nav.build.cost', """  NAV_W = nw; NAV_H = nh; NAV_OPEN = open; NAV_SHADE_V = shadeV;
  const comp = new Int32Array(nw * nh); comp.fill(-1);""", """  NAV_W = nw; NAV_H = nh; NAV_OPEN = open; NAV_SHADE_V = shadeV;
  /* v5.6.44: 클리어런스 거리장(전 맵 공통) — 막힌 셀에서 Chebyshev 4셀까지 */
  try {
    const clr = new Uint8Array(nw * nh); clr.fill(9);
    const qq = new Int32Array(nw * nh); let qh = 0, qt = 0;
    for (let j = 0; j < nh; j++) for (let i = 0; i < nw; i++) { const k = j * nw + i; if (!open[k]) { clr[k] = 0; qq[qt++] = k; } }
    while (qh < qt) { const k = qq[qh++], d = clr[k] + 1; if (d > 4) continue; const i = k % nw, j = (k - i) / nw;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const ni = i + dx, nj = j + dy; if (ni < 0 || ni >= nw || nj < 0 || nj >= nh) continue; const nk = nj * nw + ni; if (clr[nk] > d) { clr[nk] = d; qq[qt++] = nk; } } }
    NAV_CLR = clr;
  } catch (eC) { NAV_CLR = null; }
  /* v5.6.44: ① 태초의 섬 도로 우선 비용 그리드 실배선 (island_road_cost_v5644.js · 352×198 = nav 12) */
  try {
    NAV_COST = null; NAV_HARD = null;
    const IC = window.V5644_ISLAND_COST;
    if (maskMapKey === 'island' && IC && IC.cols === nw && IC.rows === nh && typeof IC.data === 'string' && IC.data.length === nw * nh) {
      const cost = new Uint8Array(nw * nh), hard = new Uint8Array(nw * nh);
      for (let k = 0; k < nw * nh; k++) { const ch = IC.data.charCodeAt(k) - 48; cost[k] = (ch >= 0 && ch <= 5) ? ch : 0; if (ch === 5) hard[k] = 1; }
      NAV_COST = cost; NAV_HARD = hard;
      state._navIslandCost = { wired: true, cols: nw, rows: nh, bossCells: hard.reduce((a, b) => a + b, 0) };
    }
  } catch (eC2) { NAV_COST = null; NAV_HARD = null; }
  const comp = new Int32Array(nw * nh); comp.fill(-1);""")

rep('nav.segclear', """function navSegClear(ax, az, bx, bz, r) {
  if (!ISLAND_MASK_ROWS) return true;
  const dx = bx - ax, dz = bz - az, d = Math.hypot(dx, dz);
  if (d < 1e-4) return true;
  const rr = r || UNIT_COL_R;
  const n = Math.max(1, Math.ceil(d / Math.max(0.05, rr * 0.45)));
  for (let k = 1; k <= n; k++) { const t = k / n; if (islandMaskBlocked(ax + dx * t, az + dz * t, rr)) return false; }
  return true;
}""", """function navSegClear(ax, az, bx, bz, r) {
  if (!ISLAND_MASK_ROWS) return true;
  const dx = bx - ax, dz = bz - az, d = Math.hypot(dx, dz);
  if (d < 1e-4) return true;
  const rr = r || UNIT_COL_R;
  const n = Math.max(1, Math.ceil(d / Math.max(0.05, rr * 0.45)));
  for (let k = 1; k <= n; k++) {
    const t = k / n, px = ax + dx * t, pz = az + dz * t;
    if (islandMaskBlocked(px, pz, rr)) return false;
    /* v5.6.44 #85383: 스트링 풀링 하드어보이드 거부 — 보스 어그로 원(999×)을 가로지르는 단축 금지 */
    if (NAV_HARD && NAV_READY) { const cc = navCellOf(px, pz); if (cc && NAV_HARD[cc.j * NAV_W + cc.i]) return false; }
  }
  return true;
}""")

rep('nav.heur', """  const gi = goal % nw, gj = (goal - gi) / nw;
  const heur = (idx) => { const ci = idx % nw, cj = (idx - ci) / nw; const dx = Math.abs(ci - gi), dy = Math.abs(cj - gj); return (dx + dy) + (1.41421356 - 2) * Math.min(dx, dy); };""",
    """  const gi = goal % nw, gj = (goal - gi) / nw;
  /* v5.6.44 #85062: 휴리스틱 ×0.45 (도로 0.45× 최소 비용 기준 admissible · 가중 A* 로 도로 우선 경로) */
  const heur = (idx) => { const ci = idx % nw, cj = (idx - ci) / nw; const dx = Math.abs(ci - gi), dy = Math.abs(cj - gj); return ((dx + dy) + (1.41421356 - 2) * Math.min(dx, dy)) * 0.45; };""")

rep('nav.stepcost', """      const nk = nj * nw + ni;
      if (!open[nk] || navClosed[nk] === stamp) continue;
      if (dx && dy && (!open[cj * nw + ni] || !open[nj * nw + ci])) continue;
      const stepC = (dx && dy) ? 1.41421356 : 1;
      const ng = navG[cur] + stepC;""", """      const nk = nj * nw + ni;
      if (!open[nk] || navClosed[nk] === stamp) continue;
      if (dx && dy && (!open[cj * nw + ni] || !open[nj * nw + ci])) continue;
      /* v5.6.44 #84571/#85034~#85062: 도로 0.45×·풀밭 1.0×·위험 3.0× + 클리어런스 2~3셀 페널티 + 보스 원 999× 하드어보이드 */
      if (NAV_HARD && NAV_HARD[nk] && nk !== goal) continue;
      const stepC = ((dx && dy) ? 1.41421356 : 1) * Math.max(0.01, (navCellCost(cur) + navCellCost(nk)) * 0.5);
      const ng = navG[cur] + stepC;""")

# 스핀 방지 가드 — navMoveTo 의 반환 지점마다 이동 변위 기반 누적 회전각 추적
rep('nav.spin.fn', """/* v5.1 범용 이동 — 열린 땅은 직선(LOS), 막히면 A* 경로 추종(0.6s 캐시), 스턱/물 진입 시 자동 탈출. 실제 이동 방향 {x,z} 반환 */
function navMoveTo(u, gx, gz, step, dt, r) {
  r = r || UNIT_COL_R;
  if (!(step > 0)) return null;""", """/* v5.6.44 #85383: 스핀 방지 가드 — 최근 1.5초 이동량 대비 누적 회전각 >360° 진동 감지 시 경로 초기화 + 다음 몹 스킵 */
function navSpinTick(u, ns, dt, moved, ang) {
  if (!ns) return false;
  if (ns.spinT == null) { ns.spinT = 0; ns.spinAcc = 0; ns.spinMove = 0; ns.lastAng = ang; }
  if (ang != null && ns.lastAng != null) { let da = ang - ns.lastAng; while (da > Math.PI) da -= Math.PI * 2; while (da < -Math.PI) da += Math.PI * 2; ns.spinAcc += Math.abs(da); }
  if (ang != null) ns.lastAng = ang;
  ns.spinT += (Number(dt) || 0); ns.spinMove += (Number(moved) || 0);
  if (ns.spinT < 1.5) return false;
  let hit = false;
  if (ns.spinAcc > Math.PI * 2 && ns.spinMove < 1.2) {
    ns.path = null; ns.t = 0; ns.force = true; ns.idx = 1;
    ns.skipId = (u && u.target && u.target.id != null) ? u.target.id : null;
    ns.skipUntil = (typeof performance !== 'undefined' ? performance.now() : Date.now()) + 1600;
    state.navSpinGuards = (state.navSpinGuards || 0) + 1;
    state.lastNavSpin = { at: Date.now(), who: (u && u.comp && u.comp.name) || (u && u.kind) || 'u', acc: +ns.spinAcc.toFixed(2), move: +ns.spinMove.toFixed(2), skipId: ns.skipId };
    if (u && u.target) { u.target = null; if (u.atkT < 0.15) u.atkT = 0.25; }
    hit = true;
  }
  ns.spinT = 0; ns.spinAcc = 0; ns.spinMove = 0;
  return hit;
}
/* v5.1 범용 이동 — 열린 땅은 직선(LOS), 막히면 A* 경로 추종(0.6s 캐시), 스턱/물 진입 시 자동 탈출. 실제 이동 방향 {x,z} 반환 */
function navMoveTo(u, gx, gz, step, dt, r) {
  r = r || UNIT_COL_R;
  if (!(step > 0)) return null;
  const _px0 = u.x, _pz0 = u.z;""")

rep('nav.spin.r1', """    const s = Math.min(step, d), ux = dx / d, uz = dz / d;
    moveUnit(u, ux * s, uz * s * _zm, r);
    navStuckTick(u, ns, dt, r, gx, gz);
    return { x: ux, z: uz };
  }
  // 목표 자체가 물/밑동/좁은 틈이면 가까운 열린 셀로 보정""", """    const s = Math.min(step, d), ux = dx / d, uz = dz / d;
    moveUnit(u, ux * s, uz * s * _zm, r);
    navSpinTick(u, ns, dt, Math.hypot(u.x - _px0, u.z - _pz0), Math.atan2(ux, uz));
    navStuckTick(u, ns, dt, r, gx, gz);
    return { x: ux, z: uz };
  }
  // 목표 자체가 물/밑동/좁은 틈이면 가까운 열린 셀로 보정""")

rep('nav.spin.r2', """    if (d < 0.9 || navSegClear(u.x, u.z, gx, gz, r)) {
      const s = Math.min(step, d), ux = dx / d, uz = dz / d;
      moveUnit(u, ux * s, uz * s * _zm, r);
      navStuckTick(u, ns, dt, r, gx, gz);
      return { x: ux, z: uz };
    }""", """    if (d < 0.9 || navSegClear(u.x, u.z, gx, gz, r)) {
      const s = Math.min(step, d), ux = dx / d, uz = dz / d;
      moveUnit(u, ux * s, uz * s * _zm, r);
      navSpinTick(u, ns, dt, Math.hypot(u.x - _px0, u.z - _pz0), Math.atan2(ux, uz));
      navStuckTick(u, ns, dt, r, gx, gz);
      return { x: ux, z: uz };
    }""")

rep('nav.spin.r3', """  const wdx = wx - u.x, wdz = wz - u.z, wd = Math.hypot(wdx, wdz);
  if (wd < 1e-4) return null;
  const s = Math.min(step, wd), ux = wdx / wd, uz = wdz / wd;
  moveUnit(u, ux * s, uz * s * _zm, r);
  navStuckTick(u, ns, dt, r, gx, gz);
  return { x: ux, z: uz };
}""", """  const wdx = wx - u.x, wdz = wz - u.z, wd = Math.hypot(wdx, wdz);
  if (wd < 1e-4) return null;
  const s = Math.min(step, wd), ux = wdx / wd, uz = wdz / wd;
  moveUnit(u, ux * s, uz * s * _zm, r);
  navSpinTick(u, ns, dt, Math.hypot(u.x - _px0, u.z - _pz0), Math.atan2(ux, uz));
  navStuckTick(u, ns, dt, r, gx, gz);
  return { x: ux, z: uz };
}""")

# 리더 타겟 선택 — 스핀 가드로 스킵된 몹은 1.6초간 제외
rep('nav.spin.skip', """      for (const e of enemies) {
        if (!e || e.dying || e.hp <= 0 || e._returning) continue;
        const dd = Math.hypot(e.x - uu.x, e.z - uu.z);
        if (dd > 5.5) continue;""", """      const _spn = uu._nav;
      const _skipOn = !!(_spn && _spn.skipId != null && (typeof performance !== 'undefined' ? performance.now() : Date.now()) < (_spn.skipUntil || 0));
      for (const e of enemies) {
        if (!e || e.dying || e.hp <= 0 || e._returning) continue;
        if (_skipOn && e.id === _spn.skipId) continue;   /* v5.6.44 스핀 가드: 진동 유발 몹 1.6초 스킵 */
        const dd = Math.hypot(e.x - ux0(uu), e.z - uu.z);
        if (dd > 5.5) continue;""")
# 위 삽입에서 ux0 오타 방지용 보정: 원문 그대로 유지
rep('nav.spin.skip.fix', "        const dd = Math.hypot(e.x - ux0(uu), e.z - uu.z);\n        if (dd > 5.5) continue;", "        const dd = Math.hypot(e.x - uu.x, e.z - uu.z);\n        if (dd > 5.5) continue;")

# ── 7) 메인 루프에 v5644Tick 훅 (모듈에서 정의) ──────────────────────────────
rep('tick.hook', "  try { if (typeof autoReturnTick === 'function') autoReturnTick(rawDt); } catch (e) { v56Err('autoReturn', e); }",
    "  try { if (typeof v5644Tick === 'function') v5644Tick(rawDt, t); } catch (e44) { v56Err('v5644', e44); }   /* v5.6.44: 리콜·귀환주문서·여정바 */\n  try { if (typeof autoReturnTick === 'function') autoReturnTick(rawDt); } catch (e) { v56Err('autoReturn', e); }")

io.open(P, 'w', encoding='utf-8').write(s)
print('OK', len(LOG), LOG)
json.dump(LOG, open(os.path.dirname(os.path.abspath(__file__)) + '/patch_v5644_b.json', 'w'), ensure_ascii=False, indent=1)
