#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.13 통합 패치 — index.html (백업: shots_v5_6_13/backup/index_v5612.html)
   1) 관문길 몹 밀도 황금 밸런스(68슬롯) + 몹 separation + 동시 어그로 제한
   2) 사망 → 가장 가까운 마을 안전구역 귀환 리스폰 (제자리 부활 폐기 · HP 즉시 풀피)
   3) 좌상단 스탯 줄 어두운 필 바 + 쿨타임 배지 세로 간격
   4) 대사팩 v1_200 + NPC_RELATIONS_20_SLOTS(200→220) 통합
   5) 스토리 도감 · 10초 리더 판단 · 거스/충신 결투 · 보스전 직접 확인 · 하드코어 토글
   6) 버전 배지 3D · v5.6.13 + ?v=5613 캐시 버스팅
"""
import io, os, sys
ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = io.open(P, encoding='utf-8').read()
n_rep = 0

def rep(old, new, count=1, name=''):
    global s, n_rep
    c = s.count(old)
    if c != count:
        raise SystemExit(f'[FAIL] anchor {name}: count={c} expected={count} :: {old[:120]!r}')
    s = s.replace(old, new)
    n_rep += count
    print('ok', name or old[:50].replace('\n', ' '))

# ── R1~R4 버전 배지/title ──
rep('<title>《JIU ONLINE》 3D · v5.6.12 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.13 · 태초의 섬</title>', name='title')
rep('<span class="hud-badge">3D · v5.6.12</span>', '<span class="hud-badge">3D · v5.6.13</span>', name='badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.12</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.13</div>', name='kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.12 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.12 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.13 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.13 · ' + label);", name='zone_title')

# ── R5 CSS ──
CSS = r'''
/* ═════════════ v5.6.13 — 좌상단 스탯 줄 가독성(어두운 반투명 필 바 + 쿨타임 배지 세로 간격) · 10초 리더 판단/보스 확인 모달 · 하드코어 토글 ═════════════ */
.mini-status .ms-skills{padding-bottom:14px}
.mini-status .ms-statline{flex:0 0 auto;width:100%;margin-top:4px;padding:3px 7px 3px 6px;border-radius:999px;
  background:linear-gradient(180deg,rgba(9,13,15,.90),rgba(5,8,10,.94));border:1px solid rgba(200,155,60,.36);
  box-shadow:0 2px 7px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,235,190,.08);
  -webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px)}
.mini-status .ms-statline .st{padding:0}
@media (max-height:480px){
  .mini-status .ms-skills{padding-bottom:12px}
  .mini-status .ms-statline{margin-top:3px;padding:2px 6px 2px 5px}
}
#ldModal{display:flex;align-items:center;justify-content:center;padding:12px;z-index:89}
#ldModal[hidden]{display:none!important}
.ld-box{width:min(540px,calc(100vw - 24px))!important;position:relative;display:flex;flex-direction:column}
.ld-head{display:flex;align-items:center;justify-content:space-between;padding:10px 14px 6px;border-bottom:1px solid rgba(200,155,60,.28)}
.ld-kick{font-size:10px;font-weight:900;letter-spacing:.14em;color:#c8a75a}
.ld-timer{font-size:13px;font-weight:900;color:#ffe9a8;font-family:"JetBrains Mono",ui-monospace,monospace}
.ld-timer.over{color:#ff9a8a}
.ld-title{padding:8px 14px 0;font-size:16px;font-weight:900;color:#ffe9a8}
.ld-text{padding:3px 14px 0;font-size:11.5px;line-height:1.45;color:#cbd3d6}
.ld-opts{display:flex;flex-wrap:wrap;gap:6px;padding:10px 14px 10px}
.ld-opts button{flex:1 1 140px;min-height:38px;border-radius:10px;border:1px solid rgba(200,155,60,.5);background:rgba(20,26,30,.9);color:#ffe9a8;font-weight:900;font-size:12.5px;cursor:pointer}
.ld-opts button:hover{background:rgba(36,44,48,.95)}
.ld-opts button.ld-key{background:linear-gradient(180deg,#4a3a14,#241c0a);border-color:#ffe08a;color:#fff3c4}
.ld-note{padding:0 14px 10px;font-size:10.5px;color:#8fa39a;line-height:1.4}
.ld-res{padding:0 14px 12px;font-size:11px;color:#8ff5d6;line-height:1.5;white-space:pre-line}
.v5613-hc-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 8px;border-radius:10px;border:1px solid rgba(200,155,60,.28);background:rgba(10,14,16,.7);margin-top:6px}
</style>
</head>
<body>'''
rep('</style>\n</head>\n<body>', CSS, name='css')

# ── R6 스크립트 태그 (대사팩 · 스토리 도감 · 10초 리더 판단) ──
rep('<script src="assets/jiu3d_rel_200_extension.js"></script>',
    '<script src="assets/jiu3d_rel_200_extension.js"></script>\n'
    '<!-- v5.6.13: 살아 있는 대사·이벤트 확장팩 1탄(200줄) + 스토리 도감 + 10초 리더 판단/거역·충신 결투·하드코어 (0 크레딧 · ?v=5613) -->\n'
    '<script src="assets/jiu3d_dialogue_pack_v1_200.js?v=5613"></script>\n'
    '<script src="assets/jiu3d_story_codex.js?v=5613"></script>\n'
    '<script src="assets/jiu3d_living_decisions.js?v=5613"></script>', name='scripts')

# ── R7 ldModal HTML ──
LD_HTML = '''<!-- v5.6.13: 10초 리더 판단 · 거역/충신 결투 · 보스전 직접 확인 · 영구 사망 허락 UI -->
<div id="ldModal" class="modal center" hidden role="dialog" aria-modal="true" aria-label="리더 판단">
  <div class="ns-box ld-box">
    <div class="ld-head"><span class="ld-kick" id="ldKick">10초 리더 판단</span><span class="ld-timer" id="ldTimer">10.0s</span></div>
    <div class="ld-title" id="ldTitle"></div>
    <div class="ld-text" id="ldText"></div>
    <div class="ld-opts" id="ldOpts"></div>
    <div class="ld-note" id="ldNote"></div>
    <div class="ld-res" id="ldRes"></div>
  </div>
</div>
<div id="npcShopModal" class="modal center" hidden role="dialog" aria-modal="true" aria-label="마을 NPC 상점">'''
rep('<div id="npcShopModal" class="modal center" hidden role="dialog" aria-modal="true" aria-label="마을 NPC 상점">', LD_HTML, name='ldModal')

# ── R8 관문길 몹 밀도 (148 → 68슬롯 + 앰비언트 ≈ 생존 75) ──
OLD_PLAN = '''const HIGHWAY_SPAWN_PLANS = {
  hw_west:   [6, 5, 5, 4, 4, 3, 3, 3, 2],   // 35 · 9캠프
  hw_plaza:  [6, 5, 4, 4, 3, 3, 2, 2],      // 29 · 8캠프
  hw_gate:   [6, 5, 4, 4, 3, 3, 2, 2],      // 29 · 8캠프
  hw_bridge: [5, 4, 4, 3, 3, 2, 2],         // 23 · 7캠프
  hw_exit:   [6, 5, 4, 4, 3, 3, 3, 2, 2],   // 32 · 9캠프
};'''
NEW_PLAN = '''/* v5.6.13 (#64038 "몹이 쫌 많아보이는데?" + steering #64415·#64418 "몹들이 너무 많고 쌔서 맞으면 걍죽어"): 관문길 몹 밀도 — 148 → 52슬롯 (리더 주변 앰비언트 ~6 포함 생존 ~58마리 · 50~65 밴드) · 전 구역 균등 분포 유지 */
const HIGHWAY_SPAWN_PLANS = {
  hw_west:   [2, 2, 2, 2, 1, 1, 1, 1],      // 12 · 8캠프
  hw_plaza:  [2, 2, 2, 2, 1, 1, 1],         // 11 · 7캠프
  hw_gate:   [2, 2, 2, 2, 1, 1, 1],         // 11 · 7캠프
  hw_bridge: [2, 1, 1, 1, 1, 1, 1],         // 8 · 7캠프
  hw_exit:   [2, 2, 2, 1, 1, 1, 1],         // 10 · 7캠프
};   // 합계 52슬롯 (기존 148의 약 35%) '''
rep(OLD_PLAN, NEW_PLAN, name='highway_plan')

# ── R9 동시 어그로 제한 (nearestAlly) ──
rep('''  for (const u of _al) {
    if (!u.alive) continue;
    if (safeZoneAtWorld(u.x, u.z)) continue;   // v5.6.12: 마을 안전구역 안 아군은 몬스터 어그로 0
    const dx = u.x - e.x, dz = u.z - e.z, d2 = dx * dx + dz * dz;''',
    '''  for (const u of _al) {
    if (!u.alive) continue;
    if (safeZoneAtWorld(u.x, u.z)) continue;   // v5.6.12: 마을 안전구역 안 아군은 몬스터 어그로 0
    if (v5613AggroCapped(u, e)) continue;      // v5.6.13: 한 점 다굴 0 — 아군 1명당 동시 어그로 최대 5
    const dx = u.x - e.x, dz = u.z - e.z, d2 = dx * dx + dz * dz;''', name='aggro_nearestAlly')

# ── R10 updateEnemyBattle 타겟 유지에도 캡 검사 ──
rep("  else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4) ? e.target : nearestAlly(e, E.aggro);",
    "  else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4 && !v5613AggroCapped(e.target, e)) ? e.target : nearestAlly(e, E.aggro);   // v5.6.13: 동시 어그로 제한(5) · 한 점 다굴 0",
    name='aggro_updateEnemyBattle')

# ── R11 몹끼리 밀어내기 호출 ──
rep('''  applySoftSeparation(dt);
  enforceAllWalkable();
}''', '''  applySoftSeparation(dt);
  v5613EnemySeparation(dt);   // v5.6.13: 몹끼리 밀어내기(separation) — 한 점 겹침 0
  enforceAllWalkable();
}''', name='sep_call')

# ── R12 downAlly — 리더 사망 → 마을 귀환 ──
rep('''  if (save && u.comp && !u.isLeader) { try { if (v56FallCompanion(u)) return; } catch (e) { v56Err('fallComp', e); } }
  u.hp = 0; u.alive = false; u.downT = 3.0; u.attackT = -1; u.slash.visible = false; u.moving = false; u.target = null;''',
    '''  if (save && u.comp && !u.isLeader) { try { if (v56FallCompanion(u)) return; } catch (e) { v56Err('fallComp', e); } }
  /* v5.6.13 (#64052 · #64060): 플레이어(리더) 사망 → 가장 가까운 마을(① 태초 / ③ 백은) 안전구역 귀환 리스폰 — 필드 제자리 «부활!» 폐기 */
  if (u && u.isLeader) { try { if (v5613TownReturnRespawn(u)) return; } catch (e) { v56Err('townReturn', e); } }
  u.hp = 0; u.alive = false; u.downT = 3.0; u.attackT = -1; u.slash.visible = false; u.moving = false; u.target = null;''', name='downAlly_townReturn')

# ── R13 applyMap — townReturn 배치 ──
rep('''  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */''',
    '''  /* v5.6.13 (#64052 · #64060): 사망 → 가장 가까운 마을 안전구역 귀환 — switchMap(townReturn) 후 마을 좌표로 배치 */
  if (karinaUnit && opts.townReturn && (key === 'island' || key === 'silver_citadel') && state.island.bg && state.island.bg.kx) {
    const t = opts.townReturn;
    let tx = worldXFromBgU(t.u), tz = zFromBgV(t.v);
    if (tz == null) tz = 0;
    if (ISLAND_MASK_ROWS && (islandMaskValueAt(tx, tz) !== 1 || islandMaskBlocked(tx, tz, UNIT_COL_R) || collidesAt(tx, tz, UNIT_COL_R))) { const nw = nearestWalkableWorld(tx, tz); tx = nw.x; tz = nw.z; }
    karinaUnit.x = tx; karinaUnit.z = tz;
    for (let i = 1; i < partyUnits.length; i++) { const u = partyUnits[i]; if (!u || !u.comp) continue; const p = formationPos(karinaUnit, u.slot); const fp = freePoint(p.x, p.z); u.x = fp.x; u.z = fp.z; u.target = null; u.moving = false; }
    state.camX = karinaUnit.x; state.camZ = karinaUnit.z; snapCamToLeader(); updateCamera(0.25, 0.25);
    state.zoneDef = currentZoneDef(); updateZoneUi(true);
    state.lastTownReturnPlace = { map: key, x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), zone: (safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || null };
  }
  /* v5.5.2: ⚔ 결투장 1호 — 배경 아핀 확정 뒤 스폰 A/B(1:1)로 두 결투자를 배치 */''', name='applyMap_townReturn')

# ── R14 보스룸 포탈 → 보스전 직접 확인 게이트 ──
rep('''      state.portalCd = PORTAL.cd;
      if (state.map === 'island') { toast('🌀 ①-보스룸 · ' + BOSS_ROOM.name + '으로 입장!', 'gold'); switchMap('boss_island', { force: true, fromPortal: true }); }
      else { toast('🌀 ②-보스룸 · ' + BOSS_ROOM_CATACOMB.name + '으로 입장!', 'gold'); switchMap('boss_catacomb', { force: true, fromPortal: true }); }''',
    '''      state.portalCd = PORTAL.cd;
      /* v5.6.13: 보스전 직접 확인 — 10초 리더 판단 · 마스터님 확인 전 자동 입장 0 */
      if (!v5613BossConfirmGate(state.map === 'island' ? 'boss_island' : 'boss_catacomb')) {
        if (state.map === 'island') { toast('🌀 ①-보스룸 · ' + BOSS_ROOM.name + '으로 입장!', 'gold'); switchMap('boss_island', { force: true, fromPortal: true }); }
        else { toast('🌀 ②-보스룸 · ' + BOSS_ROOM_CATACOMB.name + '으로 입장!', 'gold'); switchMap('boss_catacomb', { force: true, fromPortal: true }); }
      }''', name='boss_gate')

# ── R15 syncZoneState — 구역 첫 진입 훅 ──
rep('''    if (prev && state.playing) toast('📍 ' + (z.idx ? z.idx + ' ' : '') + z.name + ' (Lv.' + z.lvMin + '~' + z.lvMax + ')', 'teal');
  }
}''', '''    if (prev && state.playing) toast('📍 ' + (z.idx ? z.idx + ' ' : '') + z.name + ' (Lv.' + z.lvMin + '~' + z.lvMax + ')', 'teal');
    try { if (prev && state.playing) v5613OnZoneEntered(z); } catch (e) {}
  }
}''', name='zone_hook')

# ── R16 NPC 상점 열기 → 인연 기록 ──
rep('''  npcShopCur = { npc: actor.def, townId: actor.townId };
  renderNpcShop();''', '''  npcShopCur = { npc: actor.def, townId: actor.townId };
  try { v5613OnNpcShopOpen(actor); } catch (e) {}
  renderNpcShop();''', name='npc_hook')

# ── R17 설정 시트 — 하드코어 토글 ──
rep("""  html += '<div class="empty-small" style="padding:6px;line-height:1.5">일일 소환권: 일반 15 + 고급 1 (로그인 일반 10 · 자동사냥 30분 일반 +5 · 60분 고급 +1)<br>이동 ×0.64 · 공격 간격 ×1.36 · 스킬 쿨 8.0초(카리나 히든) · 보스 리스폰 300초/600초</div>';
  sheetBody.innerHTML = html;""",
    """  html += '<div class="empty-small" style="padding:6px;line-height:1.5">일일 소환권: 일반 15 + 고급 1 (로그인 일반 10 · 자동사냥 30분 일반 +5 · 60분 고급 +1)<br>이동 ×0.64 · 공격 간격 ×1.36 · 스킬 쿨 8.0초(카리나 히든) · 보스 리스폰 300초/600초</div>';
  html += v5613SettingsHtml();   // v5.6.13: [픽미업 · 하드코어 모드] 토글 (기본값 OFF 안전)
  sheetBody.innerHTML = html;""", name='settings_hardcore')

# ── R18 스토리 시트 — 스토리 도감(이야기 수첩) ──
rep("""  let html = '<div class="pm-chips" style="margin-bottom:6px">' + cats.map(c => '<button class="chip' + (filter === c.id ? ' on' : '') + '" type="button" data-act="story-filter" data-cat="' + c.id + '">' + c.icon + ' ' + c.name + '</button>').join('') + '</div>';
""", """  let html = '<div class="pm-chips" style="margin-bottom:6px">' + cats.map(c => '<button class="chip' + (filter === c.id ? ' on' : '') + '" type="button" data-act="story-filter" data-cat="' + c.id + '">' + c.icon + ' ' + c.name + '</button>').join('') + '</div>';
  html += v5613StoryCodexHtml();   // v5.6.13: 이야기 수첩(스토리 도감) — 100개당 최대 HP +1 반복 + 1,000 AC -1 · 5,000 공 +1 · 10,000 AC -1 · 50,000 공 +1
