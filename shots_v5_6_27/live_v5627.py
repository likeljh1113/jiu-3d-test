#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.27 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_27'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    prev = R['checks'].get(name)
    if prev is not None: (PASS if prev['ok'] else FAIL)[0] -= 1
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:360])), flush=True)


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# 1) Pages 전파 대기 (최대 300초)
idx_b = None; served_sha = None
for i in range(100):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.27' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5627_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# 2) 자산 200
assets = ['assets/icons/dock_auto_leader.webp', 'assets/icons/dock_auto_off.webp', 'assets/icons/dock_auto_free.webp', 'assets/icons/dock_potion_red.webp', 'assets/icons/dock_hideout_inn.webp',
          'assets/icons/elin_bow_skill_1.webp', 'assets/icons/elin_bow_skill_2.webp', 'assets/icons/seiren_shadow_execution.webp', 'assets/icons/bonus_elin_moonlight_arrow.webp',
          'assets/icons/blade_steel_whirl.webp', 'assets/icons/blade_holy_slash.webp', 'assets/icons/blade_judgment_drop.webp', 'assets/icons/blade_fate_cleave.webp',
          'assets/icons/necro_grasp_of_dead.webp', 'assets/icons/necro_wraith_burst.webp', 'assets/icons/necro_soul_monarch.webp', 'assets/icons/bonus_necro_grave_bind.webp',
          'assets/icons/common_smash.webp', 'assets/icons/common_shadow_dagger.webp', 'assets/icons/common_piercing_arrow.webp', 'assets/icons/common_fireball.webp', 'assets/icons/common_piercing_thrust.webp',
          'assets/env_alive_module_v1.js', 'assets/env_alive/manifest.json', 'assets/env_alive/island_env_v1.png', 'assets/env_alive/island_flow_v1.png', 'assets/env_alive/bridge_env_v1.png',
          'assets/env_alive/highway_env_v1.png', 'assets/env_alive/silver_citadel_env_v1.png', 'assets/env_alive/cherry_path_env_v1.png', 'assets/env_alive/fairy_forest_env_v1.png',
          'assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/shade_occl_mask.png', 'assets/weapons/greatsword_opt.glb',
          'names_800.json', 'shots_v5_6_27/v5_6_27_board.png', 'shots_v5_6_27/v5627_verify_report.json', 'shots_v5_6_27/make_board_v5627.py',
          'shots_v5_6_27/verify_v5627.py', 'shots_v5_6_27/raw/v5627_40_xr_compact.png']
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a); sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
soft_missing = [x for x in bad if 'live_v5627_report' in x or 'final_report' in x or 'live_v5627.py' in x]
ok('L02_live_assets_200', len([x for x in bad if x not in soft_missing]) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_27/v5_6_27_board.png')})

# 3) 변경 자산 sha 일치
sha_list = ['assets/icons/dock_auto_leader.webp', 'assets/icons/dock_auto_off.webp', 'assets/icons/dock_auto_free.webp', 'assets/icons/dock_potion_red.webp', 'assets/icons/dock_hideout_inn.webp',
            'assets/icons/seiren_shadow_execution.webp', 'assets/icons/blade_holy_slash.webp', 'assets/icons/common_fireball.webp',
            'assets/env_alive_module_v1.js', 'assets/env_alive/island_env_v1.png', 'assets/env_alive/bridge_env_v1.png',
            'assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/shade_occl_mask.png', 'assets/weapons/greatsword_opt.glb',
            'shots_v5_6_27/v5_6_27_board.png', 'shots_v5_6_27/v5627_verify_report.json']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel)
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel.split('/')[-1]] = {'match': ls == ss, 'live': ss[:12], 'local': ls[:12]}
        sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = {'err': str(e)[:80]}; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# 4) 슬림 — 이전 shots(v5_6_26) 제거 · _work/backup 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_26/v5_6_26_board.png', 'shots_v5_6_26/v5626_verify_report.json', 'shots_v5_6_25/v5_6_25_board.png', 'shots_v5_6_27/_work/harness.py', 'shots_v5_6_27/backup/index_v5626.html']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

# 5) 라이브 브라우저
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


