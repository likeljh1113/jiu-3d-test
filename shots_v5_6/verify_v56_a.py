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
    b = p.chromium.launch(args=GL, headless=True)
    # ═══════════════════════ SESSION A — 와이드 1280×720 (1부: 분신·처치훅·타격감·도감·합성·퀘스트) ═══════════════════════
    ctxA, pageA = open_page(b, 1280, 720)
    enter_game(pageA, 'v56verify')
    page = pageA
    V = lambda expr='v': page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v56(); return (" + expr + "); })()")
    shot = lambda n: page.screenshot(path=f'{RAW}/{n}.png')

    v0 = V()
    chk('badge_v56', v0['badge'] == '3D · v5.6' and 'v5.6' in v0['title'], [v0['badge'], v0['title']])
    chk('landscape_orientation_hidden', v0['orientation']['attr'] == 'landscape' and v0['orientation']['overlayHidden'] is True and v0['orientation']['overlayDisplay'] == 'none', v0['orientation'])
    chk('modules_loaded', v0['agit']['hasModule'] and v0['codex']['hasModule'] and v0['codex']['jsonLoaded'] and v0['codex']['master'] and v0['codex']['speciesTotal'] == 153 and v0['synth']['hasModule'] and v0['quest']['hasModule'], {'agit': v0['agit'].get('version'), 'codex': v0['codex'].get('speciesTotal'), 'questCands': v0['quest']['candidates']})
    chk('boot_err0', v0['errN'] == 0 and v0['loopErrN'] == 0 and len(errs) == 0, {'errN': v0['errN'], 'errs': v0['errs'], 'jsErrs': errs[:4]})
    shot('01_home_wide')

    # ── 실제 자동사냥 7초 관찰 — 세이렌 분신 고주파(16ms) 샘플링: 후보 히스테리시스 ──
    page.evaluate("(()=>{ window.__sh=[]; window.__shT=setInterval(()=>{ const s=window.__JIU3D__.v56().shadow; window.__sh.push([s.curSpd, s.walkSpeed, s.moving?1:0, s.cand, s.candSwitch]); }, 16); })()")
    page.wait_for_timeout(7000)
    sh = page.evaluate("(()=>{ clearInterval(window.__shT); return window.__sh; })()")
    mvn = [x for x in sh if x[2] == 1]
    seq = []
    for x in mvn:
        if not seq or seq[-1] != x[3]:
            seq.append(x[3])
    aba = sum(1 for i in range(2, len(seq)) if seq[i] == seq[i - 2] and seq[i] != seq[i - 1])
    swEnd = sh[-1][4] if sh else 0
    chk('shadow_hysteresis_no_wobble', len(sh) > 200 and len(mvn) >= 30 and len(seq) <= 3 and aba == 0 and swEnd <= 2,
        {'samples': len(sh), 'moving': len(mvn), 'candSeq': seq, 'aba': aba, 'candSwitch': swEnd})

    # ── 처치 훅 실측 — spawnEnemy → killEnemy(실제 처치 경로) 24회: 도감 처치 기록 · 정수 드롭 ──
    for _ in range(24):
        page.evaluate("window.__JIU3D__.debugSpawnKill('slime')")
    page.wait_for_timeout(300)
    vK = V()
    chk('kill_hook_codex_recorded', vK['codex']['killsSample'] >= 1 and vK['codex']['discovered'] >= 1, {'killsSample': vK['codex']['killsSample'], 'discovered': vK['codex']['discovered'], 'bagTotal': vK['codex']['bagTotal']})
    chk('battle_no_errors', vK['errN'] == 0 and vK['loopErrN'] == 0 and len(errs) == 0, {'errs': vK['errs']})

    # ── 분신 감속 1:1 — 리더 정지 + 분신을 5.5u 뒤로 teleport → 감속 구간에서 walkSpeed ↔ curSpd 1:1 확인 ──
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    page.wait_for_timeout(1500)
    tp = page.evaluate("window.__JIU3D__.debugShadowPark(1.15)")
    page.evaluate("(()=>{ window.__sh2=[]; window.__shT2=setInterval(()=>{ const s=window.__JIU3D__.v56().shadow; window.__sh2.push([s.curSpd, s.walkSpeed, s.moving?1:0, s.cand]); }, 16); })()")
    page.wait_for_timeout(4500)
    sh2 = page.evaluate("(()=>{ clearInterval(window.__shT2); return window.__sh2; })()")
    mv2 = [x for x in sh2 if x[2] == 1]
    stepEst = max([x[0] for x in mv2 if x[1] >= 0.985] or [0.001])
    slow = [x for x in mv2 if 0 < x[1] < 0.9]
    devs = [abs(x[1] * stepEst - x[0]) for x in slow]
    maxDev = max(devs) if devs else None
    lowWs = min([x[1] for x in slow] or [1.0])
    seq2 = []
    for x in mv2:
        if not seq2 or seq2[-1] != x[3]:
            seq2.append(x[3])
    chk('shadow_walkspeed_1to1_on_decel', tp is not None and 'x' in tp and len(mv2) > 10 and len(slow) >= 3 and maxDev is not None and maxDev <= 0.16 and lowWs <= 0.90,
        {'teleport': tp, 'stepEst': round(stepEst, 3), 'slowFrames': len(slow), 'maxDev': None if maxDev is None else round(maxDev, 3), 'minWalkSpeed': round(lowWs, 3), 'wsRamp': [round(x[1], 2) for x in slow[:12]], 'candSeq': seq2})
    page.evaluate("window.__JIU3D__.setAuto(true)")
    page.wait_for_timeout(300)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; A.debugCloseAll();})()")
    page.wait_for_timeout(200)

    # ── v5.6 추가 디렉팅 (#56073 · #56076 · #56084): «온 힘을 다해 휘두르는» 스윙 + 타격감 ──
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    page.wait_for_timeout(300)
    hfC = V("v.hitFeel")
    chk('hitfeel_curves_windup_strike', abs(hfC['envWind']['p28'] - 1) < 0.001 and hfC['envWind']['p32'] < 0.3 and hfC['envWind']['p40'] == 0 and hfC['envStrike']['p27'] == 0 and 0.01 <= hfC['envStrike']['p32'] <= 0.12 and 0.25 <= hfC['envStrike']['p40'] <= 0.55 and abs(hfC['envStrike']['p46'] - 1.06) < 0.01 and hfC['envStrike']['p50'] > 1.08 and 1.0 <= hfC['envStrike']['p60'] <= 1.06 and 0.3 <= hfC['envStrike']['p85'] <= 0.7 and hfC['envStrike']['p99'] < 0.05,
        {'wind': hfC['envWind'], 'strike': hfC['envStrike']})
    page.evaluate("window.__JIU3D__.debugSpawnAtOffset('goblin', 0.0, 1.25)")
    page.wait_for_timeout(2200)
    page.evaluate("window.__JIU3D__.debugFaceLeader(0, 1); window.__JIU3D__.debugPoseFreeze(0.27, 0, 1)")
    page.wait_for_timeout(800)
    hfW = V("v.hitFeel")
    shot('hf_windup')
    chk('hitfeel_deep_windup_pose', hfW['leaderPose'] and hfW['leaderPose']['spY'] <= -0.42 and hfW['leaderPose']['spX'] <= -0.18 and hfW['leaderPose']['hipsY'] <= -0.035 and hfW['leaderPose']['spY'] >= -0.66 and hfW['lunge'] <= -0.10 and abs(hfW['leaderPose']['w'] - 1) < 0.02 and hfW['leaderPose']['k'] == 0,
        {'pose': hfW['leaderPose'], 'lunge': hfW['lunge']})
    page.evaluate("window.__JIU3D__.debugPoseFreeze(0.47, 0, 1)")
    page.wait_for_timeout(800)
    hfS = V("v.hitFeel")
    shot('hf_strike_pose')
    chk('hitfeel_explosive_strike_pose_35_45deg', hfS['leaderPose'] and 0.55 <= hfS['leaderPose']['spY'] <= 0.70 and hfS['leaderPose']['spX'] >= 0.34 and hfS['leaderPose']['hipsY'] <= -0.04 and hfS['lunge'] >= 0.45 and 1.02 <= hfS['leaderPose']['k'] <= 1.12,
        {'pose': hfS['leaderPose'], 'lunge': hfS['lunge'], 'spYdeg': round(hfS['leaderPose']['spY'] * 57.3, 1) if hfS['leaderPose'] else None})
    rH1 = page.evaluate("window.__JIU3D__.debugHitFxDemo(0, false)")
    page.evaluate("window.__JIU3D__.state.fxPaused = true")
    page.wait_for_timeout(110)
    shot('hf_strike_impact')
    page.wait_for_timeout(520)
    shot('hf_strike_impact2')
    page.evaluate("window.__JIU3D__.state.fxPaused = false")
    chk('hitfeel_impact_normal_hitstop45_flash_ring_shards', rH1 and rH1['hitstopT'] >= 0.04 and rH1['punchT'] > 0 and rH1['punchAmp'] >= 0.04 and rH1['hitstopN'] >= 1 and rH1['shards'] >= 8 and rH1['arcs'] >= 2 and rH1['rings'] >= 3 and rH1['sparks'] >= 2,
        {k: rH1[k] for k in ['hitstopT','punchT','punchAmp','hitstopN','shards','arcs','rings','sparks','dmg'] if k in rH1} if rH1 else None)
    page.wait_for_timeout(450)
    page.evaluate("window.__JIU3D__.debugPoseFreeze(0.62, 0, 1)")
    page.wait_for_timeout(700)
    hfF = V("v.hitFeel")
    shot('hf_follow')
    chk('hitfeel_heavy_followthrough', hfF['leaderPose'] and 0.50 <= hfF['leaderPose']['spY'] <= 0.70 and 0.90 <= hfF['leaderPose']['k'] <= 1.06 and hfF['lunge'] >= 0.40, {'pose': hfF['leaderPose'], 'lunge': hfF['lunge']})
    rH2 = page.evaluate("window.__JIU3D__.debugHitFxDemo(2, false)")
    chk('hitfeel_combo3_hitstop65_75ms', rH2 and 0.062 <= rH2['hitstopT'] <= 0.078 and rH2['punchAmp'] >= 0.06 and rH2['shards'] >= 12,
        {k: rH2[k] for k in ['hitstopT','punchAmp','hitstopN','shards','arcs','rings'] if k in rH2} if rH2 else None)
    page.evaluate("window.__JIU3D__.debugPoseUnfreeze()")
    page.wait_for_timeout(300)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; A.debugCloseAll();})()")

    # ── 도감 (정수 153종 · 실제 UI 클릭: 카드 → [정수 등록] ×10 → [보상 받기]) ──
    page.evaluate("window.__JIU3D__.debugCodexKill('slime', 5); window.__JIU3D__.debugGiveEssence('slime', 12);")
    bag0 = V("v.codex")['bag'].get('slime', 0)
    page.click('#btnCodex')
    page.wait_for_timeout(700)
    chk('codex_sheet_open_153', page.evaluate("!!document.querySelector('#codexMount .cdx-root, #codexMount.cdx-root') && document.querySelectorAll('#codexMount [data-cdx-card]').length >= 20 && (document.getElementById('sheetBody').innerText||'').includes('153')"),
        {'cards': page.evaluate("document.querySelectorAll('#codexMount [data-cdx-card]').length"), 'mount': page.evaluate("!!document.getElementById('codexMount')")})
    page.click('#codexMount [data-cdx-card="slime"]')
    page.wait_for_timeout(250)
    page.click('#codexMount [data-cdx-act="register"]')
    page.wait_for_timeout(150)
    page.click('#codexMount [data-cdx-act="register"]')
    page.wait_for_timeout(150)
    page.click('#codexMount [data-cdx-act="register"]')
    page.wait_for_timeout(200)
    cReg = V("v.codex")
    chk('codex_register_click', cReg['tokenRegistered'] == 1 and (cReg['bag'].get('slime') == bag0 - 3), {'registered': cReg['tokenRegistered'], 'bagSlime': cReg['bag'].get('slime'), 'bag0': bag0})
    for _ in range(9):
        try:
            page.click('#codexMount [data-cdx-act="register"]', timeout=1500)
            page.wait_for_timeout(90)
        except Exception:
            break
    page.wait_for_timeout(300)
    shot('02_codex_ready_claim')
    cReady = V("v.codex")
    claimBtn = page.evaluate("(()=>{const b=document.querySelector('#codexMount [data-cdx-act=\"claim\"]'); return b ? (b.disabled ? 'disabled' : b.innerText.trim()) : null;})()")
    chk('codex_complete_ready_to_claim', cReady['bag'].get('slime') == bag0 - 10 and claimBtn and claimBtn != 'disabled', {'bagSlime': cReady['bag'].get('slime'), 'claimBtn': claimBtn, 'completed': cReady['completed']})
    if claimBtn and claimBtn != 'disabled':
        page.click('#codexMount [data-cdx-act="claim"]')
        page.wait_for_timeout(400)
    cClaim = V("v.codex")
    chk('codex_claim_bonus_applied', 'slime' in cClaim['claimedMap'] and cClaim['bonus'].get('HP', 0) >= 10, {'claimed': cClaim['claimedMap'], 'bonus': cClaim['bonus']})
    shot('03_codex_claimed')
    # 전설 1종(마스터 보너스 HP +80 · STR+3 · ATK+3 · AC-2) 등록→수령 → 코어 보너스 차이 보정 1:1 확인
    page.evaluate("window.__JIU3D__.debugCodexKill('death_knight', 1); window.__JIU3D__.debugGiveEssence('death_knight', 2);")
    page.click('#codexMount [data-cdx-region="gboss"]')
    page.wait_for_timeout(250)
    page.click('#codexMount [data-cdx-card="death_knight"]')
    page.wait_for_timeout(250)
    page.click('#codexMount [data-cdx-act="register"]')
    page.wait_for_timeout(300)
    cl2 = V("v.codex")
    claim2 = page.evaluate("(()=>{const b=document.querySelector('#codexMount [data-cdx-act=\"claim\"]'); return b ? (b.disabled ? 'disabled' : b.innerText.trim()) : null;})()")
    if claim2 and claim2 != 'disabled':
        page.click('#codexMount [data-cdx-act="claim"]')
        page.wait_for_timeout(400)
    cLeg = V("v.codex")
    chk('codex_legend_master_bonus_1to1', cLeg['bonus'].get('STR') == 3 and cLeg['bonus'].get('ATK') == 3 and cLeg['bonus'].get('AC') == -2 and cLeg['bonus'].get('HP') == 90, {'bonus': cLeg['bonus'], 'claim2': claim2})
    page.click('#sheetModal [data-act="close"]')
    page.wait_for_timeout(200)
    # 화면 닫고 static effect 확인용

    # ── 합성 (아바타 4장 · 천장 10회 · 스킬북 3권 · 보유 동료 재료) ──
    ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(3)")
    rep['companions'] = ids
    page.evaluate("window.__JIU3D__.debugGiveSynthAvatars('common', 5)")
    page.click('#btnSynth')
    page.wait_for_timeout(450)
    uidBefore = V("v.fallen.ownedN")
    page.evaluate("window.__JIU3D__.debugSynthPity('av', 'common', 9)")
    for _i in range(4):
        page.click('#sheetBody .v56-card[data-act="synth-pick-av"]:not(.on)')
        page.wait_for_timeout(110)
    selN = V("v.synth.selAv")
    page.click('#sheetBody [data-act="synth-do-av"]')
    page.wait_for_timeout(450)
    syn1 = V("v.synth")
    uidAfter = V("v.fallen.ownedN")
    chk('synth_avatar_4to1_forced_pity', selN == 4 and syn1['result'] and syn1['result']['success'] and syn1['result']['forced'] and uidAfter == uidBefore + 1,
        {'selAv': selN, 'result': syn1['result'], 'ownedBefore': uidBefore, 'ownedAfter': uidAfter})
    shot('04_synth_result')
    page.click('#sheetBody [data-act="synth-close-result"]')
    page.wait_for_timeout(150)
    page.evaluate("window.__JIU3D__.debugGiveSynthAvatars('common', 8)")
    page.evaluate("window.__JIU3D__.debugOpenSheet('synth')")
    page.wait_for_timeout(350)
    page.click('#sheetBody [data-act="synth-batch-av"]')
    page.wait_for_timeout(500)
    batchTxt = page.evaluate("(document.getElementById('sheetBody').innerText||'').replace(/\\s+/g,' ').slice(0,260)")
    chk('synth_batch_avatars', '일괄 합성' in batchTxt and '총 ' in batchTxt, batchTxt[:150])
    page.click('#sheetBody [data-act="synth-close-batch"]')
    page.wait_for_timeout(120)
    # 스킬북 탭
    page.click('#sheetTabs [data-act="synth-tab"][data-tab="book"]')
    page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugGiveBooks(null, 6)")
    page.evaluate("window.__JIU3D__.debugOpenSheet('synth')")
    page.wait_for_timeout(300)
    page.click('#sheetTabs [data-act="synth-tab"][data-tab="book"]')
    page.wait_for_timeout(150)
    page.click('#sheetBody [data-act="synth-fill-bk"]')
    page.wait_for_timeout(150)
    page.click('#sheetBody [data-act="synth-do-bk"]')
    page.wait_for_timeout(350)
    syn2 = V("v.synth")
    chk('synth_skillbook_3to1', syn2['result'] is not None and syn2['result']['name'] is not None, syn2['result'])
    page.click('#sheetBody [data-act="synth-close-result"]')
    page.wait_for_timeout(120)
    # 보유 동료 → 재료로 넣기
    page.click('#sheetTabs [data-act="synth-tab"][data-tab="avatar"]')
    page.wait_for_timeout(200)
    boxBefore = V("v.synth.box")
    ownedBefore = V("v.fallen.ownedN")
    addBtn = page.query_selector('#sheetBody [data-act="synth-add-comp"]')
    if addBtn:
        addBtn.click(); page.wait_for_timeout(350)
    syn3 = V("v.synth"); owned3 = V("v.fallen.ownedN")
    chk('synth_add_companion_material', bool(addBtn) and syn3['box'] == boxBefore + 1 and owned3 == ownedBefore - 1, {'box': [boxBefore, syn3['box']], 'owned': [ownedBefore, owned3]})
    shot('05_synth_avatar')
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.wait_for_timeout(200)

    # ── 일일 퀘스트 (후보 5장 · 하사 · 진행 · 완료 보상 · 하루 3회 제한) ──
    page.click('#btnQuest')
    page.wait_for_timeout(450)
    q0 = V("v.quest")
    chk('quest_sheet_5_candidates', q0['candidates'] == 5 and q0['dailyRemaining'] == 3, {'cands': q0['candTitles']})
    page.click('#sheetBody [data-act="quest-card"][data-i="0"]')
    page.wait_for_timeout(150)
    page.evaluate("window.__JIU3D__.debugSetLumen(0)")
    page.click('#sheetBody [data-act="quest-assign"]')
    page.wait_for_timeout(350)
    q1 = V("v.quest")
    chk('quest_assign_first', q1['dailyUsed'] == 1 and q1['active'] == 1 and q1['dailyRemaining'] == 2, {'used': q1['dailyUsed'], 'active': q1['active']})
    page.evaluate("window.__JIU3D__.debugQuestProgressAll()")
    page.wait_for_timeout(250)
    page.click('#sheetBody [data-act="quest-complete"]')
    page.wait_for_timeout(450)
    q2 = V("v.quest"); q2v = V()
    chk('quest_complete_reward_given', q2['completedToday'] >= 1 and q2['active'] == 0 and q2v['lumen'] > 0, {'completedToday': q2['completedToday'], 'active': q2['active'], 'lumen': q2v['lumen'], 'pots': [q2v['pots']['red'], q2v['pots']['hi'], q2v['pots']['clear'], q2v['pots']['green']]})
    shot('06_quest_completed')
    r1 = page.evaluate("window.__JIU3D__.debugQuestAssign(1, 'karina')")
    page.wait_for_timeout(200)
    r2 = page.evaluate("window.__JIU3D__.debugQuestAssign(2, 'karina')")
    page.wait_for_timeout(200)
    r3 = page.evaluate("window.__JIU3D__.debugQuestAssign(3, 'karina')")
    page.wait_for_timeout(200)
    q3 = V("v.quest")
    chk('quest_daily_limit_3', r1 and r1.get('ok') and r2 and r2.get('ok') and r3 and (r3.get('error') == 'DAILY_LIMIT') and q3['dailyUsed'] == 3, {'r3': r3.get('error') if r3 else None, 'used': q3['dailyUsed']})
    page.evaluate("window.__JIU3D__.debugOpenSheet('quest')")
    page.wait_for_timeout(350)
    shot('07_quest_active')
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.wait_for_timeout(200)


    stateA = ctxA.storage_state()
    ctxA.close()
    b.close()

json.dump({'checks': rep['checks'], 'info': rep['info'], 'companions': rep.get('companions'), 'storage': stateA,
           'errA': len(errs), 'errs': errs[:4], 'passN': f"{sum(rep['checks'].values())}/{len(rep['checks'])}", 'elapsed': round(time.time() - t0, 1)},
          open('/workspace/.tmp/v56/partA.json', 'w', encoding='utf-8'), ensure_ascii=False)
httpd.shutdown()
print('PART A', sum(rep['checks'].values()), '/', len(rep['checks']), 'errs', len(errs), 'elapsed', round(time.time() - t0, 1))
