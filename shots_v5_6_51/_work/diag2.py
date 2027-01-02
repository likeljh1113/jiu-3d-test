import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        t0 = time.time(); s.boot('diagspin51'); out['bootSec'] = round(time.time() - t0, 1)
        ev = s.ev
        print('boot ok', out['bootSec'], s.errs[:3])
        out['zones'] = ev("(()=>{const A=window.__JIU3D__; const zi=A.zoneInfo(); return zi.island.map(z=>[z.id,z.lvMin,z.lvMax]);})()")
        out['map'] = ev("window.__JIU3D__.state.map")
        out['sea'] = ev("(()=>{const A=window.__JIU3D__; const r=A.v5647.leader.applySea({}); return {ok:r.ok,key:r.key,lv:r.lv};})()")
        s.pg.wait_for_timeout(1000)
        ev("(()=>{const A=window.__JIU3D__; A.debugSetLevel(14); return 1;})()")
        s.pg.wait_for_timeout(300)
        out['leader'] = ev("window.__JIU3D__.v5647.leader.info()")
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(false);}catch(e){} A.state.playing=true; A.setAuto(true); return 1;})()")
        s.pg.wait_for_timeout(300)
        out['targets'] = ev("(()=>{const A=window.__JIU3D__; const z=A.v5628.travel(); return z;})()")
        out['zinfo'] = ev("(()=>{const A=window.__JIU3D__; return (A.zoneInfo().island).map(z=>({id:z.id,pool:z.pool}));})()")
        print(json.dumps(out, ensure_ascii=False)[:3000])
        out['errs'] = list(s.errs); out['bad'] = list(s.bad)
    finally:
        s.close()
json.dump(out, open('diag2_out.json', 'w'), ensure_ascii=False, indent=1)
