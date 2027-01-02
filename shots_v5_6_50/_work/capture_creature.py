import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5650 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(W, 'raw')
KEYS = ['winter_boss_dragon', 'fire_dragon', 'abyssal_broodmother_boss', 'amber_queen_ant_boss']
only = sys.argv[1:] if len(sys.argv) > 1 else None
out = []
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('crecap')
        ev = s.ev
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugKillFieldEnemies(); A.setAuto(false); A.debugSetLevel(40); A.debugHpAll(1); A.teleportIslandZone('sanctuary'); A.debugFreezeEnemies(true);}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(1600)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugHpAll(1);}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(300)
        for key in KEYS:
            if only and key not in only: continue
            ev("window.__JIU3D__.debugKillAll()"); s.pg.wait_for_timeout(800)
            ev("(()=>{const A=window.__JIU3D__; try{A.setAuto(false); A.debugNoSpawn(true); A.debugHpAll(1); A.debugFreezeEnemies(true);}catch(e){} return 1;})()")
            try:
                ev("([k])=>window.__JIU3D__.setGalleryChar(k)", [key]); s.pg.wait_for_timeout(1600)
                ev("window.__JIU3D__.setView('battle')"); s.pg.wait_for_timeout(700)
            except Exception as e:
                print('preload warn', str(e)[:120])
            ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugHpAll(1);}catch(e){} return 1;})()")
            L = ev("window.__JIU3D__.teleportInfo().leader")
            if key == 'fire_dragon':
                sp = ev("([x,z])=>{try{return window.__JIU3D__.v5642.spawnFireDragon(x,z);}catch(e){return String(e);}}", [L['x'] + 1.9, L['z'] - 0.15])
            else:
                sp = ev("([k,x,z])=>window.__JIU3D__.debugSpawnAt(k,x,z)", [key, L['x'] + 1.9, L['z'] - 0.15])
            print('spawn', key, str(sp)[:120])
            rec = {'key': key, 'spawn': sp, 'shots': []}
            def ensure_alive():
                alive = ev("([k])=>{try{return (window.__JIU3D__.v5629.enemies()||[]).some(e=>e.kind===k);}catch(e){return false;}}", [key])
                if alive: return True
                Lx = ev("window.__JIU3D__.teleportInfo().leader")
                if key == 'fire_dragon':
                    ev("([x,z])=>{try{return window.__JIU3D__.v5642.spawnFireDragon(x,z);}catch(e){return String(e);}}", [Lx['x'] + 1.9, Lx['z'] - 0.15])
                else:
                    ev("([k,x,z])=>window.__JIU3D__.debugSpawnAt(k,x,z)", [key, Lx['x'] + 1.9, Lx['z'] - 0.15])
                s.pg.wait_for_timeout(120)
                return ev("([k])=>{try{return (window.__JIU3D__.v5629.enemies()||[]).some(e=>e.kind===k);}catch(e){return false;}}", [key])
            for sid, wait_ms, force in [('roar_a', 160, False), ('roar_b', 420, False), ('idle', 1500, False), ('windup', 330, True), ('strike', 320, False)]:
                ensure_alive()
                if sid == 'roar_a':
                    ensure_alive()
                if force:
                    fa = ev("(()=>{try{const A=window.__JIU3D__; A.debugFreezeEnemies(false); A.debugHpAll(1); return A.debugForceEnemyAttack(0, 1.4);}catch(e){return String(e);}})()")
                    print('    force attack ->', fa)
                s.pg.wait_for_timeout(wait_ms)
                ev("(()=>{try{window.__JIU3D__.debugHpAll(1);}catch(e){} return 1;})()")
                rep = ev("(k)=>window.__JIU3D__.v5650.creature.unitReport(k)", key)
                path = os.path.join(RAW, 'cr_%s_%s.png' % (key, sid))
                s.pg.screenshot(path=path)
                rec['shots'].append({'id': sid, 'shot': path, 'report': rep})
                print('  ', sid, 'where=', (rep or {}).get('where'), 'act=', (rep or {}).get('act'), 'p=', (rep or {}).get('actP'), 'maxDeg=', (rep or {}).get('maxDeg'), (rep or {}).get('maxBone'), 'nBones=', len((rep or {}).get('bones') or {}))
            out.append(rec)
        ev("(()=>{try{window.__JIU3D__.debugKillAll();}catch(e){} return 1;})()")
        print('errs', s.errs[:5], 'bad', s.bad[:5])
        print('__errors', ev("(window.__errors||[]).slice(0,4)"))
    finally:
        s.close()
json.dump(out, open(os.path.join(W, 'creature_capture_report.json'), 'w'), ensure_ascii=False, indent=1)
