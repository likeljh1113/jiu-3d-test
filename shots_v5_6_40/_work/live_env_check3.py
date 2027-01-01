import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright
URL='https://likeljh1113.github.io/jiu-3d-test/'
res={}
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; bad=[]
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.on('console', lambda m: errs.append('C:'+m.text[:160]) if m.type=='error' and 'Failed to load resource' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status>=400 else None)
    pg.goto(URL, wait_until='domcontentloaded', timeout=90000)
    pg.wait_for_function("window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true", timeout=120000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'live40')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    for _ in range(30):
        st=pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(400)
    for _ in range(14):
        if not pg.evaluate("(()=>{const t=(window.__JIU3D__.trailerInfo&&window.__JIU3D__.trailerInfo())||{}; return !!t.open;})()"): break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(400)
    pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')"); pg.wait_for_timeout(5200)
    for _ in range(8):
        if not pg.evaluate("(()=>{const t=(window.__JIU3D__.trailerInfo&&window.__JIU3D__.trailerInfo())||{}; return !!t.open;})()"): break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(350)
    w=pg.evaluate("()=>{ const E=window.JIU_ENV_ALIVE; const i=E.info(); return {cur:i.cur, ready:i.ready, lite:i.lite, winter:(E.winterInfo?E.winterInfo():null)} }")
    res['winter_env']=w
    pg.evaluate("()=>{ window.__JIU3D__.v5639.teleportUV(0.25,0.55); return 1 }"); pg.wait_for_timeout(1600)
    for s in range(4):
        pg.evaluate("()=>{ const A=window.__JIU3D__; const l=A.manualInfo().leader; if(l) A.setManualDest(l.x+1.0, l.z); return 1 }"); pg.wait_for_timeout(1000)
    w2=pg.evaluate("()=>window.JIU_ENV_ALIVE.winterInfo()")
    res['winter_walk']=w2
    pg.screenshot(path='/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_40/raw_live/winter_live2.png', timeout=30000)
    pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(5000)
    c=pg.evaluate("()=>{ const E=window.JIU_ENV_ALIVE; const i=E.info(); return {cur:i.cur, ready:i.ready} }")
    res['cherry_env']=c
    res['errs']=errs[:8]; res['bad']=bad[:8]
    b.close()
print(json.dumps(res, ensure_ascii=False)[:900])
