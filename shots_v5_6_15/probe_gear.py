#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 장비 휠 [자동 장착] 프로브 — 헤더 한 줄/동작/캡처"""
import functools, http.server, threading, os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
RAW = f'{ROOT}/shots_v5_6_15/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8866
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

w, h = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1280, 720)
tag = sys.argv[3] if len(sys.argv) > 3 else f'{w}x{h}'
errs = []; bad = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1][:60]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('probgear')"); pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    pg.wait_for_timeout(300)

    # 장비 지급 (여러 슬롯)
    for slot, rar, il in [('weapon','rare',12), ('armor','rare',12), ('helm','uncommon',10), ('gloves','rare',11), ('boots','uncommon',9), ('ring','rare',12), ('amulet','uncommon',10), ('cloak','uncommon',8)]:
        pg.evaluate("([s,r,i])=>window.__JIU3D__.gearGive(s,r,i)", [slot, rar, il])
    before = pg.evaluate("(()=>{const A=window.__JIU3D__; const k=A.v55 ? null : null; return {equip: A.equipInfo ? null : null};})()")
    pg.evaluate("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(600)
    pg.screenshot(path=f'{RAW}/probe_gear_{tag}_before.png')
    lay = pg.evaluate("""(()=>{const hd=document.querySelector('#gearWheel .gw-head'); const kids=Array.from(hd.children).filter(e=>e.offsetParent!==null||e.getBoundingClientRect().width>0);
      const rs=kids.map(e=>{const r=e.getBoundingClientRect(); return {id:e.id||e.className||e.tagName, txt:(e.innerText||'').replace(/\\s+/g,' ').trim(), x:+r.x.toFixed(1), y:+r.y.toFixed(1), r:+r.right.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1)};});
      const hr=hd.getBoundingClientRect(); const auto=document.getElementById('gwAutoEquip'); const ar=auto.getBoundingClientRect();
      return {vw:innerWidth, vh:innerHeight, head:{x:+hr.x.toFixed(1), y:+hr.y.toFixed(1), w:+hr.width.toFixed(1), h:+hr.height.toFixed(1), scrollW:hd.scrollWidth, clientW:hd.clientWidth}, kids:rs,
        sameRow: rs.every(k=>Math.abs(k.y-rs[0].y)<2), inView: rs.every(k=>k.x>=0 && k.r<=innerWidth), autoText: auto.innerText.replace(/\\s+/g,' ').trim(), autoVisible: !!auto.offsetParent && ar.width>0, autoId: auto.id};})()""")
    print('layout:', json.dumps(lay, ensure_ascii=False))
    st0 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const map=A.equipInfo?A.equipInfo('karina'):{}; const ce=document.getElementById('gwCenter'); const st=document.getElementById('gwStats');
      const ring=document.getElementById('gwRing'); return {equipped:Object.keys(map).length, center:ce?ce.innerText.replace(/\\s+/g,' ').trim():'', stats:st?st.innerText.replace(/\\s+/g,' ').trim().slice(0,240):'',
        emptySlots:ring?ring.querySelectorAll('.gw-slot.empty').length:null, filledSlots:ring?ring.querySelectorAll('.gw-slot:not(.empty)').length:null, bagN: A.state? 0:0};})()""")
    print('before:', json.dumps(st0, ensure_ascii=False))
    # 클릭 → 자동 장착
    pg.click('#gwAutoEquip'); pg.wait_for_timeout(700)
    pg.screenshot(path=f'{RAW}/probe_gear_{tag}_after.png')
    st1 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const map=A.equipInfo?A.equipInfo('karina'):{}; const ce=document.getElementById('gwCenter'); const st=document.getElementById('gwStats'); const ring=document.getElementById('gwRing');
      const banner=document.getElementById('banner'); return {equipped:Object.keys(map).length, items:Object.keys(map), center:ce?ce.innerText.replace(/\\s+/g,' ').trim():'', stats:st?st.innerText.replace(/\\s+/g,' ').trim().slice(0,240):'',
        emptySlots:ring?ring.querySelectorAll('.gw-slot.empty').length:null, filledSlots:ring?ring.querySelectorAll('.gw-slot:not(.empty)').length:null,
        banner:(banner?banner.innerText:'').replace(/\\s+/g,' ').trim(), toastQ:(A.state?null:null)};})()""")
    print('after:', json.dumps(st1, ensure_ascii=False))
    print('errors:', errs[:8]); print('bad:', bad[:8])
    b.close()
