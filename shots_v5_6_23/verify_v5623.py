#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.23 로컬 전수 검증 + 실게임 캡처 (Playwright · 0 크레딧)
   ① 부팅·버전 ② 세이렌 맨손+역수 쌍단검 ③ 신규 전용 7종 출현·스케일·창병 장창 ④ 1.5 서단 대교 X-ray 마스크 프로브
"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_23'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
PORT = 8961
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
RES = []


def ok(name, cond, det=None):
    RES.append({'id': name, 'pass': bool(cond), 'detail': det})
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + json.dumps(det, ensure_ascii=False)[:260] if det is not None else ''), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle_error(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []

with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("window.__JIU3D__.enterGame('v5623verify')"); pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false);}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)

    def V(): return pg.evaluate("window.__JIU3D__.v5623()")
    def shot(name, clip=None):
        p = f'{RAW}/{name}.png'; pg.screenshot(path=p, clip=clip) if clip else pg.screenshot(path=p); return p
    def UV(map_key, x, y):
        W = {'island': (4224, 2376), 'highway': (4224, 2376), 'silver_citadel': (4224, 2376), 'fairy_forest': (5376, 3024), 'catacomb': (4224, 2376), 'cherry_path': (1792, 5040)}[map_key]
        return [round(x / W[0], 6), round(y / W[1], 6)]
    def probe(map_key, x, y):
        return pg.evaluate("(a)=>window.__JIU3D__.v5621MaskProbe(a[0], a[1])", UV(map_key, x, y))
    def skip_trailer():
        for _ in range(12):
            t = pg.evaluate("window.__JIU3D__.trailerInfo()")
            if not t.get('open'): break
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(350)

    def go_map(key):
        pg.evaluate("async (k)=>{ await window.__JIU3D__.switchMap(k); }", key)
        pg.wait_for_function("(k)=>window.__JIU3D__.state.map===k && window.__JIU3D__.state.playing", arg=key, timeout=120000)
        pg.wait_for_timeout(700)
        skip_trailer()
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(500)

    # ═══ ① 부팅·버전 ═══
    v0 = V()
    ok('B01_version', v0['version'] == 'v5.6.23' and v0['badge'] == '3D · v5.6.23' and (v0['kicker'] or '').startswith('《JIU ONLINE》 3D')
       and v0['title'].endswith('v5.6.23 · 태초의 섬'), {'title': v0['title'], 'badge': v0['badge'], 'kicker': v0['kicker']})
    ok('B02_mask_ver', all(v == '5623' for k, v in v0['mapMaskVer'].items() if k in ('island', 'highway', 'bridge', 'silver_citadel', 'cherry_path', 'fairy_forest')),
       v0['mapMaskVer'])
    ok('B03_boot_state', v0['map'] == 'island' and v0['errors'] == 0 and not errs, {'errors': v0['errors'], 'errs': errs[:3]})

    # ═══ ② 세이렌 ═══
    pg.evaluate("window.__JIU3D__.setGalleryChar('seiren')")
    pg.wait_for_function("() => window.__JIU3D__.state.loaded.seiren === true && window.__JIU3D__.state.galleryChar === 'seiren'", timeout=60000)
    pg.wait_for_timeout(1800)
    v1 = V(); s = v1['seiren']
    m = s['model']
    ok('S01_seiren_model', m['bytes'] == 1103384 and m['tris'] == 19080 and abs(m['nativeH'] - 0.981) < 0.002 and abs(m['halfW'] - 0.258) < 0.003 and m['cm'] == 171 and abs(m['base'] - 1.069) < 0.001,
       m)
    ok('S02_seiren_weights', s['clothReassigned'] == 815 and s['clothFarFixed'] == 312 and s['armBleedFixed'] == 154 and s['capeFixed'] == 5029
       and s['daggerRigid']['total'] == 407 and s['daggerRigid']['L'] == 191 and s['daggerRigid']['R'] == 216,
       {'clothReassigned': s['clothReassigned'], 'clothFarFixed': s['clothFarFixed'], 'armBleedFixed': s['armBleedFixed'], 'capeFixed': s['capeFixed'], 'daggerRigid': s['daggerRigid']})
    rg = s['reverseGrip']
    ok('S03_reverse_grip', bool(rg) and rg['grip'] == 'reverse' and rg['method'] == 'bone-socket' and rg['bones'] == ['RightHand', 'LeftHand']
       and rg['scale'] == 0.32 and rg['R']['dir'] == [-0.34, -0.78, -0.52] and rg['L']['dir'] == [0.34, -0.78, -0.52], rg)
    wp = s['weapons']
    ok('S04_two_daggers', s['weaponKind'] == 'dual' and s['weaponCount'] == 2 and all(w.get('grip') == 'reverse' and w.get('ready') and w.get('filled') and w.get('asset') == 'dagger' for w in wp)
       and {w['bone'] for w in wp} == {'RightHand', 'LeftHand'} and all(w['len'] == 0.32 and w['handDist'] < 0.05 for w in wp)
       and wp[0]['bladeDirRoot'][1] < -0.3 and wp[1]['bladeDirRoot'][1] < -0.3 and wp[0]['bladeDirRoot'][0] < 0 and wp[1]['bladeDirRoot'][0] > 0,
       [{'bone': w['bone'], 'bladeDir': w['bladeDirRoot'], 'handDist': w['handDist'], 'len': w['len']} for w in wp])

    pg.evaluate("window.__JIU3D__.setView('battle')"); pg.wait_for_timeout(500)

    # ═══ ③ 신규 7종 ENEMY_DEFS/MODELS ═══
    exp = {
        'lighthouse_keeper': ('lighthouse_keeper', 1.55, 0.308, 248, 66), 'bugbear_warlord': ('bugbear_warlord', 1.75, 0.418, 280, 65),
        'skeleton_lancer': ('skeleton_lancer', 1.188, 0.279, 190, 65), 'mist_fae': ('mist_fae', 0.844, 0.418, 135, 65),
        'crystal_sprite': ('crystal_sprite', 0.688, 0.393, 110, 65), 'briar_golem': ('briar_golem', 1.344, 0.459, 215, 65),
        'grove_warden': ('grove_warden', 1.781, 0.264, 285, 65),
    }
    nm = {x['key']: x for x in v1['newModels']}
    ok('E01_models_table', all(k in nm and nm[k]['inModelKeys'] and nm[k]['inRiggedKeys'] and abs(nm[k]['base'] - e[1]) < 0.002 and abs(nm[k]['halfW'] - e[2]) < 0.002
                               and nm[k]['cm'] == e[3] and nm[k]['enemyDef'] and nm[k]['enemyDef']['model'] == e[0] and nm[k]['enemyDef']['grade'] is None and nm[k]['enemyDef']['scale'] == 1
                               for k, e in exp.items()), {k: [nm[k]['base'], nm[k]['halfW'], nm[k]['cm'], nm[k]['enemyDef']['model'], nm[k]['enemyDef']['scale'], nm[k]['enemyDef']['grade']] for k in exp})
    ed = {x['key']: x for x in v1['enemyDefs']}
    e02_tgt = {'lighthouse_keeper': ('lighthouse_keeper', 1.55), 'bugbear_warlord': ('bugbear_warlord', 1.75), 'skeleton_lancer': ('skeleton_lancer', 1.188),
               'mist_fae': ('mist_fae', 0.844), 'crystal_sprite': ('crystal_sprite', 0.688), 'briar_golem': ('briar_golem', 1.344), 'grove_warden_boss': ('grove_warden', 1.781)}
    ok('E02_enemy_defs_dedicated', set(ed.keys()) == set(e02_tgt.keys()) and all(ed[k]['model'] == e02_tgt[k][0] and abs(ed[k]['totalBase'] - e02_tgt[k][1]) < 0.002
                               and ed[k]['scale'] == 1 and ed[k]['grade'] is None for k in e02_tgt),
       {k: [ed[k]['model'], ed[k]['scale'], ed[k]['grade'], ed[k]['motion'], ed[k]['hp'], ed[k]['atk'], ed[k]['lv']] for k in ed})
    ok('E03_motion_class', nm['lighthouse_keeper']['motion'] == 'soldier' and nm['bugbear_warlord']['motion'] == 'boss' and nm['mist_fae']['motion'] == 'seiren'
       and nm['crystal_sprite']['motion'] == 'boss' and nm['briar_golem']['motion'] == 'boss' and nm['grove_warden']['motion'] == 'boss' and nm['skeleton_lancer']['motion'] == 'lancer',
       {k: nm[k]['motion'] for k in exp})
    mm = v1['mapModels']
    ok('E04_map_preload', 'lighthouse_keeper' in mm['bridge'] and 'bugbear_warlord' in mm['highway'] and 'skeleton_lancer' in mm['highway'] and 'skeleton_lancer' in mm['catacomb']
       and 'skeleton_lancer' in mm['silver_citadel'] and 'skeleton_lancer' in mm['cherry_path']
       and all(k in mm['fairy_forest'] for k in ('mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden')), {k: mm[k] for k in ('bridge', 'highway', 'catacomb', 'fairy_forest')})

    # ═══ ④ 신규 7종 실게임 출현 캡처 ═══
    spawn_plan = [
        ('bridge', [('lighthouse_keeper', 'lighthouse_keeper')]),
        ('catacomb', [('skeleton_lancer', 'skeleton_lancer')]),
        ('highway', [('bugbear_warlord', 'bugbear_warlord'), ('skeleton_lancer', 'skeleton_lancer')]),
        ('fairy_forest', [('mist_fae', 'mist_fae'), ('crystal_sprite', 'crystal_sprite'), ('briar_golem', 'briar_golem'), ('grove_warden_boss', 'grove_warden')]),
    ]
    spawned = {}
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    for map_key, kinds in spawn_plan:
        go_map(map_key)
        # 모델 로드 대기
        t_ld = time.time()
        want = {k for _, k in kinds}
        while time.time() - t_ld < 50:
            vv = V(); ld = {x['key']: x['loaded'] for x in vv['newModels']}
            if all(ld.get(k) for k in want): break
            pg.wait_for_timeout(500)
        vv = V(); ld = {x['key']: x for x in vv['newModels'] if x['key'] in want}
        ok(f'M01_{map_key}_loaded', all(x['loaded'] and x['rigTotalBones'] >= 60 for x in ld.values()), {k: [x['loaded'], x['rigJoints'], x['rigTotalBones']] for k, x in ld.items()})
        pg.evaluate("window.__JIU3D__.debugClearAllEnemies()"); pg.wait_for_timeout(300)
        for kind, mk in kinds:
            pg.evaluate("window.__JIU3D__.debugClearAllEnemies()"); pg.wait_for_timeout(250)
            ldr = pg.evaluate("window.__JIU3D__.teleportInfo().leader")
            pg.evaluate("(a)=>window.__JIU3D__.debugTeleport(a[0], a[1])", [ldr['x'], ldr['z']])
            pg.wait_for_timeout(500)
            ldr = pg.evaluate("window.__JIU3D__.teleportInfo().leader")
            r = pg.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", [kind, ldr['x'] + 0.70, ldr['z'] + 0.45])
            if r is None:
                ok(f'E10_spawn_{kind}', False, {'r': None}); continue
            pg.wait_for_timeout(900)
            scr = pg.evaluate("window.__JIU3D__.enemyScreen(0)")
            clip = None
            if scr and scr.get('sx') is not None:
                cx, cy = scr['sx'], scr['sy']
                x0 = max(0, min(1280 - 560, cx - 280)); y0 = max(0, min(720 - 560, cy - 330))
                clip = {'x': x0, 'y': y0, 'width': 560, 'height': 560}
            shot(f'enemy_{mk}', clip)
            pg.wait_for_timeout(150)
            shot(f'enemy_{mk}_full')
            spawned[kind] = {'spawn': r, 'screen': scr, 'clip': clip}
            ok(f'E10_spawn_{kind}', bool(r) and r['kind'] == mk and abs(r['base'] - exp[mk][1]) < 0.002 and r['scale'] == 1 and r['grade'] is None,
               {'kind': r['kind'], 'base': r['base'], 'scale': r['scale'], 'grade': r['grade'], 'screenH': r.get('screenH'), 'rig': ld[mk]['rigTotalBones'], 'colors': r.get('colors'), 'scr': scr})
            if kind == 'skeleton_lancer' and map_key == 'highway':
                vv2 = V(); sw = [x for x in vv2['spawnedWeapons'] if x['kind'] == 'skeleton_lancer']
                ok('E11_lancer_spear', bool(sw) and sw[0]['weaponKind'] == 'spear' and len(sw[0]['weapons']) == 1 and sw[0]['weapons'][0]['asset'] == 'spear' and sw[0]['weapons'][0]['bone'] == 'RightHand' and sw[0]['weapons'][0]['ready'], sw)
    pg.evaluate("window.__JIU3D__.debugClearAllEnemies()")

    # ═══ ⑤ 1.5 서단 대교 (gateway_v4) X-ray 마스크 프로브 + 실화면 ═══
    go_map('highway')
    pg.wait_for_function("()=>{const A=window.__JIU3D__; const m=A.v5621().mask; return A.state.map==='highway' && A.state.playing && m.rows && m.navReady;}", timeout=90000)
    pg.wait_for_timeout(500)
    for _ in range(40):
        _t = probe('highway', 200, 2000)
        if _t: break
        pg.wait_for_timeout(400)
    pr = {
        'furnace_top': probe('highway', 116, 2006), 'square_top': probe('highway', 305, 2013),
        'railing_band': probe('highway', 200, 2035), 'deck_row2000': probe('highway', 200, 2000),
        'under_railing_wall': probe('highway', 116, 2065), 'under_arch': probe('highway', 200, 2085), 'moat_below': probe('highway', 200, 2100),
        'furnace_base': probe('highway', 116, 2030),
    }
    if not pr.get('furnace_top'): print('PR', pr, flush=True)
    ok('G01_gw_xray_probe', bool(pr.get('furnace_top')) and pr['furnace_top']['walk'] == 1 and abs(pr['furnace_top']['shade'] - 170 / 255) < 0.03
       and pr['square_top']['walk'] == 1 and abs(pr['square_top']['shade'] - 170 / 255) < 0.03
       and pr['railing_band']['walk'] == 1 and abs(pr['railing_band']['shade'] - 170 / 255) < 0.03
       and pr['deck_row2000']['walk'] == 1 and abs(pr['deck_row2000']['shade']) < 0.03
       and pr['under_railing_wall']['walk'] == 0 and abs(pr['under_railing_wall']['shade']) < 0.02
       and pr['under_arch']['walk'] == 0 and abs(pr['under_arch']['shade']) < 0.02
       and pr['moat_below']['walk'] == 0 and abs(pr['moat_below']['shade']) < 0.02,
       {k: [v['walk'], round(v['shade'], 3)] for k, v in pr.items()})
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", UV('highway', 190, 1998))
    pg.wait_for_timeout(1200)
    shot('gw_v5623_west_bridge_game')
    pg.wait_for_timeout(400)
    shot('gw_v5623_west_bridge_game_full')

    v2 = V()
    ok('B04_no_errors', v2['errors'] == 0 and not errs and not bad, {'errors': v2['errors'], 'errs': errs[:4], 'bad': bad[:4]})

    b.close()

httpd.shutdown()
fails = [r for r in RES if not r['pass']]
summary = {'total': len(RES), 'pass': len(RES) - len(fails), 'fail': len(fails), 'failed_ids': [r['id'] for r in fails]}
out = {'script': 'verify_v5623.py', 'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'elapsed_s': round(time.time() - T0, 1), 'summary': summary, 'checks': RES,
       'seiren_state': v1['seiren'] if 'v1' in dir() else None, 'spawned': spawned if 'spawned' in dir() else None, 'gw_probe': pr if 'pr' in dir() else None,
       'mask_ver': v0['mapMaskVer'], 'map_models': v0['mapModels'], 'enemy_defs': v0['enemyDefs']}
json.dump(out, open(f'{OUT}/v5623_verify_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SUMMARY', json.dumps(summary, ensure_ascii=False), 'elapsed %.0fs' % (time.time() - T0))
sys.exit(0 if not fails else 1)
