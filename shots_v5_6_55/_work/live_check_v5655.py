#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.55 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_55/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox', '--autoplay-policy=no-user-gesture-required']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']
PASS = [0, 0]


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    PASS[0 if ok else 1] += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:320]))


def http(url):
    try:
        sep = '&' if '?' in url else '?'
        req = urllib.request.Request(url + sep + 'ts=' + str(int(time.time())), headers={'User-Agent': 'Mozilla/5.0 JIU3D-live-check'})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:120]


sha16 = lambda b: hashlib.sha256(b).hexdigest()[:16] if b else None
lsha = sha16(open(ROOT + '/index.html', 'rb').read())
st, body = 0, b''
for i in range(60):
    st, body = http(LIVE + 'index.html')
    if st == 200 and sha16(body) == lsha:
        break
    time.sleep(6)
html = body.decode('utf-8', 'ignore') if st == 200 else ''
chk('index.html HTTP 200 · 로컬 sha 일치', st == 200 and sha16(body) == lsha, {'status': st, 'liveSha': sha16(body), 'localSha': lsha, 'waited': i})
chk('title/badge v5.6.55 · ?v=5655 ≥ 90 · ?v=5654 잔존 0 · 신규 자산 참조 (env_alive·수변 로어·첨탑 40줄·앰비언스·GLB 3종·전도 fallback·env 마스크)',
    ('· v5.6.55 · 태초의 섬</title>' in html and '3D · v5.6.55' in html and html.count('?v=5655') >= 90 and '?v=5654' not in html
     and 'assets/island_v2_env_alive.js?v=5655' in html and 'assets/jiu3d_coastal_3_lore_v5655.js?v=5655' in html
     and 'assets/jiu3d_abyssal_spire_chatter_40_v2.js?v=5655' in html and 'ISLAND_V2_AMBIENCE' in html
     and 'assets/crabman_h35_opt.glb' in html and 'assets/merman_h35_opt.glb' in html and 'assets/lamia_h35_opt.glb' in html
     and 'fallback_full.jpg?v=5655' in html and 'const EXP_TABLE_V6 = [' in html
     and 'return v5653PlayerLv() < 15;' in html and 'hp: 8200, atk: 40, def: 8' in html),
    {'v5655': html.count('?v=5655'), 'v5654': html.count('?v=5654')})
assets = ['assets/maps/island_4k/tile_r5_c5.webp', 'assets/maps/island_v2/tile_r5_c5.webp', 'assets/maps/island_1k/tile_r5_c5.webp',
          'assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/shade_occl_mask.png', 'assets/maps/island_v2/splash_mask.png',
          'assets/maps/island_v2/mask_meta.json', 'assets/maps/island_v2/minimap.jpg', 'assets/maps/island_v2/fallback_full.jpg',
          'assets/env_alive/island_v2_env_v1.png', 'assets/env_alive_module_v1.js', 'assets/island_v2_env_alive.js',
          'assets/crabman_h35_opt.glb', 'assets/merman_h35_opt.glb', 'assets/lamia_h35_opt.glb',
          'assets/jiu3d_coastal_3_lore_v5655.js', 'assets/jiu3d_abyssal_spire_chatter_40_v2.js',
          'assets/sfx/island_v2/ogg/layer_meadow_breeze_loop.ogg', 'assets/sfx/island_v2/ogg/layer_forest_birds_loop.ogg',
          'assets/sfx/island_v2/ogg/layer_sand_waves_loop.ogg', 'assets/sfx/island_v2/ogg/layer_sea_breeze_loop.ogg',
          'assets/sfx/island_v2/ogg/layer_pond_water_loop.ogg', 'assets/sfx/island_v2/ogg/layer_evening_crickets_loop.ogg',
          'assets/sfx/island_v2/mp3/layer_meadow_breeze_loop.mp3']
miss = []
for pth in assets:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    if not (st2 == 200 and sha16(b2) == lh):
        miss.append((pth, st2))
chk('live 자산 %d종 HTTP 200 + 로컬 sha 일치' % len(assets), len(miss) == 0, {'missing': miss[:8], 'total': len(assets)})

