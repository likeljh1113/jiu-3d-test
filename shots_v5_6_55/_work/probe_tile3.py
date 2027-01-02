import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655tile3'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.715, 0.875); return 1;}")
    pg.wait_for_timeout(2200)
    r = ev("""()=>['8_6','9_6','9_7','8_7'].map(t=>{const el=document.querySelector('[data-tile="'+t+'"]'); if(!el) return [t,null]; const r=el.getBoundingClientRect(); const cs=getComputedStyle(el); return [t, el.style.cssText, [r.left,r.top,r.width,r.height].map(x=>Math.round(x*10)/10), cs.backgroundSize, cs.backgroundPosition, cs.opacity, cs.filter, cs.transform];})""")
    for x in r: print('TILE', json.dumps(x))
    s.close()
srv.shutdown()
