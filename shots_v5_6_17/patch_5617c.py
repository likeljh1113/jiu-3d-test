#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.17 패치 part3 — 아지트/[편성] 배선 · 합성 재료 일괄 넣기/관계 제외 · 세이렌 역수 · v5617 API"""
import sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
changes = []

def rep(old, new, label='', count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count}, found {n} :: {old[:160]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ═══════════════════ 1. 아지트 hooks + openHideoutRoom(mode) + partyState ═══════════════════
rep('''    pickResidents: function (n) { return hideoutPickResidents(n || 4); },
    makeRig: function (key) { return hideoutMakeRig(key); },
    poseIdle: function (rig, t, key) { try { poseKarina(rig.info, t, false, 0, 0, 0, 0, motionKindOf({ kind: key }), 1, 0, 0, 0); } catch (e) {} }
  } });
  try { HIDEOUT.ensureRoom(save); } catch (e) {}
}
function openHideoutRoom() {
  if (!HIDEOUT || !save) return false;
  try { if (typeof closeGearWheel === 'function') closeGearWheel(); } catch (e) {}
  try { if (typeof togglePotionPop === 'function') togglePotionPop(false); } catch (e) {}
  try { if (state.sheet) closeSheet(); } catch (e) {}
  try { if (state.ccOpen) closeCommandPanel(); } catch (e) {}
  const ok = HIDEOUT.open(renderer, window.THREE);
  state.agitRoomOpen = !!ok;
  return ok;
}''',
    '''    pickResidents: function (n) { return hideoutPickResidents(n || 4); },
    makeRig: function (key) { return hideoutMakeRig(key); },
    poseIdle: function (rig, t, key) { try { poseKarina(rig.info, t, false, 0, 0, 0, 0, motionKindOf({ kind: key }), 1, 0, 0, 0); } catch (e) {} },
    /* v5.6.17: [편성] → 아지트 직결 하단 슬림 편성 바 (리더 + 동료 1명 · PARTY_MAX=1 유지) */
    partyState: function () { return v5617PartyState(); },
    autoFillParty: function (by) { try { return v5616AutoFillParty(by); } catch (e) { return { ok: false, reason: 'error' }; } },
    openPartySheet: function () { try { closeHideoutRoom(); openSheet('party'); } catch (e) {} }
  } });
  try { HIDEOUT.ensureRoom(save); } catch (e) {}
}
function v5617PartyState() {
  const ldr = (typeof compById === 'function') ? compById('karina') : null;
  const cid = (save && save.party) ? save.party[0] : null;
  const c = cid ? compById(cid) : null;
  const pack = (x, role) => x ? { id: x.id, name: x.name, lv: x.lv || 1, key: x.key || null, gradeName: (GRADES[x.grade] || {}).name || x.grade || '', gradeColor: (GRADES[x.grade] || {}).color || '#cfd6e2', combatPower: x.combatPower || 0, role: role } : null;
  return { leader: pack(ldr, 'leader'), companion: pack(c, 'companion'), partyMax: PARTY_MAX, partyCount: (typeof mainPartyIds === 'function' ? mainPartyIds().length : 1) };
}
function openHideoutRoom(opts) {
  if (!HIDEOUT || !save) return false;
  try { if (typeof closeGearWheel === 'function') closeGearWheel(); } catch (e) {}
  try { if (typeof togglePotionPop === 'function') togglePotionPop(false); } catch (e) {}
  try { if (state.sheet) closeSheet(); } catch (e) {}
  try { if (state.ccOpen) closeCommandPanel(); } catch (e) {}
  const ok = HIDEOUT.open(renderer, window.THREE, { mode: (opts && opts.mode === 'party') ? 'party' : 'home' });
  state.agitRoomOpen = !!ok;
  return ok;
}''', 'hideout-hooks-partyState')

# ═══════════════════ 2. [편성] 버튼 → 아지트 직결 (#65767) ═══════════════════
rep("btnParty.addEventListener('click', () => openSheet('party'));",
    """/* v5.6.17 (#65767): [편성] 버튼 진입 시 고퀄 아지트 무대 + 하단 슬림 편성 바 직결 (상세 목록 토글 → 기존 편성 시트) */
btnParty.addEventListener('click', () => { let ok = false; try { ok = openHideoutRoom({ mode: 'party' }); } catch (e) { v56Err('partyHideoutOpen', e); } if (!ok) openSheet('party'); });""", 'btnParty-hideout')

# ═══════════════════ 3. 바인딩 (편성 바 · 상주 카드 · 관계 확인 팝업) ═══════════════════
rep('''  const _hoPanel = document.getElementById('agitRoomPanel');
  if (_hoPanel) _hoPanel.addEventListener('click', (e) => { try { if (HIDEOUT) HIDEOUT.onPanelClick(e); } catch (err) {} });''',
    '''  const _hoPanel = document.getElementById('agitRoomPanel');
  if (_hoPanel) _hoPanel.addEventListener('click', (e) => { try { if (HIDEOUT) HIDEOUT.onPanelClick(e); } catch (err) {} });
  /* v5.6.17: 아지트 하단 슬림 편성 바 · 상주 6인 카드 탭 → 통합 영웅 프로필 */
  const _hoPartyBar = document.getElementById('agitPartyBar');
  if (_hoPartyBar) _hoPartyBar.addEventListener('click', (e) => { try { if (HIDEOUT) HIDEOUT.onPartyBarClick(e); } catch (err) {} });
  const _hoResidents = document.getElementById('agitResidents');
  if (_hoResidents) _hoResidents.addEventListener('click', (e) => {
    const card = e.target && e.target.closest ? e.target.closest('.hr-rcard') : null;
    if (card && card.dataset && card.dataset.cid) { try { v5616OpenHeroProfile(card.dataset.cid, false); } catch (err) {} }
  });''', 'bind-partybar')

rep('''  const _swE = document.getElementById('btnSynthWarnExclude'), _swP = document.getElementById('btnSynthWarnProceed'), _swC = document.getElementById('btnSynthWarnCancel');
  if (_swE) _swE.addEventListener('click', () => synthGuardResolve('exclude'));
  if (_swP) _swP.addEventListener('click', () => synthGuardResolve('proceed'));
  if (_swC) _swC.addEventListener('click', () => synthGuardResolve('cancel'));''',
    '''  const _swE = document.getElementById('btnSynthWarnExclude'), _swP = document.getElementById('btnSynthWarnProceed'), _swC = document.getElementById('btnSynthWarnCancel');
  if (_swE) _swE.addEventListener('click', () => synthGuardResolve('exclude'));
  if (_swP) _swP.addEventListener('click', () => synthGuardResolve('proceed'));
  if (_swC) _swC.addEventListener('click', () => synthGuardResolve('cancel'));
  /* v5.6.17: [재료 일괄 넣기] 관계 형성 영웅 포함 확인 팝업 (관계 형성 제외 체크 해제 시 1회) */
  const _srOk = document.getElementById('btnSynthRelOk'), _srNo = document.getElementById('btnSynthRelCancel');
  if (_srOk) _srOk.addEventListener('click', () => synthRelConfirmResolve('ok'));
  if (_srNo) _srNo.addEventListener('click', () => synthRelConfirmResolve('cancel'));''', 'bind-relconfirm')

# ═══════════════════ 4. 합성 시트 UI — [재료 일괄 넣기] + [✓] 관계 형성 제외 ═══════════════════
rep('''    html += '<div class="v56-note">대기함 ' + box.length + '/80 — 같은 등급 4장을 골라 [합성하기] · [일괄 합성] 같은 등급 4장씩 최대 10회(40장). 실패 시 같은 등급 1장 반환 + 천장 +1. 성공 시 상위 등급 동료가 보유 명단에 합류합니다.<br>안전장치: 편성·원정·잠금 ON 영웅은 [4장 자동 선택]·[일괄 합성]에서 자동 제외 · 리더/메인 6인과 관계가 형성된 영웅이 포함되면 경고 팝업.</div>';''',
    '''    const _relEx = v5617SynthRelExcluded();
    html += '<div class="v56-note">대기함 ' + box.length + '/80 — 같은 등급 4장을 골라 [합성하기] · [일괄 합성] 같은 등급 4장씩 최대 10회(40장). 실패 시 같은 등급 1장 반환 + 천장 +1. 성공 시 상위 등급 동료가 보유 명단에 합류합니다.<br>안전장치: 편성·원정·잠금 ON 영웅은 [재료 일괄 넣기]·[4장 자동 선택]·[일괄 합성]에서 자동 제외 · <b>[✓] 관계 형성 제외</b> 기본 ON(해제 시 «관계 형성된 영웅 N명 포함됩니다» 확인 팝업 1회) · 합성 재료에 관계 영웅이 포함되면 경고 팝업.</div>';''', 'synth-note-av')

rep('''      '<button class="v56-btn" type="button" data-act="synth-fill-av">4장 자동 선택</button>' +
      '<button class="v56-btn" type="button" data-act="synth-clear">선택 해제</button>' +
      '<button class="v56-btn" type="button" data-act="synth-batch-av"' + (box.length >= 4 ? '' : ' disabled') + '>일괄 합성 ' + Math.min(10, Math.floor(box.length / 4)) + '회 · ' + Math.min(40, Math.floor(box.length / 4) * 4) + '장</button></div>';''',
    '''      '<button class="v56-btn gold" type="button" data-act="synth-add-all-av" id="synthAddAllAvBtn">재료 일괄 넣기</button>' +
      '<button class="v56-btn" type="button" data-act="synth-fill-av">4장 자동 선택</button>' +
      '<button class="v56-btn" type="button" data-act="synth-clear">선택 해제</button>' +
      '<button class="v56-btn" type="button" data-act="synth-batch-av"' + (box.length >= 4 ? '' : ' disabled') + '>일괄 합성 ' + Math.min(10, Math.floor(box.length / 4)) + '회 · ' + Math.min(40, Math.floor(box.length / 4) * 4) + '장</button>' +
      '<button class="v56-btn relchk' + (_relEx ? ' on' : '') + '" type="button" id="synthRelExcludeBtn" data-act="synth-toggle-rel" aria-pressed="' + (_relEx ? 'true' : 'false') + '">' + (_relEx ? '✓' : '□') + ' 관계 형성 제외</button></div>';''', 'synth-actions-av')

rep('''      '<button class="v56-btn" type="button" data-act="synth-fill-bk">3권 자동 선택</button>' +
      '<button class="v56-btn" type="button" data-act="synth-clear">선택 해제</button>' +
      '<button class="v56-btn" type="button" data-act="synth-batch-bk"' + (gi.spare >= 3 ? '' : ' disabled') + '>일괄 합성 ' + Math.min(10, Math.floor(gi.spare / 3)) + '회 · ' + Math.min(30, Math.floor(gi.spare / 3) * 3) + '권</button></div>';''',
    '''      '<button class="v56-btn gold" type="button" data-act="synth-add-all-bk" id="synthAddAllBkBtn">재료 일괄 넣기</button>' +
      '<button class="v56-btn" type="button" data-act="synth-fill-bk">3권 자동 선택</button>' +
      '<button class="v56-btn" type="button" data-act="synth-clear">선택 해제</button>' +
      '<button class="v56-btn" type="button" data-act="synth-batch-bk"' + (gi.spare >= 3 ? '' : ' disabled') + '>일괄 합성 ' + Math.min(10, Math.floor(gi.spare / 3)) + '회 · ' + Math.min(30, Math.floor(gi.spare / 3) * 3) + '권</button>' +
      '<button class="v56-btn relchk' + (v5617SynthRelExcluded() ? ' on' : '') + '" type="button" id="synthRelExcludeBtnBk" data-act="synth-toggle-rel" aria-pressed="' + (v5617SynthRelExcluded() ? 'true' : 'false') + '">' + (v5617SynthRelExcluded() ? '✓' : '□') + ' 관계 형성 제외</button></div>';''', 'synth-actions-bk')

# ═══════════════════ 5. 합성 핸들러 — 일괄 넣기 · 관계 제외 토글 · 자동 선택/일괄 합성 필터 ═══════════════════
rep('''  if (act === 'synth-fill-av') { CS && CS.synth.fillAvatars(); const _n = (CS.synth.selection().selAv || []).length; if (_n < 4) toast('보호(편성·원정·잠금) 영웅을 제외한 자동 선택 재료가 부족합니다 (' + _n + '/4)', ''); renderSheet(); return true; }
  if (act === 'synth-fill-bk') { CS && CS.synth.fillBooks(); renderSheet(); return true; }''',
    '''  if (act === 'synth-fill-av') {
    CS && CS.synth.fillAvatars();
    /* v5.6.17: [✓] 관계 형성 제외 ON 이면 자동 선택에서도 리더/메인과 관계 형성된 영웅 제외 */
    if (v5617SynthRelExcluded()) {
      const _s0 = CS.synth.selection(); const _bx0 = CS.synth.boxByGrade(_s0.avGrade);
      const keep = (_s0.selAv || []).filter(sid => { const av = _bx0.find(x => x.sid === sid); return av && !synthAvHasMainRelation(av); });
      CS.synth.clearSelection();
      for (const sid of keep) CS.synth.pickAvatar(sid);
      for (const av of _bx0) { if (CS.synth.selection().selAv.length >= 4) break; if (synthAvProtectReason(av) || synthAvHasMainRelation(av)) continue; if (CS.synth.selection().selAv.indexOf(av.sid) >= 0) continue; const rr = CS.synth.pickAvatar(av.sid); if (!rr || !rr.ok) break; }
    }
    const _n = (CS.synth.selection().selAv || []).length; if (_n < 4) toast('보호(편성·원정·잠금' + (v5617SynthRelExcluded() ? '·관계' : '') + ') 영웅을 제외한 자동 선택 재료가 부족합니다 (' + _n + '/4)', ''); renderSheet(); return true;
  }
  if (act === 'synth-fill-bk') { CS && CS.synth.fillBooks(); renderSheet(); return true; }
  if (act === 'synth-toggle-rel') {
    /* v5.6.17 (#66186 · #66195 · #66199): [✓] 관계 형성 제외 체크박스 — 기본 ON */
    state.synthRelExclude = !(state.synthRelExclude !== false);
    toast('관계 형성 제외 — ' + (state.synthRelExclude ? 'ON (리더·메인과 관계 형성된 영웅 자동 제외)' : 'OFF (관계 형성 영웅도 재료 포함)'), state.synthRelExclude ? 'gold' : '');
    renderSheet(); return true;
  }
  if (act === 'synth-add-all-av') { const r = v5617SynthAddAllAvatars(); state.lastSynthAddAll = Object.assign({ at: Date.now(), kind: 'av' }, r || {}); return true; }
  if (act === 'synth-add-all-bk') {
    /* v5.6.17: 스킬북 [재료 일괄 넣기] — 선택 등급의 여분 스킬북 3권 자동 선택 */
    CS && CS.synth.fillBooks(); const _sb = (CS.synth.selection().selBk || []).length;
    state.lastSynthAddAll = { at: Date.now(), kind: 'bk', added: _sb, sel: (CS.synth.selection().selBk || []).slice() };
    toast(_sb >= 3 ? '재료 일괄 넣기 — 여분 스킬북 3권 선택' : ('여분 스킬북이 부족합니다 (' + _sb + '/3)'), _sb >= 3 ? 'teal' : '');
    renderSheet(); return true;
  }''', 'synth-handlers-fill')

rep('''  if (act === 'synth-batch-av') {
    /* v5.6.4: 일괄 합성 대상(보호 영웅 제외 풀) 중 관계 영웅 포함 시 경고 팝업 */
    const _sel = CS && CS.synth.selection();
    const _pool = _sel ? synthBatchPoolOfGrade(_sel.avGrade, state.synthExcludeSids) : [];
    const _useN = Math.min(40, Math.floor(_pool.length / 4) * 4);
    const _flagged = _pool.slice(0, _useN).filter(synthAvHasMainRelation);
    if (_flagged.length) { synthGuardOpen('batch-av', _flagged); return true; }
    synthBatchAvRun(); return true;
  }''',
    '''  if (act === 'synth-batch-av') {
    /* v5.6.4: 일괄 합성 대상(보호 영웅 제외 풀) 중 관계 영웅 포함 시 경고 팝업
       v5.6.17: [✓] 관계 형성 제외 ON 이면 관계 영웅을 일괄 합성 풀에서도 자동 제외 */
    const _sel = CS && CS.synth.selection();
    const _relOn = v5617SynthRelExcluded();
    const _pool = _sel ? synthBatchPoolOfGrade(_sel.avGrade, state.synthExcludeSids) : [];
    const _pool2 = _relOn ? _pool.filter(av => !synthAvHasMainRelation(av)) : _pool;
    const _useN = Math.min(40, Math.floor(_pool2.length / 4) * 4);
    const _flagged = _pool2.slice(0, _useN).filter(synthAvHasMainRelation);
    if (_flagged.length) { synthGuardOpen('batch-av', _flagged); return true; }
    if (_relOn) {
      const ex = Object.assign({}, state.synthExcludeSids || {});
      for (const av of _pool) if (synthAvHasMainRelation(av)) ex[av.sid] = 1;
      try { state.synthExcludeSids = ex; synthBatchAvRun(); } finally { state.synthExcludeSids = null; }
      return true;
    }
    synthBatchAvRun(); return true;
  }''', 'synth-handler-batch')

# ═══════════════════ 6. 합성 헬퍼 함수 (v5617Synth* · synthRelConfirm*) ═══════════════════
rep('''/* 합성 시트 */
function _synthResCard(res) {''',
    '''/* ═════════════ v5.6.17 (#66175 · #66186 · #66195 · #66199) — [재료 일괄 넣기] + [✓] 관계 형성 제외 (기본 ON) ═════════════
   · 같은 등급 잉여 동료를 1탭으로 합성 대기함에 일괄 등록 (80칸 상한)
   · 잠금 · 편성 · 원정 · 전몰 · 부상 자동 제외 (compSynthProtectReason)
   · [✓] 관계 형성 제외 기본 ON — 리더/메인과 관계가 형성된 영웅 자동 제외 · 체크 해제하고 넣을 때만 «관계 형성된 영웅 N명 포함됩니다» 확인 팝업 1회 */
const SYNTH_BOX_MAX_V5617 = 80;
function v5617SynthRelExcluded() { return (typeof state !== 'undefined' && state) ? (state.synthRelExclude !== false) : true; }
function synthRelConfirmOpen(grade, n) {
  const el = document.getElementById('synthRelConfirm'); if (!el) return false;
  state.synthRelConfirm = { grade: grade, n: n, at: Date.now() };
  const t = document.getElementById('synthRelConfirmText');
  if (t) t.textContent = '관계 형성된 영웅 ' + n + '명 포함됩니다 — 그래도 재료로 일괄 등록할까요? (관계가 사라질 수 있습니다)';
  el.hidden = false;
  return true;
}
function synthRelConfirmClose() { const el = document.getElementById('synthRelConfirm'); if (el) el.hidden = true; state.synthRelConfirm = null; }
function synthRelConfirmResolve(act) {
  const c = state.synthRelConfirm; if (!c) return false;
  const grade = c.grade;
  synthRelConfirmClose();
  if (act === 'ok') { state.synthRelConfirmConfirmed = { at: Date.now(), grade: grade, n: c.n }; try { CS.synth.setAvGrade(grade); } catch (e) {} return v5617SynthAddAllAvatars(true); }
  try { renderSheet(); } catch (e) {}
  return true;
}
function v5617SynthAddAllAvatars(confirmed) {
  if (!CS || !save) return { ok: false, reason: 'no_module' };
  const sel = CS.synth.selection(); const grade = sel.avGrade || 'common';
  const relEx = v5617SynthRelExcluded();
  const allBox = CS.synth.boxByGrade();
  const room = Math.max(0, SYNTH_BOX_MAX_V5617 - allBox.length);
  const pool = [];
  for (const c of (save.owned || [])) {
    if (!c || c.id === 'karina' || c.grade !== grade) continue;
    if (compSynthProtectReason(c)) continue;   /* 잠금 · 편성 · 원정 · 전몰 · 부상 자동 제외 */
    pool.push(c);
  }
  const relOnes = pool.filter(c => synthCompHasMainRelation(c));
  if (!relEx && relOnes.length && !confirmed) { synthRelConfirmOpen(grade, relOnes.length); return { ok: false, needConfirm: true, relCount: relOnes.length, grade: grade }; }
  const cands = relEx ? pool.filter(c => !synthCompHasMainRelation(c)) : pool;
  const take = cands.slice(0, room);
  let added = 0; const names = [];
  for (const c of take) {
    const av = CS.synth.addAvatar({ rarity: c.grade, name: c.name, compId: c.id, key: c.key });
    if (!av) break;
    save.owned = (save.owned || []).filter(x => x.id !== c.id);
    save.party = (save.party || []).filter(x => x !== c.id);
    added++; names.push(c.name);
  }
  saveNow(); try { rebuildParty(false); } catch (e) {} updateHud();
  try { if (state.sheet === 'synth') renderSheet(); } catch (e) {}
  const gname = (GRADES[grade] || {}).name || grade;
  if (added) toast('재료 일괄 넣기 — ' + gname + ' ' + added + '명 대기함 등록' + (relEx && relOnes.length ? (' (관계 형성 ' + relOnes.length + '명 제외)') : (confirmed ? ' (관계 영웅 포함 확인)' : '')), 'teal');
  else toast(room <= 0 ? '합성 대기함이 가득 찼습니다 (80/80)' : ('넣을 수 있는 같은 등급 동료가 없습니다' + (relEx && relOnes.length ? (' — 관계 형성 ' + relOnes.length + '명 제외됨') : '')), '');
  return { ok: added > 0, added: added, names: names, grade: grade, gradeName: gname, relExclude: relEx, relCount: relOnes.length, excludedByRel: relEx ? relOnes.length : 0, room: room, pool: pool.length, confirmed: !!confirmed };
}

/* 합성 시트 */
function _synthResCard(res) {''', 'synth-helpers')

# ═══════════════════ 7. 세이렌 3D 쌍단검 역수(reverse-grip) 그립 (#65959 · #66291) ═══════════════════
rep('''  jAttr.needsUpdate = true; wAttr.needsUpdate = true;
  info.daggerRigid = { L: rigidL, R: rigidR, total: rigidL + rigidR };
  return fixed;
}''',
    '''  jAttr.needsUpdate = true; wAttr.needsUpdate = true;
  info.daggerRigid = { L: rigidL, R: rigidR, total: rigidL + rigidR };
  /* v5.6.17 (#65959 · #66291): 세이렌 쌍단검 역수(reverse-grip) 그립 — 손 본에 100% 고정된 단검 정점만 손바닥 중심 기준으로 회전 */
  try { const rg = rotateSeirenDaggersReverse(info); info.seirenReverseGrip = rg; info.daggerRigid.reverseGrip = rg; } catch (e) { info.seirenReverseGrip = { error: String((e && e.message) || e) }; }
  return fixed;
}

/* ───────────── v5.6.17 세이렌 쌍단검 역수(reverse-grip) — Three.js 지오메트리 회전 (0 크레딧) ─────────────
   · 원본 GLB 단검은 손 본에 100% 강체 고정(위 규칙) → 바인드 포즈에서 손바닥 중심을 축으로 단검 정점(손바닥 반경 밖)을
     한 번에 회전시킨다. 칼날 방향 d(바깥·앞) → 목표 t(손목 아래·뒤 = 아래+뒤) 로 setFromUnitVectors 최단 회전.
   · 회전 후에도 단검은 같은 손 본에 강체로 따라다니며, 포즈 애니메이션에서 칼날이 손목 아래·뒤를 향한다 (fb_seiren_v2 역수 그립).
   · 손바닥 피부(반경 ≤ 0.052)는 건드리지 않는다 — 손가락·손등 원형 보존. */
function rotateSeirenDaggersReverse(info) {
  const sm = info && info.skinned; if (!sm || !sm.geometry) return null;
  const geo = sm.geometry; const pos = geo.attributes.position, nrm = geo.attributes.normal;
  const jAttr = geo.attributes.skinIndex, wAttr = geo.attributes.skinWeight;
  if (!pos || !jAttr || !wAttr) return null;
  const bones = sm.skeleton.bones;
  const strip = n => String(n || '').replace(/^mixamorig[:_]?/i, '');
  const idxOf = name => bones.findIndex(b => strip(b.name) === name);
  const iLH = idxOf('LeftHand'), iRH = idxOf('RightHand');
  if (iLH < 0 || iRH < 0) return null;
  info.root.updateMatrixWorld(true);
  const rootInv = new THREE.Matrix4().copy(info.root.matrixWorld).invert();
  function handBindPos(name) {
    const b = info.bones[name]; if (!b) return null;
    const m = new THREE.Matrix4().multiplyMatrices(rootInv, b.matrixWorld);
    return new THREE.Vector3().setFromMatrixPosition(m);
  }
  const hL = handBindPos('LeftHand'), hR = handBindPos('RightHand'); if (!hL || !hR) return null;
  const sideOf = new Int8Array(pos.count);   // 1 = Left, -1 = Right, 0 = not hand
  const handOf = function (i) {
    for (let k = 0; k < 4; k++) {
      const w = _attrGet(wAttr, i, k); if (w <= 0) continue;
      const bi = _attrGet(jAttr, i, k);
      if (bi === iLH && w >= 0.5) return 1;
      if (bi === iRH && w >= 0.5) return -1;
    }
    return 0;
  };
  const perSide = { 1: { idx: [], pivot: new THREE.Vector3(), d: new THREE.Vector3(), t: new THREE.Vector3(0.12, -0.90, -0.42).normalize(), q: new THREE.Quaternion(), n: 0, rotated: 0, angle: 0, pivotTmp: new THREE.Vector3() },
                    '-1': { idx: [], pivot: new THREE.Vector3(), d: new THREE.Vector3(), t: new THREE.Vector3(-0.12, -0.90, -0.42).normalize(), q: new THREE.Quaternion(), n: 0, rotated: 0, angle: 0, pivotTmp: new THREE.Vector3() } };
  for (let i = 0; i < pos.count; i++) {
    const sd = handOf(i); if (!sd) continue;
    sideOf[i] = sd; perSide[sd].idx.push(i);
  }
  /* 바인드 공간 손 위치 → 손바닥 중심(손 뼈 0.07m 이내 정점 평균) 추정 */
  for (const sd of [1, -1]) {
    const P = perSide[sd]; const h = sd === 1 ? hL : hR;
    const c = new THREE.Vector3(); let cn = 0;
    const v = new THREE.Vector3();
    for (const i of P.idx) { v.set(pos.getX(i), pos.getY(i), pos.getZ(i)); if (v.distanceTo(h) <= 0.075) { c.add(v); cn++; } }
    if (!cn) continue;
    c.multiplyScalar(1 / cn); P.pivot.copy(c);
  }
  /* 단검(손바닥 중심 0.045m 밖) 정점 분류 & 칼날 방향 d = normalize(먼 정점 평균 − 손바닥 중심) */
  for (const sd of [1, -1]) {
    const P = perSide[sd]; const pd = P.pivot; const v = new THREE.Vector3();
    const far = new THREE.Vector3(); let fn = 0;
    for (const i of P.idx) {
      v.set(pos.getX(i), pos.getY(i), pos.getZ(i));
      const dist = v.distanceTo(pd);
      if (dist > 0.045) P.n++;
      if (dist > 0.12) { far.add(v); fn++; }
    }
    if (!fn) continue;
    far.multiplyScalar(1 / fn);
    P.d.copy(far).sub(pd).normalize();
    P.q.setFromUnitVectors(P.d, P.t);
    P.angle = +(2 * Math.acos(Math.max(-1, Math.min(1, P.q.w))) * 180 / Math.PI).toFixed(2);
  }
  /* 손바닥 중심 기준 회전 적용 (위치 + 노멀) */
  for (const sd of [1, -1]) {
    const P = perSide[sd]; const pd = P.pivot, v = new THREE.Vector3(), nv = new THREE.Vector3();
    for (const i of P.idx) {
      v.set(pos.getX(i), pos.getY(i), pos.getZ(i));
      if (v.distanceTo(pd) <= 0.045) continue;   // 손바닥·손등 피부는 보존
      v.sub(pd).applyQuaternion(P.q).add(pd);
      pos.setXYZ(i, v.x, v.y, v.z);
      if (nrm) { nv.set(nrm.getX(i), nrm.getY(i), nrm.getZ(i)).applyQuaternion(P.q); nrm.setXYZ(i, nv.x, nv.y, nv.z); }
      P.rotated++;
    }
  }
  pos.needsUpdate = true; if (nrm) nrm.needsUpdate = true;
  try { geo.computeBoundingSphere(); geo.computeBoundingBox(); } catch (e) {}
  return {
    grip: 'reverse', method: 'geometry-rigid-rotation', handBones: ['LeftHand', 'RightHand'],
    L: { handVerts: perSide[1].idx.length, rotated: perSide[1].rotated, angleDeg: perSide[1].angle, pivot: perSide[1].pivot.toArray().map(x => +x.toFixed(3)), bladeDirOld: perSide[1].d.toArray().map(x => +x.toFixed(3)), bladeDirNew: perSide[1].t.toArray().map(x => +x.toFixed(3)) },
    R: { handVerts: perSide[-1].idx.length, rotated: perSide[-1].rotated, angleDeg: perSide[-1].angle, pivot: perSide[-1].pivot.toArray().map(x => +x.toFixed(3)), bladeDirOld: perSide[-1].d.toArray().map(x => +x.toFixed(3)), bladeDirNew: perSide[-1].t.toArray().map(x => +x.toFixed(3)) }
  };
}''', 'seiren-reverse-grip')

# ═══════════════════ 8. v5616.hideout API — 새 아지트 모듈 호환 보강 + v5617 API ═══════════════════
rep('''\nboot();\n})();\n</script>\n</body>\n</html>''',
    '''\ntry { v5617SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5617Api:' + (e && e.message)); } catch (e2) {} }\nboot();\n})();\n</script>\n</body>\n</html>''', 'boot-call-v5617')

rep('''/* ── 5. 검증·디버그 API ── */
function v5616SetupApi(A) {''',
    '''/* ═════════════ v5.6.17 — 아지트 15평 고퀄 무대 · [편성] 직결 · 결투 3종 규칙 · 합성 스포일러 금지/일괄 넣기 · 세이렌 역수 · 히든 3인 누끼 v2 ═════════════ */
function v5617SetupApi(A) {
  A.v5617 = {
    version: 'v5.6.17',
    info: () => ({
      version: 'v5.6.17', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
      scripts: Array.from(document.querySelectorAll('script[src*="hideout"]')).map(x => x.getAttribute('src')),
      hasHideout: !!HIDEOUT, hideout: HIDEOUT ? HIDEOUT.info() : null,
      cutoutVer: (window.CATHEDRAL_2D_V5614 ? window.CATHEDRAL_2D_V5614.ASSET_VER : null),
      cutoutUrls: { seiren: (window.CATHEDRAL_2D_V5614 ? window.CATHEDRAL_2D_V5614.cutoutUrl('seiren') : null), karina: (window.CATHEDRAL_2D_V5614 ? window.CATHEDRAL_2D_V5614.cutoutUrl('karina') : null), sword_saint_v4: (window.CATHEDRAL_2D_V5614 ? window.CATHEDRAL_2D_V5614.cutoutUrl('sword_saint_v4') : null) },
      statline: (() => { const el = document.getElementById('msStatLine'); if (!el) return null; const cs = getComputedStyle(el); return { bg: cs.backgroundColor, bgImage: cs.backgroundImage, border: cs.borderTopWidth + ' ' + cs.borderTopStyle + ' ' + cs.borderTopColor, shadow: cs.boxShadow, textShadow: cs.textShadow, rect: (() => { const r = el.getBoundingClientRect(); return { w: +r.width.toFixed(1), h: +r.height.toFixed(1), t: +r.top.toFixed(1), l: +r.left.toFixed(1) }; })() }; })(),
      miniLv: (() => { const el = document.getElementById('msLv'); return el ? el.textContent : null; })(),
      partyBar: (() => { const el = document.getElementById('agitPartyBar'); return el ? { hidden: !!el.hidden, text: el.innerText.replace(/\\s+/g, ' ').trim() } : null; })()
    }),
    hideout: {
      open: (mode) => openHideoutRoom({ mode: mode === 'party' ? 'party' : 'home' }),
      openParty: () => openHideoutRoom({ mode: 'party' }),
      close: () => closeHideoutRoom(),
      isOpen: () => !!(HIDEOUT && HIDEOUT.isOpen()),
      info: () => (HIDEOUT ? HIDEOUT.info() : null),
      snapshot: () => (HIDEOUT && save ? HIDEOUT.snapshot(save, Date.now()) : null),
      setTier: (n) => { if (!HIDEOUT) return null; const t = HIDEOUT.setTier(save, n); try { HIDEOUT.applyTier(t); HIDEOUT.renderHud(); } catch (e) {} saveNow(); return t; },
      giveLumen: (n) => { save.lumen = (save.lumen || 0) + (Number(n) || 0); saveNow(); updateHud(); if (HIDEOUT) HIDEOUT.renderHud(); return save.lumen; },
      upgrade: () => { if (!HIDEOUT) return null; const r = HIDEOUT.upgrade(save); if (r.ok) { saveNow(); updateHud(); HIDEOUT.applyTier(r.tier); HIDEOUT.renderHud(); } return r; },
      partyAuto: (by) => { const r = v5616AutoFillParty(by); try { if (HIDEOUT && HIDEOUT.isOpen()) HIDEOUT.renderHud(); } catch (e) {} return r; },
      setMode: (m) => (HIDEOUT ? HIDEOUT.setMode(m) : null),
      applyResidentExp: (e) => v5616ApplyResidentExp(e),
      residents: () => (HIDEOUT && save ? HIDEOUT.residentsOf(save).map(c => ({ id: c.id, name: c.name, key: c.key, lv: c.lv })) : []),
      showcase: () => (HIDEOUT && save ? HIDEOUT.showcaseOf(save).map(x => ({ id: x.c.id, name: x.c.name, key: x.c.key, lv: x.c.lv, role: x.role })) : []),
      glbPreserved: () => (HIDEOUT ? HIDEOUT.GLB_PRESERVED.slice() : [])
    },
    fusion: {
      spoiler: () => { const fi = fusionInfo(); const el = document.getElementById('fusionCine'); return { active: fi.active, phase: fi.phase, spoilerCls: el ? el.classList.contains('fc-spoiler') : null, dataSpoiler: el ? el.getAttribute('data-spoiler') : null, spoiler: fi.spoiler }; },
      start: (kind, success, grade, rarity, name) => { try { return startFusionCine({ kind: kind || 'av', success: success !== false, grade: grade || 'common', rarity: rarity || 'uncommon', name: name || '테스트', ok: true }); } catch (e) { return false; } },
      reveal: () => revealFusionSpoiler(true),
      sheet: () => {
        const b = document.getElementById('sheetBody'); if (!b) return null;
        const relBtn = document.getElementById('synthRelExcludeBtn') || document.getElementById('synthRelExcludeBtnBk');
        const addBtn = document.getElementById('synthAddAllAvBtn') || document.getElementById('synthAddAllBkBtn');
        const qi = (sel) => Array.from(b.querySelectorAll(sel)).map(e => e.textContent.trim());
        return { relExclude: v5617SynthRelExcluded(), relBtn: relBtn ? { text: relBtn.textContent.trim(), pressed: relBtn.getAttribute('aria-pressed'), cls: relBtn.className } : null,
          addAllBtn: addBtn ? { text: addBtn.textContent.trim(), disabled: !!addBtn.disabled } : null,
          buttons: Array.from(b.querySelectorAll('[data-act^="synth-"]')).map(e => ({ act: e.dataset.act, text: e.textContent.trim(), disabled: !!e.disabled })),
          relConfirm: state.synthRelConfirm ? { grade: state.synthRelConfirm.grade, n: state.synthRelConfirm.n, text: (document.getElementById('synthRelConfirmText') || {}).textContent || '', open: !(document.getElementById('synthRelConfirm') || {}).hidden } : null,
          lastAddAll: state.lastSynthAddAll || null };
      },
      addAll: (confirmed) => { const r = v5617SynthAddAllAvatars(!!confirmed); state.lastSynthAddAll = Object.assign({ at: Date.now(), kind: 'av' }, r || {}); return r; },
      relConfirmAction: (act) => synthRelConfirmResolve(act),
      toggleRel: () => { state.synthRelExclude = !(state.synthRelExclude !== false); try { if (state.sheet === 'synth') renderSheet(); } catch (e) {} return state.synthRelExclude; },
      boxInfo: () => { const sel = CS ? CS.synth.selection() : null; if (!sel) return null; const box = CS.synth.boxByGrade(sel.avGrade || undefined); const all = CS.synth.boxByGrade(); return { avGrade: sel.avGrade, selAv: sel.selAv.slice(), selBk: sel.selBk.slice(), boxCount: box.length, boxAll: all.length, box: box.map(av => ({ sid: av.sid, name: av.name, rarity: av.rarity, compId: av.compId || null, rel: synthAvHasMainRelation(av) })) }; }
    },
    duel: {
      check: (kind, ch, op) => duelContestCheck(kind, ch, op),
      info: () => ({ kinds: ['leader', 'party', 'item'], cd: Object.assign({}, save ? save.duelKindCd : {}), lock: JSON.parse(JSON.stringify(save && save.duelFailLock ? save.duelFailLock : {})),
        cdRemain: ['leader', 'party', 'item'].map(k => ({ kind: k, remainMs: duelKindCdRemainMs(k), text: fmtDuelCd(duelKindCdRemainMs(k)) })),
        lastBlock: state.lastDuelBlock || null, lastRule: state.lastDuelRule || null, pickBlock: state.duelPickBlock || null, rest: save ? (save.duelRest || {}) : {} }),
      setKindCd: (kind, ms) => { ensureDuelKindSave(); const kk = duelKindKey(kind); save.duelKindCd[kk] = Date.now() + Math.max(0, Number(ms) || 0); saveNow(); return { kind: kk, until: save.duelKindCd[kk], remainMs: duelKindCdRemainMs(kk) }; },
      setFailLock: (kind, cid, ms) => { ensureDuelKindSave(); const kk = duelKindKey(kind); if (kk === 'item') return { kind: kk, ignored: true }; save.duelFailLock[kk][cid] = Date.now() + Math.max(0, Number(ms) || 0); saveNow(); return { kind: kk, cid: cid, remainMs: duelFailLockRemainMs(kk, cid) }; },
      clear: () => { ensureDuelKindSave(); save.duelKindCd = { leader: 0, party: 0, item: 0 }; save.duelFailLock = { leader: {}, party: {} }; state.lastDuelBlock = null; state.lastDuelRule = null; saveNow(); return true; },
      openPicker: () => openDuelPicker(),
      pickerState: () => { const m = document.getElementById('duelModal'); const badge = document.getElementById('duelBlockBadge'); const go = document.getElementById('duelGoBtn'); return { open: m ? !m.hidden : false, blockBadge: badge ? badge.textContent : null, blockCode: badge ? badge.getAttribute('data-block-code') : null, goDisabled: go ? !!go.disabled : null, goText: go ? go.textContent : null, pick: state.duelPick || null, title: (document.querySelector('#duelCard h2') || {}).textContent || null }; },
      closePicker: () => { hideDuelModal(); return true; },
      enter: (opts) => enterDuel(opts || {}),
      debugAppeal: (chId, sitterId) => { if (appealEl) { appealEl.hidden = true; state.appeal = null; } const ch = compById(chId), sit = compById(sitterId); if (!ch || !sit) return null; showSlotContestAppeal(ch.id, sit.id); const d = document.getElementById('apDuel'); const blk = document.getElementById('apBlock'); return { challenger: ch.id, sitter: sit.id, duelBtnHidden: d ? !!d.hidden : null, duelBtnText: d ? d.textContent : null, duelBtnDisabled: d ? !!d.disabled : null, block: blk && !blk.hidden ? blk.textContent : null }; },
      hideAppeal: () => { hideAppeal(); return true; },
      appealState: () => { const d = document.getElementById('apDuel'); const blk = document.getElementById('apBlock'); return { open: appealEl ? !appealEl.hidden : false, kind: state.appeal ? state.appeal.kind : null, duelBtnHidden: d ? !!d.hidden : null, duelBtnText: d ? d.textContent : null, duelBtnDisabled: d ? !!d.disabled : null, block: blk && !blk.hidden ? blk.textContent : null }; },
      forceSlotTick: (nowMs) => { /* 자동 배너 후보 필터 검증용 — 다음 slot 후보를 즉시 1회 판정 */ try { const now = nowMs || Date.now(); const _sitter = save.party && save.party[0] ? compById(save.party[0]) : null; const cands = _sitter ? partyJoinCandidates().filter(x => { const ck = duelContestCheck('slot', x.id, _sitter.id, now); return !!ck.ok; }) : []; return { sitter: _sitter ? _sitter.id : null, eligible: cands.map(c => ({ id: c.id, name: c.name, lv: c.lv, power: c.combatPower || 0 })), all: partyJoinCandidates().map(c => ({ id: c.id, name: c.name, lv: c.lv, power: c.combatPower || 0, check: duelContestCheck('slot', c.id, _sitter ? _sitter.id : 'karina', now).badge || 'OK' })) }; } catch (e) { return { error: String(e && e.message || e) }; } }
    },
    seiren: {
      grip: () => { const R = RIG_TEMPLATES.seiren && RIG_TEMPLATES.seiren.info; return R ? { daggerRigid: R.daggerRigid || null, reverseGrip: R.seirenReverseGrip || null, hasNative: true } : null; }
    }
  };
}

/* ── 5. 검증·디버그 API ── */
function v5616SetupApi(A) {''', 'v5617-api')

open(P, 'w', encoding='utf-8').write(s)
print('OK part3 changes:', len(changes))
