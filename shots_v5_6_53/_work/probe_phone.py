import os, sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'shots_v5_6_53/_work')
srv = start_server(9003); out = {}
with sync_playwright() as pw:
    s = Session(pw, port=9003, viewport=(1280, 966), dsf=1.6); s.boot('v5653ph'); ev = s.ev; pg = s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(600)
    ev("window.__JIU3D__.debugSetLevel(25)")
    ev("window.__JIU3D__.debugNoSpawn(true)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(8000)
    ev("window.__JIU3D__.v5653.teleportUV(0.46, 0.47)"); pg.wait_for_timeout(2000)
    pg.screenshot(path=os.path.join(OUT, 'v5653_phone_plaza.png'))
    out['bg'] = ev("window.__JIU3D__.bgInfo()")
    ev("window.__JIU3D__.v5653.teleportUV(0.25, 0.50)"); pg.wait_for_timeout(1800)
    pg.screenshot(path=os.path.join(OUT, 'v5653_phone_deck.png'))
    out['info'] = ev("(()=>{const i=window.__JIU3D__.v5653.info(); return {span:i.bridgeSpan, guard:i.bridgeGuard, boss:i.boss};})()")
    # wheels at phone size
    ev("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(900)
    out['gearPhone'] = ev("""(()=>{const g=document.getElementById('gearWheel'); const ring=g.querySelector('.gw-ring'); const sl=[...ring.querySelectorAll('.gw-slot')]; const rr=ring.getBoundingClientRect(); const cx=rr.x+rr.width/2, cy=rr.y+rr.height/2; const rad=sl.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); return {ringW:Math.round(rr.width), maxR:Math.max(...rad)};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_phone_wheel_gear.png'))
    ev("(()=>{window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'})); const b=document.querySelector('#gearWheel .gw-close'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(500)
    ev("(()=>{const b=document.getElementById('btnPot'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(900)
    out['potPhone'] = ev("""(()=>{const d=document.getElementById('potionWheel'); const wrap=d.querySelector('.jw-ringwrap'); const nodes=[...d.querySelectorAll('.jw-node')]; const wr=wrap.getBoundingClientRect(); const cx=wr.x+wr.width/2, cy=wr.y+wr.height/2; const rad=nodes.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); return {wrapW:Math.round(wr.width), nodes:nodes.length, maxR:Math.max(...rad)};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_phone_wheel_potion.png'))
    ev("(()=>{const b=document.getElementById('btnPot'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(500)
    ev("(()=>{const b=document.getElementById('btnRumor'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(1500)
    out['rumorPhone'] = ev("""(()=>{const d=document.getElementById('rumorWheel'); const wrap=d.querySelector('.jw-ringwrap'); const nodes=[...d.querySelectorAll('.jw-node')]; const wr=wrap.getBoundingClientRect(); const cx=wr.x+wr.width/2, cy=wr.y+wr.height/2; const rad=nodes.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); return {wrapW:Math.round(wr.width), nodes:nodes.length, maxR:Math.max(...rad), hint:(d.querySelector('.jw-hint')||{}).textContent};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_phone_wheel_rumor.png'))
    ev("window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))"); pg.wait_for_timeout(400)
    ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()"); pg.wait_for_timeout(400)
    # town panel at phone size
    ev("window.__JIU3D__.debugSwitchMap('island')"); pg.wait_for_timeout(3500)
    pg.evaluate("window.__JIU3D__.v5653.teleportUV(0.5, 0.87236)"); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(OUT, 'v5653_phone_town_panel.png'))
    out['townPhone'] = ev("(()=>{const el=document.getElementById('v5653TownNpc'); if(!el) return null; const r=el.getBoundingClientRect(); return {hidden:el.hidden, x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height), chips:el.querySelectorAll('button.tn-chip').length, vw:innerWidth, vh:innerHeight};})()")
    out['errs'] = s.errs[:10]; out['badResp'] = s.bad[:10]; out['errList'] = ev("window.__errors||[]")
    s.close()
srv.shutdown()
json.dump(out, open(os.path.join(OUT, 'probe_phone.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:2500])
