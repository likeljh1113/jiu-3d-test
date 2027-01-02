import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655scn'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    pg.wait_for_timeout(1500)
    arr = ev("()=>window.__JIU3D__.v5655.sceneProbe()")
    print('COUNT', len(arr))
    for o in arr:
        if o.get('map'):
            print(json.dumps(o, ensure_ascii=False))
    pg.screenshot(path='shots/scn_base.png')
    s.close()
srv.shutdown()
