#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 살아있는 셰이더 스모크 — 부팅 · aliveInfo · 프로브(정지 픽셀 0 / 움직임 >0) · 스크린샷"""
import functools, http.server, threading, os, json, time, sys
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_4'
os.makedirs(f'{OUT}/raw', exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8764), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; missing = []
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    def _c(m):
        if m.type == 'error':
            t = m.text[:300]
            if 'WebGL' not in t and 'GPU stall' not in t and 'GL Driver' not in t: errs.append('console:' + t)
    page.on('console', _c)
    page.on('response', lambda r: missing.append(str(r.status) + ' ' + r.url.split('/')[-1]) if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('smoke564')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100)
        tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn && A.debugNoSpawn(true);})()")
    page.wait_for_timeout(2600)
    info = page.evaluate("window.__JIU3D__.aliveInfo()")
    print('ALIVE', json.dumps(info, ensure_ascii=False))
    # probe: structure vs animated points (uv in map 0..1)
    pts = json.load(open(f'{OUT}/alive/probe_points.json'))
    uvs = [list(v) for v in pts.values()]
    p0 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 0.0)", uvs)
    p1 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 1.5)", uvs)
    p2 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 6.0)", uvs)
    for i, k in enumerate(pts):
        print(k, 't0', p0[i], 't1.5', p1[i], 't6', p2[i])
    page.screenshot(path=f'{OUT}/raw/smoke_alive_1280.png')
    page.wait_for_timeout(1500)
    page.screenshot(path=f'{OUT}/raw/smoke_alive_1280_b.png')
    print('errs', errs[:8], 'missing', missing[:8])
    b.close()
