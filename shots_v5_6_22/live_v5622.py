#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.22 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_22'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:360])), flush=True)


def fetch(url, timeout=40):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# 1) Pages 전파 대기 (최대 210초)
idx_b = None; served_sha = None
for i in range(70):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.22' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5622_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# 2) 자산 200 체크
assets = [
    'assets/jiu3d_continent_v5621.js',
    'assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/shade_occl_mask.png', 'assets/maps/island_v2/minimap.jpg', 'assets/maps/island_v2/tile_r0_c0.webp',
    'assets/maps/bridge_v1/walkable_mask.png', 'assets/maps/bridge_v1/shade_occl_mask.png', 'assets/maps/bridge_v1/tile_r0_c0.webp',
    'assets/maps/gateway_v4/walkable_mask.png', 'assets/maps/gateway_v4/shade_occl_mask.png', 'assets/maps/gateway_v4/minimap.jpg', 'assets/maps/gateway_v4/tile_r0_c0.webp',
    'assets/maps/silver_v4/walkable_mask.png', 'assets/maps/silver_v4/shade_occl_mask.png', 'assets/maps/silver_v4/minimap.jpg', 'assets/maps/silver_v4/mask_meta.json',
    'assets/maps/silver_v4/tile_r9_c5.webp', 'assets/maps/silver_v4/tile_r10_c5.webp', 'assets/maps/silver_v4/tile_r0_c3.webp',
    'assets/maps/cherry_v3/walkable_mask.png', 'assets/maps/cherry_v3/tile_r0_c0.webp',
    'assets/maps/fairy_v2/walkable_mask.png', 'assets/maps/fairy_v2/tile_r0_c0.webp',
    'assets/icons/equip_quiver_leather.webp', 'assets/icons/passive_trait_aura.webp',
    'shots_v5_6_22/v5_6_22_board.png', 'shots_v5_6_22/v5622_verify_report.json', 'names_800.json',
]
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a)
        sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_22/v5_6_22_board.png')})

# 3) 변경 자산 sha 일치 (라이브가 v5.6.22 마스크·타일을 실제로 서빙)
sha_pairs = [
    ('assets/maps/silver_v4/walkable_mask.png', f'{ROOT}/assets/maps/silver_v4/walkable_mask.png'),
    ('assets/maps/silver_v4/shade_occl_mask.png', f'{ROOT}/assets/maps/silver_v4/shade_occl_mask.png'),
    ('assets/maps/silver_v4/tile_r9_c5.webp', f'{ROOT}/assets/maps/silver_v4/tile_r9_c5.webp'),
    ('assets/maps/silver_v4/tile_r10_c5.webp', f'{ROOT}/assets/maps/silver_v4/tile_r10_c5.webp'),
    ('assets/maps/island_v2/walkable_mask.png', f'{ROOT}/assets/maps/island_v2/walkable_mask.png'),
    ('assets/maps/island_v2/shade_occl_mask.png', f'{ROOT}/assets/maps/island_v2/shade_occl_mask.png'),
    ('assets/maps/gateway_v4/walkable_mask.png', f'{ROOT}/assets/maps/gateway_v4/walkable_mask.png'),
    ('assets/maps/gateway_v4/shade_occl_mask.png', f'{ROOT}/assets/maps/gateway_v4/shade_occl_mask.png'),
]
sha_res = {}; sha_ok = True
for rel, lp in sha_pairs:
    try:
        st, b = fetch(BASE + rel)
        ls = hashlib.sha1(open(lp, 'rb').read()).hexdigest()
        ss = hashlib.sha1(b).hexdigest()
        sha_res[rel] = {'match': ls == ss, 'live': ss[:12], 'local': ls[:12]}
        sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = {'err': str(e)[:80]}; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# 4) 슬림 확인 — 이전 shots·구 자산 제거
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_21/v5_6_21_board.png', 'assets/island_v5_6_10/walkable_mask.png', 'assets/island_v3_4x4/walkable_mask.png',
          'assets/maps/highway_v2/walkable_mask.png', 'assets/maps/silver_citadel/minimap_silver_citadel.jpg']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_and_old_assets_gone', gone_ok, gone_res)

