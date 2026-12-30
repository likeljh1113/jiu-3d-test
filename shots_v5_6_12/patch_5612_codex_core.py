#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.12 — 도감 정수 4단계 마일스톤(1/5/10/50) + 하드코어 드랍률 (jiu3d_codex_synth_core.js)"""
import io
ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/assets/jiu3d_codex_synth_core.js'
src = io.open(P, encoding='utf-8').read()
LOG = []

def rep(old, new, n=1, tag=''):
    global src
    c = src.count(old)
    if c != n:
        raise SystemExit('ANCHOR %d != %d :: %s :: %r' % (c, n, tag, old[:120]))
    src = src.replace(old, new); LOG.append(tag)

# ── 1. TOKEN_GRADE_INFO — 하드코어 드랍률 (일반 1.5 · 변종 1 · 정예 0.8 · 중간보스 5 · 보스 15) + 4단계 마일스톤 보너스 표 ──
rep('''  var TOKEN_LABEL = '정수';
  var EXPED_TOKEN_RATE_MUL = 0.5;   /* [제안값] 원정 귀환 정수 드롭 배수 (기본 처치 드롭률 0.5배) */
  var TOKEN_GRADE_ORDER = ['common', 'variant', 'elite', 'midboss', 'boss'];
  var TOKEN_GRADE_INFO = {
    common:  { key: 'common',  name: '일반',     target: 10, dropPct: 15,  bonus: { HP: 1 } },
    variant: { key: 'variant', name: '변종',     target: 7,  dropPct: 10,  bonus: { ATK: 1 } },
    elite:   { key: 'elite',   name: '정예',     target: 5,  dropPct: 8,   bonus: { STR: 1, HP: 2 } },
    midboss: { key: 'midboss', name: '중간보스', target: 3,  dropPct: 25,  bonus: { STR: 1, ATK: 1, HP: 3 } },
    boss:    { key: 'boss',    name: '보스',     target: 0,  dropPct: 100, bonus: null }   /* target · bonus 는 보스 등급 tier 로 결정 */
  };''',
'''  var TOKEN_LABEL = '정수';
  var EXPED_TOKEN_RATE_MUL = 0.5;   /* 원정 귀환 정수 드롭 배수 (기본 처치 드롭률 0.5배) */
  /* v5.6.12 (#62923·#62958·#62965): 도감 정수 4단계 마일스톤 1/5/10/50 + 하드코어 드랍률 확정
     · 드랍률: 일반 1.5% · 변종 1% · 정예 0.8% · 중간보스 5% · 보스 15% (구 15/10/8/25/100% 교체)
     · 모든 몬스터: 1개 · 5개 · 10개 · 50개 누적 달성마다 각 단계 영구 능력치를 각각 상승(중첩) */
  var TOKEN_MILESTONES = [1, 5, 10, 50];
  var TOKEN_GRADE_ORDER = ['common', 'variant', 'elite', 'midboss', 'boss'];
  var TOKEN_GRADE_INFO = {
    common:  { key: 'common',  name: '일반',     target: 50, dropPct: 1.5,  bonus: { HP: 1 } },
    variant: { key: 'variant', name: '변종',     target: 50, dropPct: 1.0,  bonus: { ATK: 1 } },
    elite:   { key: 'elite',   name: '정예',     target: 50, dropPct: 0.8,  bonus: { STR: 1, HP: 2 } },
    midboss: { key: 'midboss', name: '중간보스', target: 50, dropPct: 5.0,  bonus: { STR: 1, ATK: 1, HP: 3 } },
    boss:    { key: 'boss',    name: '보스',     target: 50, dropPct: 15.0, bonus: null }
  };
  /* 1개 → 5개 → 10개 → 50개 단계별 영구 능력치 (각 단계 수령 시 누적) */
  var TOKEN_MILESTONE_BONUS = {
    common:  [ { HP: 1 }, { AC: -1 }, { ATK: 1 }, { STR: 1, HP: 2 } ],
    variant: [ { ATK: 1 }, { HP: 2 }, { DEX: 1 }, { ATK: 2, STR: 1 } ],
    elite:   [ { STR: 1, HP: 2 }, { ATK: 1 }, { AC: -1 }, { STR: 2, ATK: 1, HP: 3 } ],
    midboss: [ { STR: 1, ATK: 1, HP: 3 }, { STR: 1, ATK: 1, AC: -1 }, { HP: 5, MP: 5 }, { STR: 2, ATK: 2, AC: -1, HP: 6 } ],
    boss:    [ { STR: 1, ATK: 1, AC: -1, HP: 3 }, { STR: 1, ATK: 1, HP: 4 }, { STR: 2, ATK: 1, AC: -1, HP: 5 }, { STR: 3, ATK: 2, AC: -2, HP: 8 } ]
  };''', 1, 'core:grade-info')

