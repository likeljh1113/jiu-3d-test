#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 통합 패치 — 새 4맵(대교 v2·벚꽃길 3052·안개숲 3054·설원 SPAN 58) · 포탈 +6h 매트릭스 · 1K/2.5K/4K 타일 티어 ·
세아 성역 v3(2레이어 역회전 + InstancedMesh 벚꽃잎 + 1초 틱 1.7/1.0/0.5% + 펄스) · 첨벙 4×4 + 4D 리얼 물소리 · 대사팩 60줄 · 여정 휠 58→15 · AUTO 완치"""
import os, sys, json, shutil, re

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = os.path.join(ROOT, 'shots_v5_6_52', '_work')
SRC = os.path.join(ROOT, 'index.html')
MOD = os.path.join(W, 'v5652_module.js')
BACKUP = os.path.join(W, 'index_v5651_BEFORE.html')

html = open(SRC, encoding='utf-8').read()
if not os.path.exists(BACKUP):
    shutil.copyfile(SRC, BACKUP)
log = []

def rep(old, new, n=1, tag=''):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit('PATCH FAIL [%s]: expected %d got %d :: %r' % (tag, n, c, old[:180]))
    html = html.replace(old, new)
    log.append('%s OK (%d) len%+d' % (tag, n, len(new) - len(old)))

def rep_line(prefix, newline, tag=''):
    global html
    lines = html.split('\n')
    idx = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    if len(idx) != 1:
        raise SystemExit('REP_LINE FAIL [%s]: %d matches for %r' % (tag, len(idx), prefix[:100]))
    old = lines[idx[0]]
    lines[idx[0]] = newline
    html = '\n'.join(lines)
    log.append('%s OK (line %d, len%+d)' % (tag, idx[0] + 1, len(newline) - len(old)))

def rep_span(start_marker, end_marker, new, tag=''):
    global html
    i = html.find(start_marker)
    if i < 0: raise SystemExit('SPAN FAIL [%s]: start not found %r' % (tag, start_marker[:100]))
    j = html.find(end_marker, i + len(start_marker))
    if j < 0: raise SystemExit('SPAN FAIL [%s]: end not found %r' % (tag, end_marker[:100]))
    old = html[i:j]
    html = html[:i] + new + html[j:]
    log.append('%s OK (span %d→%d)' % (tag, len(old), len(new)))

# ── 1) 버전 문자열 v5.6.51 → v5.6.52 ──
rep('<title>《JIU ONLINE》 3D · v5.6.51 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.52 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.51</span>', '<span class="hud-badge">3D · v5.6.52</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.51</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.52</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.51 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.51 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.52 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.52 · ' + label);", 1, 'title_fn')

# ── 2) 대사팩 스크립트 태그 ──
rep('<script src="assets/jiu3d_dialogue_pack_v5629_party.js?v=5629"></script>',
    '<script src="assets/jiu3d_dialogue_pack_v5629_party.js?v=5629"></script>\n<!-- v5.6.52: 15:05 대사팩 60줄 (정령 첫 소환 25 + 마을 일상 20 + 발도장·말섬·첨벙 15 · 0 크레딧) -->\n<script src="assets/jiu3d_dialogue_pack_v5652_spirit_town.js?v=5652"></script>', 1, 'pack_script')

# ── 3) 맵 데이터 (MAP_DIMS · TILE_MAPS · MASK_SRC) ──
rep_line('  winter_field: { W: 36960, H: 20790, SPAN: 24, tiles: 225, cols: 15, rows: 15 },',
         "  winter_field: { W: 27104, H: 15246, SPAN: 58, tiles: 121, cols: 11, rows: 11 },   /* v5.6.52: 🌨️ 백야의 설원 SPAN 58 · 11×11 121타일 · 27104×15246 (bake_20270102_winter_v1) */", 'map_dims_winter')
rep_line('  bridge:   { base: \'assets/maps/bridge_v1/\'',
         "  bridge:   { base: 'assets/maps/bridge_v2/',  cols: 11, rows: 11, fallback: 'assets/maps/bridge_v2/minimap.jpg' },   // v5.6.52: 1.4 새 끝없는 대교(오만의 탑) 11×11 — bake_20270102_new_bridge_v1", 'tile_bridge')
rep_line('  winter_field: { base: \'assets/maps/winter_field_15x15/\'',
         "  winter_field: { base: 'assets/maps/winter_v2/', cols: 11, rows: 11, fallback: 'assets/maps/winter_v2/minimap.jpg' },   // v5.6.52: 🌨️ 백야의 설원 SPAN 58 11×11 (bake_20270102_winter_v1)", 'tile_winter')
rep_line('  bridge:     { dir: \'assets/maps/bridge_v1/\'',
         "  bridge:     { dir: 'assets/maps/bridge_v2/',  meta: 'mask_meta.json', ver: '5652', w: 4224, h: 2376 },   /* v5.6.52: 새 끝없는 대교 초간소화 마스크 (난간 2직선 + 광장 타원 · walk 34.43% · AUTO 50/50) */", 'mask_bridge')
rep_line('  cherry_path:{ dir: \'assets/maps/cherry_v3/\'',
         "  cherry_path:{ dir: 'assets/maps/cherry_v3/',  meta: 'mask_meta.json', ver: '5652', w: 4224, h: 2376 },  // v5.6.52: 🌸 벚꽃길 3052 4224×2376 재래스터 + X-ray HQ 실루엣 + splash 마스크", 'mask_cherry')
rep_line('  fairy_forest:{ dir: \'assets/maps/fairy_v2/\'',
         "  fairy_forest:{ dir: 'assets/maps/fairy_v2/',  meta: 'mask_meta.json', ver: '5652', w: 4224, h: 2376 },  // v5.6.52: 🧚 안개숲 3054 4224×2376 재래스터 + X-ray HQ 실루엣 + splash 마스크", 'mask_fairy')
rep_line('  winter_field: { dir: \'assets/maps/winter_field_15x15/\'',
         "  winter_field: { dir: 'assets/maps/winter_v2/', meta: 'mask_meta.json', ver: '5652', w: 4224, h: 2376 },   // v5.6.52: 🌨️ 백야의 설원 SPAN 58 · X-ray HQ 소나무 31 실루엣 (walk 93.90%)", 'mask_winter')

# ── 4) 타일 티어 라우터 훅 (islandTileUrl · tileStreamLoad · gfx 품질 변경) ──
rep("function islandTileUrl(r, c, mapKey, file) { const m = tileCfg(mapKey || state.map); return m.base + (file || ('tile_r' + r + '_c' + c + '.webp')); }",
    "function islandTileUrl(r, c, mapKey, file) { const mk = mapKey || state.map; const m = tileCfg(mk); if (typeof window.v5652TileUrl === 'function') return window.v5652TileUrl(r, c, mk, file); return m.base + (file || ('tile_r' + r + '_c' + c + '.webp')); }", 1, 'islandTileUrl')
rep("  const src = slot.retries ? (slot.url + '?r=' + slot.retries) : slot.url;",
    "  const src = slot.retries ? (slot.url + ((slot.url.indexOf('?') >= 0) ? '&' : '?') + 'r=' + slot.retries) : slot.url;   /* v5.6.52: ?v=5652 캐시버스터 뒤 재시도 쿼리 */", 1, 'tile_retry_q')
rep("        if (!ok) { slot.state = 'error'; slot.lastErrAt = performance.now(); tileStream.errors++; return; }",
    "        if (!ok) { slot.state = 'error'; slot.lastErrAt = performance.now(); tileStream.errors++; try { if (typeof window.v5652TileOnError === 'function' && window.v5652TileOnError(slot)) return; } catch (eD52) {} return; }   /* v5.6.52: 티어 폴더 404 → 폴더 단위 세션 강등(base 폴백) */", 1, 'tile_demote')
rep("      if (!silent) { try { toast('그래픽 품질 — ' + r.ko + ' · DPR ' + r.dpr + ' · ' + r.fpsCap + 'fps · 그림자 ' + (r.shadow ? 'ON(' + r.shadowSize + ')' : 'OFF') + ' · 파티클 ' + (r.lite ? '축소' : '표준'), 'teal'); } catch (eTo) {} }\n      return r;",
    "      if (!silent) { try { toast('그래픽 품질 — ' + r.ko + ' · DPR ' + r.dpr + ' · ' + r.fpsCap + 'fps · 그림자 ' + (r.shadow ? 'ON(' + r.shadowSize + ')' : 'OFF') + ' · 파티클 ' + (r.lite ? '축소' : '표준'), 'teal'); } catch (eTo) {} }\n      try { if (typeof window.v5652TileTierRefresh === 'function') window.v5652TileTierRefresh(); } catch (eT52) {}   /* v5.6.52: 1K/2.5K/4K 타일 티어 즉시 전환 (tileStreamClear + 재로드) */\n      return r;", 1, 'gfx_tier_hook')

# ── 5) 포탈 reserved 스킵 ──
rep("    if (p.kind === 'bossroom') continue;   // ① 보스룸 입구는 기존 portalPos 시스템(발광 포탈 + 10초 확인)이 담당",
    "    if (p.kind === 'bossroom' || p.kind === 'reserved') continue;   // ① 보스룸 입구는 기존 portalPos 시스템 · v5.6.52 다음 지역 예약 포탈(reserved)은 트리거 제외", 1, 'portal_reserved')

# ── 6) v5.6.52 대륙 런타임 오버레이 (새 4맵 + 포탈 +6h 정반대 매트릭스) ──
OVERLAY = r'''
/* ═════════════ v5.6.52 — 대륙 런타임 오버레이 (정본 파일 무수정) · 새 4맵(대교 v2 · 벚꽃길 3052 · 안개숲 3054 · 설원 SPAN 58) · 포탈 +6h 정반대 매트릭스 ═════════════ */
(function () {
  try {
    const M = CONT.maps || {};
    /* ① 태초의 섬 3시 출구 (0.972, 0.500 · 3.00h) ↔ 대교 9시 (0.000, 0.500 · 9.00h) — Δ6.00h · 도착 (0.955, 0.500) walk=255 */
    if (M.island) (M.island.portals || []).forEach(p => { if (p.id === 'to_highway') { p.u = 0.972; p.v = 0.500; p.r = 650; p.label = '① 동단 3시 끝없는 대교 포탈 (→ 🌉 끝없는 대교 9시 서단)'; p.arrive = { map: 'bridge', u: 0.030, v: 0.500 }; } });
    /* 1.5 관문길 9시 (0.000, 0.500 · 9.00h) ↔ 대교 3시 (1.000, 0.500 · 3.00h) */
    if (M.highway) (M.highway.portals || []).forEach(p => { if (p.id === 'to_island') { p.u = 0.000; p.v = 0.500; p.r = 650; p.label = '1.5 서단 9시 포탈 (→ 🌉 끝없는 대교 3시 동단)'; p.arrive = { map: 'bridge', u: 0.970, v: 0.500 }; } });
    /* 1.4 끝없는 대교 v2 (오만의 탑) — 11×11 · 4224×2376 · 3구역 스폰·앵커 전면 교체 (bake_20270102_new_bridge_v1) */
    if (M.bridge) {
      const B = M.bridge, oldZ = {}; (B.zones || []).forEach(z => { oldZ[z.id] = z; });
      B.W = 27104; B.H = 15246; B.SPAN = 48.5; B.cols = 11; B.rows = 11; B.maskW = 4224; B.maskH = 2376; B.navDS = 12; B.navClear = 4;
      B.asset = 'assets/maps/bridge_v2/'; B.mmSrc = 'assets/maps/bridge_v2/minimap.jpg';
      B.spawn = [0.030, 0.500];
      B.portals = [
        { id: 'to_island', kind: 'boundary', target: 'island', u: 0.000, v: 0.500, r: 650, label: '🌉 9시 서단 포탈 (→ ① 태초의 섬 3시 출구)', arrive: { map: 'island', u: 0.955, v: 0.500 } },
        { id: 'to_gateway', kind: 'boundary', target: 'highway', u: 1.000, v: 0.500, r: 650, label: '🌉 3시 동단 포탈 (→ 1.5 관문길 9시 입구)', arrive: { map: 'highway', u: 0.026, v: 0.500 } }
      ];
      const mkB = (id, anchors, spawn, camps) => Object.assign({}, oldZ[id] || {}, { anchors: anchors, spawn: spawn, camps: camps });
      B.zones = [
        mkB('br_west', [[0.060, 0.500], [0.120, 0.500], [0.185, 0.500]], [0.060, 0.500], [{ u: 0.060, v: 0.500, size: 2 }, { u: 0.120, v: 0.500, size: 1 }, { u: 0.185, v: 0.500, size: 1 }]),
        mkB('br_midwest', [[0.270, 0.500], [0.320, 0.500], [0.372, 0.500]], [0.270, 0.500], [{ u: 0.270, v: 0.500, size: 3 }, { u: 0.320, v: 0.500, size: 1 }, { u: 0.372, v: 0.500, size: 1 }]),
        mkB('br_plaza', [[0.445, 0.470], [0.500, 0.530], [0.555, 0.470], [0.462, 0.530]], [0.500, 0.470], [{ u: 0.500, v: 0.470, size: 3 }, { u: 0.445, v: 0.470, size: 2 }, { u: 0.555, v: 0.470, size: 2 }, { u: 0.462, v: 0.530, size: 2 }]),
        mkB('br_mideast', [[0.630, 0.500], [0.683, 0.500], [0.737, 0.500]], [0.630, 0.500], [{ u: 0.630, v: 0.500, size: 2 }, { u: 0.683, v: 0.500, size: 1 }, { u: 0.737, v: 0.500, size: 1 }]),
        mkB('br_east', [[0.800, 0.500], [0.858, 0.500], [0.912, 0.500]], [0.800, 0.500], [{ u: 0.800, v: 0.500, size: 2 }, { u: 0.858, v: 0.500, size: 1 }, { u: 0.912, v: 0.500, size: 1 }])
      ];
      B.bosses = [{ kind: 'lighthouse_keeper', name: '등대지기', role: 'mid_boss', zone: 'br_lighthouse', u: 0.500, v: 0.650 }];
    }
    /* 3.5 벚꽃길 3052 — 9시 (0.000, 0.51455 · 8.94h) ↔ 3시 (1.000, 0.52778 · 3.11h) */
    if (M.cherry_path) {
      const C = M.cherry_path;
      C.W = 27104; C.H = 15246; C.SPAN = 56; C.cols = 11; C.rows = 11; C.maskW = 4224; C.maskH = 2376; C.navDS = 12; C.navClear = 4;
      C.asset = 'assets/maps/cherry_v3/'; C.mmSrc = 'assets/maps/cherry_v3/minimap.jpg';
      C.spawn = [0.06696, 0.51455];
      C.portals = [
        { id: 'to_citadel', kind: 'boundary', target: 'silver_citadel', u: 0.0, v: 0.51455, r: 650, label: '🌸 9시 서쪽 성문 — ③ 백은의 성채', arrive: { map: 'silver_citadel', u: 0.97034, v: 0.5471 } },
        { id: 'to_fairy_forest', kind: 'boundary', target: 'fairy_forest', u: 1.0, v: 0.52778, r: 650, label: '🌸 3시 동쪽 — ④ 요정의 안개숲', arrive: { map: 'fairy_forest', u: 0.068807, v: 0.497283 } }
      ];
    }
    /* ③ 백은의 성채 — 동문 → 벚꽃길 9시 도착지 (0.06696, 0.51455) */
    if (M.silver_citadel) (M.silver_citadel.portals || []).forEach(p => { if (p.id === 'to_cherry_path') { p.arrive = { map: 'cherry_path', u: 0.06696, v: 0.51455 }; p.label = '③ 동문 벚꽃길 입구 포탈 (→ 🌸 벚꽃길 9시 서문)'; } });
    /* ④ 요정의 안개숲 3054 — 9시 (0.000, 0.49728 · 9.01h) ↔ 12시 (0.4993, 0.012 · 12.00h) ↔ 3시 예약 */
    if (M.fairy_forest) {
      const F = M.fairy_forest;
      F.W = 27104; F.H = 15246; F.SPAN = 66; F.cols = 11; F.rows = 11; F.maskW = 4224; F.maskH = 2376; F.navDS = 12; F.navClear = 4;
      F.asset = 'assets/maps/fairy_v2/'; F.mmSrc = 'assets/maps/fairy_v2/minimap.jpg';
      F.spawn = [0.06881, 0.49728];
      F.portals = [
        { id: 'to_cherry_path', kind: 'boundary', target: 'cherry_path', u: 0.0, v: 0.49728, r: 650, label: '④ 9시 서문 포탈 (→ 🌸 벚꽃길 3시 출구)', arrive: { map: 'cherry_path', u: 0.933036, v: 0.527778 } },
        { id: 'to_winter_field', kind: 'boundary', target: 'winter_field', u: 0.4993, v: 0.012, r: 650, label: '④ 12시 북단 서리 길 (→ 🌨️ 백야의 설원 6시 입구)', arrive: { map: 'winter_field', u: 0.5, v: 0.955 } },
        { id: 'to_next_east', kind: 'reserved', target: null, u: 1.0, v: 0.49728, r: 650, label: '④ 3시 동단 출구 (다음 지역 예약)' }
      ];
      (F.zones || []).forEach(z => {
        if (z.id === 'fairy_west') {
          if (z.anchors && z.anchors[1]) { z.anchors[1] = [0.090, 0.500]; }   /* v5.6.52: 새 9시 입구 안쪽 (walk=255 실측) */
          if (z.camps && z.camps[1]) { z.camps[1].u = 0.090; z.camps[1].v = 0.500; }
        }
      });
    }
    /* 4.5 백야의 설원 SPAN 58 — 6시 (0.500, 0.985 · 6.00h) ↔ 12시 예약 (0.500, 0.012) */
    if (M.winter_field) {
      const WF = M.winter_field;
      WF.W = 27104; WF.H = 15246; WF.SPAN = 58; WF.cols = 11; WF.rows = 11; WF.maskW = 4224; WF.maskH = 2376; WF.navDS = 12; WF.navClear = 4;
      WF.asset = 'assets/maps/winter_v2/'; WF.mmSrc = 'assets/maps/winter_v2/minimap.jpg';
      WF.spawn = [0.5, 0.955];
      WF.portals = [
        { id: 'to_fairy_forest', kind: 'boundary', target: 'fairy_forest', u: 0.5, v: 0.985, r: 650, label: '🌨️ 6시 하단 입구 (→ ④ 요정의 안개숲 12시)', arrive: { map: 'fairy_forest', u: 0.4993, v: 0.030 } },
        { id: 'to_next_north', kind: 'reserved', target: null, u: 0.5, v: 0.012, r: 650, label: '🌨️ 12시 상단 출구 (다음 지역 예약)' }
      ];
      if (window.JIU_WINTER) { try { window.JIU_WINTER.neighbor = { map: 'fairy_forest', portal: { id: 'to_winter_field', kind: 'boundary', target: 'winter_field', u: 0.4993, v: 0.012, r: 650, label: '④ 12시 북단 서리 길 (→ 🌨️ 백야의 설원 6시 입구)', arrive: { map: 'winter_field', u: 0.5, v: 0.955 } } }; } catch (eW) {} }
    }
    if (Array.isArray(CONT.portals)) {
      CONT.portals.forEach(p => {
        if (p.map === 'island' && p.id === 'to_highway') { p.u = 0.972; p.v = 0.500; p.arrive = { map: 'bridge', u: 0.030, v: 0.500 }; }
        if (p.map === 'bridge' && p.id === 'to_island') { p.u = 0.0; p.v = 0.500; p.arrive = { map: 'island', u: 0.955, v: 0.500 }; }
        if (p.map === 'bridge' && p.id === 'to_gateway') { p.u = 1.0; p.v = 0.500; p.arrive = { map: 'highway', u: 0.026, v: 0.500 }; }
        if (p.map === 'highway' && p.id === 'to_island') { p.u = 0.0; p.v = 0.500; p.arrive = { map: 'bridge', u: 0.970, v: 0.500 }; }
        if (p.map === 'silver_citadel' && p.id === 'to_cherry_path') { p.arrive = { map: 'cherry_path', u: 0.06696, v: 0.51455 }; }
        if (p.map === 'cherry_path' && p.id === 'to_citadel') { p.u = 0.0; p.v = 0.51455; p.arrive = { map: 'silver_citadel', u: 0.97034, v: 0.5471 }; }
        if (p.map === 'cherry_path' && p.id === 'to_fairy_forest') { p.u = 1.0; p.v = 0.52778; p.arrive = { map: 'fairy_forest', u: 0.068807, v: 0.497283 }; }
        if (p.map === 'fairy_forest' && p.id === 'to_cherry_path') { p.u = 0.0; p.v = 0.49728; p.arrive = { map: 'cherry_path', u: 0.933036, v: 0.527778 }; }
      });
    }
    window.__JIU_CONT_OVERLAY_5652__ = { bridge: !!M.bridge, cherry: !!M.cherry_path, fairy: !!M.fairy_forest, winter: !!M.winter_field, at: Date.now() };
  } catch (e) { try { (window.__errors = window.__errors || []).push('cont5652:' + (e && e.message)); } catch (e2) {} }
})();
'''
rep("const CONT_KEYS = CONT.keys;", OVERLAY + "const CONT_KEYS = CONT.keys;", 1, 'overlay_5652')

# ── 6-b) 레거시 경로 잔존 제거 (CSS #bgFallback · MAP_DEFS tiles/mmSrc) ──
rep("assets/maps/bridge_v1/minimap.jpg", "assets/maps/bridge_v2/minimap.jpg", 2, 'legacy_bridge_mini')
rep("assets/maps/winter_field_15x15/minimap.jpg", "assets/maps/winter_v2/minimap.jpg", 2, 'legacy_winter_mini')
rep("t.push('assets/maps/bridge_v1/tile_r' + r + '_c' + c + '.webp')", "t.push('assets/maps/bridge_v2/tile_r' + r + '_c' + c + '.webp')", 1, 'legacy_bridge_tiles')
rep("for (let r = 0; r < 15; r++) for (let c = 0; c < 15; c++) t.push('assets/maps/winter_field_15x15/tile_r' + r + '_c' + c + '.webp')", "for (let r = 0; r < 11; r++) for (let c = 0; c < 11; c++) t.push('assets/maps/winter_v2/tile_r' + r + '_c' + c + '.webp')", 1, 'legacy_winter_tiles')

# ── 7) sayBubble — 장소 한마디 훅 (히어로 스토리 뒤 · 629줄 팩 앞) ──
rep("  let line = heroLine;\n  if (!line) { try { line = v5629PackLine(u, key, pers); } catch (e) {} }   // v5.6.29: 629줄 대사팩 + pickNoRepeat",
    "  let line = heroLine;\n  if (!line) { try { line = (typeof window.v5652LocationLine === 'function') ? window.v5652LocationLine(u.comp, { map: state.map, zoneId: (state.zoneDef || {}).id, safeZone: (safeZoneAtWorld(u.x, u.z) || {}).id }) : null; } catch (e52L) {} }   /* v5.6.52: 15:05 대사팩 60줄 — 장소 한마디 */\n  if (!line) { try { line = v5629PackLine(u, key, pers); } catch (e) {} }   // v5.6.29: 629줄 대사팩 + pickNoRepeat", 1, 'saybubble_loc')

# ── 8) 세아 성역 장판 v3 — 2레이어 역회전 + InstancedMesh 벚꽃잎 38 + 1초 틱 + 펄스 ──
rep("    HEAL_TICK_S: 3.0,", "    HEAL_TICK_S: 1.0,   /* v5.6.52: 3초→1초 틱 — 3m 본인 1.7%/s · 동료 1.0%/s · 5m 본인 1.0%/s · 동료 0.5%/s */", 1, 'aura_tick')
rep("    EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v5649.webp?v=5651',", "    EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v3.webp?v=5652',   /* v5.6.52: 성역 장판 v3 AAA 양각 로즈윈도우 (1024² RGBA) */", 1, 'aura_art')
rep_line("  const AURA = { group: null,",
         "  const AURA = { group: null, mesh: null, mat: null, tex: null, texErr: null, scale: 1, rot: 0, focusT: 0, focusUntil: 0, healT: 0, ticks: 0, lastHeal: null, lastFocusAt: 0, gallery: false, ownerCid: null, startedAt: 0, pulseT: 0, pulseN: 0, meshOuter: null, meshInner: null, matOuter: null, matInner: null, maskInner: null, maskOuter: null };", 'aura_const')

NEW_ENSURE = r'''  const PET = { mesh: null, n: 0, data: [], tex: null, _dm: null };
  function v5646RadialMask(inner) {
    const cv = document.createElement('canvas'); cv.width = 256; cv.height = 256; const cx = cv.getContext('2d');
    const id = cx.createImageData(256, 256);
    const ss = function (a, b, t) { t = Math.max(0, Math.min(1, (t - a) / (b - a))); return t * t * (3 - 2 * t); };
    for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
      const u = (x + 0.5) / 256 - 0.5, v = (y + 0.5) / 256 - 0.5, r = Math.hypot(u, v) * 2;
      const a = inner ? (1 - ss(0.523, 0.535, r)) : ss(0.520, 0.532, r);
      const k = (y * 256 + x) * 4; id.data[k] = id.data[k + 1] = id.data[k + 2] = Math.round(a * 255); id.data[k + 3] = 255;
    }
    cx.putImageData(id, 0, 0);
    const tx = new THREE.CanvasTexture(cv); tx.minFilter = THREE.LinearFilter; tx.magFilter = THREE.LinearFilter; tx.generateMipmaps = false; return tx;
  }
  function v5646EnsureAura() {
    if (AURA.group) return AURA.group;
    try {
      if (!AURA.tex && !AURA.texErr) {
        const ld = new THREE.TextureLoader();
        AURA.tex = ld.load(V5646.EL_AURA_ART, function (t) { try { t.needsUpdate = true; } catch (e0) {} }, undefined, function () { AURA.texErr = 'load_failed'; });
        AURA.tex.wrapS = AURA.tex.wrapT = THREE.ClampToEdgeWrapping;
        AURA.tex.minFilter = THREE.LinearFilter; AURA.tex.magFilter = THREE.LinearFilter; AURA.tex.generateMipmaps = false;
        AURA.tex.encoding = THREE.sRGBEncoding;
      }
      if (!AURA.maskInner) { AURA.maskInner = v5646RadialMask(true); AURA.maskOuter = v5646RadialMask(false); }
      const geo = new THREE.PlaneGeometry(1, 1);
      const matOuter = new THREE.MeshBasicMaterial({ map: AURA.tex || null, color: 0xffffff, transparent: true, opacity: 0.80, depthWrite: false, side: THREE.DoubleSide, blending: THREE.NormalBlending, toneMapped: false, alphaMap: AURA.maskOuter });
      const matInner = new THREE.MeshBasicMaterial({ map: AURA.tex || null, color: 0xffffff, transparent: true, opacity: 0.62, depthWrite: false, side: THREE.DoubleSide, blending: THREE.NormalBlending, toneMapped: false, alphaMap: AURA.maskInner });
      const meshInner = new THREE.Mesh(geo, matInner); meshInner.rotation.x = -Math.PI / 2; meshInner.renderOrder = 2; meshInner.frustumCulled = false; meshInner.name = 'v5646_sea_sanctuary_aura_inner';
      const meshOuter = new THREE.Mesh(geo, matOuter); meshOuter.rotation.x = -Math.PI / 2; meshOuter.renderOrder = 2; meshOuter.frustumCulled = false; meshOuter.name = 'v5646_sea_sanctuary_aura_outer';
      const grp = new THREE.Group();
      grp.name = 'v5646_sea_sanctuary_aura_group';
      grp.add(meshOuter); grp.add(meshInner);
      const sideWu = V5646.AURA_PLANE_SIDE_M * V5646.WU_PER_M;
      grp.scale.setScalar(sideWu * AURA.scale);
      scene.add(grp);
      AURA.group = grp; AURA.mesh = meshOuter; AURA.meshOuter = meshOuter; AURA.meshInner = meshInner; AURA.mat = matOuter; AURA.matOuter = matOuter; AURA.matInner = matInner; AURA.startedAt = nowMs();
      return grp;
    } catch (e) { try { window.__errors && window.__errors.push('v5646aura:' + (e && e.message)); } catch (e2) {} return null; }
  }
  function v5646EnsurePetals() {
    if (PET.mesh) return PET.mesh;
    try {
      if (!PET.tex) {
        const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64; const cx = cv.getContext('2d');
        const gr = cx.createRadialGradient(30, 30, 2, 32, 32, 30); gr.addColorStop(0, 'rgba(255,248,251,1)'); gr.addColorStop(0.55, 'rgba(255,226,237,0.96)'); gr.addColorStop(1, 'rgba(255,214,229,0)');
        cx.fillStyle = gr; cx.beginPath(); cx.ellipse(32, 34, 21, 29, 0.45, 0, Math.PI * 2); cx.fill();
        cx.globalCompositeOperation = 'destination-out'; cx.beginPath(); cx.ellipse(47, 15, 9, 12, 0.45, 0, Math.PI * 2); cx.fill(); cx.globalCompositeOperation = 'source-over';
        PET.tex = new THREE.CanvasTexture(cv); PET.tex.minFilter = THREE.LinearFilter; PET.tex.magFilter = THREE.LinearFilter; PET.tex.generateMipmaps = false;
      }
      const N = 38;
      const geo = new THREE.PlaneGeometry(1, 1);
      const mat = new THREE.MeshBasicMaterial({ map: PET.tex, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.NormalBlending, toneMapped: false, opacity: 0.94 });
      const im = new THREE.InstancedMesh(geo, mat, N);
      im.frustumCulled = false; im.renderOrder = 3; im.name = 'v5652_sea_petals_instanced'; im.count = N;
      const c1 = new THREE.Color('#FFF0F5'), c2 = new THREE.Color('#FFD6E5'), col = new THREE.Color();
      PET.data = [];
      for (let i = 0; i < N; i++) {
        const a = (i * 2.399963) % (Math.PI * 2), rr = 1.2 + ((i * 7) % 10) / 10 * 3.7;
        PET.data.push({ a: a, r: rr, h: 0.16 + ((i * 5) % 11) / 11 * 1.75, ph: (i * 1.7) % 6.283, sp: 0.35 + ((i * 3) % 7) / 7 * 0.55, sz: 0.085 + ((i * 11) % 5) / 5 * 0.075, rx: 0.7 + (i % 5) * 0.35, ry: 0.6 + (i % 3) * 0.5, wob: 0.22 + (i % 4) * 0.12 });
        col.copy(c1).lerp(c2, (i % 7) / 6); im.setColorAt(i, col);
      }
      if (im.instanceColor) im.instanceColor.needsUpdate = true;
      PET.mesh = im; PET.n = N; scene.add(im);
      return im;
    } catch (e) { return null; }
  }
'''
rep_span("  function v5646EnsureAura() {", "  function v5646SetFocus(sec) {", NEW_ENSURE, 'aura_ensure')

NEW_HEAL = r'''  function v5646AuraHeal(seaU) {
    try {
      const focused = AURA.focusT > 0;
      const sc = AURA.scale;
      /* 실제 판정 반경 = 링 텍스처 기준(10m × scale) · 외곽/내부 반경(wu) */
      const rOuterM = V5646.AURA_RADIUS_M * sc, rInnerM = V5646.AURA_INNER_M * sc;
      const rOuterW = rOuterM * V5646.WU_PER_M, rInnerW = rInnerM * V5646.WU_PER_M;
      const hits = []; let healedAny = 0;
      const list = (typeof partyUnits !== 'undefined' && partyUnits) ? partyUnits : [];
      for (let i = 0; i < list.length; i++) {
        const u = list[i]; if (!u || !u.alive || !u.comp) continue;
        const c = u.comp; const d = Math.hypot((u.x || 0) - (seaU.x || 0), (u.z || 0) - (seaU.z || 0)); const dM = d / V5646.WU_PER_M;
        const isSelf = c.key === 'sea';
        let zone = null, pct = 0;
        /* v5.6.52: 1초 틱 — 3m 본인 1.7%/s · 동료 1.0%/s · 5m 본인 1.0%/s · 동료 0.5%/s */
        if (focused) { if (d <= rOuterW + 1e-6) { zone = 'focus3m'; pct = isSelf ? 0.017 : 0.010; } }
        else if (d <= rInnerW + 1e-6) { zone = 'inner3m'; pct = isSelf ? 0.017 : 0.010; }
        else if (d <= rOuterW + 1e-6) { zone = 'outer5m'; pct = isSelf ? 0.010 : 0.005; }
        if (!zone) continue;
        const amt = Math.max(1, Math.round((c.hpMax || 1) * pct));
        const before = u.hp; u.hp = Math.min(c.hpMax, u.hp + amt); const healed = Math.max(0, Math.round(u.hp - before));
        if (healed > 0) {
          healedAny += healed;
          try { const hh = (typeof MODELS !== 'undefined' && MODELS[u.kind] ? MODELS[u.kind].nativeH * uBase(u) : 0.9) * 0.82; spawnFloater(u.x + rand(-0.05, 0.05), hh, u.z, '+HP ' + healed, 'heal', '#b9ffc8', u.id); } catch (eF) {}
          try { v5626AddThreatFromHeal(u, healed); } catch (eT) {}
          try { spawnRing(u.x, u.z, 0xfff4c8, 0.10, 0.55, 0.45, 0.03, 0.62, true); } catch (eFG) {}   /* v5.6.52: 발밑 성광 */
        }
        hits.push({ cid: c.id, name: c.name, key: c.key, self: isSelf, zone: zone, pctPct: +(pct * 100).toFixed(1), distM: +dM.toFixed(2), hpBefore: Math.round(before), hpAfter: Math.round(u.hp), hpMax: Math.round(c.hpMax), healed: healed });
      }
      AURA.ticks++;
      AURA.pulseT = 0.45; AURA.pulseN = (AURA.pulseN || 0) + 1;
      const popN = hits.filter(function (h) { return h.healed > 0; }).length;
      AURA.lastHeal = { at: nowMs(), focused: focused, scale: +sc.toFixed(3), rOuterM: +rOuterM.toFixed(2), rInnerM: +rInnerM.toFixed(2), healedAny: healedAny, hits: hits, tick: AURA.ticks, tickS: V5646.HEAL_TICK_S, popups: popN };
      state.lastV5646AuraHeal = AURA.lastHeal;
      state.lastV5652AuraPulse = { at: nowMs(), n: AURA.pulseN, tick: AURA.ticks, healedAny: healedAny, popups: popN };
      /* 장판 펄스 + 성광 — 매 1초 틱 */
      if (healedAny > 0) { try { spawnRing(seaU.x, seaU.z, 0xfff4d6, 0.12, rOuterW * 0.6, 0.42, 0.04, 0.5, true); } catch (eR) {} }
      return AURA.lastHeal;
    } catch (e) { return null; }
  }

'''
rep_span("  function v5646AuraHeal(seaU) {", "  function v5646AuraTick(dt, t) {", NEW_HEAL, 'aura_heal')

NEW_TICK = r'''  function v5646AuraTick(dt, t) {
    try {
      const tg = v5646SeaPresenter();
      if (!tg) { if (AURA.group) AURA.group.visible = false; if (PET.mesh) PET.mesh.visible = false; return; }
      if (!AURA.group) v5646EnsureAura();
      if (!AURA.group) return;
      const u = tg.u;
      AURA.gallery = tg.gallery; AURA.ownerCid = (u.comp && u.comp.id) || 'gallery';
      AURA.group.visible = true;
      AURA.group.position.set(u.x || 0, 0.022, u.z || 0);
      AURA.rot += V5646.AURA_ROT_RAD_S * dt; if (AURA.rot > Math.PI * 2) AURA.rot -= Math.PI * 2;
      /* v5.6.52: 이중 역회전 레이어 — 바깥 +0.6°/s · 안쪽 −0.9°/s (NormalBlending · radial alpha mask) */
      if (AURA.meshOuter) AURA.meshOuter.rotation.z = AURA.rot;
      if (AURA.meshInner) AURA.meshInner.rotation.z = -AURA.rot * 1.5;
      const op = 0.75 + 0.085 * Math.sin((t || 0) * (2 * Math.PI / V5646.AURA_BREATH_PERIOD_S));
      AURA.matOuter.opacity = Math.max(V5646.AURA_OP_MIN, Math.min(V5646.AURA_OP_MAX, op));
      AURA.matInner.opacity = Math.max(0.55, Math.min(0.68, 0.615 - 0.05 * Math.sin((t || 0) * (2 * Math.PI / V5646.AURA_BREATH_PERIOD_S))));
      if (AURA.pulseT > 0) AURA.pulseT = Math.max(0, AURA.pulseT - dt);
      const pEnv = AURA.pulseT > 0 ? (AURA.pulseT / 0.45) : 0;
      if (pEnv > 0) { AURA.matOuter.opacity = Math.min(0.95, AURA.matOuter.opacity + 0.16 * pEnv); AURA.matInner.opacity = Math.min(0.8, AURA.matInner.opacity + 0.10 * pEnv); }
      if (AURA.focusT > 0) AURA.focusT = Math.max(0, AURA.focusT - dt);
      const target = (AURA.focusT > 0) ? V5646.AURA_FOCUS_SCALE : 1.0;
      const rate = (1.0 - V5646.AURA_FOCUS_SCALE) / V5646.AURA_FOCUS_TWEEN_S;
      const diff = target - AURA.scale;
      if (Math.abs(diff) > 1e-4) AURA.scale += Math.max(-rate * dt, Math.min(rate * dt, diff)); else AURA.scale = target;
      const sideWu = V5646.AURA_PLANE_SIDE_M * V5646.WU_PER_M;
      AURA.group.scale.setScalar(sideWu * AURA.scale * (1 + 0.03 * pEnv));
      /* v5.6.52: 3D 벚꽃잎 — InstancedMesh 1콜 · 38장 (#FFF0F5~#FFD6E5) 부유·회전 */
      try {
        const im = v5646EnsurePetals();
        if (im) {
          const cnt = state.lite ? Math.ceil(PET.n / 2) : PET.n; im.count = cnt; im.visible = true;
          const dm = PET._dm || (PET._dm = new THREE.Object3D());
          for (let i = 0; i < cnt; i++) {
            const p = PET.data[i]; const ang = p.a + (t || 0) * p.sp * 0.35;
            const radM = p.r + Math.sin((t || 0) * 0.6 + p.ph) * p.wob;
            const x = (u.x || 0) + Math.cos(ang) * radM * V5646.WU_PER_M * AURA.scale;
            const z = (u.z || 0) + Math.sin(ang) * radM * V5646.WU_PER_M * AURA.scale;
            const y = 0.10 + p.h * (0.72 + 0.28 * AURA.scale) + Math.sin((t || 0) * (0.9 + p.sp) + p.ph) * 0.15;
            dm.position.set(x, y, z);
            dm.rotation.set((t || 0) * p.rx + p.ph, (t || 0) * p.ry + p.a, Math.sin((t || 0) * 0.8 + p.ph) * 0.9);
            dm.scale.setScalar(p.sz);
            dm.updateMatrix(); im.setMatrixAt(i, dm.matrix);
          }
          im.instanceMatrix.needsUpdate = true;
        }
      } catch (eP52) {}
      state.v5652AuraDiag = { layers: 2, outerRotDegPerS: V5646.AURA_ROT_DEG_S, innerRotDegPerS: -0.9, outerRotDeg: +((AURA.rot * 180 / Math.PI) % 360).toFixed(3), innerRotDeg: +(((-AURA.rot * 1.5) * 180 / Math.PI) % 360).toFixed(3), blending: 'NormalBlending', petalMesh: PET.mesh ? 'InstancedMesh' : null, petalCount: PET.n, petalVisibleCount: PET.mesh ? PET.mesh.count : 0, petalDrawCalls: PET.mesh ? 1 : 0, pulseN: AURA.pulseN || 0, healTickS: V5646.HEAL_TICK_S, lastPulse: state.lastV5652AuraPulse || null, scale: +AURA.scale.toFixed(3) };
      if (!tg.gallery && state.playing && state.view === 'battle') {
        AURA.healT += dt;
        if (AURA.healT >= V5646.HEAL_TICK_S) { AURA.healT -= V5646.HEAL_TICK_S; v5646AuraHeal(u); }
      } else { AURA.healT = 0; }
    } catch (e) { try { v56Err('v5646auraTick', e); } catch (e2) {} }
  }

'''
rep_span("  function v5646AuraTick(dt, t) {", "  function v5646AuraInfo() {", NEW_TICK, 'aura_tick_fn')

NEW_INFO = r'''  function v5646AuraInfo() {
    const tg = v5646SeaPresenter();
    const sc = AURA.scale;
    const tex = AURA.tex; const img = tex && tex.image;
    return {
      ver: V5646.VER, active: !!tg, gallery: AURA.gallery, ownerCid: AURA.ownerCid,
      visible: !!(AURA.group && AURA.group.visible), mesh: !!AURA.mesh,
      planeSideM: V5646.AURA_PLANE_SIDE_M, planeSideWu: +(V5646.AURA_PLANE_SIDE_M * V5646.WU_PER_M).toFixed(4),
      scale: +sc.toFixed(4), radiusM: +(V5646.AURA_RADIUS_M * sc).toFixed(3), innerM: +(V5646.AURA_INNER_M * sc).toFixed(3), radiusWu: +(V5646.AURA_RADIUS_M * sc * V5646.WU_PER_M).toFixed(4),
      focused: AURA.focusT > 0, focusRemainSec: +AURA.focusT.toFixed(2), focusUntil: AURA.focusUntil || null, focusCount: (state.v5646AuraFocusCount || 0),
      rotationDeg: +((AURA.rot * 180 / Math.PI) % 360).toFixed(3), rotDegPerSec: V5646.AURA_ROT_DEG_S,
      opacity: AURA.mat ? +AURA.mat.opacity.toFixed(4) : null, opacityOuter: AURA.matOuter ? +AURA.matOuter.opacity.toFixed(4) : null, opacityInner: AURA.matInner ? +AURA.matInner.opacity.toFixed(4) : null, opMin: V5646.AURA_OP_MIN, opMax: V5646.AURA_OP_MAX,
      textureLoaded: !!(img && img.width), texW: img ? img.width : 0, texH: img ? img.height : 0, texSrc: (img && img.src) ? String(img.src).split('/').slice(-1)[0] : null, texErr: AURA.texErr,
      worldPos: AURA.group ? [+AURA.group.position.x.toFixed(3), +AURA.group.position.y.toFixed(3), +AURA.group.position.z.toFixed(3)] : null,
      healTickS: V5646.HEAL_TICK_S, ticks: AURA.ticks, lastHeal: AURA.lastHeal ? { at: AURA.lastHeal.at, focused: AURA.lastHeal.focused, rOuterM: AURA.lastHeal.rOuterM, rInnerM: AURA.lastHeal.rInnerM, healedAny: AURA.lastHeal.healedAny, hits: AURA.lastHeal.hits, tickS: AURA.lastHeal.tickS, popups: AURA.lastHeal.popups } : null,
      v5652: state.v5652AuraDiag || null, lastPulse: state.lastV5652AuraPulse || null,
      passive: { magicMul: V5646.SEA_MAGIC_MUL, basicMul: V5646.SEA_BASIC_MUL, innerPctPerSec: { ally: 1.0, self: 1.7 }, outerPctPerSec: { ally: 0.5, self: 1.0 }, focusNote: 'v5.6.52: 1초 틱 · 3m 본인 1.7%/s · 동료 1.0%/s · 5m 본인 1.0%/s · 동료 0.5%/s · 활성화 시 3m 집중' },
    };
  }

'''
rep_span("  function v5646AuraInfo() {", "  /* ───────────────────────── 2) 세아 패시브 데미지 규칙", NEW_INFO, 'aura_info')

# 정령 첫 소환 훅
rep("      state.lastV5646SpiritSpawn = { at: now, ownerCid: c.id, ownerName: c.name, el: el, elKo: V5646.EL_KO[el], unitId: made.su.id, tint: made.tint };",
    "      state.lastV5646SpiritSpawn = { at: now, ownerCid: c.id, ownerName: c.name, el: el, elKo: V5646.EL_KO[el], unitId: made.su.id, tint: made.tint };\n      try { if (typeof window.v5652SpiritFirstSummon === 'function') window.v5652SpiritFirstSummon(c, el, sp); } catch (e52S) {}   /* v5.6.52: 15:05 대사팩 — 정령 첫 소환 25줄 */", 1, 'spirit_hook')

# ── 9) 사운드 언락 시 리얼 첨벙 SFX 디코드 ──
rep("    if (sfx['_packKick'] !== true) { sfx['_packKick'] = true; try { SFX_PACK.load(); } catch (e) {} }   // v5.6.24: SFX 팩 6종 최초 언락 후 1회 백그라운드 로드",
    "    if (sfx['_packKick'] !== true) { sfx['_packKick'] = true; try { SFX_PACK.load(); } catch (e) {} }   // v5.6.24: SFX 팩 6종 최초 언락 후 1회 백그라운드 로드\n    if (sfx['_splashKick'] !== true) { sfx['_splashKick'] = true; try { if (typeof window.v5652SplashSfxLoad === 'function') window.v5652SplashSfxLoad(); } catch (e52K) {} }   /* v5.6.52: 리얼 CC0 첨벙 물소리 4종 디코드 */", 1, 'splash_sfx_kick')

# ── 10) 메인 루프 v5652Tick ──
rep("  try { if (typeof window.v5646Tick === 'function') window.v5646Tick(rawDt, t); } catch (e46) { v56Err('v5646', e46); }   /* v5.6.46: 세아 성역 장판(회전·호흡·5m 축소·3초 힐) + 정령 소환 5속성 */",
    "  try { if (typeof window.v5646Tick === 'function') window.v5646Tick(rawDt, t); } catch (e46) { v56Err('v5646', e46); }   /* v5.6.46: 세아 성역 장판(회전·호흡·5m 축소·1초 힐 v5.6.52) + 정령 소환 5속성 */\n  try { if (typeof window.v5652Tick === 'function') window.v5652Tick(rawDt, t); } catch (e52) { v56Err('v5652', e52); }   /* v5.6.52: AUTO 워치독 · 첨벙 4×4 + 4D 물소리 · 대사팩 큐 */", 1, 'main_loop_tick')

# ── 11) 여정 휠 다이어트 — URL + 보스 Lv 잠금 표시 ──
rep_line("  const RUMOR_URL = 'assets/story_v5638/rumor_wheel_lines.json?v=5651';",
         "  const RUMOR_URL = 'assets/story_v5638/rumor_wheel_lines_v5652.json?v=5652';   /* v5.6.52 #91127·#91140·#91154: 여정 휠 다이어트 58→15 (지역 대표 11 + 핵심 보스 4 · 보스 Lv 기준 · 생존 시에만) */", 'rumor_url')
rep('data-rw="all">전체 58</button>', 'data-rw="all">전체 15</button>', 1, 'rumor_btn')
rep("    const _lk51 = (typeof window.v5651LockInfo === 'function') ? window.v5651LockInfo(_mk51) : null;",
    "    const _lk51 = (typeof window.v5652WheelLock === 'function') ? window.v5652WheelLock(it, _mk51) : ((typeof window.v5651LockInfo === 'function') ? window.v5651LockInfo(_mk51) : null);   /* v5.6.52: 보스는 보스 Lv 기준 잠금 */", 1, 'wheel_lock_fn')
rep("      acts = '<button class=\"jw-act\" type=\"button\" disabled style=\"opacity:.55;cursor:not-allowed\">🔒 Lv.' + _lk51.need + ' 필요</button><div class=\"jw-confirm\"><span>' + esc(_lk51.name) + ' — Lv.' + _lk51.need + ' 이상부터 이동할 수 있습니다 (현재 Lv.' + _lk51.lv + ')</span></div>';",
    "      acts = '<button class=\"jw-act\" type=\"button\" disabled style=\"opacity:.55;cursor:not-allowed\">🔒 ' + (_lk51.isBoss ? ('보스 Lv.' + _lk51.need + ' 필요') : ('Lv.' + _lk51.need + ' 필요')) + '</button><div class=\"jw-confirm\"><span>' + esc(_lk51.name) + ' — ' + (_lk51.isBoss ? ('보스 Lv.' + _lk51.need) : ('Lv.' + _lk51.need)) + ' 이상부터 ' + (_lk51.isBoss ? '잡을 수' : '이동할 수') + ' 있습니다 (현재 Lv.' + _lk51.lv + ')</span></div>';", 1, 'wheel_lock_html')

# ── 12) NPC 인사말에 15:05 대사팩 한마디 (상점 2곳 렌더) ──
NPC_OLD = "'<div class=\"ns-greet\">' + escHtml(npc.greeting || '') + '</div>' +"
NPC_NEW = "'<div class=\"ns-greet\">' + escHtml(npc.greeting || '') + (function () { try { var _l52 = (typeof window.v5652NpcGreeting === 'function') ? window.v5652NpcGreeting(npc.id, state.map, (state.zoneDef || {}).id, (safeZoneAtWorld(karinaUnit ? karinaUnit.x : 0, karinaUnit ? karinaUnit.z : 0) || {}).id) : null; return _l52 ? ('<br><span style=\"opacity:.92\">' + escHtml(_l52) + '</span>') : ''; } catch (e52N) { return ''; } })() + '</div>' +"
rep(NPC_OLD, NPC_NEW, 2, 'npc_greeting')

# ── 12-b) 여정 휠 내부 스코프 훅 — 보스 리스폰 대기 중이면 숨김 + 스냅샷 공개 ──
rep("    const all = (RW.items || []).map(function (it, i) { const mm = meta(it); return { it: it, i: i, lvMin: mm.lvMin, lvMax: mm.lvMax }; });",
    "    const all = (RW.items || []).filter(function (it) { try { if (it && it.isBossRumor && it.bossKind && typeof window.v5652BossAlive === 'function' && !window.v5652BossAlive(it.bossMapKey || it.mapKey, it.bossKind)) { state.v5652WheelHiddenBoss = (state.v5652WheelHiddenBoss || 0) + 1; state.lastV5652WheelHidden = { at: Date.now(), id: it.id, kind: it.bossKind, map: it.bossMapKey || it.mapKey }; return false; } } catch (eH52) {} return true; }).map(function (it, i) { const mm = meta(it); return { it: it, i: i, lvMin: mm.lvMin, lvMax: mm.lvMax }; });   /* v5.6.52 #91154: 보스 리스폰 대기 중이면 여정에서 숨김 */", 1, 'wheel_boss_filter')
rep("    if (it.isBossRumor && !bossOk) return;",
    "    if (it.isBossRumor && !bossOk) return;\n    try { if (it.isBossRumor && it.bossKind && typeof window.v5652BossStatus === 'function') { const _bs52 = window.v5652BossStatus(it.bossMapKey || it.mapKey, it.bossKind); if (!_bs52.alive) { state.v5652WheelBossBlocked = (state.v5652WheelBossBlocked || 0) + 1; toast((it.bossName || '보스') + ' — 아직 리스폰 대기 중 (' + Math.ceil((_bs52.cdRemainMs || 0) / 1000) + '초 남음)', ''); return; } } } catch (eB52) {}   /* v5.6.52 #91154 */", 1, 'wheel_boss_act')
rep("    RW.vis = rwFilter();                       /* 매 렌더마다 재계산 — 열 때·레벨업 즉시 반영 (#83092) */",
    "    RW.vis = rwFilter();                       /* 매 렌더마다 재계산 — 열 때·레벨업 즉시 반영 (#83092) */\n    try { window.__v5652Wheel = { at: Date.now(), source: RW.source, total: RW.items.length, original: 58, items: RW.items.map(function (x) { return { id: x.id, mapKey: x.mapKey, zoneId: x.zoneId, zoneName: x.zoneName, category: x.category, title: x.title, isBossRumor: !!x.isBossRumor, bossKind: x.bossKind || null, bossLv: x.bossLv || null, bossName: x.bossName || null, bossMapKey: x.bossMapKey || null, display: (x.recommendedLvMeta || {}).display || null }; }), vis: (RW.vis || []).map(function (z) { return z.it ? z.it.id : null; }), visCount: (RW.vis || []).length, hiddenBoss: state.v5652WheelHiddenBoss || 0, lastHidden: state.lastV5652WheelHidden || null, showAll: !!RW.showAll, myLv: RW.lastLv }; } catch (eW52) {}", 1, 'wheel_snapshot')

# ── 12-c) 스티어링 #91278·#91280 — «싸우면서 가기» 완치: 실제 진행 방향 기준 전방 ±110°·6.5wu + 근접 3.0wu 전방위 ──
OLD_PERC = """      /* v5.6.44 #85644: 비대칭 방향 인지 — 진행 방향 기준 전방(cosθ ≥ cos65°) 6.0wu / 후방·측후방 1.8wu (뒤쪽 몹 U턴 핑퐁 제거) */
      const _tdx = T.x - u.x, _tdz = T.z - u.z, _tdl = Math.hypot(_tdx, _tdz) || 1;
      const _fx = _tdx / _tdl, _fz = _tdz / _tdl, _cos75 = Math.cos(75 * Math.PI / 180);   /* v5.6.51 #89973: 전방 ±75° 교전 인지 */
      let _best = null, _bd = 1e9;
      for (const e of enemies) {
        if (!e || e.dying || e.hp <= 0 || e._returning) continue;
        if (safeZoneAtWorld(e.x, e.z)) continue;
        const _ex = e.x - u.x, _ez = e.z - u.z, _ed = Math.hypot(_ex, _ez);
        if (_ed < 1e-4) continue;
        const _cos = (_ex * _fx + _ez * _fz) / _ed;
        const _rad = (_cos >= _cos75) ? 6.5 : 1.8;   /* v5.6.51 #89973: 전방 ±75° · 6.5wu 교전 우선 (후방 1.8wu 유지) */
        if (_ed > _rad) continue;
        const _sc = _ed + (e.provoked ? -0.2 : 0);
        if (_sc < _bd) { _bd = _sc; _best = e; }
      }
      tgt = _best;
      state.lastV5644Percept = { at: Date.now(), fwd: 6.5, back: 1.8, tgt: tgt ? (tgt.variant || tgt.kind) : null, d: tgt ? +Math.hypot(tgt.x - u.x, tgt.z - u.z).toFixed(2) : null };
    }
