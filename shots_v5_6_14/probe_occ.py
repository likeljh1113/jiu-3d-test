import functools, http.server, threading, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
ROOT='/workspace/work/jiu-3d-test-ghpages'; CUT=f'{ROOT}/assets/fullbody_2d'; PORT=8865
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
threading.Thread(target=TS(('127.0.0.1',PORT), functools.partial(Q, directory=ROOT)).serve_forever, daemon=True).start()
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
def occ(si, scale=0.32):
    dr=si['rect']; out={}
    gw=int(round(dr['w']*scale))+2; gh=int(round(dr['h']*scale))+2
    cov=np.zeros((gh,gw),dtype=bool)
    for c in sorted(si['chars'], key=lambda c:c['z'], reverse=True):
        lr=c['layoutRect']; tw=max(1,int(round(lr['w']*scale))); th=max(1,int(round(lr['h']*scale)))
        a=np.array(Image.open(f"{CUT}/fb_{c['key']}_cutout.webp").convert('RGBA').split()[3].resize((tw,th), Image.BILINEAR))>48
        x0=max(0,min(gw-1,int(round((lr['x']-dr['x'])*scale)))); y0=max(0,min(gh-1,int(round((lr['y']-dr['y'])*scale))))
        a=a[:min(th,gh-y0),:min(tw,gw-x0)]; reg=cov[y0:y0+a.shape[0], x0:x0+a.shape[1]]
        rows=np.where(a.any(axis=1))[0]; hb=int(rows[-1]*0.22)+1 if len(rows) else 0
        tot=int(a.sum()); hid=int((a&reg).sum()); ha=a[:hb]; hreg=reg[:hb]; htot=int(ha.sum()); hhid=int((ha&hreg).sum())
        out[c['idx']]={'role':c['role'],'key':c['key'],'occ':round(100*hid/max(1,tot),1),'headVis':round(100*(1-hhid/max(1,htot)),1)}
        reg|=a
    return out
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=GL); ctx=b.new_context(viewport={'width':1280,'height':720}); pg=ctx.new_page()
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('occ')"); pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(900)
    pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    for _ in range(40):
        st=pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); return 1;})()")
    for g in ['common','epic','hidden']:
        pg.evaluate("(g)=>window.__JIU3D__.debugSummonCineN(g, 10)", g); pg.wait_for_timeout(250)
        pg.evaluate("window.__JIU3D__.debugSummonStage()")
        pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=1.5;})()", timeout=15000)
        si=pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
        o=occ(si)
        print(g, 'occ:', {v['role']+':'+str(v['occ'])+'/h'+str(v['headVis']) for v in o.values()})
        for _ in range(40):
            pg.wait_for_timeout(250)
            if not pg.evaluate("!!window.__JIU3D__.v5614.stageInfo()"): break
        pg.evaluate("(()=>{try{window.__JIU3D__.v5613.closeModal()}catch(e){} return 1;})()")
    b.close()
