#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.22 — 로컬 헤드리스 전수 검증 (1280×720 · 0 크레딧)
  ① ③ 남문 수직 석교 교정본 반영 (art/tile/mask · walk255+shade170 난간 · 물 walk0 · BFS)
  ② 전 교량 X-ray 난간 규약 (① 석조 대교 · 1.5 시내 목교 2곳 · 1.5 서단 대교 유지 · 끝없는 대교 유지 · ③ 남문 석교)
  ③ 3D 대륙 필드 보스 리스폰 쿨타임 = 2D v90 BOSS_ZONE_RESPAWN_SEC (등대지기 포함) + localStorage 영속 + 월드맵/보스 안내
  ④ 불변식 walk=0 ∩ shade>8 == 0 px (6맵) · 로컬 오류 0 · 404 0 · 새 localStorage 키 0
"""
import functools, http.server, threading, os, sys, json, time, re
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_22'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8937
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.22', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local', 'viewport': '1280x720'}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    if cond: PASS[0] += 1
    else: FAIL[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:520])), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

# ══════════════════════════ 정적 검사 ══════════════════════════
idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
old = open(f'{OUT}/backup/index_v5621_before.html', encoding='utf-8').read()

ok('S01_version_v5622',
   '<title>《JIU ONLINE》 3D · v5.6.22 · 태초의 섬</title>' in idx and '<span class="hud-badge">3D · v5.6.22</span>' in idx
   and '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.22</div>' in idx
   and "'《JIU ONLINE》 3D · v5.6.22 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.22 · ' + label)" in idx
   and 'A.v5622 = () => ({' in idx and 'A.v5622KillContBoss' in idx and 'A.v5622ContBossSlots' in idx
   and '<title>《JIU ONLINE》 3D · v5.6.22 · 태초의 섬</title>' not in old,
   {'old': 'v5.6.21', 'new': 'v5.6.22'})

ok('S02_mask_src_ver_5622', idx.count("ver: '5622',") == 6 and "ver: '5621'," not in idx, {'ver5622': idx.count("ver: '5622',")})

ok('S03_no_new_localstorage_keys',
   set(re.findall(r"localStorage\.(?:setItem|getItem)\(\s*'([^']+)'", idx)) == set(re.findall(r"localStorage\.(?:setItem|getItem)\(\s*'([^']+)'", old)),
   {'keys': sorted(set(re.findall(r"localStorage\.(?:setItem|getItem)\(\s*'([^']+)'", idx)))})

ok('S04_3d_boss_cd_code',
   'const BOSS_ZONE_RESPAWN_SEC = { 1: 7200, 2: 14400, 3: 28800, 4: 57600, 5: 115200, 6: 230400, 7: 14400, 8: 57600 };' in idx
   and 'const CONT_BOSS_TIER = { island: 1, catacomb: 2, silver_citadel: 3, fairy_forest: 4 };' in idx
   and 'function contBossRespawnSec(mapKey, def)' in idx and "if (e.contBoss) {" in idx
   and "save.contBossCd[contBossKey(state.map, _cdef)] = Date.now() + _csec * 1000;" in idx
   and "if (!s.contBossCd || typeof s.contBossCd !== 'object'" in idx
   and "function wmBossPinHtml(mapKey)" in idx and "function wmBossPanelHtml(regionN)" in idx
   and '|| isContMap(state.map));   // v5.6.22: 대륙 6맵' in idx,
   {'canon': '{1:7200,2:14400,3:28800,4:57600,5:115200,6:230400,7:14400,8:57600}'})

ok('S05_2d_v90_canon_untouched',
   open(f'{OUT}/backup/2d_index_v90_before.html', encoding='utf-8').read() == open('/workspace/mini-apps/aden-idle-rpg/index.html', encoding='utf-8').read()
   and 'var BOSS_ZONE_RESPAWN_SEC = { 1: 7200, 2: 14400, 3: 28800, 4: 57600, 5: 115200, 6: 230400, 7: 14400, 8: 57600 };' in open('/workspace/mini-apps/aden-idle-rpg/index.html', encoding='utf-8').read(),
   {'2d_unchanged': True, 'canon_in_2d_v90': True})

TILES = {'island_v2': (11, 11), 'bridge_v1': (11, 1), 'gateway_v4': (11, 11), 'silver_v4': (11, 11), 'cherry_v3': (2, 10), 'fairy_v2': (6, 6)}
inv_report = {}; inv_ok = True
for d in TILES:
    w = np.array(Image.open(f'{ROOT}/assets/maps/{d}/walkable_mask.png').convert('L'))
    s = np.array(Image.open(f'{ROOT}/assets/maps/{d}/shade_occl_mask.png').convert('L'))
    viol = int(((w <= 127) & (s > 8)).sum())
    inv_report[d] = {'shape': [int(w.shape[1]), int(w.shape[0])], 'viol_px': viol, 'shade170_px': int((s == 170).sum()), 'xray_px': int(((w > 127) & (s > 8)).sum())}
    inv_ok = inv_ok and viol == 0
ok('S06_six_map_invariant_walk0_shade8_zero', inv_ok, inv_report)

# ── ③ 남문 석교 (silver_v4 라이브 마스크 실측) ──
sw = np.array(Image.open(f'{ROOT}/assets/maps/silver_v4/walkable_mask.png').convert('L'))
ss = np.array(Image.open(f'{ROOT}/assets/maps/silver_v4/shade_occl_mask.png').convert('L'))
build_rep = json.load(open('/workspace/work/aden-idle-rpg/map_03_silver_south_bridge_v5622/build_report_v5622.json', encoding='utf-8'))
geom = build_rep['geometry_crop']
CX, CY = 1920, 1422


def rect_xy(x0, y0, x1, y1):
    return slice(CY + y0, CY + y1), slice(CX + x0, CX + x1)


deck = np.zeros(sw.shape, bool)
for name in ['deck_bridge', 'deck_walkway']:
    a = geom[name]; s_ = rect_xy(a[0], a[1], a[2], a[3]); deck[s_] = True
strips = np.zeros(sw.shape, bool)
for _, x0, y0, x1, y1 in geom['strips']:
    s_ = rect_xy(x0, y0, x1, y1); strips[s_] = True
deck_eff = deck & (~strips)
sil_checks = {
    'deck_px': int(deck_eff.sum()), 'deck_walk255': int((sw[deck_eff] == 255).sum()), 'deck_shade0': int((ss[deck_eff] == 0).sum()),
    'strips_px': int(strips.sum()), 'strips_walk255': int((sw[strips] == 255).sum()), 'strips_shade170': int((ss[strips] == 170).sum()),
    'invariant': int(((sw <= 127) & (ss > 8)).sum()),
    'build_bfs': [build_rep.get('bfs_gate_to_south'), build_rep.get('bfs_gate_west_edge_to_south'), build_rep.get('bfs_gate_east_edge_to_south')],
    'water_visible_walk0': build_rep['checks']['water_visible_walk0_px'], 'water_visible_flow255': build_rep['checks']['water_visible_flow_255_px'],
    'water_visible_px': build_rep['checks']['water_px_visible'], 'water_visible_shade_gt8': build_rep['checks']['water_visible_shade_gt8_px'],
    'change_bbox': build_rep['change_vs_master_in']['bbox'],
}
ok('S07_silver_south_bridge_mask',
   sil_checks['deck_walk255'] == sil_checks['deck_px'] and sil_checks['deck_shade0'] == sil_checks['deck_px']
   and sil_checks['strips_walk255'] == sil_checks['strips_px'] and sil_checks['strips_shade170'] == sil_checks['strips_px']
   and all(sil_checks['build_bfs'])
   and sil_checks['water_visible_walk0'] == sil_checks['water_visible_px'] and sil_checks['water_visible_flow255'] == sil_checks['water_visible_px']
   and sil_checks['water_visible_shade_gt8'] == 0 and sil_checks['invariant'] == 0
   and sil_checks['change_bbox'] == [1920, 2142, 2289, 2375],
   sil_checks)

# ── 타일·마스크 변경 실측 ──
import hashlib
def sha16(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
sil_files = {}
for fn in ['tile_r9_c5.webp', 'tile_r10_c5.webp', 'walkable_mask.png', 'shade_occl_mask.png', 'minimap.jpg']:
    cur = sha16(f'{ROOT}/assets/maps/silver_v4/{fn}')
    was = sha16(f'{OUT}/backup/silver_v4_v5621_slim/{fn}')
    sil_files[fn] = {'now': cur, 'before': was, 'changed': cur != was}
ok('S08_silver_tiles_masks_changed',
   all(v['changed'] for k, v in sil_files.items() if k.endswith('.webp') or k.endswith('.png'))
   and Image.open(f'{ROOT}/assets/maps/silver_v4/tile_r9_c5.webp').size == (2464, 1386)
   and Image.open(f'{ROOT}/assets/maps/silver_v4/tile_r10_c5.webp').size == (2464, 1386),
   sil_files)

# ── ① 석조 대교 (island_v2) ──
iw = np.array(Image.open(f'{ROOT}/assets/maps/island_v2/walkable_mask.png').convert('L'))
ish = np.array(Image.open(f'{ROOT}/assets/maps/island_v2/shade_occl_mask.png').convert('L'))
ISLAND_RAILS = [("L_rail", 1986, 1546, 2002, 1860), ("R_rail", 2135, 1546, 2152, 1860)]
ISLAND_POSTS = [("L_north_post", 1977, 1486, 2011, 1548), ("R_north_post", 2126, 1486, 2161, 1548),
                ("L_mid_cap", 1967, 1596, 2006, 1627), ("R_mid_cap", 2130, 1596, 2158, 1627),
                ("L_lamp_base", 1972, 1716, 2008, 1796), ("R_lamp_base", 2131, 1716, 2167, 1796),
                ("L_small_post", 1993, 1811, 2013, 1855), ("R_small_post", 2135, 1811, 2152, 1855)]
ISLAND_PIERS = [("L_pier", 1930, 1627, 1986, 1704), ("R_pier", 2152, 1627, 2202, 1704)]
isl = {}
for n, a, b, c, d in ISLAND_RAILS + ISLAND_POSTS:
    isl[n] = {'255_170': int((iw[b:d, a:c] == 255).sum() + (ish[b:d, a:c] == 170).sum()), 'px2': (c - a) * (d - b) * 2}
for n, a, b, c, d in ISLAND_PIERS:
    isl[n] = {'0_0': int((iw[b:d, a:c] == 0).sum() + (ish[b:d, a:c] == 0).sum()), 'px2': (c - a) * (d - b) * 2}
ok('S09_island_stone_bridge_xray',
   all(isl[n]['255_170'] == isl[n]['px2'] for n, *_ in ISLAND_RAILS + ISLAND_POSTS)
   and all(isl[n]['0_0'] == isl[n]['px2'] for n, *_ in ISLAND_PIERS)
   and int(((iw <= 127) & (ish > 8)).sum()) == 0,
   isl)

# ── 1.5 관문길: 서단 대교 유지 + 시내 목교 2곳 ──
gw_w = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/walkable_mask.png').convert('L'))
gw_s = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/shade_occl_mask.png').convert('L'))
band = gw_w[2019:2057, 0:360] > 127; band_s = gw_s[2019:2057, 0:360] > 8
under_w = gw_w[2057:2140, 0:330] > 127; under_s = gw_s[2057:2140, 0:330] > 8
gw_rep = json.load(open('/workspace/work/aden-idle-rpg/v5622_bridge_xray/bridge_xray_report_v5622.json', encoding='utf-8'))
ok('S10_gateway_xray_all3',
   int(band.sum()) == 13680 and int((band & band_s).sum()) == 13680 and int(under_w.sum()) == 0 and int(under_s.sum()) == 0
   and all(b['front_all_255_170'] and b['back_all_0_0'] and b['bfs_ok'] for b in gw_rep['gateway_v4']['bridges'])
   and gw_rep['gateway_v4']['invariant'] == 0,
   {'west_band': int((band & band_s).sum()), 'west_under_walk255': int(under_w.sum()), 'town': gw_rep['gateway_v4']['bridges']})

br_w = np.array(Image.open(f'{ROOT}/assets/maps/bridge_v1/walkable_mask.png').convert('L'))
br_s = np.array(Image.open(f'{ROOT}/assets/maps/bridge_v1/shade_occl_mask.png').convert('L'))
ok('S11_bridge_11x1_xray_band_intact', int(((br_w[132:137] > 127) & (br_s[132:137] > 8)).sum()) > 15000,
   {'xray_px_rows132_136': int(((br_w[132:137] > 127) & (br_s[132:137] > 8)).sum())})


# ══════════════════════════ 브라우저 ══════════════════════════
errs = []; bad = []


def boot(pg, tag):
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.v5610.setAuto(false); }catch(e){} return 1;})()")
    pg.wait_for_timeout(250)


def V(pg, api='v5622'):
    return pg.evaluate(f"(()=>window.__JIU3D__.{api}())()")


def shot(pg, name, clip=None):
    p = f'{RAW}/{name}.png'
    if clip: pg.screenshot(path=p, clip=clip)
    else: pg.screenshot(path=p)
    return p


def probe(pg, u, v):
    return pg.evaluate("(a)=>window.__JIU3D__.v5621MaskProbe(a[0], a[1])", [u, v])


def go_map(pg, key):
    pg.evaluate("async (k)=>{ await window.__JIU3D__.switchMap(k); }", key)
    pg.wait_for_function("(k)=>window.__JIU3D__.state.map===k && window.__JIU3D__.state.playing", arg=key, timeout=120000)
    pg.wait_for_timeout(1200)


def UV(map_key, x, y):
    W = {'island': (4224, 2376), 'bridge': (4224, 216), 'highway': (4224, 2376), 'silver_citadel': (4224, 2376), 'cherry_path': (1792, 5040), 'fairy_forest': (5376, 3024)}[map_key]
    return [round(x / W[0], 6), round(y / W[1], 6)]


with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    boot(pg, 'v5622verify')
    print('[t=%.0fs] booted' % (time.time() - T0), flush=True)

    v0 = V(pg)
    ok('B01_boot_v5622', v0['version'] == 'v5.6.22' and v0['title'].endswith('태초의 섬 · v5.6.22') or v0['title'].endswith('v5.6.22 · 태초의 섬'),
       {'title': v0['title'], 'badge': v0['badge'], 'kicker': v0['kicker']})
    ok('B02_boot_state', v0['version'] == 'v5.6.22' and v0['badge'] == '3D · v5.6.22' and (v0['kicker'] or '').startswith('《JIU ONLINE》 3D')
       and v0['map'] == 'island' and v0['mapMaskVer']['island'] == '5622' and v0['mapMaskVer']['silver_citadel'] == '5622' and v0['errors'] == 0,
       {'map': v0['map'], 'maskVer': v0['mapMaskVer'], 'kicker': v0['kicker']})
    ok('B03_boss_sec_table', v0['bossRespawnSec'] == {'1': 7200, '2': 14400, '3': 28800, '4': 57600, '5': 115200, '6': 230400, '7': 14400, '8': 57600}
       and {b['kind']: b['sec'] for b in v0['contBosses']} == {'goblin_warchief': 7200, 'lighthouse_keeper': 7200, 'bugbear_warlord': 7200,
                                                                'king_bugbear': 28800, 'morgana_boss': 7200, 'grove_warden_boss': 57600},
       {b['kind']: [b['map'], b['role'], b['sec']] for b in v0['contBosses']})

    # ── ③ 남문 석교: 마스크 프로브 + 실게임 화면 ──
    go_map(pg, 'silver_citadel')
    dbg = probe(pg, *UV('silver_citadel', 2115, 2250))       # 상판 중앙
    lrail = probe(pg, *UV('silver_citadel', 2068, 2250))     # 왼 난간 띠
    rrail = probe(pg, *UV('silver_citadel', 2175, 2250))     # 오른 난간 띠
    water = probe(pg, *UV('silver_citadel', 1990, 2330))     # 해자 물
    walkway = probe(pg, *UV('silver_citadel', 2115, 2150))   # 문길
    ok('B04_silver_bridge_mask_probe',
       dbg['walk'] == 1 and dbg['shade'] < 0.05 and lrail['walk'] == 1 and abs(lrail['shade'] - 170 / 255) < 0.03
       and rrail['walk'] == 1 and abs(rrail['shade'] - 170 / 255) < 0.03 and water['walk'] == 0 and abs(water['shade']) < 0.01
       and walkway['walk'] == 1,
       {'deck': dbg, 'left_rail': lrail, 'right_rail': rrail, 'water': water, 'walkway': walkway})
    # 남문 앞으로 순간이동 후 실화면 캡처 + X-ray 발동 실측(난간 띠 위에서 occlK 상승)
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", UV('silver_citadel', 2115, 2200))
    pg.wait_for_timeout(1400)
    shot(pg, 'v5622_silver_south_bridge_after')
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", UV('silver_citadel', 2068, 2250))
    pg.wait_for_timeout(900)
    xi = pg.evaluate("(()=>window.__JIU3D__.xrayInfo?window.__JIU3D__.xrayInfo().filter(x=>!x.enemy):[])()")
    oc_sil = max([x.get('occlK', 0) for x in xi] or [0])
    shot(pg, 'v5622_silver_bridge_rail_xray')
    ok('B05_silver_rail_xray_runtime', oc_sil > 0.2, {'leader_occlK': oc_sil, 'units': xi[:2]})

    # ── ① 석조 대교 ──
    go_map(pg, 'island')
    id_ = probe(pg, *UV('island', 2075, 1620))
    il = probe(pg, *UV('island', 1994, 1620))
    ir = probe(pg, *UV('island', 2143, 1620))
    ip = probe(pg, *UV('island', 1960, 1660))
    ok('B06_island_bridge_probe',
       id_['walk'] == 1 and id_['shade'] < 0.05 and il['walk'] == 1 and abs(il['shade'] - 170 / 255) < 0.03
       and ir['walk'] == 1 and abs(ir['shade'] - 170 / 255) < 0.03 and ip['walk'] == 0 and ip['shade'] < 0.01,
       {'deck': id_, 'left_rail': il, 'right_rail': ir, 'pier': ip})
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", UV('island', 2075, 1700))
    pg.wait_for_timeout(1200)
    shot(pg, 'v5622_island_bridge_after')
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", UV('island', 1994, 1620))
    pg.wait_for_timeout(900)
    xi2 = pg.evaluate("(()=>window.__JIU3D__.xrayInfo?window.__JIU3D__.xrayInfo().filter(x=>!x.enemy):[])()")
    oc_isl = max([x.get('occlK', 0) for x in xi2] or [0])
    ok('B07_island_bridge_rail_xray_runtime', oc_isl > 0.2, {'leader_occlK': oc_isl})

    # ── 1.5 시내 목교 2곳 + 서단 대교 유지 ──
    go_map(pg, 'highway')
    b1_front = probe(pg, *UV('highway', 1888, 1792))
    b1_deck = probe(pg, *UV('highway', 1915, 1810))
    b1_back = probe(pg, *UV('highway', 1942, 1778))
    b2_front = probe(pg, *UV('highway', 3685, 1442))
    b2_back = probe(pg, *UV('highway', 3757, 1422))
    west = probe(pg, *UV('highway', 30, 2038))
    ok('B08_gateway_bridges_probe',
       b1_front['walk'] == 1 and abs(b1_front['shade'] - 170 / 255) < 0.05 and b1_deck['walk'] == 1 and b1_deck['shade'] < 0.05 and b1_back['walk'] == 0
       and b2_front['walk'] == 1 and abs(b2_front['shade'] - 170 / 255) < 0.05 and b2_back['walk'] == 0
       and west['walk'] == 1 and west['shade'] > 0.3,
       {'b1_front': b1_front, 'b1_deck': b1_deck, 'b1_back': b1_back, 'b2_front': b2_front, 'b2_back': b2_back, 'west_bridge': west})
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", UV('highway', 1890, 1795))
    pg.wait_for_timeout(1200)
    shot(pg, 'v5622_gateway_town_bridge1_after')

    # ── 끝없는 대교(11×1) — 대륙 맵 그늘·X-ray 활성 확인 + 등대지기 ──
    go_map(pg, 'bridge')
    vbr = V(pg)
    br_probe = probe(pg, *UV('bridge', 2112, 134))
    for _w in range(30):
        pg.wait_for_timeout(500)
        slots0 = pg.evaluate("(()=>window.__JIU3D__.v5622ContBossSlots())()")
        if any(sl['kind'] == 'lighthouse_keeper' and sl['alive'] for sl in slots0): break
    ok('B09_bridge_map_occlusion_and_boss_spawn',
       vbr['occlusionOn'] is True and br_probe['walk'] == 1 and br_probe['shade'] > 0.3
       and any(sl['kind'] == 'lighthouse_keeper' and sl['alive'] for sl in slots0),
       {'occlusionOn': vbr['occlusionOn'], 'rail_probe': br_probe, 'slots': slots0})

    # 등대지기 처치 → 쿨타임 기록·저장·안내 (텔레포트 전에 — placePartyAt 이 적을 정리하므로)
    t_kill = pg.evaluate("Date.now()")
    killr = pg.evaluate("(()=>window.__JIU3D__.v5622KillContBoss('lighthouse_keeper'))()")
    pg.wait_for_timeout(400)
    vk = V(pg)
    lh = [b for b in vk['contBosses'] if b['kind'] == 'lighthouse_keeper'][0]
    slotsk = pg.evaluate("(()=>window.__JIU3D__.v5622ContBossSlots())()")
    toast_txt = (vk.get('bannerNow') or '') + ' | ' + ' | '.join(vk.get('bannerQ') or [])
    saved = json.loads(pg.evaluate("localStorage.getItem('jiu3d_v5_save')"))
    cd_entry = (saved.get('contBossCd') or {}).get('bridge:lighthouse_keeper')
    ok('B11_boss_kill_cooldown_recorded',
       killr is not None and killr.get('kind') == 'lighthouse_keeper' and cd_entry is not None
       and abs((cd_entry - t_kill) - 7200 * 1000) < 20000 and 7195 * 1000 <= lh['remainMs'] <= 7205000
       and any(sl['kind'] == 'lighthouse_keeper' and not sl['alive'] and sl['respawnT'] > 7000 for sl in slotsk)
       and ('등대지기' in toast_txt) and ('2시간' in toast_txt),
       {'kill': killr, 'until_delta_s': round((cd_entry - t_kill) / 1000, 1) if cd_entry else None, 'remainMs': lh['remainMs'], 'toast': toast_txt, 'slots': slotsk})

    # 월드맵 안내 표기
    pg.evaluate("(()=>window.__JIU3D__.openWorldMap())()")
    pg.wait_for_timeout(500)
    wm_dom = pg.evaluate("""(()=>{ const pins=[...document.querySelectorAll('#wmPins .pl-boss')].map(e=>e.textContent);
      return {pins, foot: document.getElementById('wmFoot')?.textContent||'', pinCount: document.querySelectorAll('#wmPins .wm-pin').length}; })()""")
    pg.evaluate("(()=>window.__JIU3D__.worldMapSelectRegion? window.__JIU3D__.worldMapSelectRegion(11) : null)()")
    pg.wait_for_timeout(400)
    wm_sel = pg.evaluate("""(()=>{ const z=document.getElementById('wmZonePanel'); return {panel: z? z.textContent.replace(/\\\\s+/g,' ').trim():'', foot: document.getElementById('wmFoot')?.textContent||'', bossCd: [...document.querySelectorAll('.wm-boss-cd span')].map(e=>e.textContent)}; })()""")
    shot(pg, 'v5622_worldmap_boss_cd')
    # 월드맵 내부 클릭으로 region 11 선택 트리거 확인(함수 미노출 시 DOM 클릭)
    ok('B12_worldmap_boss_text',
       any('등대지기' in t and '⏳' in t for t in wm_dom['pins']) and wm_dom['pinCount'] == 12
       and any('등대지기' in t and '⏳' in t for t in wm_sel['bossCd']),
       {'pin_boss_texts': wm_dom['pins'], 'selected_panel_boss': wm_sel['bossCd'], 'foot': wm_sel['foot'], 'wmText': vk['worldmapBossText']})
    pg.evaluate("(()=>window.__JIU3D__.closeWorldMap && window.__JIU3D__.closeWorldMap())()")

    # 끝없는 대교 난간 X-ray 실발동 (텔레포트 후 — placePartyAt 이 적을 정리해도 마스크·occlK 는 유지)
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", UV('bridge', 2112, 134))
    pg.wait_for_timeout(1200)
    xi3 = pg.evaluate("(()=>window.__JIU3D__.xrayInfo?window.__JIU3D__.xrayInfo().filter(x=>!x.enemy):[])()")
    oc_br = max([x.get('occlK', 0) for x in xi3] or [0])
    shot(pg, 'v5622_bridge_map_rail_xray')
    ok('B10_bridge_map_rail_xray_runtime', oc_br > 0.2, {'leader_occlK': oc_br})

    # ── 새로고침 후 쿨타임 복원(보스 미출현) ──
    pg.reload(wait_until='domcontentloaded')
    boot(pg, 'v5622verify_reload')
    go_map(pg, 'bridge')
    pg.wait_for_timeout(2500)
    slots_r = pg.evaluate("(()=>window.__JIU3D__.v5622ContBossSlots())()")
    vr = V(pg)
    lhr = [b for b in vr['contBosses'] if b['kind'] == 'lighthouse_keeper'][0]
    ok('B13_boss_cooldown_persisted_after_reload',
       any(sl['kind'] == 'lighthouse_keeper' and (not sl['alive']) and sl['respawnT'] > 7000 for sl in slots_r) and lhr['alive'] is False and lhr['remainMs'] > 7000000,
       {'slots_after_reload': slots_r, 'remainMs': lhr['remainMs']})

    # ── 쿨타임 만료(1.2초 뒤) → 재출현 확인 (테스트 훅으로 만료 시각을 1.2초 뒤로 재설정) ──
    pg.evaluate("(()=>window.__JIU3D__.v5622SetBossCd('bridge','lighthouse_keeper', Date.now()+1200))()")
    pg.wait_for_timeout(500)
    slots_e0 = pg.evaluate("(()=>window.__JIU3D__.v5622ContBossSlots())()")
    for _w in range(60):
        pg.wait_for_timeout(500)
        slots_e = pg.evaluate("(()=>window.__JIU3D__.v5622ContBossSlots())()")
        if any(sl['kind'] == 'lighthouse_keeper' and sl['alive'] for sl in slots_e): break
    ok('B14_boss_respawn_after_cooldown_expiry',
       any(sl['kind'] == 'lighthouse_keeper' and sl['alive'] for sl in slots_e),
       {'slots_after_expiry': slots_e})
    shot(pg, 'v5622_bridge_lighthouse_keeper_respawn')

    R['data']['errors'] = errs[:20]; R['data']['bad_http'] = bad[:20]
    ok('B15_no_page_errors_no_404', len(errs) == 0 and len(bad) == 0, {'errors': errs[:6], 'bad_http': bad[:6]})
    R['data']['seed_save'] = pg.evaluate("localStorage.getItem('jiu3d_v5_save')")
    json.dump(R['data']['seed_save'], open(f'{OUT}/_seed_save.json', 'w', encoding='utf-8'))
    b.close()

R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'total': PASS[0] + FAIL[0], 'elapsed_s': round(time.time() - T0, 1)}
R['verdict'] = 'ALL PASS' if FAIL[0] == 0 else 'FAIL'
json.dump(R, open(f'{OUT}/v5622_verify_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SUMMARY', R['summary'], R['verdict'], flush=True)
sys.exit(0 if FAIL[0] == 0 else 1)
