#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.33 통합 패치 D — 🏠 [아지트 편성] + 🔒 영웅+ / 인연 / 서사 보호 잠금 (로스터) + 합성 보호 경고 모달."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'index.html')
s = open(SRC, encoding='utf-8').read()
if 'v5.6.33 통합 모듈 D' in s:
    raise SystemExit('already patched D')


def rep(name, old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:160]!r}')
    s = s.replace(old, new)


# 1) 로스터 목록 렌더를 v5633 로 위임 (상세 openRosterCid 는 기존 상세 경로 유지)
rep('roster branch delegate',
    "    if (sh === 'roster') {\n      /* v5.6.7 — 동료 로스터: 컴팩트 다크골드/글래스 카드 그리드",
    "    if (sh === 'roster') {\n"
    "      /* v5.6.33 통합 모듈 D: [아지트 편성] + 🔒 보호 잠금 — 목록은 v5633RenderRosterSheet, 상세(openRosterCid)는 기존 경로 유지 */\n"
    "      if (!state.openRosterCid && typeof v5633RenderRosterSheet === 'function') { try { v5633RenderRosterSheet(); return; } catch (eRR) { try { v56Err('roster5633', eRR); } catch (eRR2) {} } }\n"
    "      /* v5.6.7 — 동료 로스터: 컴팩트 다크골드/글래스 카드 그리드")

# 2) 합성 보호 잠금 경고 모달 — 합성 시도 전 검사 훅
rep('synth-do-av protect hook',
    "    const _avs = ((_sel && _sel.selAv) || []).map(sid => _box.find(x => x.sid === sid)).filter(Boolean);\n    const _flagged = _avs.filter(synthAvHasMainRelation);\n    if (_flagged.length) { synthGuardOpen('do-av', _flagged); return true; }",
    "    const _avs = ((_sel && _sel.selAv) || []).map(sid => _box.find(x => x.sid === sid)).filter(Boolean);\n"
    "    try { const _avsLock = _avs.filter(av => v5633AvLocked(av)); if (_avsLock.length) { v5633ProtectWarnOpen('do-av', _avsLock); return true; } } catch (ePW) {}   /* v5.6.33: 보호 잠금 경고 모달 */\n"
    "    const _flagged = _avs.filter(synthAvHasMainRelation);\n    if (_flagged.length) { synthGuardOpen('do-av', _flagged); return true; }")
rep('synth-batch-av protect hook',
    "    const _useN = Math.min(40, Math.floor(_pool2.length / 4) * 4);\n    const _flagged = _pool2.slice(0, _useN).filter(synthAvHasMainRelation);\n    if (_flagged.length) { synthGuardOpen('batch-av', _flagged); return true; }",
    "    const _useN = Math.min(40, Math.floor(_pool2.length / 4) * 4);\n"
    "    try { const _pool2Lock = _pool2.slice(0, _useN).filter(av => v5633AvLocked(av)); if (_pool2Lock.length) { v5633ProtectWarnOpen('batch-av', _pool2Lock); return true; } } catch (ePW2) {}   /* v5.6.33: 보호 잠금 경고 모달 */\n"
    "    const _flagged = _pool2.slice(0, _useN).filter(synthAvHasMainRelation);\n    if (_flagged.length) { synthGuardOpen('batch-av', _flagged); return true; }")

