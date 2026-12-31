#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.26 패치 C — ISO_Z 2.8 · 소환 확률 · 세공 3종 · 기본 리더 검성 · 셀레네 영웅화 · 세이렌 「그림자 처형」 · 자동사냥 타게팅 (0 크레딧)"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[C:{label}] expected {n}, got {c} :: {old[:110]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ══════════════════════════════════════════════════════════════════════
#  C-1. ISO_Z_SPD_MUL 1.28 → 2.8 (#70186 · 리니지W급 ~0.67~0.70배)
# ══════════════════════════════════════════════════════════════════════
rep("const ISO_Z_SPD_MUL = 1.28;   // v5.6.25 (#69427·#69449·#69454): 45° 직교 카메라 Z축(위아래)이 화면에선 sin45°≈0.707×로 압축돼 ~29% 느려 보이던 체감 속도 보정 — 정규화 방향의 dz 에만 ×1.28 (moveUnit 충돌·경계 검사는 그대로)",
    "const ISO_Z_SPD_MUL = 2.8;   // v5.6.26 (#70186): 1.28 → 2.8 상향 — 실측 배경 비율 4.16:1 (px/wu X 139.96 · Z 33.62) 기준 화면 수직/수평 비 ~0.67~0.70배 (리니지W급) · 수동 이동 + navMoveTo 아군 dz 동일 적용", 1, 'iso-z-2.8')
rep("    else moveUnit(u, dirX * speed * dt, dirZ * speed * dt * ISO_Z_SPD_MUL);   // v4.5: 소품 충돌 슬라이드 이동 · v5.6.25: 45° 직교 Z축 ×1.28",
    "    else moveUnit(u, dirX * speed * dt, dirZ * speed * dt * ISO_Z_SPD_MUL);   // v4.5: 소품 충돌 슬라이드 이동 · v5.6.26: 45° 직교 Z축 ×2.8 (#70186)", 1, 'iso-z-comment')

# ══════════════════════════════════════════════════════════════════════
#  C-2. 소환 확률 🌶️ 리니지 매운맛 ×2배
# ══════════════════════════════════════════════════════════════════════
rep("  normal:  { key: 'normal',  name: '일반 소환권', short: '일반', color: '#8ff5d6', rates: { common: 68.17, uncommon: 30,    rare: 1.5,  epic: 0.3,   legend: 0.029, hidden: 0.001 } },",
    "  normal:  { key: 'normal',  name: '일반 소환권', short: '일반', color: '#8ff5d6', rates: { common: 73.889, uncommon: 25.0, rare: 1.0,  epic: 0.1,   legend: 0.01,  hidden: 0.001 } },   // v5.6.26 [리니지W 매운맛 ×2]: 고급·영웅·전설·히든 2배", 1, 'summon-normal')
rep("  premium: { key: 'premium', name: '고급 소환권', short: '고급', color: '#7fd8ff', rates: { common: 0,     uncommon: 85,    rare: 10,   epic: 4.4,   legend: 0.59,  hidden: 0.01 } },",
    "  premium: { key: 'premium', name: '고급 소환권', short: '고급', color: '#7fd8ff', rates: { common: 0,     uncommon: 89.77, rare: 8.0,  epic: 2.0,   legend: 0.22,  hidden: 0.01 } },   // v5.6.26 [리니지W 매운맛 ×2]", 1, 'summon-premium')
rep("  rare:    { key: 'rare',    name: '희귀 소환권', short: '희귀', color: '#4aa2ff', rates: { common: 0,     uncommon: 0,     rare: 85,   epic: 12.95, legend: 2.00,  hidden: 0.05 } },",
    "  rare:    { key: 'rare',    name: '희귀 소환권', short: '희귀', color: '#4aa2ff', rates: { common: 0,     uncommon: 0,     rare: 86.96, epic: 11.6, legend: 1.4,   hidden: 0.04 } },   // v5.6.26 [리니지W 매운맛 ×2]", 1, 'summon-rare')

# ══════════════════════════════════════════════════════════════════════
#  C-3. 장비 세공 신규 3종 — potionPct (3~8%) · drIgnore (+1~2) · evade (2~5%)
# ══════════════════════════════════════════════════════════════════════
rep("""  2: [
    { k: 'def', min: 1, max: 1, w: 26 },
    { k: 'mr', min: 1, max: 3, w: 16 },
    { k: 'dr', min: 1, max: 2, w: 12 },
    { k: 'crit', min: 1, max: 3, w: 22 },
    { k: 'raceDmg', min: 1, max: 1, w: 24 },
    { k: 'lumenPct', min: 2, max: 5, w: 14 },
    { k: 'expPct', min: 2, max: 5, w: 14 },
    { k: 'dropPct', min: 2, max: 5, w: 10 },
  ],
  3: [
    { k: 'hp', min: 1, max: 3, w: 28 },
    { k: 'mp', min: 1, max: 3, w: 20 },
    { k: 'regen', min: 1, max: 2, w: 24 },
    { k: 'mpRegen', min: 1, max: 1, w: 20 },
    { k: 'moveSpd', min: 2, max: 5, w: 16 },
  ],""",
"""  2: [
    { k: 'def', min: 1, max: 1, w: 26 },
    { k: 'mr', min: 1, max: 3, w: 16 },
    { k: 'dr', min: 1, max: 2, w: 12 },
    { k: 'crit', min: 1, max: 3, w: 22 },
    { k: 'raceDmg', min: 1, max: 1, w: 24 },
    { k: 'lumenPct', min: 2, max: 5, w: 14 },
    { k: 'expPct', min: 2, max: 5, w: 14 },
    { k: 'dropPct', min: 2, max: 5, w: 10 },
    { k: 'drIgnore', min: 1, max: 2, w: 10 },   /* v5.6.26: 리덕션 무시 +1~2 */
    { k: 'evade', min: 2, max: 5, w: 12 },      /* v5.6.26: 회피 2~5% */
  ],
  3: [
    { k: 'hp', min: 1, max: 3, w: 28 },
    { k: 'mp', min: 1, max: 3, w: 20 },
    { k: 'regen', min: 1, max: 2, w: 24 },
    { k: 'mpRegen', min: 1, max: 1, w: 20 },
    { k: 'moveSpd', min: 2, max: 5, w: 16 },
    { k: 'potionPct', min: 3, max: 8, w: 14 },  /* v5.6.26: 물약 회복량 +3~8% */
  ],""", 1, 'opt-pools')

