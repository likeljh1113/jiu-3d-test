import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        t0=time.time(); s.boot('boot51'); out['bootSec']=round(time.time()-t0,1)
        ev = s.ev
        out['errs'] = list(s.errs)[:8]; out['bad'] = list(s.bad)[:8]
        out['errors'] = ev("(window.__errors||[]).slice(0,10)")
        out['info'] = ev("(()=>{try{return window.__JIU3D__.v5651.info();}catch(e){return String(e);}})()")
        out['title'] = ev("document.title")
        out['glMode'] = ev("window.__glMode")
        out['gfx'] = ev("window.__JIU3D__.v5651.gfx.qualities()")
        out['trailer'] = ev("window.__JIU3D__.v5651.state()")
        print(json.dumps(out, ensure_ascii=False)[:3000])
    finally:
        s.close()
json.dump(out, open('boot_probe.json','w'), ensure_ascii=False, indent=1)
