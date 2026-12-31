#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.26 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_26'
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
        if st == 200 and b'v5.6.26' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5626_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# 2) 자산 200
assets = ['assets/jiu3d_hideout_v5617.js', 'assets/jiu3d_hero_stories_selene.js', 'assets/jiu3d_hero_stories_ui.js',
          'assets/portraits/selene.webp', 'assets/fullbody_2d/fb_selene_cutout.webp', 'assets/jiu3d_codex_synth_core.js', 'assets/codex_ui_core.js',
          'assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/shade_occl_mask.png', 'assets/maps/silver_v4/walkable_mask.png',
          'assets/maps/fairy_v2/walkable_mask.png', 'assets/maps/cherry_v3/walkable_mask.png', 'assets/maps/gateway_v4/walkable_mask.png', 'assets/maps/bridge_v1/walkable_mask.png',
          'names_800.json', 'shots_v5_6_26/v5_6_26_board.png', 'shots_v5_6_26/v5626_verify_report.json', 'shots_v5_6_26/live_v5626_report.json',
          'shots_v5_6_26/make_board_v5626.py', 'shots_v5_6_26/verify_v5626.py', 'shots_v5_6_26/live_v5626.py', 'shots_v5_6_26/v5_6_26_final_report.md',
          'shots_v5_6_26/walk_audit_report_v5626_recheck.json', 'shots_v5_6_26/raw/v5626_12_seiren_execution.png', 'shots_v5_6_26/bow/v5626_elin_draw_left.jpg']
