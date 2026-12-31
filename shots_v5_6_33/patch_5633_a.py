#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.33 통합 패치 A — ② 장비·강화석 던전 5맵 · ④ 루멘 4~5층 정품 맨손 4종 3D · 🧱 island_v2 shade 클램프."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'index.html')
s = open(SRC, encoding='utf-8').read()
if 'v5.6.33 통합 모듈 A' in s:
    raise SystemExit('already patched A')


def rep(name, old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:160]!r}')
    s = s.replace(old, new)


# ════════════════════════════════════════════════════════════════════════
# 1) 🧱 steering — island_v2 shade_occl[walkable==0] = 0 클램프 (ver 5633 캐시버스터)
# ════════════════════════════════════════════════════════════════════════
rep('island ver 5633',
    "  island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5631', w: 4224, h: 2376 },",
    "  island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5633', w: 4224, h: 2376 },   /* v5.6.33: shade_occl[walkable==0]=0 클램프 — 6맵 불변식 walk=0 ∩ shade>8 == 0px */")

# ════════════════════════════════════════════════════════════════════════
# 2) 스크립트 로드 + CONT 병합 (장비·강화석 던전)
# ════════════════════════════════════════════════════════════════════════
rep('script gear',
    '<script src="assets/jiu3d_lumen_dungeon_v5632.js?v=5632"></script>',
    '<script src="assets/jiu3d_lumen_dungeon_v5632.js?v=5632"></script>\n<script src="assets/jiu3d_gear_dungeon_v5633.js?v=5633"></script>')
rep('CONT merge gear',
    "/* v5.6.32 통합 모듈 B: 💎 루멘 던전 1~5층 (6×6 미궁) — JIU_LUMEN 데이터를 대륙 정본 CONT 에 런타임 병합 (정본 파일 무수정) */\n(function () { try { const L = window.JIU_LUMEN; if (!L) return; CONT.maps = CONT.maps || {}; CONT.fog = CONT.fog || {};\n  for (const k of L.keys) { if (CONT.keys.indexOf(k) < 0) CONT.keys.push(k); if (!CONT.maps[k]) CONT.maps[k] = L.maps[k]; if (L.fog && L.fog[k] != null) CONT.fog[k] = L.fog[k]; }\n} catch (e) {} })();\n",
    "/* v5.6.32 통합 모듈 B: 💎 루멘 던전 1~5층 (6×6 미궁) — JIU_LUMEN 데이터를 대륙 정본 CONT 에 런타임 병합 (정본 파일 무수정) */\n(function () { try { const L = window.JIU_LUMEN; if (!L) return; CONT.maps = CONT.maps || {}; CONT.fog = CONT.fog || {};\n  for (const k of L.keys) { if (CONT.keys.indexOf(k) < 0) CONT.keys.push(k); if (!CONT.maps[k]) CONT.maps[k] = L.maps[k]; if (L.fog && L.fog[k] != null) CONT.fog[k] = L.fog[k]; }\n} catch (e) {} })();\n"
    "/* v5.6.33 통합 모듈 A: ⚒ 장비·강화석(주문서) 던전 1~5층 (6×6 미궁 · 실제 원화 5장) — JIU_GEAR 데이터를 CONT 에 런타임 병합 */\n"
    "(function () { try { const G = window.JIU_GEAR; if (!G) return; CONT.maps = CONT.maps || {}; CONT.fog = CONT.fog || {};\n"
    "  for (const k of G.keys) { if (CONT.keys.indexOf(k) < 0) CONT.keys.push(k); if (!CONT.maps[k]) CONT.maps[k] = G.maps[k]; if (G.fog && G.fog[k] != null) CONT.fog[k] = G.fog[k]; }\n"
    "} catch (e) {} })();\n"
    "/* v5.6.33 통합 모듈 A: 💎 루멘 4~5층 — 임시 대체 몹(cursed_knight·ogre·lycan 등) → 정품 Tripo H3.5 맨손 4종(GL) 교체 · 5층 최종 보스 황금 바포메트 */\n"
    "(function () { try {\n"
    "  const m4 = CONT.maps.lumen_f4, m5 = CONT.maps.lumen_f5; if (!m4 || !m5) return;\n"
    "  const p4 = { minotaur: 380, lich: 300, abyssal_ogre_king: 30 };\n"
    "  const p5 = { minotaur: 220, lich: 280, abyssal_ogre_king: 60 };\n"
    "  if (m4.zones && m4.zones[0]) m4.zones[0].pool = p4;\n"
    "  if (m5.zones && m5.zones[0]) m5.zones[0].pool = p5;\n"
    "  m5.bosses = [{ kind: 'golden_baphomet', name: '황금 바포메트', role: 'dungeon_boss', zone: 'lumen_f5', u: 0.17113, v: 0.83333 }];\n"
    "} catch (e) {} })();\n")

