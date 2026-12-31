#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 패치 F — #70318 · #70332 · #70343: 물약 퀵슬롯 세로 4줄 초슬림 팝업 · 스와이프 AUTO 토글 · 탭 복용 · 바깥 탭 닫힘 · 물약 버튼 수량 배지"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[F:{label}] expected {n}, got {c} :: {old[:120]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ── 1. 팝업 DOM — 헤더/닫기 제거, 세로 4줄 리스트만 ──────────────────────
rep("""<div id="potionPop" hidden role="group" aria-label="오토 물약">
  <div class="pp-head"><span>오토 물약</span><small>아이콘 탭 = 즉시 복용 · AUTO = 자동 복용</small><button id="ppClose" type="button">닫기</button></div>
  <div class="pp-grid" id="ppGrid"></div>
</div>""",
"""<!-- v5.6.26 (#70318 · #70332 · #70343): 리니지W식 물약 퀵슬롯 — 세로 4줄 초슬림(초록·맑은·주홍·빨강) · 짧은 탭=복용 1개 · 좌우 스와이프 ≥28px=AUTO ON/OFF · 바깥 탭=닫힘 -->
<div id="potionPop" hidden role="group" aria-label="물약 퀵슬롯">
  <div class="pp-list" id="ppGrid"></div>
</div>""", 1, 'potionpop-dom')

# ── 2. renderPotionPop — 새 행 마크업 ───────────────────────────────────
OLD_RENDER = """function renderPotionPop() {
  const grid = document.getElementById('ppGrid'); if (!grid || !save) return;
  grid.innerHTML = POTION_KEYS.map(k => {
    const d = POTION_DEFS[k], n = save.pots[k] || 0;
    const on = !!(save.potCfg && save.potCfg.auto !== false && save.potCfg[k] !== false);
    const thr = k === 'green' ? ('가속 ' + Math.max(0, Math.ceil(greenLeftSec() / 60)) + '분')
      : (d.stat === 'mp' ? ('MP ' + save.potCfg.mp + '%') : (k === 'hi' ? ('HP ' + Math.max(15, save.potCfg.hp - 20) + '%') : ('HP ' + save.potCfg.hp + '%')));
    return '<div class="pp-item" data-pot="' + k + '">' +
      '<button class="pp-ic" type="button" data-pp="drink" data-pot="' + k + '" aria-label="' + d.name + ' 복용"><span class="lol-ic' + (d.gpot ? ' gpot' : '') + '" style="--c:' + d.col + ';--r:' + d.row + '"></span></button>' +
      '<div class="pp-nm">' + d.name + '</div><div class="pp-cnt">x' + n + '</div><div class="pp-thr">' + escHtml(thr) + '</div>' +
      '<button class="pp-auto' + (on ? ' on' : '') + '" type="button" data-pp="auto" data-pot="' + k + '" aria-pressed="' + on + '">AUTO ' + (on ? 'ON' : 'OFF') + '</button></div>';
  }).join('');
  const bp = document.getElementById('btnPot');
  if (bp) { const tot = POTION_KEYS.reduce((a, k) => a + (save.pots[k] || 0), 0); bp.setAttribute('data-total', String(tot)); }
}"""
NEW_RENDER = """function renderPotionPop() {
  const grid = document.getElementById('ppGrid'); if (!grid || !save) return;
  /* v5.6.26 (#70343): 초록 · 맑은 · 주홍 · 빨강 — 아이콘 · 수량 · ↕ 인디케이터만 (텍스트 설명·닫기 0) */
  const order = ['green', 'clear', 'hi', 'red'];
  grid.innerHTML = order.map(k => {
    const d = POTION_DEFS[k], n = save.pots[k] || 0;
    const on = !!(save.potCfg && save.potCfg.auto !== false && save.potCfg[k] !== false);
    return '<div class="pp-row' + (on ? ' on' : '') + '" data-pot="' + k + '" data-on="' + (on ? '1' : '0') + '" role="button" tabindex="0" aria-label="' + d.short + ' 물약 ' + n + '개 · 탭 복용 · 좌우 스와이프 AUTO ' + (on ? 'ON' : 'OFF') + '">' +
      '<span class="pp-ic2"><span class="lol-ic' + (d.gpot ? ' gpot' : '') + '" style="--c:' + d.col + ';--r:' + d.row + '"></span></span>' +
      '<span class="pp-cnt2">' + n + '</span>' +
      '<button class="pp-ind" type="button" aria-label="AUTO ' + (on ? 'ON' : 'OFF') + ' 토글" title="좌우 스와이프 또는 여기를 눌러 AUTO ' + (on ? 'OFF' : 'ON') + '"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M8 9l4-4 4 4M8 15l4 4 4-4"/></svg></button></div>';
  }).join('');
  const bp = document.getElementById('btnPot');
  if (bp) { const tot = POTION_KEYS.reduce((a, k) => a + (save.pots[k] || 0), 0); bp.setAttribute('data-total', String(tot)); }
}"""
rep(OLD_RENDER, NEW_RENDER, 1, 'renderPotionPop')

