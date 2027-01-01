import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_40/raw'; PORT=8987
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('tele40')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.debugLevelUp(22); window.__JIU3D__.setAuto(false); return 1; }")
        pg.wait_for_timeout(800)
        r=pg.evaluate("()=>{ const A=window.__JIU3D__; const l=A.manualInfo().leader; const o=[]; for (const dx of [-1.2,1.2,0.3]) { const e=A.debugSpawn('dark_elf_guardian', l.x+dx, l.z-0.5); o.push(e? {id:e.id,kind:e.kind,def:!!(e.enemyDef&&e.enemyDef.elite)}:null); } return {l,o}; }")
        print('SPAWN', json.dumps(r, ensure_ascii=False)[:300])
        for k in range(20):
            pg.wait_for_timeout(700)
            st=pg.evaluate("()=>{ const A=window.__JIU3D__; return {n:A.state.telegraphN||0, tele:A.state.lastTelegraph||null, en:A.enemyRigInfo().filter(x=>x.kind==='dark_elf'||x.kind==='dark_elf_guardian').length, enN:A.enemyRigInfo().length, hp:(A.manualInfo().leader||{})}; }")
            print(k, json.dumps(st, ensure_ascii=False)[:300], flush=True)
            if st['n']>0:
                pg.screenshot(path=OUT+'/cherry_after_tele.png', timeout=30000); break
    finally:
        s.close(); httpd.shutdown()
