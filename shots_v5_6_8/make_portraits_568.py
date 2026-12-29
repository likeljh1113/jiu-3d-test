#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 초상화 2장 미세 교정 (0 크레딧)
  · karina: ox=-0.055 → 얼굴 좌우 중심을 X 중앙(200px)에 정확 배치 (기존 177px → 199px)
  · morgana: rimi 1.05→0.60 · exp 1.06→1.00 · filli 0.36 → 왼쪽 백림/키 하이라이트 날림 제거 (클리핑 248: 53px→20px)
  · 400×400 WebP q88 · 백업 shots_v5_6_8/backup_portraits/
"""
import functools, http.server, threading, os, io, json
from PIL import Image
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'; OUT = f'{ROOT}/shots_v5_6_8'
os.makedirs(f'{OUT}/backup_portraits', exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
JOBS = [
    ('karina', {'ox': -0.055}),
    ('morgana', {'rimi': 0.60, 'exp': 1.0, 'filli': 0.36}),
]


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8799), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    for key, params in JOBS:
        bp = f'{OUT}/backup_portraits/{key}.webp'
        if not os.path.exists(bp):
            Image.open(f'{ROOT}/assets/portraits/{key}.webp').save(bp, 'WEBP', quality=95)
        q = {'key': key, 'glb': f'/assets/{key}_h35_opt.glb'}
        q.update({k: str(v) for k, v in params.items()})
        qs = '&'.join(f'{a}={v}' for a, v in q.items())
        ctx = b.new_context(viewport={'width': 400, 'height': 400}, device_scale_factor=2)
        pg = ctx.new_page(); pg.set_default_timeout(60000)
        pg.goto(f'http://127.0.0.1:{PORT}/shots_v5_6_8/portrait_studio.html?{qs}', wait_until='load', timeout=60000)
        pg.wait_for_function('window.__ready === true || window.__err', timeout=60000)
        err = pg.evaluate('window.__err'); info = pg.evaluate('window.__info')
        png = pg.locator('#c').screenshot(type='png')
        im = Image.open(io.BytesIO(png)).convert('RGB')
        if im.size != (800, 800): im = im.resize((800, 800), Image.LANCZOS)
        im400 = im.resize((400, 400), Image.LANCZOS)
        im400.save(f'{OUT}/raw/after_{key}.png')
        out = f'{ROOT}/assets/portraits/{key}.webp'
        im400.save(out, 'WEBP', quality=88, method=6)
        res[key] = {'params': params, 'err': err, 'bytes': os.path.getsize(out), 'info': {k: info.get(k) for k in ('viewH', 'centerY', 'dist', 'headH')}}
        print('OK', key, json.dumps(res[key], ensure_ascii=False))
        ctx.close()
    b.close()
httpd.shutdown()
json.dump(res, open(f'{OUT}/portrait_568_render.json', 'w'), ensure_ascii=False, indent=1)
