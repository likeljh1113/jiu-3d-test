#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.45 패치 A — 버전·캐시버스트 + 2977 highway 마스크 ver + 속사 v2 캐시버스트 + 히든 4호 성녀 「세아」 3D 선등록(부유 금장 성서 별도 3D)."""
import io, os, json

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:160]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# ── 1) 버전 · 캐시버스트 ────────────────────────────────────────────────────
rep('title', '<title>《JIU ONLINE》 3D · v5.6.44 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.45 · 태초의 섬</title>')
rep('badge', '<span class="hud-badge">3D · v5.6.44</span>', '<span class="hud-badge">3D · v5.6.45</span>')
rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.44</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.45</div>')
rep('doctitle', "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.44 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.44 · ' + label)",
    "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.45 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.45 · ' + label)")
n_v = s.count('?v=5644'); s = s.replace('?v=5644', '?v=5645'); LOG.append(f'?v=5644->5645 x{n_v}')

# ── 2) 2977: highway(1.5 관문길 v4) 마스크 버전 5645 ────────────────────────
rep('mask.highway',
    "  highway:    { dir: 'assets/maps/gateway_v4/', meta: 'mask_meta.json', ver: '5643', w: 4224, h: 2376 },   // v5.6.21: 1.5 관문길 v4 (서단 대교 앞 난간 X-ray 교정)",
    "  highway:    { dir: 'assets/maps/gateway_v4/', meta: 'mask_meta.json', ver: '5645', w: 4224, h: 2376 },   /* v5.6.45 (2977): 남부 초원 개울 tile_r8_c4·r9c4 리터칭 + walkable/shade ROI(새 물줄기·물가 walk=0 · 메워진 쐐기 walk=255) */   // v5.6.21: 1.5 관문길 v4 (서단 대교 앞 난간 X-ray 교정)")

# ── 3) 궁수 일반 「속사」 v2 — 플립북 교체 + 캐시버스트 ?v=5645 ──────────────
rep('rapid.art',
    "      if (_sk.sheet) V5630_ART['v5631_' + _sk.id] = { url: 'assets/vfx/' + _sk.sheet, anchors: new Array(16).fill(0.80) };",
    "      if (_sk.sheet) V5630_ART['v5631_' + _sk.id] = { url: 'assets/vfx/' + _sk.sheet + (_sk.id === 'rapid_shot' ? '?v=5645' : ''), anchors: new Array(16).fill(0.80) };   /* v5.6.45: 궁수 일반 「속사」 v2 교체(4연발 스트림 · 24fps) — 캐시버스트 ?v=5645 */")

# ── 4) 히든 4호 성녀 「세아」 3D 선등록 (가챠·밸런스 무변경) ────────────────
# 4-1) MODELS 등록 — seiren 줄 바로 뒤에 sea 줄 삽입
seiren_line = "  seiren:     { key: 'seiren',     label: '세이렌',       short: '세이렌',  sex: 'f', grade: 'hidden',   cm: 171,   base: 1.069, nativeH: 0.981, halfW: 0.258, rigged: true,  eager: false, url: 'assets/seiren_h35_opt.glb?v=5632',     bytes: 1103384, tris: 19080 },   // v5.6.23: 맨손 A포즈 신규 GLB 교체 (실측 nativeH 0.981 · halfW 0.258 · 65본) + dagger_opt.glb 2자루 역수 부착\n"
sea_line = "  sea:        { key: 'sea',        label: '세아',         short: '세아',       sex: 'f', grade: 'hidden',   cm: 171,   base: 1.0688, nativeH: 0.9805, halfW: 0.1876, rigged: true,  eager: false, url: 'assets/sea_h35_opt.glb?v=5645',        bytes: 1002848, tris: 19506 },   /* v5.6.45: 🕊️ 히든 4호 성녀 「세아」 3D 선등록 — Tripo H3.5 20k + Mixamo 65본 · 171cm(1.0688×) · bbox 0.375×0.981×0.339 m · 등장식 0% · 부유 금장 성서 별도 3D(0 크레딧) · 가챠 미연결 */\n"
rep('models.sea', seiren_line, seiren_line + sea_line)

