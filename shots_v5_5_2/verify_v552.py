#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JIU ONLINE 3D v5.5.2 검증 —
   ① 태초의 섬 v3 마스크 교체 · ② 잿빛 지하묘지 v3 마스크 교체 · ⚔ 결투장 1호 인게임 실장(친선 1:1 · 아이템/자리 쟁탈 · lastMap/lastX/lastZ 복귀)
   · 미니 상태창 프레임리스(#55083) · error 0 · 이모지 0
   V552_MODE = full(모바일 432×900 · 2세션 재접속) | wide(1280×720 경량)"""
import functools, http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5_2'
MODE = os.environ.get('V552_MODE', 'full')
RAW = f'{OUT}/raw' if MODE != 'wide' else f'{OUT}/raw_wide'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
rep = {'mode': MODE, 'checks': {}, 'info': {}, 'raw': RAW}
errs = []
t0 = time.time()


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:240]) if detail is not None else ''), flush=True)


def boot_page(browser, storage=None):
    if MODE == 'wide':
        kw = dict(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    else:
        kw = dict(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                  user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    if storage is not None: kw['storage_state'] = storage
    ctx = browser.new_context(**kw)
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v552verify')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    page.wait_for_timeout(1500)
    try: page.evaluate("window.__JIU3D__.cmdClose()")
    except Exception: pass
    page.wait_for_timeout(300)
    return ctx, page


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx, page = boot_page(b)
    rep['loadSec'] = round(time.time() - t0, 1)

    def V(expr='v'):
        return page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v552(); return (" + expr + "); })()")

    def shot(name):
        page.screenshot(path=f'{RAW}/{name}.png')

    def wait_phase(seconds):
        end = time.time() + seconds
        while time.time() < end:
            v = V()
            if v['duel']['phase'] == 'result': return v['duel']
            page.wait_for_timeout(400)
        return V()['duel']

    def wait_intro(seconds=3.0):
        end = time.time() + seconds
        while time.time() < end:
            v = V('({active:v.duel.active, phase:v.duel.phase, map:v.duel.map, n:v.duel.units.length})')
            if v['active'] and v['map'] == 'duel_arena' and v['n'] == 2 and v['phase'] == 'intro':
                return True
            page.wait_for_timeout(80)
        return False

    # ═════ SESSION 1 — ① 태초의 섬 v3 · 프레임리스 · 친선 1:1 · 아이템 쟁탈 ═════
    ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(4)")
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", ids[:1])
    page.wait_for_timeout(1200)
    rep['companions'] = ids
    v0 = V()
    chk('badge_v552', v0['badge'] == '3D · v5.5.2' and 'v5.5.2' in v0['title'], [v0['badge'], v0['title']])
    chk('island_v3_mask_loaded', v0['mask']['map'] == 'island' and v0['mask']['loaded'] and v0['mask']['shadeLoaded'] and v0['mask']['w'] == 2464 and v0['mask']['h'] == 1386 and v0['mask']['navReady'], v0['mask'])
    ov = page.evaluate("window.__JIU3D__.maskOverlapScan()")
    chk('island_v3_golden_rule_overlap0', ov and ov['overlapWalk0ShadeGt0'] == 0 and ov['overlapWalk0ShadeGt64'] == 0 and ov['shadeGt64'] > 100000, ov)
    rail = {
        'bridge_face': (0.4667, 0.5859), 'bridge_base': (0.4121, 0.5649),
        'plaza_face': (0.4748, 0.2179), 'plaza_base': (0.4525, 0.2431),
        'ruins_face': (0.1453, 0.2915), 'ruins_base': (0.1453, 0.2994),
    }
    rv = {k: page.evaluate("([u,v])=>window.__JIU3D__.maskAtUV(u,v)", list(uv)) for k, uv in rail.items()}
    chk('island_v3_bridge_rail_xray_walkable', rv['bridge_face']['walk'] == 1 and rv['bridge_face']['shade'] >= 0.8 and rv['bridge_base']['walk'] == 0, rv['bridge_face'])
    chk('island_v3_plaza_balustrade_xray_walkable', rv['plaza_face']['walk'] == 1 and rv['plaza_face']['shade'] >= 0.8 and rv['plaza_base']['walk'] == 0, rv['plaza_face'])
    chk('island_v3_ruins_wall_xray_walkable', rv['ruins_face']['walk'] == 1 and rv['ruins_face']['shade'] >= 0.8 and rv['ruins_base']['walk'] == 0, [rv['ruins_face'], rv['ruins_base']])
    msb, mcb = v0['miniStatus']['border'], v0['miniStatus']['compBorder']
    def frameless(x): return x and x['border'].split(' ')[0] in ('0px', '0') and x['bg'] == 'none' and x['shadow'] in ('none', '') and x['textShadow'] not in ('', 'none')
    chk('mini_status_frameless_both', frameless(msb) and frameless(mcb), {'leader': msb['border'], 'comp': mcb['border'], 'shadow': msb['shadow'], 'textShadow': msb['textShadow']})

    page.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    page.evaluate("window.__JIU3D__.v53TeleportUV(0.4667, 0.5859)")
    page.wait_for_timeout(1700)
    vx = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v552(); return {pos:v.pos, xray:A.v551().xray, mask:A.maskNearestSample(v.pos.x, v.pos.z)};})()")
    chk('island_v3_ingame_bridge_xray', vx['xray']['k'] >= 0.5 and vx['xray']['vis'] and vx['mask']['maskVal'] == 1, vx['xray'])
    shot('island_bridge_rail_xray')
    page.evaluate("window.__JIU3D__.v53TeleportUV(0.4748, 0.2179)")
    page.wait_for_timeout(1700)
    vx2 = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v552(); return {pos:v.pos, xray:A.v551().xray, mask:A.maskNearestSample(v.pos.x, v.pos.z)};})()")
    chk('island_v3_ingame_plaza_xray', vx2['xray']['k'] >= 0.5 and vx2['xray']['vis'] and vx2['mask']['maskVal'] == 1, vx2['xray'])
    shot('island_plaza_rail_xray')
    page.evaluate("window.__JIU3D__.debugTeleport(11.44, 27.75)")   # 대교 초원 (복귀 검증은 UV 대신 이 월드 좌표로)
    page.wait_for_timeout(500)
    page.evaluate("window.__JIU3D__.v53TeleportUV(0.490, 0.912)")
    page.wait_for_timeout(700)
    vsp = V('v.pos')
    chk('island_v3_spawn_pier_walkable', vsp['zone'] == 'pier' and vsp['maskVal'] == 1, vsp['zone'])
    shot('island_mini_frameless')

    # ── 친선 1:1: 편성 시트 [결투] → 상대 선택 → 입장 ──
    page.evaluate("window.__JIU3D__.openSheet('party')")
    page.wait_for_timeout(400)
    chk('party_sheet_has_duel_btn', page.evaluate("!!document.querySelector('#sheetFoot [data-act=\"duel-open\"]')"))
    shot('sheet_party_duel_btn')
    page.click('#sheetFoot [data-act="duel-open"]')
    page.wait_for_timeout(350)
    vm = V('({d:v.duel, pk: window.__JIU3D__.state.duelPick})')
    chk('duel_picker_modal', vm['d']['modal']['open'] and vm['d']['modal']['picks'] >= 2 and not vm['d']['modal']['hasUndefined'] and vm['d']['modal']['emoji'] == 0 and ('결투장 1호' in vm['d']['modal']['text']), {k: vm['d']['modal'][k] for k in ['open', 'picks', 'hasUndefined', 'emoji']})
    other = [x for x in ids if x != vm['pk']['b']][0]
    page.evaluate("(id)=>window.__JIU3D__.duelPickSet('b', id)", other)
    page.wait_for_timeout(200)
    shot('duel_picker')
    page.evaluate("window.__JIU3D__.v53TeleportUV(0.496, 0.584)")   # 대교 초원 — 결투 전 사냥 자리
    page.wait_for_timeout(900)
    before = V('v.pos')
    page.evaluate("window.__JIU3D__.debugSaveAndPos()")
    page.evaluate("window.__JIU3D__.debugDuelGo()")
    okIntro = wait_intro(4.0)
    intro = V('({d:v.duel, pos:v.pos})')
    # 스폰 A/B 1:1 — intro 순간의 월드 좌표 → uv 역산 (meta px 501.9,396.5 / 841.7,396.5 on 1344×756)
    sp = page.evaluate("""() => { const A=window.__JIU3D__; const v=A.v552(); const bg=A.state.island.bg; const W=innerWidth; const uv=(x,z)=>[+(((x-bg.xCamMin)*bg.kx+W/2)/bg.bgW).toFixed(4), +(bg.anchorV+(z-0.96)*bg.kz/bg.bgH).toFixed(4)];
      return { uv: v.duel.units.map(u => uv(u.x, u.z)), spawn: v.duel.spawn, maskOut: [A.maskAtUV(0.1, 0.1), A.maskAtUV(0.5, 0.05), A.maskAtUV(0.5, 0.5245)], hud: v.duel.hud, active: v.duel.active, kind: v.duel.kind, map: v.duel.map, unitsN: v.duel.units.length, partySame: v.duel.partyUnitsSame, enemies: v.duel.enemies, slots: v.duel.spawnerSlots, bossBar: v.duel.bossBarShown, mask: v.mask, bodyDuelOn: v.duel.bodyDuelOn, yaw: v.duel.units.map(u => u.yaw) }; }""")
    chk('duel_friendly_entered', okIntro and sp['active'] and sp['map'] == 'duel_arena' and sp['kind'] == 'friendly' and sp['unitsN'] == 2 and sp['partySame'], [okIntro, sp['kind'], sp['kind']])
    chk('duel_spawn_AB_1to1_meta', sp['spawn'] and sp['spawn']['aUV'] == [0.3734, 0.5245] and sp['spawn']['bUV'] == [0.6263, 0.5245] and
        abs(sp['uv'][0][0] - 501.9 / 1344) < 0.004 and abs(sp['uv'][1][0] - 841.7 / 1344) < 0.004 and abs(sp['uv'][0][1] - 396.5 / 756) < 0.004 and abs(sp['uv'][1][1] - 396.5 / 756) < 0.004, {'uv': sp['uv'], 'spawn': sp['spawn']})
    chk('duel_spawn_faces_each_other', abs(sp['yaw'][0] - 1.571) < 0.02 and abs(sp['yaw'][1] + 1.571) < 0.02, sp['yaw'])
    chk('duel_channel_isolated', sp['enemies'] == 0 and sp['slots'] == 0 and not sp['bossBar'], [sp['enemies'], sp['slots']])
    chk('duel_mask_1344x756_loaded', sp['mask']['map'] == 'duel_arena' and sp['mask']['loaded'] and sp['mask']['shadeLoaded'] and sp['mask']['w'] == 1344 and sp['mask']['h'] == 756 and sp['mask']['navReady'], sp['mask'])
    chk('duel_mask_blocks_outside', sp['maskOut'][0]['walk'] == 0 and sp['maskOut'][1]['walk'] == 0 and sp['maskOut'][2]['walk'] == 1, sp['maskOut'])
    chk('duel_hud_visible', (not sp['hud']['hidden']) and sp['bodyDuelOn'] and '결투장 1호' in sp['hud']['title'] and '친선' in sp['hud']['title'], sp['hud'])
    chk('duel_hud_hides_mini_status', page.evaluate("(()=>{const a=getComputedStyle(document.getElementById('miniStatus')).display, b=getComputedStyle(document.getElementById('miniStatusComp')).display; return a==='none'&&b==='none';})()"))
    shot('duel_start')
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(2.5)")
    res = wait_phase(45)
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
    page.wait_for_timeout(400)
    shot('duel_result')
    rep['duelFriendly'] = {k: res.get(k) for k in ['phase', 'winnerId', 'loserId', 'hits', 'damage', 'result']}
    chk('duel_fight_real_stats', res['phase'] == 'result' and res['hits'] >= 3 and res['damage']['a'] > 0 and res['damage']['b'] > 0 and res['winnerId'] and res['loserId'], [res['hits'], res['damage']])
    r0 = res['result'] or {}
    chk('duel_safe_stop_30pct', (r0.get('hpL', 1e9) / max(1, r0.get('hpMaxL', 1))) <= 0.3001 and r0.get('reason') == 'safe', [r0.get('hpL'), r0.get('hpMaxL')])
    chk('duel_result_overlay_clean', res['resultEl']['open'] and res['resultEl']['emoji'] == 0 and ('승리' in res['resultEl']['text']) and ('안전 중단' in res['resultEl']['text']) and ('호적수' in res['resultEl']['text']) and ('인정' in res['resultEl']['text']), res['resultEl']['text'][:180])
    rel = page.evaluate("window.__JIU3D__.debugRelationSnapshot()")
    chk('relation_kinds_hoseoksu_injeong', rel and rel['hasNew'] == ['호적수', '인정'] and rel['kinds'] == 102, rel['hasNew'] if rel else None)
    wname, lname = r0.get('winnerName'), r0.get('loserName')
    pair = [r for r in (rel['rels'] if rel else []) if {r['a'], r['b']} == {wname, lname}]
    chk('duel_friendly_relation_injeong', any(r['scores'].get('인정', 0) >= 14 and r['scores'].get('호적수', 0) >= 6 for r in pair) and any('결투' in s for s in rel['story']), pair)
    page.wait_for_timeout(1300)
    bub = page.evaluate("window.__JIU3D__.debugLastBubbles()")
    chk('duel_win_lose_bubbles', any(b['key'] == 'win' for b in bub) and any(b['key'] == 'lose' for b in bub), [(b['who'], b['key'], b['text']) for b in bub[-4:]])
    page.click('#drBack')
    page.wait_for_timeout(3200)
    v2 = V()
    le = v2['duel']['lastExit'] or {}
    dxy = abs(le.get('pos', {}).get('x', 999) - before['x']) + abs(le.get('pos', {}).get('z', 999) - before['z'])
    chk('exit_returns_lastMap_lastX_lastZ', (not v2['duel']['active']) and v2['duel']['map'] == 'island' and le.get('map') == 'island' and dxy < 0.5 and v2['pos']['maskVal'] == 1, {'before': [before['x'], before['z']], 'lastExit': le, 'dxy': round(dxy, 2)})
    chk('exit_restores_party_and_mask', v2['duel']['partyUnitsN'] == 2 and not v2['duel']['bodyDuelOn'] and v2['duel']['hud']['hidden'] and v2['mask']['map'] == 'island' and v2['mask']['w'] == 2464 and v2['mask']['loaded'], [v2['duel']['partyUnitsN'], v2['mask']['map'], v2['mask']['w']])
    shot('island_after_duel')

    if MODE == 'wide':
        # wide: 굴곡 없이 핵심만 — 친선 결투 1회 + 시트/모달 화면
        page.evaluate("window.__JIU3D__.openSheet('party')")
        page.wait_for_timeout(350)
        shot('wide_sheet_party')
        page.evaluate("window.__JIU3D__.debugDuelPicker()")
        page.wait_for_timeout(300)
        shot('wide_duel_picker')
        page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.duelPickSet('b', '%s')" % other)
        page.evaluate("window.__JIU3D__.debugDuelGo()")
        wait_intro(4.0)
        page.wait_for_timeout(200)
        shot('wide_duel_start')
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(3.0)")
        wait_phase(45)
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
        page.wait_for_timeout(300)
        shot('wide_duel_result')
        chk('wide_duel_result_ok', V()['duel']['phase'] == 'result' and V()['duel']['resultEl']['emoji'] == 0, V()['duel']['phase'])
        page.evaluate("window.__JIU3D__.debugDuelExit()")
        page.wait_for_timeout(3000)
        vw = V()
        chk('wide_return_ok', vw['duel']['map'] == 'island' and vw['mask']['w'] == 2464 and vw['duel']['partyUnitsN'] == 2, [vw['duel']['map'], vw['mask']['w']])
        shot('wide_main')
    else:
        # ── 포기 → 즉시 복귀 ──
        page.evaluate("window.__JIU3D__.debugDuelStart('karina', '%s', 'friendly')" % other)
        page.wait_for_timeout(2300)
        chk('duel2_active', V()['duel']['active'] and V()['duel']['map'] == 'duel_arena')
        page.click('#dhForfeit')
        page.wait_for_timeout(3200)
        vf = V()
        chk('forfeit_immediate_return', (not vf['duel']['active']) and vf['duel']['map'] == 'island' and vf['duel']['phase'] == 'idle', vf['duel']['lastExit'])

        # ── 아이템 쟁탈 결투 ──
        page.evaluate("window.__JIU3D__.debugSetParty(['%s'])" % ids[0])
        page.wait_for_timeout(1000)
        cit = page.evaluate("window.__JIU3D__.debugDuelContestItem('%s')" % ids[0])
        va = V('v.appeal')
        chk('item_appeal_has_duel_btn', cit and cit['ok'] and va and va['hasDuel'] and not va['duelBtnHidden'] and va['duelLabel'] == '결투로 결정', va)
        shot('appeal_item_duel')
        page.click('#apDuel')
        page.wait_for_timeout(2500)
        vi = V()
        chk('item_contest_duel_started', vi['duel']['active'] and vi['duel']['kind'] == 'item' and vi['duel']['aId'] == 'karina' and vi['duel']['bId'] == cit['challenger'], [vi['duel']['kind'], vi['duel']['aId'], vi['duel']['bId']])
        shot('duel_item_start')
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(3.0)")
        resI = wait_phase(45)
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
        page.wait_for_timeout(400)
        shot('duel_item_result')
        rep['duelItem'] = {k: resI.get(k) for k in ['winnerId', 'loserId', 'hits', 'result']}
        chk('item_contest_finished', resI['phase'] == 'result' and resI['winnerId'] and resI['hits'] >= 3, resI['hits'])
        wid = resI['winnerId']
        eq = page.evaluate("(cid)=>window.__JIU3D__.debugEquipOf(cid)", wid)
        bag = page.evaluate("window.__JIU3D__.debugBagIds()")
        chk('item_contest_winner_gets_item', any(v.get('name') == cit['name'] for v in eq.values()) and cit['id'] not in bag and '획득' in (resI['result'] or {}).get('settleTxt', ''), {'wid': wid, 'settle': resI['result']['settleTxt']})
        relI = page.evaluate("window.__JIU3D__.debugRelationSnapshot()")
        wI, lI = resI['result']['winnerName'], resI['result']['loserName']
        pairI = [r for r in (relI['rels'] if relI else []) if {r['a'], r['b']} == {wI, lI}]
        chk('item_contest_relation_rival', any(r['scores'].get('호적수', 0) >= 14 and r['scores'].get('인정', 0) >= 8 for r in pairI), pairI)
        page.evaluate("window.__JIU3D__.debugDuelExit()")
        page.wait_for_timeout(3200)
        chk('session1_errors_0', V()['errN'] == 0 and V()['loopErrN'] == 0 and len(errs) == 0, {'errs': errs[:4], 'w': page.evaluate("(window.__errors||[]).slice(0,5)")})
        # 저장 상태를 새 브라우저 세션으로 넘겨 소프트웨어 GL 메모리 누적 방지 (v5.5.1 방식)
        st = ctx.storage_state()
        page.close(); ctx.close(); b.close(); b = p.chromium.launch(args=GL, headless=True)   # 새 브라우저 프로세스 — 소프트웨어 GL 메모리 해제

        ctx, page = boot_page(b, st)
        page.wait_for_timeout(800)
        rep['session2Boot'] = V('({pos:v.pos, party:v.duel.partyUnitsN, mask:v.mask})')
        page.evaluate("window.__JIU3D__.debugNoSpawn(true)")
        page.evaluate("window.__JIU3D__.debugSetParty(['%s'])" % ids[0])
        page.wait_for_timeout(1000)

        # ── 파티 자리 쟁탈 결투 (파티 가득 참) ──
        sc2 = page.evaluate("window.__JIU3D__.debugSlotContestAppeal('%s', '%s')" % (ids[1], ids[0]))
        vs = V('v.appeal')
        chk('slot_contest_appeal_has_duel', sc2 and vs and vs['kind'] == 'slot' and vs['yes'] == '결투로 결정' and vs['no'] == '다음에', vs)
        shot('appeal_slot_contest')
        page.click('#apYes')
        page.wait_for_timeout(2500)
        vsd = V()
        chk('slot_contest_duel_started', vsd['duel']['active'] and vsd['duel']['kind'] == 'slot' and {vsd['duel']['aId'], vsd['duel']['bId']} == {ids[0], ids[1]}, [vsd['duel']['aId'], vsd['duel']['bId']])
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(3.0)")
        resS = wait_phase(45)
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
        page.wait_for_timeout(400)
        shot('duel_slot_result')
        rep['duelSlot'] = {k: resS.get(k) for k in ['winnerId', 'loserId', 'hits', 'result']}
        chk('slot_contest_finished', resS['phase'] == 'result' and resS['winnerId'] and resS['hits'] >= 3, resS['hits'])
        pids = page.evaluate("window.__JIU3D__.debugPartyIds()")
        chk('slot_contest_winner_gets_slot', pids == [resS['winnerId']] and '편성 자리 획득' in (resS['result'] or {}).get('settleTxt', ''), {'party': pids, 'winner': resS['winnerId'], 'settle': resS['result']['settleTxt']})
        relS = page.evaluate("window.__JIU3D__.debugRelationSnapshot()")
        wS, lS = resS['result']['winnerName'], resS['result']['loserName']
        pairS = [r for r in (relS['rels'] if relS else []) if {r['a'], r['b']} == {wS, lS}]
        chk('slot_contest_relation_rival', any(r['scores'].get('호적수', 0) >= 14 and r['scores'].get('인정', 0) >= 8 for r in pairS), pairS)
        page.evaluate("window.__JIU3D__.debugAppealNo()")
        page.evaluate("window.__JIU3D__.debugDuelExit()")
        page.wait_for_timeout(3200)
        chk('slot_contest_party_rebuilt', V()['duel']['partyUnitsN'] == 2, V()['duel']['partyUnitsN'])

        # ── 빈 자리 2명 이상 경쟁 어필 [결투로 결정] → 포기 시 B 승 ──
        page.evaluate("window.__JIU3D__.debugSetParty([])")
        page.wait_for_timeout(800)
        app = page.evaluate("window.__JIU3D__.debugPartyAppeal('%s')" % ids[2])
        vop = V('v.appeal')
        chk('open_slot_appeal_duel_btn', vop and vop['hasDuel'] and not vop['duelBtnHidden'] and vop['yes'] == '파티 합류', vop)
        shot('appeal_open_slot_duel')
        page.click('#apDuel')
        page.wait_for_timeout(2500)
        vod = V()
        chk('open_slot_contest_started', vod['duel']['active'] and vod['duel']['kind'] == 'slot' and len(vod['duel']['units']) == 2, [vod['duel']['aId'], vod['duel']['bId'], vod['duel']['phase']])
        page.evaluate("window.__JIU3D__.debugDuelForfeit()")
        page.wait_for_timeout(3200)
        vof = V()
        pf = page.evaluate("window.__JIU3D__.debugPartyIds()")
        chk('open_slot_forfeit_B_wins_slot', (not vof['duel']['active']) and vof['duel']['map'] == 'island' and pf == [vod['duel']['bId']], {'party': pf, 'bId': vod['duel']['bId'], 'lastExit': vof['duel']['lastExit']})

        chk('session2_errors_0', V()['errN'] == 0 and V()['loopErrN'] == 0 and len(errs) == 0, {'errs': errs[:4], 'w': page.evaluate("(window.__errors||[]).slice(0,5)")})
        st2 = ctx.storage_state()
        page.close(); ctx.close(); b.close(); b = p.chromium.launch(args=GL, headless=True)
        ctx, page = boot_page(b, st2)
        page.wait_for_timeout(600)
        page.evaluate("window.__JIU3D__.debugNoSpawn(true)")

        # ── ② 잿빛 지하묘지 v3 마스크 ──
        page.evaluate("window.__JIU3D__.debugSwitchMap('catacomb')")
        page.wait_for_timeout(3200)
        vc = V()
        chk('catacomb_v3_mask_loaded', vc['mask']['map'] == 'catacomb' and vc['mask']['loaded'] and vc['mask']['shadeLoaded'] and vc['mask']['w'] == 2464 and vc['mask']['navReady'], vc['mask'])
        sc = page.evaluate("""() => { const A = window.__JIU3D__; let hi = 0, hiWalk = 0, blocked = 0, wTot = 0;
          for (let y = 10; y < 1380; y += 6) for (let x = 10; x < 2455; x += 6) { const m = A.maskAtUV(x / 2464, y / 1386); if (m.shade >= 0.75) { hi++; if (m.walk === 1) hiWalk++; } if (m.walk === 0) blocked++; wTot++; }
          return { hi, hiWalk, pctHiWalk: +(hiWalk / Math.max(1, hi) * 100).toFixed(2), blockedPct: +(blocked / wTot * 100).toFixed(2) }; }""")
        chk('catacomb_v3_xray_pillar_close', sc['hi'] > 1000 and 90 <= sc['pctHiWalk'] <= 98, sc)
        msp = page.evaluate("window.__JIU3D__.maskAtUV(0.42, 0.30)")
        mpt = page.evaluate("window.__JIU3D__.maskAtUV(0.5030, 0.1614)")
        m2 = page.evaluate("window.__JIU3D__.maskAtUV(0.50, 0.50)")
        chk('catacomb_v3_spawns_portal_walkable', msp['walk'] == 1 and mpt['walk'] == 1 and m2['walk'] == 1 and vc['pos']['zone'] == 'catacomb1' and vc['pos']['maskVal'] == 1, [vc['pos']['zone'], msp, mpt])
        shot('catacomb_v3')
        page.evaluate("window.__JIU3D__.debugSaveAndPos()")
        bC = V('v.pos')
        page.evaluate("window.__JIU3D__.debugDuelStart('karina', '%s', 'friendly')" % ids[1])
        page.wait_for_timeout(2400)
        chk('duel_from_catacomb', V()['duel']['active'] and V()['duel']['map'] == 'duel_arena' and V()['mask']['w'] == 1344)
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(3.0)")
        resC = wait_phase(45)
        page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
        chk('duel_from_catacomb_finished', resC['phase'] == 'result', resC['hits'])
        page.evaluate("window.__JIU3D__.debugDuelExit()")
        page.wait_for_timeout(3500)
        vrc = V()
        leC = vrc['duel']['lastExit'] or {}
        dC = abs(leC.get('pos', {}).get('x', 999) - bC['x']) + abs(leC.get('pos', {}).get('z', 999) - bC['z'])
        chk('return_catacomb_same_spot', vrc['duel']['map'] == 'catacomb' and vrc['mask']['map'] == 'catacomb' and vrc['mask']['w'] == 2464 and vrc['mask']['loaded'] and dC < 0.5, {'before': [bC['x'], bC['z']], 'lastExit': leC, 'dC': round(dC, 2)})
        shot('catacomb_after_duel')

    vf0 = V()
    chk('no_undefined_duel_ui', ('undefined' not in ((vf0['duel']['resultEl']['text'] or ''))) and ('undefined' not in json.dumps(vf0['duel']['hud'], ensure_ascii=False)))
    chk('error_count_0', vf0['errN'] == 0 and vf0['loopErrN'] == 0 and len(errs) == 0, {'windowErrors': page.evaluate("(window.__errors||[]).slice(0,8)"), 'errs': errs[:6]})
    chk('emoji_0', vf0['emojiBody'] == 0, vf0['emojiBody'])
    rep['final'] = {'errN': vf0['errN'], 'loopErrN': vf0['loopErrN'], 'pageErrN': len(errs), 'emoji': vf0['emojiBody'], 'totalSec': round(time.time() - t0, 1)}
    rep['pass'] = all(rep['checks'].values())
    rep['passN'] = f"{sum(1 for x in rep['checks'].values() if x)}/{len(rep['checks'])}"
    out_json = f'{OUT}/v552_verify_{MODE}.json'
    json.dump(rep, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('RESULT', MODE, rep['passN'], 'pass=', rep['pass'], 'errs', len(errs), 'totalSec', rep['final']['totalSec'])
    b.close()
sys.exit(0 if rep.get('pass') else 1)
