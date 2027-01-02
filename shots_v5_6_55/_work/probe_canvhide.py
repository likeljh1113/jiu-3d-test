import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655ch'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.715, 0.875); return 1;}")
    pg.wait_for_timeout(2200)
    pg.screenshot(path='shots/ch_0_base.png')
    ev("()=>{document.getElementById('envAlive').style.display='none'; return 1;}")
    pg.wait_for_timeout(400)
    pg.screenshot(path='shots/ch_1_noenvAlive.png')
    ev("()=>{document.getElementById('envFx').style.display='none'; return 1;}")
    pg.wait_for_timeout(400)
    pg.screenshot(path='shots/ch_2_noenvFx.png')
    ev("()=>{document.getElementById('stage').style.display='none'; return 1;}")
    pg.wait_for_timeout(400)
    pg.screenshot(path='shots/ch_3_nostage.png')
    s.close()
srv.shutdown()
