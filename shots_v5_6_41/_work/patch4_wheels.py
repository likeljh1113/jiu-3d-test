#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.41 patch 4 — 물약·여정 휠 D안(장비 휠과 동일 가로 레이아웃) · 여정 리네임 · 도크 [여정] 버튼 1:1 · ×N 뱃지 정방향 · 겹침 0"""
P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, f'[{tag}] {n} != {cnt} :: {old[:120]!r}'
    s = s.replace(old, new); print('ok', tag)

# ── 1) CSS (v5640WheelCss 끝에 추가) ──
CSS_NEW = r"""
/* ═════════ v5.6.41 #83688 — 물약 · 여정 휠 = 장비 휠 «D안» 동일 레이아웃 (가운데 회전 휠 · 우측 컴팩트 카드 · 하단 안내문 바깥 아래 분리) ═════════ */
#rumorWheel,#potionWheel{--rw-cardw:clamp(206px,25vw,248px);display:block!important;padding:0!important}
#rumorWheel .jw-head,#potionWheel .jw-head{position:absolute!important;left:50%!important;top:10px!important;transform:translateX(-50%)!important;width:min(760px,calc(100vw - 24px))!important;z-index:6!important}
#rumorWheel .jw-ringwrap,#potionWheel .jw-ringwrap{position:absolute!important;left:50%!important;top:52%!important;transform:translate(-50%,-50%)!important;width:min(64vh,calc(100vw - (2 * var(--rw-cardw)) - 104px),468px)!important;height:min(64vh,calc(100vw - (2 * var(--rw-cardw)) - 104px),468px)!important;margin:0!important;z-index:3!important}
#rumorWheel .jw-card,#potionWheel .jw-card{position:absolute!important;right:clamp(6px,1.2vw,16px)!important;top:50%!important;left:auto!important;transform:translateY(-50%)!important;width:var(--rw-cardw)!important;max-height:calc(100vh - 92px)!important;overflow:auto!important;z-index:4!important}
#rumorWheel .jw-hint,#potionWheel .jw-hint{position:absolute!important;left:50%!important;bottom:10px!important;transform:translateX(-50%)!important;width:auto!important;max-width:calc(100vw - 20px)!important;text-align:center!important;z-index:5!important;white-space:nowrap}
#rumorWheel .jw-ring,#potionWheel .jw-ring{transform:none!important;transition:none!important}
#rumorWheel .jw-node,#potionWheel .jw-node{transition:transform .24s cubic-bezier(.2,.9,.3,1),width .1s,height .1s}
#rumorWheel .jw-ringwrap.drag .jw-node,#potionWheel .jw-ringwrap.drag .jw-node{transition:none!important}
#rumorWheel .jw-node .jw-ni{transform:none!important}
#rumorWheel .jw-node svg{width:40px;height:40px}
#rumorWheel .jw-node.top svg{width:50px;height:50px}
#potionWheel .jw-node .lol-ic{width:40px;height:40px}
#potionWheel .jw-node.top .lol-ic{width:50px;height:50px}
#rumorWheel .jw-node .pw-x{transform:none!important}
@media (max-width:820px){#rumorWheel,#potionWheel{--rw-cardw:clamp(180px,32vw,220px)}#rumorWheel .jw-node svg{width:32px;height:32px}#rumorWheel .jw-node.top svg{width:42px;height:42px}}
/* ── 도크 [여정] 버튼 = [물약]·[아지트]와 1:1 동일 원형 엠블럼 (지름 54px · 금테 · 아이콘 34px) ── */
#dock .dock-inner.dock3 #btnRumor{border:0!important;background:transparent!important;box-shadow:none!important;padding:0!important}
#dock .dock-inner.dock3 #btnRumor .rumor-orb-ic{width:54px!important;height:54px!important;border-radius:50%!important;position:relative!important;display:flex!important;align-items:center!important;justify-content:center!important;
  background:radial-gradient(circle at 50% 34%,#1d5c58 0%,#0d3238 42%,#06151b 78%,#030a0e 100%)!important;
  border:2px solid #e6c169!important;box-sizing:border-box!important;color:#ffe6a8!important;
  box-shadow:inset 0 0 0 1px rgba(255,240,190,.35),inset 0 2px 6px rgba(0,0,0,.65),0 0 10px -2px rgba(110,235,215,.5),0 2px 5px rgba(0,0,0,.7)!important;
  filter:drop-shadow(0 2px 4px rgba(0,0,0,.6))!important;transition:transform .12s ease,filter .12s ease!important}
#dock .dock-inner.dock3 #btnRumor .rumor-orb-ic svg{width:34px!important;height:34px!important;display:block!important}
#dock .dock-inner.dock3 #btnRumor:active .rumor-orb-ic{transform:scale(.94)!important}
#dock .dock-inner.dock3 #btnRumor.on .rumor-orb-ic{filter:drop-shadow(0 0 7px rgba(110,235,215,.95)) drop-shadow(0 2px 4px rgba(0,0,0,.6))!important}
@media (max-height:480px){#dock .dock-inner.dock3 #btnRumor .rumor-orb-ic{width:44px!important;height:44px!important}#dock .dock-inner.dock3 #btnRumor .rumor-orb-ic svg{width:28px!important;height:28px!important}}
"""
rep("""#gearWheel .gw-slot .enh{border-color:rgba(242,206,110,.55)!important;background:rgba(8,9,12,.86)!important}
`;""",
"""#gearWheel .gw-slot .enh{border-color:rgba(242,206,110,.55)!important;background:rgba(8,9,12,.86)!important}
""" + CSS_NEW + """`;""", 1, 'css v5641 wheels')

