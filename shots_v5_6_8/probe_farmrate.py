#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 관문길 자동사냥 60초 실측 (Lv14 · 생존 보조) → 5분치 루멘"""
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
httpd = TS(('127.0.0.1', 8805), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
def J(page, expr): return page.evaluate(expr)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    J(page, "window.__JIU3D__.enterGame('v568rate')"); page.wait_for_timeout(500)
    if J(page, "document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = J(page, "window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(1200)
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('highway')"); J(page, "window.__JIU3D__.debugZoneFadeDone()"); page.wait_for_timeout(500)
    J(page, "window.__JIU3D__.debugSetLevel(14)")
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.707,0.582)"); page.wait_for_timeout(700)
    J(page, "window.__JIU3D__.debugNoSpawn(false)"); J(page, "window.__JIU3D__.setAuto(true)")
    page.wait_for_timeout(3000)
    l0 = J(page, "window.__JIU3D__.v568().lumen")
    kills0 = J(page, "(()=>{try{return JSON.parse(localStorage.getItem('jiu3d_v5_save')).kills||0}catch(e){return 0}})()")
    t0 = time.time(); lv0 = J(page, "window.__JIU3D__.v568().map")
    for i in range(30):
        page.wait_for_timeout(2000)
        J(page, "(()=>{const A=window.__JIU3D__; if(A.debugHpAll) A.debugHpAll(1);})()")
    dt = time.time() - t0
    v = J(page, "window.__JIU3D__.v568()")
    kills1 = J(page, "(()=>{try{return JSON.parse(localStorage.getItem('jiu3d_v5_save')).kills||0}catch(e){return 0}})()")
    print('RATE %.1fs gain %s lumen | kills %s -> %s (%s) | per5min ~%.0f lumen | zone %s | enemies %d | errN %d' % (dt, v['lumen'] - l0, kills0, kills1, kills1 - kills0, (v['lumen'] - l0) / dt * 300, json.dumps(v['zone'], ensure_ascii=False), len(v['enemies']), v['errN']))
    print('errs', v['errs'])
    page.screenshot(path=f'{ROOT}/shots_v5_6_8/raw/probe_farmrate.png')
    b.close()
httpd.shutdown()
