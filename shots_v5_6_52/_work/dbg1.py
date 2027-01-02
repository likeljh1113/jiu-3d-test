import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright
srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('dbg')
        print('start', s.ev("window.__JIU3D__.v5652.info().map"))
        r = s.ev("(async()=>{ const A=window.__JIU3D__; const out={}; out.r1=await A.switchMap('bridge'); out.map1=A.state.map; out.dims=A.v5652.info().maps.bridge; out.mi=A.manualInfo(); return out; })()")
        print('switch bridge', json.dumps(r, ensure_ascii=False)[:800])
        s.pg.wait_for_timeout(800)
        r2 = s.ev("(()=>{ const A=window.__JIU3D__; const t=A.v53TeleportUV(0.10,0.50); return {t, map:A.state.map, mi:A.manualInfo(), lv:A.v5652.info().tiles.current, tileStream:A.v5652.info().tiles.tileStream}; })()")
        print('teleport', json.dumps(r2, ensure_ascii=False)[:1000])
        print('bad', s.bad[:8])
    finally:
        s.close()
