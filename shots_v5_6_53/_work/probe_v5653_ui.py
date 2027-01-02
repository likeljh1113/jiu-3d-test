import os, sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'shots_v5_6_53/_work')
srv = start_server(8999); out = {}
with sync_playwright() as pw:
    s = Session(pw, port=8999, viewport=(1280, 720), dsf=1); s.boot('v5653ui'); ev = s.ev; pg = s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(500)
    ev("window.__JIU3D__.debugNoSpawn(true)")
    pg.wait_for_timeout(1200)
    out['init'] = ev("""(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); return {town:i.town, map:A.state.map, npcList:A.v5653.npcList(), auto:!!(A.state&&A.v5653)&&null, saveAuto: (function(){try{return window.__JIU3D__.stateSnap?A.stateSnap().auto:null}catch(e){return null}})()};})()""")
    # town NPC panel visible?
    out['panel1'] = ev("(()=>{const el=document.getElementById('v5653TownNpc'); if(!el) return null; const r=el.getBoundingClientRect(); return {hidden:el.hidden, x:r.x, y:r.y, w:r.width, h:r.height, chips:[...el.querySelectorAll('button.tn-chip')].map(b=>b.textContent.trim())};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_town_panel_1280.png'))
    # instant heal test
    out['heal'] = ev("""(()=>{const A=window.__JIU3D__; const st=A.state; let r={}; try{ r.dmg=A.v5646.damageProbe('karina', 400); }catch(e){ r.e=String(e); } return r;})()""")
    pg.wait_for_timeout(500)
    out['healAfter'] = ev("""(()=>{const A=window.__JIU3D__; const f=A.v5652.fightProbe(); const l=f.leader||{}; const i=A.v5653.info(); return {hp:l.hp, hpMax:l.hpMax, mp:l.mp, mpMax:l.mpMax, instant:i.town.instantHeal};})()""")
    # click NPC chip (potion merchant) → walk & open
    npcs = out['init'].get('npcList', {}).get('npcs', [])
    out['npcs'] = npcs
    target = None
    for nm in ['물약', 'potion']:
        for n in npcs:
            if (n.get('name') or '').find(nm) >= 0 or (n.get('shopName') or '').find(nm) >= 0: target = n; break
        if target: break
    if not target and npcs: target = npcs[0]
    out['target'] = target
    if target:
        ev("(id)=>window.__JIU3D__.v5653.npcWalkTo(id)", target['id'])
        res = None
        for k in range(30):
            pg.wait_for_timeout(1000)
            res = ev("""(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); const m=document.getElementById('npcShopModal'); const f=A.v5652.fightProbe(); const l=f.leader||{}; return {k:i.town.npcTarget, last:i.town.npcLastOpen, open:!!(m&&m.classList.contains('open')), dist:null, lx:l.x, lz:l.z};})()""")
            if res.get('open'): break
        out['npcWalk'] = {'iter': k, 'res': res}
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, 'v5653_npc_shop_open_1280.png'))
        ev("(()=>{const b=document.getElementById('npcShopClose'); if(b) b.click(); return 1;})()")
        pg.wait_for_timeout(400)
    # town arrival pause test: go field (bridge), auto on, then come to town (debugSwitchMap island → spawn town)
    ev("window.__JIU3D__.debugSetLevel(25)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(3500)
    out['field'] = ev("(()=>{const A=window.__JIU3D__; return {map:A.state.map, panel:(document.getElementById('v5653TownNpc')||{}).hidden};})()")
    ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(800)
    out['fieldAuto'] = ev("(()=>{const A=window.__JIU3D__; try{return {auto:A.stateSnap().auto, town:i=null};}catch(e){return {e:String(e)};}})()")
    ev("window.__JIU3D__.debugSwitchMap('island')"); pg.wait_for_timeout(2500)
    out['arrive'] = ev("""(()=>{const A=window.__JIU3D__; let snap={}; try{snap=A.stateSnap();}catch(e){} const i=A.v5653.info(); return {map:A.state.map, auto:snap.auto, wait:i.town.wait, autoTravel:!!A.state.autoTravel, panelHidden:(document.getElementById('v5653TownNpc')||{}).hidden};})()""")
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUT, 'v5653_town_after_arrive_1280.png'))
    # wheels geometry
    ev("(()=>{try{window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1;})()")
    ev("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(900)
    out['gearWheel'] = ev("""(()=>{const g=document.getElementById('gearWheel'); const ring=g.querySelector('.gw-ring'); const sl=[...ring.querySelectorAll('.gw-slot')]; const rr=ring.getBoundingClientRect(); const cx=rr.x+rr.width/2, cy=rr.y+rr.height/2; const rad=sl.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); return {hidden:g.hidden, ringW:Math.round(rr.width), ringH:Math.round(rr.height), ringTop:Math.round(rr.y), slots:sl.length, slotW: sl[0]?Math.round(sl[0].getBoundingClientRect().width):null, radii:rad, maxR:Math.max(...rad)};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_wheel_gear_1280.png'))
    ev("(()=>{const b=document.querySelector('#gearWheel [data-gw=\"close\"], #gearWheel .gw-close'); if(b) b.click(); else window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'})); return 1;})()")
    pg.wait_for_timeout(500)
    # potion wheel
    ev("(()=>{const b=document.getElementById('btnPot'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(900)
    out['potionWheel'] = ev("""(()=>{const d=document.getElementById('potionWheel'); if(!d) return null; const wrap=d.querySelector('.jw-ringwrap'); const nodes=[...d.querySelectorAll('.jw-node')]; const wr=wrap.getBoundingClientRect(); const cx=wr.x+wr.width/2, cy=wr.y+wr.height/2; const rad=nodes.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); const on=d.querySelector('.pw-on'); const onc=on?getComputedStyle(on):null; const n0=nodes[0]; const n0c=n0?getComputedStyle(n0):null; return {open:!d.hidden, wrapW:Math.round(wr.width), wrapH:Math.round(wr.height), nodes:nodes.length, radii:rad, maxR:Math.max(...rad), nodeW:Math.round(n0.getBoundingClientRect().width), nodeBg:n0c&&n0c.backgroundColor, nodeBorder:n0c&&n0c.borderTopWidth, nodeShadow:n0c&&n0c.boxShadow, pwOn: on?{w:onc.width,h:onc.height,bg:onc.backgroundColor,radius:onc.borderRadius,top:onc.top}:null, hint:(d.querySelector('.jw-hint')||{}).textContent};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_wheel_potion_1280.png'))
    ev("(()=>{const b=document.getElementById('btnPot'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(500)
    # rumor wheel
    ev("(()=>{const b=document.getElementById('btnRumor'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(1600)
    out['rumorWheel'] = ev("""(()=>{const d=document.getElementById('rumorWheel'); if(!d) return null; const wrap=d.querySelector('.jw-ringwrap'); const nodes=[...d.querySelectorAll('.jw-node')]; const wr=wrap.getBoundingClientRect(); const cx=wr.x+wr.width/2, cy=wr.y+wr.height/2; const rad=nodes.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); return {open:!d.hidden, wrapW:Math.round(wr.width), wrapH:Math.round(wr.height), nodes:nodes.length, radii:rad, maxR:Math.max(...rad), nodeW:Math.round(nodes[0].getBoundingClientRect().width), hint:(d.querySelector('.jw-hint')||{}).textContent, labels:nodes.map(e=>e.textContent.trim().slice(0,14))};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_wheel_rumor_1280.png'))
    ev("window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))"); pg.wait_for_timeout(400)
    ev("(()=>{try{window.__JIU3D__.debugCloseAll&&window.__JIU3D__.debugCloseAll();}catch(e){} return 1;})()"); pg.wait_for_timeout(400)
    # minimap click → world map
    ev("(()=>{const w=document.getElementById('minimapWrap'); w.click(); return 1;})()"); pg.wait_for_timeout(900)
    out['minimapTap'] = ev("""(()=>{const A=window.__JIU3D__; const m=document.getElementById('worldMapModal'); return {open:!!(m&&getComputedStyle(m).display!=='none'), ledger:A.state.v5653MinimapTapOpen||null, wmOpen:!!A.state.wmOpen};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_worldmap_open_1280.png'))
    out['errs'] = s.errs[:15]; out['badResp'] = s.bad[:15]; out['errList'] = ev("window.__errors||[]")
    s.close()
srv.shutdown()
json.dump(out, open(os.path.join(OUT, 'probe_v5653_ui.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:7000])
