#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.54 ① 카리나 AAA 마법진 각인 스윕 — 정확 프레임 스샷 (debugHold 로 fx.t 고정 후 캡처)
· 섬 실제 「영혼 수확」 스킬 발동 (t 0.45 · 0.88 · 1.25 · 1.60 · 2.05 · 2.45)
· 밝은 대교(br_plaza) · 어두운 지하묘지 직접 play (t 0.45 · 0.88 · 1.25 · 1.60 · 2.05)
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H

SHOTS = os.path.join(HERE, 'shots'); os.makedirs(SHOTS, exist_ok=True)
TH = [0.45, 0.88, 1.25, 1.60, 2.05, 2.45]
res = {'shots': [], 'env': {}}
H.start_server()
with H.sync_playwright() as pw:
    s = H.Session(pw, viewport=(1280, 720))
    try:
        s.boot(); pg = s.pg; pg.wait_for_timeout(1400)
        A = lambda js: pg.evaluate(js)
        pg.wait_for_function("()=>{const i=window.__JIU3D__.v5654.info(); return i.sweep.api && i.sweep.api.sigilReady===true;}", timeout=30000)

        def capture_when(start_delay=0.0, limits=(0, 0, 0, 0, 0)):
            """현재 활성 fx[0] 의 t 가 TH 를 넘을 때마다 홀드→스샷→해제"""
            done = set(); t0 = time.time()
            while time.time() - t0 < 40:
                d = A("()=>{const a=window.__JIU3D__.v5654.info().sweep.api.debug||[]; return a.length?a[0]:null;}")
                if not d:
                    if done: break
                    pg.wait_for_timeout(100); continue
                for i, th in enumerate(TH):
                    if i in done: continue
                    if d['t'] >= th:
                        A("()=>window.JIU_KARINA_CIRCLE_SWEEP_VFX.debugHold(true)")
                        pg.wait_for_timeout(180)
                        # 스샷 시점의 실측 t
                        d2 = A("()=>{const a=window.__JIU3D__.v5654.info().sweep.api.debug||[]; return a.length?{t:a[0].t,count:a[0].count,stage:a[0].stage,smoke:a[0].smoke,smokeA:a[0].smokeAlphaMax,smokeInst:a[0].smokeInstances}:null;}")
                        if d2:
                            fn = os.path.join(SHOTS, limits[0] % ('t%03d' % int(round(d2['t'] * 100))))
                            pg.screenshot(path=fn)
                            res['shots'].append({'file': os.path.basename(fn), 't': d2['t'], 'stage': d2['stage'], 'count': d2['count'], 'smoke': d2['smokeInst'], 'smokeA': d2['smokeA']})
                            print('SHOT', os.path.basename(fn), 't=%.3f' % d2['t'], d2['stage'], 'smokeInst', d2['smokeInst'])
                        A("()=>window.JIU_KARINA_CIRCLE_SWEEP_VFX.debugHold(false)")
                        done.add(i)
                        break
                if len(done) >= len(TH):
                    break
                pg.wait_for_timeout(70)
            return done

        # ── 1) 섬 — 실제 「영혼 수확」 발동
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(20); A.setAuto(false); A.debugNoSpawn(false); A.teleportIslandZone('kobalt'); return 1;}")
        pg.wait_for_timeout(900)
        for i in range(60):
            kob = A("()=>{try{const e=window.__JIU3D__.debugSpawn('kobalt'); return e?{id:e.id}:null;}catch(e){return null;}}")
            if kob and kob.get('id'): break
            pg.wait_for_timeout(500)
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
        A("()=>window.__JIU3D__.v5626.setLeaderKey('karina')")
        pg.wait_for_timeout(900)
        A("()=>window.__JIU3D__.v5619HarvestSetup()")
        pc = A("()=>window.__JIU3D__.v5651.probeCast('karina',{clearGcd:true})")
        print('probeCast:', json.dumps(pc, ensure_ascii=False)[:160])
        done = capture_when(limits=('sweep_island_%s.png',))
        # 완료 대기
        for i in range(80):
            if A("()=>!!window.__JIU3D__.v5654.info().sweep.lastComplete"): break
            pg.wait_for_timeout(200)
        res['island_done'] = sorted(done)
        res['island_complete'] = A("()=>window.__JIU3D__.v5654.info().sweep.lastComplete")

        # ── 2) 밝은 대교 (br_plaza) / 어두운 지하묘지 — 직접 play + 홀드 캡처
        for mapkey, uv, tag in [('bridge', (0.5, 0.62), 'bright_bridge'), ('catacomb', (0.5, 0.52), 'dark_catacomb')]:
            try:
                A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
                pg.evaluate("(k)=>window.__JIU3D__.debugSwitchMap(k)", mapkey)
                pg.wait_for_function("(k)=>window.__JIU3D__.state.map===k", arg=mapkey, timeout=30000)
                pg.wait_for_timeout(5000)
                pg.evaluate("([u,v])=>window.__JIU3D__.v5653.teleportUV(u,v)", list(uv))
                pg.wait_for_timeout(2600)
                pos = A("()=>{const p=(window.__JIU3D__.v5626.party()||[])[0]||{}; return {x:p.x,z:p.z};}")
                A("()=>{try{window.JIU_SEA_PETAL_REVIVE_VFX.abortAll();}catch(e){} return 1;}")
                pg.evaluate("""([x,z])=>{const V=window.JIU_KARINA_CIRCLE_SWEEP_VFX; V.abortAll(); V.debugHold(false); V.play({x:x+0.55, z:z, sigilX:x, sigilZ:z, sigilRadiusM:1.9, targetY:1.05}); return 1;}""", [pos['x'], pos['z']])
                dres = capture_when(limits=('sweep_' + tag + '_%s.png',))
                res['env'][mapkey] = sorted(dres)
                A("()=>{try{window.JIU_KARINA_CIRCLE_SWEEP_VFX.debugHold(false); window.JIU_KARINA_CIRCLE_SWEEP_VFX.abortAll();}catch(e){} return 1;}")
                pg.wait_for_timeout(400)
            except Exception as e:
                res['env'][mapkey] = {'error': str(e)[:200]}

        res['console_errs'] = s.errs[:8]; res['http_bad'] = s.bad[:8]
        res['__errors'] = A("()=>(window.__errors||[]).slice()")
        print('errs', res['console_errs'], res['http_bad'], res['__errors'])
    finally:
        try: s.close()
        except Exception: pass
json.dump(res, open(os.path.join(HERE, 'shots_sweep_env_v5654.json'), 'w'), ensure_ascii=False, indent=1)
print('DONE shots', len(res['shots']), 'env', {k: (v if isinstance(v, dict) else len(v)) for k, v in res['env'].items()})
