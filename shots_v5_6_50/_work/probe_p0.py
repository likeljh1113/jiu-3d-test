import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5650 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('p0probe'); ev = s.ev
        out['starter'] = ev("window.__JIU3D__.v5650.p0.starter()")
        print('starter', out['starter'])
        prog = ev("window.__JIU3D__.v5642.prog()")
        print('boot prog', prog)
        out['boot_prog'] = prog
        # move near town plaza & disable spawn/auto potion issues
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugKillFieldEnemies(); A.setAuto(false); A.debugFreezeEnemies(true);}catch(e){} return 1;})()")
        print('mv', ev("window.__JIU3D__.debugMoveLeaderTo(0.55, 0.772)"))
        s.pg.wait_for_timeout(1200)
        print('leader', ev("window.__JIU3D__.teleportInfo().leader"))
        # drain lumen & potions, damage to 20%
        ev("(()=>{const A=window.__JIU3D__; try{A.debugSetLumen(0); const p=A.v5642.prog().pots||{}; A.debugGivePotion('red', -(p.red||0)); A.debugGivePotion('hi', -(p.hi||0)); A.debugGivePotion('green', -(p.green||0)); A.debugGivePotion('clear', -(p.clear||0));}catch(e){} return 1;})()")
        print('after drain prog', ev("window.__JIU3D__.v5642.prog()"))
        print('harm', ev("window.__JIU3D__.debugHarmLeader(0.2)"))
        out['harm'] = ev("window.__JIU3D__.v5647.leader.info().unit")
        log = []
        guard_seen = None
        t0 = time.time()
        for i in range(150):
            s.pg.wait_for_timeout(300)
            snap = ev("(()=>{try{const A=window.__JIU3D__; const ar=A.v5629.autoReturn(); const g=A.v5650.p0.brokeGuard(); const L=A.teleportInfo().leader; const rd=A.v5650.road.audit().last; return {ph:ar.phase, act:ar.active, cd:ar.cd, ev:(ar.data&&ar.data.events||[]).map(e=>e.type+':'+(e.t||'')), g:g&&{at:g.at, healed:g.healed, count:g.count, zone:g.zoneId}, L:L, hp:(()=>{try{return A.v5647.leader.info().unit;}catch(e){return null;}})(), autoMove:(()=>{try{return A.state.autoMoveTarget||null;}catch(e){return null;}})(), road:rd};}catch(e){return {err:String(e)};}})()")
            ph = (snap or {}).get('ph')
            evs = (snap or {}).get('ev') or []
            if not log or log[-1].get('ph') != ph or log[-1].get('ev') != evs:
                log.append({'t': round(time.time() - t0, 1), 'ph': ph, 'act': snap.get('act'), 'cd': snap.get('cd'), 'ev': evs[-4:], 'g': snap.get('g'), 'L': snap.get('L'), 'hp': snap.get('hp')})
                print('  ', log[-1]['t'], ph, 'cd', snap.get('cd'), 'ev', evs[-3:], 'L', snap.get('L'), 'g', snap.get('g'), 'hp', snap.get('hp'))
            if snap.get('g') and not guard_seen:
                guard_seen = snap.get('g'); out['guard_at'] = round(time.time() - t0, 1)
                s.pg.screenshot(path='raw/p0_broke_guard.png')
            if guard_seen and ph == 'idle' and not (snap.get('act')):
                break
        out['log'] = log
        s.pg.wait_for_timeout(1200)
        out['final'] = ev("(()=>{try{const A=window.__JIU3D__; return {leader:A.teleportInfo().leader, autoMove:A.state.autoMoveTarget||null, road:A.v5650.road.audit().last, ar:A.v5629.autoReturn(), g:A.v5650.p0.brokeGuard(), prog:A.v5642.prog()};}catch(e){return String(e);}})()")
        print('final', json.dumps(out['final'], ensure_ascii=False)[:1600])
        s.pg.screenshot(path='raw/p0_after_guard.png')
        print('errs', s.errs[:5], 'bad', s.bad[:4], '__errors', ev("(window.__errors||[]).slice(0,4)"))
    finally:
        s.close()
json.dump(out, open('probe_p0_out.json', 'w'), ensure_ascii=False, indent=1)
