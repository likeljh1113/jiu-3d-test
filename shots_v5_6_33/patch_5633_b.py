#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.33 통합 패치 B — [던전] 시트에 ② 장비·강화석(주문서) 던전 1~5층 나란히 개방 + 일일 1시간 타이머 2종."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'index.html')
s = open(SRC, encoding='utf-8').read()
if 'v5.6.33 통합 모듈 B' in s:
    raise SystemExit('already patched B')


def rep(name, old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:160]!r}')
    s = s.replace(old, new)


# 1) 시트 클릭 액션: dungeon-tab 추가 + dungeon-enter 에 kind 전달
rep('sheet click dungeon act',
    "  else if (act === 'dungeon-enter') { const fn = parseInt(el.dataset.floor, 10) || 1; if (window.__JIU3D__ && window.__JIU3D__.v5632 && typeof v5632DungeonEnter === 'function') { try { v5632DungeonEnter(fn); } catch (eDE) {} } return; }\n  else if (act === 'dungeon-leave') { try { v5632DungeonLeave('manual'); } catch (eDL) {} return; }",
    "  else if (act === 'dungeon-tab') { state.dungeonTab = el.dataset.kind === 'gear' ? 'gear' : 'lumen'; try { renderDungeonSheet(); } catch (eDT) {} return; }   /* v5.6.33: ① 루멘 ↔ ② 장비·강화석 던전 탭 */\n"
    "  else if (act === 'dungeon-enter') { const fn = parseInt(el.dataset.floor, 10) || 1; const kd = el.dataset.kind === 'gear' ? 'gear' : 'lumen'; if (window.__JIU3D__) { try { window.__v5633LastEnter = v5632DungeonEnter(fn, kd); } catch (eDE) {} } return; }   /* v5.6.33: 던전 2종 입장 */\n"
    "  else if (act === 'dungeon-leave') { try { v5632DungeonLeave('manual'); } catch (eDL) {} return; }")

# 2) API v5632 dungeonEnter: kind 인자 전달
rep('api v5632 dungeonEnter kind',
    "        dungeonEnter: (n) => v5632DungeonEnter(n),",
    "        dungeonEnter: (n, kind) => v5632DungeonEnter(n, kind || 'lumen'),   /* v5.6.33: kind 'gear' 지원 */")