with sync_playwright() as pw:
    br = pw.chromium.launch(args=GL)
    ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    try:
        pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        ev = lambda js, arg=None: (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
        ev("(n)=>window.__JIU3D__.enterGame(n)", 'v5655live'); pg.wait_for_timeout(500)
        try:
            if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
        except Exception: pass
        try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(1200)
        for _ in range(8):
            try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
            except Exception: pass
            pg.wait_for_timeout(250)
        try: ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        except Exception: pass
        pg.wait_for_timeout(5600)   # 토스트 페이드 대기
        try: pg.keyboard.press('Escape')
        except Exception: pass
        pg.wait_for_timeout(300)

        # ── 부팅 정보 ──
        info = None
        for _ in range(40):
            info = ev("()=>window.__JIU3D__.v5655 ? window.__JIU3D__.v5655.info() : null")
            if info: break
            pg.wait_for_timeout(300)
        chk('live 부팅 v5.6.55 · 섬 v2 SPAN 22 · 마스크 4224×2376 loaded · 존 12 · 안전구역 taecho_town',
            bool(info) and info['ver'] == 'v5.6.55' and 'v5.6.55' in (pg.title() or '') and info['island']['span'] == 22 and info['island']['spanLive'] == 22
            and info['island']['maskState'] == 'loaded' and len(info['island']['zones']) == 12 and info['island']['safeZones'][0]['id'] == 'taecho_town',
            {'ver': info and info['ver'], 'span': info and info['island']['span'], 'mask': info and info['island']['maskState'], 'zones': info and len(info['island']['zones'])})
        env = info['env']
        chk('live env_alive — 52입자(반딧불 36+포말 16) · 1 드로우콜 · 아핀 정합(px 0 · pz 33.01 · sx 1.4157 · sz 5.8943)',
            bool(env) and env['attached'] and env['stats']['particles'] == 52 and env['stats']['drawCalls'] == 1
            and abs(env['xf']['pz'] - 33.01) < 0.05 and abs(env['xf']['sx'] - 1.4157) < 0.01 and abs(env['xf']['sz'] - 5.8943) < 0.01,
            {'xf': env and env['xf'], 'n': env and env['stats']['particles']})
        exp = info['exp']
        chk('live EXP_TABLE_V6 — 26,760 / 32,870 / 40,140 · 별칭 동일 · 총합 194,246,555',
            exp['need15'] == 26760 and exp['need16'] == 32870 and exp['need17'] == 40140 and exp['aliasSame'] and exp['total'] == 194246555, exp)
        sp = info['spire']
        ev("()=>window.__JIU3D__.debugSetLevel(14)"); pg.wait_for_timeout(400)
        g14 = ev("()=>window.__JIU3D__.v5653.gateSealed()")
        ev("()=>window.__JIU3D__.debugSetLevel(15)"); pg.wait_for_timeout(400)
        g15 = ev("()=>window.__JIU3D__.v5653.gateSealed()")
        ev("()=>window.__JIU3D__.debugSetLevel(1)"); pg.wait_for_timeout(300)
        chk('live 등대지기 게이트 — Lv.14 봉인 · Lv.15 해제 · def 8 · HP 8200 · 40줄 정본 팩',
            g14 is True and g15 is False and sp['lk']['def'] == 8 and sp['lk']['hp'] == 8200 and sp['chatterPack']['lines'] == 40, {'g14': g14, 'g15': g15, 'lk': sp['lk']})
        # 수변 3인방 로드 대기
        loaded = {}
        for _ in range(60):
            loaded = ev("()=>window.__JIU3D__.v5655.info().coastal.loaded")
            if all(loaded[k]['loaded'] and loaded[k]['rig'] for k in ('crabman', 'merman', 'lamia')): break
            pg.wait_for_timeout(500)
        chk('live 수변 3인방 GLB 3종 로드·리깅 (65/65/78본) · 로어 24줄 팩',
            loaded['crabman']['rigBones'] == 65 and loaded['merman']['rigBones'] == 65 and loaded['lamia']['rigBones'] == 78 and info['coastal']['lorePack']['lines'] == 24, loaded)
        # 실스폰 (남부 백사장)
        ev("()=>window.__JIU3D__.v5639.teleportUV(0.4721, 0.8543)"); pg.wait_for_timeout(1000)
        spm = ev("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; const e=A.debugSpawn('crabman', l.x+1.15, l.z+0.1); return e?{kind:e.kind, base:e.base}:null;}")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(OUT, 'v5655_live_crabman_1280.png'))
        chk('live 크랩맨 실스폰 (남부 백사장 · base 1.5)', bool(spm) and spm['kind'] == 'crabman' and abs(spm['base'] - 1.5) < 0.02, spm)
        # 말풍선
        bub = ev("()=>{const A=window.__JIU3D__; const e={x:A.manualInfo().leader.x+1.15, z:A.manualInfo().leader.z+0.1, kind:'crabman', base:1.5}; const r=A.v5655.say('crabman','telegraph', e); return r;}")
        pg.wait_for_timeout(300)
        bubst = ev("()=>{const c=window.__JIU3D__.v5655.info().coastal.chatter; return {on:c.bubbleOn, text:c.bubbleText};}")
        pg.screenshot(path=os.path.join(OUT, 'v5655_live_chatter_1280.png'))
        chk('live 수변 말풍선 — [크랩맨] 전조 대사 버블 ON', bool(bub) and bub['monsterId'] == 'crabman' and bubst['on'] and ('크랩맨' in (bubst['text'] or '')), {'rec': bub, 'bubble': bubst})
        # 첨벙 마스크 (여울)
        ev("()=>window.__JIU3D__.v5639.teleportUV(0.715, 0.875)"); pg.wait_for_timeout(1500)
        spl = ev("()=>{const s=window.__JIU3D__.v5652.splash; return {ready:s.maskReady('island'), here:s.nowUV(0.737,0.883), plaza:s.nowUV(0.173,0.4914)};}")
        chk('live 첨벙 splash_mask — maskReady · 여울 true · 광장 false', spl['ready'] is True and spl['here'] is True and spl['plaza'] is False, spl)
        # 앰비언스
        amb = None
        for _ in range(50):
            amb = ev("()=>window.__JIU3D__.v5655.info().ambience")
            if amb and amb.get('ready'): break
            pg.wait_for_timeout(500)
        chk('live 섬 v2 CC0 앰비언스 — 6스템 로드 · island loopActive · shallow_lagoon 존 믹스 (sand_waves·pond_water ↑) · 실패 0',
            bool(amb) and amb['ready'] and amb['failed'] == {} and amb['debug']['mapOn'] and amb['debug']['zone'] == 'shallow_lagoon'
            and amb['debug']['stems']['sand_waves'] > 0.8 and amb['debug']['stems']['pond_water'] > 0.8,
            {'zone': amb and amb['debug']['zone'], 'stems': amb and amb['debug']['stems'], 'loop': amb and amb['debug']['loopActive']})
        res['ambience'] = amb
        er = ev("()=>window.__errors||[]")
        chk('live 콘솔 0 · 404 0 · __errors 0', len(errs) == 0 and len(bad) == 0 and len(er) == 0, {'console': errs[:5], 'bad': bad[:5], 'errors': er[:5]})
        res['info'] = {'ver': info['ver'], 'span': info['island']['span'], 'zones': len(info['island']['zones']), 'env': env['xf']}
    except Exception as e:
        import traceback; traceback.print_exc()
        chk('EXCEPTION', False, str(e)[:300])
        try: chk('live 콘솔 0 · 404 0 · __errors 0 (예외 시점)', False, {'console': errs[:6], 'bad': bad[:6]})
        except Exception: pass
    try: br.close()
    except Exception: pass

res['pass'] = PASS[0]; res['fail'] = PASS[1]; res['all_pass'] = PASS[1] == 0
json.dump(res, open(os.path.join(OUT, 'live_check_v5655.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== v5.6.55 LIVE CHECK: %d PASS / %d FAIL ===' % (PASS[0], PASS[1]))
