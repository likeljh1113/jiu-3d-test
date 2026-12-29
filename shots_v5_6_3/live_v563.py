#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.3 라이브 검증 — HTTP 200 · 배지 3D · v5.6.3 · 신규 자산 200 · 관계망 200종 · 모르가나 · 합성 모달 · error_count 0 · emoji 0"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_3'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}; t0 = time.time()


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


ASSETS = ['index.html', 'assets/jiu3d_rel_grades_102.js', 'assets/jiu3d_rel_200_extension.js', 'assets/jiu3d_command_core.js',
          'assets/morgana_h35_opt.glb', 'assets/lycan_h35_opt.glb', 'assets/bugbear_h35_opt.glb', 'assets/ogre_h35_opt.glb',
          'assets/dark_elf_h35_opt.glb', 'assets/king_bugbear_h35_opt.glb', 'assets/portraits/morgana.webp', 'assets/hd/morgana_basecolor_hd.webp',
          'assets/fusion_altar_bg.png', 'assets/fusion_alchemy_circle_mask_white.webp', 'assets/book_library_bg.png',
          'assets/videos/jiu_fusion_4s.mp4', 'assets/videos/jiu_fusion_fail_3s.mp4', 'assets/videos/jiu_book_fusion_3s.mp4',
          'assets/videos/jiu_book_fail_3s.mp4', 'assets/videos/jiu_death_3s.mp4']
live_ok = False; status = None
for i in range(60):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.6.3' in html and '《JIU ONLINE》 3D · v5.6.3 · 태초의 섬' in html and 'jiu3d_rel_200_extension.js' in html
                     and 'morgana_h35_opt.glb' in html and 'fusion_altar_bg.png' in html and 'book_library_bg.png' in html and 'jiu_death_3s.mp4' in html)
        if status == 200 and has_badge:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'badge_v563_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)
ast = {}
try:
    for nm in ASSETS:
        st, bb = get(URL + nm); ast[nm] = {'status': st, 'bytes': len(bb)}
except Exception as e:
    ast['err'] = str(e)[:160]
rep['assets'] = ast
assets_ok = ('err' not in ast) and all(v.get('status') == 200 and v.get('bytes', 0) > 500 for v in ast.values())
print('assets_ok', assets_ok, flush=True)

