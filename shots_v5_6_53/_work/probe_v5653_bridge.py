import os, sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'shots_v5_6_53/_work')
srv = start_server(8998); out = {}
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1); s.boot('v5653br'); ev = s.ev; pg = s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.debugSetLevel(20)")
    ev("window.__JIU3D__.debugNoSpawn(true)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(8000)
    out['info0'] = ev("window.__JIU3D__.v5653.info()")
    out['bg'] = ev("window.__JIU3D__.bgInfo()")
    out['mask'] = ev("window.__JIU3D__.maskInfo()")
    out['tiles'] = ev("(()=>{const t=window.__JIU3D__.v5652.info().tiles; return {cur:t.current, n:(t.tileStream.tiles||[]).length, urls:(t.tileStream.tiles||[]).slice(0,4).map(x=>({u:x.url, st:x.state, w:x.img&&x.img.naturalWidth, h:x.img&&x.img.naturalHeight})), errs:t.tileStream.errors};})()")
    out['envCanvas'] = ev("(()=>{const c=document.getElementById('envAlive'); const f=document.getElementById('envFx'); return {w:c&&c.width,h:c&&c.height,disp:c&&getComputedStyle(c).display, fx:!!f};})()")
    # plaza view (env on)
    ev("window.__JIU3D__.debugTeleport(0, 0.2)"); pg.wait_for_timeout(1800)
    pg.screenshot(path=os.path.join(OUT, 'v5653_plaza_env_1280.png'))
    out['plazaUnit'] = ev("(()=>{const A=window.__JIU3D__; const l=A.navInfo().units.find(u=>u.leader)||A.navInfo().units[0]; return {xy:l?[l.x,l.z]:null, occl:l&&l.occlK, leader:!!(l&&l.leader)};})()")
    # sealed boss view
    ev("window.__JIU3D__.debugTeleport(0, -1.25)"); pg.wait_for_timeout(1500)
    out['sealed'] = ev("(()=>{const A=window.__JIU3D__; const pl=[...document.querySelectorAll('.plate.enemy.boss .pl-top')].map(e=>e.textContent); return {plate:pl, boss:A.v5653.info().boss, sealed:A.v5653.info().gateSealed};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_boss_sealed_1280.png'))
    # auto attack while sealed
    ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(4500)
    out['sealedAttack'] = ev("(()=>{const i=window.__JIU3D__.v5653.info(); return {boss:i.boss, blocked:i.gateBlocked};})()")
    ev("window.__JIU3D__.setAuto(false)"); pg.wait_for_timeout(400)
    # open at lv25
    ev("window.__JIU3D__.debugSetLevel(25)"); pg.wait_for_timeout(1200)
    out['open'] = ev("(()=>{const A=window.__JIU3D__; const pl=[...document.querySelectorAll('.plate.enemy.boss .pl-top')].map(e=>e.textContent); return {plate:pl, boss:A.v5653.info().boss, sealed:A.v5653.info().gateSealed};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_boss_open_1280.png'))
    ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(5000)
    out['openAttack'] = ev("(()=>{const i=window.__JIU3D__.v5653.info(); return {boss:i.boss, blocked:i.gateBlocked, auto:window.__JIU3D__.state.auto};})()")
    ev("window.__JIU3D__.setAuto(false)"); pg.wait_for_timeout(300)
    out['kill'] = ev("window.__JIU3D__.v5653.testKillGateBoss()")
    pg.wait_for_timeout(600)
    # walk/spawn sweep 45s with spawns + auto
    ev("window.__JIU3D__.debugNoSpawn(false)")
    ev("window.__JIU3D__.debugTeleport(0, 0.2)"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.setAuto(true)")
    badU = []; slotsBadMax = 0; slotsNMax = 0; maxU = 0; zones = set(); guard = None
    for i in range(45):
        pg.wait_for_timeout(1000)
        r = ev("""(()=>{const A=window.__JIU3D__; const o={t:0,units:[],slotsBad:0,slotsN:0,zone:null,guard:null}; try{ const n=A.navInfo(); o.zone=A.state.zoneDef&&A.state.zoneDef.id; for(const u of (n.units||[])){ let m=1; try{m=A.maskAt(u.x,u.z).value;}catch(e){} o.units.push({name:u.name,enemy:!!u.enemy,leader:!!u.leader,x:+u.x.toFixed(2),z:+u.z.toFixed(2),mask:m}); } const sp=A.spawnerInfo(); o.slotsN=sp.slots.length; o.slotsBad=sp.slots.filter(s=>s.mask===0).length; o.guard=A.v5653.info().bridgeGuard; }catch(e){ o.err=String(e); } return o; })()""")
        for u in r.get('units', []):
            if u.get('mask') == 0: badU.append({'i': i, **u})
        maxU = max(maxU, len(r.get('units', [])))
        slotsBadMax = max(slotsBadMax, r.get('slotsBad', 0)); slotsNMax = max(slotsNMax, r.get('slotsN', 0))
        zones.add(str(r.get('zone'))); guard = r.get('guard') or guard
        if i == 20: pg.screenshot(path=os.path.join(OUT, 'v5653_bridge_auto_1280.png'))
    ev("window.__JIU3D__.setAuto(false)")
    out['walk'] = {'badUnits': len(badU), 'badSamples': badU[:12], 'slotsBadMax': slotsBadMax, 'slotsNMax': slotsNMax, 'maxUnits': maxU, 'zones': sorted(zones), 'guard': guard}
    # X-ray test at plaza north balustrade ring
    ev("window.__JIU3D__.debugTeleport(0, -2.95)"); pg.wait_for_timeout(1300)
    out['xray'] = ev("""(()=>{const A=window.__JIU3D__; const f=A.v5652.fightProbe(); const l=f&&f.leader||{}; const m=A.maskAt(l.x!=null?l.x:0, l.z!=null?l.z:0); return {leader:{x:l.x,z:l.z,occlK:l.occlK,shadeK:l.shadeK,alive:l.alive}, mask:m};})()""")
    pg.screenshot(path=os.path.join(OUT, 'v5653_xray_ring_1280.png'))
    # drag-to-sea guard direct test: force leader onto sea via teleport? debugTeleport into sea to see guard snaps back
    out['guardForce'] = ev("""(()=>{const A=window.__JIU3D__; A.debugTeleport(0, 4.6); const before=A.navInfo().units.filter(u=>u.leader).map(u=>({x:+u.x.toFixed(2),z:+u.z.toFixed(2),m:A.maskAt(u.x,u.z).value})); A.v5653.guardSweep(); const after=A.navInfo().units.filter(u=>u.leader).map(u=>({x:+u.x.toFixed(2),z:+u.z.toFixed(2),m:A.maskAt(u.x,u.z).value})); return {before, after, guard:A.v5653.info().bridgeGuard};})()""")
    out['errs'] = s.errs[:15]; out['badResp'] = s.bad[:15]
    out['errList'] = ev("window.__errors||[]")
    s.close()
srv.shutdown()
json.dump(out, open(os.path.join(OUT, 'probe_v5653_bridge.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ['info0','bg','mask','tiles','envCanvas','sealed','sealedAttack','open','openAttack','kill','walk','xray','guardForce','errs','badResp','errList'] if k in out}, ensure_ascii=False)[:6000])
