#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.9 밀집 교전 캡처 (1280×720) — 원형 광장 중앙에서 AUTO ON · 몹이 몰려든 상태"""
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
httpd = TS(('127.0.0.1', 8834), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(120000)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('fight')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(30):
        page.wait_for_timeout(100)
        if (page.evaluate("window.__JIU3D__.trailerInfo()") or {}).get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(true); A.debugNoSpawn(false); A.debugSetLevel(12); A.debugSetLumen(500); A.debugCloseAll&&A.debugCloseAll();})()")
    page.evaluate("window.__JIU3D__.debugHighwayTravel('to_highway')")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; return A.state.map==='highway' && !A.debugFadeState().active;})()", timeout=30000)
    page.evaluate("window.__JIU3D__.debugMoveLeaderTo(0.5067, 0.6693)")
    page.evaluate("window.__JIU3D__.debugTimeMul(4)")
    g0 = page.evaluate("window.__JIU3D__.state.gameT")
    page.wait_for_function("g => window.__JIU3D__.state.gameT > g + 12", arg=g0, timeout=240000)
    page.evaluate("window.__JIU3D__.debugTimeMul(1)")
    page.wait_for_timeout(900)
    vis = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v569(); let on=0; for (const e of v.enemies){ const s=A.worldToScreen(e.x,0.35,e.z); if (s&&s.x>=0&&s.x<=1280&&s.y>=0&&s.y<=720) on++; } return {on:on, total:v.hwAlive.total};})()")
    print('visible', vis)
    page.screenshot(path=f'{RAW}/a_highway_fight_1280.png')
    b.close()
httpd.shutdown()
