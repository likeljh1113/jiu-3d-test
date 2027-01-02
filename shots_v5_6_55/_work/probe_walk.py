import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655probe2')
    ev = s.ev; pg = s.pg
    pg.wait_for_timeout(1200)
    print('W1', ev("()=>window.__JIU3D__.v5652.walkOkUV('island', 0.173, 0.4914)"))
    print('W2', ev("()=>window.__JIU3D__.v5652.walkOkUV('island', 0.7744, 0.2848)"))
    print('W3', ev("()=>window.__JIU3D__.v5652.walkOkUV('island', 0.765, 0.275)"))
    print('TIER', json.dumps(ev("()=>window.__JIU3D__.v5652.tileTier()"))[:600])
    print('RES', json.dumps(ev("()=>{const r=performance.getEntriesByType('resource').map(e=>e.name).filter(n=>n.includes('island')); const c={}; r.forEach(n=>{const k=n.includes('island_4k')?'island_4k':(n.includes('island_v2')?'island_v2':(n.includes('island_1k')?'island_1k':'other')); c[k]=(c[k]||0)+1;}); return {c, sample:r.slice(0,6), total:r.length};}")))
    print('NPC', json.dumps(ev("()=>window.__JIU3D__.v5653.npcList()"), ensure_ascii=False)[:900])
    s.close()
srv.shutdown()
