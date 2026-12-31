#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.24 로컬 전수 검증 + 실게임 캡처 (Playwright · 0 크레딧)
   Phase A — ① 부팅·버전 ② 몬스터 10종 등록 ③ ③ 백은의 성채 실출현·활 부착·프로시저럴 크롤·흑색 실루엣 0 ④ 존 풀 자연 스폰
   Phase B (페이지 리로드 후) — ⑤ SFX 6종(보스 등장 3 · 대교 파도 루프 · 음소거 · 클리어 벨 · 세이렌 역수 베기) ⑥ 'teal' 무음 버그 수정 · 오류/404 0
"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_24'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
PORT = 8965
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
RES = []


def ok(name, cond, det=None):
    RES.append({'id': name, 'pass': bool(cond), 'detail': det})
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + json.dumps(det, ensure_ascii=False)[:300] if det is not None else ''), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle_error(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; reqs = []
exp = {   # key: (base, nativeH, halfW, cm, rigged, bytes, tris)
    'werewolf': (1.188, 0.981, 0.331, 190, True, 1307792, 19208), 'dark_elf_archer': (1.100, 0.980, 0.286, 176, True, 999216, 19342),
    'venom_spiderling': (0.406, 0.453, 0.500, 65, False, 820908, 19844), 'silverweb_spinner': (0.656, 0.467, 0.500, 105, False, 868420, 19480),
    'cocoon_stalker': (0.813, 0.552, 0.500, 130, False, 904284, 19716), 'abyssal_broodmother_boss': (1.688, 0.723, 0.500, 270, False, 877056, 19406),
    'amber_worker_ant': (0.531, 0.559, 0.500, 85, False, 824224, 19318), 'soldier_ant': (0.719, 0.495, 0.490, 115, False, 788264, 19712),
    'glow_larva': (0.406, 0.402, 0.269, 65, False, 759500, 19510), 'amber_queen_ant_boss': (1.625, 1.000, 0.479, 260, False, 808896, 19412),
}
SPOT = {'spider': [(0.24207, 0.07513), (0.10121, 0.23843), (0.16607, 0.01705), (0.00959, 0.13994)],
        'ant': [(0.53, 0.955), (0.47, 0.95), (0.60, 0.96), (0.24207, 0.07513)]}

with sync_playwright() as pw:
    B = {'b': None, 'pg': None}

    def fresh():
        """새 Chromium 프로세스 — 헤드리스 SwiftShader GPU 메모리 누적(세션 간) 회피용 (검증 하네스 전용)"""
        try:
            if B['b']:
                B['b'].close()
        except Exception:
            pass
        bb = pw.chromium.launch(headless=True, args=GL)
        cc = bb.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        pp = cc.new_page(); pp.set_default_timeout(150000)
        pp.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
        pp.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pp.on('response', lambda r: (bad.append(f'{r.status} {r.url[-90:]}'), reqs.append(r.url)) if r.status >= 400 else reqs.append(r.url))
        B['b'] = bb; B['pg'] = pp
        return pp

    pg = fresh()
    class _Proxy:
        def __getattr__(self, k):
            return getattr(B['pg'], k)
    PX = _Proxy()

    def V(): return PX.evaluate("window.__JIU3D__.v5624()")
    def shot(name, clip=None):
        p = f'{RAW}/{name}.png'; PX.screenshot(path=p, clip=clip) if clip else PX.screenshot(path=p); return p
    def skip_trailer():
        for _ in range(16):
            if not PX.evaluate("window.__JIU3D__.trailerInfo().open"): break
            PX.evaluate("window.__JIU3D__.debugTrailerSkip()"); PX.wait_for_timeout(300)

    def boot(first):
        PX.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
        PX.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
        PX.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'v5624verifyA' if first else 'v5624verifyB'); PX.wait_for_timeout(400)
        if PX.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            PX.click('#btnNameStart')
        PX.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        PX.wait_for_timeout(900)
        for _ in range(40):
            st = PX.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                PX.evaluate("window.__JIU3D__.debugTrailerSkip()"); PX.wait_for_timeout(250); continue
            if st.get('playing'): break
            PX.wait_for_timeout(150)
        PX.wait_for_timeout(600); skip_trailer()
        PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false);}catch(e){} return 1;})()")
        PX.wait_for_timeout(300)

    def go_map(key):
        PX.evaluate("async (k)=>{ await window.__JIU3D__.switchMap(k); }", key)
        PX.wait_for_function("(k)=>window.__JIU3D__.state.map===k && window.__JIU3D__.state.playing", arg=key, timeout=150000)
        PX.wait_for_timeout(800)
        skip_trailer()
        PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        PX.wait_for_timeout(400)

    def tp(u, v):
        PX.evaluate("(a)=>window.__JIU3D__.debugTeleport(window.__JIU3D__.v5621PortalWorld(a[0], a[1]).x, window.__JIU3D__.v5621PortalWorld(a[0], a[1]).z)", [u, v])

    # ════════════════════ Phase A ════════════════════
    boot(True)
    # ① 부팅·버전
    v0 = V()
    ok('B01_version', v0['version'] == 'v5.6.24' and v0['badge'] == '3D · v5.6.24' and (v0['kicker'] or '').startswith('《JIU ONLINE》 3D')
       and v0['title'] == '《JIU ONLINE》 3D · v5.6.24 · 태초의 섬', {'title': v0['title'], 'badge': v0['badge'], 'kicker': v0['kicker']})
    ok('B02_boot_state', v0['map'] == 'island' and v0['errors'] == 0 and not errs, {'map': v0['map'], 'errors': v0['errors'], 'errs': errs[:3]})

    # ② 몬스터 10종 등록
    nm = {x['key']: x for x in v0['newModels']}
    ok('M01_models_table', set(nm.keys()) == set(exp.keys()) and all(
        nm[k]['inModelKeys'] and abs(nm[k]['base'] - e[0]) < 0.001 and abs(nm[k]['nativeH'] - e[1]) < 0.002 and abs(nm[k]['halfW'] - e[2]) < 0.002
        and nm[k]['cm'] == e[3] and nm[k]['rigged'] == e[4] and nm[k]['bytes'] == e[5] and nm[k]['tris'] == e[6]
        and nm[k]['inRiggedKeys'] == e[4] for k, e in exp.items()),
       {k: [nm[k]['base'], nm[k]['nativeH'], nm[k]['halfW'], nm[k]['cm'], nm[k]['rigged'], nm[k]['inRiggedKeys'], nm[k]['bytes'], nm[k]['tris']] for k in exp})
    ed = {x['key']: x for x in v0['enemyDefs']}
    ok('M02_enemy_defs', all(ed[k]['model'] == k and ed[k]['scale'] == 1 and ed[k]['grade'] is None and abs(ed[k]['totalBase'] - exp[k][0]) < 0.001 for k in exp)
       and ed['abyssal_broodmother_boss']['boss'] and ed['amber_queen_ant_boss']['boss'] and all(not ed[k]['boss'] for k in exp if 'boss' not in k)
       and ed['dark_elf_archer']['weaponKind'] == 'bow' and ed['werewolf']['weaponKind'] is None and ed['werewolf']['motion'] == 'boss' and ed['dark_elf_archer']['motion'] == 'archer',
       {k: [ed[k]['model'], ed[k]['scale'], ed[k]['grade'], ed[k]['totalBase'], ed[k]['boss'], ed[k]['weaponKind'], ed[k]['motion']] for k in exp})
    gl = ed['glow_larva']['tint']
    ok('M03_glow_larva_gold_tint', gl == [1.0, 0.8, 0.42], {'tint': gl})
    mm = v0['mapModels']
    ok('M04_map_preload', all(k in mm['silver_citadel'] for k in exp) and 'dark_elf_archer' in mm['cherry_path'], {k: len(mm[k]) for k in ('silver_citadel', 'cherry_path')})
    zp = v0['zonePools']
    ok('M05_zone_pools', zp['w_spider'] and all(zp['w_spider'].get(k, 0) > 0 for k in ('venom_spiderling', 'silverweb_spinner', 'cocoon_stalker'))
       and zp['s_southroad'] and all(zp['s_southroad'].get(k, 0) > 0 for k in ('amber_worker_ant', 'soldier_ant', 'glow_larva'))
       and all(not ed[k]['boss'] for k in zp['w_spider'] if k in ed) and all(not ed[k]['boss'] for k in zp['s_southroad'] if k in ed),
       {'w_spider': zp['w_spider'], 's_southroad': zp['s_southroad']})

    # ③ ③ 백은의 성채 로드 + 실출현 10종
    go_map('silver_citadel')
    for _ in range(60):
        vv = V()
        if all(x['loaded'] for x in vv['newModels']): break
        PX.wait_for_timeout(500)
    vv = V(); nm = {x['key']: x for x in vv['newModels']}
    ok('L01_silver_loaded', all(nm[k]['loaded'] for k in exp), {k: nm[k]['loaded'] for k in exp})
    ok('L02_rigged_65', all(nm[k]['rigTotalBones'] == 65 and nm[k]['rigJoints'] > 0 for k in ('werewolf', 'dark_elf_archer')), {k: [nm[k]['rigTotalBones'], nm[k]['rigJoints']] for k in ('werewolf', 'dark_elf_archer')})
    ok('L03_static_tangent_removed', all(nm[k]['staticTemplate'] and not nm[k]['tangent'] and nm[k]['rigTotalBones'] == 0 for k in exp if not exp[k][4]),
       {k: [nm[k]['staticTemplate'], nm[k]['tangent']] for k in exp if not exp[k][4]})
    PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5622SetBossCd('silver_citadel','king_bugbear', Date.now()+3600000); A.v5622SetBossCd('silver_citadel','morgana_boss', Date.now()+3600000);}catch(e){} return 1;})()")
    PX.wait_for_timeout(300)
    spawn_log = {}
    for kind in exp:
        spots = SPOT['spider'] if any(s in kind for s in ('spider', 'spinner', 'stalker', 'broodmother')) else SPOT['ant']
        r = None; scr = None; used = None
        for (u, v) in spots:
            PX.evaluate("window.__JIU3D__.debugClearAllEnemies()"); PX.wait_for_timeout(220)
            tp(u, v); PX.wait_for_timeout(450)
            ldr = PX.evaluate("window.__JIU3D__.teleportInfo().leader")
            r = PX.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", [kind, ldr['x'] + 0.70, ldr['z'] + 0.45])
            if r is not None: used = [u, v]; break
        PX.wait_for_timeout(650); skip_trailer()
        PX.evaluate("window.__JIU3D__.setZoom(0)"); PX.wait_for_timeout(450)
        scr = None
        for i in range(12):
            e = PX.evaluate("(i)=>window.__JIU3D__.enemyScreen(i)", i)
            if e and e.get('kind') == kind: scr = e; break
        clip = None
        if scr and scr.get('sx') is not None:
            cx, cy = scr['sx'], scr['sy']
            x0 = max(0, min(1280 - 420, cx - 210)); y0 = max(0, min(720 - 420, cy - 240))
            clip = {'x': x0, 'y': y0, 'width': 420, 'height': 420}
        PX.screenshot(path=f'{RAW}/enemy_{kind}.png', clip=clip) if clip else PX.screenshot(path=f'{RAW}/enemy_{kind}.png')
        if kind in ('werewolf', 'dark_elf_archer', 'glow_larva'):
            PX.screenshot(path=f'{RAW}/enemy_{kind}_full.png')
        sw = [w for w in V()['spawnedWeapons'] if w['variant'] == kind]
        spawn_log[kind] = {'spawn': r, 'screen': scr, 'clip': clip, 'weapons': sw[0]['weapons'] if sw else []}
        exp_col = '#ffcc6b' if kind == 'glow_larva' else ('#fffcf9' if kind == 'werewolf' else '#ffffff')
        ok(f'S01_{kind}', bool(r) and r['variant'] == kind and r['kind'] == kind and abs(r['base'] - exp[kind][0]) < 0.002 and r['scale'] == 1 and r['grade'] is None
           and bool(scr) and 0 <= scr['sx'] <= 1280 and 0 <= scr['sy'] <= 720 and (r['colors'] or [''])[0] == exp_col,
           {'base': r['base'] if r else None, 'sceneH': r.get('screenH') if r else None, 'color': (r['colors'] or [None])[0] if r else None, 'scr': scr, 'spot': used})
    arcs = spawn_log.get('dark_elf_archer', {}).get('weapons') or []
    ok('S02_archer_bow_lefthand', len(arcs) == 1 and arcs[0]['asset'] == 'bow' and arcs[0]['bone'] == 'LeftHand' and arcs[0]['ready'], arcs)

    # 프로시저럴 크롤 모션 (거미·개미·유충 — 정적 모델이 움직일 때 innerPos/Rot/Scale 실변화)
    pose_motion = {}
    PX.evaluate("window.__JIU3D__.debugClearAllEnemies()"); PX.wait_for_timeout(200)
    tp(0.24207, 0.07513); PX.wait_for_timeout(400)
    PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugFreezeEnemies(false); A.debugNoSpawn(false);}catch(e){} return 1;})()")
    for kind in ('venom_spiderling', 'amber_worker_ant', 'glow_larva'):
        PX.evaluate("window.__JIU3D__.debugClearAllEnemies()"); PX.wait_for_timeout(200)
        ldr = PX.evaluate("window.__JIU3D__.teleportInfo().leader")
        rr = PX.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", [kind, ldr['x'] + 0.8, ldr['z'] + 0.3])
        if rr is None:
            pose_motion[kind] = {'spawn': False}; continue
        samples = []
        for i in range(10):
            PX.wait_for_timeout(260)
            pi = PX.evaluate("window.__JIU3D__.enemyPoseInfo()")
            e = next((p for p in pi if p['kind'] == kind), None)
            if e: samples.append(e)
        if len(samples) >= 2:
            rot_rng = max(abs(s['innerRot'][0]) for s in samples) + max(abs(s['innerRot'][2]) for s in samples) + max(abs(s['innerRot'][1]) for s in samples)
            pos_rng = max(abs(s['innerPos'][1]) + abs(s['innerPos'][2]) for s in samples)
            sc_rng = max(abs(s['innerScale'][1] - samples[0]['innerScale'][1]) for s in samples)
            moved = any(s['moving'] for s in samples) or any(s['attacking'] for s in samples)
            pose_motion[kind] = {'n': len(samples), 'rotMax': round(rot_rng, 4), 'posMax': round(pos_rng, 4), 'scaleDelta': round(sc_rng, 4), 'moving': moved, 'hasRig': samples[0]['hasRig'], 'motionClass': samples[0]['motionClass']}
        else:
            pose_motion[kind] = {'n': len(samples)}
    ok('S03_procedural_crawl', all(pose_motion[k].get('n', 0) >= 2 and pose_motion[k].get('rotMax', 0) > 0.005 and pose_motion[k].get('posMax', 0) > 0.001 and not pose_motion[k].get('hasRig') for k in ('venom_spiderling', 'amber_worker_ant', 'glow_larva')), pose_motion)
    PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true);}catch(e){} return 1;})()")

    # 자연 스폰 풀 확인 (존 풀 가중 추첨 3,000회) — Phase A1 에서 실측
    roll = {}
    for zn, (u, v) in (('w_spider', (0.24207, 0.07513)), ('s_southroad', (0.53, 0.955))):
        tp(u, v); PX.wait_for_timeout(350)
        roll[zn] = PX.evaluate("window.__JIU3D__.debugRollEnemyKind(3000)")
    PX.evaluate("window.__JIU3D__.debugClearAllEnemies()")
    ok('Z01_natural_spawn_pool', all(roll['w_spider']['counts'].get(k, 0) > 50 for k in ('venom_spiderling', 'silverweb_spinner', 'cocoon_stalker'))
       and all(roll['s_southroad']['counts'].get(k, 0) > 50 for k in ('amber_worker_ant', 'soldier_ant', 'glow_larva'))
       and not any(roll['w_spider']['counts'].get(k, 0) for k in ('amber_worker_ant', 'abyssal_broodmother_boss'))
       and roll['w_spider']['zone'] == 'w_spider' and roll['s_southroad']['zone'] == 's_southroad',
       {k: {'zone': v['zone'], 'counts': v['counts']} for k, v in roll.items()})

    # ════════════════════ Phase A2 (리로드 — WebGL 메모리 해제) ════════════════════
    errA = PX.evaluate("window.__errors || []")
    print('ERRCHK phaseA1:', len(errA), errA[:3], flush=True)
    SIL = {}
    PX = fresh()
    boot(False)
    go_map('silver_citadel')
    for _ in range(60):
        vv = V()
        if all(x['loaded'] for x in vv['newModels']): break
        PX.wait_for_timeout(500)
    PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5622SetBossCd('silver_citadel','king_bugbear', Date.now()+3600000); A.v5622SetBossCd('silver_citadel','morgana_boss', Date.now()+3600000);}catch(e){} return 1;})()")
    PX.wait_for_timeout(300)
    # 흑색 실루엣 0 — 스폰 전/후 픽셀 diff 영역의 평균 휘도 (정적 8종 · 한 자리에서 연속 측정)
    tp(0.24207, 0.07513); PX.wait_for_timeout(500)
    PX.evaluate("window.__JIU3D__.setZoom(0)"); PX.wait_for_timeout(350)
    sil_clip = {'x': 560, 'y': 260, 'width': 240, 'height': 240}
    for kind in [k for k in exp if not exp[k][4]]:
        PX.evaluate("window.__JIU3D__.debugClearAllEnemies()"); PX.wait_for_timeout(250)
        ldr = PX.evaluate("window.__JIU3D__.teleportInfo().leader")
        clip = dict(sil_clip)
        shot(f'_sil_before_{kind}', clip)
        r = PX.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", [kind, ldr['x'] + 0.55, ldr['z'] + 0.40])
        PX.wait_for_timeout(650)
        scr_i = None
        for i in range(12):
            e = PX.evaluate("(i)=>window.__JIU3D__.enemyScreen(i)", i)
            if e and e.get('kind') == kind: scr_i = e; break
        if scr_i:
            clip = {'x': max(0, min(1280 - 240, scr_i['sx'] - 110)), 'y': max(0, min(720 - 240, scr_i['sy'] - 130)), 'width': 240, 'height': 240}
            sil_clip = dict(clip)
        shot(f'_sil_after_{kind}', clip)
        print('  SILERR', kind, PX.evaluate("window.__JIU3D__.v5624().errors"), flush=True)
        try:
            a = Image.open(f'{RAW}/_sil_before_{kind}.png').convert('RGB'); c = Image.open(f'{RAW}/_sil_after_{kind}.png').convert('RGB')
            pa, pc = a.load(), c.load(); w, h = a.size
            n = 0; lum = 0.0; sat = 0.0
            for yy in range(h):
                for xx in range(w):
                    r1, g1, b1 = pa[xx, yy]; r2, g2, b2 = pc[xx, yy]
                    if abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2) > 45:
                        L = 0.299 * r2 + 0.587 * g2 + 0.114 * b2
                        n += 1; lum += L; sat += (max(r2, g2, b2) - min(r2, g2, b2))
            SIL[kind] = {'px': n, 'meanLum': round(lum / max(1, n), 1), 'meanSat': round(sat / max(1, n), 1), 'spawned': bool(r), 'spot': 'w_spider'}
        except Exception as e:
            SIL[kind] = {'err': str(e)}
    ok('S04_no_black_silhouette', all(SIL[k].get('spawned') and SIL[k].get('px', 0) > 400 and SIL[k].get('meanLum', 0) > 45 for k in SIL) and len(SIL) == 8, SIL)
    PX.evaluate("window.__JIU3D__.debugClearAllEnemies()")
    er = PX.evaluate("window.__errors || []")
    print('ERRCHK phaseA2:', len(er), er[:3], flush=True)
    errA2 = er
    # errA2 already set above

    # ════════════════════ Phase B (새 브라우저 프로세스) ════════════════════
    PX = fresh()
    boot(False)
    PX.mouse.click(640, 360)   # 오디오 언락 (SFX 팩 로드 트리거)
    PX.wait_for_timeout(1600)

    # ④ SFX 6종
    sf = V()['sfx']
    ok('F01_pack_loaded', sf['packLoadedCount'] == 6 and not sf['packFailed'] and set(sf['packLoaded']) == {'boss_horn_lighthouse', 'boss_roar_bugbear', 'boss_chime_grove', 'bridge_waves_loop', 'seiren_reverse_slash', 'boss_cooldown_clear'}
       and sf['ctxState'] == 'running', {'count': sf['packLoadedCount'], 'failed': sf['packFailed'], 'ctx': sf['ctxState']})

    # ④-1 끝없는 대교 — 파도 루프 + 등대지기 뱃고동 + 격파 클리어 벨 + 음소거
    PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5622SetBossCd('bridge','lighthouse_keeper', null);}catch(e){} return 1;})()")
    go_map('bridge')
    PX.wait_for_timeout(2600)
    sf1 = V()['sfx']
    ok('F02_bridge_waves_loop', sf1['loopKey'] == 'bridge_waves_loop' and sf1['loopActive'] and sf1['loopSrcLoop'] and sf1['loopGain'] is not None and 0.30 < sf1['loopGain'] <= 0.42, {k: sf1[k] for k in ('loopKey', 'loopActive', 'loopSrcLoop', 'loopGain')})
    horn_ok = sf1['packPlays'].get('boss_horn_lighthouse', 0) >= 1
    if not horn_ok:
        PX.wait_for_timeout(2500); sf1 = V()['sfx']; horn_ok = sf1['packPlays'].get('boss_horn_lighthouse', 0) >= 1
    ok('F03_boss_spawn_horn', horn_ok, {k: v for k, v in sf1['packPlays'].items()})
    shot('sfx_bridge_boss_horn')
    PX.evaluate("window.__JIU3D__.debugKillAll()"); PX.wait_for_timeout(900)
    sf2 = V()['sfx']
    ok('F04_boss_clear_bell', sf2['packPlays'].get('boss_cooldown_clear', 0) >= 1, {k: v for k, v in sf2['packPlays'].items()})
    PX.evaluate("window.__JIU3D__.setSound(false)"); PX.wait_for_timeout(500)
    sf3 = V()['sfx']
    PX.evaluate("window.__JIU3D__.setSound(true)"); PX.wait_for_timeout(700)
    sf4 = V()['sfx']
    ok('F05_mute_toggle_loop', (not sf3['loopActive']) and sf3['loopKey'] == '' and sf4['loopActive'] and sf4['loopKey'] == 'bridge_waves_loop',
       {'muted': {'loopKey': sf3['loopKey'], 'loopActive': sf3['loopActive'], 'soundOn': sf3['soundOn']}, 'unmuted': {'loopKey': sf4['loopKey'], 'loopActive': sf4['loopActive'], 'soundOn': sf4['soundOn']}})
    go_map('island')
    PX.wait_for_timeout(700)
    sf5 = V()['sfx']
    ok('F06_loop_stops_other_map', sf5['loopKey'] == '' and not sf5['loopActive'], {k: sf5[k] for k in ('loopKey', 'loopActive')})

    # ④-2 관문길 버그베어 포효 · 안개숲 숲의 수호자 공명
    PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5622SetBossCd('highway','bugbear_warlord', null);}catch(e){} return 1;})()")
    go_map('highway')
    plays_hw = {}
    for _ in range(14):
        PX.wait_for_timeout(1200)
        plays_hw = V()['sfx']['packPlays']
        if plays_hw.get('boss_roar_bugbear', 0) >= 1: break
    ok('F07_boss_spawn_roar_highway', plays_hw.get('boss_roar_bugbear', 0) >= 1, {'plays': plays_hw, 'slots': PX.evaluate("window.__JIU3D__.v5622ContBossSlots()")})
    PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5622SetBossCd('fairy_forest','grove_warden_boss', null);}catch(e){} return 1;})()")
    go_map('fairy_forest')
    plays_ff = {}
    for _ in range(14):
        PX.wait_for_timeout(1200)
        plays_ff = V()['sfx']['packPlays']
        if plays_ff.get('boss_chime_grove', 0) >= 1: break
    ok('F08_boss_spawn_chime_fairy', plays_ff.get('boss_chime_grove', 0) >= 1, {'plays': plays_ff, 'slots': PX.evaluate("window.__JIU3D__.v5622ContBossSlots()")})

    # ④-3 세이렌 스킬 타격 = 역수 쌍단검 이중 베기 (① 태초의 섬 부두 초원 · 스킬북 '쌍검 난무' 학습 후 그림자 난무 강제 발동)
    go_map('island')
    tp(0.163, 0.781); PX.wait_for_timeout(500)
    bk = PX.evaluate("window.__JIU3D__.debugGiveBooks('book_twin', 1)")
    lb = PX.evaluate("window.__JIU3D__.v5618LearnBook('book_twin')")
    PX.wait_for_timeout(300)
    ldr = PX.evaluate("window.__JIU3D__.teleportInfo().leader")
    for dx, dz in ((0.55, 0.25), (-0.55, 0.35), (0.2, 0.55)):
        PX.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", ['slime', ldr['x'] + dx, ldr['z'] + dz])
    PX.wait_for_timeout(300)
    pl = {}; fs_log = []
    for tick in range(6):
        fs = PX.evaluate("window.__JIU3D__.v5618ForceHeroSkill('karina', 'seiren_flurry')")
        fs_log.append({k: fs.get(k) for k in ('castSkill', 'skillId', 'skillName', 'mpBefore', 'mpAfter')} if isinstance(fs, dict) else fs)
        for _ in range(6):
            PX.wait_for_timeout(250)
            pl = V()['sfx']['packPlays']
            if pl.get('seiren_reverse_slash', 0) >= 1: break
        if pl.get('seiren_reverse_slash', 0) >= 1: break
        ldr = PX.evaluate("window.__JIU3D__.teleportInfo().leader")
        PX.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", ['slime', ldr['x'] + 0.5, ldr['z'] + 0.3])
    st24 = PX.evaluate("window.__JIU3D__.v5624().sfx")
    ok('F09_seiren_reverse_slash', pl.get('seiren_reverse_slash', 0) >= 1, {'plays': pl, 'played': st24.get('played'), 'force': fs_log[:3], 'book': bk, 'learn': lb})

    # ⑤ 'teal' 무음 버그 수정
    src = open(f'{ROOT}/index.html', encoding='utf-8').read()
    ok('T01_teal_source', src.count("sfxPlay('teal')") == 0 and "case 'teal':" in src and "sfxPlay('potion')" in src and "sfxPlay('teleport')" in src and src.count("sfxPlay('teleport')") == 2,
       {'tealCalls': src.count("sfxPlay('teal')"), 'case': "case 'teal':" in src, 'potion': src.count("sfxPlay('potion')"), 'teleport': src.count("sfxPlay('teleport')")})
    before = V()['sfx']['played']
    for nm_sfx in ('teal', 'potion', 'teleport'):
        PX.evaluate("(n)=>window.__JIU3D__.debugSfx(n)", nm_sfx); PX.wait_for_timeout(120)
    after = V()['sfx']['played']
    ok('T02_teal_switch_audible', (after.get('teal', 0) - before.get('teal', 0)) >= 1 and (after.get('potion', 0) - before.get('potion', 0)) >= 1 and (after.get('teleport', 0) - before.get('teleport', 0)) >= 1
       and (after.get('teleport', 0) - before.get('teleport', 0)) <= 3, {'before': before, 'after': after})

    # 최종 오류/404
    vf = V()
    sf_urls = [u for u in reqs if '/assets/sfx/' in u]
    err_list = PX.evaluate("window.__errors || []")
    ok('E01_no_errors_404', vf['errors'] == 0 and not errs and not bad, {'errors': vf['errors'], 'err_list': err_list[:8], 'errs': errs[:3], 'bad': bad[:3]})
    ok('E02_sfx_requests', len(set(sf_urls)) == 6 and all(u.endswith('.ogg') for u in sf_urls), sorted(set(u.split('/')[-1] for u in sf_urls)))

    report = {'version': vf['version'], 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'elapsed_s': round(time.time() - T0, 1),
              'pass': sum(1 for r in RES if r['pass']), 'total': len(RES), 'all_pass': all(r['pass'] for r in RES), 'checks': RES,
              'spawn_log': spawn_log, 'silhouette': SIL, 'procedural_motion': pose_motion, 'zone_roll': {k: {'zone': v['zone'], 'counts': v['counts']} for k, v in roll.items()},
              'sfx_final': V()['sfx'], 'sfx_urls': sorted(set(u.split('/')[-1] for u in sf_urls)), 'errors_list': err_list, 'phaseA_errors': errA, 'phaseA2_errors': errA2}
    json.dump(report, open(f'{OUT}/v5624_verify_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('TOTAL %d/%d PASS  all_pass=%s  elapsed %.1fs' % (report['pass'], report['total'], report['all_pass'], report['elapsed_s']))
    try: B['b'].close()
    except Exception: pass
