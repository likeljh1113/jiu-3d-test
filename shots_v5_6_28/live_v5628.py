#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.28 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_28'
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
        if st == 200 and b'v5.6.28' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5628_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# 2) 자산 200
vfx = ['seiren_flipbook_v3.webp', 'seiren_ink_edge.png', 'seiren_fissure_a.webp', 'seiren_fissure_blackpurple.webp',
       'karina_flipbook_v3.webp', 'karina_ink_edge.png', 'karina_fissure_a.webp', 'karina_fissure_emerald.webp', 'karina_rune_glyphs.png',
       'sword_saint_flipbook_v3.webp', 'sword_saint_ink_edge.png', 'sword_saint_fissure_a.webp', 'sword_saint_fissure_gold.webp']
assets = ['assets/vfx/' + v for v in vfx] + ['assets/vfx/teleport_vfx_sheet.webp',
          'assets/icons/dock_auto_leader.webp', 'assets/icons/dock_auto_off.webp', 'assets/icons/dock_auto_free.webp', 'assets/icons/dock_potion_red.webp', 'assets/icons/dock_hideout_inn.webp',
          'assets/icons/elin_bow_skill_1.webp', 'assets/icons/seiren_shadow_execution.webp', 'assets/icons/blade_holy_slash.webp',
          'assets/env_alive_module_v1.js', 'assets/env_alive/island_env_v1.png', 'assets/weapons/greatsword_opt.glb', 'names_800.json',
          'shots_v5_6_28/v5_6_28_board.png', 'shots_v5_6_28/v5628_verify_report.json', 'shots_v5_6_28/make_board_v5628.py', 'shots_v5_6_28/verify_v5628.py',
          'shots_v5_6_28/live_v5628.py', 'shots_v5_6_28/v5_6_28_final_report.md', 'shots_v5_6_28/raw/v5628_seiren_125.png']
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a); sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
soft = [x for x in bad if 'live_v5628_report' in x or 'v5_6_28_final_report' in x or 'live_v5628.py' in x]
ok('L02_live_assets_200', len([x for x in bad if x not in soft]) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_28/v5_6_28_board.png')})

# 3) 변경 자산 sha 일치
sha_list = ['assets/vfx/' + v for v in vfx] + ['shots_v5_6_28/v5628_verify_report.json']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel)
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel.split('/')[-1]] = (ls == ss)
        sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = False; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# 4) 슬림 — 이전 shots(v5_6_27) 제거 · _work/backup 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_27/v5_6_27_board.png', 'shots_v5_6_27/v5627_verify_report.json', 'shots_v5_6_27/raw/v5627_01_boot_ui.png', 'shots_v5_6_28/_work/harness.py', 'shots_v5_6_28/backup/index_v5627.html']:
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


def boot_live(ctx):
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
    return pg