rep("  def: 'AC', mr: 'MR', dr: '리덕', crit: '치명타', lumenPct: '루멘', expPct: '경험치', dropPct: '드롭', hp: 'HP', mp: 'MP', regen: 'HP 회복', mpRegen: 'MP 회복', moveSpd: '이속' };\nconst OPT_PCT = { spd: 1, mr: 1, dr: 1, crit: 1, lumenPct: 1, expPct: 1, dropPct: 1, moveSpd: 1 };\nconst OPT_TIER_OF = { str: 1, dex: 1, int: 1, con: 1, wis: 1, cha: 1, leech: 1, spd: 1, atk: 1, hit: 1,\n  def: 2, mr: 2, dr: 2, crit: 2, raceDmg: 2, lumenPct: 2, expPct: 2, dropPct: 2, hp: 3, mp: 3, regen: 3, mpRegen: 3, moveSpd: 3 };",
    "  def: 'AC', mr: 'MR', dr: '리덕', crit: '치명타', lumenPct: '루멘', expPct: '경험치', dropPct: '드롭', hp: 'HP', mp: 'MP', regen: 'HP 회복', mpRegen: 'MP 회복', moveSpd: '이속',\n  potionPct: '물약 회복', drIgnore: '리덕 무시', evade: '회피' };   // v5.6.26 신규 3종\nconst OPT_PCT = { spd: 1, mr: 1, dr: 1, crit: 1, lumenPct: 1, expPct: 1, dropPct: 1, moveSpd: 1, potionPct: 1, evade: 1 };\nconst OPT_TIER_OF = { str: 1, dex: 1, int: 1, con: 1, wis: 1, cha: 1, leech: 1, spd: 1, atk: 1, hit: 1,\n  def: 2, mr: 2, dr: 2, crit: 2, raceDmg: 2, lumenPct: 2, expPct: 2, dropPct: 2, drIgnore: 2, evade: 2, hp: 3, mp: 3, regen: 3, mpRegen: 3, moveSpd: 3, potionPct: 3 };", 1, 'opt-labels')

rep("function itemOptStats(it) {\n  const t = { str: 0, dex: 0, int: 0, con: 0, wis: 0, cha: 0, atk: 0, def: 0, hp: 0, mp: 0, crit: 0, spd: 0, hit: 0, mr: 0, dr: 0, regen: 0, mpRegen: 0, leech: 0, moveSpd: 0, lumenPct: 0, expPct: 0, dropPct: 0, raceDmg: {} };",
    "function itemOptStats(it) {\n  const t = { str: 0, dex: 0, int: 0, con: 0, wis: 0, cha: 0, atk: 0, def: 0, hp: 0, mp: 0, crit: 0, spd: 0, hit: 0, mr: 0, dr: 0, regen: 0, mpRegen: 0, leech: 0, moveSpd: 0, lumenPct: 0, expPct: 0, dropPct: 0, potionPct: 0, drIgnore: 0, evade: 0, raceDmg: {} };", 1, 'itemOptStats')

rep("function gearTotalsOf(cid) {\n  const t = { atk: 0, def: 0, hp: 0, mp: 0, crit: 0, skill: 0, spd: 0, critDmg: 0, str: 0, dex: 0, int: 0, con: 0, wis: 0, cha: 0, hit: 0, mr: 0, dr: 0, regen: 0, mpRegen: 0, leech: 0, moveSpd: 0, lumenPct: 0, expPct: 0, dropPct: 0, raceDmg: {} };",
    "function gearTotalsOf(cid) {\n  const t = { atk: 0, def: 0, hp: 0, mp: 0, crit: 0, skill: 0, spd: 0, critDmg: 0, str: 0, dex: 0, int: 0, con: 0, wis: 0, cha: 0, hit: 0, mr: 0, dr: 0, regen: 0, mpRegen: 0, leech: 0, moveSpd: 0, lumenPct: 0, expPct: 0, dropPct: 0, potionPct: 0, drIgnore: 0, evade: 0, raceDmg: {} };", 1, 'gearTotalsOf')

rep("  s += n('lumenPct') * 1.5 + n('expPct') * 1.8 + n('dropPct') * 1.4;",
    "  s += n('lumenPct') * 1.5 + n('expPct') * 1.8 + n('dropPct') * 1.4;\n  s += n('potionPct') * 1.6 + n('drIgnore') * 4.0 + n('evade') * 2.5;   // v5.6.26 신규 3종", 1, 'gearScoreOf')

rep("  const eq = (typeof gearTotalsOf === 'function' && typeof save !== 'undefined' && save) ? gearTotalsOf(c.id) : { atk: 0, def: 0, hp: 0, mp: 0, crit: 0, skill: 0, spd: 0, critDmg: 0, str: 0, dex: 0, int: 0, con: 0, wis: 0, cha: 0, hit: 0, mr: 0, dr: 0, regen: 0, mpRegen: 0, leech: 0, moveSpd: 0, lumenPct: 0, expPct: 0, dropPct: 0, raceDmg: {} };",
    "  const eq = (typeof gearTotalsOf === 'function' && typeof save !== 'undefined' && save) ? gearTotalsOf(c.id) : { atk: 0, def: 0, hp: 0, mp: 0, crit: 0, skill: 0, spd: 0, critDmg: 0, str: 0, dex: 0, int: 0, con: 0, wis: 0, cha: 0, hit: 0, mr: 0, dr: 0, regen: 0, mpRegen: 0, leech: 0, moveSpd: 0, lumenPct: 0, expPct: 0, dropPct: 0, potionPct: 0, drIgnore: 0, evade: 0, raceDmg: {} };", 1, 'recalc-eq-default')

