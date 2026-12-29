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
httpd=TS(('127.0.0.1',8771), functools.partial(Q, directory=ROOT)); PORT=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=GL,headless=True); ctx=b.new_context(viewport={'width':1280,'height':720}); page=ctx.new_page()
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('dbgrel')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr=page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1000)
    r=page.evaluate("""(()=>{const A=window.__JIU3D__; const out={};
      const c1=A.debugMakeComp('common','normal01_m','관계테스트1');
      out.cid=c1.id;
      out.K=(typeof Jiu3dPickMeUp!=='undefined') ? (Jiu3dPickMeUp.REL_KINDS||[]).slice(0,3) : null;
      out.K2=(typeof Jiu3dPickMeUp!=='undefined') ? (Jiu3dPickMeUp.REL_KINDS||[]).length : null;
      const kind=(Jiu3dPickMeUp.REL_KINDS||[])[0];
      out.rel=A.debugRelAddDirect('karina', c1.id, kind, 30);
      out.rels=A.debugRelationSnapshot ? A.debugRelationSnapshot().rels : null;
      return out;})()""")
    print(json.dumps(r, ensure_ascii=False)[:1200])
    r2=page.evaluate("""(()=>{const A=window.__JIU3D__; const P=Jiu3dPickMeUp; const save=null;
       // access save via debug snapshot: use A.v564().safety? Instead use pickInfo / relationSnapshot
       const snap=A.debugRelationSnapshot ? A.debugRelationSnapshot() : null; return snap;})()""")
    print('snap', json.dumps(r2, ensure_ascii=False)[:900])
    b.close()
