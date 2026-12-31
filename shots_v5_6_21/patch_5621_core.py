#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.20 → v5.6.21 CORE — 대륙 6맵 통합 (지도·마스크·존·스폰·포탈·보스·안전구역·월드맵) · 0 크레딧"""
import sys, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
orig = s
applied = []

def rep(name, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'FAIL rep {name}: expected {count}, found {n}'); sys.exit(1)
    s = s.replace(old, new)
    applied.append(name); print('ok', name)

def resub(name, pat, repl, count=1, flags=re.S, expect=True):
    global s
    ms = list(re.finditer(pat, s, flags))
    if expect and len(ms) != count:
        print(f'FAIL resub {name}: expected {count}, found {len(ms)}'); sys.exit(1)
    s = re.sub(pat, repl, s, count=count, flags=flags)
    applied.append(name); print('ok', name, f'(x{len(ms)})')

# ═══════════════════════════════════════════════════════════════
# 1) 대륙 데이터 스크립트 태그
# ═══════════════════════════════════════════════════════════════
rep('S1_script_tag',
    '<script src="assets/jiu3d_hideout_v5617.js?v=5617"></script>',
    '<script src="assets/jiu3d_hideout_v5617.js?v=5617"></script>\n<script src="assets/jiu3d_continent_v5621.js?v=5621"></script>')

# ═══════════════════════════════════════════════════════════════
# 2) CSS — #bgFallback · 새 맵 데이터 규칙
# ═══════════════════════════════════════════════════════════════
rep('C1_fallback_island',
    '#bgFallback{position:absolute;inset:0;display:none;background:url("assets/island_v5_6_10/minimap_island_complete.jpg") center / 100% 100% no-repeat;pointer-events:none;filter:saturate(.94) brightness(.94)}',
    '#bgFallback{position:absolute;inset:0;display:none;background:url("assets/maps/island_v2/minimap.jpg") center / 100% 100% no-repeat;pointer-events:none;filter:saturate(.94) brightness(.94)}')
rep('C2_fallback_highway',
    '#bg[data-map="highway"] #bgFallback{display:block;background-image:url("assets/maps/highway_v2/minimap_highway_v2.jpg");filter:saturate(.96) brightness(.95)}',
    '#bg[data-map="highway"] #bgFallback{display:block;background-image:url("assets/maps/gateway_v4/minimap.jpg");filter:saturate(.96) brightness(.95)}')
rep('C3_fallback_silver',
    '#bg[data-map="silver_citadel"] #bgFallback{display:block;background-image:url("assets/maps/silver_citadel/minimap_silver_citadel.jpg");filter:saturate(.94) brightness(.94)}',
    '#bg[data-map="silver_citadel"] #bgFallback{display:block;background-image:url("assets/maps/silver_v4/minimap.jpg");filter:saturate(.94) brightness(.94)}\n'
    '/* v5.6.21 대륙 6맵 — 새 독립 존 3종 (끝없는 대교 · 벚꽃길 · 요정의 안개숲) 타일 스트리밍 + 폴백 */\n'
    '#bg[data-map="bridge"]{background:#0a1622}\n'
    '#bg[data-map="bridge"] #bgTiles{display:block}\n'
    '#bg[data-map="bridge"] .bg-tile:not(.stream){display:none}\n'
    '#bg[data-map="bridge"] #bgFallback{display:block;background-image:url("assets/maps/bridge_v1/minimap.jpg");background-size:100% 100%;filter:saturate(.96) brightness(.95)}\n'
    '#bg[data-map="cherry_path"]{background:#0d1410}\n'
    '#bg[data-map="cherry_path"] #bgTiles{display:block}\n'
    '#bg[data-map="cherry_path"] .bg-tile:not(.stream){display:none}\n'
    '#bg[data-map="cherry_path"] #bgFallback{display:block;background-image:url("assets/maps/cherry_v3/minimap.jpg");filter:saturate(1.04) brightness(.98)}\n'
    '#bg[data-map="fairy_forest"]{background:#08140f}\n'
    '#bg[data-map="fairy_forest"] #bgTiles{display:block}\n'
    '#bg[data-map="fairy_forest"] .bg-tile:not(.stream){display:none}\n'
    '#bg[data-map="fairy_forest"] #bgFallback{display:block;background-image:url("assets/maps/fairy_v2/minimap.jpg");filter:saturate(1.0) brightness(.95)}\n'
    '.map-tab.on[data-map="bridge"]{background:linear-gradient(180deg,#1f3a4e,#0f1e2a);color:#e6f3ff;border-color:rgba(127,184,232,.74);box-shadow:inset 0 0 0 1px rgba(127,184,232,.30)}\n'
    '.map-tab.on[data-map="cherry_path"]{background:linear-gradient(180deg,#4a2030,#2a1119);color:#ffe6ef;border-color:rgba(255,150,180,.74);box-shadow:inset 0 0 0 1px rgba(255,150,180,.30)}\n'
    '.map-tab.on[data-map="fairy_forest"]{background:linear-gradient(180deg,#1c4230,#0d2318);color:#dcffe9;border-color:rgba(110,235,170,.74);box-shadow:inset 0 0 0 1px rgba(110,235,170,.30)}\n'
    '.map-switch{flex-wrap:wrap}\n'
    '.map-tab{padding:0 7px}')

# ═══════════════════════════════════════════════════════════════
# 3) MAP_DIMS · MAP_V_BOUNDS · MAP_Z · MOODS
# ═══════════════════════════════════════════════════════════════
resub('D1_map_dims',
    r'const MAP_DIMS = \{.*?\n\}',
    '''const MAP_DIMS = {
  island:        { W: 27104, H: 15246, SPAN: 66, tiles: 121, cols: 11, rows: 11 },   // v5.6.21: ① 태초의 섬 v2 121타일 (11×11 · 27,104×15,246)
  catacomb:      { W: 7392, H: 4158, SPAN: 18, tiles: 9, cols: 3, rows: 3 },   // v5.4: ② 잿빛 지하묘지 v2 OPEN 3×3 (7,392×4,158 · 9조각)
  boss_island:   { W: 1344, H: 756,  SPAN: 6,  tiles: 1, cols: 1, rows: 1 },
  boss_catacomb: { W: 1344, H: 756,  SPAN: 6,  tiles: 1, cols: 1, rows: 1 },
  duel_arena:    { W: 1344, H: 756,  SPAN: 6,  tiles: 1, cols: 1, rows: 1 },   // v5.5.2: ⚔ 결투장 1호 (작은 말섬 원형 아레나 · 결투 전용 채널)
  highway:       { W: 27104, H: 15246, SPAN: 66, tiles: 121, cols: 11, rows: 11 },   // v5.6.21: 1.5 관문길 v4 121타일 (11×11)
  silver_citadel:{ W: 27104, H: 15246, SPAN: 66, tiles: 121, cols: 11, rows: 11 },   // v5.6.21: ③ 백은의 성채 11×11 (도시 5×10 + 외곽 71)
  bridge:        { W: 27104, H: 1386,  SPAN: 66, tiles: 11,  cols: 11, rows: 1 },    // v5.6.21: 🌉 끝없는 대교 11×1
  cherry_path:   { W: 4928,  H: 13860, SPAN: 12, tiles: 20,  cols: 2,  rows: 10 },   // v5.6.21: 🌸 벚꽃길 2×10 v3 (q90)
  fairy_forest:  { W: 14784, H: 8316,  SPAN: 36, tiles: 36,  cols: 6,  rows: 6 },    // v5.6.21: 🧚 ④ 요정의 안개숲 6×6 HQ v2 (q90)
};''')

resub('D2_map_v_bounds',
    r'const MAP_V_BOUNDS = \{.*?\n\};',
    '''const MAP_V_BOUNDS = {
  island:        { v0: 0.012, v1: 0.985 },
  catacomb:      { v0: 0.035, v1: 0.965 },
  boss_island:   { v0: 0.27,  v1: 0.78 },
  boss_catacomb: { v0: 0.25,  v1: 0.70 },
  duel_arena:    { v0: 0.25,  v1: 0.83 },
  highway:       { v0: 0.012, v1: 0.985 },
  silver_citadel:{ v0: 0.012, v1: 0.985 },
  bridge:        { v0: 0.455, v1: 0.645 },   // v5.6.21: 끝없는 대교 — 덱 밴드 rows 100–136/216 (v 0.463–0.630) 만
  cherry_path:   { v0: 0.012, v1: 0.985 },
  fairy_forest:  { v0: 0.012, v1: 0.985 },
};''')

rep('D3_z_minmax',
    '''const MAP_Z_MAX = { island: 16.20, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80, highway: 8.60, silver_citadel: 8.60 };
const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60, highway: -1.50, silver_citadel: -1.50 };''',
    '''const MAP_Z_MAX = { island: 40.0, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80, highway: 40.0, silver_citadel: 40.0, bridge: 1.0, cherry_path: 36.0, fairy_forest: 22.0 };
const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60, highway: -1.50, silver_citadel: -1.50, bridge: -0.6, cherry_path: -1.50, fairy_forest: -1.0 };''')

