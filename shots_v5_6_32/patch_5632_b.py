#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.32 통합 패치 B — 루멘 던전 1~5층 개방 · [상점]→[던전] · 신규 몹 4종 · 일일 1시간 타이머 · 보스 쿨 MM:SS."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'index.html')
s = open(SRC, encoding='utf-8').read()
if 'v5.6.32 통합 모듈 B' in s:
    raise SystemExit('already patched B')


def rep(name, old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:160]!r}')
    s = s.replace(old, new)


# ════════════════════════════════════════════════════════════════════════
# 1) 스크립트 로드 + CONT 병합
# ════════════════════════════════════════════════════════════════════════
rep('script lumen',
    '<script src="assets/jiu3d_continent_v5621.js?v=5621"></script>',
    '<script src="assets/jiu3d_lumen_dungeon_v5632.js?v=5632"></script>\n<script src="assets/jiu3d_continent_v5621.js?v=5621"></script>')
rep('CONT merge lumen',
    'const CONT = window.JIU_CONTINENT;\n/* v5.6.24 — 신규 몬스터 10종 맵 연결',
    'const CONT = window.JIU_CONTINENT;\n'
    '/* v5.6.32 통합 모듈 B: 💎 루멘 던전 1~5층 (6×6 미궁) — JIU_LUMEN 데이터를 대륙 정본 CONT 에 런타임 병합 (정본 파일 무수정) */\n'
    '(function () { try { const L = window.JIU_LUMEN; if (!L) return; CONT.maps = CONT.maps || {}; CONT.fog = CONT.fog || {};\n'
    '  for (const k of L.keys) { if (CONT.keys.indexOf(k) < 0) CONT.keys.push(k); if (!CONT.maps[k]) CONT.maps[k] = L.maps[k]; if (L.fog && L.fog[k] != null) CONT.fog[k] = L.fog[k]; }\n'
    '} catch (e) {} })();\n'
    '/* v5.6.24 — 신규 몬스터 10종 맵 연결')

# ════════════════════════════════════════════════════════════════════════
# 2) 존 상수 (CONT_ZONES 확장)
# ════════════════════════════════════════════════════════════════════════
rep('pools const lumen zones',
    "const CONT_ZONES = { island: ISLAND_ZONES, bridge: BRIDGE_ZONES, highway: HIGHWAY_ZONES, silver_citadel: CITADEL_ZONES, cherry_path: CHERRY_PATH_ZONES, fairy_forest: FAIRY_FOREST_ZONES };\nconst CONT_ZONE_BY_ID = {}; const CONT_ZONE_MAP = {};",
    "const CONT_ZONES = { island: ISLAND_ZONES, bridge: BRIDGE_ZONES, highway: HIGHWAY_ZONES, silver_citadel: CITADEL_ZONES, cherry_path: CHERRY_PATH_ZONES, fairy_forest: FAIRY_FOREST_ZONES };\n"
    "/* v5.6.32 통합 모듈 B: 💎 루멘 던전 1~5층 존 (층당 1존) */\n"
    "const LUMEN_FLOOR_KEYS = ['lumen_f1', 'lumen_f2', 'lumen_f3', 'lumen_f4', 'lumen_f5'];\n"
    "const LUMEN_ZONES = {}; for (const _lk of LUMEN_FLOOR_KEYS) { const _lz = contZonesOf(_lk); CONT_ZONES[_lk] = _lz; LUMEN_ZONES[_lk] = _lz; }\n"
    "const CONT_ZONE_BY_ID = {}; const CONT_ZONE_MAP = {};")

# ════════════════════════════════════════════════════════════════════════
# 3) MAP_DIMS · MAP_V_BOUNDS · MAP_Z_MAX/MIN
# ════════════════════════════════════════════════════════════════════════
rep('MAP_DIMS lumen',
    "  fairy_forest:  { W: 14784, H: 8316,  SPAN: 36, tiles: 36,  cols: 6,  rows: 6 },    // v5.6.21: 🧚 ④ 요정의 안개숲 6×6 HQ v2 (q90)\n};",
    "  fairy_forest:  { W: 14784, H: 8316,  SPAN: 36, tiles: 36,  cols: 6,  rows: 6 },    // v5.6.21: 🧚 ④ 요정의 안개숲 6×6 HQ v2 (q90)\n"
    "  lumen_f1:      { W: 14784, H: 8316,  SPAN: 36, tiles: 36,  cols: 6,  rows: 6 }, lumen_f2: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f3: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f4: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f5: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 },   // v5.6.32: 💎 루멘 던전 1~5층 6×6 미궁\n};")
rep('MAP_V_BOUNDS lumen',
    "  fairy_forest:  { v0: 0.012, v1: 0.985 },\n};",
    "  fairy_forest:  { v0: 0.012, v1: 0.985 },\n  lumen_f1: { v0: 0.012, v1: 0.985 }, lumen_f2: { v0: 0.012, v1: 0.985 }, lumen_f3: { v0: 0.012, v1: 0.985 }, lumen_f4: { v0: 0.012, v1: 0.985 }, lumen_f5: { v0: 0.012, v1: 0.985 },\n};")
rep('MAP_Z_MAX lumen',
    "const MAP_Z_MAX = { island: 40.0, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80, highway: 40.0, silver_citadel: 40.0, bridge: 1.0, cherry_path: 36.0, fairy_forest: 22.0 };",
    "const MAP_Z_MAX = { island: 40.0, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80, highway: 40.0, silver_citadel: 40.0, bridge: 1.0, cherry_path: 36.0, fairy_forest: 22.0, lumen_f1: 22.0, lumen_f2: 22.0, lumen_f3: 22.0, lumen_f4: 22.0, lumen_f5: 22.0 };")
rep('MAP_Z_MIN lumen',
    "const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60, highway: -1.50, silver_citadel: -1.50, bridge: -0.6, cherry_path: -1.50, fairy_forest: -1.0 };",
    "const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60, highway: -1.50, silver_citadel: -1.50, bridge: -0.6, cherry_path: -1.50, fairy_forest: -1.0, lumen_f1: -1.0, lumen_f2: -1.0, lumen_f3: -1.0, lumen_f4: -1.0, lumen_f5: -1.0 };")

