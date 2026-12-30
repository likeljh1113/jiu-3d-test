#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 검증 F — v5.6.8 회귀 (① 태초의 섬·② 지하묘지 스폰 · 지휘 패널 칩 레이아웃 · 월드맵 · 주문서 가격)
   · 스폰 밀도는 게임 시간 기준으로 대기(A.debugTimeMul 로 가속) — 소프트웨어 GL 프레임 한계 대응"""
import functools, http.server, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_9'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8833), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
T0 = time.time()
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:320])), flush=True)

errs = []; bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(120000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v569verifyF')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(600)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(false); A.debugTimeMul(4); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_function("() => window.__JIU3D__.v569().enemies.length > 8", timeout=90000)
    v = page.evaluate("window.__JIU3D__.v569()")
    en = v['enemies']
    R['data']['island'] = {'n': len(en), 'spawner': v['spawner'], 'map': v['map'], 'zone': v['zone']}
    ok('F01 ① 태초의 섬 스폰 회귀 — %d마리 · 스폰 구역 %s (플랜 슬롯 %d)' % (len(en), v['spawner'].get('zoneId'), v['spawner'].get('slots')),
       v['map'] == 'island' and len(en) >= 8 and v['spawner']['map'] == 'island', R['data']['island'])
    ok('F02 ① 태초의 섬 전 몬스터 walk_mask=1', all(e['mask'] == 1 for e in en), [e for e in en if e['mask'] != 1][:3])

    # ② 지하묘지 스폰 회귀
    page.evaluate("window.__JIU3D__.debugZoneFadeSwitch('catacomb')")
    page.wait_for_function("(()=>{const A=window.__JIU3D__; return A.state.map==='catacomb' && !A.debugFadeState().active;})()", timeout=25000)
    page.wait_for_function("() => window.__JIU3D__.v569().enemies.length > 4", timeout=90000)
    v = page.evaluate("window.__JIU3D__.v569()")
    R['data']['catacomb'] = {'n': len(v['enemies']), 'zone': v['zone'], 'spawner': v['spawner']}
    ok('F03 ② 잿빛 지하묘지 스폰 회귀 — %d마리 · zone %s' % (len(v['enemies']), (v['zone'] or {}).get('id')),
       v['map'] == 'catacomb' and len(v['enemies']) >= 4, R['data']['catacomb'])

    # 지휘 패널 칩 레이아웃 (1280)
    page.evaluate("window.__JIU3D__.debugTimeMul(1); window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(500)
    lay = page.evaluate("""(()=>{const b=document.getElementById('ccBody'); const chips=Array.from(b.querySelectorAll('.cc-chip'));
        const groups=Array.from(b.querySelectorAll('.cc-grp'));
        const zoneChips=Array.from(b.querySelectorAll('[data-cc="ob"][data-ob="zone"]')).map(x=>x.textContent.trim());
        return {chips:chips.length, groups:groups.length, zoneChips:zoneChips, scrollH:b.scrollHeight, clientH:b.clientHeight,
                bodyW:b.clientWidth, overflowY:+Math.max(0,b.scrollHeight-b.clientHeight).toFixed(0),
                panel:(document.getElementById('ccModal')||{}).className};})()""")
    R['data']['cmdPanel1280'] = lay
    ok('F04 지휘 패널 레이아웃 회귀 — 구역 칩 4개(자동·권장/① 섬/«관문길»/② 묘지) · 칩 %d · 그룹 %d · 내부 세로 스크롤 0' % (lay['chips'], lay['groups']),
       lay['zoneChips'] == ['자동·권장', '① 태초의 섬', '관문길', '② 잿빛 지하묘지'] and lay['chips'] >= 70 and lay['groups'] >= 17 and lay['overflowY'] == 0, lay)
    page.evaluate("window.__JIU3D__.cmdClose()")

    # 월드맵 · 주문서 회귀
    page.evaluate("window.__JIU3D__.debugOpenWorldMap()"); page.wait_for_timeout(250)
    page.evaluate("window.__JIU3D__.debugSelectWorldRegion(10)"); page.wait_for_timeout(350)
    wm = page.evaluate("window.__JIU3D__.debugWorldMapPins()")
    zp = wm['zonePanel']; p10 = [p for p in wm['pins'] if p['region'] == '10']
    page.evaluate("window.__JIU3D__.debugCloseWorldMap()")
    R['data']['worldmap'] = {'pin10': p10, 'zonePanel': zp}
    ok('F06 월드맵 관문길 회귀 — 핀 10 open · 구역 5개(서쪽 갈림길 Lv.10~11 … 성채 출구 길 Lv.14~15)',
       len(p10) == 1 and 'open' in p10[0]['cls'] and len(zp) == 5 and 'Lv.10~11' in zp[0]['text'] and 'Lv.14~15' in zp[4]['text'], R['data']['worldmap'])
    v = page.evaluate("window.__JIU3D__.v569()")
    sc = page.evaluate("window.__JIU3D__.debugGiveTeleScroll(1)")
    ok('F07 순간이동 주문서 가격 500 회귀 · 지급 동작', v['scrollPrice'] == 500 and sc is not None, {'price': v['scrollPrice'], 'give': sc})

    real_errs = [e for e in (v['errs'] or []) if 'WebGL 컨텍스트' not in e]
    ok('F08 최종 — 게임 오류 0 · pageerror 0 · 404 0 · 이모지 0 · 새 키 0',
       len(real_errs) == 0 and len(errs) == 0 and len(bad) == 0 and v['emojiBody'] == 0
       and set(v['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
       {'errs': v['errs'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': v['emojiBody'], 'keys': v['saveKeys']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_f.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('F RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
