import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('rg2'); ev=s.ev
        s.pg.wait_for_timeout(1200)
        r=ev("""(()=>{const A=window.__JIU3D__; const o={steps:[]};
          A.v5651.freeze(true); A.setAuto(false); A.v5629.setPots({red:0,hi:0,clear:0,green:0}); A.v5644.setScrolls(0);
          A.v5644.tpUV(0.5,0.873); A.v5651.sim(2,0.05); A.v5644.setLeaderHP(0.10); A.v5639.setHp(0.10); A.v5651.sim(1,0.05);
          let l=A.v5651.state().leader; o.s0={hp:l.hp,mp:l.mp,hpMax:l.hpMax,safe:l.safe,ar:A.v5651.ar().phase,cd:A.v5651.ar().cd};
          for(let i=0;i<12;i++){ A.v5651.sim(1,0.05); l=A.v5651.state().leader; o.steps.push({hp:l.hp,mp:l.mp,ar:A.v5651.ar().phase, pots:JSON.parse(JSON.stringify(A.v5629.info().pots||{})), potUse:A.state.lastPotUse||null, retHeal:A.state.lastV5651ReturnHeal||null}); }
          o.save=A.v5651.info().gfxChoice; o.town=A.state.lastTownRegen; return o;})()""")
        print(json.dumps(r,ensure_ascii=False)[:2400])
    finally:
        s.close()