# ════════════════════════════════════════════════════════════════════════
# 4) MAP_DEFS — 루멘 던전 5맵
# ════════════════════════════════════════════════════════════════════════
lumen_defs = []
lumen_defs_src = {
    1: ("lumen_f1", "1층", "찬란한 황금 회랑", "황금 회랑", "['dwarf_raider', 'imp_blacksmith']", "{ dwarf_raider: 420, imp_blacksmith: 260 }", "saturate(1.08) brightness(1.0) contrast(1.05)"),
    2: ("lumen_f2", "2층", "호박빛 보물 광산", "호박 광산", "['lizardman_spearman', 'imp_blacksmith']", "{ lizardman_spearman: 420, imp_blacksmith: 240 }", "sepia(0.18) saturate(1.05) brightness(0.98) contrast(1.05)"),
    3: ("lumen_f3", "3층", "자수정 대금고", "자수정 금고", "['abyssal_troll', 'briar_golem']", "{ abyssal_troll: 460, briar_golem: 220 }", "saturate(0.96) brightness(0.98) contrast(1.06) hue-rotate(14deg)"),
    4: ("lumen_f4", "4층", "진홍의 용광로", "진홍 용광로", "['cursed_knight', 'tomb_warden', 'crystal_sprite', 'briar_golem']", "{ cursed_knight: 260, tomb_warden: 220, crystal_sprite: 200, briar_golem: 140 }", "sepia(0.12) saturate(1.12) brightness(0.96) contrast(1.08)"),
    5: ("lumen_f5", "5층", "칠흑·황금 심연 금고", "심연 금고", "['ogre', 'lycan', 'werewolf', 'tomb_warden']", "{ ogre: 240, lycan: 220, werewolf: 200, tomb_warden: 160 }", "saturate(0.88) brightness(0.92) contrast(1.10) hue-rotate(250deg)"),
}
for n in (1, 2, 3, 4, 5):
    mk, idx, name, short, models, pool, mmf = lumen_defs_src[n]
    lumen_defs.append(
        "  /* v5.6.32 💎 루멘 던전 %d층 (%s) — 일일 1시간 / 00:00 KST 충전 */\n"
        "  %s: {\n"
        "    key: '%s', idx: '%s', name: '루멘 던전 %s · %s', short: '%s',\n"
        "    tiles: (() => { const t = []; for (let r = 0; r < 6; r++) for (let c = 0; c < 6; c++) t.push('assets/maps/%s/tile_r' + r + '_c' + c + '.webp'); return t; })(),\n"
        "    mmSrc: 'assets/maps/%s/minimap.jpg',\n"
        "    models: %s,\n"
        "    mmFilter: '%s',\n"
        "    mmTint: null,\n"
        "    pool: %s,\n"
        "    zones: LUMEN_ZONES['%s'],\n"
        "    boss: null,\n"
        "  },\n" % (n, name, mk, mk, idx, n, name, short, mk, mk, models, mmf, pool, mk))
lumen_defs_src_join = ''.join(lumen_defs)
rep('MAP_DEFS lumen',
    "  boss_island: {\n    key: 'boss_island', idx: '①-보스룸', name: '태초의 거석 제단', short: '거석 제단',",
    lumen_defs_src_join + "  boss_island: {\n    key: 'boss_island', idx: '①-보스룸', name: '태초의 거석 제단', short: '거석 제단',")

# ════════════════════════════════════════════════════════════════════════
# 5) MOODS — 루멘 5층 무드
# ════════════════════════════════════════════════════════════════════════
rep('MOODS lumen',
    "  /* v5.6.21 대륙 6맵 신규 무드 */",
    "  /* v5.6.32 💎 루멘 던전 1~5층 무드 — 층별 팔레트 (금빛 회랑 → 호박 광산 → 자수정 금고 → 진홍 용광로 → 심연 금고) */\n"
    "  lumen_f1: { hemiSky: 0xffe6a8, hemiGround: 0x2a2008, hemiInt: 0.50, keyCol: 0xfff0c8, keyInt: 1.0, rimCol: 0xffc94a, rimInt: 1.15,\n    warmCol: 0xffc247, warmBase: 0.78, warm2Col: 0xffe08a, warm2Base: 0.34, motesCol: 0xffe9a8, motesOp: 0.66, exposure: 1.0, shade: 0.78 },\n"
    "  lumen_f2: { hemiSky: 0xffd9a0, hemiGround: 0x2a1c0c, hemiInt: 0.50, keyCol: 0xffe8c2, keyInt: 1.0, rimCol: 0xffa63c, rimInt: 1.12,\n    warmCol: 0xffa63c, warmBase: 0.76, warm2Col: 0xffcf7a, warm2Base: 0.32, motesCol: 0xffd9a0, motesOp: 0.64, exposure: 1.0, shade: 0.78 },\n"
    "  lumen_f3: { hemiSky: 0xd4c4ff, hemiGround: 0x160e26, hemiInt: 0.48, keyCol: 0xe6dcff, keyInt: 0.96, rimCol: 0xb070f0, rimInt: 1.25,\n    warmCol: 0xb88cf5, warmBase: 0.62, warm2Col: 0xe8c8ff, warm2Base: 0.30, motesCol: 0xd8c4ff, motesOp: 0.68, exposure: 0.98, shade: 0.80 },\n"
    "  lumen_f4: { hemiSky: 0xffb896, hemiGround: 0x2a0e08, hemiInt: 0.50, keyCol: 0xffd4b4, keyInt: 1.0, rimCol: 0xff6a2a, rimInt: 1.32,\n    warmCol: 0xff7a2e, warmBase: 0.86, warm2Col: 0xffc46a, warm2Base: 0.40, motesCol: 0xffb47a, motesOp: 0.72, exposure: 1.0, shade: 0.86 },\n"
    "  lumen_f5: { hemiSky: 0xa48cf0, hemiGround: 0x0c0a16, hemiInt: 0.46, keyCol: 0xd8ccff, keyInt: 0.92, rimCol: 0x9a6cff, rimInt: 1.38,\n    warmCol: 0xc49a4a, warmBase: 0.70, warm2Col: 0xf6c65a, warm2Base: 0.38, motesCol: 0xd0b8ff, motesOp: 0.70, exposure: 0.96, shade: 0.84 },\n"
    "  /* v5.6.21 대륙 6맵 신규 무드 */")

# ════════════════════════════════════════════════════════════════════════
# 6) MASK_SRC · TILE_MAPS · MM_IMGS · NAV_*
# ════════════════════════════════════════════════════════════════════════
rep('MASK_SRC lumen',
    "  fairy_forest:{ dir: 'assets/maps/fairy_v2/',  meta: 'mask_meta.json', ver: '5623', w: 5376, h: 3024 },  // v5.6.21: 🧚 요정의 안개숲\n};",
    "  fairy_forest:{ dir: 'assets/maps/fairy_v2/',  meta: 'mask_meta.json', ver: '5623', w: 5376, h: 3024 },  // v5.6.21: 🧚 요정의 안개숲\n"
    "  lumen_f1: { dir: 'assets/maps/lumen_f1/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 }, lumen_f2: { dir: 'assets/maps/lumen_f2/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 }, lumen_f3: { dir: 'assets/maps/lumen_f3/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 }, lumen_f4: { dir: 'assets/maps/lumen_f4/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 }, lumen_f5: { dir: 'assets/maps/lumen_f5/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 },   // v5.6.32: 💎 루멘 던전 1~5층 (6×6)\n};")