rep("""  c.regen = (m.regenAdd || 0) + (eq.regen || 0);
  c.mpRegen = (m.mpRegenAdd || 0) + (eq.mpRegen || 0);
  c.leech = (eq.leech || 0) + (m.leechAdd || 0);""",
"""  c.regen = (m.regenAdd || 0) + (eq.regen || 0);
  c.mpRegen = (m.mpRegenAdd || 0) + (eq.mpRegen || 0);
  c.leech = (eq.leech || 0) + (m.leechAdd || 0);
  /* v5.6.26 장비 세공 신규 3종 — 물약 회복량 +% · 리덕션 무시 +%p · 회피 +% */
  c.potionPct = Math.max(0, eq.potionPct || 0);
  c.drIgnore = Math.max(0, eq.drIgnore || 0);
  c.evade = Math.max(0, Math.min(30, eq.evade || 0));""", 1, 'recalc-new-fields')

rep("  c.combatPower = Math.max(1, Math.round(c.atk * 24 + c.def * 32 + c.hpMax * 0.96 + c.mpMax * 0.4 + c.crit * 8 + c.skillPow * 5.2 + c.hit * 3 + c.dr * 120 + c.mr * 0.8 + (c.regen + c.mpRegen) * 4 + c.leech * 8));",
    "  c.combatPower = Math.max(1, Math.round(c.atk * 24 + c.def * 32 + c.hpMax * 0.96 + c.mpMax * 0.4 + c.crit * 8 + c.skillPow * 5.2 + c.hit * 3 + c.dr * 120 + c.mr * 0.8 + (c.regen + c.mpRegen) * 4 + c.leech * 8 + (c.potionPct || 0) * 3.5 + (c.drIgnore || 0) * 18 + (c.evade || 0) * 11));   // v5.6.26: 세공 신규 3종 반영", 1, 'combatPower')

rep("""function potionHealValue(kind, c) {
  const d = POTION_DEFS[kind] || POTION_DEFS.red;
  return d.stat === 'hp' ? Math.max(d.min, Math.round(c.hpMax * d.pct)) : Math.max(d.min, Math.round(c.mpMax * d.pct));
}""",
"""function potionHealValue(kind, c) {
  const d = POTION_DEFS[kind] || POTION_DEFS.red;
  const _pm = 1 + (c && c.potionPct ? c.potionPct / 100 : 0);   // v5.6.26 세공 «물약 회복» +3~8%
  return d.stat === 'hp' ? Math.max(d.min, Math.round(c.hpMax * d.pct * _pm)) : Math.max(d.min, Math.round(c.mpMax * d.pct * _pm));
}""", 1, 'potionHealValue')

# evade — 피격(damageAlly) 회피
rep("""  if (!u.alive || !u.comp) return;
  const c = u.comp;
  if (u.invulnT > 0 || u.shieldT > 0) return;
  const dmg = Math.max(1, Math.round((raw - c.def * 0.8) * (1 - (c.dr || 0)) * (1 - (c.mr || 0) / 100)));""",
"""  if (!u.alive || !u.comp) return;
  const c = u.comp;
  if (u.invulnT > 0 || u.shieldT > 0) return;
  /* v5.6.26 세공 «회피» 2~5% — 피격 시 회피 확률 (EVADE 플로터 · 피해 0) */
  if ((c.evade || 0) > 0 && Math.random() * 100 < c.evade) {
    try { spawnFloater(u.x + rand(-0.05, 0.05), MODELS[u.kind].nativeH * uBase(u) * 0.72, u.z, 'EVADE', 'miss', '#9fd8ff', u.id); } catch (err) {}
    state.evadeAllyN = (state.evadeAllyN || 0) + 1;
    return;
  }
  const dmg = Math.max(1, Math.round((raw - c.def * 0.8) * (1 - (c.dr || 0)) * (1 - (c.mr || 0) / 100)));""", 1, 'damageAlly-evade')

# duelDamage — drIgnore 반영
rep("  const dmg = Math.max(1, Math.round(raw * mit * (1 - (d.dr || 0)) * (1 - (d.mr || 0) / 100) * DUEL_DMG_SCALE));",
    "  const _effDr = Math.max(0, (d.dr || 0) - (c.drIgnore || 0) / 100);   // v5.6.26 세공 «리덕 무시» +1~2%p\n  const dmg = Math.max(1, Math.round(raw * mit * (1 - _effDr) * (1 - (d.mr || 0) / 100) * DUEL_DMG_SCALE));", 1, 'duelDamage-drIgnore')

# 결투 피격 회피 (onDuelStrike)
rep("""  const r = duelDamage(u, other, isSkill, sk);
  other.hp = Math.max(0, other.hp - r.dmg);""",
"""  /* v5.6.26 세공 «회피» — 결투장 피격도 회피 (EVADE · 피해 0) */
  if ((d.evade || 0) > 0 && Math.random() * 100 < d.evade) {
    try { spawnFloater(other.x + rand(-0.05, 0.05), hitY0, other.z, 'EVADE', 'miss', '#9fd8ff', other.id); } catch (e) {}
    state.evadeAllyN = (state.evadeAllyN || 0) + 1;
    u.castSkill = false; u.duelSkill = null;
    return;
  }
  const r = duelDamage(u, other, isSkill, sk);
  other.hp = Math.max(0, other.hp - r.dmg);""", 1, 'duel-evade')

