#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 patch 1 — 버전/캐시버스팅 · 5640 마스크 ver · 🌨️ 백야의 설원 신규 필드 등록 (index.html)"""
import re, sys, shutil, os
P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = open(P, encoding='utf-8').read()
orig = s
log = []

def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, f'[{tag}] expected {cnt} got {n}: {old[:120]!r}'
    s = s.replace(old, new)
    log.append(f'{tag}: ok x{cnt}')

# ── 1) 버전 표기 ─────────────────────────────────────────────
rep('<title>《JIU ONLINE》 3D · v5.6.39 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.40 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.39</span>', '<span class="hud-badge">3D · v5.6.40</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.39</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.40</div>', 1, 'kicker')
rep("'《JIU ONLINE》 3D · v5.6.39 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.39 · ' + label)", "'《JIU ONLINE》 3D · v5.6.40 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.40 · ' + label)", 1, 'titlejs')

# ── 2) CSS — 백야의 설원 배경/폴백 + 맵탭 ────────────────────
old = '#bg[data-map="spider_b2"] #bgFallback{display:block;background-image:url("assets/maps/spider_b2/minimap.jpg");filter:saturate(1.02) brightness(0.95)}\n'
assert s.count(old) == 1
new = old + ('/* v5.6.40 🌨️ 백야의 설원 (15×15 · 225타일 신규 필드) — 타일 스트리밍 + 미니맵 폴백 */\n'
             '#bg[data-map="winter_field"]{background:#0a1220}\n'
             '#bg[data-map="winter_field"] #bgTiles{display:block}\n'
             '#bg[data-map="winter_field"] .bg-tile:not(.stream){display:none}\n'
             '#bg[data-map="winter_field"] #bgFallback{display:block;background-image:url("assets/maps/winter_field_15x15/minimap.jpg");background-size:100% 100%;filter:saturate(.98) brightness(.96)}\n')
s = s.replace(old, new); log.append('css-winter: ok')

old = '.map-tab.on[data-map="fairy_forest"]{background:linear-gradient(180deg,#1c4230,#0d2318);color:#dcffe9;border-color:rgba(110,235,170,.74);box-shadow:inset 0 0 0 1px rgba(110,235,170,.30)}\n'
assert s.count(old) == 1
new = old + '.map-tab.on[data-map="winter_field"]{background:linear-gradient(180deg,#1f3550,#0e1b2c);color:#e6f2ff;border-color:rgba(143,200,255,.74);box-shadow:inset 0 0 0 1px rgba(143,200,255,.30)}\n'
s = s.replace(old, new); log.append('css-winter-tab: ok')

old = '    <button type="button" class="map-tab" data-map="fairy_forest" role="tab" aria-selected="false"><i>④</i><span class="mt-full">요정의 안개숲</span><span class="mt-short">안개숲</span></button>\n'
assert s.count(old) == 1
new = old + '    <button type="button" class="map-tab" data-map="winter_field" role="tab" aria-selected="false"><i>4.5</i><span class="mt-full">백야의 설원</span><span class="mt-short">백야 설원</span></button>\n'
s = s.replace(old, new); log.append('html-winter-tab: ok')

# ── 3) script 태그 ───────────────────────────────────────────
rep('<script src="assets/jiu3d_lumen_dungeon_v5632.js?v=5632"></script>', '<script src="assets/jiu3d_lumen_dungeon_v5632.js?v=5640"></script>', 1, 'script-lumen')
rep('<script src="assets/jiu3d_gear_dungeon_v5633.js?v=5633"></script>', '<script src="assets/jiu3d_gear_dungeon_v5633.js?v=5640"></script>', 1, 'script-gear')
old = '<script src="assets/jiu3d_spider_dungeon_v5639.js?v=5639"></script>\n<script src="assets/jiu3d_continent_v5621.js?v=5639"></script>'
assert s.count(old) == 1
new = ('<script src="assets/jiu3d_spider_dungeon_v5639.js?v=5640"></script>\n'
       '<!-- v5.6.40: 🌨️ 백야의 설원 15×15 신규 필드 통합 데이터 (0 크레딧) -->\n'
       '<script src="assets/jiu3d_winter_field_v5640.js?v=5640"></script>\n'
       '<script src="assets/jiu3d_continent_v5621.js?v=5640"></script>')
