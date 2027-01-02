/* ═══════════════════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · v5.6.55 — ① 새 태초의 섬 v2 (SPAN 22 · 4K/2.5K/1K 363타일 · 4224×2376 최소 마스크 + 수관 19 실루엣)
     · 다크 반딧불 + 백사장 파도 포말 env_alive (단일 Points 1 드로우콜 · 게임 월드 아핀 정합)
     · 수변 3인방 3D (크랩맨 · 머맨 · 라미아) 도감·말풍선 24줄 + 라미아 상체·BoneRoot 부유 포즈 (하체 코일 무변형)
     · 심연의 첨탑 정본 v2 (등대지기 Lv.15 게이트 · def 8 · 40줄 정본 등록) · EXP_TABLE_V6 · ① 갈림길 서사 별칭
   · 0 크레딧 · images 0 · Tripo 0 · 이 블록 주석은 // 만 사용한다.
   ═══════════════════════════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';
  if (window.__JIU_V5655__) return;
  var V5655 = { VER: 'v5.6.55' };
  state.v5655 = state.v5655 || { bootedAt: Date.now() };

  // ───────────────────────── 1) env_alive 월드 아핀 정합 ─────────────────────────
  // 모듈은 로컬 x=(u-0.5)*22 · z=(v-0.5)*12.375 (아트 uv 평면)으로 점을 찍는다.
  // 게임의 배경 아핀: u = ((x-xCamMin)*kx + W0/2)/bgW · v = anchorV + (z-0.96)*kz/bgH
  // → Points 객체의 position/scale 을 매 프레임 bg 아핀에 맞춰 정렬한다 (줌·리사이즈 자동 추종).
  window.v5655EnvAlign = function (api) {
    try {
      var pts = (api && api.object) ? api.object() : null; if (!pts) return false;
      var b = state.island.bg; if (!b || !b.kx || !b.kz || !b.bgW || !b.bgH) return false;
      var W0 = innerWidth || 1280;
      var SPAN_W = 22.0, SPAN_H = 12.375;
      var Bx = b.bgW / b.kx;                             // 아트 전체 가로 = wu
      var Bz = b.bgH / b.kz;                             // 아트 전체 세로 = wu (3/4 시야 z 압축 반영)
      var ax = state.island.xCamMin - (W0 / 2) / b.kx;   // u=0 의 월드 x
      var px = ax + Bx * 0.5;                            // u=0.5 → 월드 x (카메라 0 중심)
      var pz = b.anchorZ + (0.5 - b.anchorV) * Bz;       // v=0.5 → 월드 z
      pts.position.set(px, 0, pz);
      pts.scale.set(Bx / SPAN_W, 1, Bz / SPAN_H);
      pts.visible = (state.map === 'island') && (state.view === 'battle');
      state.v5655EnvXf = { px: +px.toFixed(3), pz: +pz.toFixed(3), sx: +(Bx / SPAN_W).toFixed(4), sz: +(Bz / SPAN_H).toFixed(4) };
      return true;
    } catch (e) { return false; }
  };

  // ───────────────────────── 2) 라미아 포즈 (상체·팔·BoneRoot 부유 전용) ─────────────────────────
  // 78본 크리처 리깅: 뱀 코일이 L_Thigh/L_Calf/L_Foot/R_* 다리 본에 매핑 → 하체 본은 절대 건드리지 않는다.
  function v55LamiaPrep(info) {
    if (!info) return null;
    if (info._v5655Lamia) return info._v5655Lamia;
    var want = ['BoneRoot', 'Waist', 'Spine01', 'Spine02', 'NeckTwist', 'Head', 'L_Upperarm', 'L_Forearm', 'L_Hand', 'R_Upperarm', 'R_Forearm', 'R_Hand'];
    var by = {};
    try { info.root.updateMatrixWorld(true); info.root.traverse(function (o) { if (o && o.isBone) by[String(o.name)] = o; }); } catch (e) {}
    var out = {};
    var pQ = new THREE.Quaternion(), pQi = new THREE.Quaternion();
    for (var i = 0; i < want.length; i++) {
      var nm = want[i], b = by[nm] || by['tripo::' + nm] || null;
      if (!b) continue;
      var ax = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };
      try { b.parent.getWorldQuaternion(pQ); pQi.copy(pQ).invert(); ax.x.applyQuaternion(pQi); ax.y.applyQuaternion(pQi); ax.z.applyQuaternion(pQi); } catch (e2) {}
      out[nm] = { b: b, rest: b.quaternion.clone(), axes: ax, restY: b.position.y };
    }
    info._v5655Lamia = out;
    return out;
  }
  var _v55q1 = new THREE.Quaternion(), _v55q2 = new THREE.Quaternion(), _v55q3 = new THREE.Quaternion(), _v55qa = new THREE.Quaternion();
  function v55SetBone(o, rx, ry, rz) {
    if (!o) return;
    _v55q1.setFromAxisAngle(o.axes.x, rx || 0); _v55q2.setFromAxisAngle(o.axes.y, ry || 0); _v55q3.setFromAxisAngle(o.axes.z, rz || 0);
    _v55qa.copy(_v55q1).multiply(_v55q2).multiply(_v55q3);
    o.b.quaternion.copy(_v55qa).multiply(o.rest);
  }
  function v5655LamiaPose(info, t, moving, ph, ws, w, k, dir, flinch, run, combo, pp, act) {
    try {
      var L = v55LamiaPrep(info); if (!L || !L.BoneRoot) return;
      var tt = +t || 0;
      var ppv = (pp != null && pp >= 0) ? clamp(+pp, 0, 1) : -1;
      var actN = (act && act.name) ? act.name : null;
      var moveAmt = moving ? clamp(ws == null ? 1 : ws, 0.2, 1) : 0;
      var strike = clamp(+k || 0, 0, 1.2);
      var fl = clamp(+flinch || 0, 0, 1);
      if (actN === 'death') {
        var dp = clamp(act && act.p != null ? act.p : 0, 0, 1);
        v55SetBone(L.BoneRoot, 0.42 * dp, 0.12 * dp, 0.22 * dp);
        if (L.BoneRoot) L.BoneRoot.b.position.y = L.BoneRoot.restY - 0.10 * dp;
        v55SetBone(L.Waist, 0.25 * dp, 0, 0);
        v55SetBone(L.Spine01, 0.22 * dp, 0, 0);
        v55SetBone(L.Spine02, 0.20 * dp, 0, 0);
        v55SetBone(L.Head, 0.25 * dp, 0, 0);
        v55SetBone(L.L_Upperarm, -0.20 * dp, 0, -0.15 * dp);
        v55SetBone(L.R_Upperarm, -0.20 * dp, 0, 0.15 * dp);
        return;
      }
      var atkWind = ppv >= 0 ? Math.sin(Math.PI * ppv) : 0;
      // BoneRoot — 완만한 8자 요동 + 미세 상승하강 (하체 코일 강체)
      var fY = 0.07 * Math.sin(tt * 0.85) + 0.05 * strike;
      var fX = 0.03 * Math.sin(tt * 0.63 + 0.7) - 0.10 * atkWind - 0.05 * fl;
      var fZ = 0.02 * Math.sin(tt * 0.52 + 1.9);
      v55SetBone(L.BoneRoot, fX, fY, fZ);
      if (L.BoneRoot) L.BoneRoot.b.position.y = L.BoneRoot.restY + 0.018 * Math.sin(tt * 1.25) + (moving ? 0.006 * Math.abs(Math.sin((ph || 0) * 1.6)) : 0);
      // 상체 호흡 스웨이 + 공격 시 전방 기울기
      var av = tt * (1.6 + moveAmt * 1.2) + (ph || 0);
      var armSwing = Math.sin(av) * (0.06 + 0.10 * moveAmt);
      v55SetBone(L.Waist, 0.02 * Math.sin(tt * 1.15), 0.05 * Math.sin(tt * 0.5), 0.02 * Math.sin(tt * 0.42));
      v55SetBone(L.Spine01, 0.025 * Math.sin(tt * 1.15 + 0.4) + 0.06 * atkWind - 0.08 * fl, 0.06 * Math.sin(tt * 0.46 + 0.5), 0);
      v55SetBone(L.Spine02, 0.03 * Math.sin(tt * 1.15 + 0.9) + 0.08 * atkWind - 0.06 * fl, 0.05 * Math.sin(tt * 0.44 + 1.1), 0);
      v55SetBone(L.NeckTwist, 0, 0.05 * Math.sin(tt * 0.6 + 0.3), 0);
      v55SetBone(L.Head, 0.02 * Math.sin(tt * 0.8), 0.06 * Math.sin(tt * 0.55 + 1.8), 0);
      // 팔 — 부드러운 흔들림, 공격 시 오른팔 들어 올림 (왼쪽 팔은 지지)
      v55SetBone(L.L_Upperarm, armSwing * 0.9, 0, -0.06 - 0.10 * Math.abs(armSwing) - 0.16 * atkWind);
      v55SetBone(L.L_Forearm, -0.10 - 0.14 * Math.abs(armSwing) - 0.18 * atkWind, 0, 0);
      v55SetBone(L.L_Hand, 0.05 * Math.sin(av + 0.5), 0, 0);
      v55SetBone(L.R_Upperarm, -armSwing * 0.9, 0, 0.06 + 0.10 * Math.abs(armSwing) + 0.32 * atkWind);
      v55SetBone(L.R_Forearm, -0.10 - 0.14 * Math.abs(armSwing) - 0.28 * atkWind, 0, 0);
      v55SetBone(L.R_Hand, 0.05 * Math.sin(av + 1.1), 0, 0);
    } catch (e) {}
  }
  var _v55OrigPoseKarina = poseKarina;
  poseKarina = function (rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam, act) {
    var r = _v55OrigPoseKarina.apply(this, arguments);
    try { if (rig && rig._rigKey === 'lamia') v5655LamiaPose(rig, t, moving, ph, ws, w, k, dir, flinch, run, combo, pp, act); } catch (eL) {}
    return r;
  };

  // ───────────────────────── 3) 수변 3인방 도감·말풍선 24줄 ─────────────────────────
  var V55CH = { layer: null, el: null, until: 0, anchor: null, count: 0, last: null, log: [], counters: {}, lastAt: {}, lastAnyAt: 0, byKey: {}, monsterId: null };
  function v55Layer() {
    if (V55CH.layer && V55CH.layer.parentNode) return V55CH.layer;
    try {
      var d = document.createElement('div'); d.id = 'v5655MobLayer';
      d.style.cssText = 'position:fixed;inset:0;z-index:6;pointer-events:none;overflow:hidden';
      document.body.appendChild(d); V55CH.layer = d;
    } catch (e) {}
    return V55CH.layer;
  }
  function v55ChatLine(monsterId, trigger) {
    var P = window.JIU3D_COASTAL_3_LORE_24; if (!P || !P.lines) return null;
    var key = monsterId + ':' + trigger;
    var arr = V55CH.byKey[key] || (V55CH.byKey[key] = P.lines.filter(function (l) { return l.monsterId === monsterId && l.trigger === trigger; }));
    if (!arr.length) return null;
    var n = V55CH.counters[key] || 0;
    var l = arr[n % arr.length];
    if (V55CH.last && V55CH.last.id === l.id && arr.length > 1) { n++; l = arr[n % arr.length]; }
    V55CH.counters[key] = n + 1;
    return l;
  }
  function v55BubbleTick() {
    try {
      var el = V55CH.el; if (!el) return;
      var nowP = performance.now();
      if (nowP > V55CH.until || !state.playing || state.view !== 'battle' || !V55CH.anchor) { if (el.classList.contains('on')) el.classList.remove('on'); return; }
      tmpV.set(V55CH.anchor.x, V55CH.anchor.y, V55CH.anchor.z).project(camera);
      if (!(tmpV.z < 1) || tmpV.x < -1.05 || tmpV.x > 1.05 || tmpV.y < -1.05 || tmpV.y > 1.05) { if (el.classList.contains('on')) el.classList.remove('on'); return; }
      var W = innerWidth, H = innerHeight;
      var hw = (el.offsetWidth || 150) / 2, hh = (el.offsetHeight || 30);
      var px = clamp((tmpV.x * 0.5 + 0.5) * W, hw + 6, W - hw - 6);
      var py = clamp((-tmpV.y * 0.5 + 0.5) * H - 16, hh + 60, H - 120);
      var tf = 'translate(' + px.toFixed(1) + 'px,' + py.toFixed(1) + 'px) translate(-50%,-100%)';
      if (el._tf !== tf) { el.style.transform = tf; el._tf = tf; }
      if (!el.classList.contains('on')) el.classList.add('on');
    } catch (e) {}
  }
  function v55Say(monsterId, trigger, e) {
    var nowP = performance.now();
    if (nowP - V55CH.lastAnyAt < 900) return null;
    var l = v55ChatLine(monsterId, trigger); if (!l) return null;
    V55CH.lastAnyAt = nowP; V55CH.last = l; V55CH.until = nowP + 3000; V55CH.monsterId = monsterId;
    try {
      if (e && e.x != null) {
        var M = MODELS[e.kind] || { nativeH: 1 };
        V55CH.anchor = { x: e.x, y: (M.nativeH || 1) * (e.base || 1) * UNIT_VIS_SCALE + 0.10, z: e.z };
      }
      var layer = v55Layer(); if (layer) {
        if (!V55CH.el) { var el = document.createElement('div'); el.className = 'bubble v5654-reunion v5655-mob'; el.id = 'v5655MobBubble'; el.setAttribute('aria-hidden', 'true'); layer.appendChild(el); V55CH.el = el; }
        var html = '<b>' + escHtml(l.monsterName) + '</b>' + escHtml(l.text);
        if (V55CH.el._h !== html) { V55CH.el.innerHTML = html; V55CH.el._h = html; }
        V55CH.el.classList.add('on'); v55BubbleTick();
      }
    } catch (eB) {}
    var rec = { at: Date.now(), id: l.id, monsterId: monsterId, monsterName: l.monsterName, trigger: trigger, mood: l.mood, text: l.text };
    V55CH.count++; state.v5655ChatterCount = V55CH.count; state.lastV5655Chatter = rec; V55CH.log.push(rec); if (V55CH.log.length > 40) V55CH.log.shift();
    return rec;
  }
  var V55_COASTAL = { crabman: 1, merman: 1, lamia: 1 };
  function v55ChatterTick() {
    if (state.map !== 'island' || !state.playing || state.view !== 'battle') return;
    var now = Date.now();
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i]; if (!e || e._removed) continue;
      var k = e.variant || e.kind; if (!V55_COASTAL[k]) continue;
      if (e.dying) {
        if (!e._v55Death) { e._v55Death = true; v55Say(k, 'death', e); }
        continue;
      }
      if (e.provoked && !e._v55Aggro) {
        e._v55Aggro = true;
        var la = V55CH.lastAt[k + ':aggro'] || 0;
        if (now - la > 12000) { V55CH.lastAt[k + ':aggro'] = now; v55Say(k, 'aggro', e); }
      }
      if (e.flashT > 0.02 && !e._v55Hit) {
        e._v55Hit = true;
        var lh = V55CH.lastAt[k + ':hit'] || 0;
        if (now - lh > 4000) { V55CH.lastAt[k + ':hit'] = now; v55Say(k, 'hit', e); }
      } else if (!(e.flashT > 0.02)) { e._v55Hit = false; }
    }
  }
  window.v5655Tick = function (dt, t) {
    try { v55ChatterTick(); } catch (eC) {}
    try { v55BubbleTick(); } catch (eB) {}
  };

  // ───────────────────────── 4) ① 갈림길 서사 — 새 태초의 섬 v2 존 별칭 ─────────────────────────
  var V55_ISL_ALIAS = { pier_meadow: 'isl_plaza', west_coast: 'isl_meadow_w', goblin_cave: 'isl_meadow_n', waterfall: 'isl_meadow_n', bridge_meadow: 'isl_avenue_w', kobold: 'isl_avenue_e', sanctuary: 'isl_meadow_n', ruins: 'se_ruins', mushroom: 'ne_ruins', fairy_falls: 'shallow_lagoon', north_meadow: 'dark_pond', orc_forest: 'ne_ruins', goblin_boss: 'isl_meadow_n' };
  try {
    var XR = window.Jiu3dIslandCrossroads;
    if (XR && Array.isArray(XR.ISLAND_HUNT_ZONES)) {
      var NEW_HUNT = ['isl_plaza', 'isl_meadow_w', 'isl_meadow_n', 'isl_avenue_w', 'isl_avenue_e', 'isl_causeway', 'isl_meadow_s', 'south_beach', 'shallow_lagoon', 'dark_pond', 'se_ruins', 'ne_ruins'];
      XR.ISLAND_HUNT_ZONES.length = 0;
      for (var hi = 0; hi < NEW_HUNT.length; hi++) XR.ISLAND_HUNT_ZONES.push(NEW_HUNT[hi]);
    }
    if (typeof v5625ZoneGameId === 'function') {
      var _v55OrigZoneGameId = v5625ZoneGameId;
      v5625ZoneGameId = function (zoneId) {
        if (state.map === 'island' && V55_ISL_ALIAS[zoneId]) return V55_ISL_ALIAS[zoneId];
        return _v55OrigZoneGameId.apply(this, arguments);
      };
    }
  } catch (eXR) {}

  // ───────────────────────── 5) 검증 API ─────────────────────────
  function v5655Info() {
    var I = (CONT.maps && CONT.maps.island) || {};
    var bg = state.island.bg || {};
    var env = window.JIU_ISLAND_V2_ENV_ALIVE;
    var lore = window.JIU3D_COASTAL_3_LORE_24 || null;
    var exp6 = (typeof EXP_TABLE_V6 !== 'undefined') ? EXP_TABLE_V6 : null;
    var POOLK = ['crabman', 'merman', 'lamia'];
    return {
      ver: V5655.VER, title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
      island: {
        map: state.map, span: MAP_DIMS.island.SPAN, spanLive: ISLAND_SPAN,
        maskKey: maskMapKey, maskState: islandMaskState, maskInfo: state.maskLoadInfo || null,
        meta: ISLAND_META ? { map: ISLAND_META.map, ver: ISLAND_META.ver, span: ISLAND_META.span, stats: ISLAND_META.stats } : null,
        zones: (I.zones || []).map(function (z) { return { id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax, pool: z.pool, camps: (z.camps || []).length, slots: (z.camps || []).reduce(function (a, c) { return a + (c.size || 1); }, 0), spawn: z.spawn }; }),
        portals: (I.portals || []).map(function (p) { return { id: p.id, kind: p.kind, target: p.target, u: p.u, v: p.v, r: p.r, arrive: p.arrive || null }; }),
        safeZones: (I.safeZones || []).map(function (z) { return { id: z.id, name: z.name, respawn: z.respawn || null, pts: (z.poly || []).length }; }),
        spawn: I.spawn, bosses: I.bosses || [],
        tileTier: (typeof window.v5652TileTierOf === 'function') ? window.v5652TileTierOf('island') : null,
        bg: (bg && bg.kx) ? { kx: bg.kx, kz: bg.kz, bgW: bg.bgW, bgH: bg.bgH, anchorV: bg.anchorV, xCamMin: bg.xCamMin, xCamMax: bg.xCamMax, zMin: bg.zMin, zMax: bg.zMax } : null,
        spawnPoint: ISLAND_SPAWN_PIER_UV.slice(), layer: (typeof mapAssetState !== 'undefined' && mapAssetState.island) ? { tiles: !!mapAssetState.island.tiles, models: !!mapAssetState.island.models } : null
      },
      env: env ? {
        attached: !!state._v5655EnvAttached, version: env.VERSION || null, xf: state.v5655EnvXf || null,
        stats: (typeof env.stats === 'function') ? env.stats() : null,
        drawCalls: (typeof env.drawCalls === 'function') ? env.drawCalls() : null,
        object: (typeof env.object === 'function' && env.object()) ? (function (o) { return { x: +o.position.x.toFixed(3), y: +o.position.y.toFixed(3), z: +o.position.z.toFixed(3), sx: +o.scale.x.toFixed(4), sy: +o.scale.y.toFixed(4), sz: +o.scale.z.toFixed(4), visible: o.visible, inScene: !!o.parent }; })(env.object()) : null
      } : null,
      coastal: {
        defs: POOLK.map(function (k) { var E = ENEMY_DEFS[k] || {}, M = MODELS[k] || {}; return { key: k, name: E.name, lv: E.lv, levelRule: E.levelRule, hp: E.hp, atk: E.atk, exp: E.exp, lumen: E.lumen, speed: E.speed, chaseMul: E.chaseMul, patrolMul: E.patrolMul, range: E.range, aggro: E.aggro, model: E.model, race: E.race, url: M.url, bytes: M.bytes, rigged: !!M.rigged, motion: (typeof MOTION_CLASS !== 'undefined') ? MOTION_CLASS[k] : null, drops: E.drops }; }),
        zones: (I.zones || []).filter(function (z) { return z.pool && (z.pool.crabman || z.pool.merman || z.pool.lamia); }).map(function (z) { return { id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax, pool: z.pool }; }),
        lorePack: lore ? { schema: lore.schema, ver: window.JIU3D_COASTAL_3_LORE_VER || null, lore: (lore.lore || []).length, lines: (lore.lines || []).length } : null,
        loaded: POOLK.reduce(function (a, k) { var T = RIG_TEMPLATES[k]; a[k] = { loaded: !!state.loaded[k], rig: !!T, rigBones: T ? T.info.totalBones : 0, mappedBones: T ? Object.keys(T.info.bones).length : 0, ualClips: (T && T.ualClips) ? Object.keys(T.ualClips).length : 0, ualExcluded: T ? (T.ualExcludeReason || null) : null, ualSwingDeg: T && T.ualSwingDeg != null ? T.ualSwingDeg : null, lamiaPoseBones: (T && T.info._v5655Lamia) ? Object.keys(T.info._v5655Lamia) : null }; return a; }, {}),
        chatter: { pack: lore ? (lore.lines || []).length : 0, count: V55CH.count, last: V55CH.last, log: V55CH.log.slice(-12), bubbleOn: !!(V55CH.el && V55CH.el.classList.contains('on')), bubbleText: V55CH.el ? (V55CH.el.textContent || '').slice(0, 80) : null }
      },
      exp: exp6 ? { table: 'EXP_TABLE_V6', aliasSame: (typeof EXP_TABLE_V5 !== 'undefined') && EXP_TABLE_V5 === EXP_TABLE_V6, len: exp6.length, need15: exp6[14], need16: exp6[15], need17: exp6[16], total: exp6.reduce(function (a, b) { return a + b; }, 0), needFn: (typeof expNeed === 'function') ? { lv15: expNeed(15), lv16: expNeed(16), lv17: expNeed(17) } : null } : null,
      spire: (function () {
        try {
          var a = window.__JIU3D__ && window.__JIU3D__.v5653; if (!a || !a.info) return null;
          var P = window.JIU3D_ABYSSAL_SPIRE_CHATTER_40_V2;
          return { gateSealed: a.gateSealed(), gateLv: 15, lk: { lv: ENEMY_DEFS.lighthouse_keeper.lv, hp: ENEMY_DEFS.lighthouse_keeper.hp, atk: ENEMY_DEFS.lighthouse_keeper.atk, def: ENEMY_DEFS.lighthouse_keeper.def, exp: ENEMY_DEFS.lighthouse_keeper.exp }, tower: a.towerInfo(),
            chatterPack: P ? { lines: (((P.chatter || {}).lines || []).length + ((P.questRumors || {}).lines || []).length), ver: window.JIU3D_ABYSSAL_SPIRE_CHATTER_VER || null } : null };
        } catch (e) { return null; }
      })(),
      splash: (function () { try { var a = window.__JIU3D__ && window.__JIU3D__.v5652; if (a && a.splash) return { maskReady: a.splash.maskReady('island'), state: a.splash.state() }; } catch (e) {} return null; })(),
      crossroads: (function () { try { var m = window.Jiu3dIslandCrossroads; return m ? { huntZones: m.ISLAND_HUNT_ZONES.slice(), alias: Object.assign({}, V55_ISL_ALIAS) } : null; } catch (e) { return null; } })()
    };
  }
  var API55 = {
    VER: V5655.VER, info: v5655Info, envAlign: window.v5655EnvAlign,
    say: function (monsterId, trigger, e) { return v55Say(monsterId, trigger, e || null); },
    chatterLog: function () { return V55CH.log.slice(); }, chatterReset: function () { V55CH.count = 0; V55CH.last = null; V55CH.log = []; V55CH.counters = {}; V55CH.lastAt = {}; V55CH.lastAnyAt = 0; if (V55CH.el) V55CH.el.classList.remove('on'); return true; },
    lamiaBones: function (info) { return info ? Object.keys(v55LamiaPrep(info) || {}) : null; }
  };
  window.__JIU_V5655__ = API55;
  function v55Attach() { try { if (window.__JIU3D__) window.__JIU3D__.v5655 = API55; } catch (e) {} }
  v55Attach(); setTimeout(v55Attach, 0); setTimeout(v55Attach, 600); setTimeout(v55Attach, 2000);
})();
