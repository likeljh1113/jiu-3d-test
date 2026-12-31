#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.34 — 라이브(GitHub Pages) 검증 (LIVEPASS)."""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_34'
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
    try: save_report()
    except Exception: pass
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def save_report():
    R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'livepass': FAIL[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S')}
    json.dump(R, open(f'{OUT}/live_v5634_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

idx_b = None; served_sha = None
for i in range(90):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.34' in b and served_sha == local_sha:
            idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5634_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0)})

assets = ['assets/maps/island_v2/walkable_mask.png?v=5634', 'assets/maps/island_v2/shade_occl_mask.png?v=5634',
          'assets/maps/gateway_v4/walkable_mask.png?v=5634', 'assets/maps/gateway_v4/shade_occl_mask.png?v=5634',
          'assets/maps/silver_v4/walkable_mask.png?v=5634', 'assets/maps/cherry_v3/walkable_mask.png?v=5634', 'assets/maps/fairy_v2/walkable_mask.png?v=5634',
          'assets/catacomb_v2_3x3/walkable_mask.png?v=5634', 'assets/catacomb_v2_3x3/shade_occl_mask.png?v=5634',
          'assets/seiren_h35_opt.glb?v=5632', 'assets/weapons/dagger_opt.glb',
          'assets/maps/gear_f1/tile_r0_c0.webp', 'assets/maps/lumen_f1/walkable_mask.png?v=5632',
          'shots_v5_6_34/v5_6_34_board.png', 'shots_v5_6_34/metrics_v5634.json', 'shots_v5_6_34/v5_6_34_final_report.md', 'names_800.json']
bad = []
for a in assets:
    try:
        st, b = fetch(BASE + a)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6]})

sha_list = ['index.html', 'assets/catacomb_v2_3x3/walkable_mask.png', 'assets/catacomb_v2_3x3/shade_occl_mask.png',
            'assets/maps/island_v2/walkable_mask.png', 'assets/maps/gateway_v4/walkable_mask.png',
            'assets/maps/silver_v4/walkable_mask.png', 'assets/maps/cherry_v3/walkable_mask.png', 'assets/maps/fairy_v2/walkable_mask.png']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel + '?cb=' + str(int(time.time() * 1000)))
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel] = (ls == ss); sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = False; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, {'files': {k: v for k, v in sha_res.items()}})

gone_ok = True; gone_res = {}
for a in ['shots_v5_6_33/v5_6_33_board.png', 'shots_v5_6_33/patch_5633_a.py', 'shots_v5_6_33/raw/v5633_01_bag_gear.png',
          'shots_v5_6_34/_work/mask_fix_5634.py', 'shots_v5_6_34/backup/index_before_v5634.html', 'shots_v5_6_34/raw/seiren_after_handR_y0.png']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


def kill_trailer(pg):
    pg.evaluate("""()=>{ try { const tm=document.getElementById('trailerModal'); if(tm){ tm.hidden=true; tm.style.display='none'; }
      const tv=document.getElementById('trailerVideo'); if(tv){ try{ tv.pause(); }catch(e){} tv.style.display='none'; } } catch(e){} return 1; }""")


def boot_live(p, tag, sink):
    """브라우저 1개 → 페이지 1개. sink = (errs, badr) 리스트 묶음."""
    br = p.chromium.launch(headless=True, args=GL)
    ctx = br.new_context(viewport={'width': 1440, 'height': 810})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: sink[0].append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: sink[0].append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: sink[1].append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", tag)
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1200)
    for _ in range(60):
        stt = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if stt.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300); continue
        if stt.get('playing'):
            break
        pg.wait_for_timeout(200)
    kill_trailer(pg)
    pg.evaluate("()=>{ try { window.__JIU3D__.setAuto(false); } catch(e) {} return 1; }")
    return br, ctx, pg


