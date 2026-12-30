#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JIU ONLINE 3D v5.6.19 통합 패치 (0 크레딧) — index.html 직접 패치 (백업: shots_v5_6_19/backup/index_v5618_before.html)
 ① B+C LoL식 1.15px 진색 외곽선(#1d1826 · FrontSide-under renderOrder −1 · depthWrite OFF) + 리더 금빛 림라이트(#ffd27a)
    + 기존 타겟 붉은 외곽선(__tgtFx)도 같은 FrontSide-under 셸(renderOrder −2)로 교체
 ② 카리나 너프: 영혼 소환수 각 atkRatio 0.35 · hpRatio 0.35(필드+결투장 공통) · 사물/장애물 통과(ghost phasing)
    · 영혼 수확 반경 1.9 · 계수 0.60
 ③ 아바타 합성 연출 캐릭터 → 2D 전신 투명 누끼 29종(fb_*_cutout.webp) 교체 + 호흡/등장 모션 + 접지 그림자
 ④ 버전/캐시버스팅 ?v=5619 + 검증 API A.v5619*
"""
import os, sys, hashlib

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = os.path.join(ROOT, 'index.html')
html = open(P, 'r', encoding='utf-8').read()
orig_sha = hashlib.sha256(html.encode('utf-8')).hexdigest()[:16]
if 'INK_OUTLINE' in html or 'v5619FusionStart' in html:
    print('already patched (v5.6.19 markers present) — abort'); sys.exit(1)


def rep(old, new, tag, count=1):
    global html
    c = html.count(old)
    assert c == count, ('MISS[%s] count=%d' % (tag, c))
    html = html.replace(old, new)


def cut(start, end, new, tag):
    """start 포함 ~ end 직전까지를 new 로 교체 (start/end 는 파일에서 각각 1회 등장해야 함)"""
    global html
    i = html.find(start)
    assert i >= 0 and html.count(start) == 1, ('CUT-START[%s] %d' % (tag, html.count(start)))
    j = html.find(end, i + len(start))
    assert j > i, ('CUT-END[%s]' % tag)
    html = html[:i] + new + html[j:]


# ═══════════════════════════ ④ 버전 · 캐시 버스팅 ═══════════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.18 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.19 · 태초의 섬</title>', 'title')
rep('<span class="hud-badge">3D · v5.6.18</span>', '<span class="hud-badge">3D · v5.6.19</span>', 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.18</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.19</div>', 'kicker')
rep("state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.18 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.18 · ' + label)",
    "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.19 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.19 · ' + label)", 'maptitle')
rep("const HERO_ICON_VER = '5618';", "const HERO_ICON_VER = '5619';   // v5.6.19: ?v=5619 캐시 버스팅", 'iconver')

# ═══════════════════════════ ① B+C 외곽선 모듈 ═══════════════════════════
OUTLINE_MODULE = r'''
/* ═══════════ v5.6.19 (#67819 확정) — LoL식 캐릭·몹 공통 1.15px 진색 외곽선 + 리더 금빛 림라이트 (0 크레딧) ═══════════
   · [B] 진색 외곽선(#1d1826 · 1.15 CSS px 고정) = FrontSide-under 방식:
       FrontSide 셸 · renderOrder −1 · depthWrite OFF — 껍질을 '본체보다 먼저' 깔면 뒤이어 그려지는 불투명 본체가 안쪽을 덮어
       실루엣 바깥 1.15px 링만 남는다 (Tripo GLB 양면 망토·치맛자락에서 BackSide 껍질이 망토 뒷장을 통째로 덧칠하는 아티팩트 0)
   · 두께는 직교 카메라 기준 화면 px 고정: world = px × (frustumH / innerHeight) — 카메라 거리·깊이 무관
   · 프래그먼트는 톤맵·출력 인코딩을 건너뛰고 리터럴 #1d1826 출력 (순수 #000 아님)
   · [C] 리더(karinaUnit)만 금빛 프레넬 림라이트 셸 1장 (#ffd27a · Additive · pow 3.0 · 상단 가중 0.35 · 강도 0.85)
   · 기존 타겟 붉은 외곽선(__tgtFx)도 같은 FrontSide-under 셸(0xff2b2b · 0.015 world ≈ 2.1px · renderOrder −2)로 교체 → 망토 뒷장 붉은 덧칠 버그 해소
   · 원본 재질·GLB·텍스처 무수정 · 새 GLB/텍스처 0 · 유닛당 드로우콜 +1(리더 +1) · 커버리지 = partyUnits + summonUnits + 살아있는 enemies */
const INK_INK_ORDER = -1, INK_TGT_ORDER = -2, INK_RIM_ORDER = 15;
const INK_OUTLINE = {
  enabled: true, legacyTarget: false, px: 1.15, colorHex: 0x1d1826, rimColorHex: 0xffd27a,
  rimPx: 0.22, rimStr: 0.85, rimPow: 3.0, rimTop: 0.35,
  _uW: { value: 0.00822 }, _uRimW: { value: 0.0018 }, _uColor: { value: new THREE.Color(0x1d1826) },
  _uRimColor: { value: new THREE.Color(0xffd27a) }, _uRimStr: { value: 0.85 }, _uRimPow: { value: 3.0 }, _uRimTop: { value: 0.35 },
  tracked: [], attaches: 0, detaches: 0, syncs: 0,
};
function inkUnitsAll() {
  const out = [];
  for (const u of partyUnits) if (u) out.push(u);
  for (const u of (state.summonUnits || [])) if (u) out.push(u);
  for (const e of enemies) if (e && !e.dying) out.push(e);
  return out;
}
function inkWorldPerPx() {
  if (state.view === 'battle' && orthoCam && (orthoCam.top - orthoCam.bottom) > 0.01) return (orthoCam.top - orthoCam.bottom) / innerHeight;
  if (camera && camera.isOrthographicCamera) return (camera.top - camera.bottom) / innerHeight;
  const d = camera && camera.position ? Math.max(0.1, Math.abs(camera.position.z)) : 1;
  return (2 * Math.tan((camera && camera.fov ? camera.fov : 32) * Math.PI / 360) * d) / innerHeight;
}
function makeInkMat(skinned) {
  /* FrontSide 껍질을 '본체보다 먼저(renderOrder −1) · 깊이 쓰기 OFF' 로 그리는 방식 — 닫힌 메시든 열린 망토(양면)든 동일하게 동작 */
  const mat = new THREE.MeshBasicMaterial({ color: INK_OUTLINE.colorHex, side: THREE.FrontSide, transparent: false, opacity: 1.0, depthWrite: false, depthTest: true, blending: THREE.NormalBlending, fog: false });
  if (skinned) mat.skinning = true;
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uInkW = INK_OUTLINE._uW;
    shader.uniforms.uInkColor = INK_OUTLINE._uColor;
    shader.vertexShader = 'uniform float uInkW;\nvarying vec3 vInkN;\n' + shader.vertexShader.replace('#include <project_vertex>',
      '#include <beginnormal_vertex>\n#include <morphnormal_vertex>\n#include <skinnormal_vertex>\n#include <defaultnormal_vertex>\n' +
      'vInkN = normalize(transformedNormal);\n' +
      'vec4 mvPosition = vec4( transformed, 1.0 );\nmvPosition = modelViewMatrix * mvPosition;\n' +
      'mvPosition.xyz += vInkN * uInkW;\ngl_Position = projectionMatrix * mvPosition;');
    shader.fragmentShader = 'uniform vec3 uInkColor;\nvarying vec3 vInkN;\n' + shader.fragmentShader.replace('#include <dithering_fragment>',
      'gl_FragColor = vec4(uInkColor, 1.0);\n#include <dithering_fragment>');
  };
  mat.customProgramCacheKey = () => 'inkOutline5619_' + (skinned ? 'skin' : 'static');
  return mat;
}
function makeInkRimMat(skinned) {
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.FrontSide, transparent: true, opacity: 1.0, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, fog: false });
  if (skinned) mat.skinning = true;
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uInkW = INK_OUTLINE._uRimW;
    shader.uniforms.uRimColor = INK_OUTLINE._uRimColor;
    shader.uniforms.uRimStr = INK_OUTLINE._uRimStr;
    shader.uniforms.uRimPow = INK_OUTLINE._uRimPow;
    shader.uniforms.uRimTop = INK_OUTLINE._uRimTop;
    shader.vertexShader = 'uniform float uInkW;\nvarying vec3 vInkN; varying vec3 vInkV;\n' + shader.vertexShader.replace('#include <project_vertex>',
      '#include <beginnormal_vertex>\n#include <morphnormal_vertex>\n#include <skinnormal_vertex>\n#include <defaultnormal_vertex>\n' +
      'vInkN = normalize(transformedNormal);\n' +
      'vec4 mvPosition = vec4( transformed, 1.0 );\nmvPosition = modelViewMatrix * mvPosition;\n' +
      'vInkV = normalize(-mvPosition.xyz);\n' +
      'mvPosition.xyz += vInkN * uInkW;\ngl_Position = projectionMatrix * mvPosition;');
    shader.fragmentShader = 'uniform vec3 uRimColor; uniform float uRimStr; uniform float uRimPow; uniform float uRimTop;\nvarying vec3 vInkN; varying vec3 vInkV;\n' + shader.fragmentShader.replace('#include <dithering_fragment>',
      'float inkF = 1.0 - clamp(dot(normalize(vInkN), normalize(vInkV)), 0.0, 1.0);\n' +
      'float inkR = pow(inkF, uRimPow);\n' +
      'float inkTop = mix(1.0 - uRimTop, 1.0, smoothstep(-0.35, 0.75, vInkN.y));\n' +
      'float inkV = clamp(inkR * inkTop * uRimStr, 0.0, 1.0);\n' +
      'gl_FragColor = vec4(uRimColor * inkV, 1.0);\n#include <dithering_fragment>');
  };
  mat.customProgramCacheKey = () => 'inkRim5619_' + (skinned ? 'skin' : 'static');
  return mat;
}
function makeTargetShellMat(skinned) {
  /* v5.6.19: 타겟 붉은 외곽선 — 기존 BackSide 껍질(망토 뒷장 붉게 덧칠) → 같은 FrontSide-under 셸(renderOrder −2 · depthWrite OFF) */
  const uW = { value: TGT_OUTLINE_W }, uOp = { value: 0.96 }, uCol = { value: new THREE.Color(TGT_OUTLINE_COLOR) };
  const mat = new THREE.MeshBasicMaterial({ color: TGT_OUTLINE_COLOR, side: THREE.FrontSide, transparent: false, opacity: 0.96, depthWrite: false, depthTest: true, blending: THREE.NormalBlending, fog: false });
  if (skinned) mat.skinning = true;
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTgtW = uW; shader.uniforms.uTgtOp = uOp; shader.uniforms.uTgtColor = uCol;
    shader.vertexShader = 'uniform float uTgtW;\nvarying vec3 vTgtN;\n' + shader.vertexShader.replace('#include <project_vertex>',
      '#include <beginnormal_vertex>\n#include <morphnormal_vertex>\n#include <skinnormal_vertex>\n#include <defaultnormal_vertex>\n' +
      'vTgtN = normalize(transformedNormal);\n' +
      'vec4 mvPosition = vec4( transformed, 1.0 );\nmvPosition = modelViewMatrix * mvPosition;\n' +
      'mvPosition.xyz += vTgtN * uTgtW;\ngl_Position = projectionMatrix * mvPosition;');
    shader.fragmentShader = 'uniform vec3 uTgtColor; uniform float uTgtOp;\nvarying vec3 vTgtN;\n' + shader.fragmentShader.replace('#include <dithering_fragment>',
      'gl_FragColor = vec4(uTgtColor * uTgtOp, 1.0);\n#include <dithering_fragment>');
  };
  mat.customProgramCacheKey = () => 'inkTgtShell5619_' + (skinned ? 'skin' : 'static');
  mat.userData.uW = uW; mat.userData.uOp = uOp;
  return mat;
}
function inkAttachUnit(u) {
  if (!u || u.__ink || !(u.rig || u.body)) return false;
  const srcs = (u.rig && u.rig.info && u.rig.info.skinnedMeshes && u.rig.info.skinnedMeshes.length) ? u.rig.info.skinnedMeshes : (u.body ? [u.body] : []);
  if (!srcs.length || !srcs[0] || !srcs[0].parent) return false;
  const sk = !!(u.rig && u.rig.info && u.rig.info.skinned);
  const mat = makeInkMat(sk);
  const meshes = jiuOverlayClones(u, mat, INK_INK_ORDER);
  if (!meshes.length) { try { mat.dispose(); } catch (e) {} return false; }
  u.__ink = { mat, meshes, rimMat: null, rimMeshes: [] };
  INK_OUTLINE.attaches++;
  return true;
}
function inkAttachRim(u) {
  if (!u || !u.__ink || u.__ink.rimMat) return false;
  const sk = !!(u.rig && u.rig.info && u.rig.info.skinned);
  const rm = makeInkRimMat(sk);
  const meshes = jiuOverlayClones(u, rm, INK_RIM_ORDER);
  if (!meshes.length) { try { rm.dispose(); } catch (e) {} return false; }
  u.__ink.rimMat = rm; u.__ink.rimMeshes = meshes;
  return true;
}
function inkDetachRim(u) {
  if (!u || !u.__ink || !u.__ink.rimMat) return;
  try { removeJiuOverlay({ mat: u.__ink.rimMat, meshes: u.__ink.rimMeshes }); } catch (e) {}
  u.__ink.rimMat = null; u.__ink.rimMeshes = [];
}
function inkDetachUnit(u) {
  if (!u || !u.__ink) return;
  const r = u.__ink;
  try { removeJiuOverlay({ mat: r.mat, meshes: r.meshes }); } catch (e) {}
  try { if (r.rimMat) removeJiuOverlay({ mat: r.rimMat, meshes: r.rimMeshes }); } catch (e) {}
  u.__ink = null; INK_OUTLINE.detaches++;
}
function inkClearAll() {
  for (const u of (INK_OUTLINE.tracked || []).slice()) inkDetachUnit(u);
  INK_OUTLINE.tracked = [];
}
function inkUpdateUniforms() {
  const wpp = inkWorldPerPx();
  const w = INK_OUTLINE.px * wpp, rw = INK_OUTLINE.rimPx * wpp;
  if (Math.abs(INK_OUTLINE._uW.value - w) > 1e-6) INK_OUTLINE._uW.value = w;
  if (Math.abs(INK_OUTLINE._uRimW.value - rw) > 1e-6) INK_OUTLINE._uRimW.value = rw;
  return wpp;
}
function syncInkOutlines(t) {
  INK_OUTLINE.syncs++;
  if (!INK_OUTLINE.enabled) { if (INK_OUTLINE.tracked.length) inkClearAll(); return; }
  inkUpdateUniforms();
  const list = inkUnitsAll();
  const set = new Set(list);
  for (let i = INK_OUTLINE.tracked.length - 1; i >= 0; i--) {
    const u = INK_OUTLINE.tracked[i];
    if (!u || !set.has(u)) { inkDetachUnit(u); INK_OUTLINE.tracked.splice(i, 1); }
  }
  for (const u of list) { if (!u.__ink) { if (inkAttachUnit(u)) INK_OUTLINE.tracked.push(u); } }
  for (const u of list) {
    if (!u.__ink) continue;
    if (u === karinaUnit) { if (!u.__ink.rimMat) inkAttachRim(u); }
    else if (u.__ink.rimMat) inkDetachRim(u);
  }
}
'''
rep('function removeJiuOverlay(ov) {\n  if (!ov) return;\n  for (const m of (ov.meshes || [])) { if (m.parent) m.parent.remove(m); }\n  if (ov.mat && ov.mat.dispose) ov.mat.dispose();\n}\n',
    'function removeJiuOverlay(ov) {\n  if (!ov) return;\n  for (const m of (ov.meshes || [])) { if (m.parent) m.parent.remove(m); }\n  if (ov.mat && ov.mat.dispose) ov.mat.dispose();\n}\n' + OUTLINE_MODULE, 'outline-module')

# attachTargetFx — FrontSide-under 타겟 셸로 교체
cut('function attachTargetFx(e) {', 'function updateTargetFx(t) {', r'''function attachTargetFx(e) {
  const _sk = !!(e.rig && e.rig.info && e.rig.info.skinned);
  /* v5.6.19 (#67819): 타겟 붉은 외곽선도 FrontSide-under 셸(renderOrder −2 · depthWrite OFF) → 망토 뒷장 붉은 덧칠 아티팩트 해소 */
  const mat = INK_OUTLINE.legacyTarget ? makeJiuOverlayMaterial('outline', _sk) : makeTargetShellMat(_sk);
  const meshes = jiuOverlayClones(e, mat, INK_OUTLINE.legacyTarget ? 17 : INK_TGT_ORDER);
  const marker = new THREE.Sprite(new THREE.SpriteMaterial({ map: makeGoldMarkerTex(), color: 0xffc233, transparent: true, opacity: 0.96, depthWrite: false, depthTest: false, blending: THREE.NormalBlending, fog: false }));
  marker.scale.set(0.115, 0.115, 1); marker.renderOrder = 30;
  e.root.add(marker);
  const M = MODELS[e.kind] || { nativeH: 1 };
  __tgtFx = { enemy: e, outline: { mat, meshes, mode: INK_OUTLINE.legacyTarget ? 'legacyBackSide' : 'frontSideUnder', uW: mat.userData.uW || null, uOp: mat.userData.uOp || null }, marker, baseH: M.nativeH * uBase(e) };
}
''', 'attachTargetFx')

rep("  __tgtFx.outline.mat.opacity = 0.84 + 0.13 * Math.sin(t * 5.2);",
    "  const _tpo = 0.84 + 0.13 * Math.sin(t * 5.2);\n"
    "  __tgtFx.outline.mat.opacity = _tpo;\n"
    "  if (__tgtFx.outline.uOp) __tgtFx.outline.uOp.value = _tpo;\n"
    "  if (__tgtFx.outline.uW) __tgtFx.outline.uW.value = TGT_OUTLINE_W * (0.94 + 0.08 * Math.sin(t * 5.2));", 'updateTargetFx-pulse')

rep("    outlineOp: __tgtFx ? +__tgtFx.outline.mat.opacity.toFixed(2) : 0,\n",
    "    outlineOp: __tgtFx ? +__tgtFx.outline.mat.opacity.toFixed(2) : 0,\n"
    "    outlineMode: __tgtFx ? (__tgtFx.outline.mode || 'legacyBackSide') : null,\n"
    "    outlineSide: __tgtFx ? (__tgtFx.outline.mat.side === THREE.FrontSide ? 'FrontSide' : (__tgtFx.outline.mat.side === THREE.BackSide ? 'BackSide' : 'DoubleSide')) : null,\n"
    "    outlineDepthWrite: __tgtFx ? !!__tgtFx.outline.mat.depthWrite : null,\n"
    "    outlineRenderOrder: __tgtFx && __tgtFx.outline.meshes[0] ? __tgtFx.outline.meshes[0].renderOrder : null,\n"
    "    outlineTransparent: __tgtFx ? !!__tgtFx.outline.mat.transparent : null,\n", 'targetInfo')

rep("  updateOcclusion(dt);\n  /* v5.2: 타겟 붉은 아웃라인 + 황금 마커 · 가림 X-ray 실루엣 (occlK/shadeK 계산 뒤 같은 프레임에 갱신) */\n  updateTargetFx(t);",
    "  updateOcclusion(dt);\n  /* v5.6.19: B+C 외곽선(진색 1.15px + 리더 금빛 림) 유닛 동기화 — 스폰/사망/맵 전환 자동 반영 */\n  try { if (state.view === 'battle') syncInkOutlines(t); } catch (eInk) { v56Err('ink', eInk); }\n  /* v5.2: 타겟 붉은 아웃라인 + 황금 마커 · 가림 X-ray 실루엣 (occlK/shadeK 계산 뒤 같은 프레임에 갱신) */\n  updateTargetFx(t);", 'ink-hook')

# ═══════════════════════════ ② 카리나 너프 + 사물 통과 ═══════════════════════════
rep("const KARINA_SUMMON = { count: 2, cooldown: 15, model: 'skeleton', baseScale: 0.9, atkRatio: 0.55, hpRatio: 0.45, delay: 1.25, range: 0.62, moveSpd: 1.31 };",
    "/* v5.6.19 (#66767 · #66770 · #66781 · #66792 확정): 카리나 히든 밸런스 너프 — 영혼 소환수 2기 유지 · 각 atkRatio 0.55→0.35 · hpRatio 0.45→0.35 (총 70%) · 사물/장애물 통과(ghostPass) */\n"
    "const KARINA_SUMMON = { count: 2, cooldown: 15, model: 'skeleton', baseScale: 0.9, atkRatio: 0.35, hpRatio: 0.35, delay: 1.25, range: 0.62, moveSpd: 1.31, ghostPass: true };\n"
    "/* v5.6.19 (#66781 확정): 영혼 수확 광역 — 반경 2.4→1.9 · 계수 0.80→0.60 */\n"
    "const KARINA_HARVEST = { radius: 1.9, coef: 0.60 };", 'karina-const')

rep("    id: ++uidSeq, isEnemy: false, isSummon: true, isLeader: false, comp: null, kind: KARINA_SUMMON.model, base, slot: slot || 0,",
    "    id: ++uidSeq, isEnemy: false, isSummon: true, isLeader: false, comp: null, kind: KARINA_SUMMON.model, base, slot: slot || 0, ghostPass: !!KARINA_SUMMON.ghostPass,", 'summon-ghost-prop')

rep("          const mdir = navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);   // v5.1: 소환수 A* 추격",
    "          const mdir = u.ghostPass ? ghostMoveTo(u, tgt.x, tgt.z, step) : navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);   // v5.6.19 (#66792): 영혼 소환수 장애물 통과(ghost phasing) 추격 · 월드 경계만 유지", 'summon-chase')
rep("        const mdir = navMoveTo(u, fp.x, fp.z, sp * dt, dt, UNIT_COL_R);   // v5.1: 소환수 A* 추종",
    "        const mdir = u.ghostPass ? ghostMoveTo(u, fp.x, fp.z, sp * dt) : navMoveTo(u, fp.x, fp.z, sp * dt, dt, UNIT_COL_R);   // v5.6.19 (#66792): 영혼 소환수 사물 통과 추종", 'summon-follow')

rep("/* v5.1 범용 이동 — 열린 땅은 직선(LOS), 막히면 A* 경로 추종(0.6s 캐시), 스턱/물 진입 시 자동 탈출. 실제 이동 방향 {x,z} 반환 */",
    "/* v5.6.19 (#66792): 영혼 소환수 ghost phasing — 내부 장애물(walk=0: 벽·바위·나무·난간)·소품 충돌 무시, 맵 바깥 월드 경계만 유지 */\n"
    "function ghostMoveTo(u, gx, gz, step) {\n"
    "  if (!u || !(step > 0)) return null;\n"
    "  const dx = gx - u.x, dz = gz - u.z, d = Math.hypot(dx, dz);\n"
    "  if (d < 1e-5) return null;\n"
    "  const s = Math.min(step, d), ux = dx / d, uz = dz / d, isl = state.island;\n"
    "  u.x = clamp(u.x + ux * s, isl.xMin, isl.xMax);\n"
    "  u.z = clamp(u.z + uz * s, WORLD_Z_MIN, WORLD_Z_MAX);\n"
    "  return { x: ux, z: uz };\n"
    "}\n"
    "/* v5.1 범용 이동 — 열린 땅은 직선(LOS), 막히면 A* 경로 추종(0.6s 캐시), 스턱/물 진입 시 자동 탈출. 실제 이동 방향 {x,z} 반환 */", 'ghostMoveTo')

rep("  const list = partyUnits.concat(state.summonUnits || []).filter(u => u && u.alive);\n  if (list.length < 2) return;",
    "  const list = partyUnits.concat(state.summonUnits || []).filter(u => u && u.alive && !u.ghostPass);   // v5.6.19: 사물 통과 소환수는 분리 밀치기 제외\n  if (list.length < 2) return;", 'soft-sep')

rep("  if ((state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway' && state.map !== 'silver_citadel') || !ISLAND_MASK_ROWS || !u || u.alive === false || u.dying) return false;\n  if (!islandMaskBlocked(u.x, u.z, r)) return false;",
    "  if ((state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway' && state.map !== 'silver_citadel') || !ISLAND_MASK_ROWS || !u || u.alive === false || u.dying) return false;\n  if (u.ghostPass) return false;   // v5.6.19 (#66792): 영혼 소환수는 장애물(walk=0) 안에 있어도 탈출 강제 안 함 (사물 통과)\n  if (!islandMaskBlocked(u.x, u.z, r)) return false;", 'enforce-walkable')

rep("    if (c.key === 'karina') {\n      // 영혼 수확: 대상 주변 2.4 반경 추가 피해\n      for (const o of enemies) {\n        if (o === e || o.dying || o.hp <= 0) continue;\n        if (Math.hypot(o.x - e.x, o.z - e.z) <= 2.4) {\n          const extra = Math.max(1, Math.round(c.skillPow * 0.8 * rand(0.9, 1.1)));",
    "    if (c.key === 'karina') {\n      // v5.6.19 (#66781): 영혼 수확 광역 — 반경 2.4→1.9 · 계수 0.80→0.60\n      for (const o of enemies) {\n        if (o === e || o.dying || o.hp <= 0) continue;\n        if (Math.hypot(o.x - e.x, o.z - e.z) <= KARINA_HARVEST.radius) {\n          const extra = Math.max(1, Math.round(c.skillPow * KARINA_HARVEST.coef * rand(0.9, 1.1)));", 'harvest')

rep("  A.summonInfo = () => ({ count: state.summonUnits.length, alive: summonAliveCount(), respawnT: +Math.max(0, state.summonsRespawnT).toFixed(2), cooldown: KARINA_SUMMON.cooldown, model: KARINA_SUMMON.model, modelLoaded: !!state.loaded[KARINA_SUMMON.model],",
    "  A.summonInfo = () => ({ count: state.summonUnits.length, alive: summonAliveCount(), respawnT: +Math.max(0, state.summonsRespawnT).toFixed(2), cooldown: KARINA_SUMMON.cooldown, model: KARINA_SUMMON.model, modelLoaded: !!state.loaded[KARINA_SUMMON.model],\n    atkRatio: KARINA_SUMMON.atkRatio, hpRatio: KARINA_SUMMON.hpRatio, ghostPass: !!KARINA_SUMMON.ghostPass, harvest: { radius: KARINA_HARVEST.radius, coef: KARINA_HARVEST.coef },", 'summonInfo')

# ═══════════════════════════ ③ 아바타 합성 2D 누끼 ═══════════════════════════
META_ROWS = """  'seiren': { cx: 0.4983, bot: 0.0573, ch: 0.8090, cw: 0.8484 },
  'karina': { cx: 0.4693, bot: 0.0503, ch: 0.8785, cw: 0.7581 },
  'sword_saint_v4': { cx: 0.5139, bot: 0.0460, ch: 0.8802, cw: 0.8079 },
  'bella': { cx: 0.5260, bot: 0.0208, ch: 0.9167, cw: 0.6701 },
  'elin': { cx: 0.5029, bot: 0.0286, ch: 0.9375, cw: 0.8438 },
  'kaien': { cx: 0.5116, bot: 0.0234, ch: 0.9253, cw: 0.8912 },
  'rowen': { cx: 0.5492, bot: 0.0460, ch: 0.8785, cw: 0.7234 },
  'serena': { cx: 0.4618, bot: 0.0477, ch: 0.8872, cw: 0.7894 },
  'bea': { cx: 0.5017, bot: 0.0460, ch: 0.8568, cw: 0.6470 },
  'garent': { cx: 0.5122, bot: 0.0226, ch: 0.9158, cw: 0.7164 },
  'jade': { cx: 0.5312, bot: 0.0226, ch: 0.8967, cw: 0.8032 },
  'kartoon': { cx: 0.4844, bot: 0.0295, ch: 0.9314, cw: 0.8993 },
  'morgana': { cx: 0.4792, bot: 0.0234, ch: 0.9245, cw: 0.6366 },
  'yurian': { cx: 0.5584, bot: 0.0269, ch: 0.8889, cw: 0.6840 },
  'yurina': { cx: 0.5046, bot: 0.0286, ch: 0.9106, cw: 0.8032 },
  'rare01_m_lord': { cx: 0.5949, bot: 0.0252, ch: 0.9141, cw: 0.6852 },
  'rare02_f_lord': { cx: 0.5405, bot: 0.0252, ch: 0.9115, cw: 0.7824 },
  'assassin_rare_f': { cx: 0.4965, bot: 0.0217, ch: 0.9123, cw: 0.8727 },
  'lancer_rare_m': { cx: 0.5608, bot: 0.0182, ch: 0.9575, cw: 0.7743 },
  'assassin_uncommon_m': { cx: 0.4809, bot: 0.0252, ch: 0.9132, cw: 0.6678 },
  'lancer_uncommon_f': { cx: 0.4925, bot: 0.0582, ch: 0.8481, cw: 0.9062 },
  'magic03_m': { cx: 0.4230, bot: 0.0217, ch: 0.9184, cw: 0.6493 },
  'magic04_f': { cx: 0.4358, bot: 0.0538, ch: 0.8715, cw: 0.6794 },
  'magic05_m_mage': { cx: 0.4624, bot: 0.0460, ch: 0.8854, cw: 0.7164 },
  'magic06_f_mage': { cx: 0.5336, bot: 0.0391, ch: 0.8906, cw: 0.4977 },
  'normal01_m': { cx: 0.4653, bot: 0.0252, ch: 0.9141, cw: 0.5787 },
  'normal02_f': { cx: 0.4346, bot: 0.0399, ch: 0.8880, cw: 0.7072 },
  'assassin_common_f': { cx: 0.4728, bot: 0.0304, ch: 0.8915, cw: 0.5775 },
  'lancer_common_m': { cx: 0.4826, bot: 0.0243, ch: 0.9184, cw: 0.7731 },"""

FUSION_HELPERS = r'''/* ═══════════ v5.6.19 (#67717 · #67719 · 2667) — 아바타 합성 연출 캐릭터 2D 전신 투명 누끼 29종 교체 (0 크레딧) ═══════════
   · 기존 3D A포즈(v5.6.3 fusionActorVisual) → assets/fullbody_2d/fb_<key>_cutout.webp 29종 (864×1152 RGBA) 전면 교체
   · 연출: 어둠(z=−2.65)에서 제단 단상으로 등장(기존 3D 배우와 같은 z·타이밍) + 발바닥 고정 호흡(scaleY 1.1~1.7% · scaleX −0.45×) + 미세 바람 흔들림 + 접지 타원 그림자
   · 가로 정렬 = bbox 중심(cx) · 발끝 접지 = bbox 하단(bot) 기준 → 29종 모두 단상 위 같은 발 위치
   · 2D 전용 로드(GL B 0) · 이미지 로드 실패/누끼 없는 키는 기존 3D 배우로 자동 폴백 */
const FUSION_2D_KEYS = ['seiren', 'karina', 'sword_saint_v4', 'bella', 'elin', 'kaien', 'rowen', 'serena', 'bea', 'garent', 'jade', 'kartoon', 'morgana', 'yurian', 'yurina', 'rare01_m_lord', 'rare02_f_lord', 'assassin_rare_f', 'lancer_rare_m', 'assassin_uncommon_m', 'lancer_uncommon_f', 'magic03_m', 'magic04_f', 'magic05_m_mage', 'magic06_f_mage', 'normal01_m', 'normal02_f', 'assassin_common_f', 'lancer_common_m'];
const FUSION_2D_META = {
''' + META_ROWS + r'''
};
const FUSION_2D_CONTENT_H = 1.45;   // 월드 기준 보이는 인물 키 (기존 3D 배우 ~1.35 world 와 동일 체급)
function fusionCutoutUrl(key) {
  if (!FUSION_2D_META[key]) return null;
  const C2 = (typeof window !== 'undefined') ? window.CATHEDRAL_2D_V5614 : null;
  if (C2 && C2.cutoutUrl) { const u = C2.cutoutUrl(key); if (u) return u; }
  return 'assets/fullbody_2d/fb_' + key + '_cutout.webp?v=5619';
}
let _fusionShadowTex = null;
function fusionShadowTex() {
  if (_fusionShadowTex) return _fusionShadowTex;
  const c = document.createElement('canvas'); c.width = 128; c.height = 64;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 128, 64);
  g.save(); g.translate(64, 32); g.scale(1, 0.5);
  const gr = g.createRadialGradient(0, 0, 4, 0, 0, 62);
  gr.addColorStop(0, 'rgba(0,0,0,0.95)'); gr.addColorStop(0.55, 'rgba(0,0,0,0.52)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.beginPath(); g.arc(0, 0, 62, 0, Math.PI * 2); g.fill(); g.restore();
  const tex = new THREE.CanvasTexture(c); tex.needsUpdate = true; _fusionShadowTex = tex; return tex;
}
function fusionCutoutActor(comp, colorHex, fallback3d) {
  const key = comp && comp.key, meta = FUSION_2D_META[key], url = fusionCutoutUrl(key);
  if (!meta || !url) return null;
  const S = fusionCine;
  const H = FUSION_2D_CONTENT_H / meta.ch, W = H * 0.75;   // 864×1152 = 3:4 원본 캔버스 비율 유지
  const root = new THREE.Group();
  const geo = new THREE.PlaneGeometry(W, H);
  const mat = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, depthTest: true, toneMapped: false, fog: true, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(-(meta.cx - 0.5) * W, (0.5 - meta.bot) * H, 0);   // bbox 중심 가로 정렬 · 발끝 y=0 접지
  mesh.renderOrder = 4; mesh.frustumCulled = false; mesh.visible = false;
  root.add(mesh);
  const shadowGeo = new THREE.PlaneGeometry(1, 1);
  const shadowMat = new THREE.MeshBasicMaterial({ map: fusionShadowTex(), transparent: true, opacity: 0, depthWrite: false, depthTest: true, toneMapped: false, fog: false });
  const shadow = new THREE.Mesh(shadowGeo, shadowMat);
  shadow.renderOrder = 3; shadow.frustumCulled = false; shadow.visible = false;
  S.group.add(root); S.group.add(shadow);
  /* 키 해시 결정적 호흡/바람 파라미터 (대성당 2D 무대와 같은 범위) */
  let hsh = 0; for (let i = 0; i < key.length; i++) hsh = (hsh * 31 + key.charCodeAt(i)) >>> 0;
  const rr = (n) => { hsh = (Math.imul(hsh ^ (hsh >>> 15), 0x2c1b3c6d) + Math.imul(n + 1, 0x297a2d39)) >>> 0; return (hsh % 10000) / 10000; };
  const a = { is2d: true, key, comp, root, mesh, mat, geo, shadow, shadowMat, shadowGeo, tex: null, url, loaded: false, base: FUSION_2D_CONTENT_H,
    planeH: H, planeW: W, contentW: meta.cw * W, shadowW: Math.max(0.62, meta.cw * W * 0.94), shadowD: FUSION_2D_CONTENT_H * 0.115,
    amp: 0.011 + 0.006 * rr(1), breatheDur: 3.05 + 1.35 * rr(2), swayRad: (0.42 + 0.55 * rr(3)) * Math.PI / 180, swayDur: 5.2 + 3.4 * rr(4) };
  shadow.scale.set(a.shadowW, a.shadowD, 1);
  let done = false;
  new THREE.TextureLoader().load(url, (t) => {
    if (done) { try { t.dispose(); } catch (e) {} return; }
    done = true;
    if (S.actor !== a) { try { t.dispose(); } catch (e) {} return; }
    try { t.encoding = THREE.sRGBEncoding; t.anisotropy = 4; t.needsUpdate = true; } catch (e) {}
    a.tex = t; a.loaded = true; mat.map = t; mat.needsUpdate = true; mesh.visible = true;
  }, undefined, () => {
    if (done) return; done = true;
    if (S.actor !== a) return;
    try { disposeFusionActor(); } catch (e) {}
    try { if (fallback3d) fallback3d(); } catch (e) {}
  });
  return a;
}
'''
rep("  phaseT: null, book: { bgImg: null, maskImg: null, tintGrade: null, tintResult: null, pages: [], streaks: [], w: 0, h: 0, scale: 1, ox: 0, oy: 0, windK: 0, runeAlpha: 0, flash: 0, pagesAlive: 0, phase: '' } };",
    "  phaseT: null, _holdT: null, book: { bgImg: null, maskImg: null, tintGrade: null, tintResult: null, pages: [], streaks: [], w: 0, h: 0, scale: 1, ox: 0, oy: 0, windK: 0, runeAlpha: 0, flash: 0, pagesAlive: 0, phase: '' } };", 'fusion-hold-field')

# disposeFusionActor
cut('function disposeFusionActor() {', 'function fusionActorVisual(comp, colorHex) {',
    r'''function disposeFusionActor() {
  const S = fusionCine;
  if (S.actor) { try { S.group.remove(S.actor.root); } catch (e) {} }
  if (S.actor && S.actor.shadow) { try { S.group.remove(S.actor.shadow); } catch (e) {} }
  if (S.actor && S.actor.is2d) {
    try { S.actor.geo.dispose(); S.actor.mat.dispose(); if (S.actor.tex) S.actor.tex.dispose(); S.actor.shadowGeo.dispose(); S.actor.shadowMat.dispose(); } catch (e) {}
  }
  if (S.aura) { try { S.actor && S.actor.root.remove(S.aura); S.aura.traverse(o => { if (o.material) o.material.dispose(); if (o.geometry) o.geometry.dispose(); }); } catch (e) {} }
  S.actor = null; S.aura = null;
}
''' + FUSION_HELPERS, 'dispose+helpers')
assert html.count('const FUSION_2D_KEYS') == 1 and html.count('function fusionCutoutActor(') == 1, 'helpers dup'

# startFusionStage 아바타 배우 생성부
cut("      const comp = S.heroComp;\n      if (comp && MODELS[comp.key]) {\n        const key = comp.key;\n        const build = () => {", "    } catch (e) { v56Err('fusionStageAv', e); }",
    r'''      const comp = S.heroComp;
      if (comp && MODELS[comp.key]) {
        const key = comp.key;
        const attachAura = (a) => {
          try {
            const aura = makeGradeAura(hex); aura.scale.setScalar(a.base * 1.28); aura.position.y = 0.012; aura.visible = false;
            aura.traverse(o => { if (o.material) { o.material.depthTest = false; o.material.fog = false; } });
            a.root.add(aura); fusionCine.aura = aura;
          } catch (e) {}
        };
        const build3d = () => {
          if (!fusionCine.active || fusionCine.phase !== 'stage') return;
          const a = fusionActorVisual(comp, hex); if (!a) return;
          fusionCine.actor = a; attachAura(a);
        };
        const fallback3d = () => {
          if (!fusionCine.active || fusionCine.phase !== 'stage') return;
          if ((RIGGED_KEYS.indexOf(key) >= 0 && RIG_TEMPLATES[key]) || templates[key] || state.loaded[key]) build3d();
          else loadOne(key).then(() => build3d()).catch(() => {});
        };
        /* v5.6.19 (#67717 · #67719 · 2667): 아바타 합성 연출 캐릭터 → 2D 전신 투명 누끼 29종 전면 교체 (실패 시 3D 자동 폴백) */
        const a2 = fusionCutoutActor(comp, hex, fallback3d);
        if (a2) { fusionCine.actor = a2; attachAura(a2); }
        else fallback3d();
      }
''', 'startFusionStage-actor')

# updateFusionStage 전체
cut('function updateFusionStage(rawDt, t) {', 'function endFusionCine() {', r'''function updateFusionStage(rawDt, t) {
  const S = fusionCine;
  const held = S._holdT != null;
  if (!held) S.tPhase += rawDt;
  const st = held ? S._holdT : S.tPhase;
  const down = st > S.stageDur - 0.6 ? Math.max(0, (S.stageDur - st) / 0.6) : 1;
  if (S.kind === 'av') {
    /* 재료가 등급 컬러로 녹아들어 룬을 채운다 (0 ~ 1.35s) */
    const u = S.runeMat.uniforms;
    const fill = Math.min(1, Math.max(0.02, (st - 0.18) / 1.15));
    u.uFill.value = fill;
    u.uOpacity.value = Math.min(1, st / 0.25) * down;
    u.uPulse.value = 0.35 + 0.35 * Math.sin(t * 5.2) + (st > 1.3 ? Math.min(1, (st - 1.3) / 0.3) * 0.35 : 0);
    u.uRing.value = st > 1.15 ? Math.max(0, 1 - Math.abs(st - 1.5) * 1.4) : 0;
    for (const o of S.orbs) {
      const p = clamp((st - o.delay - 0.05) / 0.95, 0, 1), e = p * p * (3 - 2 * p);
      o.mesh.position.set(lerp(o.sx, 0.03, e), lerp(o.sy, 0.30, e), lerp(o.sz, 0.05, e));
      o.mat.opacity = (p <= 0 ? 0 : Math.sin(Math.min(1, p * 1.04) * Math.PI) * 0.9) * down;
      o.mesh.scale.setScalar(1.0 - 0.45 * e);
    }
    /* 영웅: 어둠 속 z=-2.65 → 제단 위 daisPos 로 직접 걸어 나온다 (st 1.15 ~ 3.50) */
    const a = S.actor;
    if (a) {
      const walkDur = 2.35, wp = clamp((st - 1.15) / walkDur, 0, 1);
      const ease = wp < 0.5 ? 2 * wp * wp : 1 - Math.pow(-2 * wp + 2, 2) / 2;
      const dp = S.daisPos || (S.daisPos = fusionDaisWorldPoint(0.02));
      const zNow = lerp(-2.65, dp.z, ease);
      const moving = wp > 0 && wp < 1;
      if (a.is2d) {
        /* v5.6.19: 2D 전신 투명 누끼 — 어둠에서 단상으로 등장(페이드 인) + 발바닥 고정 호흡/바람 흔들림 + 접지 타원 그림자 */
        const fo = clamp((st - 1.02) / 0.62, 0, 1) * down;
        const wt = t * 1000;
        const bwave = 0.5 * (1 - Math.cos(((wt % (a.breatheDur * 1000)) / (a.breatheDur * 1000)) * Math.PI * 2));   // 0..1
        const sway = Math.sin(((wt % (a.swayDur * 1000)) / (a.swayDur * 1000)) * Math.PI * 2) * a.swayRad;
        const wph = st * 8.6;
        const bob = moving ? Math.abs(Math.sin(wph)) * 0.016 : 0;
        const wsw = moving ? Math.sin(wph) * 0.010 : 0;
        a.root.position.set(dp.x, bob, zNow);
        a.root.scale.set(1 - a.amp * 0.45 * bwave, 1 + a.amp * bwave, 1);
        a.root.rotation.z = sway + wsw;
        a.mat.opacity = fo;
        a.mesh.visible = !!a.loaded;
        if (a.shadow) {
          const shz = clamp((st - 1.30) / 1.5, 0, 1);
          a.shadow.visible = !!a.loaded && fo > 0.02;
          a.shadow.position.set(dp.x, 0.02, zNow - 0.02);
          a.shadow.scale.set(a.shadowW * (1 - 0.06 * bwave), a.shadowD * (1 - 0.06 * bwave), 1);
          a.shadowMat.opacity = 0.70 * fo * shz * (0.86 + 0.14 * bwave);
        }
        if (S.aura) { S.aura.visible = st > 2.75 && down > 0.02; if (S.aura.visible) { try { updateGradeAura(S.aura, t, 0, 0); S.aura.scale.setScalar(a.base * 1.28); } catch (e) {} } }
        S.actorPos = { z: +zNow.toFixed(3), x: +dp.x.toFixed(3), moving, wp: +wp.toFixed(3), kind: '2d', loaded: !!a.loaded, opacity: +fo.toFixed(3), scaleY: +a.root.scale.y.toFixed(4), breathe: +bwave.toFixed(3), rotZ: +a.root.rotation.z.toFixed(4), shadow: !!(a.shadow && a.shadow.visible), shadowOpacity: +(+(a.shadowMat ? a.shadowMat.opacity : 0)).toFixed(3) };
      } else {
        a.root.position.set(dp.x, 0, zNow);
        const ph = st * 8.6;
        a.root.rotation.y = 0;
        if (a.rig && a.rig.info) { try { poseKarina(a.rig.info, t, moving, ph, moving ? 1 : 0, 0, 0, motionClassOf(a.key), 1, 0, 0, 0); } catch (e) {} }
        if (S.aura) { S.aura.visible = st > 2.75 && down > 0.02; if (S.aura.visible) { try { updateGradeAura(S.aura, t, 0, 0); S.aura.scale.setScalar(a.base * 1.28); } catch (e) {} } }
        S.actorPos = { z: +a.root.position.z.toFixed(3), x: +a.root.position.x.toFixed(3), moving, wp: +wp.toFixed(3), kind: '3d' };
      }
    }
    S.runeFill = +fill.toFixed(3);
    if (!held && st >= S.stageDur) endFusionCine();
    return;
  }
  drawBookStage(rawDt);
  if (!held && st >= S.stageDur) endFusionCine();
}
''', 'updateFusionStage')

rep("    actorKey: S.actor ? S.actor.key : null, actorPos: S.actorPos || null, actorBones: S.actor && S.actor.rig && S.actor.rig.info ? Object.keys(S.actor.rig.info.bones).length : 0,",
    "    actorKey: S.actor ? S.actor.key : null, actorPos: S.actorPos || null, actorKind: S.actor ? (S.actor.is2d ? '2d' : '3d') : null,\n"
    "    actor2d: S.actor && S.actor.is2d ? { key: S.actor.key, url: S.actor.url, loaded: !!S.actor.loaded, planeW: +S.actor.planeW.toFixed(3), planeH: +S.actor.planeH.toFixed(3), meshX: +S.actor.mesh.position.x.toFixed(3), meshY: +S.actor.mesh.position.y.toFixed(3), texW: S.actor.tex ? S.actor.tex.image.width : 0, texH: S.actor.tex ? S.actor.tex.image.height : 0, opacity: +(+S.actor.mat.opacity).toFixed(3), shadow: !!(S.actor.shadow && S.actor.shadow.visible), shadowOpacity: +(+S.actor.shadowMat.opacity).toFixed(3), shadowW: +S.actor.shadowW.toFixed(3), shadowD: +S.actor.shadowD.toFixed(3), amp: +S.actor.amp.toFixed(4), breatheDur: +S.actor.breatheDur.toFixed(2), swayDeg: +(S.actor.swayRad * 180 / Math.PI).toFixed(2), renderOrder: S.actor.mesh.renderOrder, shadowOrder: S.actor.shadow ? S.actor.shadow.renderOrder : null, fog: !!S.actor.mat.fog, toneMapped: !!S.actor.mat.toneMapped } : null,\n"
    "    actorBones: S.actor && S.actor.rig && S.actor.rig.info ? Object.keys(S.actor.rig.info.bones).length : 0,", 'fusionInfo-2d')

# ═══════════════════════════ v5.6.19 검증 API ═══════════════════════════
API_5619 = r'''  /* ═════════════ v5.6.19 검증 API — B+C 외곽선(진색 1.15px + 리더 금빛 림) · 타겟 FrontSide-under · 카리나 너프/사통과 · 아바타 2D 누끼 합성 ═════════════ */
  A.v5619 = () => {
    const inkList = (INK_OUTLINE.tracked || []).filter(u => u && u.__ink);
    const tgt = __tgtFx;
    const kc = compById('karina');
    const fi = fusionInfo();
    return {
      version: 'v5.6.19', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
      kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null, vw: innerWidth, vh: innerHeight,
      leaderState: karinaUnit ? { alive: !!karinaUnit.alive, sealed: !!karinaUnit.sealed, hp: Math.round(karinaUnit.hp), x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), safe: !!safeZoneAtWorld(karinaUnit.x, karinaUnit.z), target: karinaUnit.target ? (karinaUnit.target.variant || karinaUnit.target.kind) : null } : null,
      auto: { saveAuto: !!save.auto, autoReturnActive: !!state.autoReturnActive, manualT: +(state.manualT || 0).toFixed(2), manualDest: state.manualDest || null, map: state.map, view: state.view, playing: !!state.playing },
      ink: { enabled: INK_OUTLINE.enabled, px: INK_OUTLINE.px, color: '#' + INK_OUTLINE._uColor.value.getHexString(), rimColor: '#' + INK_OUTLINE._uRimColor.value.getHexString(),
        rimPx: INK_OUTLINE.rimPx, rimStr: +INK_OUTLINE._uRimStr.value.toFixed(2), rimPow: +INK_OUTLINE._uRimPow.value.toFixed(2), rimTop: +INK_OUTLINE._uRimTop.value.toFixed(2),
        worldPerPx: +inkWorldPerPx().toFixed(5), uW: +INK_OUTLINE._uW.value.toFixed(5), uRimW: +INK_OUTLINE._uRimW.value.toFixed(5), inkOrder: INK_INK_ORDER, tgtOrder: INK_TGT_ORDER, rimOrder: INK_RIM_ORDER,
        attaches: INK_OUTLINE.attaches, detaches: INK_OUTLINE.detaches, syncs: INK_OUTLINE.syncs, legacyTarget: INK_OUTLINE.legacyTarget,
        units: inkList.map(u => ({ kind: u.variant || u.kind, name: u.isSummon ? '영혼 소환수' : (u.comp ? u.comp.name : (u.enemyDef ? u.enemyDef.name : u.kind)), enemy: !!u.isEnemy, summon: !!u.isSummon, leader: u === karinaUnit,
          meshes: u.__ink.meshes.length, rimMeshes: u.__ink.rimMeshes.length, renderOrder: u.__ink.meshes[0] ? u.__ink.meshes[0].renderOrder : null, rimOrder: u.__ink.rimMeshes[0] ? u.__ink.rimMeshes[0].renderOrder : null,
          depthWrite: u.__ink.mat.depthWrite, rimDepthWrite: u.__ink.rimMat ? u.__ink.rimMat.depthWrite : null,
          side: u.__ink.mat.side === THREE.FrontSide ? 'FrontSide' : (u.__ink.mat.side === THREE.BackSide ? 'BackSide' : 'DoubleSide'), transparent: !!u.__ink.mat.transparent,
          rimSide: u.__ink.rimMat ? (u.__ink.rimMat.side === THREE.FrontSide ? 'FrontSide' : 'BackSide') : null, rimBlend: u.__ink.rimMat ? (u.__ink.rimMat.blending === THREE.AdditiveBlending ? 'Additive' : String(u.__ink.rimMat.blending)) : null,
          visible: !!(u.root && u.root.visible) })) },
      target: tgt ? { enemy: tgt.enemy.variant || tgt.enemy.kind, mode: tgt.outline.mode || 'legacyBackSide', meshes: tgt.outline.meshes.length,
        side: tgt.outline.mat.side === THREE.FrontSide ? 'FrontSide' : (tgt.outline.mat.side === THREE.BackSide ? 'BackSide' : 'DoubleSide'), depthWrite: !!tgt.outline.mat.depthWrite,
        transparent: !!tgt.outline.mat.transparent, renderOrder: tgt.outline.meshes[0] ? tgt.outline.meshes[0].renderOrder : null,
        uW: tgt.outline.uW ? +tgt.outline.uW.value.toFixed(4) : null, uOp: tgt.outline.uOp ? +tgt.outline.uOp.value.toFixed(3) : null, op: +tgt.outline.mat.opacity.toFixed(3), marker: !!tgt.marker && !!tgt.marker.parent } : null,
      karina: { summon: { count: KARINA_SUMMON.count, atkRatio: KARINA_SUMMON.atkRatio, hpRatio: KARINA_SUMMON.hpRatio, ghostPass: !!KARINA_SUMMON.ghostPass, cooldown: KARINA_SUMMON.cooldown, range: KARINA_SUMMON.range, moveSpd: KARINA_SUMMON.moveSpd },
        harvest: { radius: KARINA_HARVEST.radius, coef: KARINA_HARVEST.coef },
        leaderIsKarina: !!(karinaUnit && karinaUnit.comp && karinaUnit.comp.key === 'karina'), leaderKey: karinaUnit && karinaUnit.comp ? karinaUnit.comp.key : null, leaderName: karinaUnit && karinaUnit.comp ? karinaUnit.comp.name : null,
        leaderAtk: kc ? kc.atk : null, leaderHp: kc ? kc.hpMax : null, leaderSkillPow: kc ? +kc.skillPow.toFixed(2) : null,
        units: (state.summonUnits || []).map(u => ({ id: u.id, alive: !!u.alive, atk: u.atk, hp: Math.round(u.hp), hpMax: u.hpMax, ghostPass: !!u.ghostPass, x: +u.x.toFixed(2), z: +u.z.toFixed(2), maskVal: state.map === 'island' ? islandMaskValueAt(u.x, u.z) : null, blockedAt: state.map === 'island' ? !!islandMaskBlocked(u.x, u.z, UNIT_COL_R) : null })) },
      enemies: enemies.map(e => ({ id: e.id, kind: e.variant || e.kind, dying: !!e.dying, alive: e.alive !== false, hp: Math.round(e.hp), x: +e.x.toFixed(2), z: +e.z.toFixed(2), dist: karinaUnit ? +Math.hypot(e.x - karinaUnit.x, e.z - karinaUnit.z).toFixed(2) : null, isLeaderTarget: !!(karinaUnit && karinaUnit.target === e) })),
      duel: { active: !!duelState.active, phase: duelState.phase, aId: duelState.aId, bId: duelState.bId, aux: (duelState.aux || []).map(a => ({ kind: a.kind, owner: a.ownerUnit && a.ownerUnit.comp ? a.ownerUnit.comp.id : null, ownerName: a.ownerUnit && a.ownerUnit.comp ? a.ownerUnit.comp.name : null, ownerKey: a.ownerUnit && a.ownerUnit.comp ? a.ownerUnit.comp.key : null, alive: !!(a.unit && a.unit.alive), atk: a.unit ? a.unit.atk : null, hpMax: a.unit ? a.unit.hpMax : null, hp: a.unit ? Math.round(a.unit.hp) : null, ghostPass: !!(a.unit && a.unit.ghostPass), ownerAtk: a.ownerUnit && a.ownerUnit.comp ? a.ownerUnit.comp.atk : null, ownerHpMax: a.ownerUnit && a.ownerUnit.comp ? a.ownerUnit.comp.hpMax : null })), summary: (duelState.auxSummary || []).map(x => ({ owner: x.owner, key: x.key, kind: x.kind, count: x.count })) },
      fusion: { active: fi.active, phase: fi.phase, actorKind: fi.actorKind, actor2d: fi.actor2d, actorPos: fi.actorPos, heroKey: fi.actorKey, heroName: fi.heroName },
      cutouts: { count: FUSION_2D_KEYS.length, keys: FUSION_2D_KEYS.slice(), table: FUSION_2D_KEYS.map(k => { const m = FUSION_2D_META[k]; return { key: k, file: 'fb_' + k + '_cutout.webp', url: fusionCutoutUrl(k), cx: m.cx, bot: m.bot, ch: m.ch, cw: m.cw }; }) },
      errors: (window.__errors || []).length, loopErrN: state.loopErrN || 0,
    };
  };
  A.v5619InkSet = (opts) => { opts = opts || {}; if (opts.enabled != null) INK_OUTLINE.enabled = !!opts.enabled; if (opts.px != null) INK_OUTLINE.px = Math.max(0.05, Number(opts.px)); if (opts.rimStr != null) INK_OUTLINE._uRimStr.value = Number(opts.rimStr); try { inkUpdateUniforms(); syncInkOutlines(0); } catch (e) {} return { enabled: INK_OUTLINE.enabled, px: INK_OUTLINE.px }; };
  A.v5619ClearTargets = () => { let n = 0; for (const u of partyUnits.concat(state.summonUnits || [])) if (u && u.target) { u.target = null; n++; } if (karinaUnit) { karinaUnit.target = null; karinaUnit.attackT = -1; } return n; };
  A.v5619TargetProbe = () => { const tg = currentTargetEnemy(); const k = karinaUnit ? karinaUnit.target : null; return { tg: tg ? (tg.variant || tg.kind) : null, view: state.view, kt: k ? (k.variant || k.kind) : null, ktDying: k ? !!k.dying : null, ktHp: k ? k.hp : null, ktIdx: k ? enemies.indexOf(k) : null, ktIsEnemy: k ? !!k.isEnemy : null, ktAlive: k ? k.alive : null, ktDist: k ? +Math.hypot(k.x - karinaUnit.x, k.z - karinaUnit.z).toFixed(2) : null, enemyN: enemies.length }; };
  A.v5619LegacyTarget = (on) => { INK_OUTLINE.legacyTarget = !!on; try { clearTargetFx(); updateTargetFx(0); } catch (e) {} return INK_OUTLINE.legacyTarget; };
  A.v5619RefreshInk = () => { try { syncInkOutlines(0); } catch (e) {} return (INK_OUTLINE.tracked || []).length; };
  A.v5619GhostProbe = () => {
    const u = (state.summonUnits || []).find(x => x && x.alive);
    if (!u || state.map !== 'island' || !ISLAND_MASK_ROWS) return { ok: false, reason: 'no_summon_or_map' };
    const open = (x, z) => !islandMaskBlocked(x, z, UNIT_COL_R);
    let found = null;
    const bx = state.island.xMin, ex = state.island.xMax, bz = WORLD_Z_MIN, ez = WORLD_Z_MAX;
    for (let r = 0.7; r <= 10 && !found; r += 0.35) {
      for (let a = 0; a < 24 && !found; a++) {
        const th = a / 24 * Math.PI * 2, dx = Math.cos(th), dz = Math.sin(th) * 0.6;
        const x0 = karinaUnit.x + dx * r, z0 = karinaUnit.z + dz * r, x1 = x0 + dx * 1.5, z1 = z0 + dz * 1.5;
        if (x0 < bx + 0.1 || x0 > ex - 0.1 || z0 < bz + 0.1 || z0 > ez - 0.1 || x1 < bx + 0.1 || x1 > ex - 0.1 || z1 < bz + 0.1 || z1 > ez - 0.1) continue;
        if (!open(x0, z0) || !open(x1, z1)) continue;
        let mid = 0;
        for (let k = 1; k <= 7; k++) { const tt = k / 8; if (islandMaskBlocked(lerp(x0, x1, tt), lerp(z0, z1, tt), UNIT_COL_R)) mid++; }
        if (mid >= 2) found = { x0, z0, x1, z1, mid };
      }
    }
    if (!found) return { ok: false, reason: 'no_obstacle_line' };
    const sox = u.x, soz = u.z;
    u.x = found.x0; u.z = found.z0; u.moving = false; u.target = null;
    let blocked = 0, steps = 0;
    for (let i = 0; i < 400; i++) {
      const d = Math.hypot(found.x1 - u.x, found.z1 - u.z);
      if (d < 0.05) break;
      if (!u.ghostPass) { u.x = sox; u.z = soz; return { ok: false, reason: 'ghostPass_off' }; }
      ghostMoveTo(u, found.x1, found.z1, Math.min(0.05, d)); steps++;
      if (islandMaskBlocked(u.x, u.z, UNIT_COL_R)) blocked++;
    }
    const endGap = Math.hypot(found.x1 - u.x, found.z1 - u.z);
    return { ok: endGap < 0.06 && blocked > 0, from: [+found.x0.toFixed(2), +found.z0.toFixed(2)], to: [+found.x1.toFixed(2), +found.z1.toFixed(2)], midBlocked: found.mid, blockedSteps: blocked, steps, endGap: +endGap.toFixed(3), ghostPass: !!u.ghostPass };
  };
  A.v5619EnforceProbe = () => {
    const u = (state.summonUnits || []).find(a => a && a.alive);
    if (!u || state.map !== 'island' || !ISLAND_MASK_ROWS) return { ok: false, reason: 'no_summon_or_map' };
    /* 사물(walk=0) 셀 하나를 찾아 소환수 ghostPass ON/OFF 로 enforceWalkableUnit 반응 비교 */
    let pt = null;
    for (let r = 0.5; r <= 12 && !pt; r += 0.25) for (let a = 0; a < 24 && !pt; a++) {
      const th = a / 24 * Math.PI * 2, x = karinaUnit.x + Math.cos(th) * r, z = karinaUnit.z + Math.sin(th) * r * 0.6;
      if (x < state.island.xMin + 0.3 || x > state.island.xMax - 0.3 || z < WORLD_Z_MIN + 0.3 || z > WORLD_Z_MAX - 0.3) continue;
      if (islandMaskBlocked(x, z, UNIT_COL_R)) pt = { x, z };
    }
    if (!pt) return { ok: false, reason: 'no_blocked_cell' };
    const sx = u.x, sz = u.z;
    u.x = pt.x; u.z = pt.z; u.ghostPass = true; enforceWalkableUnit(u, UNIT_COL_R);
    const ghostStay = Math.hypot(u.x - pt.x, u.z - pt.z) < 1e-3 && islandMaskBlocked(u.x, u.z, UNIT_COL_R);
    u.x = pt.x; u.z = pt.z; u.ghostPass = false; enforceWalkableUnit(u, UNIT_COL_R);
    const normalSnap = !islandMaskBlocked(u.x, u.z, UNIT_COL_R) || Math.hypot(u.x - pt.x, u.z - pt.z) > 1e-3;
    u.ghostPass = !!KARINA_SUMMON.ghostPass; u.x = sx; u.z = sz;
    return { ok: ghostStay && normalSnap, ghostStay, normalSnap, pt: [+pt.x.toFixed(2), +pt.z.toFixed(2)] };
  };
  A.v5619HarvestSetup = () => {
    const u = karinaUnit; if (!u || !u.comp) return { ok: false, reason: 'no_leader' };
    if (state.map !== 'island') return { ok: false, reason: 'not_island' };
    const c = u.comp;
    for (const su of (state.summonUnits || []).slice()) { try { summonDown(su); } catch (e) {} }   /* 소환수 간섭 제거(15초 후 재소환) */
    const openAt = (x, z) => !islandMaskBlocked(x, z, 0.16) && !collidesAt(x, z, 0.16);
    const mk = (x, z) => { const e = spawnEnemy('kobalt', { x, z }); if (!e) return null; e.hpMax = 500000; e.hp = 500000; e.dying = false; if (e.enemyDef) e.enemyDef = Object.assign({}, e.enemyDef, { boss: false, passive: false, hp: 500000 }); e.atkT = 99; e.attackT = -1; return e; };
    const target = mk(u.x + 0.55, u.z);
    if (!target) return { ok: false, reason: 'no_target' };
    /* 4방위 실측점 — 1.65·1.85(반경 1.9 안) vs 2.05·2.35(밖) · 모두 대상에서 1.6 초과라 마법사 «주변 1발»(0.7×)과 분리 */
    const dists = [1.65, 1.85, 2.05, 2.35], ring = [], taken = [{ x: target.x, z: target.z }];
    for (let di = 0; di < dists.length; di++) {
      const d = dists[di]; let placed = null;
      for (let a = 0; a < 60 && !placed; a++) {
        const th = 0.7 + di * 1.5708 + (a % 12) * 0.5236 + Math.floor(a / 12) * 0.17;   // 사분면별 바깥 나선 탐색
        const x = target.x + Math.cos(th) * d, z = target.z + Math.sin(th) * d;
        if (!openAt(x, z)) continue;
        if (taken.some(p => Math.hypot(p.x - x, p.z - z) < 0.45)) continue;
        const e = mk(x, z); if (!e) continue;
        const dd = Math.hypot(e.x - target.x, e.z - target.z);
        if (Math.abs(dd - d) > 0.03) { try { removeEnemy(e); } catch (er) {} continue; }
        taken.push({ x: e.x, z: e.z }); placed = e; ring.push(e);
      }
    }
    const pack = ring.map(e => ({ id: e.id, dist: +Math.hypot(e.x - target.x, e.z - target.z).toFixed(3), before: e.hp }));
    window.__v5619Harvest = { targetId: target.id, targetHp0: target.hp, pack, skillPow: c.skillPow, radius: KARINA_HARVEST.radius, coef: KARINA_HARVEST.coef, prevFrozen: !!state.enemyFrozen };
    state.enemyFrozen = true;
    u.attackT = -1; u.skillCd = 0; u.mp = c.mpMax; u.target = target; u.castSkill = false;
    let cfgWas = null;
    try { const cf = skillCfgOf(c); cfgWas = cf.on.main; if (!cf.on.main) cf.on.main = true; } catch (e) {}
    triggerAllyAttack(u, target);
    try { if (cfgWas === false) skillCfgOf(c).on.main = false; } catch (e) {}
    return { ok: true, castSkill: !!u.castSkill, skillName: u.skillName || null, targetId: target.id, skillPow: +c.skillPow.toFixed(2), radius: KARINA_HARVEST.radius, coef: KARINA_HARVEST.coef, pack };
  };
  A.v5619HarvestRead = (finalize) => {
    const H = window.__v5619Harvest; if (!H) return { ok: false, reason: 'no_setup' };
    const out = H.pack.map(p => { const e = enemies.find(x => x.id === p.id); return { id: p.id, dist: p.dist, delta: e ? (p.before - e.hp) : null, ratio: e ? +(((p.before - e.hp) / Math.max(1, H.skillPow))).toFixed(3) : null }; });
    const tg = enemies.find(x => x.id === H.targetId);
    const res = { ok: true, skillPow: H.skillPow, radius: H.radius, coef: H.coef, targetDelta: tg ? (H.targetHp0 - tg.hp) : null, ring: out,
      hitInside: out.filter(x => x.dist <= H.radius - 0.02 && x.delta > 0).length, hitOutside: out.filter(x => x.dist >= H.radius + 0.02 && x.delta > 0).length,
      expMin: Math.round(H.skillPow * H.coef * 0.9), expMax: Math.round(H.skillPow * H.coef * 1.1),
      insideWithinCoef: out.filter(x => x.dist <= H.radius - 0.02 && x.delta > 0).every(x => x.delta >= Math.round(H.skillPow * H.coef * 0.9) && x.delta <= Math.round(H.skillPow * H.coef * 1.1)) };
    if (finalize) { try { state.enemyFrozen = H.prevFrozen; } catch (e) {} }
    return res;
  };
  A.v5619FusionStart = (key, opts) => {
    opts = opts || {};
    if (!key || !MODELS[key] || !FUSION_2D_META[key]) return { ok: false, reason: 'no_cutout_key' };
    let comp = (save.owned || []).find(c => c && c.key === key) || null;
    if (!comp) {
      try { comp = buildCompanion({ grade: MODELS[key].grade, key: key }); } catch (e) { comp = null; }
      if (!comp) return { ok: false, reason: 'no_comp' };
      comp.key = key; comp.name = opts.name || MODELS[key].label || comp.name; comp._placed = false; (save.owned || (save.owned = [])).push(comp);
      try { recalcComp(comp); } catch (e) {}
      try { saveNow(); } catch (e) {}
    }
    const success = opts.success !== false;
    const grade = opts.grade || MODELS[key].grade;
    const nextGrade = ({ common: 'uncommon', uncommon: 'rare', rare: 'epic', epic: 'legend', legend: 'legend', hidden: 'hidden' }[grade]) || grade;
    const rar = success ? nextGrade : grade;
    const ok = startFusionCine({ ok: true, kind: 'av', success, grade, next: nextGrade, rarity: rar, name: opts.name || comp.name, chance: 45, pityBefore: 0, pityAfter: 0, forced: false, avatar: { compId: comp.id } });
    return { ok: !!ok, compId: comp.id, key: comp.key, name: comp.name, grade, rarity: rar, success };
  };
  A.v5619FusionHold = (t) => { if (t == null) { if (fusionCine._holdT != null) fusionCine.tPhase = fusionCine._holdT; fusionCine._holdT = null; return null; } fusionCine._holdT = Math.max(0, Number(t)); return fusionCine._holdT; };
  A.v5619FusionEnd = () => { try { return endFusionCine(); } catch (e) { return false; } };
'''
rep("  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)",
    API_5619 + "  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)", 'api-5619')

open(P, 'w', encoding='utf-8').write(html)
print('PATCHED v5.6.19 →', P, len(html), 'bytes')
print('  before sha16', orig_sha, ' after sha16', hashlib.sha256(html.encode('utf-8')).hexdigest()[:16])
