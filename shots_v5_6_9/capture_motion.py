#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.9 모션 BEFORE/AFTER 캡처 — 감상(closeup) 갤러리 + A.debugMotionFreeze 로 이동/공격 포즈 프리즈
   usage: capture_motion.py <page_file> <spec.json> <out_dir>
   spec.json: [{name, char, yaw, freeze:{moving,phase,ws,run,attack,p,cb,dir}}, ...]
"""
import functools, http.server, threading, os, json, sys, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
PAGE = sys.argv[1]; SPEC = sys.argv[2]; OUT = sys.argv[3]
os.makedirs(OUT, exist_ok=True)
SHOTS = json.load(open(SPEC, encoding='utf-8'))
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8817), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    errs = []
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.goto(f'http://127.0.0.1:{PORT}/{PAGE}', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('motioncap')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(400)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    # hide HUD-ish overlays for clean crops (실제 화면 아님 · 검수용)
    page.evaluate("(()=>{ const st=document.createElement('style'); st.id='__capStyle'; st.textContent='.hud,.tr,.dock,#miniStatus,#miniStatusComp,#appealBar,#banner,#plates,#tags,#speechLayer,#toastWrap,.gallery-row,.gallery-card{display:none!important}'; document.head.appendChild(st); })()")
    page.evaluate("window.__JIU3D__.setView('closeup')")
    page.wait_for_timeout(500)
    cur = None; t0 = time.time()
    for sh in SHOTS:
        ch = sh['char']
        if ch != cur:
            page.evaluate("k => window.__JIU3D__.selectGalleryChar(k)", ch)
            page.wait_for_function("k => window.__JIU3D__.state.loaded[k] === true && window.__JIU3D__.debugMotionInfo().char === k && window.__JIU3D__.state.galleryChar === k", arg=ch, timeout=60000)
            page.wait_for_timeout(1200)   # HD tex / settle
            cur = ch
        page.evaluate("y => window.__JIU3D__.setUnitYaw(y)", sh.get('yaw', 0))
        page.evaluate("s => window.__JIU3D__.debugMotionFreeze(s)", sh['freeze'])
        page.wait_for_timeout(sh.get('wait', 320))
        page.screenshot(path=f"{OUT}/{sh['name']}.png")
        print('shot', sh['name'], 't=%.1f' % (time.time() - t0), flush=True)
    page.evaluate("window.__JIU3D__.debugMotionUnfreeze()")
    print('errs', errs[:4])
    b.close()
httpd.shutdown()
