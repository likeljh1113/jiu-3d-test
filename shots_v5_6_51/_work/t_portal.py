import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('pt'); ev=s.ev; s.pg.wait_for_timeout(900)
        r=ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(1); A.v5651.freeze(true); A.v5644.tpUV(0.5,0.60); A.v5651.sim(60,0.05);
          const P=(A.v5621().portals||[]).filter(p=>p.target); o.P=P.map(p=>({id:p.id,target:p.target,u:p.u,v:p.v,r:p.r}));
          o.afterArm={armed:A.state.contPortalArmed, cd:+A.state.contPortalCd.toFixed(2), map:A.state.map, lead:A.v5651.state().leader};
          if (P[0]) { A.v5644.tpUV(P[0].u,P[0].v); o.pos=A.v5651.state().leader; A.v5651.sim(1,0.05); o.f1={armed:A.state.contPortalArmed, cd:A.state.contPortalCd, last:A.state.lastContPortal||null, lock:A.state.lastV5651Lock||null, armedNow:!!A.state.contPortalArmed};
            A.v5651.sim(60,0.05); o.f4={armed:A.state.contPortalArmed, cd:A.state.contPortalCd, last:A.state.lastContPortal||null, lock:A.state.lastV5651Lock||null, map:A.state.map}; }
          return o;})()""")
        print(json.dumps(r,ensure_ascii=False)[:1600])
    finally:
        s.close()
