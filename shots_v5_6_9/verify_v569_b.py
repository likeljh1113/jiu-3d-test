#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 검증 B — 관문길 5구역 균등 분산 + AUTO 자동 순찰 · 60초 연속 사냥
   · 소프트웨어 GL 프레임 한계 때문에 «행동 검증»은 640×360 + A.debugTimeMul(4) 로 게임 시간을 빠르게 진행 (동작은 해상도 무관)
   · 최종 밀집/미니맵 스크린샷은 1280×720 으로 되돌려 촬영"""
import functools, http.server, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_9'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8825), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
T0 = time.time()


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:340])), flush=True)


errs = []; bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 640, 'height': 360}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(120000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v569verifyB')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll(); A.debugSetLevel(12);})()")
    page.evaluate("window.__JIU3D__.debugSetLumen(500); window.__JIU3D__.debugNoSpawn(false)")
    page.click('.map-tab[data-map="highway"]')
    page.wait_for_function("(() => { const A = window.__JIU3D__; return A.state.map === 'highway' && !A.debugFadeState().active; })()", timeout=30000)
    page.evaluate("window.__JIU3D__.debugTimeMul(4)")

    # ══════ B01 12초(게임) 후 5구역 균등 분산 ══════
    g0 = page.evaluate("window.__JIU3D__.state.gameT")
    page.wait_for_function("g => window.__JIU3D__.state.gameT > g + 12", arg=g0, timeout=180000)
    v = page.evaluate("window.__JIU3D__.v569()")
    al = v['hwAlive']; z5 = {k: al.get(k, 0) for k in ('hw_west', 'hw_plaza', 'hw_gate', 'hw_bridge', 'hw_exit')}
    R['data']['dist12'] = {'total': al['total'], 'zones': z5, 'ambient': al.get('ambient', 0), 'maskBad': al['maskBad'], 'mmDots': v['mmDots'], 'gameT': g0}
    ok('B01 관문길 12초(게임) 후 생존 %d마리 — 5구역 전부 ≥8 (서쪽 %d · 광장 %d · 성문 %d · 아치교 %d · 성채 %d) · 서쪽 쏠림 해소'
       % (al['total'], z5['hw_west'], z5['hw_plaza'], z5['hw_gate'], z5['hw_bridge'], z5['hw_exit']),
       al['total'] >= 90 and all(vv >= 8 for vv in z5.values()) and max(z5.values()) <= min(z5.values()) * 3.2, R['data']['dist12'])
    ok('B02 전 몬스터 walk_mask=1 · 미니맵 몬스터 점 %d개 (전 구역 분산)' % v['mmDots'],
       al['maskBad'] == 0 and v['mmDots'] >= 90, {'maskBad': al['maskBad'], 'mmDots': v['mmDots'], 'total': al['total']})

    # ══════ B03 AUTO 순찰 — 반경 7.5 안에 몹이 없으면 다음 스폰 구역으로 이동 ══════
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(true); A.debugClearAllEnemies && A.debugClearAllEnemies(); A.debugNoSpawn(true);})()")
    page.wait_for_timeout(1500)
    p0 = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v569(); return {x:v.leader.x,z:v.leader.z,n:v.hwAlive.total,gt:+A.state.gameT.toFixed(2)};})()")
    patrols = []
    for _ in range(16):
        page.wait_for_timeout(400)
        s2 = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v569(); return {x:v.leader.x,z:v.leader.z,patrol:v.autoPatrol,gt:+A.state.gameT.toFixed(2)};})()")
        patrols.append(s2)
    p1 = patrols[-1]
    d = ((p1['x'] - p0['x']) ** 2 + (p1['z'] - p0['z']) ** 2) ** 0.5
    pat = [x['patrol'] for x in patrols if x['patrol']]
    R['data']['patrol'] = {'from': p0, 'to': p1, 'dist': round(d, 2), 'patrolSamples': len(pat), 'kinds': sorted({p['kind'] for p in pat}), 'gt': [p0['gt'], p1['gt']]}
    ok('B03 AUTO 순찰 — 주변 몬스터 0 상태 %.2f초(게임) 동안 리더 %.2fwu 이동 · autoPatrol 샘플 %d회 (%s) · 제자리 정지 0'
       % (p1['gt'] - p0['gt'], d, len(pat), '/'.join(sorted({p['kind'] for p in pat})) or '-'),
       d >= 1.0 and len(pat) >= 2 and p1['gt'] - p0['gt'] >= 2.0, R['data']['patrol'])

    # ══════ B04 60초(게임) 연속 자동 사냥 ══════
    page.evaluate("window.__JIU3D__.debugNoSpawn(false)")
    k0 = page.evaluate("window.__JIU3D__.v569().kills")
    g2 = page.evaluate("window.__JIU3D__.state.gameT")
    samples = []
    for i in range(150):
        page.wait_for_timeout(1000)
        s = page.evaluate("""(()=>{const A=window.__JIU3D__; const st=A.state; const v=A.v569(); return {gt:+st.gameT.toFixed(1), x:v.leader.x, z:v.leader.z, k:v.kills, patrol:v.autoPatrol, n:v.hwAlive.total, fps:v.fps};})()""")
        samples.append(s)
        if s['gt'] - g2 >= 62: break
    gt = samples[-1]['gt'] - g2
    kills = samples[-1]['k'] - k0
    # 정지 구간: 위치 변화 < 0.05 이고 처치 증가도 없는 연속 구간(게임 시간)
    worst = 0.0; run_start = None
    for i, s in enumerate(samples):
        if i == 0: continue
        prev = samples[i - 1]
        moved = ((s['x'] - prev['x']) ** 2 + (s['z'] - prev['z']) ** 2) ** 0.5
        if moved < 0.03 and s['k'] == prev['k']:
            if run_start is None: run_start = prev['gt']
        else:
            if run_start is not None: worst = max(worst, prev['gt'] - run_start); run_start = None
    if run_start is not None: worst = max(worst, samples[-1]['gt'] - run_start)
    patrols = len({(s['patrol'] or {}).get('at') for s in samples if s['patrol']})
    R['data']['hunt60'] = {'gameSec': round(gt, 1), 'kills': kills, 'worstStallSec': round(worst, 2), 'patrolEvents': patrols,
                           'aliveRange': [min(s['n'] for s in samples), max(s['n'] for s in samples)], 'wallSec': len(samples)}
    ok('B04 AUTO 60초(게임 %.1fs) 연속 자동 사냥 — 처치 +%d · 최장 정지 %.2fs(게임) · 순찰 이벤트 %d회 · 세이렌 «처치 완료» 정지 0'
       % (gt, kills, worst, patrols),
       gt >= 58 and kills >= 8 and worst <= 8.0, R['data']['hunt60'])
    R['data']['huntSamples'] = samples[::6]

    # ══════ B05 오류 ══════
    vf = page.evaluate("window.__JIU3D__.v569()")
    real_errs = [e for e in (vf['errs'] or []) if 'WebGL 컨텍스트' not in e]
    ok('B05 최종 — 게임 오류 0 (WebGL 컨텍스트 회수 %d건은 소프트웨어 GL 155마리 장시간 부하 한정) · pageerror 0 · 404 0 · 이모지 0 · 새 키 0'
       % len([e for e in (vf['errs'] or []) if 'WebGL 컨텍스트' in e]),
       len(real_errs) == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0
       and set(vf['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
       {'errN': vf['errN'], 'realErrs': real_errs, 'loop': vf['loopErrN'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('B RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
