import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=9033
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('kill41')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        ok=False
        for i in range(30):
            pg.wait_for_timeout(400)
            if pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo().alive.length>0"): ok=True; break
        res['alive']=ok
        pg.wait_for_timeout(300)
        res['storyBefore']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo().story")
        res['kill']=pg.evaluate("()=>window.__JIU3D__.v5641.killDragon()")
        pg.wait_for_timeout(600)
        res['after']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        res['bookCount']=pg.evaluate("()=>{ try { const A=window.__JIU3D__; return A.v5641.killReport ? A.v5641.killReport() : null; } catch(e){ return String(e); } }")
        res['storyVisible']=pg.evaluate("()=>{ try { const W=window.JIU3D_WINTER_STORY; return W && W.visible ? W.visible(save) : null; } catch(e){ return String(e); } }")
        res['cd']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo().cd")
        pg.screenshot(path=OUT+'/w_killed.png', timeout=30000)
        res['errs']=s.errs[:8]; res['bad']=s.bad[:8]
    finally:
        s.close(); httpd.shutdown(); httpd.server_close()
print(json.dumps(res, ensure_ascii=False)[:3000])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_kill.json','w'), ensure_ascii=False, indent=1)