# ── 2. tokenDefOf — milestones 반환 ──
rep('''  function tokenDefOf(monsterId) {
    var id = str(monsterId, 64); var m = codexMonsterOf(id); if (!m) return null;
    var grade = tokenGradeOf(m);
    var gi = TOKEN_GRADE_INFO[grade] || TOKEN_GRADE_INFO.common;
    var target = gi.target, bonus = clone(gi.bonus), tier = 0;
    if (grade === 'boss') {
      tier = tokenBossTierOf(id, m);
      var tb = TOKEN_BOSS_TIERS[tier];
      target = tb.target; bonus = clone(tb.bonus);
    }
    var tname = tokenNameOf(m, grade);
    return {
      monsterId: id, monsterName: m.name3d, name: tname, tokenName: tname, essenceName: tname, label: TOKEN_LABEL,
      grade: grade, gradeName: gi.name, target: target, dropPct: gi.dropPct, bonus: bonus, boss: grade === 'boss', tier: tier
    };
  }''',
'''  function tokenMilestonesFor(grade) {
    var g = TOKEN_MILESTONE_BONUS[grade] ? grade : 'common';
    var arr = TOKEN_MILESTONE_BONUS[g] || TOKEN_MILESTONE_BONUS.common;
    var out = [];
    for (var i = 0; i < TOKEN_MILESTONES.length; i++) out.push({ step: i, n: TOKEN_MILESTONES[i], bonus: clone(arr[i] || {}) });
    return out;
  }
  function tokenRecTotal(rec) {
    if (!rec) return 0;
    var t = Math.floor(Number(rec.total));
    if (isFinite(t) && t >= 0) return t;
    return Math.max(0, Math.floor(Number(rec.n) || 0));
  }
  function tokenClaimedMap(st, id) {
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    var cm = st.claimedTiers[id];
    if (!cm || typeof cm !== 'object') { cm = {}; st.claimedTiers[id] = cm; }
    return cm;
  }
  function tokenReachedCount(total) { var n = 0; for (var i = 0; i < TOKEN_MILESTONES.length; i++) if (total >= TOKEN_MILESTONES[i]) n++; return n; }
  function tokenDefOf(monsterId) {
    var id = str(monsterId, 64); var m = codexMonsterOf(id); if (!m) return null;
    var grade = tokenGradeOf(m);
    var gi = TOKEN_GRADE_INFO[grade] || TOKEN_GRADE_INFO.common;
    var ms = tokenMilestonesFor(grade);
    var tname = tokenNameOf(m, grade);
    return {
      monsterId: id, monsterName: m.name3d, name: tname, tokenName: tname, essenceName: tname, label: TOKEN_LABEL,
      grade: grade, gradeName: gi.name, target: TOKEN_MILESTONES[TOKEN_MILESTONES.length - 1], dropPct: gi.dropPct,
      bonus: clone(ms[0].bonus), milestones: ms, boss: grade === 'boss', tier: grade === 'boss' ? tokenBossTierOf(id, m) : 0
    };
  }''', 1, 'core:tokenDefOf')

