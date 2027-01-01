import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=9028
HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); const b=document.getElementById('xrTravelHud'); if(b) b.style.opacity='0'; } catch(e){} return 1; }"
def wait_alive(pg, ms=8000):
    t0=time.time()
    while (time.time()-t0)*1000 < ms:
        if pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo().alive.length>0"): return True
        pg.wait_for_timeout(250)
    return False
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('winter41d')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
        pg.wait_for_timeout(1500)
        res['zone']=pg.evaluate("()=>{ try { return { zone: window.__JIU3D__.state.zoneDef && window.__JIU3D__.state.zoneDef.name, lv: window.__JIU3D__.state.zoneDef && [window.__JIU3D__.state.zoneDef.lvMin, window.__JIU3D__.state.zoneDef.lvMax], zones: (window.JIU_CONTINENT.maps.winter_field.zones||[]).map(z=>z.id+':'+z.lvMin+'-'+z.lvMax) }; } catch(e){ return String(e); } }")
        # go to arena; teleport kills enemies so poll for boss
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.4996, 0.335); } catch(e){} return 1; }")
        ok=False
        for attempt in range(4):
            pg.wait_for_timeout(2500)
            if pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo().alive.length>0"): ok=True; break
        res['bossAlive']=ok
        pg.wait_for_timeout(900)
        res['boss']=pg.evaluate("()=>window.__JIU3D__.v5641.bossInfo()")
        pg.evaluate(HIDE); pg.wait_for_timeout(200)
        pg.screenshot(path=OUT+'/w_dragon.png', timeout=30000)
        # lulu view: teleport right next to lulu state coords via uv guess
        pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.598, 0.384); } catch(e){} return 1; }")
        pg.wait_for_timeout(1800)
        res['lulu']=pg.evaluate("()=>window.__JIU3D__.v5641.lulu()")
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/w_lulu.png', timeout=30000)
        res['errs']=s.errs[:8]; res['bad']=s.bad[:8]
    finally:
        s.close(); httpd.shutdown(); httpd.server_close()
print(json.dumps(res, ensure_ascii=False)[:2000])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_winter4.json','w'), ensure_ascii=False, indent=1)
