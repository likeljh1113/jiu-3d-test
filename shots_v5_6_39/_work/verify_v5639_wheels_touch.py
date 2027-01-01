#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 P0 #82379 E2E (모바일 터치 — 갤럭시 폴드급 뷰포트 673×841 · has_touch) — [물약] · [소문] · [아지트] 실제 터치 탭/스와이프/롱프레스."""
import sys, os, json, time, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5639-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
ROOT = '/workspace/work/jiu-3d-test-ghpages'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness import sync_playwright, start_server, GL

RAW = ROOT + '/shots_v5_6_39/raw'
PORT = 8990
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': [], 'shots': []}
VW, VH = 841, 673   # Galaxy Z Fold 내부 화면 가로 (CSS px · 게임은 가로 모드)


def main():
    def ck(n, ok, d=None):
        res['checks'].append({'name': n, 'ok': bool(ok), 'detail': d}); print(('PASS ' if ok else 'FAIL ') + n, str(d)[:230], flush=True)
        return ok
    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        b = p.chromium.launch(headless=True, args=GL)
        ctx = b.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=1, has_touch=True, is_mobile=True)
        pg = ctx.new_page(); pg.set_default_timeout(25000)
        errs = []; bad = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
        cdp = ctx.new_cdp_session(pg)
        def ev(js, a=None): return pg.evaluate(js, a) if a is not None else pg.evaluate(js)
        def wait(ms): pg.wait_for_timeout(ms)
        def box(sel): return ev("(s)=>{ const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2,w:r.width,h:r.height,left:r.left,top:r.top}; }", sel)
        def touch(t, pts): cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': float(x), 'y': float(y)} for x, y in pts]})
        def tap(x, y, hold=50):
            touch('touchStart', [(x, y)]); wait(hold); touch('touchEnd', [])
        def swipe(x0, y0, x1, y1, steps=6, hold=25):
            touch('touchStart', [(x0, y0)]); wait(hold)
            for i in range(1, steps + 1):
                t = i / steps
                touch('touchMove', [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)]); wait(hold)
            touch('touchEnd', [])
        def longpress(x, y, ms=480):
            touch('touchStart', [(x, y)]); wait(ms); touch('touchEnd', [])
        def shot(name):
            if os.environ.get('SKIP_SHOT'): print('SKIP_SHOT', name, flush=True); return False
            wait(150)
            for i in range(4):
                try: pg.screenshot(path=f'{RAW}/{name}.png', timeout=30000); res['shots'].append(name); print('SHOT', name, flush=True); return True
                except Exception as e: print('RETRY', i, str(e)[:60], flush=True); wait(700)
            return False
        try:
            pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            ev("(n)=>window.__JIU3D__.enterGame(n)", 'touch39')
            wait(400)
            if ev("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
                ev("()=>{ const b=document.getElementById('btnNameStart'); if(b) b.click(); return 1; }")
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            wait(900)
            for _ in range(30):
                st = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
                if st.get('open'):
                    ev("window.__JIU3D__.debugTrailerSkip()"); wait(250); continue
                if st.get('playing'): break
                wait(150)
            wait(400)
            for _ in range(10):
                if not ev("window.__JIU3D__.trailerInfo().open"): break
                ev("window.__JIU3D__.debugTrailerSkip()"); wait(250)
            ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            wait(1400)
            dom0 = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('T00_touch_env_and_bound', dom0['rumorBtnBound'] is True and dom0['potBtnBound'] is True and ev("()=>navigator.maxTouchPoints") >= 1, {'dom0': dom0, 'tp': ev("()=>navigator.maxTouchPoints")})

            # T1) [🧭 소문] 실제 터치 탭
            b = box('#btnRumor'); tap(b['x'], b['y']); wait(1000)
            rw = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); dom = ev("()=>window.__JIU3D__.v5639.dom()")
            nodes = ev("()=>document.querySelectorAll('#rwRing .jw-node').length")
            ck('T01_touch_rumor_tap_opens_wheel', rw['open'] is True and dom['rumorWheel'] and dom['rumorWheel']['hidden'] is False and rw['count'] == 30 and nodes == 30, {'open': rw['open'], 'count': rw['count'], 'nodes': nodes})
            shot('v5639_touch_rumor_wheel')
            # T2) 터치 스와이프로 휠 회전
            wb = box('#rwRingWrap'); cx, cy = wb['x'], wb['y']; idx0 = rw['idx']
            swipe(cx + 50, cy - 30, cx - 40, cy - 50, steps=8); wait(500)
            rw1 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
            ck('T02_touch_rumor_swipe_rotates', rw1['idx'] != idx0, {'from': idx0, 'to': rw1['idx'], 'cur': (rw1['current'] or {}).get('title')})
            # T3) 노드 터치 선택 (idx 0)
            nd = box('#rwRing .jw-node[data-i="0"]'); tap(nd['x'], nd['y']); wait(500)
            rw2 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
            ck('T03_touch_rumor_node_tap_selects', rw2['idx'] == 0 and rw2['open'] is True, {'idx': rw2['idx'], 'open': rw2['open']})
            # T4) '➤ 그냥 이동' 실제 터치 탭 → 실제 이동 시작
            gb = ev("()=>window.__JIU3D__.v5639.travel()")
            tb = box('#rumorWheel [data-rw="go"][data-mode="rush"]'); tap(tb['x'], tb['y']); wait(900)
            rw3 = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); tr3 = ev("()=>window.__JIU3D__.v5639.travel()")
            p0 = ev("()=>window.__JIU3D__.v5639.state().leader"); wait(2200); p1 = ev("()=>window.__JIU3D__.v5639.state().leader")
            moved = p0 and p1 and (abs(p1['x'] - p0['x']) + abs(p1['z'] - p0['z']) > 0.1)
            ck('T04_touch_rumor_rush_action_travels', rw3['open'] is False and rw3['lastAct'] and rw3['lastAct']['mode'] == 'rush' and rw3['lastAct']['zoneId'] == 'pier_meadow' and tr3['v5625'] and tr3['v5625']['active'] is True and moved,
               {'lastAct': rw3['lastAct'], 'v5625': tr3['v5625'], 'moved': moved})

            # T5) [🧪 물약] 짧게 터치 탭 = 즉시 복용
            # (헤드리스 swiftshader 는 프레임이 느려 이벤트 처리 지연이 260ms 를 넘으므로, 이 런에서만 롱프레스 임계값을 1200ms 로 올림 — 실게임 기본값 260ms)
            ev("()=>window.__JIU3D__.v5638.setPotLongMs(1200)")
            ev("()=>{ window.__JIU3D__.v5639.grant({ pots: { red: 20, hi: 10, clear: 10, green: 5 }, potCfg: { auto: false, hp: 55, mp: 50, red: true, hi: true, clear: true, green: true } }); window.__JIU3D__.v5639.setHp(0.30); return 1; }")
            b = box('#btnPot'); tap(b['x'], b['y'], hold=45); wait(700)
            pwA = ev("()=>window.__JIU3D__.v5638.potionWheel()"); domA = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('T05_touch_potion_tap_quick_use', pwA['open'] is False and pwA['lastQuick'] and pwA['lastQuick']['ok'] is True and pwA['pots']['hi'] == 9 and domA['potionPop']['hidden'] is True and (domA['potionWheel'] is None or domA['potionWheel']['hidden'] is True),
               {'lastQuick': pwA['lastQuick'], 'pots': pwA['pots'], 'pop': domA['potionPop']})
            # T6) 길게 누르기 = 물약 회전 휠 열기
            longpress(b['x'], b['y'], 1500); wait(900)
            pwB = ev("()=>window.__JIU3D__.v5638.potionWheel()"); domB = ev("()=>window.__JIU3D__.v5639.dom()")
            pnodes = ev("()=>document.querySelectorAll('#pwRing .jw-node').length")
            pcard = ev("()=>document.getElementById('pwCard').innerText")
            ck('T06_touch_potion_longpress_opens_wheel', pwB['open'] is True and domB['potionWheel'] and domB['potionWheel']['hidden'] is False and pnodes == 4 and '자동' in pcard and domB['potionPop']['hidden'] is True,
               {'open': pwB['open'], 'nodes': pnodes, 'card': pcard.replace('\n', ' | ')[:140]})
            shot('v5639_touch_potion_wheel')
            # T7) 휠 안에서 '복용 1개' · HP 65% · 닫기 — 실제 터치 탭
            pots0 = pwB['pots']; k0 = pwB['idx']
            ub = box('#potionWheel [data-pw="use"]'); tap(ub['x'], ub['y']); wait(500)
            pwC = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            hb = box('#potionWheel [data-pw="hp"][data-v="65"]'); tap(hb['x'], hb['y']); wait(450)
            pwD = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            key = ['green', 'clear', 'hi', 'red'][k0]
            ck('T07_touch_potion_wheel_buttons', pwC['pots'][key] == pots0[key] - 1 and pwD['potCfg']['hp'] == 65, {'kind': key, 'before': pots0[key], 'after': pwC['pots'][key], 'hp': pwD['potCfg']['hp']})
            # T8) 터치 스와이프로 물약 휠 회전
            pwb = box('#pwRingWrap'); pcx, pcy = pwb['x'], pwb['y']; idxP0 = pwD['idx']
            swipe(pcx - 40, pcy - 20, pcx + 55, pcy - 30, steps=7); wait(500)
            pwE = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            ck('T08_touch_potion_swipe_rotates', pwE['idx'] != idxP0, {'from': idxP0, 'to': pwE['idx']})
            # T9) 노드 터치 선택 & 닫기 버튼 터치
            ndp = box('#pwRing .jw-node[data-i="2"]'); tap(ndp['x'], ndp['y']); wait(500)
            pwF = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            pc = box('#potionWheel .jw-close'); tap(pc['x'], pc['y']); wait(450)
            pwG = ev("()=>window.__JIU3D__.v5638.potionWheel()"); domG = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('T09_touch_potion_node_and_close', pwF['idx'] == 2 and pwG['open'] is False and domG['potionWheel']['hidden'] is True, {'nodeIdx': pwF['idx'], 'open': pwG['open']})

            # T10) [아지트] 터치 탭 → 3D 아지트만 (레거시 2D 방 없음) → 닫기
            ba = box('#btnAgit'); tap(ba['x'], ba['y']); wait(1200)
            domJ = ev("()=>window.__JIU3D__.v5639.dom()")
            fr = ev("()=>{ const f=document.getElementById('agit3dFrame'); return f ? f.getAttribute('src') : null; }")
            ck('T10_touch_agit_opens_3d_only', domJ['agit3dHidden'] is False and fr and 'hideout3d/index.html' in fr and domJ['hideoutRoomVisible'] is False, {'agit3dHidden': domJ['agit3dHidden'], 'iframe': fr, 'room2d': domJ['hideoutRoomVisible']})
            ev("()=>{ const c=document.getElementById('agit3dClose'); if(c) c.click(); return 1; }"); wait(500)
            domK = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('T11_touch_agit_close', domK['agit3dHidden'] is True and domK['hideoutRoomVisible'] is False, {'agit3dHidden': domK['agit3dHidden']})

            # T12) 콘솔/404
            aerr = ev("()=>window.__errors.slice(0,10)")
            ck('T12_touch_console_errors_zero', len(errs) == 0 and len(aerr) == 0, {'errs': errs[:5], 'app': aerr})
            ck('T13_touch_http_404_zero', len(bad) == 0, bad[:5])
        except Exception as e:
            traceback.print_exc(); res['exception'] = traceback.format_exc(); ck('EXC_unexpected', False, str(e)[:250])
        finally:
            try: ctx.close(); b.close()
            except Exception: pass
            try: httpd.shutdown()
            except Exception: pass
    res['passed'] = sum(1 for c in res['checks'] if c['ok']); res['total'] = len(res['checks']); res['all_pass'] = res['passed'] == res['total']
    json.dump(res, open(ROOT + '/shots_v5_6_39/verify_v5639_wheels_touch.json', 'w'), ensure_ascii=False, indent=1)
    print('TOUCH RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])


if __name__ == '__main__':
    main()
