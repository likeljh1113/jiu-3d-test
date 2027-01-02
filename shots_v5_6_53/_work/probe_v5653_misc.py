import os, sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'shots_v5_6_53/_work')
srv = start_server(9001); out = {}
with sync_playwright() as pw:
    s = Session(pw, port=9001, viewport=(1280, 720), dsf=1); s.boot('v5653ms'); ev = s.ev; pg = s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(600)
    ev("window.__JIU3D__.debugNoSpawn(true)"); pg.wait_for_timeout(900)
    out['boot'] = ev("(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); return {town:i.town, panel:(document.getElementById('v5653TownNpc')||{}).hidden};})()")
    # instant heal
    ev("(()=>{try{window.__JIU3D__.v5646.setPartyHp('karina',0.25);}catch(e){} return 1;})()")
    pg.wait_for_timeout(500)
    out['heal'] = ev("(()=>{const A=window.__JIU3D__; let hp=null; try{hp=A.v5646.partyHp();}catch(e){} return {hp:hp&&hp[0]&&hp[0].hp, hpMax:hp&&hp[0]&&hp[0].hpMax, mp:hp&&hp[0]&&hp[0].mp, mpMax:hp&&hp[0]&&hp[0].mpMax, keys:hp&&hp[0]?Object.keys(hp[0]).slice(0,20):null, inst:A.v5653.info().town.instantHeal};})()")
    # minimap real pointer click
    r = ev("(()=>{const el=document.getElementById('minimapWrap'); const b=el.getBoundingClientRect(); return {x:b.x+b.width/2, y:b.y+b.height/2, w:b.width, h:b.height};})()")
    pg.mouse.click(r['x'], r['y']); pg.wait_for_timeout(900)
    out['minimap'] = ev("(()=>{const A=window.__JIU3D__; const m=document.getElementById('worldMapModal'); return {open:!!(m&&getComputedStyle(m).display!=='none'), ledger:A.state.v5653MinimapTapOpen||null, wmOpen:!!A.state.wmOpen, r:" + json.dumps(r) + "};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_worldmap_open_1280.png'))
    ev("(()=>{const b=document.getElementById('btnWorldMapClose'); if(b) b.click(); else window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'})); return 1;})()"); pg.wait_for_timeout(500)
    # aura rest
    out['auraBefore'] = ev("(()=>{const A=window.__JIU3D__; const a=A.v5646.aura(); return {resting:a.resting, active:a.active};})()")
    ev("window.__JIU3D__.v5653.setAuraOff(7200000)"); pg.wait_for_timeout(1300)
    out['auraRest'] = ev("(()=>{const A=window.__JIU3D__; const a=A.v5646.aura(); let f=null,h=null; try{f=A.v5646.setFocus(10);}catch(e){f=String(e);} try{h=A.v5646.auraHealNow();}catch(e){h=String(e);} const i=A.v5653.info(); return {resting:a.resting, active:a.active, focus:f, heal:h, infoAura:i.aura, auraOffRemainText:null};})()")
    ev("window.__JIU3D__.v5653.clearAuraOff()"); pg.wait_for_timeout(1300)
    out['auraClear'] = ev("(()=>{const A=window.__JIU3D__; const a=A.v5646.aura(); return {resting:a.resting, active:a.active};})()")
    # VFX petal_revive direct
    pos = ev("(()=>{const A=window.__JIU3D__; const h=A.v5646.partyHp(); return h&&h[0]?{x:h[0].x,z:h[0].z}:null;})()")
    out['pos'] = pos
    ev("""(p)=>{ window.__vfxDone=null; const api=window.JIU_SEA_PETAL_REVIVE_VFX; window.__vfxId=api.play({mode:'petal_revive', x:p.x, z:p.z, onPlateFade:function(a){window.__vfxFade=a;}, onComplete:function(r){window.__vfxDone={off:r&&r.seaReviveAuraOffUntil, auraOffSec:r&&r.auraOffSec, plateAlpha:r&&r.plateAlpha, id:r&&r.id, mode:r&&r.mode};}}); return api.activeCount(); }""", pos)
    pg.wait_for_timeout(1200)
    out['petalMid'] = ev("(()=>{const api=window.JIU_SEA_PETAL_REVIVE_VFX; return {active:api.activeCount(), id:window.__vfxId, fade:window.__vfxFade, done:window.__vfxDone};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_petal_revive_mid_1280.png'))
    pg.wait_for_timeout(2100)
    out['petalEnd'] = ev("(()=>{const api=window.JIU_SEA_PETAL_REVIVE_VFX; return {active:api.activeCount(), done:window.__vfxDone, fade:window.__vfxFade};})()")
    # karina rune
    ev("""(p)=>{ const h=window.v5653KarinaRuneVfx(null, p.x+0.9, p.z+0.4); return h?h.id:null; }""", pos)
    pg.wait_for_timeout(900)
    out['runeMid'] = ev("(()=>{const api=window.JIU_SEA_PETAL_REVIVE_VFX; return {active:api.activeCount(), last:window.__JIU3D__.state.lastV5653KarinaRune||null};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_karina_rune_mid_1280.png'))
    pg.wait_for_timeout(2400)
    out['runeEnd'] = ev("(()=>{const api=window.JIU_SEA_PETAL_REVIVE_VFX; return {active:api.activeCount()};})()")
    # spirit icon after engraving
    out['spirit0'] = ev("window.__JIU3D__.v5653.info().spiritIcon")
    ev("window.__JIU3D__.v5646.setElement('karina','fire')"); pg.wait_for_timeout(1200)
    out['spirit1'] = ev("(()=>{const A=window.__JIU3D__; let ic=null; try{ic=A.v5646.info().spirit.icon;}catch(e){} return {info:A.v5653.info().spiritIcon, apiIcon:ic};})()")
    ev("window.__JIU3D__.v5646.setElement('karina','frost')"); pg.wait_for_timeout(1200)
    out['spirit2'] = ev("(()=>{const A=window.__JIU3D__; let ic=null; try{ic=A.v5646.info().spirit.icon;}catch(e){} return {info:A.v5653.info().spiritIcon, apiIcon:ic};})()")
    out['lift'] = ev("(()=>{const A=window.__JIU3D__; return [0.5,0.95,1.3,1.7,2.2,2.8].map(t=>+A.v5653.liftHeightWu(t,0).toFixed(3));})()")
    # bridge boss sealed/open/kill
    ev("window.__JIU3D__.debugSetLevel(20)")
    ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(7000)
    ev("window.__JIU3D__.v5653.teleportUV(0.5, 0.40)"); pg.wait_for_timeout(800)
    out['bossNear'] = ev("(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); return {boss:i.boss, sealed:i.gateSealed};})()")
    ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(4000)
    out['sealedAttack'] = ev("(()=>{const i=window.__JIU3D__.v5653.info(); return {boss:i.boss, blocked:i.gateBlocked};})()")
    ev("window.__JIU3D__.setAuto(false)"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.debugSetLevel(25)"); pg.wait_for_timeout(1200)
    ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(5000)
    out['openAttack'] = ev("(()=>{const i=window.__JIU3D__.v5653.info(); return {boss:i.boss, blocked:i.gateBlocked};})()")
    ev("window.__JIU3D__.setAuto(false)"); pg.wait_for_timeout(300)
    out['kill'] = ev("window.__JIU3D__.v5653.testKillGateBoss()")
    pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(OUT, 'v5653_key_drop_1280.png'))
    out['errs'] = s.errs[:15]; out['badResp'] = s.bad[:15]; out['errList'] = ev("window.__errors||[]")
    s.close()
srv.shutdown()
safe={}
for kk,vv in out.items():
    try:
        tt=json.dumps(vv, ensure_ascii=False)
        safe[kk]=json.loads(tt[:60000])
    except Exception as e:
        safe[kk]='ERR:'+type(vv).__name__+':'+str(e)[:100]
out=safe
json.dump(out, open(os.path.join(OUT, 'probe_v5653_misc.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:6500])
