import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5648 import start_server
from playwright.sync_api import sync_playwright
glb = sys.argv[1] if len(sys.argv)>1 else '/assets/sea_h35_opt.glb'
force = json.load(open(sys.argv[3])) if len(sys.argv)>3 else None
out = sys.argv[2] if len(sys.argv)>2 else 'glb_probe_out.json'
srv = start_server(8999)
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox'])
    pg = b.new_page()
    pg.on('pageerror', lambda e: print('PAGEERR', str(e)[:300]))
    pg.goto('http://127.0.0.1:8999/shots_v5_6_48/_work/glb_probe.html', wait_until='load')
    pg.wait_for_function('typeof window.probe === "function"', timeout=30000)
    r = pg.evaluate("([p,f])=>window.probe(p,f)", [glb, force])
    json.dump(r, open(out,'w'))
    print({k:v for k,v in r.items() if k not in ('plan','boneNames')})
    b.close()
