#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.6 검증 B (900×432 소형 가로)
 ① GLB 무기 · ② 알 스포 방지 · ③ 5×2 카드 무스크롤 · ④ 지휘 태그 칩 무스크롤"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_6'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8786), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

R = {'checks': {}, 'data': {}}
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:260])))

def wait_cards_settled(page, timeout=30000):
    try:
        page.wait_for_function("""() => { const cs = Array.from(document.querySelectorAll('#pullResult .card.pc')); if (!cs.length) return false; return cs.every(c => { const as = c.getAnimations ? c.getAnimations() : []; return as.every(a => a.playState === 'finished' || a.playState === 'idle'); }); }""", timeout=timeout)
    except Exception:
        pass

errs = []; bad = []
W, H = 900, 432
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)

    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v566verifyB')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    tr_open = False
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): tr_open = True; break
    if tr_open: page.click('#trailerSkip')
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(500)

    v = page.evaluate("window.__JIU3D__.v566()")
    R['data']['v0'] = {k: v[k] for k in ('version', 'title', 'badge', 'kicker', 'vw', 'vh', 'errN', 'emojiBody', 'pending', 'saveKeys')}
    ok('B01 900×432 · v5.6.6 · error 0 · emoji 0 · 새 localStorage 키 0', v['vw'] == 900 and v['vh'] == 432 and v['version'] == 'v5.6.6' and 'v5.6.6' in v['title'] and v['badge'].strip() == '3D · v5.6.6' and v['errN'] == 0 and v['loopErrN'] == 0 and v['emojiBody'] == 0 and set(v['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), R['data']['v0'])
    ok('B02 900×432 — Tripo 무기 6종 GLB 전부 로드 · pending 0', len(v['weaponGlb']) == 6 and all(x['loaded'] and not x['failed'] for x in v['weaponGlb']) and v['pending'] == 0, [(x['asset'], x['loaded']) for x in v['weaponGlb']])

    # 무기 1종(검성) 900×432 감상
    page.evaluate("window.__JIU3D__.setGalleryChar('sword_saint_v4')")
    page.wait_for_function("window.__JIU3D__.state.loaded.sword_saint_v4 === true", timeout=60000)
    page.wait_for_timeout(800)
    info = None
    for _ in range(40):
        info = page.evaluate("window.__JIU3D__.weaponProbe('sword_saint_v4')")
        if info and info.get('count', 0) > 0 and all(w['filled'] for w in info['weapons']): break
        page.wait_for_timeout(200)
    page.wait_for_timeout(500)
    page.screenshot(path=f'{RAW}/b_gallery_sword_saint_v4_900.png')
    w0 = (info.get('weapons') or [{}])[0]
    ok('B03 900×432 검성 감상 — odachi GLB RightHand filled · procedural 0', info.get('asset') == 'odachi' and info.get('count') == 1 and w0.get('filled') and w0.get('bone') == 'RightHand' and not info.get('procLeft'), w0)

    # 소환 성물 스포 방지 900
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugSummonCine('legend', '카이엔', 'kaien')")
    page.wait_for_timeout(500)
    s1 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
    page.screenshot(path=f'{RAW}/b_spoiler_video_900.png')
    ok('B04 900×432 성물 영상 단계 — 등급/이름 display:none (스포 숨김)', s1['phase'] == 'video' and s1['gradeDisplay'] == 'none' and not s1['gradeVisible'] and s1['videoDisplay'] == 'block', s1)
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(1000)
    s2 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
    page.screenshot(path=f'{RAW}/b_spoiler_stage_900.png')
    ok('B05 900×432 대성당 stage — 등급/이름 공개 (display:block · visible)', s2['phase'] == 'stage' and s2['gradeDisplay'] == 'block' and s2['gradeVisible'] and s2['gradeText'] == '전설' and s2['videoDisplay'] == 'none', s2)
    page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(300)

    # 10연차 대성당 900
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugSummonCineList()")
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(4300)
    stg = page.evaluate("window.__JIU3D__.summonStageV565()")
    page.screenshot(path=f'{RAW}/b_cathedral_10_900.png')
    n_w = sum(len(a['weapons']) for a in stg['actors'])
    ok('B06 900×432 10연차 대성당 — 10명 · GLB 무기 12자루 전부 표시(숨김 0)', stg['count'] == 10 and n_w == 12 and all(w['visible'] for a in stg['actors'] for w in a['weapons']), {'actors': stg['count'], 'weapons': n_w})
    page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(300)

    # 5×2 카드 900
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(500)
    pr = page.evaluate("window.__JIU3D__.debugPull10()")
    page.wait_for_timeout(400); wait_cards_settled(page); page.wait_for_timeout(250)
    lay = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    pc = page.evaluate("window.__JIU3D__.pullCardsInfo()")
    R['data']['cards900'] = {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'body', 'gridInl', 'noScroll', 'allInsideBody', 'allOnScreen', 'firstCard', 'sheet')}
    page.screenshot(path=f'{RAW}/b_cards_10_900.png')
    ok('B07 900×432 — 10연차 카드 5열×2줄 · 1:1 초상화(cover·center top) · 스크롤 없이 한 화면', lay['n'] == 10 and lay['cols'] == 5 and lay['rows'] == 2 and lay['perRow'] == 5 and all(abs(r['w'] - r['h']) <= 1.5 for r in lay['cardRects']) and lay['noScroll'] and lay['allInsideBody'] and lay['allOnScreen'] and lay['firstCard']['w'] >= 90 and lay['img']['objectFit'] == 'cover' and lay['img']['objectPosition'].replace(' ', '') in ('50%0%', 'center top'),
       {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'noScroll', 'allInsideBody', 'allOnScreen', 'firstCard')})
    ok('B08 900×432 카드 내용 — 10장 전부 초상화(img)·등급·이름·직업·키·성향', pc['n'] == 10 and all(c.get('img') and c['img']['src'].startswith('assets/portraits/') and c['badge'] and c['name'] and 'cm' in (c['meta'] or '') and c['trait'] for c in pc['cards']), pc['cards'][0] if pc['cards'] else None)
    page.evaluate("window.__JIU3D__.debugPull1('legend', 'kaien')"); page.wait_for_timeout(300); wait_cards_settled(page); page.wait_for_timeout(200)
    lay1 = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    ok('B09 900×432 1회 소환 카드 — 1:1 · 화면 안 · 무스크롤', lay1['n'] == 1 and lay1['aspect'] == 1 and lay1['noScroll'] and lay1['allOnScreen'], {k: lay1[k] for k in ('n', 'aspect', 'firstCard', 'noScroll', 'allOnScreen')})
    page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(250)

    # 지휘 900 (onboard → 일반)
    page.evaluate("window.__JIU3D__.debugCmdResetOnboard(); window.__JIU3D__.cmdOpen()"); page.wait_for_timeout(500)
    c0 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    page.screenshot(path=f'{RAW}/b_cmd_onboard_900.png')
    ok('B10 900×432 지휘 첫 출발 세팅(onboard) — 무스크롤 · 화면 안', c0['open'] and c0['onboard'] and c0['body']['noScrollY'] and c0['body']['noScrollX'] and c0['allInsideScreen'] and '추천 사냥터' in c0['text'], {k: c0[k] for k in ('open', 'onboard', 'body', 'allInsideScreen')})
    page.evaluate("document.querySelector('#ccBody [data-cc=\"ob-apply\"]').click()"); page.wait_for_timeout(900)
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.cmdOpen()"); page.wait_for_timeout(450)
    c1 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    R['data']['cmd900'] = {k: c1[k] for k in ('open', 'sheet', 'body', 'cols', 'groups', 'chips', 'on', 'offSel', 'onGold', 'onEmerald', 'allInsideScreen')}
    page.screenshot(path=f'{RAW}/b_cmd_900.png')
    ok('B11 900×432 지휘 전체 태그 칩 — 2열 · 18그룹 · 76칩 · 한 화면 무스크롤', c1['open'] and not c1['onboard'] and c1['cols'] == 2 and c1['groups'] >= 17 and c1['chips'] >= 70 and c1['body']['noScrollY'] and c1['body']['noScrollX'] and c1['allInsideScreen'] and c1['onGold'] == 17 and c1['onEmerald'] == 3, {k: c1[k] for k in ('cols', 'groups', 'chips', 'body', 'onGold', 'onEmerald', 'allInsideScreen')})
    page.evaluate("window.__JIU3D__.cmdClose()"); page.wait_for_timeout(250)

    vf = page.evaluate("window.__JIU3D__.v566()")
    ok('B12 최종 — window error 0 · pageerror 0 · 404 0 · 이모지 0', vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0, {'errN': vf['errN'], 'errs': vf['errs'], 'pageerrs': errs[:3], 'bad': bad[:3], 'emoji': vf['emojiBody']})
    b.close()

R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('B RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