# ── 3. codexTokenList .. codexTokenReset 블록 교체 ──
a = src.index('  function codexTokenList() {')
b_marker = '  function codexTokenReset() { S.codex.tokens = {}; S.codex.claimed = {}; persist(); return true; }\n'
b = src.index(b_marker) + len(b_marker)
NEW_BLOCK = r'''  function codexTokenList() {
    var st = ensure().codex; var out = [];
    if (!st.tokens || typeof st.tokens !== 'object') st.tokens = {};
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    rosterMonsterIds().forEach(function (id) {
      var def = tokenDefOf(id); if (!def) return;
      var rec = (st.tokens && st.tokens[id]) || { n: 0, total: 0 };
      var total = tokenRecTotal(rec);
      var cm = (st.claimedTiers && st.claimedTiers[id]) || {};
      var ms = def.milestones.map(function (mm, i) { return { step: i, n: mm.n, bonus: clone(mm.bonus), reached: total >= mm.n, claimed: cm[i] === true }; });
      var claimedCount = 0; ms.forEach(function (x) { if (x.claimed) claimedCount++; });
      var reachedCount = tokenReachedCount(total);
      out.push({
        monsterId: id, tokenName: def.tokenName, grade: def.grade, gradeName: def.gradeName, target: def.target, dropPct: def.dropPct,
        bonus: clone(def.bonus), tier: def.tier, registered: Math.min(def.target, total), total: total, milestones: ms,
        complete: reachedCount >= TOKEN_MILESTONES.length, allClaimed: claimedCount >= TOKEN_MILESTONES.length,
        claimable: ms.some(function (x) { return x.reached && !x.claimed; }),
        claimed: claimedCount > 0, claimedCount: claimedCount, reachedCount: reachedCount,
        kills: Math.max(0, Math.floor(st.kills[id] || 0))
      });
    });
    return out;
  }
  function codexBonusTotal() {
    var st = ensure().codex; var total = {};
    rosterMonsterIds().forEach(function (id) {
      var def = tokenDefOf(id); if (!def) return;
      var cm = (st.claimedTiers && st.claimedTiers[id]) || {};
      def.milestones.forEach(function (mm, i) {
        if (cm[i] !== true) return;
        Object.keys(mm.bonus).forEach(function (k) { total[k] = (total[k] || 0) + mm.bonus[k]; });
      });
    });
    return total;
  }
  function codexTokenSummary() {
    var list = codexTokenList();
    var registeredSpecies = 0, completed = 0, claimed = 0, claimable = 0;
    list.forEach(function (t) {
      if (t.registered > 0) registeredSpecies++;
      if (t.complete) completed++;
      claimed += t.claimedCount || 0;
      claimable += (t.milestones || []).filter(function (x) { return x.reached && !x.claimed; }).length;
    });
    return {
      label: TOKEN_LABEL, speciesTotal: list.length, registeredSpecies: registeredSpecies, completed: completed, claimed: claimed, claimable: claimable,
      unclaimed: claimable, milestones: TOKEN_MILESTONES.slice(), bonusTotal: codexBonusTotal(), list: list
    };
  }
  function applyCodexBonusToSave(save, bonus, monsterId) {
    if (!save || typeof save !== 'object') return null;
    if (!save.codexBonus || typeof save.codexBonus !== 'object') save.codexBonus = {};
    Object.keys(bonus).forEach(function (k) { save.codexBonus[k] = num0(save.codexBonus[k], 0) + bonus[k]; });
    if (!save.codexClaimed || typeof save.codexClaimed !== 'object') save.codexClaimed = {};
    save.codexClaimed[monsterId] = true;
    return clone(save.codexBonus);
  }

  /* 정수 등록 — registerToken(save, monsterId, count): 누적 total += count · n = min(50, 누적) (4단계 마일스톤 1/5/10/50) */
  function codexRegisterToken(save, monsterId, count) {
    var id = str(monsterId, 64);
    var def = tokenDefOf(id);
    if (!def) return { ok: false, error: 'UNKNOWN_MONSTER', monsterId: id };
    var add = Math.max(1, Math.floor(Number(count) || 1));
    var st = ensure().codex;
    if (!st.tokens || typeof st.tokens !== 'object') st.tokens = {};
    if (!st.claimed || typeof st.claimed !== 'object') st.claimed = {};
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    var rec = st.tokens[id];
    if (!rec || typeof rec !== 'object') rec = { n: 0, total: 0 };
    var maxN = TOKEN_MILESTONES[TOKEN_MILESTONES.length - 1];
    var totalBefore = tokenRecTotal(rec);
    rec.total = totalBefore + add;
    rec.n = Math.min(maxN, totalBefore + add);
    st.tokens[id] = rec;
    if (save && typeof save === 'object') {
      if (!save.codexTokens || typeof save.codexTokens !== 'object') save.codexTokens = {};
      save.codexTokens[id] = rec.n;
    }
    persist();
    var total = rec.total;
    var ms = def.milestones.map(function (mm, i) { return { step: i, n: mm.n, bonus: clone(mm.bonus), reached: total >= mm.n, claimed: ((st.claimedTiers[id] || {})[i] === true) }; });
    var beforeC = Math.min(def.target, totalBefore), afterC = Math.min(def.target, total);
    return {
      ok: true, monsterId: id, tokenName: def.tokenName, essenceName: def.tokenName, grade: def.grade, gradeName: def.gradeName,
      target: def.target, before: beforeC, after: afterC, added: afterC - beforeC, total: total, totalBefore: totalBefore,
      complete: total >= maxN, reachedCount: tokenReachedCount(total), milestones: ms, claimedTiers: clone(st.claimedTiers[id] || {}), bonus: clone(def.bonus)
    };
  }

  /* 단계별 영구 능력치 수령 — claimCodexBonus(save, monsterId, step?): step 생략 시 가장 낮은 «달성·미수령» 단계 1개 */
  function codexClaimBonus(save, monsterId, step) {
    var id = str(monsterId, 64);
    var def = tokenDefOf(id);
    if (!def) return { ok: false, error: 'UNKNOWN_MONSTER', monsterId: id };
    var st = ensure().codex;
    if (!st.tokens || typeof st.tokens !== 'object') st.tokens = {};
    if (!st.claimed || typeof st.claimed !== 'object') st.claimed = {};
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    var rec = st.tokens[id] || { n: 0, total: 0 };
    var total = tokenRecTotal(rec);
    var cm = tokenClaimedMap(st, id);
    var idx = -1;
    if (step != null && step !== '') {
      idx = Math.floor(Number(step));
      if (!(idx >= 0 && idx < def.milestones.length)) return { ok: false, error: 'BAD_TIER', monsterId: id, tokenName: def.tokenName, steps: TOKEN_MILESTONES.slice() };
    } else {
      for (var i = 0; i < def.milestones.length; i++) if (total >= def.milestones[i].n && cm[i] !== true) { idx = i; break; }
      if (idx < 0) return { ok: false, error: (total < def.milestones[0].n ? 'NOT_COMPLETE' : 'ALREADY_CLAIMED'), monsterId: id, tokenName: def.tokenName, total: total };
    }
    var mm = def.milestones[idx];
    if (total < mm.n) return { ok: false, error: 'NOT_COMPLETE', monsterId: id, tokenName: def.tokenName, step: idx, milestone: mm.n, required: mm.n, total: total };
    if (cm[idx] === true) return { ok: false, error: 'ALREADY_CLAIMED', monsterId: id, tokenName: def.tokenName, step: idx, milestone: mm.n, bonus: clone(mm.bonus) };
    cm[idx] = true;
    st.claimedTiers[id] = cm;
    var applied = false, saveBonus = null;
    var h = hook('applyCodexBonus');
    if (h) { try { saveBonus = h(save, clone(mm.bonus), id, clone(def), idx); applied = true; } catch (e) { saveBonus = null; } }
    else if (save && typeof save === 'object') { saveBonus = applyCodexBonusToSave(save, mm.bonus, id); applied = true; }
    var allClaimed = true; for (var j = 0; j < def.milestones.length; j++) if (cm[j] !== true) allClaimed = false;
    if (allClaimed) st.claimed[id] = true;
    persist();
    return {
      ok: true, monsterId: id, tokenName: def.tokenName, essenceName: def.tokenName, grade: def.grade, gradeName: def.gradeName,
      step: idx, tierIndex: idx, milestone: mm.n, required: mm.n, target: def.target, bonus: clone(mm.bonus), applied: applied, saveBonus: saveBonus,
      bonusTotal: codexBonusTotal(), claimedTiers: clone(cm), allClaimed: allClaimed
    };
  }

  /* 기본 처치 드롭 판정 — rollTokenDrop(monsterId, rand) */
  function codexRollTokenDrop(monsterId, rand) {
    var id = str(monsterId, 64);
    var def = tokenDefOf(id);
    if (!def) return { ok: false, error: 'UNKNOWN_MONSTER', monsterId: id };
    var r;
    if (typeof rand === 'function') r = Number(rand());
    else if (typeof rand === 'number' && isFinite(rand)) r = rand;
    else r = rand01();
    if (!(r >= 0)) r = 0; if (r >= 1) r = 0.999999999;
    var dropped = (r * 100) < def.dropPct;
    return { ok: true, monsterId: id, tokenName: def.tokenName, essenceName: def.tokenName, grade: def.grade, gradeName: def.gradeName, dropped: dropped, count: dropped ? 1 : 0, chancePct: def.dropPct, roll: Math.round(r * 1000) / 1000 };
  }

  /* 처치 1마리 → 드롭 판정 + 즉시 등록 — onKillToken(save, monsterId, rand) */
  function codexOnKillToken(save, monsterId, rand) {
    var r = codexRollTokenDrop(monsterId, rand);
    if (!r.ok || !r.dropped) return r;
    var reg = codexRegisterToken(save, monsterId, 1);
    if (!reg.ok) return reg;
    return {
      ok: true, monsterId: reg.monsterId, tokenName: r.tokenName, essenceName: r.tokenName, grade: r.grade, gradeName: r.gradeName,
      dropped: true, count: 1, chancePct: r.chancePct, roll: r.roll,
      before: reg.before, after: reg.after, total: reg.total, target: reg.target, complete: reg.complete, reachedCount: reg.reachedCount, milestones: reg.milestones
    };
  }

  /* 원정 귀환 보상 연동 — grantExpeditionTokens(save, opts, rand) */
  function codexGrantExpeditionTokens(save, opts, rand) {
    opts = opts || {};
    var mult = (opts.mult != null && isFinite(Number(opts.mult))) ? Math.max(0, Number(opts.mult)) : EXPED_TOKEN_RATE_MUL;
    var killMap = {};
    if (opts.killsByMonster && typeof opts.killsByMonster === 'object') {
      killMap = opts.killsByMonster;
    } else if (Array.isArray(opts.monsterIds) && opts.monsterIds.length) {
      var total = Math.max(0, Math.floor(Number(opts.kills) || 0)); var n = opts.monsterIds.length;
      var base = Math.floor(total / n), rem = total % n;
      for (var i = 0; i < n; i++) killMap[opts.monsterIds[i]] = base + (i < rem ? 1 : 0);
    }
    var rf = (typeof rand === 'function') ? rand : rand01;
    var drops = [], totalAdded = 0;
    Object.keys(killMap).forEach(function (id) {
      var def = tokenDefOf(id); if (!def) return;
      var k = Math.max(0, Math.floor(Number(killMap[id]) || 0)); if (!k) return;
      var exp = k * (def.dropPct / 100) * mult;
      var cnt = Math.floor(exp); var frac = exp - cnt;
      if (frac > 0 && Number(rf()) < frac) cnt++;
      if (cnt <= 0) return;
      var reg = codexRegisterToken(save, id, cnt);
      if (!reg.ok) return;
      totalAdded += reg.added;
      drops.push({ monsterId: id, tokenName: def.tokenName, grade: def.grade, kills: k, count: cnt, before: reg.before, after: reg.after, total: reg.total, target: def.target, complete: reg.complete, milestones: reg.milestones });
    });
    return { ok: true, mult: mult, total: totalAdded, drops: drops };
  }

  function codexTokenRegistered(monsterId) {
    var id = str(monsterId, 64); var st = ensure().codex;
    var def = tokenDefOf(id); if (!def) return 0;
    var rec = (st.tokens && st.tokens[id]) || {};
    return Math.min(def.target, tokenRecTotal(rec));
  }
  function codexTokenClaimed(monsterId) {
    var id = str(monsterId, 64); var st = ensure().codex; var def = tokenDefOf(id); if (!def) return false;
    var rec = (st.tokens && st.tokens[id]) || {}; var total = tokenRecTotal(rec); var cm = (st.claimedTiers && st.claimedTiers[id]) || {};
    for (var i = 0; i < def.milestones.length; i++) if (total >= def.milestones[i].n && cm[i] !== true) return false;
    return total >= TOKEN_MILESTONES[0];
  }
  function codexTokenReset() { S.codex.tokens = {}; S.codex.claimed = {}; S.codex.claimedTiers = {}; persist(); return true; }
'''
src = src[:a] + NEW_BLOCK + src[b:]
LOG.append('core:tokens-block')

