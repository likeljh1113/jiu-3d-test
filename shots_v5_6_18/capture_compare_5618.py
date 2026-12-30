#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.18 — BEFORE(v5.6.17) vs AFTER(v5.6.18) 캡처: ① 세이렌 3D 정면·측면 큰 확대 (롤백 검증) ② 밝은 낮 부두 스킬 VFX 비교"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

NEW_ROOT = '/workspace/work/jiu-3d-test-ghpages'
OLD_ROOT = '/workspace/work/jiu-3d-tmp-v5617'
RAW = f'{NEW_ROOT}/shots_v5_6_18/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

def serve(root, port):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    class TS(http.server.ThreadingHTTPServer):
        allow_reuse_address = True; daemon_threads = True
    h = TS(('127.0.0.1', port), functools.partial(Q, directory=root))
    threading.Thread(target=h.serve_forever, daemon=True).start()
    return h

def boot(p, port, tag, dpr=1):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=dpr)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto(f'http://127.0.0.1:{port}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('cmp5618%s')" % tag)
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
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.debugCloseAll&&A.debugCloseAll()}catch(e){}; return 1;})()")
    pg.wait_for_timeout(1400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.closeSheet&&A.closeSheet()}catch(e){}; return 1;})()")
    pg.wait_for_timeout(400)
    return b, ctx, pg, errs

def capture(p, root, port, tag, is_new):
    serve(root, port)
    out = {}
    # ── ① 세이렌 갤러리 정면·측면 (dpr 2 → 1280px 확대 컷) ──
    b, ctx, pg, errs = boot(p, port, tag + 'g', dpr=2)
    pg.evaluate("window.__JIU3D__.debugNoSpawn && window.__JIU3D__.debugNoSpawn(true)")
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.closeSheet&&A.closeSheet()}catch(e){}; return 1;})()")
    pg.evaluate("window.__JIU3D__.setGalleryChar('seiren')")
    pg.wait_for_timeout(2600)
    for z in (1.45, 1.35):
        try: pg.evaluate("(z)=>window.__JIU3D__.setGalZoom(z)", z); break
        except Exception: pass
    pg.wait_for_timeout(400)
    for name, yaw in [('front', 0), ('side', 90), ('side2', 35), ('back', 180)]:
        pg.evaluate("(y)=>window.__JIU3D__.setUnitYaw(y)", yaw)
        pg.wait_for_timeout(700)
        # dpr=2 뷰포트 1280×720 → CSS 좌표 clip 640×660 = 실제 1280×1320 px 확대 컷
        pg.screenshot(path=f'{RAW}/seiren_{tag}_{name}.png', clip={'x': 320, 'y': 20, 'width': 640, 'height': 660})
    try: out['grip'] = pg.evaluate("(()=>{ const A=window.__JIU3D__; let rr=null; try{ rr=A.debugSeirenDagger&&A.debugSeirenDagger(); }catch(e){} return rr; })()")
    except Exception as e: out['grip'] = str(e)
    out['errs_g'] = errs[:4]
    ctx.close(); b.close()

    # ── ② 밝은 낮 부두(pier) 스킬 VFX 비교 ──
    b, ctx, pg, errs = boot(p, port, tag + 'v', dpr=1)
    pg.evaluate("window.__JIU3D__.debugTeleportZone('pier')")
    pg.wait_for_timeout(1300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; return 1;})()")
    pg.wait_for_timeout(300)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    pg.wait_for_timeout(500)
    if is_new:
        pg.evaluate("(()=>{ const A=window.__JIU3D__; A.v5618GrantBook('book_twin',1); A.v5618LearnBook('book_twin'); return 1; })()")
        pg.wait_for_timeout(400)
    for trial in range(3):
        pg.evaluate("(()=>{ const A=window.__JIU3D__; A.debugKillAll(); A.debugClearFloaters&&A.debugClearFloaters(); const s=A.debugSpawnAtOffset('kobalt', 1.1, 0); return s || null; })()")
        pg.wait_for_timeout(350)
        if is_new:
            r = pg.evaluate("window.__JIU3D__.v5618ForceHeroSkill('karina', 'seiren_flurry')")
        else:
            r = pg.evaluate("window.__JIU3D__.debugForceSkill('karina')")
        got = []
        for _ in range(70):
            got = pg.evaluate("Array.from(document.querySelectorAll('.floater.skillname')).map(e=>e.textContent)")
            if any('그림자 난무' in x or '난무' in x for x in got): break
            pg.wait_for_timeout(40)
        if any('난무' in x for x in got):
            pg.screenshot(path=f'{RAW}/vfx_{tag}_1280.png')
            pg.wait_for_timeout(120)
            pg.screenshot(path=f'{RAW}/vfx_{tag}_b_1280.png')
            if is_new:
                out['vfx_info'] = pg.evaluate("window.__JIU3D__.v5618().vfx")
            out['cast'] = r; out['floaters'] = got
            break
        pg.wait_for_timeout(1200)
    out['errs_v'] = errs[:4]
    ctx.close(); b.close()
    return out

with sync_playwright() as p:
    o = capture(p, OLD_ROOT, 8941, 'before', False)
    n = capture(p, NEW_ROOT, 8942, 'after', True)
print('BEFORE', json.dumps(o, ensure_ascii=False)[:600])
print('AFTER', json.dumps(n, ensure_ascii=False)[:600])
