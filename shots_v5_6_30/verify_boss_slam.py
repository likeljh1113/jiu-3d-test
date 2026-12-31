#!/usr/bin/env python3
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_30/raw'; MP = f'{ROOT}/shots_v5_6_30/metrics_v5630.json'
M = json.load(open(MP, encoding='utf-8'))
with sync_playwright() as p:
    httpd = start_server(port=9010); s = Session(p, port=9010, viewport=(1280, 720))
    try:
        s.boot('v5630bslam')
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); return A.switchMap('boss_catacomb');})()")
        boss = None
        for i in range(46):
            s.pg.wait_for_timeout(700)
            boss = s.ev("(()=>{const A=window.__JIU3D__; const e=A.v5629.enemies().find(x=>x.kind==='morgas_boss'); return e||null;})()")
            if boss: break
        print('[boss]', json.dumps(boss, ensure_ascii=False)[:200])
        # 보스 바로 앞으로 리더 워프 → 자연 telegraph 유도 관찰 + probe
        pr = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const b=A.v5629.enemies().find(x=>x.kind==='morgas_boss');
          V.warp(b.x+2.6, b.z+0.2); return {b:{id:b.id,x:b.x,z:b.z}, warp:!!V.warp};})()""")
        s.pg.wait_for_timeout(1200)
        probe = s.ev("(()=>window.__JIU3D__.v5630.bossSlamProbe(0.3))()")
        print('[probe]', json.dumps(probe, ensure_ascii=False)[:1200])
        # 스크린샷 — f6(0.25s) 정점
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.freeze(true); return A.v5629.setClock(0.25);})()")
        s.pg.wait_for_timeout(400); s.pg.screenshot(path=f'{RAW}/ver_boss_slam_t250.png')
        s.ev("(()=>{const A=window.__JIU3D__; return A.v5629.setClock(0.125);})()")
        s.pg.wait_for_timeout(350); s.pg.screenshot(path=f'{RAW}/ver_boss_slam_t125.png')
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.setClock(0.42); return 1;})()")
        s.pg.wait_for_timeout(350); s.pg.screenshot(path=f'{RAW}/ver_boss_slam_t420.png')
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.freeze(false); return 1;})()")
        # 자연 발동: 보스가 실제로 telegraph 를 쓰는지 관찰 (최대 80초)
        nat = None
        for i in range(80):
            s.pg.wait_for_timeout(1000)
            t = s.ev("(()=>{const A=window.__JIU3D__; return {last:A.state.lastTelegraph||null, slam:A.state.lastBossMorgasSlam||null, hit:A.state.lastTelegraphHit||null, legacy:document.querySelectorAll('canvas').length};})()")
            if t.get('last') and t['last'].get('visual') == 'morgas_blood_slam':
                nat = t; break
        print('[natural]', json.dumps(nat, ensure_ascii=False)[:700])
        M['boss_slam'] = {'boss': boss, 'probe': probe, 'natural': nat, 'errs': s.errs[:5], 'bad': s.bad[:5]}
        print('errs', s.errs[:4], 'bad', s.bad[:4])
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()
json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
