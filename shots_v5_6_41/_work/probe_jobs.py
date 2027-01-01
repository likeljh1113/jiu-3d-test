import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; PORT=9031
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('jobs41')
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5626.setLeaderKey('karina'); }catch(e){} return 1; }")
        pg.wait_for_timeout(1200)
        out=pg.evaluate("()=>window.__JIU3D__.v5641.jobs()")
        sk=pg.evaluate("()=>window.__JIU3D__.v5641.skills().map(s=>({id:s.id,name:s.name,jobs:s.jobs,jobText:s.jobText,mp:s.mp,cd:s.cdSec,mult:s.mult,radius:s.radius}))")
        print(json.dumps({'jobs':out,'skills':sk}, ensure_ascii=False)[:1500])
    finally:
        s.close(); httpd.shutdown(); httpd.server_close()
