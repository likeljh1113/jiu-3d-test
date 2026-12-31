#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_21'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:360])), flush=True)

def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()

local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# 1) Pages 전파 대기 (최대 150초)
idx_b = None; served_sha = None
for i in range(50):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.21' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5621_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# 2) 자산 200 체크 (신규 자산 전수 샘플 + 핵심)
assets = [
    'assets/jiu3d_continent_v5621.js',
    'assets/maps/island_v2/minimap.jpg', 'assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/tile_r0_c0.webp', 'assets/maps/island_v2/tile_r10_c10.webp', 'assets/maps/island_v2/mask_meta.json',
    'assets/maps/bridge_v1/minimap.jpg', 'assets/maps/bridge_v1/tile_r0_c0.webp', 'assets/maps/bridge_v1/tile_r0_c10.webp', 'assets/maps/bridge_v1/walkable_mask.png',
    'assets/maps/gateway_v4/minimap.jpg', 'assets/maps/gateway_v4/walkable_mask.png', 'assets/maps/gateway_v4/tile_r0_c0.webp', 'assets/maps/gateway_v4/tile_r10_c10.webp',
    'assets/maps/silver_v4/minimap.jpg', 'assets/maps/silver_v4/walkable_mask.png', 'assets/maps/silver_v4/tile_r0_c3.webp', 'assets/maps/silver_v4/tile_r10_c7.webp',
    'assets/maps/cherry_v3/minimap.jpg', 'assets/maps/cherry_v3/tile_r0_c0.webp', 'assets/maps/cherry_v3/tile_r9_c1.webp', 'assets/maps/cherry_v3/walkable_mask.png',
    'assets/maps/fairy_v2/minimap.jpg', 'assets/maps/fairy_v2/tile_r0_c0.webp', 'assets/maps/fairy_v2/tile_r5_c5.webp', 'assets/maps/fairy_v2/walkable_mask.png',
    'assets/icons/skill_karina_soul_summon.webp', 'assets/icons/skill_karina_soul_harvest.webp', 'assets/icons/skill_sword_saint_flash_blade.webp', 'assets/icons/skill_sword_saint_immortal_oath.webp',
    'assets/icons/equip_quiver_leather.webp', 'assets/icons/passive_shield_def.webp', 'assets/icons/passive_shield_magic.webp', 'assets/icons/passive_trait_aura.webp',
    'shots_v5_6_21/v5_6_21_board.png', 'shots_v5_6_21/v5621_verify_report.json', 'names_800.json',
]
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a)
        sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_21/v5_6_21_board.png')})
# 3) 이전 shots_v5_6_20 제거 확인 (슬림)
try:
    st, _ = fetch(BASE + 'shots_v5_6_20/v5_6_20_board.png')
    old_gone = (st != 200)
except Exception:
    old_gone = True
ok('L03_live_slim_old_shots_removed', old_gone, {'old_board_gone': old_gone})
# 4) 구 맵 자산 제외 확인
for a in ['assets/island_v5_6_10/walkable_mask.png', 'assets/maps/silver_citadel/minimap_silver_citadel.jpg']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    ok('L04_live_old_asset_gone_' + a.split('/')[1] + '_' + a.split('/')[-1].split('.')[0], gone, {'gone': gone})

# 5) 라이브 브라우저 — 부팅·v5621 API·탭 7·아이콘 반영 확인
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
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
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(1200)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.v5610.setAuto(false);}catch(e){} return 1;})()")
        pg.wait_for_timeout(2500)
        live = pg.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v5621(); return {version:v.version, title:v.title, badge:v.badge, map:v.map, tabs:v.tabs.map(x=>x.text), dims:v.dims, mask:v.mask, spawner:{planKey:v.spawner.planKey,camps:v.spawner.camps,slots:v.spawner.slots}, safeNow:v.safeNow, fog:v.fog, rings:v.rings, iconVer:v.iconVer, minimap:v.minimap, new6:v.defsNew6.map(d=>d.key), errors:v.errors, loopErrN:v.loopErrN};})()")
        pg.screenshot(path=f'{OUT}/live_v5621_hud.png')
        ok('L05_live_boot_v5621', live['version'] == 'v5.6.21' and live['map'] == 'island' and live['title'].endswith('태초의 섬') and live['badge'] == '3D · v5.6.21'
           and live['dims']['tiles'] == 121 and live['tabs'] == ['① 태초의 섬', '1.4 끝없는 대교', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채', '3.5 벚꽃길', '④ 요정의 안개숲']
           and live['safeNow'] == 'taecho_town' and live['iconVer'] == '5621' and live['rings']['visibleRingMeshes'] == 0 and len(live['new6']) == 6,
           live)
        R['data']['live'] = live
        ok('L06_live_no_errors', len(errs) == 0 and live['errors'] == 0 and live['loopErrN'] == 0, {'errs': errs[:6], 'errors': live['errors']})
        ok('L07_live_no_404', len(badr) == 0, {'bad': badr[:6]})
    except Exception as e:
        ok('L05_live_boot_v5621', False, {'exc': str(e)[:300], 'errs': errs[:5]})
    b.close()

R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'total': PASS[0] + FAIL[0], 'elapsed_s': round(time.time() - T0, 1)}
R['LIVEPASS'] = (FAIL[0] == 0)
json.dump(R, open(f'{OUT}/live_v5621_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['LIVEPASS'], R['summary'], flush=True)
sys.exit(0 if FAIL[0] == 0 else 1)
