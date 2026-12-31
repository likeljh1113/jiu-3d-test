#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.32 통합 패치 A — index.html 코어 수정 (설정 버튼·감상 카리나·링 제거·밸런스·HIT/MISS·무기제한·보스쿨타임·망각주문서·이름표)."""
import os, shutil, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'index.html')
BACKUP = os.path.join(HERE, 'backup')

s = open(SRC, encoding='utf-8').read()
os.makedirs(BACKUP, exist_ok=True)
bp = os.path.join(BACKUP, 'index_before_v5632.html')
if not os.path.exists(bp):
    shutil.copyfile(SRC, bp)

if 'v5.6.32 통합 모듈' in s:
    raise SystemExit('already patched A')


def rep(name, old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:140]!r}')
    s = s.replace(old, new)


def cut(name, start, end, repl):
    """start 마커부터 end 마커 직전까지를 repl 로 치환."""
    global s
    a = s.find(start)
    if a < 0:
        raise SystemExit(f'FAIL [{name}] start not found')
    b = s.find(end, a + len(start))
    if b < 0:
        raise SystemExit(f'FAIL [{name}] end not found')
    if s.find(start, a + 1) >= 0:
        raise SystemExit(f'FAIL [{name}] start duplicated')
    s = s[:a] + repl + s[b:]


# ════════════════════════════════════════════════════════════════════════
# 1) 버전 문자열 → v5.6.32
# ════════════════════════════════════════════════════════════════════════
rep('title', '<title>《JIU ONLINE》 3D · v5.6.31 · 태초의 섬</title>',
    '<title>《JIU ONLINE》 3D · v5.6.32 · 태초의 섬</title>')
rep('badge', '<span class="hud-badge">3D · v5.6.31</span>', '<span class="hud-badge">3D · v5.6.32</span>')
rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.31</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.32</div>')
rep('dyn title', "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.31 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.31 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.32 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.32 · ' + label);")

# ════════════════════════════════════════════════════════════════════════
# 2) [P0 #76641] ⚙ 설정 버튼(#btnSettings) 무반응 — .hud{pointer-events:none} 상속으로 버튼이 클릭을 못 받음
# ════════════════════════════════════════════════════════════════════════
rep('hud-quick pointer-events',
    '.hud-quick{display:inline-flex;align-items:center;gap:3px;margin-left:2px;padding-left:5px;border-left:1px solid rgba(200,155,60,.28)}',
    '.hud-quick{display:inline-flex;align-items:center;gap:3px;margin-left:2px;padding-left:5px;border-left:1px solid rgba(200,155,60,.28);pointer-events:auto}   /* v5.6.32 (#76641): .hud{pointer-events:none} 상속으로 설정·소리·절전 버튼이 클릭 불가 → quick bar 자체를 클릭 가능하게 */')
rep('hud-quick btn pointer-events',
    '.hud-quick .btn.icon.hq{width:22px;height:22px;min-width:22px;min-height:22px;padding:0;border-radius:6px;font-size:11px;line-height:1;background:rgba(15,20,22,.72);border-color:rgba(200,155,60,.32)}',
    '.hud-quick .btn.icon.hq{width:22px;height:22px;min-width:22px;min-height:22px;padding:0;border-radius:6px;font-size:11px;line-height:1;background:rgba(15,20,22,.72);border-color:rgba(200,155,60,.32);pointer-events:auto;cursor:pointer;touch-action:manipulation}')

# ════════════════════════════════════════════════════════════════════════
# 3) [2844 P0 — steering] 감상 '카리나' 탭이 현재 리더(세이렌/검성) 3D를 보여주는 버그
#    → 감상 전용 진짜 카리나 = 65본 스킨드 클론(공유 rigRoot 불간섭) + 재질 클론 + 클론 무기 소켓
# ════════════════════════════════════════════════════════════════════════
rep('makeVisualUnit karina clone branch',
    "  if (kind === 'karina') {\n    body = rigRoot; inner.add(body);\n    rig = { kind, root: rigRoot, info: RIG, mats: rigMat ? [rigMat] : [], cloned: false };\n  } else if (RIGGED_KEYS.indexOf(kind) >= 0 && RIG_TEMPLATES[kind]) {",
    "  if (kind === 'karina' && opts.cloneKarina && RIG_TEMPLATES.karina && RIG_TEMPLATES.karina.root) {\n"
    "    /* v5.6.32 (2844 P0 — steering): 감상 전용 «진짜 카리나» — 리더 공유 rigRoot(karinaUnit)를 건드리지 않고 65본 스킨드 클론 + 재질 클론 */\n"
    "    const rootK = cloneSkinnedScene(RIG_TEMPLATES.karina.root); const matsK = [];\n"
    "    rootK.traverse(o => { if (!o.isMesh) return; const src = Array.isArray(o.material) ? o.material : [o.material]; const cl = src.map(m => m ? m.clone() : m); o.material = Array.isArray(o.material) ? cl : cl[0]; cl.forEach(m => { if (m && matsK.indexOf(m) < 0) matsK.push(m); }); if (o.isSkinnedMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } });\n"
    "    const infoK = buildRigInfo(rootK);\n"
    "    const wkK = jobWeaponOf('karina') || 'sword', wassetK = WEAPON_KIND_ASSET[wkK];\n"
    "    const wlistK = [];\n"
    "    rootK.traverse(o => { if (!o.name || o.name.indexOf('weapon_socket_') !== 0) return; const holder = (o.children && o.children[0]) || null; if (!holder) return; const bn = o.name.split('_').pop(); wlistK.push({ kind: wkK, asset: wassetK, label: JOB_WEAPON_LABEL[wkK] || wkK, bone: bn, socket: o, mesh: holder, scale: wassetK && WEAPON_GLB[wassetK] ? WEAPON_GLB[wassetK].scale : 1, source: 'glb', ready: !!(holder.children && holder.children.length) }); });\n"
    "    rootK.userData = rootK.userData || {}; rootK.userData._jobWeapon = wkK; rootK.userData._jobWeapons = wlistK;\n"
    "    rig = { kind, root: rootK, info: infoK, mats: matsK, cloned: true, weapons: wlistK };\n"
    "    body = rootK; inner.add(body);\n"
    "  } else if (kind === 'karina') {\n    body = rigRoot; inner.add(body);\n    rig = { kind, root: rigRoot, info: RIG, mats: rigMat ? [rigMat] : [], cloned: false };\n  } else if (RIGGED_KEYS.indexOf(kind) >= 0 && RIG_TEMPLATES[kind]) {")
rep('unitBodyMats karina cloned',
    "function unitBodyMats(u) {\n  if (u.kind === 'karina') return rigMat ? [rigMat] : [];",
    "function unitBodyMats(u) {\n  if (u.kind === 'karina') return (u.rig && u.rig.mats && u.rig.mats.length) ? u.rig.mats : (rigMat ? [rigMat] : []);")
rep('makeGalleryUnit karina',
    "function makeGalleryUnit(kind) {\n  if (kind === 'karina') return karinaUnit;\n  if (galleryUnits[kind]) return galleryUnits[kind];\n  if (!state.loaded[kind] || (!templates[kind] && !(RIGGED_KEYS.indexOf(kind) >= 0 && RIG_TEMPLATES[kind]))) return null;",
    "function makeGalleryUnit(kind) {\n  if (galleryUnits[kind]) return galleryUnits[kind];\n  if (!state.loaded[kind] || (!templates[kind] && !(RIGGED_KEYS.indexOf(kind) >= 0 && RIG_TEMPLATES[kind]))) return null;   /* v5.6.32 (2844 P0): '카리나'도 별도 감상 유닛으로 생성 — 리더가 세이렌/검성일 때 진짜 카리나 3D 표시 */")
rep('makeGalleryUnit opts cloneKarina',
    "  const v = makeVisualUnit(kind, M.base, 0, 0, 0, { enemy: false, slashColor: M.grade === 'monster' ? 0x9fb0a6 : G.hex });\n  const u = Object.assign(v, {",
    "  const v = makeVisualUnit(kind, M.base, 0, 0, 0, { enemy: false, slashColor: M.grade === 'monster' ? 0x9fb0a6 : G.hex, cloneKarina: kind === 'karina' });\n  const u = Object.assign(v, {")
rep('getGalleryUnit',
    "function getGalleryUnit() {\n  const k = state.galleryChar;\n  if (k === 'karina') return karinaUnit;\n  return makeGalleryUnit(k);\n}",
    "function getGalleryUnit() {\n  const k = state.galleryChar;\n  return makeGalleryUnit(k);   /* v5.6.32 (2844 P0): 카리나도 감상 전용 클론 유닛 */\n}")
rep('_hdMatsOf karina',
    "function _hdMatsOf(key) {\n  if (key === 'karina') return rigMat ? [rigMat] : [];",
    "function _hdMatsOf(key) {\n  if (key === 'karina') { const gk = galleryUnits.karina; if (gk) return unitBodyMats(gk); return rigMat ? [rigMat] : []; }")
