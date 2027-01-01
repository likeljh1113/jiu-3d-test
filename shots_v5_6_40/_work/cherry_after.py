import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_40/raw'; PORT = 8975
res={'shots':[]}
with sync_playwright() as p:
    httpd = start_server(PORT, ROOT)
    s = Session(p, port=PORT, viewport=(1280, 720)); pg = s.pg
    try:
        s.boot('cherry40c')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
        seen_tele=None
        for k in range(14):
            pg.wait_for_timeout(2000)
            st = pg.evaluate("""()=>({tele: window.__JIU3D__.state.lastTelegraph||null, teleN: window.__JIU3D__.state.telegraphN||0, enemies: (window.__JIU3D__.enemiesInfo? window.__JIU3D__.enemiesInfo(): null)})""")
            if st.get('tele') and not seen_tele: seen_tele=st['tele']
            if k in (4, 6, 8, 10, 12):
                pg.screenshot(path=OUT + f'/c_after_{k*2}.png', timeout=30000); res['shots'].append(f'c_after_{k*2}.png')
        res['tele']=seen_tele
        res['errs']=s.errs[:8]; res['bad']=s.bad[:8]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:1200])