# 4-2) MODEL_KEYS · RIGGED_KEYS · NAMED_MODEL_KEYS · MOTION_CLASS · BASE_DELAY · ATTACK_RANGE · SKILL_NAME
rep('modelkeys.sea',
    "  'skeleton', 'skeleton_soldier', 'zombie', 'ghoul', 'morgas_boss', 'sword_saint_v4',\n  'magic05_m_mage'",
    "  'skeleton', 'skeleton_soldier', 'zombie', 'ghoul', 'morgas_boss', 'sword_saint_v4', 'sea',\n  'magic05_m_mage'")
rep('riggedkeys.sea',
    "'seiren', 'sword_saint_v4', 'rare01_m_lord'",
    "'seiren', 'sword_saint_v4', 'sea', 'rare01_m_lord'")
rep('namedkeys.sea',
    "const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana', 'kartoon', 'selene', 'morgas', 'arin', 'abyssal_ogre_king'];   /* v5.6.36: 심연 오우거 약탈왕 영웅 편입 */",
    "const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana', 'kartoon', 'selene', 'morgas', 'arin', 'abyssal_ogre_king', 'sea'];   /* v5.6.45: 세아(히든 · 원본 색조 유지 · 가챠 미연결) */   /* v5.6.36: 심연 오우거 약탈왕 영웅 편입 */")
rep('motion.sea', "arin: 'mage', irin: 'mage',", "arin: 'mage', irin: 'mage', sea: 'mage',")
rep('delay.sea', "arin: 1.66, irin: 1.66 };", "arin: 1.66, irin: 1.66, sea: 1.77 };")
rep('range.sea', "arin: 2.00, irin: 2.00 };", "arin: 2.00, irin: 2.00, sea: 2.00 };")
rep('skillname.sea', "arin: '차원 균열', irin: '차원 균열' };", "arin: '차원 균열', irin: '차원 균열', sea: '성서의 찬가' };   /* v5.6.45: 세아 선등록 — 정식 고유 스킬 연동은 후속 */")

# 4-3) buildCompanion hidden 분기 — 「명시적 key='sea'」 만 허용(랜덤 hidden 추첨은 기존 세이렌/검성 50:50 그대로 = 확률 훼손 0)
old_hidden = """  if (grade === 'hidden') {
    // 히든 = 고유 네임드 2인 — [세이렌](여 · 171cm) / [검성 v4](남 · 186cm)
    let hk = (opts.key === 'seiren' || opts.key === 'sword_saint_v4') ? opts.key : null;
    if (!hk && opts.name === '세이렌') hk = 'seiren';
    if (!hk && opts.name === '검성') hk = 'sword_saint_v4';
    if (!hk) hk = Math.random() < 0.5 ? 'seiren' : 'sword_saint_v4';
    if (hk === 'sword_saint_v4') { sex = 'm'; name = opts.name || '검성'; key = 'sword_saint_v4'; cm = 186; }
    else { sex = 'f'; name = opts.name || '세이렌'; key = 'seiren'; cm = 171; }
    race = opts.race || '인간';
  } else if (grade === 'epic' || grade === 'legend') {"""
new_hidden = """  if (grade === 'hidden') {
    // 히든 = 고유 네임드 2인 — [세이렌](여 · 171cm) / [검성 v4](남 · 186cm) + v5.6.45 선등록 「세아」(명시적 key/name 일 때만 · 랜덤 추첨 제외)
    let hk = (opts.key === 'seiren' || opts.key === 'sword_saint_v4' || opts.key === 'sea') ? opts.key : null;
    if (!hk && opts.name === '세이렌') hk = 'seiren';
    if (!hk && opts.name === '검성') hk = 'sword_saint_v4';
    if (!hk && opts.name === '세아') hk = 'sea';
    if (!hk) hk = Math.random() < 0.5 ? 'seiren' : 'sword_saint_v4';
    if (hk === 'sword_saint_v4') { sex = 'm'; name = opts.name || '검성'; key = 'sword_saint_v4'; cm = 186; }
    else if (hk === 'sea') { sex = 'f'; name = opts.name || '세아'; key = 'sea'; cm = 171; }
    else { sex = 'f'; name = opts.name || '세이렌'; key = 'seiren'; cm = 171; }
    race = opts.race || '인간';
  } else if (grade === 'epic' || grade === 'legend') {"""