# ── 2) 도크 여정 버튼 SVG · 라벨(금빛 나침반) ──
OLD_SVG = """const SVG_COMPASS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.6"/><path d="M15.6 8.4l-2.1 5.1-5.1 2.1 2.1-5.1z"/><path d="M12 1.6v2M12 20.4v2M1.6 12h2M20.4 12h2"/></svg>';"""
NEW_SVG = """/* v5.6.41 #83733 — 여정(구 소문) 금빛·민트 고급 나침반 엠블럼 (0 크레딧 인라인 SVG · 토푸 0%) */
  const SVG_COMPASS = '<svg viewBox="0 0 40 40" fill="none" aria-hidden="true"><circle cx="20" cy="20" r="15.2" stroke="#8ff5d8" stroke-width="1.5" stroke-opacity=".85"/><circle cx="20" cy="20" r="11.4" stroke="#e6c169" stroke-width=".9" stroke-opacity=".7"/><path d="M20 4.2v3.6M20 32.2v3.6M4.2 20h3.6M32.2 20h3.6" stroke="#ffe6a8" stroke-width="1.7" stroke-linecap="round"/><path d="M26.6 13.4l-3.5 8.2-8.2 3.5 3.5-8.2z" fill="#ffe6a8" stroke="#8a5a12" stroke-width=".8" stroke-linejoin="round"/><path d="M20 15.2l1.7 4.8-4.8-1.7z" fill="#0d3238" opacity=".55"/><circle cx="20" cy="20" r="1.5" fill="#8ff5d8"/><path d="M11.6 6.4l1.4 3.6M28.4 6.4l-1.4 3.6M11.6 33.6l1.4-3.6M28.4 33.6l-1.4-3.6" stroke="#8ff5d8" stroke-width="1.1" stroke-linecap="round" stroke-opacity=".8"/></svg>';"""
rep(OLD_SVG, NEW_SVG, 1, 'svg compass')
rep("""    b.setAttribute('aria-label', '소문·추천 회전 휠'); b.title = '소문·추천 — 회전 휠 (권장 Lv · 보스 소문은 직접 확인)';
    b.innerHTML = '<span class="rumor-orb-ic" aria-hidden="true">' + SVG_COMPASS + '</span><b class="sr-only">소문</b>';""",
"""    b.setAttribute('aria-label', '여정·추천 회전 휠'); b.title = '여정 — 추천 사냥터 회전 휠 (권장 Lv · 보스 여정은 직접 확인)';
    b.innerHTML = '<span class="rumor-orb-ic" aria-hidden="true">' + SVG_COMPASS + '</span><b class="sr-only">여정</b>';""", 1, 'ensureDockButton label')
