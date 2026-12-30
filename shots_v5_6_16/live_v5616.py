#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.16 라이브 검증 — HTTP 200 · 배지 3D · v5.6.16 · 3D 아지트 룸(6 GLB) · 등급/분양 · 5×2 카드 영웅 빨강 · 통합 프로필 · 자동 편성 2버튼 · 일괄 합성 대표 영상 · A* 우회(지하묘지) · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_16'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL, 'commit': COMMIT, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()

# 1. HTTP — 배포 반영 대기
live_ok = False; status = None; html = ''
for i in range(90):
    try:
        status, body = get(URL); html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.16' in html and '《JIU ONLINE》 3D · v5.6.16 · 태초의 섬' in html
                and 'assets/jiu3d_hideout_v5616.js?v=5616' in html and 'id="agitRoom"' in html and 'id="heroProfileModal"' in html and 'v5616SetupApi' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5616_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# 2. 자산 라이브 일치 (sha == 로컬)
asset_files = {'index.html': 'index.html', 'assets/jiu3d_hideout_v5616.js?v=5616': 'assets/jiu3d_hideout_v5616.js'}
for g in ['hideout_01_desk_opt.glb', 'hideout_02_chair_opt.glb', 'hideout_03_bed_opt.glb', 'hideout_04_dummy_opt.glb', 'hideout_05_treadmill_opt.glb', 'hideout_06_bench_opt.glb']:
    asset_files['assets/hideout/' + g + '?v=5616'] = 'assets/hideout/' + g
ast = {}; assets_ok = True
for k, lp in asset_files.items():
    try:
        st, bb = get(URL + k)
        same = hashlib.sha256(bb).hexdigest() == hashlib.sha256(open(f'{ROOT}/{lp}', 'rb').read()).hexdigest()
        ast[k] = {'status': st, 'bytes': len(bb), 'same_local': same}
        if st != 200 or not same: assets_ok = False
    except Exception as e:
        ast[k] = {'err': str(e)[:120]}; assets_ok = False
rep['assets_count'] = len(asset_files); rep['assets_all_same'] = assets_ok
rep['assets_bad'] = [k for k, v in ast.items() if not (v.get('status') == 200 and v.get('same_local'))]
print('assets_ok', assets_ok, 'n', len(asset_files), 'bad', rep['assets_bad'], flush=True)

checks = {}
def ck(name, cond, detail=None):
    checks[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:340])), flush=True)