if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page()
        errs = []; missing = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.on('response', lambda r: missing.append(str(r.status) + ' ' + r.url.split('/')[-1]) if r.status >= 400 else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v563live')")
        page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        tr_open = False
        for _ in range(40):
            page.wait_for_timeout(100)
            if page.evaluate("window.__JIU3D__.trailerInfo().open"):
                tr_open = True; break
        rep['trailerOpen'] = tr_open
        if tr_open:
            page.click('#trailerSkip'); page.wait_for_timeout(300)
        page.wait_for_timeout(600)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(300)
        v = page.evaluate("window.__JIU3D__.v563()")
        rep['version'] = {'version': v['version'], 'badge': v['badge'], 'title': v['title']}
        rep['rel'] = {'summaryTotal': v['rel']['summary']['total'], 'kindsLen': v['rel']['kindsLen'], 'ext': v['rel']['ext'], 'extAttached': v['rel']['extAttached'], 'masked': v['rel']['maskedSample']['masked'], 'cond': v['rel']['condSample']}
        rep['cmd'] = {'zoneLvMargin': v['cmd']['policy']['zoneLvMargin'], 'zoneMinPotions': v['cmd']['policy']['zoneMinPotions'], 'hasDelegate': True}
        page.screenshot(path=f'{OUT}/live_v563_home.png')
        # 스토리 관계망 200종
        page.evaluate("window.__JIU3D__.openSheet('story')"); page.wait_for_timeout(500)
        page.evaluate("document.querySelector('#sheetBody').scrollTop = 99999"); page.wait_for_timeout(350)
        st = page.evaluate("(()=>{ const b=document.getElementById('sheetBody'); const items=Array.from(b.querySelectorAll('.pm-relitem')); return { n: items.length, masked: items.filter(x=>x.classList.contains('masked')).length, sec: (Array.from(b.querySelectorAll('.pm-sec')).map(x=>x.textContent).find(t=>t.indexOf('관계망')>=0)||''), foot: document.getElementById('sheetFoot').textContent }; })()")
        rep['story'] = {'n': st['n'], 'masked': st['masked'], 'sec200': '관계망 200종' in st['sec'], 'foot200': '관계망 200종' in st['foot']}
        page.screenshot(path=f'{OUT}/live_v563_rel200.png')
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(200)
        # 합성 모달(제단 v2 배경) + 모르가나 갤러리
        page.evaluate("window.__JIU3D__.openSheet('synth')"); page.wait_for_timeout(500)
        syn = page.evaluate("(()=>{ const sh=document.querySelector('#sheetModal .sheet'); const tab=document.querySelector('#sheetTabs .v56-tab.on'); return { dataTab: sh.getAttribute('data-tab'), before: getComputedStyle(sh,'::before').backgroundImage.slice(-44), tabColor: tab?getComputedStyle(tab).color:null }; })()")
        rep['synthModal'] = syn
        page.screenshot(path=f'{OUT}/live_v563_synth.png')
        page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugCloseAll();"); page.wait_for_timeout(250)
        go = page.evaluate("window.__JIU3D__.setGalleryChar('morgana').then(()=>true).catch(e=>String(e))")
        page.wait_for_timeout(700)
        g = page.evaluate("(()=>{ const A=window.__JIU3D__; const r=A.rigInfo(); const gg=r.gallery.find(x=>x.kind==='morgana'); return { rig: gg ? { totalBones: gg.totalBones, skinned: gg.skinned, motion: gg.motion } : null }; })()")
        rep['morganaGallery'] = g
        page.wait_for_timeout(300)
        fin = page.evaluate("(() => { const v = window.__JIU3D__.v563(); const v5 = window.__JIU3D__.v561(); return { errN: v.errN, loopErrN: v5.loopErrN, windowErrors: (window.__errors || []).slice(-6), emoji: v5.emojiBody, badge: v.badge, title: v.title, keys: v5.saveKeys }; })()")
        fin['pageErrN'] = len(errs); fin['pageErrs'] = errs[:6]; fin['missing'] = sorted(set(missing))
        rep['final'] = fin
        ctx.close(); b.close()

rep['error_count'] = rep.get('final', {}).get('errN', -1)
fv = rep.get('final') or {}
rep['livePass'] = bool(
    live_ok and assets_ok and rep.get('trailerOpen') is True
    and rep.get('version', {}).get('version') == 'v5.6.3' and rep.get('version', {}).get('badge') == '3D · v5.6.3' and 'v5.6.3' in (rep.get('version', {}).get('title') or '')
    and rep.get('rel', {}).get('summaryTotal') == 200 and rep.get('rel', {}).get('kindsLen') == 200 and rep.get('rel', {}).get('ext', {}).get('added') == 90 and rep.get('rel', {}).get('masked') is True and rep.get('rel', {}).get('cond') == '???'
    and rep.get('story', {}).get('n') == 200 and rep.get('story', {}).get('masked') == 98 and rep.get('story', {}).get('sec200') is True and rep.get('story', {}).get('foot200') is True
    and rep.get('synthModal', {}).get('dataTab') == 'avatar' and 'fusion_altar_bg' in (rep.get('synthModal', {}).get('before') or '') and rep.get('synthModal', {}).get('tabColor') == 'rgb(18, 16, 10)'
    and (rep.get('morganaGallery', {}).get('rig') or {}).get('totalBones') == 65 and (rep.get('morganaGallery', {}).get('rig') or {}).get('skinned') is True
    and fv.get('errN') == 0 and fv.get('loopErrN') == 0 and fv.get('pageErrN') == 0 and fv.get('emoji') == 0 and len(fv.get('missing') or []) == 0
)
rep['totalSec'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v563_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livePass'], 'final', json.dumps(rep.get('final'), ensure_ascii=False)[:300], 'totalSec', rep['totalSec'])