rep('D4_moods',
    """  silver_citadel: { hemiSky: 0xb9c9dc, hemiGround: 0x2c2a26, hemiInt: 0.50, keyCol: 0xe9eef7, keyInt: 1.0, rimCol: 0x7fb8e8, rimInt: 1.06,
    warmCol: 0xffb85a, warmBase: 0.60, warm2Col: 0xffd08a, warm2Base: 0.26, motesCol: 0xd8e6f5, motesOp: 0.54, exposure: 1.0, shade: 0.78 },
};""",
    """  silver_citadel: { hemiSky: 0xb9c9dc, hemiGround: 0x2c2a26, hemiInt: 0.50, keyCol: 0xe9eef7, keyInt: 1.0, rimCol: 0x7fb8e8, rimInt: 1.06,
    warmCol: 0xffb85a, warmBase: 0.60, warm2Col: 0xffd08a, warm2Base: 0.26, motesCol: 0xd8e6f5, motesOp: 0.54, exposure: 1.0, shade: 0.78 },
  /* v5.6.21 대륙 6맵 신규 무드 */
  bridge: { hemiSky: 0xb6d4e6, hemiGround: 0x1c2a36, hemiInt: 0.52, keyCol: 0xeaf2fa, keyInt: 1.0, rimCol: 0x7fd0ff, rimInt: 1.12,
    warmCol: 0xffb456, warmBase: 0.66, warm2Col: 0xffd08a, warm2Base: 0.28, motesCol: 0xd6ecff, motesOp: 0.60, exposure: 1.0, shade: 0.76 },
  cherry_path: { hemiSky: 0xf2d4dd, hemiGround: 0x33261f, hemiInt: 0.52, keyCol: 0xffeef2, keyInt: 1.02, rimCol: 0xffa9c8, rimInt: 1.05,
    warmCol: 0xffc06a, warmBase: 0.60, warm2Col: 0xffd9e4, warm2Base: 0.26, motesCol: 0xffe2ee, motesOp: 0.62, exposure: 1.0, shade: 0.76 },
  fairy_forest: { hemiSky: 0xa8dcc8, hemiGround: 0x16261f, hemiInt: 0.48, keyCol: 0xdcf5e8, keyInt: 0.95, rimCol: 0x5fe6c8, rimInt: 1.10,
    warmCol: 0x9ff5c8, warmBase: 0.55, warm2Col: 0xd0b4ff, warm2Base: 0.30, motesCol: 0xc8ffe6, motesOp: 0.68, exposure: 0.98, shade: 0.80 },
};""")

# ═══════════════════════════════════════════════════════════════
# 4) MAP_DEFS — island·highway·silver 교체 + bridge·cherry_path·fairy_forest 추가
# ═══════════════════════════════════════════════════════════════
resub('M1_mapdef_island',
    r"  island: \{\n    key: 'island', idx: '①', name: '태초의 섬', short: '태초 섬',.*?    zones: ISLAND_ZONES,\n    boss: null,\n  \},",
    """  island: {
    key: 'island', idx: '①', name: '태초의 섬', short: '태초 섬',
    tiles: (() => { const t = []; for (let r = 0; r < 11; r++) for (let c = 0; c < 11; c++) t.push('assets/maps/island_v2/tile_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/maps/island_v2/minimap.jpg',
    models: [],
    mmFilter: 'saturate(1.04) brightness(0.97) contrast(1.05)',
    mmTint: null,
    pool: { slime: 40, goblin: 30, kobalt: 30 },
    zones: ISLAND_ZONES,
    boss: null,
  },""")

resub('M2_mapdef_highway_bridge',
    r"  /\* v5\.6\.8: 🛤 관문길 독립 존.*?\n  highway: \{.*?    zones: HIGHWAY_ZONES,\n    boss: null,\n  \},\n  /\* v5\.6\.10: ③ 백은의 성채.*?\n  silver_citadel: \{.*?    zones: CITADEL_ZONES,\n    boss: null,\n  \},",
    """  /* v5.6.21: 🌉 끝없는 대교 11×1 독립 존 — 11조각 (27,104×1,386) · Lv.10~13 · C6 등대지기 중간보스 · ①↔1.5 */
  bridge: {
    key: 'bridge', idx: '1.4', name: '끝없는 대교', short: '끝없는 대교',
    tiles: (() => { const t = []; for (let c = 0; c < 11; c++) t.push('assets/maps/bridge_v1/tile_r0_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/maps/bridge_v1/minimap.jpg',
    models: ['cursed_knight'],
    mmFilter: 'saturate(1.0) brightness(0.98) contrast(1.04)',
    mmTint: null,
    pool: { orc: 300, mine_kobalt: 260, poison_goblin: 200, hobgoblin: 140, flame_kobalt: 100 },
    zones: BRIDGE_ZONES,
    boss: null,
  },
  /* v5.6.21: 1.5 관문길 v4 121타일 (11×11 · 27,104×15,246) — 9구역 Lv.10~23 · 서단 대교 X-ray 난간 · 동단 ③ 백은의 성채 */
  highway: {
    key: 'highway', idx: '1.5', name: '관문길', short: '관문길',
    tiles: (() => { const t = []; for (let r = 0; r < 11; r++) for (let c = 0; c < 11; c++) t.push('assets/maps/gateway_v4/tile_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/maps/gateway_v4/minimap.jpg',
    models: ['skeleton', 'skeleton_soldier', 'ghoul', 'plague_zombie', 'lycan', 'bugbear', 'cursed_knight'],
    mmFilter: 'saturate(1.02) brightness(0.98) contrast(1.04)',
    mmTint: null,
    pool: { orc: 240, hobgoblin: 260, flame_kobalt: 180, skeleton: 180, skeleton_soldier: 100 },
    zones: HIGHWAY_ZONES,
    boss: null,
  },
  /* v5.6.21: ③ 백은의 성채 11×11 (도시 5×10 50 + 외곽 71 = 121조각 · 27,104×15,246) — 12구역 Lv.10~40 · 백은 마을 안전구역 */
  silver_citadel: {
    key: 'silver_citadel', idx: '③', name: '백은의 성채', short: '백은 성채',
    tiles: (() => { const t = []; for (let r = 0; r < 11; r++) for (let c = 0; c < 11; c++) t.push('assets/maps/silver_v4/tile_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/maps/silver_v4/minimap.jpg',
    models: ['lycan', 'bugbear', 'ogre', 'dark_elf', 'skeleton_soldier', 'cursed_knight', 'morgana', 'king_bugbear'],
    mmFilter: 'saturate(0.94) brightness(0.96) contrast(1.06)',
    mmTint: null,
    pool: { lycan: 200, bugbear: 200, ogre: 140, dark_elf_warrior: 160, dark_elf_archer: 140, dark_elf_mage: 120, dark_elf_guardian: 24 },
    zones: CITADEL_ZONES,
    boss: null,
  },
  /* v5.6.21: 🌸 벚꽃길 2×10 v3 (q90 · 20조각 · 4,928×13,860) — 3구역 Lv.22~36 · ③↔④ 연결 길 */
  cherry_path: {
    key: 'cherry_path', idx: '3.5', name: '벚꽃길', short: '벚꽃길',
    tiles: (() => { const t = []; for (let r = 0; r < 10; r++) for (let c = 0; c < 2; c++) t.push('assets/maps/cherry_v3/tile_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/maps/cherry_v3/minimap.jpg',
    models: ['lycan', 'bugbear', 'skeleton_soldier', 'dark_elf', 'ghoul', 'plague_zombie', 'ogre', 'cursed_knight'],
    mmFilter: 'saturate(1.05) brightness(1.0) contrast(1.03)',
    mmTint: null,
    pool: { lycan: 220, dark_elf_warrior: 180, bugbear: 160, ogre: 120 },
    zones: CHERRY_PATH_ZONES,
    boss: null,
  },
  /* v5.6.21: 🧚 ④ 요정의 안개숲 6×6 HQ v2 (q90 · 36조각 · 14,784×8,316) — 6구역 Lv.35~46 · 안개숲 마을 안전구역 · 숲의 수호자 */
  fairy_forest: {
    key: 'fairy_forest', idx: '④', name: '요정의 안개숲', short: '안개숲',
    tiles: (() => { const t = []; for (let r = 0; r < 6; r++) for (let c = 0; c < 6; c++) t.push('assets/maps/fairy_v2/tile_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/maps/fairy_v2/minimap.jpg',
    models: ['dark_elf', 'bugbear', 'treasure_warden'],
    mmFilter: 'saturate(1.0) brightness(0.96) contrast(1.05)',
    mmTint: null,
    pool: { mist_fae: 300, crystal_sprite: 240, briar_golem: 180 },
    zones: FAIRY_FOREST_ZONES,
    boss: null,
  },""")

# ═══════════════════════════════════════════════════════════════
# 5) MASK_SRC · TILE_MAPS · TILE_LAYOUT
# ═══════════════════════════════════════════════════════════════
resub('K1_mask_src',
    r'const MASK_SRC = \{.*?\n\};',
    '''const MASK_SRC = {
  island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5621', w: 4224, h: 2376 },   // v5.6.21: ① 태초의 섬 v2 121타일 (4224×2376)
  catacomb:   { dir: 'assets/catacomb_v2_3x3/', meta: 'mask_catacomb_v2_meta.json', ver: '552c', w: 2464, h: 1386 },
  duel_arena: { dir: 'assets/duel_arena_01/',   meta: 'duel_arena_01_meta.json',  ver: '552d', w: 1344, h: 756 },
  highway:    { dir: 'assets/maps/gateway_v4/', meta: 'mask_meta.json', ver: '5621', w: 4224, h: 2376 },   // v5.6.21: 1.5 관문길 v4 (서단 대교 앞 난간 X-ray 교정)
  silver_citadel: { dir: 'assets/maps/silver_v4/', meta: 'mask_meta.json', ver: '5621', w: 4224, h: 2376 },   // v5.6.21: ③ 백은의 성채 11×11
  bridge:     { dir: 'assets/maps/bridge_v1/',  meta: 'mask_meta.json', ver: '5621', w: 4224, h: 216 },   // v5.6.21: 🌉 끝없는 대교
  cherry_path:{ dir: 'assets/maps/cherry_v3/',  meta: 'mask_meta.json', ver: '5621', w: 1792, h: 5040 },  // v5.6.21: 🌸 벚꽃길
  fairy_forest:{ dir: 'assets/maps/fairy_v2/',  meta: 'mask_meta.json', ver: '5621', w: 5376, h: 3024 },  // v5.6.21: 🧚 요정의 안개숲
};''')

