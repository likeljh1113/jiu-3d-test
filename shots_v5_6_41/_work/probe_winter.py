import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=8992
os.makedirs(OUT, exist_ok=True)
HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); } catch(e){} return 1; }"
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('winter41')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(400)
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        pg.wait_for_timeout(4500)
        res['map']=pg.evaluate("()=>window.__JIU3D__.state.map")
        res['models']=pg.evaluate("()=>window.__JIU3D__.v5641.snowModels()")
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(false); window.__JIU3D__.v5639.teleportUV(0.30, 0.80); }catch(e){} return 1; }")
        pg.wait_for_timeout(6000)
        res['enemies']=pg.evaluate("()=>{ return window.__JIU3D__.v5641.enemiesAll(); }")
        res['boss']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        res['lulu']=pg.evaluate("()=>window.__JIU3D__.v5641.lulu()")
        pg.evaluate(HIDE)
        pg.screenshot(path=OUT+'/w1_start.png', timeout=30000)
        # move to arena
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.42); } catch(e){} return 1; }")
        pg.wait_for_timeout(2500)
        res['boss2']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()"); res['slots2']=pg.evaluate("()=>window.__JIU3D__.v5641.bossSlots()"); res['en2']=pg.evaluate("()=>window.__JIU3D__.v5641.enemiesAll().kinds")
        res['lulu2']=pg.evaluate("()=>window.__JIU3D__.v5641.lulu()")
        pg.evaluate(HIDE)
        pg.screenshot(path=OUT+'/w2_arena.png', timeout=30000)
        # killDragon
        res['kill']=pg.evaluate("()=>window.__JIU3D__.v5641.killDragon()")
        pg.wait_for_timeout(800)
        res['afterKill']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:5000])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_winter.json','w'), ensure_ascii=False, indent=1)