rep('buildCompanion.sea', old_hidden, new_hidden)

# 4-4) HD 감상 스킵(sea HD 텍스처 없음 → 404 0)
rep('hdskip.sea',
    "const HD_SKIP_KEYS = { arin: 1, irin: 1, abyssal_ogre_king: 1, lulu_v5: 1 };",
    "const HD_SKIP_KEYS = { arin: 1, irin: 1, abyssal_ogre_king: 1, lulu_v5: 1, sea: 1 };")

# 4-5) 3D 감상 갤러리 칩 + 카드 설명 (캐릭터 도감/레지스트리 등록)
rep('gallery.chip',
    '        <button type="button" class="chip" data-char="sword_saint_v4">검성</button>',
    '        <button type="button" class="chip" data-char="sword_saint_v4">검성</button>\n        <button type="button" class="chip" data-char="sea">세아</button>')
rep('gallery.arialabel', 'aria-label="캐릭터 갤러리 45종 선택"', 'aria-label="캐릭터 갤러리 46종 선택"')
rep('gallery.card.line',
    "  else if (k === 'seiren') html = '<b>세이렌</b> · 히든 · 171cm · 1.069× · 이상적인 키 (STR+1·INT+1) · 검은 연기 + 금빛 불똥';",
    "  else if (k === 'seiren') html = '<b>세이렌</b> · 히든 · 171cm · 1.069× · 이상적인 키 (STR+1·INT+1) · 검은 연기 + 금빛 불똥';\n  else if (k === 'sea') html = '<b>세아</b> · 히든 · 성녀 (마법사 계열) · 171cm · 1.069× · 등장식 0% · 부유 금장 성서 별도 3D(0 크레딧) · 가챠 미연결';")

# 4-6) makeVisualUnit — sea 리그에 부유 금장 성서 부착
rep('visual.book',
    "  const vo = { root, inner, body, slash, ao, rig };\n  if (rig && rig.flag) vo.flag = rig.flag;",
    "  /* v5.6.45: 히든 4호 성녀 「세아」 — 0 크레딧 부유 금장 성서 별도 3D 오브젝트 (mixamorig:LeftHand 소켓 + 오프셋 +0.006/+0.083/+0.020 m) */\n  if (kind === 'sea' && rig) { try { if (typeof v5645AttachHolyBook === 'function') v5645AttachHolyBook(rig); } catch (eSB) {} }\n  const vo = { root, inner, body, slash, ao, rig };\n  if (rig && rig.flag) vo.flag = rig.flag;")

