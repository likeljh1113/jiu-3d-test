import os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
BASE='https://likeljh1113.github.io/jiu-3d-test/'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--no-sandbox']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, args=GL)
    ctx=b.new_context(viewport={'width':1280,'height':720})
    pg=ctx.new_page(); pg.set_default_timeout(120000)
    pg.goto(BASE+'index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    for i in range(8):
        pg.wait_for_timeout(500)
        st=pg.evaluate("""(()=>{const A=window.__JIU3D__; const t=A.trailerInfo(); const m=document.getElementById('trailerModal');
            return {open:t.open, hidden:m?m.hidden:null, seen:t.seen, cls:m?m.className:null, storyFilter:t.storyFilter, skipVisible:!!(document.getElementById('trailerSkip')&&document.getElementById('trailerSkip').offsetParent)};})()""")
        print(i, st)
        if st['open'] or (st['hidden'] is False):
            print('skip ->', pg.evaluate("(()=>window.__JIU3D__.debugTrailerSkip())()"))
    pg.screenshot(path='_work/live_probe_after_skip.png')
    b.close()
