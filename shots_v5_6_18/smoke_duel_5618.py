#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.18 결투 스모크 — 스킬북 학습 · 듀얼 실제 스킬/MP · 분신/소환수 참전"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_18'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8897
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('duel5618')")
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
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugNoSpawn&&A.debugNoSpawn(true); return 1;})()")
    pg.wait_for_timeout(600)

    # 1) 스킬북 3종 지급 + 세이렌 습득
    print('BOOKS', pg.evaluate("""(()=>{ const A=window.__JIU3D__;
      const out={};
      for (const b of ['book_twin','book_shadow','book_shadow_raise']) { A.v5618GrantBook(b, 1); out[b] = A.v5618BookCount(b); }
      const lr = {}; for (const b of ['book_twin','book_shadow','book_shadow_raise']) lr[b] = A.v5618LearnBook(b);
      return { out, lr, after: ['book_twin','book_shadow','book_shadow_raise'].map(b=>A.v5618BookCount(b)) }; })()"""))
    pg.wait_for_timeout(500)
    v = pg.evaluate("window.__JIU3D__.v5618()")
    print('SLOTS', json.dumps(v['skills']['slots'], ensure_ascii=False))
    print('DEFS', json.dumps(v['skills']['defs'], ensure_ascii=False))

    # 2) 카리나 동료 지급 + 레벨 정렬 → 결투 입장
    kc = pg.evaluate("window.__JIU3D__.v5615.grantHero('karina')")
    print('KARINA', kc)
    pg.evaluate("(id)=>window.__JIU3D__.v5617.duel.setCompLv(id, 1)", kc['id'])
    print('DUEL START', pg.evaluate("(id)=>window.__JIU3D__.debugDuelStart('karina', id, 'friendly')", kc['id']))
    pg.wait_for_timeout(2500)
    d = pg.evaluate("window.__JIU3D__.v5618()")
    print('IN DUEL', d['duel']['active'], d['duel']['phase'], json.dumps(d['duel']['aux'], ensure_ascii=False), json.dumps(d['duel']['auxSummary'], ensure_ascii=False))
    print('UNITS0', json.dumps(d['duel']['units'], ensure_ascii=False))
    pg.evaluate("window.__JIU3D__.debugDuelSkipIntro && window.__JIU3D__.debugDuelSkipIntro()")
    pg.wait_for_timeout(300)
    print('DUMMY', pg.evaluate("[window.__JIU3D__.v5618DuelDummy('a'), window.__JIU3D__.v5618DuelDummy('b')]"))
    pg.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(3)")
    pg.wait_for_timeout(4000)
    d1 = pg.evaluate("window.__JIU3D__.v5618()")
    print('MID phase', d1['duel']['phase'], 'hits', d1['duel']['hits'], json.dumps(d1['duel']['units'], ensure_ascii=False)[:900])
    print('MIDLOG', json.dumps(d1['duel']['log'][-6:], ensure_ascii=False)[:900])
    pg.screenshot(path=f'{RAW}/smoke_duel_mid_1280.png')
    pg.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(1)")
    pg.wait_for_timeout(3000)
    d2 = pg.evaluate("window.__JIU3D__.v5618()")
    print('AFTER 9s phase', d2['duel']['phase'], 'hits', d2['duel']['hits'])
    print('UNITS', json.dumps(d2['duel']['units'], ensure_ascii=False))
    print('AUX', json.dumps(d2['duel']['aux'], ensure_ascii=False))
    print('LOG', json.dumps(d2['duel']['log'][-8:], ensure_ascii=False))
    print('RESULT', json.dumps(d2['duel']['result'], ensure_ascii=False)[:800] if d2['duel']['result'] else None)
    pg.screenshot(path=f'{RAW}/smoke_duel_1280.png')
    vf = pg.evaluate("window.__JIU3D__.v5618().vfx")
    print('VFX', vf)
    print('ERRS', errs[:8])
    print('BAD', bad[:8])
    ctx.close(); b.close()
