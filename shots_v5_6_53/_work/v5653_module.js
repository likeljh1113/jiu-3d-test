/* ═════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · v5.6.53 — 레벨 계단 · 등대지기 Lv.25 문지기 · 심연의 봉인 열쇠 ·
   대교 해석적 보행 폴백/가드 · 각인 정령 아이콘 · 부활 yLift · 대교 CC0 앰비언스 · API
   (0 크레딧 · 인라인 모듈 · 정본 CONT 파일 무수정 · 런타임 오버레이)
   ═════════════════════════════════════════════════════════════════════════════ */
function v5646AuraOffRemainMs() { try { if (!save) return 0; return Math.max(0, (Number(save.seaReviveAuraOffUntil) || 0) - Date.now()); } catch (e) { return 0; } }
function v5646AuraRestOn() { return v5646AuraOffRemainMs() > 0; }

/* ── 1) 대교(v5.6.53) 해석적 보행 경계 — bake_20270102_new_bridge_v1 좌표 정본 ──
      난간 2직선: y 774.8 · 1481.5 mask px (v 0.32609 · 0.62353) · 광장 타원 c(0.4985, 0.5119) r(0.15030, 0.27646) */
function v5653BridgeShapeUV(u, v, marginU, marginV) {
  if (u == null || v == null) return false;
  var mU = marginU || 0, mV = marginV || 0;
  var vTop = 0.32609 + mV, vBot = 0.62353 - mV;
  if (v >= vTop && v <= vBot) return true;
  var du = (u - 0.4985) / (0.15030 - mU), dv = (v - 0.5119) / (0.27646 - mV);
  return (du * du + dv * dv) <= 1.0;
}
function v5653BridgeWalkAt(x, z, r) {
  r = (r == null) ? 0.13 : r;
  try {
    var u = worldToBgU(x), v = bgVFromZ(z); if (v == null) return false;
    /* 월드 반경 r → 마스크 uv 여유 (대교 월드 폭 = SPAN 22wu) */
    var span = (MAP_DIMS && MAP_DIMS.bridge && MAP_DIMS.bridge.SPAN) || 22;
    var mU = r / span, mV = (r * (15246 / 27104)) / span;
    if (!v5653BridgeShapeUV(u, v, mU, mV)) return false;
    if (!v5653BridgeShapeUV(worldToBgU(x + r), v, mU, mV)) return false;
    if (!v5653BridgeShapeUV(worldToBgU(x - r), v, mU, mV)) return false;
    var vz0 = bgVFromZ(z - r), vz1 = bgVFromZ(z + r);
    if (vz0 == null || vz1 == null) return false;
    if (!v5653BridgeShapeUV(u, vz0, mU, mV) || !v5653BridgeShapeUV(u, vz1, mU, mV)) return false;
    return true;
  } catch (e) { return true; }
}