rep('weaponProbe karina gu',
    "      let gu = (k === 'karina') ? karinaUnit : (galleryUnits[k] || null);\n      if (!gu) { try { getGalleryUnit(); } catch (e) {} gu = (k === 'karina') ? karinaUnit : (galleryUnits[k] || null); }",
    "      let gu = (galleryUnits[k] || null);\n      if (!gu) { try { getGalleryUnit(); } catch (e) {} gu = (galleryUnits[k] || (k === 'karina' ? karinaUnit : null)); }")
rep('jobWeaponInfo karina gu',
    "  A.jobWeaponInfo = (key) => { const k = key || state.galleryChar || 'karina'; const gu = (k === 'karina') ? karinaUnit : (galleryUnits[k] || (state.loaded[k] ? getGalleryUnit() : null));",
    "  A.jobWeaponInfo = (key) => { const k = key || state.galleryChar || 'karina'; const gu = (galleryUnits[k] || (state.loaded[k] ? getGalleryUnit() : (k === 'karina' ? karinaUnit : null)));")
rep('makeGalleryUnit karina rig clone delete on remove?',
    "  galleryUnits[kind] = u;\n  return u;\n}",
    "  galleryUnits[kind] = u;\n  return u;\n}   /* v5.6.32: 감상 카리나 = 별도 클론(리더와 무관) */")

# ════════════════════════════════════════════════════════════════════════
# 4) [전역 바닥 평면 원형 링 제거 #76471 · #76477] — spawnRing 무동작 + RingGeometry 잔존 생성 제거
# ════════════════════════════════════════════════════════════════════════
cut('spawnRing noop', 'function spawnRing(x, z, colorHex, r0, r1, dur = 0.45, y = 0.02, op = 0.9, thin = false) {',
    '/* v4.3 — 레벨업·장비 강화 연출용 가는 금빛 빛기둥 (Additive · CylinderGeometry 공유) */',
    'function spawnRing(x, z, colorHex, r0, r1, dur = 0.45, y = 0.02, op = 0.9, thin = false) {\n'
    '  /* v5.6.32 (#76471 · #76477): 전역 바닥 평면 원형 링(spawnRing) 전면 제거 — 호출 시그니처만 유지(무동작).\n'
    '     유지: 자연 접지 그림자(ao) + 4×4 손그림 플립북 + 지면 균열 데칼. */\n'
    '  return;\n'
    '}\n')
# makeGradeAura ring mesh 생성 제거
cut('grade aura ring', "  const ring = new THREE.Mesh(new THREE.RingGeometry(0.405, 0.462, 40), new THREE.MeshBasicMaterial({",
    "  const N = 8;   // v4.1 경량화 12→8",
    "  /* v5.6.32 (#76471): 등급 오라 발밑 단색 원형 링(RingGeometry) 생성 자체 제거 — 불티(pts)만 */\n")
# makeSwordSaintAura ring mesh 생성 제거
cut('sword saint ring', "  const ring = new THREE.Mesh(new THREE.RingGeometry(0.405, 0.45, 40), new THREE.MeshBasicMaterial({",
    "  const N = 16, pos = new Float32Array(N * 3), seeds = [];",
    "  /* v5.6.32 (#76471): 검성 발밑 단색 원형 링(RingGeometry) 생성 자체 제거 — 글로우·불티·검기 아크만 */\n")
# initFxGeo 레거시 링 지오 제거
rep('initFxGeo ring geos',
    "  if (!_ringUnitGeo) _ringUnitGeo = new THREE.RingGeometry(0.80, 1.0, 44);\n  if (!_ringThinGeo) _ringThinGeo = new THREE.RingGeometry(0.93, 1.0, 60);   // v4.6 레거시 지오(검증 호환용 보존 · v5.6.11 렌더는 평면 텍스처)\n  if (!_pillarGeo) _pillarGeo = new THREE.CylinderGeometry(0.15, 0.25, 1.15, 18, 1, true);\n  if (!_fxRingGeo) _fxRingGeo = new THREE.RingGeometry(0.20, 0.32, 32);",
    "  /* v5.6.32 (#76471 · #76477): _ringUnitGeo · _ringThinGeo · _fxRingGeo (RingGeometry 3종) 생성 제거 — 바닥 원형 링 전면 폐기 */\n  if (!_pillarGeo) _pillarGeo = new THREE.CylinderGeometry(0.15, 0.25, 1.15, 18, 1, true);")
# attachSpawnFx ring 제거
rep('attachSpawnFx ring',
    "  const m2 = new THREE.MeshBasicMaterial({ color: 0x9df5ea, transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });\n  const ring = new THREE.Mesh(_fxRingGeo, m2); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.02; ring.renderOrder = 6;\n  ring.visible = false;   // v5.6.26 (#70386): 등장 발밑 흰 원형 링 제거 — 빛기둥(pillar)만\n  g.add(pillar); g.add(ring);\n  u.fx = { group: g, pillar, ring, m1, m2, t: 0, dur: 0.85 };",
    "  /* v5.6.32 (#76471): 등장 발밑 원형 링(_fxRingGeo) 도면 자체 제거 — 빛기둥(pillar)만 */\n  g.add(pillar);\n  u.fx = { group: g, pillar, ring: null, m1, m2: null, t: 0, dur: 0.85 };")
rep('spawnFxUpdate ring',
    "  fx.ring.scale.setScalar(0.55 + 1.15 * p);\n  fx.m2.opacity = 0.8 * (1 - p);\n  if (p >= 1) { u.root.remove(fx.group); fx.m1.dispose(); fx.m2.dispose(); u.fx = null; }",
    "  if (fx.ring) fx.ring.scale.setScalar(0.55 + 1.15 * p);\n  if (fx.m2) fx.m2.opacity = 0.8 * (1 - p);\n  if (p >= 1) { u.root.remove(fx.group); fx.m1.dispose(); if (fx.m2) fx.m2.dispose(); u.fx = null; }")
# makeShadowGroundRing ring 제거
rep('shadow ground ring',
    "  if (!_shadowGroundGeo) _shadowGroundGeo = new THREE.RingGeometry(0.23, 0.32, 30, 1);\n  const rm = new THREE.MeshBasicMaterial({ color: SHADOW_LOOK.ring, transparent: true, opacity: 0.40, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending });\n  const ring = new THREE.Mesh(_shadowGroundGeo, rm); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.012; ring.renderOrder = 3; ring.name = 'shadow_ring';\n  ring.visible = false;",
    "  /* v5.6.32 (#76471): 그림자 분신 발밑 보라 원형 링(_shadowGroundGeo RingGeometry) 생성 제거 — 바닥 안개(fog)만 */\n  const rm = null, ring = null;")

# ════════════════════════════════════════════════════════════════════════
# 5) 보스 밸런스 (#76578 · #76586 · #76600 · #76754)
# ════════════════════════════════════════════════════════════════════════
rep('goblin_chieftain atk',
    "goblin_chieftain: { name: '고블린 대족장', model: 'goblin', race: 'goblin', lv: 16, levelRule: 'boss_level', hp: 4104, atk: 19,",
    "goblin_chieftain: { name: '고블린 대족장', model: 'goblin', race: 'goblin', lv: 16, levelRule: 'boss_level', hp: 4104, atk: 36,   /* v5.6.32 #76578: 보스 ATK ×1.9 (19→36) */")
rep('kartoon atk',
    "kartoon: { name: '카르툰', model: 'kartoon', race: 'orc', lv: 20, levelRule: 'boss_level', hp: 4968, atk: 21,",
    "kartoon: { name: '카르툰', model: 'kartoon', race: 'orc', lv: 20, levelRule: 'boss_level', hp: 4968, atk: 40,   /* v5.6.32 #76586: 보스 ATK ×1.9 (21→40) */")
rep('king_bugbear atk',
    "king_bugbear: { name: '킹 버그베어', race: 'giant', lv: 40, levelRule: 'boss_level', hp: 23760, atk: 45,",
    "king_bugbear: { name: '킹 버그베어', race: 'giant', lv: 40, levelRule: 'boss_level', hp: 23760, atk: 88,   /* v5.6.32 #76600: 보스 ATK ×1.96 (45→88) */")
rep('death_knight atk',
    "death_knight: { name: '데스나이트', race: 'undead', lv: 60, levelRule: 'boss_level', hp: 45360, atk: 52,",
    "death_knight: { name: '데스나이트', race: 'undead', lv: 60, levelRule: 'boss_level', hp: 45360, atk: 115,   /* v5.6.32 #76600: 보스 ATK ×2.21 (52→115) */")
rep('balrog atk',
    "balrog: { name: '발록', race: 'demon', lv: 62, levelRule: 'boss_level', hp: 56160, atk: 76,",
    "balrog: { name: '발록', race: 'demon', lv: 62, levelRule: 'boss_level', hp: 56160, atk: 155,   /* v5.6.32 #76600: 보스 ATK ×2.04 (76→155) */")
