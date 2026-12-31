#!/usr/bin/env python3
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_30/raw'; MP = f'{ROOT}/shots_v5_6_30/metrics_v5630.json'
M = json.load(open(MP, encoding='utf-8'))
with sync_playwright() as p:
    httpd = start_server(port=9017); s = Session(p, port=9017, viewport=(1280, 720))
    try:
        s.boot('v5630clone2'); s.pg.wait_for_timeout(1200)
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return 1;})()")
        npc = s.ev("(()=>{const A=window.__JIU3D__; return A.v5630.npcs().find(n=>n.role==='potion');})()")
        # 1) 세이렌 리더로 전환해 분신 제거 유도 → 물약 상인 앞으로 워프 → 다시 세이렌 리더 → 분신 재소환(스냅 발동 조건)
        s.ev("(()=>{const A=window.__JIU3D__; A.v5626.setLeaderKey('seiren'); return 1;})()"); s.pg.wait_for_timeout(1500)
        s.ev("(()=>{const A=window.__JIU3D__; A.v5626.setLeaderKey('sword_saint_v4'); return 1;})()"); s.pg.wait_for_timeout(1500)
        # 물약 상인 바로 옆(건물 코너)으로 워프 — 순진한 오프셋(±0.55,+0.35)이 건물/그림자에 걸리는 위치
        s.ev("(n=>{const A=window.__JIU3D__; A.v5630.warp(n.x - 0.30, n.z - 0.15); return 1;})", npc)
        s.pg.wait_for_timeout(900)
        naive = s.ev("""(()=>{const A=window.__JIU3D__; const l=A.v5628.leader(); const pts=[{x:l.x-0.55,z:l.z+0.35},{x:l.x+0.55,z:l.z-0.30}];
          return pts.map(p=>{const c=A.v5629.colAt(p.x,p.z,0.16); return {x:+p.x.toFixed(2), z:+p.z.toFixed(2), col:c.col, mask:c.mask};});})()""")
        # 다시 세이렌 리더 → 분신 소환 (ensureSeirenShadow)
        s.ev("(()=>{const A=window.__JIU3D__; A.v5630.clearFx(); A.v5626.setLeaderKey('seiren'); return 1;})()")
        s.pg.wait_for_timeout(2500)
        probe = s.ev("(()=>{const A=window.__JIU3D__; const l=A.v5628.leader(); return {leader:l, probe:A.v5630.cloneProbe()};})()")
        print('[naive]', json.dumps(naive, ensure_ascii=False)[:300])
        print('[clone2]', json.dumps(probe, ensure_ascii=False)[:600])
        M.setdefault('polish_p0_part1', {}).setdefault('clone_snap', {})['proper'] = probe
        s.pg.screenshot(path=f'{RAW}/ver_clone_snap.png')
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()
json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
