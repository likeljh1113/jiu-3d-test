#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.1 와이드(1280×720) 검증 — 레이아웃/UI 중심 경량 하네스.
   (헤드리스 SwiftShader 에서 1280×720 풀 시나리오는 ~80초 뒤 간헐적 WebGL 컨텍스트 손실이 있어,
    와이드에서는 배지·2인 편성·미니 상태창 2장 배치/클립·초상화·v90 아이콘·시트·어필·원정 모달·X-ray·오류 0 을 확인한다.)"""
import functools, http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5_1'
RAW = f'{OUT}/raw_wide'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
t0 = time.time()
rep = {'mode': 'wide', 'vp': [1280, 720], 'checks': {}, 'raw': RAW}

with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v551wide')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.wait_for_timeout(1200)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(300)

    def V(expr=""):
        return page.evaluate("(function(){ const A = window.__JIU3D__, v = A.v551(); return (" + (expr or "v") + "); })()")

    def shot(name):
        page.screenshot(path=f'{RAW}/{name}.png')

    ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(2)")
    setp = page.evaluate("(ids) => window.__JIU3D__.debugSetParty(ids)", ids)
    page.wait_for_timeout(900)
    v = V()
    rep['boot'] = {'badge': v['badge'], 'hud': v['party']['hud'], 'setp': setp}
    rep['mini'] = {'leader': v['mini']['rect'], 'comp': v['miniComp']['rect'], 'statClip': [v['mini']['statClip'], v['miniComp']['statClip']], 'face': [v['mini']['face'], v['miniComp']['face']]}
    shot('wide_main')
    rep['checks']['badge_v551'] = v['badge'] == '3D · v5.5.1'
    rep['checks']['party_max_1'] = len(setp) == 1 and v['party']['units'] == 2 and v['party']['hud'] == '2/2'
    rep['checks']['mini_two_cards_layout'] = (not v['mini']['hidden'] and not v['miniComp']['hidden'] and v['miniComp']['rect']['y'] >= v['mini']['rect']['bottom'] + 4
                                              and v['miniComp']['rect']['x'] == v['mini']['rect']['x'])
    rep['checks']['mini_no_clip'] = (not v['mini']['statClip'] and not v['miniComp']['statClip'] and v['mini']['sw'] <= v['mini']['cw'] + 1 and v['miniComp']['sw'] <= v['miniComp']['cw'] + 1 and v['mini']['rect']['w'] <= 230)
    rep['mini']['skillBoxW'] = page.evaluate("(() => { const r = document.getElementById('msSkills'); return r ? [r.scrollWidth, r.clientWidth] : null; })()")
    rep['checks']['mini_skills_no_overflow'] = bool(rep['mini']['skillBoxW'] and rep['mini']['skillBoxW'][0] <= rep['mini']['skillBoxW'][1] + 1)
    rep['checks']['mini_face_hq'] = (v['mini']['face']['nw'] >= 256 and v['miniComp']['face']['nw'] >= 256 and v['mini']['face']['fit'] == 'cover')
    rep['checks']['mini_trait_korean'] = ('수호자' in v['mini']['trait'] and v['miniUndefined'] == 0 and v['traitAll']['bad'] == 0)
    rep['checks']['mini_v90_icons'] = (len(v['mini']['skills']) == 4 and len(v['mini']['consumables']) == 3 and v['mini']['statIcons'] == ['6', '7', '8', '4'])
    bf = v['mini']['buffs']
    firstSq = next((i for i, x in enumerate(bf) if x['shape'] == 'sq'), len(bf))
    lastDm = max([i for i, x in enumerate(bf) if x['shape'] == 'dm'] or [-1])
    rep['checks']['buff_order_passive_first'] = bool(len(bf) >= 2 and lastDm < firstSq)

    # X-ray
    page.evaluate("window.__JIU3D__.debugSetOccl(1, true)")
    page.wait_for_timeout(1700)
    xr = V("v.xray")
    shot('wide_xray')
    rep['xray'] = xr
    rep['checks']['xray_bright'] = bool(xr['op'] >= 0.74 and xr['vis'])
    page.evaluate("window.__JIU3D__.debugSetOccl(0, true)")
    page.wait_for_timeout(200)

    # 시트
    page.evaluate("window.__JIU3D__.openSheet('party')")
    page.wait_for_timeout(350)
    shP = page.evaluate("window.__JIU3D__.debugSheetInfo()")
    shot('wide_sheet_party')
    page.evaluate("window.__JIU3D__.openSheet('roster')")
    page.wait_for_timeout(350)
    page.evaluate("(() => { const rows = document.querySelectorAll('.crow'); if (rows[0]) rows[0].setAttribute('open',''); })()")
    page.wait_for_timeout(250)
    shR = page.evaluate("window.__JIU3D__.debugSheetInfo()")
    skbar4 = page.evaluate("(() => { const b = document.querySelector('.skbar'); return b ? b.querySelectorAll('.skf').length : 0; })()")
    shot('wide_sheet_roster')
    rep['checks']['sheets_no_undefined'] = (not shP['hasUndefined'] and not shR['hasUndefined'] and '2/2' in shP['foot'] and '성향 «' in shR['body'])
    rep['checks']['skill_window_v90_icons'] = (shR['skillIcons'] >= 1 and skbar4 == 4)
    page.evaluate("window.__JIU3D__.closeSheet()")
    page.wait_for_timeout(250)

    # 어필 ①③ + 원정 허가 요청 ②
    page.evaluate("window.__JIU3D__.debugSetParty([])")
    page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugPartyAppeal()")
    page.wait_for_timeout(300)
    ap = V("v.appeal")
    shot('wide_appeal_party')
    page.evaluate("window.__JIU3D__.debugAppealNo()")
    page.wait_for_timeout(200)
    it = page.evaluate("window.__JIU3D__.debugItemAppeal()")
    page.wait_for_timeout(300)
    ap2 = V("v.appeal")
    shot('wide_appeal_item')
    page.evaluate("window.__JIU3D__.debugAppealNo()")
    page.wait_for_timeout(200)
    rep['checks']['appeals'] = bool(ap and ap['kind'] == 'party' and ap['visible'] and ap['imgs'] >= 1 and it.get('ok') and ap2 and ap2['kind'] == 'item')
    prop = page.evaluate("window.__JIU3D__.pickTestForceProposal()")
    page.wait_for_timeout(2500)
    em = V("v.expedModal")
    shot('wide_exped_modal')
    rep['expedModal'] = {k: em[k] for k in ('open', 'teams', 'members', 'imgs', 'emoji', 'hasUndefined')}
    rep['checks']['exped_modal'] = bool(em['open'] and em['teams'] >= 1 and em['members'] >= 1 and em['imgs'] >= em['members'] and em['emoji'] == 0 and not em['hasUndefined'] and '원정 허가 요청' in em['text'])
    page.evaluate("window.__JIU3D__.debugExpedLater()")
    page.wait_for_timeout(300)

    emoji = page.evaluate(r"""() => { const m = (document.body.innerText || '').match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu); return m ? m.length : 0; }""")
    fin = V("({errN:v.errN, loopErrN:v.loopErrN})")
    fin['windowErrors'] = page.evaluate("(window.__errors||[]).slice(0,8)")
    fin['emoji'] = emoji
    fin['pageErrN'] = len(errs)
    fin['pageErrs'] = errs[:8]
    rep['final'] = fin
    rep['checks']['emoji_0'] = emoji == 0
    rep['checks']['error_count_0'] = (fin['errN'] == 0 and fin['loopErrN'] == 0 and fin['pageErrN'] == 0)
    rep['pass'] = all(bool(x) for x in rep['checks'].values())
    rep['totalSec'] = round(time.time() - t0, 1)
    b.close()

with open(f'{OUT}/v551_verify_wide_light.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print(json.dumps({'checks': rep['checks'], 'pass': rep['pass'], 'totalSec': rep['totalSec'], 'errs': rep['final']['pageErrs']}, ensure_ascii=False, indent=1))
