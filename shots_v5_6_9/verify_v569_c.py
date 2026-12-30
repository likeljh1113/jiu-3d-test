#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 검증 C (1280×720) — 지휘 자동·권장(highway 등록 · AUTO ON/레벨업 자동 이동 · 수동 존중 · ob-apply 회귀)
   + 관문길 밀집/미니맵 1280 스크린샷"""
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


httpd = TS(('127.0.0.1', 8827), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
T0 = time.time()


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:340])), flush=True)


errs = []; bad = []
W, H = 1280, 720
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(120000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v569verifyC')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(600)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")

    # ══════ C01 ZONES_3D highway 등록 ══════
    v = page.evaluate("window.__JIU3D__.v569()")
    z3 = {z['id']: z for z in v['cmd']['zones3d']}
    R['data']['zones3d'] = v['cmd']['zones3d']
    ok('C01 지휘 ZONES_3D — 관문길(highway, Lv.10~15) 정식 등록 · ① 태초의 섬 · ② 잿빛 지하묘지(14) 유지',
       'highway' in z3 and z3['highway']['recLv'] == 10 and z3['highway']['recMax'] == 15 and z3['island']['recLv'] == 1 and z3['catacomb']['recLv'] == 14,
       v['cmd']['zones3d'])

    # ══════ C02 레벨별 권장 사냥터 ══════
    recs = {}
    for lv in (1, 9, 10, 12, 15, 16, 23, 30):
        page.evaluate("lv => window.__JIU3D__.debugSetLevel(lv)", lv)
        recs[lv] = page.evaluate("window.__JIU3D__.debugCmdAuto()")
    R['data']['recs'] = {k: {'map': v2.get('map'), 'zone': v2.get('zoneId'), 'name': v2.get('name'), 'recLv': v2.get('recLv')} for k, v2 in recs.items()}
    ok('C02 레벨별 권장 사냥터 — Lv.1·9 → ① 섬(pier) · Lv.10·12·15 → 관문길(hw_west) · Lv.16·23·30 → ② 잿빛 지하묘지(catacomb1)',
       recs[1]['map'] == 'island' and recs[1]['zoneId'] == 'pier' and recs[9]['zoneId'] == 'pier'
       and recs[10]['map'] == 'highway' and recs[10]['zoneId'] == 'hw_west' and recs[12]['map'] == 'highway' and recs[15]['map'] == 'highway'
       and recs[16]['map'] == 'catacomb' and recs[23]['zoneId'] == 'catacomb1' and recs[30]['map'] == 'catacomb', R['data']['recs'])

    # ══════ C03 AUTO ON 전환 → Lv.23 ② 잿빛 지하묘지 자동 이동 ══════
    page.evaluate("window.__JIU3D__.debugSetLevel(23)")
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.cmdCycle()")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; const c=A.v569().cmd; return c.last && c.last.arrived !== null;})()", timeout=30000)
    v = page.evaluate("window.__JIU3D__.v569()")
    la = v['cmd']['last']
    R['data']['autoOnCatacomb'] = {'last': la, 'map': v['map'], 'zone': v['zone']}
    ok('C03 AUTO ON 전환만으로 Lv.23 → ②-1 상층 예배당 회랑 이동 (reason auto_on · arrived · 재시작 없이)',
       la and la['map'] == 'catacomb' and la['zoneId'] == 'catacomb1' and la['arrived'] == 'catacomb1' and la['reason'] == 'auto_on'
       and v['map'] == 'catacomb' and (v['zone'] or {}).get('id') == 'catacomb1', R['data']['autoOnCatacomb'])

    # ══════ C04 레벨업 → 관문길 자동 이동 (주기 체크) ══════
    page.evaluate("window.__JIU3D__.debugSetLevel(12)")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; return A.state.map==='highway';})()", timeout=30000)
    page.wait_for_function("(()=>{const A=window.__JIU3D__; const v=A.v569(); return v.map==='highway' && !A.debugFadeState().active;})()", timeout=30000)
    v = page.evaluate("window.__JIU3D__.v569()")
    la = v['cmd']['last']
    R['data']['levelDropHighway'] = {'last': la, 'map': v['map'], 'zone': v['zone']}
    ok('C04 Lv.12 로 내려가면 주기 체크가 권장 사냥터 «관문길» 로 자동 이동 (hw_west 도착 · reason tick)',
       v['map'] == 'highway' and (v['zone'] or {}).get('id') == 'hw_west' and la and la['map'] == 'highway' and la['arrived'] == 'hw_west'
       and la['basis'] and '관문길' in (la['basis'] or ''), R['data']['levelDropHighway'])

    # ══════ C05 1280 밀집·미니맵 스크린샷 ══════
    page.evaluate("window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.debugTimeMul(4)")
    g0 = page.evaluate("window.__JIU3D__.state.gameT")
    page.wait_for_function("g => window.__JIU3D__.state.gameT > g + 11", arg=g0, timeout=200000)
    page.evaluate("window.__JIU3D__.debugTimeMul(1)")
    page.wait_for_timeout(800)
    v = page.evaluate("window.__JIU3D__.v569()")
    z5 = {k: v['hwAlive'].get(k, 0) for k in ('hw_west', 'hw_plaza', 'hw_gate', 'hw_bridge', 'hw_exit')}
    page.screenshot(path=f'{RAW}/a_highway_density_1280.png')
    page.screenshot(path=f'{RAW}/a_minimap_1280.png', clip={'x': 1020, 'y': 8, 'width': 256, 'height': 186})
    page.evaluate("window.__JIU3D__.debugMoveLeaderTo(0.5067, 0.6693)")
    page.wait_for_timeout(1500)
    page.screenshot(path=f'{RAW}/a_highway_plaza_1280.png')
    R['data']['density1280'] = {'total': v['hwAlive']['total'], 'zones': z5, 'mmDots': v['mmDots'], 'fps': v['fps']}
    ok('C05 1280×720 관문길 밀집 촬영 — 생존 %d마리 (서쪽 %d · 광장 %d · 성문 %d · 아치교 %d · 성채 %d) · 미니맵 점 %d'
       % (v['hwAlive']['total'], z5['hw_west'], z5['hw_plaza'], z5['hw_gate'], z5['hw_bridge'], z5['hw_exit'], v['mmDots']),
       v['hwAlive']['total'] >= 90 and all(x >= 8 for x in z5.values()) and v['mmDots'] >= 90, R['data']['density1280'])

    # ══════ C06 수동 맵 선택 존중 ══════
    page.evaluate("window.__JIU3D__.debugSetLevel(12)")   # C05 사냥으로 오른 레벨을 고정 (수동 홀드는 «같은 레벨» 동안 유지되는 규칙)
    page.wait_for_timeout(600)
    page.click('.map-tab[data-map="island"]')
    page.wait_for_function("(()=>{const A=window.__JIU3D__; return A.state.map==='island' && !A.debugFadeState().active;})()", timeout=25000)
    page.wait_for_timeout(1200)
    h1 = page.evaluate("window.__JIU3D__.v569()")
    page.wait_for_function("() => window.__JIU3D__.state.gameT > %f + 6" % page.evaluate("window.__JIU3D__.state.gameT"), timeout=60000)
    h2 = page.evaluate("window.__JIU3D__.v569()")
    R['data']['manualHold'] = {'hold': h2['cmd']['hold'], 'map1': h1['map'], 'map2': h2['map'], 'zone2': h2['zone']}
    ok('C06 수동 탭 선택 존중 — AUTO ON 이어도 섬에 6초(게임) 머무름 (즉시 되끌림 0 · ccAutoHold %s · lv %s)'
       % ((h2['cmd']['hold'] or {}).get('map'), (h2['cmd']['hold'] or {}).get('lv')),
       h1['map'] == 'island' and h2['map'] == 'island' and h2['cmd']['hold'] and h2['cmd']['hold']['map'] == 'island', R['data']['manualHold'])

    # ══════ C07 레벨업 시 자동 이동 재개 ══════
    page.evaluate("window.__JIU3D__.debugSetLevel(16)")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; const v=A.v569(); return v.map==='catacomb' && v.cmd.hold===null;})()", timeout=40000)
    v = page.evaluate("window.__JIU3D__.v569()")
    R['data']['resume'] = {'map': v['map'], 'zone': v['zone'], 'last': v['cmd']['last'], 'hold': v['cmd']['hold']}
    ok('C07 레벨업(Lv.16) 시 수동 홀드 해제 → ② 묘지 자동 이동 재개 (hold null · catacomb1)',
       v['map'] == 'catacomb' and (v['zone'] or {}).get('id') == 'catacomb1' and v['cmd']['hold'] is None, R['data']['resume'])

    # ══════ C08 ob-apply 회귀 (Lv.1 → 섬 pier / Lv.20 → catacomb1 recLv 14) ══════
    page.evaluate("window.__JIU3D__.debugSetLevel(1)")
    page.evaluate("window.__JIU3D__.setAuto(false)")
    page.evaluate("window.__JIU3D__.debugCmdResetOnboard()")
    page.evaluate("window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(400)
    page.evaluate("""(()=>{ const ob=document.querySelector('#ccBody [data-cc="ob"][data-ob="zone"][data-val="auto"]'); if (ob) ob.click(); })()""")
    page.wait_for_timeout(150)
    page.evaluate("document.querySelector('#ccBody [data-cc=\"ob-apply\"]').click()")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; const c=A.v569().cmd; return c.last && c.last.arrived !== null;})()", timeout=30000)
    v = page.evaluate("window.__JIU3D__.v569()")
    la1, z1 = v['cmd']['last'], v['zone']
    page.evaluate("window.__JIU3D__.setAuto(false)")
    R['data']['obApply1'] = {'last': la1, 'zone': z1, 'map': v['map']}
    ok('C08 ob-apply 회귀① — Lv.1 자동·권장 → ① 태초의 섬 pier 도착 (recLv 1 · arrived)',
       la1 and la1['map'] == 'island' and la1['arrived'] == la1['zoneId'] and la1['recLv'] == 1 and v['map'] == 'island', R['data']['obApply1'])

    page.evaluate("(()=>{ const A=window.__JIU3D__; A.debugSetLevel(20); const c=A.debugMakeComp('rare', null, '검증동료'); A.debugSetLevel(20, c.id); A.debugSetParty([c.id]); })()")
    page.wait_for_timeout(500)
    page.evaluate("(()=>{ const A=window.__JIU3D__; A.debugCmdResetOnboard(); A.cmdClose(); A.cmdOpen(); return true; })()")
    page.wait_for_timeout(350)
    page.evaluate("""(()=>{ const ob=document.querySelector('#ccBody [data-cc="ob"][data-ob="zone"][data-val="auto"]'); if (ob) ob.click(); })()""")
    page.wait_for_timeout(120)
    page.evaluate("document.querySelector('#ccBody [data-cc=\"ob-apply\"]').click()")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; const c=A.v569().cmd; return c.last && c.last.arrived !== null;})()", timeout=30000)
    v = page.evaluate("window.__JIU3D__.v569()")
    la2 = v['cmd']['last']
    R['data']['obApply2'] = {'last': la2, 'map': v['map'], 'zone': v['zone']}
    ok('C09 ob-apply 회귀② — Lv.20 자동·권장 → ②-1 상층 예배당 회랑 도착 (zoneId catacomb1 · recLv 14)',
       la2 and la2['map'] == 'catacomb' and la2['zoneId'] == 'catacomb1' and la2['arrived'] == 'catacomb1' and la2['recLv'] == 14
       and v['map'] == 'catacomb' and (v['zone'] or {}).get('id') == 'catacomb1', R['data']['obApply2'])
    page.evaluate("window.__JIU3D__.setAuto(false)")

    # ══════ C10 오류 ══════
    vf = page.evaluate("window.__JIU3D__.v569()")
    ctx_loss = [e for e in (vf['errs'] or []) if 'WebGL 컨텍스트' in e]
    real_errs = [e for e in (vf['errs'] or []) if 'WebGL 컨텍스트' not in e]
    R['data']['ctxLoss'] = {'n': len(ctx_loss), 'note': '소프트웨어 GL(SwiftShader) 장시간 부하 시 GPU 프로세스가 컨텍스트를 회수 — 실제 GPU 기기 무관 · 게임 로직 오류 아님'}
    ok('C10 최종 — 게임 오류 0 (window error 중 WebGL 컨텍스트 회수 %d건은 소프트웨어 GL 환경 한정) · pageerror 0 · 404 0 · 이모지 0 · 새 키 0'
       % len(ctx_loss),
       len(real_errs) == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0
       and set(vf['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
       {'errN': vf['errN'], 'realErrs': real_errs, 'ctxLoss': len(ctx_loss), 'loop': vf['loopErrN'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_c.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('C RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
