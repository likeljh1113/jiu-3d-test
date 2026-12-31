#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 패치 D — #70259 필드 3D 아군 탭 → 그 캐릭터 [장비] 휠 · #70271 하단 [장비] 버튼 삭제 · #70241 미니카드 탭 확인 보강"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[D:{label}] expected {n}, got {c} :: {old[:110]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ── 1. [#70259] 아군 화면 히트박스 + findAllyAtScreen (enemyScreenRect 바로 뒤) ──
rep("""function findEnemyAtScreen(clientX, clientY) {""",
"""/* v5.6.26 (#70259): 필드 3D 아군 캐릭터 탭 → 그 캐릭터 [장비] 휠 — 머리~발 bbox + 모바일 넉넉한 터치 반경(~40px) */
function allyScreenRect(u) {
  const M = MODELS[u.kind]; if (!M) return null;
  const h = M.nativeH * uBase(u), hw = M.halfW * uBase(u);
  tmpV.set(u.x, 0, u.z).project(camera);
  const fx = (tmpV.x * 0.5 + 0.5) * innerWidth, fy = (-tmpV.y * 0.5 + 0.5) * innerHeight;
  tmpV.set(u.x, h, u.z).project(camera);
  const hy = (-tmpV.y * 0.5 + 0.5) * innerHeight;
  tmpV.set(u.x + hw, 0, u.z).project(camera);
  const rx = Math.abs((tmpV.x * 0.5 + 0.5) * innerWidth - fx);
  const halfW = Math.max(30, rx * 1.25);
  return { x0: fx - halfW, x1: fx + halfW, y0: Math.min(fy, hy), y1: Math.max(fy, hy) };
}
function findAllyAtScreen(clientX, clientY) {
  let best = null, bd = 1e9;
  for (const u of partyUnits) {
    if (!u || !u.alive || !u.comp || u.isLeader === false) continue;
    const r = allyScreenRect(u); if (!r) continue;
    const pad = 40;   // 모바일 터치 반경 ~40px (발밑 이름표 포함)
    if (clientX < r.x0 - pad || clientX > r.x1 + pad || clientY < r.y0 - pad || clientY > r.y1 + pad) continue;
    const d = Math.hypot(clientX - (r.x0 + r.x1) / 2, clientY - (r.y0 + r.y1) / 2);
    if (d < bd) { bd = d; best = u; }
  }
  return best;
}
function v5626OpenGearForCid(cid) {
  if (!cid || !save) return false;
  try { state.bagWearer = cid; openGearWheel(); state.lastGearOpen = { via: state.lastGearOpenVia || 'canvas', cid: cid, at: Date.now() }; return true; } catch (e) { return false; }
}
function findEnemyAtScreen(clientX, clientY) {""", 1, 'ally-screen-rect')

# ── 2. [#70259] endPointer — NPC 다음 · 몬스터/이동 전에 아군 탭 ──
rep("""    try { const pn = findTownNpcAtScreen(e.clientX, e.clientY); if (pn) { openTownNpcShop(pn); return; } } catch (err) {}
    // v4.4a: 몬스터 직접 지정이 먼저 — 아니면 탭 지점으로 걸어감 (AUTO는 도착까지 가로채지 않음)""",
"""    try { const pn = findTownNpcAtScreen(e.clientX, e.clientY); if (pn) { openTownNpcShop(pn); return; } } catch (err) {}
    // v5.6.26 (#70259): 움직이는 필드 3D 아군 캐릭터 탭 → 이동하지 않고 그 캐릭터 [장비] 휠 오픈 (수동 이동 처리 전)
    try { const au = findAllyAtScreen(e.clientX, e.clientY); if (au && au.comp) { state.lastGearOpenVia = 'canvas'; v5626OpenGearForCid(au.comp.id); unlockAudio(); return; } } catch (err) {}
    // v4.4a: 몬스터 직접 지정이 먼저 — 아니면 탭 지점으로 걸어감 (AUTO는 도착까지 가로채지 않음)""", 1, 'endPointer-ally-tap')

