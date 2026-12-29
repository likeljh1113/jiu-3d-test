#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.8 패치 — 관문길(highway) 독립 존 2×5 · 3대 포탈 · 0.4초 페이드 · 나룻배 100 루멘 · alive/water 셰이더 · 월드맵 · 카리나/모르가나 초상화 교체
  · 백업: shots_v5_6_8/backup/index_v567.html (원본 v5.6.7)
  · 새 localStorage 키 0 · 세이브 구조 파괴 0 · 유니코드 이모지 신규 0 · 0 크레딧
"""
import io, sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = io.open(P, encoding='utf-8').read()
orig = s
n = 0


def rep(old, new, cnt=1):
    global s, n
    c = s.count(old)
    if c != cnt:
        raise SystemExit(f'REPLACE FAIL (count={c}, expected={cnt}): {old[:140]!r}')
    s = s.replace(old, new)
    n += 1


# ══════ 1. 버전 문자열 (사용자 노출 4곳) ══════
rep('<title>《JIU ONLINE》 3D · v5.6.7 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.8 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.7</span>', '<span class="hud-badge">3D · v5.6.8</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.7</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.8</div>')
rep("  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.7 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.7 · ' + label);",
    "  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.8 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.8 · ' + label);")

# ══════ 2. CSS — 관문길 배경 · 탭 색 · 0.4초 페이드 오버레이 ══════
CSS_HW = (
    '/* v5.6.8: 관문길 독립 존 2×5 (5,376×3,024 · 10조각) 동적 타일 스트리밍 */\n'
    '#bg[data-map="highway"] #bgTiles{display:block}\n'
    '#bg[data-map="highway"] .bg-tile:not(.stream){display:none}\n'
    '#bg[data-map="highway"] #bgFallback{display:block;background-image:url("assets/maps/highway_v2/minimap_highway_v2.jpg");filter:saturate(.96) brightness(.95)}\n'
    '#bg[data-map="highway"] .bg-tile.stream{width:calc(20% + 2px);height:calc(50% + 2px)}\n'
    '/* v5.6.8: 독립 존 전환 0.4초 페이드 오버레이 (암전 → 전환 → 페이드 인) */\n'
    '#zoneFade{position:fixed;inset:0;z-index:9000;background:#000;opacity:0;pointer-events:none;transition:opacity .4s ease;will-change:opacity}\n'
    '#zoneFade.on{opacity:1;pointer-events:auto}\n'
)
rep('#bg[data-map="catacomb"] #bgFallback{display:block;background-image:url("assets/catacomb_v2_3x3/minimap_catacomb_v2.jpg");filter:saturate(.74) brightness(.86) contrast(1.06)}\n',
    '#bg[data-map="catacomb"] #bgFallback{display:block;background-image:url("assets/catacomb_v2_3x3/minimap_catacomb_v2.jpg");filter:saturate(.74) brightness(.86) contrast(1.06)}\n' + CSS_HW)

rep('.map-tab.on[data-map="catacomb"]{background:linear-gradient(180deg,#174246,#0b2326);color:#c9fff4;border-color:rgba(110,235,215,.72);box-shadow:inset 0 0 0 1px rgba(110,235,215,.28)}\n',
    '.map-tab.on[data-map="catacomb"]{background:linear-gradient(180deg,#174246,#0b2326);color:#c9fff4;border-color:rgba(110,235,215,.72);box-shadow:inset 0 0 0 1px rgba(110,235,215,.28)}\n'
    '.map-tab.on[data-map="highway"]{background:linear-gradient(180deg,#4a3a16,#26200c);color:#ffe9a8;border-color:rgba(232,196,96,.74);box-shadow:inset 0 0 0 1px rgba(232,196,96,.30)}\n')

# ══════ 3. HTML — 관문길 탭 · 페이드 오버레이 ══════
rep('    <button type="button" class="map-tab" data-map="catacomb" role="tab" aria-selected="false"><i>②</i><span class="mt-full">잿빛 지하묘지</span><span class="mt-short">지하묘지</span></button>\n',
    '    <button type="button" class="map-tab" data-map="catacomb" role="tab" aria-selected="false"><i>②</i><span class="mt-full">잿빛 지하묘지</span><span class="mt-short">지하묘지</span></button>\n'
    '    <button type="button" class="map-tab" data-map="highway" role="tab" aria-selected="false"><i>관문</i><span class="mt-full">관문길</span><span class="mt-short">관문길</span></button>\n')

rep('<div id="bg" data-map="island">',
    '<div id="zoneFade" aria-hidden="true"></div>\n<div id="bg" data-map="island">')

# ══════ 4. MAP_DIMS · V_BOUNDS · Z_MIN/MAX ══════
rep("  duel_arena:    { W: 1344, H: 756,  SPAN: 6,  tiles: 1, cols: 1, rows: 1 },   // v5.5.2: ⚔ 결투장 1호 (작은 말섬 원형 아레나 · 결투 전용 채널)\n};",
    "  duel_arena:    { W: 1344, H: 756,  SPAN: 6,  tiles: 1, cols: 1, rows: 1 },   // v5.5.2: ⚔ 결투장 1호 (작은 말섬 원형 아레나 · 결투 전용 채널)\n"
    "  highway:       { W: 5376, H: 3024, SPAN: 13.09, tiles: 10, cols: 5, rows: 2 },   // v5.6.8: 🛤 관문길 2×5 v2 독립 존 (5,376×3,024 · 10조각)\n}")

rep("  duel_arena:    { v0: 0.25,  v1: 0.80 },                              // v5.5.2: 결투장 1호 원형 아레나 (마스크 타원 v 0.258~0.791)\n};",
    "  duel_arena:    { v0: 0.25,  v1: 0.80 },                              // v5.5.2: 결투장 1호 원형 아레나 (마스크 타원 v 0.258~0.791)\n"
    "  highway:       { v0: 0.012, v1: 0.985 },                             // v5.6.8: 관문길 2×5 전체(정규화 v 0..1)\n};")

rep("const MAP_Z_MAX = { island: 16.20, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80 };",
    "const MAP_Z_MAX = { island: 16.20, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80, highway: 8.60 };")
rep("const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60 };",
    "const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60, highway: -1.50 };")

# ══════ 5. 관문길 구역(5) + MAP_DEFS + MOODS ══════
rep("const CATACOMB_ZONE_BY_ID = {};\nCATACOMB_ZONES.forEach(z => { CATACOMB_ZONE_BY_ID[z.id] = z; });\n",
    "const CATACOMB_ZONE_BY_ID = {};\nCATACOMB_ZONES.forEach(z => { CATACOMB_ZONE_BY_ID[z.id] = z; });\n"
    "/* v5.6.8: 🛤 관문길 (highway_1to3 2×5 v2) 독립 존 — Lv.10~15 구간 5개 (기존 3D 리깅 몹 재사용, 0 크레딧)\n"
    "   거점 = BFS 100% 검증 좌표(portals.json·verify_report.json) 그대로 · walk_mask 255 안에서만 스폰 */\n"
    "const HIGHWAY_ZONES = [\n"
    "  { id: 'hw_west',   idx: '관문', name: '서쪽 갈림길', short: '서쪽 갈림길', lvMin: 10, lvMax: 11, anchors: [[0.1786, 0.5979], [0.160, 0.780]], spawn: [0.1786, 0.5979],\n"
    "    pool: { orc: 300, goblin: 200, mine_kobalt: 200, poison_goblin: 160, hobgoblin: 140 } },\n"
    "  { id: 'hw_plaza',  idx: '관문', name: '원형 광장', short: '원형 광장', lvMin: 11, lvMax: 12, anchors: [[0.5067, 0.6693]], spawn: [0.5067, 0.6693],\n"
    "    pool: { orc: 260, mine_kobalt: 220, flame_kobalt: 180, hobgoblin: 240, poison_goblin: 100 } },\n"
    "  { id: 'hw_gate',   idx: '관문', name: '지하묘지 성문', short: '성문 앞', lvMin: 12, lvMax: 13, anchors: [[0.4948, 0.4894], [0.4985, 0.418]], spawn: [0.4948, 0.4894],\n"
    "    pool: { orc: 220, hobgoblin: 240, flame_kobalt: 180, skeleton: 180, skeleton_soldier: 100, goblin_warchief: 6 } },\n"
    "  { id: 'hw_bridge', idx: '관문', name: '석조 아치교', short: '아치교', lvMin: 13, lvMax: 14, anchors: [[0.7070, 0.5820], [0.6510, 0.6150]], spawn: [0.7070, 0.5820],\n"
    "    pool: { orc: 200, hobgoblin: 260, flame_kobalt: 200, skeleton: 200, skeleton_soldier: 140, elite_kobalt: 8 } },\n"
    "  { id: 'hw_exit',   idx: '관문', name: '성채 출구 길', short: '성채 출구', lvMin: 14, lvMax: 15, anchors: [[0.8780, 0.4430], [0.7810, 0.5290]], spawn: [0.8780, 0.4430],\n"
    "    pool: { orc: 180, hobgoblin: 280, flame_kobalt: 200, skeleton: 220, skeleton_soldier: 160, goblin_warchief: 10, elite_kobalt: 8 } },\n"
    "];\n"
    "const HIGHWAY_ZONE_BY_ID = {};\n"
    "HIGHWAY_ZONES.forEach(z => { HIGHWAY_ZONE_BY_ID[z.id] = z; });\n"
    "function highwayZoneAtUV(u, v) {\n"
    "  let best = HIGHWAY_ZONES[0], bd = 1e18;\n"
    "  for (const z of HIGHWAY_ZONES) for (const a of z.anchors) {\n"
    "    const du = (u - a[0]) * 13.09, dv = ((v == null ? 0.5 : v) - a[1]) * 7.36, d = du * du + dv * dv;\n"
    "    if (d < bd) { bd = d; best = z; }\n"
    "  }\n"
    "  return best;\n"
    "}\n"
    "function fieldZoneAtUV(u, v) { return state.map === 'highway' ? highwayZoneAtUV(u, v) : islandZoneAtUV(u, v); }\n"
    "/* v5.6.8: 관문길 3대 포탈 (portals.json 실측 uv) · 독립 존 0.4초 페이드 전환 */\n"
    "const BOAT_FARE = 100;\n"
    "const ZONE_FADE_MS = 400;\n"
    "const HIGHWAY_PORTAL_DEFS = [\n"
    "  { id: 'to_island',   kind: 'dock',         target: 'island',   u: 0.0871, v: 0.8624, r: 0.46, label: '나룻배 선착장 · ① 태초의 섬 (100 루멘)' },\n"
    "  { id: 'to_catacomb', kind: 'dungeon_gate', target: 'catacomb', u: 0.5000, v: 0.2460, r: 0.42, label: '② 잿빛 지하묘지 입구' },\n"
    "  { id: 'to_citadel',  kind: 'road_exit',    target: 'silver_citadel', u: 0.9807, v: 0.5238, r: 0.46, label: '③ 백은의 성채 방향' },\n"
    "];\n"
    "const ISLAND_BOAT_UV = [0.452, 0.884];   // ① 태초의 섬 부두 서쪽 끝 — 나룻배 승선 지점 (부두 스폰 0.490,0.912 에서 0.9wu 이상 이격)\n"
    "let hwPortalPos = null;\n"
    "function updateHighwayPortalPos() {\n"
    "  if (state.map !== 'highway' || !state.island.bg || !state.island.bg.kx) { if (state.map !== 'highway') hwPortalPos = null; return hwPortalPos; }\n"
    "  hwPortalPos = HIGHWAY_PORTAL_DEFS.map(d => { let z = zFromBgV(d.v); if (z == null) z = 0; return { id: d.id, kind: d.kind, target: d.target, u: d.u, v: d.v, r: d.r, label: d.label, x: worldXFromBgU(d.u), z: z }; });\n"
    "  return hwPortalPos;\n"
    "}\n"
    "function highwayPortalWorld(id) {\n"
    "  const d = HIGHWAY_PORTAL_DEFS.find(p => p.id === id); if (!d) return null;\n"
    "  if (state.map === 'highway' && state.island.bg && state.island.bg.kx) { let z = zFromBgV(d.v); if (z == null) z = 0; return { id: d.id, x: worldXFromBgU(d.u), z: z, r: d.r }; }\n"
    "  return null;\n"
    "}\n"
    "function islandBoatPortal() {\n"
    "  if (state.map !== 'island' || !state.island.bg || !state.island.bg.kx) return null;\n"
    "  let z = zFromBgV(ISLAND_BOAT_UV[1]); if (z == null) z = 0.2;\n"
    "  return { x: worldXFromBgU(ISLAND_BOAT_UV[0]), z: z, r: 0.44 };\n"
    "}\n")

rep("    pool: { venom_ghoul: 26, tomb_warden: 20, plague_zombie: 22, cursed_knight: 16, treasure_warden: 16 },\n    zones: CATACOMB_ZONES,\n    boss: null,\n  },\n  boss_island: {",
    "    pool: { venom_ghoul: 26, tomb_warden: 20, plague_zombie: 22, cursed_knight: 16, treasure_warden: 16 },\n    zones: CATACOMB_ZONES,\n    boss: null,\n  },\n"
    "  /* v5.6.8: 🛤 관문길 독립 존 — ①↔② 사이 관문 (2×5 10조각 5,376×3,024 · 3대 포탈 · Lv.10~15) */\n"
    "  highway: {\n"
    "    key: 'highway', idx: '관문', name: '관문길', short: '관문길',\n"
    "    tiles: (() => { const t = []; for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) t.push('assets/maps/highway_v2/tile_r' + r + '_c' + c + '.webp'); return t; })(),\n"
    "    mmSrc: 'assets/maps/highway_v2/minimap_highway_v2.jpg',\n"
    "    models: ['skeleton', 'skeleton_soldier'],   // orc·goblin·kobalt 는 상시 로드(eager) · 언데드 2종만 지연 로드\n"
    "    mmFilter: 'saturate(1.02) brightness(0.98) contrast(1.04)',\n"
    "    mmTint: null,\n"
    "    pool: { orc: 240, hobgoblin: 260, flame_kobalt: 180, skeleton: 180, skeleton_soldier: 100 },\n"
    "    zones: HIGHWAY_ZONES,\n"
    "    boss: null,\n"
    "  },\n"
    "  boss_island: {")

rep("  duel_arena: { hemiSky: 0xffe2bc, hemiGround: 0x2a1608, hemiInt: 0.54, keyCol: 0xffe7c2, keyInt: 1.06, rimCol: 0xffb04d, rimInt: 1.30,\n    warmCol: 0xffb04d, warmBase: 0.80, warm2Col: 0xff7a3c, warm2Base: 0.36, motesCol: 0xffe0a8, motesOp: 0.62, exposure: 1.02, shade: 0.76 },\n};",
    "  duel_arena: { hemiSky: 0xffe2bc, hemiGround: 0x2a1608, hemiInt: 0.54, keyCol: 0xffe7c2, keyInt: 1.06, rimCol: 0xffb04d, rimInt: 1.30,\n    warmCol: 0xffb04d, warmBase: 0.80, warm2Col: 0xff7a3c, warm2Base: 0.36, motesCol: 0xffe0a8, motesOp: 0.62, exposure: 1.02, shade: 0.76 },\n"
    "  highway: { hemiSky: 0xc4e4d8, hemiGround: 0x3a2c1a, hemiInt: 0.50, keyCol: 0xffe6c0, keyInt: 1.0, rimCol: 0x46d6dc, rimInt: 1.08,\n    warmCol: 0xffb04e, warmBase: 0.62, warm2Col: 0xffc26a, warm2Base: 0.28, motesCol: 0xd6f8ee, motesOp: 0.58, exposure: 1.0, shade: 0.76 },\n};")

# ══════ 6. TILE_MAPS · MASK_SRC · NAV · mapAssetState · MM_IMGS ══════
rep("const TILE_MAPS = {\n  island:   { base: 'assets/island_v3_4x4/',   cols: 4, rows: 4, fallback: 'assets/island_v3_4x4/minimap_island_v3.jpg' },\n  catacomb: { base: 'assets/catacomb_v2_3x3/', cols: 3, rows: 3, fallback: 'assets/catacomb_v2_3x3/minimap_catacomb_v2.jpg' },\n};",
    "const TILE_MAPS = {\n  island:   { base: 'assets/island_v3_4x4/',   cols: 4, rows: 4, fallback: 'assets/island_v3_4x4/minimap_island_v3.jpg' },\n  catacomb: { base: 'assets/catacomb_v2_3x3/', cols: 3, rows: 3, fallback: 'assets/catacomb_v2_3x3/minimap_catacomb_v2.jpg' },\n  highway:  { base: 'assets/maps/highway_v2/', cols: 5, rows: 2, fallback: 'assets/maps/highway_v2/minimap_highway_v2.jpg' },\n};")

rep("  duel_arena: { dir: 'assets/duel_arena_01/',   meta: 'duel_arena_01_meta.json',  ver: '552d', w: 1344, h: 756 },\n};",
    "  duel_arena: { dir: 'assets/duel_arena_01/',   meta: 'duel_arena_01_meta.json',  ver: '552d', w: 1344, h: 756 },\n"
    "  highway:    { dir: 'assets/maps/highway_v2/', meta: 'mask_highway_v2_meta.json', ver: '568h', w: 1344, h: 756 },\n};")

rep("const NAV_CLEAR_BY_MAP = { island: 7, catacomb: 10, duel_arena: 6 };",
    "const NAV_CLEAR_BY_MAP = { island: 7, catacomb: 10, duel_arena: 6, highway: 7 };")

rep("const mapAssetState = {\n  island: { tiles: true, models: true, promise: null },\n  catacomb: { tiles: false, models: false, promise: null },",
    "const mapAssetState = {\n  island: { tiles: true, models: true, promise: null },\n  catacomb: { tiles: false, models: false, promise: null },\n  highway: { tiles: false, models: false, promise: null },")

rep("const MM_IMGS = { island: { tiles: [] }, catacomb: { tiles: [] }, boss_island: { tiles: [] }, boss_catacomb: { tiles: [] }, duel_arena: { tiles: [] } };",
    "const MM_IMGS = { island: { tiles: [] }, catacomb: { tiles: [] }, highway: { tiles: [] }, boss_island: { tiles: [] }, boss_catacomb: { tiles: [] }, duel_arena: { tiles: [] } };")

# ══════ 7. 맵 판정 일반화 (island/catacomb → +highway) ══════
# rollLoot
rep("  const zone = (state.map === 'island' || state.map === 'catacomb') ? (zoneAtWorld(e.x, e.z) || state.zoneDef)",
    "  const zone = (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway') ? (zoneAtWorld(e.x, e.z) || state.zoneDef)")
# followPointFor
rep("  if ((state.map === 'island' || state.map === 'catacomb') && ISLAND_MASK_ROWS) {\n    const okP = q => !islandMaskBlocked(q.x, q.z, UNIT_COL_R) && !collidesAt(q.x, q.z, UNIT_COL_R);",
    "  if ((state.map === 'island' || state.map === 'catacomb' || state.map === 'highway') && ISLAND_MASK_ROWS) {\n    const okP = q => !islandMaskBlocked(q.x, q.z, UNIT_COL_R) && !collidesAt(q.x, q.z, UNIT_COL_R);")
# hereHunt
rep("  const hereHunt = (state.map === 'island' || state.map === 'catacomb');",
    "  const hereHunt = (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway');")
# updateMapUi
rep("  state.zoneDef = (state.map === 'island' || state.map === 'catacomb') ? currentZoneDef() : null;\n  _lastZoneKey = '';",
    "  state.zoneDef = (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway') ? currentZoneDef() : null;\n  _lastZoneKey = '';")
# navFindPath
rep("  if (!NAV_READY || (state.map !== 'island' && state.map !== 'catacomb')) return null;",
    "  if (!NAV_READY || (state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway')) return null;")
# navStuckTick
rep("  if ((state.map !== 'island' && state.map !== 'catacomb') || !ISLAND_MASK_ROWS) { ns.winT = 0; ns.winD = 0; ns.wx = u.x; ns.wz = u.z; return false; }",
    "  if ((state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway') || !ISLAND_MASK_ROWS) { ns.winT = 0; ns.winD = 0; ns.wx = u.x; ns.wz = u.z; return false; }")
# enforceWalkableUnit / enforceAllWalkable
rep("  if ((state.map !== 'island' && state.map !== 'catacomb') || !ISLAND_MASK_ROWS || !u || u.alive === false || u.dying) return false;",
    "  if ((state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway') || !ISLAND_MASK_ROWS || !u || u.alive === false || u.dying) return false;")
rep("  if ((state.map !== 'island' && state.map !== 'catacomb') || !ISLAND_MASK_ROWS) return;\n  for (const u of partyUnits) enforceWalkableUnit(u, UNIT_COL_R);",
    "  if ((state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway') || !ISLAND_MASK_ROWS) return;\n  for (const u of partyUnits) enforceWalkableUnit(u, UNIT_COL_R);")
# navMoveTo useNav
rep("  const useNav = state.map === 'island' && NAV_READY;",
    "  const useNav = (state.map === 'island' || state.map === 'highway') && NAV_READY;")
# applySoftSeparation
rep("  if (state.map !== 'island' || !ISLAND_MASK_ROWS) return;\n  const list = partyUnits.concat(state.summonUnits || []).filter(u => u && u.alive);",
    "  if ((state.map !== 'island' && state.map !== 'highway') || !ISLAND_MASK_ROWS) return;\n  const list = partyUnits.concat(state.summonUnits || []).filter(u => u && u.alive);")
# updateOcclusion (X-ray / shade)
rep("  const on = state.playing && state.openingDone && state.view === 'battle' && (state.map === 'island' || state.map === 'duel_arena');",
    "  const on = state.playing && state.openingDone && state.view === 'battle' && (state.map === 'island' || state.map === 'duel_arena' || state.map === 'highway');")
# duel returnTo restore
rep("  if ((retMap === 'island' || retMap === 'catacomb') && rx != null && rz != null) { opts.restoreX = rx; opts.restoreZ = rz; }",
    "  if ((retMap === 'island' || retMap === 'catacomb' || retMap === 'highway') && rx != null && rz != null) { opts.restoreX = rx; opts.restoreZ = rz; }")
# saveLastPos
rep("  if (state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'boss_island' && state.map !== 'boss_catacomb') return;",
    "  if (state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway' && state.map !== 'boss_island' && state.map !== 'boss_catacomb') return;")
# loadIslandMask snap after load
rep("    if (state.map === 'island' || state.map === 'catacomb' || state.map === 'duel_arena') snapLeaderToWalkable();",
    "    if (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'duel_arena') snapLeaderToWalkable();")
# applyMap loadIslandMask
rep("  if (key === 'island' || key === 'catacomb' || key === 'duel_arena') loadIslandMask(key);",
    "  if (key === 'island' || key === 'catacomb' || key === 'highway' || key === 'duel_arena') loadIslandMask(key);")
# applyMap zoneDef spots (two identical lines after the restore/fromPortal blocks)
c = s.count("  state.zoneDef = (key === 'island' || key === 'catacomb') ? currentZoneDef() : null;")
if c != 2:
    raise SystemExit(f'zoneDef applyMap count={c}')
s = s.replace("  state.zoneDef = (key === 'island' || key === 'catacomb') ? currentZoneDef() : null;",
              "  state.zoneDef = (key === 'island' || key === 'catacomb' || key === 'highway') ? currentZoneDef() : null;")
n += 1
# applyMap restore block condition
rep("  if (karinaUnit && opts.restoreX != null && opts.restoreZ != null && (key === 'island' || key === 'catacomb')) {",
    "  if (karinaUnit && opts.restoreX != null && opts.restoreZ != null && (key === 'island' || key === 'catacomb' || key === 'highway')) {")

# ══════ 8. updateCamera — 관문길은 전체 이미지 정규화(② 지하묘지와 동일 규칙) ══════
rep("    const anchorV = (state.map === 'catacomb') ? BG_ANCHOR_V : BG_ANCHOR_V / rows;   // v5.4: 3×3 은 전체 이미지 정규화",
    "    const anchorV = (state.map === 'catacomb' || state.map === 'highway') ? BG_ANCHOR_V : BG_ANCHOR_V / rows;   // v5.4: 3×3 · v5.6.8: 관문길 2×5 전체 이미지 정규화")
rep("    const anchorV = (state.map === 'catacomb') ? BG_ANCHOR_V : BG_ANCHOR_V / rows;",
    "    const anchorV = (state.map === 'catacomb' || state.map === 'highway') ? BG_ANCHOR_V : BG_ANCHOR_V / rows;")
rep("    if (rows === 2 && state.map !== 'catacomb') {\n      isl.zRow1Min =", "    if (rows === 2 && state.map !== 'catacomb' && state.map !== 'highway') {\n      isl.zRow1Min =")
rep("    const FULLV = (rows > 1 && state.map !== 'catacomb');   // v5.4: ① 4×4 · ② 3×3 = 이미지 전체 세로 정규화",
    "    const FULLV = (rows > 1 && state.map !== 'catacomb');   // v5.4: ① 4×4 · ② 3×3 = 이미지 전체 세로 정규화 · v5.6.8: 관문길 2×5 도 전체(아래 FULLV2)")
rep("    const v0 = FULLV ? Math.max(VB.v0, vMinSafe) : Math.max(VB.v0, vMinSafe);\n    const v1 = FULLV ? Math.min(VB.v1, vMaxSafe) : Math.min(VB.v1, vMaxSafe);",
    "    const v0 = Math.max(VB.v0, vMinSafe);\n    const v1 = Math.min(VB.v1, vMaxSafe);")
# updateCamera per-frame: highway portals + snap
rep("    if (state.map === 'catacomb' || state.map === 'island') updatePortalPos();   // v4.9: ① 섬도 매 프레임 아트 좌표로 포탈 고정\n    if (state.map === 'island' && ISLAND_MASK_ROWS && karinaUnit && state.view === 'battle' && islandMaskBlocked(karinaUnit.x, karinaUnit.z, UNIT_COL_R)) snapLeaderToWalkable();",
    "    if (state.map === 'catacomb' || state.map === 'island') updatePortalPos();   // v4.9: ① 섬도 매 프레임 아트 좌표로 포탈 고정\n    if (state.map === 'highway') updateHighwayPortalPos();   // v5.6.8: 관문길 3대 포탈 월드 좌표 갱신\n    if ((state.map === 'island' || state.map === 'highway') && ISLAND_MASK_ROWS && karinaUnit && state.view === 'battle' && islandMaskBlocked(karinaUnit.x, karinaUnit.z, UNIT_COL_R)) snapLeaderToWalkable();")

# ══════ 9. 구역 판정 — zoneAtWorld / currentZoneDef / zoneDisplayName / syncZoneState / weightedEnemyKind ══════
rep("  if (state.map === 'island') { const v = bgVFromZ(z == null ? 0 : z); return islandZoneAtUV(worldToBgU(x), v == null ? 0.5 : v); }\n  if (state.map === 'catacomb') return catacombZoneAt(x, z == null ? (karinaUnit ? karinaUnit.z : 0) : z);\n  return null;",
    "  if (state.map === 'island') { const v = bgVFromZ(z == null ? 0 : z); return islandZoneAtUV(worldToBgU(x), v == null ? 0.5 : v); }\n  if (state.map === 'catacomb') return catacombZoneAt(x, z == null ? (karinaUnit ? karinaUnit.z : 0) : z);\n  if (state.map === 'highway') { const v = bgVFromZ(z == null ? 0 : z); return highwayZoneAtUV(worldToBgU(x), v == null ? 0.5 : v); }\n  return null;")
rep("function currentZoneDef() {\n  if (state.map === 'catacomb') {",
    "function currentZoneDef() {\n  if (state.map === 'highway') {\n    const x = karinaUnit ? karinaUnit.x : (state.island.xCamMin + (state.island.xCamMax - state.island.xCamMin) * 0.45);\n    const z = karinaUnit ? karinaUnit.z : 0;\n    const v = bgVFromZ(z);\n    return highwayZoneAtUV(worldToBgU(x), v == null ? 0.5 : v);\n  }\n  if (state.map === 'catacomb') {")
rep("  if (state.map === 'catacomb') {\n    const z = state.zoneDef;\n    if (z) return short ? (z.idx + ' ' + z.short) : (z.idx + ' ' + z.name);\n    return short ? (MAP_DEFS.catacomb.idx + ' ' + MAP_DEFS.catacomb.short) : (MAP_DEFS.catacomb.idx + ' ' + MAP_DEFS.catacomb.name);\n  }\n  const z = state.zoneDef || currentZoneDef();",
    "  if (state.map === 'catacomb') {\n    const z = state.zoneDef;\n    if (z) return short ? (z.idx + ' ' + z.short) : (z.idx + ' ' + z.name);\n    return short ? (MAP_DEFS.catacomb.idx + ' ' + MAP_DEFS.catacomb.short) : (MAP_DEFS.catacomb.idx + ' ' + MAP_DEFS.catacomb.name);\n  }\n  if (state.map === 'highway') {\n    const z = state.zoneDef || currentZoneDef();\n    if (z) return short ? z.short : ('관문길 · ' + z.name);\n    return short ? MAP_DEFS.highway.short : MAP_DEFS.highway.name;\n  }\n  const z = state.zoneDef || currentZoneDef();")
rep("  if (state.map === 'island') { const v = bgVFromZ(karinaUnit.z); z = islandZoneAtUV(worldToBgU(karinaUnit.x), v == null ? 0.5 : v); }\n  else if (state.map === 'catacomb') z = catacombZoneAt(karinaUnit.x, karinaUnit.z);",
    "  if (state.map === 'island') { const v = bgVFromZ(karinaUnit.z); z = islandZoneAtUV(worldToBgU(karinaUnit.x), v == null ? 0.5 : v); }\n  else if (state.map === 'catacomb') z = catacombZoneAt(karinaUnit.x, karinaUnit.z);\n  else if (state.map === 'highway') { const v = bgVFromZ(karinaUnit.z); z = highwayZoneAtUV(worldToBgU(karinaUnit.x), v == null ? 0.5 : v); }")
rep("  } else if (state.map === 'catacomb') {\n    const z = zoneAtWorld(karinaUnit ? karinaUnit.x : 0, karinaUnit ? karinaUnit.z : 0) || CATACOMB_ZONES[0];\n    pool = z.pool;\n  }",
    "  } else if (state.map === 'catacomb') {\n    const z = zoneAtWorld(karinaUnit ? karinaUnit.x : 0, karinaUnit ? karinaUnit.z : 0) || CATACOMB_ZONES[0];\n    pool = z.pool;\n  } else if (state.map === 'highway') {\n    const z = zoneAtWorld(karinaUnit ? karinaUnit.x : 0, karinaUnit ? karinaUnit.z : 0) || HIGHWAY_ZONES[0];\n    pool = z.pool;\n  }")

# ══════ 10. 스포너 — campPointOk / buildZoneSpawnPlan / roaming / slots ══════
rep("function campPointOk(x, z, zone) {\n  const isl = state.island;\n  if (state.map === 'island') {",
    "function campPointOk(x, z, zone) {\n  const isl = state.island;\n  if (state.map === 'island' || state.map === 'highway') {")
rep("    { const u0v = worldToBgU(x), v0v = bgVFromZ(z); if (v0v != null && islandInDeckPoly(u0v, v0v)) return false; }   // v5.3: 부두 데크 캠프 금지\n    if (portalPos && Math.hypot(x - portalPos.x, z - portalPos.z) < 1.9) return false;   // 포탈 앞 0마리",
    "    { const u0v = worldToBgU(x), v0v = bgVFromZ(z); if (v0v != null && islandInDeckPoly(u0v, v0v)) return false; }   // v5.3: 부두 데크 캠프 금지\n    if (portalPos && Math.hypot(x - portalPos.x, z - portalPos.z) < 1.9) return false;   // 포탈 앞 0마리\n    if (state.map === 'highway' && hwPortalPos) { for (const hp of hwPortalPos) if (Math.hypot(x - hp.x, z - hp.z) < 2.1) return false; }   // v5.6.8: 관문길 포탈 앞 0마리")
rep("  if (state.map === 'island') {\n    /* v5.3 오픈 필드 — 맵 전체 nav 셀을 거점(Voronoi) 별로 분류해 캠프 후보 추출 (5×5 여유 + shade 0 + 부두/포탈/리더 주변 제외) */",
    "  if (state.map === 'island' || state.map === 'highway') {\n    /* v5.3 오픈 필드 — 맵 전체 nav 셀을 거점(Voronoi) 별로 분류해 캠프 후보 추출 (5×5 여유 + shade 0 + 부두/포탈/리더 주변 제외) · v5.6.8 관문길 동일 */")
rep("        if (islandZoneAtUV(cu, cv).id !== zone.id) continue;\n        if (!navCampCellOk(i, j)) continue;",
    "        if (fieldZoneAtUV(cu, cv).id !== zone.id) continue;\n        if (!navCampCellOk(i, j)) continue;")
rep("        if (portalPos && Math.hypot(cp.x - portalPos.x, cp.z - portalPos.z) < 2.2) continue;\n        if (karinaUnit && Math.hypot(cp.x - karinaUnit.x, cp.z - karinaUnit.z) < 2.4) continue;",
    "        if (portalPos && Math.hypot(cp.x - portalPos.x, cp.z - portalPos.z) < 2.2) continue;\n        if (state.map === 'highway' && hwPortalPos) { let near = false; for (const hp of hwPortalPos) if (Math.hypot(cp.x - hp.x, cp.z - hp.z) < 2.4) { near = true; break; } if (near) continue; }\n        if (karinaUnit && Math.hypot(cp.x - karinaUnit.x, cp.z - karinaUnit.z) < 2.4) continue;")
rep("        if (islandZoneAtUV(worldToBgU(cp.x), bgVFromZ(cp.z) || 0.5).id !== zone.id) continue;",
    "        if (fieldZoneAtUV(worldToBgU(cp.x), bgVFromZ(cp.z) || 0.5).id !== zone.id) continue;")
rep("      if (state.map === 'island' && ISLAND_MASK_ROWS && islandMaskBlocked(px, pz, 0.16)) { const nw = NAV_READY ? navNearestOpenWorld(px, pz) : nearestWalkableWorld(px, pz); px = nw.x; pz = nw.z; }",
    "      if ((state.map === 'island' || state.map === 'highway') && ISLAND_MASK_ROWS && islandMaskBlocked(px, pz, 0.16)) { const nw = NAV_READY ? navNearestOpenWorld(px, pz) : nearestWalkableWorld(px, pz); px = nw.x; pz = nw.z; }")
rep("    if (state.map === 'island' && ISLAND_MASK_ROWS && islandMaskBlocked(nx, nz, 0.16)) continue;",
    "    if ((state.map === 'island' || state.map === 'highway') && ISLAND_MASK_ROWS && islandMaskBlocked(nx, nz, 0.16)) continue;")

# ══════ 11. applyMap — 관문길 입장 배치 ══════
rep("    } else if (key === 'catacomb') {\n      /* v5.5.1 (#5468): 첫 입장 스폰 = ②-1 상층 예배당 회랑(Lv.14~18 안전 입구) — 기존 ②-3 6시 계단 묘역(Lv.24~28)에서 이동 */",
    "    } else if (key === 'highway') {\n      karinaUnit.x = 0; karinaUnit.z = 0;   // v5.6.8: bg 아핀 확정 뒤 아래에서 선착장(P1) 안쪽으로 정확 배치\n    } else if (key === 'catacomb') {\n      /* v5.5.1 (#5468): 첫 입장 스폰 = ②-1 상층 예배당 회랑(Lv.14~18 안전 입구) — 기존 ②-3 6시 계단 묘역(Lv.24~28)에서 이동 */")
rep("  state.zoneDef = (key === 'island' || key === 'catacomb' || key === 'highway') ? currentZoneDef() : null;\n  updateZoneUi(true);\n  updatePortalAndBossUi();\n  state.mmT = 0;\n  updateCamera(0.25, 0.25);   // v4.8: 맵 전환 직후 배경 비율·카메라 경계·z 범위 즉시 반영 (첫 프레임 깜빡임 0)\n  snapCamToLeader();\n  updateCamera(0.25, 0.25);\n  updatePortalPos();",
    "  state.zoneDef = (key === 'island' || key === 'catacomb' || key === 'highway') ? currentZoneDef() : null;\n  updateZoneUi(true);\n  updatePortalAndBossUi();\n  state.mmT = 0;\n  updateCamera(0.25, 0.25);   // v4.8: 맵 전환 직후 배경 비율·카메라 경계·z 범위 즉시 반영 (첫 프레임 깜빡임 0)\n  if (key === 'highway') updateHighwayPortalPos();\n  snapCamToLeader();\n  updateCamera(0.25, 0.25);\n  updatePortalPos();")
rep("  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */\n  if (key === 'duel_arena') { try { duelOnMapApplied(); } catch (e) { try { window.__errors.push('duelApply:' + (e && e.message)); } catch (e2) {} } }",
    "  /* v5.6.8: 관문길 기본 입장 — bg 아핀 확정 뒤 선착장(P1) 안쪽 보행 지점으로 정확 배치 (복원 시 제외) */\n  if (key === 'highway' && karinaUnit && !(opts.restoreX != null && opts.restoreZ != null)) {\n    const hp = highwayPortalWorld('to_island');\n    let tx = hp ? hp.x + 0.78 : (state.island.xCamMin + 0.4), tz = hp ? hp.z : 0;\n    if (ISLAND_MASK_ROWS && (islandMaskValueAt(tx, tz) !== 1 || islandMaskBlocked(tx, tz, UNIT_COL_R))) { const nw = nearestWalkableWorld(tx, tz); tx = nw.x; tz = nw.z; }\n    karinaUnit.x = tx; karinaUnit.z = tz;\n    for (let i = 1; i < partyUnits.length; i++) { const u = partyUnits[i]; if (!u || !u.comp) continue; const p = formationPos(karinaUnit, u.slot); const fp = freePoint(p.x, p.z); u.x = fp.x; u.z = fp.z; u.target = null; u.moving = false; }\n    state.camX = karinaUnit.x; state.camZ = karinaUnit.z; snapCamToLeader(); updateCamera(0.25, 0.25);\n    state.zoneDef = currentZoneDef(); updateZoneUi(true);\n    state.lastHighwayEntry = { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), zone: state.zoneDef ? state.zoneDef.id : null, lvMin: state.zoneDef ? state.zoneDef.lvMin : null, lvMax: state.zoneDef ? state.zoneDef.lvMax : null };\n  }\n  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */\n  if (key === 'duel_arena') { try { duelOnMapApplied(); } catch (e) { try { window.__errors.push('duelApply:' + (e && e.message)); } catch (e2) {} } }")

# ══════ 12. switchMap — 관문길 토스트 ══════
rep("    else if (changed) toast('① 태초의 섬으로 귀환', 'teal');\n    return true;",
    "    else if (changed && key === 'highway') toast('관문길 진입 — Lv.10~15', 'gold');\n    else if (changed) toast('① 태초의 섬으로 귀환', 'teal');\n    return true;")

# ══════ 13. 페이드 전환 · 나룻배 · 포탈 전환 함수 (updateSpawns 앞에 삽입) ══════
TRAVEL = r'''
/* ═════════════ v5.6.8: 독립 존 0.4초 페이드 전환 · 관문길 3대 포탈 · 나룻배 100 루멘 ═════════════
   · fadeZoneSwitch(mid): #zoneFade 를 0.4초에 암전(transition opacity .4s) → mid(실제 맵 전환) → 0.4초 페이드 인
   · 검증용 기록 state.lastFade = { from, to, reason, startedAt, blackAt, swappedAt, inMs, outMs, done, midOk }
   · 갇힘 방지: 관문길→태초의 섬 나룻배는 루멘 100 미만이면 «무료 긴급 회항» 허용 (루멘 차감 0) */
function fadeZoneSwitch(mid, meta) {
  const el = document.getElementById('zoneFade');
  const rec = { from: state.map, to: (meta && meta.to) || null, reason: (meta && meta.reason) || 'zone', startedAt: Date.now(), blackAt: 0, swappedAt: 0, endedAt: 0, inMs: ZONE_FADE_MS, outMs: ZONE_FADE_MS, done: false, midOk: null, err: null };
  state.lastFade = rec; state.fadeActive = true;
  return new Promise(resolve => {
    try { if (el) { el.classList.add('on'); el.setAttribute('aria-hidden', 'false'); } } catch (e) {}
    setTimeout(() => {
      rec.blackAt = Date.now();
      Promise.resolve().then(() => (mid ? mid() : true)).then(ok => { rec.midOk = ok !== false; }).catch(e => { rec.midOk = false; rec.err = String(e && e.message || e); }).then(() => {
        rec.swappedAt = Date.now();
        setTimeout(() => {
          try { if (el) { el.classList.remove('on'); el.setAttribute('aria-hidden', 'true'); } } catch (e) {}
          setTimeout(() => { rec.done = true; state.fadeActive = false; rec.endedAt = Date.now(); resolve({ ok: rec.midOk !== false, fade: rec }); }, ZONE_FADE_MS);
        }, 70);
      });
    }, ZONE_FADE_MS);
  });
}
function travelIslandToHighway() {
  if (state.map !== 'island' || state.fadeActive) return false;
  const have = (save && save.lumen) || 0;
  const free = have < BOAT_FARE;
  if (!free) { save.lumen = have - BOAT_FARE; try { saveNow(); } catch (e) {} }
  state.lastBoat = { at: Date.now(), dir: 'island->highway', fare: free ? 0 : BOAT_FARE, free: free, before: have, after: (save && save.lumen) || 0 };
  toast(free ? ('루멘 부족 (' + have + '/' + BOAT_FARE + ') — 무료 긴급 선편으로 관문길에 오릅니다') : ('나룻배 출항 — ' + BOAT_FARE + ' 루멘 · 관문길로 향합니다'), free ? '' : 'gold');
  state.hwPortalCd = 2.8;
  fadeZoneSwitch(() => switchMap('highway', { force: true, boat: true }), { to: 'highway', reason: 'boat' }).then(() => { try { toast('관문길 선착장 도착 — Lv.10~15', 'teal'); } catch (e) {} });
  return true;
}
function travelHighwayToIsland() {
  if (state.map !== 'highway' || state.fadeActive) return false;
  const have = (save && save.lumen) || 0;
  const free = have < BOAT_FARE;
  if (!free) { save.lumen = have - BOAT_FARE; try { saveNow(); } catch (e) {} }
  state.lastBoat = { at: Date.now(), dir: 'highway->island', fare: free ? 0 : BOAT_FARE, free: free, before: have, after: (save && save.lumen) || 0 };
  toast(free ? ('루멘 부족 (' + have + '/' + BOAT_FARE + ') — 무료 긴급 회항으로 태초의 섬 선착장으로 돌아갑니다') : ('나룻배 출항 — ' + BOAT_FARE + ' 루멘 · 태초의 섬 선착장으로 귀환'), free ? '' : 'gold');
  state.hwPortalCd = 2.8;
  fadeZoneSwitch(() => switchMap('island', { force: true }), { to: 'island', reason: 'boat' }).then(() => { try { toast('① 태초의 섬 선착장 도착', 'teal'); } catch (e) {} });
  return true;
}
function travelHighwayToCatacomb() {
  if (state.map !== 'highway' || state.fadeActive) return false;
  toast('② 잿빛 지하묘지 입구 — 석조 아치문으로 들어갑니다', 'gold');
  state.hwPortalCd = 2.8;
  fadeZoneSwitch(() => switchMap('catacomb', { force: true }), { to: 'catacomb', reason: 'gate' });
  return true;
}
function highwayCitadelNotice() {
  if (state.fadeActive) return null;
  state.hwPortalCd = 3.2;
  const text = '③ 백은의 성채 — 아직 봉인된 관문입니다 (다음 업데이트 개방 예정)';
  state.lastCitadelNotice = { at: Date.now(), text: text, map: state.map, x: karinaUnit ? +karinaUnit.x.toFixed(2) : null, z: karinaUnit ? +karinaUnit.z.toFixed(2) : null };
  toast(text, '');
  return text;
}
function updateHighwayPortalTriggers(dt) {
  if (!karinaUnit || !state.playing || !karinaUnit.alive || state.fadeActive) return null;
  if (state.hwPortalCd > 0) state.hwPortalCd = Math.max(0, state.hwPortalCd - dt);
  if (state.map === 'highway') {
    const HP = hwPortalPos || updateHighwayPortalPos();
    if (!HP || state.hwPortalCd > 0) return null;
    for (const p of HP) {
      if (Math.hypot(karinaUnit.x - p.x, karinaUnit.z - p.z) <= p.r) {
        if (p.id === 'to_island') return travelHighwayToIsland();
        if (p.id === 'to_catacomb') return travelHighwayToCatacomb();
        if (p.id === 'to_citadel') return highwayCitadelNotice();
      }
    }
  } else if (state.map === 'island' && state.hwPortalCd <= 0) {
    const bp = islandBoatPortal();
    if (bp && Math.hypot(karinaUnit.x - bp.x, karinaUnit.z - bp.z) <= bp.r) return travelIslandToHighway();
  }
  return null;
}
'''
rep("function updateSpawns(dt) {\n  if (state._spawnerOff) return;   // v5.5.1 검증용: 자연 스폰 정지",
    TRAVEL + "function updateSpawns(dt) {\n  if (state._spawnerOff) return;   // v5.5.1 검증용: 자연 스폰 정지")

# 포탈 트리거 호출 (noSpawn·보스룸과 무관하게 동작)
rep("  /* ①/②-보스룸: 필드 잡몹 스폰 없음 — 전용 보스만 등장 (v5.0 리스폰 300초/600초 · 스크립트 보스라 noSpawn 무관) */\n  if (state.map === 'boss_island' || state.map === 'boss_catacomb') {",
    "  /* v5.6.8: 관문길 3대 포탈(P1 나룻배·P2 지하묘지·P3 성채 안내) + ① 부두 나룻배 승선 — noSpawn 과 무관하게 동작 */\n  try { updateHighwayPortalTriggers(dt); } catch (e) { if (window.__errors && window.__errors.length < 40) window.__errors.push('hwPortal:' + (e && e.message)); }\n  /* ①/②-보스룸: 필드 잡몹 스폰 없음 — 전용 보스만 등장 (v5.0 리스폰 300초/600초 · 스크립트 보스라 noSpawn 무관) */\n  if (state.map === 'boss_island' || state.map === 'boss_catacomb') {")

# ══════ 14. 월드맵 · 지역 이동 (③ 관문길 = region 3) ══════
rep("  { n: 9, key: 'abyss_sanctum', name: '심연의 성소', short: '심연 성소', x: 0.867, y: 0.161, pos: 'north', open: false, sub: '오픈 예정' },\n];",
    "  { n: 9, key: 'abyss_sanctum', name: '심연의 성소', short: '심연 성소', x: 0.867, y: 0.161, pos: 'north', open: false, sub: '오픈 예정' },\n"
    "  { n: 10, key: 'highway', name: '관문길', short: '관문길', x: 0.198, y: 0.612, pos: 'south', open: true, sub: 'Lv.10~15 · 독립 존 · 나룻배 100 루멘' },\n];")
rep("    { id: 'boss_catacomb', idx: '②-보스룸', name: '모르가스의 왕좌', sub: '해골 군주 모르가스', boss: true },\n  ],\n};",
    "    { id: 'boss_catacomb', idx: '②-보스룸', name: '모르가스의 왕좌', sub: '해골 군주 모르가스', boss: true },\n  ],\n"
    "  3: HIGHWAY_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),\n};")
rep("  if (r.key === 'catacomb') {\n    if (wmFoot) wmFoot.textContent = '② 잿빛 지하묘지 — 아래에서 구역을 선택하세요';\n    return { n, name: r.name, open: true, action: 'zones' };\n  }\n  if (wmFoot) wmFoot.textContent = '① 태초의 섬 — 아래에서 구역을 선택하세요';\n  return { n, name: r.name, open: true, action: 'zones' };",
    "  if (r.key === 'catacomb') {\n    if (wmFoot) wmFoot.textContent = '② 잿빛 지하묘지 — 아래에서 구역을 선택하세요';\n    return { n, name: r.name, open: true, action: 'zones' };\n  }\n  if (wmFoot) wmFoot.textContent = r.name + ' — 아래에서 구역을 선택하세요';\n  return { n, name: r.name, open: true, action: 'zones' };")
rep("  if (wmFoot) wmFoot.textContent = '지역 핀을 눌러 이동하세요 · ① 태초의 섬 · ② 잿빛 지하묘지 → 아래 4구역(①②-1/2/3 + 보스룸) 선택';",
    "  if (wmFoot) wmFoot.textContent = '지역 핀을 눌러 이동하세요 · ① 태초의 섬 · ② 잿빛 지하묘지 · 관문길 → 아래 구역 선택';")
rep("function regionOfZone(zoneId) {\n  if (zoneId === 'boss_island' || ISLAND_ZONE_BY_ID[zoneId]) return 1;\n  return 2;\n}\nfunction currentRegionKey() {\n  const m = state.map;\n  if (m === 'island' || m === 'boss_island') return 1;\n  if (m === 'catacomb' || m === 'boss_catacomb') return 2;\n  return 0;\n}",
    "function regionOfZone(zoneId) {\n  if (zoneId === 'boss_island' || ISLAND_ZONE_BY_ID[zoneId]) return 1;\n  if (HIGHWAY_ZONE_BY_ID[zoneId]) return 3;\n  return 2;\n}\nfunction currentRegionKey() {\n  const m = state.map;\n  if (m === 'island' || m === 'boss_island') return 1;\n  if (m === 'catacomb' || m === 'boss_catacomb') return 2;\n  if (m === 'highway') return 3;\n  return 0;\n}")
rep("function regionEntrancePos(region) {\n  if (region === 1) { const x = worldXFromBgU(ISLAND_SPAWN_PIER_UV[0]); let z = zFromBgV(ISLAND_SPAWN_PIER_UV[1]); if (z == null) z = 0.2; return { x, z }; }",
    "function highwayZoneWorldPos(zoneId) {\n  const zd = HIGHWAY_ZONE_BY_ID[zoneId]; if (!zd) return null;\n  const sp = zd.spawn || zd.anchors[0];\n  const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2;\n  return { x, z };\n}\nfunction regionEntrancePos(region) {\n  if (region === 1) { const x = worldXFromBgU(ISLAND_SPAWN_PIER_UV[0]); let z = zFromBgV(ISLAND_SPAWN_PIER_UV[1]); if (z == null) z = 0.2; return { x, z }; }\n  if (region === 3) { const hp = highwayPortalWorld('to_island'); if (hp) return { x: hp.x + 0.78, z: hp.z }; const x = worldXFromBgU(0.0871); let z = zFromBgV(0.8624); if (z == null) z = 0.2; return { x, z }; }")
rep("  } else if (state.map === 'island') pos = islandZoneWorldPos(zoneId);\n  else if (state.map === 'catacomb') pos = catacombZoneWorldPos(zoneId);",
    "  } else if (state.map === 'island') pos = islandZoneWorldPos(zoneId);\n  else if (state.map === 'catacomb') pos = catacombZoneWorldPos(zoneId);\n  else if (state.map === 'highway') pos = highwayZoneWorldPos(zoneId);")
# teleportScrollWarp — region 3 지원
rep("function teleportScrollWarp(zoneId, label) {\n  const tgtReg = regionOfZone(zoneId);",
    "function teleportRegionLabel(reg) { return reg === 1 ? '① 태초의 섬 부두 입구' : (reg === 3 ? '관문길 선착장 입구' : '② 잿빛 지하묘지 입구'); }\nfunction teleportRegionMap(reg) { return reg === 1 ? 'island' : (reg === 3 ? 'highway' : 'catacomb'); }\nfunction teleportScrollWarp(zoneId, label) {\n  const tgtReg = regionOfZone(zoneId);")
rep("  toast('순간이동 주문서 1장 사용 — ' + (tgtReg === 1 ? '① 태초의 섬 부두 입구' : '② 잿빛 지하묘지 입구') + '로 워프! (남은 ' + save.teleportScrolls + '장)', 'gold');\n  state._teleWarping = true;\n  const targetMap = tgtReg === 1 ? 'island' : 'catacomb';",
    "  toast('순간이동 주문서 1장 사용 — ' + teleportRegionLabel(tgtReg) + '로 워프! (남은 ' + save.teleportScrolls + '장)', 'gold');\n  state._teleWarping = true;\n  const targetMap = teleportRegionMap(tgtReg);")
rep("        toast('도착 — ' + (tgtReg === 1 ? '① 태초의 섬 부두 입구' : '② 잃빛 지하묘지 입구').replace('잃빛', '잿빛') + ' · 월드맵에서 구역을 눌러 자동 이동하세요', 'teal');",
    "        toast('도착 — ' + teleportRegionLabel(tgtReg) + ' · 월드맵에서 구역을 눌러 자동 이동하세요', 'teal');")
rep("function worldMapGoZone(zoneId) {\n  const all = (WORLD_ZONE_CHOICES[1] || []).concat(WORLD_ZONE_CHOICES[2] || []);",
    "function worldMapGoZone(zoneId) {\n  const all = (WORLD_ZONE_CHOICES[1] || []).concat(WORLD_ZONE_CHOICES[2] || [], WORLD_ZONE_CHOICES[3] || []);")
rep("    if (curReg === 0) { if (tgtReg === 1) teleportIslandZone(zoneId); else teleportCatacombZone(zoneId); return true; }",
    "    if (curReg === 0) { if (tgtReg === 1) teleportIslandZone(zoneId); else if (tgtReg === 3) return teleportScrollWarp(zoneId, label).ok !== false; else teleportCatacombZone(zoneId); return true; }")
# 탭 클릭 — 관문길은 나룻배/주문서 경유 (무료 직접 전환 방지)
rep("mapTabs.forEach(b => b.addEventListener('click', () => {\n  if (!state.playing || state.view !== 'battle') return;\n  if (b.dataset.map === state.map) return;\n  switchMap(b.dataset.map);\n  unlockAudio();\n}));",
    "mapTabs.forEach(b => b.addEventListener('click', () => {\n  if (!state.playing || state.view !== 'battle') return;\n  if (b.dataset.map === state.map) return;\n  unlockAudio();\n  if (b.dataset.map === 'highway' && state.map === 'island') { travelIslandToHighway(); return; }   // v5.6.8: 나룻배 100 루멘 · 0.4초 페이드\n  if (b.dataset.map === 'highway' && state.map === 'catacomb') { teleportScrollWarp('hw_plaza', '관문길 원형 광장'); return; }\n  if (state.map === 'highway' && b.dataset.map === 'island') { travelHighwayToIsland(); return; }\n  if (state.map === 'highway' && b.dataset.map === 'catacomb') { teleportScrollWarp('catacomb1', '②-1 상층 예배당 회랑'); return; }\n  switchMap(b.dataset.map);\n}));")
# restoreLastPosition — highway 포함
rep("  if (lm === 'catacomb' || lm === 'boss_island' || lm === 'boss_catacomb') {",
    "  if (lm === 'catacomb' || lm === 'highway' || lm === 'boss_island' || lm === 'boss_catacomb') {")

# ══════ 15. 미니맵 — 관문길 단일 이미지 + 포탈 마커 ══════
rep("  if (state.map === 'island') {\n    /* v5.3: ① 태초의 섬 4×4 오픈 월드 미니맵 — 880×495 전용 이미지 1장 (세계수·강·두 다리·유적·성문·오크 야영지 선명) */\n    const im = tiles[0]; if (im && im.complete && im.naturalWidth) ctx.drawImage(im, 0, 0, W, H);\n  } else if (state.map === 'catacomb') {",
    "  if (state.map === 'island' || state.map === 'highway') {\n    /* v5.3: ① 태초의 섬 4×4 오픈 월드 미니맵 — 880×495 전용 이미지 1장 · v5.6.8 관문길 2×5 도 동일 */\n    const im = tiles[0]; if (im && im.complete && im.naturalWidth) ctx.drawImage(im, 0, 0, W, H);\n  } else if (state.map === 'catacomb') {")
rep("  const kk = Math.max(0.62, H / (state.map === 'island' ? 372 : 124));   // v5.3: 4×4 미니맵 캔버스 높이(248)에 맞춰 마커 크기 유지",
    "  const kk = Math.max(0.62, H / ((state.map === 'island' || state.map === 'highway') ? 372 : 124));   // v5.3: 4×4 미니맵 캔버스 높이(248)에 맞춰 마커 크기 유지")
rep("  if ((state.map === 'island' || state.map === 'catacomb') && portalPos) {\n    ctx.beginPath(); ctx.arc(mx(portalPos.x), mz(portalPos.z), 6.4 * kk + 1.4, 0, Math.PI * 2);\n    ctx.fillStyle = '#ffb347'; ctx.fill();\n    ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(40,12,4,.95)'; ctx.stroke();\n  }",
    "  if ((state.map === 'island' || state.map === 'catacomb') && portalPos) {\n    ctx.beginPath(); ctx.arc(mx(portalPos.x), mz(portalPos.z), 6.4 * kk + 1.4, 0, Math.PI * 2);\n    ctx.fillStyle = '#ffb347'; ctx.fill();\n    ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(40,12,4,.95)'; ctx.stroke();\n  }\n  /* v5.6.8: 관문길 3대 포탈 마커 (P1 나룻배 · P2 지하묘지 · P3 성채) */\n  if (state.map === 'highway' && hwPortalPos) {\n    for (const hp of hwPortalPos) {\n      ctx.beginPath(); ctx.arc(mx(hp.x), mz(hp.z), 5.6 * kk + 1.2, 0, Math.PI * 2);\n      ctx.fillStyle = hp.id === 'to_island' ? '#6dffd0' : (hp.id === 'to_catacomb' ? '#ffb347' : '#c9c0ff'); ctx.fill();\n      ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(20,12,4,.95)'; ctx.stroke();\n    }\n  }")
# 미니맵 클릭 이동은 마스크 기반 — highway 포함 여부 확인용 (island 전용 아님)
rep("  if (state.map === 'island') {\n    ctx.strokeStyle = 'rgba(255,225,150,.16)'; ctx.setLineDash([3, 6]); ctx.lineWidth = 1;",
    "  if (state.map === 'highway') {\n    ctx.strokeStyle = 'rgba(255,225,150,.12)'; ctx.setLineDash([3, 6]); ctx.lineWidth = 1;\n    for (let i = 1; i < 5; i++) { ctx.beginPath(); ctx.moveTo(W * i / 5, 0); ctx.lineTo(W * i / 5, H); ctx.stroke(); }\n    ctx.beginPath(); ctx.moveTo(0, H / 2); ctx.lineTo(W, H / 2); ctx.stroke();\n    ctx.setLineDash([]);\n  }\n  if (state.map === 'island') {\n    ctx.strokeStyle = 'rgba(255,225,150,.16)'; ctx.setLineDash([3, 6]); ctx.lineWidth = 1;")

# ══════ 16. alive 셰이더 — 관문길 자산 세트 추가 (타일 마스크 규약 동일) ══════
rep("function aliveLoadTex(gl, url, cb) {",
    "const ALIVE_SRC = {\n"
    "  island:  { base: 'assets/island_alive_base.webp',              mask: 'assets/island_alive_mask.png',          flow: 'assets/island_alive_flow.png',          ref: [1344, 756] },\n"
    "  highway: { base: 'assets/maps/highway_v2/highway_alive_base.webp', mask: 'assets/maps/highway_v2/alive_mask.png', flow: 'assets/maps/highway_v2/water_flow_mask.png', ref: [1344, 756] },\n"
    "};\n"
    "function aliveLoadTex(gl, url, cb) {")
rep("    let need = 3, failed = false;\n    const done = function (err, key, tex) {\n      if (failed) return;\n      if (err) { failed = true; A.error = String(err && err.message || err); A.on = false; return; }\n      A.tex[key] = tex; need--;\n      if (need === 0) { A.ready = true; }\n    };\n    aliveLoadTex(gl, 'assets/island_alive_base.webp', function (e, t) { done(e, 'base', t); });\n    aliveLoadTex(gl, 'assets/island_alive_mask.png', function (e, t) { done(e, 'mask', t); });\n    aliveLoadTex(gl, 'assets/island_alive_flow.png', function (e, t) { done(e, 'flow', t); });\n    return true;",
    "    /* v5.6.8: 맵별 텍스처 세트 — island ① + highway 관문길 (동일 채널 규약: R 수관·G 잔디·B 물·A 물내부 / R fx·G fy·B 폭포·A 바다) */\n"
    "    A.sets = {}; A.setPending = {}; A.setErr = {};\n"
    "    A.loadSet = function (mk) {\n"
    "      if (A.sets[mk] || A.setPending[mk]) return;\n"
    "      const S = ALIVE_SRC[mk] || ALIVE_SRC.island;\n"
    "      A.setPending[mk] = true;\n"
    "      const tx = {}; let need = 3, failed = false;\n"
    "      const done = function (err, key, tex) {\n"
    "        if (failed) return;\n"
    "        if (err) { failed = true; A.setErr[mk] = String(err && err.message || err); A.setPending[mk] = false; return; }\n"
    "        tx[key] = tex; need--;\n"
    "        if (need === 0) { A.sets[mk] = tx; A.setPending[mk] = false; if (mk === 'island') { A.tex = tx; A.ready = true; } }\n"
    "      };\n"
    "      aliveLoadTex(gl, S.base, function (e, t) { done(e, 'base', t); });\n"
    "      aliveLoadTex(gl, S.mask, function (e, t) { done(e, 'mask', t); });\n"
    "      aliveLoadTex(gl, S.flow, function (e, t) { done(e, 'flow', t); });\n"
    "    };\n"
    "    A.loadSet('island'); A.loadSet('highway');\n"
    "    return true;")
rep("function aliveBind(gl, A, w, h, bx, by, bgW, bgH, t) {\n  gl.useProgram(A.prog);\n  gl.bindBuffer(gl.ARRAY_BUFFER, A.buf);\n  gl.enableVertexAttribArray(A.loc.aPos);\n  gl.vertexAttribPointer(A.loc.aPos, 2, gl.FLOAT, false, 0, 0);\n  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, A.tex.base); gl.uniform1i(A.loc.uBase, 0);\n  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, A.tex.mask); gl.uniform1i(A.loc.uMask, 1);\n  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, A.tex.flow); gl.uniform1i(A.loc.uFlow, 2);",
    "function aliveBind(gl, A, w, h, bx, by, bgW, bgH, t, texSet) {\n  const TS = texSet || A.tex;\n  gl.useProgram(A.prog);\n  gl.bindBuffer(gl.ARRAY_BUFFER, A.buf);\n  gl.enableVertexAttribArray(A.loc.aPos);\n  gl.vertexAttribPointer(A.loc.aPos, 2, gl.FLOAT, false, 0, 0);\n  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, TS.base); gl.uniform1i(A.loc.uBase, 0);\n  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, TS.mask); gl.uniform1i(A.loc.uMask, 1);\n  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, TS.flow); gl.uniform1i(A.loc.uFlow, 2);")
rep("function islandAliveDraw(t, bg) {\n  const A = ISLAND_ALIVE; if (!A.gl || !A.ready || !A.prog) return;\n  const cv = document.getElementById('islandAlive'), lv = document.getElementById('islandLeaves');",
    "function islandAliveDraw(t, bg) {\n  const A = ISLAND_ALIVE; if (!A.gl || !A.ready || !A.prog) return;\n  const TS = (A.sets && A.sets[state.map]) || null;   // v5.6.8: 맵별 텍스처 세트 (island / highway)\n  if (!TS) return;\n  const cv = document.getElementById('islandAlive'), lv = document.getElementById('islandLeaves');")
rep("  const gl = A.gl;\n  aliveBind(gl, A, w, h, bg.bx, bg.by, bg.bgW, bg.bgH, t);\n  /* 2D 잎사귀 파티클 — 6초 주기 루프(페이드 인/아웃) */",
    "  const gl = A.gl;\n  aliveBind(gl, A, w, h, bg.bx, bg.by, bg.bgW, bg.bgH, t, TS);\n  /* 2D 잎사귀 파티클 — 6초 주기 루프(페이드 인/아웃) */")
rep("  const active = !!(A.on && A.ready && state.playing && state.view === 'battle' && state.map === 'island' && bg && bg.bgW > 0 && bg.bgH > 0);",
    "  const mapOk = (state.map === 'island' || state.map === 'highway');\n  const active = !!(A.on && A.ready && mapOk && A.sets && A.sets[state.map] && state.playing && state.view === 'battle' && bg && bg.bgW > 0 && bg.bgH > 0);")
rep("function aliveProbe(uvs, tSec) {\n  const A = ISLAND_ALIVE; if (!A.gl || !A.ready || !A.prog) return null;",
    "function aliveProbe(uvs, tSec, mapKey) {\n  const A = ISLAND_ALIVE; if (!A.gl || !A.ready || !A.prog) return null;\n  const mk = mapKey || (state.map === 'highway' ? 'highway' : 'island');\n  const TS = (A.sets && A.sets[mk]) || A.tex;")
rep("    aliveBind(A.gl, A, w, h, 0, 0, innerWidth, innerHeight, tSec);",
    "    aliveBind(A.gl, A, w, h, 0, 0, innerWidth, innerHeight, tSec, TS);")

# aliveInfo API — 관문길 포함
rep("tex: { base: !!AL.tex.base, mask: !!AL.tex.mask, flow: !!AL.tex.flow },\n      dpr: AL.dpr, frames: AL.frames, lastMs: AL.lastMs, leaves: AL.leaves.length,",
    "tex: (() => { const T = (AL.sets && AL.sets[state.map]) || AL.tex || {}; return { base: !!T.base, mask: !!T.mask, flow: !!T.flow }; })(),\n      sets: Object.keys(AL.sets || {}), texMap: state.map, texIsland: !!(AL.sets && AL.sets.island && AL.sets.island.base), texHighway: !!(AL.sets && AL.sets.highway && AL.sets.highway.base),\n      dpr: AL.dpr, frames: AL.frames, lastMs: AL.lastMs, leaves: AL.leaves.length,")
rep("      active: !!(AL.on && AL.ready && state.playing && state.view === 'battle' && state.map === 'island'),\n      map: state.map, view: state.view, bg: (state.island && state.island.bg) ? { bx: state.island.bg.bx, by: state.island.bg.by, bgW: state.island.bg.bgW, bgH: state.island.bg.bgH, map: state.island.bg.map } : null,\n      files: ['assets/island_alive_base.webp', 'assets/island_alive_mask.png', 'assets/island_alive_flow.png'] }; };",
    "      active: !!(AL.on && AL.ready && (state.map === 'island' || state.map === 'highway') && AL.sets && AL.sets[state.map] && state.playing && state.view === 'battle'),\n      map: state.map, view: state.view, bg: (state.island && state.island.bg) ? { bx: state.island.bg.bx, by: state.island.bg.by, bgW: state.island.bg.bgW, bgH: state.island.bg.bgH, map: state.island.bg.map } : null,\n      files: state.map === 'highway' ? ['assets/maps/highway_v2/highway_alive_base.webp', 'assets/maps/highway_v2/alive_mask.png', 'assets/maps/highway_v2/water_flow_mask.png'] : ['assets/island_alive_base.webp', 'assets/island_alive_mask.png', 'assets/island_alive_flow.png'] }; };")

# ══════ 17. v5.6.8 검증 API ══════
V568 = r'''
  /* ═══ v5.6.8 검증 API — 관문길 독립 존 · 3대 포탈 · 0.4초 페이드 · 나룻배 100 루멘 · 월드맵 · alive 셰이더 · 초상화 ═══ */
  A.v568 = () => {
    const emojiCount = (t) => ((t || '').match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu) || []).length;
    const bgTiles = Array.from(document.querySelectorAll('#bgTiles .bg-tile.stream')).map(e => ({ tile: e.dataset.tile, has: !!e.style.backgroundImage, op: e.style.opacity }));
    const hp = hwPortalPos ? hwPortalPos.map(p => ({ id: p.id, x: +p.x.toFixed(2), z: +p.z.toFixed(2), r: p.r, uv: [p.u, p.v] })) : null;
    const f = state.lastFade || null;
    return {
      version: 'v5.6.8', title: document.title,
      badge: (document.querySelector('.hud-chip .hud-badge') || {}).textContent || null,
      kicker: (Array.from(document.querySelectorAll('.sheet-kicker')).map(e => e.textContent || '').find(t => /v\d\.\d/.test(t)) || null),
      vw: innerWidth, vh: innerHeight,
      errN: (window.__errors || []).length, errs: (window.__errors || []).slice(-8), loopErrN: state.loopErrN || 0,
      emojiBody: emojiCount(document.body.innerText || ''),
      saveKeys: (() => { try { return Object.keys(localStorage); } catch (e) { return []; } })(),
      map: state.map, zone: state.zoneDef ? { id: state.zoneDef.id, name: state.zoneDef.name, lvMin: state.zoneDef.lvMin, lvMax: state.zoneDef.lvMax } : null,
      hudMap: (hudMapEl || {}).textContent || null, mmLabel: (mmLabelName || {}).textContent || null,
      mapTabs: mapTabs.map(b => ({ key: b.dataset.map, on: b.classList.contains('on'), text: b.textContent.trim(), w: +b.getBoundingClientRect().width.toFixed(1) })),
      bgMap: bgEl ? bgEl.dataset.map : null, bgTiles: bgTiles, tileStream: { cur: tileStream.cur, resident: tileStream.slots.size, wanted: tileStream.wanted.slice(), loads: tileStream.loads, errors: tileStream.errors },
      mask: { map: maskMapKey, state: islandMaskState, w: MASK_W, h: MASK_H, loaded: !!ISLAND_MASK_ROWS, shade: !!ISLAND_SHADE_ROWS, navReady: NAV_READY, navW: NAV_W, navH: NAV_H },
      bg: state.island.bg ? { bgW: state.island.bg.bgW, bgH: state.island.bg.bgH, anchorV: state.island.bg.anchorV, xMin: state.island.bg.xWalkMin, xMax: state.island.bg.xWalkMax, zMin: state.island.bg.zMin, zMax: state.island.bg.zMax } : null,
      leader: karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2) } : null,
      portalPos: hp, hwPortalCd: +(state.hwPortalCd || 0).toFixed(2),
      fade: f ? { from: f.from, to: f.to, reason: f.reason, inMs: f.inMs, outMs: f.outMs, done: f.done, midOk: f.midOk, dur: f.endedAt ? (f.endedAt - f.startedAt) : null } : null,
      fadeNow: !!state.fadeActive, fadeClass: (document.getElementById('zoneFade') || { className: '' }).className,
      boat: state.lastBoat || null, citadel: state.lastCitadelNotice || null,
      lumen: save ? save.lumen : null, scrolls: save ? (save.teleportScrolls || 0) : null, scrollPrice: TELEPORT_SCROLL_PRICE,
      highwayEntry: state.lastHighwayEntry || null,
      zones: HIGHWAY_ZONES.map(z => ({ id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax, spawn: z.spawn, pool: Object.keys(z.pool) })),
      enemies: enemies.filter(e => !e.dying).map(e => ({ kind: e.kind, lv: e.enemyLvl, x: +e.x.toFixed(2), z: +e.z.toFixed(2), mask: ISLAND_MASK_ROWS ? islandMaskValueAt(e.x, e.z) : null })),
      spawner: { map: spawner.map, zoneId: spawner.zoneId, camps: spawner.camps.length, slots: spawner.slots.length },
      worldMap: { regions: WORLD_REGIONS.map(r => ({ n: r.n, key: r.key, name: r.name, open: r.open })), highwayZones: (WORLD_ZONE_CHOICES[3] || []).map(c => c.id + ':' + c.name), regionNow: currentRegionKey() },
      teleport: A.teleportInfo ? A.teleportInfo() : null,
      portraits: { karina: (() => { const im = new Image(); im.src = 'assets/portraits/karina.webp'; return 'assets/portraits/karina.webp'; })(), morgana: 'assets/portraits/morgana.webp' },
    };
  };
  A.debugFadeState = () => ({ active: !!state.fadeActive, class: (document.getElementById('zoneFade') || { className: '' }).className, opacity: (() => { const e = document.getElementById('zoneFade'); return e ? getComputedStyle(e).opacity : null; })(), last: state.lastFade || null });
  A.debugHighwayPortal = (id) => { const HP = hwPortalPos || updateHighwayPortalPos(); const p = HP && HP.find(x => x.id === id); if (!p || !karinaUnit) return null; karinaUnit.x = p.x; karinaUnit.z = p.z; state.camX = p.x; state.camZ = p.z; return { id: p.id, x: +p.x.toFixed(2), z: +p.z.toFixed(2) }; };
  A.debugMoveLeaderTo = (u, v) => { updateCamera(0.25, 0.25); const x = worldXFromBgU(u); let z = zFromBgV(v); if (z == null) z = 0; if (!karinaUnit) return null; karinaUnit.x = x; karinaUnit.z = z; state.camX = x; state.camZ = z; snapCamToLeader(); return { u, v, x: +x.toFixed(2), z: +z.toFixed(2), mask: ISLAND_MASK_ROWS ? islandMaskValueAt(x, z) : null }; };
  A.debugSetLumen = (v2) => { if (!save) return null; save.lumen = Math.max(0, Math.floor(Number(v2) || 0)); try { saveNow(); } catch (e) {} return save.lumen; };
  A.debugZoneAt = (u, v2) => { const z = highwayZoneAtUV(Number(u), Number(v2)); return { id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax }; };
  A.debugAliveProbe = (uvs, tSec, mapKey) => aliveProbe(uvs, tSec, mapKey);
  A.debugHighwayTravel = (dir) => { if (dir === 'to_island') return travelHighwayToIsland(); if (dir === 'to_catacomb') return travelHighwayToCatacomb(); if (dir === 'to_citadel') return highwayCitadelNotice(); if (dir === 'to_highway') return travelIslandToHighway(); return null; };
  A.debugZoneFadeDone = () => new Promise(res => { const t0 = Date.now(); const tick = () => { if (!state.fadeActive && (!state.lastFade || state.lastFade.done)) return res(state.lastFade || null); if (Date.now() - t0 > 6000) return res(state.lastFade || null); setTimeout(tick, 80); }; tick(); });
  A.worldMapGoZone = (zoneId) => worldMapGoZone(zoneId);
  A.debugOpenWorldMap = () => { const ok = openWorldMap(); return ok; };
  A.debugCloseWorldMap = () => { closeWorldMap(); return true; };
  A.debugWorldMapPins = () => ({ pins: Array.from(document.querySelectorAll('#wmPins .wm-pin')).map(e => ({ region: e.dataset.wmRegion, cls: e.className, text: e.textContent.trim(), x: +e.getBoundingClientRect().x.toFixed(1), y: +e.getBoundingClientRect().y.toFixed(1), w: +e.getBoundingClientRect().width.toFixed(1), h: +e.getBoundingClientRect().height.toFixed(1) })), zonePanel: Array.from(document.querySelectorAll('#wmZonePanel button')).map(e => ({ id: e.dataset.wmZone, text: e.textContent.trim() })), foot: (wmFoot || {}).textContent || null });
  A.debugSelectWorldRegion = (n) => worldMapSelectRegion(n);
  A.debugClickWorldZone = (zoneId) => { const btns = Array.from(document.querySelectorAll('#wmZonePanel button')); return worldMapGoZone(zoneId); };
  A.debugZoneFadeSwitch = (to) => fadeZoneSwitch(() => switchMap(to, { force: true }), { to, reason: 'debug' });
'''
rep("  /* ═══ v5.6.7 검증 API — 29종 3D 초상화 통일 · 동료 로스터 5~6열 카드 그리드 ═══ */\n  A.v567 = () => {",
    V568 + "  /* ═══ v5.6.7 검증 API — 29종 3D 초상화 통일 · 동료 로스터 5~6열 카드 그리드 ═══ */\n  A.v567 = () => {")

io.open(P, 'w', encoding='utf-8').write(s)
print('PATCH OK edits=%d bytes %d -> %d' % (n, len(orig), len(s)))
