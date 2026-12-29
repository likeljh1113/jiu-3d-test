#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 빠른 기능 스모크: 미니 상태창 · 보스룸 토스트 · 카르툰 · 보스룸 로스터 격리 · 합성 안전장치 · TEST 칩 · 신규 6종"""
import functools, http.server, threading, os, json, sys
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_4'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8769), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1280, 720)
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1); page = ctx.new_page()
    errs = []; page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('smoke564b')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100)
        tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn && A.debugNoSpawn(true);})()")
    page.wait_for_timeout(1500)
    print('--- miniStatusMetrics', json.dumps(page.evaluate("window.__JIU3D__.miniStatusMetrics()"), ensure_ascii=False)[:900])
    # give companions + party (2인) to test mini comp + boss isolation
    r = page.evaluate("""(()=>{const A=window.__JIU3D__; const out={};
      const c1=A.debugMakeComp('common','lancer_common_m','테스터1'); const c2=A.debugMakeComp('common','assassin_common_f','테스터2'); const c3=A.debugMakeComp('uncommon','lancer_uncommon_f','테스터3');
      out.made=[c1&&c1.id,c2&&c2.id,c3&&c3.id];
      if(c1) A.debugSetParty([c1.id]);
      return out;})()""")
    print('--- make/party', r)
    page.wait_for_timeout(800)
    print('--- miniStatusMetrics2', json.dumps(page.evaluate("window.__JIU3D__.miniStatusMetrics()"), ensure_ascii=False)[:900])
    # boss room switch
    page.evaluate("window.__JIU3D__.switchMap('boss_island')")
    page.wait_for_timeout(1500)
    print('--- toast@1.5s', json.dumps(page.evaluate("window.__JIU3D__.toastInfo()"), ensure_ascii=False))
    page.wait_for_timeout(2300)
    print('--- toast@3.8s', json.dumps(page.evaluate("window.__JIU3D__.toastInfo()"), ensure_ascii=False))
    page.wait_for_timeout(1500)
    print('--- kartoon', json.dumps(page.evaluate("window.__JIU3D__.kartoonInfo()"), ensure_ascii=False))
    print('--- bossIso', json.dumps(page.evaluate("window.__JIU3D__.bossIsoInfo()"), ensure_ascii=False)[:900])
    page.screenshot(path=f'{OUT}/raw/_smoke_boss_{W}.png')
    print('errs', errs[:6])
    b.close()
