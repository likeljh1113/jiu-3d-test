#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.23 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_23'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:360])), flush=True)


def fetch(url, timeout=40):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# 1) Pages 전파 대기 (최대 240초)
idx_b = None; served_sha = None
for i in range(80):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.23' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5623_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# 2) 자산 200 체크
assets = [
    'assets/seiren_h35_opt.glb', 'assets/lighthouse_keeper_h35_opt.glb', 'assets/bugbear_warlord_h35_opt.glb', 'assets/skeleton_lancer_h35_opt.glb',
    'assets/mist_fae_h35_opt.glb', 'assets/crystal_sprite_h35_opt.glb', 'assets/briar_golem_h35_opt.glb', 'assets/grove_warden_h35_opt.glb',
    'assets/weapons/dagger_opt.glb', 'assets/weapons/spear_opt.glb', 'assets/hd/seiren_basecolor_hd.webp', 'assets/hd/manifest.json',
    'assets/maps/gateway_v4/walkable_mask.png', 'assets/maps/gateway_v4/shade_occl_mask.png', 'assets/maps/gateway_v4/tile_r9_c0.webp',
    'assets/maps/island_v2/walkable_mask.png', 'assets/maps/fairy_v2/walkable_mask.png', 'assets/maps/silver_v4/walkable_mask.png',
    'shots_v5_6_23/v5_6_23_board.png', 'shots_v5_6_23/v5623_verify_report.json', 'shots_v5_6_23/gateway_xray_v5623_report.json', 'names_800.json',
]
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a)
        sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_23/v5_6_23_board.png')})

# 3) 변경 자산 sha 일치
sha_list = ['assets/seiren_h35_opt.glb', 'assets/lighthouse_keeper_h35_opt.glb', 'assets/bugbear_warlord_h35_opt.glb', 'assets/skeleton_lancer_h35_opt.glb',
            'assets/mist_fae_h35_opt.glb', 'assets/crystal_sprite_h35_opt.glb', 'assets/briar_golem_h35_opt.glb', 'assets/grove_warden_h35_opt.glb',
            'assets/hd/seiren_basecolor_hd.webp', 'assets/maps/gateway_v4/walkable_mask.png', 'assets/maps/gateway_v4/shade_occl_mask.png']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel)
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest()
        ss = hashlib.sha1(b).hexdigest()
        sha_res[rel] = {'match': ls == ss, 'live': ss[:12], 'local': ls[:12]}
        sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = {'err': str(e)[:80]}; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# 4) 슬림 확인 — 이전 shots 제거
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_22/v5_6_22_board.png', 'shots_v5_6_22/raw/seiren_after_front.png', 'shots_v5_6_21/v5_6_21_board.png']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

