import sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_42/_work')
from harness5642 import sync_playwright, start_server, Session
OUT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_42/raw'
httpd = start_server(8977, '/workspace/work/jiu-3d-ghp-v5636')
with sync_playwright() as pw:
    S = Session(pw, port=8977); S.boot('drop3'); pg = S.pg
    pg.evaluate("()=>{ const A=window.__JIU3D__; A.v5630.warp(-16,132); A.state.bannerQ.length=0; return 1; }")
    pg.wait_for_timeout(900)
    pr = pg.evaluate("()=>window.__JIU3D__.v5642.probeKill({cat:'boss', kind:'slime', lv:45, forceRnd:0})")
    print('gained', [g['tier'] for g in (pr.get('gained') or [])])
    pg.evaluate("()=>{ const A=window.__JIU3D__; const q=(A.state.bannerQ||[]).filter(m=>String(m.msg).indexOf('스킬북')>=0); A.state.bannerQ.length=0; q.forEach(m=>A.state.bannerQ.push(m)); const b=document.getElementById('banner'); b.classList.remove('show'); return q.length; }")
    t = ''
    for i in range(30):
        pg.wait_for_timeout(200)
        t = pg.evaluate("()=>{ const b=document.getElementById('banner'); return b.classList.contains('show') ? b.innerText : ''; }")
        if '스킬북' in t: break
    print('banner', t[:100])
    pg.screenshot(path=OUT + '/s_drop_boss.png', timeout=30000)
    S.close()
httpd.shutdown()
