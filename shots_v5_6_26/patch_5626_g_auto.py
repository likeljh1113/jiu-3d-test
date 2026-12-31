#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 패치 G — #70364: AUTO 버튼 = 3단 좌/중/우 슬라이드 스위치 (◀ 리더 · ● OFF · 각자 ▶)
   · 드래그/스와이프 + 해당 위치 탭 모두 지원 · 실제 save.auto · CMD.targetAssist 연동 (cycleAutoMode 경유)"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[G:{label}] expected {n}, got {c} :: {old[:120]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ── 1. 정적 마크업 — btnAuto 를 3단 슬라이드 컨테이너로 (내용은 v5626RenderAutoSwitch 가 채움) ──
rep("""    <button class="btn icon auto-mode dk3" id="btnAuto" type="button" data-mode="leader" aria-pressed="true"
        aria-label="AUTO 3단 순환 — AUTO ON · 리더 점사 (단축키 Space)"
        title="AUTO 3단 순환 — 리더 점사 · 각자 사냥 · OFF (Space)">
      <span class="auto-ic" id="autoIc" aria-hidden="true"></span>
      <b id="autoText" class="sr-only">AUTO ON · 리더 점사</b>
    </button>""",
"""    <!-- v5.6.26 (#70364): AUTO = 3단 좌/중/우 슬라이드 스위치 — ◀ 리더 점사 · ● OFF · 각자 ▶ (좌우로 밀거나 해당 칸 탭 · Space 순환) -->
    <div class="auto-sw dk3" id="btnAuto" role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="2" aria-valuenow="0" data-mode="leader" aria-pressed="true"
        aria-label="AUTO — 리더 점사 · OFF · 각자 사냥" title="좌: 리더 점사 · 가운데: OFF · 우: 각자 사냥 (좌우로 밀거나 해당 칸 탭 · Space)"></div>""", 1, 'btnAuto-dom')

# ── 2. updateHud — innerHTML 재작성 중단, v5626RenderAutoSwitch 호출 ──
rep("""  if (btnAuto._ccSig !== ccSig) {
    btnAuto._ccSig = ccSig;
    btnAuto.setAttribute('data-mode', ccMode);
    btnAuto.setAttribute('aria-pressed', String(ccMode !== 'off'));
    btnAuto.setAttribute('aria-label', 'AUTO 3단 순환 — AUTO ' + ccLbl + ' (Space)');
    btnAuto.innerHTML = '<span class="auto-ic" id="autoIc" aria-hidden="true">' + autoIconHtml(ccMode) + '</span>' +
      ' <b id="autoText">AUTO ' + ccLbl + '</b><span class="kbd" aria-hidden="true">Space</span>';
  }""",
"""  if (btnAuto._ccSig !== ccSig) {
    btnAuto._ccSig = ccSig;
    /* v5.6.26 (#70364): 3단 슬라이드 스위치 렌더 (구 innerHTML 재작성 폐기) */
    v5626RenderAutoSwitch(ccMode);
  }""", 1, 'updateHud-auto')

