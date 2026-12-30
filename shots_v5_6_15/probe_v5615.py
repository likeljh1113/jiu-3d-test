#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 빠른 프로브 — 영웅 서사 탭/상세 · 동료 상세 직결 · 소환 컷인 대사 스크린샷 + 오류 확인"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_15'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8865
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
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1][:70]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('probe5615')")
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    pg.wait_for_timeout(300)
    info0 = pg.evaluate("window.__JIU3D__.v5615 ? window.__JIU3D__.v5615.info() : null")
    print('info:', json.dumps(info0, ensure_ascii=False)[:800])

    # ① 스토리 도감 [영웅 서사]
    pg.evaluate("window.__JIU3D__.openSheet('story')"); pg.wait_for_timeout(500)
    pg.screenshot(path=f'{RAW}/probe_{tag}_story_codex.png')
    pg.click('#sheetTabs [data-act="story-tab"][data-tab="heroes"]'); pg.wait_for_timeout(700)
    pg.screenshot(path=f'{RAW}/probe_{tag}_heroes_list.png')
    print('listDom:', pg.evaluate("window.__JIU3D__.v5615.storyDom()"))
    # 상세 (세이렌)
    pg.click('#sheetBody .hs-card[data-hero="seiren"]'); pg.wait_for_timeout(600)
    pg.screenshot(path=f'{RAW}/probe_{tag}_hero_detail.png')
    print('detailDom:', pg.evaluate("window.__JIU3D__.v5615.storyDom()"))
    det = pg.evaluate("(()=>{const d=document.querySelector('.hs-detail'); if(!d) return null; const r=d.getBoundingClientRect(); const b=document.getElementById('sheetBody'); return {h:+r.height.toFixed(0), w:+r.width.toFixed(0), bodyScrollH:b.scrollHeight, bodyClientH:b.clientHeight, bodyScrollW:b.scrollWidth, bodyClientW:b.clientWidth, text:d.innerText.slice(0,200)};})()")
    print('detail:', json.dumps(det, ensure_ascii=False)[:500])
    # 카리나 · 검성 상세 (미리보기)
    for hid in ('karina', 'sword_saint_v4'):
        pg.click(f'#sheetBody [data-act="hs-back"]'); pg.wait_for_timeout(300)
        pg.click(f'#sheetBody .hs-card[data-hero="{hid}"]'); pg.wait_for_timeout(400)
        pg.screenshot(path=f'{RAW}/probe_{tag}_hero_{hid}.png')
    pg.click('#sheetBody [data-act="hs-back"]'); pg.wait_for_timeout(300)
    # 필터 (히든)
    pg.click('#sheetBody .hs-chip[data-grade="hidden"]'); pg.wait_for_timeout(300)
    print('filter hidden cards:', pg.evaluate("document.querySelectorAll('#sheetBody .hs-card').length"))
    pg.click('#sheetBody .hs-chip[data-grade="all"]'); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(300)

    # ② 동료 상세 직결 (리더 세이렌)
    pg.evaluate("window.__JIU3D__.openSheet('roster')"); pg.wait_for_timeout(600)
    pg.click('#sheetBody .rcard'); pg.wait_for_timeout(500)
    print('roster story:', pg.evaluate("(()=>{const e=document.getElementById('rosterHeroStory'); return e?{hero:e.getAttribute('data-hero'), text:e.innerText.replace(/\\s+/g,' ').trim(), btn:!!e.querySelector('[data-act=\"hero-story\"]')}:null;})()"))
    pg.screenshot(path=f'{RAW}/probe_{tag}_roster_detail.png')
    pg.click('#sheetBody [data-act="hero-story"]'); pg.wait_for_timeout(600)
    pg.screenshot(path=f'{RAW}/probe_{tag}_roster_to_story.png')
    print('after hero-story:', pg.evaluate("window.__JIU3D__.v5615.info().storyTab"), pg.evaluate("window.__JIU3D__.v5615.storyDom()"))
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(300)

    # ③ 소환 컷인 대사 (히든 세이렌)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); return 1;})()"); pg.wait_for_timeout(400)
    print('summon hero:', pg.evaluate("window.__JIU3D__.v5615.debugSummonHero('seiren')"))
    pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()"); pg.wait_for_timeout(2300)
    pg.screenshot(path=f'{RAW}/probe_{tag}_summon_cutin.png')
    print('cutin cine:', json.dumps(pg.evaluate("window.__JIU3D__.v5615.summonCutin()"), ensure_ascii=False)[:600])
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1400)
    pg.screenshot(path=f'{RAW}/probe_{tag}_summon_result.png')
    print('cutin result:', json.dumps(pg.evaluate("window.__JIU3D__.v5615.summonCutin().result"), ensure_ascii=False)[:400])

    print('errors:', errs[:10])
    print('bad:', bad[:10])
    b.close()
