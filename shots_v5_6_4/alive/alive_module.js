/* ═════════════ v5.6.4 — ① 태초의 섬 «살아있는 바람·물» 라이브 셰이더 오버레이 (0 크레딧 · WebGL) ═════════════
   · 프리뷰(preview_island_alive_shader/build_preview.py) 마스크 규칙·파라미터 계승 → 라이브 4×4 맵 좌표로 재계산한
     assets/island_alive_base.webp(2688×1512, 잎 실루엣 확장색) · island_alive_mask.png(R 수관·G 잔디·B 물·A 물내부가중치) · island_alive_flow.png(R fx·G fy·B 폭포·A 바다)
   · 화면 전체 WebGL 캔버스가 배경(#bgPlane)과 같은 bg 아핀(bx,by,bgW,bgH)으로 «마스크 영역만» 다시 그려 덮는다 →
     건물·지붕·다리·돌·흙길은 마스크 0 = 원본 DOM 타일 0.0px 고정 (discard)
   · 흩날리는 잎사귀 36개 = 2D 캔버스 파티클 (6초 주기 루프) · 저부하(DPR ≤ 1.25, 물/잎 마스크만 셰이더 연산) */
const ISLAND_ALIVE = { on: true, ready: false, error: null, dpr: 1, gl: null, prog: null, buf: null, loc: null, tex: {}, ctx2d: null, leaves: __LEAVES_JSON__, frames: 0, lastMs: 0, drawnAt: 0, probe: false, inited: false };
const ALIVE_VS = 'attribute vec2 aPos; varying vec2 vScr; void main(){ vScr = vec2(aPos.x*0.5+0.5, 0.5 - aPos.y*0.5); gl_Position = vec4(aPos,0.0,1.0); }';
const ALIVE_FS = [
'#ifdef GL_FRAGMENT_PRECISION_HIGH', 'precision highp float;', '#else', 'precision mediump float;', '#endif',
'varying vec2 vScr;',
'uniform sampler2D uBase, uMask, uFlow;',
'uniform vec2 uRes, uOff, uBg, uRef;',
'uniform float uTime, uPx;',
'const float TAU = 6.28318530718;',
'void main(){',
'  vec2 css = (vScr * uRes) / uPx;',
'  vec2 uv = (css - uOff) / uBg;',
'  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) discard;',
'  vec4 M = texture2D(uMask, uv);',
'  float aC = M.r, aG = M.g, aW = M.b, iw = M.a;',
'  if (aC + aG + aW < 0.004) discard;',
'  vec4 F = texture2D(uFlow, uv);',
'  vec2 fd = F.rg * 2.0 - 1.0;',
'  float fdl = length(fd);',
'  if (fdl < 0.001) { fd = vec2(1.0, 0.0); } else { fd /= fdl; }',
'  float wf_m = F.b;',
'  float sea_m = F.a;',
'  float riv_m = clamp(aW - sea_m - wf_m, 0.0, 1.0);',
'  float t = uTime;',
'  float w1 = TAU / 6.0, w2 = w1 * 2.0, w3 = w1 * 3.0, w4 = w1 * 4.0, w5 = w1 * 5.0, w6 = w1 * 6.0, w8 = w1 * 8.0;',
'  vec2 p = uv * uRef;',
'  vec2 WIND = vec2(0.9290, 0.3698);',
'  vec2 PERP = vec2(-0.3698, 0.9290);',
'  float q = dot(p, WIND);',
'  float r = dot(p, PERP);',
'  float s1 = sin(TAU / 180.0 * q - w1 * t + 0.4);',
'  float s2 = sin(TAU / 76.0 * q - w2 * t + 1.2);',
'  float s3 = sin(TAU / 52.0 * r + TAU / 140.0 * q - w3 * t + 2.4);',
'  float sw = 0.56 * s1 + 0.30 * s2 + 0.22 * s3;',
'  float flt = sin(TAU / 38.0 * q - w4 * t + 0.9);',
'  vec3 col = texture2D(uBase, uv).rgb;',
'  float lum = max(col.r, max(col.g, col.b));',
'  float lum_w2 = smoothstep(0.82, 1.0, lum);',
'  if (aW > 0.002) {',
'    float dwx = 0.0, dwy = 0.0;',
'    float seaRipSin = 0.0, seaRip = 1.0, spark = 0.0, rw1 = 0.0, f1 = 0.0, fall1 = 0.0, fall2 = 0.0, fw1 = 0.0;',
'    if (sea_m > 0.002) {',
'      float u1 = TAU / 55.0 * (p.x * 0.82 + p.y * 0.57) - w1 * t + 0.3;',
'      float u2 = TAU / 31.0 * (-p.x * 0.45 + p.y * 0.89) - w2 * t + 1.4;',
'      dwx += sea_m * 0.95 * (0.62 * sin(u1) + 0.38 * cos(u2));',
'      dwy += sea_m * 0.95 * (0.62 * cos(u1) + 0.38 * sin(u2));',
'      seaRipSin = sin(u1 + 0.9); seaRip = 1.0 + 0.045 * seaRipSin;',
'      float gA = pow(clamp(sin(TAU / 21.0 * (p.x * 0.80 + p.y * 0.60) - w4 * t + 0.2), 0.0, 1.0), 16.0);',
'      float gB = pow(clamp(sin(TAU / 14.0 * (-p.x * 0.45 + p.y * 0.89) - w5 * t + 2.6), 0.0, 1.0), 14.0);',
'      float gC = pow(clamp(sin(TAU / 9.0 * (p.x * 0.20 - p.y * 0.98) - w6 * t + 1.1), 0.0, 1.0), 6.0);',
'      float cl1 = smoothstep(0.30, 0.86, 0.5 + 0.5 * sin(TAU / 260.0 * (p.x * 0.9 - p.y * 0.42) - w1 * t + 1.7));',
'      float cl2 = smoothstep(0.10, 0.60, 0.5 + 0.5 * sin(TAU / 130.0 * (p.x * 0.35 + p.y * 0.94) + w2 * t + 0.4));',
'      spark = gA * gB * (0.45 + 0.55 * gC) * cl1 * cl2 * sea_m * 1.15;',
'    }',
'    if (riv_m > 0.002) {',
'      float qf = dot(p, fd);',
'      float rf = dot(p, vec2(-fd.y, fd.x));',
'      float rk1 = TAU / 24.0 * qf + 0.30 * rf - w4 * t + 0.6;',
'      float rk2 = TAU / 12.0 * qf - 0.45 * rf - w5 * t + 1.9;',
'      rw1 = sin(rk1);',
'      float rw2 = sin(rk2);',
'      float dlong = 1.15 * (0.60 * rw1 + 0.40 * rw2);',
'      float dperp = 1.15 * 0.40 * cos(rk1);',
'      dwx += riv_m * (fd.x * dlong - fd.y * dperp);',
'      dwy += riv_m * (fd.y * dlong + fd.x * dperp);',
'      float streak = smoothstep(0.45, 0.9, 0.5 + 0.5 * sin(0.55 * rf + 0.10 * qf - w4 * t + 1.0));',
'      f1 = smoothstep(0.62, 0.96, 0.5 + 0.5 * rw1) * streak;',
'    }',
'    if (wf_m > 0.002) {',
'      float qf = dot(p, fd);',
'      float rf = dot(p, vec2(-fd.y, fd.x));',
'      float fk1 = TAU / 26.0 * qf + 0.30 * rf - w4 * t + 0.1;',
'      float fk2 = TAU / 17.0 * qf - 0.20 * rf - w5 * t + 1.1;',
'      fw1 = sin(fk1);',
'      float fw2 = sin(fk2);',
'      float dlong = 0.95 * (0.60 * fw1 + 0.40 * fw2);',
'      float dperp = 0.50 * cos(fk1);',
'      dwx += wf_m * (fd.x * dlong - fd.y * dperp);',
'      dwy += wf_m * (fd.y * dlong + fd.x * dperp);',
'      float wob = 0.55 * sin(0.34 * rf - w3 * t + 0.4);',
'      fall1 = sin(TAU / 7.0 * qf + wob - w5 * t + 0.3);',
'      fall2 = sin(TAU / 4.5 * qf - 0.8 * wob - w8 * t + 1.4);',
'    }',
'    vec3 wcol = texture2D(uBase, uv - vec2(dwx, dwy) * iw / uRef).rgb;',
'    wcol *= 1.0 + (seaRip - 1.0) * sea_m;',
'    wcol += vec3(1.0, 0.97, 0.86) * spark;',
'    wcol *= 1.0 + 0.03 * rw1 * riv_m;',
'    wcol += vec3(0.95, 0.995, 1.0) * (f1 * riv_m * 0.16 * (0.06 + 0.94 * lum_w2));',
'    wcol *= 1.0 + 0.085 * fall1 * wf_m;',
'    wcol *= 1.0 + 0.05 * fall2 * wf_m;',
'    float fstr = smoothstep(0.30, 0.90, 0.5 + 0.5 * fall1);',
'    float fw_f = smoothstep(0.55, 0.95, 0.5 + 0.5 * fw1) * (0.50 + 0.50 * fstr);',
'    wcol += vec3(0.95, 0.995, 1.0) * (fw_f * wf_m * 0.26 * (0.10 + 0.90 * lum_w2));',
'    col = mix(col, wcol, aW);',
'  }',
'  if (aG > 0.002) {',
'    vec2 dg = 1.5 * aG * (WIND * sw + PERP * (0.14 * flt));',
'    col = mix(col, texture2D(uBase, uv - dg / uRef).rgb, aG);',
'  }',
'  if (aC > 0.002) {',
'    vec2 dc = 3.0 * aC * (WIND * sw + PERP * (0.30 * flt));',
'    col = mix(col, texture2D(uBase, uv - dc / uRef).rgb, aC);',
'  }',
'  float alpha = clamp(max(aW, max(aG, aC)), 0.0, 1.0);',
'  gl_FragColor = vec4(col * alpha, alpha);',
'}'
].join('\n');
function aliveLoadTex(gl, url, cb) {
  const img = new Image();
  img.onload = function () {
    try {
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      cb(null, tex, img.naturalWidth, img.naturalHeight);
    } catch (e) { cb(e); }
  };
  img.onerror = function () { cb(new Error('img ' + url)); };
  img.src = url;
}
function islandAliveInit() {
  const A = ISLAND_ALIVE;
  if (A.inited) return A.ready;
  A.inited = true;
  try {
    const cv = document.getElementById('islandAlive');
    if (!cv) return false;
    A.dpr = Math.min(Math.max(window.devicePixelRatio || 1, 1), 1.25);
    const opts = { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false, powerPreference: 'low-power' };
    let gl = null;
    try { gl = cv.getContext('webgl', opts) || cv.getContext('experimental-webgl', opts); } catch (e) { gl = null; }
    if (!gl) { A.error = 'no_webgl'; A.on = false; return false; }
    A.gl = gl;
    const mk = function (type, src) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const vs = mk(gl.VERTEX_SHADER, ALIVE_VS), fs = mk(gl.FRAGMENT_SHADER, ALIVE_FS);
    const prog = gl.createProgram();
    gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { A.error = 'link:' + (gl.getProgramInfoLog(prog) || '').slice(0, 160); A.on = false; return false; }
    A.prog = prog;
    A.loc = { aPos: gl.getAttribLocation(prog, 'aPos'), uBase: gl.getUniformLocation(prog, 'uBase'), uMask: gl.getUniformLocation(prog, 'uMask'), uFlow: gl.getUniformLocation(prog, 'uFlow'),
      uRes: gl.getUniformLocation(prog, 'uRes'), uOff: gl.getUniformLocation(prog, 'uOff'), uBg: gl.getUniformLocation(prog, 'uBg'), uRef: gl.getUniformLocation(prog, 'uRef'), uTime: gl.getUniformLocation(prog, 'uTime'), uPx: gl.getUniformLocation(prog, 'uPx') };
    A.buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, A.buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const lv = document.getElementById('islandLeaves');
    A.ctx2d = lv ? lv.getContext('2d') : null;
    let need = 3, failed = false;
    const done = function (err, key, tex) {
      if (failed) return;
      if (err) { failed = true; A.error = String(err && err.message || err); A.on = false; return; }
      A.tex[key] = tex; need--;
      if (need === 0) { A.ready = true; }
    };
    aliveLoadTex(gl, 'assets/island_alive_base.webp', function (e, t) { done(e, 'base', t); });
    aliveLoadTex(gl, 'assets/island_alive_mask.png', function (e, t) { done(e, 'mask', t); });
    aliveLoadTex(gl, 'assets/island_alive_flow.png', function (e, t) { done(e, 'flow', t); });
    return true;
  } catch (e) { A.error = String(e && e.message || e); A.on = false; return false; }
}
function aliveBind(gl, A, w, h, bx, by, bgW, bgH, t) {
  gl.useProgram(A.prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, A.buf);
  gl.enableVertexAttribArray(A.loc.aPos);
  gl.vertexAttribPointer(A.loc.aPos, 2, gl.FLOAT, false, 0, 0);
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, A.tex.base); gl.uniform1i(A.loc.uBase, 0);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, A.tex.mask); gl.uniform1i(A.loc.uMask, 1);
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, A.tex.flow); gl.uniform1i(A.loc.uFlow, 2);
  gl.uniform2f(A.loc.uRes, w, h);
  gl.uniform2f(A.loc.uOff, bx, by);
  gl.uniform2f(A.loc.uBg, bgW, bgH);
  gl.uniform2f(A.loc.uRef, 1344, 756);
  gl.uniform1f(A.loc.uPx, A.dpr);
  gl.uniform1f(A.loc.uTime, ((t % 6) + 6) % 6);
  gl.viewport(0, 0, w, h);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
