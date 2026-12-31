#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.23 패치 — index.html 결정적 문자열 치환 (0 크레딧)
   ① 버전 v5.6.22 → v5.6.23 · MASK_SRC ver 5622 → 5623
   ② 세이렌 맨손 신규 GLB(seiren_barehand_h35_opt) 반영 + halfW 0.359 → 0.258 실측 + 독립 쌍단검 2자루 역수(reverse-grip) 부착
      + 신규 맨손 모델 전용 천·손 웨이트 보정 (왼쪽 스커트가 LeftHandRing3 에 물린 것 재분류 · 팔/손 불변)
   ③ 신규 전용 3D GLB 7종 (lighthouse_keeper · bugbear_warlord · skeleton_lancer · mist_fae · crystal_sprite · briar_golem · grove_warden)
      MODELS · MODEL_KEYS · RIGGED_KEYS · ENEMY_DEFS · MOTION_CLASS · MAP_DEFS.models
   ④ 검증 API A.v5623
"""
import sys, io, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
orig = s
log = []


def rep(old, new, cnt=1, tag=''):
    global s
    got = s.count(old)
    assert got == cnt, f'[{tag}] expected {cnt} occurrence(s), got {got}: {old[:90]!r}'
    s = s.replace(old, new)
    log.append(f'{tag}: {cnt} replaced')


# ═════════════════ ① 버전 범프 ═════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.22 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.23 · 태초의 섬</title>', 1, 'version.title')
rep('<span class="hud-badge">3D · v5.6.22</span>', '<span class="hud-badge">3D · v5.6.23</span>', 1, 'version.badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.22</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.23</div>', 1, 'version.kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.22 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.22 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.23 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.23 · ' + label);", 1, 'version.updateZoneUi')
rep("ver: '5622',", "ver: '5623',", 6, 'mask_src.ver')

# ═════════════════ ② 세이렌 맨손 모델 ═════════════════
rep("  seiren:     { key: 'seiren',     label: '세이렌',       short: '세이렌',  sex: 'f', grade: 'hidden',   cm: 171,   base: 1.069, nativeH: 1.000, halfW: 0.359, rigged: true,  eager: false, url: 'assets/seiren_h35_opt.glb',     bytes: 1059320, tris: 18552 },",
    "  seiren:     { key: 'seiren',     label: '세이렌',       short: '세이렌',  sex: 'f', grade: 'hidden',   cm: 171,   base: 1.069, nativeH: 0.981, halfW: 0.258, rigged: true,  eager: false, url: 'assets/seiren_h35_opt.glb',     bytes: 1103384, tris: 19080 },   // v5.6.23: 맨손 A포즈 신규 GLB 교체 (실측 nativeH 0.981 · halfW 0.258 · 65본) + dagger_opt.glb 2자루 역수 부착",
    1, 'MODELS.seiren')

# ═════════════════ ③ 신규 전용 7종 MODELS ═════════════════
anchor_models = "  assassin_rare_f:   { key: 'assassin_rare_f',   label: '희귀 그림자 검무사 여', short: '검무사 여', sex: 'f', grade: 'rare',  cm: 165, base: 1.0313, nativeH: 0.981, halfW: 0.266, rigged: true, eager: false, url: 'assets/assassin_rare_f_h35_opt.glb',   bytes: 1031780, tris: 19352 },\n};"
new_models = anchor_models.replace("\n};", """
  /* v5.6.23 — 신규 전용 3D GLB 7종 (Tripo H3.5 20k · 65/66본 · 1K WebP · 0 크레딧 · 실측 bbox 높이/폭 반영) */
  lighthouse_keeper: { key: 'lighthouse_keeper', label: '등대지기',         short: '등대지기',         sex: 'm', grade: 'monster', cm: 248, base: 1.550, nativeH: 0.981, halfW: 0.308, rigged: true, eager: false, url: 'assets/lighthouse_keeper_h35_opt.glb', bytes: 1137172, tris: 19654 },
  bugbear_warlord:   { key: 'bugbear_warlord',   label: '버그베어 우두머리', short: '버그베어 우두머리', sex: 'm', grade: 'monster', cm: 280, base: 1.750, nativeH: 0.980, halfW: 0.418, rigged: true, eager: false, url: 'assets/bugbear_warlord_h35_opt.glb',   bytes: 1221532, tris: 19200 },
  skeleton_lancer:   { key: 'skeleton_lancer',   label: '해골 창병',         short: '해골 창병',         sex: 'm', grade: 'monster', cm: 190, base: 1.188, nativeH: 0.980, halfW: 0.279, rigged: true, eager: false, url: 'assets/skeleton_lancer_h35_opt.glb',   bytes: 1106920, tris: 19514 },
  mist_fae:          { key: 'mist_fae',          label: '안개 요정',         short: '안개 요정',         sex: 'f', grade: 'monster', cm: 135, base: 0.844, nativeH: 0.981, halfW: 0.418, rigged: true, eager: false, url: 'assets/mist_fae_h35_opt.glb',          bytes: 1092072, tris: 19678 },
  crystal_sprite:    { key: 'crystal_sprite',    label: '수정 정령',         short: '수정 정령',         sex: 'f', grade: 'monster', cm: 110, base: 0.688, nativeH: 0.982, halfW: 0.393, rigged: true, eager: false, url: 'assets/crystal_sprite_h35_opt.glb',    bytes: 1014236, tris: 19904 },
  briar_golem:       { key: 'briar_golem',       label: '가시 덩굴 골렘',     short: '가시 덩굴 골렘',     sex: 'm', grade: 'monster', cm: 215, base: 1.344, nativeH: 0.981, halfW: 0.459, rigged: true, eager: false, url: 'assets/briar_golem_h35_opt.glb',       bytes: 1248072, tris: 18372 },
  grove_warden:      { key: 'grove_warden',      label: '숲의 수호자',       short: '숲의 수호자',       sex: 'm', grade: 'monster', cm: 285, base: 1.781, nativeH: 0.981, halfW: 0.264, rigged: true, eager: false, url: 'assets/grove_warden_h35_opt.glb',      bytes: 1201108, tris: 19898 },
};""")
rep(anchor_models, new_models, 1, 'MODELS.new7')

rep("  'lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f'];",
    "  'lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f',\n  'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden'];   // v5.6.23: 신규 전용 3D GLB 7종",
    1, 'MODEL_KEYS.new7')

rep("'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f'];   // v5.6.4: 신규 창병 3종 + 쌍단검 3종 리깅 추가 · v5.6.5: 카르툰(영웅·보스 공용)",
    "'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f', 'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden'];   // v5.6.4: 신규 창병 3종 + 쌍단검 3종 리깅 추가 · v5.6.5: 카르툰(영웅·보스 공용) · v5.6.23: 신규 전용 7종",
    1, 'RIGGED_KEYS.new7')

# ═════════════════ ③ ENEMY_DEFS 7종 전용 모델 교체 ═════════════════
def enemy_line(start_key, new_line):
    global s
    m = re.search(r'^  ' + re.escape(start_key) + r": \{ name: '.*?\n", s, flags=re.M)
    assert m, f'ENEMY_DEFS {start_key} not found'
    s = s[:m.start()] + new_line + s[m.end():]
    log.append(f'ENEMY_DEFS.{start_key}: replaced')

enemy_line('skeleton_lancer',
    "  skeleton_lancer: { name: '해골 창병', model: 'skeleton_lancer', race: 'undead', lv: 22, levelRule: 'max_zone_min', hp: 691, atk: 13, exp: 97, lumen: 54, speed: 0.68, cd: 1.85, aggro: 5.2, range: 0.78, scale: 1.0, passive: false, dot: '#7fd8ff', dotR: 7.6, tint: [0.97, 0.99, 1.0], emissive: 0x08141f, emInt: 0.04, normalScale: 1.45, metalness: 0.55, roughness: 0.40, rim: { top: 0x8fd8ff, bottom: 0x1c3a5c, strength: 0.30, power: 2.4 }, aura: 0x4a90d0, drops: MONSTER_DROPS.skeleton_lancer },   /* v5.6.23: 전용 GLB(190cm · 1.188×) 교체 + RightHand 장창(spear_opt) · 원본 Tripo 색 보존(grade 제거) */\n")
enemy_line('lighthouse_keeper',
    "  lighthouse_keeper: { name: '등대지기', model: 'lighthouse_keeper', race: 'undead', lv: 13, levelRule: 'boss_level', hp: 2900, atk: 16, exp: 480, lumen: 240, speed: 0.60, cd: 2.15, aggro: 9.5, range: 0.78, scale: 1.0, midBoss: true, passive: false, dot: '#7fd8ff', dotR: 9.6, tint: [0.96, 0.99, 1.0], emissive: 0x0a1a2a, emInt: 0.07, normalScale: 1.50, rim: { top: 0x8fd8ff, bottom: 0x1c3a6c, strength: 0.44, power: 2.2 }, aura: 0x6fb8ff, aura2: 0xffd25a, drops: MONSTER_DROPS.lighthouse_keeper },   /* v5.6.23: 전용 GLB(248cm · 1.550× · 66본) — cursed_knight 재활용 해제 · 원본 Tripo 색 보존 */\n")
enemy_line('bugbear_warlord',
    "  bugbear_warlord: { name: '버그베어 우두머리', model: 'bugbear_warlord', race: 'giant', lv: 22, levelRule: 'boss_level', hp: 2400, atk: 19, exp: 460, lumen: 230, speed: 0.68, cd: 2.05, aggro: 9.0, range: 0.86, scale: 1.0, midBoss: true, passive: false, dot: '#ff7a3c', dotR: 9.6, tint: [1.0, 0.95, 0.90], emissive: 0x2a0c04, emInt: 0.06, normalScale: 1.50, metalness: 0.55, roughness: 0.42, rim: { top: 0xffb066, bottom: 0xff3b1a, strength: 0.44, power: 2.2 }, aura: 0xff6a3c, aura2: 0xffd25a, drops: MONSTER_DROPS.bugbear_warlord },   /* v5.6.23: 전용 GLB(280cm · 1.750×) — bugbear 재활용 해제 · 원본 Tripo 색 보존 */\n")
enemy_line('mist_fae',
    "  mist_fae: { name: '안개 요정', model: 'mist_fae', race: 'fairy', lv: 36, levelRule: 'max_zone_min', hp: 1180, atk: 15, exp: 205, lumen: 118, speed: 0.86, cd: 1.6, aggro: 5.2, range: 0.70, scale: 1.0, passive: false, dot: '#9ff5e0', dotR: 7.4, tint: [1.0, 0.96, 1.0], emissive: 0x0a2620, emInt: 0.06, normalScale: 1.42, rim: { top: 0x9ff5e0, bottom: 0x1c5a4a, strength: 0.36, power: 2.4 }, aura: 0x6fe8d0, drops: MONSTER_DROPS.mist_fae },   /* v5.6.23: 전용 GLB(135cm · 0.844×) — dark_elf 재활용 해제 · 원본 Tripo 색 보존 */\n")
enemy_line('crystal_sprite',
    "  crystal_sprite: { name: '수정 정령', model: 'crystal_sprite', race: 'spirit', lv: 38, levelRule: 'max_zone_min', hp: 1450, atk: 16, exp: 228, lumen: 130, speed: 0.50, cd: 1.8, aggro: 4.8, range: 0.62, scale: 1.0, passive: true, dot: '#8fd8ff', dotR: 7.4, tint: [1.0, 0.98, 1.0], emissive: 0x0a1c30, emInt: 0.07, normalScale: 1.40, metalness: 0.45, roughness: 0.30, rim: { top: 0xc8f4ff, bottom: 0x1c4a8c, strength: 0.40, power: 2.2 }, aura: 0x8fd8ff, drops: MONSTER_DROPS.crystal_sprite },   /* v5.6.23: 전용 GLB(110cm · 0.688×) — slime 재활용 해제 · 원본 Tripo 색 보존(hard_slime grade 제거) */\n")
enemy_line('briar_golem',
    "  briar_golem: { name: '가시 덩굴 골렘', model: 'briar_golem', race: 'plant', lv: 41, levelRule: 'max_zone_min', hp: 2450, atk: 20, exp: 300, lumen: 165, speed: 0.55, cd: 2.2, aggro: 5.4, range: 0.90, scale: 1.0, passive: false, dot: '#7de08a', dotR: 9.2, tint: [0.98, 1.0, 0.98], emissive: 0x0c220a, emInt: 0.06, normalScale: 1.48, rim: { top: 0x9ff08a, bottom: 0x1c4a18, strength: 0.38, power: 2.3 }, aura: 0x6fd07a, drops: MONSTER_DROPS.briar_golem },   /* v5.6.23: 전용 GLB(215cm · 1.344×) — bugbear 재활용 해제 · 원본 Tripo 색 보존 */\n")
enemy_line('grove_warden_boss',
    "  grove_warden_boss: { name: '숲의 수호자', model: 'grove_warden', race: 'spirit', lv: 46, levelRule: 'boss_level', hp: 26000, atk: 48, exp: 3600, lumen: 1750, speed: 0.50, cd: 2.4, aggro: 10.5, range: 1.05, scale: 1.0, boss: true, passive: false, dot: '#8ff5c8', dotR: 11.8, tint: [0.98, 1.0, 0.99], emissive: 0x0a2418, emInt: 0.09, normalScale: 1.55, metalness: 0.50, roughness: 0.40, rim: { top: 0xa8ffd0, bottom: 0x1c6a4a, strength: 0.48, power: 2.1 }, aura: 0x6fffb0, aura2: 0xffe08a, drops: MONSTER_DROPS.grove_warden_boss },   /* v5.6.23: 전용 GLB(285cm · 1.781×) — treasure_warden 재활용 해제 · 원본 Tripo 색 보존 */\n")

# ═════════════════ ③ MOTION_CLASS ═════════════════
rep("  lancer_common_m: 'lancer', lancer_uncommon_f: 'lancer', lancer_rare_m: 'lancer', assassin_common_f: 'seiren', assassin_uncommon_m: 'seiren', assassin_rare_f: 'seiren',\n};",
    "  lancer_common_m: 'lancer', lancer_uncommon_f: 'lancer', lancer_rare_m: 'lancer', assassin_common_f: 'seiren', assassin_uncommon_m: 'seiren', assassin_rare_f: 'seiren',\n  /* v5.6.23 — 신규 전용 모델 7종: 기존 재활용 모델과 같은 계열 유지 (등대지기=cursed_knight→soldier · 우두머리=bugbear→boss · 안개 요정=dark_elf→seiren · 골렘/수호자=boss) */\n  lighthouse_keeper: 'soldier', bugbear_warlord: 'boss', mist_fae: 'seiren', crystal_sprite: 'boss', briar_golem: 'boss', grove_warden: 'boss',\n};",
    1, 'MOTION_CLASS.new7')

# ═════════════════ ③ MAP_DEFS.models ═════════════════
rep("    models: ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden', 'skeleton', 'skeleton_soldier', 'zombie', 'ghoul', 'morgas_boss'],   // v5.6.1: ② 핵심 5종 신규 3D GLB + 기존 언데드 + 보스 모르가스(② 진입 시 지연 로드)",
    "    models: ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden', 'skeleton', 'skeleton_soldier', 'zombie', 'ghoul', 'morgas_boss', 'skeleton_lancer'],   // v5.6.1: ② 핵심 5종 신규 3D GLB + 기존 언데드 + 보스 모르가스(② 진입 시 지연 로드) · v5.6.23: 해골 창병 전용 GLB",
    1, 'MAPS.catacomb.models')
rep("    models: ['cursed_knight'],\n    mmFilter: 'saturate(1.0) brightness(0.98) contrast(1.04)',",
    "    models: ['lighthouse_keeper'],   // v5.6.23: 등대지기 전용 GLB\n    mmFilter: 'saturate(1.0) brightness(0.98) contrast(1.04)',",
    1, 'MAPS.bridge.models')
rep("    models: ['skeleton', 'skeleton_soldier', 'ghoul', 'plague_zombie', 'lycan', 'bugbear', 'cursed_knight'],",
    "    models: ['skeleton', 'skeleton_soldier', 'ghoul', 'plague_zombie', 'lycan', 'bugbear', 'cursed_knight', 'skeleton_lancer', 'bugbear_warlord'],   // v5.6.23: 해골 창병·버그베어 우두머리 전용 GLB",
    1, 'MAPS.highway.models')
rep("    models: ['lycan', 'bugbear', 'ogre', 'dark_elf', 'skeleton_soldier', 'cursed_knight', 'morgana', 'king_bugbear'],",
    "    models: ['lycan', 'bugbear', 'ogre', 'dark_elf', 'skeleton_soldier', 'cursed_knight', 'morgana', 'king_bugbear', 'skeleton_lancer'],   // v5.6.23: 해골 창병 전용 GLB",
    1, 'MAPS.silver.models')
rep("    models: ['lycan', 'bugbear', 'skeleton_soldier', 'dark_elf', 'ghoul', 'plague_zombie', 'ogre', 'cursed_knight'],",
    "    models: ['lycan', 'bugbear', 'skeleton_soldier', 'dark_elf', 'ghoul', 'plague_zombie', 'ogre', 'cursed_knight', 'skeleton_lancer'],   // v5.6.23: 해골 창병 전용 GLB",
    1, 'MAPS.cherry.models')
rep("    models: ['dark_elf', 'bugbear', 'treasure_warden'],\n    mmFilter: 'saturate(1.0) brightness(0.96) contrast(1.05)',",
    "    models: ['mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden'],   // v5.6.23: 안개 요정·수정 정령·가시 덩굴 골렘·숲의 수호자 전용 GLB\n    mmFilter: 'saturate(1.0) brightness(0.96) contrast(1.05)',",
    1, 'MAPS.fairy.models')

# ═════════════════ ②④ 세이렌 역수 쌍단검 — JOB_WEAPON + 그립 상수 + 부착 로직 ═════════════════
rep("  lancer_common_m: 'spear', lancer_uncommon_f: 'spear', lancer_rare_m: 'spear', assassin_common_f: 'dual', assassin_uncommon_m: 'dual', assassin_rare_f: 'dual',\n};",
    "  lancer_common_m: 'spear', lancer_uncommon_f: 'spear', lancer_rare_m: 'spear', assassin_common_f: 'dual', assassin_uncommon_m: 'dual', assassin_rare_f: 'dual',\n  /* v5.6.23: 세이렌 맨손 모델 — 기존 dagger_opt.glb 2자루를 RightHand/LeftHand 본 소켓에 «역수»로 부착 */\n  seiren: 'dual', skeleton_lancer: 'spear',\n};\n/* ═══ v5.6.23 — 세이렌 역수(reverse-grip) 소켓 방향 (root/모델 공간 · 레스트 A포즈 기준) ═══\n   · dir  = 칼끝 방향 (손등·새끼손가락 쪽 → 아래·바깥·뒤)\n   · flat = 칼날 면(로컬 Z)이 향할 힌트 (바깥·앞 — 정면·측면 모두 칼날 면이 읽히게)\n   · off  = 손 본(손목) 기준 손바닥 중심으로 미는 오프셋 */\nconst SEIREN_REVERSE_GRIP = {\n  R: { dir: [-0.34, -0.78, -0.52], flat: [-0.55, 0.20, 0.81], off: [-0.012, -0.034, 0.008] },\n  L: { dir: [ 0.34, -0.78, -0.52], flat: [ 0.55, 0.20, 0.81], off: [ 0.010, -0.034, 0.008] },\n};\nfunction v5623GripQuat(hand) {\n  const g = SEIREN_REVERSE_GRIP[hand];\n  const Y = new THREE.Vector3(g.dir[0], g.dir[1], g.dir[2]).normalize();\n  const fh = new THREE.Vector3(g.flat[0], g.flat[1], g.flat[2]).normalize();\n  const X = new THREE.Vector3().crossVectors(Y, fh).normalize();\n  const Z = new THREE.Vector3().crossVectors(X, Y).normalize();\n  return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));\n}",
    1, 'JOB_WEAPON.seiren+skeleton_lancer')

rep("""    if (kind === 'dual') {
      addOn('RightHand', jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.010, 0.004]);
      addOn('LeftHand', jobWeaponQuat(kind, 'LeftHand'), [0.004, 0.010, 0.004]);
    } else if (kind === 'bow') addOn('LeftHand', jobWeaponQuat(kind, 'LeftHand'), [0.0, 0.012, 0.006]);
    else addOn('RightHand', jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004]);
    rig.weapons = list;
    rig.root.userData._jobWeapon = kind; rig.root.userData._jobWeapons = list;
    return list;""",
    """    if (kind === 'dual') {
      if (key === 'seiren') {   /* v5.6.23: 세이렌 = 독립 쌍단검 2자루 역수(reverse-grip) — RightHand/LeftHand 본 소켓 */
        addOn('RightHand', v5623GripQuat('R'), SEIREN_REVERSE_GRIP.R.off);
        addOn('LeftHand', v5623GripQuat('L'), SEIREN_REVERSE_GRIP.L.off);
      } else {
        addOn('RightHand', jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.010, 0.004]);
        addOn('LeftHand', jobWeaponQuat(kind, 'LeftHand'), [0.004, 0.010, 0.004]);
      }
    } else if (kind === 'bow') addOn('LeftHand', jobWeaponQuat(kind, 'LeftHand'), [0.0, 0.012, 0.006]);
    else addOn('RightHand', jobWeaponQuat(kind, 'RightHand'), [-0.004, 0.012, 0.004]);
    rig.weapons = list;
    rig.root.userData._jobWeapon = kind; rig.root.userData._jobWeapons = list;
    if (key === 'seiren') {
      list.forEach(e => { e.grip = 'reverse'; });
      const info = RIG_TEMPLATES.seiren && RIG_TEMPLATES.seiren.info;
      const rg = { grip: 'reverse', method: 'bone-socket', asset: 'assets/weapons/dagger_opt.glb', scale: WEAPON_GLB[asset].scale, bones: ['RightHand', 'LeftHand'],
        R: { dir: SEIREN_REVERSE_GRIP.R.dir.slice(), flat: SEIREN_REVERSE_GRIP.R.flat.slice(), off: SEIREN_REVERSE_GRIP.R.off.slice(), quat: v5623GripQuat('R').toArray().map(x => +x.toFixed(4)) },
        L: { dir: SEIREN_REVERSE_GRIP.L.dir.slice(), flat: SEIREN_REVERSE_GRIP.L.flat.slice(), off: SEIREN_REVERSE_GRIP.L.off.slice(), quat: v5623GripQuat('L').toArray().map(x => +x.toFixed(4)) } };
      rig.reverseGrip = rg;
      if (info) { info.seirenReverseGrip = rg; info.daggerReattach = (info.daggerReattach || 0) + 1; }
    }
    return list;""",
    1, 'attachJobWeapon.seiren_reverse')

# ═════════════════ ② 세이렌 맨손 모델 전용 웨이트 보정 ═════════════════
old_fix_start = "/* ───────────── v5.0 세이렌 망토·치마 웨이트 임시 보정 (0 크레딧) ─────────────"
i0 = s.find(old_fix_start)
assert i0 >= 0
i1 = s.find("/* v5.6.18 P0 (#66724): rotateSeirenDaggersReverse 함수 제거됨 — 메쉬 정점 회전 방식 폐기 (박쥐 날개 버그 2651) */", i0)
assert i1 > i0
new_fix = """function _attrGet(a, i, k) { return a.getComponent ? a.getComponent(i, k) : (k === 0 ? a.getX(i) : k === 1 ? a.getY(i) : k === 2 ? a.getZ(i) : a.getW(i)); }\nfunction _attrSet(a, i, k, v) { if (a.setComponent) a.setComponent(i, k, v); else if (k === 0) a.setX(i, v); else if (k === 1) a.setY(i, v); else if (k === 2) a.setZ(i, v); else a.setW(i, v); }\n/* ───────────── v5.6.23 세이렌 맨손 모델(seiren_barehand_h35_opt) 전용 웨이트 보정 (0 크레딧) ─────────────
   신규 Tripo 리깅본 실측: 왼쪽 스커트·망토 패널 정점 ~611개(y 0.15~0.44 · |x| 0.10~0.25)가 LeftHandRing3 등 손가락 본에 0.6+ 로
   잘못 물려 있고, 허리·스커트(y 0.39~0.60) 일부가 LeftArm/RightArm 에 물려 있다. 반대로 실제 팔·손은 모델이 좁아져(실측 halfW 0.258)
   |x| ≤ 0.28 상자 안에 들어온다 — v5.0 보정(y≤0.80 · |x|≤0.275)을 그대로 쓰면 진짜 팔을 Hips 로 덮어써 팔이 무너지므로
   손(y≥0.44 · handW≥0.5) · 순수 전완(armW≥0.93) · 상체/팔(y>0.60) 은 절대 건드리지 않는 전용 규칙으로 교체. */
