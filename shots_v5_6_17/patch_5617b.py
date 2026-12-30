#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.17 패치 part2 — 결투 3종 쿨타임/하극상 차단 · 합성 스포일러/일괄 넣기 · 세이렌 역수 · 아지트/[편성] 배선"""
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

# ═══════════════════ 1. showAppeal — duelBlock 사유 배지 + 버튼 비활성 ═══════════════════
rep('''  if (d) { d.hidden = !opt.onDuel; if (opt.onDuel) d.textContent = opt.duelLabel || '결투로 결정'; }   // v5.5.2: 쟁탈 결투 3번째 버튼
  appealEl.hidden = false;''',
    '''  if (d) {
    /* v5.6.17: 하극상 차단(Lv.5+/전투력 ×1.5배) · 24h 실패 잠금 · 종류별 쿨타임 → 도전 버튼 원천 차단 + 사유 배지 */
    d.hidden = !opt.onDuel;
    if (opt.onDuel) { d.textContent = opt.duelBlock ? '도전 불가' : (opt.duelLabel || '결투로 결정'); d.disabled = !!opt.duelBlock; d.classList.toggle('blocked', !!opt.duelBlock); }
  }
  const blkEl = document.getElementById('apBlock');
  if (blkEl) { blkEl.hidden = !opt.duelBlock; blkEl.textContent = opt.duelBlock || ''; }
  appealEl.hidden = false;''', 'showAppeal-block')

# ═══════════════════ 2. showPartyAppeal — 파티원 쟁탈전 도전 자격 체크 ═══════════════════
rep('''  const _cands = partyJoinCandidates();
  const _rival = _cands.find(x => x.id !== cid) || null;
  return showAppeal({
    kind: 'party', cid, head: '<b>' + escHtml(c.name) + '</b> · Lv.' + c.lv + ' · ' + escHtml(traitNameOf(c)) + ' · 대기 중',
    line: PARTY_APPEAL_LINES[pers] || PARTY_APPEAL_LINES.guardian,
    yesLabel: '파티 합류', noLabel: '다음에',
    onDuel: _rival ? () => { startSlotContestDuel({ aId: cid, bId: _rival.id, kind: 'open' }); } : null, duelLabel: '결투로 결정',''',
    '''  const _cands = partyJoinCandidates();
  const _rival = _cands.find(x => x.id !== cid) || null;
  /* v5.6.17 (#58000 · #66240): 파티원 쟁탈전 도전 자격 — Lv.5+/×1.5 차단·24h 잠금·쿨타임은 배지로 원천 차단 */
  const _chk = _rival ? duelContestCheck('slot', _rival.id, cid) : null;
  return showAppeal({
    kind: 'party', cid, head: '<b>' + escHtml(c.name) + '</b> · Lv.' + c.lv + ' · ' + escHtml(traitNameOf(c)) + ' · 대기 중',
    line: PARTY_APPEAL_LINES[pers] || PARTY_APPEAL_LINES.guardian,
    yesLabel: '파티 합류', noLabel: '다음에',
    onDuel: _rival ? () => { startSlotContestDuel({ aId: cid, bId: _rival.id, kind: 'open' }); } : null, duelLabel: '결투로 결정',
    duelBlock: (_chk && !_chk.ok) ? _chk.badge : '',''', 'partyAppeal-check')

# ═══════════════════ 3. itemAppealCheck — 아이템 쟁탈전 도전 자격 체크 ═══════════════════
rep('''  state.lastItemAppealAt = now;
  return showAppeal({
    kind: 'item', cid: sp.id, itemId: it.id,''',
    '''  state.lastItemAppealAt = now;
  /* v5.6.17 (#58000 · #66240): 아이템 쟁탈전 — 리더 대비 Lv.5+/×1.5 차단·종류별 쿨타임 배지 (24h 실패 잠금은 없음) */
  const _chkI = duelContestCheck('item', sp.id, 'karina', now);
  return showAppeal({
    kind: 'item', cid: sp.id, itemId: it.id, duelBlock: !_chkI.ok ? _chkI.badge : '',''', 'itemAppeal-check')

