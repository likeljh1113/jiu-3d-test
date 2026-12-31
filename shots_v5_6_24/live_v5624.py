#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.24 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_24'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:380])), flush=True)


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
        if st == 200 and b'v5.6.24' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5624_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

NEW_GLB = ['werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss']
NEW_SFX = ['sfx_boss_horn_lighthouse', 'sfx_boss_roar_bugbear', 'sfx_boss_chime_grove', 'sfx_bridge_waves_loop', 'sfx_seiren_reverse_slash', 'sfx_boss_cooldown_clear']

# 2) 자산 200 체크
assets = [f'assets/{k}_h35_opt.glb' for k in NEW_GLB] + [f'assets/sfx/{k}.ogg' for k in NEW_SFX] + [
    'assets/weapons/bow_opt.glb', 'assets/maps/silver_v4/walkable_mask.png', 'assets/maps/island_v2/walkable_mask.png', 'names_800.json',
    'shots_v5_6_24/v5_6_24_board.png', 'shots_v5_6_24/v5624_verify_report.json', 'shots_v5_6_24/make_board_v5624.py',
]
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a)
        sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_24/v5_6_24_board.png')})

# 3) 변경 자산 sha 일치
sha_list = [f'assets/{k}_h35_opt.glb' for k in NEW_GLB] + [f'assets/sfx/{k}.ogg' for k in NEW_SFX]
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
ok('L03_live_changed_assets_sha_match', sha_ok, {k.split('/')[-1]: v for k, v in sha_res.items()})

# 4) 슬림 확인 — 이전 shots 제거
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_23/v5_6_23_board.png', 'shots_v5_6_23/v5623_verify_report.json', 'shots_v5_6_22/v5_6_22_board.png']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