# ── 3. AUTO 렌더/설정 함수 — cycleAutoMode 바로 뒤에 삽입 ──
rep("function toggleAuto() { return cycleAutoMode(); }",
"""function toggleAuto() { return cycleAutoMode(); }
/* ═════════════ v5.6.26 (#70364): AUTO 3단 슬라이드 스위치 — 좌 «리더 점사» · 중 «OFF» · 우 «각자 사냥» ═════════════ */
function v5626AutoSwitchHtml(mode) {
  const seg = (m, label, ic) => '<button class="as-seg' + (mode === m ? ' on' : '') + '" type="button" data-auto="' + m + '" aria-pressed="' + (mode === m) + '" tabindex="-1">' +
    ic + '<b>' + label + '</b></button>';
  return '<span class="as-knob" aria-hidden="true"></span>' +
    seg('leader', '리더', '<span class="as-ic" aria-hidden="true">' + autoIconHtml('leader') + '</span>') +
    seg('off', 'OFF', '<span class="as-ic as-offdot" aria-hidden="true"></span>') +
    seg('free', '각자', '<span class="as-ic" aria-hidden="true">' + autoIconHtml('free') + '</span>') +
    '<span class="sr-only" id="autoText"></span>';
}
function v5626RenderAutoSwitch(mode) {
  const el = document.getElementById('btnAuto'); if (!el) return;
  mode = (mode === 'free' || mode === 'off') ? mode : 'leader';
  const idx = mode === 'leader' ? 0 : (mode === 'off' ? 1 : 2);
  if (el._swBuilt !== true) { el.innerHTML = v5626AutoSwitchHtml(mode); el._swBuilt = true; el.classList.add('auto-sw'); }
  if (el.getAttribute('data-mode') !== mode) el.setAttribute('data-mode', mode);
  el.setAttribute('aria-valuenow', String(idx));
  el.setAttribute('aria-pressed', String(mode !== 'off'));
  el.setAttribute('aria-label', 'AUTO — ' + (mode === 'free' ? '각자 사냥' : (mode === 'leader' ? '리더 점사' : 'OFF')) + ' (좌: 리더 · 중: OFF · 우: 각자)');
  el.querySelectorAll('.as-seg').forEach((b) => { const on = b.getAttribute('data-auto') === mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
  const txt = document.getElementById('autoText'); if (txt) txt.textContent = 'AUTO ' + (mode === 'free' ? 'ON · 각자 사냥' : (mode === 'leader' ? 'ON · 리더 점사' : 'OFF'));
}
/* 지정 모드로 즉시 스냅 — cycleAutoMode(부수효과: 토스트·말풍선·권장 사냥터 이동·휴식 가드)를 최대 3회 경유해 정확히 그 모드에 도달 */
function v5626SetAutoMode(target) {
  if (!save) return null;
  target = (target === 'free' || target === 'off') ? target : 'leader';
  const curMode = () => CMD ? CMD.autoMode(save.auto) : (save.auto ? 'leader' : 'off');
  if (curMode() === target) { try { state.lastAutoSet = { mode: curMode(), target: target, unchanged: true, at: Date.now() }; } catch (e) {} return { ok: true, on: !!save.auto, mode: curMode(), unchanged: true }; }
  if (!CMD) {
    const wasAuto = !!save.auto;
    save.auto = target !== 'off';
    if (!save.auto) { state.manualDest = null; state.manualT = 0; }
    saveNow(); updateHud(); unlockAudio();
    if (save.auto && !wasAuto) { state.ccAutoHold = null; try { ccAutoTravelTick(true, 'auto_on'); } catch (e) {} }
    toast(save.auto ? ('AUTO · ' + (target === 'free' ? '각자 사냥' : '리더 점사')) : 'AUTO OFF · 직접 이동', target === 'free' ? 'teal' : (target === 'leader' ? 'gold' : ''));
    state.lastAutoSet = { mode: curMode(), target: target, at: Date.now() };
    return { ok: true, on: !!save.auto, mode: curMode() };
  }
  for (let i = 0; i < 4; i++) {
    const r = cycleAutoMode();
    if (r && r.resting) { state.lastAutoSet = { mode: curMode(), target: target, resting: true, at: Date.now() }; return r; }
    if (curMode() === target) { try { state.lastAutoSet = { mode: curMode(), target: target, at: Date.now(), steps: i + 1 }; } catch (e) {} return r; }
  }
  state.lastAutoSet = { mode: curMode(), target: target, failed: true, at: Date.now() };
  return { ok: false, on: !!save.auto, mode: curMode() };
}""", 1, 'auto-switch-fns')

# ── 4. btnAuto 이벤트 — 구 click(toggleAuto) → 세그먼트 탭 + 좌우 드래그/스와이프 스냅 ──
rep("btnAuto.addEventListener('click', () => { toggleAuto(); });",
"""/* v5.6.26 (#70364): AUTO 3단 슬라이드 스위치 — 해당 칸 탭 = 그 모드 스냅 · 좌우 드래그/스와이프(≥18px) = 손 놓은 위치 모드로 스냅 (터치·마우스 공통) */
(() => {
  const el = btnAuto; if (!el) return;
  let drag = null;
  const modeAtX = (clientX) => {
    const rc = el.getBoundingClientRect();
    const f = (clientX - rc.left) / Math.max(1, rc.width);
    return f < 1 / 3 ? 'leader' : (f > 2 / 3 ? 'free' : 'off');
  };
  el.addEventListener('pointerdown', (e) => {
    if (e.target && e.target.closest && e.target.closest('.as-seg') && !el._pDown) {
      /* 세그먼트 직접 탭 후보 — 그래도 드래그로 넘어갈 수 있게 기록 */
    }
    drag = { x0: e.clientX, y0: e.clientY, moved: false, id: e.pointerId, seg: (e.target && e.target.closest) ? e.target.closest('.as-seg') : null };
    el.classList.add('dragging');
    try { el.setPointerCapture(e.pointerId); } catch (err) {}
  });
  el.addEventListener('pointermove', (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    const dx = e.clientX - drag.x0;
    if (Math.abs(dx) >= 12) { drag.moved = true; el.setAttribute('data-dragpos', modeAtX(e.clientX)); }
  });
  const finish = (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    const d = drag; drag = null; el.classList.remove('dragging'); el.removeAttribute('data-dragpos');
    if (e.type === 'pointercancel') return;
    if (d.moved) { const m = modeAtX(e.clientX); state.lastAutoSet = { via: 'drag', target: m }; v5626SetAutoMode(m); return; }
    if (d.seg && d.seg.dataset && d.seg.dataset.auto) { const m = d.seg.dataset.auto; state.lastAutoSet = { via: 'segment', target: m }; v5626SetAutoMode(m); return; }
    /* 빈 부분 탭 = 위치 기준 스냅 */
    const m = modeAtX(e.clientX); state.lastAutoSet = { via: 'tap', target: m }; v5626SetAutoMode(m);
  };
  el.addEventListener('pointerup', finish);
  el.addEventListener('pointercancel', finish);
  el.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); e.stopPropagation(); const cur = el.getAttribute('data-mode') || 'leader'; const i = cur === 'leader' ? 0 : (cur === 'off' ? 1 : 2); const ni = Math.max(0, Math.min(2, i + (e.key === 'ArrowRight' ? 1 : -1))); v5626SetAutoMode(['leader', 'off', 'free'][ni]); }
  });
})();""", 1, 'btnAuto-events')

