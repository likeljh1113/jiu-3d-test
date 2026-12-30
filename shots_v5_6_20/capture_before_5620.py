#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.20 BEFORE 캡처 — 패치 전(v5.6.19) index.html 에서 2673·2675 피드백 3항목의 BEFORE 화면을 그대로 캡처.
   · 카리나 리더 세이브 시드 + 성향 '수호자'(guardian) · Lv.24
   · BEFORE 이름표([태초의] 카리나 Lv.24) · BEFORE 장비 휠 중앙(백플레이트 없음) · BEFORE 패시브 줄(28px PNG + 20px ◇ 2개)
"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_20/raw'; os.makedirs(OUT, exist_ok=True)
PORT = 8933
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

def boot(pg, tag):
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); }catch(e){} return 1;})()")
    pg.wait_for_timeout(250)

def new_page(p, w=1280, h=720, seed=None):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
    if seed is not None:
        ctx.add_init_script("try{ if(!localStorage.getItem('jiu3d_v5_save')) localStorage.setItem('jiu3d_v5_save', %s); }catch(e){}" % json.dumps(json.dumps(seed, ensure_ascii=False)))
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    return b, ctx, pg

def prep(pg, tag):
    """카리나 리더 + 성향 수호자 + Lv.24 로 2673/2675 재현 상태 구성"""
    boot(pg, tag)
    pg.evaluate("window.__JIU3D__.debugSetTrait('karina', 'guardian')")
    pg.evaluate("window.__JIU3D__.debugSetLevel(24, 'karina')")
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugClearFloaters&&A.debugClearFloaters(); A.debugFxClear&&A.debugFxClear();}catch(e){} return 1;})()")

with sync_playwright() as p:
    # 1) 카리나 리더 세이브 시드 만들기
    b, ctx, pg = new_page(p, 1280, 720)
    boot(pg, 'before_seed')
    saved = pg.evaluate("localStorage.getItem('jiu3d_v5_save')")
    ctx.close(); b.close()
    j = json.loads(saved)
    l = next(c for c in j['owned'] if c and c.get('id') == 'karina')
    l['key'] = 'karina'; l['name'] = '카리나'; l['sex'] = 'f'; l['cm'] = 171; l['title'] = None; l['named'] = False

    # 2) 1280×720 BEFORE
    b, ctx, pg = new_page(p, 1280, 720, seed=j)
    prep(pg, 'before_1280')
    # 이름표가 뜰 때까지 대기
    for _ in range(30):
        info = pg.evaluate("(()=>{const p=document.querySelector('#plates .plate.ally'); if(!p) return null; return {t:p.querySelector('.pl-top')?p.querySelector('.pl-top').textContent:'', op:getComputedStyle(p).opacity};})()")
        if info and info['t'] and info['op'] != '0': break
        pg.wait_for_timeout(250)
    pg.screenshot(path=f'{OUT}/before_1280_field.png')
    # 미니 상태창 단독 크롭 (패시브 줄)
    try:
        el = pg.query_selector('#miniStatus')
        if el:
            box = el.bounding_box()
            pg.screenshot(path=f'{OUT}/before_1280_hud.png', clip={'x': max(0, box['x'] - 4), 'y': max(0, box['y'] - 4), 'width': box['width'] + 8, 'height': box['height'] + 8})
    except Exception as e:
        print('hud clip err', e)
    # 장비 휠
    pg.evaluate("window.__JIU3D__.debugOpenWheel()")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f'{OUT}/before_1280_wheel.png')
    try:
        el = pg.query_selector('#gwCenter')
        if el:
            box = el.bounding_box()
            pg.screenshot(path=f'{OUT}/before_1280_wheel_center.png', clip={'x': max(0, box['x'] - 60), 'y': max(0, box['y'] - 40), 'width': box['width'] + 120, 'height': box['height'] + 80})
    except Exception as e:
        print('center clip err', e)
    pg.evaluate("window.__JIU3D__.debugCloseAll()")
    ctx.close(); b.close()

    # 3) 900×432 (폴드8 접은 가로 · max-height:480 미디어쿼리) BEFORE
    b, ctx, pg = new_page(p, 900, 432, seed=j)
    prep(pg, 'before_900')
    for _ in range(30):
        info = pg.evaluate("(()=>{const p=document.querySelector('#plates .plate.ally'); if(!p) return null; return {t:p.querySelector('.pl-top')?p.querySelector('.pl-top').textContent:'', op:getComputedStyle(p).opacity};})()")
        if info and info['t'] and info['op'] != '0': break
        pg.wait_for_timeout(250)
    pg.screenshot(path=f'{OUT}/before_900x432_field.png')
    el = pg.query_selector('#miniStatus')
    if el:
        box = el.bounding_box()
        pg.screenshot(path=f'{OUT}/before_900x432_hud.png', clip={'x': max(0, box['x'] - 4), 'y': max(0, box['y'] - 4), 'width': box['width'] + 8, 'height': box['height'] + 8})
    pg.evaluate("window.__JIU3D__.debugOpenWheel()")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f'{OUT}/before_900x432_wheel.png')
    el = pg.query_selector('#gwCenter')
    if el:
        box = el.bounding_box()
        pg.screenshot(path=f'{OUT}/before_900x432_wheel_center.png', clip={'x': max(0, box['x'] - 60), 'y': max(0, box['y'] - 40), 'width': box['width'] + 120, 'height': box['height'] + 80})
    ctx.close(); b.close()
    print('BEFORE DONE')