# ═══════════════════ 4. 자동 결투 신청 이벤트(배너) — 하극상 후보 원천 제외 (#66368) ═══════════════════
rep('''      } else if (now >= (state.nextSlotContestAt || 0) && duelEventCdRemainMs(now) <= 0 && (save.party || []).length >= PARTY_MAX) {
        /* v5.5.2: 파티 자리가 가득 찼을 때는 대기 동료가 «자리 쟁탈 결투»를 어필 (승자가 자리 획득) · v5.6.2 (#57362): 결투 신청 이벤트 30~60분 랜덤 쿨타임 */
        const cands = partyJoinCandidates();
        const sitter = save.party && save.party[0] ? compById(save.party[0]) : null;
        if (cands.length && sitter) {
          const c = cands[Math.floor(Math.random() * cands.length)];
          if (showSlotContestAppeal(c.id, sitter.id)) state.nextSlotContestAt = now + 65000 + Math.floor(Math.random() * 25000);
        }
      }''',
    '''      } else if (now >= (state.nextSlotContestAt || 0) && duelEventCdRemainMs(now) <= 0 && (save.party || []).length >= PARTY_MAX) {
        /* v5.5.2: 파티 자리가 가득 찼을 때는 대기 동료가 «자리 쟁탈 결투»를 어필 (승자가 자리 획득) · v5.6.2 (#57362): 결투 신청 이벤트 30~60분 랜덤 쿨타임
           v5.6.17 (#66368): 하극상 차단(Lv.5+ / 전투력 ×1.5배) · 24h 실패 잠금 · 종류 쿨타임에 걸린 도전자는 «배너 후보 단계»에서 원천 제외 */
        const _sitter = save.party && save.party[0] ? compById(save.party[0]) : null;
        const cands = _sitter ? partyJoinCandidates().filter(x => {
          try { const ck = duelContestCheck('slot', x.id, _sitter.id, now); return !!ck.ok; } catch (e) { return false; }
        }) : [];
        const sitter = _sitter;
        if (cands.length && sitter) {
          const c = cands[Math.floor(Math.random() * cands.length)];
          if (showSlotContestAppeal(c.id, sitter.id)) state.nextSlotContestAt = now + 65000 + Math.floor(Math.random() * 25000);
        }
      }''', 'appeal-tick-filter')

