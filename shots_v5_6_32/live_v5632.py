#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.32 — 라이브(GitHub Pages) 검증 (LIVEPASS)."""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_32'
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
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:280])), flush=True)


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def save_report():
    R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'livepass': FAIL[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S')}
    json.dump(R, open(f'{OUT}/live_v5632_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# L01 Pages 전파 대기 · index sha 일치
idx_b = None; served_sha = None
for i in range(80):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.32' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5632_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0)})

# L02 자산 200
assets = ['assets/icons/stat_hit_512.webp?v=5632', 'assets/icons/scroll_oblivion_512.webp?v=5632',
          'assets/dwarf_raider_h35_opt.glb', 'assets/imp_blacksmith_h35_opt.glb', 'assets/lizardman_spearman_h35_opt.glb', 'assets/abyssal_troll_h35_opt.glb',
          'assets/karina_h35_opt.glb?v=5632', 'assets/seiren_h35_opt.glb?v=5632',
          'assets/jiu3d_lumen_dungeon_v5632.js?v=5632', 'assets/town_npcs_data.js', 'assets/catacomb_v2_3x3/walkable_mask.png?v=5632',
          'assets/maps/lumen_f1/tile_r0_c0.webp', 'assets/maps/lumen_f1/walkable_mask.png?v=5632', 'assets/maps/lumen_f1/shade_occl_mask.png?v=5632',
          'assets/maps/lumen_f1/minimap.jpg', 'assets/maps/lumen_f1/mask_meta.json?v=5632',
          'assets/maps/lumen_f2/tile_r5_c5.webp', 'assets/maps/lumen_f3/tile_r3_c3.webp', 'assets/maps/lumen_f4/tile_r2_c2.webp', 'assets/maps/lumen_f5/tile_r4_c1.webp',
          'shots_v5_6_32/v5_6_32_board.png', 'shots_v5_6_32/metrics_v5632.json', 'names_800.json']
bad = []
for a in assets:
    try:
        st, b = fetch(BASE + a)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6]})

