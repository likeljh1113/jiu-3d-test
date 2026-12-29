#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""관계망 200종 어댑터(assets/jiu3d_rel_grades_102.js + jiu3d_rel_200_extension.js) quickjs 단위 검증"""
import json, re, sys
from pathlib import Path
import quickjs

ROOT = Path('/workspace/work/jiu-3d-test-ghpages')
OUT = ROOT / 'shots_v5_6_3'
ctx = quickjs.Context()
ctx.eval("var window = {}; var localStorage = { _k:{}, getItem:function(k){return this._k[k]||null;}, setItem:function(k,v){this._k[k]=v;}, removeItem:function(k){delete this._k[k];} };")
ctx.eval((ROOT / 'assets/jiu_v54_data.js').read_text(encoding='utf-8'))
ctx.eval((ROOT / 'assets/jiu3d_rel_grades_102.js').read_text(encoding='utf-8'))
ctx.eval((ROOT / 'assets/jiu3d_rel_200_extension.js').read_text(encoding='utf-8'))
ctx.eval("var R = Jiu3dRelGrades; var EXT = window.JIU_REL_200_EXTRA; var V54 = window.JIU_V54; R.configure({ leaderId: 'karina' }); var ATT = R.attachExtension(EXT);")

JS = r"""
(function(){
  var out = {}, fails = [];
  function ck(name, cond, detail){ out[name] = !!cond; if(!cond) fails.push(name + ' :: ' + JSON.stringify(detail)); }
  var s = R.summary();
  ck('summary_total_200', s.total === 200, s.total);
  ck('grade_counts', s.byGrade.common.count === 100 && s.byGrade.uncommon.count === 60 && s.byGrade.rare.count === 24 && s.byGrade.epic.count === 10 && s.byGrade.legend.count === 6, s.byGrade);
  ck('grade_pct', s.byGrade.common.pct === 50 && s.byGrade.uncommon.pct === 30 && s.byGrade.rare.pct === 12 && s.byGrade.epic.pct === 5 && s.byGrade.legend.pct === 3, s.byGrade);
  ck('attach_added_90_hidden_98', ATT.ok === true && ATT.added === 90 && ATT.total === 200 && ATT.hidden === 98, ATT);
  ck('attach_idempotent', R.attachExtension(EXT).ok === false, R.attachExtension(EXT));
  ck('ext_attached_flag', R.extAttached() === true, R.extAttached());
  /* 기존 102종 이름 100% 부분집합 (verifyKinds base102) */
  var baseChk = R.verifyKinds(V54.rel100, { base102: true });
  ck('verify_base102_against_v54_rel100', baseChk.ok === true && baseChk.total === 102 && baseChk.missing.length === 0 && baseChk.extra.length === 0, baseChk);
  var allChk = R.verifyKinds(R.allKinds());
  ck('verify_all_200', allChk.ok === true && allChk.total === 200, { ok: allChk.ok, total: allChk.total });
  /* 이름 중복 0 */
  var ks = R.allKinds(), seen = {}, dup = []; ks.forEach(function(k){ if(seen[k]) dup.push(k); seen[k] = 1; });
  ck('kinds_no_duplicate', dup.length === 0, dup);
  /* 신규 90종 전원 hidden · graded mods 규칙 */
  var ex = EXT.all(), badHidden = [], badMods = [];
  ex.forEach(function(e){
    if (!e.hidden || !R.isHiddenKind(e.kind)) badHidden.push(e.kind);
    var m = R.modsOf(e.kind), g = R.gradeOf(e.kind), ok = false;
    if (g === 'common') ok = Object.keys(m).length === 0;
    else if (g === 'uncommon') ok = (m.hpAdd === 5 && Object.keys(m).length === 1) || (m.mpAdd === 3 && Object.keys(m).length === 1);
    else if (g === 'rare') ok = (m.defAdd === 1 && Object.keys(m).length === 1) || (m.hitAdd === 1 && Object.keys(m).length === 1);
    else if (g === 'epic') ok = (m.atkAdd === 1 && Object.keys(m).length === 1);
    else if (g === 'legend') ok = (m.atkAdd === 2 && Object.keys(m).length === 1) || (m.atkAdd === 1 && m.defAdd === 1) || (m.atkAdd === 1 && m.mrAdd === 1);
    if (!ok) badMods.push(e.kind + ':' + g + ':' + JSON.stringify(m));
  });
  ck('extra90_all_hidden', badHidden.length === 0, badHidden.slice(0, 5));
  ck('extra90_mods_match_grade_rule', badMods.length === 0, badMods.slice(0, 5));
  ck('extra90_no_cond_leak_in_static', ex.every(function(e){ return !e.modsText || e.modsText.indexOf('???') < 0; }), null);
  /* 미발견 마스킹 + 달성 공개 */
  var save = {}; R.ensureState(save);
  var maskedBad = [];
  ex.forEach(function(e){ var pe = R.publicEntry(save, e.kind); if (!pe.masked || pe.kind !== '???' || pe.grade !== null || pe.condText !== '???') maskedBad.push(e.kind); });
  ck('undiscovered_90_all_masked', maskedBad.length === 0, maskedBad.slice(0, 5));
  ck('cond_masked_before', R.condText(save, '황혼의 쌍성') === '???', R.condText(save, '황혼의 쌍성'));
  var reg = R.registerRelation(save, 'c1', 'c2', '황혼의 쌍성', { now: 100 });
  var pe2 = R.publicEntry(save, '황혼의 쌍성');
  ck('achieved_unmasked', pe2.masked === false && pe2.kind === '황혼의 쌍성' && pe2.grade === 'legend' && pe2.mods.atkAdd === 1 && pe2.mods.mrAdd === 1 && typeof pe2.condText === 'string' && pe2.condText.length > 3 && pe2.condText !== '???', pe2);
  /* 도감 마일스톤 · 상한 200 */
  var bonusOk = [0,4,5,9,10,50,100,150,195,200,205,250].every(function(n){ var b = R.codexBonusForCount(n); var want = Math.min(200, Math.floor(n/5)*5); return want === 0 ? !b.hpAdd : b.hpAdd === want; });
  ck('milestone_5_hp5_cap200', bonusOk, [0,4,5,10,100,200,205,250].map(function(n){ return R.codexBonusForCount(n); }));
  var save2 = {}; R.ensureState(save2);
  for (var i = 0; i < 205; i++) R.registerRelation(save2, 'a' + i, 'b' + i, '친구', { now: i });
  ck('codex_205_capped_200', R.totalRelations(save2) === 205 && R.codexBonus(save2).hpAdd === 200 && R.codexProgress(save2).capped === true && R.codexProgress(save2).nextAt === null, R.codexProgress(save2));
  /* 리더 규칙 */
  var save3 = {}; R.ensureState(save3);
  R.registerRelation(save3, 'karina', 'c9', '황혼의 쌍성', { now: 1 });
  var rels3 = [{ aId: 'karina', bId: 'c9', a: '세이렌', b: '모르가나', kinds: ['황혼의 쌍성'] }];
  var lm = R.calcUnitRelBonus(save3, 'karina', rels3, '세이렌', { withScores: true, minScore: 12 });
  var cm = R.calcUnitRelBonus(save3, 'c9', rels3, '모르가나', { withScores: true, minScore: 12 });
  ck('leader_individual_zero', Object.keys(lm).length === 0, lm);
  ck('comp_individual_applied', cm.atkAdd === 1 && cm.mrAdd === 1, cm);
  for (var j = 0; j < 4; j++) R.registerRelation(save3, 'x' + j, 'y' + j, '친구', { now: 2 + j });
  var lm2 = R.calcUnitRelBonus(save3, 'karina', rels3, '세이렌', { withScores: true, minScore: 12 });
  var cm2 = R.calcUnitRelBonus(save3, 'c9', rels3, '모르가나', { withScores: true, minScore: 12 });
  ck('leader_codex_only_hp5', lm2.hpAdd === 5 && !lm2.atkAdd && !lm2.mrAdd, lm2);
  ck('comp_individual_plus_codex', cm2.hpAdd === 5 && cm2.atkAdd === 1 && cm2.mrAdd === 1, cm2);
  /* 결투 승격 */
  var save4 = {}; R.ensureState(save4);
  var d1 = R.recordDuel(save4, 'c1', 'c2', { now: 10 });
  var d2 = R.recordDuel(save4, 'c1', 'c2', { now: 11 });
  var d3 = R.recordDuel(save4, 'c1', 'c2', { now: 12 });
  var d4 = R.recordDuel(save4, 'c1', 'c2', { now: 13 });
  ck('duel_1_2_gyeongje', d1.kind === '견제 대상' && d1.grade === 'common' && d1.promoted === false && d2.kind === '견제 대상' && d2.count === 2, [d1, d2]);
  ck('duel_3_hwajiksu_promote', d3.kind === '호적수' && d3.grade === 'rare' && d3.promoted === true && d3.firstPromotion === true && d3.mods.hitAdd === 1 && d3.count === 3, d3);
  ck('duel_4_no_repromote', d4.kind === '호적수' && d4.firstPromotion === false && d4.count === 4, d4);
  ck('duel_entries_kept_both', R.achieved(save4, '견제 대상') === true && R.achieved(save4, '호적수') === true, Object.keys(save4.relCodex.relations));
  /* 거울 너머의 나 (기존 히든 8 — 희귀 명중 +1) */
  var save5 = {}; R.ensureState(save5);
  ck('mirror_masked_before', R.publicEntry(save5, '거울 너머의 나').masked === true && R.condText(save5, '거울 너머의 나') === '???', R.publicEntry(save5, '거울 너머의 나'));
  R.registerRelation(save5, 'hero', 'boss_morgana', '거울 너머의 나', { now: 1 });
  var pm = R.publicEntry(save5, '거울 너머의 나');
  ck('mirror_achieved_rare_hit1', pm.masked === false && pm.grade === 'rare' && pm.mods.hitAdd === 1 && pm.condText.indexOf('모르가나') >= 0, pm);
  /* serialize/round-trip */
  var rt = R.deserialize(R.serialize(save4));
  ck('serialize_roundtrip', R.totalRelations({ relCodex: rt }) === R.totalRelations(save4), R.totalRelations(save4));
  return JSON.stringify({ checks: out, fails: fails, n: Object.keys(out).length });
})()
"""
res = json.loads(ctx.eval(JS))
checks = res['checks']; fails = res['fails']
# 정적: 새 localStorage 키 0 (모듈은 localStorage 미사용) · 이모지 0
for f in ['assets/jiu3d_rel_grades_102.js', 'assets/jiu3d_rel_200_extension.js']:
    t = (ROOT / f).read_text(encoding='utf-8')
    checks[Path(f).stem + '_no_localstorage'] = ('localStorage' not in t)
    emo = re.findall('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]', t)
    checks[Path(f).stem + '_no_emoji'] = (len(emo) == 0)
passed = sum(1 for v in checks.values() if v); total = len(checks)
print(f'TOTAL {total} · PASS {passed} · FAIL {total - passed}')
for k, v in checks.items():
    if not v: print('FAIL', k)
if fails: print('\n'.join(fails))
json.dump({'checks': checks, 'fails': fails, 'total': total, 'pass': passed}, open(OUT / 'test_rel200_adapter.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if passed == total else 1)
