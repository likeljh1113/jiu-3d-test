#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 흐름 프로브 2 — 월드맵 구역·주문서 워프·포탈/셰이더 프로브·X-ray·5분치 루멘 실측"""
import functools, http.server, threading, os, json, sys, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_8/raw'; os.makedirs(OUT, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8801), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
W, H = 1280, 720
errs = []; bad = []
def J(page, expr): return page.evaluate(expr)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:500]))
    page.on('console', lambda m: errs.append('CONSOLE ' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    J(page, "window.__JIU3D__.enterGame('v568flow2')"); page.wait_for_timeout(500)
    if J(page, "document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = J(page, "window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(1200)
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)

    # ── A. 월드맵 핀 10 선택 → 구역 패널 ──
    J(page, "window.__JIU3D__.debugOpenWorldMap()"); page.wait_for_timeout(300)
    J(page, "window.__JIU3D__.debugSelectWorldRegion(10)"); page.wait_for_timeout(400)
    wm = J(page, "window.__JIU3D__.debugWorldMapPins()")
    print('A) wm zonePanel:', json.dumps(wm['zonePanel'], ensure_ascii=False), '| foot:', wm['foot'])
    page.screenshot(path=f'{OUT}/flow2_worldmap_zone.png')
    # 핀 10 정보
    print('A2) pin10:', json.dumps([p for p in wm['pins'] if p['region'] == '10'], ensure_ascii=False)[:400])
    J(page, "window.__JIU3D__.debugCloseWorldMap()")

    # ── B. 주문서 워프: 섬 → 관문길 (1장) ──
    print('B) set lumen/scroll:', J(page, "window.__JIU3D__.debugSetLumen(1000)"), J(page, "window.__JIU3D__.debugGiveTeleScroll(1)"))
    r = J(page, "JSON.stringify(window.__JIU3D__.worldMapGoZone('hw_plaza'))")
    print('B1) goZone result:', r)
    page.wait_for_timeout(1700)
    v = J(page, "window.__JIU3D__.v568()")
    print('B2) after scroll warp:', json.dumps({k: v[k] for k in ('map','zone','lumen','scrolls','leader','teleport','errN')}, ensure_ascii=False)[:900])
    page.screenshot(path=f'{OUT}/flow2_scroll_highway.png')
    page.wait_for_timeout(600)

    # ── C. 같은 지역 A* 자동 이동 (관문길 → hw_bridge) ──
    r = J(page, "JSON.stringify(window.__JIU3D__.worldMapGoZone('hw_bridge'))")
    print('C) same-region auto:', r, '| manualDest:', J(page, "JSON.stringify(window.__JIU3D__.teleportInfo().manualDest)"), 'scrolls', J(page, "window.__JIU3D__.v568().scrolls"))
    page.wait_for_timeout(400)

    # ── D. alive probe (관문길 vs 섬) ──
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.50,0.67)"); page.wait_for_timeout(500)
    a = J(page, "window.__JIU3D__.aliveInfo()")
    pts = [[0.0134, 0.8413], [0.3438, 0.8624], [0.5893, 0.7884], [0.8557, 0.7725]]
    p1 = J(page, f"window.__JIU3D__.debugAliveProbe({json.dumps(pts)}, 0.5, 'highway')")
    p2 = J(page, f"window.__JIU3D__.debugAliveProbe({json.dumps(pts)}, 1.3, 'highway')")
    print('D) alive highway active/frames:', a['active'], a['frames'], 'tex', a['tex'], 'probe t0.5:', p1, 't1.3:', p2)
    ip = J(page, f"window.__JIU3D__.debugAliveProbe([[0.562,0.956],[0.561,0.036]], 0.5, 'island')")
    print('D2) island baseline probe:', ip)

    # ── E. X-ray / 그늘: shade 높은 좌표로 이동 ──
    print('E) move to shade:', J(page, "JSON.stringify(window.__JIU3D__.debugMoveLeaderTo(0.6302,0.7646))"))
    page.wait_for_timeout(700)
    xr = J(page, "(()=>{const A=window.__JIU3D__; const u=A.state; return {occl: A.unitOccl ? A.unitOccl() : null};})()")
    x1 = J(page, "window.__JIU3D__.maskAtUV(0.6302,0.7646)")
    print('E2) shade mask at spot:', x1, 'occl info via mask:', J(page, "JSON.stringify(window.__JIU3D__.maskAtUV(0.6302,0.7646))"))
    page.screenshot(path=f'{OUT}/flow2_highway_shade.png')
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.5067,0.6693)"); page.wait_for_timeout(400)

    # ── F. 5분치 루멘 실측: Lv.12 카리나, hw_plaza 자동사냥 60초 ──
    print('F) set level:', J(page, "window.__JIU3D__.debugSetLevel(12)"))
    page.wait_for_timeout(300)
    J(page, "(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); A.setAuto(true);})()")
    page.wait_for_timeout(4000)
    l0 = J(page, "window.__JIU3D__.v568().lumen"); t0 = time.time()
    page.wait_for_timeout(60000)
    v = J(page, "window.__JIU3D__.v568()")
    dt = time.time() - t0
    print('F2) farm %.1fs: lumen %s -> %s gain %s (per 5min ~ %.0f) lv %s zone %s enemies %d errN %d' % (dt, l0, v['lumen'], v['lumen'] - l0, (v['lumen'] - l0) / dt * 300, J(page, "window.__JIU3D__.compInfo ? window.__JIU3D__.compInfo('karina').lv : null"), v['zone'], len(v['enemies']), v['errN']))
    print('F3) enemies sample:', json.dumps(v['enemies'][:10], ensure_ascii=False))
    page.screenshot(path=f'{OUT}/flow2_highway_farm.png')
    print('ERRS', errs[:6], 'BAD', bad[:6])
    b.close()
httpd.shutdown()