MODULE = r'''
/* ═════════════ v5.6.33 통합 모듈 D — 🏠 [아지트 편성] + 🔒 영웅+ / 인연 / 서사 보호 잠금 (시제품 52/52 PASS 이식) ═════════════
   · 상단 필터 전체|출격|원정|아지트|잠금 + 정렬 5종 + 등급 아코디언(매직·일반 기본 접힘)
   · 보호 잠금: 영웅+(rank≥3) ∪ 인연(리더·메인과 관계) ∪ 서사(고유 영웅 서사 키) 기본 자동 잠금 · 리더 고정 · 해제/설정 override 만 저장
   · save.locked = 수동 잠금 id 배열(기존 유지) · save.lockOff = 수동 해제 id 배열(신규 필드 · 새 localStorage 키 0)
   · save.agitTeam = [id × 최대 4] (신규 필드 · save.agit 는 AGIT 모듈 부동산 상태라 별도 키 사용)
   · 합성 보호 경고 모달: 잠금된 영웅이 합성 재료에 포함되면 경고 → [잠금 해제하고 진행] / [돌아가기] */
const V5633_AGIT_MAX = 4;
const V5633_ROSTER_DEFAULT_OPEN = { hidden: true, legend: true, epic: true, rare: true, uncommon: false, common: false };
const V5633_GRADE_ORDER = ['hidden', 'legend', 'epic', 'rare', 'uncommon', 'common'];
const V5633_RI = {
  home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 11.2L12 4.4l8.5 6.8"/><path d="M6 10v9h12v-9"/><path d="M10 19v-5h4v5"/></svg>',
  lockGold: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 10.6V7.7a4 4 0 0 1 8 0v2.9" fill="none" stroke="#f2ce6e" stroke-width="2.5" stroke-linecap="round"/><rect x="4.5" y="10.1" width="15" height="10.8" rx="2.7" fill="#e6bd5a" stroke="#7d5a15" stroke-width=".9"/><circle cx="12" cy="14.6" r="1.7" fill="#392607"/><rect x="11.1" y="15.2" width="1.8" height="3.5" rx=".9" fill="#392607"/></svg>',
  lockOpen: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 10.6V7.7a4 4 0 0 1 7.5-1.9" fill="none" stroke="#9aa6b2" stroke-width="2.4" stroke-linecap="round"/><rect x="4.5" y="10.1" width="15" height="10.8" rx="2.7" fill="rgba(110,120,132,.3)" stroke="#9aa6b2" stroke-width="1.6"/><circle cx="12" cy="14.6" r="1.6" fill="#a2abb5"/><rect x="11.1" y="15.2" width="1.8" height="3.3" rx="9" fill="#a2abb5"/></svg>',
  tier: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2.6l2.5 6.9 6.9 2.5-6.9 2.5L12 21.4l-2.5-6.9L2.6 12l6.9-2.5L12 2.6z"/></svg>',
  link: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.2 13.8a4 4 0 0 0 5.6 0l3-3a4 4 0 0 0-5.6-5.6l-1.2 1.2"/><path d="M13.8 10.2a4 4 0 0 0-5.6 0l-3 3a4 4 0 0 0 5.6 5.6l1.2-1.2"/></svg>',
  book: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5.4c2.7-1 5.4-.9 8 .6 2.6-1.5 5.3-1.6 8-.6V18c-2.7-1-5.4-.9-8 .6-2.6-1.5-5.3-1.6-8-.6V5.4z"/><path d="M12 6v12.6"/></svg>',
  chev: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5.5l6.5 6.5L9 18.5"/></svg>',
  plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
  check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.6l4.6 4.6L19 7.4"/></svg>',
  x: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  warn: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3.4L22 20.2H2L12 3.4z"/><path d="M12 9.6v5"/><circle cx="12" cy="17.2" r=".9" fill="currentColor" stroke="none"/></svg>'
};
function v5633RiReasonIcon(r) { return r === '영웅+' ? V5633_RI.tier : r === '인연' ? V5633_RI.link : r === '서사' ? V5633_RI.book : V5633_RI.lockOpen; }
function v5633RiReasonClass(r) { return r === '영웅+' ? 'tier' : r === '인연' ? 'link' : r === '서사' ? 'book' : 'manual'; }

/* ── 보호 규칙 캐시 (인연 = 리더·메인 편성과 관계 / 서사 = 고유 영웅 서사 키) ── */
let _v5633RelCache = { at: 0, set: {} };
function v5633MainRelSet() {
  const now = Date.now();
  if (now - _v5633RelCache.at < 1200) return _v5633RelCache.set;
  const set = {};
  try {
    const P = (typeof pickModule === 'function') ? pickModule() : null;
    if (P && P.relationsAll && save) {
      const mainIds = { 'karina': 1 };
      try { for (const id of mainPartyIds()) mainIds[id] = 1; } catch (e0) {}
      try { for (const id of (save.party || [])) mainIds[id] = 1; } catch (e1) {}
      const rels = P.relationsAll(save) || [];
      for (const r of rels) { if (!r) continue; if (mainIds[r.aId] && r.bId) set[r.bId] = 1; else if (mainIds[r.bId] && r.aId) set[r.aId] = 1; }
    }
  } catch (e) {}
  _v5633RelCache = { at: now, set: set };
  return set;
}
let _v5633StoryKeys = null;
function v5633StoryKeySet() {
  if (_v5633StoryKeys) return _v5633StoryKeys;
  const set = {};
  try { const HU = window.JIU3D_HERO_STORY_UI; if (HU && HU.ready && HU.ready() && HU.all) { for (const h of HU.all()) if (h && h.key) set[h.key] = 1; } } catch (e) {}
  _v5633StoryKeys = set; return set;
}
function v5633InvalidateProtectCache() { _v5633RelCache = { at: 0, set: {} }; _v5633StoryKeys = null; }
function v5633ProtectReasons(c) {
  if (!c) return [];
  const r = [];
  if (((GRADES[c.grade] || {}).rank || 0) >= 3) r.push('영웅+');
  try { if (c.id && v5633MainRelSet()[c.id]) r.push('인연'); } catch (e) {}
  try { if (c.key && v5633StoryKeySet()[c.key]) r.push('서사'); } catch (e2) {}
  return r;
}
function v5633AvProtectReasons(av) {
  const r = []; if (!av) return r;
  if (((GRADES[av.rarity] || {}).rank || 0) >= 3) r.push('영웅+');
  try { if (av.compId && v5633MainRelSet()[av.compId]) r.push('인연'); } catch (e) {}
  try { if (av.key && v5633StoryKeySet()[av.key]) r.push('서사'); } catch (e2) {}
  return r;
}
function v5633AvLocked(av) {
  if (!av) return false;
  if (av.compId === 'karina') return true;
  const L = v5633LockLists();
  if (av.compId && L.off.indexOf(av.compId) >= 0) return false;
  if (av.compId && L.on.indexOf(av.compId) >= 0) return true;
  return v5633AvProtectReasons(av).length > 0;
}
function v5633LockLists() {
  if (!save) return { on: [], off: [] };  if (!Array.isArray(save.locked)) save.locked = [];
  if (!Array.isArray(save.lockOff)) save.lockOff = [];
  return { on: save.locked, off: save.lockOff };
}
function v5633CompLocked(c) {
  if (!c) return false;
  if (c.id === 'karina') return true;
  const L = v5633LockLists();
  if (L.off.indexOf(c.id) >= 0) return false;
  if (L.on.indexOf(c.id) >= 0) return true;
  return v5633ProtectReasons(c).length > 0;
}
function v5633SetLocked(cid, on) {
  if (!save || !cid || cid === 'karina') return false;
  const L = v5633LockLists();
  const rm = (arr, v) => { const i = arr.indexOf(v); if (i >= 0) arr.splice(i, 1); };
  if (on) { rm(L.off, cid); if (L.on.indexOf(cid) < 0) L.on.push(cid); } else { rm(L.on, cid); if (L.off.indexOf(cid) < 0) L.off.push(cid); }
  try { saveNow(); } catch (e) {}
  return on;
}
function v5633ToggleLock(cid) {
  const c = compById(cid); if (!c || cid === 'karina') return false;
  const cur = v5633CompLocked(c); v5633SetLocked(cid, !cur);
  return !cur;
}
/* 기존 잠금 API 대체 — 합성 안전장치(compSynthProtectReason)·상세 표시가 자동 보호 잠금을 그대로 따름 */
compLocked = function (id) { return v5633CompLocked(compById(id)); };
toggleCompLock = function (id) { return v5633ToggleLock(id); };

/* 아지트 편성 (최대 4) */
function v5633AgitTeam() {
  if (!save) return [];
  if (!Array.isArray(save.agitTeam)) save.agitTeam = [];
  save.agitTeam = save.agitTeam.filter(id => id && id !== 'karina' && save.owned.some(c => c && c.id === id)).slice(0, V5633_AGIT_MAX);
  return save.agitTeam;
}
function v5633AgitHas(cid) { return v5633AgitTeam().indexOf(cid) >= 0; }
function v5633AgitAssign(cid) {
  const c = compById(cid); if (!c || cid === 'karina') return { ok: false, reason: 'no_comp' };
  const t = v5633AgitTeam();
  if (t.indexOf(cid) >= 0) return { ok: true, already: true };
  const ms = (function () { try { return pickMemberState(cid); } catch (e) { return {}; } })();
  const st = rosterStatusOf(c);
  if (st && (st.k === 'lead' || st.k === 'party' || st.k === 'exp' || st.k === 'fall')) return { ok: false, reason: 'status', status: st.k };
  if (t.length >= V5633_AGIT_MAX) { try { toast('🏠 아지트가 가득 찼습니다 (4/4) — 슬롯을 탭해 빼거나 다른 동료를 해제하세요', ''); } catch (e) {} return { ok: false, reason: 'full', n: t.length }; }
  t.push(cid); try { saveNow(); } catch (e2) {}
  try { toast('🏠 아지트 편성 — ' + c.name + ' (' + t.length + '/' + V5633_AGIT_MAX + ')', 'teal'); } catch (e3) {}
  return { ok: true, n: t.length };
}
function v5633AgitUnassign(cid) {
  const t = v5633AgitTeam(); const i = t.indexOf(cid);
  if (i < 0) return { ok: false, reason: 'not_found' };
  const c = compById(cid); t.splice(i, 1); try { saveNow(); } catch (e) {}
  try { toast('🏠 아지트에서 뺐습니다 — ' + (c ? c.name : cid) + ' (' + t.length + '/' + V5633_AGIT_MAX + ')', ''); } catch (e2) {}
  return { ok: true, n: t.length };
}

/* ── 로스터 렌더 (격자 아코디언) ── */
function v5633RiStatusOf(c) {
  const st = rosterStatusOf(c);
  if (st) return st;
  if (v5633AgitHas(c.id)) return { k: 'rest', label: '아지트' };
  return null;
}
function v5633RiCounts() {
  const owned = save.owned || [];
  const cnt = { all: owned.length, party: 0, exp: 0, agit: v5633AgitTeam().length, lock: 0 };
  const agitIds = {}; v5633AgitTeam().forEach(id => { agitIds[id] = 1; });
  for (const c of owned) {
    if (!c) continue;
    if (c.id === 'karina' || c.first) cnt.party++;
    else { const ms = (function () { try { return pickMemberState(c.id); } catch (e) { return {}; } })(); if (ms && ms.inExp) cnt.exp++; if ((save.party || []).includes(c.id) || mainPartyIds().indexOf(c.id) >= 0) cnt.party++; }
    if (v5633CompLocked(c)) cnt.lock++;
  }
  return cnt;
}
function v5633RiEffOpen(grade, arr, filter) {
  if (state.v5633RosterOpen && Object.prototype.hasOwnProperty.call(state.v5633RosterOpen, grade)) return !!state.v5633RosterOpen[grade];
  if (filter !== 'all' && arr && arr.length > 0 && arr.length <= 4) return true;
  return !!V5633_ROSTER_DEFAULT_OPEN[grade];
}
function v5633RiVisibleList(filter) {
  const owned = save.owned || [];
  const f = filter || 'all';
  return owned.filter(c => {
    if (!c) return false;
    const st = rosterStatusOf(c);
    if (f === 'party') return !!(st && (st.k === 'lead' || st.k === 'party') || c.id === 'karina' || c.first);
    if (f === 'exp') return !!(st && st.k === 'exp');
    if (f === 'agit') return !(c.id === 'karina' || c.first) && !(st && (st.k === 'party' || st.k === 'exp' || st.k === 'fall'));
    if (f === 'lock') return v5633CompLocked(c);
    return true;
  });
}
function v5633RiCardHtml(c, inAgit) {
  const G = GRADES[c.grade] || { color: '#cfd6e2' };
  const st = v5633RiStatusOf(c);
  const locked = v5633CompLocked(c);
  const rs = v5633ProtectReasons(c);
  const assigned = v5633AgitHas(c.id);
  const isLeader = c.id === 'karina';
  const port = (c.key && MODELS[c.key]) ? ('assets/portraits/' + c.key + '.webp?v=5611') : '';
  const lockCls = 'v5633-lockbtn' + (locked ? ' on' : '') + (isLeader ? ' fixed' : '');
  const lockTip = isLeader ? '리더 — 잠금 고정' : (locked ? ('보호 잠금 ON — ' + (rs.length ? rs.join(' · ') : '수동 잠금')) : '잠금 OFF — 탭해서 잠금');
  const reasons = (locked && rs.length) ? '<span class="v5633-reasons">' + rs.map(r => '<i class="rs rs-' + v5633RiReasonClass(r) + '" title="' + r + '">' + v5633RiReasonIcon(r) + '</i>').join('') + '</span>' : '';
  const assign = inAgit ? '<span class="v5633-assign' + (assigned ? ' on' : '') + '">' + (assigned ? V5633_RI.check : V5633_RI.plus) + '</span>' : '';
  return '<div class="rcard v5633-card" role="button" tabindex="0" data-act="roster-open" data-cid="' + v5633Esc(c.id) + '" data-grade="' + c.grade + '" data-locked="' + (locked ? '1' : '0') + '" style="--pc:' + G.color + ';--gc:' + G.color + '" aria-label="' + v5633Esc(c.name) + ' Lv.' + c.lv + ' ' + G.name + (locked ? ' 잠금' : '') + '">' +
    (port ? ('<img class="v5633-shot" src="' + port + '" alt="" draggable="false" loading="lazy">') : '<span class="v5633-shot"></span>') +
    '<span class="v5633-shade"></span>' +
    '<span class="v5633-ctop">' + (st ? ('<span class="v5633-st s-' + st.k + '">' + st.label + '</span>') : '<span></span>') +
    '<span class="v5633-tr"><button class="' + lockCls + '" type="button" data-v5633-lock="' + v5633Esc(c.id) + '" aria-pressed="' + locked + '" aria-label="' + v5633Esc(c.name) + ' 잠금 ' + (locked ? '해제' : '설정') + '" title="' + v5633Esc(lockTip) + '">' + (locked ? V5633_RI.lockGold : V5633_RI.lockOpen) + '</button>' + reasons + '</span></span>' +
    '<span class="v5633-cinfo"><span class="v5633-cname">' + v5633Esc(c.name) + '</span><span class="v5633-clv">Lv.' + (c.lv || 1) + '</span></span>' + assign + '</div>';
}
function v5633RiSectionHtml(grade, arr, inAgit, filter) {
  const G = GRADES[grade] || { color: '#cfd6e2' };
  const open = v5633RiEffOpen(grade, arr, filter);
  const locks = arr.filter(c => v5633CompLocked(c)).length;
  const foldHint = open ? '' : (((grade === 'uncommon' || grade === 'common') && filter === 'all') ? '기본 접힘 · 탭해서 펼치기' : '접힘 · 탭해서 펼치기');
  return '<div class="v5633-gsec' + (open ? ' open' : '') + '" data-grade="' + grade + '" data-open="' + open + '">' +
    '<button class="v5633-gsec-head" type="button" data-v5633-acc="' + grade + '" aria-expanded="' + open + '" style="--gc:' + G.color + '">' +
    '<span class="v5633-gsec-chev">' + V5633_RI.chev + '</span><span class="v5633-gsec-dot" style="background:' + G.color + '"></span>' +
    '<span class="v5633-gsec-name" style="color:' + G.color + '">' + G.name + '</span><span class="v5633-gsec-cnt">' + arr.length + '</span><span class="v5633-gsec-sp"></span>' +
    (locks ? ('<span class="v5633-gsec-lock" title="이 등급 보호 잠금 ' + locks + '명">' + V5633_RI.lockGold + locks + '</span>') : '') +
    '<span class="v5633-gsec-hint">' + foldHint + '</span></button>' +
    (open ? ('<div class="v5633-sec-grid">' + arr.map(c => v5633RiCardHtml(c, inAgit)).join('') + '</div>') : '') + '</div>';
}
function v5633RenderRosterSheet() {
  const owned = save.owned || [];
  let RF = state.rosterFilter || 'all';
  if (['all', 'party', 'exp', 'agit', 'lock'].indexOf(RF) < 0) RF = 'all';
  state.rosterFilter = RF;
  const RS = v5625NormSort(state.rosterSort);
  sheetTabs.innerHTML =
    '<button class="tabbtn on" type="button" data-act="tab" data-tab="roster">👥 동료 ' + owned.length + '</button>' +
    '<button class="tabbtn" type="button" data-act="tab" data-tab="party">📋 편성 ' + mainPartyIds().length + '/' + (PARTY_MAX + 1) + '</button>' +
    '<button class="tabbtn v5633-agitpill' + (RF === 'agit' ? ' on' : '') + (v5633AgitTeam().length ? ' has' : '') + '" type="button" data-v5633-filter="agit">' + V5633_RI.home + '아지트 ' + v5633AgitTeam().length + '/' + V5633_AGIT_MAX + '</button>';
  const cnt = v5633RiCounts();
  const fchips = [['all', '전체', cnt.all, ''], ['party', '출격', cnt.party, ''], ['exp', '원정', cnt.exp, ''], ['agit', '아지트', cnt.agit, 'agit'], ['lock', '잠금', cnt.lock, 'lockchip']];
  const statusBar = '<div class="v5633-rbar" id="v5633StatusBar" role="toolbar" aria-label="동료 상태 필터">' + fchips.map(f =>
    '<button class="v5633-rchip ' + f[3] + (RF === f[0] ? ' on' : '') + '" type="button" data-v5633-filter="' + f[0] + '" aria-pressed="' + (RF === f[0]) + '">' + (f[0] === 'agit' ? V5633_RI.home : '') + (f[0] === 'lock' ? V5633_RI.lockGold : '') + f[1] + ' <b>' + f[2] + '</b></button>').join('') + '</div>';
  const sorts = [['grade', '등급순'], ['power', '전투력순'], ['new', '최신 획득순'], ['lv', '레벨순'], ['name', '이름순']];
  const sortBar = '<div class="v5633-rbar sorts" id="v5633SortBar" role="toolbar" aria-label="정렬">' + sorts.map(x =>
    '<button class="v5633-rchip schip' + (RS === x[0] ? ' on' : '') + '" type="button" data-v5633-sort="' + x[0] + '" aria-pressed="' + (RS === x[0]) + '">' + x[1] + '</button>').join('') + '</div>';
  let dock = '';
  if (RF === 'agit') {
    const t = v5633AgitTeam(); const slots = [];
    for (let i = 0; i < V5633_AGIT_MAX; i++) {
      const c = t[i] ? compById(t[i]) : null;
      if (c) slots.push('<button class="v5633-ad-slot filled" type="button" data-v5633-unassign="' + v5633Esc(c.id) + '" style="--pc:' + ((GRADES[c.grade] || {}).color || '#cfd6e2') + '" title="' + v5633Esc(c.name) + ' — 탭해서 빼기"><img src="assets/portraits/' + v5633Esc(c.key) + '.webp?v=5611" alt="" draggable="false"><span class="ad-nm">' + v5633Esc(c.name) + '</span><span class="ad-x">' + V5633_RI.x + '</span></button>');
      else slots.push('<span class="v5633-ad-slot empty"><i>' + V5633_RI.plus + '</i></span>');
    }
    dock = '<div class="v5633-agit-dock" id="v5633AgitDock"><div class="ad-main"><div class="v5633-ad-title">' + V5633_RI.home + '아지트 편성 <b class="' + (t.length >= V5633_AGIT_MAX ? 'full' : '') + '">' + t.length + '/' + V5633_AGIT_MAX + '</b></div><div class="v5633-ad-hint">대기 동료를 탭해 배치 · 슬롯을 탭하면 빼기 · 자물쇠는 그대로</div></div><div class="v5633-ad-slots" id="v5633AdSlots">' + slots.join('') + '</div></div>';
  }
  const listAll = v5633RiVisibleList(RF);
  const inAgit = RF === 'agit';
  let mountHtml = '';
  for (const g of V5633_GRADE_ORDER) {
    const arr = v5625SortList(listAll.filter(c => c && c.grade === g), RS);
    if (arr.length) mountHtml += v5633RiSectionHtml(g, arr, inAgit, RF);
  }
  if (!mountHtml) mountHtml = '<div class="empty-note">조건에 맞는 동료가 없어요.<br>다른 필터를 골라 보세요.</div>';
  const sortLab = { grade: '등급순', power: '전투력순', 'new': '최신 획득순', lv: '레벨순', name: '이름순' }[RS] || '등급순';
  const extra = inAgit ? (' · 출격·원정 ' + (cnt.party + cnt.exp) + '명 제외') : '';
  const countHtml = '<div class="v5633-rcount" id="v5633RosterCount">표시 <b>' + listAll.length + '</b> / ' + owned.length + '명 · ' + sortLab + ' · 잠금 <b>' + cnt.lock + '</b>명' + extra + ' · 카드 탭 = ' + (inAgit ? '아지트 배치' : '상세') + '</div>';
  sheetBody.innerHTML = statusBar + sortBar + dock + '<div id="rosterMount" class="v5633-rmount">' + mountHtml + '</div>' + countHtml + v56FallenHtml();
  sheetFoot.innerHTML = '<span class="hud-sub">아이디 <b>' + v5633Esc(save.name || '마스터') + '</b> · 보호 잠금 = 영웅+ · 인연 · 서사 (기본 자동)</span><button class="btn" type="button" data-act="duel-open">' + DUEL_SWORD_SVG + '결투</button><button class="btn" type="button" data-act="rename">✏️ 성좌명 변경</button><button class="btn primary" type="button" data-act="close">닫기</button>';
  try { fitRosterGrid(); } catch (e) {}
}
/* 격자 열 수 자동 (본문 폭 기준 76~90px 카드) */
fitRosterGrid = function () {
  try {
    const mount = document.getElementById('rosterMount'), body = document.getElementById('sheetBody');
    if (!mount || !body) return null;
    const w = body.clientWidth - 6;
    const cols = Math.max(4, Math.min(10, Math.floor(w / 80)));
    mount.style.setProperty('--cols', cols);
    return { cols: cols, w: w };
  } catch (e) { return null; }
};
window.addEventListener('resize', function () { try { if (state.sheet === 'roster' && !state.openRosterCid) fitRosterGrid(); } catch (e) {} });

/* ── 합성 보호 잠금 경고 모달 ── */
let _v5633Warn = null;
function v5633ProtectWarnOpen(kind, avs) {
  _v5633Warn = { kind: kind, sids: avs.map(a => a.sid), items: avs.map(a => ({ sid: a.sid, name: a.name || ((GRADES[a.rarity] || {}).name || ''), rarity: a.rarity, compId: a.compId || null, reasons: v5633AvProtectReasons(a) })) };
  let el = document.getElementById('v5633ProtectWarn');
  if (!el) {
    el = document.createElement('div'); el.id = 'v5633ProtectWarn'; el.hidden = true; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', '보호 잠금 경고');
    el.innerHTML = '<div class="v5633-sw-box">' +
      '<div class="v5633-sw-kick">' + V5633_RI.lockGold + '보호 잠금 경고</div>' +
      '<div class="v5633-sw-text">보호 잠금된 동료가 합성 재료에 포함되어 있습니다.</div>' +
      '<div class="v5633-sw-list" id="v5633WarnList"></div>' +
      '<div class="v5633-sw-sub">잠금을 해제하면 그대로 합성할 수 있습니다. 해제한 동료는 <b>자동 선택·일괄 합성에서도 제외되지 않습니다.</b></div>' +
      '<div class="v5633-sw-rules"><span>보호 규칙</span><span class="v5633-sw-rule">' + V5633_RI.tier + '영웅+</span><span class="v5633-sw-rule">' + V5633_RI.link + '인연</span><span class="v5633-sw-rule">' + V5633_RI.book + '서사</span></div>' +
      '<div class="v5633-sw-btns"><button class="v5633-swbtn gold" type="button" id="v5633WarnUnlock">잠금 해제하고 진행</button><button class="v5633-swbtn" type="button" id="v5633WarnBack">돌아가기</button></div>' +
      '</div>';
    document.body.appendChild(el);
    el.addEventListener('click', function (ev) { if (ev.target === el) v5633ProtectWarnResolve('cancel'); });
    const bu = document.getElementById('v5633WarnUnlock'), bb = document.getElementById('v5633WarnBack');
    if (bu) bu.addEventListener('click', function () { v5633ProtectWarnResolve('unlock'); });
    if (bb) bb.addEventListener('click', function () { v5633ProtectWarnResolve('cancel'); });
  }
  const list = document.getElementById('v5633WarnList');
  if (list) list.innerHTML = _v5633Warn.items.map(it => '<span class="v5633-sw-chip"><b>' + v5633Esc(it.name) + '</b>' + (it.reasons.length ? ('<i>' + v5633Esc(it.reasons.join(' · ')) + '</i>') : '') + (it.reasons.length ? '<em>' + it.reasons.map(r => v5633RiReasonIcon(r)).join('') + '</em>' : '') + '</span>').join('');
  el.hidden = false;
  try { state.v5633WarnOpen = { kind: kind, n: avs.length }; } catch (e) {}
  return true;
}
function v5633ProtectWarnResolve(act) {
  const w = _v5633Warn; const el = document.getElementById('v5633ProtectWarn');
  if (!w) { if (el) el.hidden = true; return false; }
  if (act === 'cancel') { if (el) el.hidden = true; _v5633Warn = null; try { state.v5633WarnOpen = null; } catch (e) {} return true; }
  /* 잠금 해제하고 진행 */
  const sidSet = {}; w.sids.forEach(sid => { sidSet[sid] = 1; });
  const compIds = {};
  for (const it of w.items) {
    if (it.compId && it.compId !== 'karina') { compIds[it.compId] = 1; v5633SetLocked(it.compId, false); }
  }
  try {
    const sel = CS && CS.synth.selection ? CS.synth.selection() : null;
    const box = (CS && sel) ? CS.synth.boxByGrade(sel.avGrade) : [];
    for (const av of box) if (av && sidSet[av.sid]) { try { delete av.protected; delete av.protectReason; } catch (e1) {} }
  } catch (e2) {}
  if (el) el.hidden = true; _v5633Warn = null;
  try { state.v5633WarnOpen = null; } catch (e3) {}
  try { saveNow(); } catch (e4) {}
  try { toast('🔓 보호 잠금 해제 — 합성을 진행합니다', 'gold'); } catch (e5) {}
  try {
    if (w.kind === 'do-av') synthDoAvRun(); else synthBatchAvRun();
  } catch (e6) {}
  return true;
}

/* 클릭 처리 (document 캡처 · stopPropagation 으로 카드 data-act 로스터 열림과 분리) */
document.addEventListener('click', function (ev) {
  try {
    const tg = ev.target; if (!tg || !tg.closest) return;
    const lockb = tg.closest('[data-v5633-lock]');
    if (lockb) { ev.preventDefault(); ev.stopPropagation();
      const cid = lockb.dataset.v5633Lock; const c = compById(cid);
      if (!c) return;
      if (cid === 'karina') { try { toast('리더 — 잠금 고정', ''); } catch (e0) {} return; }
      const on = v5633ToggleLock(cid); const rs = v5633ProtectReasons(c);
      try { toast(c.name + ' — 잠금 ' + (on ? ('ON' + (rs.length ? ' (' + rs.join(' · ') + ' 보호)' : '')) : 'OFF'), on ? 'gold' : ''); } catch (e1) {}
      const st = sheetBody.scrollTop; renderSheet(); try { sheetBody.scrollTop = st; } catch (e2) {}
      return;
    }
    const fl = tg.closest('[data-v5633-filter]');
    if (fl) { ev.preventDefault(); ev.stopPropagation(); state.rosterFilter = fl.dataset.v5633Filter || 'all'; state.openRosterCid = null; renderSheet(); try { sheetBody.scrollTop = 0; } catch (e3) {} return; }
    const so = tg.closest('[data-v5633-sort]');
    if (so) { ev.preventDefault(); ev.stopPropagation(); state.rosterSort = v5625NormSort(so.dataset.v5633Sort); renderSheet(); try { sheetBody.scrollTop = 0; } catch (e4) {} return; }
    const ac = tg.closest('[data-v5633-acc]');
    if (ac) { ev.preventDefault(); ev.stopPropagation();
      const g = ac.dataset.v5633Acc; if (!state.v5633RosterOpen) state.v5633RosterOpen = {};
      const arr = v5633RiVisibleList(state.rosterFilter || 'all').filter(c => c && c.grade === g);
      const cur = v5633RiEffOpen(g, arr, state.rosterFilter || 'all');
      state.v5633RosterOpen[g] = !cur; const st2 = sheetBody.scrollTop; renderSheet(); try { sheetBody.scrollTop = st2; } catch (e5) {} return;
    }
    const un = tg.closest('[data-v5633-unassign]');
    if (un) { ev.preventDefault(); ev.stopPropagation(); v5633AgitUnassign(un.dataset.v5633Unassign); const st3 = sheetBody.scrollTop; renderSheet(); try { sheetBody.scrollTop = st3; } catch (e6) {} return; }
  } catch (e) {}
}, true);

/* 아지트 필터에서 카드 탭 = 배치/해제 (상세 열기 대신) — 캡처 단계에서 가로채기 */
document.addEventListener('click', function (ev) {
  try {
    if (state.sheet !== 'roster' || (state.rosterFilter || 'all') !== 'agit' || state.openRosterCid) return;
    const tg = ev.target; if (!tg || !tg.closest) return;
    if (tg.closest('[data-v5633-lock]') || tg.closest('[data-v5633-filter]') || tg.closest('[data-v5633-sort]') || tg.closest('[data-v5633-acc]') || tg.closest('[data-v5633-unassign]')) return;
    const card = tg.closest('.v5633-card[data-cid]'); if (!card) return;
    ev.preventDefault(); ev.stopPropagation();
    const cid = card.dataset.cid; const c = compById(cid); if (!c) return;
    if (v5633AgitHas(cid)) v5633AgitUnassign(cid); else v5633AgitAssign(cid);
    const st = sheetBody.scrollTop; renderSheet(); try { sheetBody.scrollTop = st; } catch (e2) {}
  } catch (e) {}
}, true);

/* CSS — 시제품 52/52 PASS 이식 (v5633- 접두) */
(function () { try {
  const st = document.createElement('style'); st.id = 'v5633RosterCss';
  st.textContent = [
    '.v5633-agitpill svg{width:13px;height:13px;vertical-align:-2px;margin-right:4px}',
    '.v5633-agitpill.has{border-color:rgba(242,206,110,.75);color:#ffe9a8}',
    '.v5633-rbar{display:flex;align-items:center;gap:4px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;min-height:26px;flex:0 0 auto}',
    '.v5633-rbar::-webkit-scrollbar{display:none}',
    '.v5633-rchip{flex:0 0 auto;display:inline-flex;align-items:center;gap:4px;min-height:26px;padding:0 9px;border-radius:999px;border:1px solid rgba(200,155,60,.32);background:rgba(15,20,22,.86);color:#cbbf9f;font:inherit;font-size:10.8px;font-weight:800;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}',
    '.v5633-rchip b{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:10px;color:#8ff5d6;font-weight:800}',
    '.v5633-rchip svg{width:11.5px;height:11.5px;flex:0 0 auto}',
    '.v5633-rchip.on{border-color:#f2ce6e;background:linear-gradient(180deg,#5a4418,#2f2410);color:#fff3c4;box-shadow:inset 0 0 0 1px rgba(242,206,110,.45)}',
    '.v5633-rchip.on b{color:#fff3c4}',
    '.v5633-rchip.agit svg{color:#ffd98a}.v5633-rchip.lockchip svg{color:#ffd98a}.v5633-rchip.lockchip.on{border-color:#f2ce6e}',
    '.v5633-rbar.sorts{gap:4px;margin-top:3px;padding-top:3px;border-top:1px solid rgba(200,155,60,.12)}',
    '.v5633-rbar.sorts .v5633-rchip{min-height:23px;font-size:10px;padding:0 8px;border-color:rgba(143,245,214,.24);color:#a9cfc2;background:rgba(11,17,18,.8)}',
    '.v5633-rbar.sorts .v5633-rchip.on{border-color:#ffd98a;background:linear-gradient(180deg,rgba(58,48,22,.94),rgba(24,19,8,.94));color:#ffe9a8;box-shadow:inset 0 0 0 1px rgba(242,206,110,.35)}',
    '.v5633-agit-dock{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:5px 8px;border-radius:11px;border:1px solid rgba(242,206,110,.55);background:linear-gradient(180deg,rgba(52,40,16,.72),rgba(12,15,16,.92));box-shadow:0 0 18px -8px rgba(242,206,110,.65),inset 0 0 0 1px rgba(255,232,163,.08)}',
    '.v5633-agit-dock .ad-main{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1 1 auto}',
    '.v5633-ad-title{display:flex;align-items:center;gap:5px;font-size:12.5px;font-weight:900;color:#ffe9a8;white-space:nowrap}',
    '.v5633-ad-title svg{width:14px;height:14px;color:#ffd98a}',
    '.v5633-ad-title b{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:11.5px;color:#fff3c4;background:rgba(242,206,110,.14);border:1px solid rgba(242,206,110,.4);border-radius:999px;padding:0 6px}',
    '.v5633-ad-title b.full{border-color:#f2ce6e;background:linear-gradient(180deg,#6a4f1a,#382a0f)}',
    '.v5633-ad-hint{font-size:9.5px;color:#b8c4bf;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.v5633-ad-slots{display:flex;gap:4px;flex:0 0 auto}',
    '.v5633-ad-slot{position:relative;width:42px;height:42px;border-radius:9px;overflow:hidden;padding:0;flex:0 0 auto;border:1.5px solid rgba(200,155,60,.5);background:#0a0e12;cursor:pointer}',
    '.v5633-ad-slot.filled{border-color:var(--pc,#cfd6e2)}',
    '.v5633-ad-slot img{width:100%;height:100%;object-fit:cover;object-position:center top;display:block}',
    '.v5633-ad-slot .ad-nm{position:absolute;left:0;right:0;bottom:0;font-size:7.5px;font-weight:900;color:#fff;text-align:center;padding:1px 1px 1.5px;background:linear-gradient(180deg,transparent,rgba(4,6,9,.92));white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.v5633-ad-slot .ad-x{position:absolute;right:1px;top:1px;width:12px;height:12px;border-radius:50%;background:rgba(6,10,14,.82);border:1px solid rgba(255,138,122,.7);color:#ff8a7a;display:flex;align-items:center;justify-content:center}',
    '.v5633-ad-slot .ad-x svg{width:7px;height:7px}',
    '.v5633-ad-slot.empty{border-style:dashed;border-color:rgba(242,206,110,.45);display:flex;align-items:center;justify-content:center;color:rgba(242,206,110,.6);background:rgba(8,12,14,.6);cursor:default}',
    '.v5633-ad-slot.empty i{width:14px;height:14px}.v5633-ad-slot.empty svg{width:14px;height:14px}',
    '.v5633-rmount{display:flex;flex-direction:column;gap:3px;flex:0 0 auto}',
    '.v5633-gsec{display:flex;flex-direction:column;gap:4px}',
    '.v5633-gsec-head{display:flex;align-items:center;gap:5px;width:100%;min-height:25px;padding:0 7px;border-radius:8px;border:1px solid rgba(200,155,60,.2);background:linear-gradient(180deg,rgba(22,28,30,.92),rgba(11,15,17,.92));color:#e9dfc8;font:inherit;cursor:pointer;text-align:left;-webkit-tap-highlight-color:transparent}',
    '.v5633-gsec.open>.v5633-gsec-head{border-color:rgba(200,155,60,.5);background:linear-gradient(180deg,rgba(26,32,34,.96),rgba(12,16,18,.94))}',
    '.v5633-gsec-chev{width:11px;height:11px;color:#cbbf9f;transition:transform .16s ease;flex:0 0 auto}.v5633-gsec-chev svg{width:11px;height:11px}',
    '.v5633-gsec.open .v5633-gsec-chev{transform:rotate(90deg)}',
    '.v5633-gsec-dot{width:8px;height:8px;border-radius:2px;flex:0 0 auto}',
    '.v5633-gsec-name{font-size:12.5px;font-weight:900;letter-spacing:.03em}',
    '.v5633-gsec-cnt{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:10.5px;font-weight:800;color:#fff3c4;background:rgba(242,206,110,.1);border:1px solid rgba(242,206,110,.28);border-radius:999px;padding:0 6px;line-height:1.5}',
    '.v5633-gsec-sp{flex:1 1 auto}',
    '.v5633-gsec-lock{display:inline-flex;align-items:center;gap:2px;font-family:"JetBrains Mono",ui-monospace,monospace;font-size:9.5px;font-weight:800;color:#ffe08a}.v5633-gsec-lock svg{width:10px;height:10px}',
    '.v5633-gsec-hint{font-size:9px;font-weight:700;color:#8fa39a;white-space:nowrap}.v5633-gsec:not(.open) .v5633-gsec-hint{color:#c8a75a}',
    '.v5633-sec-grid{display:grid;grid-template-columns:repeat(var(--cols,9),minmax(0,1fr));gap:4px;padding:0 1px 1px}',
    '.rcard.v5633-card{position:relative;display:block;width:100%;aspect-ratio:1/1;padding:0;margin:0;border-radius:10px;border:1.5px solid var(--pc,#8e9bb0);background:#080b0f;overflow:hidden;cursor:pointer;text-align:left}',
    '.rcard.v5633-card[data-grade="epic"]{--pc:#ff4d57;box-shadow:0 0 15px -4px #ff4d57,inset 0 0 0 1px rgba(255,120,128,.3)}',
    '.rcard.v5633-card[data-grade="legend"]{--pc:#c07cff;box-shadow:0 0 16px -3px #c07cff,inset 0 0 0 1px rgba(214,170,255,.36)}',
    '.rcard.v5633-card[data-grade="hidden"]{--pc:#ffd25a;box-shadow:0 0 16px -2px #ffd25a,inset 0 0 0 1px rgba(255,225,150,.46)}',
    '.v5633-shot{position:absolute;inset:0;width:100%;height:100%;display:block;object-fit:cover;object-position:center top;background:linear-gradient(180deg,#141923,#090b10);pointer-events:none}',
    '.v5633-shade{position:absolute;inset:0;pointer-events:none;z-index:1;background:linear-gradient(180deg,rgba(4,6,9,0) 40%,rgba(4,6,9,.52) 64%,rgba(4,6,9,.96) 100%)}',
    '.v5633-ctop{position:absolute;left:3px;right:3px;top:3px;display:flex;align-items:flex-start;justify-content:space-between;gap:2px;z-index:3;pointer-events:none}',
    '.v5633-st{display:inline-flex;align-items:center;gap:2px;padding:0 4px;border-radius:999px;font-size:7.6px;font-weight:900;letter-spacing:.01em;background:rgba(6,10,14,.8);border:1px solid rgba(200,155,60,.4);color:#cbbf9f;white-space:nowrap;line-height:1.55}',
    '.v5633-st::before{content:"";width:4px;height:4px;border-radius:50%;background:currentColor;box-shadow:0 0 4px currentColor;flex:0 0 auto}',
    '.v5633-st.s-lead{color:#ffe08a;border-color:rgba(255,224,138,.62)}.v5633-st.s-party{color:#8ff5d6;border-color:rgba(143,245,214,.6)}.v5633-st.s-exp{color:#9fd0ff;border-color:rgba(159,208,255,.58)}.v5633-st.s-rest{color:#d8c8ff;border-color:rgba(216,200,255,.62)}.v5633-st.s-fall{color:#ff8f7e;border-color:rgba(255,143,126,.55)}',
    '.v5633-tr{display:flex;flex-direction:column;align-items:flex-end;gap:1.5px;pointer-events:none}',
    '.v5633-lockbtn{pointer-events:auto;width:21px;height:21px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;border:1px solid rgba(150,160,172,.44);background:rgba(6,10,14,.76);color:#939daa;cursor:pointer;padding:0;flex:0 0 auto}',
    '.v5633-lockbtn svg{width:12.5px;height:12.5px;display:block}',
    '.v5633-lockbtn.on{border-color:#f2ce6e;color:#ffe08a;background:radial-gradient(circle at 50% 34%,rgba(255,226,140,.34),rgba(8,10,14,.88) 72%);box-shadow:0 0 9px -1px rgba(242,206,110,.95),inset 0 0 0 1px rgba(255,232,163,.3)}',
    '.v5633-lockbtn.fixed{opacity:.92}',
    '.v5633-reasons{display:flex;gap:1.5px;pointer-events:none}',
    '.v5633-reasons .rs{display:inline-flex;width:10.5px;height:10.5px;color:#ffe08a;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.95))}.v5633-reasons .rs svg{width:10.5px;height:10.5px}',
    '.v5633-reasons .rs-link{color:#ffd98a}.v5633-reasons .rs-book{color:#ffe9c0}',
    '.v5633-cinfo{position:absolute;left:4px;right:4px;bottom:2px;z-index:3;display:flex;flex-direction:column;text-align:left;min-width:0;pointer-events:none}',
    '.v5633-cname{display:block;font-size:10.8px;font-weight:900;line-height:1.12;color:#fff;text-shadow:0 1px 3px #000,0 0 8px rgba(0,0,0,.85);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.v5633-clv{display:block;font-size:8px;font-weight:800;color:var(--pc,#cfd6e2);font-family:"JetBrains Mono",ui-monospace,monospace;text-shadow:0 1px 2px #000;line-height:1.25}',
    '.v5633-assign{position:absolute;right:3px;bottom:3px;z-index:3;width:15px;height:15px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:1px solid rgba(242,206,110,.6);background:rgba(6,10,14,.8);color:#ffd98a;pointer-events:none}',
    '.v5633-assign svg{width:9px;height:9px}',
    '.v5633-assign.on{border-color:#8ff5d6;color:#0b1a16;background:linear-gradient(180deg,#b6ffe6,#5fe0bd);box-shadow:0 0 8px -1px rgba(143,245,214,.9)}',
    '.v5633-rcount{flex:0 0 auto;font-size:9.6px;color:#8fa39a;padding:2px 3px 0;text-align:left}',
    '.v5633-rcount b{color:#ffe9a8;font-family:"JetBrains Mono",ui-monospace,monospace;font-weight:800}',
    '#v5633ProtectWarn{position:fixed;inset:0;z-index:96;display:flex;align-items:center;justify-content:center;background:rgba(4,6,10,.78);padding:14px}',
    '#v5633ProtectWarn[hidden]{display:none!important}',
    '.v5633-sw-box{position:relative;width:min(470px,94vw);border:1px solid rgba(242,206,110,.62);border-radius:14px;background:linear-gradient(180deg,rgba(24,25,33,.99),rgba(12,13,18,.995));box-shadow:0 14px 48px rgba(0,0,0,.7),inset 0 0 0 1px rgba(255,255,255,.04),0 0 40px -14px rgba(242,206,110,.5);padding:13px 14px 12px;color:#e9e4d4}',
    '.v5633-sw-kick{display:flex;align-items:center;gap:5px;font-size:11px;letter-spacing:.14em;color:#f2ce6e;font-weight:900;margin-bottom:6px}.v5633-sw-kick svg{width:14px;height:14px}',
    '.v5633-sw-text{font-size:13.5px;line-height:1.45;font-weight:800;color:#fff3d0}',
    '.v5633-sw-list{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}',
    '.v5633-sw-chip{display:inline-flex;align-items:center;gap:4px;font-size:11px;border:1px solid rgba(242,206,110,.5);border-radius:999px;padding:2px 9px 2px 6px;color:#ffe6a8;background:rgba(242,206,110,.09)}',
    '.v5633-sw-chip b{font-weight:900;color:#fff3c4}.v5633-sw-chip i{font-style:normal;font-size:9.5px;color:#cbbf9f;font-weight:700}',
    '.v5633-sw-chip em{display:inline-flex;align-items:center;gap:2px;font-style:normal;border-left:1px solid rgba(242,206,110,.35);padding-left:5px;margin-left:1px}.v5633-sw-chip em svg{width:9.5px;height:9.5px;color:#ffd98a}',
    '.v5633-sw-sub{font-size:11px;color:#a9b2b8;line-height:1.5;margin-top:8px}.v5633-sw-sub b{color:#ffe9a8}',
    '.v5633-sw-rules{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-top:8px;padding-top:8px;border-top:1px dashed rgba(242,206,110,.28)}',
    '.v5633-sw-rules>span{font-size:9.5px;font-weight:800;color:#8fa39a;margin-right:2px}',
    '.v5633-sw-rule{display:inline-flex;align-items:center;gap:3px;font-size:10px;font-weight:900;color:#ffe9a8;border:1px solid rgba(242,206,110,.4);border-radius:999px;padding:1px 7px 1px 5px;background:rgba(242,206,110,.07)}.v5633-sw-rule svg{width:10px;height:10px}',
    '.v5633-sw-btns{display:flex;gap:6px;margin-top:12px}',
    '.v5633-swbtn{flex:1 1 0;min-height:36px;font-size:11.5px;padding:0 8px;border-radius:9px;border:1px solid rgba(200,155,60,.42);background:rgba(15,20,22,.86);color:#e9dfc8;font:inherit;font-weight:800;cursor:pointer}',
    '.v5633-swbtn.gold{background:linear-gradient(180deg,rgba(246,217,135,.95),rgba(200,155,60,.95) 60%,rgba(142,105,31,.95));border-color:#f2ce6e;color:#1b1305;font-weight:900}',
    '@media (max-height:600px){.v5633-gsec-head{min-height:23px}.v5633-gsec-name{font-size:11.5px}.v5633-cname{font-size:10px}.v5633-clv{font-size:7.5px}.v5633-lockbtn{width:19px;height:19px}.v5633-lockbtn svg{width:11.5px;height:11.5px}.v5633-ad-slot{width:38px;height:38px}}',
  ].join('\n');
  document.head.appendChild(st);
} catch (e) {} })();
/* ═════════════ v5.6.33 통합 모듈 D 끝 ═════════════ */
'''

