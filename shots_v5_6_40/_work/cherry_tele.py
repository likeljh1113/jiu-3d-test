import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_40/raw'; PORT=8983
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('cherry40h')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.setAuto(true); return 1; }")
        st = pg.evaluate("""()=>{ const A=window.__JIU3D__; const l=A.manualInfo().leader; const out=[]; for (let i=0;i<2;i++){ const r=A.debugSpawn('dark_elf_guardian', l.x + (i?1.3:-1.3), l.z - 0.6); out.push(r? {id:r.id, kind:r.kind, lv:r.enemyLvl}: null); } return {leader:l, spawned:out}; }""")
        res['spawn']=st
        got=None
        for k in range(30):
            pg.wait_for_timeout(700)
            t = pg.evaluate("()=>{ const A=window.__JIU3D__; return {tele:A.state.lastTelegraph||null, teleN:A.state.telegraphN||0, fx: (typeof V5629_FX!=='undefined')? null : null}; }")
            if t.get('teleN',0) > 0 and t.get('tele'):
                got=t; pg.screenshot(path=OUT+'/c_tele_after.png', timeout=30000); break
        res['tele']=got
        print('TELE', json.dumps(got, ensure_ascii=False)[:400])
        print('SPAWN', json.dumps(st, ensure_ascii=False)[:300])
        print('NOW', json.dumps(pg.evaluate("()=>{ const A=window.__JIU3D__; return {map:A.state.map, alive:(A.manualInfo().leader||{}), teleN:A.state.telegraphN||0, dead: A.state.dead||null, en: (A.enemiesInfo? A.enemiesInfo().slice(-3): null)}; }"), ensure_ascii=False)[:500])
        res['errs']=s.errs[:6]; res['bad']=s.bad[:6]
    finally:
        s.close(); httpd.shutdown()
print('ERRS', res.get('errs'), 'BAD', res.get('bad'))