s = s.replace(old, new); log.append('script-winter: ok')

rep('<script src="assets/env_alive_module_v1.js?v=5639"></script>',
    '<script src="assets/env_alive_module_v1.js?v=5640"></script>\n<!-- v5.6.40: 🧠 AUTO AI 15종 완전체 독립 모듈 (0 크레딧 · focus/free · 7′ 자가학습 히트맵) + 🌨️ 백야의 설원 반전 스토리 메타 -->\n'
    '<script src="assets/auto_ai_15/jiu3d_auto_ai_15.js?v=5640"></script>\n<script src="assets/jiu3d_winter_story_v5640.js?v=5640"></script>', 1, 'script-env-ai-story')

# ── 4) MAP_DIMS / V_BOUNDS / Z ───────────────────────────────
old = '  spider_b1: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 }, spider_b2: { W: 14784, H: 8316, SPAN: 36, tiles: 36, cols: 6, rows: 6 },'
assert s.count(old) == 1
i = s.index(old); j = s.index('\n', i)
newline = s[i:j] + '\n  winter_field: { W: 36960, H: 20790, SPAN: 90, tiles: 225, cols: 15, rows: 15 },   // v5.6.40: 🌨️ 백야의 설원 15×15 신규 필드 (B안 빙결 호수·원형 제단 광장 · 225타일 · 2911 360° 림·바위 개방 마스크)'
s = s[:i] + newline + s[j:]; log.append('MAP_DIMS: ok')

old = '  spider_b1: { v0: 0.012, v1: 0.985 }, spider_b2: { v0: 0.012, v1: 0.985 },'
assert s.count(old) == 1
i = s.index(old); j = s.index('\n', i)
s = s[:j] + '\n  winter_field: { v0: 0.012, v1: 0.985 },   // v5.6.40: 🌨️ 백야의 설원 15×15' + s[j:]; log.append('MAP_V_BOUNDS: ok')

rep('spider_b1: 22.0, spider_b2: 22.0 };\nconst MAP_Z_MIN', 'spider_b1: 22.0, spider_b2: 22.0, winter_field: 22.0 };\nconst MAP_Z_MIN', 1, 'MAP_Z_MAX')
rep('spider_b1: -1.0, spider_b2: -1.0 };\nlet WORLD_Z_MIN', 'spider_b1: -1.0, spider_b2: -1.0, winter_field: -1.0 };\nlet WORLD_Z_MIN', 1, 'MAP_Z_MIN')

# ── 5) CONT 병합 IIFE (JIU_WINTER) ───────────────────────────
old = ('(function () { try { const SP = window.JIU_SPIDER; if (!SP) return; CONT.maps = CONT.maps || {}; CONT.fog = CONT.fog || {};\n'
       '  for (const k of SP.keys) { if (CONT.keys.indexOf(k) < 0) CONT.keys.push(k); if (!CONT.maps[k]) CONT.maps[k] = SP.maps[k]; if (SP.fog && SP.fog[k] != null) CONT.fog[k] = SP.fog[k]; }\n'
       '} catch (e) {} })();\n')
assert s.count(old) == 1
new = old + ('/* v5.6.40 통합 모듈: 🌨️ 백야의 설원 15×15 신규 필드 — JIU_WINTER 데이터를 대륙 정본 CONT 에 런타임 병합 + ④ 안개숲 북단 to_winter_field 포탈 신설 (정본 파일 무수정) */\n'
             '(function () { try { const WN = window.JIU_WINTER; if (!WN) return; CONT.maps = CONT.maps || {}; CONT.fog = CONT.fog || {};\n'
             '  for (const k of WN.keys) { if (CONT.keys.indexOf(k) < 0) CONT.keys.push(k); if (!CONT.maps[k]) CONT.maps[k] = WN.maps[k]; if (WN.fog && WN.fog[k] != null) CONT.fog[k] = WN.fog[k]; }\n'
             '  const NB = WN.neighbor || {};\n'
             '  if (NB.map && NB.portal) { const F = CONT.maps[NB.map]; if (F) { F.portals = F.portals || []; if (!F.portals.some(p => p.id === NB.portal.id)) F.portals.push(NB.portal); } }\n'
             '  window.__JIU_CONT_OVERLAY_5640__ = { winter: !!(CONT.maps.winter_field), fairyToWinter: !!(CONT.maps.fairy_forest && (CONT.maps.fairy_forest.portals || []).some(p => p.id === "to_winter_field")), at: Date.now() };\n'
             '} catch (e) { try { (window.__errors = window.__errors || []).push("cont5640:" + (e && e.message)); } catch (e2) {} } })();\n')
