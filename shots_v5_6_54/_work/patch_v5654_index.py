#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.54 index.html 패치 — ① 카리나 AAA 마법진 각인 스윕 (36룬 0.26~0.30m · 영혼 연기 1콜)
② ① 태초의 섬 재회 대사 40줄  ③ 버전/캐시 ?v=5654.

기준: origin/gh-pages 5f80028 (v5.6.53)
"""
import io, os

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
IDX = ROOT + '/index.html'
MOD = ROOT + '/shots_v5_6_54/_work/karina_circle_sweep_vfx_v5654.js'

s = open(IDX, encoding='utf-8').read()
orig_len = len(s)


def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, ('count', c, 'expected', cnt, '::', old[:120])
    s = s.replace(old, new)


# ── 1) 캐시 버스터 ?v=5653 → ?v=5654 ─────────────────────────────────────────
n_v = s.count('?v=5653')
s = s.replace('?v=5653', '?v=5654')
print('cachebuster ?v=5653 -> ?v=5654 :', n_v)
assert s.count('?v=5653') == 0

# ── 2) 타이틀·배지·버전 v5.6.53 → v5.6.54 ────────────────────────────────────
rep('<title>《JIU ONLINE》 3D · v5.6.53 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.54 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.53</span>', '<span class="hud-badge">3D · v5.6.54</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.53</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.54</div>')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.53 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.53 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.54 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.54 · ' + label);")
rep("    VER: 'v5.6.53',", "    VER: 'v5.6.54',")
rep("  var V5653 = { VER: 'v5.6.53' };", "  var V5653 = { VER: 'v5.6.54' };")

# ── 3) 재회 대사 40줄 데이터 스크립트 태그 ───────────────────────────────────
rep('<script src="assets/jiu3d_dialogue_pack_v5652_spirit_town.js?v=5654"></script>',
    '<script src="assets/jiu3d_dialogue_pack_v5652_spirit_town.js?v=5654"></script>\n<script src="assets/jiu3d_island_reunion_chatter_v5654.js?v=5654"></script>')

# ── 4) v5653KarinaRuneVfx 를 새 AAA 마법진 모듈로 교체 ──────────────────────
old_hook = """  /* ─────────── 7) 카리나 「영혼 수확」 룬 VFX 훅 ─────────── */
  window.v5653KarinaRuneVfx = function (u, x, z) {
    try {
      var api = window.JIU_SEA_PETAL_REVIVE_VFX; if (!api || typeof api.play !== 'function' || !state._v5653FxAttached) return null;
      var h = api.play({ mode: 'karina_rune', x: (u ? u.x : x), z: (u ? u.z : z), sigilX: x, sigilZ: z, sigilRadiusM: 2.4, targetY: 1.05 });
      state.lastV5653KarinaRune = { at: Date.now(), sx: +(+x).toFixed(3), sz: +(+z).toFixed(3), hx: u ? +u.x.toFixed(3) : null, hz: u ? +u.z.toFixed(3) : null, id: h && h.id };
      return h;
    } catch (e) { return null; }
  };"""
new_hook = """  /* ─────────── 7) 카리나 「영혼 수확」 룬 VFX 훅 — v5.6.54 AAA 마법진 각인 스윕 + 36룬 상승·연기·흡수 ─────────── */
  window.v5653KarinaRuneVfx = function (u, x, z) {
    try {
      var api = window.JIU_KARINA_CIRCLE_SWEEP_VFX;
      if (!api || typeof api.play !== 'function' || !state._v5654SweepAttached) return null;
      var h = api.play({
        x: (u ? u.x : x), z: (u ? u.z : z),
        sigilX: x, sigilZ: z,
        sigilRadiusM: KARINA_HARVEST.radius,   /* ★ 1.90m — 판정 반경 정합 (구 2.4 금지) */
        targetY: 1.05,
        onStage: function (k, tt) { state.lastV5654KarinaStage = { at: Date.now(), stage: k, t: +(+tt).toFixed(3), id: h && h.id }; },
        onComplete: function (r) { state.lastV5654KarinaSweep = r; }
      });
      state.lastV5653KarinaRune = { at: Date.now(), sx: +(+x).toFixed(3), sz: +(+z).toFixed(3), hx: u ? +u.x.toFixed(3) : null, hz: u ? +u.z.toFixed(3) : null, id: h && h.id, v5654: true };
      state.lastV5654KarinaLaunch = { at: Date.now(), sx: +(+x).toFixed(3), sz: +(+z).toFixed(3), sigilRadiusM: KARINA_HARVEST.radius, count: h ? h.count : null, id: h && h.id };
      return h;
    } catch (e) { return null; }
  };"""
rep(old_hook, new_hook)

# ── 5) v5653Tick — 새 VFX attach/카메라/tick + 재회 대사 tick ────────────────
old_tick = """        if (state._v5653FxAttached) {
          try { api.setCameraAzimuth(Math.atan2(camera.position.x, camera.position.z)); } catch (eA) {}
          api.tick(dt);
        }
      }
    } catch (eFx) {}
