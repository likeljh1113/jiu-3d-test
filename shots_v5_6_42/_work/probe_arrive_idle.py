import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
from harness5642 import sync_playwright, start_server, Session
res = {'series': []}
httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720)); pg = S.pg
    S.boot('idle')
    pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(false); A.setAuto(true); return 1; }")
    pg.wait_for_timeout(800)
    print('force', pg.evaluate("()=>window.__JIU3D__.v5642.forceSpawnAll()"))
    # 워프: 부두 초원 도착 지점 (-13.49,130.32)
    pg.evaluate("()=>{ window.__JIU3D__.v5630.warp(-13.49, 130.32); return 1; }")
    for i in range(22):
        pg.wait_for_timeout(1000)
        s = pg.evaluate("""()=>{ const A=window.__JIU3D__; const st=A.state; return { hero:A.v5642.hero(), near:A.v5642.nearEnemies(9).slice(0,4), autoPatrol: st.autoPatrol||null, lastAutoAi: st.lastAutoAi||null, enemies:(A.spawnerInfo().fieldEnemies||[]).length, aliveSlots:A.spawnerInfo().aliveSlots, dest: st.manualDest||null, gT:+(st.gameT||0).toFixed(1) }; }""")
        res['series'].append(s)
        h=s['hero']; print(i, 'pos', [h['x'],h['z']], 'zone', h['zone'], 'near', [(n['kind'],n['d']) for n in s['near']], 'enemies', s['enemies'], 'alive', s['aliveSlots'], 'patrol', s['autoPatrol'], 'ai', (s['lastAutoAi'] or {}).get('leader'), 'dest', s['dest'], 'gT', s['gT'])
    S.close()
httpd.shutdown()
json.dump(res, open(HERE + '/probe_arrive_idle.json', 'w'), ensure_ascii=False, indent=1)
