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
            s.boot('verify39b1')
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

            # ── 06 레벨업 + [던전] 3탭 ──
            lv = pg.evaluate("()=>{ for(let i=0;i<40;i++){ const d=window.__JIU3D__.v5632.dungeon(); if(d.leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return window.__JIU3D__.v5632.dungeon().leaderLv; }")
            res['leader_lv'] = lv
            pg.evaluate("()=>window.__JIU3D__.v5639.openDungeon('lumen')"); pg.wait_for_timeout(600)
            sh0 = pg.evaluate("()=>window.__JIU3D__.v5639.dungeonSheet()")
            tabs = {t['kind']: t for t in sh0['tabs']}
            ck('V21_dungeon_sheet_3tabs', len(sh0['tabs']) == 3 and tabs['lumen']['on'] is True and tabs['gear']['on'] is False and tabs['spider']['on'] is False
               and '거미굴' in tabs['spider']['text'] and 'B1 준보스' in tabs['spider']['text'] and 'B2 심연의 어미거미' in tabs['spider']['text'] and len(sh0['cards']) == 5,
               {'tabs': [t['text'] for t in sh0['tabs']], 'cards': len(sh0['cards'])})
            shot('v5639_dungeon_tabs')
            pg.evaluate("()=>window.__JIU3D__.v5639.clickTab('gear')"); pg.wait_for_timeout(500)
            shg = pg.evaluate("()=>window.__JIU3D__.v5639.dungeonSheet()")
            ck('V22_dungeon_gear_tab_kept', shg['tab'] == 'gear' and len(shg['cards']) == 5 and all(b['kind'] == 'gear' for b in shg['enterBtns']), {'tab': shg['tab'], 'cards': [c['floor'] for c in shg['cards']]})
            pg.evaluate("()=>window.__JIU3D__.v5639.clickTab('spider')"); pg.wait_for_timeout(700)
            shs = pg.evaluate("()=>window.__JIU3D__.v5639.dungeonSheet()")
            ck('V23_dungeon_spider_tab_cards', shs['tab'] == 'spider' and [c['floor'] for c in shs['cards']] == ['spider_b1', 'spider_b2'] and all(b['kind'] == 'spider' and b['disabled'] is False for b in shs['enterBtns'])
               and '고치 추적자' in shs['cards'][0]['text'] and '심연의 어미거미' in shs['cards'][1]['text'] and 'Lv.26' in shs['cards'][0]['text'] and 'Lv.30' in shs['cards'][1]['text'],
               {'cards': [(c['floor'], c['name']) for c in shs['cards']], 'btns': shs['enterBtns']})
            shot('v5639_dungeon_spider_sheet')
            # 거미굴 입장 (실제 버튼 클릭)
            pg.evaluate("()=>window.__JIU3D__.v5639.openDungeon('spider')"); pg.wait_for_timeout(500)
            eb = pg.evaluate("()=>{const b=document.querySelector('[data-act=\"dungeon-enter\"][data-kind=\"spider\"][data-floor=\"1\"]'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2,disabled:!!b.disabled}; }")
            pg.mouse.click(eb['x'], eb['y'])
            until("()=>window.__JIU3D__.state.map==='spider_b1'", 60, 250)
            until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b1' && A.v5639.state().maskState==='loaded' && !A.state.fadeActive; }", 70, 300)
            pg.wait_for_timeout(2200)
            b1 = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            dk = pg.evaluate("()=>window.__JIU3D__.v5639.dungeonKind()")
            ck('V24_spider_b1_enter_click', b1['map'] == 'spider_b1' and dk['inSpider'] is True and dk['inLumen'] is False and dk['inGear'] is False
               and abs(b1['leader']['uv'][0] - 0.13988) < 0.02 and abs(b1['leader']['uv'][1] - 0.76984) < 0.02, {'map': b1['map'], 'leader': b1['leader'], 'kind': dk})
            ck('V25_spider_b1_mask_nav', b1['maskState'] == 'loaded' and b1['maskInfo'] and b1['maskInfo']['map'] == 'spider_b1' and abs(b1['maskInfo']['walkFrac'] - 0.9573) < 0.01 and b1['navReady'] and b1['zone'] == 'spider_b1', {'mask': b1['maskInfo'], 'nav': b1['navReady'], 'zone': b1['zone']})
            ck('V26_spider_b1_dungeon_stay', pg.evaluate("()=>window.__JIU3D__.v5639.inDungeon()") is True and b1['dungeonReturn'] is not None, {'inDungeon': True, 'ret': b1['dungeonReturn']})
            # minimap label: 거미굴은 시간 제한 없음 → 실시간 유지
            dl = pg.evaluate("()=>window.__JIU3D__.v5636.dungeonLabel()")
            ck('V27_spider_minimap_label_live', dl['inDungeon'] is True and dl['liveHidden'] is False, {'inD': dl['inDungeon'], 'liveHidden': dl['liveHidden'], 'timerText': dl['timerText']})
            # env alive + tile stream (6×6)
            ev1 = pg.evaluate("()=>window.__JIU3D__.v5639.env()")
            ts1 = pg.evaluate("()=>window.__JIU3D__.v5639.tileStream()")
            ck('V28_spider_b1_env_tiles', ev1.get('cur') == 'spider_b1' and ev1.get('ready') is True and ev1.get('def', {}).get('world') == [14784, 8316] and ev1.get('map', {}).get('tex') == [1024, 576]
               and ev1.get('map', {}).get('parts') == 80 and ts1['errors'] == 0 and ts1['resident'] <= 9 and ts1['resident'] > 0,
               {'env': {'cur': ev1.get('cur'), 'ready': ev1.get('ready'), 'def': ev1.get('def'), 'map': ev1.get('map')}, 'tile': {'resident': ts1['resident'], 'errors': ts1['errors'], 'cur': ts1['cur']}})
            pg.wait_for_timeout(1200)
            shot('v5639_spider_b1_spawn')
            # B1 spawns + 준보스
            pg.evaluate("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
            until("()=>{ const st=window.__JIU3D__.v5639.state(); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && st.enemies.some(e=>e.contBoss) && st.enemies.length>=3; }", 90, 250)
            s1 = pg.evaluate("()=>window.__JIU3D__.v5639.state()")
            v1 = sorted(set(e['variant'] for e in s1['enemies']))
            zc1 = (s1['spawner'].get('zoneCount') or {}).get('spider_b1', {})
            ck('V29_spider_b1_spawns', s1['spawner']['map'] == 'spider_b1' and zc1.get('camps', 0) >= 5 and zc1.get('slots', 0) >= 10 and len(s1['enemies']) >= 3
               and set(v1).issubset({'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker'}) and len(v1) >= 2, {'spawner': s1['spawner'], 'variants': v1, 'enemies': len(s1['enemies'])})
            boss1 = [e for e in s1['enemies'] if e['contBoss']]
            ck('V30_spider_b1_subboss', len(boss1) == 1 and boss1[0]['variant'] == 'cocoon_stalker' and boss1[0]['contBoss'] is True and abs(boss1[0]['x'] - 6.99) < 4.5, {'boss': boss1[:1], 'slots': s1['contBoss']})
            # B1 arena view — 적 동결 후 준보스 아레나 구도
            pg.evaluate("()=>{ window.__JIU3D__.debugFreezeEnemies(true); return 1; }")
            pg.evaluate("()=>window.__JIU3D__.v5639.teleportUV(0.655, 0.535)"); pg.wait_for_timeout(900)
            shot('v5639_spider_b1_arena')
            pg.evaluate("()=>{ window.__JIU3D__.debugFreezeEnemies(false); window.__JIU3D__.state.noSpawn=true; return 1; }")
            # B1 X-ray
            pg.evaluate("()=>window.__JIU3D__.v5639.teleportUV(0.5672, 0.5493)"); pg.wait_for_timeout(1800)
            ox1 = pg.evaluate("()=>window.__JIU3D__.v5639.occl()")
            ck('V31_spider_b1_xray', ox1['map'] == 'spider_b1' and ox1['shade'] >= 0.45 and ox1['leader'] is not None and ox1['leader'] > 0.35 and ox1['xrayGate'] is True, ox1)
            shot('v5639_spider_b1_xray')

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
    json.dump(res, open(OUT + '//verify_v5639_b1.json', 'w'), ensure_ascii=False, indent=1)
    print('RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])


if __name__ == '__main__':
    main()
