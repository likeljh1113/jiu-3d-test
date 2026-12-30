#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.13 사전 실측 — 마을 귀환 후보 좌표 walkable/safe + 현재 관문길 스폰 수 확인"""
import os, json, time, functools, http.server, threading
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'
PORT = 8873
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

def enter(page):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('probe13')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(40):
        st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
        if st.get('playing'): break
        page.wait_for_timeout(150)
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    page.wait_for_timeout(300)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    pg.wait_for_timeout(300)
    cands_island = [[0.47, 0.756], [0.5856, 0.8175], [0.40, 0.80], [0.50, 0.80], [0.45, 0.72], [0.35, 0.78], [0.60, 0.84], [0.30, 0.80], [0.47, 0.70]]
    out = {'island': [], 'silver': []}
    for u, v in cands_island:
        r = pg.evaluate("""([u,v])=>{const A=window.__JIU3D__; const pr=A.safeZoneProbe(u,v); if(!pr) return {u,v,err:'noprobe'}; const bl=A.maskBlockedAt(pr.x, pr.z, 0.16); const lead=A.debugLeaderUV(); return {u,v,safe:pr.safe,mask:pr.mask,blocked:bl,x:pr.x,z:pr.z};}""", [u, v])
        out['island'].append(r)
    out['leader0'] = pg.evaluate("window.__JIU3D__.debugLeaderUV()")
    # silver
    pg.evaluate("window.__JIU3D__.switchMap('silver_citadel')")
    for _ in range(80):
        pg.wait_for_timeout(400)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'silver_citadel': break
    pg.wait_for_timeout(1500)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    cands_silver = [[0.30, 0.45], [0.25, 0.40], [0.35, 0.50], [0.30, 0.60], [0.20, 0.35], [0.40, 0.30], [0.22, 0.55], [0.38, 0.60], [0.30, 0.30]]
    for u, v in cands_silver:
        r = pg.evaluate("""([u,v])=>{const A=window.__JIU3D__; const pr=A.safeZoneProbe(u,v); if(!pr) return {u,v,err:'noprobe'}; const bl=A.maskBlockedAt(pr.x, pr.z, 0.16); return {u,v,safe:pr.safe,mask:pr.mask,blocked:bl,x:pr.x,z:pr.z};}""", [u, v])
        out['silver'].append(r)
    out['leader_silver'] = pg.evaluate("window.__JIU3D__.debugLeaderUV()")
    out['errs'] = errs[:5]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    b.close()