rep('TILE_MAPS lumen',
    "  fairy_forest: { base: 'assets/maps/fairy_v2/', cols: 6, rows: 6, fallback: 'assets/maps/fairy_v2/minimap.jpg' },\n};",
    "  fairy_forest: { base: 'assets/maps/fairy_v2/', cols: 6, rows: 6, fallback: 'assets/maps/fairy_v2/minimap.jpg' },\n"
    "  lumen_f1: { base: 'assets/maps/lumen_f1/', cols: 6, rows: 6, fallback: 'assets/maps/lumen_f1/minimap.jpg' }, lumen_f2: { base: 'assets/maps/lumen_f2/', cols: 6, rows: 6, fallback: 'assets/maps/lumen_f2/minimap.jpg' }, lumen_f3: { base: 'assets/maps/lumen_f3/', cols: 6, rows: 6, fallback: 'assets/maps/lumen_f3/minimap.jpg' }, lumen_f4: { base: 'assets/maps/lumen_f4/', cols: 6, rows: 6, fallback: 'assets/maps/lumen_f4/minimap.jpg' }, lumen_f5: { base: 'assets/maps/lumen_f5/', cols: 6, rows: 6, fallback: 'assets/maps/lumen_f5/minimap.jpg' },   // v5.6.32 루멘 던전\n};")
rep('MM_IMGS lumen',
    "bridge: { tiles: [] }, cherry_path: { tiles: [] }, fairy_forest: { tiles: [] } };",
    "bridge: { tiles: [] }, cherry_path: { tiles: [] }, fairy_forest: { tiles: [] }, lumen_f1: { tiles: [] }, lumen_f2: { tiles: [] }, lumen_f3: { tiles: [] }, lumen_f4: { tiles: [] }, lumen_f5: { tiles: [] } };")
rep('NAV_DS lumen', "const NAV_DS_BY_MAP = { island: 12, bridge: 6, highway: 12, silver_citadel: 12, cherry_path: 8, fairy_forest: 12, catacomb: 8, duel_arena: 8 };",
    "const NAV_DS_BY_MAP = { island: 12, bridge: 6, highway: 12, silver_citadel: 12, cherry_path: 8, fairy_forest: 12, catacomb: 8, duel_arena: 8, lumen_f1: 12, lumen_f2: 12, lumen_f3: 12, lumen_f4: 12, lumen_f5: 12 };")
rep('NAV_CLEAR lumen', "const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 10, fairy_forest: 10 };",
    "const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 10, fairy_forest: 10, lumen_f1: 10, lumen_f2: 10, lumen_f3: 10, lumen_f4: 10, lumen_f5: 10 };")
rep('NAV_CLEAR_H lumen', "const NAV_CLEAR_H_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 6, fairy_forest: 8 };",
    "const NAV_CLEAR_H_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 6, fairy_forest: 8, lumen_f1: 8, lumen_f2: 8, lumen_f3: 8, lumen_f4: 8, lumen_f5: 8 };")
rep('NAV_CLEAR_V lumen', "const NAV_CLEAR_V_BY_MAP = { island: 1, catacomb: 10, duel_arena: 6, highway: 1, silver_citadel: 1, bridge: 1, cherry_path: 2, fairy_forest: 2 };",
    "const NAV_CLEAR_V_BY_MAP = { island: 1, catacomb: 10, duel_arena: 6, highway: 1, silver_citadel: 1, bridge: 1, cherry_path: 2, fairy_forest: 2, lumen_f1: 2, lumen_f2: 2, lumen_f3: 2, lumen_f4: 2, lumen_f5: 2 };")

# ════════════════════════════════════════════════════════════════════════
# 7) 신규 몹 4종 — MODELS · MODEL_KEYS · RIGGED_KEYS · MOTION_CLASS · MONSTER_DROPS · ENEMY_DEFS
# ════════════════════════════════════════════════════════════════════════
rep('MODELS lumen 4',
    "  goblin:     { key: 'goblin',     label: '고블린',       short: '고블린',  sex: 'm', grade: 'monster',  cm: 108,   base: 0.675, nativeH: 1.000, halfW: 0.359, rigged: true,  eager: true,  url: 'assets/goblin_h35_opt.glb',     bytes: 2528156, tris: 42596 },",
    "  goblin:     { key: 'goblin',     label: '고블린',       short: '고블린',  sex: 'm', grade: 'monster',  cm: 108,   base: 0.675, nativeH: 1.000, halfW: 0.359, rigged: true,  eager: true,  url: 'assets/goblin_h35_opt.glb',     bytes: 2528156, tris: 42596 },\n"
    "  /* v5.6.32 💎 루멘 던전 1~3층 맨손 4종 — Tripo H3.5 20k + Mixamo 65본 (0 크레딧 추가 · 원본 무손실 복사) */\n"
    "  dwarf_raider:       { key: 'dwarf_raider',       label: '드워프 도굴꾼',   short: '드워프',     sex: 'm', grade: 'monster', cm: 140, base: 0.875,  nativeH: 0.981, halfW: 0.348, rigged: true, eager: false, url: 'assets/dwarf_raider_h35_opt.glb',       bytes: 1079192, tris: 19718 },\n"
    "  imp_blacksmith:     { key: 'imp_blacksmith',     label: '임프 대장장이',   short: '임프',       sex: 'm', grade: 'monster', cm: 110, base: 0.6875, nativeH: 0.979, halfW: 0.275, rigged: true, eager: false, url: 'assets/imp_blacksmith_h35_opt.glb',     bytes: 945128,  tris: 19598 },\n"
    "  lizardman_spearman: { key: 'lizardman_spearman', label: '리자드맨 창병',   short: '리자드맨',   sex: 'm', grade: 'monster', cm: 190, base: 1.1875, nativeH: 0.981, halfW: 0.388, rigged: true, eager: false, url: 'assets/lizardman_spearman_h35_opt.glb', bytes: 1236248, tris: 19240 },\n"
    "  abyssal_troll:      { key: 'abyssal_troll',      label: '심연 트롤',       short: '심연 트롤',  sex: 'm', grade: 'monster', cm: 230, base: 1.4375, nativeH: 0.980, halfW: 0.307, rigged: true, eager: false, url: 'assets/abyssal_troll_h35_opt.glb',      bytes: 1173708, tris: 18714 },")
rep('MODEL_KEYS lumen', "  'werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss', 'morgas', 'arin', 'irin'];",
    "  'werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss', 'morgas', 'arin', 'irin', 'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll'];   // v5.6.32: 루멘 1~3층 맨손 4종")
