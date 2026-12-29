#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.2 라이브 스모크 — https://likeljh1113.github.io/jiu-3d-test/ (HTTP 200 · 배지 3D · v5.4.2 · error 0)."""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_4_2'
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {}
# HTTP + 배지 문자열 확인 (CDN 반영 폴링, 최대 180s)
html = ''
for i in range(18):
    try:
        req = urllib.request.Request(URL + '?t=' + str(int(time.time())), headers={'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=30) as r:
            rep['http'] = r.status
            html = r.read().decode('utf-8', 'ignore')
    except Exception as e:
        rep['http'] = 'ERR ' + str(e)[:100]
    rep['hasV542'] = ('3D · v5.4.2' in html)
    rep['hasOldV541Badge'] = ('3D · v5.4.1' in html)
    rep['poll'] = i
    if rep['http'] == 200 and rep['hasV542']:
        break
    time.sleep(10)
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:250]))
    page.on('console', lambda m: errs.append('console:' + m.text[:180]) if m.type == 'error' else None)
    resp = page.goto(URL + '?t=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
    rep['pwHttp'] = resp.status if resp else None
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v542live')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.wait_for_timeout(4000)
    rep['v'] = page.evaluate("""(() => { const A = window.__JIU3D__, v = A.v542(), s = A.getStats();
        return { version: v.version, badge: v.badge, title: v.title, style: v.kb.style, kbCounts: v.kb.counts, kbDrift: v.kb.drift,
          leader: v.leader, shadowStats: v.shadowStats, emoji: v.ui ? null : null,
          errN: (window.__errors || []).length, errs: (window.__errors || []).slice(0, 6), loopErrN: A.state.loopErrN || 0, fps: s.fps, map: s.map, lv: s.lv }; })()""")
    rep['uiEmoji'] = page.evaluate("(() => { try { const t = document.body.innerText || ''; const m = t.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu); return m ? m.length : 0; } catch (e) { return -1; } })()")
    rep['badgeText'] = page.evaluate("(document.querySelector('.hud-title span') || {}).textContent || null")
    page.screenshot(path=f'{OUT}/live_v542_island.png')
    rep['errs'] = errs[:8]; rep['errN'] = len(errs)
    b.close()
json.dump(rep, open(f'{OUT}/v542_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(rep, ensure_ascii=False)[:2400])
