#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 patch 3 — 소문/물약/장비 휠 개편
   · #83078·#83092·#83104 소문 휠 내 레벨 ±5 필터(열 때·레벨업마다 재계산) · 폴백 3개 · [전체 30]/[내 레벨만] 토글 · 하단 문구
   · #83116·#83130 물약 휠 노드 아이콘 + ×N 뱃지 + AUTO ON 링 · 카드 [복용]+[AUTO ON/OFF] + 미니 전체 토글 + 임계값 1줄
   · #83142 소문 카드 컴팩트 · #83154 소문 노드 카테고리 아이콘(SVG · tofu 0%) · #83166 양 휠 노드 48~56px + 등급 컬러
   · #83190 장비/물약/소문 휠 겉틀·박스·겉 원형 링 제거 → 아이콘 글로우만
"""
import re
P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, f'[{tag}] {n} != {cnt} :: {old[:100]!r}'
    s = s.replace(old, new)
    print('ok', tag)

# ── 1) CSS2 주입 ─────────────────────────────────────────────
anchor = "  (function () { try { const st = document.createElement('style'); st.id = 'v5638Css'; st.textContent = CSS; (document.body || document.documentElement).appendChild(st); } catch (e) {} })();\n"
assert s.count(anchor) == 1
CSS2 = r"""
  /* ═════════ v5.6.40 휠 개편 CSS (#83078~#83190) — 겉틀 제거 · 아이콘 중심 48~56px · 등급 글로우 · 카드 컴팩트 ═════════ */
  (function () { try {
    const CSS2 = `
#rumorWheel .jw-card,#potionWheel .jw-card{width:min(400px,calc(100vw - 24px));max-height:40vh;padding:8px 10px 8px;border-radius:12px}
#rumorWheel .jw-head,#potionWheel .jw-head{width:min(400px,calc(100vw - 24px));gap:6px}
#rumorWheel .jw-head>*,#potionWheel .jw-head>*{flex:0 0 auto;white-space:nowrap}
#rumorWheel .jw-title,#potionWheel .jw-title{margin:3px 0 1px;font-size:15px}
#rumorWheel .jw-zone{font-size:10.5px}
#rumorWheel .jw-line{margin:3px 0 0;font-size:11px;line-height:1.34;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
#rumorWheel .jw-row1,#potionWheel .jw-row1{gap:5px}
#rumorWheel .jw-acts,#potionWheel .jw-acts{margin-top:6px;gap:5px}
#rumorWheel .jw-act,#potionWheel .jw-act{flex:1 1 86px;min-height:34px;font-size:11px;border-radius:9px}
#rumorWheel .jw-confirm{padding:6px 8px;font-size:11px;margin-top:6px}
#rumorWheel .jw-chip,#potionWheel .jw-chip{font-size:9px;padding:1px 6px}
#rumorWheel .jw-lv,#potionWheel .jw-lv{font-size:10px}
#rumorWheel .jw-mini,#potionWheel .jw-mini{margin-left:auto;min-height:24px;padding:0 8px;border-radius:8px;border:1px solid rgba(200,170,90,.45);background:rgba(12,16,20,.9);color:#cfc7b0;font:inherit;font-size:9.5px;font-weight:900;cursor:pointer}
#rumorWheel .jw-mini.on,#potionWheel .jw-mini.on{border-color:#ffd98a;color:#ffe9a8;box-shadow:0 0 10px -4px #ffd25a}
#rumorWheel .jw-pots{display:none}
#potionWheel .jw-pots{display:flex;gap:4px;margin-top:5px;flex-wrap:wrap;align-items:center}
#potionWheel .jw-pots button{min-height:26px;padding:0 7px;border-radius:7px;border:1px solid rgba(200,155,60,.4);background:rgba(16,18,22,.9);color:#e9e2cf;font:inherit;font-size:10px;font-weight:900;cursor:pointer}
#potionWheel .jw-pots button.on{border-color:#ffd98a;color:#fff2c8;box-shadow:0 0 10px -5px #ffd25a}
/* ── 노드: 겉틀·박스·배경 전부 제거 · 아이콘 자체 글로우만 (#83166 · #83190) ── */
#rumorWheel .jw-ringwrap{height:260px}
#potionWheel .jw-ringwrap{height:210px}
#rumorWheel .jw-node,#potionWheel .jw-node{width:48px;height:48px;margin:-24px 0 0 -24px;border:none!important;background:transparent!important;box-shadow:none!important;border-radius:0;display:flex;align-items:center;justify-content:center;color:var(--rc,#cfd6e2);filter:drop-shadow(0 0 6px var(--rg,rgba(207,214,226,.6)));transition:width .1s,height .1s}
#rumorWheel .jw-node .jw-ni{display:flex;align-items:center;justify-content:center;width:100%;height:100%}
#rumorWheel .jw-node svg{width:34px;height:34px;display:block;filter:drop-shadow(0 1px 2px rgba(0,0,0,.9))}
#potionWheel .jw-node .pw-ic{position:relative;display:flex;align-items:center;justify-content:center;width:100%;height:100%}
#potionWheel .jw-node .lol-ic{width:36px;height:36px;display:block}
#rumorWheel .jw-node.top,#potionWheel .jw-node.top{width:56px;height:56px;margin:-28px 0 0 -28px;filter:drop-shadow(0 0 9px var(--rg,rgba(255,255,255,.75))) drop-shadow(0 0 2px #000)}
#rumorWheel .jw-node.top svg{width:44px;height:44px}
#potionWheel .jw-node.top .lol-ic{width:46px;height:46px}
#rumorWheel .jw-node.boss{filter:drop-shadow(0 0 7px rgba(255,110,90,.9))}
#rumorWheel .jw-node.sel{filter:drop-shadow(0 0 10px #ffffff) drop-shadow(0 0 18px var(--rg,rgba(255,255,255,.7)))}
#potionWheel .jw-node .pw-x{position:absolute;right:-4px;bottom:-4px;min-width:20px;height:16px;padding:0 4px;border-radius:8px;background:rgba(6,9,12,.92);color:#fff3c8;font-size:10px;font-weight:900;line-height:16px;text-align:center;font-family:"JetBrains Mono",ui-monospace,monospace;box-shadow:0 0 0 1px rgba(255,255,255,.16)}
#potionWheel .jw-node .pw-on{position:absolute;left:2px;top:2px;right:2px;bottom:2px;border-radius:50%;border:1px solid rgba(255,216,130,.85);box-shadow:0 0 10px rgba(255,210,120,.7),inset 0 0 8px rgba(255,210,120,.28);pointer-events:none}
#potionWheel .jw-potbig{display:flex;align-items:center;gap:7px}
#potionWheel .jw-potbig .bigic{width:38px;height:38px;border:none!important;background:none!important;box-shadow:none!important}
#potionWheel .jw-potbig .bigic > span{width:36px;height:36px}
#potionWheel .jw-potbig .nm{font-size:13.5px}
#potionWheel .jw-potbig .cnt{font-size:10.5px}
/* ── 장비 휠 — 겉틀/원형 링/슬롯 박스 제거 (#83190) ── */
#gearWheel .gw-ring::before{border:none!important;background:none!important}
#gearWheel .gw-slot{border:none!important;background:none!important;box-shadow:none!important;padding:8px;filter:drop-shadow(0 0 7px var(--rc,rgba(200,155,60,.6)));transition:filter .12s}
#gearWheel .gw-slot .slotcirc{display:none!important}
#gearWheel .gw-slot.empty{border:none!important;background:none!important;box-shadow:none!important;filter:grayscale(.65) drop-shadow(0 0 4px rgba(150,160,150,.35));opacity:.55}
#gearWheel .gw-slot.sel{box-shadow:none!important;filter:drop-shadow(0 0 10px #ffe9a8) drop-shadow(0 0 20px rgba(242,206,110,.72))}
#gearWheel .gw-slot span.ic{opacity:.97}
#gearWheel .gw-slot .enh{border-color:rgba(242,206,110,.55)!important;background:rgba(8,9,12,.86)!important}
`;
    const st = document.createElement('style'); st.id = 'v5640WheelCss'; st.textContent = CSS2; (document.body || document.documentElement).appendChild(st);
  } catch (e) {} })();