# ═══════════════════ 5. 결투 규칙 헬퍼 (duelKindCd · duelFailLock · duelGapBlock · duelContestCheck) ═══════════════════
rep('''function duelRestClean(now) { if (!save || !save.duelRest || typeof save.duelRest !== 'object') return; const t = now || Date.now(); for (const k of Object.keys(save.duelRest)) if (!(Number(save.duelRest[k]) > t)) delete save.duelRest[k]; }''',
    '''function duelRestClean(now) { if (!save || !save.duelRest || typeof save.duelRest !== 'object') return; const t = now || Date.now(); for (const k of Object.keys(save.duelRest)) if (!(Number(save.duelRest[k]) > t)) delete save.duelRest[k]; }

/* ═════════════ v5.6.17 (#58000 · #66240 · #66368) — 결투 3종(리더·파티원·아이템 쟁탈전) 개별 쿨타임 · 24h 실패 잠금 · 하극상 차단 ═════════════
   · 종류 매핑: 내부 kind 'friendly' → leader(리더 쟁탈전) · 'slot' → party(파티원 쟁탈전) · 'item' → item(아이템 쟁탈전)
   · 리더/파티원 쟁탈전: 도전자 패배 시 해당 도전자 24시간 재도전 잠금 (save.duelFailLock[kind][cid] 절대시각 영속)
   · 아이템 쟁탈전: 24시간 실패 잠금 없음 (강한 유닛이 계속 성장 가능 · 종류별 쿨타임만)
   · Lv.5 이상 차이 OR 전투력 ×1.5배 이상 차이 → 도전 자체 원천 차단 (버튼 비활성 + 사유 배지 · 배너 후보 단계에서도 제외)
   · 새 localStorage 키 0 — save.duelKindCd · save.duelFailLock 서브 객체만 */
const DUEL_KIND_CD_MIN_MS = 30 * 60 * 1000, DUEL_KIND_CD_MAX_MS = 60 * 60 * 1000, DUEL_FAIL_LOCK_MS = 24 * 60 * 60 * 1000;
function duelKindKey(kind) { return kind === 'item' ? 'item' : (kind === 'slot' ? 'party' : 'leader'); }
function duelKindName(kk) { return kk === 'item' ? '아이템 쟁탈전' : (kk === 'party' ? '파티원 쟁탈전' : '리더 쟁탈전'); }
function ensureDuelKindSave() {
  if (!save) return null;
  if (!save.duelKindCd || typeof save.duelKindCd !== 'object' || Array.isArray(save.duelKindCd)) save.duelKindCd = {};
  for (const k of ['leader', 'party', 'item']) if (!Number.isFinite(save.duelKindCd[k])) save.duelKindCd[k] = 0;
  if (!save.duelFailLock || typeof save.duelFailLock !== 'object' || Array.isArray(save.duelFailLock)) save.duelFailLock = {};
  for (const k of ['leader', 'party']) if (!save.duelFailLock[k] || typeof save.duelFailLock[k] !== 'object' || Array.isArray(save.duelFailLock[k])) save.duelFailLock[k] = {};
  return { cd: save.duelKindCd, lock: save.duelFailLock };
}
function duelKindCdRemainMs(kk, now) { ensureDuelKindSave(); return Math.max(0, (Number(save.duelKindCd[kk]) || 0) - (now || Date.now())); }
function duelFailLockRemainMs(kk, cid, now) { ensureDuelKindSave(); if (kk === 'item' || !cid) return 0; const m = save.duelFailLock[kk] || {}; return Math.max(0, (Number(m[cid]) || 0) - (now || Date.now())); }
function setDuelKindCooldown(kk, now) { ensureDuelKindSave(); const t = now || Date.now(); save.duelKindCd[kk] = t + DUEL_KIND_CD_MIN_MS + Math.floor(Math.random() * (DUEL_KIND_CD_MAX_MS - DUEL_KIND_CD_MIN_MS + 1)); return save.duelKindCd[kk]; }
function setDuelFailLock(kk, cid, ms) { ensureDuelKindSave(); if (kk === 'item' || !cid) return 0; save.duelFailLock[kk][cid] = Date.now() + (ms == null ? DUEL_FAIL_LOCK_MS : ms); return save.duelFailLock[kk][cid]; }
function fmtDuelCd(ms) { const t = Math.max(0, Math.ceil((ms || 0) / 1000)); const h = Math.floor(t / 3600), m2 = Math.floor((t % 3600) / 60), s2 = t % 60; return h > 0 ? (h + '시간 ' + String(m2).padStart(2, '0') + '분') : (m2 + '분 ' + String(s2).padStart(2, '0') + '초'); }
function duelGapBlock(ca, cb) {
  /* 대칭 격차 판정 — 상대보다 Lv.5 이상 낮거나, 전투력이 ×1.5배 이상 벌어지면 하극상 도전 원천 차단 */
  if (!ca || !cb) return null;
  const la = ca.lv || 1, lb = cb.lv || 1, gap = Math.abs(la - lb);
  if (gap >= 5) return { code: 'level', badge: '레벨 5 이상 차이 — 도전 불가', lvGap: gap, lvA: la, lvB: lb };
  const pa = Math.max(1, Number(ca.combatPower) || 0), pb = Math.max(1, Number(cb.combatPower) || 0);
  const ratio = Math.max(pa, pb) / Math.min(pa, pb);
  if (ratio >= 1.5) return { code: 'power', badge: '전투력 1.5배 이상 차이 — 도전 불가', ratio: +ratio.toFixed(2), powerA: pa, powerB: pb };
  return null;
}
function duelChallengerOf(kind, aId, bId, context) {
  if (context && context.challengerId) return context.challengerId;
  if (kind === 'friendly' || kind === 'leader') return (bId && bId !== 'karina') ? bId : aId;
  if (kind === 'slot') return bId;
  if (kind === 'item') return (bId && bId !== 'karina') ? bId : aId;
  return bId || aId;
}
function duelContestCheck(kind, challengerId, opponentId, now) {
  const kk = duelKindKey(kind); const t = now || Date.now();
  ensureDuelKindSave();
  const c = compById(challengerId), o = compById(opponentId);
  const base = { ok: false, kind: kk, kindName: duelKindName(kk), challengerId: challengerId || null, opponentId: opponentId || null, badge: '', code: '' };
  if (!c || !o) return Object.assign(base, { code: 'no_comp', badge: '대상을 찾을 수 없습니다' });
  const gap = duelGapBlock(c, o);
  if (gap) return Object.assign(base, { code: gap.code, badge: gap.badge, gap });
  const lockRemain = duelFailLockRemainMs(kk, challengerId, t);
  if (lockRemain > 0) return Object.assign(base, { code: 'fail_lock', badge: '도전 실패 — 24시간 재도전 잠금 (' + fmtDuelCd(lockRemain) + ' 남음)', lockRemainMs: lockRemain });
  const cdRemain = duelKindCdRemainMs(kk, t);
  if (cdRemain > 0) return Object.assign(base, { code: 'cooldown', badge: duelKindName(kk) + ' 쿨타임 (' + fmtDuelCd(cdRemain) + ' 남음)', cdRemainMs: cdRemain });
  return Object.assign(base, { ok: true, badge: '' });
}''', 'duel-helpers')

