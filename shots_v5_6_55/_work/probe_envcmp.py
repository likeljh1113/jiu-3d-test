import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655envcmp'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    pg.wait_for_timeout(800)
    ev("()=>window.__JIU3D__.v5639.teleportUV(0.715, 0.875)")
    pg.wait_for_timeout(2500)
    pg.screenshot(path='shots/envcm_1_lagoon.png')
    print('ENVINFO', json.dumps(ev("()=>{try{const A=window.__JIU3D__; const f=A.v5640&&A.v5640.info?A.v5640.info:null; return f? f:{k:Object.keys(A).filter(k=>k.startsWith('v564'))};}catch(e){return String(e);}}"))[:600])
    ev("()=>window.__JIU3D__.debugSwitchMap('bridge')")
    pg.wait_for_timeout(3500)
    ev("()=>window.__JIU3D__.v5639.teleportUV(0.5, 0.62)")
    pg.wait_for_timeout(2000)
    pg.screenshot(path='shots/envcm_2_bridge.png')
    print('ERR', s.errs[:3], s.bad[:3])
    s.close()
srv.shutdown()