# ══════════════════════════════════════════════════════════════════════
#  C-4. 새로 시작/리셋 기본 리더 = 검성 (sword_saint_v4) — 기존 세이브 유지
# ══════════════════════════════════════════════════════════════════════
rep("const EAGER_KEYS = ['seiren', 'karina', 'slime', 'goblin', 'kobalt', 'orc'];   // v5.3: 시작 리더 세이렌 우선 + 카리나(기존 세이브·컬렉션) + 태초의 섬 순정 4인방",
    "const EAGER_KEYS = ['sword_saint_v4', 'seiren', 'karina', 'slime', 'goblin', 'kobalt', 'orc'];   // v5.6.26 (#69682): 새로 시작/리셋 기본 리더 = 검성 — EAGER 맨 앞 · 기존 세이브(세이렌 리더) 유지", 1, 'eager-keys')

rep("function makeKarina() {",
    """/* v5.6.26 (#69682): 새로 시작 / 리셋 기본 리더 «검성 (sword_saint_v4)» — 남성 · 186cm (1.1625× · 6.5~7등신) · [태초의] ALL +1 · 이상적인 키 STR +2 */
function makeSwordSaintLeader() {
  const st = Object.assign({}, GRADE_STATS.hidden);
  st.str += 1; st.con += 1;                       // 남성 가산
  st.str += 2;                                    // 이상적인 키 186cm → STR +2
  for (const k in st) st[k] += 1;                 // [태초의] 첫 운명의 동료 — ALL +1
  const comp = {
    id: 'karina', key: 'sword_saint_v4', name: '검성', sex: 'm', grade: 'hidden', race: '인간',
    cm: 186, base: +(186 / 160).toFixed(4), trait: 'guardian', keyBonus: '이상적인 키 · STR +2',
    doppel: false, first: true, lv: 1, exp: 0,
    title: '불멸의 검성', job: '검성', named: false,
  };
  comp.stats = st;
  return recalcComp(comp);
}
function makeKarina() {""", 1, 'makeSwordSaintLeader')

rep("    owned: [makeSeirenLeader()], party: [], nextId: 2, savedAt: now, createdAt: now,",
    "    owned: [makeSwordSaintLeader()], party: [], nextId: 2, savedAt: now, createdAt: now,   // v5.6.26 (#69682): 신규 시작 기본 리더 = 검성", 1, 'defaultSave-owned')

rep("  const owned = [makeSeirenLeader()];   // v5.3: 시작 리더는 세이렌 (카리나 에셋은 파일 보존)",
    "  const owned = [makeSwordSaintLeader()];   // v5.6.26 (#69682): 시작 리더 = 검성 (기존 v5 세이브는 손대지 않는다)", 1, 'migrate-owned')

# ══════════════════════════════════════════════════════════════════════
#  C-5. 신규 고유 영웅 «셀레네 (Selene)» — 영웅 · 창병 · dark_elf 리깅 3D + spear_opt.glb 재사용
# ══════════════════════════════════════════════════════════════════════
rep("const MOTION_CLASS = {\n  /* v5.5: 직업별 전신 빅 스윙 — 기사(melee) · 검성(saint) · 쌍검/암살(seiren: 세이렌·제이드) · 궁수(archer) · 법사(mage) · 창병(lancer) */\n  karina: 'melee', normal01_m: 'melee', normal02_f: 'melee', rare01_m_lord: 'melee', rare02_f_lord: 'melee', bea: 'melee', serena: 'melee', rowen: 'melee', jade: 'seiren', garent: 'melee',",
    "const MOTION_CLASS = {\n  /* v5.5: 직업별 전신 빅 스윙 — 기사(melee) · 검성(saint) · 쌍검/암살(seiren: 세이렌·제이드) · 궁수(archer) · 법사(mage) · 창병(lancer) */\n  karina: 'melee', normal01_m: 'melee', normal02_f: 'melee', rare01_m_lord: 'melee', rare02_f_lord: 'melee', bea: 'melee', serena: 'melee', rowen: 'melee', jade: 'seiren', garent: 'melee', selene: 'lancer',   // v5.6.26: 셀레네 = 창병(lancer)", 1, 'motion-selene')

# MODELS — dark_elf 항목 복제 (현재 dark_elf 모델 정의 문자열 확인 후 삽입)
i0 = s.find("  dark_elf:")
assert i0 > 0
line_end = s.find('\n', i0)
dark_elf_line = s[i0:line_end]
print('DARK_ELF_LINE:', dark_elf_line[:400])
SELENE_MODEL = ("\n  /* v5.6.26 — 신규 고유 영웅 «셀레네 (Selene)» 영웅 · 창병 · 178cm (6.5~7등신 · dark_elf 65본 리깅 3D 재사용 · Tripo 0 크레딧) */\n"
                "  selene:          { key: 'selene',          label: '셀레네',       short: '셀레네',     sex: 'f', grade: 'epic',   cm: 178, base: 1.1125, nativeH: 0.981, halfW: 0.233, rigged: true,  eager: false, url: 'assets/dark_elf_h35_opt.glb',     bytes: 1109976, tris: 19474 },")
# dark_elf 모델 라인의 바로 뒤에 삽입
s = s[:line_end] + SELENE_MODEL + s[line_end:]
log.append(('MODELS.selene', 1))

# MODEL_KEYS — 'dark_elf' 뒤에 'selene' 추가 (첫 등장 1곳만)
rep("'dark_elf', 'dark_elf_warrior', 'dark_elf_archer', 'dark_elf_mage', 'dark_elf_guardian'", "'dark_elf', 'dark_elf_warrior', 'dark_elf_archer', 'dark_elf_mage', 'dark_elf_guardian', 'selene'", 1, 'model_keys-selene')
rep("'grove_warden', 'werewolf', 'dark_elf_archer'];   // v5.6.4", "'grove_warden', 'werewolf', 'dark_elf_archer', 'selene'];   // v5.6.26: 셀레네 · v5.6.4", 1, 'rigged_keys-selene')
rep("const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana', 'kartoon'];",
    "const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana', 'kartoon', 'selene'];", 1, 'named_model_keys-selene')

