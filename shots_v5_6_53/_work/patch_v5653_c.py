#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.53 patch C — insert BRIDGE_AMBIENCE snippet + sea_petal_revive_vfx + v5653 module; hook tick/SFX/guard/media CSS."""
import io
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
W = ROOT + '/shots_v5_6_53/_work/'
s = io.open(P, encoding='utf-8').read()
log = []
def rep(old, new, name=None):
    global s
    n = s.count(old)
    if n == 0:
        log.append('FAIL(0) ' + (name or old[:70])); return
    s = s.replace(old, new); log.append('OK(%d) %s' % (n, name or old[:70]))

# 1) tick hook: add v5653Tick after v5652Tick
rep("  try { if (typeof window.v5652Tick === 'function') window.v5652Tick(rawDt, t); } catch (e52) { v56Err('v5652', e52); }   /* v5.6.52: AUTO 워치독 · 첨벙 4×4 + 4D 물소리 · 대사팩 큐 */",
    "  try { if (typeof window.v5652Tick === 'function') window.v5652Tick(rawDt, t); } catch (e52) { v56Err('v5652', e52); }   /* v5.6.52: AUTO 워치독 · 첨벙 4×4 + 4D 물소리 · 대사팩 큐 */\n  try { if (typeof window.v5653Tick === 'function') window.v5653Tick(rawDt, t); } catch (e53) { v56Err('v5653', e53); }   /* v5.6.53: 대교 보행 가드 · 문지기 봉인 · 꽃잎 VFX/부활 yLift · 앰비언스 · 각인 정령 아이콘 */")

# 2) SFX_PACK.setAmbient → BRIDGE_AMBIENCE (dedupe: old bridge ogg loop off)
rep("  setAmbient(mapKey) {\n    try {\n      const c = sfx.ctx; if (!c) return false;\n      const want = (mapKey === 'bridge' && state.soundOn && state.playing && state.audioUnlocked) ? 'bridge_waves_loop' : '';",
    "  setAmbient(mapKey) {\n    try { if (typeof BRIDGE_AMBIENCE !== 'undefined' && BRIDGE_AMBIENCE) BRIDGE_AMBIENCE.setMap(mapKey); } catch (eB53) {}   /* v5.6.53 #91478: 대교 CC0 심해 앰비언스(WAV 루프+쇠사슬)로 단일화 — 구 파도 ogg 루프와 중복 재생 0 */\n    try {\n      const c = sfx.ctx; if (!c) return false;\n      const want = '';   /* v5.6.53: 구 bridge_waves_loop ogg 비활성 (BRIDGE_AMBIENCE 가 단독 구동) */")
# 3) sfxUnlock kick
rep("    if (sfx['_packKick'] !== true) { sfx['_packKick'] = true; try { SFX_PACK.load(); } catch (e) {} }   // v5.6.24: SFX 팩 6종 최초 언락 후 1회 백그라운드 로드",
    "    if (sfx['_packKick'] !== true) { sfx['_packKick'] = true; try { SFX_PACK.load(); } catch (e) {} }   // v5.6.24: SFX 팩 6종 최초 언락 후 1회 백그라운드 로드\n    if (sfx['_bridgeAmbKick'] !== true) { sfx['_bridgeAmbKick'] = true; try { BRIDGE_AMBIENCE.load(); BRIDGE_AMBIENCE.autoStart(); } catch (eB53u) {} }   /* v5.6.53 #91478: 대교 심해·쇠사슬 CC0 앰비언스 1회 로드 */")

# 4) islandMaskBlocked — analytic fallback for bridge when mask not loaded (or mapKey mismatch)
rep("function islandMaskBlocked(x, z, r) {\n  if (maskMapKey !== state.map || !ISLAND_MASK_ROWS) return false;   // v5.5.2: 현재 맵에 로드된 마스크만 사용 (① ② ⚔ 결투장 1호)",
    "function islandMaskBlocked(x, z, r) {\n  if (state.map === 'bridge' && (maskMapKey !== 'bridge' || !ISLAND_MASK_ROWS)) return !v5653BridgeWalkAt(x, z, r || UNIT_COL_R);   /* v5.6.53 #91785: 마스크 미로드/실패·전환 중에도 대교는 해석적 경계(난간 2직선+광장 타원)로 바다 보행 하드 차단 */\n  if (maskMapKey !== state.map || !ISLAND_MASK_ROWS) return false;   // v5.5.2: 현재 맵에 로드된 마스크만 사용 (① ② ⚔ 결투장 1호)")

# 5) fix small-screen wheel media rule order — append after the v5.6.41 block
rep("@media (max-width:820px){#rumorWheel,#potionWheel{--rw-cardw:clamp(180px,32vw,220px)}#rumorWheel .jw-node svg{width:32px;height:32px}#rumorWheel .jw-node.top svg{width:42px;height:42px}}",
    "@media (max-width:820px){#rumorWheel,#potionWheel{--rw-cardw:clamp(180px,32vw,220px)}#rumorWheel .jw-node svg{width:32px;height:32px}#rumorWheel .jw-node.top svg{width:42px;height:42px}}\n@media (max-width:900px) and (max-height:620px){#rumorWheel .jw-ringwrap,#potionWheel .jw-ringwrap{width:min(66vh,560px)!important;height:min(66vh,560px)!important} #rumorWheel .jw-node,#potionWheel .jw-node{width:54px;height:54px;margin:-27px 0 0 -27px} #rumorWheel .jw-node.top,#potionWheel .jw-node.top{width:66px;height:66px;margin:-33px 0 0 -33px} #rumorWheel .jw-node svg{width:42px;height:42px} #rumorWheel .jw-node.top svg{width:52px;height:52px} #potionWheel .jw-node .lol-ic{width:54px;height:54px} #potionWheel .jw-node.top .lol-ic{width:66px;height:66px} #rumorWheel .jw-node .jw-im{width:42px;height:42px} #rumorWheel .jw-node.top .jw-im{width:52px;height:52px}}   /* v5.6.53: 3대 휠 통일 — 작은 화면도 장비 휠과 같은 66vh 박스 */")

# 6) insert ambience snippet + petal VFX + v5653 module before boot();
snippet = io.open('/workspace/work/aden-idle-rpg/sfx_20270102_bridge_ambience_cc0/ambience_bridge_snippet.js', encoding='utf-8').read()
vfx = io.open('/workspace/work/aden-idle-rpg/vfx_20270102_sea_petal_revive/sea_petal_revive_vfx.js', encoding='utf-8').read()
mod = io.open(W + 'v5653_module.js', encoding='utf-8').read()
block = "\n/* ═════════════ v5.6.53 통합 모듈 ═════════════ */\n" + snippet + "\n\n" + vfx + "\n\n" + mod + "\n"
old_tail = "\nboot();\n})();\n</script>"
assert s.count(old_tail) == 1, 'tail not found %d' % s.count(old_tail)
s = s.replace(old_tail, block + old_tail)
log.append('OK(1) inserted v5653 block (%d bytes)' % len(block))

io.open(P, 'w', encoding='utf-8').write(s)
print('\n'.join(log))