# ── 4. defaultCodex + sanitize claimedTiers ──
rep("  function defaultCodex() { return { v: 1, kills: {}, cleared: {}, tokens: {}, claimed: {} }; }",
    "  function defaultCodex() { return { v: 1, kills: {}, cleared: {}, tokens: {}, claimed: {}, claimedTiers: {} }; }", 1, 'core:defaultCodex')
rep('''    var rcl = (rc.claimed && typeof rc.claimed === 'object') ? rc.claimed : {};
    Object.keys(rcl).forEach(function (k) { var id = str(k, 64); if (id && rcl[k]) out.codex.claimed[id] = true; });''',
'''    var rcl = (rc.claimed && typeof rc.claimed === 'object') ? rc.claimed : {};
    Object.keys(rcl).forEach(function (k) { var id = str(k, 64); if (id && rcl[k]) out.codex.claimed[id] = true; });
    /* v5.6.12: 4단계 마일스톤 수령 맵 — 기존 저장 키 그대로(새 localStorage key 0) */
    var rct = (rc.claimedTiers && typeof rc.claimedTiers === 'object') ? rc.claimedTiers : {};
    Object.keys(rct).forEach(function (k) {
      var id = str(k, 64); var m = rct[k]; if (!id || !m || typeof m !== 'object') return;
      var clean = {};
      for (var ti = 0; ti < TOKEN_MILESTONES.length; ti++) if (m[ti] === true || m[String(ti)] === true) clean[ti] = true;
      if (Object.keys(clean).length) out.codex.claimedTiers[id] = clean;
    });''', 1, 'core:sanitize-claimedTiers')