s = s.replace(old, new); log.append('CONT merge: ok')

# ── 6) ZONES / CONT_ZONES ────────────────────────────────────
old = ('const FAIRY_FOREST_ZONES = contZonesOf(\'fairy_forest\');\n'
       'const FAIRY_FOREST_ZONE_BY_ID = {};\n'
       'FAIRY_FOREST_ZONES.forEach(z => { FAIRY_FOREST_ZONE_BY_ID[z.id] = z; });\n')
assert s.count(old) == 1
new = old + ('/* v5.6.40: 🌨️ 백야의 설원 15×15 — 5구역 (전환 길 입구→중단→빙결 호수 남측→제단 광장 링→빙결 호수 아레나) Lv.46~58 */\n'
             "const WINTER_FIELD_ZONES = contZonesOf('winter_field');\n"
             'const WINTER_FIELD_ZONE_BY_ID = {};\n'
             'WINTER_FIELD_ZONES.forEach(z => { WINTER_FIELD_ZONE_BY_ID[z.id] = z; });\n')
s = s.replace(old, new); log.append('WINTER zones: ok')

rep('const CONT_ZONES = { island: ISLAND_ZONES, bridge: BRIDGE_ZONES, highway: HIGHWAY_ZONES, silver_citadel: CITADEL_ZONES, cherry_path: CHERRY_PATH_ZONES, fairy_forest: FAIRY_FOREST_ZONES };',
    'const CONT_ZONES = { island: ISLAND_ZONES, bridge: BRIDGE_ZONES, highway: HIGHWAY_ZONES, silver_citadel: CITADEL_ZONES, cherry_path: CHERRY_PATH_ZONES, fairy_forest: FAIRY_FOREST_ZONES, winter_field: WINTER_FIELD_ZONES };', 1, 'CONT_ZONES')

# ── 7) MAP_DEFS ──────────────────────────────────────────────
old = '  /* v5.6.32 💎 루멘 던전 1층 (찬란한 황금 회랑) — 일일 1시간 / 00:00 KST 충전 */\n  lumen_f1: {\n'
assert s.count(old) == 1
new = ('  /* v5.6.40: 🌨️ 백야의 설원 15×15 (225타일 · 36,960×20,790) — 5구역 Lv.46~58 · 빙결 호수·원형 제단 광장 · 하단 입구 ↔ ④ 요정의 안개숲\n'
       '     · 필드 오픈 단계: 전용 3D 몹 6종·루루·백야의 빙룡은 v5.6.41 Tripo 배치 — 이번엔 기존 3D 6종(늑대인간·코볼트·수정 정령·심연 트롤·안개 요정·오거) 설원 스탠드인 */\n'
       '  winter_field: {\n'
       "    key: 'winter_field', idx: '4.5', name: '백야의 설원', short: '백야 설원',\n"
       "    tiles: (() => { const t = []; for (let r = 0; r < 15; r++) for (let c = 0; c < 15; c++) t.push('assets/maps/winter_field_15x15/tile_r' + r + '_c' + c + '.webp'); return t; })(),\n"
       "    mmSrc: 'assets/maps/winter_field_15x15/minimap.jpg',\n"
       "    models: ['werewolf', 'kobalt', 'crystal_sprite', 'abyssal_troll', 'mist_fae', 'ogre'],\n"
       "    mmFilter: 'saturate(.94) brightness(.98) contrast(1.05)',\n"
       '    mmTint: null,\n'
       '    pool: { werewolf: 240, kobalt: 220, crystal_sprite: 180, abyssal_troll: 140, mist_fae: 140, ogre: 120 },\n'
       '    zones: WINTER_FIELD_ZONES,\n'
       '    boss: null,\n'
       '  },\n'
       '  /* v5.6.32 💎 루멘 던전 1층 (찬란한 황금 회랑) — 일일 1시간 / 00:00 KST 충전 */\n  lumen_f1: {\n')
