import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5650 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('trav50'); ev = s.ev
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugKillFieldEnemies(); A.setAuto(false);}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(500)
        # NPC collider check (potion npc)
        n = ev("window.__JIU3D__.v5630.npcs()")[0]
        uv = ev("([x,z])=>window.__JIU3D__.debugWorldUV(x,z)", [n['x'], n['z']])
        print('colAt npc', ev("([x,z])=>window.__JIU3D__.v5629.colAt(x,z,0.13)", [n['x'], n['z']]))
        print('move to npc exact', ev("([u,v])=>window.__JIU3D__.debugMoveLeaderTo(u,v)", [uv['u'], uv['v']]))
        s.pg.wait_for_timeout(900)
        print('leader at npc', ev("window.__JIU3D__.teleportInfo().leader"), 'colAt', ev("([x,z])=>window.__JIU3D__.v5629.colAt(x,z,0.13)", [n['x'], n['z']]))
        out['npc_collider'] = ev("([x,z])=>({col:window.__JIU3D__.v5629.colAt(x,z,0.13),npc:[x,z]})", [n['x'], n['z']])
        s.pg.screenshot(path='raw/npc_stand_on.png')
        # travelTo test (#89346)
        a0 = ev("window.__JIU3D__.v5650.road.audit()")
        out['before'] = {'pathsV5650': a0.get('pathsV5650'), 'navStats': a0.get('navStats')}
        print('before', out['before'])
        r = ev("(()=>{try{return window.__JIU3D__.v5642.travelTo('ruins','auto');}catch(e){return String(e);}})()")
        print('travelTo', str(r)[:300])
        out['travelTo'] = str(r)[:300]
        s.pg.wait_for_timeout(2500)
        a1 = ev("window.__JIU3D__.v5650.road.audit()")
        out['after'] = {'pathsV5650': a1.get('pathsV5650'), 'last': a1.get('last'), 'navStats': a1.get('navStats')}
        print('after', json.dumps(out['after'], ensure_ascii=False)[:600])
        mv = ev("(()=>{try{const A=window.__JIU3D__; return {autoMove:A.state.autoMoveTarget||null, leader:A.teleportInfo().leader, nav:(A.v5629.navOf? A.v5629.navOf():null)};}catch(e){return String(e);}})()")
        print('move', json.dumps(mv, ensure_ascii=False)[:600])
        out['move'] = mv
        # wait more to see path recompute while walking
        s.pg.wait_for_timeout(3000)
        a2 = ev("window.__JIU3D__.v5650.road.audit()")
        print('later paths', a2.get('pathsV5650'), 'lastPct', (a2.get('last') or {}).get('roadPct'), 'leader', ev("window.__JIU3D__.teleportInfo().leader"))
        out['later'] = {'pathsV5650': a2.get('pathsV5650'), 'last': a2.get('last')}
        print('errs', s.errs[:4], 'bad', s.bad[:4])
    finally:
        s.close()
json.dump(out, open('probe_travel_out.json', 'w'), ensure_ascii=False, indent=1)
