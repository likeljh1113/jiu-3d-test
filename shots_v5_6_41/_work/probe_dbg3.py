import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; PORT=8997
res={'poll':[]}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('dbg41c')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        for i in range(10):
            pg.wait_for_timeout(300)
            if pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo().alive.length>0"): break
        res['aliveAt']=pg.evaluate("()=>Date.now()")
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.345); } catch(e){} return 1; }")
        res['teleAt']=pg.evaluate("()=>Date.now()")
        for i in range(16):
            pg.wait_for_timeout(500)
            res['poll'].append(pg.evaluate("()=>({t: Date.now(), slots: window.__JIU3D__.v5641.bossSlots(), b: window.__JIU3D__.v5641.bossInfo().alive.length, n: window.__JIU3D__.v5641.enemiesAll().total, map: window.__JIU3D__.state.map, ready: window.__JIU3D__.state.ready })"))
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:3000])