# ── 5. export 확장 ──
rep("      TOKEN_LABEL: TOKEN_LABEL, EXPED_TOKEN_RATE_MUL: EXPED_TOKEN_RATE_MUL,\n      TOKEN_GRADE_ORDER: TOKEN_GRADE_ORDER, TOKEN_GRADE_INFO: TOKEN_GRADE_INFO, TOKEN_BOSS_TIERS: TOKEN_BOSS_TIERS, TOKEN_ADJ_BY_KIND: TOKEN_ADJ_BY_KIND,",
    "      TOKEN_LABEL: TOKEN_LABEL, EXPED_TOKEN_RATE_MUL: EXPED_TOKEN_RATE_MUL,\n      TOKEN_MILESTONES: TOKEN_MILESTONES, TOKEN_MILESTONE_BONUS: TOKEN_MILESTONE_BONUS,\n      TOKEN_GRADE_ORDER: TOKEN_GRADE_ORDER, TOKEN_GRADE_INFO: TOKEN_GRADE_INFO, TOKEN_BOSS_TIERS: TOKEN_BOSS_TIERS, TOKEN_ADJ_BY_KIND: TOKEN_ADJ_BY_KIND,", 1, 'core:export')

io.open(P, 'w', encoding='utf-8').write(src)
print('PATCHED jiu3d_codex_synth_core.js OK:', LOG)
