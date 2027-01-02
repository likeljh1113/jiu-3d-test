#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.55 검수용 클린 스크린샷 — 짧은 새 세션(그룹 A: 섬 v2 · 수변 3인방 · env · 첨벙 / 그룹 B: 포탈 2)으로 소프트렌더 장기 세션 아티팩트 회피."""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H

SHOTS = os.path.join(HERE, 'shots')
os.makedirs(SHOTS, exist_ok=True)
R = {}
H.start_server()
with H.sync_playwright() as pw:
    # ── 그룹 A ──
    s = H.Session(pw, viewport=(1280, 720))
    try:
        s.boot('v5655shotsA'); pg = s.pg; pg.wait_for_timeout(1200)
        A = lambda js, arg=None: (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
        # 01 광장·부스·NPC
        A("()=>window.__JIU3D__.v5639.teleportUV(0.148, 0.470)")
        pg.wait_for_timeout(2200)
        pg.screenshot(path=os.path.join(SHOTS, 's01_plaza_booths.png'))
        # 02 크랩맨 (남부 백사장)
        A("()=>window.__JIU3D__.v5639.teleportUV(0.4721, 0.8543)")
        pg.wait_for_timeout(900)
        c1 = A("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; const e=A.debugSpawn('crabman', l.x+1.15, l.z+0.1); return e?{kind:e.kind}:null;}")
        pg.wait_for_timeout(1300)
        pg.screenshot(path=os.path.join(SHOTS, 's02_crabman_beach.png'))
        R['crabman'] = c1
        # 03 머맨 (얕은 여울)
        A("()=>window.__JIU3D__.v5639.teleportUV(0.58, 0.9086)")
        pg.wait_for_timeout(900)
        c2 = A("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; const e=A.debugSpawn('merman', l.x+1.15, l.z+0.1); return e?{kind:e.kind}:null;}")
        pg.wait_for_timeout(1300)
        pg.screenshot(path=os.path.join(SHOTS, 's03_merman_lagoon.png'))
        R['merman'] = c2
        # 04 라미아 (다크 연못) + 반딧불
        A("()=>window.__JIU3D__.v5639.teleportUV(0.5361, 0.6834)")
        pg.wait_for_timeout(1500)
        c3 = A("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; const e=A.debugSpawn('lamia', l.x+1.25, l.z+0.1); return e?{kind:e.kind}:null;}")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(SHOTS, 's04_lamia_dark_pond.png'))
        R['lamia'] = c3
        # 05 라미아 전조 말풍선
        c4 = A("()=>{const A=window.__JIU3D__; const e={x:A.manualInfo().leader.x+1.25, z:A.manualInfo().leader.z+0.1, kind:'lamia', base:1.4125}; const r=A.v5655.say('lamia','telegraph', e); return r;}")
        pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(SHOTS, 's05_lamia_bubble.png'))
        R['bubble'] = c4
        # 06 첨벙 — 얕은 여울 AUTO 보행 (파문이 살아있을 때 캡처)
        A("()=>{const A=window.__JIU3D__; A.debugKillAll&&A.debugKillAll(); A.setAuto(false); A.v5639.teleportUV(0.737, 0.883); return 1;}")
        pg.wait_for_timeout(1400)
        base = A("()=>window.__JIU3D__.v5652.splash.state().stats.plays")
        A("()=>{window.__JIU3D__.setAuto(true); return 1;}")
        got = False
        t0 = time.time()
        while time.time() - t0 < 25:
            pg.wait_for_timeout(70)
            st = A("()=>window.__JIU3D__.v5652.splash.state()")
            if st['active'] > 0:
                pg.screenshot(path=os.path.join(SHOTS, 's06_lagoon_splash.png'))
                got = True
                break
        A("()=>{window.__JIU3D__.setAuto(false); return 1;}")
        R['splash'] = {'got': got, 'state': A("()=>window.__JIU3D__.v5652.splash.state().stats")}
        # 07 반딧불 단독 — 연못 물가 (카메라 연못 중앙)
        A("()=>window.__JIU3D__.v5639.teleportUV(0.5532, 0.6942)")
        pg.wait_for_timeout(2000)
        pg.screenshot(path=os.path.join(SHOTS, 's07_pond_env_alive.png'))
        R['consoleA'] = s.errs[:5]; R['badA'] = s.bad[:5]; R['errA'] = A("()=>(window.__errors||[]).slice()")
    finally:
        try: s.close()
        except Exception: pass
    # ── 그룹 B: 포탈(석교·계단) — 새 세션 ──
    s = H.Session(pw, viewport=(1280, 720))
    try:
        s.boot('v5655shotsB'); pg = s.pg; pg.wait_for_timeout(1200)
        A = lambda js, arg=None: (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.debugSetLevel(15); return 1;}")
        pg.wait_for_timeout(600)
        # 08 3시 석교 (포탈 앞) 
        A("()=>window.__JIU3D__.v5639.teleportUV(0.965, 0.4993)")
        pg.wait_for_timeout(1600)
        pg.screenshot(path=os.path.join(SHOTS, 's08_east_causeway_portal.png'))
        # 09 ② 지하묘지 계단 입구 (포탈 트리거 잠시 봉인 후 촬영)
        A("()=>{const A=window.__JIU3D__; A.state.contPortalCd = 1e15; A.v5639.teleportUV(0.6302, 0.122); return 1;}")
        pg.wait_for_timeout(1800)
        pg.screenshot(path=os.path.join(SHOTS, 's09_catacomb_stairs.png'))
        # 10 3시 석교 포탈 → 대교 도착 (실제 전환 후)
        A("()=>{const A=window.__JIU3D__; A.state.contPortalCd = 0; A.v5639.teleportUV(0.9855, 0.4993); return 1;}")
        pg.wait_for_timeout(500)
        A("()=>{const A=window.__JIU3D__; A.state.contPortalCd=0; A.state.contPortalArmed=true; return 1;}")
        for _ in range(40):
            pg.wait_for_timeout(300)
            if A("()=>window.__JIU3D__.state.map") == 'bridge': break
        pg.wait_for_timeout(2200)
        pg.screenshot(path=os.path.join(SHOTS, 's10_bridge_arrival.png'))
        R['bridgeMap'] = A("()=>window.__JIU3D__.state.map")
        R['consoleB'] = s.errs[:5]; R['badB'] = s.bad[:5]; R['errB'] = A("()=>(window.__errors||[]).slice()")
    finally:
        try: s.close()
        except Exception: pass
json.dump(R, open(os.path.join(HERE, 'shots_v5655.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SHOTS DONE', json.dumps(R, ensure_ascii=False)[:900])
