import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('diag3'); ev = s.ev
        out['zones'] = ev("(()=>{const A=window.__JIU3D__; return A.zoneInfo().island.map(z=>({id:z.id,lv:[z.lvMin,z.lvMax]}));})()")
        out['sea'] = ev("(()=>{const A=window.__JIU3D__; const r=A.v5647.leader.applySea({}); return {ok:r.ok,key:r.key,lv:r.lv};})()")
        s.pg.wait_for_timeout(800)
        ev("(()=>{const A=window.__JIU3D__; A.debugSetLevel(14); A.setAuto(true); try{A.debugNoSpawn(false);}catch(e){} return 1;})()")
        # teleport to island zone anchor 2
        zi = out['zones']
        zid = 'isl_camp3' if any(z['id']=='isl_camp3' for z in zi) else zi[2]['id']
        out['zid'] = zid
        out['tgt'] = ev("(id)=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget(id); return t;}", zid)
        out['tp'] = ev("(v)=>{const A=window.__JIU3D__; return A.v5644.tpUV(v[0], v[1]);}", [0.5, 0.6])
        s.pg.wait_for_timeout(500)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugFillSpawns();}catch(e){} return 1;})()")
        samples = []
        for i in range(120):
            s.pg.wait_for_timeout(100)
            d = ev("""(()=>{const A=window.__JIU3D__; const L=A.v5644.lead(); const T=A.v5625.travel(); const P=A.v5644.party();
               return {gt:+(A.state.gameT||0).toFixed(2), x:L.x, z:L.z, yaw:L.yaw, tgt:L.target, sw:(A.state.allySwings||0), spin:(A.state.navSpinGuards||0), press:!!(A.state.v5625Travel&&A.state.v5625Travel.active), eng:!!T.engaging, fights:T.fights, trDist:T.dist,
                 lastSpin:A.state.lastNavSpin||null, nT: (A.state.lastTargetSwitch||null), party:P.map(p=>p.name+':'+p.x+','+p.z)};})()""")
            samples.append(d)
        out['samples'] = samples
        out['errs'] = list(s.errs); out['bad'] = list(s.bad); out['errors'] = ev("(window.__errors||[]).slice(0,8)")
        print('boot ok')
        for i in range(0, len(samples), 10):
            d = samples[i]; print(i, d['gt'], d['x'], d['z'], 'yaw', d.get('yaw'), 'tgt', d['tgt'], 'sw', d['sw'], 'spin', d['spin'], 'tr', d.get('press'), d.get('eng'), d.get('fights'), d.get('trDist'))
        print('last', json.dumps(samples[-1], ensure_ascii=False)[:600])
    finally:
        s.close()
json.dump(out, open('diag3_out.json', 'w'), ensure_ascii=False, indent=1)
