#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 patch 2 — env_alive_module_v1.js 에 🌨️ 백야의 설원 레이어 추가 (0 크레딧 · 절차 생성)
   · alive_mask.R(상단 10행 눈밭) 한정 눈 발자국 데칼 풀 (4~6s 페이드아웃 · 왼/오른발 · ±jitter · 눈가루)
   · 2겹 대각선 눈빨(원경/근경 시차 · 하단 5행 40%→위로 100% 밀도)
   · 입김(숨결) · 화로 6기 불씨/연기 · 얼음 반짝임(가산광) · 바람 눈가루(spindrift)
"""
P = '/workspace/work/jiu-3d-ghp-v5636/assets/env_alive_module_v1.js'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1, tag=''):
    global s
    assert s.count(old) == cnt, f'[{tag}] {s.count(old)} != {cnt}'
    s = s.replace(old, new)

# ── 1) DEF.winter_field ─────────────────────────────────────
old = "      particles: [['dust', 72], ['firefly', 22]]\n    }\n  };"
rep(old, """      particles: [['dust', 72], ['firefly', 22]]
    },
    /* v5.6.40: 🌨️ 백야의 설원 15×15 신규 필드 — 2겹 대각선 눈빨 · 입김 · 화로 6기 불씨/연기 · 얼음 반짝임 · 눈 발자국 데칼 풀(alive_mask.R) */
    winter_field: {
      name: '🌨️ 백야의 설원', world: [36960, 20790], mask: 'winter_field_env_v1.png', flow: null,
      snow: 'winter_field_snow_v1.png', winter: true,
      mini: 'assets/maps/winter_field_15x15/minimap.jpg',
      water: { br: 12, gr: 4, bgAbs: 40, vmin: 45, smin: 30 },
      wave: [0.10, 2.40, 0.85, 4.10, 1.30], dirs: [-0.42, 0.91, 0.86, 0.51],
      sparkle: 0.62, foam: 0.0, flowAmp: 0.0, fog: 0.10, fire: 0.86, areaTw: 0.30, refl: 0.32, sheen: 0.10, sparkGrid: 0.26,
      colW: [0.62, 0.86, 1.0], colF: [1.0, 0.64, 0.26], colA: [0.72, 0.90, 1.0], colG: [0.78, 0.88, 1.0],
      particles: [['ember', 72], ['snowdust', 60], ['smoke', 20]]
    }
  };
  /* ── v5.6.40 🌨️ 설원 레이어 상태 (발자국 데칼 풀 · 2겹 눈빨 · 입김 · 바람 눈가루) ── */
  var WINTER = { key: null, prints: [], tracked: {}, breaths: [], spr: null, lastT: 0, stats: { stamps: 0, denied: 0, snowflakes: 0, breaths: 0, printsDrawn: 0 } };
  var WINTER_STEP_PX = 120, WINTER_FOOT_PX = 25, WINTER_POOL_MAX = 128, WINTER_POOL_LITE = 64;""", 1, 'DEF winter')

# ── 2) 눈 마스크 CPU 샘플러 (footprint 판정 + snowdust 풀) ──
old = "  /* ── 미니맵 폴백 분류 (마스크 PNG 가 없을 때 — 단일 JS 만으로 동작) ── */"
rep(old, """  /* v5.6.40: 눈밭 마스크(R=alive_mask.R) → CPU 그리드(발자국 허용 판정) + snowdust 스폰 풀 */
  function sampleSnowFromImage(img) {
    var W = 512, H = Math.max(1, Math.round((img.naturalHeight || img.height) * W / (img.naturalWidth || img.width)));
    var c = document.createElement('canvas'); c.width = W; c.height = H;
    var g = c.getContext('2d'); g.drawImage(img, 0, 0, W, H);
    var d = g.getImageData(0, 0, W, H).data;
    var grid = new Uint8Array(W * H), pool = [], cap = 24000;
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
      var i = (y * W + x) * 4;
      if (d[i] > 127) { grid[y * W + x] = 1; if (pool.length < cap * 2) pool.push((x + 0.5) / W, (y + 0.5) / H); }
    }
    return { grid: grid, w: W, h: H, pool: pool };
  }
  function snowAtUV(grid, u, v) {
    if (!grid) return true;
    var x = Math.max(0, Math.min(grid.w - 1, Math.floor(u * grid.w))), y = Math.max(0, Math.min(grid.h - 1, Math.floor(v * grid.h)));
    return grid.g[y * grid.w + x] === 1;
  }

  /* ── 미니맵 폴백 분류 (마스크 PNG 가 없을 때 — 단일 JS 만으로 동작) ── */""", 1, 'snow sampler')

# ── 3) startLoad — snow 이미지 추가 로드 ────────────────────
old = """  function startLoad(key) {
    var st = getSet(key), D = DEF[key];
    if (st.state === 'loading' || st.state === 'ready') return;
    st.state = 'loading'; st.t0 = (G.performance && performance.now) ? performance.now() : Date.now();
    var maskUrl = cfg.masks[key] || (cfg.maskBase + D.mask);
    var flowUrl = D.flow ? (cfg.masks[key + '_flow'] || (cfg.maskBase + D.flow)) : null;
    function fallback(e) {
      if (cfg.forceFallback) return fail(e);
      var miniUrl = cfg.mini && cfg.mini[key] || D.mini;
      loadImage(miniUrl, function (e2, img) {
        if (e2) return fail(e2);
        try {
          var res = classifyMini(Object.assign({ _key: key }, D), img);
          st.tex = uploadTex(S.gl, res.canvas); st.tex2 = null;
          st.pool = samplePoolFromArrays(res.water, res.fire, res.area, res.W, res.H);
          finish(key); st.srcKind = 'minimap-fallback';
        } catch (e3) { fail(e3); }
      });
    }
    function fail(e) { st.state = 'error'; st.err = String(e && e.message || e); S.err = st.err; }
    loadImage(maskUrl, function (e1, img) {
      if (e1 || !img) return fallback(e1);
      try {
        st.tex = uploadTex(S.gl, img);
        st.pool = readbackPool(S.gl, st.tex.tex, st.tex.w, st.tex.h);
        st.srcKind = 'mask';
        if (!flowUrl) { finish(key); return; }
        loadImage(flowUrl, function (e2, img2) {
          if (!e2 && img2) { try { st.tex2 = uploadTex(S.gl, img2); } catch (e3) { st.tex2 = null; } }
          finish(key);
        });
      } catch (e) { fallback(e); }
    });"""
new = """  function startLoad(key) {
    var st = getSet(key), D = DEF[key];
    if (st.state === 'loading' || st.state === 'ready') return;
    st.state = 'loading'; st.t0 = (G.performance && performance.now) ? performance.now() : Date.now();
    var maskUrl = cfg.masks[key] || (cfg.maskBase + D.mask);
    var flowUrl = D.flow ? (cfg.masks[key + '_flow'] || (cfg.maskBase + D.flow)) : null;
    var snowUrl = D.snow ? (cfg.maskBase + D.snow) : null;
    /* v5.6.40: 설원 — 눈밭 CPU 그리드(발자국 판정) + snowdust 풀 로드 후 finish */
    function loadSnow(then) {
      if (!snowUrl) { then(); return; }
      loadImage(snowUrl, function (e, img) {
        if (!e && img) { try { var sr = sampleSnowFromImage(img); st.snowGrid = sr; st.snowPool = sr.pool; st.snowReady = true; } catch (e2) { st.snowReady = false; } }
        then();
      });
    }
    function fallback(e) {
      if (cfg.forceFallback) return fail(e);
      var miniUrl = cfg.mini && cfg.mini[key] || D.mini;
      loadImage(miniUrl, function (e2, img) {
        if (e2) return fail(e2);
        try {
          var res = classifyMini(Object.assign({ _key: key }, D), img);
          st.tex = uploadTex(S.gl, res.canvas); st.tex2 = null;
          st.pool = samplePoolFromArrays(res.water, res.fire, res.area, res.W, res.H);
          st.srcKind = 'minimap-fallback';
          loadSnow(function () { finish(key); });
        } catch (e3) { fail(e3); }
      });
    }
    function fail(e) { st.state = 'error'; st.err = String(e && e.message || e); S.err = st.err; }
    loadImage(maskUrl, function (e1, img) {
      if (e1 || !img) return fallback(e1);
      try {
        st.tex = uploadTex(S.gl, img);
        st.pool = readbackPool(S.gl, st.tex.tex, st.tex.w, st.tex.h);
        st.srcKind = 'mask';
        if (!flowUrl) { loadSnow(function () { finish(key); }); return; }
        loadImage(flowUrl, function (e2, img2) {
          if (!e2 && img2) { try { st.tex2 = uploadTex(S.gl, img2); } catch (e3) { st.tex2 = null; } }
          loadSnow(function () { finish(key); });
        });
      } catch (e) { fallback(e); }
    });"""
rep(old, new, 1, 'startLoad snow')

# snowPool 를 pool.snow 로 넘겨 buildParticles 가 쓰게
old = """    function finish(k) {
      var stx = getSet(k);
      stx.state = 'ready';
      stx.particles = buildParticles(k, DEF[k], stx.pool);"""
rep(old, """    function finish(k) {
      var stx = getSet(k);
      stx.state = 'ready';
      if (stx.snowPool && stx.snowPool.length) { stx.pool.snow = stx.snowPool; stx.pool.gw = 512; stx.pool.gh = 288; }
      stx.particles = buildParticles(k, DEF[k], stx.pool);""", 1, 'finish snowPool')

# ── 4) buildParticles — snowdust · smoke ────────────────────
old = """        } else if (kind === 'firefly') {"""
rep(old, """        } else if (kind === 'snowdust') {   /* v5.6.40 설원: 눈밭 위 낮게 흐르는 바람 눈가루 (spindrift) — alive_mask.R 풀 */
          var qsd = pickPool(pool, 'snow', rnd, rnd(), rnd());
          p.u = qsd[0]; p.v = qsd[1]; p.life = 1.0 + rnd() * 1.3; p.dxw = -(70 + rnd() * 130); p.dyw = -(2 + rnd() * 22); p.rise = 0; p.sway = 12 + rnd() * 22; p.r = 2.4 + rnd() * 2.4; p.a = 0.34 + rnd() * 0.34;
        } else if (kind === 'smoke') {      /* v5.6.40 설원: 화로 6기 얇은 연기 (불꽃 풀에서 상승) */
          var qsm = pickPool(pool, 'fire', rnd);
          p.u = qsm[0]; p.v = qsm[1]; p.life = 1.7 + rnd() * 1.5; p.rise = 120 + rnd() * 180; p.drift = (rnd() - 0.55) * 70; p.r = 5.0 + rnd() * 5.0; p.a = 0.08 + rnd() * 0.09;
        } else if (kind === 'firefly') {""", 1, 'buildParticles winter kinds')

# ── 5) drawParticles — snowdust · smoke 렌더 ────────────────
old = "      if (p.k === 'gold' || p.k === 'spray' || p.k === 'ember' || p.k === 'dust') {"
rep(old, "      if (p.k === 'gold' || p.k === 'spray' || p.k === 'ember' || p.k === 'dust' || p.k === 'snowdust' || p.k === 'smoke') {", 1, 'drawParticles kinds')
old = """        } else {
          sx = bx0 + (age * p.dxw + Math.sin(age * 6.283 * p.sw + p.ph2) * p.sway) * k;
          sy = by0 + (age * p.dyw + Math.cos(age * 6.283 * p.sw + p.ph2) * p.sway * 0.5) * k;
          a = Math.sin(Math.PI * age) * (0.5 + 0.5 * Math.pow(Math.sin(t * 2.4 + p.ph2 * 4.0) * 0.5 + 0.5, 2.0)) * p.a; r = p.r * k; spr = sprites.silver;
        }"""
rep(old, """        } else if (p.k === 'snowdust') {   /* v5.6.40 설원 바람 눈가루 — 낮게 흐르며 사라짐 */
          sx = bx0 + (age * p.dxw + Math.sin(age * 6.283 * p.sw + p.ph2) * p.sway * k / Math.max(0.001, k)) * k;
          sy = by0 + (age * p.dyw + Math.cos(age * 6.283 * p.sw + p.ph2) * p.sway * 0.35) * k;
          a = Math.sin(Math.PI * Math.pow(age, 0.8)) * p.a * 0.9; r = p.r * k; spr = sprites.white;
        } else if (p.k === 'smoke') {       /* v5.6.40 설원 화로 얇은 연기 */
          sx = bx0 + (Math.sin(age * 4.2 + p.ph2 * 2.0) * 16 + age * p.drift) * k;
          sy = by0 - age * p.rise * k;
          a = Math.sin(Math.PI * Math.pow(age, 0.85)) * p.a; r = p.r * (0.5 + age * 1.3) * k; spr = sprites.silver;
        } else {
          sx = bx0 + (age * p.dxw + Math.sin(age * 6.283 * p.sw + p.ph2) * p.sway) * k;
          sy = by0 + (age * p.dyw + Math.cos(age * 6.283 * p.sw + p.ph2) * p.sway * 0.5) * k;
          a = Math.sin(Math.PI * age) * (0.5 + 0.5 * Math.pow(Math.sin(t * 2.4 + p.ph2 * 4.0) * 0.5 + 0.5, 2.0)) * p.a; r = p.r * k; spr = sprites.silver;
        }""", 1, 'drawParticles winter branch')

# ── 6) 설원 레이어 함수들 (frame 앞에 삽입) ─────────────────
old = "  /* ── 프레임 ── */\n  function frame(t, bg, mapKey, active) {"
rep(old, """  /* ══════════ v5.6.40 🌨️ 설원 레이어 (0 크레딧 · 전부 절차 생성) ══════════ */
  function makeFootSprites() {
    function mk(side) {
      var c = document.createElement('canvas'); c.width = c.height = 64; var g = c.getContext('2d');
      if (!g) return c;
      var gr = g.createRadialGradient(32, 35, 2, 32, 35, 27);
      gr.addColorStop(0.0, 'rgba(22,40,70,0.60)'); gr.addColorStop(0.56, 'rgba(28,50,84,0.46)'); gr.addColorStop(1.0, 'rgba(30,52,84,0)');
      g.fillStyle = gr; g.beginPath(); g.ellipse(32, 35, 13.5, 26.5, 0, 0, 6.2832); g.fill();
      g.beginPath(); g.ellipse(32 + (side ? 2 : -2), 17, 9.5, 8.5, 0, 0, 6.2832); g.fill();
      g.lineWidth = 2.2; g.strokeStyle = 'rgba(228,244,255,0.40)';
      g.beginPath(); g.ellipse(32, 35, 14, 27, 0, 0, 6.2832); g.stroke();
      g.fillStyle = 'rgba(244,252,255,0.55)';
      g.beginPath(); g.arc(27 + (side ? 2 : -2), 19, 1.7, 0, 6.2832); g.fill();
      g.beginPath(); g.arc(37 - (side ? 1 : -1), 46, 1.4, 0, 6.2832); g.fill();
      return c;
    }
    return { L: mk(0), R: mk(1) };
  }
  function winterReset(key) {
    WINTER.key = key; WINTER.prints.length = 0; WINTER.breaths.length = 0; WINTER.tracked = {};
    WINTER.stats = { stamps: 0, denied: 0, snowflakes: 0, breaths: 0, printsDrawn: 0 };
  }
  /* 발자국 — 캐릭터·동료·몹·NPC 가 world px 120 이동할 때마다 좌/우 번갈아 · 눈밭(alive_mask.R>127)에서만 */
  function winterFootprints(st, D, t, actors) {
    if (!actors || !actors.length) return;
    var W = D.world[0], H = D.world[1], grid = st.snowGrid;
    var maxP = S.lite ? WINTER_POOL_LITE : WINTER_POOL_MAX;
    if (!WINTER.spr) WINTER.spr = makeFootSprites();
    for (var ai = 0; ai < actors.length; ai++) {
      var a = actors[ai]; if (!a || a.u == null || a.v == null) continue;
      var tr = WINTER.tracked[a.id];
      if (!tr) { WINTER.tracked[a.id] = { u: a.u, v: a.v, acc: 0, foot: 0, nextB: t + 1.2 + ((a.id.length * 37) % 30) / 10 }; continue; }
      var du = a.u - tr.u, dv = a.v - tr.v;
      if (Math.abs(du) > 0.25 || Math.abs(dv) > 0.25) { tr.u = a.u; tr.v = a.v; tr.acc = 0; continue; }   // 순간이동/맵 전환 가드
      var dxw = du * W, dyw = dv * H, dist = Math.sqrt(dxw * dxw + dyw * dyw);
      tr.u = a.u; tr.v = a.v;
      if (dist <= 0.0001) continue;
      tr.acc += dist;
      if (tr.acc < WINTER_STEP_PX) continue;
      tr.acc = 0;
      if (!snowAtUV(grid, a.u, a.v)) { WINTER.stats.denied++; continue; }   // 설원(상단 10행 눈밭·광장 밖)에서만
      var nx = dxw / dist, ny = dyw / dist;
      var side = (tr.foot++ & 1) ? 1 : -1;
      var off = WINTER_FOOT_PX * side * (0.85 + ((tr.foot * 13) % 7) * 0.05);
      var pu = a.u + (-ny * off) / W, pv = a.v + (nx * off) / H;
      var life = 4.0 + ((tr.foot * 17) % 21) / 10;   // 4.0 ~ 6.0s
      if (WINTER.prints.length >= maxP) WINTER.prints.shift();
      WINTER.prints.push({ u: pu, v: pv, rot: Math.atan2(ny * H, nx * W) - Math.PI / 2 + (((tr.foot * 7) % 9) - 4) * 0.035, side: side, age: 0, life: life, sc: 0.92 + ((tr.foot * 11) % 5) * 0.04, stamp: !!(tr.foot & 1) });
      WINTER.stats.stamps++;
    }
  }
  function winterDrawPrints(t, bg, D, dt) {
    var g = S.ctx; if (!g || !WINTER.spr) return 0;
    var W = D.world[0], H = D.world[1], k = bg.bgW / W;
    var vw = (typeof innerWidth !== 'undefined' ? innerWidth : bg.bgW), vh = (typeof innerHeight !== 'undefined' ? innerHeight : bg.bgH);
    var n = 0;
    for (var i = WINTER.prints.length - 1; i >= 0; i--) {
      var p = WINTER.prints[i]; p.age += dt;
      if (p.age >= p.life) { WINTER.prints.splice(i, 1); continue; }
      var sx = bg.bx + p.u * bg.bgW, sy = bg.by + p.v * bg.bgH;
      if (sx < -80 || sy < -80 || sx > vw + 80 || sy > vh + 80) continue;
      var tail = p.life - p.age;
      var fade = tail < 1.5 ? (tail / 1.5) : 1;
      var grow = 1 + 0.06 * (p.age / p.life);
      var size = 128 * k * p.sc * grow;          // ~0.31 wu 발자국
      var spr = p.side < 0 ? WINTER.spr.L : WINTER.spr.R;
      g.save(); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 0.95 * fade;
      g.translate(sx, sy); g.rotate(p.rot);
      g.drawImage(spr, -size / 2, -size / 2, size, size);
      g.restore(); n++;
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    WINTER.stats.printsDrawn = n;
    return n;
  }
  /* 2겹 대각선 눈빨 — 원경(느린 흐린 큰 눈송이) + 근경(빠른 얇은 눈발) · 하단 5행 40% → 위로 100% · lite 근경 생략 */
  function winterSnowfall(t, bg, D, W, H, dpr, lite) {
    var g = S.ctx; if (!g) return 0;
    var vw = (typeof innerWidth !== 'undefined' ? innerWidth : W), vh = (typeof innerHeight !== 'undefined' ? innerHeight : H);
    var NF = 120, NN = lite ? 0 : 120, cnt = 0;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.globalCompositeOperation = 'source-over';
    function h31(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
    function dens(vy) { return vy <= 0.6667 ? 1.0 : (0.40 + 0.60 * (0.6667 / Math.max(0.0001, vy) - 0.6667) / 0.3333); }
    function layer(n, near) {
      var spdY = near ? 560 : 300, wind = near ? -250 : -128, len = near ? 9.5 : 0, rad = near ? 1.5 : 1.7;
      for (var i = 0; i < n; i++) {
        var a1 = h31(i * 3.1 + (near ? 50 : 0)), a2 = h31(i * 7.3 + (near ? 91 : 0)), a3 = h31(i * 5.7 + 13.0), a4 = h31(i * 9.1 + 3.0);
        var x = ((a1 * vw + t * wind * (0.85 + a4 * 0.4) + Math.sin(t * 0.9 + a3 * 6.283) * 28) % vw + vw) % vw;
        var y = ((a2 * vh + t * spdY * (0.8 + a3 * 0.45)) % (vh + 60) + (vh + 60)) % (vh + 60) - 30;
        var uvx = (x - bg.bx) / bg.bgW, uvy = (y - bg.by) / bg.bgH;
        if (uvx < 0.01 || uvx > 0.99 || uvy < 0.01 || uvy > 0.99) continue;      // 마스크(맵) 밖 = 0%
        if (a4 > dens(uvy)) continue;                                            // 하단 5행 40% → 위로 100%
        var al = near ? (0.34 + a3 * 0.34) : (0.20 + a3 * 0.26);
        g.globalAlpha = al;
        if (near) {
          g.strokeStyle = 'rgba(236,246,255,0.95)'; g.lineWidth = 1.15 + a3 * 0.5; g.lineCap = 'round';
          g.beginPath(); g.moveTo(x, y); g.lineTo(x + (wind / spdY) * len, y + len); g.stroke();
        } else {
          g.fillStyle = 'rgba(226,240,255,0.92)';
          g.beginPath(); g.arc(x, y, rad * (0.7 + a3 * 0.6), 0, 6.2832); g.fill();
        }
        cnt++;
      }
    }
    layer(NF, false); if (!lite) layer(NN, true);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    WINTER.stats.snowflakes = cnt;
    return cnt;
  }
  /* 입김(숨결) — 3~5초마다 머리 위로 4점 흰 김 1줄기 (0.7초 상승·확산·소멸) */
  function winterBreath(t, bg, D, actors) {
    var g = S.ctx; if (!g || !actors) return 0;
    var W = D.world[0], H = D.world[1], k = bg.bgW / W;
    var vw = (typeof innerWidth !== 'undefined' ? innerWidth : bg.bgW), vh = (typeof innerHeight !== 'undefined' ? innerHeight : bg.bgH);
    for (var ai = 0; ai < actors.length; ai++) {
      var a = actors[ai]; if (!a || a.u == null) continue;
      var tr = WINTER.tracked[a.id]; if (!tr) continue;
      if (t >= tr.nextB) {
        tr.nextB = t + 3.0 + (tr.foot * 29 % 20) / 10;   // 3~5초
        if (tr.nextB > t + 5) tr.nextB = t + 3.4;
        WINTER.breaths.push({ u: a.u, v: a.v, t0: t, seed: (tr.foot * 13) % 7 });
        WINTER.stats.breaths++;
        if (WINTER.breaths.length > 24) WINTER.breaths.shift();
      }
    }
    var n = 0;
    for (var i = WINTER.breaths.length - 1; i >= 0; i--) {
      var b = WINTER.breaths[i], age = t - b.t0;
      if (age < 0 || age > 0.7) { if (age > 0.7) WINTER.breaths.splice(i, 1); continue; }
      var sx = bg.bx + b.u * bg.bgW, sy = bg.by + b.v * bg.bgH - 232 * k;   // 머리 부근
      var fade = 1 - age / 0.7;
      g.globalCompositeOperation = 'lighter';
      for (var j = 0; j < 4; j++) {
        var ph = j * 0.16 + b.seed * 0.03;
        var yy = sy - age * (26 + j * 9), xx = sx + Math.sin(age * 8 + j * 1.7 + b.seed) * (4 + j * 2.4) + (age * 16 * (b.seed % 2 ? 1 : -1));
        var rr = (2.2 + j * 1.5) + age * 9;
        if (xx < -30 || yy < -30 || xx > vw + 30 || yy > vh + 30) continue;
        g.globalAlpha = Math.min(1, fade * fade * 0.42);
        g.fillStyle = 'rgba(232,244,255,1)';
        g.beginPath(); g.arc(xx, yy, rr, 0, 6.2832); g.fill(); n++;
      }
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    return n;
  }

  /* ── 프레임 ── */
  function frame(t, bg, mapKey, active, extra) {""", 1, 'winter fns')

# ── 7) frame 본문 — winter 렌더 호출 + 맵 변경 리셋 ─────────
old = """    var pcount = drawParticles(st, D, t, bg);
    S.frames++; S.drawnAt = Date.now(); S.pcount = pcount;"""
rep(old, """    var pcount = drawParticles(st, D, t, bg);
    if (D.winter) {
      try {
        if (WINTER.key !== mapKey) winterReset(mapKey);
        var dtW = Math.min(0.1, Math.max(0, t - (WINTER.lastT || t))); WINTER.lastT = t;
        var actorsW = (extra && extra.actors) || null;
        winterFootprints(st, D, t, actorsW);
        var nfp = winterDrawPrints(t, bg, D, dtW);
        var nsf = winterSnowfall(t, bg, D, w, h, dpr, S.lite);
        var nbr = winterBreath(t, bg, D, actorsW);
        pcount += (nfp ? 0 : 0);
        S.winterDrawn = { prints: nfp, snowflakes: nsf, breath: nbr };
      } catch (eW) { S.winErr = String(eW && eW.message || eW); }
    }
    S.frames++; S.drawnAt = Date.now(); S.pcount = pcount;""", 1, 'frame winter call')

# ── 8) info/API ──────────────────────────────────────────────
old = "    configure: configure, setLite: setLite, preload: preload, frame: frame, info: info, ready: ready, dispose: dispose"
rep(old, "    configure: configure, setLite: setLite, preload: preload, frame: frame, info: info, ready: ready, dispose: dispose,\n    winterInfo: function () { var st = S.cur ? S.sets[S.cur] : null; return { key: WINTER.key, prints: WINTER.prints.length, tracked: Object.keys(WINTER.tracked).length, snowReady: !!(st && st.snowReady), grid: st && st.snowGrid ? [st.snowGrid.w, st.snowGrid.h] : null, drawn: S.winterDrawn || null, stats: WINTER.stats, err: S.winErr || null }; }", 1, 'api winterInfo')

open(P, 'w', encoding='utf-8').write(s)
print('env_alive patch ok, bytes', len(s))
