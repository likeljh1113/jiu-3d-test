#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.13 steering 단독 실측 (#64415 · #64418) — 동레벨(Lv.11) 세이렌 · 1.5 관문길 AUTO 32게임초+ 생존
   · 900×432 뷰포트 (SwiftShader 프레임 확보) · timeMul 4(검증 배속 상한)
   · 결과 → hunt_v5613_report.json (merge_hunt_into_report.py 가 verify_v5613_report.json 으로 병합)"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/jiu-3d-test-ghpages'; OUT = f'{ROOT}/shots_v5_6_13'; RAW = f'{OUT}/raw'
PORT = 8868
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}, 'meta': {'script': 'verify_v5613_hunt', 'at': time.strftime('%Y-%m-%d %H:%M:%S')}}
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)
errs = []; bad = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 900, 'height': 432}); pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-60:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    pg.evaluate("window.__JIU3D__.enterGame('v5613hunt')"); pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); return 1;})()")
    grow = pg.evaluate("""(()=>{const A=window.__JIU3D__; for(let i=0;i<60;i++){ const s=A.v5613.huntSnapshot(); if (s.leader && s.leader.lv>=11) break; A.debugGrantExp(3000,'karina'); } return A.v5613.huntSnapshot();})()""")
    R['data']['setup'] = grow
    ok('14_same_level_seiren_lv11', grow['leader'] and grow['leader']['lv'] == 11, grow['leader'])
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.v5610.setPots({red:30, hi:10, clear:10, green:5}); A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.setAuto(false); return 1;})()")
    pg.evaluate("window.__JIU3D__.switchMap('highway')")
    for _ in range(60):
        pg.wait_for_timeout(400)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'highway': break
    pg.wait_for_timeout(1200)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); A.debugTimeMul && A.debugTimeMul(4); A.v53TeleportUV(0.1786, 0.5979); A.state.ccAutoTryAt = Date.now() + 3600000; A.setAuto(true); return A.v5613.huntSnapshot();})()")
    snap0 = pg.evaluate("window.__JIU3D__.v5613.huntSnapshot()")
    t0 = time.time(); snaps = []; died = False; broke = False
    while time.time() - t0 < 165.0:
        pg.wait_for_timeout(400)
        sn = pg.evaluate("window.__JIU3D__.v5613.huntSnapshot()")
        snaps.append({'gt': sn['gameT'], 'hp': sn['leader']['hp'] if sn['leader'] else 0, 'hpMax': sn['leader']['hpMax'] if sn['leader'] else 0, 'alive': sn['leader']['alive'] if sn['leader'] else False, 'map': sn['map'], 'kills': sn['kills'], 'tr': sn['townReturns'], 'red': (sn['pots'] or {}).get('red'), 'en': sn['enemies']})
        if not sn['leader'] or not sn['leader']['alive'] or sn['townReturns'] != snap0['townReturns']: died = True; break
        if sn['map'] != 'highway': broke = True; break
        if sn['gameT'] - snap0['gameT'] >= 32.0: break
    final = pg.evaluate("window.__JIU3D__.v5613.huntSnapshot()")
    pg.evaluate("window.__JIU3D__.debugTimeMul && window.__JIU3D__.debugTimeMul(1)")
    pg.screenshot(path=f'{RAW}/v5613_autohunt_900x432.png')
    gameSec = final['gameT'] - snap0['gameT']; realSec = round(time.time() - t0, 1)
    minhp = min([s['hp'] for s in snaps] or [0]); maxhp = max([s['hpMax'] for s in snaps] or [1])
    kills = final['kills'] - snap0['kills']
    minPct = round(minhp / maxhp * 100, 1) if maxhp else 0
    R['data']['autohunt'] = {'snap0': snap0, 'final': final, 'realSec': realSec, 'gameSec': round(gameSec, 2), 'died': died, 'mapBroke': broke, 'minHp': minhp, 'maxHp': maxhp, 'minHpPct': minPct,
                             'kills': kills, 'redUsed': (snap0['pots'] or {}).get('red', 0) - (final['pots'] or {}).get('red', 0), 'samples': snaps[::4] + snaps[-3:], 'errors': errs[:6], 'bad': bad[:6]}
    ok('14_autohunt_highway_32_game_sec_survives', (not died) and (not broke) and gameSec >= 30.0 and final['leader']['alive'] and final['townReturns'] == snap0['townReturns'] and kills > 0 and final['auto'] is True,
       {'realSec': realSec, 'gameSec': round(gameSec, 2), 'lv': final['leader']['lv'], 'kills': kills, 'minHp': minhp, 'hpMax': maxhp, 'minHpPct': minPct, 'townReturns': final['townReturns'] - snap0['townReturns'], 'enemiesEnd': final['enemies']})
    ok('14_autohunt_comfort_margin', (not died) and minPct >= 50.0 and kills >= 3,
       {'minHpPct': minPct, 'kills': kills, 'redUsed': R['data']['autohunt']['redUsed'], 'redLeft': (final['pots'] or {}).get('red')})
    ok('14_hunt_no_page_errors', len(errs) == 0 and len(bad) == 0, {'errs': errs[:4], 'bad': bad[:4]})
    b.close()
json.dump(R, open(f'{OUT}/hunt_v5613_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fails = [k for k, v in R['checks'].items() if not v['ok']]
print('HUNT SUMMARY', json.dumps({'total': len(R['checks']), 'pass': len(R['checks']) - len(fails), 'fail': len(fails), 'failed': fails}, ensure_ascii=False))
sys.exit(1 if fails else 0)
