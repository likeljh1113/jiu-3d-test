#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 짧은 세션 — 몬스터 공격·캐릭터 피격 순간 (슬로모) 캡처."""
import functools, http.server, socketserver, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_4_1'; RAW = f'{OUT}/raw'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]; threading.Thread(target=httpd.serve_forever, daemon=True).start()
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:250]))
    page.on('console', lambda m: errs.append('console:' + m.text[:180]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v541enemy')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_timeout(1200)
    page.evaluate("window.__JIU3D__.debugComboReset()")
    # 1) 실속도로 전투가 붙을 때까지 대기 (첫 피격 발생 순간)
    warm = False
    for _ in range(70):
        page.wait_for_timeout(300)
        st = page.evaluate("(() => { const v = window.__JIU3D__.v541(); return { e: v.tempo.enemyStrikes, hp: document.getElementById('msHpN').textContent, a: v.tempo.allySwings, s: v.shadowStats.strikes }; })()")
        if st['e'] >= 1 or st['hp'].split('/')[0].strip() != '570':
            warm = True; rep['warmState'] = st; break
    rep['warm'] = warm
    # 2) 슬로모로 전환해 다음 몬스터 타격 순간을 캡처
    page.evaluate("window.__JIU3D__.state.timeMul = 0.22")
    base = page.evaluate("window.__JIU3D__.v541().tempo.enemyStrikes")
    try:
        page.wait_for_function("(b) => window.__JIU3D__.v541().tempo.enemyStrikes >= b + 1", arg=base, timeout=40000, polling=16)
        page.wait_for_timeout(80)
        page.screenshot(path=f'{RAW}/enemy_strike.png')
        rep['enemyStrike'] = page.evaluate("(() => { const v = window.__JIU3D__.v541(); return { tempo: v.tempo, shadowAi: v.shadowAi, st: v.shadowStats, ui: { hp: document.getElementById('msHpN').textContent } }; })()")
    except Exception as e:
        rep['enemyStrike'] = {'error': str(e)[:140]}
    page.evaluate("window.__JIU3D__.state.timeMul = 1")
    page.wait_for_timeout(200)
    rep['final'] = page.evaluate("(() => { const A = window.__JIU3D__, v = A.v541(), s = A.getStats(); return { version: v.version, badge: v.badge, errN: (window.__errors || []).length, errs: (window.__errors || []).slice(0, 5), fps: s.fps }; })()")
    rep['errs'] = errs[:8]; rep['errN'] = len(errs)
    b.close()
json.dump(rep, open(f'{OUT}/v541_enemy_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(rep, ensure_ascii=False)[:900])
