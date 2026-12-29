#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 patch: 합성 안전장치 (편성/원정/잠금 자동 제외 + 관계 영웅 경고 팝업) · 잠금(자물쇠) · TEST 지급 칩"""
P = 'index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    assert old in s, ('MISSING: ' + old[:90])
    s = s.replace(old, new, cnt)

# ---------------- 1. CSS ----------------
css_anchor = '#bg{position:fixed;inset:0;z-index:0;background:#0a1210;overflow:hidden}\n'
assert css_anchor in s
css_add = css_anchor + '''/* ═════════ v5.6.4 — 합성 관계 경고 팝업 · 잠금(자물쇠) 버튼 · TEST 원탭 지급 칩 ═════════ */
#synthWarn{position:fixed;inset:0;z-index:86;display:flex;align-items:center;justify-content:center;background:rgba(4,6,10,.76);padding:14px}
#synthWarn[hidden]{display:none}
.sw-box{width:min(520px,94vw);border:1px solid rgba(242,206,110,.55);border-radius:14px;background:linear-gradient(180deg,rgba(22,24,32,.98),rgba(12,13,18,.99));box-shadow:0 14px 44px rgba(0,0,0,.6),inset 0 0 0 1px rgba(255,255,255,.04);padding:14px 14px 12px;color:#e9e4d4}
.sw-kick{font-size:11px;letter-spacing:.14em;color:#f2ce6e;font-weight:800;margin-bottom:6px}
.sw-text{font-size:14px;line-height:1.5;font-weight:700}
.sw-sub{font-size:12px;color:#a9b2b8;line-height:1.45;margin-top:4px}
.sw-list{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}
.sw-chip{font-size:11.5px;border:1px solid rgba(242,206,110,.4);border-radius:999px;padding:2px 8px;color:#ffe6a8;background:rgba(242,206,110,.08)}
.sw-btns{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.sw-btns .v56-btn{flex:1 1 auto;min-height:38px}
.sw-btns .v56-btn.gold{color:#1b1305;background:linear-gradient(180deg,#f6d987,#c89b3c 60%,#8e691f);border-color:#f2ce6e;font-weight:800}
.lockbtn{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.lockbtn svg{width:12px;height:12px;flex:none}
.lockbtn.on{border-color:rgba(242,206,110,.85);color:#ffe6a8}
.test-grant-row{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:0 0 6px;padding:5px 7px;border:1px dashed rgba(242,206,110,.45);border-radius:9px;background:rgba(242,206,110,.05)}
.test-grant-row .tg-lab{font-size:10.5px;font-weight:800;letter-spacing:.12em;color:#f2ce6e;border:1px solid rgba(242,206,110,.5);border-radius:5px;padding:1px 5px}
.test-grant-row .v56-btn{padding:4px 8px;font-size:11.5px;min-height:26px}
'''
rep(css_anchor, css_add, 1)

# ---------------- 2. HTML modal ----------------
anchor = '<script src="assets/three.min.js"></script>'
assert anchor in s
modal = '''<!-- v5.6.4: 합성 안전 경고 팝업 — 리더/메인 6인과 관계가 형성된 영웅이 재료에 포함될 때 -->
<div id="synthWarn" hidden role="dialog" aria-modal="true" aria-label="합성 관계 경고">
  <div class="sw-box">
    <div class="sw-kick">합성 안전 경고</div>
    <div class="sw-text" id="synthWarnText">리더/메인 6인과 관계가 형성된 영웅이 포함되어 있습니다. 합성 시 관계가 사라질 수 있습니다.</div>
    <div class="sw-list" id="synthWarnList"></div>
    <div class="sw-btns">
      <button id="btnSynthWarnExclude" class="v56-btn gold" type="button">관계 영웅 빼고 진행 (추천)</button>
      <button id="btnSynthWarnProceed" class="v56-btn" type="button">그대로 진행</button>
      <button id="btnSynthWarnCancel" class="v56-btn" type="button">취소</button>
    </div>
  </div>
</div>
'''
rep(anchor, modal + anchor, 1)

