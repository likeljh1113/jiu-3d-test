import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_40/raw'; PORT = 8977
with sync_playwright() as p:
    httpd = start_server(PORT, ROOT)
    s = Session(p, port=PORT, viewport=(1280, 720)); pg = s.pg
    try:
        s.boot('cherry40d')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
        for k in range(9):
            pg.wait_for_timeout(2000)
            si = pg.evaluate("""()=>{ const A=window.__JIU3D__; const all=A.sceneInfo? A.sceneInfo():[]; return all.filter(o=>o.type==='Mesh' && o.scale>0.7).map(o=>({t:o.type,geo:o.geo,col:o.col,op:o.op,x:o.x,z:o.z,y:o.y,sc:o.scale,ro:o.ro,kids:o.kids})); }""")
            print('t',k*2, json.dumps(si, ensure_ascii=False)[:900], flush=True)
    finally:
        s.close(); httpd.shutdown()
