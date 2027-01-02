import os, sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'shots_v5_6_53/_work')
srv = start_server(9002); out = {}
with sync_playwright() as pw:
    s = Session(pw, port=9002, viewport=(1280, 720), dsf=1); s.boot('v5653bs'); ev = s.ev; pg = s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(500)
    ev("window.__JIU3D__.debugNoSpawn(true)")
    ev("window.__JIU3D__.debugSetLevel(20)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(7000)
    ev("window.__JIU3D__.v5653.teleportUV(0.5, 0.371)"); pg.wait_for_timeout(800)
    out['near'] = ev("(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); const pl=[...document.querySelectorAll('.plate.enemy.boss .pl-top')].map(e=>e.textContent); const bb=document.getElementById('bossBarName'); return {boss:i.boss, sealed:i.gateSealed, plate:pl, bossBarName: bb?bb.textContent:null, bossBarLv:(document.getElementById('bossBarLv')||{}).textContent};})()")
    ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(300); ev("window.__JIU3D__.v5653.testEngage()"); pg.wait_for_timeout(3500); out['lp1']=ev("(()=>{const f=window.__JIU3D__.v5652.fightProbe(); return f.leader;})()")
    out['sealedHit'] = ev("(()=>{const i=window.__JIU3D__.v5653.info(); return {boss:i.boss, blocked:i.gateBlocked};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_boss_sealed_near_1280.png'))
    ev("window.__JIU3D__.debugSetLevel(25)"); pg.wait_for_timeout(1200)
    out['open'] = ev("(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); const pl=[...document.querySelectorAll('.plate.enemy.boss .pl-top')].map(e=>e.textContent); const bb=document.getElementById('bossBarName'); return {boss:i.boss, sealed:i.gateSealed, plate:pl, bossBarName: bb?bb.textContent:null, bossBarLv:(document.getElementById('bossBarLv')||{}).textContent};})()")
    ev("window.__JIU3D__.v5653.testEngage()"); pg.wait_for_timeout(5000)
    out['lp2']=ev("(()=>{const f=window.__JIU3D__.v5652.fightProbe(); return f.leader;})()")
    out['openHit'] = ev("(()=>{const i=window.__JIU3D__.v5653.info(); return {boss:i.boss, blocked:i.gateBlocked};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_boss_open_near_1280.png'))
    out['errs'] = s.errs[:15]; out['badResp'] = s.bad[:15]; out['errList'] = ev("window.__errors||[]")
    s.close()
srv.shutdown()
json.dump(out, open(os.path.join(OUT, 'probe_v5653_boss.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:4000])
