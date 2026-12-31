#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.25 로컬 전수 검증 + 실게임 캡처 (Playwright · 0 크레딧)
   Phase A — 부팅/버전 · 빈 15평 아지트 누끼 6인 동적 배치 · [전투력순]/[등급순] 만석 교체 · 목록 정렬 5종/등급 필터
   Phase B — seenZones localStorage 영구 · 시트/아지트 열림 중 차단(보류) · 10초 자동 성격 선택 · 보스 직접 확인 모달 · 일반 소문 비차단 토스트
   Phase C — [잡으면서 가기] vs [그냥 달려가기] 실제 이동 AI (실측 궤적) · 도착 후 자동 사냥 재개
   Phase D — 전 6맵 갈림길 (대교 continent · 관문길 ruins→gw_ruins 매핑) · 45° Z축 ×1.28 화면 픽셀 실측
"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_25'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
PORT = 8970
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
RES = []
DATA = {}
PHASES = (sys.argv[1] if len(sys.argv) > 1 else 'ABCDE').upper()


def ok(name, cond, det=None):
    RES.append({'id': name, 'pass': bool(cond), 'detail': det})
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + json.dumps(det, ensure_ascii=False)[:420] if det is not None else ''), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; reqs = []

with sync_playwright() as pw:
    B = {'b': None, 'pg': None}

    def fresh(name='v5625'):
        """새 Chromium 프로세스 — 헤드리스 SwiftShader GPU 메모리 누적 회피용 (검증 하네스 전용)"""
        try:
            if B['b']: B['b'].close()
        except Exception: pass
        bb = pw.chromium.launch(headless=True, args=GL)
        cc = bb.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        cc.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, savedAt:Date.now()}))); }catch(e){}")
        pp = cc.new_page(); pp.set_default_timeout(150000)
        pp.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:400]))
        pp.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pp.on('response', lambda r: (bad.append(f'{r.status} {r.url[-90:]}'), reqs.append(r.url)) if r.status >= 400 else reqs.append(r.url))
        B['b'] = bb; B['pg'] = pp
        return pp

    class _Proxy:
        def __getattr__(self, k): return getattr(B['pg'], k)
    PX = _Proxy()

    def js(expr, arg=None):
        if arg is None: return PX.evaluate(expr)
        return PX.evaluate(expr, arg)

    def shot(name, clip=None):
        p = f'{RAW}/{name}.png'; PX.screenshot(path=p, clip=clip) if clip else PX.screenshot(path=p); return p

    def skip_trailer():
        for _ in range(16):
            if not PX.evaluate("window.__JIU3D__.trailerInfo().open"): break
            PX.evaluate("window.__JIU3D__.debugTrailerSkip()"); PX.wait_for_timeout(300)

    def enter(name):
        js("(n)=>window.__JIU3D__.enterGame(n)", name); PX.wait_for_timeout(400)
        if PX.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            PX.click('#btnNameStart')
        PX.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        PX.wait_for_timeout(900)
        for _ in range(40):
            st = PX.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'): PX.evaluate("window.__JIU3D__.debugTrailerSkip()"); PX.wait_for_timeout(250); continue
            if st.get('playing'): break
            PX.wait_for_timeout(150)
        PX.wait_for_timeout(600); skip_trailer()
        PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        PX.wait_for_timeout(300)

    def boot(name):
        PX.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
        PX.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
        enter(name)

    def go_map(key):
        PX.evaluate("async (k)=>{ await window.__JIU3D__.switchMap(k); }", key)
        PX.wait_for_function("(k)=>window.__JIU3D__.state.map===k && window.__JIU3D__.state.playing", arg=key, timeout=150000)
        PX.wait_for_timeout(900); skip_trailer()
        PX.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        PX.wait_for_timeout(400)

    def grant(grade, key=None, trait=None, lv=None, name=None):
        opts = {'grade': grade}
        if key: opts['key'] = key
        if trait: opts['trait'] = trait
        if name: opts['name'] = name
        r = PX.evaluate("(o)=>window.__JIU3D__.debugGrant(o)", opts)
        if lv:
            PX.evaluate("(a)=>window.__JIU3D__.v5617.duel.setCompLv(a[0], a[1])", [r['id'], lv])
        return r

    def toast_all():
        ti = js("window.__JIU3D__.toastInfo()")
        return ([ti.get('current') or ''] + list(ti.get('queue') or []))

    def wait_travel_done(max_s=90):
        t0 = time.time(); last = None
        while time.time() - t0 < max_s:
            tr = js("window.__JIU3D__.v5625.travel()")
            last = tr
            if not tr['active']: return tr
            PX.wait_for_timeout(400)
        return last


    if 'A' in PHASES:
        # ════════════════════════════ Phase A ════════════════════════════
        pg = fresh(); boot('v5625A')
        v0 = js("window.__JIU3D__.v5625.info()")
        ok('B01_version', v0['version'] == 'v5.6.25' and v0['badge'] == '3D · v5.6.25' and (v0['kicker'] or '').startswith('《JIU ONLINE》 3D')
           and v0['title'] == '《JIU ONLINE》 3D · v5.6.25 · 태초의 섬', {'title': v0['title'], 'badge': v0['badge'], 'kicker': v0['kicker']})
        ok('B02_boot_scripts', v0['hasIsland'] and v0['hasContinent'] and v0['islandVersion'] == '1.0.0' and v0['contVersion'] == '1.0.0'
           and any('jiu3d_island_crossroads_v1.js?v=5625' in x for x in v0['scripts']) and any('jiu3d_continent_crossroads_v1.js?v=5625' in x for x in v0['scripts'])
           and any('jiu3d_hideout_v5617.js?v=5625' in x for x in v0['scripts']) and v0['isoZSpdMul'] == 1.28
           and v0['seenZonesKey'] == 'jiu3d_v5613_seen_zones_v1' and v0['map'] == 'island' and v0['errors'] == 0 and not errs,
           {'scripts': v0['scripts'], 'iso': v0['isoZSpdMul'], 'errors': v0['errors'], 'errs': errs[:3]})

        # ① 빈 15평 아지트 — 새 세이브 (리더 1명) : 빈자리는 비움
        h0 = js("(()=>{const A=window.__JIU3D__; A.v5617.hideout.open(); return A.v5617.hideout.info();})()")
        PX.wait_for_timeout(700)
        h0 = js("window.__JIU3D__.v5617.hideout.info()")
        ok('H01_empty_bg', h0['stage']['src'].startswith('assets/hideout/hideout_15p_empty.webp') and h0['stage']['nw'] == 1344 and h0['stage']['nh'] == 756
           and h0['stage']['dataStage'] == 'hideout_15p' and h0['stageFile'] == 'assets/hideout/hideout_15p_empty.webp',
           {'stage': h0['stage'], 'stageFile': h0['stageFile']})
        ok('H02_fresh_one_actor_rest_empty', h0['actorCount'] == 1 and h0['rosterCounts']['shown'] == 1 and h0['rosterCounts']['party'] == 1 and h0['rosterCounts']['standby'] == 0
           and h0['rosterCounts']['empty'] == 5 and h0['actorLayer']['nodes'][0]['role'] == 'leader' and abs(float(h0['actorLayer']['nodes'][0]['left'].replace('%', '')) - 30.5) < 0.01,
           {'actorCount': h0['actorCount'], 'counts': h0['rosterCounts'], 'chip': js("(document.getElementById('agitChipResident')||{}).innerText")})

        # 동료 10명 지급 (영웅 3 · 전설 2 · 히든 1 · 희귀 2 · 매직 1 · 일반 2 = 10 + 리더 = 11명)
        g_common1 = grant('common', key='normal01_m', lv=2)
        g_common2 = grant('common', key='normal02_f', lv=3)
        g_magic = grant('uncommon', key='magic03_m', lv=5)
        g_rare1 = grant('rare', key='rare01_m_lord', lv=7)
        g_rare2 = grant('rare', key='rare02_f_lord', lv=9)
        g_epic1 = grant('epic', key='yurina', lv=6)
        g_epic2 = grant('epic', key='bea', lv=11)
        g_epic3 = grant('epic', key='garent', lv=8)
        g_leg1 = grant('legend', key='bella', lv=12)
        g_leg2 = grant('legend', key='kaien', lv=4)
        g_hidden = grant('hidden', key='sword_saint_v4', lv=10)
        PX.wait_for_timeout(400)
        ai0 = js("window.__JIU3D__.v5625.autoInfo()")
        owned_n = len(ai0['owned'])
        DATA['owned_after_grants'] = ai0['owned']

        # 파티 = 약한 일반 1명으로 고정 → 아지트: 출격 2(리더+파티원) + 대기 4 = 6명, 나머지 5명은 [상세 목록]
        js("(ids)=>window.__JIU3D__.debugSetParty(ids)", [g_common1['id']])
        PX.wait_for_timeout(300)
        h1 = js("(()=>{const A=window.__JIU3D__; A.v5617.hideout.close(); A.v5617.hideout.open(); return 1;})()")
        PX.wait_for_timeout(1200)
        h1 = js("window.__JIU3D__.v5617.hideout.info()")
        nodes = h1['actorLayer']['nodes'] if h1.get('actorLayer') else []
        roles = [n['role'] for n in nodes]
        tags = [n['tag'].replace('\n', ' ') for n in nodes]
        imgs = [n.get('img') or {} for n in nodes]
        slots_xy = [(n['left'], n['top']) for n in nodes]
        DATA['hideout6'] = {'nodes': nodes, 'counts': h1['rosterCounts'], 'actors': h1['actors']}
        ok('H03_roster_formula_6', h1['actorCount'] == 6 and roles == ['leader', 'party', 'standby', 'standby', 'standby', 'standby']
           and h1['rosterCounts']['shown'] == 6 and h1['rosterCounts']['party'] == 2 and h1['rosterCounts']['standby'] == 4 and h1['rosterCounts']['empty'] == 0
           and h1['rosterCounts']['totalOwned'] == owned_n and h1['rosterCounts']['restOwned'] == owned_n - 6,
           {'counts': h1['rosterCounts'], 'roles': roles})
        chip1 = js("(document.getElementById('agitChipResident')||{}).innerText") or ''
        ok('H04_chip_resident_matches', ('상주' in chip1 and '6명' in chip1 and '출격 2' in chip1 and '대기 4' in chip1.replace('\n', ' ').replace('상주 6명 ', '')) or ('6명' in chip1 and '출격 2 · 대기 4' in chip1),
           {'chip': chip1})
        ok('H05_actors_cutouts_tags', len(nodes) == 6 and all(i.get('ok') and i.get('nw', 0) > 0 and i.get('src', '').startswith('assets/fullbody_2d/fb_') for i in imgs)
           and len(set(n['key'] for n in nodes)) == 6 and all(('Lv.' in t and ('리더' in t or '출격' in t or '대기' in t)) for t in tags)
           and slots_xy[0] == ('30.5%', '59%') and slots_xy[1] == ('36.8%', '68.2%') and slots_xy[2] == ('51.5%', '52.5%') and slots_xy[3] == ('60.2%', '63.8%') and slots_xy[4] == ('64.8%', '53.2%') and slots_xy[5] == ('71.5%', '72.5%'),
           {'keys': [n['key'] for n in nodes], 'tags': tags, 'imgs': [{'src': i.get('src'), 'nw': i.get('nw'), 'ok': i.get('ok')} for i in imgs], 'slots': slots_xy})
        shot('hideout_6actors')
        dock = js("Array.from(document.querySelectorAll('#agitResidents .hr-rcard')).map(e=>({k:e.getAttribute('data-key'), t:e.innerText.replace(/\\s+/g,' ').trim()}))")
        ok('H06_dock_matches_roster', len(dock) == 6 and [d['k'] for d in dock] == [n['key'] for n in nodes], {'dock': dock})
        # 빈자리는 비움 — 파티 비우면 5명(leader+대기4), 1자리 빔
        js("window.__JIU3D__.debugSetParty([])"); PX.wait_for_timeout(300)
        js("(()=>{const A=window.__JIU3D__; A.v5617.hideout.close(); A.v5617.hideout.open(); return 1;})()"); PX.wait_for_timeout(700)
        h2 = js("window.__JIU3D__.v5617.hideout.info()")
        ok('H07_empty_slot_stays_empty', h2['actorCount'] == 5 and h2['rosterCounts']['party'] == 1 and h2['rosterCounts']['standby'] == 4 and h2['rosterCounts']['empty'] == 1,
           {'actorCount': h2['actorCount'], 'counts': h2['rosterCounts'], 'roles': [n['role'] for n in h2['actorLayer']['nodes']]})
        js("window.__JIU3D__.v5617.hideout.close()"); PX.wait_for_timeout(200)

        # ② [전투력순]/[등급순] 만석 시 즉시 교체 (리더 고정)
        js("(ids)=>window.__JIU3D__.debugSetParty(ids)", [g_common1['id']]); PX.wait_for_timeout(200)
        owned = js("window.__JIU3D__.v5625.autoInfo().owned")
        pool = [c for c in owned if c['id'] != 'karina']
        best_pow = max(pool, key=lambda c: (c['combatPower'], c['lv']))['id']
        DATA['autofill'] = {'best_pow': best_pow, 'pool': sorted(pool, key=lambda c: -c['combatPower'])[:5]}
        js("window.__JIU3D__.v5625.clickOption") if False else None
        # 실제 UI 경로: 시트 [편성] → [전투력순] 클릭
        js("window.__JIU3D__.debugOpenSheet('party')"); PX.wait_for_timeout(400)
        before_txt = js("document.querySelector('#sheetBody .slot-row') && Array.from(document.querySelectorAll('#sheetBody .slot-row')).map(e=>e.innerText.replace(/\\s+/g,' ').trim()).join(' || ')")
        shot('autofill_before')
        js("(()=>{const b=document.querySelector('[data-act=\"party-autofill\"][data-by=\"power\"]'); if(!b) return false; b.click(); return true;})()")
        PX.wait_for_timeout(500)
        r_pow = js("(()=>{const p=window.__JIU3D__.v5625.autoInfo(); return {party:p.party, names:p.partyNames};})()")
        after_txt = js("Array.from(document.querySelectorAll('#sheetBody .slot-row')).map(e=>e.innerText.replace(/\\s+/g,' ').trim()).join(' || ')")
        shot('autofill_after')
        ok('P01_power_full_swap', r_pow['party'] == [best_pow] and best_pow != g_common1['id'] and '전투력순 교체' in ' '.join(toast_all()),
           {'party': r_pow, 'best': best_pow, 'toast': toast_all()})
        # 같은 버튼 다시 → 이미 최고 전투력 편성입니다
        js("(()=>{const b=document.querySelector('[data-act=\"party-autofill\"][data-by=\"power\"]'); b&&b.click(); return true;})()")
        PX.wait_for_timeout(500)
        ok('P02_power_optimal_toast', '이미 최고 전투력 편성입니다' in ' '.join(toast_all()) and js("window.__JIU3D__.v5625.autoInfo().party") == [best_pow],
           {'toast': toast_all()})
        # 등급순 — 약한 일반으로 되돌리고 [등급순]
        js("(ids)=>window.__JIU3D__.debugSetParty(ids)", [g_common2['id']]); PX.wait_for_timeout(200)
        js("window.__JIU3D__.debugOpenSheet('party')"); PX.wait_for_timeout(300)
        js("(()=>{const b=document.querySelector('[data-act=\"party-autofill\"][data-by=\"grade\"]'); b&&b.click(); return true;})()")
        PX.wait_for_timeout(500)
        best_grade = sorted(pool, key=lambda c: -({'hidden': 5, 'legend': 4, 'epic': 3, 'rare': 2, 'uncommon': 1, 'common': 0}.get(c['grade'], 0) * 10000 + c['lv']))[0]
        r_grd = js("window.__JIU3D__.v5625.autoInfo()")
        ok('P03_grade_full_swap', r_grd['party'] == [best_grade['id']] and '등급순 교체' in ' '.join(toast_all()),
           {'party': r_grd, 'bestGrade': best_grade, 'toast': toast_all()})
        js("(()=>{const b=document.querySelector('[data-act=\"party-autofill\"][data-by=\"grade\"]'); b&&b.click(); return true;})()")
        PX.wait_for_timeout(500)
        ok('P04_grade_optimal_toast', '이미 최고 등급 편성입니다' in ' '.join(toast_all()), {'toast': toast_all(), 'party': js("window.__JIU3D__.v5625.autoInfo().partyNames")})
        # 아지트 하단 슬림 편성 바 [전투력순] 만석 교체 (hideout 경로)
        js("(ids)=>window.__JIU3D__.debugSetParty(ids)", [g_common1['id']]); PX.wait_for_timeout(200)
        js("(()=>{const A=window.__JIU3D__; A.debugCloseAll(); return A.v5617.hideout.openParty();})()"); PX.wait_for_timeout(700)
        bar_before = js("document.getElementById('agitPartyBar').innerText.replace(/\\s+/g,' ').trim()")
        shot('agit_partybar_before')
        js("(()=>{const b=document.querySelector('#agitPartyBar [data-agit-party=\"power\"]'); b&&b.click(); return true;})()")
        PX.wait_for_timeout(600)
        bar_after = js("document.getElementById('agitPartyBar').innerText.replace(/\\s+/g,' ').trim()")
        lp = js("window.__JIU3D__.v5617.hideout.info().lastPartyResult")
        shot('agit_partybar_after')
        ok('P05_agit_bar_swap', js("window.__JIU3D__.v5625.autoInfo().party") == [best_pow] and lp and lp.get('ok') and lp.get('replaced') and lp.get('by') == 'power',
           {'lastPartyResult': lp, 'barBefore': bar_before[:160], 'barAfter': bar_after[:160]})
        js("window.__JIU3D__.v5617.hideout.close()"); PX.wait_for_timeout(200)

        # ⑦ 목록 정렬 5종 + 등급 필터 칩 — [동료]
        owned_map = {c['id']: c for c in js("window.__JIU3D__.v5625.autoInfo().owned")}
        js("window.__JIU3D__.debugOpenSheet('roster')"); PX.wait_for_timeout(600)
        lu = js("window.__JIU3D__.v5625.listUi('roster')")
        _gl = [('all', '전체'), ('hidden', '히든'), ('legend', '전설'), ('epic', '영웅'), ('rare', '희귀'), ('uncommon', '매직'), ('common', '일반')]
        exp_chips = [(lb + ' ' + str(len(owned_map) if k == 'all' else sum(1 for c in owned_map.values() if c['grade'] == k))) for k, lb in _gl]
        ok('L01_roster_bar_chips', lu['bar'] and lu['gradeChips'] == exp_chips
           and lu['sortChips'] == ['등급순', '전투력순', '최신 획득순', '레벨순', '이름순'] and lu['activeSort'] == '등급순' and lu['activeGrade'].startswith('전체'),
           {'gradeChips': lu['gradeChips'], 'expect': exp_chips, 'sortChips': lu['sortChips'], 'activeSort': lu['activeSort'], 'count': lu['count']})
        # 최신 획득순 → owned 역순
        js("window.__JIU3D__.v5625.listClick('roster', 'sort', 'new')"); PX.wait_for_timeout(400)
        lu_new = js("window.__JIU3D__.v5625.listUi('roster')")
        order_new = [c['id'] for c in js("window.__JIU3D__.v5625.autoInfo().owned")][::-1]
        ok('L02_roster_sort_new', lu_new['ids'] == order_new and lu_new['activeSort'] == '최신 획득순', {'ids': lu_new['ids'][:5], 'expectTop': order_new[:5]})
        # 최신 획득순 + 영웅 필터 → 방금 뽑은 영웅 1탭
        js("window.__JIU3D__.v5625.listClick('roster', 'grade', 'epic')"); PX.wait_for_timeout(400)
        lu_epic = js("window.__JIU3D__.v5625.listUi('roster')")
        ok('L03_roster_new_epic_filter', all(owned_map[i]['grade'] == 'epic' for i in lu_epic['ids']) and set(lu_epic['ids']) == {c['id'] for c in owned_map.values() if c['grade'] == 'epic'}
           and lu_epic['activeGrade'].startswith('영웅') and lu_epic['activeSort'] == '최신 획득순', {'ids': lu_epic['ids']})
        shot('list_roster_new_epic')
        # 전투력순
        js("window.__JIU3D__.v5625.listClick('roster', 'grade', 'all')"); PX.wait_for_timeout(300)
        js("window.__JIU3D__.v5625.listClick('roster', 'sort', 'power')"); PX.wait_for_timeout(400)
        lu_pow = js("window.__JIU3D__.v5625.listUi('roster')")
        cps = [owned_map[i]['combatPower'] for i in lu_pow['ids']]
        ok('L04_roster_sort_power', all(cps[i] >= cps[i + 1] for i in range(len(cps) - 1)) and len(lu_pow['ids']) == len(owned_map), {'cp': cps})
        # 레벨순 · 이름순
        js("window.__JIU3D__.v5625.listClick('roster', 'sort', 'lv')"); PX.wait_for_timeout(400)
        lu_lv = js("window.__JIU3D__.v5625.listUi('roster')")
        lvs = [owned_map[i]['lv'] for i in lu_lv['ids']]
        ok('L05_roster_sort_lv', all(lvs[i] >= lvs[i + 1] for i in range(len(lvs) - 1)), {'lv': lvs})
        js("window.__JIU3D__.v5625.listClick('roster', 'sort', 'name')"); PX.wait_for_timeout(400)
        lu_nm = js("window.__JIU3D__.v5625.listUi('roster')")
        nms = [owned_map[i]['name'] for i in lu_nm['ids']]
        ok('L06_roster_sort_name', nms == sorted(nms), {'names': nms[:5]})
        # 히든 필터
        js("window.__JIU3D__.v5625.listClick('roster', 'grade', 'hidden')"); PX.wait_for_timeout(400)
        lu_h = js("window.__JIU3D__.v5625.listUi('roster')")
        ok('L07_roster_hidden_filter', set(lu_h['ids']) == {c['id'] for c in owned_map.values() if c['grade'] == 'hidden'} and g_hidden['id'] in lu_h['ids'] and lu_h['activeGrade'].startswith('히든'),
           {'ids': lu_h['ids'], 'expect': sorted(c['id'] for c in owned_map.values() if c['grade'] == 'hidden')})
        js("window.__JIU3D__.v5625.listClick('roster', 'grade', 'all')"); PX.wait_for_timeout(250)

        # [편성 → 동료 고르기] 목록
        js("window.__JIU3D__.debugOpenSheet('party')"); PX.wait_for_timeout(400)
        js("(()=>{const b=document.querySelector('#sheetBody [data-act=\"pick\"][data-index=\"0\"]'); b&&b.click(); return !!b;})()"); PX.wait_for_timeout(500)
        pu0 = js("window.__JIU3D__.v5625.listUi('pick')")
        ok('L08_pick_bar', pu0['bar'] and pu0['count'] == len(owned_map) - 1 - 1, {'count': pu0['count'], 'expect': len(owned_map) - 2})   # -karina -현재 파티원
        js("window.__JIU3D__.v5625.listClick('pick', 'sort', 'new')"); PX.wait_for_timeout(400)
        js("window.__JIU3D__.v5625.listClick('pick', 'grade', 'epic')"); PX.wait_for_timeout(400)
        pu1 = js("window.__JIU3D__.v5625.listUi('pick')")
        ok('L09_pick_new_epic', pu1['activeSort'] == '최신 획득순' and all(owned_map[i]['grade'] == 'epic' for i in pu1['ids']) and len(pu1['ids']) == 3, {'ids': pu1['ids'], 'names': pu1['names']})
        shot('list_pick_new_epic')
        js("(()=>{const b=document.querySelector('#sheetBody [data-act=\"cancel-pick\"]'); b&&b.click(); return true;})()"); PX.wait_for_timeout(300)

        # [원정 선택] 목록
        js("window.__JIU3D__.debugOpenSheet('exped')"); PX.wait_for_timeout(600)
        eu0 = js("window.__JIU3D__.v5625.listUi('exped')")
        ok('L10_exped_bar', eu0['bar'] and eu0['count'] == len(owned_map) - 1, {'count': eu0['count']})
        js("window.__JIU3D__.v5625.listClick('exped', 'sort', 'power')"); PX.wait_for_timeout(400)
        eu1 = js("window.__JIU3D__.v5625.listUi('exped')")
        cps_e = [owned_map[i]['combatPower'] for i in eu1['ids']]
        ok('L11_exped_sort_power', all(cps_e[i] >= cps_e[i + 1] for i in range(len(cps_e) - 1)) and eu1['activeSort'] == '전투력순', {'cp': cps_e})
        js("window.__JIU3D__.v5625.listClick('exped', 'grade', 'legend')"); PX.wait_for_timeout(400)
        eu2 = js("window.__JIU3D__.v5625.listUi('exped')")
        ok('L12_exped_grade_legend', all(owned_map[i]['grade'] == 'legend' for i in eu2['ids']) and len(eu2['ids']) == 2, {'ids': eu2['ids'], 'names': eu2['names']})
        shot('list_exped_legend')

        # [아지트 대원] 목록
        js("window.__JIU3D__.debugOpenSheet('agit')"); PX.wait_for_timeout(700)
        ag0 = js("window.__JIU3D__.v5625.listUi('agit')")
        ok('L13_agit_bar', ag0['bar'] and ag0['count'] >= 1, {'count': ag0['count'], 'names': ag0['names'][:5]})
        js("window.__JIU3D__.v5625.listClick('agit', 'sort', 'name')"); PX.wait_for_timeout(400)
        js("window.__JIU3D__.v5625.listClick('agit', 'grade', 'legend')"); PX.wait_for_timeout(400)
        ag1 = js("window.__JIU3D__.v5625.listUi('agit')")
        ok('L14_agit_grade_legend', ag1['activeGrade'].startswith('전설') and ag1['activeSort'] == '이름순' and all(owned_map[i]['grade'] == 'legend' for i in ag1['ids'] if i in owned_map) and len(ag1['ids']) <= 2,
           {'ids': ag1['ids'], 'names': ag1['names']})
        shot('list_agit_legend')
        js("window.__JIU3D__.debugCloseAll()")
        errA = js("window.__errors || []")
        print('ERRCHK phaseA:', len(errA), errA[:3], flush=True)
        ok('E01_phaseA_no_errors', len(errA) == 0 and not errs and not bad, {'werr': errA[:3], 'errs': errs[:3], 'bad': bad[:3]})
    if 'B' in PHASES:
        # ════════════════════════════ Phase B ════════════════════════════
        pg = fresh(); boot('v5625B')
        # B-1 seenZones localStorage 영구 + 실제 구역 진입 경로로 갈림길 배너
        js("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones()")
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 2)")
        js("window.__JIU3D__.v5625.resetSeenZones()")
        PX.wait_for_timeout(200)
        # 다른 구역으로 이동 → syncZoneState → v5613OnZoneEntered → 갈림길 배너
        js("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('pier_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
        PX.wait_for_timeout(300)
        ze0 = js("window.__JIU3D__.v5625.zoneEnter('pier_meadow')")   # 실제 syncZoneState 가 부르는 v5613OnZoneEntered 와 같은 진입 경로
        PX.wait_for_timeout(400)
        bn = js("window.__JIU3D__.v5625.banner()")
        sz = js("window.__JIU3D__.v5625.seenZones()")
        DATA['banner_island'] = bn
        ok('X01_crossroad_autoshow', bn['visible'] and bn['crossroadId'] == 'xr01_pier_fork' and bn['kind'] == 'island' and bn['bannedHits'] == 0
           and bn['overlay'] < 0.35 and len(bn['options']) == 2 and bn['autoMs'] == 10000 and bn['deadlineLeftMs'] > 5000 and bn['rect']['w'] <= 720,
           {'id': bn['crossroadId'], 'overlay': bn['overlay'], 'banned': bn['bannedHits'], 'timer': bn['timer'], 'opts': [o['label'] for o in bn['options']]})
        ok('X02_seenZones_persisted', any(k.endswith(':pier_meadow') for k in sz['list']) and sz['raw'] and ':pier_meadow' in sz['raw'], {'list': sz['list']})
        shot('xr_banner_island')
        # 시트 열림 중 배너 숨김 + 타이머 정지(보류)
        js("window.__JIU3D__.debugOpenSheet('bag')"); PX.wait_for_timeout(500)
        bn_sheet = js("window.__JIU3D__.v5625.banner()")
        ok('X03_banner_paused_by_sheet', bn_sheet['paused'] and not bn_sheet['visible'] and js("window.__JIU3D__.v5625.blocking().blocking"), {'paused': bn_sheet['paused'], 'visible': bn_sheet['visible']})
        PX.wait_for_timeout(700)
        js("window.__JIU3D__.debugCloseAll()"); PX.wait_for_timeout(500)
        bn_res = js("window.__JIU3D__.v5625.banner()")
        ok('X04_banner_resumes_after_sheet', bn_res['visible'] and not bn_res['paused'] and bn_res['deadlineLeftMs'] > 4000, {'left': bn_res['deadlineLeftMs'], 'paused': bn_res['paused']})

        # B-1b 마스터 선택 → 이동 모드(잡으면서 가기) → 결과 반영 · crossroad seen 기록 (새로고침 검증의 전제)
        js("window.__JIU3D__.v5625.clickOption('opt_stay_pier')"); PX.wait_for_timeout(350)
        bn_tm = js("window.__JIU3D__.v5625.banner()")
        js("window.__JIU3D__.v5625.clickTravel('fight')"); PX.wait_for_timeout(500)
        lc0 = js("window.__JIU3D__.v5625.last()")
        sn0 = js("window.__JIU3D__.v5625.seen()")
        ok('X04b_master_choice_travel_mode', bn_tm['stage'] == 'travel' and [m['id'] for m in bn_tm['travelModes']] == ['fight', 'rush']
           and lc0['result'] and lc0['result']['decidedBy'] == 'master' and lc0['result']['optionId'] == 'opt_stay_pier' and lc0['result']['travelMode'] == 'fight'
           and lc0['result']['zoneId'] == 'pier_meadow' and (not js("window.__JIU3D__.v5625.banner().visible")) and any('xr01_pier_fork' in k for k in (sn0.get('keys') or [])),
           {'result': lc0['result'], 'seenKeys': sn0.get('keys')})
        # B-2 새로고침 뒤에도 같은 구역 재등장 0
        PX.reload(wait_until='domcontentloaded')
        PX.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
        enter('v5625B')
        sz2 = js("window.__JIU3D__.v5625.seenZones()")
        ev2 = js("window.__JIU3D__.v5625.evaluate()")
        zs2 = js("window.__JIU3D__.v5613.zonesSeen()")
        ok('X05_seenZones_survive_reload', any(k.endswith(':pier_meadow') for k in sz2['list']) and ev2['action'] in ('none',) and not js("window.__JIU3D__.v5625.banner().visible")
           and js("window.__JIU3D__.v5625.last().bannerCount") == 0 and any(':pier_meadow' in k or ':bridge_meadow' in k for k in zs2),
           {'seen': sz2['list'], 'eval': ev2, 'v5613zones': zs2[:6]})
        # 같은 구역 재진입 → 재등장 0
        js("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('pier_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
        PX.wait_for_timeout(300)
        re6 = js("window.__JIU3D__.v5625.zoneEnter('pier_meadow')")
        PX.wait_for_timeout(400)
        ok('X06_same_zone_no_reshow', re6['seen'] and not js("window.__JIU3D__.v5625.banner().visible") and js("window.__JIU3D__.v5625.evaluate().action") == 'none',
           {'eval': js("window.__JIU3D__.v5625.evaluate()"), 'zoneEnter': re6})

        # B-3 10초 무응답 → 성격 자동 선택 (수호자 = 안전한 쪽) + 이동 기본값
        js("window.__JIU3D__.v5625.resetSeen()"); PX.wait_for_timeout(200)
        js("window.__JIU3D__.v5625.checkNow()"); PX.wait_for_timeout(300)
        bn_a = js("window.__JIU3D__.v5625.banner()")
        js("window.__JIU3D__.v5625.setDeadline(350)")
        PX.wait_for_timeout(900)
        la = js("window.__JIU3D__.v5625.last()"); pe = js("window.__JIU3D__.v5625.persona()")
        ok('X07_autopick_by_persona', bn_a['visible'] and la['result'] and la['result']['auto'] and la['result']['decidedBy'] == 'auto_persona' and la['auto'] is not None
           and la['auto']['optionId'] == 'opt_stay_pier' and la['result']['zoneId'] == 'pier_meadow' and pe['persona'] == 'guardian' and pe['defaultTravel'] == 'fight'
           and not js("window.__JIU3D__.v5625.banner().visible"), {'auto': la['auto'], 'result': la['result'], 'persona': pe})
        # 공세 성향 → 자동 선택 서쪽 + 기본 이동모드 rush
        js("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5617.duel.setCompLv('karina', 2)")
        js("window.__JIU3D__.v5625.resetSeenZones()")
        js("window.__JIU3D__.debugSetTrait('karina', 'brave')"); PX.wait_for_timeout(200)
        js("window.__JIU3D__.v5625.checkNow()"); PX.wait_for_timeout(300)
        bn_b = js("window.__JIU3D__.v5625.banner()")
        js("window.__JIU3D__.v5625.setDeadline(350)"); PX.wait_for_timeout(1000)
        lb = js("window.__JIU3D__.v5625.last()"); pb = js("window.__JIU3D__.v5625.persona()")
        ok('X08_autopick_bold_rush', bn_b['visible'] and pb['persona'] == 'bold' and pb['defaultTravel'] == 'rush' and lb['auto'] and lb['auto']['optionId'] == 'opt_west_coast' and lb['auto']['travelMode'] == 'rush' and lb['result']['travelMode'] == 'rush',
           {'auto': lb['auto'], 'persona': pb})
        js("window.__JIU3D__.v5625.stopTravel()")
        # B-4 보스 직접 확인 모달 — 4단계 (lv5 · sanctuary) 보스 옵션 goblin_boss
        js("window.__JIU3D__.debugSetTrait('karina', 'guardian')") if False else None
        js("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones(); window.__JIU3D__.v5617.duel.setCompLv('karina', 5); window.__JIU3D__.debugSetTrait('karina','cautious')")
        PX.wait_for_timeout(200)
        js("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('sanctuary'); A.debugTeleport(t.x, t.z); return 1;})()")
        PX.wait_for_timeout(300)
        js("window.__JIU3D__.v5625.zoneEnter('sanctuary')")
        PX.wait_for_timeout(500)
        bn_c = js("window.__JIU3D__.v5625.banner()")
        boss_opts = [o for o in bn_c['options'] if o['boss']]
        ok('X09_crossroad4_boss_option', bn_c['visible'] and bn_c['crossroadId'] == 'xr04_sanctuary_or_altar' and bn_c['bannedHits'] == 0 and len(boss_opts) == 1,
           {'id': bn_c['crossroadId'], 'opts': bn_c['options']})
        js("(id)=>window.__JIU3D__.v5625.clickOption(id)", boss_opts[0]['id']); PX.wait_for_timeout(400)
        bc = js("window.__JIU3D__.v5625.bossConfirm()")
        shot('xr_boss_confirm')
        ok('X10_boss_confirm_modal', bc['open'] and len(bc['buttons']) == 2 and bc['buttons'][0]['label'] == '들어간다' and bc['buttons'][1]['label'] == '물러난다'
           and '등대' not in bc['text'] and bc['last'] and bc['last']['bossName'] and '보스 직접 확인' in bc['text'], {'text': bc['text'][:160], 'buttons': bc['buttons']})
        js("window.__JIU3D__.v5625.clickBoss('back')"); PX.wait_for_timeout(300)
        ok('X11_boss_back_returns', (not js("window.__JIU3D__.v5625.bossConfirm().open")) and js("window.__JIU3D__.v5625.banner().stage") == 'options',
           {'stage': js("window.__JIU3D__.v5625.banner().stage")})
        js("(id)=>window.__JIU3D__.v5625.clickOption(id)", boss_opts[0]['id']); PX.wait_for_timeout(300)
        js("window.__JIU3D__.v5625.clickBoss('go')"); PX.wait_for_timeout(400)
        bn_d = js("window.__JIU3D__.v5625.banner()")
        ok('X12_boss_go_to_travel_modes', bn_d['stage'] == 'travel' and bn_d['bossOk'] and bn_d['optId'] == boss_opts[0]['id'] and len(bn_d['travelModes']) == 2
           and all(m['svg'] for m in bn_d['travelModes']), {'stage': bn_d['stage'], 'bossOk': bn_d['bossOk'], 'modes': [m['label'] for m in bn_d['travelModes']]})
        shot('xr_boss_travel_modes')
        # 보스 문은 10초 자동 선택에서 절대 열리지 않는다
        js("window.__JIU3D__.v5625.closeBanner('test')"); PX.wait_for_timeout(200)
        js("window.__JIU3D__.v5625.resetSeen()"); PX.wait_for_timeout(200)
        js("window.__JIU3D__.v5625.checkNow()"); PX.wait_for_timeout(300)
        js("window.__JIU3D__.v5625.setDeadline(350)"); PX.wait_for_timeout(900)
        lc = js("window.__JIU3D__.v5625.last()")
        ok('X13_autopick_never_boss', lc['auto'] and lc['auto']['optionId'] != boss_opts[0]['id'] and lc['result']['zoneId'] != 'goblin_boss',
           {'auto': lc['auto']})

        # B-5 아지트 열림 중 차단(보류) + 닫힘 후 재개
        js("window.__JIU3D__.v5625.stopTravel()"); js("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones()")
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 2)"); js("window.__JIU3D__.debugSetTrait('karina','cautious')")
        PX.wait_for_timeout(200)
        js("window.__JIU3D__.v5617.hideout.open()"); PX.wait_for_timeout(600)
        blk = js("window.__JIU3D__.v5625.blocking()")
        zs_before = js("window.__JIU3D__.v5625.seenZones().list")
        js("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('pier_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
        PX.wait_for_timeout(300)
        ze14 = js("window.__JIU3D__.v5625.zoneEnter('pier_meadow')")   # 아지트 열림 중 구역 진입 → 차단(보류)
        PX.wait_for_timeout(350)
        sz_sync = {'zone': ze14.get('zone'), 'pendingZone': ze14.get('pendingZone'), 'seen': ze14.get('seen')}
        bn_h = js("window.__JIU3D__.v5625.banner()")
        zs_mid = js("window.__JIU3D__.v5625.seenZones().list")
        ev_h = js("window.__JIU3D__.v5625.evaluate()")
        ok('X14_hideout_open_blocks_all', blk['hideoutOpen'] and blk['blocking'] and sz_sync['pendingZone'] and (not bn_h['visible']) and len(zs_mid) == len(zs_before)
           and ev_h['action'] == 'defer' and js("window.__JIU3D__.v5613.modalInfo().open") is False,
           {'blocking': blk, 'sync': sz_sync, 'bannerVisible': bn_h['visible'], 'eval': ev_h, 'seenBefore': zs_before, 'seenMid': zs_mid})
        js("window.__JIU3D__.v5617.hideout.close()"); PX.wait_for_timeout(900)
        bn_after = js("window.__JIU3D__.v5625.banner()")
        zs_after = js("window.__JIU3D__.v5625.seenZones().list")
        ok('X15_after_close_resumes', bn_after['visible'] and bn_after['crossroadId'] == 'xr01_pier_fork' and any(k.endswith(':pier_meadow') for k in zs_after),
           {'banner': bn_after['crossroadId'], 'seen': zs_after, 'zone': js("window.__JIU3D__.v5625.ctx()")})
        shot('xr_after_hideout_close')
        # 배너 표시 중 가방 열림 중엔 절대 차단(숨김+정지) — 이미 X03 에서 확인. closeBanner 로 정리
        js("window.__JIU3D__.v5625.closeBanner('test')")

        # B-6 일반 구역 소문 → 블러 모달 0 · 비차단 토스트 1줄 (모든 섬 갈림길 소진 후)
        js("window.__JIU3D__.v5625.resetSeenZones()")
        # 모든 섬 갈림길을 본 상태로 만들기: exportSeen 조작 대신 island resetSeen 후 각 crossroad resolve 대신 importSeen
        js("""(()=>{const A=window.__JIU3D__; const M=window.Jiu3dIslandCrossroads; const all={}; (M.listCrossroads()||[]).forEach(c=>{all[c.id]=Date.now();}); M.importSeen(all); return M.exportSeen();})()""")
        PX.wait_for_timeout(200)
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 9)")
        tried = []
        rumored = None
        for zid in ('waterfall', 'kobold', 'mushroom', 'north_meadow', 'goblin_cave'):
            js("(z)=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget(z); A.debugTeleport(t.x, t.z); A.v5625.zoneEnter(z); return 1;}", zid)
            PX.wait_for_timeout(700)
            md = js("window.__JIU3D__.v5613.modalInfo()")
            lt = js("window.__JIU3D__.v5625.last().rumorToast")
            tried.append({'zone': zid, 'modal': md['open'], 'rumor': bool(lt)})
            if lt: rumored = lt
            if md['open']: break
        ok('X16_zone_rumor_no_blur_modal', all(not t['modal'] for t in tried) and rumored is not None and not js("window.__JIU3D__.v5625.banner().visible"),
           {'tried': tried, 'rumor': rumored})

        errB = js("window.__errors || []")
        print('ERRCHK phaseB:', len(errB), errB[:3], flush=True)
        ok('E02_phaseB_no_errors', len(errB) == 0 and not errs and not bad, {'werr': errB[:3], 'errs': errs[-3:], 'bad': bad[:3]})
    if 'C' in PHASES:
        # ════════════════════════════ Phase C ════════════════════════════
        pg = fresh(); boot('v5625C')
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 12)")
        js("window.__JIU3D__.debugNoSpawn(true)")
        # AUTO ON → 지휘 자동 이동이 추천 맵(Lv.12 → 관문길 highway)으로 순간이동 → 정착 대기 (실게임 동작 그대로)
        js("window.__JIU3D__.setAuto(true)")
        PX.wait_for_timeout(1500)
        for _ in range(40):
            if js("window.__JIU3D__.state.map") == 'highway' and not js("window.__JIU3D__.state.fadeActive || window.__JIU3D__.state.fading"):
                break
            PX.wait_for_timeout(500)
        PX.wait_for_timeout(1200)
        js("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.debugNoSpawn(true); A.debugClearAllEnemies(); A.debugTimeMul(2);}catch(e){} return 1;})()")
        PX.wait_for_timeout(300)
        curmap = js("window.__JIU3D__.state.map")
        ZBYMAP = {'island': ['pier_meadow', 'west_coast', 'goblin_cave', 'waterfall', 'bridge_meadow', 'kobold', 'sanctuary', 'ruins', 'mushroom', 'fairy_falls', 'north_meadow', 'orc_forest'],
                  'highway': ['meadow_w', 'meadow_nw', 'woods_ne', 'ruins', 'guard_post', 'palisade', 'altar_moon', 'meadow_s', 'east_road']}
        cand = [(z, js("(z)=>window.__JIU3D__.v5625.zoneTarget(z)", z)) for z in ZBYMAP.get(curmap, ZBYMAP['island'])]
        cand = [(z, t) for z, t in cand if t]
        best_pair = None
        for i in range(len(cand)):
            for j in range(len(cand)):
                if i == j: continue
                d = ((cand[i][1]['x'] - cand[j][1]['x']) ** 2 + (cand[i][1]['z'] - cand[j][1]['z']) ** 2) ** 0.5
                if 30 <= d <= 70 and (best_pair is None or d < best_pair[3]):
                    best_pair = (cand[i][0], cand[j][0], d, d)
        wt = dict(cand[[c[0] for c in cand].index(best_pair[0])][1]); rt = dict(cand[[c[0] for c in cand].index(best_pair[1])][1])
        wt_id, rt_id = best_pair[0], best_pair[1]
        DATA['travel_pair'] = {'map': curmap, 'from': wt_id, 'to': rt_id, 'dist': round(best_pair[2], 1), 'wt': wt, 'rt': rt}

        def place_mid(frac):
            x = wt['x'] + (rt['x'] - wt['x']) * frac; z = wt['z'] + (rt['z'] - wt['z']) * frac
            js("(a)=>{const A=window.__JIU3D__; A.debugTeleport(a[0], a[1]); return 1;}", [x, z])
            PX.wait_for_timeout(300)

        # ── C-1 fight: 경로에 몹 배치 → 교전 후 재개 → 도착 → 자동 사냥 재개
        place_mid(0.30)
        js("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies(); return {auto: !!A.state.playing};})()")
        PX.wait_for_timeout(400)
        ldr = js("window.__JIU3D__.v5625.travel().leader")
        # 경로 위 2마리 (강령 위치 기준 목표 방향으로 1.4·2.6wu)
        dx = rt['x'] - ldr['x']; dz = rt['z'] - ldr['z']; dl = (dx * dx + dz * dz) ** 0.5
        ux, uz = dx / dl, dz / dl
        sp = js("(a)=>{const A=window.__JIU3D__; const r=[]; for (const p of a) { const e=A.debugSpawn('slime', p[0], p[1]); r.push(e?{ok:true,x:+e.x.toFixed(2),z:+e.z.toFixed(2),homeX:+e.homeX.toFixed(2),homeZ:+e.homeZ.toFixed(2)}:{ok:false}); } return r; }", [[ldr['x'] + ux * 1.6, ldr['z'] + uz * 1.6], [ldr['x'] + ux * 2.6, ldr['z'] + uz * 2.6]])
        PX.wait_for_timeout(200)
        st_f = js("(z)=>window.__JIU3D__.v5625.startTravel(z, 'fight')", rt_id)
        samples_f = []
        t0 = time.time(); shot_f = False
        while time.time() - t0 < 75:
            tr = js("window.__JIU3D__.v5625.travel()")
            samples_f.append({'t': round(time.time() - t0, 2), 'act': tr['active'], 'g': tr['gameT'], 'd': tr['dist'], 'eng': tr['engaging'], 'fights': tr['fights'], 'spd': tr['leader']['curSpd'] if tr['leader'] else None, 'tgt': tr['leader']['target'] if tr['leader'] else None, 'x': tr['leader']['x'], 'z': tr['leader']['z'], 'zone': tr['leader']['zone'], 'atkV': tr['leader']['attackT']})
            if not tr['active']:
                break
            if tr['engaging'] and not shot_f:
                shot('travel_fight_mid'); shot_f = True
            PX.wait_for_timeout(350)
        last_f = js("window.__JIU3D__.v5625.travel()")
        lf = last_f['last'] or {}
        DATA['travel_fight'] = {'last': lf, 'samples': samples_f, 'start': st_f, 'spawns': sp}
        engaged = any(s['eng'] for s in samples_f)
        fights = lf.get('fights', 0)
        # 교전 중 정지(그 구간 dist 정체) 후 재개(이후 dist 감소)
        dvals = [s['d'] for s in samples_f if s['d'] is not None]
        resumed = False
        for i in range(len(samples_f) - 1):
            if samples_f[i]['eng'] and (not samples_f[i + 1]['eng']):
                d0 = samples_f[i]['d']
                look = [s['d'] for s in samples_f[i + 1:i + 9] if s['d'] is not None]
                if look and min(look) < d0 - 0.3: resumed = True; break
        killed = lf.get('kills', 0)
        # 도착 후 자동 사냥 재개 확인: 도착지 근처에 적 하나 두고 target/공격 확인
        ok('T01_fight_engage_kill_resume', st_f.get('ok') and lf.get('ok') and lf.get('mode') == 'fight' and lf.get('reason') == 'arrived' and engaged and fights >= 1 and killed >= 1
           and resumed and lf.get('stopGameT', 0) > 0.15 and lf.get('zoneId') == rt_id,
           {'last': lf, 'engaged': engaged, 'fights': fights, 'killed': killed, 'resumed': resumed, 'nSamples': len(samples_f)})
        # 도착 직후 자동 사냥 재개 — 도착지에 적 spawn → auto ON 이면 곧바로 교전
        ldr2 = js("window.__JIU3D__.v5625.travel().leader")
        js("(a)=>window.__JIU3D__.debugSpawn('slime', a[0], a[1])", [ldr2['x'] + 1.2, ldr2['z'] + 0.6])
        PX.wait_for_timeout(1800)
        tr_f2 = js("window.__JIU3D__.v5625.travel()")
        ok('T02_arrival_auto_hunt_resumes', tr_f2['active'] is False and tr_f2['leader']['target'] is not None or (tr_f2['leader'] and tr_f2['leader']['attackT'] >= 0),
           {'leader': tr_f2['leader'], 'active': tr_f2['active']})

        # ── C-2 rush: 경로에 적 배치해도 무시하고 직진 질주 → 도착 → 자동 사냥 재개
        js("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies(); return 1;})()")
        place_mid(0.30)
        PX.wait_for_timeout(400)
        ldr = js("window.__JIU3D__.v5625.travel().leader")
        dx = rt['x'] - ldr['x']; dz = rt['z'] - ldr['z']; dl = (dx * dx + dz * dz) ** 0.5; ux, uz = dx / dl, dz / dl
        ee = js("(a)=>{const A=window.__JIU3D__; const r=[]; for (const p of a) { const e=A.debugSpawn(p[2], p[0], p[1]); r.push(e?{ok:true,kind:p[2],x:+e.x.toFixed(2),z:+e.z.toFixed(2),homeX:+e.homeX.toFixed(2),homeZ:+e.homeZ.toFixed(2)}:{ok:false}); } return r; }", [[ldr['x'] + ux * 1.2, ldr['z'] + uz * 1.2, 'poison_goblin'], [ldr['x'] + ux * 2.4, ldr['z'] + uz * 2.4, 'poison_goblin'], [rt['x'] + 0.6, rt['z'] + 0.4, 'slime']])
        PX.wait_for_timeout(200)
        st_r = js("(z)=>window.__JIU3D__.v5625.startTravel(z, 'rush')", rt_id)
        samples_r = []
        t0 = time.time(); shot_done = False
        while time.time() - t0 < 75:
            tr = js("window.__JIU3D__.v5625.travel()")
            samples_r.append({'t': round(time.time() - t0, 2), 'act': tr['active'], 'g': tr['gameT'], 'd': tr['dist'], 'eng': tr['engaging'], 'fights': tr['fights'], 'spd': tr['leader']['curSpd'] if tr['leader'] else None, 'tgt': tr['leader']['target'] if tr['leader'] else None, 'atk': tr['leader']['attackT'] if tr['leader'] else None, 'x': tr['leader']['x'], 'z': tr['leader']['z'], 'hp': tr['leader']['hp'] if tr['leader'] else None, 'zone': tr['leader']['zone']})
            if not tr['active']: break
            if not shot_done and len(samples_r) == 4:
                shot('travel_rush_mid'); shot_done = True
            PX.wait_for_timeout(350)
        last_r = js("window.__JIU3D__.v5625.travel()")
        lr = last_r['last'] or {}
        DATA['travel_rush'] = {'last': lr, 'samples': samples_r, 'start': st_r, 'spawns': ee}
        ract = [s for s in samples_r if s.get('act', True)]
        ds = [s['d'] for s in ract if s['d'] is not None]
        monoton = all(ds[i + 1] <= ds[i] + 0.35 for i in range(len(ds) - 1)) and ds[-1] < ds[0] - 3
        max_spd = max((s['spd'] or 0) for s in ract)
        no_target = all((s['tgt'] is None) for s in ract[1:]) and all((s['atk'] is None or s['atk'] < 0) for s in ract[1:])
        ok('T03_rush_ignores_enemies_sprints', st_r.get('ok') and lr.get('ok') and lr.get('mode') == 'rush' and lr.get('reason') == 'arrived' and lr.get('fights') == 0
           and lr.get('stopGameT', 0) == 0 and no_target and monoton and max_spd >= 1.6 and lr.get('travelled', 0) > 3,
           {'last': lr, 'noTarget': no_target, 'monoton': monoton, 'maxSpd': max_spd, 'nSamples': len(samples_r), 'firstDs': ds[:3], 'lastD': ds[-1] if ds else None})
        # 도착 직후 자동 사냥 재개 — 도착지 적과 교전 시작
        PX.wait_for_timeout(700)
        tr_r2 = js("window.__JIU3D__.v5625.travel()")
        _ld = tr_r2['leader'] or {}
        js("(a)=>window.__JIU3D__.debugSpawn('slime', a[0], a[1])", [_ld.get('x', 0) + 1.3, _ld.get('z', 0) + 0.5])
        hunt_r = False; last_r2 = tr_r2
        for _ in range(14):
            last_r2 = js("window.__JIU3D__.v5625.travel()")
            ld2 = last_r2['leader'] or {}
            if ld2.get('target') is not None or (ld2.get('attackT') is not None and ld2.get('attackT') >= 0):
                hunt_r = True; break
            PX.wait_for_timeout(400)
        ok('T04_rush_arrival_auto_hunt', tr_r2['active'] is False and hunt_r and (last_r2['leader'] or {}).get('zone') == rt_id,
           {'leader': last_r2['leader'], 'active': tr_r2['active'], 'hunt': hunt_r})
        js("window.__JIU3D__.setAuto(false)"); js("window.__JIU3D__.debugClearAllEnemies()"); js("window.__JIU3D__.debugTimeMul(1)")
        errC = js("window.__errors || []")
        print('ERRCHK phaseC:', len(errC), errC[:3], flush=True)
        ok('E03_phaseC_no_errors', len(errC) == 0 and not errs and not bad, {'werr': errC[:3], 'errs': errs[-3:], 'bad': bad[:3]})
    if 'D' in PHASES:
        # ════════════════════════════ Phase D ════════════════════════════
        pg = fresh(); boot('v5625D')
        # D-1 맵 키 별칭 · 대륙 5맵 모듈
        js("window.__JIU3D__.v5625.resetSeen()")
        # 맵 로드 없이 별칭 함수만 검증 (state.map 임시 교체 후 원복) — 헤드리스 SwiftShader 메모리 보호
        maps = js("(()=>{const A=window.__JIU3D__; const s0=A.state.map; const r={}; for (const mk of ['bridge','highway','silver_citadel','cherry_path','fairy_forest']) { A.state.map=mk; r[mk]=A.v5625.mod(); } A.state.map=s0; return r; })()")
        ok('D01_continent_mod_map_keys', maps['bridge']['map'] == 'bridge' and maps['highway']['map'] == 'gateway' and maps['silver_citadel']['map'] == 'silver'
           and maps['cherry_path']['map'] == 'cherry' and maps['fairy_forest']['map'] == 'fairy' and all(maps[k]['kind'] == 'continent' and maps[k]['hasMod'] for k in maps), maps)

        # D-2 끝없는 대교: 서단 → 갈림길 cr01 배너 (level 10)
        go_map('bridge')
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 10)")
        js("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones()")
        js("(()=>{const A=window.__JIU3D__; A.v5621PortalGo(0.15518, 0.53935); return 1;})()")
        PX.wait_for_timeout(1200)
        bn_br = js("window.__JIU3D__.v5625.banner()")
        if not bn_br['visible']:
            js("window.__JIU3D__.v5625.checkNow()"); PX.wait_for_timeout(400)
            bn_br = js("window.__JIU3D__.v5625.banner()")
        DATA['banner_bridge'] = bn_br
        ok('D02_bridge_crossroad_banner', bn_br['visible'] and bn_br['map'] == 'bridge' and bn_br['kind'] == 'continent' and bn_br['crossroadId'] == 'cr01_bridge_west'
           and bn_br['bannedHits'] == 0 and len(bn_br['options']) == 2 and bn_br['overlay'] < 0.35, {'id': bn_br['crossroadId'], 'opts': [o['label'] for o in bn_br['options']], 'overlay': bn_br['overlay']})
        shot('xr_banner_bridge')
        # 이동 모드 2버튼: 수호자 기본 = 잡으면서 가기 on, 그냥 달려가기 off
        js("(id)=>window.__JIU3D__.v5625.clickOption(id)", bn_br['options'][0]['id']); PX.wait_for_timeout(400)
        bn_br2 = js("window.__JIU3D__.v5625.banner()")
        md_on = {m['id']: m['on'] for m in bn_br2['travelModes']}
        ok('D03_bridge_travel_modes', bn_br2['stage'] == 'travel' and md_on == {'fight': True, 'rush': False} and [m['label'] for m in bn_br2['travelModes']] == ['잡으면서 가기', '그냥 달려가기'],
           {'modes': bn_br2['travelModes']})
        shot('xr_bridge_travel_modes')
        # '그냥 달려가기' 선택 → 실제 주행 → 도착 (대교는 A* 없이 직선 주행 경로)
        opt0 = bn_br['options'][0]['id']
        opt0_zone = js("(a)=>{try{const c=window.Jiu3dContinentCrossroads.getCrossroad(a[0]); const o=(c.options||[]).find(x=>x.id===a[1]); return o?o.zoneId:null;}catch(e){return null;}}", [bn_br['crossroadId'], opt0])
        js("window.__JIU3D__.v5625.clickTravel('rush')"); PX.wait_for_timeout(700)
        tr_br = js("window.__JIU3D__.v5625.travel()")
        br_last = wait_travel_done(80)
        ok('D04_bridge_rush_travel', tr_br['active'] and tr_br['mode'] == 'rush' and opt0_zone and tr_br['zoneId'] == opt0_zone and (br_last.get('last') or {}).get('ok') and (br_last.get('last') or {}).get('reason') == 'arrived',
           {'opt0_zone': opt0_zone, 'start': {k: tr_br.get(k) for k in ('active', 'mode', 'zoneId', 'target', 'dist')}, 'last': br_last.get('last')})

        # D-3 관문길 ruins → gw_ruins 매핑 (모듈 zoneId 'ruins' ↔ 게임 구역 'gw_ruins') — 새 브라우저로 맵 2개만 로드
        pg = fresh(); boot('v5625D2')
        go_map('highway')
        js("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones()")
        gw = js("window.__JIU3D__.v5621PortalWorld(0.5, 0.5)") if False else None
        # gw_ruins 구역 좌표: CONT highway zone gw_ruins spawn uv 구하기
        guv = js("(()=>{const C=window.JIU_CONTINENT.maps.highway.zones.find(z=>z.id==='gw_ruins'); return (C.spawn||C.anchors[0]);})()")
        js("(a)=>window.__JIU3D__.v5621PortalGo(a[0], a[1])", guv)
        PX.wait_for_timeout(1000)
        ctx_hw = js("window.__JIU3D__.v5625.ctx()")
        zid_hw = js("window.__JIU3D__.v5625.zoneGameId('ruins')")
        tt = js("window.__JIU3D__.v5625.zoneTarget('ruins')")
        ok('D05_gateway_ruins_alias', ctx_hw['map'] == 'gateway' and ctx_hw['zoneId'] == 'ruins' and zid_hw == 'gw_ruins' and tt and tt.get('kind') == 'zone' and tt.get('gid') == 'gw_ruins',
           {'ctx': ctx_hw, 'gid': zid_hw, 'target': tt, 'zoneDef': js("window.__JIU3D__.state.zoneDef && window.__JIU3D__.state.zoneDef.id")})

        # D-4 45° 직교 Z축 체감 속도 보정 실측 — 수평(D/A) vs 수직(S/W) 이동: 330ms 간격 창별 세계 속도 → 최고 안정 속도 비교
        # (섬 맵 하나만 로드하는 새 브라우저 — 헤드리스 SwiftShader 렌더러 메모리 보호)
        pg = fresh(); boot('v5625D3')
        js("window.__JIU3D__.setAuto(false)"); js("window.__JIU3D__.debugNoSpawn(true)")
        PX.wait_for_timeout(300)
        js("(()=>{const A=window.__JIU3D__; A.v5621PortalGo(0.5, 0.60); return 1;})()")
        PX.wait_for_timeout(600)
        pps = js("(()=>{const A=window.__JIU3D__; const s=A.v5625.screen(); const p0=A.worldToScreen(s.x,0,s.z); const p1=A.worldToScreen(s.x+1,0,s.z); const p2=A.worldToScreen(s.x,0,s.z+1); return {pxX:+(p1.x-p0.x).toFixed(2), pxZ:+(p2.y-p0.y).toFixed(2)};})()")
        iso = {'pps': pps, 'runs': {}}
        for key, axis in (('d', 'x'), ('s', 'z')):
            js("(()=>{const A=window.__JIU3D__; A.v5621PortalGo(0.5, 0.60); return 1;})()")
            PX.wait_for_timeout(500)
            PX.keyboard.down(key)
            pts = []
            for _ in range(7):
                PX.wait_for_timeout(330)
                s1 = js("window.__JIU3D__.v5625.screen()"); g1 = js("window.__JIU3D__.state.gameT")
                pts.append((g1, s1['x'], s1['z']))
            PX.keyboard.up(key)
            ws = []
            for i in range(len(pts) - 1):
                dg = pts[i + 1][0] - pts[i][0]
                if dg < 0.04: continue
                dwx = pts[i + 1][1] - pts[i][1]; dwz = pts[i + 1][2] - pts[i][2]
                ws.append({'dg': round(dg, 3), 'dx': round(dwx, 3), 'dz': round(dwz, 3), 'v': round((dx if False else (dwx if axis == 'x' else dwz)) / dg, 3) if False else round((abs(dwx) if axis == 'x' else abs(dwz)) / dg, 3)})
            steady = sorted([w['v'] for w in ws[1:] if w['dg'] >= 0.09])
            spd = max(steady) if steady else (max([w['v'] for w in ws] or [0]))   # 장애물·가속 구간을 지난 안정 최고 속도
            iso['runs'][key] = {'axis': axis, 'windows': ws, 'worldPerGameS': round(spd, 3),
                                'pxPerGameS': round(spd * (pps['pxX'] if axis == 'x' else pps['pxZ']), 1)}
            PX.wait_for_timeout(200)
        DATA['iso'] = iso
        rx = iso['runs']['d']; rz = iso['runs']['s']
        ratio_world = rz['worldPerGameS'] / max(1e-6, rx['worldPerGameS'])
        ok('D06_iso_z_speed_mul', 1.15 <= ratio_world <= 1.40 and rx['worldPerGameS'] > 0.5 and rz['worldPerGameS'] > 0.5,
           {'pxPerWorld': pps, 'x_d': rx['worldPerGameS'], 'z_s': rz['worldPerGameS'],
            'pxPerGameS_x': rx['pxPerGameS'], 'pxPerGameS_z': rz['pxPerGameS'], 'zOverX_worldSpeed': round(ratio_world, 3)})
        errD = js("window.__errors || []")
        print('ERRCHK phaseD:', len(errD), errD[:3], flush=True)
        ok('E04_phaseD_no_errors', len(errD) == 0 and not errs and not bad, {'werr': errD[:3], 'errs': errs[-3:], 'bad': bad[:3]})
    if 'E' in PHASES:
        # ════════════════════════════ Phase E — 몬스터 스폰 자리 어그로 해제·복귀 리시 (#69502·#69514) ════════════════════════════
        pg = fresh(); boot('v5625E')
        js("window.__JIU3D__.v5617.duel.setCompLv('karina', 20)")
        js("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.setAuto(false); window.__JIU3D__.debugTimeMul(2)")
        js("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('bridge_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
        PX.wait_for_timeout(700)
        ldr = js("window.__JIU3D__.v5625.travel().leader")
        js("(a)=>window.__JIU3D__.debugSpawn('poison_goblin', a[0], a[1])", [ldr['x'] + 3.5, ldr['z']])
        PX.wait_for_timeout(1600)
        l1 = js("window.__JIU3D__.v5625.leash()")
        g1 = [x for x in l1 if x['kind'] == 'poison_goblin']
        ok('K01_enemy_aggro_natural', len(g1) == 1 and g1[0]['target'] is not None and g1[0]['leashR'] == 8.0 and g1[0]['returning'] is False and g1[0]['homeDist'] < 5.0,
           {'enemy': g1[0] if g1 else l1})
        # ② 스폰 자리에서 9.2wu 끌어내 유인 → 어그로 해제 + home 복귀
        home = g1[0]
        uv = js("(a)=>window.__JIU3D__.v5616.nav.worldToUV(a[0], a[1])", [home['homeX'] + 9.2, home['homeZ']])
        js("(a)=>window.__JIU3D__.debugMoveEnemyUV(a[0], a[1])", [uv['u'], uv['v']])
        PX.wait_for_timeout(700)
        l2 = js("window.__JIU3D__.v5625.leash()")
        g2 = ([x for x in l2 if x['kind'] == 'poison_goblin'] or l2)[0]
        samples_k = []
        t0 = time.time()
        while time.time() - t0 < 70:
            cur = js("window.__JIU3D__.v5625.leash()")
            c0 = ([x for x in cur if x['kind'] == 'poison_goblin'] or cur)
            if not c0: break
            c0 = c0[0]
            samples_k.append({'t': round(time.time() - t0, 2), 'hd': c0['homeDist'], 'ret': c0['returning'], 'tgt': c0['target'], 'x': c0['x'], 'z': c0['z']})
            if (not c0['returning']) and c0['homeDist'] < 0.9: break
            PX.wait_for_timeout(300)
        last_k = samples_k[-1] if samples_k else None
        hds = [s['hd'] for s in samples_k]
        dec = all(hds[i + 1] <= hds[i] + 0.25 for i in range(len(hds) - 1)) and hds[-1] < hds[0] - 3
        DATA['leash'] = {'native': g1[0] if g1 else None, 'after_move': g2, 'samples': samples_k}
        ok('K02_leash_9wu_breaks_and_returns_home', g2['homeDist'] > 8.0 and g2['returning'] is True and g2['target'] is None
           and last_k is not None and last_k['ret'] is False and last_k['hd'] < 0.9 and dec and last_k['tgt'] is None,
           {'afterMove': {'hd': g2['homeDist'], 'ret': g2['returning'], 'tgt': g2['target']}, 'first': samples_k[0] if samples_k else None, 'last': last_k, 'n': len(samples_k), 'dec': dec})
        shot('leash_return')
        # ③ 정예 10.0 · 보스 12.0 리시 반경
        js("window.__JIU3D__.debugClearAllEnemies()"); PX.wait_for_timeout(300)
        ldr = js("window.__JIU3D__.v5625.travel().leader")
        js("(a)=>window.__JIU3D__.debugSpawn('elite_kobalt', a[0], a[1])", [ldr['x'] + 3.0, ldr['z']])
        js("(a)=>window.__JIU3D__.debugSpawn('goblin_chieftain', a[0], a[1])", [ldr['x'] - 3.0, ldr['z']])
        PX.wait_for_timeout(900)
        l3 = js("window.__JIU3D__.v5625.leash()")
        r_elite = [x for x in l3 if x['kind'] == 'elite_kobalt']; r_boss = [x for x in l3 if x['kind'] == 'goblin_chieftain']
        ok('K03_leash_radius_elite10_boss12', bool(r_elite) and r_elite[0]['leashR'] == 10.0 and bool(r_boss) and r_boss[0]['leashR'] == 12.0,
           {'elite': r_elite[0] if r_elite else None, 'boss': r_boss[0] if r_boss else None})
        js("window.__JIU3D__.debugClearAllEnemies(); window.__JIU3D__.debugTimeMul(1)")
        errE = js("window.__errors || []")
        print('ERRCHK phaseE:', len(errE), errE[:3], flush=True)
        ok('E05_phaseE_no_errors', len(errE) == 0 and not errs and not bad, {'werr': errE[:3], 'errs': errs[-3:], 'bad': bad[:3]})
    try: B['b'].close()
    except Exception: pass

# ════════════════════ 리포트 ════════════════════
passed = sum(1 for r in RES if r['pass']); total = len(RES)
part = {'phases': PHASES, 'version': 'v5.6.25', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'passed': passed, 'total': total, 'allPass': passed == total,
        'elapsedSec': round(time.time() - T0, 1), 'results': RES, 'data': DATA, 'errors': errs[:10], 'bad404': bad[:10]}
os.makedirs(f'{OUT}/_work/parts', exist_ok=True)
for ph in PHASES:
    open(f'{OUT}/_work/parts/part_{ph}.json', 'w', encoding='utf-8').write(json.dumps(part, ensure_ascii=False, indent=1))
print('\n===== [%s] %d/%d %s =====  (%.1fs)' % (PHASES, passed, total, 'ALL PASS' if passed == total else 'FAIL', time.time() - T0), flush=True)
for r in RES:
    if not r['pass']: print('  FAILED:', r['id'], json.dumps(r['detail'], ensure_ascii=False)[:400])
# 전체 5페이즈가 모두 있으면 최종 리포트로 합친다
if all(os.path.exists(f'{OUT}/_work/parts/part_{ph}.json') for ph in 'ABCDE'):
    allres = []; alldata = {}; aerr = []; abad = []; els = 0
    for ph in 'ABCDE':
        prt = json.loads(open(f'{OUT}/_work/parts/part_{ph}.json', encoding='utf-8').read())
        allres.extend(prt['results']); alldata.update(prt['data'] or {}); aerr.extend(prt.get('errors') or []); abad.extend(prt.get('bad404') or []); els += prt.get('elapsedSec') or 0
    p2 = sum(1 for r in allres if r['pass']); t2 = len(allres)
    rep = {'version': 'v5.6.25', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'passed': p2, 'total': t2, 'allPass': p2 == t2, 'elapsedSec': round(els, 1), 'results': allres, 'data': alldata, 'errors': aerr[:10], 'bad404': abad[:10]}
    open(f'{OUT}/v5625_verify_report.json', 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1))
    print('MERGED REPORT: %d/%d %s -> %s/v5625_verify_report.json' % (p2, t2, 'ALL PASS' if p2 == t2 else 'FAIL', OUT), flush=True)
sys.exit(0 if passed == total else 1)
