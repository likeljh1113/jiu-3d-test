#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.6 라이브 검증 — HTTP 200 · 배지 3D · v5.6.6 · 무기 GLB 6종 200 · 알 스포 방지 · 5×2 카드 · 지휘 태그 칩 · error_count 0 · emoji 0"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_6'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}; t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

ASSETS = ['index.html', 'assets/weapons/greatsword_opt.glb', 'assets/weapons/odachi_opt.glb', 'assets/weapons/spear_opt.glb',
          'assets/weapons/dagger_opt.glb', 'assets/weapons/bow_opt.glb', 'assets/weapons/staff_opt.glb']
live_ok = False; status = None
for i in range(60):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.6.6' in html and '《JIU ONLINE》 3D · v5.6.6 · 태초의 섬' in html and 'assets/weapons/greatsword_opt.glb' in html
                     and 'WEAPON_GLB' in html and 'fitSummonCards' in html and 'summonSpoilerInfo' in html and 'scGradeIn' in html
                     and 'cc-chip' in html and 'object-position:center top' in html)
        if status == 200 and has_badge: live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'badge_v566_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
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
        page.evaluate("window.__JIU3D__.enterGame('v566live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        tr_open = False
        for _ in range(40):
            page.wait_for_timeout(100)
            if page.evaluate("window.__JIU3D__.trailerInfo().open"): tr_open = True; break
        rep['trailerOpen'] = tr_open
        if tr_open: page.click('#trailerSkip'); page.wait_for_timeout(300)
        page.wait_for_timeout(800)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(600)
        v = page.evaluate("window.__JIU3D__.v566()")
        rep['version'] = {'version': v['version'], 'badge': v['badge'], 'title': v['title'], 'kicker': v['kicker'], 'weaponGlb': [(x['asset'], x['loaded'], x['failed']) for x in v['weaponGlb']], 'pending': v['pending']}
        rep['weaponsLoaded'] = all(x['loaded'] and not x['failed'] for x in v['weaponGlb']) and len(v['weaponGlb']) == 6 and v['pending'] == 0
        page.screenshot(path=f'{OUT}/live_v566_home.png')

        # 1) 무기 — 검성 태도 감상 (라이브 GLB)
        page.evaluate("window.__JIU3D__.setGalleryChar('sword_saint_v4')")
        page.wait_for_function("window.__JIU3D__.state.loaded.sword_saint_v4 === true", timeout=60000)
        page.wait_for_timeout(900)
        wp = None
        for _ in range(40):
            wp = page.evaluate("window.__JIU3D__.weaponProbe('sword_saint_v4')")
            if wp and wp.get('count', 0) > 0 and all(w['filled'] for w in wp['weapons']): break
            page.wait_for_timeout(200)
        page.wait_for_timeout(500)
        rep['weaponProbe'] = wp
        page.screenshot(path=f'{OUT}/live_v566_weapon.png')
        page.evaluate("window.__JIU3D__.setView('battle')"); page.wait_for_timeout(500)

        # 2) 알 스포 방지
        page.evaluate("window.__JIU3D__.debugSummonCine('epic', '가렌트', 'garent')")
        page.wait_for_timeout(500)
        s1 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
        page.evaluate("window.__JIU3D__.debugSummonStage()")
        page.wait_for_timeout(900)
        s2 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
        rep['spoiler'] = {'video': {k: s1[k] for k in ('phase', 'gradeDisplay', 'gradeVisible', 'videoDisplay')}, 'stage': {k: s2[k] for k in ('phase', 'gradeDisplay', 'gradeVisible', 'gradeText', 'subText', 'videoDisplay')}}
        page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(400)

        # 3) 10연차 카드 5×2
        page.evaluate("window.__JIU3D__.debugCloseAll()")
        page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(500)
        page.evaluate("window.__JIU3D__.debugPull10()")
        page.wait_for_timeout(400)
        try:
            page.wait_for_function("""() => { const cs = Array.from(document.querySelectorAll('#pullResult .card.pc')); if (!cs.length) return false; return cs.every(c => { const as = c.getAnimations ? c.getAnimations() : []; return as.every(a => a.playState === 'finished' || a.playState === 'idle'); }); }""", timeout=30000)
        except Exception:
            pass
        page.wait_for_timeout(300)
        lay = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
        rep['cards'] = {k: lay.get(k) for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'noScroll', 'allInsideBody', 'allOnScreen', 'firstCard', 'gridInl')}
        page.screenshot(path=f'{OUT}/live_v566_cards.png')
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(250)

        # 4) 지휘 태그 칩
        page.evaluate("window.__JIU3D__.debugCloseAll()")
        page.evaluate("window.__JIU3D__.cmdOpen()"); page.wait_for_timeout(500)
        ci = page.evaluate("window.__JIU3D__.commandPanelInfo()")
        rep['command'] = {k: ci.get(k) for k in ('open', 'onboard', 'cols', 'groups', 'chips', 'onGold', 'onEmerald', 'offSel', 'body', 'allInsideScreen')}
        page.screenshot(path=f'{OUT}/live_v566_cmd.png')
        page.evaluate("window.__JIU3D__.cmdClose()"); page.wait_for_timeout(200)

        rep['errors'] = {'n': v['errN'], 'errs': v['errs'], 'pageerrs': errs[:4], 'missing': missing[:6]}
        rep['emojiBody'] = v['emojiBody']; rep['saveKeys'] = v['saveKeys']
        sp = rep['spoiler']; cd = rep['cards']; cm = rep['command']; wq = rep.get('weaponProbe') or {}
        rep['livePass'] = bool(live_ok and assets_ok and v['version'] == 'v5.6.6' and v['badge'].strip() == '3D · v5.6.6' and rep['weaponsLoaded']
                               and v['errN'] == 0 and len(errs) == 0 and len(missing) == 0 and v['emojiBody'] == 0
                               and wq.get('asset') == 'odachi' and wq.get('count') == 1 and (wq.get('weapons') or [{}])[0].get('filled') and not wq.get('procLeft')
                               and sp['video']['gradeDisplay'] == 'none' and not sp['video']['gradeVisible'] and sp['stage']['gradeDisplay'] == 'block' and sp['stage']['gradeVisible']
                               and cd.get('n') == 10 and cd.get('cols') == 5 and cd.get('rows') == 2 and cd.get('aspect') == 1 and cd.get('noScroll') and cd.get('allInsideScreen')
                               and (cd.get('img') or {}).get('objectFit') == 'cover' and (cd.get('img') or {}).get('objectPosition', '').replace(' ', '') in ('50%0%', 'center top')
                               and cm.get('open') and cm.get('cols') == 2 and cm.get('groups', 0) >= 17 and cm.get('body', {}).get('noScrollY') and cm.get('allInsideScreen'))
        b.close()

json.dump(rep, open(f'{OUT}/v566_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep.get('livePass'), 'errors', rep.get('errors'))
