import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from harness5641 import sync_playwright, GL
URL='https://likeljh1113.github.io/jiu-3d-test/index.html?live=5641'
OUT='/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_41/raw'
res={}
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, args=GL)
    ctx=b.new_context(viewport={'width':1280,'height':720})
    pg=ctx.new_page(); pg.set_default_timeout(180000)
    errs=[]; bad=[]
    pg.on('pageerror', lambda e: errs.append('PAGEERR:'+str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:'+m.text[:200]) if m.type=='error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status>=400 else None)
    try:
        pg.goto(URL, wait_until='domcontentloaded')
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        res['badge']=pg.evaluate("()=>{ const e=document.querySelector('.hud-badge'); return e?e.textContent.trim():null; }")
        res['title']=pg.title()
        res['ver']=pg.evaluate("()=>({ v5641: !!(window.__JIU3D__ && window.__JIU3D__.v5641), ver: window.__JIU_V5641__ ? window.__JIU_V5641__.ver : null, errs:(window.__errors||[]).slice(-5) })")
        pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'live5641')
        pg.wait_for_timeout(600)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(1200)
        for _ in range(20):
            try:
                if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
            except Exception: pass
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(500)
        res['winter']=pg.evaluate("()=>window.__JIU3D__.v5641.winter()")
        res['skills']=pg.evaluate("()=>window.__JIU3D__.v5641.skills().map(s=>({id:s.id,name:s.name,tier:s.tier,jobs:s.jobs,texW:s.texW,book:s.bookInCatalog,inArt:s.inArt}))")
        res['reforge']=pg.evaluate("()=>window.__JIU3D__.v5641.reforge()")
        res['jobs']=pg.evaluate("()=>window.__JIU3D__.v5641.jobs()")
        res['dock']=pg.evaluate("()=>['btnPot','btnAuto','btnRumor','btnAgit'].map(id=>{ const e=document.getElementById(id); const r=e.getBoundingClientRect(); return {id, w:Math.round(r.width), h:Math.round(r.height), visible: getComputedStyle(e).display!=='none' && r.width>0, label:((e.querySelector('.sr-only')||{}).textContent||'').trim()}; })")
        # rumor wheel
        pg.click('#btnRumor'); pg.wait_for_timeout(1500)
        res['rumor']=pg.evaluate("()=>{ const w=document.getElementById('rumorWheel'); const nodes=Array.from(w.querySelectorAll('.jw-node')); const card=w.querySelector('.jw-card').getBoundingClientRect(); const hint=w.querySelector('.jw-hint').getBoundingClientRect(); const ov=(a,b)=>{ const ww=Math.min(a.right,b.right)-Math.max(a.left,b.left), hh=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top); return (ww>0&&hh>0)?Math.round(Math.min(ww,hh)):0; }; return { open:!w.hidden, kick:w.querySelector('.jw-kick').textContent, n:nodes.length, nodeW:Math.round(nodes[0].getBoundingClientRect().width), cardOv:Math.max(...nodes.map(n=>ov(card,n.getBoundingClientRect()))), hintOv:Math.max(...nodes.map(n=>ov(hint,n.getBoundingClientRect()))), hint:w.querySelector('.jw-hint').textContent }; }")
        pg.screenshot(path=OUT+'/live_rumor.png', timeout=30000)
        pg.evaluate("()=>{ const b=document.querySelector('#rumorWheel [data-rw=\"close\"]:not(.jw-shade)'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(400)
        pg.click('#btnPot', button='right'); pg.wait_for_timeout(1200)
        res['potion']=pg.evaluate("()=>{ const w=document.getElementById('potionWheel'); const nodes=Array.from(w.querySelectorAll('.jw-node')); const card=w.querySelector('.jw-card').getBoundingClientRect(); const hint=w.querySelector('.jw-hint').getBoundingClientRect(); const ov=(a,b)=>{ const ww=Math.min(a.right,b.right)-Math.max(a.left,b.left), hh=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top); return (ww>0&&hh>0)?Math.round(Math.min(ww,hh)):0; }; const rot=(e)=>{ const t=getComputedStyle(e).transform; if(!t||t==='none') return 0; const m=t.match(/matrix\(([^)]+)\)/); if(!m) return t; const q=m[1].split(',').map(Number); return +(Math.atan2(q[1],q[0])*180/Math.PI).toFixed(2); }; return { open:!w.hidden, n:nodes.length, nodeW:Math.round(nodes[0].getBoundingClientRect().width), cardOv:Math.max(...nodes.map(n=>ov(card,n.getBoundingClientRect()))), hintOv:Math.max(...nodes.map(n=>ov(hint,n.getBoundingClientRect()))), badgeRots:nodes.map(n=>rot(n.querySelector('.pw-x'))) }; }")
        pg.screenshot(path=OUT+'/live_potion.png', timeout=30000)
        res['errs']=errs[:10]; res['bad']=bad[:10]
    finally:
        try: b.close()
        except Exception: pass
print(json.dumps(res, ensure_ascii=False)[:4000])
json.dump(res, open(HERE+'/live_check_v5641.json','w'), ensure_ascii=False, indent=1)
