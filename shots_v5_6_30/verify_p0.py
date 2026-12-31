#!/usr/bin/env python3
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_30/raw'; MP = f'{ROOT}/shots_v5_6_30/metrics_v5630.json'
M = json.load(open(MP, encoding='utf-8'))
out = {}

# ── 1) 말풍선 스태킹 + 분신 스냅 (mushroom/island) ──
with sync_playwright() as p:
    httpd = start_server(port=9011); s = Session(p, port=9011, viewport=(1280, 720))
    try:
        s.boot('v5630p0a'); s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugTeleportZone('mushroom'); return 1;})()")
        s.pg.wait_for_timeout(1500)
        s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp('bella'); V.setParty([c.id]); return 1;})()")
        s.pg.wait_for_timeout(2200)
        # 리더·파티원을 바짝 붙인다
        s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const l=A.v5628.leader(); V.warp(l.x, l.z); return 1;})()")
        s.pg.wait_for_timeout(500)
        bub = s.ev("(()=>window.__JIU3D__.v5630.bubbleStackProbe(6000))()")
        out['bubble_stack'] = bub
        print('[bubble]', json.dumps(bub, ensure_ascii=False)[:700])
        s.pg.screenshot(path=f'{RAW}/ver_bubble_stack.png')
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()

with sync_playwright() as p:
    httpd = start_server(port=9012); s = Session(p, port=9012, viewport=(1280, 720))
    try:
        s.boot('v5630p0b'); s.pg.wait_for_timeout(1200)
        # 아린 리더 → 섬 물약 상인으로 워프한 뒤 세이렌 리더로 분신 소환 유도
        r0 = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; A.debugNoSpawn(true);
          return {map:A.state.map, npcs:V.npcs().map(n=>({id:n.id,role:n.role,name:n.name,x:n.x,z:n.z}))};})()""")
        pot = next((n for n in r0['npcs'] if n['role'] == 'potion'), None)
        print('[island npc]', pot)
        led = s.ev("(()=>{const A=window.__JIU3D__; return A.v5626.setLeaderKey('seiren');})()")
        s.pg.wait_for_timeout(1200)
        s.ev("(pp=>{const A=window.__JIU3D__; const V=A.v5630; V.warp(pp.x, pp.z); return 1;})", pot)
        s.pg.wait_for_timeout(2600)
        cl = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const l=A.v5628.leader(); return {leader:l, probe:V.cloneProbe()};})()")
        # 순진한 오프셋(리더−0.55,+0.35)과 비교용 마스크
        naive = s.ev("""(()=>{const A=window.__JIU3D__; const l=A.v5628.leader(); const V=A.v5630;
          return {seirenLead: l.key, probes: V.cloneProbe()};})()""")
        out['clone_snap'] = {'leader_set': led, 'result': cl}
        print('[clone]', json.dumps(cl, ensure_ascii=False)[:700])
        s.pg.screenshot(path=f'{RAW}/ver_clone_snap.png')
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()
M['polish_p0_part1'] = out
json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved part1')
