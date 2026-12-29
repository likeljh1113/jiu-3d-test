#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.7 라이브 검증 — HTTP 200 · 배지 3D · v5.6.7 · 초상화 29종 200(400×400) · 소환 카드 5×2 · 동료 로스터 6열 카드 그리드 · error 0 · emoji 0"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_7'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
KEYS = ['assassin_common_f', 'assassin_rare_f', 'assassin_uncommon_m', 'bea', 'bella', 'elin', 'garent', 'jade',
        'kaien', 'karina', 'kartoon', 'lancer_common_m', 'lancer_rare_m', 'lancer_uncommon_f', 'magic03_m',
        'magic04_f', 'magic05_m_mage', 'magic06_f_mage', 'morgana', 'normal01_m', 'normal02_f', 'rare01_m_lord',
        'rare02_f_lord', 'rowen', 'seiren', 'serena', 'sword_saint_v4', 'yurian', 'yurina']
rep = {'url': URL}; t0 = time.time()


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


live_ok = False; status = None
for i in range(60):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_v = ('3D · v5.6.7' in html and '《JIU ONLINE》 3D · v5.6.7 · 태초의 섬' in html and 'fitRosterGrid' in html
                 and 'rosterCardHtml' in html and 'roster-mode' in html and 'A.v567' in html and 'assets/portraits/' in html)
        if status == 200 and has_v: live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v567_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# 초상화 29종 HTTP 200 + 400×400 WebP
ast = {}
try:
    for k in KEYS:
        st, bb = get(URL + 'assets/portraits/' + k + '.webp')
        ast[k] = {'status': st, 'bytes': len(bb), 'webp': bb[:4] == b'RIFF' and bb[8:12] == b'WEBP'}
except Exception as e:
    ast['err'] = str(e)[:160]
rep['portraits'] = ast
port_ok = ('err' not in ast) and len([1 for k in KEYS if ast.get(k, {}).get('status') == 200 and ast[k]['webp'] and ast[k]['bytes'] > 4000]) == 29
rep['portraits_ok'] = port_ok
print('portraits_ok', port_ok, sum(1 for k in KEYS if ast.get(k, {}).get('status') == 200), flush=True)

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
        page.evaluate("window.__JIU3D__.enterGame('v567live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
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
        v = page.evaluate("window.__JIU3D__.v567()")
        rep['version'] = {'version': v['version'], 'badge': v['badge'], 'title': v['title'], 'kicker': v['kicker']}
        page.screenshot(path=f'{OUT}/live_v567_home.png')

        # 29종 초상화 브라우저 로드 400×400
        load29 = page.evaluate("""keys => Promise.all(keys.map(k => new Promise(res => { const im = new Image(); im.onload = () => res({ k: k, w: im.naturalWidth, h: im.naturalHeight }); im.onerror = () => res({ k: k, w: 0, h: 0 }); im.src = 'assets/portraits/' + k + '.webp?t=' + Date.now(); })))""", KEYS)
        rep['load29ok'] = all(x['w'] == 400 and x['h'] == 400 for x in load29)
        rep['load29_bad'] = [x for x in load29 if x['w'] != 400][:4]

        # 소환 카드 5×2
        page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(500)
        page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(400)
        try:
            page.wait_for_function("""() => { const cs = Array.from(document.querySelectorAll('#pullResult .card.pc')); if (!cs.length) return false; return cs.every(c => { const as = c.getAnimations ? c.getAnimations() : []; return as.every(a => a.playState === 'finished' || a.playState === 'idle'); }); }""", timeout=30000)
        except Exception:
            pass
        page.wait_for_timeout(300)
        lay = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
        nw = page.evaluate("(()=>{ const ims = Array.from(document.querySelectorAll('#pullResult img.pc-shot')); return { n: ims.length, all400: ims.every(im => im.complete && im.naturalWidth === 400 && im.naturalHeight === 400) }; })()")
        rep['cards'] = {k: lay.get(k) for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'noScroll', 'allInsideBody', 'allOnScreen', 'firstCard', 'gridInl')}
        rep['cards_nw'] = nw
        page.screenshot(path=f'{OUT}/live_v567_cards.png')
        page.evaluate("window.__JIU3D__.debugPull1('legend', 'kaien')"); page.wait_for_timeout(300)
        page.evaluate("window.__JIU3D__.debugPull1('epic', 'kartoon')"); page.wait_for_timeout(300)
        page.evaluate("window.__JIU3D__.debugPull1('hidden', 'sword_saint_v4')"); page.wait_for_timeout(300)
        page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(250)

        # 동료 로스터 6열 카드 그리드
        page.evaluate("window.__JIU3D__.debugOpenSheet('roster')"); page.wait_for_timeout(800)
        li = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
        rep['roster'] = {k: li.get(k) for k in ('exists', 'n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'img', 'imgAllLoaded', 'imgCount', 'statuses', 'chips', 'sheet', 'visibleRows', 'emojiCards', 'allCardsInsideWidth')}
        page.screenshot(path=f'{OUT}/live_v567_roster.png')
        page.click('#rosterGrid .rcard[data-key="kartoon"]'); page.wait_for_timeout(500)
        de = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
        rep['rosterDetail'] = {k: de.get(k) for k in ('detailOpen', 'detailName', 'detailPort', 'detailActs', 'detailHasStats', 'detailHasSkills', 'detailHasLock')}
        page.screenshot(path=f'{OUT}/live_v567_roster_detail.png')
        page.click('#rosterDetail [data-act="roster-close"]'); page.wait_for_timeout(400)
        back = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
        rep['rosterBack'] = {'exists': back.get('exists'), 'cols': back.get('cols'), 'n': back.get('n')}
        page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(200)

        rep['errors'] = {'n': v['errN'], 'errs': v['errs'], 'pageerrs': errs[:4], 'missing': missing[:6], 'loopErrN': v['loopErrN']}
        rep['emojiBody'] = v['emojiBody']; rep['saveKeys'] = v['saveKeys']
        cd = rep['cards']; li = rep['roster']; de = rep['rosterDetail']
        rep['livePass'] = bool(live_ok and port_ok and rep['load29ok'] and v['version'] == 'v5.6.7' and v['badge'].strip() == '3D · v5.6.7'
                               and v['errN'] == 0 and v['loopErrN'] == 0 and len(errs) == 0 and len(missing) == 0 and v['emojiBody'] == 0
                               and cd.get('n') == 10 and cd.get('cols') == 5 and cd.get('rows') == 2 and cd.get('aspect') == 1 and cd.get('noScroll') and cd.get('allOnScreen') and nw.get('all400')
                               and (cd.get('img') or {}).get('objectFit') == 'cover'
                               and li.get('exists') and li.get('cols') == 6 and li.get('aspect') == 1 and li.get('imgAllLoaded') and li.get('emojiCards') == 0
                               and de.get('detailOpen') and '카르툰' in (de.get('detailName') or '') and de.get('detailHasStats') and de.get('detailHasLock')
                               and (rep.get('rosterBack') or {}).get('exists'))
        b.close()

json.dump(rep, open(f'{OUT}/v567_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep.get('livePass'), 'errors', rep.get('errors'))
