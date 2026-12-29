#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 보스룸 단독 캡처 — 카르툰 투구·견갑 밀착 (짧은 세션 · error 0)."""
import functools, http.server, socketserver, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_4_1'; RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]; threading.Thread(target=httpd.serve_forever, daemon=True).start()
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:250]))
    page.on('console', lambda m: errs.append('console:' + m.text[:180]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v541boss')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_timeout(1200)
    page.evaluate("window.__JIU3D__.state.portalCd = 999; window.__JIU3D__.setAuto(false); window.__JIU3D__.teleportIslandZone('boss_island')")
    page.wait_for_timeout(4200)
    page.screenshot(path=f'{RAW}/kartoon.png')
    rep['kartoonFit'] = page.evaluate("window.__JIU3D__.v541().kartoonFit")
    rep['kartoon2'] = page.evaluate("window.__JIU3D__.kartoon()")
    rep['v'] = page.evaluate("(() => { const A = window.__JIU3D__, v = A.v541(), s = A.getStats(); return { version: v.version, badge: v.badge, title: v.title, map: s.map, fps: s.fps, errN: (window.__errors || []).length, errs: (window.__errors || []).slice(0, 6), shadowLook: v.shadowLook, shadowEyes: v.shadowEyes, ui: v.ui }; })()")
    rep['errs'] = errs[:8]; rep['errN'] = len(errs)
    b.close()
json.dump(rep, open(f'{OUT}/v541_boss_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({'errN': rep['errN'], 'errs': rep['errs'], 'v': {k: rep['v'][k] for k in ('version', 'badge', 'map', 'errN', 'fps')}, 'fit': {k: rep['kartoonFit'].get(k) for k in ('bodyY', 'H', 'helm', 'pauldronL', 'pauldronR', 'helmBottomFrac', 'pauldronFrac', 'orcFit')}}, ensure_ascii=False))
