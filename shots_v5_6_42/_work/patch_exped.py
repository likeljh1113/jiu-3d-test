#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 #84320·#84334 — 원정 모달 상단 출격 바 + 88명 명단 기본 접힘 토글"""
P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = open(P, encoding='utf-8').read()

def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, f'[{tag}] {n} != {cnt} :: {old[:120]!r}'
    s = s.replace(old, new); print('ok', tag)

TOPBAR = r"""  let html = '';
  /* ═══ v5.6.42 (#84320 · #84334): 상단 출격 바 — 원탭 자동 선택 + 선택 미니 칩 + [원정 보내기 (N/3)] · 88명 명단은 기본 접힘 ═══ */
  const sel = (state.expedSel || []).filter(id => id !== 'karina' && compById(id)).slice(0, 3);
  state.expedSel = sel;
  const _eownedAll = (save.owned || []).filter(c => c && c.id !== 'karina');
  const _es0 = v5625NormSort(state.expedSort), _eg0 = v5625NormGrade(state.expedGrade);
  const _eowned = v5625SortList(v5625FilterGrade(_eownedAll, _eg0), _es0);
  const rosterOpen = !!state.expedRosterOpen;
  const zone = state.expedZone || 1, dur = state.expedDur || 180;
  const selChips = sel.length
    ? sel.map(id => { const c = compById(id) || {}; return '<button class="etb-chip" type="button" data-act="exped-pick" data-id="' + escHtml(id) + '" aria-label="' + escHtml(c.name || id) + ' 선택 해제"><b>' + escHtml(c.name || id) + '</b><i>×</i></button>'; }).join('')
    : '<span class="etb-empty">아직 고른 동료가 없습니다 — [전투력순]·[등급순] 또는 [명단 보기]에서 1~3명 선택</span>';
  html += '<div class="exped-topbar" id="expedTopBar">' +
    '<div class="etb-row1"><span class="etb-lab">원정 편성 출발 <b>1~3명</b></span>' +
      '<button class="pauto-btn pow" type="button" data-act="exped-autofill" data-by="power" aria-label="원정 전투력순 자동 선택">전투력순</button>' +
      '<button class="pauto-btn grd" type="button" data-act="exped-autofill" data-by="grade" aria-label="원정 등급순 자동 선택">등급순</button>' +
      '<button class="btn etb-go' + (sel.length ? ' primary' : '') + '" id="expedGoBtn" type="button" data-act="exped-start"' + (sel.length ? '' : ' disabled aria-disabled="true"') + ' aria-label="원정 보내기">원정 보내기 (' + sel.length + '/3)</button></div>' +
    '<div class="etb-row2" id="expedSelChips">' + selChips + '</div>' +
    '<div class="etb-row3"><span class="etb-zlab">지역</span><span class="etb-chips" id="expedZoneChips">' + P.V90_HUNT_ORDER.map(zi => { const z = P.ZONES[zi]; return '<button class="chip' + (zone === zi ? ' on' : '') + '" type="button" data-act="exped-zone" data-zone="' + zi + '" aria-label="원정 지역 ' + escHtml(z.name) + ' Lv.' + z.recLv + '~' + z.recMax + '">' + z.mark + ' ' + escHtml(z.name) + '</button>'; }).join('') + '</span></div>' +
    '<div class="etb-row3"><span class="etb-zlab">시간</span><span class="etb-chips" id="expedDurChips">' + P.EXPED_DUR_CHOICES.map(d => '<button class="chip' + (dur === d ? ' on' : '') + '" type="button" data-act="exped-dur" data-dur="' + d + '">' + P.expedDurText(d) + '</button>').join('') + '</span></div>' +
    '<div class="etb-row4"><button class="etb-toggle" id="expedRosterToggle" type="button" data-act="exped-roster" aria-expanded="' + (rosterOpen ? 'true' : 'false') + '" aria-controls="expedRosterBox">' + (rosterOpen ? '명단 접기 ▴' : ('명단 보기 (' + _eownedAll.length + '명) ▾')) + '</button>' +
      '<span class="etb-hint" id="expedRosterHint">' + (rosterOpen ? '동료를 눌러 1~3명 직접 선택하세요' : ('기본 접힘 — ' + _eownedAll.length + '명 전체 명단은 [명단 보기]로 펼칩니다')) + '</span></div></div>';
  /* ① 진행 중 팀 (최대 2칸) */"""

