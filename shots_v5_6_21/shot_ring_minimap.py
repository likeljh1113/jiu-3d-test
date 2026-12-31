#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import functools, http.server, threading, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/jiu-3d-test-ghpages'; OUT=ROOT+'/shots_v5_6_21'; RAW=OUT+'/raw'; PORT=8940
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',PORT),functools.partial(Q,directory=ROOT)); threading.Thread(target=httpd.serve_forever,daemon=True).start()
def clip_of(pg, sel, pad=0):
    el=pg.query_selector(sel); bx=el.bounding_box(); vp=pg.viewport_size
    return {'x':max(0,bx['x']-pad),'y':max(0,bx['y']-pad),'width':min(vp['width'], bx['width']+pad*2),'height':min(vp['height'], bx['height']+pad*2)}
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=GL); ctx=b.new_context(viewport={'width':1280,'height':720})
    seed=json.loads(open(f'{OUT}/_seed_save.json',encoding='utf-8').read())
    if isinstance(seed,str): seed=json.loads(seed)
    seed['trailerSeen']=True; seed['savedAt']=int(time.time()*1000)
    ctx.add_init_script("try{ if(!localStorage.getItem('jiu3d_v5_save')) localStorage.setItem('jiu3d_v5_save', %s); }catch(e){}" % json.dumps(json.dumps(seed, ensure_ascii=False)))
    pg=ctx.new_page(); pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'shot2'); pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(1200)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll(); A.cmdClose(); A.v5610.setAuto(false);}catch(e){} return 1;})()")
    pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.19, 0.76))()")
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugSpawnAtOffset('kobalt', 1.1, 0.1); A.debugSpawnAtOffset('slime', -1.0, 0.25); const w=A.v5621PortalWorld(0.88,0.6); A.debugSpawn('goblin', w.x, w.z); return 1;})()")
    pg.wait_for_timeout(2600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll(); A.cmdClose();}catch(e){} return 1;})()")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f'{RAW}/v5621_ring_after.png')
    v1=pg.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v5621(); return {map:v.map, zone:v.zone&&v.zone.name, enemies:v.enemies, rings:A.v5621Rings(), vision:v.minimap};})()")
    pg.screenshot(path=f'{RAW}/v5621_minimap_visible.png', clip=clip_of(pg,'#minimapWrap',4))
    pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.5, 0.87236))()")
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>window.__JIU3D__.debugKillAll())()")
    pg.wait_for_timeout(1500)
    v2=pg.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v5621(); return {leader:v.leader, minimap:v.minimap, enemies:v.enemies};})()")
    pg.screenshot(path=f'{RAW}/v5621_minimap_hidden.png', clip=clip_of(pg,'#minimapWrap',4))
    print('VIS', json.dumps(v1, ensure_ascii=False)[:500]); print('HID', json.dumps(v2, ensure_ascii=False)[:400])
    json.dump({'vis':v1,'hid':v2}, open(f'{OUT}/v5621_ring_minimap_extra.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
    b.close()
