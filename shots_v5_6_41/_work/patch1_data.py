#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.41 patch 1 — 데이터: 설원 Lv.30~45 · 전용 3D 몹 6종 + 루루 v5 + 백야의 빙룡 · 블리자드/기사 신규 3종 스킬 · 직업 통합 · 세공 확률 · 오프라인 던전"""
import re, json, io, os
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
s = open(P, encoding='utf-8').read()

def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, f'[{tag}] {n} != {cnt} :: {old[:120]!r}'
    s = s.replace(old, new)
    print('ok', tag)

# ══════════════════════════════════════════════════════════════════
# 1) 백야의 설원 JS — Lv.30~45 (30-33/33-36/36-39/39-42/42-45) + 전용 몹 풀 + 빙룡 보스
# ══════════════════════════════════════════════════════════════════
WJ = ROOT + '/assets/jiu3d_winter_field_v5640.js'
w = open(WJ, encoding='utf-8').read()
m = re.search(r'window\.JIU_WINTER = (\{.*\});', w, re.S)
assert m, 'JIU_WINTER json'
d = json.loads(m.group(1))
W = d['maps']['winter_field']
levels = {'wf_trail': (30, 33), 'wf_band': (33, 36), 'wf_south': (36, 39), 'wf_ring': (39, 42), 'wf_lake': (42, 45)}
pools = {
  'wf_trail': {'snowfield_kobold': 320, 'frost_fang_wolf': 260, 'blizzard_spirit': 90},
  'wf_band':  {'snowfield_kobold': 240, 'frost_fang_wolf': 240, 'frost_crystal_golem': 150, 'blizzard_spirit': 130},
  'wf_south': {'frost_fang_wolf': 230, 'frost_crystal_golem': 200, 'blizzard_spirit': 160, 'snowfield_troll': 90},
  'wf_ring':  {'frost_crystal_golem': 220, 'snowfield_troll': 160, 'white_yeti': 120, 'blizzard_spirit': 120},
  'wf_lake':  {'snowfield_troll': 180, 'white_yeti': 160, 'frost_crystal_golem': 160, 'frost_fang_wolf': 140},
}
for z in W['zones']:
    lo, hi = levels[z['id']]
    z['lvMin'] = lo; z['lvMax'] = hi
    z['pool'] = pools[z['id']]
W['bosses'] = [{"kind": "winter_boss_dragon", "name": "백야의 빙룡", "role": "region_boss", "zone": "wf_lake", "u": 0.4996, "v": 0.305,
                "note": "원형 제단 광장 · 빙결 호수 중앙 — scale 8.630× (날개폭 8.43m · 높이 4.29m)"}]
d['version'] = 'v5641'
d['lvRange'] = '30~45'
head = w[:m.start()]
head = head.replace('Lv.46~58', 'Lv.30~45').replace('v5.6.40', 'v5.6.41 (v5.6.40 필드 + v5.6.41 Lv.30~45 하향·전용 3D 6종·빙룡)')
head = head.replace('기존 3D 몹 6종을 설원 라인업 스탠드인으로 배치 (전용 3D 6종 + 루루 + 백야의 빙룡은 v5.6.41 Tripo 배치)',
                    'v5.6.41: 전용 3D 몹 6종(서리이빨 늑대·설원 코볼트·빙결 수정 골렘·설원의 트롤·눈보라 정령·백색 설인) + 백야의 빙룡(8.630×) + 루루 v5 실투입 · 권장 Lv.30~45')