"""
new_tick = """        if (state._v5653FxAttached) {
          try { api.setCameraAzimuth(Math.atan2(camera.position.x, camera.position.z)); } catch (eA) {}
          api.tick(dt);
        }
      }
    } catch (eFx) {}
    /* v5.6.54: 카리나 「영혼 수확」 AAA 마법진 각인 스윕 드롭인 attach(1회) + 카메라 방위각 + tick */
    try {
      var api54 = window.JIU_KARINA_CIRCLE_SWEEP_VFX;
      if (api54) {
        if (!state._v5654SweepAttached && typeof scene !== 'undefined' && scene && typeof camera !== 'undefined' && camera) {
          api54.attach({ scene: scene, wuPerM: WU_PER_M, sigilUrl: 'assets/vfx/karina_soul_circle.webp?v=5654', camAz: Math.atan2(camera.position.x, camera.position.z) });
          state._v5654SweepAttached = true;
        }
        if (state._v5654SweepAttached) {
          try { api54.setCameraAzimuth(Math.atan2(camera.position.x, camera.position.z)); } catch (eA54) {}
          api54.tick(dt);
        }
      }
    } catch (eFx54) {}
    /* v5.6.54: ① 태초의 섬 재회 대사 40줄 — 베스·톰·보브·아린·이린·세아·카리나 (novice/lighthouse/tower_return) */
    try { if (typeof window.v5654ReunionTick === 'function') window.v5654ReunionTick(dt, t); } catch (eRu54) {}
