import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8999)
with sync_playwright() as pw:
    s = Session(pw, port=8999, viewport=(960, 540), dsf=1)
    try:
        s.boot('diag4'); ev = s.ev
        out['sea'] = ev("(()=>{const A=window.__JIU3D__; const r=A.v5647.leader.applySea({}); return {ok:r.ok,key:r.key,lv:r.lv};})()")
        s.pg.wait_for_timeout(800)
        ev("(()=>{const A=window.__JIU3D__; A.debugSetLevel(14); A.setAuto(true); try{A.debugNoSpawn(false);}catch(e){} return 1;})()")
        out['tp'] = ev("(v)=>{const A=window.__JIU3D__; return A.v5644.tpUV(v[0], v[1]);}", [0.5, 0.6])
        s.pg.wait_for_timeout(500)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugFillSpawns();}catch(e){} return 1;})()")
        samples = []
        t0 = time.time()
        for i in range(150):
            s.pg.wait_for_timeout(100)
            d = ev("""(()=>{const A=window.__JIU3D__; const L=A.v5644.lead(); const T=A.v5625.travel(); const tr=T.leader||{};
               let en=[]; try{ const es=A.v5639?null:null; }catch(e){}
               const tgt=window.__JIU3D__.v5610.leader();
               return {gt:+(A.state.gameT||0).toFixed(2), fps:+(A.state.fps||0).toFixed(1), x:L.x, z:L.z, yaw:tr.yaw, mv:tr.moving, spd:tr.curSpd, tgt:L.target, atkT:tr.attackT, sw:(A.state.allySwings||0), spin:(A.state.navSpinGuards||0), lastSpin:A.state.lastNavSpin||null, nT:A.state.lastTargetSwitch||null, ts:A.state.lastTargetSwitch};})()""")
            d['wall'] = round(time.time()-t0,1)
            samples.append(d)
        out['samples'] = samples
        out['errs'] = list(s.errs)[:5]; out['bad'] = list(s.bad)[:5]; out['errors'] = ev("(window.__errors||[]).slice(0,8)")
        print('boot ok')
        for i in range(0, len(samples), 5):
            d = samples[i]; print(d['wall'], d['gt'], 'fps', d.get('fps'), d['x'], d['z'], 'yaw', d.get('yaw'), 'mv', d.get('mv'), 'spd', d.get('spd'), 'tgt', d['tgt'], 'sw', d['sw'], 'spin', d['spin'], d.get('lastSpin'))
        print('last', json.dumps(samples[-1], ensure_ascii=False)[:500])
    finally:
        s.close()
json.dump(out, open('diag4_out.json', 'w'), ensure_ascii=False, indent=1)
