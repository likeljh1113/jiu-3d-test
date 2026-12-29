#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5 라이브 검증 — HTTP 200 · 배지 3D · v5.5 · error_count 0 · emoji 0 · AUTO 3단 · 분신 소환수화 실주행."""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_5'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}
t0 = time.time()
# 1) HTTP 200 + 라이브 index 에 v5.5 배지 반영될 때까지 폴링
live_ok = False; status = None; has_badge = False; has_js = False
for i in range(60):
    try:
        req = urllib.request.Request(URL + '?v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as r:
            status = r.status; body = r.read().decode('utf-8', 'ignore')
        has_badge = ('3D · v5.5' in body and '《JIU ONLINE》 3D · v5.5 · 태초의 섬' in body)
        try:
            req2 = urllib.request.Request(URL + 'assets/jiu3d_command_core.js?v=' + str(int(time.time())))
            with urllib.request.urlopen(req2, timeout=20) as r2:
                jsb = r2.read().decode('utf-8', 'ignore')
            has_js = (r2.status == 200 and len(jsb) > 50000 and 'Jiu3dCommand' in jsb)
        except Exception:
            has_js = False
        if status == 200 and has_badge and has_js:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:120]
    time.sleep(4)
rep['http'] = {'status': status, 'badgeInHtml': has_badge, 'commandJsLive': has_js, 'ok': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'])
if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                            user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v55live')")
        page.wait_for_timeout(400)
        if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
        page.wait_for_timeout(1300)
        rep['live'] = page.evaluate("""(() => { const A = window.__JIU3D__, v = A.v55(); return { version: v.version, badge: v.badge, title: v.title, errN: v.errN, loopErrN: v.loopErrN,
            ccOnboardOpened: v.ccPanel.open, ccTitle: v.ccPanel.title, auto: v.auto, shadow: v.shadow, dagger: v.dagger,
            mini: { porRound: v.mini.porRound, slots: v.mini.slots.length, statLine: v.mini.statLine, statClip: v.mini.statClip, emoji: v.mini.emojiCount },
            cmdKey: v.cmd.storageKey, cmdStored: v.cmd.stored }; })()""")
        # AUTO 3단 실클릭 순환
        seq = []
        for i in range(3):
            page.evaluate("document.getElementById('btnAuto').click()")
            page.wait_for_timeout(200)
            seq.append(page.evaluate("({mode: document.getElementById('btnAuto').getAttribute('data-mode'), text: document.querySelector('#btnAuto b').textContent})"))
        rep['autoCycle'] = seq
        page.evaluate("window.__JIU3D__.cmdClose()")
        page.wait_for_timeout(700)
        page.screenshot(path=f'{OUT}/live_v55_island.png')
        fin = page.evaluate("(() => { const A = window.__JIU3D__, v = A.v55(); return { errN: v.errN, loopErrN: v.loopErrN, windowErrors: (window.__errors || []).slice(0, 8), emoji: v.mini.emojiCount }; })()")
        fin['pageErrN'] = len(errs); fin['pageErrs'] = errs[:6]
        rep['final'] = fin
        b.close()
rep['error_count'] = (rep.get('final', {}).get('errN', -1) if 'final' in rep else -1)
rep['livePass'] = bool(live_ok and rep.get('final', {}).get('errN') == 0 and rep.get('final', {}).get('loopErrN') == 0 and rep.get('final', {}).get('pageErrN') == 0
                       and rep.get('live', {}).get('badge') == '3D · v5.5' and rep.get('final', {}).get('emoji') == 0
                       and [s['mode'] for s in rep.get('autoCycle', [])] == ['free', 'off', 'leader'])
rep['totalSec'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v55_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'livePass': rep['livePass'], 'http': rep['http'], 'final': rep.get('final'), 'autoCycle': rep.get('autoCycle'),
                  'badge': rep.get('live', {}).get('badge'), 'ccOnboardOpened': rep.get('live', {}).get('ccOnboardOpened'),
                  'shadow': {k: rep.get('live', {}).get('shadow', {}).get(k) for k in ('alive','hp','hpMax','atk','hpPct','atkPct','castShadowCount','ao','groundRing','groundFog')} if 'live' in rep else None,
                  'mini': rep.get('live', {}).get('mini'), 'dagger': rep.get('live', {}).get('dagger'), 'totalSec': rep['totalSec']}, ensure_ascii=False, indent=1)[:2600])