"""
s = s.replace(anchor, anchor + CSS2)
print('ok css2')

# ── 2) RW 상태 + 필터 헬퍼 ───────────────────────────────────
rep("  const RW = { open: false, idx: 0, rot: 0, drag: null, items: [], loaded: false, confirm: false, source: null, lastAct: null };",
    "  const RW = { open: false, idx: 0, rot: 0, drag: null, items: [], loaded: false, confirm: false, source: null, lastAct: null, showAll: false, vis: [], lastLv: 0 };   /* v5.6.40 #83078: showAll 토글(기본 내 레벨만 ON) · vis = 필터 결과(캐시 금지) */",
    1, 'RW state')

rep("  function rwStep(d) { const n = RW.items.length || 1; rwGo((((RW.idx + d) % n) + n) % n); }",
"""  /* v5.6.40 #83078·#83092·#83104 — 내 레벨 ±5 필터: lvMin <= myLv+5 && lvMax >= myLv-5 · 결과 0개일 때만 가장 가까운 3개 폴백 · 열 때/레벨업마다 renderRumor 가 매번 재계산(고정 캐시 0) */
  function rwMyLv() { try { const c = (typeof leaderCompOf === 'function' ? leaderCompOf() : null) || (save && save.owned && save.owned[0]) || null; return (c && c.lv) || 1; } catch (e) { return 1; } }
  function rwFilter() {
    const myLv = rwMyLv(); RW.lastLv = myLv;
    const meta = function (it) { const m = (it && it.recommendedLvMeta) || {}; return { lvMin: (m.min != null ? m.min : 1), lvMax: (m.max != null ? m.max : 99) }; };
    const all = (RW.items || []).map(function (it, i) { const mm = meta(it); return { it: it, i: i, lvMin: mm.lvMin, lvMax: mm.lvMax }; });
    if (RW.showAll) return all;
    let out = all.filter(function (x) { return x.lvMin <= myLv + 5 && x.lvMax >= myLv - 5; });
    if (!out.length) {
      const dist = function (x) { return x.lvMin > myLv + 5 ? (x.lvMin - (myLv + 5)) : ((myLv - 5) - x.lvMax); };
      out = all.slice().sort(function (a, b) { return dist(a) - dist(b); }).slice(0, 3).sort(function (a, b) { return a.i - b.i; });
    }
    return out;
  }
  function rwStep(d) { const n = RW.vis.length || RW.items.length || 1; rwGo((((RW.idx + d) % n) + n) % n); }""", 1, 'rw filter')

# ── 3) ensureRumorDom — 헤드에 [전체 30]/[내 레벨만] 토글 버튼 + 아이콘/힌트 ──
rep("""    d.innerHTML = '<div class="jw-shade" data-rw="close"></div>' +
      '<div class="jw-head"><span class="jw-kick">소문 · 추천 사냥터 회전 휠</span><button class="jw-close" type="button" data-rw="close">닫기</button></div>' +
      '<div class="jw-card" id="rwCard"></div>' +
      '<div class="jw-ringwrap" id="rwRingWrap"><div class="jw-ring" id="rwRing"></div></div>' +
      '<div class="jw-hint">드래그하거나 좌우로 밀어 휠을 돌리세요 · 한 바퀴 30개 소문</div>';""",
"""    d.innerHTML = '<div class="jw-shade" data-rw="close"></div>' +
      '<div class="jw-head"><span class="jw-kick">소문 · 추천 사냥터 회전 휠</span><button class="jw-mini" id="rwAllBtn" type="button" data-rw="all">전체 30</button><button class="jw-close" type="button" data-rw="close">닫기</button></div>' +
      '<div class="jw-card" id="rwCard"></div>' +
      '<div class="jw-ringwrap" id="rwRingWrap"><div class="jw-ring" id="rwRing"></div></div>' +
      '<div class="jw-hint" id="rwHint">한 바퀴 추천 소문 · 드래그/좌우로 밀어 회전</div>';""", 1, 'rumor dom head')

rep("      if (a === 'bossback') { RW.confirm = false; renderRumor(); return; }",
    "      if (a === 'bossback') { RW.confirm = false; renderRumor(); return; }\n      if (a === 'all') { RW.showAll = !RW.showAll; RW.confirm = false; RW.idx = 0; RW.rot = 0; applyRingRot(); renderRumor(); return; }", 1, 'rumor all click')

# ── 4) renderRumor 전면 교체 ─────────────────────────────────
i0 = s.index("  function renderRumor() {")
i1 = s.index("  function openRumorWheel() {")
NEW_RR = r"""  /* v5.6.40 #83154 · #83166 — 소문 노드 카테고리 아이콘(인라인 SVG · tofu 0%) + 등급 컬러 */
  const RW_ICO = {
    hunt: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 19.5L19.5 4.5M13.5 4.5h6v6M19.5 19.5L4.5 4.5M10.5 4.5h-6v6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    boss: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.6 17.4h18.8l-1.7-9.2-4.5 3.4L12 4.9 8.8 11.6 4.3 8.2z" fill="currentColor"/><rect x="4.2" y="18.6" width="15.6" height="2.6" rx="1.1" fill="currentColor"/></svg>',
    dungeon: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.4 21V10.6a8.6 8.6 0 0117.2 0V21h-4.4v-10.4a4.2 4.2 0 10-8.4 0V21z" fill="currentColor"/><rect x="10.3" y="14.2" width="3.4" height="6.8" rx="1" fill="currentColor"/></svg>',
    npc: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.6 4.6h16.8a1.8 1.8 0 011.8 1.8v8.2a1.8 1.8 0 01-1.8 1.8h-7.6L7.4 20.6v-4.2H3.6a1.8 1.8 0 01-1.8-1.8V6.4a1.8 1.8 0 011.8-1.8z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/><circle cx="7.6" cy="10.4" r="1.35" fill="currentColor"/><circle cx="12" cy="10.4" r="1.35" fill="currentColor"/><circle cx="16.4" cy="10.4" r="1.35" fill="currentColor"/></svg>'
  };
  function rwGradeOf(x) {
    const it = x.it || {};
    if (it.isBossRumor) return { cls: 'boss', ico: 'boss', col: '#ffd25a', glow: 'rgba(255,120,90,.88)' };
    const cat = String(it.category || ''), mk = String(it.mapKey || '');
    if (/던전|루멘|거미굴|지하묘지|심연|금고/.test(cat) || /^(lumen|gear|spider|catacomb)/.test(mk)) return { cls: 'dungeon', ico: 'dungeon', col: '#4aa2ff', glow: 'rgba(74,162,255,.82)' };
    if (it.speakerType === 'npc' || /이야기|NPC/.test(cat)) return { cls: 'npc', ico: 'npc', col: '#5fe08a', glow: 'rgba(95,224,138,.82)' };
    return { cls: 'hunt', ico: 'hunt', col: '#cfd6e2', glow: 'rgba(207,214,226,.68)' };
  }
  function renderRumor() {
    const d = document.getElementById('rumorWheel'); if (!d) return;
    const card = d.querySelector('#rwCard'), ring = d.querySelector('#rwRing'); if (!card || !ring) return;
    if (!RW.items.length) { card.innerHTML = '<div class="jw-title">소문을 불러오는 중…</div>'; ring.innerHTML = ''; return; }
    RW.vis = rwFilter();                       /* 매 렌더마다 재계산 — 열 때·레벨업 즉시 반영 (#83092) */
    const vis = RW.vis, n = vis.length || 1;
    if (RW.idx >= n || RW.idx < 0) RW.idx = ((RW.idx % n) + n) % n;
    const cur = vis[RW.idx % n], it = cur.it;
    const lv = it.recommendedLvMeta && (it.recommendedLvMeta.display || ('Lv.' + it.recommendedLvMeta.min + '~' + it.recommendedLvMeta.max)) || '';
    const spType = it.speakerType === 'npc' ? 'NPC' : (it.speakerType === 'companion' ? '동료' : '소문');
    const sameMap = (function () { try { return (it.mapKey || zoneMapOf(it.zoneId)) === state.map; } catch (e) { return false; } })();
    const g = rwGradeOf(cur);
    let acts = '';
    if (it.isBossRumor) {
      acts = '<button class="jw-act boss" type="button" data-rw="bossgo">' + '보스 소문 — 직접 확인' + '</button>';
      if (RW.confirm) acts += '<div class="jw-confirm"><span>보스 소문은 직접 확인 후에만 출발합니다 — ' + esc(it.zoneName) + ' (권장 ' + esc(lv) + ')</span><button type="button" data-rw="bossok" data-mode="fight">들어간다</button><button type="button" class="back" data-rw="bossback">물러난다</button></div>';
    } else {
      acts = '<button class="jw-act" type="button" data-rw="go" data-mode="fight">' + '⚔ 싸우면서 가기' + '</button>' +
             '<button class="jw-act" type="button" data-rw="go" data-mode="rush">' + '➤ 그냥 이동' + '</button>' +
             '<button class="jw-act tele" type="button" data-rw="go" data-mode="teleport">' + '순간이동' + '</button>';
    }
    card.innerHTML = '<div class="jw-row1"><span class="jw-chip cat" style="border-color:' + g.col + ';color:' + g.col + '">' + esc(it.category || '소문') + '</span>' + (it.isBossRumor ? '<span class="jw-chip boss">보스 소문</span>' : '') +
      '<span class="jw-chip">' + esc(it.speaker) + ' · ' + spType + '</span><span class="jw-lv">권장 ' + esc(lv) + '</span></div>' +
      '<div class="jw-title">' + esc(it.title) + '</div>' +
      '<div class="jw-zone">' + esc(it.zoneName) + (sameMap ? ' · 지금 이 맵' : '') + '</div>' +
      '<div class="jw-line">' + esc(it.line) + '</div>' +
      '<div class="jw-acts">' + acts + '</div>';
    const step = 360 / n, R = n <= 4 ? 86 : (n <= 7 ? 112 : (n <= 11 ? 132 : 148));
    const wrapEl = d.querySelector('#rwRingWrap'); if (wrapEl) wrapEl.style.height = ((R + 58) * 2) + 'px';
    const inv = (-RW.rot).toFixed(1);
    ring.innerHTML = vis.map(function (x, i) {
      const ang = i * step * Math.PI / 180;
      const x2 = Math.sin(ang) * R, y2 = -Math.cos(ang) * R;
      const gg = rwGradeOf(x);
      return '<span class="jw-node' + (gg.cls === 'boss' ? ' boss' : '') + (i === RW.idx ? ' top' : '') + '" data-i="' + i + '" title="' + esc(x.it.title) + '" style="--rc:' + gg.col + ';--rg:' + gg.glow + ';transform:translate(' + x2.toFixed(1) + 'px,' + y2.toFixed(1) + 'px)">' +
        '<i class="jw-ni" style="transform:rotate(' + inv + 'deg)">' + RW_ICO[gg.ico] + '</i></span>';
    }).join('');
    /* 헤더 토글 + 하단 문구 (#83078) */
    const allBtn = d.querySelector('#rwAllBtn');
    if (allBtn) { allBtn.textContent = RW.showAll ? '내 레벨만' : ('전체 ' + RW.items.length); allBtn.classList.toggle('on', RW.showAll); }
    const hint = d.querySelector('#rwHint');
    if (hint) hint.textContent = RW.showAll ? ('전체 ' + RW.items.length + '개 소문 · 드래그/좌우로 밀어 회전') : ('한 바퀴 ' + n + '개 추천 소문 (Lv.' + RW.lastLv + ' 맞춤) · 드래그/좌우로 밀어 회전');
    applyRingRot();
  }
