import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655rect'); ev=s.ev; pg=s.pg
    pg.wait_for_timeout(800)
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.148,0.470); return 1;}")
    pg.wait_for_timeout(1500)
    r = ev("""()=>{
      const out=[]; const els=document.querySelectorAll('body *');
      for (const el of els){ const r=el.getBoundingClientRect(); if (r.width>150&&r.width<700&&r.height>120&&r.height<600&&r.left<300) { const cs=getComputedStyle(el); out.push([el.tagName, el.id||'', String(el.className).slice(0,60), Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height), cs.opacity, cs.backgroundImage.slice(0,60), cs.backgroundColor]); } }
      const at=document.elementFromPoint(120,400);
      return {out:out.slice(0,20), at: at? [at.tagName, at.id, String(at.className).slice(0,60)] : null};
    }""")
    print(json.dumps(r, ensure_ascii=False)[:2500])
    pg.screenshot(path='/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_55/_work/shots/probe_rect.png')
    s.close()
srv.shutdown()
