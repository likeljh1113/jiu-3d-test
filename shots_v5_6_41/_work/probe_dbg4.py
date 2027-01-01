import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; PORT=9021
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('dbg4')
        pg.click('#btnPot', button='right'); pg.wait_for_timeout(800)
        res['st']=pg.evaluate("""()=>{ const ring=document.getElementById('pwRing'); const wrap=document.getElementById('pwRingWrap'); const d=document.getElementById('potionWheel');
          return { hidden:d.hidden, wrapW: wrap.clientWidth, n: ring.children.length, tf: Array.from(ring.children).map(c=>c.style.transform||c.style.getPropertyValue('transform')||''), computed: Array.from(ring.children).map(c=>getComputedStyle(c).transform), datai: Array.from(ring.children).map(c=>c.dataset.i), ringTf: getComputedStyle(ring).transform }; }""")
        res['anim']=pg.evaluate("()=>{ const ring=document.getElementById('pwRing'); return Array.from(ring.children).map(c=>({tf:c.style.transform, comp:getComputedStyle(c).transform, anims:(c.getAnimations?c.getAnimations().map(a=>({state:a.playState, t:a.currentTime, name:a.transitionProperty||a.animationName})):[])})); }")
        pg.wait_for_timeout(1200)
        res['anim2']=pg.evaluate("()=>{ const ring=document.getElementById('pwRing'); return Array.from(ring.children).map(c=>({comp:getComputedStyle(c).transform, anims:(c.getAnimations?c.getAnimations().map(a=>({state:a.playState, t:a.currentTime})):[])})); }")
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown(); httpd.server_close()
print(json.dumps(res, ensure_ascii=False)[:2000])
