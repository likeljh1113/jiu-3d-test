#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.10 패치 PART A — 맵 · 타일 · 마스크 · 스폰 · 포탈 (0 크레딧)
 A1. ① 태초의 섬 완전체 5×4 (20조각) — 비정형 타일 경계 · 마스크/alive 교체 · 구역/스폰/보트 재좌표
 A2. ③ 백은의 성채 v3 HQ v3 (31조각) — 새 독립 존 silver_citadel · 5구역 Lv.10~38 · 관문길 P3 개방
 A3. 비정형 타일 스트리밍(TILE_LAYOUT) · 맵 조건 전수에 silver_citadel 추가
"""
import io, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = io.open(P, encoding='utf-8').read()
orig = s
n = 0


def rep(old, new, cnt=1):
    global s, n
    k = s.count(old)
    if k != cnt:
        raise SystemExit(f'REPLACE FAIL (count={k}, expected={cnt}): {old[:200]!r}')
    s = s.replace(old, new)
    n += 1


def repg(pattern, new, expect_min=1):
    global s, n
    pat = re.compile(pattern, re.S)
    found = pat.findall(s)
    if len(found) < expect_min:
        raise SystemExit(f'REGEX FAIL (found={len(found)}): {pattern[:120]}')
    s = pat.sub(lambda m: new if isinstance(new, str) else new(m), s)
    n += len(found)
    print(f'  regex {len(found):2d}x: {pattern[:70]}')


def cut(start, end, new):
    """start 포함 ~ end 직전까지 (end 는 보존)"""
    global s, n
    i = s.find(start)
    if i < 0:
        raise SystemExit('CUT start not found: ' + start[:100])
    j = s.find(end, i)
    if j < 0:
        raise SystemExit('CUT end not found: ' + end[:100])
    s = s[:i] + new + s[j:]
    n += 1


# ══════════════════ A0. 버전 문자열 ══════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.9 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.10 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.9</span>', '<span class="hud-badge">3D · v5.6.10</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.9</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.10</div>')
rep("  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.9 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.9 · ' + label);",
    "  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.10 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.10 · ' + label);")

# ══════════════════ A1. 맵 크기·경계 ══════════════════
rep("  island:        { W: 9856, H: 5544, SPAN: 24, tiles: 16, cols: 4, rows: 4 },",
    "  island:        { W: 9856, H: 5544, SPAN: 24, tiles: 20, cols: 5, rows: 4 },   // v5.6.10: ① 태초의 섬 + 태초 마을 완전체 5×4 (20조각)")
rep("  highway:       { W: 5376, H: 3024, SPAN: 13.09, tiles: 10, cols: 5, rows: 2 },   // v5.6.8: 🛤 관문길 2×5 v2 독립 존 (5,376×3,024 · 10조각)",
    "  highway:       { W: 5376, H: 3024, SPAN: 13.09, tiles: 10, cols: 5, rows: 2 },   // v5.6.8: 🛤 관문길 2×5 v2 독립 존 (5,376×3,024 · 10조각)\n"
    "  silver_citadel:{ W: 5376, H: 3024, SPAN: 13.09, tiles: 31, cols: 5, rows: 5 },   // v5.6.10: ③ 백은의 성채 v3 HQ v3 (31조각 · 비정형)")
rep("  highway:       { v0: 0.012, v1: 0.985 },                             // v5.6.8: 관문길 2×5 전체(정규화 v 0..1)\n};",
    "  highway:       { v0: 0.012, v1: 0.985 },                             // v5.6.8: 관문길 2×5 전체(정규화 v 0..1)\n"
    "  silver_citadel:{ v0: 0.012, v1: 0.985 },                             // v5.6.10: ③ 백은의 성채 31조각 전체(정규화 v 0..1)\n};")
rep("const MAP_Z_MAX = { island: 16.20, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80, highway: 8.60 };",
    "const MAP_Z_MAX = { island: 16.20, catacomb: 10.90, boss_island: 4.80, boss_catacomb: 2.10, duel_arena: 4.80, highway: 8.60, silver_citadel: 8.60 };")
rep("const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60, highway: -1.50 };",
    "const MAP_Z_MIN = { island: -1.50, catacomb: -1.60, boss_island: -12.60, boss_catacomb: -13.30, duel_arena: -12.60, highway: -1.50, silver_citadel: -1.50 };")

# ══════════════════ A2. ① 태초의 섬 완전체 — 구역 재좌표 ══════════════════
ISL_ZONES_NEW = """const ISLAND_ZONES = [
  /* v5.6.10 (#61742 · #61762): ① 태초의 섬 + 태초 마을 완전체 5×4 (9,856×5,544) — 3배 석조 대교 → 우물 광장 · 잡화 상점 · 대장장이 · 여관 · 나룻배 부두 심리스
     구역 앵커(uv)는 완전체 마스터(1344×756) 실측 보행 좌표 · pool 은 v5.6.9 ① 그대로 (0 크레딧) */
  { id: 'pier',       name: '부두 초원',   short: '부두 초원',   lvMin: 1,  lvMax: 3,  anchors: [[0.600, 0.900], [0.520, 0.860], [0.680, 0.840]], spawn: [0.600, 0.900],
    pool: { slime: 480, goblin: 330, kobalt: 186, gold_slime: 4 } },
  { id: 'bridge',     name: '대교 초원',   short: '대교 초원',   lvMin: 3,  lvMax: 6,  anchors: [[0.470, 0.600], [0.380, 0.560], [0.550, 0.580], [0.470, 0.520]], spawn: [0.380, 0.560],
    pool: { slime: 260, goblin: 400, kobalt: 336, gold_slime: 4 } },
  { id: 'waterfall',  name: '폭포 여울',   short: '폭포 여울',   lvMin: 3,  lvMax: 6,  anchors: [[0.193, 0.463], [0.250, 0.400], [0.300, 0.470]], spawn: [0.193, 0.463],
    pool: { slime: 300, goblin: 250, kobalt: 446, gold_slime: 4 } },
  { id: 'plaza',      name: '세계수 광장', short: '세계수 광장', lvMin: 5,  lvMax: 8,  anchors: [[0.530, 0.330], [0.530, 0.258], [0.600, 0.270], [0.460, 0.280]], spawn: [0.530, 0.330],
    pool: { goblin: 260, kobalt: 340, orc: 140, poison_goblin: 150, hard_slime: 110 } },
  { id: 'ruins',      name: '고대 유적',   short: '고대 유적',   lvMin: 6,  lvMax: 9,  anchors: [[0.190, 0.200], [0.250, 0.169]], spawn: [0.190, 0.200],
    pool: { kobalt: 240, orc: 340, mine_kobalt: 180, poison_goblin: 130, hobgoblin: 110 } },
  { id: 'mushroom',   name: '버섯 숲',     short: '버섯 숲',     lvMin: 7,  lvMax: 10, anchors: [[0.777, 0.172], [0.850, 0.209], [0.910, 0.130]], spawn: [0.777, 0.172],
    pool: { slime: 150, kobalt: 240, orc: 190, hard_slime: 150, poison_goblin: 140, mine_kobalt: 126, gold_slime: 4 } },
  { id: 'north_gate', name: '북부 성문',   short: '북부 성문',   lvMin: 9,  lvMax: 12, anchors: [[0.397, 0.169], [0.389, 0.119]], spawn: [0.397, 0.169],
    pool: { orc: 340, kobalt: 190, hobgoblin: 200, mine_kobalt: 180, elite_kobalt: 20, goblin_chief: 20, goblin_warchief: 12 } },
  { id: 'orc_camp',   name: '오크 야영지', short: '오크 야영지', lvMin: 10, lvMax: 13, anchors: [[0.864, 0.516], [0.804, 0.577], [0.760, 0.560]], spawn: [0.864, 0.516],
    pool: { orc: 580, hobgoblin: 350, goblin_chief: 40, goblin_warchief: 14 } },
];
"""
cut("const ISLAND_ZONES = [", "const ISLAND_ZONE_BY_ID = {};", ISL_ZONES_NEW)
rep("const ISLAND_SPAWN_PIER_UV = [0.490, 0.912];   // v5.3.1: 부두 빈 판자 중앙(여유 반경 0.57wu · 가장자리·기둥·상자·오크통·등불 받침에서 벗어난 판자 안쪽)",
    "const ISLAND_SPAWN_PIER_UV = [0.600, 0.900];   // v5.6.10: 완전체 ① 남쪽 항구 잔교(나룻배 부두) 판자 위 실측 보행 좌표")
rep("const PORTAL = { u: 0.263, v: 0.225, r: 0.62, cd: 2.6, label: '🌀 보스룸 입구 · 태초의 거석 제단' };   // v5.3: 북부 성문(north_gate) 석조 아치 계단 아래 — 실제 성문이 보스룸 입구",
    "const PORTAL = { u: 0.400, v: 0.140, r: 0.62, cd: 2.6, label: '🌀 보스룸 입구 · 태초의 거석 제단' };   // v5.6.10: 완전체 12시 북부 성문 아치 아래 (north_gate)")
rep("const ISLAND_BOAT_UV = [0.452, 0.884];   // ① 태초의 섬 부두 서쪽 끝 — 나룻배 승선 지점 (부두 스폰 0.490,0.912 에서 0.9wu 이상 이격)",
    "const ISLAND_BOAT_UV = [0.640, 0.917];   // v5.6.10: 완전체 ① 나룻배 부두 — 배가 정박한 잔교 끝 (부두 스폰 0.600,0.900 에서 이격)")

# ══════════════════ A3. ③ 백은의 성채 — 구역 · 포탈 · 스폰 ══════════════════
rep("const HIGHWAY_ZONE_BY_ID = {};\nHIGHWAY_ZONES.forEach(z => { HIGHWAY_ZONE_BY_ID[z.id] = z; });",
    """const HIGHWAY_ZONE_BY_ID = {};