# 5) 라이브 브라우저 — 부팅 · v5623 API · 세이렌 역수 · 신규 7종 · 서단 대교 마스크 실측
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    ctx.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, savedAt:Date.now()}))); }catch(e){}")
    pg = ctx.new_page(); pg.set_default_timeout(180000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    try:
        pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live')
        pg.wait_for_timeout(500)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(1600)
        _stable = 0
        for _sk in range(40):
            st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300); _stable = 0; continue
            if st.get('playing'):
                _stable += 1
                if _stable >= 8: break
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(600)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn&&A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(600)
        pg.evaluate("window.__JIU3D__.setGalleryChar('seiren')")
        pg.wait_for_function("() => window.__JIU3D__.state.loaded.seiren === true && window.__JIU3D__.state.galleryChar === 'seiren'", timeout=60000)
        pg.wait_for_timeout(1500)
        live = pg.evaluate("""(()=>{const A=window.__JIU3D__; const v=A.v5623(); const s=v.seiren; return {version:v.version, title:v.title, badge:v.badge, kicker:v.kicker, map:v.map, errors:v.errors, maskVer:v.mapMaskVer,
           seiren: {model: s.model, clothReassigned: s.clothReassigned, clothFarFixed: s.clothFarFixed, armBleedFixed: s.armBleedFixed, capeFixed: s.capeFixed, daggerRigid: s.daggerRigid, reverseGrip: s.reverseGrip,
                    weaponKind: s.weaponKind, weaponCount: s.weaponCount, weapons: s.weapons.map(w=>({bone:w.bone, grip:w.grip, ready:w.ready, len:w.len, handDist:w.handDist, bladeDirRoot:w.bladeDirRoot}))},
           newModels: v.newModels.map(x=>({key:x.key, base:x.base, cm:x.cm, inModelKeys:x.inModelKeys, inRiggedKeys:x.inRiggedKeys, defModel:x.enemyDef&&x.enemyDef.model, defScale:x.enemyDef&&x.enemyDef.scale, defGrade:x.enemyDef&&x.enemyDef.grade, motion:x.motion})),
           enemyDefs: v.enemyDefs.map(x=>({key:x.key, model:x.model, scale:x.scale, grade:x.grade, totalBase:x.totalBase, motion:x.motion})), mapModels: v.mapModels};})()""")
        pg.screenshot(path=f'{OUT}/live_v5623_hud.png')
        ok('L05_live_boot_v5623', live['version'] == 'v5.6.23' and live['title'].endswith('v5.6.23 · 태초의 섬') and live['badge'] == '3D · v5.6.23'
           and (live['kicker'] or '').startswith('《JIU ONLINE》 3D') and live['map'] == 'island'
           and all(live['maskVer'][k] == '5623' for k in ('island', 'highway', 'bridge', 'silver_citadel', 'cherry_path', 'fairy_forest')) and live['errors'] == 0, live)
        s = live['seiren']; w = s['weapons']
        ok('L06_live_seiren_reverse', s['model']['halfW'] == 0.258 and s['model']['bytes'] == 1103384 and s['model']['nativeH'] == 0.981 and s['model']['tris'] == 19080
           and s['clothReassigned'] == 815 and s['clothFarFixed'] == 312 and s['armBleedFixed'] == 154 and s['capeFixed'] == 5029 and s['daggerRigid']['total'] == 407
           and s['weaponKind'] == 'dual' and s['weaponCount'] == 2 and s['reverseGrip'] and s['reverseGrip']['grip'] == 'reverse'
           and all(x['grip'] == 'reverse' and x['ready'] and x['len'] == 0.32 and x['handDist'] < 0.05 for x in w) and {x['bone'] for x in w} == {'RightHand', 'LeftHand'},
           {'model': s['model'], 'weights': [s['clothReassigned'], s['clothFarFixed'], s['armBleedFixed'], s['capeFixed'], s['daggerRigid']], 'w': w})
        nm = {x['key']: x for x in live['newModels']}
        ok('L07_live_new_models_defs', all(k in nm and nm[k]['inModelKeys'] and nm[k]['inRiggedKeys'] and nm[k]['defModel'] == k and nm[k]['defScale'] == 1 and nm[k]['defGrade'] is None for k in
           ('lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden'))
           and nm['lighthouse_keeper']['base'] == 1.55 and nm['grove_warden']['base'] == 1.781 and nm['grove_warden']['motion'] == 'boss',
           {k: [nm[k]['base'], nm[k]['cm'], nm[k]['defModel'], nm[k]['defScale'], nm[k]['defGrade'], nm[k]['motion']] for k in nm})
        ok('L08_live_enemy_defs', all(x['model'] == x['key'] for x in live['enemyDefs'] if x['key'] != 'grove_warden_boss') and
           [x for x in live['enemyDefs'] if x['key'] == 'grove_warden_boss'][0]['model'] == 'grove_warden'
           and all(x['scale'] == 1 and x['grade'] is None for x in live['enemyDefs'])
           and 'lighthouse_keeper' in live['mapModels']['bridge'] and 'grove_warden' in live['mapModels']['fairy_forest'] and 'skeleton_lancer' in live['mapModels']['catacomb'],
           [(x['key'], x['model'], x['scale'], x['grade']) for x in live['enemyDefs']])
        # 1.5 관문길 서단 대교 마스크 실측 (probe) — 전투 뷰 복귀 후
        pg.evaluate("window.__JIU3D__.setView('battle')"); pg.wait_for_timeout(600)
        pg.evaluate("async ()=>{ await window.__JIU3D__.switchMap('highway'); }")
        pg.wait_for_function("()=>{const A=window.__JIU3D__; const m=A.v5621().mask; return A.state.map==='highway' && A.state.playing && m.rows && m.navReady;}", timeout=120000)
        pg.wait_for_timeout(1200)
        live_probe = {}
        for _ in range(30):
            live_probe = pg.evaluate("""(()=>{const A=window.__JIU3D__; const U=(x,y)=>[x/4224, y/2376]; return {
               furnace_top: A.v5621MaskProbe(...U(116,2006)), square_top: A.v5621MaskProbe(...U(305,2013)), railing_band: A.v5621MaskProbe(...U(200,2035)),
               deck_row2000: A.v5621MaskProbe(...U(200,2000)), under_wall: A.v5621MaskProbe(...U(116,2065)), under_arch: A.v5621MaskProbe(...U(200,2085)), moat_below: A.v5621MaskProbe(...U(200,2100))};})()""")
            if live_probe.get('furnace_top'): break
            pg.wait_for_timeout(400)
        ok('L09_live_gateway_west_bridge_xray_probe',
           bool(live_probe.get('furnace_top')) and live_probe['furnace_top']['walk'] == 1 and abs(live_probe['furnace_top']['shade'] - 170 / 255) < 0.03
           and live_probe['square_top']['walk'] == 1 and abs(live_probe['square_top']['shade'] - 170 / 255) < 0.03
           and live_probe['railing_band']['walk'] == 1 and abs(live_probe['railing_band']['shade'] - 170 / 255) < 0.03
           and live_probe['deck_row2000']['walk'] == 1 and abs(live_probe['deck_row2000']['shade']) < 0.02
           and live_probe['under_wall']['walk'] == 0 and abs(live_probe['under_wall']['shade']) < 0.01
           and live_probe['under_arch']['walk'] == 0 and abs(live_probe['under_arch']['shade']) < 0.01
           and live_probe['moat_below']['walk'] == 0 and abs(live_probe['moat_below']['shade']) < 0.01,
           {k: [v['walk'], round(v['shade'], 3)] for k, v in live_probe.items()})
        # 실게임 화면(관문길) 캡처
        pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", [190 / 4224, 1998 / 2376])
        pg.wait_for_timeout(1300)
        pg.screenshot(path=f'{OUT}/live_v5623_gateway.png')
        ok('L10_live_no_errors', len(errs) == 0 and live['errors'] == 0, {'errs': errs[:6], 'errors': live['errors']})
        ok('L11_live_no_404', len(badr) == 0, {'bad': badr[:6]})
        R['data']['live'] = live; R['data']['live_probe'] = live_probe
    except Exception as e:
        ok('L05_live_boot_v5623', False, {'exc': str(e)[:300], 'errs': errs[:5]})
    b.close()

R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'total': PASS[0] + FAIL[0], 'elapsed_s': round(time.time() - T0, 1)}
R['LIVEPASS'] = (FAIL[0] == 0)
json.dump(R, open(f'{OUT}/live_v5623_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['LIVEPASS'], R['summary'], flush=True)
sys.exit(0 if FAIL[0] == 0 else 1)
