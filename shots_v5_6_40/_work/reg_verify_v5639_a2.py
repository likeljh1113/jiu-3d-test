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
            s.boot('verify39a2')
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
            pg.evaluate("()=>{ window.__JIU3D__.switchMap('bridge'); return 1; }")
            until("()=>{const A=window.__JIU3D__; return A.state.map==='bridge' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(1200)
            # ── 05 bridge ↔ gateway / island 포탈 (이웃 arrive 2건 실이동) ──
            pg.evaluate("()=>window.__JIU3D__.v5639.portalGo(1.0, 0.8424)")
            mv2 = until("()=>window.__JIU3D__.state.map==='highway'", 40, 250)
            until("()=>{const A=window.__JIU3D__; return A.state.map==='highway' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(900)
            hw = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            hwi = pg.evaluate("()=>window.__JIU3D__.v5639.mapInfo()")
            hpt = {x['id']: x for x in (hwi['cont']['portals'] if hwi['cont'] else [])}
            ck('V17_bridge_to_gateway_portal', mv2 and hw['map'] == 'highway' and abs(hw['leader']['uv'][0] - 0.02583) < 0.02 and abs(hw['leader']['uv'][1] - 0.8371) < 0.02, {'leader': hw['leader'], 'lastPortal': hw['lastPortal']})
            ck('V18_highway_neighbor_arrive', hpt.get('to_island', {}).get('arrive') == {'map': 'bridge', 'u': 0.97034, 'v': 0.8424}, hpt.get('to_island'))
            # highway → bridge (arrive 0.97034, 0.8424 실이동)
            pg.evaluate("()=>window.__JIU3D__.v5639.portalGo(0.0, 0.8371)")
            mv3 = until("()=>window.__JIU3D__.state.map==='bridge'", 40, 250)
            until("()=>{const A=window.__JIU3D__; return A.state.map==='bridge' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(1000)
            bh = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            ck('V19_highway_to_bridge_arrive', mv3 and bh['map'] == 'bridge' and abs(bh['leader']['uv'][0] - 0.97034) < 0.025 and abs(bh['leader']['uv'][1] - 0.8424) < 0.025, {'leader': bh['leader'], 'lastPortal': bh['lastPortal']})
            # bridge → island
            pg.evaluate("()=>window.__JIU3D__.v5639.portalGo(0.0, 0.86239)")
            mv4 = until("()=>window.__JIU3D__.state.map==='island'", 40, 250)
            until("()=>{const A=window.__JIU3D__; return A.state.map==='island' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(1000)
            bi = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            ck('V20_bridge_to_island_arrive', mv4 and bi['map'] == 'island' and abs(bi['leader']['uv'][0] - 0.97034) < 0.02 and abs(bi['leader']['uv'][1] - 0.86239) < 0.02, {'leader': bi['leader']})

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
    json.dump(res, open(OUT + '//verify_v5639_a2.json', 'w'), ensure_ascii=False, indent=1)
    print('RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])


if __name__ == '__main__':
    main()