# ═══════════════════ 6. renderDuelPicker — 리더 쟁탈전 · 차단 배지 · 버튼 비활성 ═══════════════════
rep('''function renderDuelPicker() {
  if (!duelCardEl) return;
  const pk = state.duelPick || { a: 'karina', b: null, side: 'b' };
  const a = compById(pk.a), b = compById(pk.b);
  const canGo = !!(a && b && pk.a !== pk.b);
  let html = '<div class="dc-head">' + DUEL_SWORD_SVG.replace('class="btn-ic"', '') + '<h2>결투장 1호 · 친선 1:1</h2><button class="dc-x" type="button" data-duel="close">취소</button></div>' +
    '<p class="dc-sub">두 캐릭터를 골라 즉시 입장합니다. HP 30% 안전 중단 판정 · 승패는 관계망(호적수·인정)에 기록됩니다.</p>' +
    '<div class="duel-vs">' + duelPickCardHtml('a', a, 'A · 도전자') + '<div class="dv-mid">VS</div>' + duelPickCardHtml('b', b, 'B · 상대') + '</div>' +''',
    '''function renderDuelPicker() {
  if (!duelCardEl) return;
  const pk = state.duelPick || { a: 'karina', b: null, side: 'b' };
  const a = compById(pk.a), b = compById(pk.b);
  /* v5.6.17: 리더 쟁탈전 — 도전자는 리더가 아닌 쪽(B) · Lv.5+/×1.5 하극상 · 24h 실패 잠금 · 종류별 쿨타임 배지로 원천 차단 */
  const _chId = duelChallengerOf('friendly', pk.a, pk.b);
  const _opId = _chId === pk.a ? pk.b : pk.a;
  const _chk = (a && b && pk.a !== pk.b) ? duelContestCheck('friendly', _chId, _opId) : null;
  const _blocked = !!(_chk && !_chk.ok);
  state.duelPickBlock = _blocked ? { code: _chk.code, badge: _chk.badge, kind: _chk.kind, challengerId: _chId, opponentId: _opId } : null;
  const canGo = !!(a && b && pk.a !== pk.b && !_blocked);
  let html = '<div class="dc-head">' + DUEL_SWORD_SVG.replace('class="btn-ic"', '') + '<h2>결투장 1호 · 리더 쟁탈전</h2><button class="dc-x" type="button" data-duel="close">취소</button></div>' +
    '<p class="dc-sub">리더 자리를 걸고 겨룹니다. HP 30% 안전 중단 판정 · 승패는 관계망(호적수·인정)에 기록됩니다.</p>' +
    '<div class="duel-vs">' + duelPickCardHtml('a', a, 'A · 리더') + '<div class="dv-mid">VS</div>' + duelPickCardHtml('b', b, 'B · 도전자') + '</div>' +
    (_blocked ? '<div class="dv-block" id="duelBlockBadge" data-block-code="' + escHtml(_chk.code) + '" role="status">' + escHtml(_chk.badge) + '</div>' : '<div class="dv-rules">도전 자격 충족 — Lv.5 이상 차이 · 전투력 ×1.5배 이상 차이는 도전 불가</div>') +''', 'duel-picker')

rep('''    '<div class="dc-foot"><button class="duel-btn primary" type="button" data-duel="go"' + (canGo ? '' : ' disabled') + '>결투장 입장</button></div>';
  duelCardEl.innerHTML = html;''',
    '''    '<div class="dc-foot"><button class="duel-btn primary" id="duelGoBtn" type="button" data-duel="go"' + (canGo ? '' : ' disabled') + '>' + (_blocked ? '도전 불가' : '결투장 입장') + '</button></div>';
  duelCardEl.innerHTML = html;''', 'duel-picker-go')