rep("""    const existing = document.getElementById('btnRumor');
    if (existing) { bindRumorButton(existing); return; }""",
"""    const existing = document.getElementById('btnRumor');
    if (existing) {
      /* v5.6.41: 정적 도크 버튼도 여정(금빛·민트 나침반) 엠블럼으로 1:1 통일 + 라벨 여정 */
      try {
        const ic = existing.querySelector('.rumor-orb-ic'); if (ic) ic.innerHTML = SVG_COMPASS;
        const sr = existing.querySelector('.sr-only'); if (sr) sr.textContent = '여정';
        existing.setAttribute('aria-label', '여정·추천 회전 휠'); existing.title = '여정 — 추천 사냥터 회전 휠 (권장 Lv · 보스 여정은 직접 확인)';
        existing.classList.add('v5641-journey');
      } catch (eS) {}
      bindRumorButton(existing); return;
    }""", 1, 'ensureDockButton existing')
# 정적 HTML 도크 버튼
rep("""<button class="medal-orb dk3" id="btnRumor" type="button" aria-label="소문·추천 회전 휠" title="소문·추천 — 회전 휠 (권장 Lv · 보스 소문은 직접 확인)">
      <span class="rumor-orb-ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.6"/><path d="M15.6 8.4l-2.1 5.1-5.1 2.1 2.1-5.1z"/><path d="M12 1.6v2M12 20.4v2M1.6 12h2M20.4 12h2"/></svg></span>
      <b class="sr-only">소문</b>
    </button>""",
"""<button class="medal-orb dk3 v5641-journey" id="btnRumor" type="button" aria-label="여정·추천 회전 휠" title="여정 — 추천 사냥터 회전 휠 (권장 Lv · 보스 여정은 직접 확인)">
      <span class="rumor-orb-ic" aria-hidden="true"><svg viewBox="0 0 40 40" fill="none" aria-hidden="true"><circle cx="20" cy="20" r="15.2" stroke="#8ff5d8" stroke-width="1.5" stroke-opacity=".85"/><circle cx="20" cy="20" r="11.4" stroke="#e6c169" stroke-width=".9" stroke-opacity=".7"/><path d="M20 4.2v3.6M20 32.2v3.6M4.2 20h3.6M32.2 20h3.6" stroke="#ffe6a8" stroke-width="1.7" stroke-linecap="round"/><path d="M26.6 13.4l-3.5 8.2-8.2 3.5 3.5-8.2z" fill="#ffe6a8" stroke="#8a5a12" stroke-width=".8" stroke-linejoin="round"/><path d="M20 15.2l1.7 4.8-4.8-1.7z" fill="#0d3238" opacity=".55"/><circle cx="20" cy="20" r="1.5" fill="#8ff5d8"/><path d="M11.6 6.4l1.4 3.6M28.4 6.4l-1.4 3.6M11.6 33.6l1.4-3.6M28.4 33.6l-1.4-3.6" stroke="#8ff5d8" stroke-width="1.1" stroke-linecap="round" stroke-opacity=".8"/></svg></span>
      <b class="sr-only">여정</b>
    </button>""", 1, 'static dock 여정')

