import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655smoke3')
    ev = s.ev; pg = s.pg
    pg.wait_for_timeout(1500)
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
    print('AUDIO', json.dumps(ev("()=>({unlocked:window.__JIU3D__.state.audioUnlocked, soundOn:window.__JIU3D__.state.soundOn, ctx: !!window.__JIU3D__.state.audioUnlocked})")))
    pg.mouse.click(640, 360); pg.wait_for_timeout(400)
    # wait for ambience load
    for i in range(40):
        st = ev("()=>{const i=window.__JIU3D__.v5655.info().ambience; return i;}")
        if st and st.get('ready'): break
        pg.wait_for_timeout(500)
    print('AMB', json.dumps(st, ensure_ascii=False)[:1200])
    pg.wait_for_timeout(2500)
    print('AMB2', json.dumps(ev("()=>window.__JIU3D__.v5655.info().ambience.debug")))
    # teleport to south_beach & lagoon to see zone switching
    ev("()=>window.__JIU3D__.v5639.teleportUV(0.4721, 0.8543)")
    pg.wait_for_timeout(1200)
    print('AMB_beach', json.dumps(ev("()=>{const a=window.__JIU3D__.v5655.info().ambience; return {zone:a.debug.zone, zoneSeen:a.zoneSeen, calls:a.zoneCalls, loop:a.debug.loopActive, env:a.debug.env, stems:a.debug.stems};}")))
    ev("()=>window.__JIU3D__.v5639.teleportUV(0.58, 0.9086)")
    pg.wait_for_timeout(1200)
    print('AMB_lagoon', json.dumps(ev("()=>{const a=window.__JIU3D__.v5655.info().ambience; return {zone:a.debug.zone, zoneSeen:a.zoneSeen, calls:a.zoneCalls, stems:a.debug.stems};}")))
    ev("()=>window.__JIU3D__.debugSwitchMap('bridge')")
    pg.wait_for_timeout(2500)
    print('AMB_bridge', json.dumps(ev("()=>({amb:(window.__JIU3D__.v5655.info().ambience||{}).debug, bridge:(window.__JIU3D__.v5653.info().bridge||{}).ambience||null})")))
    print('ERR', ev("()=>window.__errors||[]"), s.errs[:8], s.bad[:8])
    s.close()
srv.shutdown()
