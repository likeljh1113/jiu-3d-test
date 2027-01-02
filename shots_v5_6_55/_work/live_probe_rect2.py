import os, sys, time, json
from playwright.sync_api import sync_playwright
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
LIVE='https://likeljh1113.github.io/jiu-3d-test/'; OUT='/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_55/_work/'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox','--autoplay-policy=no-user-gesture-required']
with sync_playwright() as pw:
    br=pw.chromium.launch(args=GL); ctx=br.new_context(viewport={'width':1280,'height':720}, device_scale_factor=1); pg=ctx.new_page(); pg.set_default_timeout(120000)
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    ev=lambda js,arg=None:(pg.evaluate(js,arg) if arg is not None else pg.evaluate(js))
    ev("(n)=>window.__JIU3D__.enterGame(n)", 'v5655pr2'); pg.wait_for_timeout(500)
    try:
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    except Exception: pass
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(1500)
    for _ in range(10):
        try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        pg.wait_for_timeout(300)
    pg.wait_for_timeout(6000)
    print('PRE', ev("()=>{const ids=['gearWheel','sheetModal','tr','plates','fg','floaters','speechLayer']; const o={}; ids.forEach(i=>{const e=document.getElementById(i); o[i]= e? (getComputedStyle(e).display+'/'+getComputedStyle(e).opacity+'/w'+Math.round(e.getBoundingClientRect().width)+'/ch'+e.children.length) : null;}); return o;}"))
    ev("()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.v5639.teleportUV(0.4721, 0.8543); return 1;}")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=OUT+'lpr2_0.png')
    print('LIST', json.dumps(ev("""()=>{const out=[]; document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.02) return; const r=e.getBoundingClientRect(); if(r.width<20||r.height<20) return; if(r.right<0||r.left>1280||r.bottom<0||r.top>720) return; const bg=cs.backgroundColor; if(e.tagName==='CANVAS'||e.id==='bg'||e.id==='bgPlane'||e.id==='bgTiles'||e.id==='bgFallback') return; if(r.left<420 && r.top<520 && r.right>40 && r.bottom>300) out.push([e.tagName, e.id||'', String(e.className).slice(0,26), Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height), cs.opacity, cs.zIndex, bg.slice(0,22), cs.backgroundImage.slice(0,50)]);}); return out.slice(0,26);}"""))[:2200])
    br.close()