# 3) 모듈 B 삽입 (v5632 API 모듈 앞)
MODULE = r'''
/* ═════════════ v5.6.33 통합 모듈 B — ⚒ 장비·강화석(주문서) 던전 1~5층 나란히 개방 + 일일 1시간 타이머 2종 ═════════════
   · save.dungeon = 루멘 던전 타이머 (v5.6.32 그대로) · save.gearDungeon = 장비·강화석 던전 타이머 (신규 필드 · 새 localStorage 키 0)
   · 각 던전 독립: 매일 1시간 / 00:00 KST 충전 · 던전 안(state.map = lumen_fN | gear_fN)에 있는 동안에만 그 던전 시간이 흐름
   · [던전] 시트: ① 루멘 던전 | ② 장비·강화석(주문서) 던전 나란히 선택 → 1~5층 카드 → [입장] */
const V5633_DUNGEON_MAX = 3600;
function v5633DungeonFmt(sec) { sec = Math.max(0, Math.floor(Number(sec) || 0)); const m = Math.floor(sec / 60), ss = sec % 60; return String(m).padStart(2, '0') + ':' + String(ss).padStart(2, '0'); }
function v5633GearDungeonState() {
  if (!save) return { date: v5632KstDate(), leftSec: V5633_DUNGEON_MAX };
  if (!save.gearDungeon || typeof save.gearDungeon !== 'object') save.gearDungeon = { date: v5632KstDate(), leftSec: V5633_DUNGEON_MAX, lastFloor: 0 };
  const today = v5632KstDate();
  if (save.gearDungeon.date !== today) { save.gearDungeon.date = today; save.gearDungeon.leftSec = V5633_DUNGEON_MAX; save.gearDungeon.rechargedAt = Date.now(); try { saveNow(); } catch (e) {} }
  if (typeof save.gearDungeon.leftSec !== 'number' || !isFinite(save.gearDungeon.leftSec)) save.gearDungeon.leftSec = V5633_DUNGEON_MAX;
  save.gearDungeon.leftSec = Math.max(0, Math.min(V5633_DUNGEON_MAX, save.gearDungeon.leftSec));
  return save.gearDungeon;
}
function v5633GearDungeonLeftSec() { return Math.max(0, v5633GearDungeonState().leftSec || 0); }
function v5633InGearDungeon() { return !!(state.map && state.map.indexOf('gear_') === 0); }
function v5633InLumenDungeon() { return !!(state.map && state.map.indexOf('lumen_') === 0); }
function v5633DungeonStateOf(kind) { return kind === 'gear' ? v5633GearDungeonState() : v5632DungeonState(); }
function v5633DungeonLeftOf(kind) { return kind === 'gear' ? v5633GearDungeonLeftSec() : v5632DungeonLeftSec(); }
function v5633DungeonKeysOf(kind) { return kind === 'gear' ? ((window.JIU_GEAR && window.JIU_GEAR.keys) || []) : ((window.JIU_LUMEN && window.JIU_LUMEN.keys) || []); }
function v5633DungeonTitleOf(kind) { return kind === 'gear' ? '⚒ 장비·강화석(주문서) 던전' : '💎 루멘 던전'; }
function v5633DungeonShortOf(kind) { return kind === 'gear' ? '장비·강화석 던전' : '루멘 던전'; }

/* v5.6.33: v5632InDungeon 은 두 던전 전부 포함 (기존 호출 호환 유지) */
v5632InDungeon = function () { return v5633InLumenDungeon() || v5633InGearDungeon(); };

/* v5.6.33: 던전 타이머 틱 — 현재 맵 종류의 타이머만 차감 (실경과 시각 기준) */
v5632DungeonTick = function (dt) {
  try {
    if (!save || !state.playing || !V5632.ready) return;
    const inL = v5633InLumenDungeon(), inG = v5633InGearDungeon();
    if (!inL && !inG) return;
    if (state.view !== 'battle') return;
    const D = inG ? v5633GearDungeonState() : v5632DungeonState();
    const nowMs = performance.now();
    if (!state.dungeonLastTick) state.dungeonLastTick = nowMs;
    let d = (nowMs - state.dungeonLastTick) / 1000; state.dungeonLastTick = nowMs;
    d = Math.max(0, Math.min(d, 3));
    D.leftSec = Math.max(0, D.leftSec - d);
    state.dungeonTickAt = Date.now();
    if (D.leftSec <= 0) { v5632DungeonLeave('timeout'); return; }
    if (!state.dungeonSaveT || Date.now() - state.dungeonSaveT > 4000) { state.dungeonSaveT = Date.now(); try { saveNow(); } catch (e) {} }
    const fmt = v5633DungeonFmt(D.leftSec);
    try { const el = document.getElementById(inG ? 'dungeonLeftGear' : 'dungeonLeft'); if (el) el.textContent = fmt; } catch (e2) {}
    try { const el2 = document.getElementById('dockDungeon'); if (el2) el2.textContent = fmt; } catch (e3) {}
  } catch (e) {}
};

/* v5.6.33: 던전 입장 — kind 'lumen' | 'gear' · 각 던전 독립 일일 1시간 */
v5632DungeonEnter = function (floorNum, kind) {
  state.dungeonLastTick = 0;
  const kd = (kind === 'gear') ? 'gear' : 'lumen';
  const mk = kd + '_f' + (parseInt(floorNum, 10) || 1);
  const M = (CONT.maps || {})[mk]; if (!M) return Promise.resolve({ ok: false, reason: 'no_map' });
  const D = v5633DungeonStateOf(kd);
  if (D.leftSec <= 0) { try { toast('⏳ 오늘의 ' + v5633DungeonShortOf(kd) + ' 이용 시간을 모두 사용했습니다 — 00:00 KST 에 1시간 충전', ''); } catch (e) {} return Promise.resolve({ ok: false, reason: 'no_time', leftSec: 0 }); }
  const lc = (typeof leaderCompOf === 'function') ? leaderCompOf() : null;
  const lv = lc ? (lc.lv || 1) : 1, req = M.lvReq || 1;
  if (lv < req) { try { toast('🔒 ' + M.name + ' — Lv.' + req + '+ 이상 입장 가능 (현재 Lv.' + lv + ')', ''); } catch (e2) {} return Promise.resolve({ ok: false, reason: 'level', lv: lv, req: req }); }
  if (!v5632InDungeon() && karinaUnit) state.dungeonReturn = { map: state.map, x: +karinaUnit.x.toFixed(3), z: +karinaUnit.z.toFixed(3) };
  const sp = (M.zones && M.zones[0] && M.zones[0].spawn) || M.spawn;
  try { if (state.sheet) closeSheet(); } catch (e3) {}
  state.dungeonFloor = parseInt(floorNum, 10) || 1;
  state.dungeonKind = kd;
  D.lastFloor = state.dungeonFloor;
  return switchMap(mk, { force: true, contArrive: { map: mk, u: sp[0], v: sp[1] } }).then(ok => {
    if (ok) { try { saveNow(); } catch (e4) {} try { toast((kd === 'gear' ? '⚒ ' : '💎 ') + v5633DungeonShortOf(kd) + ' ' + state.dungeonFloor + '층 입장 — 남은 이용 시간 ' + v5633DungeonFmt(v5633DungeonLeftOf(kd)), 'gold'); } catch (e5) {} }
    return { ok: !!ok, map: mk, floor: state.dungeonFloor, kind: kd, leftSec: v5633DungeonLeftOf(kd) };
  });
};
function v5633GearDungeonEnter(floorNum) { return v5632DungeonEnter(floorNum, 'gear'); }

v5632DungeonLeave = function (reason) {
  state.dungeonLastTick = 0;
  try { if (state.sheet) closeSheet(); } catch (e) {}
  const ret = state.dungeonReturn;
  if (ret && ret.map && MAP_DEFS[ret.map] && ret.map.indexOf('lumen_') !== 0 && ret.map.indexOf('gear_') !== 0) {
    return switchMap(ret.map, { force: true, restoreX: ret.x, restoreZ: ret.z }).then(() => {
      try { toast(reason === 'timeout' ? '⏳ 던전 이용 시간 종료 — ' + (MAP_DEFS[ret.map].name || ret.map) + ' 로 귀환' : '🚪 던전에서 나왔습니다 — ' + (MAP_DEFS[ret.map].name || ret.map), reason === 'timeout' ? '' : 'teal'); } catch (e2) {}
      return { ok: true, map: ret.map, reason: reason || 'manual' };
    });
  }
  return switchMap('silver_citadel', { force: true, contArrive: { map: 'silver_citadel', u: 0.32438, v: 0.45455 } }).then(() => {
    try { toast(reason === 'timeout' ? '⏳ 던전 이용 시간 종료 — ③ 백은의 성채로 귀환' : '🚪 던전에서 나왔습니다 — ③ 백은의 성채', reason === 'timeout' ? '' : 'teal'); } catch (e3) {}
    return { ok: true, map: 'silver_citadel', reason: reason || 'manual' };
  });
};

/* v5.6.33: [던전] 시트 — ① 루멘 던전 | ② 장비·강화석(주문서) 던전 나란히 선택 · 1~5층 카드 · 일일 1시간 */
function renderDungeonSheet() {
  const inGear = v5633InGearDungeon(), inLumen = v5633InLumenDungeon();
  let kind = (state.dungeonTab === 'gear') ? 'gear' : (state.dungeonTab === 'lumen' ? 'lumen' : (inGear ? 'gear' : 'lumen'));
  if (inGear) kind = 'gear'; else if (inLumen) kind = 'lumen';
  state.dungeonTab = kind;
  const leftL = v5632DungeonLeftSec(), leftG = v5633GearDungeonLeftSec();
  const lc = (typeof leaderCompOf === 'function') ? leaderCompOf() : null; const lv = lc ? (lc.lv || 1) : 1;
  const keys = v5633DungeonKeysOf(kind);
  const left = kind === 'gear' ? leftG : leftL;
  sheetTabs.innerHTML = '<h2 class="sheet-title big">⚔ 던전</h2>';
  let html = '<div class="v5633-dtabs" role="tablist" aria-label="던전 선택">' +
    '<button class="v5633-dtab' + (kind === 'lumen' ? ' on' : '') + '" type="button" role="tab" aria-selected="' + (kind === 'lumen') + '" data-act="dungeon-tab" data-kind="lumen">' +
      '<span class="v5633-dt-ic">💎</span><span class="v5633-dt-tx"><b>① 루멘 던전</b><small>1~5층 · 일일 1시간</small></span><span class="v5633-dt-left">남은 <b id="dungeonLeft">' + v5633DungeonFmt(leftL) + '</b></span></button>' +
    '<button class="v5633-dtab' + (kind === 'gear' ? ' on' : '') + '" type="button" role="tab" aria-selected="' + (kind === 'gear') + '" data-act="dungeon-tab" data-kind="gear">' +
      '<span class="v5633-dt-ic">⚒</span><span class="v5633-dt-tx"><b>② 장비·강화석(주문서) 던전</b><small>1~5층 · 일일 1시간</small></span><span class="v5633-dt-left">남은 <b id="dungeonLeftGear">' + v5633DungeonFmt(leftG) + '</b></span></button>' +
    '</div>';
  html += '<div class="inv-meta"><span>' + (kind === 'gear' ? '장비 · 주문서 · 세공석 특화' : '루멘 · 장비 · 경험치') + ' · 00:00 KST 자동 충전 · 남은 시간 <b>' + v5633DungeonFmt(left) + '</b></span><span>내 레벨 <b>Lv.' + lv + '</b></span></div>';
  html += '<div class="empty-small" style="padding:4px 2px 8px">6×6 미궁 — 입구 계단에서 시작해 층별 포탈로 다음 층으로 이어집니다. 던전 안에 있는 동안에만 이용 시간이 줄어듭니다. ' + (kind === 'gear' ? '던전마다 일일 1시간이 따로 충전됩니다.' : '') + '</div>';
  if (!keys.length) html += '<div class="empty-note">' + (kind === 'gear' ? '장비·강화석 던전 데이터를 불러오지 못했습니다.' : '루멘 던전 데이터를 불러오지 못했습니다.') + '</div>';
  for (let i = 0; i < keys.length; i++) {
    const mk = keys[i]; const M = (CONT.maps || {})[mk]; if (!M) continue;
    const z = (M.zones && M.zones[0]) || {}; const req = M.lvReq || z.lvReq || 1;
    const locked = lv < req; const here = state.map === mk;
    const pool = Object.keys(z.pool || {}).map(k => ((ENEMY_DEFS[k] || {}).name || k)).join(' · ');
    const port = ((M.portals || [])[0] || {}).label || '';
    const canGo = !locked && left > 0 && state.playing && (state.view === 'battle');
    html += '<div class="v5632-dcard' + (locked ? ' locked' : '') + (here ? ' here' : '') + '" data-dungeon-floor="' + mk + '">' +
      '<div class="v5632-dhead"><span class="v5632-didx">' + escHtml(M.idx || '') + '</span><b class="v5632-dnm">' + escHtml(M.floorTitle || M.name || mk) + '</b>' +
      '<span class="v5632-dlv' + (locked ? ' lock' : '') + '">' + (locked ? '🔒 ' : '') + 'Lv.' + req + '+</span>' + (here ? '<span class="v5632-dhere">지금 여기</span>' : '') + '</div>' +
      '<div class="v5632-dsub">' + escHtml(M.theme || '') + ' · 몹 ' + escHtml(M.lvBand || (z.lvMin + '~' + z.lvMax)) + '</div>' +
      '<div class="v5632-dmobs">' + escHtml(pool) + (M.drops ? (' · 드랍 ' + escHtml(M.drops)) : '') + '</div>' +
      '<div class="v5632-dfoot"><span class="v5632-dport">🌀 ' + escHtml(port) + '</span>' +
      '<button class="btn' + (canGo ? ' primary' : '') + '" type="button" data-act="dungeon-enter" data-kind="' + kind + '" data-floor="' + (i + 1) + '"' + (canGo ? '' : ' disabled aria-disabled="true" style="opacity:.45"') + '>' + (locked ? 'Lv.' + req + ' 필요' : (left <= 0 ? '시간 소진' : (here ? '다시 입장' : '입장'))) + '</button></div></div>';
  }
  if (v5632InDungeon()) html += '<div class="v5632-dleave"><button class="btn" type="button" data-act="dungeon-leave">🚪 던전에서 나가기</button><span class="v5632-dnote">나가도 이용 시간은 사라지지 않아요 (남은 시간 ' + v5633DungeonFmt(left) + ')</span></div>';
  if (left <= 0) html += '<div class="v5632-dnote" style="padding:6px 2px">⏳ 오늘의 ' + v5633DungeonShortOf(kind) + ' 1시간을 모두 사용했습니다. 00:00 KST 에 1시간으로 다시 충전됩니다.</div>';
  html += v5632BossCdLineHtml();
  sheetBody.innerHTML = html;
  sheetFoot.innerHTML = '<button class="btn" type="button" data-act="close">닫기</button>';
  try { const el = document.getElementById('dockDungeon'); if (el) { el.style.display = ''; el.textContent = v5633DungeonFmt(kind === 'gear' ? leftG : leftL); } } catch (e) {}
}
/* v5.6.33: [던전] 배지 — 현재 맵의 던전 타이머 (밖이면 루멘) */
function v5632DungeonBadgeTick() {
  try { const el = document.getElementById('dockDungeon'); if (!el) return; const sec = v5633InGearDungeon() ? v5633GearDungeonLeftSec() : v5632DungeonLeftSec(); el.style.display = ''; el.textContent = v5633DungeonFmt(sec); } catch (e) {}
}
(function () { try { const st = document.createElement('style'); st.id = 'v5633DungeonCss'; st.textContent =
  '.v5633-dtabs{display:flex;gap:8px;margin:2px 0 8px;align-items:stretch}' +
  '.v5633-dtab{flex:1 1 0;min-width:0;display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:12px;border:1px solid rgba(200,155,60,.34);background:linear-gradient(180deg,rgba(22,24,32,.92),rgba(12,13,18,.94));color:#cbbf9f;font:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
  '.v5633-dtab.on{border-color:#f2ce6e;background:linear-gradient(180deg,rgba(58,44,16,.95),rgba(28,22,10,.95));color:#ffe9a8;box-shadow:0 0 16px -6px rgba(242,206,110,.85),inset 0 1px 0 rgba(255,235,170,.22)}' +
  '.v5633-dt-ic{flex:0 0 auto;width:26px;height:26px;border-radius:8px;border:1px solid rgba(242,206,110,.45);display:flex;align-items:center;justify-content:center;font-size:14px;background:rgba(8,11,14,.7)}' +
  '.v5633-dt-tx{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
  '.v5633-dt-tx b{font-size:12.5px;font-weight:900;color:#ffe9b8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
  '.v5633-dt-tx small{font-size:9.5px;color:#9fb0a6;font-weight:700}' +
  '.v5633-dt-left{flex:0 0 auto;font-size:9.5px;color:#9fb0a6;white-space:nowrap}' +
  '.v5633-dt-left b{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:11.5px;color:#8ff5d6;font-weight:800}' +
  '.v5633-dtab.on .v5633-dt-left b{color:#fff3c4}';
  document.head.appendChild(st); } catch (e) {} })();
/* ═════════════ v5.6.33 통합 모듈 B 끝 ═════════════ */
'''
rep('insert module B',
    "/* ═════════════ v5.6.33 통합 모듈 A (⚒ 장비·강화석 던전 5맵 · 🗿 루멘 4~5층 정품 4종 3D · 🧱 island_v2 shade 클램프) 끝 ═════════════ */\n\n/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */",
    "/* ═════════════ v5.6.33 통합 모듈 A (⚒ 장비·강화석 던전 5맵 · 🗿 루멘 4~5층 정품 4종 3D · 🧱 island_v2 shade 클램프) 끝 ═════════════ */\n" + MODULE + "\n/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */")

