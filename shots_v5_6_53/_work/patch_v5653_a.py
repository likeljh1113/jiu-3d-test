#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.53 patch A — base textual updates (version/cache/span/nav/aura/revive/name/wheels/minimap)."""
import io, sys, re
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
s = io.open(P, encoding='utf-8').read()
log = []

def rep(old, new, count=None, name=None):
    global s
    n = s.count(old)
    if n == 0:
        log.append('FAIL(0) ' + (name or old[:60])); return
    if count is not None and n != count:
        log.append('WARN(%d!=%d) %s' % (n, count, name or old[:60]))
    s = s.replace(old, new)
    log.append('OK(%d) %s' % (n, name or old[:60]))

# ---- 0) global renames & cachebusters
rep('성서의 찬가', '성서의 꽃잎', name='rename 성서의 꽃잎')
rep('?v=5652', '?v=5653', name='cachebuster 5653')
# ---- 1) version strings
rep('<title>《JIU ONLINE》 3D · v5.6.52 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.53 · 태초의 섬</title>')
rep('<span class="hud-badge">3D · v5.6.52</span>', '<span class="hud-badge">3D · v5.6.53</span>')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.52</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.53</div>')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.52 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.52 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.53 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.53 · ' + label);")
rep("    VER: 'v5.6.52',", "    VER: 'v5.6.53',")

# ---- 2) bridge mask ver + SPAN + NAV clear
rep("  bridge:     { dir: 'assets/maps/bridge_v2/',  meta: 'mask_meta.json', ver: '5652', w: 4224, h: 2376 },   /* v5.6.52: 새 끝없는 대교 초간소화 마스크 (난간 2직선 + 광장 타원 · walk 34.43% · AUTO 50/50) */",
    "  bridge:     { dir: 'assets/maps/bridge_v2/',  meta: 'mask_meta.json', ver: '5653', w: 4224, h: 2376 },   /* v5.6.53: 새 끝없는 대교 초간소화 마스크 + X-ray HQ 정밀 실루엣(광장 난간 아치 2호+화로 12기) · walk 34.43% */")
rep("  bridge:        { W: 27104, H: 15246, SPAN: 48.5, tiles: 121, cols: 11, rows: 11 },   /* v5.6.48 #88471: 56→48.5 (화로 난간주 2.99m→2.59m) */   // v5.6.39: 🌉 끝없는 대교 11×11 초고화질 전면 교체 (121타일 · 상판 폭 ×1.8 · C6 원형 등대 광장)",
    "  bridge:        { W: 27104, H: 15246, SPAN: 22, tiles: 121, cols: 11, rows: 11 },   /* v5.6.53 #91887·#91890 1:1 체감 스케일 보정 — 새 대교 원화(1344×756 네이티브)가 영웅 대비 2.2× 과대 → SPAN 48.5→22 (상판 11.85m→5.4m · 광장 23.8m→10.8m · 화로 3.5m→1.6m) */   // v5.6.39: 🌉 끝없는 대교 11×11")
rep("      B.W = 27104; B.H = 15246; B.SPAN = 48.5; B.cols = 11; B.rows = 11; B.maskW = 4224; B.maskH = 2376; B.navDS = 12; B.navClear = 4;",
    "      B.W = 27104; B.H = 15246; B.SPAN = 22; B.cols = 11; B.rows = 11; B.maskW = 4224; B.maskH = 2376; B.navDS = 12; B.navClear = 13;")
rep("const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4,",
    "const NAV_CLEAR_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 13,")
rep("const NAV_CLEAR_H_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 4,",
    "const NAV_CLEAR_H_BY_MAP = { island: 4, catacomb: 10, duel_arena: 6, highway: 4, silver_citadel: 4, bridge: 13,")
rep("const NAV_CLEAR_V_BY_MAP = { island: 1, catacomb: 10, duel_arena: 6, highway: 1, silver_citadel: 1, bridge: 1,",
    "const NAV_CLEAR_V_BY_MAP = { island: 1, catacomb: 10, duel_arena: 6, highway: 1, silver_citadel: 1, bridge: 13,")

