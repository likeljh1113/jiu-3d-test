#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.18 레이아웃 스모크 — 900×432 (2인 편성 미니 상태창 2개) · 1024×768"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_18'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8899
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

def boot(p, w, h, tag):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('lay5618%s')" % tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugNoSpawn&&A.debugNoSpawn(true); return 1;})()")
    pg.wait_for_timeout(500)
    return b, ctx, pg

with sync_playwright() as p:
    for (w, h, tag) in [(900, 432, 'b'), (1024, 768, 'c')]:
        b, ctx, pg = boot(p, w, h, tag)
        # 동료 1명 지급 + 편성 → 파티원 미니 상태창 표시
        g = pg.evaluate("window.__JIU3D__.debugGrant({grade:'uncommon'})")
        pg.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", g['id'])
        pg.wait_for_timeout(900)
        v = pg.evaluate("window.__JIU3D__.v5618()")
        print(tag, 'mini', json.dumps({k: v['mini'][k] for k in ('root', 'barsW', 'barsPct', 'grid', 'compRoot')}, ensure_ascii=False))
        print(tag, 'compRect', pg.evaluate("(()=>{const r=document.getElementById('miniStatusComp').getBoundingClientRect(); const l=document.getElementById('miniStatus').getBoundingClientRect(); return {leader:[l.left,l.top,l.width,l.height], comp:[r.left,r.top,r.width,r.height], dockTop: document.getElementById('dock').getBoundingClientRect().top};})()"))
        pg.screenshot(path=f'{RAW}/smoke_layout_{tag}.png')
        pg.screenshot(path=f'{RAW}/smoke_mini_{tag}.png', clip={'x': 0, 'y': 20, 'width': 280, 'height': 330})
        ctx.close(); b.close()
