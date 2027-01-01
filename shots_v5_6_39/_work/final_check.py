#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 최종 빌드 회귀 스팟체크 (최종 index.html 기준): 버전·마스크 ver·대교 11×11·거미굴 B1/B2 입장·문/포탈·콘솔 0·404 0."""
import sys, os, json, time, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5639-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
ROOT = '/workspace/work/jiu-3d-test-ghpages'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness import sync_playwright, start_server, Session
PORT = 8970; res = {'checks': []}
with sync_playwright() as p:
    httpd = start_server(PORT, ROOT)
    s = Session(p, port=PORT, viewport=(1440, 810))
    pg = s.pg; ev = pg.evaluate
    def ck(n, ok, d=None):
        res['checks'].append({'name': n, 'ok': bool(ok), 'detail': d}); print(('PASS ' if ok else 'FAIL ') + n, str(d)[:200], flush=True)
    def until(js, n=70, ms=250):
        for _ in range(n):
            pg.wait_for_timeout(ms)
            try:
                if ev(js): return True
            except Exception: pass
        return False
    try:
        s.boot('final39')
        ev("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1; }")
        pg.wait_for_timeout(900)
        v = ev("()=>window.__JIU3D__.v5639.version()")
        ck('F01_version', v['build'] == 'v5.6.39' and 'v5.6.39' in (v['badge'] or '') and v['errors'] == 0 and v['maskVer']['bridge'] == '5639' and v['maskVer']['spider_b1'] == '5639' and v['maskVer']['spider_b2'] == '5639' and v['mapDims']['bridge']['tiles'] == 121, v)
        br = ev("()=>window.__JIU3D__.v5639.bridge()")
        ck('F02_bridge_cfg', br['dims']['cols'] == 11 and br['mask']['w'] == 4224 and br['mask']['h'] == 2376 and br['navDS'] == 12 and br['mapDef']['tiles'] == 121 and br['cont']['spawn'] == [0.03, 0.86239] and [z['id'] for z in br['cont']['zones']] == ['br_west', 'br_midwest', 'br_plaza', 'br_mideast', 'br_east'], {'tiles': br['mapDef']['tiles'], 'zones': [z['id'] for z in br['cont']['zones']]})
        ev("()=>{ window.__JIU3D__.switchMap('bridge'); return 1; }")
        until("()=>{const A=window.__JIU3D__; return A.state.map==='bridge' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }")
        pg.wait_for_timeout(1200)
        b = ev("()=>window.__JIU3D__.v5639.state()")
        ck('F03_bridge_loaded', b['maskInfo']['walkFrac'] > 0.19 and b['navReady'] and b['zone'] == 'br_west' and abs(b['leader']['uv'][0] - 0.03) < 0.02, {'zone': b['zone'], 'leader': b['leader'], 'walkFrac': b['maskInfo']['walkFrac']})
        ev("()=>{ for(let i=0;i<40;i++){ const d=window.__JIU3D__.v5632.dungeon(); if(d.leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return 1; }")
        pg.wait_for_timeout(300)
        ev("()=>window.__JIU3D__.v5639.openDungeon('spider')"); pg.wait_for_timeout(600)
        sh = ev("()=>window.__JIU3D__.v5639.dungeonSheet()")
        ck('F04_dungeon_3tabs_spider', len(sh['tabs']) == 3 and sh['tab'] == 'spider' and [c['floor'] for c in sh['cards']] == ['spider_b1', 'spider_b2'], {'tabs': [t['kind'] for t in sh['tabs']], 'cards': [c['floor'] for c in sh['cards']]})
        eb = ev("()=>{const b=document.querySelector('[data-act=\"dungeon-enter\"][data-kind=\"spider\"][data-floor=\"1\"]'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2,disabled:!!b.disabled}; }")
        pg.mouse.click(eb['x'], eb['y'])
        until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b1' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }")
        pg.wait_for_timeout(1500)
        s1 = ev("()=>window.__JIU3D__.v5639.state()")
        ck('F05_spider_b1_enter', s1['map'] == 'spider_b1' and s1['zone'] == 'spider_b1' and s1['navReady'] and abs(s1['leader']['uv'][0] - 0.1399) < 0.02 and ev("()=>window.__JIU3D__.v5639.inDungeon()") is True, {'leader': s1['leader'], 'zone': s1['zone']})
        ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
        until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss); }", 90, 250)
        s2 = ev("()=>window.__JIU3D__.v5639.state()")
        ck('F06_spider_b1_subboss', any(e['contBoss'] and e['variant'] == 'cocoon_stalker' for e in s2['enemies']) and s2['spawner']['map'] == 'spider_b1', {'boss': [e for e in s2['enemies'] if e['contBoss']][:1]})
        ev("()=>{ window.__JIU3D__.state.noSpawn=true; return 1; }")
        ev("()=>window.__JIU3D__.v5639.teleportUV(0.89658, 0.19577)")
        until("()=>window.__JIU3D__.state.map==='spider_b2' && !window.__JIU3D__.state.fadeActive && window.__JIU3D__.v5639.state().maskState==='loaded'", 80, 250)
        pg.wait_for_timeout(1300)
        s3 = ev("()=>window.__JIU3D__.v5639.state()")
        ck('F07_spider_b2_portal_arrive', s3['map'] == 'spider_b2' and abs(s3['leader']['uv'][0] - 0.2321) < 0.02 and s3['portalArmed'] is False and s3['navReady'], {'leader': s3['leader'], 'armed': s3['portalArmed']})
        ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
        until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss); }", 90, 250)
        s4 = ev("()=>window.__JIU3D__.v5639.state()")
        b2 = [e for e in s4['enemies'] if e['contBoss']]
        ck('F08_spider_b2_boss_lv35', len(b2) == 1 and b2[0]['variant'] == 'abyssal_broodmother_boss' and b2[0]['lv'] == 35 and b2[0]['boss'] is True, b2[:1])
        ev("()=>{ window.__JIU3D__.setAuto(true); return 1; }"); pg.wait_for_timeout(2500); ev("()=>{ window.__JIU3D__.setAuto(false); return 1; }")
        ck('F09_dungeon_stay', ev("()=>window.__JIU3D__.state.map") == 'spider_b2', ev("()=>window.__JIU3D__.state.map"))
        lr = ev("()=>window.__JIU3D__.v5639.leave()")
        until("()=>window.__JIU3D__.v5639.state().map==='bridge' && !window.__JIU3D__.state.fadeActive", 50, 250)
        pg.wait_for_timeout(500)
        ck('F10_leave_returns_to_bridge', bool(lr and lr.get('ok')) and ev("()=>window.__JIU3D__.state.map") == 'bridge' and ev("()=>window.__JIU3D__.v5639.inDungeon()") is False, {'leave': lr})
        errs = [e for e in s.errs if 'WebGL' not in e and 'GPU stall' not in e]; bad = list(s.bad); aerr = ev("()=>window.__errors.slice(0,8)")
        ck('F11_console_errors_zero', len(errs) == 0 and len(aerr) == 0, {'errs': errs[:4], 'app': aerr})
        ck('F12_http_404_zero', len(bad) == 0, bad[:4])
    except Exception as e:
        traceback.print_exc(); ck('EXC_unexpected', False, str(e)[:200])
    finally:
        try: s.close()
        except Exception: pass
        try: httpd.shutdown()
        except Exception: pass
res['passed'] = sum(1 for c in res['checks'] if c['ok']); res['total'] = len(res['checks']); res['all_pass'] = res['passed'] == res['total']
json.dump(res, open(ROOT + '/shots_v5_6_39/final_check_v5639.json', 'w'), ensure_ascii=False, indent=1)
print('FINAL', res['passed'], '/', res['total'])