# ---- 3) MAP_MIN_LV
rep("MAP_MIN_LV: { island: 1, bridge: 10, highway: 10, catacomb: 20, silver_citadel: 20, spider_b1: 26, spider_b2: 26, cherry_path: 30, fairy_forest: 30, winter_field: 40, boss_island: 1, boss_catacomb: 20, duel_arena: 1 },",
    "MAP_MIN_LV: { island: 1, bridge: 15, highway: 10, catacomb: 15, silver_citadel: 20, spider_b1: 26, spider_b2: 26, cherry_path: 30, fairy_forest: 30, winter_field: 40, boss_island: 1, boss_catacomb: 15, duel_arena: 1 },   /* v5.6.53 #92004·#92017: catacomb 20→15 · bridge 10→15 (대교 일반 Lv.15~20 · 지하묘지 Lv.15~25) */")

# ---- 4) aura v5 constants
rep("    AURA_PLANE_SIDE_M: 11.745,\n    AURA_RADIUS_M: 5.0, AURA_INNER_M: 3.0,",
    "    AURA_PLANE_SIDE_M: 9.3958,\n    AURA_RADIUS_M: 4.0, AURA_INNER_M: 2.0,")
rep("    AURA_FOCUS_SCALE: 0.6, AURA_FOCUS_TWEEN_S: 0.6, AURA_FOCUS_SEC: 20,",
    "    AURA_FOCUS_SCALE: 0.50, AURA_FOCUS_TWEEN_S: 0.6, AURA_FOCUS_SEC: 20,")
rep("    EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v3.webp?v=5653',   /* v5.6.52: 성역 장판 v3 AAA 양각 로즈윈도우 (1024² RGBA) */",
    "    EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v5.webp?v=5653',   /* v5.6.53: 성역 장판 v5 — 안↔밖 자리 교환(0~2m 장미창 레이스 코어 · 2~3.6m 심플 페이드 링 · 1024² RGBA) */")
rep("sz: 0.085 + ((i * 11) % 5) / 5 * 0.075,",
    "sz: 0.049 + ((i * 11) % 5) / 5 * 0.043,")   # v5.6.53 #91395 ×0.577 (0.049~0.092)

# ---- 5) boss warn ring renderOrder above the aura plate (7 > aura 2 / petals 3)
rep("mesh.scale.set(size * 0.6, size * 0.6, 1); mesh.renderOrder = 6; mesh.frustumCulled = false;\n  scene.add(mesh);\n  const f = { id: ++_v5629Seq, type: 'ring', kind: 'morgas_warn',",
    "mesh.scale.set(size * 0.6, size * 0.6, 1); mesh.renderOrder = 7; mesh.frustumCulled = false;   /* v5.6.53: 성역 장판(2)·꽃잎(3) 위 — 보스 붉은 예고 가독성 100% */\n  scene.add(mesh);\n  const f = { id: ++_v5629Seq, type: 'ring', kind: 'morgas_warn',")

# ---- 6) aura rest guards (2h after revive)
rep("  function v5646SetFocus(sec) {\n    const s = (sec == null) ? V5646.AURA_FOCUS_SEC : Math.max(0, Number(sec) || 0);",
    "  function v5646SetFocus(sec) {\n    if (typeof v5646AuraRestOn === 'function' && v5646AuraRestOn()) { AURA.focusT = 0; return { focused: false, reason: 'aura_rest', remainMs: v5646AuraOffRemainMs() }; }   /* v5.6.53: 부활 2시간 휴식 — 집중 차단 */\n    const s = (sec == null) ? V5646.AURA_FOCUS_SEC : Math.max(0, Number(sec) || 0);")
rep("  function v5646AuraHeal(seaU) {\n    try {\n      const focused = AURA.focusT > 0;",
    "  function v5646AuraHeal(seaU) {\n    try {\n      if (typeof v5646AuraRestOn === 'function' && v5646AuraRestOn()) return { skipped: 'aura_rest', remainMs: v5646AuraOffRemainMs() };   /* v5.6.53: 부활 2시간 휴식 — 도트힐 차단 */\n      const focused = AURA.focusT > 0;")
rep("      const tg = v5646SeaPresenter();\n      if (!tg) { if (AURA.group) AURA.group.visible = false; if (PET.mesh) PET.mesh.visible = false; return; }\n      if (!AURA.group) v5646EnsureAura();",
    "      const tg = v5646SeaPresenter();\n      if (!tg) { if (AURA.group) AURA.group.visible = false; if (PET.mesh) PET.mesh.visible = false; return; }\n      if (typeof v5646AuraRestOn === 'function' && v5646AuraRestOn()) { if (AURA.group) AURA.group.visible = false; if (PET.mesh) PET.mesh.visible = false; AURA.healT = 0; AURA.focusT = 0; AURA.scale = 1.0; state.v5652AuraDiag = { resting: true, auraOffUntil: save.seaReviveAuraOffUntil, remainMs: v5646AuraOffRemainMs(), petalDrawCalls: 0 }; return; }   /* v5.6.53 #91507: 부활 2시간 장판 휴식 — 장판·꽃잎·도트힐·집중 OFF */\n      if (!AURA.group) v5646EnsureAura();")