"""
s = s[:i0] + NEW_RR + s[i1:]
print('ok renderRumor')

# ── 5) rwAct / wheel click selectors use vis ─────────────────
rep("  function rwAct(mode, bossOk) {\n    const it = RW.items[RW.idx % Math.max(1, RW.items.length)]; if (!it) return;",
    "  function rwAct(mode, bossOk) {\n    const vv = (RW.vis && RW.vis.length) ? RW.vis[RW.idx % RW.vis.length] : null;\n    const it = vv ? vv.it : RW.items[RW.idx % Math.max(1, RW.items.length)]; if (!it) return;", 1, 'rwAct vis')
rep("const end = function () { if (!RW.drag) return; const moved = RW.drag.moved, tapI = (moved < 10) ? RW.drag.ni : null; RW.drag = null; const step = 360 / Math.max(1, RW.items.length); const n = RW.items.length || 1;",
    "const end = function () { if (!RW.drag) return; const moved = RW.drag.moved, tapI = (moved < 10) ? RW.drag.ni : null; RW.drag = null; const n = (RW.vis && RW.vis.length) || RW.items.length || 1; const step = 360 / Math.max(1, n);", 1, 'rw drag end n')
rep("    loadRumors().then(() => { const n = RW.items.length || 1; if (RW.items.length) RW.rot = -RW.idx * (360 / n); renderRumor(); });",
    "    loadRumors().then(() => { RW.vis = rwFilter(); const n = RW.vis.length || 1; if (RW.items.length) { if (RW.idx >= n) RW.idx = 0; RW.rot = -RW.idx * (360 / n); } renderRumor(); });", 1, 'openRumorWheel recompute')

# ── 6) 물약 휠 렌더 교체 ─────────────────────────────────────
j0 = s.index("  function renderPotionWheel() {")
j1 = s.index("  function openPotionWheel() {")
NEW_PW = r"""  /* v5.6.40 #83116·#83130·#83166·#83190 — 물약 휠: 노드 아이콘+×N 뱃지+AUTO ON 링 · 카드 [복용]+[AUTO ON/OFF]+미니 전체 토글+임계값 1줄 */
  const PW_GRADE = { green: { col: '#5fe08a', glow: 'rgba(95,224,138,.82)' }, clear: { col: '#4aa2ff', glow: 'rgba(74,162,255,.82)' }, hi: { col: '#ff4d57', glow: 'rgba(255,77,87,.85)' }, red: { col: '#cfd6e2', glow: 'rgba(207,214,226,.7)' } };
  function renderPotionWheel() {
    const d = document.getElementById('potionWheel'); if (!d || !save) return;
    const card = d.querySelector('#pwCard'), ring = d.querySelector('#pwRing'); if (!card || !ring) return;
    const k = PW.order[PW.idx % 4], def = POTION_DEFS[k] || { name: k, desc: '', col: 1, row: 0 };
    const n = save.pots[k] || 0, on = !!(save.potCfg && save.potCfg.auto !== false && save.potCfg[k] !== false), allOn = !!(save.potCfg && save.potCfg.auto !== false);
    const thr = k === 'green' ? '가속 종료 시 자동' : (def.stat === 'mp' ? ('MP ' + save.potCfg.mp + '%') : (k === 'hi' ? ('HP ' + Math.max(15, save.potCfg.hp - 20) + '%') : ('HP ' + save.potCfg.hp + '%')));
    const hpSel = [40, 50, 55, 65, 75], mpSel = [30, 50, 60, 70];
    const gsel = (def.stat === 'mp') ? mpSel : hpSel, gcur = (def.stat === 'mp') ? save.potCfg.mp : save.potCfg.hp;
    const thrRow = (k === 'green') ? '' : ('<div class="jw-pots"><span class="jw-chip">' + (def.stat === 'mp' ? 'MP 임계값' : 'HP 임계값') + '</span>' + gsel.map(function (v) { return '<button type="button" class="' + (gcur === v ? 'on' : '') + '" data-pw="' + (def.stat === 'mp' ? 'mp' : 'hp') + '" data-v="' + v + '">' + v + '%</button>'; }).join('') + '</div>');
    card.innerHTML = '<div class="jw-row1"><span class="jw-chip cat" style="border-color:' + (PW_GRADE[k] || PW_GRADE.red).col + ';color:' + (PW_GRADE[k] || PW_GRADE.red).col + '">' + esc(def.name) + '</span>' +
      '<span class="jw-lv">×' + n + ' · ' + esc(thr) + '</span>' +
      '<button class="jw-mini' + (allOn ? ' on' : '') + '" type="button" data-pw="auto' + '" title="전체 자동 복용 토글">전체 ' + (allOn ? 'ON' : 'OFF') + '</button></div>' +
      '<div class="jw-acts"><button class="jw-act" type="button" data-pw="use">복용</button><button class="jw-act' + (on ? ' on' : '') + '" type="button" data-pw="kind" data-k="' + k + '" style="' + (on ? 'border-color:#ffd98a;color:#ffe9a8;box-shadow:0 0 12px -5px #ffd25a' : '') + '">AUTO ' + (on ? 'ON' : 'OFF') + '</button></div>' + thrRow;
    const R = 84;
    ring.innerHTML = PW.order.map(function (kk, i) {
      const ang = i * 90 * Math.PI / 180; const x2 = Math.sin(ang) * R, y2 = -Math.cos(ang) * R;
      const df2 = POTION_DEFS[kk] || { col: 1, row: 0, name: kk }, nn = save.pots[kk] || 0, on2 = !!(save.potCfg && save.potCfg.auto !== false && save.potCfg[kk] !== false);
      const gg = PW_GRADE[kk] || PW_GRADE.red;
      return '<span class="jw-node' + (i === PW.idx ? ' top' : '') + '" data-i="' + i + '" title="' + esc(df2.name || kk) + '" style="--rc:' + gg.col + ';--rg:' + gg.glow + ';transform:translate(' + x2.toFixed(1) + 'px,' + y2.toFixed(1) + 'px)">' +
        '<span class="pw-ic"><span class="lol-ic' + (df2.gpot ? ' gpot' : '') + '" style="--c:' + df2.col + ';--r:' + df2.row + '"></span>' + (on2 && nn > 0 ? '<span class="pw-on"></span>' : '') + '<span class="pw-x">×' + nn + '</span></span></span>';
    }).join('');
    applyPwRot();
  }
"""
s = s[:j0] + NEW_PW + s[j1:]
print('ok renderPotionWheel')

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
