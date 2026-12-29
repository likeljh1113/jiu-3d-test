#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.5 — 리니지1 클래식 스케일 압축 패치 (설계표 design_lineage1_stat_compression 그대로)
   대상: index.html + assets/jiu3d_rel_grades_102.js + assets/jiu3d_rel_200_extension.js
         + assets/jiu3d_codex_synth_core.js + assets/jiu_v54_data.js + assets/essences_all_monsters.json
         + assets/jiu3d_knight_skills_core.js (mp ÷5)
   모든 치환은 개수 assert (1글자도 넘치거나 모자라면 중단)."""
import re, sys, json, csv, os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
DES = '/workspace/work/aden-idle-rpg/design_lineage1_stat_compression'
IDX = os.path.join(ROOT, 'index.html')

def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)

class P:
    def __init__(self, path):
        self.path = path; self.s = rd(path); self.log = []
    def rep(self, old, new, count=1, label=''):
        c = self.s.count(old)
        assert c == count, f'[{os.path.basename(self.path)}] {label or old[:60]!r} expected {count} got {c}'
        self.s = self.s.replace(old, new)
        self.log.append((label or old[:36], count))
    def regex(self, pat, repl, count=1, label='', flags=0):
        r = re.compile(pat, flags)
        found = r.findall(self.s)
        assert len(found) == count, f'[{os.path.basename(self.path)}] regex {label} {pat[:60]!r} expected {count} got {len(found)}'
        self.s = r.sub(repl, self.s)
        self.log.append((label or pat[:36], count))
    def save(self): wr(self.path, self.s)

# ═════════════════════════ 1) index.html ═════════════════════════
p = P(IDX)

# 1-1 GRADES
p.rep("femalePct: 35, hp: 120, atk: 12, mp: 40,  def: 2,", "femalePct: 35, hp: 15, atk: 1.0, mp: 8,  def: 0,", 1, 'GRADES.common')
p.rep("femalePct: 50, hp: 150, atk: 17, mp: 50,  def: 4,", "femalePct: 50, hp: 19, atk: 1.4, mp: 10,  def: 1,", 1, 'GRADES.uncommon')
p.rep("femalePct: 65, hp: 190, atk: 23, mp: 60,  def: 6,", "femalePct: 65, hp: 24, atk: 1.9, mp: 12,  def: 1,", 1, 'GRADES.rare')
p.rep("femalePct: 80, hp: 240, atk: 31, mp: 75,  def: 9,", "femalePct: 80, hp: 30, atk: 2.4, mp: 15,  def: 1,", 1, 'GRADES.epic')
p.rep("femalePct: 90, hp: 300, atk: 41, mp: 90,  def: 13,", "femalePct: 90, hp: 38, atk: 3.0, mp: 18,  def: 2,", 1, 'GRADES.legend')
p.rep("femalePct: 92, hp: 380, atk: 55, mp: 110, def: 18,", "femalePct: 92, hp: 49, atk: 5.0, mp: 22,  def: 2,", 1, 'GRADES.hidden')

# 1-2 recalcComp
p.rep("c.atk = Math.max(1, Math.round((G.atk + str * 0.9) * (m.atkMul || 1) * lm) + (m.atkAdd || 0) + (eq.atk || 0) + cbAtk);",
      "c.atk = Math.max(1, Math.round((G.atk + str * 0.05) * (m.atkMul || 1) * lm) + (m.atkAdd || 0) + (eq.atk || 0) + cbAtk);", 1, 'recalc atk')
p.rep("c.hpMax = Math.max(1, Math.round((G.hp + con * 5) * (m.hpMul || 1) * lm) + (c.doppel ? 20 : 0) + (m.hpAdd || 0) + (eq.hp || 0) + cbHp);",
      "c.hpMax = Math.max(1, Math.round((G.hp + con * 0.625) * (m.hpMul || 1) * lm) + (c.doppel ? 3 : 0) + (m.hpAdd || 0) + (eq.hp || 0) + cbHp);", 1, 'recalc hp')
p.rep("c.mpMax = Math.max(1, Math.round((G.mp + wis * 2.5 + int * 1.5) * (m.mpMul || 1)) + (c.doppel ? 20 : 0) + (m.mpAdd || 0) + (eq.mp || 0) + cbMp);",
      "c.mpMax = Math.max(1, Math.round((G.mp + wis * 0.5 + int * 0.3) * (m.mpMul || 1)) + (c.doppel ? 4 : 0) + (m.mpAdd || 0) + (eq.mp || 0) + cbMp);", 1, 'recalc mp')
p.rep("c.def = Math.max(0, G.def + Math.floor(con / 5) + (m.defAdd || 0) + (eq.def || 0) + cbDef);",
      "c.def = Math.max(0, G.def + Math.floor(con / 25) + (m.defAdd || 0) + (eq.def || 0) + cbDef);", 1, 'recalc def')
p.rep("c.combatPower = Math.max(1, Math.round(c.atk * 2.5 + c.def * 4 + c.hpMax * 0.12 + c.mpMax * 0.08 + c.crit * 8 + c.skillPow * 0.6 + c.hit * 3 + c.dr * 120 + c.mr * 0.8 + (c.regen + c.mpRegen) * 4 + c.leech * 8));",
      "c.combatPower = Math.max(1, Math.round(c.atk * 24 + c.def * 32 + c.hpMax * 0.96 + c.mpMax * 0.4 + c.crit * 8 + c.skillPow * 5.2 + c.hit * 3 + c.dr * 120 + c.mr * 0.8 + (c.regen + c.mpRegen) * 4 + c.leech * 8));", 1, 'combatPower')
p.rep("  c.skillCost = 20;\n", "  c.skillCost = 4;   // v5.6.5: 리니지1 스케일 — MP 압축(×0.2)에 맞춰 20 → 4\n", 1, 'skillCost')

# 1-3 물약 · MP 자연 회복
p.rep("pct: 0.35, min: 45, col: 0", "pct: 0.35, min: 6, col: 0", 1, 'POTION red.min')
p.rep("pct: 0.55, min: 70, col: 1", "pct: 0.55, min: 9, col: 1", 1, 'POTION hi.min')
p.rep("pct: 0.50, min: 35, col: 2", "pct: 0.50, min: 7, col: 2", 1, 'POTION clear.min')
p.rep("u.mp = Math.min(c.mpMax, u.mp + 2.2 * (c.mpRegenMul || 1) * dt + (c.mpRegen || 0) * 0.8 * dt);",
      "u.mp = Math.min(c.mpMax, u.mp + 0.44 * (c.mpRegenMul || 1) * dt + (c.mpRegen || 0) * 0.8 * dt);", 1, 'MP regen')

# 1-4 OPT_POOLS
p.rep("{ k: 'leech', min: 1, max: 2, w: 14 },", "{ k: 'leech', min: 1, max: 1, w: 14 },", 1, 'OPT leech')
p.rep("{ k: 'atk', min: 1, max: 3, w: 26 },", "{ k: 'atk', min: 1, max: 1, w: 26 },", 1, 'OPT atk')
p.rep("{ k: 'def', min: 1, max: 2, w: 26 },", "{ k: 'def', min: 1, max: 1, w: 26 },", 1, 'OPT def')
p.rep("{ k: 'raceDmg', min: 1, max: 3, w: 24 },", "{ k: 'raceDmg', min: 1, max: 1, w: 24 },", 1, 'OPT raceDmg')
p.rep("{ k: 'hp', min: 10, max: 20, w: 28 },", "{ k: 'hp', min: 1, max: 3, w: 28 },", 1, 'OPT hp')
p.rep("{ k: 'mp', min: 5, max: 12, w: 20 },", "{ k: 'mp', min: 1, max: 3, w: 20 },", 1, 'OPT mp')
p.rep("{ k: 'mpRegen', min: 1, max: 2, w: 20 },", "{ k: 'mpRegen', min: 1, max: 1, w: 20 },", 1, 'OPT mpRegen')

# 1-5 makeGear → gearBaseStatsV565 분리 + 압축 계수
NEW_GEAR = r'''/* v5.6.5 — 리니지1 클래식 스케일 장비 기본 스탯 (makeGear 신규 생성 + 기존 세이브 마이그레이션 공용) */
function gearBaseStatsV565(slot, rarity, ilvl, name) {
  if (!GEAR_SLOTS[slot]) slot = 'weapon';
  if (!ITEM_RARITY[rarity]) rarity = 'common';
  const il = clamp(Math.max(1, Math.floor(ilvl || 1)), 1, 60);
  const R = ITEM_RARITY[rarity], mul = R.mul, rank = R.rank;
  const aff = gearAff(slot, name);
  const stats = {};
  const r1 = v => Math.round(v * 10) / 10;
  if (slot === 'weapon') {
    const atkMul = aff === 'dagger' ? 0.86 : aff === 'bow' ? 0.95 : aff === 'staff' ? 1.0 : aff === 'mace' ? 1.12 : 1.0;
    stats.atk = Math.max(1, Math.round((0.8 + il * 0.26) * mul * atkMul));
    stats.crit = r1((0.6 + il * 0.1) * (1 + rank * 0.3));
    if (rank >= 2) stats.spd = r1((1 + il * 0.25) * (1 + rank * 0.2));
    if (rank >= 3) stats.critDmg = 4 + rank * 3;
    if (aff === 'staff') stats.skill = 3 + rank * 2;
  } else if (slot === 'subweapon') {
    if (aff === 'shield') { stats.def = Math.max(1, Math.round((0.19 + il * 0.10) * mul)); stats.hp = Math.max(1, Math.round((1.25 + il * 0.40) * mul)); stats.atk = Math.max(1, Math.round((0.10 + il * 0.035) * mul)); }
    else if (aff === 'tome') { stats.atk = Math.max(1, Math.round((0.15 + il * 0.08) * mul)); stats.skill = r1(3 + rank * 2.5 + il * 0.12); stats.hp = Math.max(1, Math.round((0.75 + il * 0.25) * mul)); }
    else if (aff === 'quiver') { stats.atk = Math.max(1, Math.round((0.15 + il * 0.07) * mul)); stats.spd = r1((1.2 + il * 0.18) * (1 + rank * 0.2)); stats.crit = r1((0.8 + il * 0.1) * mul); }
    else { stats.atk = Math.max(1, Math.round((0.15 + il * 0.085) * mul)); stats.crit = r1((1 + il * 0.12) * mul); if (rank >= 2) stats.spd = r1(1 + il * 0.2); }
  } else if (slot === 'helm') {
    stats.def = Math.max(1, Math.round((0.15 + il * 0.0875) * mul)); stats.hp = Math.max(1, Math.round((1.5 + il * 0.56) * mul));
    if (rank >= 3) stats.critDmg = 3 + rank * 2;
  } else if (slot === 'armor') {
    const matHp = aff === 'heavy' ? 1.2 : aff === 'chain' ? 1.08 : aff === 'cloth' ? 0.85 : 1.0;
    const matDef = aff === 'heavy' ? 1.25 : aff === 'chain' ? 1.1 : aff === 'cloth' ? 0.72 : 0.95;
    stats.hp = Math.max(1, Math.round((2.5 + il * 1.0) * mul * matHp));
    stats.def = Math.max(1, Math.round((0.19 + il * 0.119) * mul * matDef));
    if (aff === 'cloth') { stats.skill = r1(2 + rank * 1.5); stats.mp = Math.max(1, Math.round((0.65 + il * 0.075) * mul)); }
    else if (aff === 'light') { stats.spd = r1((0.8 + il * 0.14) * (1 + rank * 0.15)); }
  } else if (slot === 'boots') {
    stats.spd = r1((1.3 + il * 0.2) * (1 + rank * 0.2)); stats.def = Math.max(1, Math.round((0.10 + il * 0.056) * mul)); stats.hp = Math.max(1, Math.round((0.75 + il * 0.30) * mul));
  } else if (slot === 'cloak') {
    stats.def = Math.max(1, Math.round((0.10 + il * 0.069) * mul)); stats.hp = Math.max(1, Math.round((1.0 + il * 0.375) * mul));
    if (rank >= 2) stats.spd = r1(1 + il * 0.16);
  } else if (slot === 'necklace') {
    stats.crit = r1((1.0 + il * 0.14) * mul); stats.hp = Math.max(1, Math.round((1.0 + il * 0.35) * mul)); stats.atk = Math.max(1, Math.round((0.10 + il * 0.04) * mul));
    if (rank >= 2) stats.skill = r1(2 + rank * 1.8);
  } else if (slot === 'ring') {
    stats.crit = r1((1.1 + il * 0.16) * mul); stats.spd = r1((0.9 + il * 0.18) * mul); stats.atk = Math.max(1, Math.round((0.10 + il * 0.05) * mul)); stats.hp = Math.max(1, Math.round((0.75 + il * 0.30) * mul));
  } else if (slot === 'earring') {
    stats.crit = r1((1.0 + il * 0.14) * mul); stats.spd = r1((0.8 + il * 0.16) * mul); if (rank >= 2) stats.skill = r1(1.5 + rank * 1.6);
  } else {
    stats.hp = Math.max(1, Math.round((1.25 + il * 0.475) * mul)); stats.def = Math.max(1, Math.round((0.11 + il * 0.069) * mul)); stats.atk = Math.max(1, Math.round((0.08 + il * 0.03) * mul));
  }
  return stats;
}
function makeGear(slot, rarity, ilvl, forceName) {
  if (!GEAR_SLOTS[slot]) slot = 'weapon';
  if (!ITEM_RARITY[rarity]) rarity = 'common';
  const il = clamp(Math.max(1, Math.floor(ilvl || 1)), 1, 60);
  const pool = (GEAR_NAMES[slot] && GEAR_NAMES[slot][rarity]) || GEAR_NAMES[slot].common;
  const name = forceName || pick(pool);
  const stats = gearBaseStatsV565(slot, rarity, il, name);
  const it = { id: allocGearId(), slot, rarity, name, ilvl: il, enchant: 0, stats, icon: gearIconName(slot, rarity, name) };
  it.opts = rollItemOptions(it);
  return it;
}
'''
m = re.search(r"function makeGear\(slot, rarity, ilvl, forceName\) \{.*?\n\}\n(?=function itemStats\(it\) \{)", p.s, re.S)
assert m, 'makeGear block not found'
p.s = p.s[:m.start()] + NEW_GEAR + p.s[m.end():]
p.log.append(('makeGear refactor', 1))

# 1-6 itemStats — ATK/DEF 1강당 최소 +1
OLD_IS = '''function itemStats(it) {
  if (!it || !it.stats) return {};
  const e = Math.max(0, Math.floor(it.enchant || 0)), k = 1 + 0.10 * e, out = {};
  for (const key in it.stats) {
    const v = it.stats[key];
    out[key] = (key === 'atk' || key === 'def' || key === 'hp' || key === 'mp') ? Math.max(1, Math.round(v * k)) : Math.round(v * k * 10) / 10;
  }
  return out;
}'''
NEW_IS = '''function itemStats(it) {
  if (!it || !it.stats) return {};
  const e = Math.max(0, Math.floor(it.enchant || 0)), k = 1 + 0.10 * e, out = {};
  for (const key in it.stats) {
    const v = it.stats[key];
    /* v5.6.5: 리니지1 스케일 — ATK/DEF 는 1강당 최소 +1 보장 (작은 수치 반올림 소실 방지) */
    if (key === 'atk' || key === 'def') out[key] = Math.max(1, v + (e ? Math.max(e, Math.round(v * 0.10 * e)) : 0));
    else if (key === 'hp' || key === 'mp') out[key] = Math.max(1, Math.round(v * k));
    else out[key] = Math.round(v * k * 10) / 10;
  }
  return out;
}'''
p.rep(OLD_IS, NEW_IS, 1, 'itemStats')

# 1-7 gearScoreOf
p.rep("let s = n('atk') * 2.6 + n('def') * 4.2 + n('hp') * 0.13 + n('mp') * 0.09 + n('crit') * 7.5",
      "let s = n('atk') * 26 + n('def') * 34 + n('hp') * 1.04 + n('mp') * 0.45 + n('crit') * 7.5", 1, 'gearScoreOf')

# 1-8 ENEMY_DEFS 37종 — hp/atk 만 csv 값으로
rows = list(csv.DictReader(open(os.path.join(DES, 'enemy_patch_table.csv'), encoding='utf-8-sig')))
assert len(rows) == 37, len(rows)
lines = p.s.split('\n')
# ENEMY_DEFS 블록 범위 찾기
start = next(i for i, l in enumerate(lines) if l.startswith('const ENEMY_DEFS = {'))
end = next(i for i in range(start, len(lines)) if lines[i].startswith('};'))
patched = 0
for r in rows:
    key = r['key']; hpo = int(r['hp_old']); hpn = int(r['hp_new']); ato = int(r['atk_old']); atn = int(r['atk_new'])
    hit = 0
    for i in range(start, end):
        if lines[i].startswith('  ' + key + ': {'):
            pat = re.compile(r'(?<![\w])hp: ' + str(hpo) + r', atk: ' + str(ato) + r'(?=[,}])')
            if pat.search(lines[i]):
                lines[i] = pat.sub('hp: %d, atk: %d' % (hpn, atn), lines[i], count=1)
                hit += 1
    assert hit == 1, (key, hit)
    patched += 1
p.s = '\n'.join(lines)
p.log.append(('ENEMY_DEFS hp/atk', patched))

# 1-9 성향 150종 (인라인 110 + jiu_v54_data traits40 40)
TRAITS_PATCH = json.load(open(os.path.join(DES, 'traits_lineage1_patch.json'), encoding='utf-8'))
BY_ID = {x['id']: x for x in TRAITS_PATCH}
v54_path = os.path.join(ROOT, 'assets', 'jiu_v54_data.js')
v54_src = rd(v54_path)
m40 = re.search(r"  traits40: (\[.*?\n\]),\n  rel100:", v54_src, re.S)
assert m40, 'traits40 array block not found'
traits40 = json.loads(m40.group(1))
ids40 = [t['id'] for t in traits40]
assert len(ids40) == 40 and len(set(ids40)) == 40
set40 = set(ids40)
KEYMAP = {'magicHitAdd': 'hitAdd', 'critPtsAdd': 'critAdd', 'hpStealAdd': 'leechAdd', 'critDmgAdd': 'critDmgPct', 'aspdPtsAdd': 'aspdPts'}
changed_inline = 0; changed_40 = 0
# 인라인 TRAITS 라인: { id: 'X', ... desc: '...', mods: { ... } },
for i, line in enumerate(lines):
    mm = re.match(r"^  \{ id: '([a-z0-9_]+)',", line)
    if not mm: continue
    tid = mm.group(1)
    if tid not in BY_ID: continue
    x = BY_ID[tid]
    if x['old_mods'] == x['new_mods'] and x['old_desc'] == x['new_desc']: continue
    assert tid not in set40, ('inline id is in traits40?', tid)
    # old mods 일치 검증
    mmods = re.search(r"mods: \{ (.*?) \}", line)
    assert mmods, (tid, line[:80])
    oldmods = {}
    for part in mmods.group(1).split(', '):
        if not part.strip(): continue
        k, v = part.split(': ')
        oldmods[k.strip()] = float(v) if ('.' in v) else int(v)
    if oldmods != x['old_mods']:
        # float/int 비교 관대하게
        assert {k: (float(v) if isinstance(v, float) else v) for k, v in oldmods.items()} == {k: (float(v) if isinstance(v, float) else v) for k, v in x['old_mods'].items()}, (tid, oldmods, x['old_mods'])
    # new desc
    old_desc_s = "desc: '" + x['old_desc'] + "'"
    assert old_desc_s in line, (tid, 'desc mismatch')
    new_desc_s = "desc: '" + x['new_desc'] + "'"
    line2 = line.replace(old_desc_s, new_desc_s, 1)
    def fmtv(v):
        if isinstance(v, float):
            return repr(v)
        return str(v)
    newmods_txt = 'mods: { ' + ', '.join('%s: %s' % (k, fmtv(v)) for k, v in x['new_mods'].items()) + ' }'
    oldmods_full = mmods.group(0)
    assert line2.count(oldmods_full) == 1, (tid, oldmods_full)
    line2 = line2.replace(oldmods_full, newmods_txt, 1)
    lines[i] = line2
    changed_inline += 1
changed_json_inline = 0
for i, line in enumerate(lines):
    m2 = re.match(r'^  \{"id": "([a-z0-9_]+)",.*?"desc": "((?:[^"\\]|\\.)*)", "mods": \{([^}]*)\}(?=[,}])', line)
    if not m2: continue
    tid = m2.group(1)
    if tid not in BY_ID: continue
    x = BY_ID[tid]
    if x['old_mods'] == x['new_mods'] and x['old_desc'] == x['new_desc']: continue
    assert tid not in set40, ('json inline id is in traits40?', tid)
    assert m2.group(2) == x['old_desc'], (tid, m2.group(2), x['old_desc'])
    oldmods = json.loads('{' + m2.group(3) + '}')
    assert oldmods == x['old_mods'], (tid, oldmods, x['old_mods'])
    old_sub = line[m2.start():m2.end()]
    new_sub = '  {"id": "' + tid + '"' + line[m2.start() + len('  {"id": "' + tid + '"'):m2.end()]
    new_sub = new_sub.replace('"desc": "' + x['old_desc'] + '"', '"desc": "' + x['new_desc'] + '"', 1)
    new_sub = new_sub.replace('"mods": {' + m2.group(3) + '}', '"mods": ' + json.dumps(x['new_mods'], ensure_ascii=False), 1)
    lines[i] = line.replace(old_sub, new_sub, 1)
    changed_json_inline += 1
assert changed_inline + changed_json_inline == 69, (changed_inline, changed_json_inline)
print('inline changed: js-object', changed_inline, '+ json-line', changed_json_inline)

# traits40
for t in traits40:
    x = BY_ID[t['id']]
    if x['old_mods'] == x['new_mods'] and x['old_desc'] == x['new_desc']: continue
    src_map = dict(t.get('mods') or {})
    remapped = {KEYMAP.get(k, k): v for k, v in src_map.items()}
    assert remapped == x['old_mods'], (t['id'], remapped, x['old_mods'])
    assert t.get('desc') == x['old_desc'], (t['id'], t.get('desc'), x['old_desc'])
    new_src = {}
    for k, v in x['new_mods'].items():
        # 원본 키 찾기
        cand = [sk for sk in src_map if KEYMAP.get(sk, sk) == k]
        nk = cand[0] if cand else k
        new_src[nk] = v
    t['mods'] = new_src
    t['desc'] = x['new_desc']
    changed_40 += 1
assert changed_40 == 30, changed_40
new_arr_txt = json.dumps(traits40, ensure_ascii=False, indent=1)
v54_src = v54_src[:m40.start(1)] + new_arr_txt + v54_src[m40.end(1):]
wr(v54_path, v54_src)
p.log.append(('traits40', changed_40))
p.s = '\n'.join(lines)

# 1-10 관계망 문구 (index.html)
p.rep("/* v5.6.3: 관계망 200종 — 동료 개별 관계 보너스(리더 0) + 5개 누적 도감 HP +5(상한 +200 · 리더 포함) */",
      "/* v5.6.3: 관계망 200종 — 동료 개별 관계 보너스(리더 0) + 10개 누적 도감 HP +1(상한 +20 · 리더 포함 · v5.6.5 리니지1 압축) */", 1, 'rel txt 6352')
p.rep("/* ═════════════ v5.6.3 — 관계망 200종 완전판(110종 + 히든 90종) · 5개 누적 HP +5(상한 +200) · 결투 3회+ 호적수 승격 ═════════════",
      "/* ═════════════ v5.6.3 — 관계망 200종 완전판(110종 + 히든 90종) · 10개 누적 HP +1(상한 +20) · 결투 3회+ 호적수 승격 ═════════════", 1, 'rel txt 7095')
p.rep("   · 리더(karina) = 개별 관계 보너스 0 + 도감 HP +5×N 만 / 동료 = 개별 + 도감 전부",
      "   · 리더(karina) = 개별 관계 보너스 0 + 도감 HP +1×N 만 / 동료 = 개별 + 도감 전부", 1, 'rel txt 7097')
p.rep("/* 관계망 200종 현황 (v5.6.3: 5등급 컬러 · 미발견 ??? 히든 도감 마스킹 · 5개 누적 HP +5 상한 +200) */",
      "/* 관계망 200종 현황 (v5.6.3: 5등급 컬러 · 미발견 ??? 히든 도감 마스킹 · v5.6.5 10개 누적 HP +1 상한 +20) */", 1, 'rel txt 7464')
p.rep('title="관계 도감 누적 5개마다 HP +5 · 상한 HP +200"', 'title="관계 도감 누적 10개마다 HP +1 · 상한 HP +20"', 1, 'rel txt 7472')
p.rep('5개 누적마다 HP +5 (상한 HP +200) · 리더는 개별 0 + 도감만 · 동료는 개별 + 도감 전부 · 미발견 히든 ',
      '10개 누적마다 HP +1 (상한 HP +20) · 리더는 개별 0 + 도감만 · 동료는 개별 + 도감 전부 · 미발견 히든 ', 1, 'rel txt 7473')

# 1-11 세이브 마이그레이션 (defaultSaveV5 statScale + migrate 함수 + loadSave 호출)
p.rep("    skillCfg: {}, skillBooks: 0, lite: false,\n    migratedFrom: null, legacyRosterMigrated: false,\n  };",
      "    skillCfg: {}, skillBooks: 0, lite: false,\n    migratedFrom: null, legacyRosterMigrated: false,\n    statScale: 2,   // v5.6.5: 리니지1 클래식 스케일 세대 (신규 세이브는 마이그레이션 불필요)\n  };", 1, 'defaultSave statScale')

MIG = r'''/* ═════════════ v5.6.5 — 리니지1 클래식 스케일 1회 마이그레이션 (새 localStorage 키 0 · save.statScale=2) ═════════════
   · save.inv · save.equip 장비 stats → gearBaseStatsV565 새 공식으로 재계산 (enchant 는 별도 계산이라 유지)
   · 저장된 세공 옵션 it.opts → 압축 (atk/def/raceDmg/leech/mpRegen 1~2 · hp ÷6 · mp ÷4)
   · save.codexBonus → 새 도감 표로 재계산 (codexClaimed + 도감 JSON 준비 후 v565ResyncCodexBonus 가 처리) */
const STAT_SCALE_VER = 2;
function compressOptV565(o) {
  if (!o || typeof o !== 'object') return o;
  const v = Number(o.v) || 0;
  if (o.k === 'atk') return Object.assign({}, o, { v: v >= 3 ? 2 : 1 });
  if (o.k === 'def') return Object.assign({}, o, { v: 1 });
  if (o.k === 'hp') return Object.assign({}, o, { v: Math.max(1, Math.round(v / 6)) });
  if (o.k === 'mp') return Object.assign({}, o, { v: Math.max(1, Math.round(v / 4)) });
  if (o.k === 'raceDmg') return Object.assign({}, o, { v: 1 });
  if (o.k === 'leech') return Object.assign({}, o, { v: 1 });
  if (o.k === 'mpRegen') return Object.assign({}, o, { v: 1 });
  return o;   // spd/mr/dr/crit/regen/moveSpd/lumenPct/expPct/dropPct/7대 스탯 옵션은 그대로
}
function migrateGearLineage1V565(it) {
  if (it && it.slot && it.rarity && GEAR_SLOTS[it.slot] && ITEM_RARITY[it.rarity]) {
    it.ilvl = clamp(Math.floor(Number(it.ilvl) || 1), 1, 60);
    it.stats = gearBaseStatsV565(it.slot, it.rarity, it.ilvl, it.name);
  }
  if (it && Array.isArray(it.opts)) it.opts = it.opts.map(compressOptV565);
}
function migrateLineage1Scale(s) {
  if (!s || s.statScale >= STAT_SCALE_VER) return false;
  for (const it of (s.inv || [])) { if (it && it.stats) migrateGearLineage1V565(it); }
  for (const cid of Object.keys(s.equip || {})) for (const sl of Object.keys(s.equip[cid] || {})) {
    const it = s.equip[cid][sl]; if (it && it.stats) migrateGearLineage1V565(it);
  }
  if (s.codexClaimed && Object.keys(s.codexClaimed).length) {
    /* 도감 JSON·로스터 준비 전이므로 여기서는 표식만 — initCodexSynth 뒤 v565ResyncCodexBonus 가 새 표로 재계산 */
    s.codexScale = 1;
  }
  s.statScale = STAT_SCALE_VER;
  return true;
}
function v565ResyncCodexBonus() {
  if (!save || save.codexScale === 2) return false;
  const claimed = save.codexClaimed || {};
  const ids = Object.keys(claimed).filter(id => claimed[id] === true);
  if (!ids.length) { save.codexScale = 2; return false; }
  const NB = {};
  const addB = (k, v) => { const kk = (String(k).toUpperCase() === 'DEF') ? 'AC' : String(k).toUpperCase(); NB[kk] = (NB[kk] || 0) + (Number(v) || 0); };
  let src = null;
  const j = (typeof CODEX_ESSENCE_JSON !== 'undefined' && CODEX_ESSENCE_JSON && Array.isArray(CODEX_ESSENCE_JSON.essences)) ? CODEX_ESSENCE_JSON : null;
  if (j) {
    const byId = {}; j.essences.forEach(e => { if (e && e.monster_id) byId[e.monster_id] = e; });
    let ok = 0;
    ids.forEach(id => { const e = byId[id]; if (e && e.bonus_stat) { ok++; for (const k in e.bonus_stat) addB(k, e.bonus_stat[k]); } });
    if (ok) src = 'master';
  }
  if (!src) {
    try {
      const CSm = (typeof Jiu3dCodexSynth !== 'undefined') ? Jiu3dCodexSynth : null;
      if (CSm && CSm.codex && CSm.codex.tokenDef) {
        let ok = 0;
        ids.forEach(id => { const d = CSm.codex.tokenDef(id); if (d && d.bonus) { ok++; for (const k in d.bonus) addB(k, d.bonus[k]); } });
        if (ok) src = 'tokenDef';
      }
    } catch (e) {}
  }
  if (!src) return false;
  save.codexBonus = NB;
  save.codexScale = 2;
  try { v56RecalcAll(); saveNow(); updateHud(); } catch (e) {}
  return src;
}
'''
p.rep("function loadSave() {\n", MIG + "function loadSave() {\n", 1, 'insert migration functions')

p.rep("""  /* v5.6: 오토 물약 4종 — 구 'blue'(파랑 물약)는 'clear'(맑은 물약)로 승계 */
  if (!s.pots || typeof s.pots !== 'object') s.pots = { red: 15, hi: 0, clear: 10, green: 5 };""",
"""  /* v5.6.5: 리니지1 클래식 스케일 1회 마이그레이션 (장비 stats·세공 옵션·도감 표식 · 새 localStorage 키 0) */
  try { migrateLineage1Scale(s); } catch (e) { try { window.__errors && window.__errors.push('migrate565:' + (e && e.message)); } catch (e2) {} }
  /* v5.6: 오토 물약 4종 — 구 'blue'(파랑 물약)는 'clear'(맑은 물약)로 승계 */
  if (!s.pots || typeof s.pots !== 'object') s.pots = { red: 15, hi: 0, clear: 10, green: 5 };""", 1, 'loadSave call migration')

# initCodexSynth — master JSON 준비 후 도감 보너스 재계산
p.rep("""      if (state.sheet === 'codex' && CODEX_UI_CTRL) { try { CODEX_UI_CTRL.refresh(); } catch (e) {} }
    }).catch(function () {});
  } catch (e) {}
}""",
"""      try { v565ResyncCodexBonus(); } catch (e) {}
      if (state.sheet === 'codex' && CODEX_UI_CTRL) { try { CODEX_UI_CTRL.refresh(); } catch (e) {} }
    }).catch(function () {});
  } catch (e) {}
  /* v5.6.5: 도감 JSON 로드 전에도 코어 로스터 기준으로 1회 재계산 시도 (JSON 실패 대비) */
  setTimeout(function () { try { if (!CODEX_ESSENCE_JSON) v565ResyncCodexBonus(); } catch (e) {} }, 4000);
}""", 1, 'initCodexSynth resync hook')

p.save()
print('index.html patched:', p.log)

# ═════════════════════════ 2) 관계망 모듈 ═════════════════════════
q = P(os.path.join(ROOT, 'assets', 'jiu3d_rel_grades_102.js'))
q.rep("var MILESTONE_STEP = 5;\n  var MILESTONE_HP = 5;\n  var MILESTONE_HP_CAP = 200;\n  var MILESTONE_MAX_TIER = MILESTONE_HP_CAP / MILESTONE_HP;   /* 40단계 = 200개 */",
      "var MILESTONE_STEP = 10;\n  var MILESTONE_HP = 1;\n  var MILESTONE_HP_CAP = 20;\n  var MILESTONE_MAX_TIER = MILESTONE_HP_CAP / MILESTONE_HP;   /* v5.6.5: 20단계 = 200개 · 10개 누적마다 HP +1 */", 1, 'rel constants')
q.rep("관계 5개 누적마다 HP +5", "관계 10개 누적마다 HP +1", q.s.count("관계 5개 누적마다 HP +5"), 'rel rule txt 1')
q.rep("HP +5 또는 MP +3", "HP +2 또는 MP +1", q.s.count("HP +5 또는 MP +3"), 'rel rule txt 2')
q.rep("HP +5×N", "HP +1×N", q.s.count("HP +5×N"), 'rel rule txt 3')
q.rep("전체 관계 누적 5개마다 HP +5, 상한 HP +200", "전체 관계 누적 10개마다 HP +1, 상한 HP +20", q.s.count("전체 관계 누적 5개마다 HP +5, 상한 HP +200"), 'rel rule txt 4')
q.rep("전체 관계 누적 5개마다 HP +5 : HP = min(200, floor(totalRelations / 5) * 5)", "전체 관계 누적 10개마다 HP +1 : HP = min(20, floor(totalRelations / 10) * 1)", 1, 'rel rule txt 5')
q.rep("상한 HP +200 (40단계 = 200개 누적)", "상한 HP +20 (20단계 = 200개 누적)", q.s.count("상한 HP +200 (40단계 = 200개 누적)"), 'rel rule txt 6')
q.rep("5개 = HP +5 · 10개 = HP +10 · 15개 = HP +15 ... 200개 = HP +200 (상한, 40단계) · 200개 초과도 HP +200 유지", "10개 = HP +1 · 20개 = HP +2 · 30개 = HP +3 ... 200개 = HP +20 (상한, 20단계) · 200개 초과도 HP +20 유지", 1, 'rel rule txt 7')
q.rep("5등급 + 5개 누적 도감(상한 HP +200)", "5등급 + 10개 누적 도감(상한 HP +20)", 1, 'rel rule txt 8')
q.rep("HP +5 또는 MP +3 (매직", "HP +2 또는 MP +1 (매직", q.s.count("HP +5 또는 MP +3 (매직"), 'rel rule txt 9')
q.rep("기본 40단계 = 상한 HP +200 까지", "기본 20단계 = 상한 HP +20 까지", 1, 'rel rule txt 10')
q.rep("5개 누적", "10개 누적", q.s.count("5개 누적"), 'rel rule txt 11')
q.rep("{ hpAdd: 5 }", "{ hpAdd: 2 }", 17, 'rel magic hpAdd')
q.rep("{ mpAdd: 3 }", "{ mpAdd: 1 }", 16, 'rel magic mpAdd')
# 남은 텍스트 점검
for pat in ['HP +5', 'MP +3', '+200', '200)']:
    hits = [l for l in q.s.split('\n') if pat in l]
    if hits: print('102 remaining', pat, len(hits), [h[:120] for h in hits[:4]])
q.save()
print('rel102 patched')

r = P(os.path.join(ROOT, 'assets', 'jiu3d_rel_200_extension.js'))
r.rep("HP +5 (14) / MP +3 (13)", "HP +2 (14) / MP +1 (13)", 1, 'ext header 1')
r.rep("5개 누적마다 HP +5 (최대 HP +200)", "10개 누적마다 HP +1 (최대 HP +20)", r.s.count("5개 누적마다 HP +5 (최대 HP +200)"), 'ext txt')
r.rep("개별 스탯 0 · 관계 5개 누적마다 HP +5", "개별 스탯 0 · 관계 10개 누적마다 HP +1", r.s.count("개별 스탯 0 · 관계 5개 누적마다 HP +5"), 'ext entries txt')
r.rep("HP +5 또는 MP +3", "HP +2 또는 MP +1", r.s.count("HP +5 또는 MP +3"), 'ext rule')
r.rep("최대 HP +200", "최대 HP +20", r.s.count("최대 HP +200"), 'ext max')
r.rep('"modsText": "HP +5"', '"modsText": "HP +2"', 14, 'ext modsText hp')
r.rep('"modsText": "MP +3"', '"modsText": "MP +1"', 13, 'ext modsText mp')
r.rep('"desc": "HP +5"', '"desc": "HP +2"', 14, 'ext desc hp')
r.rep('"desc": "MP +3"', '"desc": "MP +1"', 13, 'ext desc mp')
r.rep('"hpAdd": 5', '"hpAdd": 2', 28, 'ext hpAdd')
r.rep('"mpAdd": 3', '"mpAdd": 1', 26, 'ext mpAdd')
r.rep("// { hpAdd: 5 }", "// { hpAdd: 2 }", 1, 'ext comment')
for pat in ['HP +5', 'MP +3', '+200']:
    hits = [l for l in r.s.split('\n') if pat in l]
    if hits: print('ext remaining', pat, len(hits), [h[:140] for h in hits[:4]])
r.save()
print('rel200 patched')

# ═════════════════════════ 3) 도감 정수 보너스 ═════════════════════════
c = P(os.path.join(ROOT, 'assets', 'jiu3d_codex_synth_core.js'))
c.rep("common:  { key: 'common',  name: '일반',     target: 10, dropPct: 15,  bonus: { HP: 10 } },",
      "common:  { key: 'common',  name: '일반',     target: 10, dropPct: 15,  bonus: { HP: 1 } },", 1, 'codex common')
c.rep("elite:   { key: 'elite',   name: '정예',     target: 5,  dropPct: 8,   bonus: { STR: 1, HP: 15 } },",
      "elite:   { key: 'elite',   name: '정예',     target: 5,  dropPct: 8,   bonus: { STR: 1, HP: 2 } },", 1, 'codex elite')
c.rep("midboss: { key: 'midboss', name: '중간보스', target: 3,  dropPct: 25,  bonus: { STR: 1, ATK: 1, HP: 20 } },",
      "midboss: { key: 'midboss', name: '중간보스', target: 3,  dropPct: 25,  bonus: { STR: 1, ATK: 1, HP: 3 } },", 1, 'codex midboss')
c.rep("{ tier: 1, maxRecLv: 20,  target: 3, bonus: { STR: 1, ATK: 1, AC: -1, HP: 20 } },", "{ tier: 1, maxRecLv: 20,  target: 3, bonus: { STR: 1, ATK: 1, AC: -1, HP: 3 } },", 1, 'codex tier1')
c.rep("{ tier: 2, maxRecLv: 45,  target: 2, bonus: { STR: 2, ATK: 1, AC: -1, HP: 30 } },", "{ tier: 2, maxRecLv: 45,  target: 2, bonus: { STR: 2, ATK: 1, AC: -1, HP: 4 } },", 1, 'codex tier2')
c.rep("{ tier: 3, maxRecLv: 999, target: 1, bonus: { STR: 3, ATK: 2, AC: -2, HP: 50 } }", "{ tier: 3, maxRecLv: 999, target: 1, bonus: { STR: 3, ATK: 1, AC: -2, HP: 6 } }", 1, 'codex tier3')
c.save()
print('codex core patched')

# ═════════════════════════ 4) 도감 정수 마스터 JSON ═════════════════════════
ej_path = os.path.join(ROOT, 'assets', 'essences_all_monsters.json')
ej = json.load(open(ej_path, encoding='utf-8'))
def compress_bonus(b):
    out = {}; txt = []
    for k, v in b.items():
        if k == 'HP': v = max(1, round(v / 8)) if v >= 20 else (1 if v <= 15 else 2)
        elif k == 'ATK': v = max(1, round(v / 4)) if v >= 2 else 1
        elif k == 'STR': v = v  # 7대 스탯 유지
        elif k == 'AC': v = v  # -1 / -2 유지
        out[k] = v
    return out
def bonus_text(b):
    p = []
    for k, v in b.items():
        if k == 'AC': p.append('-AC ' + str(abs(v)))
        else: p.append(k + ' ' + ('+' + str(v) if v > 0 else str(v)))
    return ' · '.join(p)
# 등급별 새 보너스 (설계 §4-2)
NEW_BONUS = {
    ('normal', 10): {'HP': 1},
    ('variant', 1): {'ATK': 1},
    ('elite', 15): {'STR': 1, 'HP': 2},
    ('semi_boss', 20): {'STR': 1, 'ATK': 1, 'HP': 3},
    ('legend', 80): {'STR': 3, 'ATK': 1, 'AC': -2, 'HP': 10},
}
def pick_bonus(rank, old):
    o = dict(old)
    if rank == 'boss':
        hp = o.get('HP')
        m = {20: 3, 30: 4, 50: 6}
        return {'STR': o['STR'], 'ATK': 1 if o['ATK'] >= 2 else 1, 'AC': o['AC'], 'HP': m[hp]}
    key = (rank, max(old.values()))
    for (rk, _), nb in NEW_BONUS.items():
        if rk == rank:
            # 같은 rank 의 보너스 (variant 제외 1종)
            return dict(nb)
    raise ValueError(rank)
n_ess = 0
for e in ej['essences']:
    old = e['bonus_stat']
    nb = pick_bonus(e['rank'], old)
    if nb != old:
        e['bonus_stat'] = nb; e['bonus_stat_text'] = bonus_text(nb); n_ess += 1
print('essences bonus changed', n_ess)
# rank_rules / boss_tiers
for rk, nb in [('normal', {'HP': 1}), ('variant', {'ATK': 1}), ('elite', {'STR': 1, 'HP': 2}), ('semi_boss', {'STR': 1, 'ATK': 1, 'HP': 3}), ('legend', {'STR': 3, 'ATK': 1, 'AC': -2, 'HP': 10})]:
    rr = ej['rank_rules'][rk]
    rr['bonus_stat'] = dict(nb)
    rr['desc'] = re.sub(r'완성 시 .*$', '완성 시 ' + bonus_text(nb) + '.', rr['desc'])
for tk, nb in [('1', {'STR': 1, 'ATK': 1, 'AC': -1, 'HP': 3}), ('2', {'STR': 2, 'ATK': 1, 'AC': -1, 'HP': 4}), ('3', {'STR': 3, 'ATK': 1, 'AC': -2, 'HP': 6})]:
    ej['boss_tiers'][tk]['bonus_stat'] = dict(nb)
ej['bonus_stat_rule'] = ej['bonus_stat_rule'] + ' (v5.6.5 리니지1 클래식 스케일 압축 적용: 일반 HP+1 · 정예 HP+2 · 준보스 HP+3 · 보스1단 HP+3/2단 HP+4/3단 ATK+1·HP+6 · 레전드 ATK+1·HP+10)'
json.dump(ej, open(ej_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('essences json patched')

# ═════════════════════════ 5) 기사·검사 스킬 MP ÷5 ═════════════════════════
k = P(os.path.join(ROOT, 'assets', 'jiu3d_knight_skills_core.js'))
k.rep("      mp: 18, cdMs: 6500, cdSec: 6.5,", "      mp: 4, cdMs: 6500, cdSec: 6.5,", 1, 'ks steel_vortex mp')
k.rep("      mp: 28, cdMs: 8000, cdSec: 8.0,", "      mp: 6, cdMs: 8000, cdSec: 8.0,", 1, 'ks sacred_slash mp')
k.rep("      mp: 45, cdMs: 12000, cdSec: 12.0,", "      mp: 9, cdMs: 12000, cdSec: 12.0,", 1, 'ks judgment_drop mp')
k.rep("      mp: 68, cdMs: 18000, cdSec: 18.0,", "      mp: 14, cdMs: 18000, cdSec: 18.0,", 1, 'ks fate_cut mp')
k.save()
print('knight skills mp patched')
print('ALL STAT PATCHES OK')