# 5) 라이브 브라우저 — 부팅 · v5624 API · 신규 10종 로드/출현 · 활 부착 · 발광 유충 틴트 · 존 풀 · SFX · teal
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
V = None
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
        pg.wait_for_timeout(1200)
        for _ in range(20):
            if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300)
        pg.mouse.click(640, 360); pg.wait_for_timeout(1500)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(400)

        def VV(): return pg.evaluate("window.__JIU3D__.v5624()")

        v0 = VV()
        def go_map(key):
            pg.evaluate("async (k)=>{ await window.__JIU3D__.switchMap(k); }", key)
            pg.wait_for_function("(k)=>window.__JIU3D__.state.map===k && window.__JIU3D__.state.playing", arg=key, timeout=180000)
            pg.wait_for_timeout(800)
            for _ in range(20):
                if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
                pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300)
            pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            pg.wait_for_timeout(400)

        ok('L05_live_boot_v5624', v0['version'] == 'v5.6.24' and v0['title'] == '《JIU ONLINE》 3D · v5.6.24 · 태초의 섬' and v0['badge'] == '3D · v5.6.24'
           and (v0['kicker'] or '').startswith('《JIU ONLINE》 3D') and v0['map'] == 'island' and v0['errors'] == 0,
           {'version': v0['version'], 'title': v0['title'], 'badge': v0['badge'], 'map': v0['map'], 'errors': v0['errors']})
        nm = {x['key']: x for x in v0['newModels']}
        ed = {x['key']: x for x in v0['enemyDefs']}
        exp_base = {'werewolf': 1.188, 'dark_elf_archer': 1.1, 'venom_spiderling': 0.406, 'silverweb_spinner': 0.656, 'cocoon_stalker': 0.813, 'abyssal_broodmother_boss': 1.688,
                    'amber_worker_ant': 0.531, 'soldier_ant': 0.719, 'glow_larva': 0.406, 'amber_queen_ant_boss': 1.625}
        ok('L06_live_models_defs', all(k in nm and nm[k]['inModelKeys'] and abs(nm[k]['base'] - exp_base[k]) < 0.001 and ed[k]['model'] == k and ed[k]['scale'] == 1 and ed[k]['grade'] is None for k in exp_base)
           and nm['werewolf']['inRiggedKeys'] and nm['dark_elf_archer']['inRiggedKeys'] and all(not nm[k]['inRiggedKeys'] for k in exp_base if k not in ('werewolf', 'dark_elf_archer'))
           and ed['glow_larva']['tint'] == [1.0, 0.8, 0.42] and ed['dark_elf_archer']['weaponKind'] == 'bow'
           and all(k in v0['mapModels']['silver_citadel'] for k in exp_base)
           and all(v0['zonePools']['w_spider'].get(k, 0) > 0 for k in ('venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'werewolf'))
           and all(v0['zonePools']['s_southroad'].get(k, 0) > 0 for k in ('amber_worker_ant', 'soldier_ant', 'glow_larva')),
           {'bases': {k: nm[k]['base'] for k in exp_base}, 'tint': ed['glow_larva']['tint'], 'poolW': v0['zonePools']['w_spider'], 'poolS': v0['zonePools']['s_southroad']})

        # ③ 백은의 성채 — 로드 + 실출현
        go_map('silver_citadel')
        for _ in range(80):
            vv = VV()
            if all(x['loaded'] for x in vv['newModels']): break
            pg.wait_for_timeout(500)
        vv = VV(); nm = {x['key']: x for x in vv['newModels']}
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5622SetBossCd('silver_citadel','king_bugbear', Date.now()+3600000); A.v5622SetBossCd('silver_citadel','morgana_boss', Date.now()+3600000);}catch(e){} return 1;})()")
        pg.wait_for_timeout(300)
        ok('L07_live_silver_loaded', all(nm[k]['loaded'] for k in exp_base) and all(nm[k]['rigTotalBones'] == 65 for k in ('werewolf', 'dark_elf_archer'))
           and all(nm[k]['staticTemplate'] and not nm[k]['tangent'] for k in exp_base if k not in ('werewolf', 'dark_elf_archer')),
           {k: [nm[k]['loaded'], nm[k]['rigTotalBones'], nm[k]['staticTemplate'], nm[k]['tangent']] for k in exp_base})

        def tp(u, v):
            pg.evaluate("(a)=>window.__JIU3D__.debugTeleport(window.__JIU3D__.v5621PortalWorld(a[0], a[1]).x, window.__JIU3D__.v5621PortalWorld(a[0], a[1]).z)", [u, v])
        spawns = {}
        tp(0.24207, 0.07513); pg.wait_for_timeout(500)
        for kind in ('werewolf', 'dark_elf_archer', 'venom_spiderling'):
            pg.evaluate("window.__JIU3D__.debugClearAllEnemies()"); pg.wait_for_timeout(250)
            ldr = pg.evaluate("window.__JIU3D__.teleportInfo().leader")
            r = pg.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", [kind, ldr['x'] + 0.70, ldr['z'] + 0.45])
            pg.wait_for_timeout(700)
            sw = [w for w in VV()['spawnedWeapons'] if w['variant'] == kind]
            spawns[kind] = {'spawn': r, 'weapons': sw[0]['weapons'] if sw else []}
        pg.screenshot(path=f'{OUT}/live_v5624_werewolf.png')
        pg.evaluate("window.__JIU3D__.setZoom(0)"); pg.wait_for_timeout(300)
        tp(0.53, 0.955); pg.wait_for_timeout(500)
        for kind in ('glow_larva', 'amber_queen_ant_boss'):
            pg.evaluate("window.__JIU3D__.debugClearAllEnemies()"); pg.wait_for_timeout(250)
            ldr = pg.evaluate("window.__JIU3D__.teleportInfo().leader")
            r = pg.evaluate("(a)=>window.__JIU3D__.debugSpawnVariant(a[0], a[1], a[2])", [kind, ldr['x'] + 0.70, ldr['z'] + 0.45])
            pg.wait_for_timeout(700)
            spawns[kind] = {'spawn': r}
        pg.screenshot(path=f'{OUT}/live_v5624_ants.png')
        ok('L08_live_spawn_10', all(spawns[k]['spawn'] for k in spawns)
           and spawns['werewolf']['spawn']['base'] == 1.188 and spawns['dark_elf_archer']['spawn']['base'] == 1.1
           and spawns['venom_spiderling']['spawn']['base'] == 0.406 and spawns['glow_larva']['spawn']['base'] == 0.406
           and spawns['glow_larva']['spawn']['colors'][0] == '#ffcc6b' and spawns['amber_queen_ant_boss']['spawn']['boss'] is True
           and spawns['werewolf']['spawn']['colors'][0] == '#fffcf9'
           and len(spawns['dark_elf_archer']['weapons']) == 1 and spawns['dark_elf_archer']['weapons'][0]['asset'] == 'bow'
           and spawns['dark_elf_archer']['weapons'][0]['bone'] == 'LeftHand' and spawns['dark_elf_archer']['weapons'][0]['ready'],
           {k: {'base': v['spawn'].get('base'), 'color': (v['spawn'].get('colors') or [None])[0], 'boss': v['spawn'].get('boss'), 'weapons': v.get('weapons')} for k, v in spawns.items()})
        pg.evaluate("window.__JIU3D__.debugClearAllEnemies()")

        # 존 풀 자연 스폰 (라이브 실측)
        tp(0.24207, 0.07513); pg.wait_for_timeout(350)
        rw = pg.evaluate("window.__JIU3D__.debugRollEnemyKind(3000)")
        tp(0.53, 0.955); pg.wait_for_timeout(350)
        rs = pg.evaluate("window.__JIU3D__.debugRollEnemyKind(3000)")
        ok('L09_live_zone_pools', rw['zone'] == 'w_spider' and all(rw['counts'].get(k, 0) > 50 for k in ('venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'werewolf'))
           and rs['zone'] == 's_southroad' and all(rs['counts'].get(k, 0) > 50 for k in ('amber_worker_ant', 'soldier_ant', 'glow_larva')),
           {'w_spider': rw['counts'], 's_southroad': rs['counts']})

        # SFX — 팩 로드 · 대교 파도 루프 · 등대지기 뱃고동 · 격파 클리어 벨 · 음소거
        sf = VV()['sfx']
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5622SetBossCd('bridge','lighthouse_keeper', null);}catch(e){} return 1;})()")
        go_map('bridge')
        pg.wait_for_timeout(2800)
        sf1 = VV()['sfx']
        if sf1['packPlays'].get('boss_horn_lighthouse', 0) < 1:
            pg.wait_for_timeout(2500); sf1 = VV()['sfx']
        pg.screenshot(path=f'{OUT}/live_v5624_bridge.png')
        pg.evaluate("window.__JIU3D__.debugKillAll()"); pg.wait_for_timeout(900)
        sf2 = VV()['sfx']
        pg.evaluate("window.__JIU3D__.setSound(false)"); pg.wait_for_timeout(500)
        sf3 = VV()['sfx']
        pg.evaluate("window.__JIU3D__.setSound(true)"); pg.wait_for_timeout(700)
        sf4 = VV()['sfx']
        ok('L10_live_sfx', sf['packLoadedCount'] == 6 and not sf['packFailed'] and sf['ctxState'] == 'running'
           and sf1['loopKey'] == 'bridge_waves_loop' and sf1['loopActive'] and sf1['loopSrcLoop'] and 0.30 < (sf1['loopGain'] or 0) <= 0.42
           and sf1['packPlays'].get('boss_horn_lighthouse', 0) >= 1 and sf2['packPlays'].get('boss_cooldown_clear', 0) >= 1
           and (not sf3['loopActive']) and sf3['loopKey'] == '' and sf4['loopActive'] and sf4['loopKey'] == 'bridge_waves_loop',
           {'loaded': sf['packLoadedCount'], 'plays': sf2['packPlays'], 'loopBridge': [sf1['loopKey'], sf1['loopActive'], sf1['loopGain']], 'muted': sf3['loopActive'], 'unmuted': sf4['loopActive']})

        # 'teal' 무음 버그 수정 — 라이브 index 소스 + 스위치 실측
        teal_calls = idx_b.count(b"sfxPlay('teal')") if idx_b else -1
        before = VV()['sfx']['played']
        for nm_sfx in ('teal', 'potion', 'teleport'):
            pg.evaluate("(n)=>window.__JIU3D__.debugSfx(n)", nm_sfx); pg.wait_for_timeout(120)
        after = VV()['sfx']['played']
        ok('L11_live_teal_fixed', teal_calls == 0 and b"case 'teal':" in idx_b and b"sfxPlay('potion')" in idx_b and idx_b.count(b"sfxPlay('teleport')") == 2
           and (after.get('teal', 0) - before.get('teal', 0)) >= 1 and (after.get('potion', 0) - before.get('potion', 0)) >= 1 and (after.get('teleport', 0) - before.get('teleport', 0)) >= 1,
           {'tealCalls': teal_calls, 'before': before, 'after': after})

        vf = VV()
        ok('L12_live_no_errors_404', vf['errors'] == 0 and not errs and not badr, {'errors': vf['errors'], 'errs': errs[:3], 'bad': badr[:3]})
    except Exception as e:
        ok('L99_live_exception', False, str(e)[:300])
    try:
        b.close()
    except Exception:
        pass

R['summary'] = {'pass': PASS[0], 'total': PASS[0] + FAIL[0], 'fail': FAIL[0]}
R['LIVEPASS'] = (FAIL[0] == 0 and PASS[0] > 0)
R['elapsed_s'] = round(time.time() - T0, 1)
json.dump(R, open(f'{OUT}/live_v5624_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS %s  %d/%d  elapsed %.1fs' % (R['LIVEPASS'], PASS[0], PASS[0] + FAIL[0], R['elapsed_s']))
sys.exit(0 if R['LIVEPASS'] else 2)
