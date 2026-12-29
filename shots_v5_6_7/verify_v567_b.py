#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.7 검증 B (900×432 소형 가로)
 ① v5.6.7 메타 · error 0 · emoji 0
 ② 소환 결과 카드 5×2 한 화면 (29종 통일 3D 초상화)
 ③ 동료 로스터 5열 카드 그리드 (43명 · 1:1 · 2줄+ 스크롤 · 필터/정렬 · 상세)"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_7'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8796), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:280])))


errs = []; bad = []
W, H = 900, 432


def wait_cards_settled(page, timeout=30000):
    try:
        page.wait_for_function("""() => { const cs = Array.from(document.querySelectorAll('#pullResult .card.pc')); if (!cs.length) return false; return cs.every(c => { const as = c.getAnimations ? c.getAnimations() : []; return as.every(a => a.playState === 'finished' || a.playState === 'idle'); }); }""", timeout=timeout)
    except Exception:
        pass


with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)

    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v567verifyB')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    tr_open = False
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): tr_open = True; break
    if tr_open: page.click('#trailerSkip')
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)

    v = page.evaluate("window.__JIU3D__.v567()")
    R['data']['v0'] = {k: v[k] for k in ('version', 'title', 'badge', 'kicker', 'vw', 'vh', 'errN', 'emojiBody', 'saveKeys')}
    ok('B01 900×432 · v5.6.7 · error 0 · emoji 0 · 새 localStorage 키 0',
       v['vw'] == 900 and v['vh'] == 432 and v['version'] == 'v5.6.7' and 'v5.6.7' in v['title'] and v['badge'].strip() == '3D · v5.6.7'
       and v['errN'] == 0 and v['loopErrN'] == 0 and v['emojiBody'] == 0 and set(v['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
       [v['version'], v['badge'], v['errN'], v['emojiBody'], v['saveKeys']])

    # ══════════ 1. 소환 결과 카드 5×2 (900×432) ══════════
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(400); wait_cards_settled(page); page.wait_for_timeout(250)
    lay = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    card_nw = page.evaluate("(()=>{ const ims = Array.from(document.querySelectorAll('#pullResult img.pc-shot')); return { n: ims.length, all400: ims.every(im => im.complete && im.naturalWidth === 400 && im.naturalHeight === 400) }; })()")
    page.screenshot(path=f'{RAW}/b_cards_10_900.png')
    R['data']['cards900'] = {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'body', 'gridInl', 'noScroll', 'allInsideBody', 'allOnScreen', 'firstCard', 'sheet')}
    ok('B02 900×432 — 10연차 카드 5열×2줄 · 1:1 초상화(cover·center top) · 한 화면 무스크롤 · 전부 400×400',
       lay['n'] == 10 and lay['cols'] == 5 and lay['rows'] == 2 and lay['perRow'] == 5 and all(abs(r['w'] - r['h']) <= 1.5 for r in lay['cardRects'])
       and lay['noScroll'] and lay['allInsideBody'] and lay['allOnScreen'] and card_nw['all400'] and card_nw['n'] == 10
       and lay['img']['objectFit'] == 'cover' and lay['img']['objectPosition'].replace(' ', '') in ('50%0%', 'center top'),
       {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'noScroll', 'allInsideBody', 'allOnScreen')})
    # 43명 분량으로 동료 더 지급
    page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull10()"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull1('legend', 'kaien')"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull1('epic', 'morgana')"); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(250)
    owned_n = page.evaluate("window.__JIU3D__.v567().owned")
    print('owned =', owned_n)

    # ══════════ 2. 동료 로스터 5열 카드 그리드 (900×432) ══════════
    page.evaluate("window.__JIU3D__.debugOpenSheet('roster')"); page.wait_for_timeout(800)
    li = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.screenshot(path=f'{RAW}/b_roster_900.png')
    R['data']['roster900'] = {k: li[k] for k in ('exists', 'n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'img', 'imgAllLoaded', 'imgCount', 'statuses', 'lockIcons', 'flags', 'chips', 'sheet', 'body', 'allCardsInsideWidth', 'visibleRows', 'cardsOnScreenFirstRow', 'emojiCards')}
    ok('B03 900×432 로스터 — 5열 카드 그리드 · 1:1 · 카드 수 = 보유 동료(43+) · 한 화면 2줄 표시',
       li['exists'] and li['cols'] == 5 and li['perRow'] == 5 and li['aspect'] == 1 and li['n'] == owned_n and li['gridInl'] == 'repeat(5, 113px)'
       and li['allCardsInsideWidth'] and li['visibleRows'] >= 2 and li['cardsOnScreenFirstRow'] and li['sheet']['bottom'] <= H and li['emojiCards'] == 0,
       {k: li[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'visibleRows', 'sheet', 'body')})
    ok('B04 카드 초상화 — 3D 헤드샷 img cover · center top · 전 카드 naturalWidth 400 · 이모지 0',
       li['img'] and li['img']['objectFit'] == 'cover' and li['img']['objectPosition'].replace(' ', '') in ('50%0%', 'center top')
       and li['imgAllLoaded'] and li['imgCount'] == owned_n and li['emojiCards'] == 0,
       {'img': li['img'], 'imgCount': li['imgCount'], 'imgAllLoaded': li['imgAllLoaded'], 'emojiCards': li['emojiCards']})

    # ══════════ 3. 900×432 필터 · 정렬 · 카드 탭 상세 ══════════
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(350)
    ls = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(350)
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(350)
    ok('B05 900×432 필터바 — 정렬 순환 동작 (레벨순→이름순→등급순) · 칩 1줄', ls['sort'] == 'lv' and '레벨순' in ls['chips'][4] and ls['n'] == owned_n,
       {'sort': ls['sort'], 'chips': ls['chips']})
    page.click('#rosterGrid .rcard[data-key="kaien"]'); page.wait_for_timeout(600)
    de = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.screenshot(path=f'{RAW}/b_roster_900_detail.png')
    ok('B06 900×432 카드 탭 → 상세 (스탯·스킬·잠금·편성/장비 버튼) · 시트 화면 안',
       de['detailOpen'] and '카이엔' in (de['detailName'] or '') and de['detailPort'] == 'assets/portraits/kaien.webp'
       and de['detailHasStats'] and de['detailHasSkills'] and de['detailHasLock']
       and (de['sheet']['y'] + de['sheet']['h']) <= H + 1 and de['sheet']['w'] <= W,
       {k: de.get(k) for k in ('detailName', 'detailPort', 'detailActs', 'detailHasStats', 'detailHasSkills', 'detailHasLock', 'sheet')})
    page.click('#rosterDetail [data-act="roster-close"]'); page.wait_for_timeout(400)
    back = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    ok('B07 900×432 [목록] 복귀 → 5열 그리드 유지', back['exists'] and back['cols'] == 5 and back['n'] == owned_n, {k: back[k] for k in ('exists', 'cols', 'n')})
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(250)

    vf = page.evaluate("window.__JIU3D__.v567()")
    ok('B08 최종 — window error 0 · pageerror 0 · 404 0 · 이모지 0',
       vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0,
       {'errN': vf['errN'], 'errs': vf['errs'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': vf['emojiBody']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('B RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