"""
NEW_PERC = """      /* v5.6.52 #91278·#91280: «싸우면서 가기» — 최종 목적지가 아니라 실제 «지금 가는 방향»(속도 벡터 → 다음 웨이포인트 → 최종 목표 순) 기준
         전방 ±110° · 6.5wu + 근접 3.0wu 전방위 인지 → 길 따라 꺾어 가거나 옆에/뒤에 선 몹도 확실히 멈춰 싸운다 */
      const _vx = u.x - (T._px != null ? T._px : u.x), _vz = u.z - (T._pz != null ? T._pz : u.z);
      let _fx = 0, _fz = 0, _dirSrc = 'target';
      if (Math.hypot(_vx, _vz) > 1e-5) { _fx = _vx; _fz = _vz; _dirSrc = 'velocity'; }
      else {
        try { const _ns = u._nav; const _p = _ns && _ns.path; if (_p && _p.length >= 2 && _ns.idx < _p.length) { const _wp = _p[_ns.idx]; const _wx = _wp.x - u.x, _wz = _wp.z - u.z; if (Math.hypot(_wx, _wz) > 1e-4) { _fx = _wx; _fz = _wz; _dirSrc = 'waypoint'; } } } catch (eDir) {}
        if (!_fx && !_fz) { _fx = T.x - u.x; _fz = T.z - u.z; }
      }
      const _fl = Math.hypot(_fx, _fz) || 1; _fx /= _fl; _fz /= _fl;
      const _cos110 = Math.cos(110 * Math.PI / 180);   /* v5.6.52: 전방 ±110° (cos -0.342) */
      let _best = null, _bd = 1e9;
      for (const e of enemies) {
        if (!e || e.dying || e.hp <= 0 || e._returning) continue;
        if (safeZoneAtWorld(e.x, e.z)) continue;
        const _ex = e.x - u.x, _ez = e.z - u.z, _ed = Math.hypot(_ex, _ez);
        if (_ed < 1e-4) continue;
        const _cos = (_ex * _fx + _ez * _fz) / _ed;
        const _inFwd = (_ed <= 6.5) && (_cos >= _cos110);
        const _inNear = (_ed <= 3.0);   /* v5.6.52: 근접 3.0wu 전방위 */
        if (!_inFwd && !_inNear) continue;
        const _sc = _ed + (e.provoked ? -0.2 : 0) + (_inNear ? -0.2 : 0);
        if (_sc < _bd) { _bd = _sc; _best = e; }
      }
      tgt = _best;
      state.lastV5644Percept = { at: Date.now(), fwdDeg: 110, fwd: 6.5, near: 3.0, dirSrc: _dirSrc, fx: +_fx.toFixed(3), fz: +_fz.toFixed(3), vx: +_vx.toFixed(4), vz: +_vz.toFixed(4), tgt: tgt ? (tgt.variant || tgt.kind) : null, d: tgt ? +Math.hypot(tgt.x - u.x, tgt.z - u.z).toFixed(2) : null, cos: tgt ? +(((tgt.x - u.x) * _fx + (tgt.z - u.z) * _fz) / Math.max(1e-4, Math.hypot(tgt.x - u.x, tgt.z - u.z))).toFixed(3) : null, mode: T.mode, engaging: !!T.engaging };
    }