APIB = r'''
/* ═════════════ v5.6.33 통합 모듈 B — 검증 API (window.__JIU3D__.v5633) ═════════════ */
(function () {
  function attach() {
    try {
      const A = window.__JIU3D__; if (!A) return;
      A.v5633 = Object.assign(A.v5633 || {}, {
        version: 'v5.6.33',
        info: () => ({ version: 'v5.6.33', title: document.title }),
        gearDungeon: () => { const D = v5633GearDungeonState(); const L = v5632DungeonState(); const lc = (typeof leaderCompOf === 'function') ? leaderCompOf() : null; return { map: state.map, kind: v5633InGearDungeon() ? 'gear' : (v5633InLumenDungeon() ? 'lumen' : null), inDungeon: v5632InDungeon(), gearLeftSec: +D.leftSec.toFixed(1), gearLeftFmt: v5633DungeonFmt(D.leftSec), gearDate: D.date, lumenLeftSec: +L.leftSec.toFixed(1), lumenLeftFmt: v5633DungeonFmt(L.leftSec), lumenDate: L.date, leaderLv: lc ? lc.lv : null, gearKeys: (window.JIU_GEAR && window.JIU_GEAR.keys) || [], lumenKeys: (window.JIU_LUMEN && window.JIU_LUMEN.keys) || [], maps: GEAR_FLOOR_KEYS.map(k => { const M = CONT.maps[k] || {}; const z = (M.zones || [])[0] || {}; return { key: k, name: M.name, floorTitle: M.floorTitle, theme: M.theme, lvReq: M.lvReq, lvBand: M.lvBand, pool: Object.keys(z.pool || {}), camps: (z.camps || []).length, slots: (z.camps || []).reduce((a, c) => a + (c.size || 1), 0), portal: (M.portals || [])[0] ? { target: M.portals[0].target, u: M.portals[0].u, v: M.portals[0].v, label: M.portals[0].label } : null, spawn: M.spawn, drops: M.drops || null }; }) }; },
        enterGear: (n) => v5633GearDungeonEnter(n),
        enterLumen: (n) => v5632DungeonEnter(n, 'lumen'),
        leave: () => v5632DungeonLeave('manual'),
        setGearLeft: (sec) => { const D = v5633GearDungeonState(); D.leftSec = Math.max(0, Math.min(V5633_DUNGEON_MAX, Number(sec) || 0)); saveNow(); return D.leftSec; },
        setLumenLeft: (sec) => { const D = v5632DungeonState(); D.leftSec = Math.max(0, Math.min(V5633_DUNGEON_MAX, Number(sec) || 0)); saveNow(); return D.leftSec; },
        setDungeonTab: (kind) => { state.dungeonTab = kind === 'gear' ? 'gear' : 'lumen'; try { renderDungeonSheet(); } catch (e) {} return state.dungeonTab; },
        openDungeonSheet: () => { state.dungeonTab = null; if (v5633InGearDungeon()) state.dungeonTab = 'gear'; openSheet('dungeon'); return state.sheet; },
        dungeonSheetInfo: () => ({ sheet: state.sheet, tab: state.dungeonTab || null, tabs: Array.from(document.querySelectorAll('.v5633-dtab')).map(b => ({ kind: b.dataset.kind, on: b.classList.contains('on'), text: (b.textContent || '').replace(/\s+/g, ' ').trim() })), cards: Array.from(document.querySelectorAll('#sheetBody .v5632-dcard')).map(c => ({ floor: c.dataset.dungeonFloor, name: (c.querySelector('.v5632-dnm') || {}).textContent || null, here: c.classList.contains('here'), locked: c.classList.contains('locked') })), enterBtns: Array.from(document.querySelectorAll('#sheetBody [data-act="dungeon-enter"]')).map(b => ({ floor: b.dataset.floor, kind: b.dataset.kind, disabled: !!b.disabled, text: b.textContent })), leftL: (document.getElementById('dungeonLeft') || {}).textContent || null, leftG: (document.getElementById('dungeonLeftGear') || {}).textContent || null, leaveBtn: !!document.querySelector('#sheetBody [data-act="dungeon-leave"]') }),
        lumen45: () => ({ f4: { models: (MAP_DEFS.lumen_f4 || {}).models, pool: (CONT.maps.lumen_f4.zones[0] || {}).pool }, f5: { models: (MAP_DEFS.lumen_f5 || {}).models, pool: (CONT.maps.lumen_f5.zones[0] || {}).pool, bosses: (CONT.maps.lumen_f5 || {}).bosses || [] }, enemies: ['minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet'].map(k => { const E = ENEMY_DEFS[k] || {}, M = MODELS[E.model || k] || {}; return { kind: k, name: E.name, model: E.model, lv: E.lv, hp: E.hp, atk: E.atk, elite: !!E.elite, boss: !!E.boss, midBoss: !!E.midBoss, scale: E.scale, url: M.url || null, bytes: M.bytes || null, rigged: !!M.rigged, motion: (typeof MOTION_CLASS !== 'undefined' ? MOTION_CLASS[k] : null) || null, drops: !!E.drops }; }) }),
        spawnProbe: () => ({ map: state.map, leader: karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2) } : null, enemies: enemies.filter(e => e && !e.dying).map(e => ({ kind: e.variant || e.kind, lv: e.enemyLvl, hp: Math.round(e.hp), boss: !!(e.enemyDef && e.enemyDef.boss), elite: !!(e.enemyDef && e.enemyDef.elite), contBoss: !!e.contBoss })), bossCount: enemies.filter(e => e && !e.dying && e.enemyDef && e.enemyDef.boss).length, total: enemies.length }),
        modelsLoaded: () => { const out = {}; try { out.loadedKeys = Object.keys((typeof mapAssetState !== 'undefined' && mapAssetState[state.map] && mapAssetState[state.map].models) || {}); } catch (e) {} try { out.geo = Object.keys((typeof MODEL_TEMPLATES !== 'undefined' && MODEL_TEMPLATES) || {}).filter(k => ['minotaur', 'abyssal_ogre_king', 'lich', 'golden_baphomet'].indexOf(k) >= 0); } catch (e) {} return out; },
      });
    } catch (e) { try { window.__errors && window.__errors.push('v5633api:' + (e && e.message)); } catch (e2) {} }
  }
  setTimeout(attach, 0);
})();
/* ═════════════ v5.6.33 통합 모듈 B API 끝 ═════════════ */
'''
rep('insert API v5633 B',
    "/* ═════════════ v5.6.32 통합 모듈 끝 ═════════════ */\n\nboot();",
    "/* ═════════════ v5.6.32 통합 모듈 끝 ═════════════ */\n" + APIB + "\nboot();")

open(SRC, 'w', encoding='utf-8').write(s)
print('patch B OK — bytes', len(s.encode('utf-8')))
