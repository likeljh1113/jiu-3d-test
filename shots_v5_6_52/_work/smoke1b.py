import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright
srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5652smoke')
        print('INFO', s.ev("(()=>{ try { return window.__JIU3D__.v5652.info(); } catch(e){ return {err:String(e&&e.stack||e)}; } })()"))
        print('HAS', s.ev("(()=>({v52:!!window.__JIU_V5652__, v52api:!!(window.__JIU3D__&&window.__JIU3D__.v5652), state: window.__JIU3D__.state.map, errs:(window.__errors||[]).slice(0,5)}))()"))
        print('errs', s.errs[:10]); print('bad', s.bad[:10])
    finally:
        s.close()
