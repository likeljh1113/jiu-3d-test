#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5 검증 — AUTO 3단 · 지휘 모달 · 분신 소환수화(어그로·피격·사망·15초 재소환·castShadow 0) · 전신 빅 스윙 · 자동 편성 · 오프라인 정산 · 미니 상태창.
   V55_MODE = ui | clone | full"""
import functools, http.server, socketserver, threading, os, json, time, math
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
MODE = os.environ.get('V55_MODE', 'full')
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'mode': MODE, 'checks': {}, 'raw': RAW, 'vp': [432, 900]}
t0 = time.time()
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v55verify')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.wait_for_timeout(1400)
    rep['loadSec'] = round(time.time() - t0, 1)

    def V(expr):
        return page.evaluate("(function(){ const A = window.__JIU3D__, v = A.v55(); return (" + expr + "); })()")

    def soft_click(sel):
        try:
            page.click(sel, timeout=2500)
        except Exception:
            page.evaluate("(s) => { const el = document.querySelector(s); if (el) el.click(); }", sel)

    if MODE in ('ui', 'full'):
        # ── 1. 첫 부팅: 첫 출발 세팅(onboard) 지휘 창 자동 오픈 ──
        st0 = V("({open: v.ccPanel.open, title: v.ccPanel.title, rows: v.ccPanel.rows, buttons: v.ccPanel.buttons, sections: v.ccPanel.sections, sheetBg: v.ccPanel.sheetBg, badge: v.badge, version: v.version, titleDoc: v.title, onboardDone: v.cmd.onboardDone})")
        rep['boot'] = st0
        rep['checks']['badge_v5.5'] = (st0['badge'] == '3D · v5.5' and st0['version'] == 'v5.5')
        rep['checks']['onboard_cc_opened'] = bool(st0['open'] and st0['onboardDone'] is False and '첫 출발 세팅' in (st0['sections'] or []))
        rep['checks']['cc_obsidian_1px_gold'] = st0['sheetBg'] == 'rgb(7, 11, 15)'
        emoCC = page.evaluate(r"(() => { const t = document.getElementById('ccModal').innerText || ''; const m = t.match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu); return m ? m.length : 0; })()")
        rep['ccEmoji'] = emoCC
        rep['checks']['cc_emoji_zero'] = (emoCC == 0)
        page.screenshot(path=f'{RAW}/ui_cc_onboard.png')
        soft_click('#ccBody [data-cc="ob-apply"]')
        page.wait_for_timeout(500)
        rep['onboard_after'] = V("({open: v.ccPanel.open, onboardDone: v.cmd.onboardDone, auto: v.auto, rehunt1: v.cmd.rehunt.slots['1']})")
        rep['checks']['onboard_applied'] = bool(rep['onboard_after']['open'] is False and rep['onboard_after']['onboardDone'] is True)

        # ── 2. AUTO 3단 순환 (버튼 실제 클릭) ──
        seq = []
        for i in range(6):
            soft_click('#btnAuto')
            page.wait_for_timeout(220)
            a = V("({mode: v.auto.mode, text: v.auto.text, cmdLabel: v.auto.cmdLabel, targetAssist: v.auto.targetAssist, on: v.auto.on, iconSvg: v.auto.iconSvg, stroke: v.auto.iconStroke, shapes: v.auto.iconShapes, color: getComputedStyle(document.getElementById('btnAuto')).color})")
            seq.append(a)
        rep['autoCycle'] = seq
        modes = [s['mode'] for s in seq]
        texts = [s['text'] for s in seq]
        rep['checks']['auto_3step_cycle'] = (modes == ['free', 'off', 'leader', 'free', 'off', 'leader'])
        rep['checks']['auto_labels'] = (texts == ['AUTO ON · 각자 사냥', 'AUTO OFF', 'AUTO ON · 리더 점사'] * 2)
        rep['checks']['auto_icon_svg_currentColor'] = all(s['iconSvg'] and s['stroke'] == 'currentColor' and s['shapes'] >= 2 for s in seq)
        cols = set(s['color'] for s in seq)
        rep['autoColors'] = sorted(cols)
        rep['checks']['auto_colors_3'] = len(cols) == 3   # 골드 / 에메랄드 / 슬레이트
        # Space 키도 같은 순환
        page.keyboard.press('Space'); page.wait_for_timeout(250)
        k1 = V("v.auto.mode")
        page.keyboard.press('Space'); page.wait_for_timeout(250)
        k2 = V("v.auto.mode")
        page.keyboard.press('Space'); page.wait_for_timeout(250)
        k3 = V("v.auto.mode")
        rep['spaceCycle'] = [k1, k2, k3]
        rep['checks']['auto_space_cycle'] = ([k1, k2, k3] == ['free', 'off', 'leader'])

        # ── 3. 지휘 모달 열기/설정 변경 + AUTO 버튼 1:1 양방향 동기화 ──
        soft_click('#btnCommand'); page.wait_for_timeout(350)
        cc0 = V("({open: v.ccPanel.open, hidden: v.ccPanel.hidden, rows: v.ccPanel.rows, buttons: v.ccPanel.buttons, sections: v.ccPanel.sections, btnLabel: v.ccPanel.btnLabel, btnHasSvg: v.ccPanel.btnHasSvg})")
        rep['ccOpen'] = cc0
        rep['checks']['cc_open_by_button'] = bool(cc0['open'] and cc0['hidden'] is False and cc0['rows'] >= 10 and cc0['buttons'] >= 40)
        rep['checks']['cc_has_all_sections'] = all(x in cc0['sections'] for x in ['AUTO 타겟', '사냥터 레벨 기준', '파티 대형 · 사냥 범위', '파티 경험치 분배', '자동 재사냥', '동료 사망 시', '물약 기준', '귀환 조건', '보급'])
        rep['checks']['jiwei_btn_2char_svg'] = (cc0['btnLabel'] == '지휘' and cc0['btnHasSvg'] is True)
        # AUTO ON·리더 점사 상태에서 패널의 '각자 사냥' 클릭 → 버튼 즉시 'ON · 각자 사냥'
        soft_click('#ccBody [data-kind="targetAssist"][data-val="free"]'); page.wait_for_timeout(250)
        syncFree = V("({btnMode: document.getElementById('btnAuto').getAttribute('data-mode'), btnText: document.querySelector('#btnAuto b').textContent, policy: v.cmd.policy.targetAssist})")
        soft_click('#ccBody [data-kind="targetAssist"][data-val="leader"]'); page.wait_for_timeout(250)
        syncLead = V("({btnMode: document.getElementById('btnAuto').getAttribute('data-mode'), btnText: document.querySelector('#btnAuto b').textContent, policy: v.cmd.policy.targetAssist})")
        rep['panelSync'] = {'free': syncFree, 'leader': syncLead}
        rep['checks']['panel_sync_bidirectional'] = (syncFree['btnMode'] == 'free' and '각자 사냥' in syncFree['btnText'] and syncLead['btnMode'] == 'leader' and '리더 점사' in syncLead['btnText'])
        # 설정 변경: 좁은 범위 · 경험치 70/30 · 물약 HP 30% · MP OFF · 1번 자동 재사냥 ON
        soft_click('#ccBody [data-kind="partyFormation"][data-val="narrow"]'); page.wait_for_timeout(180)
        soft_click('#ccBody [data-kind="partyExpSplit"][data-val="leader70"]'); page.wait_for_timeout(180)
        soft_click('#ccBody [data-kind="potionHp"][data-val="30"]'); page.wait_for_timeout(180)
        soft_click('#ccBody [data-kind="potionMp"][data-val="0"]'); page.wait_for_timeout(180)
        soft_click('#ccBody [data-cc="rehunt-on"][data-slot="1"]'); page.wait_for_timeout(180)
        soft_click('#ccBody [data-cc="rehunt-zone"][data-slot="1"][data-zone="catacomb"]'); page.wait_for_timeout(180)
        chg = V("({pol: v.cmd.policy, rehunt: v.cmd.rehunt.slots, potCfg: A.getStats().farm.potCfg, stored: v.cmd.stored, ccStill: v.ccPanel.open})")
        rep['panelChanged'] = {'policy': {k: chg['pol'][k] for k in ('partyFormation', 'partyExpSplit', 'potionHpPct', 'potionMpPct', 'targetAssist')}, 'rehunt1': chg['rehunt']['1'], 'potCfg': chg['potCfg'], 'stored': chg['stored'], 'ccStill': chg['ccStill']}
        rep['checks']['panel_directives_applied'] = (chg['pol']['partyFormation'] == 'narrow' and chg['pol']['partyExpSplit'] == 'leader70' and chg['pol']['potionHpPct'] == 30 and chg['pol']['potionMpPct'] == 0 and chg['rehunt']['1']['on'] is True and chg['rehunt']['1']['zone'] == 'catacomb')
        rep['checks']['potCfg_mirror'] = (chg['potCfg']['hp'] == 30 and chg['potCfg']['auto'] is True)
        rep['checks']['cmd_storage_key'] = (chg['stored'] is True)
        page.screenshot(path=f'{RAW}/ui_cc_settings.png')
        # 되돌림
        soft_click('#ccBody [data-kind="partyFormation"][data-val="wide"]'); page.wait_for_timeout(150)
        soft_click('#ccBody [data-kind="partyExpSplit"][data-val="contrib"]'); page.wait_for_timeout(150)
        soft_click('#ccBody [data-kind="potionHp"][data-val="55"]'); page.wait_for_timeout(150)
        soft_click('#ccBody [data-kind="potionMp"][data-val="50"]'); page.wait_for_timeout(150)
        soft_click('#ccBody [data-cc="rehunt-off"][data-slot="1"]'); page.wait_for_timeout(150)
        soft_click('#ccBody [data-cc="rehunt-zone"][data-slot="1"][data-zone="auto"]'); page.wait_for_timeout(150)
        soft_click('#ccModal [data-cc="close"]'); page.wait_for_timeout(250)
        rep['ccClosed'] = V("({open: v.ccPanel.open, hidden: v.ccPanel.hidden})")
        rep['checks']['cc_close'] = bool(rep['ccClosed']['open'] is False and rep['ccClosed']['hidden'] is True)

        # ── 4. 전신 관절 빅 스윙 포즈 계측 (직업별) ──
        probes = [('seiren', 0, 0.56, 1), ('seiren', 1, 0.56, -1), ('seiren', 2, 0.60, 1),
                  ('sword_saint_v4', 2, 0.60, 1), ('normal01_m', 0, 0.56, 1), ('normal01_m', 2, 0.60, 1),
                  ('kaien', 0, 0.60, 1), ('magic03_m', 0, 0.60, 1), ('magic05_m_mage', 0, 0.60, 1),
                  ('skeleton_soldier', 0, 0.56, 1), ('skeleton_lancer', 0, 0.60, 1), ('morgas_boss', 0, 0.60, 1), ('goblin', 0, 0.56, 1)]
        poseRep = []
        for kind, cb, pp, dr in probes:
            r = page.evaluate("([k, c, p, d]) => window.__JIU3D__.debugPoseProbe(k, c, p, d)", [kind, cb, pp, dr])
            poseRep.append(r)
        rep['poseProbes'] = poseRep
        def big_swing(r):
            d = r['delta']
            return dict(motion=r['motion'], hips=bool(d['Hips'] and d['Hips'] > 0.02), spine=bool(d['Spine'] and d['Spine'] > 0.05),
                        spine12=bool((d['Spine1'] or 0) + (d['Spine2'] or 0) > 0.02),
                        shoulder=bool((d['LeftShoulder'] or 0) + (d['RightShoulder'] or 0) > 0.02),
                        arms=bool((d['LeftArm'] or 0) + (d['RightArm'] or 0) > 0.35),
                        fore=bool((d['LeftForeArm'] or 0) + (d['RightForeArm'] or 0) > 0.05),
                        hands=bool((d['LeftHand'] or 0) + (d['RightHand'] or 0) > 0.01),
                        legs=bool((d['LeftUpLeg'] or 0) + (d['RightUpLeg'] or 0) > 0.08),
                        step=bool((abs(r['hipsZ'] or 0) > 0.01) or (d['LeftLeg'] or 0) > 0.05))
        rep['checks']['big_swing_all_jobs'] = all(all(big_swing(r).values()) for r in poseRep)
        rep['swingSummary'] = [dict(zip(['kind', 'motion', 'cb', 'hipsZ', 'minOK'], [r['kind'], r['motion'], r['cb'], r['hipsZ'], all(big_swing(r).values())])) for r in poseRep]
        # 실전 리더(세이렌) 3타 스윙 포즈 + 스크린샷
        poke = page.evaluate("""(() => { const A = window.__JIU3D__; const s = A.getStats(); const a = s.allies[0];
            A.debugSpawn('slime', a.x + 0.7, a.z); A.state.timeMul = 1; const r = A.debugLeaderPoke(2); return r; })()""")
        best = None; bestP = -1
        ts2 = time.time()
        while time.time() - ts2 < 3.0:
            page.wait_for_timeout(30)
            vp = V("({pose: v.pose})")['pose']
            lk = [k for k in vp if k.endswith(':seiren')]
            if not lk: continue
            lp0 = vp[lk[0]]
            if lp0['attacking'] and 0.42 <= lp0['attackP'] <= 0.92:
                best = lp0; bestP = lp0['attackP']
                if lp0['attackP'] >= 0.5:
                    break
        rep['liveLeaderPose'] = {'poke': bool(poke), 'pose': best, 'attackP': bestP}
        page.screenshot(path=f'{RAW}/ui_pose_seiren_swing.png')
        lp = rep['liveLeaderPose']['pose']
        rep['checks']['live_leader_swing'] = bool(lp and lp['attacking'] and abs(lp['innerZ']) > 0.10 and (lp['delta']['Spine'] or 0) > 0.08 and ((lp['delta']['RightArm'] or 0) + (lp['delta']['LeftArm'] or 0)) > 0.5 and (lp['hipsZ'] or 0) > 0.02)

        # ── 5. 소환 자동 출격 금지 + [자동 편성] (파티 · 원정) ──
        beforeSum = V("({owned: A.getStats().ownedCount, party: A.getStats().save.party.slice()})")
        page.evaluate("window.__JIU3D__.summon(1, 'normal')")
        page.wait_for_timeout(300)
        afterSum = V("({owned: A.getStats().ownedCount, party: A.getStats().save.party.slice()})")
        rep['summonAutoPlace'] = {'before': beforeSum, 'after': afterSum}
        rep['checks']['summon_no_auto_party'] = (afterSum['owned'] == beforeSum['owned'] + 1 and afterSum['party'] == beforeSum['party'] and len(afterSum['party']) == 0)
        page.evaluate("window.__JIU3D__.pickTestAddCompanions(5)")
        page.wait_for_timeout(200)
        page.evaluate("window.__JIU3D__.openSheet('party')")
        page.wait_for_timeout(300)
        pa = V("({btn: v.party.partyAutoBtn, len: v.party.partyLen, max: v.party.max, owned: v.party.partyIds})")
        rep['partyBeforeAuto'] = pa
        rep['checks']['party_auto_btn_visible'] = bool(pa['btn'] and pa['len'] < pa['max'])
        page.screenshot(path=f'{RAW}/ui_party_auto_btn.png')
        soft_click('[data-act="party-auto"]')
        page.wait_for_timeout(400)
        pb = V("({btn: v.party.partyAutoBtn, len: v.party.partyLen, max: v.party.max, ids: v.party.partyIds, units: A.getStats().partyLen})")
        rep['partyAfterAuto'] = pb
        rep['checks']['party_auto_fill'] = (pb['len'] == pb['max'] and pb['btn'] is False)
        page.screenshot(path=f'{RAW}/ui_party_auto_filled.png')
        page.evaluate("window.__JIU3D__.closeSheet()")
        page.wait_for_timeout(200)
        # 원정 편성 자동 편성
        page.evaluate("window.__JIU3D__.openSheet('exped')")
        page.wait_for_timeout(300)
        ea = V("({btn: v.exped.autoBtnVisible, sel: v.exped.sel})")
        rep['expedBeforeAuto'] = ea
        rep['checks']['exped_auto_btn_visible'] = (ea['btn'] is True and len(ea['sel']) == 0)
        soft_click('[data-act="exped-auto"]')
        page.wait_for_timeout(350)
        eb = V("({sel: v.exped.sel, btn: v.exped.autoBtnVisible})")
        rep['expedAfterAuto'] = eb
        rep['checks']['exped_auto_fill'] = (len(eb['sel']) == 3)
        page.screenshot(path=f'{RAW}/ui_exped_auto.png')
        page.evaluate("window.__JIU3D__.closeSheet()")
        page.wait_for_timeout(200)

        # ── 6. 오프라인 정산 모달 (v90 2458) ──
        beforeOff = V("({lumen: A.getStats().lumen, kills: A.getStats().kills, lv: A.getStats().lv, books: v.offline.books, bag: A.getStats().farm.bag})")
        off = page.evaluate("window.__JIU3D__.debugOffline(12)")
        page.wait_for_timeout(350)
        offInfo = V("({pending: v.offline.pending, open: v.offline.open, title: v.offline.title, cells: v.offline.cells, icons: v.offline.svgIcons})")
        rep['offlineModal'] = {'settle': off, 'ui': offInfo, 'before': beforeOff}
        rep['checks']['offline_modal_open'] = bool(offInfo['open'] and '오프라인 정산' in (offInfo['title'] or ''))
        rep['checks']['offline_cells_6'] = (len(offInfo['cells']) == 6 and offInfo['icons'] == 6 and any('처치' in c for c in offInfo['cells']) and any('스킬북' in c for c in offInfo['cells']) and any('장비' in c for c in offInfo['cells']))
        emoOF = page.evaluate(r"(() => { const t = document.getElementById('offlineModal').innerText || ''; const m = t.match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu); return m ? m.length : 0; })()")
        rep['offlineEmoji'] = emoOF
        rep['checks']['offline_emoji_zero'] = (emoOF == 0)
        page.screenshot(path=f'{RAW}/ui_offline_modal.png')
        soft_click('#btnOfflineClaim')
        page.wait_for_timeout(400)
        afterOff = V("({lumen: A.getStats().lumen, kills: A.getStats().kills, lv: A.getStats().lv, books: v.offline.books, bag: A.getStats().farm.bag, pending: v.offline.pending, open: v.offline.open})")
        rep['offlineAfter'] = afterOff
        rep['checks']['offline_claim_applied'] = bool(afterOff['open'] is False and afterOff['pending'] is None
            and afterOff['kills'] == beforeOff['kills'] + off['kills'] and afterOff['lumen'] == beforeOff['lumen'] + off['lumen']
            and afterOff['books'] == beforeOff['books'] + off['books'] and afterOff['bag'] >= beforeOff['bag'] + off['gear'])

        # ── 7. 미니 상태창 (v90 2460) ──
        page.wait_for_timeout(400)
        mini = V("v.mini")
        rep['mini'] = mini
        rep['checks']['mini_portrait_round'] = (mini['porRound'] == '50%')
        rep['checks']['mini_slots_cooldown'] = (len(mini['slots']) >= 4 and any(s['svg'] and '그림자 분신' in s['title'] for s in mini['slots']) and any('초록 물약' in s['title'] for s in mini['slots']) and any(s['txt'] for s in mini['slots']))
        rep['checks']['mini_statline'] = bool(mini['statLine'] and '전투력' in mini['statLine'] and '타격' in mini['statLine'] and '-AC' in mini['statLine'] and mini['statClip'] is False)
        page.screenshot(path=f'{RAW}/ui_mini_status.png')
        soft_click('#msFold'); page.wait_for_timeout(700)
        folded = V("({folded: v.mini.folded, w: v.mini.w, h: v.mini.h})")
        soft_click('#msFold'); page.wait_for_timeout(700)
        unfolded = V("({folded: v.mini.folded, w: v.mini.w, h: v.mini.h})")
        rep['miniFold'] = {'folded': folded, 'unfolded': unfolded}
        rep['checks']['mini_fold_toggle'] = bool(folded['folded'] is True and unfolded['folded'] is False and folded['h'] < unfolded['h'] - 10)
        rep['checks']['emoji_zero'] = (mini['emojiCount'] == 0)

    if MODE in ('clone', 'full'):
        # ── 8. 그림자 분신 진짜 소환수화 ──
        if MODE == 'clone':
            if V("v.ccPanel.open"):
                page.evaluate("window.__JIU3D__.cmdClose()")
            page.wait_for_timeout(200)
        sh0 = V("v.shadow")
        rep['shadowStart'] = sh0
        rep['checks']['clone_count_1'] = (sh0['cloneCount'] == 1)
        rep['checks']['clone_stats_70pct'] = (abs(sh0['hpMax'] - round(sh0['leaderHpMax'] * 0.7)) <= 1 and abs(sh0['atkPct'] - 0.7) <= 0.02 and abs(sh0['hpPct'] - 1.0) <= 0.01)
        rep['checks']['clone_no_shadow'] = (sh0['castShadowCount'] == 0 and sh0['receiveShadowCount'] == 0 and sh0['ao'] is None and sh0['ground'] is True and sh0['groundRing'] is True and sh0['groundFog'] is True)
        # deterministic 피격: HP 감소 + flashT/punchT
        hit = page.evaluate("window.__JIU3D__.debugShadowHit(60)")
        rep['shadowHit'] = hit
        rep['checks']['clone_hit_flash_recoil'] = bool(hit and hit['hp'] < sh0['hp'] and hit['flashT'] > 0 and hit['punchT'] > 0 and hit['alive'])
        # 몬스터 어그로: 분신 옆에 선공 몬스터 소환 → 분신을 직접 타겟팅·공격
        si = page.evaluate("window.__JIU3D__.shadowInfo()")
        page.evaluate("([x, z]) => { const A = window.__JIU3D__; A.debugClearAllEnemies(); const a = A.debugSpawn('poison_goblin', x + 0.45, z); const b = A.debugSpawn('hobgoblin', x - 0.45, z + 0.25); A.debugNoSpawn(true); return [a && a.kind, b && b.kind]; }", [si['x'], si['z']])
        tgtMax = 0; hpMin = 1e9; flashSeen = 0; punchSeen = 0; samples = 0; enSnap = None
        ts = time.time()
        while time.time() - ts < 15.0:
            page.wait_for_timeout(180)
            s = V("({tgt: v.shadow.enemiesTargetingClone, party: v.shadow.enemiesTargetingParty, hp: v.shadow.hp, flashT: v.shadow.flashT, punchT: v.shadow.punchT, alive: v.shadow.alive})")
            tgtMax = max(tgtMax, s['tgt']); hpMin = min(hpMin, s['hp'] if s['alive'] else hpMin); flashSeen = max(flashSeen, s['flashT']); punchSeen = max(punchSeen, s['punchT']); samples += 1
            if samples == 1 or samples == 15:
                enSnap = V("A.getStats().enemyList.map(e => ({k: e.kind, hp: e.hp, x: e.x, z: e.z, dying: e.dying}))")
                rep.setdefault('cloneDiag', []).append({'n': samples, 'en': enSnap, 'shadow': si, 'tgt': s['tgt'], 'hp': s['hp']})
            if hpMin < si['hp'] - 5 and flashSeen > 0 and tgtMax >= 1:
                break
        rep['cloneAggro'] = {'tgtMax': tgtMax, 'hpMin': hpMin, 'hpStart': si['hp'], 'flashSeen': flashSeen, 'punchSeen': punchSeen, 'samples': samples}
        rep['checks']['clone_enemy_aggro'] = (tgtMax >= 1)
        rep['checks']['clone_enemy_damage'] = (hpMin < si['hp'])
        page.screenshot(path=f'{RAW}/clone_aggro_hit.png')
        # 사망 → 연기 폭발 소멸 → 15초 카운트다운 → 자동 재소환
        page.evaluate("window.__JIU3D__.debugNoSpawn(false)")
        d = page.evaluate("window.__JIU3D__.debugKillShadow()")
        page.wait_for_timeout(120)
        page.screenshot(path=f'{RAW}/clone_death_burst.png')
        sDead = V("({alive: v.shadow.alive, respawnT: v.shadow.respawnT, deaths: v.shadow.deaths, respawns: v.shadow.respawns})")
        rep['cloneDeath'] = {'kill': d, 'after': sDead}
        rep['checks']['clone_death_respawn15'] = bool(sDead['alive'] is False and 13.5 <= sDead['respawnT'] <= 15.0 and sDead['deaths'] >= 1)
        # 15초 실제 대기 대신 잔여 1.2초로 단축 → 자동 재소환 확인
        page.evaluate("window.__JIU3D__.debugShadowRespawnT(0.8)")
        ts3 = time.time(); sRe = None
        while time.time() - ts3 < 8.0:
            page.wait_for_timeout(250)
            sRe = V("({shadow: v.shadow, info: A.shadowInfo()})")
            if sRe['shadow']['alive']:
                break
        rep['cloneRespawnWaitSec'] = round(time.time() - ts3, 2)
        rep['cloneRespawn'] = sRe['shadow']
        rep['checks']['clone_auto_respawn'] = bool(sRe['shadow']['alive'] is True and sRe['shadow']['respawns'] >= 2 and abs(sRe['shadow']['hpPct'] - 1.0) <= 0.02 and sRe['shadow']['castShadowCount'] == 0)
        page.screenshot(path=f'{RAW}/clone_respawned.png')

    # final
    page.wait_for_timeout(300)
    fin = V("({badge: v.badge, version: v.version, errN: v.errN, loopErrN: v.loopErrN, emoji: v.mini.emojiCount, mini: {statLine: v.mini.statLine, w: v.mini.w, h: v.mini.h}})")
    try:
        fin['legacyApis'] = page.evaluate("(() => { const A = window.__JIU3D__; const a = A.v541(), b = A.v542(), c = A.v54(), d = A.v5(); return { v541: a.version, v542: b.version, v54: c.version, v5: d.version, shadowLook: !!a.shadowLook }; })()")
        rep['checks']['legacy_api_ok'] = (fin['legacyApis']['v542'] == 'v5.4.2' and fin['legacyApis']['v54'] == 'v5.4')
    except Exception as e:
        fin['legacyApis'] = str(e)[:200]
    fin['errs'] = page.evaluate("(window.__errors || []).slice(0, 10)")
    fin['pageErrs'] = errs[:10]
    fin['pageErrN'] = len(errs)
    rep['final'] = fin
    rep['totalSec'] = round(time.time() - t0, 1)
    b.close()

rep['checks']['error_zero'] = bool(rep['final']['errN'] == 0 and rep['final']['loopErrN'] == 0 and rep['final']['pageErrN'] == 0)
rep['allPass'] = all(bool(x) for x in rep['checks'].values())
json.dump(rep, open(f'{OUT}/v55_verify_{MODE}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fails = [k for k, v in rep['checks'].items() if not v]
print(json.dumps({'mode': MODE, 'allPass': rep['allPass'], 'fails': fails, 'checks': rep['checks'], 'final': rep['final'], 'totalSec': rep['totalSec'],
                  'shadow': rep.get('shadowStart'), 'cloneAggro': rep.get('cloneAggro'), 'cloneDeath': rep.get('cloneDeath'),
                  'autoModes': [s['mode'] for s in rep.get('autoCycle', [])], 'offlineCells': (rep.get('offlineModal') or {}).get('ui', {}).get('cells'),
                  'swingSummary': rep.get('swingSummary'), 'mini': {k: rep['mini'][k] for k in ('w', 'h', 'statLine', 'statClip', 'porRound', 'emojiCount')} if 'mini' in rep else None}, ensure_ascii=False, indent=1)[:4500])