rep("    { key: 'kartoon', name: '카르툰', sex: 'm', cm: 195, race: '오크', title: '태초의 거석 제왕', job: '기사' },   // v5.6.5: 소환 풀 영웅 + ①-보스룸 진 보스 이중 등록 (195cm · 1.21875× · 65본 · RightHand 대검)\n  ],",
    "    { key: 'kartoon', name: '카르툰', sex: 'm', cm: 195, race: '오크', title: '태초의 거석 제왕', job: '기사' },   // v5.6.5: 소환 풀 영웅 + ①-보스룸 진 보스 이중 등록 (195cm · 1.21875× · 65본 · RightHand 대검)\n    { key: 'selene', name: '셀레네', sex: 'f', cm: 178, race: '다크엘프', title: '은발의 잔월', job: '창병' },   // v5.6.26: 신규 고유 영웅 — 백은 성채 수호자 → 모르가나 타락 후 합류 (178cm · 6.5~7등신 · 65본 · 장창 spear_opt.glb)\n  ],", 1, 'named_defs-selene')

rep("  kaien: 'spear',\n  /* v5.6.3: 모르가나(영웅·보스) 대검",
    "  kaien: 'spear', selene: 'spear',   // v5.6.26: 셀레네 — 기존 spear_opt.glb 재사용 (Tripo 0)\n  /* v5.6.3: 모르가나(영웅·보스) 대검", 1, 'job_weapon-selene')

rep("  lancer_common_m: 1.56, lancer_uncommon_f: 1.50, lancer_rare_m: 1.52, assassin_common_f: 1.30, assassin_uncommon_m: 1.28, assassin_rare_f: 1.25 };   // v5.6.4: 신규 창병 3종 · 쌍단검 3종",
    "  lancer_common_m: 1.56, lancer_uncommon_f: 1.50, lancer_rare_m: 1.52, assassin_common_f: 1.30, assassin_uncommon_m: 1.28, assassin_rare_f: 1.25, selene: 1.46 };   // v5.6.4: 신규 창병 3종 · 쌍단검 3종 · v5.6.26: 셀레네", 1, 'base_delay-selene')

rep("  lancer_common_m: 0.95, lancer_uncommon_f: 0.92, lancer_rare_m: 1.05, assassin_common_f: 0.56, assassin_uncommon_m: 0.57, assassin_rare_f: 0.58 };   // v5.6.4: 창병 0.92~1.05 · 쌍단검 0.56~0.58 계급도",
    "  lancer_common_m: 0.95, lancer_uncommon_f: 0.92, lancer_rare_m: 1.05, assassin_common_f: 0.56, assassin_uncommon_m: 0.57, assassin_rare_f: 0.58, selene: 1.02 };   // v5.6.4: 창병 0.92~1.05 · 쌍단검 0.56~0.58 계급도 · v5.6.26: 셀레네 1.02", 1, 'attack_range-selene')

rep("  lancer_common_m: '관통 찌르기', lancer_uncommon_f: '회오리 창', lancer_rare_m: '파천 창격', assassin_common_f: '그림자 비수', assassin_uncommon_m: '연환 단검', assassin_rare_f: '그림자 검무' };",
    "  lancer_common_m: '관통 찌르기', lancer_uncommon_f: '회오리 창', lancer_rare_m: '파천 창격', assassin_common_f: '그림자 비수', assassin_uncommon_m: '연환 단검', assassin_rare_f: '그림자 검무', selene: '잔월 창격' };", 1, 'skill_name-selene')

rep("  lancer_common_m: 'strike', lancer_uncommon_f: 'strike', lancer_rare_m: 'strike', assassin_common_f: 'strike', assassin_uncommon_m: 'strike', assassin_rare_f: 'strike' };",
    "  lancer_common_m: 'strike', lancer_uncommon_f: 'strike', lancer_rare_m: 'strike', assassin_common_f: 'strike', assassin_uncommon_m: 'strike', assassin_rare_f: 'strike', selene: 'strike' };", 1, 'ms_icon-selene')

# ══════════════════════════════════════════════════════════════════════
#  C-6. 세이렌 액티브 개편 «그림자 처형» (+ 분신당 공+1 제거)
# ══════════════════════════════════════════════════════════════════════
rep("function seirenCloneAtkBonus() { return (typeof karinaUnit !== 'undefined' && karinaUnit && karinaUnit.comp && karinaUnit.comp.key === 'seiren') ? seirenCloneAliveCount() : 0; }",
    "function seirenCloneAtkBonus() { return 0; }   // v5.6.26 (#69846): «분신당 공+1» 내장 패시브 제거 — 그림자 분신은 상시 패시브(소환·재소환 15초)로만 유지", 1, 'seirenCloneAtkBonus-zero')

rep("""  seiren_clone: { id: 'seiren_clone', key: 'seiren', slot: 0, unique: true, name: '그림자 분신', icon: HERO_ICONS.seiren_clone, mp: 8, cdMs: 15000, color: '#8b5cf6', kind: 'summon', mult: 1.0,
    desc: '50% : 50% 랜덤 소환 — 1기(본체 70% 능력치) 또는 2기(각 40% 능력치) · 재소환 15초 · 내장 패시브: 활성 분신 1기당 본체 공격력 +1' },""",
"""  seiren_clone: { id: 'seiren_clone', key: 'seiren', slot: 0, unique: true, name: '그림자 처형', icon: HERO_ICONS.seiren_clone, mp: 15, cdMs: 12000, color: '#8b5cf6', kind: 'execution', mult: 1.8,
    desc: '본체 + 생존 분신 전원 보라·흑 잔상 순간이동 → 대상 1명 포위 → 역수 쌍단검 X자 합동 급소 찌르기 (본체 180% + 생존 분신 1기당 +55%) · 분신은 상시 패시브(50:50 랜덤 · 1기 70% / 2기 각 40% · 사망 시 15초 재소환)' },""", 1, 'seiren-active-execution')