rep('RIGGED_KEYS lumen', "'werewolf', 'dark_elf_archer', 'selene', 'morgas', 'arin', 'irin'];   // v5.6.26: 셀레네",
    "'werewolf', 'dark_elf_archer', 'selene', 'morgas', 'arin', 'irin', 'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll'];   // v5.6.32: 루멘 맨손 4종 (65본) · v5.6.26: 셀레네")
rep('MOTION_CLASS lumen', "  goblin: 'beast', kobalt: 'beast', ghoul: 'beast', skeleton: 'undead', zombie: 'undead', skeleton_soldier: 'soldier', skeleton_lancer: 'lancer', morgas_boss: 'boss',",
    "  goblin: 'beast', kobalt: 'beast', ghoul: 'beast', skeleton: 'undead', zombie: 'undead', skeleton_soldier: 'soldier', skeleton_lancer: 'lancer', morgas_boss: 'boss', dwarf_raider: 'beast', imp_blacksmith: 'beast', lizardman_spearman: 'beast', abyssal_troll: 'beast',")
rep('MONSTER_DROPS lumen',
    "  ghoul: {\"gearPct\": 1.8, \"scrollPct\": 0.85, \"stonePct\": 0.6, \"redPotionPct\": 3.8, \"bluePotionPct\": 2.2, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},",
    "  ghoul: {\"gearPct\": 1.8, \"scrollPct\": 0.85, \"stonePct\": 0.6, \"redPotionPct\": 3.8, \"bluePotionPct\": 2.2, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},\n"
    "  dwarf_raider: {\"gearPct\": 2.4, \"scrollPct\": 1.0, \"stonePct\": 0.8, \"redPotionPct\": 4.2, \"bluePotionPct\": 2.4, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},\n"
    "  imp_blacksmith: {\"gearPct\": 2.4, \"scrollPct\": 1.0, \"stonePct\": 0.8, \"redPotionPct\": 4.2, \"bluePotionPct\": 2.4, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},\n"
    "  lizardman_spearman: {\"gearPct\": 2.8, \"scrollPct\": 1.2, \"stonePct\": 1.0, \"redPotionPct\": 4.6, \"bluePotionPct\": 2.6, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},\n"
    "  abyssal_troll: {\"gearPct\": 3.2, \"scrollPct\": 1.4, \"stonePct\": 1.2, \"redPotionPct\": 5.0, \"bluePotionPct\": 2.8, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},")
rep('ENEMY_DEFS lumen',
    "  ghoul: { name: '구울', race: 'undead', lv: 17, levelRule: 'max_zone_min', hp: 367, atk: 9, exp: 55, lumen: 32, speed: 0.86, cd: 1.4, aggro: 5.0, range: 0.5, scale: 1.0, passive: false, dot: '#ff7a9a', dotR: 5.8, drops: MONSTER_DROPS.ghoul },",
    "  ghoul: { name: '구울', race: 'undead', lv: 17, levelRule: 'max_zone_min', hp: 367, atk: 9, exp: 55, lumen: 32, speed: 0.86, cd: 1.4, aggro: 5.0, range: 0.5, scale: 1.0, passive: false, dot: '#ff7a9a', dotR: 5.8, drops: MONSTER_DROPS.ghoul },\n"
    "  /* v5.6.32 💎 루멘 던전 1~3층 맨손 4종 — Tripo H3.5 65본 3D 전용 몹 */\n"
    "  dwarf_raider: { name: '드워프 도굴꾼', model: 'dwarf_raider', race: 'dwarf', lv: 29, levelRule: 'max_zone_min', hp: 1480, atk: 24, exp: 215, lumen: 142, speed: 0.78, cd: 1.55, aggro: 5.2, range: 0.62, scale: 1.0, passive: false, dot: '#ffc247', dotR: 7.4, tint: [1.0, 0.97, 0.92], emissive: 0x241604, emInt: 0.05, rim: { top: 0xffd27a, bottom: 0x4a2c0a, strength: 0.30, power: 2.4 }, aura: 0xffb84d, drops: MONSTER_DROPS.dwarf_raider },\n"
    "  imp_blacksmith: { name: '임프 대장장이', model: 'imp_blacksmith', race: 'demon', lv: 31, levelRule: 'max_zone_min', hp: 1420, atk: 27, exp: 232, lumen: 152, speed: 0.92, cd: 1.35, aggro: 5.4, range: 0.58, scale: 1.0, passive: false, dot: '#ff7a4d', dotR: 7.0, tint: [1.0, 0.95, 0.92], emissive: 0x2a0c04, emInt: 0.06, rim: { top: 0xff9a5a, bottom: 0x4a1808, strength: 0.34, power: 2.4 }, aura: 0xff7a3c, drops: MONSTER_DROPS.imp_blacksmith },\n"
    "  lizardman_spearman: { name: '리자드맨 창병', model: 'lizardman_spearman', race: 'lizard', lv: 37, levelRule: 'max_zone_min', hp: 2450, atk: 34, exp: 335, lumen: 212, speed: 0.74, cd: 1.7, aggro: 5.4, range: 0.74, scale: 1.0, passive: false, dot: '#5ee6c8', dotR: 7.8, tint: [0.96, 1.0, 0.98], emissive: 0x06201c, emInt: 0.06, rim: { top: 0x6ff0d0, bottom: 0x0e4a40, strength: 0.34, power: 2.4 }, aura: 0x4fd8c0, drops: MONSTER_DROPS.lizardman_spearman },\n"
    "  abyssal_troll: { name: '심연 트롤', model: 'abyssal_troll', race: 'giant', lv: 43, levelRule: 'max_zone_min', hp: 3700, atk: 46, exp: 438, lumen: 262, speed: 0.66, cd: 2.0, aggro: 5.6, range: 0.84, scale: 1.0, passive: false, dot: '#9fdcb4', dotR: 8.6, tint: [0.95, 1.0, 0.97], emissive: 0x0a2018, emInt: 0.06, rim: { top: 0xa8f0c8, bottom: 0x144a34, strength: 0.36, power: 2.3 }, aura: 0x8fe0b8, drops: MONSTER_DROPS.abyssal_troll },")

# ════════════════════════════════════════════════════════════════════════
# 8) applyMap · switchMap · deathRespawn — 루멘 분기
# ════════════════════════════════════════════════════════════════════════
rep('applyMap default spawn lumen',
    "    } else {\n      const sp0 = islandSpawnWorld();   // v5.3: 구 ①-1/①-2/①-3 스테이지 세이브도 안전하게 새 부두 스폰으로\n      karinaUnit.x = sp0.x; karinaUnit.z = sp0.z;\n    }",
    "    } else if (CONT.maps[key] && CONT.maps[key].dungeon) {\n      /* v5.6.32: 루멘 던전 기본 입구 스폰 */\n      const spD0 = CONT.maps[key].spawn;\n      karinaUnit.x = worldXFromBgU(spD0[0]); const zD0 = zFromBgV(spD0[1]); karinaUnit.z = zD0 == null ? 0 : zD0;\n    } else {\n      const sp0 = islandSpawnWorld();   // v5.3: 구 ①-1/①-2/①-3 스테이지 세이브도 안전하게 새 부두 스폰으로\n      karinaUnit.x = sp0.x; karinaUnit.z = sp0.z;\n    }")
