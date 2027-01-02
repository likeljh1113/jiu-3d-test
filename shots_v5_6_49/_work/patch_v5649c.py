#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.49 c: Drink Potion 모션을 v5.6.29 개편 usePotion(빨간/주홍/맑은 · 자동 포함)에 배선."""
import os
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; SRC = os.path.join(ROOT, 'index.html')
html = open(SRC, encoding='utf-8').read(); log = []
def rep(old, new, n=1, tag=''):
    global html
    c = html.count(old)
    if c != n: raise SystemExit('FAIL [%s] expected %d got %d' % (tag, n, c))
    html = html.replace(old, new); log.append(tag + ' OK')
rep("    save.pots.red--; const healed = potionHealValue('red', tgt.comp);\n    state.lastPotUseAt = Date.now();",
    "    save.pots.red--; try { tgt.v5649PotionT = 0.7; v5649Log('drink_potion', tgt); } catch (eP49r) {}   /* v5.6.49 Drink Potion */ const healed = potionHealValue('red', tgt.comp);\n    state.lastPotUseAt = Date.now();", 1, 'potion_red_manual')
rep("    save.pots.hi--; state.lastPotUseAt = Date.now(); const healedList = [];",
    "    save.pots.hi--; try { for (const _pu of target) { _pu.v5649PotionT = 0.7; } v5649Log('drink_potion', target[0]); } catch (eP49h) {}   /* v5.6.49 Drink Potion */ state.lastPotUseAt = Date.now(); const healedList = [];", 1, 'potion_hi_manual')
rep("  drinkClearPotions(1);\n  state.clearTickT = 0;",
    "  drinkClearPotions(1);\n  try { const _cu = partyUnits.find(x => x.comp && x.comp.id === (cid || 'karina')) || karinaUnit; if (_cu) { _cu.v5649PotionT = 0.7; v5649Log('drink_potion', _cu); } } catch (eP49c) {}   /* v5.6.49 Drink Potion */\n  state.clearTickT = 0;", 1, 'potion_clear_manual')
rep("      save.pots.red--; const healed = potionHealValue('red', tgt.comp);\n      state.lastPotUseAt = Date.now();\n      tgt.hp = Math.min(tgt.comp.hpMax, tgt.hp + healed); cd.red = 0.8;",
    "      save.pots.red--; try { tgt.v5649PotionT = 0.7; v5649Log('drink_potion', tgt); } catch (eP49ra) {}   /* v5.6.49 Drink Potion (auto) */ const healed = potionHealValue('red', tgt.comp);\n      state.lastPotUseAt = Date.now();\n      tgt.hp = Math.min(tgt.comp.hpMax, tgt.hp + healed); cd.red = 0.8;", 1, 'potion_red_auto')
rep("    save.pots.hi--; cd.hi = 0.8; state.lastPotUseAt = Date.now(); const heals = [];",
    "    save.pots.hi--; try { for (const _pu of alive) { _pu.v5649PotionT = 0.7; } v5649Log('drink_potion', alive[0]); } catch (eP49ha) {}   /* v5.6.49 Drink Potion (auto) */ cd.hi = 0.8; state.lastPotUseAt = Date.now(); const heals = [];", 1, 'potion_hi_auto')
open(SRC, 'w', encoding='utf-8').write(html)
open(os.path.join(ROOT, 'shots_v5_6_49/_work/patch_v5649c_log.txt'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
print('\n'.join(log))
