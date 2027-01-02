import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5649 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(W, 'raw'); os.makedirs(RAW, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'after'
BEFORE_TMP = os.path.join(ROOT, 'index_v5648_before_tmp.html')
res = {'mode': MODE, 'shots': {}}
srv = start_server(8997)
if MODE == 'before':
    shutil.copyfile(os.path.join(W, 'index_v5648_BEFORE.html'), BEFORE_TMP)
try:
    with sync_playwright() as pw:
        s = Session(pw, port=8997, viewport=(1280,720), dsf=1)
        try:
            pg = s.pg
            url = 'http://127.0.0.1:8997/' + ('index_v5648_before_tmp.html' if MODE == 'before' else 'index.html')
            pg.goto(url, wait_until='domcontentloaded')
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'v5649aura' + MODE)
            pg.wait_for_timeout(500)
            if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
                pg.click('#btnNameStart')
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pg.wait_for_timeout(900)
            for _ in range(30):
                st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
                if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
                if st.get('playing'): break
                pg.wait_for_timeout(150)
            pg.wait_for_timeout(500)
            for _ in range(10):
                if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
                pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
            pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            pg.wait_for_timeout(300)
            ap = pg.evaluate("(()=>{try{return window.__JIU3D__.v5647.leader.applySea();}catch(e){return {err:String(e)};}})()")
            pg.wait_for_timeout(2600)
            au = pg.evaluate("window.__JIU3D__.v5646.aura()")
            shot = os.path.join(RAW, 'aura_%s_island.png' % MODE); pg.screenshot(path=shot); res['shots']['island'] = shot; res['aura_island'] = au
            # 어두운 예배당 = ②-1 catacomb
            pg.evaluate("window.__JIU3D__.switchMap('catacomb')"); pg.wait_for_timeout(3200)
            try: pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
            except Exception: pass
            if MODE == 'after':
                try: pg.evaluate("window.__JIU3D__.v5649.freeze(null,null,0)")
                except Exception: pass
            pg.wait_for_timeout(2500)
            au2 = pg.evaluate("window.__JIU3D__.v5646.aura()")
            shot2 = os.path.join(RAW, 'aura_%s_catacomb.png' % MODE); pg.screenshot(path=shot2); res['shots']['catacomb'] = shot2; res['aura_catacomb'] = au2
            res['errs'] = s.errs[:5]; res['bad'] = s.bad[:5]
            print(MODE, 'island aura', json.dumps({k: au.get(k) for k in ('active','visible','mesh','textureLoaded','texSrc','opacity','radiusM','innerM','planeSideM','scale')}, ensure_ascii=False))
            print(MODE, 'catacomb aura', json.dumps({k: au2.get(k) for k in ('active','visible','mesh','textureLoaded','texSrc','opacity','radiusM','innerM','planeSideM','scale')}, ensure_ascii=False))
            print('errs', res['errs']); print('bad', res['bad'])
        finally:
            s.close()
finally:
    if MODE == 'before' and os.path.exists(BEFORE_TMP):
        os.remove(BEFORE_TMP)
json.dump(res, open(os.path.join(W, 'aura_%s.json' % MODE), 'w'), ensure_ascii=False, indent=1)
