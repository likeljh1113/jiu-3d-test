import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=8994
os.makedirs(OUT, exist_ok=True)
HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); } catch(e){} return 1; }"
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('winter41b')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        pg.wait_for_timeout(4000)
        # 1) near dragon
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.36); } catch(e){} return 1; }")
        pg.wait_for_timeout(3600)
        res['b1']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/w3_dragon.png', timeout=30000)
        # 2) near lulu
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.615, 0.372); } catch(e){} return 1; }")
        pg.wait_for_timeout(2200)
        res['l2']=pg.evaluate("()=>window.__JIU3D__.v5641.lulu()")
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/w4_lulu.png', timeout=30000)
        # 3) kill dragon from arena
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.36); } catch(e){} return 1; }")
        pg.wait_for_timeout(3600)
        res['kill']=pg.evaluate("()=>window.__JIU3D__.v5641.killDragon()")
        pg.wait_for_timeout(600)
        res['afterKill']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/w5_killed.png', timeout=30000)
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:3000])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_winter2.json','w'), ensure_ascii=False, indent=1)
