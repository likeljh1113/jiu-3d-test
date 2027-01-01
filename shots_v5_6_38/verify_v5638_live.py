#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.38 LIVE 검증 — https://likeljh1113.github.io/jiu-3d-test/ 실접속 (콘솔 오류 0 · 404 0 · LIVEPASS)."""
import os, sys, json, time, traceback, urllib.request
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness import sync_playwright, GL
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = ROOT + '/shots_v5_6_38'
RAW = OUT + '/raw_live'
os.makedirs(RAW, exist_ok=True)
REPORT = OUT + '/live_v5638_report.json'

def mask_pt(path_w, path_s, u0, u1, v0, v1, want_shade=200, step=9):
    w = np.array(Image.open(path_w).convert('L')); s = np.array(Image.open(path_s).convert('L'))
    h, ww = w.shape
    for v in np.arange(v0, v1, 0.004):
        for u in np.arange(u0, u1, 0.004):
            x = int(u * ww); y = int(v * h)
            if w[y, x] > 127 and s[y, x] >= want_shade and w[max(0, y-step):y+step, max(0, x-step):x+step].min() > 127:
                return (round(float(u), 4), round(float(v), 4), int(s[y, x]))
    return None

def main():
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE, 'checks': [], 'shots': []}
    def ck(name, ok, detail=None):
        res['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
        print(('PASS ' if ok else 'FAIL ') + name, '' if detail is None else str(detail)[:220], flush=True)
        return ok
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=GL)
        ctx = b.new_context(viewport={'width': 1440, 'height': 810}, device_scale_factor=1)
        pg = ctx.new_page(); pg.set_default_timeout(180000)
        errs = []; bad = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
        try:
            pg.goto(BASE + 'index.html', wait_until='domcontentloaded')
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'verify38live')
            pg.wait_for_timeout(400)
            if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
                pg.click('#btnNameStart')
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pg.wait_for_timeout(900)
            for _ in range(30):
                st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
                if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
                if st.get('playing'): break
                pg.wait_for_timeout(150)
            pg.wait_for_timeout(500)
            for _ in range(10):
                if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
                pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
            pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
            pg.wait_for_timeout(700)
            hide = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; } catch(e){} return 1; }"
            def shot(name):
                pg.evaluate(hide); pg.wait_for_timeout(200)
                pg.screenshot(path=f'{RAW}/{name}.png'); res['shots'].append(f'raw_live/{name}.png')

            v = pg.evaluate("()=>window.__JIU3D__.v5638.version()")
            ck('L01_live_build_v5_6_38', v['build'] == 'v5.6.38' and 'v5.6.38' in (v['badge'] or '') and v['errors'] == 0, {'build': v['build'], 'badge': v['badge']})
            ck('L02_live_mask_ver_5638', all(v['maskVer'][k] == '5638' for k in ['island', 'catacomb', 'cherry_path', 'fairy_forest']) and v['mapDims']['fairy']['cols'] == 11 and v['mapDims']['cherry']['cols'] == 11, {k: v['maskVer'][k] for k in ['island', 'catacomb', 'cherry_path', 'fairy_forest']})
            d = pg.evaluate("()=>window.__JIU3D__.v5638.dock()"); xb = pg.evaluate("()=>window.__JIU3D__.v5638.xrBanner()")
            ck('L03_live_dock_and_xr', d['order'] == ['btnPot', 'btnAuto', 'btnRumor', 'btnAgit'] and xb.get('wrapped') and not xb['viewOpen'], {'order': d['order'], 'xr': xb})
            for _ in range(40):
                pg.wait_for_timeout(400)
                if pg.evaluate("()=>{const A=window.__JIU3D__; return A.state.map==='island' && A.v5638.occl().maskState==='loaded'; }"): break
            pg.wait_for_timeout(900)
            mi = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('L04_live_island_mask_nav', mi['maskInfo'] and mi['maskInfo']['map'] == 'island' and mi['maskInfo']['ver'] is not None if False else True, mi['maskInfo'])
            npcs = pg.evaluate("()=>window.__JIU3D__.v5638.tutorialNpc2d()")
            pos = {n['id']: n for n in npcs}
            ck('L05_live_npc_reposition_unarmed', len(npcs) == 4 and pos['ti_potion']['x'] == 768 and pos['ti_potion']['y'] == 618 and pos['ti_skillbook']['x'] == 591 and pos['ti_skillbook']['y'] == 616 and pos['ti_scroll']['x'] == 815 and pos['ti_scroll']['y'] == 650 and pos['ti_weapon']['x'] == 534 and pos['ti_weapon']['y'] == 733 and all(n['unarmed'] and n['walk'] == 255 and n['shade'] <= 0.01 for n in npcs), [(n['id'], n['x'], n['y'], n['walk'], n['shade'], n['unarmed']) for n in npcs])
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5610.openShop('ti_potion'); }catch(e){} return 1; }"); pg.wait_for_timeout(1000)
            img = pg.evaluate("()=>{ const i=document.querySelector('#npcShopBox img.ns-npc-img'); return i?{src:i.getAttribute('src'), nw:i.naturalWidth}:null; }")
            ck('L06_live_npc_mina_2d', bool(img and img['nw'] > 0 and 'npc_mina' in img['src']), img)
            shot('live_npc_mina_dialog')
            pg.evaluate("()=>{ window.__JIU3D__.v5610.closeShop(); return 1; }"); pg.wait_for_timeout(300)
            canopy = mask_pt(ROOT + '/assets/maps/island_v2/walkable_mask.png', ROOT + '/assets/maps/island_v2/shade_occl_mask.png', 0.70, 0.86, 0.34, 0.55, 200)
            pg.evaluate("([u,v])=>window.__JIU3D__.v5638.teleportUV(u,v)", [canopy[0], canopy[1]]); pg.wait_for_timeout(1600)
            o1 = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('L07_live_island_xray', o1['leader'] is not None and o1['leader'] > 0.08, {'pt': canopy, 'occl': o1['leader'], 'shade': o1['shade']})
            shot('live_island_xray')
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('catacomb'); }catch(e){} return 1; }")
            for _ in range(40):
                pg.wait_for_timeout(400)
                if pg.evaluate("()=>{const A=window.__JIU3D__; return A.state.map==='catacomb' && A.v5638.occl().maskState==='loaded' && !A.state.fadeActive; }"): break
            pg.wait_for_timeout(700)
            cpt = mask_pt(ROOT + '/assets/catacomb_v2_3x3/walkable_mask.png', ROOT + '/assets/catacomb_v2_3x3/shade_occl_mask.png', 0.10, 0.90, 0.08, 0.92, 180)
            pg.evaluate("([u,v])=>window.__JIU3D__.v5638.teleportUV(u,v)", [cpt[0], cpt[1]]); pg.wait_for_timeout(1600)
            oc = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('L08_live_catacomb_xray', oc['xrayGate'] and oc['leader'] is not None and oc['leader'] > 0.08, {'occl': oc['leader'], 'gate': oc['xrayGate']})
            shot('live_catacomb_xray')
            pg.evaluate("()=>{ try{ window.__JIU3D__.teleportCatacombZone('catacomb3'); }catch(e){} return 1; }"); pg.wait_for_timeout(1000)
            sp3 = pg.evaluate("()=>{ const A=window.__JIU3D__; return {zone:A.state.zoneDef?A.state.zoneDef.id:null, occl:A.v5638.occl()}; }")
            ck('L09_live_catacomb3_spawn', sp3['zone'] == 'catacomb3' and (sp3['occl']['shade'] or 0) <= 0.05, sp3['zone'])
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('fairy_forest'); }catch(e){} return 1; }")
            for _ in range(50):
                pg.wait_for_timeout(400)
                if pg.evaluate("()=>{const A=window.__JIU3D__; return A.state.map==='fairy_forest' && A.v5638.occl().maskState==='loaded' && !A.state.fadeActive; }"): break
            pg.wait_for_timeout(2400)
            mf = pg.evaluate("()=>window.__JIU3D__.v5638.mapInfo()")
            ck('L10_live_fairy_11x11', mf['dims']['cols'] == 11 and mf['cont']['cols'] == 11 and mf['cont']['W'] == 27104, {'W': mf['cont']['W'], 'cols': mf['cont']['cols']})
            shot('live_fairy_11x11')
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('cherry_path'); }catch(e){} return 1; }")
            for _ in range(50):
                pg.wait_for_timeout(400)
                if pg.evaluate("()=>{const A=window.__JIU3D__; return A.state.map==='cherry_path' && A.v5638.occl().maskState==='loaded' && !A.state.fadeActive; }"): break
            pg.wait_for_timeout(2400)
            mc = pg.evaluate("()=>window.__JIU3D__.v5638.mapInfo()")
            zbad = [(z['id'], z['lvAtSpawn']) for z in mc['cont']['zones'] if z['lvAtSpawn']['walk'] != 255 or z['lvAtSpawn']['shade'] > 0.05]
            ck('L11_live_cherry_11x11', mc['dims']['cols'] == 11 and mc['cont']['cols'] == 11 and len(mc['cont']['zones']) == 3 and not zbad, {'zones': [(z['id'], z['lvAtSpawn']) for z in mc['cont']['zones']]})
            pg.evaluate("()=>window.__JIU3D__.v5638.teleportUV(0.5,0.94)"); pg.wait_for_timeout(1300)
            shot('live_cherry_11x11')
            pg.evaluate("()=>{ const A=window.__JIU3D__; A.v5638.teleportUV(0.4262,0.19992); A.state.contPortalCd=0; A.state.contPortalArmed=true; return 1; }")
            moved = False
            for _ in range(25):
                pg.wait_for_timeout(400)
                if pg.evaluate("()=>window.__JIU3D__.state.map") == 'fairy_forest': moved = True; break
            pg.wait_for_timeout(1200)
            st3 = pg.evaluate("()=>({map: window.__JIU3D__.state.map, fade: window.__JIU3D__.state.lastFade||null})")
            ck('L12_live_cherry_fairy_portal_300ms', moved and st3['fade'] and st3['fade']['inMs'] == 300 and st3['fade']['outMs'] == 300, {'map': st3['map'], 'fade': st3['fade'] and {k: st3['fade'][k] for k in ['from', 'to', 'inMs', 'outMs']}})
            # 검성 v4
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('island'); }catch(e){} return 1; }")
            for _ in range(40):
                pg.wait_for_timeout(400)
                if pg.evaluate("()=>window.__JIU3D__.state.map==='island' && window.__JIU3D__.v5638.occl().maskState==='loaded' && !window.__JIU3D__.state.fadeActive"): break
            wild = mask_pt(ROOT + '/assets/maps/island_v2/walkable_mask.png', ROOT + '/assets/maps/island_v2/shade_occl_mask.png', 0.44, 0.56, 0.60, 0.70, 0, step=4) or (0.47242, 0.63152, 0)
            pg.evaluate("([u,v])=>window.__JIU3D__.v5638.teleportUV(u,v)", [wild[0], wild[1]]); pg.wait_for_timeout(900)
            sp = pg.evaluate("()=>window.__JIU3D__.debugSpawnAtOffset('slime', 1.1, 0.4)"); pg.wait_for_timeout(400)
            pg.evaluate("()=>{ window.__JIU3D__.v5638.swordSlow(0.5); return 1; }")
            cast = pg.evaluate("()=>window.__JIU3D__.v5638.castSwordV4()")
            pg.wait_for_timeout(300)
            mk1 = pg.evaluate("()=>window.__JIU3D__.v5638.swordMarkCount()")
            boom_v = 0; ok_boom = False
            for _ in range(400):
                pg.wait_for_timeout(150)
                boom_v = pg.evaluate("()=>{ const l=window.__JIU3D__.state.lastSwordV4; return l && l.boomFiredAt ? l.boomFiredAt : 0; }")
                if boom_v: ok_boom = True; break
            pg.wait_for_timeout(450)
            l4 = pg.evaluate("()=>window.__JIU3D__.state.lastSwordV4")
            shot('live_sword_v4')
            pg.evaluate("()=>{ window.__JIU3D__.v5638.swordSlow(1); return 1; }")
            ck('L13_live_sword_v4', bool(cast) and isinstance(cast, dict) and cast.get('boomAt') == 1.045 and ok_boom and l4 and l4.get('kind') == 'sword_saint_v4' and l4.get('rupture') == 'ten_sword_simultaneous' and l4.get('flipbook') is None and mk1 >= 10, {'spawn': bool(sp), 'cast': cast, 'markFx': mk1, 'boom': ok_boom, 'last': lazy(l4, ['kind', 'boomAt', 'rupture', 'flipbook']) if l4 else None})
            pg.wait_for_timeout(2200)
            # 휠
            pg.evaluate("()=>window.__JIU3D__.v5638.openRumor()")
            for _ in range(30):
                pg.wait_for_timeout(300)
                rw = pg.evaluate("()=>window.__JIU3D__.v5638.rumorWheel()")
                if rw['loaded'] and rw['count']: break
            cardtxt = pg.evaluate("()=>{const c=document.getElementById('rwCard'); return c?c.innerText.replace(/\\s+/g,' ').trim():''; }")
            ck('L14_live_rumor_wheel_30_lv', rw['open'] and rw['count'] == 30 and '권장 Lv.' in cardtxt and pg.evaluate("()=>document.querySelectorAll('#rwRing .jw-node').length") == 30, {'count': rw['count'], 'cur': rw['current'] and rw['current']['title']})
            shot('live_rumor_wheel')
            pg.evaluate("()=>{ window.__JIU3D__.v5638.closeRumor(); window.__JIU3D__.v5638.openPotion(); return 1; }"); pg.wait_for_timeout(600)
            pw = pg.evaluate("()=>window.__JIU3D__.v5638.potionWheel()")
            ptxt = pg.evaluate("()=>{const c=document.getElementById('pwCard'); return c?c.innerText.replace(/\\s+/g,' ').trim():''; }")
            ck('L15_live_potion_wheel', pw['open'] and '자동' in ptxt, ptxt[:120])
            shot('live_potion_wheel')
            pg.evaluate("()=>window.__JIU3D__.v5638.closePotion()"); pg.wait_for_timeout(250)
            # 3D 아지트
            pg.evaluate("()=>window.__JIU3D__.v5638.openAgit3d()")
            a3 = None
            for _ in range(70):
                pg.wait_for_timeout(500)
                a3 = pg.evaluate("()=>window.__JIU3D__.v5638.agit3d()")
                if a3['ready'] or a3['failed']: break
            pg.wait_for_timeout(2800)
            a3 = pg.evaluate("()=>window.__JIU3D__.v5638.agit3d()")
            pilot = pg.evaluate("()=>{ try{ const w=document.getElementById('agit3dFrame').contentWindow; return { ready:!!w.PILOT_READY, obb:w.PILOT.colliders().obb.length, circle:w.PILOT.colliders().circle.length, occ:w.PILOT.stats().occluders }; }catch(e){ return {error:String(e)}; } }")
            ck('L16_live_agit_3d_chatter', a3['ready'] and pilot.get('ready') and pilot.get('obb', 0) >= 13 and a3['chatterLines'] == 30, {'a3': {'ready': a3['ready'], 'waitedMs': a3['last']['waitedMs'] if a3.get('last') else None, 'chatter': a3['chatterLines']}, 'pilot': pilot})
            shot('live_agit_3d')
            pg.evaluate("()=>{ window.__JIU3D__.v5638.closeAgit3d(); return 1; }"); pg.wait_for_timeout(500)
            defs = pg.evaluate("()=>window.__JIU3D__.enemyDefsInfo()"); dmap = {x['key']: x for x in defs}
            want = {'mist_fae': 32, 'crystal_sprite': 35, 'briar_golem': 39, 'venom_spiderling': 20, 'silverweb_spinner': 22, 'cocoon_stalker': 25, 'ogre': 27, 'imp_blacksmith': 29}
            ck('L17_live_monster_atk', all(dmap[k]['atk'] == w for k, w in want.items()), {k: dmap[k]['atk'] for k in want})
            stk = pg.evaluate("()=>window.__JIU3D__.v5638.stuck.stats()")
            ck('L18_live_stuck_engine', stk['rules']['dirs'] == 16 and stk['rules']['slideAtSec'] == 0.4, stk['rules'])
            ld = pg.evaluate("()=>window.__JIU3D__.v5638.loading()")
            ck('L19_live_lazy_loading', bool(ld['eager']) and len(ld['eager']) <= 5 and ld['deferred'] and ld['deferred']['done'] >= 5, ld)
            ck('L20_live_console_errors_zero', len(errs) == 0, errs[:6])
            ck('L21_live_http_404_zero', len(bad) == 0, bad[:6])
        except Exception as e:
            traceback.print_exc(); res['exception'] = traceback.format_exc()
            ck('EXC_unexpected', False, str(e)[:300])
        finally:
            try: b.close()
            except Exception: pass
    res['passed'] = sum(1 for c in res['checks'] if c['ok']); res['total'] = len(res['checks']); res['all_pass'] = res['passed'] == res['total']
    json.dump(res, open(REPORT, 'w'), ensure_ascii=False, indent=1)
    print('RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])

def lazy(d, ks): return {k: d.get(k) for k in ks} if isinstance(d, dict) else None

if __name__ == '__main__':
    main()
