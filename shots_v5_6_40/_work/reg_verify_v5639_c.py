#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 LOCAL 검증 C — 콘솔 오류 0 · 404 0 재확인 + 기존 섬 회귀 스크린샷."""
import sys, os, json, time, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5639-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness5640 import sync_playwright, start_server, Session
raw = ROOT + '/shots_v5_6_39/raw'
checks = []
def ck(n, ok, d=None):
    checks.append({'name': n, 'ok': bool(ok), 'detail': d}); print(('PASS ' if ok else 'FAIL ') + n, str(d)[:200], flush=True)

with sync_playwright() as p:
    httpd = start_server(8985, ROOT)
    s = Session(p, port=8985, viewport=(1440, 810))
    pg = s.pg
    try:
        s.boot('verify39c')
        pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1; }")
        pg.wait_for_timeout(800)
        def until(js, n=60, ms=250):
            for _ in range(n):
                pg.wait_for_timeout(ms)
                try:
                    if pg.evaluate(js): return True
                except Exception: pass
            return False
        pg.evaluate("()=>{ window.__JIU3D__.switchMap('island'); return 1; }")
        until("()=>{const A=window.__JIU3D__; return A.state.map==='island' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }")
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; } catch(e){} return 1; }")
        pg.screenshot(path=raw + '/v5639_island_regression.png', timeout=30000)
        print('SHOT v5639_island_regression', flush=True)
        pg.evaluate("()=>{ window.__JIU3D__.switchMap('bridge'); return 1; }")
        until("()=>{const A=window.__JIU3D__; return A.state.map==='bridge' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }")
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ for(let i=0;i<40;i++){ const d=window.__JIU3D__.v5632.dungeon(); if(d.leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return 1; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>{ window.__JIU3D__.v5639.enter(1, 'spider'); return 1; }")
        until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b1' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }")
        pg.wait_for_timeout(2000)
        pg.evaluate("()=>window.__JIU3D__.v5639.portalGo(0.89658, 0.19577)")
        until("()=>window.__JIU3D__.state.map==='spider_b2' && !window.__JIU3D__.state.fadeActive && window.__JIU3D__.v5639.state().maskState==='loaded'")
        pg.wait_for_timeout(2000)
        st = pg.evaluate("()=>window.__JIU3D__.v5639.state().map")
        errs = [e for e in s.errs if 'WebGL' not in e and 'GPU stall' not in e]
        bad = list(s.bad)
        aerr = pg.evaluate("()=>window.__errors.slice(0,10)")
        ck('V45_console_errors_zero', len(errs) == 0 and len(aerr) == 0, {'errs': errs[:6], 'app': aerr})
        ck('V46_http_404_zero', len(bad) == 0, bad[:6])
        ck('V47_full_route_no_crash', st == 'spider_b2', {'map': st})
    except Exception as e:
        traceback.print_exc(); ck('EXC_unexpected', False, str(e)[:200])
    finally:
        try: s.close()
        except Exception: pass
        try: httpd.shutdown()
        except Exception: pass
json.dump({'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': checks, 'passed': sum(1 for c in checks if c['ok']), 'total': len(checks), 'all_pass': all(c['ok'] for c in checks), 'shots': ['raw/v5639_island_regression.png']}, open(ROOT + '/shots_v5_6_39/verify_v5639_c.json', 'w'), ensure_ascii=False, indent=1)
print('RESULT', sum(1 for c in checks if c['ok']), '/', len(checks))
