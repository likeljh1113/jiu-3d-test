#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 LIVE B — 실서비스 페이지: [던전] 거미굴 탭·B1 준보스·B1→B2 포탈·심연의 어미거미 Lv.35·체류·나가기·루멘 회귀."""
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
        pg.wait_for_timeout(150)
        for i in range(4):
            try: pg.screenshot(path=f'{RAW}/{name}.png', timeout=30000); res['shots'].append(name); print('SHOT', name, flush=True); return True
            except Exception as e: print('RETRY', i, str(e)[:60], flush=True); pg.wait_for_timeout(800)
        return False
    def hide():
        ev("()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; } catch(e){} return 1; }")
    try:
        live_boot(pg)
        v = ev("()=>window.__JIU3D__.v5639.version()")
        ck('LB01_live_version_build', v['build'] == 'v5.6.39' and v['errors'] == 0, {'build': v['build']})
        ev("()=>{ for(let i=0;i<40;i++){ const d=window.__JIU3D__.v5632.dungeon(); if(d.leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return 1; }")
        pg.wait_for_timeout(300)
        ev("()=>window.__JIU3D__.v5639.openDungeon('lumen')"); pg.wait_for_timeout(600)
        sh0 = ev("()=>window.__JIU3D__.v5639.dungeonSheet()")
        tabs = {t['kind']: t for t in sh0['tabs']}
        ck('LB02_live_dungeon_3tabs', len(sh0['tabs']) == 3 and '거미굴' in tabs['spider']['text'] and 'B1 준보스' in tabs['spider']['text'] and len(sh0['cards']) == 5, {'tabs': [t['kind'] for t in sh0['tabs']]})
        pg.mouse.click(*[box('.v5633-dtab[data-kind="spider"]')[k] for k in ('x', 'y')]); pg.wait_for_timeout(600)
        sh1 = ev("()=>window.__JIU3D__.v5639.dungeonSheet()")
        ck('LB03_live_spider_tab_cards', sh1['tab'] == 'spider' and [c['floor'] for c in sh1['cards']] == ['spider_b1', 'spider_b2'] and all(b2['kind'] == 'spider' and b2['disabled'] is False for b2 in sh1['enterBtns']), {'cards': [c['floor'] for c in sh1['cards']]})
        eb = box('[data-act="dungeon-enter"][data-kind="spider"][data-floor="1"]'); pg.mouse.click(eb['x'], eb['y'])
        until("()=>window.__JIU3D__.state.map==='spider_b1'", 60, 250)
        until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b1' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }", 90, 250)
        pg.wait_for_timeout(1500)
        s1 = ev("()=>window.__JIU3D__.v5639.state()"); dk = ev("()=>window.__JIU3D__.v5639.dungeonKind()")
        ck('LB04_live_spider_b1_enter_click', s1['map'] == 'spider_b1' and s1['zone'] == 'spider_b1' and dk['inSpider'] is True and abs(s1['leader']['uv'][0] - 0.1399) < 0.02 and s1['navReady'] is True, {'leader': s1['leader'], 'kind': dk})
        ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
        until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss) && st.enemies.length>=6; }", 100, 250)
        s2 = ev("()=>window.__JIU3D__.v5639.state()")
        v1 = sorted(set(e['variant'] for e in s2['enemies'])); b1 = [e for e in s2['enemies'] if e['contBoss']]
        zc1 = (s2['spawner'].get('zoneCount') or {}).get('spider_b1', {})
        ck('LB05_live_spider_b1_spawns_subboss', set(v1).issubset({'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker'}) and len(v1) >= 2 and zc1.get('camps', 0) >= 5 and len(b1) == 1 and b1[0]['variant'] == 'cocoon_stalker', {'variants': v1, 'camps': zc1.get('camps'), 'boss': b1[:1]})
        # B1 준보스 화면 컷 (가시권)
        ev("()=>{ window.__JIU3D__.state.noSpawn=true; return 1; }")
        ev("()=>window.__JIU3D__.v5639.teleportUV(0.6250, 0.4740)"); pg.wait_for_timeout(1000)
        ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
        ok1 = until("()=>{ const v=window.__JIU3D__.v5639; const st=v.state(); const sc=v.enemyScreen().filter(e=>e.contBoss); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && sc.length>0 && sc[0].scr && sc[0].scr[0]>150 && sc[0].scr[0]<1290 && sc[0].scr[1]>80 && sc[0].scr[1]<700; }", 100, 250)
        pg.wait_for_timeout(500); hide()
        ck('LB06_live_spider_b1_boss_onscreen', ok1, None)
        shot('live_spider_b1_boss')
        ev("()=>{ window.__JIU3D__.state.noSpawn=true; return 1; }")
        # B1 → B2 포탈 실이동
        ev("()=>window.__JIU3D__.v5639.portalGo(0.89658, 0.19577)")
        mv = until("()=>window.__JIU3D__.state.map==='spider_b2'", 40, 250)
        until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b2' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }", 90, 250)
        pg.wait_for_timeout(1400)
        s3 = ev("()=>window.__JIU3D__.v5639.state()")
        ck('LB07_live_b1_to_b2_portal', mv and s3['lastPortal'] and s3['lastPortal']['id'] == 'to_spider_b2' and abs(s3['leader']['uv'][0] - 0.2321) < 0.02 and s3['portalArmed'] is False and s3['navReady'] is True, {'leader': s3['leader'], 'armed': s3['portalArmed']})
        ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
        until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss) && st.enemies.length>=5; }", 100, 250)
        s4 = ev("()=>window.__JIU3D__.v5639.state()")
        b2 = [e for e in s4['enemies'] if e['contBoss']]
        ck('LB08_live_spider_b2_boss_lv35', len(b2) == 1 and b2[0]['variant'] == 'abyssal_broodmother_boss' and b2[0]['lv'] == 35 and b2[0]['boss'] is True, {'boss': b2[:1]})
        # B2 어미거미 화면 컷
        ev("()=>{ window.__JIU3D__.state.noSpawn=true; return 1; }")
        ev("()=>window.__JIU3D__.v5639.teleportUV(0.4720, 0.5029)"); pg.wait_for_timeout(1000)
        ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
        ok2 = until("()=>{ const v=window.__JIU3D__.v5639; const st=v.state(); const sc=v.enemyScreen().filter(e=>e.contBoss); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && sc.length>0 && sc[0].scr && sc[0].scr[0]>150 && sc[0].scr[0]<1290 && sc[0].scr[1]>80 && sc[0].scr[1]<700; }", 100, 250)
        pg.wait_for_timeout(500); hide()
        ck('LB09_live_spider_b2_boss_onscreen', ok2, None)
        shot('live_spider_b2_boss')
        # 던전 체류(자동 이동 미납치)
        ev("()=>{ window.__JIU3D__.setAuto(true); return 1; }"); pg.wait_for_timeout(2500); ev("()=>{ window.__JIU3D__.setAuto(false); return 1; }")
        ck('LB10_live_dungeon_stay', ev("()=>window.__JIU3D__.state.map") == 'spider_b2' and ev("()=>window.__JIU3D__.v5639.inDungeon()") is True, {'map': ev("()=>window.__JIU3D__.state.map")})
        # 나가기 → 입장 전 맵(태초의 섬)
        lr = ev("()=>window.__JIU3D__.v5639.leave()")
        until("()=>{const A=window.__JIU3D__; return A.state.map!=='spider_b2' && !A.state.fadeActive; }", 60, 250)
        pg.wait_for_timeout(600)
        ck('LB11_live_leave_returns', bool(lr and lr.get('ok')) and ev("()=>window.__JIU3D__.state.map") == 'island' and ev("()=>window.__JIU3D__.v5639.inDungeon()") is False, {'leave': lr, 'map': ev("()=>window.__JIU3D__.state.map")})
        # 루멘 던전 회귀 (입장·타이머 감소·나가기)
        rl = ev("()=>window.__JIU3D__.v5639.enter(1, 'lumen')")
        okL = until("()=>{const A=window.__JIU3D__; return A.state.map==='lumen_f1' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }", 90, 250)
        pg.wait_for_timeout(1200)
        t1 = ev("()=>window.__JIU3D__.v5632.dungeon().leftSec"); pg.wait_for_timeout(3000); t2 = ev("()=>window.__JIU3D__.v5632.dungeon().leftSec")
        ck('LB12_live_lumen_regression', okL and rl.get('ok') is True and t1 - t2 >= 1, {'enter': rl, 't1': t1, 't2': t2})
        ev("()=>window.__JIU3D__.v5639.leave()")
        until("()=>{const A=window.__JIU3D__; return A.state.map==='island' && !A.state.fadeActive; }", 60, 250)
        errs2 = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e]; aerr = ev("()=>window.__errors.slice(0,8)")
        ck('LB13_live_console_errors_zero', len(errs2) == 0 and len(aerr) == 0, {'errs': errs2[:4], 'app': aerr})
        ck('LB14_live_http_404_zero', len(bad) == 0, bad[:4])
    except Exception as e:
        traceback.print_exc(); res['exception'] = traceback.format_exc(); ck('EXC_unexpected', False, str(e)[:200])
    finally:
        try: ctx.close(); b.close()
        except Exception: pass
res['passed'] = sum(1 for c in res['checks'] if c['ok']); res['total'] = len(res['checks']); res['all_pass'] = res['passed'] == res['total']
json.dump(res, open(ROOT + '/shots_v5_6_39/live_v5639_b_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEB', res['passed'], '/', res['total'], 'ALL', res['all_pass'])