rep('grove_warden_boss atk',
    "grove_warden_boss: { name: '숲의 수호자', model: 'grove_warden', race: 'spirit', lv: 46, levelRule: 'boss_level', hp: 26000, atk: 48,",
    "grove_warden_boss: { name: '숲의 수호자', model: 'grove_warden', race: 'spirit', lv: 46, levelRule: 'boss_level', hp: 26000, atk: 94,   /* v5.6.32 #76600: 전 보스 ATK ×1.96 (48→94) */")
rep('abyssal_broodmother_boss atk',
    "abyssal_broodmother_boss: { name: '심연의 어미거미', model: 'abyssal_broodmother_boss', race: 'spider', lv: 35, levelRule: 'boss_level', hp: 17000, atk: 36,",
    "abyssal_broodmother_boss: { name: '심연의 어미거미', model: 'abyssal_broodmother_boss', race: 'spider', lv: 35, levelRule: 'boss_level', hp: 17000, atk: 70,   /* v5.6.32 #76600: 전 보스 ATK ×1.94 (36→70) */")
rep('amber_queen_ant_boss atk',
    "amber_queen_ant_boss: { name: '호박 여왕개미', model: 'amber_queen_ant_boss', race: 'ant', lv: 26, levelRule: 'boss_level', hp: 12000, atk: 30,",
    "amber_queen_ant_boss: { name: '호박 여왕개미', model: 'amber_queen_ant_boss', race: 'ant', lv: 26, levelRule: 'boss_level', hp: 12000, atk: 60,   /* v5.6.32 #76600: 전 보스 ATK ×2.0 (30→60) */")
rep('lighthouse_keeper atk',
    "lighthouse_keeper: { name: '등대지기', model: 'lighthouse_keeper', race: 'undead', lv: 13, levelRule: 'boss_level', hp: 2900, atk: 14,",
    "lighthouse_keeper: { name: '등대지기', model: 'lighthouse_keeper', race: 'undead', lv: 13, levelRule: 'boss_level', hp: 2900, atk: 27,   /* v5.6.32 #76600: 중간보스 ATK ×1.93 (14→27) */")
rep('bugbear_warlord atk',
    "bugbear_warlord: { name: '버그베어 우두머리', model: 'bugbear_warlord', race: 'giant', lv: 22, levelRule: 'boss_level', hp: 2400, atk: 19,",
    "bugbear_warlord: { name: '버그베어 우두머리', model: 'bugbear_warlord', race: 'giant', lv: 22, levelRule: 'boss_level', hp: 2400, atk: 36,   /* v5.6.32 #76600: 중간보스 ATK ×1.89 (19→36) */")
rep('morgana_boss atk',
    "morgana_boss: { name: '잔월의 심판관 모르가나', model: 'morgana', race: 'undead', lv: 25, levelRule: 'max_zone_min', hp: 6048, atk: 18,",
    "morgana_boss: { name: '잔월의 심판관 모르가나', model: 'morgana', race: 'undead', lv: 25, levelRule: 'max_zone_min', hp: 6048, atk: 35,   /* v5.6.32 #76600: 중간보스 ATK ×1.94 (18→35) */")
rep('goblin_warchief atk',
    "goblin_warchief: { name: '고블린 대족장', model: 'goblin', race: 'goblin', lv: 18, levelRule: 'max_zone_min', hp: 1620, atk: 15,",
    "goblin_warchief: { name: '고블린 대족장', model: 'goblin', race: 'goblin', lv: 18, levelRule: 'max_zone_min', hp: 1620, atk: 29,   /* v5.6.32 #76600: 필드 중간보스 ATK ×1.93 (15→29) */")
# morgas_boss: Lv 39 → 33 고정 · ATK 30→62 · speed 0.46→0.66
rep('morgas_boss stats',
    "morgas_boss: { name: '피의 모르가스', race: 'undead', lv: 28, levelRule: 'boss_level', hp: 18360, atk: 30, exp: 2304, lumen: 1200, speed: 0.46, cd: 1.65,",
    "morgas_boss: { name: '피의 모르가스', race: 'undead', lv: 28, levelRule: 'boss_level', hp: 18360, atk: 62, exp: 2304, lumen: 1200, speed: 0.66, cd: 1.65,   /* v5.6.32 #76578·#76754: Lv.33 고정 · ATK 30→62 (×2.07) · speed 0.46→0.66 */")
rep('V5629_BOSS_LEVEL morgas',
    "const V5629_BOSS_LEVEL = { morgas_boss: [34, 5], kartoon: [12, 5],",
    "const V5629_BOSS_LEVEL = { morgas_boss: [28, 5], kartoon: [12, 5],   /* v5.6.32 #76578: 피의 모르가스 Lv.33 고정 (28+5) — 기존 39 */")

# ════════════════════════════════════════════════════════════════════════
# 6) 미적용 성향 스탯 2종 수리 (#76615) — evadeAdd → c.evade · aspdPts → delayMul 반영
# ════════════════════════════════════════════════════════════════════════
rep('recalcComp aspdPts delay',
    "  c.delay = +Math.max(MIN_ATTACK_INTERVAL, (BASE_DELAY[c.key] || 1.56) / G.aspd / (1 + dex * 0.004) * (m.delayMul || 1) / (1 + spdEff / 100)).toFixed(3);",
    "  /* v5.6.32 #76615: 성향 «공속 포인트(aspdPts)» 미반영 수리 — 1포인트 = 공속 +1% (딜레이 ÷) */\n  const _aspdPtsVF = Number(m.aspdPts) || 0;\n  c.delay = +Math.max(MIN_ATTACK_INTERVAL, (BASE_DELAY[c.key] || 1.56) / G.aspd / (1 + dex * 0.004) * (m.delayMul || 1) / (1 + spdEff / 100) / (1 + _aspdPtsVF * 0.01)).toFixed(3);")
rep('recalcComp evadeAdd',
    "  c.evade = Math.max(0, Math.min(30, eq.evade || 0));",
    "  /* v5.6.32 #76615: 성향 «회피(evadeAdd)» 미반영 수리 — 장비 회피 + 성향 evadeAdd 합산 (상한 30%) */\n  c.evade = Math.max(0, Math.min(30, (eq.evade || 0) + (Number(m.evadeAdd) || 0)));")
rep('combatPower aspd?', "  c.combatPower = Math.max(1, Math.round(c.atk * 24 + c.def * 32 + c.hpMax * 0.96 + c.mpMax * 0.4 + c.crit * 8 + c.skillPow * 5.2 + c.hit * 3 + c.dr * 120 + c.mr * 0.8 + (c.regen + c.mpRegen) * 4 + c.leech * 8 + (c.potionPct || 0) * 3.5 + (c.drIgnore || 0) * 18 + (c.evade || 0) * 11));   // v5.6.26: 세공 신규 3종 반영",
    "  c.combatPower = Math.max(1, Math.round(c.atk * 24 + c.def * 32 + c.hpMax * 0.96 + c.mpMax * 0.4 + c.crit * 8 + c.skillPow * 5.2 + c.hit * 3 + c.dr * 120 + c.mr * 0.8 + (c.regen + c.mpRegen) * 4 + c.leech * 8 + (c.potionPct || 0) * 3.5 + (c.drIgnore || 0) * 18 + (c.evade || 0) * 11));   // v5.6.26: 세공 신규 3종 반영 · v5.6.32: hit·evade·aspdPts 반영 확인")

# ════════════════════════════════════════════════════════════════════════
# 7) 명중(HIT) 표기 (#76522 · #76531 · #76542) — 좌상단 미니 상태창 + D안 장비 휠
# ════════════════════════════════════════════════════════════════════════
rep('mini statline HIT',
    "    const stHtml = '<span class=\"st\" data-tip=\"전투력 — 종합 전투력\"><i class=\"jiu-si\" style=\"--i:6\"></i><b>' + (c.combatPower || 0).toLocaleString('en-US') + '</b></span>' +\n      '<span class=\"st\" data-tip=\"공격력 (칼)' + (atkPlus ? ' — 그림자 분신 내장 패시브 +' + atkPlus : '') + '\"><i class=\"jiu-si\" style=\"--i:7\"></i><b>' + ((c.atk || 0) + atkPlus) + '</b></span>' +\n      '<span class=\"st\" data-tip=\"방어력 / -AC (투구)\"><i class=\"jiu-si\" style=\"--i:8\"></i><b>' + ac + '</b></span>' +\n      '<span class=\"st\" data-tip=\"마법방어 MR (마법사 모자)\"><i class=\"jiu-si\" style=\"--i:10\"></i><b>' + mrV + '</b></span>';",
    "    const hitV = Math.round(c.hit || 0);\n    const stHtml = '<span class=\"st\" data-tip=\"전투력 — 종합 전투력\"><i class=\"jiu-si\" style=\"--i:6\"></i><b>' + (c.combatPower || 0).toLocaleString('en-US') + '</b></span>' +\n      '<span class=\"st\" data-tip=\"공격력 (칼)' + (atkPlus ? ' — 그림자 분신 내장 패시브 +' + atkPlus : '') + '\"><i class=\"jiu-si\" style=\"--i:7\"></i><b>' + ((c.atk || 0) + atkPlus) + '</b></span>' +\n      '<span class=\"st\" data-tip=\"방어력 / -AC (투구)\"><i class=\"jiu-si\" style=\"--i:8\"></i><b>' + ac + '</b></span>' +\n      '<span class=\"st st-hit\" data-tip=\"명중 (HIT) — 높을수록 레벨 차 MISS 를 상쇄 (1포인트 = +2.5%p)\"><img class=\"st-hitico\" src=\"assets/icons/stat_hit_512.webp?v=5632\" alt=\"\" draggable=\"false\"><b>' + hitV + '</b></span>' +\n      '<span class=\"st\" data-tip=\"마법방어 MR (마법사 모자)\"><i class=\"jiu-si\" style=\"--i:10\"></i><b>' + mrV + '</b></span>';   /* v5.6.32 #76522·#76531·#76542: 🎯 명중(HIT) 풀컬러 아이콘 + 수치 정식 표기 */")
