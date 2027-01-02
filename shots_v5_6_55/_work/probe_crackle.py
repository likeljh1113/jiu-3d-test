import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655crk'); ev=s.ev; pg=s.pg
    pg.wait_for_timeout(400)
    pg.screenshot(path='shots/crk_0_boot.png')
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    pg.wait_for_timeout(600)
    pg.screenshot(path='shots/crk_1_idle.png')
    ev("()=>window.__JIU3D__.v5639.teleportUV(0.148,0.470)")
    pg.wait_for_timeout(1200)
    pg.screenshot(path='shots/crk_2_tp_plaza.png')
    print('ENV', json.dumps(ev("()=>{const i=window.__JIU3D__.v5655.info(); return {env:i.env.object, xf:i.env.xf, amb:(i.ambience||{}).debug? i.ambience.debug.loopActive:null};}")))
    print('FX', json.dumps(ev("()=>{try{return {vfx:window.__JIU3D__.vfxInfo? window.__JIU3D__.vfxInfo():null};}catch(e){return String(e);}}"))[:500])
    s.close()
srv.shutdown()