"""
rep(OLD_PERC, NEW_PERC, 1, 'fight_perception')
rep("      T.stopGameT += dt;\n      return true;\n    }\n    if (T.engaging) { T.engaging = false; }",
    "      T.stopGameT += dt; T._px = u.x; T._pz = u.z;\n      return true;\n    }\n    if (T.engaging) { T.engaging = false; }", 1, 'fight_pos_engaging')
rep("T.travelled += Math.hypot(u.x - T.lastX, u.z - T.lastZ); T.lastX = u.x; T.lastZ = u.z;\n    return true;\n  }\n  /* 그냥 달려가기",
    "T.travelled += Math.hypot(u.x - T.lastX, u.z - T.lastZ); T.lastX = u.x; T.lastZ = u.z; T._px = u.x; T._pz = u.z;\n    return true;\n  }\n  /* 그냥 달려가기", 1, 'fight_pos_march')
rep("T.travelled += Math.hypot(u.x - T.lastX, u.z - T.lastZ); T.lastX = u.x; T.lastZ = u.z;\n  return true;\n}\n\n",
    "T.travelled += Math.hypot(u.x - T.lastX, u.z - T.lastZ); T.lastX = u.x; T.lastZ = u.z; T._px = u.x; T._pz = u.z;\n  return true;\n}\n\n", 1, 'rush_pos')

# ── 12-d) «싸우면서 가기» 모드 보존 — 여정 휠 → 경유 자동이동 → 도착 맵 마지막 구간까지 T.mode='fight' ──
rep("        const r = startAutoTravel({ zoneId: it.zoneId, mapKey: mapKey, label: label });\n        if (r && r.ok) { try { toast((mode === 'rush' ? '달려가기' : '잡으면서 가기') + ' — ' + label + ' (다른 맵 경유 이동)', 'teal'); } catch (e3) {} }",
    "        const r = startAutoTravel({ zoneId: it.zoneId, mapKey: mapKey, label: label, mode: mode });   /* v5.6.52 #91278·#91280: mode 보존 */\n        try { state.lastV5652WheelTravel = { at: Date.now(), id: it.id, zoneId: it.zoneId, mapKey: mapKey, mode: mode, via: 'crossmap' }; } catch (eW52) {}\n        if (r && r.ok) { try { toast((mode === 'rush' ? '달려가기' : '잡으면서 가기') + ' — ' + label + ' (다른 맵 경유 이동)', 'teal'); } catch (e3) {} }", 1, 'rwact_crossmap_mode')
rep("      const r2 = v5625TravelToZone(it.zoneId, mode, label);\n      if (r2 && r2.ok) return;",
    "      try { state.lastV5652WheelTravel = { at: Date.now(), id: it.id, zoneId: it.zoneId, mapKey: mapKey, mode: mode, via: 'samemap' }; } catch (eW53) {}\n      const r2 = v5625TravelToZone(it.zoneId, mode, label);\n      if (r2 && r2.ok) return;", 1, 'rwact_samemap_mode')
rep("function startAutoTravel(target) {\n  if (!target || !karinaUnit) return { ok: false };\n  const tgtMap = target.mapKey || zoneMapOf(target.zoneId);\n  if (state.map === tgtMap) return autoMoveToZone(target.zoneId || mapEntranceZone(tgtMap), target.label || zoneLabelOf(target.zoneId || mapEntranceZone(tgtMap)));",
    "function startAutoTravel(target, modeArg) {\n  if (!target || !karinaUnit) return { ok: false };\n  const tgtMap = target.mapKey || zoneMapOf(target.zoneId);\n  /* v5.6.52 #91278·#91280: 여정 휠 «싸우면서 가기» 모드를 자동 이동 경로 전체에 보존 (rush 덮어쓰기 금지) */\n  const _wantMode = (modeArg === 'fight' || modeArg === 'rush') ? modeArg : ((target && (target.mode === 'fight' || target.mode === 'rush')) ? target.mode : null);\n  if (state.map === tgtMap) {\n    const _zid0 = target.zoneId || mapEntranceZone(tgtMap), _lab0 = target.label || zoneLabelOf(_zid0);\n    if (_wantMode === 'fight') { const _rf = v5625TravelToZone(_zid0, 'fight', _lab0); if (_rf && _rf.ok) { try { state.lastV5652AutoTravelMode = { at: Date.now(), mode: 'fight', route: 'same', ok: true }; } catch (eM1) {} return _rf; } }\n    const _ra = autoMoveToZone(_zid0, _lab0); try { state.lastV5652AutoTravelMode = { at: Date.now(), mode: _wantMode || 'auto', route: 'same_auto', ok: true }; } catch (eM2) {} return _ra;\n  }", 1, 'startAutoTravel_mode')
rep("  state.autoTravel = { zoneId: target.zoneId || null, label: target.label || (target.zoneId ? zoneLabelOf(target.zoneId) : mapNameOf(tgtMap)), targetMap: tgtMap, route: route.slice(), startedAt: Date.now(), portal: first };",
    "  state.autoTravel = { zoneId: target.zoneId || null, label: target.label || (target.zoneId ? zoneLabelOf(target.zoneId) : mapNameOf(tgtMap)), targetMap: tgtMap, route: route.slice(), startedAt: Date.now(), portal: first, travelMode: _wantMode };   /* v5.6.52: fight/rush 모드 경유 이동에도 보존 */\n  try { state.lastV5652AutoTravelMode = { at: Date.now(), mode: _wantMode, route: route.slice(), targetMap: tgtMap, ok: true }; } catch (eM3) {}", 1, 'autoTravel_mode_field')
rep("  if (state.map === at.targetMap) {\n    state.autoTravel = null;\n    const zid = at.zoneId || mapEntranceZone(at.targetMap);\n    try { if (zid) autoMoveToZone(zid, at.label); } catch (e) {}\n    return;\n  }",
    "  if (state.map === at.targetMap) {\n    state.autoTravel = null;\n    const zid = at.zoneId || mapEntranceZone(at.targetMap);\n    /* v5.6.52 #91278·#91280: «싸우면서 가기» 모드 = 목적 맵 도착 후 마지막 구간도 T.mode='fight' 로 주행 */\n    try { if (zid && at.travelMode === 'fight') { const _rf = v5625TravelToZone(zid, 'fight', at.label); if (_rf && _rf.ok) { try { state.lastV5652AutoTravelMode = { at: Date.now(), mode: 'fight', route: 'crossmap_arrive', ok: true }; } catch (eM5) {} return; } } } catch (eF52) {}\n    try { if (zid) autoMoveToZone(zid, at.label); } catch (e) {}\n    return;\n  }", 1, 'autoTravelTick_arrive_fight')

# ── 12-e) 정령 크기·딜 밸런스 (#91263·#91313·#91318·#91336·#91339) ──
rep("cm: 125, base: 0.781", "cm: 40, base: 0.250", 5, 'elem_models_size')
rep("    EL_FIRE_CD_S: 3.0, EL_FIRE_COEF: 1.75,   /* v5.6.47 #87523: 1.60→1.75 (🔥 화염 초당 0.583× = 1.75 ÷ 3초) */",
    "    EL_FIRE_CD_S: 3.0, EL_FIRE_COEF: 0.90,   /* v5.6.52 #91263·#91313·#91318: 1.75→0.90 (화염 초당 0.30× = 0.90 ÷ 3초) */", 1, 'el_fire_coef')
rep("    EL_LIGHTNING_CD_S: 1.25, EL_LIGHTNING_COEF: 0.45, EL_SHOCK_SEC: 3.0, EL_SHOCK_TICK_S: 1.0, EL_SHOCK_COEF: 0.12,",
    "    EL_LIGHTNING_CD_S: 1.80, EL_LIGHTNING_COEF: 0.25, EL_SHOCK_SEC: 3.0, EL_SHOCK_TICK_S: 1.0, EL_SHOCK_COEF: 0.06,   /* v5.6.52: 번개 1.25→1.80s · 계수 0.45→0.25 · 감전 0.12→0.06 */", 1, 'el_lightning')
rep("    EL_FROST_CD_S: 3.0, EL_FROST_COEF: 0.30, EL_FROST_MISSILES: 2,",
    "    EL_FROST_CD_S: 3.0, EL_FROST_COEF: 0.18, EL_FROST_MISSILES: 2,   /* v5.6.52: 서리 0.30→0.18 (×2발 · 3.0s) */", 1, 'el_frost_coef')
rep("    EL_HOLY_ATTACK_COEF: 0.45, EL_HOLY_ATTACK_SPEED_MUL: 0.5,",
    "    EL_HOLY_ATTACK_COEF: 0.25, EL_HOLY_ATTACK_SPEED_MUL: 0.5,   /* v5.6.52: 신성 공격 0.45→0.25 · 세아 시너지 간격 = 1.80 ÷ 0.5 = 3.6s */", 1, 'el_holy_coef')

# ── 13) v5.6.52 모듈 삽입 (boot() 직전) ──
mod = open(MOD, encoding='utf-8').read()
rep("\n\nboot();\n})();\n</script>", "\n" + mod + "\nboot();\n})();\n</script>", 1, 'module_append')

# ── 14) 캐시버스터 ?v=5651 → ?v=5652 (전역) ──
c51 = html.count('?v=5651')
if c51 < 60: raise SystemExit('cachebust count too low: %d' % c51)
html = html.replace('?v=5651', '?v=5652')
log.append('cachebust ?v=5651→5652 OK (%d)' % c51)

open(SRC, 'w', encoding='utf-8').write(html)

# ── 15) env_alive_module_v1.js — 새 맵 미니맵·환경 마스크 경로/월드 크기 ──
ENV = os.path.join(ROOT, 'assets/env_alive_module_v1.js')
eh = open(ENV, encoding='utf-8').read()
def erep(old, new, tag):
    global eh
    c = eh.count(old)
    if c == 0 and new in eh:
        log.append('env %s already-patched (skip)' % tag); return
    if c != 1: raise SystemExit('ENV PATCH FAIL [%s]: %d' % (tag, c))
    eh = eh.replace(old, new); log.append('env %s OK' % tag)
erep("world: [27104, 15246], mask: 'bridge_env_v2.png', flow: null,\n      mini: 'assets/maps/bridge_v1/minimap.jpg',", "world: [27104, 15246], mask: 'bridge_env_v3.png', flow: null,\n      mini: 'assets/maps/bridge_v2/minimap.jpg',", 'bridge')
erep("world: [27104, 15246], mask: 'cherry_path_11x11_env_v1.png', flow: null,", "world: [27104, 15246], mask: 'cherry_path_env_v3.png', flow: null,", 'cherry')
erep("world: [5376, 3024], mask: 'fairy_forest_env_v1.png', flow: null,", "world: [27104, 15246], mask: 'fairy_forest_env_v3.png', flow: null,", 'fairy')
erep("world: [36960, 20790], mask: 'winter_field_env_v1.png', flow: null,\n      snow: 'winter_field_snow_v1.png', winter: true,\n      mini: 'assets/maps/winter_field_15x15/minimap.jpg',", "world: [27104, 15246], mask: 'winter_field_env_v3.png', flow: null,\n      snow: 'winter_field_snow_v2.png', winter: true,\n      mini: 'assets/maps/winter_v2/minimap.jpg',", 'winter')
open(ENV, 'w', encoding='utf-8').write(eh)

open(os.path.join(W, 'patch_v5652_log.txt'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
print('\n'.join(log))
print('DONE len', len(html), 'lines', html.count('\n') + 1)
