#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 킬 타임 실측 (단일 몹 · Lv.14) + 킬당 루멘 실측(save.lumen)"""
import functools, http.server, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8804), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
def J(page, expr): return page.evaluate(expr)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    J(page, "window.__JIU3D__.enterGame('v568ttk')"); page.wait_for_timeout(500)
    if J(page, "document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = J(page, "window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(1200)
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('highway')"); J(page, "window.__JIU3D__.debugZoneFadeDone()"); page.wait_for_timeout(500)
    out = {}
    # lumen per kill (save.lumen delta) at zone-appropriate level
    J(page, "window.__JIU3D__.debugSetLevel(14)"); page.wait_for_timeout(200)
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.707,0.582)"); page.wait_for_timeout(400)   # hw_bridge Lv13-14
    for kind in ('orc', 'hobgoblin', 'flame_kobalt', 'skeleton', 'skeleton_soldier'):
        l0 = J(page, "window.__JIU3D__.v568().lumen")
        r = J(page, f"window.__JIU3D__.debugSpawnKill('{kind}')")
        l1 = J(page, "window.__JIU3D__.v568().lumen")
        out[kind] = {'lumen': l1 - l0, 'lv': r.get('enemyLv') if r else None, 'hpMax': r.get('hpMax') if r else None}
    print('lumen per kill @hw_bridge Lv14:', json.dumps(out, ensure_ascii=False))
    # TTK Lv14 vs single hobgoblin (spawn at 0.9wu)
    J(page, "window.__JIU3D__.setAuto(true)"); page.wait_for_timeout(300)
    t0 = time.time(); l0 = J(page, "window.__JIU3D__.v568().lumen")
    J(page, "window.__JIU3D__.debugSpawnAtOffset('hobgoblin', 0.9, 0.3)")
    trace = []
    for i in range(80):
        page.wait_for_timeout(500)
        hs = J(page, "window.__JIU3D__.enemyPoseInfo().filter(e=>!e.dying).map(e=>Math.round(e.hp))")
        trace.append((round(time.time() - t0, 1), hs[:3]))
        l1 = J(page, "window.__JIU3D__.v568().lumen")
        if l1 > l0: print('hobgoblin killed in', round(time.time() - t0, 2), 's lumen+', l1 - l0); break
    print('trace', trace[:24])
    print('leader hp', J(page, "JSON.stringify(window.__JIU3D__.partyUnits ? window.__JIU3D__.partyUnits.map(u=>({hp:Math.round(u.hp),hpMax:u.comp.hpMax,alive:u.alive})) : null)")[:200])
    b.close()
httpd.shutdown()