# ---------------- 3. save.locked init in loadSave ----------------
old = "  s.name = typeof s.name === 'string' ? s.name.slice(0, 12) : '';\n"
assert old in s
new = "  s.name = typeof s.name === 'string' ? s.name.slice(0, 12) : '';\n  /* v5.6.4: 합성 잠금(자물쇠) 목록 — save 서브 필드 1개 (새 localStorage 키 0) */\n  if (!Array.isArray(s.locked)) s.locked = []; else s.locked = s.locked.filter(x => typeof x === 'string' && x !== 'karina');\n"
rep(old, new, 1)

# ---------------- 4. safety helpers + guard functions before renderSynthSheet ----------------
anchor = "/* 합성 시트 */\nfunction _synthResCard(res) {"
assert anchor in s
helpers = '''/* ═════════════ v5.6.4 — 합성 안전장치: 편성/원정/잠금 ON 영웅 자동 제외 + 리더·메인 6인 관계 영웅 경고 팝업 ═════════════
   · save.locked = 자물쇠(잠금) ON 동료 id 배열 (새 localStorage 키 0)
   · [4장 자동 선택] · [일괄 합성] 은 편성/원정/잠금(자물쇠) ON 영웅을 무조건 자동 제외 (core hook synthExcludeAvatar)
   · 합성 재료에 리더·메인 6인과 관계가 형성된 영웅이 포함되면 경고 팝업 → [관계 영웅 빼고 진행](추천) / [그대로 진행] / [취소] */
const TEST_GRANT_CHIPS = true;   /* v5.6.4 (#59722) TEST 원탭 지급 칩 — 출시 전 false 또는 testGrantChipsHtml/핸들러 삭제로 간편 제거 */
const LOCK_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>';
function compLocked(id) { return !!(save && Array.isArray(save.locked) && save.locked.indexOf(id) >= 0); }
function toggleCompLock(id) {
  if (!save || !id || id === 'karina') return false;
  if (!Array.isArray(save.locked)) save.locked = [];
  const i = save.locked.indexOf(id);
  if (i >= 0) save.locked.splice(i, 1); else save.locked.push(id);
  saveNow();
  return compLocked(id);
}
function lockBtnHtml(c) {
  if (!c || c.id === 'karina') return '';
  const on = compLocked(c.id);
  return '<button class="v56-btn lockbtn' + (on ? ' on' : '') + '" type="button" data-act="lock-comp" data-id="' + escHtml(c.id) + '" aria-pressed="' + on + '" title="잠금 ON 이면 자동 선택·일괄 합성에서 제외됩니다">' + LOCK_SVG + (on ? '잠금 ON' : '잠금') + '</button>';
}
function compSynthProtectReason(c) {
  if (!c) return null;
  if (c.id === 'karina') return '리더';
  if ((save.party || []).indexOf(c.id) >= 0 || mainPartyIds().indexOf(c.id) >= 0) return '편성';
  let ms = null; try { ms = pickMemberState(c.id); } catch (e) {}
  if (ms && ms.inExp) return '원정';
  if (ms && ms.fallen) return '전몰';
  if (ms && ms.injured) return '부상';
  if (compLocked(c.id)) return '잠금';
  return null;
}
function compSynthProtected(c) { return !!compSynthProtectReason(c); }
/* 대기함 아바타 = { rarity, name, compId, sid, key? } */
function synthAvProtectReason(av) {
  if (!av) return null;
  const c = av.compId ? compById(av.compId) : null;
  if (c) return compSynthProtectReason(c);
  if (av.compId && Array.isArray(save.party) && save.party.indexOf(av.compId) >= 0) return '편성';
  if (av.compId && compLocked(av.compId)) return '잠금';
  return null;
}
function synthAvKey(av) { if (!av) return null; if (av.key) return av.key; const c = av.compId ? compById(av.compId) : null; return c ? c.key : null; }
function synthMainRelFor(key) {
  try {
    const P = pickModule(); if (!P || !P.relationsAll || !key) return [];
    const mainKeys = { 'karina': 1 };
    for (const id of mainPartyIds()) { if (id === 'karina') continue; const c = compById(id); if (c) mainKeys[c.key] = 1; }
    for (const id of (save.party || [])) { const c = compById(id); if (c) mainKeys[c.key] = 1; }
    const rels = P.relationsAll(save) || [];
    return rels.filter(r => (r.aId === key && mainKeys[r.bId]) || (r.bId === key && mainKeys[r.aId]));
  } catch (e) { return []; }
}
function synthAvMainRelations(av) { return synthMainRelFor(synthAvKey(av)); }
function synthAvHasMainRelation(av) { return synthAvMainRelations(av).length > 0; }
function synthCompHasMainRelation(c) { return !!c && synthMainRelFor(c.key).length > 0; }

function testGrantChipsHtml() {
  if (!TEST_GRANT_CHIPS) return '';
  return '<div class="test-grant-row" id="testGrantRow"><span class="tg-lab">TEST</span>' +
    '<button class="v56-btn tg" type="button" data-act="test-grant-book">+매직 스킬북 200권</button>' +
    '<button class="v56-btn tg" type="button" data-act="test-grant-ticket">+소환권 200장</button></div>';
}
function testGrantMagicBooks(n) {
  try {
    if (!CS) return null;
    const want = n == null ? 200 : (Number(n) | 0);
    let id = null;
    try { id = CS.synth.bookIdOfGrade(1); } catch (e) {}
    if (!id) { const bs = CS.synth.bookCatalog ? CS.synth.bookCatalog() : []; const b1 = bs.find(x => x && x.grade === 1); if (b1) id = b1.id; }
    if (!id) return null;
    const c = CS.synth.addBook(id, want);
    saveNow();
    try { if (state.sheet === 'synth') renderSheet(); } catch (e) {}
    const b = CS.synth.bookOf(id) || {};
    toast('TEST — 매직 스킬북 +' + want + '권 (' + (b.name || id) + ' ' + c + '권)', 'gold');
    return { bookId: id, name: b.name || id, count: c, added: want };
  } catch (e) { return null; }
}
function testGrantSummonTickets(n) {
  try {
    const want = n == null ? 200 : (Number(n) | 0);
    if (typeof grantTickets === 'function') grantTickets(want, 'normal');
    saveNow();
    try { if (state.sheet === 'summon') renderSheet(); } catch (e) {}
    toast('TEST — 일반 소환권 +' + want + '장 (보유 ' + ticketCount('normal') + '장)', 'gold');
    return { tier: 'normal', added: want, have: ticketCount('normal') };
  } catch (e) { return null; }
}

/* ── 합성 관계 경고 팝업 ── */
function synthGuardOpen(kind, flagged) {
  state.synthWarn = { kind: kind, flagged: flagged.map(av => ({ sid: av.sid, name: av.name || ((GRADES[av.rarity] || {}).name || '영웅'), rels: synthAvMainRelations(av).map(r => ({ kind: r.kind, a: r.a, b: r.b })) })) };
  const el = document.getElementById('synthWarn'); if (!el) return;
  const list = document.getElementById('synthWarnList');
  if (list) list.innerHTML = state.synthWarn.flagged.map(f => '<span class="sw-chip">' + escHtml(f.name) + (f.rels.length ? ' · ' + escHtml(f.rels.map(r => r.kind).slice(0, 2).join('/')) : '') + '</span>').join('');
  el.hidden = false;
}
function synthGuardClose() { const el = document.getElementById('synthWarn'); if (el) el.hidden = true; state.synthWarn = null; }
function synthDoAvRun() {
  const r = CS && CS.synth.doAvatars();
  if (r && !r.ok) toast(r.reason === 'need4' ? '4장을 선택하세요' : (r.reason === 'dup' ? '중복 선택할 수 없습니다' : '합성할 수 없습니다'), '');
  saveNow(); updateHud(); renderSheet(); return r;
}
function synthBatchAvRun() {
  const sel = CS.synth.selection(); state.synthBatchBusy = true; let r = null;
  try { r = CS && CS.synth.batchAvatars(sel.avGrade, 10); } finally { state.synthBatchBusy = false; }
  if (r && !r.ok) toast('같은 등급 4장이 필요합니다', '');
  saveNow(); updateHud(); renderSheet(); return r;
}
function synthBatchPoolOfGrade(grade, excludeSids) {
  const box = CS.synth.boxByGrade(grade) || [];
  return box.filter(av => !synthAvProtectReason(av) && !(excludeSids && excludeSids[av.sid]));
}
function synthGuardResolve(act) {
  const w = state.synthWarn; if (!w) return false;
  if (act === 'cancel') { synthGuardClose(); renderSheet(); return true; }
  const flaggedSids = new Set(w.flagged.map(f => f.sid));
  if (act === 'exclude') {
    if (w.kind === 'do-av') {
      const sel0 = CS.synth.selection(); const keep = (sel0.selAv || []).filter(sid => !flaggedSids.has(sid));
      CS.synth.clearSelection();
      for (const sid of keep) CS.synth.pickAvatar(sid);
      if (keep.length < 4) {
        const box = CS.synth.boxByGrade(sel0.avGrade) || [];
        for (const av of box) {
          if (CS.synth.selection().selAv.length >= 4) break;
          if (flaggedSids.has(av.sid)) continue;
          if (synthAvProtectReason(av) || synthAvHasMainRelation(av)) continue;
          const r = CS.synth.pickAvatar(av.sid); if (!r || !r.ok) break;
        }
      }
      const nowSel = CS.synth.selection().selAv.length;
      synthGuardClose();
      if (nowSel < 4) { toast('관계 영웅을 빼고 남은 재료가 부족합니다 (' + nowSel + '/4)', ''); renderSheet(); return true; }
      synthDoAvRun(); return true;
    }
    state.synthExcludeSids = {}; flaggedSids.forEach(sid => { state.synthExcludeSids[sid] = 1; });
    synthGuardClose();
    try { synthBatchAvRun(); } finally { state.synthExcludeSids = null; }
    return true;
  }
  if (act === 'proceed') {
    synthGuardClose();
    if (w.kind === 'do-av') synthDoAvRun(); else synthBatchAvRun();
    return true;
  }
  return false;
}

/* 합성 시트 */
function _synthResCard(res) {'''
rep(anchor, helpers, 1)