rep('applyMap cont default entry lumen',
    "  if (karinaUnit && (key === 'bridge' || key === 'cherry_path' || key === 'fairy_forest') && !(opts.restoreX != null && opts.restoreZ != null) && !opts.contArrive) {",
    "  if (karinaUnit && (key === 'bridge' || key === 'cherry_path' || key === 'fairy_forest' || (CONT.maps[key] && CONT.maps[key].dungeon)) && !(opts.restoreX != null && opts.restoreZ != null) && !opts.contArrive) {")
rep('switchMap toast lumen',
    "    else if (changed && key === 'fairy_forest') toast('④ 요정의 안개숲 진입 — Lv.35~46', 'teal');\n    else if (changed) toast('① 태초의 섬으로 귀환', 'teal');",
    "    else if (changed && key === 'fairy_forest') toast('④ 요정의 안개숲 진입 — Lv.35~46', 'teal');\n    else if (changed && key.indexOf('lumen_') === 0) { const _LM = CONT.maps[key] || {}; toast('💎 ' + (_LM.name || key) + ' 진입 — 남은 이용 시간 ' + v5632DungeonFmt(v5632DungeonLeftSec()), 'gold'); }\n    else if (changed) toast('① 태초의 섬으로 귀환', 'teal');")
rep('deathRespawn lumen',
    "  if (isContMap(mapKey) && CONT.deathRespawn[mapKey]) { const t = CONT.deathRespawn[mapKey]; return { zoneId: t.zone, map: mapKey, name: t.name, u: t.u, v: t.v }; }",
    "  if (mapKey.indexOf('lumen_') === 0) { const t = CONT.deathRespawn.silver_citadel; return { zoneId: t.zone, map: 'silver_citadel', name: t.name, u: t.u, v: t.v }; }   /* v5.6.32: 던전 사망 → ③ 백은 마을 귀환 */\n  if (isContMap(mapKey) && CONT.deathRespawn[mapKey]) { const t = CONT.deathRespawn[mapKey]; return { zoneId: t.zone, map: mapKey, name: t.name, u: t.u, v: t.v }; }")
rep('zoneShortOf lumen',
    "  for (const z of FAIRY_FOREST_ZONES) if (z.id === zoneId) return z.short || z.name;\n  return null;\n}",
    "  for (const z of FAIRY_FOREST_ZONES) if (z.id === zoneId) return z.short || z.name;\n  for (const _lk of LUMEN_FLOOR_KEYS) for (const z of (LUMEN_ZONES[_lk] || [])) if (z.id === zoneId) return z.short || z.name;   /* v5.6.32 루멘 던전 */\n  return null;\n}")

# ════════════════════════════════════════════════════════════════════════
# 9) 우측 퀵메뉴 [상점] → [던전] (#76884) + 시트 'dungeon' 등록
# ════════════════════════════════════════════════════════════════════════
rep('btnShop → btnDungeon HTML',
    '    <button class="icbtn" id="btnShop" type="button" aria-label="상점 (단축키 B)" title="상점 (B)">\n      <span class="menu-ic" style="--mc:1;--mr:1"></span>\n      <span class="iclab" aria-hidden="true">상점</span>\n      <span class="kbd" aria-hidden="true">B</span>\n    </button>',
    '    <!-- v5.6.32 (#76884 · #76860): [상점] 자리 그대로 → [던전] 교체 — 탭하면 루멘 던전 1~5층 (일일 1시간 / 00:00 KST 충전) 선택·입장 -->\n'
    '    <button class="icbtn" id="btnDungeon" type="button" aria-label="던전 (단축키 B)" title="던전 — 루멘 던전 1~5층 · 일일 1시간 / 00:00 KST 충전 (B)">\n'
    '      <span class="menu-ic" style="--mc:1;--mr:1"></span>\n'
    '      <span class="iclab" aria-hidden="true">던전</span>\n'
    '      <span class="icbadge" id="dockDungeon" style="display:none">0</span>\n'
    '      <span class="kbd" aria-hidden="true">B</span>\n'
    '    </button>')
# btnShop 변수/핸들러 → btnDungeon
rep('btnShop const ref', "const btnShop = document.getElementById('btnShop');", "const btnShop = document.getElementById('btnShop'); const btnDungeon = document.getElementById('btnDungeon');")
rep('btnShop handler', "btnShop.addEventListener('click', () => openSheet('shop'));",
    "btnShop.addEventListener('click', () => openSheet('shop'));\nif (btnDungeon) btnDungeon.addEventListener('click', () => openSheet('dungeon'));   /* v5.6.32: [던전] 퀵메뉴 → 루멘 던전 1~5층 선택·입장 */")
rep('openSheet whitelist dungeon',
    "if (name !== 'summon' && name !== 'roster' && name !== 'party' && name !== 'bag' && name !== 'shop' && name !== 'settings' && name !== 'exped' && name !== 'story' && name !== 'agit' && name !== 'codex' && name !== 'synth' && name !== 'quest') return;",
    "if (name !== 'summon' && name !== 'roster' && name !== 'party' && name !== 'bag' && name !== 'shop' && name !== 'settings' && name !== 'exped' && name !== 'story' && name !== 'agit' && name !== 'codex' && name !== 'synth' && name !== 'quest' && name !== 'dungeon') return;")
rep('renderSheet dungeon branch',
    "  sheetTabs.innerHTML = '';\n  sheetFoot.innerHTML = '';\n  if (sh === 'summon') {",
    "  sheetTabs.innerHTML = '';\n  sheetFoot.innerHTML = '';\n  if (sh === 'dungeon') { try { renderDungeonSheet(); } catch (eDN) { sheetBody.innerHTML = '<div class=\"empty-note\">던전 화면을 불러오지 못했습니다.</div>'; } return; }   /* v5.6.32: 💎 루멘 던전 1~5층 */\n  if (sh === 'summon') {")
