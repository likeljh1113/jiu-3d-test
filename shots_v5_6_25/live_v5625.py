#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.25 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'   # /tmp 가 128MB tmpfs 라 --disable-dev-shm-usage 공유메모리가 차면 렌더러가 크래시 → 큰 디스크로
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_25'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    prev = R['checks'].get(name)
    if prev is not None:
        (PASS if prev['ok'] else FAIL)[0] -= 1
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:380])), flush=True)


def fetch(url, timeout=45):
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
        if st == 200 and b'v5.6.25' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5625_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# 2) 자산 200 체크
assets = ['assets/hideout/hideout_15p_empty.webp', 'assets/jiu3d_island_crossroads_v1.js', 'assets/jiu3d_continent_crossroads_v1.js',
          'assets/jiu3d_hideout_v5617.js', 'assets/fullbody_2d/fb_seiren_cutout.webp', 'names_800.json',
          'shots_v5_6_25/v5_6_25_board.png', 'shots_v5_6_25/v5625_verify_report.json', 'shots_v5_6_25/make_board_v5625.py',
          'shots_v5_6_25/verify_v5625.py', 'shots_v5_6_25/patch_5625.py', 'shots_v5_6_25/v5_6_25_final_report.md']
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a)
        sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_25/v5_6_25_board.png')})

# 3) 변경 자산 sha 일치
sha_list = ['assets/hideout/hideout_15p_empty.webp', 'assets/jiu3d_island_crossroads_v1.js', 'assets/jiu3d_continent_crossroads_v1.js', 'assets/jiu3d_hideout_v5617.js']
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

# 4) 슬림 확인 — 이전 shots(v5_6_24) 제거 · _work 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_24/v5_6_24_board.png', 'shots_v5_6_24/v5624_verify_report.json', 'shots_v5_6_25/_work/verify_run.log', 'shots_v5_6_25/_syntax.html', 'shots_v5_6_25/_mods_test.html']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

# 5) 라이브 브라우저 — 단계별 프레시 크롬(+크래시 재시도) · 오류 0 · 404 0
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
    pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
    return c, pg


def with_live(p, fn, tries=3):
    last = None
    for k in range(tries):
        c = None
        try:
            c, pg = open_live(p)
            fn(c, pg)
            return None
        except Exception as e:
            last = str(e)[:200]
            print('  (retry %d/%d after error: %s)' % (k + 1, tries, last), flush=True)
        finally:
            try: c and c.close()
            except Exception: pass
            time.sleep(1.2)
    return last


