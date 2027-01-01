#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 LOCAL 검증 — 🌉 끝없는 대교 11×11 전면 교체 + 🕸 거미굴 B1·B2 6×6 던전 통합 + 기존 기능 회귀."""
import sys, os, json, time, traceback
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5639-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness5640 import sync_playwright, start_server, Session

OUT = ROOT + '/shots_v5_6_39'
RAW = OUT + '/raw'
PORT = 9001


def mask_info(path_w, path_s, pts):
    w = np.array(Image.open(path_w).convert('L')); s = np.array(Image.open(path_s).convert('L'))
    H, W = w.shape
    out = {}
    for k, (u, v) in pts.items():
        x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int(v * H)))
        out[k] = {'walk': int(w[y, x]), 'shade': round(float(s[y, x]) / 255.0, 3)}
    return out


def main():
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': [], 'shots': []}
    def ck(name, ok, detail=None):
        res['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
        print(('PASS ' if ok else 'FAIL ') + name, '' if detail is None else str(detail)[:260], flush=True)
        return ok

    # ── 정적 실측 (마스크·에셋) ──
    bmask = mask_info(ROOT + '/assets/maps/bridge_v1/walkable_mask.png', ROOT + '/assets/maps/bridge_v1/shade_occl_mask.png',
                      {'spawn': (0.03, 0.86239), 'to_island': (0.0, 0.86239), 'to_gateway': (1.0, 0.8424), 'lighthouse': (0.5, 0.565), 'xray_rail': (0.5, 0.31)})
    b1mask = mask_info(ROOT + '/assets/maps/spider_b1/walkable_mask.png', ROOT + '/assets/maps/spider_b1/shade_occl_mask.png',
                       {'spawn': (0.13988, 0.76984), 'portal': (0.89658, 0.19577), 'arena': (0.65476, 0.45767), 'xray': (0.5672, 0.5493)})
    b2mask = mask_info(ROOT + '/assets/maps/spider_b2/walkable_mask.png', ROOT + '/assets/maps/spider_b2/shade_occl_mask.png',
                       {'spawn': (0.23214, 0.80159), 'arena': (0.50, 0.48677), 'xray': (0.2567, 0.3909)})
    res['mask_facts'] = {'bridge': bmask, 'spider_b1': b1mask, 'spider_b2': b2mask}
    b_meta = json.load(open(ROOT + '/assets/maps/bridge_v1/mask_meta.json'))
    ck('S01_bridge_mask_meta', b_meta['mask_px'] == [4224, 2376] and b_meta['grid'] == {'cols': 11, 'rows': 11} and b_meta['world_px'] == [27104, 15246]
       and abs(b_meta['stats']['walk_fraction'] - 0.19827) < 1e-4 and b_meta['stats']['invariant_overlap_px'] == 0 and b_meta['stats']['braziers'] == 23,
       {'meta': {k: b_meta[k] for k in ['mask_px', 'grid', 'world_px', 'ver']}, 'stats': b_meta['stats']})
    ck('S02_bridge_points_walk_shade', bmask['spawn']['walk'] == 255 and bmask['spawn']['shade'] == 0 and bmask['to_island']['walk'] == 255 and bmask['to_gateway']['walk'] == 255
       and bmask['lighthouse']['walk'] == 255 and bmask['lighthouse']['shade'] == 0 and bmask['xray_rail']['shade'] >= 0.5, bmask)
    ck('S03_spider_points_walk_shade', b1mask['spawn'] == {'walk': 255, 'shade': 0} and b1mask['portal'] == {'walk': 255, 'shade': 0} and b1mask['arena'] == {'walk': 255, 'shade': 0}
       and b2mask['spawn'] == {'walk': 255, 'shade': 0} and b2mask['arena'] == {'walk': 255, 'shade': 0} and b1mask['xray']['shade'] >= 0.5 and b2mask['xray']['shade'] >= 0.5, {'b1': b1mask, 'b2': b2mask})
    tiles_b = len([f for f in os.listdir(ROOT + '/assets/maps/bridge_v1') if f.startswith('tile_r') and f.endswith('.webp')])
    tiles_1 = len([f for f in os.listdir(ROOT + '/assets/maps/spider_b1') if f.startswith('tile_r') and f.endswith('.webp')])
    tiles_2 = len([f for f in os.listdir(ROOT + '/assets/maps/spider_b2') if f.startswith('tile_r') and f.endswith('.webp')])
    ck('S04_asset_files', tiles_b == 121 and tiles_1 == 36 and tiles_2 == 36, {'bridge_tiles': tiles_b, 'b1_tiles': tiles_1, 'b2_tiles': tiles_2})
    mini = {k: Image.open(ROOT + f'/assets/maps/{k}/minimap.jpg').size for k in ['bridge_v1', 'spider_b1', 'spider_b2']}
    ck('S05_minimaps_16x9', all(abs(sz[0] / sz[1] - 27104 / 15246) < 0.02 for sz in mini.values()), mini)
    envm = {k: Image.open(ROOT + f'/assets/env_alive/{k}_env_v1.png').size for k in ['bridge', 'spider_b1', 'spider_b2']}
    ck('S06_env_masks', envm['bridge'][0] == 2048 and envm['bridge'][1] == 1152, envm)

    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        s = Session(p, port=PORT, viewport=(1440, 810))
        pg = s.pg
        try:
            s.boot('verify39b2')
            pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1; }")
            pg.wait_for_timeout(600)
            hide = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const b=document.getElementById('xrTravelHud'); if(b) b.style.opacity='0'; const x=document.getElementById('xrBanner'); if(x){x.hidden=true; x.innerHTML=''; x.classList.remove('on');} } catch(e){} return 1; }"
            def shot(name):
                pg.evaluate(hide); pg.wait_for_timeout(220)
                for _try in range(5):
                    try:
                        pg.screenshot(path=f'{RAW}/{name}.png', timeout=30000)
                        res['shots'].append(f'raw/{name}.png')
                        print('SHOT', name, flush=True)
                        return True
                    except Exception as _se:
                        print('SHOT_RETRY', name, _try, str(_se)[:80], flush=True)
                        pg.wait_for_timeout(900)
                return False
            def until(js, n=60, ms=250, arg=None):
                for _ in range(n):
                    pg.wait_for_timeout(ms)
                    try:
                        if (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)): return True
                    except Exception: pass
                return False
            def V():
                return pg.evaluate("()=>window.__JIU3D__.v5639.version()")

            lv = pg.evaluate("()=>{ for(let i=0;i<40;i++){ const d=window.__JIU3D__.v5632.dungeon(); if(d.leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return window.__JIU3D__.v5632.dungeon().leaderLv; }")
            res['leader_lv'] = lv
            pg.wait_for_timeout(400)
            pg.evaluate("()=>{ window.__JIU3D__.v5639.enter(1, 'spider'); return 1; }")
            until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b1' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 80, 300)
            pg.wait_for_timeout(1800)
            pg.wait_for_timeout(1200)
            # ── 07 B1 → B2 포탈 ──
            pg.evaluate("()=>window.__JIU3D__.v5639.portalGo(0.89658, 0.19577)")
            mv5 = until("()=>window.__JIU3D__.state.map==='spider_b2'", 40, 250)
            until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b2' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(2200)
            b2 = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            ck('V32_spider_b1_to_b2_portal', mv5 and b2['map'] == 'spider_b2' and b2['lastPortal'] and b2['lastPortal']['id'] == 'to_spider_b2' and b2['lastPortal']['target'] == 'spider_b2'
               and abs(b2['leader']['uv'][0] - 0.23214) < 0.02 and abs(b2['leader']['uv'][1] - 0.80159) < 0.02 and b2['portalArmed'] is False, {'leader': b2['leader'], 'lastPortal': b2['lastPortal'], 'armed': b2['portalArmed']})
            ck('V33_spider_b2_mask_nav', b2['maskState'] == 'loaded' and b2['maskInfo'] and b2['maskInfo']['map'] == 'spider_b2' and abs(b2['maskInfo']['walkFrac'] - 0.9623) < 0.01 and b2['navReady'] and b2['zone'] == 'spider_b2', {'mask': b2['maskInfo'], 'nav': b2['navReady'], 'zone': b2['zone']})
            ev2 = pg.evaluate("()=>window.__JIU3D__.v5639.env()")
            ck('V34_spider_b2_env', ev2.get('cur') == 'spider_b2' and ev2.get('ready') is True and ev2.get('map', {}).get('parts') == 94 and ev2.get('map', {}).get('pool', {}).get('area', 0) > 100, {'cur': ev2.get('cur'), 'ready': ev2.get('ready'), 'map': ev2.get('map')})
            shot('v5639_spider_b2_spawn')
            # B2 spawns + boss
            pg.evaluate("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
            until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss) && st.enemies.length>=3; }", 90, 250)
            s2 = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            v2 = sorted(set(e['variant'] for e in s2['enemies']))
            boss2 = [e for e in s2['enemies'] if e['contBoss']]
            ck('V35_spider_b2_spawns', s2['spawner']['map'] == 'spider_b2' and (s2['spawner'].get('zoneCount') or {}).get('spider_b2', {}).get('camps', 0) >= 4 and len(v2) >= 2
               and set(v2).issubset({'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss'}), {'spawner': s2['spawner'], 'variants': v2})
            ck('V36_spider_b2_boss_broodmother_lv35', len(boss2) == 1 and boss2[0]['variant'] == 'abyssal_broodmother_boss' and boss2[0]['boss'] is True and boss2[0]['lv'] == 35
               and abs(boss2[0]['x']) < 2.5, {'boss': boss2[:1], 'slots': s2['contBoss']})
            bd = pg.evaluate("()=>window.__JIU3D__.v5639.bossDefs()")
            bm = [x for x in bd['spider'] if x and x['kind'] == 'abyssal_broodmother_boss']
            ck('V37_boss_level_table', bool(bm) and bm[0]['formula'] is not None and bm[0]['formula'].get('lv') == 35 and bm[0]['formula'].get('base') == 30, bd)
            # B2 arena view — 적 동결 후 어미거미 아레나 구도
            pg.evaluate("()=>{ window.__JIU3D__.debugFreezeEnemies(true); return 1; }")
            pg.evaluate("()=>window.__JIU3D__.v5639.teleportUV(0.5, 0.565)"); pg.wait_for_timeout(900)
            shot('v5639_spider_b2_arena')
            pg.evaluate("()=>{ window.__JIU3D__.debugFreezeEnemies(false); window.__JIU3D__.state.noSpawn=true; return 1; }")
            # B2 X-ray
            pg.evaluate("()=>window.__JIU3D__.v5639.teleportUV(0.2567, 0.3909)"); pg.wait_for_timeout(1800)
            ox2 = pg.evaluate("()=>window.__JIU3D__.v5639.occl()")
            ck('V38_spider_b2_xray', ox2['map'] == 'spider_b2' and ox2['shade'] >= 0.45 and ox2['leader'] is not None and ox2['leader'] > 0.35 and ox2['xrayGate'] is True, ox2)
            shot('v5639_spider_b2_xray')

            # ── 08 던전 체류(자동 이동 납치 금지) + 나가기 ──
            pg.evaluate("()=>{ window.__JIU3D__.v5635 && 0; window.__JIU3D__.setAuto(true); return 1; }"); pg.wait_for_timeout(5000)
            s3 = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            pg.evaluate("()=>{ window.__JIU3D__.setAuto(false); return 1; }")
            ck('V39_dungeon_stay_no_autotravel', s3['map'] == 'spider_b2' and pg.evaluate("()=>window.__JIU3D__.v5639.inDungeon()") is True, {'map': s3['map'], 'auto': True})
            lvres = pg.evaluate("()=>window.__JIU3D__.v5639.leave()")
            until("()=>{const A=window.__JIU3D__; return A.state.map!=='spider_b2' && !A.state.fadeActive; }", 50, 300)
            pg.wait_for_timeout(800)
            s4 = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            ck('V40_dungeon_leave', bool(lvres and lvres.get('ok')) and s4['map'] == 'island' and pg.evaluate("()=>window.__JIU3D__.v5639.inDungeon()") is False, {'leave': lvres, 'after': s4['map']})

            # ── 09 기존 기능 회귀: 루멘 던전 입장/타이머/나가기 + 기존 맵 마스크 ──
            pg.evaluate("()=>{ const A=window.__JIU3D__; A.v5639.openDungeon('lumen'); return 1; }"); pg.wait_for_timeout(500)
            rl = pg.evaluate("()=>window.__JIU3D__.v5639.enter(1, 'lumen')")
            ok_l = until("()=>{const A=window.__JIU3D__; return A.state.map==='lumen_f1' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 80, 300)
            pg.wait_for_timeout(1500)
            ls1 = pg.evaluate("()=>{ const v=window.__JIU3D__.v5639; const st=v.state(); return { map: st.map, inD: v.inDungeon(), kind: v.dungeonKind(), t: window.__JIU3D__.v5632.dungeon().leftSec, label: window.__JIU3D__.v5636.dungeonLabel() }; }")
            pg.wait_for_timeout(3200)
            ls2 = pg.evaluate("()=>window.__JIU3D__.v5632.dungeon().leftSec")
            ck('V41_lumen_dungeon_regression', ok_l and rl.get('ok') is True and ls1['map'] == 'lumen_f1' and ls1['inD'] is True and ls1['t'] - ls2 > 1.5 and ls1['label']['inDungeon'] is True and ls1['label']['liveHidden'] is True,
               {'r': rl, 'ls1': ls1, 'left2': ls2})
            lr = pg.evaluate("()=>window.__JIU3D__.v5639.leave()")
            until("()=>window.__JIU3D__.v5639.state().map==='island' && !window.__JIU3D__.state.fadeActive", 50, 300)
            pg.wait_for_timeout(500)
            ck('V42_lumen_leave_regression', bool(lr and lr.get('ok')) and pg.evaluate("()=>window.__JIU3D__.state.map") == 'island', lr)
            # 기존 맵 마스크 ver 유지
            bad_m = []
            for mk, want in [('island', 5638), ('catacomb', 5638), ('fairy_forest', 5638), ('cherry_path', 5638)]:
                pg.evaluate("(m)=>{ window.__JIU3D__.switchMap(m); return 1; }", mk)
                until("(m)=>{const A=window.__JIU3D__; const s=A.v5639.state(); return A.state.map===m && s.maskState==='loaded' && !A.state.fadeActive; }", 70, 300, mk)
                st = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
                if not (st['maskState'] == 'loaded' and st['maskInfo'] and st['maskInfo']['map'] == mk and st['maskInfo']['w'] == (2464 if mk == 'catacomb' else 4224)):
                    bad_m.append((mk, st.get('maskInfo')))
            ck('V43_existing_maps_mask_regression', not bad_m, bad_m)
            pg.evaluate("()=>{ window.__JIU3D__.switchMap('island'); return 1; }")
            until("()=>window.__JIU3D__.state.map==='island' && !window.__JIU3D__.state.fadeActive", 50, 300)
            pg.wait_for_timeout(1400)
            shot('v5639_island_regression')
            # v5638 기능 API 잔존
            f8 = pg.evaluate("()=>{ const A=window.__JIU3D__; const d=A.v5638.dock(); const xb=A.v5638.xrBanner(); const st=A.v5638.stuck.stats(); const ld=A.v5638.loading(); return { dock: d.order, xr: xb.autoPopup, wrapped: xb.wrapped, stuck: st.rules, eager: (ld.eager||[]).length, deferred: ld.deferred ? ld.deferred.done : null, fb: A.v5638.agitFallback() }; }")
            ck('V44_v5638_features_intact', f8['dock'] == ['btnPot', 'btnAuto', 'btnRumor', 'btnAgit'] and f8['xr'] is False and f8['wrapped'] is True and f8['stuck']['slideAtSec'] == 0.4 and f8['stuck']['dirs'] == 16 and f8['eager'] <= 5 and (f8['deferred'] or 0) >= 5, f8)
            # 콘솔/404
            errs = [e for e in s.errs if 'WebGL' not in e and 'GPU stall' not in e]
            bad = list(s.bad)
            ck('V45_console_errors_zero', len(errs) == 0, errs[:6])
            ck('V46_http_404_zero', len(bad) == 0, bad[:6])
        except Exception as e:
            traceback.print_exc()
            res['exception'] = traceback.format_exc()
            ck('EXC_unexpected', False, str(e)[:300])
        finally:
            try: s.close()
            except Exception: pass
            try: httpd.shutdown()
            except Exception: pass
    res['passed'] = sum(1 for c in res['checks'] if c['ok'])
    res['total'] = len(res['checks'])
    res['all_pass'] = res['passed'] == res['total']
    json.dump(res, open(OUT + '//verify_v5639_b2.json', 'w'), ensure_ascii=False, indent=1)
    print('RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])


if __name__ == '__main__':
    main()
