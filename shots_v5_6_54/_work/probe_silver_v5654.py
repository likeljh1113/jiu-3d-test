#!/usr/bin/env python3
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H
H.start_server()
res = {}
with H.sync_playwright() as pw:
    s = H.Session(pw, viewport=(1280, 720))
    try:
        s.boot(); pg = s.pg; pg.wait_for_timeout(1200)
        A = lambda js: pg.evaluate(js)
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(25); A.v5653.forceKey(); A.debugSwitchMap('silver_citadel'); return 1;}")
        pg.wait_for_function("()=>window.__JIU3D__.state.map==='silver_citadel'", timeout=30000)
        pg.wait_for_timeout(5000)
        A("()=>window.__JIU3D__.v5653.teleportUV(0.47635, 0.45664)")
        pg.wait_for_timeout(2500)
        npcs = A("()=>window.__JIU3D__.v5653.npcList()")
        res['npcs'] = npcs
        now0 = A("()=>window.__JIU3D__.v5654.info().reunion.now")
        res['now0'] = now0
        irin = None
        for n in (npcs or {}).get('npcs', []):
            if n['id'] == 'sc_scroll': irin = n
        if irin:
            pg.evaluate("([x,z])=>window.__JIU3D__.debugTeleport(x,z)", [irin['x'] + 0.25, irin['z'] + 0.55])
            pg.wait_for_timeout(1800)
        res['now1'] = A("()=>window.__JIU3D__.v5654.info().reunion.now")
        A("()=>{window.__JIU3D__.v5654.reset(); window.__JIU3D__.v5654.flush(); return 1;}")
        last = None
        for i in range(20):
            r = A("()=>window.__JIU3D__.v5654.info().reunion")
            if r['count'] >= 1: last = r; break
            pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(HERE, 'shots', 'chatter_silver_lighthouse.jpg'))
        res['lighthouse'] = last and last['last']
        # tower_return at silver
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(35); A.v5654.reset(); A.v5654.flush(); return 1;}")
        last2 = None
        for i in range(20):
            r = A("()=>window.__JIU3D__.v5654.info().reunion")
            if r['count'] >= 1: last2 = r; break
            pg.wait_for_timeout(300)
        res['tower'] = last2 and last2['last']
        res['errs'] = s.errs[:5]; res['bad'] = s.bad[:5]; res['__errors'] = A("()=>(window.__errors||[]).slice()")
        print(json.dumps(res, ensure_ascii=False)[:1200])
    finally:
        try: s.close()
        except Exception: pass
json.dump(res, open(os.path.join(HERE, 'probe_silver_v5654.json'), 'w'), ensure_ascii=False, indent=1)