# ---------------- 5. initCodexSynth hook ----------------
old = "      autoAssignAvatar: function (av) { return { placed: true, slot: 'owned', label: '보유 명단', msg: av && av.name }; },"
assert old in s
new = old + "\n      /* v5.6.4: 합성 안전장치 — 편성/원정/잠금(자물쇠) ON 영웅은 [4장 자동 선택]·[일괄 합성]에서 무조건 자동 제외 */\n      synthExcludeAvatar: function (av) { try { if (state.synthExcludeSids && av && state.synthExcludeSids[av.sid]) return true; return !!synthAvProtectReason(av); } catch (e) { return false; } },"
rep(old, new, 1)

# ---------------- 6. renderSynthSheet changes ----------------
old = "  let html = '';\n  const res = CS.synth.result(), batch = CS.synth.batch();"
assert old in s
new = "  let html = '';\n  if (TEST_GRANT_CHIPS) html += testGrantChipsHtml();   // v5.6.4 (#59722) TEST 원탭 지급 칩 (플래그로 간편 제거)\n  const res = CS.synth.result(), batch = CS.synth.batch();"
rep(old, new, 1)

old = "    html += '<div class=\"v56-note\">대기함 ' + box.length + '/80 — 같은 등급 4장을 골라 [합성하기] · [일괄 합성] 같은 등급 4장씩 최대 10회(40장). 실패 시 같은 등급 1장 반환 + 천장 +1. 성공 시 상위 등급 동료가 보유 명단에 합류합니다.</div>';"
assert old in s
new = "    html += '<div class=\"v56-note\">대기함 ' + box.length + '/80 — 같은 등급 4장을 골라 [합성하기] · [일괄 합성] 같은 등급 4장씩 최대 10회(40장). 실패 시 같은 등급 1장 반환 + 천장 +1. 성공 시 상위 등급 동료가 보유 명단에 합류합니다.<br>안전장치: 편성·원정·잠금 ON 영웅은 [4장 자동 선택]·[일괄 합성]에서 자동 제외 · 리더/메인 6인과 관계가 형성된 영웅이 포함되면 경고 팝업.</div>';"
rep(old, new, 1)