# ════════════════════════════════════════════════════════════════════════
# 3) CONT_ZONES 확장
# ════════════════════════════════════════════════════════════════════════
rep('CONT_ZONES gear',
    "const LUMEN_ZONES = {}; for (const _lk of LUMEN_FLOOR_KEYS) { const _lz = contZonesOf(_lk); CONT_ZONES[_lk] = _lz; LUMEN_ZONES[_lk] = _lz; }\nconst CONT_ZONE_BY_ID = {}; const CONT_ZONE_MAP = {};",
    "const LUMEN_ZONES = {}; for (const _lk of LUMEN_FLOOR_KEYS) { const _lz = contZonesOf(_lk); CONT_ZONES[_lk] = _lz; LUMEN_ZONES[_lk] = _lz; }\n"
    "/* v5.6.33 통합 모듈 A: ⚒ 장비·강화석 던전 1~5층 존 (층당 1존) */\n"
    "const GEAR_FLOOR_KEYS = ['gear_f1', 'gear_f2', 'gear_f3', 'gear_f4', 'gear_f5'];\n"
    "const GEAR_ZONES = {}; for (const _gk of GEAR_FLOOR_KEYS) { const _gz = contZonesOf(_gk); CONT_ZONES[_gk] = _gz; GEAR_ZONES[_gk] = _gz; }\n"
    "const CONT_ZONE_BY_ID = {}; const CONT_ZONE_MAP = {};")

# ════════════════════════════════════════════════════════════════════════
# 4) MAP_DIMS · MAP_V_BOUNDS · MAP_Z_MAX/MIN
# ════════════════════════════════════════════════════════════════════════
rep('MAP_DIMS gear',
    "  lumen_f1:      { W: 14784, H: 8316,  SPAN: 36, tiles: 36,  cols: 6,  rows: 6 }, lumen_f2: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f3: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f4: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f5: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 },   // v5.6.32: 💎 루멘 던전 1~5층 6×6 미궁\n};",
    "  lumen_f1:      { W: 14784, H: 8316,  SPAN: 36, tiles: 36,  cols: 6,  rows: 6 }, lumen_f2: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f3: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f4: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, lumen_f5: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 },   // v5.6.32: 💎 루멘 던전 1~5층 6×6 미궁\n"
    "  gear_f1:       { W: 14784, H: 8316,  SPAN: 36, tiles: 36,  cols: 6,  rows: 6 }, gear_f2: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, gear_f3: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, gear_f4: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, gear_f5: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 },   // v5.6.33: ⚒ 장비·강화석 던전 1~5층 6×6 미궁\n};")
rep('MAP_V_BOUNDS gear',
    "  lumen_f1: { v0: 0.012, v1: 0.985 }, lumen_f2: { v0: 0.012, v1: 0.985 }, lumen_f3: { v0: 0.012, v1: 0.985 }, lumen_f4: { v0: 0.012, v1: 0.985 }, lumen_f5: { v0: 0.012, v1: 0.985 },\n};",
    "  lumen_f1: { v0: 0.012, v1: 0.985 }, lumen_f2: { v0: 0.012, v1: 0.985 }, lumen_f3: { v0: 0.012, v1: 0.985 }, lumen_f4: { v0: 0.012, v1: 0.985 }, lumen_f5: { v0: 0.012, v1: 0.985 },\n"
    "  gear_f1: { v0: 0.012, v1: 0.985 }, gear_f2: { v0: 0.012, v1: 0.985 }, gear_f3: { v0: 0.012, v1: 0.985 }, gear_f4: { v0: 0.012, v1: 0.985 }, gear_f5: { v0: 0.012, v1: 0.985 },\n};")
rep('MAP_Z_MAX gear',
    "lumen_f1: 22.0, lumen_f2: 22.0, lumen_f3: 22.0, lumen_f4: 22.0, lumen_f5: 22.0 };",
    "lumen_f1: 22.0, lumen_f2: 22.0, lumen_f3: 22.0, lumen_f4: 22.0, lumen_f5: 22.0, gear_f1: 22.0, gear_f2: 22.0, gear_f3: 22.0, gear_f4: 22.0, gear_f5: 22.0 };")