rep('mini statline HIT css',
    ".mini-status .ms-statline .st{gap:2px}",
    ".mini-status .ms-statline .st{gap:2px}\n.mini-status .ms-statline .st-hit .st-hitico{width:1.15em;height:1.15em;display:inline-block;vertical-align:-.2em;object-fit:contain;flex:0 0 auto;filter:drop-shadow(0 1px 2px rgba(0,0,0,.95))}   /* v5.6.32: 명중(HIT) 풀컬러 스탯 아이콘 */")
rep('gw stats HIT',
    "'<div class=\"gw-cp\" style=\"border:0;margin:2px 0 0;padding:5px 0 0;border-top:1px solid rgba(200,155,60,.3)\"><span>ATK ' + c.atk + ' · DEF ' + c.def + '</span><span>HP ' + c.hpMax + '</span></div>';",
    "'<div class=\"gw-cp gw-sum4\" style=\"border:0;margin:2px 0 0;padding:5px 0 0;border-top:1px solid rgba(200,155,60,.3)\"><span>ATK ' + c.atk + ' · DEF ' + c.def + '</span><span><img class=\"gw-hitico\" src=\"assets/icons/stat_hit_512.webp?v=5632\" alt=\"\" draggable=\"false\">HIT ' + Math.round(c.hit || 0) + ' · HP ' + c.hpMax + '</span></div>';   /* v5.6.32 #76522·#76531: ATK · DEF · HIT · HP */", count=2)
rep('gw hit icon css',
    "#gearWheel .gw-stats{position:absolute;left:14px;top:50%;transform:translateY(-50%);width:158px;display:flex;flex-direction:column;gap:5px;pointer-events:auto;",
    "#gearWheel .gw-stats .gw-hitico{width:12px;height:12px;object-fit:contain;vertical-align:-2px;margin-right:2px;filter:drop-shadow(0 1px 2px rgba(0,0,0,.9))}\n#gearWheel .gw-stats{position:absolute;left:14px;top:50%;transform:translateY(-50%);width:158px;display:flex;flex-direction:column;gap:5px;pointer-events:auto;")

# ════════════════════════════════════════════════════════════════════════
# 8) 리니지W식 레벨 차 + 명중(HIT) MISS 공식 (#76557 · #76566) + 일반 몹 레벨 차 피격 증폭 (#76672)
# ════════════════════════════════════════════════════════════════════════
rep('MISS formula in dealAllyHit',
    "  /* v4.7 각성자 — HP 30%↓ 각성: ATK +20%·치명타 +10%·공속 +15% */\n  const aw = isAwakened(u);",
    "  /* ═══ v5.6.32 (#76557 · #76566): 리니지W식 «레벨 차 + 명중(HIT)» MISS 공식 ═══\n"
    "     +0~2렙 95~100% · +5렙 ~75% · +10~15렙 ~30~45% · hitAdd 1포인트 = +2.5%p 상쇄 · 빗나가면 MISS 플로팅 텍스트 */\n"
    "  try {\n"
    "    const _mc = v5632HitChance(c, e);\n"
    "    if (_mc < 1 && Math.random() >= _mc) {\n"
    "      const _ehM = MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) * 0.62 : 0.6;\n"
    "      spawnFloater(e.x + rand(-0.05, 0.05), _ehM, e.z, 'MISS', 'miss', '#b8c4d6', e.id);\n"
    "      state.missN = (state.missN || 0) + 1;\n"
    "      state.lastMiss = { at: Date.now(), kind: e.variant || e.kind, enemyLv: e.enemyLvl, allyLv: c.lv, chancePct: +(_mc * 100).toFixed(1), hit: c.hit || 0, isSkill: !!isSkill };\n"
    "      try { e._missT = Date.now(); } catch (eM) {}\n"
    "      return;\n"
    "    }\n"
    "  } catch (errMiss) {}\n"
    "  /* v4.7 각성자 — HP 30%↓ 각성: ATK +20%·치명타 +10%·공속 +15% */\n  const aw = isAwakened(u);")
rep('level gap amp in damageAlly signature',
    "function damageAlly(u, raw) {\n  if (u && u.x != null && safeZoneAtWorld(u.x, u.z)) return;   // v5.6.12: 마을 안전구역 안 아군 피해 0 (평화)",
    "function damageAlly(u, raw, atkLv) {\n  if (u && u.x != null && safeZoneAtWorld(u.x, u.z)) return;   // v5.6.12: 마을 안전구역 안 아군 피해 0 (평화)")
rep('level gap amp in damageAlly dmg',
    "  const dmg = Math.max(1, Math.round((raw - c.def * 0.8) * (1 - (c.dr || 0)) * (1 - (c.mr || 0) / 100)));",
    "  /* v5.6.32 #76672: 몹 레벨 > 아군 레벨이면 레벨당 피격 피해 +6%/Lv (상한 +120%) — 저렙이 고렙 사냥터에서 버티는 버그 해결 */\n  let _lvAmp = 1;\n  if (atkLv != null && c.lv != null) { const _gap = (Number(atkLv) || 1) - (Number(c.lv) || 1); if (_gap > 0) _lvAmp = 1 + Math.min(1.2, _gap * 0.06); }\n  const dmg = Math.max(1, Math.round((raw * _lvAmp - c.def * 0.8) * (1 - (c.dr || 0)) * (1 - (c.mr || 0) / 100)));\n  if (_lvAmp > 1) { try { state.lastLvAmp = { at: Date.now(), allyLv: c.lv, enemyLv: atkLv, amp: +_lvAmp.toFixed(3), raw: Math.round(raw), dmg: dmg }; } catch (eLA) {} }")
rep('damageAlly basic call atkLv',
    "  damageAlly(t, e.atk * rand(0.9, 1.1));",
    "  damageAlly(t, e.atk * rand(0.9, 1.1), e.enemyLvl);   /* v5.6.32 #76672: 몹 레벨 차 피격 증폭 */")
rep('damageAlly telegraph call atkLv',
    "          for (const u of partyUnits) { if (!u || !u.alive) continue; if (Math.hypot(u.x - T.x, u.z - T.z) <= T.radius) { hitN++; try { damageAlly(u, raw); } catch (err) {} } }",
    "          for (const u of partyUnits) { if (!u || !u.alive) continue; if (Math.hypot(u.x - T.x, u.z - T.z) <= T.radius) { hitN++; try { damageAlly(u, raw, T.e.enemyLvl); } catch (err) {} } }   /* v5.6.32 #76672: 광역 예고 타격도 몹 레벨 차 증폭 */")

# MISS 도우미 함수 — dealAllyHit 바로 위에 삽입
rep('v5632HitChance helper',
    "function dealAllyHit(u, e, isSkill, dmgScale) {",
    "/* ───────────── v5.6.32 (#76557 · #76566): 리니지W식 «레벨 차 + 명중(HIT)» MISS 확률 ─────────────\n"
    "   gap = 몹 Lv − 아군 Lv · gap≤0 100% · +1 98% · +2 95% · +3~5 95→75% · +6~10 75→45% · +11~15 45→30% · 그 이상 하한 10%.\n"
    "   hitAdd 1포인트 = +2.5%p 상쇄(최대 100%). */\n"
    "function v5632HitChance(c, e) {\n"
    "  const lv = (c && c.lv) || 1, elv = (e && e.enemyLvl) || 1;\n"
    "  const gap = elv - lv;\n"
    "  let base;\n"
    "  if (gap <= 0) base = 1;\n"
    "  else if (gap === 1) base = 0.98;\n"
    "  else if (gap === 2) base = 0.95;\n"
    "  else if (gap <= 5) base = 0.95 - ((gap - 2) / 3) * 0.20;\n"
    "  else if (gap <= 10) base = 0.75 - ((gap - 5) / 5) * 0.30;\n"
    "  else base = Math.max(0.10, 0.45 - (gap - 10) * 0.03);\n"
    "  const hitBonus = (c && c.hit) ? Number(c.hit) * 0.025 : 0;\n"
    "  return Math.max(0.05, Math.min(1, base + hitBonus));\n"
    "}\n"
    "function dealAllyHit(u, e, isSkill, dmgScale) {")