s = s.replace(old, new); log.append('MAP_DEFS winter: ok')

# ── 8) MOOD ──────────────────────────────────────────────────
old = ('  fairy_forest: { hemiSky: 0xa8dcc8, hemiGround: 0x16261f, hemiInt: 0.48, keyCol: 0xdcf5e8, keyInt: 0.95, rimCol: 0x5fe6c8, rimInt: 1.10,\n'
       '    warmCol: 0x9ff5c8, warmBase: 0.55, warm2Col: 0xd0b4ff, warm2Base: 0.30, motesCol: 0xc8ffe6, motesOp: 0.68, exposure: 0.98, shade: 0.80 },\n};')
assert s.count(old) == 1
new = old[:-3] + ('  /* v5.6.40 🌨️ 백야의 설원 무드 — 차가운 남청 설원 + 호박빛 화로 6기 대비 */\n'
                  '  winter_field: { hemiSky: 0xbcd4f2, hemiGround: 0x1a2436, hemiInt: 0.50, keyCol: 0xe6f0ff, keyInt: 0.98, rimCol: 0x8fc8ff, rimInt: 1.16,\n'
                  '    warmCol: 0xffb65a, warmBase: 0.74, warm2Col: 0xbfe0ff, warm2Base: 0.30, motesCol: 0xdfeeff, motesOp: 0.62, exposure: 0.98, shade: 0.80 },\n};')
s = s.replace(old, new); log.append('MOOD winter: ok')

# ── 9) TILE_MAPS ─────────────────────────────────────────────
old = "  spider_b1: { base: 'assets/maps/spider_b1/', cols: 6, rows: 6, fallback: 'assets/maps/spider_b1/minimap.jpg' }, spider_b2: { base: 'assets/maps/spider_b2/', cols: 6, rows: 6, fallback: 'assets/maps/spider_b2/minimap.jpg' },"
assert s.count(old) == 1
i = s.index(old); j = s.index('\n', i)
s = s[:j] + "\n  winter_field: { base: 'assets/maps/winter_field_15x15/', cols: 15, rows: 15, fallback: 'assets/maps/winter_field_15x15/minimap.jpg' },   // v5.6.40 🌨️ 백야의 설원 15×15" + s[j:]
log.append('TILE_MAPS: ok')

# ── 10) MASK_SRC — 2909 황금 공식 11층 ver 5640 + winter_field ──
for fl in ['lumen_f2', 'lumen_f3', 'lumen_f4', 'lumen_f5']:
    o = f"{fl}: {{ dir: 'assets/maps/{fl}/', meta: 'mask_meta.json', ver: '5632', w: 5376, h: 3024 }}"
    rep(o, o.replace("ver: '5632'", "ver: '5640'"), 1, 'MASKVER ' + fl)
for fl in ['gear_f1', 'gear_f2', 'gear_f3', 'gear_f4', 'gear_f5']:
    o = f"{fl}: {{ dir: 'assets/maps/{fl}/', meta: 'mask_meta.json', ver: '5633', w: 5376, h: 3024 }}"
    rep(o, o.replace("ver: '5633'", "ver: '5640'"), 1, 'MASKVER ' + fl)
for fl in ['spider_b1', 'spider_b2']:
    o = f"{fl}: {{ dir: 'assets/maps/{fl}/', meta: 'mask_meta.json', ver: '5639', w: 5376, h: 3024 }}"
    rep(o, o.replace("ver: '5639'", "ver: '5640'"), 1, 'MASKVER ' + fl)
old = "  spider_b1: { dir: 'assets/maps/spider_b1/', meta: 'mask_meta.json', ver: '5640', w: 5376, h: 3024 }, spider_b2: { dir: 'assets/maps/spider_b2/', meta: 'mask_meta.json', ver: '5640', w: 5376, h: 3024 },"
assert s.count(old) == 1, s.count(old)
i = s.index(old); j = s.index('\n', i)
s = s[:j] + "\n  winter_field: { dir: 'assets/maps/winter_field_15x15/', meta: 'mask_meta.json', ver: '5640', w: 5760, h: 3240 },   // v5.6.40: 🌨️ 백야의 설원 15×15 (2911 360° 림·바위 개방 · 보행 95.68% · X-ray 16.88%)" + s[j:]
log.append('MASK_SRC winter: ok')

