#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 흐름 프로브 — 나룻배·포탈·페이드·월드맵·스폰·셰이더·가격 실측"""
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


httpd = TS(('127.0.0.1', 8797), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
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
    J(page, "window.__JIU3D__.enterGame('v568flow')"); page.wait_for_timeout(500)
    if J(page, "document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = J(page, "window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(1200)
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)
    # ── 1. lumen set 500, island → highway via tab click (나룻배 100) ──
    print('set lumen', J(page, "window.__JIU3D__.debugSetLumen(500)"))
    page.click('.map-tab[data-map="highway"]')
    page.wait_for_timeout(120)
    print('fade mid:', J(page, "window.__JIU3D__.debugFadeState()")['active'], J(page, "window.__JIU3D__.debugFadeState()")['opacity'])
    page.screenshot(path=f'{OUT}/flow_fade_black.png')
    J(page, "window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(500)
    v = J(page, "window.__JIU3D__.v568()")
    print('1) after island→highway:', json.dumps({k: v[k] for k in ('map','zone','lumen','boat','fade','leader','errN')}, ensure_ascii=False))
    page.wait_for_timeout(1300)
    page.screenshot(path=f'{OUT}/flow_highway_after_boat.png')
    # ── 2. spawner: noSpawn off, wait spawn ──
    J(page, "(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); A.setAuto(true);})()")
    page.wait_for_timeout(3500)
    v = J(page, "window.__JIU3D__.v568()")
    print('2) enemies:', json.dumps({'n': len(v['enemies']), 'sample': v['enemies'][:8], 'spawner': v['spawner'], 'zone': v['zone']}, ensure_ascii=False)[:900])
    page.screenshot(path=f'{OUT}/flow_highway_battle.png')
    # measure lumen gain 20s
    l0 = J(page, "window.__JIU3D__.v568().lumen"); e0 = J(page, "window.__JIU3D__.v568().enemies.length")
    page.wait_for_timeout(20000)
    v = J(page, "window.__JIU3D__.v568()")
    print('2b) 20s farm: lumen', l0, '->', v['lumen'], 'gain', v['lumen'] - l0, 'enemies', e0, '->', len(v['enemies']))
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugNoSpawnClear && 0;})()")
    page.wait_for_timeout(300)
    # ── 3. P1 highway → island (100 lumen) via debug portal teleport ──
    print('lumen before P1', J(page, "window.__JIU3D__.v568().lumen"))
    print('3) tp to P1:', J(page, "window.__JIU3D__.debugHighwayPortal('to_island')"))
    page.wait_for_timeout(150)
    page.screenshot(path=f'{OUT}/flow_highway_P1.png')
    page.wait_for_timeout(600)
    J(page, "window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(600)
    v = J(page, "window.__JIU3D__.v568()")
    print('3) after P1:', json.dumps({k: v[k] for k in ('map','zone','lumen','boat','fade','leader','errN')}, ensure_ascii=False))
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/flow_island_back.png')
    # ── 4. island → highway again via boat (tab), then insufficient lumen test ──
    J(page, "window.__JIU3D__.debugSetLumen(40)")
    page.wait_for_timeout(100)
    J(page, "window.__JIU3D__.debugHighwayTravel('to_highway')")
    J(page, "window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(500)
    v = J(page, "window.__JIU3D__.v568()")
    print('4) free ride to highway:', json.dumps({k: v[k] for k in ('map','lumen','boat','errN')}, ensure_ascii=False))
    page.wait_for_timeout(1000)
    # P1 with 40 lumen → free emergency return
    J(page, "window.__JIU3D__.debugHighwayPortal('to_island')")
    page.wait_for_timeout(500)
    J(page, "window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(500)
    v = J(page, "window.__JIU3D__.v568()")
    print('4b) free emergency return:', json.dumps({k: v[k] for k in ('map','lumen','boat','errN')}, ensure_ascii=False))
    page.wait_for_timeout(600)
    # ── 5. go to highway, test P2 catacomb ──
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    J(page, "window.__JIU3D__.debugHighwayTravel('to_highway')")
    J(page, "window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(400)
    J(page, "window.__JIU3D__.debugHighwayPortal('to_catacomb')")
    page.wait_for_timeout(500)
    J(page, "window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(400)
    v = J(page, "window.__JIU3D__.v568()")
    print('5) P2 catacomb:', json.dumps({k: v[k] for k in ('map','zone','leader','fade','errN')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/flow_catacomb_from_highway.png')
    # ── 6. back to highway via world map? use debug fade switch; P3 notice ──
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('highway')")
    J(page, "window.__JIU3D__.debugZoneFadeDone()")
    page.wait_for_timeout(400)
    page.wait_for_timeout(1500)
    print('6) tp P3:', J(page, "window.__JIU3D__.debugHighwayPortal('to_citadel')"))
    page.wait_for_timeout(400)
    v = J(page, "window.__JIU3D__.v568()")
    print('6) P3 notice:', json.dumps({k: v[k] for k in ('map','citadel','fadeNow','errN')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/flow_P3_notice.png')
    # ── 7. world map ──
    page.wait_for_timeout(500)
    J(page, "window.__JIU3D__.debugOpenWorldMap()")
    page.wait_for_timeout(400)
    print('7) wm pins:', json.dumps(J(page, "window.__JIU3D__.debugWorldMapPins()"), ensure_ascii=False)[:900])
    page.screenshot(path=f'{OUT}/flow_worldmap_open.png')
    print('7b) select region 10:', json.dumps(J(page, "window.__JIU3D__.debugSelectWorldRegion(10)"), ensure_ascii=False))
    page.wait_for_timeout(300)
    print('7c) pins:', json.dumps(J(page, "window.__JIU3D__.debugWorldMapPins()"), ensure_ascii=False)[:700])
    page.screenshot(path=f'{OUT}/flow_worldmap_highway.png')
    J(page, "window.__JIU3D__.debugCloseWorldMap()")
    # ── 8. alive probe highway ──
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.50,0.67)")
    page.wait_for_timeout(600)
    a = J(page, "window.__JIU3D__.aliveInfo()")
    print('8) alive highway:', json.dumps({k: a[k] for k in ('active','frames','tex','sets','error','map')}, ensure_ascii=False))
    pr = J(page, "window.__JIU3D__.debugAliveProbe([[0.5,0.67],[0.0871,0.8624],[0.06,0.70],[0.32,0.53],[0.30,0.40]], 1.0, 'highway')")
    print('8b) alive probe (plaza, dock, sea, canopy?, grass?):', pr)
    page.screenshot(path=f'{OUT}/flow_highway_plaza.png')
    # ── 9. X-ray / mask scan ──
    print('9) maskInfo:', J(page, "JSON.stringify(window.__JIU3D__.maskInfo())"))
    print('9b) maskAtUV dock:', J(page, "JSON.stringify(window.__JIU3D__.maskAtUV(0.05,0.80))"), 'road:', J(page, "JSON.stringify(window.__JIU3D__.maskAtUV(0.507,0.669))"))
    print('9c) maskOverlapScan:', J(page, "JSON.stringify(window.__JIU3D__.maskOverlapScan())"))
    print('ERRS', errs[:6], 'BAD', bad[:6])
    b.close()
httpd.shutdown()
