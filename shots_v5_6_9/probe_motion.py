#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import functools, http.server, threading, os, json, math, sys
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUTJSON = sys.argv[2] if len(sys.argv) > 2 else 'shots_v5_6_9/motion_probe.json'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8828 if len(sys.argv) > 2 else 8820), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 640, 'height': 360}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    errs = []
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.goto(f'http://127.0.0.1:{PORT}/{PAGE}', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('mprobe')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(300)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    res = page.evaluate("""(() => {
      const A = window.__JIU3D__; const out = {};
      const J = {melee:'garent', saint:'sword_saint_v4', lancer:'kaien', seiren:'seiren', archer:'yurian', mage:'yurina'};
      out.move = {};
      for (const st in J) {
        const arr = [];
        for (let i = 0; i < 24; i++) for (let ti = 0; ti < 4; ti++) { const ph = i * Math.PI * 2 / 24; arr.push(A.debugMoveProbe(J[st], ph, 1, 1, false, ti * 1.083)); }
        out.move[st] = arr;
      }
      out.monsterMove = {};
      const M = {boss:'morgas_boss', soldier:'skeleton_soldier', beast:'goblin', undead:'zombie'};
      for (const st in M) {
        const arr = [];
        for (let i = 0; i < 24; i++) { const ph = i * Math.PI * 2 / 24; arr.push(A.debugMoveProbe(M[st], ph, 1, 1, true, 0)); }
        out.monsterMove[st] = arr;
      }
      out.keys = {J: J, M: M};
      return out;
    })()""")
    def rng(arr, key, sub=None):
        vs = [ (a['lp'][key] if sub is None else a['lp'][key]) for a in arr ]
        return round(max(vs) - min(vs), 4), round(max(vs), 4), round(min(vs), 4)
    print('=== ALLY MOVE (ws=1 run=1, phase 0..2pi) — range / max / min ===')
    for st, arr in res['move'].items():
        print(st, 'arm:', {k: rng(arr, k) for k in ['lAx','rAx','lAz','rAz','lFx','rFx','lHx','lHz','rHx','rHz','lAy','rAy']})
        print('   leg:', {k: rng(arr, k) for k in ['lUx','rUx','lLx','rLx','hipsY','spX','spY','lShX','lShZ','rShX','rShZ']})
    print('=== MONSTER MOVE ===')
    for st, arr in res['monsterMove'].items():
        print(st, 'leg:', {k: rng(arr, k) for k in ['lUx','rUx','lLx','rLx','hipsY','hipsRx','hipsRz','spX','spZ','lAx','rAx']})
    # 공격 프로브: 6스타일 × cb 0..2 × p 0..1 (20샘플)
    atk = page.evaluate("""(() => {
      const A = window.__JIU3D__; const out = {};
      const J = {melee:'garent', saint:'sword_saint_v4', lancer:'kaien', seiren:'seiren', archer:'yurian', mage:'yurina'};
      for (const st in J) {
        out[st] = [];
        for (let cb = 0; cb < 3; cb++) for (let i = 0; i <= 20; i++) { const r = A.debugPoseProbe(J[st], cb, i / 20, 1, false); out[st].push({cb, p: i / 20, lp: r.lp}); }
      }
      return out;
    })()""")
    print('=== ALLY ATTACK — max abs spX/spZ/hipsRx/hipsRz/sp1X/sp2X/spY ===')
    summary = {}
    for st, arr in atk.items():
        mx = {}
        for k in ['spX','spZ','hipsRx','hipsRz','sp1X','sp2X','spY','sp1Y','sp2Y','hipsRy']:
            mx[k] = round(max(abs(a['lp'][k]) for a in arr), 3)
        summary[st] = mx
        print(st, mx)
    # combo distinction: pose vector diff between cb0/cb1/cb2 at p=0.5
    diff = {}
    for st, arr in atk.items():
        def at(cb, p): return [a['lp'] for a in arr if a['cb'] == cb and abs(a['p'] - p) < 1e-6][0]
        keys = ['spY','sp1Y','sp2Y','rAx','rAz','lAx','lAz','rFx','lFx','rHx','lHx','spX']
        a0, a1, a2 = at(0,0.5), at(1,0.5), at(2,0.5)
        d01 = max(abs(a0[k]-a1[k]) for k in keys); d02 = max(abs(a0[k]-a2[k]) for k in keys); d12 = max(abs(a1[k]-a2[k]) for k in keys)
        # at p=0.3 (0.1초 만에 구분: attackDur ~0.5s → p 0.2~0.3)
        b0, b1, b2 = at(0,0.25), at(1,0.25), at(2,0.25)
        e01 = max(abs(b0[k]-b1[k]) for k in keys); e12 = max(abs(b1[k]-b2[k]) for k in keys)
        diff[st] = {'p50_01': round(d01,3), 'p50_02': round(d02,3), 'p50_12': round(d12,3), 'p25_01': round(e01,3), 'p25_12': round(e12,3)}
    print('=== COMBO DISTINCTION (max joint delta) ===')
    for st, d in diff.items(): print(st, d)
    json.dump({'allyMove': {st: {k: rng(arr, k) for k in ['lAx','rAx','lAz','rAz','lFx','rFx','lHx','lHz','rHx','rHz','lUx','rUx','lLx','rLx','hipsY','spX','spY','lShX','lShZ','rShX','rShZ']} for st, arr in res['move'].items()},
               'monsterMove': {st: {k: rng(arr, k) for k in ['lUx','rUx','lLx','rLx','hipsY','hipsRx','hipsRz','spX','spZ','lAx','rAx']} for st, arr in res['monsterMove'].items()},
               'attackMax': summary, 'comboDiff': diff}, open(f'{ROOT}/{OUTJSON}','w'), ensure_ascii=False, indent=1)
    print('errs', errs[:3])
    b.close()
httpd.shutdown()