APID = r'''
/* ═════════════ v5.6.33 통합 모듈 D — 검증 API (roster/lock/agit/synth) ═════════════ */
(function () {
  function attach() {
    try {
      const A = window.__JIU3D__; if (!A) return;
      A.v5633 = Object.assign(A.v5633 || {}, {
        openRoster: () => { state.openRosterCid = null; state.sheet = null; openSheet('roster'); return state.sheet; },
        rosterFilter: (f) => { state.rosterFilter = f || 'all'; state.openRosterCid = null; renderSheet(); return state.rosterFilter; },
        rosterSort: (s2) => { state.rosterSort = v5625NormSort(s2); renderSheet(); return state.rosterSort; },
        rosterAcc: (grade) => { if (!state.v5633RosterOpen) state.v5633RosterOpen = {}; const arr = v5633RiVisibleList(state.rosterFilter || 'all').filter(c => c && c.grade === grade); state.v5633RosterOpen[grade] = !v5633RiEffOpen(grade, arr, state.rosterFilter || 'all'); renderSheet(); return state.v5633RosterOpen[grade]; },
        toggleLock: (cid) => { const on = v5633ToggleLock(cid); return { cid: cid, locked: on, compLocked: compLocked(cid) }; },
        lockInfo: (cid) => { const c = compById(cid); if (!c) return null; return { cid: c.id, name: c.name, grade: c.grade, locked: compLocked(cid), reasons: v5633ProtectReasons(c), overrideOn: (save.locked || []).indexOf(cid) >= 0, overrideOff: (save.lockOff || []).indexOf(cid) >= 0 }; },
        protectSummary: (cid) => { const c = compById(cid); if (!c) return null; return { cid: c.id, name: c.name, grade: c.grade, reasons: v5633ProtectReasons(c), locked: v5633CompLocked(c) }; },
        allLocks: () => (save.owned || []).map(c => ({ id: c.id, name: c.name, grade: c.grade, locked: v5633CompLocked(c), reasons: v5633ProtectReasons(c) })),
        protectCount: () => ({ total: (save.owned || []).length, locked: (save.owned || []).filter(c => v5633CompLocked(c)).length, byGrade: (function () { const o = {}; for (const c of (save.owned || [])) { if (!v5633CompLocked(c)) continue; o[c.grade] = (o[c.grade] || 0) + 1; } return o; })() }),
        agitTeam: () => v5633AgitTeam().slice(),
        agitAssign: (cid) => v5633AgitAssign(cid),
        agitUnassign: (cid) => v5633AgitUnassign(cid),
        rosterInfo: () => { const mount = document.getElementById('rosterMount'); const grid = mount ? mount.querySelector('.v5633-sec-grid') : null; const card0 = mount ? mount.querySelector('.v5633-card') : null;
          const R = el => { if (!el) return null; const r = el.getBoundingClientRect(); return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) }; };
          return { sheet: state.sheet, css: !!document.getElementById('v5633RosterCss'), filter: state.rosterFilter, sort: state.rosterSort,
            chips: Array.from(document.querySelectorAll('#v5633StatusBar .v5633-rchip')).map(b => ({ f: b.dataset.v5633Filter, on: b.classList.contains('on'), text: (b.textContent || '').replace(/\s+/g, ' ').trim() })),
            sortChips: Array.from(document.querySelectorAll('#v5633SortBar .v5633-rchip')).map(b => ({ s: b.dataset.v5633Sort, on: b.classList.contains('on'), text: (b.textContent || '').trim() })),
            sections: Array.from(document.querySelectorAll('#rosterMount .v5633-gsec')).map(s => ({ grade: s.dataset.grade, open: s.dataset.open === 'true', count: +((s.querySelector('.v5633-gsec-cnt') || {}).textContent || 0), hint: (s.querySelector('.v5633-gsec-hint') || {}).textContent || '', cards: s.querySelectorAll('.v5633-card').length, locks: +((s.querySelector('.v5633-gsec-lock') || {}).textContent || 0) })),
            cardsTotal: mount ? mount.querySelectorAll('.v5633-card').length : 0,
            card0: R(card0), lockBtns: mount ? mount.querySelectorAll('.v5633-lockbtn').length : 0,
            lockedCards: mount ? mount.querySelectorAll('.v5633-card[data-locked="1"]').length : 0,
            goldLocks: mount ? Array.from(mount.querySelectorAll('.v5633-lockbtn.on')).length : 0,
            grayLocks: mount ? Array.from(mount.querySelectorAll('.v5633-lockbtn:not(.on)')).length : 0,
            reasons: mount ? Array.from(mount.querySelectorAll('.v5633-reasons .rs')).map(x => x.title) : [],
            agitDock: !!document.getElementById('v5633AgitDock'), agitSlots: Array.from(document.querySelectorAll('#v5633AdSlots .v5633-ad-slot')).map(x => ({ filled: x.classList.contains('filled'), name: (x.querySelector('.ad-nm') || {}).textContent || null })),
            agitPill: (() => { const b = document.querySelector('.v5633-agitpill'); return b ? (b.textContent || '').replace(/\s+/g, ' ').trim() : null; })(),
            countText: (document.getElementById('v5633RosterCount') || {}).textContent || null,
            detailOpen: !!document.getElementById('rosterDetail'),
            sheetRect: (() => { const sh = sheetModal.querySelector('.sheet'); return sh ? R(sh) : null; })(),
            cols: mount ? getComputedStyle(mount).getPropertyValue('--cols') : null,
            hasEmojiInLockBtns: mount ? /[\u{1F300}-\u{1FAFF}]/u.test(Array.from(mount.querySelectorAll('.v5633-lockbtn')).map(b => b.innerHTML).join('')) : null };
        },
        synthSelect: (upTo) => { const sel = CS && CS.synth.selection ? CS.synth.selection() : null; return sel; },
        synthTry: () => { try { const btn = document.querySelector('#sheetBody [data-act="synth-do-av"]'); if (btn) btn.click(); return true; } catch (e) { return String(e); } },
        warnInfo: () => { const el = document.getElementById('v5633ProtectWarn'); return { exists: !!el, visible: !!(el && !el.hidden), text: el ? (el.textContent || '').replace(/\s+/g, ' ').trim() : null, chips: el ? Array.from(el.querySelectorAll('.v5633-sw-chip')).map(x => (x.textContent || '').replace(/\s+/g, ' ').trim()) : [], btns: el ? Array.from(el.querySelectorAll('.v5633-swbtn')).map(b => b.textContent) : [], open: state.v5633WarnOpen || null }; },
        warnClick: (which) => { const id = which === 'unlock' ? 'v5633WarnUnlock' : (which === 'back' ? 'v5633WarnBack' : null); const b = id ? document.getElementById(id) : null; if (b) { b.click(); return true; } return false; },
      });
    } catch (e) { try { window.__errors && window.__errors.push('v5633apiD:' + (e && e.message)); } catch (e2) {} }
  }
  setTimeout(attach, 0);
})();
/* ═════════════ v5.6.33 통합 모듈 D API 끝 ═════════════ */
'''
rep('insert module D',
    "/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */",
    MODULE + "\n/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */")
rep('insert API v5633 D',
    "/* ═════════════ v5.6.33 통합 모듈 C API 끝 ═════════════ */\n\nboot();",
    "/* ═════════════ v5.6.33 통합 모듈 C API 끝 ═════════════ */\n" + APID + "\nboot();")

open(SRC, 'w', encoding='utf-8').write(s)
print('patch D OK — bytes', len(s.encode('utf-8')))