# ════════════════════════════════════════════════════════════════════════
# 9) 직업별 무기 착용 제한 (#76498 · #76510)
# ════════════════════════════════════════════════════════════════════════
rep('weapon restriction helpers',
    "function equipItem(itemId, cid) {",
    "/* ───────────── v5.6.32 (#76498 · #76510): 직업별 무기 착용 제한 ─────────────\n"
    "   궁수=활/석궁 · 마법사=지팡이/오브/보주 · 기사·전사·군주(창병·검성 포함)=검/대검/창/도끼(+철퇴·망치·낫) · 암살자/도적=단검/한손검/쌍검.\n"
    "   [자동 장착] · [전원 자동 장착] · 수동 [장착] 모두 검증. */\n"
    "function v5632WeaponAff(it) {\n"
    "  const n = String((it && it.name) || '');\n"
    "  const a = gearAff('weapon', n);\n"
    "  if (a === 'mace') {\n"
    "    if (/창|투창|미늘창|할버드|장창/.test(n)) return 'spear';\n"
    "    if (/도끼/.test(n)) return 'axe';\n"
    "    return 'blunt';\n"
    "  }\n"
    "  if (a === 'sword') return /대검/.test(n) ? 'greatsword' : 'sword';\n"
    "  return a;   /* dagger · bow · staff */\n"
    "}\n"
    "function v5632WeaponGroupOf(c) {\n"
    "  if (!c) return null;\n"
    "  const k = c.key;\n"
    "  if (k === 'karina') return 'warrior';   /* 네크로맨서 카리나 — 기본 근접 무기군 */\n"
    "  const mc = (typeof motionClassOf === 'function') ? motionClassOf(k) : 'melee';\n"
    "  if (mc === 'archer') return 'archer';\n"
    "  if (mc === 'mage') return 'mage';\n"
    "  if (mc === 'seiren') return 'rogue';\n"
    "  return 'warrior';   /* melee · saint(검성) · lancer(창병) */\n"
    "}\n"
    "const V5632_WEAPON_ALLOW = {\n"
    "  archer:  { label: '궁수', allow: ['bow'], text: '활 / 석궁' },\n"
    "  mage:    { label: '마법사', allow: ['staff'], text: '지팡이 / 오브·보주' },\n"
    "  warrior: { label: '기사·전사·군주', allow: ['sword', 'greatsword', 'spear', 'axe', 'blunt'], text: '검 / 대검 / 창 / 도끼' },\n"
    "  rogue:   { label: '암살자·도적', allow: ['dagger', 'sword'], text: '단검 / 한손검 / 쌍검' },\n"
    "};\n"
    "function v5632WeaponAllowed(c, it) {\n"
    "  if (!it || it.slot !== 'weapon') return true;\n"
    "  const g = v5632WeaponGroupOf(c); const rule = V5632_WEAPON_ALLOW[g];\n"
    "  if (!rule) return true;\n"
    "  const aff = v5632WeaponAff(it);\n"
    "  if (rule.allow.indexOf(aff) >= 0) return true;\n"
    "  /* 암살자/도적: 한손검(대검 제외 sword) 허용 — 이미 allow 에 sword 포함(대검은 greatsword 로 분류) */\n"
    "  return false;\n"
    "}\n"
    "function v5632WeaponDeny(c, it) {\n"
    "  const g = v5632WeaponGroupOf(c); const rule = V5632_WEAPON_ALLOW[g] || { label: '직업', text: '' };\n"
    "  try { toast((c ? c.name : '') + ' — ' + rule.label + ' 직업은 [' + (it ? it.name : '') + '] 을(를) 착용할 수 없어요 (' + rule.text + ' 전용)', ''); } catch (e) {}\n"
    "  return { ok: false, reason: 'job_weapon', cid: c ? c.id : null, item: it ? it.name : null, group: g, allowed: rule.allow.slice() };\n"
    "}\n"
    "function equipItem(itemId, cid) {")
rep('equipItem weapon check',
    "  const it = save.inv[idx];\n  if (!save.equip[cid]) save.equip[cid] = {};\n  const map = save.equip[cid];\n  save.inv.splice(idx, 1);",
    "  const it = save.inv[idx];\n  if (!v5632WeaponAllowed(comp, it)) return v5632WeaponDeny(comp, it);   /* v5.6.32 #76498·#76510: 직업별 무기 제한 */\n  if (!save.equip[cid]) save.equip[cid] = {};\n  const map = save.equip[cid];\n  save.inv.splice(idx, 1);")
rep('autoEquipBest weapon filter',
    "    for (const it of save.inv) {\n      if (it.slot !== slot) continue;\n      const sc = gearScoreOf(it);\n      if (sc > bestScore + 1e-6) { bestScore = sc; best = it; }\n    }\n    if (best) {\n      const idx = save.inv.indexOf(best);\n      if (idx >= 0) save.inv.splice(idx, 1);\n      if (map[slot]) save.inv.push(map[slot]);\n      map[slot] = best;\n      equipped.push({ slot, slotName: GEAR_SLOTS[slot].name, id: best.id, name: best.name, rarity: best.rarity, score: bestScore });\n    }",
    "    for (const it of save.inv) {\n      if (it.slot !== slot) continue;\n      if (slot === 'weapon' && !v5632WeaponAllowed(comp, it)) continue;   /* v5.6.32 #76498: 직업 무기 제한 — 자동 장착 제외 */\n      const sc = gearScoreOf(it);\n      if (sc > bestScore + 1e-6) { bestScore = sc; best = it; }\n    }\n    if (best) {\n      const idx = save.inv.indexOf(best);\n      if (idx >= 0) save.inv.splice(idx, 1);\n      if (map[slot]) save.inv.push(map[slot]);\n      map[slot] = best;\n      equipped.push({ slot, slotName: GEAR_SLOTS[slot].name, id: best.id, name: best.name, rarity: best.rarity, score: bestScore });\n    }")
rep('autoEquipAll weapon filter',
    "      for (const it of save.inv) {\n        if (it.slot !== slot) continue;\n        const sc = gearScoreOf(it);\n        if (sc > bestScore + 1e-6) { bestScore = sc; best = it; }\n      }",
    "      for (const it of save.inv) {\n        if (it.slot !== slot) continue;\n        if (slot === 'weapon' && !v5632WeaponAllowed(comp, it)) continue;   /* v5.6.32 #76498: 직업 무기 제한 */\n        const sc = gearScoreOf(it);\n        if (sc > bestScore + 1e-6) { bestScore = sc; best = it; }\n      }")

# ════════════════════════════════════════════════════════════════════════
# 10) localStorage 영구 보스 쿨타임 respawnAtMs (#76280) — L12768 맵 이동/새로고침 초기화 제거
# ════════════════════════════════════════════════════════════════════════
rep('save migrate bossRespawnAtMs',
    "  if (!Number.isFinite(s.bossCdUntil.boss_catacomb)) s.bossCdUntil.boss_catacomb = 0;",
    "  if (!Number.isFinite(s.bossCdUntil.boss_catacomb)) s.bossCdUntil.boss_catacomb = 0;\n  /* v5.6.32 #76280: 보스 리스폰 절대시각 respawnAtMs — 맵 이동·새로고침 뒤에도 쿨타임 100% 유지 */\n  if (!s.bossRespawnAtMs || typeof s.bossRespawnAtMs !== 'object' || Array.isArray(s.bossRespawnAtMs)) s.bossRespawnAtMs = {};\n  for (const _rk of Object.keys(s.bossCdUntil)) { const _rv = Math.floor(Number(s.bossCdUntil[_rk])); if (Number.isFinite(_rv) && _rv > 0 && !(Number(s.bossRespawnAtMs[_rk]) > 0)) s.bossRespawnAtMs[_rk] = _rv; }")
rep('BOSS kill write respawnAtMs',
    "      try { if (!save.bossCdUntil || typeof save.bossCdUntil !== 'object') save.bossCdUntil = {}; save.bossCdUntil[state.map] = Date.now() + state.roomBossT * 1000; saveNow(); } catch (e) {}",
    "      try { if (!save.bossCdUntil || typeof save.bossCdUntil !== 'object') save.bossCdUntil = {}; if (!save.bossRespawnAtMs || typeof save.bossRespawnAtMs !== 'object') save.bossRespawnAtMs = {}; const _ra = Date.now() + state.roomBossT * 1000; save.bossCdUntil[state.map] = _ra; save.bossRespawnAtMs[state.map] = _ra; saveNow(); } catch (e) {}   /* v5.6.32 #76280: respawnAtMs 영구 시각 저장 */")
rep('CONT boss kill write respawnAtMs',
    "      save.contBossCd[contBossKey(state.map, _cdef)] = Date.now() + _csec * 1000;\n      saveNow();",
    "      save.contBossCd[contBossKey(state.map, _cdef)] = Date.now() + _csec * 1000;\n      if (!save.bossRespawnAtMs || typeof save.bossRespawnAtMs !== 'object') save.bossRespawnAtMs = {}; save.bossRespawnAtMs[state.map + ':' + _cdef.kind] = Date.now() + _csec * 1000;\n      saveNow();   /* v5.6.32 #76280: respawnAtMs 영구 시각 저장 */")
