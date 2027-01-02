import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright
srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('dbgx')
        r = s.ev("""(async()=>{ const A=window.__JIU3D__; A.setAuto(false); A.debugSetLevel(12); A.v5638.openRumor(); await new Promise(r=>setTimeout(r,900));
          const b=document.getElementById('rwAllBtn'); if(b) b.click(); await new Promise(r=>setTimeout(r,400)); A.v5638.goRumor(3); await new Promise(r=>setTimeout(r,350));
          const c=document.getElementById('rwCard'); const btn=c?c.querySelector('[data-rw="go"]'):null;
          const w=document.getElementById('rumorWheel'); const bd=btn?btn.getBoundingClientRect():null;
          return {title:c?c.textContent.slice(0,50):null, html: btn?btn.outerHTML.slice(0,180):null, hidden:w?w.hidden:null, cls:w?w.className:null, bd: bd?{x:bd.x,y:bd.y,w:bd.width,h:bd.height}:null, st:A.v5652.wheel.state()}; })()""")
        print(json.dumps(r, ensure_ascii=False)[:1200])
    finally: s.close()
