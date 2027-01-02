import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
srv = start_server(8994); out={}
with sync_playwright() as pw:
    s = Session(pw, port=8994, viewport=(1280, 720), dsf=1); s.boot('v5653p3'); ev=s.ev; pg=s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.debugSetLevel(12)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(6000)
    out['gfx'] = ev("window.__JIU3D__.v5651.gfx.current()")
    out['tiles'] = ev("(()=>{ const t=window.__JIU3D__.v5652.info().tiles; return {gfx:t.gfxKey,cur:t.current,tierOf:t.tierOf.bridge, stream:t.tileStream && {map:t.tileStream.map, loaded:t.tileStream.loaded, urls:t.tileStream.tiles.map(x=>x.url)}}; })()")
    out['env'] = ev("(()=>{ try{ const i=JIU_ENV_ALIVE.info(); return {cur:i.cur, ready:i.ready, shown:i.shown, map:i.map, particles:i.particles}; }catch(e){ return String(e&&e.stack||e); } })()")
    out['spawner'] = ev("(()=>{ const i=window.__JIU3D__.spawnerInfo(); return {map:i.map, zone:i.zoneId, planCount:i.planCount, camps:i.camps, slotsN:i.slots.length, slotMasks:i.slots.map(s=>s.mask), badSlots:i.slots.filter(s=>s.mask===0).length, alive:i.aliveSlots, enemies:i.fieldEnemies}; })()")
    out['roadCost'] = ev("(()=>{ try{ const rc=window.V5650_ROAD_COST.bridge; let r=0,o=0; for(let k=0;k<rc.data.length;k++){ if(rc.data[k]==='1') r++; else o++; } return {cols:rc.cols,rows:rc.rows,roadPct:rc.roadPct, r, o}; }catch(e){ return String(e); } })()")
    out['nav'] = ev("(()=>{ try{ const n=window.__JIU3D__.navInfo(); return n; }catch(e){ return String(e&&e.stack||e); } })()")
    pg.screenshot(path=os.path.join(ROOT,'shots_v5_6_53/_work/p3_env_on.png'))
    ev("(()=>{ const c=document.getElementById('envAlive'); if(c) c.style.display='none'; const f=document.getElementById('envFx'); if(f) f.style.display='none'; return 1; })()")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(ROOT,'shots_v5_6_53/_work/p3_env_off.png'))
    # spawn some enemies / enable auto and watch
    ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(2000)
    ev("window.__JIU3D__.debugNoSpawn(false)")
    samples=[]
    for i in range(25):
        pg.wait_for_timeout(1000)
        smp = ev("""(()=>{ const A=window.__JIU3D__; const out={t: Date.now()%100000, lead:null, enemies:[]}; try{ const f=A.v5652.fightProbe(); out.lead=f.leader; if(f.leader){ const m=A.maskAt(f.leader.x, f.leader.z); out.leadMask=m.value; } for(let i=0;i<25;i++){ const e=A.enemyScreen(i); if(!e) break; const m=A.maskAt(e.x,e.z); out.enemies.push({k:e.kind,x:e.x,z:e.z,m:m.value}); } }catch(e){ out.err=String(e); } return out; })()""")
        samples.append(smp)
    out['samples'] = samples
    out['badEnemySamples'] = sum(1 for s in samples for e in s.get('enemies',[]) if e.get('m')==0)
    out['leadBad'] = sum(1 for s in samples if s.get('leadMask')==0)
    out['errs'] = s.errs[:10]; out['bad'] = s.bad[:10]
    s.close()
srv.shutdown()
json.dump(out, open(os.path.join(ROOT,'shots_v5_6_53/_work/probe3.json'),'w'), ensure_ascii=False, indent=1)
def short(o):
    if isinstance(o,dict): return {k:short(v) for k,v in o.items() if k not in ('samples',)}
    if isinstance(o,list): return o[:6]
    return o
print(json.dumps(short(out), ensure_ascii=False, indent=1)[:6000])
print('badEnemySamples', out['badEnemySamples'], 'leadBad', out['leadBad'])
