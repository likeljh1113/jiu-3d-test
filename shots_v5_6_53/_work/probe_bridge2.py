#!/usr/bin/env python3
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
srv = start_server(8992)
out = {}
with sync_playwright() as pw:
    s = Session(pw, port=8992, viewport=(1280, 720), dsf=1)
    s.boot('v5653probe2'); ev = s.ev; pg = s.pg
    ev("window.__JIU3D__.debugSetLevel(12)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')")
    pg.wait_for_timeout(6000)
    out['maskInfo'] = ev("window.__JIU3D__.maskInfo()")
    out['spawnDebug'] = ev("(()=>{ try { return window.__JIU3D__.debugSpawner ? window.__JIU3D__.debugSpawner() : null; } catch(e){ return String(e); } })()")
    out['spawner'] = ev("(()=>{ const A=window.__JIU3D__; try{ const p=A.state.island.bg; return {bg:p, led: A.leader ? null : null}; }catch(e){return String(e);} })()")
    out['scene'] = ev("""(()=>{ const A=window.__JIU3D__; const out={units:[],enemies:[]}; try{ const S=A.state; out.map=S.map; out.bg=S.island&&S.island.bg?{W:S.island.bg.bgW,H:S.island.bg.bgH,kx:S.island.bg.kx,syC:S.island.bg.syC}:null; out.mask=A.maskInfo(); }catch(e){ out.err=String(e&&e.stack||e);} return out; })()""")
    out['nav'] = ev("(()=>{ try{ return window.__JIU3D__.v5652.info().tiles.tileStream ? {loaded:window.__JIU3D__.v5652.info().tiles.tileStream.loaded,map:window.__JIU3D__.v5652.info().tiles.tileStream.map} : null }catch(e){ return String(e); } })()")
    # probe mask at spawn and several points via exposed helper
    out['probeWalk'] = ev("""(()=>{ try{ const r={}; const pts=[[0.03,0.5],[0.5,0.5],[0.5,0.36],[0.5,0.25],[0.5,0.75],[0.25,0.5],[0.5,0.47]]; for(const [u,v] of pts){ try{ const x=(u-0.5)*48.5, z=(v-0.5)*48.5; r[u+','+v]=window.__JIU3D__.v5652? null:null; }catch(e){} } return r; }catch(e){ return String(e); } })()""")
    out['walkApi'] = ev("Object.keys(window.__JIU3D__).filter(k=>/walk|mask|nav|spawn/i.test(k))")
    out['info'] = ev("(()=>{ try{ const i=window.__JIU3D__.v5652.info(); return {map:i.map, spawnDebug:i.spawnDebug||null, mask:i.mask||null, errors:i.errors}; }catch(e){ return String(e&&e.stack||e); } })()")
    out['errs'] = s.errs[:20]; out['bad'] = s.bad[:20]
    s.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1)[:8000])
