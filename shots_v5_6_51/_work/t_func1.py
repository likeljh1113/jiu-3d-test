import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('func1'); ev = s.ev
        out['info'] = ev("window.__JIU3D__.v5651.info()")
        # ── 최소 레벨 잠금 ──
        out['locks'] = ev("""(()=>{const A=window.__JIU3D__, V=A.v5651; const res={};
          const tryLv = (lv)=>{ A.debugSetLevel(lv); const o={lv:lv};
            for (const mk of ['island','bridge','highway','catacomb','silver_citadel','spider_b1','spider_b2','cherry_path','fairy_forest','winter_field']) { const li=V.lockInfo(mk); o[mk]=li.locked?'LOCK':('OK'); }
            return o; };
          for (const lv of [1,9,10,19,20,25,26,29,30,39,40]) res[lv]=tryLv(lv);
          A.debugSetLevel(1);
          return res;})()""")
        # 차단 동작 (Lv.1)
        out['blockActions'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(1);
          o.openChoiceHw = A.v5610.openTravelChoice('gw_west','관문길');
          o.choiceOpen = (function(){ const el=document.getElementById('travelChoice'); return !!(el && !el.hidden); })();
          o.startTravelHw = A.v5625.startTravel('gw_center','fight');
          o.lastLock = A.state.lastV5651Lock || null;
          // 여정 휠 잠금 표시
          try { A.v5638.openRumor(); } catch(e) { o.rumorErr=String(e); }
          return o;})()""")
        s.pg.wait_for_timeout(1500)
        out['wheel'] = ev("""(()=>{const o={};
          const card=document.getElementById('rwCard'); o.cardText=(card?card.innerText:'').slice(0,400);
          const btns=Array.from(document.querySelectorAll('#rumorWheel .jw-act')).map(b=>({t:b.textContent.trim(),disabled:!!b.disabled}));
          o.acts=btns;
          const allBtn=document.getElementById('rwAllBtn'); if(allBtn) allBtn.click();
          return o;})()""")
        # visited stamp & teleport gating at Lv.20
        out['teleGating'] = ev("""(()=>{const A=window.__JIU3D__, V=A.v5651; const o={};
          A.debugSetLevel(20); A.v5651.freeze(true);
          A.v5639.grant({lumen:5000, teleportScrolls:9});
          // open travel choice for catacomb zone & try teleport (unvisited)
          A.v5610.openTravelChoice('catacomb1'); o.choiceOpen = (function(){ const el=document.getElementById('travelChoice'); return !!(el && !el.hidden); })();
          o.teleUnvisited = A.v5610.chooseTravel('tele');
          A.v5651.sim(10, 0.05);
          o.mapAfterUnvisited = A.state.map;
          o.lastUnvisited = A.state.lastV5651Unvisited || null;
          o.visitedMaps0 = Object.keys(A.state.map ? {} : {});
          return o;})()""")
        out['visitFlow'] = ev("""(async()=>{const A=window.__JIU3D__, V=A.v5651; const o={};
          o.visitedBefore = Object.keys(A.v5651.info().visitedMaps||{});
          // 실제 맵 전환(직접 걸어온 것과 동일: applyMap) → catacomb 방문
          await A.switchMap('catacomb'); await new Promise(r=>setTimeout(r,1500));
          o.mapNow = A.state.map; o.visitedAfter = A.v5651.info().visitedMaps;
          // 이제 순간이동 허용 확인 (같은 맵→island 로)
          A.debugSetLevel(20);
          A.v5610.openTravelChoice('sanctuary');
          o.choiceOpen2 = (function(){ const el=document.getElementById('travelChoice'); return !!(el && !el.hidden); })();
          o.teleVisited = A.v5610.chooseTravel('tele');
          await new Promise(r=>setTimeout(r,1200));
          o.mapAfterTele = A.state.map;
          return o;})()""")
        # auto warp never happens
        out['autoWarp'] = ev("""(()=>{const A=window.__JIU3D__; A.v5651.freeze(true); const o={map0:A.state.map};
          const b0=A.state.v5651AutoWarpBlocked||0; const r=A.v5651.forceAutoWarpAttempt();
          o.ret=r; o.blockedDelta=(A.state.v5651AutoWarpBlocked||0)-b0;
          A.v5651.sim(100,0.05); o.mapAfter=A.state.map; o.lastBlock=A.state.lastV5651AutoWarpBlock||null; o.ccLastAuto=A.state.ccLastAuto||null;
          return o;})()""")
        # gfx quality 4 modes
        out['gfx'] = ev("""(()=>{const A=window.__JIU3D__, V=A.v5651; const o={};
          o.qualities=V.gfx.qualities();
          for (const q of ['sleep','standard','high','auto']) { const r=V.gfx.set(q); o[q]={key:r.key,ko:r.ko,dpr:r.dpr,fpsCap:r.fpsCap,shadow:r.shadow,shadowSize:r.shadowSize,lite:r.lite,stDpr:+A.state.dpr.toFixed(2),stLite:!!A.state.lite,stCap:A.state.v5651FpsCap,shEnabled:(function(){try{return !!A.state.rendererName;}catch(e){return null;}})()}; }
          V.gfx.set('sleep'); o.sleepApplied={dpr:+A.state.dpr.toFixed(2), cap:A.state.v5651FpsCap, lite:!!A.state.lite, gfx:A.state.v5651Gfx};
          V.gfx.set('auto'); o.autoApplied={dpr:+A.state.dpr.toFixed(2), cap:A.state.v5651FpsCap, lite:!!A.state.lite, gfx:A.state.v5651Gfx};
          // settings sheet UI
          A.openSettings(); o.sheetBtns=Array.from(document.querySelectorAll('#sheetBody [data-act="gfx-qual"]')).map(b=>({q:b.dataset.q,t:b.textContent.trim(),on:b.classList.contains('on')}));
          o.sheetTxt=(document.getElementById('sheetBody').innerText||'').indexOf('그래픽 품질')>=0;
          return o;})()""")
        out['errs']=list(s.errs)[:8]; out['bad']=list(s.bad)[:8]; out['errors']=ev("(window.__errors||[]).slice(0,8)")
        print(json.dumps(out, ensure_ascii=False)[:1200])
    finally:
        s.close()
json.dump(out, open('t_func1_out.json','w'), ensure_ascii=False, indent=1)
