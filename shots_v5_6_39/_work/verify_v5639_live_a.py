#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 LIVE A — 실서비스 페이지: 버전·3대 휠 실제 클릭/롱프레스·끝없는 대교 11×11 로드·타일·X-ray·보스."""
import sys, os, json, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from live_common import *
os.makedirs(RAW, exist_ok=True)
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': [], 'shots': []}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1440, 'height': 810}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(60000)
    errs, bad = [], []
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    ev = pg.evaluate
    def ck(n, ok, d=None):
        res['checks'].append({'name': n, 'ok': bool(ok), 'detail': d}); print(('PASS ' if ok else 'FAIL ') + n, str(d)[:220], flush=True)
    def box(sel): return ev("(s)=>{ const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2}; }", sel)
    def until(js, n=90, ms=250):
        for _ in range(n):
            pg.wait_for_timeout(ms)
            try:
                if ev(js): return True
            except Exception: pass
        return False
    def shot(name):
        pg.wait_for_timeout(200)
        for i in range(4):
            try: pg.screenshot(path=f'{RAW}/{name}.png', timeout=30000); res['shots'].append(name); print('SHOT', name, flush=True); return True
            except Exception as e: print('RETRY', i, str(e)[:60], flush=True); pg.wait_for_timeout(800)
        return False
    try:
        live_boot(pg)
        v = ev("()=>window.__JIU3D__.v5639.version()")
        ck('LA01_live_version', v['build'] == 'v5.6.39' and 'v5.6.39' in (v['badge'] or '') and v['errors'] == 0 and v['maskVer']['bridge'] == '5639' and v['maskVer']['spider_b1'] == '5639' and v['maskVer']['spider_b2'] == '5639' and v['mapDims']['bridge']['tiles'] == 121, {'build': v['build'], 'badge': v['badge'], 'errors': v['errors']})
        br = ev("()=>window.__JIU3D__.v5639.bridge()")
        ck('LA02_live_bridge_cfg', br['dims']['cols'] == 11 and br['mask']['w'] == 4224 and br['mask']['h'] == 2376 and br['navDS'] == 12 and br['mapDef']['tiles'] == 121, {'tiles': br['mapDef']['tiles'], 'mask': br['mask']})
        # 소문 휠: 실제 클릭
        bR = box('#btnRumor'); pg.mouse.click(bR['x'], bR['y']); until("()=>window.__JIU3D__.v5638.rumorWheel().count===30", 30, 250); pg.wait_for_timeout(400)
        rw = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); nodes = ev("()=>document.querySelectorAll('#rwRing .jw-node').length")
        ck('LA03_live_rumor_click_30nodes', rw['open'] is True and rw['count'] == 30 and nodes == 30, {'open': rw['open'], 'count': rw['count'], 'nodes': nodes})
        # drag rotate
        wb = box('#rwRingWrap'); idx0 = rw['idx']
        pg.mouse.move(wb['x'], wb['y']); pg.mouse.down(); pg.mouse.move(wb['x'] - 45, wb['y'] - 30, steps=4); pg.mouse.move(wb['x'] - 92, wb['y'] - 50, steps=4); pg.mouse.up(); pg.wait_for_timeout(500)
        rw1 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
        ck('LA04_live_rumor_drag', rw1['idx'] != idx0, {'from': idx0, 'to': rw1['idx']})
        # node click -> idx 0, then 그냥 이동 실행 (실제 클릭)
        nd = box('#rwRing .jw-node[data-i="0"]'); pg.mouse.click(nd['x'], nd['y']); pg.wait_for_timeout(450)
        rw2 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
        tb = box('#rumorWheel [data-rw="go"][data-mode="rush"]'); pg.mouse.click(tb['x'], tb['y']); pg.wait_for_timeout(800)
        rw3 = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); tr3 = ev("()=>window.__JIU3D__.v5639.travel()")
        ck('LA05_live_rumor_action_travels', rw2['idx'] == 0 and rw3['open'] is False and rw3['lastAct'] and rw3['lastAct']['mode'] == 'rush' and rw3['lastAct']['zoneId'] == 'pier_meadow' and tr3['v5625'] and tr3['v5625']['active'] is True, {'lastAct': rw3['lastAct'], 'v5625': tr3['v5625']})
        # 물약 휠: 롱프레스 (헤드리스 지연 보정 1200ms) + 설정 버튼 실제 클릭
        ev("()=>{ window.__JIU3D__.v5638.setPotLongMs(1200); window.__JIU3D__.v5639.grant({ pots: { red: 20, hi: 10, clear: 10, green: 5 }, potCfg: { auto: false, hp: 55, mp: 50 } }); window.__JIU3D__.v5639.setHp(0.30); return 1; }")
        bP = box('#btnPot'); pg.mouse.click(bP['x'], bP['y']); pg.wait_for_timeout(650)
        pwA = ev("()=>window.__JIU3D__.v5638.potionWheel()")
        ck('LA06_live_potion_short_tap', pwA['open'] is False and pwA['lastQuick'] and pwA['lastQuick']['ok'] is True and pwA['pots']['hi'] == 9, {'lastQuick': pwA['lastQuick'], 'pots': pwA['pots']})
        pg.mouse.move(bP['x'], bP['y']); pg.mouse.down(); pg.wait_for_timeout(1500); pg.mouse.up(); pg.wait_for_timeout(800)
        pwB = ev("()=>window.__JIU3D__.v5638.potionWheel()"); pnodes = ev("()=>document.querySelectorAll('#pwRing .jw-node').length")
        ck('LA07_live_potion_longpress_wheel', pwB['open'] is True and pnodes == 4, {'open': pwB['open'], 'nodes': pnodes})
        ub = box('#potionWheel [data-pw="use"]'); pots0 = pwB['pots']; pg.mouse.click(ub['x'], ub['y']); pg.wait_for_timeout(450)
        hb = box('#potionWheel [data-pw="hp"][data-v="65"]'); pg.mouse.click(hb['x'], hb['y']); pg.wait_for_timeout(450)
        pwC = ev("()=>window.__JIU3D__.v5638.potionWheel()")
        key = ['green', 'clear', 'hi', 'red'][pwB['idx']]
        ck('LA08_live_potion_wheel_buttons', pwC['pots'][key] == pots0[key] - 1 and pwC['potCfg']['hp'] == 65, {'kind': key, 'before': pots0[key], 'after': pwC['pots'][key], 'hp': pwC['potCfg']['hp']})
        shot('live_potion_wheel')
        cb = box('#potionWheel .jw-close'); pg.mouse.click(cb['x'], cb['y']); pg.wait_for_timeout(400)
        ck('LA09_live_potion_close', ev("()=>window.__JIU3D__.v5638.potionWheel().open") is False, None)
        # 대교 11×11 로드
        ev("()=>{ window.__JIU3D__.switchMap('bridge'); return 1; }")
        until("()=>{const A=window.__JIU3D__; return A.state.map==='bridge' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }", 100, 250)
        pg.wait_for_timeout(1600)
        s1 = ev("()=>window.__JIU3D__.v5639.state()"); ts = ev("()=>window.__JIU3D__.v5639.tileStream()"); envb = ev("()=>window.__JIU3D__.v5639.env()")
        ck('LA10_live_bridge_loaded', s1['zone'] == 'br_west' and abs(s1['leader']['uv'][0] - 0.03) < 0.02 and s1['maskInfo']['walkFrac'] > 0.19 and s1['navReady'] is True and ts['errors'] == 0 and envb.get('cur') == 'bridge' and envb.get('ready') is True,
           {'zone': s1['zone'], 'leader': s1['leader'], 'walkFrac': s1['maskInfo']['walkFrac'], 'tileErr': ts['errors'], 'env': envb.get('cur')})
        shot('live_bridge_west')
        # X-ray
        ev("()=>window.__JIU3D__.v5639.teleportUV(0.5, 0.31)"); pg.wait_for_timeout(1800)
        ox = ev("()=>window.__JIU3D__.v5639.occl()")
        ck('LA11_live_bridge_xray', ox['shade'] >= 0.5 and ox['leader'] > 0.5 and ox['xrayGate'] is True, {'shade': ox['shade'], 'leader': ox['leader']})
        # 보스 등장
        ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
        until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss); }", 100, 250)
        s2 = ev("()=>window.__JIU3D__.v5639.state()")
        lh = [e for e in s2['enemies'] if e['contBoss']]
        ck('LA12_live_bridge_boss', len(lh) == 1 and lh[0]['variant'] == 'lighthouse_keeper' and lh[0]['boss'] is True and (s2['spawner'].get('zoneCount') or {}).get('br_plaza', {}).get('camps', 0) == 4, {'boss': lh[:1], 'zoneCount': s2['spawner'].get('zoneCount')})
        errs2 = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e]; aerr = ev("()=>window.__errors.slice(0,8)")
        ck('LA13_live_console_errors_zero', len(errs2) == 0 and len(aerr) == 0, {'errs': errs2[:4], 'app': aerr})
        ck('LA14_live_http_404_zero', len(bad) == 0, bad[:4])
    except Exception as e:
        traceback.print_exc(); res['exception'] = traceback.format_exc(); ck('EXC_unexpected', False, str(e)[:200])
    finally:
        try: ctx.close(); b.close()
        except Exception: pass
res['passed'] = sum(1 for c in res['checks'] if c['ok']); res['total'] = len(res['checks']); res['all_pass'] = res['passed'] == res['total']
json.dump(res, open(ROOT + '/shots_v5_6_39/live_v5639_a_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEA', res['passed'], '/', res['total'], 'ALL', res['all_pass'])
