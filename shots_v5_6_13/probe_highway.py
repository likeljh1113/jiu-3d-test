#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""관문길 스폰 슬롯 상태 실측 (스폰 지연 원인 확인)"""
import os, json, time, functools, http.server, threading
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'; PORT = 8874
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}); pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('probeh')"); pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); return 1;})()")
    pg.evaluate("window.__JIU3D__.switchMap('highway')")
    for _ in range(60):
        pg.wait_for_timeout(400)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'highway': break
    pg.wait_for_timeout(1200)
    print('map', pg.evaluate("window.__JIU3D__.getMap()"))
    print('spawnerInfo', json.dumps(pg.evaluate("window.__JIU3D__.spawnerInfo && window.__JIU3D__.spawnerInfo()"), ensure_ascii=False)[:500])
    pg.evaluate("window.__JIU3D__.debugNoSpawn(false)")
    for i in range(14):
        pg.wait_for_timeout(1000)
        st = pg.evaluate("""(()=>{const A=window.__JIU3D__; const s=A.state; const en=A.safeZoneEnemies();
          return {n:en.length, frames:s.frames, mul:s.timeMul, fps: window.__fps || null};})()""")
        print(i, st, flush=True)
    # slot states via internals not exposed; use spawnerInfo?
    print('spawnerInfo2', json.dumps(pg.evaluate("window.__JIU3D__.spawnerInfo && window.__JIU3D__.spawnerInfo()"), ensure_ascii=False)[:800])
    print('errs', errs[:4])
    b.close()
