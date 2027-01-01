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
            s.boot('verify39')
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
    json.dump(res, open(OUT + '/verify_v5639_report.json', 'w'), ensure_ascii=False, indent=1)
    print('RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])


if __name__ == '__main__':
    main()
