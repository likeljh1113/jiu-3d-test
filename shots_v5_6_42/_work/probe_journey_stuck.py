import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
from harness5642 import sync_playwright, start_server, Session
res = {'series': []}
httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720)); pg = S.pg
    S.boot('stuck')
    pg.evaluate("()=>{ const A=window.__JIU3D__; try{ A.debugNoSpawn(false); A.setAuto(true); }catch(e){} return 1; }")
    pg.wait_for_timeout(2500)
    pg.click('#btnRumor'); pg.wait_for_timeout(1500)
    card = pg.evaluate("()=>document.getElementById('rwCard').innerText")
    for i in range(14):
        if '부두 초원' in card: break
        pg.evaluate("()=>{ const w=document.getElementById('rumorWheel'); const nodes=Array.from(w.querySelectorAll('.jw-node')); const top=w.querySelector('.jw-node.top'); const cur=top&&top.dataset.i!=null?Number(top.dataset.i):0; if(nodes.length) nodes[(cur+1)%nodes.length].click(); return 1; }")
        pg.wait_for_timeout(600)
        card = pg.evaluate("()=>document.getElementById('rwCard').innerText")
    print('card', card.split('\n')[0], '부두 초원' in card)
    pg.evaluate("()=>{ const b=document.querySelector('#rwCard [data-rw=\"go\"][data-mode=\"fight\"]'); if(b) b.click(); return !!b; }")
    for i in range(26):
        pg.wait_for_timeout(1000)
        s = pg.evaluate("()=>{ const A=window.__JIU3D__; return { hero: A.v5642.hero(), near: A.v5642.nearEnemies(6), travel: A.v5642.travel() }; }")
        res['series'].append(s)
        tr = s['travel']; h = s['hero']
        print(i, 'pos', h['pos'] if 'pos' in h else [h['x'],h['z']], 'zone', h['zone'], 'near', [(n['kind'], n['d'], n['passive']) for n in s['near'][:3]], 'travel', tr['active'], (tr['T'] or {}).get('fights'), 'safe', tr['safeZone'], 'ai', tr['autoAiInst'])
        if tr['last'] and not tr['active'] and i > 12: break
    S.close()
httpd.shutdown()
json.dump(res, open(HERE + '/probe_journey_stuck.json', 'w'), ensure_ascii=False, indent=1)