open(WJ, 'w', encoding='utf-8').write(head + 'window.JIU_WINTER = ' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('ok winter js')

# ══════════════════════════════════════════════════════════════════
# 2) 여정 휠 소문 JSON — 설원 3줄 추가 (Lv.30 유저가 ±5 필터에서 바로 봄)
# ══════════════════════════════════════════════════════════════════
RJ = ROOT + '/assets/story_v5638/rumor_wheel_lines.json'
rj = json.load(open(RJ, encoding='utf-8'))
if not any(x['id'] == 'rw_32' for x in rj['rumors']):
    rj['rumors'] += [
      {"id": "rw_31", "zoneId": "wf_trail", "mapKey": "winter_field", "zoneName": "전환 길 남단 · 오솔길 입구", "category": "사냥터", "isBossRumor": False,
       "title": "서리가 내리는 오솔길 입구", "speaker": "안개숲 약초지기", "speakerType": "npc",
       "line": "요정숲 북쪽 숲길을 넘으면 발끝부터 서리가 내려앉는대. 눈이 발목까지 차오르기 전에 돌아오라던데, 그 너머에도 길은 이어진다더군.",
       "recommendedLvMeta": {"min": 30, "max": 33, "display": "Lv.30~33"}},
      {"id": "rw_32", "zoneId": "wf_south", "mapKey": "winter_field", "zoneName": "빙결 호수 남측 · 광장 하단 림", "category": "사냥터", "isBossRumor": False,
       "title": "화로 기둥 사이 얼어붙은 호숫가", "speaker": "설원 순찰자", "speakerType": "rumor",
       "line": "제단 광장 남쪽 화로 여섯 기 사이로 평평한 얼음이 이어져 있어. 얼음 위에선 발소리가 낮게 울려서, 눈보라 정령이 먼저 고개를 돌린다더군.",
       "recommendedLvMeta": {"min": 36, "max": 39, "display": "Lv.36~39"}},
      {"id": "rw_33", "zoneId": "wf_lake", "mapKey": "winter_field", "zoneName": "빙결 호수 · 제단 서리 문양", "category": "보스", "isBossRumor": True, "bossName": "백야의 빙룡",
       "title": "빙결 호수 제단 아래 잠든 거대한 날개", "speaker": "청빙 오브를 굴리던 작은 마법사", "speakerType": "rumor",
       "line": "호수 한가운데 서리 문양은 얼음이 아니라 거대한 무언가의 등비늘이라고들 해. 제단 위에 오래 서 있지 마, 눈보라가 걷히는 순간 하늘이 가려질 테니.",
       "recommendedLvMeta": {"min": 42, "max": 45, "display": "Lv.42~45"}},
    ]
    c = rj.get('counts', {})
    c['total'] = len(rj['rumors']); c['uniqueTitles'] = len(rj['rumors']); c['uniqueSpeakers'] = len(set(x['speaker'] for x in rj['rumors']))
    bc = c.setdefault('byCategory', {}); bc['사냥터'] = sum(1 for x in rj['rumors'] if x['category'] == '사냥터'); bc['보스'] = sum(1 for x in rj['rumors'] if x['category'] == '보스')
    bt = c.setdefault('bySpeakerType', {}); bt['rumor'] = sum(1 for x in rj['rumors'] if x['speakerType'] == 'rumor'); bt['npc'] = sum(1 for x in rj['rumors'] if x['speakerType'] == 'npc')
    c['bossRumorCount'] = sum(1 for x in rj['rumors'] if x.get('isBossRumor'))
    c['uniqueZoneIds'] = len(set(x['zoneId'] for x in rj['rumors']))
    rj['wheel']['position'] = 'AUTO 바로 옆 ([물약] · [AUTO] · [여정] · [아지트])'
    rj['summary'] = rj['summary'].replace('소문 30선', '여정 33선') + ' v5.6.41: 백야의 설원 Lv.30~45 3줄 추가(사냥터 2 · 보스 1).'
    json.dump(rj, open(RJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok rumor json', len(rj['rumors']))
else:
    print('skip rumor json')

# ══════════════════════════════════════════════════════════════════
# 3) index.html — 버전 · 캐시버스팅 · 설원 문구
# ══════════════════════════════════════════════════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.40 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.41 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.40</span>', '<span class="hud-badge">3D · v5.6.41</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.40</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.41</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.40 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.40 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.41 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.41 · ' + label);", 1, 'doc title')
for a, b in [('assets/jiu3d_lumen_dungeon_v5632.js?v=5640', 'assets/jiu3d_lumen_dungeon_v5632.js?v=5641'),
             ('assets/jiu3d_gear_dungeon_v5633.js?v=5640', 'assets/jiu3d_gear_dungeon_v5633.js?v=5641'),
             ('assets/jiu3d_spider_dungeon_v5639.js?v=5640', 'assets/jiu3d_spider_dungeon_v5639.js?v=5641'),
             ('assets/jiu3d_winter_field_v5640.js?v=5640', 'assets/jiu3d_winter_field_v5640.js?v=5641'),
             ('assets/jiu3d_continent_v5621.js?v=5640', 'assets/jiu3d_continent_v5621.js?v=5641'),
             ('assets/env_alive_module_v1.js?v=5640', 'assets/env_alive_module_v1.js?v=5641'),
             ('assets/auto_ai_15/jiu3d_auto_ai_15.js?v=5640', 'assets/auto_ai_15/jiu3d_auto_ai_15.js?v=5641'),
             ('assets/jiu3d_winter_story_v5640.js?v=5640', 'assets/jiu3d_winter_story_v5640.js?v=5641')]:
    rep(a, b, 1, 'q ' + a[-40:])

rep("toast('🌨️ 백야의 설원 진입 — Lv.46~58', 'teal');", "toast('🌨️ 백야의 설원 진입 — Lv.30~45', 'teal');", 1, 'winter toast')
rep("sub: 'Lv.46~58 · 15×15 · 빙결 호수·제단 광장'", "sub: 'Lv.30~45 · 15×15 · 빙결 호수·제단 광장'", 1, 'winter worldmap sub')
rep("/* v5.6.40: 🌨️ 백야의 설원 15×15 — 5구역 (전환 길 입구→중단→빙결 호수 남측→제단 광장 링→빙결 호수 아레나) Lv.46~58 */",
    "/* v5.6.41: 🌨️ 백야의 설원 15×15 — 5구역 Lv.30~45 (30~33 / 33~36 / 36~39 / 39~42 / 42~45) · 전용 3D 몹 6종 + 백야의 빙룡 */", 1, 'winter comment')

# MAP_DEFS.winter_field — 전용 3D 몹 6종 + 빙룡 + 루루
rep("""    models: ['werewolf', 'kobalt', 'crystal_sprite', 'abyssal_troll', 'mist_fae', 'ogre'],
    mmFilter: 'saturate(.94) brightness(.98) contrast(1.05)',
    mmTint: null,
    pool: { werewolf: 240, kobalt: 220, crystal_sprite: 180, abyssal_troll: 140, mist_fae: 140, ogre: 120 },""",
"""    models: ['frost_fang_wolf', 'snowfield_kobold', 'frost_crystal_golem', 'snowfield_troll', 'blizzard_spirit', 'white_yeti', 'winter_boss_dragon', 'lulu_v5'],   // v5.6.41: 설원 전용 3D 몹 6종 + 백야의 빙룡(8.630×) + 루루 v5
    mmFilter: 'saturate(.94) brightness(.98) contrast(1.05)',
    mmTint: null,
    pool: { frost_fang_wolf: 240, snowfield_kobold: 230, frost_crystal_golem: 180, snowfield_troll: 150, blizzard_spirit: 150, white_yeti: 120 },""", 1, 'winter mapdef models')

# ══════════════════════════════════════════════════════════════════
# 4) MODELS · MODEL_KEYS · RIGGED_KEYS · MOTION_CLASS
# ══════════════════════════════════════════════════════════════════
anchor = "\n};\nconst MODEL_KEYS = ["
assert s.count(anchor) == 1
NEW_MODELS = """
  /* v5.6.41 🌨️ 백야의 설원 전용 3D 몹 6종 + 루루 v5 + 백야의 빙룡 (Tripo H3.5 20k · 자동 리깅 · 0 크레딧 추가 · 원본 무손실 복사) */
  frost_fang_wolf:     { key: 'frost_fang_wolf',     label: '서리이빨 늑대',   short: '서리이빨 늑대', sex: 'm', grade: 'monster', cm: 259,  base: 1.6188, nativeH: 0.621,  halfW: 0.500, rigged: true, eager: false, url: 'assets/frost_fang_wolf_h35_opt.glb',     bytes: 1499100, tris: 19380 },
  snowfield_kobold:    { key: 'snowfield_kobold',    label: '설원 코볼트',     short: '설원 코볼트',   sex: 'm', grade: 'monster', cm: 128,  base: 0.8000, nativeH: 0.979,  halfW: 0.379, rigged: true, eager: false, url: 'assets/snowfield_kobold_h35_opt.glb',    bytes: 1241904, tris: 19184 },
  frost_crystal_golem: { key: 'frost_crystal_golem', label: '빙결 수정 골렘',  short: '빙결 골렘',     sex: 'm', grade: 'monster', cm: 232,  base: 1.4500, nativeH: 0.977,  halfW: 0.465, rigged: true, eager: false, url: 'assets/frost_crystal_golem_h35_opt.glb', bytes: 1099092, tris: 19926 },
  snowfield_troll:     { key: 'snowfield_troll',     label: '설원의 트롤',     short: '설원 트롤',     sex: 'm', grade: 'monster', cm: 236,  base: 1.4750, nativeH: 0.981,  halfW: 0.472, rigged: true, eager: false, url: 'assets/snowfield_troll_h35_opt.glb',     bytes: 1236728, tris: 19460 },
  blizzard_spirit:     { key: 'blizzard_spirit',     label: '눈보라 정령',     short: '눈보라 정령',   sex: 'f', grade: 'monster', cm: 136,  base: 0.8500, nativeH: 0.981,  halfW: 0.349, rigged: true, eager: false, url: 'assets/blizzard_spirit_h35_opt.glb',     bytes: 1122256, tris: 19126 },
  white_yeti:          { key: 'white_yeti',          label: '백색 설인',       short: '백색 설인',     sex: 'm', grade: 'monster', cm: 252,  base: 1.5750, nativeH: 0.984,  halfW: 0.472, rigged: true, eager: false, url: 'assets/white_yeti_h35_opt.glb',          bytes: 1506884, tris: 18906 },
  lulu_v5:             { key: 'lulu_v5',             label: '루루',            short: '루루',          sex: 'f', grade: 'monster', cm: 148,  base: 0.9250, nativeH: 0.9794, halfW: 0.279, rigged: true, eager: false, url: 'assets/lulu_v5_h35_opt.glb',            bytes: 1144368, tris: 19610 },
  winter_boss_dragon:  { key: 'winter_boss_dragon',  label: '백야의 빙룡',     short: '백야의 빙룡',   sex: 'm', grade: 'monster', cm: 1381, base: 8.6300, nativeH: 0.4975, halfW: 0.500, rigged: true, eager: false, url: 'assets/winter_boss_dragon_h35_opt.glb',  bytes: 1262972, tris: 19950 },"""
s = s.replace(anchor, NEW_MODELS + anchor)
print('ok MODELS')

rep("'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll', 'minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet'];   // v5.6.32: 루멘 1~3층 맨손 4종",
    "'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll', 'minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet', 'frost_fang_wolf', 'snowfield_kobold', 'frost_crystal_golem', 'snowfield_troll', 'blizzard_spirit', 'white_yeti', 'lulu_v5', 'winter_boss_dragon'];   // v5.6.41: 설원 전용 3D 6종 + 루루 v5 + 백야의 빙룡 · v5.6.32: 루멘 1~3층 맨손 4종", 1, 'MODEL_KEYS')
rep("'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll', 'minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet'];   // v5.6.32: 루멘 맨손 4종 (65본) · v5.6.33",
    "'dwarf_raider', 'imp_blacksmith', 'lizardman_spearman', 'abyssal_troll', 'minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet', 'frost_fang_wolf', 'snowfield_kobold', 'frost_crystal_golem', 'snowfield_troll', 'blizzard_spirit', 'white_yeti', 'lulu_v5', 'winter_boss_dragon'];   // v5.6.41: 설원 전용 3D 6종 + 루루 v5 + 백야의 빙룡(8.630×) · v5.6.32: 루멘 맨손 4종 (65본) · v5.6.33", 1, 'RIGGED_KEYS')
rep("  werewolf: 'boss', morgas: 'melee', arin: 'mage', irin: 'mage',\n};",
    "  werewolf: 'boss', morgas: 'melee', arin: 'mage', irin: 'mage',\n  /* v5.6.41 — 백야의 설원 전용 6종 + 빙룡(boss) + 루루 */\n  frost_fang_wolf: 'beast', snowfield_kobold: 'beast', frost_crystal_golem: 'boss', snowfield_troll: 'boss', blizzard_spirit: 'boss', white_yeti: 'boss', lulu_v5: 'mage', winter_boss_dragon: 'boss',\n};", 1, 'MOTION_CLASS')
rep("const HD_SKIP_KEYS = { arin: 1, irin: 1, abyssal_ogre_king: 1 };", "const HD_SKIP_KEYS = { arin: 1, irin: 1, abyssal_ogre_king: 1, lulu_v5: 1 };", 1, 'HD_SKIP_KEYS')

# ── MONSTER_DROPS (설원 6종 + 빙룡) ──
anchor_drop = "  glow_larva: {\"gearPct\": 1.9,"
assert s.count(anchor_drop) == 1
NEW_DROPS = """  /* v5.6.41 — 백야의 설원 전용 몹 6종 + 백야의 빙룡 */
  frost_fang_wolf: {"gearPct": 2.9, "scrollPct": 1.2, "stonePct": 1.0, "redPotionPct": 4.6, "bluePotionPct": 2.5, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  snowfield_kobold: {"gearPct": 2.9, "scrollPct": 1.2, "stonePct": 1.0, "redPotionPct": 4.6, "bluePotionPct": 2.5, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  frost_crystal_golem: {"gearPct": 3.3, "scrollPct": 1.4, "stonePct": 1.2, "redPotionPct": 5.0, "bluePotionPct": 2.7, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  snowfield_troll: {"gearPct": 3.4, "scrollPct": 1.45, "stonePct": 1.2, "redPotionPct": 5.1, "bluePotionPct": 2.8, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  blizzard_spirit: {"gearPct": 3.1, "scrollPct": 1.3, "stonePct": 1.2, "redPotionPct": 4.9, "bluePotionPct": 2.8, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  white_yeti: {"gearPct": 3.6, "scrollPct": 1.5, "stonePct": 1.3, "redPotionPct": 5.2, "bluePotionPct": 2.9, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  winter_boss_dragon: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 3, "stone": 4}, "extra": {"gearPct": 45, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 3}},
"""
s = s.replace(anchor_drop, NEW_DROPS + anchor_drop)
print('ok MONSTER_DROPS')

# ── ENEMY_DEFS (설원 6종 + 빙룡) ──
anchor_ed = "\n};\n/* v5.4: 몬스터 기본 속도 상향 (+22%)"
assert s.count(anchor_ed) == 1
NEW_ED = """
  /* v5.6.41 🌨️ 백야의 설원 전용 3D 몹 6종 (Lv.30~45 스탯 정합) + 백야의 빙룡(보스 · 8.630×) */
  frost_fang_wolf: { name: '서리이빨 늑대', model: 'frost_fang_wolf', race: 'beast', lv: 30, levelRule: 'max_zone_min', hp: 940, atk: 27, exp: 150, lumen: 90, speed: 0.95, cd: 1.45, aggro: 5.4, range: 0.62, scale: 1.0, passive: false, dot: '#bfe6ff', dotR: 7.6, tint: [1.0, 1.0, 1.0], emissive: 0x0a1a2a, emInt: 0.06, normalScale: 1.45, rim: { top: 0xcfeaff, bottom: 0x24507a, strength: 0.34, power: 2.4 }, aura: 0x8fc8ff, drops: MONSTER_DROPS.frost_fang_wolf },
  snowfield_kobold: { name: '설원 코볼트', model: 'snowfield_kobold', race: 'kobalt', lv: 30, levelRule: 'max_zone_min', hp: 860, atk: 26, exp: 150, lumen: 88, speed: 0.86, cd: 1.6, aggro: 5.2, range: 0.62, scale: 1.0, passive: false, dot: '#cfe4ff', dotR: 7.4, tint: [1.0, 1.0, 1.0], emissive: 0x0a1626, emInt: 0.05, normalScale: 1.42, rim: { top: 0xd6e6ff, bottom: 0x263450, strength: 0.30, power: 2.4 }, aura: 0x9fb8e0, drops: MONSTER_DROPS.snowfield_kobold },
  frost_crystal_golem: { name: '빙결 수정 골렘', model: 'frost_crystal_golem', race: 'spirit', lv: 33, levelRule: 'max_zone_min', hp: 1650, atk: 33, exp: 205, lumen: 120, speed: 0.52, cd: 2.15, aggro: 4.9, range: 0.80, scale: 1.0, passive: false, dot: '#8fd8ff', dotR: 9.0, tint: [1.0, 1.0, 1.0], emissive: 0x0a1c30, emInt: 0.08, normalScale: 1.48, metalness: 0.45, roughness: 0.32, rim: { top: 0xc8f4ff, bottom: 0x1c4a8c, strength: 0.42, power: 2.2 }, aura: 0x8fd8ff, drops: MONSTER_DROPS.frost_crystal_golem },
  snowfield_troll: { name: '설원의 트롤', model: 'snowfield_troll', race: 'giant', lv: 36, levelRule: 'max_zone_min', hp: 2250, atk: 37, exp: 260, lumen: 148, speed: 0.60, cd: 2.1, aggro: 5.5, range: 0.86, scale: 1.0, passive: false, dot: '#a8e0ff', dotR: 9.4, tint: [1.0, 1.0, 1.0], emissive: 0x0c1a2a, emInt: 0.06, normalScale: 1.48, rim: { top: 0xb8e8ff, bottom: 0x2a4258, strength: 0.36, power: 2.3 }, aura: 0x8fd0f0, drops: MONSTER_DROPS.snowfield_troll },
  blizzard_spirit: { name: '눈보라 정령', model: 'blizzard_spirit', race: 'spirit', lv: 33, levelRule: 'max_zone_min', hp: 1280, atk: 31, exp: 195, lumen: 115, speed: 0.58, cd: 1.8, aggro: 5.0, range: 0.66, scale: 1.0, passive: false, dot: '#9fe8ff', dotR: 7.8, tint: [1.0, 1.0, 1.0], emissive: 0x0a2636, emInt: 0.10, normalScale: 1.42, rim: { top: 0xd8f6ff, bottom: 0x1c5a7a, strength: 0.44, power: 2.2 }, aura: 0x9fe8ff, drops: MONSTER_DROPS.blizzard_spirit },
  white_yeti: { name: '백색 설인', model: 'white_yeti', race: 'giant', lv: 39, levelRule: 'max_zone_min', hp: 3050, atk: 42, exp: 330, lumen: 180, speed: 0.66, cd: 2.05, aggro: 5.6, range: 0.90, scale: 1.0, passive: false, dot: '#e8f6ff', dotR: 9.8, tint: [1.0, 1.0, 1.0], emissive: 0x101a26, emInt: 0.05, normalScale: 1.50, rim: { top: 0xeaf6ff, bottom: 0x3a5068, strength: 0.38, power: 2.3 }, aura: 0xcfe8ff, drops: MONSTER_DROPS.white_yeti },
  winter_boss_dragon: { name: '백야의 빙룡', model: 'winter_boss_dragon', race: 'dragon', lv: 45, levelRule: 'boss_level', hp: 46000, atk: 128, exp: 6200, lumen: 3200, speed: 0.50, cd: 2.5, aggro: 11.5, range: 1.30, scale: 1.0, boss: true, legend: true, passive: false, dot: '#9fe8ff', dotR: 12.0, tint: [1.0, 1.0, 1.0], emissive: 0x0a2238, emInt: 0.10, normalScale: 1.55, metalness: 0.35, roughness: 0.42, rim: { top: 0xd8f4ff, bottom: 0x1c4a8c, strength: 0.50, power: 2.1 }, aura: 0x8fd8ff, aura2: 0x4fffd0, bossHalo: true, drops: MONSTER_DROPS.winter_boss_dragon },"""
s = s.replace(anchor_ed, NEW_ED + anchor_ed)
print('ok ENEMY_DEFS')

# 보스 레벨 공식 + 지역 티어 + 등장음
rep("abyssal_broodmother_boss: [30, 5] };", "abyssal_broodmother_boss: [30, 5], winter_boss_dragon: [42, 3] };   /* v5.6.41: 백야의 빙룡 Lv.45 고정 (42+3) */", 1, 'V5629_BOSS_LEVEL')
rep("const CONT_BOSS_TIER = { island: 1, catacomb: 2, silver_citadel: 3, fairy_forest: 4 };", "const CONT_BOSS_TIER = { island: 1, catacomb: 2, silver_citadel: 3, fairy_forest: 4, winter_field: 4 };   /* v5.6.41: 백야의 빙룡 = ④ 안개숲 tier (16시간) */", 1, 'CONT_BOSS_TIER')
rep("const SFX_CONT_BOSS = { lighthouse_keeper: 'boss_horn_lighthouse', bugbear_warlord: 'boss_roar_bugbear', grove_warden_boss: 'boss_chime_grove' };",
    "const SFX_CONT_BOSS = { lighthouse_keeper: 'boss_horn_lighthouse', bugbear_warlord: 'boss_roar_bugbear', grove_warden_boss: 'boss_chime_grove', winter_boss_dragon: 'boss_chime_grove' };", 1, 'SFX_CONT_BOSS')

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
