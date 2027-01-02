import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
def run_case(pw, name, lumen, lv=14, uv=(0.5,0.80)):
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot(name); ev = s.ev
        s.pg.wait_for_timeout(1000)
        r = ev("""(async()=>{
          const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
          const A=window.__JIU3D__; const o={events:[]};
          A.v5651.freeze(true); A.debugNoSpawn(false); A.debugSetLevel(%d);
          A.v5629.setPots({red:0,hi:0,clear:0,green:0}); A.v5644.setScrolls(0);
          A.v5639.grant({lumen:%d}); A.v5644.tpUV(%f,%f); A.v5651.sim(3,0.05);
          A.setAuto(true); A.v5644.setLeaderHP(0.20); A.v5639.setHp(0.20); A.v5651.arReset();
          o.start={lead:A.v5651.state().leader, ar:A.v5651.ar()};
          for (let k=0;k<40;k++){
            A.v5651.sim(20,0.05); await sleep(60);
            const ar=A.v5651.ar();
            if (ar.data && ar.data.events && ar.data.events.some(e=>e.type==='return_map'||e.type==='back')) break;
            if (ar.phase==='idle' && ar.data) break;
          }
          await sleep(400);
          const ar=A.v5651.ar();
          o.end={phase:ar.phase, cd:ar.cd, active:ar.active, endReason:ar.endReason, data:ar.data?{townId:ar.data.townId, huntWorld:ar.data.huntWorld, bought:ar.data.potBought, sbought:ar.data.scrollBought, events:(ar.data.events||[]).map(e=>e.type+(e.walkBack?'(walk)':'')+(e.skipped?'':''))}:null};
          o.leaderAfter=A.v5651.state().leader;
          o.perf=A.v5651.info().perf; o.autoMove=(A.state.autoMoveTarget||null); o.err=(window.__errors||[]).slice(0,6);
          return o;})()""" % (lv, lumen, uv[0], uv[1]))
        out[name] = r
        out[name+'_errs'] = list(s.errs)[:6]
    finally:
        s.close()
with sync_playwright() as pw:
    run_case(pw, 'ar_rich', 3000)
    run_case(pw, 'ar_broke', 0)
json.dump(out, open('s3_ar_out.json','w'), ensure_ascii=False, indent=1)
print('S3 DONE')
