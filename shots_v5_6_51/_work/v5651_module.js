
/* ═════════════ v5.6.51 통합 모듈 — P0 납치 금지 · 리더 스핀 완치 · 전방 교전 · 팔로워 도로 안쪽 · 스폰 마진 · EXP×5 · 최소 레벨 잠금 · 발도장 · GCD 1.0초 · 그래픽 품질 4단 · 5속성 3D 정령 ═════════════ */
/* 2027-01-02 v5.6.51 · 0 크레딧 · Tripo 0 · images 0 · 이 블록 주석은 // 만 사용한다 (중첩 블록 주석 금지). */
(function () {
  'use strict';
  if (window.__JIU_V5651__) return;

  var V5651 = {
    VER: 'v5.6.51',
    GCD_SEC: 1.0,
    MAP_MIN_LV: { island: 1, bridge: 10, highway: 10, catacomb: 20, silver_citadel: 20, spider_b1: 26, spider_b2: 26, cherry_path: 30, fairy_forest: 30, winter_field: 40, boss_island: 1, boss_catacomb: 20, duel_arena: 1 },
    GFX: {
      'sleep':    { key: 'sleep',    ko: '절전(1K)',   dpr: 1.0, fpsCap: 30, shadow: false, shadowSize: 0,    aa: false, particles: 0.5, lite: true },
      'standard': { key: 'standard', ko: '표준(2.5K)', dpr: 1.5, fpsCap: 60, shadow: true,  shadowSize: 512,  aa: true,  particles: 1.0, lite: false },
      'high':     { key: 'high',     ko: '최고(4K)',   dpr: 2.0, fpsCap: 60, shadow: true,  shadowSize: 2048, aa: true,  particles: 1.0, lite: false }
    },
    TIER_RANK: { common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4, unique: 5 },
    SURVIVAL_IDS: { sea_grace_ray: 1 }
  };
  window.JIU_V5651_CONFIG = V5651;

  function v5651Lv() { try { var c = (typeof compById === 'function') ? compById('karina') : null; return (c && c.lv) || 1; } catch (e) { return 1; } }
  function v5651MapName(k) { try { var m = (typeof MAP_DEFS !== 'undefined') ? MAP_DEFS[k] : null; return m ? ((m.idx ? m.idx + ' ' : '') + m.name) : (k || ''); } catch (e) { return k || ''; } }

  // ── 1) 지역 최소 레벨 잠금 (#90059) ───────────────────────────────
  function v5651LockInfo(mapKey, lv) {
    var need = V5651.MAP_MIN_LV[mapKey];
    if (need == null) return { mapKey: mapKey, need: null, lv: lv != null ? lv : v5651Lv(), locked: false };
    var have = (lv != null) ? lv : v5651Lv();
    return { mapKey: mapKey, name: v5651MapName(mapKey), need: need, lv: have, locked: have < need };
  }
  function v5651CanEnter(mapKey, opts) {
    var li = v5651LockInfo(mapKey);
    if (!li.locked) return true;
    state.lastV5651Lock = { at: Date.now(), mapKey: mapKey, need: li.need, lv: li.lv, reason: (opts && opts.reason) || 'travel' };
    try { toast('🔒 ' + li.name + ' — Lv.' + li.need + ' 필요 (현재 Lv.' + li.lv + ')', ''); } catch (e) {}
    return false;
  }
  window.v5651LockInfo = v5651LockInfo;
  window.v5651CanEnter = v5651CanEnter;

  // ── 2) 방문 지역(발도장) 해금 (#90067) ────────────────────────────
  function v5651VisInit() {
    if (!save) return;
    if (!save.visitedMaps || typeof save.visitedMaps !== 'object' || Array.isArray(save.visitedMaps)) save.visitedMaps = {};
    if (!save.visitedZones || typeof save.visitedZones !== 'object' || Array.isArray(save.visitedZones)) save.visitedZones = {};
  }
  function v5651MarkVisited(reason) {
    try {
      if (!save || !state) return false;
      v5651VisInit();
      var mk = state.map, ch = false;
      if (mk && mk !== 'duel_arena') { if (!save.visitedMaps[mk]) { save.visitedMaps[mk] = Date.now(); ch = true; state.v5651LastVisited = { at: Date.now(), map: mk, reason: reason || 'apply' }; } }
      var z = state.zoneDef;
      if (mk && z && z.id) { if (!save.visitedZones[z.id]) { save.visitedZones[z.id] = Date.now(); ch = true; } }
      if (ch) { try { saveNow(); } catch (e0) {} }
      return ch;
    } catch (e) { return false; }
  }
  function v5651IsVisitedMap(mapKey) { try { v5651VisInit(); if (!mapKey || mapKey === state.map) return true; return !!save.visitedMaps[mapKey]; } catch (e) { return false; } }
  function v5651IsVisitedZone(zoneId, mapKey) {
    try {
      v5651VisInit();
      var mk = mapKey || (typeof zoneMapOf === 'function' ? zoneMapOf(zoneId) : null);
      if (!mk || mk === state.map) return true;
      if (save.visitedZones && save.visitedZones[zoneId]) return true;
      if (save.visitedZones && save.visitedZones[mk + ':' + zoneId]) return true;
      return !!save.visitedMaps[mk];
    } catch (e) { return false; }
  }
  function v5651TeleBlock(mapKey, zoneId, opts) {
    // 레벨 잠금 → 미방문(발도장) 차단 순
    if (!v5651CanEnter(mapKey, { reason: 'teleport' })) return { ok: false, reason: 'level_locked', mapKey: mapKey, need: (V5651.MAP_MIN_LV[mapKey] || 1) };
    if (!v5651IsVisitedMap(mapKey) || (zoneId && !v5651IsVisitedZone(zoneId, mapKey))) {
      state.lastV5651Unvisited = { at: Date.now(), mapKey: mapKey, zoneId: zoneId || null, name: v5651MapName(mapKey) };
      try { toast('🔒 미방문 — ' + v5651MapName(mapKey) + ' 은(는) 직접 걸어가 본 지역만 순간이동할 수 있습니다', ''); } catch (e) {}
      return { ok: false, reason: 'unvisited', mapKey: mapKey, zoneId: zoneId || null };
    }
    return null;
  }
  window.v5651IsVisitedMap = v5651IsVisitedMap;
  window.v5651IsVisitedZone = v5651IsVisitedZone;

  // ── 3) 스폰 마진 (walk=0 물가/절벽 가장자리 금지 · #3042) ─────────────
  function v5651NearBlocked(x, z) {
    try {
      if (!ISLAND_MASK_ROWS || maskMapKey !== state.map) return false;
      if (islandMaskValueAt(x, z) !== 1) return true;
      // v5.6.51: 스폰 반경 0.55wu 이내에 walk=0(물가·절벽·벽) 이 있으면 금지
      if (islandMaskBlocked(x, z, 0.55)) return true;
      return false;
    } catch (e) { return false; }
  }
  window.v5651NearBlocked = v5651NearBlocked;

  // ── 4) 스핀 가드 + 로컬 경로 (P0 리더 빙글빙글) ──────────────────────
  function v5651LocalPath(x0, z0, x1, z1, r) {
    try {
      if (!NAV_READY || !NAV_OPEN || typeof v5650AStar !== 'function') return null;
      var s0 = navCellOf(x0, z0), g0 = navCellOf(x1, z1); if (!s0 || !g0) return null;
      var nw = NAV_W;
      var s = NAV_OPEN[s0.j * nw + s0.i] ? s0 : (navNearestOpen(s0.i, s0.j, 10) || s0);
      var g = NAV_OPEN[g0.j * nw + g0.i] ? g0 : (navNearestOpen(g0.i, g0.j, 10) || g0);
      var sIdx = s.j * nw + s.i, gIdx = g.j * nw + g.i;
      if (!NAV_OPEN[sIdx] || !NAV_OPEN[gIdx]) return null;
      if (sIdx === gIdx) return [{ x: x0, z: z0 }, { x: x1, z: z1 }];
      var cells = v5650AStar(sIdx, gIdx, false, 20000);
      if (!cells || !cells.length) return null;
      var wpt = function (k) { var ci = k % nw, cj = (k - ci) / nw; var w = navWorldOf(ci, cj); return { x: w.x, z: w.z }; };
      var pts = cells.map(wpt); pts[0] = { x: x0, z: z0 }; pts[pts.length - 1] = { x: x1, z: z1 };
      if (typeof v5650PullFast === 'function') pts = v5650PullFast(pts, r || UNIT_COL_R, false, 24);
      if (pts && pts.length >= 2) { state.v5651LocalPaths = (state.v5651LocalPaths || 0) + 1; return pts; }
      return null;
    } catch (e) { return null; }
  }
  window.v5651LocalPath = v5651LocalPath;

  function v5651SpinArm(u, why) {
    if (!u) return false;
    u._v51LockT = 0.7; u._v51LockN = (u._v51LockN || 0) + 1;
    state.v5651SpinLocks = (state.v5651SpinLocks || 0) + 1;
    state.lastV5651SpinLock = { at: Date.now(), why: why || 'spin', who: (u.comp && u.comp.name) || u.kind || 'u', x: +u.x.toFixed(2), z: +u.z.toFixed(2), target: u.target ? (u.target.variant || u.target.kind) : null };
    try { var ns = navState(u); ns.path = null; ns.t = 0; ns.idx = 1; ns.force = true; } catch (e) {}
    return true;
  }
  // 0.5초 창 — 누적 회전 > 230° 이고 변위 < 0.35wu 이면 «제자리 스핀» 으로 판정 → 강제 타겟 락온(0.7초 직진/즉시 공격)
  function v5651SpinTick(u, dt) {
    try {
      if (!u || !(dt > 0)) return false;
      var sp = u._v51Spin || (u._v51Spin = { t: 0, acc: 0, mv: 0, yaw: u.yaw, x: u.x, z: u.z });
      var da = u.yaw - sp.yaw; while (da > Math.PI) da -= Math.PI * 2; while (da < -Math.PI) da += Math.PI * 2;
      sp.acc += Math.abs(da); sp.yaw = u.yaw;
      sp.mv += Math.hypot(u.x - sp.x, u.z - sp.z); sp.x = u.x; sp.z = u.z;
      sp.t += dt;
      if (sp.t < 0.5) return false;
      var hit = (sp.acc > 4.0 && sp.mv < 0.35);
      sp.t = 0; sp.acc = 0; sp.mv = 0;
      if (hit) return v5651SpinArm(u, 'spinTick');
      return false;
    } catch (e) { return false; }
  }
  window.v5651SpinTick = v5651SpinTick;
  window.v5651SpinArm = v5651SpinArm;

  // ── 5) GCD 1.0초 + 등급 우선순위 큐 (#89416 · #89421 · #89426) ──────────
  function v5651SkillRank(d, c) {
    var id = d && d.id;
    var out = { rank: 0, tier: 'common', survival: false };
    if (!id) return out;
    if (V5651.SURVIVAL_IDS[id]) out.survival = true;
    if (id === 'main') { out.rank = 0; out.tier = 'common'; return out; }
    try {
      var kb = (typeof V5631_BY_ID !== 'undefined') ? V5631_BY_ID[id] : null;
      if (kb && kb.tier) { out.tier = kb.tier; out.rank = V5651.TIER_RANK[kb.tier] != null ? V5651.TIER_RANK[kb.tier] : 0; }
      else if (typeof HERO_ACTIVE_SKILLS !== 'undefined' && HERO_ACTIVE_SKILLS[id]) {
        var hs = HERO_ACTIVE_SKILLS[id];
        out.tier = hs.unique ? 'unique' : 'rare'; out.rank = V5651.TIER_RANK[out.tier];
      } else if (typeof KS !== 'undefined' && KS && KS.getSkill) {
        var kd = KS.getSkill(id);
        if (kd && kd.grade) { out.tier = kd.grade; out.rank = V5651.TIER_RANK[kd.grade] != null ? V5651.TIER_RANK[kd.grade] : 0; }
      }
    } catch (e) {}
    if (/grace|heal|revive|salvation/i.test(String(id))) out.survival = true;
    return out;
  }
  window.v5651SkillRank = v5651SkillRank;

  // ── 6) 그래픽 품질 4단 (자동 / 절전 1K / 표준 2.5K / 최고 4K) ─────────────
  function v5651IsMobile() {
    try {
      var ua = String(navigator.userAgent || '');
      if (/Android|iPhone|iPad|iPod|Mobile|Fold/i.test(ua)) return true;
      if (navigator.maxTouchPoints > 1 && Math.min(screen.width || 9999, screen.height || 9999) < 900) return true;
    } catch (e) {}
    return false;
  }
  function v5651GfxChoice() { try { var q = save && save.gfxQual; return (q === 'sleep' || q === 'standard' || q === 'high' || q === 'auto') ? q : 'auto'; } catch (e) { return 'auto'; } }
  function v5651ResolveGfx(choice) {
    var ch = choice || v5651GfxChoice();
    if (ch === 'auto') ch = v5651IsMobile() ? 'standard' : 'high';
    var cfg = V5651.GFX[ch] || V5651.GFX.standard;
    return Object.assign({ choice: choice || v5651GfxChoice(), resolved: ch }, cfg);
  }
  function v5651ApplyGfxQual(silent) {
    try {
      var r = v5651ResolveGfx();
      state.v5651Gfx = r;
      state.v5651FpsCap = r.fpsCap;
      try { if (typeof JIU_ENV_ALIVE !== 'undefined' && JIU_ENV_ALIVE.configure) JIU_ENV_ALIVE.configure({ dprCap: 1.0 }); } catch (eEnv51) {}   /* v5.6.51 ROI③: env_alive 오버레이 dpr 1.25→1.0 */
    if (typeof renderer !== 'undefined' && renderer) {
        state.dprCap = r.dpr;
        var _d = Math.min(window.devicePixelRatio || 1, r.dpr);
        if (r.key === 'sleep') _d = Math.min(1, _d);
        state.dpr = _d;
        try { renderer.setPixelRatio(state.dpr); renderer.setSize(innerWidth, innerHeight, false); } catch (eR) {}
        try { renderer.shadowMap.enabled = !!r.shadow; renderer.shadowMap.type = (r.key === 'high') ? THREE.PCFSoftShadowMap : THREE.PCFShadowMap; } catch (eS) {}
      }
      try {
        if (typeof keyLight !== 'undefined' && keyLight) {
          keyLight.castShadow = !!r.shadow;
          if (r.shadow) {
            var sz = r.shadowSize || 1024;
            if (keyLight.shadow.mapSize.x !== sz) {
              keyLight.shadow.mapSize.set(sz, sz);
              if (keyLight.shadow.map) { try { keyLight.shadow.map.dispose(); } catch (eD) {} keyLight.shadow.map = null; }
            }
          }
        }
      } catch (eK) {}
      // 파티클 축소(절전) — state.lite 소비처 전부 절반
      state.lite = !!r.lite || !!(save && save.lite);
      try { if (typeof motes !== 'undefined' && motes) motes.visible = !state.lite; } catch (eM) {}
      try { if (typeof scene !== 'undefined' && scene) scene.traverse(function (o) { if (o && o.material) { var ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(function (m) { if (m) m.needsUpdate = true; }); } }); } catch (eT) {}
      try { if (typeof btnLite !== 'undefined' && btnLite) { btnLite.classList.toggle('on', !!state.lite); btnLite.setAttribute('aria-pressed', String(!!state.lite)); } } catch (eB) {}
      if (!silent) { try { toast('그래픽 품질 — ' + r.ko + ' · DPR ' + r.dpr + ' · ' + r.fpsCap + 'fps · 그림자 ' + (r.shadow ? 'ON(' + r.shadowSize + ')' : 'OFF') + ' · 파티클 ' + (r.lite ? '축소' : '표준'), 'teal'); } catch (eTo) {} }
      return r;
    } catch (e) { try { window.__errors && window.__errors.push('v5651gfx:' + (e && e.message)); } catch (e2) {} return null; }
  }
  window.v5651ApplyGfxQual = v5651ApplyGfxQual;
  window.__v5651NoAA = function () {
    // makeSafeRenderer 는 boot() 첫 줄(loadSave 이전)에서 호출 → localStorage 를 직접 읽어 절전(1K) 설정이면 no-AA 컨텍스트로 시작
    try {
      var q = null;
      try { var raw = localStorage.getItem((typeof SAVE_KEY !== 'undefined') ? SAVE_KEY : 'jiu3d_v5_save'); if (raw) { var s = JSON.parse(raw); q = s && s.gfxQual; } } catch (e1) {}
      if (!q && save) q = save.gfxQual;
      return q === 'sleep';
    } catch (e) { return false; }
  };

  // ── 7) 검증·테스트 API ───────────────────────────────────────────
  function v5651Info() {
    try {
      return {
        ver: V5651.VER, title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
        errors: (window.__errors || []).length, map: state.map, lv: v5651Lv(),
        exp: (typeof EXP_TABLE_V5 !== 'undefined') ? { lv1to2: EXP_TABLE_V5[0], lv2to3: EXP_TABLE_V5[1], lv1to10: EXP_TABLE_V5.slice(0, 9).reduce(function (a, b) { return a + b; }, 0), lv15: EXP_TABLE_V5[14], lv16: EXP_TABLE_V5[15] } : null,
        gcdSec: V5651.GCD_SEC, lastGcdCast: state.lastGcdCast || null, casts: (state.v5651CastLog || []).slice(-8),
        spinLocks: state.v5651SpinLocks || 0, lastSpinLock: state.lastV5651SpinLock || null, localPaths: state.v5651LocalPaths || 0,
        locks: V5651.MAP_MIN_LV, lastLock: state.lastV5651Lock || null, lastUnvisited: state.lastV5651Unvisited || null,
        visitedMaps: (save && save.visitedMaps) ? Object.keys(save.visitedMaps) : [], visitedZones: (save && save.visitedZones) ? Object.keys(save.visitedZones) : [],
        gfx: state.v5651Gfx || v5651ResolveGfx(), gfxChoice: v5651GfxChoice(), fpsCap: state.v5651FpsCap || null,
        autoWarpBlocked: state.v5651AutoWarpBlocked || 0, lastAutoWarpBlock: state.lastV5651AutoWarpBlock || null,
        spirits: state.v5646Spirits ? state.v5646Spirits.map(function (s) { return { el: s.el, kind: s.unit ? s.unit.kind : null, alive: !!s.alive }; }) : [],
        perf: { frames: state.frames || 0, fps: state.fps ? +state.fps.toFixed(1) : null, dpr: state.dpr, dprCap: state.dprCap, fpsCap: state.v5651FpsCap || null, calls: (renderer && renderer.info && renderer.info.render) ? renderer.info.render.calls : null, tris: (renderer && renderer.info && renderer.info.render) ? renderer.info.render.triangles : null, visibleEnemies: enemies.filter(function (e) { return e && e.root && e.root.visible; }).length, enemies: enemies.length, mixers: (typeof JiuUal !== 'undefined' && JiuUal.count) ? JiuUal.count() : null },
        townRegen: state.lastTownRegen || null, autoReturn: (typeof v5629AutoReturnSnapshot === 'function') ? v5629AutoReturnSnapshot() : null
      };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  // 테스트 전용 — 애니메이션 프레임 없이 아군 공격 타이머(attackT→onAllyStrike)를 실제 규칙과 동일하게 진행
  function v5651SimAttackTimers(dt) {
    try {
      var list = (typeof partyUnits !== 'undefined' ? partyUnits : []).concat(state.summonUnits || []);
      for (var i = 0; i < list.length; i++) {
        var u = list[i]; if (!u || u.attackT == null) continue;
        if (u.attackT >= 0) {
          u.attackT += dt;
          var p = u.attackT / (u.attackDur || 0.54);
          var mc = (typeof motionClassOf === 'function') ? motionClassOf(u.kind) : 'melee';
          var th = (mc === 'mage') ? 0.42 : 0.38;
          if (!u.hitDone && p >= th) { u.hitDone = true; if (state.playing && state.view === 'battle') { try { if (u.isSummon) onSummonStrike(u); else if (u.comp) onAllyStrike(u); } catch (eH) {} } }
          if (p >= 1) { u.attackT = -1; if (u.slash) u.slash.visible = false; }
        }
      }
    } catch (e) {}
  }
  window.__JIU_V5651__ = {
    ver: V5651.VER,
    cfg: V5651, info: v5651Info,
    lockInfo: v5651LockInfo, canEnter: v5651CanEnter,
    roadAt: function (x, z) { try { if (!NAV_COST || !NAV_READY) return null; var c = navCellOf(x, z); if (!c) return null; return NAV_COST[c.j * NAV_W + c.i]; } catch (e) { return null; } },
    nearBlocked: v5651NearBlocked,
    isVisitedMap: v5651IsVisitedMap, isVisitedZone: v5651IsVisitedZone,
    gfx: {
      qualities: function () { return ['auto', 'sleep', 'standard', 'high'].map(function (q) { var r = v5651ResolveGfx(q); return { choice: q, resolved: r.resolved, ko: r.ko, dpr: r.dpr, fpsCap: r.fpsCap, shadow: r.shadow, shadowSize: r.shadowSize, aa: r.aa, lite: r.lite }; }); },
      set: function (q) { if (save) { save.gfxQual = q; v5651VisInit(); try { saveNow(); } catch (e) {} } var r = v5651ApplyGfxQual(); try { if (state.sheet === 'settings' && typeof renderSettingsSheet === 'function') renderSettingsSheet(); } catch (e2) {} return r; },
      apply: function () { return v5651ApplyGfxQual(true); },
      runtime: function () { try { return { dpr: +(state.dpr || 0).toFixed(2), dprCap: state.dprCap, fpsCap: state.v5651FpsCap || null, lite: !!state.lite, shadowMapEnabled: (typeof renderer !== 'undefined' && renderer && renderer.shadowMap) ? !!renderer.shadowMap.enabled : null, keyLightCastShadow: (typeof keyLight !== 'undefined' && keyLight) ? !!keyLight.castShadow : null, shadowSize: (typeof keyLight !== 'undefined' && keyLight && keyLight.shadow && keyLight.shadow.mapSize) ? keyLight.shadow.mapSize.x : null, glMode: (typeof window.__glMode !== 'undefined') ? window.__glMode : null, envDprCap: (function () { try { return (typeof JIU_ENV_ALIVE !== 'undefined' && JIU_ENV_ALIVE.info) ? (JIU_ENV_ALIVE.info().dpr || JIU_ENV_ALIVE.info().dprCap || null) : null; } catch (e) { return null; } })(), motes: (typeof motes !== 'undefined' && motes) ? !!motes.visible : null }; } catch (e) { return { error: String(e && e.message || e) }; } },
      current: function () { return state.v5651Gfx || v5651ResolveGfx(); }
    },
    spin: { locks: function () { return state.v5651SpinLocks || 0; }, last: function () { return state.lastV5651SpinLock || null; }, arm: window.v5651SpinArm, armLeader: function (sec) { try { if (!karinaUnit) return false; karinaUnit._v51LockT = (sec == null) ? 0.7 : Math.max(0, Number(sec)); karinaUnit._v51LockN = (karinaUnit._v51LockN || 0) + 1; return { lockT: karinaUnit._v51LockT }; } catch (e) { return false; } } },
    gcd: { sec: V5651.GCD_SEC, last: function () { return state.lastGcdCast || null; }, log: function () { return (state.v5651CastLog || []).slice(); }, rankOf: function (ids) { var out = {}; for (var i = 0; i < (ids || []).length; i++) { var id = ids[i]; var r = v5651SkillRank({ id: id }, null); out[id] = { rank: r.rank, tier: r.tier, surv: r.survival, kb: (typeof V5631_BY_ID !== 'undefined' && V5631_BY_ID[id]) ? (V5631_BY_ID[id].tier || null) : null, has: (typeof HERO_ACTIVE_SKILLS !== 'undefined' && !!HERO_ACTIVE_SKILLS[id]) }; } return out; } },
    // 테스트 전용 — 실제 게임 로직(updateBattle 등)을 고정 dt 로 동기 시뮬레이션
    sim: function (frames, dt) {
      dt = Number(dt) || 0.05; frames = Math.max(0, Math.floor(Number(frames) || 0));
      var t = (typeof performance !== 'undefined' ? performance.now() : Date.now()) / 1000;
      for (var i = 0; i < frames; i++) {
        state.gameT = (state.gameT || 0) + dt;
        try { if (state.view === 'battle') updateBattle(dt, t + i * dt); } catch (e1) { try { window.__errors && window.__errors.length < 60 && window.__errors.push('simBattle:' + (e1 && e1.message)); } catch (e1b) {} }
        try { v5651SimAttackTimers(dt); } catch (e1c) {}
        try { if (typeof window.v5644Tick === 'function') window.v5644Tick(dt, t); } catch (e2) {}
        try { if (typeof window.v5646Tick === 'function') window.v5646Tick(dt, t); } catch (e3) {}
        try { if (typeof autoReturnTick === 'function') autoReturnTick(dt); } catch (e4) {}
        try { if (typeof v5629PotionTick === 'function') v5629PotionTick(dt); } catch (e5) {}
        try { if (typeof autoTravelTick === 'function') autoTravelTick(dt); } catch (e6) {}
        try { if (typeof ccAutoTravelTick === 'function') ccAutoTravelTick(false, 'tick'); } catch (e7) {}
        try { if (typeof syncZoneState === 'function') syncZoneState(); } catch (e8) {}
      }
      return { gameT: +(state.gameT || 0).toFixed(2) };
    },
    freeze: function (on) { state.v5628Freeze = !!on; return !!state.v5628Freeze; },
    debugAddFollowers: function (n) { try { var ids = window.__JIU3D__.pickTestAddCompanions(n || 2); for (var i = 0; i < ids.length; i++) if ((save.party || []).indexOf(ids[i]) < 0) (save.party || (save.party = [])).push(ids[i]); try { rebuildParty(); } catch (e1) {} try { updateHud(); } catch (e2) {} return { ids: ids, party: (save.party || []).slice(), units: (typeof partyUnits !== 'undefined' ? partyUnits.length : 0) }; } catch (e) { return { error: String(e && e.message || e) }; } },
    ar: function () { try { return JSON.parse(JSON.stringify({ phase: (state.v5629Ar || {}).phase || 'idle', data: (state.v5629Ar || {}).data || null, cd: +(state.autoReturnCd || 0).toFixed(1), active: !!state.autoReturnActive, lastReq: (state.autoReturn && state.autoReturn.lastReq) || null, last: state.lastAutoReturn || null, restock: state.lastAutoReturnRestock || null, restoreScroll: state.lastAutoReturnScrollRestock || null, endReason: state.autoReturnEndReason || null, heal: state.lastV5651ReturnHeal || null })); } catch (e) { return { error: String(e && e.message || e) }; } },
    arReset: function () { try { state.autoReturnActive = false; state.autoReturnCd = 0; if (state.v5629Ar) { state.v5629Ar.phase = 'idle'; state.v5629Ar.data = null; state.v5629Ar.timer = 0; state.v5629Ar._v51Healed = false; } if (state.autoReturn) state.autoReturn.walkTarget = null; return true; } catch (e) { return false; } },
    forceAutoWarpAttempt: function () { try { return ccAutoTravelTick(true, 'test'); } catch (e) { return { error: String(e && e.message || e) }; } },
    probeCast: function (cid, opts) {
      // 테스트 전용 — 대상 유닛의 스킬 쿨을 모두 0 으로 만들고 1회 triggerAllyAttack 경로(스킬 선택)를 강제 실행
      try {
        var c = compById(cid || 'karina'); if (!c) return { error: 'no_comp' };
        var u = null; for (var i = 0; i < partyUnits.length; i++) if (partyUnits[i] && partyUnits[i].comp === c) u = partyUnits[i];
        if (!u) return { error: 'no_unit' };
        if (!u.heroCd) u.heroCd = {};
        if (!(opts && opts.keepCd)) { for (var k in u.heroCd) u.heroCd[k] = 0; u.skillCd = 0; }
        u.mp = c.mpMax;
        if (opts && opts.clearGcd) { u.v5651GcdUntil = null; }
        if (opts && opts.setGameT != null) state.gameT = Number(opts.setGameT);
        var e = null;
        if (typeof enemies !== 'undefined') for (var j = 0; j < enemies.length; j++) { var en = enemies[j]; if (en && !en.dying && en.hp > 0 && !(en.enemyDef && en.enemyDef.boss)) { e = en; break; } }
        if (!e) return { error: 'no_enemy' };
        u.attackT = -1; u.atkT = 0; u.target = e;
        var sw0 = state.allySwings || 0;
        triggerAllyAttack(u, e);
        return { castSkill: !!u.castSkill, skillId: u.castSkillId || null, skillName: u.skillName || null, hero: u.castHeroSkill || null, gcdUntil: u.v5651GcdUntil || null, gameT: +(state.gameT || 0).toFixed(2), swung: (state.allySwings || 0) !== sw0 };
      } catch (err) { return { error: String(err && err.message || err) }; }
    },
    state: function () { return { map: state.map, lv: v5651Lv(), gameT: +(state.gameT || 0).toFixed(2), auto: !!(save && save.auto), autoReturnActive: !!state.autoReturnActive, travel: state.v5625Travel ? { active: !!state.v5625Travel.active, mode: state.v5625Travel.mode, zoneId: state.v5625Travel.zoneId, fights: state.v5625Travel.fights || 0, engaging: !!state.v5625Travel.engaging } : null, leader: karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), yaw: +karinaUnit.yaw.toFixed(2), hp: Math.round(karinaUnit.hp), mp: Math.round(karinaUnit.mp), hpMax: karinaUnit.comp ? karinaUnit.comp.hpMax : null, mpMax: karinaUnit.comp ? karinaUnit.comp.mpMax : null, target: karinaUnit.target ? (karinaUnit.target.variant || karinaUnit.target.kind) : null, tgtDist: karinaUnit.target ? +Math.hypot(karinaUnit.target.x - karinaUnit.x, karinaUnit.target.z - karinaUnit.z).toFixed(2) : null, range: karinaUnit.comp ? +((karinaUnit.comp.range || 0) * 0.92).toFixed(2) : null, attackT: +(karinaUnit.attackT || -1).toFixed(2), atkT: +(karinaUnit.atkT || 0).toFixed(2), mov: !!karinaUnit.moving, lockT: +(karinaUnit._v51LockT || 0).toFixed(2), gcdUntil: karinaUnit.v5651GcdUntil || null, manualDest: state.manualDest ? [+state.manualDest.x.toFixed(2), +state.manualDest.z.toFixed(2)] : null, manualT: +(state.manualT || 0).toFixed(2), safe: (typeof safeZoneAtWorld === 'function' && safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || null, skillCd: +(karinaUnit.skillCd || 0).toFixed(2), heroCd: karinaUnit.heroCd ? Object.assign({}, karinaUnit.heroCd) : null, castSkill: !!karinaUnit.castSkill, castHero: karinaUnit.castHeroSkill || null } : null, enemies: (typeof enemies !== 'undefined') ? enemies.filter(function (e) { return e && !e.dying && e.hp > 0; }).length : 0 }; }
  };
  function v5651AttachApi() { try { if (window.__JIU3D__) window.__JIU3D__.v5651 = window.__JIU_V5651__; } catch (e) {} }
  v5651AttachApi(); setTimeout(v5651AttachApi, 0); setTimeout(v5651AttachApi, 800); setTimeout(v5651AttachApi, 2400);

  // ── 8) 함수 래핑 훅 ───────────────────────────────────────────────
  // 8-1) 방문 기록 — 맵 적용/구역 변경 시
  try {
    var _oApplyMap = applyMap;
    applyMap = function (key, opts) { var r = _oApplyMap.apply(this, arguments); try { v5651MarkVisited('applyMap'); } catch (e) {} return r; };
    var _oSyncZone = syncZoneState;
    syncZoneState = function () { var r = _oSyncZone.apply(this, arguments); try { v5651MarkVisited('syncZone'); } catch (e) {} return r; };
    var _oLite = applyLiteMode;
    applyLiteMode = function () { var r = _oLite.apply(this, arguments); try { v5651ApplyGfxQual(true); } catch (e) {} return r; };
  } catch (e) { try { window.__errors && window.__errors.push('v5651wrap:' + (e && e.message)); } catch (e2) {} }

  // 8-2) 지역 최소 레벨 · 발도장 잠금 — 모든 이동 경로 공통
  try {
    var _oInstantTele = instantTeleportToZone;
    instantTeleportToZone = function (target) {
      try {
        if (target) {
          var tm = target.mapKey || zoneMapOf(target.zoneId);
          if (tm) { var blk = v5651TeleBlock(tm, target.zoneId || null, { via: 'teleport' }); if (blk) return blk; }
        }
      } catch (eC) {}
      return _oInstantTele.apply(this, arguments);
    };
    var _oStartAuto = startAutoTravel;
    startAutoTravel = function (target) {
      try {
        if (target) { var tm = target.mapKey || zoneMapOf(target.zoneId); if (tm && !v5651CanEnter(tm, { reason: 'auto_travel' })) return { ok: false, reason: 'level_locked', mapKey: tm }; }
      } catch (eC2) {}
      return _oStartAuto.apply(this, arguments);
    };
    var _oOpenChoice = openTravelChoice;
    openTravelChoice = function (target) {
      try {
        if (target) { var tm = target.mapKey || zoneMapOf(target.zoneId); if (tm && !v5651CanEnter(tm, { reason: 'portal' })) return false; }
      } catch (eC3) {}
      return _oOpenChoice.apply(this, arguments);
    };
    var _oTravelToZone = v5625TravelToZone;
    v5625TravelToZone = function (zoneId, travelMode, zoneName) {
      try {
        var mk = zoneMapOf(zoneId) || state.map;
        if (!v5651CanEnter(mk, { reason: 'travel' })) return { ok: false, reason: 'level_locked', zoneId: zoneId };
        if (travelMode === 'teleport') { var blk = v5651TeleBlock(mk, zoneId, { via: 'travel_teleport' }); if (blk) return blk; }
      } catch (eC4) {}
      return _oTravelToZone.apply(this, arguments);
    };
    var _oIslToHw = travelIslandToHighway;
    travelIslandToHighway = function () { if (!v5651CanEnter('highway', { reason: 'boat' })) return false; return _oIslToHw.apply(this, arguments); };
    var _oHwToCat = travelHighwayToCatacomb;
    travelHighwayToCatacomb = function () { if (!v5651CanEnter('catacomb', { reason: 'portal' })) return false; return _oHwToCat.apply(this, arguments); };
    var _oHwToCit = travelHighwayToCitadel;
    travelHighwayToCitadel = function () { if (!v5651CanEnter('silver_citadel', { reason: 'portal' })) return false; return _oHwToCit.apply(this, arguments); };
  } catch (e) { try { window.__errors && window.__errors.push('v5651lock:' + (e && e.message)); } catch (e2) {} }

  // 8-3) 지휘 자동 추천 — 잠긴 지역은 추천하지 않음 (Lv.1~9 = 태초의 섬)
  try {
    var _oAutoRec = ccAutoRecommended;
    ccAutoRecommended = function () {
      var r = _oAutoRec.apply(this, arguments);
      try {
        if (r && r.map && V5651.MAP_MIN_LV[r.map] != null && v5651Lv() < V5651.MAP_MIN_LV[r.map]) {
          var h = ccHostZoneForRecommendation({ zone: 'island', recLv: v5651Lv(), label: '태초의 섬' }) || {};
          if (h && h.map === 'island' && h.zoneId) { r = Object.assign({}, r, h); r.lvLockRedirect = true; }
        }
      } catch (eR) {}
      return r;
    };
    var _oTravelHunt = ccTravelToHuntTarget;
    ccTravelToHuntTarget = function (t) {
      try {
        if (state.v5625Travel && state.v5625Travel.active) { state.lastV5651AutoWarpBlock = { at: Date.now(), why: 'travel_active', target: t && t.map }; return Promise.resolve(false); }
        if (t && t.map && !v5651CanEnter(t.map, { reason: 'auto_hunt_target' })) return Promise.resolve(false);
      } catch (eT) {}
      return _oTravelHunt.apply(this, arguments);
    };
  } catch (e) { try { window.__errors && window.__errors.push('v5651rec:' + (e && e.message)); } catch (e2) {} }

  // 8-4) 설정 시트 그래픽 품질 버튼 (클릭 캡처)
  try {
    document.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-act="gfx-qual"]') : null; if (!b) return;
      e.preventDefault(); e.stopPropagation();
      var q = b.getAttribute('data-q') || 'auto';
      try { window.__JIU_V5651__.gfx.set(q); } catch (err) {}
    }, true);
  } catch (e) {}

  try { setTimeout(function () { v5651VisInit(); v5651MarkVisited('boot'); v5651ApplyGfxQual(true); }, 5); } catch (e) {}
})();
