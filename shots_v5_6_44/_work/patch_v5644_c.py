#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 패치 C — 여정 바 HTML + v5644 모듈(리콜 · 귀환 주문서 즉시 자동 사용 + 무손실 부활 · 여정 진행·토벌 보상 · 검증 API)."""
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


# ── 1) 여정 바 HTML (미니맵 바로 위 1줄 바 + ⚙) ─────────────────────────────
rep('jb.html', """<div class="tr" id="tr">
  <div class="mm" id="minimapWrap" role="button" tabindex="0" aria-label="태초의 섬 미니맵 (누르면 그 위치로 이동)" title="미니맵을 누르면 그 위치로 이동">""",
    """<div class="tr" id="tr">
  <!-- v5.6.44 #84864~#84883·#85114·#85122·#85130: 미니맵 위 1줄 «퀘스트 자사 여정 바» (단색 금선 SVG · 유니코드 이모지 0) -->
  <div class="jb" id="journeyBar" role="group" aria-label="여정 진행 바">
    <button class="jb-main" id="journeyBarMain" type="button" aria-label="여정 진행 — 누르면 해당 여정으로 자동 이동 재개 / 완료 시 보상 받기">
      <svg class="jb-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2.1 4.9-4.9 2.1 2.1-4.9z"/></svg>
      <span class="jb-txt" id="journeyBarTxt">여정 불러오는 중…</span>
      <span class="jb-num" id="journeyBarNum"></span>
      <i class="jb-gauge"><b id="journeyBarFill"></b></i>
    </button>
    <button class="jb-gear" id="journeyBarGear" type="button" aria-label="여정 휠 열기" title="여정 휠">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v2.6M12 18.6v2.6M2.8 12h2.6M18.6 12h2.6M5.5 5.5l1.8 1.8M16.7 16.7l1.8 1.8M18.5 5.5l-1.8 1.8M7.3 16.7l-1.8 1.8"/></svg>
    </button>
  </div>
  <div class="mm" id="minimapWrap" role="button" tabindex="0" aria-label="태초의 섬 미니맵 (누르면 그 위치로 이동)" title="미니맵을 누르면 그 위치로 이동">""")

# ── 2) tick 훅을 window 경유로 (모듈 스코프 가시성) ───────────────────────────
rep('tick.hook.window', "try { if (typeof v5644Tick === 'function') v5644Tick(rawDt, t); } catch (e44) { v56Err('v5644', e44); }",
    "try { if (typeof window.v5644Tick === 'function') window.v5644Tick(rawDt, t); } catch (e44) { v56Err('v5644', e44); }")

