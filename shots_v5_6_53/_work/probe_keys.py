import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
srv = start_server(8993); out={}
with sync_playwright() as pw:
    s = Session(pw, port=8993, viewport=(1280, 720), dsf=1); s.boot('v5653keys'); ev=s.ev; pg=s.pg
    out['keys'] = ev("Object.keys(window.__JIU3D__).sort()")
    out['infoKeys'] = ev("Object.keys(window.__JIU3D__.v5652.info()).sort()")
    ev("window.__JIU3D__.debugSetLevel(12)"); ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(5000)
    out['spawnerInfo'] = ev("(()=>{ try{ return window.__JIU3D__.spawnerInfo(); }catch(e){return String(e);} })()")
    out['slotAudit'] = ev("(()=>{ try{ return window.__JIU3D__.spawnSlotAudit(); }catch(e){return String(e);} })()")
    out['plan'] = ev("(()=>{ try{ return window.__JIU3D__.spawnerPlan('br_west'); }catch(e){return String(e);} })()")
    out['v52info'] = ev("(()=>{ const i=window.__JIU3D__.v5652.info(); return Object.keys(i); })()")
    out['info'] = ev("(()=>{ const i=window.__JIU3D__.v5652.info(); const o={}; for(const k of Object.keys(i)){ if(k==='tiles'||k==='spiritBalance') continue; try{ o[k]=JSON.parse(JSON.stringify(i[k])).toString? i[k]: i[k]; }catch(e){} } return o; })()")
    s.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1)[:9000])