rep('MAP_Z_MIN gear',
    "lumen_f1: -1.0, lumen_f2: -1.0, lumen_f3: -1.0, lumen_f4: -1.0, lumen_f5: -1.0 };",
    "lumen_f1: -1.0, lumen_f2: -1.0, lumen_f3: -1.0, lumen_f4: -1.0, lumen_f5: -1.0, gear_f1: -1.0, gear_f2: -1.0, gear_f3: -1.0, gear_f4: -1.0, gear_f5: -1.0 };")

# ════════════════════════════════════════════════════════════════════════
# 5) MAP_DEFS — 루멘 4~5층 교체 + 장비·강화석 던전 5맵
# ════════════════════════════════════════════════════════════════════════
rep('MAP_DEFS lumen_f4 models/pool',
    "    models: ['cursed_knight', 'tomb_warden', 'crystal_sprite', 'briar_golem'],\n    mmFilter: 'sepia(0.12) saturate(1.12) brightness(0.96) contrast(1.08)',\n    mmTint: null,\n    pool: { cursed_knight: 260, tomb_warden: 220, crystal_sprite: 200, briar_golem: 140 },",
    "    models: ['minotaur', 'lich', 'abyssal_ogre_king'],   /* v5.6.33: 정품 맨손 3D 교체 */\n    mmFilter: 'sepia(0.12) saturate(1.12) brightness(0.96) contrast(1.08)',\n    mmTint: null,\n    pool: { minotaur: 380, lich: 300, abyssal_ogre_king: 30 },")
rep('MAP_DEFS lumen_f5 models/pool',
    "    models: ['ogre', 'lycan', 'werewolf', 'tomb_warden'],\n    mmFilter: 'saturate(0.88) brightness(0.92) contrast(1.10) hue-rotate(250deg)',\n    mmTint: null,\n    pool: { ogre: 240, lycan: 220, werewolf: 200, tomb_warden: 160 },",
    "    models: ['minotaur', 'lich', 'abyssal_ogre_king', 'golden_baphomet'],   /* v5.6.33: 정품 맨손 3D 교체 + 5층 최종 보스 */\n    mmFilter: 'saturate(0.88) brightness(0.92) contrast(1.10) hue-rotate(250deg)',\n    mmTint: null,\n    pool: { minotaur: 220, lich: 280, abyssal_ogre_king: 60 },")

gear_defs = []
gdef_src = {
    1: ('무기고 석실', '무기고 석실', "['dwarf_raider', 'imp_blacksmith', 'silverweb_spinner']", "{ dwarf_raider: 420, imp_blacksmith: 320, silverweb_spinner: 180 }", 'saturate(1.04) brightness(1.0) contrast(1.04)'),
    2: ('청금 대장간', '청금 대장간', "['lizardman_spearman', 'mist_fae', 'imp_blacksmith', 'crystal_sprite']", "{ lizardman_spearman: 420, mist_fae: 220, imp_blacksmith: 200, crystal_sprite: 160 }", 'saturate(1.02) brightness(0.98) contrast(1.06) hue-rotate(190deg)'),
    3: ('핏빛 연단실', '핏빛 연단실', "['abyssal_troll', 'briar_golem', 'crystal_sprite', 'cursed_knight']", "{ abyssal_troll: 420, briar_golem: 240, crystal_sprite: 200, cursed_knight: 40 }", 'sepia(0.14) saturate(1.16) brightness(0.94) contrast(1.08) hue-rotate(-18deg)'),
    4: ('흑요석 모루 전당', '흑요석 전당', "['abyssal_troll', 'briar_golem', 'crystal_sprite', 'lizardman_spearman', 'cursed_knight']", "{ abyssal_troll: 360, briar_golem: 280, crystal_sprite: 200, lizardman_spearman: 160, cursed_knight: 40 }", 'saturate(0.92) brightness(0.90) contrast(1.10) sepia(0.10)'),
    5: ('성광 신기 금고', '성광 신기 금고', "['abyssal_troll', 'briar_golem', 'crystal_sprite', 'mist_fae', 'cursed_knight']", "{ abyssal_troll: 320, briar_golem: 260, crystal_sprite: 220, mist_fae: 180, cursed_knight: 40 }", 'saturate(1.0) brightness(0.95) contrast(1.08) hue-rotate(258deg)'),
}
for n in (1, 2, 3, 4, 5):
    title, short, models, pool, mmf = gdef_src[n]
    gear_defs.append(
        "  /* v5.6.33 통합 모듈 A ⚒ 장비·강화석(주문서) 던전 %d층 (%s) — 일일 1시간 / 00:00 KST 충전 */\n"
        "  gear_f%d: {\n"
        "    key: 'gear_f%d', idx: '%d층', name: '장비·강화석 던전 %d · %s', short: '%s',\n"
        "    tiles: (() => { const t = []; for (let r = 0; r < 6; r++) for (let c = 0; c < 6; c++) t.push('assets/maps/gear_f%d/tile_r' + r + '_c' + c + '.webp'); return t; })(),\n"
        "    mmSrc: 'assets/maps/gear_f%d/minimap.jpg',\n"
        "    models: %s,\n"
        "    mmFilter: '%s',\n"
        "    mmTint: null,\n"
        "    pool: %s,\n"
        "    zones: GEAR_ZONES['gear_f%d'],\n"
        "    boss: null,\n"
        "  },\n" % (n, title, n, n, n, n, title, short, n, n, models, mmf, pool, n))
