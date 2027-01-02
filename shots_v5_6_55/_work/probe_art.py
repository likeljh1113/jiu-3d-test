import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655art'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    pg.wait_for_timeout(1500)
    pg.screenshot(path='shots/art_0_base.png')
    print('ENV', json.dumps(ev("()=>{const e=window.JIU_ISLAND_V2_ENV_ALIVE; if(!e) return null; e.dispose(); window.__JIU3D__.state._v5655EnvAttached=false; return {disposed:true};}")))
    pg.wait_for_timeout(800)
    pg.screenshot(path='shots/art_1_env_off.png')
    # also stop ambience
    print('AMB', json.dumps(ev("()=>{try{ISLAND_V2_AMBIENCE.stop(); return 1;}catch(e){return String(e);}}")))
    pg.wait_for_timeout(1500)
    pg.screenshot(path='shots/art_2_amb_off.png')
    s.close()
srv.shutdown()