# 키보드 B → 던전
rep('keyboard b dungeon', "  if (lk === 'b') { e.preventDefault(); shortcutSheet('shop'); return; }", "  if (lk === 'b') { e.preventDefault(); shortcutSheet('dungeon'); return; }")
rep('shortcutSheet shop ref', "function shortcutSheet(name) {", "function shortcutSheet(name) {   /* v5.6.32: 'b' → dungeon */")
# 시트 클릭 액션 (dungeon-enter / dungeon-leave)
rep('sheet click dungeon act',
    "  if (act === 'hs-filter') { state.heroStoryFilter = el.dataset.grade || 'all'; state.heroStoryOpen = null; renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} return; }\n  if (act === 'hero-story') {",
    "  if (act === 'hs-filter') { state.heroStoryFilter = el.dataset.grade || 'all'; state.heroStoryOpen = null; renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} return; }\n"
    "  else if (act === 'dungeon-enter') { const fn = parseInt(el.dataset.floor, 10) || 1; if (window.__JIU3D__ && window.__JIU3D__.v5632 && typeof v5632DungeonEnter === 'function') { try { v5632DungeonEnter(fn); } catch (eDE) {} } return; }\n"
    "  else if (act === 'dungeon-leave') { try { v5632DungeonLeave('manual'); } catch (eDL) {} return; }\n"
    "  if (act === 'hero-story') {")

