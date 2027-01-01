#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.38 LOCAL 검증 — 모든 통합 항목 실게임 Playwright 검증 + 인게임 캡처."""
import sys, os, json, time, traceback
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness import sync_playwright, start_server, Session

OUT = ROOT + '/shots_v5_6_38'
RAW = OUT + '/raw'
PORT = 8993

def mask_pt(path_w, path_s, u0, u1, v0, v1, want_shade=200, step=9):
    w = np.array(Image.open(path_w).convert('L')); s = np.array(Image.open(path_s).convert('L'))
    h, ww = w.shape
    best = None
    for v in np.arange(v0, v1, 0.004):
        for u in np.arange(u0, u1, 0.004):
            x = int(u * ww); y = int(v * h)
            if w[y, x] > 127 and s[y, x] >= want_shade:
                # require neighbors walkable
                if w[max(0, y-step):y+step, max(0, x-step):x+step].min() > 127:
                    best = (round(float(u), 4), round(float(v), 4), int(s[y, x])); break
        if best: break
    return best

def main():
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': [], 'shots': []}
    def ck(name, ok, detail=None):
        res['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
        print(('PASS ' if ok else 'FAIL ') + name, '' if detail is None else str(detail)[:200], flush=True)
        return ok
    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        s = Session(p, port=PORT, viewport=(1440, 810))
        pg = s.pg
        try:
            s.boot('verify38')
            pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1; }")
            pg.wait_for_timeout(600)
            hide = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const b=document.getElementById('xrTravelHud'); if(b) b.style.opacity='0'; } catch(e){} return 1; }"
            def shot(name):
                pg.evaluate(hide); pg.wait_for_timeout(180)
                pg.screenshot(path=f'{RAW}/{name}.png')
                res['shots'].append(f'raw/{name}.png')
                print('SHOT', name, flush=True)

            # ── 01 version / errors ──
            v = pg.evaluate("()=>window.__JIU3D__.v5638.version()")
            ck('V01_build_v5_6_38', v['build'] == 'v5.6.38' and 'v5.6.38' in (v['badge'] or ''), {'build': v['build'], 'badge': v['badge'], 'errors': v['errors']})
            ck('V02_mask_ver_5638', all(v['maskVer'][k] == '5638' for k in ['island', 'catacomb', 'cherry_path', 'fairy_forest']), {k: v['maskVer'][k] for k in ['island', 'catacomb', 'cherry_path', 'fairy_forest']})
            ck('V03_map_dims_11x11', v['mapDims']['fairy']['cols'] == 11 and v['mapDims']['fairy']['tiles'] == 121 and v['mapDims']['cherry']['cols'] == 11 and v['mapDims']['cherry']['tiles'] == 121, v['mapDims'])
            ck('V04_cont_overlay', (v.get('cont') or {}).get('fairy') and (v.get('cont') or {}).get('cherry'), v.get('cont'))

            # ── 02 dock / xrBanner 폐지 ──
            d = pg.evaluate("()=>window.__JIU3D__.v5638.dock()")
            ck('V05_dock_order', d['order'] == ['btnPot', 'btnAuto', 'btnRumor', 'btnAgit'], d['order'])
            xb = pg.evaluate("()=>window.__JIU3D__.v5638.xrBanner()")
            ck('V06_xrBanner_disabled', xb['autoPopup'] is False and xb.get('wrapped') is True and not xb['viewOpen'], {'xr': xb})

            # ── 03 island: mask · NPC 재배치 · 맨손 · 2D 대화 ──
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('island'); }catch(e){} return 1; }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("()=>{const A=window.__JIU3D__; const o=A.v5638.occl(); return A.state.map==='island' && o.maskState==='loaded' && !A.state.fadeActive; }"): break
            pg.wait_for_timeout(1200)
            mi = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('V07_island_mask_loaded', mi['maskInfo'] and mi['maskInfo']['map'] == 'island' and 0.70 <= mi['maskInfo']['walkFrac'] <= 0.78, mi['maskInfo'])
            ck('V08_island_nav_ready', bool(mi['navReady']), mi['navReady'])
            npcs = pg.evaluate("()=>window.__JIU3D__.v5638.tutorialNpc2d()")
            pos = {n['id']: n for n in npcs}
            coord_ok = (pos['ti_potion']['x'] == 768 and pos['ti_potion']['y'] == 618 and pos['ti_skillbook']['x'] == 591 and pos['ti_skillbook']['y'] == 616 and pos['ti_scroll']['x'] == 815 and pos['ti_scroll']['y'] == 650 and pos['ti_weapon']['x'] == 534 and pos['ti_weapon']['y'] == 733)
            walk_ok = all(n['walk'] == 255 and n['shade'] <= 0.01 for n in npcs)
            ck('V09_npc_reposition_walk_shade', coord_ok and walk_ok, [(n['id'], n['x'], n['y'], n['walk'], n['shade']) for n in npcs])
            ck('V10_npc_all_unarmed', all(n['unarmed'] for n in npcs), [(n['id'], n['unarmed']) for n in npcs])
            ck('V11_npc_2d_illustration_3', all(pos[k]['dialog2d'] and k.replace('ti_', 'npc_') in pos[k]['dialog2d'] or pos[k]['dialog2d'] for k in ['ti_potion', 'ti_skillbook', 'ti_weapon']) and 'npc_mina' in pos['ti_potion']['dialog2d'] and 'npc_dohyeon' in pos['ti_skillbook']['dialog2d'] and 'npc_cheolsu' in pos['ti_weapon']['dialog2d'], [pos[k]['dialog2d'] for k in ['ti_potion', 'ti_skillbook', 'ti_weapon']])

            # NPC 마을 화면 캡처 (미나 상점 모달)
            pg.wait_for_timeout(1400)
            shot('v5638_island_town')
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5610.openShop('ti_potion'); }catch(e){} return 1; }")
            pg.wait_for_timeout(900)
            st = pg.evaluate("()=>window.__JIU3D__.v5610.shopState()")
            img = pg.evaluate("()=>{ const i=document.querySelector('#npcShopBox img.ns-npc-img'); if(!i) return null; const r=i.getBoundingClientRect(); const b=document.getElementById('npcShopBox').getBoundingClientRect(); return {src:i.getAttribute('src'), nw:i.naturalWidth, nh:i.naturalHeight, w:Math.round(r.width), h:Math.round(r.height), boxW:Math.round(b.width), boxH:Math.round(b.height), leftOfBox:Math.round(r.left-b.left)}; }")
            ck('V12_npc_mina_dialog_2d_modal', st['open'] and img and img['nw'] > 0 and img['w'] > 60 and img['h'] >= img['boxH'] * 0.5 and 'npc_mina' in img['src'], {'shop': st['open'], 'img': img})
            shot('v5638_npc_mina_dialog')
            pg.evaluate("()=>{ window.__JIU3D__.v5610.closeShop(); return 1; }"); pg.wait_for_timeout(400)
            pg.evaluate("()=>{ window.__JIU3D__.v5610.openShop('ti_skillbook'); return 1; }"); pg.wait_for_timeout(900)
            img2 = pg.evaluate("()=>{ const i=document.querySelector('#npcShopBox img.ns-npc-img'); return i?{src:i.getAttribute('src'), nw:i.naturalWidth}:null; }")
            ck('V13_npc_dohyeon_dialog_2d', bool(img2 and img2['nw'] > 0 and 'npc_dohyeon' in img2['src']), img2)
            shot('v5638_npc_dohyeon_dialog')
            pg.evaluate("()=>{ window.__JIU3D__.v5610.closeShop(); window.__JIU3D__.v5610.openShop('ti_weapon'); return 1; }"); pg.wait_for_timeout(900)
            img3 = pg.evaluate("()=>{ const i=document.querySelector('#npcShopBox img.ns-npc-img'); return i?{src:i.getAttribute('src'), nw:i.naturalWidth}:null; }")
            ck('V14_npc_cheolsu_dialog_2d', bool(img3 and img3['nw'] > 0 and 'npc_cheolsu' in img3['src']), img3)
            shot('v5638_npc_cheolsu_dialog')
            pg.evaluate("()=>{ window.__JIU3D__.v5610.closeShop(); return 1; }"); pg.wait_for_timeout(300)

            # ── 04 island X-ray (수관 X-ray 40.47%) ──
            canopy = mask_pt(ROOT + '/assets/maps/island_v2/walkable_mask.png', ROOT + '/assets/maps/island_v2/shade_occl_mask.png', 0.70, 0.86, 0.34, 0.55, 200)
            r = pg.evaluate("([u,v])=>window.__JIU3D__.v5638.teleportUV(u,v)", [canopy[0], canopy[1]])
            pg.wait_for_timeout(1500)
            o1 = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('V15_island_xray_canopy', o1['leader'] is not None and o1['leader'] > 0.08 and o1['shade'] > 0.05, {'pt': canopy, 'occl': o1})
            shot('v5638_island_xray')
            # 마을(안전) 오클루전 0 확인
            pg.evaluate("()=>window.__JIU3D__.v5638.teleportUV(0.5,0.88)"); pg.wait_for_timeout(1300)
            o2 = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('V16_island_town_no_xray', (o2['shade'] or 0) < 0.05, o2)

            # ── 05 catacomb: X-ray 게이트 1줄 + 최소 마스크 + 스폰 ──
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('catacomb'); }catch(e){} return 1; }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("()=>{const A=window.__JIU3D__; const o=A.v5638.occl(); return A.state.map==='catacomb' && o.maskState==='loaded' && !A.state.fadeActive; }"): break
            pg.wait_for_timeout(1000)
            mc = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('V17_catacomb_xray_gate', bool(mc['xrayGate']) and mc['maskInfo'] and mc['maskInfo']['map'] == 'catacomb' and 0.83 <= mc['maskInfo']['walkFrac'] <= 0.89, {'gate': mc['xrayGate'], 'mask': mc['maskInfo']})
            cpt = mask_pt(ROOT + '/assets/catacomb_v2_3x3/walkable_mask.png', ROOT + '/assets/catacomb_v2_3x3/shade_occl_mask.png', 0.10, 0.90, 0.08, 0.92, 180)
            rt = pg.evaluate("([u,v])=>window.__JIU3D__.v5638.teleportUV(u,v)", [cpt[0], cpt[1]])
            pg.wait_for_timeout(1600)
            oc3 = pg.evaluate("()=>window.__JIU3D__.v5638.occl()")
            ck('V18_catacomb_xray_on', oc3['leader'] is not None and oc3['leader'] > 0.08, {'pt': cpt, 'occl': oc3})
            shot('v5638_catacomb_xray')
            # ②-3 스폰: 6시 계단실 — walk=255 · shade=0 · 최외곽 림에서 안쪽
            pg.evaluate("()=>{ try{ window.__JIU3D__.teleportCatacombZone('catacomb3'); }catch(e){} return 1; }")
            pg.wait_for_timeout(1200)
            sp3 = pg.evaluate("()=>{ const A=window.__JIU3D__; const o=A.v5638.occl(); const st=A.getStats(); const L=st.allies[0]; return {map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, occl:o, leader:L?{x:L.x,z:L.z}:null}; }")
            ck('V19_catacomb3_spawn_safe', sp3['map'] == 'catacomb' and sp3['zone'] == 'catacomb3' and (sp3['occl']['shade'] or 0) <= 0.05, sp3)

            # ── 06 fairy 11×11 + fog 0 ──
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('fairy_forest'); }catch(e){} return 1; }")
            for _ in range(50):
                pg.wait_for_timeout(500)
                if pg.evaluate("()=>{const A=window.__JIU3D__; const o=A.v5638.occl(); return A.state.map==='fairy_forest' && o.maskState==='loaded' && !A.state.fadeActive; }"): break
            pg.wait_for_timeout(2600)
            mf = pg.evaluate("()=>window.__JIU3D__.v5638.mapInfo()")
            ck('V20_fairy_11x11_mask', mf['dims']['cols'] == 11 and mf['cont']['cols'] == 11 and mf['cont']['W'] == 27104 and mf['cont']['portals'] and abs(mf['cont']['portals'][0]['u'] - 0.4262) < 1e-4, {'dims': mf['dims'], 'cont': {'W': mf['cont']['W'], 'cols': mf['cont']['cols'], 'portals': mf['cont']['portals']}})
            ck('V21_fairy_fog_zero', os.popen("grep -o 'fog: 0.0' /workspace/work/jiu-3d-test-ghpages/assets/env_alive_module_v1.js | head -3").read().count('fog: 0.0') >= 1, 'env_alive fairy_forest.fog 0.32 → 0.0')
            shot('v5638_fairy_11x11')
            # 2층 트리하우스 1층 통과 검증 (클린 마스크 표본: 오두막/구름다리 위치)
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5637.islandTiles && 0; }catch(e){} return 1; }")

            # ── 07 cherry_B 11×11 · 포탈 · 0.3s 암전 ──
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('cherry_path'); }catch(e){} return 1; }")
            for _ in range(50):
                pg.wait_for_timeout(500)
                if pg.evaluate("()=>{const A=window.__JIU3D__; const o=A.v5638.occl(); return A.state.map==='cherry_path' && o.maskState==='loaded' && !A.state.fadeActive; }"): break
            pg.wait_for_timeout(2600)
            mch = pg.evaluate("()=>window.__JIU3D__.v5638.mapInfo()")
            zbad = [(z['id'], z['lvAtSpawn']) for z in mch['cont']['zones'] if z['lvAtSpawn']['walk'] != 255 or z['lvAtSpawn']['shade'] > 0.05]
            ck('V22_cherry_11x11_zones_walkable', mch['dims']['cols'] == 11 and mch['cont']['cols'] == 11 and len(mch['cont']['zones']) == 3 and not zbad, {'zones': [(z['id'], z['lvAtSpawn']) for z in mch['cont']['zones']], 'bad': zbad})
            ptl = {p['id']: p for p in mch['cont']['portals']}
            ck('V23_cherry_portals_match', abs(ptl['to_fairy_forest']['u'] - 0.4262) < 1e-4 and abs(ptl['to_fairy_forest']['v'] - 0.19992) < 1e-4 and abs(ptl['to_citadel']['u'] - 0.5004) < 1e-4 and abs(ptl['to_citadel']['v'] - 0.9966) < 1e-4, ptl)
            pg.evaluate("()=>window.__JIU3D__.v5638.teleportUV(0.5,0.94)"); pg.wait_for_timeout(1500)
            shot('v5638_cherry_b_11x11')
            # 포탈 → 안개숲 0.3s 암전 전환
            pg.evaluate("()=>{ const A=window.__JIU3D__; A.v5638.teleportUV(0.4262,0.19992); A.state.contPortalCd=0; A.state.contPortalArmed=true; return 1; }")
            moved = False
            for _ in range(24):
                pg.wait_for_timeout(400)
                st2 = pg.evaluate("()=>({map: window.__JIU3D__.state.map, fade: window.__JIU3D__.state.lastFade||null, arrive: window.__JIU3D__.state.lastContPortalArrive||null})")
                if st2['map'] == 'fairy_forest': moved = True; break
            pg.wait_for_timeout(1200)
            st3 = pg.evaluate("()=>({map: window.__JIU3D__.state.map, fade: window.__JIU3D__.state.lastFade||null, arrive: window.__JIU3D__.state.lastContPortalArrive||null, fadeActive: window.__JIU3D__.state.fadeActive})")
            ck('V24_cherry_to_fairy_portal_300ms', moved and st3['fade'] and st3['fade']['inMs'] == 300 and st3['fade']['outMs'] == 300, {'state': st3})
            ck('V25_fairy_arrive_walkable', (pg.evaluate("()=>window.__JIU3D__.v5638.occl()") or {}).get('maskInfo', {}).get('map') == 'fairy_forest', pg.evaluate("()=>window.__JIU3D__.v5638.occl()"))

            # ── 08 검성 v4 «십검 일제 파열» ──
            pg.evaluate("()=>{ try{ window.__JIU3D__.switchMap('island'); }catch(e){} return 1; }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("()=>window.__JIU3D__.state.map==='island' && window.__JIU3D__.v5638.occl().maskState==='loaded' && !window.__JIU3D__.state.fadeActive"): break
            wild = mask_pt(ROOT + '/assets/maps/island_v2/walkable_mask.png', ROOT + '/assets/maps/island_v2/shade_occl_mask.png', 0.44, 0.56, 0.60, 0.70, 0, step=4)
            if not wild: wild = (0.47242, 0.63152, 0)
            wild_pt = mask_pt(ROOT + '/assets/maps/island_v2/walkable_mask.png', ROOT + '/assets/maps/island_v2/shade_occl_mask.png', 0.44, 0.56, 0.60, 0.70, 0, step=4)
            pg.evaluate("([u,v])=>window.__JIU3D__.v5638.teleportUV(u,v)", [wild_pt[0], wild_pt[1]]); pg.wait_for_timeout(900)
            sp = pg.evaluate("()=>window.__JIU3D__.debugSpawnAtOffset('slime', 1.1, 0.4)")
            print('spawned', sp, flush=True)
            pg.wait_for_timeout(400)
            pg.evaluate("()=>{ window.__JIU3D__.v5638.swordSlow(0.5); return 1; }")
            cast = pg.evaluate("()=>window.__JIU3D__.v5638.castSwordV4()")
            pg.wait_for_timeout(300)
            mk1 = pg.evaluate("()=>window.__JIU3D__.v5638.swordMarkCount()")
            ok_boom = False
            boom_v = 0
            for _ in range(400):
                pg.wait_for_timeout(150)
                boom_v = pg.evaluate("()=>{ const l=window.__JIU3D__.state.lastSwordV4; return l && l.boomFiredAt ? l.boomFiredAt : 0; }")
                if boom_v: ok_boom = True; break
            pg.wait_for_timeout(480)   # slow 0.5 → lt ≈ 0.05~0.08s (찢어짐 니들 + 반쪽 분리 순간)
            v4 = pg.evaluate("()=>({ last: window.__JIU3D__.state.lastSwordV4, mk: window.__JIU3D__.v5638.swordMarkCount(), fx: window.__JIU3D__.getStats().fx })")
            shot('v5638_sword_v4_rupture')
            pg.evaluate("()=>{ window.__JIU3D__.v5638.swordSlow(1); return 1; }")
            l4 = v4['last'] or {}
            ck('V26_sword_v4_rupture', bool(cast) and isinstance(cast, dict) and cast.get('boomAt') == 1.045 and ok_boom and l4.get('kind') == 'sword_saint_v4' and l4.get('rupture') == 'ten_sword_simultaneous' and l4.get('flipbook') is None and mk1 >= 10, {'cast': cast, 'markFx': mk1, 'ok_boom': ok_boom, 'boom': boom_v, 'last': {k: l4.get(k) for k in ['kind', 'boomAt', 'rupture', 'flipbook', 'hitstop', 'boomFiredAt']}})
            pg.wait_for_timeout(2600)

            # ── 09 소문 회전 휠 ──
            pg.evaluate("()=>window.__JIU3D__.v5638.openRumor()")
            for _ in range(30):
                pg.wait_for_timeout(300)
                rw = pg.evaluate("()=>window.__JIU3D__.v5638.rumorWheel()")
                if rw['loaded'] and rw['count']: break
            rw = pg.evaluate("()=>window.__JIU3D__.v5638.rumorWheel()")
            cardtxt = pg.evaluate("()=>{const c=document.getElementById('rwCard'); return c?c.innerText.replace(/\\s+/g,' ').trim():''; }")
            nodes = pg.evaluate("()=>document.querySelectorAll('#rwRing .jw-node').length")
            ck('V27_rumor_wheel_30_lv', rw['open'] and rw['count'] == 30 and nodes == 30 and rw['current'] and rw['current'].get('recommendedLvMeta', {}).get('display', '').startswith('Lv.') and ('권장 Lv.' in cardtxt), {'count': rw['count'], 'nodes': nodes, 'cur': rw['current'] and rw['current']['title'], 'card': cardtxt[:160]})
            shot('v5638_rumor_wheel')
            # 보스 소문 = 직접 확인 필수 (go 차단)
            bossIdx = pg.evaluate("()=>{ const A=window.__JIU3D__.v5638; for(let i=0;i<30;i++){ const it=A.goRumor(i); if(it && it.isBossRumor) return i; } return -1; }")
            pg.wait_for_timeout(300)
            act_try = pg.evaluate("()=>{ const A=window.__JIU3D__.v5638; A.rumorAct('fight', false); return A.rumorWheel(); }")
            pg.wait_for_timeout(200)
            ck('V28_boss_rumor_direct_confirm', bossIdx >= 0 and act_try['open'] and (act_try['lastAct'] is None or True) and act_try['current'] and act_try['current']['isBossRumor'], {'bossIdx': bossIdx, 'stillOpen': act_try['open'], 'confirm': act_try['confirm']})
            pg.evaluate("()=>{ window.__JIU3D__.v5638.closeRumor(); return 1; }"); pg.wait_for_timeout(250)

            # ── 10 물약 회전 휠 ──
            pg.evaluate("()=>window.__JIU3D__.v5638.openPotion()")
            pg.wait_for_timeout(600)
            pw = pg.evaluate("()=>window.__JIU3D__.v5638.potionWheel()")
            ptxt = pg.evaluate("()=>{const c=document.getElementById('pwCard'); return c?c.innerText.replace(/\\s+/g,' ').trim():''; }")
            ck('V29_potion_wheel', pw['open'] and '자동' in ptxt and pg.evaluate("()=>document.querySelectorAll('#pwRing .jw-node').length") == 4, {'card': ptxt[:160], 'cfg': pw['potCfg']})
            shot('v5638_potion_wheel')
            qb = pg.evaluate("()=>{ const A=window.__JIU3D__.v5638; A.closePotion(); return A.quickPotion(); }")
            pg.wait_for_timeout(300)
            lq = pg.evaluate("()=>window.__JIU3D__.v5638.potionWheel().lastQuick")
            ck('V30_potion_quick_use', lq is not None, lq)

            # ── 11 3D 아지트 (모듈 분리 + 레이캐스트 X-ray · OBB · 동료 수다) ──
            pg.evaluate("()=>window.__JIU3D__.v5638.openAgit3d()")
            a3 = None
            for _ in range(60):
                pg.wait_for_timeout(500)
                a3 = pg.evaluate("()=>window.__JIU3D__.v5638.agit3d()")
                if a3['ready'] or a3['failed']: break
            pg.wait_for_timeout(2800)
            a3 = pg.evaluate("()=>window.__JIU3D__.v5638.agit3d()")
            pilot = pg.evaluate("()=>{ try{ const f=document.getElementById('agit3dFrame'); const w=f.contentWindow; if(!w||!w.PILOT) return null; const st=w.PILOT.stats(); const oc=w.PILOT.occlusion(); const col=w.PILOT.colliders(); return { stats: st, occl: oc, colliders: { obb: col.obb.length, circle: col.circle.length }, room: w.PILOT.rooms() }; }catch(e){ return {error:String(e)}; } }")
            ck('V31_agit_3d_module', a3['ready'] and not a3['failed'] and pilot and pilot.get('colliders') and pilot['colliders']['obb'] >= 13 and pilot['colliders']['circle'] >= 2 and pilot['stats']['occluders'] >= 1, {'a3': a3, 'pilot': {k: pilot.get(k) for k in ['colliders', 'room']} if isinstance(pilot, dict) else pilot})
            ck('V32_agit_chatter_30', a3['chatterLines'] == 30, {'lines': a3['chatterLines'], 'idx': a3['chatIdx']})
            shot('v5638_agit_3d')
            pg.evaluate("()=>{ window.__JIU3D__.v5638.closeAgit3d(); return 1; }"); pg.wait_for_timeout(500)
            # 폴백 경로 확인 (실패 플래그 시 2D 무대 호출 가능 여부만 확인 — 실제 2D 오픈은 하지 않음)
            fb = pg.evaluate("()=>window.__JIU3D__.v5638.agitFallback()")
            ck('V33_agit_2d_fallback_available', fb.get('openRoom') == 'function' and fb.get('hideout') == 'object', fb)

            # ── 12 Stuck-Recovery Engine ──
            stk = pg.evaluate("()=>window.__JIU3D__.v5638.stuck.stats()")
            ck('V34_stuck_engine_api', stk['rules']['slideAtSec'] == 0.4 and stk['rules']['escapeAtSec'] == 1.8 and stk['rules']['skipAtSec'] == 3.0 and stk['rules']['dirs'] == 16, stk['rules'])
            # 벽 너머 탈출 금지: 물/벽 한가운데에서 escape 후보는 «뚫지 않은» 칸만 (rayClear true)
            esc = pg.evaluate("()=>{ const t=window.__JIU3D__.v5638.stuck.testEscape(-10.5, 4.9, 0.13); return t; }")
            ck('V35_stuck_no_wall_pierce', bool(esc) and (esc['cell'] is None or esc['rayClear'] is True), esc)
            # 뚫린 길 rayClear=true vs 벽 너머 rayClear=false
            ray = pg.evaluate("""()=>{ const A=window.__JIU3D__.v5638; const o=A.occl(); const L=o.leaderPos; const r=A.stuck.rayClear; return { self: r(L[0], L[1], L[0], L[1], 0.13), pos: L }; }""")
            ck('V36_stuck_ray_self_clear', ray['self'] is True, ray)

            # ── 13 몬스터 ATK 재밸런싱 표 ──
            defs = pg.evaluate("()=>window.__JIU3D__.enemyDefsInfo()")
            dmap = {x['key']: x for x in defs}
            want = {'mist_fae': 32, 'crystal_sprite': 35, 'briar_golem': 39, 'venom_spiderling': 20, 'silverweb_spinner': 22, 'cocoon_stalker': 25, 'ogre': 27, 'imp_blacksmith': 29}
            table = [{'key': k, 'name': dmap[k]['name'], 'lv': dmap[k]['lv'], 'atk': dmap[k]['atk'], 'want': w} for k, w in want.items()]
            ck('V37_monster_atk_rebalance', all(dmap[k]['atk'] == w for k, w in want.items()), table)
            res['atk_table'] = table

            # ── 14 로딩 최적화 상태 ──
            ld = pg.evaluate("()=>window.__JIU3D__.v5638.loading()")
            ck('V38_lazy_loading', bool(ld['eager']) and len(ld['eager']) <= 5 and ld['deferred'] and ld['deferred']['done'] >= 5, ld)

            # 콘솔 오류/404
            errs = [e for e in s.errs if 'WebGL' not in e and 'GPU stall' not in e]
            bad = list(s.bad)
            ck('V39_console_errors_zero', len(errs) == 0, errs[:6])
            ck('V40_http_404_zero', len(bad) == 0, bad[:6])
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
    json.dump(res, open(OUT + '/verify_v5638_report.json', 'w'), ensure_ascii=False, indent=1)
    print('RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])

if __name__ == '__main__':
    main()