# ── 3. 팝업 인터랙션 — 탭 복용 · 스와이프 AUTO 토글 · 인디케이터/더블탭 토글 · 바깥 탭 닫힘 ──
OLD_LISTEN = """  const _pp = document.getElementById('potionPop');
  if (_pp) {
    _pp.addEventListener('click', e => {
      const cbtn = e.target.closest('#ppClose'); if (cbtn) { togglePotionPop(false); return; }
      const b = e.target.closest('[data-pp]'); if (!b) return;
      const k = b.dataset.pot, pp = b.dataset.pp;
      if (pp === 'drink') { usePotion(k, 'karina'); }
      else if (pp === 'auto') {
        if (!POTION_DEFS[k]) return;
        const curOn = !!(save.potCfg.auto !== false && save.potCfg[k] !== false);
        save.potCfg[k] = !curOn;
        if (save.potCfg[k]) save.potCfg.auto = true;
        saveNow(); renderPotionPop();
        if (state.sheet === 'bag') renderSheet();
        toast(POTION_DEFS[k].name + ' AUTO ' + (save.potCfg[k] ? 'ON' : 'OFF'), save.potCfg[k] ? 'teal' : '');
      }
    });
  }"""
NEW_LISTEN = """  const _pp = document.getElementById('potionPop');
  if (_pp && !_pp._bound5626) {
    _pp._bound5626 = true;
    /* v5.6.26 (#70343): 리니지W식 물약 퀵슬롯 — 짧은 탭 = 즉시 복용 1개 · 좌우/아래 스와이프 ≥28px = AUTO ON/OFF 토글 (터치·마우스 드래그 공통)
       · ↕ 인디케이터 클릭 또는 더블탭 = 토글 보조 · AUTO ON = 물약 아이콘 둘레 회전 황금/민트 링 + 도트 */
    const toggleAuto = (k, via) => {
      if (!POTION_DEFS[k] || !save) return;
      const curOn = !!(save.potCfg.auto !== false && save.potCfg[k] !== false);
      save.potCfg[k] = !curOn;
      if (save.potCfg[k]) save.potCfg.auto = true;
      saveNow(); renderPotionPop();
      if (state.sheet === 'bag') renderSheet();
      state.lastPotAuto = { kind: k, on: !!save.potCfg[k], via: via || 'swipe', at: Date.now() };
      toast(POTION_DEFS[k].short + ' 물약 AUTO ' + (save.potCfg[k] ? 'ON' : 'OFF'), save.potCfg[k] ? 'teal' : '');
    };
    _pp.addEventListener('pointerdown', e => {
      const row = e.target.closest('.pp-row'); if (!row) return;
      if (e.target.closest('.pp-ind')) return;   // 인디케이터는 click 핸들러에서 토글
      const k = row.dataset.pot;
      _pp._drag = { k, x0: e.clientX, y0: e.clientY, toggled: false, id: e.pointerId };
      try { row.setPointerCapture(e.pointerId); } catch (err) {}
      row.classList.remove('swipe-l', 'swipe-r');
    });
    _pp.addEventListener('pointermove', e => {
      const d = _pp._drag; if (!d || d.id !== e.pointerId) return;
      const dx = e.clientX - d.x0, dy = e.clientY - d.y0;
      if (!d.toggled && (Math.abs(dx) >= 28 || dy >= 28)) {
        d.toggled = true;
        const row = _pp.querySelector('.pp-row[data-pot="' + d.k + '"]');
        if (row) row.classList.add(dx < 0 ? 'swipe-l' : 'swipe-r');
        toggleAuto(d.k, Math.abs(dx) >= 28 ? 'swipe' : 'swipeDown');
      }
    });
    const endPotDrag = (e) => {
      const d = _pp._drag; if (!d || d.id !== e.pointerId) return;
      _pp._drag = null;
      if (d.toggled || e.type === 'pointercancel') return;
      const moved = Math.hypot(e.clientX - d.x0, e.clientY - d.y0);
      if (moved > 12) return;
      const k = d.k, now = performance.now();
      if (_pp._lastTap && _pp._lastTap.k === k && (now - _pp._lastTap.t) < 340) { _pp._lastTap = null; toggleAuto(k, 'doubletap'); return; }
      _pp._lastTap = { k, t: now };
      let r = null; try { r = usePotion(k, 'karina'); } catch (err) {}
      state.lastPotTap = { kind: k, res: r || null, at: Date.now() };
      renderPotionPop();
    };
    _pp.addEventListener('pointerup', endPotDrag);
    _pp.addEventListener('pointercancel', endPotDrag);
    _pp.addEventListener('click', e => {
      const ind = e.target.closest('.pp-ind'); if (!ind) return;
      const row = ind.closest('.pp-row'); if (!row) return;
      toggleAuto(row.dataset.pot, 'indicator');
    });
    /* v5.6.26 (#70332): 바깥 탭 → 자동 닫힘 */
    document.addEventListener('pointerdown', e => {
      const pp = document.getElementById('potionPop'); if (!pp || pp.hidden) return;
      const t = e.target;
      if (t && t.closest && (t.closest('#potionPop') || t.closest('#btnPot'))) return;
      togglePotionPop(false);
    }, true);
  }"""
