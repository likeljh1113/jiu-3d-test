#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.2 검증 — 결정적 제자리 평타(1·2·3타) 드리프트 · 세이렌+분신 실주행 10타+ · error 0 · 배지 v5.4.2.
   V542_MODE = pokes | natural | full (세션을 나눠 돌려 소프트웨어 GL 세션 수명(≈80s) 안에서 error 0 을 지킨다)."""
import functools, http.server, socketserver, threading, os, json, time, math
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_4_2'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
DSF = float(os.environ.get('V542_DSF', '1'))
MODE = os.environ.get('V542_MODE', 'full')
BUDGET = float(os.environ.get('V542_BUDGET', '45'))
NAT_TM = float(os.environ.get('V542_TM', '1.8'))
VW = int(os.environ.get('V542_VW', '432'))
VH = int(os.environ.get('V542_VH', '900'))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'raw': RAW, 'mode': MODE, 'dsf': DSF, 'budget': BUDGET, 'timeMul': NAT_TM, 'vp': [VW, VH]}
t0 = time.time()
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=DSF, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:250]))
    page.on('console', lambda m: errs.append('console:' + m.text[:180]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v542verify')")
    page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.wait_for_timeout(800)
    rep['loadSec'] = round(time.time() - t0, 1)

    def V():
        return page.evaluate("window.__JIU3D__.v542()")

    def enemy_by_id(v, eid):
        for e in v['enemies']:
            if e['id'] == eid:
                return e
        return None

    v0 = V()
    rep['badge'] = {'version': v0['version'], 'badge': v0['badge'], 'title': v0['title']}
    rep['style'] = v0['kb']['style']
    rep['startStats'] = page.evaluate("(() => { const s = window.__JIU3D__.getStats(); return { lv: s.lv, atk: s.farm && s.farm.karinaAtk }; })()")
    page.evaluate("window.__JIU3D__.debugComboReset()")

    # ── 1. 결정적 제자리 타격 측정: 적 AI 를 hold 게임초 동안 멈춰 세우고 리더 평타 1·2·3타 ──
    if MODE in ('pokes', 'full'):
        rep['pokes'] = []

        def wait_target(timeout=40.0, min_hp=70):
            ts = time.time()
            while time.time() - ts < timeout:
                v = V()
                L = v['leader']
                if L:
                    cands = []
                    for e in v['enemies']:
                        if e['boss'] or e['hp'] < min_hp:
                            continue
                        d = math.hypot(e['x'] - L['x'], e['z'] - L['z'])
                        if d <= 1.20:
                            cands.append((e['hp'], -d, e))
                    if cands:
                        cands.sort(key=lambda x: (-x[0], x[1]))
                        return cands[0][2]
                page.wait_for_timeout(120)
            return None

        for cb in (0, 1, 2):
            attempts = []
            rec = None
            for attempt in range(3):
                page.evaluate("window.__JIU3D__.state.timeMul = 1.0")
                min_hp = 150 if cb == 2 else 70
                tgt = wait_target(min_hp=min_hp)
                r2 = {'cb': cb, 'attempt': attempt}
                if tgt is None:
                    r2['error'] = 'no target in reach'
                    attempts.append(r2)
                    continue
                tid = tgt['id']
                k0 = V()['kb']['counts']
                r2['countsBefore'] = k0
                poke = page.evaluate("([cb, id, hold]) => window.__JIU3D__.debugKbPoke(cb, id, hold)", [cb, tid, 3])
                r2['poke'] = poke
                before = {'x': poke['target']['x'], 'z': poke['target']['z'], 'hp': poke['target']['hp'], 'id': tid, 'kind': poke['target']['kind']}
                r2['before'] = before
                want_kind = 'combo3' if cb == 2 else 'basic12'
                r2['wantKind'] = want_kind
                try:
                    page.wait_for_function("(k) => { const c = window.__JIU3D__.v542().kb.counts; return c.basic12 > k.basic12 || c.combo3 > k.combo3; }", arg=k0, timeout=9000, polling=16)
                    hit_ok = True
                except Exception as e:
                    hit_ok = False
                    r2['hitWaitError'] = str(e)[:120]
                vhit = V()
                ehit = enemy_by_id(vhit, tid)
                r2['hitOk'] = hit_ok
                r2['hit'] = {'enemy': ehit, 'leader': vhit['leader'], 'last': vhit['kb']['last'], 'counts': vhit['kb']['counts']}
                if ehit is not None:
                    page.screenshot(path=f'{RAW}/poke_cb{cb}_hit.png')
                    r2['hitShot'] = f'poke_cb{cb}_hit.png'
                t_wait = time.time()
                while time.time() - t_wait < 1.6:
                    page.wait_for_timeout(100)
                    vv = V()
                    ee = enemy_by_id(vv, tid)
                    if ee is None:
                        break
                    if ee['kbT'] <= 0 and ee['punchT'] <= 0 and (time.time() - t_wait) >= 0.8:
                        break
                va = V()
                ea = enemy_by_id(va, tid)
                r2['after'] = ea
                if ea is not None:
                    r2['drift'] = round(math.hypot(ea['x'] - before['x'], ea['z'] - before['z']), 4)
                    r2['ok'] = True
                    attempts.append(r2)
                    rec = r2
                    break
                r2['died'] = True
                attempts.append(r2)
            if rec is None and attempts:
                rec = attempts[-1]
                rec['failedAll'] = True
            rec = dict(rec)
            rec['attempts'] = [a for a in attempts if a is not rec]
            rep['pokes'].append(rec)

    # ── 2. 실주행: 세이렌 리더 + 분신 자연 전투로 평타 10타 이상 ────────────────
    if MODE in ('natural', 'full'):
        page.evaluate("window.__JIU3D__.debugComboReset()")
        page.evaluate("(tm) => { window.__JIU3D__.state.timeMul = tm; }", NAT_TM)
        samples = []
        shots = []
        prev_b = prev_s = 0
        nat_start = time.time()
        hit_shot_done = False
        shadow_shot_done = False
        while time.time() - nat_start < BUDGET:
            page.wait_for_timeout(350)
            v = V()
            c = v['kb']['counts']
            basic_total = c['basic12'] + c['shadow']
            samples.append({'t': round(time.time() - nat_start, 1), 'counts': c, 'drift': v['kb']['drift'],
                            'hitstopN': v['tempo']['hitstopN'],
                            'allySwings': v['tempo']['allySwings'], 'shadowStrikes': v['shadowStats']['strikes']})
            if (not hit_shot_done) and (c['basic12'] > prev_b):
                hit_shot_done = True
                page.screenshot(path=f'{RAW}/natural_leader_hit.png')
                shots.append({'file': 'natural_leader_hit.png', 'counts': dict(c), 'last': v['kb']['last']})
            if (not shadow_shot_done) and (c['shadow'] > prev_s):
                shadow_shot_done = True
                page.screenshot(path=f'{RAW}/natural_shadow_hit.png')
                shots.append({'file': 'natural_shadow_hit.png', 'counts': dict(c), 'last': v['kb']['last']})
            prev_b, prev_s = c['basic12'], c['shadow']
            if basic_total >= 10 and c['basic12'] >= 5:
                break
        nat_end = V()
        rep['natural'] = {
            'sec': round(time.time() - nat_start, 1),
            'kb': nat_end['kb'],
            'tempo': {k: nat_end['tempo'][k] for k in ('combos', 'allySwings', 'hitstopN', 'hitstopFrames', 'enemyStrikes', 'leaderKey')},
            'shadowStats': nat_end['shadowStats'],
            'samplesN': len(samples), 'samplesTail': samples[-4:],
        }
        rep['shots'] = shots
        rep['fps'] = page.evaluate("window.__JIU3D__.getStats().fps")

    page.evaluate("window.__JIU3D__.state.timeMul = 1")
    page.wait_for_timeout(250)
    vf = V()
    rep['final'] = {'version': vf['version'], 'badge': vf['badge'], 'title': vf['title'], 'kb': vf['kb'],
                    'errN': vf['errN'], 'errs': page.evaluate("(window.__errors || []).slice(0, 8)"), 'loopErrN': vf['loopErrN'],
                    'map': page.evaluate("window.__JIU3D__.getStats().map")}
    rep['errs'] = errs[:10]
    rep['errN'] = len(errs)
    rep['totalSec'] = round(time.time() - t0, 1)
    b.close()

suffix = '' if MODE == 'full' else f'_{MODE}'
json.dump(rep, open(f'{OUT}/v542_verify_report{suffix}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)


def brief_poke(p):
    h = p.get('hit', {})
    e = h.get('enemy')
    a = p.get('after')
    return {'cb': p['cb'], 'kind': p.get('before', {}).get('kind'), 'hp': [p.get('before', {}).get('hp'), e.get('hp') if e else None, a.get('hp') if a else None],
            'hitOk': p.get('hitOk'),
            'hit': {k: e.get(k) for k in ('punchT', 'flashT', 'kbT', 'kbLast')} if e else None,
            'after': {k: a.get(k) for k in ('kbT', 'kbDrift', 'kbLast')} if a else None,
            'before': [p.get('before', {}).get('x'), p.get('before', {}).get('z')],
            'afterPos': [a.get('x'), a.get('z')] if a else None,
            'drift': p.get('drift'), 'died': p.get('died'), 'error': p.get('error'), 'failedAll': p.get('failedAll'), 'wantKind': p.get('wantKind'), 'countsBefore': p.get('countsBefore'), 'countsAtHit': h.get('counts')}


out = {'mode': MODE, 'badge': rep['badge'], 'loadSec': rep.get('loadSec'), 'startStats': rep.get('startStats'),
       'final': {k: rep['final'][k] for k in ('version', 'badge', 'title', 'errN', 'loopErrN')},
       'finalKb': rep['final']['kb'], 'errN': rep['errN'], 'errs': rep['errs'], 'totalSec': rep.get('totalSec')}
if 'pokes' in rep:
    out['pokes'] = [brief_poke(p) for p in rep['pokes']]
if 'natural' in rep:
    out['natural'] = {k: rep['natural'][k] for k in ('sec', 'kb', 'shadowStats')}
    out['naturalTempo'] = rep['natural']['tempo']
    out['fps'] = rep.get('fps')
print(json.dumps(out, ensure_ascii=False, indent=1, default=str)[:6500])