rep('MAP_DEFS gear',
    "  boss_island: {\n    key: 'boss_island', idx: '①-보스룸', name: '태초의 거석 제단', short: '거석 제단',",
    ''.join(gear_defs) + "  boss_island: {\n    key: 'boss_island', idx: '①-보스룸', name: '태초의 거석 제단', short: '거석 제단',")

# ════════════════════════════════════════════════════════════════════════
# 6) MOODS — 장비·강화석 5층
# ════════════════════════════════════════════════════════════════════════
rep('MOODS gear',
    "  /* v5.6.21 대륙 6맵 신규 무드 */",
    "  /* v5.6.33 ⚒ 장비·강화석 던전 1~5층 무드 — 철·청동 → 사파이어·화염 → 크림슨 강철 → 흑요석·금빛 → 성광 보라·금 */\n"
    "  gear_f1: { hemiSky: 0xd8d4c4, hemiGround: 0x1e1c18, hemiInt: 0.50, keyCol: 0xf2ead8, keyInt: 1.0, rimCol: 0xd9a84a, rimInt: 1.08,\n    warmCol: 0xffbf5a, warmBase: 0.70, warm2Col: 0xffe0a0, warm2Base: 0.30, motesCol: 0xe8dcc0, motesOp: 0.60, exposure: 1.0, shade: 0.78 },\n"
    "  gear_f2: { hemiSky: 0xb9d4f0, hemiGround: 0x101824, hemiInt: 0.50, keyCol: 0xdcecff, keyInt: 1.0, rimCol: 0x4a9cff, rimInt: 1.16,\n    warmCol: 0xff7a3c, warmBase: 0.74, warm2Col: 0x7ac4ff, warm2Base: 0.32, motesCol: 0xbcdcff, motesOp: 0.62, exposure: 1.0, shade: 0.78 },\n"
    "  gear_f3: { hemiSky: 0xffb0a0, hemiGround: 0x22080a, hemiInt: 0.48, keyCol: 0xffd0c0, keyInt: 0.98, rimCol: 0xff4a3c, rimInt: 1.28,\n    warmCol: 0xff5a3c, warmBase: 0.82, warm2Col: 0xffb07a, warm2Base: 0.38, motesCol: 0xffb8a8, motesOp: 0.68, exposure: 0.98, shade: 0.82 },\n"
    "  gear_f4: { hemiSky: 0xe8c890, hemiGround: 0x14120c, hemiInt: 0.48, keyCol: 0xffe8c0, keyInt: 0.96, rimCol: 0xffb02a, rimInt: 1.24,\n    warmCol: 0xffa030, warmBase: 0.80, warm2Col: 0xffd67a, warm2Base: 0.36, motesCol: 0xffd9a0, motesOp: 0.66, exposure: 0.98, shade: 0.82 },\n"
    "  gear_f5: { hemiSky: 0xc8b0ff, hemiGround: 0x141026, hemiInt: 0.48, keyCol: 0xe6dcff, keyInt: 0.96, rimCol: 0xb68cff, rimInt: 1.30,\n    warmCol: 0xffd06a, warmBase: 0.72, warm2Col: 0xd8b0ff, warm2Base: 0.34, motesCol: 0xe0d0ff, motesOp: 0.68, exposure: 0.98, shade: 0.82 },\n"
    "  /* v5.6.21 대륙 6맵 신규 무드 */")

