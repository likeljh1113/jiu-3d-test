#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5 AUTO 3단 버튼 상태 3종 스크린샷 (leader / free / off)."""
import functools, http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
RAW = f'{ROOT}/shots_v5_5/raw'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v55auto')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.wait_for_timeout(1300)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(200)
    order = []
    for i in range(3):
        page.evaluate("window.__JIU3D__.cmdCycle()")
        page.wait_for_timeout(250)
        st = page.evaluate("({mode: document.getElementById('btnAuto').getAttribute('data-mode'), text: document.querySelector('#btnAuto b').textContent, color: getComputedStyle(document.getElementById('btnAuto')).color})")
        order.append(st)
        page.locator('#btnAuto').screenshot(path=f'{RAW}/auto_btn_{i}_{st["mode"]}.png')
    res['states'] = order
    b.close()
json.dump(res, open(f'{ROOT}/shots_v5_5/auto_states.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
