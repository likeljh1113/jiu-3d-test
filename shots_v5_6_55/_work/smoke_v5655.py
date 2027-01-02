import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
out = {}
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    try:
        s.boot('v5655smoke')
        ev = s.ev
        ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
        s.pg.wait_for_timeout(2500)
        out['info'] = ev("()=>window.__JIU3D__.v5655 ? window.__JIU3D__.v5655.info() : null")
        out['state'] = ev("()=>({map:window.__JIU3D__.state.map, playing:window.__JIU3D__.state.playing, zone: window.__JIU3D__.state.zoneDef&&window.__JIU3D__.state.zoneDef.id, mask: window.__JIU3D__.state.maskLoadInfo||null})")
        out['errors'] = ev("()=>window.__errors ? window.__errors.slice(0,20) : []")
        out['errs'] = s.errs[:20]
        out['bad'] = s.bad[:20]
        s.pg.screenshot(path='/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_55/_work/smoke_v5655_island.png')
    except Exception as e:
        out['exception'] = str(e)[:800]
        out['errs'] = s.errs[:20]
        out['bad'] = s.bad[:20]
        try: out['errors'] = s.ev("()=>window.__errors ? window.__errors.slice(0,20) : []")
        except Exception: pass
    s.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False)[:6000])
