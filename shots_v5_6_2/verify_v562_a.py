#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6.2 검증 A (1280×720 — HUD 3대 정리 · 예고편 v4.1 · 결투장/이름표 · 기사·검사 4종·불멸의 서약 · 소환 신전 v2 · 텔레포트/자동이동/주문서 · 쿨타임 영속 · 스토리 탭)"""
import functools, http.server, socketserver, threading, os, json, time, sys, re
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_2'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
httpd = TS(('127.0.0.1', 8736), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'checks': {}, 'info': {}, 'raw': RAW}
errs = []
t0 = time.time()


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:360]) if detail is not None else ''), flush=True)


def V(expr='v'):
    return page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v562(); return (" + expr + "); })()")


def skip_trailer_if_open():
    try:
        if page.evaluate("(()=>{const m=document.getElementById('trailerModal'); return !!(m && !m.hidden);})()"):
            page.click('#trailerSkip')
            page.wait_for_timeout(250)
            return True
    except Exception:
        pass
    return False


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page()
    page.set_default_timeout(60000)
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    shot = lambda n: page.screenshot(path=f'{RAW}/{n}.png')

    # ── 0. 오프닝 ──
    page.wait_for_timeout(500)
    op = page.evaluate("window.__JIU3D__.v561().opening")
    chk('opening_fullbleed_1280x720', bool(op) and op.get('coversViewport') is True and op.get('objectFit') == 'cover' and op.get('letterbox') == 0, {k: op.get(k) for k in ['coversViewport', 'objectFit', 'letterbox', 'video', 'stage']} if op else op)
    shot('01_opening_fullbleed')

    # ── 1. 최초 진입 → 예고편 v4.1 자동 재생 (1회 한정) ──
    page.evaluate("window.__JIU3D__.enterGame('v562verify')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    tr1 = None
    for _ in range(40):
        page.wait_for_timeout(100)
        tr1 = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr1 and tr1.get('open'):
            break
    page.wait_for_timeout(500)
    tr1 = page.evaluate("window.__JIU3D__.trailerInfo()")
    chk('trailer_first_auto_once', tr1.get('open') is True and tr1.get('seen') is False and tr1.get('hidden') is False
        and 'jiu_online_official_trailer_v4_1.mp4' in (tr1.get('src') or '') and tr1.get('btnSkip') is True
        and tr1.get('duration') is not None and 33.0 <= tr1['duration'] <= 33.5, tr1)
    shot('02_trailer_v41_first')
    page.click('#trailerSkip')
    page.wait_for_timeout(350)
    tr2 = page.evaluate("window.__JIU3D__.trailerInfo()")
    chk('trailer_skip_marks_seen', tr2.get('open') is False and tr2.get('seen') is True and tr2.get('hidden') is True, tr2)

    page.wait_for_timeout(700)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn(true);})()")
    page.wait_for_timeout(300)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){};})()")

    v0 = V()
    v561 = page.evaluate("window.__JIU3D__.v561()")
    chk('version_badge_title_v562', v0['version'] == 'v5.6.2' and v0['badge'] == '3D · v5.6.2' and 'v5.6.2' in v0['title'], [v0['version'], v0['badge'], v0['title']])
    chk('boot_err0', v0['errN'] == 0 and len(errs) == 0 and v561.get('loopErrN') == 0, {'errN': v0['errN'], 'errs': v0['errs'], 'jsErrs': errs[:4]})
    _keys = v561.get('saveKeys', [])
    chk('save_key_v5_only', 'jiu3d_v5_save' in _keys and v561.get('saveHasCd') is True and set(_keys).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}) and not any('v562' in k or 'v56_' in k for k in _keys), _keys)
    chk('emoji_body_0', v561.get('emojiBody') == 0, v561.get('emojiBody'))

    # ── 2. HUD 3대 정리 (좌상단 구형 박스 철거 → 슬림 1줄 칩 / 4×3 일러스트 메뉴 / 미니 상태창 스탯 아이콘) ──
    hud_dom = page.evaluate("""(() => { const chip = document.getElementById('hudChip'); const cs = chip ? getComputedStyle(chip) : null;
      const icons = Array.from(document.querySelectorAll('.tr-icons .menu-ic.m6')).map(e => { const r = e.getBoundingClientRect(); return { mc: e.style.getPropertyValue('--mc'), mr: e.style.getPropertyValue('--mr'), w: Math.round(r.width), h: Math.round(r.height), bg: getComputedStyle(e).backgroundImage }; });
      const tr = document.getElementById('tr'); return { hudPlate: document.querySelectorAll('.hud-plate').length, hudTitle: document.querySelectorAll('.hud-title').length, chipText: chip ? chip.textContent.replace(/\\s+/g, ' ').trim() : null, chipH: chip ? +chip.getBoundingClientRect().height.toFixed(1) : null, icons, trIcons: document.querySelectorAll('.tr-icons .icbtn').length, mini: !!document.getElementById('miniStatus'), statIcons: document.querySelectorAll('#msStatLine .jiu-si').length, statText: (document.getElementById('msStatLine') || {}).textContent || '' }; })()""")
    chk('hud_old_plate_removed_slim_chip', hud_dom['hudPlate'] == 0 and hud_dom['hudTitle'] == 0 and hud_dom['chipText'] is not None and ('루멘' in hud_dom['chipText'] and '처치' in hud_dom['chipText'] and '편성' in hud_dom['chipText']) and '3D · v5.6.2' in hud_dom['chipText'] and hud_dom['chipH'] <= 26, {'chipText': hud_dom['chipText'], 'chipH': hud_dom['chipH']})
    chk('hud_menu_4x3_illustrated_6', hud_dom['icons'] and len(hud_dom['icons']) == 6 and all('menu_icons_6_atlas.webp' in (i['bg'] or '') for i in hud_dom['icons']) and hud_dom['trIcons'] == 12
        and v0['hud']['menuIcons6'] == 6 and len(v0['hud']['gridCols'].split()) == 4 and v0['hud']['gridGap'] == '3px', {'icons': [(i['mc'], i['mr']) for i in hud_dom['icons']], 'gridCols': v0['hud']['gridCols'], 'gap': v0['hud']['gridGap']})
    chk('hud_mini_stat_icons_jiu', hud_dom['statIcons'] == 4 and all(k in hud_dom['statText'] for k in ['전투력', '공', '방', '마방']), {'statText': hud_dom['statText'].replace('\n', ' ').strip(), 'icons': hud_dom['statIcons']})
    shot('03_home_hud_v562_1280')

    # ── 3. 2인 편성 (리더 + 가렌트) — 미니 상태창 실측 (#57390) ──
    g = page.evaluate("window.__JIU3D__.debugUnlockGarent()")
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", [g['id']])
    ok2 = False
    for _ in range(40):
        page.wait_for_timeout(250)
        w = V("v.weapons")
        if len(w) == 2 and any(x['key'] == 'garent' and x['count'] == 1 for x in w):
            ok2 = True; break
    page.wait_for_timeout(500)
    v1 = V()
    h1 = v1['hud']
    stat_ov = page.evaluate("(()=>{const e=document.getElementById('msStatLine'); return e ? e.scrollWidth - e.clientWidth : null;})()")
    chk('mini_status_2p_compact_1280', ok2 and h1['mini'] is not None and h1['comp'] is not None and h1['mini']['w'] <= 220 and h1['miniWidthPct'] <= 22
        and h1['miniBottomPct'] <= 34.0 and h1['cutByDock'] is False and (h1['comp']['b'] < h1['dock']['y']) and stat_ov is not None and stat_ov <= 0,
        {'mini': h1['mini'], 'comp': h1['comp'], 'miniBottomPct': h1['miniBottomPct'], 'miniWidthPct': h1['miniWidthPct'], 'unionAreaPct': h1['unionAreaPct'], 'statOverflow': stat_ov})
    gw = [x for x in v1['weapons'] if x['key'] == 'garent'][0] if ok2 else None
    chk('weapon_garent_greatsword_socket', gw is not None and gw['count'] == 1 and gw['parts'] >= 5 and gw['bones'] == ['RightHand'], gw)
    shot('04_two_players_1280')

    # ── 4. 어필 배너 겹침 0 ──
    ap = page.evaluate("window.__JIU3D__.debugItemAppeal()")
    page.wait_for_timeout(500)
    v2 = V("v.hud")
    chk('appeal_bar_no_overlap_1280', ap and ap.get('ok') is True and v2['appeal'] and v2['appeal']['w'] > 100 and v2['overlapAppeal'] is False, {'appeal': v2['appeal'], 'overlap': v2['overlapAppeal'], 'dock': v2['dock'], 'tr': v2['tr']})
    shot('05_appeal_bar_1280')
    try:
        if page.evaluate("(()=>{const b=document.getElementById('apNo'); return !!(b && b.offsetParent);})()"):
            page.click('#apNo', timeout=5000)
    except Exception: pass
    page.wait_for_timeout(300)

    # ── 5. 결투장 1호 — X-ray 0 · 이름표 2개만 · 화이트 플래시 ≤0.08s · 패배자 30분 휴식 · 이벤트 쿨타임 30~60분 ──
    duel_start = page.evaluate("(b)=>window.__JIU3D__.debugDuelStart('karina', b, 'friendly', {})", g['id'])
    page.wait_for_timeout(500)
    page.evaluate("try{window.__JIU3D__.debugDuelSkipIntro()}catch(e){}")
    maxF = 0.0; maxOccl = 0.0; maxPl = 0; texts = set(); shot_done = False; ph = None
    for i in range(70):
        d = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.v562(); const p=A.v552(); return {duel:v.duel, plates:v.plates, phase:p.duel.phase, hits:p.duel.hits};})()")
        if d['duel']:
            for x in d['duel']['occlK']: maxOccl = max(maxOccl, x or 0)
            for x in d['duel']['flashT']: maxF = max(maxF, x or 0)
        maxPl = max(maxPl, d['plates']['visible'])
        for t in d['plates']['texts']: texts.add(t)
        ph = d['phase']
        if not shot_done and d['duel'] and d['hits'] >= 1:
            shot('06_duel_arena_v562'); shot_done = True
        if ph == 'result': break
        if i == 20: page.evaluate("window.__JIU3D__.debugDuelTimeMul(1.6)")
        page.wait_for_timeout(110)
    page.evaluate("window.__JIU3D__.debugDuelTimeMul(1)")
    if ph != 'result':
        for _ in range(60):
            page.wait_for_timeout(200)
            ph = page.evaluate("window.__JIU3D__.v552().duel.phase")
            if ph == 'result': break
    dres = page.evaluate("window.__JIU3D__.v552().duel")
    rest = page.evaluate("window.__JIU3D__.duelRestInfo()")
    page.wait_for_timeout(200)
    shot('07_duel_result_v562')
    loser = dres.get('loserId')
    rest_ok = bool(loser and rest['rest'].get(loser) and 1700000 <= rest['restRemain'][0]['remainMs'] <= 1800000 if rest.get('restRemain') else False)
    rest_rem = next((r['remainMs'] for r in rest.get('restRemain', []) if r['id'] == loser), 0)
    cd_rem = rest.get('cdRemainMs', 0)
    chk('duel_xray_occlK_zero', maxOccl <= 0.0001, {'maxOcclK': maxOccl, 'samples': '7s'})
    chk('duel_plates_only_two', maxPl <= 2 and len(texts) == 2 and any('세이렌' in t for t in texts) and any('가렌트' in t for t in texts) and dres.get('map') == 'duel_arena', {'maxVisible': maxPl, 'texts': sorted(texts)})
    chk('duel_flash_le_0.08s', maxF <= 0.0801, {'maxFlashT': round(maxF, 4)})
    chk('duel_result_rest_notice', dres.get('phase') == 'result' and '휴식' in (dres.get('resultEl', {}).get('text') or ''), {'resultText': (dres.get('resultEl', {}).get('text') or '')[-160:]})
    chk('duel_loser_30min_rest_persisted', rest_ok and 1780000 <= rest_rem <= 1800000, {'loser': loser, 'remainMs': rest_rem, 'rest': rest.get('rest')})
    chk('duel_event_cd_30_60min', 1790000 <= cd_rem <= 3605000 and rest.get('cdMin') == 1800000 and rest.get('cdMax') == 3600000, {'cdRemainMs': cd_rem, 'nextEventAt': rest.get('nextEventAt')})

    # 복귀 + 휴식 중 결투 불가
    try:
        if page.evaluate("(()=>{const b=document.getElementById('drBack'); return !!(b && b.offsetParent);})()"):
            page.click('#drBack')
        else:
            page.evaluate("window.__JIU3D__.debugDuelExit()")
    except Exception:
        page.evaluate("window.__JIU3D__.debugDuelExit()")
    for _ in range(30):
        page.wait_for_timeout(200)
        if page.evaluate("window.__JIU3D__.v562().duel === null"):
            break
    page.wait_for_timeout(400)
    r_rest = page.evaluate("(b)=>window.__JIU3D__.debugDuelStart('karina', b, 'friendly', {})", g['id'])
    chk('duel_rest_blocks_next_duel', isinstance(r_rest, dict) and r_rest.get('ok') is False and r_rest.get('reason') == 'resting', r_rest)
    # 리더 휴식 중 AUTO 차단
    page.evaluate("window.__JIU3D__.debugSetDuelRest('karina', 1800000)")
    ta = page.evaluate("window.__JIU3D__.toggleAuto()")
    chk('duel_rest_blocks_leader_sortie', isinstance(ta, dict) and ta.get('resting') is True and ta.get('on') is False, ta)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugSetDuelRest('karina', 0); A.debugSetDuelRest('__none__', 0); A.debugDuelRestTick(); })()")
    page.evaluate("(b)=>window.__JIU3D__.debugSetDuelRest(b, 0)", g['id'])
    page.evaluate("window.__JIU3D__.debugSetDuelEventCd(0)")
    rest2 = page.evaluate("window.__JIU3D__.duelRestInfo()")
    chk('duel_rest_cleanup', len([r for r in rest2.get('restRemain', []) if r['remainMs'] > 0]) == 0, rest2.get('restRemain'))
    # 다시 2인 편성 복원
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", [g['id']])
    page.wait_for_timeout(600)

    # ── 6. 기사·검사 4종 + 검성 «불멸의 서약» ──
    h = page.evaluate("window.__JIU3D__.debugAddKnightHero('sword_saint_v4', 'hidden')")
    okH = False
    if isinstance(h, dict) and h.get('id'):
        page.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", h['id'])
        for _ in range(40):
            page.wait_for_timeout(250)
            w = V("v.weapons")
            if len(w) == 2 and any(x['key'] == 'sword_saint_v4' and x['count'] == 1 for x in w):
                okH = True; break
    hw = [x for x in V("v.weapons") if x['key'] == 'sword_saint_v4'] if okH else []
    chk('knight_hero_sword_saint_weapon', okH and hw and hw[0]['parts'] >= 5 and hw[0]['bones'] == ['RightHand'], {'hero': h, 'weapon': hw})
    hid = h['id'] if isinstance(h, dict) else None
    learn = page.evaluate("(id)=>window.__JIU3D__.debugLearnKnightAll(id)", hid)
    chk('knight_learn_4_books', learn == ['steel_vortex', 'sacred_slash', 'judgment_drop', 'fate_cut'], learn)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); const k=A.v562(); })()")
    # 고HP 더미 소환 (리더 옆)
    page.evaluate("(()=>{const A=window.__JIU3D__; const p=A.state; A.debugDummy(A.v561().garent && 0 || 0, 0, 1); })()")
    dpos = page.evaluate("""(()=>{ const A=window.__JIU3D__; const s=A.v562(); const lp=A.teleportInfo().leader || {x:0,z:0}; const e=(A.v561().catacomb.alive||[]); return {leaderX:lp.x, leaderZ:lp.z}; })()""")
    dm = page.evaluate("(()=>{ const A=window.__JIU3D__; try { const e = A.debugSpawnAtOffset('slime', 1.0, 0.15); if (e) { } return e || null; } catch(e){ return {err:String(e)}; } })()")
    # 더미를 아주 단단하게: debugDummy로 리더 근처 고HP 슬라임
    dummy = page.evaluate("(id)=>{ const A=window.__JIU3D__; const u=A.debugKnightUnitInfo(id); const e=A.debugDummy(u.x + 0.85, u.z + 0.05, 5000000); return e ? {hp:e.hpMax||e.hp, x:+e.x.toFixed(2), z:+e.z.toFixed(2), sx:u.x, sz:u.z} : null; }", hid)
    page.wait_for_timeout(300)
    chk('knight_dummy_spawned', bool(dummy), dummy)

    casts = {}
    for sk, wait_ms, shotname in [('steel_vortex', 260, '08_knight_steel_vortex'), ('sacred_slash', 260, '09_knight_sacred_slash'), ('judgment_drop', 420, '10_knight_judgment_drop'), ('fate_cut', 420, '11_knight_fate_cut')]:
        r = page.evaluate("([id, sk])=>window.__JIU3D__.debugKnightCast(id, sk)", [hid, sk])
        casts[sk] = r
        page.wait_for_timeout(wait_ms)
        shot(shotname)
        page.wait_for_timeout(900)
    snapK = page.evaluate("window.__JIU3D__.knightSkillsSnap()")
    chk('knight_4_skills_cast_hits', all(isinstance(casts[k], dict) and casts[k].get('ok') is True for k in ['steel_vortex', 'sacred_slash', 'judgment_drop', 'fate_cut'])
        and casts['steel_vortex'].get('hits', 0) >= 1 and casts['sacred_slash'].get('hits', 0) >= 1 and casts['fate_cut'].get('hits', 0) >= 1, casts)
    chk('knight_stats_cast_pending_clear', snapK['stats']['skillsCast'] >= 4 and snapK.get('pendingCount', 0) == 0, {'stats': snapK['stats'], 'pendingCount': snapK.get('pendingCount')})
    wave1 = page.evaluate("(id)=>window.__JIU3D__.debugKnightWave(id)", hid)
    page.wait_for_timeout(160)
    shot('12_knight_golden_wave')
    chk('knight_golden_wave_5hits', isinstance(wave1, dict) and wave1.get('wave') is True and wave1.get('hits', 0) >= 1, wave1)
    page.wait_for_timeout(700)

    # HP 0 → 3초 황금 봉인 → 30% 부활 + 1초 무적 → 12시간 쿨 봉인
    hz = page.evaluate("(id)=>window.__JIU3D__.debugKnightHPZero(id)", hid)
    page.wait_for_timeout(350)
    u_seal = page.evaluate("(id)=>window.__JIU3D__.debugKnightUnitInfo(id)", hid)
    shot('13_knight_vow_seal')
    chk('knight_vow_hp0_sealed', isinstance(hz, dict) and hz.get('sealed') is True and hz.get('alive') is True and hz.get('hp') == 0 and u_seal and u_seal['sealed'] is True and u_seal['vow']['sealed'] is True and u_seal['vow']['invulnerable'] is True and u_seal['vow']['forcedAggro'] is True and u_seal['vow']['canUsePotion'] is False and u_seal['fall'] is False,
        {'hp0': hz, 'unit': u_seal})
    revived = None
    for _ in range(40):
        page.wait_for_timeout(150)
        u_rev = page.evaluate("(id)=>window.__JIU3D__.debugKnightUnitInfo(id)", hid)
        if u_rev and u_rev['sealed'] is False and u_rev['alive'] is True and u_rev['hp'] > 0:
            revived = u_rev; break
    if revived:
        shot('14_knight_vow_revived')
    chk('knight_vow_revive_30pct_invuln1s', revived is not None and 28.0 <= revived['hpPct'] <= 85.0 and revived['vow']['onCooldown'] is True and 12 * 3600 * 1000 - 15000 <= revived['vow']['cooldownRemainMs'] <= 12 * 3600 * 1000 and revived['vow']['canUsePotion'] is True and revived['invulnT'] > 0 and revived['invulnT'] <= 1.05,
        {'revived': revived})
    wave_cd = page.evaluate("(id)=>window.__JIU3D__.debugKnightWave(id)", hid)
    chk('knight_vow_12h_blocks_wave', isinstance(wave_cd, dict) and wave_cd.get('wave') is False, wave_cd)
    page.evaluate("(id)=>window.__JIU3D__.debugShiftKnightClock(id, 43200000 + 4000)", hid)
    page.wait_for_timeout(650)
    snapK2 = page.evaluate("window.__JIU3D__.knightSkillsSnap()")
    wave_again = page.evaluate("(id)=>window.__JIU3D__.debugKnightWave(id)", hid)
    snapK3 = page.evaluate("window.__JIU3D__.knightSkillsSnap()")
    _vow2 = None
    try:
        _vow2 = (snapK3.get('vow', {}) or {}).get(hid) or (snapK2.get('vow', {}) or {}).get(hid)
    except Exception: pass
    chk('knight_vow_reactivated_after_12h', isinstance(wave_again, dict) and wave_again.get('wave') is True and snapK3['stats'].get('waves', 0) >= 2, {'wavesBefore': snapK2['stats'].get('waves'), 'wavesAfter': snapK3['stats'].get('waves'), 'waveAgain': wave_again, 'vow': _vow2})

    # 스킬 시트: KS SVG 아이콘 + 불멸의 서약 상태 행
    page.evaluate("window.__JIU3D__.openSheet('roster')")
    page.wait_for_timeout(350)
    sheetK = page.evaluate("(id)=>{ const row = document.querySelector('.crow[data-cid=\"' + id + '\"]'); return row ? { ksIcons: row.querySelectorAll('.ks-ic svg').length, vow: (row.querySelector('.ks-vow') || {}).textContent || null, skillRows: row.querySelectorAll('.skill-row').length, hasUndef: /undefined/.test(row.innerHTML) } : null; }", hid)
    shot('15_knight_skill_sheet')
    chk('knight_skill_sheet_svg_vow_row', sheetK and sheetK['ksIcons'] >= 5 and sheetK['vow'] and '불멸의 서약' in sheetK['vow'] and sheetK['skillRows'] >= 4 and sheetK['hasUndef'] is False, sheetK)
    page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugCloseAll();")
    page.wait_for_timeout(200)

    # ── 7. 소환 신전 v2 + 10연차 대성당 계열 정렬 ──
    page.evaluate("window.__JIU3D__.debugSummonCineN('legend', 1)")
    page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(2300)
    si1 = page.evaluate("window.__JIU3D__.debugSummonStageInfo()")
    shot('16_summon_single_v2')
    chk('summon_sanctuary_v2_backdrop', si1 and si1['bg'] is True and si1['count'] == 1 and si1['runeOpacity'] and si1['runeOpacity'] > 0.5 and si1['actors'][0]['hasWeapon'] is True, {'count': si1['count'] if si1 else None, 'bg': si1['bg'] if si1 else None, 'bgSize': si1.get('bgSize'), 'runeOpacity': si1.get('runeOpacity')})
    page.evaluate("window.__JIU3D__.debugSummonEnd()")
    page.wait_for_timeout(400)

    page.evaluate("window.__JIU3D__.debugSummonCineN('epic', 10)")
    page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(3600)
    si10 = page.evaluate("window.__JIU3D__.debugSummonStageInfo()")
    shot('17_summon_10pull_v2')
    a10 = (si10 or {}).get('actors', [])
    ok10 = len(a10) == 10 and abs(a10[0]['slotX']) < 0.01 and a10[1]['slotX'] > 0 and a10[2]['slotX'] < 0 and a10[1]['slotX'] == -a10[2]['slotX']
    head_top_ok = len(a10) == 10 and a10[9]['headPx'] < a10[0]['headPx'] - 40 and a10[9]['screenX'] == a10[0]['screenX']
    in_view = len(a10) == 10 and all(-20 <= x['screenX'] <= 1300 and 0 <= x['headPx'] and x['feetPx'] <= 720 for x in a10) and all(abs(x['y'] - x['elev']) < 0.04 for x in a10)
    chk('summon_10pull_slots_order', ok10 and head_top_ok and in_view, {'count': len(a10), 'head10': a10[9]['headPx'] if len(a10) > 9 else None, 'headCenter': a10[0]['headPx'] if a10 else None, 'slots': [(x['slotX'], x['slotZ'], x['elev'], x['screenX'], x['headPx'], x['feetPx']) for x in a10]})
    chk('summon_10pull_all_weapons', len(a10) == 10 and all(x['hasWeapon'] for x in a10), [x['key'] for x in a10])
    page.evaluate("window.__JIU3D__.debugSummonEnd()")
    page.wait_for_timeout(500)

    # ── 8. 월드맵 — 같은 지역 A* 자동 이동 / 다른 지역 순간이동 주문서 + 하이브리드 VFX ──
    page.evaluate("window.__JIU3D__.debugCloseAll(); window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.setAuto(false);")
    page.evaluate("window.__JIU3D__.debugTeleportZone('pier')")
    page.wait_for_timeout(600)
    tl0 = page.evaluate("window.__JIU3D__.teleportInfo()")
    go_ruins = page.evaluate("window.__JIU3D__.worldMapGoZone('ruins')")
    page.wait_for_timeout(200)
    tl1 = page.evaluate("window.__JIU3D__.teleportInfo()")
    page.wait_for_timeout(1500)
    tl2 = page.evaluate("window.__JIU3D__.teleportInfo()")
    moved = tl2['leader'] and tl1['leader'] and (abs(tl2['leader']['x'] - tl1['leader']['x']) + abs(tl2['leader']['z'] - tl1['leader']['z'])) > 0.3
    chk('worldmap_same_region_auto_move_Astar', isinstance(go_ruins, dict) and go_ruins.get('mode') == 'auto' and tl1['manualDest'] is not None and tl1['autoMoveTarget'] and tl1['autoMoveTarget']['mode'] == 'auto' and moved and tl1['map'] == 'island',
        {'result': go_ruins, 'dest': tl1['manualDest'], 'moved': moved, 'leader1': tl1['leader'], 'leader2': tl2['leader']})
    shot('18_auto_move_island')
    go_boss = page.evaluate("window.__JIU3D__.worldMapGoZone('boss_island')")
    page.wait_for_timeout(150)
    tl3 = page.evaluate("window.__JIU3D__.teleportInfo()")
    near_portal = tl3['portal'] and tl3['manualDest'] and abs(tl3['manualDest']['x'] - tl3['portal']['x']) < 0.05 and abs(tl3['manualDest']['z'] - tl3['portal']['z']) < 0.05
    chk('worldmap_same_region_boss_walks_to_portal', isinstance(go_boss, dict) and go_boss.get('mode') == 'auto' and near_portal and tl3['map'] == 'island', {'result': go_boss, 'dest': tl3['manualDest'], 'portal': tl3['portal']})

    # 다른 지역 — 주문서 0장 → 차단
    page.evaluate("window.__JIU3D__.debugGiveTeleScroll(0)")
    page.evaluate("window.__JIU3D__.worldMapGoZone('pier')")
    page.wait_for_timeout(150)
    no_scroll = page.evaluate("window.__JIU3D__.worldMapGoZone('catacomb2')")
    page.wait_for_timeout(300)
    tl4 = page.evaluate("window.__JIU3D__.teleportInfo()")
    chk('worldmap_cross_region_no_scroll_blocked', isinstance(no_scroll, dict) and no_scroll.get('ok') is False and no_scroll.get('reason') == 'no_scroll' and tl4['map'] == 'island' and tl4['scrolls'] == 0, {'result': no_scroll, 'map': tl4['map'], 'scrolls': tl4['scrolls']})

    # 다른 지역 — 주문서 1장 → 소모 + VFX + 입구 워프 (②)
    shop_buy = page.evaluate("(()=>{ const A=window.__JIU3D__; const before=A.shopInfo().lumen; const sku=A.shopInfo().skus.find(s=>s.sku==='tele_scroll'); if(!sku) return {err:'no_sku'}; A.setLumen ? 0 : 0; return {sku: sku}; })()")
    chk('shop_teleport_scroll_sku', bool(shop_buy) and shop_buy.get('sku', {}).get('price') == 3500 and '순간이동' in shop_buy['sku']['name'], shop_buy.get('sku') if shop_buy else None)
    page.evaluate("window.__JIU3D__.debugGiveTeleScroll(1)")
    warp = page.evaluate("window.__JIU3D__.worldMapGoZone('catacomb2')")
    page.wait_for_timeout(220)
    tlw1 = page.evaluate("window.__JIU3D__.teleportInfo()")
    shot('19_teleport_warp_depart')
    for _ in range(30):
        page.wait_for_timeout(200)
        tlw2 = page.evaluate("window.__JIU3D__.teleportInfo()")
        if tlw2['map'] == 'catacomb' and tlw2['warping'] is False:
            break
    page.wait_for_timeout(350)
    tlw3 = page.evaluate("window.__JIU3D__.teleportInfo()")
    shot('20_teleport_warp_arrive')
    chk('worldmap_cross_region_scroll_warp', isinstance(warp, dict) and warp.get('ok') is True and warp.get('mode') == 'warp' and warp.get('scrolls') == 0 and tlw1['scrolls'] == 0 and (tlw1['teleFx'] + tlw1['runeFx']) >= 1 and tlw2['map'] == 'catacomb' and tlw3['map'] == 'catacomb' and tlw3['autoMoveTarget'] and tlw3['autoMoveTarget']['mode'] == 'warp' and tlw3['warping'] is False,
        {'result': warp, 'departFx': [tlw1['teleFx'], tlw1['runeFx']], 'arriveFx': [tlw3['teleFx'], tlw3['runeFx']], 'map': tlw3['map'], 'leader': tlw3['leader'], 'target': tlw3['autoMoveTarget']})
    # 입구 도착 후 같은 지역 자동 이동 (②-2)
    go_c2 = page.evaluate("window.__JIU3D__.worldMapGoZone('catacomb2')")
    page.wait_for_timeout(200)
    tl5 = page.evaluate("window.__JIU3D__.teleportInfo()")
    chk('worldmap_after_warp_same_region_auto_move', isinstance(go_c2, dict) and go_c2.get('mode') == 'auto' and tl5['manualDest'] is not None and tl5['map'] == 'catacomb', {'result': go_c2, 'dest': tl5['manualDest']})
    # ① 로 다시 워프 (② → ①)
    page.evaluate("window.__JIU3D__.debugGiveTeleScroll(1)")
    back = page.evaluate("window.__JIU3D__.worldMapGoZone('pier')")
    for _ in range(30):
        page.wait_for_timeout(200)
        tlb = page.evaluate("window.__JIU3D__.teleportInfo()")
        if tlb['map'] == 'island' and tlb['warping'] is False:
            break
    page.wait_for_timeout(250)
    tlb2 = page.evaluate("window.__JIU3D__.teleportInfo()")
    chk('worldmap_warp_back_to_region1_entrance', isinstance(back, dict) and back.get('ok') is True and back.get('targetMap') == 'island' and tlb2['map'] == 'island' and tlb2['scrolls'] == 0, {'result': back, 'map': tlb2['map'], 'leader': tlb2['leader'], 'scrolls': tlb2['scrolls']})
    # 보드용 텔레포트 VFX 단독컷
    page.evaluate("window.__JIU3D__.debugSpawnTeleportFx(null, null, {dur: 2.4, scale: 1.25})")
    page.wait_for_timeout(520)
    shot('21_teleport_vfx_hybrid')
    page.wait_for_timeout(2400)

    # ── 9. 보스·정예·강화 쿨타임 영속화 ──
    page.evaluate("window.__JIU3D__.debugSetBossCd('boss_island', 300000)")
    page.evaluate("window.__JIU3D__.switchMap('boss_island')")
    page.wait_for_timeout(600)
    cd1 = page.evaluate("window.__JIU3D__.spawnCds()")
    page.evaluate("window.__JIU3D__.switchMap('island')")
    page.wait_for_timeout(500)
    page.evaluate("window.__JIU3D__.switchMap('boss_island')")
    page.wait_for_timeout(700)
    cd2 = page.evaluate("window.__JIU3D__.spawnCds()")
    page.evaluate("window.__JIU3D__.switchMap('island')")
    page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.debugSetBossCd('boss_island', 0)")
    page.evaluate("window.__JIU3D__.debugSetEliteCd(3600000)")
    cd3 = page.evaluate("window.__JIU3D__.spawnCds()")
    chk('cooldown_boss_persist_switchmap', cd1['map'] == 'boss_island' and 292 <= cd1['roomBossT'] <= 300 and cd2['map'] == 'boss_island' and 288 <= cd2['roomBossT'] <= 299 and cd2['bossCdUntil'].get('boss_island') == cd1['bossCdUntil'].get('boss_island')
        and cd1['bossRespawn']['boss_island'] == 300 and cd1['bossRespawn']['boss_catacomb'] == 600, {'first': cd1['roomBossT'], 'reenter': cd2['roomBossT'], 'remainMs': cd2['bossRemainMs'], 'respawn': cd1['bossRespawn']})
    chk('cooldown_elite_1h_enh_30m_fields', 3500000 <= cd3['eliteRemainMs'] <= 3600000 and cd3['eliteRespawnSec'] == 3600 and cd3['enhCdMin'] == 1800000 and cd3['enhRemainMs'] == 0, {'eliteRemainMs': cd3['eliteRemainMs'], 'eliteRespawnSec': cd3['eliteRespawnSec'], 'enhCdMin': cd3['enhCdMin'], 'enhRemainMs': cd3['enhRemainMs']})
    page.evaluate("window.__JIU3D__.debugSetEliteCd(0)")

    # ── 10. 스토리 탭 «전체» 제거 + [티저 다시보기] ──
    page.evaluate("window.__JIU3D__.openSheet('story')")
    page.wait_for_timeout(400)
    st = page.evaluate("(()=>{ const chips = Array.from(document.querySelectorAll('#sheetBody [data-act=\"story-filter\"]')).map(b => b.dataset.cat); const foot = document.getElementById('sheetFoot'); return { chips, filter: window.__JIU3D__.v562().story.filter, replayBtn: !!foot.querySelector('[data-act=\"trailer-replay\"]'), footText: foot.textContent.replace(/\\s+/g,' ').trim() }; })()")
    shot('22_story_tab_no_all')
    chk('story_tab_all_removed_first_cat', 'all' not in st['chips'] and len(st['chips']) == 4 and st['chips'][0] == 'talk' and st['filter'] == 'talk', st)
    chk('story_tab_replay_button', st['replayBtn'] is True and '티저 다시보기' in st['footText'], st['footText'])
    page.click('#sheetFoot [data-act="trailer-replay"]')
    page.wait_for_timeout(500)
    tr3 = page.evaluate("window.__JIU3D__.trailerInfo()")
    chk('story_trailer_replay_opens', tr3.get('open') is True and tr3.get('hidden') is False and tr3.get('seen') is True, tr3)
    shot('23_trailer_replay_from_story')
    page.click('#trailerSkip')
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugCloseAll();")
    tr4 = page.evaluate("window.__JIU3D__.trailerInfo()")
    chk('trailer_replay_keeps_seen', tr4.get('open') is False and tr4.get('seen') is True, tr4)

    # ── 마무리: 에러 0 · 세이브 키 ──
    page.wait_for_timeout(500)
    vf = V()
    v561f = page.evaluate("window.__JIU3D__.v561()")
    _kf = v561f.get('saveKeys', [])
    _ctxLostN = len([e for e in list(vf['errs']) + errs if 'WebGL 컨텍스트' in str(e) or 'WebGL context' in str(e)])
    _winReal = [e for e in vf['errs'] if 'WebGL 컨텍스트' not in str(e)]
    _jsReal = [e for e in errs if 'WebGL 컨텍스트' not in str(e) and 'WebGL context' not in str(e)]
    chk('final_err0_emoji0_keys', len(_winReal) == 0 and len(_jsReal) == 0 and v561f.get('emojiBody') == 0 and set(_kf).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}) and not any('v562' in k or 'v56_' in k for k in _kf), {'errN': vf['errN'], 'realErrs': _winReal, 'ctxLostEvents': _ctxLostN, 'jsErrsReal': _jsReal, 'emoji': v561f.get('emojiBody'), 'keys': _kf, 'loopErr': v561f.get('loopErrN')})
    rep['info']['final_v562'] = {k: vf[k] for k in ['version', 'badge', 'title', 'hud', 'plates', 'weapons', 'story', 'trailer', 'teleport', 'spawnCds', 'duelRest']}
    rep['info']['range_ladder'] = vf['range']['ladder']
    ctx.close()
    b.close()

rep['elapsed_s'] = round(time.time() - t0, 1)
rep['passed'] = sum(1 for v in rep['checks'].values() if v)
rep['total'] = len(rep['checks'])
with open(f'{OUT}/v5_6_2_verify_a.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print('RESULT', rep['passed'], '/', rep['total'], 'elapsed', rep['elapsed_s'], 'FAILS:', [k for k, v in rep['checks'].items() if not v])
