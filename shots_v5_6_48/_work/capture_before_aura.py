#!/usr/bin/env python3
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5648 import start_server, Session
from playwright.sync_api import sync_playwright
OUT='/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_48/_work'
srv=start_server(8998)
with sync_playwright() as pw:
    s=Session(pw, port=8998, viewport=(1280,720), dsf=1)
    try:
        s.boot('v5648before')
        # switch leader to sea via API
        r=s.ev("(()=>{const A=window.__JIU3D__; try{ return A.v5647.leader.applySea(); }catch(e){ return {err:String(e)}; }})()")
        print('applySea', r)
        s.pg.wait_for_timeout(2500)
        info=s.ev("(()=>({aura:(window.__JIU3D__.v5646&&window.__JIU3D__.v5646.auraInfo)?window.__JIU3D__.v5646.auraInfo():null, leader:window.__JIU3D__.v5647.leader.info(), errs:(window.__errors||[]).length}))()")
        print(json.dumps(info,ensure_ascii=False)[:1500])
        s.pg.screenshot(path=OUT+'/before_aura_island_1280.png')
    finally:
        print('errs', s.errs[:5], s.bad[:5])
        s.close()
