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
    ev("(n)=>window.__JIU3D__.enterGame(n)", 'v5655shot'); pg.wait_for_timeout(500)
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
    print('sheet open?', ev("()=>{const ids=['gearWheel','sheetModal','tr','autoToast']; const o={}; ids.forEach(i=>{const e=document.getElementById(i); o[i]= e? (getComputedStyle(e).display+'/'+getComputedStyle(e).opacity+'/'+Math.round(e.getBoundingClientRect().width)) : null;}); return o;}"))
    ev("()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.v5639.teleportUV(0.4721, 0.8543); return 1;}")
    pg.wait_for_timeout(1800)
    print('after tp sheet?', ev("()=>{const ids=['gearWheel','sheetModal']; const o={}; ids.forEach(i=>{const e=document.getElementById(i); o[i]= e? (getComputedStyle(e).display+'/'+getComputedStyle(e).opacity+'/'+Math.round(e.getBoundingClientRect().width)) : null;}); return o;}"))
    r=ev("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; const e=A.debugSpawn('crabman', l.x+1.15, l.z+0.1); return e?{kind:e.kind}:null;}")
    pg.wait_for_timeout(1500)
    pg.screenshot(path=OUT+'v5655_live_crabman_1280.png')
    bub=ev("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; return A.v5655.say('crabman','telegraph', {x:l.x+1.15, z:l.z+0.1, kind:'crabman', base:1.5});}")
    pg.wait_for_timeout(400)
    pg.screenshot(path=OUT+'v5655_live_chatter_1280.png')
    print('bub', json.dumps(bub, ensure_ascii=False)[:120])
    br.close()
