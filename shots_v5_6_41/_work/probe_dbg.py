import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; PORT=8993
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('dbg41')
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        pg.wait_for_timeout(4500)
        res['s1']=pg.evaluate("()=>{ const st=window.__JIU3D__.state; return {ticks: window.__JIU_V5641_STATE__, playing: st.playing, view: st.view, paused: st.paused, noSpawn: st.noSpawn, map: st.map, errs:(window.__errors||[]).slice(-5)}; }")
        res['lulu']=pg.evaluate("()=>window.__JIU3D__.v5641.lulu()")
        res['en']=pg.evaluate("()=>window.__JIU3D__.v5641.enemiesAll()")
        res['spawner']=pg.evaluate("()=>{ try { return window.__JIU3D__.v5641.spawnerInfo ? window.__JIU3D__.v5641.spawnerInfo() : null; } catch(e){ return String(e); } }")
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:3000])