old = "    html += '<div class=\"v56-grid\">' + (box.length ? box.map(b => {\n      const G = GRADES[b.rarity] || { name: b.rarity, color: '#cfd6e2' };\n      return '<div class=\"v56-card' + (selSet.has(b.sid) ? ' on' : '') + '\" data-act=\"synth-pick-av\" data-sid=\"' + escHtml(b.sid) + '\" style=\"--gc:' + G.color + '\"><div class=\"nm\">' + escHtml(b.name || G.name) + '</div><div class=\"sub\">' + G.name + (b.compId ? ' · 보유 명단' : '') + '</div></div>';\n    }).join('') : '<div class=\"v56-note\">대기함이 비어 있습니다 — 아래 보유 동료를 [재료로 넣기]로 투입하세요.</div>') + '</div>';"
assert old in s
new = "    html += '<div class=\"v56-grid\">' + (box.length ? box.map(b => {\n      const G = GRADES[b.rarity] || { name: b.rarity, color: '#cfd6e2' };\n      const _pr = synthAvProtectReason(b); const _relS = synthAvHasMainRelation(b) ? ' · 관계' : '';\n      return '<div class=\"v56-card' + (selSet.has(b.sid) ? ' on' : '') + '\" data-act=\"synth-pick-av\" data-sid=\"' + escHtml(b.sid) + '\" style=\"--gc:' + G.color + '\"><div class=\"nm\">' + escHtml(b.name || G.name) + '</div><div class=\"sub\">' + G.name + (b.compId ? ' · 보유 명단' : '') + (_pr ? ' · 보호(' + _pr + ')' : '') + _relS + '</div></div>';\n    }).join('') : '<div class=\"v56-note\">대기함이 비어 있습니다 — 아래 보유 동료를 [재료로 넣기]로 투입하세요.</div>') + '</div>';"
rep(old, new, 1)

