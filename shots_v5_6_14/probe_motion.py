#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.14 모션/타임라인 프로브 — 등장 스태거드 · t0 vs t1.2 프레임 차이 · 결과 시트(5×2/버튼 1곳) 확인"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_14'; RAW = f'{OUT}/raw'
PORT = 8864
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
threading.Thread(target=TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT)).serve_forever, daemon=True).start()

SNAP = "(function(){const S=window.__JIU3D__.v5614.stageInfo(); if(!S) return null; const g=window.__JIU3D__; return {t:+S.t.toFixed(2), frames:S.frames, ops:S.chars.map(c=>+parseFloat(c.anim.entOpacity).toFixed(3)), ent:S.chars.map(c=>c.anim.entTransform), breathe:S.chars.map(c=>c.anim.breatheTransform), sway:S.chars.map(c=>c.anim.swayTransform)};})()"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('probe5614')"); pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(900)
    pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    pg.wait_for_timeout(300)

    pg.evaluate("window.__JIU3D__.debugSummonCineN('epic', 10)"); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    s0 = pg.evaluate(SNAP); print('S0 t=%s ops=%s' % (s0['t'], s0['ops']))
    pg.wait_for_timeout(280)
    s1 = pg.evaluate(SNAP); print('S1 t=%s ops=%s' % (s1['t'], s1['ops']))
    pg.wait_for_timeout(330)
    s2 = pg.evaluate(SNAP); print('S2 t=%s ops=%s' % (s2['t'], s2['ops']))
    # idle motion snapshot (t 경과 후 transform 변화 확인)
    pg.wait_for_timeout(700)
    m0 = pg.evaluate(SNAP); print('M0 t=%s' % m0['t'])
    pg.screenshot(path=f'{RAW}/motion_t0.png')
    m1 = pg.evaluate(SNAP); print('M1 t=%s' % m1['t'], 'breathe0 %s → %s' % (m0['breathe'][0], m1['breathe'][0]))
    pg.screenshot(path=f'{RAW}/motion_t1.png')
    m2 = pg.evaluate(SNAP); print('M2 t=%s (stage active=%s)' % (m2['t'] if m2 else -1, bool(m2)))
    for k in range(len(m0['breathe'])):
        if m0['breathe'][k] != m1['breathe'][k] or m0['sway'][k] != m1['sway'][k]:
            pass
    moved_b = sum(1 for k in range(10) if m0['breathe'][k] != m1['breathe'][k])
    moved_s = sum(1 for k in range(10) if m0['sway'][k] != m1['sway'][k])
    print('moved breathe', moved_b, '/10  sway', moved_s, '/10')
    if m2:
        print('frames:', m0['frames'], m1['frames'], m2['frames'])
    if os.path.exists(f'{RAW}/motion_t0.png') and os.path.exists(f'{RAW}/motion_t1.png') and m2:
        im0 = Image.open(f'{RAW}/motion_t0.png').convert('RGB'); im1 = Image.open(f'{RAW}/motion_t1.png').convert('RGB')
        box = (220, 350, 1060, 660)
        d = ImageChops.difference(im0.crop(box), im1.crop(box))
        px = list(d.getdata()); n = sum(1 for r, g, bb in px if (r + g + bb) > 20)
        print('motion diff pixels (>20):', n, 'of', len(px), '= %.2f%%' % (100.0 * n / len(px)))
    # 결과 시트 대기
    for _ in range(50):
        pg.wait_for_timeout(300)
        if not pg.evaluate("!!window.__JIU3D__.v5614.stageInfo()"): break
    pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5613.closeModal&&A.v5613.closeModal();}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
    res = pg.evaluate("""(()=>{const A=window.__JIU3D__; const cards=Array.from(document.querySelectorAll('#pullResult .card.pc'));
      const rows={}; cards.forEach(c=>{const r=c.getBoundingClientRect(); const k=Math.round(r.top); (rows[k]=rows[k]||[]).push(Math.round(r.left));});
      const btns=Array.from(document.querySelectorAll('button')).filter(b=>b.offsetParent!==null && /10회\\s*다시\\s*소환/.test(b.innerText));
      return {n:cards.length, rows:Object.keys(rows).length, rowSizes:Object.values(rows).map(a=>a.length), shots:cards.map(c=>{const i=c.querySelector('img.pc-shot'); return i?i.getAttribute('src'):null;}),
        again:btns.map(b=>({id:b.id, txt:b.innerText.replace(/\\s+/g,' ').trim()})), pull10Visible: !!document.getElementById('btnPull10') && document.getElementById('btnPull10').offsetParent!==null, sheet:A.state.sheet};})()""")
    print('result:', json.dumps(res, ensure_ascii=False)[:900])
    pg.screenshot(path=f'{RAW}/result_sheet.png')
    print('errors:', errs[:5])
    b.close()