HIGHWAY_ZONES.forEach(z => { HIGHWAY_ZONE_BY_ID[z.id] = z; });
/* v5.6.10: ③ 백은의 성채 v3 HQ v3 (31조각 · 5,376×3,024) — Lv.10~38 5구역 (기존 3D 리깅 몹 재사용, 0 크레딧)
   좌표 = 마스터(1344×756) walkable 실측(255) · 포탈 = portals.json 실측 uv */
const CITADEL_ZONES = [
  { id: 'cit_gate',    idx: '③-1', name: '부러진 옛 성문 · 남문 앞', short: '옛 성문', lvMin: 10, lvMax: 15,
    anchors: [[0.3125, 0.9101], [0.300, 0.800], [0.240, 0.720], [0.360, 0.700]], spawn: [0.3125, 0.9101],
    pool: { orc: 260, goblin: 200, hobgoblin: 200, mine_kobalt: 160, flame_kobalt: 120, skeleton: 60 } },
  { id: 'cit_square',  idx: '③-2', name: '분수 광장', short: '분수 광장', lvMin: 16, lvMax: 22,
    anchors: [[0.322, 0.512], [0.390, 0.560], [0.322, 0.400], [0.322, 0.660]], spawn: [0.322, 0.512],
    pool: { hobgoblin: 220, flame_kobalt: 180, skeleton: 200, skeleton_soldier: 160, lycan: 120, goblin_warchief: 8 } },
  { id: 'cit_market',  idx: '③-3', name: '시장 상점가', short: '시장 상점가', lvMin: 22, lvMax: 28,
    anchors: [[0.410, 0.470], [0.470, 0.560], [0.500, 0.420], [0.245, 0.700]], spawn: [0.410, 0.470],
    pool: { skeleton_soldier: 180, ghoul: 160, lycan: 260, bugbear: 140, dark_elf_warrior: 90, dark_elf_archer: 80, ogre: 30 } },
  { id: 'cit_bridge',  idx: '③-4', name: '북동 관문 · 돌다리', short: '북동 관문', lvMin: 28, lvMax: 34,
    anchors: [[0.5208, 0.1799], [0.470, 0.200], [0.560, 0.300], [0.680, 0.120]], spawn: [0.5208, 0.1799],
    pool: { lycan: 160, bugbear: 240, ogre: 160, dark_elf_warrior: 160, dark_elf_archer: 140, dark_elf_mage: 140, dark_elf_guardian: 24 } },
  { id: 'cit_bossroad',idx: '③-5', name: '백은의 성채 대성문', short: '대성문', lvMin: 34, lvMax: 38,
    anchors: [[0.875, 0.300], [0.8929, 0.246], [0.800, 0.260], [0.820, 0.200]], spawn: [0.875, 0.300],
    pool: { ogre: 200, dark_elf_warrior: 240, dark_elf_archer: 200, dark_elf_mage: 200, dark_elf_guardian: 70, bugbear: 140 } },
];
const CITADEL_ZONE_BY_ID = {};
CITADEL_ZONES.forEach(z => { CITADEL_ZONE_BY_ID[z.id] = z; });
/* v5.6.10: ③ 백은의 성채 전역 통합 스폰 플랜 — 5구역 캠프 동시 유지 (관문길 v5.6.9 방식 그대로) */
const CITADEL_SPAWN_PLANS = {
  cit_gate:    [5, 4, 4, 3, 3, 2, 2],       // 23 · 7캠프
  cit_square:  [4, 4, 3, 3, 2, 2],          // 18 · 6캠프
  cit_market:  [5, 4, 4, 3, 3, 2, 2],       // 23 · 7캠프
  cit_bridge:  [5, 4, 3, 3, 2, 2],          // 19 · 6캠프
  cit_bossroad:[5, 4, 4, 3, 3, 2, 2],       // 23 · 7캠프
};
const SPAWN_RULES_CIT = { normalMin: 1.4, normalMax: 2.8, edgeWaitMax: 2, campMinDist: 0.42 };
function citadelZoneAtUV(u, v) {
  let best = CITADEL_ZONES[0], bd = 1e18;
  for (const z of CITADEL_ZONES) for (const a of z.anchors) {
    const du = (u - a[0]) * 13.09, dv = ((v == null ? 0.5 : v) - a[1]) * 7.36, d = du * du + dv * dv;
    if (d < bd) { bd = d; best = z; }
  }
  return best;
}
/* v5.6.10: ③ 백은의 성채 포탈 (portals.json 실측 uv) — 서쪽 관문길 유입 입구(to_highway) 개방 · 나머지는 안내 */
const CITADEL_PORTAL_DEFS = [
  { id: 'to_highway', kind: 'road_entry', target: 'highway', u: 0.0104, v: 0.5714, r: 0.46, label: '서쪽 관문길 유입 입구' },
  { id: 'to_spider_corridor', kind: 'dungeon_gate', target: 'spider_corridor', u: 0.0908, v: 0.2989, r: 0.42, label: '1-1 녹주석 거미 회랑 입구 (Lv.26~35)' },
  { id: 'to_moon_altar', kind: 'landmark', target: 'moon_altar', u: 0.0893, v: 0.9048, r: 0.44, label: '5-1 달빛 제단 광장 (Lv.21~25)' },
  { id: 'to_gold_corridor', kind: 'dungeon_gate', target: 'gold_corridor', u: 0.5134, v: 0.9048, r: 0.42, label: '5-5 여왕의 금빛 회랑 입구 (Lv.22~30)' },
  { id: 'to_boss_gate', kind: 'boss_gate', target: 'boss_gate', u: 0.8929, v: 0.246, r: 0.44, label: 'B3 킹 버그베어 보스 성문 (Lv.40)' },
];
const CITADEL_ARRIVAL_UV = [0.3125, 0.9101];   // 5-3 도착 입구 스폰 (부러진 옛 성문)
let citPortalPos = null;
function updateCitadelPortalPos() {
  if (state.map !== 'silver_citadel' || !state.island.bg || !state.island.bg.kx) { if (state.map !== 'silver_citadel') citPortalPos = null; return citPortalPos; }
  citPortalPos = CITADEL_PORTAL_DEFS.map(d => { let z = zFromBgV(d.v); if (z == null) z = 0; return { id: d.id, kind: d.kind, target: d.target, u: d.u, v: d.v, r: d.r, label: d.label, x: worldXFromBgU(d.u), z: z }; });
  return citPortalPos;
}
function citadelPortalWorld(id) {
  const d = CITADEL_PORTAL_DEFS.find(p => p.id === id); if (!d) return null;
  if (state.map === 'silver_citadel' && state.island.bg && state.island.bg.kx) { let z = zFromBgV(d.v); if (z == null) z = 0; return { id: d.id, x: worldXFromBgU(d.u), z: z, r: d.r }; }
  return null;
}""")
rep("function fieldZoneAtUV(u, v) { return state.map === 'highway' ? highwayZoneAtUV(u, v) : islandZoneAtUV(u, v); }",
    "function fieldZoneAtUV(u, v) { return state.map === 'highway' ? highwayZoneAtUV(u, v) : (state.map === 'silver_citadel' ? citadelZoneAtUV(u, v) : islandZoneAtUV(u, v)); }")

# ══════════════════ A4. MAP_DEFS — island 5×4 · silver_citadel ══════════════════
rep("""    /* v5.3: ① 태초의 섬 v3 4×4 16조각 (9,856×5,544 px) — 동적 스트리밍 (assets/island_v3_4x4/) */
    tiles: (() => { const t = []; for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) t.push('assets/island_v3_4x4/tile_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/island_v3_4x4/minimap_island_v3.jpg',   // v5.3: 미니맵 전용 1장(880×495) — 타일 16장 디코드 메모리 절약""",
    """    /* v5.6.10: ① 태초의 섬 + 태초 마을 완전체 5×4 20조각 (9,856×5,544 px) — 비정형 경계 동적 스트리밍 (assets/island_v5_6_10/) */
    tiles: (() => { const t = []; for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) t.push('assets/island_v5_6_10/tile_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/island_v5_6_10/minimap_island_complete.jpg',   // v5.6.10: 미니맵 전용 1장(880×495) — 타일 20장 디코드 메모리 절약""")
rep("""    zones: HIGHWAY_ZONES,
    boss: null,
  },
  boss_island: {""",
    """    zones: HIGHWAY_ZONES,
    boss: null,
  },
  /* v5.6.10: ③ 백은의 성채 v3 HQ v3 독립 존 — 31조각 5,376×3,024 · 5구역 Lv.10~38 · 관문길 P3 ↔ 서쪽 관문길 입구 */
  silver_citadel: {
    key: 'silver_citadel', idx: '③', name: '백은의 성채', short: '백은의 성채',
    tiles: (() => { const t = []; for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) t.push('assets/maps/silver_citadel/tile_r' + r + '_c' + c + '.webp'); for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) t.push('assets/maps/silver_citadel/tile_boss_r' + r + '_c' + c + '.webp'); return t; })(),
    mmSrc: 'assets/maps/silver_citadel/minimap_silver_citadel.jpg',
    models: ['lycan', 'bugbear', 'ogre', 'dark_elf'],
    mmFilter: 'saturate(0.92) brightness(0.96) contrast(1.06)',
    mmTint: null,
    pool: { lycan: 200, bugbear: 200, ogre: 140, dark_elf_warrior: 160, dark_elf_archer: 140, dark_elf_mage: 120, dark_elf_guardian: 24 },
    zones: CITADEL_ZONES,
    boss: null,
  },
  boss_island: {""")
rep("""  highway: { hemiSky: 0xc4e4d8, hemiGround: 0x3a2c1a, hemiInt: 0.50, keyCol: 0xffe6c0, keyInt: 1.0, rimCol: 0x46d6dc, rimInt: 1.08,
    warmCol: 0xffb04e, warmBase: 0.62, warm2Col: 0xffc26a, warm2Base: 0.28, motesCol: 0xd6f8ee, motesOp: 0.58, exposure: 1.0, shade: 0.76 },
};""",
    """  highway: { hemiSky: 0xc4e4d8, hemiGround: 0x3a2c1a, hemiInt: 0.50, keyCol: 0xffe6c0, keyInt: 1.0, rimCol: 0x46d6dc, rimInt: 1.08,
    warmCol: 0xffb04e, warmBase: 0.62, warm2Col: 0xffc26a, warm2Base: 0.28, motesCol: 0xd6f8ee, motesOp: 0.58, exposure: 1.0, shade: 0.76 },
  silver_citadel: { hemiSky: 0xb9c9dc, hemiGround: 0x2c2a26, hemiInt: 0.50, keyCol: 0xe9eef7, keyInt: 1.0, rimCol: 0x7fb8e8, rimInt: 1.06,
    warmCol: 0xffb85a, warmBase: 0.60, warm2Col: 0xffd08a, warm2Base: 0.26, motesCol: 0xd8e6f5, motesOp: 0.54, exposure: 1.0, shade: 0.78 },
};""")

# ══════════════════ A5. 비정형 타일 스트리밍 (TILE_LAYOUT) ══════════════════
rep("""const TILE_MAPS = {
  island:   { base: 'assets/island_v3_4x4/',   cols: 4, rows: 4, fallback: 'assets/island_v3_4x4/minimap_island_v3.jpg' },
  catacomb: { base: 'assets/catacomb_v2_3x3/', cols: 3, rows: 3, fallback: 'assets/catacomb_v2_3x3/minimap_catacomb_v2.jpg' },
  highway:  { base: 'assets/maps/highway_v2/', cols: 5, rows: 2, fallback: 'assets/maps/highway_v2/minimap_highway_v2.jpg' },
};""",
    """const TILE_MAPS = {
  island:   { base: 'assets/island_v5_6_10/',   cols: 5, rows: 4, fallback: 'assets/island_v5_6_10/minimap_island_complete.jpg' },
  catacomb: { base: 'assets/catacomb_v2_3x3/', cols: 3, rows: 3, fallback: 'assets/catacomb_v2_3x3/minimap_catacomb_v2.jpg' },
  highway:  { base: 'assets/maps/highway_v2/', cols: 5, rows: 2, fallback: 'assets/maps/highway_v2/minimap_highway_v2.jpg' },
  silver_citadel: { base: 'assets/maps/silver_citadel/', cols: 5, rows: 5, fallback: 'assets/maps/silver_citadel/minimap_silver_citadel.jpg' },
};
/* v5.6.10: 비정형 타일 경계 — ① 완전체 5×4 (실측 px 경계) · ③ 백은의 성채 31조각 (본성 5×5 + 북동 보스 회랑 3×2 · 남동 여백) */
const TILE_LAYOUT = {
  island: (() => {
    const C = [0, 2405, 4019, 6351, 8272, 9856], R = [0, 1496, 2273, 4077, 5544], t = [];
    for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) t.push({ r: r, c: c, key: r + '_' + c, file: 'tile_r' + r + '_c' + c + '.webp', u0: C[c] / 9856, u1: C[c + 1] / 9856, v0: R[r] / 5544, v1: R[r + 1] / 5544 });
    return t;
  })(),
  silver_citadel: (() => {
    const MC = [0, 833, 1667, 2500, 2688, 3441], MR = [0, 741, 1391, 2041, 2419, 3024];
    const BC = [3441, 4086, 4731, 5376], BR = [0, 696, 1270], W = 5376, H = 3024, t = [];
    for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) t.push({ r: r, c: c, key: r + '_' + c, file: 'tile_r' + r + '_c' + c + '.webp', u0: MC[c] / W, u1: MC[c + 1] / W, v0: MR[r] / H, v1: MR[r + 1] / H });
    for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) t.push({ r: r, c: 5 + c, key: 'b' + r + '_' + c, file: 'tile_boss_r' + r + '_c' + c + '.webp', u0: BC[c] / W, u1: BC[c + 1] / W, v0: BR[r] / H, v1: BR[r + 1] / H });
    return t;
  })(),
};
function tileLayoutOf(mapKey) {
  const lay = TILE_LAYOUT[mapKey]; if (lay) return lay;
  const m = tileCfg(mapKey), t = [];
  for (let r = 0; r < m.rows; r++) for (let c = 0; c < m.cols; c++) t.push({ r: r, c: c, key: r + '_' + c, file: 'tile_r' + r + '_c' + c + '.webp', u0: c / m.cols, u1: (c + 1) / m.cols, v0: r / m.rows, v1: (r + 1) / m.rows });
  return t;
}""")

# tileStreamAdd — 타일 객체 기준(비정형 경계)으로 교체
cut("function islandTileKey(r, c) { return r + '_' + c; }", "function tileStreamClear() {",
    """function islandTileKey(r, c) { return r + '_' + c; }
function islandTileUrl(r, c, mapKey, file) { const m = tileCfg(mapKey || state.map); return m.base + (file || ('tile_r' + r + '_c' + c + '.webp')); }
""")
rep("""function tileStreamAdd(r, c) {
  const cfg = tileCfg(state.map);
  const key = islandTileKey(r, c);
  if (tileStream.slots.has(key)) return tileStream.slots.get(key);
  const el = document.createElement('div');
  el.className = 'bg-tile stream';
  el.style.left = (c * 100 / cfg.cols) + '%'; el.style.top = (r * 100 / cfg.rows) + '%';
  el.style.width = 'calc(' + (100 / cfg.cols) + '% + 2px)'; el.style.height = 'calc(' + (100 / cfg.rows) + '% + 2px)';
  el.dataset.tile = key;
  bgTilesEl.appendChild(el);
  const slot = { key, r, c, el, state: 'loading', t0: performance.now(), url: islandTileUrl(r, c, state.map), retries: 0, loadedAt: 0, lastErrAt: 0 };""",
    """function tileStreamAdd(r, c, tile) {
  const cfg = tileCfg(state.map);
  const T = tile || (tileLayoutOf(state.map).find(t => t.r === r && t.c === c));
  if (!T) return null;
  const key = T.key;
  if (tileStream.slots.has(key)) return tileStream.slots.get(key);
  const el = document.createElement('div');
  el.className = 'bg-tile stream';
  el.style.left = (T.u0 * 100) + '%'; el.style.top = (T.v0 * 100) + '%';
  el.style.width = 'calc(' + ((T.u1 - T.u0) * 100) + '% + 2px)'; el.style.height = 'calc(' + ((T.v1 - T.v0) * 100) + '% + 2px)';
  el.dataset.tile = key;
  bgTilesEl.appendChild(el);
  const slot = { key, r: T.r, c: T.c, el, state: 'loading', t0: performance.now(), url: islandTileUrl(T.r, T.c, state.map, T.file), retries: 0, loadedAt: 0, lastErrAt: 0 };""")

# islandTileStreamUpdate — 비정형 경계 기반 want 계산
cut("function islandTileStreamUpdate() {", "const ISLAND_TILE_MEM_MB = ", """function islandTileStreamUpdate() {
  if (!bgTilesEl) return null;
  const cfg = TILE_MAPS[state.map];
  if (!cfg) { if (tileStream.slots.size) tileStreamClear(); return null; }
  const LAY = tileLayoutOf(state.map);
  const b = state.island.bg;
  if (!b || !b.bgW) return null;
  const camV = bgVFromZ(state.camZ), camU = worldToBgU(state.camX);
  const cuv = clamp(camU == null ? 0.5 : camU, 0, 1), cvv = clamp(camV == null ? 0.5 : camV, 0, 1);
  const bx = b.bx, by = b.by;
  const u0 = clamp((-bx) / b.bgW, 0, 1), u1 = clamp((innerWidth - bx) / b.bgW, 0, 1);
  const v0 = clamp((-by) / b.bgH, 0, 1), v1 = clamp((innerHeight - by) / b.bgH, 0, 1);
  const want = new Map();
  let curKey = null, curD = 1e18;
  for (const T of LAY) {
    const mcu = (T.u0 + T.u1) / 2, mcv = (T.v0 + T.v1) / 2;
    const d = Math.hypot(mcu - cuv, mcv - cvv);
    if (d < curD) { curD = d; curKey = T.key; }
    /* 화면에 실제로 보이는 타일 최우선(0) — 안 보이면 중심 거리 순(0.25 + d) */
    const vis = (T.u1 > u0 && T.u0 < u1 && T.v1 > v0 && T.v0 < v1);
    const pr = vis ? 0 : (0.25 + d);
    if (!want.has(T.key) || pr < want.get(T.key)) want.set(T.key, pr);
  }
  let order = Array.from(want.entries()).sort((a, b2) => a[1] - b2[1]).slice(0, TILE_STREAM_MAX);
  if (state.lite) order = order.filter(e => e[1] === 0);   // v5.3 절전(라이트) 모드: 화면에 실제로 보이는 타일만 로드 (선반입 0 · GPU 메모리 최소)
  order = order.map(e => e[0]);
  const wantSet = new Set(order);
  for (const key of Array.from(tileStream.slots.keys())) if (!wantSet.has(key)) tileStreamEvict(key);   // 멀어진 타일 LRU 언로드
  const nowTileMs = performance.now();
  for (const key of order) {
    const s0 = tileStream.slots.get(key);
    if (s0) {   // v5.3.1: 실패·타임아웃 타일은 캐시 히트로 넘기지 않고 재시도 → 영구 검은 타일 0
      if (s0.state === 'error') { if (nowTileMs - (s0.lastErrAt || s0.t0) > TILE_RETRY_DELAY_MS) tileStreamRetry(s0); continue; }
      if (s0.state === 'loading' && nowTileMs - s0.t0 > TILE_LOAD_TIMEOUT_MS) { tileStreamRetry(s0); continue; }
      tileStream.cacheHits++; continue;
    }
    const T = LAY.find(t => t.key === key);
    tileStreamAdd(T ? T.r : 0, T ? T.c : 0, T);
  }
  tileStream.wanted = order; tileStream.cur = curKey; tileStream.ready = true;
  if (tileStream.slots.size > tileStream.peak) tileStream.peak = tileStream.slots.size;
  return { cur: tileStream.cur, tiles: order, resident: tileStream.slots.size };
}
""")

# ══════════════════ A6. ALIVE · MASK · NAV ══════════════════
rep("""const ALIVE_SRC = {
  island:  { base: 'assets/island_alive_base.webp',              mask: 'assets/island_alive_mask.png',          flow: 'assets/island_alive_flow.png',          ref: [1344, 756] },
  highway: { base: 'assets/maps/highway_v2/highway_alive_base.webp', mask: 'assets/maps/highway_v2/alive_mask.png', flow: 'assets/maps/highway_v2/water_flow_mask.png', ref: [1344, 756] },
};""",
    """const ALIVE_SRC = {
  island:  { base: 'assets/island_v5_6_10/island_complete_alive_base.webp', mask: 'assets/island_v5_6_10/alive_mask.png', flow: 'assets/island_v5_6_10/water_flow_mask.png', ref: [1344, 756] },   // v5.6.10: ① 완전체 5×4 기준 재생성
  highway: { base: 'assets/maps/highway_v2/highway_alive_base.webp', mask: 'assets/maps/highway_v2/alive_mask.png', flow: 'assets/maps/highway_v2/water_flow_mask.png', ref: [1344, 756] },
  silver_citadel: { base: 'assets/maps/silver_citadel/citadel_alive_base.webp', mask: 'assets/maps/silver_citadel/alive_mask.png', flow: 'assets/maps/silver_citadel/water_flow_mask.png', ref: [1344, 756] },   // v5.6.10: ③ 백은의 성채
};""")
rep("    A.loadSet('island'); A.loadSet('highway');", "    A.loadSet('island'); A.loadSet('highway'); A.loadSet('silver_citadel');")
rep("  const mk = mapKey || (state.map === 'highway' ? 'highway' : 'island');",
    "  const mk = mapKey || (state.map === 'highway' ? 'highway' : (state.map === 'silver_citadel' ? 'silver_citadel' : 'island'));")

rep("""const MASK_SRC = {
  island:     { dir: 'assets/island_v3_4x4/',   meta: 'mask_v3_meta.json',        ver: '552i', w: 2464, h: 1386 },
  catacomb:   { dir: 'assets/catacomb_v2_3x3/', meta: 'mask_catacomb_v2_meta.json', ver: '552c', w: 2464, h: 1386 },
  duel_arena: { dir: 'assets/duel_arena_01/',   meta: 'duel_arena_01_meta.json',  ver: '552d', w: 1344, h: 756 },
  highway:    { dir: 'assets/maps/highway_v2/', meta: 'mask_highway_v2_meta.json', ver: '568h', w: 1344, h: 756 },
};""",
    """const MASK_SRC = {
  island:     { dir: 'assets/island_v5_6_10/',  meta: 'mask_v5610c_meta.json',    ver: '5610c', w: 2464, h: 1386 },   // v5.6.10: ① 완전체 5×4 마스크
  catacomb:   { dir: 'assets/catacomb_v2_3x3/', meta: 'mask_catacomb_v2_meta.json', ver: '552c', w: 2464, h: 1386 },
  duel_arena: { dir: 'assets/duel_arena_01/',   meta: 'duel_arena_01_meta.json',  ver: '552d', w: 1344, h: 756 },
  highway:    { dir: 'assets/maps/highway_v2/', meta: 'mask_highway_v2_meta.json', ver: '5610h', w: 1344, h: 756 },   // v5.6.10: HQ 정밀 실루엣 마스크
  silver_citadel: { dir: 'assets/maps/silver_citadel/', meta: 'mask_silver_citadel_meta.json', ver: '5610s', w: 1344, h: 756 },   // v5.6.10: ③ 백성 HQ v3 마스크
};""")
rep("const NAV_CLEAR_BY_MAP = { island: 7, catacomb: 10, duel_arena: 6, highway: 7 };",
    "const NAV_CLEAR_BY_MAP = { island: 7, catacomb: 10, duel_arena: 6, highway: 7, silver_citadel: 7 };")

# ══════════════════ A7. zoneAtWorld · currentZoneDef · zoneDisplayName · syncZoneState ══════════════════
rep("  if (state.map === 'highway') { const v = bgVFromZ(z == null ? 0 : z); return highwayZoneAtUV(worldToBgU(x), v == null ? 0.5 : v); }\n  return null;\n}\nfunction currentZoneDef() {",
    "  if (state.map === 'highway') { const v = bgVFromZ(z == null ? 0 : z); return highwayZoneAtUV(worldToBgU(x), v == null ? 0.5 : v); }\n  if (state.map === 'silver_citadel') { const v = bgVFromZ(z == null ? 0 : z); return citadelZoneAtUV(worldToBgU(x), v == null ? 0.5 : v); }\n  return null;\n}\nfunction currentZoneDef() {\n  if (state.map === 'silver_citadel') {\n    const x = karinaUnit ? karinaUnit.x : (state.island.xCamMin + (state.island.xCamMax - state.island.xCamMin) * 0.45);\n    const z = karinaUnit ? karinaUnit.z : 0;\n    const v = bgVFromZ(z);\n    return citadelZoneAtUV(worldToBgU(x), v == null ? 0.5 : v);\n  }")
rep("""  if (state.map === 'highway') {
    const z = state.zoneDef || currentZoneDef();
    if (z) return short ? z.short : ('관문길 · ' + z.name);
    return short ? MAP_DEFS.highway.short : MAP_DEFS.highway.name;
  }""",
    """  if (state.map === 'highway') {
    const z = state.zoneDef || currentZoneDef();
    if (z) return short ? z.short : ('관문길 · ' + z.name);
    return short ? MAP_DEFS.highway.short : MAP_DEFS.highway.name;
  }
  if (state.map === 'silver_citadel') {
    const z = state.zoneDef || currentZoneDef();
    if (z) return short ? (z.idx + ' ' + z.short) : (MAP_DEFS.silver_citadel.idx + ' 백은의 성채 · ' + z.name);
    return short ? MAP_DEFS.silver_citadel.short : (MAP_DEFS.silver_citadel.idx + ' ' + MAP_DEFS.silver_citadel.name);
  }""")
rep("  else if (state.map === 'highway') { const v = bgVFromZ(karinaUnit.z); z = highwayZoneAtUV(worldToBgU(karinaUnit.x), v == null ? 0.5 : v); }\n  else if (state.zoneDef) { state.zoneDef = null; updateZoneUi(true); return; }",
    "  else if (state.map === 'highway') { const v = bgVFromZ(karinaUnit.z); z = highwayZoneAtUV(worldToBgU(karinaUnit.x), v == null ? 0.5 : v); }\n  else if (state.map === 'silver_citadel') { const v = bgVFromZ(karinaUnit.z); z = citadelZoneAtUV(worldToBgU(karinaUnit.x), v == null ? 0.5 : v); }\n  else if (state.zoneDef) { state.zoneDef = null; updateZoneUi(true); return; }")

# ══════════════════ A8. 맵 조건 전수 — silver_citadel 추가 ══════════════════
repg(r"\(state\.map === 'island' \|\| state\.map === 'catacomb' \|\| state\.map === 'highway'\)", "(state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel')", 4)
repg(r"\(state\.map === 'island' \|\| state\.map === 'highway'\)", "(state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel')", 10)
repg(r"\(state\.map !== 'island' && state\.map !== 'catacomb' && state\.map !== 'highway'\)", "(state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway' && state.map !== 'silver_citadel')", 4)
repg(r"\(state\.map !== 'island' && state\.map !== 'highway'\)", "(state.map !== 'island' && state.map !== 'highway' && state.map !== 'silver_citadel')", 1)
repg(r"\(state\.map === 'island' \|\| state\.map === 'duel_arena' \|\| state\.map === 'highway'\)", "(state.map === 'island' || state.map === 'duel_arena' || state.map === 'highway' || state.map === 'silver_citadel')", 1)
repg(r"\(state\.map === 'catacomb' \|\| state\.map === 'highway'\)", "(state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel')", 2)
repg(r"\(key === 'island' \|\| key === 'catacomb' \|\| key === 'highway'\)", "(key === 'island' || key === 'catacomb' || key === 'highway' || key === 'silver_citadel')", 3)
repg(r"\(key === 'island' \|\| key === 'catacomb' \|\| key === 'highway' \|\| key === 'duel_arena'\)", "(key === 'island' || key === 'catacomb' || key === 'highway' || key === 'silver_citadel' || key === 'duel_arena')", 1)
repg(r"\(state\.map === 'island' \|\| state\.map === 'catacomb' \|\| state\.map === 'highway' \|\| state\.map === 'duel_arena'\)", "(state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel' || state.map === 'duel_arena')", 1)
repg(r"\(retMap === 'island' \|\| retMap === 'catacomb' \|\| retMap === 'highway'\)", "(retMap === 'island' || retMap === 'catacomb' || retMap === 'highway' || retMap === 'silver_citadel')", 1)

# 포탈 위치 갱신 · 진입 스폰 · 토스트
rep("  if (key === 'highway') updateHighwayPortalPos();\n",
    "  if (key === 'highway') updateHighwayPortalPos();\n  if (key === 'silver_citadel') updateCitadelPortalPos();\n")
rep("    else if (changed && key === 'highway') toast('관문길 진입 — Lv.10~15', 'gold');",
    "    else if (changed && key === 'highway') toast('관문길 진입 — Lv.10~15', 'gold');\n    else if (changed && key === 'silver_citadel') toast('③ 백은의 성채 진입 — Lv.10~38', 'gold');")
rep("""  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */""",
    """  /* v5.6.10: ③ 백은의 성채 기본 입장 — bg 아핀 확정 뒤 5-3 도착 입구(부러진 옛 성문) 보행 지점으로 배치 (복원 시 제외) */
  if (key === 'silver_citadel' && karinaUnit && !(opts.restoreX != null && opts.restoreZ != null)) {
    const cx = worldXFromBgU(CITADEL_ARRIVAL_UV[0]);
    let z0 = zFromBgV(CITADEL_ARRIVAL_UV[1]);
    if (z0 == null) z0 = 0;
    karinaUnit.x = cx; karinaUnit.z = z0;
    if (ISLAND_MASK_ROWS && (islandMaskValueAt(karinaUnit.x, karinaUnit.z) !== 1 || islandMaskBlocked(karinaUnit.x, karinaUnit.z, UNIT_COL_R))) { const nw = nearestWalkableWorld(karinaUnit.x, karinaUnit.z); karinaUnit.x = nw.x; karinaUnit.z = nw.z; }
    for (let i = 1; i < partyUnits.length; i++) { const u = partyUnits[i]; if (!u || !u.comp) continue; const p = formationPos(karinaUnit, u.slot); const fp = freePoint(p.x, p.z); u.x = fp.x; u.z = fp.z; u.target = null; u.moving = false; }
    state.camX = karinaUnit.x; state.camZ = karinaUnit.z; snapCamToLeader(); updateCamera(0.25, 0.25);
    state.zoneDef = currentZoneDef(); updateZoneUi(true);
    state.lastCitadelEntry = { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), zone: state.zoneDef ? state.zoneDef.id : null, lvMin: state.zoneDef ? state.zoneDef.lvMin : null, lvMax: state.zoneDef ? state.zoneDef.lvMax : null };
  }
  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */""")

# ══════════════════ A9. 스폰 플랜 — citadel ══════════════════
rep("  if (state.map === 'highway' && !NAV_READY) return { camps: [], slots: [], total: 0 };",
    "  if ((state.map === 'highway' || state.map === 'silver_citadel') && !NAV_READY) return { camps: [], slots: [], total: 0 };")
rep("  const sizes = ZONE_SPAWN_PLANS[zone.id] || (state.map === 'highway' ? HIGHWAY_SPAWN_PLANS[zone.id] : null) || [3, 2, 2, 2, 1];",
    "  const sizes = ZONE_SPAWN_PLANS[zone.id] || (state.map === 'highway' ? HIGHWAY_SPAWN_PLANS[zone.id] : (state.map === 'silver_citadel' ? CITADEL_SPAWN_PLANS[zone.id] : null)) || [3, 2, 2, 2, 1];")
rep("    if (state.map === 'highway' && hwPortalPos) { for (const hp of hwPortalPos) if (Math.hypot(x - hp.x, z - hp.z) < 2.1) return false; }   // v5.6.8: 관문길 포탈 앞 0마리",
    "    if (state.map === 'highway' && hwPortalPos) { for (const hp of hwPortalPos) if (Math.hypot(x - hp.x, z - hp.z) < 2.1) return false; }   // v5.6.8: 관문길 포탈 앞 0마리\n    if (state.map === 'silver_citadel' && citPortalPos) { for (const cp of citPortalPos) if (Math.hypot(x - cp.x, z - cp.z) < 2.1) return false; }   // v5.6.10: ③ 백은의 성채 포탈 앞 0마리")
rep("        if (state.map === 'highway' && hwPortalPos) { let near = false; for (const hp of hwPortalPos) if (Math.hypot(cp.x - hp.x, cp.z - hp.z) < 2.4) { near = true; break; } if (near) continue; }",
    "        if (state.map === 'highway' && hwPortalPos) { let near = false; for (const hp of hwPortalPos) if (Math.hypot(cp.x - hp.x, cp.z - hp.z) < 2.4) { near = true; break; } if (near) continue; }\n        if (state.map === 'silver_citadel' && citPortalPos) { let near = false; for (const cp of citPortalPos) if (Math.hypot(cp.x - cp.x, cp.z - cp.z) < 2.4) { near = true; break; } if (near) continue; }")
rep("    const baseMin = (state.map === 'highway' ? SPAWN_RULES_HW.campMinDist : 0.55);",
    "    const baseMin = (state.map === 'highway' ? SPAWN_RULES_HW.campMinDist : (state.map === 'silver_citadel' ? SPAWN_RULES_CIT.campMinDist : 0.55));")
rep("    if (state.map === 'highway') for (const f of [0.62, 0.40, 0.26]) {",
    "    if (state.map === 'highway' || state.map === 'silver_citadel') for (const f of [0.62, 0.40, 0.26]) {")
rep("  if (state.map === 'highway') return rand(SPAWN_RULES_HW.normalMin, SPAWN_RULES_HW.normalMax);   // v5.6.9: 관문길 리젠 단축",
    "  if (state.map === 'highway') return rand(SPAWN_RULES_HW.normalMin, SPAWN_RULES_HW.normalMax);   // v5.6.9: 관문길 리젠 단축\n  if (state.map === 'silver_citadel') return rand(SPAWN_RULES_CIT.normalMin, SPAWN_RULES_CIT.normalMax);   // v5.6.10: ③ 백은의 성채 리젠")
rep("""function initZoneSpawn(zone) {
  const hwAll = state.map === 'highway';
  const plan = hwAll ? buildHighwayFieldPlan() : buildZoneSpawnPlan(zone);
  if (!plan.slots.length) return false;   // 배경 매핑(bg)·마스크 준비 전이면 다음 프레임 재시도
  spawner.map = state.map; spawner.zoneId = hwAll ? 'highway_all' : zone.id; spawner.camps = plan.camps;""",
    """function buildCitadelFieldPlan() {
  const camps = [], slots = []; let total = 0; const zoneCount = {};
  for (const z of CITADEL_ZONES) {
    const p = buildZoneSpawnPlan(z);
    const off = camps.length;
    p.camps.forEach(c2 => camps.push({ x: c2.x, z: c2.z, size: c2.size, zone: z.id }));
    p.slots.forEach(s2 => slots.push({ camp: s2.camp + off, x: s2.x, z: s2.z, zone: z.id }));
    zoneCount[z.id] = { camps: p.camps.length, slots: p.slots.length };
    total += p.total;
  }
  return { camps: camps, slots: slots, total: total, zoneCount: zoneCount };
}
function initZoneSpawn(zone) {
  const hwAll = state.map === 'highway' || state.map === 'silver_citadel';
  const plan = state.map === 'highway' ? buildHighwayFieldPlan() : (state.map === 'silver_citadel' ? buildCitadelFieldPlan() : buildZoneSpawnPlan(zone));
  if (!plan.slots.length) return false;   // 배경 매핑(bg)·마스크 준비 전이면 다음 프레임 재시도
  spawner.map = state.map; spawner.zoneId = hwAll ? (state.map === 'silver_citadel' ? 'citadel_all' : 'highway_all') : zone.id; spawner.camps = plan.camps;""")

# ══════════════════ A10. 관문길 P3 → ③ 백은의 성채 개방 · ③ ↔ 관문길 이동 ══════════════════
rep("""function highwayCitadelNotice() {
  if (state.fadeActive) return null;
  state.hwPortalCd = 1.8;
  const text = '③ 백은의 성채 — 아직 봉인된 관문입니다 (다음 업데이트 개방 예정)';
  state.lastCitadelNotice = { at: Date.now(), text: text, map: state.map, x: karinaUnit ? +karinaUnit.x.toFixed(2) : null, z: karinaUnit ? +karinaUnit.z.toFixed(2) : null };
  toast(text, '');
  return text;
}""",
    """function highwayCitadelNotice() {   /* v5.6.10: 봉인 해제 → 실제 ③ 백은의 성채 입장 (0.4초 페이드) */
  return travelHighwayToCitadel();
}
function travelHighwayToCitadel() {
  if (state.map !== 'highway' || state.fadeActive) return false;
  ccMarkManualMap('portal');
  state.hwPortalCd = 1.5;
  fadeZoneSwitch(() => switchMap('silver_citadel', { force: true }), { to: 'silver_citadel', reason: 'gate' }).then(() => { try { toast('③ 백은의 성채 도착 — Lv.10~38 · 백은 마을', 'gold'); } catch (e) {} });
  return true;
}
function travelCitadelToHighway() {
  if (state.map !== 'silver_citadel' || state.fadeActive) return false;
  ccMarkManualMap('portal');
  state.citPortalCd = 1.5;
  fadeZoneSwitch(() => switchMap('highway', { force: true }), { to: 'highway', reason: 'gate' }).then(() => { try { toast('관문길 성채 출구 도착', 'teal'); } catch (e) {} });
  return true;
}
function citadelSealedNotice(p) {
  if (state.fadeActive) return null;
  state.citPortalCd = 1.8;
  const text = '③ ' + (p && p.label ? p.label : '봉인된 관문') + ' — 아직 봉인된 관문입니다 (다음 업데이트 개방 예정)';
  state.lastCitadelSealed = { at: Date.now(), text: text, map: state.map, x: karinaUnit ? +karinaUnit.x.toFixed(2) : null, z: karinaUnit ? +karinaUnit.z.toFixed(2) : null };
  toast(text, '');
  return text;
}""")
rep("""  } else if (state.map === 'island' && state.hwPortalCd <= 0) {
    const bp = islandBoatPortal();
    if (bp && Math.hypot(karinaUnit.x - bp.x, karinaUnit.z - bp.z) <= bp.r) return travelIslandToHighway();
  }
  return null;
}""",
    """  } else if (state.map === 'island' && state.hwPortalCd <= 0) {
    const bp = islandBoatPortal();
    if (bp && Math.hypot(karinaUnit.x - bp.x, karinaUnit.z - bp.z) <= bp.r) return travelIslandToHighway();
  } else if (state.map === 'silver_citadel') {
    const CP = citPortalPos || updateCitadelPortalPos();
    if (state.citPortalCd > 0) state.citPortalCd = Math.max(0, state.citPortalCd - dt);
    if (!CP || state.citPortalCd > 0) return null;
    for (const p of CP) {
      if (Math.hypot(karinaUnit.x - p.x, karinaUnit.z - p.z) <= p.r) {
        if (p.id === 'to_highway') return travelCitadelToHighway();
        return citadelSealedNotice(p);
      }
    }
  }
  return null;
}""")

# ══════════════════ A11. minimap · mapAssetState · worldmap ══════════════════
rep("const MM_IMGS = { island: { tiles: [] }, catacomb: { tiles: [] }, highway: { tiles: [] }, boss_island: { tiles: [] }, boss_catacomb: { tiles: [] }, duel_arena: { tiles: [] } };",
    "const MM_IMGS = { island: { tiles: [] }, catacomb: { tiles: [] }, highway: { tiles: [] }, silver_citadel: { tiles: [] }, boss_island: { tiles: [] }, boss_catacomb: { tiles: [] }, duel_arena: { tiles: [] } };")
rep("  highway: { tiles: false, models: false, promise: null },",
    "  highway: { tiles: false, models: false, promise: null },\n  silver_citadel: { tiles: false, models: false, promise: null },")
rep("""  { n: 5, key: 'silver_citadel', name: '백은의 성채 폐허', short: '성채 폐허', x: 0.502, y: 0.479, pos: 'south', open: false, sub: '오픈 예정' },""",
    """  { n: 5, key: 'silver_citadel', name: '백은의 성채', short: '백은의 성채', x: 0.502, y: 0.479, pos: 'south', open: true, sub: 'Lv.10~38 · 5구역 · 백은 마을' },   // v5.6.10: 개방""")
rep("""  { n: 10, key: 'highway', name: '관문길', short: '관문길', x: 0.198, y: 0.612, pos: 'south', open: true, sub: 'Lv.10~15 · 독립 존 · 나룻배 100 루멘' },""",
    """  { n: 10, key: 'highway', name: '관문길', short: '관문길', x: 0.198, y: 0.612, pos: 'south', open: true, sub: 'Lv.10~15 · 독립 존 · 나룻배 100 루멘 · ③ 성채 입구' },""")
rep("""  10: HIGHWAY_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
};""",
    """  10: HIGHWAY_ZONES.map(z => ({ id: z.id, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),
  5: CITADEL_ZONES.map(z => ({ id: z.id, idx: z.idx, name: z.name, sub: 'Lv.' + z.lvMin + '~' + z.lvMax })),   // v5.6.10: ③ 백은의 성채 5구역
};""")
# region helpers
rep("""function regionOfZone(zoneId) {
  if (zoneId === 'boss_island' || ISLAND_ZONE_BY_ID[zoneId]) return 1;
  if (HIGHWAY_ZONE_BY_ID[zoneId]) return 10;
  return 2;
}""",
    """function regionOfZone(zoneId) {
  if (zoneId === 'boss_island' || ISLAND_ZONE_BY_ID[zoneId]) return 1;
  if (HIGHWAY_ZONE_BY_ID[zoneId]) return 10;
  if (CITADEL_ZONE_BY_ID[zoneId]) return 5;
  return 2;
}""")
rep("""  if (m === 'catacomb' || m === 'boss_catacomb') return 2;
  if (m === 'highway') return 10;
  return 0;
}""",
    """  if (m === 'catacomb' || m === 'boss_catacomb') return 2;
  if (m === 'highway') return 10;
  if (m === 'silver_citadel') return 5;
  return 0;
}""")
rep("""function highwayZoneWorldPos(zoneId) {
  const zd = HIGHWAY_ZONE_BY_ID[zoneId]; if (!zd) return null;
  const sp = zd.spawn || zd.anchors[0];
  const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2;
  return { x, z };
}""",
    """function highwayZoneWorldPos(zoneId) {
  const zd = HIGHWAY_ZONE_BY_ID[zoneId]; if (!zd) return null;
  const sp = zd.spawn || zd.anchors[0];
  const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2;
  return { x, z };
}
function citadelZoneWorldPos(zoneId) {
  const zd = CITADEL_ZONE_BY_ID[zoneId]; if (!zd) return null;
  const sp = zd.spawn || zd.anchors[0];
  const x = worldXFromBgU(sp[0]); let z = zFromBgV(sp[1]); if (z == null) z = 0.2;
  return { x, z };
}""")
rep("""  if (region === 10) { const hp = highwayPortalWorld('to_island'); if (hp) return { x: hp.x + 0.78, z: hp.z }; const x = worldXFromBgU(0.0871); let z = zFromBgV(0.8624); if (z == null) z = 0.2; return { x, z }; }""",
    """  if (region === 10) { const hp = highwayPortalWorld('to_island'); if (hp) return { x: hp.x + 0.78, z: hp.z }; const x = worldXFromBgU(0.0871); let z = zFromBgV(0.8624); if (z == null) z = 0.2; return { x, z }; }
  if (region === 5) { const x = worldXFromBgU(CITADEL_ARRIVAL_UV[0]); let z = zFromBgV(CITADEL_ARRIVAL_UV[1]); if (z == null) z = 0.2; return { x, z }; }   // v5.6.10: ③ 5-3 도착 입구""")
rep("""  else if (state.map === 'highway') pos = highwayZoneWorldPos(zoneId);
  else { toast('지금은 이동할 수 없습니다', ''); return { ok: false, reason: 'bad_map' }; }""",
    """  else if (state.map === 'highway') pos = highwayZoneWorldPos(zoneId);
  else if (state.map === 'silver_citadel') pos = citadelZoneWorldPos(zoneId);
  else { toast('지금은 이동할 수 없습니다', ''); return { ok: false, reason: 'bad_map' }; }""")
rep("function teleportRegionMap(reg) { return reg === 1 ? 'island' : (reg === 10 ? 'highway' : 'catacomb'); }",
    "function teleportRegionMap(reg) { return reg === 1 ? 'island' : (reg === 10 ? 'highway' : (reg === 5 ? 'silver_citadel' : 'catacomb')); }")
rep("function teleportRegionLabel(reg) { return reg === 1 ? '① 태초의 섬 부두 입구' : (reg === 10 ? '관문길 선착장 입구' : '② 잿빛 지하묘지 입구'); }",
    "function teleportRegionLabel(reg) { return reg === 1 ? '① 태초의 섬 부두 입구' : (reg === 10 ? '관문길 선착장 입구' : (reg === 5 ? '③ 백은의 성채 5-3 도착 입구' : '② 잿빛 지하묘지 입구')); }")
# worldMapGoZone — all zone list includes region 5
rep("  const all = (WORLD_ZONE_CHOICES[1] || []).concat(WORLD_ZONE_CHOICES[2] || [], WORLD_ZONE_CHOICES[10] || []);",
    "  const all = (WORLD_ZONE_CHOICES[1] || []).concat(WORLD_ZONE_CHOICES[2] || [], WORLD_ZONE_CHOICES[10] || [], WORLD_ZONE_CHOICES[5] || []);")

# minimap draw — 섬 5×4 격자 · 마커 · ③ 포탈 마커
rep("""  if (state.map === 'island') {
    ctx.strokeStyle = 'rgba(255,225,150,.16)'; ctx.setLineDash([3, 6]); ctx.lineWidth = 1;
    for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(W * i / 4, 0); ctx.lineTo(W * i / 4, H); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, H * i / 4); ctx.lineTo(W, H * i / 4); ctx.stroke(); }
    ctx.setLineDash([]);
    const kkl = Math.max(0.62, H / 372);
    const marks = [[0.452, 0.885, '#8ff5d6'], [0.496, 0.584, '#ffd25a'], [0.507, 0.305, '#a8f5b8'], [0.263, 0.134, '#ffb347'], [0.14, 0.368, '#c9c0ff'], [0.76, 0.215, '#7de8ff'], [0.842, 0.82, '#ff7a5a'], [0.104, 0.64, '#7dd3ff']];
    for (const mk of marks) {
      ctx.beginPath(); ctx.arc(mk[0] * W, mk[1] * H, 3.0 * kkl + 1.0, 0, Math.PI * 2);
      ctx.fillStyle = mk[2]; ctx.fill(); ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(30,18,6,.92)'; ctx.stroke();
    }
  }""",
    """  if (state.map === 'island') {
    /* v5.6.10: ① 완전체 5×4 — 비정형 타일 경계(실측 px) 옅은 점선 + 랜드마크 점 8곳 */
    ctx.strokeStyle = 'rgba(255,225,150,.14)'; ctx.setLineDash([3, 6]); ctx.lineWidth = 1;
    const C5 = [0, 2405, 4019, 6351, 8272, 9856], R4 = [0, 1496, 2273, 4077, 5544];
    for (let i = 1; i < 5; i++) { ctx.beginPath(); ctx.moveTo(W * C5[i] / 9856, 0); ctx.lineTo(W * C5[i] / 9856, H); ctx.stroke(); }
    for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(0, H * R4[i] / 5544); ctx.lineTo(W, H * R4[i] / 5544); ctx.stroke(); }
    ctx.setLineDash([]);
    const kkl = Math.max(0.62, H / 372);
    const marks = [[0.600, 0.900, '#8ff5d6'], [0.470, 0.600, '#ffd25a'], [0.530, 0.330, '#a8f5b8'], [0.398, 0.140, '#ffb347'], [0.190, 0.200, '#c9c0ff'], [0.777, 0.172, '#7de8ff'], [0.864, 0.516, '#ff7a5a'], [0.193, 0.463, '#7dd3ff']];
    for (const mk of marks) {
      ctx.beginPath(); ctx.arc(mk[0] * W, mk[1] * H, 3.0 * kkl + 1.0, 0, Math.PI * 2);
      ctx.fillStyle = mk[2]; ctx.fill(); ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(30,18,6,.92)'; ctx.stroke();
    }
  }
  if (state.map === 'silver_citadel') {   // v5.6.10: ③ 31조각 비정형 격자 옅은 점선 + 랜드마크 점
    ctx.strokeStyle = 'rgba(255,225,150,.12)'; ctx.setLineDash([3, 6]); ctx.lineWidth = 1;
    const MCp = [0, 833, 1667, 2500, 2688, 3441], MRp = [0, 741, 1391, 2041, 2419, 3024], BCp = [3441, 4086, 4731, 5376], BRp = [0, 696, 1270];
    for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(W * MCp[i] / 5376, 0); ctx.lineTo(W * MCp[i] / 5376, H); ctx.stroke(); }
    for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(0, H * MRp[i] / 3024); ctx.lineTo(W, H * MRp[i] / 3024); ctx.stroke(); }
    for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(W * BCp[i] / 5376, 0); ctx.lineTo(W * BCp[i] / 5376, H * 1270 / 3024); ctx.stroke(); }
    for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(W * 3441 / 5376, H * BRp[i] / 3024); ctx.lineTo(W, H * BRp[i] / 3024); ctx.stroke(); }
    ctx.setLineDash([]);
    const kkc = Math.max(0.62, H / 372);
    const mks = [[0.3125, 0.9101, '#8ff5d6'], [0.322, 0.512, '#a8f5b8'], [0.410, 0.470, '#ffd25a'], [0.5208, 0.1799, '#ffb347'], [0.8929, 0.246, '#ff7a5a'], [0.0893, 0.9048, '#c9c0ff']];
    for (const mk of mks) {
      ctx.beginPath(); ctx.arc(mk[0] * W, mk[1] * H, 3.0 * kkc + 1.0, 0, Math.PI * 2);
      ctx.fillStyle = mk[2]; ctx.fill(); ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(30,18,6,.92)'; ctx.stroke();
    }
  }""")
rep("""  /* v5.6.8: 관문길 3대 포탈 마커 (P1 나룻배 · P2 지하묘지 · P3 성채) */
  if (state.map === 'highway' && hwPortalPos) {
    for (const hp of hwPortalPos) {
      ctx.beginPath(); ctx.arc(mx(hp.x), mz(hp.z), 5.6 * kk + 1.2, 0, Math.PI * 2);
      ctx.fillStyle = hp.id === 'to_island' ? '#6dffd0' : (hp.id === 'to_catacomb' ? '#ffb347' : '#c9c0ff'); ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(20,12,4,.95)'; ctx.stroke();
    }
  }""",
    """  /* v5.6.8: 관문길 3대 포탈 마커 (P1 나룻배 · P2 지하묘지 · P3 성채) */
  if (state.map === 'highway' && hwPortalPos) {
    for (const hp of hwPortalPos) {
      ctx.beginPath(); ctx.arc(mx(hp.x), mz(hp.z), 5.6 * kk + 1.2, 0, Math.PI * 2);
      ctx.fillStyle = hp.id === 'to_island' ? '#6dffd0' : (hp.id === 'to_catacomb' ? '#ffb347' : '#c9c0ff'); ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(20,12,4,.95)'; ctx.stroke();
    }
  }
  /* v5.6.10: ③ 백은의 성채 포탈 마커 (서쪽 관문길 · 거미 회랑 · 달빛 제단 · 금빛 회랑 · 보스 성문) */
  if (state.map === 'silver_citadel' && citPortalPos) {
    for (const cp of citPortalPos) {
      ctx.beginPath(); ctx.arc(mx(cp.x), mz(cp.z), 5.6 * kk + 1.2, 0, Math.PI * 2);
      ctx.fillStyle = cp.id === 'to_highway' ? '#6dffd0' : (cp.id === 'to_boss_gate' ? '#ff7a5a' : (cp.id === 'to_moon_altar' ? '#c9c0ff' : '#ffb347')); ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(20,12,4,.95)'; ctx.stroke();
    }
  }""")

# ══════════════════ A12. CSS — ③ 배경 타일 · fallback ══════════════════
rep("""#bg[data-map="highway"] .bg-tile.stream{width:calc(20% + 2px);height:calc(50% + 2px)}""",
    """#bg[data-map="highway"] .bg-tile.stream{width:calc(20% + 2px);height:calc(50% + 2px)}
/* v5.6.10: ③ 백은의 성채 v3 HQ v3 독립 존 31조각 (5,376×3,024 · 비정형 경계) 동적 타일 스트리밍 */
#bg[data-map="silver_citadel"] #bgTiles{display:block}
#bg[data-map="silver_citadel"] .bg-tile:not(.stream){display:none}
#bg[data-map="silver_citadel"] #bgFallback{display:block;background-image:url("assets/maps/silver_citadel/minimap_silver_citadel.jpg");filter:saturate(.94) brightness(.94)}
#bg[data-map="silver_citadel"]{background:#070b10}""")
rep("""#bgFallback{position:absolute;inset:0;display:none;background:url("assets/island_v3_4x4/minimap_island_v3.jpg") center / 100% 100% no-repeat;pointer-events:none;filter:saturate(.94) brightness(.94)}""",
    """#bgFallback{position:absolute;inset:0;display:none;background:url("assets/island_v5_6_10/minimap_island_complete.jpg") center / 100% 100% no-repeat;pointer-events:none;filter:saturate(.94) brightness(.94)}""")

# state 초기 필드 (citPortalCd) — state 리터럴에 추가
rep("  manualT: 0, manualDest: null, keyRamp: 0,", "  manualT: 0, manualDest: null, keyRamp: 0, citPortalCd: 0,")

io.open(P, 'w', encoding='utf-8').write(s)
print(f'PART A OK — {n} edits · bytes {len(orig)} → {len(s)}')