(function () {
  var V5653 = { VER: 'v5.6.53' };
  state.v5653 = state.v5653 || { bootedAt: Date.now() };

  /* ─────────── 2) 레벨 계단 재편 (#91947 · #91962 · #91973 · #92004 · #92017 · #92030) ─────────── */
  try {
    var ED = ENEMY_DEFS;
    if (ED.orc) ED.orc.lv = 8;                 /* 오크 Lv.4 → 8 (섬 기본 계단) */
    if (ED.goblin_chief) ED.goblin_chief.lv = 10;   /* 고블린 족장 Lv.18 → 10 */
    if (ED.tomb_warden) ED.tomb_warden.lv = 24;     /* 지하묘지 15~25 상한 정리 (26 → 24) */
    if (ED.treasure_warden) ED.treasure_warden.lv = 25;   /* 28 → 25 */
    /* 등대지기 — 대교 입구 문지기 보스 Lv.25 확정 (#92030) · 기존 Lv.13 midBoss → gatekeeper 보스 */
    if (ED.lighthouse_keeper) {
      Object.assign(ED.lighthouse_keeper, {
        name: '등대지기', model: 'lighthouse_keeper', race: 'undead', lv: 25, levelRule: 'boss_level',
        hp: 8200, atk: 40, exp: 1100, lumen: 600, speed: 0.52, cd: 1.9, aggro: 9.8, range: 0.95, scale: 1.12,
        boss: true, midBoss: false, gatekeeper: true, passive: true, bossHalo: true,
        dot: '#7fd8ff', dotR: 9.6, tint: [0.96, 0.99, 1.0], emissive: 0x0a1a2a, emInt: 0.07, normalScale: 1.5,
        rim: { top: 0x8fd8ff, bottom: 0x1c3a6c, strength: 0.44, power: 2.2 }, aura: 0x6fb8ff, aura2: 0xffd25a
      });
    }
    if (typeof V5629_BOSS_LEVEL !== 'undefined') V5629_BOSS_LEVEL.lighthouse_keeper = [25, 0];   /* lv = max(E.lv 25, 25+0) = 25 고정 */
    /* 대륙 CONT 런타임 오버레이 — 정본 파일 무수정 */
    var CM = CONT && CONT.maps;
    if (CM && CM.island) {
      var IZ = {};
      (CM.island.zones || []).forEach(function (z) { IZ[z.id] = z; });
      function setZ(z, lvMin, lvMax, pool) { if (!z) return; z.lvMin = lvMin; z.lvMax = lvMax; if (pool) z.pool = pool; }
      setZ(IZ.pier_meadow, 1, 3, { slime: 480, goblin: 330, kobalt: 120, gold_slime: 4 });
      setZ(IZ.west_coast, 1, 2, { slime: 480, goblin: 260, kobalt: 90, gold_slime: 4 });
      setZ(IZ.goblin_cave, 3, 4, { goblin: 420, kobalt: 300, slime: 120, gold_slime: 4 });
      setZ(IZ.waterfall, 3, 5, { slime: 200, goblin: 250, kobalt: 446, gold_slime: 4 });
      setZ(IZ.bridge_meadow, 3, 5, { goblin: 400, kobalt: 336, slime: 120, gold_slime: 4 });
      setZ(IZ.kobold, 5, 6, { kobalt: 360, goblin: 200, orc: 180, poison_goblin: 40 });
      setZ(IZ.sanctuary, 5, 7, { kobalt: 340, goblin: 200, orc: 200, poison_goblin: 80, hard_slime: 60 });
      setZ(IZ.orc_forest, 7, 9, { orc: 520, goblin_chief: 80, poison_goblin: 140, mine_kobalt: 120, hard_slime: 60, elite_kobalt: 16 });
      setZ(IZ.mushroom, 8, 10, { orc: 240, poison_goblin: 200, hard_slime: 140, mine_kobalt: 160, goblin_chief: 70, elite_kobalt: 24 });
      setZ(IZ.fairy_falls, 9, 10, { orc: 200, hard_slime: 160, mine_kobalt: 180, goblin_chief: 70, elite_kobalt: 30, poison_goblin: 120 });
      /* 깊은 외곽/언데드 구역 — 최대 Lv.20 (스켈레톤 14 · 스켈레톤 병사 16 · 정예/상위 18~20) */
      setZ(IZ.ruins, 14, 17, { skeleton: 320, zombie: 260, skeleton_soldier: 170, ghoul: 60 });
      setZ(IZ.north_meadow, 18, 20, { skeleton_soldier: 260, ghoul: 220, elite_kobalt: 100, goblin_chief: 80, zombie: 80 });
    }
    if (CM && CM.bridge) {
      var BZ = {};
      (CM.bridge.zones || []).forEach(function (z) { BZ[z.id] = z; });
      if (BZ.br_west) { BZ.br_west.lvMin = 15; BZ.br_west.lvMax = 16; }
      if (BZ.br_midwest) { BZ.br_midwest.lvMin = 16; BZ.br_midwest.lvMax = 17; }
      if (BZ.br_plaza) { BZ.br_plaza.lvMin = 17; BZ.br_plaza.lvMax = 18; }
      if (BZ.br_mideast) { BZ.br_mideast.lvMin = 18; BZ.br_mideast.lvMax = 19; }
      if (BZ.br_east) { BZ.br_east.lvMin = 19; BZ.br_east.lvMax = 20; }
      /* 등대지기 배치 — C6 광장 북쪽 발코니 앞 (0.5000, 0.3620) · 심연의 첨탑(구 오만의 탑) 입구 문지기 */
      CM.bridge.bosses = [{ kind: 'lighthouse_keeper', name: '등대지기', role: 'gatekeeper_boss', zone: 'br_plaza', u: 0.5, v: 0.362 }];
    }
    /* ② 지하묘지 Lv.15 ~ Lv.25 (#92004) */
    if (typeof CATACOMB_ZONES !== 'undefined' && CATACOMB_ZONES.length >= 3) {
      var c3 = CATACOMB_ZONES[2], c2 = CATACOMB_ZONES[1], c1 = CATACOMB_ZONES[0];
      c3.lvMin = 15; c3.lvMax = 18; c3.pool = { skeleton: 250, zombie: 240, skeleton_soldier: 230, ghoul: 180, plague_zombie: 60 };
      c2.lvMin = 19; c2.lvMax = 22; c2.pool = { skeleton_soldier: 140, ghoul: 140, plague_zombie: 180, venom_ghoul: 200, skeleton_lancer: 200, cursed_knight: 16 };
      c1.lvMin = 23; c1.lvMax = 25; c1.pool = { ghoul: 80, plague_zombie: 120, venom_ghoul: 220, skeleton_lancer: 260, tomb_warden: 130, cursed_knight: 20, treasure_warden: 10 };
      state.v5653Levels = {
        island: (ISLAND_ZONES || []).map(function (z) { return { id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax }; }),
        bridge: (BRIDGE_ZONES || []).map(function (z) { return { id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax }; }),
        catacomb: CATACOMB_ZONES.map(function (z) { return { id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax }; })
      };
    }
  } catch (eLv53) { try { (window.__errors = window.__errors || []).push('v5653lv:' + (eLv53 && eLv53.message)); } catch (e2) {} }

  /* ─────────── 3) 등대지기 Lv.25 문지기 — Lv.25 미만 ??? 이름표 · 비선공/무적 · 봉인 안내 ─────────── */
  function v5653PlayerLv() { try { var c = (typeof compById === 'function') ? compById('karina') : null; return (c && c.lv) || 1; } catch (e) { return 1; } }
  function v5653GateSealed() { return v5653PlayerLv() < 25; }
  function v5653GateBoss() { try { for (var i = 0; i < enemies.length; i++) { var e = enemies[i]; if (e && !e._removed && e.enemyDef && e.enemyDef.gatekeeper && !e.dying) return e; } } catch (e) {} return null; }
  function v5653TowerInfo() {
    var key = !!(save && (save.v5653Tower && save.v5653Tower.key));
    return { tower: '심연의 첨탑', floor1: 'Lv.35+', lockLv: 35, keyName: '심연의 봉인 열쇠', keyOwned: key, keyAt: (save && save.v5653Tower && save.v5653Tower.keyAt) || null, gateBoss: '등대지기', gateLv: 25, towerLocked: !key || v5653PlayerLv() < 35 };
  }
  state.v5653Tower = state.v5653Tower || {};
  window.v5653TowerInfo = v5653TowerInfo;

  var _origRefreshPlateText = refreshPlateText;
  refreshPlateText = function (u) {
    _origRefreshPlateText.apply(this, arguments);
    try {
      if (u && u.isEnemy && u.enemyDef && u.enemyDef.gatekeeper && u.plateTop && v5653GateSealed()) {
        u.plateTop.innerHTML = '<span class="pl-lv">???</span><b>???</b>';
        var tw = 0; try { tw = u.plateTop.scrollWidth || 0; } catch (eT) {}
        u.plateW = Math.max(46, Math.ceil((tw || 46) / 2) + 4);
      }
    } catch (e) {}
  };
  var _origDealAllyHit = dealAllyHit;
  dealAllyHit = function (u, e, isSkill, dmgScale) {
    try { if (e && e.enemyDef && e.enemyDef.gatekeeper && v5653GateSealed()) { state.v5653GateBlocked = (state.v5653GateBlocked || 0) + 1; if (state.v5653GateBlocked === 1) toast('봉인된 문지기 — Lv.25 이상부터 도전할 수 있습니다', ''); return 0; } } catch (err) {}
    return _origDealAllyHit.apply(this, arguments);
  };
  var _origV5630ApplyDamage = (typeof v5630ApplyDamage === 'function') ? v5630ApplyDamage : null;
  if (_origV5630ApplyDamage) {
    v5630ApplyDamage = function (u, e, dmg, color, hex, opt) {
      try { if (e && e.enemyDef && e.enemyDef.gatekeeper && v5653GateSealed()) return 0; } catch (err) {}
      return _origV5630ApplyDamage.apply(this, arguments);
    };
  }
  var _origKillEnemy = killEnemy;
  killEnemy = function (e, killer) {
    var r = _origKillEnemy.apply(this, arguments);
    try {
      if (e && (e.kind === 'lighthouse_keeper' || e.variant === 'lighthouse_keeper' || (e.enemyDef && e.enemyDef.gatekeeper))) {
        if (!(save.v5653Tower && save.v5653Tower.key)) {
          save.v5653Tower = save.v5653Tower || {}; save.v5653Tower.key = true; save.v5653Tower.keyAt = Date.now(); save.v5653Tower.keyName = '심연의 봉인 열쇠';
          state.lastV5653KeyDrop = { at: Date.now(), name: '심연의 봉인 열쇠', tower: '심연의 첨탑 1F', floorLv: 'Lv.35+' };
          try { saveNow(); updateHud(); } catch (eS) {}
          try { toast('심연의 봉인 열쇠 획득 — 심연의 첨탑 1F (Lv.35+) 봉인이 열렸습니다', 'gold'); } catch (eT) {}
          try { spawnRing(e.x, e.z, 0xffd25a, 0.3, 2.4, 0.8, 0.04, 0.95); spawnPillar(e.x, e.z, 1.2, 0xffe9a8, 0.8, 0.3); } catch (eR) {}
        }
      }
    } catch (errK) {}
    return r;
  };

  /* ─────────── 4) 각인 정령 아이콘 (#91457) — 각인 완료 후 스킬 휠/도감 = 뽑힌 정령 개별 아이콘 ─────────── */
  function v5653SpiritElOf(c) { try { var S = (save && save.v5646Elemental) || {}; var r = S[c && c.id]; if (r && r.el) return r.el; } catch (e) {} return null; }
  window.v5653SpiritElOf = v5653SpiritElOf;
  var _origHeroSkillSlotsV53 = heroSkillSlots;
  heroSkillSlots = function (c, u) {
    var out = _origHeroSkillSlotsV53.apply(this, arguments) || [];
    try {
      if (c) { var el = v5653SpiritElOf(c); if (el) {
        for (var i = 0; i < out.length; i++) {
          if (out[i] && out[i].id === 'spirit_summon') {
            out[i].icon = 'assets/icons/icon_spirit_' + el + '.webp?v=5653';
            out[i].spiritEl = el;
            out[i].tip = (out[i].tip || '') + ' · 각인 ' + (((window.JIU_V5646_CONFIG || {}).EL_KO || {})[el] || el);
          }
        }
      } }
    } catch (e) {}
    return out;
  };
  function v5653SyncSpiritIcon() {
    var el = null;
    try { for (var i = 0; i < partyUnits.length; i++) { var u = partyUnits[i]; var e1 = v5653SpiritElOf(u && u.comp); if (e1) { el = e1; break; } } } catch (e) {}
    if (!el) { try { var own = (save && save.owned) || []; for (var j = 0; j < own.length; j++) { var e2 = v5653SpiritElOf(own[j]); if (e2) { el = e2; break; } } } catch (e) {} }
    var url = el ? ('assets/icons/icon_spirit_' + el + '.webp?v=5653') : 'assets/icons/icon_spirit_summon.webp?v=5653';
    try {
      var sk = (typeof V5631_BY_ID !== 'undefined') ? V5631_BY_ID['spirit_summon'] : null;
      if (sk && sk.icon !== url) { sk.icon = url; if (V5631_ALL) V5631_ALL.forEach(function (s) { if (s && s.id === 'spirit_summon') s.icon = url; }); state.v5653SpiritIcon = { el: el, url: url, at: Date.now() }; }
      var skS = null;
    } catch (e) {}
    return { el: el, url: url };
  }

  /* ─────────── 5) 부활 동료 yLift (#91874) — 0~0.9s 대기 → 0.9~1.7s 상승(0.8~1.1m) → 1.7~2.8s 착지 ─────────── */
  var WU_PER_M = 1 / 2.56;
  function v5653LiftHeightWu(sec, seed) {
    var H = (0.86 + ((seed || 0) % 3) * 0.09) * WU_PER_M;   /* 0.86 ~ 1.04 m */
    if (sec < 0.9) return 0;
    if (sec < 1.7) { var a = (sec - 0.9) / 0.8; a = a * a * (3 - 2 * a); return H * a; }
    if (sec < 2.8) { var b = (sec - 1.7) / 1.1; b = b * b * (3 - 2 * b); return H * (1 - b); }
    return 0;
  }
  window.v5653LiftHeightWu = v5653LiftHeightWu;
  var _origAnimateUnitV53 = animateUnit;
  animateUnit = function (u, dt, t) {
    var r = _origAnimateUnitV53.apply(this, arguments);
    try {
      if (u && u.v5653Lift) {
        var now = (typeof performance !== 'undefined' ? performance.now() : Date.now());
        var sec = (now - u.v5653Lift.t0) / 1000;
        if (sec >= 2.8) { delete u.v5653Lift; }
        else { var y = v5653LiftHeightWu(sec, u.id || 0); if (y > 0) { u.inner.position.y = (u.inner.position.y || 0) + y; u.v5653Lift.sec = +sec.toFixed(3); u.v5653Lift.yM = +(y * 2.56).toFixed(3); } }
      }
    } catch (eL) {}
    return r;
  };

  /* ─────────── 6) 대교 보행 가드 — 파티·소환수·정령·몹 walk=0 즉시 스냅 (매 0.2s) ─────────── */
  var _stamp = 0;
  function v5653BridgeGuardSweep() {
    if (state.map !== 'bridge' || !ISLAND_MASK_ROWS) return;
    _stamp++;
    var list = [];
    try { for (var i = 0; i < partyUnits.length; i++) list.push(partyUnits[i]); } catch (e) {}
    try { if (state.summonUnits) for (var i2 = 0; i2 < state.summonUnits.length; i2++) list.push(state.summonUnits[i2]); } catch (e) {}
    try { if (state.v5646Spirits) for (var i3 = 0; i3 < state.v5646Spirits.length; i3++) { var sp = state.v5646Spirits[i3]; if (sp && sp.unit) list.push(sp.unit); } } catch (e) {}
    try { for (var i4 = 0; i4 < enemies.length; i4++) list.push(enemies[i4]); } catch (e) {}
    var checked = 0, bad = 0, fixed = 0;
    for (var k = 0; k < list.length; k++) {
      var u = list[k]; if (!u || u.alive === false || u.dying || u._removed) continue;
      if (u.v5653GuardStamp === _stamp) continue; u.v5653GuardStamp = _stamp;
      var skip = false; try { skip = !!(u.isEnemy && (u._returning)); } catch (e) {}
      if (skip) continue;
      checked++;
      var off = false;
      try { off = islandMaskValueAt(u.x, u.z) === 0; } catch (e) {}
      if (!off) { try { off = islandMaskBlocked(u.x, u.z, 0.05); } catch (e) {} }
      if (off) {
        bad++;
        var nw = null;
        try { nw = (typeof navNearestOpenWorld === 'function') ? navNearestOpenWorld(u.x, u.z) : null; } catch (e) {}
        if (!nw || !isFinite(nw.x) || Math.abs(nw.x) > 1e6 || (nw.x === 0 && nw.z === 0)) { try { nw = nearestWalkableWorld(u.x, u.z); } catch (e) {} }
        if (nw && isFinite(nw.x) && isFinite(nw.z)) {
          u.x = nw.x; u.z = nw.z;
          if (u.isEnemy) { u.homeX = nw.x; u.homeZ = nw.z; u.target = null; }
          u.v5653GuardSnap = (u.v5653GuardSnap || 0) + 1; fixed++;
        }
      }
    }
    var G = state.v5653BridgeGuard = state.v5653BridgeGuard || { sweeps: 0, checks: 0, bad: 0, fixed: 0, lastAt: 0 };
    G.sweeps++; G.checks += checked; G.bad += bad; G.fixed += fixed; G.lastAt = Date.now();
    if (bad) G.lastBad = { at: Date.now(), bad: bad, fixed: fixed };
  }

  /* ─────────── 7) 카리나 「영혼 수확」 룬 VFX 훅 ─────────── */
  window.v5653KarinaRuneVfx = function (u, x, z) {
    try {
      var api = window.JIU_SEA_PETAL_REVIVE_VFX; if (!api || typeof api.play !== 'function' || !state._v5653FxAttached) return null;
      var h = api.play({ mode: 'karina_rune', x: (u ? u.x : x), z: (u ? u.z : z), sigilX: x, sigilZ: z, sigilRadiusM: 2.4, targetY: 1.05 });
      state.lastV5653KarinaRune = { at: Date.now(), sx: +(+x).toFixed(3), sz: +(+z).toFixed(3), hx: u ? +u.x.toFixed(3) : null, hz: u ? +u.z.toFixed(3) : null, id: h && h.id };
      return h;
    } catch (e) { return null; }
  };

  /* ─────────── 8) 메인 tick ─────────── */
  var _tGuard = 0, _tSeal = 0, _tSealToast = 0, _tNear = 0, _tSpirit = 0, _tPost = 0;
  window.v5653Tick = function (dt, t) {
    dt = Number(dt) || 0;
    /* VFX attach (1회) + 카메라 방위각 + tick */
    try {
      var api = window.JIU_SEA_PETAL_REVIVE_VFX;
      if (api) {
        if (!state._v5653FxAttached && typeof scene !== 'undefined' && scene && typeof camera !== 'undefined' && camera) {
          api.attach({ scene: scene, wuPerM: WU_PER_M, camAz: Math.atan2(camera.position.x, camera.position.z) });
          state._v5653FxAttached = true;
        }
        if (state._v5653FxAttached) {
          try { api.setCameraAzimuth(Math.atan2(camera.position.x, camera.position.z)); } catch (eA) {}
          api.tick(dt);
        }
      }
    } catch (eFx) {}

    /* 대교: 해석적 가드 스윕 + 앰비언스 거리 크로스페이드 + 문지기 봉인/안내 */
    if (state.map === 'bridge') {
      _tGuard += dt;
      if (_tGuard >= 0.2) { _tGuard = 0; try { v5653BridgeGuardSweep(); } catch (eG) {} }
      _tNear += dt;
      if (_tNear >= 0.25) {
        _tNear = 0;
        try {
          if (typeof BRIDGE_AMBIENCE !== 'undefined' && BRIDGE_AMBIENCE && typeof BRIDGE_AMBIENCE.setNear === 'function' && karinaUnit) {
            var v = bgVFromZ(karinaUnit.z); var near = 1;
            if (v != null) {
              var du = (worldToBgU(karinaUnit.x) - 0.4985) / 0.15030, dv = (v - 0.5119) / 0.27646, rp = Math.sqrt(du * du + dv * dv);
              near = rp < 1.0 ? Math.max(0, Math.min(1, (rp - 0.45) / 0.55)) : Math.max(0, Math.min(1, Math.abs(v - 0.4748) / 0.1487));
            }
            BRIDGE_AMBIENCE.setNear(near);
          }
        } catch (eN) {}
      }
    }
    /* 문지기 봉인 상태 동기화 (0.3s) */
    _tSeal += dt; if (_tSeal >= 0.3) {
      _tSeal = 0;
      try {
        var gb = v5653GateBoss();
        if (gb) {
          var sealed = v5653GateSealed();
          if (gb._v5653Sealed !== sealed) { gb._v5653Sealed = sealed; try { refreshPlateText(gb); } catch (eR) {} }
          if (sealed) { gb.hp = gb.hpMax; gb.passive = true; gb.provoked = false; gb.target = null; gb.attackT = -1; gb._casting = 0; gb._teleCd = 1.5; }
          else if (karinaUnit && Math.hypot(karinaUnit.x - gb.x, karinaUnit.z - gb.z) < 5.2 && !gb.provoked) { gb.provoked = true; }
          /* 접근 안내 (Lv.25 미만 · 12초 쿨) */
          if (sealed && karinaUnit && Math.hypot(karinaUnit.x - gb.x, karinaUnit.z - gb.z) < 3.4) {
            var nowms = Date.now();
            if (nowms - _tSealToast > 12000) { _tSealToast = nowms; try { toast('봉인된 문지기 등대지기 — Lv.25 이상부터 도전할 수 있습니다 · 심연의 첨탑 1F는 Lv.35+', ''); } catch (eT) {} }
          }
        }
      } catch (eS) {}
    }
    /* 각인 정령 아이콘 동기화 (0.5s) */
    _tSpirit += dt; if (_tSpirit >= 0.5) { _tSpirit = 0; try { v5653SyncSpiritIcon(); } catch (eSp) {} }
    /* 부활 휴식 종료 시 UI/HUD 갱신 (1s) */
    _tPost += dt; if (_tPost >= 1.0) {
      _tPost = 0;
      try {
        var was = state._v5653RestOn;
        var nowOn = v5646AuraRestOn();
        if (was !== nowOn) { state._v5653RestOn = nowOn; if (!nowOn && was === true) { try { state.seaAuraFade = 1; } catch (eF) {} try { toast('성역 장판 휴식 종료 — 성역이 다시 켜집니다', 'teal'); } catch (eT2) {} try { saveNow(); updateHud(); } catch (eU) {} } }
      } catch (eP) {}
    }
  };

  /* ─────────── 9) 검증 API ─────────── */
  function v5653Info() {
    var G = state.v5653BridgeGuard || null;
    return {
      ver: V5653.VER,
      levels: state.v5653Levels || null,
      minLv: (window.JIU_V5651_CONFIG && window.JIU_V5651_CONFIG.MAP_MIN_LV) ? window.JIU_V5651_CONFIG.MAP_MIN_LV : null,
      boss: (function () { var gb = v5653GateBoss(); return gb ? { kind: gb.kind, name: gb.enemyDef.name, lv: gb.enemyLvl, x: +gb.x.toFixed(2), z: +gb.z.toFixed(2), sealed: !!gb._v5653Sealed, hp: gb.hp, hpMax: gb.hpMax, atk: gb.atk, passive: gb.passive } : null; })(),
      gateSealed: v5653GateSealed(), gateBlocked: state.v5653GateBlocked || 0,
      tower: v5653TowerInfo(),
      bridgeGuard: G, bridgeSpan: (MAP_DIMS && MAP_DIMS.bridge) ? MAP_DIMS.bridge.SPAN : null,
      bridgeGuardFallbackActive: (state.map === 'bridge' && (maskMapKey !== 'bridge' || !ISLAND_MASK_ROWS)),
      spiritIcon: state.v5653SpiritIcon || null,
      aura: { rest: v5646AuraRestOn(), remainMs: v5646AuraOffRemainMs(), offUntil: (save && Number(save.seaReviveAuraOffUntil)) || 0, fade: (state.seaAuraFade == null ? 1 : state.seaAuraFade) },
      reviveFx: { attached: !!state._v5653FxAttached, active: (window.JIU_SEA_PETAL_REVIVE_VFX && window.JIU_SEA_PETAL_REVIVE_VFX.activeCount) ? window.JIU_SEA_PETAL_REVIVE_VFX.activeCount() : 0, last: state.lastV5653ReviveFx || null },
      lastSeaRevive: state.lastV5646SeaRevive || null,
      lastKeyDrop: state.lastV5653KeyDrop || null,
      ambience: (typeof BRIDGE_AMBIENCE !== 'undefined' && BRIDGE_AMBIENCE) ? { mapOn: !!BRIDGE_AMBIENCE.mapOn, near: BRIDGE_AMBIENCE.near, plays: BRIDGE_AMBIENCE.plays || 0, loaded: !!(BRIDGE_AMBIENCE.buf && BRIDGE_AMBIENCE.buf.ocean && BRIDGE_AMBIENCE.buf.chains), failed: BRIDGE_AMBIENCE.failed || {} } : null,
      wheel: (typeof window.v5652WheelSnapshot === 'function') ? window.v5652WheelSnapshot() : null,
      xray: { loaded: !!ISLAND_SHADE_ROWS, shadeAtBoss: (typeof islandShadeAt === 'function' && enemies && enemies.length) ? null : null }
    };
  }
  var API = { VER: V5653.VER, info: v5653Info, towerInfo: v5653TowerInfo, gateSealed: v5653GateSealed, spiritElOf: v5653SpiritElOf,
    bridgeWalkAt: v5653BridgeWalkAt, shapeUV: v5653BridgeShapeUV, liftHeightWu: v5653LiftHeightWu, guardSweep: function () { try { v5653BridgeGuardSweep(); return state.v5653BridgeGuard || null; } catch (e) { return null; } },
    forceKey: function () { try { save.v5653Tower = { key: true, keyAt: Date.now(), keyName: '심연의 봉인 열쇠' }; saveNow(); return v5653TowerInfo(); } catch (e) { return null; } },
    clearAuraOff: function () { try { save.seaReviveAuraOffUntil = 0; state.seaAuraFade = 1; saveNow(); return v5653Info().aura; } catch (e) { return null; } },
    setAuraOff: function (ms) { try { save.seaReviveAuraOffUntil = Date.now() + (Number(ms) || 7200000); saveNow(); return v5653Info().aura; } catch (e) { return null; } } };
  window.__JIU_V5653__ = API;
  function v53Attach() { try { if (window.__JIU3D__) window.__JIU3D__.v5653 = API; } catch (e) {} }
  v53Attach(); setTimeout(v53Attach, 0); setTimeout(v53Attach, 600); setTimeout(v53Attach, 2000);
})();
