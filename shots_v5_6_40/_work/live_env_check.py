import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright
URL='https://likeljh1113.github.io/jiu-3d-test/'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(URL, wait_until='domcontentloaded', timeout=90000)
    pg.wait_for_function("window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true", timeout=120000)
    pg.wait_for_timeout(1500)
    pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1 }")
    pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')"); pg.wait_for_timeout(9000)
    w=pg.evaluate("()=>{ const E=window.JIU_ENV_ALIVE; const i=E.info(); return {cur:i.cur, ready:i.ready, lite:i.lite, frames:i.frames||null, winter:(E.winterInfo?E.winterInfo():null)} }")
    print('ENV', json.dumps(w, ensure_ascii=False)[:500])
    print('VIEW', pg.evaluate("()=>({view: window.__JIU3D__.state.view, playing: window.__JIU3D__.state.playing, openingDone: window.__JIU3D__.state.openingDone, map: window.__JIU3D__.state.map})"))
    pg.evaluate("()=>{ try{ window.__JIU3D__.enterGame(); }catch(e){} return 1 }"); pg.wait_for_timeout(2500)
    print('AFTER_ENTER', pg.evaluate("()=>{ const E=window.JIU_ENV_ALIVE; const i=E.info(); return {view: window.__JIU3D__.state.view, playing: window.__JIU3D__.state.playing, cur:i.cur, ready:i.ready} }"))
    pg.evaluate("()=>{ window.__JIU3D__.v5639.teleportUV(0.25,0.55); return 1 }"); pg.wait_for_timeout(1800)
    for s in range(4):
        pg.evaluate("()=>{ const A=window.__JIU3D__; const l=A.manualInfo().leader; if(l) A.setManualDest(l.x+1.0, l.z); return 1 }"); pg.wait_for_timeout(1100)
    w2=pg.evaluate("()=>window.JIU_ENV_ALIVE.winterInfo()")
    print('WINTER', json.dumps(w2, ensure_ascii=False)[:500])
    print('ERRS', errs[:5])
    b.close()
