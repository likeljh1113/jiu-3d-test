#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.5 스티어링 (2518 · #60436 · #60441)
 ① 10연차 대성당 Idle 포즈 (melee 대기 자세 신설 · A-pose 제거)
 ② 프로시저럴 JOB_WEAPON 0.50~0.55× 축소 + 어두운 흑철 PBR · 소환 신전에서 장창/지팡이는 숨김
 ③ 바닥 흰 동심원(개별 오라·파문 링) 제거 → 대성당 황금 summon_rune_circle_alpha 룬만
 ④ 소환 결과 카드 리디자인 — 400×400 초상화 풀블리드 + 등급 글로우 + 0.06초 순차 팝인 + 희귀+ 플래시
"""
import re, os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
IDX = os.path.join(ROOT, 'index.html')

class P:
    def __init__(self, path):
        self.path = path; self.s = open(path, encoding='utf-8').read(); self.log = []
    def rep(self, old, new, count=1, label=''):
        c = self.s.count(old)
        assert c == count, f'{label or old[:60]!r} expected {count} got {c}'
        self.s = self.s.replace(old, new); self.log.append((label or old[:36], count))
    def save(self): open(self.path, 'w', encoding='utf-8').write(self.s)

p = P(IDX)

# ───────────────────────── ① melee Idle 포즈 ─────────────────────────
anchor = "  /* ═══ v5.6 (#56073 · #56076) «온 힘을 다해 휘두르는» 스윙 부스트 — 근접 4계열(기사·세이렌·검성·창병) ═══"
idle_block = r'''  /* v5.6.5 (2518) — 근접(melee) «차렷/전투 대기» Idle: A-pose 방지 — 팔을 몸 옆으로 내리고 미세 호흡 (공격 중 미적용) */
  if (style === 'melee' && !(w > 0 || k > 0) && !moving) {
    const brI = Math.sin(t * 1.45), brJ = Math.sin(t * 1.45 + 0.7);
    lShZ += 0.04; rShZ += -0.04;
    lAx += -0.50 + 0.022 * brI; rAx += -0.50 + 0.022 * brJ;
    lAz += -0.42; rAz += 0.42;
    lFx += -1.00 + 0.03 * brI; rFx += -1.00 + 0.03 * brJ;
    lHx += -0.06; rHx += -0.06;
  }

'''
p.rep(anchor, idle_block + anchor, 1, 'melee idle stance')

# ───────────────────────── ② 무기 비율·흑철 재질 ─────────────────────────
p.rep("function makeGarentSword() {\n  const P = v561SwordParts(), M = v561SwordMats();",
      "function makeGarentSword(matsOverride) {\n  const P = v561SwordParts(), M = matsOverride || v561SwordMats();", 1, 'makeGarentSword mats param')

OLD_MATS = """  _v562WpnMats = Object.assign({}, S, {
    wood: new THREE.MeshStandardMaterial({ color: 0x4a3320, metalness: 0.22, roughness: 0.74, emissive: 0x120b04, emissiveIntensity: 0.22 }),
    gold: new THREE.MeshStandardMaterial({ color: 0xd9a941, metalness: 0.95, roughness: 0.28, emissive: 0x3a2404, emissiveIntensity: 0.38 }),
    string: new THREE.MeshBasicMaterial({ color: 0xd8cbb0 }),
    orb: new THREE.MeshStandardMaterial({ color: 0x9fe8ff, emissive: 0x4fb8ff, emissiveIntensity: 1.45, metalness: 0.2, roughness: 0.18 }),
    gem: new THREE.MeshStandardMaterial({ color: 0xff6a7a, emissive: 0xa01828, emissiveIntensity: 0.9, metalness: 0.3, roughness: 0.25 }),
  });"""
NEW_MATS = """  /* v5.6.5 (2518): 밝은 임시 도형 → 어두운 흑철 PBR 메쉬 질감 (과한 금속 광택·파스텔 색 제거) */
  _v562WpnMats = Object.assign({}, S, {
    steel: new THREE.MeshStandardMaterial({ color: 0x2a3038, metalness: 0.92, roughness: 0.44, emissive: 0x04060a, emissiveIntensity: 0.28 }),
    edge: new THREE.MeshStandardMaterial({ color: 0x96a1ae, metalness: 1.0, roughness: 0.28, emissive: 0x12181f, emissiveIntensity: 0.32 }),
    bronze: new THREE.MeshStandardMaterial({ color: 0x5c5140, metalness: 0.88, roughness: 0.46, emissive: 0x0a0805, emissiveIntensity: 0.25 }),
    wood: new THREE.MeshStandardMaterial({ color: 0x261c15, metalness: 0.30, roughness: 0.74, emissive: 0x0a0705, emissiveIntensity: 0.20 }),
    gold: new THREE.MeshStandardMaterial({ color: 0x6e6350, metalness: 0.92, roughness: 0.42, emissive: 0x0c0a06, emissiveIntensity: 0.25 }),
    string: new THREE.MeshBasicMaterial({ color: 0x8f8a7c }),
    orb: new THREE.MeshStandardMaterial({ color: 0x5d6d80, emissive: 0x2a4258, emissiveIntensity: 0.85, metalness: 0.6, roughness: 0.30 }),
    gem: new THREE.MeshStandardMaterial({ color: 0x7a2a34, emissive: 0x3a1016, emissiveIntensity: 0.50, metalness: 0.4, roughness: 0.35 }),
  });"""
p.rep(OLD_MATS, NEW_MATS, 1, 'weapon mats dark iron')

OLD_ATTACH = """    const addOn = (boneName, mesh, q, off) => {
      const b = rig.info.bones[boneName]; if (!b) return null;
      const Wb = new THREE.Matrix4().copy(inv).multiply(b.matrixWorld);
      const hp = new THREE.Vector3().setFromMatrixPosition(Wb);
      const socket = v561BoneSocket(rig, boneName, [hp.x + (off ? off[0] : 0), hp.y + (off ? off[1] : 0), hp.z + (off ? off[2] : 0)], q);
      if (!socket) return null;
      mesh.name = 'part_job_weapon_' + key + '_' + boneName;
      socket.add(mesh);
      list.push({ kind, label: JOB_WEAPON_LABEL[kind] || kind, bone: boneName, socket, mesh });
      return socket;
    };
    if (kind === 'sword') addOn('RightHand', makeGarentSword(), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004]);
    else if (kind === 'dual') { addOn('RightHand', makeDaggerMesh(), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.010, 0.004]); addOn('LeftHand', makeDaggerMesh(), jobWeaponQuat(kind, 'LeftHand'), [0.004, 0.010, 0.004]); }
    else if (kind === 'bow') addOn('LeftHand', makeLongbowMesh(), jobWeaponQuat(kind, 'LeftHand'), [0.0, 0.012, 0.006]);
    else if (kind === 'staff') addOn('RightHand', makeStaffMesh(), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004]);
    else if (kind === 'spear') addOn('RightHand', makeSpearMesh(), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004]);"""
NEW_ATTACH = """    const addOn = (boneName, mesh, q, off, sc) => {
      const b = rig.info.bones[boneName]; if (!b) return null;
      const Wb = new THREE.Matrix4().copy(inv).multiply(b.matrixWorld);
      const hp = new THREE.Vector3().setFromMatrixPosition(Wb);
      const socket = v561BoneSocket(rig, boneName, [hp.x + (off ? off[0] : 0), hp.y + (off ? off[1] : 0), hp.z + (off ? off[2] : 0)], q);
      if (!socket) return null;
      mesh.name = 'part_job_weapon_' + key + '_' + boneName;
      /* v5.6.5 (2518): 손잡이 기준 0.50~0.55× 현실적 비율로 축소 (거대 고깔 창·돋보기 지팡이·판자 검·파이프 활) */
      mesh.scale.setScalar(sc || 1);
      socket.add(mesh);
      list.push({ kind, label: JOB_WEAPON_LABEL[kind] || kind, bone: boneName, socket, mesh, scale: sc || 1 });
      return socket;
    };
    const WS = V565_WEAPON_SCALE;
    if (kind === 'sword') addOn('RightHand', makeGarentSword(v562WeaponMats()), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004], WS.sword);
    else if (kind === 'dual') { addOn('RightHand', makeDaggerMesh(), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.010, 0.004], WS.dual); addOn('LeftHand', makeDaggerMesh(), jobWeaponQuat(kind, 'LeftHand'), [0.004, 0.010, 0.004], WS.dual); }
    else if (kind === 'bow') addOn('LeftHand', makeLongbowMesh(), jobWeaponQuat(kind, 'LeftHand'), [0.0, 0.012, 0.006], WS.bow);
    else if (kind === 'staff') addOn('RightHand', makeStaffMesh(), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004], WS.staff);
    else if (kind === 'spear') addOn('RightHand', makeSpearMesh(), jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004], WS.spear);"""
p.rep(OLD_ATTACH, NEW_ATTACH, 1, 'attachJobWeapon scale')

p.rep("function attachJobWeapon(rig, key) {",
      "/* v5.6.5 (2518) — 프로시저럴 직업 무기 스케일 (손잡이 원점 기준) */\nconst V565_WEAPON_SCALE = { sword: 0.55, dual: 0.55, bow: 0.52, staff: 0.50, spear: 0.50 };\nfunction attachJobWeapon(rig, key) {", 1, 'V565_WEAPON_SCALE')

# ───────────────────────── ③ 소환 신전 — 오라/링 제거 + 룬 황금 + 장창·지팡이 숨김 ─────────────────────────
p.rep("""  else if (RIGGED_KEYS.indexOf(key) >= 0 && RIG_TEMPLATES[key]) { rig = makeRigInstance(key); if (rig) inner.add(rig.root); }
  else if (templates[key]) { const mesh = new THREE.Mesh(templates[key].geometry, cloneMat(templates[key].material)); inner.add(mesh); }
  inner.scale.setScalar(visScale);
  const aura = makeGradeAura(colorHex || 0xffe9a8);
  aura.scale.setScalar(visScale * 1.22); aura.position.y = 0.01; root.add(aura);
  root.position.set(slot[0], -2.6, slot[1]);
  summonCine.group.add(root);
  return { root, inner, rig, base: visScale, key, slot, delay: slot[3], aura, comp };""",
"""  else if (RIGGED_KEYS.indexOf(key) >= 0 && RIG_TEMPLATES[key]) { rig = makeRigInstance(key); if (rig) inner.add(rig.root); }
  else if (templates[key]) { const mesh = new THREE.Mesh(templates[key].geometry, cloneMat(templates[key].material)); inner.add(mesh); }
  /* v5.6.5 (2518): 소환 신전에서는 어색한 장창·돋보기형 지팡이 프로시저럴 무기를 숨긴다 (검·쌍단검·활은 0.5× 흑철 비율로 표시) */
  if (rig && rig.weapons) { for (const w of rig.weapons) { if (w.kind === 'spear' || w.kind === 'staff') { try { w.socket.visible = false; } catch (e) {} } } }
  inner.scale.setScalar(visScale);
  /* v5.6.5 (2518): 발밑 흰 동심원 오라/링 전부 제거 — 대성당 중앙 황금 룬 마법진 하나만 (겹쳐 뜬 링 0) */
  const aura = null;
  root.position.set(slot[0], -2.6, slot[1]);
  summonCine.group.add(root);
  return { root, inner, rig, base: visScale, key, slot, delay: slot[3], aura, comp };""", 1, 'summon actor aura removal')

p.rep("""    summonCine.rune.material.color.setHex(hex); summonCine.rune2.material.color.setHex(hex);
    summonCine.rune.material.opacity = 0; summonCine.rune2.material.opacity = 0;
    summonCine.pillar.material.color.setHex(hex); summonCine.pillar.material.opacity = 0;
    if (summonCine.glowDisc) { summonCine.glowDisc.material.color.setHex(hex); summonCine.glowDisc.material.opacity = 0; }
    for (const r of (summonCine.rings || [])) { try { if (r.mesh.parent) r.mesh.parent.remove(r.mesh); r.mesh.material.dispose(); r.mesh.geometry.dispose(); } catch (e) {} }
    summonCine.rings = [];
    /* 바닥 룬 파문 링 3개 — 제단 단상 평면(배경 자식)에 타원으로 얹어 회전·확산 */
    for (let i = 0; i < 3; i++) {
      const rm = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.47, 48), new THREE.MeshBasicMaterial({ color: hex, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false }));
      rm.position.set(summonCine.rune.position.x, summonCine.rune.position.y, 0.045 + i * 0.001);
      rm.scale.set(summonCine.bw * 0.26, summonCine.bh * 0.093, 1);
      summonCine.bg.add(rm);
      summonCine.rings.push({ mesh: rm, t: -i * 0.32, baseX: rm.scale.x, baseY: rm.scale.y });
    }""",
"""    /* v5.6.5 (2518): 대성당 실제 황금 룬(summon_rune_circle_alpha)만 — 등급 컬러 파문 링 3개·요동치는 두 번째 룬 제거 */
    summonCine.rune.material.color.setHex(0xffe9a8); summonCine.rune.material.opacity = 0;
    if (summonCine.rune2) { summonCine.rune2.material.opacity = 0; summonCine.rune2.visible = false; }
    summonCine.pillar.material.color.setHex(hex); summonCine.pillar.material.opacity = 0;
    if (summonCine.glowDisc) { summonCine.glowDisc.material.color.setHex(hex); summonCine.glowDisc.material.opacity = 0; }
    for (const r of (summonCine.rings || [])) { try { if (r.mesh.parent) r.mesh.parent.remove(r.mesh); r.mesh.material.dispose(); r.mesh.geometry.dispose(); } catch (e) {} }
    summonCine.rings = [];""", 1, 'summon stage rings removal')

p.rep("  if (summonCine.rune2) { summonCine.rune2.material.opacity = runeOp * 0.55 * down * (0.7 + 0.3 * Math.sin(t * 2.3)); summonCine.rune2.rotation.z = -t * 0.14; }",
      "  if (summonCine.rune2) { summonCine.rune2.material.opacity = 0; }   // v5.6.5 (2518): 이중 룬 제거 — 황금 룬 1겹만", 1, 'update rune2 off')

# ───────────────────────── ④ 소환 결과 카드 리디자인 ─────────────────────────
m = re.search(r"function cardHtml\(c, placed\) \{.*?\n\}\n", p.s, re.S)
assert m, 'cardHtml not found'
NEW_CARD = r'''function cardHtml(c, placed, idx) {
  /* v5.6.5 (#60436 · #60441) — «원신/리니지W»급 소환 결과 카드: 400×400 3D 초상화 풀블리드 + 아래 어두운 그라데이션 위
     등급 배지 · 이름 · 직업 · 키 · 성향만. 등급별 글로우(일반 슬레이트 · 매직 에메랄드 · 희귀 사파이어 · 영웅 자수정 · 전설 황금 · 히든 백금) + 0.06초 순차 팝인 */
  const G = GRADES[c.grade], T = traitOf(c);
  const tags = [];
  if (c.first) tags.push('<span class="card-tag">[태초의]</span>');
  if (c.doppel) tags.push('<span class="card-tag dop">[성좌의 도플갱어]</span>');
  const portrait = (c.key && MODELS[c.key]) ? ('assets/portraits/' + c.key + '.webp') : '';
  const flash = ((G.rank || 0) >= 2) ? '<i class="pc-flash" aria-hidden="true"></i>' : '';
  const nm = String(c.name || '');
  const nameCls = nm.length >= 7 ? ' pc-nm-long' : '';
  return '<div class="card pc" data-grade="' + c.grade + '" data-key="' + escHtml(c.key || '') + '" data-cid="' + escHtml(c.id || '') + '" style="--gc:' + G.color + ';--i:' + (idx | 0) + '">' +
    '<div class="pc-shot" style="background-image:url(\'' + portrait + '\')"></div>' +
    '<div class="pc-shade"></div>' + flash +
    '<div class="pc-top"><span class="pc-badge">' + G.name + '</span>' + (placed ? '<span class="pc-placed">✓ 편성됨</span>' : '') + '</div>' +
    '<div class="pc-info">' +
      '<div class="pc-name' + nameCls + '">' + escHtml(nm) + (tags.length ? ' ' + tags.join(' ') : '') + '</div>' +
      '<div class="pc-meta">' + escHtml(c.job || MODELS[c.key].label) + ' · ' + c.cm + 'cm</div>' +
      '<div class="pc-trait">' + emblemOf(T) + ' <b>«' + escHtml(T.name) + '»</b></div>' +
    '</div>' +
    '</div>';
}
'''
p.s = p.s[:m.start()] + NEW_CARD + p.s[m.end():]
p.log.append(('cardHtml redesign', 1))

p.rep("""      html += '<div class="cards' + (res.length > 1 ? ' multi' : '') + '" id="pullResult" data-tier="' + (state.lastPullTier || 'normal') + '">' + res.map(c => {
        let card = cardHtml(c, save.party.includes(c.id));
        if (glowRecent && !glowDone && c.grade === lf.grade) { card = card.replace('class="card"', 'class="card fx-glow"'); glowDone = true; }
        return card;
      }).join('') + '</div>';""",
"""      html += '<div class="cards' + (res.length > 1 ? ' multi' : '') + '" id="pullResult" data-tier="' + (state.lastPullTier || 'normal') + '">' + res.map((c, idx) => {
        let card = cardHtml(c, save.party.includes(c.id), idx);
        if (glowRecent && !glowDone && c.grade === lf.grade) { card = card.replace('class="card pc"', 'class="card pc fx-glow"'); glowDone = true; }
        return card;
      }).join('') + '</div>';""", 1, 'pullResult map idx')

css_anchor = ".card-foot .placed{color:#8ff5d6;font-weight:800;white-space:nowrap}"
css_new = css_anchor + r'''
/* ═══ v5.6.5 (#60436 · #60441) — 소환 결과 카드 «원신/리니지W»급: 3D 초상화 풀블리드 · 등급 글로우 · 0.06초 순차 팝인 · 희귀+ 플래시 ═══ */
#pullResult .card.pc{position:relative;display:block;padding:0;border-radius:15px;border:1.5px solid var(--pc,#8e9bb0);background:#080b0f;overflow:hidden;min-height:0;aspect-ratio:4/5;min-width:0;
  box-shadow:0 0 16px -6px var(--pc,#8e9bb0),inset 0 0 0 1px rgba(0,0,0,.5);
  animation:pcPop .36s cubic-bezier(.2,.9,.3,1.22) both;animation-delay:calc(var(--i,0) * .06s)}
#pullResult .cards:not(.multi) .card.pc{width:min(300px,86%);margin:0 auto}
#pullResult .card.pc[data-grade="common"]{--pc:#8e9bb0}
#pullResult .card.pc[data-grade="uncommon"]{--pc:#4ade80;box-shadow:0 0 18px -5px #4ade80,inset 0 0 0 1px rgba(120,240,170,.22)}
#pullResult .card.pc[data-grade="rare"]{--pc:#4aa2ff;box-shadow:0 0 20px -3px #4aa2ff,inset 0 0 0 1px rgba(120,190,255,.30)}
#pullResult .card.pc[data-grade="epic"]{--pc:#b06bff;box-shadow:0 0 24px -2px #b06bff,inset 0 0 0 1px rgba(200,140,255,.36)}
#pullResult .card.pc[data-grade="legend"]{--pc:#ffc94d;box-shadow:0 0 26px -1px #ffc94d,0 0 46px -14px #fff0b8,inset 0 0 0 1px rgba(255,225,150,.46)}
#pullResult .card.pc[data-grade="hidden"]{--pc:#ffe8a3;border-color:#ffe8a3;box-shadow:0 0 24px -2px #ffd25a,0 0 40px -8px #ff6ad5,inset 0 0 0 1px rgba(255,235,190,.5)}
#pullResult .card.pc[data-grade="legend"] .pc-badge,#pullResult .card.pc[data-grade="hidden"] .pc-badge{background:linear-gradient(180deg,#fff3c4,#ffc94d)}
#pullResult .card.pc.fx-glow{animation:pcPop .36s cubic-bezier(.2,.9,.3,1.22) both,pcGlow 1.2s ease-out 2;animation-delay:calc(var(--i,0) * .06s),calc(var(--i,0) * .06s + .2s)}
@keyframes pcPop{0%{opacity:0;transform:translateY(12px) scale(.84)}60%{opacity:1;transform:translateY(-2px) scale(1.04)}100%{opacity:1;transform:none}}
@keyframes pcGlow{0%,100%{filter:brightness(1)}40%{filter:brightness(1.26) saturate(1.18)}}
.card.pc .pc-shot{position:absolute;inset:0;background-size:cover;background-position:50% 14%;background-repeat:no-repeat;transform:scale(1.02)}
.card.pc .pc-shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,6,9,0) 28%,rgba(4,6,9,.50) 56%,rgba(4,6,9,.95) 100%)}
.card.pc .pc-top{position:absolute;left:8px;right:8px;top:8px;display:flex;align-items:center;justify-content:space-between;gap:6px;z-index:2}
.card.pc .pc-badge{display:inline-flex;align-items:center;padding:2px 9px;border-radius:999px;font-size:10.5px;font-weight:900;letter-spacing:.04em;color:#0b0e13;background:var(--pc,#8e9bb0);box-shadow:0 0 12px -2px var(--pc,#8e9bb0);text-shadow:0 1px 0 rgba(255,255,255,.35);white-space:nowrap}
.card.pc[data-grade="common"] .pc-badge{color:#fff}
.card.pc .pc-placed{font-size:9.5px;font-weight:800;color:#8ff5d6;background:rgba(6,14,12,.72);border:1px solid rgba(143,245,214,.55);border-radius:999px;padding:1px 6px;white-space:nowrap}
.card.pc .pc-info{position:absolute;left:9px;right:9px;bottom:8px;z-index:2;display:flex;flex-direction:column;gap:2px;text-align:left}
.card.pc .pc-name{font-family:Hahmlet,Pretendard,serif;font-size:20px;font-weight:900;line-height:1.12;color:#fff;text-shadow:0 1px 3px #000,0 0 12px rgba(0,0,0,.85);display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.card.pc .pc-name.pc-nm-long{font-size:16.5px}
.card.pc .pc-meta{font-size:11px;font-weight:800;color:#dbe1e8;letter-spacing:-.01em;text-shadow:0 1px 2px #000}
.card.pc .pc-trait{font-size:10.5px;font-weight:700;color:var(--pc,#cfd6e2);text-shadow:0 1px 2px #000;display:flex;align-items:center;gap:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card.pc .pc-trait b{font-weight:900;color:var(--pc)}
.card.pc .card-tag{font-size:9px;padding:0 5px}
.card.pc .pc-flash{position:absolute;inset:0;z-index:1;pointer-events:none;opacity:0;background:radial-gradient(circle at 50% 38%,rgba(255,255,255,.95),rgba(255,255,255,.25) 38%,rgba(255,255,255,0) 70%);animation:pcFlash .62s ease-out both;animation-delay:calc(var(--i,0) * .06s + .12s)}
@keyframes pcFlash{0%{opacity:0}18%{opacity:.95}100%{opacity:0}}
@media (max-width:520px){.card.pc .pc-name{font-size:17px}.card.pc .pc-name.pc-nm-long{font-size:14px}.card.pc .pc-meta{font-size:10px}.card.pc .pc-trait{font-size:9.5px}}'''
p.rep(css_anchor, css_new, 1, 'pc card CSS')

# ───────────────────────── 검증 API ─────────────────────────
api2 = r'''
  /* v5.6.5 — 소환 신전 Idle/무기/룬 · 소환 결과 카드 검증 API */
  A.summonStageV565 = () => {
    const S = summonCine;
    if (!S.scene) return null;
    const actors = (S.actors || []).map(a => {
      const lp = a.rig && a.rig.info ? (a.rig.info._lp || null) : null;
      const ws = (a.rig && a.rig.weapons) ? a.rig.weapons.map(w => ({ kind: w.kind, visible: !!(w.socket && w.socket.visible), scale: w.mesh ? +w.mesh.scale.x.toFixed(2) : null })) : [];
      return { key: a.key, hasRig: !!(a.rig && a.rig.info), lp: lp ? { lAx: lp.lAx, rAx: lp.rAx, lAz: lp.lAz, rAz: lp.rAz, lFx: lp.lFx, rFx: lp.rFx } : null, aura: !!a.aura, weapons: ws };
    });
    return { phase: S.phase, grade: S.grade, count: actors.length, actors,
      rings: (S.rings || []).length,
      rune: S.rune ? { visible: !!S.rune.visible, opacity: +S.rune.material.opacity.toFixed(2), color: '#' + S.rune.material.color.getHexString(), map: !!(S.rune.material && S.rune.material.map) } : null,
      rune2: S.rune2 ? { visible: !!S.rune2.visible, opacity: +S.rune2.material.opacity.toFixed(2) } : null,
      stageActorsAura: (S.actors || []).filter(a => a.aura).length };
  };
  A.pullCardsInfo = () => {
    const cards = Array.from(document.querySelectorAll('#pullResult .card.pc'));
    return { n: cards.length, cards: cards.map(c => ({ grade: c.dataset.grade, key: c.dataset.key, badge: (c.querySelector('.pc-badge') || {}).textContent || null, name: (c.querySelector('.pc-name') || {}).textContent || null, meta: (c.querySelector('.pc-meta') || {}).textContent || null, trait: (c.querySelector('.pc-trait') || {}).textContent || null,
      shot: (c.querySelector('.pc-shot') || {}).style ? c.querySelector('.pc-shot').style.backgroundImage : null, flash: !!c.querySelector('.pc-flash'), delay: getComputedStyle(c).animationDelay, borderColor: getComputedStyle(c).borderColor, fxGlow: c.classList.contains('fx-glow') })) };
  };
'''
p.rep("  A.debugSummonStageInfo = () => {", api2 + "  A.debugSummonStageInfo = () => {", 1, 'insert summon v565 API')

p.save()
print('summon patch OK:', p.log)
