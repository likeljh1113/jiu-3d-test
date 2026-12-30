#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/jiu-3d-test-ghpages'; PORT=8861
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address=True; daemon_threads=True
httpd=TS(('127.0.0.1',PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs=[]; bad=[]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=GL)
    pg=b.new_page(viewport={'width':1280,'height':720})
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:'+m.text[:200]) if m.type=='error' else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status>=400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=120000)
    pg.evaluate("window.__JIU3D__.enterGame('smoke')")
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1200)
    try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception as e: print('trailer skip err', e)
    pg.wait_for_timeout(800)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    pg.wait_for_timeout(1500)
    info=pg.evaluate("""(()=>{const A=window.__JIU3D__; const out={ver:document.title, badge:document.querySelector('.hud-badge')&&document.querySelector('.hud-badge').textContent,
      tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim()),
      api:Object.keys(A).filter(k=>/safeZone|ghostInfo|windProbe|navConnect|debugManualWalk|spawnSlotAudit|debugCodex|aliveInfo|debugPurgeGhosts/.test(k)),
      map:A.getMap(), leader:(A.safeZoneInfo()||{}).leader, codexA: !!(A.debugCodexState && A.debugCodexRegister), hasCodexCtrl: !!A.debugCodexState}; return out;})()""")
    print(json.dumps(info, ensure_ascii=False, indent=1))
    print('ERR', len(errs), errs[:8])
    print('BAD', len(bad), bad[:8])
    b.close()