rep('''  if (go) go.addEventListener('click', () => {
    const p = state.duelPick; if (!p || !p.a || !p.b || p.a === p.b) return;
    enterDuel({ aId: p.a, bId: p.b, kind: 'friendly' }).then(r => { if (!r.ok) toast('결투 입장 실패 — ' + (r.reason || ''), ''); });
  });''',
    '''  if (go) go.addEventListener('click', () => {
    const p = state.duelPick; if (!p || !p.a || !p.b || p.a === p.b) return;
    enterDuel({ aId: p.a, bId: p.b, kind: 'friendly' }).then(r => { if (!r.ok) toast('결투 입장 실패 — ' + (r.badge || r.reason || ''), ''); });
  });''', 'duel-picker-go-click')

# ═══════════════════ 7. startItemContestDuel / startSlotContestDuel / showSlotContestAppeal ═══════════════════
rep('''function startItemContestDuel(o) {
  if (!o || !o.itemId || !o.challengerId || o.challengerId === 'karina') { toast('결투 상대가 없습니다', ''); return; }
  enterDuel({ aId: 'karina', bId: o.challengerId, kind: 'item', context: { itemId: o.itemId, itemName: o.itemName || '', challengerId: o.challengerId } })
    .then(r => { if (!r.ok) toast('결투 입장 실패 — ' + (r.reason || ''), ''); });
}
function startSlotContestDuel(o) {
  if (!o || !o.aId || !o.bId || o.aId === o.bId) return;
  if (o.aId === 'karina' || o.bId === 'karina') { toast('자리 쟁탈은 동료끼리 겨룹니다', ''); return; }
  enterDuel({ aId: o.aId, bId: o.bId, kind: 'slot', context: { sitterId: o.kind === 'full' ? o.aId : null, challengerId: o.bId } })
    .then(r => { if (!r.ok) toast('결투 입장 실패 — ' + (r.reason || ''), ''); });
}''',
    '''function startItemContestDuel(o) {
  if (!o || !o.itemId || !o.challengerId || o.challengerId === 'karina') { toast('결투 상대가 없습니다', ''); return; }
  /* v5.6.17: 아이템 쟁탈전 도전 자격 선검사 (Lv.5+/×1.5 차단 · 종류 쿨타임 · 24h 실패 잠금 없음) */
  const ck = duelContestCheck('item', o.challengerId, 'karina');
  if (!ck.ok) { state.lastDuelBlock = ck; toast('아이템 쟁탈전 — ' + ck.badge, ''); return; }
  enterDuel({ aId: 'karina', bId: o.challengerId, kind: 'item', context: { itemId: o.itemId, itemName: o.itemName || '', challengerId: o.challengerId } })
    .then(r => { if (!r.ok) toast('결투 입장 실패 — ' + (r.badge || r.reason || ''), ''); });
}
function startSlotContestDuel(o) {
  if (!o || !o.aId || !o.bId || o.aId === o.bId) return;
  if (o.aId === 'karina' || o.bId === 'karina') { toast('자리 쟁탈은 동료끼리 겨룹니다', ''); return; }
  /* v5.6.17: 파티원 쟁탈전 도전 자격 선검사 (Lv.5+/×1.5 차단 · 24h 실패 잠금 · 종류 쿨타임) */
  const ck = duelContestCheck('slot', o.bId, o.aId);
  if (!ck.ok) { state.lastDuelBlock = ck; toast('파티원 쟁탈전 — ' + ck.badge, ''); return; }
  enterDuel({ aId: o.aId, bId: o.bId, kind: 'slot', context: { sitterId: o.kind === 'full' ? o.aId : null, challengerId: o.bId } })
    .then(r => { if (!r.ok) toast('결투 입장 실패 — ' + (r.badge || r.reason || ''), ''); });
}''', 'contest-start-checks')

