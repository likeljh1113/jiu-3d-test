#!/usr/bin/env python3
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

srv = start_server(8991)
out = {}
with sync_playwright() as pw:
    s = Session(pw, port=8991, viewport=(1280, 720), dsf=1)
    s.boot('v5653probe')
    pg = s.pg
    ev = s.ev
    out['gfx'] = ev("(()=>{ try{ const g=window.__JIU3D__.v5651.gfx.current(); return g; }catch(e){ return String(e); } })()")
    ev("window.__JIU3D__.debugSetLevel(12)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')")
    pg.wait_for_timeout(5000)
    out['map'] = ev("window.__JIU3D__.state.map")
    out['tileInfo'] = ev("window.__JIU3D__.v5652.info().tiles")
    out['maskState'] = ev("(()=>{ try{ return {st: islandMaskState, mk: maskMapKey, ready: (typeof NAV_READY!=='undefined')?NAV_READY:null, rows: (typeof ISLAND_MASK_ROWS!=='undefined')&&ISLAND_MASK_ROWS?ISLAND_MASK_ROWS.length:null, meta: ISLAND_META}; }catch(e){ return String(e&&e.stack||e); } })()")
    out['units'] = ev("(()=>{ const A=window.__JIU3D__; const st=A.state; const out={leader:null, party:[], enemies:[]}; try{ const u=A.v5647? null:null; }catch(e){} return out; })()")
    out['statePos'] = ev("(()=>{ const st=window.__JIU3D__.state; return {camX:st.camX, camZ:st.camZ, map:st.map, zone: st.zoneDef&&st.zoneDef.id, bg: st.island && st.island.bg ? {bgW:st.island.bg.bgW,bgH:st.island.bg.bgH,bx:st.island.bg.bx,by:st.island.bg.by}:null}; })()")
    out['errors'] = ev("window.__errors ? window.__errors.slice(0,20) : null")
    out['errs'] = s.errs[:10]; out['bad'] = s.bad[:10]
    pg.screenshot(path=os.path.join(ROOT, 'shots_v5_6_53/_work/probe_bridge_1280.png'))
    s.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])
