#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.33 — 라이브(GitHub Pages) 검증 (LIVEPASS)."""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_33'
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
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:260])), flush=True)


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def save_report():
    R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'livepass': FAIL[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S')}
    json.dump(R, open(f'{OUT}/live_v5633_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

idx_b = None; served_sha = None
for i in range(90):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.33' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5633_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0)})

assets = ['assets/jiu3d_gear_dungeon_v5633.js?v=5633', 'assets/minotaur_h35_opt.glb', 'assets/abyssal_ogre_king_h35_opt.glb', 'assets/lich_h35_opt.glb', 'assets/golden_baphomet_h35_opt.glb',
          'assets/maps/island_v2/shade_occl_mask.png?v=5633', 'assets/maps/island_v2/walkable_mask.png?v=5633',
          'assets/maps/lumen_f1/tile_r0_c0.webp', 'assets/maps/lumen_f5/walkable_mask.png?v=5632']
for n in range(1, 6):
    assets += [f'assets/maps/gear_f{n}/tile_r0_c0.webp', f'assets/maps/gear_f{n}/tile_r5_c5.webp', f'assets/maps/gear_f{n}/walkable_mask.png?v=5633', f'assets/maps/gear_f{n}/shade_occl_mask.png?v=5633', f'assets/maps/gear_f{n}/minimap.jpg', f'assets/maps/gear_f{n}/mask_meta.json?v=5633']
assets += ['shots_v5_6_33/v5_6_33_board.png', 'shots_v5_6_33/metrics_v5633.json', 'shots_v5_6_33/v5_6_33_final_report.md', 'names_800.json']
bad = []
for a in assets:
    try:
        st, b = fetch(BASE + a)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6]})

sha_list = ['index.html', 'assets/jiu3d_gear_dungeon_v5633.js', 'assets/minotaur_h35_opt.glb', 'assets/abyssal_ogre_king_h35_opt.glb', 'assets/lich_h35_opt.glb', 'assets/golden_baphomet_h35_opt.glb',
            'assets/maps/island_v2/shade_occl_mask.png'] + [f'assets/maps/gear_f{n}/{f}' for n in range(1, 6) for f in ('walkable_mask.png', 'shade_occl_mask.png')]
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel + '?cb=' + str(int(time.time() * 1000)))
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel.split('/')[-1] if 'maps/gear_f' not in rel else rel.split('maps/')[1]] = (ls == ss); sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = False; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

gone_ok = True; gone_res = {}
for a in ['shots_v5_6_32/v5_6_32_board.png', 'shots_v5_6_32/patch_5632_a.py', 'shots_v5_6_32/raw/v5632_01_settings_open.png',
          'shots_v5_6_33/_work/harness.py', 'shots_v5_6_33/backup/index_before_v5633.html', 'shots_v5_6_33/raw/v5633_01_bag_gear.png']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