# ── 3) 여정 휠 DOM/문구 ──
rep("""    d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true'); d.setAttribute('aria-label', '소문·추천 회전 휠');
    d.innerHTML = '<div class="jw-shade" data-rw="close"></div>' +
      '<div class="jw-head"><span class="jw-kick">소문 · 추천 사냥터 회전 휠</span><button class="jw-mini" id="rwAllBtn" type="button" data-rw="all">전체 30</button><button class="jw-close" type="button" data-rw="close">닫기</button></div>' +""",
"""    d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true'); d.setAttribute('aria-label', '여정·추천 회전 휠');
    d.innerHTML = '<div class="jw-shade" data-rw="close"></div>' +
      '<div class="jw-head"><span class="jw-kick">여정 · 추천 사냥터 회전 휠</span><button class="jw-mini" id="rwAllBtn" type="button" data-rw="all">전체 33</button><button class="jw-close" type="button" data-rw="close">닫기</button></div>' +""", 1, 'rumor dom 여정')
rep("""<div class="jw-hint" id="rwHint">한 바퀴 추천 소문 · 드래그/좌우로 밀어 회전</div>""", """<div class="jw-hint" id="rwHint">한 바퀴 추천 여정 · 드래그/좌우로 밀어 회전</div>""", 1, 'rumor hint static')

# 여정 휠 render 문구/노드 (회전 없이 노드 좌표 계산 + 아이콘 정방향 + 56px)
rep("""    if (!RW.items.length) { card.innerHTML = '<div class="jw-title">소문을 불러오는 중…</div>'; ring.innerHTML = ''; return; }""",
    """    if (!RW.items.length) { card.innerHTML = '<div class="jw-title">여정을 불러오는 중…</div>'; ring.innerHTML = ''; return; }""", 1, 'rumor loading text')
rep("""    const spType = it.speakerType === 'npc' ? 'NPC' : (it.speakerType === 'companion' ? '동료' : '소문');""",
    """    const spType = it.speakerType === 'npc' ? 'NPC' : (it.speakerType === 'companion' ? '동료' : '여정');""", 1, 'spType 여정')
rep("""      acts = '<button class="jw-act boss" type="button" data-rw="bossgo">' + '보스 소문 — 직접 확인' + '</button>';
      if (RW.confirm) acts += '<div class="jw-confirm"><span>보스 소문은 직접 확인 후에만 출발합니다 — ' + esc(it.zoneName) + ' (권장 ' + esc(lv) + ')</span><button type="button" data-rw="bossok" data-mode="fight">들어간다</button><button type="button" class="back" data-rw="bossback">물러난다</button></div>';""",
"""      acts = '<button class="jw-act boss" type="button" data-rw="bossgo">' + '보스 여정 — 직접 확인' + '</button>';
      if (RW.confirm) acts += '<div class="jw-confirm"><span>보스 여정은 직접 확인 후에만 출발합니다 — ' + esc(it.zoneName) + ' (권장 ' + esc(lv) + ')</span><button type="button" data-rw="bossok" data-mode="fight">들어간다</button><button type="button" class="back" data-rw="bossback">물러난다</button></div>';""", 1, 'boss 여정 text')
rep("""    card.innerHTML = '<div class="jw-row1"><span class="jw-chip cat" style="border-color:' + g.col + ';color:' + g.col + '">' + esc(it.category || '소문') + '</span>' + (it.isBossRumor ? '<span class="jw-chip boss">보스 소문</span>' : '') +""",
    """    card.innerHTML = '<div class="jw-row1"><span class="jw-chip cat" style="border-color:' + g.col + ';color:' + g.col + '">' + esc(it.category || '여정') + '</span>' + (it.isBossRumor ? '<span class="jw-chip boss">보스 여정</span>' : '') +""", 1, 'chip 여정')
