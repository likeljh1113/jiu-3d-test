import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_40/raw'; PORT = 8974
with sync_playwright() as p:
    httpd = start_server(PORT, ROOT)
    s = Session(p, port=PORT, viewport=(1280, 720)); pg = s.pg
    try:
        s.boot('cherry40b')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3000)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
        for k in range(10):
            pg.wait_for_timeout(2000)
            si = pg.evaluate("()=>{ const A=window.__JIU3D__; const out=(A.sceneInfo? A.sceneInfo():[]).filter(o=>o.type!=='Group' && (o.scale>0.8 || o.kids>0)); return out.slice(0,40); }")
            pass
            print('t', k*2, json.dumps(si, ensure_ascii=False)[:1200], flush=True)
            pg.screenshot(path=OUT + f'/c_p2_{k*2}.png', timeout=30000)
    finally:
        s.close(); httpd.shutdown()
