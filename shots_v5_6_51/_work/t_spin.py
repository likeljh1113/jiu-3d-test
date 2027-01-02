import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('spin51'); ev = s.ev
        ev("(()=>{const A=window.__JIU3D__; A.v5647.leader.applySea({}); return 1;})()")
        s.pg.wait_for_timeout(900)
        ev("(()=>{const A=window.__JIU3D__; A.debugSetLevel(14); A.v5651.freeze(true); try{A.debugNoSpawn(false);}catch(e){} A.v5644.tpUV(0.5,0.6); A.setAuto(true); return 1;})()")
        r = ev("""(()=>{const A=window.__JIU3D__; const V=A.v5651; const out={sw0:A.state.allySwings||0};
          V.sim(400, 0.05);   // 20 game seconds
          out.swA=(A.state.allySwings||0); out.gt=+(A.state.gameT||0).toFixed(2);
          out.spinLocks=A.state.v5651SpinLocks||0; out.lastSpin=A.state.lastV5651SpinLock||null;
          out.localPaths=A.state.v5651LocalPaths||0;
          out.casts=(A.state.v5651CastLog||[]).length; out.castTail=(A.state.v5651CastLog||[]).slice(-6);
          out.leader=A.v5651.state().leader; out.enemies=A.v5651.state().enemies;
          out.errs=(window.__errors||[]).slice(0,8);
          return out;})()""")
        out['autoHunt'] = r
        # travel fight test: move to another zone then startTravel fight
        ev("(()=>{const A=window.__JIU3D__; A.v5644.tpUV(0.5,0.72); A.v5625.stopTravel(); return 1;})()")
        zs = ev("(()=>{const A=window.__JIU3D__; return A.zoneInfo().island.map(z=>z.id);})()")
        out['zones'] = zs
        ev("(()=>{const A=window.__JIU3D__; const zs=A.zoneInfo().island.map(z=>z.id); const t=A.v5625.startTravel(zs[1],'fight'); return t;})()")
        s.pg.wait_for_timeout(300)
        r2 = ev("""(()=>{const A=window.__JIU3D__; const V=A.v5651; const out={};
          const sw0=A.state.allySwings||0; const sp0=A.state.v5651SpinLocks||0;
          V.sim(600, 0.05);  // 30 game seconds
          out.sw=(A.state.allySwings||0)-sw0; out.spinLocks=(A.state.v5651SpinLocks||0)-sp0;
          out.travel=A.v5651.state().travel; out.lastSpin=A.state.lastV5651SpinLock||null;
          out.lastTravel=A.state.lastV5625Travel||null; out.leader=A.v5651.state().leader;
          out.casts=(A.state.v5651CastLog||[]).slice(-4); out.errs=(window.__errors||[]).slice(0,8); return out;})()""")
        out['travelFight'] = r2
        out['errs'] = list(s.errs)[:6]; out['bad'] = list(s.bad)[:6]
        print(json.dumps(out, ensure_ascii=False)[:3500])
    finally:
        s.close()
json.dump(out, open('t_spin_out.json','w'), ensure_ascii=False, indent=1)
