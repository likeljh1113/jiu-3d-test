import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('func4'); ev = s.ev
        s.pg.wait_for_timeout(1200)
        out['gcd'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5651.freeze(true); A.debugNoSpawn(false);
          A.v5647.leader.applySea({});
          const sea=A.v5646.info().seaCid;
          for (const bk of ['book_s_sea_grace_ray','book_s_new_chain_lightning','book_meteor']) o[bk]=A.v5646.learn(sea, bk);
          o.cfg=A.v5644.skillCfgOf(sea);
          o.ranks=A.v5651.gcd.rankOf(['sea_grace_ray','new_chain_lightning','meteor']);
          A.v5644.tpUV(0.5,0.60); A.v5651.sim(30,0.05); A.debugFillSpawns(); A.v5651.sim(30,0.05); A.setAuto(false);
          A.state.v5651CastLog=[]; A.state.lastGcdCast=null;
          // 모두 쿨 0으로
          o.p1=A.v5651.probeCast(sea,{clearGcd:true});
          o.p2=A.v5651.probeCast(sea);
          A.v5651.sim(10,0.05); o.p3=A.v5651.probeCast(sea);
          A.v5651.sim(11,0.05); o.p4=A.v5651.probeCast(sea);
          o.p5=A.v5651.probeCast(sea);
          A.v5651.sim(21,0.05); o.p6=A.v5651.probeCast(sea);
          A.v5651.sim(21,0.05); o.p7=A.v5651.probeCast(sea);
          o.p7b=A.v5651.probeCast(sea);
          o.log=(A.state.v5651CastLog||[]).map(c=>({t:c.at, id:c.skillId, nm:c.skillName, rank:c.rank, surv:c.surv, ign:c.ignoredGcd, until:c.gcdUntil}));
          return o;})()""")
        out['elem'] = ev("""(async()=>{const A=window.__JIU3D__; const o={sp:[]};
          A.setAuto(false);
          const sea=A.v5646.info().seaCid;
          o.learnSpirit=A.v5646.learn(sea,'book_s_spirit_summon');
          o.load=await A.v5646.loadSpiritModel();
          const map={fire:'fire', bolt:'lightning', frost:'frost', holy:'holy', dark:'dark'};
          for (const el of ['fire','lightning','frost','holy','dark']) {
            A.v5646.setElement(sea, el);
            let fs=A.v5646.forceSpirit(sea);
            if (fs && fs.loading) { await new Promise(r=>setTimeout(r,400)); fs=A.v5646.forceSpirit(sea); }
            const sps=A.v5646.spirits()||[]; const cur=sps.filter(s=>s.el===el)[0]||null;
            o.sp.push({el:el, fs:fs, sp:cur?Object.keys(cur).reduce((a,k)=>{const v=cur[k]; if(typeof v!=='object') a[k]=v; return a;},{}):null});
            await new Promise(r=>setTimeout(r,100));
          }
          o.infoSpirits=A.v5651.info().spirits;
          o.cfgEl=A.v5646.cfg().EL_MODELS;
          return o;})()""")
        out['wheel'] = ev("""(async()=>{const A=window.__JIU3D__; const o={locked:[], unv:[]};
          A.debugSetLevel(1); A.v5638.openRumor();
          await new Promise(r=>setTimeout(r,1500));
          const n=(A.v5638.rumorWheel()||{}).count||0; o.count=n;
          for (let i=0;i<n;i++){ A.v5638.goRumor(i); const card=document.getElementById('rwCard'); const txt=(card?card.innerText:'').replace(/\\s+/g,' ').slice(0,200); if (/🔒/.test(txt)) o.locked.push({i:i, txt:txt, disabled: !!(document.querySelector('#rumorWheel .jw-act')||{}).disabled}); }
          o.lockedN=o.locked.length; o.first=o.locked[0]||null;
          if (o.locked.length) { A.v5638.goRumor(o.locked[0].i); A.v5638.rumorAct('fight', true); o.actBlocked={lastAct:A.v5638.rumorWheel().lastAct||null, lock:A.state.lastV5651Lock||null, map:A.state.map}; }
          // Lv.20 → highway 잠금 해제되는지 (잠긴 항목 중 Lv.10 필요면 해제)
          A.debugSetLevel(20); A.v5638.goRumor(o.locked.length?o.locked[0].i:0);
          o.at20={txt:(document.getElementById('rwCard')||{}).innerText.slice(0,120)};
          A.v5638.closeRumor();
          return o;})()""")
        out['errs']=list(s.errs)[:8]; out['bad']=list(s.bad)[:8]; out['errors']=ev("(window.__errors||[]).slice(0,8)")
    finally:
        s.close()
json.dump(out, open('t_func4_out.json','w'), ensure_ascii=False, indent=1)
print('DONE')