resub('K2_tile_maps_layout',
    r'const TILE_MAPS = \{.*?\n\};\n/\* v5\.6\.10: 비정형 타일 경계.*?\nconst TILE_LAYOUT = \{.*?\n\};',
    '''const TILE_MAPS = {
  island:   { base: 'assets/maps/island_v2/',  cols: 11, rows: 11, fallback: 'assets/maps/island_v2/minimap.jpg' },
  catacomb: { base: 'assets/catacomb_v2_3x3/', cols: 3, rows: 3, fallback: 'assets/catacomb_v2_3x3/minimap_catacomb_v2.jpg' },
  highway:  { base: 'assets/maps/gateway_v4/', cols: 11, rows: 11, fallback: 'assets/maps/gateway_v4/minimap.jpg' },
  silver_citadel: { base: 'assets/maps/silver_v4/', cols: 11, rows: 11, fallback: 'assets/maps/silver_v4/minimap.jpg' },
  bridge:   { base: 'assets/maps/bridge_v1/',  cols: 11, rows: 1,  fallback: 'assets/maps/bridge_v1/minimap.jpg' },
  cherry_path: { base: 'assets/maps/cherry_v3/', cols: 2, rows: 10, fallback: 'assets/maps/cherry_v3/minimap.jpg' },
  fairy_forest: { base: 'assets/maps/fairy_v2/', cols: 6, rows: 6, fallback: 'assets/maps/fairy_v2/minimap.jpg' },
};
/* v5.6.21: 대륙 6맵은 전부 균일 격자(tile_r{r}_c{c}.webp) — 비정형 TILE_LAYOUT 폐지 */
const TILE_LAYOUT = {};''')

# ═══════════════════════════════════════════════════════════════
# 6) 존 목록 — 정본 CONT 에서 생성 (구 하드코딩 3배열 교체)
# ═══════════════════════════════════════════════════════════════
resub('Z1_island_zones',
    r'const ISLAND_ZONES = \[.*?ISLAND_ZONES\.forEach\(z => \{ ISLAND_ZONE_BY_ID\[z\.id\] = z; \}\);',
    '''/* ═════════════ v5.6.21 대륙 6맵 존 목록 — JIU_CONTINENT 정본(46 사냥존 · 167 캠프 · 280 슬롯)에서 생성 ═════════════ */
const CONT = window.JIU_CONTINENT;
const CONT_KEYS = CONT.keys;
function isContMap(m) { return CONT_KEYS.indexOf(m) >= 0; }
function contZonesOf(m) { return ((CONT.maps[m] || {}).zones) || []; }
function contZoneAtUV(mapKey, u, v) {
  const Z = CONT_ZONES[mapKey]; if (!Z || !Z.length) return null;
  const M = CONT.maps[mapKey]; const asp = M ? (M.W / M.H) : 1.777;
  let best = Z[0], bd = 1e18;
  for (const z of Z) for (const a of z.anchors) {
    const du = ((u == null ? 0.5 : u) - a[0]) * asp, dv = ((v == null ? 0.5 : v) - a[1]), d = du * du + dv * dv;
    if (d < bd) { bd = d; best = z; }
  }
  return best;
}
function contFogRadius(m) { return (CONT.fog && CONT.fog[m]) || (CONT.fog && CONT.fog.default) || 1650; }
const ISLAND_ZONES = contZonesOf('island');
const ISLAND_ZONE_BY_ID = {};
ISLAND_ZONES.forEach(z => { ISLAND_ZONE_BY_ID[z.id] = z; });''')

resub('Z2_highway_zones',
    r'const HIGHWAY_ZONES = \[.*?HIGHWAY_ZONES\.forEach\(z => \{ HIGHWAY_ZONE_BY_ID\[z\.id\] = z; \}\);',
    '''const BRIDGE_ZONES = contZonesOf('bridge');
const BRIDGE_ZONE_BY_ID = {};
BRIDGE_ZONES.forEach(z => { BRIDGE_ZONE_BY_ID[z.id] = z; });
const HIGHWAY_ZONES = contZonesOf('highway');
const HIGHWAY_ZONE_BY_ID = {};
HIGHWAY_ZONES.forEach(z => { HIGHWAY_ZONE_BY_ID[z.id] = z; });
const CHERRY_PATH_ZONES = contZonesOf('cherry_path');
const CHERRY_PATH_ZONE_BY_ID = {};
CHERRY_PATH_ZONES.forEach(z => { CHERRY_PATH_ZONE_BY_ID[z.id] = z; });
const FAIRY_FOREST_ZONES = contZonesOf('fairy_forest');
const FAIRY_FOREST_ZONE_BY_ID = {};
FAIRY_FOREST_ZONES.forEach(z => { FAIRY_FOREST_ZONE_BY_ID[z.id] = z; });''')

resub('Z3_citadel_zones',
    r'const CITADEL_ZONES = \[.*?CITADEL_ZONES\.forEach\(z => \{ CITADEL_ZONE_BY_ID\[z\.id\] = z; \}\);',
    '''const CITADEL_ZONES = contZonesOf('silver_citadel');
const CITADEL_ZONE_BY_ID = {};
CITADEL_ZONES.forEach(z => { CITADEL_ZONE_BY_ID[z.id] = z; });
const CONT_ZONES = { island: ISLAND_ZONES, bridge: BRIDGE_ZONES, highway: HIGHWAY_ZONES, silver_citadel: CITADEL_ZONES, cherry_path: CHERRY_PATH_ZONES, fairy_forest: FAIRY_FOREST_ZONES };
const CONT_ZONE_BY_ID = {}; const CONT_ZONE_MAP = {};
for (const _ck of CONT_KEYS) for (const _z of CONT_ZONES[_ck]) { CONT_ZONE_BY_ID[_z.id] = _z; CONT_ZONE_MAP[_z.id] = _ck; }''')

# TOWN_SAFE_ZONES — 정본 폴리곤
resub('Z4_town_safe_zones',
    r'const TOWN_SAFE_ZONES = \{.*?\n\};',
    '''const TOWN_SAFE_ZONES = {};
for (const _sk of CONT_KEYS) TOWN_SAFE_ZONES[_sk] = ((CONT.maps[_sk] || {}).safeZones || []).map(z => ({ id: z.id, map: _sk, name: z.name, poly: z.poly, respawn: z.respawn || null }));''')

# zoneAtUV 3종 + fieldZoneAtUV
resub('Z5_island_zone_at_uv',
    r'function islandZoneAtUV\(u, v\) \{\n  let best = ISLAND_ZONES\[0\], bd = 1e18;\n  for \(const z of ISLAND_ZONES\).*?\n  return best;\n\}',
    '''function islandZoneAtUV(u, v) { return contZoneAtUV('island', u, v); }''')
resub('Z6_highway_zone_at_uv',
    r'function highwayZoneAtUV\(u, v\) \{\n  let best = HIGHWAY_ZONES\[0\], bd = 1e18;\n  for \(const z of HIGHWAY_ZONES\).*?\n  return best;\n\}',
    '''function highwayZoneAtUV(u, v) { return contZoneAtUV('highway', u, v); }''')
resub('Z7_citadel_zone_at_uv',
    r'function citadelZoneAtUV\(u, v\) \{\n  let best = CITADEL_ZONES\[0\], bd = 1e18;\n  for \(const z of CITADEL_ZONES\).*?\n  return best;\n\}',
    '''function citadelZoneAtUV(u, v) { return contZoneAtUV('silver_citadel', u, v); }''')
rep('Z8_field_zone_at_uv',
    "function fieldZoneAtUV(u, v) { return state.map === 'highway' ? highwayZoneAtUV(u, v) : (state.map === 'silver_citadel' ? citadelZoneAtUV(u, v) : islandZoneAtUV(u, v)); }",
    "function fieldZoneAtUV(u, v) { return isContMap(state.map) ? contZoneAtUV(state.map, u, v) : islandZoneAtUV(u, v); }")

# PORTAL 보스룸 입구 — canon to_boss_gate
rep('Z9_portal_const',
    "const PORTAL = { u: 0.400, v: 0.140, r: 0.62, cd: 2.6, label: '🌀 보스룸 입구 · 태초의 거석 제단' };   // v5.6.10: 완전체 12시 북부 성문 아치 아래 (north_gate)",
    "const PORTAL = { u: 0.18182, v: 0.29188, r: 0.62, cd: 2.6, label: '🌀 보스룸 입구 · 태초의 거석 제단' };   // v5.6.21: ① 11×11 canon to_boss_gate (world 4928,4450)")
rep('Z10_island_spawn_uv',
    "const ISLAND_SPAWN_PIER_UV = [0.5856, 0.8175];   // v5.6.10: 완전체 ① 남쪽 나룻배 부두 판자 중앙 — 여유 반경 0.66wu 실측 보행 좌표",
    "const ISLAND_SPAWN_PIER_UV = [0.5, 0.87236];   // v5.6.21: ① 태초의 섬 v2 시작 스폰 — canon spawn_town (우물 광장 남측 · world 13552,13300)")
rep('Z11_citadel_arrival_uv',
    "const CITADEL_ARRIVAL_UV = [0.3125, 0.9101];   // 5-3 도착 입구 스폰 (부러진 옛 성문)",
    "const CITADEL_ARRIVAL_UV = [0.32438, 0.45455];   // v5.6.21: ③ 11×11 도착 입구 — canon gateway→silver arrival (world 8792,6930)")

