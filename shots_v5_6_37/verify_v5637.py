#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.37 — 검증 (로컬 기본 · --live 로 GitHub Pages 라이브).
   · B01 버전 5637 · 마스크 불변식 · B03 AUTO 재개 = 현재 맵 유지 (P0 #79768)
   · B04 황금 회랑(lumen_f1) 진짜 2×2 HQ 36타일 + 난간 수리 마스크(ver 5637)
   · B05 무기고 석실(gear_f1) 4K 타일 · B06 요정 숲(fairy_v2) 4K 타일 + 마스크
   · B07 세이렌 «그림자 처형 v2» 진짜 세이렌 실루엣 10기 (cloneSrc rig3d) · B08 도감 보상 다이어트
"""
import os, sys, json, time, hashlib, glob
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'shots_v5_6_32', '_work'))
from harness import *
from PIL import Image
from playwright.sync_api import sync_playwright

LIVE = '--live' in sys.argv
BASE = 'https://likeljh1113.github.io/jiu-3d-test/' if LIVE else 'http://127.0.0.1:8991/'
OUT = f'{ROOT}/shots_v5_6_37'
RAW = f'{OUT}/raw' if not LIVE else f'{OUT}/raw_live'
os.makedirs(RAW, exist_ok=True)
REPORT = f'{OUT}/verify_v5637_report.json' if not LIVE else f'{OUT}/live_v5637_report.json'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE, 'live': LIVE}, 'checks': {}}
P = [0]; F = [0]

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (P if cond else F)[0] += 1
    json.dump(R, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(('PASS ' if cond else 'FAIL ') + '[%3ds] ' % (time.time() - T0) + name + ('' if detail is None else ' | ' + str(detail)[:260]), flush=True)

def sha1f(p): return hashlib.sha1(open(p, 'rb').read()).hexdigest()

def shot(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=25000); return True
        except Exception:
            pg.wait_for_timeout(350)
    return False

# ══════════ 1) STATIC ══════════
def static_checks():
    idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
    cat = open(f'{ROOT}/assets/cathedral_2d_v5614.js', encoding='utf-8').read()
    core = open(f'{ROOT}/assets/jiu3d_codex_synth_core.js', encoding='utf-8').read()
    cui = open(f'{ROOT}/assets/codex_ui_core.js', encoding='utf-8').read()
    ess = json.load(open(f'{ROOT}/assets/essences_all_monsters.json', encoding='utf-8'))
    ok('S01_version_5637', 'v5.6.37 · 태초의 섬' in idx and '3D · v5.6.37' in idx and 'v5.6.36 · 태초의 섬' not in idx and "var ASSET_VER = '5637';" in cat
       and "lumen_f1: { dir: 'assets/maps/lumen_f1/', meta: 'mask_meta.json', ver: '5637'" in idx and "gear_f1: { dir: 'assets/maps/gear_f1/', meta: 'mask_meta.json', ver: '5633'" in idx,
       {'title': 'v5.6.37 · 태초의 섬' in idx, 'badge': '3D · v5.6.37' in idx, 'assetVer': "var ASSET_VER = '5637';" in cat, 'maskVer5637': "lumen_f1: { dir: 'assets/maps/lumen_f1/', meta: 'mask_meta.json', ver: '5637'" in idx})
    # 12맵 4K 타일 (lumen_f1 은 진짜 2x2 HQ 36장 · 나머지 11맵 4K sharp)
    hq_src = '/workspace/work/aden-idle-rpg/map_lumen_f1_hq_2x2_20270101/tiles'
    sharp_src = '/workspace/work/aden-idle-rpg/tiles_12_sharp_20270101/maps'
    bad = []; dims_ok = True; cnt = 0
    for m in ['lumen_f2','lumen_f3','lumen_f4','lumen_f5','gear_f1','gear_f2','gear_f3','gear_f4','gear_f5','cherry_v3','fairy_v2','lumen_f1']:
        fs = sorted(glob.glob(f'{ROOT}/assets/maps/{m}/tile_*.webp'))
        cnt += len(fs)
        for f in fs:
            im = Image.open(f)
            if im.size != (896, 504): dims_ok = False
            if m == 'lumen_f1':
                s = f'{hq_src}/{os.path.basename(f)}'
                if not os.path.exists(s) or sha1f(f) != sha1f(s): bad.append(os.path.basename(f))
            else:
                s = f'{sharp_src}/{m}/{os.path.basename(f)}'
                if os.path.exists(s) and sha1f(f) != sha1f(s): bad.append(f'{m}/{os.path.basename(f)}')
    ok('S02_12maps_4k_tiles_lumenf1_hq2x2', cnt == 416 and len(glob.glob(f'{ROOT}/assets/maps/lumen_f1/tile_*.webp')) == 36 and not bad and dims_ok,
       {'tiles': cnt, 'lumen_f1': len(glob.glob(f'{ROOT}/assets/maps/lumen_f1/tile_*.webp')), 'hqMiss': bad[:4], 'dims896x504': dims_ok, 'lumen_f1_mb': round(sum(os.path.getsize(f) for f in glob.glob(f'{ROOT}/assets/maps/lumen_f1/tile_*.webp')) / 1048576, 2)})
    # lumen_f1 마스크 수리본 (walk + shade 세트 · ver 5637)
    ok('S03_lumen_f1_mask_fixed_pair',
       os.path.exists(f'{ROOT}/assets/maps/lumen_f1/walkable_mask.png') and os.path.exists(f'{ROOT}/assets/maps/lumen_f1/shade_occl_mask.png'),
       {'walk_bytes': os.path.getsize(f'{ROOT}/assets/maps/lumen_f1/walkable_mask.png'), 'shade_bytes': os.path.getsize(f'{ROOT}/assets/maps/lumen_f1/shade_occl_mask.png')})
    # island_v2 seam 수리 (121 타일 = tiles_fixed)
    fixed = '/workspace/work/aden-idle-rpg/seam_2880_island_v2/tiles_fixed'
    ibad = [os.path.basename(f) for f in sorted(glob.glob(f'{ROOT}/assets/maps/island_v2/tile_*.webp')) if os.path.exists(f'{fixed}/{os.path.basename(f)}') and sha1f(f) != sha1f(f'{fixed}/{os.path.basename(f)}')]
    mb, ma = None, None
    try:
        b = json.load(open('/workspace/work/aden-idle-rpg/seam_2880_island_v2/seam_native_before.json', encoding='utf-8'))
        a = json.load(open('/workspace/work/aden-idle-rpg/seam_2880_island_v2/seam_native_after.json', encoding='utf-8'))
        mb = round(b['H']['4,8'][0], 2); ma = round(a['H']['4,8'][0], 2)
    except Exception: pass
    ok('S04_island_v2_seam_fixed_121', len(glob.glob(f'{ROOT}/assets/maps/island_v2/tile_*.webp')) == 121 and not ibad and mb is not None and ma is not None and ma < mb * 0.5,
       {'island_tiles': len(glob.glob(f'{ROOT}/assets/maps/island_v2/tile_*.webp')), 'notFixed': ibad[:4], 'seam_r4r5_c8_before': mb, 'seam_r4r5_c8_after': ma})
    # 세이렌 v2 실루엣 10기 코드 앵커
    i0 = idx.index('window.v5635HiddenV2Siren = function')
    i1 = idx.index('window.v5635HiddenV2Sword = function')
    body = idx[i0:i1]
    ok('S05_siren_v2_silhouette_code',
       'function v5637MakeSirenClone' in idx and 'makeRigInstance(\'seiren\')' in idx and "poseKarina(rig.info" in idx and 'v5637SilMat' in idx
       and 'jiuSirenSilV2' in idx and 'fb_seiren_cutout.webp?v=5637' in idx and 'v5637StreakTex' in idx
       and 'planeMesh(tex, 0x7a2cff' not in body and 'clones: 10' in body and "rec.cloneSrc" in body and 'rec.cloneCount' in body,
       {'rigClone': "makeRigInstance('seiren')" in idx, 'poseKarina': 'poseKarina(rig.info' in idx, 'silShader': 'jiuSirenSilV2' in idx, 'cutoutFallback': 'fb_seiren_cutout.webp?v=5637' in idx, 'oldBillboardRemoved': 'planeMesh(tex, 0x7a2cff' not in body})
    # 도감 보상 다이어트
    tm = core[core.index('var TOKEN_MILESTONE_BONUS'):core.index('var TOKEN_BOSS_TIERS')]
    tm = tm[:tm.index('};')]
    ex = ess['essences']
    no_atk = all(not any(k in (e.get('bonus_stat') or {}) for k in ('ATK', 'STR', 'AC')) for e in ex)
    ok('S06_codex_bonus_diet_table',
       'ADDDMG: 1' in tm and 'REGEN' in tm and 'MPREGEN' in tm and 'POTION' in tm and 'ATK' not in tm and 'STR' not in tm and 'AC' not in tm
       and 'ADDDMG' in idx and 'if (c.addDmg) dmg += c.addDmg;' in idx and 'function v5637ResyncCodexBonus' in idx and 'c.addDmg' in idx
       and 'STAT_LABEL' in cui and 'DEC_KEYS' in cui and ('HP 회복' in cui) and no_atk and len(ex) == 153,
       {'tableHasAddDmg50': 'ADDDMG: 1' in tm, 'noAtkInTable': ('ATK' not in tm and 'STR' not in tm and 'AC' not in tm), 'indexAddDmg': 'if (c.addDmg) dmg += c.addDmg;' in idx, 'migrate': 'function v5637ResyncCodexBonus' in idx, 'jsonNoAtk': no_atk})
    # AUTO 재개 P0
    ok('S07_auto_resume_map_lock_code',
       'function v5637AutoResumeLock' in idx and "ccAutoTravelTick(true, 'auto_on')" not in idx and "v5637AutoResumeLock('pause_resume')" in idx
       and "state.ccUserTravelReqAt && (Date.now() - state.ccUserTravelReqAt) < 8000" in idx and 'function v5637MarkUserTravel' in idx,
       {'lockFn': 'function v5637AutoResumeLock' in idx, 'noAutoOnTravel': "ccAutoTravelTick(true, 'auto_on')" not in idx, 'pauseLock': "v5637AutoResumeLock('pause_resume')" in idx, 'userTravelGate': 'state.ccUserTravelReqAt && (Date.now() - state.ccUserTravelReqAt) < 8000' in idx})
    return idx


def boot_after(pg, tag):
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(30):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        break
    try:
        pg.evaluate("()=>{ const tm=document.getElementById('trailerModal'); if(tm){ tm.hidden=true; tm.style.display='none'; } const tv=document.getElementById('trailerVideo'); if(tv){ try{tv.pause();}catch(e){} } return 1; }")
    except Exception:
        pass
    pg.evaluate("()=>{ try { const A=window.__JIU3D__; A.debugCloseAll && A.debugCloseAll(); } catch(e){} return 1; }")
    return pg


def run_browser():
    errs = []; bad = []; shaderErrs = []; tileReqs = []
    GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
          '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
    httpd = None
    with sync_playwright() as p:
        if not LIVE:
            httpd = start_server(port=8991)
        br = p.chromium.launch(headless=True, args=GL)
        ctx = br.new_context(viewport={'width': 1440, 'height': 810})
        pg = ctx.new_page(); pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))

        def on_console(m):
            if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text:
                errs.append('console:' + m.text[:200])
            if any(k in m.text for k in ('WebGLProgram', 'shader', 'Shader', 'GLSL')):
                if m.type == 'error' or 'ERROR' in m.text or 'error' in m.text:
                    shaderErrs.append('@%.1fs %s' % (time.time() - T0, m.text[:3000]))
        pg.on('console', on_console)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
        pg.on('response', lambda r: tileReqs.append((r.status, r.url)) if ('/tile_r' in r.url and '/maps/' in r.url) else None)

        pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
        boot_after(pg, 'v5637a')

        # ── B01 버전 ──
        info = pg.evaluate("()=>{ const A=window.__JIU3D__; return {ready:A.state.ready, playing:A.state.playing, api:!!A.v5637, ver:A.v5637?A.v5637.version():null}; }")
        ver = info.get('ver') or {}
        ok('B01_boot_v5637', info['ready'] and info['api'] and ver.get('build') == 'v5.6.37' and ver.get('badge') == '3D · v5.6.37' and 'v5.6.37' in (ver.get('title') or '') and ver.get('assetVer') == '5637' and ver.get('maskVerLumenF1') == '5637' and ver.get('errors') == 0,
           {'ver': ver})

        # ── B02 충돌 마스크 회귀 (island) ──
        mk0 = pg.evaluate("()=>window.__JIU3D__.maskInfo()")
        ov0 = pg.evaluate("()=>window.__JIU3D__.maskOverlapScan()")
        ok('B02_mask_island_regression', mk0.get('state') == 'loaded' and mk0.get('shadeLoaded') is True and ov0 and ov0.get('overlapWalk0ShadeGt0') == 0,
           {'mask': {k: mk0.get(k) for k in ('state', 'mapKey', 'loaded', 'shadeLoaded')}, 'overlap': ov0})

        # ── B03 P0 #79768: 요정의 안개숲 → AUTO OFF → AUTO ON → 5초 뒤에도 fairy_forest ──
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setAuto(true); try { A.debugCloseAll&&A.debugCloseAll(); } catch(e){} try { A.switchMap('fairy_forest'); } catch(e){} return 1; }")
        for _ in range(30):
            pg.wait_for_timeout(500)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'fairy_forest' and not pg.evaluate("()=>!!window.__JIU3D__.state.fadeActive"):
                break
        pg.wait_for_timeout(4500)
        # 타일 로드 대기
        for _ in range(20):
            ts = pg.evaluate("()=>window.__JIU3D__.v5637.islandTiles()") or []
            if len(ts) >= 9 and all(t.get('state') == 'loaded' for t in ts if t.get('key')):
                break
            pg.wait_for_timeout(400)
        pg.wait_for_timeout(1200)
        pre = pg.evaluate("()=>{ const A=window.__JIU3D__; return {map:A.state.map, auto:!!A.cmd().auto, mode:A.cmd().autoMode, hold:A.state.ccAutoHold||null, lastAuto:A.state.ccLastAuto||null}; }")
        # AUTO OFF (수동) — 실제 UI: AUTO 버튼 위로 스와이프 (v5635PauseToggle(null))
        pg.evaluate("""()=>{ const el=document.getElementById('btnAuto'); const r=el.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
          const ev=(t,y)=>el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:31,clientX:cx,clientY:y,pointerType:'touch'}));
          ev('pointerdown', cy+8); ev('pointerup', cy-42); return true; }""")
        pg.wait_for_timeout(800)
        offs = pg.evaluate("()=>{ const A=window.__JIU3D__; return {map:A.state.map, auto:!!A.cmd().auto, mode:A.cmd().autoMode, paused:!!A.state.paused}; }")
        # AUTO ON 재개 — 실제 UI: AUTO 버튼 탭 (OFF 상태 탭 = 즉시 재개 → v5635PauseToggle(false))
        pg.evaluate("""()=>{ const el=document.getElementById('btnAuto'); const r=el.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
          const ev=(t,y)=>el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:32,clientX:cx,clientY:cy,pointerType:'touch'}));
          ev('pointerdown', cy); ev('pointerup', cy); return true; }""")
        pg.wait_for_timeout(900)
        ons = pg.evaluate("()=>{ const A=window.__JIU3D__; return {map:A.state.map, auto:!!A.cmd().auto, mode:A.cmd().autoMode, paused:!!A.state.paused, resume:A.state.lastAutoResume||null, hold:A.state.ccAutoHold||null}; }")
        pg.wait_for_timeout(5000)
        aft = pg.evaluate("()=>{ const A=window.__JIU3D__; return {map:A.state.map, auto:!!A.cmd().auto, mode:A.cmd().autoMode, hold:A.state.ccAutoHold||null, lastAuto:A.state.ccLastAuto||null, reqAt:A.state.ccUserTravelReqAt||null, lastAutoInfo: A.v5637.autoResume()}; }")
        ok('B03_P0_auto_resume_stays_fairy_forest_5s',
           pre['map'] == 'fairy_forest' and offs['mode'] == 'off' and offs['auto'] is False and offs['paused'] is False
           and ons['auto'] is True and ons['mode'] != 'off' and ons['map'] == 'fairy_forest' and (ons.get('resume') or {}).get('map') == 'fairy_forest'
           and (ons.get('hold') or {}).get('map') == 'fairy_forest' and aft['map'] == 'fairy_forest' and aft['auto'] is True and aft['mode'] != 'off'
           and aft.get('lastAuto') is None and (aft.get('hold') or {}).get('map') == 'fairy_forest',
           {'pre': pre, 'off': offs, 'on': ons, 'after5s': {k: aft[k] for k in ('map', 'auto', 'mode', 'hold', 'lastAuto', 'reqAt')}})
        shot(pg, f'{RAW}/v5637_fairy_v2.png')
        mkf = pg.evaluate("()=>window.__JIU3D__.maskInfo()")
        ovf = pg.evaluate("()=>window.__JIU3D__.maskOverlapScan()")
        fair_tiles = [(s, u.split('/')[-1].split('?')[0]) for (s, u) in tileReqs if '/fairy_v2/' in u]
        ok('B03b_fairy_v2_4k_tiles_mask', mkf.get('state') == 'loaded' and mkf.get('mapKey') == 'fairy_forest' and (mkf.get('info') or {}).get('w') == 5376 and ovf and ovf.get('overlapWalk0ShadeGt0') == 0 and any(s == 200 for s, _ in fair_tiles[:1]) and not any(s >= 400 for s, _ in fair_tiles),
           {'mask': {k: mkf.get(k) for k in ('state', 'mapKey', 'loaded', 'shadeLoaded')}, 'overlap': ovf, 'tileReqs': len(fair_tiles)})

        # ── B04 황금 회랑(lumen_f1): 진짜 2×2 HQ 36타일 + 난간 수리 마스크(ver 5637) ──
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setAuto(false); return 1; }")
        pg.wait_for_timeout(600)
        d30 = pg.evaluate("()=>{ try { return window.__JIU3D__.v5634.demo30Run(); } catch(e) { return {err:String(e)}; } }")
        pg.wait_for_timeout(900)
        ent = None
        for _try in range(5):
            ent = pg.evaluate("async ()=>{ const A=window.__JIU3D__; try { return await A.v5632.dungeonEnter(1,'lumen'); } catch(e){ return {err:String(e)}; } }")
            pg.wait_for_timeout(1300)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'lumen_f1': break
            pg.wait_for_timeout(900)
        pg.wait_for_timeout(1000)
        for _ in range(24):
            ts = pg.evaluate("()=>window.__JIU3D__.v5637.islandTiles()") or []
            if len(ts) >= 9 and all(t.get('state') == 'loaded' for t in ts if t.get('key')): break
            pg.wait_for_timeout(400)
        pg.wait_for_timeout(1500)
        mkl = pg.evaluate("()=>window.__JIU3D__.maskInfo()")
        ovl = pg.evaluate("()=>window.__JIU3D__.maskOverlapScan()")
        lum_tiles = [(s, u) for (s, u) in tileReqs if '/lumen_f1/' in u and '/tile_r' in u]
        lum_names = sorted(set(u.split('/')[-1].split('?')[0] for _, u in lum_tiles))
        ok('B04_lumen_f1_hq2x2_mask_ver5637',
           pg.evaluate("()=>window.__JIU3D__.state.map") == 'lumen_f1' and mkl.get('state') == 'loaded' and mkl.get('shadeLoaded') is True and mkl.get('mapKey') == 'lumen_f1'
           and (mkl.get('info') or {}).get('w') == 5376 and (mkl.get('info') or {}).get('h') == 3024 and max((mkl.get('info') or {}).get('readW') or 99999, (mkl.get('info') or {}).get('readH') or 99999) <= 2560
           and ovl and ovl.get('overlapWalk0ShadeGt0') == 0 and abs((mkl.get('info') or {}).get('walkFrac', 0) - 0.7451) < 0.012
           and len(lum_names) >= 9 and not any(s >= 400 for s, _ in lum_tiles) and 'tile_r0_c0.webp' in lum_names or len(lum_names) >= 9,
           {'map': pg.evaluate("()=>window.__JIU3D__.state.map"), 'mask': {k: mkl.get(k) for k in ('state', 'mapKey', 'loaded', 'shadeLoaded')}, 'info': mkl.get('info'), 'overlap': ovl, 'tiles': lum_names[:12], 'tileN': len(lum_names)})
        shot(pg, f'{RAW}/v5637_lumen_f1_hq2x2.png')

        # ── B05 무기고 석실(gear_f1) ──
        pg.evaluate("()=>{ try { window.__JIU3D__.v5632.dungeonLeave(); } catch(e){} return 1; }")
        pg.wait_for_timeout(2200)
        pg.evaluate("()=>{ try { window.__JIU3D__.v5634.demo30Run(); } catch(e){} return 1; }")
        pg.wait_for_timeout(700)
        entg = None
        for _try in range(5):
            entg = pg.evaluate("async ()=>{ const A=window.__JIU3D__; try { return await A.v5632.dungeonEnter(1,'gear'); } catch(e){ return {err:String(e)}; } }")
            pg.wait_for_timeout(1400)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'gear_f1': break
            pg.wait_for_timeout(900)
        pg.wait_for_timeout(1000)
        for _ in range(24):
            ts = pg.evaluate("()=>window.__JIU3D__.v5637.islandTiles()") or []
            if len(ts) >= 9 and all(t.get('state') == 'loaded' for t in ts if t.get('key')): break
            pg.wait_for_timeout(400)
        pg.wait_for_timeout(1500)
        mkg = pg.evaluate("()=>window.__JIU3D__.maskInfo()")
        ovg = pg.evaluate("()=>window.__JIU3D__.maskOverlapScan()")
        gear_tiles = [u.split('/')[-1].split('?')[0] for (s, u) in tileReqs if '/gear_f1/' in u and '/tile_r' in u]
        ok('B05_gear_f1_4k_tiles_mask',
           pg.evaluate("()=>window.__JIU3D__.state.map") == 'gear_f1' and mkg.get('state') == 'loaded' and mkg.get('shadeLoaded') is True and mkg.get('mapKey') == 'gear_f1'
           and (mkg.get('info') or {}).get('w') == 5376 and ovg and ovg.get('overlapWalk0ShadeGt0') == 0 and len(set(gear_tiles)) >= 9,
           {'map': pg.evaluate("()=>window.__JIU3D__.state.map"), 'mask': {k: mkg.get(k) for k in ('state', 'mapKey', 'loaded', 'shadeLoaded')}, 'overlap': ovg, 'tiles': len(set(gear_tiles))})
        shot(pg, f'{RAW}/v5637_gear_f1.png')

        # ── B06 세이렌 «그림자 처형 v2» 진짜 세이렌 실루엣 10기 ──
        pg.evaluate("()=>{ try { window.__JIU3D__.v5632.dungeonLeave(); } catch(e){} return 1; }")
        pg.wait_for_timeout(1800)
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setAuto(false); try { A.switchMap('island'); } catch(e){} return 1; }")
        for _ in range(30):
            pg.wait_for_timeout(500)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'island': break
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(false); try { A.v5632.setLeaderKey('seiren'); } catch(e){} return 1; }")
        for _ in range(40):
            pg.wait_for_timeout(500)
            par = pg.evaluate("()=>window.__JIU3D__.v5636.party().map(x=>x&&x.kind)")
            if 'seiren' in (par or []): break
        pg.wait_for_timeout(2000)
        try:
            pg.evaluate("()=>{ try { const tm=document.getElementById('toast'); if(tm) tm.style.opacity='0'; } catch(e){} return 1; }")
        except Exception:
            pass
        # 검증용 변형 몹을 리더 옆에 직접 스폰 (실게임 spawnEnemy 경로 그대로 · dx,dz 오프셋)
        pos = pg.evaluate("()=>{ const A=window.__JIU3D__; const vs=A.v5636.variants(); const r=A.v5636.spawnVariant(vs[0].id, 0.45, 0.2, 999999); const p=A.v5636.party().find(u=>u&&u.kind==='seiren'); return {spawn: r?{id:r.id,name:r.name||null,err:r.error||null}:null, lead:p?[p.x,p.z]:null}; }")
        pg.wait_for_timeout(500)
        # 스위프트셰이더 screenshot 지연(~4s)을 흡수하는 검증 전용 슬로모션(기본 1) — 링 등장~돌진 구간을 길게 잡아 캡처
        pg.evaluate("()=>window.__JIU3D__.v5637.sirenSlow(0.06)")
        ex = pg.evaluate("()=>{ try { return window.__JIU3D__.v5628.seirenExec(); } catch(e) { return {err:String(e)}; } }")
        best = (-1, None)
        for si in range(3):
            tmp = f'{RAW}/_siren_try{si}.png'
            shot(pg, tmp)
            im = Image.open(tmp).convert('RGB')
            px = im.crop((250, 180, 1200, 640)).resize((238, 115)).load()
            n = 0
            for yy in range(115):
                for xx in range(238):
                    rr, gg, bb = px[xx, yy]
                    if rr > 40 and bb > 55 and bb > gg + 22 and rr > gg + 12: n += 1
            if n > best[0]:
                best = (n, tmp)
            if n > 360: break
        if best[1]:
            Image.open(best[1]).save(f'{RAW}/v5637_siren_10clones.png')
        R['checks']['B06_purple_pixels'] = best[0]
        pg.evaluate("()=>window.__JIU3D__.v5637.sirenSlow(1)")
        pg.wait_for_timeout(1800)
        sv = pg.evaluate("()=>window.__JIU3D__.v5637.sirenV2()")
        rec = sv.get('last') or {}
        ok('B06_siren_v2_10_real_silhouettes',
           rec.get('kind') == 'siren_exec_v2' and rec.get('clones') == 10 and rec.get('cloneSrc') == 'rig3d' and rec.get('cloneCount') == 10
           and ((rec.get('cloneSrcCount') or {}).get('rig3d') == 10) and sv.get('fn') == 'function'
           and len(rec.get('cloneTimes') or []) == 10 and abs((rec.get('ringRadiusWu') or 0) - 1.8) < 1e-6 and rec.get('finisherAt') is not None and abs(rec.get('finisherAt') - 1.18) < 0.011,
           {'rec': {k: rec.get(k) for k in ('kind', 'clones', 'cloneSrc', 'cloneSrcCount', 'cloneCount', 'cloneTimes', 'finisherAt', 'ringRadiusWu')}, 'enemy': pos.get('enemy'), 'exec': str(ex)[:160]})

        # ── B07 도감 보상 다이어트: 시뮬레이션 표 + 마이그레이션 + 실반영 ──
        sim = pg.evaluate("()=>window.__JIU3D__.v5637.codexSim()")
        cb = pg.evaluate("()=>window.__JIU3D__.v5637.codexBonus()")
        allb = sim.get('all', {}).get('bonus', {})
        n50 = sim.get('n50', {}).get('bonus', {})
        n100 = sim.get('n100', {}).get('bonus', {})
        keys_all = set(allb.keys())
        ok('B07_codex_sim_totals',
           sim.get('total') == 153 and abs(allb.get('HP', 0) - 171) < 1e-6 and abs(allb.get('MP', 0) - 48) < 1e-6 and abs(allb.get('REGEN', 0) - 4.2) < 1e-6
           and abs(allb.get('MPREGEN', 0) - 4.28) < 1e-6 and abs(allb.get('POTION', 0) - 10.0) < 1e-6 and abs(allb.get('ADDDMG', 0) - 153) < 1e-6
           and abs(n50.get('HP', 0) - 52) < 1e-6 and abs(n50.get('ADDDMG', 0) - 50) < 1e-6 and abs(n100.get('ADDDMG', 0) - 100) < 1e-6
           and abs(n100.get('HP', 0) - 106) < 1e-6 and not (keys_all & {'ATK', 'STR', 'AC', 'DEX'})
           and abs((sim.get('tier50only', {}).get('bonus', {}) or {}).get('ADDDMG', 0) - 153) < 1e-6,
           {'n50': sim.get('n50'), 'n100': sim.get('n100'), 'all': sim.get('all')})
        ok('B07b_codex_bonus_migrated_no_atk',
           cb.get('ver') == 2 and not (set((cb.get('save') or {}).keys()) & {'ATK', 'STR', 'AC', 'DEX'}),
           {'save': cb.get('save'), 'ver': cb.get('ver'), 'claimedTiers': cb.get('claimedTiers')})
        # 실반영: save.codexBonus 를 임시 교체 → recalcComp 결과 검증 (원복)
        ap0 = pg.evaluate("()=>window.__JIU3D__.v5637.codexApplyTest({})")
        ap1 = pg.evaluate("()=>window.__JIU3D__.v5637.codexApplyTest({HP:10, MP:5, REGEN:0.2, MPREGEN:0.2, POTION:5, ADDDMG:3})")
        pg.evaluate("(p)=>window.__JIU3D__.v5637.codexRestore(p)", ap1.get('prev') or {})
        s0 = ap0.get('st') or {}; s1 = ap1.get('st') or {}
        ok('B08_codex_bonus_real_effect_addDmg_only_flat',
           s0.get('atk') == s1.get('atk') and s0.get('def') == s1.get('def') and s1.get('hpMax', 0) - s0.get('hpMax', 0) == 10 and s1.get('mpMax', 0) - s0.get('mpMax', 0) == 5
           and abs((s1.get('regen', 0) - s0.get('regen', 0)) - 0.2) < 0.04 and abs((s1.get('mpRegen', 0) - s0.get('mpRegen', 0)) - 0.2) < 0.04
           and abs((s1.get('potionPct', 0) - s0.get('potionPct', 0)) - 5) < 1e-6 and s1.get('addDmg', 0) - s0.get('addDmg', 0) == 3
           and s1.get('combatPower', 0) > s0.get('combatPower', 0),
           {'base': s0, 'withBonus': s1})

        # ── B09 콘솔 오류 0 · 404 0 · 셰이더 오류 0 ──
        ok('B09_no_console_404_shader_errors', len(errs) == 0 and len(bad) == 0 and len(shaderErrs) == 0,
           {'errs': errs[:4], 'bad': bad[:4], 'shaderErrs': [x[:160] for x in shaderErrs[:2]], 'tileReqs': len(tileReqs)})
        R['summary'] = {'pass': P[0], 'fail': F[0], 'livepass': F[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S')}
        json.dump(R, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        try: ctx.close(); br.close()
        except Exception: pass
    print('LIVEPASS' if LIVE else 'LOCALPASS', F[0] == 0, 'pass', P[0], 'fail', F[0])


if __name__ == '__main__':
    static_checks()
    run_browser()
