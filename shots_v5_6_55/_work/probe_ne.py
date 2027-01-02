import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    se = Session(pw, 8998, (1280, 720), 1)
    se.boot('v5655walk2'); ev = se.ev; pg = se.pg; pg.wait_for_timeout(800)
    r = ev("""()=>{const W=window.__JIU3D__.v5652; const out=[]; for(let i=0;i<=60;i++) for(let j=0;j<=40;j++){ const u=0.70+i*0.002, v=0.22+j*0.002; if(W.walkOkUV('island',u,v)===true){ const d=Math.hypot((u-0.7744)*1.778,(v-0.2848)); out.push([d,+u.toFixed(3),+v.toFixed(3)]); } } out.sort((a,b)=>a[0]-b[0]); return out.slice(0,12); }""")
    print('NEAREST', json.dumps(r))
    se.close()
srv.shutdown()