# zoneAtWorld / currentZoneDef / syncZoneState / zoneDisplayName
resub('Z12_zone_at_world',
    r"function zoneAtWorld\(x, z\) \{\n  if \(state\.map === 'island'\).*?\n  return null;\n\}",
    '''function zoneAtWorld(x, z) {
  if (isContMap(state.map)) { const v = bgVFromZ(z == null ? 0 : z); return contZoneAtUV(state.map, worldToBgU(x), v == null ? 0.5 : v); }
  if (state.map === 'catacomb') return catacombZoneAt(x, z == null ? (karinaUnit ? karinaUnit.z : 0) : z);
  return null;
}''')
resub('Z13_current_zone_def',
    r"function currentZoneDef\(\) \{\n  if \(state\.map === 'silver_citadel'\) \{.*?\n  return islandZoneAtUV\(worldToBgU\(x\), v == null \? 0\.5 : v\);\n\}",
    '''function currentZoneDef() {
  if (isContMap(state.map)) {
    const x = karinaUnit ? karinaUnit.x : (state.island.xCamMin + (state.island.xCamMax - state.island.xCamMin) * 0.5);
    const z = karinaUnit ? karinaUnit.z : 0;
    const v = bgVFromZ(z);
    return contZoneAtUV(state.map, worldToBgU(x), v == null ? 0.5 : v);
  }
  if (state.map === 'catacomb') {
    const x = karinaUnit ? karinaUnit.x : (state.island.xCamMin + (state.island.xCamMax - state.island.xCamMin) * 0.25);
    const z = karinaUnit ? karinaUnit.z : 0;
    return catacombZoneAt(x, z);
  }
  return null;
}''')
rep('Z14_zone_display_name_head',
    "function zoneDisplayName(short) {\n  if (state.map === 'boss_island') return short ? BOSS_ROOM.idx : (BOSS_ROOM.idx + ' ' + BOSS_ROOM.name);",
    "function zoneDisplayName(short) {\n  if (isContMap(state.map)) {\n    const z = state.zoneDef || currentZoneDef();\n    const D = MAP_DEFS[state.map] || MAP_DEFS.island;\n    if (z) return short ? z.short : (D.idx + ' ' + D.name + ' · ' + z.name + (z.lvMin != null ? (' (Lv.' + z.lvMin + '~' + z.lvMax + ')') : ''));\n    return short ? D.short : (D.idx + ' ' + D.name);\n  }\n  if (state.map === 'boss_island') return short ? BOSS_ROOM.idx : (BOSS_ROOM.idx + ' ' + BOSS_ROOM.name);")
rep('Z15_zone_ui_title',
    "  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.20 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.20 · ' + label);",
    "  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.21 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.21 · ' + label);")
resub('Z16_sync_zone_state',
    r"function syncZoneState\(\) \{\n  if \(!karinaUnit\) return;\n  let z = null;\n.*?\n  if \(!z\) return;",
    '''function syncZoneState() {
  if (!karinaUnit) return;
  let z = null;
  if (isContMap(state.map)) { const v = bgVFromZ(karinaUnit.z); z = contZoneAtUV(state.map, worldToBgU(karinaUnit.x), v == null ? 0.5 : v); }
  else if (state.map === 'catacomb') z = catacombZoneAt(karinaUnit.x, karinaUnit.z);
  else if (state.zoneDef) { state.zoneDef = null; updateZoneUi(true); return; }
  if (!z) return;''')
rep('Z17_portal_zone_ok',
    "  if (state.map === 'island') return !!(state.zoneDef && state.zoneDef.id === 'north_gate');   // v5.3: 북부 성문 거점 = ①-보스룸 입구",
    "  if (state.map === 'island') return true;   // v5.6.21: ① 11×11 — 보스룸 입구(to_boss_gate · canon uv 0.18182,0.29188) 는 맵 어디서든 이 좌표로 접근")

# ═══════════════════════════════════════════════════════════════
# 7) NAV — 맵별 NAV_DS · CLEAR · MAX_CELLS
# ═══════════════════════════════════════════════════════════════
rep('N1_nav_const',
    """const NAV_DS = 8;                 // 마스크 8셀 = nav 셀 1개 (① 32px full · ② 24px full)
/* v5.4: 클리어런스는 맵별 마스크 px/world 가 달라서 분리 — ① 14 mask px(0.136wu) · ② 20 mask px(0.146wu) */
const NAV_CLEAR_BY_MAP = { island: 7, catacomb: 10, duel_arena: 6, highway: 7, silver_citadel: 7 };
let NAV_CLEAR = 7;
const NAV_MAX_CELLS = 65536;      // 308×174 = 53,592 (4×4 1/4 마스크)""",
    """let NAV_DS = 8;                 // v5.6.21: 맵별 가변 (mask px / nav cell) — 대륙 4224 마스크 12 · 대교 6 · 벚꽃 8 · 안개숲 12
const NAV_DS_BY_MAP = { island: 12, bridge: 6, highway: 12, silver_citadel: 12, cherry_path: 8, fairy_forest: 12, catacomb: 8, duel_arena: 8 };
/* v5.4: 클리어런스는 맵별 마스크 px/world 가 달라서 분리 — v5.6.21 대륙: 4224 마스크 half-res 32px/wu → 4 · 벚꽃/안개숲 74.7px/wu → 10 */
const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 10, fairy_forest: 10 };
let NAV_CLEAR = 7;
const NAV_MAX_CELLS = 160000;      // v5.6.21: 안개숲 448×252=112,896 · 벚꽃 224×630=141,120 수용""")
rep('N2_nav_ds_assign',
    "  NAV_CLEAR = NAV_CLEAR_BY_MAP[maskMapKey] || 7;\n  /* v5.3: 2464×1386 마스크 → DS2 반해상도(1232×693 ≈ 0.85M) 거리장으로 BFS (모바일 부담 최소화) */",
    "  NAV_DS = NAV_DS_BY_MAP[maskMapKey] || 8;\n  NAV_CLEAR = NAV_CLEAR_BY_MAP[maskMapKey] || 7;\n  /* v5.3: 2464×1386 마스크 → DS2 반해상도(1232×693 ≈ 0.85M) 거리장으로 BFS (모바일 부담 최소화) */")

# loadIslandMask 스냅 조건
rep('N3_mask_snap_cond',
    "    if (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel' || state.map === 'duel_arena') snapLeaderToWalkable();",
    "    if (isContMap(state.map) || state.map === 'catacomb' || state.map === 'duel_arena') snapLeaderToWalkable();")

# ═══════════════════════════════════════════════════════════════
# 8) 스포너 — CONT 캠프 정본 · 전역 플랜 · 풀
# ═══════════════════════════════════════════════════════════════
rep('SP1_weighted_pool',
    """function weightedEnemyKind(noElite, zoneOverride) {
  const def = MAP_DEFS[state.map] || MAP_DEFS.island;
  let pool = def.pool || {};
  if (state.map === 'island') {""",
    """function weightedEnemyKind(noElite, zoneOverride) {
  const def = MAP_DEFS[state.map] || MAP_DEFS.island;
  let pool = def.pool || {};
  if (isContMap(state.map)) {
    const z = (zoneOverride && CONT_ZONE_BY_ID[zoneOverride]) || zoneAtWorld(karinaUnit ? karinaUnit.x : 0, karinaUnit ? karinaUnit.z : 0) || contZonesOf(state.map)[0];
    pool = (z && z.pool) || pool;
  } else if (state.map === 'island') {""")

rep('SP2_spawn_plan_cont',
    """function buildZoneSpawnPlan(zone) {
  /* v5.6.9: 관문길은 nav(보행 셀) 준비 후에만 캠프를 뽑는다 — 준비 전 폴백 격자로 뽑으면 좁은 «석조 아치교» 캠프가 0이 되는 문제 방지 (다음 프레임 재시도) */""",
    """function buildZoneSpawnPlan(zone) {
  /* v5.6.21: 대륙 6맵은 continent_spawns_v1.json 정본 캠프(167캠프·280슬롯)를 그대로 사용 — 캠프 중심 world px→uv→월드좌표 */
  if (isContMap(state.map)) {
    const zd = CONT_ZONE_BY_ID[zone.id]; if (!zd) return { camps: [], slots: [], total: 0 };
    const rnd = _srand((hashStr(zone.id + '|v5621camp') >>> 0) || 12345);
    const isl = state.island; const camps = [], slots = []; let total = 0;
    (zd.camps || []).forEach((c, ci) => {
      const wx = worldXFromBgU(c.u); let wz = zFromBgV(c.v); if (wz == null) wz = 0;
      const cp = clampPosAt(wx, wz);
      camps.push({ x: +cp.x.toFixed(3), z: +cp.z.toFixed(3), size: c.size }); total += c.size;
      for (let k = 0; k < c.size; k++) {
        const a = rnd() * Math.PI * 2, r = k === 0 ? 0 : 0.16 + rnd() * 0.14;
        let px = clamp(cp.x + Math.cos(a) * r, isl.xMin + 0.1, isl.xMax - 0.1);
        let pz = clamp(cp.z + Math.sin(a) * r * 0.6, WORLD_Z_MIN + 0.05, WORLD_Z_MAX - 0.05);
        if (ISLAND_MASK_ROWS && islandMaskBlocked(px, pz, 0.16)) { const nw = NAV_READY ? navNearestOpenWorld(px, pz) : nearestWalkableWorld(px, pz); px = nw.x; pz = nw.z; }
        slots.push({ camp: ci, x: +px.toFixed(3), z: +pz.toFixed(3) });
      }
    });
    return { camps: camps, slots: slots, total: total };
  }
  /* v5.6.9: 관문길은 nav(보행 셀) 준비 후에만 캠프를 뽑는다 — 준비 전 폴백 격자로 뽑으면 좁은 «석조 아치교» 캠프가 0이 되는 문제 방지 (다음 프레임 재시도) */""")

