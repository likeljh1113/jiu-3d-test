#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.1 라이브 검증 — HTTP 200 · 배지 3D · v5.6.1 · 신규 자산 200 · 오프닝 풀블리드 · 가렌트 · 신규 7종+오크 · 부활 12h · 밸런스 · error_count 0 · emoji 0"""
import os, json, time, urllib.request, re
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_1'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}
t0 = time.time()
HMS = re.compile(r'\d{2}:\d{2}:\d{2}')


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


ASSETS = ['assets/garent_h35_opt.glb', 'assets/venom_ghoul_h35_opt.glb', 'assets/tomb_warden_h35_opt.glb', 'assets/plague_zombie_h35_opt.glb',
          'assets/cursed_knight_h35_opt.glb', 'assets/treasure_warden_h35_opt.glb', 'assets/death_knight_h35_opt.glb', 'assets/balrog_h35_opt.glb',
          'assets/orc_base_rigged_h35_opt.glb', 'assets/portraits/garent.webp', 'assets/hd/garent_basecolor_hd.webp', 'assets/hd/manifest.json',
          'assets/island_kitbash_parts.js', 'assets/opening_39s.mp4']

live_ok = False; status = None
for i in range(60):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.6.1' in html and '《JIU ONLINE》 3D · v5.6.1 · 태초의 섬' in html and 'garent_h35_opt.glb' in html and 'REVIVE_CD_MS' in html)
        if status == 200 and has_badge:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'badge_v561_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

ast = {}
try:
    for nm in ASSETS:
        st, bb = get(URL + nm); ast[nm] = {'status': st, 'bytes': len(bb)}
except Exception as e:
    ast['err'] = str(e)[:160]
rep['assets'] = ast
assets_ok = all(v.get('status') == 200 and v.get('bytes', 0) > 1000 for k, v in ast.items() if isinstance(v, dict)) if 'err' not in ast else False
print('assets_ok', assets_ok, flush=True)

if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.wait_for_timeout(500)
        op = page.evaluate("window.__JIU3D__.v561().opening")
        rep['opening'] = op
        page.screenshot(path=f'{OUT}/live_v561_opening.png')
        page.evaluate("window.__JIU3D__.enterGame('v561live')")
        page.wait_for_timeout(400)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        page.wait_for_timeout(1500)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(600)
        v0 = page.evaluate("window.__JIU3D__.v561()")
        rep['wide0'] = {k: v0[k] for k in ['version', 'badge', 'title', 'errN', 'loopErrN', 'emojiBody']}
        page.screenshot(path=f'{OUT}/live_v561_wide_home.png')
        # 가렌트 해금 · 편성 · 대검
        g = page.evaluate("window.__JIU3D__.debugUnlockGarent()")
        page.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", g['id'])
        gOK = False
        for _ in range(30):
            if page.evaluate("!!window.__JIU3D__.v561().garent.partyUnit"): gOK = True; break
            page.wait_for_timeout(500)
        gg = page.evaluate("window.__JIU3D__.v561().garent")
        rep['garent'] = {'unlock': g, 'partyUnit': gg.get('partyUnit'), 'sword': gg.get('sword'), 'gOK': gOK}
        # 갤러리: 가렌트 HD · 보물지기 깃발 · 데스나이트 · 발록 · 오크
        page.evaluate("window.__JIU3D__.setView('closeup')"); page.wait_for_timeout(500)
        page.click('#galleryChips [data-char="garent"]'); page.wait_for_timeout(1800)
        page.screenshot(path=f'{OUT}/live_v561_garent.png')
        hdOk = False; hdI = None
        for _ in range(24):
            hdI = page.evaluate("window.__JIU3D__.closeupHDInfo()")
            if hdI and ('garent' in (hdI.get('applied') or [])): hdOk = True; break
            page.wait_for_timeout(500)
        rep['garentHD'] = {'ok': hdOk, 'applied': hdI.get('applied') if hdI else None}
        gal = {}
        for k in ['treasure_warden', 'death_knight', 'balrog']:
            page.click(f'#galleryChips [data-char="{k}"]')
            ld = False
            for _ in range(36):
                if page.evaluate(f"window.__JIU3D__.v561().modelsNew.{k}.loaded"): ld = True; break
                page.wait_for_timeout(500)
            page.wait_for_timeout(1200)
            gal[k] = {'loaded': ld}
            page.screenshot(path=f'{OUT}/live_v561_{k}.png')
            if k == 'treasure_warden':
                f1 = page.evaluate("window.__JIU3D__.v561().flag"); page.wait_for_timeout(500); f2 = page.evaluate("window.__JIU3D__.v561().flag")
                gal[k]['flag'] = {'f1': {kk: f1[kk] for kk in ['maxDz', 'edgeDz', 'sumAbs', 'bone']}, 'f2': {kk: f2[kk] for kk in ['maxDz', 'edgeDz', 'sumAbs']}}
        rep['gallery'] = gal
        page.evaluate("window.__JIU3D__.setView('battle')"); page.wait_for_timeout(400)
        # 부활 주문서 12h 쿨타임 라이브
        page.evaluate("window.__JIU3D__.debugSetLumen(2000000)")
        page.evaluate("window.__JIU3D__.debugOpenSheet('shop')"); page.wait_for_timeout(500)
        page.click('#sheetBody [data-act="shop-buy"][data-sku="revive_scroll"]'); page.wait_for_timeout(700)
        rc = page.evaluate("window.__JIU3D__.v561().reviveCd")
        btn = page.evaluate("(()=>{const b=document.querySelector('#sheetBody [data-act=\"shop-buy\"][data-sku=\"revive_scroll\"]'); return {disabled: b?b.disabled:null, text: b?b.innerText:''};})()")
        rep['revive'] = {'cd': rc, 'btn': btn, 'hms': bool(HMS.search(btn.get('text') or ''))}
        page.screenshot(path=f'{OUT}/live_v561_shop_revive_cd.png')
        page.evaluate("window.__JIU3D__.debugCloseAll(); window.__JIU3D__.debugSetReviveCd(0)")
        # 밸런스
        bal = page.evaluate("window.__JIU3D__.v561().balance")
        rep['balance'] = bal
        # ② 지하묘지 신규 7종 스폰
        page.evaluate("window.__JIU3D__.switchMap('catacomb')"); page.wait_for_timeout(1500)
        page.evaluate("Promise.all([window.__JIU3D__.loadKey('death_knight'), window.__JIU3D__.loadKey('balrog')])"); page.wait_for_timeout(500)
        page.evaluate("window.__JIU3D__.debugFreezeEnemies(true)")
        for k, dx, dz in [('venom_ghoul', -2.3, 1.5), ('tomb_warden', -0.9, 2.0), ('plague_zombie', 0.4, 1.6), ('cursed_knight', 1.7, 1.8), ('treasure_warden', 3.0, 1.4), ('death_knight', -3.2, 0.9), ('balrog', 3.9, 0.7)]:
            page.evaluate("([k,dx,dz])=>window.__JIU3D__.debugSpawnAtOffset(k, dx, dz)", [k, dx, dz]); page.wait_for_timeout(200)
        page.wait_for_timeout(2400)
        cat = page.evaluate("window.__JIU3D__.v561().catacomb.alive")
        rep['catacombAlive'] = [(e['variant'], e['rig'], e['rigBones'], e['lv'], e['hpMax'], e['hasFlag']) for e in cat]
        page.screenshot(path=f'{OUT}/live_v561_catacomb.png')
        fin = page.evaluate("(() => { const v = window.__JIU3D__.v561(); return { errN: v.errN, loopErrN: v.loopErrN, windowErrors: (window.__errors || []).slice(0, 8), emoji: v.emojiBody, badge: v.badge, title: v.title }; })()")
        fin['pageErrN'] = len(errs); fin['pageErrs'] = errs[:6]
        rep['final'] = fin
        ctx.close()

        # 세로 432×900 라이브: 회전 안내
        ctx2 = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                             user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
        p2 = ctx2.new_page(); e2 = []
        p2.on('pageerror', lambda e: e2.append('pageerror:' + str(e)[:200]))
        p2.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        p2.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        p2.wait_for_timeout(500)
        rep['portrait'] = p2.evaluate("window.__JIU3D__.v56().orientation")
        p2.set_viewport_size({'width': 900, 'height': 432}); p2.wait_for_timeout(400)
        rep['portraitAfterRotate'] = p2.evaluate("({attr:window.__JIU3D__.v56().orientation.attr, hidden:window.__JIU3D__.v56().orientation.overlayHidden})")
        rep['portraitErrs'] = e2[:4]
        ctx2.close(); b.close()

