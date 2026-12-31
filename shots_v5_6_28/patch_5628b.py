#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.28b patch (steering #2790→#71907 · #71931·#71945·#71959 · #71975·#71984)
   ① 좌상단 미니 상태창 스킬 4칸 → 4×1 한 줄 · 32~34px 정사각 (flex-shrink:0 · aspect-ratio 1/1)
   ② 하단 도크 [물약] — [AUTO 1.3× 정가운데] — [아지트] · 평소 AUTO 1개 · 탭 → 위로 3개 팝업 · 선택/미조작 3초 후 또는 바깥 탭 시 켜닫힘 · 좌우 스와이프 모드 순환
   ③ findAllyAtScreen() 의 `|| u.isLeader === false` 제거 → 리더·파티원 전원 3D 필드 탭 [장비] 휠
   실행: index.html = backup/index_v5627.html → patch_5628.py → patch_5628b.py"""
import sys, json, hashlib, time

ROOT = '/workspace/work/jiu-3d-test-ghpages'
IDX = f'{ROOT}/index.html'
src = open(IDX, encoding='utf-8').read()
orig = src
log = []


def rep(name, old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit(f'[patch fail] {name}: expected {count} match, got {n} :: {old[:100]!r}')
    src = src.replace(old, new, count)
    log.append({'name': name, 'bytes_old': len(old), 'bytes_new': len(new)})


# ── ① 미니 상태창: 스킬 4칸을 4×1 한 줄로 (HTML 이동 + CSS) ───────────────
rep('ms_grid_leader_html',
    """      <div class="ms-sq4" id="msSkillGrid" aria-label="액티브 스킬 4칸 (전용 1 + 스킬북 3)"></div>
    </div>
    <div class="ms-statline" id="msStatLine"></div>""",
    """    </div>
    <!-- v5.6.28 (#71907): 스킬 4칸을 4×1 가로 1줄(32~34px 정사각 · flex-shrink:0)로 내려 더 크고 또렷하게 -->
    <div class="ms-sq4" id="msSkillGrid" aria-label="액티브 스킬 4칸 (전용 1 + 스킬북 3 · 4×1 한 줄)"></div>
    <div class="ms-statline" id="msStatLine"></div>""")
rep('ms_grid_comp_html',
    """      <div class="ms-sq4" id="mscSkillGrid" aria-label="파티원 액티브 스킬 4칸"></div>
    </div>
    <div class="ms-statline" id="mscStatLine"></div>""",
    """    </div>
    <div class="ms-sq4" id="mscSkillGrid" aria-label="파티원 액티브 스킬 4칸 · 4×1 한 줄"></div>
    <div class="ms-statline" id="mscStatLine"></div>""")

# ── ② 하단 도크: [물약] — [AUTO] — [아지트] 순서 ──────────────────────────
rep('dock_order_html',
    """    <div class="auto-sw dk3" id="btnAuto" role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="2" aria-valuenow="0" data-mode="leader" aria-pressed="true"
        aria-label="AUTO — 리더 점사 · OFF · 각자 사냥" title="좌: 리더 점사 · 가운데: OFF · 우: 각자 사냥 (좌우로 밀거나 해당 칸 탭 · Space)"></div>
    <button class="medal-orb dk3" id="btnPot" type="button" aria-label="오토 물약 (빨·주·맑·초록)" title="오토 물약 — 빨·주·맑·초록 AUTO ON/OFF · 지휘 % 연동">
      <span class="mo-ic" id="btnPotIc" aria-hidden="true"></span>
      <b class="sr-only">물약</b>
    </button>
    <button class="medal-orb agit-orb dk3" id="btnAgit" type="button" aria-label="아지트 열기" title="아지트 — 여관방 · 훈련장 · 자율 수련 · 분양">
      <span class="agit-orb-ic" id="btnAgitIc" aria-hidden="true"></span>
      <b class="sr-only">아지트</b>
    </button>""",
    """    <!-- v5.6.28 (#71931 · #71945 · #71959): [물약] — [AUTO 1.3× 정가운데] — [아지트] · 평소 AUTO 현재 엠블럼 1개 · 탭 시 위로 리더·OFF·각자 3개 팝업 (물약·아지트 위치 불변) -->
    <button class="medal-orb dk3" id="btnPot" type="button" aria-label="오토 물약 (빨·주·맑·초록)" title="오토 물약 — 빨·주·맑·초록 AUTO ON/OFF · 지휘 % 연동">
      <span class="mo-ic" id="btnPotIc" aria-hidden="true"></span>
      <b class="sr-only">물약</b>
    </button>
    <div class="auto-sw dk3" id="btnAuto" role="group" tabindex="0" aria-haspopup="true" aria-expanded="false" aria-valuemin="0" aria-valuemax="2" aria-valuenow="0" data-mode="leader" data-open="0" aria-pressed="true"
        aria-label="AUTO — 리더 점사" title="탭: 리더 점사 · OFF · 각자 사냥 선택 (좌우 스와이프 · Space)"></div>
    <button class="medal-orb agit-orb dk3" id="btnAgit" type="button" aria-label="아지트 열기" title="아지트 — 여관방 · 훈련장 · 자율 수련 · 분양">
      <span class="agit-orb-ic" id="btnAgitIc" aria-hidden="true"></span>
      <b class="sr-only">아지트</b>
    </button>""")

# ── ③ AUTO 스위치 HTML — 단일 엠블럼 + 위로 펼쳐지는 팝업 3개 ───────────────
rep('auto_switch_html',
    """function v5626AutoSwitchHtml(mode) {
  const seg = (m, label, src) => '<button class="as-seg' + (mode === m ? ' on' : '') + '" type="button" data-auto="' + m + '" aria-label="' + label + '" aria-pressed="' + (mode === m) + '" tabindex="-1">' +
    '<img class="as-emblem" src="' + src + '" alt="" draggable="false"></button>';
  return '<span class="as-knob" aria-hidden="true"></span>' +
    seg('leader', '리더 점사', DOCK_ICONS.leader) +
    seg('off', '자동 OFF', DOCK_ICONS.off) +
    seg('free', '각자 도생', DOCK_ICONS.free) +
    '<span class="sr-only" id="autoText"></span>';
}""",
    """function v5626AutoSwitchHtml(mode) {
  const seg = (m, label, src) => '<button class="as-seg' + (mode === m ? ' on' : '') + '" type="button" data-auto="' + m + '" aria-label="' + label + '" aria-pressed="' + (mode === m) + '" tabindex="-1">' +
    '<img class="as-emblem" src="' + src + '" alt="" draggable="false"></button>';
  /* v5.6.28 (#71931 · #71945 · #71959): 평소 = 현재 선택된 AUTO 엠블럼 1개(1.3× · 정가운데) · 탭 = 위로 리더·OFF·각자 3개 팝업 */
  return '<button class="as-solo" type="button" tabindex="-1" aria-label="AUTO 모드 펼치기 (리더 · OFF · 각자)" data-auto="' + mode + '"><img class="as-emblem" src="' + DOCK_ICONS[mode] + '" alt="" draggable="false"></button>' +
    '<div class="as-pop" role="group" aria-label="AUTO 모드 선택 — 리더 점사 · OFF · 각자 사생">' +
    seg('leader', '리더 점사', DOCK_ICONS.leader) +
    seg('off', '자동 OFF', DOCK_ICONS.off) +
    seg('free', '각자 도생', DOCK_ICONS.free) +
    '</div>' +
    '<span class="sr-only" id="autoText"></span>';
}
/* v5.6.28: AUTO 팝업 열림/닫힘 — 선택 후 3초 · 미조작 3초 · 바깥 탭 즉시 닫힘 */
let _v5628AutoCloseT = 0;
function v5628AutoIsOpen() { const el = document.getElementById('btnAuto'); return !!(el && el.getAttribute('data-open') === '1'); }
function v5628AutoSetOpen(on, why) {
  const el = document.getElementById('btnAuto'); if (!el) return null;
  const open = !!on;
  el.setAttribute('data-open', open ? '1' : '0');
  el.setAttribute('aria-expanded', String(open));
  el.classList.toggle('open', open);
  try { clearTimeout(_v5628AutoCloseT); } catch (e) {}
  if (open) _v5628AutoCloseT = setTimeout(function () { try { v5628AutoSetOpen(false, 'idle3s'); } catch (e) {} }, 3000);
  state.v5628Auto = { open: open, at: Date.now(), autoMs: 3000, why: why || null };
  return state.v5628Auto;
}
function v5628AutoCycle(dir) {
  const el = document.getElementById('btnAuto'); if (!el) return null;
  const cur = el.getAttribute('data-mode') || 'leader'; const i = cur === 'leader' ? 0 : (cur === 'off' ? 1 : 2);
  const ni = (i + (dir > 0 ? 1 : -1) + 3) % 3;
  v5626SetAutoMode(['leader', 'off', 'free'][ni]);
  if (state.lastAutoSet) state.lastAutoSet.via = 'swipe';
  return state.lastAutoSet;
}
document.addEventListener('pointerdown', function (e) {
  try {
    if (!v5628AutoIsOpen()) return;
    const el = document.getElementById('btnAuto'); if (!el || (e.target && el.contains(e.target))) return;
    v5628AutoSetOpen(false, 'outside');
  } catch (err) {}
}, true);""")

# ── ④ v5626RenderAutoSwitch — 단일 엠블럼 src·라벨 동기화 + data-open 초기값 ─
rep('auto_switch_render',
    """  el.querySelectorAll('.as-seg').forEach((b) => { const on = b.getAttribute('data-auto') === mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
  const txt = document.getElementById('autoText'); if (txt) txt.textContent = 'AUTO ' + (mode === 'free' ? 'ON · 각자 사냥' : (mode === 'leader' ? 'ON · 리더 점사' : 'OFF'));
}""",
    """  el.querySelectorAll('.as-seg').forEach((b) => { const on = b.getAttribute('data-auto') === mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
  const solo = el.querySelector('.as-solo');
  if (solo) {
    const im = solo.querySelector('img.as-emblem'); const want = DOCK_ICONS[mode];
    if (im && im.getAttribute('src') !== want) im.setAttribute('src', want);
    if (solo.getAttribute('data-auto') !== mode) solo.setAttribute('data-auto', mode);
    solo.setAttribute('aria-label', 'AUTO — ' + (mode === 'free' ? '각자 사생' : (mode === 'leader' ? '리더 점사' : 'OFF')) + ' · 탭해서 변경');
  }
  if (!el.getAttribute('data-open')) { el.setAttribute('data-open', '0'); el.setAttribute('aria-expanded', 'false'); }
  const txt = document.getElementById('autoText'); if (txt) txt.textContent = 'AUTO ' + (mode === 'free' ? 'ON · 각자 사냥' : (mode === 'leader' ? 'ON · 리더 점사' : 'OFF'));
}""")

# ── ⑤ AUTO 포인터 핸들러 — 탭=펼침 · 선택=3초 후 접힘 · 스와이프=모드 순환 ──
rep('auto_pointer_handlers',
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
    if (d.moved) { const m = modeAtX(e.clientX); v5626SetAutoMode(m); if (state.lastAutoSet) state.lastAutoSet.via = 'drag'; return; }
    if (d.seg && d.seg.dataset && d.seg.dataset.auto) { const m = d.seg.dataset.auto; v5626SetAutoMode(m); if (state.lastAutoSet) state.lastAutoSet.via = 'segment'; return; }
    /* 빈 부분 탭 = 위치 기준 스냅 */
    const m = modeAtX(e.clientX); v5626SetAutoMode(m); if (state.lastAutoSet) state.lastAutoSet.via = 'tap';
  };
  el.addEventListener('pointerup', finish);
  el.addEventListener('pointercancel', finish);
  el.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); e.stopPropagation(); const cur = el.getAttribute('data-mode') || 'leader'; const i = cur === 'leader' ? 0 : (cur === 'off' ? 1 : 2); const ni = Math.max(0, Math.min(2, i + (e.key === 'ArrowRight' ? 1 : -1))); v5626SetAutoMode(['leader', 'off', 'free'][ni]); }
  });
})();""",
    """/* v5.6.28 (#71931 · #71945 · #71959): AUTO — 평소 현재 엠블럼 1개(1.3× · 정가운데) · 탭 = 위로 3개(리더·OFF·각자) 팝업 · 좌우 스와이프 = 이전/다음 모드 · 선택/미조작 3초 후 또는 바깥 탭 시 쏙 접힘 */
(() => {
  const el = btnAuto; if (!el) return;
  let drag = null;
  el.addEventListener('pointerdown', (e) => {
    drag = { x0: e.clientX, y0: e.clientY, moved: false, id: e.pointerId,
      seg: (e.target && e.target.closest) ? e.target.closest('.as-seg') : null, wasOpen: v5628AutoIsOpen() };
    el.classList.add('dragging');
    try { el.setPointerCapture(e.pointerId); } catch (err) {}
  });
  el.addEventListener('pointermove', (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    const dx = e.clientX - drag.x0;
    if (Math.abs(dx) >= 12) drag.moved = true;
  });
  const finish = (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    const d = drag; drag = null; el.classList.remove('dragging');
    if (e.type === 'pointercancel') return;
    if (d.moved) {
      const dx = e.clientX - d.x0;
      v5628AutoCycle(dx > 0 ? 1 : -1);                     // 좌우 스와이프 = 다음/이전 모드 (접힘·펼침 공통)
      if (d.wasOpen) v5628AutoSetOpen(true, 'swipe');     // 펼침 상태였다면 선택 후 3초 뒤 접힘
      return;
    }
    if (d.seg && d.seg.dataset && d.seg.dataset.auto) {
      v5626SetAutoMode(d.seg.dataset.auto);
      if (state.lastAutoSet) state.lastAutoSet.via = 'segment';
      state.v5628AutoSel = { mode: d.seg.dataset.auto, at: Date.now() };
      v5628AutoSetOpen(true, 'selected');                 // 선택 후 3초 뒤 쏙 접힘 (타이머 재시작)
      return;
    }
    if (d.wasOpen) { v5628AutoSetOpen(false, 'self'); return; }   // 펼친 상태에서 AUTO 자체를 다시 탭 = 접기
    v5628AutoSetOpen(true, 'tap');                         // 접힘 상태에서 AUTO 1개 탭 = 위로 3개 펼침
  };
  el.addEventListener('pointerup', finish);
  el.addEventListener('pointercancel', finish);
  el.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); e.stopPropagation(); v5628AutoCycle(e.key === 'ArrowRight' ? 1 : -1); }
    else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); v5628AutoSetOpen(!v5628AutoIsOpen(), 'key'); }
  });
})();""")

# ── ⑤b #72319 — AUTO ON/OFF 전환 순간 살짝 진동 (OFF [10,28,10] · ON 18ms) ─────
rep('auto_vibrate',
    "  if (el._swBuilt === true && _prevMode && _prevMode !== mode) { try { v5627AutoToast(mode); } catch (e) {} }",
    "  if (el._swBuilt === true && _prevMode && _prevMode !== mode) { try { v5627AutoToast(mode); } catch (e) {} }\n  /* v5.6.28 (#72319): AUTO 모드 전환/ON·OFF 순간 살짝 진동 — OFF [10,28,10] · ON 18ms */\n  if (el._swBuilt === true && _prevMode && _prevMode !== mode) { try { if (navigator.vibrate) if (!navigator.userActivation || navigator.userActivation.hasBeenActive) navigator.vibrate(mode === 'off' ? [10, 28, 10] : 18); } catch (e) {} }")

# ── ⑥ findAllyAtScreen — 파티원 탭 차단 제거 (#71975 · #71984) ──────────────
rep('ally_tap_fix',
    "    if (!u || !u.alive || !u.comp || u.isLeader === false) continue;",
    "    /* v5.6.28 (#71975 · #71984): 리더(세이렌)만 되고 파티원(엘린 등) 탭이 막히던 `|| u.isLeader === false` 제거 — 리더·파티원 전원 3D 필드 탭 → [장비] 휠 */\n    if (!u || !u.alive || !u.comp) continue;")

# ── ⑦ v5628Css — 4×1 스킬 줄 + AUTO 팝업 스타일 ───────────────────────────
css = r'''<style id="v5628Css">
/* ═════════════ v5.6.28 (#71907 · #71931 · #71945 · #71959) ═════════════ */
/* ① 좌상단 미니 상태창 — 스킬 4칸을 4×1 가로 1줄 · 32~34px 정사각 (flex-shrink:0 · aspect-ratio:1/1) */
.mini-status .ms-sq4{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;grid-template-columns:none!important;grid-template-rows:none!important;
  flex:0 0 100%!important;width:100%;gap:3px!important;margin-top:4px;justify-content:flex-start;align-items:center}
.mini-status.folded .ms-sq4{display:none!important}
.mini-status .ms-sq4 .ms-q{flex:0 0 34px!important;width:34px!important;height:34px!important;min-width:34px!important;aspect-ratio:1/1;border-radius:7px}
.mini-status .ms-sq4 .ms-q .ms-qs{font-size:12px}
.mini-status .ms-sq4 .ms-q.locked .ms-qs{font-size:9px}
.mini-status .ms-sq4 .ms-q .ms-qs svg{width:13px;height:13px}
@media (max-height:480px){
  .mini-status .ms-sq4 .ms-q{flex-basis:30px!important;width:30px!important;height:30px!important;min-width:30px!important}
  .mini-status .ms-sq4 .ms-q .ms-qs{font-size:10px}
}
@media (max-width:520px){
  .mini-status .ms-sq4 .ms-q{flex-basis:32px!important;width:32px!important;height:32px!important;min-width:32px!important}
}
/* ② 하단 도크 [물약] — [AUTO 1.3× 정가운데] — [아지트] · 평소 AUTO 1개 · 탭 → 위로 3개 팝업 */
#dock .dock-inner.dock3 #btnAuto.auto-sw{position:relative;display:flex;align-items:center;justify-content:center;width:74px;height:74px;min-width:74px;min-height:74px;padding:0;border-radius:50%;
  border:1px solid rgba(200,155,60,.45);background:rgba(10,14,17,.82);box-shadow:inset 0 2px 8px rgba(0,0,0,.5);overflow:visible;cursor:pointer;opacity:1;
  transition:border-color .18s ease,box-shadow .18s ease,transform .12s ease}
#dock .dock-inner.dock3 #btnAuto.auto-sw:active{transform:scale(.96)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-solo{position:relative;width:70px;height:70px;display:flex;align-items:center;justify-content:center;padding:0;border:0;background:transparent;border-radius:50%;pointer-events:none}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-solo .as-emblem{width:70px;height:70px;display:block;border-radius:50%;object-fit:cover;pointer-events:none;
  filter:drop-shadow(0 1px 2px rgba(0,0,0,.7)) drop-shadow(0 0 7px rgba(255,210,90,.55));transition:transform .16s ease,filter .16s ease}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="leader"]{border-color:rgba(255,214,110,.86);box-shadow:0 0 16px -4px rgba(255,210,90,.8),inset 0 2px 8px rgba(0,0,0,.5)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"]{border-color:rgba(170,185,200,.7);box-shadow:0 0 12px -4px rgba(150,170,190,.6),inset 0 2px 8px rgba(0,0,0,.5)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"] .as-solo .as-emblem{filter:drop-shadow(0 1px 2px rgba(0,0,0,.7)) drop-shadow(0 0 6px rgba(170,190,210,.5)) saturate(.9) brightness(1.03)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"]{border-color:rgba(110,235,215,.86);box-shadow:0 0 16px -4px rgba(110,235,215,.8),inset 0 2px 8px rgba(0,0,0,.5)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"] .as-solo .as-emblem{filter:drop-shadow(0 1px 2px rgba(0,0,0,.7)) drop-shadow(0 0 7px rgba(110,235,215,.6))}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-open="1"] .as-solo .as-emblem{transform:scale(1.04)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop{position:absolute;left:50%;bottom:calc(100% + 12px);transform:translate(-50%,8px) scale(.86);transform-origin:50% 100%;
  display:flex;align-items:center;gap:6px;padding:6px 8px;border-radius:999px;border:1px solid rgba(214,176,104,.55);background:rgba(8,12,15,.94);
  box-shadow:0 10px 26px rgba(0,0,0,.62),inset 0 1px 0 rgba(255,229,170,.14);opacity:0;pointer-events:none;visibility:hidden;
  transition:opacity .16s ease,transform .2s cubic-bezier(.3,1.35,.5,1),visibility 0s linear .2s}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-open="1"] .as-pop{opacity:1;transform:translate(-50%,0) scale(1);pointer-events:auto;visibility:visible;transition:opacity .14s ease,transform .2s cubic-bezier(.3,1.35,.5,1),visibility 0s}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop .as-seg{width:62px;height:62px;flex:0 0 62px;display:flex;align-items:center;justify-content:center;padding:0;border:0;border-radius:50%;background:rgba(12,16,20,.6);pointer-events:auto;cursor:pointer;position:relative;transition:transform .14s ease,background .14s ease}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop .as-seg .as-emblem{width:56px;height:56px;border-radius:50%;object-fit:cover;display:block;opacity:.72;filter:saturate(.82) brightness(.92);transition:opacity .14s ease,filter .14s ease,transform .14s ease}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop .as-seg.on{background:rgba(40,30,10,.72);box-shadow:inset 0 0 0 2px rgba(255,224,130,.9),0 0 10px -3px rgba(255,210,90,.9)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop .as-seg.on .as-emblem{opacity:1;filter:drop-shadow(0 0 6px rgba(255,210,90,.55)) drop-shadow(0 1px 2px rgba(0,0,0,.7));transform:none}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"] .as-pop .as-seg[data-auto="off"].on{background:rgba(26,32,38,.8);box-shadow:inset 0 0 0 2px rgba(190,205,220,.8),0 0 10px -3px rgba(150,170,190,.7)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"] .as-pop .as-seg[data-auto="free"].on{background:rgba(8,40,34,.82);box-shadow:inset 0 0 0 2px rgba(160,250,230,.9),0 0 10px -3px rgba(110,235,215,.9)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop .as-seg:active{transform:scale(.94)}
@media (max-height:480px){
  #dock .dock-inner.dock3 #btnAuto.auto-sw{width:60px;height:60px;min-width:60px;min-height:60px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw .as-solo{width:56px;height:56px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw .as-solo .as-emblem{width:53px;height:53px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop .as-seg{width:52px;height:52px;flex-basis:52px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw .as-pop .as-seg .as-emblem{width:47px;height:47px}
}
</style>
'''
anchor = """#xrBanner .xr-detail .xr-note{margin-top:5px;font-size:9px}
</style>
"""
rep('insert_v5628_css', anchor, anchor + css)

# ── ⑧ state 기본값 (v5628Auto) ───────────────────────────────────────────
rep('state_auto_dock', "  v5628Freeze: false, v5628Paused: false, zoomPunch: 1, zoomPunchT: 0, lastSeirenFx: null, lastHarvest: null, lastVowRevive: null,",
    "  v5628Freeze: false, v5628Paused: false, zoomPunch: 1, zoomPunchT: 0, lastSeirenFx: null, lastHarvest: null, lastVowRevive: null, v5628Auto: null, v5628AutoSel: null,")

if '--check' in sys.argv:
    print('CHECK ONLY — would apply', len(log), 'patches'); sys.exit(0)
open(IDX, 'w', encoding='utf-8').write(src)
out = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'patches': log, 'before_sha1': hashlib.sha1(orig.encode('utf-8')).hexdigest(), 'after_sha1': hashlib.sha1(src.encode('utf-8')).hexdigest(), 'bytes': len(src.encode('utf-8'))}
json.dump(out, open(f'{ROOT}/shots_v5_6_28/_work/patch_5628b_log.json', 'w'), ensure_ascii=False, indent=1)
print('PATCHED-B', len(log), 'patches ·', len(src.encode('utf-8')), 'bytes · sha1', out['after_sha1'])