rep("      if (pEnv > 0) { AURA.matOuter.opacity = Math.min(0.95, AURA.matOuter.opacity + 0.16 * pEnv); AURA.matInner.opacity = Math.min(0.8, AURA.matInner.opacity + 0.10 * pEnv); }",
    "      if (pEnv > 0) { AURA.matOuter.opacity = Math.min(0.95, AURA.matOuter.opacity + 0.16 * pEnv); AURA.matInner.opacity = Math.min(0.8, AURA.matInner.opacity + 0.10 * pEnv); }\n      { const _fade = (state.seaAuraFade == null) ? 1 : state.seaAuraFade; if (_fade < 0.999) { AURA.matOuter.opacity *= _fade; AURA.matInner.opacity *= _fade; } }   /* v5.6.53: 부활 꽃잎 소용돌이 — onPlateFade(a) 1→0 장판 페이드아웃 */")
rep("      } catch (eP52) {}\n      state.v5652AuraDiag = { layers: 2,",
    "      } catch (eP52) {}\n      if (state.seaAuraFade != null && state.seaAuraFade <= 0.01) { AURA.group.visible = false; if (PET.mesh) PET.mesh.visible = false; }\n      state.v5652AuraDiag = { layers: 2,")
rep("      ver: V5646.VER, active: !!tg, gallery: AURA.gallery, ownerCid: AURA.ownerCid,",
    "      ver: V5646.VER, active: !!tg, gallery: AURA.gallery, ownerCid: AURA.ownerCid,\n      resting: (typeof v5646AuraRestOn === 'function') ? v5646AuraRestOn() : false, auraOffUntil: (save && Number(save.seaReviveAuraOffUntil)) || 0, auraOffRemainMs: (typeof v5646AuraOffRemainMs === 'function') ? v5646AuraOffRemainMs() : 0,")
rep("      autoCast: false, autoNote: '유저 지정 부활 — tick·AI·자동사냥 자동 발동 절대 없음', mpCost: 58,\n      designNote:",
    "      autoCast: false, autoNote: '유저 지정 부활 — tick·AI·자동사냥 자동 발동 절대 없음', mpCost: 58,\n      auraOffUntil: (save && Number(save.seaReviveAuraOffUntil)) || 0, auraOffRemainMs: (typeof v5646AuraOffRemainMs === 'function') ? v5646AuraOffRemainMs() : 0, auraOffRemainText: (typeof v5646AuraOffRemainMs === 'function' && typeof fmtHMSms === 'function') ? fmtHMSms(v5646AuraOffRemainMs()) : '00:00:00', auraResting: (typeof v5646AuraRestOn === 'function') ? v5646AuraRestOn() : false,\n      designNote:")

# ---- 7) sea revive VFX block → petal revive module + 2h aura-off + ally lift
old_fx = """      /* VFX — 성서의 꽃잎 4×4 플립북 + 진주빛 성광 + 장판 5m 집중 축소 */
      let fxId = null;
      try {
        const vx = seaU ? seaU.x : (karinaUnit ? karinaUnit.x : 0), vz = seaU ? seaU.z : (karinaUnit ? karinaUnit.z : 0);
        const fx = v5630Flip({ sheet: V5646.ART_HYMN, x: vx, z: vz, size: 3.4, gain: 1.08 });
        if (fx) fxId = fx.id;
        spawnRing(vx, vz, 0xfff4d6, 0.22, 1.7, 0.6, 0.03, 0.95);
        spawnPillar(vx, vz, seaU ? uBase(seaU) : 1, 0xfff6e2, 0.8, 0.32);
      } catch (eFx) {}
      state.v5646AuraFocusCount = (state.v5646AuraFocusCount || 0) + 1;
      v5646SetFocus(V5646.AURA_FOCUS_SEC);
      state.lastV5646SeaRevive = { at: now, fallenId: f.id, name: c.name, cid: c.id, until: save.v5646SeaRevive.until, cdMs: V5646.SEA_REVIVE_CD_MS, restored: restored, flipId: fxId, focusSec: V5646.AURA_FOCUS_SEC, ledgerLen: ledger.length };
      try { saveNow(); updateHud(); if (state.sheet === 'roster' || state.sheet === 'party' || state.sheet === 'shop') renderSheet(); } catch (eUi) {}
      return { ok: true, cid: c.id, name: c.name, until: save.v5646SeaRevive.until, remainMs: V5646.SEA_REVIVE_CD_MS, restored: restored, flipId: fxId, focusSec: V5646.AURA_FOCUS_SEC, trade: trade, ledgerLen: ledger.length };"""
