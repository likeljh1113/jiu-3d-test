import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5650 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
MODE = sys.argv[1] if len(sys.argv) > 1 else 'after'
out = {'mode': MODE, 'maps': {}}
srv = start_server(8998)
PAIRS = {
  'island': [('town->catacomb portal', None)],
  'silver_citadel': [('to_highway->to_cherry_path', [[0.0032, 0.5229], [0.9968, 0.5471]])],
  'bridge': [('to_island->to_gateway', [[0.0, 0.86239], [1.0, 0.8424]])],
  'highway': [('to_island->to_citadel', [[0.0, 0.8371], [1.0, 0.5229]])],
}
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('probeRoad2')
        ev = s.ev
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugKillFieldEnemies();}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(400)
        def probe(x0, z0, x1, z1):
            if MODE == 'after':
                p = ev("([a,b,c,d])=>window.__JIU3D__.v5650.road.seg(a,b,c,d)", [x0, z0, x1, z1])
                return {k: p.get(k) for k in ('ok','waypoints','roadPct','offPct','pathLenWu','offLenWu','hasRoadGrid','stage')}
            else:
                p = ev("([a,b,c,d])=>window.__JIU3D__.v5649.pathProbe(a,b,c,d)", [x0, z0, x1, z1])
                return {k: p.get(k) for k in ('ok','waypoints','roadPct','floorPct','otherPct','pathLenWu')}
        tp = ev("window.__JIU3D__.teleportInfo()"); L = tp['leader']; P = tp.get('portal')
        r = probe(L['x'], L['z'], P['x'], P['z'])
        print('island town->portal', r)
        out['maps']['island'] = [{'pair': 'leader(town)->portal', 'from': [L['x'], L['z']], 'to': [P['x'], P['z']], 'res': r}]
        # island long: pier_meadow -> ruins
        w0 = ev("window.__JIU3D__.v5644.walkAt(0.163, 0.78136)"); w1 = ev("window.__JIU3D__.v5644.walkAt(0.09553, 0.35332)")
        r2 = probe(w0['x'], w0['z'], w1['x'], w1['z'])
        print('island pier_meadow->ruins', r2)
        out['maps']['island'].append({'pair': 'pier_meadow->ruins', 'from': [w0['x'], w0['z']], 'to': [w1['x'], w1['z']], 'res': r2})
        for mk in ['silver_citadel', 'bridge', 'highway']:
            ev("window.__JIU3D__.switchMap('%s')" % mk); s.pg.wait_for_timeout(2000)
            ev("window.__JIU3D__.debugNoSpawn(true)")
            if MODE == 'after':
                ra = ev("window.__JIU3D__.v5650.road.audit()")
                out['maps'][mk + '_audit'] = {k: ra.get(k) for k in ('map', 'hasRoadGrid', 'wired', 'costCounts')}
            rows = []
            for name, uv in PAIRS[mk]:
                a = ev("window.__JIU3D__.v5644.walkAt(?,?)" if False else "([u,v])=>window.__JIU3D__.v5644.walkAt(u,v)", uv[0])
                b = ev("([u,v])=>window.__JIU3D__.v5644.walkAt(u,v)", uv[1])
                rr = probe(a['x'], a['z'], b['x'], b['z'])
                print(mk, name, rr)
                rows.append({'pair': name, 'from': [a['x'], a['z']], 'to': [b['x'], b['z']], 'res': rr})
            out['maps'][mk] = rows
        print('errs', s.errs[:4], 'bad', s.bad[:4])
    finally:
        s.close()
json.dump(out, open('probe_road2_%s.json' % MODE, 'w'), ensure_ascii=False, indent=1)