# ── 3) v5644 모듈 (boot(); 직전 삽입) ────────────────────────────────────────
MODULE = r"""
/* ═════════════ v5.6.44 통합 모듈 — 강제 텔포 리콜 · 귀환 주문서 즉시 자동 사용 · 무손실 부활 안전망 · 퀘스트 자사 여정 바 ═════════════ */
(function () {
  const V5644 = { VER: 'v5.6.44', RECALL_DIST: 9.0, RECALL_ISO_SEC: 3.0, CATCH_DIST: 4.0, LUMEN_MAP_MUL: 1.5, RUMOR_URL: 'assets/story_v5638/rumor_wheel_lines.json' };

  /* ── 0) 스타일 ── */
  try {
    const st = document.createElement('style'); st.id = 'v5644Css';
    st.textContent = [
      '#journeyBar.jb{width:208px;max-width:44vw;display:flex;align-items:stretch;gap:4px;pointer-events:auto}',
      '#journeyBar .jb-main{position:relative;flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:5px;padding:4px 8px 5px;border-radius:9px;border:1px solid rgba(200,155,60,.46);background:linear-gradient(180deg,rgba(14,18,22,.88),rgba(7,10,12,.82));color:#f4e7c6;font:inherit;font-size:10.5px;font-weight:800;cursor:pointer;overflow:hidden;text-align:left}',
      '#journeyBar .jb-ico{width:14px;height:14px;flex:0 0 auto;color:#ffd25a}',
      '#journeyBar .jb-txt{flex:1 1 auto;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '#journeyBar .jb-num{flex:0 0 auto;font-variant-numeric:tabular-nums;color:#ffe9a8;font-size:10px;font-weight:900}',
      '#journeyBar .jb-gauge{position:absolute;left:0;right:0;bottom:0;height:3px;background:rgba(255,255,255,.08);pointer-events:none}',
      '#journeyBar .jb-gauge b{display:block;height:100%;width:0%;background:linear-gradient(90deg,#c99f3c,#ffd25a,#fff1c0);transition:width .25s ease-out}',
      '#journeyBar.done .jb-main{border-color:#ffd25a;color:#fff3c4;animation:jbPulse 1.1s ease-in-out infinite}',
      '#journeyBar.done .jb-num{color:#fff1c0}',
      '@keyframes jbPulse{0%,100%{box-shadow:0 0 0 0 rgba(255,210,90,0)}50%{box-shadow:0 0 10px 1px rgba(255,210,90,.78)}}',
      '#journeyBar .jb-gear{flex:0 0 auto;width:26px;padding:0;border-radius:8px;border:1px solid rgba(200,155,60,.46);background:rgba(10,14,18,.84);color:#e8d9b5;display:flex;align-items:center;justify-content:center;cursor:pointer}',
      '#journeyBar .jb-gear svg{width:14px;height:14px;display:block}',
      '#journeyBar .jb-gear:active{transform:scale(.94)}',
      '#btnRumor.jb-pulse .rumor-orb-ic{filter:drop-shadow(0 0 8px rgba(255,210,90,.95)) drop-shadow(0 2px 4px rgba(0,0,0,.6))!important;animation:jbPulse 1.1s ease-in-out infinite}',
      '@media (max-width:699px){#journeyBar.jb{width:150px}}',
      '@media (max-width:480px){#journeyBar.jb{width:136px}}',
      '@media (min-width:501px) and (max-width:1100px){#journeyBar.jb{width:200px}}',
    ].join('\n');
    document.head.appendChild(st);
  } catch (e0) {}

  /* ── 1) 강제 텔포 리콜 (#85264~#85287 · #85305) ── */
  function v5644SafeBackSpot(L, k) {
    try {
      const isl = state.island;
      for (let i = 0; i < 30; i++) {
        const a = L.yaw + Math.PI + (((i % 5) - 2) * 0.26) + ((Math.floor(i / 5) % 2) ? 0.13 : 0);
        const r = 0.8 + Math.floor(i / 5) * 0.2 + (k || 0) * 0.12;
        const x = L.x + Math.sin(a) * r, z = L.z + Math.cos(a) * r;
        if (x < isl.xMin + 0.1 || x > isl.xMax - 0.1 || z < WORLD_Z_MIN + 0.2 || z > WORLD_Z_MAX - 0.2) continue;
        if (ISLAND_MASK_ROWS) {
          if (islandMaskValueAt(x, z) !== 1) continue;            /* walk=255 평지만 */
          if (islandShadeAt(x, z) > 0) continue;                  /* shade=0 */
          if (islandMaskBlocked(x, z, UNIT_COL_R)) continue;
        }
        if (collidesAt(x, z, UNIT_COL_R)) continue;
        return { x: x, z: z };
      }
    } catch (e) {}
    try { const nw = navNearestOpenWorld(L.x - Math.sin(L.yaw) * 1.0, L.z - Math.cos(L.yaw) * 1.0); return { x: nw.x, z: nw.z }; } catch (e2) {}
    return { x: L.x, z: L.z };
  }
  function v5644RecallUnit(u, ub, why, k) {
    const sp = v5644SafeBackSpot(ub, k || 0);
    const ox = u.x, oz = u.z;
    u.x = sp.x; u.z = sp.z;
    if (u.yaw != null) { u.yaw = ub.yaw; u.targetYaw = ub.yaw; }
    u.target = null; u.moving = false; u.curSpd = 0; u.walkSpeed = 0; u.attackT = -1;
    try { const ns = u._nav; if (ns) { ns.path = null; ns.t = 0; ns.force = true; ns.idx = 1; ns.winT = 0; ns.winD = 0; ns.wx = u.x; ns.wz = u.z; } } catch (e1) {}
    try { if (u.slash) u.slash.visible = false; } catch (e2) {}
    try { spawnRing(sp.x, sp.z, 0xb084ff, 0.06, 0.52, 0.26, 0.035, 0.75); spawnSpark(sp.x, 0.42, sp.z, 0xc4b5ff, 0.20, 0.15); } catch (e3) {}
    const nm = (u.comp && u.comp.name) || (u.isShadow ? '그림자 분신' : (u.isSummon ? '소환수' : '동료'));
    state.v5644Recalls = (state.v5644Recalls || 0) + 1;
    state.lastRecall = { at: Date.now(), name: nm, why: why || 'distance', from: [+ox.toFixed(2), +oz.toFixed(2)], to: [+sp.x.toFixed(2), +sp.z.toFixed(2)], dist: +Math.hypot(ox - ub.x, oz - ub.z).toFixed(2), walk: (ISLAND_MASK_ROWS ? islandMaskValueAt(sp.x, sp.z) : null), shade: (ISLAND_MASK_ROWS ? islandShadeAt(sp.x, sp.z) : null) };
    return state.lastRecall;
  }
  function v5644RecallTick(dt) {
    try {
      if (!karinaUnit || !karinaUnit.alive || state.view !== 'battle' || state.map === 'duel_arena') return;
      if (state.fadeActive || mapSwitching) return;
      const L = karinaUnit;
      const list = [];
      for (let i = 1; i < partyUnits.length; i++) { const u = partyUnits[i]; if (u && u.comp && u.alive) list.push(u); }
      for (const u of (state.summonUnits || [])) if (u && u.alive) list.push(u);
      if (typeof shadowState !== 'undefined' && shadowState) for (const sh of (shadowState.perms || [])) if (sh && sh.alive) list.push(sh);
      let k = 0;
      for (const u of list) {
        if (u.sealed) continue;
        const dL = Math.hypot(u.x - L.x, u.z - L.z);
        if (dL > V5644.RECALL_DIST) { v5644RecallUnit(u, L, 'distance', k++); u._v5644Mov = null; continue; }
        const now = (typeof performance !== 'undefined') ? performance.now() : Date.now();
        if (!u._v5644Mov) u._v5644Mov = { x: u.x, z: u.z, iso: 0, acc: 0 };
        const mv = u._v5644Mov;
        const fighting = (u.attackT >= 0) || (u.target && !u.target.dying);
        const dstep = Math.hypot(u.x - mv.x, u.z - mv.z);
        mv.x = u.x; mv.z = u.z; mv.acc += dstep;
        if (mv.acc >= 0.12) { mv.acc = 0; mv.iso = 0; }
        if (dL > 2.2 && !fighting && mv.acc < 0.12) mv.iso += dt; else if (dL <= 2.2 || fighting) mv.iso = 0;
        const nsStuck = (u._nav && (u._nav.stuck || 0) >= 3 && dL > 1.6);
        if (mv.iso >= V5644.RECALL_ISO_SEC || nsStuck) { v5644RecallUnit(u, L, nsStuck ? 'stuck' : 'isolated', k++); mv.iso = 0; mv.acc = 0; }
      }
    } catch (e) {}
  }

  /* ── 2) 귀환 주문서 0.1초 즉시 자동 사용 + 무손실 부활 안전망 (#84655~#84688 · 2949) ── */
  function v5644ReturnScrollTick(dt) {
    try {
      if (!save || !state.playing || state.view !== 'battle' || !karinaUnit || !karinaUnit.alive || !karinaUnit.comp) return;
      if (state.map === 'duel_arena' || state.fadeActive || mapSwitching) return;
      if (state.autoReturnActive) { state.v5644RetT = 0; return; }
      const c = karinaUnit.comp;
      const hpPct = karinaUnit.hp / Math.max(1, c.hpMax);
      const potTotal = (save.pots.red || 0) + (save.pots.hi || 0);
      const danger = (potTotal <= 0 && hpPct <= 0.35) || hpPct <= 0.22;
      if (!danger) { state.v5644RetT = 0; return; }
      if ((save.returnScrolls || 0) < 1) return;
      if (safeZoneAtWorld(karinaUnit.x, karinaUnit.z)) return;
      state.v5644RetT = (state.v5644RetT || 0) + (Number(dt) || 0);
      if (state.v5644RetT < 0.1) return;          /* 0.1초 즉시 자동 사용 */
      state.v5644RetT = 0;
      save.returnScrolls -= 1;
      let uu = null; try { const vv = bgVFromZ(karinaUnit.z); if (vv != null && state.island.bg && state.island.bg.kx) uu = worldToBgU(karinaUnit.x); } catch (e0) {}
      const t = v5613NearestTownReturn(state.map, uu);
      const from = { map: state.map, zone: (state.zoneDef && state.zoneDef.id) || null, x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), hpPct: +hpPct.toFixed(3), pots: potTotal };
      state.v5644NoLossGuardUntil = Date.now() + 8000;   /* 귀환 중/길막힘 사망 무손실 안전망 창 */
      state.v5644ScrollUse = { at: Date.now(), left: save.returnScrolls, town: t.zoneId, toMap: t.map, reason: (potTotal <= 0 ? 'potion_empty' : 'hp_low'), from: from, placed: null };
      try { state.v5625Travel = null; state.manualDest = null; state.manualT = 0; } catch (e1) {}
      try { toast('귀환 주문서 자동 사용 — ' + t.name + '으로 즉시 귀환 (남은 ' + save.returnScrolls + '장)', 'gold'); } catch (e2) {}
      const finish = function () {
        try { v5613HealPartyFull(); } catch (e3) {}
        try { state.v5644ScrollUse.placed = v5613PlacePartyAtTown(t); } catch (e4) {}
        try { saveNow(); updateHud(); updateMiniStatus(); } catch (e5) {}
      };
      if (state.map === t.map) finish();
      else {
        try { fadeZoneSwitch(function () { return switchMap(t.map, { force: true, townReturn: t }).then(function (ok) { finish(); return ok; }); }, { to: t.map, reason: 'return_scroll' }); }
        catch (e6) { try { Promise.resolve(switchMap(t.map, { force: true, townReturn: t })).then(finish).catch(finish); } catch (e7) { finish(); } }
      }
    } catch (e) {}
  }
  /* 무손실 부활 안전망 — 귀환 주문서 사용 직후·자동 귀환 중·스핀/끼임 직후 리더 사망 시 경험치 -10% 생략 */
  const _v5644OrigTownReturn = v5613TownReturnRespawn;
  v5613TownReturnRespawn = function (u) {
    try {
      if (u && u.isLeader && u.comp && state.v5644NoLossGuardUntil && Date.now() < state.v5644NoLossGuardUntil) {
        const mapKey = state.map;
        let uu = null; try { const vv = bgVFromZ(u.z); if (vv != null && state.island.bg && state.island.bg.kx) uu = worldToBgU(u.x); } catch (e0) {}
        const t = v5613NearestTownReturn(mapKey, uu);
        const expBefore = u.comp.exp;
        try { v5613HealPartyFull(); } catch (e1) {}
        state.v5644NoLossRevive = { at: Date.now(), name: u.comp.name, map: mapKey, town: t.zoneId, expBefore: expBefore, expAfter: u.comp.exp, lumenBefore: save.lumen, lumenAfter: save.lumen, lossless: true, guardMsLeft: state.v5644NoLossGuardUntil - Date.now() };
        try { state.lastDownToast = u.comp.name + ' — 무손실 부활 (귀환·길막힘 안전망 · 경험치·재화 손실 0)'; toast(state.lastDownToast, 'teal'); } catch (e2) {}
        const finish = function () { try { v5613PlacePartyAtTown(t); } catch (e3) {} try { saveNow(); updateHud(); } catch (e4) {} };
        if (state.map === t.map) finish();
        else { try { Promise.resolve(switchMap(t.map, { force: true, townReturn: t })).then(finish).catch(finish); } catch (e5) { finish(); } }
        return true;
      }
    } catch (e) {}
    return _v5644OrigTownReturn.apply(this, arguments);
  };
  const _v5644OrigDownAlly = downAlly;
  downAlly = function (u) {
    try {
      if (u && u.isLeader && (state.autoReturnActive || (state.v5644ScrollUse && Date.now() - state.v5644ScrollUse.at < 15000) || (state.lastNavSpin && Date.now() - state.lastNavSpin.at < 5000) || (u._nav && (u._nav.stuck || 0) >= 2))) {
        state.v5644NoLossGuardUntil = Math.max(state.v5644NoLossGuardUntil || 0, Date.now() + 5000);
      }
    } catch (e) {}
    return _v5644OrigDownAlly.apply(this, arguments);
  };

  /* ── 3) 퀘스트 자사 여정 바 + 토벌 미션·보상 (#84864~#84883 · #85114 · #85122 · #85130) ── */
  const JR = { items: [], loaded: false, loading: null, lastSig: '', acc: 0 };
  function jrLoad() {
    if (JR.loaded) return Promise.resolve(JR.items);
    if (JR.loading) return JR.loading;
    JR.loading = fetch(V5644.RUMOR_URL).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { JR.items = (j && j.rumors) || []; JR.loaded = true; return JR.items; }).catch(function () { JR.loaded = true; JR.items = []; return JR.items; });
    return JR.loading;
  }
  function jrMyLv() { try { const c = compById('karina'); return (c && c.lv) || 1; } catch (e) { return 1; } }
  function jrActive() { if (!save) return null; return (save.v5644Journey && typeof save.v5644Journey === 'object') ? save.v5644Journey : null; }
  function jrGoalFor(it) { if (it.isBossRumor) return 1; const mn = (it.recommendedLvMeta && it.recommendedLvMeta.min != null) ? it.recommendedLvMeta.min : 1; return Math.max(30, Math.min(60, 30 + Math.round(mn * 2.5))); }
  function jrPickNext() {
    if (!save || !JR.items.length) return jrActive();
    const lv = jrMyLv(), curMap = state.map;
    const all = JR.items.filter(function (x) { return x && x.zoneId; });
    const hunt = all.filter(function (x) { return !x.isBossRumor; });
    const base = hunt.length ? hunt : all;
    const inRange = base.filter(function (x) { const m = x.recommendedLvMeta || {}; return (m.min == null || m.min <= lv + 5) && (m.max == null || m.max >= lv - 5); });
    const sameMap = inRange.filter(function (x) { return (x.mapKey || zoneMapOf(x.zoneId)) === curMap; });
    const pool = sameMap.length ? sameMap : (inRange.length ? inRange : base);
    const used = {}; ((save.v5644JourneyUsed) || []).slice(-4).forEach(function (id) { used[id] = 1; });
    const fresh = pool.filter(function (x) { return !used[x.id]; });
    const src = fresh.length ? fresh : pool;
    const it = src[Math.floor(Math.random() * src.length)]; if (!it) return null;
    const goal = jrGoalFor(it);
    const reward = it.isBossRumor ? 3000 : Math.round(goal * 30);
    const j = { id: it.id, title: it.title, zoneId: it.zoneId, zoneName: it.zoneName, mapKey: it.mapKey || zoneMapOf(it.zoneId), category: it.category || '여정', isBoss: !!it.isBossRumor, kind: it.isBossRumor ? 'boss' : 'hunt', goal: goal, cur: 0, done: false, claimed: false, reward: reward, setAt: Date.now() };
    save.v5644Journey = j;
    if (!Array.isArray(save.v5644JourneyUsed)) save.v5644JourneyUsed = [];
    save.v5644JourneyUsed.push(it.id); if (save.v5644JourneyUsed.length > 12) save.v5644JourneyUsed.shift();
    state.lastJourneyPick = { at: Date.now(), id: j.id, title: j.title, zoneId: j.zoneId, goal: goal, reward: reward };
    return j;
  }
  function jrEnsure(force) {
    let j = jrActive();
    if (!j || j.claimed) { j = jrPickNext(); if (j) { try { saveNow(); } catch (e) {} } }
    return j;
  }
  function v5644JourneyOnKill(e, killer) {
    if (!e || e.dying || !save) return;
    const j = jrActive(); if (!j || j.done || j.claimed) return;
    if (j.mapKey && state.map !== j.mapKey) return;
    let zid = null; try { const z = zoneAtWorld(e.x, e.z); zid = z ? z.id : null; } catch (err) {}
    if (!zid) { try { zid = (state.zoneDef && state.zoneDef.id) || null; } catch (err2) {} }
    const E = e.enemyDef || {};
    if (j.kind === 'boss') {
      if (!(E.boss || E.midBoss || E.contBoss || E.elite || e.contBoss)) return;
      if (j.zoneId && zid && zid !== j.zoneId) return;
    } else {
      if (E.boss || E.midBoss || E.contBoss || e.contBoss) return;
      if (!j.zoneId || !zid || zid !== j.zoneId) return;
    }
    j.cur = Math.min(j.goal, (j.cur || 0) + 1);
    j.touchedAt = Date.now();
    state.lastJourneyKill = { at: Date.now(), id: j.id, cur: j.cur, goal: j.goal, kind: e.variant || e.kind, zone: zid };
    if (j.cur >= j.goal) {
      j.done = true; j.doneAt = Date.now();
      try { saveNow(); } catch (e3) {}
      try { toast('여정 완료 — ' + j.title + ' · [보상 받기] (루멘 +' + j.reward.toLocaleString('en-US') + ')', 'gold'); } catch (e4) {}
      renderJourneyBar(true);
    }
  }
  const _v5644OrigKillEnemy = killEnemy;
  killEnemy = function (e, killer) {
    try { v5644JourneyOnKill(e, killer); } catch (eJ) {}
    return _v5644OrigKillEnemy.apply(this, arguments);
  };
  function jrClaim() {
    const j = jrActive(); if (!j || !j.done || j.claimed) return null;
    j.claimed = true; j.claimedAt = Date.now();
    save.lumen = (save.lumen || 0) + (j.reward || 0);
    state.lastJourneyClaim = { at: Date.now(), id: j.id, title: j.title, reward: j.reward || 0, lumen: save.lumen };
    try { toast('여정 보상 수령 — ' + j.title + ' · 루멘 +' + (j.reward || 0).toLocaleString('en-US'), 'gold'); } catch (e) {}
    jrPickNext();
    try { saveNow(); updateHud(); } catch (e2) {}
    renderJourneyBar(true);
    return state.lastJourneyClaim;
  }
  function jrTapMain() {
    const j = jrEnsure(); if (!j) return null;
    if (j.done) return jrClaim();
    const mapKey = j.mapKey || zoneMapOf(j.zoneId);
    try { if (typeof v5637MarkUserTravel === 'function') v5637MarkUserTravel('journey_bar'); } catch (e0) {}
    if (mapKey && state.map !== mapKey) {
      const r = (typeof startAutoTravel === 'function') ? startAutoTravel({ zoneId: j.zoneId, mapKey: mapKey, label: j.zoneName }) : null;
      state.lastJourneyTap = { at: Date.now(), action: 'auto_travel', zoneId: j.zoneId, mapKey: mapKey, ok: !!(r && r.ok), title: j.title };
      return state.lastJourneyTap;
    }
    if (state.v5625Travel && state.v5625Travel.active && state.v5625Travel.zoneId === j.zoneId) {
      try { toast('여정 이동 중 — ' + j.zoneName, 'teal'); } catch (e1) {}
      state.lastJourneyTap = { at: Date.now(), action: 'already_traveling', zoneId: j.zoneId, ok: true, title: j.title };
      return state.lastJourneyTap;
    }
    const r2 = v5625TravelToZone(j.zoneId, 'fight', j.zoneName);
    state.lastJourneyTap = { at: Date.now(), action: 'travel', zoneId: j.zoneId, ok: !!(r2 && r2.ok), res: r2, title: j.title };
    return state.lastJourneyTap;
  }
  function renderJourneyBar(force) {
    const bar = document.getElementById('journeyBar'); if (!bar) return;
    const j = jrActive();
    const txt = document.getElementById('journeyBarTxt'), num = document.getElementById('journeyBarNum'), fill = document.getElementById('journeyBarFill');
    const dockBtn = document.getElementById('btnRumor');
    if (!j) { if (txt) txt.textContent = '여정 불러오는 중…'; if (num) num.textContent = ''; bar.classList.remove('done'); if (dockBtn) dockBtn.classList.remove('jb-pulse'); return; }
    const done = !!j.done;
    const sig = j.id + '|' + j.cur + '|' + j.goal + '|' + (done ? 1 : 0) + '|' + (j.claimed ? 1 : 0) + '|' + state.map;
    if (!force && sig === JR.lastSig) return; JR.lastSig = sig;
    bar.classList.toggle('done', done);
    if (txt) txt.textContent = done ? ('여정 완료 · 보상 받기') : (j.title || j.zoneName || '여정');
    if (num) num.textContent = done ? ('+' + (j.reward || 0)) : ((j.cur || 0) + '/' + j.goal);
    if (fill) fill.style.width = Math.max(0, Math.min(100, done ? 100 : ((j.cur || 0) / Math.max(1, j.goal) * 100))) + '%';
    if (dockBtn) dockBtn.classList.toggle('jb-pulse', done);
    state.journeyBar = { id: j.id, title: j.title, zoneId: j.zoneId, kind: j.kind, cur: j.cur, goal: j.goal, done: done, reward: j.reward, text: (txt && txt.textContent) || '', num: (num && num.textContent) || '', width: (fill && fill.style.width) || '', dockPulse: !!(dockBtn && dockBtn.classList.contains('jb-pulse')) };
  }
  try {
    const mb = document.getElementById('journeyBarMain');
    if (mb) mb.addEventListener('click', function (e) { try { e.preventDefault(); e.stopPropagation(); jrTapMain(); } catch (err) {} });
    const gb = document.getElementById('journeyBarGear');
    if (gb) gb.addEventListener('click', function (e) {
      try { e.preventDefault(); e.stopPropagation(); const A = window.__JIU3D__; if (A && A.v5638 && A.v5638.openRumor) A.v5638.openRumor(); else { const b = document.getElementById('btnRumor'); if (b) b.click(); } state.lastJourneyGear = Date.now(); } catch (err) {}
    });
  } catch (eB) {}

  window.v5644Tick = function (dt, t) {
    v5644RecallTick(dt);
    v5644ReturnScrollTick(dt);
    JR.acc += (Number(dt) || 0);
    if (JR.acc >= 0.25) {
      JR.acc = 0;
      try {
        if (!JR.loaded) jrLoad().then(function () { jrEnsure(); renderJourneyBar(true); });
        else { jrEnsure(); renderJourneyBar(); }
      } catch (e) {}
    }
  };

  /* ── 4) 검증 API ── */
  function v5644AttachApi() {
    try {
      const A = window.__JIU3D__; if (!A) return;
      A.v5644 = {
        version: V5644.VER,
        info: function () { return { title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, errors: (window.__errors || []).length, maskVer: Object.fromEntries(Object.keys(MASK_SRC).map(function (k) { return [k, MASK_SRC[k].ver]; })), gradeMoveSpd: Object.assign({}, GRADE_MOVE_SPD), formSlots: FORM_SLOTS.map(function (x) { return x.slice(); }), catchDist: V5644.CATCH_DIST, recallDist: V5644.RECALL_DIST, recallIsoSec: V5644.RECALL_ISO_SEC, lumenMapMul: V5644.LUMEN_MAP_MUL }; },
        nav: function () { return { cost: !!NAV_COST, hard: NAV_HARD ? NAV_HARD.reduce(function (a, b) { return a + b; }, 0) : 0, clr: !!NAV_CLR, islandCost: state._navIslandCost || null, spinN: state.navSpinGuards || 0, lastSpin: state.lastNavSpin || null, astar: navStats.astar, lastPathLen: navStats.lastPathLen, lastPathMs: navStats.lastPathMs, open: NAV_OPEN ? NAV_OPEN.reduce(function (a, b) { return a + b; }, 0) : 0 }; },
        navPath: function (x0, z0, x1, z1) { const p = navFindPath(Number(x0), Number(z0), Number(x1), Number(z1), UNIT_COL_R); return { len: p ? p.length : 0, path: p ? p.map(function (q) { return [+q.x.toFixed(2), +q.z.toFixed(2)]; }) : null, ms: navStats.lastPathMs }; },
        segClear: function (ax, az, bx, bz) { return navSegClear(Number(ax), Number(az), Number(bx), Number(bz), UNIT_COL_R); },
        recalls: function () { return { n: state.v5644Recalls || 0, last: state.lastRecall || null }; },
        recallTest: function () { return state.lastRecall || null; },
        scroll: function () { return { last: state.v5644ScrollUse || null, retT: +(state.v5644RetT || 0).toFixed(3), left: save ? save.returnScrolls : null }; },
        noLoss: function () { return { last: state.v5644NoLossRevive || null, guardUntil: state.v5644NoLossGuardUntil || 0, active: !!(state.v5644NoLossGuardUntil && Date.now() < state.v5644NoLossGuardUntil) }; },
        bonus: function () { return { last: state.lastBonusSkill || null, n: state.v5644BonusN || 0 }; },
        bonusForce: function (cid) { const c = compById(cid); return v5644BonusSkill(c, 'api'); },
        toggle: function (cid, sid, on) { return window.v5635SkillAuto(cid, sid === undefined ? 'main' : sid, on === undefined ? null : !!on); },
        skillAuto: function (cid) { const c = compById(cid); if (!c) return null; const cf = skillCfgOf(c); return { cid: c.id, order: cf.order.slice(), on: Object.assign({}, cf.on), last: state.lastSkillAuto || null, lastTap: state.lastSkillTap || null, lastSwipe: state.lastSkillSwipe || null }; },
        skillDom: function (grid) { const g = document.querySelector(grid || '#msSkillGrid'); if (!g) return []; return Array.from(g.querySelectorAll('.ms-q')).map(function (el) { return { q: el.getAttribute('data-q'), auto: el.getAttribute('data-auto'), cls: el.className, text: (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 20), offBadge: !!el.querySelector('.ms-qoff') }; }); },
        journey: function () { return { active: jrActive(), items: JR.items.length, loaded: JR.loaded, bar: state.journeyBar || null, lastPick: state.lastJourneyPick || null, lastKill: state.lastJourneyKill || null, lastClaim: state.lastJourneyClaim || null, lastTap: state.lastJourneyTap || null }; },
        jrTap: function () { return jrTapMain(); },
        jrClaim: function () { return jrClaim(); },
        jrSet: function (patch) { let j = jrActive(); if (!j) j = { id: 'test', title: '테스트 여정', zoneId: null, zoneName: '', mapKey: state.map, kind: 'hunt', goal: 30, cur: 0, done: false, claimed: false, reward: 900 }; if (patch && typeof patch === 'object') Object.assign(j, patch); save.v5644Journey = j; renderJourneyBar(true); return j; },
        jrSimKill: function (n) { const j = jrActive(); if (!j) return null; for (let i = 0; i < (n || 1); i++) { j.cur = Math.min(j.goal, (j.cur || 0) + 1); } if (j.cur >= j.goal) { j.done = true; j.doneAt = Date.now(); } renderJourneyBar(true); return j; },
        jrReload: function () { JR.loaded = false; JR.loading = null; JR.lastSig = ''; return jrLoad().then(function () { jrEnsure(true); renderJourneyBar(true); return jrActive(); }); },
        journeyBarDom: function () { const bar = document.getElementById('journeyBar'); if (!bar) return null; const r = bar.getBoundingClientRect(); const mm = document.getElementById('minimapWrap'); const mr = mm ? mm.getBoundingClientRect() : null; return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), aboveMinimap: !!(mr && r.bottom <= mr.top + 2), gap: mr ? Math.round(mr.top - r.bottom) : null, done: bar.classList.contains('done'), text: (document.getElementById('journeyBarTxt') || {}).textContent || null, num: (document.getElementById('journeyBarNum') || {}).textContent || null, fill: (document.getElementById('journeyBarFill') || {}).style ? document.getElementById('journeyBarFill').style.width : null, gear: !!document.getElementById('journeyBarGear'), dockPulse: !!(document.getElementById('btnRumor') && document.getElementById('btnRumor').classList.contains('jb-pulse')) }; },
        basicFlip: function (kind, x, z, scale) { return v5644BasicFlip(kind || 'basic_slash', Number(x) || 0, Number(z) || 0, { scale: Number(scale) || 1 }); },
        enemyMagic: function (kind, x, z, radius) { return v5644EnemyMagicFlip({ kind: kind || 'orc' }, Number(x) || 0, Number(z) || 0, Number(radius) || 1.6); },
        lastBa: function () { return state.lastBaFlip || null; },
        lastMagic: function () { return { magic: state.lastMagicFlip || null, enemy: state.lastEnemyMagicFlip || null }; },
        lastGolden: function () { return state.lastGoldenWave || null; },
        percept: function () { return { last: state.lastV5644Percept || null }; },
        toastVsAppeal: function () { const b = document.getElementById('banner'), a = document.getElementById('appealBar'); if (!b) return null; const br = b.getBoundingClientRect(), ar = a && !a.hidden ? a.getBoundingClientRect() : null; return { bodyAppeal: document.body.classList.contains('v5644-appeal-open'), bannerTop: Math.round(br.top), bannerBottom: Math.round(br.bottom), appealTop: ar ? Math.round(ar.top) : null, overlap: !!(ar && br.bottom > ar.top && br.top < ar.bottom), bannerClass: b.className }; },
      };
    } catch (e) { try { window.__errors && window.__errors.push('v5644api:' + (e && e.message)); } catch (e2) {} }
  }
  setTimeout(v5644AttachApi, 0);
  setTimeout(v5644AttachApi, 1200);
})();
"""
rep('module.v5644', "\nboot();\n})();\n</script>", MODULE + "\nboot();\n})();\n</script>")

io.open(P, 'w', encoding='utf-8').write(s)
print('OK', len(LOG), LOG)
json.dump(LOG, open(os.path.dirname(os.path.abspath(__file__)) + '/patch_v5644_c.json', 'w'), ensure_ascii=False, indent=1)
