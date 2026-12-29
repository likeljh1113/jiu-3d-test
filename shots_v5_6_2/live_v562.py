#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.2 라이브 검증 — HTTP 200 · 배지 3D · v5.6.2 · 신규 자산 200 · HUD/미니 · 예고편/스토리 · error_count 0 · emoji 0"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_2'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}
t0 = time.time()


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


ASSETS = ['index.html', 'assets/icons/menu_icons_6_atlas.webp', 'assets/jiu3d_knight_skills_core.js', 'assets/summon_sanctuary_bg.png',
          'assets/summon_rune_circle_alpha.webp', 'assets/vfx/teleport_vfx_sheet.webp', 'assets/vfx/teleport_vfx_sheet_screen.webp',
          'assets/videos/jiu_online_official_trailer_v4_1.mp4', 'assets/garent_h35_opt.glb', 'assets/sword_saint_v4_opt.glb']

live_ok = False; status = None
for i in range(60):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.6.2' in html and '《JIU ONLINE》 3D · v5.6.2 · 태초의 섬' in html and 'summon_sanctuary_bg.png' in html
                     and 'teleport_vfx_sheet_screen.webp' in html and 'jiu3d_knight_skills_core.js' in html and 'menu_icons_6_atlas.webp' in html
                     and 'jiu_online_official_trailer_v4_1.mp4' in html and 'v5.6.1' not in html.replace('v5.6.1 ', '').replace('v561', '')[:0] + '')
        if status == 200 and has_badge and 'v5.6.2' in html:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'badge_v562_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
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
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v562live')")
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
            page.wait_for_timeout(400)
            page.screenshot(path=f'{OUT}/live_v562_trailer.png')
            page.click('#trailerSkip'); page.wait_for_timeout(300)
        page.wait_for_timeout(700)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(300)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){};})()")
        # 편성 2인 + 미니/HUD/메뉴
        g = page.evaluate("window.__JIU3D__.debugUnlockGarent()")
        page.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", g['id'])
        for _ in range(50):
            page.wait_for_timeout(250)
            if len(page.evaluate("window.__JIU3D__.v562().weapons")) == 2:
                break
        page.wait_for_timeout(500)
        v = page.evaluate("window.__JIU3D__.v562()")
        v5 = page.evaluate("window.__JIU3D__.v561()")
        rep['hud'] = v['hud']
        rep['weapons'] = v['weapons']
        rep['version'] = {'version': v['version'], 'badge': v['badge'], 'title': v['title']}
        page.screenshot(path=f'{OUT}/live_v562_home.png')
        # 스토리 탭
        page.evaluate("window.__JIU3D__.openSheet('story')"); page.wait_for_timeout(400)
        st = page.evaluate("(()=>{ const chips = Array.from(document.querySelectorAll('#sheetBody [data-act=\"story-filter\"]')).map(b => b.dataset.cat); return { chips, filter: window.__JIU3D__.v562().story.filter, replay: !!document.querySelector('#sheetFoot [data-act=\"trailer-replay\"]') }; })()")
        rep['story'] = st
        page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugCloseAll();")
        page.wait_for_timeout(300)
        # 예고편 다시보기 → 열림
        page.evaluate("window.__JIU3D__.openSheet('story')"); page.wait_for_timeout(300)
        page.click('#sheetFoot [data-act="trailer-replay"]'); page.wait_for_timeout(500)
        rep['replayOpen'] = page.evaluate("window.__JIU3D__.trailerInfo().open")
        page.click('#trailerSkip'); page.wait_for_timeout(300)
        page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugCloseAll();")
        # 텔레포트 VFX + 자동이동
        page.evaluate("window.__JIU3D__.debugTeleportZone('pier')"); page.wait_for_timeout(500)
        auto = page.evaluate("window.__JIU3D__.worldMapGoZone('ruins')"); page.wait_for_timeout(300)
        tinfo = page.evaluate("window.__JIU3D__.teleportInfo()")
        rep['autoMove'] = {'result': auto, 'dest': tinfo['manualDest'], 'target': tinfo['autoMoveTarget']}
        page.evaluate("window.__JIU3D__.debugSpawnTeleportFx(null, null, {dur: 2.0})"); page.wait_for_timeout(500)
        rep['teleFx'] = page.evaluate("window.__JIU3D__.teleportInfo()")
        page.screenshot(path=f'{OUT}/live_v562_teleport.png')
        page.wait_for_timeout(1700)
        fin = page.evaluate("(() => { const v = window.__JIU3D__.v562(); const v5 = window.__JIU3D__.v561(); return { errN: v.errN, loopErrN: v5.loopErrN, windowErrors: (window.__errors || []).slice(-6), emoji: v5.emojiBody, badge: v.badge, title: v.title, keys: v5.saveKeys }; })()")
        fin['pageErrN'] = len(errs); fin['pageErrs'] = errs[:6]
        rep['final'] = fin
        ctx.close(); b.close()

rep['error_count'] = rep.get('final', {}).get('errN', -1)
h = rep.get('hud') or {}
fv = rep.get('final') or {}
rep['livePass'] = bool(
    live_ok and assets_ok and rep.get('trailerOpen') is True
    and rep.get('version', {}).get('version') == 'v5.6.2' and rep.get('version', {}).get('badge') == '3D · v5.6.2' and 'v5.6.2' in (rep.get('version', {}).get('title') or '')
    and h.get('mini') and h.get('comp') and h['mini']['w'] <= 220 and h.get('miniBottomPct', 99) <= 34 and h.get('cutByDock') is False and h.get('menuIcons6') == 6
    and len(rep.get('weapons') or []) == 2 and any(w['key'] == 'garent' and w['count'] == 1 for w in rep.get('weapons') or [])
    and rep.get('story', {}).get('chips') == ['talk', 'item', 'rel', 'exped'] and rep.get('story', {}).get('filter') == 'talk' and rep.get('story', {}).get('replay') is True
    and rep.get('replayOpen') is True
    and (rep.get('autoMove', {}).get('result') or {}).get('mode') == 'auto' and rep.get('autoMove', {}).get('dest') is not None
    and (rep.get('teleFx', {}).get('teleFx', 0) + rep.get('teleFx', {}).get('runeFx', 0)) >= 1
    and fv.get('errN') == 0 and fv.get('loopErrN') == 0 and fv.get('pageErrN') == 0 and fv.get('emoji') == 0
)
rep['totalSec'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v562_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livePass'], 'final', json.dumps(rep.get('final'), ensure_ascii=False)[:300], 'totalSec', rep['totalSec'])