old = "    html += cands.length ? '<div class=\"v56-grid\">' + cands.map(c => {\n      const G = GRADES[c.grade] || { color: '#cfd6e2' };\n      return '<div class=\"v56-card\" style=\"--gc:' + G.color + '\"><div class=\"nm\">' + escHtml(c.name) + '</div><div class=\"sub\">' + G.name + ' Lv.' + c.lv + (save.party.indexOf(c.id) >= 0 ? ' · 편성' : '') + '</div>' +\n        '<div style=\"margin-top:4px\"><button class=\"v56-btn\" type=\"button\" data-act=\"synth-add-comp\" data-id=\"' + c.id + '\">재료로 넣기</button></div></div>';\n    }).join('') + '</div>' : '<div class=\"v56-note\">재료로 넣을 수 있는 동료가 없습니다.</div>';"
assert old in s
new = "    html += cands.length ? '<div class=\"v56-grid\">' + cands.map(c => {\n      const G = GRADES[c.grade] || { color: '#cfd6e2' };\n      const _pr = compSynthProtectReason(c); const _relS = synthCompHasMainRelation(c) ? ' · 관계' : '';\n      return '<div class=\"v56-card\" style=\"--gc:' + G.color + '\"><div class=\"nm\">' + escHtml(c.name) + '</div><div class=\"sub\">' + G.name + ' Lv.' + c.lv + (save.party.indexOf(c.id) >= 0 ? ' · 편성' : '') + (compLocked(c.id) ? ' · 잠금' : '') + _relS + '</div>' +\n        '<div style=\"margin-top:4px;display:flex;gap:4px;flex-wrap:wrap\"><button class=\"v56-btn\" type=\"button\" data-act=\"synth-add-comp\" data-id=\"' + c.id + '\"' + (_pr ? ' disabled' : '') + '>' + (_pr ? _pr + ' · 재료 불가' : '재료로 넣기') + '</button>' + lockBtnHtml(c) + '</div></div>';\n    }).join('') + '</div>' : '<div class=\"v56-note\">재료로 넣을 수 있는 동료가 없습니다.</div>';"
rep(old, new, 1)

# roster detail: lock button
old = "    '<div class=\"cdetail-line\">3D 모델 ' + MODELS[c.key].label + ' · 🎨 색조 <b>' + tint.name + '</b></div>' +\n    '</div>';"
assert old in s
new = "    '<div class=\"cdetail-line\">3D 모델 ' + MODELS[c.key].label + ' · 🎨 색조 <b>' + tint.name + '</b> · ' + lockBtnHtml(c) + '</div>' +\n    '</div>';"
rep(old, new, 1)

# summon sheet: test chips
old = "      '</div>';\n    const res = state.lastPull || [];"
assert old in s
new = "      '</div>';\n    if (TEST_GRANT_CHIPS) html = testGrantChipsHtml() + html;   // v5.6.4 (#59722) 소환 상단 TEST 원탭 지급 칩\n    const res = state.lastPull || [];"
rep(old, new, 1)

