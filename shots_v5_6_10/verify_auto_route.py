#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.10 자동 이동 전체 경로 확인 — ① 섬 → (나룻배) → 관문길 → (P3 성문) → ③ 백은의 성채 (무료 주행)"""
import functools, http.server, threading, os, time, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8843), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
out = {'steps': [], 'errors': []}
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    page = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1).new_page(); page.set_default_timeout(60000)
    page.on('pageerror', lambda e: out['errors'].append(str(e)[:200]))
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=120000)
    page.evaluate("window.__JIU3D__.enterGame('autoRoute')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900); page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    page.wait_for_timeout(400)
    ev0 = page.evaluate; J = lambda js: ev0("(function(){" + js + "})()")
    print('setup', J("const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugAddLumen(3000); A.debugCloseAll&&A.debugCloseAll(); A.v53TeleportUV(0.5856, 0.8175); A.v5610.openTravelChoice('cit_gate'); return A.v5610.chooseTravel('auto');"), flush=True)
    t0 = time.time(); last = None; ok = False; log = []
    while time.time() - t0 < 230:
        page.wait_for_timeout(2500)
        st = J("const A=window.__JIU3D__; return {map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, lead:A.v5610.leader(), at:A.v5610.travel().autoTravel, fade:!!A.state.fadeActive, lumen:A.getStats().save.lumen, mv:A.teleportInfo().autoMoveTarget&&{label:A.teleportInfo().autoMoveTarget.label, mode:A.teleportInfo().autoMoveTarget.mode}};")
        k = (st.get('map'), st.get('zone'), bool(st.get('at')), st.get('fade'))
        if k != last:
            log.append({'t': round(time.time() - t0, 1), 'map': k[0], 'zone': k[1], 'at': k[2], 'fade': k[3], 'lead': st.get('lead'), 'lumen': st.get('lumen')})
            print(' ', log[-1], flush=True); last = k
        if st.get('map') == 'silver_citadel' and not st.get('at') and not st.get('fade'):
            ok = True; break
    out['ok'] = ok; out['log'] = log; out['final'] = J("const A=window.__JIU3D__; return {map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, lead:A.v5610.leader(), lumen:A.getStats().save.lumen, npc:A.v5610.townNpcs().count, errs:(window.__errors||[]).slice(-4)};")
    print('RESULT ok=', ok, json.dumps(out['final'], ensure_ascii=False), flush=True)
    json.dump(out, open(f'{ROOT}/shots_v5_6_10/auto_route_report.json', 'w'), ensure_ascii=False, indent=1)
    b.close()
httpd.shutdown()