""", name='story_codex_html')

# ── R19 스토리 시트 footer 관계망 수 동적 ──
rep("""  sheetFoot.innerHTML = '<span class="hud-sub">최신 150건 보관 · 카테고리 ' + cats.length + '종 · 관계망 200종</span>""",
    """  sheetFoot.innerHTML = '<span class="hud-sub">최신 150건 보관 · 카테고리 ' + cats.length + '종 · 관계망 ' + (typeof RELG !== 'undefined' && RELG && RELG.allKinds ? RELG.allKinds().length : 200) + '종</span>""", name='story_footer')

# ── R20 시트 동작 핸들러 연결 ──
rep("  if (v56SheetAct(act, el)) return;   // v5.6: 아지트 · 전몰 부활 · 오토 물약 · 합성 · 일일 퀘스트",
    "  if (v5613SheetAct(act, el)) return;   // v5.6.13: 픽미업 · 하드코어 모드 토글\n  if (v56SheetAct(act, el)) return;   // v5.6: 아지트 · 전몰 부활 · 오토 물약 · 합성 · 일일 퀘스트", name='sheetAct')

# ── R21 관계망 200 → 220 확장 ──
rep("""let relExtInfo = null;
try {
  if (RELG) { RELG.configure({ leaderId: 'karina' }); if (typeof JIU_REL_200_EXTRA !== 'undefined') relExtInfo = RELG.attachExtension(JIU_REL_200_EXTRA); }
} catch (e) {}""",
    """let relExtInfo = null;
let relExt220 = null;   // v5.6.13: 관계망 200 → 220 (NPC 상인 전용 20슬롯 — NPC_RELATIONS_20_SLOTS.json 병합)
try {
  if (RELG) {
    RELG.configure({ leaderId: 'karina' });
    if (typeof JIU_REL_200_EXTRA !== 'undefined') {
      let _npcRelDoc = null;
      try { const _xhr = new XMLHttpRequest(); _xhr.open('GET', 'assets/NPC_RELATIONS_20_SLOTS.json?v=5613', false); _xhr.send(null); if ((_xhr.status === 200 || _xhr.status === 0) && _xhr.responseText) _npcRelDoc = JSON.parse(_xhr.responseText); } catch (e) {}
      window.JIU_NPC_RELATIONS_20 = _npcRelDoc || null;
      const _ext = v5613MergeRelationsExtension(JIU_REL_200_EXTRA, _npcRelDoc);
      relExtInfo = RELG.attachExtension(_ext);
      relExt220 = { npcSlots: _npcRelDoc && _npcRelDoc.slots ? _npcRelDoc.slots.length : 0, npcAdded: _ext.npcRelAdded, total: (RELG.allKinds ? RELG.allKinds().length : 0), ext: relExtInfo };
    }
  }
} catch (e) { try { window.__errors && window.__errors.push('rel220:' + (e && e.message)); } catch (e2) {} }""", name='rel220')

