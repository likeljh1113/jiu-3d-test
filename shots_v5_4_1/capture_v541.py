#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 검증 캡처 — 분신 연보라블랙/눈매/전투 AI · 3단 콤보/타격감 · UI 마감 · 카르툰 밀착."""
import functools, http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_4_1'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'raw': RAW}
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:250]))
    page.on('console', lambda m: errs.append('console:' + m.text[:180]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v541cap')")
    page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_timeout(1500)

    def shot(name, **kw):
        page.screenshot(path=f'{RAW}/{name}.png', **kw)

    # ── 1. UI (미니 상태창 펼침 · 접힘 / 원정·스토리 아이콘) ──────
    page.evaluate("document.getElementById('msFold').classList.remove('folded'); document.getElementById('msFold').textContent='−'")
    page.wait_for_timeout(200)
    page.screenshot(path=f'{RAW}/ui_open.png', clip={'x': 0, 'y': 0, 'width': 432, 'height': 430})
    rep['uiOpen'] = page.evaluate("window.__JIU3D__.v541().ui")
    page.evaluate("document.getElementById('msFold').click()")
    page.wait_for_timeout(350)
    page.screenshot(path=f'{RAW}/ui_folded.png', clip={'x': 0, 'y': 0, 'width': 432, 'height': 430})
    rep['uiFolded'] = page.evaluate("window.__JIU3D__.v541().ui")
    page.evaluate("document.getElementById('msFold').click()")
    page.wait_for_timeout(250)

    # ── 2. 실시간 전투 템포 런 (부두 초원 · Lv1~3) — 분신 AI/콤보/히트스톱/몬스터 타격 실측 ──
    page.evaluate("window.__JIU3D__.debugComboReset()")
    n0 = page.evaluate("window.__JIU3D__.v541()")
    rep['lookStart'] = {'shadowLook': n0['shadowLook'], 'shadowEyes': n0['shadowEyes'], 'tempo0': n0['tempo']}
    samples = []
    strikeShot = {'done': False}
    prevStrikes = 0
    t_start = time.time()
    while time.time() - t_start < 16.0:
        page.wait_for_timeout(400)
        v = page.evaluate("(() => { const A = window.__JIU3D__, v = A.v541(); return { ai: v.shadowAi, st: v.shadowStats, tp: v.tempo, fps: A.getStats().fps, lv: A.getStats().lv }; })()")
        samples.append(v)
        if (not strikeShot['done']) and v['st']['strikes'] > prevStrikes:
            strikeShot['done'] = True
            shot('shadow_strike_realtime')
            strikeShot['ai'] = v['ai']; strikeShot['st'] = v['st']
        prevStrikes = v['st']['strikes']
    rep['tempoReal'] = page.evaluate("window.__JIU3D__.v541().tempo")
    rep['shadowStatsReal'] = page.evaluate("window.__JIU3D__.v541().shadowStats")
    rep['strikeShot'] = strikeShot
    rep['samplesTail'] = samples[-6:]
    rep['fps'] = samples[-1]['fps'] if samples else None

    # ── 3. 3단 콤보 결정적 캡처 (슬로모) ─────────────────────────
    page.evaluate("window.__JIU3D__.state.timeMul = 0.32")
    combos = {}
    for cb in (0, 1, 2):
        r = page.evaluate("(cb) => window.__JIU3D__.debugLeaderPoke(cb)", cb)
        try:
            page.wait_for_function("(() => { const A = window.__JIU3D__, t = A.v541().tempo; return t.leader && t.leader.attacking && t.leader.attackP >= 0.42; })()", timeout=6000, polling=16)
        except Exception as e:
            print('combo wait fail', cb, str(e)[:120])
        page.wait_for_timeout(70)
        shot(f'combo_{cb}')
        combos[str(cb)] = page.evaluate("(() => { const v = window.__JIU3D__.v541(); return { poke: null, leader: v.tempo.leader, combos: v.tempo.combos, st: v.shadowStats }; })()")
        combos[str(cb)]['poke'] = r
        page.wait_for_timeout(500)
    rep['combos'] = combos

    # ── 4. 분신 실제 공격 타격 순간 (슬로모 · 자연 전투) ─────────
    base = page.evaluate("window.__JIU3D__.v541().shadowStats.strikes")
    try:
        page.wait_for_function("(b) => window.__JIU3D__.v541().shadowStats.strikes >= b + 1", arg=base, timeout=22000, polling=16)
        page.wait_for_timeout(80)
        shot('shadow_strike')
        rep['shadowStrike'] = page.evaluate("(() => { const v = window.__JIU3D__.v541(); return { ai: v.shadowAi, st: v.shadowStats }; })()")
    except Exception as e:
        rep['shadowStrike'] = {'error': str(e)[:120]}

    # ── 5. 몬스터 공격 → 캐릭터 피격 순간 (슬로모) ───────────────
    baseE = page.evaluate("window.__JIU3D__.v541().tempo.enemyStrikes")
    try:
        page.wait_for_function("(b) => window.__JIU3D__.v541().tempo.enemyStrikes >= b + 1", arg=baseE, timeout=26000, polling=16)
        page.wait_for_timeout(70)
        shot('enemy_strike')
        rep['enemyStrike'] = page.evaluate("(() => { const v = window.__JIU3D__.v541(); return { tempo: v.tempo, shadowAi: v.shadowAi }; })()")
    except Exception as e:
        rep['enemyStrike'] = {'error': str(e)[:120]}

    page.evaluate("window.__JIU3D__.state.timeMul = 1")
    page.wait_for_timeout(300)

    rep['final'] = page.evaluate("(() => { const A = window.__JIU3D__, v = A.v541(), s = A.getStats(); return { version: v.version, badge: v.badge, title: v.title, ui: v.ui, errN: (window.__errors || []).length, errs: (window.__errors || []).slice(0, 6), fps: s.fps, map: s.map }; })()")
    rep['errs'] = errs[:10]
    rep['errN'] = len(errs)
    b.close()

json.dump(rep, open(f'{OUT}/v541_capture_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: (v if k in ('errs', 'errN', 'final', 'fps') else str(v)[:260]) for k, v in rep.items()}, ensure_ascii=False, indent=1))
