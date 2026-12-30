#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.17 — 세이렌 쌍단검 BEFORE/AFTER 갤러리 정면·측면 캡처"""
import functools, http.server, threading, os, sys, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_17/raw'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'before'
PORT = 8891
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('v5617seir%s')" % TAG)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(800)
    try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(30):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.debugCloseAll&&A.debugCloseAll()}catch(e){}; A.debugNoSpawn&&A.debugNoSpawn(true); return 1;})()")
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; return 1;})()")
    pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.setGalleryChar('seiren')")
    pg.wait_for_timeout(1600)
    pg.evaluate("window.__JIU3D__.setGalZoom(1.25)")
    pg.wait_for_timeout(300)
    for name, yaw in [('front', 0), ('side', 90), ('back', 180), ('side2', 35)]:
        pg.evaluate("(y)=>window.__JIU3D__.setUnitYaw(y)", yaw)
        pg.wait_for_timeout(700)
        pg.screenshot(path=f'{OUT}/seiren_{TAG}_{name}.png', clip={'x': 320, 'y': 20, 'width': 640, 'height': 660})
    # API info
    info = pg.evaluate("""(()=>{ const A=window.__JIU3D__; const g = A.jobWeaponInfo('seiren'); let rr=null; try{ rr=A.debugSeirenDagger&&A.debugSeirenDagger(); }catch(e){} return {g, rr}; })()""")
    print('INFO', info)
    print('ERRS', errs[:5])
    b.close()