with sync_playwright() as p:
    # ── Step 1: 부팅 · v5625 API · 아지트 빈 15평 배경 + 내 동료 누끼 ──
    def step1(c, pg):
        js = lambda e, a=None: (pg.evaluate(e) if a is None else pg.evaluate(e, a))
        v0 = js("window.__JIU3D__.v5625.info()")
        ok('L05_live_boot_v5625', v0['version'] == 'v5.6.25' and v0['title'] == '《JIU ONLINE》 3D · v5.6.25 · 태초의 섬' and v0['badge'] == '3D · v5.6.25'
           and (v0['kicker'] or '').startswith('《JIU ONLINE》 3D') and v0['map'] == 'island' and v0['errors'] == 0
           and v0['hasIsland'] and v0['hasContinent'] and v0['isoZSpdMul'] == 1.28
           and any('jiu3d_island_crossroads_v1.js?v=5625' in x for x in v0['scripts'])
           and any('jiu3d_continent_crossroads_v1.js?v=5625' in x for x in v0['scripts'])
           and any('jiu3d_hideout_v5617.js?v=5625' in x for x in v0['scripts']),
           {'version': v0['version'], 'title': v0['title'], 'badge': v0['badge'], 'scripts': v0['scripts'], 'iso': v0['isoZSpdMul'], 'errors': v0['errors']})
        js("(()=>{const A=window.__JIU3D__; A.v5617.duel.setCompLv('karina', 3); return 1;})()")
        for g in ({'grade': 'legend', 'key': 'bella', 'lv': 5}, {'grade': 'epic', 'key': 'bea', 'lv': 4}, {'grade': 'rare', 'key': 'rare01_m_lord', 'lv': 2}):
            js("(o)=>window.__JIU3D__.debugGrant(o)", g)
        pg.wait_for_timeout(400)
        js("(()=>{const A=window.__JIU3D__; A.v5617.hideout.open(); return 1;})()")
        pg.wait_for_timeout(2800)
        hi = js("window.__JIU3D__.v5617.hideout.info()")
        nodes = hi['actorLayer']['nodes'] if hi.get('actorLayer') else []
        ok('L06_live_hideout_empty_bg_actors', hi['stage']['src'].startswith('assets/hideout/hideout_15p_empty.webp') and hi['stage']['nw'] == 1344 and hi['stage']['nh'] == 756
           and hi['actorCount'] == 4 and hi['rosterCounts']['party'] == 2 and hi['rosterCounts']['standby'] == 2
           and len(nodes) == 4 and all((n.get('img') or {}).get('ok') and (n.get('img') or {}).get('nw', 0) > 0 for n in nodes)
           and len(set(n['key'] for n in nodes)) == 4 and all('Lv.' in (n['tag'] or '') for n in nodes)
           and hi['actorLayer']['display'] != 'none',
           {'stage': hi['stage']['src'], 'actorCount': hi['actorCount'], 'counts': hi['rosterCounts'], 'keys': [n['key'] for n in nodes], 'tags': [n['tag'].replace('\n', ' ') for n in nodes]})
        pg.screenshot(path=f'{OUT}/live_v5625_hideout.png')
    e1 = with_live(p, step1)
    if e1: ok('L05_L06_live_crash', False, e1)

    # ── Step 2: 갈림길 비차단 배너 + 이동 모드 2버튼 ──
    def step2(c, pg):
        js = lambda e, a=None: (pg.evaluate(e) if a is None else pg.evaluate(e, a))
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 2)")
        js("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('pier_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
        pg.wait_for_timeout(300)
        js("window.__JIU3D__.v5625.zoneEnter('pier_meadow')"); pg.wait_for_timeout(500)
        bn = js("window.__JIU3D__.v5625.banner()")
        js("(id)=>window.__JIU3D__.v5625.clickOption(id)", bn['options'][0]['id'] if bn['options'] else 'x'); pg.wait_for_timeout(400)
        bn2 = js("window.__JIU3D__.v5625.banner()")
        pg.screenshot(path=f'{OUT}/live_v5625_banner.png')
        ok('L07_live_crossroad_banner', bn['visible'] and str(bn['crossroadId']).startswith('xr0') and bn['bannedHits'] == 0 and bn['overlay'] < 0.35 and len(bn['options']) >= 2
           and bn2['stage'] == 'travel' and [m['id'] for m in bn2['travelModes']] == ['fight', 'rush'] and all(m['svg'] for m in bn2['travelModes']) and bn2['bannedHits'] == 0,
           {'id': bn['crossroadId'], 'overlay': bn['overlay'], 'banned': bn['bannedHits'], 'modes': [m['label'] for m in bn2['travelModes']]})
    e2 = with_live(p, step2)
    if e2: ok('L07_live_crash', False, e2)

    # ── Step 3: 그냥 달려가기 실제 주행 → 도착 ──
    def step3(c, pg):
        js = lambda e, a=None: (pg.evaluate(e) if a is None else pg.evaluate(e, a))
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 2)")
        js("(()=>{const A=window.__JIU3D__; A.debugTimeMul(2); A.debugNoSpawn(true); A.debugClearAllEnemies(); return 1;})()")
        _wt = js("window.__JIU3D__.v5625.zoneTarget('pier_meadow')"); _rt = js("window.__JIU3D__.v5625.zoneTarget('west_coast')")
        js("(a)=>window.__JIU3D__.debugTeleport(a[0], a[1])", [_wt['x'] + (_rt['x'] - _wt['x']) * 0.42, _wt['z'] + (_rt['z'] - _wt['z']) * 0.42])
        pg.wait_for_timeout(400)
        js("window.__JIU3D__.v5625.startTravel('west_coast', 'rush')"); pg.wait_for_timeout(500)
        tr = js("window.__JIU3D__.v5625.travel()")
        hud = js("window.__JIU3D__.v5625.travelHud()")
        t0 = time.time(); last = tr
        while time.time() - t0 < 60:
            last = js("window.__JIU3D__.v5625.travel()")
            if not last['active']: break
            pg.wait_for_timeout(600)
        lr = last.get('last') or {}
        ok('L08_live_rush_travel_arrives', tr['active'] and tr['mode'] == 'rush' and hud and hud['on'] and lr.get('ok') and lr.get('reason') == 'arrived' and lr.get('mode') == 'rush' and lr.get('fights') == 0,
           {'start': {k: tr.get(k) for k in ('active', 'mode', 'zoneId', 'dist')}, 'hud': hud, 'last': lr})
    e3 = with_live(p, step3)
    if e3: ok('L08_live_crash', False, e3)

    # ── Step 4: 몹 리시 — 스폰 자리에서 9.2wu 유인 → 어그로 해제 · home 복귀 ──
    def step4(c, pg):
        js = lambda e, a=None: (pg.evaluate(e) if a is None else pg.evaluate(e, a))
        js("(()=>{const A=window.__JIU3D__; A.v5617.duel.setCompLv('karina', 20); A.debugTimeMul(2); A.debugNoSpawn(true); A.debugClearAllEnemies(); const t=A.v5625.zoneTarget('bridge_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
        pg.wait_for_timeout(600)
        ldr = js("window.__JIU3D__.v5625.travel().leader")
        js("(a)=>window.__JIU3D__.debugSpawn('poison_goblin', a[0], a[1])", [ldr['x'] + 3.5, ldr['z']])
        pg.wait_for_timeout(1300)
        l1 = [x for x in js("window.__JIU3D__.v5625.leash()") if x['kind'] == 'poison_goblin']
        ag = l1[0] if l1 else None
        ok('L09_live_leash_aggro', ag is not None and ag['target'] is not None and ag['leashR'] == 8, ag)
        if ag:
            uv = js("(a)=>window.__JIU3D__.v5616.nav.worldToUV(a[0], a[1])", [ag['homeX'] + 9.2, ag['homeZ']])
            js("(a)=>window.__JIU3D__.debugMoveEnemyUV(a[0], a[1])", [uv['u'], uv['v']])
            g2 = None
            for _ in range(20):
                pg.wait_for_timeout(250)
                cur0 = [x for x in js("window.__JIU3D__.v5625.leash()") if x['kind'] == 'poison_goblin']
                if not cur0: break
                g2 = cur0[0]
                if g2['returning']: break
            t0 = time.time(); lastl = g2
            while time.time() - t0 < 50:
                cur = [x for x in js("window.__JIU3D__.v5625.leash()") if x['kind'] == 'poison_goblin']
                if not cur: break
                lastl = cur[0]
                if (not lastl['returning']) and lastl['homeDist'] < 0.9: break
                pg.wait_for_timeout(500)
            ok('L10_live_leash_breaks_returns_home', g2 is not None and g2['returning'] and g2['target'] is None and g2['homeDist'] > 8.0
               and lastl is not None and (not lastl['returning']) and lastl['homeDist'] < 0.9,
               {'afterMove': g2 and {'hd': g2['homeDist'], 'ret': g2['returning'], 'tgt': g2['target']}, 'last': lastl and {'hd': lastl['homeDist'], 'ret': lastl['returning'], 'done': lastl.get('doneCount')}})
        else:
            ok('L10_live_leash_breaks_returns_home', False, 'no enemy')
    e4 = with_live(p, step4)
    if e4: ok('L09_L10_live_crash', False, e4)

    ok('L11_live_no_errors_404', not errs and not badr, {'errs': errs[:4], 'bad': badr[:4], 'errCount': len(errs)})

R['summary'] = {'pass': PASS[0], 'total': PASS[0] + FAIL[0], 'fail': FAIL[0]}
R['LIVEPASS'] = (FAIL[0] == 0 and PASS[0] > 0)
R['elapsed_s'] = round(time.time() - T0, 1)
json.dump(R, open(f'{OUT}/live_v5625_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS %s  %d/%d  elapsed %.1fs' % (R['LIVEPASS'], PASS[0], PASS[0] + FAIL[0], R['elapsed_s']))
sys.exit(0 if R['LIVEPASS'] else 2)