# 5) 라이브 브라우저 — 부팅 · v5622 API · 마스크 실측 · 보스 쿨타임 표
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    ctx.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, savedAt:Date.now()}))); }catch(e){}")
    pg = ctx.new_page(); pg.set_default_timeout(180000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    try:
        pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live')
        pg.wait_for_timeout(500)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(1800)
        _stable = 0
        for _sk in range(40):
            st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300); _stable = 0; continue
            if st.get('playing'):
                _stable += 1
                if _stable >= 8: break
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(600)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.v5610.setAuto(false);}catch(e){} return 1;})()")
        pg.wait_for_timeout(1800)
        live = pg.evaluate("""(()=>{const A=window.__JIU3D__; const v=A.v5622(); return {version:v.version, title:v.title, badge:v.badge, map:v.map, errors:v.errors,
           maskVer:v.mapMaskVer, sec:v.bossRespawnSec, bosses:v.contBosses.map(b=>[b.map,b.kind,b.role,b.sec]), wmText:v.worldmapBossText, occlusionOn:v.occlusionOn};})()""")
        pg.screenshot(path=f'{OUT}/live_v5622_hud.png')
        live_probe = pg.evaluate("""(()=>{const A=window.__JIU3D__; const U=(x,y)=>[x/4224, y/2376]; return {
           island_deck: A.v5621MaskProbe(...U(2075,1620)), island_lrail: A.v5621MaskProbe(...U(1994,1620)), island_pier: A.v5621MaskProbe(...U(1960,1660))};})()""")
        # ③ 백은 성채 맵으로 전환 후 실측
        pg.evaluate("async ()=>{ await window.__JIU3D__.switchMap('silver_citadel'); }")
        pg.wait_for_function("()=>{const A=window.__JIU3D__; const m=A.v5621().mask; return A.state.map==='silver_citadel' && A.state.playing && m.rows && m.navReady;}", timeout=120000)
        pg.wait_for_timeout(900)
        live_probe.update(pg.evaluate("""(()=>{const A=window.__JIU3D__; const U=(x,y)=>[x/4224, y/2376]; return {
           silver_deck: A.v5621MaskProbe(...U(2115,2250)), silver_lrail: A.v5621MaskProbe(...U(2068,2250)), silver_water: A.v5621MaskProbe(...U(1990,2330))};})()"""))
        pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", [2115 / 4224, 2200 / 2376])
        pg.wait_for_timeout(1500)
        pg.screenshot(path=f'{OUT}/live_v5622_silver_bridge.png')
        # 1.5 관문길 맵으로 전환 후 목교·서단 대교 실측
        pg.evaluate("async ()=>{ await window.__JIU3D__.switchMap('highway'); }")
        pg.wait_for_function("()=>{const A=window.__JIU3D__; const m=A.v5621().mask; return A.state.map==='highway' && A.state.playing && m.rows && m.navReady;}", timeout=120000)
        pg.wait_for_timeout(900)
        live_probe.update(pg.evaluate("""(()=>{const A=window.__JIU3D__; const U=(x,y)=>[x/4224, y/2376]; return {
           gw_b1_front: A.v5621MaskProbe(...U(1888,1792)), gw_b1_back: A.v5621MaskProbe(...U(1942,1778)), gw_west: A.v5621MaskProbe(...U(30,2038))};})()"""))
        ok('L05_live_boot_v5622', live['version'] == 'v5.6.22' and live['title'].endswith('v5.6.22 · 태초의 섬') and live['badge'] == '3D · v5.6.22'
           and live['map'] == 'island' and live['maskVer']['silver_citadel'] == '5622' and live['maskVer']['island'] == '5622' and live['errors'] == 0
           and live['sec'] == {'1': 7200, '2': 14400, '3': 28800, '4': 57600, '5': 115200, '6': 230400, '7': 14400, '8': 57600},
           live)
        ok('L06_live_masks_v5622_probe',
           live_probe['island_deck']['walk'] == 1 and live_probe['island_deck']['shade'] < 0.05
           and live_probe['silver_deck']['walk'] == 1 and live_probe['silver_deck']['shade'] < 0.05
           and live_probe['silver_lrail']['walk'] == 1 and abs(live_probe['silver_lrail']['shade'] - 170 / 255) < 0.03
           and live_probe['silver_water']['walk'] == 0 and live_probe['silver_water']['shade'] < 0.01
           and live_probe['island_lrail']['shade'] > 0.3 and live_probe['island_pier']['walk'] == 0
           and live_probe['gw_b1_front']['shade'] > 0.3 and live_probe['gw_b1_back']['walk'] == 0 and live_probe['gw_west']['shade'] > 0.3,
           {k: [v['walk'], round(v['shade'], 3)] for k, v in live_probe.items()})
        ok('L07_live_no_errors', len(errs) == 0 and live['errors'] == 0, {'errs': errs[:6], 'errors': live['errors']})
        ok('L08_live_no_404', len(badr) == 0, {'bad': badr[:6]})
        R['data']['live'] = live; R['data']['live_probe'] = live_probe
    except Exception as e:
        ok('L05_live_boot_v5622', False, {'exc': str(e)[:300], 'errs': errs[:5]})
    b.close()

R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'total': PASS[0] + FAIL[0], 'elapsed_s': round(time.time() - T0, 1)}
R['LIVEPASS'] = (FAIL[0] == 0)
json.dump(R, open(f'{OUT}/live_v5622_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['LIVEPASS'], R['summary'], flush=True)
sys.exit(0 if FAIL[0] == 0 else 1)