function fixSeirenClothWeights(info) {
  const sm = info.skinned; if (!sm || !sm.skeleton) return 0;
  const geo = sm.geometry; const pos = geo.attributes.position, jAttr = geo.attributes.skinIndex, wAttr = geo.attributes.skinWeight;
  if (!pos || !jAttr || !wAttr) return 0;
  const bones = sm.skeleton.bones;
  const strip = n => String(n || '').replace(/^mixamorig[:_]?/i, '');
  const idxOf = name => bones.findIndex(b => strip(b.name) === name);
  const iHips = idxOf('Hips'), iSpine = idxOf('Spine'), iLU = idxOf('LeftUpLeg'), iRU = idxOf('RightUpLeg');
  if (iHips < 0 || iLU < 0 || iRU < 0) return 0;
  const armWords = ['Hand', 'ForeArm', 'Arm'];
  const isArmJoint = bi => { const nm = strip(bones[bi] && bones[bi].name); if (nm.indexOf('Shoulder') >= 0) return false; return armWords.some(k => nm.indexOf(k) >= 0); };
  const iLH = idxOf('LeftHand'), iRH = idxOf('RightHand');
  const isHandBone = bi => /Hand/.test(strip(bones[bi] && bones[bi].name));
  const n = pos.count;
  const isTrueHand = new Uint8Array(n);
  let rigidL = 0, rigidR = 0;
  /* ① 진짜 손(handW ≥ 0.5 · y ≥ 0.44)만 해당 Hand 본 100% 강체 고정 — y < 0.44 의 손가락 웨이트는 스커트/망토 오염이므로 제외 */
  if (iLH >= 0 && iRH >= 0) {
    for (let i = 0; i < n; i++) {
      if (pos.getY(i) < 0.44) continue;
      let handW = 0;
      for (let k = 0; k < 4; k++) { const bi = _attrGet(jAttr, i, k); if (isHandBone(bi)) handW += _attrGet(wAttr, i, k); }
      if (handW < 0.5) continue;
      isTrueHand[i] = 1;
      const side = pos.getX(i) >= 0 ? iLH : iRH;
      for (let k = 0; k < 4; k++) { _attrSet(jAttr, i, k, k === 0 ? side : 0); _attrSet(wAttr, i, k, k === 0 ? 1 : 0); }
      if (side === iLH) rigidL++; else rigidR++;
    }
  }
  /* ② 천(허리·스커트·망토)만 재배정: y 0.14~0.60 · |x| ≤ 0.28 · armW 0.40~0.93 (진짜 손·순수 전완·몸통/다리 블리드·y>0.60 팔/상체 전부 불변) */
  let fixed = 0;
  for (let i = 0; i < n; i++) {
    if (isTrueHand[i]) continue;
    const x = pos.getX(i), y = pos.getY(i);
    if (y < 0.14 || y > 0.60) continue;
    if (Math.abs(x) > 0.28) continue;
    let armW = 0;
    for (let k = 0; k < 4; k++) { const bi = _attrGet(jAttr, i, k), w = _attrGet(wAttr, i, k); if (isArmJoint(bi)) armW += w; }
    if (armW < 0.40 || armW >= 0.93) continue;
    const sideW = clamp(x / 0.12, -1, 1);
    const upB = y > 0.56 ? Math.min(0.25, (y - 0.56) * 1.4) : 0;
    const legW = 0.26;
    const hipsW = 1 - legW - upB;
    const joints = [iHips, iLU, iRU, iSpine], weights = [hipsW, legW * (0.5 + 0.5 * sideW), legW * (0.5 - 0.5 * sideW), upB];
    if (upB <= 0.001 || iSpine < 0) { weights[0] += upB; weights[3] = 0; }
    for (let k = 0; k < 4; k++) { _attrSet(jAttr, i, k, joints[k] >= 0 ? joints[k] : 0); _attrSet(wAttr, i, k, joints[k] >= 0 ? Math.max(0, weights[k]) : 0); }
    fixed++;
  }
  jAttr.needsUpdate = true; wAttr.needsUpdate = true;
  info.daggerRigid = { L: rigidL, R: rigidR, total: rigidL + rigidR };
  info.clothReassigned = fixed;
  /* v5.6.18 P0 (#66724 · 2651) 정신: 메쉬 정점 회전 금지 — 역수 그립은 v5.6.23 독립 쌍단검 오브젝트(attachJobWeapon 의 SEIREN_REVERSE_GRIP)로만. */
  info.seirenReverseGrip = null;
  return fixed;
}

