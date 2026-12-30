#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.9 지휘 화면 캡처 — 관문길 칩 · Lv.23 자동 추천 이동(② 잿빛 지하묘지) 토스트"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'; RAW = f'{ROOT}/shots_v5_6_9/raw'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8832), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(120000)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('cmdcap')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(30):
        page.wait_for_timeout(100)
        if (page.evaluate("window.__JIU3D__.trailerInfo()") or {}).get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugSetLevel(12); A.debugCloseAll&&A.debugCloseAll();})()")
    page.evaluate("window.__JIU3D__.debugCmdResetOnboard()")
    page.evaluate("window.__JIU3D__.cmdOpen()"); page.wait_for_timeout(600)
    page.screenshot(path=f'{RAW}/c_cmd_panel_1280.png')
    chips = page.evaluate("""(()=>Array.from(document.querySelectorAll('#ccBody .cc-chip')).map(x=>x.textContent.trim()))()""")
    print('chips', chips)
    page.evaluate("window.__JIU3D__.cmdClose()"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugSetLevel(23)"); page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.cmdCycle()")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; const c=A.v569().cmd; return c.last && c.last.arrived !== null;})()", timeout=30000)
    page.wait_for_timeout(250)
    page.screenshot(path=f'{RAW}/c_cmd_auto_catacomb_1280.png')
    print('last', json.dumps(page.evaluate("window.__JIU3D__.v569().cmd.last"), ensure_ascii=False))
    page.evaluate("window.__JIU3D__.debugSetLevel(12)")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; const v=A.v569(); return v.map==='highway';})()", timeout=30000)
    page.wait_for_timeout(700)
    page.screenshot(path=f'{RAW}/c_cmd_auto_highway_1280.png')
    print('last2', json.dumps(page.evaluate("window.__JIU3D__.v569().cmd.last"), ensure_ascii=False))
    b.close()
httpd.shutdown()
