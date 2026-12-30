#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.14 빠른 프로브 — 2D 대성당 무대 스크린샷 + stageInfo + 오류 확인"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_14'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8864
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

grade = sys.argv[1] if len(sys.argv) > 1 else 'epic'
w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1280, 720)
tag = sys.argv[4] if len(sys.argv) > 4 else f'{grade}_{w}'
wait_after = float(sys.argv[5]) if len(sys.argv) > 5 else 2.2

errs = []; bad = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1][:60]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('probe5614')")
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    pg.wait_for_timeout(300)
    info0 = pg.evaluate("window.__JIU3D__.v5614 ? window.__JIU3D__.v5614.info() : null")
    print('info:', json.dumps(info0, ensure_ascii=False)[:600])
    r = pg.evaluate("(g)=>window.__JIU3D__.debugSummonCineN(g, 10)", grade)
    print('summon:', json.dumps(r, ensure_ascii=False)[:400])
    pg.wait_for_timeout(300)
    print('stage:', pg.evaluate("window.__JIU3D__.debugSummonStage()"))
    pg.wait_for_timeout(int(wait_after * 1000))
    pg.screenshot(path=f'{RAW}/probe_{tag}_a.png')
    si = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    if si:
        print('stageInfo hi:', si.get('highest'), si.get('gradeColor'), si.get('expectedColor'), 'chars', len(si.get('chars', [])), 'loaded', si.get('loaded'), 'grounded', si.get('grounded'), 'shadows', si.get('shadows'))
        print('rune:', json.dumps(si.get('rune'), ensure_ascii=False)[:400])
        print('rays:', si.get('rays'), 'ace', si.get('aceBurst'), 'particles', si.get('particles'), 'canvas', si.get('canvas'), 'rect', si.get('rect'))
        for c in si.get('chars', []):
            print('  ', c['idx'], c['key'], c['grade'], c['role'], 'z', c['z'], 'visW', c['vis']['w'], 'visH', c['vis']['h'], 'feet', c['feetY'], 'exp', c['expectedFeetY'], 'gnd', c['grounded'], 'nat', c['natural'], 'sh', c['shadow'], 'phase', c['phase'])
        json.dump(si, open(f'{RAW}/probe_{tag}_info.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    else:
        print('NO stageInfo (c2d not active?)', pg.evaluate("window.__JIU3D__.v5610.cathedral()"))
    pm = pg.evaluate("window.__JIU3D__.v5614.probeMotes()")
    print('motes:', pm)
    pg.wait_for_timeout(1200)
    pg.screenshot(path=f'{RAW}/probe_{tag}_b.png')
    print('errors:', errs[:10])
    print('bad:', bad[:10])
    b.close()
