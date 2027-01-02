import os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
LIVE='https://likeljh1113.github.io/jiu-3d-test/'
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
with sync_playwright() as pw:
    b=pw.chromium.launch(args=GL); pg=b.new_page(viewport={'width':1280,'height':720}); pg.set_default_timeout(120000)
    pg.goto(LIVE, wait_until='domcontentloaded'); pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    ev=lambda js,arg=None: pg.evaluate(js,arg) if arg is not None else pg.evaluate(js)
    ev("window.__JIU3D__.enterGame('probelive')"); pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_timeout(1500)
    for _ in range(20):
        t=ev("(window.__JIU3D__.trailerInfo&&window.__JIU3D__.trailerInfo())||{}")
        if t.get('open'): ev("window.__JIU3D__.debugTrailerSkip()")
        pg.wait_for_timeout(200)
    ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    ev("window.__JIU3D__.v5647.leader.applySea()"); pg.wait_for_timeout(2300)
    ev("window.__JIU3D__.teleportIslandZone('sanctuary')"); pg.wait_for_timeout(1400)
    print('leader', ev("window.__JIU3D__.teleportInfo().leader"), 'zone', ev("window.__JIU3D__.state.zoneDef&&window.__JIU3D__.state.zoneDef.id"))
    sp=ev("(()=>{const A=window.__JIU3D__; const L=A.teleportInfo().leader; return A.debugSpawnAt('kobalt', L.x+1.2, L.z);})()")
    print('spawn', sp)
    pg.wait_for_timeout(300)
    print('enemies via v5629', ev("(()=>{try{return window.__JIU3D__.v5629.enemies();}catch(e){return String(e);}})()"))
    sci=ev("window.__JIU3D__.v5646.info().seaCid"); print('sci', sci)
    print('learn', ev("([c,b])=>{window.__JIU3D__.v5646.grantBook(b,1); return window.__JIU3D__.v5646.learn(c,b);}", [sci,'book_fireball']))
    print('castNow', ev("([c])=>window.__JIU3D__.v5631.castNow(c,'fireball')", [sci]))
    pg.wait_for_timeout(300)
    print('events', ev("window.__JIU3D__.v5649.events()"))
    print('flip', ev("(()=>{const r=window.__JIU3D__.v5649.flipStdRec(); return r&&r.byId?r.byId.fireball:null;})()"))
    b.close()