rep('''function showSlotContestAppeal(challengerId, sitterId) {
  const c = compById(challengerId), s = compById(sitterId);
  if (!c || !s) return false;
  const pers = traitPersona(c);''',
    '''function showSlotContestAppeal(challengerId, sitterId) {
  const c = compById(challengerId), s = compById(sitterId);
  if (!c || !s) return false;
  /* v5.6.17 (#58000 · #66240 · #66368): 하극상(Lv.5+/×1.5) · 24h 실패 잠금 · 종류 쿨타임이면 도전 버튼 원천 차단 + 사유 배지 */
  const _chkS = duelContestCheck('slot', challengerId, sitterId);
  const pers = traitPersona(c);''', 'slotAppeal-check')

rep('''    yesLabel: '결투로 결정', noLabel: '다음에',
    onYes: () => { startSlotContestDuel({ aId: sitterId, bId: challengerId, kind: 'full' }); },''',
    '''    yesLabel: '결투로 결정', noLabel: '다음에', duelBlock: !_chkS.ok ? _chkS.badge : '',
    onYes: () => { startSlotContestDuel({ aId: sitterId, bId: challengerId, kind: 'full' }); },''', 'slotAppeal-block')

# ═══════════════════ 8. enterDuel — 도전 자격 최종 검사 ═══════════════════
rep('''    const _dr = duelRestRemainMs(c.id);
    if (_dr > 0) { toast(c.name + ' — 숙소에서 휴식 중 (' + fmtDuelRest(_dr) + ' 남음) · 휴식 중에는 결투할 수 없습니다', ''); return Promise.resolve({ ok: false, reason: 'resting' }); }
  }''',
    '''    const _dr = duelRestRemainMs(c.id);
    if (_dr > 0) { toast(c.name + ' — 숙소에서 휴식 중 (' + fmtDuelRest(_dr) + ' 남음) · 휴식 중에는 결투할 수 없습니다', ''); return Promise.resolve({ ok: false, reason: 'resting' }); }
  }
  /* v5.6.17: 결투 3종 도전 자격 최종 검사 — 하극상 차단 · 24h 실패 잠금 · 종류별 쿨타임 (버튼 우회 방어) */
  {
    const _kind = opts.kind || 'friendly';
    const _ch = duelChallengerOf(_kind, aId, bId, opts.context || {});
    const _op = _ch === aId ? bId : aId;
    const _chk = duelContestCheck(_kind, _ch, _op);
    if (!_chk.ok) { state.lastDuelBlock = _chk; toast(duelKindName(_chk.kind) + ' — ' + _chk.badge, ''); return Promise.resolve({ ok: false, reason: _chk.code, badge: _chk.badge, kind: _chk.kind }); }
  }''', 'enterDuel-check')

# ═══════════════════ 9. buildDuelResult — 종류별 쿨타임 · 24h 실패 잠금 ═══════════════════
rep('''  try { setDuelRest(lId, DUEL_REST_MS); setDuelEventCooldown(Date.now()); D.restUntil = save.duelRest[lId]; D.nextEventAt = save.duelNextEventAt; } catch (e) {}
  return { winnerId: wId, winnerName: W.comp.name, loserId: lId, loserName: L.comp.name, reason: reason || 'safe',
    relTxt, settleTxt, hpW: Math.round(W.hp), hpMaxW: W.comp.hpMax, hpL: Math.round(L.hp), hpMaxL: L.comp.hpMax,
    kind: D.kind, hits: D.hits, damage: { a: Math.round(D.damage.a), b: Math.round(D.damage.b) }, safePct: Math.round(D.safeStop * 100) };''',
    '''  try { setDuelRest(lId, DUEL_REST_MS); setDuelEventCooldown(Date.now()); D.restUntil = save.duelRest[lId]; D.nextEventAt = save.duelNextEventAt; } catch (e) {}
  /* v5.6.17: 결투 3종 개별 쿨타임 · 리더/파티원 쟁탈전 도전 실패 시 24h 재도전 잠금 (아이템 무제한) */
  let _kindKey = duelKindKey(D.kind), _kindCdUntil = 0, _failLockUntil = 0, _failLockedId = null;
  try {
    _kindCdUntil = setDuelKindCooldown(_kindKey, Date.now());
    const _ch = duelChallengerOf(D.kind, D.aId, D.bId, D.context || {});
    if ((_kindKey === 'leader' || _kindKey === 'party') && _ch && lId === _ch) { _failLockUntil = setDuelFailLock(_kindKey, _ch, DUEL_FAIL_LOCK_MS); _failLockedId = _ch; }
    D.kindKey = _kindKey; D.kindCdUntil = _kindCdUntil; D.failLockUntil = _failLockUntil; D.failLockedId = _failLockedId;
  } catch (e) {}
  state.lastDuelRule = { at: Date.now(), kindKey: _kindKey, kindName: duelKindName(_kindKey), winnerId: wId, loserId: lId, challengerId: duelChallengerOf(D.kind, D.aId, D.bId, D.context || {}), kindCdUntil: _kindCdUntil, failLockUntil: _failLockUntil, failLockedId: _failLockedId };
  return { winnerId: wId, winnerName: W.comp.name, loserId: lId, loserName: L.comp.name, reason: reason || 'safe',
    relTxt, settleTxt, hpW: Math.round(W.hp), hpMaxW: W.comp.hpMax, hpL: Math.round(L.hp), hpMaxL: L.comp.hpMax,
    kind: D.kind, kindKey: _kindKey, kindName: duelKindName(_kindKey), kindCdUntil: _kindCdUntil, failLockUntil: _failLockUntil, failLockedId: _failLockedId,
    hits: D.hits, damage: { a: Math.round(D.damage.a), b: Math.round(D.damage.b) }, safePct: Math.round(D.safeStop * 100) };''', 'buildDuelResult-rules')

