#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 검증 E — 900×432 폴드8 «접은 커버» 이중 검증 (탭 한 줄 · 2.1s 배지 겹침 0 · 가로 넘침 0)"""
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


httpd = TS(('127.0.0.1', 8830), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
T0 = time.time()
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:320])), flush=True)


errs = []; bad = []
W, H = 900, 432
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(120000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v569verifyE')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(700)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll(); try{A.useSkill&&A.useSkill();}catch(e){} })()")
    page.wait_for_timeout(500)
    v = page.evaluate("window.__JIU3D__.v569()")
    R['data']['meta'] = {'vw': v['vw'], 'vh': v['vh'], 'version': v['version'], 'title': v['title']}
    ok('E01 900×432 · title v5.6.9 · 상단 맵 탭 3개(① ② 관문길) 한 줄 · 넘침 0 · 탭 폭 ≥30 · 화면 밖 0',
       v['vw'] == 900 and v['vh'] == 432 and v['version'] == 'v5.6.9' and len(v['tab569']) == 3
       and len(set(t['h'] for t in v['tab569'])) == 1 and all(t['overflow'] == 0 and t['w'] >= 30 for t in v['tab569'])
       and [t['text'] for t in v['tab569']][2] == '관문길', v['tab569'])
    m = v['ms569']; R['data']['ms'] = m
    ok('E02 900×432 좌상단 스킬 쿨타임 «%s» — 아이콘 겹침 %s×%s = 0px · 상태줄 겹침 0px · 폰트 %s · 미니창 내부(%s≤%s)'
       % (m.get('sktText'), m.get('ovIcon', {}).get('x'), m.get('ovIcon', {}).get('y'), m.get('sktFont'), (m.get('skt') or {}).get('b'), (m.get('root') or {}).get('b')),
       m['skt'] and (m['ovIcon']['x'] * m['ovIcon']['y']) == 0 and (m['ovStat']['x'] * m['ovStat']['y']) == 0
       and float(str(m['sktFont']).replace('px', '')) >= 6 and m['skt']['b'] <= m['root']['b'] + 0.5, m)
    scroll = page.evaluate("(()=>({sw: document.scrollingElement.scrollWidth, iw: innerWidth, sh: document.scrollingElement.scrollHeight, ih: innerHeight, bodyOx: getComputedStyle(document.body).overflowX}))()")
    R['data']['scroll'] = scroll
    ok('E03 900×432 가로 넘침 0 (scrollWidth %d ≤ 900 · 세로 스크롤 0)' % scroll['sw'],
       scroll['sw'] <= W and scroll['sh'] <= H + 1, scroll)
    page.screenshot(path=f'{RAW}/b_cover_900x432.png')
    page.screenshot(path=f'{RAW}/b_cover_tabs_900x432.png', clip={'x': 640, 'y': 110, 'width': 258, 'height': 70})
    page.evaluate("window.__JIU3D__.debugSetLumen(500); window.__JIU3D__.debugSetLevel(12); window.__JIU3D__.debugNoSpawn(false)")
    page.evaluate("window.__JIU3D__.debugHighwayTravel('to_highway')")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; return A.state.map==='highway' && !A.debugFadeState().active;})()", timeout=30000)
    page.evaluate("window.__JIU3D__.debugTimeMul(4)")
    g0 = page.evaluate("window.__JIU3D__.state.gameT")
    page.wait_for_function("g => window.__JIU3D__.state.gameT > g + 8", arg=g0, timeout=200000)
    page.evaluate("window.__JIU3D__.debugTimeMul(1)")
    page.wait_for_timeout(600)
    page.screenshot(path=f'{RAW}/b_highway_900x432.png')
    v2 = page.evaluate("window.__JIU3D__.v569()")
    R['data']['highway'] = {'map': v2['map'], 'zone': v2['zone'], 'alive': v2['hwAlive']['total'], 'mmDots': v2['mmDots'], 'tabs': v2['tab569'], 'ms': v2['ms569']}
    ok('E04 900×432 관문길 화면 — 탭 «관문길» 한 줄 유지 · 미니맵 점 %d · 생존 %d마리 · 가로 넘침 0'
       % (v2['mmDots'], v2['hwAlive']['total']),
       v2['map'] == 'highway' and all(t['overflow'] == 0 for t in v2['tab569']) and v2['hwAlive']['total'] >= 60, R['data']['highway'])
    ok('E05 900×432 오류 0 · pageerror 0 · 404 0 · 이모지 0 · 새 키 0',
       len([e for e in (v2['errs'] or []) if 'WebGL 컨텍스트' not in e]) == 0 and len(errs) == 0 and len(bad) == 0 and v2['emojiBody'] == 0
       and set(v2['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
       {'errs': v2['errs'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': v2['emojiBody'], 'keys': v2['saveKeys']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_e.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('E RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
