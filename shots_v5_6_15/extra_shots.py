#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 보드용 추가 캡처 — 검성 상세 카드(상단/하단 컷인 대사) 1280"""
import functools, http.server, threading, os
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'; RAW = f'{ROOT}/shots_v5_6_15/raw'
PORT = 8870
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('extrashots')"); pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(800)
    for _ in range(30):
        try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.wait_for_timeout(200); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    pg.evaluate("window.__JIU3D__.v5615.openHeroStory('sword_saint_v4')"); pg.wait_for_timeout(800)
    pg.screenshot(path=f'{RAW}/v5615_hero_detail_sword_saint_1280.png')
    pg.evaluate("(()=>{const b=document.getElementById('sheetBody'); b.scrollTop=b.scrollHeight; return b.scrollTop;})()"); pg.wait_for_timeout(350)
    pg.screenshot(path=f'{RAW}/v5615_hero_detail_sword_saint_bottom_1280.png')
    print('done', pg.evaluate("window.__JIU3D__.v5615.storyDom().detailHero"))
    b.close()
