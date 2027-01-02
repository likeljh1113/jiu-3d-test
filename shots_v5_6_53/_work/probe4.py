import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
srv = start_server(8995); out={}
with sync_playwright() as pw:
    s = Session(pw, port=8995, viewport=(1280, 720), dsf=1); s.boot('v5653p4'); ev=s.ev; pg=s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.debugSetLevel(12)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(5000)
    ev("window.__JIU3D__.debugNoSpawn(false)")
    ev("window.__JIU3D__.setAuto(true)")
    bad=[]; maxn=0; samples=[]
    for i in range(40):
        pg.wait_for_timeout(1000)
        r = ev("""(()=>{ const A=window.__JIU3D__; const o={t:0,units:[],slotsBad:0,slotsN:0,zone:null}; try{ const n=A.navInfo(); o.zone=A.state.zoneDef&&A.state.zoneDef.id; for(const u of (n.units||[])){ const m=A.maskAt(u.x,u.z); o.units.push({name:u.name,enemy:u.enemy,x:+u.x.toFixed(2),z:+u.z.toFixed(2),mask:m.value,blocked:u.blocked}); } const sp=A.spawnerInfo(); o.slotsN=sp.slots.length; o.slotsBad=sp.slots.filter(s=>s.mask===0).length; o.zoneSp=sp.zoneId; }catch(e){ o.err=String(e); } return o; })()""")
        samples.append(r)
        for u in r.get('units',[]):
            if u.get('mask')==0: bad.append({'i':i, **u})
        maxn=max(maxn,len(r.get('units',[])))
    out['bad']=bad[:30]; out['badN']=len(bad); out['maxUnits']=maxn
    out['last']=samples[-1]; out['zones']=sorted(set(str(x.get('zone'))+'/'+str(x.get('zoneSp')) for x in samples)); out['slotsBadMax']=max((x.get('slotsBad',0) for x in samples), default=0); out['slotsNMax']=max((x.get('slotsN',0) for x in samples), default=0)
    out['errs']=s.errs[:10]; out['badResp']=s.bad[:10]
    pg.screenshot(path=os.path.join(ROOT,'shots_v5_6_53/_work/p4_after40s.png'))
    s.close()
srv.shutdown()
json.dump(out, open(os.path.join(ROOT,'shots_v5_6_53/_work/probe4.json'),'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:3000])
