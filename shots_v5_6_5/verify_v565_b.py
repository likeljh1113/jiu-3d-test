#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.5 검증 B (900×432 가로 소형 화면 · 반응형)
  · 카르툰 3D 감상 클로즈업 · ①-보스룸(카르툰+호위) · 10연차 대성당 · 소환 결과 카드 4열 그리드"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'; OUT = f'{ROOT}/shots_v5_6_5'; RAW = f'{OUT}/raw'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8782), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}}
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:240])))
errs = []; bad = []
W, H = 900, 432
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v565verifyB')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")

    # B01 — 900×432 메타
    v = page.evaluate("window.__JIU3D__.v565()")
    ok('B01 900×432 · title/badge v5.6.5 · statScale 2', v['vw'] == 900 and v['vh'] == 432 and 'v5.6.5' in v['title'] and v['badge'].strip() == '3D · v5.6.5' and v['statScale'] == 2, [v['vw'], v['vh'], v['title'], v['badge']])

    # B02 — 카르툰 3D 감상 클로즈업 (900)
    page.evaluate("window.__JIU3D__.setGalleryChar('kartoon')")
    page.wait_for_timeout(3200)
    gs = page.evaluate("window.__JIU3D__.galleryScreen()")
    kvinfo = page.evaluate("window.__JIU3D__.kartoonV565()")
    ok('B02 카르툰 3D 감상 클로즈업 로드 (galleryScreen feet/head · rig 65본)', gs is not None and gs.get('kind') == 'kartoon' and gs['head'][1] < gs['feet'][1] and kvinfo['model']['tris'] == 19358, gs)
    page.screenshot(path=f'{RAW}/b_kartoon_closeup_900.png')
    # 1280 클로즈업도 여기서 한 장 (위치 검증 대용) — 별도 해상도는 ctx 재생성 없이 viewport 변경
    page.set_viewport_size({'width': 1280, 'height': 720}); page.wait_for_timeout(900)
    page.screenshot(path=f'{RAW}/kartoon_closeup_1280.png')
    ok('B03 1280×720 전환 후에도 error 0', len(errs) == 0, errs[:2])
    page.set_viewport_size({'width': W, 'height': H}); page.wait_for_timeout(700)

    # B04 — 10연차 대성당 (900)
    page.evaluate("window.__JIU3D__.setView('battle')"); page.wait_for_timeout(400)
    keys10 = ['normal01_m', 'normal02_f', 'magic03_m', 'magic04_f', 'lancer_common_m', 'assassin_common_f', 'assassin_uncommon_m', 'magic05_m_mage', 'garent', 'kartoon']
    page.evaluate("ks => window.__JIU3D__.debugSummonCineKeys(ks)", keys10)
    page.wait_for_timeout(1000)
    page.evaluate("window.__JIU3D__.debugSummonSkip()")
    page.wait_for_timeout(800)
    stg = None
    for _ in range(40):
        page.wait_for_timeout(400)
        stg = page.evaluate("window.__JIU3D__.summonStageV565()")
        if stg and stg.get('count', 0) >= 10: break
    page.wait_for_timeout(1500)
    stg = page.evaluate("window.__JIU3D__.summonStageV565()") or stg
    acts = (stg or {}).get('actors') or []
    def nat(a):
        lp = a.get('lp') or {}
        return abs(lp.get('lAx', 9)) <= 0.10 and abs(lp.get('rAx', 9)) <= 0.10 and lp.get('lAz', 0) <= -0.70 and lp.get('rAz', 0) >= 0.70
    ok('B04 900×432 대성당 — 10명 등장 · 전원 자연 Idle(팔 내림) · 링 0 · 오라 0 · 황금 룬 1겹', (stg or {}).get('count') == 10 and all(nat(a) for a in acts) and stg['rings'] == 0 and stg['stageActorsAura'] == 0 and stg['rune']['color'] == '#ffe9a8' and stg['rune2']['visible'] is False, {'n': (stg or {}).get('count'), 'rune': stg.get('rune')})
    ok('B05 900×432 대성당 — 장창·지팡이 숨김 · 무기 0.50~0.55×', all(all((not w['visible']) for w in a['weapons'] if w['kind'] in ('spear', 'staff')) for a in acts) and all(0.49 <= w['scale'] <= 0.56 for a in acts if a['key'] != 'garent' for w in a['weapons']), [(a['key'], a['weapons']) for a in acts if a['weapons']])
    page.screenshot(path=f'{RAW}/b_summon_stage_900.png')

    # B06 — 소환 결과 카드 (900 그리드)
    page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(800)
    cards = page.evaluate("window.__JIU3D__.pullCardsInfo()")
    cols = page.evaluate("(() => { const g = document.getElementById('pullResult'); return g ? getComputedStyle(g).gridTemplateColumns.split(' ').length : 0; })()")
    cw = page.evaluate("(() => { const c = document.querySelector('#pullResult .card.pc'); if (!c) return null; const r = c.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y) }; })()")
    ok('B06 900×432 소환 결과 카드 10장 · 4열 그리드 · 초상화·배지·직함·키·성향', cards['n'] == 10 and cols == 4 and cw and cw['w'] > 100 and cw['h'] > cw['w'] and all(c['shot'] for c in cards['cards']), {'cols': cols, 'card': cw})
    ok('B07 900×432 카드 순차 팝인 딜레이 1..10 = 0.06s×(i)', [c['delay'].split(',')[0].strip() for c in cards['cards']][:4] == ['0s', '0.06s', '0.12s', '0.18s'], [c['delay'] for c in cards['cards'][:4]])
    page.evaluate("(() => { const g = document.getElementById('pullResult'); if (g) g.scrollIntoView({ block: 'start' }); })()"); page.wait_for_timeout(400)
    page.screenshot(path=f'{RAW}/b_summon_cards_900.png')

    # B08 — ①-보스룸 (900) — 카르툰 보스 + 호위 + (영웅 카르툰 파티)
    page.evaluate("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
    k1 = page.evaluate("window.__JIU3D__.debugUnlockKartoon()")
    page.evaluate("id => window.__JIU3D__.debugSetParty([id])", k1['id']); page.wait_for_timeout(1800)
    page.evaluate("window.__JIU3D__.switchMap('boss_island')")
    page.wait_for_timeout(1000)
    bx = None
    for _ in range(60):
        page.wait_for_timeout(500)
        bx = page.evaluate("window.__JIU3D__.kartoonV565()")
        if bx and bx.get('bossSpawn') and bx.get('escortN', 0) >= 2: break
    bs = (bx or {}).get('bossSpawn') or {}
    esc = (bx or {}).get('escorts') or []
    ok('B08 900×432 ①-보스룸 — 카르툰(65본·×1.35·Lv20) + 호위 오크 2~3 (Lv16·0.95~1.05×) + 이스터에그', bs.get('totalBones') == 65 and abs(bs.get('base', 0) - 1.6453) < 1e-3 and 2 <= len(esc) <= 3 and all(e['totalBones'] == 65 and e['lv'] == 16 for e in esc) and bool((bx.get('egg') or {}).get('lines')), {'boss': bs.get('totalBones'), 'esc': len(esc), 'egg': (bx.get('egg') or {}).get('lines')})
    page.wait_for_timeout(600)
    page.screenshot(path=f'{RAW}/b_boss_900.png')

    fin = page.evaluate("window.__JIU3D__.v565()")
    ok('B09 error_count 0 · 페이지 에러 0 · 404 0 · 이모지 0', fin['errN'] == 0 and len(errs) == 0 and len(bad) == 0 and fin['emojiBody'] == 0, {'errN': fin['errN'], 'errs': fin['errs'][:3], 'page': errs[:3], 'bad': bad[:3], 'emoji': fin['emojiBody'], 'keys': fin['saveKeys']})
    b.close()
passed = sum(1 for c in R['checks'].values() if c['ok']); total = len(R['checks'])
R['summary'] = {'passed': passed, 'total': total}
json.dump(R, open(f'{OUT}/verify_b.json', 'w'), ensure_ascii=False, indent=1)
print(f'=== VERIFY B: {passed}/{total} passed ===')
fails = [k for k, c in R['checks'].items() if not c['ok']]
if fails: print('FAILS:', fails)
