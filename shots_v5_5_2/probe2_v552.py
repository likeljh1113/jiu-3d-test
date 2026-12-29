#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.2 프로브 2 — ② catacomb v3 마스크 · 아이템/자리 쟁탈 결투 · ① in-game X-ray"""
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
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:420]) if detail is not None else ''))


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v552probe2')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    page.wait_for_timeout(1500)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(300)

    def V(expr='v'):
        return page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v552(); return (" + expr + "); })()")

    ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(4)")
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", ids[:1])
    page.wait_for_timeout(1200)
    print('companions', ids)

    # ── ② catacomb v3 mask ──
    page.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    page.evaluate("window.__JIU3D__.debugSwitchMap('catacomb')")
    page.wait_for_timeout(3200)
    vc = V()
    chk('catacomb_mask_v3_loaded', vc['mask']['map'] == 'catacomb' and vc['mask']['loaded'] and vc['mask']['shadeLoaded'] and vc['mask']['w'] == 2464 and vc['mask']['navReady'], vc['mask'])
    # 기둥/화로 X-ray & 통행 (catacomb meta landmarks) — 폴백: 대표 좌표 샘플 스캔
    sc = page.evaluate("""() => { const A = window.__JIU3D__; const out = []; let hi = 0, hiWalk = 0, blocked = 0, wTot = 0;
      for (let y = 10; y < 1380; y += 6) for (let x = 10; x < 2455; x += 6) { const m = A.maskAtUV(x / 2464, y / 1386); if (m.shade >= 0.75) { hi++; if (m.walk === 1) hiWalk++; } if (m.walk === 0) blocked++; wTot++; }
      return { hi, hiWalk, pctHiWalk: +(hiWalk / Math.max(1, hi) * 100).toFixed(2), blockedPct: +(blocked / wTot * 100).toFixed(2) }; }""")
    chk('catacomb_v3_xray_walkable_ratio', sc['hi'] > 1000 and 88 <= sc['pctHiWalk'] <= 98, sc)
    print('catacomb pos', json.dumps(vc['pos'], ensure_ascii=False))
    page.screenshot(path=f'{RAW}/catacomb_v3.png')
    # ②-1 예배당 입구 스폰 walkable
    p1 = page.evaluate("(()=>{const A=window.__JIU3D__; return A.maskNearestSample(A.v552().pos.x, A.v552().pos.z);})()")
    chk('catacomb_spawn_walkable', p1['blocked'] is False and p1['maskVal'] == 1, p1)
    # catacomb portal pad walkable (u 0.5030, v 0.1614)
    mp = page.evaluate("window.__JIU3D__.maskAtUV(0.5030, 0.1614)")
    chk('catacomb_portal_walkable', mp['walk'] == 1, mp)

    # ── catacomb 에서 결투 진입 → 복귀 (catacomb lastMap/lastX/lastZ) ──
    beforeC = V('({pos:v.pos, map:A.state.map})') if False else V('v.pos')
    page.evaluate("window.__JIU3D__.debugSaveAndPos()")
    rC = page.evaluate("window.__JIU3D__.debugDuelStart('karina', '%s', 'friendly')" % ids[1])
    page.wait_for_timeout(2600)
    vd = V()
    chk('duel_from_catacomb', vd['duel']['active'] and vd['duel']['map'] == 'duel_arena' and len(vd['duel']['units']) == 2, [vd['duel']['phase'], vd['mask']['w']])
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(3.0)")
    t0 = time.time()
    while time.time() - t0 < 40:
        vv = V()
        if vv['duel']['phase'] == 'result': break
        page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
    page.evaluate("window.__JIU3D__.debugDuelExit()")
    page.wait_for_timeout(3500)
    vr = V()
    print('return from catacomb duel:', json.dumps(vr['duel']['lastExit'], ensure_ascii=False), 'before', json.dumps(beforeC, ensure_ascii=False))
    chk('return_catacomb_lastpos', vr['duel']['map'] == 'catacomb' and vr['mask']['map'] == 'catacomb' and vr['mask']['w'] == 2464 and vr['mask']['loaded'] and
        abs(vr['duel']['lastExit']['pos']['x'] - beforeC['x']) < 0.4 and abs(vr['duel']['lastExit']['pos']['z'] - beforeC['z']) < 0.4, vr['duel']['lastExit'])
    page.screenshot(path=f'{RAW}/catacomb_after_duel.png')

    # ── ① island in-game: 대교 난간/광장 돌난간 X-ray 실측 (그 자리에 세우고 occlK·xray) ──
    page.evaluate("window.__JIU3D__.debugSwitchMap('island')")
    page.wait_for_timeout(3200)
    # 대교 앞 난간 face (quarter 1150, 812) -> uv
    page.evaluate("window.__JIU3D__.v53TeleportUV(0.4667, 0.5859)")
    page.wait_for_timeout(900)
    vx = page.evaluate("""() => { const A = window.__JIU3D__; const v = A.v552(); const u = A.v552().duel; const pu = (A.state && A.state.island && typeof karinaUnit === 'undefined') ? null : null;
      return { pos: v.pos, occl: v.duel.units, mask: A.maskNearestSample(v.pos.x, v.pos.z) }; }""")
    print('island bridge rail in-game:', json.dumps(vx, ensure_ascii=False)[:500])
    page.screenshot(path=f'{RAW}/island_bridge_rail_xray.png')
    # 편성 시트의 미니 상태창 화면
    page.wait_for_timeout(300)
    page.screenshot(path=f'{RAW}/island_mini_frameless.png')

    # ── ② item contest duel ──
    page.evaluate("window.__JIU3D__.debugSetParty(['%s'])" % ids[0])
    page.wait_for_timeout(1000)
    cit = page.evaluate("window.__JIU3D__.debugDuelContestItem('%s')" % ids[0])
    print('item appeal:', json.dumps(cit, ensure_ascii=False))
    va = V('v.appeal')
    chk('item_appeal_has_duel_btn', va and va['hasDuel'] and not va['duelBtnHidden'] and va['duelLabel'] == '결투로 결정', va)
    page.screenshot(path=f'{RAW}/appeal_item_duel.png')
    before_rel = page.evaluate("window.__JIU3D__.debugRelationSnapshot()")
    page.click('#apDuel')
    page.wait_for_timeout(2600)
    vi = V()
    chk('item_contest_duel_started', vi['duel']['active'] and vi['duel']['kind'] == 'item' and vi['duel']['aId'] == 'karina' and vi['duel']['bId'] == cit['challenger'] and len(vi['duel']['units']) == 2, [vi['duel']['kind'], vi['duel']['phase']])
    page.screenshot(path=f'{RAW}/duel_item_start.png')
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(3.0)")
    t0 = time.time(); resI = None
    while time.time() - t0 < 45:
        vv = V()
        if vv['duel']['phase'] == 'result': resI = vv['duel']; break
        page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
    page.wait_for_timeout(300)
    page.screenshot(path=f'{RAW}/duel_item_result.png')
    print('item contest result:', json.dumps({k: resI[k] for k in ['winnerId', 'loserId', 'hits', 'result']} if resI else None, ensure_ascii=False)[:600])
    chk('item_contest_finished', resI is not None and resI['phase'] == 'result' and resI['winnerId'], resI['winnerId'] if resI else None)
    if resI:
        wid = resI['winnerId']
        eq = page.evaluate("(cid)=>window.__JIU3D__.debugEquipOf(cid)", wid)
        bag = page.evaluate("window.__JIU3D__.debugBagIds()")
        print('winner equip:', wid, json.dumps(eq, ensure_ascii=False), 'bag has item:', cit['id'] in bag)
        chk('item_contest_winner_gets_item', any(v.get('name') == cit['name'] for v in eq.values()) and cit['id'] not in bag, {'wid': wid, 'eq': eq})
        chk('item_contest_settle_txt', '획득' in resI['result']['settleTxt'], resI['result']['settleTxt'])
        relI = page.evaluate("window.__JIU3D__.debugRelationSnapshot()")
        pair = [r for r in (relI['rels'] if relI else []) if set([r['a'], r['b']]) == set([resI['result']['winnerName'], resI['result']['loserName']])]
        chk('item_contest_relation_rival', any(r['scores'].get('호적수', 0) >= 14 and r['scores'].get('인정', 0) >= 8 for r in pair), pair)
        bubI = page.evaluate("window.__JIU3D__.debugLastBubbles()")
        chk('item_contest_bubbles', any(b['key'] == 'win' for b in bubI) and any(b['key'] == 'lose' for b in bubI), [b['key'] for b in bubI])
    page.evaluate("window.__JIU3D__.debugDuelExit()")
    page.wait_for_timeout(3200)

    # ── ② slot contest duel (파티 가득 찬 상태) ──
    page.evaluate("window.__JIU3D__.debugSetParty(['%s'])" % ids[0])
    page.wait_for_timeout(1000)
    sc2 = page.evaluate("window.__JIU3D__.debugSlotContestAppeal('%s', '%s')" % (ids[1], ids[0]))
    print('slot contest appeal:', sc2)
    vs = V('v.appeal')
    chk('slot_contest_appeal_btn', vs and vs['kind'] == 'slot' and vs['yes'] == '결투로 결정', vs)
    page.screenshot(path=f'{RAW}/appeal_slot_contest.png')
    page.click('#apYes')
    page.wait_for_timeout(2600)
    vsd = V()
    chk('slot_contest_duel_started', vsd['duel']['active'] and vsd['duel']['kind'] == 'slot' and {vsd['duel']['aId'], vsd['duel']['bId']} == {ids[0], ids[1]}, [vsd['duel']['aId'], vsd['duel']['bId'], vsd['duel']['phase']])
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(3.0)")
    t0 = time.time(); resS = None
    while time.time() - t0 < 45:
        vv = V()
        if vv['duel']['phase'] == 'result': resS = vv['duel']; break
        page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
    page.wait_for_timeout(300)
    page.screenshot(path=f'{RAW}/duel_slot_result.png')
    print('slot contest result:', json.dumps({k: resS[k] for k in ['winnerId', 'loserId', 'hits', 'result']} if resS else None, ensure_ascii=False)[:600])
    chk('slot_contest_finished', resS is not None and resS['phase'] == 'result' and resS['winnerId'], resS['winnerId'] if resS else None)
    if resS:
        pid = page.evaluate("window.__JIU3D__.debugPartyIds()")
        print('party after slot contest:', pid, 'winner', resS['winnerId'])
        chk('slot_contest_winner_in_party', pid == [resS['winnerId']], {'party': pid, 'winner': resS['winnerId']})
    page.evaluate("window.__JIU3D__.debugAppealNo()")
    page.evaluate("window.__JIU3D__.debugDuelExit()")
    page.wait_for_timeout(3200)
    vfin = V()
    chk('slot_contest_party_rebuilt', vfin['duel']['partyUnitsN'] == 2, vfin['duel']['partyUnitsN'])

    # ── open-slot party appeal with 2+ candidates: [결투로 결정] 노출 ──
    page.evaluate("window.__JIU3D__.debugSetParty([])")
    page.wait_for_timeout(800)
    app = page.evaluate("window.__JIU3D__.debugPartyAppeal('%s')" % ids[2])
    vop = V('v.appeal')
    chk('open_slot_appeal_duel_btn', vop and vop['hasDuel'] and not vop['duelBtnHidden'], vop)
    page.screenshot(path=f'{RAW}/appeal_open_slot_duel.png')
    page.click('#apDuel')
    page.wait_for_timeout(2600)
    vod = V()
    chk('open_slot_contest_started', vod['duel']['active'] and vod['duel']['kind'] == 'slot' and len(vod['duel']['units']) == 2, [vod['duel']['aId'], vod['duel']['bId'], vod['duel']['phase']])
    page.evaluate("window.__JIU3D__.debugDuelForfeit()")
    page.wait_for_timeout(3000)
    vof = V()
    chk('open_slot_contest_forfeit_settled', (not vof['duel']['active']) and vof['duel']['map'] == 'island', vof['duel']['lastExit'])
    pf = page.evaluate("window.__JIU3D__.debugPartyIds()")
    print('party after open-slot forfeit (B wins):', pf)

    chk('err0', (V()['errN'] == 0) and (V()['loopErrN'] == 0) and len(errs) == 0, {'windowErrors': page.evaluate("(window.__errors||[]).slice(0,8)"), 'errs': errs[:6]})
    print('emojiBody', V()['emojiBody'])
    json.dump(rep, open(f'{OUT}/probe2_v552.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    b.close()
print('DONE')