rep("""    const step = 360 / n, R = n <= 4 ? 86 : (n <= 7 ? 112 : (n <= 11 ? 132 : 148));
    const wrapEl = d.querySelector('#rwRingWrap'); if (wrapEl) wrapEl.style.height = ((R + 58) * 2) + 'px';
    const inv = (-RW.rot).toFixed(1);
    ring.innerHTML = vis.map(function (x, i) {
      const ang = i * step * Math.PI / 180;
      const x2 = Math.sin(ang) * R, y2 = -Math.cos(ang) * R;
      const gg = rwGradeOf(x);
      return '<span class="jw-node' + (gg.cls === 'boss' ? ' boss' : '') + (i === RW.idx ? ' top' : '') + '" data-i="' + i + '" title="' + esc(x.it.title) + '" style="--rc:' + gg.col + ';--rg:' + gg.glow + ';transform:translate(' + x2.toFixed(1) + 'px,' + y2.toFixed(1) + 'px)">' +
        '<i class="jw-ni" style="transform:rotate(' + inv + 'deg)">' + RW_ICO[gg.ico] + '</i></span>';
    }).join('');""",
"""    const step = 360 / n, R = v5641RumorR(n);
    ring.innerHTML = vis.map(function (x, i) {
      const gg = rwGradeOf(x);
      return '<span class="jw-node' + (gg.cls === 'boss' ? ' boss' : '') + (i === RW.idx ? ' top' : '') + '" data-i="' + i + '" title="' + esc(x.it.title) + '" style="--rc:' + gg.col + ';--rg:' + gg.glow + '">' +
        '<i class="jw-ni">' + RW_ICO[gg.ico] + '</i></span>';
    }).join('');""", 1, 'rumor nodes no-rotate')
rep("""    if (hint) hint.textContent = RW.showAll ? ('전체 ' + RW.items.length + '개 소문 · 드래그/좌우로 밀어 회전') : ('한 바퀴 ' + n + '개 추천 소문 (Lv.' + RW.lastLv + ' 맞춤) · 드래그/좌우로 밀어 회전');""",
    """    if (hint) hint.textContent = RW.showAll ? ('전체 ' + RW.items.length + '개 여정 · 드래그/좌우로 밀어 회전') : ('한 바퀴 ' + n + '개 추천 여정 (Lv.' + RW.lastLv + ' 맞춤) · 드래그/좌우로 밀어 회전');""", 1, 'hint text 여정')

# ── 4) applyRingRot / applyPwRot — 링 회전 폐지, 노드 위치 직접 계산 (아이콘·×N 뱃지 항상 정방향) ──
rep("""  function applyRingRot() { const ring = document.getElementById('rwRing'); if (ring) ring.style.transform = 'rotate(' + RW.rot.toFixed(2) + 'deg)'; }""",
"""  /* v5.6.41 #83688 #83766 — 링 자체를 회전하지 않고 노드 «위치»만 각도로 배치(transform). 아이콘·×N 뱃지·뱃지 모서리 = 항상 정방향 고정 */
  function v5641RumorR(n) { return n <= 4 ? 104 : (n <= 7 ? 124 : (n <= 11 ? 140 : 150)); }
  function v5641PlaceRing(ring, rot, R, step) {
    if (!ring) return;
    const nodes = ring.children; const rr = Number(R) || 100, st = Number(step) || 90;
    for (let k = 0; k < nodes.length; k++) {
      const nd = nodes[k]; const ai = (nd.dataset && nd.dataset.i != null) ? Number(nd.dataset.i) : k;
      const ang = (ai * st + rot) * Math.PI / 180;
      nd.style.transform = 'translate(' + (Math.sin(ang) * rr).toFixed(1) + 'px,' + (-Math.cos(ang) * rr).toFixed(1) + 'px)';
    }
    ring.style.transform = 'none';
  }
  function applyRingRot() {
    const ring = document.getElementById('rwRing'); if (!ring) return;
    const n = (RW.vis && RW.vis.length) || RW.items.length || 1;
    const step = 360 / Math.max(1, n), R = v5641RumorR(n);
    const wrap = document.getElementById('rwRingWrap'); if (wrap) { wrap.dataset.vr = R; wrap.dataset.step = step; }
    v5641PlaceRing(ring, RW.rot, R, step);
  }""", 1, 'applyRingRot node layout')