rep("""        let cd = 0, active = false;
        if (id === 'seiren_clone') { cd = shadowState.respawnT > 0 ? shadowState.respawnT : 0; active = seirenCloneAliveCount() > 0; }
        else { cd = (u && u.heroCd && u.heroCd[id]) || 0; }
        const cdMax = d.cdMs / 1000;
        const ready = cd <= 0.05;
        let tip;
        if (id === 'seiren_clone') {
          const n = seirenCloneAliveCount();
          tip = d.name + ' — ' + d.desc + (n > 0 ? ' · 현재 ' + n + '기 활동 중' : (cd > 0 ? ' · 재소환 ' + Math.ceil(cd) + '초' : ' · 소환 준비'));
        } else tip = d.name + ' — MP ' + d.mp + ' · 쿨타임 ' + cdMax + '초' + (cd > 0.05 ? ' · 남은 ' + Math.ceil(cd) + '초' : ' · 준비 완료');""",
"""        let cd = (u && u.heroCd && u.heroCd[id]) || 0, active = false;   // v5.6.26: 그림자 처형 = 일반 액티브 쿨타임 (분신 소환은 상시 패시브)
        const cdMax = d.cdMs / 1000;
        const ready = cd <= 0.05;
        let tip;
        if (id === 'seiren_clone') {
          const n = seirenCloneAliveCount();
          tip = d.name + ' — MP ' + d.mp + ' · 쿨타임 ' + cdMax + '초 · 본체 180% + 분신 1기당 +55%' + (n > 0 ? (' · 분신 ' + n + '기 합동') : ' · 생존 분신 0기(홀로 처형)') + (cd > 0.05 ? ' · 남은 ' + Math.ceil(cd) + '초' : ' · 준비 완료');
        } else tip = d.name + ' — MP ' + d.mp + ' · 쿨타임 ' + cdMax + '초' + (cd > 0.05 ? ' · 남은 ' + Math.ceil(cd) + '초' : ' · 준비 완료');""", 1, 'heroSkillSlots-seiren')

rep("        if (d.id === 'seiren_clone') { if (seirenCloneAliveCount() > 0 || shadowState.respawnT > 0) continue; }\n",
    "", 1, 'triggerAllyAttack-no-skip')

# 그림자 처형 함수 + dealAllyHit 분기
rep("    } else if (c.key === 'seiren') {\n      /* v5.6.18: 세이렌 4종 액티브 — 그림자 분신(소환) · 난무 · 암살 · 비기 (스킬별 실제 이름 + MP + 전용 효과) */\n      if (_hs) {\n        if (_hs.kind === 'flurry') {",
    "    } else if (c.key === 'seiren') {\n      /* v5.6.26: 세이렌 액티브 — 그림자 처형(전용) · 난무 · 암살 · 비기 (그림자 분신은 상시 패시브) */\n      if (_hs) {\n        if (_hs.kind === 'execution') {\n          try { seirenExecutionStrike(u, e, c, _hs, hitY); } catch (err) {}\n        } else if (_hs.kind === 'flurry') {", 1, 'dealAllyHit-execution-branch')

