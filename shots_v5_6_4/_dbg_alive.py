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
httpd=TS(('127.0.0.1',8765), functools.partial(Q, directory=ROOT)); PORT=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=GL,headless=True); ctx=b.new_context(viewport={'width':1280,'height':720},device_scale_factor=1); page=ctx.new_page()
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    r=page.evaluate("""async ()=>{
      const out={};
      // 1) mask webp 2D canvas read
      const im=new Image(); await new Promise((res,rej)=>{im.onload=res; im.onerror=rej; im.src='assets/island_alive_mask.webp';});
      const c=document.createElement('canvas'); c.width=1344; c.height=756; const g=c.getContext('2d'); g.drawImage(im,0,0);
      out.maskSize=[im.naturalWidth, im.naturalHeight];
      out.maskPx=Array.from(g.getImageData(400,200,1,1).data);
      out.maskPxGrass=Array.from(g.getImageData(300,450,1,1).data);
      // 2) gl state
      const cv=document.getElementById('islandAlive'); const gl=cv.getContext('webgl');
      out.gl=!!gl; out.err=gl?gl.getError():null; out.dw=[cv.width,cv.height]; out.viewport=gl?Array.from(gl.getParameter(gl.VIEWPORT)):null;
      const info=window.__JIU3D__.aliveInfo(); out.info=info;
      const pr=window.__JIU3D__.aliveProbe([[0.25,0.6],[0.5,0.5]], 1.0); out.probe=pr;
      out.err2=gl?gl.getError():null;
      out.attrs=gl?{ maxTex: gl.getParameter(gl.MAX_TEXTURE_SIZE) }:{};
      return out;
    }""")
    print(json.dumps(r, ensure_ascii=False)[:2000])
    b.close()