# ═══════════════════ 10. showDuelResult — 종류 이름 · 잠금 안내 ═══════════════════
rep('''  const kindTxt = r.kind === 'item' ? '아이템 쟁탈 결투' : (r.kind === 'slot' ? '자리 쟁탈 결투' : '친선 1:1 결투');''',
    '''  const kindTxt = r.kindName || duelKindName(duelKindKey(r.kind));''', 'showDuelResult-kind')

rep('''    '<div class="dc-line">패배자 휴식: <b>' + escHtml(r.loserName) + '</b> — 숙소(아지트)에서 30분 강제 휴식 (휴식 중 출격·결투 불가)</div>' +''',
    '''    '<div class="dc-line">패배자 휴식: <b>' + escHtml(r.loserName) + '</b> — 숙소(아지트)에서 30분 강제 휴식 (휴식 중 출격·결투 불가)</div>' +
    (r.failLockedId ? '<div class="dc-line" id="duelFailLockLine">재도전 잠금: <b>' + escHtml(r.loserName) + '</b> — ' + escHtml(kindTxt) + ' 도전 실패로 24시간 재도전 불가</div>' : '') +
    ((r.kindKey || duelKindKey(r.kind)) === 'item' ? '<div class="dc-line">아이템 쟁탈전 — 24시간 실패 잠금 없음 · 종류별 쿨타임만 적용</div>' : '') +''', 'showDuelResult-lock')

# ═══════════════════ 11. 결투 HUD/맵 라벨 ═══════════════════
rep('''  setT('dhTitle', '결투장 1호 · ' + (D.kind === 'item' ? '아이템 쟁탈' : (D.kind === 'slot' ? '자리 쟁탈' : '친선 1:1 결투')));''',
    '''  setT('dhTitle', '결투장 1호 · ' + duelKindName(duelKindKey(D.kind)));''', 'duelHud-title')
rep('''  if (state.map === 'duel_arena') return short ? '결투장 1호' : (duelState.kind === 'item' ? '결투장 1호 · 아이템 쟁탈' : (duelState.kind === 'slot' ? '결투장 1호 · 자리 쟁탈' : '결투장 1호 · 친선 결투'));''',
    '''  if (state.map === 'duel_arena') return short ? '결투장 1호' : ('결투장 1호 · ' + duelKindName(duelKindKey(duelState.kind)));''', 'map-label-duel')

