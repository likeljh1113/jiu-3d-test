import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_40/raw'; PORT = 8978
with sync_playwright() as p:
    httpd = start_server(PORT, ROOT)
    s = Session(p, port=PORT, viewport=(1280, 720)); pg = s.pg
    try:
        s.boot('cherry40e')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
        for k in range(8):
            pg.wait_for_timeout(3000)
            pg.screenshot(path=OUT + f'/c_p4_{k}.png', timeout=30000)
            dump = pg.evaluate("""()=>{ const A=window.__JIU3D__; const out=[]; const sc=A.scene?(A.scene):null;
              const all=A.sceneInfo? A.sceneInfo():[];
              return {n:all.length, items: all.filter(o=>o.type!=='Mesh'||o.scale>0.5||o.kids>0).slice(0,60), tele: A.state.lastTelegraph||null, teleN: A.state.telegraphN||0}; }""")
            print('k',k,'n',dump['n'],'tele',json.dumps(dump['tele'],ensure_ascii=False)[:160], 'teleN',dump['teleN'])
            for o in dump['items']:
                if o['type'] in ('Sprite','Points','Line') or (o['geo'] in ('CircleGeometry','RingGeometry')):
                    print('   item', json.dumps(o, ensure_ascii=False)[:200])
    finally:
        s.close(); httpd.shutdown()
