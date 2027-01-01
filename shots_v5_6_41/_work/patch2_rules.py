#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.41 patch 2 — 스킬(블리자드 + 기사 신규 3종) · 직업 통합(마법사) · 세공 확률/0줄 · 오프라인 던전 시간"""
P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = open(P, encoding='utf-8').read()

def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, f'[{tag}] {n} != {cnt} :: {old[:140]!r}'
    s = s.replace(old, new)
    print('ok', tag)

# ══════════════════════════════════════════════════════════════════
# A) 기사·검사 신규 3종 + 전설 「블리자드」
# ══════════════════════════════════════════════════════════════════
rep("""desc: '한 방 묵직하게 내려치기 — 기사의 시작 · 대검 0.68~0.76u · 일반 스킬북', bookId: 'book_s_strike', sheet: 'common_smash_sheet_4x4.webp', sheetSize: 0.75 },""",
"""desc: '한 방 묵직하게 내려치기 — 기사의 시작 · 대검 0.68~0.76u · 일반 스킬북', bookId: 'book_s_strike', sheet: 'common_smash_sheet_4x4.webp', sheetSize: 0.75 },
  /* v5.6.41 #83511 — 기사·검사 신규 공용 3종: 일반 「횡베기」 */
  { id: 'cleave', name: '횡베기', tier: 'common', jobText: '기사·검사', jobs: ['기사·검사'], icon: 'assets/icons/icon_cleave.webp?v=5641', mp: 6, cdSec: 5, mult: 1.25, radius: 0.95, splash: 0.85, desc: '검을 왼쪽으로 당겨 수평 부채꼴로 쓸어베기 — 1.25× · 전방 부채꼴 0.95u · 일반 스킬북', bookId: 'book_s_cleave', sheet: 'cleave_sweep_4x4_sheet.webp', sheetSize: 0.95 },""", 1, 'skill cleave')

rep("""desc: '창을 반 바퀴 돌려 후려치는 2연 창격 · 1.45×(2타) · 전방 1.8u · 매직 스킬북', bookId: 'book_s_new_whirl_spear', sheet: 'magic_whirl_spear_sheet_4x4.webp', sheetSize: 1.05 },""",
"""desc: '창을 반 바퀴 돌려 후려치는 2연 창격 · 1.45×(2타) · 전방 1.8u · 매직 스킬북', bookId: 'book_s_new_whirl_spear', sheet: 'magic_whirl_spear_sheet_4x4.webp', sheetSize: 1.05 },
  /* v5.6.41 #83511·#83524 — 기사·검사 신규 공용 3종: 매직 「돌진 베기」 (방패 0%) */
  { id: 'dash_slash', name: '돌진 베기', tier: 'uncommon', jobText: '기사·검사', jobs: ['기사·검사'], icon: 'assets/icons/icon_dash.webp?v=5641', mp: 12, cdSec: 9, mult: 1.60, radius: 1.45, splash: 1.15, stun: 0.6, desc: '검을 앞세워 청록 바람 궤적을 가르며 돌진 베기 → 끝점 충격파 · 1.60× · 전방 1.45u · 0.6초 경직 · 매직 스킬북', bookId: 'book_s_dash_slash', sheet: 'dash_slash_4x4_sheet.webp', sheetSize: 1.45 },""", 1, 'skill dash')

rep("""desc: '발밑에서 솟는 망자의 손 — 1.35× · 반경 2.1u · 3초 이동 25% 둔화 · 네크로맨서 스킬북', bookId: 'book_s_new_grasp_dead', sheet: 'new_grasp_dead_sheet_4x4.webp', sheetSize: 1.8 },""",
"""desc: '발밑에서 솟는 망자의 손 — 1.35× · 반경 2.1u · 3초 이동 25% 둔화 · 마법사 스킬북', bookId: 'book_s_new_grasp_dead', sheet: 'new_grasp_dead_sheet_4x4.webp', sheetSize: 1.8 },
  /* v5.6.41 #83511 — 기사·검사 신규 공용 3종: 희귀 「철갑 분쇄」 */
  { id: 'armor_crush', name: '철갑 분쇄', tier: 'rare', jobText: '기사·검사', jobs: ['기사·검사'], icon: 'assets/icons/icon_crush.webp?v=5641', mp: 19, cdSec: 13, mult: 1.95, radius: 1.45, splash: 1.45, armorBreak: 3, desc: '대검 수직 내려치기 → 세로 코발트 균열 + 깨진 철갑 파편 · 1.95× · 반경 1.45u · 3초 방어력 -20% · 희귀 스킬북', bookId: 'book_s_armor_crush', sheet: 'armor_crush_4x4_sheet.webp', sheetSize: 1.45 },""", 1, 'skill crush')