# ---------------- 7. v56SheetAct handlers ----------------
old = "  if (act === 'synth-fill-av') { CS && CS.synth.fillAvatars(); renderSheet(); return true; }"
assert old in s
new = "  if (act === 'synth-fill-av') { CS && CS.synth.fillAvatars(); const _n = (CS.synth.selection().selAv || []).length; if (_n < 4) toast('보호(편성·원정·잠금) 영웅을 제외한 자동 선택 재료가 부족합니다 (' + _n + '/4)', ''); renderSheet(); return true; }"
rep(old, new, 1)

old = """  if (act === 'synth-add-comp') {
    const c = compById(el.dataset.id);
    if (!c || c.id === 'karina') return true;
    const av = CS && CS.synth.addAvatar({ rarity: c.grade, name: c.name, compId: c.id });
    if (!av) { toast('합성 대기함이 가득 찼거나 이 등급은 재료로 넣을 수 없습니다', ''); return true; }
    save.owned = (save.owned || []).filter(x => x.id !== c.id);
    save.party = (save.party || []).filter(x => x !== c.id);
    saveNow(); rebuildParty(false); updateHud(); renderSheet();
    toast(c.name + ' — 합성 대기함 투입 (' + ((GRADES[c.grade] || {}).name || c.grade) + ')', 'teal');
    return true;
  }
  if (act === 'synth-do-av') { const r = CS && CS.synth.doAvatars(); if (r && !r.ok) toast(r.reason === 'need4' ? '4장을 선택하세요' : (r.reason === 'dup' ? '중복 선택할 수 없습니다' : '합성할 수 없습니다'), ''); saveNow(); updateHud(); renderSheet(); return true; }"""
assert old in s
new = """  if (act === 'lock-comp') {
    const c = compById(el.dataset.id);
    if (!c || c.id === 'karina') return true;
    const on = toggleCompLock(c.id);
    toast(c.name + ' — 잠금 ' + (on ? 'ON (자동 선택·일괄 합성에서 제외)' : 'OFF'), on ? 'gold' : '');
    renderSheet(); return true;
  }
  if (act === 'synth-add-comp') {
    const c = compById(el.dataset.id);
    if (!c || c.id === 'karina') return true;
    /* v5.6.4: 편성/원정/잠금 ON 영웅은 재료 투입 차단 */
    const _pr = compSynthProtectReason(c);
    if (_pr) { toast(c.name + ' — ' + _pr + ' 중인 동료는 합성 재료로 넣을 수 없습니다', ''); return true; }
    const av = CS && CS.synth.addAvatar({ rarity: c.grade, name: c.name, compId: c.id, key: c.key });
    if (!av) { toast('합성 대기함이 가득 찼거나 이 등급은 재료로 넣을 수 없습니다', ''); return true; }
    save.owned = (save.owned || []).filter(x => x.id !== c.id);
    save.party = (save.party || []).filter(x => x !== c.id);
    saveNow(); rebuildParty(false); updateHud(); renderSheet();
    toast(c.name + ' — 합성 대기함 투입 (' + ((GRADES[c.grade] || {}).name || c.grade) + ')', 'teal');
    return true;
  }
  if (act === 'synth-do-av') {
    /* v5.6.4: 관계 영웅 포함 시 경고 팝업 [관계 영웅 빼고 진행](추천) / [그대로 진행] / [취소] */
    const _sel = CS && CS.synth.selection();
    const _box = (CS && _sel) ? CS.synth.boxByGrade(_sel.avGrade) : [];
    const _avs = ((_sel && _sel.selAv) || []).map(sid => _box.find(x => x.sid === sid)).filter(Boolean);
    const _flagged = _avs.filter(synthAvHasMainRelation);
    if (_flagged.length) { synthGuardOpen('do-av', _flagged); return true; }
    synthDoAvRun(); return true;
  }"""
rep(old, new, 1)

old = "  if (act === 'synth-batch-av') { const sel = CS.synth.selection(); state.synthBatchBusy = true; let r = null; try { r = CS && CS.synth.batchAvatars(sel.avGrade, 10); } finally { state.synthBatchBusy = false; } if (r && !r.ok) toast('같은 등급 4장이 필요합니다', ''); saveNow(); updateHud(); renderSheet(); return true; }"
assert old in s
new = """  if (act === 'synth-batch-av') {
    /* v5.6.4: 일괄 합성 대상(보호 영웅 제외 풀) 중 관계 영웅 포함 시 경고 팝업 */
    const _sel = CS && CS.synth.selection();
    const _pool = _sel ? synthBatchPoolOfGrade(_sel.avGrade, state.synthExcludeSids) : [];
    const _useN = Math.min(40, Math.floor(_pool.length / 4) * 4);
    const _flagged = _pool.slice(0, _useN).filter(synthAvHasMainRelation);
    if (_flagged.length) { synthGuardOpen('batch-av', _flagged); return true; }
    synthBatchAvRun(); return true;
  }"""
