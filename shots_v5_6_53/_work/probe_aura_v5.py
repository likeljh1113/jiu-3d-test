import os, sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'shots_v5_6_53/_work')
srv = start_server(9005); out = {}
with sync_playwright() as pw:
    s = Session(pw, port=9005, viewport=(1280, 720), dsf=1); s.boot('v5653av'); ev = s.ev; pg = s.pg
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(400)
    ev("window.__JIU3D__.debugNoSpawn(true)")
    out['g'] = ev("(()=>{try{return window.__JIU3D__.debugGrant({key:'sea', grade:'hidden'});}catch(e){return {e:String(e)};}})()")
    pg.wait_for_timeout(2500)
    out['aura1'] = ev("(()=>{const A=window.__JIU3D__; const a=A.v5646.aura(); let sl=null; try{sl=A.v5646.info().seaSlots;}catch(e){} return {active:a.active, texSrc:a.texSrc, texW:a.texW, texH:a.texH, gallery:a.gallery, seaSlots:sl};})()")
    ev("(()=>{try{window.__JIU3D__.v5643?null:null;}catch(e){} return 1;})()")
    # force rebuild to put sea in party (party max 1)
    out['party'] = ev("(()=>{const A=window.__JIU3D__; try{ const p=A.v5646.partyHp(); return p.map(x=>({cid:x.cid,name:x.name,key:x.key})); }catch(e){return String(e);}})()")
    pg.wait_for_timeout(1500)
    out['aura2'] = ev("(()=>{const A=window.__JIU3D__; const a=A.v5646.aura(); return {active:a.active, ownerCid:a.ownerCid, texSrc:a.texSrc, texW:a.texW, texH:a.texH, scale:a.scale, diag:A.state.v5652AuraDiag||null};})()")
    pg.screenshot(path=os.path.join(OUT, 'v5653_aura_v5_1280.png'))
    out['errs'] = s.errs[:10]; out['badResp'] = s.bad[:10]; out['errList'] = ev("window.__errors||[]")
    s.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False)[:2500])
