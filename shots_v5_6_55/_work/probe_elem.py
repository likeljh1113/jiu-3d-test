import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655el'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.715, 0.875); return 1;}")
    pg.wait_for_timeout(2200)
    r = ev("""()=>document.elementsFromPoint(150,380).slice(0,10).map(el=>{const cs=getComputedStyle(el); const r=el.getBoundingClientRect(); return [el.tagName, el.id||'', String(el.className).slice(0,40), Math.round(r.width)+'x'+Math.round(r.height), cs.zIndex, cs.opacity, cs.background.slice(0,40), cs.backgroundImage.slice(0,60), cs.transform.slice(0,50)];})""")
    print('ELEMS', json.dumps(r)[:2200])
    s.close()
srv.shutdown()
