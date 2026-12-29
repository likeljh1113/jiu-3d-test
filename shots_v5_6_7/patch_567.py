#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.7 패치 — 동료 로스터 컴팩트 카드 그리드(5~6열) + 버전업 + 검증 API
  · 백업: shots_v5_6_7/backup/index_v566.html (원본 v5.6.6)
  · 새 localStorage 키 0 · 세이브 구조 파괴 0 · 유니코드 이모지 신규 0
"""
import io, sys, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = io.open(P, encoding='utf-8').read()
orig = s
n = 0


def rep(old, new, cnt=1):
    global s, n
    c = s.count(old)
    if c != cnt:
        raise SystemExit(f'REPLACE FAIL (count={c}, expected={cnt}): {old[:120]!r}')
    s = s.replace(old, new)
    n += 1


# ── 1. 버전 문자열 (사용자 노출 4곳) ──
rep('<title>《JIU ONLINE》 3D · v5.6.6 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.7 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.6</span>', '<span class="hud-badge">3D · v5.6.7</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.6</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.7</div>')
rep("  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.6 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.6 · ' + label);",
    "  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.7 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.7 · ' + label);")

# ── 2. CSS — 동료 로스터 카드 그리드 (v5.6.7) ──
CSS = r'''
/* ═══ v5.6.7 — 동료 로스터: 컴팩트 다크골드/글래스 카드 그리드 (1280×720 6열 · 900×432 5열)
   1:1 3D 헤드샷(object-fit:cover · center top) + 등급 테두리 글로우 + 짧은 이름 + Lv.N + 상태 미니 뱃지(텍스트/CSS 도트 · 이모지 0) ═══ */
.sheet.roster-mode{max-width:840px;padding:8px 10px calc(env(safe-area-inset-bottom,0px) + 10px)}
.sheet.roster-mode .sheet-head{margin-bottom:4px;min-height:40px}
.sheet.roster-mode .sheet-body{gap:6px;padding-bottom:2px}
.rbar{display:flex;align-items:center;gap:4px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;min-height:26px}
.rbar::-webkit-scrollbar{display:none}
.rchip{flex:0 0 auto;display:inline-flex;align-items:center;gap:4px;min-height:26px;padding:0 9px;border-radius:999px;border:1px solid rgba(200,155,60,.32);background:rgba(15,20,22,.86);color:#cbbf9f;font:inherit;font-size:10.5px;font-weight:800;cursor:pointer;white-space:nowrap}
.rchip b{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:10px;color:#8ff5d6;font-weight:800}
.rchip.on{border-color:#f2ce6e;background:linear-gradient(180deg,#5a4418,#2f2410);color:#fff3c4;box-shadow:inset 0 0 0 1px rgba(242,206,110,.45)}
.rchip.on b{color:#fff3c4}
.rchip.rsort{margin-left:auto;border-color:rgba(143,245,214,.36);color:#b9e9d8}
.rchip.rsort b{color:#8ff5d6}
.rgrid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;justify-content:center}
.rcard{position:relative;display:block;width:100%;aspect-ratio:1/1;padding:0;margin:0;border-radius:11px;border:1.5px solid var(--pc,#8e9bb0);background:#080b0f;overflow:hidden;cursor:pointer;font:inherit;text-align:left;color:#fff;box-shadow:0 0 12px -6px var(--pc,#8e9bb0);-webkit-tap-highlight-color:transparent}
.rcard:focus-visible{outline:2px solid #f2ce6e;outline-offset:1px}
.rcard[data-grade="uncommon"]{--pc:#4ade80;box-shadow:0 0 14px -5px #4ade80,inset 0 0 0 1px rgba(120,240,170,.22)}
.rcard[data-grade="rare"]{--pc:#4aa2ff;box-shadow:0 0 15px -4px #4aa2ff,inset 0 0 0 1px rgba(120,190,255,.30)}
.rcard[data-grade="epic"]{--pc:#b06bff;box-shadow:0 0 17px -3px #b06bff,inset 0 0 0 1px rgba(200,140,255,.36)}
.rcard[data-grade="legend"]{--pc:#ffc94d;box-shadow:0 0 18px -2px #ffc94d,0 0 32px -12px #fff0b8,inset 0 0 0 1px rgba(255,225,150,.46)}
.rcard[data-grade="hidden"]{--pc:#ffe8a3;border-color:#ffe8a3;box-shadow:0 0 18px -2px #ffd25a,0 0 30px -8px #ff6ad5,inset 0 0 0 1px rgba(255,232,163,.5)}
.rcard .rc-shot{position:absolute;inset:0;width:100%;height:100%;display:block;object-fit:cover;object-position:center top;background:linear-gradient(180deg,#141923,#090b10)}
.rcard .rc-shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,6,9,0) 40%,rgba(4,6,9,.52) 64%,rgba(4,6,9,.96) 100%);pointer-events:none}
.rcard .rc-top{position:absolute;left:4px;right:4px;top:4px;display:flex;align-items:flex-start;justify-content:space-between;gap:3px;z-index:2;pointer-events:none}
.rcard .rc-st{display:inline-flex;align-items:center;gap:3px;padding:1px 5px;border-radius:999px;font-size:8.5px;font-weight:900;letter-spacing:.02em;background:rgba(6,10,14,.78);border:1px solid rgba(200,155,60,.4);color:#cbbf9f;white-space:nowrap;line-height:1.35}
.rcard .rc-st::before{content:'';width:5px;height:5px;border-radius:50%;background:currentColor;box-shadow:0 0 5px currentColor;flex:0 0 auto}
.rcard .rc-st.s-lead{color:#ffe08a;border-color:rgba(255,224,138,.6)}
.rcard .rc-st.s-party{color:#8ff5d6;border-color:rgba(143,245,214,.6)}
.rcard .rc-st.s-exp{color:#9fd0ff;border-color:rgba(159,208,255,.55)}
.rcard .rc-st.s-rest{color:#d8c8ff;border-color:rgba(216,200,255,.55)}
.rcard .rc-st.s-fall{color:#ff8a7a;border-color:rgba(255,138,122,.55)}
.rcard .rc-tr{display:flex;align-items:center;gap:2px}
.rcard .rc-lock{display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:50%;background:rgba(6,10,14,.8);border:1px solid rgba(242,206,110,.6);color:#ffe08a}
.rcard .rc-lock svg{width:9px;height:9px}
.rcard .rc-flag{display:inline-flex;align-items:center;padding:1px 4px;border-radius:999px;font-size:7.5px;font-weight:900;background:rgba(6,10,14,.8);border:1px solid rgba(242,206,110,.55);color:#ffe9a8;white-space:nowrap;line-height:1.35}
.rcard .rc-flag.dop{color:#ffd0f2;border-color:rgba(255,120,220,.55)}
.rcard .rc-info{position:absolute;left:5px;right:5px;bottom:4px;z-index:2;display:flex;flex-direction:column;gap:0;text-align:left;min-width:0;pointer-events:none}
.rcard .rc-name{display:block;font-family:Hahmlet,Pretendard,serif;font-size:12.5px;font-weight:900;line-height:1.14;color:#fff;text-shadow:0 1px 3px #000,0 0 10px rgba(0,0,0,.85);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rcard .rc-name.long{font-size:10.5px}
.rcard .rc-lv{display:block;font-size:9px;font-weight:800;color:var(--pc,#cfd6e2);font-family:"JetBrains Mono",ui-monospace,monospace;text-shadow:0 1px 2px #000;line-height:1.25}
.rcard.is-lead{border-color:#ffe8a3}
.rsec{margin-top:2px}
.rcount{font-size:10px;color:#8fa39a;text-align:left;padding:0 2px}
/* 상세 (카드 탭) */
.rd-head{display:flex;align-items:center;gap:9px;padding:8px;border:1px solid rgba(200,155,60,.34);border-radius:14px;background:linear-gradient(180deg,rgba(20,26,32,.95),rgba(10,14,18,.95));box-shadow:inset 0 0 0 1px rgba(242,206,110,.08)}
.rd-portwrap{flex:0 0 auto;width:92px;height:92px;border-radius:12px;overflow:hidden;border:1.5px solid var(--gc,#8e9bb0);box-shadow:0 0 16px -6px var(--gc,#8e9bb0);background:#0b0e14}
.rd-port{width:100%;height:100%;display:block;object-fit:cover;object-position:center top}
.rd-ht{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:3px}
.rd-name{font-family:Hahmlet,Pretendard,serif;font-size:19px;font-weight:900;color:#fff;line-height:1.15;display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.rd-meta{font-size:11px;font-weight:800;color:#cbd5df;letter-spacing:-.01em}
.rd-trait{font-size:11px;font-weight:800;color:#dbe1e8;display:flex;align-items:center;gap:4px}
.rd-trait b{font-weight:900}
.rd-trait svg{width:13px;height:13px}
.rd-actions{display:flex;gap:5px;flex-wrap:wrap;margin-top:3px}
.rd-actions .btn{min-height:34px;padding:0 10px;font-size:11.5px;border-radius:10px}
.rd-lead{display:inline-flex;align-items:center;min-height:34px;padding:0 4px;font-size:11.5px;font-weight:800;color:#ffe08a}
.rd-body{display:flex;flex-direction:column;gap:6px}
.rd-body .cdetail{padding:8px 9px;border:1px solid rgba(200,155,60,.22);border-radius:12px;background:rgba(11,16,19,.82)}
'''
rep('\n</style>', CSS + '\n</style>')

# ── 3. fitRosterGrid + renderSheet roster-mode 토글 ──
anchor_fit = "window.addEventListener('resize', () => { try { if (state.sheet === 'summon') fitSummonCards(); } catch (e) {} });\n"
FIT = r'''/* v5.6.7 — 동료 로스터 카드 그리드 자동 사이징: 1280×720 6열 · 900×432 5열 · 카드 1:1 */
function rosterStatusOf(c) {
  if (!c) return null;
  if (c.id === 'karina' || c.first) return { k: 'lead', label: '리더' };
  let ms = { inExp: false, injured: false, fallen: false, resting: false };
  try { ms = pickMemberState(c.id); } catch (e) {}
  if (ms.fallen) return { k: 'fall', label: '전몰' };
  if (ms.inExp) return { k: 'exp', label: '원정' };
  if (ms.injured) return { k: 'fall', label: '부상' };
  if (isDuelResting(c.id)) return { k: 'rest', label: '휴식' };
  if ((save.party || []).includes(c.id) || mainPartyIds().indexOf(c.id) >= 0) return { k: 'party', label: '출격' };
  return null;
}
function rosterCardHtml(c) {
  const G = GRADES[c.grade] || { color: '#cfd6e2' };
  const st = rosterStatusOf(c);
  const port = (c.key && MODELS[c.key]) ? ('assets/portraits/' + c.key + '.webp') : '';
  const nm = String(c.name || '');
  const long = nm.length >= 6 ? ' long' : '';
  const lock = compLocked(c.id) ? ('<span class="rc-lock" title="잠금 ON — 자동 선택·일괄 합성 제외">' + LOCK_SVG + '</span>') : '';
  const flag = c.first ? '<span class="rc-flag">태초</span>' : (c.doppel ? '<span class="rc-flag dop">도플</span>' : '');
  return '<button class="rcard' + ((c.id === 'karina' || c.first) ? ' is-lead' : '') + '" type="button" data-act="roster-open" data-cid="' + escHtml(c.id) + '" data-grade="' + c.grade + '" data-key="' + escHtml(c.key || '') + '" data-name="' + escHtml(nm) + '" style="--pc:' + G.color + ';--gc:' + G.color + '" aria-label="' + escHtml(nm) + ' Lv.' + c.lv + ' 상세">' +
    (port ? ('<img class="rc-shot" src="' + port + '" alt="" draggable="false" loading="lazy">') : '<span class="rc-shot"></span>') +
    '<span class="rc-shade"></span>' +
    '<span class="rc-top">' + (st ? ('<span class="rc-st s-' + st.k + '">' + st.label + '</span>') : '<span></span>') + '<span class="rc-tr">' + flag + lock + '</span></span>' +
    '<span class="rc-info"><span class="rc-name' + long + '">' + escHtml(nm) + '</span><span class="rc-lv">Lv.' + c.lv + '</span></span>' +
    '</button>';
}
function fitRosterGrid() {
  try {
    const grid = document.getElementById('rosterGrid'); if (!grid) return null;
    const body = document.getElementById('sheetBody'); if (!body) return null;
    const cards = grid.querySelectorAll('.rcard'); if (!cards.length) return null;
    const cols = innerWidth >= 1100 ? 6 : (innerWidth < 560 ? 4 : 5);
    grid.style.gridTemplateColumns = '';
    const cs = getComputedStyle(body);
    const padL = parseFloat(cs.paddingLeft) || 0, padR = parseFloat(cs.paddingRight) || 0, padB = parseFloat(cs.paddingBottom) || 0;
    const gap = 5;
    const availW = body.clientWidth - padL - padR;
    const byW = Math.floor((availW - gap * (cols - 1)) / cols);
    const bRect = body.getBoundingClientRect(), gRect = grid.getBoundingClientRect();
    if (!(bRect.height > 20) || !(byW > 20)) return null;   // 모달이 숨겨진 상태(display:none)에서는 계산 보류
    const offTop = gRect.top - bRect.top + body.scrollTop;
    const availH = bRect.height - offTop - padB - 2;
    const rowsVisible = cols >= 6 ? 3 : 2;
    const byH = Math.floor((availH - gap * (rowsVisible - 1)) / rowsVisible);
    const size = Math.max(72, Math.min(byW, Math.max(72, byH)));
    grid.style.gridTemplateColumns = 'repeat(' + cols + ', ' + size + 'px)';
    grid.style.justifyContent = 'center';
    return { cols: cols, size: size, byW: byW, byH: byH, availW: availW, availH: +availH.toFixed(1), rowsVisible: rowsVisible };
  } catch (e) { return null; }
}
window.addEventListener('resize', () => { try { if (state.sheet === 'roster') fitRosterGrid(); } catch (e) {} });
'''
rep(anchor_fit, anchor_fit + FIT)

rep("  if (sheetEl) sheetEl.classList.toggle('synth-mode', sh === 'synth');   // v5.6.3: 합성 모달 — 제단 v2 / 고딕 대도서관 실사 배경 + 글래스 HUD\n",
    "  if (sheetEl) sheetEl.classList.toggle('synth-mode', sh === 'synth');   // v5.6.3: 합성 모달 — 제단 v2 / 고딕 대도서관 실사 배경 + 글래스 HUD\n"
    "  if (sheetEl) sheetEl.classList.toggle('roster-mode', sh === 'roster');   // v5.6.7: 동료 로스터 컴팩트 카드 그리드 (5~6열)\n")

# ── 4. roster 분기 교체 ──
start = s.index("    if (sh === 'roster') {\n      let html = '<div class=\"sheet-user\" id=\"sheetUser\">")
end = s.index("    } else {\n      // 편성\n      if (state.pickSlot >= 0 && state.pickSlot < PARTY_MAX) {")
NEW_ROSTER = r'''    if (sh === 'roster') {
      /* v5.6.7 — 동료 로스터: 컴팩트 다크골드/글래스 카드 그리드 (1280×720 6열 · 900×432 5열)
         카드 = 1:1 3D 헤드샷(object-fit:cover · center top) + 등급 테두리 글로우 + 짧은 이름 + Lv.N + 상태 미니 뱃지(텍스트/CSS 도트 · 이모지 0)
         카드를 탭하면 상세(스탯·성향·스킬·장비 요약·잠금·편성) 화면 — 기존 액션 경로 전부 유지 */
      const openC = state.openRosterCid ? compById(state.openRosterCid) : null;
      if (openC) {
        const G = GRADES[openC.grade], T = traitOf(openC);
        const tag = openC.first ? ' <span class="card-tag">[태초의]</span>' : (openC.doppel ? ' <span class="card-tag dop">[성좌의 도플갱어]</span>' : '');
        const inParty = !!(openC.id === 'karina' || openC.first || (save.party || []).includes(openC.id) || mainPartyIds().indexOf(openC.id) >= 0);
        const ms = pickMemberState(openC.id);
        const blocked = !!(ms.inExp || ms.injured || ms.fallen || isDuelResting(openC.id));
        const port = (openC.key && MODELS[openC.key]) ? ('assets/portraits/' + openC.key + '.webp') : '';
        let html = '<div class="rd-head" id="rosterDetail" style="--gc:' + G.color + '">' +
          '<div class="rd-portwrap">' + (port ? ('<img class="rd-port" src="' + port + '" alt="" draggable="false">') : '') + '</div>' +
          '<div class="rd-ht"><div class="rd-name">' + escHtml(openC.name) + tag + '</div>' +
          '<div class="rd-meta"><b style="color:' + G.color + '">' + G.name + '</b> · ' + (openC.sex === 'f' ? '여' : '남') + ' · ' + escHtml(openC.race) + ' · Lv.' + openC.lv + ' · ' + openC.cm + 'cm</div>' +
          '<div class="rd-trait">' + emblemOf(T) + ' <b>«' + escHtml(T.name) + '»</b>' + (compLocked(openC.id) ? ' · <span style="color:#ffe08a">잠금 ON</span>' : '') + '</div>' +
          '<div class="rd-actions">' +
            '<button class="btn" type="button" data-act="roster-close">목록</button>' +
            '<button class="btn" type="button" data-act="roster-gear" data-cid="' + escHtml(openC.id) + '">장비·가방</button>' +
            (openC.id !== 'karina' ? (inParty
              ? '<button class="btn" type="button" data-act="roster-unassign" data-cid="' + escHtml(openC.id) + '">편성 빼기</button>'
              : '<button class="btn primary" type="button" data-act="roster-assign" data-cid="' + escHtml(openC.id) + '"' + (blocked ? ' disabled aria-disabled="true" style="opacity:.45"' : '') + '>출격 편성</button>')
              : '<span class="rd-lead">리더 (고정)</span>') +
          '</div></div></div>';
        html += '<div class="rd-body">' + detailHtml(openC) + '</div>';
        sheetBody.innerHTML = html;
        sheetBody.scrollTop = 0;
        sheetFoot.innerHTML = '<span class="hud-sub">' + escHtml(openC.name) + ' 상세 · 잠금 ON 이면 자동 선택·일괄 합성에서 제외</span><button class="btn" type="button" data-act="roster-close">목록</button><button class="btn primary" type="button" data-act="close">닫기</button>';
      } else {
        const RF = state.rosterFilter || 'all';
        const RS = state.rosterSort || 'grade';
        const owned = (save.owned || []).slice();
        const stMap = new Map();
        owned.forEach(c => stMap.set(c.id, rosterStatusOf(c)));
        const cnt = { all: owned.length, party: 0, exp: 0, lock: 0 };
        owned.forEach(c => {
          const st = stMap.get(c.id);
          if (st && (st.k === 'party' || st.k === 'lead')) cnt.party++;
          if (st && st.k === 'exp') cnt.exp++;
          if (compLocked(c.id)) cnt.lock++;
        });
        let list = owned.filter(c => {
          if (RF === 'party') { const st = stMap.get(c.id); return !!(st && (st.k === 'party' || st.k === 'lead')); }
          if (RF === 'exp') { const st = stMap.get(c.id); return !!(st && st.k === 'exp'); }
          if (RF === 'lock') return compLocked(c.id);
          return true;
        });
        const rankOf = c => ((GRADES[c.grade] || {}).rank || 0);
        if (RS === 'lv') list.sort((a, b) => (b.lv - a.lv) || (rankOf(b) - rankOf(a)) || String(a.name).localeCompare(String(b.name), 'ko'));
        else if (RS === 'name') list.sort((a, b) => String(a.name).localeCompare(String(b.name), 'ko'));
        else list.sort((a, b) => (rankOf(b) - rankOf(a)) || (b.lv - a.lv) || String(a.name).localeCompare(String(b.name), 'ko'));
        const sortLabel = { grade: '등급순', lv: '레벨순', name: '이름순' }[RS] || '등급순';
        const chip = (key, label, count) => '<button class="rchip' + (RF === key ? ' on' : '') + '" type="button" data-act="roster-filter" data-filter="' + key + '" aria-pressed="' + (RF === key) + '">' + label + ' <b>' + count + '</b></button>';
        let bar = '<div class="rbar" id="rosterBar" role="toolbar" aria-label="동료 필터 · 정렬">' +
          chip('all', '전체', cnt.all) + chip('party', '출격', cnt.party) + chip('exp', '원정', cnt.exp) + chip('lock', '잠금', cnt.lock) +
          '<button class="rchip rsort" type="button" data-act="roster-sort" title="정렬 변경 (등급 → 레벨 → 이름)">정렬 <b>' + sortLabel + '</b></button>' +
          '</div>';
        let grid = '<div class="rgrid" id="rosterGrid" data-filter="' + RF + '" data-sort="' + RS + '">' +
          (list.length ? list.map(rosterCardHtml).join('') : '') + '</div>';
        let html = bar + grid;
        if (!list.length) html += '<div class="empty-note">조건에 맞는 동료가 없어요.<br>다른 필터를 골라 보세요.</div>';
        html += '<div class="rcount" id="rosterCount">표시 ' + list.length + ' / ' + owned.length + '명 · 카드를 탭하면 상세 · ' + (RF === 'all' ? '등급 높은 순' : '필터 적용 중') + '</div>';
        html += v56FallenHtml();   // v5.6: 전몰 명단(24h 유예) · 부활 주문서 사용
        sheetBody.innerHTML = html;
        sheetFoot.innerHTML = '<span class="hud-sub">아이디 <b>' + escHtml(save.name || '마스터') + '</b></span><button class="btn" type="button" data-act="duel-open">' + DUEL_SWORD_SVG + '결투</button><button class="btn" type="button" data-act="rename">✏️ 성좌명 변경</button><button class="btn primary" type="button" data-act="close">닫기</button>';
        try { fitRosterGrid(); } catch (e) {}
      }
'''
s = s[:start] + NEW_ROSTER + s[end:]
n += 1

# ── 5. sheetBody 클릭 핸들러 — 로스터 액션 ──
anchor_click = "  const act = el.dataset.act;\n  if (v56SheetAct(act, el)) return;   // v5.6: 아지트 · 전몰 부활 · 오토 물약 · 합성 · 일일 퀘스트\n"
NEW_CLICK = r'''  const act = el.dataset.act;
  /* v5.6.7 — 동료 로스터 카드 그리드 동작 */
  if (act === 'roster-open') {
    const cid = el.dataset.cid || null;
    if (cid && compById(cid)) { state.openRosterCid = cid; renderSheet(); sheetBody.scrollTop = 0; }
    return;
  }
  if (act === 'roster-close') { state.openRosterCid = null; renderSheet(); sheetBody.scrollTop = 0; return; }
  if (act === 'roster-filter') { state.rosterFilter = el.dataset.filter || 'all'; renderSheet(); sheetBody.scrollTop = 0; return; }
  if (act === 'roster-sort') { const ord = ['grade', 'lv', 'name']; const cur = state.rosterSort || 'grade'; state.rosterSort = ord[(ord.indexOf(cur) + 1) % ord.length]; renderSheet(); sheetBody.scrollTop = 0; return; }
  if (act === 'roster-assign') {
    const cid = el.dataset.cid, c = compById(cid); if (!c) return;
    let slot = -1; for (let i = 0; i < PARTY_MAX; i++) { if (!(save.party || [])[i]) { slot = i; break; } }
    if (slot < 0) { toast('편성 자리가 가득 찼어요 — 편성 탭에서 교체하세요', ''); return; }
    changeParty(slot, cid, 'add'); return;
  }
  if (act === 'roster-unassign') {
    const cid = el.dataset.cid; const idx = (save.party || []).indexOf(cid);
    if (idx >= 0) changeParty(idx, null); return;
  }
  if (act === 'roster-gear') {
    const cid = el.dataset.cid; if (!compById(cid)) return;
    const inP = cid === 'karina' || mainPartyIds().indexOf(cid) >= 0;
    if (!inP) { toast('출격 편성 후 장비·가방에서 착용할 수 있어요', ''); return; }
    state.bagWearer = cid; state.bagTab = 'equip';
    openSheet('bag'); return;
  }
  if (v56SheetAct(act, el)) return;   // v5.6: 아지트 · 전몰 부활 · 오토 물약 · 합성 · 일일 퀘스트
'''
rep(anchor_click, NEW_CLICK)

# ── 6. openSheet — 탭 전환 시 상세 닫기 ──
rep("  state.sheet = name;\n  state.pickSlot = -1;\n",
    "  if (name !== state.sheet) state.openRosterCid = null;   // v5.6.7: 다른 탭으로 나가면 로스터 상세 닫기\n  state.sheet = name;\n  state.pickSlot = -1;\n")

# openSheet: 모달 표시 후 로스터 그리드 자동 사이징 (display:none 상태에서는 치수 측정 불가)
rep("  sheetModal.style.display = 'flex';\n  sheetModal.classList.add('open');\n  sheetBody.scrollTop = 0;\n  unlockAudio();\n",
    "  sheetModal.style.display = 'flex';\n  sheetModal.classList.add('open');\n  sheetBody.scrollTop = 0;\n  try { if (name === 'roster') fitRosterGrid(); } catch (e) {}   // v5.6.7: 표시 직후 카드 그리드 실측 사이징\n  unlockAudio();\n")

# ── 7. 검증 API — A.v567() · A.rosterLayoutInfo() ──
anchor_api = "  /* ═══ v5.6.6 검증 API — Tripo 3D 무기 6종 GLB · 알 스포 방지 · 5×2 카드 · 지휘 태그 칩 ═══ */\n"
API = r'''  /* ═══ v5.6.7 검증 API — 29종 3D 초상화 통일 · 동료 로스터 5~6열 카드 그리드 ═══ */
  A.v567 = () => {
    const emojiCount = (t) => ((t || '').match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu) || []).length;
    const PORT_KEYS = ['assassin_common_f','assassin_rare_f','assassin_uncommon_m','bea','bella','elin','garent','jade','kaien','karina','kartoon','lancer_common_m','lancer_rare_m','lancer_uncommon_f','magic03_m','magic04_f','magic05_m_mage','magic06_f_mage','morgana','normal01_m','normal02_f','rare01_m_lord','rare02_f_lord','rowen','seiren','serena','sword_saint_v4','yurian','yurina'];
    return {
      version: 'v5.6.7', title: document.title,
      badge: (document.querySelector('.hud-chip .hud-badge') || {}).textContent || null,
      kicker: (Array.from(document.querySelectorAll('.sheet-kicker')).map(e => e.textContent || '').find(t => /v\d\.\d/.test(t)) || null),
      vw: innerWidth, vh: innerHeight,
      errN: (window.__errors || []).length, errs: (window.__errors || []).slice(-8), loopErrN: state.loopErrN || 0,
      emojiBody: emojiCount(document.body.innerText || ''), emojiNew: emojiCount((document.getElementById('rosterGrid') || {}).innerText || '') + emojiCount((document.getElementById('sheetBody') || {}).innerText || ''),
      saveKeys: (() => { try { return Object.keys(localStorage); } catch (e) { return []; } })(),
      portraitKeys: PORT_KEYS.slice(), portraitCount: PORT_KEYS.length,
      owned: (save && save.owned) ? save.owned.length : 0, party: save ? (save.party || []).length : 0,
      openRosterCid: state.openRosterCid || null, rosterFilter: state.rosterFilter || 'all', rosterSort: state.rosterSort || 'grade',
      sheet: state.sheet || null
    };
  };
  A.rosterLayoutInfo = () => {
    const body = document.getElementById('sheetBody'); const grid = document.getElementById('rosterGrid');
    const sh = document.querySelector('#sheetModal .sheet');
    if (!grid) {
      const det = document.getElementById('rosterDetail');
      return { exists: false, detailOpen: !!det, sheet: sh ? (() => { const r = sh.getBoundingClientRect(); return { w: +r.width.toFixed(1), h: +r.height.toFixed(1), x: +r.x.toFixed(1), y: +r.y.toFixed(1) }; })() : null,
        detailText: det ? det.innerText.slice(0, 600) : null, detailName: det ? (det.querySelector('.rd-name') || {}).textContent : null,
        detailPort: det ? ((det.querySelector('img.rd-port') || {}).getAttribute ? det.querySelector('img.rd-port').getAttribute('src') : null) : null,
        detailActs: body ? Array.from(body.querySelectorAll('[data-act]')).map(e => e.dataset.act) : [],
        detailHasStats: !!(body && body.querySelector('.statgrid')), detailHasSkills: !!(body && body.querySelector('.skill-box')), detailHasLock: !!(body && body.querySelector('.lockbtn')) };
    }
    const cards = Array.from(grid.querySelectorAll('.rcard'));
    const rects = cards.map(c => { const r = c.getBoundingClientRect(); return { w: +r.width.toFixed(1), h: +r.height.toFixed(1), x: +r.x.toFixed(1), y: +r.y.toFixed(1), bottom: +r.bottom.toFixed(1), right: +r.right.toFixed(1) }; });
    const first = cards[0]; const img = first ? first.querySelector('img.rc-shot') : null;
    const ics = img ? getComputedStyle(img) : null;
    const colsEl = getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean).length;
    const rows = rects.length ? new Set(rects.map(r => Math.round(r.y))).size : 0;
    const perRow = rects.length ? new Set(rects.map(r => Math.round(r.x))).size : 0;
    const bRect = body ? body.getBoundingClientRect() : null; const shr = sh ? sh.getBoundingClientRect() : null;
    const statuses = cards.map(c => (c.querySelector('.rc-st') || {}).textContent || null);
    const stSet = {}; statuses.forEach(t => { if (t) stSet[t] = (stSet[t] || 0) + 1; });
    return { exists: true, detailOpen: false, n: cards.length, cols: colsEl, rows: rows, perRow: perRow,
      firstCard: rects[0] || null, aspect: rects.length && rects[0].h ? +(rects[0].w / rects[0].h).toFixed(3) : null,
      gridInl: grid.style.gridTemplateColumns || null,
      img: img ? { src: img.getAttribute('src'), objectFit: ics.objectFit, objectPosition: ics.objectPosition, naturalW: img.naturalWidth, naturalH: img.naturalHeight } : null,
      imgAllLoaded: cards.every(c => { const im = c.querySelector('img.rc-shot'); return im && im.complete && im.naturalWidth === 400 && im.naturalHeight === 400; }),
      imgCount: cards.filter(c => c.querySelector('img.rc-shot')).length,
      statuses: stSet, lockIcons: grid.querySelectorAll('.rc-lock').length, flags: grid.querySelectorAll('.rc-flag').length,
      chips: Array.from(document.querySelectorAll('#rosterBar .rchip')).map(c => c.textContent.trim()),
      activeChip: (document.querySelector('#rosterBar .rchip.on') || {}).textContent || null,
      filter: grid.dataset.filter || null, sort: grid.dataset.sort || null,
      sheet: shr ? { x: +shr.x.toFixed(1), y: +shr.y.toFixed(1), w: +shr.width.toFixed(1), h: +shr.height.toFixed(1), bottom: +(shr.y + shr.height).toFixed(1) } : null,
      body: body ? { clientH: body.clientHeight, scrollH: body.scrollHeight, clientW: body.clientWidth, scrollW: body.scrollWidth, top: +bRect.top.toFixed(1), bottom: +bRect.bottom.toFixed(1) } : null,
      allCardsInsideWidth: rects.length ? rects.every(r => r.right <= bRect.right + 1 && r.x >= bRect.x - 1) : null,
      visibleRows: rects.length && bRect ? new Set(rects.filter(r => r.bottom <= bRect.bottom + 1).map(r => Math.round(r.y))).size : 0,
      cardsOnScreenFirstRow: rects.slice(0, 6).every(r => r.bottom <= innerHeight + 1 && r.right <= innerWidth + 1 && r.x >= 0 && r.y >= 0),
      emojiCards: (() => { let k = 0; cards.forEach(c => { k += ((c.innerText || '').match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu) || []).length; }); return k; })() };
  };
'''
rep(anchor_api, API + anchor_api)

io.open(P, 'w', encoding='utf-8').write(s)
print('PATCH OK — replacements:', n, 'size', len(orig), '->', len(s))
