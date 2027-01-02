import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5650 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('aura50b'); ev = s.ev
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugKillFieldEnemies(); A.setAuto(false); A.teleportIslandZone('sanctuary');}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(1500)
        print('applySea', str(ev("window.__JIU3D__.v5647.leader.applySea()"))[:120])
        s.pg.wait_for_timeout(2000)
        # add ally knight companion to party
        print('addAlly', str(ev("(()=>{try{const A=window.__JIU3D__; const r=A.debugAddKnightHero('garent','epic'); return r;}catch(e){return String(e);}})()"))[:200])
        print('owned', str(ev("(()=>{try{const A=window.__JIU3D__; const c=A.v5647.leader.info(); return null;}catch(e){return String(e);}})()")))
        ids = ev("(()=>{try{const A=window.__JIU3D__; const o=(A.state&&A.state.save&&A.state.save.owned)||null; return null;}catch(e){return null;}})()")
        # set party via exposed save? use v5629? Try debugSetParty with ids from owned list via v5642.prog? Simplest: use A.debugSetParty with all owned ids from codex API
        owned = ev("(()=>{try{return window.__JIU3D__.partyInfo? window.__JIU3D__.partyInfo(): null;}catch(e){return String(e);}})()")
        print('partyInfo', str(owned)[:300])
        # fallback: use comp list from API 'v5629.cmd'? skip ally if fail
        s.pg.wait_for_timeout(600)
        # damage party 30%
        print('dmg', ev("window.__JIU3D__.debugHpAll(0.30)"))
        s.pg.wait_for_timeout(100)
        ticks = []; shot = False
        prev = -1
        for i in range(70):
            s.pg.wait_for_timeout(150)
            a = ev("window.__JIU3D__.v5646.info().aura")
            lh = (a or {}).get('lastHeal')
            tk = (a or {}).get('ticks') or 0
            if lh and tk != prev:
                if prev < 0 and pk_first if False else False: pass
                if lh.get('at') != (ticks[-1].get('at') if ticks else None):
                    ticks.append(lh)
                    fl = ev("window.__JIU3D__.floaterRects()")
                    print('TICK', tk, json.dumps(lh, ensure_ascii=False)[:600])
                    print('  floaters', json.dumps(fl, ensure_ascii=False)[:400])
                    if not shot and lh.get('healedAny'):
                        shot = True; s.pg.screenshot(path='raw/aura_heal_tick.png')
                prev = tk
                if len(ticks) >= 3 and shot: break
        out['ticks'] = ticks
        out['cfg'] = ev("(()=>{const c=window.__JIU3D__.v5646.cfg(); return {AURA_RADIUS_M:c.AURA_RADIUS_M, AURA_INNER_M:c.AURA_INNER_M, HEAL_TICK_S:c.HEAL_TICK_S, WU_PER_M:c.WU_PER_M};})()")
        out['aura'] = ev("window.__JIU3D__.v5646.info().aura")
        print('errs', s.errs[:4])
    finally:
        s.close()
json.dump(out, open('probe_aura2_out.json', 'w'), ensure_ascii=False, indent=1)
