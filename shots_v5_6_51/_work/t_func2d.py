import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('func2d'); ev = s.ev
        s.pg.wait_for_timeout(1500)
        out['follAdd'] = ev("(()=>{const A=window.__JIU3D__; return A.v5651.debugAddFollowers(2);})()")
        s.pg.wait_for_timeout(3000)
        out['party'] = ev("(()=>{const A=window.__JIU3D__; return A.v5644.party().map(p=>({name:p.name,isLeader:p.isLeader,alive:p.alive}));})()")
        # spawn + travel percept
        out['travel'] = ev("""(()=>{const A=window.__JIU3D__; const o={percepts:[], maxD:0};
          A.v5651.freeze(true); A.debugNoSpawn(false); A.debugSetLevel(14); A.v5639.grant({lumen:5000,pots:{red:99,hi:99,clear:50,green:50}}); A.v5644.setScrolls(0);
          A.v5644.tpUV(0.5,0.62); A.setAuto(true); A.v5651.sim(40,0.05); A.debugFillSpawns(); A.v5651.sim(150,0.05);
          const si=A.spawnerInfo(); o.spawnSlots=si.slots.length; o.spawnAlive=si.aliveSlots; o.spawnMap=si.map; o.spawnZone=si.zoneId;
          o.spawnBad=si.slots.filter(s=>window.__JIU_V5651__.nearBlocked(s.x,s.z)).length; o.spawnMaskBad=si.slots.filter(s=>s.mask!==1).length;
          o.campBad=si.camps.filter(c=>window.__JIU_V5651__.nearBlocked(c.x,c.z)).length;
          A.setAuto(false);
          const r=A.v5625.startTravel('waterfall','fight'); o.start=r?{ok:r.ok,zone:r.zoneId}:null;
          const sw0=A.state.allySwings||0;
          for (let i=0;i<700;i++){ A.v5651.sim(1,0.05); const P=A.state.lastV5644Percept; if (P){ if (P.tgt && P.d>o.maxD){o.maxD=P.d; o.maxAt=i;} if (o.percepts.length<10 && P.tgt) o.percepts.push({fwd:P.fwd,back:P.back,tgt:P.tgt,d:P.d}); }
            const T=A.v5625.travel(); if (!T || !T.active) break; if (i%20===0) A.debugFillSpawns(); }
          o.swings=(A.state.allySwings||0)-sw0; o.spinLocks=A.state.v5651SpinLocks||0; o.lastTravel=A.state.lastV5625Travel||null;
          return o;})()""")
        # follower road-inside samples (travel long distance)
        out['foll'] = ev("""(()=>{const A=window.__JIU3D__; const o={n:0,leadRoad:0,follN:0,follRoad:0,maxLat:0,samples:[]};
          A.v5644.tpUV(0.5,0.90); A.v5651.sim(20,0.05);
          const r=A.v5625.startTravel('north_meadow','fight'); o.start=r?{ok:r.ok,zone:r.zoneId}:null;
          for (let i=0;i<600;i++){ A.v5651.sim(1,0.05); const T=A.v5625.travel(); if (!T || !T.active) break;
            if (i%4) continue; const P=A.v5644.party(); const L=P.find(p=>p.isLeader); if(!L) continue;
            const lr=A.v5651.roadAt(L.x,L.z); o.n++;
            if (lr===1||lr===3) { o.leadRoad++; for (const m of P){ if(m.isLeader||!m.alive) continue; const rv=A.v5651.roadAt(m.x,m.z); o.follN++; if(rv===1||rv===3) o.follRoad++; const lat=Math.hypot(m.x-L.x,m.z-L.z); if(lat>o.maxLat) o.maxLat=+lat.toFixed(2); } if(o.samples.length<5) o.samples.push({L:[L.x,L.z], lv:lr, f:P.filter(p=>!p.isLeader).map(p=>({d:+Math.hypot(p.x-L.x,p.z-L.z).toFixed(2), v:A.v5651.roadAt(p.x,p.z)}))}); }
          }
          o.lastTravel=A.state.lastV5625Travel||null; return o;})()""")
        out['errs']=list(s.errs)[:8]; out['bad']=list(s.bad)[:8]; out['errors']=ev("(window.__errors||[]).slice(0,8)")
        print(json.dumps(out,ensure_ascii=False)[:3000])
    finally:
        s.close()
json.dump(out, open('t_func2d_out.json','w'), ensure_ascii=False, indent=1)
