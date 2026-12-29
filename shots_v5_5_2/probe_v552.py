#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.2 스모크 프로브 — 로컬 서버 · v3 마스크 · 결투장 1호 입장/전투/복귀 · 프레임리스 미니 상태창"""
import functools, http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5_2'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
rep = {'checks': {}, 'info': {}}
errs = []


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None:
        rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:300]) if detail is not None else ''))


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v552probe')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    page.wait_for_timeout(1500)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(300)

    def V(expr='v'):
        return page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v552(); return (" + expr + "); })()")

    # 보상 동료 추가 + 2인 편성
    ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(4)")
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", ids[:1])
    page.wait_for_timeout(1200)
    print('companions', ids)

    v0 = V()
    chk('badge_v552', v0['badge'] == '3D · v5.5.2', v0['badge'])
    chk('mask_loaded_island', v0['mask']['loaded'] and v0['mask']['shadeLoaded'] and v0['mask']['w'] == 2464 and v0['mask']['h'] == 1386 and v0['mask']['navReady'], v0['mask'])
    ov = page.evaluate("window.__JIU3D__.maskOverlapScan()")
    chk('island_golden_rule_overlap0', ov and ov['overlapWalk0ShadeGt0'] == 0, ov)
    # 대교 난간 / 세계수 광장 돌난간 face·base (quarter 좌표)
    pts = {'bal_face': (1170, 302), 'bal_base': (1115, 337), 'br_face': (1150, 812), 'br_base': (1015, 783)}
    mv = {}
    for k, (x, y) in pts.items():
        mv[k] = page.evaluate("([u,v])=>window.__JIU3D__.maskAtUV(u,v)", [x / 2464, y / 1386])
    chk('island_plaza_rail_xray', mv['bal_face']['walk'] == 1 and mv['bal_face']['shade'] >= 0.7 and mv['bal_base']['walk'] == 0, mv)
    chk('island_bridge_rail_xray', mv['br_face']['walk'] == 1 and mv['br_face']['shade'] >= 0.7 and mv['br_base']['walk'] == 0, mv['br_face'])
    # 미니 상태창 프레임리스
    msb = v0['miniStatus']['border']
    chk('mini_frameless', msb and msb['border'].split(' ')[0] in ('0px', '0') and msb['bg'] == 'none' and (msb['shadow'] == 'none' or msb['shadow'] == '') and msb['textShadow'] not in ('', 'none'), msb)
    page.screenshot(path=f'{RAW}/island_v552.png')

    # ── 결투: 편성 시트 [결투] → 상대 선택 → 입장 ──
    page.evaluate("window.__JIU3D__.openSheet('party')")
    page.wait_for_timeout(350)
    hasBtn = page.evaluate("!!document.querySelector('#sheetFoot [data-act=\"duel-open\"]')")
    chk('party_sheet_duel_btn', hasBtn)
    page.screenshot(path=f'{RAW}/sheet_party_duel_btn.png')
    page.click('#sheetFoot [data-act="duel-open"]')
    page.wait_for_timeout(300)
    vm = V('({d:v.duel, pk: window.__JIU3D__.state.duelPick})')
    chk('duel_modal_open', vm['d']['modal']['open'] and vm['d']['modal']['picks'] >= 2 and not vm['d']['modal']['hasUndefined'] and vm['d']['modal']['emoji'] == 0, vm['d']['modal'])
    # B를 다른 동료로 선택
    other = [x for x in ids if x != vm['pk']['b']][0]
    page.evaluate("(id)=>window.__JIU3D__.duelPickSet('b', id)", other)
    page.wait_for_timeout(150)
    page.screenshot(path=f'{RAW}/duel_picker.png')
    # 입장 전 마지막 사냥 자리 기록
    before = V('({pos:v.pos, map:window.__JIU3D__.state.map})')
    page.evaluate("window.__JIU3D__.debugSaveAndPos()")
    r = page.evaluate("window.__JIU3D__.debugDuelGo()")
    page.wait_for_timeout(2500)
    v1 = V()
    print('duel state after go:', json.dumps({k: v1['duel'][k] for k in ['active', 'phase', 'kind', 'map', 'aId', 'bId', 'units', 'enemies', 'spawnerSlots', 'partyUnitsSame', 'hud']}, ensure_ascii=False)[:900])
    chk('duel_entered', v1['duel']['active'] and v1['duel']['map'] == 'duel_arena' and len(v1['duel']['units']) == 2 and v1['duel']['partyUnitsSame'], v1['duel']['phase'])
    chk('duel_channel_clean', v1['duel']['enemies'] == 0 and v1['duel']['spawnerSlots'] == 0 and not v1['duel']['bossBarShown'], [v1['duel']['enemies'], v1['duel']['spawnerSlots']])
    chk('duel_mask_loaded', v1['mask']['w'] == 1344 and v1['mask']['h'] == 756 and v1['mask']['loaded'], v1['mask'])
    page.wait_for_timeout(700)
    page.screenshot(path=f'{RAW}/duel_start.png')

    # 스폰 A/B가 마스크 1:1 (u 0.3734/0.6263, v 0.5245) 인지
    us = page.evaluate("""() => { const A=window.__JIU3D__; const d=A.v552().duel; const bg=A.state.island.bg; return { bg: bg ? { kx: bg.kx, kz: bg.kz, bgW: bg.bgW, bgH: bg.bgH, anchorV: bg.anchorV, camX: bg.camX, camZ: bg.camZ } : null, units: d.units, walk: d.units.map(u => A.maskNearestSample(u.x, u.z) ) }; }""")
    print('duel spawns', json.dumps(us, ensure_ascii=False)[:600])

    # 전투 진행 (timeMul 2.5 로 가속)
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(2.5)")
    t0 = time.time(); res = None
    while time.time() - t0 < 40:
        v = V()
        if v['duel']['phase'] == 'result':
            res = v['duel']; break
        page.wait_for_timeout(500)
    page.screenshot(path=f'{RAW}/duel_result.png')
    print('duel result:', json.dumps({k: res[k] for k in ['phase', 'winnerId', 'loserId', 'hits', 'damage', 'result', 'hud', 'resultEl']} if res else None, ensure_ascii=False)[:1200])
    chk('duel_combat_finished', res is not None and res['phase'] == 'result' and res['hits'] >= 3 and res['winnerId'], res['hits'] if res else None)
    if res and res['result']:
        r0 = res['result']
        chk('duel_safe_stop_30', (r0['hpL'] / r0['hpMaxL']) <= 0.3001 or (r0['hpW'] / r0['hpMaxW']) <= 0.3001, [r0['hpL'], r0['hpMaxL'], r0['hpW'], r0['hpMaxW']])
        chk('duel_result_overlay', res['resultEl']['open'] and res['resultEl']['emoji'] == 0 and ('승리' in res['resultEl']['text']), res['resultEl']['text'][:260])
    rel = page.evaluate("window.__JIU3D__.debugRelationSnapshot()")
    print('relation:', json.dumps(rel, ensure_ascii=False)[:600])
    chk('relation_new_kinds', rel and '호적수' in rel['hasNew'] and '인정' in rel['hasNew'] and rel['kinds'] >= 102, rel['hasNew'] if rel else None)
    chk('relation_changed', rel and len(rel['rels']) >= 1 and any(('호적수' in r['scores'] or '인정' in r['scores']) for r in rel['rels']), rel['rels'] if rel else None)
    bub = page.evaluate("window.__JIU3D__.debugLastBubbles()")
    print('bubbles:', json.dumps(bub, ensure_ascii=False)[:400])
    chk('duel_win_lose_bubbles', any(b['key'] == 'win' for b in bub) and any(b['key'] == 'lose' for b in bub), [b['key'] for b in bub])

    # [원래 자리로 복귀] 클릭
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
    page.click('#drBack')
    page.wait_for_timeout(3000)
    v2 = V()
    print('after exit:', json.dumps({k: v2['duel'][k] for k in ['active', 'map', 'partyUnitsN', 'bodyDuelOn', 'lastExit']}, ensure_ascii=False)[:500], 'pos', v2.get('pos') if 'pos' in v2 else '')
    print('lastExit', json.dumps(v2['duel']['lastExit'], ensure_ascii=False))
    chk('exit_returned_lastpos', (not v2['duel']['active']) and v2['duel']['map'] == before['map'] and abs(v2['duel']['lastExit']['pos']['x'] - before['pos']['x']) < 0.35 and abs(v2['duel']['lastExit']['pos']['z'] - before['pos']['z']) < 0.35,
        {'before': before['pos'], 'lastExit': v2['duel']['lastExit']})
    chk('duel_cleanup', (not v2['duel']['bodyDuelOn']) and v2['duel']['hud']['hidden'] and v2['duel']['partyUnitsN'] == 2 and v2['mask']['w'] == 2464, [v2['duel']['partyUnitsN'], v2['mask']['w']])
    page.screenshot(path=f'{RAW}/island_after_duel.png')

    # 포기 즉시 복귀
    page.evaluate("window.__JIU3D__.debugDuelStart('karina', '%s', 'friendly')" % other)
    page.wait_for_timeout(2200)
    va = V()
    chk('duel2_active', va['duel']['active'] and va['duel']['map'] == 'duel_arena', va['duel']['phase'])
    page.click('#dhForfeit')
    page.wait_for_timeout(3000)
    vb = V()
    chk('forfeit_immediate_return', (not vb['duel']['active']) and vb['duel']['map'] == before['map'] and vb['duel']['phase'] == 'idle', vb['duel']['lastExit'])

    # item contest
    chk('err0', (V()['errN'] == 0) and (V()['loopErrN'] == 0) and len(errs) == 0, {'windowErrors': page.evaluate("(window.__errors||[]).slice(0,8)"), 'errs': errs[:5]})
    print('emojiBody', V()['emojiBody'])
    json.dump(rep, open(f'{OUT}/probe_v552.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    b.close()
print('DONE')