# ═══════════════════ 12. 합성 시네마틱 스포일러 금지 ═══════════════════
rep('''  const gn = document.getElementById('fcGradeName'), gs = document.getElementById('fcSub');
  if (gn) gn.textContent = kind === 'book' ? (res.success ? '스킬북 합성 성공' : '스킬북 합성 실패') : (res.success ? '아바타 합성 성공' : '아바타 합성 실패');
  if (gs) gs.textContent = (res.name || '') + (res.success ? (' · ' + G2.name) : (' · 같은 등급 ' + ((GRADES[gradeKey] || {}).name || '') + ' 유지')) + (res.forced ? ' · 천장 확정' : '');
  document.body.classList.add('fusion-cine-on');''',
    '''  const gn = document.getElementById('fcGradeName'), gs = document.getElementById('fcSub');
  /* v5.6.17 (#66229 · 2639): 합성 시네마틱 스포일러 금지 — 영상 시작~클라이맥스(0~2.3s)에는 성공/실패·등급·이름 절대 숨김 («합성 중…»만!)
     → 2.4s 이후(빛 폭발 클라이맥스) 또는 결과 스테이지 진입 시에만 실제 결과 공개 */
  const _revealTitle = kind === 'book' ? (res.success ? '스킬북 합성 성공' : '스킬북 합성 실패') : (res.success ? '아바타 합성 성공' : '아바타 합성 실패');
  const _revealSub = (res.name || '') + (res.success ? (' · ' + G2.name) : (' · 같은 등급 ' + ((GRADES[gradeKey] || {}).name || '') + ' 유지')) + (res.forced ? ' · 천장 확정' : '');
  if (gn) gn.textContent = '합성 중…';
  if (gs) gs.textContent = '';
  clearTimeout(fusionCine.spoilerT);
  fusionCine.spoiler = { on: true, at: Date.now(), revealAt: Date.now() + 2400, revealedAt: 0, title: _revealTitle, sub: _revealSub, textAtStart: (gn ? gn.textContent : '') + '|' + (gs ? gs.textContent : '') };
  el.classList.add('fc-spoiler'); el.setAttribute('data-spoiler', '1');
  fusionCine.spoilerT = setTimeout(() => { try { revealFusionSpoiler(); } catch (e) {} }, 2400);
  document.body.classList.add('fusion-cine-on');''', 'fusion-spoiler-start')

rep('''function startFusionStage() {
  const S = fusionCine;
  if (!S.active || S.phase === 'stage') return false;
  clearTimeout(S.phaseT);''',
    '''function revealFusionSpoiler(force) {
  const S = fusionCine; if (!S.active) return false;
  const el = document.getElementById('fusionCine'); const sp = S.spoiler; if (!el || !sp) return false;
  if (!sp.on && !force) return false;
  sp.on = false; sp.revealedAt = Date.now();
  clearTimeout(S.spoilerT);
  el.classList.remove('fc-spoiler'); el.setAttribute('data-spoiler', '0');
  const gn = document.getElementById('fcGradeName'), gs = document.getElementById('fcSub');
  if (gn) gn.textContent = sp.title || '';
  if (gs) gs.textContent = sp.sub || '';
  return true;
}
function startFusionStage() {
  const S = fusionCine;
  if (!S.active || S.phase === 'stage') return false;
  clearTimeout(S.phaseT);
  /* v5.6.17: 결과 스테이지(클라이맥스 화면) 진입 → 이제 스포일러 공개 */
  try { if (S.spoiler && S.spoiler.on) revealFusionSpoiler(); } catch (e) {}''', 'fusion-spoiler-reveal-fn')

rep('''  clearTimeout(S.phaseT);
  const el = document.getElementById('fusionCine'); if (el) { el.hidden = true; el.classList.remove('stage3d', 'stage2d'); }''',
    '''  clearTimeout(S.phaseT); clearTimeout(S.spoilerT);
  const el = document.getElementById('fusionCine'); if (el) { el.hidden = true; el.classList.remove('stage3d', 'stage2d', 'fc-spoiler'); el.setAttribute('data-spoiler', '0'); }''', 'fusion-end-clean')

rep('''    endedAt: S.endedAt, skipCount: S.skipCount || 0 };
}''',
    '''    spoiler: S.spoiler ? { on: !!S.spoiler.on, revealAt: S.spoiler.revealAt, revealedAt: S.spoiler.revealedAt, title: S.spoiler.title, sub: S.spoiler.sub, textAtStart: S.spoiler.textAtStart, headText: document.getElementById('fcGradeName') ? document.getElementById('fcGradeName').textContent : null, subText: document.getElementById('fcSub') ? document.getElementById('fcSub').textContent : null } : null,
    endedAt: S.endedAt, skipCount: S.skipCount || 0 };
}''', 'fusion-info-spoiler')

open(P, 'w', encoding='utf-8').write(s)
print('OK part2 changes:', len(changes))