with sync_playwright() as p:
    br = p.chromium.launch(headless=True, args=GL)
    ctx = br.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live5633')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1500)
    for _ in range(60):
        stt = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if stt.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300); continue
        if stt.get('playing'):
            break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(700)
    for _ in range(12):
        if not pg.evaluate("window.__JIU3D__.trailerInfo().open"):
            break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300)
    pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(600)
    ev = pg.evaluate
    ls_before = ev("Object.keys(localStorage).sort()")

    info = ev("window.__JIU3D__.v5633.info()")
    title = ev("document.title"); badge = ev("(document.querySelector('.hud-badge')||{}).textContent||''")
    gd = ev("window.__JIU3D__.v5633.gearDungeon()")
    ok('L05_live_boot_v5633', info.get('version') == 'v5.6.33' and 'v5.6.33' in title and 'v5.6.33' in badge and gd.get('gearKeys') == ['gear_f1', 'gear_f2', 'gear_f3', 'gear_f4', 'gear_f5'] and gd.get('lumenKeys') == ['lumen_f1', 'lumen_f2', 'lumen_f3', 'lumen_f4', 'lumen_f5'],
       {'v': info.get('version'), 'title': title[:50], 'badge': badge, 'gearKeys': gd.get('gearKeys')})
    save_report()

    # L06 격자 가방 (실 UI)
    ev("window.__JIU3D__.debugSetLumen(250000)")
    g1 = ev("window.__JIU3D__.gearGive('armor','epic',60)")
    ev("window.__JIU3D__.v5633.openBag('bag')"); pg.wait_for_timeout(400)
    ev("window.__JIU3D__.v5633.bagSetCat('gear')"); pg.wait_for_timeout(350)
    ev("window.__JIU3D__.v5633.bagSelect('" + str(g1['id']) + "')"); pg.wait_for_timeout(300)
    bi = ev("window.__JIU3D__.v5633.bagInfo()")
    pg.click('#v5633BagDetail .v5633-btn.primary'); pg.wait_for_timeout(400)
    eq = ev("window.__JIU3D__.equipInfo('karina')")
    bi2 = ev("window.__JIU3D__.v5633.bagInfo()")
    ok('L06_live_grid_bag_tabs_grid_equip', len(bi['tabs']) == 6 and bi['cols'] == 7 and bi['slotSize']['w'] == 64 and bi['slotOverlapPairs'] == 0 and bi['hasZeroText'] is False and ('장착 비교' in bi['detailText'] or '빈 슬롯' in bi['detailText']),
       {'tabs': [t['id'] for t in bi['tabs']], 'cols': bi['cols'], 'slot': bi['slotSize'], 'zero': bi['hasZeroText']})
    ok('L07_live_bag_equip_one_tap', eq.get('armor', {}).get('name') == g1['name'] and bi2['filled'] == bi['filled'] - 1, {'equip': eq, 'filled': (bi['filled'], bi2['filled'])})
    ev("window.__JIU3D__.v5633.bagSetTab('enhance')"); pg.wait_for_timeout(400)
    bh = ev("window.__JIU3D__.v5633.bagInfo()")
    pips = ev("document.querySelectorAll('#v5633BagDetail .v5633-pip').length")
    ok('L08_live_bag_enhance_pips', pips == 9 and '성공률 100%' in bh['detailText'] and '안전 +' in bh['detailText'] and '최대 +9' in bh['detailText'], {'pips': pips, 'detail': bh['detailText'][:160]})
    save_report()

    # L09 로스터 — 필터 5 · 아코디언 기본 접힘 · 보호 잠금(영웅+)
    mk = [ev("window.__JIU3D__.debugMakeComp('epic')") for _ in range(2)]
    ev("window.__JIU3D__.debugMakeComp('common')")
    ev("window.__JIU3D__.v5633.openRoster()"); pg.wait_for_timeout(450)
    ri = ev("window.__JIU3D__.v5633.rosterInfo()")
    secs = {s['grade']: s for s in ri['sections']}
    lk = ev("window.__JIU3D__.v5633.lockInfo('" + mk[0]['id'] + "')")
    ok('L09_live_roster_filter_accordion_lock', len(ri['chips']) == 5 and len(ri['sortChips']) == 5 and ('common' in secs and not secs['common']['open']) and ('hidden' in secs and secs['hidden']['open']) and lk['locked'] and ('영웅+' in lk['reasons']) and ri['goldLocks'] >= 1,
       {'chips': [c['f'] for c in ri['chips']], 'sections': [(s['grade'], s['open'], s['count']) for s in ri['sections']], 'lock': lk})
    t_off = ev("window.__JIU3D__.v5633.toggleLock('" + mk[0]['id'] + "')")
    lk2 = ev("window.__JIU3D__.v5633.lockInfo('" + mk[0]['id'] + "')")
    ev("window.__JIU3D__.v5633.rosterFilter('agit')"); pg.wait_for_timeout(400)
    r2 = ev("window.__JIU3D__.v5633.rosterInfo()")
    asg = [ev("window.__JIU3D__.v5633.agitAssign('" + mk[0]['id'] + "')")]
    ok('L10_live_lock_toggle_agit_dock', (not t_off['locked']) and lk2['overrideOff'] and r2['agitDock'] and len(r2['agitSlots']) == 4 and asg[0]['ok'], {'lockoff': lk2, 'dock': r2['agitDock'], 'slots': len(r2['agitSlots']), 'assign': asg[0]})
    save_report()

    # L11 [던전] 시트 — 2던전 나란히 · 장비·강화석 1~5층 · 실입장 · 타이머
    ev("(()=>{for(let i=0;i<80;i++){ if(window.__JIU3D__.v5633.gearDungeon().leaderLv>=50) break; window.__JIU3D__.debugLevelUp(1); } return 1; })()"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.v5633.openDungeonSheet()"); pg.wait_for_timeout(500)
    dl = ev("window.__JIU3D__.v5633.dungeonSheetInfo()")
    pg.click('[data-act="dungeon-tab"][data-kind="gear"]'); pg.wait_for_timeout(400)
    dg = ev("window.__JIU3D__.v5633.dungeonSheetInfo()")
    ok('L11_live_dungeon_sheet_two_tabs', dl['sheet'] == 'dungeon' and len(dl['tabs']) == 2 and '① 루멘 던전' in dl['tabs'][0]['text'] and '② 장비·강화석(주문서) 던전' in dl['tabs'][1]['text'] and dg['tab'] == 'gear' and [c['floor'] for c in dg['cards']] == ['gear_f1', 'gear_f2', 'gear_f3', 'gear_f4', 'gear_f5'],
       {'tabs': [t['text'] for t in dl['tabs']], 'gearCards': [c['name'] for c in dg['cards']]})
    pg.click('#sheetBody [data-act="dungeon-enter"][data-kind="gear"][data-floor="1"]')
    for i in range(120):
        pg.wait_for_timeout(500)
        if ev("window.__JIU3D__.state.map") == 'gear_f1': break
    ev("window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.debugResetSpawner()"); pg.wait_for_timeout(4500)
    sp1 = ev("window.__JIU3D__.v5633.spawnProbe()")
    kinds1 = sorted(set(e['kind'] for e in sp1['enemies']))
    t0 = ev("window.__JIU3D__.v5633.gearDungeon().gearLeftSec"); pg.wait_for_timeout(3400); t1 = ev("window.__JIU3D__.v5633.gearDungeon().gearLeftSec")
    ok('L12_live_gear_f1_enter_pool_timer', ev("window.__JIU3D__.state.map") == 'gear_f1' and len(sp1['enemies']) >= 4 and all(k in ('dwarf_raider', 'imp_blacksmith', 'silverweb_spinner') for k in kinds1) and 0 < (t0 - t1) < 8,
       {'map': ev("window.__JIU3D__.state.map"), 'kinds': kinds1, 'n': len(sp1['enemies']), 'timer': (t0, t1)})
    save_report()

    # L13 루멘 4층 — 정품 3종만
    ev("window.__JIU3D__.v5633.leave()"); pg.wait_for_timeout(1200)
    r4 = ev("window.__JIU3D__.v5633.enterLumen(4)")
    for i in range(80):
        if ev("window.__JIU3D__.state.map") == 'lumen_f4': break
        pg.wait_for_timeout(400)
    pg.wait_for_timeout(4500)
    sp4 = ev("window.__JIU3D__.v5633.spawnProbe()")
    kinds4 = sorted(set(e['kind'] for e in sp4['enemies']))
    lp = sp4['leader']
    rmin = ev("(o)=>{const r=window.__JIU3D__.debugSpawnVariant(o.k, o.x, o.z); return r ? {kind:r.kind, name:r.name, lv:r.lv, screenH:r.screenH, elite:r.elite} : null;}", {'k': 'minotaur', 'x': lp['x'] + 1.6, 'z': lp['z']})
    ok('L13_live_lumen_f4_new_3kinds', r4.get('ok') and ev("window.__JIU3D__.state.map") == 'lumen_f4' and len(sp4['enemies']) >= 4 and all(k in ('minotaur', 'lich', 'abyssal_ogre_king') for k in kinds4) and rmin and rmin['screenH'] > 40,
       {'kinds': kinds4, 'minotaur': rmin, 'n': len(sp4['enemies'])})
    save_report()

    # L14 루멘 5층 — 최종 보스 황금 바포메트 Lv.65
    r5 = ev("window.__JIU3D__.v5633.enterLumen(5)")
    for i in range(80):
        if ev("window.__JIU3D__.state.map") == 'lumen_f5': break
        pg.wait_for_timeout(400)
    pg.wait_for_timeout(4200)
    boss = []
    for _w in range(24):
        sp5 = ev("window.__JIU3D__.v5633.spawnProbe()")
        boss = [e for e in sp5['enemies'] if e['boss'] or e['kind'] == 'golden_baphomet']
        if boss: break
        pg.wait_for_timeout(600)
    kinds5 = sorted(set(e['kind'] for e in sp5['enemies']))
    ok('L14_live_lumen_f5_boss_golden_baphomet', r5.get('ok') and ev("window.__JIU3D__.state.map") == 'lumen_f5' and all(k in ('minotaur', 'lich', 'abyssal_ogre_king', 'golden_baphomet') for k in kinds5) and len(boss) == 1 and boss[0]['kind'] == 'golden_baphomet' and boss[0]['lv'] == 65 and 30000 <= boss[0]['hp'] <= 70000,
       {'kinds': kinds5, 'boss': boss})
    save_report()

    # L15 저장 호환 — 새 localStorage 키 0
    ls_after = ev("Object.keys(localStorage).sort()")
    ok('L15_live_no_new_localstorage_keys', ls_before == ls_after, {'before': ls_before, 'after': ls_after})
    ok('L16_live_zero_console_errors_404', len(errs) == 0 and len(badr) == 0, {'errs': errs[:6], 'bad': badr[:6]})
    save_report()
    try: ctx.close()
    except Exception: pass
    br.close()

print('LIVE SUMMARY', R['summary'])
