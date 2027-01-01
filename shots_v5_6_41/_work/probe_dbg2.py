import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; PORT=8995
res={'poll':[]}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('dbg41b')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        pg.wait_for_timeout(2500)
        res['pre']=pg.evaluate("()=>({slots: window.__JIU3D__.v5641.bossSlots(), b: window.__JIU3D__.v5641.bossInfo().alive.map(x=>x.x+','+x.z)})")
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.345); } catch(e){} return 1; }")
        for i in range(12):
            pg.wait_for_timeout(500)
            res['poll'].append(pg.evaluate("()=>({t: Date.now(), map: window.__JIU3D__.state.map, slots: window.__JIU3D__.v5641.bossSlots(), b: window.__JIU3D__.v5641.bossInfo().alive.map(x=>x.kind+'@'+x.x+','+x.z), n: window.__JIU3D__.v5641.enemiesAll().total, noSpawn: window.__JIU3D__.state.noSpawn, playing: window.__JIU3D__.state.playing, errs:(window.__errors||[]).slice(-2)})"))
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:4000])
