import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5649 import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8997)
with sync_playwright() as pw:
    s = Session(pw, port=8997, viewport=(1280,720), dsf=1)
    try:
        s.boot('v5649probe2')
        print('INFO', s.ev("window.__JIU3D__.v5649.info()"))
        print('ROAD island', json.dumps(s.ev("window.__JIU3D__.v5649.roadAudit()"), ensure_ascii=False))
        # path probe on island: from current leader pos to some far point along road
        print('PROBE', json.dumps(s.ev("(()=>{const A=window.__JIU3D__; const L=A.state? null:null; return window.__JIU3D__.v5649.pathProbe(-2,2, 6, 4);})()"), ensure_ascii=False)[:400])
        print('DEMO wall', json.dumps(s.ev("window.__JIU3D__.v5649.roadGuardDemo('sim_wall')"), ensure_ascii=False))
        print('DEMO stuck', json.dumps(s.ev("window.__JIU3D__.v5649.roadGuardDemo('sim_stuck')"), ensure_ascii=False))
        s.ev("window.__JIU3D__.switchMap('silver_citadel')"); s.pg.wait_for_timeout(2600)
        print('ROAD silver', json.dumps(s.ev("window.__JIU3D__.v5649.roadAudit()"), ensure_ascii=False))
        print('DEMO wall silver', json.dumps(s.ev("window.__JIU3D__.v5649.roadGuardDemo('sim_wall')"), ensure_ascii=False))
        print('errs', s.errs[:8]); print('bad', s.bad[:6])
    finally:
        s.close()
