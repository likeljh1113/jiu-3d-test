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
        out['errs0'] = list(s.errs)
        # sea leader at lv 14
        out['sea'] = ev("(()=>{const A=window.__JIU3D__; const r=A.v5647.leader.applySea({}); return r;})()")
        s.pg.wait_for_timeout(800)
        ev("(()=>{const A=window.__JIU3D__; A.debugSetLevel(14); try{A.debugCloseAll();}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(300)
        # switch to highway
        ev("window.__JIU3D__.switchMap('highway')")
        s.pg.wait_for_timeout(2500)
        out['map'] = ev("(()=>{const A=window.__JIU3D__; return {map:A.state.map, zones:(window.__JIU3D__.v5610?A.v5610.leader():null)};})()")
        # teleport onto a road center via portal info
        out['tp'] = ev("(()=>{const A=window.__JIU3D__; const t=A.teleportInfo(); return {leader:t.leader, zone:(A.state.zoneDef||{}).id||null};})()")
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(false);}catch(e){} A.state.playing=true; A.setAuto(true); return 1;})()")
        # start fight-travel to gw_center (adjacent zone)
        out['start'] = ev("(()=>{const A=window.__JIU3D__; const zs=(window.__JIU3D__.v5639?null:null); const r=A.v5628.startTravel('gw_west','fight'); return r;})()")
        samples = []
        for i in range(50):
            s.pg.wait_for_timeout(200)
            d = ev("""(()=>{const A=window.__JIU3D__; const u=(function(){ try{return A.v5628.travel().leader;}catch(e){return null;} })();
              const T=(A.v5628.travel()||{});
              const uu=window.__JIU3D__.v5610.leader();
              let tgt=null; try{ const t=A.v5628.travel(); }catch(e){}
              return {t:+(A.state.gameT||0).toFixed(2), tr:!!T.active, mode:T.mode, x: uu?uu.x:null, z: uu?uu.z:null, yaw: (u?u.yaw:null), mv:(u?u.moving:null), spd:(u?u.curSpd:null), tgt:(u?u.target:null), atkT:(u&&A.v5630?null:null), fights:T.fights, engaging:T.engaging, dist:T.dist,
                sw:(A.state.allySwings||0), spin:(A.state.navSpinGuards||0), zone:((A.state.zoneDef||{}).id||null), hp: uu?uu.hp:null};})()""")
            samples.append(d)
        out['samples'] = samples
        out['errs1'] = list(s.errs); out['bad'] = list(s.bad)
        out['errors'] = ev("(window.__errors||[]).slice(0,8)")
        out['travel'] = ev("(()=>{const A=window.__JIU3D__; return A.v5628.travel();})()")
        print(json.dumps(out, ensure_ascii=False)[:5000])
    finally:
        s.close()
json.dump(out, open('diag_spin_out.json', 'w'), ensure_ascii=False, indent=1)
