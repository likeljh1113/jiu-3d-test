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
httpd=TS(('127.0.0.1',8767), functools.partial(Q, directory=ROOT)); PORT=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=GL,headless=True); ctx=b.new_context(viewport={'width':1280,'height':720}); page=ctx.new_page()
    errs=[]; page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('qp564')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100)
        tr=page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(800)
    kinds=['normal01_m','sword_saint_v4','lancer_common_m','lancer_rare_m','magic03_m','magic05_m_mage','seiren','assassin_rare_f']
    out=page.evaluate("""(kinds)=>{
      const A=window.__JIU3D__; const R={};
      for(const k of kinds){ R[k]=[];
        for(const cb of [0,1,2]){
          const res={}; for(const pp of [0.30,0.48]){ const r=A.debugPoseProbe(k, cb, pp, 1); res['p'+pp]= r? {spY:r.delta.Spine, sp1Y:r.delta.Spine1, rAx:r.delta.RightArm, rAz:r.delta.RightArm, lAx:r.delta.LeftArm, rFx:r.delta.RightForeArm, rHx:r.delta.RightHand, lHx:r.delta.LeftHand, hipsY:r.hipsY, hipsZ:r.hipsZ} : null; }
          R[k].push(res);
        }
      }
      return R; }""", kinds)
    for k,v in out.items():
        print('==',k)
        for cb,r in enumerate(v):
            for pp,vals in r.items():
                if vals: print('  cb',cb,pp, {kk:round(vv,3) for kk,vv in vals.items() if isinstance(vv,(int,float))})
    print('errs', errs[:5])
    b.close()
