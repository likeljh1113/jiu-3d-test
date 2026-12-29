#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""melee Idle 팔 각도 실험 — 배틀 화면 리더(근접)를 여러 파라미터로 스크린샷"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_5/raw'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8779), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
CANDS = json.loads(os.environ.get('IDLE_CANDS') or '[]')
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('idleprobe')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    # 3D 감상 클로즈업 — 근접(melee) 가렌트 · 카르툰
    page.evaluate("window.__JIU3D__.setGalleryChar('garent')")
    page.wait_for_timeout(2500)
    for i, c in enumerate(CANDS):
        page.evaluate("c => { window.__V565_IDLE_MELEE = c; }", c)
        page.wait_for_timeout(900)
        page.screenshot(path=f'{OUT}/idle_{i}.png', clip={'x': 340, 'y': 80, 'width': 600, 'height': 560})
        print('shot', i, c)
    b.close()
