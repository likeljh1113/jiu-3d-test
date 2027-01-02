import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5649 import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8997)
with sync_playwright() as pw:
    s = Session(pw, port=8997, viewport=(1280,720), dsf=1)
    try:
        s.boot('v5649arms')
        s.pg.evaluate("(k)=>window.__JIU3D__.setGalleryChar(k)", 'sea')
        s.pg.wait_for_timeout(1500)
        JS = """(k)=>{ const A=window.__JIU3D__; const gu=window.__JIU3D__; const info=(function(){ const g=window.__JIU3D__; return null; })(); return (function(){ const u = (window.__JIU_GU||null); return null; })(); }"""
        # access galleryUnits via closure not exposed; use boneReport + _lp; instead read world positions through scene? Use A.worldToScreen? Not for bones.
        # expose via evaluate using internal function? galleryUnits is closure-scoped. Use A.debugMotionInfo/_lp and screen projection of unit? We can compute positions via THREE from MM? skip: use lp angles.
        for act,p,job in [(None,0,None),('cast',0.5,'mage'),('victory',0.4,None)]:
            s.ev("([k,a,p,j])=>a?window.__JIU3D__.v5649.freeze(k,a,p,j):window.__JIU3D__.v5649.unfreeze()", ['sea', act, p, job])
            s.pg.wait_for_timeout(300)
            mi = s.ev("window.__JIU3D__.debugMotionInfo()")
            print(act, json.dumps(mi.get('lp'), ensure_ascii=False))
    finally:
        s.close()