# ════════════════════════════════════════════════════════════════════════
# 10) 루멘 던전 모듈 (일일 1시간 타이머 · UI · 입장/퇴장) + 메인 루프 틱
# ════════════════════════════════════════════════════════════════════════
DUNGEON_MODULE = r'''
/* ═════════════ v5.6.32 통합 모듈 B — 💎 루멘 던전 1~5층 (일일 1시간 / 00:00 KST 충전) ═════════════
   · 일일 이용 시간: save.dungeon = { date:'YYYY-MM-DD'(KST), leftSec:3600 } · 00:00 KST 날짜가 바뀌면 3600초 자동 충전
   · 던전 안(state.map = lumen_fN)에 있는 동안에만 시간이 흐릅니다.
   · [던전] 퀵메뉴 → 1~5층 카드 → [입장] · [던전에서 나가기] · 층 포탈(F1→F2→…→F5→③ 백은의 성채). */
const V5632_DUNGEON_MAX = 3600;
function v5632KstDate() {
  const d = new Date(Date.now() + 9 * 3600 * 1000);
  return d.getUTCFullYear() + '-' + String(d.getUTCMonth() + 1).padStart(2, '0') + '-' + String(d.getUTCDate()).padStart(2, '0');
}
function v5632DungeonState() {
  if (!save) return { date: v5632KstDate(), leftSec: V5632_DUNGEON_MAX };
  if (!save.dungeon || typeof save.dungeon !== 'object') save.dungeon = { date: v5632KstDate(), leftSec: V5632_DUNGEON_MAX, lastFloor: 0 };
  const today = v5632KstDate();
  if (save.dungeon.date !== today) { save.dungeon.date = today; save.dungeon.leftSec = V5632_DUNGEON_MAX; save.dungeon.rechargedAt = Date.now(); try { saveNow(); } catch (e) {} }
  if (typeof save.dungeon.leftSec !== 'number' || !isFinite(save.dungeon.leftSec)) save.dungeon.leftSec = V5632_DUNGEON_MAX;
  save.dungeon.leftSec = Math.max(0, Math.min(V5632_DUNGEON_MAX, save.dungeon.leftSec));
  return save.dungeon;
}
function v5632DungeonLeftSec() { return Math.max(0, v5632DungeonState().leftSec || 0); }
function v5632DungeonFmt(sec) { sec = Math.max(0, Math.floor(Number(sec) || 0)); const m = Math.floor(sec / 60), s = sec % 60; return String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0'); }
function v5632InDungeon() { return !!(state.map && state.map.indexOf('lumen_') === 0); }
function v5632DungeonTick(dt) {
  try {
    if (!save || !state.playing || !V5632.ready) return;
    if (!v5632InDungeon() || state.view !== 'battle') return;
    const D = v5632DungeonState();
    const d = Math.max(0, Math.min(dt || 0, 0.5));
    D.leftSec = Math.max(0, D.leftSec - d);
    state.dungeonTickAt = Date.now();
    if (D.leftSec <= 0) { v5632DungeonLeave('timeout'); return; }
    if (!state.dungeonSaveT || Date.now() - state.dungeonSaveT > 4000) { state.dungeonSaveT = Date.now(); try { saveNow(); } catch (e) {} }
    try { const el = document.getElementById('dungeonLeft'); if (el) el.textContent = v5632DungeonFmt(D.leftSec); } catch (e2) {}
    try { const el2 = document.getElementById('dockDungeon'); if (el2) el2.textContent = v5632DungeonFmt(D.leftSec); } catch (e3) {}
  } catch (e) {}
}
function v5632DungeonEnter(floorNum) {
  const mk = 'lumen_f' + (parseInt(floorNum, 10) || 1);
  const M = (CONT.maps || {})[mk]; if (!M) return Promise.resolve({ ok: false, reason: 'no_map' });
  const D = v5632DungeonState();
  if (D.leftSec <= 0) { try { toast('⏳ 오늘의 루멘 던전 이용 시간을 모두 사용했습니다 — 00:00 KST 에 1시간 충전', ''); } catch (e) {} return Promise.resolve({ ok: false, reason: 'no_time', leftSec: 0 }); }
  const lc = (typeof leaderCompOf === 'function') ? leaderCompOf() : null;
  const lv = lc ? (lc.lv || 1) : 1, req = M.lvReq || 1;
  if (lv < req) { try { toast('🔒 ' + M.name + ' — Lv.' + req + '+ 이상 입장 가능 (현재 Lv.' + lv + ')', ''); } catch (e2) {} return Promise.resolve({ ok: false, reason: 'level', lv: lv, req: req }); }
  if (!v5632InDungeon() && karinaUnit) state.dungeonReturn = { map: state.map, x: +karinaUnit.x.toFixed(3), z: +karinaUnit.z.toFixed(3) };
  const sp = (M.zones && M.zones[0] && M.zones[0].spawn) || M.spawn;
  try { if (state.sheet) closeSheet(); } catch (e3) {}
  state.dungeonFloor = parseInt(floorNum, 10) || 1;
  D.lastFloor = state.dungeonFloor;
  return switchMap(mk, { force: true, contArrive: { map: mk, u: sp[0], v: sp[1] } }).then(ok => {
    if (ok) { try { saveNow(); } catch (e4) {} try { toast('💎 루멘 던전 ' + state.dungeonFloor + '층 입장 — 남은 이용 시간 ' + v5632DungeonFmt(v5632DungeonLeftSec()), 'gold'); } catch (e5) {} }
    return { ok: !!ok, map: mk, floor: state.dungeonFloor, leftSec: v5632DungeonLeftSec() };
  });
}
function v5632DungeonLeave(reason) {
  try { if (state.sheet) closeSheet(); } catch (e) {}
  const ret = state.dungeonReturn;
  if (ret && ret.map && MAP_DEFS[ret.map] && ret.map.indexOf('lumen_') !== 0) {
    return switchMap(ret.map, { force: true, restoreX: ret.x, restoreZ: ret.z }).then(() => {
      try { toast(reason === 'timeout' ? '⏳ 던전 이용 시간 종료 — ' + (MAP_DEFS[ret.map].name || ret.map) + ' 로 귀환' : '🚪 던전에서 나왔습니다 — ' + (MAP_DEFS[ret.map].name || ret.map), reason === 'timeout' ? '' : 'teal'); } catch (e2) {}
      return { ok: true, map: ret.map, reason: reason || 'manual' };
    });
  }
  return switchMap('silver_citadel', { force: true, contArrive: { map: 'silver_citadel', u: 0.32438, v: 0.45455 } }).then(() => {
    try { toast(reason === 'timeout' ? '⏳ 던전 이용 시간 종료 — ③ 백은의 성채로 귀환' : '🚪 던전에서 나왔습니다 — ③ 백은의 성채', reason === 'timeout' ? '' : 'teal'); } catch (e3) {}
    return { ok: true, map: 'silver_citadel', reason: reason || 'manual' };
  });
}
function v5632BossCdLineHtml() {
  try {
    const ra = (save && save.bossRespawnAtMs) || {}; const now = Date.now(); const out = [];
    for (const k of ['boss_catacomb', 'boss_island']) { const t = Number(ra[k]) || 0; const M = MAP_DEFS[k] || {}; if (t > now) out.push((k === 'boss_catacomb' ? '👑 모르가스' : '🪓 카르툰') + ' <b>' + v5632DungeonFmt((t - now) / 1000) + '</b>'); }
    if (!out.length) return '';
    return '<div class="inv-meta" style="margin-top:6px"><span>⏳ 보스 리스폰 (localStorage 영구 저장 · 새로고침 유지)</span><span>' + out.join(' · ') + '</span></div>';
  } catch (e) { return ''; }
}
function renderDungeonSheet() {
  const D = v5632DungeonState(); const left = v5632DungeonLeftSec();
  const lc = (typeof leaderCompOf === 'function') ? leaderCompOf() : null; const lv = lc ? (lc.lv || 1) : 1;
  const keys = (window.JIU_LUMEN && window.JIU_LUMEN.keys) || [];
  sheetTabs.innerHTML = '<h2 class="sheet-title big">💎 루멘 던전</h2>';
  let html = '<div class="inv-meta"><span>일일 <b>1시간</b> (00:00 KST 자동 충전) · 남은 시간 <b id="dungeonLeft">' + v5632DungeonFmt(left) + '</b></span><span>내 레벨 <b>Lv.' + lv + '</b></span></div>';
  html += '<div class="empty-small" style="padding:4px 2px 8px">6×6 미궁 — 입구 계단에서 시작해 층별 포탈로 다음 층으로 이어집니다. 던전 안에 있는 동안에만 이용 시간이 줄어듭니다.</div>';
  if (!keys.length) html += '<div class="empty-note">루멘 던전 데이터를 불러오지 못했습니다.</div>';
  for (let i = 0; i < keys.length; i++) {
    const mk = keys[i]; const M = (CONT.maps || {})[mk]; if (!M) continue;
    const z = (M.zones && M.zones[0]) || {}; const req = M.lvReq || z.lvReq || 1;
    const locked = lv < req; const here = state.map === mk;
    const pool = Object.keys(z.pool || {}).map(k => ((ENEMY_DEFS[k] || {}).name || k)).join(' · ');
    const port = ((M.portals || [])[0] || {}).label || '';
    const canGo = !locked && left > 0 && state.playing && (state.view === 'battle');
    html += '<div class="v5632-dcard' + (locked ? ' locked' : '') + (here ? ' here' : '') + '" data-dungeon-floor="' + mk + '">' +
      '<div class="v5632-dhead"><span class="v5632-didx">' + escHtml(M.idx || '') + '</span><b class="v5632-dnm">' + escHtml(M.floorTitle || M.name || mk) + '</b>' +
      '<span class="v5632-dlv' + (locked ? ' lock' : '') + '">' + (locked ? '🔒 ' : '') + 'Lv.' + req + '+</span>' + (here ? '<span class="v5632-dhere">지금 여기</span>' : '') + '</div>' +
      '<div class="v5632-dsub">' + escHtml(M.theme || '') + ' · 몹 ' + escHtml(M.lvBand || (z.lvMin + '~' + z.lvMax)) + '</div>' +
      '<div class="v5632-dmobs">' + escHtml(pool) + '</div>' +
      '<div class="v5632-dfoot"><span class="v5632-dport">🌀 ' + escHtml(port) + '</span>' +
      '<button class="btn' + (canGo ? ' primary' : '') + '" type="button" data-act="dungeon-enter" data-floor="' + (i + 1) + '"' + (canGo ? '' : ' disabled aria-disabled="true" style="opacity:.45"') + '>' + (locked ? 'Lv.' + req + ' 필요' : (left <= 0 ? '시간 소진' : (here ? '다시 입장' : '입장'))) + '</button></div></div>';
  }
  if (v5632InDungeon()) html += '<div class="v5632-dleave"><button class="btn" type="button" data-act="dungeon-leave">🚪 던전에서 나가기</button><span class="v5632-dnote">나가도 이용 시간은 사라지지 않아요 (남은 시간 ' + v5632DungeonFmt(left) + ')</span></div>';
  if (left <= 0) html += '<div class="v5632-dnote" style="padding:6px 2px">⏳ 오늘의 1시간을 모두 사용했습니다. 00:00 KST 에 1시간으로 다시 충전됩니다.</div>';
  html += v5632BossCdLineHtml();
  sheetBody.innerHTML = html;
  sheetFoot.innerHTML = '<button class="btn" type="button" data-act="close">닫기</button>';
  try { const el = document.getElementById('dockDungeon'); if (el) { el.style.display = ''; el.textContent = v5632DungeonFmt(left); } } catch (e) {}
}
/* 퀵메뉴 [던전] 배지 — 남은 시간 표시 (1분마다 갱신) */
function v5632DungeonBadgeTick() {
  try { const el = document.getElementById('dockDungeon'); if (!el) return; const D = v5632DungeonState(); el.style.display = ''; el.textContent = v5632DungeonFmt(D.leftSec); } catch (e) {}
}
(function () { try { const st = document.createElement('style'); st.id = 'v5632Css'; st.textContent =
  '.v5632-dcard{position:relative;margin:0 0 8px;padding:9px 11px 9px;border-radius:12px;border:1px solid rgba(200,155,60,.35);background:linear-gradient(180deg,rgba(22,24,32,.92),rgba(12,13,18,.94));box-shadow:0 2px 10px rgba(0,0,0,.35)}' +
  '.v5632-dcard.here{border-color:rgba(255,210,110,.85);box-shadow:0 0 0 1px rgba(255,210,110,.25),0 2px 12px rgba(0,0,0,.4)}' +
  '.v5632-dcard.locked{opacity:.72;filter:saturate(.7)}' +
  '.v5632-dhead{display:flex;align-items:center;gap:7px;flex-wrap:wrap}' +
  '.v5632-didx{font-size:10px;font-weight:900;color:#1b1306;background:linear-gradient(180deg,#ffe08a,#f0b23c);border-radius:6px;padding:1px 6px;letter-spacing:.02em}' +
  '.v5632-dnm{font-size:13px;font-weight:900;color:#ffe9b8;letter-spacing:-.01em}' +
  '.v5632-dlv{margin-left:auto;font-size:10.5px;font-weight:800;color:#9fd8ff;font-family:"JetBrains Mono",ui-monospace,monospace}' +
  '.v5632-dlv.lock{color:#ff9a9a}' +
  '.v5632-dhere{font-size:9.5px;font-weight:900;color:#0a1a12;background:#7dffc0;border-radius:6px;padding:1px 6px}' +
  '.v5632-dsub{margin-top:3px;font-size:10.5px;color:#b9c4cf;line-height:1.35}' +
  '.v5632-dmobs{margin-top:2px;font-size:10px;color:#e8c97a;font-weight:700;line-height:1.35}' +
  '.v5632-dfoot{display:flex;align-items:center;gap:8px;margin-top:6px}' +
  '.v5632-dport{flex:1 1 auto;font-size:10px;color:#a5b2bd;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
  '.v5632-dfoot .btn{flex:0 0 auto;min-width:78px}' +
  '.v5632-dleave{display:flex;align-items:center;gap:8px;margin:4px 0 6px}' +
  '.v5632-dnote{font-size:10px;color:#93a0aa}' +
  '#dockDungeon{font-size:8.5px;padding:0 3px}';
  document.head.appendChild(st); } catch (e) {} })();
/* ═════════════ v5.6.32 통합 모듈 B 끝 ═════════════ */
'''
rep('dungeon module insert',
    "/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */",
    "/* ═════════════ v5.6.32 통합 모듈 B — 루멘 던전 UI/타이머 ═════════════ */\n" + DUNGEON_MODULE + "\n/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */")
