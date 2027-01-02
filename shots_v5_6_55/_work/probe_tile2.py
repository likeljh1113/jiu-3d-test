import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655tile2'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.715, 0.875); return 1;}")
    pg.wait_for_timeout(2200)
    r = ev("""()=>Array.from(document.querySelectorAll('#bgTiles > *')).map(el=>{const r=el.getBoundingClientRect(); const cs=getComputedStyle(el); return [el.dataset.tile||'', String(el.className), (cs.backgroundImage.match(/tile_[^"')]+/)||[''])[0], Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height), cs.opacity, el.style.cssText.slice(0,120)];}).filter(o=>o[4]<505 && o[4]+o[6]>270 && o[3]<310 && o[3]+o[5]>0)""")
    print('N', len(r))
    for x in r: print('T', json.dumps(x))
    s.close()
srv.shutdown()
