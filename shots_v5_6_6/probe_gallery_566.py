#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.6 무기 갤러리 눈검수 — 캐릭터별 근접 스크린샷 + weaponProbe JSON"""
import functools, http.server, threading, os, json, sys
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_6/probe'; os.makedirs(OUT, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8782), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
keys = sys.argv[1:] or ['karina', 'sword_saint_v4', 'kaien', 'jade', 'magic03_m', 'magic05_m_mage']
W, H = 1280, 720
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1); page = ctx.new_page(); page.set_default_timeout(90000)
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v566probe')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)
    for k in keys:
        try:
            page.evaluate("k => window.__JIU3D__.setGalleryChar(k)", k)
            page.wait_for_function("k => window.__JIU3D__.state.loaded[k] === true", arg=k, timeout=60000)
            page.wait_for_timeout(1200)
            # Force idle pose to settle + wait for weapon fill
            for _ in range(30):
                info = page.evaluate("k => window.__JIU3D__.weaponProbe(k)", k)
                if info and info.get('count') and all(w['filled'] for w in info['weapons']): break
                page.wait_for_timeout(200)
            page.wait_for_timeout(500)
            page.screenshot(path=f'{OUT}/gallery_{k}.png')
            print(k, json.dumps(info, ensure_ascii=False)[:600])
        except Exception as e:
            print('FAIL', k, str(e)[:300])
    print('errs', len(errs), errs[:5])
    b.close()
