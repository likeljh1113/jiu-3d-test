#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.5 빠른 스모크 — 로컬 서버 부팅 · 에러 0 · 버전/카르툰/스탯 확인"""
import functools, http.server, threading, os, json, sys
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_5'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8777), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []
W, H = 1280, 720
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1); page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v565smoke')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(600)
    v = page.evaluate("window.__JIU3D__.v565()")
    print('version/title/badge:', v['version'], v['title'], v['badge'], v['kicker'])
    print('grades:', json.dumps(v['grades'], ensure_ascii=False))
    print('potions:', json.dumps(v['potions']))
    print('statScale:', v['statScale'], 'errN', v['errN'], v['errs'][-3:], 'pageErrs', errs[:5], 'bad', bad[:5])
    print('kartoon:', json.dumps(v['kartoon'], ensure_ascii=False)[:1500])
    st = page.evaluate("(()=>{const A=window.__JIU3D__; return {base: A.compStats('karina'), pot: A.kartoonV565(), enemyK: A.enemyDefsInfo().filter(e=>['kartoon','slime','morgas_boss','goblin_chieftain','king_bugbear'].includes(e.key))};})()")
    print('karina Lv1:', json.dumps({k: st['base'][k] for k in ('lv','atk','def','hpMax','mpMax','skillPow','combatPower')}))
    page.evaluate("window.__JIU3D__.debugSetLevel(16, 'karina')"); page.wait_for_timeout(200)
    print('karina Lv16:', json.dumps({k: v2 for k, v2 in page.evaluate("(()=>{const s=window.__JIU3D__.compStats('karina'); return {atk:s.atk,def:s.def,hpMax:s.hpMax,mpMax:s.mpMax,skillPow:s.skillPow,cp:s.combatPower};})()").items()}))
    print('enemies:', json.dumps(st['enemyK'], ensure_ascii=False))
    page.evaluate("window.__JIU3D__.debugSetLevel(1, 'karina')")
    b.close()
print('SMOKE DONE errs', len(errs), 'bad', len(bad))