"""
s = s[:i0] + new_fix + s[i1:]
log.append('fixSeirenClothWeights: replaced (barehand 전용)')

# ═════════════════ ④ 검증 API A.v5623 ═════════════════
api_anchor = "  A.v5621PortalGo = (u, v) => {"
assert s.count(api_anchor) == 1
api_new = """  /* ═══ v5.6.23 검증 API — 세이렌 맨손+독립 쌍단검 역수 · 신규 전용 3D 7종 · 1.5 서단 대교 X-ray 확장 ═══ */
  A.v5623 = () => {
    const S = MODELS.seiren, T = RIG_TEMPLATES.seiren && RIG_TEMPLATES.seiren.info;
    const newKeys = ['lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden'];
    const gu = galleryUnits.seiren || null;
    const ws = (gu && gu.rig && (gu.rig.weapons || (gu.rig.root && gu.rig.root.userData._jobWeapons))) || [];
    const wp = ws.map(w => {
      try {
        const s = w.socket, inner = w.mesh && w.mesh.children[0];
        if (!s || !inner) return { kind: w.kind, bone: w.bone, ready: !!w.ready, grip: w.grip || null };
        gu.rig.root.updateMatrixWorld(true);
        const inv = new THREE.Matrix4().copy(gu.rig.root.matrixWorld).invert();
        const gp = new THREE.Vector3().applyMatrix4(s.matrixWorld).applyMatrix4(inv);
        const tip = new THREE.Vector3(0, 1.0 - 0.22, 0).applyMatrix4(inner.matrixWorld).applyMatrix4(inv);
        const pom = new THREE.Vector3(0, 0.0 - 0.22, 0).applyMatrix4(inner.matrixWorld).applyMatrix4(inv);
        const d = tip.clone().sub(pom); const L = d.length() || 1;
        const hb = gu.rig.info && gu.rig.info.bones ? gu.rig.info.bones[w.bone] : null; let hd = null;
        if (hb) { gu.rig.root.updateMatrixWorld(true); const hp = new THREE.Vector3().setFromMatrixPosition(hb.matrixWorld).applyMatrix4(inv); hd = +gp.distanceTo(hp).toFixed(4); }
        return { kind: w.kind, bone: w.bone, grip: w.grip || null, ready: !!w.ready, filled: !!(w.mesh && w.mesh.userData && w.mesh.userData.filled), asset: w.asset || null,
          gripRoot: gp.toArray().map(x => +x.toFixed(3)), tipRoot: tip.toArray().map(x => +x.toFixed(3)), pommelRoot: pom.toArray().map(x => +x.toFixed(3)),
          bladeDirRoot: d.toArray().map(x => +(x / L).toFixed(3)), len: +L.toFixed(3), handDist: hd };
      } catch (e) { return { error: String(e && e.message || e) }; }
    });
    return {
      version: 'v5.6.23', title: document.title, map: state.map, errors: (window.__errors || []).length,
      badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
      mapMaskVer: Object.fromEntries(Object.keys(MASK_SRC).map(k => [k, MASK_SRC[k].ver])),
      seiren: {
        model: S ? { key: S.key, cm: S.cm, base: S.base, nativeH: S.nativeH, halfW: S.halfW, bytes: S.bytes, tris: S.tris, url: S.url } : null,
        loaded: !!state.loaded.seiren, clothFixed: state.seirenClothFixed || 0,
        clothReassigned: T ? (T.clothReassigned || 0) : null, daggerRigid: T ? (T.daggerRigid || null) : null,
        reverseGrip: T ? (T.seirenReverseGrip || null) : null, weaponKind: jobWeaponOf('seiren'), label: JOB_WEAPON_LABEL[jobWeaponOf('seiren')] || null,
        weapons: wp, weaponCount: ws.length,
        hasNativeWeapon: false, jobWeapon: (typeof A.jobWeaponInfo === 'function') ? A.jobWeaponInfo('seiren') : null,
      },
      newModels: newKeys.map(k => { const M = MODELS[k], E = Object.values(ENEMY_DEFS).find(d => (d.model || '') === k) || ENEMY_DEFS[k] || null; const RT = RIG_TEMPLATES[k];
        return { key: k, label: M ? M.label : null, cm: M ? M.cm : null, base: M ? M.base : null, nativeH: M ? M.nativeH : null, halfW: M ? M.halfW : null, bytes: M ? M.bytes : null, tris: M ? M.tris : null, url: M ? M.url : null,
          inModelKeys: MODEL_KEYS.indexOf(k) >= 0, inRiggedKeys: RIGGED_KEYS.indexOf(k) >= 0, loaded: !!state.loaded[k], rigJoints: RT ? Object.keys(RT.info.bones).length : 0, rigTotalBones: RT ? RT.info.totalBones : 0,
          motion: MOTION_CLASS[k] || null, enemyDef: E ? { key: E.key || null, name: E.name, model: E.model || null, scale: E.scale, grade: E.grade || null, tint: E.tint || null, lv: E.lv, hp: E.hp, atk: E.atk, boss: !!E.boss, midBoss: !!E.midBoss } : null }; }),
      enemyDefs: ['lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden_boss'].map(k => { const E = ENEMY_DEFS[k]; const M = E ? MODELS[E.model || k] : null; const mk = E ? (E.model || k) : null; const RT = mk ? RIG_TEMPLATES[mk] : null;
        return { key: k, name: E ? E.name : null, model: mk, scale: E ? E.scale : null, grade: E ? (E.grade || null) : null, tint: E ? E.tint : null, base: M ? M.base : null, totalBase: (M && E) ? +(M.base * (E.scale || 1)).toFixed(3) : null,
          loaded: !!(mk && state.loaded[mk]), rigJoints: RT ? Object.keys(RT.info.bones).length : 0, rigTotalBones: RT ? RT.info.totalBones : 0, motion: MOTION_CLASS[k] || (mk ? MOTION_CLASS[mk] : null) || null, lv: E ? E.lv : null, hp: E ? E.hp : null, atk: E ? E.atk : null }; }),
      mapModels: Object.fromEntries(Object.keys(MAP_DEFS).map(k => [k, (MAP_DEFS[k].models || []).slice()])),
    };
  };
"""
s = s[:s.index(api_anchor)] + api_new + s[s.index(api_anchor):]
log.append('A.v5623: added')

assert s != orig
open(P, 'w', encoding='utf-8').write(s)
print('\n'.join(log))
print('index.html bytes', len(s.encode('utf-8')))
