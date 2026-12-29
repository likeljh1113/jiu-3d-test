#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6 라이브 검증 — HTTP 200 · 배지 3D · v5.6 · 신규 자산 200 · 가로 전용 · error_count 0 · emoji 0"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}
t0 = time.time()


def get(u):
    req = urllib.request.Request(u + '?v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.status, r.read()


live_ok = False; status = None; has_badge = False; assets_ok = False; asset_info = {}
for i in range(60):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.6' in html and '《JIU ONLINE》 3D · v5.6 · 태초의 섬' in html and 'rotateOverlay' in html and 'jiu3d_agit_core.js' in html)
        try:
            a = {}
            names = ['assets/jiu3d_agit_core.js', 'assets/jiu3d_codex_synth_core.js', 'assets/codex_ui_core.js', 'assets/codex_ui_style.css',
                     'assets/essences_all_monsters.json', 'assets/essence_icons_atlas.webp', 'assets/summon_relic_7s.mp4', 'assets/jiu3d_command_core.js']
            sizes = {}
            for nm in names:
                st, bb = get(URL + nm); a[nm] = st; sizes[nm] = len(bb)
            asset_info = {'status': a, 'sizes': sizes}
            assets_ok = (all(v == 200 for v in a.values()) and sizes['assets/jiu3d_agit_core.js'] > 50000 and sizes['assets/jiu3d_codex_synth_core.js'] > 100000
                         and sizes['assets/essences_all_monsters.json'] > 100000 and sizes['assets/summon_relic_7s.mp4'] > 500000)
        except Exception as e:
            assets_ok = False; asset_info = {'err': str(e)[:160]}
        if status == 200 and has_badge and assets_ok:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:120]
    time.sleep(4)
