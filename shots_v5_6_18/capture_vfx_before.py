import functools, http.server, threading, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OLD='/workspace/work/jiu-3d-tmp-v5617'; RAW='/workspace/work/jiu-3d-test-ghpages/shots_v5_6_18/raw'; PORT=8931
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
h=TS(('127.0.0.1',PORT), functools.partial(Q, directory=OLD)); threading.Thread(target=h.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=GL); ctx=b.new_context(viewport={'width':1280,'height':720}); pg=ctx.new_page(); pg.set_default_timeout(120000)
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('vfxbefore')"); pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(800)
    for _ in range(30):
        st=pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return !!t.open;})()")
        if st: pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        break
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); try{A.cmdClose&&A.cmdClose()}catch(e){}; return 1;})()")
    pg.wait_for_timeout(300)
    print('tp', pg.evaluate("window.__JIU3D__.debugTeleportZone('pier')"))
    pg.wait_for_timeout(1300)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)"); pg.wait_for_timeout(500)
    print('spawn', pg.evaluate("(()=>{ const A=window.__JIU3D__; A.debugKillAll(); const s=(A.debugSpawnAtOffset?A.debugSpawnAtOffset('kobalt',1.1,0):null); return s||null; })()"))
    pg.wait_for_timeout(400)
    print('force', pg.evaluate("window.__JIU3D__.debugForceSkill('karina')"))
    t0=time.time(); found=None
    for i in range(120):
        fl = pg.evaluate("Array.from(document.querySelectorAll('.floater')).map(e=>e.className+':'+e.textContent)")
        if any('난무' in x for x in fl):
            found=fl; break
        pg.wait_for_timeout(40)
    print('found', found, 'wall', round(time.time()-t0,2), 'errs', errs[:3])
    pg.screenshot(path=f'{RAW}/vfx_before_1280.png')
    print('fxinfo', pg.evaluate("(()=>{ try { const a=window.__JIU3D__; return a.fxInfoV49 ? a.fxInfoV49() : null; } catch(e){ return String(e); } })()"))
    ctx.close(); b.close()
h.shutdown()