# ════════════════════════════════════════════════════════════════════════
# 7) MASK_SRC · TILE_MAPS · MM_IMGS · NAV_*
# ════════════════════════════════════════════════════════════════════════
rep('MASK_SRC gear',
    "lumen_f5: { dir: 'assets/maps/lumen_f5/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 },   // v5.6.32: 💎 루멘 던전 1~5층 (6×6)\n};",
    "lumen_f5: { dir: 'assets/maps/lumen_f5/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 },   // v5.6.32: 💎 루멘 던전 1~5층 (6×6)\n"
    "  gear_f1: { dir: 'assets/maps/gear_f1/', meta: 'mask_meta.json', ver: '5633', w: 5376, h: 3024 }, gear_f2: { dir: 'assets/maps/gear_f2/', meta: 'mask_meta.json', ver: '5633', w: 5376, h: 3024 }, gear_f3: { dir: 'assets/maps/gear_f3/', meta: 'mask_meta.json', ver: '5633', w: 5376, h: 3024 }, gear_f4: { dir: 'assets/maps/gear_f4/', meta: 'mask_meta.json', ver: '5633', w: 5376, h: 3024 }, gear_f5: { dir: 'assets/maps/gear_f5/', meta: 'mask_meta.json', ver: '5633', w: 5376, h: 3024 },   // v5.6.33: ⚒ 장비·강화석 던전 1~5층 (6×6)\n};")
rep('TILE_MAPS gear',
    "lumen_f5: { base: 'assets/maps/lumen_f5/', cols: 6, rows: 6, fallback: 'assets/maps/lumen_f5/minimap.jpg' },   // v5.6.32 루멘 던전\n};",
    "lumen_f5: { base: 'assets/maps/lumen_f5/', cols: 6, rows: 6, fallback: 'assets/maps/lumen_f5/minimap.jpg' },   // v5.6.32 루멘 던전\n"
    "  gear_f1: { base: 'assets/maps/gear_f1/', cols: 6, rows: 6, fallback: 'assets/maps/gear_f1/minimap.jpg' }, gear_f2: { base: 'assets/maps/gear_f2/', cols: 6, rows: 6, fallback: 'assets/maps/gear_f2/minimap.jpg' }, gear_f3: { base: 'assets/maps/gear_f3/', cols: 6, rows: 6, fallback: 'assets/maps/gear_f3/minimap.jpg' }, gear_f4: { base: 'assets/maps/gear_f4/', cols: 6, rows: 6, fallback: 'assets/maps/gear_f4/minimap.jpg' }, gear_f5: { base: 'assets/maps/gear_f5/', cols: 6, rows: 6, fallback: 'assets/maps/gear_f5/minimap.jpg' },   // v5.6.33 ⚒ 장비·강화석 던전\n};")
rep('MM_IMGS gear',
    "lumen_f1: { tiles: [] }, lumen_f2: { tiles: [] }, lumen_f3: { tiles: [] }, lumen_f4: { tiles: [] }, lumen_f5: { tiles: [] } };",
    "lumen_f1: { tiles: [] }, lumen_f2: { tiles: [] }, lumen_f3: { tiles: [] }, lumen_f4: { tiles: [] }, lumen_f5: { tiles: [] }, gear_f1: { tiles: [] }, gear_f2: { tiles: [] }, gear_f3: { tiles: [] }, gear_f4: { tiles: [] }, gear_f5: { tiles: [] } };")
rep('NAV_DS gear', "lumen_f1: 12, lumen_f2: 12, lumen_f3: 12, lumen_f4: 12, lumen_f5: 12 };",
    "lumen_f1: 12, lumen_f2: 12, lumen_f3: 12, lumen_f4: 12, lumen_f5: 12, gear_f1: 12, gear_f2: 12, gear_f3: 12, gear_f4: 12, gear_f5: 12 };")
rep('NAV_CLEAR gear', "lumen_f1: 10, lumen_f2: 10, lumen_f3: 10, lumen_f4: 10, lumen_f5: 10 };",
    "lumen_f1: 10, lumen_f2: 10, lumen_f3: 10, lumen_f4: 10, lumen_f5: 10, gear_f1: 10, gear_f2: 10, gear_f3: 10, gear_f4: 10, gear_f5: 10 };")
rep('NAV_CLEAR_H gear', "lumen_f1: 8, lumen_f2: 8, lumen_f3: 8, lumen_f4: 8, lumen_f5: 8 };",
    "lumen_f1: 8, lumen_f2: 8, lumen_f3: 8, lumen_f4: 8, lumen_f5: 8, gear_f1: 8, gear_f2: 8, gear_f3: 8, gear_f4: 8, gear_f5: 8 };")
rep('NAV_CLEAR_V gear', "lumen_f1: 2, lumen_f2: 2, lumen_f3: 2, lumen_f4: 2, lumen_f5: 2 };",
    "lumen_f1: 2, lumen_f2: 2, lumen_f3: 2, lumen_f4: 2, lumen_f5: 2, gear_f1: 2, gear_f2: 2, gear_f3: 2, gear_f4: 2, gear_f5: 2 };")