rep('applyMap roomBossT from respawnAtMs',
    "  if (key === 'boss_island' || key === 'boss_catacomb') {\n    const until = Number(save && save.bossCdUntil && save.bossCdUntil[key]) || 0;\n    const rem = Math.max(0, (until - Date.now()) / 1000);\n    state.roomBossT = rem > 0 ? rem : 0.3;\n  } else state.roomBossT = 0;",
    "  if (key === 'boss_island' || key === 'boss_catacomb') {\n    /* v5.6.32 #76280: respawnAtMs(절대시각) 우선 — 새로고침·맵 이동에도 남은 시간 유지 */\n    const until = Math.max(Number(save && save.bossRespawnAtMs && save.bossRespawnAtMs[key]) || 0, Number(save && save.bossCdUntil && save.bossCdUntil[key]) || 0);\n    const rem = Math.max(0, (until - Date.now()) / 1000);\n    state.roomBossT = rem > 0 ? rem : 0.3;\n    state.lastBossCdRestore = { map: key, until: until, remainSec: +rem.toFixed(1), at: Date.now() };\n  } else state.roomBossT = 0;")
rep('placePartyAt bossRespawnT persist',
    "  resetFieldSpawner();\n  recallSummons();\n  state.bossRespawnT = 0;\n  updatePortalPos();",
    "  resetFieldSpawner();\n  recallSummons();\n  /* v5.6.32 #76280 (#12768): 맵 이동 시 쿨타임 초기화(0) 폐기 — localStorage respawnAtMs 의 남은 시간으로 복원 */\n  { let _ra = 0; try { _ra = Number(save && save.bossRespawnAtMs && save.bossRespawnAtMs[state.map]) || 0; } catch (eRA) {}\n    const _rem = Math.max(0, (_ra - Date.now()) / 1000); state.bossRespawnT = _rem; state.bossRespawnAtMs = _ra || null; }\n  updatePortalPos();")
rep('killEnemy legacy boss branch respawnAtMs',
    "      state.bossKills = (state.bossKills || 0) + 1; state.bossRespawnT = BOSS.respawn;",
    "      state.bossKills = (state.bossKills || 0) + 1; state.bossRespawnT = BOSS.respawn;\n      try { if (!save.bossRespawnAtMs || typeof save.bossRespawnAtMs !== 'object') save.bossRespawnAtMs = {}; save.bossRespawnAtMs[state.map] = Date.now() + BOSS.respawn * 1000; saveNow(); } catch (eRB) {}")

# ════════════════════════════════════════════════════════════════════════
# 11) 📜 망각의 주문서 (#76093 · #76097 · #76100) — 아이콘 · 아린 상점 · 공용 스킬 삭제
# ════════════════════════════════════════════════════════════════════════
rep('scroll icon map oblivion',
    "function v5629ScrollIconHtml(it) {\n  if (it.key === 'tele') return '<img src=\"assets/icons/scroll_teleport_256.webp?v=5629\" alt=\"\" draggable=\"false\" style=\"width:100%;height:100%;object-fit:contain\">';",
    "function v5629ScrollIconHtml(it) {\n  /* v5.6.32 #76093: 📜 망각의 주문서 전용 풀컬러 아이콘 */\n  if (it.key === 'oblivion') return '<img src=\"assets/icons/scroll_oblivion_512.webp?v=5632\" alt=\"\" draggable=\"false\" style=\"width:100%;height:100%;object-fit:contain\">';\n  if (it.key === 'tele') return '<img src=\"assets/icons/scroll_teleport_256.webp?v=5629\" alt=\"\" draggable=\"false\" style=\"width:100%;height:100%;object-fit:contain\">';")
rep('scroll held oblivion',
    "function v5629ScrollHeld(key) {\n  if (!save) return 0;\n  if (key === 'tele') return save.teleportScrolls || 0;",
    "function v5629ScrollHeld(key) {\n  if (!save) return 0;\n  if (key === 'oblivion') return save.oblivionScrolls || 0;   /* v5.6.32: 망각의 주문서 보유 수 */\n  if (key === 'tele') return save.teleportScrolls || 0;")
rep('scroll shop header 6종→7종',
    "  html += '<div class=\"ns-sec\">주문서 · 세공석 6종 <small>탭하면 즉시 구매' + (disc < 1 ? ' · [지인 할인 10%] 자동 적용' : '') + '</small></div>';",
    "  html += '<div class=\"ns-sec\">주문서 · 세공석 7종 <small>탭하면 즉시 구매' + (disc < 1 ? ' · [지인 할인 10%] 자동 적용' : '') + '</small></div>';   /* v5.6.32: 망각의 주문서 추가 */")
rep('scroll shop note',
    "  html += '<div class=\"ns-note\">귀환 40 · 순간이동 100 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘",
    "  html += '<div class=\"ns-note\">귀환 40 · 순간이동 100 · 망각의 주문서 30,000 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘")
rep('buy scroll oblivion',
    "  if (key === 'tele') save.teleportScrolls = (save.teleportScrolls || 0) + 1;\n  else if (key === 'return') save.returnScrolls = (save.returnScrolls || 0) + 1;",
    "  if (key === 'oblivion') save.oblivionScrolls = (save.oblivionScrolls || 0) + 1;   /* v5.6.32: 📜 망각의 주문서 */\n  else if (key === 'tele') save.teleportScrolls = (save.teleportScrolls || 0) + 1;\n  else if (key === 'return') save.returnScrolls = (save.returnScrolls || 0) + 1;")

# 망각 기능 + UI (스킬북 탭 상단 섹션 + 클릭 처리 + API)
rep('v5631 forget skill module',
    "/* ── 5) 공용 스킬 시전 (일반·매직·희귀·영웅·전설) ── */\nfunction v5631SkillDef(id) {",
    "/* ── 4b) v5.6.32 (#76093·#76097·#76100): 📜 망각의 주문서 — 공용 스킬 1개 망각 (전설/히든 고유 1번 칸 제외!) ── */\n"
    "var V5632_FORGET_ARM = null;\n"
    "function v5632LearnableShared(c) {\n"
    "  /* 망각 가능 = v5631 공용 학습 맵(save.v5631Skills[c.id])에 실제로 저장된 공용 스킬만 — 고유(unique) 스킬·전용 스킬은 애초에 이 맵에 없으므로 제외 */\n"
    "  var m = v5631SkillMap(false); var row = (m && m[c && c.id]) || {};\n"
    "  var out = [];\n"
    "  for (var id in row) { if (row[id] && V5631_BY_ID[id] && V5631_BY_ID[id].tier !== 'unique') out.push(V5631_BY_ID[id]); }\n"
    "  return out;\n"
    "}\n"
    "function v5632ForgetShared(c, skillId) {\n"
    "  if (!save || !c) return { ok: false, reason: 'no_comp' };\n"
    "  var sk = V5631_BY_ID[skillId];\n"
    "  if (!sk) return { ok: false, reason: 'no_skill' };\n"
    "  if (sk.tier === 'unique') { try { toast('전설·히든 고유 스킬은 망각할 수 없습니다', ''); } catch (e1) {} return { ok: false, reason: 'unique' }; }\n"
    "  var m = v5631SkillMap(false); var row = (m && m[c.id]) || {};\n"
    "  if (!row[skillId]) { try { toast('이 캐릭터가 습득한 공용 스킬이 아닙니다', ''); } catch (e2) {} return { ok: false, reason: 'not_learned' }; }\n"
    "  var have = Number(save.oblivionScrolls) || 0;\n"
    "  if (have < 1) { try { toast('📜 망각의 주문서가 없습니다 — ③ 백은의 성채 주문서 상인 아린에게서 구매하세요', ''); } catch (e3) {} return { ok: false, reason: 'no_scroll', need: 1, have: have }; }\n"
    "  save.oblivionScrolls = have - 1;\n"
    "  delete row[skillId];\n"
    "  if (m && m[c.id]) m[c.id] = row;\n"
    "  /* 시전 쿨다운 잔여 제거 + 재계산 */\n"
    "  try { var u = partyUnits.find(function (x) { return x && x.comp && x.comp.id === c.id; }); if (u && u.heroCd) delete u.heroCd[skillId]; } catch (e4) {}\n"
    "  try { recalcComp(c); } catch (e5) {}\n"
    "  try { if (typeof updateMiniStatus === 'function') updateMiniStatus(); } catch (e6) {}\n"
    "  try { saveNow(); updateHud(); } catch (e7) {}\n"
    "  try { toast(c.name + ' — 「' + sk.name + '」 망각 (📜 주문서 1장 소모 · 남은 주문서 ' + (save.oblivionScrolls || 0) + '장)', 'gold'); } catch (e8) {}\n"
    "  V5632_FORGET_ARM = null;\n"
    "  return { ok: true, cid: c.id, skillId: skillId, name: sk.name, left: save.oblivionScrolls || 0 };\n"
    "}\n"
    "function v5632ForgetSectionHtml(c) {\n"
    "  if (!c) return '';\n"
    "  var list = v5632LearnableShared(c);\n"
    "  var have = Number(save.oblivionScrolls) || 0;\n"
    "  var html = '<div class=\"v5631-bag-sec v5632-forget-sec\" style=\"color:#c07cff\">📜 망각의 주문서 — 습득한 공용 스킬 <span style=\"opacity:.75;font-weight:800\">' + list.length + '</span><i></i><small>보유 주문서 ×' + have + '</small></div>';\n"
    "  if (!list.length) html += '<div class=\"empty-small\" style=\"padding:4px 2px\">' + escHtml(c.name) + ' 이(가) 습득한 공용 스킬이 없습니다 · 전설/히든 고유 스킬은 망각 불가</div>';\n"
    "  for (var i = 0; i < list.length; i++) {\n"
    "    var sk = list[i]; var tm = V5631_TIER[sk.tier] || { name: sk.tier, color: '#cfd6e2' };\n"
    "    var armed = (V5632_FORGET_ARM === c.id + ':' + sk.id);\n"
    "    var can = have > 0;\n"
    "    html += '<div class=\"v5631-brow learned v5632-forget-row\" data-v5632-forget-row=\"' + sk.id + '\" style=\"--vc:' + (tm.color || '#c07cff') + '\">' +\n"
    "      '<img class=\"bic\" src=\"' + sk.icon + '\" alt=\"\" draggable=\"false\">' +\n"
    "      '<div class=\"v5631-btx\"><div class=\"v5631-bnm\">' + escHtml(sk.name) + ' <small>' + escHtml(tm.name) + ' · ' + escHtml(sk.jobText) + '</small></div>' +\n"
    "      '<div class=\"v5631-bsub\">망각하면 이 캐릭터의 스킬 슬롯에서 사라집니다 (스킬북은 환급되지 않음)</div></div>' +\n"
    "      '<button class=\"v5631-bbtn' + (armed ? ' armed' : '') + '\" type=\"button\" data-v5632-forget=\"' + sk.id + '\"' + (can ? '' : ' disabled') + '>' + (armed ? '한 번 더 누르면 망각' : (can ? '📜 망각' : '주문서 없음')) + '</button></div>';\n"
    "  }\n"
    "  return html;\n"
    "}\n"
    "/* ── 5) 공용 스킬 시전 (일반·매직·희귀·영웅·전설) ── */\nfunction v5631SkillDef(id) {")
