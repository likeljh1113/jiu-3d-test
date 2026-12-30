#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.18 VFX 스모크 — 고대비 스킬 VFX (세이렌 4종 + 일반) 캡처"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_18'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8898
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('vfx5618')")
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
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugKillAll&&A.debugKillAll(); A.debugNoSpawn&&A.debugNoSpawn(true); return 1;})()")
    pg.wait_for_timeout(400)
    # 낮 배경 밝은 섬에서 스킬 VFX 발사
    for sid, nm in [('seiren_flurry', 'flurry'), ('seiren_assassinate', 'assassinate'), ('seiren_ultimate', 'ultimate'), ('seiren_clone', 'summon'), ('__generic__', 'generic')]:
        r = pg.evaluate("(sid)=>window.__JIU3D__.v5618ShotVfx('karina', sid === '__generic__' ? 'nope' : sid)", sid)
        pg.wait_for_timeout(260)
        mid = pg.evaluate("window.__JIU3D__.v5618().vfx")
        pg.screenshot(path=f'{RAW}/smoke_vfx_{nm}.png')
        print(nm, r, mid)
        pg.wait_for_timeout(1400)
    print('ERRS', errs[:8]); print('BAD', bad[:8])
    ctx.close(); b.close()