# 4-7) 부유 금장 성서(세아) 절차적 3D 오브젝트 + 북 애니메이션 — attachJobWeapon 앞에 삽입
BOOK_JS = r'''/* ═════════════ v5.6.45 — 히든 4호 성녀 「세아」 0 크레딧 부유 금장 성서 (별도 3D 오브젝트) ═════════════
   · docs/book_object_note.md 실측: 부착 기준 mixamorig:LeftHand · 손바닥 기준 오프셋 (+0.006, +0.083, +0.020 m) · 책 0.17 × 0.11 × 0.03 m
   · 본체 GLB(sea_h35_opt.glb)에 책 메시 0 → 절차적 3D 오브젝트(금장 표지·아이보리 페이지·성광 스프라이트·성광 파티클)를
     v561BoneSocket 으로 LeftHand 본에 부착(손이 움직이면 그대로 따라감). 새 텍스처 파일 0 · 크레딧 0. */
const V5645_BOOK = { bone: 'LeftHand', offset: [0.006, 0.083, 0.020], w: 0.17, h: 0.11, thick: 0.030, tiltX: 0.62, motes: 12 };
let _v5645BookMats = null, _v5645BookGlowTex = null, _v5645BookDotTex = null;
function v5645BookMats() {
  if (_v5645BookMats) return _v5645BookMats;
  _v5645BookMats = {
    gold: new THREE.MeshStandardMaterial({ color: 0xd9bd82, metalness: 0.92, roughness: 0.26, emissive: 0x6b5326, emissiveIntensity: 0.55, name: 'part_sea_book_gold' }),
    goldEdge: new THREE.MeshStandardMaterial({ color: 0xf0dca8, metalness: 0.95, roughness: 0.22, emissive: 0x8a6d33, emissiveIntensity: 0.85, name: 'part_sea_book_edge' }),
    page: new THREE.MeshStandardMaterial({ color: 0xf7f5ec, metalness: 0.05, roughness: 0.58, emissive: 0xe6edf4, emissiveIntensity: 0.72, name: 'part_sea_book_page' }),
  };
  return _v5645BookMats;
}
function v5645AttachHolyBook(rig) {
  try {
    if (!rig || !rig.info || !rig.info.bones || !rig.root) return null;
    if (rig.holyBook) return rig.holyBook;
    const b = rig.info.bones[V5645_BOOK.bone];
    if (!b) return null;
    rig.root.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(rig.root.matrixWorld).invert();
    const Wb = new THREE.Matrix4().copy(inv).multiply(b.matrixWorld);
    const hp = new THREE.Vector3().setFromMatrixPosition(Wb);
    const o = V5645_BOOK.offset;
    /* 소켓 위치 = LeftHand 본 위치(root 공간) + 손바닥 기준 오프셋 (+0.006, +0.083, +0.020 m) */
    const socket = v561BoneSocket(rig, V5645_BOOK.bone, [hp.x + o[0], hp.y + o[1], hp.z + o[2]], new THREE.Quaternion());
    if (!socket) return null;
    socket.name = 'part_sea_book_socket';
    const M = v5645BookMats();
    const g = new THREE.Group(); g.name = 'part_sea_holy_book';
    const W = V5645_BOOK.w, H = V5645_BOOK.h, TH = V5645_BOOK.thick;
    const halfW = (W - 0.008) / 2;      /* 0.081 m — 좌우 페이지 폭 */
    const pageT = 0.008, coverT = 0.0045;
    /* 펼친 책 — 좌우 페이지가 책등을 축으로 살짝 V자, 페이지가 +Y(위)를 향한 뒤 tiltX 로 앞쪽(+Z)으로 기울어 부유 */
    for (const side of [-1, 1]) {
      const half = new THREE.Group(); half.position.set(side * 0.004, 0, 0); half.rotation.z = -side * 0.085;
      const cover = new THREE.Mesh(new THREE.BoxGeometry(halfW + 0.008, coverT, H + 0.008), M.gold);
      cover.position.set(side * (halfW / 2 + 0.004), -0.001, 0); cover.castShadow = true; cover.name = 'part_sea_book_cover'; half.add(cover);
      const rim = new THREE.Mesh(new THREE.BoxGeometry(halfW + 0.0085, coverT * 0.55, 0.006), M.goldEdge);
      rim.position.set(side * (halfW / 2 + 0.004), 0.0005, (H + 0.008) / 2 - 0.002); rim.name = 'part_sea_book_rim'; half.add(rim);
      const pg = new THREE.Mesh(new THREE.BoxGeometry(halfW - 0.004, pageT, H - 0.006), M.page);
      pg.position.set(side * (halfW / 2 + 0.005), 0.004, 0); pg.name = 'part_sea_book_page'; half.add(pg);
      g.add(half);
    }
    const spine = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, H + 0.006, 8), M.goldEdge);
    spine.rotation.x = Math.PI / 2; spine.position.y = 0.0015; spine.name = 'part_sea_book_spine'; g.add(spine);
    /* 페이지 위 금장 십자 문양 (얇은 띠 2개) */
    const cv = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.0016, 0.046), M.goldEdge); cv.position.set(0, 0.0088, 0.006); cv.name = 'part_sea_book_cross_v'; g.add(cv);
    const ch = new THREE.Mesh(new THREE.BoxGeometry(0.030, 0.0016, 0.012), M.goldEdge); ch.position.set(0, 0.0089, -0.004); ch.name = 'part_sea_book_cross_h'; g.add(ch);
    /* 성광 — 진주 화이트 코어 + 옅은 샴페인 골드 글로우 (가산광 스프라이트 2장 · makeSoftGlowTex 재사용) */
    let halo = null, core = null;
    try { if (!_v5645BookGlowTex) _v5645BookGlowTex = makeSoftGlowTex(); } catch (eG) { _v5645BookGlowTex = null; }
    if (_v5645BookGlowTex) {
      halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: _v5645BookGlowTex, color: 0xf1e4c4, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending }));
      halo.scale.set(0.40, 0.40, 1); halo.position.set(0, 0.02, 0); halo.name = 'part_sea_book_halo'; g.add(halo);
      core = new THREE.Sprite(new THREE.SpriteMaterial({ map: _v5645BookGlowTex, color: 0xfdfbf4, transparent: true, opacity: 0.72, depthWrite: false, blending: THREE.AdditiveBlending }));
      core.scale.set(0.20, 0.20, 1); core.position.set(0, 0.025, 0); core.name = 'part_sea_book_core'; g.add(core);
    }
    /* 성광 파티클 — 진주 화이트 + 옅은 샴페인 골드 불티 12개가 책 주위를 천천히 맴돎 */
    const N = V5645_BOOK.motes; const mpos = new Float32Array(N * 3); const seeds = [];
    for (let i = 0; i < N; i++) seeds.push({ a: (i / N) * Math.PI * 2 + Math.random() * 0.5, r: 0.055 + Math.random() * 0.075, ph: Math.random(), sp: 0.22 + Math.random() * 0.35, yo: (Math.random() - 0.5) * 0.10 });
    const mgeo = new THREE.BufferGeometry(); mgeo.setAttribute('position', new THREE.BufferAttribute(mpos, 3));
    try { if (!_v5645BookDotTex) _v5645BookDotTex = makeSoftDotTex(); } catch (eD) { _v5645BookDotTex = null; }
    const motes = new THREE.Points(mgeo, new THREE.PointsMaterial({ map: _v5645BookDotTex || null, color: 0xf6ead0, size: 0.020, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
    motes.frustumCulled = false; motes.name = 'part_sea_book_motes'; g.add(motes);
    g.rotation.x = V5645_BOOK.tiltX;
    socket.add(g);
    const book = { group: g, socket: socket, boneShort: V5645_BOOK.bone, boneName: String(b.name || ''), offset: o.slice(), size: { w: W, h: H, thick: TH }, tiltX: V5645_BOOK.tiltX, seeds: seeds, mpos: mpos, motes: motes, halo: halo, core: core, style: 'pearl-white + champagne-gold', credit: 0, parts: g.children.length, at: Date.now() };
    rig.holyBook = book;
    try { rig.root.userData = rig.root.userData || {}; rig.root.userData._holyBook = book; } catch (eU) {}
    return book;
  } catch (e) { return null; }
}
window.v5645AttachHolyBook = v5645AttachHolyBook;
'''
rep('book.attach', 'function attachJobWeapon(rig, key) {', BOOK_JS + 'function attachJobWeapon(rig, key) {')