rep['error_count'] = rep.get('final', {}).get('errN', -1)
w0 = rep.get('wide0', {})
op = rep.get('opening') or {}
g = rep.get('garent') or {}
gl = rep.get('gallery') or {}
rv = rep.get('revive') or {}
ba = rep.get('balance') or {}
cat = rep.get('catacombAlive') or []
rep['livePass'] = bool(
    live_ok and assets_ok and op.get('coversViewport') is True and op.get('objectFit') == 'cover' and op.get('letterbox') == 0
    and w0.get('version') == 'v5.6.1' and w0.get('badge') == '3D · v5.6.1' and 'v5.6.1' in (w0.get('title') or '')
    and rep.get('final', {}).get('errN') == 0 and rep.get('final', {}).get('loopErrN') == 0 and rep.get('final', {}).get('pageErrN') == 0 and rep.get('final', {}).get('emoji') == 0
    and g.get('gOK') and (g.get('sword') or {}).get('bone') == 'RightHand' and (g.get('sword') or {}).get('parts') == 10
    and (rep.get('garentHD') or {}).get('ok') is True
    and all(gl.get(k, {}).get('loaded') for k in ['treasure_warden', 'death_knight', 'balrog'])
    and (rv.get('cd') or {}).get('constMs') == 43200000 and (rv.get('cd') or {}).get('remainMs', 0) > 43180000 and rv.get('hms') and (rv.get('btn') or {}).get('disabled') is True
    and ba.get('expedScale') == 0.55 and ba.get('catacomb3LvMax') == 34 and ba.get('xpDeltaMul') == [1, 0.8, 0.6, 0.45, 0.32, 0.22, 0.15, 0.1, 0.05]
    and len([x for x in cat if x[1] is True and x[2] == 20]) >= 7
    and (rep.get('portrait') or {}).get('overlayHidden') is False and (rep.get('portrait') or {}).get('overlayDisplay') == 'flex'
    and (rep.get('portraitAfterRotate') or {}).get('hidden') is True and (rep.get('portraitAfterRotate') or {}).get('attr') == 'landscape'
)
rep['totalSec'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v561_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livePass'], 'final', json.dumps(rep.get('final'), ensure_ascii=False)[:300], 'totalSec', rep['totalSec'])