new_fx = """      /* VFX (v5.6.53 #91494·#91507·#91874) — 「성서의 꽃잎」 부활 꽃잎 소용돌이(68장) + 성광 + 장판 페이드아웃 → 2시간(7,200초) 장판 휴식 · 부활 동료 공중 상승→착지 */
      let fxId = null, rvHandle = null, liftUnit = null;
      try {
        const vx = seaU ? seaU.x : (karinaUnit ? karinaUnit.x : 0), vz = seaU ? seaU.z : (karinaUnit ? karinaUnit.z : 0);
        /* 유저 지정 부활한 동료를 필드 파티로 복귀 + 꽃잎 소용돌이 중심으로 배치 (yLift 커브는 v5653Tick) */
        try {
          if (typeof save.party !== 'undefined' && save.party && (save.party || []).indexOf(c.id) < 0 && ((typeof mainPartyIds === 'function' ? mainPartyIds().length : 1) < PARTY_MAX)) { save.party.push(c.id); try { rebuildParty(); } catch (eRb) {} }
          liftUnit = (typeof partyUnits !== 'undefined') ? partyUnits.find(function (u) { return u && u.comp && u.comp.id === c.id; }) : null;
          if (liftUnit) { const _sp = (typeof v52SnapWalk === 'function') ? v52SnapWalk(vx + 0.18, vz) : { x: vx + 0.18, z: vz }; liftUnit.x = (_sp && _sp.ok ? _sp.x : vx + 0.18); liftUnit.z = (_sp && _sp.ok ? _sp.z : vz); liftUnit.target = null; liftUnit.moving = false; liftUnit.v5653Lift = { t0: (typeof performance !== 'undefined' ? performance.now() : Date.now()), sec: 0 }; }
        } catch (eLf) {}
        state.seaAuraFade = 1;
        if (typeof JIU_SEA_PETAL_REVIVE_VFX !== 'undefined' && JIU_SEA_PETAL_REVIVE_VFX && typeof JIU_SEA_PETAL_REVIVE_VFX.play === 'function') {
          rvHandle = JIU_SEA_PETAL_REVIVE_VFX.play({ mode: 'petal_revive', x: vx, z: vz,
            onPlateFade: function (a) { state.seaAuraFade = a; },
            onComplete: function (r) {
              try { save.seaReviveAuraOffUntil = r.seaReviveAuraOffUntil; state.seaAuraFade = 1; state.lastV5653AuraOff = r; if (state.lastV5646SeaRevive) state.lastV5646SeaRevive.auraOffUntil = r.seaReviveAuraOffUntil; saveNow(); updateHud(); if (state.sheet === 'roster' || state.sheet === 'party' || state.sheet === 'shop') renderSheet(); } catch (eC) {}
              toastSafe('성역 장판 휴식 — 2시간(7,200초) 동안 장판·도트힐·집중이 꺼집니다', 'gold');
            } });
          state.lastV5653ReviveFx = rvHandle ? { id: rvHandle.id || null, mode: 'petal_revive', x: +vx.toFixed(3), z: +vz.toFixed(3), at: now } : null;
        } else {
          const fx = v5630Flip({ sheet: V5646.ART_HYMN, x: vx, z: vz, size: 3.4, gain: 1.08 });
          if (fx) fxId = fx.id;
          spawnRing(vx, vz, 0xfff4d6, 0.22, 1.7, 0.6, 0.03, 0.95);
          spawnPillar(vx, vz, seaU ? uBase(seaU) : 1, 0xfff6e2, 0.8, 0.32);
          save.seaReviveAuraOffUntil = now + 7200000; state.seaAuraFade = 1;
        }
      } catch (eFx) {}
      state.lastV5646SeaRevive = { at: now, fallenId: f.id, name: c.name, cid: c.id, until: save.v5646SeaRevive.until, cdMs: V5646.SEA_REVIVE_CD_MS, restored: restored, flipId: fxId, focusSec: 0, ledgerLen: ledger.length, auraOffUntil: save.seaReviveAuraOffUntil || null, lift: !!liftUnit, fxId: rvHandle ? (rvHandle.id || null) : null };
      try { saveNow(); updateHud(); if (state.sheet === 'roster' || state.sheet === 'party' || state.sheet === 'shop') renderSheet(); } catch (eUi) {}
      return { ok: true, cid: c.id, name: c.name, until: save.v5646SeaRevive.until, remainMs: V5646.SEA_REVIVE_CD_MS, restored: restored, flipId: fxId, focusSec: 0, auraOffUntil: save.seaReviveAuraOffUntil || null, lift: !!liftUnit, trade: trade, ledgerLen: ledger.length };"""