# ════════════════════════════════════════════════════════════════════════
# 8) zoneShortOf · deathRespawn · switchMap 토스트
# ════════════════════════════════════════════════════════════════════════
rep('zoneShortOf gear',
    "  for (const _lk of LUMEN_FLOOR_KEYS) for (const z of (LUMEN_ZONES[_lk] || [])) if (z.id === zoneId) return z.short || z.name;   /* v5.6.32 루멘 던전 */\n  return null;",
    "  for (const _lk of LUMEN_FLOOR_KEYS) for (const z of (LUMEN_ZONES[_lk] || [])) if (z.id === zoneId) return z.short || z.name;   /* v5.6.32 루멘 던전 */\n"
    "  for (const _gk of GEAR_FLOOR_KEYS) for (const z of (GEAR_ZONES[_gk] || [])) if (z.id === zoneId) return z.short || z.name;   /* v5.6.33 장비·강화석 던전 */\n  return null;")
rep('deathRespawn gear',
    "  if (mapKey.indexOf('lumen_') === 0) { const t = CONT.deathRespawn.silver_citadel; return { zoneId: t.zone, map: 'silver_citadel', name: t.name, u: t.u, v: t.v }; }   /* v5.6.32: 던전 사망 → ③ 백은 마을 귀환 */",
    "  if (mapKey.indexOf('lumen_') === 0 || mapKey.indexOf('gear_') === 0) { const t = CONT.deathRespawn.silver_citadel; return { zoneId: t.zone, map: 'silver_citadel', name: t.name, u: t.u, v: t.v }; }   /* v5.6.32/33: 던전 사망 → ③ 백은 마을 귀환 */")
rep('switchMap toast gear',
    "    else if (changed && key.indexOf('lumen_') === 0) { const _LM = CONT.maps[key] || {}; toast('💎 ' + (_LM.name || key) + ' 진입 — 남은 이용 시간 ' + v5632DungeonFmt(v5632DungeonLeftSec()), 'gold'); }",
    "    else if (changed && key.indexOf('lumen_') === 0) { const _LM = CONT.maps[key] || {}; toast('💎 ' + (_LM.name || key) + ' 진입 — 남은 이용 시간 ' + v5632DungeonFmt(v5632DungeonLeftSec()), 'gold'); }\n"
    "    else if (changed && key.indexOf('gear_') === 0) { const _GM = CONT.maps[key] || {}; toast('⚒ ' + (_GM.name || key) + ' 진입 — 남은 이용 시간 ' + ((typeof v5633GearDungeonLeftSec === 'function') ? v5633DungeonFmt(v5633GearDungeonLeftSec()) : '60:00'), 'gold'); }")

# ════════════════════════════════════════════════════════════════════════
# 9) 정품 맨손 4종 3D 등록 — MODELS · MODEL_KEYS · RIGGED_KEYS · MOTION_CLASS · MONSTER_DROPS · ENEMY_DEFS
# ════════════════════════════════════════════════════════════════════════
rep('MODELS f45 4',
    "  abyssal_troll:      { key: 'abyssal_troll',      label: '심연 트롤',       short: '심연 트롤',  sex: 'm', grade: 'monster', cm: 230, base: 1.4375, nativeH: 0.980, halfW: 0.307, rigged: true, eager: false, url: 'assets/abyssal_troll_h35_opt.glb',      bytes: 1173708, tris: 18714 },",
    "  abyssal_troll:      { key: 'abyssal_troll',      label: '심연 트롤',       short: '심연 트롤',  sex: 'm', grade: 'monster', cm: 230, base: 1.4375, nativeH: 0.980, halfW: 0.307, rigged: true, eager: false, url: 'assets/abyssal_troll_h35_opt.glb',      bytes: 1173708, tris: 18714 },\n"
    "  /* v5.6.33 ⚒ 루멘 4~5층 정품 맨손 4종 — Tripo H3.5 20k + Mixamo 65본 (0 크레딧 추가 · 원본 무손실 복사) */\n"
    "  minotaur:           { key: 'minotaur',           label: '미노타우로스',   short: '미노타우로스', sex: 'm', grade: 'monster', cm: 220, base: 1.375,  nativeH: 0.982, halfW: 0.323, rigged: true, eager: false, url: 'assets/minotaur_h35_opt.glb',           bytes: 1303864, tris: 19704 },\n"
    "  abyssal_ogre_king:  { key: 'abyssal_ogre_king',  label: '심연 오우거 약탈왕', short: '약탈왕', sex: 'm', grade: 'monster', cm: 260, base: 1.625, nativeH: 0.981, halfW: 0.389, rigged: true, eager: false, url: 'assets/abyssal_ogre_king_h35_opt.glb', bytes: 1090024, tris: 19806 },\n"
    "  lich:               { key: 'lich',               label: '리치',           short: '리치',       sex: 'm', grade: 'monster', cm: 210, base: 1.3125, nativeH: 0.982, halfW: 0.322, rigged: true, eager: false, url: 'assets/lich_h35_opt.glb',               bytes: 1209016, tris: 19800 },\n"
    "  golden_baphomet:    { key: 'golden_baphomet',    label: '황금 바포메트',  short: '황금 바포메트', sex: 'm', grade: 'monster', cm: 260, base: 1.625, nativeH: 0.956, halfW: 0.490, rigged: true, eager: false, url: 'assets/golden_baphomet_h35_opt.glb',    bytes: 1193568, tris: 19378 },")
