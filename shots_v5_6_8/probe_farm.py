#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 자동사냥 에러/딜 확인"""
import functools, http.server, threading, os, json, sys, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_8/raw'; os.makedirs(OUT, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8802), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []
def J(page, expr): return page.evaluate(expr)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:800]))
    page.on('console', lambda m: errs.append('CONSOLE ' + m.text[:400]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    J(page, "window.__JIU3D__.enterGame('v568farm')"); page.wait_for_timeout(500)
    if J(page, "document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = J(page, "window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(1200)
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)
    print('level', J(page, "JSON.stringify(window.__JIU3D__.debugSetLevel(12))"))
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('highway')"); J(page, "window.__JIU3D__.debugZoneFadeDone()"); page.wait_for_timeout(500)
    print('move', J(page, "JSON.stringify(window.__JIU3D__.debugMoveLeaderTo(0.5067,0.6693))")); page.wait_for_timeout(600)
    J(page, "(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); A.setAuto(true);})()")
    for k in range(6):
        page.wait_for_timeout(5000)
        v = J(page, "window.__JIU3D__.v568()")
        e = v['enemies']
        print(k, 'lumen', v['lumen'], 'enemies', len(e), 'hp?', J(page, "JSON.stringify(window.__JIU3D__.enemyPoseInfo().slice(0,3))")[:300], 'leader', v['leader'], 'errs', v['errs'][-2:], 'loopErr', v['loopErrN'])
    print('tele', J(page, "JSON.stringify(window.__JIU3D__.teleportInfo())")[:400])
    print('ERRS', errs[:5], 'BAD', bad[:5])
    b.close()
httpd.shutdown()
