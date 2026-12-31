#!/usr/bin/env python3
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_30/raw'; MP = f'{ROOT}/shots_v5_6_30/metrics_v5630.json'
M = json.load(open(MP, encoding='utf-8'))
out = {}
with sync_playwright() as p:
    httpd = start_server(port=9014); s = Session(p, port=9014, viewport=(1280, 720))
    try:
        s.boot('v5630p0c'); s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); return A.switchMap('boss_catacomb');})()")
        for i in range(40):
            s.pg.wait_for_timeout(600)
            if s.ev("(()=>window.__JIU3D__.v5629.enemies().some(e=>e.kind==='morgas_boss'))()"): break
        # 물약 0 · HP 35% 이하 · auto OFF · 자동이동 플래그 강제로 채워 최악 조건 재현
        tr = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630;
          A.v5629.setPots({red:0,hi:0,green:0,clear:0}); A.v5629.setHpFrac('karina', 0.30);
          try { A.v5601; } catch(e){}
          if (window.save) {}
          A.state.v5629Ar = { phase:'idle', timer:0, data:null, last:null }; A.state.autoReturnCd = 12;
          const r1 = V.autoReturnProbe(0.1, 3);
          return {map:A.state.map, autoFlag:(A.state.lastAutoReturn||null), r1};})()""")
        out['boss_emergency_trigger'] = tr
        print('[boss trigger]', json.dumps({'reason': (tr['autoFlag'] or {}).get('reason'), 'p0': (tr['autoFlag'] or {}).get('p0Emergency'), 'fromMap': (tr['autoFlag'] or {}).get('fromMap'), 'phase': tr['r1']['phase'], 'from': (tr['autoFlag'] or {}).get('from'), 'potSpot': tr['r1'].get('potSpot'), 'scrollSpot': tr['r1'].get('scrollSpot')}, ensure_ascii=False)[:500])
        # 실제 맵 전환 대기 → 광장 스폰 상태 확인
        seq = []
        for i in range(105):
            s.pg.wait_for_timeout(1000)
            st = s.ev("(()=>{const A=window.__JIU3D__; const ar=A.state.v5629Ar||{}; const l=A.v5628.leader(); return {map:A.state.map, phase:ar.phase||null, timer:+(ar.timer||0).toFixed(2), leader:l, events:(ar.data&&ar.data.events||[]).slice(-4).map(e=>({t:e.t,type:e.type,collides:e.actorCollides,walk:e.walk,x:e.x,z:e.z,dist:e.dist})), potSpot:ar.data?ar.data.potSpot:null, walkTarget:A.state.autoReturn&&A.state.autoReturn.walkTarget||null};})()")
            if i % 8 == 0 or (st["map"] == "island" and i % 4 == 0): seq.append({'i': i, 'map': st['map'], 'phase': st['phase'], 'timer': st['timer'], 'x': st['leader']['x'], 'z': st['leader']['z'], 'wt': st['walkTarget']})
            if st['map'] == 'island' and st['phase'] in ('potPause', 'walkScroll', 'scrollPause', 'idle') and i > 2:
                out['town_arrival'] = st
                print('[town]', json.dumps({'map': st['map'], 'phase': st['phase'], 'leader': st['leader'], 'events': st['events'], 'potSpot': st['potSpot']}, ensure_ascii=False)[:600])
                break
        out['trace'] = seq
        print('[trace]', json.dumps(seq[-6:], ensure_ascii=False)[:600])
        M['p0_auto_return_boss'] = out
        M['errs_p0b'] = s.errs[:4]; M['bad_p0b'] = s.bad[:4]
        print('errs', s.errs[:3], 'bad', s.bad[:3])
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()
json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
