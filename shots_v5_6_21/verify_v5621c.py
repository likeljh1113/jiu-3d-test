#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 — PART C (새 세션 · 시각 캡처): ⑤ 서단 대교 X-ray · C6 등대지기 · 6맵 필드 스냅샷"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_21'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8938
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.21', 'part': 'C', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'viewport': '1280x720'}}
PASS = [0]; FAIL = [0]
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    _seed = json.loads(open(f'{OUT}/_seed_save.json', encoding='utf-8').read())
    if isinstance(_seed, str): _seed = json.loads(_seed)
    _seed['trailerSeen'] = True
    _seed['savedAt'] = int(time.time() * 1000)
    _seed.pop('offlinePending', None); _seed.pop('offline', None)
    ctx.add_init_script("try{ if(!localStorage.getItem('jiu3d_v5_save')) localStorage.setItem('jiu3d_v5_save', %s); }catch(e){}" % json.dumps(json.dumps(_seed, ensure_ascii=False)))
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-100:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'partC')
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1000)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.v5610.setAuto(false); }catch(e){} return 1;})()")
    print('[t=%.0fs] booted' % (time.time() - T0), flush=True)

    # ── ⑤-a 1.5 서단 대교 X-ray 난간
    pg.evaluate("async ()=>{ await window.__JIU3D__.switchMap('highway'); }")
    for _ in range(100):
        if pg.evaluate("window.__JIU3D__.state.map") == 'highway': break
        pg.wait_for_timeout(250)
    pg.wait_for_timeout(1200)
    gx = pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.045, 0.858))()")
    xr = pg.evaluate("(()=>{const A=window.__JIU3D__; return {railing: A.v5621MaskProbe(0.045,0.858), under_wall: A.v5621MaskProbe(0.045,0.88), arch: A.v5621MaskProbe(0.045,0.872)};})()")
    pg.wait_for_timeout(1500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose();}catch(e){} return 1;})()")
    pg.wait_for_timeout(400)
    pg.screenshot(path=f'{RAW}/v5621_gateway_bridge_xray.png')
    vg = pg.evaluate("(()=>window.__JIU3D__.v5621())()")
    ok('C01_gateway_west_bridge_xray', gx and gx['walk'] == 1 and xr['railing']['walk'] == 1 and xr['railing']['shade'] > 0 and xr['under_wall']['walk'] == 0 and xr['under_wall']['shade'] == 0 and xr['arch']['walk'] == 0 and vg['map'] == 'highway',
       {'landing': gx, 'probe': xr, 'zone': vg['zone'] and vg['zone']['id']})
    R['data']['gateway'] = {'dims': vg['dims'], 'spawner': {k: vg['spawner'][k] for k in ['planKey', 'camps', 'slots']}, 'zone': vg['zone'] and vg['zone']['name']}

    # ── ⑤-b 끝없는 대교 C6 등대지기
    pg.evaluate("async ()=>{ await window.__JIU3D__.switchMap('bridge'); }")
    for _ in range(100):
        if pg.evaluate("window.__JIU3D__.state.map") == 'bridge': break
        pg.wait_for_timeout(250)
    pg.wait_for_timeout(1000)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose();}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.475, 0.5463))()")
    keeper = None; snap = None
    for _i in range(60):
        pg.wait_for_timeout(500)
        vv = pg.evaluate("(()=>window.__JIU3D__.v5621())()")
        snap = vv
        fb = [x for x in vv['fieldBoss'] if x['kind'] == 'lighthouse_keeper']
        if fb: keeper = fb[0]; break
    pg.wait_for_timeout(400)
    pg.screenshot(path=f'{RAW}/v5621_bridge_c6_keeper.png')
    ok('C02_bridge_c6_lighthouse_keeper', keeper is not None and keeper['lv'] == 13 and keeper['hpMax'] == 2900 and snap['map'] == 'bridge' and snap['fog'] == 1900,
       {'keeper': keeper, 'zone': snap['zone'] and snap['zone']['id'], 'fog': snap['fog'], 'spawner': {k: snap['spawner'][k] for k in ['planKey', 'camps', 'slots']}, 'minimap': snap['minimap']})
    R['data']['bridge'] = {'dims': snap['dims'], 'zone': snap['zone'] and snap['zone']['name'], 'keeper': keeper, 'fog': snap['fog']}

    # ── 6맵 필드 스냅샷 (③ · 벚꽃 · ④)
    for k in ['silver_citadel', 'cherry_path', 'fairy_forest']:
        pg.evaluate("async (k)=>{ await window.__JIU3D__.switchMap(k); }", k)
        for _ in range(100):
            if pg.evaluate("window.__JIU3D__.state.map") == k: break
            pg.wait_for_timeout(250)
        pg.wait_for_timeout(1800)
        vv = pg.evaluate("(()=>window.__JIU3D__.v5621())()")
        pg.screenshot(path=f'{RAW}/v5621_field_{k}.png')
        R['data']['field_' + k] = {'dims': vv['dims'], 'zone': vv['zone'] and vv['zone']['name'], 'spawner': {x: vv['spawner'][x] for x in ['planKey', 'camps', 'slots']}, 'enemies': vv['enemies'], 'safe': vv['safe'], 'safeNow': vv['safeNow'], 'fog': vv['fog'], 'minimap': vv['minimap'], 'rings': vv['rings']}
        print('field', k, json.dumps(R['data']['field_' + k], ensure_ascii=False)[:420], flush=True)

    vf = pg.evaluate("(()=>window.__JIU3D__.v5621())()")
    we = pg.evaluate("(window.__errors||[]).slice(0,12)")
    ok('C03_no_page_errors', len(errs) == 0 and vf['errors'] == 0 and vf['loopErrN'] == 0 and len(we) == 0, {'errs': errs[:8], 'windowErrors': we, 'loopErrN': vf['loopErrN']})
    ok('C04_no_404', len(bad) == 0, {'bad': bad[:8]})
    R['data']['minimap_state'] = vf['minimap']
    R['data']['rings'] = vf['rings']
    b.close()

R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'total': PASS[0] + FAIL[0], 'elapsed_s': round(time.time() - T0, 1)}
json.dump(R, open(f'{OUT}/v5621_verify_report_c.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SUMMARY', R['summary'], flush=True)
sys.exit(0 if FAIL[0] == 0 else 1)
