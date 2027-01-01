#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 patch 4 — 🧠 AUTO AI 15종 완전체 모듈 실게임 배선
   · attachMap (nav grid 준비 직후 + 맵 전환 시) · setMode('focus'|'free') (!= CMD mode)
   · step(ctx, dt) 매 프레임 (updateLeaderBattle 안 · autoOn OFF → 완전 휴면)
   · 소비: usePotion · 리더 wp(전투 대상 없을 때 수동 목적지로 주행) · state.lastAutoAi 노출
   · 7′ 자가학습 히트맵은 모듈이 localStorage(jiu_auto_ai_heat_v1) 에 저장 · mapVer 바뀌면 자동 초기화
"""
P = '/workspace/work/jiu-3d-ghp-v5636/index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old); assert n == cnt, f'[{tag}] {n} != {cnt}'
    s = s.replace(old, new); print('ok', tag)

BLOCK = r"""/* ═════════════ v5.6.40 🧠 AUTO AI 15종 완전체 (jiu3d_auto_ai_15.js) 실게임 배선 ═════════════ */
function v5640AiInst() {
  try { return (typeof JIU_AUTO_AI !== 'undefined' && JIU_AUTO_AI && JIU_AUTO_AI.default) ? JIU_AUTO_AI.default() : null; } catch (e) { return null; }
}
/* ① nav grid 준비 직후 / 맵 전환 시 — 마스크 ver(mapVer) 을 넘겨 히트맵 자동 초기화 */
function v5640AutoAiAttach() {
  try {
    const ai = v5640AiInst(); if (!ai || !NAV_READY || !state.island || !state.island.bg) return null;
    const key = (typeof maskMapKey !== 'undefined' && maskMapKey) ? maskMapKey : state.map; const dm = MAP_DIMS[state.map] || MAP_DIMS[key] || { SPAN: 66, W: 27104, H: 15246 };
    const span = dm.SPAN || 66, fullH = span * (dm.H / dm.W);
    const r = ai.attachMap({
      mapKey: state.map, mapVer: (ISLAND_META && ISLAND_META.ver) ? ISLAND_META.ver : '5640',
      w: NAV_W, h: NAV_H, open: NAV_OPEN, shade: NAV_SHADE_V,
      cellW: span / Math.max(1, NAV_W), cellZ: fullH / Math.max(1, NAV_H),
      cellOf: function (x, z) { return navCellOf(x, z); },
      worldOf: function (i, j) { return navWorldOf(i, j); }
    });
    state.lastAutoAiAttach = { at: Date.now(), map: state.map, mapVer: (ISLAND_META && ISLAND_META.ver) || null, res: r };
    return r;
  } catch (e) { try { v56Err('autoAiAttach', e); } catch (e2) {} return null; }
}
/* ② AUTO 모드 변화 시 — CMD autoMode('leader'|'free') → 모듈 mode('focus'|'free') */
function v5640AutoAiSyncMode() {
  try {
    const ai = v5640AiInst(); if (!ai) return null;
    let m = 'leader'; try { m = (CMD && CMD.autoMode) ? CMD.autoMode(save.auto) : (save && save.auto ? 'leader' : 'off'); } catch (e) {}
    const mode = (m === 'free') ? 'free' : 'focus';
    ai.setMode(mode);
    try { state.lastAutoAiMode = { mode: mode, cmdMode: m, at: Date.now() }; } catch (e2) {}
    return mode;
  } catch (e) { return null; }
}
/* ③ 매 프레임 1회 — ctx 구성 → step(ctx, dt) → 결과 소비 */
let _v5640AiLastWp = null, _v5640AiLastWpAt = 0;
function v5640AutoAiStep(dt, t) {
  const ai = v5640AiInst(); if (!ai) return null;
  if (!save || !state.playing || state.view !== 'battle') return null;
  if (!ai.map) v5640AutoAiAttach();
  const autoOn = !!save.auto;
  const units = [];
  const roleOf = function (u) {
    const c = (u && u.comp) || {};
    if (c.heal || c.role === 'healer' || c.job === 'saintess' || c.id === 'saintess') return 'healer';
    if (c.range != null && c.range >= 1.9) return 'ranged';
    if (c.id === 'sword_saint_v4' || c.id === 'kaien') return 'tank';
    return 'melee';
  };
  const pushUnit = function (u, isAlly) {
    if (!u) return;
    const c = u.comp || {};
    const hpMax = (c.hpMax != null ? c.hpMax : (u.hpMax || 1)) || 1;
    const mpMax = (c.mpMax != null ? c.mpMax : (u.mpMax || 1)) || 1;
    const hp = (u.hp != null ? u.hp : (u.alive === false ? 0 : hpMax));
    const id = String((c.id != null) ? c.id : (u.id != null ? u.id : 'u' + units.length));
    units.push({
      id: id, role: roleOf(u), x: u.x, z: u.z, hp: hp, hpMax: hpMax, mp: (u.mp != null ? u.mp : mpMax), mpMax: mpMax,
      dps: (c.atk != null ? +c.atk : 12), speed: 1.28, range: (c.range != null ? c.range : 1.25),
      potions: save.pots ? ((save.pots.red || 0) + (save.pots.hi || 0) + (save.pots.clear || 0) + (save.pots.green || 0)) : 0,
      potionReady: true, isLeader: (u === karinaUnit), moving: !!u.moving, attacking: (u.attackT >= 0),
      casting: false, stunned: !!u.stunned || !!u.sealed, targetId: (u.target && !u.target.dying) ? String(u.target.id) : null,
      skill: { aoeReady: (u.skillCd || 0) <= 0, ultReady: false }
    });
  };
  for (let i = 0; i < partyUnits.length; i++) pushUnit(partyUnits[i], true);
  for (let i = 0; i < (state.summonUnits || []).length; i++) pushUnit(state.summonUnits[i], true);
  const enemiesC = []; let ei = 0;
  for (let i = 0; i < enemies.length && ei < 48; i++) {
    const e = enemies[i]; if (!e || e.dying || !(e.hp > 0)) continue;
    const E = e.enemyDef || {};
    enemiesC.push({ id: String(e.id), x: e.x, z: e.z, hp: e.hp, hpMax: e.hpMax || 1, dps: (e.atk != null ? +e.atk : 10) / (E.cd || 1.8),
      boss: !!E.boss, elite: !!E.elite, dangerR: E.boss ? 2.2 : (E.elite ? 1.5 : 0),
      rewardLumen: e.lumenVal || 0, rewardExp: e.expVal || 0, invulnerable: false, dying: false, attackRange: (E.range || 1.2) });
    ei++;
  }
  const hazards = [];
  try { for (let i = 0; i < V5626_TELE.length; i++) { const T = V5626_TELE[i]; hazards.push({ id: 'tele' + i, x: T.x, z: T.z, r: T.radius, fuse: Math.max(0, T.dur - T.t) }); } } catch (eH) {}
  let zoneId = null; try { zoneId = (typeof curZoneId === 'function' ? curZoneId() : null); } catch (eZ) {}
  const ctx = { autoOn: autoOn, nowMs: (typeof performance !== 'undefined' ? performance.now() : Date.now()), zoneId: zoneId, zones: null,
    units: units, enemies: enemiesC, hazards: hazards, loot: [] };
  let out = null;
  try { out = ai.step(ctx, dt); } catch (eS) { try { v56Err('autoAiStep', eS); } catch (e2) {} return null; }
  if (out) {
    try {
      const lu = karinaUnit ? String((karinaUnit.comp && karinaUnit.comp.id) || 'karina') : null;
      const L = (lu && out.units) ? out.units[lu] : null;
      let leaderOut = null;
      if (L) {
        leaderOut = { action: L.action, hasWp: !!L.wp, targetId: L.targetId || null, usePotion: !!L.usePotion };
        if (L.action === 'move' && L.wp) { /* 보행 의도 → 14′ 워치독 계측용 */ }
        if (L.usePotion) v5640AutoAiDrink(karinaUnit);
        /* 리더 주행: 전투 대상이 없거나 카이팅/후퇴일 때 AI 웨이포인트로 수동 목적지 주행 */
        if (L.wp && typeof L.wp.x === 'number' && (!karinaUnit.target || karinaUnit.target.dying || L.action === 'kite' || L.action === 'retreat' || L.action === 'loot')) {
          const now = Date.now();
          if (!_v5640AiLastWp || Math.hypot(_v5640AiLastWp.x - L.wp.x, _v5640AiLastWp.z - L.wp.z) > 0.35 || (now - _v5640AiLastWpAt) > 900) {
            _v5640AiLastWp = { x: L.wp.x, z: L.wp.z }; _v5640AiLastWpAt = now;
            try { if (typeof setManualDest === 'function' && Math.hypot(L.wp.x - karinaUnit.x, L.wp.z - karinaUnit.z) > 0.45) setManualDest(L.wp.x, L.wp.z); } catch (eW) {}
          }
        }
        /* 물약 소비 — 다른 아군도 */
        for (let i = 0; i < partyUnits.length; i++) {
          const uu = partyUnits[i]; if (!uu || uu === karinaUnit) continue;
          const uid = String((uu.comp && uu.comp.id) || ''); const ou = out.units[uid]; if (ou && ou.usePotion) v5640AutoAiDrink(uu);
        }
      }
      state.lastAutoAi = { at: Date.now(), autoOn: autoOn, mode: out.mode || null, idle: !!out.idle, units: out.units ? Object.keys(out.units).length : 0,
        leader: leaderOut, director: out.director ? { action: out.director.action, reason: out.director.reason || null, risk: out.director.risk != null ? out.director.risk : null } : null, clock: out.clock || 0 };
      return { leader: leaderOut, raw: out };
    } catch (eC) { return null; }
  }
  return null;
}
function v5640AutoAiDrink(u) {
  try {
    if (!u || !u.alive || !save || !save.pots) return null;
    const c = u.comp || {}; const hpPct = c.hpMax ? (u.hp / c.hpMax * 100) : 100, mpPct = c.mpMax ? (u.mp / c.mpMax * 100) : 100;
    let kind = null;
    if (hpPct <= (save.potCfg.hp || 55)) kind = ((save.pots.hi || 0) > 0 && hpPct <= Math.max(15, (save.potCfg.hp || 55) - 20)) ? 'hi' : ((save.pots.red || 0) > 0 ? 'red' : 'hi');
    else if (mpPct <= (save.potCfg.mp || 50) && (save.pots.clear || 0) > 0) kind = 'clear';
    if (!kind || !(save.pots[kind] > 0)) return null;
    return usePotion(kind, (c.id || 'karina'));
  } catch (e) { return null; }
}
"""

anchor = "function updateLeaderBattle(dt, t) {"
assert s.count(anchor) == 1
s = s.replace(anchor, BLOCK + anchor)
print('ok block')

# ① attach: after NAV_READY = true; return true;
rep("  NAV_READY = true;\n  return true;\n}\n/* v5.6.26: 지정 컴포넌트(cid)에 속한 가장 가까운 개방 셀 (링 BFS) */",
    "  NAV_READY = true;\n  try { if (typeof v5640AutoAiAttach === 'function') v5640AutoAiAttach(); } catch (eAI) {}   /* v5.6.40: 🧠 AUTO AI 15종 — nav grid 부착(히트맵 mapVer 검사/초기화) */\n  return true;\n}\n/* v5.6.26: 지정 컴포넌트(cid)에 속한 가장 가까운 개방 셀 (링 BFS) */", 1, 'attach on nav ready')

# ② setMode: in cycleAutoMode after save.auto = r.on
rep("  save.auto = r.on;                           // 3D 엔진의 AUTO 플래그 (단일 진실: save.auto)\n",
    "  save.auto = r.on;                           // 3D 엔진의 AUTO 플래그 (단일 진실: save.auto)\n  try { v5640AutoAiSyncMode(); } catch (eAI) {}   /* v5.6.40: 🧠 AUTO AI mode 동기 (리더 점사=focus ↔ 각자=free) */\n", 1, 'setMode in cycleAutoMode')

# ③ step: inside updateLeaderBattle after the `if (!save.auto)` early return
rep("  if (!save.auto) { u.moving = false; u.walkSpeed = 0; return; }\n  u.atkT -= dt; u.skillCd -= dt;",
    "  if (!save.auto) { u.moving = false; u.walkSpeed = 0; try { v5640AutoAiStep(dt, t); } catch (eAI0) {} return; }   /* v5.6.40: AUTO OFF → AI 완전 휴면(autoOn:false) */\n  try { v5640AutoAiStep(dt, t); } catch (eAI) { v56Err('autoAi', eAI); }\n  u.atkT -= dt; u.skillCd -= dt;", 1, 'step in updateLeaderBattle')

# ④ map switch → re-attach & resync mode (applyMap tail: after state.map = key ?) — hook where toast for map change happens:
rep("    else if (changed && key === 'winter_field') toast('🌨️ 백야의 설원 진입 — Lv.46~58', 'teal');\n",
    "    else if (changed && key === 'winter_field') toast('🌨️ 백야의 설원 진입 — Lv.46~58', 'teal');\n    try { if (changed) { v5640AutoAiAttach(); v5640AutoAiSyncMode(); } } catch (eAI2) {}   /* v5.6.40: 맵 전환 → AUTO AI nav 재부착(구 지도 히트맵은 mapVer 로 초기화) */\n", 1, 'reattach on map change')

# ⑤ 노출 API
rep("  A._dbg335 = () => ({ scene: scene, camera: camera });   /* v5.6.40 임시 진단용 — 2919 타원 원인 실측 후 제거 */\n",
    "  A.autoAi = () => { const ai = v5640AiInst(); if (!ai) return null; let h = null; try { h = ai.getHeatmap ? ai.getHeatmap(0.01) : null; } catch (e) {} return { mode: ai.getMode ? ai.getMode() : null, attached: !!ai.map, mapKey: ai.map ? ai.map.mapKey : null, mapVer: ai.map ? ai.map.mapVer : null, stats: ai.stats || null, last: state.lastAutoAi || null, attach: state.lastAutoAiAttach || null, heat: h ? { count: h.count, mapKey: h.mapKey, mapVer: h.mapVer, top: (h.entries || []).slice(0, 3) } : null, storageKey: ai.storageKey || null }; };\n", 1, 'api autoAi')

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