def open_live(p):
    c = p.chromium.launch(headless=True, args=GL)
    ctx = c.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    ctx.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, savedAt:Date.now()}))); }catch(e){}")
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1000)
    for _ in range(20):
        if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300)
    pg.wait_for_timeout(600)
    for _ in range(10):
        if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
    return c, pg


with sync_playwright() as p:
    def step1(c, pg):
        info = pg.evaluate("window.__JIU3D__.v5627.info()")
        R['data']['info'] = {k: info[k] for k in ['version', 'title', 'badge', 'iconVer', 'islandMaskVer', 'envScript', 'gap']}
        ok('L05_boot_v5627_info', info['version'] == 'v5.6.27' and 'v5.6.27' in info['title'] and info['badge'] == '3D · v5.6.27' and info['iconVer'] == '5627' and info['islandMaskVer'] == '5627' and info['gap']['gap'] == 6, R['data']['info'])
        pg.wait_for_timeout(500)
        dm = pg.evaluate("window.__JIU3D__.v5627.dockMeasure()")
        R['data']['dockMeasure'] = dm
        ok('L06_dock5_fullcolor_auto_1_3x_gap6', dm['autoEmblem']['w'] == 70 and dm['potEmblem']['w'] == 54 and dm['agitEmblem']['w'] == 54 and 1.25 <= dm['ratio'] <= 1.35 and dm['segTexts'] == ['', '', ''] and dm['autoEmblem']['nw'] == 256 and dm['potEmblem']['nw'] == 256 and dm['agitEmblem']['nw'] == 256, dm)
        ab = pg.evaluate("(()=>{const r=document.getElementById('btnAuto').getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height};})()")
        pg.mouse.click(ab['x'] + ab['w'] * 0.85, ab['y'] + ab['h'] / 2); pg.wait_for_timeout(260)
        t3 = pg.evaluate("window.__JIU3D__.v5627.toastNow()")
        pg.wait_for_timeout(900)
        pg.mouse.click(ab['x'] + ab['w'] * 0.15, ab['y'] + ab['h'] / 2); pg.wait_for_timeout(260)
        t1 = pg.evaluate("window.__JIU3D__.v5627.toastNow()")
        ok('L07_auto_toast_0_8s', t3['text'] == '각자 도생' and t3['show'] and t1['text'] == '리더 점사' and t1['show'] and t1['top'] < 60, [t3, t1])
        pg.wait_for_timeout(900)
        ls = pg.evaluate("window.__JIU3D__.v5627.liveSlots()")
        R['data']['liveSlots'] = ls
        ok('L08_skill_icons_live_webp', len(ls) == 4 and all((x['img'] or '').startswith('assets/icons/') and x['nw'] == 256 and not x['lol'] for x in ls) and 'blade_holy_slash' in ls[0]['img'] and 'blade_judgment_drop' in ls[2]['img'] and 'blade_fate_cleave' in ls[3]['img'], ls)
        ev = pg.evaluate("window.__JIU3D__.v5627.info().envAlive")
        R['data']['envAlive'] = ev
        ok('L09_env_alive_live_island', ev.get('exists') and ev.get('ready') and ev.get('cur') == 'island' and ev.get('map', {}).get('src') == 'mask' and ev.get('map', {}).get('parts') == 84 and (ev.get('drawMs') or 9) <= 5, {'ready': ev.get('ready'), 'map': ev.get('map'), 'drawMs': ev.get('drawMs')})
        tr = info['traits']
        ok('L10_traits_buff9', tr['guardian']['mods'] == {'defAdd': 2, 'hpAdd': 20, 'atkAdd': 2, 'drAdd': 1} and tr['immortal']['mods'] == {'hpAdd': 25, 'defAdd': 2, 'drAdd': 1} and tr['sageking']['mods'].get('delayMul') == 0.98 and tr['fatelord']['mods'].get('critAdd') == 4, [tr['guardian']['mods'], tr['immortal']['mods'], tr['sageking']['mods'], tr['fatelord']['mods']])
        io = pg.evaluate("window.__JIU3D__.v5627.testImmortalOath()")
        R['data']['immortalOath'] = io
        ok('L11_immortal_then_oath_order', io.get('ok') is True and io['step1']['order'] == ['immortal'] and io['step3']['order'] == ['immortal', 'oath'] and io['step3']['sealed'] is True and io['step3']['vowTriggers'] == 1, {'ok': io.get('ok'), 's1': io.get('step1'), 's3': io.get('step3')})
        pg.screenshot(path=f'{OUT}/live_v5627.png')
        # xrBanner 컴팩트 · 25초 · [자세히] 정지
        pg.evaluate("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones()")
        pg.evaluate("window.__JIU3D__.v5617.duel.setCompLv('karina', 2)")
        pg.evaluate("window.__JIU3D__.v5625.resetSeenZones()")
        pg.wait_for_timeout(200)
        pg.evaluate("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('pier_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
        pg.wait_for_timeout(300)
        pg.evaluate("window.__JIU3D__.v5625.zoneEnter('pier_meadow')")
        pg.wait_for_timeout(500)
        bn = pg.evaluate("window.__JIU3D__.v5625.banner()")
        R['data']['xrBanner'] = {'visible': bn['visible'], 'rect': bn['rect'], 'autoMs': bn['autoMs'], 'deadlineLeftMs': bn['deadlineLeftMs'], 'title': bn['title'], 'overlay': bn['overlay'], 'textLen': len(bn['text'])}
        ok('L12_xr_banner_compact_460_25s', bn['visible'] and bn['rect']['w'] == 460 and bn['rect']['h'] <= 180 and bn['autoMs'] == 25000 and bn['deadlineLeftMs'] > 22000 and bn['title'] == '부두 갈림길' and bn['overlay'] <= 0.15, R['data']['xrBanner'])
        pg.screenshot(path=f'{OUT}/live_v5627_banner.png')
        pg.click('#xrBanner [data-xr-more]'); pg.wait_for_timeout(250)
        bn2 = pg.evaluate("window.__JIU3D__.v5625.banner()")
        tb1 = pg.evaluate("document.querySelector('#xrTimer b').textContent")
        pg.wait_for_timeout(1200)
        tb2 = pg.evaluate("document.querySelector('#xrTimer b').textContent")
        bn3 = pg.evaluate("window.__JIU3D__.v5625.banner()")
        ok('L13_xr_detail_open_pause_timer', bn2['paused'] is True and bn3['paused'] is True and tb1 == tb2 and ('냄새' in bn2['text']) and ('서부 해안가는 사람 발길이' in bn2['text']), {'paused': bn2['paused'], 'tb': [tb1, tb2], 'len': len(bn2['text'])})
        pg.click('#xrBanner [data-xr-more]'); pg.wait_for_timeout(200)
        bn4 = pg.evaluate("window.__JIU3D__.v5625.banner()")
        ok('L14_xr_detail_close_resume', bn4['paused'] is False and bn4['deadlineLeftMs'] > 21000, {'paused': bn4['paused'], 'left': bn4['deadlineLeftMs']})
        errs_now = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e]
        ok('L15_console_errors_0', len(errs_now) == 0, errs_now[:5])
        ok('L16_http_404_0', len(badr) == 0, badr[:5])

    last = None
    for k in range(3):
        c = None
        try:
            c, pg = open_live(p); step1(c, pg); last = None; break
        except Exception as e:
            last = str(e)[:200]; print('  (retry %d/3: %s)' % (k + 1, last), flush=True)
        finally:
            try: c and c.close()
            except Exception: pass
            time.sleep(1.5)
    if last: ok('L05_boot_v5627_info', False, last)

for e in errs[:8]:
    if 'PAGEERR' in e: R['data'].setdefault('pageerrs', []).append(e)

checks = R['checks']
R['total'] = len(checks); R['passed'] = sum(1 for c in checks.values() if c['ok']); R['pass'] = R['passed'] == R['total']
R['sha_match'] = bool(checks.get('L01_live_index_v5627_sha_match', {}).get('ok'))
R['failed'] = [k for k, v in checks.items() if not v['ok']]
json.dump(R, open(f'{OUT}/live_v5627_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['pass'], R['passed'], '/', R['total'], 'FAILED', R['failed'])
