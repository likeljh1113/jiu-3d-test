#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.11 절전 모드(state.lite) 스모크 — 토글 후 타격·스킬에서 오류 0 · 디테일 경량(스파크 1겹 · 회전 0 · 불티 수 감소) 확인"""
import functools, http.server, threading, os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'; OUT = f'{ROOT}/shots_v5_6_11'; PORT = 8853
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT)); threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    page = b.new_context(viewport={'width': 900, 'height': 432}).new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('lite')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll&&A.debugCloseAll(); A.v53TeleportUV(0.50,0.815); return 1;})()")
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return 1;})()")
    page.wait_for_timeout(500)
    res['lite_before'] = page.evaluate("!!window.__JIU3D__.state.lite")
    page.evaluate("(()=>{const A=window.__JIU3D__; if (!A.state.lite) A.toggleLite(); A.debugClearAllEnemies&&A.debugClearAllEnemies(); const z=A.zInfo(); A.debugDummy(z.leader.x+1.18, z.leader.z-0.06, 9000000); A.debugClearFloaters&&A.debugClearFloaters(); A.debugFxClear&&A.debugFxClear(); return 1;})()")
    page.wait_for_timeout(400)
    res['lite_on'] = page.evaluate("!!window.__JIU3D__.state.lite")
    res['hit'] = page.evaluate("(()=>{const A=window.__JIU3D__; const r=A.debugSimulateHit(0,false); const v=A.vfxInfo(); return {r, n:v.count, kinds:v.byKind, rings:v.rings.map(x=>({spin:x.spin, tex:x.tex})), sparks:v.sparks.map(x=>({tex:x.tex})), arcs:v.arcs.length};})()")
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugFxClear&&A.debugFxClear(); A.debugClearFloaters&&A.debugClearFloaters(); return 1;})()")
    page.wait_for_timeout(200)
    res['skill'] = page.evaluate("(()=>{const A=window.__JIU3D__; const r=A.debugSimulateHit(0,true); const v=A.vfxInfo(); return {r, n:v.count, kinds:v.byKind, rings:v.rings.length, sparks:v.sparks.map(x=>x.tex)};})()")
    page.screenshot(path=f'{OUT}/raw/after_lite_skill_900.png')
    page.wait_for_timeout(600)
    res['errN'] = page.evaluate("(window.__errors||[]).length")
    page.evaluate("(()=>{const A=window.__JIU3D__; if (A.state.lite) A.toggleLite(); return 1;})()")
    b.close()
httpd.shutdown()
res['errs'] = errs[:5]
json.dump(res, open(f'{OUT}/verify_lite_smoke.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False)[:700])
