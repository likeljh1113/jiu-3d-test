import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655probe')
    ev = s.ev
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    s.pg.wait_for_timeout(3000)
    print('KEYS', json.dumps(ev("()=>Object.keys(window.__JIU3D__)")))
    print('LOADED', json.dumps(ev("()=>{const i=window.__JIU3D__.v5655.info(); return {loaded:i.coastal.loaded, cl: window.__JIU3D__.state.v5655CoastalLoaded, err: window.__JIU3D__.state.v5655CoastalErr||null};}")))
    print('API5653', json.dumps(ev("()=>Object.keys(window.__JIU3D__.v5653||{})")))
    print('API5652', json.dumps(ev("()=>Object.keys(window.__JIU3D__.v5652||{})")))
    print('API5625?', json.dumps(ev("()=>({v5625: !!(window.__JIU3D__.v5625), keys: Object.keys(window.__JIU3D__.v5625||{}).slice(0,20), v5651: Object.keys(window.__JIU3D__.v5651||{}).slice(0,30)})")))
    print('ENEMY sample', json.dumps(ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); const ok=A.debugSpawn('crabman'); const e=(window.__JIU3D__.state&&null); return {ok, kind: ok&&ok.kind}; }"))[:400])
    print('SPLASH', json.dumps(ev("()=>window.__JIU3D__.v5652.splash.maskReady('island')")))
    print('ERR', ev("()=>window.__errors||[]"), s.errs[:5], s.bad[:5])
    s.close()
srv.shutdown()
