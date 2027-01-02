import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
OUT='verify_v5651_out.json'
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('vfyA'); ev = s.ev
        s.pg.wait_for_timeout(1200)
        out['meta'] = ev("(()=>{const A=window.__JIU3D__; const i=A.v5651.info(); return {ver:i.ver,title:i.title,badge:i.badge,errors:i.errors,v5651scripts:Array.from(document.querySelectorAll('script[src]')).filter(x=>/\\?v=5651/.test(x.getAttribute('src')||'')).length, exp:i.exp};})()")
        out['locks'] = ev("""(()=>{const A=window.__JIU3D__, V=A.v5651; const o={};
          for (const lv of [1,10,20,26,30,40]) { A.debugSetLevel(lv); const r={}; for (const mk of ['island','bridge','highway','catacomb','silver_citadel','spider_b1','cherry_path','fairy_forest','winter_field']) r[mk]=V.lockInfo(mk).locked?'LOCK':'OK'; o[lv]=r; }
          A.debugSetLevel(1); return o;})()""")
        out['actions'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(1); A.v5644.jrSet({zoneId:'gw_center', mapKey:'highway', kind:'hunt', goal:5, cur:0, done:false, claimed:false});
          o.jrTap=A.v5644.jrTap(); o.mapAfterJr=A.state.map; o.lockJr=A.state.lastV5651Lock||null;
          A.debugSetLevel(1); A.v5651.freeze(true); A.v5644.tpUV(0.5,0.60); A.v5651.sim(2,0.05);
          const P=(A.v5621().portals||[]).filter(p=>p.target); if (P[0]) { A.v5644.tpUV(P[0].u,P[0].v); A.v5651.sim(3,0.05); o.portal={target:P[0].target, map:A.state.map, lock:A.state.lastV5651Lock||null}; }
          const b0=A.state.v5651AutoWarpBlocked||0; o.autoWarpRet=A.v5651.forceAutoWarpAttempt(); A.v5651.sim(20,0.05); o.autoWarpBlocked=(A.state.v5651AutoWarpBlocked||0)-b0; o.mapAuto=A.state.map;
          return o;})()""")
        out['wheel'] = ev("""(async()=>{const A=window.__JIU3D__; const o={};
          const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
          A.debugSetLevel(1); A.v5638.openRumor(); await sleep(1300);
          const ab=document.getElementById('rwAllBtn'); if(ab) ab.click(); await sleep(500);
          const n=(A.v5638.rumorWheel()||{}).count||0; o.total=n; let lk=0, dis=0, sample='';
          for (let i=0;i<Math.min(n,58);i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||'').replace(/\\s+/g,' '); const btn=document.querySelector('#rumorWheel .jw-act'); if (/🔒 Lv\\./.test(txt)) { lk++; if (btn&&btn.disabled) dis++; if(!sample) sample=txt.slice(0,110); } }
          o.lv1Locked=lk; o.lv1Disabled=dis; o.sample=sample;
          for (let i=0;i<Math.min(n,58);i++){ A.v5638.goRumor(i); if (/🔒 Lv\\./.test(((document.getElementById('rwCard')||{}).innerText||''))) { A.v5638.rumorAct('fight', true); o.act={lastAct:A.v5638.rumorWheel().lastAct||null, lock:A.state.lastV5651Lock||null}; break; } }
          A.debugSetLevel(20); let l20=0, unv=0; for (let i=0;i<Math.min(n,58);i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||''); if (/🔒 Lv\\./.test(txt)) l20++; if (/🔒 미방문/.test(txt)) unv++; }
          o.lv20Locked=l20; o.lv20Unvisited=unv; A.v5638.closeRumor(); A.debugSetLevel(1); return o;})()""")
        out['visited'] = ev("""(async()=>{const A=window.__JIU3D__; const o={};
          const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
          A.debugSetLevel(20); A.v5639.grant({lumen:5000, teleportScrolls:9});
          o.maps0=Object.keys(A.v5651.info().visitedMaps||{});
          A.v5610.openTravelChoice('catacomb1'); o.teleBlock=A.v5610.chooseTravel('tele'); A.v5651.sim(5,0.05); o.mapAfterBlock=A.state.map; o.lastUnvisited=A.state.lastV5651Unvisited||null;
          await A.switchMap('catacomb'); await sleep(1400);
          o.mapNow=A.state.map; o.maps1=Object.keys(A.v5651.info().visitedMaps||{});
          A.debugSetLevel(20); A.v5610.openTravelChoice('sanctuary'); o.teleOk=A.v5610.chooseTravel('tele'); await sleep(900); o.mapAfterTele=A.state.map;
          return o;})()""")
        out['gfx'] = ev("""(()=>{const A=window.__JIU3D__; const o={q:A.v5651.gfx.qualities(), rt:{}};
          for (const q of ['sleep','standard','high','auto']) { A.v5651.gfx.set(q); o.rt[q]=A.v5651.gfx.runtime(); }
          A.openSettings(); o.sheetBtns=Array.from(document.querySelectorAll('#sheetBody [data-act="gfx-qual"]')).map(b=>b.dataset.q+':'+b.textContent.trim());
          o.sheetHas=((document.getElementById('sheetBody')||{}).innerText||'').indexOf('그래픽 품질')>=0;
          A.debugCloseAll && A.debugCloseAll(); A.v5651.gfx.set('auto'); return o;})()""")
        out['regen'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5651.freeze(true); A.setAuto(false); A.v5629.setPots({red:0,hi:0,clear:0,green:0}); A.v5644.setScrolls(0); A.debugSetLevel(14);
          A.v5644.tpUV(0.5,0.873); A.v5651.sim(2,0.05); A.v5644.setLeaderHP(0.40); A.v5639.setHp(0.40); A.v5651.sim(1,0.05);
          const l0=A.v5651.state().leader; A.v5651.sim(20,0.05); const l1=A.v5651.state().leader;
          o.safe=l0.safe; o.hpPctPerSec=+(((l1.hp-l0.hp)/l0.hpMax)*100).toFixed(1); o.mpPctPerSec=+(((l1.mp-l0.mp)/l0.mpMax)*100).toFixed(1);
          return o;})()""")
        out['perf_mix'] = ev("""(async()=>{const A=window.__JIU3D__; const o={};
          const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
          A.setAuto(false); A.debugNoSpawn(false); A.v5644.tpUV(0.5,0.62); A.v5651.sim(40,0.05); A.debugFillSpawns(); A.v5651.sim(150,0.05); A.debugFillSpawns(); A.v5651.sim(150,0.05);
          await sleep(2200); const p=A.v5651.info().perf; o.frame={calls:p.calls,tris:p.tris,en:p.enemies,vis:p.visibleEnemies,mixers:p.mixers};
          const waves=[];
          for (let w=0; w<3; w++) { A.debugFillSpawns(); A.v5651.sim(30,0.05); const alive=A.v5651.state().enemies; const k=A.debugKillFieldEnemies(); A.v5651.sim(80,0.05); waves.push({alive,killed:k,left:A.v5651.state().enemies,mixers:A.v5651.info().perf.mixers}); }
          o.waves=waves; o.mixEnd=A.v5651.info().perf.mixers;
          const si=A.spawnerInfo(); o.slots=si.slots.length; o.slotBad=si.slots.filter(s=>window.__JIU_V5651__.nearBlocked(s.x,s.z)).length; o.campBad=si.camps.filter(c=>window.__JIU_V5651__.nearBlocked(c.x,c.z)).length;
          return o;})()""")
        out['errsA']=list(s.errs)[:8]; out['badA']=list(s.bad)[:8]; out['errorsA']=ev("(window.__errors||[]).slice(0,8)")
    finally:
        s.close()
json.dump(out, open(OUT,'w'), ensure_ascii=False, indent=1)
print('VERIFY A DONE', list(out.keys()))