rep(old, new, 1)

# test grant acts — prepend before quest acts
old = "  if (act === 'quest-char') { state.questChar = el.dataset.id; renderSheet(); return true; }"
assert old in s
new = "  /* v5.6.4 (#59722) TEST 원탭 지급 핸들러 — 플래그 TEST_GRANT_CHIPS 로 통째 제거 가능 */\n  if (act === 'test-grant-book') { testGrantMagicBooks(200); return true; }\n  if (act === 'test-grant-ticket') { testGrantSummonTickets(200); return true; }\n  if (act === 'quest-char') { state.questChar = el.dataset.id; renderSheet(); return true; }"
rep(old, new, 1)

# ---------------- 8. modal bindings in v56bind ----------------
old = "  const _scSkip = document.getElementById('scSkip');"
assert old in s
new = "  /* v5.6.4: 합성 관계 경고 팝업 버튼 */\n  const _swE = document.getElementById('btnSynthWarnExclude'), _swP = document.getElementById('btnSynthWarnProceed'), _swC = document.getElementById('btnSynthWarnCancel');\n  if (_swE) _swE.addEventListener('click', () => synthGuardResolve('exclude'));\n  if (_swP) _swP.addEventListener('click', () => synthGuardResolve('proceed'));\n  if (_swC) _swC.addEventListener('click', () => synthGuardResolve('cancel'));\n  const _scSkip = document.getElementById('scSkip');"
rep(old, new, 1)

