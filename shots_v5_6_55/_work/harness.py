#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 공용 Playwright 하네스 — 로컬 서버 · 부팅 · 스킵 헬퍼."""
import functools, http.server, threading, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
PORT = 8998
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required',
      '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


def start_server(port=PORT, root=ROOT):
    httpd = TS(('127.0.0.1', port), functools.partial(Q, directory=root))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


class Session:
    def __init__(self, pw, port=PORT, viewport=(1280, 720), dsf=1, mobile=False):
        self.errs = []; self.bad = []
        self.b = pw.chromium.launch(headless=True, args=GL)
        self.ctx = self.b.new_context(viewport={'width': viewport[0], 'height': viewport[1]}, device_scale_factor=dsf)
        self.pg = self.ctx.new_page(); self.pg.set_default_timeout(120000)
        self.pg.on('pageerror', lambda e: self.errs.append('PAGEERR:' + str(e)[:400]))
        self.pg.on('console', lambda m: self.errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        self.pg.on('response', lambda r: self.bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
        self.port = port

    def boot(self, name='v5654probe'):
        pg = self.pg
        pg.goto(f'http://127.0.0.1:{self.port}/index.html', wait_until='domcontentloaded')
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", name)
        pg.wait_for_timeout(400)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(900)
        for _ in range(30):
            st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
            if st.get('playing'): break
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(500)
        for _ in range(10):
            if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(300)

    def ev(self, js, arg=None):
        return self.pg.evaluate(js, arg) if arg is not None else self.pg.evaluate(js)

    def close(self):
        try: self.b.close()
        except Exception: pass
