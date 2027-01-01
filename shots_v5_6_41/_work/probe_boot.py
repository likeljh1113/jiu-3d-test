import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=8991
os.makedirs(OUT, exist_ok=True)
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('v5641boot')
        pg.wait_for_timeout(1200)
        res['has'] = pg.evaluate("()=>{ const A=window.__JIU3D__; return { v5641: !!(A&&A.v5641), errs: (window.__errors||[]).slice(-8)}; }")
        res['winter'] = pg.evaluate("()=> window.__JIU3D__.v5641 ? window.__JIU3D__.v5641.winter() : null")
        res['snowModels'] = pg.evaluate("()=> window.__JIU3D__.v5641.snowModels()")
        res['skills'] = pg.evaluate("()=> window.__JIU3D__.v5641.skills()")
        res['jobs'] = pg.evaluate("()=> window.__JIU3D__.v5641.jobs()")
        res['reforge'] = pg.evaluate("()=> window.__JIU3D__.v5641.reforge()")
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:6000])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_boot.json','w'), ensure_ascii=False, indent=1)