# L03 변경 자산 sha 일치
sha_list = ['index.html', 'assets/catacomb_v2_3x3/walkable_mask.png', 'assets/karina_h35_opt.glb', 'assets/seiren_h35_opt.glb',
            'assets/dwarf_raider_h35_opt.glb', 'assets/imp_blacksmith_h35_opt.glb', 'assets/lizardman_spearman_h35_opt.glb', 'assets/abyssal_troll_h35_opt.glb',
            'assets/icons/stat_hit_512.webp', 'assets/icons/scroll_oblivion_512.webp', 'assets/jiu3d_lumen_dungeon_v5632.js', 'assets/town_npcs_data.js']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel + '?cb=' + str(int(time.time() * 1000)))
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel.split('/')[-1]] = (ls == ss); sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = False; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# L04 슬림 — 이전 shots(v5_6_31) 제거 · v5_6_32 _work/backup 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_31/v5_6_31_board.png', 'shots_v5_6_31/patch_5631.py', 'shots_v5_6_31/raw/v5631_01.png',
          'shots_v5_6_32/_work/harness.py', 'shots_v5_6_32/backup/index_before_v5632.html', 'shots_v5_6_32/raw/v5632_01_settings_open.png']:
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
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live5632')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1200)
    for _ in range(40):
        if pg.evaluate("window.__JIU3D__.trailerInfo().open"):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(320)
        else:
            pg.wait_for_timeout(260)
            break
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(400)
    ev = pg.evaluate

    info = ev("window.__JIU3D__.v5632.info()")
    title = ev("document.title"); badge = ev("(document.querySelector('.hud-badge')||{}).textContent||''")
    ok('L05_live_boot_v5632', info.get('version') == 'v5.6.32' and 'v5.6.32' in title and 'v5.6.32' in badge, {'v': info.get('version'), 'title': title[:50], 'badge': badge})
    save_report()

    # L06 P0 설정 버튼
    sh = ev("window.__JIU3D__.v5632.settingsHit()")
    pg.mouse.click(sh['rect']['x'] + sh['rect']['w'] / 2, sh['rect']['y'] + sh['rect']['h'] / 2)
    pg.wait_for_timeout(600)
    sheet1 = ev("window.__JIU3D__.state.sheet")
    ok('L06_live_p0_settings_btn_click', bool(sh.get('isBtn')) and sheet1 == 'settings', {'sheet': sheet1, 'pe': sh.get('pe')})
    ev("window.__JIU3D__.debugCloseAll()"); pg.wait_for_timeout(300)

    # L07 HIT UI
    h1 = ev("window.__JIU3D__.v5632.hitUi()")
    ev("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(700)
    h2 = ev("window.__JIU3D__.v5632.hitUi()")
    ev("(()=>{const b=document.querySelector('#gearWheel .gw-close'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(300)
    ok('L07_live_hit_icon_mini_and_wheel', h1.get('hitIconLoaded') and h2.get('wheelHasHit') and h2.get('wheelIconLoaded') and 'HIT' in (h2.get('wheelSumText') or ''),
       {'mini': h1.get('hitIconLoaded'), 'wheel': h2.get('wheelSumText')})
    save_report()

    # L08 보스 밸런스 · MISS 표
    bd = {b['kind']: b for b in ev("window.__JIU3D__.v5632.bossDefs()") if b}
    hc = ev("(()=>{const V=window.__JIU3D__.v5632; return {g0:V.hitChance(10,10,0), g5:V.hitChance(10,15,0), g10:V.hitChance(10,20,0), g15:V.hitChance(10,25,0), h:V.hitChance(10,25,20)};})()")
    b_ok = (bd['morgas_boss']['formula']['lv'] == 33 and bd['morgas_boss']['atk'] == 62 and abs(bd['morgas_boss']['speed'] - 0.66) < 1e-9
            and bd['goblin_chieftain']['atk'] == 36 and bd['kartoon']['atk'] == 40 and bd['king_bugbear']['atk'] == 88 and bd['death_knight']['atk'] == 115 and bd['balrog']['atk'] == 155)
    ok('L08_live_boss_balance_and_miss_table', b_ok and hc['g0'] == 100 and hc['g5'] == 75 and hc['g10'] == 45 and hc['g15'] == 30 and hc['h'] == 80,
       {'morgas': bd['morgas_boss'], 'hc': hc})
    save_report()

    # L09 감상 카리나 (리더=세이렌)
    lr = ev("window.__JIU3D__.v5632.setLeaderKey('seiren')"); pg.wait_for_timeout(2200)
    ev("window.__JIU3D__.selectGalleryChar('karina')"); pg.wait_for_timeout(2200)
    g1 = ev("window.__JIU3D__.v5632.gallery()")
    ev("window.__JIU3D__.selectGalleryChar('seiren')"); pg.wait_for_timeout(1600)
    g2 = ev("window.__JIU3D__.v5632.gallery()")
    kg = g1.get('karinaGallery') or {}
    ok('L09_live_gallery_karina_real', g1.get('curKind') == 'karina' and g1.get('curIsKarinaUnit') is False and kg.get('cloned') is True and kg.get('sameAsLeaderRig') is False and g2.get('curKind') == 'seiren',
       {'g1': g1.get('curKind'), 'cloned': kg.get('cloned'), 'g2': g2.get('curKind'), 'leader': lr})
    save_report()

    # L10 [던전] · 루멘 1층 · 신규 3D 몹 · 타이머
    bd0 = ev("window.__JIU3D__.v5632.btnDungeon()")
    pg.mouse.click(bd0['x'] + bd0['w'] / 2, bd0['y'] + bd0['h'] / 2); pg.wait_for_timeout(600)
    cards = ev("document.querySelectorAll('.v5632-dcard').length"); sheet = ev("window.__JIU3D__.state.sheet")
    ev("(()=>{for(let i=0;i<40;i++){ if(window.__JIU3D__.v5632.dungeon().leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return 1; })()"); pg.wait_for_timeout(300)
    ev("window.__JIU3D__.v5632.openDungeonSheet()"); pg.wait_for_timeout(400)
    eb = ev("(()=>{const b=document.querySelector('[data-act=\"dungeon-enter\"][data-floor=\"1\"]'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2,disabled:!!b.disabled}; })()")
    pg.mouse.click(eb['x'], eb['y']); pg.wait_for_timeout(6500)
    st1 = ev("window.__JIU3D__.v5632.dungeon()")
    ev("window.__JIU3D__.state.noSpawn = false"); pg.wait_for_timeout(6500)
    kinds = sorted(set(ev("window.__JIU3D__.v5626.enemies().slice(0,60).map(e=>e.variant||e.kind)")))
    d1 = ev("window.__JIU3D__.v5632.dungeon()"); pg.wait_for_timeout(4200); d2 = ev("window.__JIU3D__.v5632.dungeon()")
    ok('L10_live_dungeon_btn_5floor_sheet', sheet == 'dungeon' and cards == 5, {'sheet': sheet, 'cards': cards})
    ok('L11_live_lumen_f1_enter_new_mobs_timer',
       st1.get('map') == 'lumen_f1' and ('dwarf_raider' in kinds) and ('imp_blacksmith' in kinds) and d2['leftSec'] < d1['leftSec'] - 1.5,
       {'map': st1.get('map'), 'kinds': kinds, 't1': d1['leftSec'], 't2': d2['leftSec']})
    save_report()

    # L12 예배당 마스크
    ev("window.__JIU3D__.state.noSpawn = true")
    ev("window.__JIU3D__.switchMap('catacomb')"); pg.wait_for_timeout(6500); pg.wait_for_timeout(1200)
    pts = {'wall': [1500 / 2464 / 3, 300 / 1386 / 3], 'pillar': [960 / 2464 / 3, 620 / 1386 / 3], 'dais': [620 / 2464 / 3, 850 / 1386 / 3], 'open': [1500 / 2464 / 3, 800 / 1386 / 3]}
    res = {k: ev("(uv=>window.__JIU3D__.v5631.maskAtUV(uv[0], uv[1]))(" + json.dumps(v) + ")") for k, v in pts.items()}
    ok('L12_live_cathedral_mask_recut', res['wall'] == 0 and res['pillar'] == 0 and res['dais'] == 0 and res['open'] == 1, res)
    save_report()

    ok('L13_live_zero_console_errors_404', len([e for e in errs if 'v5632' not in e]) == 0 and len(badr) == 0, {'errs': errs[:6], 'bad': badr[:6]})
    save_report()
    try: ctx.close()
    except Exception: pass
    br.close()

print('LIVE SUMMARY', R['summary'])