if os.path.exists(f'{OUT}/live_v5626_report.json'): pass
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a); sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
soft_missing = [x for x in bad if 'live_v5626_report' in x or 'final_report' in x or 'live_v5626.py' in x]
ok('L02_live_assets_200', len([x for x in bad if x not in soft_missing]) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_26/v5_6_26_board.png')})

# 3) 변경 자산 sha 일치
sha_list = ['assets/jiu3d_hideout_v5617.js', 'assets/jiu3d_hero_stories_selene.js', 'assets/portraits/selene.webp', 'assets/fullbody_2d/fb_selene_cutout.webp',
            'assets/jiu3d_codex_synth_core.js', 'assets/codex_ui_core.js', 'assets/maps/island_v2/walkable_mask.png', 'assets/maps/silver_v4/walkable_mask.png',
            'shots_v5_6_26/v5_6_26_board.png', 'shots_v5_6_26/v5626_verify_report.json']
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

# 4) 슬림 — 이전 shots(v5_6_25) 제거 · _work/backup 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_25/v5_6_25_board.png', 'shots_v5_6_25/v5625_verify_report.json', 'shots_v5_6_26/_work/final_ui.log', 'shots_v5_6_26/backup/index.html', 'shots_v5_6_25/_work/verify_run.log']:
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
        info = pg.evaluate("window.__JIU3D__.v5626.info()")
        R['data']['info'] = {k: info[k] for k in ['version', 'title', 'isoZ', 'starter', 'mounts', 'selene', 'siren', 'story']}
        ok('L05_boot_v5626_info', info['version'] == 'v5.6.26' and 'v5.6.26' in info['title'] and info['starter']['key'] == 'sword_saint_v4' and info['isoZ'] == 2.8 and info['story']['count'] == 16, [info['title'], info['starter'], info['isoZ'], info['story']])
        ok('L06_dock3_hudquick_mapbar_gone', info['mounts']['dockBtns'] == ['btnAuto', 'btnPot', 'btnAgit'] and info['mounts']['hudQuick'] == ['btnBgm', 'btnLite', 'btnSettings'] and pg.evaluate("window.__JIU3D__.v5626.mapSwitchShown().visible") is False, info['mounts'])
        ok('L07_selene_siren', info['selene']['model'] and info['selene']['title'] == '은발의 잔월' and info['siren']['active']['name'] == '그림자 처형' and info['siren']['cloneAtkBonus'] == 0, [info['selene']['title'], info['siren']['active']])
        pg.click('#btnPot'); pg.wait_for_timeout(350)
        rows = pg.evaluate("Array.from(document.querySelectorAll('#ppGrid .pp-row')).map(r=>r.dataset.pot)")
        ok('L08_potion_popup_4rows', rows == ['green', 'clear', 'hi', 'red'], rows)
        pg.screenshot(path=f'{OUT}/live_v5626_potion.png')
        pg.mouse.click(640, 180); pg.wait_for_timeout(300)
        ab = pg.evaluate("(()=>{const r=document.getElementById('btnAuto'); return {segs:Array.from(r.querySelectorAll('.as-seg')).map(s=>s.dataset.auto), mode:r.dataset.mode, rect:r.getBoundingClientRect().toJSON()};})()")
        pg.mouse.click(ab['rect']['x'] + ab['rect']['width'] * 0.85, ab['rect']['y'] + ab['rect']['height'] / 2); pg.wait_for_timeout(300)
        m2 = pg.evaluate("document.getElementById('btnAuto').dataset.mode")
        pg.mouse.click(ab['rect']['x'] + ab['rect']['width'] * 0.15, ab['rect']['y'] + ab['rect']['height'] / 2); pg.wait_for_timeout(300)
        m3 = pg.evaluate("document.getElementById('btnAuto').dataset.mode")
        ok('L09_auto_3seg_switch', ab['segs'] == ['leader', 'off', 'free'] and m2 == 'free' and m3 == 'leader', [ab['segs'], m2, m3])
        pg.evaluate("window.__JIU3D__.v53TeleportUV(0.50, 0.70)"); pg.wait_for_timeout(1400)
        pg.evaluate("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll(); window.__JIU3D__.setAuto(false)")
        pg.wait_for_timeout(300)
        pg.evaluate("window.__JIU3D__.v5626.setLeaderKey('seiren')"); pg.wait_for_timeout(1100)
        sp_ok = False
        for (ox, oz) in [(1.0, 0.2), (0.9, -0.3), (-1.0, 0.2), (0.2, 1.0), (0.2, -1.0), (1.2, 0.6)]:
            r0 = pg.evaluate("(a)=>window.__JIU3D__.debugSpawnAtOffset('slime', a[0], a[1])", [ox, oz])
            if r0: sp_ok = True; break
        pg.wait_for_timeout(200)
        pg.evaluate("window.__JIU3D__.v5626.hitEnemy(0)"); pg.wait_for_timeout(150)
        pg.evaluate("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(1400)
        pl = pg.evaluate("window.__JIU3D__.v5626.plates()"); rings = pg.evaluate("window.__JIU3D__.v5626.sceneRings()")
        vis_rings = [r for r in (rings or []) if r.get('vis')]
        R['data']['plates'] = pl
        ok('L10_plates_above_head_rings_0', sp_ok and len(pl) >= 1 and all(x['belowHeadPx'] is not None and -90 <= x['belowHeadPx'] <= 2 for x in pl) and vis_rings == [], {'spawned': sp_ok, 'plates': pl, 'rings': rings})
        pg.screenshot(path=f'{OUT}/live_v5626.png')
        nav = pg.evaluate("(()=>{const n=window.__JIU3D__.navInfo(); return {ready:n.ready, open:n.openCells};})()")
        ok('L11_nav_ready', nav['ready'] is True and nav['open'] > 30000, nav)
        errs_now = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e]
        ok('L12_console_errors_0', len(errs_now) == 0, errs_now[:5])
        ok('L13_http_404_0', len(badr) == 0, badr[:5])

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
    if last: ok('L05_boot_v5626_info', False, last)

for e in errs[:8]:
    if 'PAGEERR' in e: R['data'].setdefault('pageerrs', []).append(e)

checks = R['checks']
R['total'] = len(checks); R['passed'] = sum(1 for c in checks.values() if c['ok']); R['pass'] = R['passed'] == R['total']
R['sha_match'] = bool(checks.get('L01_live_index_v5626_sha_match', {}).get('ok'))
R['failed'] = [k for k, v in checks.items() if not v['ok']]
json.dump(R, open(f'{OUT}/live_v5626_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['pass'], R['passed'], '/', R['total'], 'FAILED', R['failed'])
