import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655hide'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    pg.wait_for_timeout(1200)
    pg.screenshot(path='shots/hide_0_base.png')
    # hide objects 2..11 (fire spirit group)
    for i in range(2, 12):
        ev("(i)=>window.__JIU3D__.v5655.sceneHide(i,false)", i)
    pg.wait_for_timeout(500)
    pg.screenshot(path='shots/hide_1_no_2_11.png')
    for i in range(12, 20):
        ev("(i)=>window.__JIU3D__.v5655.sceneHide(i,false)", i)
    pg.wait_for_timeout(500)
    pg.screenshot(path='shots/hide_2_no_12_19.png')
    for i in range(20, 35):
        ev("(i)=>window.__JIU3D__.v5655.sceneHide(i,false)", i)
    pg.wait_for_timeout(500)
    pg.screenshot(path='shots/hide_3_no_20_34.png')
    s.close()
srv.shutdown()