rep("""desc: '0.7초 뒤 떨어지는 자줏빛·홍염 거대 운석 — 착탄 폭발 · 2.45× · 반경 2.5u · 전설 스킬북 (영웅→전설 승격 #75044)', bookId: 'book_meteor', sheet: 'meteor_sheet_4x4.webp', sheetSize: 2.2 },
];""",
"""desc: '0.7초 뒤 떨어지는 자줏빛·홍염 거대 운석 — 착탄 폭발 · 2.45× · 반경 2.5u · 전설 스킬북 (영웅→전설 승격 #75044)', bookId: 'book_meteor', sheet: 'meteor_sheet_4x4.webp', sheetSize: 2.2 },
  /* v5.6.41 #82091·#82103 — 전설 「블리자드」: 백야의 빙룡 드랍 전설 마법 스킬북 (4×4 16f · 24fps · 2.60wu · f10 정점 백열 설광 대폭발) */
  { id: 'blizzard', name: '블리자드', tier: 'legend', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/leg_blizzard.webp?v=5641', mp: 42, cdSec: 26, mult: 3.90, radius: 2.6, splash: 2.90, desc: '지면 서리 균열 → 얼음 회오리 기둥·고드름 폭우 → 정점 백열 설광 대폭발(2.60wu) · 3.20× · 반경 2.6wu · 전설 스킬북 (백야의 빙룡 드랍)', bookId: 'book_s_blizzard', sheet: 'blizzard_4x4_sheet.webp', sheetSize: 2.60, dropBoss: 'winter_boss_dragon' },
];""", 1, 'skill blizzard')

# ══════════════════════════════════════════════════════════════════
# B) 직업 통일 — 네크로맨서·오브 → 마법사 (#83552 · #83563)
# ══════════════════════════════════════════════════════════════════
rep("if (k === 'karina') return '네크로맨서';", "if (k === 'karina') return '마법사';   /* v5.6.41 #83552: 네크로맨서 → 마법사 통합 (5대 직업) */", 1, 'v5631ClassOf karina')
rep("ownerName: '카리나 · 히든', jobText: '네크로맨서', icon: HERO_ICONS.karina_soul_harvest", "ownerName: '카리나 · 히든', jobText: '마법사', icon: HERO_ICONS.karina_soul_harvest", 1, 'unique harvest jobText')
rep("ownerName: '카리나 · 히든', jobText: '네크로맨서', icon: HERO_ICONS.karina_soul_summon", "ownerName: '카리나 · 히든', jobText: '마법사', icon: HERO_ICONS.karina_soul_summon", 1, 'unique summon jobText')
rep("{ id: 'new_grasp_dead', name: '망자의 손아귀', tier: 'rare', jobText: '네크로맨서', jobs: ['네크로맨서']", "{ id: 'new_grasp_dead', name: '망자의 손아귀', tier: 'rare', jobText: '마법사', jobs: ['마법사']", 1, 'grasp jobs')
rep("{ id: 'new_wraith_burst', name: '망령 폭발', tier: 'epic', jobText: '네크로맨서', jobs: ['네크로맨서']", "{ id: 'new_wraith_burst', name: '망령 폭발', tier: 'epic', jobText: '마법사', jobs: ['마법사']", 1, 'wraith jobs')
rep("{ id: 'new_soul_lord', name: '혼백의 군주', tier: 'legend', jobText: '네크로맨서', jobs: ['네크로맨서']", "{ id: 'new_soul_lord', name: '혼백의 군주', tier: 'legend', jobText: '마법사', jobs: ['마법사']", 1, 'soul_lord jobs')
rep("desc: '망령이 터지며 주변 적을 얼어붙게 — 2.35× · 반경 2.3u · 0.8초 기절(하드 CC) · 네크로맨서 스킬북'", "desc: '망령이 터지며 주변 적을 얼어붙게 — 2.35× · 반경 2.3u · 0.8초 기절(하드 CC) · 마법사 스킬북'", 1, 'wraith desc')
rep("color: '#c07cff', classes: ['쌍검', '암살', '네크로맨서'] },", "color: '#c07cff', classes: ['쌍검', '암살', '마법사'] },", 1, 'shadow_raise classes')
rep("  if (k === 'karina') return 'warrior';   /* 네크로맨서 카리나 — 기본 근접 무기군 */\n", "  if (k === 'karina') return 'mage';   /* v5.6.41 #83552·#83563: 네크로맨서 → 마법사 통합 (지팡이 / 오브·보주) */\n", 1, 'weaponGroup karina')
rep("  mage:    { label: '마법사', allow: ['staff'], text: '지팡이 / 오브·보주' },", "  mage:    { label: '마법사', allow: ['staff', 'orb'], text: '지팡이 / 오브·보주' },   /* v5.6.41 #83563: 오브(루루 v5 청빙 오브 포함) → 마법사 무기군 */", 1, 'mage allow orb')
rep("function v5632WeaponAff(it) {\n  const n = String((it && it.name) || '');\n  const a = gearAff('weapon', n);",
    "function v5632WeaponAff(it) {\n  const n = String((it && it.name) || '');\n  if (it && it.slot === 'weapon' && /오브|보주|구슬/.test(n)) return 'orb';   /* v5.6.41 #83563: 오브 무기군 */\n  const a = gearAff('weapon', n);", 1, 'weaponAff orb')