rep('SP3_cont_plan_fn',
    """function initZoneSpawn(zone) {
  const hwAll = state.map === 'highway' || state.map === 'silver_citadel';
  const plan = state.map === 'highway' ? buildHighwayFieldPlan() : (state.map === 'silver_citadel' ? buildCitadelFieldPlan() : buildZoneSpawnPlan(zone));""",
    """/* v5.6.21: 대륙 6맵 전역 통합 스폰 플랜 — 맵의 모든 사냥존 캠프를 한 번에 (슬롯마다 자기 존 pool 로 몬스터 종 결정) */
function buildContinentFieldPlan(mapKey) {
  const camps = [], slots = []; let total = 0; const zoneCount = {};
  for (const z of contZonesOf(mapKey)) {
    const p = buildZoneSpawnPlan(z);
    const off = camps.length;
    p.camps.forEach(c2 => camps.push({ x: c2.x, z: c2.z, size: c2.size, zone: z.id }));
    p.slots.forEach(s2 => slots.push({ camp: s2.camp + off, x: s2.x, z: s2.z, zone: z.id }));
    zoneCount[z.id] = { camps: p.camps.length, slots: p.slots.length };
    total += p.total;
  }
  return { camps: camps, slots: slots, total: total, zoneCount: zoneCount };
}
/* v5.6.21: 대륙 필드 보스 — canon bosses[] (등대지기 · 버그베어 우두머리 · 모르가나 · 킹 버그베어 · 숲의 수호자 · 고블린 대족장) */
const contBossState = { map: null, slots: [] };
function resetContBosses() { for (const b of contBossState.slots) if (b.e && !b.e._removed) { try { removeEnemy(b.e); } catch (e) {} } contBossState.slots = []; contBossState.map = null; }
function initContBosses() {
  contBossState.map = state.map; contBossState.slots = [];
  const D = CONT.maps[state.map]; if (!D) return;
  for (const b of (D.bosses || [])) {
    if (!ENEMY_DEFS[b.kind]) continue;
    contBossState.slots.push({ def: b, e: null, respawnT: 1.0 });
  }
}
function updateContBosses(dt) {
  if (!isContMap(state.map)) return;
  if (contBossState.map !== state.map) initContBosses();
  for (const sl of contBossState.slots) {
    if (sl.e && (sl.e.dying || sl.e._removed || enemies.indexOf(sl.e) < 0)) { sl.e = null; sl.respawnT = 300; }
    if (sl.e) continue;
    if (sl.respawnT > 0) { sl.respawnT -= dt; if (sl.respawnT > 0) continue; }
    const x = worldXFromBgU(sl.def.u); let z = zFromBgV(sl.def.v); if (z == null) z = 0;
    const e = spawnEnemy(sl.def.kind, { x: x, z: z });
    if (e) { e.contBoss = true; e.contBossDef = sl.def; sl.e = e; }
    else sl.respawnT = 2.0;
  }
}
function initZoneSpawn(zone) {
  const hwAll = state.map === 'highway' || state.map === 'silver_citadel' || isContMap(state.map);
  const plan = isContMap(state.map) ? buildContinentFieldPlan(state.map) : (state.map === 'highway' ? buildHighwayFieldPlan() : (state.map === 'silver_citadel' ? buildCitadelFieldPlan() : buildZoneSpawnPlan(zone)));""")

rep('SP4_initzone_planid',
    "  spawner.map = state.map; spawner.zoneId = hwAll ? (state.map === 'silver_citadel' ? 'citadel_all' : 'highway_all') : zone.id; spawner.camps = plan.camps;",
    "  spawner.map = state.map; spawner.zoneId = isContMap(state.map) ? (state.map + '_all') : (hwAll ? (state.map === 'silver_citadel' ? 'citadel_all' : 'highway_all') : zone.id); spawner.camps = plan.camps;")

rep('SP5_initzone_ambient',
    "  const hwAll = state.map === 'highway' || state.map === 'silver_citadel' || isContMap(state.map);\n  const plan = isContMap(state.map) ? buildContinentFieldPlan(state.map) : (state.map === 'highway' ? buildHighwayFieldPlan() : (state.map === 'silver_citadel' ? buildCitadelFieldPlan() : buildZoneSpawnPlan(zone)));\n  if (!plan.slots.length) return false;",
    "  const hwAll = state.map === 'highway' || state.map === 'silver_citadel' || isContMap(state.map);\n  const plan = isContMap(state.map) ? buildContinentFieldPlan(state.map) : (state.map === 'highway' ? buildHighwayFieldPlan() : (state.map === 'silver_citadel' ? buildCitadelFieldPlan() : buildZoneSpawnPlan(zone)));\n  if (!plan.slots.length) return false;")
# (위 치환은 no-op 확인용 — 원문 유지)

rep('SP6_respawn_delay',
    "  if (state.map === 'highway') return rand(SPAWN_RULES_HW.normalMin, SPAWN_RULES_HW.normalMax);   // v5.6.9: 관문길 리젠 단축",
    "  if (isContMap(state.map)) return rand(SPAWN_RULES_HW.normalMin, SPAWN_RULES_HW.normalMax);   // v5.6.21: 대륙 6맵 리젠 1.4~2.8초 (관문길 규칙)\n  if (state.map === 'highway') return rand(SPAWN_RULES_HW.normalMin, SPAWN_RULES_HW.normalMax);   // v5.6.9: 관문길 리젠 단축")

rep('SP7_update_plan_key',
    "  const planKey = state.map === 'highway' ? 'highway_all' : (state.map === 'silver_citadel' ? 'citadel_all' : zone.id);   // v5.6.9: 관문길은 5구역 전역 플랜 유지(구역 경계마다 리셋 0) · v5.6.10: ③ 백은의 성채도 전역 플랜",
    "  const planKey = isContMap(state.map) ? (state.map + '_all') : (state.map === 'highway' ? 'highway_all' : (state.map === 'silver_citadel' ? 'citadel_all' : zone.id));   // v5.6.21: 대륙 6맵 전역 플랜")
rep('SP8_hwmap',
    "  const hwMap = state.map === 'highway' || state.map === 'silver_citadel';\n  const rrMin = hwMap ? SPAWN_RULES_HW.normalMin : SPAWN_RULES.normalMin, rrMax = hwMap ? SPAWN_RULES_HW.normalMax : SPAWN_RULES.normalMax;",
    "  const hwMap = state.map === 'highway' || state.map === 'silver_citadel' || isContMap(state.map);\n  const rrMin = hwMap ? SPAWN_RULES_HW.normalMin : SPAWN_RULES.normalMin, rrMax = hwMap ? SPAWN_RULES_HW.normalMax : SPAWN_RULES.normalMax;")
rep('SP9_contboss_hook',
    "  if (state.noSpawn) { if (state.noSpawnClear) { for (const e of enemies.slice()) removeEnemy(e); state.noSpawnClear = false; } return; }   // v4.4a 검증용 디버그 훅 (기본값 비활성 — 실게임 영향 0)",
    "  try { updateContBosses(dt); } catch (e) { if (window.__errors && window.__errors.length < 40) window.__errors.push('contBoss:' + (e && e.message)); }\n  if (state.noSpawn) { if (state.noSpawnClear) { for (const e of enemies.slice()) removeEnemy(e); state.noSpawnClear = false; } return; }   // v4.4a 검증용 디버그 훅 (기본값 비활성 — 실게임 영향 0)")
rep('SP10_campPointOk_cont',
    "  if (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') {\n    if (safeZoneAtWorld(x, z)) return false;   // v5.6.12: 마을 안전구역 안 캠프·스폰 0",
    "  if (isContMap(state.map)) {\n    if (safeZoneAtWorld(x, z)) return false;   // v5.6.12: 마을 안전구역 안 캠프·스폰 0")
rep('SP11_buildplan_cont_cond',
    "  if (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') {\n    /* v5.3 오픈 필드 — 맵 전체 nav 셀을 거점(Voronoi) 별로 분류해 캠프 후보 추출",
    "  if (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') {\n    /* v5.3 오픈 필드 — 맵 전체 nav 셀을 거점(Voronoi) 별로 분류해 캠프 후보 추출 (v5.6.21 대륙은 위 CONT 캠프 정본 분기에서 이미 반환)")

