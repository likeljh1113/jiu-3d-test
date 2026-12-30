#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.17 — 히든 3인 1:1 투명 누끼 v2 교체 확인 (10연차 대성당 hidden10 + 세이렌 1:1 컷인)"""
import functools, http.server, threading, os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_17/raw'
PORT = 8896
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('v5617cath')")
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(800)
    try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(30):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); try{A.cmdClose&&A.cmdClose()}catch(e){}; A.debugNoSpawn&&A.debugNoSpawn(true); return 1;})()")
    pg.wait_for_timeout(300)
    # 10연차 대성당 (hidden 10)
    pg.evaluate("window.__JIU3D__.debugSummonCineN('hidden', 10)"); pg.wait_for_timeout(300)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.1;})()", timeout=30000)
    si = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    pg.screenshot(path=f'{OUT}/v5617_cathedral_hidden10_1280.png')
    res['cathedral'] = {'highest': si.get('highest'), 'loaded': si.get('loaded'), 'grounded': si.get('grounded'), 'keys': [c['key'] for c in si['chars']], 'srcs': [c['src'] for c in si['chars']], 'natural': [c['natural'] for c in si['chars']], 'complete': all(c['complete'] for c in si['chars'])}
    # 세이렌 1:1 컷인
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); A.grantTickets(30,'normal'); return 1;})()"); pg.wait_for_timeout(350)
    pg.evaluate("window.__JIU3D__.v5615.debugSummonHero('seiren')"); pg.wait_for_timeout(300)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=0.9;})()", timeout=20000)
    sc = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    si2 = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    pg.screenshot(path=f'{OUT}/v5617_cutin_seiren_1280.png')
    res['seiren'] = {'cutin': sc.get('cine'), 'chars': [{'key': c['key'], 'src': c['src'], 'natural': c['natural'], 'complete': c['complete']} for c in (si2.get('chars') or [])]}
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(800)
    res['errs'] = errs[:4]; res['bad'] = bad[:4]
    b.close()
print(json.dumps(res, ensure_ascii=False, indent=1))
open(f'{ROOT}/shots_v5_6_17/cathedral_report.json', 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1))
