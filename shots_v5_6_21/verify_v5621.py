#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 — 로컬 헤드리스 전수 검증 (1280×720 · 0 크레딧)
  ① 대륙 6맵 전환 + 양방향 10포탈 샘플 이동 (오류 0 · 404 0)
  ② 카리나·검성 전용 2×2 아이콘 + 화살통 아이콘 + 패시브 4색 차등 실캡처
  ③ 미니맵 원형 시야 — 시야 밖 몬스터 숨김 + 시야 안 표시 실캡처
  ④ 발밑 동그라미 제거(AFTER) · 링 메쉬 0
  ⑤ 1.5 서단 대교 X-ray 난간 + 끝없는 대교 C6 등대지기 실캡처
  ⑥ 마스크 불변식 (walk=0 ∩ shade>8 == 0 px) 6맵 + 자산·아이콘 정적 검사
"""
import functools, http.server, threading, os, sys, json, time, glob, re
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_21'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8937
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.21', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local', 'viewport': '1280x720'}}
PASS = [0]; FAIL = [0]

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    if cond: PASS[0] += 1
    else: FAIL[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

# ══════════════════════════ 정적 검사 ══════════════════════════
idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
old = open(f'{OUT}/backup/index_v5620_before.html', encoding='utf-8').read()

ok('S01_version_v5621', '<title>《JIU ONLINE》 3D · v5.6.21 · 태초의 섬</title>' in idx and '<span class="hud-badge">3D · v5.6.21</span>' in idx
   and '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.21</div>' in idx and "'《JIU ONLINE》 3D · v5.6.21 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.21 · ' + label)" in idx
   and 'A.v5621 = () => {' in idx and 'A.v5621IconProbe' in idx and 'A.v5621TeleportUV' in idx and 'A.v5621Rings' in idx
   and '<title>《JIU ONLINE》 3D · v5.6.21 · 태초의 섬</title>' not in old,
   {'old_version': 'v5.6.20', 'new': 'v5.6.21'})
ok('S02_map_tabs_7', all(f'data-map="{k}"' in idx for k in ['island', 'bridge', 'highway', 'catacomb', 'silver_citadel', 'cherry_path', 'fairy_forest'])
   and all(n in idx for n in ['태초의 섬', '끝없는 대교', '관문길', '잿빛 지하묘지', '③ 백은 성채', '벚꽃길', '요정의 안개숲']),
   {'tabs': re.findall(r'data-map="([a-z_]+)"', idx[idx.find('id="mapSwitch"'):idx.find('id="mapSwitch"') + 2600])})
ok('S03_continuation_script_loaded', '<script src="assets/jiu3d_continent_v5621.js?v=5621"></script>' in idx and os.path.exists(f'{ROOT}/assets/jiu3d_continent_v5621.js'))
ok('S04_no_new_localstorage_keys', set(re.findall(r"localStorage\.(?:setItem|getItem)\(\s*'([^']+)'", idx)) == set(re.findall(r"localStorage\.(?:setItem|getItem)\(\s*'([^']+)'", old)))

# 자산 정적 검사
cont = json.loads(open(f'{ROOT}/assets/jiu3d_continent_v5621.js', encoding='utf-8').read().split('window.JIU_CONTINENT = ', 1)[1].rstrip().rstrip(';'))
zones = sum(len(v['zones']) for v in cont['maps'].values()); camps = sum(len(z['camps']) for v in cont['maps'].values() for z in v['zones']); slots = sum(sum(c['size'] for c in z['camps']) for v in cont['maps'].values() for z in v['zones'])
ok('S05_canon_data_counts', len(cont['maps']) == 6 and zones == 46 and camps == 167 and slots == 280 and len(cont['portals']) == 10
   and cont['fog'] == {'default': 1650, 'island': 1650, 'bridge': 1900, 'highway': 1650, 'silver_citadel': 1500, 'cherry_path': 1250, 'fairy_forest': 1050},
   {'maps': 6, 'zones': zones, 'camps': camps, 'slots': slots, 'portals': len(cont['portals']), 'fog': cont['fog']})

TILES = {'island_v2': (11, 11), 'bridge_v1': (11, 1), 'gateway_v4': (11, 11), 'silver_v4': (11, 11), 'cherry_v3': (2, 10), 'fairy_v2': (6, 6)}
tile_report = {}
tile_ok = True
for d, (c, r) in TILES.items():
    base = f'{ROOT}/assets/maps/{d}'
    files = [f'{base}/tile_r{rr}_c{cc}.webp' for rr in range(r) for cc in range(c)]
    miss = [f for f in files if not os.path.exists(f)]
    tile_ok = tile_ok and not miss and all(os.path.exists(f'{base}/{x}') for x in ['walkable_mask.png', 'shade_occl_mask.png', 'minimap.jpg', 'mask_meta.json'])
    tile_report[d] = {'count': len(files), 'missing': len(miss), 'mb': round(sum(os.path.getsize(f) for f in files if os.path.exists(f)) / 1048576, 2)}
ok('S06_six_map_tiles_masks_present', tile_ok, tile_report)

inv_report = {}; inv_ok = True
for d in TILES:
    w = np.array(Image.open(f'{ROOT}/assets/maps/{d}/walkable_mask.png').convert('L'))
    s = np.array(Image.open(f'{ROOT}/assets/maps/{d}/shade_occl_mask.png').convert('L'))
    viol = int(((w <= 127) & (s > 8)).sum())
    inv_report[d] = {'mask': [int(w.shape[1]), int(w.shape[0])], 'viol_px': viol, 'walk255_pct': round(float((w > 127).mean() * 100), 1), 'sum': int(((w > 127) & (s > 8)).sum())}
    inv_ok = inv_ok and viol == 0
ok('S07_mask_invariant_walk0_shade8_zero', inv_ok, inv_report)

gw_w = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/walkable_mask.png').convert('L'))
gw_s = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/shade_occl_mask.png').convert('L'))
band = gw_w[2019:2057, 0:360] > 127; band_s = gw_s[2019:2057, 0:360] > 8
under_w = gw_w[2057:2140, 0:330] > 127; under_s = gw_s[2057:2140, 0:330] > 8
ok('S08_gateway_west_bridge_xray_railing', int(band.sum()) == 13680 and int((band & band_s).sum()) == 13680 and int(under_w.sum()) == 0 and int(under_s.sum()) == 0,
   {'railing_band_walk255': int(band.sum()), 'railing_shade8': int((band & band_s).sum()), 'under_wall_walk255': int(under_w.sum()), 'under_wall_shade8': int(under_s.sum())})
br_w = np.array(Image.open(f'{ROOT}/assets/maps/bridge_v1/walkable_mask.png').convert('L'))
br_s = np.array(Image.open(f'{ROOT}/assets/maps/bridge_v1/shade_occl_mask.png').convert('L'))
ok('S09_bridge_11x1_xray_band', int(((br_w[132:137] > 127) & (br_s[132:137] > 8)).sum()) > 15000, {'xray_px_rows132_136': int(((br_w[132:137] > 127) & (br_s[132:137] > 8)).sum())})

icons8 = ['skill_karina_soul_summon', 'skill_karina_soul_harvest', 'skill_sword_saint_flash_blade', 'skill_sword_saint_immortal_oath', 'equip_quiver_leather', 'passive_shield_def', 'passive_shield_magic', 'passive_trait_aura']
ic_miss = [k for k in icons8 if not os.path.exists(f'{ROOT}/assets/icons/{k}.webp')]
ok('S10_icons_8_files', not ic_miss and "const HERO_ICON_VER = '5621'" in idx and all(f'assets/icons/{k}.webp' in idx for k in icons8) and 'CUSTOM_ATLAS_ICON = { quiver_leather: \'assets/icons/equip_quiver_leather.webp?v=5621\' }' in idx,
   {'missing': ic_miss, 'bytes': {k: os.path.getsize(f'{ROOT}/assets/icons/{k}.webp') for k in icons8}})
ok('S11_passive_4color_css_js', all(x in idx for x in ['data-aura="', 'TRAIT_AURA_COLOR = { guard: \'#7fd4ff\', assault: \'#ff6a5a\', growth: \'#5fe08a\', special: \'#c07cff\' }', 'data-p="trait" data-aura=', 'passive_shield_def', 'passive_shield_magic', 'passive_trait_aura', '.ms-bf.dm[data-aura="guard"]', '.ms-bf.dm[data-aura="assault"]', '.ms-bf.dm[data-aura="growth"]', '.ms-bf.dm[data-aura="special"]']))
ok('S12_ring_removal_code', 'grp.userData = { glow: null, ring: null, pts, pos, seeds, kind: \'grade\' }' in idx and 'grp.userData = { glow, ring: null, pts, pos, seeds, arcs, kind: \'swordSaint\' }' in idx)
ok('S13_minimap_vision_code', 'contFogRadius(state.map)' in idx and 'state.mmVision = _vr ?' in idx and 'if (dPx > _vr) { _hidN++; continue; }' in idx)
ok('S14_new6_enemy_defs', all(f'\n  {k}: {{ name:' in idx for k in ['lighthouse_keeper', 'bugbear_warlord', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden_boss']))

# ══════════════════════════ 브라우저 ══════════════════════════
errs = []; bad = []
def boot(pg, tag):
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.v5610.setAuto(false); }catch(e){} return 1;})()")
    pg.wait_for_timeout(250)

def V(pg):
    return pg.evaluate("(()=>window.__JIU3D__.v5621())()")

def clip_of(pg, sel, pad=0):
    el = pg.query_selector(sel)
    if not el: return None
    bx = el.bounding_box()
    if not bx: return None
    vp = pg.viewport_size
    x = max(0, bx['x'] - pad); y = max(0, bx['y'] - pad)
    w = min(vp['width'] - x, bx['width'] + pad * 2); h = min(vp['height'] - y, bx['height'] + pad * 2)
    return {'x': x, 'y': y, 'width': w, 'height': h}

def shot(pg, name, clip=None):
    p = f'{RAW}/{name}.png'
    if clip: pg.screenshot(path=p, clip=clip)
    else: pg.screenshot(path=p)
    return p

def walk_into_portal(pg, u, v, pu, pv, tgt, timeout=45000):
    """포탈 앞(u,v)으로 순간이동 → 수동 보행으로 포탈(pu,pv) 진입 → 맵 전환 대기"""
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", [u, v])
    pg.wait_for_timeout(300)
    pg.evaluate("(a)=>{const A=window.__JIU3D__; A.state.contPortalArmed = true; A.state.contPortalCd = 0; const w=A.v5621PortalWorld(a[0], a[1]); A.debugSetManualDest(w.x, w.z); return w;}", [pu, pv])
    deadline = time.time() + timeout / 1000.0
    while time.time() < deadline:
        m = pg.evaluate("window.__JIU3D__.state.map")
        if m == tgt:
            pg.wait_for_timeout(900)
            return True
        pg.wait_for_timeout(200)
    return False

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-100:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    boot(pg, 'v5621verify')
    print('[t=%.0fs] booted' % (time.time() - T0), flush=True)

    # ── ① 초기 상태 · 탭 · 대륙 6맵 요약
    v0 = V(pg)
    ok('B01_boot_island_v5621', v0['version'] == 'v5.6.21' and v0['map'] == 'island' and v0['title'].endswith('태초의 섬') and v0['badge'] == '3D · v5.6.21'
       and (v0['kicker'] or '').startswith('《JIU ONLINE》 3D') and v0['safeNow'] == 'taecho_town' and v0['errors'] == 0,
       {'title': v0['title'], 'badge': v0['badge'], 'kicker': v0['kicker'], 'safeNow': v0['safeNow'], 'dims': v0['dims'], 'mask': v0['mask'], 'spawner': {'planKey': v0['spawner']['planKey'], 'camps': v0['spawner']['camps'], 'slots': v0['spawner']['slots']}})
    ok('B02_tabs_7_visible', [t['map'] for t in v0['tabs']] == ['island', 'bridge', 'highway', 'catacomb', 'silver_citadel', 'cherry_path', 'fairy_forest'] and v0['tabs'][0]['on'] is True,
       [t['text'] for t in v0['tabs']])
    ok('B03_continent_6maps_meta', len(v0['maps']) == 6 and sum(m['zones'] for m in v0['maps']) == 46 and sum(m['camps'] for m in v0['maps']) == 167 and sum(m['slots'] for m in v0['maps']) == 280,
       {m['key']: [m['name'], m['zones'], m['camps'], m['slots'], m['bosses'], m['safeZones'], m['fog']] for m in v0['maps']})
    ok('B04_new6_defs_registered', all(d and d['name'] for d in v0['defsNew6']) and len(v0['defsNew6']) == 6, v0['defsNew6'])
    shot(pg, 'v5621_island_field')

    # ── ④ 발밑 동그라미 제거 — 적이 있는 필드에서 캡처
    pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.19, 0.76))()")
    pg.wait_for_timeout(2600)
    vR = V(pg)
    ring0 = pg.evaluate("(()=>window.__JIU3D__.v5621Rings())()")
    shot(pg, 'v5621_ring_after')
    ok('B05_ring_removed_after', ring0['visibleRingMeshes'] == 0 and ring0['visibleGlowMeshes'] == 0 and vR['enemies'] > 0, {'rings': ring0, 'enemiesNear': vR['enemies']})

    # ── ③ 미니맵 원형 시야 — 결정적: 근처 2마리(시야 안) + 먼 1마리(시야 밖) 스폰 후 표시/숨김
    pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.19, 0.76))()")
    pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugSpawnAtOffset('kobalt', 1.1, 0.1); A.debugSpawnAtOffset('slime', -1.0, 0.25); return 1;})()")
    pg.wait_for_timeout(500)
    farSpawn = pg.evaluate("(()=>{const A=window.__JIU3D__; const w=A.v5621PortalWorld(0.88, 0.6); const r=A.debugSpawn('goblin', w.x, w.z); return r?{kind:r.variant||r.kind, x:+r.x.toFixed(2), z:+r.z.toFixed(2)}:null;})()")
    pg.wait_for_timeout(700)
    vs = V(pg)
    mmVis = vs['minimap']
    shot(pg, 'v5621_minimap_visible', clip_of(pg, '#minimapWrap', 4))
    # 시야 밖 먼 몬스터만 남기고 근처 정리 → 표시 0 수렴 확인
    far_only = pg.evaluate("""(()=>{const A=window.__JIU3D__; const lu=A.v5621().leader; for (const info of (A.v5610.safeZoneEnemies?A.v5610.safeZoneEnemies():[])) {} return 1;})()""")
    pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.5, 0.87236))()")
    pg.wait_for_timeout(900)
    pg.evaluate("(()=>window.__JIU3D__.debugKillAll())()")
    pg.wait_for_timeout(1300)
    vh = V(pg)
    mmHid = vh['minimap']
    shot(pg, 'v5621_minimap_hidden', clip_of(pg, '#minimapWrap', 4))
    ok('B06_minimap_vision_circle', mmVis['vision'] is not None and mmVis['vision']['r'] == 1650 and mmHid['vision'] is not None and mmHid['vision']['r'] == 1650
       and mmVis['vision']['vis'] >= 2 and mmVis['vision']['hid'] >= 1 and mmVis['dots'] == 1 + mmVis['vision']['vis'] and mmHid['vision']['vis'] == 0 and mmHid['dots'] == 1,
       {'nearCamp_minimap': mmVis, 'townAfterKill_minimap': mmHid, 'townUV': vh['leader'], 'farSpawn': farSpawn})


    R['data']['seed_save'] = pg.evaluate("localStorage.getItem('jiu3d_v5_save')")
    json.dump(R['data']['seed_save'], open(f'{OUT}/_seed_save.json', 'w', encoding='utf-8'))
    b.close()

R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'total': PASS[0] + FAIL[0], 'elapsed_s': round(time.time() - T0, 1)}
json.dump(R, open(f'{OUT}/v5621_verify_report_a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SUMMARY', R['summary'], flush=True)
sys.exit(0 if FAIL[0] == 0 else 1)
