#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""6종 400×400 초상화 생성 — 실제 3D GLB 를 three.js 로 헤드샷 렌더 → PNG → webp q88"""
import functools, http.server, threading, os, json, io
from PIL import Image
from playwright.sync_api import sync_playwright
_S='/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH']=_S+((':'+os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT='/workspace/work/jiu-3d-test-ghpages'
OUT=f'{ROOT}/shots_v5_6_4'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
KEYS=['lancer_common_m','lancer_uncommon_f','lancer_rare_m','assassin_common_f','assassin_uncommon_m','assassin_rare_f']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',8766), functools.partial(Q, directory=ROOT)); PORT=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
res={}
with sync_playwright() as p:
    b=p.chromium.launch(args=GL,headless=True)
    for k in KEYS:
        ctx=b.new_context(viewport={'width':420,'height':420}, device_scale_factor=1)
        page=ctx.new_page()
        page.goto(f'http://127.0.0.1:{PORT}/shots_v5_6_4/portrait_shot.html?key={k}', wait_until='load', timeout=60000)
        page.wait_for_function('window.__ready === true || window.__err', timeout=60000)
        err=page.evaluate('window.__err')
        if err: print('ERR', k, err); ctx.close(); continue
        png=page.locator('#c').screenshot(type='png')
        im=Image.open(io.BytesIO(png)).convert('RGB').resize((400,400), Image.LANCZOS)
        outp=f'{ROOT}/assets/portraits/{k}.webp'
        im.save(outp, 'WEBP', quality=88, method=5)
        im.save(f'{OUT}/raw/portrait_{k}.png')
        res[k]={'bytes':os.path.getsize(outp),'size':[400,400]}
        print('OK', k, res[k]); ctx.close()
    b.close()
json.dump(res, open(f'{OUT}/portrait_summary.json','w'), indent=1)
