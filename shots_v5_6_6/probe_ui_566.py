#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.6 UI 눈검수 프로브 — 알 스포 방지 · 대성당 10연차 무기 · 5×2 카드 · 지휘 태그 칩"""
import functools, http.server, threading, os, json, sys
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_6/probe'; os.makedirs(OUT, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8784), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
W, H = 1280, 720
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1); page = ctx.new_page(); page.set_default_timeout(90000)
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v566ui')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)

    # 1) 알 스포 방지 — 영상 단계 vs stage 단계
    page.evaluate("window.__JIU3D__.debugSummonCine('epic', '스포테스트', 'garent')")
    page.wait_for_timeout(500)
    sp1 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
    print('SPOILER video:', json.dumps(sp1, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/spoiler_video.png')
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(900)
    sp2 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
    print('SPOILER stage:', json.dumps(sp2, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/spoiler_stage.png')
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugSummonEnd()")
    page.wait_for_timeout(300)

    # 2) 대성당 10연차 — 전 직업 무기 6종 + 자연 Idle
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugSummonCineList()")
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(4200)
    stg = page.evaluate("window.__JIU3D__.summonStageV565()")
    print('STAGE:', json.dumps(stg, ensure_ascii=False)[:1400])
    page.screenshot(path=f'{OUT}/cathedral_10_1280.png')
    page.evaluate("window.__JIU3D__.debugSummonEnd()")
    page.wait_for_timeout(300)

    # 3) 5×2 결과 카드 (1280×720)
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')")
    page.wait_for_timeout(400)
    pr = page.evaluate("window.__JIU3D__.debugPull10()")
    print('pull10:', pr['n'], pr['grades'])
    page.wait_for_timeout(2200)
    lay1 = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    print('CARDS 1280:', json.dumps({k: lay1[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'body', 'noScroll', 'allInsideBody', 'allOnScreen', 'gridInl', 'sheet')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/cards_1280.png')
    # 900×432
    page.set_viewport_size({'width': 900, 'height': 432})
    page.wait_for_timeout(1200)
    lay2 = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    print('CARDS 900:', json.dumps({k: lay2[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'body', 'noScroll', 'allInsideBody', 'allOnScreen', 'gridInl', 'sheet')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/cards_900.png')
    # singleton card
    page.set_viewport_size({'width': 1280, 'height': 720}); page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugPull1('epic', 'garent')"); page.wait_for_timeout(1800)
    lay3 = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    print('CARD 1:', json.dumps({k: lay3[k] for k in ('n', 'multi', 'cols', 'firstCard', 'aspect', 'noScroll', 'allOnScreen')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/card_single_1280.png')
    page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(200)

    # 4) 지휘 — 첫 출발 세팅(onboard) + 일반 패널 1280 & 900
    page.evaluate("window.__JIU3D__.debugCmdResetOnboard(); window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(500)
    ci0 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    print('CMD onboard 1280:', json.dumps({k: ci0[k] for k in ('open', 'sheet', 'body', 'cols', 'groups', 'chips', 'on', 'onGold', 'onEmerald', 'onByKind', 'delegate', 'onboard', 'allInsideScreen', 'text')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/cmd_onboard_1280.png')
    # apply onboard → closes panel → reset needsOnboard false
    page.evaluate("document.querySelector('#ccBody [data-cc=\"ob-apply\"]').click()")
    page.wait_for_timeout(700)
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(400)
    ci1 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    print('CMD 1280:', json.dumps({k: ci1[k] for k in ('open', 'sheet', 'body', 'cols', 'groups', 'chips', 'on', 'offSel', 'onGold', 'onEmerald', 'onByKind', 'delegate', 'onboard', 'allInsideScreen')}, ensure_ascii=False))
    print('  onSample:', json.dumps(ci1['onSample'], ensure_ascii=False)[:600])
    print('  offSample:', json.dumps(ci1['offSample'], ensure_ascii=False)[:400])
    page.screenshot(path=f'{OUT}/cmd_1280.png')
    page.set_viewport_size({'width': 900, 'height': 432}); page.wait_for_timeout(500)
    ci2 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    print('CMD 900:', json.dumps({k: ci2[k] for k in ('open', 'sheet', 'body', 'cols', 'groups', 'chips', 'on', 'offSel', 'allInsideScreen')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/cmd_900.png')
    page.evaluate("window.__JIU3D__.cmdClose()")
    print('errs', len(errs), errs[:6])
    b.close()
