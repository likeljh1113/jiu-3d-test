#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 보정: 보호 영웅 수동 투입 허용(자동 선택·일괄 합성에서만 자동 제외 · protected 스냅샷 저장) + 디버그 격리 테스트 API"""
P = 'index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    assert old in s, ('MISSING: ' + old[:100])
    s = s.replace(old, new, cnt)

# 1) synthAvProtectReason: protected 스냅샷 우선
rep("""function synthAvProtectReason(av) {
  if (!av) return null;
  const c = av.compId ? compById(av.compId) : null;""",
"""function synthAvProtectReason(av) {
  if (!av) return null;
  if (av.protected) return av.protectReason || '보호';   // 대기함 투입 시점 스냅샷 (편성·원정·잠금 ON)
  const c = av.compId ? compById(av.compId) : null;""")

# 2) 후보 카드: 버튼 비활성 제거 · 보호 라벨
rep("""'<div style="margin-top:4px;display:flex;gap:4px;flex-wrap:wrap"><button class="v56-btn" type="button" data-act="synth-add-comp" data-id="' + c.id + '"' + (_pr ? ' disabled' : '') + '>' + (_pr ? _pr + ' · 재료 불가' : '재료로 넣기') + '</button>' + lockBtnHtml(c) + '</div></div>';""",
"""'<div style="margin-top:4px;display:flex;gap:4px;flex-wrap:wrap"><button class="v56-btn" type="button" data-act="synth-add-comp" data-id="' + c.id + '">' + (_pr ? '재료로 넣기 (' + _pr + ' 보호)' : '재료로 넣기') + '</button>' + lockBtnHtml(c) + '</div></div>';""")

# 3) synth-add-comp: 차단 대신 protected 스냅샷 저장 + 안내
rep("""  if (act === 'synth-add-comp') {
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
  }""",
"""  if (act === 'synth-add-comp') {
    const c = compById(el.dataset.id);
    if (!c || c.id === 'karina') return true;
    /* v5.6.4: 편성/원정/잠금 ON 영웅은 protected 스냅샷과 함께 투입 — [4장 자동 선택]·[일괄 합성]에서 무조건 자동 제외 (수동 선택은 가능) */
    const _pr = compSynthProtectReason(c);
    const _avObj = { rarity: c.grade, name: c.name, compId: c.id, key: c.key };
    if (_pr) { _avObj.protected = true; _avObj.protectReason = _pr; }
    const av = CS && CS.synth.addAvatar(_avObj);
    if (!av) { toast('합성 대기함이 가득 찼거나 이 등급은 재료로 넣을 수 없습니다', ''); return true; }
    save.owned = (save.owned || []).filter(x => x.id !== c.id);
    save.party = (save.party || []).filter(x => x !== c.id);
    saveNow(); rebuildParty(false); updateHud(); renderSheet();
    toast(c.name + ' — 합성 대기함 투입 (' + ((GRADES[c.grade] || {}).name || c.grade) + ')' + (_pr ? ' · ' + _pr + ' 보호: 자동 선택·일괄 합성 제외' : ''), 'teal');
    return true;
  }""")

# 4) debug stray unit API (보스룸 로스터 격리 검증용)
rep("  A.bossIsoInfo = () => ({ map: state.map, hidden: state.bossIsoHidden || 0, partyMax: PARTY_MAX,",
"""  A.debugInjectStrayUnit = (cid) => { const c = compById(cid); if (!c || !karinaUnit) return null; const u = makeAllyUnit(c, karinaUnit.x + 0.8, karinaUnit.z - 0.45, 0, 2); u._stray = true; partyUnits.push(u); return { id: u.id, name: c.name, kind: c.key, idx: partyUnits.length - 1 }; };
  A.debugClearStrayUnits = () => { let n = 0; for (const u of partyUnits.slice(1)) { if (u && u._stray) { removeAllyUnit(u); partyUnits = partyUnits.filter(x => x !== u); n++; } } state.bossIsoHidden = 0; return n; };
  A.bossIsoInfo = () => ({ map: state.map, hidden: state.bossIsoHidden || 0, partyMax: PARTY_MAX,""")

open(P, 'w', encoding='utf-8').write(s)
print('safety2 patch ok')