# 실행 함수 — seirenShadowRush 바로 뒤에 삽입
rep("const SEIREN_SHADOW_AI = { delayMin: 0.85, delayMax: 1.05, range: 0.70, chaseMul: 1.22, followMul: 1.35, attackDur: 0.40 };",
    """/* v5.6.26 (#69788 · #69797 · #69838 · #69846 · #69868) 🌑 그림자 처형 —
   본체 + 생존 분신 전원이 보라/흑 잔상 리본으로 순간이동 → 대상 1명 주위 포위 → 역수 쌍단검 X자 합동 급소 찌르기
   피해 = 기본 타격(100%) + 추가 (본체 80% + 생존 분신 1기당 55%) → 합계 본체 180% + 분신 1기당 +55% · (X자 죽음의 표식 지연 폭발은 제외) */
function seirenExecutionSpots(e, n) {
  const out = [];
  if (n <= 0) out.push([e.x, e.z + 0.78]);
  else if (n === 1) { out.push([e.x, e.z + 0.78], [e.x, e.z - 0.78]); }
  else { out.push([e.x, e.z + 0.78], [e.x - 0.68, e.z - 0.39], [e.x + 0.68, e.z - 0.39]); }
  return out;
}
function seirenExecutionStrike(u, e, c, hs, hitY) {
  const alive = (shadowState.perms || []).filter(sh => sh && sh.alive);
  const n = alive.length;
  const spots = seirenExecutionSpots(e, n);
  const eh = MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) : 0.7;
  const cy = eh * 0.58;
  const teleports = [{ unit: u, idx: 0 }].concat(alive.map((sh, i) => ({ unit: sh, idx: i + 1 })));
  for (const tp of teleports) {
    const unit = tp.unit;
    const fromX = unit.x, fromZ = unit.z;
    const sp = spots[Math.min(tp.idx, spots.length - 1)];
    const to = clampPosAt(sp[0], sp[1]);
    /* 출발지 — 보라/흑 잔상 리본 잔흔 */
    try {
      spawnRing(fromX, fromZ, 0x8b5cf6, 0.12, 0.78, 0.30, 0.03, 0.72);
      spawnBurst(fromX, 0.48, fromZ, 0x1b1030, 8, 0.85, 0.07, 0.34, 0.5);
      spawnSlashArc(fromX, 0.45, fromZ, 0x8b5cf6, 0.9, 0.5, 0.22, 1);
    } catch (err) {}
    /* 순간이동 — 대상 주위 포위 좌표로 (도착 잔상 리본) */
    unit.x = to.x; unit.z = to.z;
    const yaw = Math.atan2(e.x - unit.x, e.z - unit.z);
    unit.yaw = yaw; unit.targetYaw = yaw;
    unit.moving = false; unit.curSpd = 0; unit.walkSpeed = 0;
    try {
      spawnRing(to.x, to.z, 0x9d6bff, 0.10, 0.62, 0.26, 0.03, 0.7);
      spawnBurst(to.x, 0.55, to.z, 0xb084ff, 7, 0.8, 0.07, 0.36, 0.5);
      spawnSpark(to.x, 0.5, to.z, 0xb084ff, 0.22, 0.18);
    } catch (err) {}
    /* 궤적 리본 (출발 → 도착 방향) */
    try { spawnSlashArc((fromX + to.x) * 0.5, 0.5, (fromZ + to.z) * 0.5, 0x6d3bd6, 1.1, Math.atan2(e.x - unit.x, e.z - unit.z), 0.2, 1); } catch (err) {}
  }
  /* 2차: 합동 급소 찌르기 — 본체 80% + 분신 1기당 55% 추가 (총합 본체 180% + 55%/분신) */
  const _mult = 0.80 + 0.55 * n;
  const _extra = Math.max(1, Math.round((c.skillPow || c.atk * 2) * _mult * rand(0.92, 1.08)));
  ccContribAdd(e, u.isLeader ? 'hero' : 'comp', Math.min(_extra, Math.max(0, e.hp)));
  e.hp -= _extra; e.flashT = 0.06; e.punchT = 0.16;
  /* 역수 쌍단검 X자 교차 섬광 — 보라(0x9d6bff) + 흑(0x1b1030) 4겹 + 바닥 룬 파동 */
  try {
    spawnSlashArc(e.x, cy, e.z, 0x9d6bff, 1.75, 0.85, 0.36, 1);
    spawnSlashArc(e.x, cy, e.z, 0x9d6bff, 1.75, -0.85, 0.36, -1);
    spawnSlashArc(e.x, cy + 0.03, e.z, 0x1b1030, 1.5, 0.42, 0.32, 1);
    spawnSlashArc(e.x, cy + 0.03, e.z, 0x1b1030, 1.5, -0.42, 0.32, -1);
    spawnRing(e.x, e.z, 0x8b5cf6, 0.18, 1.55, 0.42, 0.04, 0.9);
    spawnRing(e.x, e.z, 0x1b1030, 0.10, 1.05, 0.34, 0.04, 0.85);
    spawnBurst(e.x, cy, e.z, 0x7c3aed, 18, 1.25, 0.09, 0.55, 0.8);
    spawnSpark(e.x, cy, e.z, 0xd8b4fe, 0.32, 0.2);
  } catch (err) {}
  try { spawnFloater(e.x + rand(-0.06, 0.06), hitY + 0.10, e.z, String(_extra), 'skill', hs ? hs.color : '#c4b5fd', e.id); } catch (err) {}
  try { spawnFloater(u.x, MODELS[u.kind].nativeH * uBase(u) + 0.30, u.z, '그림자 처형!', 'skillname', hs ? hs.color : '#c4b5fd', 6100 + (u.id || 0)); } catch (err) {}
  try { state.shakeT = Math.max(state.shakeT || 0, 0.16); state.shakeAmp = Math.min(0.05, Math.max(state.shakeAmp || 0, 0.03)); } catch (err) {}
  state.lastExecution = { at: Date.now(), clones: n, mult: +(_mult + 1).toFixed(2), extra: _extra, target: e.variant || e.kind, teleported: teleports.length, spots: teleports.map((tp) => ({ key: tp.unit.comp ? tp.unit.comp.key : 'shadow', x: +tp.unit.x.toFixed(2), z: +tp.unit.z.toFixed(2) })) };
  if (e.hp <= 0 && !e.dying) killEnemy(e, u);
  return { clones: n, extra: _extra };
}
const SEIREN_SHADOW_AI = { delayMin: 0.85, delayMax: 1.05, range: 0.70, chaseMul: 1.22, followMul: 1.35, attackDur: 0.40 };""", 1, 'seirenExecutionStrike')

# 결투: seiren_clone 스킵 제거 + duelExec + onDuelStrike
rep("      if (id === 'seiren_clone' && duelAliveClonesFor(u) > 0) continue;\n", "", 1, 'duelPickSkill-no-skip')
rep("    /* 그림자 분신 액티브 → 결투장 분신 소환 (없을 때 · 50:50 랜덤) */\n    if (sk && sk.kind === 'hero' && sk.hero && sk.hero.kind === 'summon') { try { if (duelAliveClonesFor(u) <= 0) duelSpawnClonesFor(u); } catch (e) {} }",
    "    /* v5.6.26: 그림자 처형 — 결투장에서도 본체 + 생존 분신 전원 포위 순간이동 (추가 피해 = 본체 80% + 분신 1기당 55%) */\n    if (sk && sk.kind === 'hero' && sk.hero && sk.hero.kind === 'execution') { try { duelShadowExecution(u, other, sk.hero); } catch (e) {} }", 1, 'onDuelStrike-execution')

