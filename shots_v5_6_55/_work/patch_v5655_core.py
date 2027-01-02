#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.55 index.html 코어 패치 — ① 새 태초의 섬 v2 (SPAN 22 · 363타일 · 최소 마스크 + 수관 실루엣 · 존 12)
· 수변 3인방 (크랩맨·머맨·라미아) 3D 등록 · EXP_TABLE_V6 · 심연의 첨탑 정본 v2 (등대지기 Lv.15 게이트 · def 8)
· env_alive 드롭인 배선 · 버전/캐시 ?v=5655.
기준: origin/gh-pages 8cc6b46 (v5.6.54)
"""
import json, math, os

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
IDX = ROOT + '/index.html'
s = open(IDX, encoding='utf-8').read()
orig_len = len(s)


def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, ('count', c, 'expected', cnt, '::', old[:140])
    s = s.replace(old, new)


# ── 1) 캐시 버스터 ?v=5654 → ?v=5655 ─────────────────────────────────────────
n_v = s.count('?v=5654')
s = s.replace('?v=5654', '?v=5655')
print('cachebuster ?v=5654 -> ?v=5655 :', n_v)
assert s.count('?v=5654') == 0

# ── 2) 타이틀·배지·버전 v5.6.54 → v5.6.55 ────────────────────────────────────
rep('<title>《JIU ONLINE》 3D · v5.6.54 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.55 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.54</span>', '<span class="hud-badge">3D · v5.6.55</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.54</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.55</div>')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.54 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.54 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.55 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.55 · ' + label);")
rep("    VER: 'v5.6.54',", "    VER: 'v5.6.55',")
rep("  var V5653 = { VER: 'v5.6.54' };", "  var V5653 = { VER: 'v5.6.55' };")
rep("  var V5654 = { VER: 'v5.6.54' };", "  var V5654 = { VER: 'v5.6.55' };")

# ── 3) EXP_TABLE_V6 — L3839 절벽 완치 (전 구간 ×5 정합 · 호환 별칭) ──────────
EXP = json.load(open('/workspace/work/aden-idle-rpg/design_20270102_exp_curve_fix/exp_table_v6.json', encoding='utf-8'))
jsblock = EXP['dropIn']['jsBlock'].strip()
lines = s.split('\n')
old_exp_line = lines[3838]   # 1-indexed 3839
assert old_exp_line.startswith('const EXP_TABLE_V5 = [100, 315, 650,'), old_exp_line[:80]
assert '6574' in old_exp_line and 'EXP_TABLE_V5' in old_exp_line
lines[3838] = jsblock
s = '\n'.join(lines)
# 주석(L3838) 정본 갱신 (선택 정리)
rep("/* v5.0 정식 경험치 곡선 — expNeed(lv) = round(18 * lv^1.5 * 1.115^lv) · Lv.1→60 누적 38,849,311 (v4.9 대비 143×) */",
    "/* v5.6.55 EXP_TABLE_V6 — 정식 곡선 5 × round(18 * lv^1.5 * 1.115^lv) 전 구간 ×5 정합 · Lv.1→60 누적 194,246,555 (절벽 0) */")
print('EXP_TABLE_V6 적용 — Lv.15→16 26,760 → 32,870 · Lv.16→17 6,574 → 32,870')

# ── 4) MAP_DIMS.island SPAN 44 → 22 ──────────────────────────────────────────
rep("  island:        { W: 27104, H: 15246, SPAN: 44, tiles: 121, cols: 11, rows: 11 },",
    "  island:        { W: 27104, H: 15246, SPAN: 22, tiles: 121, cols: 11, rows: 11 },   /* v5.6.55: ① 새 태초의 섬 v2 — SPAN 44→22 (bake_20270102_new_island_v2 · 192 mask px/wu · 22wu = 57.6m) */")

# ── 5) MASK_SRC.island ver 5650 → 5655 ───────────────────────────────────────
rep("  island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5650', w: 4224, h: 2376 },",
    "  island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5655', w: 4224, h: 2376 },   /* v5.6.55: 새 태초의 섬 v2 초간소화 walkable_mask(walk 81.72%) + xray 수관 19 픽셀 실루엣(9.62%) + splash_mask(6.58%) · walk=0 ∩ xray>8 = 0px */")

# ── 6) TILE_TIER.island 등록 (2.5K base + 1K/4K) ─────────────────────────────
rep("      bridge:        { key: 'bridge', base: 'assets/maps/bridge_v2/', '1k': 'assets/maps/bridge_1k/', '4k': 'assets/maps/bridge_4k/' }\n",
    "      bridge:        { key: 'bridge', base: 'assets/maps/bridge_v2/', '1k': 'assets/maps/bridge_1k/', '4k': 'assets/maps/bridge_4k/' },\n      island:        { key: 'island', base: 'assets/maps/island_v2/', '1k': 'assets/maps/island_1k/', '4k': 'assets/maps/island_4k/' }\n")

# ── 7) MAP_DEFS.island.models — 수변 3인방 3D 지연 로드 ──────────────────────
rep("    mmSrc: 'assets/maps/island_v2/minimap.jpg',\n    models: [],",
    "    mmSrc: 'assets/maps/island_v2/minimap.jpg',\n    models: ['crabman', 'merman', 'lamia'],   /* v5.6.55: 수변 3인방 3D (크랩맨 · 머맨 · 라미아) — ① 진입 시 지연 로드 */")

# ── 8) 스폰·나룻배·마을 귀환·월드맵 핀 좌표 (새 태초의 섬 v2) ────────────────
rep("const ISLAND_SPAWN_PIER_UV = [0.5, 0.87236];   // v5.6.21: ① 태초의 섬 v2 시작 스폰 — canon spawn_town (우물 광장 남측 · world 13552,13300)",
    "const ISLAND_SPAWN_PIER_UV = [0.173, 0.4914];   /* v5.6.55: ① 새 태초의 섬 v2 시작 스폰 — 서쪽 원형 광장 중심 (walk=1 · 안전구역) */")
rep("const ISLAND_BOAT_UV = [0.6756, 0.8690];   // v5.6.10: 완전체 ① 나룻배 승선 지점 — 잔교 동쪽 끝(여유 0.34wu) · 부두 스폰에서 1.9wu 이격",
    "const ISLAND_BOAT_UV = [0.975, 0.4993];   /* v5.6.55: ① 새 태초의 섬 v2 3시 석교 출구 (구 나룻배 승선 지점 — v5.6.53 이후 포탈 to_highway→대교가 정본) */")
rep("  island:         { zoneId: 'taecho_town', map: 'island',         name: '① 태초 마을', u: 0.4700, v: 0.7560 },   // 우물 광장 (실측 walk=1 · 안전 · 비충돌)",
    "  island:         { zoneId: 'taecho_town', map: 'island',         name: '① 태초 마을', u: 0.1730, v: 0.4914 },   /* v5.6.55: ① 새 태초의 섬 v2 서쪽 원형 광장 (walk=1 · 안전구역) */")
rep("sub: 'Lv.1~10 · 외곽 14~20 · 오픈 필드' },", "sub: 'Lv.1~25 · 백사장·여울·고대 유적 · 오픈 필드' },")

# ── 9) 스크립트 태그: env_alive · 수변 3인방 도감/말풍선 · 첨탑 40줄 정본 v2 ──
rep('<script src="assets/jiu3d_island_reunion_chatter_v5654.js?v=5655"></script>',
    '<script src="assets/jiu3d_island_reunion_chatter_v5654.js?v=5655"></script>\n'
    '<script src="assets/island_v2_env_alive.js?v=5655"></script>\n'
    '<script src="assets/jiu3d_coastal_3_lore_v5655.js?v=5655"></script>\n'
    '<script src="assets/jiu3d_abyssal_spire_chatter_40_v2.js?v=5655"></script>')

# ── 10) MODELS · MODEL_KEYS · RIGGED_KEYS · MOTION_CLASS · MONSTER_DROPS · ENEMY_DEFS ──
rep("   { key: 'fire_dragon',         label: '화룡',            short: '화룡',           sex: 'm', grade: 'monster', cm: 1375, base: 8.5940, nativeH: 0.5013, halfW: 0.490, rigged: true, eager: false, url: 'assets/fire_dragon_h35_opt.glb', bytes: 1106108, tris: 19972 },\n};",
    "   { key: 'fire_dragon',         label: '화룡',            short: '화룡',           sex: 'm', grade: 'monster', cm: 1375, base: 8.5940, nativeH: 0.5013, halfW: 0.490, rigged: true, eager: false, url: 'assets/fire_dragon_h35_opt.glb', bytes: 1106108, tris: 19972 },\n"
    "  /* v5.6.55 🌊 수변 3인방 (Lv.13~25) — Tripo H3.5 20k + 리깅 (크랩맨·머맨 Mixamo 65본 / 라미아 크리처 78본) · 0 크레딧 */\n"
    "  crabman:         { key: 'crabman',         label: '크랩맨',         short: '크랩맨',         sex: 'm', grade: 'monster', cm: 240, base: 1.5000, nativeH: 0.981, halfW: 0.377, rigged: true, eager: false, url: 'assets/crabman_h35_opt.glb',         bytes: 1064700, tris: 19606 },\n"
    "  merman:          { key: 'merman',          label: '머맨',           short: '머맨',           sex: 'm', grade: 'monster', cm: 196, base: 1.2250, nativeH: 0.979, halfW: 0.249, rigged: true, eager: false, url: 'assets/merman_h35_opt.glb',          bytes: 1094808, tris: 19338 },\n"
    "  lamia:           { key: 'lamia',           label: '라미아',         short: '라미아',         sex: 'f', grade: 'monster', cm: 226, base: 1.4125, nativeH: 0.978, halfW: 0.307, rigged: true, eager: false, url: 'assets/lamia_h35_opt.glb',           bytes: 986820,  tris: 19504 },\n};")

rep("'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden',\n  'werewolf',",
    "'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden',\n  'crabman', 'merman', 'lamia',\n  'werewolf',")
rep("'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden', 'werewolf',",
    "'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden', 'crabman', 'merman', 'lamia', 'werewolf',")
rep("elem_fire: 'mage', elem_bolt: 'mage', elem_frost: 'mage', elem_holy: 'mage', elem_dark: 'mage',   /* v5.6.51: 5속성 정령 */",
    "elem_fire: 'mage', elem_bolt: 'mage', elem_frost: 'mage', elem_holy: 'mage', elem_dark: 'mage',   /* v5.6.51: 5속성 정령 */\n  /* v5.6.55 — 수변 3인방: 크랩맨 = 갑각 근접 'beast' · 머맨 = 삼지창 창병 'lancer' · 라미아 = 상체·BoneRoot 부유 전용 포즈(v5655LamiaPose) */\n  crabman: 'beast', merman: 'lancer', lamia: 'boss',")

rep('  amber_queen_ant_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 2, "stone": 3}, "extra": {"gearPct": 40, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 3}}\n};',
    '  amber_queen_ant_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 2, "stone": 3}, "extra": {"gearPct": 40, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 2}},\n'
    '  /* v5.6.55 🌊 수변 3인방 드롭 (coastal_3_defs engineDrops) */\n'
    '  crabman: {"gearPct": 3.0, "scrollPct": 1.1, "stonePct": 0.85, "redPotionPct": 5.2, "bluePotionPct": 3.0, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},\n'
    '  merman: {"gearPct": 2.4, "scrollPct": 1.2, "stonePct": 0.8, "redPotionPct": 3.8, "bluePotionPct": 2.8, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},\n'
    '  lamia: {"gearPct": 2.8, "scrollPct": 1.25, "stonePct": 1.0, "redPotionPct": 4.2, "bluePotionPct": 2.8, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"}\n};')

rep("aura: 0x8fd8ff, aura2: 0x4fffd0, bossHalo: true, drops: MONSTER_DROPS.winter_boss_dragon },\n};",
    "aura: 0x8fd8ff, aura2: 0x4fffd0, bossHalo: true, drops: MONSTER_DROPS.winter_boss_dragon },\n"
    "  /* v5.6.55 🌊 수변 3인방 — 크랩맨(백사장 Lv.13~18) · 머맨(얕은 여울 Lv.13~18) · 라미아(다크 연못·고대 유적 Lv.18~25) · zone_random_band */\n"
    "  crabman: { name: '크랩맨', model: 'crabman', race: 'beast', lv: 13, levelRule: 'zone_random_band', hp: 330, atk: 9, exp: 175, lumen: 21, speed: 0.5, cd: 2.2, aggro: 4.8, range: 0.82, scale: 1.0, passive: false, dot: '#ff9a4d', dotR: 8.2, tint: [1.0, 0.97, 0.94], emissive: 0x1e0c04, emInt: 0.05, metalness: 0.42, roughness: 0.36, normalScale: 1.46, rim: { top: 0xffb066, bottom: 0x4a1c0c, strength: 0.32, power: 2.3 }, aura: 0xff7a3c, drops: MONSTER_DROPS.crabman },\n"
    "  merman: { name: '머맨', model: 'merman', race: 'sea', lv: 13, levelRule: 'zone_random_band', hp: 255, atk: 10, exp: 175, lumen: 21, speed: 0.8, cd: 1.55, aggro: 5.2, range: 0.92, scale: 1.0, passive: false, dot: '#5ff0e0', dotR: 7.8, tint: [0.96, 1.0, 0.99], emissive: 0x06201c, emInt: 0.06, metalness: 0.34, roughness: 0.42, normalScale: 1.45, rim: { top: 0x8ff0e0, bottom: 0x0e3a4a, strength: 0.34, power: 2.4 }, aura: 0x35c8b8, drops: MONSTER_DROPS.merman },\n"
    "  lamia: { name: '라미아', model: 'lamia', race: 'serpent', lv: 18, levelRule: 'zone_random_band', hp: 495, atk: 9, exp: 310, lumen: 35, speed: 0.66, cd: 1.75, aggro: 5.4, range: 0.74, scale: 1.0, passive: false, dot: '#c07cff', dotR: 8.8, tint: [0.99, 0.97, 1.0], emissive: 0x1a0c2a, emInt: 0.07, metalness: 0.3, roughness: 0.36, normalScale: 1.48, rim: { top: 0xd0a0ff, bottom: 0x2e1a4a, strength: 0.36, power: 2.3 }, aura: 0xa86bff, drops: MONSTER_DROPS.lamia },\n};")

# ── 11) ① 새 태초의 섬 v2 런타임 오버레이 (존 12 · 포탈 · 안전구역 · 사망 귀환) ──
def poly_ellipse(cu, cv, ru, rv, n=16):
    return [[round(cu + ru * math.cos(2 * math.pi * i / n), 5), round(cv + rv * math.sin(2 * math.pi * i / n), 5)] for i in range(n)]

ZONES = [
    dict(id='isl_plaza', code='TP', name='① 태초 마을 원형 광장', short='태초 마을', lvMin=1, lvMax=3, terrain='plaza',
         anchors=[[0.173, 0.4914], [0.25, 0.43], [0.25, 0.575], [0.20, 0.72], [0.16, 0.30]], spawn=[0.173, 0.4914],
         pool={'slime': 480, 'goblin': 330, 'kobalt': 186, 'gold_slime': 4},
         camps=[{'u': 0.25, 'v': 0.43, 'size': 3}, {'u': 0.25, 'v': 0.575, 'size': 2}, {'u': 0.20, 'v': 0.72, 'size': 2}, {'u': 0.16, 'v': 0.30, 'size': 2}]),
    dict(id='isl_meadow_w', code='MW', name='서부 초원', short='서부 초원', lvMin=2, lvMax=4, terrain='grass',
         anchors=[[0.33, 0.33], [0.33, 0.66], [0.07, 0.20], [0.05, 0.78], [0.27, 0.16], [0.40, 0.22]], spawn=[0.33, 0.33],
         pool={'slime': 380, 'goblin': 360, 'kobalt': 240, 'gold_slime': 4},
         camps=[{'u': 0.33, 'v': 0.33, 'size': 3}, {'u': 0.33, 'v': 0.66, 'size': 2}, {'u': 0.07, 'v': 0.20, 'size': 2}, {'u': 0.05, 'v': 0.78, 'size': 2}, {'u': 0.27, 'v': 0.16, 'size': 1}]),
    dict(id='isl_meadow_n', code='MN', name='북쪽 초원 · 옥빛 샘', short='북쪽 초원', lvMin=4, lvMax=6, terrain='grass',
         anchors=[[0.395, 0.186], [0.50, 0.29], [0.50, 0.08], [0.40, 0.38], [0.33, 0.18]], spawn=[0.395, 0.186],
         pool={'goblin': 380, 'kobalt': 360, 'slime': 200, 'orc': 56, 'gold_slime': 4},
         camps=[{'u': 0.395, 'v': 0.186, 'size': 3}, {'u': 0.50, 'v': 0.29, 'size': 2}, {'u': 0.50, 'v': 0.08, 'size': 2}, {'u': 0.40, 'v': 0.38, 'size': 2}, {'u': 0.33, 'v': 0.18, 'size': 1}]),
    dict(id='isl_avenue_w', code='AW', name='중앙 대로 서부', short='대로 서부', lvMin=4, lvMax=6, terrain='road',
         anchors=[[0.34, 0.4992], [0.42, 0.4992], [0.48, 0.4992], [0.30, 0.50]], spawn=[0.42, 0.4992],
         pool={'goblin': 360, 'kobalt': 360, 'slime': 220, 'orc': 56, 'gold_slime': 4},
         camps=[{'u': 0.34, 'v': 0.4992, 'size': 3}, {'u': 0.42, 'v': 0.4992, 'size': 2}, {'u': 0.48, 'v': 0.4992, 'size': 2}, {'u': 0.30, 'v': 0.50, 'size': 1}]),
    dict(id='isl_avenue_e', code='AE', name='중앙 대로 동부', short='대로 동부', lvMin=6, lvMax=8, terrain='road',
         anchors=[[0.56, 0.4992], [0.63, 0.4992], [0.70, 0.4992], [0.78, 0.4993]], spawn=[0.63, 0.4992],
         pool={'kobalt': 320, 'orc': 300, 'poison_goblin': 220, 'hard_slime': 156, 'gold_slime': 4},
         camps=[{'u': 0.56, 'v': 0.4992, 'size': 3}, {'u': 0.63, 'v': 0.4992, 'size': 2}, {'u': 0.70, 'v': 0.4992, 'size': 2}, {'u': 0.78, 'v': 0.4993, 'size': 1}]),
    dict(id='isl_causeway', code='CW', name='동단 고딕 석교', short='고딕 석교', lvMin=8, lvMax=10, terrain='causeway',
         anchors=[[0.86, 0.4993], [0.91, 0.4993], [0.96, 0.4993], [0.83, 0.4993]], spawn=[0.90, 0.4993],
         pool={'orc': 300, 'poison_goblin': 300, 'hard_slime': 220, 'mine_kobalt': 140, 'goblin_chief': 36, 'gold_slime': 4},
         camps=[{'u': 0.86, 'v': 0.4993, 'size': 2}, {'u': 0.91, 'v': 0.4993, 'size': 2}, {'u': 0.96, 'v': 0.4993, 'size': 1}]),
    dict(id='isl_meadow_s', code='MS', name='남서 초원 · 백사장 길목', short='남서 초원', lvMin=10, lvMax=13, terrain='grass',
         anchors=[[0.44, 0.72], [0.48, 0.62], [0.40, 0.60], [0.34, 0.75], [0.50, 0.78]], spawn=[0.44, 0.72],
         pool={'mine_kobalt': 260, 'poison_goblin': 260, 'hobgoblin': 200, 'orc': 180, 'hard_slime': 96, 'gold_slime': 4},
         camps=[{'u': 0.44, 'v': 0.72, 'size': 3}, {'u': 0.48, 'v': 0.62, 'size': 2}, {'u': 0.40, 'v': 0.60, 'size': 2}, {'u': 0.34, 'v': 0.75, 'size': 1}]),
]
COASTAL = json.load(open('/workspace/work/aden-idle-rpg/design_20270102_coastal_3_monsters/coastal_3_defs.json', encoding='utf-8'))
CZ = {z['id']: z for z in COASTAL['islandV2']['proposedZones']}
for zid in ['south_beach', 'shallow_lagoon', 'dark_pond', 'se_ruins', 'ne_ruins']:
    z = CZ[zid]
    anchors = [list(a) for a in z['anchors']]
    camps = [dict(c) for c in z['camps']]
    if zid == 'ne_ruins':
        # v5.6.55: 새 최소 마스크에서 (0.7744,0.2848)는 북동 유적 기둥 walk=0 → 옆 빈 포석 (0.765,0.275) walk=1 로 교정
        anchors = [[0.765, 0.275] if abs(a[0] - 0.7744) < 1e-6 else a for a in anchors]
        camps = [{'u': 0.765, 'v': 0.275, 'size': c['size']} if abs(c['u'] - 0.7744) < 1e-6 else c for c in camps]
    ZONES.append(dict(id=z['id'], code=z['code'], name=z['name'], short=z['short'], lvMin=z['lvMin'], lvMax=z['lvMax'],
                      terrain=z.get('terrain'), anchors=anchors, spawn=list(z['spawn']), pool=dict(z['pool']), camps=camps))

safe_poly = poly_ellipse(0.173, 0.4914, 0.118, 0.21, 18)
overlay_js = r'''
/* ═════════════ v5.6.55 — ① 새 태초의 섬 v2 (SPAN 22 · 4K/2.5K/1K 363타일 · 4224×2376 최소 마스크 · 수관 19 실루엣) ═════════════
   · 존 12개 = 본토 7 (Lv.1~13 · 기존 슬라임~홉고블린 계보) + 수변 3인방 존 5 (남부 백사장 Lv.13~18 · 남동 얕은 여울 Lv.13~18 · 다크 연못 Lv.18~22 · 남동 유적 Lv.18~21 · 북동 유적 Lv.21~25)
   · 포탈 3시 동단 고딕 석교 (1.000, 0.4993) ↔ 🌉 끝없는 대교 9시 서단 (0.000, 0.500) Δ5.997h · ② 지하묘지 계단 (0.6302, 0.1045)
   · 안전구역 taecho_town = 서쪽 원형 광장 + 오픈 부스 3개 (베스·톰·보브) · 사망 귀환 = 광장 중심 (0.173, 0.4914) */
(function () {
  try {
    var M = CONT.maps || {};
    if (M.island) {
      var I = M.island;
      I.W = 27104; I.H = 15246; I.SPAN = 22; I.cols = 11; I.rows = 11; I.maskW = 4224; I.maskH = 2376; I.navDS = 12; I.navClear = 4;
      I.asset = 'assets/maps/island_v2/'; I.mmSrc = 'assets/maps/island_v2/minimap.jpg';
      I.fog = 1650;
      I.spawn = [0.173, 0.4914];
      I.zones = __ZONES__;
      I.portals = [
        { id: 'to_highway', kind: 'boundary', target: 'bridge', u: 1.0, v: 0.4993, r: 650, label: '① 3시 동단 고딕 석교 (→ 🌉 끝없는 대교 9시 서단)', arrive: { map: 'bridge', u: 0.030, v: 0.500 } },
        { id: 'to_catacomb', kind: 'catacomb', target: 'catacomb', u: 0.6302, v: 0.1045, r: 650, label: '② 잿빛 지하묘지 계단 입구' }
      ];
      I.bosses = [{ kind: 'goblin_warchief', name: '고블린 대족장', role: 'mini_boss', zone: 'isl_meadow_n', u: 0.50, v: 0.29 }];
      I.safeZones = [{ id: 'taecho_town', name: '① 태초 마을 · 원형 광장', poly: __SAFE__, respawn: [0.173, 0.4914] }];
      if (CONT.deathRespawn && CONT.deathRespawn.island) { var E = CONT.deathRespawn.island; E.zone = 'taecho_town'; E.u = 0.173; E.v = 0.4914; E.name = '① 태초 마을 원형 광장'; }
      if (Array.isArray(CONT.portals)) CONT.portals.forEach(function (p) {
        if (p.map === 'island' && p.id === 'to_highway') { p.u = 1.0; p.v = 0.4993; p.r = 650; p.arrive = { map: 'bridge', u: 0.030, v: 0.500 }; p.label = '① 3시 동단 고딕 석교 (→ 🌉 끝없는 대교 9시 서단)'; }
        if (p.map === 'island' && p.id === 'to_catacomb') { p.u = 0.6302; p.v = 0.1045; p.r = 650; p.label = '② 잿빛 지하묘지 계단 입구'; }
        if (p.map === 'bridge' && p.id === 'to_island') { p.u = 0.0; p.v = 0.500; p.arrive = { map: 'island', u: 0.970, v: 0.4993 }; }
      });
    }
    window.__JIU_CONT_OVERLAY_5655__ = { island: !!M.island, zones: (M.island && M.island.zones ? M.island.zones.length : 0), span: (M.island ? M.island.SPAN : null), at: Date.now() };
  } catch (e) { try { (window.__errors = window.__errors || []).push('cont5655:' + (e && e.message)); } catch (e2) {} }
})();
'''
overlay_js = overlay_js.replace('__ZONES__', json.dumps(ZONES, ensure_ascii=False, separators=(',', ':'))).replace('__SAFE__', json.dumps(safe_poly, separators=(',', ':')))
anchor = "const CONT_KEYS = CONT.keys;"
rep(anchor, overlay_js.strip() + "\n" + anchor)

# ── 12) 첨탑 정본 v2 — 등대지기 Lv.15 게이트 · 알림 반경 1.2wu(180s 쿨) · def 8 ──
rep("  function v5653GateSealed() { return v5653PlayerLv() < 25; }",
    "  function v5653GateSealed() { return v5653PlayerLv() < 15; }   /* v5.6.55 #92768 정본 v2: 봉인 기준 Lv.25 → Lv.15 (대교 입장 Lv.15~20 도전 가능) */")
rep("        hp: 8200, atk: 40, exp: 1100, lumen: 600, speed: 0.52, cd: 1.9, aggro: 9.8, range: 0.95, scale: 1.12,",
    "        hp: 8200, atk: 40, def: 8, exp: 1100, lumen: 600, speed: 0.52, cd: 1.9, aggro: 9.8, range: 0.95, scale: 1.12,   /* v5.6.55 정본 v2: 선택 필드 def 8 (피해당 6.4 감산 · 미지원 엔진이면 무시) */")
rep("if (state.v5653GateBlocked === 1) toast('봉인된 문지기 — Lv.25 이상부터 도전할 수 있습니다', ''); return 0; } } catch (err) {}",
    "if (state.v5653GateBlocked === 1) { var _lvG = v5653PlayerLv(); toast('🔒 Lv.15+ 봉인 — 등대지기 (현재 Lv.' + _lvG + ')', ''); } return 0; } } catch (err) {}")
rep("          if (sealed && karinaUnit && Math.hypot(karinaUnit.x - gb.x, karinaUnit.z - gb.z) < 3.4) {\n            var nowms = Date.now();\n            if (nowms - _tSealToast > 12000) { _tSealToast = nowms; try { toast('봉인된 문지기 등대지기 — Lv.25 이상부터 도전할 수 있습니다 · 심연의 첨탑 1F는 Lv.35+', ''); } catch (eT) {} }",
    "          if (sealed && karinaUnit && Math.hypot(karinaUnit.x - gb.x, karinaUnit.z - gb.z) < 1.2) {   /* v5.6.55 정본 v2: 알림 반경 1.2wu (230.4 mask px · 도로 진입 0) · 180초 쿨 */\n            var nowms = Date.now();\n            if (nowms - _tSealToast > 180000) { _tSealToast = nowms; try { toast('🔒 Lv.15+ 봉인 — 등대지기 (현재 Lv.' + v5653PlayerLv() + ')', ''); } catch (eT) {} }")
rep("  /* ─────────── 3) 등대지기 Lv.25 문지기 — Lv.25 미만 ??? 이름표 · 비선공/무적 · 봉인 안내 ─────────── */",
    "  /* ─────────── 3) 등대지기 Lv.25 문지기 — Lv.15 미만 ??? 이름표 · 비선공/무적 · 봉인 안내 (v5.6.55 정본 v2) ─────────── */")

# ── 13) 첨쩜·첨벙: island_v2 얕은 여울 splash_mask ─────────────────────────
rep("    if (mapKey === 'cherry_path') key = 'assets/maps/cherry_v3/splash_mask.png?v=5655';\n    else if (mapKey === 'fairy_forest') key = 'assets/maps/fairy_v2/splash_mask.png?v=5655';",
    "    if (mapKey === 'cherry_path') key = 'assets/maps/cherry_v3/splash_mask.png?v=5655';\n    else if (mapKey === 'fairy_forest') key = 'assets/maps/fairy_v2/splash_mask.png?v=5655';\n    else if (mapKey === 'island') key = 'assets/maps/island_v2/splash_mask.png?v=5655';   /* v5.6.55: ① 새 태초의 섬 v2 남동 얕은 여울·북쪽 샘·개울 (6.58% · walk=1 전용) */")

# ── 14) env_alive 배선 — v5653Tick 안(카리나 VFX tick 뒤) attach(22, 12.375) · tick(dt) · 맵 이탈 dispose ──
old_tick_anchor = "    /* v5.6.54: ① 태초의 섬 재회 대사 40줄 — 베스·톰·보브·아린·이린·세아·카리나 (novice/lighthouse/tower_return) */\n    try { if (typeof window.v5654ReunionTick === 'function') window.v5654ReunionTick(dt, t); } catch (eRu54) {}\n"
new_tick_anchor = old_tick_anchor + """    /* v5.6.55: ① 새 태초의 섬 v2 — 다크 반딧불 + 백사장 파도 포말 env_alive (단일 Points 1 드로우콜 · 맵 아핀 정합) */
    try {
      var api55e = window.JIU_ISLAND_V2_ENV_ALIVE;
      if (api55e) {
        if (state.map === 'island' && state.view === 'battle') {
          if (!state._v5655EnvAttached && typeof scene !== 'undefined' && scene) {
            api55e.attach(scene, 22.0, 12.375);
            state._v5655EnvAttached = true;
          }
          if (state._v5655EnvAttached && typeof window.v5655EnvAlign === 'function') window.v5655EnvAlign(api55e);
          if (state._v5655EnvAttached) api55e.tick(dt);
        } else if (state._v5655EnvAttached) {
          api55e.dispose(); state._v5655EnvAttached = false;
        }
      }
    } catch (eFx55) {}
"""
rep(old_tick_anchor, new_tick_anchor)

open(IDX, 'w', encoding='utf-8').write(s)
print('v5.6.55 core patch OK — index.html', orig_len, '->', len(s))