rep(OLD_LISTEN, NEW_LISTEN, 1, 'potionpop-listeners')

# ── 4. 스냅샷 호환 (테스트 훅) — pp-row 기준으로 ──
rep("popItems: document.querySelectorAll('#ppGrid .pp-item').length, autoOn: document.querySelectorAll('#ppGrid .pp-auto.on').length",
    "popItems: document.querySelectorAll('#ppGrid .pp-row').length, autoOn: document.querySelectorAll('#ppGrid .pp-row.on').length", 1, 'pots-snapshot')

# ── 5. CSS — 세로 4줄 초슬림 + AUTO 회전 링 + 물약 버튼 수량 배지 ──
CSS = """/* ── #70318 · #70332 · #70343: 물약 퀵슬롯 세로 4줄 초슬림 팝업 (물약 버튼 바로 위) ── */
#potionPop{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom,0px) + 78px);transform:translateX(-50%);z-index:64;width:auto;min-width:0;max-width:none;padding:5px;border-radius:14px;
  border:1px solid rgba(200,155,60,.5);background:linear-gradient(180deg,rgba(12,10,7,.9),rgba(5,8,11,.94));color:#efe6d2;box-shadow:0 0 0 1px rgba(0,0,0,.6),0 12px 30px rgba(0,0,0,.6)}
#potionPop[hidden]{display:none}
#potionPop .pp-head{display:none !important}
#potionPop .pp-grid,#potionPop .pp-list{display:flex;flex-direction:column;gap:4px;margin:0;grid-template-columns:none}
#potionPop .pp-row{display:flex;align-items:center;gap:8px;width:132px;padding:3px 6px 3px 4px;border-radius:11px;border:1px solid rgba(200,155,60,.22);background:rgba(6,10,14,.84);
  position:relative;touch-action:none;user-select:none;-webkit-user-select:none;cursor:pointer;transition:border-color .15s,box-shadow .15s,background .15s,transform .08s}
#potionPop .pp-row .pp-ic2{width:34px;height:34px;flex:0 0 auto;border-radius:50%;display:flex;align-items:center;justify-content:center;position:relative;z-index:1;
  background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.16),rgba(0,0,0,.55) 72%);border:1px solid rgba(200,155,60,.35)}
#potionPop .pp-row .pp-ic2 > span{display:block;width:28px;height:28px}
#potionPop .pp-row .pp-cnt2{flex:1;text-align:right;font-size:13px;font-weight:900;color:#f0e6cf;font-family:"JetBrains Mono",ui-monospace,monospace;position:relative;z-index:1}
#potionPop .pp-row .pp-ind{width:20px;height:24px;flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;border:0;background:transparent;color:#8d9aa3;padding:0;cursor:pointer;position:relative;z-index:2}
#potionPop .pp-row .pp-ind svg{width:13px;height:13px;opacity:.8}
#potionPop .pp-row.on{border-color:rgba(255,210,90,.7);background:rgba(20,15,7,.92);box-shadow:0 0 12px -4px rgba(255,210,90,.55)}
#potionPop .pp-row.on .pp-ind{color:#ffe9a8}
#potionPop .pp-row.on .pp-ic2{border-color:rgba(255,222,140,.86)}
#potionPop .pp-row.on .pp-ic2::before{content:"";position:absolute;inset:-4px;border-radius:50%;pointer-events:none;z-index:0;
  background:conic-gradient(from 0deg,rgba(255,215,110,0),rgba(255,215,110,.95),rgba(120,255,220,.9),rgba(255,215,110,0) 72%);
  -webkit-mask:radial-gradient(farthest-side,transparent calc(100% - 3px),#000 calc(100% - 2px));mask:radial-gradient(farthest-side,transparent calc(100% - 3px),#000 calc(100% - 2px));
  animation:ppSpin 2.4s linear infinite}
#potionPop .pp-row.on .pp-ic2::after{content:"";position:absolute;right:-1px;top:-1px;width:8px;height:8px;border-radius:50%;background:#8ff5d6;box-shadow:0 0 8px #8ff5d6;z-index:2}
@keyframes ppSpin{to{transform:rotate(360deg)}}
#potionPop .pp-row.swipe-l{transform:translateX(-5px)}
#potionPop .pp-row.swipe-r{transform:translateX(5px)}
#potionPop .pp-item,#potionPop .pp-auto{display:none !important}
@media (max-height:480px){#potionPop{bottom:calc(env(safe-area-inset-bottom,0px) + 62px);padding:4px}#potionPop .pp-row{width:116px;padding:2px 5px 2px 3px;gap:6px}#potionPop .pp-row .pp-ic2{width:28px;height:28px}#potionPop .pp-row .pp-ic2 > span{width:23px;height:23px}#potionPop .pp-row .pp-cnt2{font-size:11.5px}}
/* 물약 버튼 수량 배지 (2777 감성) */
#dock .dock-inner.dock3 #btnPot::after{content:attr(data-total);position:absolute;right:-3px;bottom:-3px;min-width:18px;height:18px;padding:0 4px;border-radius:9px;border:1px solid #f2ce6e;background:#1a1408;color:#ffe9a8;font-size:9.5px;font-weight:900;line-height:16px;text-align:center;font-family:"JetBrains Mono",ui-monospace,monospace;pointer-events:none}
"""
rep("/* ── #70146-2: 좌상단 미니 상태창 z-index 보강", CSS + "/* ── #70146-2: 좌상단 미니 상태창 z-index 보강", 1, 'potion-css')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)
