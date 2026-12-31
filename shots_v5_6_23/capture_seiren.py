#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.23 — 세이렌 맨손 + 독립 쌍단검 역수(reverse-grip) 인게임 갤러리 캡처
   · 정면·우측·후면·좌측 풀샷 (galZoom 1.25) + 확대 4방향 (galZoom 1.85, 2x DPR)
   · 양손(LeftHand/RightHand) 초근접 크롭 · 이동/공격 포즈 프리즈(A.debugMotionFreeze)
"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_23/raw'
os.makedirs(OUT, exist_ok=True)
PORT = 8957
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle_error(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=2)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('v5623cap')")
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(600)
    try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(30):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(200); continue
        if st.get('playing'): break
        pg.wait_for_timeout(120)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn&&A.debugNoSpawn(true); A.debugCloseAll&&A.debugCloseAll(); try{A.cmdClose&&A.cmdClose()}catch(e){} return 1;})()")
    # 검수용 HUD 숨김 스타일 (실제 화면 아님)
    pg.evaluate("(()=>{ const st=document.createElement('style'); st.id='__capStyle'; st.textContent='.hud,.tr,.dock,#miniStatus,#miniStatusComp,#appealBar,#banner,#plates,#tags,#speechLayer,#toastWrap,.gallery-row,.gallery-card,.gal-row,.gal-card{display:none!important}'; document.head.appendChild(st); })()")
    pg.evaluate("window.__JIU3D__.setGalleryChar('seiren')")
    pg.wait_for_function("() => window.__JIU3D__.state.loaded.seiren === true && window.__JIU3D__.state.galleryChar === 'seiren'", timeout=60000)
    pg.wait_for_timeout(1200)
    try:
        pg.wait_for_function("() => { const h = window.__JIU3D__.closeupHDInfo && window.__JIU3D__.closeupHDInfo(); return h && h.loadedKeys && h.loadedKeys.indexOf('seiren') >= 0; }", timeout=15000)
    except Exception as e:
        print('HD wait skip', str(e)[:80])
    pg.wait_for_timeout(500)

    def shot(name, clip=None):
        pg.screenshot(path=f'{OUT}/{name}.png', clip=clip)

    # 1) 풀샷 4방향 (galZoom 1.25)
    pg.evaluate("window.__JIU3D__.setGalZoom(1.25)")
    for nm, yaw in [('front', 0), ('sideR', -90), ('back', 180), ('sideL', 90)]:
        pg.evaluate("(y)=>window.__JIU3D__.setUnitYaw(y)", yaw)
        pg.wait_for_timeout(420)
        shot(f'seiren_after_full_{nm}', {'x': 320, 'y': 10, 'width': 640, 'height': 700})

    # 2) 확대 4방향 (galZoom 0.60 = 최대 확대 · dist = d*galZoom) — 1280x720 @2x
    pg.evaluate("window.__JIU3D__.setGalZoom(0.60)")
    for nm, yaw in [('front', 0), ('sideR', -90), ('back', 180), ('sideL', 90)]:
        pg.evaluate("(y)=>window.__JIU3D__.setUnitYaw(y)", yaw)
        pg.wait_for_timeout(420)
        shot(f'seiren_after_zoom_{nm}')
        scr = pg.evaluate("window.__JIU3D__.galleryScreen()")
        print('scr', nm, scr)

    # 3) 양손 초근접 크롭 (최대 확대 화면에서 — galleryScreen 으로 손 위치 환산, 2x DPR)
    pg.evaluate("window.__JIU3D__.setGalZoom(0.60)")
    for nm, yaw in [('front', 0), ('sideR', -90), ('back', 180), ('sideL', 90)]:
        pg.evaluate("(y)=>window.__JIU3D__.setUnitYaw(y)", yaw)
        pg.wait_for_timeout(420)
        ss = pg.screenshot()
        import io
        im = Image.open(io.BytesIO(ss))
        W, H = im.size  # 2560 x 1440 (2x)
        scr = pg.evaluate("window.__JIU3D__.galleryScreen()")
        fx, fy = scr['feet']; hx, hy = scr['head']; hw = scr['halfWpx']
        # 손(모델 y≈0.52) 화면 y: feet→head 선형
        hy_px = fy - (0.52 / 0.981) * (fy - hy)
        for side, sx in [('R', scr['mid'][0] - hw * 0.78), ('L', scr['mid'][0] + hw * 0.78)]:
            if nm in ('sideR', 'sideL'):
                sx = scr['mid'][0] + (hw * 0.30 if nm == 'sideR' else -hw * 0.30)
            cx = int(sx * 2); cy = int(hy_px * 2)
            box = (max(0, cx - 260), max(0, cy - 260), min(W, cx + 260), min(H, cy + 260))
            im.crop(box).save(f'{OUT}/seiren_after_hand{side}_{nm}.png')

    # 4) 포즈 프리즈 (이동·공격) — galZoom 1.25
    pg.evaluate("window.__JIU3D__.setGalZoom(1.25)")
    pg.evaluate("window.__JIU3D__.setUnitYaw(0)")
    specs = [
        ('move_front', {'moving': True, 'phase': 2.07, 'ws': 1, 'run': 1}),
        ('move_sideR', {'moving': True, 'phase': 2.07, 'ws': 1, 'run': 1}),
        ('atk0_front', {'moving': False, 'attack': True, 'p': 0.46, 'cb': 0, 'dir': 1}),
        ('atk1_front', {'moving': False, 'attack': True, 'p': 0.46, 'cb': 1, 'dir': 1}),
        ('atk2_front', {'moving': False, 'attack': True, 'p': 0.46, 'cb': 2, 'dir': 1}),
        ('atk2_sideR', {'moving': False, 'attack': True, 'p': 0.46, 'cb': 2, 'dir': 1}),
    ]
    for nm, spec in specs:
        pg.evaluate("(y)=>window.__JIU3D__.setUnitYaw(y)", -90 if 'sideR' in nm else 0)
        pg.evaluate("(s)=>window.__JIU3D__.debugMotionFreeze(s)", spec)
        pg.wait_for_timeout(450)
        shot(f'seiren_after_{nm}', {'x': 320, 'y': 10, 'width': 640, 'height': 700})
    pg.evaluate("window.__JIU3D__.debugMotionUnfreeze()")

    v = pg.evaluate("window.__JIU3D__.v5623()")
    json.dump(v, open(f'{ROOT}/shots_v5_6_23/_work/seiren_v5623_state.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('seiren.clothFixed', v['seiren']['clothFixed'], 'clothReassigned', v['seiren']['clothReassigned'], 'daggerRigid', v['seiren']['daggerRigid'])
    print('ERRS', errs[:5]); print('BAD', bad[:5])
    b.close()
httpd.shutdown()
