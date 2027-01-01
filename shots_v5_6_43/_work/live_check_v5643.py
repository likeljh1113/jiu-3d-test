#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 라이브 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_43/raw'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/index.html'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
RES = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
fails = []


def chk(n, c, d=None):
    RES['checks'][n] = {'pass': bool(c), 'detail': d}
    if not c: fails.append(n)
    print(('PASS ' if c else 'FAIL ') + n + ('' if d is None else ' :: ' + str(d)[:240]))


errs, bad = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    try:
        pg.goto(LIVE, wait_until='domcontentloaded')
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'v5643live')
        pg.wait_for_timeout(500)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(1200)
        for _ in range(30):
            st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
            if st.get('playing'): break
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(600)
        RES['title'] = pg.title()
        RES['badge'] = pg.evaluate("()=>{const e=document.querySelector('.hud-badge'); return e?e.textContent.trim():null;}")
        chk('LIVE title v5.6.43', str(RES['title']).startswith('《JIU ONLINE》 3D · v5.6.43'), RES['title'])
        chk('LIVE badge v5.6.43', RES['badge'] == '3D · v5.6.43', RES['badge'])
        cat = pg.evaluate("()=>window.__JIU3D__.v5631.catalog().map(s=>s.id)")
        new_ids = ['whirl_slash', 'shadow_step', 'new_piercing_arrow', 'magic_lightning_bolt', 'magic_flurry_thrust', 'cobalt_wave', 'phantom_tri_slash', 'twin_comet_volley', 'frost_ring_nova', 'gale_lance']
        chk('LIVE 신규 스킬 10종', all(i in cat for i in new_ids), [i for i in new_ids if i not in cat])
        pg.screenshot(path=OUT + '/live_island.png')
        pg.evaluate("()=>window.__JIU3D__.switchMap('bridge')")
        pg.wait_for_timeout(4000)
        br = pg.evaluate("""()=>{ const A=window.__JIU3D__; const p=(u,v)=>A.v5621MaskProbe(u,v);
          return {plaza:p(0.46,0.56), tower:p(0.5315,0.513), sea:p(0.5,0.2), rim:p(0.5,0.24), deck:p(0.12,0.86), env:(typeof JIU_ENV_ALIVE!=='undefined')?JIU_ENV_ALIVE.info():null}; }""")
        RES['bridge'] = {k: (v if k != 'env' else {kk: v.get(kk) for kk in ('cur', 'ready', 'err', 'shown')}) for k, v in br.items()}
        chk('LIVE bridge 광장 walk=1', br['plaza']['walk'] == 1, br['plaza'])
        chk('LIVE bridge 등대탑·바다·북난간 walk=0', br['tower']['walk'] == 0 and br['sea']['walk'] == 0 and br['rim']['walk'] == 0, {'t': br['tower']['walk'], 's': br['sea']['walk'], 'r': br['rim']['walk']})
        chk('LIVE bridge 상판 walk=1', br['deck']['walk'] == 1, br['deck'])
        chk('LIVE env_alive bridge ready', bool(br['env'] and br['env'].get('ready')), br['env'] and {k: br['env'].get(k) for k in ('cur', 'ready', 'err')})
        pg.screenshot(path=OUT + '/live_bridge.png')
        # 검성 스킬북 라이브 확인
        sk = pg.evaluate("""()=>{ const A=window.__JIU3D__, v=A.v5631; const c=v.canLearn('karina','cleave');
          const before=v.bookCount('book_s_cleave'); const r=v.learn('karina','book_s_cleave'); const after=v.bookCount('book_s_cleave');
          return {can:c, before, r, after, learned:v.learnedOf('karina').learned}; }""")
        RES['skillbook'] = sk
        chk('LIVE 검성 기사 스킬북 습득·1권 차감', bool(sk['r'] and sk['r'].get('ok')) and sk['after'] == sk['before'] - 1 and 'cleave' in sk['learned'], sk)
    except Exception as e:
        RES['exception'] = repr(e)[:400]
        print('EXC', repr(e)[:300])
    finally:
        RES['console_errors'] = errs[:20]
        RES['bad'] = bad[:20]
        try: b.close()
        except Exception: pass
RES['fails'] = fails
json.dump(RES, open(HERE + '/live_check_v5643.json', 'w'), ensure_ascii=False, indent=1)
print('LIVE FAILS', fails, '| console', len(RES['console_errors']), RES['console_errors'][:3], '| http>=400', RES['bad'][:3])
