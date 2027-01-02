import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655tile'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.715, 0.875); return 1;}")
    pg.wait_for_timeout(2500)
    r = ev("""()=>Array.from(document.querySelectorAll('#bg .bg-tile.stream')).map(el=>{const r=el.getBoundingClientRect(); const cs=getComputedStyle(el); return {bg:(cs.backgroundImage.match(/tile_[^"')]+/)||[''])[0], rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)], op:cs.opacity, inline: el.style.opacity, vis: cs.visibility, z: cs.zIndex};}).filter(o=>o.rect[2]>10).sort((a,b)=>a.rect[1]-b.rect[1]||a.rect[0]-b.rect[0])""")
    print('TILES', json.dumps(r)[:2500])
    print('BGCHILD', json.dumps(ev("()=>{const bg=document.getElementById('bg'); return {children:bg.children.length, html: bg.innerHTML.slice(0,400)};}" ))[:600])
    s.close()
srv.shutdown()
