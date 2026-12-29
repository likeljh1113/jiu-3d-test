import functools, http.server, threading, os, sys, json, time
from playwright.sync_api import sync_playwright
_S='/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH']=_S+((':'+os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT='/workspace/work/jiu-3d-test-ghpages'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',8773), functools.partial(Q, directory=ROOT)); PORT=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
mode = sys.argv[1] if len(sys.argv)>1 else 'on'
with sync_playwright() as p:
    b=p.chromium.launch(args=GL,headless=True); ctx=b.new_context(viewport={'width':1280,'height':720}); page=ctx.new_page()
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('dbgctx')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr=page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(800)
    page.evaluate("(m)=>{const A=window.__JIU3D__; if(m==='off') A.setAliveShader(false); A.setAuto(true); A.debugTimeMul(2.5);}", mode)
    t0=time.time(); last=0
    while time.time()-t0 < 40:
        page.wait_for_timeout(4000)
        st=page.evaluate("(()=>{const e=window.__errors||[]; return {n:e.length, last:e.slice(-1), failed:!!window.__JIU3D__.state.failed, frames:window.__JIU3D__.state.frames};})()")
        if st['n']>0: print('LOST at', round(time.time()-t0,1), st); break
    print(mode, 'final', page.evaluate("(()=>{const e=window.__errors||[]; return {n:e.length, last:e.slice(-1), failed:!!window.__JIU3D__.state.failed, fps: window.__JIU3D__.state.fps};})()"))
    b.close()
