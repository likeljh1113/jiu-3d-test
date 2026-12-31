import functools, http.server, threading, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT='/workspace/mini-apps/aden-idle-rpg'
PORT=8961
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--no-sandbox']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, args=GL)
    pg=b.new_page(viewport={'width':1280,'height':720})
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_timeout(5000)
    out=pg.evaluate("""() => {
      const j = window.__jiu || {};
      const keys = Object.keys(j).slice(-5);
      const v90 = j.v90 || null;
      let res = v90 ? v90.res() : null;
      let api = j.v86 || j.v84 || j.v90 || null;
      return {keys, ver: j.v90 ? j.v90.ver() : null, res: res ? {sec: res.sec, max: res.max, huntMax: res.huntMax} : null,
              bossInfo: (api && api.bossInfo) ? Object.keys(api.bossInfo()) : null, hasErrors: (window.V90 && window.V90.errors) || null};
    }""")
    print(json.dumps(out, ensure_ascii=False)[:2000])
    print('pageerrors', errs[:5])
    b.close()
