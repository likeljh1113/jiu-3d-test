#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 스모크 — 관문길 진입/마스크/셰이더/포탈/페이드 빠른 확인"""
import functools, http.server, threading, os, json, sys
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_8/raw'; os.makedirs(OUT, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8796), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1280, 720)
errs = []; bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:500]))
    page.on('console', lambda m: errs.append('CONSOLE ' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    print('ready, errs', errs[:3], 'v568?', page.evaluate("typeof window.__JIU3D__.v568"))
    page.evaluate("window.__JIU3D__.enterGame('v568smoke')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)
    v = page.evaluate("window.__JIU3D__.v568()")
    print('v0', json.dumps({k: v[k] for k in ('version','title','badge','kicker','errN','emojiBody','saveKeys','map','mask')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/smoke_{W}_island.png')
    # go highway via debug fade switch
    page.evaluate("window.__JIU3D__.debugZoneFadeSwitch('highway')")
    page.wait_for_timeout(250)
    print('mid fade', page.evaluate("window.__JIU3D__.debugFadeState()"))
    page.evaluate("window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(600)
    v = page.evaluate("window.__JIU3D__.v568()")
    print('in highway', json.dumps({k: v[k] for k in ('map','zone','hudMap','mmLabel','bgMap','bgTiles','tileStream','mask','bg','leader','portalPos','fade','errN','errs','loopErrN')}, ensure_ascii=False)[:1600])
    page.wait_for_timeout(1500)
    v = page.evaluate("window.__JIU3D__.v568()")
    print('after wait', json.dumps({k: v[k] for k in ('map','zone','bgTiles','tileStream','mask','leader','errN')}, ensure_ascii=False)[:800])
    a = page.evaluate("window.__JIU3D__.aliveInfo()")
    print('alive', json.dumps(a, ensure_ascii=False)[:600])
    page.screenshot(path=f'{OUT}/smoke_{W}_highway.png')
    print('ERRS', errs[:8], 'BAD', bad[:8])
    b.close()
httpd.shutdown()