# 4-8) 메인 루프 — 부유 성서 애니메이션 tick
rep('loop.tick',
    "  try { if (typeof window.v5644Tick === 'function') window.v5644Tick(rawDt, t); } catch (e44) { v56Err('v5644', e44); }   /* v5.6.44: 리콜·귀환주문서·여정바 */",
    "  try { if (typeof window.v5644Tick === 'function') window.v5644Tick(rawDt, t); } catch (e44) { v56Err('v5644', e44); }   /* v5.6.44: 리콜·귀환주문서·여정바 */\n  try { if (typeof window.v5645Tick === 'function') window.v5645Tick(rawDt, t); } catch (e45) { v56Err('v5645', e45); }   /* v5.6.45: 세아 부유 금장 성서 부유·성광 파티클 */")

# 4-9) v5.6.45 검증 API + tick (마지막 IIFE 앞에 삽입)
API_JS = r'''
/* ═════════════ v5.6.45 — 세아 부유 성서 tick + 검증 API (window.__JIU3D__.v5645) ═════════════ */
(function () {
  window.v5645Tick = function (dt, t) {
    try {
      const seen = [];
      const add = function (u) { if (u && u.rig && u.rig.holyBook && seen.indexOf(u.rig.holyBook) < 0) seen.push(u.rig.holyBook); };
      if (typeof karinaUnit !== 'undefined' && karinaUnit) add(karinaUnit);
      if (typeof partyUnits !== 'undefined' && partyUnits) for (let i = 0; i < partyUnits.length; i++) add(partyUnits[i]);
      if (typeof galleryUnits !== 'undefined' && galleryUnits) for (const k in galleryUnits) add(galleryUnits[k]);
      if (typeof townNpcs !== 'undefined' && townNpcs) for (let i = 0; i < townNpcs.length; i++) add(townNpcs[i]);
      if (state.summonUnits) for (let i = 0; i < state.summonUnits.length; i++) add(state.summonUnits[i]);
      const tm = (typeof t === 'number' ? t : performance.now() / 1000);
      for (let bi = 0; bi < seen.length; bi++) {
        const bk = seen[bi], tt = tm + bk.at * 0.001;
        /* 부유(상하) + 완만한 좌우 흔들림 + 페이지 기울기 미세 호흡 */
        bk.group.position.y = Math.sin(tt * 1.55) * 0.007;
        bk.group.rotation.z = Math.sin(tt * 0.85) * 0.05;
        bk.group.rotation.x = bk.tiltX + Math.sin(tt * 1.10) * 0.035;
        if (bk.halo) bk.halo.material.opacity = 0.48 + 0.14 * Math.sin(tt * 2.1);
        if (bk.core) bk.core.material.opacity = 0.66 + 0.16 * Math.sin(tt * 2.6 + 0.8);
        const arr = bk.mpos, sd = bk.seeds, N = sd.length;
        for (let i = 0; i < N; i++) {
          const s = sd[i], ph = (((tt * s.sp + s.ph) % 1) + 1) % 1, ang = s.a + tt * 0.55;
          arr[i * 3] = Math.cos(ang) * s.r * (0.75 + 0.35 * ph);
          arr[i * 3 + 1] = 0.02 + (ph - 0.5) * 0.16 + s.yo * 0.4;
          arr[i * 3 + 2] = Math.sin(ang) * s.r * (0.75 + 0.35 * ph);
        }
        if (bk.motes && bk.motes.geometry && bk.motes.geometry.attributes.position) bk.motes.geometry.attributes.position.needsUpdate = true;
      }
    } catch (e) {}
  };
  function v5645AttachApi() {
    try {
      const A = window.__JIU3D__; if (!A) return;
      A.v5645 = {
        version: 'v5.6.45',
        info: function () {
          const M = MODELS.sea || null;
          const rs = (typeof V5631_BY_ID !== 'undefined' && V5631_BY_ID.rapid_shot) || (V5631_SKILLS.find(function (x) { return x.id === 'rapid_shot'; }) || null);
          const T = V5630_TEX['v5631_rapid_shot'] || null;
          const art = V5630_ART['v5631_rapid_shot'] || null;
          return {
            title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
            kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
            errors: (window.__errors || []).length,
            maskVer: { highway: MASK_SRC.highway.ver, island: MASK_SRC.island.ver, bridge: MASK_SRC.bridge.ver },
            rapidShot: { id: 'rapid_shot', sheet: rs ? rs.sheet : null, artUrl: art ? art.url : null, busted: !!(art && /\?v=5645/.test(art.url)), texLoaded: !!(T && T.image && T.image.width), texW: T && T.image ? T.image.width : 0, texH: T && T.image ? T.image.height : 0, mp: rs ? rs.mp : null, cdSec: rs ? rs.cdSec : null, mult: rs ? rs.mult : null, jobs: rs ? rs.jobs : null },
            sea: M ? { present: true, key: M.key, label: M.label, grade: M.grade, sex: M.sex, cm: M.cm, base: M.base, nativeH: M.nativeH, halfW: M.halfW, bytes: M.bytes, tris: M.tris, url: M.url, rigged: M.rigged, inModelKeys: MODEL_KEYS.indexOf('sea') >= 0, inRiggedKeys: RIGGED_KEYS.indexOf('sea') >= 0, inNamedModelKeys: NAMED_MODEL_KEYS.indexOf('sea') >= 0, inGachaNamed: !!(NAMED_BY_KEY.sea), motion: MOTION_CLASS.sea || null, skillClass: v5631ClassOf({ key: 'sea' }), range: ATTACK_RANGE.sea, baseDelay: BASE_DELAY.sea, skillName: SKILL_NAME.sea || null, hdSkip: !!HD_SKIP_KEYS.sea, galleryChip: !!document.querySelector('#galleryChips .chip[data-char="sea"]'), galleryChipN: document.querySelectorAll('#galleryChips .chip').length, portrait: 'assets/portraits/sea.webp', jobWeapon: jobWeaponOf('sea') || null, loaded: !!state.loaded.sea } : { present: false },
            gacha: { hiddenProb: GRADES.hidden.prob, ratesNormal: (SUMMON_TICKETS.normal && SUMMON_TICKETS.normal.rates) ? Object.assign({}, SUMMON_TICKETS.normal.rates) : null, epicPool: (NAMED_DEFS.epic || []).map(function (d) { return d.key; }), legendPool: (NAMED_DEFS.legend || []).map(function (d) { return d.key; }), seaInNamedDefs: !!(NAMED_BY_KEY.sea) },
            book: { bone: V5645_BOOK.bone, offset: V5645_BOOK.offset.slice(), size: [V5645_BOOK.w, V5645_BOOK.h, V5645_BOOK.thick], tiltX: V5645_BOOK.tiltX, motes: V5645_BOOK.motes, style: 'pearl-white + champagne-gold', credit: 0 }
          };
        },
        /* 3D 감상에서 세아 로드 + 선택 */
        selectSea: function () {
          if (state.view !== 'closeup') { try { setView('closeup'); } catch (e) {} }
          state.galleryChar = 'sea';
          const done = function () { try { getGalleryUnit(); refreshGalleryUI(); } catch (e) {} return true; };
          if (state.loaded.sea) { done(); return Promise.resolve(this.book()); }
          return loadOne('sea').then(done).catch(function (e) { return { error: String(e && e.message || e) }; });
        },
        /* 실게임 테스트 스폰 — buildCompanion 명시적 key='sea' 경로 → 출격 편성 (로컬 검증 세이브 전용) */
        testSpawn: function () {
          try {
            const c = buildCompanion({ grade: 'hidden', key: 'sea' });
            c._placed = false; save.owned.push(c); recalcComp(c);
            if ((save.party || []).indexOf(c.id) < 0) save.party = [c.id];
            saveNow(); try { rebuildParty(false); } catch (e) {} updateHud();
            return { id: c.id, key: c.key, name: c.name, grade: c.grade, sex: c.sex, cm: c.cm, base: c.base, hpMax: c.hpMax, mpMax: c.mpMax, atk: c.atk, skillClass: v5631ClassOf(c), motion: motionClassOf(c.key), party: (save.party || []).slice() };
          } catch (e) { return { error: String(e && e.message || e) }; }
        },
        /* hidden 등급 랜덤 뽑기 분포 검증 — sea 0회 · 세이렌/검성 50:50 유지 (save.nextId 복원) */
        hiddenRolls: function (n) {
          n = Math.max(1, Math.min(2000, Number(n) || 200));
          const keep = save.nextId, keys = {};
          try { for (let i = 0; i < n; i++) { const c = buildCompanion({ grade: 'hidden' }); keys[c.key] = (keys[c.key] || 0) + 1; } } finally { save.nextId = keep; }
          return { n: n, keys: keys, seaCount: keys.sea || 0 };
        },
        /* 세아 유닛 + 부유 성서 부착 실측 (감상 유닛 우선 · 없으면 파티/리더) */
        book: function () {
          try {
            let u = null;
            if (typeof galleryUnits !== 'undefined' && galleryUnits.sea) u = galleryUnits.sea;
            if (!u && typeof partyUnits !== 'undefined') u = partyUnits.find(function (x) { return x.comp && x.comp.key === 'sea'; }) || null;
            if (!u && karinaUnit && karinaUnit.comp && karinaUnit.comp.key === 'sea') u = karinaUnit;
            if (!u) return { attached: false, unit: null };
            const bk = u.rig && u.rig.holyBook;
            if (!bk) return { attached: false, unitKind: u.kind, rig: !!u.rig };
            u.root.updateMatrixWorld(true);
            const gp = new THREE.Vector3(); bk.group.getWorldPosition(gp);
            const b = u.rig.info.bones[V5645_BOOK.bone];
            const hw = new THREE.Vector3(); if (b) b.getWorldPosition(hw);
            const ws = new THREE.Vector3(); u.root.getWorldScale(ws);
            return { attached: true, unitKind: u.kind, gallery: !!u.gallery, boneShort: bk.boneShort, boneName: bk.boneName, offset: bk.offset, size: bk.size, tiltX: bk.tiltX, parts: bk.parts, style: bk.style, credit: bk.credit, halo: !!bk.halo, core: !!bk.core, motes: bk.seeds.length, haloOpacity: bk.halo ? +bk.halo.material.opacity.toFixed(3) : null, bookWorld: [+gp.x.toFixed(4), +gp.y.toFixed(4), +gp.z.toFixed(4)], handWorld: b ? [+hw.x.toFixed(4), +hw.y.toFixed(4), +hw.z.toFixed(4)] : null, distHandToBook: b ? +hw.distanceTo(gp).toFixed(4) : null, worldScaleY: +ws.y.toFixed(4), socketParent: bk.socket && bk.socket.parent ? String(bk.socket.parent.name || '') : null };
          } catch (e) { return { error: String(e && e.message || e) }; }
        },
        loadSea: function () { return state.loaded.sea ? Promise.resolve(true) : loadOne('sea').then(function () { return true; }); }
      };
    } catch (e) { try { window.__errors && window.__errors.push('v5645api:' + (e && e.message)); } catch (e2) {} }
  }
  setTimeout(v5645AttachApi, 0);
  setTimeout(v5645AttachApi, 1200);
})();

'''
rep('api.v5645', "\n})();\n\nboot();\n})();\n</script>", "\n})();\n" + API_JS + "\nboot();\n})();\n</script>")

io.open(P, 'w', encoding='utf-8').write(s)
json.dump({'at': __import__('time').strftime('%Y-%m-%d %H:%M:%S'), 'log': LOG, 'bytes': len(s.encode('utf-8'))}, open(os.path.dirname(os.path.abspath(__file__)) + '/patch_v5645_a.json', 'w'), ensure_ascii=False, indent=1)
print('OK', len(LOG), 'edits; bytes', len(s.encode('utf-8')))
for l in LOG: print(' -', l)
