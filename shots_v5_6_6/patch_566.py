#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.6 패치 — Tripo 3D 무기 6종 GLB 실장 + 알 스포 방지 + 5×2 카드 + 지휘 태그 칩 UI

 1) Tripo H3.5 무기 6종 GLB 실장 — procedural JOB_WEAPON 도형 전면 퇴출
    sword→greatsword(RightHand) · sword_saint_v4→odachi(RightHand) · spear→spear(RightHand)
    dual→dagger(RightHand+LeftHand) · bow→bow(LeftHand) · staff→staff(RightHand)
 2) 소환 성물(알) 스포일러 방지: 영상 단계에서 #scGrade display:none → stage(알이 깨지고 영웅 등장)에서만 공개
 3) 소환 결과 카드 5열 × 2줄 한 화면 무스크롤 + 초상화 1:1 (img object-fit:cover; object-position:center top)
 4) 지휘 전체 태그/칩 ON/OFF 그리드 (ON=황금/에메랄드 불, OFF=어두운 회색, 한 화면 무스크롤)
 5) 버전 v5.5.5→v5.6.6 + v566/weaponProbe/summonSpoilerInfo/pullLayoutInfo/commandPanelInfo 검증 API
"""
import io, os, re, sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
SRC = os.path.join(ROOT, 'shots_v5_6_6', 'backup', 'index_v565.html')
DST = os.path.join(ROOT, 'index.html')

s = io.open(SRC, encoding='utf-8').read()
n_rep = 0


def rep(old, new, count=1):
    global s, n_rep
    c = s.count(old)
    assert c == count, 'anchor count %d != %d for: %r' % (c, count, old[:120])
    s = s.replace(old, new, count if count else -1)
    n_rep += count


def cut_rep(start_marker, end_marker, new, include_end=False):
    """Replace from start_marker up to end_marker (exclusive unless include_end)."""
    global s, n_rep
    i = s.find(start_marker)
    assert i >= 0, 'start not found: %r' % start_marker[:100]
    assert s.find(start_marker, i + 1) < 0, 'start not unique: %r' % start_marker[:100]
    j = s.find(end_marker, i + len(start_marker))
    assert j >= 0, 'end not found: %r' % end_marker[:100]
    if include_end:
        j += len(end_marker)
    s = s[:i] + new + s[j:]
    n_rep += 1


# ═══════════════════════════════════════════════════════════════════
# 1. 버전 문자열 v5.6.5 → v5.6.6
# ═══════════════════════════════════════════════════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.5 · 태초의 섬</title>',
    '<title>《JIU ONLINE》 3D · v5.6.6 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.5</span>', '<span class="hud-badge">3D · v5.6.6</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.5</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.6</div>')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.5 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.5 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.6 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.6 · ' + label);")

# ═══════════════════════════════════════════════════════════════════
# 2. CSS — 소환 성물(알) 스포일러 방지 (#60703~#60708)
# ═══════════════════════════════════════════════════════════════════
rep('#summonCine .sc-grade span{font-size:12px;font-weight:800;letter-spacing:.14em;color:#e8e2d2;text-shadow:0 1px 3px #000}\n',
    '#summonCine .sc-grade span{font-size:12px;font-weight:800;letter-spacing:.14em;color:#e8e2d2;text-shadow:0 1px 3px #000}\n'
    '/* v5.6.6 (#60703~#60708 · 2524): 소환 성물(알) 영상 재생 중에는 상단 등급/이름 텍스트 완전 숨김 → 알이 깨지고 대성당에 영웅이 등장(.stage)하는 순간에만 공개 */\n'
    '#summonCine:not(.stage) .sc-grade{display:none!important}\n'
    '#summonCine.stage .sc-grade{display:block;animation:scGradeIn .5s ease-out both}\n'
    '@keyframes scGradeIn{0%{opacity:0;transform:translateX(-50%) translateY(-10px) scale(.92)}100%{opacity:1;transform:translateX(-50%) translateY(0) scale(1)}}\n')

# ═══════════════════════════════════════════════════════════════════
# 3. CSS — 소환 결과 카드 5열 × 2줄 + 1:1 초상화 (#60721~#60734 · 2526)
# ═══════════════════════════════════════════════════════════════════
rep('#pullResult .card.pc{position:relative;display:block;padding:0;border-radius:15px;border:1.5px solid var(--pc,#8e9bb0);background:#080b0f;overflow:hidden;min-height:0;aspect-ratio:4/5;min-width:0;',
    '#pullResult .card.pc{position:relative;display:block;padding:0;border-radius:15px;border:1.5px solid var(--pc,#8e9bb0);background:#080b0f;overflow:hidden;min-height:0;aspect-ratio:1/1;min-width:0;')
rep('#pullResult .cards:not(.multi) .card.pc{width:min(300px,86%);margin:0 auto}', '#pullResult:not(.multi) .card.pc{width:min(300px,86%);margin:0 auto}')
rep('.card.pc .pc-shot{position:absolute;inset:0;background-size:cover;background-position:50% 14%;background-repeat:no-repeat;transform:scale(1.02)}',
    '.card.pc .pc-shot{position:absolute;inset:0;width:100%;height:100%;display:block;object-fit:cover;object-position:center top;background-size:cover;background-position:center top;background-repeat:no-repeat}')
rep('@keyframes pcFlash{0%{opacity:0}18%{opacity:.95}100%{opacity:0}}\n',
    '@keyframes pcFlash{0%{opacity:0}18%{opacity:.95}100%{opacity:0}}\n'
    '/* ═══ v5.6.6 (#60721 · #60730 · #60734 · 2526) — 10연차 결과 카드 5열 × 2줄 한 화면 무스크롤 + 초상화 1:1 (object-fit:cover · object-position:center top) ═══ */\n'
    '#pullResult.cards{display:grid;gap:5px}\n'
    '#pullResult.cards.multi{grid-template-columns:repeat(5,minmax(0,1fr));justify-content:center}\n'
    '#pullResult:not(.multi) .card.pc .pc-shot{object-position:center top}\n'
    '#pullResult.cards.multi .card.pc{border-radius:12px;border-width:1.5px}\n'
    '#pullResult.cards.multi .card.pc .pc-top{left:5px;right:5px;top:5px;gap:3px}\n'
    '#pullResult.cards.multi .card.pc .pc-badge{font-size:8.5px;padding:1px 6px;letter-spacing:.02em}\n'
    '#pullResult.cards.multi .card.pc .pc-placed{font-size:8px;padding:0 4px}\n'
    '#pullResult.cards.multi .card.pc .pc-info{left:6px;right:6px;bottom:5px;gap:1px}\n'
    '#pullResult.cards.multi .card.pc .pc-name{font-size:15px;line-height:1.1;gap:3px}\n'
    '#pullResult.cards.multi .card.pc .pc-name.pc-nm-long{font-size:12.5px}\n'
    '#pullResult.cards.multi .card.pc .pc-meta{font-size:9.5px}\n'
    '#pullResult.cards.multi .card.pc .pc-trait{font-size:9px;gap:2px}\n'
    '#pullResult.cards.multi .card.pc .pc-trait svg{width:10px;height:10px}\n'
    '#pullResult.cards.multi .card.pc .card-tag{font-size:8px;padding:0 4px}\n'
    '#pullResult.cards.multi .card.pc .pc-shade{background:linear-gradient(180deg,rgba(4,6,9,0) 32%,rgba(4,6,9,.55) 58%,rgba(4,6,9,.96) 100%)}\n'
    '/* v5.6.6: 900×432 등 낮은 가로 화면에서도 10연차 10장이 스크롤 없이 한 화면에 — 소환 시트 상단 컴팩트 */\n'
    '@media (max-height:560px){\n'
    '  .sheet.summon-mode{max-height:calc(100vh - 4px);padding:4px 8px 6px}\n'
    '  .sheet.summon-mode .sheet-head{min-height:30px;margin-bottom:0}\n'
    '  .sheet.summon-mode .sheet-title.big{font-size:20px}\n'
    '  .sheet.summon-mode .sheet-head #btnSheetClose{width:32px;height:32px;min-height:32px;font-size:11px}\n'
    '  .sheet.summon-mode .sheet-body{gap:4px}\n'
    '  .summon-tiers{margin-bottom:0;gap:4px}\n'
    '  .tierbtn{min-height:26px;font-size:10.5px;border-radius:8px}\n'
    '  .summon-tix{font-size:11px}.summon-tix b{font-size:14px}.summon-tix .s-sub{font-size:9.5px}\n'
    '  .summon-top{gap:2px}\n'
    '  .btn.pull{min-height:36px;font-size:13px;border-radius:10px}\n'
    '  .summon-odds{font-size:8.5px;line-height:1.25}\n'
    '  .odds-toggle{min-height:21px;font-size:9px;padding:0 6px;border-radius:6px}\n'
    '  .odds-table{font-size:9px}.odds-table th,.odds-table td{padding:2px 2px}\n'
    '}\n')

# ═══════════════════════════════════════════════════════════════════
# 4. JS — cardHtml 초상화 img (object-fit cover · center top)
# ═══════════════════════════════════════════════════════════════════
rep("    '<div class=\"pc-shot\" style=\"background-image:url(\\'' + portrait + '\\')\"></div>' +",
    "    (portrait ? ('<img class=\"pc-shot\" src=\"' + portrait + '\" alt=\"\" draggable=\"false\">') : '<div class=\"pc-shot\"></div>') +")

# ═══════════════════════════════════════════════════════════════════
# 5. JS — fitSummonCards() (남는 높이에 맞춰 1:1 카드 자동 축소 · 무스크롤 보장)
# ═══════════════════════════════════════════════════════════════════
rep('function renderSheet() {\n',
    '/* v5.6.6 (#60721~#60734 · 2526) — 10연차 결과 카드 5열 × 2줄 한 화면 무스크롤: 남는 높이/너비에 맞춰 카드 한 변(1:1)을 자동 축소 */\n'
    'function fitSummonCards() {\n'
    '  try {\n'
    '    const body = document.getElementById(\'sheetBody\'); if (!body) return null;\n'
    '    const pr = document.getElementById(\'pullResult\'); if (!pr) return null;\n'
    '    pr.style.gridTemplateColumns = \'\';\n'
    '    const cards = pr.querySelectorAll(\'.card.pc\'); if (!cards.length) return null;\n'
    '    const isMulti = pr.classList.contains(\'multi\');\n'
    '    const cols = isMulti ? 5 : 1, rows = Math.ceil(cards.length / cols), gap = 5;\n'
    '    const bRect = body.getBoundingClientRect();\n'
    '    const pRect = pr.getBoundingClientRect();\n'
    '    const cs = getComputedStyle(body);\n'
    '    const offTop = pRect.top - bRect.top + body.scrollTop;\n'
    '    const padB = parseFloat(cs.paddingBottom) || 0, padL = parseFloat(cs.paddingLeft) || 0, padR = parseFloat(cs.paddingRight) || 0;\n'
    '    const availH = bRect.height - offTop - padB - 2;\n'
    '    const availW = body.clientWidth - padL - padR;\n'
    '    const byW = Math.floor((availW - gap * (cols - 1)) / cols);\n'
    '    const byH = Math.floor((availH - gap * (rows - 1)) / rows);\n'
    '    const size = Math.max(64, Math.min(byW, byH, isMulti ? 9999 : 300));\n'
    '    pr.style.gridTemplateColumns = \'repeat(\' + cols + \', \' + size + \'px)\';\n'
    '    pr.style.justifyContent = \'center\';\n'
    '    body.scrollTop = 0;\n'
    '    return { size: size, byW: byW, byH: byH, availH: +availH.toFixed(1), availW: availW, rows: rows, cols: cols, multi: isMulti };\n'
    '  } catch (e) { return null; }\n'
    '}\n'
    'window.addEventListener(\'resize\', () => { try { if (state.sheet === \'summon\') fitSummonCards(); } catch (e) {} });\n'
    'function renderSheet() {\n')

rep("    sheetBody.innerHTML = html;\n    sheetFoot.innerHTML = '';\n  } else if (sh === 'roster' || sh === 'party') {",
    "    sheetBody.innerHTML = html;\n    sheetFoot.innerHTML = '';\n    try { fitSummonCards(); } catch (e) {}\n  } else if (sh === 'roster' || sh === 'party') {")

# ═══════════════════════════════════════════════════════════════════
# 6. JS — 무기 시스템: JOB_WEAPON · jobWeaponQuat · attachJobWeapon(GLB)
# ═══════════════════════════════════════════════════════════════════
rep('bea: \'sword\', serena: \'sword\', rowen: \'sword\', sword_saint_v4: \'sword\', garent: \'sword\',',
    'bea: \'sword\', serena: \'sword\', rowen: \'sword\', sword_saint_v4: \'odachi\', garent: \'sword\',   /* v5.6.6 (#60369): 검성 전용 «태도(odachi)» */')
rep("const JOB_WEAPON_LABEL = { sword: '장검', dual: '쌍단검', bow: '장궁', staff: '지팡이', spear: '장창' };",
    "const JOB_WEAPON_LABEL = { sword: '대검', odachi: '태도', dual: '쌍단검', bow: '장궁', staff: '지팡이', spear: '장창' };   // v5.6.6: sword=대검 · odachi=검성 전용 태도")
rep("  if (kind === 'sword') return new THREE.Quaternion().setFromAxisAngle(Z, -0.30).multiply(new THREE.Quaternion().setFromAxisAngle(X, 2.78));",
    "  if (kind === 'sword' || kind === 'odachi') return new THREE.Quaternion().setFromAxisAngle(Z, -0.30).multiply(new THREE.Quaternion().setFromAxisAngle(X, 2.78));")

NEW_WEAPON_BLOCK = r'''/* ═════════════ v5.6.6 (#60369 · #60477) — Tripo H3.5 전 직업 공용 3D 무기 6종 GLB 실장 (procedural 임시 도형 100% 퇴출) ═════════════
   공통 좌표계: Y-up · 바닥 y=0 · 높이 1.0 정규화 → grip(손잡이 중심)을 원점으로 이동해 v561BoneSocket 소켓에 부착
   · sword→greatsword(RightHand) · sword_saint_v4→odachi(RightHand · 검성 전용) · spear→spear(RightHand)
   · dual→dagger(RightHand + LeftHand 양손 복제) · bow→bow(LeftHand) · staff→staff(RightHand) · 세이렌 원본 제외 */
const WEAPON_GLB = {
  greatsword: { url: 'assets/weapons/greatsword_opt.glb', bytes: 482604, tris: 6999, scale: 0.74, grip: [0.000, 0.18, 0.000] },
  odachi:     { url: 'assets/weapons/odachi_opt.glb',     bytes: 404196, tris: 6500, scale: 0.86, grip: [-0.012, 0.17, 0.000] },
  spear:      { url: 'assets/weapons/spear_opt.glb',      bytes: 485936, tris: 6500, scale: 1.32, grip: [0.000, 0.29, 0.000] },
  dagger:     { url: 'assets/weapons/dagger_opt.glb',     bytes: 445020, tris: 6499, scale: 0.32, grip: [0.000, 0.22, 0.000] },
  bow:        { url: 'assets/weapons/bow_opt.glb',        bytes: 496084, tris: 5199, scale: 0.86, grip: [0.042, 0.50, 0.000] },
  staff:      { url: 'assets/weapons/staff_opt.glb',      bytes: 453268, tris: 6500, scale: 1.02, grip: [0.000, 0.30, 0.000] },
};
const WEAPON_KIND_ASSET = { sword: 'greatsword', odachi: 'odachi', spear: 'spear', dual: 'dagger', bow: 'bow', staff: 'staff' };
const WEAPON_TEMPLATES = {};
const WEAPON_PENDING = [];
const weaponState = { loaded: {}, loading: {}, failed: {} };
function loadWeaponAsset(asset) {
  if (WEAPON_TEMPLATES[asset]) return Promise.resolve(WEAPON_TEMPLATES[asset]);
  if (weaponState.loading[asset]) return weaponState.loading[asset];
  const cfg = WEAPON_GLB[asset]; if (!cfg) return Promise.resolve(null);
  const p = new Promise((resolve) => {
    try {
      const loader = new THREE.GLTFLoader();
      loader.load(cfg.url, gltf => {
        try {
          const root = gltf.scene;
          root.updateMatrixWorld(true);
          root.traverse(o => {
            if (!o.isMesh) return;
            o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false;
            if (o.geometry && o.geometry.attributes && o.geometry.attributes.tangent) o.geometry.deleteAttribute('tangent');
            const mats = Array.isArray(o.material) ? o.material : [o.material];
            mats.forEach(m => { if (m && m.isMeshStandardMaterial) { if ('vertexTangents' in m) m.vertexTangents = false; m.envMapIntensity = 0.85; m.needsUpdate = true; } });
          });
          WEAPON_TEMPLATES[asset] = { root: root };
          weaponState.loaded[asset] = true; weaponState.loading[asset] = null;
          try { flushWeaponPending(asset); } catch (e) {}
          resolve(WEAPON_TEMPLATES[asset]);
        } catch (e) { weaponState.loading[asset] = null; weaponState.failed[asset] = String(e && e.message || e); resolve(null); }
      }, undefined, err => { weaponState.loading[asset] = null; weaponState.failed[asset] = String(err && err.message || err); resolve(null); });
    } catch (e) { weaponState.loading[asset] = null; weaponState.failed[asset] = String(e && e.message || e); resolve(null); }
  });
  weaponState.loading[asset] = p;
  return p;
}
function fillWeaponHolder(holder, asset) {
  if (!holder || !holder.isObject3D) return false;
  if (holder.userData && holder.userData.filled) return true;
  const T = WEAPON_TEMPLATES[asset], cfg = WEAPON_GLB[asset];
  if (!T || !cfg) return false;
  const inner = new THREE.Group(); inner.name = 'weapon_glb_' + asset;
  inner.scale.setScalar(cfg.scale);
  const inst = T.root.clone(true);
  inst.name = 'weapon_model_' + asset;
  inst.position.set(-cfg.grip[0], -cfg.grip[1], -cfg.grip[2]);
  inner.add(inst);
  holder.add(inner);
  holder.userData = holder.userData || {};
  holder.userData.filled = true; holder.userData.asset = asset; holder.userData.scale = cfg.scale;
  return true;
}
function flushWeaponPending(asset) {
  for (let i = WEAPON_PENDING.length - 1; i >= 0; i--) {
    const p = WEAPON_PENDING[i];
    if (p.asset !== asset) continue;
    try { if (fillWeaponHolder(p.holder, asset) && p.entry) p.entry.ready = true; } catch (e) {}
    WEAPON_PENDING.splice(i, 1);
  }
}
function attachJobWeapon(rig, key) {
  try {
    if (!rig || !rig.info || !rig.info.bones || !rig.root) return null;
    const kind = jobWeaponOf(key);
    if (!kind) return null;
    if (rig.root.userData && rig.root.userData._jobWeapon) return rig.weapons || null;
    const asset = WEAPON_KIND_ASSET[kind];
    if (!asset || !WEAPON_GLB[asset]) return null;
    rig.root.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(rig.root.matrixWorld).invert();
    const list = [];
    const addOn = (boneName, q, off) => {
      const b = rig.info.bones[boneName]; if (!b) return null;
      const Wb = new THREE.Matrix4().copy(inv).multiply(b.matrixWorld);
      const hp = new THREE.Vector3().setFromMatrixPosition(Wb);
      const socket = v561BoneSocket(rig, boneName, [hp.x + (off ? off[0] : 0), hp.y + (off ? off[1] : 0), hp.z + (off ? off[2] : 0)], q);
      if (!socket) return null;
      socket.name = 'weapon_socket_' + asset + '_' + boneName;
      const holder = new THREE.Group();
      holder.name = 'part_job_weapon_' + key + '_' + boneName;
      holder.userData = { asset: asset, kind: kind, bone: boneName };
      socket.add(holder);
      const entry = { kind: kind, asset: asset, label: JOB_WEAPON_LABEL[kind] || kind, bone: boneName, socket: socket, mesh: holder, scale: WEAPON_GLB[asset].scale, source: 'glb', ready: false };
      if (WEAPON_TEMPLATES[asset]) { try { if (fillWeaponHolder(holder, asset)) entry.ready = true; } catch (e) {} }
      else { WEAPON_PENDING.push({ holder: holder, asset: asset, entry: entry }); loadWeaponAsset(asset); }
      list.push(entry);
      return socket;
    };
    if (kind === 'dual') {
      addOn('RightHand', jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.010, 0.004]);
      addOn('LeftHand', jobWeaponQuat(kind, 'LeftHand'), [0.004, 0.010, 0.004]);
    } else if (kind === 'bow') addOn('LeftHand', jobWeaponQuat(kind, 'LeftHand'), [0.0, 0.012, 0.006]);
    else addOn('RightHand', jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004]);
    rig.weapons = list;
    rig.root.userData._jobWeapon = kind; rig.root.userData._jobWeapons = list;
    return list;
  } catch (e) { return null; }
}
'''
cut_rep('/* v5.6.5 (2518) — 프로시저럴 직업 무기 스케일 (손잡이 원점 기준) */', 'function v562GoldenFlagTex() {', NEW_WEAPON_BLOCK)

# 무기 GLB 부팅 프리로드
rep('function boot() {\n  try {\n    initThree();\n',
    'function boot() {\n  try {\n    initThree();\n    /* v5.6.6: Tripo 무기 6종 GLB 백그라운드 프리로드 (procedural 도형 전면 퇴출) */\n    try { Object.keys(WEAPON_GLB).forEach(a => loadWeaponAsset(a)); } catch (e) {}\n')

# 소환 신전에서 장창·지팡이 숨김 블록 제거 (이제 진짜 GLB 무기를 그대로 표시)
rep('  /* v5.6.5 (2518): 소환 신전에서는 어색한 장창·돋보기형 지팡이 프로시저럴 무기를 숨긴다 (검·쌍단검·활은 0.5× 흑철 비율로 표시) */\n'
    '  if (rig && rig.weapons) { for (const w of rig.weapons) { if (w.kind === \'spear\' || w.kind === \'staff\') { try { w.socket.visible = false; } catch (e) {} } } }\n',
    '  /* v5.6.6: 대성당(소환 신전)에서도 GLB 명품 무기 6종을 전부 그대로 보여준다 (숨김 0) */\n')

# jobWeaponInfo API 확장 (asset/source/ready/filled)
rep("weapons: ws.map(w => ({ kind: w.kind, label: w.label, bone: w.bone, mesh: w.mesh ? w.mesh.name : null, parts: w.mesh ? w.mesh.children.length : 0, socketChildren: w.socket ? w.socket.children.length : 0,",
    "weapons: ws.map(w => ({ kind: w.kind, asset: w.asset || null, source: w.source || null, ready: !!w.ready, filled: !!(w.mesh && w.mesh.userData && w.mesh.userData.filled), label: w.label, bone: w.bone, mesh: w.mesh ? w.mesh.name : null, parts: w.mesh ? w.mesh.children.length : 0, socketChildren: w.socket ? w.socket.children.length : 0,")

# pullCardsInfo API — img 초상화 대응
rep("shot: (c.querySelector('.pc-shot') || {}).style ? c.querySelector('.pc-shot').style.backgroundImage : null, flash: !!c.querySelector('.pc-flash'), delay: getComputedStyle(c).animationDelay, borderColor: getComputedStyle(c).borderColor, fxGlow: c.classList.contains('fx-glow') })) };",
    "shot: (() => { const e = c.querySelector('.pc-shot'); if (!e) return null; return e.tagName === 'IMG' ? e.getAttribute('src') : (e.style ? e.style.backgroundImage : null); })(), img: (() => { const e = c.querySelector('img.pc-shot'); if (!e) return null; const cs = getComputedStyle(e); return { src: e.getAttribute('src'), fit: cs.objectFit, pos: cs.objectPosition }; })(), flash: !!c.querySelector('.pc-flash'), delay: getComputedStyle(c).animationDelay, borderColor: getComputedStyle(c).borderColor, fxGlow: c.classList.contains('fx-glow') })) };")

# ═══════════════════════════════════════════════════════════════════
# 7. 지휘 패널 — 태그/칩 ON/OFF 그리드 (#60770 · #60775 · #60779)
# ═══════════════════════════════════════════════════════════════════
NEW_CC_CSS = r'''/* v5.6.6 (#60770 · #60775 · #60779) — 지휘 패널: 컴팩트 태그/칩 ON/OFF 그리드 (딥 옵시디언 + 1px 골드 · 이모지 0 · 한 화면 무스크롤) */
:root{--cc-gold:#c89b3c;--cc-gold-hi:#f2ce6e;--cc-obsidian:#070b0f;--cc-ink:#efe6d2;--cc-dim:#8d9aa3}
#ccModal{position:fixed;inset:0;z-index:70;display:flex;justify-content:center;background:rgba(2,4,6,.80)}
#ccModal[hidden]{display:none}
#ccModal .cc-sheet{width:min(940px,100%);height:100%;display:flex;flex-direction:column;background:var(--cc-obsidian);color:var(--cc-ink);
  border-left:1px solid rgba(200,155,60,.55);border-right:1px solid rgba(200,155,60,.55);box-shadow:0 0 0 1px rgba(0,0,0,.6),0 0 40px rgba(0,0,0,.6)}
.cc-head{display:flex;align-items:center;justify-content:space-between;padding:10px 14px 9px;border-bottom:1px solid rgba(200,155,60,.5);background:linear-gradient(180deg,#0b1116,#070b0f)}
.cc-title{margin:0;font-size:17px;font-weight:900;letter-spacing:.22em;color:var(--cc-gold-hi);padding-left:2px}
.cc-close{min-height:30px;padding:0 12px;border:1px solid rgba(200,155,60,.55);background:#0a0f13;color:#e8d9b0;font:inherit;font-size:11.5px;font-weight:700;cursor:pointer}
.cc-close:active{transform:scale(.97)}
.cc-body{flex:1;overflow-y:auto;padding:7px 8px 8px;display:flex;flex-direction:column;gap:5px;-webkit-overflow-scrolling:touch}
.cc-cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:5px 6px;align-items:start}
.cc-col{display:flex;flex-direction:column;gap:4px;min-width:0}
.cc-grp{display:flex;align-items:flex-start;gap:5px;padding:3px 5px;border:1px solid rgba(200,155,60,.22);border-radius:9px;background:rgba(10,15,20,.84);min-width:0}
.cc-grp.col{flex-direction:column;gap:3px}
.cc-t{flex:0 0 66px;font-size:10px;font-weight:800;line-height:22px;color:#c9b78e;white-space:nowrap;letter-spacing:-.02em;overflow:hidden;text-overflow:ellipsis}
.cc-grp.col>.cc-t{flex:0 0 auto;line-height:16px}
.cc-subrow{display:flex;align-items:center;gap:4px;min-width:0}
.cc-t2{flex:0 0 84px;font-size:9.5px;font-weight:800;color:#b6a47d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cc-chips{flex:1 1 auto;display:flex;flex-wrap:wrap;gap:3px;min-width:0}
.cc-chip{position:relative;min-height:22px;padding:0 7px 0 15px;border:1px solid rgba(110,122,132,.34);border-radius:999px;background:#11161b;color:#7f8b94;font:inherit;font-size:10.5px;font-weight:800;line-height:1;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;letter-spacing:-.02em;transition:box-shadow .12s ease,border-color .12s ease,background .12s ease}
.cc-chip::before{content:"";position:absolute;left:6px;top:50%;width:6px;height:6px;margin-top:-3px;border-radius:50%;background:#3a444c;box-shadow:inset 0 0 0 1px rgba(0,0,0,.5)}
.cc-chip:active{transform:scale(.96)}
.cc-chip.on{border-color:var(--cc-gold-hi);color:#fff3c4;background:linear-gradient(180deg,#4a3a14,#241c0a);box-shadow:0 0 11px -1px #f2ce6e,inset 0 0 8px rgba(242,206,110,.28);text-shadow:0 0 6px rgba(242,206,110,.75)}
.cc-chip.on::before{background:#ffe08a;box-shadow:0 0 9px 2px #ffd25a}
.cc-chip.em.on{border-color:#7ff0c0;color:#dcfff2;background:linear-gradient(180deg,#14463a,#0b241f);box-shadow:0 0 11px -1px #5fe0a8,inset 0 0 8px rgba(95,224,168,.28);text-shadow:0 0 6px rgba(95,224,168,.75)}
.cc-chip.em.on::before{background:#8ff5d6;box-shadow:0 0 9px 2px #5fe0a8}
.cc-chip.off-sel{border-color:#4a545c;color:#9aa6ae;background:#171d22;box-shadow:inset 0 0 0 1px rgba(255,255,255,.03)}
.cc-chip.off-sel::before{background:#2a333a}
.cc-chip.gold.on{border-color:#ffe7a0;color:#141006;background:linear-gradient(180deg,#ffe39a,#d9a93c);text-shadow:none;box-shadow:0 0 12px -2px #f2ce6e}
.cc-chip.gold.on::before{background:#5a4418;box-shadow:none}
.cc-onboard{display:flex;flex-wrap:wrap;align-items:center;gap:4px 6px;padding:4px 6px;border:1px solid rgba(242,206,110,.6);border-radius:9px;background:rgba(24,20,10,.72)}
.cc-onboard .cc-t{flex:0 0 auto;line-height:22px;color:var(--cc-gold-hi)}
.cc-basis{flex:1 0 100%;margin:0;font-size:9.5px;line-height:1.35;color:#9fb0a6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media (min-height:620px){.cc-body{padding:9px 10px 10px;gap:6px}.cc-cols{gap:6px 8px}.cc-col{gap:5px}.cc-grp{padding:4px 6px}.cc-grp.col{gap:4px}.cc-t{flex-basis:78px;line-height:26px;font-size:10.5px}.cc-t2{flex-basis:86px;font-size:10px}.cc-chip{min-height:26px;padding:0 9px 0 17px;font-size:11.5px}.cc-chip::before{left:7px;width:7px;height:7px;margin-top:-3.5px}}
@media (max-width:720px){.cc-cols{grid-template-columns:minmax(0,1fr)}}
@media (max-height:520px){.cc-head{padding:6px 12px 5px}.cc-title{font-size:15px}.cc-close{min-height:26px}.cc-body{padding:5px 6px 6px;gap:4px}.cc-col{gap:3px}.cc-grp{padding:2px 4px}.cc-t{line-height:20px}.cc-t2{flex-basis:74px}.cc-chip{min-height:20px;font-size:10px;padding:0 6px 0 14px}.cc-chip::before{left:5px;width:5px;height:5px;margin-top:-2.5px}}
'''
cut_rep('/* v5.5 — 지휘 패널 : 딥 옵시디언 + 1px 골드 헤어라인 · 각진 사각 버튼 · 이모지 0 */', '/* v5.5 — 오프라인 정산 모달', NEW_CC_CSS)

NEW_CC_JS = r'''/* ── v5.6.6 (#60770 · #60775 · #60779) — 지휘 전체 태그/칩 ON/OFF 리디자인 (켤 것만 탭하면 황금/에메랄드 불 ON · 끄면 어두운 회색 OFF · 한 화면 무스크롤) ── */
const CC_SHORT = {
  partyFormation: { narrow: '좁은 범위', wide: '넓은 범위' },
  partyExpSplit: { contrib: '공격량 비례', even: '균등 50:50', leader70: '리더 70%', comp70: '파티 70%' },
  zoneLvBasis: { leader: '리더', avg: '파티 평균', min: '최저 동료' },
  potionHp: { 0: 'OFF', 30: '30%', 40: '40%', 50: '50%', 55: '55%', 70: '70%' },
  potionMp: { 0: 'OFF', 30: '30%', 50: '50%', 55: '55%', 70: '70%' },
  returnHp: { 0: '안 함', 20: '20%', 30: '30%', 40: '40%' },
  returnTrigger: { potion0: '물약 0 + 위험', hp30: 'HP 30% 이하', pot2: '물약 2개 이하' },
  retreatEngaged: { 0: '안 함', 2: '2마리+', 3: '3마리+', 4: '4마리+' },
  potionBuyCap: { 10: '10개', 30: '30개', 50: '50개', 100: '100개', 999: '최대' },
  invReturnFree: { 0: '안 함', 3: '3칸', 5: '5칸', 10: '10칸' },
  zoneMinPotions: { auto: '성향대로', 0: '무관', 3: '3개+', 5: '5개+', 8: '8개+', 12: '12개+' },
  zoneLvMargin: { auto: '성향대로', '-2': '-2', 0: '0', 2: '+2', 5: '+5', 99: '상한 없음' },
};
function ccShort(kind, o) { const m = CC_SHORT[kind]; if (m && m[String(o.value)] != null) return m[String(o.value)]; return o.label; }
function ccChip(kind, val, label, state, opts) {
  opts = opts || {};
  const cls = ['cc-btn', 'cc-chip'];
  if (opts.em) cls.push('em');
  if (opts.gold) cls.push('gold');
  if (state === 'on') cls.push('on');
  else if (state === 'offsel') cls.push('off-sel');
  return '<button type="button" class="' + cls.join(' ') + '" data-cc="set" data-kind="' + kind + '" data-val="' + val + '"' + (opts.title ? ' title="' + escHtml(opts.title) + '"' : '') + '>' + label + '</button>';
}
function ccGroup(title, inner, opts) {
  opts = opts || {};
  return '<div class="cc-grp' + (opts.col ? ' col' : '') + '"' + (opts.title ? ' title="' + escHtml(opts.title) + '"' : '') + '><span class="cc-t">' + title + '</span><div class="cc-chips">' + inner + '</div></div>';
}
function ccRow(kind, title, tip) {
  const cur = String(CMD.valueOf(kind));
  return ccGroup(title, CMD.optionsFor(kind).map(o => ccChip(kind, o.value, ccShort(kind, o), String(o.value) === cur ? 'on' : '')).join(''), { title: tip });
}
function ccBoolRow(kind, title, tip) {
  const cur = String(CMD.valueOf(kind));
  return ccGroup(title,
    ccChip(kind, 'true', 'ON', cur === 'true' ? 'on' : '', { em: true }) +
    ccChip(kind, 'false', 'OFF', cur === 'false' ? 'offsel' : ''), { title: tip });
}
function ccRehuntHtml() {
  const r = CMD.getRehunt();
  const zones = ['auto'].concat(CMD.ZONES_3D.filter(z => z.hunt).map(z => z.id));
  const ZSHORT = { auto: '자동', island: '① 섬', catacomb: '② 묘지' };
  const rows = ['1', '2', '3'].map(n => {
    const s = r.slots[n];
    const chips = '<button type="button" class="cc-btn cc-chip em' + (s.on ? ' on' : '') + '" data-cc="rehunt-on" data-slot="' + n + '">ON</button>' +
      '<button type="button" class="cc-btn cc-chip' + (!s.on ? ' off-sel' : '') + '" data-cc="rehunt-off" data-slot="' + n + '">OFF</button>' +
      zones.map(z => '<button type="button" class="cc-btn cc-chip' + (String(s.zone) === String(z) ? ' on' : '') + '" data-cc="rehunt-zone" data-slot="' + n + '" data-zone="' + z + '">' + (ZSHORT[z] || CMD.zoneMarkName(z)) + '</button>').join('');
    return '<div class="cc-subrow"><span class="cc-t2">' + n + '번 ' + CMD.LABELS.rehuntSlot[n] + '</span><div class="cc-chips">' + chips + '</div></div>';
  }).join('');
  return '<div class="cc-grp col" title="기본 안전: 사망 시 AUTO OFF · 1번 ON — 리더 부활 후 HP 회복·3초 뒤 1번 사냥터 복귀 + AUTO ON · 2번 ON — 동료가 쓰러지면 대기석 1순위 자동 재출격 · 3번 ON — 빈 파티원 자리 대기석 1순위 자동 투입">' +
    '<span class="cc-t">자동 재사냥</span>' + rows + '</div>';
}
function ccOnboardHtml() {   /* 첫 출발 세팅 — 새 게임 시작 시 지휘 창 1회 자동 오픈 (#32069) · v5.6.6 태그 칩 한 줄 */
  const o = CMD.state().onboard;
  const line = (function () { try { const ids = mainPartyIds(), L = compById('karina'); const b = CMD.basisInfo(undefined, L ? L.lv : 1, ids[1] ? (compById(ids[1]) || {}).lv : null, { risk: o.risk || 'balanced', traitKey: L ? L.trait : '' }); return b.line; } catch (e) { return ''; } })();
  return '<div class="cc-onboard">' +
    '<span class="cc-t">첫 출발 세팅</span>' +
    '<div class="cc-chips">' +
      '<button type="button" class="cc-btn cc-chip' + (!o.rehunt ? ' off-sel' : '') + '" data-cc="ob" data-ob="rehunt" data-val="0">OFF · 안전</button>' +
      '<button type="button" class="cc-btn cc-chip em' + (o.rehunt ? ' on' : '') + '" data-cc="ob" data-ob="rehunt" data-val="1">ON · 자동 복귀</button>' +
      ['auto', 'island', 'catacomb'].map(z => '<button type="button" class="cc-btn cc-chip' + (String(o.zone) === z ? ' on' : '') + '" data-cc="ob" data-ob="zone" data-val="' + z + '">' + (z === 'auto' ? '자동·권장' : CMD.zoneMarkName(z)) + '</button>').join('') +
      '<button type="button" class="cc-btn cc-chip gold on" data-cc="ob-apply">적용 · 출발</button>' +
    '</div>' +
    '<p class="cc-basis">' + escHtml(line) + '</p></div>';
}
function renderCommandPanel() {
  const el = document.getElementById('ccBody'); if (!el || !CMD || !save) return;
  const ids = mainPartyIds(), L = compById('karina');
  const basis = CMD.basisInfo(undefined, L ? L.lv : 1, ids[1] ? (compById(ids[1]) || {}).lv : null, { risk: 'balanced', traitKey: L ? L.trait : '' });
  let h = '';
  if (CMD.needsOnboard()) h += ccOnboardHtml();
  const left = [];
  left.push(ccRow('targetAssist', 'AUTO 타겟', '동료가 노리는 대상 (AUTO 버튼과 1:1 동기화) — 리더 점사: 내가 때리는 대상을 함께 칩니다 · 각자 사냥: 범위 안 가까운 적을 각자 노립니다'));
  left.push(ccRow('zoneLvBasis', '레벨 기준', basis.line));
  left.push(ccRow('partyFormation', '파티 범위', '좁은 범위 — 리더 곁 약 320px 집중 사냥 · 넓은 범위 — 약 560px 안 자유 각개격파'));
  left.push(ccRow('partyExpSplit', '경험치 분배', CMD.summary().partyExpSplitNote));
  const delegated = String(CMD.valueOf('zoneLvMargin')) === 'auto' && String(CMD.valueOf('zoneMinPotions')) === 'auto';
  left.push(ccGroup('성향 위임', '<button type="button" class="cc-btn cc-chip em' + (delegated ? ' on' : '') + '" data-cc="delegate-trait" title="리더 성향과 모험 성향에 따라 권장 레벨 여유와 상위 물약 기준을 자동으로 정합니다">[성향대로] 위임</button>', { title: '권장 레벨 · 상위 물약을 성향 판단에 맡깁니다 — 지시를 바꾸면 성향 반응 대사가 즉시 출력됩니다' }));
  left.push(ccRow('zoneLvMargin', '권장 레벨', '탐험 성향에 따른 권장 레벨 여유'));
  left.push(ccRow('zoneMinPotions', '상위 물약', '상위 물약 최소 보유 기준 (0 = 무관)'));
  left.push(ccRow('compDeath', '동료 사망', '마을 귀환 — 동료가 쓰러지면 마을로 돌아가 회복한 뒤 지정 사냥터로 다시 출발 · 혼자 사냥 — 리더 혼자 이 사냥터에서 계속 싸웁니다'));
  left.push(ccBoolRow('compRetreat', '동료 위험 귀환', '동료 HP 25% 이하 긴급 귀환'));
  left.push(ccBoolRow('potionRestock', '물약 자동 보급', '물약 떨어지면 복귀·구매'));
  const right = [];
  right.push(ccRehuntHtml());
  right.push(ccRow('potionHp', '물약 HP', '자동 복용 HP 임계값 (0% = OFF) — 동료는 HP 45% 이하 자동 복용'));
  right.push(ccRow('potionMp', '물약 MP', '자동 복용 MP 임계값 (0% = OFF)'));
  right.push(ccRow('returnHp', '자동 귀환 HP', '위험 시 자동 귀환 임계값'));
  right.push(ccRow('returnTrigger', '귀환 트리거', '귀환을 부르는 조건'));
  right.push(ccRow('retreatEngaged', '후퇴 조건', '몬스터가 N마리 붙으면 후퇴'));
  right.push(ccRow('invReturnFree', '가벼운 귀환', '가방 N칸 남으면 귀환'));
  right.push(ccRow('potionBuyCap', '구매 상한', '물약 자동 구매 상한'));
  h += '<div class="cc-cols"><div class="cc-col">' + left.join('') + '</div><div class="cc-col">' + right.join('') + '</div></div>';
  el.innerHTML = h;
}
'''
cut_rep('function ccBtn(kind, val, label, on) {', 'function onCcBodyClick(e) {', NEW_CC_JS)

# ═══════════════════════════════════════════════════════════════════
# 8. 검증 API — v566 · weaponProbe · summonSpoilerInfo · pullLayoutInfo · commandPanelInfo · debugPull10
# ═══════════════════════════════════════════════════════════════════
V566_API = r'''  /* ═══ v5.6.6 검증 API — Tripo 3D 무기 6종 GLB · 알 스포 방지 · 5×2 카드 · 지휘 태그 칩 ═══ */
  A.v566 = () => {
    const emojiCount = (t) => ((t || '').match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu) || []).length;
    return {
      version: 'v5.6.6', title: document.title,
      badge: (document.querySelector('.hud-chip .hud-badge') || {}).textContent || null,
      kicker: (Array.from(document.querySelectorAll('.sheet-kicker')).map(e => e.textContent || '').find(t => /v\d\.\d/.test(t)) || null),
      vw: innerWidth, vh: innerHeight,
      errN: (window.__errors || []).length, errs: (window.__errors || []).slice(-8), loopErrN: state.loopErrN || 0,
      emojiBody: emojiCount(document.body.innerText || ''),
      saveKeys: (() => { try { return Object.keys(localStorage); } catch (e) { return []; } })(),
      weaponGlb: Object.keys(WEAPON_GLB).map(k => ({ asset: k, url: WEAPON_GLB[k].url, bytes: WEAPON_GLB[k].bytes, tris: WEAPON_GLB[k].tris, scale: WEAPON_GLB[k].scale, grip: WEAPON_GLB[k].grip.slice(), loaded: !!WEAPON_TEMPLATES[k], failed: weaponState.failed[k] || null })),
      weaponKinds: Object.keys(JOB_WEAPON).reduce((a, k) => { a[k] = { kind: JOB_WEAPON[k], asset: WEAPON_KIND_ASSET[JOB_WEAPON[k]] || null, label: JOB_WEAPON_LABEL[JOB_WEAPON[k]] || null }; return a; }, {}),
      pending: WEAPON_PENDING.length
    };
  };
  A.weaponProbe = (key) => {
    try {
      const k = key || state.galleryChar || 'karina';
      if (!MODELS[k]) return { error: 'unknown key ' + k };
      if (state.view !== 'closeup') { try { setView('closeup'); } catch (e) {} }
      state.galleryChar = k; try { refreshGalleryUI(); } catch (e) {}
      let gu = (k === 'karina') ? karinaUnit : (galleryUnits[k] || null);
      if (!gu) { try { getGalleryUnit(); } catch (e) {} gu = (k === 'karina') ? karinaUnit : (galleryUnits[k] || null); }
      if (!gu || !gu.rig) return { key: k, kind: jobWeaponOf(k), asset: WEAPON_KIND_ASSET[jobWeaponOf(k)] || null, loaded: !!state.loaded[k], rig: false };
      const rig = gu.rig;
      const ws = (rig.weapons || (rig.root && rig.root.userData && rig.root.userData._jobWeapons) || []);
      const out = ws.map(w => {
        const holder = w.mesh; const inner = holder && holder.children ? holder.children[0] : null;
        const box = holder ? new THREE.Box3().setFromObject(holder) : null; const sz = box ? box.getSize(new THREE.Vector3()) : null;
        let meshes = 0, tris = 0; const meshNames = [];
        try { holder && holder.traverse(o => { if (o.isMesh) { meshes++; meshNames.push(o.name); if (o.geometry && o.geometry.index) tris += o.geometry.index.count / 3; else if (o.geometry && o.geometry.attributes && o.geometry.attributes.position) tris += o.geometry.attributes.position.count / 3; } }); } catch (e) {}
        return { kind: w.kind, asset: w.asset || null, label: w.label, bone: w.bone, source: w.source || null, ready: !!w.ready, filled: !!(holder && holder.userData && holder.userData.filled), holderAsset: holder && holder.userData ? (holder.userData.asset || null) : null, hasGlbChild: !!(inner && inner.name && inner.name.indexOf('weapon_glb_') === 0), meshNames: meshNames, meshes: meshes, tris: Math.round(tris), size: sz ? [+sz.x.toFixed(3), +sz.y.toFixed(3), +sz.z.toFixed(3)] : null, socketVisible: !!(w.socket && w.socket.visible) };
      });
      const procLeft = [];
      try { gu.root && gu.root.traverse(o => { if (o.name && (/^part_job_(dagger|bow|staff|spear)$|^part_garent_sword$/.test(o.name))) procLeft.push(o.name); }); } catch (e) {}
      try { rig.root && rig.root.traverse(o => { if (o.name && /^part_sword_|^part_job_(dagger|bow|staff|spear)$|^part_garent_sword$/.test(o.name)) procLeft.push(o.name); }); } catch (e) {}
      return { key: k, kind: jobWeaponOf(k), asset: WEAPON_KIND_ASSET[jobWeaponOf(k)] || null, label: JOB_WEAPON_LABEL[jobWeaponOf(k)] || null, rigBones: rig.info ? Object.keys(rig.info.bones).length : 0, count: ws.length, weapons: out, procLeft: procLeft, hasNative: k === 'seiren', rootUD: Object.keys(rig.root.userData || {}), tplUD: (RIG_TEMPLATES[k] && RIG_TEMPLATES[k].root && Object.keys(RIG_TEMPLATES[k].root.userData || {})) || null, hasRH: !!(rig.info.bones && rig.info.bones.RightHand), sameRoot: rig.root === (RIG_TEMPLATES[k] && RIG_TEMPLATES[k].root), rootName: rig.root && rig.root.name, rootType: rig.root && rig.root.type, isKarinaUnit: gu === karinaUnit, rootChildren: rig.root && rig.root.children ? rig.root.children.length : -1, tplUDkeys: (RIG_TEMPLATES[k] && RIG_TEMPLATES[k].root && RIG_TEMPLATES[k].root.userData ? Object.keys(RIG_TEMPLATES[k].root.userData) : null) };
    } catch (e) { return { error: String(e && e.message || e) }; }
  };
  A.summonSpoilerInfo = () => {
    const el = document.getElementById('summonCine');
    const g = document.getElementById('scGrade'); const gn = document.getElementById('scGradeName'); const gs = document.getElementById('scGradeSub');
    const cs = g ? getComputedStyle(g) : null;
    const v = document.getElementById('summonVideo');
    const rect = g ? g.getBoundingClientRect() : null;
    return { active: summonCine.active, phase: summonCine.phase, stage: !!(el && el.classList.contains('stage')), hidden: !!(el && el.hidden),
      gradeDisplay: cs ? cs.display : null, gradeVisible: !!(cs && cs.display !== 'none' && rect && rect.width > 0 && rect.height > 0),
      gradeOpacity: cs ? cs.opacity : null, gradeText: gn ? gn.textContent : null, subText: gs ? gs.textContent : null,
      videoDisplay: v ? getComputedStyle(v).display : null, videoPlaying: !!(v && !v.paused), videoTime: v ? +v.currentTime.toFixed(2) : null };
  };
  A.pullLayoutInfo = () => {
    const body = document.getElementById('sheetBody'); const pr = document.getElementById('pullResult');
    if (!pr) return { exists: false };
    const cards = Array.from(pr.querySelectorAll('.card.pc'));
    const cols = getComputedStyle(pr).gridTemplateColumns.split(' ').filter(Boolean).length;
    const rects = cards.map(c => { const r = c.getBoundingClientRect(); return { w: +r.width.toFixed(1), h: +r.height.toFixed(1), x: +r.x.toFixed(1), y: +r.y.toFixed(1), bottom: +r.bottom.toFixed(1), right: +r.right.toFixed(1) }; });
    const firstImg = cards.length ? cards[0].querySelector('img.pc-shot') : null;
    const ics = firstImg ? getComputedStyle(firstImg) : null;
    const bodyRect = body ? body.getBoundingClientRect() : null;
    const rows = rects.length ? new Set(rects.map(r => Math.round(r.y))).size : 0;
    const perRow = rects.length ? new Set(rects.map(r => Math.round(r.x))).size : 0;
    const sh = document.querySelector('#sheetModal .sheet'); const shr = sh ? sh.getBoundingClientRect() : null;
    return { exists: true, multi: pr.classList.contains('multi'), n: cards.length, cols: cols, rows: rows, perRow: perRow,
      cardRects: rects, firstCard: rects[0] || null,
      aspect: rects.length && rects[0].h ? +(rects[0].w / rects[0].h).toFixed(3) : null,
      img: firstImg ? { tag: 'IMG', src: firstImg.getAttribute('src'), objectFit: ics.objectFit, objectPosition: ics.objectPosition, naturalW: firstImg.naturalWidth, naturalH: firstImg.naturalHeight } : null,
      gridInl: pr.style.gridTemplateColumns || null,
      sheet: shr ? { x: +shr.x.toFixed(1), y: +shr.y.toFixed(1), w: +shr.width.toFixed(1), h: +shr.height.toFixed(1), bottom: +(shr.y + shr.height).toFixed(1) } : null,
      body: body ? { clientH: body.clientHeight, scrollH: body.scrollHeight, scrollTop: body.scrollTop, clientW: body.clientWidth, scrollW: body.scrollWidth, top: +bodyRect.top.toFixed(1), bottom: +bodyRect.bottom.toFixed(1) } : null,
      noScroll: body ? (body.scrollHeight <= body.clientHeight + 1) : null,
      allInsideBody: body && rects.length ? rects.every(r => r.bottom <= bodyRect.bottom + 1 && r.right <= bodyRect.right + 1 && r.x >= bodyRect.x - 1 && r.y >= bodyRect.top - 1) : null,
      allOnScreen: rects.length ? rects.every(r => r.bottom <= innerHeight + 1 && r.right <= innerWidth + 1 && r.x >= 0 && r.y >= 0) : null };
  };
  A.commandPanelInfo = () => {
    const m = document.getElementById('ccModal'); const b = document.getElementById('ccBody'); const sh = m ? m.querySelector('.cc-sheet') : null;
    if (!m || !b || !sh) return null;
    const gr = sh.getBoundingClientRect(); const br = b.getBoundingClientRect();
    const chips = Array.from(b.querySelectorAll('.cc-chip'));
    const onChips = chips.filter(c => c.classList.contains('on'));
    const offSel = chips.filter(c => c.classList.contains('off-sel'));
    const sample = (arr) => arr.slice(0, 3).map(c => { const cs = getComputedStyle(c); const be = getComputedStyle(c, '::before'); return { text: c.textContent.trim(), cls: c.className, border: cs.borderColor, bg: cs.backgroundImage !== 'none' ? cs.backgroundImage.slice(0, 70) : cs.backgroundColor, shadow: cs.boxShadow.slice(0, 90), dotBg: be.backgroundColor, dotShadow: be.boxShadow.slice(0, 70), dotW: be.width, color: cs.color }; });
    const colsEl = b.querySelector('.cc-cols');
    return { open: !m.hidden, sheet: { w: +gr.width.toFixed(1), h: +gr.height.toFixed(1), x: +gr.x.toFixed(1), y: +gr.y.toFixed(1) },
      body: { clientH: b.clientHeight, scrollH: b.scrollHeight, scrollTop: b.scrollTop, clientW: b.clientWidth, scrollW: b.scrollWidth, noScrollY: b.scrollHeight <= b.clientHeight + 1, noScrollX: b.scrollWidth <= b.clientWidth + 1 },
      cols: colsEl ? getComputedStyle(colsEl).gridTemplateColumns.split(' ').filter(Boolean).length : 0,
      groups: b.querySelectorAll('.cc-grp').length, chips: chips.length, on: onChips.length, offSel: offSel.length, btnCount: b.querySelectorAll('.cc-btn').length,
      onGold: onChips.filter(c => c.classList.contains('on') && !c.classList.contains('em') && !c.classList.contains('gold')).length, onEmerald: onChips.filter(c => c.classList.contains('on') && c.classList.contains('em')).length,
      onSample: sample(onChips), onEmSample: sample(onChips.filter(c => c.classList.contains('em'))), offSample: sample(chips.filter(c => !c.classList.contains('on') && !c.classList.contains('off-sel')).slice(0, 3)), offSelSample: sample(offSel),
      onByKind: (() => { const o = {}; b.querySelectorAll('[data-kind].on').forEach(c => { const k = c.getAttribute('data-kind'); o[k] = (o[k] || 0) + 1; }); return o; })(),
      delegate: !!b.querySelector('[data-cc="delegate-trait"]'), onboard: !!b.querySelector('[data-cc="ob-apply"]'),
      subCount: b.querySelectorAll('.cc-sub,.cc-sec').length,
      text: b.innerText.slice(0, 400),
      allInsideScreen: br.top >= -1 && br.bottom <= innerHeight + 1 && br.right <= innerWidth + 1 && br.x >= -1 };
  };
  A.debugPull10 = (grades) => {
    const gs = (grades && grades.length ? grades : ['common', 'common', 'common', 'common', 'uncommon', 'uncommon', 'rare', 'rare', 'epic', 'legend']);
    const list = gs.map(g => { const c = buildCompanion({ grade: g }); c._placed = false; save.owned.push(c); return c; });
    list.sort((a, b) => ((GRADES[b.grade] || {}).rank || 0) - ((GRADES[a.grade] || {}).rank || 0));
    state.lastPull = list; state.lastPullTier = state.summonTier || 'normal'; saveNow();
    if (state.sheet === 'summon') renderSheet();
    return { n: list.length, keys: list.map(c => c.key), grades: list.map(c => c.grade), names: list.map(c => c.name) };
  };
  A.debugSummonCineList = (spec) => {
    const list = (spec || [['epic', 'garent'], ['hidden', 'sword_saint_v4'], ['legend', 'kaien'], ['epic', 'jade'], ['uncommon', 'magic03_m'], ['uncommon', 'magic05_m_mage'], ['epic', 'morgana'], ['rare', 'lancer_rare_m'], ['common', 'assassin_common_f'], ['common', 'normal01_m']]).map(p => { const c = buildCompanion({ grade: p[0], key: p[1] }); c._placed = false; save.owned.push(c); return c; });
    list.sort((a, b) => ((GRADES[b.grade] || {}).rank || 0) - ((GRADES[a.grade] || {}).rank || 0));
    const best = list[0]; saveNow(); state.lastPull = list; state.lastPullTier = state.summonTier || 'normal';
    startSummonCine(best, list);
    return { count: list.length, keys: list.map(c => c.key), grades: list.map(c => c.grade), best: best.name, grade: best.grade, stageDur: summonCine.stageDur };
  };
  A.debugPull1 = (grade, key) => {
    const c = buildCompanion({ grade: grade || 'epic', key: key || undefined }); c._placed = false; save.owned.push(c);
    state.lastPull = [c]; state.lastPullTier = state.summonTier || 'normal'; saveNow();
    if (state.sheet === 'summon') renderSheet();
    return { n: 1, key: c.key, grade: c.grade, name: c.name };
  };
'''
rep('  A.jobWeaponInfo = (key) => {', V566_API + '  A.jobWeaponInfo = (key) => {')

io.open(DST, 'w', encoding='utf-8').write(s)
print('patched OK — replacements:', n_rep, 'bytes:', len(s.encode('utf-8')))
