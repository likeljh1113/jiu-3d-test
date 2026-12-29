#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 라이브 스모크 — https://likeljh1113.github.io/jiu-3d-test/ (짧은 세션 · error 0 확인)."""
import os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_4_1'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:250]))
    page.on('console', lambda m: errs.append('console:' + m.text[:180]) if m.type == 'error' else None)
    resp = page.goto('https://likeljh1113.github.io/jiu-3d-test/', wait_until='domcontentloaded', timeout=120000)
    rep['http'] = resp.status if resp else None
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v541live')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_timeout(3500)
    rep['v'] = page.evaluate("""(() => { const A = window.__JIU3D__, v = A.v541(), s = A.getStats();
        return { version: v.version, badge: v.badge, title: v.title, look: v.shadowLook, eyes: v.shadowEyes, ai: v.shadowAi, ui: v.ui,
          errN: (window.__errors || []).length, errs: (window.__errors || []).slice(0, 6), loopErrN: A.state.loopErrN || 0, fps: s.fps, map: s.map, lv: s.lv }; })()""")
    rep['tempo'] = page.evaluate("window.__JIU3D__.v541().tempo")
    page.screenshot(path=f'{OUT}/live_v541_island.png')
    rep['errs'] = errs[:8]; rep['errN'] = len(errs)
    b.close()
json.dump(rep, open(f'{OUT}/v541_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({'http': rep['http'], 'version': rep['v']['version'], 'badge': rep['v']['badge'], 'title': rep['v']['title'], 'shadowLook': rep['v']['look'], 'shadowEyes': rep['v']['eyes'], 'shadowAi': rep['v']['ai'], 'uiKeys': {k: rep['v']['ui'][k] for k in ('miniLvText', 'miniLvOneLine', 'miniLvClip', 'nameClip', 'emojiCount', 'miniW')}, 'iconExped': rep['v']['ui']['iconExped'], 'iconStory': rep['v']['ui']['iconStory'], 'errN': rep['errN'], 'werrN': rep['v']['errN'], 'loopErrN': rep['v']['loopErrN'], 'fps': rep['v']['fps'], 'errs': rep['errs'], 'werrs': rep['v']['errs']}, ensure_ascii=False)[:2200])
