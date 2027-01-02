import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655smoke')
    ev = s.ev
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    s.pg.wait_for_timeout(2000)
    i = ev("()=>window.__JIU3D__.v5655.info()")
    print('EXP', json.dumps(i['exp'], ensure_ascii=False))
    print('SPIRE', json.dumps(i['spire'], ensure_ascii=False)[:800])
    print('SPLASH', json.dumps(i['splash'], ensure_ascii=False)[:500])
    print('CHAT', json.dumps(i['coastal']['chatter'], ensure_ascii=False)[:300])
    print('LORE', json.dumps(i['coastal']['lorePack'], ensure_ascii=False))
    print('LOADED', json.dumps(i['coastal']['loaded'], ensure_ascii=False))
    print('CR', json.dumps(i['crossroads'], ensure_ascii=False)[:400])
    print('STATE', json.dumps(ev("()=>({map:window.__JIU3D__.state.map, playing:window.__JIU3D__.state.playing, zone: window.__JIU3D__.state.zoneDef&&window.__JIU3D__.state.zoneDef.id, lv: window.__JIU3D__.debugLeaderUV?window.__JIU3D__.debugLeaderUV():null})"), ensure_ascii=False))
    print('ERRORS', ev("()=>window.__errors ? window.__errors.slice(0,20) : []"))
    print('CONSOLE', s.errs[:10])
    print('BAD', s.bad[:10])
    s.close()
srv.shutdown()