# ---------------- 9. debug APIs ----------------
anchor = "  A.setAliveShader = (on) => { ISLAND_ALIVE.on = (on !== false); return ISLAND_ALIVE.on; };\n"
assert anchor in s
api = anchor + '''  /* v5.6.4 — 합성 안전장치 · 잠금 · TEST 칩검증 API */
  A.synthSafetyInfo = () => { const sel = CS ? CS.synth.selection() : null; const box = sel ? CS.synth.boxByGrade(sel.avGrade) : [];
    return { hasModule: !!CS, locked: (save && Array.isArray(save.locked)) ? save.locked.slice() : [],
      party: save ? (save.party || []).slice() : [], mainParty: mainPartyIds(),
      owned: (save ? save.owned : []).filter(c => c.id !== 'karina').map(c => ({ id: c.id, name: c.name, key: c.key, grade: c.grade, protect: compSynthProtectReason(c), locked: compLocked(c.id), relMain: synthCompHasMainRelation(c) })),
      box: box.map(av => ({ sid: av.sid, name: av.name || '', rarity: av.rarity, compId: av.compId || null, key: av.key || null, protect: synthAvProtectReason(av), relMain: synthAvHasMainRelation(av), rels: synthAvMainRelations(av).map(r => r.kind) })),
      fillAvail: box.filter(av => !synthAvProtectReason(av)).length, batchPool: box.filter(av => !synthAvProtectReason(av)).length,
      warn: state.synthWarn ? { kind: state.synthWarn.kind, flagged: state.synthWarn.flagged.map(f => f.name), n: state.synthWarn.flagged.length, open: !(document.getElementById('synthWarn') || {}).hidden } : null,
      warnHidden: document.getElementById('synthWarn') ? document.getElementById('synthWarn').hidden : null,
      warnText: document.getElementById('synthWarnText') ? document.getElementById('synthWarnText').textContent : null,
      warnButtons: ['btnSynthWarnExclude', 'btnSynthWarnProceed', 'btnSynthWarnCancel'].map(id => { const e = document.getElementById(id); return e ? e.textContent : null; }),
      testChips: document.querySelectorAll('#testGrantRow .tg').length, testFlag: TEST_GRANT_CHIPS,
      tickets: save ? { normal: save.tickets || 0, premium: save.ticketsG || 0, rare: save.ticketsR || 0 } : null,
      bookCounts: (() => { try { return CS ? CS.synth.bookGradeInfo().map(g => ({ grade: g.grade, total: g.total, spare: g.spare })) : null; } catch (e) { return null; } })() }; };
  A.debugLockComp = (id, on) => { const c = compById(id); if (!c || c.id === 'karina') return null; const cur = compLocked(c.id); if (on === undefined || !!on !== cur) { if (!Array.isArray(save.locked)) save.locked = []; const i = save.locked.indexOf(c.id); if (i >= 0) save.locked.splice(i, 1); else save.locked.push(c.id); saveNow(); } return { id: c.id, name: c.name, locked: compLocked(c.id), protect: compSynthProtectReason(c) }; };
  A.debugSynthAct = (act, data) => ({ ok: v56SheetAct(act, { dataset: data || {} }) });
  A.debugSynthAvFromOwned = (cid) => { const c = compById(cid); if (!c) return null; if (CS.synth.addAvatar) { /* same path as button */ } return v56SheetAct('synth-add-comp', { dataset: { id: cid } }); };
  A.debugSynthGiveBox = (sidCompPairs) => { const out = []; for (const [cid, grade] of (sidCompPairs || [])) { const c = compById(cid); const g = grade || (c && c.grade); const av = CS.synth.addAvatar({ rarity: g, name: c ? c.name : ('테스트' + cid), compId: c ? c.id : null, key: c ? c.key : null }); if (c) { save.owned = save.owned.filter(x => x.id !== c.id); save.party = (save.party || []).filter(x => x !== c.id); } if (av) out.push({ sid: av.sid, name: av.name, rarity: av.rarity, key: c ? c.key : null }); } saveNow(); return out; };
  A.debugSynthWarnAction = (act) => synthGuardResolve(act);
  A.debugSynthWarnState = () => ({ warn: state.synthWarn || null, hidden: document.getElementById('synthWarn') ? document.getElementById('synthWarn').hidden : null, text: document.getElementById('synthWarnText') ? document.getElementById('synthWarnText').textContent : null, list: Array.from(document.querySelectorAll('#synthWarnList .sw-chip')).map(e => e.textContent), buttons: ['btnSynthWarnExclude', 'btnSynthWarnProceed', 'btnSynthWarnCancel'].map(id => { const e = document.getElementById(id); return e ? e.textContent : null; }) });
  A.testGrant = (kind, n) => kind === 'book' ? testGrantMagicBooks(n) : (kind === 'ticket' ? testGrantSummonTickets(n) : null);
'''
rep(anchor, api, 1)

open(P, 'w', encoding='utf-8').write(s)
print('safety patch ok')

# ---------------- 10. core module: synthFillAvatars / synthBatchAvatars exclusion hook ----------------
CP = 'assets/jiu3d_codex_synth_core.js'
c = open(CP, encoding='utf-8').read()
old = "  function synthFillAvatars(grade) {\n    if (grade) UI.avGrade = grade;\n    var pool = boxByGrade(UI.avGrade || 'common');\n    UI.selAv = pool.slice(0, SYNTH_AV_COST).map(function (x) { return x.sid; });\n    return UI.selAv.slice();\n  }"
assert old in c
new = "  /* v5.6.4: 합성 안전장치 훅 — 편성/원정/잠금(자물쇠) ON 영웅은 자동 선택·일괄 합성에서 무조건 제외 */\n  function synthAvExcluded(av) {\n    var h = hook('synthExcludeAvatar');\n    if (typeof h !== 'function') return false;\n    try { return !!h(av); } catch (e) { return false; }\n  }\n  function synthFillAvatars(grade) {\n    if (grade) UI.avGrade = grade;\n    var pool = boxByGrade(UI.avGrade || 'common').filter(function (x) { return !synthAvExcluded(x); });\n    UI.selAv = pool.slice(0, SYNTH_AV_COST).map(function (x) { return x.sid; });\n    return UI.selAv.slice();\n  }"
c = c.replace(old, new, 1)
old = "      var avail = boxByGrade(grade).filter(function (x) { return !used[x.sid]; });"
assert old in c
new = "      var avail = boxByGrade(grade).filter(function (x) { return !used[x.sid] && !synthAvExcluded(x); });"
c = c.replace(old, new, 1)
open(CP, 'w', encoding='utf-8').write(c)
print('core patch ok')
