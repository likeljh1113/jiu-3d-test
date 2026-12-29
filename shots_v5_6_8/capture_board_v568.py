#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 검수 보드용 캡처 — 관문길 전투 · P2 성문 · P3 안내 · 0.4초 페이드 중간 · 900×432 커버 전투"""
import functools, http.server, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'; OUT = f'{ROOT}/shots_v5_6_8'; RAW = f'{OUT}/raw'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8820), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
def J(page, expr): return page.evaluate(expr)
def last_started(page):
    return page.evaluate("(()=>{const f=window.__JIU3D__.debugFadeState().last; return f? f.startedAt : 0;})()")
def fade_after(page, prev, timeout=20000):
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return !f.active && f.last && f.last.done && f.last.startedAt !== prev; }", arg=prev, timeout=timeout)
    return page.evaluate("window.__JIU3D__.debugFadeState().last")
def boot(page, name):
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    J(page, f"window.__JIU3D__.enterGame('{name}')"); page.wait_for_timeout(400)
    if J(page, "document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = J(page, "window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(800)
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)

with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    # ── 1280×720 ──
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    boot(page, 'v568board')
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    # 1) 관문길 전투: 원형 광장으로 이동 후 스폰
    prev = last_started(page)
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('highway')")
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.last && f.last.startedAt !== prev; }", arg=prev, timeout=4000)
    fade_after(page, prev); page.wait_for_timeout(900)
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.5067, 0.6693)"); page.wait_for_timeout(500)
    J(page, "window.__JIU3D__.debugNoSpawn(false)")
    page.wait_for_timeout(4500)
    J(page, "window.__JIU3D__.debugSpawnAtOffset('hobgoblin', 1.0, 0.35); window.__JIU3D__.debugSpawnAtOffset('orc', -1.1, 0.45); window.__JIU3D__.debugSpawnAtOffset('flame_kobalt', 0.5, -0.8);")
    J(page, "window.__JIU3D__.setAuto(true)")
    page.wait_for_timeout(2600)
    page.screenshot(path=f'{RAW}/board_battle_1280.png')
    J(page, "(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(250)
    # 2) P2 성문 앞
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.492, 0.315)"); page.wait_for_timeout(900)
    page.screenshot(path=f'{RAW}/board_p2_gate_1280.png')
    # 3) P3 성채 출구 + 안내 토스트
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.915, 0.522)"); page.wait_for_timeout(700)
    J(page, "window.__JIU3D__.debugHighwayTravel('to_citadel')")
    try:
        page.wait_for_function("()=>{const b=document.getElementById('banner'); return b && b.classList.contains('show') && /백은의 성채/.test(b.textContent||'');}", timeout=20000)
    except Exception as ex:
        print('banner wait fail', ex)
    page.screenshot(path=f'{RAW}/board_p3_exit_1280.png')
    # 4) 0.4초 페이드 중간(암전 진행 중): 섬으로 간 뒤 나룻배 출항 페이드 시작 180ms 시점
    prev = last_started(page)
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('island')")
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.last && f.last.startedAt !== prev; }", arg=prev, timeout=4000)
    fade_after(page, prev); page.wait_for_timeout(700)
    prev = last_started(page)
    J(page, "window.__JIU3D__.debugHighwayTravel('to_highway')")
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev, timeout=4000)
    page.wait_for_timeout(150)
    page.screenshot(path=f'{RAW}/board_fade_mid_1280.png')
    fr = fade_after(page, prev)
    print('fade log', fr.get('log')[:6], '...', fr.get('log')[-4:])
    # 5) 월드맵 관문길
    page.wait_for_timeout(900)
    J(page, "window.__JIU3D__.debugOpenWorldMap()"); page.wait_for_timeout(220)
    J(page, "window.__JIU3D__.debugSelectWorldRegion(10)"); page.wait_for_timeout(320)
    page.screenshot(path=f'{RAW}/board_worldmap_1280.png')
    J(page, "window.__JIU3D__.debugCloseWorldMap()")
    ctx.close()

    # ── 900×432 ──
    ctx = b.new_context(viewport={'width': 900, 'height': 432}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    boot(page, 'v568board900')
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    prev = last_started(page)
    page.click('.map-tab[data-map="highway"]')
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev, timeout=4000)
    fade_after(page, prev); page.wait_for_timeout(900)
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.5067, 0.6693)"); page.wait_for_timeout(500)
    J(page, "window.__JIU3D__.debugNoSpawn(false)")
    page.wait_for_timeout(4200)
    J(page, "window.__JIU3D__.debugSpawnAtOffset('hobgoblin', 0.95, 0.32); window.__JIU3D__.debugSpawnAtOffset('orc', -1.0, 0.42);")
    J(page, "window.__JIU3D__.setAuto(true)")
    page.wait_for_timeout(2400)
    page.screenshot(path=f'{RAW}/board_900_battle.png')
    ctx.close()
    b.close()
httpd.shutdown()
print('CAPTURE DONE')
