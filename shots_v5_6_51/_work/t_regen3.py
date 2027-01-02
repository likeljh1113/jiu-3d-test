import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('rg3'); ev=s.ev; s.pg.wait_for_timeout(800)
        r=ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5651.freeze(true); A.setAuto(false); A.v5629.setPots({red:0,hi:0,clear:0,green:0}); A.v5644.setScrolls(0);
          A.debugSetLevel(14); A.v5644.tpUV(0.5,0.873); A.v5651.sim(2,0.05);
          A.v5644.setLeaderHP(0.40); A.v5639.setHp(0.40); A.v5651.sim(1,0.05);
          const l0=A.v5651.state().leader;
          A.v5651.sim(20,0.05); const l1=A.v5651.state().leader;  // 1.0s
          o.safe=l0.safe; o.b={hp:l0.hp,mp:l0.mp,hpMax:l0.hpMax,mpMax:l0.mpMax,ar:A.v5651.ar().phase}; o.a={hp:l1.hp,mp:l1.mp,ar:A.v5651.ar().phase};
          o.hpPctPerSec=+(((l1.hp-l0.hp)/l0.hpMax)*100).toFixed(1); o.mpPctPerSec=+(((l1.mp-l0.mp)/l0.mpMax)*100).toFixed(1);
          return o;})()""")
        print(json.dumps(r,ensure_ascii=False)[:600])
    finally:
        s.close()