rep('MODEL_KEYS f45',
    "'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll'];   // v5.6.32: 루멘 1~3층 맨손 4종",
    "'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll', 'minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet'];   // v5.6.32: 루멘 1~3층 맨손 4종 · v5.6.33: 루멘 4~5층 정품 4종")
rep('RIGGED_KEYS f45',
    "'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll'];   // v5.6.32: 루멘 맨손 4종 (65본) · v5.6.26: 셀레네",
    "'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll', 'minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet'];   // v5.6.32: 루멘 맨손 4종 (65본) · v5.6.33: 루멘 4~5층 정품 4종 (65본) · v5.6.26: 셀레네")
rep('MOTION_CLASS f45',
    "dwarf_raider: 'beast', imp_blacksmith: 'beast', lizardman_spearman: 'beast', abyssal_troll: 'beast',",
    "dwarf_raider: 'beast', imp_blacksmith: 'beast', lizardman_spearman: 'beast', abyssal_troll: 'beast', minotaur: 'beast', abyssal_ogre_king: 'boss', lich: 'mage', golden_baphomet: 'boss',")
rep('MONSTER_DROPS f45',
    "  abyssal_troll: {\"gearPct\": 3.2, \"scrollPct\": 1.4, \"stonePct\": 1.2, \"redPotionPct\": 5.0, \"bluePotionPct\": 2.8, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},",
    "  abyssal_troll: {\"gearPct\": 3.2, \"scrollPct\": 1.4, \"stonePct\": 1.2, \"redPotionPct\": 5.0, \"bluePotionPct\": 2.8, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},\n"
    "  minotaur: {\"gearPct\": 4.2, \"scrollPct\": 2.2, \"stonePct\": 2.0, \"redPotionPct\": 5.4, \"bluePotionPct\": 3.0, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},\n"
    "  lich: {\"gearPct\": 4.4, \"scrollPct\": 2.4, \"stonePct\": 2.2, \"redPotionPct\": 5.4, \"bluePotionPct\": 3.2, \"guaranteed\": {\"gear\": 0, \"scroll\": 0, \"stone\": 0}, \"extra\": {\"gearPct\": 0, \"scrollPct\": 0}, \"rarityTable\": \"fieldLate\"},\n"
    "  abyssal_ogre_king: {\"gearPct\": 0, \"scrollPct\": 0, \"stonePct\": 0, \"redPotionPct\": 0, \"bluePotionPct\": 0, \"guaranteed\": {\"gear\": 2, \"scroll\": 3, \"stone\": 2}, \"extra\": {\"gearPct\": 50, \"scrollPct\": 0}, \"rarityTable\": \"elite\", \"fixedPotions\": {\"red\": 3, \"blue\": 2}},\n"
    "  golden_baphomet: {\"gearPct\": 0, \"scrollPct\": 0, \"stonePct\": 0, \"redPotionPct\": 0, \"bluePotionPct\": 0, \"guaranteed\": {\"gear\": 3, \"scroll\": 4, \"stone\": 4}, \"extra\": {\"gearPct\": 60, \"scrollPct\": 0}, \"rarityTable\": \"boss\", \"fixedPotions\": {\"red\": 4, \"blue\": 3}},")