# ── 5. CSS — 3단 세그먼트 + 슬라이딩 노브 ──
CSS = """/* ── #70364: AUTO 3단 슬라이드 스위치 (◀ 리더 · ● OFF · 각자 ▶) ── */
#dock .dock-inner.dock3 #btnAuto.auto-sw{position:relative;display:flex;align-items:stretch;width:150px;height:54px;min-height:54px;padding:4px;border-radius:34px;gap:0;cursor:pointer;
  border:1px solid rgba(200,155,60,.5);background:rgba(12,16,19,.9);overflow:hidden;touch-action:none;user-select:none;-webkit-user-select:none;box-shadow:inset 0 2px 8px rgba(0,0,0,.55)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-knob{position:absolute;top:4px;left:4px;width:calc((100% - 8px) / 3);height:calc(100% - 8px);border-radius:26px;pointer-events:none;z-index:0;transition:transform .2s cubic-bezier(.3,1.4,.5,1),background .18s,box-shadow .18s}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="leader"] .as-knob{transform:translateX(0);background:linear-gradient(180deg,#ffe7a0,#c9972c);box-shadow:0 0 14px -2px rgba(255,210,90,.85)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"] .as-knob{transform:translateX(100%);background:linear-gradient(180deg,#4a545c,#2a3238);box-shadow:0 0 10px -3px rgba(140,152,160,.7)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"] .as-knob{transform:translateX(200%);background:linear-gradient(180deg,#9ffbe6,#2a9e86);box-shadow:0 0 14px -2px rgba(110,235,215,.85)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg{flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;position:relative;z-index:1;border:0;background:transparent;color:#8e97a0;font:inherit;padding:0;cursor:pointer;pointer-events:none}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg .as-ic,#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg .as-ic svg{width:15px;height:15px;display:block}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg b{font-size:9px;font-weight:900;letter-spacing:-.02em;line-height:1}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg .as-offdot{width:9px;height:9px;border-radius:50%;background:currentColor;opacity:.85;margin:3px 0}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="leader"] .as-seg[data-auto="leader"]{color:#1c1305}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"] .as-seg[data-auto="off"]{color:#e9eef2}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"] .as-seg[data-auto="free"]{color:#062019}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg[data-auto="leader"]{color:#c9b071}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg[data-auto="free"]{color:#79c9b6}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg[data-auto="off"]{color:#9aa5ad}
#dock .dock-inner.dock3 #btnAuto.auto-sw.dragging .as-knob{transition:none;opacity:.85}
#dock .dock-inner.dock3 #btnAuto.auto-sw:focus-visible{outline:2px solid #f2ce6e;outline-offset:2px}
@media (max-height:480px){#dock .dock-inner.dock3 #btnAuto.auto-sw{width:126px;height:44px;min-height:44px;padding:3px}#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg .as-ic,#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg .as-ic svg{width:12px;height:12px}#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg b{font-size:8px}}
"""
rep("/* ── #70146-2: 좌상단 미니 상태창 z-index 보강", CSS + "/* ── #70146-2: 좌상단 미니 상태창 z-index 보강", 1, 'auto-switch-css')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)