errs = []; bad = []
if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(120000)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v5616live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); page.wait_for_timeout(900)
        for _ in range(40):
            try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
            except Exception: pass
            st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'): page.wait_for_timeout(250); continue
            if st.get('playing'): break
            page.wait_for_timeout(150)
        page.wait_for_timeout(600)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
        page.wait_for_timeout(300)

        info = page.evaluate("window.__JIU3D__.v5616.info()")
        rep['info'] = {k: info.get(k) for k in ('version', 'title', 'badge', 'scripts', 'hasHideout', 'partyMax')}
        ck('L01_version_badge_title_5616_live', info['version'] == 'v5.6.16' and info['badge'].strip() == '3D · v5.6.16' and 'v5.6.16' in info['title'] and info['hasHideout'] and info['scripts'] == ['assets/jiu3d_hideout_v5616.js?v=5616'],
           rep['info'])

        # ① 3D 아지트 룸 (라이브에서 6 GLB 로드)
        page.click('#btnAgit'); page.wait_for_timeout(3200)
        hi = page.evaluate("window.__JIU3D__.v5616.hideout.info()")
        rep['hideout'] = {k: hi.get(k) for k in ('open', 'ready', 'tier', 'scale', 'modelErrors', 'fail', 'domOpen', 'hudText')} | {'loaded': [m['id'] for m in hi['models'] if m['loaded']], 'files': [m['file'] for m in hi['models']]}
        ck('L02_live_agit_btn_opens_3d_room_6glb', hi['open'] and hi['ready'] and hi['domOpen'] and len(hi['models']) == 6 and all(m['loaded'] for m in hi['models']) and not hi['modelErrors'] and not hi['fail'] and hi['tier'] == 1,
           {'loaded': rep['hideout']['loaded'], 'errs': hi['modelErrors']})
        ck('L03_live_agit_hud_tier1_15pyeong_buff_trainlock', ('일반 1등급' in hi['hudText']) and ('15평' in hi['hudText']) and ('버프 공 +1 · EXP +5% · 회복 +10%' in hi['hudText']) and ('체력단련장 2등급 해금' in hi['hudText']) and ('사냥터 복귀' in hi['hudText']),
           hi['hudText'][:200])
        page.screenshot(path=f'{OUT}/live_v5616_agit_tier1.png')
        # 등급 2 → 체력단련장 개방 6종 전부 + 상주(동료 2명 지급 후)
        page.evaluate("""(()=>{const A=window.__JIU3D__; for (const id of ['bella','kartoon']) A.v5615.grantHero(id); A.debugSetParty([]); return 1;})()""")
        page.wait_for_timeout(400)
        page.evaluate("window.__JIU3D__.v5616.hideout.setTier(2)"); page.wait_for_timeout(2600)
        t2 = page.evaluate("(()=>{const A=window.__JIU3D__; const s=A.v5616.hideout.snapshot(); const i=A.v5616.hideout.info(); return {tier:s.tier, pyeong:s.def.pyeong, scale:s.roomScale, train:s.trainUnlocked, lockHidden:document.getElementById('agitGymLock').hidden, hud:document.getElementById('agitRoomHud').innerText.replace(/\\s+/g,' ').trim(), rendered:i.residents.map(r=>r.name), count:s.residents};})()")
        rep['hideout_t2'] = t2
        ck('L04_live_tier2_30pyeong_scale_sqrt2_train_open_residents', t2['tier'] == 2 and t2['pyeong'] == 30 and abs(t2['scale'] - 1.4142) < 0.01 and t2['train'] and t2['lockHidden'] and ('30평' in t2['hud']) and ('체력단련장 개방' in t2['hud']) and len(t2['rendered']) >= 1,
           {'hud': t2['hud'][:180], 'residents': t2['rendered']})
        page.screenshot(path=f'{OUT}/live_v5616_agit_tier2.png')
        # 등급/분양 패널
        page.click('#agitTierBtn'); page.wait_for_timeout(450)
        pan = page.evaluate("(()=>{const p=document.getElementById('agitRoomPanel'); return {hidden:p.hidden, rows:p.querySelectorAll('.hr-trow').length, sw:p.scrollWidth, cw:p.clientWidth, txt:p.innerText.replace(/\\s+/g,' ').trim().slice(0,160)};})()")
        page.screenshot(path=f'{OUT}/live_v5616_agit_panel.png')
        ck('L05_live_tier_panel_5rows', (not pan['hidden']) and pan['rows'] == 5 and pan['sw'] <= pan['cw'] + 1 and ('1~5등급' in pan['txt']), {'rows': pan['rows'], 'txt': pan['txt'][:120]})
        page.click('#agitTierBtn'); page.wait_for_timeout(200)
        page.click('#agitReturn'); page.wait_for_timeout(500)
        ret = page.evaluate("(()=>{const el=document.getElementById('agitRoom'); return {hidden:el.hidden, open:window.__JIU3D__.v5616.hideout.isOpen(), playing:!!window.__JIU3D__.state.playing};})()")
        ck('L06_live_return_btn_closes_room', ret['hidden'] and not ret['open'] and ret['playing'], ret)

        # ⑤ 5×2 소환 결과 카드 색 (영웅 #ff4d57) + ④ 카드 탭 통합 프로필 (카르툰)
        MIX10 = [['hidden', 'seiren'], ['legend', 'bella'], ['epic', 'kartoon'], ['epic', 'garent'], ['rare', 'lancer_rare_m'],
                 ['uncommon', 'magic03_m'], ['uncommon', 'magic05_m_mage'], ['common', 'normal01_m'], ['common', 'normal02_f'], ['common', 'assassin_common_f']]
        page.evaluate("window.__JIU3D__.openSheet('summon')"); page.wait_for_timeout(500)
        page.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", MIX10); page.wait_for_timeout(600)
        page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(900)
        cards = page.evaluate("""(()=>{ const cs=[...document.querySelectorAll('#pullResult .card.pc')]; const out={}; for (const c of cs){ const gd=c.dataset.grade; const s=getComputedStyle(c); out[gd]=out[gd]||{n:0, border:s.borderColor, pc:s.getPropertyValue('--pc').trim()}; out[gd].n++; } return {n:cs.length, byGrade:out}; })()""")
        rep['cards'] = cards
        bg = cards['byGrade']
        ck('L07_live_summon_cards_epic_red_legend_purple_hidden_gold', cards['n'] == 10 and bg.get('epic', {}).get('border') == 'rgb(255, 77, 87)' and bg.get('epic', {}).get('pc') == '#ff4d57' and bg.get('legend', {}).get('pc') == '#c07cff' and bg.get('hidden', {}).get('pc') == '#ffd25a' and bg.get('common', {}).get('pc') == '#8e9bb0',
           {k: (v['n'], v['pc']) for k, v in bg.items()})
        page.screenshot(path=f'{OUT}/live_v5616_summon_cards.png')
        kc = page.evaluate("""()=>{const c=document.querySelector('#pullResult .card.pc[data-key="kartoon"]'); return c? c.dataset.cid: null;}""")
        if kc:
            page.evaluate("(cid)=>{ const c=document.querySelector('#pullResult .card.pc[data-cid=\"'+cid+'\"]'); if(c) c.click(); }", kc); page.wait_for_timeout(500)
        pi = page.evaluate("window.__JIU3D__.v5616.profile.info()")
        rep['profile'] = {k: pi.get(k) for k in ('open', 'key', 'hero', 'hasStory', 'sections', 'slots', 'bars', 'speechLines', 'rels', 'cardRect', 'scroll')}
        ck('L08_live_card_tap_opens_integrated_profile_kartoon', pi.get('open') and pi.get('key') == 'kartoon' and pi.get('hasStory') and pi.get('sections') == 3 and pi.get('slots') == 10 and pi.get('bars') == 7 and pi.get('speechLines') == 3 and pi.get('rels') >= 1 and ('과거사' in pi.get('text', '')) and ('동기' in pi.get('text', '')) and pi['cardRect']['bottom'] <= pi['cardRect']['vh'] and pi['scroll']['sh'] <= pi['scroll']['ch'] + 2,
           rep['profile'])
        page.screenshot(path=f'{OUT}/live_v5616_profile_kartoon.png')
        page.evaluate("window.__JIU3D__.v5616.profile.close()"); page.wait_for_timeout(200)
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(200)

        # ③ [편성] 자동 편성 2버튼
        page.evaluate("window.__JIU3D__.debugSetParty([])"); page.wait_for_timeout(200)
        page.evaluate("document.getElementById('btnParty').click()"); page.wait_for_timeout(500)
        pbar = page.evaluate("window.__JIU3D__.v5616.autoParty.info()")
        page.screenshot(path=f'{OUT}/live_v5616_party_autobar.png')
        page.evaluate("document.querySelector('#partyAutoBar [data-by=\"power\"]').click()"); page.wait_for_timeout(500)
        pfill = page.evaluate("window.__JIU3D__.v5616.autoParty.info()")
        ck('L09_live_party_autofill_2buttons_works', pbar['bar'] and pbar['buttons'] == ['전투력순', '등급순'] and len(pfill['party']) == 1 and pbar['partyMax'] == 1, {'before': pbar['party'], 'after': pfill['party']})
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(200)

        # ⑥ 합성 TEST 칩 + 스킬북 일괄 합성 대표 시네마틱
        page.evaluate("document.getElementById('btnSynth').click()"); page.wait_for_timeout(600)
        trow = page.evaluate("(()=>{const r=document.getElementById('testGrantRow'); if(!r) return null; const b=r.querySelector('.tg'); const bb=b.getBoundingClientRect(); return {text:b.textContent.trim(), h:Math.round(bb.height), top:Math.round(bb.top), vis: bb.top>=0 && bb.bottom<=innerHeight && bb.width>0};})()")
        page.evaluate("document.querySelector('.v56-tab[data-tab=\"book\"]').click()"); page.wait_for_timeout(400)
        page.evaluate("document.querySelector('#testGrantRow [data-act=\"test-grant-book\"]').click()"); page.wait_for_timeout(500)
        page.evaluate("(()=>{const b=document.querySelector('[data-act=\"synth-bk-grade\"][data-grade=\"1\"]'); if(b) b.click(); return !!b;})()"); page.wait_for_timeout(400)
        page.evaluate("document.querySelector('[data-act=\"synth-batch-bk\"]').click()"); page.wait_for_timeout(800)
        fc = page.evaluate("(()=>{const A=window.__JIU3D__; const F=A.fusionInfo(); const v=document.getElementById('fusionVideo'); return {active:!!F.active, phase:F.phase, kind:F.kind, rarity:F.rarity, video:F.videoName, lastBatch:A.v5616.fusion.lastBatch(), videoHidden:document.getElementById('fusionCine').hidden, src:(v.getAttribute('src')||'')};})()")
        rep['synth'] = {'test_row': trow, 'fusion': fc}
        page.screenshot(path=f'{OUT}/live_v5616_batch_cine.png')
        ck('L10_live_TEST_chip_visible_and_batch_cine_plays', trow and trow['text'] == '+매직 스킬북 200권' and trow['vis'] and trow['h'] >= 30 and fc['active'] and fc['kind'] == 'book' and fc['lastBatch'] and fc['lastBatch']['from'] == 'batch' and (not fc['videoHidden']) and ('jiu_book' in fc['src']),
           {'test': trow, 'fusion': {k: fc.get(k) for k in ('active', 'phase', 'kind', 'video', 'lastBatch', 'src')}})
        try: page.evaluate("(()=>{const f=document.getElementById('fusionSkip'); if(f) f.click(); return 1;})()")
        except Exception: pass
        page.wait_for_timeout(900)
        try: page.evaluate("(()=>{const f=document.getElementById('fusionSkip'); if(f) f.click(); return 1;})()")
        except Exception: pass
        page.wait_for_timeout(700)
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(300)

        # ② ② 잿빛 지하묘지 — A* 우회 경로 실측 (라이브)
        page.evaluate("window.__JIU3D__.switchMap('catacomb')")
        st2 = None
        for _ in range(90):
            st2 = page.evaluate("(()=>{const A=window.__JIU3D__; const s=A.getStats?A.getStats():{}; const m=A.v5616.nav.stats(); return {map:(s.map||''), navReady:m.navReady};})()")
            if st2.get('map') == 'catacomb' and st2.get('navReady'):
                break
            page.wait_for_timeout(500)
        page.wait_for_timeout(800)
        for _ in range(6):
            page.evaluate("""(()=>{const A=window.__JIU3D__; try{ const m=A.v5613.modalInfo(); if(m && m.open){ const o=(m.options||[]).find(x=>x.visible); if(o) A.v5613.clickOption(o.key); else A.v5613.closeModal(); } }catch(e){} return 1; })()"""); page.wait_for_timeout(200)
        navp = page.evaluate("""(()=>{const N=window.__JIU3D__.v5616.nav; const a=N.uvToWorld(0.345, 0.335), b=N.uvToWorld(0.345, 0.420); const seg=N.segClear(a.x,a.z,b.x,b.z); const path=N.path(a.x,a.z,b.x,b.z); return {segDirectClear:seg, astar:path, navReady:N.stats().navReady};})()""")
        rep['nav'] = navp
        page.screenshot(path=f'{OUT}/live_v5616_catacomb.png')
        ck('L11_live_catacomb_railing_astar_detour_path', st2.get('map') == 'catacomb' and st2.get('navReady') and (not navp['segDirectClear']) and navp['astar'] and len(navp['astar']) >= 3,
           {'seg': navp['segDirectClear'], 'path': navp['astar']})

        # 회귀 스모크 — v5613 · v5615 API
        i13 = page.evaluate("window.__JIU3D__.v5613.info()")
        i15 = page.evaluate("window.__JIU3D__.v5615.info()")
        ck('L12_live_regression_v5613_v5615_smoke', i13['ready'] and i13['packLines'] == 200 and (i15.get('heroes') == 15), {'pack': i13['packLines'], 'heroes': i15.get('heroes')})
        b.close()
else:
    ck('L00_http_200_v5616_in_html', False, rep['http'])

ck('L13_assets_all_same_local_8files', assets_ok and len(asset_files) == 8, {'n': len(asset_files), 'bad': rep['assets_bad']})
ck('L14_zero_page_errors', len(errs) == 0, errs[:5])
ck('L15_zero_404', len(bad) == 0, bad[:5])
passed = sum(1 for v in checks.values() if v['ok']); total = len(checks)
rep['checks'] = checks; rep['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
rep['livepass'] = bool(live_ok and assets_ok and passed == total)
json.dump(rep, open(f'{OUT}/live_v5616_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== LIVE %s %d/%d PASS — %.0fs ===' % ('LIVEPASS True' if rep['livepass'] else 'LIVEPASS False', passed, total, time.time() - t0), flush=True)
if not rep['livepass']: print('FAILED:', [k for k, v in checks.items() if not v['ok']], flush=True)