# ═══════════════════════════════════════════════════════════════
# 9) 포탈 트리거 — 대륙 10포탈 + ① ② 성문/보스룸
# ═══════════════════════════════════════════════════════════════
rep('PT1_portal_trigger_cont',
    "function updateHighwayPortalTriggers(dt) {\n  if (!karinaUnit || !state.playing || !karinaUnit.alive || state.fadeActive) return null;",
    """/* ═════════════ v5.6.21 대륙 6맵 포탈 — canon continent_portals_v1.json 10경계 양방향 + ① ② 지하묘지 성문 ═════════════
   · 거리 판정 = canon world px (UV 차이 × 맵 world_px) · r 420~480 world px (경계 uv 0/1 도 보행 경계 0.012 안에서 닿음)
   · 전환 후 1.8초 쿨다운 + 포탈 밖으로 나가야 재무장(contPortalArmed) → 도착 스폰 즉시 재전환 0 */
function contPortalDistPx(x, z, p) {
  const D = CONT.maps[state.map]; if (!D) return 1e9;
  const u = worldToBgU(x), v = bgVFromZ(z); if (v == null) return 1e9;
  return Math.hypot((u - p.u) * D.W, (v - p.v) * D.H);
}
function contPortalWorldPos(p) { let z = zFromBgV(p.v); if (z == null) z = 0; return { x: worldXFromBgU(p.u), z: z }; }
function updateContinentPortalTriggers(dt) {
  if (!karinaUnit || !state.playing || !karinaUnit.alive || state.fadeActive) return null;
  const D = CONT.maps[state.map]; if (!D) return null;
  state.contPortalCd = Math.max(0, (state.contPortalCd || 0) - dt);
  let near = null;
  for (const p of (D.portals || [])) {
    if (p.kind === 'bossroom') continue;   // ① 보스룸 입구는 기존 portalPos 시스템(발광 포탈 + 10초 확인)이 담당
    const d = contPortalDistPx(karinaUnit.x, karinaUnit.z, p);
    if (d <= p.r) { if (!near || d < near.d) near = { p: p, d: d }; }
  }
  if (!state.contPortalArmed) { if (!near) state.contPortalArmed = true; return null; }
  if (state.contPortalCd > 0 || !near) return null;
  const p = near.p;
  state.contPortalCd = 1.8; state.contPortalArmed = false;
  state.lastContPortal = { map: state.map, id: p.id, target: p.target || null, kind: p.kind || 'boundary', at: Date.now() };
  if (p.kind === 'catacomb') {
    ccMarkManualMap('portal');
    toast('② 잿빛 지하묘지 입구 — 석조 성문으로 들어갑니다', 'gold');
    fadeZoneSwitch(() => switchMap('catacomb', { force: true }), { to: 'catacomb', reason: 'gate' });
    return true;
  }
  const tgt = p.target, arr = p.arrive || null;
  if (!tgt || !MAP_DEFS[tgt]) return null;
  ccMarkManualMap('portal');
  fadeZoneSwitch(() => switchMap(tgt, { force: true, contArrive: arr }), { to: tgt, reason: 'gate' }).then(r => {
    try { if (r && r.ok) toast('도착 — ' + ((MAP_DEFS[tgt] || {}).name || tgt), 'teal'); } catch (e) {}
  });
  return true;
}
function updateHighwayPortalTriggers(dt) {
  if (!karinaUnit || !state.playing || !karinaUnit.alive || state.fadeActive) return null;
  if (isContMap(state.map)) return updateContinentPortalTriggers(dt);   // v5.6.21: 대륙 6맵 통합 포탈""")

# ═══════════════════════════════════════════════════════════════
# 10) applyMap — 대륙 도착 · 기본 스폰 · 보스 리셋 · 사망 귀환
# ═══════════════════════════════════════════════════════════════
rep('AM1_load_mask_cond',
    "  if (key === 'island' || key === 'catacomb' || key === 'highway' || key === 'silver_citadel' || key === 'duel_arena') loadIslandMask(key);",
    "  if (isContMap(key) || key === 'catacomb' || key === 'duel_arena') loadIslandMask(key);")
rep('AM2_reset_contboss',
    "  resetFieldSpawner();\n  state.bossRespawnT = 0;",
    "  resetFieldSpawner();\n  try { resetContBosses(); } catch (e) {}\n  state.contPortalCd = 1.2; state.contPortalArmed = !opts.contArrive;\n  state.bossRespawnT = 0;")
rep('AM3_zone_def_conds',
    "state.zoneDef = (key === 'island' || key === 'catacomb' || key === 'highway' || key === 'silver_citadel') ? currentZoneDef() : null;",
    "state.zoneDef = (isContMap(key) || key === 'catacomb') ? currentZoneDef() : null;", count=2)
rep('AM4_updatezone_cond',
    "  state.zoneDef = (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel') ? currentZoneDef() : null;",
    "  state.zoneDef = (isContMap(state.map) || state.map === 'catacomb') ? currentZoneDef() : null;")
rep('AM5_restore_cond',
    "  if (karinaUnit && opts.restoreX != null && opts.restoreZ != null && (key === 'island' || key === 'catacomb' || key === 'highway' || key === 'silver_citadel')) {",
    "  if (karinaUnit && opts.restoreX != null && opts.restoreZ != null && (isContMap(key) || key === 'catacomb')) {")
rep('AM6_highway_entry',
    """  /* v5.6.8: 관문길 기본 입장 — bg 아핀 확정 뒤 선착장(P1) 안쪽 보행 지점으로 정확 배치 (복원 시 제외) */
  if (key === 'highway' && karinaUnit && !(opts.restoreX != null && opts.restoreZ != null)) {
    const hp = highwayPortalWorld('to_island');
    let tx = hp ? hp.x + 0.78 : (state.island.xCamMin + 0.4), tz = hp ? hp.z : 0;""",
    """  /* v5.6.21: 1.5 관문길 기본 입장 — 서단 대교 어귀 (canon spawn_bridgehead uv 0.02583,0.8371) */
  if (key === 'highway' && karinaUnit && !(opts.restoreX != null && opts.restoreZ != null) && !opts.contArrive) {
    const spH = CONT.maps.highway.spawn;
    let tx = worldXFromBgU(spH[0]), tz = zFromBgV(spH[1]); if (tz == null) tz = 0;""")
rep('AM7_silver_entry',
    "  if (key === 'silver_citadel' && karinaUnit && !(opts.restoreX != null && opts.restoreZ != null)) {",
    "  if (key === 'silver_citadel' && karinaUnit && !(opts.restoreX != null && opts.restoreZ != null) && !opts.contArrive) {")
rep('AM8_town_return_cond',
    "  if (karinaUnit && opts.townReturn && (key === 'island' || key === 'silver_citadel') && state.island.bg && state.island.bg.kx) {",
    "  if (karinaUnit && opts.townReturn && isContMap(key) && state.island.bg && state.island.bg.kx) {")
rep('AM9_cont_arrive_block',
    "  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */",
    """  /* v5.6.21 대륙 — 새 독립 존(bridge·cherry_path·fairy_forest) 기본 입장 + canon 포탈 도착(contArrive) */
  if (karinaUnit && (key === 'bridge' || key === 'cherry_path' || key === 'fairy_forest') && !(opts.restoreX != null && opts.restoreZ != null) && !opts.contArrive) {
    const spD = CONT.maps[key].spawn;
    let tx = worldXFromBgU(spD[0]), tz = zFromBgV(spD[1]); if (tz == null) tz = 0;
    if (ISLAND_MASK_ROWS && (islandMaskValueAt(tx, tz) !== 1 || islandMaskBlocked(tx, tz, UNIT_COL_R))) { const nw = nearestWalkableWorld(tx, tz); tx = nw.x; tz = nw.z; }
    karinaUnit.x = tx; karinaUnit.z = tz;
    for (let i = 1; i < partyUnits.length; i++) { const u = partyUnits[i]; if (!u || !u.comp) continue; const p = formationPos(karinaUnit, u.slot); const fp = freePoint(p.x, p.z); u.x = fp.x; u.z = fp.z; u.target = null; u.moving = false; }
    state.camX = karinaUnit.x; state.camZ = karinaUnit.z; snapCamToLeader(); updateCamera(0.25, 0.25);
    state.zoneDef = currentZoneDef(); updateZoneUi(true);
  }
  if (karinaUnit && opts.contArrive && isContMap(key) && state.island.bg && state.island.bg.kx) {
    const arr = opts.contArrive;
    let tx = worldXFromBgU(arr.u), tz = zFromBgV(arr.v); if (tz == null) tz = 0;
    if (ISLAND_MASK_ROWS && (islandMaskValueAt(tx, tz) !== 1 || islandMaskBlocked(tx, tz, UNIT_COL_R))) { const nw = nearestWalkableWorld(tx, tz); tx = nw.x; tz = nw.z; }
    karinaUnit.x = tx; karinaUnit.z = tz;
    for (let i = 1; i < partyUnits.length; i++) { const u = partyUnits[i]; if (!u || !u.comp) continue; const p = formationPos(karinaUnit, u.slot); const fp = freePoint(p.x, p.z); u.x = fp.x; u.z = fp.z; u.target = null; u.moving = false; }
    state.camX = karinaUnit.x; state.camZ = karinaUnit.z; snapCamToLeader(); updateCamera(0.25, 0.25);
    state.zoneDef = currentZoneDef(); updateZoneUi(true);
    state.lastContArrive = { map: key, u: arr.u, v: arr.v, x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), walk: islandMaskValueAt(karinaUnit.x, karinaUnit.z) };
  }
  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */""")

rep('SM1_switch_toasts',
    """    else if (changed && key === 'highway') toast('관문길 진입 — Lv.10~15', 'gold');
    else if (changed && key === 'silver_citadel') toast('③ 백은의 성채 진입 — Lv.10~38', 'gold');
    else if (changed) toast('① 태초의 섬으로 귀환', 'teal');""",
    """    else if (changed && key === 'bridge') toast('끝없는 대교 진입 — Lv.10~13', 'teal');
    else if (changed && key === 'highway') toast('관문길 진입 — Lv.10~23', 'gold');
    else if (changed && key === 'silver_citadel') toast('③ 백은의 성채 진입 — Lv.10~40', 'gold');
    else if (changed && key === 'cherry_path') toast('벚꽃길 진입 — Lv.22~36', 'teal');
    else if (changed && key === 'fairy_forest') toast('④ 요정의 안개숲 진입 — Lv.35~46', 'teal');
    else if (changed) toast('① 태초의 섬으로 귀환', 'teal');""")

