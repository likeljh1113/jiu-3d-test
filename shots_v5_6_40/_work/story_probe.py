import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_40/raw'; PORT=9002
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('story40'); pg.wait_for_timeout(800)
        r=pg.evaluate("""()=>{ const W=window.JIU3D_WINTER_STORY; const a=W.visible({}); const b=W.visible({winterDragonSlain:true}); return {locked:{name:a.name, locked:a.spoilerLocked, acts:a.acts.map(x=>x.locked), line:a.line}, unlocked:{name:b.name, locked:b.spoilerLocked, line:b.line, acts:b.acts.map(x=>x.locked)}, htmlLocked: W.html({}).length, htmlUnlocked: W.html({winterDragonSlain:true}).length, portrait: a.portrait}; }""")
        print('STORY', json.dumps(r, ensure_ascii=False)[:700])
        # open story sheet if exists
        ok=pg.evaluate("()=>{ try { window.__JIU3D__.debugOpenSheet('story'); return true; } catch(e){ return String(e); } }")
        pg.wait_for_timeout(700)
        st=pg.evaluate("()=>{ const b=document.getElementById('sheetBody'); return {sheet: window.__JIU3D__.state.sheet, hasLulu: b? b.innerHTML.indexOf('npc_lulu_dialog_2d_cutout')>=0 : null, hasName: b? b.innerHTML.indexOf('정체불명 설원 마법사')>=0 : null}; }")
        print('SHEET1', ok, json.dumps(st, ensure_ascii=False)[:300])
        for name in ['codex','story','records','archive']:
            pg.evaluate("(n)=>{ try{ window.__JIU3D__.debugOpenSheet(n); }catch(e){} return 1; }", name); pg.wait_for_timeout(400)
            st2=pg.evaluate("()=>{ const b=document.getElementById('sheetBody'); return {sheet: window.__JIU3D__.state.sheet, hasLulu: b? b.innerHTML.indexOf('npc_lulu_dialog_2d_cutout')>=0 : null}; }")
            print('TRY', name, st2)
            if st2.get('hasLulu'): pg.screenshot(path=OUT+'/story_lulu_locked.png', timeout=30000); break
        print('ERR', s.errs[:4], s.bad[:4])
    finally:
        s.close(); httpd.shutdown()
