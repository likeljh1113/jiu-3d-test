
/* ═════════════ v5.6.52 통합 모듈 — 새 4맵(대교 v2·벚꽃길 3052·안개숲 3054·설원 SPAN 58) · 1K/2.5K/4K 타일 티어 라우터 · AUTO 토글 난간 달리기 완치 ·
   첨벙 4×4 플립북 VFX + 4D 리얼 CC0 물소리 · 15:05 대사팩 60줄 훅 · 여정 휠 다이어트(58→15 · 보스 Lv 기준·생존 시에만) 검증 API ═════════════ */
/* 2027-01-02 v5.6.52 · 0 크레딧 · Tripo 0 · images 0 · 이 블록 주석은 // 만 사용한다. */
(function () {
  'use strict';
  if (window.__JIU_V5652__) return;
  var V5652 = {
    VER: 'v5.6.52',
    TILE_TIER: {
      cherry_path:   { key: 'cherry', base: 'assets/maps/cherry_v3/', '1k': 'assets/maps/cherry_1k/', '4k': 'assets/maps/cherry_4k/' },
      fairy_forest:  { key: 'fairy',  base: 'assets/maps/fairy_v2/',  '1k': 'assets/maps/fairy_1k/',  '4k': 'assets/maps/fairy_4k/' },
      winter_field:  { key: 'winter', base: 'assets/maps/winter_v2/', '1k': 'assets/maps/winter_1k/', '4k': 'assets/maps/winter_4k/' },
      bridge:        { key: 'bridge', base: 'assets/maps/bridge_v2/', '1k': 'assets/maps/bridge_1k/', '4k': 'assets/maps/bridge_4k/' }
    },
    SPLASH_MAX: 16, SPLASH_MAX_LITE: 12, SPLASH_CD_MS: 250, SPLASH_FPS: 24, SPLASH_FRAMES: 16, SPLASH_DUR: 16 / 24,
    SFX_COOLDOWN_MS: 220, SFX_JITTER: 0.08, SFX_VOL: 0.55, SFX_REVERB_MIX: 0.14, SFX_LOW_PUNCH_DB: 3.5,
    BOSS_LEVEL: { goblin_warchief: 15, lighthouse_keeper: 15, morgana_boss: 28, winter_boss_dragon: 45 },
    WHEEL_ORIGINAL: 58
  };
  window.JIU_V5652_CONFIG = V5652;
  state.tileTierDemoted = state.tileTierDemoted || {};
  state.tileTierBase = state.tileTierBase || null;

  function v52now() { try { return performance.now(); } catch (e) { return Date.now(); } }
  function v52gfxKey() {
    try {
      var r = state.v5651Gfx || (window.__JIU_V5651__ && window.__JIU_V5651__.gfx && window.__JIU_V5651__.gfx.current ? window.__JIU_V5651__.gfx.current() : null);
      if (r && r.key) return r.key;
      if (r && r.resolved) return r.resolved;
    } catch (e) {}
    try { if (save && save.gfxQual === 'sleep') return 'sleep'; if (save && save.gfxQual === 'high') return 'high'; } catch (e2) {}
    return 'standard';
  }
  function v52tierOf(mapKey) {
    var W = V5652.TILE_TIER[mapKey]; if (!W) return { tier: 'base', base: (typeof tileCfg === 'function' ? tileCfg(mapKey).base : null), has: false };
    var gk = v52gfxKey();
    var want = gk === 'sleep' ? '1k' : (gk === 'high' ? '4k' : null);
    var dem = state.tileTierDemoted[mapKey] || {};
    if (want && W[want] && !dem[want]) return { tier: want, base: W[want], has: true, gfx: gk };
    return { tier: 'base', base: W.base, has: true, gfx: gk };
  }
  window.v5652TileTierOf = v52tierOf;
  window.v5652TileBase = function (mapKey) { try { return v52tierOf(mapKey || state.map).base; } catch (e) { return (typeof tileCfg === 'function' ? tileCfg(mapKey || state.map).base : ''); } };
  window.v5652TileUrl = function (r, c, mapKey, file) {
    try {
      var mk = mapKey || state.map; var m = tileCfg(mk); var t = v52tierOf(mk);
      return (t.base || m.base) + (file || ('tile_r' + r + '_c' + c + '.webp')) + '?v=5652';
    } catch (e) { return (file || ('tile_r' + r + '_c' + c + '.webp')); }
  };
  window.v5652TileTierRefresh = function () {
    try {
      var mk = state.map; if (!mk) return false;
      var t = v52tierOf(mk); var want = t.base;
      state.tileTier = { map: mk, tier: t.tier, base: want, gfx: t.gfx || null, at: Date.now() };
      if (state.tileTierBase !== want) {
        state.tileTierBase = want;
        state.v5652TileTierSwitches = (state.v5652TileTierSwitches || 0) + 1;
        state.lastV5652TileTier = state.tileTier;
        try { tileStreamClear(); } catch (e0) {}
        try { if (typeof islandTileStreamUpdate === 'function') islandTileStreamUpdate(); } catch (e1) {}
        return true;
      }
      return false;
    } catch (e) { return false; }
  };
  window.v5652TileOnError = function (slot) {
    try {
      if (!slot || !slot.url) return false;
      var mk = state.map, W = V5652.TILE_TIER[mk]; if (!W) return false;
      var tier = null;
      if (W['1k'] && slot.url.indexOf(W['1k']) >= 0) tier = '1k';
      else if (W['4k'] && slot.url.indexOf(W['4k']) >= 0) tier = '4k';
      if (!tier) return false;
      var dem = state.tileTierDemoted[mk] || (state.tileTierDemoted[mk] = {});
      if (dem[tier]) return false;
      dem[tier] = true;
      state.v5652TileDemotions = (state.v5652TileDemotions || 0) + 1;
      state.lastV5652TileDemotion = { at: Date.now(), map: mk, tier: tier, url: String(slot.url).slice(-60) };
      try { tileStreamClear(); } catch (e0) {}
      state.tileTierBase = null;
      try { if (typeof islandTileStreamUpdate === 'function') islandTileStreamUpdate(); } catch (e1) {}
      return true;
    } catch (e) { return false; }
  };

  // ───────────────────────── 2) AUTO 토글 완전 초기화 + walk=0 타겟 금지 ─────────────────────────
  function v52MaskReady() { try { return !!(ISLAND_MASK_ROWS && maskMapKey === state.map); } catch (e) { return false; } }
  function v52WalkOk(x, z) { try { if (!v52MaskReady()) return true; return islandMaskValueAt(x, z) === 1; } catch (e) { return true; } }
  function v52WalkOkSpot(x, z) {
    try {
      if (!v52MaskReady()) return true;
      if (islandMaskValueAt(x, z) !== 1) return false;
      if (islandMaskBlocked(x, z, UNIT_COL_R)) return false;
      return true;
    } catch (e) { return true; }
  }
  window.v5652WalkOkSpot = v52WalkOkSpot;
  function v52SnapWalk(x, z) {
    try {
      if (!v52MaskReady()) return { x: x, z: z, off: 0, ok: true };
      if (v52WalkOkSpot(x, z)) return { x: x, z: z, off: 0, ok: true };
      var sp = null;
      try { sp = v5630OpenSpotNear(x, z, 0.2, 20, 0.02); } catch (e0) {}
      if (sp && sp.ok && v52WalkOkSpot(sp.x, sp.z)) return sp;
      if (sp && sp.x != null && v52WalkOkSpot(sp.x, sp.z)) return sp;
      return { x: x, z: z, off: null, ok: false };
    } catch (e) { return { x: x, z: z, off: null, ok: false }; }
  }
  window.v5652ResetAuto = function (reason) {
    try {
      var r = reason || 'toggle';
      var u = (typeof karinaUnit !== 'undefined') ? karinaUnit : null;
      var hadDest = !!state.manualDest || !!state.autoMoveTarget || !!(state.v5625Travel && state.v5625Travel.active);
      var T = state.v5625Travel;
      if (T && T.active) { try { v5625TravelFinish(false, 'auto_reset'); } catch (e0) {} }
      state.manualDest = null; state.manualT = 0; state.autoMoveTarget = null;
      try { if (typeof _v5640AiLastWp !== 'undefined') _v5640AiLastWp = null; } catch (eL) {}
      if (u) {
        u.target = null; u.atkT = 0; u.moving = false; u.walkSpeed = 0;
        try { var ns = navState(u); ns.path = null; ns.t = 0; ns.idx = 1; ns.force = true; ns.skipId = null; ns.skipUntil = 0; } catch (e1) {}
      }
      state.v5652AutoResets = (state.v5652AutoResets || 0) + 1;
      state.lastV5652AutoReset = { at: Date.now(), reason: r, map: state.map, hadDest: hadDest, auto: !!(save && save.auto), leader: u ? [+u.x.toFixed(2), +u.z.toFixed(2)] : null };
      return true;
    } catch (e) { return false; }
  };

  // ───────────────────────── 3) 첨벙 4×4 플립북 VFX + 4D 리얼 CC0 물소리 ─────────────────────────
  var SPL = {
    tex: null, texErr: null, meshes: [], active: [], max: 16,
    masks: {}, cooldown: {}, foot: {}, lastSfxAt: -1e9,
    stats: { plays: 0, dropped: 0, frames: 0, sfx: 0, sfxBlocked: 0, sfxCooldown: 0, sfxDropped: 0 },
    sfx: { buf: [], loading: null, failed: [], conv: null, ir: null, played: 0, last: null }
  };

  function v52EnsureSplashTex() {
    if (SPL.tex || SPL.texErr) return SPL.tex;
    try {
      var ld = new THREE.TextureLoader();
      SPL.tex = ld.load('assets/vfx/shallow_splash_4x4_rgba.webp?v=5652', function (t) { try { t.needsUpdate = true; } catch (e0) {} }, undefined, function () { SPL.texErr = 'load_failed'; });
      SPL.tex.wrapS = SPL.tex.wrapT = THREE.ClampToEdgeWrapping;
      SPL.tex.minFilter = THREE.LinearFilter; SPL.tex.magFilter = THREE.LinearFilter; SPL.tex.generateMipmaps = false;
      SPL.tex.encoding = THREE.sRGBEncoding;
    } catch (e) { SPL.texErr = String(e && e.message || e); }
    return SPL.tex;
  }
  function v52SplashMesh(i) {
    var tx = v52EnsureSplashTex(); if (!tx) return null;
    if (SPL.meshes[i]) return SPL.meshes[i];
    try {
      var geo = new THREE.PlaneGeometry(1, 1);
      geo.userData.v52uv0 = geo.attributes.uv.array.slice();
      if (!SPL.mat) SPL.mat = new THREE.MeshBasicMaterial({ map: tx, transparent: true, opacity: 1.0, depthWrite: false, side: THREE.DoubleSide, blending: THREE.NormalBlending, toneMapped: false });
      var m = new THREE.Mesh(geo, SPL.mat);
      m.rotation.x = -Math.PI / 2; m.renderOrder = 2; m.frustumCulled = false; m.visible = false; m.name = 'v5652_shallow_splash_' + i;
      scene.add(m); SPL.meshes[i] = m; return m;
    } catch (e) { return null; }
  }
  function v52SplashFrame(mesh, f) {
    try {
      var col = f % 4, row = Math.floor(f / 4); if (row > 3) row = 3;
      var u0 = col * 0.25, u1 = u0 + 0.25, v1 = 1 - row * 0.25, v0 = v1 - 0.25;
      var uv = mesh.geometry.attributes.uv, o = mesh.geometry.userData.v52uv0;
      for (var k = 0; k < 4; k++) { uv.array[k * 2] = u0 + o[k * 2] * (u1 - u0); uv.array[k * 2 + 1] = v0 + o[k * 2 + 1] * (v1 - v0); }
      uv.needsUpdate = true;
    } catch (e) {}
  }
  function v52SplashMask(mapKey) {
    var key = null;
    if (mapKey === 'cherry_path') key = 'assets/maps/cherry_v3/splash_mask.png?v=5652';
    else if (mapKey === 'fairy_forest') key = 'assets/maps/fairy_v2/splash_mask.png?v=5652';
    if (!key) return null;
    var M = SPL.masks[mapKey]; if (M && M.ready) return M; if (M && M.loading) return null;
    var rec = SPL.masks[mapKey] = { ready: false, loading: true, w: 1056, h: 594, data: null };
    try {
      var im = new Image();
      im.onload = function () {
        try {
          var cv = document.createElement('canvas'); cv.width = rec.w; cv.height = rec.h;
          var cx = cv.getContext('2d'); cx.drawImage(im, 0, 0, rec.w, rec.h);
          var d = cx.getImageData(0, 0, rec.w, rec.h).data; var a = new Uint8Array(rec.w * rec.h);
          for (var i = 0, n = rec.w * rec.h; i < n; i++) a[i] = d[i * 4] > 127 ? 1 : 0;   /* splash_mask.png = grayscale(L) — luminance/R 채널 기준 */
          rec.data = a; rec.ready = true; rec.loading = false;
        } catch (e) { rec.loading = false; rec.err = String(e && e.message || e); }
      };
      im.onerror = function () { rec.loading = false; rec.err = 'http'; };
      im.src = key;
    } catch (e) { rec.loading = false; rec.err = String(e && e.message || e); }
    return null;
  }
  function v52SplashAt(x, z) {
    try {
      var mk = state.map, M = SPL.masks[mk]; if (!M || !M.ready || !M.data) return false;
      if (!v52MaskReady()) return false;
      var u = worldToBgU(x), v = bgVFromZ(z); if (v == null || u < 0 || u > 1 || v < 0 || v > 1) return false;
      var px = Math.min(M.w - 1, Math.floor(u * M.w)), py = Math.min(M.h - 1, Math.floor(v * M.h));
      if (!M.data[py * M.w + px]) return false;
      return islandMaskValueAtUV(u, v) === 1;
    } catch (e) { return false; }
  }
  function v52SplashPlay(x, z, opts) {
    opts = opts || {};
    var maxN = state.lite ? V5652.SPLASH_MAX_LITE : V5652.SPLASH_MAX;
    if (SPL.active.length >= maxN) { SPL.stats.dropped++; return null; }
    var i = 0; for (; i < maxN; i++) { var used = false; for (var k = 0; k < SPL.active.length; k++) if (SPL.active[k].slot === i) { used = true; break; } if (!used) break; }
    var m = v52SplashMesh(i); if (!m) return null;
    var size = opts.size || 0.58;   // v5.6.52: 0.55~0.65wu
    var rec = { slot: i, x: x, z: z, startedAt: v52now(), size: size, t: 0, frame: -1, owner: opts.owner || null };
    m.visible = true; m.scale.set(size, size, 1);
    m.position.set(x, 0.024, z - 0.095 * size);
    v52SplashFrame(m, 0); rec.frame = 0;
    m.material.opacity = 1.0;
    SPL.active.push(rec); SPL.stats.plays++;
    return rec;
  }
  function v52SplashTick(dt) {
    try {
      // active flipbook advance
      for (var i = SPL.active.length - 1; i >= 0; i--) {
        var a = SPL.active[i]; a.t += dt * 1000;
        var f = Math.min(15, Math.floor(a.t / 1000 * V5652.SPLASH_FPS));
        if (f !== a.frame) { a.frame = f; var m = SPL.meshes[a.slot]; if (m) v52SplashFrame(m, f); SPL.stats.frames++; }
        if (a.t >= V5652.SPLASH_DUR * 1000) {
          var mm = SPL.meshes[a.slot]; if (mm) { mm.visible = false; }
          SPL.active.splice(i, 1);
        }
      }
      if (state.view !== 'battle' || !state.playing) return;
      var mk = state.map; if (mk !== 'cherry_path' && mk !== 'fairy_forest') return;
      var M = v52SplashMask(mk); if (!M) return;
      var now = v52now(); var maxN = state.lite ? V5652.SPLASH_MAX_LITE : V5652.SPLASH_MAX;
      var units = [];
      try { for (var p = 0; p < partyUnits.length; p++) if (partyUnits[p] && partyUnits[p].alive !== false) units.push({ u: partyUnits[p], isParty: true }); } catch (e1) {}
      try { var su = state.summonUnits || []; for (var s = 0; s < su.length; s++) if (su[s] && su[s].alive !== false) units.push({ u: su[s], isParty: true }); } catch (e2) {}
      try { for (var e = 0; e < enemies.length; e++) { var en = enemies[e]; if (en && !en.dying && en.root && en.root.visible) units.push({ u: en, isParty: false }); } } catch (e3) {}
      for (var q = 0; q < units.length; q++) {
        var it = units[q], u = it.u; if (!u || !u.moving) continue;
        var spd = u.curSpd != null ? u.curSpd : (u.walkSpeed != null ? u.walkSpeed : 0);
        if (!(spd > 0.05) && u.walkSpeed === 0) continue;
        var id = u.id != null ? u.id : (u.comp ? u.comp.id : ('e' + q));
        var last = SPL.cooldown[id] || 0; if (now - last < V5652.SPLASH_CD_MS) continue;
        if (!v52SplashAt(u.x, u.z)) continue;
        SPL.cooldown[id] = now;
        var rec = v52SplashPlay(u.x, u.z, { owner: id, size: 0.56 + (id % 5) * 0.02 });
        if (!rec) break;
        if (it.isParty) v52SplashSfxPlay(u, { running: spd > 1.7 });
      }
    } catch (e) { state.v5652SplashErr = String(e && e.message || e); }
  }

  // ── 4D 입체 Web Audio — StereoPanner 좌우 패닝 + 짧은 야외 수면 잔향 + 미세 저역 펀치 + 거리 감쇠 + 0.22s 쿨다운 ──
  function v52SplashSfxLoad() {
    try {
      if (!sfx || !sfx.ctx) return Promise.resolve(false);
      if (SPL.sfx.loading) return SPL.sfx.loading;
      var files = ['real_splash_01.wav', 'real_splash_02.wav', 'real_splash_03.wav', 'real_splash_04.wav'];
      SPL.sfx.loading = Promise.all(files.map(function (f, i) {
        if (SPL.sfx.buf[i]) return Promise.resolve(true);
        return fetch('assets/sfx/' + f).then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.arrayBuffer(); }).then(function (ab) { return sfx.ctx.decodeAudioData(ab); }).then(function (b) { SPL.sfx.buf[i] = b; return true; }).catch(function () { SPL.sfx.failed.push(f); return false; });
      })).then(function () {
        // 바깥 수면 잔향 IR (0.42s 감쇠 노이즈 · 1회 생성)
        try {
          if (!SPL.sfx.ir && sfx.ctx) {
            var sr = sfx.ctx.sampleRate, len = Math.max(1, Math.floor(sr * 0.42)), b = sfx.ctx.createBuffer(2, len, sr);
            for (var c = 0; c < 2; c++) { var d = b.getChannelData(c), lp = 0; for (var k = 0; k < len; k++) { var n = (Math.random() * 2 - 1); lp = lp * 0.72 + n * 0.28; d[k] = lp * Math.pow(1 - k / len, 2.6) * 0.55; } }
            SPL.sfx.ir = b;
          }
        } catch (eIR) {}
        SPL.sfx.loading = null; return SPL.sfx.buf.length === 4;
      });
      return SPL.sfx.loading;
    } catch (e) { return Promise.resolve(false); }
  }
  window.v5652SplashSfxLoad = v52SplashSfxLoad;
  function v52SplashSfxPlay(u, opts) {
    try {
      opts = opts || {};
      if (!sfxRunning()) { SPL.stats.sfxBlocked++; return false; }
      if (!SPL.sfx.buf.length) { try { v52SplashSfxLoad(); } catch (eL) {} SPL.stats.sfxBlocked++; return false; }
      var now = v52now();
      if (now - SPL.lastSfxAt < V5652.SFX_COOLDOWN_MS) { SPL.stats.sfxCooldown++; state.lastV5652SfxCooldown = { at: Date.now(), since: Math.round(now - SPL.lastSfxAt) }; return false; }
      SPL.lastSfxAt = now;
      // 발 좌우 번갈아 + 월드 X 기준 좌우 패닝
      var uid = u.id != null ? u.id : (u.comp ? u.comp.id : 0);
      var f = SPL.foot[uid]; if (f !== 1 && f !== -1) f = (SPL.sfx.played % 2 === 0) ? 1 : -1;
      SPL.foot[uid] = -f;   // +1 / -1 교대 (왼발/오른발)
      var dx = (u.x || 0) - (state.camX || 0);
      var worldPan = Math.max(-0.7, Math.min(0.7, dx / 4.2));
      var pan = Math.max(-0.9, Math.min(0.9, worldPan + f * 0.16));
      var dist = Math.abs(dx);
      var atten = Math.max(0.28, 1 / (1 + dist * 0.32));
      var k = opts.running ? 3 : (Math.random() * 4 | 0);
      if (!SPL.sfx.buf[k]) k = 0;
      var c = sfx.ctx;
      var src = c.createBufferSource(); src.buffer = SPL.sfx.buf[k];
      src.playbackRate.value = 1 + (Math.random() * 2 - 1) * V5652.SFX_JITTER;
      var punch = c.createBiquadFilter(); punch.type = 'lowshelf'; punch.frequency.value = 95; punch.gain.value = V5652.SFX_LOW_PUNCH_DB;
      var dg = c.createGain(); dg.gain.value = V5652.SFX_VOL * atten * (sfx.master ? (sfx.master.gain.value / 0.5) : 1);
      var panner = (c.createStereoPanner ? c.createStereoPanner() : null);
      if (panner) panner.pan.value = pan;
      var wet = c.createGain(); wet.gain.value = V5652.SFX_REVERB_MIX;
      var conv = null;
      if (SPL.sfx.ir) {
        if (!SPL.sfx.conv) { SPL.sfx.conv = c.createConvolver(); SPL.sfx.conv.buffer = SPL.sfx.ir; }
        conv = SPL.sfx.conv;
      }
      src.connect(punch); punch.connect(dg);
      if (panner) { dg.connect(panner); panner.connect(sfx.master); } else { dg.connect(sfx.master); }
      if (conv) { if (panner) { panner.connect(wet); wet.connect(conv); } else { dg.connect(wet); wet.connect(conv); } conv.connect(sfx.master); }
      src.start();
      SPL.stats.sfx++; SPL.sfx.played++; SPL.sfx.last = { at: Date.now(), idx: k, file: 'real_splash_0' + (k + 1) + '.wav', pan: +pan.toFixed(3), foot: f > 0 ? 'left' : 'right', worldPan: +worldPan.toFixed(3), dist: +dist.toFixed(2), atten: +atten.toFixed(3), reverbMix: V5652.SFX_REVERB_MIX, lowPunchDb: V5652.SFX_LOW_PUNCH_DB, rate: +src.playbackRate.value.toFixed(3), running: !!opts.running, stereoPanner: !!panner, convolver: !!conv };
      state.lastV5652SplashSfx = SPL.sfx.last;
      return true;
    } catch (e) { state.v5652SplashSfxErr = String(e && e.message || e); return false; }
  }

  // ───────────────────────── 4) 15:05 대사팩 60줄 — 정령 첫 소환 + 장소 한마디 + NPC 인사 ─────────────────────────
  var CHP = (typeof window !== 'undefined' && window.JIU3D_SPIRIT_TOWN_CHATTER_60) ? window.JIU3D_SPIRIT_TOWN_CHATTER_60 : { lines: [] };
  var CHL = CHP.lines || [];
  function v52ChatInit() {
    try {
      if (!save) return null;
      if (!save.v5652Chatter || typeof save.v5652Chatter !== 'object' || Array.isArray(save.v5652Chatter)) save.v5652Chatter = { sp: { firstSeen: {}, seen: {} }, seen: {}, locAt: {}, npcSeen: {} };
      var C = save.v5652Chatter;
      if (!C.sp || typeof C.sp !== 'object') C.sp = { firstSeen: {}, seen: {} };
      if (!C.sp.firstSeen || typeof C.sp.firstSeen !== 'object') C.sp.firstSeen = {};
      if (!C.sp.seen || typeof C.sp.seen !== 'object') C.sp.seen = {};
      if (!C.seen || typeof C.seen !== 'object') C.seen = {};
      if (!C.locAt || typeof C.locAt !== 'object') C.locAt = {};
      if (!C.npcSeen || typeof C.npcSeen !== 'object') C.npcSeen = {};
      return C;
    } catch (e) { return null; }
  }
  function v52ChatLog(rec) {
    try {
      state.v5652ChatterLog = state.v5652ChatterLog || [];
      state.v5652ChatterLog.push(rec); if (state.v5652ChatterLog.length > 160) state.v5652ChatterLog.shift();
    } catch (e) {}
  }
  function v52WhoOf(comp) { try { return (comp && comp.name) || '동료'; } catch (e) { return '동료'; } }
  function v52BubbleOn(u, who, text, key) {
    if (!u || !text) return false;
    var now = v52now();
    u._bubble = { text: text, pers: (u.comp && typeof traitPersona === 'function' ? traitPersona(u.comp) : 'free'), key: key || 'v5652', until: now + 3300, who: who };
    u._bubbleAt = now;
    try { state.lastBubble = { who: who, pers: 'chatter', key: key || 'v5652', text: text, at: Date.now() }; state.bubbleLog = state.bubbleLog || []; state.bubbleLog.push(state.lastBubble); if (state.bubbleLog.length > 30) state.bubbleLog.shift(); } catch (e) {}
    return true;
  }
  function v52UnitOf(cid) { try { for (var i = 0; i < partyUnits.length; i++) { var u = partyUnits[i]; if (u && u.alive && u.comp && (u.comp.id === cid || u.comp.key === cid)) return u; } } catch (e) {} return null; }
  window.v5652SpiritFirstSummon = function (c, el, sp) {
    try {
      if (!c || !el) return null;
      var C = v52ChatInit(); if (!C) return null;
      var key = c.id + ':' + el;
      if (C.sp.firstSeen[key]) return null;
      C.sp.firstSeen[key] = Date.now();
      try { saveNow(); } catch (eS) {}
      var arr = CHL.filter(function (l) { return l.track === 'spiritFirst' && l.element === el; });
      var q = state.v5652ChatterQueue = state.v5652ChatterQueue || [];
      var t0 = v52now() + 500;
      arr.forEach(function (l, i) { q.push({ at: t0 + i * 2300, line: l, ownerCid: c.id, desc: 'spiritFirst' }); });
      state.v5652SpiritFirst = { at: Date.now(), ownerCid: c.id, ownerName: c.name, el: el, elKo: (sp && sp.elKo) || el, queued: arr.length, ids: arr.map(function (l) { return l.id; }) };
      return { ok: true, el: el, queued: arr.length, ids: arr.map(function (l) { return l.id; }) };
    } catch (e) { return null; }
  };
  function v52QueueTick() {
    try {
      var q = state.v5652ChatterQueue; if (!q || !q.length) return;
      var now = v52now();
      while (q.length && q[0].at <= now) {
        var it = q.shift(); var l = it.line; if (!l) continue;
        var owner = v52UnitOf(it.ownerCid);
        var isSpirit = l.speakerType === 'spirit';
        var target = isSpirit ? owner : (v52UnitOf(l.characterId) || owner);
        if (!target) continue;
        var who = isSpirit ? (l.spiritName || l.characterName) : l.characterName;
        // 이전 말풍선이 3.3초 유지되므로 다음 줄은 겹치지 않게 — 영웅 줄은 sayBubble 강제로 띄움
        var ok = v52BubbleOn(target, who, l.text, 'v5652_spirit');
        try { if (target.comp) target._lastBubbleText = l.text; } catch (e0) {}
        v52ChatLog({ at: Date.now(), id: l.id, track: l.track, who: who, text: l.text, element: l.element, desc: it.desc || '' });
        try { if (C_SPCache()) C_SPCache().sp.seen[l.id] = Date.now(); } catch (e1) {}
        state.v5652ChatterEmit = (state.v5652ChatterEmit || 0) + 1;
        state.lastV5652Chatter = { at: Date.now(), id: l.id, who: who, text: l.text, element: l.element };
      }
    } catch (e) {}
  }
  function C_SPCache() { return v52ChatInit(); }
  window.v5652LocationLine = function (comp, loc) {
    try {
      if (!comp || !loc) return null;
      var C = v52ChatInit(); if (!C) return null;
      var cid = (typeof comp === 'string') ? comp : comp.id; var ckey = (typeof comp === 'object' && comp.key) ? comp.key : cid; if (!cid) return null;
      if (typeof comp === 'string') { try { for (var ui = 0; ui < partyUnits.length; ui++) { var cu = partyUnits[ui]; if (cu && cu.comp && cu.comp.id === cid) { ckey = cu.comp.key; break; } } } catch (eK) {} }
      var keys = []; if (loc.safeZone) keys.push(loc.safeZone); if (loc.zoneId) keys.push(loc.zoneId);
      if (!keys.length) return null;
      var cands = CHL.filter(function (l) { return l.track !== 'spiritFirst' && l.speakerType === 'companion' && (l.characterId === cid || l.characterId === ckey) && keys.indexOf(l.locationKey) >= 0; });
      if (!cands.length) return null;
      var now = Date.now();
      var lastAt = C.locAt[cid] || 0;
      // 처음 보는 줄은 8초 간격으로 바로 · 이미 본 줄은 24초 간격 + 25% 확률로만
      for (var i = 0; i < cands.length; i++) {
        if (!C.seen[cands[i].id]) { if (now - lastAt < 8000) return null; C.seen[cands[i].id] = now; C.locAt[cid] = now; var l1 = cands[i]; v52ChatLog({ at: now, id: l1.id, track: l1.track, who: l1.characterName, text: l1.text, locationKey: l1.locationKey, desc: 'location' }); return l1.text; }
      }
      if (now - lastAt < 24000) return null;
      if (Math.random() > 0.25) return null;
      var pickLine = cands[(state.v5652ChatterN || 0) % cands.length]; state.v5652ChatterN = (state.v5652ChatterN || 0) + 1;
      C.locAt[cid] = now;
      v52ChatLog({ at: now, id: pickLine.id, track: pickLine.track, who: pickLine.characterName, text: pickLine.text, locationKey: pickLine.locationKey, desc: 'location_repeat' });
      return pickLine.text;
    } catch (e) { return null; }
  };
  window.v5652NpcGreeting = function (defId, map, zoneId, safeZone) {
    try {
      if (!defId) return null;
      var C = v52ChatInit(); if (!C) return null;
      var keys = []; if (safeZone) keys.push(safeZone); if (zoneId) keys.push(zoneId);
      var cands = CHL.filter(function (l) { return l.speakerType === 'npc' && l.characterId === defId && keys.indexOf(l.locationKey) >= 0; });
      if (!cands.length) return null;
      for (var i = 0; i < cands.length; i++) {
        if (!C.npcSeen[cands[i].id]) { C.npcSeen[cands[i].id] = Date.now(); v52ChatLog({ at: Date.now(), id: cands[i].id, track: cands[i].track, who: cands[i].characterName, text: cands[i].text, locationKey: cands[i].locationKey, desc: 'npc_greeting' }); return cands[i].text; }
      }
      var pickL = cands[(state.v5652NpcN || 0) % cands.length]; state.v5652NpcN = (state.v5652NpcN || 0) + 1;
      return pickL ? pickL.text : null;
    } catch (e) { return null; }
  };
  window.v5652FlushChatter = function () {
    try { var q = state.v5652ChatterQueue || []; for (var i = 0; i < q.length; i++) { q[i].at = 0; } v52QueueTick(); return { left: (state.v5652ChatterQueue || []).length, emit: state.v5652ChatterEmit || 0 }; } catch (e) { return { error: String(e && e.message || e) }; }
  };

  // ───────────────────────── 5) 여정 휠 다이어트 — 보스 Lv 기준 잠금 · 보스 생존 시에만 ─────────────────────────
  window.v5652BossStatus = function (mapKey, kind) {
    try {
      if (!mapKey || !kind) return { alive: true, tracked: false };
      var now = Date.now(); var key = mapKey + ':' + kind;
      var cd = (save && save.contBossCd) ? Number(save.contBossCd[key]) || 0 : 0;
      if (cd > now) return { alive: false, tracked: true, key: key, cdRemainMs: cd - now, cdSec: Math.ceil((cd - now) / 1000) };
      // 보스룸(레거시) 쿨
      if (mapKey === 'boss_island' || mapKey === 'boss_catacomb') {
        var ra = (save && save.bossRespawnAtMs) ? Number(save.bossRespawnAtMs[mapKey]) || 0 : 0;
        if (ra > now) return { alive: false, tracked: true, key: key, cdRemainMs: ra - now, cdSec: Math.ceil((ra - now) / 1000) };
      }
      var live = 0;
      try { for (var i = 0; i < enemies.length; i++) { var e = enemies[i]; if (!e || e.dying || !(e.hp > 0)) continue; var kd = (e.contBossDef && e.contBossDef.kind) || e.kind || e.variant; if (kd === kind) live++; } } catch (e0) {}
      return { alive: true, tracked: true, key: key, cdRemainMs: 0, liveOnField: live };
    } catch (e) { return { alive: true, tracked: false }; }
  };
  window.v5652BossAlive = function (mapKey, kind) { return !!window.v5652BossStatus(mapKey, kind).alive; };
  window.v5652WheelLock = function (it, mapKey) {
    try {
      var lv = 1; try { lv = (window.__JIU_V5651__ && window.__JIU_V5651__.info) ? window.__JIU_V5651__.info().lv : 1; } catch (e0) {}
      if (it && it.isBossRumor && it.bossLv != null) {
        var bs = window.v5652BossStatus(it.bossMapKey || mapKey, it.bossKind);
        return { mapKey: it.bossMapKey || mapKey, name: (it.bossName || it.zoneName || '보스'), need: it.bossLv, lv: lv, locked: lv < it.bossLv, isBoss: true, label: '보스 Lv.' + it.bossLv + ' 필요', bossAlive: bs.alive, bossCdRemainMs: bs.cdRemainMs || 0 };
      }
      if (typeof window.v5651LockInfo === 'function') return window.v5651LockInfo(mapKey);
      return { mapKey: mapKey, need: null, lv: lv, locked: false };
    } catch (e) { return { mapKey: mapKey, need: null, lv: 1, locked: false }; }
  };
  // 보스 생존 필터는 여정 휠 내부 스코프(rwFilter·rwAct)에서 index.html 패치로 직접 연결 (RW 비공개 스코프)
  window.v5652WheelSnapshot = function () {
    try {
      var W = window.__v5652Wheel || null; if (!W) return null;
      var bosses = W.items.filter(function (x) { return x.isBossRumor; }).map(function (x) { return { id: x.id, name: x.bossName, kind: x.bossKind, lv: x.bossLv, label: x.display, map: x.bossMapKey, status: window.v5652BossStatus(x.bossMapKey, x.bossKind) }; });
      return { at: W.at, source: W.source, total: W.total, original: W.original, bossCount: bosses.length, bosses: bosses, vis: W.vis, visCount: W.visCount, items: W.items, hiddenBoss: state.v5652WheelHiddenBoss || 0, lastHidden: state.lastV5652WheelHidden || null, blocked: state.v5652WheelBossBlocked || 0, showAll: W.showAll, myLv: W.myLv };
    } catch (e) { return null; }
  };

  // ───────────────────────── 6) AUTO 래핑 + 워치독 ─────────────────────────
  try {
    var _oCycleAuto = cycleAutoMode;
    cycleAutoMode = function () { var r = _oCycleAuto.apply(this, arguments); try { window.v5652ResetAuto('toggle'); } catch (e) {} return r; };
    var _oResume = v5637AutoResumeLock;
    v5637AutoResumeLock = function () { var r = _oResume.apply(this, arguments); try { window.v5652ResetAuto('resume'); } catch (e) {} return r; };
    var _oSetManual = setManualDest;
    setManualDest = function (x, z) {
      try {
        if (v52MaskReady()) {
          var nx = Number(x), nz = Number(z);
          if (!v52WalkOkSpot(nx, nz)) {
            var sp = v52SnapWalk(nx, nz);
            if (sp && sp.ok && v52WalkOkSpot(sp.x, sp.z)) { state.v5652ManualSnaps = (state.v5652ManualSnaps || 0) + 1; state.lastV5652ManualSnap = { at: Date.now(), from: [+nx.toFixed(2), +nz.toFixed(2)], to: [+sp.x.toFixed(2), +sp.z.toFixed(2)], off: sp.off }; return _oSetManual.call(this, sp.x, sp.z); }
            state.v5652ManualRejects = (state.v5652ManualRejects || 0) + 1;
            state.lastV5652ManualReject = { at: Date.now(), x: +nx.toFixed(2), z: +nz.toFixed(2), why: 'walk0', map: state.map };
            return null;
          }
        }
      } catch (e) {}
      return _oSetManual.apply(this, arguments);
    };
    var _oAutoMoveToZone = autoMoveToZone;
    autoMoveToZone = function (zoneId, label) {
      try {
        if (v52MaskReady()) {
          var pos = null; try { pos = contZoneWorldPos(zoneId); } catch (e0) {}
          if (pos && !v52WalkOkSpot(pos.x, pos.z)) {
            var sp = v52SnapWalk(pos.x, pos.z);
            if (sp && sp.ok) { state.v5652ZoneSnaps = (state.v5652ZoneSnaps || 0) + 1; }
            else { state.v5652ManualRejects = (state.v5652ManualRejects || 0) + 1; return { ok: false, reason: 'walk0_target', zoneId: zoneId }; }
          }
        }
      } catch (e) {}
      return _oAutoMoveToZone.apply(this, arguments);
    };
    var _oZoneTarget = v5625ZoneTarget;
    v5625ZoneTarget = function (zoneId) {
      var t = _oZoneTarget.apply(this, arguments);
      try {
        if (t && v52MaskReady() && !v52WalkOkSpot(t.x, t.z)) {
          var sp = v52SnapWalk(t.x, t.z);
          if (sp && sp.ok) { t.origX = t.x; t.origZ = t.z; t.x = sp.x; t.z = sp.z; state.v5652ZoneSnaps = (state.v5652ZoneSnaps || 0) + 1; }
          else return null;
        }
      } catch (e) {}
      return t;
    };
    } catch (eW) { try { window.__errors && window.__errors.push('v5652auto:' + (eW && eW.message)); } catch (e2) {} }

  // ───────────────────────── 7) 메인 tick — AUTO 워치독 · 첨벙 · 대사 큐 ─────────────────────────
  var _wd = { x: 0, z: 0, at: 0, still: 0, northRun: 0, northWinAt: 0 };
  window.v5652Tick = function (dt, t) {
    try { v52QueueTick(); } catch (eQ) {}
    try { v52SplashTick(Number(dt) || 0); } catch (eS) {}
    try {
      var u = karinaUnit; if (!u || !state.playing || state.view !== 'battle') return;
      var now = Date.now();
      // (a) walk=0 에 서면 즉시 육지로 탈출
      if (v52MaskReady() && islandMaskValueAt(u.x, u.z) !== 1) {
        var sp = v52SnapWalk(u.x, u.z);
        if (sp && sp.ok) { u.x = sp.x; u.z = sp.z; state.v5652Walk0Escapes = (state.v5652Walk0Escapes || 0) + 1; state.lastV5652Walk0Escape = { at: now, map: state.map, x: +sp.x.toFixed(2), z: +sp.z.toFixed(2), off: sp.off }; try { state.camX = sp.x; state.camZ = sp.z; } catch (eC) {} }
      }
      // (b) manualDest 가 walk=0 이면 해제
      if (state.manualDest && v52MaskReady() && islandMaskValueAt(state.manualDest.x, state.manualDest.z) !== 1) {
        state.v5652Walk0DestClears = (state.v5652Walk0DestClears || 0) + 1;
        state.lastV5652Walk0DestClear = { at: now, dest: [+state.manualDest.x.toFixed(2), +state.manualDest.z.toFixed(2)], map: state.map };
        state.manualDest = null; state.manualT = 0;
      }
      // (c) north-railing 무한 달리기 워치독 — manualDest 가 있는데 2.6초간 변위 < 0.12wu → 목적지 폐기
      if (state.manualDest) {
        if (now - _wd.at > 2600) {
          var moved = Math.hypot(u.x - _wd.x, u.z - _wd.z);
          if (_wd.at && moved < 0.12) {
            _wd.still++;
            state.v5652StallClears = (state.v5652StallClears || 0) + 1;
            state.lastV5652StallClear = { at: now, moved: +moved.toFixed(3), dest: [+state.manualDest.x.toFixed(2), +state.manualDest.z.toFixed(2)], leader: [+u.x.toFixed(2), +u.z.toFixed(2)], map: state.map };
            state.manualDest = null; state.manualT = 0;
            try { var ns = navState(u); ns.path = null; ns.t = 0; ns.force = true; } catch (eN) {}
          }
          _wd.x = u.x; _wd.z = u.z; _wd.at = now;
        }
      } else { _wd.x = u.x; _wd.z = u.z; _wd.at = now; }
      // (d) 진단 스냅샷
      var _luv = null; try { var _vz = bgVFromZ(u.z); _luv = [worldToBgU(u.x), _vz]; } catch (eUV) {}
      state.v5652AutoDiag = { manualDest: state.manualDest ? [+state.manualDest.x.toFixed(2), +state.manualDest.z.toFixed(2)] : null, manualT: +(state.manualT || 0).toFixed(2), resets: state.v5652AutoResets || 0, lastReset: state.lastV5652AutoReset || null, stallClears: state.v5652StallClears || 0, walk0Escapes: state.v5652Walk0Escapes || 0, walk0DestClears: state.v5652Walk0DestClears || 0, manualSnaps: state.v5652ManualSnaps || 0, manualRejects: state.v5652ManualRejects || 0, leader: [+u.x.toFixed(2), +u.z.toFixed(2)], leaderUV: _luv ? [+_luv[0].toFixed(4), +_luv[1].toFixed(4)] : null, leaderWalkOk: v52WalkOk(u.x, u.z), map: state.map, auto: !!save.auto };
    } catch (eD) {}
  };

  // ───────────────────────── 8) 검증 API ─────────────────────────
  function v52MapInfo() {
    var out = {};
    ['island', 'bridge', 'highway', 'silver_citadel', 'cherry_path', 'fairy_forest', 'winter_field'].forEach(function (k) {
      var m = (typeof CONT !== 'undefined' && CONT.maps) ? CONT.maps[k] : null; if (!m) return;
      out[k] = { W: m.W, H: m.H, SPAN: m.SPAN, cols: m.cols, rows: m.rows, spawn: m.spawn, asset: m.asset, mmSrc: m.mmSrc,
        portals: (m.portals || []).map(function (p) { return { id: p.id, target: p.target || null, u: p.u, v: p.v, r: p.r, kind: p.kind || null, arrive: p.arrive || null }; }),
        zones: (m.zones || []).map(function (z) { return { id: z.id, lvMin: z.lvMin, lvMax: z.lvMax, spawn: z.spawn || null, nAnchors: (z.anchors || []).length }; }),
        bossKinds: (m.bosses || []).map(function (b) { return b.kind; }) };
    });
    return out;
  }
  function v52Clock(u, v) { var d = Math.atan2(u - 0.5, 0.5 - v) * 180 / Math.PI; d = ((d % 360) + 360) % 360; return d / 30; }
  function v52Delta(a, b) { var d = Math.abs(a - b) % 12; return Math.min(d, 12 - d); }
  function v52PortalMatrix() {
    var out = [];
    var P = [['island', 'to_highway', 'bridge', 'to_island'], ['bridge', 'to_gateway', 'highway', 'to_island'], ['highway', 'to_citadel', 'silver_citadel', 'to_highway'], ['silver_citadel', 'to_cherry_path', 'cherry_path', 'to_citadel'], ['cherry_path', 'to_fairy_forest', 'fairy_forest', 'to_cherry_path'], ['fairy_forest', 'to_winter_field', 'winter_field', 'to_fairy_forest']];
    P.forEach(function (q) {
      try {
        var A = CONT.maps[q[0]], B = CONT.maps[q[2]]; var pa = (A.portals || []).find(function (x) { return x.id === q[1]; }), pb = (B.portals || []).find(function (x) { return x.id === q[3]; });
        if (!pa || !pb) { out.push({ pair: q.join('.'), ok: false, missing: true }); return; }
        var ca = v52Clock(pa.u, pa.v), cb = v52Clock(pb.u, pb.v), dl = v52Delta(ca, cb);
        out.push({ pair: q[0] + '.' + q[1] + ' <-> ' + q[2] + '.' + q[3], a: [+pa.u.toFixed(5), +pa.v.toFixed(5)], aClock: +ca.toFixed(2), b: [+pb.u.toFixed(5), +pb.v.toFixed(5)], bClock: +cb.toFixed(2), deltaH: +dl.toFixed(2), off: +Math.abs(6 - dl).toFixed(2), pass: Math.abs(6 - dl) <= 0.25, near: Math.abs(6 - dl) <= 0.5 });
      } catch (e) { out.push({ pair: q.join('.'), error: String(e && e.message || e) }); }
    });
    return out;
  }
  function v52SpiritBalance() {
    try {
      var mk = {};
      ['elem_fire', 'elem_bolt', 'elem_frost', 'elem_holy', 'elem_dark'].forEach(function (k) { var M = (typeof MODELS !== 'undefined' && MODELS[k]) ? MODELS[k] : null; if (M) mk[k] = { cm: M.cm, base: M.base, nativeH: M.nativeH }; });
      var C = window.JIU_V5646_CONFIG || {};
      return { models: mk, elBaseScale: C.EL_BASE_SCALE, elems: ['fire', 'lightning', 'frost', 'holy', 'dark'],
        fire: { coef: C.EL_FIRE_COEF, cdS: C.EL_FIRE_CD_S, perSec: +(C.EL_FIRE_COEF / C.EL_FIRE_CD_S).toFixed(3) },
        lightning: { coef: C.EL_LIGHTNING_COEF, cdS: C.EL_LIGHTNING_CD_S, shockCoef: C.EL_SHOCK_COEF, shockTickS: C.EL_SHOCK_TICK_S },
        frost: { coef: C.EL_FROST_COEF, cdS: C.EL_FROST_CD_S, missiles: C.EL_FROST_MISSILES },
        holy: { atkCoef: C.EL_HOLY_ATTACK_COEF, speedMul: C.EL_HOLY_ATTACK_SPEED_MUL, intervalS: +(C.EL_LIGHTNING_CD_S / C.EL_HOLY_ATTACK_SPEED_MUL).toFixed(2), buffCdS: C.EL_HOLY_CD_S } };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  function v52FightProbe() {
    try {
      var T = state.v5625Travel, at = state.autoTravel;
      return { travel: T ? { active: !!T.active, mode: T.mode, zoneId: T.zoneId, zoneName: T.zoneName, kind: T.kind, engaging: !!T.engaging, fights: T.fights || 0, travelled: +(T.travelled || 0).toFixed(3), stopGameT: +(T.stopGameT || 0).toFixed(2), x: +T.x.toFixed(2), z: +T.z.toFixed(2), px: T._px != null ? +T._px.toFixed(2) : null, pz: T._pz != null ? +T._pz.toFixed(2) : null, dist0: +T.dist0.toFixed(2), timeoutGame: T.timeoutGame } : null,
        percept: state.lastV5644Percept || null,
        autoTravel: at ? { targetMap: at.targetMap, travelMode: at.travelMode || null, zoneId: at.zoneId || null, label: at.label || null, route: (at.route || []).slice(), portal: at.portal ? { label: at.portal.label, x: at.portal.x, z: at.portal.z } : null } : null,
        lastWheelTravel: state.lastV5652WheelTravel || null, lastAutoTravelMode: state.lastV5652AutoTravelMode || null,
        leader: karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), target: karinaUnit.target ? (karinaUnit.target.variant || karinaUnit.target.kind) : null, targetHp: karinaUnit.target ? Math.round(karinaUnit.target.hp) : null, moving: !!karinaUnit.moving } : null };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  function v52Info() {
    try {
      var ts = null; try { ts = tileStreamInfo(); } catch (e0) {}
      var tierOf = {}; Object.keys(V5652.TILE_TIER).forEach(function (k) { var t = v52tierOf(k); tierOf[k] = { tier: t.tier, base: t.base, gfx: t.gfx || null, demoted: state.tileTierDemoted[k] || {} }; });
      var aura = null; try { aura = window.__JIU3D__.v5646.info().aura; } catch (e1) {}
      return {
        ver: V5652.VER, title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
        spiritBalance: v52SpiritBalance(), fight: v52FightProbe(),
        errors: (window.__errors || []).length, map: state.map, maps: v52MapInfo(), portalMatrix: v52PortalMatrix(),
        tiles: { gfxKey: v52gfxKey(), choice: (save && save.gfxQual) || 'auto', tierOf: tierOf, current: state.tileTier || null, switches: state.v5652TileTierSwitches || 0, demotions: state.v5652TileDemotions || 0, tileStream: ts ? { map: ts.map, resident: ts.resident, loaded: ts.loaded, wanted: ts.wanted, tiles: ts.tiles.slice(0, 9), retries: ts.retries, errors: ts.tileErrors } : null },
        auto: state.v5652AutoDiag || null, autoResets: state.v5652AutoResets || 0,
        aura: aura ? { texture: aura.texSrc, texW: aura.texW, texH: aura.texH, healTickS: aura.healTickS, ticks: aura.ticks, lastHeal: aura.lastHeal, v5652: state.v5652AuraDiag || null, lastPulse: state.lastV5652AuraPulse || null } : null,
        splash: { active: SPL.active.length, max: state.lite ? V5652.SPLASH_MAX_LITE : V5652.SPLASH_MAX, stats: SPL.stats, sfx: { loaded: SPL.sfx.buf.length, failed: SPL.sfx.failed.slice(), played: SPL.sfx.played, last: SPL.sfx.last, ir: !!SPL.sfx.ir, conv: !!SPL.sfx.conv, err: state.v5652SplashSfxErr || null }, err: state.v5652SplashErr || null, masks: Object.keys(SPL.masks).map(function (k) { return { map: k, ready: !!SPL.masks[k].ready, err: SPL.masks[k].err || null }; }) },
        chatter: { lines: CHL.length, ver: window.JIU3D_SPIRIT_TOWN_CHATTER_60_VER || null, firstSeen: Object.keys((v52ChatInit() || { sp: { firstSeen: {} } }).sp.firstSeen), emit: state.v5652ChatterEmit || 0, queue: (state.v5652ChatterQueue || []).length, last: state.lastV5652Chatter || null, log: (state.v5652ChatterLog || []).slice(-12), lastBubble: state.lastBubble || null, first: state.v5652SpiritFirst || null },
        wheel: window.v5652WheelSnapshot() || { hiddenBoss: state.v5652WheelHiddenBoss || 0, lastHidden: state.lastV5652WheelHidden || null, blocked: state.v5652WheelBossBlocked || 0 }
      };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  window.__JIU_V5652__ = {
    ver: V5652.VER, cfg: V5652, info: v52Info, maps: v52MapInfo, portalMatrix: v52PortalMatrix,
    spiritBalance: v52SpiritBalance, fightProbe: v52FightProbe,
    walkOk: v52WalkOkSpot, resetAuto: window.v5652ResetAuto, snapWalk: v52SnapWalk,
    walkOkUV: function (mapKey, u, v) { try { var mk = mapKey || state.map; if (mk !== state.map) return null; var x = worldXFromBgU(u), z = zFromBgV(v); if (z == null) return false; return v52WalkOkSpot(x, z); } catch (e) { return null; } },
    testSetManualUV: function (u, v) { try { var x = worldXFromBgU(u), z = zFromBgV(v); var r = setManualDest(x, z); return { dest: state.manualDest || null, snap: state.lastV5652ManualSnap || null, reject: state.lastV5652ManualReject || null, snaps: state.v5652ManualSnaps || 0, rejects: state.v5652ManualRejects || 0, resetOk: !!r }; } catch (e) { return { error: String(e && e.message || e) }; } },
    tileTier: function () { return { tierOf: (function () { var o = {}; Object.keys(V5652.TILE_TIER).forEach(function (k) { o[k] = v52tierOf(k); }); return o; })(), refresh: window.v5652TileTierRefresh(), current: state.tileTier || null }; },
    splash: { state: function () { return { active: SPL.active.length, stats: SPL.stats, sfx: SPL.sfx, lastSfx: SPL.sfx.last }; }, playAt: v52SplashPlay, now: function (x, z) { return v52SplashAt(x, z); }, nowUV: function (u, v) { try { var x = worldXFromBgU(u), z = zFromBgV(v); if (z == null) return false; return v52SplashAt(x, z); } catch (e) { return false; } }, playUV: function (u, v, opts) { try { var x = worldXFromBgU(u), z = zFromBgV(v); return v52SplashPlay(x, z, opts || {}); } catch (e) { return null; } }, maskReady: function (mk) { var M = SPL.masks[mk || state.map]; return !!(M && M.ready); }, sfxLoad: v52SplashSfxLoad, sfxPlay: function (cid, opts) { var u = v52UnitOf(cid) || karinaUnit; return v52SplashSfxPlay(u, opts || {}); } },
    chatter: { pack: function () { return { lines: CHL.length, tracks: CHL.reduce(function (a, l) { a[l.track] = (a[l.track] || 0) + 1; return a; }, {}), speakers: CHL.reduce(function (a, l) { a[l.characterId] = (a[l.characterId] || 0) + 1; return a; }, {}), locations: CHL.reduce(function (a, l) { a[l.locationKey] = (a[l.locationKey] || 0) + 1; return a; }, {}) }; }, locationLine: window.v5652LocationLine, npcGreeting: window.v5652NpcGreeting, flush: window.v5652FlushChatter, state: function () { var C = v52ChatInit(); return { firstSeen: C ? Object.keys(C.sp.firstSeen) : [], seen: C ? Object.keys(C.seen) : [], npcSeen: C ? Object.keys(C.npcSeen) : [], emit: state.v5652ChatterEmit || 0, last: state.lastV5652Chatter || null, log: (state.v5652ChatterLog || []).slice(-20) }; } },
    wheel: { status: window.v5652BossStatus, lock: window.v5652WheelLock, snapshot: window.v5652WheelSnapshot, state: function () { return window.v5652WheelSnapshot() || { hiddenBoss: state.v5652WheelHiddenBoss || 0, lastHidden: state.lastV5652WheelHidden || null, blocked: state.v5652WheelBossBlocked || 0 }; } },
    testForceBossCd: function (mapKey, kind, sec) { try { save.contBossCd = save.contBossCd || {}; save.contBossCd[mapKey + ':' + kind] = Date.now() + (Number(sec) || 60) * 1000; return window.v5652BossStatus(mapKey, kind); } catch (e) { return { error: String(e && e.message || e) }; } },
    testClearBossCd: function (mapKey, kind) { try { if (save && save.contBossCd) delete save.contBossCd[mapKey + ':' + kind]; return window.v5652BossStatus(mapKey, kind); } catch (e) { return { error: String(e && e.message || e) }; } }
  };
  var __v52SetAutoWrapped = false;
  function v52AttachApi() {
    try {
      if (window.__JIU3D__) {
        window.__JIU3D__.v5652 = window.__JIU_V5652__;
        if (!__v52SetAutoWrapped && window.__JIU3D__.setAuto) {
          __v52SetAutoWrapped = true;
          var _oA = window.__JIU3D__.setAuto;
          window.__JIU3D__.setAuto = function () { var r = _oA.apply(this, arguments); try { window.v5652ResetAuto('setAuto'); } catch (e) {} return r; };
        }
      }
    } catch (e) {}
  }
  v52AttachApi(); setTimeout(v52AttachApi, 0); setTimeout(v52AttachApi, 600); setTimeout(v52AttachApi, 2000);

  try { setTimeout(function () { try { v52ChatInit(); } catch (e) {} try { window.v5652TileTierRefresh(); } catch (e1) {} }, 30); } catch (e) {}
})();