rep('ENEMY_DEFS f45',
    "  abyssal_troll: { name: '심연 트롤', model: 'abyssal_troll', race: 'giant', lv: 43, levelRule: 'max_zone_min', hp: 3700, atk: 46, exp: 438, lumen: 262, speed: 0.66, cd: 2.0, aggro: 5.6, range: 0.84, scale: 1.0, passive: false, dot: '#9fdcb4', dotR: 8.6, tint: [0.95, 1.0, 0.97], emissive: 0x0a2018, emInt: 0.06, rim: { top: 0xa8f0c8, bottom: 0x144a34, strength: 0.36, power: 2.3 }, aura: 0x8fe0b8, drops: MONSTER_DROPS.abyssal_troll },",
    "  abyssal_troll: { name: '심연 트롤', model: 'abyssal_troll', race: 'giant', lv: 43, levelRule: 'max_zone_min', hp: 3700, atk: 46, exp: 438, lumen: 262, speed: 0.66, cd: 2.0, aggro: 5.6, range: 0.84, scale: 1.0, passive: false, dot: '#9fdcb4', dotR: 8.6, tint: [0.95, 1.0, 0.97], emissive: 0x0a2018, emInt: 0.06, rim: { top: 0xa8f0c8, bottom: 0x144a34, strength: 0.36, power: 2.3 }, aura: 0x8fe0b8, drops: MONSTER_DROPS.abyssal_troll },\n"
    "  /* v5.6.33 ⚒ 루멘 4~5층 정품 맨손 4종 — Tripo H3.5 65본 3D (5층 몹 미노타우로스·리치 · 5층 정예 네임드 심연 오우거 약탈왕 · 5층 최종 보스 황금 바포메트) */\n"
    "  minotaur: { name: '미노타우로스', model: 'minotaur', race: 'beast', lv: 52, levelRule: 'max_zone_min', hp: 5200, atk: 56, exp: 600, lumen: 360, speed: 0.72, cd: 1.9, aggro: 5.8, range: 0.9, scale: 1.0, passive: false, dot: '#ffb04d', dotR: 8.4, tint: [1.0, 0.96, 0.92], emissive: 0x221204, emInt: 0.05, rim: { top: 0xffc46a, bottom: 0x4a2a0a, strength: 0.32, power: 2.4 }, aura: 0xffb04d, drops: MONSTER_DROPS.minotaur },\n"
    "  lich: { name: '리치', model: 'lich', race: 'undead', lv: 55, levelRule: 'max_zone_min', hp: 4800, atk: 64, exp: 640, lumen: 390, speed: 0.70, cd: 1.75, aggro: 5.8, range: 0.95, scale: 1.0, passive: false, dot: '#7ff0a8', dotR: 8.8, tint: [0.96, 1.0, 0.94], emissive: 0x08200e, emInt: 0.07, rim: { top: 0x8ff0b0, bottom: 0x0e4a2a, strength: 0.36, power: 2.4 }, aura: 0x6fe098, drops: MONSTER_DROPS.lich },\n"
    "  abyssal_ogre_king: { name: '심연 오우거 약탈왕', model: 'abyssal_ogre_king', race: 'giant', lv: 58, levelRule: 'max_zone_min', hp: 14000, atk: 92, exp: 1500, lumen: 900, speed: 0.60, cd: 2.2, aggro: 6.4, range: 0.95, scale: 1.35, elite: true, midBoss: true, passive: false, dot: '#ff7a5a', dotR: 9.6, tint: [1.0, 0.94, 0.92], emissive: 0x2a0c08, emInt: 0.07, rim: { top: 0xff9a6a, bottom: 0x4a140a, strength: 0.42, power: 2.3 }, aura: 0xff7a4d, drops: MONSTER_DROPS.abyssal_ogre_king },\n"
    "  golden_baphomet: { name: '황금 바포메트', model: 'golden_baphomet', race: 'demon', lv: 60, levelRule: 'boss_level', hp: 42000, atk: 124, exp: 5000, lumen: 2600, speed: 0.56, cd: 2.2, aggro: 10.5, range: 1.15, scale: 1.60, boss: true, legend: true, passive: false, dot: '#ffd25a', dotR: 10.4, tint: [1.0, 0.96, 0.9], emissive: 0x2a1a04, emInt: 0.08, rim: { top: 0xffe08a, bottom: 0x6a3a0a, strength: 0.48, power: 2.3 }, aura: 0xffd25a, drops: MONSTER_DROPS.golden_baphomet },")

# ════════════════════════════════════════════════════════════════════════
# 10) 모듈 마커
# ════════════════════════════════════════════════════════════════════════
rep('module marker A',
    "/* ═════════════ v5.6.32 통합 모듈 B 끝 ═════════════ */\n\n/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */",
    "/* ═════════════ v5.6.32 통합 모듈 B 끝 ═════════════ */\n/* ═════════════ v5.6.33 통합 모듈 A (⚒ 장비·강화석 던전 5맵 · 🗿 루멘 4~5층 정품 4종 3D · 🧱 island_v2 shade 클램프) 끝 ═════════════ */\n\n/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */")

open(SRC, 'w', encoding='utf-8').write(s)
print('patch A OK — bytes', len(s.encode('utf-8')))