rep('books tab forget section inject',
    "  html += '<div class=\"empty-small\" style=\"padding:5px 2px\">캐릭터를 고른 뒤 [배우기] → 스킬북 1권 소모 · 해당 클래스 스킬 습득 · 4칸 스킬 슬롯에 자동 장착 (캐릭터당 3칸)</div>';\n  var tiers = ['common', 'uncommon', 'rare', 'epic', 'legend'];",
    "  html += '<div class=\"empty-small\" style=\"padding:5px 2px\">캐릭터를 고른 뒤 [배우기] → 스킬북 1권 소모 · 해당 클래스 스킬 습득 · 4칸 스킬 슬롯에 자동 장착 (캐릭터당 3칸)</div>';\n  try { html += v5632ForgetSectionHtml(c); } catch (eF) {}   /* v5.6.32: 📜 망각의 주문서 섹션 */\n  var tiers = ['common', 'uncommon', 'rare', 'epic', 'legend'];")
rep('forget click handler',
    "    var btn = tg.closest('[data-v5631-learn]');\n    if (btn) {",
    "    var fbtn = tg.closest('[data-v5632-forget]');\n"
    "    if (fbtn) {\n"
    "      try {\n"
    "        var fc = compById(state.bagWearer || 'karina'); if (!fc) return;\n"
    "        var sid = fbtn.dataset.v5632Forget; var key = fc.id + ':' + sid;\n"
    "        if (V5632_FORGET_ARM !== key) { V5632_FORGET_ARM = key; v5631AfterLearn(); return; }\n"
    "        V5632_FORGET_ARM = null;\n"
    "        v5632ForgetShared(fc, sid); v5631AfterLearn();\n"
    "      } catch (eFG) {}\n"
    "      return;\n"
    "    }\n"
    "    var btn = tg.closest('[data-v5631-learn]');\n    if (btn) {")
rep('learn also clears forget arm', "      var r = v5631Learn(c, btn.dataset.v5631Book);\n      if (r && r.ok) {",
    "      V5632_FORGET_ARM = null;\n      var r = v5631Learn(c, btn.dataset.v5631Book);\n      if (r && r.ok) {")
rep('forget css',
    "/* ── 10) [내 아이템] 가방 — 스킬북 탭 + [배우기] ── */",
    "/* v5.6.32 #76093: 망각의 주문서 섹션 버튼 스타일 */\n.v5632-forget-sec{margin-top:2px}\n.v5631-bbtn.armed{background:linear-gradient(180deg,#7a2d5a,#4a1836);border-color:#ff8ad1;color:#ffe1f4}\n.v5632-forget-row .v5631-bsub{color:#c9b7e6}\n/* ── 10) [내 아이템] 가방 — 스킬북 탭 + [배우기] ── */")
rep('forget API',
    "        learn: function (cid, bookId) { var c = compById(cid); if (!c) return { error: 'no_comp' }; var r = v5631Learn(c, bookId); v5631AfterLearn(); return r; },",
    "        learn: function (cid, bookId) { var c = compById(cid); if (!c) return { error: 'no_comp' }; var r = v5631Learn(c, bookId); v5631AfterLearn(); return r; },\n        forget: function (cid, skillId) { var c = compById(cid); if (!c) return { error: 'no_comp' }; var r = v5632ForgetShared(c, skillId); v5631AfterLearn(); return r; },\n        forgetList: function (cid) { var c = compById(cid); if (!c) return null; return { cid: c.id, name: c.name, scrolls: save ? (save.oblivionScrolls || 0) : 0, list: v5632LearnableShared(c).map(function (s) { return { id: s.id, name: s.name, tier: s.tier }; }) }; },")

# ════════════════════════════════════════════════════════════════════════
# 12) 이름표 z-index 오클루전 (#76712 부수) — 아군 이름표가 적 이름표 «뒤»에 겹침
# ════════════════════════════════════════════════════════════════════════
rep('plate z-index css',
    ".plate.summon{width:44px;margin-left:-22px}",
    ".plate.enemy{z-index:1}.plate.summon{z-index:2}.plate.ally{z-index:3}.plate.npc{z-index:2}   /* v5.6.32 #76712: 좌상단 아군 이름표가 해골 병사 이름표 «뒤»에 겹치는 오클루전 정리 — 아군 항상 위 */\n.plate.summon{width:44px;margin-left:-22px}")
rep('plate hh real height',
    "    items.push({ el: u.plateEl, px, py, boss: false, ally: true, rank: 0, hw: (u.plateW || 46), hh: 31 });",
    "    { let _hhA = 31; try { const _ah = Math.ceil(u.plateEl.offsetHeight || 0); if (_ah > 0) _hhA = Math.max(31, _ah + 2); } catch (eHH) {}\n      items.push({ el: u.plateEl, px, py, boss: false, ally: true, rank: 0, hw: (u.plateW || 46), hh: _hhA }); }")
rep('plate hh enemy real height',
    "    items.push({ el: e.plateEl, px, py, boss, ally: false, rank: boss ? 2 : 3, hw: Math.max(boss ? 57 : (elite ? 53 : 46), e.plateW || 46), hh: boss ? 35 : (elite ? 30 : 27) });",
    "    { let _hhE = boss ? 35 : (elite ? 30 : 27); try { const _eh = Math.ceil(e.plateEl.offsetHeight || 0); if (_eh > 0) _hhE = Math.max(_hhE, _eh + 2); } catch (eHH2) {}\n      items.push({ el: e.plateEl, px, py, boss, ally: false, rank: boss ? 2 : 3, hw: Math.max(boss ? 57 : (elite ? 53 : 46), e.plateW || 46), hh: _hhE }); }")
# 아군 이름표가 적과 겹치게 클램프될 때: 가로로 회피 시도 (겹침 0)
rep('plate overlap clamp sidestep',
    "    /* 앵커(머리 위 it.py) 보다 아래로는 절대 내리지 않는다 — 겹침 분리도 위로만 */\n    if (y > it.py + 2) y = it.py + 2;\n    if (y - ch < 4) y = 4 + ch;\n    y = Math.min(y, it.py + 2, H - 4);\n    placed.push({ x, y, hw: cw, hh: ch });",
    "    /* 앵커(머리 위 it.py) 보다 아래로는 절대 내리지 않는다 — 겹침 분리도 위로만 */\n    if (y > it.py + 2) y = it.py + 2;\n    if (y - ch < 4) y = 4 + ch;\n    y = Math.min(y, it.py + 2, H - 4);\n    /* v5.6.32 #76712: 위로 밀 공간이 없어 클램프로 앵커에 되돌아온 뒤에도 겹치면 좌우로 비켜 배치 (아군 이름표 뒤에 적 이름·숫자 겹침 0) */\n    if (hitAt(x, y)) {\n      for (let sx = 1; sx <= 3 && hitAt(x, y); sx++) {\n        for (const sgn of [1, -1]) {\n          const nx2 = clamp(x + sgn * (cw + 10) * sx, cw + 2, W - cw - 2);\n          if (Math.abs(nx2 - x) < 4) continue;\n          if (!hitAt(nx2, y)) { x = nx2; break; }\n        }\n      }\n    }\n    placed.push({ x, y, hw: cw, hh: ch });")