# duelShadowExecution 함수 — duelSpawnClonesFor 앞에 삽입
rep("/* 세이렌 그림자 분신 — 결투장 소환 (50:50 랜덤 · 1기 본체 70% vs 2기 각 40%) */",
    """/* v5.6.26 🌑 그림자 처형 (결투장 · MP 15 · 쿨 12초 동일) — 본체 + 생존 분신 전원이 대상 주위로 순간이동 → X자 합동 급소 찌르기 */
function duelShadowExecution(u, other, hs) {
  const D = duelState;
  const clones = (D.aux || []).filter(a => a && a.kind === 'shadow' && a.ownerUnit === u && a.unit && a.unit.alive);
  const n = clones.length;
  const spots = seirenExecutionSpots(other, n);
  const eh = MODELS[other.kind] ? MODELS[other.kind].nativeH * uBase(other) : 0.7;
  const cy = eh * 0.58;
  const movers = [{ unit: u, idx: 0 }].concat(clones.map((a, i) => ({ unit: a.unit, idx: i + 1 })));
  for (const tp of movers) {
    const unit = tp.unit; const fx = unit.x, fz = unit.z;
    const sp = spots[Math.min(tp.idx, spots.length - 1)];
    const tx = clampPosAt(sp[0], sp[1]);
    try { spawnRing(fx, fz, 0x8b5cf6, 0.12, 0.78, 0.30, 0.03, 0.72); spawnBurst(fx, 0.48, fz, 0x1b1030, 8, 0.85, 0.07, 0.34, 0.5); } catch (e) {}
    unit.x = tx.x; unit.z = tx.z; unit.yaw = Math.atan2(other.x - tx.x, other.z - tx.z); unit.targetYaw = unit.yaw;
    try { spawnRing(tx.x, tx.z, 0x9d6bff, 0.10, 0.62, 0.26, 0.03, 0.7); spawnBurst(tx.x, 0.55, tx.z, 0xb084ff, 7, 0.8, 0.07, 0.36, 0.5); } catch (e) {}
  }
  const _mult = 0.80 + 0.55 * n;
  const _extra = Math.max(1, Math.round((u.comp.skillPow || u.comp.atk * 2) * _mult * rand(0.92, 1.08)));
  other.hp = Math.max(0, other.hp - _extra);
  other.flashT = 0.06; other.punchT = 0.16;
  try {
    spawnSlashArc(other.x, cy, other.z, 0x9d6bff, 1.75, 0.85, 0.36, 1);
    spawnSlashArc(other.x, cy, other.z, 0x9d6bff, 1.75, -0.85, 0.36, -1);
    spawnSlashArc(other.x, cy + 0.03, other.z, 0x1b1030, 1.5, 0.42, 0.32, 1);
    spawnSlashArc(other.x, cy + 0.03, other.z, 0x1b1030, 1.5, -0.42, 0.32, -1);
    spawnRing(other.x, other.z, 0x8b5cf6, 0.18, 1.55, 0.42, 0.04, 0.9);
    spawnBurst(other.x, cy, other.z, 0x7c3aed, 18, 1.25, 0.09, 0.55, 0.8);
  } catch (e) {}
  try { spawnFloater(other.x + rand(-0.06, 0.06), eh * 0.62 + 0.10, other.z, String(_extra), 'skill', hs ? hs.color : '#c4b5fd', other.id); } catch (e) {}
  try { spawnFloater(other.x, eh + 0.34, other.z, '그림자 처형!', 'skillname', hs ? hs.color : '#c4b5fd', 6100 + (u.id || 0)); } catch (e) {}
  D.damage[D.units[0] === u ? 'a' : 'b'] += _extra;
  if (D.log.length < 120) D.log.push({ t: +D.t.toFixed(2), by: u.comp.name, skillName: '그림자 처형', mp: hs ? hs.mp : 15, dmg: _extra, crit: false, skill: true, attHp: Math.round(u.hp), defHp: Math.round(other.hp), execClones: n });
  state.lastExecution = { at: Date.now(), clones: n, mult: +(_mult + 1).toFixed(2), extra: _extra, target: other.comp ? other.comp.name : 'duel', teleported: movers.length, duel: true };
  /* HP 30% 안전 중단 판정 (기본 타격과 동일 규칙) */
  const dd = other.comp;
  if (other.hp / dd.hpMax <= D.safeStop + 1e-6) {
    other.hp = Math.max(1, Math.floor(dd.hpMax * D.safeStop));
    endDuel(u.comp.id, 'safe');
  }
  return { clones: n, extra: _extra };
}
/* 세이렌 그림자 분신 — 결투장 소환 (50:50 랜덤 · 1기 본체 70% vs 2기 각 40%) */""", 1, 'duelShadowExecution')

# ══════════════════════════════════════════════════════════════════════
#  C-7. 자동사냥 타게팅 개선 (#70210 · 리니지W식)
# ══════════════════════════════════════════════════════════════════════
rep("""  const prevTgt = u.target;
  const tgt = (u.target && !u.target.dying && u.target.hp > 0) ? u.target : nearestEnemy(u, 7.5);
  u.target = tgt;""",
"""  const prevTgt = u.target;
  /* v5.6.26 (#70210 · 리니지W식 자동사냥 타게팅): 현재 타겟이 2.5wu 초과로 멀고, 반경 1.5wu 안에 «나를 공격 중» 또는 더 가까운 적이 있으면 즉시 전환.
     탐색 우선순위 = 나를 때리는 적(e.target === u) → 최단 거리 적 · 자동 탐색 반경 7.5 → 5.5wu (몹 몰고 딴 구역으로 새는 현상 차단 · 결투장·rush 모드 영향 0) */
  const tgt = (function v5626PickLeaderTarget(uu) {
    if (isAllySafe(uu)) return null;
    let cur = (uu.target && !uu.target.dying && uu.target.hp > 0) ? uu.target : null;
    let near = null, nearScore = 1e9, nearD = 1e9;
    const rush = !!(state.v5625Travel && state.v5625Travel.active);
    if (!rush) {
      for (const e of enemies) {
        if (!e || e.dying || e.hp <= 0 || e._returning) continue;
        const dd = Math.hypot(e.x - uu.x, e.z - uu.z);
        if (dd > 5.5) continue;
        const hittingMe = (e.target === uu);
        const sc = dd - (hittingMe ? 100 : 0) - (e.provoked ? 0.2 : 0);
        if (sc < nearScore) { nearScore = sc; near = e; nearD = dd; }
      }
    }
    if (cur) {
      const dc = Math.hypot(cur.x - uu.x, cur.z - uu.z);
      if (dc > 2.5 && near && near !== cur && nearD <= 1.5 && (nearD < dc || near.target === uu)) {
        state.lastTargetSwitch = { from: cur.variant || cur.kind, to: near.variant || near.kind, dFrom: +dc.toFixed(2), dTo: +nearD.toFixed(2), hitting: near.target === uu, at: Date.now() };
        cur = near;
      }
      return cur;
    }
    if (near) return near;
    return nearestEnemy(uu, 5.5);
  })(u);
  u.target = tgt;""", 1, 'leader-targeting-70210')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)
