#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.2 라이브 검증 — HTTP 200 · 배지 3D · v5.5.2 · 신규 마스크 자산 200 · error_count 0 · emoji 0
   ① v3 대교 난간 X-ray 실사격 · ⚔ 결투장 1호 친선 1:1 입장→전투→결과→복귀 · 프레임리스 미니 상태창"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_5_2'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}
t0 = time.time()


def get(u):
    req = urllib.request.Request(u + '?v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.read()


live_ok = False; status = None; has_badge = False; assets_ok = False; asset_info = {}
for i in range(58):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.5.2' in html and '《JIU ONLINE》 3D · v5.5.2 · 태초의 섬' in html and 'duel_arena_01' in html)
        try:
            a = {}
            a['island_walk'], b1 = get(URL + 'assets/island_v3_4x4/walkable_mask.png'); a['island_shade'], b1b = get(URL + 'assets/island_v3_4x4/shade_occl_mask.png')
            a['cata_walk'], b2 = get(URL + 'assets/catacomb_v2_3x3/walkable_mask.png'); a['cata_shade'], b2b = get(URL + 'assets/catacomb_v2_3x3/shade_occl_mask.png')
            a['duel_walk'], b3 = get(URL + 'assets/duel_arena_01/walkable_mask.png'); a['duel_shade'], b3b = get(URL + 'assets/duel_arena_01/shade_occl_mask.png')
            a['duel_meta'], b4 = get(URL + 'assets/duel_arena_01/duel_arena_01_meta.json')
            a['jiu_v54'], b5 = get(URL + 'assets/jiu_v54_data.js')
            a['portrait'], b6 = get(URL + 'assets/portraits/seiren.webp')
            asset_info = {k: [a[k], len(b)] for k, b in [('island_walk', b1), ('island_shade', b1b), ('cata_walk', b2), ('cata_shade', b2b), ('duel_walk', b3), ('duel_shade', b3b), ('duel_meta', b4), ('jiu_v54', b5), ('portrait', b6)]}
            assets_ok = (all(v[0] == 200 for v in asset_info.values()) and len(b1) > 20000 and len(b2) > 10000 and len(b3) > 1500 and len(b3b) > 2500 and b'duel-arena' in b4 and '호적수'.encode('utf-8') in b5 and '인정'.encode('utf-8') in b5)
        except Exception as e:
            assets_ok = False; asset_info = {'err': str(e)[:160]}
        if status == 200 and has_badge and assets_ok:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:120]
    time.sleep(4)
