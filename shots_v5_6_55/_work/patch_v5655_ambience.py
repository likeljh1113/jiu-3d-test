#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.55 — ① 새 태초의 섬 v2 CC0 앰비언스 (Web Audio 드롭인) 통합."""
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
IDX = ROOT + '/index.html'
SNIP = ROOT + '/assets/island_v2_ambience_snippet.js'
s = open(IDX, encoding='utf-8').read()
snip = open(SNIP, encoding='utf-8').read().strip()
assert '</script' not in snip
assert snip.startswith('/*') and snip.endswith('};')

def rep(old, new, cnt=1):
    global s
    c = s.count(old); assert c == cnt, (c, old[:140]); s = s.replace(old, new)

# 1) sfxUnlock() — 최초 언락 1회 로드 + autoStart
old = "    if (sfx['_bridgeAmbKick'] !== true) { sfx['_bridgeAmbKick'] = true; try { BRIDGE_AMBIENCE.load(); BRIDGE_AMBIENCE.autoStart(); } catch (eB53u) {} }   /* v5.6.53 #91478: 대교 심해·쇠사슬 CC0 앰비언스 1회 로드 */\n"
new = old + "    if (sfx['_islandV2AmbKick'] !== true) { sfx['_islandV2AmbKick'] = true; try { ISLAND_V2_AMBIENCE.load(); ISLAND_V2_AMBIENCE.autoStart(); } catch (eI55u) {} }   /* v5.6.55: ① 새 태초의 섬 v2 CC0 앰비언스 6스템 (해변 잔파도·여울·초원 바람·숲새·연못·풀벌레) 1회 로드 */\n"
rep(old, new)

# 2) SFX_PACK.setAmbient(mapKey) — BRIDGE_AMBIENCE 유지 + 섬 v2 앰비언스 setMap
old = "    try { if (typeof BRIDGE_AMBIENCE !== 'undefined' && BRIDGE_AMBIENCE) BRIDGE_AMBIENCE.setMap(mapKey); } catch (eB53) {}   /* v5.6.53 #91478: 대교 CC0 심해 앰비언스(WAV 루프+쇠사슬)로 단일화 — 구 파도 ogg 루프와 중복 재생 0 */\n"
new = old + "    try { if (typeof ISLAND_V2_AMBIENCE !== 'undefined' && ISLAND_V2_AMBIENCE) ISLAND_V2_AMBIENCE.setMap(mapKey); } catch (eI55) {}   /* v5.6.55: ① 새 태초의 섬 v2 존별 레이어 믹스 앰비언스 — island 진입 2.0s 페이드 인 · 타 맵 1.5s 페이드 아웃 */\n"
rep(old, new)

# 3) 드롭인 스니펫 인라인 삽입 (메인 IIFE 스코프 — sfx·state·contZoneAtUV 클로저 공유 · BRIDGE_AMBIENCE 와 동일 방식)
anchor = "/* ═══════════════════════════════════════════════════════════════════════════════════════════\n   《JIU ONLINE》 3D · v5.6.55 — ① 새 태초의 섬 v2 (SPAN 22 · 4K/2.5K/1K 363타일"
rep(anchor, "/* ═══ v5.6.55 — ① 새 태초의 섬 v2 CC0 앰비언스 드롭인 (assets/island_v2_ambience_snippet.js 원문 인라인 · sfx/state/contZoneAtUV 클로저 공유) ═══ */\n" + snip + "\n\n" + anchor)

# 4) v5655Tick — 존(위치) 전환 0.25s 추적 → ISLAND_V2_AMBIENCE.setZone
old = "  window.v5655Tick = function (dt, t) {\n    try { v55ChatterTick(); } catch (eC) {}\n    try { v55BubbleTick(); } catch (eB) {}\n"
new = ("  var V55AMB = { acc: 0, zone: null, calls: 0, lastAt: 0 };\n"
       "  function v55AmbienceTick(dt) {\n"
       "    try {\n"
       "      if (state.map !== 'island' || typeof ISLAND_V2_AMBIENCE === 'undefined' || !karinaUnit) return;\n"
       "      V55AMB.acc += (+dt || 0); if (V55AMB.acc < 0.25) return; V55AMB.acc = 0;\n"
       "      var vv = bgVFromZ(karinaUnit.z); if (vv == null) return;\n"
       "      var u = worldToBgU(karinaUnit.x);\n"
       "      var z = contZoneAtUV('island', u, vv); var zid = (z && z.id) ? z.id : null;\n"
       "      if (zid && zid !== V55AMB.zone) { V55AMB.zone = zid; V55AMB.calls++; V55AMB.lastAt = Date.now(); ISLAND_V2_AMBIENCE.setZone(zid); }\n"
       "    } catch (eA55) {}\n"
       "  }\n"
       "  window.v5655Tick = function (dt, t) {\n    try { v55ChatterTick(); } catch (eC) {}\n    try { v55BubbleTick(); } catch (eB) {}\n    try { v55AmbienceTick(dt); } catch (eA) {}\n")
rep(old, new)

# 5) info — ambience 상태
old = "      splash: (function () { try { var a = window.__JIU3D__ && window.__JIU3D__.v5652; if (a && a.splash) return { maskReady: a.splash.maskReady('island'), state: a.splash.state() }; } catch (e) {} return null; })(),"
new = old + "\n      ambience: (function () { try { if (typeof ISLAND_V2_AMBIENCE === 'undefined') return null; var d = ISLAND_V2_AMBIENCE.debug(); return { debug: d, ext: ISLAND_V2_AMBIENCE.ext, base: ISLAND_V2_AMBIENCE.base, zoneSeen: V55AMB.zone, zoneCalls: V55AMB.calls, zoneAt: V55AMB.lastAt, failed: ISLAND_V2_AMBIENCE.failed, ready: ISLAND_V2_AMBIENCE._ready() }; } catch (e) { return { error: String(e && e.message || e) }; } })(),"
rep(old, new)

open(IDX, 'w', encoding='utf-8').write(s)
print('v5.6.55 ambience integrated — index.html len', len(s))
