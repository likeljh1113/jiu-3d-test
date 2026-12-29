#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.2 라이브 전투 스모크 — 라이브 페이지에서 세이렌 + 분신 실주행(약 25초) · 평타 넉백 0 · error 0."""
import os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_4_2'
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:250]))
    page.on('console', lambda m: errs.append('console:' + m.text[:180]) if m.type == 'error' else None)
    page.goto(URL + '?t=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v542livecombat')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.evaluate("window.__JIU3D__.debugComboReset()")
    page.evaluate("window.__JIU3D__.state.timeMul = 1.8")
    t0 = time.time(); shots = []
    hit_done = False
    while time.time() - t0 < 30:
        page.wait_for_timeout(400)
        v = page.evaluate("window.__JIU3D__.v542()")
        c = v['kb']['counts']
        if (not hit_done) and (c['basic12'] + c['shadow']) > 0:
            hit_done = True
            page.screenshot(path=f'{OUT}/raw/live_hit.png'); shots.append('live_hit.png')
        if c['basic12'] + c['shadow'] >= 4 and (time.time() - t0) >= 12:
            break
    v = page.evaluate("window.__JIU3D__.v542()")
    rep['live'] = {'sec': round(time.time() - t0, 1), 'badge': v['badge'], 'version': v['version'], 'title': v['title'],
                   'kb': v['kb'], 'shadowStats': v['shadowStats'],
                   'tempo': {k: v['tempo'][k] for k in ('combos', 'allySwings', 'hitstopN', 'enemyStrikes', 'leaderKey')},
                   'errN': v['errN'], 'errs': page.evaluate("(window.__errors || []).slice(0, 6)"), 'loopErrN': v['loopErrN'],
                   'fps': page.evaluate("window.__JIU3D__.getStats().fps")}
    rep['errs'] = errs[:8]; rep['errN'] = len(errs); rep['shots'] = shots
    b.close()
json.dump(rep, open(f'{OUT}/v542_live_combat_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(rep, ensure_ascii=False)[:2000])
