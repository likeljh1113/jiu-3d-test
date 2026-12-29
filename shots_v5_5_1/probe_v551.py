#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import functools, http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5_1'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
t0 = time.time()
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    print('ready in', round(time.time() - t0, 1), 'errs', errs[:5])
    page.evaluate("window.__JIU3D__.enterGame('v551probe')")
    page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.wait_for_timeout(1400)
    # add 3 companions + set party (MAX 1)
    ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(3)")
    print('companions', ids)
    print('setParty', page.evaluate("(ids) => window.__JIU3D__.debugSetParty(ids)", ids))
    page.wait_for_timeout(1200)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(400)
    v = page.evaluate("(() => { const A = window.__JIU3D__; const v = A.v551(); return v; })()")
    print(json.dumps(v, ensure_ascii=False, indent=1)[:9000])
    page.screenshot(path=f'{RAW}/probe_island.png')
    print('errs final', errs[:10])
    print('errors array', page.evaluate("(window.__errors||[]).slice(0,10)"))
    b.close()
