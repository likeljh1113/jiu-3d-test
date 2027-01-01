import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_40/raw'; PORT=8989
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('wheels40')
        pg.wait_for_timeout(600)
        # ── 소문 휠 (Lv.1)
        pg.evaluate("()=>{ const b=document.getElementById('btnRumor'); if(b) b.click(); return !!b; }")
        pg.wait_for_timeout(1500)
        r1=pg.evaluate("""()=>{ const d=document.getElementById('rumorWheel'); if(!d) return null; return {hidden:d.hidden, nodes:d.querySelectorAll('#rwRing .jw-node').length, hint:(document.getElementById('rwHint')||{}).textContent, all:(document.getElementById('rwAllBtn')||{}).textContent, title:(d.querySelector('.jw-title')||{}).textContent, svg:d.querySelectorAll('#rwRing .jw-node svg').length}; }""")
        res['rumor_lv1']=r1
        pg.screenshot(path=OUT+'/wheel_rumor_lv1.png', timeout=30000)
        # 전체 토글
        pg.evaluate("()=>{ const b=document.getElementById('rwAllBtn'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(500)
        r2=pg.evaluate("()=>{ const d=document.getElementById('rumorWheel'); return {nodes:d.querySelectorAll('#rwRing .jw-node').length, hint:(document.getElementById('rwHint')||{}).textContent, all:(document.getElementById('rwAllBtn')||{}).textContent}; }")
        res['rumor_all']=r2
        pg.screenshot(path=OUT+'/wheel_rumor_all.png', timeout=30000)
        pg.evaluate("()=>{ const b=document.getElementById('rwAllBtn'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(300)
        # 레벨업 후 재계산 (열린 상태에서 렌더 재호출 = openRumorWheel 과 동일 경로) → 닫고 다시 열기
        pg.evaluate("()=>{ const d=document.getElementById('rumorWheel'); const c=d.querySelector('.jw-close'); if(c) c.click(); return 1; }"); pg.wait_for_timeout(300)
        pg.evaluate("()=>{ window.__JIU3D__.debugLevelUp(30); return 1; }"); pg.wait_for_timeout(600)
        pg.evaluate("()=>{ const b=document.getElementById('btnRumor'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(800)
        r3=pg.evaluate("()=>{ const d=document.getElementById('rumorWheel'); return {nodes:d.querySelectorAll('#rwRing .jw-node').length, hint:(document.getElementById('rwHint')||{}).textContent, title:(d.querySelector('.jw-title')||{}).textContent, lv:(window.__JIU3D__.manualInfo? 'x': null)}; }")
        res['rumor_lv31']=r3
        pg.screenshot(path=OUT+'/wheel_rumor_lv31.png', timeout=30000)
        pg.evaluate("()=>{ const d=document.getElementById('rumorWheel'); const c=d.querySelector('.jw-close'); if(c) c.click(); return 1; }"); pg.wait_for_timeout(400)
        # ── 물약 휠 (롱프레스 대신 contextmenu)
        pg.evaluate("()=>{ const b=document.getElementById('btnPot'); b.dispatchEvent(new MouseEvent('contextmenu', {bubbles:true, cancelable:true})); return 1; }")
        pg.wait_for_timeout(900)
        r4=pg.evaluate("""()=>{ const d=document.getElementById('potionWheel'); if(!d) return null; return {hidden:d.hidden, nodes:d.querySelectorAll('#pwRing .jw-node').length, icons:d.querySelectorAll('#pwRing .lol-ic').length, badges:[...d.querySelectorAll('#pwRing .pw-x')].map(e=>e.textContent), acts:[...d.querySelectorAll('.jw-act')].map(e=>e.textContent), potsRows:d.querySelectorAll('.jw-pots').length, chips:[...d.querySelectorAll('#pwCard .jw-chip')].map(e=>e.textContent), mini:(d.querySelector('.jw-mini')||{}).textContent}; }""")
        res['potion']=r4
        pg.screenshot(path=OUT+'/wheel_potion.png', timeout=30000)
        pg.evaluate("()=>{ const d=document.getElementById('potionWheel'); const c=d.querySelector('.jw-close'); if(c) c.click(); return 1; }"); pg.wait_for_timeout(300)
        # ── 장비 휠
        pg.evaluate("()=>{ window.__JIU3D__.debugOpenWheel(); return 1; }"); pg.wait_for_timeout(900)
        pg.screenshot(path=OUT+'/wheel_gear.png', timeout=30000)
        res['gear']=pg.evaluate("()=>{ const d=document.getElementById('gearWheel'); return {hidden:d.hidden, slots:d.querySelectorAll('.gw-slot').length, cs: getComputedStyle(d.querySelector('.gw-slot')).borderStyle + '/' + getComputedStyle(d.querySelector('.gw-slot')).backgroundColor}; }")
        res['errs']=s.errs[:8]; res['bad']=s.bad[:8]
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:2500])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/wheels_probe.json','w'), ensure_ascii=False, indent=1)
