import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655tile4'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.715, 0.875); return 1;}")
    pg.wait_for_timeout(2500)
    r = ev("""()=>Array.from(document.querySelectorAll('#bgTiles > [data-tile]')).map(el=>{const r=el.getBoundingClientRect(); return [el.dataset.tile, Math.round(r.left),Math.round(r.top), (el.style.backgroundImage.match(/tile_[^"?]+/)||[''])[0], el.style.opacity];}).sort((a,b)=>a[1]-b[1]||a[2]-b[2])""")
    print('COUNT', len(r))
    for x in r: print('TL', json.dumps(x))
    s.close()
srv.shutdown()
