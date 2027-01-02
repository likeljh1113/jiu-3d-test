import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
srv = start_server(8998)
out={}
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('slp'); ev=s.ev; s.pg.wait_for_timeout(800)
        ev("window.__JIU3D__.v5651.gfx.set('sleep')")
        ev("(()=>{try{window.__JIU3D__.v5651.gfx.set('sleep');}catch(e){} return 1;})()")
        out['saved']=ev("JSON.parse(localStorage.getItem('jiu3d_v5_save')).gfxQual")
        s.pg.reload(wait_until='domcontentloaded')
        s.pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        ev("(n)=>window.__JIU3D__.enterGame(n)", 'slp-re')
        s.pg.wait_for_timeout(500)
        if ev("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): s.pg.click('#btnNameStart')
        s.pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        s.pg.wait_for_timeout(600)
        for _ in range(20):
            if not ev("window.__JIU3D__.trailerInfo().open"): break
            ev("window.__JIU3D__.debugTrailerSkip()"); s.pg.wait_for_timeout(200)
        out['after']=ev("({glMode:(typeof window.__glMode!=='undefined'?window.__glMode:null), choice:window.__JIU3D__.v5651.info().gfxChoice, gfx:window.__JIU3D__.v5651.gfx.runtime(), errors:(window.__errors||[]).length})")
        out['errs']=list(s.errs)[:4]; out['bad']=list(s.bad)[:4]
        json.dump(out, open('t_sleep.py.json','w'), ensure_ascii=False, indent=1); print(json.dumps(out,ensure_ascii=False)[:900])
    finally:
        s.close()