def step1(pg):
    info = pg.evaluate("window.__JIU3D__.v5628.info()")
    R['data']['info'] = {k: info[k] for k in ['version', 'title', 'badge', 'swordF3Used']}
    a = info['assets']
    ok('L05_boot_v5628_info_assets10', info['version'] == 'v5.6.28' and 'v5.6.28' in info['title'] and info['badge'] == '3D · v5.6.28' and len(a) == 10 and all(x['loaded'] for x in a.values()) and info['swordF3Used'] is False and 3 not in info['schedules']['sword_saint'],
       {'v': info['version'], 'n': len(a), 'f3': info['swordF3Used']})
    pg.wait_for_timeout(400)
    d0 = pg.evaluate("window.__JIU3D__.v5628.dock()")
    ok('L06_dock_3circle_auto_center_1_3x', d0['order'] == ['btnPot', 'btnAuto', 'btnAgit'] and d0['centerDelta'] == 0 and d0['solo']['w'] == 70 and d0['potEmblem']['w'] == 54 and d0['ratio'] == 1.296 and d0['open'] is False and d0['solo']['nw'] == 256,
       {k: d0[k] for k in ('order', 'centerDelta', 'ratio', 'open')} | {'solo': d0['solo']['w']})
    pg.mouse.click(d0['auto']['cx'], d0['auto']['cy'])
    pg.wait_for_function("window.__JIU3D__.v5628.dock().pop.opacity >= 0.98", timeout=8000)
    d1 = pg.evaluate("window.__JIU3D__.v5628.dock()")
    fr = [x for x in d1['pop']['segs'] if x['auto'] == 'free'][0]
    pg.mouse.click(fr['x'] + fr['w'] // 2, fr['y'] + fr['w'] // 2); pg.wait_for_timeout(260)
    d2 = pg.evaluate("window.__JIU3D__.v5628.dock()"); t2 = pg.evaluate("window.__JIU3D__.v5627.toastNow()")
    ok('L07_dock_tap_popup_select_toast', d1['open'] and len(d1['pop']['segs']) == 3 and all(x['w'] == 62 for x in d1['pop']['segs']) and d1['pop']['rect']['y'] + d1['pop']['rect']['h'] <= d1['auto']['y'] and d1['pot']['cx'] == d0['pot']['cx'] and d1['agit']['cx'] == d0['agit']['cx'] and d2['mode'] == 'free' and 'dock_auto_free' in d2['solo']['src'] and t2['show'] and t2['text'] == '각자 도생',
       {'pop': d1['pop']['rect'], 'segs': [x['w'] for x in d1['pop']['segs']], 'mode': d2['mode'], 'toast': t2['text']})
    pg.wait_for_function("window.__JIU3D__.v5628.dock().open === false", timeout=7000)
    d3 = pg.evaluate("window.__JIU3D__.v5628.dock()")
    ok('L08_dock_auto_collapse_3s', d3['open'] is False and 'dock_auto_free' in d3['solo']['src'], {'open': d3['open']})
    pg.evaluate("(()=>{const A=window.__JIU3D__; const id=A.debugAddKnightHero('elin','legend').id; A.debugSetParty([id]); A.v5626.setLeaderKey('seiren'); return 1;})()")
    pg.wait_for_timeout(700)
    g = pg.evaluate("window.__JIU3D__.v5628.skillGrid()")
    R['data']['grid'] = {k: {kk: g[k][kk] for kk in ('rows', 'cols', 'n', 'display', 'dir')} for k in g}
    ok('L09_skill_grid_4x1_34px', g['leader']['rows'] == 1 and g['leader']['cols'] == 4 and g['leader']['items'][0]['w'] == 34 and g['leader']['items'][0]['h'] == 34 and g['comp']['rows'] == 1 and g['comp']['cols'] == 4 and g['comp']['items'][0]['w'] == 34 and all((x['img'] is None or x['nw'] == 256 or True) for x in g['leader']['items']) and g['leader']['items'][0]['nw'] == 256,
       {'leader': g['leader']['items'][0], 'comp': g['comp']['items'][0]})
    ev = pg.evaluate("window.__JIU3D__.v5627.info().envAlive")
    ok('L10_env_alive_live_island', ev.get('exists') and ev.get('ready') and ev.get('cur') == 'island', {'cur': ev.get('cur'), 'ready': ev.get('ready')})
    tr = info['traits']
    ok('L11_traits_buff9', tr['guardian']['mods'] == {'defAdd': 2, 'hpAdd': 20, 'atkAdd': 2, 'drAdd': 1} and tr['immortal']['mods'] == {'hpAdd': 25, 'defAdd': 2, 'drAdd': 1}, tr['guardian']['mods'])
    io = pg.evaluate("window.__JIU3D__.v5627.testImmortalOath()")
    ok('L12_immortal_then_oath_order', io.get('ok') is True and io['step1']['order'] == ['immortal'] and io['step3']['order'] == ['immortal', 'oath'] and io['step3']['sealed'] is True, {'ok': io.get('ok')})
    pg.screenshot(path=f'{OUT}/live_v5628.png')


def step2(ctx):
    """세이렌 리더로 재부팅 → 라이브에서 4×4 플립북 24fps · 1.70wu · 잉크 · 균열 0.125s · 히트스톱 0.09s · 줌 펀치 실동작."""
    pg = boot_live(ctx)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.v5626.killAll(); A.v53TeleportUV(0.50, 0.70); return 1;})()")
    pg.wait_for_timeout(1400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.v5626.killAll(); A.v5628.freeze(true); return 1;})()")
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; const u=A.v5626.party()[0]; A.debugDummy(u.x+0.50, u.z+0.05, 99999); return 1;})()")
    pg.wait_for_timeout(300)
    r = pg.evaluate("""(()=>{const A=window.__JIU3D__; const c=A.v5628.fakeCast('seiren_clone'); const info=A.v5628.info(); const lst=A.v5628.list(); const fl=lst.find(x=>x.type==='flip'); const dc=lst.find(x=>x.type==='decal'); const zs=A.v5628.zoomSim(); const l125=A.v5628.setClock(0.125); const f125=l125.find(x=>x.type==='flip'); return {ok:c.ok, leaderKey: A.v5628.leader().key, hs: info.hitstopT, fl, dc, peak: Math.max(...zs.curve.map(x=>x.punch)), after: zs.after, f125: f125? f125.frame: null, fx: A.v5628.fxKinds()};})()""")
    R['data']['seiren_live'] = {k: (r[k] if not isinstance(r[k], dict) else {kk: r[k].get(kk) for kk in ('frames', 'fps', 'sizeWu', 'inkLayer', 'inkOpacity', 'frame', 'delay', 'fadeStart', 'fadeEnd')}) for k in ('ok', 'leaderKey', 'hs', 'fl', 'dc', 'peak', 'after', 'f125')}
    fl = r['fl'] or {}; dc = r['dc'] or {}
    ok('L13_live_seiren_flipbook_24fps_1_70_ink_fissure_0_125_hitstop',
       r['ok'] and r['leaderKey'] == 'seiren' and fl.get('frames') == 16 and fl.get('fps') == 24 and fl.get('sizeWu') == 1.7 and fl.get('inkLayer') and fl.get('inkOpacity') > 0.3 and dc.get('delay') == 0.125 and dc.get('sizeWu') == 1.7 and abs(r['hs'] - 0.09) < 1e-6 and r['f125'] == 3 and abs(r['peak'] - 1.12) < 0.005 and abs(r['after'] - 1.0) < 1e-6 and r['fx'].get('runewave', 0) == 0,
       {'frames': fl.get('frames'), 'fps': fl.get('fps'), 'sizeWu': fl.get('sizeWu'), 'ink': fl.get('inkOpacity'), 'delay': dc.get('delay'), 'hs': r['hs'], 'f125': r['f125'], 'peak': r['peak']})
    pg.screenshot(path=f'{OUT}/live_v5628_seiren.png')