rep('dungeon tick in main loop',
    "  if (view === 'battle') updateBattle(dt, t);\n\n  // 가시성 집합",
    "  if (view === 'battle') updateBattle(dt, t);\n  try { v5632DungeonTick(dt); } catch (eDNTick) {}   // v5.6.32: 💎 루멘 던전 일일 1시간 타이머\n  try { if (!state.dungeonBadgeT || now - state.dungeonBadgeT > 30000) { state.dungeonBadgeT = now; v5632DungeonBadgeTick(); } } catch (eDNBadge) {}\n\n  // 가시성 집합")

# V5632 상태 객체 (attach 전) — 초기화 플래그
rep('V5632 ready flag',
    "/* ═════════════ v5.6.32 통합 모듈 B — 루멘 던전 UI/타이머 ═════════════ */",
    "var V5632 = window.__JIU3D_V5632_STATE__ || (window.__JIU3D_V5632_STATE__ = { ready: true, mod: 'v5.6.32' });\n/* ═════════════ v5.6.32 통합 모듈 B — 루멘 던전 UI/타이머 ═════════════ */")

# ════════════════════════════════════════════════════════════════════════
# 11) API 확장 — v5632 에 던전/보스쿨 검증 메서드 추가
# ════════════════════════════════════════════════════════════════════════
rep('API v5632 dungeon',
    "        hitUi: () => { const line = document.getElementById('msStatLine');",
    "        dungeon: () => { const D = v5632DungeonState(); const lc = (typeof leaderCompOf === 'function') ? leaderCompOf() : null; return { map: state.map, inDungeon: v5632InDungeon(), leftSec: +D.leftSec.toFixed(1), leftFmt: v5632DungeonFmt(D.leftSec), date: D.date, lastFloor: D.lastFloor || 0, leaderLv: lc ? lc.lv : null, floorKeys: (window.JIU_LUMEN && window.JIU_LUMEN.keys) || [], maps: LUMEN_FLOOR_KEYS.map(k => { const M = CONT.maps[k] || {}; const z = (M.zones || [])[0] || {}; return { key: k, name: M.name, lvReq: M.lvReq, lvBand: M.lvBand, pool: Object.keys(z.pool || {}), camps: (z.camps || []).length, slots: (z.camps || []).reduce((a, c) => a + (c.size || 1), 0), portal: (M.portals || [])[0] ? { target: M.portals[0].target, u: M.portals[0].u, v: M.portals[0].v } : null, spawn: M.spawn }; }) }; },\n"
    "        dungeonEnter: (n) => v5632DungeonEnter(n),\n"
    "        dungeonLeave: () => v5632DungeonLeave('manual'),\n"
    "        setDungeonLeft: (sec) => { const D = v5632DungeonState(); D.leftSec = Math.max(0, Math.min(V5632_DUNGEON_MAX, Number(sec) || 0)); saveNow(); return D.leftSec; },\n"
    "        openDungeonSheet: () => { openSheet('dungeon'); return state.sheet; },\n"
    "        btnDungeon: () => { const b = document.getElementById('btnDungeon'); if (!b) return null; const r = b.getBoundingClientRect(); return { exists: true, label: (b.querySelector('.iclab') || {}).textContent || null, shopExists: !!document.getElementById('btnShop'), x: +r.left.toFixed(1), y: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) }; },\n"
    "        hitUi: () => { const line = document.getElementById('msStatLine');")
# API weaponAllowed: key 로도 찾기
rep('API weaponAllowed by key',
    "        weaponAllowed: (cid, itemOrName) => {\n          const c = compById(cid || 'karina'); if (!c) return null;",
    "        weaponAllowed: (cid, itemOrName) => {\n          let c = compById(cid || 'karina');\n          if (!c && save && save.owned) c = save.owned.find(x => x && x.key === cid) || null;\n          if (!c) return null;")
# API hitChance enemyLvl 수정
rep('API hitChance enemyLvl',
    "hitChance: (lv, elv, hit) => +(v5632HitChance({ lv: lv, hit: hit || 0 }, { enemyLv: elv }) * 100).toFixed(1),",
    "hitChance: (lv, elv, hit) => +(v5632HitChance({ lv: lv, hit: hit || 0 }, { enemyLvl: elv }) * 100).toFixed(1),")

open(SRC, 'w', encoding='utf-8').write(s)
print('patch B OK — bytes', len(s.encode('utf-8')))