# ── R22 boot() — v5613Boot() ──
rep("""  initCodexSynth(); // v5.6: 도감(정수 153종) · 합성 · 일일 퀘스트 (별도 키 jiu3d_v5_codex_synth)""",
    """  initCodexSynth(); // v5.6: 도감(정수 153종) · 합성 · 일일 퀘스트 (별도 키 jiu3d_v5_codex_synth)
  try { v5613Boot(); } catch (e) {}   // v5.6.13: 스토리 도감 · 10초 리더 판단 · 대사팩 v1_200 연결""", name='boot')

# ── R23 recalcComp — 스토리 도감 영구 보너스 반영 ──
rep("""      c.relBonus = _rm;
    } catch (e) {}
  }
  c.combatPower = Math.max(1,""",
    """      c.relBonus = _rm;
    } catch (e) {}
  }
  /* v5.6.13: 이야기 수첩(스토리 도감) 영구 보너스 — 100개당 최대 HP +1(반복) · 1,000 AC -1 · 5,000 공 +1 · 10,000 AC -1 · 50,000 공 +1 ... */
  if (typeof Jiu3dStoryCodex !== 'undefined' && Jiu3dStoryCodex && typeof Jiu3dStoryCodex.getStatBonus === 'function') {
    try {
      const _sb = Jiu3dStoryCodex.getStatBonus() || {};
      c.atk += (_sb.atkAdd || 0);
      c.hpMax = Math.max(1, c.hpMax + (_sb.hpAdd || 0));
      c.def = Math.max(0, c.def + (_sb.defAdd || 0));
      c.storyCodexBonus = _sb;
    } catch (e) {}
  }
  c.combatPower = Math.max(1,""", name='recalcComp_codex')