# ── 3. [#70241] 미니카드 탭 → 해당 캐릭터 장비 휠 (기록용 via) ──
rep("""function openMiniGearWheel(isComp) {
  try {
    const u = isComp ? (partyUnits.length > 1 ? partyUnits[1] : null) : karinaUnit;
    if (!u || !u.comp) return false;
    state.bagWearer = u.comp.id;
    openGearWheel();
    return true;
  } catch (e) { return false; }
}""",
"""function openMiniGearWheel(isComp) {
  try {
    const u = isComp ? (partyUnits.length > 1 ? partyUnits[1] : null) : karinaUnit;
    if (!u || !u.comp) return false;
    state.bagWearer = u.comp.id;
    state.lastGearOpenVia = 'miniCard';
    openGearWheel();
    try { state.lastGearOpen = { via: 'miniCard', cid: u.comp.id, name: u.comp.name, at: Date.now() }; } catch (e) {}
    return true;
  } catch (e) { return false; }
}""", 1, 'openMiniGearWheel-log')

# ── 4. [#70271] 하단 도크 [장비] 버튼 삭제 (스피커·절전·설정·AUTO·물약·아지트 유지) ──
rep("""    <button class="medal-orb" id="btnWheel" type="button" aria-label="장비 원형 휠" title="장비 — 원형 휠 · SET 1/2">
      <span class="mo-ic" id="btnWheelIc" aria-hidden="true"></span>
      <b>장비</b>
    </button>
""", "    <!-- v5.6.26 (#70271): 하단 [장비] 버튼 삭제 — 장비 진입은 ① 필드 3D 아군 캐릭터 탭 ② 좌상단 미니 상태창 초상화/이름 탭 -->\n", 1, 'dock-remove-gear')

# v5625/5626 검증용 — btnWheel 존재 여부가 null 이어도 안전한지 확인 (addEventListener 가드 있음)
rep("""  const _btnWheel = document.getElementById('btnWheel');
  if (_btnWheel) {""",
"""  const _btnWheel = document.getElementById('btnWheel');   // v5.6.26 (#70271): 버튼 삭제됨 — null 이면 그냥 넘어감 (openGearWheel 함수는 유지)
  if (_btnWheel) {""", 1, 'btnWheel-guard-comment')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)

# ── 5. hero stories— UI READY(15 → >=15) + index.html 스크립트 태그 ──
U = '/workspace/work/jiu-3d-test-ghpages/assets/jiu3d_hero_stories_ui.js'
u = io.open(U, encoding='utf-8').read()
old = "    READY = LIST.length === 15;"
assert u.count(old) == 1
u = u.replace(old, "    READY = LIST.length >= 15;   // v5.6.26: 셀레네(16번째 영웅) 추가 — 15인 이상이면 준비 완료")
io.open(U, 'w', encoding='utf-8').write(u)
print('hero stories ui READY ok')

s = io.open(P, encoding='utf-8').read()
old = '<script src="assets/jiu3d_hero_stories_15.js?v=5615"></script>\n<script src="assets/jiu3d_hero_stories_ui.js?v=5615"></script>'
assert s.count(old) == 1
s = s.replace(old, '<script src="assets/jiu3d_hero_stories_15.js?v=5615"></script>\n<script src="assets/jiu3d_hero_stories_selene.js?v=5626"></script>\n<script src="assets/jiu3d_hero_stories_ui.js?v=5615"></script>')
# codex 스크립트 캐시 버스팅 (v5.6.26)
old = '<script src="assets/jiu3d_codex_synth_core.js"></script>'
assert s.count(old) == 1
s = s.replace(old, '<script src="assets/jiu3d_codex_synth_core.js?v=5626"></script>')
old = '<script src="assets/codex_ui_core.js"></script>'
assert s.count(old) == 1
s = s.replace(old, '<script src="assets/codex_ui_core.js?v=5626"></script>')
io.open(P, 'w', encoding='utf-8').write(s)
print('script tags ok; index', len(s))