# ── 11) NAV 상수 ─────────────────────────────────────────────
rep(", spider_b1: 12, spider_b2: 12 };\n/* v5.4: 클리어런스는", ", spider_b1: 12, spider_b2: 12, winter_field: 12 };\n/* v5.4: 클리어런스는", 1, 'NAV_DS')
rep("spider_b1: 10, spider_b2: 10 };\n/* v5.6.26 [P0 #2]", "spider_b1: 10, spider_b2: 10, winter_field: 10 };\n/* v5.6.26 [P0 #2]", 1, 'NAV_CLEAR')
rep("spider_b1: 8, spider_b2: 8 };\nconst NAV_CLEAR_V_BY_MAP", "spider_b1: 8, spider_b2: 8, winter_field: 8 };\nconst NAV_CLEAR_V_BY_MAP", 1, 'NAV_CLEAR_H')
rep("spider_b1: 2, spider_b2: 2 };\nlet NAV_CLEAR = 7;", "spider_b1: 2, spider_b2: 2, winter_field: 2 };\nlet NAV_CLEAR = 7;", 1, 'NAV_CLEAR_V')
# 5760×3240 마스크 · SPAN 90 → 64 px/wu (4224/66 동일) → 클리어런스 H4/V1 규약. NAV_CLEAR(등방)도 대륙과 동일하게 4 로 덮는다.
rep("const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 4, fairy_forest: 4, lumen_f1: 10, lumen_f2: 10, lumen_f3: 10, lumen_f4: 10, lumen_f5: 10, gear_f1: 10, gear_f2: 10, gear_f3: 10, gear_f4: 10, gear_f5: 10, spider_b1: 10, spider_b2: 10, winter_field: 10 };",
    "const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4, cherry_path: 4, fairy_forest: 4, lumen_f1: 10, lumen_f2: 10, lumen_f3: 10, lumen_f4: 10, lumen_f5: 10, gear_f1: 10, gear_f2: 10, gear_f3: 10, gear_f4: 10, gear_f5: 10, spider_b1: 10, spider_b2: 10, winter_field: 4 };", 1, 'NAV_CLEAR w4')

# ── 12) MM_IMGS / mapAssetState ──────────────────────────────
old = "gear_f5: { tiles: [] }, spider_b1: { tiles: [] }, spider_b2: { tiles: [] } };"
rep(old, "gear_f5: { tiles: [] }, spider_b1: { tiles: [] }, spider_b2: { tiles: [] }, winter_field: { tiles: [] } };", 1, 'MM_IMGS')
old = "  spider_b1: { tiles: false, models: false, promise: null }, spider_b2: { tiles: false, models: false, promise: null },   // v5.6.39 🕸 거미굴 B1·B2\n};"
rep(old, "  spider_b1: { tiles: false, models: false, promise: null }, spider_b2: { tiles: false, models: false, promise: null },   // v5.6.39 🕸 거미굴 B1·B2\n  winter_field: { tiles: false, models: false, promise: null },   // v5.6.40 🌨️ 백야의 설원 15×15\n};", 1, 'mapAssetState')

# ── 13) 진입 토스트 ─────────────────────────────────────────
old = "    else if (changed && key === 'fairy_forest') toast('④ 요정의 안개숲 진입 — Lv.35~46', 'teal');\n"
rep(old, old + "    else if (changed && key === 'winter_field') toast('🌨️ 백야의 설원 진입 — Lv.46~58', 'teal');\n", 1, 'toast winter')

# ── 14) applyMap 기본 입장 ───────────────────────────────────
old = "if (karinaUnit && (key === 'bridge' || key === 'cherry_path' || key === 'fairy_forest' || (CONT.maps[key] && CONT.maps[key].dungeon)) && !(opts.restoreX != null && opts.restoreZ != null) && !opts.contArrive) {"
rep(old, old.replace("key === 'fairy_forest' ||", "key === 'fairy_forest' || key === 'winter_field' ||"), 1, 'applyMap spawn winter')

