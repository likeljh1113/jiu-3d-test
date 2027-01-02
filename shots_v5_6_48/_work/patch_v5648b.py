#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48b — 긴급 P0 #88578: 검성→세아 전환 시 기사 스킬(강철 소용돌이 등) 상속 버그 완치.
   ① v5631IsLearned/LearnedSharedList/FillSlots/skillDefsOf/v5631SharedCast 직업(마법사) 검증
   ② applySea() 전환 시 타 직업 스킬 즉시 해제·분리(보존용 stash) ③ 로드 시 검증 ④ 감사 API"""
import io, os

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
HERE = os.path.dirname(os.path.abspath(__file__))
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:220]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# ① v5631IsLearned — 직업 검증 (고유 스킬은 기존 규칙 유지)
rep('islearned.class', """  if (sk.tier === 'unique') {
    if (sk.owner === c.key) return true;
    if (sk.id === 'sword_immortal_oath' && KS && ksState && KS.isSwordSaint && KS.isSwordSaint(c)) return true;
    return false;
  }
  var m = v5631SkillMap(false);""",
    """  if (sk.tier === 'unique') {
    if (sk.owner === c.key) return true;
    if (sk.id === 'sword_immortal_oath' && KS && ksState && KS.isSwordSaint && KS.isSwordSaint(c)) return true;
    return false;
  }
  /* v5.6.48 #88578 P0: 직업 검증 — 타 직업 공용 스킬은 «습득»으로 보지 않는다 (세아 = 마법사 전용 · 기사·암살·궁수·창 0건) */
  if (!v5631CanUseClass(c, sk)) return false;
  var m = v5631SkillMap(false);""")

# ② v5631LearnedSharedList — 직업 필터 명시
rep('learnedlist.class', """  for (var i = 0; i < V5631_SKILLS.length; i++) {
    var sk = V5631_SKILLS[i];
    if (v5631IsLearned(c, sk)) out.push(sk);
  }
  return out;
}""",
    """  for (var i = 0; i < V5631_SKILLS.length; i++) {
    var sk = V5631_SKILLS[i];
    if (!v5631CanUseClass(c, sk)) continue;   /* v5.6.48 #88578: 내 직업 스킬만 */
    if (v5631IsLearned(c, sk)) out.push(sk);
  }
  return out;
}""")

# ③ v5631FillSlots — 배치 전 직업 재검증
rep('fillslots.class', """function v5631FillSlots(c, u, out) {
  if (!c || !Array.isArray(out)) return out;
  var learned = v5631LearnedSharedList(c);
  if (!learned.length) return out;""",
    """function v5631FillSlots(c, u, out) {
  if (!c || !Array.isArray(out)) return out;
  var learned = v5631LearnedSharedList(c).filter(function (sk) { return v5631CanUseClass(c, sk); });   /* v5.6.48 #88578: 장착 직업 검증 */
  if (!learned.length) return out;""")

# ④ skillDefsOf 래퍼 — AI 시전 목록도 직업 재검증
rep('defs.class', """    var learned = v5631LearnedSharedList(c);
    var have = {}; out.forEach(function (d) { have[d.id] = 1; });""",
    """    var learned = v5631LearnedSharedList(c).filter(function (sk) { return v5631CanUseClass(c, sk); });   /* v5.6.48 #88578: 시전 목록 직업 검증 */
    var have = {}; out.forEach(function (d) { have[d.id] = 1; });""")

# ⑤ v5631SharedCast — 시전 직전 최종 방어선
rep('cast.guard', """function v5631SharedCast(u, c, e, dmg, hitY, hs) {
  var sk = V5631_BY_ID[hs && hs.id];
  if (!sk) return null;
  if (sk.shadow) return v5631ShadowSummon(u, c, e, hs);""",
    """function v5631SharedCast(u, c, e, dmg, hitY, hs) {
  var sk = V5631_BY_ID[hs && hs.id];
  if (!sk) return null;
  /* v5.6.48 #88578 P0 최종 방어선: 시전 직업 검증 — 타 직업 공용 스킬은 어떤 경로로도 시전 0건 (세아 = 마법사 전용) */
  if (c && sk.tier !== 'unique' && !v5631CanUseClass(c, sk)) {
    try { state.v5648BlockedCast = { at: Date.now(), cid: c.id, key: c.key, name: c.name, skillId: sk.id, skillName: sk.name }; } catch (eB) {}
    return null;
  }
  if (sk.shadow) return v5631ShadowSummon(u, c, e, hs);""")

# ⑥ applySea() — 전환 즉시 타 직업 스킬 해제/분리
rep('applysea.purge', """      try { if (typeof v5630RebuildLeaderUnit === 'function') v5630RebuildLeaderUnit(); } catch (e2) {}
      try { saveNow(); updateHud(); } catch (e3) {}
      state.v5647Leader = { at: Date.now(), key: cur.key, name: cur.name, lv: cur.lv, prev: prev, via: 'apply' };
      return { ok: true, key: cur.key, name: cur.name, lv: cur.lv, exp: cur.exp, grade: cur.grade, trait: cur.trait, title: cur.title, job: cur.job, prev: prev, loaded: !!(state.loaded && state.loaded.sea) };""",
    """      try { if (typeof v5630RebuildLeaderUnit === 'function') v5630RebuildLeaderUnit(); } catch (e2) {}
      /* v5.6.48 #88578 P0: 전환 즉시 직전 리더(검성 등)의 타 직업 스킬(기사·암살·궁수·창) 해제·분리 — 세아는 고유(성서의 찬가) + 마법사 계열만 */
      let purged = null;
      try { if (typeof window.v5648PurgeCrossJobSkills === 'function') purged = window.v5648PurgeCrossJobSkills(cur, { via: 'applySea' }); } catch (eP) {}
      try { saveNow(); updateHud(); } catch (e3) {}
      state.v5647Leader = { at: Date.now(), key: cur.key, name: cur.name, lv: cur.lv, prev: prev, via: 'apply', purged: purged };
      return { ok: true, key: cur.key, name: cur.name, lv: cur.lv, exp: cur.exp, grade: cur.grade, trait: cur.trait, title: cur.title, job: cur.job, prev: prev, purged: purged, loaded: !!(state.loaded && state.loaded.sea) };""")

# ⑦ v5.6.48 모듈에 해제·감사·로드 검증 추가
PURGE = r"""
  /* ═════════ v5.6.48 #88578 P0 — 직업 검증 · 타 직업 스킬 즉시 해제/분리(보존 stash) ═════════ */
  function v5648ClassOfSafe(c) { try { return (typeof v5631ClassOf === 'function') ? v5631ClassOf(c) : null; } catch (e) { return null; } }
  function v5648PurgeCrossJobSkills(c, opts) {
    try {
      if (!c) return { ok: false, reason: 'no_comp' };
      const cls = v5648ClassOfSafe(c);
      if (!cls) return { ok: false, reason: 'no_class' };
      const removed = { shared: [], hero: [], ks: [], extra: [] };
      /* 공용 학습 맵(save.v5631Skills[c.id]) — 직업 불일치 항목 제거 */
      try {
        if (typeof save !== 'undefined' && save && save.v5631Skills && save.v5631Skills[c.id] && typeof save.v5631Skills[c.id] === 'object') {
          const m = save.v5631Skills[c.id];
          for (const id of Object.keys(m)) {
            const sk = (typeof V5631_BY_ID !== 'undefined') ? V5631_BY_ID[id] : null;
            if (!sk) { delete m[id]; continue; }
            if (sk.tier !== 'unique' && !v5631CanUseClass(c, sk)) { removed.shared.push({ id: id, name: sk.name, tier: sk.tier, jobText: sk.jobText }); delete m[id]; }
          }
        }
      } catch (e1) {}
      /* 영웅 전용 학습 맵(save.heroSkills[c.id]) — 다른 key 의 영웅 스킬 제거 */
      try {
        if (typeof save !== 'undefined' && save && save.heroSkills && save.heroSkills[c.id] && typeof save.heroSkills[c.id] === 'object') {
          const hm = save.heroSkills[c.id];
          for (const hid of Object.keys(hm)) {
            const d = (typeof HERO_ACTIVE_SKILLS !== 'undefined') ? HERO_ACTIVE_SKILLS[hid] : null;
            if (!d || d.key !== c.key) { removed.hero.push(hid); delete hm[hid]; }
          }
        }
      } catch (e2) {}
      /* 기사 전용 KS 학습 맵(ksState.learned[c.id]) — 마법사 계열이면 전부 분리 */
      try {
        if (typeof KS !== 'undefined' && KS && typeof ksState !== 'undefined' && ksState && cls !== '기사·검사') {
          const km = (ksState.learned && ksState.learned[String(c.id)]) || null;
          if (km && Object.keys(km).length) {
            removed.ks = Object.keys(km);
            if (KS.forgetAllOf) KS.forgetAllOf(ksState, c.id);
          }
        }
      } catch (e3) {}
      /* 레거시 extraSkills */
      try {
        if (typeof state !== 'undefined' && state && state.extraSkills && state.extraSkills[c.id] && Array.isArray(state.extraSkills[c.id])) {
          const keep = [];
          for (const d of state.extraSkills[c.id]) {
            const sk = (typeof V5631_BY_ID !== 'undefined') ? V5631_BY_ID[d && d.id] : null;
            if (sk && sk.tier !== 'unique' && !v5631CanUseClass(c, sk)) removed.extra.push(d.id); else keep.push(d);
          }
          if (removed.extra.length) { if (keep.length) state.extraSkills[c.id] = keep; else delete state.extraSkills[c.id]; }
        }
      } catch (e4) {}
      const total = removed.shared.length + removed.hero.length + removed.ks.length + removed.extra.length;
      if (total) {
        try {
          if (typeof save !== 'undefined' && save) {
            if (!save.v5648SkillStash || typeof save.v5648SkillStash !== 'object') save.v5648SkillStash = {};
            const st = save.v5648SkillStash[String(c.id)] || (save.v5648SkillStash[String(c.id)] = { shared: [], hero: [], ks: [], extra: [], at: 0, by: '' });
            if (!Array.isArray(st.shared)) st.shared = []; if (!Array.isArray(st.hero)) st.hero = []; if (!Array.isArray(st.ks)) st.ks = []; if (!Array.isArray(st.extra)) st.extra = [];
            for (const x of removed.shared) if (st.shared.indexOf(x.id) < 0) st.shared.push(x.id);
            for (const x of removed.hero) if (st.hero.indexOf(x) < 0) st.hero.push(x);
            for (const x of removed.ks) if (st.ks.indexOf(x) < 0) st.ks.push(x);
            for (const x of removed.extra) if (st.extra.indexOf(x) < 0) st.extra.push(x);
            st.at = Date.now(); st.by = (opts && opts.via) || 'purge';
          }
        } catch (e5) {}
        try {
          if (typeof skillCfgOf === 'function' && typeof skillDefsOf === 'function') {
            const cfg = skillCfgOf(c); const defs = (skillDefsOf(c) || []).map(function (d) { return d.id; });
            if (cfg && Array.isArray(cfg.order)) cfg.order = cfg.order.filter(function (id) { return defs.indexOf(id) >= 0; });
          }
        } catch (e6) {}
        try { if (typeof saveNow === 'function') saveNow(); } catch (e7) {}
        try { if (typeof updateHud === 'function') updateHud(); } catch (e8) {}
      }
      /* 유닛에 남은 타 직업 시전 상태 정리 */
      try {
        if (typeof karinaUnit !== 'undefined' && karinaUnit) {
          karinaUnit.castHeroSkill = null; karinaUnit.knightCast = null;
          if (karinaUnit.heroCd && typeof HERO_ACTIVE_SKILLS !== 'undefined') {
            for (const k of Object.keys(karinaUnit.heroCd)) { const d = HERO_ACTIVE_SKILLS[k]; if (d && d.key !== c.key) delete karinaUnit.heroCd[k]; }
          }
        }
      } catch (e9) {}
      const rec = { ok: true, at: Date.now(), cid: c.id, key: c.key, name: c.name, cls: cls, removedN: total, removed: removed, via: (opts && opts.via) || 'purge' };
      try { state.v5648Purge = rec; } catch (e10) {}
      window.__v5648Purge = rec;
      return rec;
    } catch (e) { return { ok: false, error: String(e && e.message || e) }; }
  }
  window.v5648PurgeCrossJobSkills = v5648PurgeCrossJobSkills;

  function v5648SkillAudit(cid) {
    try {
      let c = null;
      try { c = (typeof compById === 'function') ? compById(cid || 'karina') : null; } catch (e0) {}
      if (!c) try { c = (typeof leaderCompOf === 'function') ? leaderCompOf() : null; } catch (e0b) {}
      if (!c) return { error: 'no_comp' };
      const cls = v5648ClassOfSafe(c);
      const u = (typeof karinaUnit !== 'undefined') ? karinaUnit : null;
      const slots = (typeof heroSkillSlots === 'function') ? (heroSkillSlots(c, u) || []).map(function (x) { return { id: x.id, name: x.name, kind: x.kind, mp: x.mp }; }) : [];
      const defs = (typeof skillDefsOf === 'function') ? (skillDefsOf(c) || []).map(function (d) { return { id: d.id, name: d.name, mp: d.mp }; }) : [];
      const cross = [];
      const check = function (id, name, src) {
        const sk = (typeof V5631_BY_ID !== 'undefined') ? V5631_BY_ID[id] : null;
        if (!sk || sk.tier === 'unique') return;
        if (!v5631CanUseClass(c, sk)) cross.push({ src: src, id: id, name: name || sk.name, jobText: sk.jobText });
      };
      defs.forEach(function (d) { check(d.id, d.name, 'defs'); });
      /* 슬롯 id → cfg id 매핑(ss_*, karina_harvest→main) 후 검사 */
      let rawMap = {}; try { rawMap = (typeof save !== 'undefined' && save && save.v5631Skills && save.v5631Skills[c.id]) || {}; } catch (e1) {}
      slots.forEach(function (s) {
        if (s.kind === 'locked') return;
        const sid = (typeof v5644SlotCfgId === 'function') ? v5644SlotCfgId(c, s.id) : s.id;
        check(sid, s.name, 'slot');
        /* 슬롯 표시명이 타 직업 스킬명이면 별도 표기 */
      });
      const rawLearn = Object.keys(rawMap).filter(function (id) { return rawMap[id] && V5631_BY_ID[id]; });
      const rawCross = rawLearn.filter(function (id) { const sk = V5631_BY_ID[id]; return sk.tier !== 'unique' && !v5631CanUseClass(c, sk); });
      let ksLearn = []; try { if (typeof ksState !== 'undefined' && ksState && ksState.learned && ksState.learned[String(c.id)]) ksLearn = Object.keys(ksState.learned[String(c.id)]); } catch (e2) {}
      const knightish = (cls !== '기사·검사') ? ksLearn : [];
      let ksActive = 0; try { if (typeof KS !== 'undefined' && KS && ksState && KS.isKnightOrSwordsman(c)) ksActive = (KS.learnedActivesFor(c, ksState, c.id, Date.now()) || []).length; } catch (e3) {}
      return {
        at: Date.now(), cid: c.id, key: c.key, name: c.name, job: c.job || null, cls: cls,
        slots: slots, defs: defs, cross, rawLearn: rawLearn.length, rawCross: rawCross, ksLearn: knightish, ksActive: ksActive,
        crossCount: cross.length, blockedCast: (typeof state !== 'undefined' && state.v5648BlockedCast) || null,
        purge: (typeof state !== 'undefined' && state.v5648Purge) || window.__v5648Purge || null,
        pass: cross.length === 0 && rawCross.length === 0 && knightish.length === 0 && ksActive === 0 && !(state && state.v5648BlockedCast && (Date.now() - state.v5648BlockedCast.at) < 60000)
      };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  window.v5648SkillAudit = v5648SkillAudit;
  function v5648LoadValidate() {
    try {
      if (typeof save === 'undefined' || !save) return null;
      const c = (typeof leaderCompOf === 'function') ? leaderCompOf() : ((save.owned || [])[0] || null);
      if (!c || c.key !== 'sea') return null;
      return v5648PurgeCrossJobSkills(c, { via: 'load' });
    } catch (e) { return null; }
  }
  setTimeout(v5648LoadValidate, 1600);
  setTimeout(v5648LoadValidate, 3200);
  window.v5648LoadValidate = v5648LoadValidate;
"""
rep('module.purge', "  window.__JIU_V5648__ = {\n    ver: 'v5.6.48',\n    grantAllSkillbooks: v5648GrantAllSkillbooks,\n    officialBookIds: v5648OfficialBookIds,",
    PURGE + "\n  window.__JIU_V5648__ = {\n    ver: 'v5.6.48',\n    grantAllSkillbooks: v5648GrantAllSkillbooks,\n    officialBookIds: v5648OfficialBookIds,\n    purgeCrossJob: v5648PurgeCrossJobSkills,\n    skillAudit: v5648SkillAudit,\n    loadValidate: v5648LoadValidate,")

io.open(P, 'w', encoding='utf-8').write(s)
io.open(HERE + '/patch_v5648b_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + f'\nlen {len(s)}\n')
print('OK', len(LOG), 'edits · bytes', len(s))
for t in LOG:
    print('  -', t)
