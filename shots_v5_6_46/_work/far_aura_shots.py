#!/usr/bin/env python3
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5646 import start_server, Session
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.abspath(__file__)); PORT = 8990
srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, port=PORT)
    try:
        s.boot('v5646far'); s.pg.wait_for_timeout(2000)
        A = lambda js: s.ev(js)
        A("window.__JIU3D__.setView('closeup')"); A("window.__JIU3D__.v5645.selectSea()")
        s.pg.wait_for_timeout(2400)
        s.pg.click('#zoomSeg button[data-zoom="2"]'); s.pg.wait_for_timeout(1200)
        print('zoom2', A("window.__JIU3D__.v5646.aura()").get('radiusM'), A("window.__JIU3D__.v5646.aura()").get('scale'))
        s.pg.screenshot(path=OUT + '/board_aura10_far.png')
        A("window.__JIU3D__.v5646.setFocus(20)"); s.pg.wait_for_timeout(1300)
        print('focus', A("window.__JIU3D__.v5646.aura()").get('scale'), A("window.__JIU3D__.v5646.aura()").get('radiusM'))
        s.pg.screenshot(path=OUT + '/board_focus5_far.png')
        A("window.__JIU3D__.v5646.setFocus(0)"); s.pg.wait_for_timeout(900)
        # closer look at ground from a higher angle? just zoom 0
        s.pg.click('#zoomSeg button[data-zoom="0"]'); s.pg.wait_for_timeout(1000)
        s.pg.screenshot(path=OUT + '/board_aura10_near.png')
        print('errors', s.errs[:5], A("window.__errors||[]"))
    except Exception as e:
        print('EXC', repr(e), s.errs[:5])
    finally:
        s.close()