rep("  let html = '';\n  /* ① 진행 중 팀 (최대 2칸) */", TOPBAR, 1, 'exped topbar')

a = s.index("  /* ④ 수동 편성 출발 (대기 캐릭터 1~3명) */")
b = s.index("  html += '<div class=\"pm-line\" style=\"margin-top:4px;color:#8fa39a\">", a)
ROSTER = r"""  /* ④ 명단 — 기본 접힘(v5.6.42 #84334) · [명단 보기 (N명) ▾] 를 누를 때만 펼쳐 1~3명 직접 선택 */
  if (rosterOpen) {
    let chips = '';
    const expedListBar = v5625ListBarHtml('exped', _es0, _eg0, v5625GradeCounts(_eownedAll));
    for (const c of _eowned) {
      const ms = pickMemberState(c.id);
      const st = P.getStamina(save, c.id), stM = Math.max(1, P.staminaMaxFor(save, c.id));
      const blocked = ms.inExp || ms.injured || ms.fallen || ms.resting;
      const on = sel.indexOf(c.id) >= 0;
      const tag = ms.inExp ? '🎒 원정 중' : (ms.injured ? '🩹 부상' : (ms.fallen ? '💀 전몰' : (ms.resting ? '💤 휴식' : (save.party.indexOf(c.id) >= 0 ? '📋 편성' : ''))));
      chips += '<button class="pm-chip' + (on ? ' on' : '') + '" type="button" data-act="exped-pick" data-id="' + escHtml(c.id) + '"' + (blocked && !on ? ' disabled aria-disabled="true" style="opacity:.42"' : '') + '>' +
        '<span class="nm">' + escHtml(c.name) + ' <span style="color:#9fb0a6;font-weight:700">Lv.' + c.lv + '</span></span>' +
        (tag ? '<span class="tag">' + tag + '</span>' : '') +
        '<span class="stbar' + (st < stM * 0.25 ? ' low' : '') + '"><i style="width:' + Math.round(st / stM * 100) + '%"></i></span>' +
        '<span class="sub">' + Math.round(st) + '/' + stM + '</span></button>';
    }
    html += '<div class="exped-roster" id="expedRosterBox">' +
      '<div class="pm-sec">🧭 원정 편성 명단 <span class="n">' + _eowned.length + '명 · 최대 3명 선택</span></div>' +
      expedListBar + '<div style="margin-bottom:4px">' + (chips || '<div class="pm-empty">' + (_eownedAll.length ? '조건에 맞는 동료가 없습니다 — 다른 등급 필터를 골라 보세요.' : '원정 보낼 수 있는 동료가 없습니다.') + '</div>') + '</div>' +
      '<div class="pm-btns" style="margin-bottom:4px"><button class="btn" type="button" data-act="exped-auto"' + (sel.length >= 3 ? ' disabled aria-disabled="true" style="opacity:.45"' : '') + '>자동 편성</button><span class="pm-line" style="margin-left:4px">빈 자리에 추천(최고 등급) 자동 배치</span></div></div>';
  }
"""
old_chunk = s[a:b]
s = s[:a] + ROSTER + s[b:]
print('ok roster chunk replaced', len(old_chunk), '→', len(ROSTER))

rep("  else if (act === 'exped-zone') { state.expedZone = Number(el.dataset.zone) || 1; renderSheet(); }",
    "  else if (act === 'exped-roster') { state.expedRosterOpen = !state.expedRosterOpen; renderSheet(); return; }   /* v5.6.42 #84334: 명단 보기/접기 */\n  else if (act === 'exped-zone') { state.expedZone = Number(el.dataset.zone) || 1; renderSheet(); }", 1, 'exped-roster handler')

rep("""  else if (act === 'exped-start') {
    const sel = (state.expedSel || []).filter(id => id !== 'karina');
    const r = pickModule() && pickModule().startExpedition(save, sel, state.expedZone || 1, { baseDur: state.expedDur || 180 });""",
"""  else if (act === 'exped-start') {
    const sel = (state.expedSel || []).filter(id => id !== 'karina');
    if (!sel.length) { toast('원정 보낼 동료를 먼저 선택하세요 — [전투력순]·[등급순] 또는 [명단 보기]', ''); return; }   /* v5.6.42 #84320: 0명 안내 */
    const r = pickModule() && pickModule().startExpedition(save, sel, state.expedZone || 1, { baseDur: state.expedDur || 180 });""", 1, 'exped-start guard')

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
