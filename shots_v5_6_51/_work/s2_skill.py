import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    # ── Session A: GCD + 스핀 + 싸우면서 가기 ──
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('s2a'); ev = s.ev
        s.pg.wait_for_timeout(1000)
        out['gcd'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5651.freeze(true); A.debugNoSpawn(false); A.v5647.leader.applySea({});
          const sea=A.v5646.info().seaCid;
          for (const bk of ['book_s_sea_grace_ray','book_s_new_chain_lightning','book_meteor']) o['learn_'+bk]=A.v5646.learn(sea, bk);
          o.cfg=A.v5644.skillCfgOf(sea);
          A.v5644.tpUV(0.5,0.60); A.setAuto(false); A.v5651.sim(30,0.05); A.debugFillSpawns(); A.v5651.sim(60,0.05);
          A.state.v5651CastLog=[]; A.state.lastGcdCast=null;
          const pick=(p)=>({cast:!!p.castSkill, id:p.skillId, nm:p.skillName, gcdUntil:p.gcdUntil==null?null:+p.gcdUntil.toFixed(2), t:+p.gameT.toFixed(2)});
          o.p1=pick(A.v5651.probeCast(sea,{clearGcd:true}));
          o.p2=pick(A.v5651.probeCast(sea,{keepCd:true}));
          o.p3_immediate=pick(A.v5651.probeCast(sea,{keepCd:true}));
          A.v5651.sim(10,0.05); o.p4_0p5s=pick(A.v5651.probeCast(sea,{keepCd:true}));
          A.v5651.sim(12,0.05); o.p5_1p1s=pick(A.v5651.probeCast(sea,{keepCd:true}));
          o.p6_immediate=pick(A.v5651.probeCast(sea,{keepCd:true}));
          A.v5651.sim(21,0.05); o.p7_1p05s=pick(A.v5651.probeCast(sea,{keepCd:true}));
          o.log=(A.state.v5651CastLog||[]).map(c=>({t:+c.at.toFixed(2), id:c.skillId, rank:c.rank, surv:c.surv, ign:c.ignoredGcd, until:c.gcdUntil==null?null:+c.gcdUntil.toFixed(2)}));
          return o;})()""")
        # 스핀 락온 실전 + 싸우면서 가기 전방 6.5wu
        out['combat'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5644.tpUV(0.5,0.60); A.setAuto(true); A.debugNoSpawn(false); A.debugFillSpawns(); A.v5651.sim(120,0.05);
          const sw0=A.state.allySwings||0; A.v5651.sim(300,0.05);
          o.autoHunt={swings:(A.state.allySwings||0)-sw0, spinLocks:A.state.v5651SpinLocks||0, localPaths:A.state.v5651LocalPaths||0, leader:A.v5651.state().leader};
          const sw1=A.state.allySwings||0; const L=A.v5651.state().leader;
          o.arm=A.v5651.spin.armLeader(0.7); A.v5651.sim(14,0.05);
          o.afterArm={swings:(A.state.allySwings||0)-sw1, lockT:A.v5651.state().leader.lockT, dist:A.v5651.state().leader.tgtDist, attackT:A.v5651.state().leader.attackT};
          // 싸우면서 가기
          A.setAuto(false); A.v5644.tpUV(0.5,0.72); A.v5625.stopTravel();
          const r=A.v5625.startTravel('waterfall','fight'); o.travelStart=r?{ok:r.ok,zone:r.zoneId}:null;
          A.v5651.sim(2,0.05); o.percept=A.state.lastV5644Percept||null;
          const sw2=A.state.allySwings||0; const sp2=A.state.v5651SpinLocks||0; let T=null;
          for(let i=0;i<700;i++){ A.v5651.sim(1,0.05); T=A.v5625.travel(); if(!T||!T.active) break; if(i%20===0) A.debugFillSpawns(); }
          o.travel={swings:(A.state.allySwings||0)-sw2, spinLocks:(A.state.v5651SpinLocks||0)-sp2, last:A.state.lastV5625Travel||null};
          return o;})()""")
        out['errsA']=list(s.errs)[:6]; out['badA']=list(s.bad)[:6]; out['errorsA']=ev("(window.__errors||[]).slice(0,6)")
    finally:
        s.close()
    # ── Session B: 5속성 3D 정령 ──
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('s2b'); ev = s.ev
        s.pg.wait_for_timeout(1000)
        out['elem'] = ev("""(async()=>{const A=window.__JIU3D__; const o={sp:[]};
          A.v5651.freeze(true); A.setAuto(false); A.debugNoSpawn(false); A.v5647.leader.applySea({});
          const sea=A.v5646.info().seaCid;
          o.learnSpirit=A.v5646.learn(sea,'book_s_spirit_summon');
          o.load=await A.v5646.loadSpiritModel();
          for (const el of ['fire','lightning','frost','holy','dark']) {
            A.v5646.setElement(sea, el);
            let fs=A.v5646.forceSpirit(sea);
            if (fs && fs.loading) { await new Promise(r=>setTimeout(r,500)); fs=A.v5646.forceSpirit(sea); }
            A.v5651.sim(10,0.05);
            const sps=A.v5646.spirits()||[]; const cur=sps.filter(s=>s.el===el)[0]||{};
            o.sp.push({el:el, ok:!!fs.ok, kind:fs.kind||cur.kind||null, alive:cur.alive===true, unitId:fs.unitId||null, modelKey:cur.modelKey||null, spKeys:Object.keys(cur).slice(0,20)});
            await new Promise(r=>setTimeout(r,120));
          }
          o.infoSpirits=A.v5651.info().spirits;
          o.models={}; for (const k of ['elem_fire','elem_bolt','elem_frost','elem_holy','elem_dark']) o.models[k]=!!(A.state.loaded&&A.state.loaded[k]);
          o.err=(window.__errors||[]).slice(0,6); return o;})()""")
        out['errsB']=list(s.errs)[:6]; out['badB']=list(s.bad)[:6]; out['errorsB']=ev("(window.__errors||[]).slice(0,6)")
    finally:
        s.close()
json.dump(out, open('s2_skill_out.json','w'), ensure_ascii=False, indent=1)
print('S2 DONE')
