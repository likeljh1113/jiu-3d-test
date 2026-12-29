#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6.1 검증 A (와이드 1280×720 · 오프닝 풀블리드/영웅 가렌트/갤러리/부활 쿨타임/밸런스/세이브 호환)"""
import functools, http.server, socketserver, threading, os, json, time, sys, re
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_1'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
os.makedirs('/workspace/.tmp/v561', exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 8734), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'checks': {}, 'info': {}, 'raw': RAW}
errs = []
t0 = time.time()
HMS = re.compile(r'\d{2}:\d{2}:\d{2}')


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:300]) if detail is not None else ''), flush=True)


def open_page(browser, vw=1280, vh=720, storage=None):
    kw = dict(viewport={'width': vw, 'height': vh}, device_scale_factor=1)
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


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx, page = open_page(b, 1280, 720)
    page.set_default_timeout(60000)
    shot = lambda n: page.screenshot(path=f'{RAW}/{n}.png')
    V = lambda expr='v': page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v561(); return (" + expr + "); })()")

    # ── 0. 오프닝 풀블리드 (진입 전) ──
    page.wait_for_timeout(500)
    op = V("v.opening")
    chk('opening_fullbleed_1280x720', op and op['coversViewport'] is True and op['objectFit'] == 'cover' and op['letterbox'] == 0
        and op['video'] == [0, 0, 1280, 720] and op['stage'] == [0, 0, 1280, 720] and op['stagePos'] == 'absolute'
        and op['hasLogo'] and op['hasSkip'] and op['hasLoadPct'], op)
    shot('01_opening_fullbleed')

    enter_game(page, 'v561verify')
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    page.wait_for_timeout(400)

    v0 = V()
    chk('version_badge_title_v561', v0['version'] == 'v5.6.1' and v0['badge'] == '3D · v5.6.1' and 'v5.6.1' in v0['title'], [v0['version'], v0['badge'], v0['title']])
    ori = page.evaluate("window.__JIU3D__.v56().orientation")
    chk('landscape_only', ori['attr'] == 'landscape' and ori['overlayHidden'] is True and ori['overlayDisplay'] == 'none', ori)
    chk('boot_err0', v0['errN'] == 0 and v0['loopErrN'] == 0 and len(errs) == 0, {'errN': v0['errN'], 'errs': v0['errs'], 'jsErrs': errs[:4]})
    chk('save_key_v5_only', 'jiu3d_v5_save' in v0['saveKeys'] and v0['saveHasCd'] is True, {'keys': v0['saveKeys']})
    chk('emoji_body_0', v0['emojiBody'] == 0, v0['emojiBody'])
    shot('02_home_v561')

    # ── 1. 신규 영웅 «가렌트» — 해금 · 소환 풀 · 초상화 ──
    g = page.evaluate("window.__JIU3D__.debugUnlockGarent()")
    chk('garent_unlock', g.get('created') is True and g.get('name') == '가렌트' and g.get('grade') == 'epic' and g.get('cm') == 188 and abs(g.get('base', 0) - 1.175) < 1e-6
        and g.get('title') == '기사 지휘관' and g.get('job') == '기사' and g.get('portraitUrl') == 'assets/portraits/garent.webp' and g.get('count') == 1, g)
    g2 = page.evaluate("window.__JIU3D__.debugUnlockGarent()")
    chk('garent_unlock_idempotent', g2.get('created') is False and g2.get('count') == 1 and g2.get('id') == g.get('id'), {'created': g2.get('created'), 'count': g2.get('count')})
    img = page.evaluate("""() => new Promise(res => { const im = new Image(); im.onload = () => res({ w: im.naturalWidth, h: im.naturalHeight, src: im.src }); im.onerror = () => res({ error: true }); im.src = 'assets/portraits/garent.webp'; })""")
    chk('garent_portrait_400', img.get('w') == 400 and img.get('h') == 400, img)
    hd = page.evaluate("""() => fetch('assets/hd/garent_basecolor_hd.webp').then(r => r.ok ? r.blob().then(b => ({ ok: true, bytes: b.size })) : ({ ok: false, status: r.status })).catch(e => ({ error: String(e) }))""")
    chk('garent_hd_basecolor', hd.get('ok') is True and 50000 < hd.get('bytes', 0) < 400000, hd)
    pool = page.evaluate("(()=>{ const n = window.__JIU3D__.namedInfo(); return { epic: n.epic.map(d => d.key), legend: n.legend.map(d => d.key), n: n.epic.length }; })()")
    chk('summon_pool_epic_includes_garent', 'garent' in pool['epic'] and pool['n'] == 5, pool)
    sc = page.evaluate("window.__JIU3D__.debugSummonCine('epic', null, 'garent')")
    page.wait_for_timeout(300)
    si = page.evaluate("window.__JIU3D__.debugSummonInfo()")
    page.evaluate("try{window.__JIU3D__.debugSummonSkip()}catch(e){}")
    page.wait_for_timeout(200)
    page.evaluate("try{window.__JIU3D__.debugSummonEnd()}catch(e){}")
    page.wait_for_timeout(300)
    chk('garent_summon_cine_key', sc.get('key') == 'garent' and sc.get('name') == '가렌트' and sc.get('grade') == 'epic' and si.get('active') is True, {'cine': sc, 'info': si})

    # ── 2. 편성 · 3D 유닛 + 대검 소켓 + 미니 상태창 초상화 ──
    origParty = page.evaluate("window.__JIU3D__.v56().fallen.party")
    leaderId = origParty[0] if origParty else None
    gid = g['id']
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", [leaderId, gid])
    page.wait_for_timeout(500)
    okLoad = False
    for _ in range(30):
        vv = V("v.garent")
        if vv['model'] and vv.get('partyUnit') and vv['partyUnit'].get('sword'):
            okLoad = True; break
        page.wait_for_timeout(500)
    v1 = V("v.garent")
    chk('garent_model_loaded', V("v.modelsNew.garent")['loaded'] is True, V("v.modelsNew.garent"))
    chk('garent_party_rig65_sword', okLoad and v1['partyUnit']['rigBones'] == 20 and v1['partyUnit']['sword'] is True and v1['unit']['totalBones'] == 65,
        {'partyUnit': v1['partyUnit'], 'unit': v1['unit']})
    sw = v1['sword']
    chk('garent_sword_right_hand_socket', sw and sw['bone'] == 'RightHand' and sw['boneParent'] == 'mixamorigRightHand' and sw['parts'] == 10 and 0.3 <= sw['size'][1] <= 0.9, sw)
    face = page.evaluate("({ a: (document.getElementById('mscFace')||{}).src || '', b: (document.getElementById('msFace')||{}).src || '' })")
    chk('garent_portrait_in_mini_status', ('garent.webp' in face['a']) or ('garent.webp' in face['b']), face)
    shot('03_garent_party_battle')
    chk('err_after_garent_party', V('v.errN') == 0 and len(errs) == 0, {'errs': V('v.errs'), 'jsErrs': errs[:4]})

    # ── 3. v5.6 타격감 커브 (hitstop 45/70ms · 펀치 · 파편 스파크) ──
    r1 = page.evaluate("window.__JIU3D__.debugHitFxDemo(0, false)")
    shot('06_hitfx_normal')
    chk('hitfx_normal_hitstop45_shards_sparks', r1 and r1['hitstopT'] >= 0.04 and r1['punchT'] > 0 and r1['punchAmp'] >= 0.04 and r1['hitstopN'] >= 1 and r1['shards'] >= 8 and r1['arcs'] >= 2 and r1['rings'] >= 3 and r1['sparks'] >= 2,
        {k: r1[k] for k in ['hitstopT', 'punchT', 'punchAmp', 'hitstopN', 'shards', 'arcs', 'rings', 'sparks', 'dmg'] if k in r1} if r1 else None)
    r2 = page.evaluate("window.__JIU3D__.debugHitFxDemo(2, false)")
    chk('hitfx_combo3_hitstop70', r2 and 0.062 <= r2['hitstopT'] <= 0.078 and r2['punchAmp'] >= 0.06 and r2['shards'] >= 12,
        {k: r2[k] for k in ['hitstopT', 'punchAmp', 'hitstopN', 'shards', 'arcs', 'rings'] if k in r2} if r2 else None)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; A.debugCloseAll();})()")

    # ── 4. 3D 감상 갤러리 — 가렌트 (대검 풀스윙 실측 + HD 초상화) + 신규 7종 ──
    page.evaluate("window.__JIU3D__.setView('closeup')")
    page.wait_for_timeout(600)
    chips = page.evaluate("Array.from(document.querySelectorAll('#galleryChips [data-char]')).map(b => b.dataset.char)")
    needChips = ['garent', 'venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden', 'death_knight', 'balrog']
    chk('gallery_chips_31_with_new8', len(chips) == 31 and all(k in chips for k in needChips), {'n': len(chips), 'missing': [k for k in needChips if k not in chips]})
    page.click('#galleryChips [data-char="garent"]')
    page.wait_for_timeout(1800)
    shot('08_gallery_garent')
    vg = V("v.garent")
    galHas = page.evaluate("document.body.innerText.includes('가렌트') && document.body.innerText.includes('188cm')")
    chk('gallery_garent_unit_sword', vg.get('galleryUnit') and vg['galleryUnit']['rigBones'] == 20 and vg['galleryUnit']['sword'] is True and galHas, {'galleryUnit': vg.get('galleryUnit'), 'galHas': galHas})
    hdOk = False; hdInfo = None
    for _ in range(24):
        hdInfo = page.evaluate("window.__JIU3D__.closeupHDInfo()")
        if hdInfo and ('garent' in (hdInfo.get('applied') or [])):
            hdOk = True; break
        page.wait_for_timeout(500)
    chk('gallery_garent_closeup_hd_applied', hdOk, hdInfo)
    time.sleep(0.4); shot('09_gallery_garent_hd')

    # 가렌트 대검 전신 풀스윙 — 갤러리 실제 공격 애니메이션(attackDur 2.6s) 100ms 샘플링
    page.evaluate("""()=>{ window.__swS=[]; window.__swT=setInterval(()=>{ try{ const G=window.__JIU3D__.v561().garent; if (G && G.pose) window.__swS.push({ spY: G.pose.spY, spX: G.pose.spX, hipsY: G.pose.hipsY, w: G.pose.w, k: G.pose.k, lunge: G.lunge, sw: G.sword && G.sword.worldPos ? G.sword.worldPos.slice() : null }); }catch(e){} }, 100); window.__JIU3D__.galleryAttack(2.6); }""")
    page.wait_for_timeout(760)
    shot('10_garent_swing_strike')
    page.wait_for_timeout(2600)
    sws = page.evaluate("(()=>{ clearInterval(window.__swT); return window.__swS; })()")
    wind = min(sws, key=lambda s: s['spY']) if sws else None
    strike = max(sws, key=lambda s: s['spY']) if sws else None
    follow = [s for s in sws if s is not strike and 1.03 <= s['k'] <= 1.08 and 0.26 <= s['spY'] <= 0.37 and s['lunge'] >= 0.45]
    def dist(a, b):
        return sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5
    swpts = [s['sw'] for s in sws if s.get('sw')]
    swMove = max([dist(swpts[i], swpts[j]) for i in range(len(swpts)) for j in range(i + 1, len(swpts))] or [0])
    # 기사(melee) 계열 v5.6 스윙 부스트 공식 기대값: windup spY ≈ -0.22 · spX ≈ -0.25 · hipsY ≈ -0.053 · lunge -0.13 / strike spY ≈ +0.35 · spX ≈ +0.44 · k 1.10 · lunge +0.53
    chk('garent_full_swing_windup', wind and wind['spY'] <= -0.20 and wind['spX'] <= -0.20 and wind['hipsY'] <= -0.04 and wind['lunge'] <= -0.10 and wind['w'] >= 0.95 and wind['k'] <= 0.05,
        {'windup': wind, 'samples': len(sws)})
    chk('garent_full_swing_strike', strike and 0.30 <= strike['spY'] <= 0.40 and strike['spX'] >= 0.38 and strike['hipsY'] <= -0.06 and strike['lunge'] >= 0.45 and 1.02 <= strike['k'] <= 1.15,
        {'strike': strike, 'spYdeg': round(strike['spY'] * 57.3, 1) if strike else None})
    chk('garent_full_swing_followthrough', len(follow) >= 1, {'follow': follow[:2], 'samples': len(sws)})
    chk('garent_sword_moves_with_swing', swMove > 0.15, {'swordWorldMove': round(swMove, 3), 'swpts': len(swpts)})
    rep['swing_samples'] = sws
    page.wait_for_timeout(500)

    galRes = {}
    for k in ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden', 'death_knight', 'balrog']:
        page.click(f'#galleryChips [data-char="{k}"]')
        loaded = False; mn = None
        for _ in range(36):
            mn = V(f"v.modelsNew.{k}")
            if mn and mn['loaded'] is True:
                loaded = True; break
            page.wait_for_timeout(500)
        page.wait_for_timeout(1100)
        galRes[k] = {'loaded': loaded, 'model': mn, 'errN': V('v.errN')}
        shot(f'11_gallery_{k}')
        if k == 'treasure_warden':
            f1 = V('v.flag'); page.wait_for_timeout(500); f2 = V('v.flag')
            chk('treasure_warden_flag_3d_waving', f1 and f2 and f1['present'] and f1['bone'] == 'mixamorigSpine2' and f1['verts'] >= 100 and f1['maxDz'] > 0.004 and abs(f1['sumAbs'] - f2['sumAbs']) > 0.002 and any(abs(a - b) > 0.002 for a, b in zip(f1['edgeDz'], f2['edgeDz'])) and 'part_flag_cloth' in f1['parts'],
                {'f1': {kk: f1[kk] for kk in ['present', 'bone', 'verts', 'cloth', 'maxDz', 'edgeDz', 'sumAbs', 'groupSize', 'parts']}, 'f2': {kk: f2[kk] for kk in ['maxDz', 'edgeDz', 'sumAbs']} if f2 else None})
    allLoaded = all(galRes[k]['loaded'] for k in galRes)
    allRig = all(galRes[k]['model'] and galRes[k]['model']['rigged'] and galRes[k]['model']['rigJoints'] == 20 and galRes[k]['model']['totalBones'] >= 65 for k in galRes)
    chk('gallery_all7_loaded_rig65', allLoaded and allRig, {k: {'loaded': galRes[k]['loaded'], 'rigJoints': galRes[k]['model']['rigJoints'] if galRes[k]['model'] else None, 'totalBones': galRes[k]['model']['totalBones'] if galRes[k]['model'] else None, 'cm': galRes[k]['model']['cm'] if galRes[k]['model'] else None} for k in galRes})
    chk('gallery_err0', V('v.errN') == 0 and len(errs) == 0, {'errs': V('v.errs'), 'jsErrs': errs[:4]})
    rep['gallery'] = galRes

    page.evaluate("window.__JIU3D__.setView('battle')")
    page.wait_for_timeout(500)

    # ── 5. 도감에 데스나이트 · 발록 연결 (ENEMY_DEFS 기반) ──
    page.evaluate("window.__JIU3D__.debugOpenSheet('codex')")
    page.wait_for_timeout(900)
    cdx = page.evaluate("""(()=>{ const cards = Array.from(document.querySelectorAll('#codexMount [data-cdx-card]')).map(e => e.getAttribute('data-cdx-card'));
        return { n: cards.length, hasDeath: cards.includes('death_knight'), hasBalrog: cards.includes('balrog'), hasTreasure: cards.includes('treasure_warden'), hasVenom: cards.includes('venom_ghoul'), hasTomb: cards.includes('tomb_warden'), hasPlague: cards.includes('plague_zombie'), hasCursed: cards.includes('cursed_knight') }; })()""")
    chk('codex_new7_cards', cdx['hasDeath'] and cdx['hasBalrog'] and cdx['hasTreasure'] and cdx['hasVenom'] and cdx['hasTomb'] and cdx['hasPlague'] and cdx['hasCursed'], cdx)
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.wait_for_timeout(250)

    # ── 6. 상점 부활 주문서 — 1,000,000 루멘 유지 + 구매/사용 12시간(43,200초) 쿨타임 ──
    page.evaluate("window.__JIU3D__.debugSetLumen(2500000)")
    page.evaluate("window.__JIU3D__.debugOpenSheet('shop')")
    page.wait_for_timeout(600)
    shop0 = page.evaluate("(document.getElementById('sheetBody').innerText||'')")
    chk('shop_revive_price_1m_ready', '부활 주문서' in shop0 and '1,000,000' in shop0 and '쿨타임 12시간' in shop0 and '구매 가능' in shop0, shop0[:300])
    page.evaluate("try{document.querySelector('#sheetBody [data-act=\"shop-buy\"][data-sku=\"revive_scroll\"]').scrollIntoView({block:'center'})}catch(e){}")
    page.wait_for_timeout(350)
    shot('12_shop_revive_ready')
    page.click('#sheetBody [data-act="shop-buy"][data-sku="revive_scroll"]')
    page.wait_for_timeout(800)
    rc1 = V('v.reviveCd')
    chk('revive_buy_starts_12h_cd', rc1['constMs'] == 43200000 and rc1['scrolls'] == 1 and (43200000 - 20000) <= rc1['remainMs'] <= 43200000 and bool(HMS.search(rc1['text'])), rc1)
    shop1 = page.evaluate("""(()=>{ const btn = document.querySelector('#sheetBody [data-act="shop-buy"][data-sku="revive_scroll"]'); const body = (document.getElementById('sheetBody').innerText||'');
        return { disabled: btn ? btn.disabled : null, btnText: btn ? btn.innerText : '', bodyHasCd: /\\d{2}:\\d{2}:\\d{2}/.test(body) }; })()""")
    chk('shop_revive_cd_shows_hms_disabled', shop1['disabled'] is True and bool(HMS.search(shop1['btnText'])) and shop1['bodyHasCd'], shop1)
    shot('13_shop_revive_cooldown')
    buyAgain = page.evaluate("window.__JIU3D__.debugBuyReviveScroll(1)")
    lumenAfter = page.evaluate("window.__JIU3D__.v56().lumen")
    chk('revive_buy_blocked_in_cd', buyAgain.get('ok') is False and buyAgain.get('reason') == 'cooldown' and lumenAfter == 2500000 - 1000000 and V('v.reviveCd')['scrolls'] == 1,
        {'buyAgain': buyAgain, 'lumen': lumenAfter})
    cdA = page.evaluate("(document.querySelector('#sheetBody [data-act=\"shop-buy\"][data-sku=\"revive_scroll\"]').innerText.match(/\\d{2}:\\d{2}:\\d{2}/)||[''])[0]")
    page.wait_for_timeout(2200)
    cdB = page.evaluate("(document.querySelector('#sheetBody [data-act=\"shop-buy\"][data-sku=\"revive_scroll\"]').innerText.match(/\\d{2}:\\d{2}:\\d{2}/)||[''])[0]")
    chk('shop_cd_ticking_live', bool(cdA) and bool(cdB) and cdA != cdB, {'cdA': cdA, 'cdB': cdB})

    # ── 7. 전몰 명단 — 쿨타임 HH:MM:SS 표시 + 버튼 비활성화 · 사용 시 재시작 ──
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", [leaderId, gid])
    page.wait_for_timeout(600)
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    dn = page.evaluate("window.__JIU3D__.debugDownCompanion()")
    chk('fallen_down_companion', dn and len(dn.get('fallen') or []) >= 1, {k: dn[k] for k in ['id', 'name', 'fallen'] if dn and k in dn})
    fid = dn['fallen'][-1]['id'] if dn and dn.get('fallen') else gid
    page.evaluate("window.__JIU3D__.debugOpenSheet('roster')")
    page.wait_for_timeout(700)
    ros1 = page.evaluate("""(()=>{ const btn = document.querySelector('#sheetBody [data-act="revive-use"]'); const cdNodes = Array.from(document.querySelectorAll('#sheetBody [data-revive-cd]')).map(n => n.textContent); const body = (document.getElementById('sheetBody').innerText||'');
        return { hasFallen: body.includes('전몰 명단'), btnDisabled: btn ? btn.disabled : null, btnText: btn ? btn.innerText : '', cdNodes, bodyHasCd: /\\d{2}:\\d{2}:\\d{2}/.test(body) }; })()""")
    chk('roster_fallen_cd_hms_disabled', ros1['hasFallen'] and ros1['btnDisabled'] is True and bool(HMS.search(ros1['btnText'])) and ros1['bodyHasCd'] and len(ros1['cdNodes']) >= 1 and all(HMS.search(x) for x in ros1['cdNodes']), ros1)
    shot('14_roster_fallen_cooldown')
    useCd = page.evaluate("(id)=>window.__JIU3D__.debugUseRevive(id)", fid)
    chk('revive_use_blocked_in_cd', useCd.get('ok') is False and useCd.get('reason') == 'cooldown', useCd)
    page.evaluate("window.__JIU3D__.debugSetReviveCd(0)")
    page.wait_for_timeout(800)
    ros2 = page.evaluate("""(()=>{ const btn = document.querySelector('#sheetBody [data-act="revive-use"]'); return { btnDisabled: btn ? btn.disabled : null, btnText: btn ? btn.innerText : '', cdNodes: document.querySelectorAll('#sheetBody [data-revive-cd]').length }; })()""")
    chk('roster_fallen_ready_after_cd', ros2['btnDisabled'] is False and '부활 주문서 사용' in ros2['btnText'] and ros2['cdNodes'] == 0, ros2)
    shot('15_roster_fallen_ready')
    page.click('#sheetBody [data-act="revive-use"]')
    page.wait_for_timeout(900)
    rc2 = V('v.reviveCd')
    fall2 = page.evaluate("window.__JIU3D__.v56().fallen")
    chk('revive_use_ok_and_restarts_12h_cd', rc2['scrolls'] == 0 and rc2['remainMs'] >= (43200000 - 20000) and len(fall2['list']) == 0 and bool(HMS.search(rc2['text'])), {'reviveCd': rc2, 'fallenN': len(fall2['list'])})
    shot('16_roster_after_revive')
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugSetReviveCd(0)")

    # ── 8. 20:00 밸런스 감사 확정 2건 반영 ──
    bal = V('v.balance')
    chk('balance_xp_delta_cushion', bal['xpDeltaMul'] == [1, 0.8, 0.6, 0.45, 0.32, 0.22, 0.15, 0.1, 0.05] and bal['catacomb3LvMax'] == 34 and bal['lootDeltaMul'] == [1, 0.75, 0.65, 0.45, 0.35, 0.2, 0.15, 0.1, 0], bal)
    chk('balance_exped_scale_055_caps', abs(bal['expedScale'] - 0.55) < 1e-9 and abs(bal['expedMult']['1'] - 5.5) < 1e-6 and bal['capLv1'] == 5000 and bal['capLv15'] == 6690 and bal['capLv30'] == 60000 and bal['capLv60'] == 60000, bal)
    ei = page.evaluate("window.__JIU3D__.expedExpInfo()")
    chk('exped_exp_info_scale_055', abs(ei.get('scale', 0) - 0.55) < 1e-9 and abs((ei.get('mult') or {}).get('1', 0) - 5.5) < 1e-6, {'scale': ei.get('scale'), 'mult': ei.get('mult'), 'capLv1': ei.get('capLv1'), 'capLv30': ei.get('capLv30')})
    subHas = page.evaluate("document.documentElement.innerHTML.includes('Lv.24~34')")
    chk('catacomb3_ui_lv24_34', subHas, subHas)

    # ── 9. 기존 jiu3d_v5_save 호환 — v5.6 세이브에 없던 새 필드 삭제 후 재로드 ──
    before = page.evaluate("""(()=>{ const raw = localStorage.getItem('jiu3d_v5_save'); const s = JSON.parse(raw); const keys = Object.keys(s);
        return { keys, hadCd: 'reviveScrollCdUntil' in s, ownedN: s.owned.length, party: s.party.slice() }; })()""")
    allKeysBefore = set(page.evaluate("Object.keys(localStorage)"))
    # 새 페이지 스크립트보다 먼저(init script) v5.6형 세이브로 패치: 새 필드 삭제 + 미지 필드 보존 확인용 마커
    ctx.add_init_script("""(()=>{ try { if (!sessionStorage.getItem('__v561_patched')) { const raw = localStorage.getItem('jiu3d_v5_save'); if (raw) { const s = JSON.parse(raw); delete s.reviveScrollCdUntil; s.lumen = 1234567; s.__v56marker = 'keep'; localStorage.setItem('jiu3d_v5_save', JSON.stringify(s)); sessionStorage.setItem('__v561_patched', '1'); } } } catch (e) {} })();""")
    page.reload(wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.wait_for_timeout(800)
    enter_game(page, 'v561verify')
    page.wait_for_timeout(800)
    after = page.evaluate("""(()=>{ const A = window.__JIU3D__; const raw = JSON.parse(localStorage.getItem('jiu3d_v5_save') || '{}'); const v = A.v561();
        return { lumen: A.v56().lumen, cdUntil: v.reviveCd.until, cdConst: v.reviveCd.constMs, saveHasCd: v.saveHasCd, marker: raw.__v56marker,
                 ownedN: raw.owned ? raw.owned.length : -1, party: raw.party ? raw.party.slice() : null, garentOwned: (raw.owned || []).filter(c => c && c.key === 'garent').length, errN: v.errN, errs: v.errs }; })()""")
    allKeysAfter = set(page.evaluate("Object.keys(localStorage)"))
    chk('save_v56_compat_preserved', after['lumen'] == 1234567 and after['cdUntil'] == 0 and after['saveHasCd'] is True and after['marker'] == 'keep' and after['ownedN'] == before['ownedN'] and after['party'] == before['party'] and after['garentOwned'] >= 1 and after['errN'] == 0,
        {'before': before, 'after': after})
    chk('save_keys_no_new_localstorage', allKeysBefore == allKeysAfter, {'before': sorted(allKeysBefore), 'after': sorted(allKeysAfter)})

    vEnd = V()
    chk('final_a_err0_emoji0', vEnd['errN'] == 0 and vEnd['loopErrN'] == 0 and len(errs) == 0 and vEnd['emojiBody'] == 0, {'errN': vEnd['errN'], 'emoji': vEnd['emojiBody'], 'jsErrs': errs[:5]})
    shot('17_after_reload')

    ctx.storage_state(path='/workspace/.tmp/v561/partA.json')
    rep['elapsed_s'] = round(time.time() - t0, 1)
    rep['errs'] = errs[:10]
    json.dump(rep, open(f'{OUT}/v5_6_1_verify_a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DONE_A', rep['elapsed_s'], 'pass', sum(1 for x in rep['checks'].values() if x), '/', len(rep['checks']), 'FAILS', [k for k, v in rep['checks'].items() if not v])
    ctx.close(); b.close()