rep("""  function applyPwRot() { const ring = document.getElementById('pwRing'); if (ring) ring.style.transform = 'rotate(' + PW.rot.toFixed(2) + 'deg)'; }""",
"""  function applyPwRot() {
    const ring = document.getElementById('pwRing'); if (!ring) return;
    const wrap = document.getElementById('pwRingWrap');
    const box = (wrap && wrap.clientWidth) ? wrap.clientWidth : 380;
    const R = Math.max(88, Math.min(146, box * 0.30));
    v5641PlaceRing(ring, PW.rot, R, 90);
  }""", 1, 'applyPwRot node layout')
# 물약 휠 render: 노드 transform 인라인 제거 (applyPwRot 가 배치)
rep("""      const ang = i * 90 * Math.PI / 180; const x2 = Math.sin(ang) * R, y2 = -Math.cos(ang) * R;
      const df2 = POTION_DEFS[kk] || { col: 1, row: 0, name: kk }, nn = save.pots[kk] || 0, on2 = !!(save.potCfg && save.potCfg.auto !== false && save.potCfg[kk] !== false);""",
"""      const df2 = POTION_DEFS[kk] || { col: 1, row: 0, name: kk }, nn = save.pots[kk] || 0, on2 = !!(save.potCfg && save.potCfg.auto !== false && save.potCfg[kk] !== false);""", 1, 'pw render node')
rep("""      return '<span class="jw-node' + (i === PW.idx ? ' top' : '') + '" data-i="' + i + '" title="' + esc(df2.name || kk) + '" style="--rc:' + gg.col + ';--rg:' + gg.glow + ';transform:translate(' + x2.toFixed(1) + 'px,' + y2.toFixed(1) + 'px)">' +""",
    """      return '<span class="jw-node' + (i === PW.idx ? ' top' : '') + '" data-i="' + i + '" title="' + esc(df2.name || kk) + '" style="--rc:' + gg.col + ';--rg:' + gg.glow + '">' +""", 1, 'pw render node html')
rep("""    const R = 84;
    ring.innerHTML = PW.order.map(function (kk, i) {""", """    ring.innerHTML = PW.order.map(function (kk, i) {""", 1, 'pw R const')
# 드래그 중 transition 해제
rep("""    wrap.addEventListener('pointerdown', function (e) { const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; RW.drag = { x0: e.clientX, rot0: RW.rot, moved: 0, ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });""",
"""    wrap.addEventListener('pointerdown', function (e) { const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; wrap.classList.add('drag'); RW.drag = { x0: e.clientX, rot0: RW.rot, moved: 0, ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });""", 1, 'rw drag class')
rep("""    const end = function () { if (!RW.drag) return; const moved = RW.drag.moved, tapI = (moved < 10) ? RW.drag.ni : null; RW.drag = null;""",
    """    const end = function () { if (!RW.drag) return; wrap.classList.remove('drag'); const moved = RW.drag.moved, tapI = (moved < 10) ? RW.drag.ni : null; RW.drag = null;""", 1, 'rw drag end class')
rep("""    wrap.addEventListener('pointerdown', function (e) { const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; PW.drag = { x0: e.clientX, rot0: PW.rot, moved: 0, ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });""",
"""    wrap.addEventListener('pointerdown', function (e) { const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; wrap.classList.add('drag'); PW.drag = { x0: e.clientX, rot0: PW.rot, moved: 0, ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });""", 1, 'pw drag class')
rep("""    const end = function () { if (!PW.drag) return; const moved = PW.drag.moved || 0, tapI = (moved < 10) ? PW.drag.ni : null; PW.drag = null;""",
    """    const end = function () { if (!PW.drag) return; wrap.classList.remove('drag'); const moved = PW.drag.moved || 0, tapI = (moved < 10) ? PW.drag.ni : null; PW.drag = null;""", 1, 'pw drag end class')
# 물약 휠 인라인 height 제거 (루트 원인)
rep("""'<div class="jw-ringwrap" id="pwRingWrap" style="height:132px"><div class="jw-ring" id="pwRing"></div></div>' +""",
    """'<div class="jw-ringwrap" id="pwRingWrap"><div class="jw-ring" id="pwRing"></div></div>' +""", 1, 'pw inline height')

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
