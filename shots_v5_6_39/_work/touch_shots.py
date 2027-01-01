#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 터치 컨텍스트 스크린샷 — 소문 휠 / 물약 휠 (실제 터치로 연 상태)."""
import sys, os, json, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5639-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
ROOT = '/workspace/work/jiu-3d-test-ghpages'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness import sync_playwright, start_server, GL
RAW = ROOT + '/shots_v5_6_39/raw'; PORT = 8977
with sync_playwright() as p:
    httpd = start_server(PORT, ROOT)
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 841, 'height': 673}, device_scale_factor=1, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); pg.set_default_timeout(25000)
    cdp = ctx.new_cdp_session(pg)
    ev = pg.evaluate
    def touch(t, pts): cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': float(x), 'y': float(y)} for x, y in pts]})
    def tap(x, y, hold=50):
        touch('touchStart', [(x, y)]); pg.wait_for_timeout(hold); touch('touchEnd', [])
    def box(sel): return ev("(s)=>{ const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2}; }", sel)
    def shot(name):
        pg.wait_for_timeout(250)
        for i in range(4):
            try: pg.screenshot(path=f'{RAW}/{name}.png', timeout=30000); print('SHOT', name, flush=True); return True
            except Exception as e: print('RETRY', i, str(e)[:60], flush=True); pg.wait_for_timeout(800)
        return False
    try:
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        ev("(n)=>window.__JIU3D__.enterGame(n)", 'touchShots')
        pg.wait_for_timeout(500)
        if ev("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            ev("()=>{ const b=document.getElementById('btnNameStart'); if(b) b.click(); return 1; }")
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(700)
        for _ in range(30):
            st = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'): ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
            if st.get('playing'): break
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(400)
        for _ in range(10):
            if not ev("window.__JIU3D__.trailerInfo().open"): break
            ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.debugNoSpawn(true); A.setAuto(false);}catch(e){} return 1;})()")
        pg.wait_for_timeout(1500)
        # 1) 소문 휠 (터치 탭)
        b1 = box('#btnRumor'); tap(b1['x'], b1['y']); pg.wait_for_timeout(1200)
        print('rumor open', ev("()=>window.__JIU3D__.v5638.rumorWheel().open"), flush=True)
        shot('v5639_touch_rumor_wheel')
        cb = box('#rumorWheel .jw-close'); tap(cb['x'], cb['y']); pg.wait_for_timeout(700)
        print('rumor closed', ev("()=>window.__JIU3D__.v5638.rumorWheel().open"), flush=True)
        # 2) 물약 휠 (롱프레스)
        ev("()=>{ window.__JIU3D__.v5638.setPotLongMs(1200); window.__JIU3D__.v5639.grant({ pots: { red: 20, hi: 10, clear: 10, green: 5 } }); return 1; }")
        b2 = box('#btnPot'); touch('touchStart', [(b2['x'], b2['y'])]); pg.wait_for_timeout(1600); touch('touchEnd', []); pg.wait_for_timeout(1100)
        print('potion open', ev("()=>window.__JIU3D__.v5638.potionWheel().open"), flush=True)
        shot('v5639_touch_potion_wheel')
    except Exception:
        traceback.print_exc()
    finally:
        try: ctx.close(); b.close()
        except Exception: pass
        try: httpd.shutdown()
        except Exception: pass
print('done')
