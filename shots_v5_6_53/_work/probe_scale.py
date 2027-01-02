import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
srv = start_server(8996); out={}
with sync_playwright() as pw:
    s = Session(pw, port=8996, viewport=(1280, 720), dsf=1); s.boot('v5653sc'); ev=s.ev; pg=s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.debugSetLevel(12)"); ev("window.__JIU3D__.debugNoSpawn(true)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(5000)
    ev("(()=>{ document.getElementById('envAlive').style.display='none'; document.getElementById('envFx').style.display='none'; const A=window.__JIU3D__; A.debugTeleport(0, 60.3); return A.bgInfo ? A.bgInfo() : null; })()")
    pg.wait_for_timeout(2500)
    out['bg'] = ev("window.__JIU3D__.bgInfo()")
    out['lead'] = ev("window.__JIU3D__.v5652.fightProbe().leader")
    out['tiles'] = ev("window.__JIU3D__.v5652.info().tiles.tileStream.tiles.map(x=>x.url)")
    pg.screenshot(path=os.path.join(ROOT,'shots_v5_6_53/_work/scale_plaza_off.png'))
    ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
    # island comparison screenshot at its central area
    s.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1)[:4000])
