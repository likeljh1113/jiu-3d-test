#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.6 빠른 스모크 — 부팅 · 버전 · 무기 GLB 6종 로드 · 에러 0 확인"""
import functools, http.server, threading, os, json, sys
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_6'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8781), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []
W, H = 1280, 720
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1); page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v566smoke')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(600)
    v = page.evaluate("window.__JIU3D__.v566()")
    print('version/title/badge/kicker:', v['version'], v['title'], v['badge'], v['kicker'])
    print('errN', v['errN'], v['errs'], 'pageErrs', errs[:8], 'bad', bad[:8])
    print('weaponGlb:', json.dumps([(w['asset'], w['loaded'], w['failed']) for w in v['weaponGlb']]))
    print('pending', v['pending'], 'kinds', json.dumps(v['weaponKinds'], ensure_ascii=False)[:600])
    b.close()
print('SMOKE DONE errs', len(errs), 'bad', len(bad))
