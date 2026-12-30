#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.10 패치 PART C — 마을 NPC 3종 · 무기 랜덤 상점 · 자동 귀환 FSM · 2버튼 이동 분기
 C1. 모듈 스크립트 태그 4개 (town_npcs_data/logic · cathedral_reveal_data/spec)
 C2. NPC 상점 모달 · 이동 선택 모달 HTML + CSS
 C3. 마을 NPC 배우(3D GLB) · 이름표 · 탭 → 상점 · 발밑 차단
 C4. 자동 귀환 FSM 주행 (updateLeaderBattle / updateCompanionBattle 훅)
 C5. 월드맵/맵 탭 → [자동 이동]/[순간이동] 2버튼 분기
"""
import io

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
BLOCK = io.open(f'{ROOT}/shots_v5_6_10/_block_c.js', encoding='utf-8').read()
s = io.open(P, encoding='utf-8').read()
n = 0


def rep(old, new, cnt=1):
    global s, n
    k = s.count(old)
    if k != cnt:
        raise SystemExit(f'REPLACE FAIL (count={k}, expected={cnt}): {old[:200]!r}')
    s = s.replace(old, new)
    n += 1


def cut(start, end, new):
    global s, n
    i = s.find(start)
    if i < 0: raise SystemExit('CUT start not found: ' + start[:100])
    j = s.find(end, i)
    if j < 0: raise SystemExit('CUT end not found: ' + end[:100])
    s = s[:i] + new + s[j:]
    n += 1


# ══════════════════ C1. 모듈 스크립트 태그 ══════════════════
rep('<script src="assets/jiu3d_rel_200_extension.js"></script>',
    '<script src="assets/jiu3d_rel_200_extension.js"></script>\n'
    '<script src="assets/town_npcs_data.js"></script>\n'
    '<script src="assets/town_npcs_logic.js"></script>\n'
    '<script src="assets/cathedral_reveal_data.js"></script>\n'
    '<script src="assets/cathedral_reveal_spec.js"></script>')

# ══════════════════ C2. HTML 모달 + CSS ══════════════════
rep('<div id="mapLoad" role="dialog" aria-modal="true" aria-live="polite" aria-label="사냥터 불러오기">',
    '<!-- v5.6.10: 마을 NPC 상점 (물약 · 스킬북 · 무기 랜덤 진열 · 하루 3회 새로고침) -->\n'
    '<div id="npcShopModal" class="modal center" hidden role="dialog" aria-modal="true" aria-label="마을 NPC 상점"><div class="ns-box" id="npcShopBox"></div></div>\n'
    '<!-- v5.6.10: 사냥터 선택 [자동 이동] / [순간이동 500 루멘] 2버튼 분기 -->\n'
    '<div id="travelChoice" class="modal center" hidden role="dialog" aria-modal="true" aria-label="이동 방법 선택"><div class="tc-box" id="travelChoiceBox"></div></div>\n'
    '<div id="mapLoad" role="dialog" aria-modal="true" aria-live="polite" aria-label="사냥터 불러오기">')

CSS_C = r'''
/* ═════════════ v5.6.10 — 마을 NPC 이름표 · NPC 상점 모달 · 2버튼 이동 선택 모달 (#9 #11) ═════════════ */
.plate.npc{width:104px;margin-left:-52px}
.plate.npc .pl-top{border-color:rgba(242,206,110,.58);background:rgba(14,10,4,.8);color:#ffe9a8;font-size:10px}
.plate.npc .pl-role{font-size:8px;font-weight:700;color:#cbbf9f;text-shadow:0 1px 2px #000;white-space:nowrap}
#npcShopModal,#travelChoice{display:flex;align-items:center;justify-content:center;padding:10px;z-index:88}
#npcShopModal[hidden],#travelChoice[hidden]{display:none!important}
.ns-box,.tc-box{position:relative;width:min(880px,calc(100vw - 20px));max-height:calc(100vh - 24px);display:flex;flex-direction:column;
  background:linear-gradient(180deg,rgba(16,20,24,.98),rgba(7,10,13,.99));border:1px solid rgba(200,155,60,.55);border-radius:14px;
  box-shadow:0 18px 50px rgba(0,0,0,.72),inset 0 0 0 1px rgba(242,206,110,.12);color:#efe6d2;overflow:hidden}
.tc-box{width:min(560px,calc(100vw - 20px))}
.ns-head{padding:12px 16px 8px;border-bottom:1px solid rgba(200,155,60,.28);position:relative}
.ns-kick{font-size:10px;font-weight:900;letter-spacing:.14em;color:#c8a75a}
.ns-title{margin:2px 0 0;font-size:20px;font-weight:900;color:#ffe9a8;letter-spacing:.02em}
.ns-greet{font-size:11px;color:#b9c2c6;margin-top:3px;line-height:1.4}
.ns-lumen{position:absolute;right:54px;top:14px;font-size:11px;color:#9fb0a6}
.ns-lumen b{color:#ffe9a8;font-family:"JetBrains Mono",ui-monospace,monospace;font-size:13px}
.ns-close{position:absolute;right:10px;top:10px;width:34px;height:34px;min-width:34px;border-radius:9px;border:1px solid rgba(200,155,60,.45);background:rgba(8,11,14,.8);color:#e8d9b0;font-size:14px;font-weight:800;cursor:pointer}
.ns-body{padding:8px 14px 12px;overflow-y:auto;display:flex;flex-direction:column;gap:6px}
.ns-sec{font-size:11.5px;font-weight:900;color:#f2ce6e;letter-spacing:.04em;display:flex;align-items:center;gap:6px}
.ns-sec small{font-size:9.5px;font-weight:700;color:#8fa39a;letter-spacing:0}
.ns-row{display:flex;align-items:center;gap:9px;padding:5px 6px;border-radius:10px;background:rgba(255,255,255,.03);border:1px solid rgba(200,155,60,.16)}
.ns-ic{width:44px;height:44px;flex:0 0 auto}
.ns-info{flex:1 1 auto;min-width:0}
.ns-nm{font-size:12.5px;font-weight:900;color:#ffe9a8}
.ns-nm .enh{font-size:10px;color:#9fb0a6;font-family:"JetBrains Mono",ui-monospace,monospace;font-weight:800}
.ns-desc{font-size:10px;color:#9aa7ae;line-height:1.35;margin-top:1px}
.ns-desc b{color:#ffe9a8}
.ns-btns{display:flex;gap:4px;flex:0 0 auto}
.ns-buy{min-height:34px;padding:0 9px;font-size:11px;display:flex;flex-direction:column;line-height:1.1;gap:1px}
.ns-buy i{font-style:normal;font-size:9px;font-weight:800;opacity:.85;font-family:"JetBrains Mono",ui-monospace,monospace}
.ns-whead{display:flex;align-items:center;justify-content:space-between;gap:8px}
.ns-refresh{min-height:32px;padding:0 10px;font-size:11px}
.ns-refresh b{color:#ffe9a8;font-family:"JetBrains Mono",ui-monospace,monospace;margin-left:3px}
.ns-shelf{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
@media (min-width:900px){.ns-shelf{grid-template-columns:repeat(6,minmax(0,1fr))}}
.ns-card{display:flex;flex-direction:column;align-items:center;gap:3px;padding:6px 5px 7px;border-radius:10px;border:1.5px solid var(--rc,#cfd6e2);
  background:radial-gradient(circle at 50% 26%,rgba(40,34,20,.5),rgba(7,10,13,.94) 72%);box-shadow:0 0 12px -7px var(--rc,#cfd6e2)}
.ns-card[data-rarity="rare"]{box-shadow:0 0 14px -5px var(--rc,#4aa2ff),inset 0 0 0 1px rgba(74,162,255,.25)}
.ns-card[data-rarity="epic"]{box-shadow:0 0 16px -4px var(--rc,#ff4d57),inset 0 0 0 1px rgba(255,77,87,.3)}
.ns-card[data-rarity="legend"]{box-shadow:0 0 18px -3px var(--rc,#c07cff),inset 0 0 0 1px rgba(192,124,255,.36)}
.ns-card.sold{opacity:.45;filter:grayscale(.4)}
.ns-card-top{width:100%;display:flex;align-items:center;justify-content:space-between;font-size:8.5px;font-weight:900}
.ns-rar{color:var(--rc,#cfd6e2)}
.ns-atk{color:#ffe9a8;font-family:"JetBrains Mono",ui-monospace,monospace}
.ns-card-ic{width:46px;height:46px;display:flex;align-items:center;justify-content:center;padding:4px;border-radius:9px;border:1px solid var(--rc,#cfd6e2);background:rgba(4,8,10,.85);color:var(--rc,#e8d9b0)}
.ns-card-nm{font-size:10.5px;font-weight:900;color:#ffe9a8;text-align:center;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.ns-card-st{font-size:8px;color:#b9c2c6;text-align:center;line-height:1.25;min-height:20px}
.ns-card-pr{font-size:9.5px;font-weight:900;color:#ffe9a8;font-family:"JetBrains Mono",ui-monospace,monospace}
.ns-card .ns-buy{width:100%;min-height:30px;font-size:10.5px}
.ns-note{font-size:9.5px;color:#8fa39a;line-height:1.4;margin-top:2px}
@media (max-height:480px){
  .ns-head{padding:7px 12px 5px}.ns-title{font-size:15px}.ns-greet{font-size:9.5px}.ns-lumen{top:8px;right:46px;font-size:9.5px}
  .ns-close{top:6px;right:6px;width:28px;height:28px;min-width:28px;font-size:12px}
  .ns-body{padding:5px 10px 8px;gap:4px}.ns-row{padding:3px 5px;gap:6px}.ns-ic{width:34px;height:34px}.ns-nm{font-size:11px}.ns-desc{font-size:8.5px}
  .ns-buy{min-height:28px;font-size:9.5px;padding:0 6px}
  .ns-card-ic{width:34px;height:34px}.ns-card-nm{font-size:9px}.ns-card-st{font-size:7px;min-height:16px}.ns-card-pr{font-size:8px}
  .ns-shelf{grid-template-columns:repeat(6,minmax(0,1fr));gap:4px}
  .ns-card{padding:4px 3px 5px}.ns-card .ns-buy{min-height:24px;font-size:8.5px}
}
.tc-head{padding:13px 16px 8px;position:relative;border-bottom:1px solid rgba(200,155,60,.28)}
.tc-kick{font-size:10px;font-weight:900;letter-spacing:.16em;color:#c8a75a}
.tc-title{margin:2px 0 0;font-size:17px;font-weight:900;color:#ffe9a8}
.tc-sub{font-size:10.5px;color:#9fb0a6;margin-top:2px}
.tc-btns{display:flex;gap:10px;padding:12px 14px 6px}
.tc-btn{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;padding:12px 8px 10px;border-radius:12px;cursor:pointer;font:inherit;
  border:1.5px solid rgba(200,155,60,.5);background:linear-gradient(180deg,rgba(26,32,36,.95),rgba(9,13,15,.96));color:#efe6d2}
.tc-btn.auto{border-color:rgba(110,235,215,.6)}
.tc-btn.tele{border-color:rgba(242,206,110,.72)}
.tc-btn .tc-ic{width:34px;height:34px;display:flex;align-items:center;justify-content:center;color:#8ff5d6}
.tc-btn.tele .tc-ic{color:#ffe9a8}
.tc-btn .tc-ic svg{width:30px;height:30px;display:block}
.tc-btn b{font-size:14px;font-weight:900;color:#fff3c4}
.tc-btn i{font-style:normal;font-size:10px;color:#9fb0a6;text-align:center;line-height:1.3}
.tc-btn:active{transform:scale(.97)}
.tc-foot{padding:2px 16px 12px;font-size:10px;color:#9fb0a6;text-align:center}
.tc-foot b{color:#ffe9a8;font-family:"JetBrains Mono",ui-monospace,monospace}
@media (max-height:480px){
  .tc-head{padding:8px 12px 5px}.tc-title{font-size:14px}.tc-btns{padding:8px 10px 4px;gap:6px}
  .tc-btn{padding:8px 6px 6px}.tc-btn .tc-ic{width:26px;height:26px}.tc-btn .tc-ic svg{width:22px;height:22px}
  .tc-btn b{font-size:12px}.tc-btn i{font-size:8.5px}.tc-foot{padding:0 12px 8px;font-size:9px}
}
'''
rep('\n</style>\n', CSS_C + '\n</style>\n')

# ══════════════════ C3. 훅 배선 ══════════════════
# (a) endPointer — NPC 탭 → 상점
rep("""    // v4.4a: 몬스터 직접 지정이 먼저 — 아니면 탭 지점으로 걸어감 (AUTO는 도착까지 가로채지 않음)
    const pe = findEnemyAtScreen(e.clientX, e.clientY);""",
    """    // v5.6.10: 마을 NPC 탭이 최우선 — 물약/스킬북/무기 상인 상점 열기
    try { const pn = findTownNpcAtScreen(e.clientX, e.clientY); if (pn) { openTownNpcShop(pn); return; } } catch (err) {}
    // v4.4a: 몬스터 직접 지정이 먼저 — 아니면 탭 지점으로 걸어감 (AUTO는 도착까지 가로채지 않음)
    const pe = findEnemyAtScreen(e.clientX, e.clientY);""")
# (b) updatePlates — live set + items
rep("    for (const su of (state.summonUnits || [])) if (su && su.plateEl) live.add(su.plateEl);",
    "    for (const su of (state.summonUnits || [])) if (su && su.plateEl) live.add(su.plateEl);\n    for (const na of townNpcs) if (na && na.plateEl) live.add(na.plateEl);   // v5.6.10: 마을 NPC 이름표")
rep("""    items.push({ el: u.plateEl, px, py, boss: false, ally: true, rank: 0, hw: (u.plateW || 46), hh: 31 });
  }
  /* v5.4: 평소 일반 잡몹 이름표·HP바 숨김 — ① 현재 타겟팅 ② 피격(HP<100%) ③ 보스만 표시 */""",
    """    items.push({ el: u.plateEl, px, py, boss: false, ally: true, rank: 0, hw: (u.plateW || 46), hh: 31 });
  }
  /* v5.6.10: 마을 NPC 부유 이름표 (물약 · 스킬북 · 무기 상인) */
  for (const na of townNpcs) {
    if (!na.plateEl) continue;
    if (!showBattle) { hide(na.plateEl); continue; }
    tmpV.set(na.x, na.topY, na.z); tmpV.project(camera);
    if (tmpV.z > 1 || tmpV.z < -1) { hide(na.plateEl); continue; }
    const npx = (tmpV.x * 0.5 + 0.5) * W, npy = (-tmpV.y * 0.5 + 0.5) * H - 6;
    if (npx < -40 || npx > W + 40 || npy < -10 || npy > H + 10) { hide(na.plateEl); continue; }
    items.push({ el: na.plateEl, px: npx, py: npy, boss: false, ally: false, rank: 0, hw: (na.plateW || 56), hh: 28 });
  }
  /* v5.4: 평소 일반 잡몹 이름표·HP바 숨김 — ① 현재 타겟팅 ② 피격(HP<100%) ③ 보스만 표시 */""")
# (c) updateLeaderBattle — 자동 귀환 주행
rep("  if (u.sealed) { u.moving = false; u.target = null; u.attackT = -1; state.manualDest = null; return; }   // v5.6.2 불멸의 서약 봉인 — 행동 정지",
    "  if (u.sealed) { u.moving = false; u.target = null; u.attackT = -1; state.manualDest = null; return; }   // v5.6.2 불멸의 서약 봉인 — 행동 정지\n  if (state.autoReturnActive) { autoReturnLeaderMove(u, dt); return; }   // v5.6.10: 자동 귀환 주행 (전투·AUTO 사냥 정지)")
# (d) updateCompanionBattle — 자동 귀환 중엔 교전 대신 추종
rep("  if (save.auto) {\n    /* v5.5.1: 성향별 타겟 선정 — 자유분방만 일부 CMD 점사 분기를 쓰고, 나머지는 성향 전용 규칙 */",
    "  if (save.auto && !state.autoReturnActive) {   // v5.6.10: 자동 귀환 중엔 교전 대신 리더 추종\n    /* v5.5.1: 성향별 타겟 선정 — 자유분방만 일부 CMD 점사 분기를 쓰고, 나머지는 성향 전용 규칙 */")
# (e) setupApi — v5610 API
rep("  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)",
    "  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)\n  try { v5610ExtendApi(A); } catch (e) { v56Err('v5610api', e); }   // v5.6.10: 마을 NPC · 자동 귀환 · 2버튼 이동 API")

# ══════════════════ C4. 맵 탭 · 월드맵 → 2버튼 이동 분기 ══════════════════
rep("""mapTabs.forEach(b => b.addEventListener('click', () => {
  if (!state.playing || state.view !== 'battle') return;
  if (b.dataset.map === state.map) return;
  unlockAudio();
  ccMarkManualMap('tab');   // v5.6.9: 사용자가 직접 고른 맵 — 지휘 자동 이동이 곧바로 되끌지 않도록 존중
  if (b.dataset.map === 'highway' && state.map === 'island') { travelIslandToHighway(); return; }   // v5.6.8: 나룻배 100 루멘 · 0.4초 페이드
  if (b.dataset.map === 'highway' && state.map === 'catacomb') { teleportScrollWarp('hw_plaza', '관문길 원형 광장'); return; }
  if (state.map === 'highway' && b.dataset.map === 'island') { travelHighwayToIsland(); return; }
  if (state.map === 'highway' && b.dataset.map === 'catacomb') { teleportScrollWarp('catacomb1', '②-1 상층 예배당 회랑'); return; }
  switchMap(b.dataset.map);
}));""",
    """mapTabs.forEach(b => b.addEventListener('click', () => {
  if (!state.playing || state.view !== 'battle') return;
  if (b.dataset.map === state.map) return;
  unlockAudio();
  /* v5.6.10 (#61793 · #61804): 사냥터 탭 선택 → 즉시 워프 금지 → [자동 이동(무료)] / [순간이동(500 루멘)] 2버튼 분기 */
  const mk = b.dataset.map;
  const zid = mapEntranceZone(mk);
  openTravelChoice({ zoneId: zid, label: mapNameOf(mk) + (zid ? ' · ' + zoneLabelOf(zid) : ''), mapKey: mk });
}));""")
rep("""if (wmZonePanel) wmZonePanel.addEventListener('click', e => {
  const b = e.target.closest ? e.target.closest('[data-wm-zone]') : null;
  if (!b) return;
  e.stopPropagation();
  worldMapGoZone(b.dataset.wmZone);
});""",
    """if (wmZonePanel) wmZonePanel.addEventListener('click', e => {
  const b = e.target.closest ? e.target.closest('[data-wm-zone]') : null;
  if (!b) return;
  e.stopPropagation();
  worldMapGoZoneChoice(b.dataset.wmZone);   // v5.6.10: 즉시 워프 금지 → 2버튼 분기 (자동 이동 / 순간이동)
});""")
# worldMapGoZone 본체 → 2버튼 분기로 교체 (기존 즉시 워프 로직 폐지)
cut("function worldMapGoZone(zoneId) {", "/* ═════════════ v5.6.4 «보스룸 로스터 격리»",
    """function worldMapGoZone(zoneId) {
  /* v5.6.10 (#61793 · #61804): 월드맵 구역 탭 → 즉시 워프 금지 → [자동 이동] / [순간이동 500 루멘] 2버튼 분기 */
  return worldMapGoZoneChoice(zoneId);
}
""")

# ══════════════════ C5. 블록 삽입 (boot 직전) + 모달 클릭 위임 ══════════════════
MODAL_BIND = r'''
/* v5.6.10 — NPC 상점 · 이동 선택 모달 클릭 위임 */
(function () {
  const m = document.getElementById('npcShopModal');
  if (m) m.addEventListener('click', e => {
    if (e.target === m) { closeTownNpcShop(); return; }
    if (e.target.closest('#npcShopClose')) { closeTownNpcShop(); return; }
    const b = e.target.closest('[data-ns]'); if (!b || b.disabled) return;
    const ns = b.getAttribute('data-ns');
    if (ns === 'pot') npcShopBuyPotion(b.getAttribute('data-pot'), Number(b.getAttribute('data-n')) || 1);
    else if (ns === 'book') npcShopBuyBook(b.getAttribute('data-id'));
    else if (ns === 'weapon') npcShopBuyWeapon(Number(b.getAttribute('data-slot')));
    else if (ns === 'refresh') npcShopRefresh();
  });
  const tc = document.getElementById('travelChoice');
  if (tc) tc.addEventListener('click', e => {
    if (e.target === tc) { closeTravelChoice(); return; }
    if (e.target.closest('#tcClose')) { closeTravelChoice(); return; }
    if (e.target.closest('#tcAuto')) { const t = travelChoiceTarget; if (!t) return; closeTravelChoice(); startAutoTravel(t); return; }
    if (e.target.closest('#tcTele')) { const t = travelChoiceTarget; if (!t) return; closeTravelChoice(); instantTeleportToZone(t); return; }
  });
})();
'''
rep("\nboot();\n})();\n</script>", BLOCK + MODAL_BIND + "\nboot();\n})();\n</script>")

io.open(P, 'w', encoding='utf-8').write(s)
print(f'PART C OK — {n} edits')