# ── 15) WORLD_REGIONS + ZONE_CHOICES ─────────────────────────
old = "  { n: 12, key: 'cherry_path', name: '벚꽃길', short: '벚꽃길', x: 0.392, y: 0.360, pos: 'south', open: true, sub: 'Lv.22~36 · ③↔④ 연결 길' },\n];"
rep(old, "  { n: 12, key: 'cherry_path', name: '벚꽃길', short: '벚꽃길', x: 0.392, y: 0.360, pos: 'south', open: true, sub: 'Lv.22~36 · ③↔④ 연결 길' },\n  { n: 13, key: 'winter_field', name: '백야의 설원', short: '백야 설원', x: 0.132, y: 0.176, pos: 'south', open: true, sub: 'Lv.46~58 · 15×15 · 빙결 호수·제단 광장' },   // v5.6.40: 🌨️ 백야의 설원 개방\n];", 1, 'WORLD_REGIONS')
old = "  6: FAIRY_FOREST_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),\n};"
rep(old, "  6: FAIRY_FOREST_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),\n  13: WINTER_FIELD_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),   // v5.6.40 🌨️ 백야의 설원\n};", 1, 'WORLD_ZONE_CHOICES')

# ── 16) CONT_REGION_OF_MAP / regionOfZone ────────────────────
rep("const CONT_REGION_OF_MAP = { island: 1, boss_island: 1, catacomb: 2, boss_catacomb: 2, silver_citadel: 5, fairy_forest: 6, highway: 10, bridge: 11, cherry_path: 12 };",
    "const CONT_REGION_OF_MAP = { island: 1, boss_island: 1, catacomb: 2, boss_catacomb: 2, silver_citadel: 5, fairy_forest: 6, highway: 10, bridge: 11, cherry_path: 12, winter_field: 13 };", 1, 'CONT_REGION_OF_MAP')
rep("const CONT_MAP_OF_REGION = { 1: 'island', 2: 'catacomb', 5: 'silver_citadel', 6: 'fairy_forest', 10: 'highway', 11: 'bridge', 12: 'cherry_path' };",
    "const CONT_MAP_OF_REGION = { 1: 'island', 2: 'catacomb', 5: 'silver_citadel', 6: 'fairy_forest', 10: 'highway', 11: 'bridge', 12: 'cherry_path', 13: 'winter_field' };", 1, 'CONT_MAP_OF_REGION')
rep("  if (FAIRY_FOREST_ZONE_BY_ID[zoneId]) return 6;\n  return 2;", "  if (FAIRY_FOREST_ZONE_BY_ID[zoneId]) return 6;\n  if (WINTER_FIELD_ZONE_BY_ID[zoneId]) return 13;   // v5.6.40 🌨️ 백야의 설원\n  return 2;", 1, 'regionOfZone')

# ── 17) TRAVEL_ZONE_MAP + G2 ─────────────────────────────────
rep("  for (const z of FAIRY_FOREST_ZONES) TRAVEL_ZONE_MAP[z.id] = 'fairy_forest';\n})();",
    "  for (const z of FAIRY_FOREST_ZONES) TRAVEL_ZONE_MAP[z.id] = 'fairy_forest';\n  for (const z of WINTER_FIELD_ZONES) TRAVEL_ZONE_MAP[z.id] = 'winter_field';   // v5.6.40 🌨️ 백야의 설원\n})();", 1, 'TRAVEL_ZONE_MAP')
rep("cherry_path: ['silver_citadel', 'fairy_forest'], fairy_forest: ['cherry_path'] }",
    "cherry_path: ['silver_citadel', 'fairy_forest'], fairy_forest: ['cherry_path', 'winter_field'], winter_field: ['fairy_forest'] }", 1, 'G2 graph')

# ── 18) 검증 API mapDims ─────────────────────────────────────
rep("mapDims: { bridge: MAP_DIMS.bridge, spider_b1: MAP_DIMS.spider_b1, spider_b2: MAP_DIMS.spider_b2 } }),",
    "mapDims: { bridge: MAP_DIMS.bridge, spider_b1: MAP_DIMS.spider_b1, spider_b2: MAP_DIMS.spider_b2 } }),", 1, 'mapDims unchanged')

open(P, 'w', encoding='utf-8').write(s)
print('\n'.join(log))
print('delta bytes', len(s) - len(orig))