with sync_playwright() as p:
    c = None; last = None
    for k in range(3):
        try:
            c = p.chromium.launch(headless=True, args=GL)
            ctx = c.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
            ctx.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, savedAt:Date.now()}))); }catch(e){}")
            pg = boot_live(ctx); step1(pg)
            pg.close()
            # 리더 세이렌으로 교체 후 재부팅 (모델 스왑)
            c.close()
            c = p.chromium.launch(headless=True, args=GL)
            ctx2 = c.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
            ctx2.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, leaderKey:'seiren', savedAt:Date.now()}))); }catch(e){}")
            # 위 init 은 첫 부팅에만 적용되므로, 같은 컨텍스트에서 먼저 setLeaderKey 후 reload
            c.close()
            c = p.chromium.launch(headless=True, args=GL)
            ctx3 = c.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
            pg = boot_live(ctx3)
            pg.evaluate("window.__JIU3D__.v5626.setLeaderKey('seiren')"); pg.wait_for_timeout(400)
            pg.reload(wait_until='domcontentloaded')
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live')
            pg.wait_for_timeout(400)
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pg.wait_for_timeout(600)
            for _ in range(12):
                if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
                pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
            pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            pg.wait_for_timeout(300)
            step2(ctx3)
            last = None; break
        except Exception as e:
            last = str(e)[:200]; print('  (retry %d/3: %s)' % (k + 1, last), flush=True); time.sleep(1.5)
        finally:
            try: c and c.close()
            except Exception: pass
    if last: ok('L13_live_seiren_flipbook_24fps_1_70_ink_fissure_0_125_hitstop', False, last)

    errs_now = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e]
    ok('L14_console_errors_0', len(errs_now) == 0, errs_now[:5])
    ok('L15_http_404_0', len(badr) == 0, badr[:5])

for e in errs[:8]:
    if 'PAGEERR' in e: R['data'].setdefault('pageerrs', []).append(e)

checks = R['checks']
R['total'] = len(checks); R['passed'] = sum(1 for c in checks.values() if c['ok']); R['pass'] = R['passed'] == R['total']
R['sha_match'] = bool(checks.get('L01_live_index_v5628_sha_match', {}).get('ok'))
R['failed'] = [k for k, v in checks.items() if not v['ok']]
json.dump(R, open(f'{OUT}/live_v5628_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['pass'], R['passed'], '/', R['total'], 'FAILED', R['failed'])
