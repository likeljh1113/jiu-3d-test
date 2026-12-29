#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 순간이동 주문서 가격 실측 — 관문길 구역별 킬당 루멘 · Lv.16 킬 시간"""
import functools, http.server, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ.get('LD_LIBRARY_PATH')) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8803), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
def J(page, expr): return page.evaluate(expr)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    J(page, "window.__JIU3D__.enterGame('v568price')"); page.wait_for_timeout(500)
    if J(page, "document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = J(page, "window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(1200)
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('highway')"); J(page, "window.__JIU3D__.debugZoneFadeDone()"); page.wait_for_timeout(600)
    zones = J(page, "window.__JIU3D__.v568().zones")
    pool_src = {"hw_west": {"orc":300,"goblin":200,"mine_kobalt":200,"poison_goblin":160,"hobgoblin":140},
                "hw_plaza": {"orc":260,"mine_kobalt":220,"flame_kobalt":180,"hobgoblin":240,"poison_goblin":100},
                "hw_gate": {"orc":220,"hobgoblin":240,"flame_kobalt":180,"skeleton":180,"skeleton_soldier":100,"goblin_warchief":6},
                "hw_bridge": {"orc":200,"hobgoblin":260,"flame_kobalt":200,"skeleton":200,"skeleton_soldier":140,"elite_kobalt":8},
                "hw_exit": {"orc":180,"hobgoblin":280,"flame_kobalt":200,"skeleton":220,"skeleton_soldier":160,"goblin_warchief":10,"elite_kobalt":8}}
    J(page, "window.__JIU3D__.debugSetLevel(13)")
    page.wait_for_timeout(200)
    out = {}
    for z in zones:
        J(page, f"window.__JIU3D__.debugMoveLeaderTo({z['spawn'][0]},{z['spawn'][1]})"); page.wait_for_timeout(300)
        per = {}
        for kind in pool_src[z['id']]:
            gains = []
            for _ in range(3):
                r = J(page, f"window.__JIU3D__.debugSpawnKill('{kind}')")
                if r: gains.append(r.get('gained'))
            per[kind] = gains
        # weighted avg using median gain
        tot = sum(pool_src[z['id']].values()); wsum = 0
        for k, w in pool_src[z['id']].items():
            g = sorted([x for x in per[k] if x is not None])
            if g: wsum += w * g[len(g)//2]
        out[z['id']] = {'perKind': per, 'avgLumenPerKill': round(wsum / tot, 1), 'lvMin': z['lvMin'], 'lvMax': z['lvMax']}
        print(z['id'], json.dumps(out[z['id']], ensure_ascii=False)[:400])
    # time-to-kill: Lv 16 in hw_plaza vs hobgoblin
    print('set lv16', J(page, "JSON.stringify(window.__JIU3D__.debugSetLevel(16))"))
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.5067,0.6693)"); page.wait_for_timeout(400)
    J(page, "window.__JIU3D__.setAuto(true)")
    page.wait_for_timeout(200)
    res = []
    for kind, lv in (('hobgoblin', 14), ('orc', 11), ('skeleton_soldier', 16)):
        t0 = time.time(); l0 = J(page, "window.__JIU3D__.v568().lumen")
        J(page, f"window.__JIU3D__.debugSpawnAtOffset('{kind}', 0.9, 0.3)")
        dt = None
        for _ in range(300):
            page.wait_for_timeout(120)
            hp = J(page, "window.__JIU3D__.enemyPoseInfo().filter(e=>!e.dying).map(e=>e.hp)")
            l1 = J(page, "window.__JIU3D__.v568().lumen")
            if l1 > l0:
                dt = round(time.time() - t0, 2); res.append({'kind': kind, 'killSec': dt, 'lumen': l1 - l0}); break
        if dt is None: res.append({'kind': kind, 'killSec': None, 'lumen': 0})
    print('TTK Lv16:', json.dumps(res, ensure_ascii=False))
    # leader hp after
    print('party hp:', J(page, "JSON.stringify(window.__JIU3D__.partyUnits ? window.__JIU3D__.partyUnits.map(u=>({hp:Math.round(u.hp),alive:u.alive})) : null)")[:200])
    json.dump({'zones': out, 'ttk': res}, open(f'{ROOT}/shots_v5_6_8/price_probe.json', 'w'), ensure_ascii=False, indent=1)
    b.close()
httpd.shutdown()
