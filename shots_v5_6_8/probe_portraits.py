import functools, http.server, threading, os, io, json, sys
from PIL import Image
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT='/workspace/work/jiu-3d-test-ghpages'; OUT=f'{ROOT}/shots_v5_6_8'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',8798), functools.partial(Q, directory=ROOT)); PORT=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
JOBS=json.loads(sys.argv[1])
with sync_playwright() as p:
    b=p.chromium.launch(args=GL, headless=True)
    for name,key,params in JOBS:
        q={'key':key,'glb':f'/assets/{key}_h35_opt.glb'}
        q.update({k:str(v) for k,v in params.items()})
        qs='&'.join(f'{a}={v}' for a,v in q.items())
        ctx=b.new_context(viewport={'width':400,'height':400}, device_scale_factor=2)
        pg=ctx.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/shots_v5_6_8/portrait_studio.html?{qs}', wait_until='load', timeout=60000)
        pg.wait_for_function('window.__ready === true || window.__err', timeout=60000)
        err=pg.evaluate('window.__err'); info=pg.evaluate('window.__info')
        png=pg.locator('#c').screenshot(type='png')
        im=Image.open(io.BytesIO(png)).convert('RGB').resize((400,400), Image.LANCZOS)
        im.save(f'{OUT}/probe/{name}.png'); print(name, 'err', err, json.dumps({k:info.get(k) for k in ('viewH','centerY','dist')}))
        ctx.close()
    b.close()
httpd.shutdown()
