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
            s.boot('verify39a')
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

            # ── 01 버전 ──
            v = V()
            ck('V01_build_v5_6_39', v['build'] == 'v5.6.39' and 'v5.6.39' in (v['badge'] or '') and 'v5.6.39' in (v['title'] or '') and v['errors'] == 0, {'build': v['build'], 'badge': v['badge'], 'title': v['title'], 'errors': v['errors']})
            mv = v['maskVer']
            ck('V02_mask_ver_5639', mv['bridge'] == '5639' and mv['spider_b1'] == '5639' and mv['spider_b2'] == '5639'
               and all(mv[k] == '5638' for k in ['island', 'catacomb', 'cherry_path', 'fairy_forest']) and mv['lumen_f1'] == '5637' and mv['gear_f1'] == '5633', mv)
            ck('V03_map_dims', v['mapDims']['bridge'] == {'W': 27104, 'H': 15246, 'SPAN': 66, 'tiles': 121, 'cols': 11, 'rows': 11}
               and v['mapDims']['spider_b1'] == {'W': 14784, 'H': 8316, 'SPAN': 36, 'tiles': 36, 'cols': 6, 'rows': 6}
               and v['mapDims']['spider_b2'] == {'W': 14784, 'H': 8316, 'SPAN': 36, 'tiles': 36, 'cols': 6, 'rows': 6}, v['mapDims'])

            # ── 02 bridge config ──
            br = pg.evaluate("()=>window.__JIU3D__.v5639.bridge()")
            cont = br['cont']
            zones = [z['id'] for z in cont['zones']]
            ck('V04_bridge_config', br['dims']['cols'] == 11 and br['dims']['rows'] == 11 and br['tileMap']['cols'] == 11 and br['tileMap']['rows'] == 11
               and br['mask']['ver'] == '5639' and br['mask']['w'] == 4224 and br['mask']['h'] == 2376 and br['navDS'] == 12
               and br['mapDef']['tiles'] == 121 and br['mapDef']['first'].endswith('tile_r0_c0.webp') and br['mapDef']['last'].endswith('tile_r10_c10.webp'),
               {'dims': br['dims'], 'mask': br['mask'], 'navDS': br['navDS'], 'tiles': br['mapDef']['tiles']})
            ck('V05_bridge_cont_map', cont['W'] == 27104 and cont['H'] == 15246 and cont['cols'] == 11 and cont['rows'] == 11 and cont['maskW'] == 4224 and cont['maskH'] == 2376 and cont['navDS'] == 12
               and cont['spawn'] == [0.03, 0.86239] and zones == ['br_west', 'br_midwest', 'br_plaza', 'br_mideast', 'br_east']
               and all(len(z['pool']) >= 5 for z in cont['zones']) and [z['camps'] for z in cont['zones']] == [3, 3, 4, 3, 3],
               {'spawn': cont['spawn'], 'zones': zones, 'camps': [z['camps'] for z in cont['zones']]})
            ptl = {x['id']: x for x in cont['portals']}
            ck('V06_bridge_portals_canon', ptl['to_island']['u'] == 0.0 and ptl['to_island']['v'] == 0.86239 and ptl['to_island']['arrive'] == {'map': 'island', 'u': 0.97034, 'v': 0.86239}
               and ptl['to_gateway']['u'] == 1.0 and ptl['to_gateway']['v'] == 0.8424 and ptl['to_gateway']['arrive'] == {'map': 'highway', 'u': 0.02583, 'v': 0.8371}, ptl)
            bos = cont['bosses'][0] if cont['bosses'] else {}
            ck('V07_bridge_boss_lighthouse', bos.get('kind') == 'lighthouse_keeper' and abs(bos.get('u', 0) - 0.5) < 1e-6 and abs(bos.get('v', 0) - 0.565) < 1e-6, bos)

            # ── 03 island·highway 이웃 arrive ──
            if not pg.evaluate("()=>window.__JIU3D__.state.map==='island'"):
                pg.evaluate("()=>{ window.__JIU3D__.switchMap('island'); return 1; }")
            until("()=>window.__JIU3D__.state.map==='island' && window.__JIU3D__.v5639.state().maskState==='loaded' && !window.__JIU3D__.state.fadeActive", 70, 300)
            pg.wait_for_timeout(800)
            isl_p = pg.evaluate("()=>{ const M=window.__JIU3D__.v5639.mapInfo(); return M.cont ? M.cont.portals : null; }")
            ili = {x['id']: x for x in (isl_p or [])}
            ck('V08_island_neighbor_arrive', ili['to_highway']['arrive'] == {'map': 'bridge', 'u': 0.0, 'v': 0.86239}, ili.get('to_highway'))
            # island → bridge 포탈 실이동
            pg.evaluate("()=>window.__JIU3D__.v5639.portalGo(1.0, 0.86239)")
            moved = until("()=>window.__JIU3D__.state.map==='bridge'", 40, 250)
            until("()=>{const A=window.__JIU3D__; return A.state.map==='bridge' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(1200)
            sb = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            ck('V09_island_to_bridge_portal', moved and sb['map'] == 'bridge' and abs(sb['leader']['uv'][0] - 0.0) < 0.02 and abs(sb['leader']['uv'][1] - 0.86239) < 0.02 and sb['lastPortal'] and sb['lastPortal']['id'] == 'to_highway',
               {'moved': moved, 'leader': sb['leader'], 'lastPortal': sb['lastPortal']})
            ck('V10_bridge_mask_nav_loaded', sb['maskState'] == 'loaded' and sb['maskInfo'] and sb['maskInfo']['map'] == 'bridge' and abs(sb['maskInfo']['walkFrac'] - 0.1979) < 0.01 and sb['navReady'] and sb['zone'] == 'br_west', {'mask': sb['maskInfo'], 'nav': sb['navReady'], 'zone': sb['zone']})
            # default spawn (menu) — switchMap without arrive
            pg.evaluate("()=>{ window.__JIU3D__.switchMap('island'); return 1; }")
            until("()=>window.__JIU3D__.state.map==='island' && !window.__JIU3D__.state.fadeActive", 50, 250)
            pg.evaluate("()=>{ window.__JIU3D__.switchMap('bridge'); return 1; }")
            until("()=>{const A=window.__JIU3D__; return A.state.map==='bridge' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(1400)
            sb2 = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            ck('V11_bridge_default_spawn_uv', abs(sb2['leader']['uv'][0] - 0.03) < 0.015 and abs(sb2['leader']['uv'][1] - 0.86239) < 0.015, sb2['leader'])

            # ── 04 bridge 타일 스트리밍·X-ray·스폰·보스 ──
            ts = pg.evaluate("()=>window.__JIU3D__.v5639.tileStream()")
            ck('V12_bridge_tile_stream', ts['resident'] > 0 and ts['resident'] <= 9 and ts['errors'] == 0 and all(t['state'] in ('loaded', 'loading') for t in ts['tiles']), {'resident': ts['resident'], 'cur': ts['cur'], 'errors': ts['errors'], 'loads': ts['loads']})
            shot('v5639_bridge_west')
            pg.evaluate("()=>window.__JIU3D__.v5639.teleportUV(0.5, 0.62)"); pg.wait_for_timeout(1500)
            shot('v5639_bridge_plaza')
            # X-ray rail
            pg.evaluate("()=>window.__JIU3D__.v5639.teleportUV(0.5, 0.31)"); pg.wait_for_timeout(1700)
            ox = pg.evaluate("()=>window.__JIU3D__.v5639.occl()")
            ck('V13_bridge_xray_railing', ox['map'] == 'bridge' and ox['shade'] is not None and ox['shade'] >= 0.5 and ox['leader'] is not None and ox['leader'] > 0.5 and ox['xrayGate'] is True, ox)
            shot('v5639_bridge_xray')
            # spawns
            pg.evaluate("()=>window.__JIU3D__.v5639.teleportUV(0.5, 0.62)"); pg.wait_for_timeout(900)
            pg.evaluate("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
            until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss); }", 80, 250)
            pg.evaluate("()=>{ window.__JIU3D__.debugFreezeEnemies(true); window.__JIU3D__.state.noSpawn=true; return 1; }")
            pg.wait_for_timeout(300)
            bs = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            pg.evaluate("()=>{ window.__JIU3D__.debugFreezeEnemies(false); return 1; }")
            sp = bs['spawner']; zc = sp.get('zoneCount') or {}
            variants = sorted(set(e['variant'] for e in bs['enemies']))
            ck('V14_bridge_spawns_5zones', sp['map'] == 'bridge' and sp['camps'] >= 16 and sorted(zc.keys()) == sorted(['br_west', 'br_midwest', 'br_plaza', 'br_mideast', 'br_east'])
               and sum(v['camps'] for v in zc.values()) == 16 and sum(v['slots'] for v in zc.values()) == 26 and len(bs['enemies']) >= 3, {'spawner': sp, 'enemies': len(bs['enemies']), 'variants': variants})
            cb = bs['contBoss']['slots'][0] if bs['contBoss']['slots'] else {}
            lh = [e for e in bs['enemies'] if e['contBoss']]
            ck('V15_bridge_boss_spawn', cb.get('kind') == 'lighthouse_keeper' and cb.get('alive') is True and len(lh) == 1 and lh[0]['boss'] is True, {'slot': cb, 'boss': lh[:1]})
            ev = pg.evaluate("()=>window.__JIU3D__.v5639.env()")
            ck('V16_bridge_env_alive', ev.get('cur') == 'bridge' and ev.get('ready') is True and ev.get('def', {}).get('world') == [27104, 15246] and ev.get('map', {}).get('tex') == [2048, 1152]
               and ev.get('map', {}).get('parts') == 340 and ev.get('map', {}).get('pool', {}).get('water', 0) > 500 and ev.get('map', {}).get('pool', {}).get('fire', 0) > 0,
               {'cur': ev.get('cur'), 'ready': ev.get('ready'), 'def': ev.get('def'), 'map': ev.get('map')})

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
    json.dump(res, open(OUT + '//verify_v5639_a.json', 'w'), ensure_ascii=False, indent=1)
    print('RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])


if __name__ == '__main__':
    main()
