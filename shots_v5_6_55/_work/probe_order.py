import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655ord'); ev=s.ev; pg=s.pg
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.4721, 0.8543); return 1;}")
    pg.wait_for_timeout(2600)
    r = ev("()=>Array.from(document.querySelectorAll('#bgTiles > [data-tile]')).map(e=>[e.dataset.tile, Math.round(e.getBoundingClientRect().left), Math.round(e.getBoundingClientRect().top), e.style.opacity])")
    print('TILES9', json.dumps(r))
    print('ERR', s.errs[:3], s.bad[:3], ev("()=>window.__errors||[]"))
    s.close()
srv.shutdown()
