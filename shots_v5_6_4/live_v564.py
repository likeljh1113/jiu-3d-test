#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 라이브 검증 — HTTP 200 · 배지 3D · v5.6.4 · 신규 자산 200 · 셰이더 · 합성 칩 · error_count 0 · emoji 0"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_4'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}; t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

ASSETS = ['index.html', 'assets/island_alive_base.webp', 'assets/island_alive_mask.png', 'assets/island_alive_flow.png',
          'assets/lancer_common_m_h35_opt.glb', 'assets/lancer_uncommon_f_h35_opt.glb', 'assets/lancer_rare_m_h35_opt.glb',
          'assets/assassin_common_f_h35_opt.glb', 'assets/assassin_uncommon_m_h35_opt.glb', 'assets/assassin_rare_f_h35_opt.glb',
          'assets/portraits/lancer_common_m.webp', 'assets/portraits/lancer_uncommon_f.webp', 'assets/portraits/lancer_rare_m.webp',
          'assets/portraits/assassin_common_f.webp', 'assets/portraits/assassin_uncommon_m.webp', 'assets/portraits/assassin_rare_f.webp',
          'assets/hd/lancer_common_m_basecolor_hd.webp', 'assets/hd/lancer_uncommon_f_basecolor_hd.webp', 'assets/hd/lancer_rare_m_basecolor_hd.webp',
          'assets/hd/assassin_common_f_basecolor_hd.webp', 'assets/hd/assassin_uncommon_m_basecolor_hd.webp', 'assets/hd/assassin_rare_f_basecolor_hd.webp',
          'assets/hd/manifest.json', 'assets/jiu3d_codex_synth_core.js']
live_ok = False; status = None; body_html = ''
for i in range(45):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore'); body_html = html
        has_badge = ('3D · v5.6.4' in html and '《JIU ONLINE》 3D · v5.6.4 · 태초의 섬' in html and 'island_alive_base.webp' in html
                     and 'lancer_common_m_h35_opt.glb' in html and 'synthWarn' in html and 'TEST_GRANT_CHIPS' in html)
        if status == 200 and has_badge: live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'badge_v564_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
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
        page.evaluate("window.__JIU3D__.enterGame('v564live')"); page.wait_for_timeout(500)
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
        v = page.evaluate("window.__JIU3D__.v564()")
        rep['version'] = {'version': v['version'], 'badge': v['badge'], 'title': v['title']}
        rep['alive'] = page.evaluate("window.__JIU3D__.aliveInfo()")
        rep['alive']['active'] = bool(rep['alive'].get('active'))
        probes = page.evaluate("(u)=>[window.__JIU3D__.aliveProbe(u,0.0), window.__JIU3D__.aliveProbe(u,1.5)]", [[0.484, 0.6025], [0.4617, 0.084], [0.5934, 0.9782]])
        rep['probes'] = probes
        page.screenshot(path=f'{OUT}/live_v564_home.png')
        # 합성 시트 TEST 칩 (라이브)
        page.evaluate("window.__JIU3D__.debugOpenSheet('synth')"); page.wait_for_timeout(600)
        rep['synthChips'] = page.evaluate("Array.from(document.querySelectorAll('#testGrantRow .tg')).map(e=>e.textContent)")
        # 신규 캐릭터 1종 생성(라이브 GLB 200)
        mk = page.evaluate("(()=>{const A=window.__JIU3D__; const p=A.debugMakeComp('rare','lancer_rare_m','창병'); A.debugSetParty([p.id]); return p.id;})()")
        page.wait_for_timeout(1600)
        rep['lancerParty'] = page.evaluate("window.__JIU3D__.allyCombatInfo()")
        page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(500)
        page.screenshot(path=f'{OUT}/live_v564_lancer.png')
        rep['errors'] = {'n': v['errN'], 'errs': v['errs'], 'pageerrs': errs[:4], 'missing': missing[:6]}
        rep['emojiBody'] = v['emojiBody']; rep['saveKeys'] = v['saveKeys']
        rep['livePass'] = bool(live_ok and assets_ok and v['version'] == 'v5.6.4' and v['errN'] == 0 and len(errs) == 0 and len(missing) == 0 and rep['alive'].get('ready') and rep['alive'].get('active') and probes[0][0] == [0, 0, 0, 0] and rep['synthChips'] == ['+매직 스킬북 200권', '+소환권 200장'] and v['emojiBody'] == 0 and len(rep['lancerParty']) == 2)
        b.close()

json.dump(rep, open(f'{OUT}/v564_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep.get('livePass'), 'errors', rep.get('errors'))
