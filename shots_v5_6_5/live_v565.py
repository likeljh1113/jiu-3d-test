#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.5 라이브 검증 — HTTP 200 · 배지 3D · v5.6.5 · 신규 자산 200 · 카르툰/스탯/카드 · error_count 0 · emoji 0"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_5'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}; t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

ASSETS = ['index.html', 'assets/kartoon_h35_opt.glb', 'assets/portraits/kartoon.webp', 'assets/hd/kartoon_basecolor_hd.webp',
          'assets/hd/manifest.json', 'assets/essences_all_monsters.json', 'assets/jiu3d_rel_grades_102.js',
          'assets/jiu3d_rel_200_extension.js', 'assets/jiu3d_codex_synth_core.js', 'assets/jiu3d_knight_skills_core.js', 'assets/jiu_v54_data.js']
live_ok = False; status = None
for i in range(50):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.6.5' in html and '《JIU ONLINE》 3D · v5.6.5 · 태초의 섬' in html and 'kartoon_h35_opt.glb' in html
                     and 'triggerKartoonEgg' in html and 'spawnBossEscorts' in html and 'pc-flash' in html and 'v565NatIdle' in html)
        if status == 200 and has_badge: live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'badge_v565_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)
ast = {}
try:
    for nm in ASSETS:
        st, bb = get(URL + nm); ast[nm] = {'status': st, 'bytes': len(bb)}
except Exception as e:
    ast['err'] = str(e)[:160]
rep['assets'] = ast
assets_ok = ('err' not in ast) and all(v.get('status') == 200 and v.get('bytes', 0) > 500 for v in ast.values())
rep['assets_ok'] = assets_ok
rep['assets_n'] = len([v for v in ast.values() if v.get('status') == 200])
print('assets_ok', assets_ok, rep['assets_n'], flush=True)

if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page()
        errs = []; missing = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: missing.append(str(r.status) + ' ' + r.url.split('/')[-1]) if r.status >= 400 else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v565live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        tr_open = False
        for _ in range(40):
            page.wait_for_timeout(100)
            if page.evaluate("window.__JIU3D__.trailerInfo().open"): tr_open = True; break
        rep['trailerOpen'] = tr_open
        if tr_open: page.click('#trailerSkip'); page.wait_for_timeout(300)
        page.wait_for_timeout(700)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(600)
        v = page.evaluate("window.__JIU3D__.v565()")
        rep['version'] = {'version': v['version'], 'badge': v['badge'], 'title': v['title'], 'statScale': v['statScale']}
        rep['grades'] = v['grades']
        page.evaluate("window.__JIU3D__.debugSetLevel(16, 'karina')"); page.wait_for_timeout(200)
        st16 = page.evaluate("window.__JIU3D__.compStats('karina')")
        rep['lv16'] = {k: st16[k] for k in ('lv', 'atk', 'def', 'hpMax', 'mpMax', 'combatPower')}
        page.evaluate("window.__JIU3D__.debugSetLevel(1, 'karina')")
        page.screenshot(path=f'{OUT}/live_v565_home.png')
        # 카르툰 영웅 (라이브 GLB·초상화 200)
        k1 = page.evaluate("window.__JIU3D__.debugUnlockKartoon()"); page.wait_for_timeout(300)
        page.evaluate("id => window.__JIU3D__.debugSetParty([id])", k1['id']); page.wait_for_timeout(2500)
        rep['kartoon'] = page.evaluate("window.__JIU3D__.kartoonV565()")
        rep['kartoonParty'] = page.evaluate("window.__JIU3D__.allyCombatInfo()")
        page.evaluate("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        page.screenshot(path=f'{OUT}/live_v565_kartoon_party.png')
        # 카르툰 3D 감상 (라이브)
        page.evaluate("window.__JIU3D__.setGalleryChar('kartoon')"); page.wait_for_timeout(3000)
        rep['gallery'] = page.evaluate("window.__JIU3D__.galleryScreen()")
        page.screenshot(path=f'{OUT}/live_v565_kartoon_gallery.png')
        # 소환 결과 카드 (라이브)
        page.evaluate("window.__JIU3D__.setView('battle')"); page.wait_for_timeout(400)
        page.evaluate("ks => window.__JIU3D__.debugSummonCineKeys(ks)", ['normal01_m', 'normal02_f', 'magic03_m', 'garent'])
        page.wait_for_timeout(900)
        page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(400)
        page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(900)
        rep['cards'] = page.evaluate("window.__JIU3D__.pullCardsInfo()")
        page.screenshot(path=f'{OUT}/live_v565_cards.png')
        rep['errors'] = {'n': v['errN'], 'errs': v['errs'], 'pageerrs': errs[:4], 'missing': missing[:6]}
        rep['emojiBody'] = v['emojiBody']; rep['saveKeys'] = v['saveKeys']
        kt = rep['kartoon']
        rep['livePass'] = bool(live_ok and assets_ok and v['version'] == 'v5.6.5' and v['badge'].strip() == '3D · v5.6.5'
                               and v['statScale'] == 2 and v['errN'] == 0 and len(errs) == 0 and len(missing) == 0 and v['emojiBody'] == 0
                               and kt['model']['inModelKeys'] and kt['inEpicPool'] and kt['galleryChip']
                               and len(rep['kartoonParty']) == 2 and rep['kartoonParty'][1]['kind'] == 'kartoon'
                               and (rep['gallery'] or {}).get('kind') == 'kartoon'
                               and (rep['cards'] or {}).get('n') == 4 and all(c['shot'] for c in (rep['cards'] or {}).get('cards', [])))
        b.close()

json.dump(rep, open(f'{OUT}/v565_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep.get('livePass'), 'errors', rep.get('errors'))
