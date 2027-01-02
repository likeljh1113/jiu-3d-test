import os, time, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
LIVE='https://likeljh1113.github.io/jiu-3d-test/'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
with sync_playwright() as pw:
    br=pw.chromium.launch(args=GL); ctx=br.new_context(viewport={'width':1280,'height':720}); pg=ctx.new_page()
    errs=[]; bad=[]; reqs=[]
    pg.on('console', lambda m: errs.append(m.type+':'+m.text[:200]) if m.type in ('error','warning') else None)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:'+str(e)[:300]))
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status>=400 else None)
    pg.on('requestfailed', lambda r: bad.append('FAILED '+r.url[-80:]+' '+(r.failure or '')))
    t0=time.time()
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    try:
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
        print('READY in', round(time.time()-t0,1))
    except Exception as e:
        print('NOT READY', str(e)[:120])
    print('state', pg.evaluate("(()=>{try{return {ready:window.__JIU3D__&&window.__JIU3D__.state&&window.__JIU3D__.state.ready, errs:(window.__errors||[]).slice(0,4), badge:(document.querySelector('.hud-badge')||{}).textContent};}catch(e){return String(e)}})()"))
    print('errs', errs[:10]); print('bad', bad[:10])
    pg.screenshot(path='live_probe.png')
    br.close()
