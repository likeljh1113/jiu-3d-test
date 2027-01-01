import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=9026
res={}
def reenter(pg, name):
    pg.reload(wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", name)
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1200)
    for _ in range(20):
        try:
            if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
        except Exception: pass
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('dun41')
        for _ in range(36):
            pg.evaluate("()=>{ try{ window.__JIU3D__.debugLevelUp(1); }catch(e){} return 1; }")
        pg.wait_for_timeout(500)
        res['lvl']=pg.evaluate("()=>{ try { const A=window.__JIU3D__; return A.leader? null : (A.v5641 && A.state ? null : null); } catch(e){ return null; } }")
        res['lv']=pg.evaluate("()=>window.__JIU3D__.v5641.jobs().karina")
        res['before']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeon()")
        res['enter']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeonEnter(1,'lumen')")
        pg.wait_for_timeout(2500)
        res['afterEnter']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeon()")
        # simulate offline elapsed: set until in the past
        pg.evaluate("()=>window.__JIU3D__.v5641.setDungeonUntil('lumen', Date.now()-800)")
        pg.wait_for_timeout(1800)
        res['afterExpire']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeon()")
        res['toasts']=pg.evaluate("()=>{ try { return (window.__errors||[]).length; } catch(e){ return -1; } }")
        pg.screenshot(path=OUT+'/d1_after_expire.png', timeout=30000)
        # reload persistence test: enter again, set until short in future, reload page
        pg.evaluate("()=>window.__JIU3D__.v5641.setDungeonLeft('lumen', 3600)")
        res['enter2']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeonEnter(1,'lumen')")
        pg.wait_for_timeout(2500)
        res['preReload']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeon()")
        pg.evaluate("()=>window.__JIU3D__.v5641.setDungeonUntil('lumen', Date.now()+1200)")
        reenter(pg,'dun41')
        res['afterReload0']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeon()")
        pg.wait_for_timeout(2600)
        res['afterReload']=pg.evaluate("()=>window.__JIU3D__.v5641.dungeon()")
        pg.screenshot(path=OUT+'/d2_reload_return.png', timeout=30000)
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown(); httpd.server_close()
print(json.dumps(res, ensure_ascii=False)[:4500])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_dungeon.json','w'), ensure_ascii=False, indent=1)
