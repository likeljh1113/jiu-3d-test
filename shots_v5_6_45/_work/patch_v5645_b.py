#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.45 패치 B — 세아 부유 금장 성서 미관 개선(손바닥 중심 실측 + 페이지/금장 대비 + 테두리 + 성광 완화)."""
import io

P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = io.open(P, encoding='utf-8').read()
a = s.index('/* ═════════════ v5.6.45 — 히든 4호 성녀 「세아」 0 크레딧 부유 금장 성서')
b = s.index('window.v5645AttachHolyBook = v5645AttachHolyBook;\n') + len('window.v5645AttachHolyBook = v5645AttachHolyBook;\n')

NEW = r'''/* ═════════════ v5.6.45 — 히든 4호 성녀 「세아」 0 크레딧 부유 금장 성서 (별도 3D 오브젝트) ═════════════
   · docs/book_object_note.md 실측: 부착 기준 mixamorig:LeftHand · 손바닥 중심 기준 오프셋 (+0.006, +0.083, +0.020 m) · 책 0.17 × 0.11 × 0.03 m
   · 본체 GLB(sea_h35_opt.glb)에 책 메시 0 → 절차적 3D 오브젝트(금장 표지·아이보리 페이지·성광 스프라이트·성광 파티클)를
     v561BoneSocket 으로 LeftHand 본에 부착(손이 움직이면 그대로 따라감). 새 텍스처 파일 0 · 크레딧 0. */
const V5645_BOOK = { bone: 'LeftHand', palmBones: ['LeftHandIndex1', 'LeftHandMiddle1', 'LeftHandRing1', 'LeftHandPinky1', 'LeftHandThumb1'], offset: [0.006, 0.083, 0.020], w: 0.17, h: 0.11, thick: 0.030, tiltX: 0.72, motes: 12 };
let _v5645BookMats = null, _v5645BookGlowTex = null, _v5645BookDotTex = null;
function v5645BookMats() {
  if (_v5645BookMats) return _v5645BookMats;
  _v5645BookMats = {
    gold: new THREE.MeshStandardMaterial({ color: 0xb98f3c, metalness: 0.90, roughness: 0.32, emissive: 0x3b2a0c, emissiveIntensity: 0.38, name: 'part_sea_book_gold' }),
    goldEdge: new THREE.MeshStandardMaterial({ color: 0xf2d78a, metalness: 0.95, roughness: 0.24, emissive: 0x6b5218, emissiveIntensity: 0.62, name: 'part_sea_book_edge' }),
    page: new THREE.MeshStandardMaterial({ color: 0xf4f0e4, metalness: 0.04, roughness: 0.62, emissive: 0xc9d3db, emissiveIntensity: 0.40, name: 'part_sea_book_page' }),
  };
  return _v5645BookMats;
}
/* 손바닥 중심(root 공간 · 레스트 자세) = LeftHand* 손가락 1관절 5개 평균 (docs 실측 (0.150, 0.691, 0.129) m 근사) */
function v5645PalmCenter(rig, inv) {
  try {
    const names = V5645_BOOK.palmBones; const all = []; let sk = null;
    rig.root.traverse(function (o) { if (o.isSkinnedMesh && !sk) sk = o; if (o.isBone) all.push(o); });
    const byName = {};
    for (let i = 0; i < all.length; i++) byName[String(all[i].name || '').replace(/^mixamorig[:_]?/i, '')] = all[i];
    const acc = new THREE.Vector3(); let n = 0;
    for (let i = 0; i < names.length; i++) {
      const bn = byName[names[i]]; if (!bn) continue;
      const m = new THREE.Matrix4().copy(inv).multiply(bn.matrixWorld);
      acc.add(new THREE.Vector3().setFromMatrixPosition(m)); n++;
    }
    if (!n) return null;
    return acc.multiplyScalar(1 / n);
  } catch (e) { return null; }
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
    const palm = v5645PalmCenter(rig, inv) || hp.clone().add(new THREE.Vector3(0.014, 0.016, 0.043));
    const o = V5645_BOOK.offset;
    /* 소켓 위치 = 손바닥 중심(root 공간) + 오프셋 (+0.006 좌우 · +0.083 위 · +0.020 앞) */
    const posR = [palm.x + o[0], palm.y + o[1], palm.z + o[2]];
    const socket = v561BoneSocket(rig, V5645_BOOK.bone, posR, new THREE.Quaternion());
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
      const cover = new THREE.Mesh(new THREE.BoxGeometry(halfW + 0.010, coverT, H + 0.010), M.gold);
      cover.position.set(side * (halfW / 2 + 0.004), -0.001, 0); cover.castShadow = true; cover.name = 'part_sea_book_cover'; half.add(cover);
      const rim = new THREE.Mesh(new THREE.BoxGeometry(halfW + 0.0105, coverT * 0.55, 0.006), M.goldEdge);
      rim.position.set(side * (halfW / 2 + 0.004), 0.0005, (H + 0.010) / 2 - 0.002); rim.name = 'part_sea_book_rim'; half.add(rim);
      const pg = new THREE.Mesh(new THREE.BoxGeometry(halfW - 0.004, pageT, H - 0.006), M.page);
      pg.position.set(side * (halfW / 2 + 0.005), 0.004, 0); pg.name = 'part_sea_book_page'; half.add(pg);
      /* 페이지 금장 테두리 — 바깥/위/아래 3줄 (얇은 띠) */
      const fOut = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.0014, H - 0.016), M.goldEdge); fOut.position.set(side * (halfW - 0.003), 0.0086, 0); fOut.name = 'part_sea_book_frame'; half.add(fOut);
      const fTop = new THREE.Mesh(new THREE.BoxGeometry(halfW - 0.014, 0.0014, 0.004), M.goldEdge); fTop.position.set(side * (halfW / 2 + 0.004), 0.0086, (H - 0.006) / 2 - 0.010); fTop.name = 'part_sea_book_frame'; half.add(fTop);
      const fBot = new THREE.Mesh(new THREE.BoxGeometry(halfW - 0.014, 0.0014, 0.004), M.goldEdge); fBot.position.set(side * (halfW / 2 + 0.004), 0.0086, -(H - 0.006) / 2 + 0.010); fBot.name = 'part_sea_book_frame'; half.add(fBot);
      g.add(half);
    }
    const spine = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, H + 0.006, 8), M.goldEdge);
    spine.rotation.x = Math.PI / 2; spine.position.y = 0.0015; spine.name = 'part_sea_book_spine'; g.add(spine);
    /* 페이지 위 금장 십자 문양 (얇은 띠 2개) */
    const cv = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.0018, 0.056), M.goldEdge); cv.position.set(0, 0.0092, 0.004); cv.name = 'part_sea_book_cross_v'; g.add(cv);
    const ch = new THREE.Mesh(new THREE.BoxGeometry(0.042, 0.0018, 0.014), M.goldEdge); ch.position.set(0, 0.0094, -0.006); ch.name = 'part_sea_book_cross_h'; g.add(ch);
    /* 성광 — 진주 화이트 코어 + 옅은 샴페인 골드 글로우 (가산광 스프라이트 2장 · 책 뒤쪽에 배치해 페이지가 뜨지 않게) */
    let halo = null, core = null;
    try { if (!_v5645BookGlowTex) _v5645BookGlowTex = makeSoftGlowTex(); } catch (eG) { _v5645BookGlowTex = null; }
    if (_v5645BookGlowTex) {
      halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: _v5645BookGlowTex, color: 0xf1e4c4, transparent: true, opacity: 0.36, depthWrite: false, blending: THREE.AdditiveBlending }));
      halo.scale.set(0.46, 0.46, 1); halo.position.set(0, 0.03, -0.03); halo.name = 'part_sea_book_halo'; g.add(halo);
      core = new THREE.Sprite(new THREE.SpriteMaterial({ map: _v5645BookGlowTex, color: 0xfdfbf4, transparent: true, opacity: 0.52, depthWrite: false, blending: THREE.AdditiveBlending }));
      core.scale.set(0.18, 0.18, 1); core.position.set(0, 0.035, -0.028); core.name = 'part_sea_book_core'; g.add(core);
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
    const book = { group: g, socket: socket, boneShort: V5645_BOOK.bone, boneName: String(b.name || ''), offset: o.slice(), palmRoot: [+palm.x.toFixed(4), +palm.y.toFixed(4), +palm.z.toFixed(4)], posRoot: [+posR[0].toFixed(4), +posR[1].toFixed(4), +posR[2].toFixed(4)], size: { w: W, h: H, thick: TH }, tiltX: V5645_BOOK.tiltX, seeds: seeds, mpos: mpos, motes: motes, halo: halo, core: core, style: 'pearl-white + champagne-gold', credit: 0, parts: g.children.length, at: Date.now() };
    rig.holyBook = book;
    try { rig.root.userData = rig.root.userData || {}; rig.root.userData._holyBook = book; } catch (eU) {}
    return book;
  } catch (e) { return null; }
}
window.v5645AttachHolyBook = v5645AttachHolyBook;
'''
s = s[:a] + NEW + s[b:]

