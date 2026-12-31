import functools, http.server, threading, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/jiu-3d-test-ghpages'; PORT=8944
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--no-sandbox']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, args=GL)
    ctx=b.new_context(viewport={'width':1280,'height':720})
    pg=ctx.new_page(); pg.set_default_timeout(120000)
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'dbg')
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.v5610.setAuto(false); }catch(e){} return 1;})()")
    pg.evaluate("async ()=>{ await window.__JIU3D__.switchMap('bridge'); }")
    pg.wait_for_function("()=>window.__JIU3D__.state.map==='bridge' && window.__JIU3D__.state.playing", timeout=120000)
    for i in range(20):
        pg.wait_for_timeout(500)
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const xi=A.xrayInfo?A.xrayInfo():[]; return {slots:A.v5622ContBossSlots(), enemies: xi.filter(x=>x.enemy).map(x=>({kind:x.kind, x:x.x, z:x.z})), bosses: A.v5622().contBosses};})()")
        if st['slots'] and st['slots'][0]['alive']: break
    print('after spawn:', json.dumps({k:st[k] for k in ['slots']}, ensure_ascii=False)[:400])
    print('enemies:', json.dumps(st['enemies'], ensure_ascii=False)[:600])
    print('contBosses bridge:', json.dumps([x for x in st['bosses'] if x['map']=='bridge'], ensure_ascii=False))
    # teleport to rail like verify B10 does, then test kill at intervals
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", [0.5, 0.62037])
    for i in range(8):
        pg.wait_for_timeout(500)
        stx = pg.evaluate("(()=>{const A=window.__JIU3D__; const xr=A.xrayInfo?A.xrayInfo():[]; return {slots:A.v5622ContBossSlots(), keeper: xr.filter(x=>x.enemy && x.kind==='lighthouse_keeper').length, save: (JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}').contBossCd)||null};})()")
        r = pg.evaluate("(()=>window.__JIU3D__.v5622KillContBoss('lighthouse_keeper'))()")
        print('t+%.1fs'%((i+1)*0.5), 'slots', json.dumps(stx['slots'],ensure_ascii=False)[:160], 'keeperInXray', stx['keeper'], 'save', stx['save'], 'kill->', r)
        if r: break
    pg.wait_for_timeout(300)
    st2 = pg.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v5622(); return {slots:A.v5622ContBossSlots(), save: JSON.parse(localStorage.getItem('jiu3d_v5_save')).contBossCd, bannerNow: v.bannerNow, bannerQ: v.bannerQ};})()")
    print('after:', json.dumps(st2, ensure_ascii=False)[:600])
    print('errs', errs[:3])
    b.close()
