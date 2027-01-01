#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 — 🌨️ 백야의 설원 진입/이동/발자국/2911 개방/env_alive·포탈 검증 + 스샷"""
import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from harness5640 import sync_playwright, start_server, Session
import numpy as np
from PIL import Image

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_40/raw'
PORT = 8971
HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const b=document.getElementById('xrTravelHud'); if(b) b.style.opacity='0'; const x=document.getElementById('xrBanner'); if(x){x.hidden=true; x.innerHTML=''; x.classList.remove('on');} const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); } catch(e){} return 1; }"

def main():
    res = {'checks': []}
    def ck(name, ok, detail=None):
        res['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
        print(('PASS ' if ok else 'FAIL ') + name, '' if detail is None else str(detail)[:300], flush=True)
    # static facts
    wm = ROOT + '/assets/maps/winter_field_15x15/walkable_mask.png'; sm = ROOT + '/assets/maps/winter_field_15x15/shade_occl_mask.png'
    W = np.array(Image.open(wm).convert('L')); S = np.array(Image.open(sm).convert('L'))
    H, Wd = W.shape
    def at(u, v):
        x = min(Wd - 1, int(u * Wd)); y = min(H - 1, int(v * H)); return int(W[y, x]), int(S[y, x])
    import hashlib
    sha = hashlib.sha256(open(wm, 'rb').read()).hexdigest()[:16]
    ck('W01_mask_size_sha', (Wd, H) == (5760, 3240) and sha == 'e9f965af261bf0f2', {'size': [Wd, H], 'sha16': sha})
    ck('W02_spawn_portal_arrive_walk', at(0.27679, 0.97487) == (255, 0) and at(0.2619, 0.9995)[0] == 255 and at(0.2619, 0.968) == (255, 0), {'spawn': at(0.27679, 0.97487), 'portal': at(0.2619, 0.9995), 'arrive': at(0.2619, 0.968)})
    # 2911: rim ring & K3-K6 opened (walk 255 everywhere on rim ring radius 0.985..0.99)
    cx, cy, rx, ry = 0.4996, 0.3423, 0.3089, 0.3086   # plaza ellipse approx (mask uv) — sample ring
    ring_ok = 0; ring_n = 0; rim_blocked = 0
    import math
    cu, cv, ru, rv = 0.4996, 0.344, 0.3088, 0.3082
    pillar_deg = [210, 331, 180, 0, 148, 31]
    ring_in_ok = 0
    for k in range(72):
        a = k / 72 * math.pi * 2; deg = k * 5
        u = cu + math.cos(a) * ru * 0.985; v = cv + math.sin(a) * rv * 0.985
        ring_n += 1
        if at(u, v)[0] == 255: ring_ok += 1
        else:
            dd = min(abs(deg - p0) for p0 in pillar_deg); dd = min(dd, 360 - dd)
            if dd > 8: rim_blocked += 1                      # 기둥 6기 발밑(±8°) 외 차단 = 2911 위반
        u2 = cu + math.cos(a) * ru * 0.90; v2 = cv + math.sin(a) * rv * 0.90
        if at(u2, v2)[0] == 255: ring_in_ok += 1
    # 2911: 0.90R 72/72 개방 · 0.985R 차단은 모닥불 기둥 6기 발밑뿐(rim_blocked==0)
    ck('W03_ring_360_open', ring_in_ok == 72 and rim_blocked == 0 and ring_ok >= 60, {'ring_090R_walk255': f'{ring_in_ok}/72', 'ring_0985R_walk255': f'{ring_ok}/{ring_n}', 'nonpillar_blocked_deg': rim_blocked})
    ck('W04_plateau_walk_fraction', abs(float((W > 127).mean()) - 0.95676) < 0.002, round(float((W > 127).mean()), 4))
    ck('W05_invariant_overlap', int(((W == 0) & (S > 8)).sum()) == 0)
    tiles = len([f for f in os.listdir(ROOT + '/assets/maps/winter_field_15x15') if f.startswith('tile_r') and f.endswith('.webp')])
    ck('W06_tiles_225', tiles == 225, tiles)
    ck('W07_minimap', Image.open(ROOT + '/assets/maps/winter_field_15x15/minimap.jpg').size == (1024, 576))
    ck('W08_env_masks', Image.open(ROOT + '/assets/env_alive/winter_field_env_v1.png').size == (2048, 1152) and Image.open(ROOT + '/assets/env_alive/winter_field_snow_v1.png').size == (1024, 576))

    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        s = Session(p, port=PORT, viewport=(1280, 720))
        pg = s.pg
        try:
            s.boot('winter40')
            pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
            pg.evaluate("()=>{ try{ window.JIU_ENV_ALIVE.configure({ lite: false }); }catch(e){} return 1; }")
            pg.wait_for_timeout(500)
            pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')")
            pg.wait_for_timeout(3200)
            info = pg.evaluate("""()=>{ const A=window.__JIU3D__; const st=A.state; const M=(window.JIU_CONTINENT.maps.winter_field||{});
                return {map: st.map, meta: st.maskLoadInfo||null, bg: st.island.bg||null, spawn: M.spawn, zones: (M.zones||[]).map(z=>z.id), portals:(M.portals||[]).map(p=>p.id+'->'+p.target),
                  leader: A.leader? null : null, env: (typeof JIU_ENV_ALIVE!=='undefined')? JIU_ENV_ALIVE.info() : null,
                  winter: (typeof JIU_ENV_ALIVE!=='undefined'&&JIU_ENV_ALIVE.winterInfo)? JIU_ENV_ALIVE.winterInfo() : null,
                  tiles: (A.tileStreamInfo? A.tileStreamInfo() : null)}; }""")
            res['info'] = {k: info[k] for k in ['map', 'meta', 'portals', 'zones']}
            ck('W10_map_entered', info['map'] == 'winter_field')
            ck('W11_mask_loaded', bool(info['meta']) and abs(info['meta'].get('walkFrac', 0) - 0.9567) < 0.002, info['meta'])
            ck('W12_zones5_portal', len(info['zones']) == 5 and any(x.startswith('to_fairy_forest') for x in info['portals']), {'zones': info['zones'], 'portals': info['portals']})
            ck('W13_bg_affine', bool(info['bg']) and info['bg'].get('scaleX', 0) < 0.45, {k: info['bg'].get(k) for k in ['kx', 'bgW', 'bgH', 'scaleX']})

            # snow area walk → footprints / breath / snowfall
            pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.25, 0.55); } catch(e){} return 1; }")
            pg.wait_for_timeout(1600)
            pg.evaluate("()=>{ const A=window.__JIU3D__; const st=A.state; const M=window.JIU_CONTINENT.maps.winter_field; return 1; }")
            # walk right within snow (manual dest via world coords: use A.setManualDest with world x,z of uv 0.36,0.55)
            tgt = pg.evaluate("""()=>{ const A=window.__JIU3D__; const st=A.state; const b=st.island.bg; const bgW=b.bgW,bx=b.bx;
                 // world→uv: inverse via API not exposed; use leader pos & manual dest through uv helper if exists
                 return {has: typeof A.setManualDest, x: A.manualInfo? A.manualInfo().leader: null}; }""")
            res['leader'] = tgt
            moved = pg.evaluate("""()=>{ try { const A=window.__JIU3D__; const li=A.leaderPos? A.leaderPos() : (A.manualInfo? A.manualInfo().leader : null); return li; } catch(e){ return String(e); } }""")
            res['leaderPosAPI'] = moved
            # force walk: nudge leader gradually by manual dest in world coords derived from current pos (+2 wu x)
            for step in range(6):
                pg.evaluate("""()=>{ const A=window.__JIU3D__; const m=A.manualInfo(); const l=m.leader; if(!l) return 0; A.setManualDest(l.x + 1.1, l.z); return 1; }""")
                pg.wait_for_timeout(1200)
            wstat = pg.evaluate("()=>{ const A=window.__JIU3D__; const E=window.JIU_ENV_ALIVE; return {w: E.winterInfo? E.winterInfo():null, leader: A.manualInfo? A.manualInfo().leader : null, lite: E.info().lite, cur: E.info().cur, ready: E.info().ready}; }")
            res['winter'] = wstat
            ck('W20_env_ready_winter', wstat['cur'] == 'winter_field' and wstat['ready'] is True, {'cur': wstat['cur'], 'ready': wstat['ready']})
            ck('W21_snowgrid_ready', bool(wstat['w']['snowReady']) and wstat['w']['grid'] == [512, 288], wstat['w']['grid'])
            ck('W22_footprints_stamped', (wstat['w']['stats']['stamps'] or 0) > 0, wstat['w']['stats'])
            ck('W23_prints_alive_drawn', (wstat['w']['prints'] or 0) > 0 and ((wstat['w']['drawn'] or {}).get('prints') or 0) > 0, wstat['w'].get('drawn'))
            ck('W24_snowfall_2layer', ((wstat['w']['drawn'] or {}).get('snowflakes') or 0) > 150, wstat['w'].get('drawn'))
            pg.evaluate(HIDE); pg.wait_for_timeout(200)
            pg.screenshot(path=OUT + '/w_snow_walk.png', timeout=30000)
            # breath check over longer idle
            pg.wait_for_timeout(4500)
            wstat2 = pg.evaluate("()=>window.JIU_ENV_ALIVE.winterInfo()")
            ck('W25_breath_emitted', (wstat2['stats']['breaths'] or 0) > 0, wstat2['stats'])
            pg.evaluate(HIDE); pg.screenshot(path=OUT + '/w_snow_idle.png', timeout=30000)
            # portal: teleport near bottom portal, arm, walk down
            pg.evaluate("()=>{ try { window.__JIU3D__.v5639.teleportUV(0.2619, 0.965); } catch(e){} return 1; }")
            pg.wait_for_timeout(1200)
            pg.evaluate("()=>{ window.__JIU3D__.state.contPortalArmed = true; window.__JIU3D__.state.contPortalCd = 0; return 1; }")
            for step in range(5):
                pg.evaluate("""()=>{ const A=window.__JIU3D__; const l=A.manualInfo().leader; if(l) A.setManualDest(l.x, l.z + 0.5); return 1; }""")
                pg.wait_for_timeout(700)
                m = pg.evaluate("()=>window.__JIU3D__.state.map")
                if m != 'winter_field': break
            pg.wait_for_timeout(1200)
            aft = pg.evaluate("()=>{ const A=window.__JIU3D__; const m=A.manualInfo(); return {map: A.state.map, leader: m?m.leader:null, lastAr: A.state.lastContArrive||null, z: (window.JIU_CONTINENT.maps.fairy_forest.portals||[]).map(p=>p.id)}; }")
            res['after_portal'] = aft
            ck('W30_portal_to_fairy', aft['map'] == 'fairy_forest', aft)
            ck('W31_fairy_has_to_winter', 'to_winter_field' in aft['z'], aft['z'])
            res['errs'] = s.errs[:12]; res['bad'] = s.bad[:12]
            ck('W40_console_0', len(s.errs) == 0, s.errs[:4])
            ck('W41_http404_0', len(s.bad) == 0, s.bad[:4])
        finally:
            s.close(); httpd.shutdown()
    json.dump(res, open(HERE + '/verify_winter_report.json', 'w'), ensure_ascii=False, indent=1)
    n = sum(1 for c in res['checks'] if c['ok'])
    print(f'WINTER {n}/{len(res["checks"])} PASS')

if __name__ == '__main__':
    main()
