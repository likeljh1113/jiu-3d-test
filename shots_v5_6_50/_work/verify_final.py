import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5650 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('verify50')
        ev = s.ev
        out['errs'] = list(s.errs); out['bad'] = list(s.bad); out['consoleN'] = len(s.errs); out['badN'] = len(s.bad)
        out['info'] = ev("window.__JIU3D__.v5650.info()")
        out['errors'] = ev("(window.__errors||[]).slice(0,6)")
        out['state'] = ev("(()=>{const A=window.__JIU3D__; return {map:A.state.map, view:A.state.view, playing:A.state.playing, title:A.state.title||null};})()")
        out['title'] = ev("document.title")
        out['badge'] = ev("(document.querySelector('.hud-badge')||{}).textContent")
        out['kicker'] = ev("(document.querySelector('.sheet-kicker')||{}).textContent")
        out['starter'] = ev("window.__JIU3D__.v5650.p0.starter()")
        out['prog'] = ev("window.__JIU3D__.v5642.prog()")
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.debugKillFieldEnemies(); A.setAuto(false);}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(400)
        out['roadAudit'] = ev("(()=>{const a=window.__JIU3D__.v5650.road.audit(); return {map:a.map, hasRoadGrid:a.hasRoadGrid, costVals:a.costVals, wired:a.wired, costCounts:a.costCounts};})()")
        tp = ev("window.__JIU3D__.teleportInfo()")
        out['probeIsland'] = ev("([a,b,c,d])=>{const p=window.__JIU3D__.v5650.road.seg(a,b,c,d); return {ok:p.ok, waypoints:p.waypoints, roadPct:p.roadPct, pathLenWu:p.pathLenWu, stage:p.stage};}", [tp['leader']['x'], tp['leader']['z'], tp['portal']['x'], tp['portal']['z']])
        out['creatures'] = ev("(()=>{try{return {keys:window.__JIU3D__.v5650.creature.keys, init:window.__JIU3D__.v5650.creature.keys.map(k=>window.__JIU3D__.v5650.creature.init(k))};}catch(e){return String(e);}})()")
        out['npcCol'] = ev("(()=>{try{const n=window.__JIU3D__.v5630.npcs()[0]; return window.__JIU3D__.v5629.colAt(n.x,n.z,0.13);}catch(e){return String(e);}})()")
        out['maskVer'] = ev("(()=>{try{return {island:(window.__JIU3D__.v5646?v:null)};}catch(e){return null;}})()")
        s.pg.wait_for_timeout(600)
        s.pg.screenshot(path='raw/final_island_5650.png')
        out['errsAfter'] = list(s.errs); out['badAfter'] = list(s.bad)
        out['errorsAfter'] = ev("(window.__errors||[]).slice(0,6)")
        print(json.dumps(out, ensure_ascii=False)[:2600])
    finally:
        s.close()
json.dump(out, open('verify_final_out.json', 'w'), ensure_ascii=False, indent=1)