rep(old_fx, new_fx, name='sea revive VFX → petal_revive + 2h aura off + lift')

# ---- 8) hymn slot tooltip with rest remain + spirit engrave icon slot
old_slot = "        out[0] = { id: V5646.SKILL_HYMN, name: '성서의 꽃잎', kind: ready ? 'ready' : 'used', icon: 'assets/icons/icon_sea_hymn.webp?v=5653', color: '#ffe7a0', cd: cd, cdMax: 43200, ready: ready, mp: 58, passive: true,\n          tip: '성서의 꽃잎 — 히든 고유(패시브+액티브 1개) · MP 58 · 패시브: 상시 이중 동심원 성역 장판(3m 이내 3초마다 아군 3%/본인 5% · 3~5m 이내 1.5%/본인 3% · 활성화 시 3m 집중) + 공격 마법 70% · 기본 공격 +15% · 액티브: 유저 지정 부활(12시간 실시간 쿨타임 · 자동 발동 없음 · 추후 거래 가능)' + (cdMs > 0 ? (' · 남은 ' + Math.ceil(cd) + '초') : ' · 지정 부활 가능') };"
new_slot = "        const _restMs = (typeof v5646AuraOffRemainMs === 'function') ? v5646AuraOffRemainMs() : 0;\n        out[0] = { id: V5646.SKILL_HYMN, name: '성서의 꽃잎', kind: ready ? 'ready' : 'used', icon: 'assets/icons/icon_sea_hymn.webp?v=5653', color: '#ffe7a0', cd: cd, cdMax: 43200, ready: ready, mp: 58, passive: true, resting: _restMs > 0, restText: _restMs > 0 ? fmtHMSms(_restMs) : null,\n          tip: '성서의 꽃잎 — 히든 고유(패시브+액티브 1개) · MP 58 · 패시브: 상시 성역 장판 v5(0~2m 코어 1초마다 본인 1.7%/동료 1.0% · 2~4m 본인 1.0%/동료 0.5% · 활성화 시 2m 집중) + 공격 마법 70% · 기본 공격 +15% · 액티브: 유저 지정 부활(12시간 실시간 쿨타임 · 자동 발동 없음 · 부활 후 2시간 장판 휴식)' + (cdMs > 0 ? (' · 남은 ' + Math.ceil(cd) + '초') : ' · 지정 부활 가능') + (_restMs > 0 ? (' · 성역 장판 휴식 ' + fmtHMSms(_restMs) + ' 남음') : '') };"
rep(old_slot, new_slot, name='hymn slot tooltip + rest remain')

# ---- 9) fallen list HTML text (rest line + rename already applied)
rep("            '<div class=\"s\">유저 지정 부활 — 「성서의 꽃잎」 패시브 성역 3m 집중 축소 · 12시간 쿨타임</div>' +",
    "            '<div class=\"s\">유저 지정 부활 — 「성서의 꽃잎」 꽃잎 소용돌이 · 부활 후 2시간 장역 장판 휴식 · 12시간 쿨타임</div>' +")

# ---- 10) Karina harvest cast hook → karina_rune
rep("  state.lastHarvest = { at: Date.now(), cid: c.id, center: [+x.toFixed(3), +z.toFixed(3)], total: Math.round(total || 0), pct: V5628.HARVEST_LEECH_PCT,",
    "  try { if (typeof window.v5653KarinaRuneVfx === 'function') window.v5653KarinaRuneVfx(u, x, z); } catch (eKR53) {}   /* v5.6.53 #91604: 바닥 룬 각인 → 상승 → 휘날림 → 카리나 흡수 */\n  state.lastHarvest = { at: Date.now(), cid: c.id, center: [+x.toFixed(3), +z.toFixed(3)], total: Math.round(total || 0), pct: V5628.HARVEST_LEECH_PCT,")

io.open(P, 'w', encoding='utf-8').write(s)
print('\n'.join(log))
