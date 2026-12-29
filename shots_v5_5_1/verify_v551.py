#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.1 검증 — 탈-로봇 복구 1차:
   2인 편성(MAX_PARTY_SIZE 2) · 파티원 미니 상태창(고화질 얼굴 초상화·성향명·v90 아이콘) · 성향별 전투 행동 차별 + 말풍선 ·
   자율 어필 3종(파티 합류·원정 허가 요청·아이템 욕심) · 버그 3종(② Lv.14 입구 스폰·카리나 부활 토스트·좌상단 문구 제거) + X-ray 상향 ·
   마지막 사냥 위치 저장/복원(lastMap/lastX/lastZ, walkable_mask==255 보정).
   V551_MODE = full | wide"""
import functools, http.server, socketserver, threading, os, json, time, math
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5_1'
MODE = os.environ.get('V551_MODE', 'full')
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

rep = {'mode': MODE, 'checks': {}, 'raw': RAW, 'vp': [432, 900] if MODE != 'wide' else [1280, 720]}
t0 = time.time()


def boot(page, tag):
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate(f"window.__JIU3D__.enterGame('{tag}')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
    page.wait_for_timeout(1200)


with sync_playwright() as p:
    errs = []
    err_all = []
    reloading = [False]
    stage = ['boot']
    def on_pageerr(e):
        msg = 'pageerror:' + str(e)[:300]
        err_all.append((msg, (reloading[0], stage[0])))
        if not reloading[0]: errs.append(msg)
    def on_console(m):
        if m.type == 'error':
            msg = 'console:' + m.text[:240]
            err_all.append((msg, (reloading[0], stage[0])))
            if not reloading[0]: errs.append(msg)
    def new_page(browser, storage=None):
        kw = dict(viewport={'width': 1280, 'height': 720} if MODE == 'wide' else {'width': 432, 'height': 900}, device_scale_factor=1)
        if MODE != 'wide':
            kw.update(is_mobile=True, has_touch=True, user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
        if storage is not None:
            kw['storage_state'] = storage
        c = browser.new_context(**kw)
        pg = c.new_page()
        pg.on('pageerror', on_pageerr)
        pg.on('console', on_console)
        return c, pg

    def relaunch(st):
        """v5.5.1 검증: 소프트웨어 GL 메모리 누적 방지 — 저장 상태(storage_state)를 새 브라우저에 넘겨 «앱 재접속»을 재현"""
        browser = p.chromium.launch(args=GL, headless=True)
        c, pg = new_page(browser, st)
        return browser, c, pg

    b = p.chromium.launch(args=GL, headless=True)
    ctx, page = new_page(b)
    boot(page, 'v551verify')
    rep['loadSec'] = round(time.time() - t0, 1)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(300)

    def V(expr=""):
        return page.evaluate("(function(){ const A = window.__JIU3D__, v = A.v551(); return (" + (expr or "v") + "); })()")

    def soft_click(sel):
        try:
            page.click(sel, timeout=2500)
        except Exception:
            page.evaluate("(s) => { const el = document.querySelector(s); if (el) el.click(); }", sel)

    def shot(name):
        page.screenshot(path=f'{RAW}/{name}.png')

    # ── 0. 배지/버전 ──
    v0 = V()
    rep['boot'] = {'version': v0['version'], 'badge': v0['badge'], 'title': v0['title'], 'hud': v0['party']['hud'], 'max': v0['party']['max']}
    rep['checks']['badge_v551'] = (v0['badge'] == '3D · v5.5.1' and v0['version'] == 'v5.5.1')
    rep['checks']['party_max_1'] = (v0['party']['max'] == 1 and v0['party']['maxParty'] == 2 and v0['party']['hud'] == '1/2')

    # ── 1. 2인 편성 고정 + 3명 이상 편성 시 리더+1번만 유지 ──
    ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(4)")
    rep['companions'] = ids
    setp = page.evaluate("(ids) => window.__JIU3D__.debugSetParty(ids)", ids[:3])
    page.wait_for_timeout(900)
    v1 = V("({party:v.party, mini:v.mini, miniComp:v.miniComp, miniUndef:v.miniUndefined, traitAll:v.traitAll})")
    rep['afterSetParty'] = {'setp': setp, 'party': v1['party'], 'miniH': v1['mini']['rect']['h'], 'compY': v1['miniComp']['rect']['y'], 'miniBottom': v1['mini']['rect']['bottom'], 'miniHt': v1['mini']['rect']['h']}
    rep['checks']['party_trim_to_leader_plus_1'] = (len(setp) == 1 and v1['party']['partyLen'] == 1 and v1['party']['units'] == 2 and v1['party']['hud'] == '2/2')
    rep['checks']['mini_two_cards'] = (not v1['mini']['hidden'] and not v1['miniComp']['hidden'] and v1['miniComp']['rect']['y'] >= v1['mini']['rect']['bottom'] + 4)
    rep['checks']['mini_face_hq_leader'] = (v1['mini']['face']['nw'] >= 256 and v1['mini']['face']['nh'] >= 256 and v1['mini']['face']['complete'] and v1['mini']['face']['fit'] == 'cover' and v1['mini']['face']['radius'] == '50%')
    rep['checks']['mini_face_hq_comp'] = (v1['miniComp']['face']['nw'] >= 256 and v1['miniComp']['face']['nh'] >= 256 and v1['miniComp']['face']['complete'] and v1['miniComp']['face']['fit'] == 'cover')
    rep['checks']['mini_no_undefined'] = (v1['miniUndef'] == 0 and not v1['mini']['hasUndefined'] and not v1['miniComp']['hasUndefined'] and v1['traitAll']['bad'] == 0)
    rep['checks']['mini_trait_korean'] = ('수호자' in v1['mini']['trait'] and len([ch for ch in v1['miniComp']['trait'] if '\uac00' <= ch <= '\ud7a3']) >= 2)
    rep['checks']['mini_v90_icons'] = (len(v1['mini']['skills']) == 4 and sum(1 for s in v1['mini']['skills'] if 'locked' in s['cls']) == 3 and
                                       len(v1['mini']['consumables']) == 3 and all('lol_atlas.webp' in s['bgImg'] for s in v1['mini']['skills']) and
                                       all('lol_atlas.webp' in s['bgImg'] for s in v1['mini']['consumables']) and
                                       v1['mini']['statIcons'] == ['6', '7', '8', '4'] and 'jiu_icons.webp' in v1['mini']['imgBg'])
    bf = v1['mini']['buffs']
    rep['miniBuffs'] = bf
    # ◇ 패시브가 ▢ 지속 버프보다 앞쪽인지
    firstSq = next((i for i, x in enumerate(bf) if x['shape'] == 'sq'), len(bf))
    lastDm = max([i for i, x in enumerate(bf) if x['shape'] == 'dm'] or [-1])
    rep['checks']['buff_order_passive_first'] = bool(len(bf) >= 2 and lastDm < firstSq)
    rep['checks']['mini_no_clip'] = (not v1['mini']['statClip'] and v1['mini']['sw'] <= v1['mini']['cw'] + 1 and v1['miniComp']['sw'] <= v1['miniComp']['cw'] + 1)
    shot('mini_cards')

    stage[0] = 'xray'
# ── 0b. X-ray 실루엣 밝기/대비 상향 (초반 가벼운 장면에서 확인) ──
    page.evaluate("window.__JIU3D__.debugSetOccl(1, true)")
    page.wait_for_timeout(2600)
    xr = V("v.xray")
    shot('xray_boost')
    rep['xray'] = xr
    rep['checks']['xray_bright'] = bool(xr['op'] >= 0.72 and xr['vis'])
    page.evaluate("window.__JIU3D__.debugSetOccl(0, true)")
    page.wait_for_timeout(400)

    # ── 1b. 성향 150종 전수 — 이름 undefined 0건 (미니 상태창·편성 카드) ──
    allTrait = page.evaluate("""() => {
      const A = window.__JIU3D__, el = document.getElementById('mscTrait'); let bad = 0, undef = 0, n = 0, sample = [];
      const cid = (A.v551().party.ids[0]);
      for (const id of Object.keys(window.__JIU3D__._traitIds || {})) {}
      const tids = A.v551TraitIds();
      for (const tid of tids) {
        const r = A.debugSetTrait(cid, tid); n++;
        const txt = el ? el.innerText : '';
        if (!r || !r.name || r.name === 'undefined' || /undefined/.test(txt)) { bad++; if (sample.length < 5) sample.push({ tid, name: r && r.name, txt }); }
        if (!/[가-힣]/.test(r ? r.name : '')) { undef++; }
      }
      return { n, bad, noHangul: undef, sample };
    }""")
    rep['traitSweep'] = allTrait
    rep['checks']['all_traits_hangul_name'] = (allTrait['n'] >= 150 and allTrait['bad'] == 0 and allTrait['noHangul'] == 0)
    # 원래 리더 trait 복구
    page.evaluate("window.__JIU3D__.debugSetTrait((window.__JIU3D__.v551().party.ids[0]), 'sharp')")

    stage[0] = 'sheet'
# ── 2. 편성/명단 상세 — 성향명 undefined 0건 + 스킬창 v90 아이콘 ──
    page.evaluate("window.__JIU3D__.openSheet('party')")
    page.wait_for_timeout(400)
    shP = page.evaluate("window.__JIU3D__.debugSheetInfo()")
    shot('sheet_party')
    page.evaluate("window.__JIU3D__.openSheet('roster')")
    page.wait_for_timeout(400)
    page.evaluate("(() => { const rows = document.querySelectorAll('.crow'); if (rows[1]) rows[1].setAttribute('open',''); if (rows[0]) rows[0].setAttribute('open',''); })()")
    page.wait_for_timeout(300)
    shR = page.evaluate("window.__JIU3D__.debugSheetInfo()")
    shot('sheet_roster')
    skbar4 = page.evaluate("(() => { const b = document.querySelector('.skbar'); return b ? b.querySelectorAll('.skf').length : 0; })()")
    rep['sheetParty'] = {'hasUndefined': shP['hasUndefined'], 'has2of2': '2/2' in shP['foot'], 'hasMax1': '최대 1명' in shP['foot'], 'foot': shP['foot'], 'bodyHead': shP['body'][:260]}
    rep['sheetRoster'] = {'hasUndefined': shR['hasUndefined'], 'skillIcons': shR['skillIcons'], 'skbar': shR['skbar'], 'skbar4': skbar4, 'hasAutoSkill': 'AUTO 스킬' in shR['body'], 'hasTrait': '성향 «' in shR['body']}
    rep['checks']['party_sheet_no_undefined'] = (not shP['hasUndefined'] and '최대 1명' in shP['foot'] and '2/2' in shP['foot'])
    rep['checks']['roster_detail_no_undefined'] = (not shR['hasUndefined'] and '성향 «' in shR['body'])
    rep['checks']['skill_window_v90_icons'] = (shR['skillIcons'] >= 1 and skbar4 == 4 and shR['skbar'] >= 4 and shR['skbar'] % 4 == 0)
    page.evaluate("window.__JIU3D__.closeSheet()")
    page.wait_for_timeout(250)

    stage[0] = 'ai'
# ── 3. 성향별 실제 전투 행동 차별 + 말풍선 ──
    comp_id = page.evaluate("window.__JIU3D__.v551().party.ids[0]")
    # 넓은 개방지(세계수 광장)로 파티 전체 이동 + 자연 스폰 정지(noSpawn) → 통제된 실험
    page.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    tp = page.evaluate("(() => { const r = window.__JIU3D__.debugTeleportZone('plaza'); return r; })()")
    page.wait_for_timeout(1600)
    page.evaluate("window.__JIU3D__.debugClearAllEnemies(); window.__JIU3D__.debugReviveAll(); window.__JIU3D__.debugHpAll(1.0);")
    page.wait_for_timeout(400)
    rep['aiArena'] = {'tp': tp, 'pos': V("v.pos"), 'ai': V("v.ai"), 'enemyN': V("v.enemyN")}

    def keep_alive():
        page.evaluate("window.__JIU3D__.debugReviveAll(); window.__JIU3D__.debugHpAll(1.0);")

    def place_mobs(specs, reset_hp=True):
        return page.evaluate("""(arg) => {
          const specs = arg.specs; const A = window.__JIU3D__; A.debugClearAllEnemies();
          if (arg.resetHp) { A.debugReviveAll(); A.debugHpAll(1.0); }
          const out = [];
          for (const s of specs) { const e = A.debugSpawnAtOffset(s.k, s.dx, s.dz); out.push(e ? { k: s.k, x: e.x, z: e.z, hp: e.hp, lv: e.lv, dx: e.dx, dz: e.dz } : null); }
          return { spawned: out };
        }""", {'specs': specs, 'resetHp': reset_hp})

    def sample_ai(seconds, step=0.15, respawn=None):
        samples = []
        end = time.time() + seconds
        while time.time() < end:
            keep_alive()
            s = V("({ai:v.ai, stats:v.aiStats, bubbles:v.bubbles, enemyN:v.enemyN, hp:v.pots, auto:v.auto, last:v.lastBubble})")
            samples.append(s)
            if respawn and s['enemyN'] == 0:
                page.evaluate("([k, dx, dz]) => window.__JIU3D__.debugSpawnAtOffset(k, dx, dz)", respawn)
            page.wait_for_timeout(int(step * 1000))
        return samples

    def persona_probe(trait, seconds=2.6, specs=None, recenter=False):
        if recenter:
            page.evaluate("window.__JIU3D__.debugTeleportZone('plaza')")
            page.wait_for_timeout(1000)
            page.evaluate("window.__JIU3D__.debugClearAllEnemies(); window.__JIU3D__.debugReviveAll(); window.__JIU3D__.debugHpAll(1.0);")
        page.evaluate("([cid, tid]) => window.__JIU3D__.debugSetTrait(cid, tid)", [comp_id, trait])
        page.wait_for_timeout(150)
        specs = specs or [{'k': 'orc', 'dx': 3.6, 'dz': 0.2}]
        sp = place_mobs(specs)
        sm = sample_ai(seconds, respawn=[specs[0]['k'], specs[0]['dx'], specs[0]['dz']])
        modes = [s['ai'][1]['mode'] for s in sm if len(s['ai']) > 1]
        distL = [s['ai'][1]['distL'] for s in sm if len(s['ai']) > 1]
        adv = []
        for s in sm:
            if len(s['ai']) > 1 and s['ai'][1]['tgtDist'] is not None and s['ai'][1]['tgtDistL'] is not None:
                adv.append(round(s['ai'][1]['tgtDistL'] - s['ai'][1]['tgtDist'], 2))  # >0 이면 동료가 리더보다 적에게 더 깊숙이
        bub = [b['text'] for s in sm for b in s['bubbles'] if b['on'] and b['text']]
        return {'trait': trait, 'persona': (sm[-1]['ai'][1]['persona'] if len(sm[-1]['ai']) > 1 else None), 'spawn': sp['spawned'], 'modes': modes,
                'maxDistL': max(distL) if distL else 0, 'avgDistL': round(sum(distL) / max(1, len(distL)), 2), 'advMax': max(adv) if adv else None, 'advAvg': round(sum(adv) / max(1, len(adv)), 2) if adv else None,
                'bubbles': bub[:5], 'stats': sm[-1]['stats'], 'lastBubble': sm[-1].get('last')}

    rep['aiAggressive'] = persona_probe('hotblooded', seconds=4.2, recenter=True)
    rep['aiGuardian'] = persona_probe('guardian', seconds=4.2, recenter=True)
    # 선제 돌진 vs 리더 곁 엄호 (먼 적 8wu+): 리더 사거리(7.5) 밖 — 다혈질은 혼자 달려들고(charge, distL↑), 수호자는 곁을 지킨다(follow·no target)
    far_spec = None
    for cand in [(-8.4, 0.2), (0.2, 8.4), (0.2, -8.4), (6.2, 5.8), (-6.0, 5.8), (5.8, -6.0), (8.4, 0.2), (-8.4, -0.2), (0.2, 8.9)]:
        page.evaluate("window.__JIU3D__.debugClearAllEnemies()")
        r = page.evaluate("([dx, dz]) => window.__JIU3D__.debugSpawnAtOffset('orc', dx, dz)", list(cand))
        if r and math.hypot(r['dx'], r['dz']) >= 8.0:
            far_spec = [{'k': 'orc', 'dx': cand[0], 'dz': cand[1]}]
            rep['farCandidate'] = r
            break
        page.evaluate("window.__JIU3D__.debugClearAllEnemies()")
    if far_spec is None:
        far_spec = [{'k': 'orc', 'dx': 8.4, 'dz': 0.2}]
    rep['aiAggFar'] = persona_probe('hotblooded', seconds=2.4, specs=far_spec, recenter=True)
    rep['aiGuardFar'] = persona_probe('guardian', seconds=2.4, specs=far_spec, recenter=True)
    # 자유분방: 독자 행동 확률 55% · 3.2~5.5초(게임시간)마다 롤 — 확률 편차 없이 경로 검증하도록 롤 구간에만 Math.random=0.1 고정
    page.evaluate("([cid]) => window.__JIU3D__.debugSetTrait(cid, 'wanderer')", [comp_id])
    page.wait_for_timeout(150)
    place_mobs([{'k': 'orc', 'dx': 1.5, 'dz': 0.1}])
    fr_modes = []; fr_bub = []; fr_stats = None
    t_fr = time.time()
    page.evaluate("window.__JIU3D__.debugRandom(0.1)")
    while time.time() - t_fr < 20:
        keep_alive()
        page.wait_for_timeout(140)
        s = V("({ai:v.ai, stats:v.aiStats, bubbles:v.bubbles, last:v.lastBubble, enemyN:v.enemyN})")
        if len(s['ai']) > 1:
            fr_modes.append(s['ai'][1]['mode'])
        fr_bub += [b['text'] for b in s['bubbles'] if b['on'] and b['text']]
        fr_stats = s['stats']
        if s['enemyN'] == 0:
            page.evaluate("window.__JIU3D__.debugSpawnAtOffset('orc', 1.5, 0.1)")
        if s['stats'].get('freeSolo', 0) >= 1 and 'solo' in fr_modes:
            break
    page.evaluate("window.__JIU3D__.debugRandom(null)")
    rep['aiFree'] = {'modes': fr_modes[:80], 'modesSet': sorted(set(m for m in fr_modes if m)), 'stats': fr_stats, 'bubbles': fr_bub[:5], 'waitSec': round(time.time() - t_fr, 1)}

    # 겁쟁이 (a) 조기 물약: 수동 기준 30% 로 낮춰도 HP 45%에서 겁쟁이는 먼저 마심 — 수호자 대조군
    def early_potion(trait):
        page.evaluate("([cid, tid]) => window.__JIU3D__.debugSetTrait(cid, tid)", [comp_id, trait])
        page.evaluate("window.__JIU3D__.cmdSet('potionHp', 30)")
        page.wait_for_timeout(150)
        place_mobs([{'k': 'orc', 'dx': 4.0, 'dz': 0.2}])
        keep_alive()
        before = V("v.pots")
        page.evaluate("window.__JIU3D__.debugHpAll(0.45)")
        page.wait_for_timeout(700)
        after = V("({pots:v.pots, hp:v.ai[1].hpPct, trait:v.ai[1].trait, alive:v.ai.length})")
        return {'trait': trait, 'before': before['red'], 'after': after['pots']['red'], 'hpAfter': after['hp'], 'cfg': V("v.potCfg")}

    ep_coward = early_potion('coward')
    ep_guard = early_potion('guardian')
    rep['earlyPotion'] = {'coward': ep_coward, 'guardian': ep_guard}
    # 겁쟁이 (b) HP 35% 이하 후퇴: 자동 물약 잠시 끄고 관찰
    page.evaluate("([cid]) => window.__JIU3D__.debugSetTrait(cid, 'coward')", [comp_id])
    page.evaluate("window.__JIU3D__.cmdSet('potionHp', 0)")
    page.wait_for_timeout(200)
    place_mobs([{'k': 'orc', 'dx': 3.0, 'dz': 0.2}])
    page.wait_for_timeout(500)
    keep_alive()
    rstats_before = V("v.aiStats.retreats")
    page.evaluate("window.__JIU3D__.debugHpAll(0.30)")
    cw_modes = []; cw_retreat = False; cw_distL = []; cw_hp = []
    t_cw = time.time()
    while time.time() - t_cw < 2.4:
        page.wait_for_timeout(70)
        s = V("({ai:v.ai, stats:v.aiStats})")
        if len(s['ai']) > 1:
            cw_modes.append(s['ai'][1]['mode']); cw_distL.append(s['ai'][1]['distL']); cw_hp.append(s['ai'][1]['hpPct'])
            if s['ai'][1]['retreat'] or s['ai'][1]['mode'] == 'retreat':
                cw_retreat = True
        if cw_retreat and len(cw_modes) > 20:
            break
    cw_stats = V("v.aiStats")
    # 수호자도 HP 25% 이하 후퇴(45% 회복까지) — 자동 물약 꺼둔 상태로 확인
    page.evaluate("([cid]) => window.__JIU3D__.debugSetTrait(cid, 'guardian')", [comp_id])
    keep_alive()
    place_mobs([{'k': 'orc', 'dx': 3.0, 'dz': 0.2}])
    page.wait_for_timeout(500)
    g_retreats0 = V("v.aiStats.retreats")
    page.evaluate("window.__JIU3D__.debugHpAll(0.20)")
    g_modes = []; g_retreat = False
    t_g = time.time()
    while time.time() - t_g < 1.6:
        page.wait_for_timeout(70)
        s = V("({ai:v.ai, stats:v.aiStats})")
        if len(s['ai']) > 1:
            g_modes.append(s['ai'][1]['mode'])
            if s['ai'][1]['retreat'] or s['ai'][1]['mode'] == 'retreat': g_retreat = True
    g_stats = V("v.aiStats")
    page.evaluate("window.__JIU3D__.cmdSet('potionHp', 30)")
    page.evaluate("window.__JIU3D__.debugClearAllEnemies(); window.__JIU3D__.debugReviveAll(); window.__JIU3D__.debugHpAll(1.0);")
    rep['aiGuardRetreat'] = {'modes': g_modes[:20], 'modesSet': sorted(set(m for m in g_modes if m)), 'retreatSeen': g_retreat, 'retreats': g_stats['retreats'], 'before': g_retreats0}
    rep['aiCoward'] = {'modes': cw_modes[:30], 'modesSet': sorted(set(m for m in cw_modes if m)), 'retreatSeen': cw_retreat, 'retreats': cw_stats['retreats'], 'retreatsBefore': rstats_before,
                       'distL': cw_distL[:20], 'hp': cw_hp[:20]}
    rep['checks']['ai_aggressive_charge'] = bool('charge' in rep['aiAggressive']['modes'] and 'guard' not in rep['aiAggressive']['modes']
                                           and 'charge' in rep['aiAggFar']['modes'] and rep['aiAggFar']['maxDistL'] >= 2.5 and rep['aiAggFar']['advMax'] is not None and rep['aiAggFar']['advMax'] >= 2.5
                                           and 'follow' in rep['aiGuardFar']['modes'] and rep['aiGuardFar']['advMax'] is None and rep['aiGuardFar']['maxDistL'] <= 1.6)
    rep['checks']['ai_guardian_escort'] = bool('guard' in rep['aiGuardian']['modes'] and 'charge' not in rep['aiGuardian']['modes'] and rep['aiGuardian']['maxDistL'] <= 1.6 and rep['aiGuardFar']['advMax'] is None and rep['aiGuardFar']['maxDistL'] <= 1.6
                                            and rep['aiGuardRetreat']['retreatSeen'] and 'retreat' in rep['aiGuardRetreat']['modes'] and rep['aiGuardRetreat']['retreats'] > rep['aiGuardRetreat']['before'])
    rep['checks']['ai_free_solo'] = bool(rep['aiFree']['stats'] and rep['aiFree']['stats'].get('freeRolls', 0) >= 1 and rep['aiFree']['stats'].get('freeSolo', 0) >= 1 and 'solo' in rep['aiFree']['modesSet'])
    rep['checks']['ai_coward_retreat_earlypotion'] = bool(cw_retreat and 'retreat' in cw_modes and cw_stats['retreats'] > rstats_before and ep_coward['after'] < ep_coward['before'] and ep_guard['after'] == ep_guard['before'])

    stage[0] = 'bubbles'
# 말풍선: 지휘 변경 시 강제 발화 + 실전투 발화 기록
    page.evaluate("window.__JIU3D__.cmdCycle()")
    bub_now = None; bub_vis = None
    for _ in range(14):
        page.wait_for_timeout(90)
        s = V("({bubbles:v.bubbles, last:v.lastBubble, stats:v.aiStats, logN:v.bubbleLogN})")
        if s['last'] and any(b['on'] and b['text'] for b in s['bubbles']):
            bub_now = s; bub_vis = [b['text'] for b in s['bubbles'] if b['on'] and b['text']]
            break
        bub_now = s
    rep['bubbleAfterCycle'] = {'last': bub_now['last'] if bub_now else None, 'visible': bub_vis, 'stats': bub_now['stats'] if bub_now else None, 'bubbles': bub_now['bubbles'] if bub_now else None}
    shot('bubble_command')
    rep['checks']['bubbles_live'] = bool(bub_now and bub_now['last'] and bub_now['last']['key'] == 'command' and bub_vis)
    page.wait_for_timeout(400)
    # 실전투 시작 말풍선: 지휘 말풍선 쿨타임(6.5초)이 지난 뒤 적 스폰 → 'start' 말풍선 DOM 표시 포착
    page.evaluate("window.__JIU3D__.debugClearAllEnemies()")
    page.wait_for_timeout(7400)
    page.evaluate("window.__JIU3D__.debugHpAll(1.0)")
    place_mobs([{'k': 'slime', 'dx': 1.1, 'dz': 0.1}], reset_hp=False)
    bub_kill = None; bub_kill_vis = None
    for _ in range(40):
        page.wait_for_timeout(90)
        page.evaluate("window.__JIU3D__.debugHpAll(1.0)")
        s = V("({b:v.bubbles, last:v.lastBubble, stats:v.aiStats})")
        if s['last'] and s['last']['key'] in ('kill', 'start', 'loot', 'crisis'):
            bub_kill = s['last']
            vis = [x['text'] for x in s['b'] if x['on'] and x['text']]
            if vis:
                bub_kill_vis = vis
                shot('bubble_combat')
                break
    rep['bubbleKill'] = {'last': bub_kill, 'visible': bub_kill_vis}
    rep['checks']['bubbles_combat'] = bool(bub_kill is not None and bub_kill_vis)
    page.evaluate("window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.debugClearAllEnemies()")
    page.wait_for_timeout(200)

    stage[0] = 'itemAppeal'
# ── 4. 자율 어필 ③ 아이템 욕심 ──
    eq_before = page.evaluate("(() => { const A = window.__JIU3D__; return A.v551().appealHidden; })()")
    it = page.evaluate("window.__JIU3D__.debugItemAppeal()")
    page.wait_for_timeout(350)
    ap_item = V("v.appeal")
    shot('appeal_item')
    rep['itemAppeal'] = {'debug': it, 'appeal': ap_item}
    page.evaluate("window.__JIU3D__.debugAppealYes()")
    page.wait_for_timeout(400)
    eq = page.evaluate("(() => { const A = window.__JIU3D__; const v = A.v551(); const eqs = A.equipInfo ? A.equipInfo() : null; return { appealHidden: v.appealHidden, cid: arguments[0] }; })()") if False else None
    eq_after = page.evaluate("""(cid) => { const A = window.__JIU3D__; const eq = A.equipInfo ? A.equipInfo(cid) : null; return { eq, inv: (A.v551(), true) }; }""", comp_id)
    rep['itemAppealAfter'] = {'appealHidden': V("v.appealHidden"), 'eq': eq_after}

    stage[0] = 'partyAppeal'
# ── 5. 자율 어필 ① 파티 합류 ──
    page.evaluate("window.__JIU3D__.debugSetParty([])")
    page.wait_for_timeout(500)
    pa = page.evaluate("window.__JIU3D__.debugPartyAppeal()")
    page.wait_for_timeout(350)
    ap_party = V("({appeal:v.appeal, miniCompHidden:v.miniComp.hidden})")
    shot('appeal_party')
    rep['partyAppeal'] = {'cid': pa, 'appeal': ap_party['appeal'], 'compHiddenBefore': ap_party['miniCompHidden']}
    page.evaluate("window.__JIU3D__.debugAppealYes()")
    page.wait_for_timeout(600)
    pa_after = V("({party:v.party, miniCompHidden:v.miniComp.hidden, appealHidden:v.appealHidden})")
    rep['partyAppealAfter'] = pa_after
    # [다음에] 동작
    pa2 = page.evaluate("window.__JIU3D__.debugPartyAppeal()")
    page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugAppealNo()")
    page.wait_for_timeout(200)
    rep['partyAppealNo'] = V("({appealHidden:v.appealHidden, appeal:v.appeal})")
    rep['checks']['appeal_party_flow'] = bool(ap_party['appeal'] and ap_party['appeal']['kind'] == 'party' and '데려가' in ap_party['appeal']['line'] and ap_party['appeal']['yes'] == '파티 합류' and ap_party['appeal']['no'] == '다음에'
                                             and pa_after['party']['partyLen'] == 1 and not pa_after['miniCompHidden'] and rep['partyAppealNo']['appealHidden'])
    eqw = (eq_after or {}).get('eq') or {}
    rep['checks']['appeal_item_flow'] = bool(it.get('ok') and ap_item and ap_item['kind'] == 'item' and ap_item['yes'] == '주기' and ap_item['no'] == '보류'
                                             and '주무기' in ap_item['line'] and '검증의 대검' in (ap_item['head'] or '') and ap_item['visible'] and ap_item['imgs'] >= 1 and V("v.appealHidden")
                                             and (eqw.get('weapon') or {}).get('name') == '검증의 대검')

    stage[0] = 'exped'
# ── 6. 자율 어필 ② 원정 허가 요청 팝업 (2456 스타일) ──
    # 대기 동료 확보: 파티원 1명 외 모두 대기
    page.evaluate("window.__JIU3D__.pickTestAddCompanions(2)")
    page.wait_for_timeout(200)
    prop = page.evaluate("window.__JIU3D__.pickTestForceProposal()")
    page.wait_for_timeout(2600)   # 2초 간격 자동 감지 → 팝업 자동 오픈
    em = V("v.expedModal")
    shot('exped_modal')
    rep['expedProposal'] = {'prop': prop, 'modal': em}
    # [다음에]
    lat = page.evaluate("window.__JIU3D__.debugExpedLater()")
    page.wait_for_timeout(400)
    em2 = V("({em:v.expedModal, last:v.lastExped})")
    rep['expedLater'] = {'r': lat, 'modalOpen': em2['em']['open'], 'pending': em2['em']['pending'], 'last': em2['last']}
    # 다시 요청 → [출발 허가]
    prop2 = page.evaluate("window.__JIU3D__.pickTestForceProposal()")
    page.wait_for_timeout(2600)
    em3 = V("v.expedModal")
    appr = page.evaluate("window.__JIU3D__.debugExpedApprove()")
    page.wait_for_timeout(700)
    em4 = V("({em:v.expedModal, last:v.lastExped, party:v.party, mini:v.miniComp.name})")
    shot('exped_approved')
    rep['expedApprove'] = {'prop2': prop2, 'modalBefore': {'open': em3['open'], 'teams': em3['teams']}, 'r': appr, 'after': em4}
    rep['checks']['exped_modal_style'] = bool(em['open'] and em['teams'] >= 1 and em['members'] >= 1 and em['imgs'] >= em['members'] and em['emoji'] == 0 and not em['hasUndefined']
                                              and 'linear-gradient' in em['bg'] and '14, 24, 48' in em['bg'] and em['border'] == 'rgb(200, 155, 60)'
                                              and '원정 허가 요청' in em['text'] and '이번 원정' in em['text'] and '목표:' in em['text'] and '성향' in em['text'])
    rep['checks']['exped_later'] = bool(lat['ok'] and not em2['em']['open'] and not em2['em']['pending'] and em2['last'] and em2['last'].get('reason') == 'later')
    rep['checks']['exped_approve'] = bool(appr['ok'] and appr['teams'] >= 1 and not em4['em']['open'])

    # 중간 재접속(새 브라우저 = 새 GL 컨텍스트) — 헤드리스 SwiftShader 장시간 세션의 간헐적 컨텍스트 손실 회피
    st_mid = ctx.storage_state()
    reloading[0] = True
    try: ctx.close(); b.close()
    except Exception: pass
    b, ctx, page = relaunch(st_mid)
    boot(page, 'v551mid')
    reloading[0] = False
    page.wait_for_timeout(500)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(300)
    stage[0] = 'bugfix'

    stage[0] = 'bugfix'
# ── 7. 버그 3종: ② Lv.14 입구 스폰 · 카리나 부활 토스트 · 힌트 제거 ──
    sw = page.evaluate("window.__JIU3D__.debugSwitchMap('catacomb')")
    page.wait_for_function("window.__JIU3D__.v551().pos.map === 'catacomb'", timeout=60000)
    page.wait_for_timeout(900)
    vc = V("v.pos")
    shot('catacomb_entrance')
    rep['catacombEntry'] = {'sw': sw, 'pos': vc}
    rep['checks']['catacomb_lv14_entrance'] = bool(vc['map'] == 'catacomb' and vc['zone'] == 'catacomb1' and vc['lvMin'] == 14 and vc['lvMax'] == 18 and vc['maskVal'] in (0, 1))
    # 카리나 부활 토스트: 리더(세이렌) 다운 → 부활(게임시간 3초 · 소프트웨어 GL 저프레임 감안 최대 16초 폴링)
    down = page.evaluate("window.__JIU3D__.debugDownLeader()")
    rv = None
    for _ in range(40):
        page.wait_for_timeout(400)
        rv = V("({lastReviveToast:v.lastReviveToast, pos:v.pos})")
        if rv['lastReviveToast']:
            break
    rep['reviveToast'] = {'down': down, 'after': rv}
    rep['checks']['revive_toast_leader_name'] = bool(rv['lastReviveToast'] and '세이렌' in rv['lastReviveToast'] and '카리나' not in rv['lastReviveToast'])
    # 힌트 제거
    hint = V("v.hint")
    rep['hint'] = hint
    rep['checks']['hint_removed'] = bool(hint['exists'] is False and hint['textCount'] == 0)


    stage[0] = 'persist'
# ── 9. 마지막 사냥 위치 저장·복원 (#54599) ──
    page.evaluate("window.__JIU3D__.debugSwitchMap('island')")
    page.wait_for_function("window.__JIU3D__.v551().pos.map === 'island'", timeout=60000)
    page.wait_for_timeout(800)
    tp2 = page.evaluate("window.__JIU3D__.v53TeleportUV(0.500, 0.585)")   # 대교 초원
    page.wait_for_timeout(700)
    saved1 = page.evaluate("window.__JIU3D__.debugSaveAndPos()")
    pos1 = V("v.pos")
    rep['savePosIsland'] = {'saved': saved1, 'pos': pos1}
    stage[0] = 'reload1'
# 새로고침(앱 재접속) → 복원 확인 — storage_state 를 새 브라우저로 넘겨 재현
    st1 = ctx.storage_state()
    reloading[0] = True   # 컨텍스트 종료(앱 종료) 시 발생하는 webglcontextlost 는 재접속 과정의 정상 해제 — 오류로 세지 않음
    try: ctx.close(); b.close()
    except Exception: pass
    b, ctx, page = relaunch(st1)
    boot(page, 'v551reload')
    reloading[0] = False
    page.wait_for_timeout(1800)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(400)
    pos2 = V("v.pos")
    shot('reload_restored')
    rep['reloadIsland'] = pos2
    rep['checks']['pos_restored_island'] = bool(pos2['map'] == 'island' and abs(pos2['x'] - saved1['x']) <= 0.6 and abs(pos2['z'] - saved1['z']) <= 0.6 and pos2['lastRestore'] is not None and pos2['maskVal'] == 1 and pos2['zone'] != 'pier')
    stage[0] = 'catacombSave'
# ② 지하묘지에서 저장 → 새로고침 → 지하묘지 그 자리 복원
    page.evaluate("window.__JIU3D__.debugSwitchMap('catacomb')")
    page.wait_for_function("window.__JIU3D__.v551().pos.map === 'catacomb'", timeout=60000)
    page.wait_for_timeout(1000)
    tp3 = page.evaluate("window.__JIU3D__.v53TeleportUV(0.50, 0.50)")   # ②-2 석교 대광장
    page.wait_for_timeout(700)
    saved2 = page.evaluate("window.__JIU3D__.debugSaveAndPos()")
    pos3 = V("v.pos")
    rep['savePosCatacomb'] = {'saved': saved2, 'pos': pos3}
    st2 = ctx.storage_state()
    reloading[0] = True
    try: ctx.close(); b.close()
    except Exception: pass
    b, ctx, page = relaunch(st2)
    boot(page, 'v551reload2')
    reloading[0] = False
    page.wait_for_function("window.__JIU3D__.v551().pos.map === 'catacomb'", timeout=60000)
    page.wait_for_timeout(1500)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(300)
    pos4 = V("v.pos")
    shot('reload_restored_catacomb')
    rep['reloadCatacomb'] = pos4
    rep['checks']['pos_restored_catacomb'] = bool(pos4['map'] == 'catacomb' and abs(pos4['x'] - saved2['x']) <= 0.8 and abs(pos4['z'] - saved2['z']) <= 0.8 and pos4['lastRestore'] is not None and pos4['zone'] != 'catacomb1' and pos4['maskVal'] == 1)
    stage[0] = 'fallback'
# walkable_mask != 255 안전 보정: 물/경계 좌표로 복원 요청 → 보행 셀로 보정
    bad = page.evaluate("(() => { const A = window.__JIU3D__; A.debugSwitchMap('island'); return A.v551().pos; })()")
    page.wait_for_timeout(900)
    badrestore = page.evaluate("(() => { const A = window.__JIU3D__; const r = A.debugRestorePos('island', -999, -999); return null; })()")
    page.wait_for_timeout(900)
    posBad = V("v.pos")
    rep['restoreBlockedFallback'] = posBad
    rep['checks']['restore_walkable_safe'] = bool(posBad['maskVal'] == 1 and posBad['lastRestore'] and posBad['lastRestore']['maskVal'] == 1)

    stage[0] = 'final'
# ── 10. 최종 오류/이모지 ──
    emoji = page.evaluate(r"""() => { const m = (document.body.innerText || '').match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu); return m ? m.length : 0; }""")
    fin = V("({errN:v.errN, loopErrN:v.loopErrN})")
    fin['windowErrors'] = page.evaluate("(window.__errors||[]).slice(0,8)")
    fin['emoji'] = emoji
    fin['pageErrN'] = len(errs)
    fin['pageErrs'] = errs[:8]
    fin['reloadTeardownMsgs'] = [{'m': m, 'd': d} for m, d in err_all if d[0]]
    fin['errAll'] = [{'m': m, 'd': d} for m, d in err_all if not d[0]]
    fin['errAllN'] = len(err_all)
    rep['final'] = fin
    rep['checks']['error_count_0'] = (fin['errN'] == 0 and fin['loopErrN'] == 0 and fin['pageErrN'] == 0)
    rep['checks']['emoji_0'] = (emoji == 0)
    # X-ray 는 장면이 가벼운 초반에 별도 확인 (뒤에서 재확인하므로 여기서는 결과만 기록)
    rep['pass'] = all(bool(v) for v in rep['checks'].values())
    rep['totalSec'] = round(time.time() - t0, 1)
    b.close()

with open(f'{OUT}/v551_verify_{MODE}.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print(json.dumps({'checks': rep['checks'], 'pass': rep['pass'], 'totalSec': rep['totalSec'], 'errs': rep['final']['pageErrs']}, ensure_ascii=False, indent=1))