rep("  const aff = v5632WeaponAff(it);\n  if (rule.allow.indexOf(aff) >= 0) return true;\n  /* 암살자/도적: 한손검(대검 제외 sword) 허용 — 이미 allow 에 sword 포함(대검은 greatsword 로 분류) */\n  return false;",
    "  const aff = v5632WeaponAff(it);\n  if (rule.allow.indexOf(aff) >= 0) return true;\n  /* 암살자/도적: 한손검(대검 제외 sword) 허용 — 이미 allow 에 sword 포함(대검은 greatsword 로 분류) */\n  if (c.key === 'karina' && aff === 'sword') return true;   /* v5.6.41: 마법사 통합 후에도 카리나 기존 검 세이브 호환 */\n  return false;", 1, 'weaponAllowed compat')

# ══════════════════════════════════════════════════════════════════
# C) 세공 확률 1티어 10% · 2티어 30% · 3티어 60% + 초기 미세공 0줄 (#83348 · #83370)
# ══════════════════════════════════════════════════════════════════
rep("const OPT_TIER_W = { common: [0.55, 0.33, 0.12], uncommon: [0.50, 0.32, 0.18], rare: [0.46, 0.32, 0.22], epic: [0.44, 0.31, 0.25], legend: [0.40, 0.32, 0.28] };",
    "/* v5.6.41 #83348 — 리니지W 쫀득형: 1티어 10% · 2티어 30% · 3티어 60% (전 등급 동일 · #83370 초기 장비는 미세공 0줄) */\nconst OPT_TIER_W = { common: [0.10, 0.30, 0.60], uncommon: [0.10, 0.30, 0.60], rare: [0.10, 0.30, 0.60], epic: [0.10, 0.30, 0.60], legend: [0.10, 0.30, 0.60] };", 1, 'OPT_TIER_W')
rep("  const it = { id: allocGearId(), slot, rarity, name, ilvl: il, enchant: 0, stats, icon: gearIconName(slot, rarity, name) };\n  it.opts = rollItemOptions(it);\n  return it;",
    "  const it = { id: allocGearId(), slot, rarity, name, ilvl: il, enchant: 0, stats, icon: gearIconName(slot, rarity, name) };\n  it.opts = [];   /* v5.6.41 #83370: 신규·드롭 장비는 미세공 0줄 — 세공석을 발라야 등급별 1/2/3/4줄 생성 */\n  return it;", 1, 'makeGear 0 opts')
rep("    it.opts = Array.isArray(it.opts) ? (sanitizeOpts(it.opts) || []) : rollItemOptions(it);\n  }\n  for (const cid of Object.keys(s.equip)) for (const sl of Object.keys(s.equip[cid])) {",
    "    it.opts = Array.isArray(it.opts) ? (sanitizeOpts(it.opts) || []) : [];\n  }\n  for (const cid of Object.keys(s.equip)) for (const sl of Object.keys(s.equip[cid])) {", 1, 'migrate inv opts')
rep("    it.opts = Array.isArray(it.opts) ? (sanitizeOpts(it.opts) || []) : rollItemOptions(it);\n  }\n  /* v5.6.5: 리니지1 클래식 스케일",
    "    it.opts = Array.isArray(it.opts) ? (sanitizeOpts(it.opts) || []) : [];\n  }\n  /* v5.6.5: 리니지1 클래식 스케일", 1, 'migrate equip opts')

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