# ═══════════════════════════════════════════════════════════════
# 11) mapAssetState
# ═══════════════════════════════════════════════════════════════
rep('AS1_asset_state',
    """const mapAssetState = {
  island: { tiles: true, models: true, promise: null },
  catacomb: { tiles: false, models: false, promise: null },
  highway: { tiles: false, models: false, promise: null },
  silver_citadel: { tiles: false, models: false, promise: null },""",
    """const mapAssetState = {
  island: { tiles: true, models: true, promise: null },
  catacomb: { tiles: false, models: false, promise: null },
  highway: { tiles: false, models: false, promise: null },
  silver_citadel: { tiles: false, models: false, promise: null },
  bridge: { tiles: false, models: false, promise: null },
  cherry_path: { tiles: false, models: false, promise: null },
  fairy_forest: { tiles: false, models: false, promise: null },""")

# ═══════════════════════════════════════════════════════════════
# 12) 지역/월드맵/자동이동/순간이동 — 대륙 6맵 배선
# ═══════════════════════════════════════════════════════════════
rep('RG1_world_regions',
    """  { n: 6, key: 'fairy_forest', name: '요정의 안개숲', short: '안개숲', x: 0.255, y: 0.265, pos: 'south', open: false, sub: '오픈 예정' },""",
    """  { n: 6, key: 'fairy_forest', name: '요정의 안개숲', short: '안개숲', x: 0.255, y: 0.265, pos: 'south', open: true, sub: 'Lv.35~46 · 안개숲 마을 · 숲의 수호자' },""")
rep('RG2_world_regions_add',
    """  { n: 10, key: 'highway', name: '관문길', short: '관문길', x: 0.198, y: 0.612, pos: 'south', open: true, sub: 'Lv.10~15 · 독립 존 · 나룻배 100 루멘 · ③ 성채 입구' },
];""",
    """  { n: 10, key: 'highway', name: '관문길', short: '관문길', x: 0.198, y: 0.612, pos: 'south', open: true, sub: 'Lv.10~23 · 11×11 · ③ 성채 입구' },
  { n: 11, key: 'bridge', name: '끝없는 대교', short: '끝없는 대교', x: 0.278, y: 0.700, pos: 'south', open: true, sub: 'Lv.10~13 · C6 등대지기' },
  { n: 12, key: 'cherry_path', name: '벚꽃길', short: '벚꽃길', x: 0.392, y: 0.360, pos: 'south', open: true, sub: 'Lv.22~36 · ③↔④ 연결 길' },
];""")

resub('RG3_world_zone_choices',
    r'const WORLD_ZONE_CHOICES = \{.*?\n\};',
    '''const WORLD_ZONE_CHOICES = {
  1: ISLAND_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
  2: [
    { id: 'catacomb1', idx: '②-1', name: '상층 예배당 회랑', sub: 'Lv.24~34' },
    { id: 'catacomb2', idx: '②-2', name: '석교 대광장', sub: 'Lv.19~23' },
    { id: 'catacomb3', idx: '②-3', name: '6시 계단 묘역', sub: 'Lv.14~18' },
    { id: 'boss_catacomb', idx: '②-보스룸', name: '모르가스의 왕좌', sub: '해골 군주 모르가스', boss: true },
  ],
  10: HIGHWAY_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
  5: CITADEL_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
  11: BRIDGE_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
  12: CHERRY_PATH_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
  6: FAIRY_FOREST_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
};''')

resub('RG4_region_funcs',
    r"function regionOfZone\(zoneId\) \{\n  if \(zoneId === 'boss_island' \|\| ISLAND_ZONE_BY_ID\[zoneId\]\) return 1;.*?\n\}",
    """const CONT_REGION_OF_MAP = { island: 1, boss_island: 1, catacomb: 2, boss_catacomb: 2, silver_citadel: 5, fairy_forest: 6, highway: 10, bridge: 11, cherry_path: 12 };
const CONT_MAP_OF_REGION = { 1: 'island', 2: 'catacomb', 5: 'silver_citadel', 6: 'fairy_forest', 10: 'highway', 11: 'bridge', 12: 'cherry_path' };
function regionOfZone(zoneId) {
  if (zoneId === 'boss_island' || ISLAND_ZONE_BY_ID[zoneId]) return 1;
  if (HIGHWAY_ZONE_BY_ID[zoneId]) return 10;
  if (CITADEL_ZONE_BY_ID[zoneId]) return 5;
  if (BRIDGE_ZONE_BY_ID[zoneId]) return 11;
  if (CHERRY_PATH_ZONE_BY_ID[zoneId]) return 12;
  if (FAIRY_FOREST_ZONE_BY_ID[zoneId]) return 6;
  return 2;
}""")
resub('RG5_current_region_key',
    r"function currentRegionKey\(\) \{\n  const m = state\.map;.*?\n\}",
    """function currentRegionKey() {
  const m = state.map;
  if (CONT_REGION_OF_MAP[m] != null) return CONT_REGION_OF_MAP[m];
  return 0;
}""")
rep('RG6_region_entrance',
    "function regionEntrancePos(region) {\n  if (region === 1) { const x = worldXFromBgU(ISLAND_SPAWN_PIER_UV[0]); let z = zFromBgV(ISLAND_SPAWN_PIER_UV[1]); if (z == null) z = 0.2; return { x, z }; }\n  if (region === 10) { const hp = highwayPortalWorld('to_island'); if (hp) return { x: hp.x + 0.78, z: hp.z }; const x = worldXFromBgU(0.0871); let z = zFromBgV(0.8624); if (z == null) z = 0.2; return { x, z }; }\n  if (region === 5) { const x = worldXFromBgU(CITADEL_ARRIVAL_UV[0]); let z = zFromBgV(CITADEL_ARRIVAL_UV[1]); if (z == null) z = 0.2; return { x, z }; }   // v5.6.10: ③ 5-3 도착 입구",
    "function regionEntrancePos(region) {\n  const mk = CONT_MAP_OF_REGION[region];\n  if (mk && CONT.maps[mk]) { const sp = CONT.maps[mk].spawn; const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2; return { x, z }; }   // v5.6.21: 대륙 6맵 입구 스폰")
rep('RG7_teleport_region_label',
    "function teleportRegionLabel(reg) { return reg === 1 ? '① 태초의 섬 부두 입구' : (reg === 10 ? '관문길 선착장 입구' : (reg === 5 ? '③ 백은의 성채 5-3 도착 입구' : '② 잿빛 지하묘지 입구')); }\nfunction teleportRegionMap(reg) { return reg === 1 ? 'island' : (reg === 10 ? 'highway' : (reg === 5 ? 'silver_citadel' : 'catacomb')); }",
    "function teleportRegionLabel(reg) { const mk = CONT_MAP_OF_REGION[reg]; return mk ? ((MAP_DEFS[mk] || {}).name || mk) + ' 입구' : '② 잿빛 지하묘지 입구'; }\nfunction teleportRegionMap(reg) { return CONT_MAP_OF_REGION[reg] || 'catacomb'; }")

# autoMoveToZone 대륙 generic
rep('RG8_automove_cont',
    "  } else if (state.map === 'island') pos = islandZoneWorldPos(zoneId);\n  else if (state.map === 'catacomb') pos = catacombZoneWorldPos(zoneId);\n  else if (state.map === 'highway') pos = highwayZoneWorldPos(zoneId);\n  else if (state.map === 'silver_citadel') pos = citadelZoneWorldPos(zoneId);\n  else { toast('지금은 이동할 수 없습니다', ''); return { ok: false, reason: 'bad_map' }; }",
    "  } else if (isContMap(state.map)) pos = contZoneWorldPos(zoneId);\n  else if (state.map === 'catacomb') pos = catacombZoneWorldPos(zoneId);\n  else { toast('지금은 이동할 수 없습니다', ''); return { ok: false, reason: 'bad_map' }; }")

rep('RG9_zone_world_pos_helpers',
    "function highwayZoneWorldPos(zoneId) {\n  const zd = HIGHWAY_ZONE_BY_ID[zoneId]; if (!zd) return null;\n  const sp = zd.spawn || zd.anchors[0];\n  const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2;\n  return { x, z };\n}",
    "function highwayZoneWorldPos(zoneId) {\n  const zd = HIGHWAY_ZONE_BY_ID[zoneId]; if (!zd) return null;\n  const sp = zd.spawn || zd.anchors[0];\n  const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2;\n  return { x, z };\n}\nfunction contZoneWorldPos(zoneId) {\n  const zd = CONT_ZONE_BY_ID[zoneId]; if (!zd) return null;\n  const sp = zd.spawn || (zd.anchors && zd.anchors[0]); if (!sp) return null;\n  const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2;\n  return { x, z };\n}")

# autoTravelRoute / autoTravelPortalFor
rep('RG10_autotravel_graph',
    "  const G2 = { island: ['highway'], highway: ['island', 'catacomb', 'silver_citadel'], silver_citadel: ['highway'] };",
    "  const G2 = (typeof CONT !== 'undefined') ? { island: ['bridge', 'catacomb'], bridge: ['island', 'highway'], highway: ['bridge', 'silver_citadel'], silver_citadel: ['highway', 'cherry_path'], cherry_path: ['silver_citadel', 'fairy_forest'], fairy_forest: ['cherry_path'] } : { island: ['highway'], highway: ['island', 'catacomb', 'silver_citadel'], silver_citadel: ['highway'] };")
