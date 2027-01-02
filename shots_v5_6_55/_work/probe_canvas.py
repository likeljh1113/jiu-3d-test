import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655canv'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    pg.wait_for_timeout(1200)
    print('CANVASES', json.dumps(ev("""()=>Array.from(document.querySelectorAll('canvas')).map(c=>{const r=c.getBoundingClientRect(); const cs=getComputedStyle(c); return {id:c.id, cls:String(c.className).slice(0,40), w:c.width, h:c.height, rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)], z:cs.zIndex, pos:cs.position, display:cs.display, op:cs.opacity};})""")))
    print('LAYERS', json.dumps(ev("""()=>Array.from(document.body.children).slice(0,40).map(e=>{const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return [e.tagName, e.id||'', String(e.className).slice(0,30), Math.round(r.width)+'x'+Math.round(r.height), cs.zIndex, cs.position, cs.opacity];})""")))
    s.close()
srv.shutdown()