function islandAliveDraw(t, bg) {
  const A = ISLAND_ALIVE; if (!A.gl || !A.ready || !A.prog) return;
  const cv = document.getElementById('islandAlive'), lv = document.getElementById('islandLeaves');
  const w = Math.max(1, Math.round(innerWidth * A.dpr)), h = Math.max(1, Math.round(innerHeight * A.dpr));
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  if (lv && (lv.width !== w || lv.height !== h)) { lv.width = w; lv.height = h; }
  const gl = A.gl;
  aliveBind(gl, A, w, h, bg.bx, bg.by, bg.bgW, bg.bgH, t);
  /* 2D 잎사귀 파티클 — 6초 주기 루프(페이드 인/아웃) */
  const g = A.ctx2d; if (!g) return;
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h);
  g.setTransform(A.dpr, 0, 0, A.dpr, 0, 0);
  const W = innerWidth, H = innerHeight, bx = bg.bx, by = bg.by, bw = bg.bgW, bh = bg.bgH;
  const sc = bw / 1344;
  const tt = ((t % 6) + 6) % 6;
  for (let i = 0; i < A.leaves.length; i++) {
    const p = A.leaves[i];
    const age = (tt + p[12]) % 6;
    let env = Math.sin(Math.PI * age / 6); if (env <= 0.01) continue; env = Math.pow(env, 0.9);
    const ph = 6.2831853 * p[5] * age / 6 + p[6];
    const x = p[0] + p[2] * age + (-0.3698) * p[4] * Math.sin(ph);
    const y = p[1] + p[3] * age + (0.9290) * p[4] * Math.sin(ph);
    const sx = bx + (x / 1344) * bw, sy = by + (y / 756) * bh;
    const L = p[9] * sc, Wd = p[10] * sc;
    if (sx < -L * 2.5 || sy < -L * 2.5 || sx > W + L * 2.5 || sy > H + L * 2.5) continue;
    g.save(); g.translate(sx, sy); g.rotate(p[7] + p[8] * age); g.globalAlpha = env * p[13];
    g.fillStyle = 'rgb(' + Math.round(p[11][0] * 255) + ',' + Math.round(p[11][1] * 255) + ',' + Math.round(p[11][2] * 255) + ')';
    g.beginPath(); g.moveTo(-L, 0); g.quadraticCurveTo(0, -Wd * 1.25, L, 0); g.quadraticCurveTo(0, Wd * 1.25, -L, 0); g.closePath(); g.fill();
    g.restore();
  }
}
function updateIslandAlive(t, rawDt) {
  const A = ISLAND_ALIVE; const cv = document.getElementById('islandAlive'), lv = document.getElementById('islandLeaves');
  if (!cv || !lv) return;
  const bg = state.island && state.island.bg;
  const active = !!(A.on && A.ready && state.playing && state.view === 'battle' && state.map === 'island' && bg && bg.bgW > 0 && bg.bgH > 0);
  if (!active) { if (cv.style.display !== 'none') { cv.style.display = 'none'; lv.style.display = 'none'; } return; }
  if (cv.style.display !== 'block') { cv.style.display = 'block'; lv.style.display = 'block'; islandAliveDraw(t, bg); }
  if (A.probe) return;
  const t0 = performance.now();
  try { islandAliveDraw(t, bg); } catch (e) { A.error = String(e && e.message || e); A.on = false; }
  A.frames++; A.lastMs = +(performance.now() - t0).toFixed(2); A.drawnAt = Date.now(); A._t = t;
}
/* 검증용 — 임의 시각 tSec 의 셰이더를 «전체 맵 uv = 화면 uv» 로 1프레임 렌더해 지정 uv 픽셀 RGBA 를 읽는다 (실제 프레임은 다음 animate 에서 원복) */
function aliveProbe(uvs, tSec) {
  const A = ISLAND_ALIVE; if (!A.gl || !A.ready || !A.prog) return null;
  const cv = document.getElementById('islandAlive');
  const w = Math.max(1, Math.round(innerWidth * A.dpr)), h = Math.max(1, Math.round(innerHeight * A.dpr));
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  A.probe = true;
  try {
    aliveBind(A.gl, A, w, h, 0, 0, innerWidth, innerHeight, tSec);
    const out = [];
    for (let i = 0; i < uvs.length; i++) {
      const ux = uvs[i][0], uy = uvs[i][1];
      const px = Math.max(0, Math.min(w - 1, Math.round(ux * w))), py = Math.max(0, Math.min(h - 1, Math.round((1 - uy) * h)));
      const buf = new Uint8Array(4);
      A.gl.readPixels(px, py, 1, 1, A.gl.RGBA, A.gl.UNSIGNED_BYTE, buf);
      out.push([buf[0], buf[1], buf[2], buf[3]]);
    }
    return out;
  } catch (e) { return { error: String(e && e.message || e) }; }
  finally { A.probe = false; }
}