rep['http'] = {'status': status, 'badgeInHtml': has_badge, 'assets200': assets_ok, 'assets': asset_info, 'ok': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', json.dumps(rep['http'], ensure_ascii=False)[:600])

if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                            user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v552live')")
        page.wait_for_timeout(400)
        if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
        page.wait_for_timeout(1400)
        page.evaluate("window.__JIU3D__.cmdClose()")
        page.wait_for_timeout(300)
        ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(2)")
        page.evaluate("(ids) => window.__JIU3D__.debugSetParty(ids)", ids)
        page.wait_for_timeout(1100)

        def V(expr='v'):
            return page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v552(); return (" + expr + "); })()")

        page.evaluate("window.__JIU3D__.debugNoSpawn(true)")
        page.evaluate("window.__JIU3D__.v53TeleportUV(0.4667, 0.5859)")
        page.wait_for_timeout(1800)
        li = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v552(); return {version:v.version, badge:v.badge, title:v.title, mask:v.mask, xray:A.v551().xray, pos:v.pos, mini:v.miniStatus, errN:v.errN, loopErrN:v.loopErrN};})()")
        rep['island'] = li
        page.screenshot(path=f'{OUT}/live_v552_island.png')
        # 결투 입장 (편성 시트 [결투] → 상대 선택 → 입장)
        page.evaluate("window.__JIU3D__.openSheet('party')")
        page.wait_for_timeout(350)
        hasBtn = page.evaluate("!!document.querySelector('#sheetFoot [data-act=\"duel-open\"]')")
        page.click('#sheetFoot [data-act="duel-open"]')
        page.wait_for_timeout(300)
        page.evaluate("(id)=>window.__JIU3D__.duelPickSet('b', id)", ids[0])
        page.evaluate("window.__JIU3D__.debugDuelGo()")
        end = time.time() + 4
        while time.time() < end:
            s = V('({a:v.duel.active, p:v.duel.phase, m:v.duel.map, n:v.duel.units.length})')
            if s['a'] and s['p'] == 'intro' and s['n'] == 2: break
            page.wait_for_timeout(80)
        dl = V()
        rep['duelStart'] = {k: dl['duel'][k] for k in ['active', 'phase', 'kind', 'map', 'units', 'spawn', 'enemies', 'spawnerSlots', 'bossBarShown', 'hud', 'resultEl']}
        rep['duelStart']['mask'] = dl['mask']
        page.screenshot(path=f'{OUT}/live_v552_duel.png')
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(2.5)")
        end = time.time() + 45
        while time.time() < end:
            if V('v.duel.phase') == 'result': break
            page.wait_for_timeout(400)
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
        page.wait_for_timeout(500)
        res = V('v.duel')
        rep['duelResult'] = {k: res[k] for k in ['phase', 'winnerId', 'loserId', 'hits', 'damage', 'result', 'resultEl']}
        page.screenshot(path=f'{OUT}/live_v552_result.png')
        page.wait_for_timeout(900)
        rep['bubbles'] = page.evaluate("window.__JIU3D__.debugLastBubbles()")
        page.click('#drBack')
        page.wait_for_timeout(3300)
        fin = page.evaluate("(() => { const A = window.__JIU3D__, v = A.v552(); const m = (document.body.innerText || '').match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu); return { errN: v.errN, loopErrN: v.loopErrN, windowErrors: (window.__errors || []).slice(0, 8), emoji: m ? m.length : 0, map: v.duel.map, active: v.duel.active, lastExit: v.duel.lastExit, mask: v.mask, partyUnitsN: v.duel.partyUnitsN, badge: v.badge }; })()")
        fin['hasBtn'] = hasBtn
        fin['pageErrN'] = len(errs); fin['pageErrs'] = errs[:6]
        rep['final'] = fin
        b.close()

rep['error_count'] = rep.get('final', {}).get('errN', -1)
r0 = (rep.get('duelResult', {}).get('result') or {})
li0 = rep.get('island', {})
rep['livePass'] = bool(
    live_ok and rep.get('final', {}).get('errN') == 0 and rep.get('final', {}).get('loopErrN') == 0 and rep.get('final', {}).get('pageErrN') == 0
    and rep.get('final', {}).get('emoji') == 0 and rep.get('final', {}).get('badge') == '3D · v5.5.2'
    and li0.get('version') == 'v5.5.2' and li0.get('mask', {}).get('loaded') and li0.get('mask', {}).get('w') == 2464
    and li0.get('xray', {}).get('k', 0) >= 0.5 and li0.get('mini', {}).get('border', {}).get('border', '').startswith('0px')
    and len(rep.get('duelStart', {}).get('units', [])) == 2 and rep.get('duelStart', {}).get('enemies') == 0 and rep.get('duelStart', {}).get('spawnerSlots') == 0
    and rep.get('duelStart', {}).get('mask', {}).get('w') == 1344
    and rep.get('duelResult', {}).get('phase') == 'result' and rep.get('duelResult', {}).get('hits', 0) >= 3 and r0.get('winnerId')
    and rep.get('final', {}).get('active') is False and rep.get('final', {}).get('map') == 'island' and rep.get('final', {}).get('partyUnitsN') == 2
    and rep.get('final', {}).get('mask', {}).get('w') == 2464
)
rep['totalSec'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v552_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livePass'], 'final', json.dumps(rep.get('final'), ensure_ascii=False)[:400], 'totalSec', rep['totalSec'])
