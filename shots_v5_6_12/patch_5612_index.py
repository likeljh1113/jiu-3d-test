#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.12 P0 통합 패치 (index.html) — 0 크레딧
   1) 마을 전체 SAFE ZONE (① 태초 마을 · ③ 백은 마을) + 부두 초원 앵커 이동
   2) 우물 북 → 북쪽 다리 길목 (마스크는 별도 스크립트에서 수정) + 이동 검증 API
   3) 사망/편성해제/맵이동 잔상(고스트) 즉시 제거
   4) 상단 맵 탭 순서·라벨 ① | 1.5 관문길 | ② | ③
   5) 소환 결과 중복 버튼 일원화
   6) 토스트 중앙 상단 분리
   7) 미니 상태창 좌상단/동료 세로 1열/스탯 아이콘/EXP 가독성/터치 장비창
   8) c.mpMax 레벨 배율 lm 누락 수정
   9) alive UV 왜곡 0% + 바람 오버레이 파티클
  10) 도감 정수 4단계(별도 자산 스크립트) — index 훅 보정
  11) ② 잿빛 지하묘지 시작 catacomb3 + 레벨 구간 반전
"""
import io

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
src = io.open(P, encoding='utf-8').read()
orig = src
LOG = []

def rep(old, new, n=1, tag=''):
    global src
    c = src.count(old)
    if c != n:
        raise SystemExit('ANCHOR COUNT %d != %d :: %s :: %r' % (c, n, tag, old[:140]))
    src = src.replace(old, new)
    LOG.append(tag or old[:40].replace('\n', ' '))

# ═════════════════════ 0. 버전 배지 v5.6.11 → v5.6.12 ═════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.11 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.12 · 태초의 섬</title>', 1, 'ver:title')
rep('<span class="hud-badge">3D · v5.6.11</span>', '<span class="hud-badge">3D · v5.6.12</span>', 1, 'ver:hud')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.11</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.12</div>', 1, 'ver:sheet')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.11 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.11 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.12 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.12 · ' + label);", 1, 'ver:doctitle')

# ═════════════════════ 4. 상단 맵 탭 순서·라벨 교정 ═════════════════════
rep('''    <button type="button" class="map-tab on" data-map="island" role="tab" aria-selected="true"><i>①</i><span class="mt-full">태초의 섬</span><span class="mt-short">태초 섬</span></button>
    <button type="button" class="map-tab" data-map="catacomb" role="tab" aria-selected="false"><i>②</i><span class="mt-full">잿빛 지하묘지</span><span class="mt-short">지하묘지</span></button>
    <button type="button" class="map-tab" data-map="highway" role="tab" aria-selected="false"><span class="mt-full">관문길</span><span class="mt-short">관문길</span></button>
    <button type="button" class="map-tab" data-map="silver_citadel" role="tab" aria-selected="false"><span class="mt-full">③ 백은 성채</span><span class="mt-short">③ 백은</span></button>''',
'''    <button type="button" class="map-tab on" data-map="island" role="tab" aria-selected="true"><i>①</i><span class="mt-full">태초의 섬</span><span class="mt-short">태초 섬</span></button>
    <button type="button" class="map-tab" data-map="highway" role="tab" aria-selected="false"><i>1.5</i><span class="mt-full">관문길</span><span class="mt-short">관문길</span></button>
    <button type="button" class="map-tab" data-map="catacomb" role="tab" aria-selected="false"><i>②</i><span class="mt-full">잿빛 지하묘지</span><span class="mt-short">지하묘지</span></button>
    <button type="button" class="map-tab" data-map="silver_citadel" role="tab" aria-selected="false"><span class="mt-full">③ 백은 성채</span><span class="mt-short">③ 백은</span></button>''', 1, 'tabs-order')

# ═════════════════════ 6. 토스트 중앙 상단 분리 ═════════════════════
rep('#banner{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom,0px) + 150px);transform:translate(-50%,10px);z-index:30;pointer-events:none;',
    '#banner{position:fixed;left:50%;top:calc(env(safe-area-inset-top,0px) + 88px);bottom:auto;transform:translate(-50%,-10px);z-index:30;pointer-events:none;', 1, 'toast:top')
rep('@media (min-width:700px){#banner{bottom:calc(env(safe-area-inset-bottom,0px) + 152px)}}',
    '@media (min-width:700px){#banner{top:calc(env(safe-area-inset-top,0px) + 88px);bottom:auto}}', 1, 'toast:top-md')
rep('  #banner{bottom:calc(env(safe-area-inset-bottom,0px) + 100px);font-size:11px;padding:5px 12px}',
    '  #banner{top:calc(env(safe-area-inset-top,0px) + 44px);bottom:auto;font-size:11px;padding:5px 12px}', 1, 'toast:top-sm')

# ═════════════════════ 5. 소환 결과 중복 버튼 일원화 ═════════════════════
rep('''      '<div class="summon-actions">' +
      '<button class="btn pull" id="btnPull1" type="button"' + (have < 1 ? ' aria-disabled="true" style="opacity:.45"' : '') + '>1회 소환 <b>1장</b></button>' +
      '<button class="btn primary pull" id="btnPull10" type="button"' + (have < 10 ? ' aria-disabled="true" style="opacity:.45"' : '') + '>10회 연속 소환 <b>10장</b></button>' +
      '</div>' +''',
'''      ((state.lastPull && state.lastPull.length) ? '' :   /* v5.6.12 (#63022): 결과 창 열려 있는 동안 상단 소환 줄 숨김 → 하단 [10회 다시 소환] 1곳으로 일원화 */
      '<div class="summon-actions">' +
      '<button class="btn pull" id="btnPull1" type="button"' + (have < 1 ? ' aria-disabled="true" style="opacity:.45"' : '') + '>1회 소환 <b>1장</b></button>' +
      '<button class="btn primary pull" id="btnPull10" type="button"' + (have < 10 ? ' aria-disabled="true" style="opacity:.45"' : '') + '>10회 연속 소환 <b>10장</b></button>' +
      '</div>') +''', 1, 'summon:hide-top')

rep('''    /* v5.6.10 (#61444): 결과 창을 닫지 않고 연속 10연차 — [10회 다시 소환] 원탭 버튼 (시트 푸터 = 스크롤 없이 항상 보임) */
    if (res.length >= 10) {
      const have10 = ticketCount(tier) >= 10;
      sheetFoot.innerHTML = '<span class="hud-sub">소환 결과 유지 · 원탭 연속 10연차</span><button class="btn primary summon-again-btn" id="btnSummonAgain10" type="button" aria-label="10회 다시 소환 — 소환권 10장"' +
        (have10 ? '' : ' aria-disabled="true" style="opacity:.45"') + '>10회 다시 소환 <b>10장</b></button>';
    }''',
'''    /* v5.6.10 (#61444) + v5.6.12 (#63022): 결과 창을 닫지 않고 연속 10연차 — 하단 [10회 다시 소환] 1곳 + [결과 닫기] (상단 소환 줄 숨김으로 중복 0) */
    if (res.length) {
      const have10 = ticketCount(tier) >= 10;
      sheetFoot.innerHTML = '<span class="hud-sub">소환 결과 유지 · 원탭 연속 10연차</span>' +
        '<button class="btn summon-clear-btn" id="btnSummonClear" type="button" data-act="summon-clear" aria-label="소환 결과 닫기">결과 닫기</button>' +
        '<button class="btn primary summon-again-btn" id="btnSummonAgain10" type="button" aria-label="10회 다시 소환 — 소환권 10장"' +
        (have10 ? '' : ' aria-disabled="true" style="opacity:.45"') + '>10회 다시 소환 <b>10장</b></button>';
    }''', 1, 'summon:footer')

rep('''  if (el.dataset.act === 'close') closeSheet();
  else if (el.dataset.act === 'rename') { showNameModal(); }''',
'''  if (el.dataset.act === 'close') closeSheet();
  else if (el.dataset.act === 'summon-clear') { state.lastPull = []; renderSheet(); try { sheetBody.scrollTop = 0; } catch (err) {} }   /* v5.6.12: 결과 닫기 → 상단 1회/10회 소환 줄 복귀 */
  else if (el.dataset.act === 'rename') { showNameModal(); }''', 1, 'summon:clear-handler')

# ═════════════════════ 7. 미니 상태창 — 스탯 아이콘만 / 터치 장비창 / 세로 1열 ═════════════════════
rep('''    const stHtml = '<span class="st" data-tip="전투력 — 종합 전투력"><i class="jiu-si" style="--i:6"></i>전투력 <b>' + (c.combatPower || 0).toLocaleString('en-US') + '</b></span>' +
      '<span class="st" data-tip="공격력 (칼)"><i class="jiu-si" style="--i:7"></i>공 <b>' + (c.atk || 0) + '</b></span>' +
      '<span class="st" data-tip="방어력 / -AC (투구)"><i class="jiu-si" style="--i:8"></i>방 <b>' + ac + '</b></span>' +
      '<span class="st" data-tip="마법방어 MR (마법사 모자)"><i class="jiu-si" style="--i:10"></i>마방 <b>' + mrV + '</b></span>';''',
'''    /* v5.6.12 (#63343): 한글 라벨 제거 — 선명한 전용 아이콘 + 굵은 숫자만 확대 */
    const stHtml = '<span class="st" data-tip="전투력 — 종합 전투력"><i class="jiu-si" style="--i:6"></i><b>' + (c.combatPower || 0).toLocaleString('en-US') + '</b></span>' +
      '<span class="st" data-tip="공격력 (칼)"><i class="jiu-si" style="--i:7"></i><b>' + (c.atk || 0) + '</b></span>' +
      '<span class="st" data-tip="방어력 / -AC (투구)"><i class="jiu-si" style="--i:8"></i><b>' + ac + '</b></span>' +
      '<span class="st" data-tip="마법방어 MR (마법사 모자)"><i class="jiu-si" style="--i:10"></i><b>' + mrV + '</b></span>';''', 1, 'ministat:icons-only')

rep('''function layoutMiniCards() {
  if (!msEls.root || !mscEls.root || mscEls.root.hidden) return;
  if (mscEls.root._left != null) { mscEls.root.style.left = ''; mscEls.root._left = null; }
  if (mscEls.root._top != null) { mscEls.root.style.top = ''; mscEls.root._top = null; }
  return;   // v5.6.10: 미니 상태창 하단(도크 바로 위) 가로 1열 — 위치는 CSS(#miniStatus / #miniStatusComp)가 전담
  try {
    const r = msEls.root.getBoundingClientRect();
    /* v5.6.2 (#57390): 낮은 가로 폰(height ≤ 480px — 폴드8 커버 가로 등)은 리더·파티원 미니 상태창을 좌우 나란히 —
       세로 점유를 카드 1장 높이로 줄여 전장을 시원하게 열고 하단 바 잘림 0 */
    if (innerHeight <= 480) {
      const top = Math.round(r.top), left = Math.round(r.right + 4);
      if (mscEls.root._top !== top) { mscEls.root.style.top = top + 'px'; mscEls.root._top = top; }
      if (mscEls.root._left !== left) { mscEls.root.style.left = left + 'px'; mscEls.root._left = left; }
      return;
    }
    if (mscEls.root._left != null) { mscEls.root.style.left = ''; mscEls.root._left = null; }
    const top = Math.round(r.bottom + 4);
    if (mscEls.root._top !== top) { mscEls.root.style.top = top + 'px'; mscEls.root._top = top; }
  } catch (e) {}
}''',
'''function layoutMiniCards() {
  if (!msEls.root || !mscEls.root || mscEls.root.hidden) return;
  /* v5.6.12 (#62423~#62448): 리더 = 좌상단(배지 아래) · 출격 동료 = 리더 상태창 바로 아래 세로 1열 */
  try {
    const r = msEls.root.getBoundingClientRect();
    const left = Math.round(r.left), top = Math.round(r.bottom + 4);
    if (mscEls.root._left !== left) { mscEls.root.style.left = left + 'px'; mscEls.root._left = left; }
    if (mscEls.root._top !== top) { mscEls.root.style.top = top + 'px'; mscEls.root._top = top; }
  } catch (e) {}
}
/* v5.6.12 (#62440 · #62448): 미니 상태창 탭 → 해당 캐릭터 장비창 즉시 오픈 */
function openMiniGearWheel(isComp) {
  try {
    const u = isComp ? (partyUnits.length > 1 ? partyUnits[1] : null) : karinaUnit;
    if (!u || !u.comp) return false;
    state.bagWearer = u.comp.id;
    openGearWheel();
    return true;
  } catch (e) { return false; }
}
try {
  if (msEls.root) msEls.root.addEventListener('click', (e) => {
    if (e.target && e.target.closest && (e.target.closest('.ms-fold') || e.target.closest('[data-tip]'))) return;
    openMiniGearWheel(false);
  });
  if (mscEls.root) mscEls.root.addEventListener('click', (e) => {
    if (e.target && e.target.closest && (e.target.closest('.ms-fold') || e.target.closest('[data-tip]'))) return;
    openMiniGearWheel(true);
  });
} catch (e) {}''', 1, 'ministat:layout+tap')

# ═════════════════════ 8. c.mpMax 레벨 배율 lm 누락 수정 ═════════════════════
rep("  c.mpMax = Math.max(1, Math.round((G.mp + wis * 0.5 + int * 0.3) * (m.mpMul || 1)) + (c.doppel ? 4 : 0) + (m.mpAdd || 0) + (eq.mp || 0) + cbMp);",
    "  c.mpMax = Math.max(1, Math.round((G.mp + wis * 0.5 + int * 0.3) * (m.mpMul || 1) * lm) + (c.doppel ? 4 : 0) + (m.mpAdd || 0) + (eq.mp || 0) + cbMp);   // v5.6.12 (#62680): MP 레벨 배율 lm 누락 수정", 1, 'mp:lm')

# ═════════════════════ CSS append (before </style>) ═════════════════════
CSS_ADD = r'''
/* ═════════════ v5.6.12 — 미니 상태창 좌상단 복원(리더) · 출격 동료 세로 1열 · 스탯 아이콘 확대 · EXP 바 가독성 · 소환 결과 닫기 ═════════════ */
#miniStatus{left:calc(env(safe-area-inset-left,0px) + 8px);right:auto;top:calc(env(safe-area-inset-top,0px) + 34px);bottom:auto;cursor:pointer}
#miniStatusComp{left:calc(env(safe-area-inset-left,0px) + 8px);right:auto;top:auto;bottom:auto;cursor:pointer}
.mini-status .ms-statline{gap:6px;font-size:11px;overflow:visible;justify-content:flex-start;letter-spacing:0}
.mini-status .ms-statline .st{gap:3px}
.mini-status .ms-statline .jiu-si{width:16px;height:16px;flex:0 0 auto;background-size:182.86px 198.86px;background-position:calc(var(--i,0) * -16px) -182.86px;filter:drop-shadow(0 1px 2px rgba(0,0,0,.95))}
.mini-status .ms-statline b{font-size:12px;font-weight:900;color:#fff3d0;letter-spacing:-.01em}
.mini-status .ms-track.exp{height:13px;border-radius:3px;overflow:hidden}
.mini-status .ms-track.exp .ms-val{font-size:9.5px;line-height:1;color:#fff;text-shadow:0 1px 2px #000,0 0 3px #000;font-weight:900;letter-spacing:.01em;padding:0 3px}
.summon-clear-btn{padding:8px 14px;font-size:12.5px;min-height:36px}
@media (max-height:480px){
  #miniStatus{left:calc(env(safe-area-inset-left,0px) + 6px);right:auto;top:calc(env(safe-area-inset-top,0px) + 30px);bottom:auto}
  #miniStatusComp{left:calc(env(safe-area-inset-left,0px) + 6px);right:auto;top:auto;bottom:auto}
  .mini-status .ms-statline{gap:4px;font-size:9px}
  .mini-status .ms-statline .jiu-si{width:12px;height:12px;background-size:137.14px 149.14px;background-position:calc(var(--i,0) * -12px) -137.14px}
  .mini-status .ms-statline b{font-size:10px}
  .mini-status .ms-track.exp{height:10px}
  .mini-status .ms-track.exp .ms-val{font-size:8px}
  .summon-clear-btn{padding:5px 10px;font-size:11px;min-height:34px}
}
'''
rep('</style>', CSS_ADD + '</style>', 1, 'css:append')

# ═════════════════════ 1. SAFE ZONE 구조 + 보조 함수 ═════════════════════
rep("const ISLAND_SPAWN_PIER_UV = [0.5856, 0.8175];   // v5.6.10: 완전체 ① 남쪽 나룻배 부두 판자 중앙 — 여유 반경 0.66wu 실측 보행 좌표",
'''const ISLAND_SPAWN_PIER_UV = [0.5856, 0.8175];   // v5.6.10: 완전체 ① 남쪽 나룻배 부두 판자 중앙 — 여유 반경 0.66wu 실측 보행 좌표
/* ═════════════ v5.6.12 — 마을 전체 안전구역(SAFE ZONE) (#62821 · #63361 · #63366 · #63371) ═════════════
   · ① 태초 마을 = ① 태초의 섬 남부 마을 섬 전체(우물 광장 · 잡화 상점 · 대장장이 · 여관 · 나룻배 부두 · 모래사장) — walkable 실측 윤곽 폴리곤
   · ③ 백은 마을 = ③ 백은의 성채 성벽 안 광장 · 시장 · 대장간 전체
   · 추후 ④ 요정의 안개숲 초소 등 마을이 추가되면 TOWN_SAFE_ZONES[mapKey] 배열에 항목만 추가하면 되는 확장 구조
   · 효과: 몬스터 스폰 0 · 외부 몹 침입 하드 차단(경계선 반발 + 타겟 해제) · 아군 전투 타겟팅 해제 · 평화 회복 */
const TOWN_SAFE_ZONES = {
  island: [
    { id: 'taecho_town', map: 'island', name: '① 태초 마을', poly: [[0.2127,0.7879],[0.2443,0.8369],[0.2403,0.9026],[0.2999,0.9452],[0.3470,0.9531],[0.4071,0.9185],[0.4501,0.9423],[0.5852,0.9228],[0.6088,0.9769],[0.6388,0.9697],[0.6303,0.9185],[0.6956,0.9322],[0.7082,0.8975],[0.7845,0.8709],[0.8145,0.8081],[0.7301,0.6645],[0.3036,0.6645],[0.2971,0.6861],[0.2545,0.6645],[0.2285,0.7489],[0.2313,0.7915]] }
  ],
  silver_citadel: [
    { id: 'silver_town', map: 'silver_citadel', name: '③ 백은 마을', poly: [[0.145,0.220],[0.455,0.220],[0.455,0.690],[0.145,0.690]] }
  ]
};
function townSafeZoneAtUV(mapKey, u, v) {
  const list = TOWN_SAFE_ZONES[mapKey]; if (!list || !list.length) return null;
  for (let k = 0; k < list.length; k++) {
    const z = list[k], p = z.poly; let inside = false;
    for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
      const xi = p[i][0], yi = p[i][1], xj = p[j][0], yj = p[j][1];
      if (((yi > v) !== (yj > v)) && (u < (xj - xi) * (v - yi) / (yj - yi) + xi)) inside = !inside;
    }
    if (inside) return z;
  }
  return null;
}
function safeZoneAtWorld(x, z) {
  const mk = state.map; const list = TOWN_SAFE_ZONES[mk]; if (!list || !list.length) return null;
  const v = bgVFromZ(z); if (v == null) return null;
  return townSafeZoneAtUV(mk, worldToBgU(x), v);
}
function isAllySafe(u) { return !!(u && safeZoneAtWorld(u.x, u.z)); }
/* 마을 안전구역에 들어온 몬스터를 바깥쪽 «보행 가능한» 지점으로 즉시 반발 — 이동/추격/노크백 침입 하드 차단 */
function safeZoneEjectEnemy(e) {
  if (!e) return false;
  const z = safeZoneAtWorld(e.x, e.z); if (!z) return false;
  e.target = null; e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.provoked = false; e.atkT = Math.max(e.atkT || 0, 0.7);
  if (e.attackT >= 0) { e.attackT = -1; if (e.slash) e.slash.visible = false; }
  state.safeZoneEject = (state.safeZoneEject || 0) + 1;
  const v0 = bgVFromZ(e.z), u0 = worldToBgU(e.x); if (v0 == null) return false;
  let best = null, bestN = 1e9, bestU = null, bestV = null;
  for (let k = 0; k < 24; k++) {
    const a = (k / 24) * Math.PI * 2;
    const du = Math.cos(a) * 5 / 1344, dv = Math.sin(a) * 5 / 756;   // master px 5 단위
    for (let n = 1; n < 180; n++) {
      const uu = u0 + du * n, vv = v0 + dv * n;
      if (uu < 0.01 || uu > 0.99 || vv < 0.01 || vv > 0.99) break;
      if (townSafeZoneAtUV(state.map, uu, vv)) continue;
      // 첫 바깥 지점 — 2걸음 더 여유를 두고 보행·비충돌 확인
      const uu2 = u0 + du * (n + 2), vv2 = v0 + dv * (n + 2);
      if (uu2 > 0.005 && uu2 < 0.995 && vv2 > 0.005 && vv2 < 0.995 && !townSafeZoneAtUV(state.map, uu2, vv2) && islandMaskValueAtUV(uu2, vv2) === 1) {
        const wx = worldXFromBgU(uu2), wz = zFromBgV(vv2);
        if (wz != null && !collidesAt(wx, wz, 0.16) && n < bestN) { bestN = n; best = { x: wx, z: wz }; bestU = uu2; bestV = vv2; }
      }
      break;
    }
  }
  if (!best) {
    // 폴백 — 안전구역 중심 반대 방향으로 강제 이동
    let cx = 0, cy = 0; for (const p of z.poly) { cx += p[0]; cy += p[1]; } cx /= z.poly.length; cy /= z.poly.length;
    const dxx = u0 - cx, dyy = (v0 - cy) * 756 / 1344, dl = Math.hypot(dxx, dyy) || 1;
    const uu = clamp(u0 + dxx / dl * 0.08, 0.01, 0.99), vv = clamp(v0 + dyy / dl * 0.08 * 756 / 1344, 0.01, 0.99);
    const wz = zFromBgV(vv); best = { x: worldXFromBgU(uu), z: wz == null ? e.z : wz };
  }
  e.x = best.x; e.z = best.z; e.homeX = best.x; e.homeZ = best.z; e.wtX = null; e.wtZ = null;
  e.outsideAt = performance.now();
  return true;
}
/* 고아 이름표(제거된 유닛의 잔여 DOM) 정리 */
function purgeGhostPlates() {
  const pe = (typeof platesEl !== 'undefined' && platesEl) ? platesEl : null; if (!pe) return 0;
  const allowed = new Set();
  for (const u of partyUnits) if (u) allowed.add(u);
  for (const u of (state.summonUnits || [])) if (u) allowed.add(u);
  for (const e of enemies) if (e && !e.dying && !e._removed) allowed.add(e);
  try { if (typeof townNpcs !== 'undefined' && townNpcs) for (const a of townNpcs) if (a) allowed.add(a); } catch (e) {}
  let n = 0;
  for (const el of Array.from(pe.querySelectorAll('.plate'))) {
    if (el.classList.contains('npc')) continue;
    const u = el._plateUnit || null;
    const ok = u && allowed.has(u) && !u._removed && !u.dying;
    if (!ok) { try { el.remove(); } catch (e) {} n++; if (u && u.plateEl === el) u.plateEl = null; }
  }
  return n;
}''', 1, 'safezone:struct')

# 1-b. ISLAND_ZONES.pier 앵커 이동 (마을 경계 밖 북쪽 다리 앞)
rep("  { id: 'pier',       name: '부두 초원',   short: '부두 초원',   lvMin: 1,  lvMax: 3,  anchors: [[0.5856, 0.8175], [0.5900, 0.8783], [0.5231, 0.8558], [0.6741, 0.8439]], spawn: [0.5856, 0.8175],",
    "  /* v5.6.12 (#62821·#63361·#63371): ① 태초 마을 전체 = 안전구역 → 부두 초원(Lv.1~3) 앵커를 마을 밖 북쪽 다리(석조 대교) 앞·교두보로 이동 */\n  { id: 'pier',       name: '부두 초원',   short: '부두 초원',   lvMin: 1,  lvMax: 3,  anchors: [[0.4688, 0.6550], [0.4688, 0.6120], [0.4300, 0.5780], [0.5050, 0.5800]], spawn: [0.4688, 0.6500],", 1, 'safezone:pier-anchors')

# 1-c. ③ 백은 성채 cit_square · cit_market 앵커를 성벽 밖으로 이동
rep("  { id: 'cit_square',  idx: '③-2', name: '분수 광장', short: '분수 광장', lvMin: 16, lvMax: 22,\n    anchors: [[0.322, 0.512], [0.390, 0.560], [0.322, 0.400], [0.322, 0.660]], spawn: [0.322, 0.512],",
    "  /* v5.6.12: ③ 백은 마을(성벽 안) = 안전구역 → 분수 광장(③-2) 앵커는 성벽 밖 남문 앞·서쪽·북문 밖으로 이동 */\n  { id: 'cit_square',  idx: '③-2', name: '분수 광장', short: '분수 광장', lvMin: 16, lvMax: 22,\n    anchors: [[0.330, 0.740], [0.095, 0.480], [0.310, 0.185], [0.220, 0.150]], spawn: [0.330, 0.740],", 1, 'safezone:cit-square')
rep("  { id: 'cit_market',  idx: '③-3', name: '시장 상점가', short: '시장 상점가', lvMin: 22, lvMax: 28,\n    anchors: [[0.410, 0.470], [0.470, 0.560], [0.500, 0.420], [0.245, 0.700]], spawn: [0.410, 0.470],",
    "  /* v5.6.12: 시장 상점가(③-3) 앵커는 성벽 밖 동쪽·동남쪽 길목으로 이동 */\n  { id: 'cit_market',  idx: '③-3', name: '시장 상점가', short: '시장 상점가', lvMin: 22, lvMax: 28,\n    anchors: [[0.520, 0.470], [0.480, 0.360], [0.500, 0.700]], spawn: [0.520, 0.470],", 1, 'safezone:cit-market')

# 1-d. campPointOk — 안전구역 캠프 금지
rep("  if (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') {\n    if (!ISLAND_MASK_ROWS) return true;   // 마스크 로드 전엔 사각형 경계 폴백(그래도 collidesAt 검사)",
    "  if (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') {\n    if (safeZoneAtWorld(x, z)) return false;   // v5.6.12: 마을 안전구역 안 캠프·스폰 0\n    if (!ISLAND_MASK_ROWS) return true;   // 마스크 로드 전엔 사각형 경계 폴백(그래도 collidesAt 검사)", 1, 'safezone:campPointOk')

# 1-e. buildZoneSpawnPlan nav 후보 — 안전구역 제외
rep("        if (islandInDeckPoly(worldToBgU(cp.x), bgVFromZ(cp.z) || 0)) continue;\n        if (collidesAt(cp.x, cp.z, 0.24)) continue;\n        cands.push({ x: +cp.x.toFixed(3), z: +cp.z.toFixed(3) });",
    "        if (islandInDeckPoly(worldToBgU(cp.x), bgVFromZ(cp.z) || 0)) continue;\n        if (safeZoneAtWorld(cp.x, cp.z)) continue;   // v5.6.12: 마을 안전구역 안 스폰 후보 0\n        if (collidesAt(cp.x, cp.z, 0.24)) continue;\n        cands.push({ x: +cp.x.toFixed(3), z: +cp.z.toFixed(3) });", 1, 'safezone:plan-cand')

# 1-f. initZoneSpawn 앰비언트 캠프 — 안전구역 제외
rep("          if (islandMaskBlocked(px, pz, 0.22) || collidesAt(px, pz, 0.22)) continue;\n          if (portalPos && Math.hypot(px - portalPos.x, pz - portalPos.z) < 1.9) continue;",
    "          if (islandMaskBlocked(px, pz, 0.22) || collidesAt(px, pz, 0.22)) continue;\n          if (safeZoneAtWorld(px, pz)) continue;   // v5.6.12: 마을 안전구역 안 앰비언트 캠프 0\n          if (portalPos && Math.hypot(px - portalPos.x, pz - portalPos.z) < 1.9) continue;", 1, 'safezone:ambient1')
rep("            if (islandMaskBlocked(sx, sz, 0.16) || collidesAt(sx, sz, 0.16)) continue;\n            spawner.slots.push({ camp: -1 - c, x: sx, z: sz, zone: null, aliveEnemy: null, respawnT: 0.15 + added * 0.12 + Math.random() * 0.2, waitN: 0, kind: null, near: true });",
    "            if (islandMaskBlocked(sx, sz, 0.16) || collidesAt(sx, sz, 0.16)) continue;\n            if (safeZoneAtWorld(sx, sz)) continue;   // v5.6.12: 마을 안전구역 안 앰비언트 슬롯 0\n            spawner.slots.push({ camp: -1 - c, x: sx, z: sz, zone: null, aliveEnemy: null, respawnT: 0.15 + added * 0.12 + Math.random() * 0.2, waitN: 0, kind: null, near: true });", 1, 'safezone:ambient2')

# 1-g. spawnEnemy 하드 가드 — 마을 안 스폰 0 (보스 제외)
rep("  if (collidesAt(x, z, 0.16)) { const fp = freePoint(x, z, 0.16); x = fp.x; z = fp.z; }\n  /* v4.7/v4.8 구역 레벨 밴드:",
    "  if (collidesAt(x, z, 0.16)) { const fp = freePoint(x, z, 0.16); x = fp.x; z = fp.z; }\n  if (!E.boss && safeZoneAtWorld(x, z)) return null;   // v5.6.12: 마을 안전구역 몬스터 스폰 0 (하드 가드)\n  /* v4.7/v4.8 구역 레벨 밴드:", 1, 'safezone:spawn-guard')

# 1-h. updateEnemyBattle — 안전구역 침입 반발 + 안전구역 안 타겟 추격 차단
rep('''  if (e.kbHold > 0) { e.kbHold -= dt; e.moving = false; e.walkSpeed = 0; e.curSpd = 0; return; }
  const E = e.enemyDef;
  let tgt;
  if (E.passive && !e.provoked) tgt = null;   // v5.0 비선공(슬라임·고블린·코볼트 계열): 먼저 때려야 반격 — 선공(독고블린·홉고블린·정예·보스·언데드)은 근처에 오면 먼저 덤빔
  else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4) ? e.target : nearestAlly(e, E.aggro);
  if (KS && ksState) {
    const _forced = KS.pickEnemySkillTarget(ksState, { allies: ksAllies(), defaultTarget: null, now: Date.now() });
    if (_forced) tgt = _forced;   // v5.6.2: 봉인 중 검성 강제 어그로 — 적 스킬 타겟 고정 + 스킬 흡수
  }
  e.target = tgt;''',
'''  if (e.kbHold > 0) { e.kbHold -= dt; e.moving = false; e.walkSpeed = 0; e.curSpd = 0; return; }
  const E = e.enemyDef;
  if (safeZoneAtWorld(e.x, e.z)) { safeZoneEjectEnemy(e); return; }   // v5.6.12: 마을 안전구역 침입 몹 즉시 반발 + 타겟 해제
  let tgt;
  if (E.passive && !e.provoked) tgt = null;   // v5.0 비선공(슬라임·고블린·코볼트 계열): 먼저 때려야 반격 — 선공(독고블린·홉고블린·정예·보스·언데드)은 근처에 오면 먼저 덤빔
  else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4) ? e.target : nearestAlly(e, E.aggro);
  if (KS && ksState) {
    const _forced = KS.pickEnemySkillTarget(ksState, { allies: ksAllies(), defaultTarget: null, now: Date.now() });
    if (_forced) tgt = _forced;   // v5.6.2: 봉인 중 검성 강제 어그로 — 적 스킬 타겟 고정 + 스킬 흡수
  }
  if (tgt && safeZoneAtWorld(tgt.x, tgt.z)) tgt = null;   // v5.6.12: 마을 안전구역 안 아군은 타겟 불가 (평화)
  e.target = tgt;''', 1, 'safezone:enemy-ai')

# 1-i. nearestEnemy / nearestAlly — 안전구역 평화
rep('''function nearestEnemy(u, maxDist) {
  let best = null, bd = maxDist * maxDist;''',
'''function nearestEnemy(u, maxDist) {
  if (isAllySafe(u)) return null;   // v5.6.12: 마을 안전구역 안 아군은 전투 타겟팅 해제 (평화 · 쇼핑/대화)
  let best = null, bd = maxDist * maxDist;''', 1, 'safezone:nearestEnemy')
rep('''  if (KS && ksState) {
    const _forced = KS.pickEnemySkillTarget(ksState, { allies: _al, defaultTarget: null, now: Date.now() });
    if (_forced) return _forced;
  }
  for (const u of _al) {
    if (!u.alive) continue;
    const dx = u.x - e.x, dz = u.z - e.z, d2 = dx * dx + dz * dz;
    if (d2 < bd) { bd = d2; best = u; }
  }
  return best;
}''',
'''  if (KS && ksState) {
    const _forced = KS.pickEnemySkillTarget(ksState, { allies: _al, defaultTarget: null, now: Date.now() });
    if (_forced && !safeZoneAtWorld(_forced.x, _forced.z)) return _forced;
  }
  for (const u of _al) {
    if (!u.alive) continue;
    if (safeZoneAtWorld(u.x, u.z)) continue;   // v5.6.12: 마을 안전구역 안 아군은 몬스터 어그로 0
    const dx = u.x - e.x, dz = u.z - e.z, d2 = dx * dx + dz * dz;
    if (d2 < bd) { bd = d2; best = u; }
  }
  return best;
}''', 1, 'safezone:nearestAlly')

# 1-j. updateLeaderBattle — 안전구역 안 평화 정지
rep('''  state.manualT = Math.max(0, state.manualT - dt);
  if (!save.auto) { u.moving = false; u.walkSpeed = 0; return; }
  u.atkT -= dt; u.skillCd -= dt;
  const prevTgt = u.target;''',
'''  state.manualT = Math.max(0, state.manualT - dt);
  if (safeZoneAtWorld(u.x, u.z)) {   // v5.6.12: 마을 안전구역 — 타겟 해제 · 자동 공격 정지 · 평화 (수동 이동은 위에서 처리)
    u.target = null; if (u.attackT >= 0) { u.attackT = -1; u.slash.visible = false; }
    u.moving = false; u.walkSpeed = 0; u.curSpd = 0; state.autoPatrol = null; return;
  }
  if (!save.auto) { u.moving = false; u.walkSpeed = 0; return; }
  u.atkT -= dt; u.skillCd -= dt;
  const prevTgt = u.target;''', 1, 'safezone:leader-peace')

# 1-k. updateCompanionBattle — 안전구역 타겟 필터
rep("    if (!tgt) tgt = personaPickTarget(u, c, L);\n    const prevTgt = u.target;\n    u.target = tgt;",
    "    if (!tgt) tgt = personaPickTarget(u, c, L);\n    if (tgt && (safeZoneAtWorld(u.x, u.z) || safeZoneAtWorld(L.x, L.z) || safeZoneAtWorld(tgt.x, tgt.z))) tgt = null;   // v5.6.12: 마을 안전구역 평화\n    const prevTgt = u.target;\n    u.target = tgt;", 1, 'safezone:comp-peace')

# 1-l. personaPickTarget — 안전구역 평화
rep('''function personaPickTarget(u, c, L) {
  const pers = traitPersona(c);
  let best = null, bd = 1e18;
  for (const e of enemies) {
    if (!e || e.dying || e.hp <= 0) continue;''',
'''function personaPickTarget(u, c, L) {
  if (safeZoneAtWorld(u.x, u.z) || (L && safeZoneAtWorld(L.x, L.z))) return null;   // v5.6.12: 마을 안전구역 평화
  const pers = traitPersona(c);
  let best = null, bd = 1e18;
  for (const e of enemies) {
    if (!e || e.dying || e.hp <= 0) continue;
    if (safeZoneAtWorld(e.x, e.z)) continue;''', 1, 'safezone:persona')

# 1-m. ccEnemyList — 안전구역 몹 제외
rep("  for (const e of enemies) {\n    if (!e || e.dying || e.hp <= 0) continue;\n    if (!e._ccUid) { state.ccUidSeq = (state.ccUidSeq || 0) + 1; e._ccUid = 'e' + state.ccUidSeq; }",
    "  for (const e of enemies) {\n    if (!e || e.dying || e.hp <= 0) continue;\n    if (safeZoneAtWorld(e.x, e.z)) continue;   // v5.6.12: 마을 안전구역 몹은 지휘 타겟 목록에서 제외\n    if (!e._ccUid) { state.ccUidSeq = (state.ccUidSeq || 0) + 1; e._ccUid = 'e' + state.ccUidSeq; }", 1, 'safezone:ccEnemyList')

# 1-n. 소환수 추격 타겟 — 안전구역 평화
rep("    u.target = tgt;\n    if (tgt) {\n      const d = Math.hypot(tgt.x - u.x, tgt.z - u.z), rng = KARINA_SUMMON.range * 0.9;",
    "    if (tgt && (safeZoneAtWorld(u.x, u.z) || safeZoneAtWorld(tgt.x, tgt.z) || (karinaUnit && safeZoneAtWorld(karinaUnit.x, karinaUnit.z)))) { tgt = null; }   // v5.6.12: 마을 안전구역 평화\n    u.target = tgt;\n    if (tgt) {\n      const d = Math.hypot(tgt.x - u.x, tgt.z - u.z), rng = KARINA_SUMMON.range * 0.9;", 1, 'safezone:summon')

# 1-o. 세이렌 그림자 분신 — 안전구역 평화
rep("      const e = sh.target && !sh.target.dying && sh.target.hp > 0 ? sh.target : null;\n      if (e) {",
    "      let e = sh.target && !sh.target.dying && sh.target.hp > 0 ? sh.target : null;\n      if (e && (safeZoneAtWorld(sh.x, sh.z) || safeZoneAtWorld(e.x, e.z) || safeZoneAtWorld(L.x, L.z))) { e = null; sh.target = null; }   // v5.6.12: 마을 안전구역 평화\n      if (e) {", 1, 'safezone:shadow')

# 1-p. dealAllyHit / damageAlly — 안전구역 안 피해 0
rep("function dealAllyHit(u, e, isSkill, dmgScale) {\n  if (e && e.enemyDef && e.enemyDef.boss && !e._csFirstHitAt) e._csFirstHitAt = Date.now();",
    "function dealAllyHit(u, e, isSkill, dmgScale) {\n  if (u && e && (safeZoneAtWorld(u.x, u.z) || safeZoneAtWorld(e.x, e.z))) return;   // v5.6.12: 마을 안전구역 안 전투 피해 0 (평화)\n  if (e && e.enemyDef && e.enemyDef.boss && !e._csFirstHitAt) e._csFirstHitAt = Date.now();", 1, 'safezone:dealAllyHit')
rep("function damageAlly(u, raw) {\n  if (u && u.isShadow) {",
    "function damageAlly(u, raw) {\n  if (u && u.x != null && safeZoneAtWorld(u.x, u.z)) return;   // v5.6.12: 마을 안전구역 안 아군 피해 0 (평화)\n  if (u && u.isShadow) {", 1, 'safezone:damageAlly')

# ═════════════════════ 3. 잔상(고스트) 즉시 제거 ═════════════════════
# 3-a. updateXray — 죽은 아군·사망 몹 X-ray 즉시 dispose
rep('''function updateXray(u, occ, lite) {
  if (!u || u.dying) return;
  const target = clamp(occ, 0, 1);''',
'''function updateXray(u, occ, lite) {
  if (!u || u.dying || u.alive === false) { if (u && u.xray) disposeXray(u); return; }   // v5.6.12 (#63351): 사망 유닛 X-ray 즉시 dispose
  const target = clamp(occ, 0, 1);''', 1, 'ghost:xray')

# 3-b. killEnemy — 이름표 즉시 숨김 + X-ray 즉시 dispose + 타겟 fx 정리
rep('''  e.dying = true; e.dieT = 0; e.hp = 0; e.moving = false; e.target = null;
  if (killer && killer.comp) { try { sayBubble(killer, 'kill'); } catch (e2) {} }
  if (e.plateEl) e.plateEl.style.opacity = '0';''',
'''  e.dying = true; e.dieT = 0; e.hp = 0; e.moving = false; e.target = null; e.deadAt = Date.now();
  if (killer && killer.comp) { try { sayBubble(killer, 'kill'); } catch (e2) {} }
  if (e.plateEl) { e.plateEl.style.opacity = '0'; e.plateEl.style.display = 'none'; }   // v5.6.12 (#63351): 이름표 즉시 제거
  try { if (typeof disposeXray === 'function') disposeXray(e); } catch (err) {}   // v5.6.12: 반투명 파란 X-ray 잔상 즉시 dispose
  try { if (typeof __tgtFx !== 'undefined' && __tgtFx && __tgtFx.enemy === e && typeof clearTargetFx === 'function') clearTargetFx(); } catch (err) {}''', 1, 'ghost:killEnemy')

# 3-c. 사망 연출 1.0초 + 끝나면 완전 정리
rep('''  if (e.dying) {
    e.dieT += dt;
    const p = Math.min(1, e.dieT / 0.5);
    e.inner.scale.setScalar(uBase(e) * (1 - 0.5 * p));
    e.inner.rotation.x = p * 1.15;
    e.root.position.y = -0.12 * p;
    if (p >= 1) removeEnemy(e);
    return;
  }''',
'''  if (e.dying) {
    e.dieT += dt;
    const DIE_SEC = 1.0;   // v5.6.12 (#63351): 사망 연출 1.0초(0.8~1.2초) → 종료 즉시 메시·오라·그림자·이름표 완전 제거
    const p = Math.min(1, e.dieT / DIE_SEC);
    const ez = Math.max(0, Math.min(1, (p - 0.55) / 0.45));
    e.inner.scale.setScalar(uBase(e) * (1 - 0.55 * p) * (1 - 0.20 * ez));
    e.inner.rotation.x = p * 1.22;
    e.root.position.y = -0.14 * p;
    try { if (e.aura) e.aura.visible = p < 0.35; if (e.aura2) e.aura2.visible = p < 0.35; if (e.bossHalo) e.bossHalo.visible = p < 0.35; } catch (err) {}
    if (p >= 1) { if (!e._ghostRemoved) { e._ghostRemoved = true; removeEnemy(e); } }
    return;
  }''', 1, 'ghost:dieAnim')

# 3-d. removeEnemy — 완전 정리 + 중복 호출 안전
rep('''function removeEnemy(e) {
  const i = enemies.indexOf(e);
  if (i >= 0) enemies.splice(i, 1);
  if (e.kitbash && e.kitbash.dispose) { try { e.kitbash.dispose(); } catch (err) {} e.kitbash = null; }   // v5.2: 키트배시 파츠 정리''',
'''function removeEnemy(e) {
  if (!e || e._removed) return;
  e._removed = true; e._ghostRemoved = true;
  const i = enemies.indexOf(e);
  if (i >= 0) enemies.splice(i, 1);
  try { if (e.slotIdx != null && e.slotIdx >= 0 && spawner.slots[e.slotIdx] && spawner.slots[e.slotIdx].aliveEnemy === e) spawner.slots[e.slotIdx].aliveEnemy = null; } catch (err) {}
  try { if (e.plateEl) { e.plateEl.style.opacity = '0'; e.plateEl.style.display = 'none'; } } catch (err) {}
  if (e.kitbash && e.kitbash.dispose) { try { e.kitbash.dispose(); } catch (err) {} e.kitbash = null; }   // v5.2: 키트배시 파츠 정리''', 1, 'ghost:removeEnemy-head')

rep('''  if (e.bossHalo) { if (e.inner) e.inner.remove(e.bossHalo); const ud = e.bossHalo.userData; if (ud) { ud.m1.dispose(); ud.m2.dispose(); } e.bossHalo = null; }
  if (e.fx) { e.root.remove(e.fx.group); e.fx.m1.dispose(); e.fx.m2.dispose(); e.fx = null; }
}''',
'''  if (e.bossHalo) { if (e.inner) e.inner.remove(e.bossHalo); const ud = e.bossHalo.userData; if (ud) { ud.m1.dispose(); ud.m2.dispose(); } e.bossHalo = null; }
  if (e.fx) { e.root.remove(e.fx.group); e.fx.m1.dispose(); e.fx.m2.dispose(); e.fx = null; }
  try { e.root.visible = false; } catch (err) {}
  state.ghostCleanups = (state.ghostCleanups || 0) + 1;
}''', 1, 'ghost:removeEnemy-tail')

# 3-e. removeAllyUnit — _removed 표시
rep('''function removeAllyUnit(u) {
  if (!u || u === karinaUnit) return;
  if (typeof disposeXray === 'function') disposeXray(u);   // v5.2: X-ray 오버레이 정리''',
'''function removeAllyUnit(u) {
  if (!u || u === karinaUnit || u._removed) return;
  u._removed = true;
  if (typeof disposeXray === 'function') disposeXray(u);   // v5.2: X-ray 오버레이 정리
  if (u.aura) u.aura.visible = false; if (u.seirenAura) u.seirenAura.visible = false; if (u.swordAura) u.swordAura.visible = false;''', 1, 'ghost:removeAlly-head')

# 3-f. applyMap — 맵 전환 즉시 잔여물 0 클린업
rep('''  for (const e of enemies.slice()) removeEnemy(e);
  resetFieldSpawner();
  state.bossRespawnT = 0;''',
'''  for (const e of enemies.slice()) removeEnemy(e);
  /* v5.6.12 (#63351): 맵 전환 즉시 잔여물 0 클린업 — 분신 · 소환수 · 타겟 FX · 고아 이름표 */
  try { if (typeof shadowState !== 'undefined' && shadowState) { if (shadowState.perm) { removeSeirenShadow(shadowState.perm); shadowState.perm = null; } for (const sh of (shadowState.temp || []).slice()) removeSeirenShadow(sh); shadowState.temp.length = 0; shadowState.respawnT = 0; } } catch (e) {}
  try { for (const su of (state.summonUnits || []).slice()) removeSummonUnit(su); } catch (e) {}
  try { if (typeof clearTargetFx === 'function') clearTargetFx(); } catch (e) {}
  try { for (const u of partyUnits) { if (u && u.xray) disposeXray(u); } } catch (e) {}
  try { purgeGhostPlates(); } catch (e) {}
  state.zoneGhostCleanups = (state.zoneGhostCleanups || 0) + 1;
  resetFieldSpawner();
  state.bossRespawnT = 0;''', 1, 'ghost:applyMap')

# 3-g. rebuildParty — 편성 해제/전환 즉시 클린업
rep('''function rebuildParty() {
  if (!karinaUnit) return;
  for (const u of partyUnits.slice(1)) removeAllyUnit(u);
  partyUnits = [karinaUnit];''',
'''function rebuildParty() {
  if (!karinaUnit) return;
  for (const u of partyUnits.slice(1)) removeAllyUnit(u);
  partyUnits = [karinaUnit];
  /* v5.6.12 (#63351): 편성 해제·재편성 직후 잔여물 0 — 남은 동료 X-ray/고아 이름표 정리 */
  try { for (const u of partyUnits) { if (u && u !== karinaUnit && u.comp && mainPartyIds().indexOf(u.comp.id) < 0) removeAllyUnit(u); } } catch (e) {}
  try { if (typeof purgeGhostPlates === 'function') purgeGhostPlates(); } catch (e) {}
  state.partyGhostCleanups = (state.partyGhostCleanups || 0) + 1;''', 1, 'ghost:rebuildParty')

# 3-h. updateBattle — 사망 연출 종료 스윕 + 주기적 고아 이름표 정리
rep('''      updateEnemyBattle(e, dt, t);
    }
  }
  updateShades(dt);''',
'''      updateEnemyBattle(e, dt, t);
    }
  }
  /* v5.6.12 (#63351): 잔상(고스트) 스윕 — 사망 연출 종료 적 · 죽은 아군 X-ray 즉시 정리 */
  try {
    for (let i = enemies.length - 1; i >= 0; i--) { const e = enemies[i]; if (e && e.dying && e.dieT >= 1.15) { if (!e._ghostRemoved) e._ghostRemoved = true; removeEnemy(e); } }
    for (const u of partyUnits) { if (u && u.xray && (u.dying || u.alive === false)) disposeXray(u); }
    state._ghostSweepT = (state._ghostSweepT || 0) + dt;
    if (state._ghostSweepT >= 0.5) { state._ghostSweepT = 0; purgeGhostPlates(); }
  } catch (err) {}
  updateShades(dt);''', 1, 'ghost:updateBattle-sweep')

# ═════════════════════ 11. ② 지하묘지 시작 catacomb3 + 레벨 구간 반전 ═════════════════════
rep('''const CATACOMB_ZONES = [
  { id: 'catacomb1', idx: '②-1', name: '상층 예배당 회랑', short: '예배당', row: 0, lvMin: 14, lvMax: 18,
    pool: { skeleton: 250, zombie: 240, skeleton_soldier: 230, ghoul: 180, plague_zombie: 100 } },
  { id: 'catacomb2', idx: '②-2', name: '석교 대광장', short: '대광장', row: 1, lvMin: 19, lvMax: 23,
    pool: { skeleton_soldier: 140, ghoul: 140, plague_zombie: 180, venom_ghoul: 260, skeleton_lancer: 260, cursed_knight: 20 } },
  { id: 'catacomb3', idx: '②-3', name: '6시 계단 묘역', short: '묘역', row: 2, lvMin: 24, lvMax: 34,   // v5.6.1 (#56475): Lv.29~36+ 절벽 완화 — lvMax 28→34 확장 (몹 레벨·스탯 변화 0)
    pool: { skeleton_soldier: 100, ghoul: 80, plague_zombie: 120, venom_ghoul: 220, skeleton_lancer: 300, tomb_warden: 150, cursed_knight: 20, treasure_warden: 10 } },
];''',
'''/* v5.6.12 (#62686·#62695): ② 시작 지점 = 6시 계단 묘역(②-3) · 레벨 구간 반전 ②-3 14~18 → ②-2 19~23 → ②-1 24~34 → 보스 Lv.28 */
const CATACOMB_ZONES = [
  { id: 'catacomb1', idx: '②-1', name: '상층 예배당 회랑', short: '예배당', row: 0, lvMin: 24, lvMax: 34,
    pool: { skeleton_soldier: 100, ghoul: 80, plague_zombie: 120, venom_ghoul: 220, skeleton_lancer: 300, tomb_warden: 150, cursed_knight: 20, treasure_warden: 10 } },
  { id: 'catacomb2', idx: '②-2', name: '석교 대광장', short: '대광장', row: 1, lvMin: 19, lvMax: 23,
    pool: { skeleton_soldier: 140, ghoul: 140, plague_zombie: 180, venom_ghoul: 260, skeleton_lancer: 260, cursed_knight: 20 } },
  { id: 'catacomb3', idx: '②-3', name: '6시 계단 묘역', short: '묘역', row: 2, lvMin: 14, lvMax: 18,
    pool: { skeleton: 250, zombie: 240, skeleton_soldier: 230, ghoul: 180, plague_zombie: 100 } },
];''', 1, 'catacomb:zones')

rep("    if (changed && key === 'catacomb') toast('② 잿빛 지하묘지 진입 — 상층 예배당 회랑(Lv.14~18) → 석교 대광장 → 6시 계단 묘역 → 모르가스의 왕좌', 'gold');",
    "    if (changed && key === 'catacomb') toast('② 잿빛 지하묘지 진입 — 6시 계단 묘역(Lv.14~18) → 석교 대광장 → 상층 예배당 회랑 → 모르가스의 왕좌', 'gold');", 1, 'catacomb:toast')

rep('''    } else if (key === 'catacomb') {
      /* v5.5.1 (#5468): 첫 입장 스폰 = ②-1 상층 예배당 회랑(Lv.14~18 안전 입구) — 기존 ②-3 6시 계단 묘역(Lv.24~28)에서 이동 */
      const spC = CATACOMB_ZONE_SPAWN.catacomb1;
      const x = worldXFromBgU(spC.u);
      karinaUnit.x = clamp(x, isl.xMin, isl.xMax);
      const z0 = zFromBgV(spC.v);
      karinaUnit.z = z0 == null ? catacombRow0SpawnZ() : z0;
      state.island.zRow0Max = WORLD_Z_MAX;''',
'''    } else if (key === 'catacomb') {
      /* v5.6.12 (#62686·#62695): 첫 입장 스폰 = ②-3 6시 계단 묘역(Lv.14~18) — 남쪽 계단에서 시작해 ②-2 → ②-1 → 보스문으로 걸어 올라간다 */
      const spC = CATACOMB_ZONE_SPAWN.catacomb3;
      const x = worldXFromBgU(spC.u);
      karinaUnit.x = clamp(x, isl.xMin, isl.xMax);
      const z0 = zFromBgV(spC.v);
      karinaUnit.z = z0 == null ? (spC.row === 2 ? catacombRow1MidZ() : catacombRow0SpawnZ()) : z0;
      state.island.zRow0Max = WORLD_Z_MAX;''', 1, 'catacomb:applyMap1')

rep('''  /* v5.5.1 (#5468): ② 첫 입장 스폰 = ②-1 상층 예배당 회랑(Lv.14~18 안전 입구) — bg 아핀 확정 뒤 정확 좌표로 재배치 (복원 시 제외) */
  if (key === 'catacomb' && karinaUnit && !(opts.fromPortal || opts.fromBoss) && !(opts.restoreX != null && opts.restoreZ != null)) {
    const spC = CATACOMB_ZONE_SPAWN.catacomb1;
    const cx = worldXFromBgU(spC.u);
    const z0 = zFromBgV(spC.v);
    karinaUnit.x = cx; karinaUnit.z = z0 == null ? catacombRow0SpawnZ() : z0;''',
'''  /* v5.6.12 (#62686·#62695): ② 첫 입장 스폰 = ②-3 6시 계단 묘역(Lv.14~18) — bg 아핀 확정 뒤 정확 좌표로 재배치 (복원 시 제외) */
  if (key === 'catacomb' && karinaUnit && !(opts.fromPortal || opts.fromBoss) && !(opts.restoreX != null && opts.restoreZ != null)) {
    const spC = CATACOMB_ZONE_SPAWN.catacomb3;
    const cx = worldXFromBgU(spC.u);
    const z0 = zFromBgV(spC.v);
    karinaUnit.x = cx; karinaUnit.z = z0 == null ? (spC.row === 2 ? catacombRow1MidZ() : catacombRow0SpawnZ()) : z0;''', 1, 'catacomb:applyMap2')

rep("  if (mapKey === 'catacomb') { const sp = CATACOMB_ZONE_SPAWN.catacomb1; return [sp.u, sp.v != null ? sp.v : 0.5]; }",
    "  if (mapKey === 'catacomb') { const sp = CATACOMB_ZONE_SPAWN.catacomb3; return [sp.u, sp.v != null ? sp.v : 0.5]; }", 1, 'catacomb:entranceUV')

# ═════════════════════ 9. alive UV 왜곡 0% + 바람 오버레이 파티클 ═════════════════════
a_start = src.index('const ALIVE_FS = [')
a_end = src.index('const ALIVE_SRC = {')
old_fs = src[a_start:a_end]
assert 'uBase, uMask, uFlow' in old_fs and 'dwx' in old_fs and len(old_fs) > 3000
NEW_FS = r'''const ALIVE_FS = [
'#ifdef GL_FRAGMENT_PRECISION_HIGH', 'precision highp float;', '#else', 'precision mediump float;', '#endif',
'varying vec2 vScr;',
'uniform sampler2D uBase, uMask, uFlow;',
'uniform vec2 uRes, uOff, uBg, uRef;',
'uniform float uTime, uPx;',
'const float TAU = 6.28318530718;',
'void main(){',
'  vec2 css = (vScr * uRes) / uPx;',
'  vec2 uv = (css - uOff) / uBg;',
'  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) discard;',
'  vec4 M = texture2D(uMask, uv);',
'  float aW = M.b;',
'  /* v5.6.12 (#63393·#63401): 맵 UV 일렁임 100% 제거 — 수관·잔디·건물·지붕·땅·돌벽은 discard(0px 고정), 물(mask.b)만 정확한 uv 로 다시 그리고 반짝임만 가산 */',
'  if (aW < 0.004) discard;',
'  vec4 F = texture2D(uFlow, uv);',
'  float sea_m = F.a;',
'  float wf_m = F.b;',
'  vec2 p = uv * uRef;',
'  float t = uTime;',
'  float w1 = TAU / 6.0, w4 = w1 * 4.0, w5 = w1 * 5.0, w6 = w1 * 6.0;',
'  float spark = 0.0;',
'  if (sea_m > 0.002) {',
'    float gA = pow(clamp(sin(TAU / 21.0 * (p.x * 0.80 + p.y * 0.60) - w4 * t + 0.2), 0.0, 1.0), 16.0);',
'    float gB = pow(clamp(sin(TAU / 14.0 * (-p.x * 0.45 + p.y * 0.89) - w5 * t + 2.6), 0.0, 1.0), 14.0);',
'    float gC = pow(clamp(sin(TAU / 9.0 * (p.x * 0.20 - p.y * 0.98) - w6 * t + 1.1), 0.0, 1.0), 6.0);',
'    float cl1 = smoothstep(0.30, 0.86, 0.5 + 0.5 * sin(TAU / 260.0 * (p.x * 0.9 - p.y * 0.42) - w1 * t + 1.7));',
'    float cl2 = smoothstep(0.10, 0.60, 0.5 + 0.5 * sin(TAU / 130.0 * (p.x * 0.35 + p.y * 0.94) + w1 * 2.0 * t + 0.4));',
'    spark = gA * gB * (0.45 + 0.55 * gC) * cl1 * cl2 * sea_m * 0.95;',
'  }',
'  float wf = 0.0;',
'  if (wf_m > 0.002) {',
'    float qf = dot(p, vec2(0.9290, 0.3698));',
'    float fall = smoothstep(0.50, 0.95, 0.5 + 0.5 * sin(TAU / 7.0 * qf - w5 * t + 0.3));',
'    wf = fall * wf_m * 0.20;',
'  }',
'  vec3 col = texture2D(uBase, uv).rgb + vec3(1.0, 0.97, 0.86) * spark + vec3(0.95, 0.995, 1.0) * wf;',
'  gl_FragColor = vec4(col * aW, aW);',
'}'
].join('\n');
'''
src = src[:a_start] + NEW_FS + src[a_end:]
LOG.append('alive:fs-nowarp')

# 9-b. 바람 오버레이 파티클 생성기 + islandAliveInit 에서 초기화
rep('''function islandAliveInit() {
  const A = ISLAND_ALIVE;
  if (A.inited) return A.ready;
  A.inited = true;''',
'''/* v5.6.12 (#63401): 바람 오버레이 파티클 — 은은한 반투명 바람 줄기 9 · 흩날리는 잎사귀 36(기존) · 먼지/반딧불 26 */
function buildAliveWindParticles() {
  let s = 0x5612a11 >>> 0;
  const rnd = function () { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const streaks = [];
  for (let i = 0; i < 9; i++) streaks.push({ lane: (i + 0.2 + rnd() * 0.6) / 9, len: 130 + rnd() * 170, speed: 0.075 + rnd() * 0.065, phase: rnd(), amp: 5 + rnd() * 9, width: 0.9 + rnd() * 0.9, alpha: 0.07 + rnd() * 0.075, bend: (rnd() - 0.5) * 0.09 });
  const motes = [];
  for (let i = 0; i < 26; i++) motes.push({ x: rnd(), y: 0.08 + rnd() * 0.84, r: 0.9 + rnd() * 1.5, vx: 0.010 + rnd() * 0.016, vy: 0.002 + rnd() * 0.005, bob: 4 + rnd() * 10, bf: 0.15 + rnd() * 0.35, ph: rnd() * 6.28, hue: rnd() < 0.72 ? 0 : 1, a: 0.20 + rnd() * 0.28 });
  return { streaks: streaks, motes: motes };
}
function islandAliveInit() {
  const A = ISLAND_ALIVE;
  if (A.inited) return A.ready;
  A.inited = true;''', 1, 'alive:wind-builder')

rep("    const lv = document.getElementById('islandLeaves');\n    A.ctx2d = lv ? lv.getContext('2d') : null;",
    "    const lv = document.getElementById('islandLeaves');\n    A.ctx2d = lv ? lv.getContext('2d') : null;\n    A.wind = buildAliveWindParticles();   // v5.6.12: 바람 줄기·반딧불/먼지 오버레이 파티클", 1, 'alive:wind-init')

# 9-c. islandAliveDraw — 2D 오버레이(바람 줄기 + 반딧불/먼지 + 잎사귀)
d_start = src.index('  /* 2D 잎사귀 파티클 — 6초 주기 루프(페이드 인/아웃) */\n  const g = A.ctx2d; if (!g) return;')
d_end = src.index('function updateIslandAlive(t, rawDt) {')
old_draw_tail = src[d_start:d_end]
assert 'A.leaves.length' in old_draw_tail and 'g.quadraticCurveTo' in old_draw_tail
NEW_DRAW_TAIL = r'''  /* v5.6.12: 2D 오버레이 파티클 — 바람 줄기(반투명 곡선) · 먼지/반딧불 · 흩날리는 잎사귀 36 (UV 왜곡 0 대체 연출) */
  const g = A.ctx2d; if (!g) return;
  if (!A.wind) A.wind = buildAliveWindParticles();
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h);
  g.setTransform(A.dpr, 0, 0, A.dpr, 0, 0);
  const W = innerWidth, H = innerHeight, bx = bg.bx, by = bg.by, bw = bg.bgW, bh = bg.bgH;
  const sc = bw / 1344;
  const tt = ((t % 6) + 6) % 6;
  /* ① 바람 줄기 — WIND(0.929, 0.3698) 방향으로 흐르는 반투명 곡선 */
  const WS = A.wind.streaks;
  for (let i = 0; i < WS.length; i++) {
    const s = WS[i];
    const pr = ((t * s.speed + s.phase) % 1 + 1) % 1;
    const span = W + s.len * 2.2;
    const x0 = -s.len * 1.1 + pr * span;
    const yBase = s.lane * H + Math.sin(pr * 6.283 + i) * 10;
    const dx = s.len, dy = s.len * 0.398;
    const env = Math.sin(Math.PI * pr);
    g.save(); g.lineCap = 'round';
    for (let k = 0; k < 3; k++) {
      const off = (k - 1) * 0.14;
      g.beginPath();
      for (let q2 = 0; q2 <= 14; q2++) {
        const pp = q2 / 14;
        const wob = Math.sin(pp * Math.PI * 2.2 + i * 1.7 + t * 1.1) * s.amp * Math.sin(pp * Math.PI);
        const px = x0 + dx * pp;
        const py = yBase + dy * pp + wob + s.bend * s.len * pp * pp + off * s.len * 0.22;
        if (q2 === 0) g.moveTo(px, py); else g.lineTo(px, py);
      }
      g.globalAlpha = env * s.alpha * (k === 1 ? 1 : 0.55);
      g.strokeStyle = k === 1 ? '#f2f7e6' : '#cfe8c8';
      g.lineWidth = s.width * (k === 1 ? 1 : 0.7);
      g.stroke();
    }
    g.restore();
  }
  /* ② 반딧불 · 먼지 — 바람을 타고 천천히 흐르며 반짝임 */
  const MS = A.wind.motes;
  for (let i = 0; i < MS.length; i++) {
    const m = MS[i];
    const px = (((m.x + t * m.vx) % 1.08 + 1.08) % 1.08) * W;
    const py = (((m.y + t * m.vy) % 1 + 1) % 1) * H + Math.sin(t * 1.3 + m.ph) * m.bob * 0.35;
    const tw = 0.55 + 0.45 * Math.sin(t * (1.6 + m.bf * 2.2) + m.ph * 1.9);
    g.save();
    g.globalAlpha = m.a * (0.35 + 0.65 * tw);
    g.fillStyle = m.hue === 0 ? '#fff1b8' : '#d9ffd0';
    g.beginPath(); g.arc(px, py, m.r, 0, 6.2832); g.fill();
    g.globalAlpha *= 0.30;
    g.beginPath(); g.arc(px, py, m.r * 2.6, 0, 6.2832); g.fill();
    g.restore();
  }
  /* ③ 흩날리는 잎사귀 36 — 기존 6초 주기 루프 유지 */
  for (let i = 0; i < A.leaves.length; i++) {
    const p = A.leaves[i];
    const age = (tt + p[12]) % 6;
    let env = Math.sin(Math.PI * age / 6); if (env <= 0.01) continue; env = Math.pow(env, 0.9);
    const ph = 6.2831853 * p[5] * age / 6 + p[6];
    const x = p[0] + p[2] * age + (-0.3698) * p[4] * Math.sin(ph);
    const y = p[1] + p[3] * age + (0.9290) * p[4] * Math.sin(ph);
    const sx = bx + (x / 1344) * bw, sy = by + (y / 756) * bh;
    const L = p[9] * sc, Wd = p[10] * sc;
    if (sx < -L * 2.5 || sy < -L * 2.5 || sx > W + L * 2.5 || sy > H + L * 2.5) continue;
    g.save(); g.translate(sx, sy); g.rotate(p[7] + p[8] * age); g.globalAlpha = env * p[13];
    g.fillStyle = 'rgb(' + Math.round(p[11][0] * 255) + ',' + Math.round(p[11][1] * 255) + ',' + Math.round(p[11][2] * 255) + ')';
    g.beginPath(); g.moveTo(-L, 0); g.quadraticCurveTo(0, -Wd * 1.25, L, 0); g.quadraticCurveTo(0, Wd * 1.25, -L, 0); g.closePath(); g.fill();
    g.restore();
  }
}
'''
src = src[:d_start] + NEW_DRAW_TAIL + src[d_end:]
LOG.append('alive:draw-wind-particles')

# 9-d. aliveInfo 확장 + windProbe
rep("      dpr: AL.dpr, frames: AL.frames, lastMs: AL.lastMs, leaves: AL.leaves.length,",
    "      dpr: AL.dpr, frames: AL.frames, lastMs: AL.lastMs, leaves: AL.leaves.length,\n      uvWarp: 0, shaderNoWarp: true, shaderMode: 'water-sparkle-additive-nowarp',\n      wind: AL.wind ? { streaks: AL.wind.streaks.length, motes: AL.wind.motes.length, leaves: AL.leaves.length, overlay: true } : { streaks: 0, motes: 0, leaves: AL.leaves.length, overlay: false },", 1, 'alive:info')

rep("  A.aliveProbe = (uvs, tSec) => aliveProbe(uvs, tSec);",
    "  A.aliveProbe = (uvs, tSec) => aliveProbe(uvs, tSec);\n  A.windProbe = () => { const cv = document.getElementById('islandLeaves'); if (!cv) return null; try { const g = cv.getContext('2d'); const W = cv.width, H = cv.height; const data = g.getImageData(0, 0, W, H).data; let n = 0, sumA = 0, samples = 0; const stepPx = Math.max(1, Math.floor(Math.sqrt(W * H / 30000))); for (let y = 0; y < H; y += stepPx) for (let x = 0; x < W; x += stepPx) { const a = data[(y * W + x) * 4 + 3]; samples++; sumA += a; if (a > 4) n++; } return { w: W, h: H, samples: samples, nonEmpty: n, alphaSum: sumA, wind: !!ISLAND_ALIVE.wind, streaks: ISLAND_ALIVE.wind ? ISLAND_ALIVE.wind.streaks.length : 0, motes: ISLAND_ALIVE.wind ? ISLAND_ALIVE.wind.motes.length : 0, leaves: ISLAND_ALIVE.leaves.length }; } catch (e) { return { error: String(e && e.message || e) }; } };", 1, 'alive:windProbe')

# ═════════════════════ 10. 도감 훅 — 4단계 마일스톤 보상 보정 비활성 + 디버그 API ═════════════════════
rep("function v56AdjustCodexBonusToMaster(r, entry) {\n  if (!r || !r.ok || !entry || !entry.bonus_stat || !save) return;",
    "function v56AdjustCodexBonusToMaster(r, entry) {\n  if (!r || !r.ok || !entry || !entry.bonus_stat || !save) return;\n  if (r.step != null || r.milestone != null) return;   // v5.6.12: 4단계 마일스톤 보너스는 코어가 직접 적용 (마스터 단일 bonus_stat 보정 금지)", 1, 'codex:adjust-skip')

rep("  A.debugCodexClick = (act, id) => { try { if (act === 'register') { const r = CS.codex.registerToken(save, id, 1); if (r && r.ok) { const bag = save.codexEssenceBag || (save.codexEssenceBag = {}); if (bag[id] != null) bag[id] = Math.max(0, bag[id] - (r.added != null ? r.added : 1)); v56RecalcAll(); saveNow(); updateHud(); if (CODEX_UI_CTRL) CODEX_UI_CTRL.refresh(); } return r; } if (act === 'claim') { const r = CS.codex.claimCodexBonus(save, id); if (r && r.ok) { const e = (CODEX_ESSENCE_JSON && CODEX_ESSENCE_JSON.essences || []).find(x => x.monster_id === id); v56AdjustCodexBonusToMaster(r, e); v56RecalcAll(); saveNow(); updateHud(); if (CODEX_UI_CTRL) CODEX_UI_CTRL.refresh(); } return r; } } catch (e) { return { error: String(e && e.message || e) }; } return null; };",
    "  A.debugCodexClick = (act, id, tier) => { try { if (act === 'register') { const r = CS.codex.registerToken(save, id, 1); if (r && r.ok) { const bag = save.codexEssenceBag || (save.codexEssenceBag = {}); if (bag[id] != null) bag[id] = Math.max(0, bag[id] - (r.added != null ? r.added : 1)); v56RecalcAll(); saveNow(); updateHud(); if (CODEX_UI_CTRL) CODEX_UI_CTRL.refresh(); } return r; } if (act === 'claim') { const r = CS.codex.claimCodexBonus(save, id, tier); if (r && r.ok) { const e = (CODEX_ESSENCE_JSON && CODEX_ESSENCE_JSON.essences || []).find(x => x.monster_id === id); v56AdjustCodexBonusToMaster(r, e); v56RecalcAll(); saveNow(); updateHud(); if (CODEX_UI_CTRL) CODEX_UI_CTRL.refresh(); } return r; } } catch (e) { return { error: String(e && e.message || e) }; } return null; };\n  A.debugCodexDropRate = (id) => { try { if (!CS) return null; const def = CS.codex.tokenDef(id); if (!def) return null; const r0 = CS.codex.rollTokenDrop(id, 0); return { id: id, grade: def.grade, gradeName: def.gradeName, dropPct: def.dropPct, milestones: def.milestones, roll0: r0 }; } catch (e) { return { error: String(e && e.message || e) }; } };\n  A.debugCodexRegister = (id, n) => { try { const r = CS.codex.registerToken(save, id, n == null ? 1 : n); v56RecalcAll(); saveNow(); updateHud(); if (state.sheet === 'codex' && CODEX_UI_CTRL) CODEX_UI_CTRL.refresh(); return r; } catch (e) { return { error: String(e && e.message || e) }; } };\n  A.debugCodexClaimTier = (id, tier) => { try { const r = CS.codex.claimCodexBonus(save, id, tier); if (r && r.ok) { v56RecalcAll(); saveNow(); updateHud(); if (state.sheet === 'codex' && CODEX_UI_CTRL) CODEX_UI_CTRL.refresh(); } return r; } catch (e) { return { error: String(e && e.message || e) }; } };\n  A.debugCodexState = (id) => { try { const st = CS.codex.state(); const def = CS.codex.tokenDef(id); const rec = (st.tokens && st.tokens[id]) || null; const cm = (st.claimedTiers && st.claimedTiers[id]) || null; return { id: id, def: def, rec: rec, claimedTiers: cm || null, saveBonus: Object.assign({}, save.codexBonus || {}), bag: (save.codexEssenceBag || {})[id] || 0 }; } catch (e) { return { error: String(e && e.message || e) }; } };", 1, 'codex:debug-api')

# ═════════════════════ 검증 전용 API (safe zone · ghost · manual walk · catacomb) ═════════════════════
rep("  A.v5610 = {\n      version: '5.6.10',", "  A.safeZoneInfo = () => { const out = {}; Object.keys(TOWN_SAFE_ZONES).forEach(k => { out[k] = TOWN_SAFE_ZONES[k].map(z => ({ id: z.id, name: z.name, pts: z.poly.length, poly: z.poly })); }); return { zones: out, map: state.map, leader: karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), zone: (safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || null } : null, ejects: state.safeZoneEject || 0 }; };\n  A.safeZoneAtUV = (u, v, mapKey) => { const z = townSafeZoneAtUV(mapKey || state.map, Number(u), Number(v)); return z ? z.id : null; };\n  A.safeZoneProbe = (u, v) => { const x = worldXFromBgU(Number(u)); const z = zFromBgV(Number(v)); if (z == null) return null; const sz = safeZoneAtWorld(x, z); return { u: Number(u), v: Number(v), x: +x.toFixed(3), z: +z.toFixed(3), safe: sz ? sz.id : null, mask: islandMaskValueAt(x, z) }; };\n  A.spawnSlotAudit = () => ({ map: state.map, planKey: spawner.zoneId, total: spawner.slots.length, inSafe: spawner.slots.filter(s => safeZoneAtWorld(s.x, s.z)).length, byZone: (() => { const o = {}; for (const s of spawner.slots) { const k = s.zone || spawner.zoneId || 'x'; o[k] = (o[k] || 0) + 1; } return o; })(), sample: spawner.slots.slice(0, 6).map(s => ({ x: s.x, z: s.z, zone: s.zone || null, safe: !!safeZoneAtWorld(s.x, s.z) })) });\n  A.debugManualWalkUV = (u, v) => { if (!karinaUnit) return null; const x = worldXFromBgU(Number(u)); const z = zFromBgV(Number(v)); if (z == null) return null; const cp = clampPosAt(x, z); state.manualDest = { x: cp.x, z: cp.z }; state.manualT = 90; state.manualOverride = true; return { x: +cp.x.toFixed(3), z: +cp.z.toFixed(3) }; };\n  A.navConnectProbe = (u0, v0, u1, v1) => { try { const c0 = navCellOf(worldXFromBgU(u0), zFromBgV(v0)); const c1 = navCellOf(worldXFromBgU(u1), zFromBgV(v1)); if (!c0 || !c1 || !NAV_READY) return null; const n0 = navNearestOpen(c0.i, c0.j, 24), n1 = navNearestOpen(c1.i, c1.j, 24); if (!n0 || !n1) return { ok: false, reason: 'no_open', c0: c0, c1: c1 }; const a = NAV_COMP[n0.j * NAV_W + n0.i], b = NAV_COMP[n1.j * NAV_W + n1.i]; return { ok: a === b && a >= 0, compStart: a, compEnd: b, startOpen: [n0.i, n0.j], endOpen: [n1.i, n1.j], navReady: NAV_READY }; } catch (e) { return { error: String(e && e.message || e) }; } };\n  A.ghostInfo = () => { let orphan = 0; try { const pe = platesEl; const allowed = new Set(); for (const u of partyUnits) if (u) allowed.add(u); for (const u of (state.summonUnits || [])) if (u) allowed.add(u); for (const e of enemies) if (e && !e.dying && !e._removed) allowed.add(e); try { for (const a of townNpcs) if (a) allowed.add(a); } catch (e) {} for (const el of Array.from(pe.querySelectorAll('.plate'))) { if (el.classList.contains('npc')) continue; const u = el._plateUnit || null; if (!(u && allowed.has(u) && !u._removed && !u.dying)) orphan++; } } catch (e) {} return { enemies: enemies.length, dying: enemies.filter(e => e.dying).map(e => ({ kind: e.variant, dieT: +(e.dieT || 0).toFixed(2), xray: !!e.xray })), xrayOnDead: partyUnits.concat(state.summonUnits || [], enemies).filter(u => u && u.xray && (u.dying || u.alive === false || u._removed)).length, deadAllies: partyUnits.filter(u => !u.alive).map(u => u.comp ? u.comp.name : u.kind), partyUnits: partyUnits.length, summonUnits: (state.summonUnits || []).length, shadowPerm: !!(shadowState.perm), shadowTemp: (shadowState.temp || []).length, enemiesRemoved: state.ghostCleanups || 0, zoneCleanups: state.zoneGhostCleanups || 0, partyCleanups: state.partyGhostCleanups || 0, orphanPlates: orphan, plates: platesEl ? platesEl.children.length : 0 }; };\n  A.debugPurgeGhosts = () => { for (const e of enemies.slice()) if (e.dying || e._removed) removeEnemy(e); purgeGhostPlates(); return A.ghostInfo(); };\n  A.v5610 = {\n      version: '5.6.10',", 1, 'debug:apis')

# MASK_SRC island ver bump (캐시버스팅)
rep("  island:     { dir: 'assets/island_v5_6_10/',  meta: 'mask_v5610c_meta.json',    ver: '5610c', w: 2464, h: 1386 },   // v5.6.10: ① 완전체 5×4 마스크",
    "  island:     { dir: 'assets/island_v5_6_10/',  meta: 'mask_v5610c_meta.json',    ver: '5612c', w: 2464, h: 1386 },   // v5.6.10: ① 완전체 5×4 마스크 · v5.6.12: 우물 북쪽 오검출 walk=0 제거", 1, 'mask:ver')

io.open(P, 'w', encoding='utf-8').write(src)
print('PATCHED index.html OK — edits:', len(LOG))
for x in LOG: print('  -', x)
