#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.11 — 타격·스킬 VFX 전면 리디자인 패치 (0 크레딧 · 프로시저럴 CanvasTexture)
index.html 에 정확히 한 번씩만 매칭되는 앵커로 교체하고, 매칭 실패 시 아무것도 쓰지 않는다."""
import re, sys, io

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
src = io.open(P, encoding='utf-8').read()
orig = src

def rep(old, new, n=1):
    global src
    c = src.count(old)
    if c != n:
        raise SystemExit('ANCHOR COUNT %d != %d :: %r' % (c, n, old[:120]))
    src = src.replace(old, new)

# ══════ 1. 버전 배지 3D · v5.6.11 ══════
rep('<title>《JIU ONLINE》 3D · v5.6.10 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.11 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.10</span>', '<span class="hud-badge">3D · v5.6.11</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.10</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.11</div>')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.10 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.10 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.11 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.11 · ' + label);")

# ══════ 2. FX 블록 전면 교체 (const fxList ~ spawnSkillVfx 끝, spawnProjectile 앞까지) ══════
a_start = src.index('const fxList = [];\nfunction initFxGeo() {')
a_end = src.index('function spawnProjectile(x0, z0, y0, x1, z1, y1, colorHex, dur, onHit) {')
old_block = src[a_start:a_end]
assert 'function spawnSkillVfx(u, e, c, hitY)' in old_block and 'function spawnRing(' in old_block and len(old_block) > 4000

NEW_BLOCK = r'''const fxList = [];
function initFxGeo() {
  if (!_ringUnitGeo) _ringUnitGeo = new THREE.RingGeometry(0.80, 1.0, 44);
  if (!_ringThinGeo) _ringThinGeo = new THREE.RingGeometry(0.93, 1.0, 60);   // v4.6 레거시 지오(검증 호환용 보존 · v5.6.11 렌더는 평면 텍스처)
  if (!_pillarGeo) _pillarGeo = new THREE.CylinderGeometry(0.15, 0.25, 1.15, 18, 1, true);
  if (!_fxRingGeo) _fxRingGeo = new THREE.RingGeometry(0.20, 0.32, 32);
  if (!_sparkTex) _sparkTex = makeSoftDotTex();
}

/* ═════════════ v5.6.11 — 타격·스킬 임팩트 VFX 전면 리디자인 (0 크레딧 · 프로시저럴 2D 페인팅 CanvasTexture 1회 생성 공유) ═════════════
   v5.6.10: RingGeometry + MeshBasicMaterial 단색 Additive 링(하드 엣지) + 단일 원 스파크 → 화면에 속 빈 흰 동그라미 2~3겹.
   v5.6.11: 캔버스에 붓결·파열·불티를 그린 텍스처를 한 번만 만들어 모든 링·아크·섬광·불티가 공유 (외부 이미지 0 · 과금 0).
     · ringSoft   충격파 링 — 중심 투명 → 좁고 밝은 선두 밴드 → 안쪽 잔광, 각도별 파열 갭, 바깥으로 튀는 불티 파편
     · ringThin   초슬림 림 — 날카로운 선두선 + 미세 부스러기 (레벨업·약한 충격파)
     · arcR/arcL  초승달 베기 — 안쪽 칼날 백열선, 바깥으로 쏟아지는 붓빠리 파편, 한쪽 끝이 더 두껍고 뾰족한 비대칭 (좌/우 스윙 미러)
     · star       코어 섬광 — 2겹 밝은 중심 + 비정형 별빛 광선
     · ember      불티 — 둥근 점이 아닌 물방울·불꽃 부스러기
   state.lite(절전)에서는 코어 이중 레이어·아크 비대칭·스핀·불티 텍스처를 생략해 드로우콜과 GPU 부하를 유지한다. */
let _vfxTex = null, _vfxPlaneGeo = null;
function vfxRng(seed) { let s = seed >>> 0; return function () { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function vfxCtx(S) { const c = document.createElement('canvas'); c.width = c.height = S; return { c: c, g: c.getContext('2d') }; }
function vfxTexture(c) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
  t.needsUpdate = true;
  return t;
}
function lightenHex(hex, t) {
  const r = (hex >> 16) & 255, gg = (hex >> 8) & 255, b = hex & 255;
  const m = function (v) { return Math.round(v + (255 - v) * t); };
  return (m(r) << 16) | (m(gg) << 8) | m(b);
}
function makeVfxRingTex(thin) {
  const S = 512, o = vfxCtx(S), g = o.g, rnd = vfxRng(thin ? 0x51a7c3 : 0x09e3779);
  const cx = S / 2, cy = S / 2, R = S * 0.49;
  /* ① 방사형 밴드 — 중심은 완전 투명, 선두 밴드만 밝고 안쪽으로 잔광이 풀린다 */
  const gr = g.createRadialGradient(cx, cy, 0, cx, cy, R);
  if (thin) {
    gr.addColorStop(0.00, 'rgba(255,255,255,0)'); gr.addColorStop(0.78, 'rgba(255,255,255,0)');
    gr.addColorStop(0.865, 'rgba(255,255,255,0.10)'); gr.addColorStop(0.905, 'rgba(255,255,255,0.66)');
    gr.addColorStop(0.93, 'rgba(255,255,255,1)'); gr.addColorStop(0.952, 'rgba(255,255,255,0.58)');
    gr.addColorStop(0.982, 'rgba(255,255,255,0.10)'); gr.addColorStop(1.0, 'rgba(255,255,255,0)');
  } else {
    gr.addColorStop(0.00, 'rgba(255,255,255,0)'); gr.addColorStop(0.34, 'rgba(255,255,255,0)');
    gr.addColorStop(0.52, 'rgba(255,255,255,0.045)'); gr.addColorStop(0.66, 'rgba(255,255,255,0.13)');
    gr.addColorStop(0.76, 'rgba(255,255,255,0.30)'); gr.addColorStop(0.845, 'rgba(255,255,255,0.72)');
    gr.addColorStop(0.885, 'rgba(255,255,255,0.98)'); gr.addColorStop(0.915, 'rgba(255,255,255,0.74)');
    gr.addColorStop(0.955, 'rgba(255,255,255,0.26)'); gr.addColorStop(1.0, 'rgba(255,255,255,0)');
  }
  g.fillStyle = gr; g.fillRect(0, 0, S, S);
  /* ② 각도별 파열 갭 — destination-out 으로 링을 부숴 깨진 충격파로 */
  g.globalCompositeOperation = 'destination-out';
  const gaps = thin ? 12 : 20;
  for (let i = 0; i < gaps; i++) {
    const a = rnd() * Math.PI * 2, span = (thin ? 0.05 : 0.08) + rnd() * (thin ? 0.13 : 0.24);
    const rr = R * (0.885 + (rnd() - 0.5) * 0.035);
    g.strokeStyle = 'rgba(0,0,0,' + (0.35 + rnd() * 0.6).toFixed(3) + ')';
    g.lineWidth = (thin ? 3 : 7) + rnd() * (thin ? 5 : 18);
    g.lineCap = 'round';
    g.beginPath(); g.arc(cx, cy, rr, a, a + span); g.stroke();
  }
  /* 바깥쪽 얇은 방사 균열 갭 */
  for (let i = 0, n = thin ? 4 : 7; i < n; i++) {
    const a = rnd() * Math.PI * 2;
    g.strokeStyle = 'rgba(0,0,0,' + (0.35 + rnd() * 45 / 100).toFixed(3) + ')';
    g.lineWidth = 1 + rnd() * 2.2; g.lineCap = 'round';
    g.beginPath(); g.moveTo(cx + Math.cos(a) * R * 0.86, cy + Math.sin(a) * R * 0.86); g.lineTo(cx + Math.cos(a) * R * 0.985, cy + Math.sin(a) * R * 0.985); g.stroke();
  }
  /* ③ 붓결 하이라이트 — 선두 밴드를 따라 밝고 가는 호 스트로크 (lighter 로 겹쳐 밝힘) */
  g.globalCompositeOperation = 'lighter';
  g.lineCap = 'round';
  const strokes = thin ? 22 : 46;
  for (let i = 0; i < strokes; i++) {
    const a = rnd() * Math.PI * 2, span = 0.04 + rnd() * (thin ? 0.16 : 0.30);
    const rr = R * (0.86 + rnd() * (thin ? 0.075 : 0.06));
    g.strokeStyle = 'rgba(255,255,255,' + (0.22 + rnd() * 0.62).toFixed(3) + ')';
    g.lineWidth = (thin ? 1.2 : 1.8) + rnd() * (thin ? 2.6 : 5.2);
    g.beginPath(); g.arc(cx, cy, rr, a, a + span); g.stroke();
  }
  /* ④ 안쪽으로 번지는 잔광 붓결 (thin 은 생략) */
  if (!thin) {
    for (let i = 0; i < 26; i++) {
      const a = rnd() * Math.PI * 2, r1 = R * (0.84 + rnd() * 0.03), r2 = R * (0.60 + rnd() * 0.16);
      const lg = g.createLinearGradient(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1, cx + Math.cos(a) * r2, cy + Math.sin(a) * r2);
      lg.addColorStop(0, 'rgba(255,255,255,' + (0.10 + rnd() * 0.20).toFixed(3) + ')'); lg.addColorStop(1, 'rgba(255,255,255,0)');
      g.strokeStyle = lg; g.lineWidth = 1.5 + rnd() * 5; g.beginPath();
      g.moveTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); g.lineTo(cx + Math.cos(a) * r2, cy + Math.sin(a) * r2); g.stroke();
    }
  }
  /* ⑤ 바깥으로 튀는 불티 파편 + 짧은 방사 잔선 */
  const sparks = thin ? 14 : 34;
  for (let i = 0; i < sparks; i++) {
    const a = rnd() * Math.PI * 2, rr = R * (0.93 + rnd() * 0.055), sr = 0.7 + rnd() * (thin ? 1.6 : 2.6);
    g.fillStyle = 'rgba(255,255,255,' + (0.30 + rnd() * 0.62).toFixed(3) + ')';
    g.beginPath(); g.arc(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, sr, 0, Math.PI * 2); g.fill();
  }
  for (let i = 0, n = thin ? 8 : 18; i < n; i++) {
    const a = rnd() * Math.PI * 2, r1 = R * (0.905 + rnd() * 0.03), r2 = r1 + R * (0.02 + rnd() * 0.055);
    g.strokeStyle = 'rgba(255,255,255,' + (0.18 + rnd() * 0.42).toFixed(3) + ')';
    g.lineWidth = 0.8 + rnd() * 1.8; g.beginPath();
    g.moveTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); g.lineTo(cx + Math.cos(a) * r2, cy + Math.sin(a) * r2); g.stroke();
  }
  g.globalCompositeOperation = 'source-over';
  return vfxTexture(o.c);
}
function makeVfxArcCanvas() {
  const S = 512, o = vfxCtx(S), g = o.g, rnd = vfxRng(0x0a5c1e);
  const cx = S / 2, cy = S / 2, R = S * 0.475;
  const a0 = -Math.PI * 0.945, a1 = -Math.PI * 0.055;   // 위쪽 호 (기존 아크 규약 유지)
  const N = 180;
  const outerR = function (t) { return R * (0.875 + 0.055 * Math.sin(Math.PI * Math.min(1, t * 1.08))); };
  const thick = function (t) { return R * 0.40 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.82)), 0.72) * (0.56 + 0.66 * t); };   // 비대칭: 선행 끝(t→1) 쪽이 더 두껍고 길다
  const innerR = function (t) { return Math.max(8, outerR(t) - thick(t)); };
  const ang = function (t) { return a0 + (a1 - a0) * t; };
  const P = function (r, a) { return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; };
  /* ① 초승달 바디 */
  const crescent = function () {
    g.beginPath();
    for (let i = 0; i <= N; i++) { const t = i / N, p = P(outerR(t), ang(t)); if (i === 0) g.moveTo(p[0], p[1]); else g.lineTo(p[0], p[1]); }
    for (let i = N; i >= 0; i--) { const t = i / N, p = P(innerR(t), ang(t)); g.lineTo(p[0], p[1]); }
    g.closePath();
  };
  crescent(); g.fillStyle = 'rgba(255,255,255,0.42)'; g.fill();
  /* ② 칼날 안쪽에 붓결 스트로크 (초승달 안쪽으로 클립) */
  g.save(); crescent(); g.clip();
  g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
  for (let i = 0; i < 64; i++) {
    const t = 0.05 + rnd() * 0.9, a = ang(t), span = (0.03 + rnd() * 0.09) * (a1 - a0) * 0.5;
    const rr = innerR(t) + 2 + rnd() * Math.max(2, thick(t) - 2);
    g.strokeStyle = 'rgba(255,255,255,' + (0.16 + rnd() * 0.5).toFixed(3) + ')';
    g.lineWidth = 1.5 + rnd() * 5.5;
    g.beginPath(); g.arc(cx, cy, rr, a - span, a + span); g.stroke();
  }
  g.restore();
  g.globalCompositeOperation = 'source-over';
  /* ③ 칼날 백열선 — 안쪽 경계를 따라 날카로운 밝은 선 + 부드러운 발광 */
  const edge = function (off, w, alpha, blur) {
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    g.shadowColor = 'rgba(255,255,255,' + Math.min(1, alpha).toFixed(3) + ')'; g.shadowBlur = blur || 0;
    g.strokeStyle = 'rgba(255,255,255,' + alpha.toFixed(3) + ')'; g.lineWidth = w;
    g.beginPath();
    for (let i = 0; i <= N; i++) { const t = i / N, p = P(innerR(t) + off, ang(t)); if (i === 0) g.moveTo(p[0], p[1]); else g.lineTo(p[0], p[1]); }
    g.stroke(); g.restore();
  };
  edge(2.0, 7.5, 0.55, 16); edge(2.0, 3.4, 0.95, 6); edge(2.0, 1.5, 1.0, 0);
  /* 바깥 경계 옅은 림 */
  g.save(); g.lineCap = 'round'; g.strokeStyle = 'rgba(255,255,255,0.30)'; g.lineWidth = 2.0;
  g.beginPath();
  for (let i = 0; i <= N; i++) { const t = i / N, p = P(outerR(t) - 1, ang(t)); if (i === 0) g.moveTo(p[0], p[1]); else g.lineTo(p[0], p[1]); }
  g.stroke(); g.restore();
  /* ④ 바깥으로 쏟아지는 붓빠리 파편 — 선행 끝 쪽에 더 촘촘히, 꼬리처럼 뿌려진다 */
  g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 78; i++) {
    const t = Math.pow(rnd(), 0.65), a = ang(t) + (rnd() - 0.5) * 0.10;
    const rr = outerR(t) + 2 + Math.pow(rnd(), 1.5) * 34;
    const sr = 0.8 + rnd() * 3.0;
    g.fillStyle = 'rgba(255,255,255,' + (0.22 + rnd() * 0.66).toFixed(3) + ')';
    g.beginPath(); g.arc(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, sr, 0, Math.PI * 2); g.fill();
  }
  g.lineCap = 'round';
  for (let i = 0; i < 30; i++) {
    const t = 0.15 + rnd() * 0.83, a = ang(t) + (rnd() - 0.5) * 0.05;
    const r1 = outerR(t) + 2, r2 = r1 + 8 + rnd() * 24;
    const aa = a + (a1 > a0 ? 1 : -1) * (0.05 + rnd() * 0.16);   // 궤적 방향으로 살짝 휘며 흩날림
    g.strokeStyle = 'rgba(255,255,255,' + (0.18 + rnd() * 0.42).toFixed(3) + ')';
    g.lineWidth = 1.0 + rnd() * 2.0;
    g.beginPath(); g.moveTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); g.lineTo(cx + Math.cos(aa) * r2, cy + Math.sin(aa) * r2); g.stroke();
  }
  /* ⑤ 바깥 헤일로 (옅은 번짐) */
  g.strokeStyle = 'rgba(255,255,255,0.07)'; g.lineWidth = 14;
  g.beginPath();
  for (let i = 0; i <= N; i++) { const t = i / N, p = P(outerR(t) + 5, ang(t)); if (i === 0) g.moveTo(p[0], p[1]); else g.lineTo(p[0], p[1]); }
  g.stroke();
  g.globalCompositeOperation = 'source-over';
  return o.c;
}
function makeVfxStarTex() {
  const S = 256, o = vfxCtx(S), g = o.g, rnd = vfxRng(0x57a12);
  const cx = S / 2, cy = S / 2, R = S * 0.47;
  /* ① 중심 글로우 — 2겹 밝은 중심 (바깥 헤일로 + 백열 점) */
  const gr = g.createRadialGradient(cx, cy, 0, cx, cy, R);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.05, 'rgba(255,255,255,0.96)');
  gr.addColorStop(0.12, 'rgba(255,255,255,0.52)'); gr.addColorStop(0.26, 'rgba(255,255,255,0.16)');
  gr.addColorStop(0.55, 'rgba(255,255,255,0.045)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, S, S);
  /* ② 비정형 별빛 광선 — 긴 주광선 4 + 대각 보조 4 + 가는 바늘 7 */
  g.globalCompositeOperation = 'lighter';
  const ray = function (a, len, halfW, alpha) {
    const tx = cx + Math.cos(a) * len, ty = cy + Math.sin(a) * len;
    const nx = -Math.sin(a), ny = Math.cos(a);
    const bx = cx + Math.cos(a) * R * 0.04, by = cy + Math.sin(a) * R * 0.04;
    const lg = g.createLinearGradient(cx, cy, tx, ty);
    lg.addColorStop(0, 'rgba(255,255,255,' + alpha.toFixed(3) + ')'); lg.addColorStop(0.55, 'rgba(255,255,255,' + (alpha * 0.35).toFixed(3) + ')'); lg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = lg;
    g.beginPath(); g.moveTo(bx + nx * halfW, by + ny * halfW); g.lineTo(tx, ty); g.lineTo(bx - nx * halfW, by - ny * halfW); g.closePath(); g.fill();
  };
  const base = rnd() * Math.PI;
  for (let i = 0; i < 4; i++) ray(base + i * Math.PI / 2 + (rnd() - 0.5) * 0.16, R * (0.72 + rnd() * 0.26), R * (0.045 + rnd() * 0.028), 0.92);
  for (let i = 0; i < 4; i++) ray(base + Math.PI / 4 + i * Math.PI / 2 + (rnd() - 0.5) * 0.22, R * (0.34 + rnd() * 0.2), R * (0.03 + rnd() * 0.02), 0.6);
  for (let i = 0; i < 7; i++) ray(rnd() * Math.PI * 2, R * (0.42 + rnd() * 0.34), 1.4 + rnd() * 1.8, 0.45 + rnd() * 0.3);
  /* ③ 비정형 불티 — 중심 주변에 떠도는 작은 점 (원 아이콘 인상 제거) */
  for (let i = 0; i < 18; i++) {
    const a = rnd() * Math.PI * 2, rr = R * (0.18 + rnd() * 0.68), sr = 0.7 + rnd() * 2.2;
    g.fillStyle = 'rgba(255,255,255,' + (0.25 + rnd() * 0.55).toFixed(3) + ')';
    g.beginPath(); g.arc(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, sr, 0, Math.PI * 2); g.fill();
  }
  g.globalCompositeOperation = 'source-over';
  return vfxTexture(o.c);
}
function makeVfxEmberTex() {
  const S = 64, o = vfxCtx(S), g = o.g;
  const cx = S / 2, cy = S / 2, tail = 27;
  /* 물방울·불꽃 부스러기 — 한쪽 끝이 꼬리처럼 뾰족한 비정형 (둥근 점이 아니다) */
  g.fillStyle = 'rgba(255,255,255,0.95)';
  g.beginPath();
  g.moveTo(cx + tail, cy);
  g.bezierCurveTo(cx + tail * 0.35, cy - 12, cx - 3, cy - 15, cx - 13, cy - 8);
  g.bezierCurveTo(cx - 22, cy - 2, cx - 21, cy + 9, cx - 11, cy + 13);
  g.bezierCurveTo(cx - 1, cy + 17, cx + 8, cy + 9, cx + 14, cy + 6);
  g.bezierCurveTo(cx + 19, cy + 3, cx + 23, cy + 2, cx + tail, cy);
  g.closePath(); g.fill();
  g.globalCompositeOperation = 'lighter';
  const gr = g.createRadialGradient(cx - 2, cy, 0, cx - 2, cy, 26);
  gr.addColorStop(0, 'rgba(255,255,255,0.55)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.14)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.beginPath(); g.arc(cx - 2, cy, 26, 0, Math.PI * 2); g.fill();
  g.globalCompositeOperation = 'source-over';
  return vfxTexture(o.c);
}
function flipCanvasX(srcC) {
  const S = srcC.width, c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d'); g.translate(S, 0); g.scale(-1, 1); g.drawImage(srcC, 0, 0);
  return c;
}
function getVfxTex() {
  if (_vfxTex) return _vfxTex;
  const arcC = makeVfxArcCanvas();
  _vfxTex = {
    ringSoft: makeVfxRingTex(false),
    ringThin: makeVfxRingTex(true),
    arcR: vfxTexture(arcC),
    arcL: vfxTexture(flipCanvasX(arcC)),
    star: makeVfxStarTex(),
    ember: makeVfxEmberTex(),
  };
  if (!_vfxPlaneGeo) _vfxPlaneGeo = new THREE.PlaneGeometry(2, 2);
  return _vfxTex;
}
function spawnRing(x, z, colorHex, r0, r1, dur = 0.45, y = 0.02, op = 0.9, thin = false) {
  initFxGeo();
  const T = getVfxTex();
  /* v5.6.11: RingGeometry 단색 링 → 프로시저럴 페인팅 충격파 평면(지면). 회전·비선형 확대·부드러운 감쇠.
     시그니처 유지 — 기존 모든 호출이 그대로 업그레이드. 등급색/직업색만 쓰고 하드 화이트 링은 없앤다. */
  const mat = new THREE.MeshBasicMaterial({ map: thin ? T.ringThin : T.ringSoft, color: lightenHex(colorHex, 0.12), transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false });
  const m = new THREE.Mesh(_vfxPlaneGeo, mat);
  const rot0 = rand(0, Math.PI * 2);
  m.rotation.x = -Math.PI / 2; m.rotation.z = rot0;
  m.position.set(x, y, z); m.scale.set(Math.max(0.08, r0), Math.max(0.08, r0), 1); m.renderOrder = 6;
  scene.add(m);
  fxList.push({ kind: 'ring', mesh: m, mat, t: 0, dur, r0, r1, op, rot0: rot0, spin: state.lite ? 0 : (Math.random() < 0.5 ? -1 : 1) * rand(0.35, 1.0), thin: !!thin });
}
/* v4.3 — 레벨업·장비 강화 연출용 가는 금빛 빛기둥 (Additive · CylinderGeometry 공유) */
function spawnPillar(x, z, base, colorHex, dur = 0.75, op = 0.34) {
  initFxGeo();
  const b = base || 1;
  const mat = new THREE.MeshBasicMaterial({ color: colorHex, transparent: true, opacity: op, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false });
  const m = new THREE.Mesh(_pillarGeo, mat);
  m.position.set(x, 0.52 * b, z); m.scale.set(0.28 * b, 0.9 * b, 0.28 * b); m.renderOrder = 6;
  scene.add(m);
  fxList.push({ kind: 'pillar', mesh: m, mat, t: 0, dur, op, sx: 0.28 * b, sy: 0.9 * b });
}
function spawnBurst(x, y, z, colorHex, n = 8, speed = 0.9, size = 0.085, dur = 0.42, up = 0.5) {
  const T = getVfxTex();
  const lite = !!state.lite;
  if (lite) n = Math.max(2, Math.round(n * 0.45));   // v4.9: 절전 모드 — 불티 수 경량화
  /* v5.6.11: 둥근 소프트 점 → 비정형 물방울·불꽃 부스러기(ember) 텍스처 + 랜덤 회전·비등방 스케일 */
  const tex = lite ? (_sparkTex || makeSoftDotTex()) : T.ember;
  for (let i = 0; i < n; i++) {
    const mat = new THREE.SpriteMaterial({ map: tex, color: colorHex, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, rotation: lite ? 0 : rand(0, Math.PI * 2), toneMapped: false });
    const sp = new THREE.Sprite(mat); sp.renderOrder = 8; sp.position.set(x, y, z);
    const szx = lite ? 1 : rand(0.7, 1.15), szy = lite ? 1 : rand(0.9, 1.45);
    sp.scale.set(size * szx, size * szy, 1);
    scene.add(sp);
    const a = rand(0, Math.PI * 2), el = rand(-0.2, 1.0) * up + 0.2;
    fxList.push({
      kind: 'particle', sprite: sp, mat, t: 0, dur: dur * rand(0.8, 1.25),
      vx: Math.cos(a) * speed * rand(0.4, 1), vy: el * speed * rand(0.5, 1.1), vz: Math.sin(a) * speed * rand(0.4, 1),
      size, grav: 1.4, szx: szx, szy: szy, spin: lite ? 0 : rand(-5.5, 5.5), rot0: mat.rotation,
    });
  }
}
function spawnSpark(x, y, z, colorHex, size = 0.22, dur = 0.2) {
  const T = getVfxTex();
  const lite = !!state.lite;
  /* v5.6.11: 단일 소프트 원 → 프로시저럴 스타버스트 코어 (바깥 별빛 광선 + 안쪽 백열 중심의 2겹) */
  const outerMap = lite ? makeSoftDotTex() : T.star;
  const mat = new THREE.SpriteMaterial({ map: outerMap, color: colorHex, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, rotation: lite ? 0 : rand(0, Math.PI * 2), toneMapped: false });
  const sp = new THREE.Sprite(mat); sp.renderOrder = 9; sp.position.set(x, y, z); sp.scale.set(size * 0.62, size * 0.62, 1);
  scene.add(sp);
  fxList.push({ kind: 'spark', sprite: sp, mat, t: 0, dur, size0: size * 0.62, size1: size * 1.38, spin: lite ? 0 : rand(-1.6, 1.6), rot0: mat.rotation });
  if (!lite) {
    /* 안쪽 백열 중심 — 아주 짧고 밝게 (2겹 밝은 중심) */
    const coreHex = lightenHex(colorHex, 0.74);
    const im = new THREE.SpriteMaterial({ map: makeSoftDotTex(), color: coreHex, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, toneMapped: false });
    const s2 = new THREE.Sprite(im); s2.renderOrder = 10; s2.position.set(x, y, z); s2.scale.set(size * 0.36, size * 0.36, 1);
    scene.add(s2);
    fxList.push({ kind: 'spark', sprite: s2, mat: im, t: 0, dur: dur * 0.62, size0: size * 0.34, size1: size * 0.70, spin: 0, rot0: 0 });
  }
}
/* ───────────── v5.6.2 (#56836 · #56844): 텔레포트 하이브리드 VFX — 0 크레딧 ─────────────
   기존 2D v84 jiu_teleport_vfx_3s 플립북(assets/vfx/teleport_vfx_sheet.webp · 5×6 = 30프레임 @10fps · 3.0s)
   → AdditiveBlending 빌보드 빛기둥 + 바닥에 3D 원근 룬 마법진 결합 (출발: 룬 점등→상승 섬광 / 도착: 빛기둥 강하→잔화 소멸) */
let _teleVfxBaseTex = null, _runeAlphaTex = null;
function getTeleVfxTexture() {
  if (_teleVfxBaseTex) return _teleVfxBaseTex;
  /* v5.6.2: 원본 플립북(순흑 RGB 배경)에서 알파=휘도를 뽑아낸 화면 합성용(_screen) 아틀라스 — 순흑 영역 완전 투명 · 2400×1800 */
  _teleVfxBaseTex = new THREE.TextureLoader().load('assets/vfx/teleport_vfx_sheet_screen.webp');
  try { _teleVfxBaseTex.colorSpace = THREE.SRGBColorSpace; } catch (e) {}
  _teleVfxBaseTex.wrapS = THREE.ClampToEdgeWrapping; _teleVfxBaseTex.wrapT = THREE.ClampToEdgeWrapping;
  _teleVfxBaseTex.repeat.set(1 / 5, 1 / 6); _teleVfxBaseTex.offset.set(0, 5 / 6);
  _teleVfxBaseTex.generateMipmaps = false; _teleVfxBaseTex.minFilter = THREE.LinearFilter; _teleVfxBaseTex.magFilter = THREE.LinearFilter;
  return _teleVfxBaseTex;
}
function getRuneAlphaTexture() {
  if (_runeAlphaTex) return _runeAlphaTex;
  _runeAlphaTex = new THREE.TextureLoader().load('assets/summon_rune_circle_alpha.webp');
  try { _runeAlphaTex.colorSpace = THREE.SRGBColorSpace; } catch (e) {}
  _runeAlphaTex.anisotropy = 4;
  return _runeAlphaTex;
}
function spawnTeleportVfx(x, z, opts) {
  opts = opts || {};
  /* 텍스처 비동기 로드 대기 — 이미지 준비 전 clone 하면 빈 텍스처가 되므로 로드 후 재시도 (최대 ~5초) */
  const _base = getTeleVfxTexture();
  if (!_base.image || !_base.image.width) {
    const tries = opts._tries || 0;
    if (tries < 45) { opts._tries = tries + 1; setTimeout(function () { try { spawnTeleportVfx(x, z, opts); } catch (e) {} }, 110); }
    return null;
  }
  const scale = opts.scale || 1;
  let mesh = null, mat = null, tex = null, rmesh = null, rmat = null;
  try {
    tex = _base.clone(); tex.needsUpdate = true;
    const W = 2.94 * scale, H = 1.84 * scale;
    const ANCHOR_V = 351.9 / 450;          // 마법진 중심(캐릭터 발밑) 이 프레임 안에서 차지하는 세로 비율
    mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, color: opts.color != null ? opts.color : 0xffffff, toneMapped: false, side: THREE.DoubleSide });
    mesh = new THREE.Mesh(new THREE.PlaneGeometry(W, H), mat);
    mesh.position.set(x, H * (ANCHOR_V - 0.5), z);
    mesh.renderOrder = 7;
    scene.add(mesh);
    const f0 = Math.max(0, Math.min(29, opts.frameStart != null ? opts.frameStart : 0));
    const f1 = Math.max(f0 + 1, Math.min(30, opts.frameEnd != null ? opts.frameEnd : 30));
    fxList.push({ kind: 'tele', mesh, mat, tex, t: -(opts.delay || 0), dur: Math.max(0.3, opts.dur || 2.0), f0, f1 });
  } catch (e) {}
  try {
    rmat = new THREE.MeshBasicMaterial({ map: getRuneAlphaTexture(), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, color: opts.runeColor != null ? opts.runeColor : 0xffe9a8, toneMapped: false, side: THREE.DoubleSide });
    rmesh = new THREE.Mesh(new THREE.PlaneGeometry(1.52 * scale, 0.88 * scale), rmat);
    rmesh.rotation.x = -Math.PI / 2; rmesh.rotation.z = 0;
    rmesh.position.set(x, 0.035, z); rmesh.renderOrder = 6;
    scene.add(rmesh);
    fxList.push({ kind: 'runering', mesh: rmesh, mat: rmat, t: -(opts.delay || 0), dur: Math.max(0.3, opts.dur || 2.0) * 1.04, spin: opts.spin != null ? opts.spin : 1 });
  } catch (e) {}
  return { mesh, rmesh };
}
/* ── v5.6 (#56084) «진짜 쎄게 맞았다!» — 묵직한 3D 파편 스파크(사면체 쐐기) + 강한 임팩트 코어 + 확산 충격 링 ── */
let _shardGeo = null;
function spawnShards(x, y, z, colorHex, n, power, dirX, dirZ) {
  if (!_shardGeo) _shardGeo = new THREE.TetrahedronGeometry(1, 0);
  const count = state.lite ? Math.max(2, Math.round(n * 0.5)) : n;
  const shardWhite = lightenHex(colorHex, 0.6);   // v5.6.11: 하드 화이트 쐐기 → 등급색을 밝힌 파편
  for (let i = 0; i < count; i++) {
    const mat = new THREE.MeshBasicMaterial({ color: i % 3 === 0 ? shardWhite : colorHex, transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false });
    const m = new THREE.Mesh(_shardGeo, mat);
    const sc = rand(0.030, 0.066) * (0.8 + 0.35 * power);
    m.scale.set(sc * rand(0.6, 1.3), sc * rand(1.3, 2.4), sc * rand(0.5, 1.0));
    m.position.set(x, y, z); m.rotation.set(rand(0, 6.28), rand(0, 6.28), rand(0, 6.28)); m.renderOrder = 9;
    scene.add(m);
    const a = rand(0, Math.PI * 2), sp = rand(1.5, 3.4) * power;
    fxList.push({ kind: 'shard', mesh: m, mat, t: 0, dur: rand(0.36, 0.58), vx: Math.cos(a) * sp * 0.72 + dirX * 1.25 * power, vy: rand(1.9, 3.8) * power * 0.82, vz: Math.sin(a) * sp * 0.72 + dirZ * 1.25 * power, rx: rand(-14, 14), rz: rand(-14, 14), sz: sc, grav: 7.8 });
  }
}
function spawnImpactHit(x, y, z, colorHex, o) {
  o = o || {};
  const power = o.power || 1;           // 1 일반 · 1.45 크리 · 1.65 콤보3 · 1.9 스킬
  const dirX = o.dirX || 0, dirZ = o.dirZ || 0;
  const ringHex = (o.ringHex != null) ? o.ringHex : colorHex;
  /* ① 2겹 코어 섬광 — 백열 중심은 아주 짧게(0.10s), 등급/직업색 스타버스트 헤일로가 감싼다 */
  spawnSpark(x, y, z, 0xfff4e0, 0.28 + 0.22 * power, 0.10);
  spawnSpark(x, y, z, colorHex, 0.38 + 0.28 * power, 0.21);
  /* ② 충격파 링 1겹 — 기존 흰 링 + 색 링 2겹(스킬은 3~5겹) → 직업/등급색 페인팅 링 1겹으로 통일 */
  spawnRing(x, z, ringHex, 0.10, Math.min(1.34, 1.0 + 0.28 * (power - 1)), 0.34 + Math.min(0.10, 0.06 * (power - 1)), 0.035, 0.88);
  /* ③ 묵직한 3D 파편 스파크 — 회전하는 쐐기 파편이 튀어올랐다 중력 낙하·바운스 */
  spawnShards(x, y, z, colorHex, Math.round(7 * power), power, dirX, dirZ);
  /* ④ 불티 버스트 — 하드 화이트 대신 등급색을 밝힌 불꽃 부스러기 */
  spawnBurst(x, y, z, lightenHex(colorHex, 0.35), Math.round(4 * power), 1.2 * power, 0.075, 0.30, 0.75);
}
/* ── v5.6.11: 스킬 전용 3D VFX — 직업별 페인팅 초승달 아크 + 스킬 AoE 1겹 링 + 2겹 코어 섬광 + 기둥/불티 ── */
function skillRingHex(c, mc) {
  if (mc === 'seiren') return 0x8b5cf6;   // 보랏빛 파도
  if (mc === 'saint') return 0xffd25a;    // 금빛 성광
  if (mc === 'mage') return 0x8fe8ff;     // 푸른 마력
  return GRADES[c.grade] ? GRADES[c.grade].hex : 0xffd25a;
}
function skillAoeRadius(c, mc) {
  const k = c && c.key;
  if (k === 'karina') return 2.4;
  if (k === 'sword_saint_v4') return 2.0;
  if (k === 'magic05_m_mage' || k === 'magic06_f_mage') return 1.5;
  if (k === 'yurina' || k === 'bella') return 2.0;
  if (k === 'bea') return 1.6;
  if (k === 'kaien') return 1.9;
  if (k === 'rare01_m_lord' || k === 'rare02_f_lord') return 1.3;
  return 1.45;
}
function spawnSlashArc(x, y, z, colorHex, scale, rot, dur, dir, o) {
  o = o || {};
  const T = getVfxTex();
  const d = dir < 0 ? -1 : 1;
  const lite = !!state.lite;
  /* v5.6.11: 대칭 흰 초승달 → 비대칭 페인팅 초승달(칼날 백열선 + 바깥 붓빠리 파편). 진행 방향에 맞춰 좌/우 미러 텍스처.
     시그니처 유지 + 선택적 9번째 스타일 인자(o.grow, o.sweep, o.op). 비대칭 확대·회전으로 베는 맛을 살린다. */
  const mat = new THREE.SpriteMaterial({ map: d < 0 ? T.arcL : T.arcR, color: colorHex, transparent: true, opacity: 0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, rotation: rot, toneMapped: false });
  const sp = new THREE.Sprite(mat); sp.renderOrder = 9; sp.position.set(x, y, z); sp.scale.set(scale * 0.62, scale * 0.62, 1);
  scene.add(sp);
  const sxK = lite ? 1 : rand(0.88, 1.14);
  fxList.push({ kind: 'arc', sprite: sp, mat, t: 0, dur, s0: scale * 0.52, s1: scale * (o.grow || 1.16), r0: rot - d * 0.16, r1: rot + d * (o.sweep || 1.10), op: o.op != null ? o.op : 0.95, sxK: sxK, syK: lite ? 1 : (2 - sxK) });
}
/* ── v5.4.1 호환: 기존 makeSkillArcTex 이름은 새 페인팅 아크 텍스처로 연결 (외부 참조 대비) ── */
function makeSkillArcTex() { return getVfxTex().arcR; }
function spawnSkillVfx(u, e, c, hitY) {
  const hex = GRADES[c.grade].hex;
  const mc = motionClassOf(c.key);
  const cx = e.x, cz = e.z, lite = !!state.lite;
  const ringHex = skillRingHex(c, mc);
  /* ① 스킬 링 1겹 — 실제 스킬 사거리(AoE)를 그대로 보여주는 넓은 직업색 페인팅 충격파 (기존 2~4겹 → 1겹) */
  spawnRing(cx, cz, ringHex, 0.24, skillAoeRadius(c, mc) + 0.12, 0.56, 0.032, 0.90);
  /* ② 2겹 코어 섬광 (짧은 백열 + 등급색 스타버스트 헤일로) */
  spawnSpark(cx, hitY, cz, 0xfff4e0, 0.46, 0.14);
  spawnSpark(cx, hitY, cz, hex, 0.72, 0.28);
  /* ③ 직업별 스킬 아크 — 검성(금빛 성광 이중 검기) / 세이렌(보랏빛 파도 2중) / 마법사(마력 아크) / 근접(등급색 베기 + 옅은 코어) */
  if (mc === 'saint') {
    spawnSlashArc(cx, hitY, cz, 0xffd25a, 1.98, -0.9, 0.46, 1, { grow: 1.22, sweep: 1.18 });
    spawnSlashArc(cx, hitY + 0.08, cz, 0xffe9a8, 1.56, 0.9, 0.40, -1, { grow: 1.18, sweep: 1.12 });
  } else if (mc === 'seiren') {
    spawnSlashArc(cx, hitY, cz, 0x8b5cf6, 2.06, -0.7, 0.46, 1, { grow: 1.22, sweep: 1.20 });
    spawnSlashArc(cx, hitY + 0.05, cz, 0xc4b5fd, 1.62, 2.1, 0.40, -1, { grow: 1.18, sweep: 1.14 });
  } else if (mc === 'mage') {
    spawnSlashArc(cx, hitY, cz, hex, 1.94, 0.0, 0.46, 1, { grow: 1.20, sweep: 1.15 });
    spawnBurst(cx, hitY, cz, lightenHex(hex, 0.45), 6, 0.95, 0.085, 0.36, 0.7);
  } else {
    spawnSlashArc(cx, hitY, cz, hex, 1.84, -0.55, 0.44, 1, { grow: 1.20, sweep: 1.15 });
    if (c.key === 'karina' || c.key === 'kaien' || c.key === 'bea' || c.key === 'jade') spawnSlashArc(cx, hitY + 0.06, cz, lightenHex(hex, 0.62), 1.36, 1.75, 0.36, -1, { grow: 1.14, sweep: 1.10 });
  }
  /* ④ 시전자 발밑 짧은 스킬 기둥 + 대상 불티 (lite 는 수 경량) */
  spawnPillar(u.x, u.z, Math.max(0.75, uBase(u) * 0.95), ringHex, 0.34, 0.20);
  spawnBurst(cx, hitY, cz, hex, lite ? 6 : 12, 1.25, 0.095, 0.46, 0.7);
}
'''
src = src[:a_start] + NEW_BLOCK + src[a_end:]

# ══════ 3. updateFx — 링/파티클/스파크/아크 곡선 개편 ══════
rep('''    if (f.kind === 'ring') {
      const s = lerp(f.r0, f.r1, 1 - Math.pow(1 - p, 2.2));
      f.mesh.scale.set(s, s, 1);
      f.mat.opacity = f.op * (1 - p) * (1 - p * 0.3);
    } else if (f.kind === 'particle') {
      f.sprite.position.x += f.vx * dt; f.sprite.position.y += f.vy * dt; f.sprite.position.z += f.vz * dt;
      f.vy -= f.grav * dt;
      f.sprite.position.y = Math.max(0.02, f.sprite.position.y);
      const sc = f.size * (1 - 0.55 * p);
      f.sprite.scale.set(sc, sc, 1);
      f.mat.opacity = 0.95 * Math.pow(1 - p, 1.4);
    } else if (f.kind === 'spark') {
      const sc = lerp(f.size0, f.size1, p);
      f.sprite.scale.set(sc, sc, 1);
      f.mat.opacity = 0.95 * (1 - p);
    } else if (f.kind === 'shard') {''',
'''    if (f.kind === 'ring') {
      /* v5.6.11: 비선형 확대(빠르게 퍼지고 천천히 멎음) · 회전 감속 · 빠른 점등 후 부드러운 감쇠 (0.3~0.6초 잔광) */
      const s = lerp(f.r0, f.r1, 1 - Math.pow(1 - p, 2.6));
      f.mesh.scale.set(s, s, 1);
      if (f.spin) f.mesh.rotation.z = f.rot0 + f.spin * (1 - Math.pow(1 - p, 2.2));
      const fin = Math.min(1, p / 0.14);
      f.mat.opacity = f.op * fin * Math.pow(1 - Math.max(0, (p - 0.14) / 0.86), 1.75);
    } else if (f.kind === 'particle') {
      f.sprite.position.x += f.vx * dt; f.sprite.position.y += f.vy * dt; f.sprite.position.z += f.vz * dt;
      f.vy -= f.grav * dt;
      f.sprite.position.y = Math.max(0.02, f.sprite.position.y);
      const sc = f.size * (1 - 0.55 * p);
      f.sprite.scale.set(sc * (f.szx || 1), sc * (f.szy || 1), 1);
      if (f.spin) f.mat.rotation = (f.rot0 || 0) + f.spin * f.t;
      f.mat.opacity = 0.95 * Math.min(1, p / 0.07) * Math.pow(1 - p, 1.4);
    } else if (f.kind === 'spark') {
      const sc = lerp(f.size0, f.size1, 1 - Math.pow(1 - p, 2.2));
      f.sprite.scale.set(sc, sc, 1);
      if (f.spin) f.mat.rotation = (f.rot0 || 0) + f.spin * f.t;
      f.mat.opacity = 0.95 * Math.min(1, p / 0.10) * Math.pow(1 - p, 1.25);
    } else if (f.kind === 'shard') {''')

rep('''    } else if (f.kind === 'arc') {
      const ee = 1 - Math.pow(1 - p, 2.4);
      const sc = lerp(f.s0, f.s1, ee);
      f.sprite.scale.set(sc, sc, 1);
      f.mat.rotation = lerp(f.r0, f.r1, ee);
      f.mat.opacity = f.op * Math.pow(Math.sin(Math.min(1, p * 1.15) * Math.PI), 0.85);
    } else if (f.kind === 'proj') {''',
'''    } else if (f.kind === 'arc') {
      /* v5.6.11: 비대칭 확대(가로/세로 비율이 서서히 어긋나며 베는 궤적을 그림) + 비선형 회전 + 빠른 점등 후 감쇠 */
      const ee = 1 - Math.pow(1 - p, 2.5);
      const sc = lerp(f.s0, f.s1, ee);
      const kx = lerp(1.0, f.sxK || 1, ee), ky = lerp(1.0, f.syK || 1, ee);
      f.sprite.scale.set(sc * kx, sc * ky, 1);
      f.mat.rotation = lerp(f.r0, f.r1, ee);
      const fin = Math.min(1, p / 0.09);
      f.mat.opacity = f.op * fin * Math.pow(1 - Math.max(0, (p - 0.12) / 0.88), 1.15);
    } else if (f.kind === 'proj') {''')

# ══════ 4. dealAllyHit — ringHex 를 직업별 색으로 전달 ══════
rep('''    const _hdx = e.x - u.x, _hdz = e.z - u.z, _hd = Math.hypot(_hdx, _hdz) || 1;
    spawnImpactHit(e.x, hitY, e.z, GRADES[c.grade].hex, { power: isSkill ? 1.9 : (combo3 ? 1.65 : (isCrit ? 1.45 : 1.05)), dirX: _hdx / _hd, dirZ: _hdz / _hd });''',
'''    const _hdx = e.x - u.x, _hdz = e.z - u.z, _hd = Math.hypot(_hdx, _hdz) || 1;
    const _mcFx = motionClassOf(c.key);
    const _ringHex = _mcFx === 'seiren' ? (combo3 ? 0x9d6bff : 0x8b5cf6) : (_mcFx === 'saint' ? 0xffd25a : (_mcFx === 'mage' ? 0x8fe8ff : GRADES[c.grade].hex));   // v5.6.11: 한 타격 1겹 링 — 세이렌 보랏빛 · 검성 금빛 · 마법사 푸른 마력 · 그 외 등급색
    spawnImpactHit(e.x, hitY, e.z, GRADES[c.grade].hex, { power: isSkill ? 1.9 : (combo3 ? 1.65 : (isCrit ? 1.45 : 1.05)), dirX: _hdx / _hd, dirZ: _hdz / _hd, ringHex: _ringHex });''')

# ══════ 5. 스킬 경로 중복 링·버스트 제거 ══════
rep('''    spawnSkillVfx(u, e, c, hitY);
    spawnRing(e.x, e.z, GRADES[c.grade].hex, 0.25, c.key === 'karina' ? 2.3 : 1.25, 0.45, 0.03, 0.95);
    spawnBurst(e.x, hitY, e.z, GRADES[c.grade].hex, 10, 1.1, 0.10, 0.42, 0.6);''',
'''    spawnSkillVfx(u, e, c, hitY);   // v5.6.11: 스킬 AoE 링·아크·코어·불티를 한 곳에서 1겹으로 통일 (중복 링·버스트 제거)''')

# ══════ 6. 스킬 분기 AoE 링 중복 제거 (spawnSkillVfx 가 같은 반경 1겹을 그림) ══════
rep('''      // 섬광 검기(검성 v4): 대상 주변 2.0 초승달 검기 추가 피해 + 금빛 검기 링
      spawnRing(e.x, e.z, 0xffd25a, 0.3, 2.2, 0.42, 0.035, 0.9);''',
'''      // 섬광 검기(검성 v4): 대상 주변 2.0 초승달 검기 추가 피해 (금빛 AoE 링은 spawnSkillVfx 가 1겹으로 그림)''')
rep('''      const rad = (c.key === 'bella' || c.key === 'yurina') ? 2.0 : 1.5;
      spawnRing(e.x, e.z, GRADES[c.grade].hex, 0.3, rad + 0.1, 0.42, 0.035, 0.9);''',
'''      const rad = (c.key === 'bella' || c.key === 'yurina') ? 2.0 : 1.5;   // v5.6.11: AoE 링은 spawnSkillVfx 1겹으로 통일''')
rep('''      const rad = c.key === 'kaien' ? 1.9 : (c.key === 'bea' ? 1.6 : 1.3);
      spawnRing(e.x, e.z, GRADES[c.grade].hex, 0.25, rad + 0.1, 0.38, 0.035, 0.85);''',
'''      const rad = c.key === 'kaien' ? 1.9 : (c.key === 'bea' ? 1.6 : 1.3);   // v5.6.11: AoE 링은 spawnSkillVfx 1겹으로 통일''')

# ══════ 7. 기본 공격 3타 궤적 — 하드 화이트 아크 제거 + 중복 링 제거(spawnImpactHit 1겹이 담당) ══════
rep('''    if (mc === 'seiren') {
      // v5.4.1 세이렌 — 다크 바이올렛/실버 3단 콤보 베기 궤적 (v5.6 확대)
      spawnSlashArc(e.x, hitY, e.z, combo3 ? 0x9d6bff : 0x8b5cf6, (combo3 ? 1.55 : 1.15) * _arK * 1.10, (cbH === 1 ? 0.85 : -0.85) * dirH, 0.34, dirH);
      if (combo3) spawnSlashArc(e.x, hitY + 0.05, e.z, 0xd9d6f2, 1.25 * _arK, -1.35 * dirH, 0.28, -dirH);
      spawnSlashArc(e.x, hitY + 0.03, e.z, 0xf3ecff, (combo3 ? 1.0 : 0.78) * _arK, (cbH === 1 ? 0.85 : -0.85) * dirH + 0.25, 0.22, dirH);
      spawnRing(e.x, e.z, combo3 ? 0x8b5cf6 : 0x7c6bd8, 0.14, combo3 ? 1.25 : 0.94, 0.34, 0.035, 0.75);
      spawnBurst(e.x, hitY * 0.9, e.z, combo3 ? 0xd9d6f2 : 0xb084ff, combo3 ? 12 : 8, 1.05, 0.07, 0.34, 0.6);
    } else if (mc === 'saint') {
      // v4.6 검성 베기 궤적 — 금빛 잔상 링 + 금빛 불티 + v5.4.1 콤보 아크 (v5.6 확대)
      spawnRing(e.x, e.z, 0xffd76a, 0.26, 0.92 * _arK, 0.28, 0.36, 0.62);
      spawnBurst(e.x, hitY, e.z, 0xffe27a, combo3 ? 10 : 7, 1.0, 0.065, 0.32, 0.55);
      spawnSlashArc(e.x, hitY, e.z, 0xffd76a, (combo3 ? 1.6 : 1.2) * _arK * 1.10, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.32, dirH);
      spawnSlashArc(e.x, hitY + 0.04, e.z, 0xfffbe8, (combo3 ? 1.15 : 0.86) * _arK, (cbH === 1 ? 0.9 : -0.9) * dirH + 0.3, 0.22, dirH);
    } else if (mc === 'melee') {
      // 근접 콤보 궤적 — 등급색 아크 (1·2타 대각 / 3타 큰 강타) + 백열 코어 아크 (v5.6 확대)
      spawnSlashArc(e.x, hitY, e.z, combo3 ? 0xffffff : GRADES[c.grade].hex, (combo3 ? 1.5 : 1.12) * _arK * 1.10, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.32, dirH);
      spawnSlashArc(e.x, hitY + 0.04, e.z, 0xfff8e8, (combo3 ? 1.12 : 0.82) * _arK, (cbH === 1 ? 0.9 : -0.9) * dirH + 0.28, 0.22, dirH);
      spawnRing(e.x, e.z, GRADES[c.grade].hex, 0.10, combo3 ? 1.15 : 0.86, 0.28, 0.04, 0.72);
    } else if (mc === 'lancer') {
      // v5.6.4 창병 3타 궤적 — 1타 직선 찌르기 · 2타 역회전 넓은 횡궤적 · 3타 강한 직선 관통 (백열 코어)
      if (cbH === 1) {
        spawnSlashArc(e.x, hitY, e.z, GRADES[c.grade].hex, 1.42 * _arK, 1.35 * dirH, 0.34, dirH);
        spawnSlashArc(e.x, hitY + 0.03, e.z, 0xfff8e8, 1.02 * _arK, 1.05 * dirH, 0.24, dirH);
      } else {
        spawnSlashArc(e.x, hitY, e.z, combo3 ? 0xffffff : GRADES[c.grade].hex, (combo3 ? 1.24 : 1.02) * _arK * 1.18, 0.04, 0.28, 1);
        spawnSlashArc(e.x, hitY + 0.03, e.z, 0xfff8e8, (combo3 ? 0.88 : 0.72) * _arK, 0.04, 0.20, 1);
      }
      spawnRing(e.x, e.z, GRADES[c.grade].hex, 0.12, 0.85 * _arK, 0.26, 0.04, 0.72);
    }''',
'''    const _coreK = lightenHex(GRADES[c.grade].hex, 0.72);   // v5.6.11: 하드 화이트 코어 아크 → 등급색을 밝힌 옅은 코어
    const _hitK = lightenHex(GRADES[c.grade].hex, 0.34);
    if (mc === 'seiren') {
      // v5.4.1 세이렌 — 다크 바이올렛/실버 3단 콤보 베기 궤적 (v5.6.11 페인팅 초승달 아크 · 링은 spawnImpactHit 1겹)
      spawnSlashArc(e.x, hitY, e.z, combo3 ? 0x9d6bff : 0x8b5cf6, (combo3 ? 1.55 : 1.15) * _arK * 1.10, (cbH === 1 ? 0.85 : -0.85) * dirH, 0.36, dirH, { grow: 1.18, sweep: 1.15 });
      if (combo3) spawnSlashArc(e.x, hitY + 0.05, e.z, 0xc4b5fd, 1.25 * _arK, -1.35 * dirH, 0.30, -dirH);
      spawnSlashArc(e.x, hitY + 0.03, e.z, 0xd9d6f2, (combo3 ? 1.0 : 0.78) * _arK, (cbH === 1 ? 0.85 : -0.85) * dirH + 0.25, 0.24, dirH);
      spawnBurst(e.x, hitY * 0.9, e.z, combo3 ? 0xd9d6f2 : 0xb084ff, combo3 ? 12 : 8, 1.05, 0.07, 0.34, 0.6);
    } else if (mc === 'saint') {
      // v4.6 검성 베기 궤적 — 금빛 잔상 링(공중 0.36) + 금빛 불티 + v5.4.1 콤보 아크 (v5.6.11 페인팅 초승달)
      spawnRing(e.x, e.z, 0xffd76a, 0.26, 0.92 * _arK, 0.30, 0.36, 0.52);
      spawnBurst(e.x, hitY, e.z, 0xffe27a, combo3 ? 10 : 7, 1.0, 0.065, 0.32, 0.55);
      spawnSlashArc(e.x, hitY, e.z, 0xffd76a, (combo3 ? 1.6 : 1.2) * _arK * 1.10, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.34, dirH, { grow: 1.18, sweep: 1.15 });
      spawnSlashArc(e.x, hitY + 0.04, e.z, 0xffe9a0, (combo3 ? 1.15 : 0.86) * _arK, (cbH === 1 ? 0.9 : -0.9) * dirH + 0.3, 0.24, dirH);
    } else if (mc === 'melee') {
      // 근접 콤보 궤적 — 등급색 아크 (1·2타 대각 / 3타 큰 강타) + 옅은 등급색 코어 아크
      spawnSlashArc(e.x, hitY, e.z, combo3 ? _hitK : GRADES[c.grade].hex, (combo3 ? 1.5 : 1.12) * _arK * 1.10, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.34, dirH, { grow: 1.18, sweep: 1.15 });
      spawnSlashArc(e.x, hitY + 0.04, e.z, _coreK, (combo3 ? 1.12 : 0.82) * _arK, (cbH === 1 ? 0.9 : -0.9) * dirH + 0.28, 0.24, dirH);
    } else if (mc === 'lancer') {
      // v5.6.4 창병 3타 궤적 — 1타 직선 찌르기 · 2타 역회전 넓은 횡궤적 · 3타 강한 직선 관통 (옅은 등급색 코어)
      if (cbH === 1) {
        spawnSlashArc(e.x, hitY, e.z, GRADES[c.grade].hex, 1.42 * _arK, 1.35 * dirH, 0.36, dirH);
        spawnSlashArc(e.x, hitY + 0.03, e.z, _coreK, 1.02 * _arK, 1.05 * dirH, 0.26, dirH);
      } else {
        spawnSlashArc(e.x, hitY, e.z, combo3 ? _hitK : GRADES[c.grade].hex, (combo3 ? 1.24 : 1.02) * _arK * 1.18, 0.04, 0.30, 1);
        spawnSlashArc(e.x, hitY + 0.03, e.z, _coreK, (combo3 ? 0.88 : 0.72) * _arK, 0.04, 0.22, 1);
      }
    }''')

# ══════ 8. 원거리 3타 콤보 — 얇은 흰 링 제거 ══════
rep('''      if (mc === 'mage') { spawnRing(tx, tz, 0x8fe8ff, 0.18, 1.55, 0.42, 0.04, 0.92); spawnRing(tx, tz, 0xd9f6ff, 0.1, 0.95, 0.34, 0.03, 0.8, true); spawnBurst(tx, ty, tz, 0xbfefff, 12, 1.15, 0.08, 0.40, 0.6); }
      else { spawnRing(tx, tz, 0xd6f1ff, 0.14, 1.2, 0.3, 0.04, 0.85); spawnBurst(tx, ty, tz, 0xffffff, 8, 1.05, 0.07, 0.32, 0.6); }''',
'''      if (mc === 'mage') { spawnBurst(tx, ty, tz, 0xbfefff, 12, 1.15, 0.08, 0.40, 0.6); }   // v5.6.11: 3타 룬 폭발 — 충격파 링은 spawnImpactHit 1겹이 담당
      else { spawnBurst(tx, ty, tz, 0xd6f1ff, 8, 1.05, 0.07, 0.32, 0.6); }''')
rep("if (strong) spawnSpark(sx0, sy, sz0, mc === 'mage' ? 0xbfefff : 0xffffff, 0.42, 0.26);",
    "if (strong) spawnSpark(sx0, sy, sz0, mc === 'mage' ? 0xbfefff : 0xd6f1ff, 0.42, 0.26);")

# ══════ 9. 기사·검성 스킬 VFX 중복 링/화이트 정리 ══════
rep('''    spawnRing(u.x, u.z, 0x5fe08a, 0.25, 1.9, 0.36, 0.05, 0.9);
    spawnRing(u.x, u.z, 0xb8ffd0, 0.15, 1.9, 0.36, 0.03, 0.7, true);''',
'''    spawnRing(u.x, u.z, 0x5fe08a, 0.25, 1.9, 0.40, 0.05, 0.9);   // v5.6.11: 같은 반경 2겹 → 1겹''')
rep('''  spawnRing(x, z, 0xff4d57, 0.3, 2.2, 0.40, 0.06, 0.95);
  spawnRing(x, z, 0xff8a90, 0.15, 1.2, 0.30, 0.04, 0.7, true);
  spawnPillar(x, z, 1.0, 0xff4d57, 0.5, 0.34);
  spawnBurst(x, 0.5, z, 0xff4d57, 14, 1.2, 0.09, 0.40, 0.5);
  if (rad > 0) spawnRing(x, z, 0xff4d57, rad * 0.4, rad, 0.36, 0.05, 0.6, true);''',
'''  spawnRing(x, z, 0xff4d57, 0.3, Math.max(2.2, rad), 0.46, 0.06, 0.95);   // v5.6.11: 3겹 → AoE 반경 1겹
  spawnPillar(x, z, 1.0, 0xff4d57, 0.5, 0.34);
  spawnBurst(x, 0.5, z, lightenHex(0xff4d57, 0.30), 14, 1.2, 0.09, 0.40, 0.5);''')
rep('''  spawnRing(x, z, 0xc07cff, 0.25, 2.2, 0.36, 0.05, 0.95);
  spawnRing(x, z, 0xffd25a, 0.15, 1.0, 0.24, 0.03, 0.8, true);
  spawnBurst(x, 0.55, z, 0xffd25a, 16, 1.25, 0.09, 0.34, 0.6);''',
'''  spawnRing(x, z, 0xc07cff, 0.25, 2.2, 0.40, 0.05, 0.95);   // v5.6.11: 보라 2.2 + 금빛 얇은 1.0 2겹 → 1겹
  spawnBurst(x, 0.55, z, 0xffd25a, 16, 1.25, 0.09, 0.34, 0.6);''')
rep('''  spawnPillar(u.x, u.z, uBase(u), 0xffd25a, 3.0, 0.28);
  spawnFloater(u.x, h + 0.30, u.z, '불멸의 봉인', 'lvup');
  spawnRing(u.x, u.z, 0xffd25a, 0.55, 1.15, 0.6, 0.04, 0.55, true);''',
'''  spawnPillar(u.x, u.z, uBase(u), 0xffd25a, 3.0, 0.28);
  spawnFloater(u.x, h + 0.30, u.z, '불멸의 봉인', 'lvup');''')

# ══════ 10. PvP 스킬 — 중복 링·버스트 제거 ══════
rep("try { const hitY0 = MODELS[other.kind].nativeH * uBase(other) * 0.62; spawnSkillVfx(u, other, c, hitY0); spawnRing(other.x, other.z, GRADES[c.grade].hex, 0.25, 1.25, 0.45, 0.03, 0.95); spawnBurst(other.x, hitY0, other.z, GRADES[c.grade].hex, 10, 1.1, 0.10, 0.42, 0.6); } catch (e) {}",
    "try { const hitY0 = MODELS[other.kind].nativeH * uBase(other) * 0.62; spawnSkillVfx(u, other, c, hitY0); } catch (e) {}")

# ══════ 11. 제단/이스터에그 — 흰빛 얇은 링 제거 (2곳) ══════
rep("spawnRing(p.x, p.z, 0xffe08a, 0.25, 1.7, 0.55, 0.04, 0.95); spawnRing(p.x, p.z, 0xfff3c4, 0.18, 0.9, 0.4, 0.05, 0.8, true);",
    "spawnRing(p.x, p.z, 0xffe08a, 0.25, 1.7, 0.55, 0.04, 0.95);", 1)
rep("spawnRing(x, z, 0xffe08a, 0.25, 1.7, 0.55, 0.04, 0.95); spawnRing(x, z, 0xfff3c4, 0.18, 0.9, 0.4, 0.05, 0.8, true);",
    "spawnRing(x, z, 0xffe08a, 0.25, 1.7, 0.55, 0.04, 0.95);", 1)

# ══════ 12. 검증 API — fxInfo 갱신 + vfxInfo/debugFxSetT 추가 ══════
rep("  A.fxInfo = () => fxList.map(f => ({ kind: f.kind, ringGeo: f.mesh && f.mesh.geometry ? (f.mesh.geometry === _ringThinGeo ? 'thin' : (f.mesh.geometry === _ringUnitGeo ? 'unit' : 'other')) : null, r0: f.r0, r1: f.r1, op: f.op, dur: f.dur, t: +f.t.toFixed(2), color: f.mat && f.mat.color ? '#' + f.mat.color.getHexString() : (f.colorHex != null ? '#' + f.colorHex.toString(16).padStart(6, '0') : null), cls: f.cls || '' }));",
    "  A.fxInfo = () => fxList.map(f => ({ kind: f.kind, ringGeo: f.kind === 'ring' ? (f.thin ? 'thin' : 'soft') : (f.mesh && f.mesh.geometry ? (f.mesh.geometry === _ringThinGeo ? 'thin' : (f.mesh.geometry === _ringUnitGeo ? 'unit' : 'other')) : null), r0: f.r0, r1: f.r1, op: f.op, dur: f.dur, t: +f.t.toFixed(2), color: f.mat && f.mat.color ? '#' + f.mat.color.getHexString() : (f.colorHex != null ? '#' + f.colorHex.toString(16).padStart(6, '0') : null), cls: f.cls || '', tex: f.mat && f.mat.map && f.mat.map.image ? f.mat.map.image.width : 0 }));\n"
    "  /* v5.6.11 검증 API — fxList 종류별 집계 · 링/코어/아크 실측(스케일·회전·불투명도·텍스처) */\n"
    "  A.vfxInfo = () => {\n"
    "    const byKind = {}; fxList.forEach(f => { byKind[f.kind] = (byKind[f.kind] || 0) + 1; });\n"
    "    const texName = (t) => (!_vfxTex || !t) ? 'none' : (t === _vfxTex.ringSoft ? 'ringSoft' : (t === _vfxTex.ringThin ? 'ringThin' : (t === _vfxTex.arcR ? 'arcR' : (t === _vfxTex.arcL ? 'arcL' : (t === _vfxTex.star ? 'star' : (t === _vfxTex.ember ? 'ember' : 'other'))))));\n"
    "    return {\n"
    "      count: fxList.length, byKind: byKind, lite: !!state.lite, paused: !!state.fxPaused,\n"
    "      textures: _vfxTex ? Object.keys(_vfxTex).map(k => ({ key: k, w: _vfxTex[k].image ? _vfxTex[k].image.width : 0, h: _vfxTex[k].image ? _vfxTex[k].image.height : 0 })) : null,\n"
    "      rings: fxList.filter(f => f.kind === 'ring').map(f => ({ thin: !!f.thin, t: +f.t.toFixed(3), dur: +(f.dur || 0).toFixed(3), r0: f.r0, r1: f.r1, op: +(f.mat.opacity || 0).toFixed(3), scale: +(f.mesh.scale.x || 0).toFixed(3), rot: +(f.mesh.rotation.z || 0).toFixed(3), spin: +(f.spin || 0).toFixed(3), y: +(f.mesh.position.y || 0).toFixed(3), color: '#' + f.mat.color.getHexString(), tex: texName(f.mat.map) })),\n"
    "      sparks: fxList.filter(f => f.kind === 'spark').map(f => ({ op: +(f.mat.opacity || 0).toFixed(3), rot: +(f.mat.rotation || 0).toFixed(3), s: +(f.sprite.scale.x || 0).toFixed(3), tex: texName(f.mat.map) })),\n"
    "      arcs: fxList.filter(f => f.kind === 'arc').map(f => ({ op: +(f.mat.opacity || 0).toFixed(3), rot: +f.mat.rotation.toFixed(3), sx: +f.sprite.scale.x.toFixed(3), sy: +f.sprite.scale.y.toFixed(3), tex: texName(f.mat.map), color: '#' + f.mat.color.getHexString() })),\n"
    "      particles: fxList.filter(f => f.kind === 'particle').map(f => ({ op: +(f.mat.opacity || 0).toFixed(3), rot: +(f.mat.rotation || 0).toFixed(3), tex: texName(f.mat.map), sx: +f.sprite.scale.x.toFixed(3), sy: +f.sprite.scale.y.toFixed(3) })),\n"
    "    };\n"
    "  };\n"
    "  A.debugFxSetT = (t) => { const T = Number(t) || 0; fxList.forEach(f => { if (f.t != null && f.kind !== 'tele' && f.kind !== 'runering') f.t = Math.min((f.dur || 1) * 0.92, T); }); return fxList.length; };\n"
    "  /* v5.6.11 검증용: 임의 직업(검성·세이렌·법사 등)의 스킬 VFX 를 대상 지점에 직접 재생 (파티에 없어도 아크/링 확인) */\n"
    "  A.debugSkillVfx = (key, grade, x, z) => { try { const fakeC = { key: key || 'karina', grade: grade || 'hidden' }; const uu = { x: x, z: z, base: 1, kind: 'karina' }; const ee = { x: x, z: z }; spawnSkillVfx(uu, ee, fakeC, 0.62); return { key: fakeC.key, grade: fakeC.grade, mc: motionClassOf(fakeC.key), aoe: skillAoeRadius(fakeC, motionClassOf(fakeC.key)), ringHex: skillRingHex(fakeC, motionClassOf(fakeC.key)) }; } catch (e) { return { __err: String(e && e.stack || e) }; } };")

# ══════ 쓰기 ══════
if src == orig:
    raise SystemExit('no change')
io.open(P, 'w', encoding='utf-8').write(src)
print('PATCH OK bytes', len(orig), '->', len(src))