with sync_playwright() as p:
    # ── 세션 A: 부팅 + 세이렌 그립 (갤러리 전용) ──
    sA = ([], [])
    br, ctx, pg = boot_live(p, 'live5634a', sA)
    boot = pg.evaluate("()=>{ const A=window.__JIU3D__; return {badge:(document.querySelector('.hud-badge')||{}).textContent, title:document.title, api:!!A.v5634, ver:A.v5634?A.v5634.version():null, errors:(window.__errors||[]).length}; }")
    ok('L05_live_boot_v5634', boot['api'] and boot['ver']['build'] == 'v5.6.34' and 'v5.6.34' in (boot['badge'] or '') and boot['errors'] == 0, boot)
    pg.evaluate("()=>{ const A=window.__JIU3D__; A.setGalleryChar('seiren'); return 1; }")
    pg.wait_for_function("() => window.__JIU3D__.state.loaded.seiren === true && window.__JIU3D__.state.galleryChar === 'seiren'", timeout=90000)
    pg.wait_for_timeout(1400)
    s = pg.evaluate("()=>window.__JIU3D__.v5634.seiren()")
    wp = s.get('weapons') or []
    ok('L06_live_seiren_grip', len(wp) == 2 and all(w.get('ready') for w in wp) and ((s.get('curl') or {}).get('applied') or {}).get('applied', 0) >= 20,
       {'applied': ((s.get('curl') or {}).get('applied') or {}).get('applied'), 'weapons': [{k: w.get(k) for k in ('bone', 'gripRoot', 'handDist')} for w in wp], 'grip': s.get('grip')})
    sA_errs = list(sA[0])
    ctx.close(); br.close()

    # ── 세션 B: ② 묘지 · UI · 아지트 · 보스쿨타임 · Lv.30 (게임플레이 전용, 갤러리 없이) ──
    sB = ([], [])
    br, ctx, pg = boot_live(p, 'live5634b', sB)
    pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(true); A.switchMap('catacomb'); return 1; }")
    try:
        pg.wait_for_function("() => { const s=window.__JIU3D__.state; return !!(s.island && s.island.bg && s.island.bg.kx); }", timeout=60000)
    except Exception as e:
        print('bg wait:', e)
    pg.wait_for_timeout(1200)
    kill_trailer(pg)
    plan1 = pg.evaluate("()=>window.__JIU3D__.v5634.spawnPlan('catacomb1')")
    plan2 = pg.evaluate("()=>window.__JIU3D__.v5634.spawnPlan('catacomb2')")
    for _ in range(8):
        if plan2.get('camps', 0) > 0: break
        pg.wait_for_timeout(1200)
        plan2 = pg.evaluate("()=>window.__JIU3D__.v5634.spawnPlan('catacomb2')")
    ok('L07_live_catacomb2_spawn_plan', plan2.get('camps', 0) >= 4 and plan2.get('slots', 0) >= 15, {'c1': [plan1.get('camps'), plan1.get('slots')], 'c2': [plan2.get('camps'), plan2.get('slots')], 'campsUV': plan2.get('campsUV')})
    pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(false); A.teleportCatacombZone('catacomb2'); return 1; }")
    peak = 0; samples = []
    for _ in range(9):
        pg.wait_for_timeout(2000)
        e = pg.evaluate("()=>window.__JIU3D__.v5621().enemies")
        samples.append(e); peak = max(peak, e)
    ok('L08_live_catacomb2_enemies', peak >= 6, {'peak': peak, 'samples': samples, 'spawner': pg.evaluate("()=>window.__JIU3D__.v5621().spawner")})

    pg.evaluate("()=>{ window.__JIU3D__.openSheet('settings'); return 1; }")
    pg.wait_for_timeout(700)
    ui = pg.evaluate("()=>window.__JIU3D__.v5634.ui()")
    pg.evaluate("()=>{ try { window.__JIU3D__.closeSheet(); } catch(e) {} return 1; }")
    ok('L09_live_ui', (ui.get('dockBadge') or {}).get('display') == 'none' and ui.get('demoBtn') and int(ui.get('miniZ') or 0) >= 20, {'dock': ui.get('dockBadge'), 'demoBtn': ui.get('demoBtn'), 'miniZ': ui.get('miniZ'), 'hudBottom': ui.get('hudBottom')})

    run = pg.evaluate("()=>window.__JIU3D__.v5634.demo30Run()")
    pg.wait_for_timeout(800)
    post = pg.evaluate("()=>{ const A=window.__JIU3D__; return {lv30:A.v5634.lv30Dungeons(), owned:A.v5634.demo30().owned.length}; }")
    ok('L10_live_demo30', bool(run.get('ok')) and post['lv30']['canLumenF1'] and post['lv30']['canGearF1'], {'run': {k: run.get(k) for k in ('ok', 'raised', 'leaderLv')}, 'post': post})

    pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugSetBossCd('boss_catacomb', 125000); return 1; }")
    pg.evaluate("()=>{ window.__JIU3D__.openSheet('exped'); return 1; }")
    pg.wait_for_timeout(900)
    bcd = pg.evaluate("()=>window.__JIU3D__.v5634.bossCd()")
    pg.screenshot(path=f'{OUT}/live_v5634_exped.png')
    rooms = [x for x in (bcd.get('list') or []) if x.get('room')]
    ok('L11_live_boss_cd_cards', bcd.get('expedCards', 0) >= 8 and any(x['state'] == 'cool' for x in rooms),
       {'cards': bcd.get('expedCards'), 'rooms': [(x['name'], x['mmss'], x['state']) for x in rooms]})

    keys = pg.evaluate("()=>Object.keys(localStorage).sort()")
    errs_js = pg.evaluate("()=>(window.__errors||[]).slice(0,8)")
    ok('L12_live_save_keys', ('jiu3d_v5_save' in keys), {'keys': keys, 'errors': errs_js[:5], 'pageerrs': sB[0][:4], 'bad': sB[1][:4]})
    R['data'] = {'boot': boot, 'seiren': s, 'plans': {'c1': plan1, 'c2': plan2}, 'spawnPeak': peak, 'ui': ui, 'bossCd': bcd, 'demo30': post}
    ctx.close(); br.close()

    # ── 세션 C: ⚡ Lv.30 → 루멘 1층 · 장비 1층 입장 (지도 전환이 무거워 전용 세션) ──
    sC = ([], [])
    br, ctx, pg = boot_live(p, 'live5634c', sC)
    r = pg.evaluate("()=>window.__JIU3D__.v5634.demo30Run()")
    pg.wait_for_timeout(600)
    ent = pg.evaluate("""async ()=>{ const A=window.__JIU3D__; const out={};
      try { out.lumen = await A.v5634.enterDungeon(1,'lumen'); } catch(e) { out.lumen = 'ERR ' + String(e); }
      await new Promise(r=>setTimeout(r,2000)); out.map1 = A.state.map;
      return out; }""")
    ok('L13_live_lumen_f1_lv30', ent.get('map1') == 'lumen_f1', {'raised': r.get('raised'), 'map': ent.get('map1'), 'info': str(ent.get('lumen'))[:80]})
    keys = pg.evaluate("()=>Object.keys(localStorage).sort()")
    errs_js = pg.evaluate("()=>(window.__errors||[]).slice(0,8)")
    ok('L14_live_dungeon_errors', not errs_js and not sC[0] and not sC[1], {'keys': keys, 'errors': errs_js[:5], 'pageerrs': sC[0][:4], 'bad': sC[1][:4]})
    R['data']['liveErrors'] = {'sessionA': sA_errs[:4], 'sessionB': sB[0][:4], 'sessionC': sC[0][:4], 'bad': sB[1][:4] + sC[1][:4]}
    ctx.close(); br.close()

save_report()
print('LIVEPASS', FAIL[0] == 0, 'pass', PASS[0], 'fail', FAIL[0])
