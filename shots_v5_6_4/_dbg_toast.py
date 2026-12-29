import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S='/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH']=_S+((':'+os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT='/workspace/work/jiu-3d-test-ghpages'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',8768), functools.partial(Q, directory=ROOT)); PORT=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=GL,headless=True); ctx=b.new_context(viewport={'width':900,'height':432}); page=ctx.new_page()
    errs=[]; page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('tg564')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100)
        tr=page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    print('map before', page.evaluate("window.__JIU3D__.state.map"))
    page.evaluate("window.__JIU3D__.switchMap('boss_island')")
    for i in range(9):
        page.wait_for_timeout(1000)
        print(i+1, page.evaluate("({map:window.__JIU3D__.state.map, toast:window.__JIU3D__.toastInfo()})"))
    page.screenshot(path=f'{ROOT}/shots_v5_6_4/raw/_dbg_boss_toast.png')
    print('errs', errs[:5])
    b.close()
