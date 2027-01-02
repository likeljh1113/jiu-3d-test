import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
OUT='verify_v5651_out.json'
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
srv = start_server(8998)
with sync_playwright() as pw:
    # ── B1: 포탈 잠금(단독) + 세아 GCD/스핀/전방 교전 ──
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('vfyB1'); ev = s.ev
        s.pg.wait_for_timeout(1000)
        out['portal_lock'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(1); A.v5651.freeze(true); A.v5644.tpUV(0.5,0.60); A.v5651.sim(3,0.05);
          const P=(A.v5621().portals||[]).filter(p=>p.target);
          if (P[0]) { A.v5644.tpUV(P[0].u,P[0].v); A.v5651.sim(4,0.05); o.target=P[0].target; o.map=A.state.map; o.lock=A.state.lastV5651Lock||null; }
          return o;})()""")
        out['gcd'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5651.freeze(true); A.debugNoSpawn(false); A.v5647.leader.applySea({});
          const sea=A.v5646.info().seaCid;
          for (const bk of ['book_s_sea_grace_ray','book_s_new_chain_lightning','book_meteor']) o['learn_'+bk]=(A.v5646.learn(sea, bk)||{}).ok;
          A.v5646.setCompLv(sea, 40);
          o.cfg=A.v5644.skillCfgOf(sea).order; o.ranks=A.v5651.gcd.rankOf(['sea_grace_ray','new_chain_lightning','meteor','main']);
          A.v5644.tpUV(0.5,0.60); A.setAuto(false); A.v5651.sim(30,0.05); A.debugFillSpawns(); A.v5651.sim(60,0.05);
          A.state.v5651CastLog=[]; A.state.lastGcdCast=null;
          const pick=(p)=>({cast:!!p.castSkill, id:p.skillId, gcdUntil:p.gcdUntil==null?null:+p.gcdUntil.toFixed(2), t:+p.gameT.toFixed(2)});
          o.p1_survival=pick(A.v5651.probeCast(sea,{clearGcd:true}));
          o.p2_legend=pick(A.v5651.probeCast(sea,{keepCd:true}));
          o.p3_imm=pick(A.v5651.probeCast(sea,{keepCd:true}));
          A.v5651.sim(10,0.05); o.p4_0p5s=pick(A.v5651.probeCast(sea,{keepCd:true}));
          A.v5651.sim(12,0.05); o.p5_1p1s=pick(A.v5651.probeCast(sea,{keepCd:true}));
          o.p6_imm=pick(A.v5651.probeCast(sea,{keepCd:true}));
          o.log=(A.state.v5651CastLog||[]).map(c=>({t:+c.at.toFixed(2), id:c.skillId, rank:c.rank, surv:c.surv, until:c.gcdUntil==null?null:+c.gcdUntil.toFixed(2)}));
          return o;})()""")
        out['combat'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5644.tpUV(0.5,0.60); A.setAuto(true); A.debugNoSpawn(false); A.debugFillSpawns(); A.v5651.sim(120,0.05);
          const sw0=A.state.allySwings||0; A.v5651.sim(300,0.05);
          o.autoHunt={swings:(A.state.allySwings||0)-sw0, spinLocks:A.state.v5651SpinLocks||0, localPaths:A.state.v5651LocalPaths||0};
          const sw1=A.state.allySwings||0; o.arm=A.v5651.spin.armLeader(0.7); A.v5651.sim(14,0.05); o.armSwings=(A.state.allySwings||0)-sw1;
          A.setAuto(false); A.v5644.tpUV(0.5,0.72); A.v5625.stopTravel();
          const r=A.v5625.startTravel('waterfall','fight'); o.travelStart=r?{ok:r.ok,zone:r.zoneId}:null;
          A.v5651.sim(2,0.05); o.percept=A.state.lastV5644Percept||null;
          let maxD=0; const sw2=A.state.allySwings||0; const sp2=A.state.v5651SpinLocks||0;
          for(let i=0;i<700;i++){ A.v5651.sim(1,0.05); const P=A.state.lastV5644Percept; if (P && P.tgt && P.d>maxD) maxD=P.d; const T=A.v5625.travel(); if(!T||!T.active) break; if(i%20===0) A.debugFillSpawns(); }
          o.travel={swings:(A.state.allySwings||0)-sw2, spinLocks:(A.state.v5651SpinLocks||0)-sp2, maxD:+maxD.toFixed(2)};
          // 팔로워 도로 안쪽
          A.v5644.tpUV(0.5,0.90); A.v5651.sim(20,0.05); A.setAuto(false);
          const r2=A.v5625.startTravel('north_meadow','fight'); o.follStart=r2?{ok:r2.ok}:null;
          const fs={n:0,leadRoad:0,follN:0,follRoad:0};
          for(let i=0;i<600;i++){ A.v5651.sim(1,0.05); const T=A.v5625.travel(); if(!T||!T.active) break; if(i%4) continue; const P=A.v5644.party(); const L=P.find(p=>p.isLeader); if(!L) continue; const lr=A.v5651.roadAt(L.x,L.z);
            if (lr===1||lr===3) { fs.leadRoad++; for (const m of P){ if(m.isLeader||!m.alive) continue; const rv=A.v5651.roadAt(m.x,m.z); fs.follN++; if(rv===1||rv===3) fs.follRoad++; } } fs.n++; }
          o.follower=fs; return o;})()""")
        out['errsB1']=list(s.errs)[:6]; out['badB1']=list(s.bad)[:6]; out['errorsB1']=ev("(window.__errors||[]).slice(0,6)")
    finally:
        s.close()
    # ── B2: 5속성 3D 정령 ──
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('vfyB2'); ev = s.ev
        s.pg.wait_for_timeout(1000)
        out['elem'] = ev("""(async()=>{const A=window.__JIU3D__; const o={sp:[]};
          A.v5651.freeze(true); A.setAuto(false); A.debugNoSpawn(false); A.v5647.leader.applySea({});
          const sea=A.v5646.info().seaCid;
          o.learnSpirit=(A.v5646.learn(sea,'book_s_spirit_summon')||{}).ok;
          o.load=await A.v5646.loadSpiritModel();
          for (const el of ['fire','lightning','frost','holy','dark']) {
            A.v5646.setElement(sea, el); let fs=A.v5646.forceSpirit(sea);
            if (fs && fs.loading) { await new Promise(r=>setTimeout(r,500)); fs=A.v5646.forceSpirit(sea); }
            A.v5651.sim(10,0.05);
            o.sp.push({el:el, ok:!!fs.ok, kind:fs.kind||null});
            await new Promise(r=>setTimeout(r,100));
          }
          o.models={}; for (const k of ['elem_fire','elem_bolt','elem_frost','elem_holy','elem_dark']) o.models[k]=!!(A.state.loaded&&A.state.loaded[k]);
          o.err=(window.__errors||[]).slice(0,6); return o;})()""")
        out['errsB2']=list(s.errs)[:6]; out['badB2']=list(s.bad)[:6]; out['errorsB2']=ev("(window.__errors||[]).slice(0,6)")
    finally:
        s.close()
json.dump(out, open(OUT,'w'), ensure_ascii=False, indent=1)
print('VERIFY B DONE')
