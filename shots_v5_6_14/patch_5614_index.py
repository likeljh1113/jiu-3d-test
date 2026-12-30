#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.14 패치 — index.html: 10연차 대성당 2D 전신 누끼 레이어드 무대 연결 · 버전 배지 v5.6.14 · ?v=5614 · 회귀 0
   · 새 모듈 assets/cathedral_2d_v5614.js?v=5614 로드
   · startSummonStage: CATHEDRAL_2D_V5614 있으면 2D 무대, 없으면 기존 3D 폴백(보존)
   · updateSummonStage: c2d 있으면 2D 업데이트 후 조기 반환
   · endSummonCine: 2D 무대 dispose + 클래스 제거
   · 메인 RAF: c2d 면 renderer.render(scene) 생략
   · 클릭/터치 스킵(#summonCine 빈곳 탭) · A.v5614 API · v5610.cathedral() 2D 대응
"""
import re, sys, io

ROOT = '/workspace/work/jiu-3d-test-ghpages'
p = f'{ROOT}/index.html'
s = open(p, encoding='utf-8').read()
orig_len = len(s)
changes = []

def rep(old, new, count=1, label=''):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count} occurrence(s), found {n}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ── 1. 버전 문자열 (사용자 표시 4곳) ──
rep('<title>《JIU ONLINE》 3D · v5.6.13 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.14 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.13</span>', '<span class="hud-badge">3D · v5.6.14</span>', 1, 'hud-badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.13</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.14</div>', 1, 'sheet-kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.13 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.13 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.14 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.14 · ' + label);", 1, 'doc-title')

# ── 2. 스크립트 include (cathedral_reveal_spec.js 뒤) ──
rep('<script src="assets/cathedral_reveal_spec.js"></script>',
    '<script src="assets/cathedral_reveal_spec.js"></script>\n<!-- v5.6.14: 10연차 대성당 «2D 전신 투명 누끼 29종» 레이어드 라이브 무대 (0 크레딧 · ?v=5614) -->\n<script src="assets/cathedral_2d_v5614.js?v=5614"></script>', 1, 'script-include')

# ── 3. CSS (head 끝 직전) ──
CSS = r'''<!-- v5.6.14: 10연차 대성당 «2D 전신 투명 누끼» 레이어드 라이브 무대 (0 크레딧 · ?v=5614) -->
<style id="v5614Css">
/* ═════════════ v5.6.14 — 10연차 대성당 2D 전신 누끼 레이어드 무대 (DOM + CSS keyframes + Canvas 파티클 · ?v=5614) ═════════════ */
#summonCine.stage.c2d{background:#04050a}
#summonCine.c2d .sc-stagehint{display:none!important}
.c2d-root{position:absolute;inset:0;z-index:1;overflow:hidden;background:#04050a;pointer-events:none;will-change:opacity}
.c2d-design{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:1280px;height:720px;--dh:720px;overflow:hidden;background:#04050a}
.c2d-bg{position:absolute;inset:-2%;z-index:0;background:url("assets/summon_sanctuary_bg.png?v=5614") center/cover no-repeat;transform-origin:50% 42%;animation:c2dKen 9.5s ease-out both;will-change:transform}
.c2d-wash{position:absolute;inset:0;z-index:2;pointer-events:none;mix-blend-mode:screen;
  background:radial-gradient(ellipse 64% 54% at 50% 78%, rgba(var(--rgb),.44) 0%, rgba(var(--rgb),.17) 42%, rgba(var(--rgb),0) 74%),
             radial-gradient(ellipse 86% 62% at 50% 4%, rgba(var(--rgb),.22) 0%, rgba(var(--rgb),0) 70%);
  opacity:var(--wash);animation:c2dWash 4.4s ease-in-out infinite}
.c2d-halo{position:absolute;left:50.2%;top:81.6%;z-index:4;width:calc(var(--dh)*1.42);height:calc(var(--dh)*0.42);transform:translate(-50%,-50%);border-radius:50%;pointer-events:none;mix-blend-mode:screen;
  background:radial-gradient(ellipse at center, rgba(var(--rgb),.62) 0%, rgba(var(--rgb),.26) 38%, rgba(var(--rgb),0) 70%);
  opacity:var(--halo);filter:blur(calc(var(--dh)*0.008));animation:c2dHalo 4.8s ease-in-out infinite}
.c2d-rays{position:absolute;inset:0;z-index:5;pointer-events:none;mix-blend-mode:screen;opacity:var(--ray)}
.c2d-ray{position:absolute;top:-4%;height:97%;display:block;filter:blur(calc(var(--dh)*0.014));transform-origin:50% 0;
  background:linear-gradient(to bottom, rgba(var(--rgb),0) 0%, rgba(var(--rgb),.58) 15%, rgba(var(--rgb),.26) 52%, rgba(var(--rgb),0) 100%);
  clip-path:polygon(44% 0%,56% 0%,100% 100%,0% 100%)}
.c2d-ray.r1{left:36%;width:28%;animation:c2dRay 4.1s ease-in-out infinite}
.c2d-ray.r2{left:23%;width:23%;transform:rotate(-5.5deg);opacity:.8;animation:c2dRay 5.3s ease-in-out -1.2s infinite}
.c2d-ray.r3{left:54%;width:23%;transform:rotate(5.5deg);opacity:.8;animation:c2dRay 4.7s ease-in-out -2.1s infinite}
.c2d-ray.r4{left:43%;width:14%;opacity:.95;animation:c2dRay 3.4s ease-in-out -0.7s infinite}
.c2d-rune{position:absolute;left:50.22%;top:80.95%;z-index:6;width:calc(var(--dh)*0.6746);height:calc(var(--dh)*0.1693);transform:translate(-50%,-50%);pointer-events:none;mix-blend-mode:screen}
.c2d-rune-core,.c2d-rune-bloom{position:absolute;display:block;inset:0;background-color:var(--gc);
  -webkit-mask-image:url("assets/summon_rune_circle_mask_white.webp?v=5614");mask-image:url("assets/summon_rune_circle_mask_white.webp?v=5614");
  -webkit-mask-position:center;mask-position:center;-webkit-mask-size:100% 100%;mask-size:100% 100%;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat}
.c2d-rune-core{opacity:var(--rune);animation:c2dRune 3.6s ease-in-out infinite}
.c2d-rune-bloom{inset:-7%;filter:blur(calc(var(--dh)*0.009));opacity:calc(var(--rune)*0.55);animation:c2dBloom 3.6s ease-in-out infinite}
.c2d-footglow{position:absolute;left:calc(var(--u)*100%);top:calc(var(--v)*100%);width:calc(var(--dh)*var(--vh)*1.55);height:calc(var(--dh)*var(--vh)*0.32);transform:translate(-50%,-46%);z-index:var(--z);border-radius:50%;pointer-events:none;mix-blend-mode:screen;
  background:radial-gradient(ellipse at center, rgba(var(--crgb),.70) 0%, rgba(var(--crgb),.26) 40%, rgba(var(--crgb),0) 72%);
  opacity:var(--fgo);filter:blur(calc(var(--dh)*0.005));animation:c2dFoot 4.4s ease-in-out infinite;animation-delay:var(--ph)}
.c2d-shadow{position:absolute;left:calc(var(--u)*100%);top:calc(var(--v)*100%);width:calc(var(--dh)*var(--vh)*1.02);height:calc(var(--dh)*var(--vh)*0.22);transform:translate(-50%,-42%);z-index:var(--z);border-radius:50%;pointer-events:none;
  background:radial-gradient(ellipse at center, rgba(0,0,0,.82) 0%, rgba(0,0,0,.55) 30%, rgba(0,0,0,.22) 56%, rgba(0,0,0,0) 74%);
  filter:blur(calc(var(--dh)*0.004));animation:c2dShadow var(--bd) ease-in-out infinite;animation-delay:var(--ph)}
.c2d-char{position:absolute;left:calc(var(--u)*100% + var(--dh)*var(--ihf)*0.75*var(--fxf));top:calc(var(--v)*100% + var(--dh)*var(--ihf)*var(--fpp));transform:translate(-50%,-100%);z-index:var(--z);pointer-events:none;will-change:transform}
.c2d-ent{display:block;transform-origin:50% 100%;animation:c2dEnter .95s cubic-bezier(.17,.84,.29,1) both;animation-delay:var(--d);will-change:transform,opacity}
.c2d-breathe{display:block;transform-origin:50% 100%;animation:c2dBreathe var(--bd) ease-in-out infinite;animation-delay:var(--bph);will-change:transform}
.c2d-sway{display:block;transform-origin:50% 100%;animation:c2dSway var(--sd) ease-in-out infinite;animation-delay:var(--sph);will-change:transform}
.c2d-img{display:block;height:calc(var(--dh)*var(--ihf));width:auto;max-width:none;user-select:none;-webkit-user-drag:none;
  filter:drop-shadow(0 calc(var(--dh)*0.004) calc(var(--dh)*0.006) rgba(0,0,0,.55)) drop-shadow(0 0 calc(var(--dh)*0.018*var(--gr)) rgba(var(--crgb),var(--gla)))}
.c2d-char.is-ace .c2d-img{filter:drop-shadow(0 calc(var(--dh)*0.004) calc(var(--dh)*0.006) rgba(0,0,0,.55)) drop-shadow(0 0 calc(var(--dh)*0.024*var(--gr)) rgba(var(--crgb),var(--gla))) brightness(1.04)}
.c2d-ace-burst{position:absolute;left:50%;top:46%;width:196%;aspect-ratio:1/1;transform:translate(-50%,-50%);border-radius:50%;pointer-events:none;mix-blend-mode:screen;
  background:repeating-conic-gradient(from 0deg, rgba(var(--crgb),0) 0deg 7deg, rgba(var(--crgb),.62) 8.5deg 10.5deg, rgba(var(--crgb),0) 12deg 18deg);
  -webkit-mask-image:radial-gradient(circle, rgba(0,0,0,.95) 0%, rgba(0,0,0,.5) 34%, rgba(0,0,0,0) 68%);mask-image:radial-gradient(circle, rgba(0,0,0,.95) 0%, rgba(0,0,0,.5) 34%, rgba(0,0,0,0) 68%);
  opacity:var(--aceop);animation:c2dAceSpin 34s linear infinite,c2dAcePulse 3.4s ease-in-out infinite}
.c2d-thread{position:absolute;left:50%;bottom:0;width:78%;height:128%;transform:translateX(-50%) scaleX(.4);transform-origin:50% 100%;pointer-events:none;mix-blend-mode:screen;opacity:0;border-radius:50% 50% 0 0;
  background:linear-gradient(to top, rgba(var(--crgb),.85) 0%, rgba(var(--crgb),.42) 30%, rgba(var(--crgb),.12) 62%, rgba(var(--crgb),0) 100%);
  filter:blur(calc(var(--dh)*0.008));animation:c2dThread .92s ease-out both;animation-delay:var(--d)}
.c2d-burst{position:absolute;left:50%;top:28%;width:142%;aspect-ratio:1/1;transform:translate(-50%,-50%) scale(.2);border-radius:50%;pointer-events:none;mix-blend-mode:screen;opacity:0;
  background:radial-gradient(circle, rgba(255,255,255,.95) 0%, rgba(var(--crgb),.88) 16%, rgba(var(--crgb),.30) 40%, rgba(var(--crgb),0) 68%);
  animation:c2dBurst .86s cubic-bezier(.16,.7,.3,1) both;animation-delay:calc(var(--d) + .62s)}
.c2d-ring{position:absolute;left:50%;bottom:0;width:122%;height:23%;transform:translate(-50%,50%) scale(.4);border-radius:50%;pointer-events:none;opacity:0;mix-blend-mode:screen;
  border:2px solid rgba(var(--crgb),.85);box-shadow:0 0 calc(var(--dh)*0.012) rgba(var(--crgb),.8);
  animation:c2dRing 1s ease-out both;animation-delay:calc(var(--d) + .58s)}
.c2d-motes{position:absolute;inset:0;width:100%;height:100%;z-index:70;pointer-events:none}
.c2d-vignette{position:absolute;inset:0;z-index:85;pointer-events:none;background:radial-gradient(ellipse 78% 74% at 50% 54%, rgba(0,0,0,0) 52%, rgba(2,3,7,.62) 100%)}
@keyframes c2dKen{0%{transform:scale(1.0)}100%{transform:scale(1.04)}}
@keyframes c2dEnter{0%{opacity:0;transform:translateY(calc(var(--dh)*0.12)) scale(.84)}55%{opacity:1}100%{opacity:1;transform:translateY(0) scale(1)}}
@keyframes c2dBreathe{0%,100%{transform:scaleY(1) scaleX(1)}50%{transform:scaleY(calc(1 + var(--amp))) scaleX(calc(1 - var(--amp)*0.45))}}
@keyframes c2dSway{0%,100%{transform:rotate(calc(var(--sway)*-1))}50%{transform:rotate(var(--sway))}}
@keyframes c2dHalo{0%,100%{opacity:var(--halo)}50%{opacity:calc(var(--halo)*.72)}}
@keyframes c2dFoot{0%,100%{opacity:var(--fgo)}50%{opacity:calc(var(--fgo)*.68)}}
@keyframes c2dRune{0%,100%{opacity:var(--rune)}50%{opacity:calc(var(--rune)*.76)}}
@keyframes c2dBloom{0%,100%{opacity:calc(var(--rune)*.62)}50%{opacity:calc(var(--rune)*.28)}}
@keyframes c2dWash{0%,100%{opacity:var(--wash)}50%{opacity:calc(var(--wash)*.78)}}
@keyframes c2dRay{0%,100%{opacity:.5}50%{opacity:1}}
@keyframes c2dAceSpin{0%{transform:translate(-50%,-50%) rotate(0deg)}100%{transform:translate(-50%,-50%) rotate(360deg)}}
@keyframes c2dAcePulse{0%,100%{opacity:var(--aceop)}50%{opacity:calc(var(--aceop)*.6)}}
@keyframes c2dShadow{0%,100%{transform:translate(-50%,-42%) scaleX(1);opacity:.95}50%{transform:translate(-50%,-42%) scaleX(.92);opacity:.8}}
@keyframes c2dThread{0%{opacity:0;transform:translateX(-50%) scaleX(.3)}28%{opacity:.9}100%{opacity:0;transform:translateX(-50%) scaleX(1.15)}}
@keyframes c2dBurst{0%{opacity:0;transform:translate(-50%,-50%) scale(.22)}22%{opacity:1}100%{opacity:0;transform:translate(-50%,-50%) scale(1.9)}}
@keyframes c2dRing{0%{opacity:0;transform:translate(-50%,50%) scale(.35)}18%{opacity:.95}100%{opacity:0;transform:translate(-50%,50%) scale(1.9)}}
</style>
'''
rep('</head>', CSS + '</head>', 1, 'css-block')

# ── 4. summonCine 상태에 c2d 추가 ──
rep('runeMaskTex: null, actorMeta: {} };', 'runeMaskTex: null, actorMeta: {}, c2d: null };', 1, 'state-c2d')

# ── 5. startSummonStage — 2D 무대 우선, 3D 폴백 보존 ──
i0 = s.index('function startSummonStage() {')
i1 = s.index('\nfunction updateSummonStage(rawDt, t) {', i0)
old_start = s[i0:i1]
new_start = r'''function startSummonStage() {
  if (!summonCine.active) return;
  const el = document.getElementById('summonCine'); if (!el) return;
  const v = document.getElementById('summonVideo'); try { v.pause(); } catch (e) {}
  clearTimeout(summonCine.phaseT);
  summonCine.phase = 'stage'; summonCine.t = 0;
  el.classList.add('stage');
  document.body.classList.add('summon-cine-on');
  const g = summonCine.grade, G = GRADES[g] || GRADES.common;
  const hex = parseInt(String(G.color || '#cfd6e2').replace('#', ''), 16) || 0xffe9a8;
  /* 10연차 정렬: 1순위 센터(best) → 오른팔 → 왼팔 → 4~10순위 계단식 */
  const best = summonCine.best;
  const list = [best].concat((summonCine.out || []).filter(c => c && c !== best)).slice(0, 10);

  /* ═══════ v5.6.14 — 10연차 대성당 «2D 전신 투명 누끼 29종» 레이어드 라이브 무대 (0 크레딧 · ?v=5614) ═══════
     · GLB 3D 배우(로봇 포즈) 대신 29종 전신 누끼 WebP 를 DOM 레이어로 세운다 (원근 V자/반원 2열 포메이션)
     · 실패/모듈 부재 시 아래 기존 3D 대성당(v5.6.10)으로 무손상 폴백 */
  try {
    const C2D = (typeof window !== 'undefined' && window.CATHEDRAL_2D_V5614) ? window.CATHEDRAL_2D_V5614 : null;
    if (C2D && C2D.build) {
      if (summonCine.c2d) { try { C2D.dispose(summonCine.c2d); } catch (e0) {} summonCine.c2d = null; }
      const units = list.map(c => c ? ({ key: c.key, name: c.name, grade: c.grade, cm: (MODELS[c.key] || {}).cm }) : null);
      const hiGrade = (window.CATHEDRAL_REVEAL_V5610 && window.CATHEDRAL_REVEAL_V5610.highestGrade) ? window.CATHEDRAL_REVEAL_V5610.highestGrade(units.filter(Boolean).map(u => u.grade)) : g;
      const st2 = C2D.build(el, { units: units, highest: hiGrade || g });
      if (st2 && st2.units && st2.units.length) {
        summonCine.c2d = st2;
        summonCine.floorGrade = st2.highest; summonCine.highestGrade = st2.highest;
        summonCine.actors = st2.units.map((u, i) => ({ key: u.key, root: { position: { x: 0, y: 0, z: 0 } }, slotY: 0, shadow: null, cathedral: true, c2d: true, slotIdx: i, comp: list[i] || null }));
        summonCine.actor = summonCine.actors[0] || null;
        summonCine.actorKey = summonCine.actor ? summonCine.actor.key : null;
        summonCine.actorMeta = {};
        st2.units.forEach((u, i) => { summonCine.actorMeta[i] = { preset: 'cutout2d:' + u.role, onDais: u.v >= 0.80, shadow: true, grade: u.grade, role: u.role, phase: u.motion ? u.motion.phase : null }; });
        el.classList.add('c2d');
        /* 혹시 남아 있는 3D 스테이지 연출물이 있으면 숨김 (장면 재사용 대비) */
        try {
          if (summonCine.floorRune) { if (summonCine.scene) summonCine.scene.remove(summonCine.floorRune.group); if (summonCine.floorRune.dispose) summonCine.floorRune.dispose(); summonCine.floorRune = null; }
          if (summonCine.rune) summonCine.rune.material.opacity = 0;
          if (summonCine.rune2) summonCine.rune2.material.opacity = 0;
          if (summonCine.pillar) summonCine.pillar.material.opacity = 0;
          if (summonCine.glowDisc) summonCine.glowDisc.material.opacity = 0;
        } catch (e1) {}
        return;
      }
    }
  } catch (e2d) { try { window.__errors.push('cathedral2d:' + (e2d && e2d.message)); } catch (e3) {} summonCine.c2d = null; try { el.classList.remove('c2d'); } catch (e4) {} }

  /* ── 기존 3D 대성당 (v5.6.10) — 모듈 부재/실패 시 무손상 폴백 ── */
  try { ensureSummonStage(); } catch (e) { v56Err('summonStage', e); endSummonCine(); return; }
  try { layoutSummonStageBackdrop(); } catch (e) {}
  try {
    /* v5.6.5 (2518): 대성당 실제 황금 룬(summon_rune_circle_alpha)만 — 등급 컬러 파문 링 3개·요동치는 두 번째 룬 제거 */
    summonCine.rune.material.color.setHex(0xffe9a8); summonCine.rune.material.opacity = 0;
    if (summonCine.rune2) { summonCine.rune2.material.opacity = 0; summonCine.rune2.visible = false; }
    summonCine.pillar.material.color.setHex(hex); summonCine.pillar.material.opacity = 0;
    if (summonCine.glowDisc) { summonCine.glowDisc.material.color.setHex(hex); summonCine.glowDisc.material.opacity = 0; }
    for (const r of (summonCine.rings || [])) { try { if (r.mesh.parent) r.mesh.parent.remove(r.mesh); r.mesh.material.dispose(); r.mesh.geometry.dispose(); } catch (e) {} }
    summonCine.rings = [];
    /* v5.6.10: 대성당 바닥 룬 — 평면 고정(회전 0) · 최고 등급 컬러 은은한 발광 · 빛가루 (cathedral_reveal_v5610) */
    try {
      const SPC0 = window.CATHEDRAL_REVEAL_SPEC, CD0 = window.CATHEDRAL_REVEAL_V5610;
      if (summonCine.floorRune) { try { summonCine.scene.remove(summonCine.floorRune.group); summonCine.floorRune.dispose(); } catch (e0) {} summonCine.floorRune = null; }
      if (SPC0 && CD0) {
        const highest0 = CD0.highestGrade((list || []).filter(Boolean).map(c => c.grade));
        const fr = SPC0.createFloorRune({ texture: summonCine.runeMaskTex || null, grade: highest0, aspect: innerWidth / Math.max(1, innerHeight), motes: true });
        if (fr) { summonCine.scene.add(fr.group); summonCine.floorRune = fr; summonCine.floorGrade = highest0; }
      }
    } catch (e0) { v56Err('cathedralRune', e0); }
    const readyList = list.map(c => (c && state.loaded[c.key]) ? c : null);
    if (readyList.some(Boolean)) buildSummonActors(readyList, hex);
    const missing = list.filter(c => c && !state.loaded[c.key]);
    if (missing.length) {
      Promise.all(missing.map(c => loadOne(c.key).catch(() => false))).then(() => {
        if (summonCine.active && summonCine.phase === 'stage') buildSummonActors(list.map(c => (c && state.loaded[c.key]) ? c : null), hex);
      }).catch(() => {});
    }
  } catch (e) { v56Err('summonStage2', e); }
}
'''
s = s[:i0] + new_start + s[i1:]
changes.append('startSummonStage')

# ── 6. updateSummonStage — 2D 분기 ──
anchor = "  const down = st > summonCine.stageDur - 1.1 ? Math.max(0, (summonCine.stageDur - st) / 1.1) : 1;\n  const SPC = (typeof window !== 'undefined' && window.CATHEDRAL_REVEAL_SPEC) ? window.CATHEDRAL_REVEAL_SPEC : null;"
rep(anchor, "  const down = st > summonCine.stageDur - 1.1 ? Math.max(0, (summonCine.stageDur - st) / 1.1) : 1;\n  /* v5.6.14 — 10연차 대성당 2D 전신 누끼 레이어드 무대 (0 크레딧): CSS keyframes + Canvas 파티클 업데이트 */\n  if (summonCine.c2d) {\n    try { const C2D = window.CATHEDRAL_2D_V5614; if (C2D && C2D.update) C2D.update(summonCine.c2d, st, rawDt, down); } catch (e2d) { v56Err('cathedral2dUpd', e2d); }\n    if (st >= summonCine.stageDur) endSummonCine();\n    return;\n  }\n  const SPC = (typeof window !== 'undefined' && window.CATHEDRAL_REVEAL_SPEC) ? window.CATHEDRAL_REVEAL_SPEC : null;", 1, 'updateSummonStage')

# ── 7. endSummonCine — dispose ──
rep("""function endSummonCine() {
  if (!summonCine.active) return;
  clearTimeout(summonCine.phaseT);
  const el = document.getElementById('summonCine'); if (el) { el.hidden = true; el.classList.remove('stage'); }
  document.body.classList.remove('summon-cine-on');""",
"""function endSummonCine() {
  if (!summonCine.active) return;
  clearTimeout(summonCine.phaseT);
  try { const C2D = window.CATHEDRAL_2D_V5614; if (summonCine.c2d && C2D && C2D.dispose) C2D.dispose(summonCine.c2d); } catch (e) {}
  summonCine.c2d = null;
  const el = document.getElementById('summonCine'); if (el) { el.hidden = true; el.classList.remove('stage'); el.classList.remove('c2d'); }
  document.body.classList.remove('summon-cine-on');""", 1, 'endSummonCine')

# ── 8. 메인 RAF 루프 ──
rep("""  if (summonCine.active) {
    if (summonCine.phase === 'stage' && summonCine.scene && summonCine.cam) {
      try { updateSummonStage(rawDt, t); renderer.render(summonCine.scene, summonCine.cam); }
      catch (e) { v56Err('summonLoop', e); try { endSummonCine(); } catch (e2) {} }
    }""",
"""  if (summonCine.active) {
    if (summonCine.phase === 'stage' && (summonCine.c2d || (summonCine.scene && summonCine.cam))) {
      try { updateSummonStage(rawDt, t); if (!summonCine.c2d) renderer.render(summonCine.scene, summonCine.cam); }
      catch (e) { v56Err('summonLoop', e); try { endSummonCine(); } catch (e2) {} }
    }""", 1, 'main-loop')

# ── 9. 클릭/터치 스킵 (스킵 버튼 외 빈 곳 탭) ──
rep("  if (_scSkip) _scSkip.addEventListener('click', () => skipSummonCine());",
"""  if (_scSkip) _scSkip.addEventListener('click', () => skipSummonCine());
  /* v5.6.14: 터치/클릭 스킵 — 영상·2D 무대 어디든(버튼 제외) 탭하면 건너뛰기 */
  const _scOverlay = document.getElementById('summonCine');
  if (_scOverlay) _scOverlay.addEventListener('click', e => { const tg = e.target; if (tg && tg.closest && tg.closest('button')) return; if (summonCine.active) skipSummonCine(); });""", 1, 'click-skip')

# ── 10. v5610.cathedral() → v5614CathedralInfo() ──
m0 = s.find('      cathedral: () => ({ active: !!summonCine.active')
if m0 < 0:
    print('[FAIL] cathedral() not found'); sys.exit(1)
m1 = s.index('openTravelChoice:', m0)
m1 = s.rfind('\n', m0, m1) + 1
s = s[:m0] + "      cathedral: () => v5614CathedralInfo(),\n" + s[m1:]
changes.append('cathedral-api')

# v5614CathedralInfo 함수 — v5613SetupApi 호출 직전에 정의
rep("  try { v5613SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5613Api:' + (e && e.message)); } catch (e2) {} }",
"""  try { v5613SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5613Api:' + (e && e.message)); } catch (e2) {} }
  try { v5614SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5614Api:' + (e && e.message)); } catch (e2) {} }""", 1, 'v5614-api-call')

V5614_JS = r'''
/* ═════════════ v5.6.14 — 10연차 대성당 2D 전신 누끼 레이어드 무대 (0 크레딧 · ?v=5614) ═════════════ */
function v5614CathedralInfo() {
  var C2D = (typeof window !== 'undefined') ? window.CATHEDRAL_2D_V5614 : null;
  if (summonCine.c2d && C2D && C2D.stageInfo) {
    var si = C2D.stageInfo(summonCine.c2d);
    return { active: !!summonCine.active, phase: summonCine.phase, grade: summonCine.grade, highest: summonCine.floorGrade || summonCine.highestGrade || null,
      floorRune: !!(si && si.rune && si.rune.visible), mode: '2d', c2d: si, runeRot: null, runeOp: si && si.rune ? si.rune.opacity : null,
      actors: ((si && si.chars) || []).map(function (c) { return { key: c.key, y: 0, slotY: 0, grounded: !!c.grounded, yaw: 0, cathedral: true, shadow: !!c.shadow, slotIdx: c.idx, meta: { preset: 'cutout2d', onDais: c.onDais, grade: c.grade, role: c.role, phase: c.phase } }; }) };
  }
  return { active: !!summonCine.active, phase: summonCine.phase, grade: summonCine.grade, highest: summonCine.floorGrade || summonCine.highestGrade || null, floorRune: !!summonCine.floorRune, mode: '3d',
    runeRot: (summonCine.floorRune && summonCine.floorRune.rune) ? [summonCine.floorRune.rune.rotation.x.toFixed(2), summonCine.floorRune.rune.rotation.y.toFixed(2), summonCine.floorRune.rune.rotation.z.toFixed(2)] : null,
    runeOp: (summonCine.floorRune && summonCine.floorRune.rune) ? +summonCine.floorRune.rune.material.opacity.toFixed(3) : null,
    actors: (summonCine.actors || []).map(function (a) { return { key: a.key, y: +a.root.position.y.toFixed(3), slotY: a.slotY != null ? +a.slotY.toFixed(3) : null, grounded: a.slotY != null ? Math.abs(a.root.position.y - a.slotY) < 0.02 : null, yaw: +(a.yaw || 0).toFixed(3), cathedral: !!a.cathedral, shadow: !!(a.shadow && a.shadow.visible), meta: summonCine.actorMeta[a.slotIdx] || null }; }) };
}
function v5614SetupApi(A) {
  A.v5614 = {
    version: 'v5.6.14',
    info: () => {
      const C2D = (typeof window !== 'undefined') ? window.CATHEDRAL_2D_V5614 : null;
      let keys = []; try { keys = C2D ? C2D.KEYS.slice() : []; } catch (e) {}
      return { version: 'v5.6.14', hasC2D: !!C2D, cutouts: keys.length, keys: keys, cacheVer: C2D ? C2D.ASSET_VER : null,
        mode: summonCine.c2d ? '2d' : (summonCine.scene ? '3d' : 'idle'),
        badge: (document.querySelector('.hud-badge') || {}).textContent || null,
        title: document.title, scripts: Array.from(document.querySelectorAll('script[src*="cathedral"]')).map(x => x.getAttribute('src')) };
    },
    cutoutUrl: (key) => (window.CATHEDRAL_2D_V5614 ? window.CATHEDRAL_2D_V5614.cutoutUrl(key) : null),
    cutoutTable: () => (window.CATHEDRAL_2D_V5614 ? JSON.parse(JSON.stringify(window.CATHEDRAL_2D_V5614.CUTOUTS)) : null),
    gradeGlow: () => (window.CATHEDRAL_2D_V5614 ? JSON.parse(JSON.stringify(window.CATHEDRAL_2D_V5614.GRADE_GLOW)) : null),
    slots: () => (window.CATHEDRAL_2D_V5614 ? JSON.parse(JSON.stringify(window.CATHEDRAL_2D_V5614.SLOTS)) : null),
    stageInfo: () => { const C2D = window.CATHEDRAL_2D_V5614; if (!summonCine.c2d || !C2D) return null; return C2D.stageInfo(summonCine.c2d); },
    probeMotes: () => { const C2D = window.CATHEDRAL_2D_V5614; if (!summonCine.c2d || !C2D) return null; return C2D.probeMotes(summonCine.c2d); },
    preloadAll: () => (window.CATHEDRAL_2D_V5614 ? window.CATHEDRAL_2D_V5614.preloadAll() : Promise.resolve([])),
    cpuMode: () => (summonCine.c2d ? '2d' : (summonCine.scene ? '3d' : 'idle'))
  };
}
'''
rep("\nboot();\n})();\n</script>", V5614_JS + "\nboot();\n})();\n</script>", 1, 'v5614-js-block')

# ── 저장 ──
open(p, 'w', encoding='utf-8').write(s)
print('patched index.html', orig_len, '→', len(s), 'bytes')
print('changes:', ', '.join(changes))
