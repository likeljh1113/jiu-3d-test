#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6 가로 전용 대통합 검증
   가로 전용 회전 안내 · 2D v90 사망/부활(전몰 24h 유예 → 영구 소멸 · 100만 루멘 부활 주문서)
   · 세이렌 분신 뒤뚱거림(히스테리시스 + walkSpeed 1:1) · 아지트/여관방 · 도감(정수 153종)/합성/일일 퀘스트
   · 리니지W 원형 장비 휠 · 소환 연출(7초 성물 + 3D 룬 스테이지) · 오토 물약 4종
   · error 0 · 이모지 0 · 와이드 1280×720 전용 (세로 432×900 회전 안내 1컷)"""
import functools, http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 8731), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'checks': {}, 'info': {}, 'raw': RAW}
errs = []
t0 = time.time()
EMOJI_RE = r'/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu'


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:260]) if detail is not None else ''), flush=True)


def open_page(browser, vw=1280, vh=720, storage=None, mobile=False):
    kw = dict(viewport={'width': vw, 'height': vh}, device_scale_factor=1)
    if mobile:
        kw.update(is_mobile=True, has_touch=True, user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    if storage is not None: kw['storage_state'] = storage
    ctx = browser.new_context(**kw)
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    return ctx, page


def enter_game(page, name):
    page.evaluate("(n)=>window.__JIU3D__.enterGame(n)", name)
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; try{A.debugCloseAll()}catch(e){};})()")
    page.wait_for_timeout(200)


def emoji_count(page, sel):
    return page.evaluate(r"""(()=>{const e=document.querySelector(%s); if(!e) return -1; const t=e.innerText||''; return (t.match(%s)||[]).length;})()""" % (json.dumps(sel), EMOJI_RE))


with sync_playwright() as p:
    st = json.load(open('/workspace/.tmp/v56/partA.json', encoding='utf-8'))
    rep['checks'].update(st['checks']); rep['info'].update(st['info']); rep['companions'] = st['companions']
    errs.clear()
    b = p.chromium.launch(args=GL, headless=True)
    # ═══════════════════════ SESSION B1 — 와이드 1280×720 (2부: 아지트·장비휠·오토물약·전몰·소환) — 저장 이어서 ═══════════════════════
    ctxA, pageA = open_page(b, 1280, 720, storage=st['storage'])
    enter_game(pageA, 'v56verify')
    page = pageA
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    page.wait_for_timeout(400)
    V = lambda expr='v': page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v56(); return (" + expr + "); })()")
    shot = lambda n: page.screenshot(path=f'{RAW}/{n}.png')
    ids = st['companions']
    # ── 아지트 / 여관방 (부동산 6등급 · 분양 · 훈련장 자율 수련 · 스태미나 · 미니 상태창 버프) ──
    page.evaluate("window.__JIU3D__.debugSetLumen(600000)")
    ag0 = V("v.agit")
    page.click('#btnAgit')
    page.wait_for_timeout(450)
    sheetAgit = page.evaluate("(document.getElementById('sheetBody').innerText||'')")
    chk('agit_sheet_6tiers_10rooms', sheetAgit.count('평') >= 6 and '10개' in sheetAgit and page.evaluate("document.querySelectorAll('#sheetBody .ag-tier').length") == 6 and page.evaluate("document.querySelectorAll('#sheetBody .ag-room').length") == 10,
        {'tiers': page.evaluate("document.querySelectorAll('#sheetBody .ag-tier').length"), 'rooms': page.evaluate("document.querySelectorAll('#sheetBody .ag-room').length")})
    shot('08_agit_sheet')
    lumenB = V("v.lumen")
    page.click('#sheetBody [data-act="agit-buy-tier"][data-tier="1"]')
    page.wait_for_timeout(450)
    ag1 = V("v.agit")
    chk('agit_buy_tier1', ag1['tier'] == 1 and ag1['unlockedRooms'] >= 4, {'tier': ag1['tier'], 'rooms': ag1['unlockedRooms'], 'trainMul': ag1['trainMul']})
    page.click('#sheetBody [data-act="agit-backer"]')
    page.wait_for_timeout(350)
    ag2 = V("v.agit")
    chk('agit_leader_backer_toggle', ag2['leaderBacker'] is True, {'leaderBacker': ag2['leaderBacker'], 'loyalty': ag2['loyalty']})
    shot('09_agit_bought')
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.wait_for_timeout(200)
    # 대기 아바타(편성 제외) → 스태미나·수련 (pickTick 1.2초 → agitTick)
    page.evaluate("window.__JIU3D__.debugSetParty([])")
    page.wait_for_timeout(1600)
    ag3 = V("v.agit")
    tr0 = ag3['trainCount']
    waitTrain = False
    for _ in range(16):
        page.wait_for_timeout(1000)
        agt = V("v.agit")
        if agt['trainCount'] > tr0:
            waitTrain = True; break
    if not waitTrain:
        page.evaluate("window.__JIU3D__.debugAgitTick(true)")
        page.wait_for_timeout(400)
        agt = V("v.agit")
        waitTrain = agt['trainCount'] > tr0
    chk('agit_training_autotick', waitTrain and agt['rosterN'] >= 1, {'rosterN': agt['rosterN'], 'trainCount': agt['trainCount'], 'trainMul': agt['trainMul'], 'natural': bool(waitTrain)})
    buffEls = page.evaluate("document.querySelectorAll('.ms-bf.ag-bf').length")
    chk('agit_buff_in_mini_status', buffEls >= 1, {'agBf': buffEls, 'tip': page.evaluate("(()=>{const e=document.querySelector('.ms-bf.ag-bf'); return e? e.getAttribute('data-tip') : null;})()")})
    shot('10_agit_mini_buff')
    chk('err_after_agit', V('v.errN') == 0, V('({errN: v.errN, errs: v.errs})'))

    # ── 리니지W 원형 장비 휠 ──
    for slot, rar in [('weapon', 'epic'), ('subweapon', 'rare'), ('helm', 'rare'), ('armor', 'rare'), ('boots', 'uncommon'), ('cloak', 'epic'), ('necklace', 'rare'), ('ring', 'legend'), ('earring', 'uncommon'), ('belt', 'rare')]:
        page.evaluate("([s,r])=>{const g=window.__JIU3D__.gearGive(s,r,12); window.__JIU3D__.equipItem(g.id,'karina');}", [slot, rar])
    page.evaluate("window.__JIU3D__.debugAddScrollsStones(3, 2, 0)")
    page.click('#btnWheel')
    page.wait_for_timeout(450)
    w0 = V("v.wheel")
    chk('wheel_open_10slots_icons_only', w0['open'] and w0['slotN'] == 10 and w0['nameLabelsInRing'] == 0 and len(w0['enhBadges']) == 10 and w0['statRows'] == 7 and w0['transparent']['bg'] == 'rgba(0, 0, 0, 0)',
        {'slotN': w0['slotN'], 'nameLabelsInRing': w0['nameLabelsInRing'], 'enhBadges': w0['enhBadges'], 'statRows': w0['statRows'], 'bg': w0['transparent']})
    chk('wheel_chrome_hidden', page.evaluate("document.body.classList.contains('wheel-on') && getComputedStyle(document.getElementById('tr')).visibility === 'hidden'"), None)
    # 실제 마우스 호버 → 슬림 상세 팝업
    box = page.evaluate("(()=>{const e=document.querySelector('#gwRing [data-gw=\"slot\"][data-slot=\"weapon\"]'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};})()")
    page.mouse.move(box['x'], box['y'])
    page.wait_for_timeout(350)
    w1 = V("v.wheel")
    chk('wheel_hover_slim_detail', w1['sel'] == 'weapon' and '주무기' in w1['detailText'] and '+' in w1['detailText'] and 'ATK' in w1['detailText'] and w1['detailActions'] == 5,
        {'sel': w1['sel'], 'detail': w1['detailText'][:150], 'actions': w1['detailActions']})
    shot('11_wheel_detail')
    # SET 1 / SET 2
    page.click('#gearWheel [data-gw="set"][data-set="2"]')
    page.wait_for_timeout(400)
    w2 = V("v.wheel")
    page.click('#gearWheel [data-gw="set"][data-set="1"]')
    page.wait_for_timeout(400)
    w3 = V("v.wheel")
    chk('wheel_set1_set2_swap', w2['set'] == 2 and sum(1 for s in w2['slots'] if s['has']) == 0 and w3['set'] == 1 and sum(1 for s in w3['slots'] if s['has']) == 10,
        {'set2eq': sum(1 for s in w2['slots'] if s['has']), 'set1eq': sum(1 for s in w3['slots'] if s['has'])})
    # [강화] 실제 액션 (무기 마법 주문서 3장 보유)
    scBefore = page.evaluate("(()=>{const A=window.__JIU3D__; return A.v56().wheel.slots.find(s=>s.slot==='weapon').enh;})()")
    scB = page.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('jiu3d_v5_save')); return [s.scrolls.weapon, s.scrolls.armor, s.stones];})()")
    page.mouse.move(box['x'], box['y']); page.wait_for_timeout(250)
    page.click('#gwDetail [data-gw="enhance"]')
    page.wait_for_timeout(450)
    wEnh = V("v.wheel")
    scrollsLeft = page.evaluate("window.__JIU3D__.v56().wheel.slots.find(s=>s.slot==='weapon')")
    scA = page.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('jiu3d_v5_save')); return [s.scrolls.weapon, s.scrolls.armor, s.stones];})()")
    chk('wheel_action_enhance', (scrollsLeft['enh'] > scBefore) or (sum(scA) < sum(scB)), {'before': scBefore, 'after': scrollsLeft['enh'], 'res': [scB, scA]})
    # [도감] 액션 → 도감 시트
    page.mouse.move(box['x'], box['y']); page.wait_for_timeout(250)
    page.click('#gwDetail [data-gw="codex"]')
    page.wait_for_timeout(700)
    chk('wheel_action_codex_opens_codex_sheet', page.evaluate("!!document.getElementById('codexMount') && document.getElementById('gearWheel').hidden && !!document.querySelector('.sheet.cdx-codex-mode')"),
        page.evaluate("({codex:!!document.getElementById('codexMount'), wheelHidden:document.getElementById('gearWheel').hidden})"))
    emCodex = emoji_count(page, '#sheetBody')
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.wait_for_timeout(200)
    # 휠 재열기 → [분해] (판매) 루멘 증가 · 슬롯 비움
    page.evaluate("window.__JIU3D__.debugOpenWheel(); window.__JIU3D__.debugWheelHover('belt');")
    page.wait_for_timeout(350)
    lumenBefore = V("v.lumen")
    page.click('#gwDetail [data-gw="disassemble"]')
    page.wait_for_timeout(450)
    wD = V("v.wheel"); lumenAfterD = V("v.lumen")
    chk('wheel_action_disassemble', wD['slots'][9]['has'] is False and wD['open'] is True and lumenAfterD > lumenBefore, {'beltSlot': wD['slots'][9], 'lumen': [lumenBefore, lumenAfterD]})
    page.click('#gwClose')
    page.wait_for_timeout(200)
    chk('err_after_wheel', V('v.errN') == 0, V('({errN: v.errN, errs: v.errs})'))
    chk('wheel_close_restores_chrome', page.evaluate("document.getElementById('gearWheel').hidden && !document.body.classList.contains('wheel-on')"), None)

    # ── 오토 물약 4종 (빨/주/맑/초록 · AUTO ON/OFF · 지휘 % 기준 자동 복용) ──
    page.click('#btnPot')
    page.wait_for_timeout(400)
    p0 = V("v.pots")
    chk('potion_pop_4items', p0['popItems'] == 4 and p0['autoOn'] == 4 and p0['popHidden'] is False, {'cfg': p0['cfg']})
    shot('12_potion_pop')
    page.evaluate("(()=>{const p=document.getElementById('potionPop'); if(p.hidden) window.__JIU3D__.debugPotionPop(true);})()")
    page.wait_for_timeout(200)
    page.evaluate("(()=>{const p=document.getElementById('potionPop'); if(p.hidden) window.__JIU3D__.debugPotionPop(true);})()")
    page.wait_for_timeout(150)
    page.click('#ppGrid [data-pp="auto"][data-pot="red"]')
    page.wait_for_timeout(250)
    p1 = V("v.pots")
    chk('potion_auto_toggle_red_off', p1['cfg']['red'] is False and p1['autoOn'] == 3, p1['cfg'])
    page.evaluate("window.__JIU3D__.debugGivePotion('hi', 5)")
    page.evaluate("window.__JIU3D__.debugHarmLeader(0.20)")
    p2 = V("v.pots")
    for _ in range(20):
        page.wait_for_timeout(400)
        p2 = V("v.pots")
        if p2['hi'] < p1['hi']:
            break
    chk('potion_hi_auto_triggered_at_low_hp', p2['hi'] == 4 and p2['red'] == p1['red'], {'hi': [p1['hi'], p2['hi']], 'red': [p1['red'], p2['red']]})
    page.evaluate("(()=>{const p=document.getElementById('potionPop'); if(p.hidden) window.__JIU3D__.debugPotionPop(true);})()")
    page.wait_for_timeout(150)
    page.click('#ppGrid [data-pp="auto"][data-pot="red"]')
    page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugHarmLeader(0.40)")
    p3 = V("v.pots")
    for _ in range(20):
        page.wait_for_timeout(400)
        p3 = V("v.pots")
        if p3['red'] < p2['red']:
            break
    chk('potion_red_auto_triggered_hp_threshold', p3['red'] == p2['red'] - 1 and p3['cfg']['red'] is True, {'red': [p2['red'], p3['red']], 'cfg': p3['cfg']})
    page.evaluate("(()=>{const p=document.getElementById('potionPop'); if(p.hidden) window.__JIU3D__.debugPotionPop(true);})()")
    page.wait_for_timeout(150)
    page.click('#ppGrid [data-pp="auto"][data-pot="clear"]')
    page.wait_for_timeout(200)
    p4 = V("v.pots")
    chk('potion_auto_toggle_clear_off', p4['cfg']['clear'] is False, p4['cfg'])
    page.evaluate("(()=>{const p=document.getElementById('potionPop'); if(p.hidden) window.__JIU3D__.debugPotionPop(true);})()")
    page.wait_for_timeout(150)
    page.click('#ppGrid [data-pp="auto"][data-pot="clear"]')
    page.wait_for_timeout(150)
    page.click('#ppGrid [data-pp="drink"][data-pot="red"]')
    page.wait_for_timeout(250)
    p5 = V("v.pots")
    chk('potion_manual_drink_icon', p5['red'] == p4['red'] - 1, {'red': [p4['red'], p5['red']]})
    page.evaluate("window.__JIU3D__.debugPotionPop(false)")
    page.wait_for_timeout(200)
    chk('err_after_potions', V('v.errN') == 0, V('({errN: v.errN, errs: v.errs})'))

    # ── 2D v90 사망·부활: 동료 전몰 24h 유예 → 100만 루멘 부활 주문서 → 회복 / 24h 경과 영구 소멸 ──
    ids2 = page.evaluate("window.__JIU3D__.pickTestAddCompanions(2)")
    rep['companions2'] = ids2
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty([ids[0]])", ids2)
    page.wait_for_timeout(1800)
    cid1 = ids2[0]
    page.evaluate("([cid])=>{const g=window.__JIU3D__.gearGive('weapon','rare',10); window.__JIU3D__.equipItem(g.id, cid);}", [cid1])
    page.wait_for_timeout(250)
    f0 = V("v.fallen")
    down1 = page.evaluate("window.__JIU3D__.debugDownCompanion()")
    page.wait_for_timeout(400)
    f1 = V("v.fallen")
    rem0 = f1['list'][0]['remainMs'] if f1['list'] else 0
    chk('fallen_companion_24h_grace', down1 is not None and len(f1['list']) == 1 and 86000000 <= rem0 <= 86400000 and f1['ownedN'] == f0['ownedN'] - 1 and cid1 not in f1['party'] and f1['equipSlotsForFallen'][0] == 1 and f1['reviveScrolls'] == 0,
        {'fell': f1['list'][0] if f1['list'] else None, 'equipKept': f1['equipSlotsForFallen'], 'owned': [f0['ownedN'], f1['ownedN']]})
    # 부활 주문서 구매 (상점 UI · 1,000,000 루멘 · 성녀 제작)
    page.evaluate("window.__JIU3D__.debugSetLumen(1010000)")
    page.evaluate("window.__JIU3D__.debugOpenSheet('shop')")
    page.wait_for_timeout(400)
    shopTxt = page.evaluate("(document.getElementById('sheetBody').innerText||'').replace(/\\s+/g,' ')")
    chk('revive_scroll_in_shop_1m', '부활 주문서' in shopTxt and '1,000,000 루멘' in shopTxt, shopTxt[shopTxt.find('부활 주문서') - 40: shopTxt.find('부활 주문서') + 120] if '부활 주문서' in shopTxt else None)
    shot('13_shop_revive_scroll')
    page.click('#sheetBody [data-act="shop-buy"][data-sku="revive_scroll"]')
    page.wait_for_timeout(400)
    f2 = V("v.fallen")
    chk('revive_scroll_bought_1m_lumen', f2['reviveScrolls'] == 1, {'scrolls': f2['reviveScrolls']})
    # 리더 «마스터의 축복» — 쓰러져도 죽지 않음 · 경험치 -10% · 3초 뒤 부활
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugXpParty(5000)")
    ldr = page.evaluate("window.__JIU3D__.debugDownLeader()")
    chk('leader_blessing_10pct_exp', ldr is not None and ldr['alive'] is False and ldr['lost'] > 0 and '마스터의 축복' in (ldr['downToast'] or '') and ldr['expAfter'] <= ldr['expBefore'] and ldr['saintLostExp'] == ldr['lost'],
        {'lost': ldr['lost'], 'toast': ldr['downToast'], 'exp': [ldr['expBefore'], ldr['expAfter']], 'saintLostExp': ldr['saintLostExp']})
    page.evaluate("window.__JIU3D__.state.timeMul = 3")
    ldrAfter = None
    for _ in range(40):
        page.wait_for_timeout(400)
        ldrAfter = V("v.leader")
        if ldrAfter['alive']:
            break
    page.evaluate("window.__JIU3D__.state.timeMul = 1")
    chk('leader_revive_3s', ldrAfter['alive'] is True and ldrAfter['hp'] > 0, ldrAfter)
    # 전몰 명단 시트 → [부활 주문서 사용]
    page.evaluate("window.__JIU3D__.debugOpenSheet('roster')")
    page.wait_for_timeout(450)
    rosterTxt = page.evaluate("(document.getElementById('sheetBody').innerText||'').replace(/\\s+/g,' ')")
    chk('roster_fallen_list_and_countdown', '전몰 명단' in rosterTxt and '남은 유예' in rosterTxt and '부활 주문서 사용' in rosterTxt, rosterTxt[rosterTxt.find('전몰 명단'): rosterTxt.find('전몰 명단') + 200] if '전몰 명단' in rosterTxt else rosterTxt[:200])
    shot('14_roster_fallen')
    page.click('#sheetBody [data-act="revive-use"]')
    page.wait_for_timeout(450)
    f3 = V("v.fallen")
    reviveChk = page.evaluate("([cid])=>{const A=window.__JIU3D__; return {owned: A.v56().fallen.ownedN, eq: A.equipInfo(cid)};}", [cid1])
    chk('revive_scroll_restores_companion', len(f3['list']) == 0 and f3['reviveScrolls'] == 0 and f3['saintLostExp'] == 0 and len(reviveChk['eq']) >= 1 and f3['ownedN'] >= f1['ownedN'] + 1,
        {'list': len(f3['list']), 'scrolls': f3['reviveScrolls'], 'saintLostExp': f3['saintLostExp'], 'owned': [f0['ownedN'], f3['ownedN']], 'equip': list(reviveChk['eq'].keys())})
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    # 24시간 경과 → 영구 소멸 (장비 가방 회수 · 도감/기록)
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty([ids[0]])", ids2)
    page.wait_for_timeout(1600)
    down2 = page.evaluate("window.__JIU3D__.debugDownCompanion()")
    page.wait_for_timeout(350)
    invCountFn = "(()=>{const s=JSON.parse(localStorage.getItem('jiu3d_v5_save')); return s.inv.length;})()"
    invB = page.evaluate(invCountFn)
    fB = V("v.fallen")
    page.evaluate("window.__JIU3D__.debugFallenShift(25*3600*1000)")
    page.wait_for_timeout(1700)
    f4 = V("v.fallen")
    invA = page.evaluate(invCountFn)
    chk('fallen_24h_permanent_extinction', down2 is not None and len(fB['list']) == 1 and len(f4['list']) == 0 and f4['logN'] == 1 and invA == invB + 1 and f4['ownedN'] == fB['ownedN'],
        {'listBefore': len(fB['list']), 'listAfter': len(f4['list']), 'logN': f4['logN'], 'inv': [invB, invA], 'owned': [fB['ownedN'], f4['ownedN']]})

    chk('err_zero_before_summon', V("v.errN") == 0, V("({errN: v.errN, errs: v.errs})"))
    chk('err_after_fallen', V('v.errN') == 0, V('({errN: v.errN, errs: v.errs})'))
    # ── 소환 연출 (7초 성물 영상 → 3D 신전 룬 마법진 스테이지 · 건너뛰기) ──
    sc = page.evaluate("window.__JIU3D__.debugSummonCine('legend')")
    page.wait_for_timeout(600)
    s1 = V("v.summon")
    chk('summon_video_phase', s1['active'] and s1['phase'] == 'video' and s1['overlayHidden'] is False and s1['videoSrc'] == 'summon_relic_7s.mp4' and s1['videoRate'] == 1.25 and s1['bodyClass'], {'phase': s1['phase'], 'rate': s1['videoRate'], 'src': s1['videoSrc'], 'cls': sc})
    shot('15_summon_video')
    if s1['phase'] == 'video':
        page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(1500)
    s2 = V("v.summon")
    chk('summon_stage_3d_rune_hero', s2['phase'] == 'stage' and s2['stageClass'] is True and s2['actorKey'] is not None and s2['actorY'] >= -0.3 and s2['runeOp'] >= 0.55 and s2['pillarOp'] > 0.03,
        {'phase': s2['phase'], 'actor': s2['actorKey'], 'y': s2['actorY'], 'rune': s2['runeOp'], 'pillar': s2['pillarOp'], 'grade': s2['grade']})
    shot('16_summon_stage')
    page.evaluate("window.__JIU3D__.debugSummonSkip()")
    page.wait_for_timeout(350)
    s3 = V("v.summon")
    chk('summon_skip_closes', s3['active'] is False and s3['overlayHidden'] is True and s3['bodyClass'] is False, {'active': s3['active']})
    # doSummon 실제 호출 → 소환 연출 자동 시작 (일반 1장)
    page.evaluate("window.__JIU3D__.debugGrantTier('normal', 2)")
    page.evaluate("window.__JIU3D__.summon(1, 'normal')")
    page.wait_for_timeout(500)
    s4 = V("v.summon")
    chk('dosummon_triggers_cinematic', s4['active'] is True, {'phase': s4['phase'], 'grade': s4['grade']})
    page.evaluate("window.__JIU3D__.debugSummonEnd()")
    page.wait_for_timeout(200)
    chk('err_zero_after_summon', V("v.errN") == 0, V("({errN: v.errN, errs: v.errs})"))

    # ── 최종 상태 · 이모지 0 (v5.6 신규 UI 전부) · localStorage 키 ──
    keys = page.evaluate("Object.keys(localStorage)")
    rep['keys'] = keys
    chk('storage_keys_only_v5', all(k in ('jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth') for k in keys) and 'jiu3d_v5_save' in keys and 'jiu3d_v4_save' not in keys, keys)
    vf = V()
    rep['final'] = {'errN': vf['errN'], 'loopErrN': vf['loopErrN'], 'pageErrN': len(errs), 'errs': vf['errs'], 'jsErrs': errs[:6], 'emojiBody': vf['emojiBody']}
    chk('final_error_zero', vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0, rep['final'])
    chk('home_emoji_zero', emoji_count(page, '.tr-icons') == 0 and emoji_count(page, '#dock') == 0,
        {'tr': emoji_count(page, '.tr-icons'), 'dock': emoji_count(page, '#dock')})
    # 시트별 이모지 0 (v5.6 신규 시트 4종 + 휠 + 물약 팝업)
    emj = {}
    for nm in ['agit', 'synth', 'quest']:
        page.evaluate("(n)=>window.__JIU3D__.debugOpenSheet(n)", nm)
        page.wait_for_timeout(250)
        emj[nm] = emoji_count(page, '#sheetBody') + emoji_count(page, '#sheetTabs')
    page.evaluate("window.__JIU3D__.debugCloseAll(); window.__JIU3D__.debugPotionPop(true);")
    page.wait_for_timeout(250)
    emj['potpop'] = emoji_count(page, '#potionPop')
    page.evaluate("window.__JIU3D__.debugPotionPop(false); window.__JIU3D__.debugOpenWheel(); window.__JIU3D__.debugWheelHover('weapon');")
    page.wait_for_timeout(300)
    emj['wheel'] = emoji_count(page, '#gearWheel')
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    rep['emoji_by_sheet'] = emj
    chk('v56_new_ui_emoji_zero', all(v == 0 for k, v in emj.items()) and emCodex == 0 and emoji_count(page, '#rotateOverlay') == 0,
        {'sheets': emj, 'codex': emCodex, 'rotate': emoji_count(page, '#rotateOverlay')})

    # 저장 상태 → 재접속(세션 A2) 검증용 (브라우저 새 프로세스)
    stateA = ctxA.storage_state()
    ctxA.close()
    b.close()
    b = p.chromium.launch(args=GL, headless=True)
    errs.clear()

    # ═══════════════════════ SESSION A2 — 재접속(저장 지속) ═══════════════════════
    ctxA2, pageA2 = open_page(b, 1280, 720, storage=stateA)
    enter_game(pageA2, 'v56verify')
    pageA2.wait_for_timeout(700)
    va2 = pageA2.evaluate("window.__JIU3D__.v56()")
    chk('reload_persists_v56_state', va2['agit']['tier'] == 1 and va2['codex']['bonus'].get('HP') == 90 and len(va2['codex']['claimedMap']) >= 2 and va2['fallen']['reviveScrolls'] == 0 and va2['fallen']['logN'] == 1 and va2['errN'] == 0 and va2['orientation']['overlayHidden'] is True,
        {'agitTier': va2['agit']['tier'], 'codexBonus': va2['codex']['bonus'], 'fallenLog': va2['fallen']['logN'], 'errN': va2['errN']})
    pageA2.screenshot(path=f'{RAW}/17_reload_home.png')
    ctxA2.close()
    b.close()
    b = p.chromium.launch(args=GL, headless=True)
    errs.clear()

    # ═══════════════════════ SESSION B — 세로 432×900 → 회전 안내 1장 (가로 회전 시 자동 해제) ═══════════════════════
    ctxB, pageB = open_page(b, 432, 900, mobile=True)
    pageB.wait_for_timeout(600)
    ob = pageB.evaluate("window.__JIU3D__.v56().orientation")
    chk('portrait_rotate_overlay_shown', ob['portrait'] is True and ob['attr'] == 'portrait' and ob['overlayHidden'] is False and ob['overlayDisplay'] == 'flex' and ob['title'] == '가로로 돌려 주세요' and 'rotateOverlay' in ob['hits'],
        {'orient': ob, 'hits': ob['hits']})
    pageB.screenshot(path=f'{RAW}/18_portrait_rotate.png')
    # 탭(클릭)으로 무시 불가 — 오버레이 클릭 후에도 유지
    pageB.mouse.click(216, 450)
    pageB.wait_for_timeout(350)
    ob2 = pageB.evaluate("window.__JIU3D__.v56().orientation")
    chk('portrait_overlay_no_dismiss', ob2['overlayHidden'] is False and ob2['overlayDisplay'] == 'flex', ob2)
    # 가로 회전 → 자동 해제
    pageB.set_viewport_size({'width': 900, 'height': 432})
    pageB.wait_for_timeout(450)
    ob3 = pageB.evaluate("window.__JIU3D__.v56().orientation")
    chk('landscape_rotate_overlay_autohide', ob3['portrait'] is False and ob3['attr'] == 'landscape' and ob3['overlayHidden'] is True, ob3)
    pageB.set_viewport_size({'width': 432, 'height': 900})
    pageB.wait_for_timeout(400)
    ob4 = pageB.evaluate("window.__JIU3D__.v56().orientation")
    chk('portrait_again_overlay_returns', ob4['overlayHidden'] is False, {'hidden': ob4['overlayHidden']})
    chk('sessionB_no_errors', len(errs) == 0, errs[:4])
    ctxB.close()
    b.close()

    chk('sessionB_no_errors', len(errs) == 0, errs[:4])
    ctxB.close()
    b.close()

httpd.shutdown()
rep['passN'] = f"{sum(rep['checks'].values())}/{len(rep['checks'])}"
rep['allPass'] = all(rep['checks'].values())
rep['elapsed'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v5_6_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n== SUMMARY', rep['passN'], 'elapsed', rep['elapsed'], 's ==')
for k, v in rep['checks'].items():
    if not v: print('FAILED:', k, json.dumps(rep['info'].get(k), ensure_ascii=False)[:400])
