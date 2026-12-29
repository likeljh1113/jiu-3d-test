#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.7 UI 눈검수 프로브 — 동료 로스터 5~6열 카드 그리드 · 상세 · 필터/정렬 · 1280×720 / 900×432"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_7/probe'
os.makedirs(OUT, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


httpd = TS(('127.0.0.1', 8794), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v567probe')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)

    # 동료 40여명 지급 (소환 10연차 두 번 + 1회)
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull1('legend','bella')"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull1('epic','kartoon')"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull1('hidden','sword_saint_v4')"); page.wait_for_timeout(200)
    print('owned', page.evaluate("window.__JIU3D__.v567().owned"))
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(200)

    # 로스터 열기
    page.evaluate("window.__JIU3D__.debugOpenSheet('roster')"); page.wait_for_timeout(900)
    li = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    print('ROSTER 1280:', json.dumps({k: li[k] for k in ('exists', 'n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'img', 'imgAllLoaded', 'imgCount', 'statuses', 'lockIcons', 'flags', 'chips', 'activeChip', 'filter', 'sort', 'sheet', 'body', 'allCardsInsideWidth', 'visibleRows', 'cardsOnScreenFirstRow', 'emojiCards')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/roster_1280.png')

    # 필터: 출격
    page.click('#rosterBar .rchip[data-filter="party"]'); page.wait_for_timeout(400)
    li2 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    print('FILTER party:', li2['n'], li2['activeChip'], li2['filter'])
    page.screenshot(path=f'{OUT}/roster_1280_party.png')
    page.click('#rosterBar .rchip[data-filter="all"]'); page.wait_for_timeout(300)

    # 정렬 2회 (등급→레벨→이름)
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(300)
    li3 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()"); print('SORT1:', li3['sort'], li3['chips'][-1])
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(300)
    li4 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()"); print('SORT2:', li4['sort'], li4['chips'][-1])
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(300)

    # 카드 탭 → 상세
    page.click('#rosterGrid .rcard[data-key="bella"]'); page.wait_for_timeout(500)
    de = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    print('DETAIL:', json.dumps({k: de.get(k) for k in ('detailOpen', 'detailName', 'detailPort', 'detailActs', 'detailHasStats', 'detailHasSkills', 'detailHasLock', 'sheet')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/roster_1280_detail.png')
    # 상세에서 잠금 토글
    page.click('#sheetBody [data-act="lock-comp"]'); page.wait_for_timeout(400)
    de2 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    print('DETAIL after lock:', de2['detailName'], 'still detail', de2['detailOpen'])
    page.click('#sheetBody [data-act="lock-comp"]'); page.wait_for_timeout(300)
    # 상세에서 편성 넣기
    page.click('#sheetBody [data-act="roster-assign"]'); page.wait_for_timeout(500)
    de3 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    print('DETAIL after assign:', de3['detailActs'], 'party=', page.evaluate("window.__JIU3D__.v567().party"))
    page.click('#sheetBody [data-act="roster-unassign"]'); page.wait_for_timeout(500)
    # 목록으로
    page.click('#rosterDetail [data-act="roster-close"]'); page.wait_for_timeout(500)
    li5 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()"); print('BACK TO GRID:', li5['exists'], li5['n'])

    # 900×432
    page.set_viewport_size({'width': 900, 'height': 432}); page.wait_for_timeout(700)
    li6 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    print('ROSTER 900:', json.dumps({k: li6[k] for k in ('exists', 'n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'sheet', 'body', 'allCardsInsideWidth', 'visibleRows', 'cardsOnScreenFirstRow')}, ensure_ascii=False))
    page.screenshot(path=f'{OUT}/roster_900.png')
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    print('errs', len(errs), errs[:5])
    b.close()
httpd.shutdown()
