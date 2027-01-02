import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('func2b'); ev = s.ev
        # ── A) 마을 20%/s 회복 (물약 0 · 자동 OFF) ──
        out['regen'] = ev("""(()=>{const A=window.__JIU3D__; A.v5651.freeze(true);
          A.setAuto(false); A.v5629.setPots({red:0,hi:0,clear:0,green:0});
          A.v5644.tpUV(0.5,0.873); A.v5651.sim(2,0.05);
          const st0=A.v5651.state().leader;
          A.v5644.setLeaderHP(0.10); // hp 10%
          // mp 낮추기: v5639.setHp 은 hp 만? 별도: 스킬 1회 강제로 mp 소모
          A.v5639.setHp(0.10);
          A.v5651.sim(1,0.05);
          const l0=A.v5651.state().leader; const o={safe0:l0.safe, before:{hp:l0.hp,mp:l0.mp,hpMax:l0.hpMax,mpMax:l0.mpMax}};
          A.v5651.sim(30,0.05);  // 1.5s
          const l1=A.v5651.state().leader; o.after1p5={hp:l1.hp,mp:l1.mp};
          o.hpPct=( (l1.hp-l0.hp)/l0.hpMax*100 ).toFixed(1); o.mpPct=((l1.mp-l0.mp)/l0.mpMax*100).toFixed(1);
          A.v5651.sim(100,0.05); const l2=A.v5651.state().leader; o.after6s5={hp:l2.hp,mp:l2.mp,hpMax:l2.hpMax,mpMax:l2.mpMax};
          o.townRegen=A.state.lastTownRegen||null;
          return o;})()""")
        # ── B) 싸우면서 가기 — 전방 6.5wu/75° 교전 실측 (percept d 최대) ──
        out['travel'] = ev("""(()=>{const A=window.__JIU3D__; const o={maxD:0, maxCos:0, fights:0};
          A.debugSetLevel(14); A.v5639.grant({lumen:5000,pots:{red:99,hi:99,clear:50,green:50}}); A.v5644.setScrolls(0);
          A.v5644.tpUV(0.5,0.70); A.setAuto(false); A.debugFillSpawns();
          A.v5651.sim(2,0.05);
          const zs=['waterfall','goblin_cave','west_coast','ruins','mushroom','fairy_falls','north_meadow','orc_forest','bridge_meadow','kobold'];
          const r=A.v5625.startTravel('kobold','fight'); o.start=r?{ok:r.ok,zone:r.zoneId,kind:r.kind}:null;
          const sw0=A.state.allySwings||0; let T=null;
          for (let i=0;i<900;i++){ A.v5651.sim(1,0.05); const P=A.state.lastV5644Percept; if (P && P.tgt && P.d>o.maxD) o.maxD=P.d; T=A.v5625.travel(); if (T && !T.active) break; }
          o.swings=(A.state.allySwings||0)-sw0; o.spinLocks=A.state.v5651SpinLocks||0; o.lastTravel=A.state.lastV5625Travel||null;
          o.travelNow=T?{active:T.active,fights:T.fights,zone:T.zoneId}:null; o.leader=A.v5651.state().leader;
          return o;})()""")
        # ── C) 팔로워 도로 안쪽 추종 샘플 ──
        out['foll'] = ev("""(()=>{const A=window.__JIU3D__; const o={n:0, leadRoad:0, allRoad:0, follRoad:0, follN:0, maxLat:0, samples:[]};
          A.v5644.tpUV(0.5,0.86); A.v5651.sim(5,0.05);
          const r=A.v5625.startTravel('bridge_meadow','fight'); o.start=r?{ok:r.ok,zone:r.zoneId}:null;
          for (let i=0;i<400;i++){ A.v5651.sim(1,0.05); const T=A.v5625.travel(); if (!T || !T.active) break;
            if (i%5) continue; const P=A.v5644.party(); const L=P.find(p=>p.isLeader); if(!L) continue;
            const lr=A.v5651.roadAt(L.x,L.z); o.n++;
            if (lr===1||lr===3) { o.leadRoad++; let allr=true; for (const m of P){ if(m.isLeader||!m.alive) continue; const rv=A.v5651.roadAt(m.x,m.z); o.follN++; if(rv===1||rv===3) o.follRoad++; else allr=false; const lat=Math.hypot(m.x-L.x,m.z-L.z); if(lat>o.maxLat) o.maxLat=+lat.toFixed(2); } if(allr) o.allRoad++; if(o.samples.length<6) o.samples.push({lx:L.x,lz:L.z,lv:lr,f:P.filter(p=>!p.isLeader).map(p=>({x:p.x,z:p.z,v:A.v5651.roadAt(p.x,p.z)}))}); }
          }
          o.lastTravel=A.state.lastV5625Travel||null; return o;})()""")
        # ── D) 스폰 마진 — 슬롯들 nearBlocked 0 ──
        out['spawn'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          const si=A.spawnerInfo(); o.map=si.map; o.zone=si.zoneId; o.slots=si.slots.length; o.alive=si.aliveSlots;
          o.bad=A.spawnerInfo().slots.filter(s=>window.__JIU_V5651__.nearBlocked(s.x,s.z)).map(s=>({x:+s.x.toFixed(2),z:+s.z.toFixed(2),kind:s.kind}));
          o.camps=A.spawnerInfo().camps.filter(c=>window.__JIU_V5651__.nearBlocked(c.x,c.z)).length;
          o.maskBad=A.spawnerInfo().slots.filter(s=>s.mask!==1).length;
          return o;})()""")
        out['errs']=list(s.errs)[:8]; out['bad']=list(s.bad)[:8]; out['errors']=ev("(window.__errors||[]).slice(0,8)")
    finally:
        s.close()
json.dump(out, open('t_func2b_out.json','w'), ensure_ascii=False, indent=1)
print('OK')