rep['http'] = {'status': status, 'badgeInHtml': has_badge, 'assets200': assets_ok, 'assets': asset_info, 'ok': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', json.dumps(rep['http'], ensure_ascii=False)[:500])

if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        # ── 가로 1280×720 라이브 ──
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v56live')")
        page.wait_for_timeout(400)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        page.wait_for_timeout(1500)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(700)
        v0 = page.evaluate("window.__JIU3D__.v56()")
        rep['wide0'] = {k: v0[k] for k in ['version', 'badge', 'title', 'orientation', 'errN', 'loopErrN', 'emojiBody']}
        rep['wide0']['modules'] = {'agit': v0['agit'].get('version'), 'codex153': v0['codex'].get('speciesTotal'), 'master': v0['codex'].get('master'), 'questCands': v0['quest'].get('candidates')}
        page.screenshot(path=f'{OUT}/live_v56_wide_home.png')
        # 도감 라이브
        page.click('#btnCodex'); page.wait_for_timeout(800)
        rep['codex'] = page.evaluate("(()=>{const m=document.getElementById('codexMount'); return {mount:!!m, cards:m?m.querySelectorAll('[data-cdx-card]').length:0, text:(document.getElementById('sheetBody').innerText||'').includes('153')};})()")
        page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(200)
        # 장비 휠 라이브
        page.evaluate("([s,r])=>{const g=window.__JIU3D__.gearGive(s,r,12); window.__JIU3D__.equipItem(g.id,'karina');}", ['weapon', 'epic'])
        page.wait_for_timeout(200)
        page.click('#btnWheel'); page.wait_for_timeout(400)
        page.evaluate("window.__JIU3D__.debugWheelHover('weapon')"); page.wait_for_timeout(300)
        w = page.evaluate("window.__JIU3D__.v56().wheel")
        rep['wheel'] = {k: w[k] for k in ['open', 'slotN', 'nameLabelsInRing', 'detailActions', 'statRows', 'transparent']}
        rep['wheel']['detailText'] = w['detailText'][:120]
        page.screenshot(path=f'{OUT}/live_v56_wheel.png')
        page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(200)
        # 소환 연출 라이브 (영상 → 3D 룬 스테이지)
        rep['summon'] = page.evaluate("window.__JIU3D__.debugSummonCine('epic')")
        page.wait_for_timeout(500)
        s1 = page.evaluate("window.__JIU3D__.v56().summon")
        if s1['phase'] == 'video':
            page.evaluate("window.__JIU3D__.debugSummonStage()")
        page.wait_for_timeout(1400)
        s2 = page.evaluate("window.__JIU3D__.v56().summon")
        rep['summonStage'] = {k: s2[k] for k in ['phase', 'actorKey', 'actorY', 'runeOp', 'pillarOp', 'bodyClass']}
        page.screenshot(path=f'{OUT}/live_v56_summon.png')
        page.evaluate("window.__JIU3D__.debugSummonSkip()")
        page.wait_for_timeout(300)
        # 타격감 라이브 (실전투 1회: 일반/콤보3 hitstop·펀치·임팩트)
        page.evaluate("window.__JIU3D__.debugSpawnAtOffset('goblin', 0.0, 1.25)")
        page.wait_for_timeout(2000)
        page.evaluate("window.__JIU3D__.debugFaceLeader(0, 1); window.__JIU3D__.debugPoseFreeze(0.47, 0, 1)")
        page.wait_for_timeout(700)
        hf = page.evaluate("window.__JIU3D__.v56().hitFeel")
        hit = page.evaluate("window.__JIU3D__.debugHitFxDemo(0, false)")
        rep['hitFeel'] = {'pose': hf['leaderPose'], 'lunge': hf['lunge'], 'hit': {k: hit.get(k) for k in ['hitstopT', 'punchAmp', 'shards', 'arcs', 'rings']}}
        page.evaluate("window.__JIU3D__.debugPoseUnfreeze()")
        page.wait_for_timeout(200)
        fin = page.evaluate("(() => { const v = window.__JIU3D__.v56(); const m = (document.body.innerText || '').match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu); return { errN: v.errN, loopErrN: v.loopErrN, windowErrors: (window.__errors || []).slice(0, 8), emoji: m ? m.length : 0, badge: v.badge }; })()")
        fin['pageErrN'] = len(errs); fin['pageErrs'] = errs[:6]
        rep['final'] = fin
        ctx.close()

        # ── 세로 432×900 라이브: 회전 안내 1장 ──
        ctx2 = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                             user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
        p2 = ctx2.new_page()
        e2 = []
        p2.on('pageerror', lambda e: e2.append('pageerror:' + str(e)[:200]))
        p2.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        p2.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        p2.wait_for_timeout(500)
        rep['portrait'] = p2.evaluate("window.__JIU3D__.v56().orientation")
        p2.screenshot(path=f'{OUT}/live_v56_portrait.png')
        p2.set_viewport_size({'width': 900, 'height': 432})
        p2.wait_for_timeout(400)
        rep['portraitAfterRotate'] = p2.evaluate("({attr:window.__JIU3D__.v56().orientation.attr, hidden:window.__JIU3D__.v56().orientation.overlayHidden})")
        rep['portraitErrs'] = e2[:4]
        ctx2.close()
        b.close()

rep['error_count'] = rep.get('final', {}).get('errN', -1)
w0 = rep.get('wide0', {})
rep['livePass'] = bool(
    live_ok and rep.get('final', {}).get('errN') == 0 and rep.get('final', {}).get('loopErrN') == 0 and rep.get('final', {}).get('pageErrN') == 0
    and rep.get('final', {}).get('emoji') == 0 and rep.get('final', {}).get('badge') == '3D · v5.6'
    and w0.get('version') == 'v5.6' and w0.get('orientation', {}).get('overlayHidden') is True and w0.get('orientation', {}).get('attr') == 'landscape'
    and w0.get('modules', {}).get('codex153') == 153 and w0.get('modules', {}).get('master') is True
    and rep.get('codex', {}).get('mount') and rep.get('codex', {}).get('cards', 0) >= 20
    and rep.get('wheel', {}).get('open') and rep.get('wheel', {}).get('slotN') == 10 and rep.get('wheel', {}).get('nameLabelsInRing') == 0 and rep.get('wheel', {}).get('detailActions') == 5
    and rep.get('summonStage', {}).get('phase') == 'stage' and rep.get('summonStage', {}).get('actorKey')
    and rep.get('hitFeel', {}).get('hit', {}).get('hitstopT', 0) >= 0.04 and rep.get('hitFeel', {}).get('hit', {}).get('shards', 0) >= 8
    and rep.get('portrait', {}).get('overlayHidden') is False and rep.get('portrait', {}).get('overlayDisplay') == 'flex' and 'rotateOverlay' in rep.get('portrait', {}).get('hits', [])
    and rep.get('portraitAfterRotate', {}).get('hidden') is True and rep.get('portraitAfterRotate', {}).get('attr') == 'landscape'
)
rep['totalSec'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v56_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livePass'], 'final', json.dumps(rep.get('final'), ensure_ascii=False)[:300], 'totalSec', rep['totalSec'])