# tick: halo/core opacity range adjusted to new materials
old_halo = "        if (bk.halo) bk.halo.material.opacity = 0.48 + 0.14 * Math.sin(tt * 2.1);\n        if (bk.core) bk.core.material.opacity = 0.66 + 0.16 * Math.sin(tt * 2.6 + 0.8);"
new_halo = "        if (bk.halo) bk.halo.material.opacity = 0.32 + 0.10 * Math.sin(tt * 2.1);\n        if (bk.core) bk.core.material.opacity = 0.46 + 0.14 * Math.sin(tt * 2.6 + 0.8);"
assert s.count(old_halo) == 1
s = s.replace(old_halo, new_halo)

# API book(): include palmRoot/posRoot
old_bk = "            return { attached: true, unitKind: u.kind, gallery: !!u.gallery, boneShort: bk.boneShort, boneName: bk.boneName, offset: bk.offset, size: bk.size, tiltX: bk.tiltX, parts: bk.parts, style: bk.style, credit: bk.credit, halo: !!bk.halo, core: !!bk.core, motes: bk.seeds.length, haloOpacity: bk.halo ? +bk.halo.material.opacity.toFixed(3) : null, bookWorld: [+gp.x.toFixed(4), +gp.y.toFixed(4), +gp.z.toFixed(4)], handWorld: b ? [+hw.x.toFixed(4), +hw.y.toFixed(4), +hw.z.toFixed(4)] : null, distHandToBook: b ? +hw.distanceTo(gp).toFixed(4) : null, worldScaleY: +ws.y.toFixed(4), socketParent: bk.socket && bk.socket.parent ? String(bk.socket.parent.name || '') : null };"
new_bk = "            return { attached: true, unitKind: u.kind, gallery: !!u.gallery, boneShort: bk.boneShort, boneName: bk.boneName, offset: bk.offset, palmRoot: bk.palmRoot || null, posRoot: bk.posRoot || null, size: bk.size, tiltX: bk.tiltX, parts: bk.parts, style: bk.style, credit: bk.credit, halo: !!bk.halo, core: !!bk.core, motes: bk.seeds.length, haloOpacity: bk.halo ? +bk.halo.material.opacity.toFixed(3) : null, bookWorld: [+gp.x.toFixed(4), +gp.y.toFixed(4), +gp.z.toFixed(4)], handWorld: b ? [+hw.x.toFixed(4), +hw.y.toFixed(4), +hw.z.toFixed(4)] : null, distHandToBook: b ? +hw.distanceTo(gp).toFixed(4) : null, worldScaleY: +ws.y.toFixed(4), socketParent: bk.socket && bk.socket.parent ? String(bk.socket.parent.name || '') : null };"
assert s.count(old_bk) == 1
s = s.replace(old_bk, new_bk)

io.open(P, 'w', encoding='utf-8').write(s)
print('patch B ok; bytes', len(s.encode('utf-8')))
