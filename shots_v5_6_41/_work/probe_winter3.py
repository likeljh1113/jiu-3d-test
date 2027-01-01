import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=8996
os.makedirs(OUT, exist_ok=True)
HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); } catch(e){} return 1; }"
def wait_alive(pg, ms=9000):
    t0=time.time()
    while (time.time()-t0)*1000 < ms:
        if pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo().alive.length>0"): return True
        pg.wait_for_timeout(300)
    return False
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('winter41c')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        res['alive']=wait_alive(pg, 9000)
        # near dragon: teleport below arena
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.345); } catch(e){} return 1; }")
        res['alive2']=wait_alive(pg, 6000)
        pg.wait_for_timeout(1200)
        res['b']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/w3_dragon.png', timeout=30000)
        # lulu
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.615, 0.372); } catch(e){} return 1; }")
        pg.wait_for_timeout(1800)
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/w4_lulu.png', timeout=30000)
        res['lulu']=pg.evaluate("()=>window.__JIU3D__.v5641.lulu()")
        # kill dragon
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.345); } catch(e){} return 1; }")
        res['alive3']=wait_alive(pg, 6000)
        pg.wait_for_timeout(500)
        res['kill']=pg.evaluate("()=>window.__JIU3D__.v5641.killDragon()")
        pg.wait_for_timeout(700)
        res['afterKill']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/w5_killed.png', timeout=30000)
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:3000])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_winter3.json','w'), ensure_ascii=False, indent=1)