"""
rep(old_tick, new_tick)

# ── 6) v5628HarvestCast — 구 v5628RuneRing 중복 재생 금지 (새 스윕이 뜨면 스킵) ──
old_h = """  try { if (typeof window.v5653KarinaRuneVfx === 'function') window.v5653KarinaRuneVfx(u, x, z); } catch (eKR53) {}   /* v5.6.53 #91604: 바닥 룬 각인 → 상승 → 휘날림 → 카리나 흡수 */"""
new_h = """  let _v5654SweepH = null;
  try { if (typeof window.v5653KarinaRuneVfx === 'function') _v5654SweepH = window.v5653KarinaRuneVfx(u, x, z); } catch (eKR53) {}   /* v5.6.54: AAA 마법진 각인 스윕 + 36룬 상승·연기·흡수 (구 v5628RuneRing·karina_rune 중복 재생 금지) */"""
rep(old_h, new_h)

old_ring = """  const runes = v5628RuneRing({ x: x, z: z, radiusWu: V5628.KARINA_RUNE_RADIUS, glyphW: V5628.KARINA_RUNE_W, glyphD: V5628.KARINA_RUNE_D, n: V5628.KARINA_RUNES, start: 0.05, step: 0.028, revealDur: 0.075, chargeAt: 0.165, chargeStep: 0.022, recallAt: 0.325, recallDur: 0.20, fadeStart: 0.80, fadeEnd: 1.05, y: 0.034 });"""
new_ring = """  const runes = _v5654SweepH ? null : v5628RuneRing({ x: x, z: z, radiusWu: V5628.KARINA_RUNE_RADIUS, glyphW: V5628.KARINA_RUNE_W, glyphD: V5628.KARINA_RUNE_D, n: V5628.KARINA_RUNES, start: 0.05, step: 0.028, revealDur: 0.075, chargeAt: 0.165, chargeStep: 0.022, recallAt: 0.325, recallDur: 0.20, fadeStart: 0.80, fadeEnd: 1.05, y: 0.034 });   /* v5.6.54: 새 AAA 스윕이 재생되면 구 룬 링(9개)은 중복 재생 금지 */"""
rep(old_ring, new_ring)

old_assign = """runeReveal: Array.from({ length: V5628.KARINA_RUNES }, (_, i) => +runes.revealAt(i).toFixed(3)), runeCharge: Array.from({ length: V5628.KARINA_RUNES }, (_, i) => +runes.chargeAt(i).toFixed(3)), runeRecall: Array.from({ length: V5628.KARINA_RUNES }, (_, i) => +runes.recallAt(i).toFixed(3)),
    streams: streams, flipId: flip ? flip.id : null, decalId: decal ? decal.id : null, runeId: runes ? runes.id : null });"""
new_assign = """runeReveal: runes ? Array.from({ length: V5628.KARINA_RUNES }, (_, i) => +runes.revealAt(i).toFixed(3)) : [], runeCharge: runes ? Array.from({ length: V5628.KARINA_RUNES }, (_, i) => +runes.chargeAt(i).toFixed(3)) : [], runeRecall: runes ? Array.from({ length: V5628.KARINA_RUNES }, (_, i) => +runes.recallAt(i).toFixed(3)) : [],
    streams: streams, flipId: flip ? flip.id : null, decalId: decal ? decal.id : null, runeId: runes ? runes.id : null, v5654Sweep: _v5654SweepH ? { id: _v5654SweepH.id, count: _v5654SweepH.count, sigilRadiusM: _v5654SweepH.sigilRadiusM, drawCalls: 5 } : null, runeRingSuppressed: !!_v5654SweepH });"""
rep(old_assign, new_assign)

# ── 7) AAA 마법진 모듈 인라인 (sea_petal_revive_vfx 뒤 · v5.6.53 모듈 앞) ────
mod = open(MOD, encoding='utf-8').read()
anchor = """  root.JIU_SEA_PETAL_REVIVE_VFX = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);
"""
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + '\n\n/* ═══ v5.6.54 인라인 드롭인 — 카리나 「영혼 수확」 AAA 마법진 각인 스윕 + 36룬(0.26~0.30m) + 영혼 연기 1콜 (#92300 · #92313) ═══ */\n' + mod + '\n')

# ── 8) v5.6.54 통합 모듈 (재회 대사 40줄 트리거·버블·검증 API) ────────────────
reunion_mod = r"""
/* ═════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · v5.6.54 — ① 태초의 섬 재회 대사 40줄 (베스·톰·보브 · 아린·이린·세아·카리나)
   · 데이터: assets/jiu3d_island_reunion_chatter_v5654.js (window.JIU3D_ISLAND_REUNION_CHATTER_40)
   · band 우선순위: tower_return(Lv.35+ · 봉인 열쇠/첨탑 이력) > lighthouse(등대지기 격파 후 · 열쇠 보유 · Lv.35 미만) > novice(Lv.1~10)
   · locationKey: taecho_town(① 태초 마을) / br_plaza(대교 C6 광장) / silver_city(③ 백은 대도시)
   · 화자: 마을 NPC(베스·톰·보브·이린)는 그 자리에 있을 때만 · 동료(아린·세아·카리나)는 파티 동행 중일 때만
   · pickNoRepeat: 같은 화자의 직전 대사 회피 · 안 본 줄 우선 · 결정적 순환(Math.random 0) · 0 크레딧
   ═════════════════════════════════════════════════════════════════════════════ */
