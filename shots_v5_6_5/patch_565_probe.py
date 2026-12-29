#!/usr/bin/env python3
# -*- coding: utf-8 -*-
IDX = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = open(IDX, encoding='utf-8').read()
anchor = "  /* v5.6.4 — 스티어링 버그픽스 검증 API (미니 상태창 · 보스룸 토스트 · 카르툰 · 보스룸 로스터 격리) */"
assert s.count(anchor) == 1
api = r'''  A.v565Probe = (what, arg) => {
    try {
      if (what === 'gear') return JSON.parse(JSON.stringify(makeGear(arg.slot, arg.rarity, arg.ilvl, arg.name)));
      if (what === 'itemStats') return itemStats(arg);
      if (what === 'gearScore') return gearScoreOf(arg);
      if (what === 'traits') return (arg || []).map(id => TRAIT_BY[id] ? { id, name: TRAIT_BY[id].name, grade: TRAIT_BY[id].grade, desc: TRAIT_BY[id].desc, mods: Object.assign({}, TRAIT_BY[id].mods) } : null);
      if (what === 'potion') { const c = compById(arg.cid || 'karina'); return { value: potionHealValue(arg.kind, c), hpMax: c.hpMax, mpMax: c.mpMax }; }
      if (what === 'rel') { const R = (typeof Jiu3dRelGrades !== 'undefined') ? Jiu3dRelGrades : window.JIU_REL_GRADES; return { step: R.MILESTONE_STEP, hp: R.MILESTONE_HP, cap: R.MILESTONE_HP_CAP, maxTier: R.MILESTONE_MAX_TIER, b5: R.codexBonusForCount(5), b10: R.codexBonusForCount(10), b15: R.codexBonusForCount(15), b200: R.codexBonusForCount(200), b205: R.codexBonusForCount(205), magicHp: R.modsOf('죽마고우'), magicMp: R.modsOf('사제'), rareHit: R.modsOf('호적수'), legendAtk: R.modsOf('운명 공동체'), summary: R.summary() }; }
      if (what === 'codex') { const CSm = (typeof Jiu3dCodexSynth !== 'undefined') ? Jiu3dCodexSynth : null; const J = (typeof CODEX_ESSENCE_JSON !== 'undefined') ? CODEX_ESSENCE_JSON : null; let mast = null; if (J && Array.isArray(J.essences)) { const f = id => (J.essences.find(e => e.monster_id === id) || {}).bonus_stat || null; mast = { slime: f('slime'), elite: f('cave_spider') || (J.essences.find(e => e.rank === 'elite') || {}).bonus_stat, legend: (J.essences.find(e => e.rank === 'legend') || {}).bonus_stat, boss1: (J.essences.find(e => e.rank === 'boss' && e.register_goal === 3) || {}).bonus_stat, ranks: J.rank_rules, tiers: J.boss_tiers }; } return { saveBonus: save.codexBonus, codexScale: save.codexScale, claimed: Object.keys(save.codexClaimed || {}), tokenDef: CSm && CSm.codex && CSm.codex.tokenDef ? { slime: CSm.codex.tokenDef('slime'), morgas_boss: CSm.codex.tokenDef('morgas_boss'), goblin_chieftain: CSm.codex.tokenDef('goblin_chieftain'), kartoon: CSm.codex.tokenDef('kartoon') } : null, master: mast }; }
      if (what === 'gearTotals') { return gearTotalsOf(arg); }
      if (what === 'hd') { return { man: (typeof hdManifestInfo === 'function') ? hdManifestInfo() : null }; }
      return null;
    } catch (e) { return { error: String(e && e.message || e) }; }
  };
'''
s = s.replace(anchor, api + anchor, 1)
open(IDX, 'w', encoding='utf-8').write(s)
print('probe api inserted')