rep('RG11_autotravel_portal_for',
    "function autoTravelPortalFor(nextMap) {   // 현재 맵에서 nextMap 으로 넘어가는 물리 포탈의 월드 좌표\n  if (state.map === 'island' && nextMap === 'highway') { const bp = islandBoatPortal(); return bp ? { x: bp.x, z: bp.z, r: bp.r, label: '나룻배 부두' } : null; }\n  if (state.map === 'highway') {",
    "function autoTravelPortalFor(nextMap) {   // 현재 맵에서 nextMap 으로 넘어가는 물리 포탈의 월드 좌표\n  if (isContMap(state.map)) {\n    const D = CONT.maps[state.map]; if (!D) return null;\n    const p = (D.portals || []).find(q => q.target === nextMap);\n    if (!p) return null;\n    const w = contPortalWorldPos(p); if (!w) return null;\n    return { x: w.x, z: w.z, r: Math.max(0.35, p.r / 410.667 * 1.5), label: p.label || nextMap };\n  }\n  if (state.map === 'island' && nextMap === 'highway') { const bp = islandBoatPortal(); return bp ? { x: bp.x, z: bp.z, r: bp.r, label: '나룻배 부두' } : null; }\n  if (state.map === 'highway') {")

# TRAVEL_ZONE_MAP · zoneShortOf/zoneLabelOf/zoneSpawnUV/mapEntranceUV/mapEntranceZone
rep('RG12_travel_zone_map',
    "  for (const z of HIGHWAY_ZONES) TRAVEL_ZONE_MAP[z.id] = 'highway';\n  for (const z of CITADEL_ZONES) TRAVEL_ZONE_MAP[z.id] = 'silver_citadel';\n})();",
    "  for (const z of HIGHWAY_ZONES) TRAVEL_ZONE_MAP[z.id] = 'highway';\n  for (const z of CITADEL_ZONES) TRAVEL_ZONE_MAP[z.id] = 'silver_citadel';\n  for (const z of BRIDGE_ZONES) TRAVEL_ZONE_MAP[z.id] = 'bridge';\n  for (const z of CHERRY_PATH_ZONES) TRAVEL_ZONE_MAP[z.id] = 'cherry_path';\n  for (const z of FAIRY_FOREST_ZONES) TRAVEL_ZONE_MAP[z.id] = 'fairy_forest';\n})();")
resub('RG13_zone_short_label',
    r"function zoneShortOf\(zoneId\) \{.*?\n\}\nfunction zoneLabelOf\(zoneId\) \{.*?\n\}",
    """function zoneShortOf(zoneId) {
  for (const z of ISLAND_ZONES) if (z.id === zoneId) return z.short || z.name;
  for (const z of CATACOMB_ZONES) if (z.id === zoneId) return z.short || z.name;
  for (const z of HIGHWAY_ZONES) if (z.id === zoneId) return z.short || z.name;
  for (const z of CITADEL_ZONES) if (z.id === zoneId) return z.short || z.name;
  for (const z of BRIDGE_ZONES) if (z.id === zoneId) return z.short || z.name;
  for (const z of CHERRY_PATH_ZONES) if (z.id === zoneId) return z.short || z.name;
  for (const z of FAIRY_FOREST_ZONES) if (z.id === zoneId) return z.short || z.name;
  return null;
}
function zoneLabelOf(zoneId) {
  const zd = CONT_ZONE_BY_ID[zoneId];
  if (zd) { const mk = CONT_ZONE_MAP[zoneId]; return ((MAP_DEFS[mk] || {}).name || mk) + ' · ' + zd.name; }
  for (const z of CATACOMB_ZONES) if (z.id === zoneId) return z.idx + ' ' + z.name;
  return zoneId;
}""")
rep('RG14_zone_spawn_uv_head',
    "function zoneSpawnUV(zoneId) {\n  if (ISLAND_ZONE_BY_ID[zoneId]) { const z = ISLAND_ZONE_BY_ID[zoneId]; return z.spawn || z.anchors[0]; }",
    "function zoneSpawnUV(zoneId) {\n  if (CONT_ZONE_BY_ID[zoneId]) { const z = CONT_ZONE_BY_ID[zoneId]; return z.spawn || z.anchors[0]; }\n  if (ISLAND_ZONE_BY_ID[zoneId]) { const z = ISLAND_ZONE_BY_ID[zoneId]; return z.spawn || z.anchors[0]; }")
rep('RG15_map_entrance_uv',
    "function mapEntranceUV(mapKey) {\n  if (mapKey === 'island') return ISLAND_SPAWN_PIER_UV;\n  if (mapKey === 'highway') return [0.0871, 0.8624];\n  if (mapKey === 'silver_citadel') return CITADEL_ARRIVAL_UV;",
    "function mapEntranceUV(mapKey) {\n  if (isContMap(mapKey) && CONT.maps[mapKey]) return CONT.maps[mapKey].spawn;\n  if (mapKey === 'island') return ISLAND_SPAWN_PIER_UV;\n  if (mapKey === 'highway') return [0.0871, 0.8624];\n  if (mapKey === 'silver_citadel') return CITADEL_ARRIVAL_UV;")
rep('RG16_map_entrance_zone',
    "function mapEntranceZone(mapKey) {\n  if (mapKey === 'island') return 'pier';\n  if (mapKey === 'catacomb') return 'catacomb1';\n  if (mapKey === 'highway') return 'hw_west';\n  if (mapKey === 'silver_citadel') return 'cit_gate';\n  return null;\n}",
    "function mapEntranceZone(mapKey) {\n  if (isContMap(mapKey)) { const zz = contZonesOf(mapKey); if (!zz.length) return null; const sp = CONT.maps[mapKey].spawn; const z = contZoneAtUV(mapKey, sp[0], sp[1]); return z ? z.id : zz[0].id; }\n  if (mapKey === 'catacomb') return 'catacomb1';\n  return null;\n}")

# 사망 귀환 — 대륙 deathRespawn
resub('RG17_town_return',
    r"function v5613NearestTownReturn\(mapKey, u\) \{.*?\n\}",
    """function v5613NearestTownReturn(mapKey, u) {
  if (isContMap(mapKey) && CONT.deathRespawn[mapKey]) { const t = CONT.deathRespawn[mapKey]; return { zoneId: t.zone, map: mapKey, name: t.name, u: t.u, v: t.v }; }
  if (mapKey === 'bridge' || mapKey === 'boss_island' || mapKey === 'duel_arena') { const t = CONT.deathRespawn.island; return { zoneId: t.zone, map: 'island', name: t.name, u: t.u, v: t.v }; }
  if (mapKey === 'highway') { const t = (u == null ? 0 : u) < 0.5 ? CONT.deathRespawn.island : CONT.deathRespawn.silver_citadel; return { zoneId: t.zone, map: t === CONT.deathRespawn.island ? 'island' : 'silver_citadel', name: t.name, u: t.u, v: t.v }; }
  if (mapKey === 'cherry_path') { const t = CONT.deathRespawn.silver_citadel; return { zoneId: t.zone, map: 'silver_citadel', name: t.name, u: t.u, v: t.v }; }
  if (mapKey === 'catacomb' || mapKey === 'boss_catacomb') { const t = CONT.deathRespawn.island; return { zoneId: t.zone, map: 'island', name: t.name, u: t.u, v: t.v }; }
  const t = CONT.deathRespawn.island; return { zoneId: t.zone, map: 'island', name: t.name, u: t.u, v: t.v };
}""")

# restoreLastPosition — 대륙 6맵 복원
rep('RG18_restore_last_pos',
    "  if (lm === 'island') {\n    if (state.map !== 'island') return switchMap('island', { force: true, restoreX: lx, restoreZ: lz }).then(finish).catch(() => finish(false));\n    applyMap('island', { restoreX: lx, restoreZ: lz });\n    return Promise.resolve(finish(true));\n  }\n  if (lm === 'catacomb' || lm === 'highway' || lm === 'silver_citadel' || lm === 'boss_island' || lm === 'boss_catacomb') {",
    "  if (isContMap(lm)) {\n    if (state.map !== lm) return switchMap(lm, { force: true, restoreX: lx, restoreZ: lz }).then((ok) => { if (ok) toast('📍 마지막 위치로 복귀 — ' + zoneDisplayName(false), 'teal'); return finish(ok); }).catch(() => finish(false));\n    applyMap(lm, { restoreX: lx, restoreZ: lz });\n    return Promise.resolve(finish(true));\n  }\n  if (lm === 'catacomb' || lm === 'boss_island' || lm === 'boss_catacomb') {")

# zoneNameNow
rep('RG19_zone_name_now',
    "  if (state.map === 'catacomb') return '잿빛 지하묘지';\n  if (state.map === 'island') return '태초의 섬';\n  if (state.map === 'duel_arena') return '결투장 1호';",
    "  if (state.map === 'catacomb') return '잿빛 지하묘지';\n  if (state.map === 'duel_arena') return '결투장 1호';")

# ALIVE 셰이더 — 대륙 6맵은 새 아트(구 5×4 마스크)와 무관 → 비활성 (구 마스크 오버레이 방지)
rep('RG20_alive_off',
    "  const mapOk = (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel');",
    "  const mapOk = false && (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel');   // v5.6.21: 대륙 6맵 새 아트 — 구 5×4 alive 마스크 오버레이 비활성")

# ATK 배율 — 대륙 canon atkScale
rep('RG21_atk_scale',
    "function v5613EnemyAtkScaleForMap(m) { return (m === 'island' || m === 'highway' || m === 'catacomb') ? V5613_ENEMY_ATK_SCALE : 1; }",
    "function v5613EnemyAtkScaleForMap(m) { return (m === 'island' || m === 'highway' || m === 'bridge' || m === 'catacomb') ? V5613_ENEMY_ATK_SCALE : 1; }   // v5.6.21: canon atkScale (①·대교·관문길 0.58 · ③ 벚꽃 안개숲 1.0)")

open(P, 'w', encoding='utf-8').write(s)
print('PATCHED', len(applied), 'edits; bytes', len(orig), '->', len(s))