# ── R24 v5613 블록 삽입 (boot() 직전) ──
block = io.open(f'{ROOT}/shots_v5_6_13/v5613_block.js', encoding='utf-8').read()
rep("boot();\n})();\n</script>", block + "\nboot();\n})();\n</script>", name='v5613_block')

# ── R25 setupApi — v5613SetupApi(A) ──
rep("""      leader: () => karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), hp: karinaUnit.hp, hpMax: karinaUnit.comp ? karinaUnit.comp.hpMax : null } : null,
    };
  } catch (e) {}
}""",
    """      leader: () => karinaUnit ? { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), hp: karinaUnit.hp, hpMax: karinaUnit.comp ? karinaUnit.comp.hpMax : null } : null,
    };
  } catch (e) {}
  try { v5613SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5613Api:' + (e && e.message)); } catch (e2) {} }
}""", name='setupApi')

# ── R26 몬스터 공격력 하향 (steering #64415 · #64418) — 초반 ①·1.5·② 일반·정예 ATK -42% ──
rep("  const atk = Math.round(E.atk * Math.pow(1.085, dLv));",
    "  const atkRaw = Math.round(E.atk * Math.pow(1.085, dLv));\n  const atk = Math.max(1, Math.round(atkRaw * v5613EnemyAtkScale(E)));   // v5.6.13 (steering #64415·#64418): 초반 ①·1.5·② 일반·정예 몹 ATK -42% (동레벨 AUTO 생존 · 보스/③ 무수정)", name='enemy_atk_scale')

io.open(P, 'w', encoding='utf-8').write(s)
print(f'PATCH OK — {n_rep} replacements · bytes={len(s.encode("utf-8"))}')
