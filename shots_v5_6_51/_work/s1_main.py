import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('s1main'); ev = s.ev
        out['boot'] = { 'errs': list(s.errs)[:6], 'bad': list(s.bad)[:6] }
        out['reqv'] = ev("Array.from(document.querySelectorAll('script[src]')).map(x=>x.getAttribute('src')).filter(x=>/v=5651/.test(x)).length")
        out['base'] = ev("window.__JIU3D__.v5651.info()")
        s.pg.wait_for_timeout(1500)
        # gfx 4단
        out['gfx'] = ev("""(()=>{const A=window.__JIU3D__; const o={q:A.v5651.gfx.qualities(), rt:{}};
          for (const q of ['sleep','standard','high','auto']) { A.v5651.gfx.set(q); o.rt[q]=A.v5651.gfx.runtime(); }
          A.v5651.gfx.set('auto'); return o;})()""")
        # 마을 20%/s
        out['regen'] = ev("""(()=>{const A=window.__JIU3D__; A.v5651.freeze(true); A.setAuto(false);
          A.v5629.setPots({red:0,hi:0,clear:0,green:0}); A.v5644.setScrolls(0);
          A.v5644.tpUV(0.5,0.873); A.v5651.sim(2,0.05); A.v5644.setLeaderHP(0.10); A.v5639.setHp(0.10); A.v5651.sim(1,0.05);
          const l0=A.v5651.state().leader; A.v5651.sim(10,0.05); const l1=A.v5651.state().leader;
          return {safe:l0.safe, before:{hp:l0.hp,mp:l0.mp,hpMax:l0.hpMax,mpMax:l0.mpMax}, after10f:{hp:l1.hp,mp:l1.mp}, hpPctPerSec:+(((l1.hp-l0.hp)/l0.hpMax)/0.5*100).toFixed(1), mpPctPerSec:+(((l1.mp-l0.mp)/l0.mpMax)/0.5*100).toFixed(1)};})()""")
        # 자동 워프 금지 + 여정/월드맵 잠금
        out['autoWarp'] = ev("""(()=>{const A=window.__JIU3D__; const o={}; o.map0=A.state.map;
          const b0=A.state.v5651AutoWarpBlocked||0; o.ret=A.v5651.forceAutoWarpAttempt();
          A.debugSetLevel(1); A.v5644.jrSet({zoneId:'gw_center', mapKey:'highway', kind:'hunt', goal:5, cur:0, done:false, claimed:false});
          o.jrTap=A.v5644.jrTap(); A.v5651.sim(50,0.05);
          o.blockedDelta=(A.state.v5651AutoWarpBlocked||0)-b0; o.map1=A.state.map; o.lastLock=A.state.lastV5651Lock||null; return o;})()""")
        # 여정 휠 잠금 UI
        out['wheel'] = ev("""(async()=>{const A=window.__JIU3D__; const o={lv1:{locked:0, sample:[], total:0}};
          A.debugSetLevel(1); A.v5638.openRumor(); await new Promise(r=>setTimeout(r,1400));
          const n=(A.v5638.rumorWheel()||{}).count||0; o.total=n;
          for (let i=0;i<n;i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||'').replace(/\\s+/g,' '); const btn=document.querySelector('#rumorWheel .jw-act');
            if (/🔒 Lv\\./.test(txt)) { o.lv1.locked++; if (o.lv1.sample.length<3) o.lv1.sample.push({i,txt:txt.slice(0,170),disabled:!!(btn&&btn.disabled)}); } }
          // 잠긴 항목에 행동 시도 → 차단
          for (let i=0;i<n;i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||''); if (/🔒 Lv\\./.test(txt)) { A.v5638.rumorAct('fight', true); o.lv1.act={lastAct:A.v5638.rumorWheel().lastAct||null, lock:A.state.lastV5651Lock||null, map:A.state.map}; break; } }
          A.debugSetLevel(20); let lv20=0; for (let i=0;i<n;i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||''); if (/🔒 Lv\\./.test(txt)) lv20++; }
          o.lv20locked=lv20; A.v5638.closeRumor(); A.debugSetLevel(1);
          return o;})()""")
        # 발도장: 미방문 순간이동 차단 → 방문 후 허용
        out['visited'] = ev("""(async()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(20); A.v5639.grant({lumen:5000, teleportScrolls:9});
          o.vis0=Object.keys(A.v5651.info().visitedMaps||{});
          A.v5610.openTravelChoice('catacomb1'); o.teleBlock=A.v5610.chooseTravel('tele'); A.v5651.sim(5,0.05); o.mapAfterBlock=A.state.map;
          o.lastUnvisited=A.state.lastV5651Unvisited||null;
          await A.switchMap('catacomb'); await new Promise(r=>setTimeout(r,1500));
          o.mapNow=A.state.map; o.vis1=Object.keys(A.v5651.info().visitedMaps||{});
          A.debugSetLevel(20); A.v5610.openTravelChoice('sanctuary'); o.teleOk=A.v5610.chooseTravel('tele'); await new Promise(r=>setTimeout(r,1000));
          o.mapAfterTele=A.state.map; return o;})()""")
        # 대륙 포탈 잠금
        out['portal'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(1); A.v5651.freeze(true); A.v5644.tpUV(0.5,0.60); A.v5651.sim(2,0.05);
          const P=(A.v5621().portals||[]); const tg=P.filter(p=>p.target)[0];
          if (tg) { A.v5644.tpUV(tg.u,tg.v); A.v5651.sim(3,0.05); o.target=tg.target; o.mapAfter=A.state.map; o.lock=A.state.lastV5651Lock||null; }
          return o;})()""")
        # perf: 시야 컷 · draw call · 믹서 누수 · 스폰 마진
        out['perf'] = ev("""(async()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(14); A.debugNoSpawn(false); A.v5639.grant({lumen:5000,pots:{red:99,hi:99,clear:50,green:50}}); A.v5644.setScrolls(0);
          A.setAuto(true); A.v5644.tpUV(0.5,0.62); A.v5651.sim(60,0.05); A.debugFillSpawns(); A.v5651.sim(150,0.05); A.debugFillSpawns(); A.v5651.sim(150,0.05);
          o.enemies=A.v5651.state().enemies; o.mix0=A.v5651.info().perf.mixers;
          await new Promise(r=>setTimeout(r,2600));
          const p1=A.v5651.info().perf; o.frame1={calls:p1.calls, tris:p1.tris, vis:p1.visibleEnemies, en:p1.enemies, mixers:p1.mixers};
          const si=A.spawnerInfo(); o.slots=si.slots.length; o.slotBad=si.slots.filter(s=>window.__JIU_V5651__.nearBlocked(s.x,s.z)).length; o.campBad=si.camps.filter(c=>window.__JIU_V5651__.nearBlocked(c.x,c.z)).length; o.maskBad=si.slots.filter(s=>s.mask!==1).length;
          const waves=[];
          for (let w=0; w<3; w++) { A.debugFillSpawns(); A.v5651.sim(40,0.05); const alive=A.v5651.state().enemies; const k=A.debugKillFieldEnemies(); A.v5651.sim(80,0.05); waves.push({alive, killed:k, left:A.v5651.state().enemies, mixers:A.v5651.info().perf.mixers}); }
          o.waves=waves; o.mixEnd=A.v5651.info().perf.mixers;
          return o;})()""")
        out['errs']=list(s.errs)[:8]; out['bad']=list(s.bad)[:8]; out['errors']=ev("(window.__errors||[]).slice(0,8)")
    finally:
        s.close()
json.dump(out, open('s1_main_out.json','w'), ensure_ascii=False, indent=1)
print('S1 DONE')