(function () {
  var V5654 = { VER: 'v5.6.54' };
  state.v5654 = state.v5654 || { bootedAt: Date.now() };

  var RP = (typeof window !== 'undefined' && window.JIU3D_ISLAND_REUNION_CHATTER_40) ? window.JIU3D_ISLAND_REUNION_CHATTER_40 : { lines: [] };
  var RL = RP.lines || [];
  var BAND_PRIORITY = ['tower_return', 'lighthouse', 'novice'];

  function v54Lv() { try { var c = (typeof compById === 'function') ? compById('karina') : null; return (c && c.lv) || 1; } catch (e) { return 1; } }
  function v54KeyOwned() { try { return !!(save && save.v5653Tower && save.v5653Tower.key); } catch (e) { return false; } }
  function v54Store() {
    try {
      if (!save) return null;
      if (!save.v5654Reunion || typeof save.v5654Reunion !== 'object' || Array.isArray(save.v5654Reunion)) save.v5654Reunion = { seen: {}, lastBy: {}, picked: 0, lastId: null, lastAt: 0, byBand: {} };
      var R = save.v5654Reunion;
      if (!R.seen || typeof R.seen !== 'object') R.seen = {};
      if (!R.lastBy || typeof R.lastBy !== 'object') R.lastBy = {};
      if (!R.byBand || typeof R.byBand !== 'object') R.byBand = {};
      return R;
    } catch (e) { return null; }
  }
  function v54TowerSeen() { try { var R = v54Store(); return !!(R && R.towerSeen); } catch (e) { return false; } }

  /* band 결정 — 높은 priority(tower_return > lighthouse > novice)가 이긴다 */
  function v54Band() {
    var lv = v54Lv(), key = v54KeyOwned();
    if (lv >= 35 && (key || v54TowerSeen())) return 'tower_return';   /* Lv.35~55 심연의 첨탑 도전자 귀환 */
    if (key && lv < 35) return 'lighthouse';                          /* 등대지기 격파 후 — 「심연의 봉인 열쇠」 보유 · Lv.35 미만 */
    if (lv >= 1 && lv <= 10) return 'novice';                         /* Lv.1~10 신입 — ① 태초 마을 첫 만남 */
    return null;
  }
  function v54LocationKey() {
    try {
      var mk = state.map;
      if (mk === 'island') {
        var sz = (typeof safeZoneAtWorld === 'function' && karinaUnit) ? safeZoneAtWorld(karinaUnit.x, karinaUnit.z) : null;
        if (sz && sz.id === 'taecho_town') return 'taecho_town';
        return null;
      }
      if (mk === 'bridge') {
        var z = (typeof zoneAtWorld === 'function' && karinaUnit) ? zoneAtWorld(karinaUnit.x, karinaUnit.z) : null;
        if ((z && z.id === 'br_plaza') || (state.zoneDef && state.zoneDef.id === 'br_plaza')) return 'br_plaza';
        return null;
      }
      if (mk === 'silver_citadel') {
        var sz2 = (typeof safeZoneAtWorld === 'function' && karinaUnit) ? safeZoneAtWorld(karinaUnit.x, karinaUnit.z) : null;
        if (sz2 && sz2.id === 'silver_city') return 'silver_city';
        if (state.zoneDef && state.zoneDef.id === 'silver_city') return 'silver_city';
        return null;
      }
    } catch (e) {}
    return null;
  }
  function v54NpcPresent(npcId) {
    try {
      if (!npcId || typeof townNpcs === 'undefined' || !townNpcs) return null;
      for (var i = 0; i < townNpcs.length; i++) { var a = townNpcs[i]; if (a && a.def && a.def.id === npcId && a.root && a.root.visible) return a; }
    } catch (e) {}
    return null;
  }
  function v54CompanionUnit(cid) {
    try {
      for (var i = 0; i < partyUnits.length; i++) { var u = partyUnits[i]; if (u && u.alive && u.comp && (u.comp.id === cid || u.comp.key === cid)) return u; }
    } catch (e) {}
    return null;
  }
  function v54Candidates(band, locKey) {
    var out = [];
    if (!band || !locKey) return out;
    for (var i = 0; i < RL.length; i++) {
      var l = RL[i];
      if (!l || l.band !== band || l.locationKey !== locKey) continue;
      if (l.speakerType === 'npc') { if (!v54NpcPresent(l.npcId || l.characterId)) continue; }
      else { if (!v54CompanionUnit(l.characterId)) continue; }
      out.push(l);
    }
    return out;
  }
  /* pickNoRepeat — 같은 화자의 직전 대사 회피 · 안 본 줄 우선 · 결정적 순환 */
  function v54Pick(band, locKey, opts) {
    var R = v54Store(); if (!R) return null;
    var cands = v54Candidates(band || v54Band(), locKey || v54LocationKey());
    if (!cands.length) return null;
    var lastBy = R.lastBy || {}, seen = R.seen || {};
    var pool = cands.filter(function (l) { return lastBy[l.characterId] !== l.id; });
    if (!pool.length) pool = cands;
    var fresh = pool.filter(function (l) { return !seen[l.id]; });
    var list = fresh.length ? fresh : pool;
    var n = (Number(R.picked) || 0);
    if (opts && opts.advance === false) return list[n % list.length];
    var pick = list[n % list.length];
    R.picked = n + 1;
    return pick;
  }

  /* NPC 말풍선 — 전용 레이어(#v5654ReunionLayer) 재사용 .bubble 스타일 · NPC 머리 위 추적 */
  var v54Bub = { layer: null, el: null, npcId: null, until: 0, pos: null };
  function v54EnsureLayer() {
    if (v54Bub.layer && v54Bub.layer.parentNode) return v54Bub.layer;
    try {
      var d = document.createElement('div');
      d.id = 'v5654ReunionLayer';
      d.style.cssText = 'position:fixed;inset:0;z-index:6;pointer-events:none;overflow:hidden';
      document.body.appendChild(d);
      v54Bub.layer = d;
    } catch (e) {}
    return v54Bub.layer;
  }
  function v54ShowNpcBubble(l) {
    try {
      var layer = v54EnsureLayer(); if (!layer) return;
      if (!v54Bub.el) { var el = document.createElement('div'); el.className = 'bubble v5654-reunion'; el.setAttribute('aria-hidden', 'true'); layer.appendChild(el); v54Bub.el = el; }
      var html = '<b>' + escHtml(l.characterName) + '</b>' + escHtml(l.text);
      if (v54Bub.el._h !== html) { v54Bub.el.innerHTML = html; v54Bub.el._h = html; }
      v54Bub.npcId = l.npcId || l.characterId;
      v54Bub.until = performance.now() + 3800;
      v54Bub.el.classList.add('on');
      v54BubbleTick();
    } catch (e) {}
  }
  function v54BubbleTick() {
    try {
      var el = v54Bub.el; if (!el) return;
      var nowP = performance.now();
      if (nowP > v54Bub.until || !state.playing || state.view !== 'battle') { if (el.classList.contains('on')) el.classList.remove('on'); v54Bub.npcId = null; v54Bub.pos = null; return; }
      var a = v54NpcPresent(v54Bub.npcId);
      if (!a) { if (el.classList.contains('on')) el.classList.remove('on'); v54Bub.pos = null; return; }
      tmpV.set(a.x, (a.topY || 0.7) + 0.02, a.z).project(camera);
      if (tmpV.z > 1 || tmpV.z < -1) { el.classList.remove('on'); return; }
      var W = innerWidth, H = innerHeight;
      var hw = (el.offsetWidth || 140) / 2, hh = (el.offsetHeight || 30);
      var px = clamp((tmpV.x * 0.5 + 0.5) * W, hw + 6, W - hw - 6);
      var py = clamp((-tmpV.y * 0.5 + 0.5) * H - 34, hh + 60, H - 120);
      var tf = 'translate(' + px.toFixed(1) + 'px,' + py.toFixed(1) + 'px) translate(-50%,-100%)';
      if (el._tf !== tf) { el.style.transform = tf; el._tf = tf; }
      v54Bub.pos = { x: +px.toFixed(1), y: +py.toFixed(1) };
      if (!el.classList.contains('on')) el.classList.add('on');
    } catch (e) {}
  }

  function v54Emit(l, via) {
    if (!l) return null;
    var R = v54Store();
    if (R) {
      R.seen[l.id] = Date.now(); R.lastBy[l.characterId] = l.id; R.lastId = l.id; R.lastAt = Date.now();
      R.byBand[l.band] = (R.byBand[l.band] || 0) + 1;
      try { saveNow(); } catch (eS) {}
    }
    var nowP = performance.now();
    var rec = { at: Date.now(), id: l.id, band: l.band, bandLabel: l.bandLabel || null, characterId: l.characterId, who: l.characterName || l.characterId,
      text: l.text, speakerType: l.speakerType, npcId: l.npcId || null, mood: l.mood || null, locationKey: l.locationKey, via: via || 'tick' };
    state.lastV5654Reunion = rec;
    state.v5654ReunionLog = state.v5654ReunionLog || []; state.v5654ReunionLog.push(rec); if (state.v5654ReunionLog.length > 80) state.v5654ReunionLog.shift();
    state.v5654ReunionCount = (state.v5654ReunionCount || 0) + 1;
    if (l.speakerType === 'companion') {
      var u = v54CompanionUnit(l.characterId);
      if (u) {
        u._bubble = { text: l.text, pers: (u.comp && typeof traitPersona === 'function' ? traitPersona(u.comp) : 'free'), key: 'v5654_reunion', until: nowP + 3700, who: l.characterName };
        u._bubbleAt = nowP;
        try { u._lastBubbleText = l.text; } catch (e0) {}
      }
    } else {
      v54ShowNpcBubble(l);
    }
    try { state.lastBubble = { who: l.characterName, pers: 'reunion', key: 'v5654_reunion', text: l.text, at: Date.now() }; state.bubbleLog = state.bubbleLog || []; state.bubbleLog.push(state.lastBubble); if (state.bubbleLog.length > 30) state.bubbleLog.shift(); } catch (e1) {}
    return rec;
  }

  /* 주기 tick — 같은 band·장소에 머무는 동안 9초 간격으로 한 줄씩 */
  var v54Rt = { sig: '', nextAt: 0, gapMs: 9000 };
  window.v5654ReunionTick = function (dt, t) {
    try {
      v54BubbleTick();
      if (!state.playing || state.view !== 'battle') return;
      var band = v54Band(), loc = v54LocationKey();
      state.v5654ReunionState = { band: band, loc: loc, lv: v54Lv(), keyOwned: v54KeyOwned(), towerSeen: v54TowerSeen(), at: Date.now() };
      if (!band || !loc) { v54Rt.sig = ''; return; }
      var sig = band + '|' + loc + '|' + (state.map || '');
      var nowP = performance.now();
      if (sig !== v54Rt.sig) { v54Rt.sig = sig; v54Rt.nextAt = nowP + 900; return; }
      if (nowP < v54Rt.nextAt) return;
      v54Rt.nextAt = nowP + (v54Rt.gapMs || 9000);
      if (!v54Candidates(band, loc).length) { v54Rt.nextAt = nowP + 3000; return; }
      var l = v54Pick(band, loc);
      if (!l) return;
      v54Emit(l, 'tick');
    } catch (e) {}
  };

  /* 검증 API */
  function v5654Info() {
    var fx = window.JIU_KARINA_CIRCLE_SWEEP_VFX;
    var R = v54Store();
    return {
      ver: V5654.VER, title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
      reunion: {
        pack: { schema: RP.schema || null, ver: window.JIU3D_ISLAND_REUNION_CHATTER_40_VER || null, lines: RL.length, counts: RP.counts ? RP.counts.byBand : null },
        state: state.v5654ReunionState || null,
        now: { band: v54Band(), loc: v54LocationKey(), lv: v54Lv(), keyOwned: v54KeyOwned(), towerSeen: v54TowerSeen() },
        count: state.v5654ReunionCount || 0, last: state.lastV5654Reunion || null, log: (state.v5654ReunionLog || []).slice(-12),
        seen: R ? Object.keys(R.seen).length : 0, lastBy: R ? Object.assign({}, R.lastBy) : null, byBand: R ? Object.assign({}, R.byBand) : null, picked: R ? R.picked : 0,
        bubble: { on: !!(v54Bub.el && v54Bub.el.classList.contains('on')), npcId: v54Bub.npcId, pos: v54Bub.pos || null, text: v54Bub.el ? (v54Bub.el.textContent || '').slice(0, 60) : null }
      },
      sweep: {
        api: fx ? { version: fx.VERSION, attached: !!state._v5654SweepAttached, active: fx.activeCount ? fx.activeCount() : 0, ids: fx.activeIds ? fx.activeIds() : [],
          sigilReady: fx.sigilReady ? fx.sigilReady() : false, sigilStatus: fx.sigilStatus ? fx.sigilStatus() : null,
          layout: fx.probeLayout ? fx.probeLayout() : null, debug: fx.debugActive ? fx.debugActive() : [] } : null,
        lastLaunch: state.lastV5654KarinaLaunch || null, lastStage: state.lastV5654KarinaStage || null, lastComplete: state.lastV5654KarinaSweep || null,
        petalAttached: !!state._v5653FxAttached, petalActive: (window.JIU_SEA_PETAL_REVIVE_VFX && window.JIU_SEA_PETAL_REVIVE_VFX.activeCount) ? window.JIU_SEA_PETAL_REVIVE_VFX.activeCount() : 0
      }
    };
  }
  var API54 = {
    VER: V5654.VER, info: v5654Info, band: v54Band, locationKey: v54LocationKey, pick: v54Pick, candidates: v54Candidates,
    flush: function () { v54Rt.nextAt = 0; v54Rt.sig = ''; return true; },
    setGap: function (ms) { v54Rt.gapMs = Math.max(800, Number(ms) || 9000); return v54Rt.gapMs; },
    reset: function () { try { if (save) { save.v5654Reunion = { seen: {}, lastBy: {}, picked: 0, lastId: null, lastAt: 0, byBand: {} }; saveNow(); } state.v5654ReunionLog = []; state.v5654ReunionCount = 0; state.lastV5654Reunion = null; v54Rt.sig = ''; v54Rt.nextAt = 0; return true; } catch (e) { return false; } },
    emitNow: function (band, loc) { try { var b = band || v54Band(), lc = loc || v54LocationKey(); var l = v54Pick(b, lc); if (!l) return { ok: false, reason: 'no_candidate', band: b, loc: lc }; var rec = v54Emit(l, 'api'); return { ok: true, rec: rec }; } catch (e) { return { ok: false, error: String(e && e.message || e) }; } },
    towerSeen: function (v) { try { var R = v54Store(); if (R) { R.towerSeen = (v === false) ? false : true; saveNow(); } return R ? !!R.towerSeen : false; } catch (e) { return false; } }
  };
  window.__JIU_V5654__ = API54;
  function v54Attach() { try { if (window.__JIU3D__) window.__JIU3D__.v5654 = API54; } catch (e) {} }
  v54Attach(); setTimeout(v54Attach, 0); setTimeout(v54Attach, 600); setTimeout(v54Attach, 2000);
})();
"""
tail_anchor = "\n\nboot();\n})();\n</script>"
assert s.count(tail_anchor) == 1
s = s.replace(tail_anchor, reunion_mod + tail_anchor)

open(IDX, 'w', encoding='utf-8').write(s)
print('PATCHED index.html:', orig_len, '->', len(s), '(+%d)' % (len(s) - orig_len))
