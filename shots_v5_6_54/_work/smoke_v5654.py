#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.54 짧은 스모크 (짧은 세션 · 스샷 0) — 콘솔 0 · __errors 0 · 404 0 재확인 + 핵심 수치."""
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
        pg.wait_for_function("()=>{const i=window.__JIU3D__.v5654.info(); return i.sweep.api && i.sweep.api.sigilReady===true;}", timeout=30000)
        npcs = A("()=>window.__JIU3D__.v5653.npcList()")
        bess = [n for n in npcs['npcs'] if n['id'] == 'ti_potion'][0]
        pg.evaluate("([x,z])=>window.__JIU3D__.debugTeleport(x,z)", [bess['x'] + 0.25, bess['z'] + 0.55])
        pg.wait_for_timeout(2000)
        A("()=>{window.__JIU3D__.v5654.reset(); window.__JIU3D__.v5654.flush(); return 1;}")
        pg.wait_for_timeout(1500)
        res['chat'] = A("()=>window.__JIU3D__.v5654.info().reunion.last")
        # harvest
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(20); A.setAuto(false); A.debugNoSpawn(false); A.teleportIslandZone('kobalt'); return 1;}")
        pg.wait_for_timeout(900)
        for i in range(60):
            if A("()=>{try{const e=window.__JIU3D__.debugSpawn('kobalt'); return !!(e&&e.id);}catch(e){return false;}}"): break
            pg.wait_for_timeout(500)
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
        A("()=>window.__JIU3D__.v5626.setLeaderKey('karina')"); pg.wait_for_timeout(900)
        A("()=>window.__JIU3D__.v5619HarvestSetup()")
        A("()=>window.__JIU3D__.v5651.probeCast('karina',{clearGcd:true})")
        t0 = time.time(); comp = None
        while time.time() - t0 < 40:
            comp = A("()=>window.__JIU3D__.v5654.info().sweep.lastComplete")
            if comp: break
            pg.wait_for_timeout(200)
        res['complete'] = comp and {k: comp[k] for k in ['count', 'absorbed', 'drawCalls', 'elapsed', 'smokeEmitted', 'sigilRadiusM']}
        res['lastHarvest'] = A("()=>{const h=window.__JIU3D__.state.lastHarvest; return h?{runeRingSuppressed:h.runeRingSuppressed,sweep:h.v5654Sweep}:null;}")
        res['console_errs'] = s.errs[:6]; res['bad'] = s.bad[:6]; res['__errors'] = A("()=>(window.__errors||[]).slice()")
        print(json.dumps(res, ensure_ascii=False)[:700])
    finally:
        try: s.close()
        except Exception: pass
json.dump(res, open(os.path.join(HERE, 'smoke_v5654.json'), 'w'), ensure_ascii=False, indent=1)
ok = (not res.get('console_errs')) and (not res.get('bad')) and (not res.get('__errors')) and res.get('complete') and res['complete']['count'] == 36
print('SMOKE', 'PASS' if ok else 'FAIL')