# ════════════════════════════════════════════════════════════════════════
# 13) API — v5632 검증 훅
# ════════════════════════════════════════════════════════════════════════
rep('v5632 API',
    "boot();\n})();\n</script>",
    "/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */\n"
    "(function () {\n"
    "  function attach() {\n"
    "    try {\n"
    "      const A = window.__JIU3D__; if (!A) return;\n"
    "      A.v5632 = {\n"
    "        version: 'v5.6.32',\n"
    "        info: () => ({ version: 'v5.6.32', title: document.title, badge: (document.querySelector('.hud-chip .hud-badge') || {}).textContent || null }),\n"
    "        hitChance: (lv, elv, hit) => +(v5632HitChance({ lv: lv, hit: hit || 0 }, { enemyLv: elv }) * 100).toFixed(1),\n"
    "        missStats: () => ({ missN: state.missN || 0, lastMiss: state.lastMiss || null, lastLvAmp: state.lastLvAmp || null }),\n"
    "        resetMiss: () => { state.missN = 0; state.lastMiss = null; return true; },\n"
    "        weaponAllowed: (cid, itemOrName) => {\n"
    "          const c = compById(cid || 'karina'); if (!c) return null;\n"
    "          const it = (typeof itemOrName === 'string') ? { slot: 'weapon', name: itemOrName } : itemOrName;\n"
    "          return { cid: c.id, key: c.key, group: v5632WeaponGroupOf(c), aff: it ? v5632WeaponAff(it) : null, allowed: v5632WeaponAllowed(c, it), rule: (V5632_WEAPON_ALLOW[v5632WeaponGroupOf(c)] || {}) };\n"
    "        },\n"
    "        weaponTable: () => Object.keys(V5632_WEAPON_ALLOW).map(k => ({ group: k, label: V5632_WEAPON_ALLOW[k].label, allow: V5632_WEAPON_ALLOW[k].allow.slice(), text: V5632_WEAPON_ALLOW[k].text })),\n"
    "        bossDefs: () => ['morgas_boss', 'goblin_chieftain', 'kartoon', 'king_bugbear', 'death_knight', 'balrog', 'grove_warden_boss', 'abyssal_broodmother_boss', 'amber_queen_ant_boss', 'lighthouse_keeper', 'bugbear_warlord', 'morgana_boss', 'goblin_warchief'].map(k => { const E = ENEMY_DEFS[k]; return E ? { kind: k, name: E.name, lv: E.lv, atk: E.atk, speed: E.speed, boss: !!E.boss, midBoss: !!E.midBoss, formula: v5629BossLevel(E, k, null, null) } : null; }),\n"
    "        ringAudit: () => { const out = []; try { scene.traverse(o => { if (!o || !o.isMesh || !o.geometry) return; const t = o.geometry.type || ''; if (t !== 'RingGeometry' && t !== 'CircleGeometry') return; const wp = new THREE.Vector3(); o.getWorldPosition(wp); const pr = o.material && o.material.opacity; if (t === 'RingGeometry' && o.rotation && Math.abs(o.rotation.x + Math.PI / 2) < 0.35 && wp.y < 0.6 && pr > 0.04) out.push({ name: o.name || null, x: +wp.x.toFixed(2), y: +wp.y.toFixed(3), z: +wp.z.toFixed(2), op: +pr.toFixed(2) }); }); } catch (e) { out.push({ err: String(e) }); } return out; },\n"
    "        fxRingCount: () => fxList.filter(f => f && f.kind === 'ring').length,\n"
    "        settingsHit: () => { const b = document.getElementById('btnSettings'); if (!b) return null; const r = b.getBoundingClientRect(); const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return { rect: { x: +r.left.toFixed(1), y: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) }, pe: getComputedStyle(b).pointerEvents, atPoint: el ? (el.id || el.className || el.tagName) : null, isBtn: !!(el && (el === b || (el.closest && el.closest('#btnSettings')))) }; },\n"
    "        gallery: () => { const g = galleryUnits.karina || null; const cur = getGalleryUnit(); const kk = MODELS.karina; return { char: state.galleryChar, view: state.view, curKind: cur ? cur.kind : null, curIsKarinaUnit: cur === karinaUnit, galleryKeys: Object.keys(galleryUnits), karinaGallery: g ? { kind: g.kind, cloned: !!(g.rig && g.rig.cloned), bones: g.rig && g.rig.info ? Object.keys(g.rig.info.bones).length : 0, height: +(MODELS[g.kind].nativeH * g.base).toFixed(3), mats: g.rig && g.rig.mats ? g.rig.mats.length : 0, sameAsLeaderRig: !!(g.rig && karinaUnit && g.rig.root === karinaUnit.rig.root) } : null, leaderKind: karinaUnit ? karinaUnit.kind : null }; },\n"
    "        respawn: () => ({ bossRespawnAtMs: save ? Object.assign({}, save.bossRespawnAtMs || {}) : null, bossCdUntil: save ? Object.assign({}, save.bossCdUntil || {}) : null, roomBossT: +(state.roomBossT || 0).toFixed(2), bossRespawnT: +(state.bossRespawnT || 0).toFixed(2), lastRestore: state.lastBossCdRestore || null, remainMs: state.map === 'boss_catacomb' ? Math.max(0, (Number(save && save.bossRespawnAtMs && save.bossRespawnAtMs.boss_catacomb) || 0) - Date.now()) : null }),\n"
    "        scrollInfo: () => ({ oblivionScrolls: save ? (save.oblivionScrolls || 0) : 0, shopItems: ((typeof TOWN_NPC_D !== 'undefined' && TOWN_NPC_D && TOWN_NPC_D.shops && TOWN_NPC_D.shops.scroll) ? TOWN_NPC_D.shops.scroll.items : []).map(i => ({ key: i.key, name: i.name, price: i.price })) }),\n"
    "        forgetList: (cid) => { const c = compById(cid || state.bagWearer || 'karina'); if (!c) return null; return { cid: c.id, name: c.name, scrolls: save ? (save.oblivionScrolls || 0) : 0, list: v5632LearnableShared(c).map(s => ({ id: s.id, name: s.name, tier: s.tier })) }; },\n"
    "        forget: (cid, skillId) => { const c = compById(cid); if (!c) return { error: 'no_comp' }; const r = v5632ForgetShared(c, skillId); v5631AfterLearn(); return r; },\n"
    "        traitsAudit: (cid) => { const c = compById(cid || 'karina'); if (!c) return null; const T = TRAIT_BY[c.trait] || {}; const m = T.mods || {}; return { trait: c.trait, name: T.name, mods: Object.assign({}, m), evade: c.evade || 0, hit: c.hit || 0, delay: c.delay, aspd: c.aspd, expectEvadeAdd: m.evadeAdd || 0, expectAspdPts: m.aspdPts || 0 }; },\n"
    "        setTrait: (cid, traitId) => { const c = compById(cid || 'karina'); if (!c || !TRAIT_BY[traitId]) return null; c.trait = traitId; recalcComp(c); if (typeof updateMiniStatus === 'function') updateMiniStatus(); return { cid: c.id, trait: c.trait, evade: c.evade || 0, delay: c.delay, hit: c.hit || 0 }; },\n"
    "        hitUi: () => { const line = document.getElementById('msStatLine'); const img = line ? line.querySelector('.st-hitico') : null; const wheel = document.getElementById('gwStats'); const wimg = wheel ? wheel.querySelector('.gw-hitico') : null; return { statLineText: line ? line.textContent.replace(/\\s+/g, ' ').trim() : null, hitIconLoaded: !!(img && img.complete && img.naturalWidth > 0), hitIconSrc: img ? img.getAttribute('src') : null, wheelHasHit: !!(wheel && /HIT/.test(wheel.textContent)), wheelIconLoaded: !!(wimg && wimg.complete && wimg.naturalWidth > 0), wheelSumText: wheel ? ((wheel.querySelector('.gw-sum4') || {}).textContent || null) : null }; },\n"
    "      };\n"
    "    } catch (e) { try { window.__errors && window.__errors.push('v5632api:' + (e && e.message)); } catch (e2) {} }\n"
    "  }\n"
    "  setTimeout(attach, 0);\n"
    "})();\n"
    "/* ═════════════ v5.6.32 통합 모듈 끝 ═════════════ */\n\nboot();\n})();\n</script>")

open(SRC, 'w', encoding='utf-8').write(s)
print('patch A OK — bytes', len(s.encode('utf-8')))
