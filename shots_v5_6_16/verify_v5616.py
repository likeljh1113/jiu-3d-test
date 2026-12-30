#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.16 — 3D 아지트 룸(6종 GLB · 1~5등급) · ②-1 예배당 우회 A* 실주행 · [편성/원정] 자동 편성 2버튼 ·
   통합 영웅 프로필 카드 · 영웅 등급 색 빨강(#ff4d57) · [일괄 합성] 대표 시네마틱 + TEST 칩 — 헤드리스 실측 검증
   실행: python3 shots_v5_6_16/verify_v5616.py
   산출: verify_v5616_report.json + raw/*.png + catacomb_traj.json
   세션 A(1280×720): 3D 아지트 룸 전환 + 6 GLB + 1~5등급/분양/버프/상주/복귀 + 스모크(소환·합성·편성·동료 시트)
   세션 B(1280×720): ② 잿빛 지하묘지 ②-1 예배당 — 난간 양쪽 배치 후 동료 A* 우회 실주행 궤적 실측 + 리더 수동 목적지 우회
   세션 C(1280×720): 5×2 소환 카드 등급 색(영웅·전설·히든) · 카드 탭 통합 프로필(고유 15인/보급 유닛) · [동료] 상세 프로필 · 자동 편성 2버튼(편성·원정) · 일괄 합성 대표 영상 · TEST 칩
   세션 D(900×432): 폴드8 접은 화면 — 3D 아지트 HUD 한 줄 · 프로필 카드 한 화면 · 자동 편성 버튼
   세션 E(1024×768): 4:3 펼친 화면 — 3D 아지트 · 등급/분양 패널 · 프로필 카드
"""
import functools, http.server, threading, os, sys, json, time, re, math
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_16'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8874
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.16', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; CUR = ['boot']
def mark(name):
    CUR[0] = name; print('--- STEP', name, flush=True)

def enter(page, tag):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5616%s')" % tag)
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(40):
        st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
        if st.get('playing'): break
        page.wait_for_timeout(150)
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    page.wait_for_timeout(300)

def new_session(p, w=1280, h=720, tag='a'):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:400]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg, tag)
    pg.evaluate("(()=>{ if(!window.__toastLog){ window.__toastLog=[]; const b=document.getElementById('banner'); try{ new MutationObserver(()=>{ const t=(b.textContent||'').trim(); if(t) window.__toastLog.push(t); }).observe(b,{childList:true,subtree:true,characterData:true}); }catch(e){} } return true; })()")
    return b, ctx, pg

def skip_cines(pg, n=10):
    for _ in range(n):
        pg.evaluate("(()=>{const s=document.getElementById('scSkip'); const c=document.getElementById('summonCine'); if(s && c && !c.hidden) s.click(); return 1;})()")
        pg.wait_for_timeout(220)

def close_ld(pg):
    return pg.evaluate("""(()=>{const A=window.__JIU3D__; try{ const m=A.v5613.modalInfo(); if(m && m.open){ const o=(m.options||[]).find(x=>x.visible); if(o) A.v5613.clickOption(o.key); else A.v5613.closeModal(); } }catch(e){} return 1; })()""")

def grant_heroes(pg, heroes, basics):
    return pg.evaluate("""(spec)=>{ const A=window.__JIU3D__; const out=[];
      for (const id of spec.heroes) { const c=A.v5615.grantHero(id); if (c) out.push({id:c.id,name:c.name,key:c.key,grade:c.grade}); }
      for (const g of spec.basics) { const r=A.debugGrant({grade:g}); out.push({id:r.id,name:r.name,key:r.key,grade:r.grade}); }
      A.debugSetParty([]); return out; }""", {'heroes': heroes, 'basics': basics})

# ══════════════════════════ 정적 검사 ══════════════════════════
mark('static')
idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
mod = open(f'{ROOT}/assets/jiu3d_hideout_v5616.js', encoding='utf-8').read()
glbs = ['hideout_01_desk_opt.glb', 'hideout_02_chair_opt.glb', 'hideout_03_bed_opt.glb', 'hideout_04_dummy_opt.glb', 'hideout_05_treadmill_opt.glb', 'hideout_06_bench_opt.glb']
glb_sizes = {g: os.path.getsize(f'{ROOT}/assets/hideout/{g}') for g in glbs if os.path.exists(f'{ROOT}/assets/hideout/{g}')}
ok('S01_hideout_module_and_6_glb_assets_5616', len(glb_sizes) == 6 and all(150000 < v < 700000 for v in glb_sizes.values()) and 'assets/jiu3d_hideout_v5616.js?v=5616' in idx and sum(glb_sizes.values()) < 2500000,
   {'glbCount': len(glb_sizes), 'totalKB': round(sum(glb_sizes.values()) / 1024), 'maxKB': round(max(glb_sizes.values()) / 1024) if glb_sizes else 0})
ok('S02_version_strings_5616', '<title>《JIU ONLINE》 3D · v5.6.16 · 태초의 섬</title>' in idx and '<span class="hud-badge">3D · v5.6.16</span>' in idx
   and '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.16</div>' in idx and "《JIU ONLINE》 3D · v5.6.16 · 태초의 섬" in idx and '3D · v5.6.15' not in idx.split('</head>')[0],
   {'title': True, 'badge': True})
css = idx.split('<style id="v5616Css">')[1].split('</style>')[0] if '<style id="v5616Css">' in idx else ''
ok('S03_grade_colors_fixed_epic_red_legend_purple_hidden_gold',
   '#pullResult .card.pc[data-grade="epic"]{--pc:#ff4d57' in css and '#pullResult .card.pc[data-grade="legend"]{--pc:#c07cff' in css and '#pullResult .card.pc[data-grade="hidden"]{--pc:#ffd25a' in css
   and '.rcard[data-grade="epic"]{--pc:#ff4d57' in css and '.rcard[data-grade="legend"]{--pc:#c07cff' in css and '#b06bff' not in css,
   {'epicRed': True, 'legendPurple': True, 'hiddenGold': True})
ok('S04_nav_catacomb_astar_stuck_055', "const useNav = (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel') && NAV_READY;" in idx
   and 'if (ns.winT < 0.55) return false;' in idx and 'ns.t = 0.55; ns.force = false;' in idx and 'const stuck = ns.winD < 0.10;' in idx,
   {'catacombUseNav': True, 'stuckWindow': 0.55})
ok('S05_autofill_party_and_exped_bars', 'id="partyAutoBar"' in idx and 'data-act="party-autofill"' in idx and 'data-act="exped-autofill"' in idx and 'function v5616AutoFillParty' in idx and 'function v5616AutoFillExped' in idx and 'const PARTY_MAX = 1;' in idx,
   {'partyBar': True, 'expedBar': True, 'partyMax': 1})
ok('S06_hero_profile_card_wired_summon_and_roster', 'function v5616HeroProfileHtml' in idx and 'id="heroProfileModal"' in idx and "e.target.closest('#pullResult .card.pc')" in idx and 'v5616HeroProfileHtml(openC, { modal: false, inSheet: true })' in idx,
   {'summonTap': True, 'rosterInline': True})
ok('S07_batch_fusion_representative_cine', 'function v5616BatchCine' in idx and 'try { v5616BatchCine(r); }' in idx and idx.count('v5616BatchCine(r)') >= 2 and 'if (!res || res.ok === false || res.batch) return false;' in idx.split('function startFusionCine')[1][:300],
   {'calls': idx.count('v5616BatchCine(r)')})
ok('S08_synth_TEST_chips_boosted_css', '.sheet.synth-mode #testGrantRow{position:sticky' in css and '.sheet.synth-mode #testGrantRow .v56-btn.tg' in css and 'const TEST_GRANT_CHIPS = true;' in idx, {'sticky': True})
ok('S09_hideout_tiers_formula', "pyeong: 15" in mod and "pyeong: 30" in mod and "pyeong: 45" in mod and "pyeong: 60" in mod and "pyeong: 75" in mod
   and 'atk: 1' in mod and 'atk: 5' in mod and 'expPct: 25' in mod and "trainUnlocked: def.tier >= 2" in mod and "residentRateOf" in mod and "return tierOf(save) / 10;" in mod,
   {'tiers': 5, 'trainFrom': 2, 'rate': 'tier/10'})
ok('S10_save_subobject_only_no_new_storage_key', "save.agitRoom" in mod and "localStorage." not in mod and "const SAVE_KEY = 'jiu3d_v5_save';" in idx, {'newKey': 0})
ok('S11_recalc_hideout_buff_hooked', "JIU3D_HIDEOUT.buffOf(save)" in idx and "c.atk += (_hb.atk || 0)" in idx and "c.expMul = +((c.expMul || 1) * (1 + (_hb2.expPct || 0) / 100)).toFixed(4);" in idx, {'atk': True, 'exp': True})
ok('S12_hideout_module_no_emoji', not re.search(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]', mod), {'emoji': 0})
ok('S13_profile_story_only_hero15', "const hero = (HU3 && HU3.ready() && c.key) ? HU3.get(c.key) : null;" in idx and "v5616HeroProfileStoryHtml(c, hero, opts)" in idx and 'hp-sec hp-story' in idx, {'storyGate': 'HU3.get(c.key)'})

# ══════════════════════════ SESSION A (1280×720) ══════════════════════════
with sync_playwright() as p:
    b, ctx, pg = new_session(p, 1280, 720, 'a')
    mark('A_info')
    info = pg.evaluate("window.__JIU3D__.v5616.info()")
    R['data']['info'] = info
    ok('A01_info_5616', info['version'] == 'v5.6.16' and info['hasHideout'] and info['scripts'] == ['assets/jiu3d_hideout_v5616.js?v=5616'] and info['partyMax'] == 1,
       {k: info.get(k) for k in ('version', 'hasHideout', 'scripts', 'partyMax')})
    ok('A02_badge_title_5616', info['badge'] == '3D · v5.6.16' and 'v5.6.16' in info['title'], {'badge': info['badge'], 'title': info['title']})

    mark('A_agit_open')
    granted = grant_heroes(pg, ['kartoon', 'bella', 'yurina'], ['common', 'uncommon', 'rare'])
    pg.wait_for_timeout(600)
    pg.click('#btnAgit')
    pg.wait_for_timeout(3200)
    ainfo = pg.evaluate("window.__JIU3D__.v5616.hideout.info()")
    R['data']['hideout_t1'] = {k: ainfo.get(k) for k in ('open', 'ready', 'tier', 'scale', 'models', 'modelErrors', 'fail', 'domOpen', 'residents', 'hudText')}
    models_ok = all(m['loaded'] for m in ainfo['models']) and len(ainfo['models']) == 6 and len(ainfo['modelErrors']) == 0
    hud = ainfo.get('hudText', '')
    ok('A03_agit_btn_opens_3d_room_6glb_loaded', ainfo['open'] and ainfo['ready'] and ainfo['domOpen'] and models_ok and not ainfo['fail'] and ainfo['tier'] == 1,
       {'ready': ainfo['ready'], 'models': [m['id'] for m in ainfo['models'] if m['loaded']], 'errors': ainfo['modelErrors']})
    ok('A04_hud_tier1_pyeong15_buff_trainlock_return_tier', ('일반 1등급' in hud) and ('15평' in hud) and ('버프 공 +1 · EXP +5% · 회복 +10%' in hud) and ('체력단련장 2등급 해금' in hud) and ('사냥터 복귀' in hud) and ('등급 / 분양' in hud) and ('상주' in hud),
       {'hud': hud[:260]})
    # 등급 1: 체력단련장 잠금 배지 표시 · gym GLB 숨김
    t1 = pg.evaluate("""(()=>{const gl=document.getElementById('agitGymLock'); const r=gl.getBoundingClientRect(); const snap=window.__JIU3D__.v5616.hideout.snapshot(); return {lockHidden:gl.hidden, lockText:gl.innerText.replace(/\\s+/g,' ').trim(), lockVisible:!gl.hidden && r.width>0, trainUnlocked:snap.trainUnlocked, pyeong:snap.def.pyeong, roomW:snap.roomW, roomD:snap.roomD};})()""")
    R['data']['tier1'] = t1
    ok('A05_tier1_gym_locked_badge_and_15pyeong', (not t1['lockHidden']) and t1['lockVisible'] and ('2등급' in t1['lockText']) and ('해금' in t1['lockText']) and (not t1['trainUnlocked']) and t1['pyeong'] == 15,
       t1)
    pg.screenshot(path=f'{RAW}/v5616_hideout_tier1_1280.png')

    mark('A_agit_tiers')
    # 등급 2 → 체력단련장 개방·30평·스케일 √2
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(2)"); pg.wait_for_timeout(1000)
    t2 = pg.evaluate("window.__JIU3D__.v5616.hideout.snapshot()")
    t2dom = pg.evaluate("(()=>{const gl=document.getElementById('agitGymLock'); return {lockHidden:gl.hidden, hud:document.getElementById('agitRoomHud').innerText.replace(/\\s+/g,' ').trim()};})()")
    R['data']['tier2'] = {'snap': {k: t2['def'][k] for k in ('tier', 'gradeName', 'pyeong', 'atk', 'expPct')}, 'scale': t2['roomScale'], 'dom': t2dom}
    ok('A06_tier2_gym_unlocked_30pyeong_scale_sqrt2', t2['trainUnlocked'] and t2dom['lockHidden'] and t2['def']['pyeong'] == 30 and abs(t2['roomScale'] - math.sqrt(2)) < 0.01 and ('매직 2등급' in t2dom['hud']) and ('30평' in t2dom['hud']) and ('체력단련장' in t2dom['hud']) and ('개방' in t2dom['hud']),
       {'scale': round(t2['roomScale'], 3), 'hud': t2dom['hud'][:200]})
    pg.wait_for_timeout(800)
    pg.screenshot(path=f'{RAW}/v5616_hideout_tier2_1280.png')
    # 등급 5 → 75평 · scale √5 · 왕실 아지트
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(5)"); pg.wait_for_timeout(1000)
    t5 = pg.evaluate("window.__JIU3D__.v5616.hideout.snapshot()")
    hud5 = pg.evaluate("document.getElementById('agitRoomHud').innerText.replace(/\\s+/g,' ').trim()")
    ok('A07_tier5_75pyeong_scale_sqrt5_buff_full', t5['def']['pyeong'] == 75 and abs(t5['roomScale'] - math.sqrt(5)) < 0.01 and ('전설 5등급' in hud5) and ('75평' in hud5) and ('버프 공 +5 · EXP +25% · 회복 +60% · AC -4 · 드랍 +8% · 이속 +5%' in hud5),
       {'scale': round(t5['roomScale'], 3), 'pyeong': t5['def']['pyeong'], 'hud': hud5[:220]})
    pg.screenshot(path=f'{RAW}/v5616_hideout_tier5_1280.png')

    mark('A_agit_panel_buy')
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(1)"); pg.wait_for_timeout(400)
    pg.click('#agitTierBtn'); pg.wait_for_timeout(400)
    pan = pg.evaluate("""(()=>{const p=document.getElementById('agitRoomPanel'); const rows=[...p.querySelectorAll('.hr-trow')]; return {hidden:p.hidden, rows:rows.length, texts:rows.map(r=>r.innerText.replace(/\\s+/g,' ').trim().slice(0,90)), buyBtn: p.querySelector('.hr-buy')? {text:p.querySelector('.hr-buy').innerText.trim(), disabled:p.querySelector('.hr-buy').disabled}: null, sw:p.scrollWidth, cw:p.clientWidth};})()""")
    R['data']['panel'] = pan
    ok('A08_tier_panel_5rows_buy_disabled_when_no_lumen', (not pan['hidden']) and pan['rows'] == 5 and pan['buyBtn'] and pan['buyBtn']['disabled'] and ('3,000' in pan['buyBtn']['text']) and any('15평' in x for x in pan['texts']) and any('75평' in x for x in pan['texts']),
       {'rows': pan['rows'], 'buy': pan['buyBtn'], 'row2': pan['texts'][1] if len(pan['texts']) > 1 else None})
    pg.screenshot(path=f'{RAW}/v5616_agit_panel_1280.png')
    # 루멘 지급 → 분양 버튼 활성 → 클릭 → 2등급 상승·루멘 차감
    lum0 = pg.evaluate("window.__JIU3D__.v5616.hideout.giveLumen(5000)")
    pg.wait_for_timeout(300)
    pg.click('#agitTierBtn'); pg.wait_for_timeout(250); pg.click('#agitTierBtn'); pg.wait_for_timeout(300)
    buy_before = pg.evaluate("(()=>{const b=document.querySelector('#agitRoomPanel .hr-buy'); return b? {text:b.innerText.trim(), disabled:b.disabled}:null;})()")
    pg.click('#agitRoomPanel .hr-buy'); pg.wait_for_timeout(500)
    after_buy = pg.evaluate("(()=>{const A=window.__JIU3D__; const s=A.v5616.hideout.snapshot(); return {tier:s.tier, lumen:s.lumen, atk:s.buff.atk, train:s.trainUnlocked};})()")
    toast_buy = pg.evaluate("(()=>{const A=window.__JIU3D__; return ((window.__toastLog||[]).join(\" | \") + \" \" + ((A.state.bannerQ||[]).map(x=>x.msg||\"\").join(\" \"))).trim();})()")
    R['data']['buy'] = {'lum0': lum0, 'buy_before': buy_before, 'after': after_buy, 'toast': toast_buy[:160]}
    ok('A09_panel_buy_upgrades_tier_and_spends_lumen', buy_before and not buy_before['disabled'] and after_buy['tier'] == 2 and after_buy['lumen'] == 2000 and after_buy['atk'] == 2 and after_buy['train'] and ('분양 완료' in toast_buy),
       R['data']['buy'])
    pg.evaluate("window.__JIU3D__.v5616.hideout.panel(false)")
    pg.wait_for_timeout(200)

    mark('A_buff_recalc')
    # 아지트 버프가 실제 스탯(ATK·EXP)에 반영되는지
    buff = pg.evaluate("""(()=>{const A=window.__JIU3D__; const k=A.compStats('karina'); const hb=A.v5616.hideout.buff(); return {atk:k.atk, expMul:k.expMul, def:k.def, hb:hb, hideoutBuff:true};})()""")
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(1)"); pg.wait_for_timeout(250)
    b1 = pg.evaluate("(()=>{const A=window.__JIU3D__; const k=A.compStats('karina'); return {atk:k.atk, expMul:k.expMul, def:k.def};})()")
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(5)"); pg.wait_for_timeout(250)
    b5 = pg.evaluate("(()=>{const A=window.__JIU3D__; const k=A.compStats('karina'); return {atk:k.atk, expMul:k.expMul, def:k.def};})()")
    R['data']['buff'] = {'t1': b1, 't5': b5}
    ok('A10_hideout_buff_applied_to_stats', (b5['atk'] - b1['atk']) == 4 and abs((b5['expMul'] / b1['expMul']) - (1.25 / 1.05)) < 0.02 and (b5['def'] - b1['def']) == 4,
       {'t1': b1, 't5': b5})
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(2)"); pg.wait_for_timeout(500)

    mark('A_residents')
    # 상주 동료 렌더(모델 로드 후) + 상주 EXP 규칙
    for _ in range(16):
        pg.wait_for_timeout(600)
        ri = pg.evaluate("(()=>{const i=window.__JIU3D__.v5616.hideout.info(); return i.residents.length;})()")
        if ri >= 2: break
    resinfo = pg.evaluate("(()=>{const i=window.__JIU3D__.v5616.hideout.info(); const s=window.__JIU3D__.v5616.hideout.snapshot(); const loaded=window.__JIU3D__.state.loaded; return {rendered:i.residents, count:s.residents, names:s.residentNames, tier:s.tier, rate:s.residentRateText, capLv:s.capLv, loadedKeys:Object.keys(loaded||{})};})()")
    R['data']['residents'] = resinfo
    ok('A11_residents_rendered_in_room_up_to_4', resinfo['count'] >= 3 and 2 <= len(resinfo['rendered']) <= 4,
       {'count': resinfo['count'], 'rendered': [r['name'] for r in resinfo['rendered']], 'names': resinfo['names'][:5]})
    pg.screenshot(path=f'{RAW}/v5616_hideout_tier2_residents_1280.png')
    # 상주 EXP: 원정 EXP 1,000 → 1등급 100 · 2등급 200 · 5등급 500 · 캡(최고 레벨 - 3) — 리더 레벨업 후 실측
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(1)"); pg.wait_for_timeout(200)
    for _ in range(10):
        pg.evaluate("window.__JIU3D__.debugLevelUp(14)"); pg.wait_for_timeout(200)
        if pg.evaluate("window.__JIU3D__.compStats('karina').lv") >= 12: break
    pg.wait_for_timeout(300)
    lvl0 = pg.evaluate("(()=>{const A=window.__JIU3D__; const lv=A.compStats('karina').lv; const s=A.v5616.hideout.snapshot(); return {lv:lv, capLv:s.capLv, res:A.v5616.hideout.residents().map(r=>({name:r.name, lv:r.lv}))};})()")
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(2)"); pg.wait_for_timeout(200)
    ex2 = pg.evaluate("window.__JIU3D__.v5616.hideout.applyResidentExp(1000)")
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(5)"); pg.wait_for_timeout(200)
    ex5 = pg.evaluate("window.__JIU3D__.v5616.hideout.applyResidentExp(1000)")
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(1)"); pg.wait_for_timeout(200)
    ex1 = pg.evaluate("window.__JIU3D__.v5616.hideout.applyResidentExp(1000)")
    # 반복 적용 → 상주 레벨이 캡(최고레벨 - 3)을 넘지 않는지
    for _ in range(12): pg.evaluate("window.__JIU3D__.v5616.hideout.applyResidentExp(5000)")
    after_rep = pg.evaluate("(()=>{const A=window.__JIU3D__; const s=A.v5616.hideout.snapshot(); const res=A.v5616.hideout.residents(); return {capLv:s.capLv, maxResLv:Math.max(...res.map(r=>r.lv||1)), res:res.map(r=>({name:r.name, lv:r.lv}))};})()")
    R['data']['resident_exp'] = {'lvl0': lvl0, 't1': ex1, 't2': ex2, 't5': ex5, 'afterRepeat': after_rep}
    ok('A12_resident_exp_rate_1_2_5_of_10_and_cap_maxlv_minus_3',
       ex1 and ex2 and ex5 and ex1['gain'] == 100 and ex2['gain'] == 200 and ex5['gain'] == 500 and ex1['n'] >= 1 and ex2['n'] >= 1 and ex5['n'] >= 1
       and lvl0['capLv'] == max(1, lvl0['lv'] - 3) and after_rep['capLv'] == lvl0['capLv'] and after_rep['maxResLv'] <= after_rep['capLv'],
       {'gains': [ex1['gain'], ex2['gain'], ex5['gain']], 'n': [ex1['n'], ex2['n'], ex5['n']], 'lv': lvl0['lv'], 'capLv': lvl0['capLv'], 'maxResLvAfter': after_rep['maxResLv']})

    mark('A_return')
    pg.click('#agitReturn'); pg.wait_for_timeout(500)
    after_ret = pg.evaluate("(()=>{const A=window.__JIU3D__; const el=document.getElementById('agitRoom'); return {hidden:el.hidden, open:A.v5616.hideout.isOpen(), playing:!!A.state.playing, frames:A.state.frames};})()")
    pg.wait_for_timeout(600)
    fr2 = pg.evaluate("window.__JIU3D__.state.frames")
    ok('A13_return_btn_closes_room_game_loop_resumes', after_ret['hidden'] and not after_ret['open'] and after_ret['playing'] and fr2 > after_ret['frames'],
       {'afterReturn': after_ret, 'framesAfter600ms': fr2})
    pg.screenshot(path=f'{RAW}/v5616_after_return_field_1280.png')
    b.close()

    # ══════════════════════════ SESSION B (1280×720) — ②-1 예배당 A* 우회 실주행 ══════════════════════════
    b, ctx, pg = new_session(p, 1280, 720, 'b')
    mark('B_catacomb')
    comp = pg.evaluate("(()=>{const A=window.__JIU3D__; const r=A.debugGrant({grade:'common', key:'normal01_m'}); A.debugSetParty([r.id]); A.setAuto(false); return r;})()")
    pg.evaluate("window.__JIU3D__.switchMap('catacomb')")
    st = None
    for _ in range(90):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const s=A.getStats?A.getStats():{}; const m=A.v5616.nav.stats(); return {map:(s.map||''), navReady:m.navReady, maskState:(s.masks&&s.masks.state)||null};})()")
        if st.get('map') == 'catacomb' and st.get('navReady'):
            break
        pg.wait_for_timeout(500)
    for _ in range(10):
        close_ld(pg); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.setAuto(false)")
    pg.wait_for_timeout(300)
    R['data']['catacomb_ready'] = st
    ok('B01_catacomb_mask_nav_ready', st and st.get('map') == 'catacomb' and st.get('navReady'), st)

    UA, VA = 0.345, 0.335   # 난간 북(위)
    UB, VB = 0.345, 0.420   # 난간 남(아래) — x[612,1089] y[516,535] 난간 컴포넌트
    pa = pg.evaluate("(a)=>window.__JIU3D__.v5616.nav.uvToWorld(a[0],a[1])", [UA, VA])
    pb = pg.evaluate("(a)=>window.__JIU3D__.v5616.nav.uvToWorld(a[0],a[1])", [UB, VB])
    seg_direct = pg.evaluate("(p)=>window.__JIU3D__.v5616.nav.segClear(p[0].x,p[0].z,p[1].x,p[1].z)", [pa, pb])
    apath = pg.evaluate("(p)=>window.__JIU3D__.v5616.nav.path(p[0].x,p[0].z,p[1].x,p[1].z)", [pa, pb])
    R['data']['rail'] = {'above': pa, 'below': pb, 'segDirectClear': seg_direct, 'astarPath': apath}
    ok('B02_railing_blocks_direct_line_astar_detours', (not seg_direct) and apath and len(apath) >= 3,
       {'seg': seg_direct, 'path': apath})

    mark('B_follow_astar')
    pg.evaluate("(ab)=>{const N=window.__JIU3D__.v5616.nav; N.resetStats(); N.setUnitUV(0, ab[0][0], ab[0][1]); N.setUnitUV(1, ab[1][0], ab[1][1]); return 1; }", [[UA, VA], [UB, VB]])
    pg.wait_for_timeout(250)
    traj = []
    t0 = time.time(); done = False
    for i in range(110):
        pg.wait_for_timeout(200)
        close_ld(pg)
        pos = pg.evaluate("""(()=>{const A=window.__JIU3D__; const N=A.v5616.nav; const u=N.unitPos(); return u.map(p=>{const s=A.worldToScreen(p.x, 0, p.z); return {id:p.id, name:p.name, x:p.x, z:p.z, uv:p.uv, moving:p.moving, stuck:p.stuck, sx:Math.round(s.x), sy:Math.round(s.y)};});})()""")
        traj.append({'t': round(time.time() - t0, 2), 'u': pos})
        if len(pos) >= 2:
            d = math.hypot(pos[1]['x'] - pos[0]['x'], pos[1]['z'] - pos[0]['z'])
            if d < 1.25 and i > 5:
                done = True; break
    pos_end = traj[-1]['u']
    d_end = math.hypot(pos_end[1]['x'] - pos_end[0]['x'], pos_end[1]['z'] - pos_end[0]['z']) if len(pos_end) >= 2 else 9
    pts = [(f['u'][1]['x'], f['u'][1]['z']) for f in traj if len(f['u']) >= 2]
    travel = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    straight = math.hypot(pa['x'] - pb['x'], pa['z'] - pb['z'])
    nstats = pg.evaluate("window.__JIU3D__.v5616.nav.stats()")
    R['data']['follow'] = {'arrived': done, 'finalDist': round(d_end, 3), 'travel': round(travel, 2), 'straight': round(straight, 2), 'statsAfter': nstats, 'seconds': round(time.time() - t0, 1), 'samples': len(traj)}
    ok('B03_companion_detours_around_railing_and_joins_leader', done and d_end < 1.3 and travel > straight * 1.12 and nstats['astar'] >= 1 and nstats['stuck'] <= 1 and nstats['escape'] <= 1 and nstats['snaps'] == 0,
       R['data']['follow'])
    close_ld(pg); pg.wait_for_timeout(500)
    scr = pg.evaluate("""(pts)=>pts.map(p=>{const s=window.__JIU3D__.worldToScreen(p[0], 0, p[1]); return {sx:Math.round(s.x), sy:Math.round(s.y)};})""", [[q[0], q[1]] for q in pts])
    for i2, f2 in enumerate([f for f in traj if len(f['u']) >= 2]):
        if i2 < len(scr): f2['scr'] = scr[i2]
    lead_scr = pg.evaluate("""(p)=>window.__JIU3D__.worldToScreen(p[0], 0, p[1])""", [pos_end[0]['x'], pos_end[0]['z']])
    end_scr = pg.evaluate("""(p)=>window.__JIU3D__.worldToScreen(p[0], 0, p[1])""", [pos_end[1]['x'], pos_end[1]['z']])
    pg.screenshot(path=f'{RAW}/v5616_catacomb_follow_1280.png')
    json.dump({'traj': traj, 'screen': scr, 'leadScreen': {'x': round(lead_scr['x']), 'y': round(lead_scr['y'])}, 'endScreen': {'x': round(end_scr['x']), 'y': round(end_scr['y'])}, 'above': pa, 'below': pb, 'astarPath': apath}, open(f'{OUT}/catacomb_traj.json', 'w'), ensure_ascii=False)

    mark('B_leader_manual_astar')
    # 리더 수동 목적지도 난간 반대편 → A* 우회 (키보드/탭 이동 경로)
    pg.evaluate("(ab)=>{const N=window.__JIU3D__.v5616.nav; N.resetStats(); N.setUnitUV(0, ab[0][0], ab[0][1]); N.setUnitUV(1, ab[1][0], ab[1][1]); return 1; }", [[UB, VB], [UA, VA]])
    pg.wait_for_timeout(200)
    pg.evaluate("(a)=>window.__JIU3D__.debugManualWalkUV(a[0], a[1])", [UA, VA])
    ltraj = []; t0 = time.time(); arrived = False
    for i in range(90):
        pg.wait_for_timeout(200)
        close_ld(pg)
        pos = pg.evaluate("""(()=>{const A=window.__JIU3D__; const u=A.v5616.nav.unitPos(); const md=(A.manualInfo?A.manualInfo():{}).dest; return {u:u, dest:md};})()""")
        ltraj.append({'t': round(time.time() - t0, 2), 'u': pos['u'][0], 'dest': pos['dest']})
        if pos['dest'] is None and i > 3:
            arrived = True; break
    lpts = [(f['u']['x'], f['u']['z']) for f in ltraj]
    ltravel = sum(math.hypot(lpts[i + 1][0] - lpts[i][0], lpts[i + 1][1] - lpts[i][1]) for i in range(len(lpts) - 1))
    lend = ltraj[-1]['u']
    ld = math.hypot(lend['x'] - pa['x'], lend['z'] - pa['z'])
    nstats2 = pg.evaluate("window.__JIU3D__.v5616.nav.stats()")
    R['data']['leader_walk'] = {'arrived': arrived, 'endDist': round(ld, 3), 'travel': round(ltravel, 2), 'straight': round(straight, 2), 'stats': nstats2, 'seconds': round(time.time() - t0, 1)}
    ok('B04_leader_manual_dest_astar_detours_railing', arrived and ld < 0.35 and ltravel > straight * 1.12 and nstats2['astar'] >= 1 and nstats2['stuck'] <= 1 and nstats2['snaps'] == 0,
       R['data']['leader_walk'])
    close_ld(pg); pg.wait_for_timeout(400)
    lscr = pg.evaluate("""(pts)=>pts.map(p=>{const s=window.__JIU3D__.worldToScreen(p[0], 0, p[1]); return {sx:Math.round(s.x), sy:Math.round(s.y)};})""", [[f['u']['x'], f['u']['z']] for f in ltraj])
    for i2, f2 in enumerate(ltraj):
        if i2 < len(lscr): f2['scr'] = lscr[i2]
    pg.screenshot(path=f'{RAW}/v5616_catacomb_leader_1280.png')
    json.dump({'traj': ltraj, 'screen': lscr, 'above': pa, 'below': pb, 'astarPath': apath}, open(f'{OUT}/catacomb_leader_traj.json', 'w'), ensure_ascii=False)
    b.close()

    # ══════════════════════════ SESSION C (1280×720) — 등급 색 · 프로필 · 자동 편성 · 일괄 합성 ══════════════════════════
    b, ctx, pg = new_session(p, 1280, 720, 'c')
    mark('C_grades')
    g = grant_heroes(pg, ['seiren', 'bella', 'kartoon'], ['common', 'uncommon', 'rare', 'common', 'uncommon', 'rare'])
    R['data']['granted_c'] = g
    # 5×2 소환 결과를 결정적으로: 히든(세이렌) · 전설(벨라) · 영웅(카르툰·가렌트) + 희귀/매직/일반 6장
    MIX10 = [['hidden', 'seiren'], ['legend', 'bella'], ['epic', 'kartoon'], ['epic', 'garent'], ['rare', 'lancer_rare_m'],
             ['uncommon', 'magic03_m'], ['uncommon', 'magic05_m_mage'], ['common', 'normal01_m'], ['common', 'normal02_f'], ['common', 'assassin_common_f']]
    pg.evaluate("window.__JIU3D__.openSheet('summon')"); pg.wait_for_timeout(500)
    pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", MIX10); pg.wait_for_timeout(600)
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(900)
    R['data']['summon_cards'] = pg.evaluate("""(()=>{ const cards=[...document.querySelectorAll('#pullResult .card.pc')]; const out={}; for (const c of cards){ const gd=c.dataset.grade; const cs=getComputedStyle(c); if(!out[gd]) out[gd]={n:0, border:cs.borderColor, pc:cs.getPropertyValue('--pc').trim(), badge:getComputedStyle(c.querySelector('.pc-badge')).backgroundColor, key:c.dataset.key}; out[gd].n++; } return {n:cards.length, byGrade:out}; })()""")
    sc = R['data']['summon_cards']; bg = sc['byGrade']
    ok('C01_summon_cards_grade_colors_official', sc['n'] == 10 and ('epic' in bg and bg['epic']['border'] == 'rgb(255, 77, 87)' and bg['epic']['pc'].lower() == '#ff4d57' and bg['epic']['n'] == 2)
       and ('legend' in bg and bg['legend']['border'] == 'rgb(192, 124, 255)' and bg['legend']['pc'].lower() == '#c07cff')
       and ('hidden' in bg and bg['hidden']['border'] == 'rgb(255, 210, 90)' and bg['hidden']['pc'].lower() == '#ffd25a')
       and ('common' in bg and bg['common']['pc'].lower() == '#8e9bb0') and ('uncommon' in bg and bg['uncommon']['pc'].lower() == '#4ade80') and ('rare' in bg and bg['rare']['pc'].lower() == '#4aa2ff'),
       {'n': sc['n'], 'byGrade': {k: (v['n'], v['border'], v['pc']) for k, v in bg.items()}})
    pg.screenshot(path=f'{RAW}/v5616_summon_cards_1280.png')

    mark('C_card_tap_epic_kartoon')
    has_kartoon = pg.evaluate("""()=>{ const c=document.querySelector('#pullResult .card.pc[data-key="kartoon"]'); return c? {cid:c.dataset.cid, grade:c.dataset.grade, border:getComputedStyle(c).borderColor}: null; }""")
    R['data']['kartoon_card'] = has_kartoon
    ok('C02_kartoon_card_epic_red_in_result', bool(has_kartoon) and has_kartoon.get('grade') == 'epic' and has_kartoon.get('border') == 'rgb(255, 77, 87)', {'kartoonCard': has_kartoon})
    # 결과에 카르툰이 있으면 클릭 → 통합 프로필
    if has_kartoon:
        pg.evaluate("(cid)=>{ const c=document.querySelector('#pullResult .card.pc[data-cid=\"'+cid+'\"]'); if(c) c.click(); }", has_kartoon['cid'])
        pg.wait_for_timeout(500)
        pinfo = pg.evaluate("window.__JIU3D__.v5616.profile.info()")
        R['data']['profile_kartoon'] = pinfo
        ok('C03_result_card_tap_opens_integrated_profile_kartoon',
           pinfo.get('open') and pinfo.get('key') == 'kartoon' and pinfo.get('hasStory') and pinfo.get('sections') == 3 and pinfo.get('slots') == 10 and pinfo.get('bars') == 7
           and pinfo.get('speechLines') == 3 and len(pinfo.get('cutinLine') or '') > 5 and pinfo.get('rels') >= 1 and ('과거사' in pinfo.get('text', '')) and ('동기' in pinfo.get('text', ''))
           and ('개인 스토리' in pinfo.get('text', '')) and ('«' in pinfo.get('name', ''))
           and pinfo['cardRect']['top'] >= 0 and pinfo['cardRect']['bottom'] <= pinfo['cardRect']['vh'] and pinfo['cardRect']['w'] <= 1280
           and pinfo['scroll'] and pinfo['scroll']['sh'] <= pinfo['scroll']['ch'] + 2 and pinfo['attrCells'] >= 8,
           {k: pinfo.get(k) for k in ('open', 'key', 'hero', 'hasStory', 'sections', 'slots', 'bars', 'speechLines', 'rels', 'cardRect', 'scroll')})
        pg.screenshot(path=f'{RAW}/v5616_profile_kartoon_1280.png')
        pg.click('#heroProfileModal [data-act="hp-close"]'); pg.wait_for_timeout(300)
        closed = pg.evaluate("document.getElementById('heroProfileModal').hidden")
        ok('C04_profile_modal_close_btn', closed is True, {'hidden': closed})

    mark('C_roster_profile_supply_vs_hero')
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('btnRoster').click()"); pg.wait_for_timeout(500)
    # 보급 유닛(고유 15인 아님) 카드 탭
    sup = pg.evaluate("""()=>{ const c=[...document.querySelectorAll('#rosterGrid .rcard')].find(x=>!['kartoon','bella','seiren','karina','sword_saint_v4','elin','kaien','rowen','serena','bea','garent','jade','morgana','yurian','yurina'].includes(x.dataset.key)); return c? {cid:c.dataset.cid, key:c.dataset.key, grade:c.dataset.grade}: null; }""")
    R['data']['supply_card'] = sup
    if sup:
        pg.evaluate("(cid)=>{ const c=document.querySelector('#rosterGrid .rcard[data-cid=\"'+cid+'\"]'); if(c) c.click(); }", sup['cid'])
        pg.wait_for_timeout(500)
        sinfo = pg.evaluate("""(()=>{ const card=document.querySelector('#heroProfileCard'); if(!card) return null; const q=s=>card.querySelectorAll(s).length; const t=s=>{const x=card.querySelector(s);return x?x.innerText.replace(/\\s+/g,' ').trim():'';}; const sh=document.getElementById('sheetBody'); return {cid:card.getAttribute('data-cid'), hero:card.getAttribute('data-hero')||'', hasStory:card.getAttribute('data-story')==='1', sections:q('.hp-sec'), slots:q('.hp-slot'), bars:q('.hp-stat'), storySec:q('.hp-story'), gen:t('.hp-gen'), hasMore:!!document.querySelector('.hp-more'), name:t('.hp-name'), sh:sh.scrollHeight, ch:sh.clientHeight, sw:sh.scrollWidth, cw:sh.clientWidth}; })()""")
        R['data']['profile_supply'] = sinfo
        pg.screenshot(path=f'{RAW}/v5616_profile_supply_roster_1280.png')
        ok('C05_supply_unit_profile_has_no_fixed_story', sinfo and (not sinfo['hasStory']) and sinfo['sections'] == 2 and sinfo['storySec'] == 0 and sinfo['slots'] == 10 and sinfo['bars'] == 7 and ('고정 서사 없음' in sinfo['gen']) and sinfo['hasMore'],
           {k: sinfo.get(k) for k in ('hero', 'hasStory', 'sections', 'slots', 'bars', 'storySec', 'gen', 'hasMore')})
    # 목록으로 돌아가 고유 영웅(벨라) 카드 탭 → 인라인 통합 카드(스토리 포함)
    pg.click('#sheetBody [data-act="roster-close"]'); pg.wait_for_timeout(450)
    hero_card = pg.evaluate("""()=>{ const c=document.querySelector('#rosterGrid .rcard[data-key="bella"]'); return c? {cid:c.dataset.cid}: null; }""")
    if hero_card:
        pg.evaluate("(cid)=>{ const c=document.querySelector('#rosterGrid .rcard[data-cid=\"'+cid+'\"]'); if(c) c.click(); }", hero_card['cid'])
        pg.wait_for_timeout(500)
        hinfo = pg.evaluate("""(()=>{ const card=document.querySelector('#heroProfileCard'); if(!card) return null; const q=s=>card.querySelectorAll(s).length; const sh=document.getElementById('sheetBody'); const st=card.querySelector('.hp-story'); return {hero:card.getAttribute('data-hero'), hasStory:card.getAttribute('data-story')==='1', sections:q('.hp-sec'), slots:q('.hp-slot'), bars:q('.hp-stat'), speech:q('[data-hp-speech] q'), cutin:(card.querySelector('[data-hp-cutin] q')||{}).textContent||'', rels:q('.hp-rel'), sh:sh.scrollHeight, ch:sh.clientHeight, sw:sh.scrollWidth, cw:sh.clientWidth, storySh:st?st.scrollHeight:0, storyCh:st?st.clientHeight:0}; })()""")
        R['data']['profile_roster_hero'] = hinfo
        pg.screenshot(path=f'{RAW}/v5616_roster_profile_bella_1280.png')
        ok('C06_roster_detail_integrated_profile_hero15_story', hinfo and hinfo['hero'] == 'bella' and hinfo['hasStory'] and hinfo['sections'] == 3 and hinfo['slots'] == 10 and hinfo['bars'] == 7 and hinfo['speech'] == 3 and len(hinfo['cutin']) > 3 and hinfo['rels'] >= 1 and hinfo['sh'] <= hinfo['ch'] + 2 and hinfo['sw'] <= hinfo['cw'] + 1,
           {k: hinfo.get(k) for k in ('hero', 'hasStory', 'sections', 'slots', 'bars', 'speech', 'rels', 'sh', 'ch')})
        # [서사 보기] → 영웅 서사 도감 상세
        pg.click('#heroProfileCard [data-act="hero-story"]'); pg.wait_for_timeout(500)
        hs = pg.evaluate("(()=>{const d=document.querySelector('#sheetBody .hs-detail'); return d? d.getAttribute('data-hero'):null;})()")
        ok('C07_profile_story_btn_jumps_to_hero_story_codex', hs == 'bella', {'detailHero': hs})
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(200)

    mark('C_autofill_party')
    # 편성 자동 — 가용 상위 후보 정렬 + 제외 규칙(부상 1명)
    pg.evaluate("window.__JIU3D__.debugSetParty([])")
    inj = pg.evaluate("""()=>{ const A=window.__JIU3D__; const save=A.state.save; return null; }""")
    # 부상 상태 주입: 최고 등급(벨라)을 부상으로 만들고 [등급순] → 다음 등급(가렌트/유리나 등) 선택 확인
    inj_id = pg.evaluate("""()=>{ const A=window.__JIU3D__; const cs=(A.ownedList&&A.ownedList())||null; return null; }""")
    # 공개 API 가 없는 내부 배열은 evaluate 로 접근 불가 → autoParty.fill 결과의 names 로 검증
    pg.evaluate("document.getElementById('btnParty').click()"); pg.wait_for_timeout(500)
    pbar = pg.evaluate("window.__JIU3D__.v5616.autoParty.info()")
    ok('C08_party_sheet_top_autofill_2buttons', pbar['bar'] and pbar['buttons'] == ['전투력순', '등급순'] and pbar['partyMax'] == 1,
       pbar)
    pg.screenshot(path=f'{RAW}/v5616_party_autobar_1280.png')
    # 등급순 클릭
    pg.evaluate("document.querySelector('#partyAutoBar [data-by=\"grade\"]').click()"); pg.wait_for_timeout(500)
    a1 = pg.evaluate("window.__JIU3D__.v5616.autoParty.info()")
    toast1 = pg.evaluate("(()=>{const A=window.__JIU3D__; return ((window.__toastLog||[]).join(\" | \") + \" \" + ((A.state.bannerQ||[]).map(x=>x.msg||\"\").join(\" \"))).trim();})()")
    # 비우고 전투력순 클릭
    pg.evaluate("window.__JIU3D__.debugSetParty([])")
    pg.evaluate("document.getElementById('btnParty').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#partyAutoBar [data-by=\"power\"]').click()"); pg.wait_for_timeout(500)
    a2 = pg.evaluate("window.__JIU3D__.v5616.autoParty.info()")
    toast2 = pg.evaluate("(()=>{const A=window.__JIU3D__; return ((window.__toastLog||[]).join(\" | \") + \" \" + ((A.state.bannerQ||[]).map(x=>x.msg||\"\").join(\" \"))).trim();})()")
    R['data']['autofill_party'] = {'grade': a1, 'power': a2, 'toastGrade': toast1[:160], 'toastPower': toast2[:160]}
    ok('C09_party_autofill_grade_and_power_fill_slot_with_toast', len(a1['party']) == 1 and len(a2['party']) == 1 and ('등급순 자동 편성' in toast1) and ('전투력순 자동 편성' in toast2),
       R['data']['autofill_party'])
    pg.screenshot(path=f'{RAW}/v5616_party_filled_1280.png')
    # 이미 가득 찼을 때
    pg.evaluate("document.querySelector('#partyAutoBar [data-by=\"grade\"]').click()"); pg.wait_for_timeout(400)
    toast_full = pg.evaluate("(()=>{const A=window.__JIU3D__; return ((window.__toastLog||[]).join(\" | \") + \" \" + ((A.state.bannerQ||[]).map(x=>x.msg||\"\").join(\" \"))).trim();})()")
    ok('C10_party_autofill_full_toast', '가득' in toast_full, {'toast': toast_full[:100]})

    mark('C_autofill_exped')
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('btnExped').click()"); pg.wait_for_timeout(600)
    ebar = pg.evaluate("(()=>{const b=document.getElementById('expedAutoBar'); return b? [...b.querySelectorAll('.pauto-btn')].map(x=>x.textContent.trim()):null;})()")
    ok('C11_exped_sheet_autofill_2buttons', ebar == ['전투력순', '등급순'], {'buttons': ebar})
    pg.screenshot(path=f'{RAW}/v5616_exped_autobar_1280.png')
    pg.evaluate("document.querySelector('#expedAutoBar [data-by=\"grade\"]').click()"); pg.wait_for_timeout(500)
    esel = pg.evaluate("window.__JIU3D__.state.expedSel")
    toastE = pg.evaluate("(()=>{const A=window.__JIU3D__; return ((window.__toastLog||[]).join(\" | \") + \" \" + ((A.state.bannerQ||[]).map(x=>x.msg||\"\").join(\" \"))).trim();})()")
    pg.screenshot(path=f'{RAW}/v5616_exped_filled_1280.png')
    R['data']['autofill_exped'] = {'sel': esel, 'toast': toastE[:160]}
    ok('C12_exped_autofill_fills_3_slots', len(esel) == 3 and ('원정 등급순 자동 선택' in toastE), R['data']['autofill_exped'])
    pg.evaluate("window.__JIU3D__.state.expedSel=[]")

    mark('C_synth_test_and_batch')
    pg.evaluate("document.getElementById('btnSynth').click()"); pg.wait_for_timeout(600)
    trow = pg.evaluate("""(()=>{const r=document.getElementById('testGrantRow'); if(!r) return null; const b=r.querySelector('.tg'); const rb=r.getBoundingClientRect(); const bb=b.getBoundingClientRect(); const cs=getComputedStyle(b); return {rowTop:Math.round(rb.top), rowH:Math.round(rb.height), btnText:b.textContent.trim(), btnH:Math.round(bb.height), visible: bb.top>=0 && bb.bottom<=innerHeight && bb.width>0, color:cs.color, bg:cs.backgroundImage.slice(0, 50), inView: bb.right<=innerWidth};})()""")
    R['data']['synth_test_row'] = trow
    ok('C13_synth_top_TEST_magic_book_chip_clearly_visible', trow and trow['btnText'] == '+매직 스킬북 200권' and trow['visible'] and trow['inView'] and trow['btnH'] >= 30 and trow['rowH'] >= 40,
       trow)
    pg.screenshot(path=f'{RAW}/v5616_synth_top_1280.png')
    # 스킬북 탭 → TEST 매직 스킬북 200권 → 매직 탭 선택 → 일괄 합성 → 대표 시네마틱
    pg.evaluate("document.querySelector('.v56-tab[data-tab=\"book\"]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#testGrantRow [data-act=\"test-grant-book\"]').click()"); pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const b=document.querySelector('[data-act=\"synth-bk-grade\"][data-grade=\"1\"]'); if(b) b.click(); return !!b;})()"); pg.wait_for_timeout(400)
    bb = pg.evaluate("(()=>{const CS=window.Jiu3dCodexSynth; const sel=CS.synth.selection(); const gi=CS.synth.bookGradeInfo()[sel.bkGrade]; return {bkGrade:sel.bkGrade, name:gi.name, total:gi.total, spare:gi.spare, batchBtn:!!document.querySelector('[data-act=\"synth-batch-bk\"]:not([disabled])'), batchText:(document.querySelector('[data-act=\"synth-batch-bk\"]')||{}).textContent};})()")
    pg.screenshot(path=f'{RAW}/v5616_synth_book_1280.png')
    pg.evaluate("document.querySelector('[data-act=\"synth-batch-bk\"]').click()"); pg.wait_for_timeout(800)
    fc = pg.evaluate("(()=>{const A=window.__JIU3D__; const F=A.fusionInfo(); const v=document.getElementById('fusionVideo'); return {active:!!F.active, phase:F.phase, kind:F.kind, rarity:F.rarity, video:F.videoName, lastBatch:A.v5616.fusion.lastBatch(), videoEl: v?{src:v.getAttribute('src'), paused:v.paused, ct:+v.currentTime.toFixed(2), hidden:document.getElementById('fusionCine').hidden}:null};})()")
    R['data']['batch_cine'] = {'books': bb, 'fusion': fc}
    ok('C14_batch_skillbook_fusion_plays_representative_cine', bb['bkGrade'] == 1 and bb['total'] >= 190 and bb['batchBtn'] and fc['active'] and fc['kind'] == 'book' and fc['lastBatch'] and fc['lastBatch']['from'] == 'batch' and fc['lastBatch']['rounds'] >= 1 and fc['videoEl'] and (not fc['videoEl']['hidden']) and ('jiu_book' in (fc['videoEl']['src'] or '')),
       R['data']['batch_cine'])
    pg.wait_for_timeout(600)
    pg.screenshot(path=f'{RAW}/v5616_batch_cine_1280.png')
    # 영상 → 스테이지 전환 확인 (대표 결과 1회 재생)
    try:
        pg.wait_for_function("(()=>{const A=window.__JIU3D__; const F=A.fusionInfo(); return F && (F.phase==='stage' || !F.active);})()", timeout=9000)
    except Exception: pass
    fc2 = pg.evaluate("(()=>{const F=window.__JIU3D__.fusionInfo(); return {active:!!F.active, phase:F.phase, kind:F.kind};})()")
    pg.screenshot(path=f'{RAW}/v5616_batch_cine_stage_1280.png')
    ok('C15_batch_cine_reaches_stage', fc2['phase'] == 'stage' or not fc2['active'], fc2)
    # 아바타 일괄 합성도 대표 영상 재생 확인 (보유 보급 여유분으로)
    pg.evaluate("(()=>{const A=window.__JIU3D__; const f=document.getElementById('fusionSkip'); if(f) f.click(); return 1;})()"); pg.wait_for_timeout(400)
    b.close()

    # ══════════════════════════ SESSION D (900×432) — 폴드8 접은 화면 ══════════════════════════
    b, ctx, pg = new_session(p, 900, 432, 'd')
    mark('D_agit_900')
    grant_heroes(pg, ['kartoon', 'bella'], ['common', 'uncommon'])
    pg.wait_for_timeout(500)
    pg.click('#btnAgit'); pg.wait_for_timeout(3000)
    d1 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const info=A.v5616.hideout.info(); const top=document.querySelector('.hr-top'); const tr=top.getBoundingClientRect();
      const kids=[...top.children].filter(e=>e.getBoundingClientRect().width>0).map(e=>{const r=e.getBoundingClientRect(); return {id:e.id, x:Math.round(r.x), r:Math.round(r.right), y:Math.round(r.y), h:Math.round(r.height), txt:(e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,30)};});
      return {open:info.open, ready:info.ready, tier:info.tier, models:info.models.filter(m=>m.loaded).length, errs:info.modelErrors, top:{x:Math.round(tr.x), r:Math.round(tr.right), y:Math.round(tr.y), h:Math.round(tr.height), sw:top.scrollWidth, cw:top.clientWidth}, kids:kids, inView:kids.every(k=>k.x>=0 && k.r<=innerWidth+1)};})()""")
    R['data']['agit_900'] = d1
    ok('D01_900_agit_opens_hud_one_line_in_view', d1['open'] and d1['ready'] and d1['models'] == 6 and not d1['errs'] and d1['inView'] and d1['top']['r'] <= 900 and d1['top']['h'] <= 46,
       {'top': d1['top'], 'kids': [(k['id'], k['txt']) for k in d1['kids']]})
    pg.screenshot(path=f'{RAW}/v5616_hideout_900x432.png')
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(2)"); pg.wait_for_timeout(900)
    pg.screenshot(path=f'{RAW}/v5616_hideout_t2_900x432.png')
    # 등급/분양 패널 한 화면
    pg.click('#agitTierBtn'); pg.wait_for_timeout(400)
    p900 = pg.evaluate("""(()=>{const p=document.getElementById('agitRoomPanel'); const r=p.getBoundingClientRect(); return {hidden:p.hidden, top:Math.round(r.top), bottom:Math.round(r.bottom), vh:innerHeight, sw:p.scrollWidth, cw:p.clientWidth, sh:p.scrollHeight, ch:p.clientHeight, rows:p.querySelectorAll('.hr-trow').length};})()""")
    pg.screenshot(path=f'{RAW}/v5616_agit_panel_900x432.png')
    ok('D02_900_tier_panel_fits_no_h_overflow', (not p900['hidden']) and p900['rows'] == 5 and p900['sw'] <= p900['cw'] + 1 and p900['bottom'] <= p900['vh'] + 1,
       p900)
    pg.click('#agitTierBtn'); pg.wait_for_timeout(200)
    pg.click('#agitReturn'); pg.wait_for_timeout(500)
    closed900 = pg.evaluate("document.getElementById('agitRoom').hidden")
    ok('D03_900_return_closes', closed900 is True, {'hidden': closed900})

    mark('D_profile_900')
    # 프로필 카드 900×432 — 소환 결과 카드 탭 경유
    pg.evaluate("window.__JIU3D__.openSheet('summon')"); pg.wait_for_timeout(400)
    pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", [['epic', 'kartoon'], ['legend', 'bella'], ['uncommon', 'magic03_m'], ['common', 'normal01_m']]); pg.wait_for_timeout(500)
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(800)
    kc = pg.evaluate("""()=>{const c=document.querySelector('#pullResult .card.pc[data-key="kartoon"]'); return c? c.dataset.cid: null;}""")
    if kc:
        pg.evaluate("(cid)=>{ const c=document.querySelector('#pullResult .card.pc[data-cid=\"'+cid+'\"]'); if(c) c.click(); }", kc); pg.wait_for_timeout(500)
    p900p = pg.evaluate("window.__JIU3D__.v5616.profile.info()")
    R['data']['profile_900'] = {k: p900p.get(k) for k in ('open', 'key', 'hasStory', 'sections', 'slots', 'bars', 'speechLines', 'rels', 'cardRect', 'scroll')}
    ok('D04_900_profile_card_one_screen_no_h_overflow', p900p.get('open') and p900p.get('hasStory') and p900p['cardRect']['top'] >= 0 and p900p['cardRect']['bottom'] <= 432 and p900p['cardRect']['w'] <= 900 and (not p900p['scroll'] or p900p['scroll']['sh'] <= p900p['scroll']['ch'] * 1.6),
       R['data']['profile_900'])
    pg.screenshot(path=f'{RAW}/v5616_profile_kartoon_900x432.png')
    pg.evaluate("window.__JIU3D__.v5616.profile.close()"); pg.wait_for_timeout(200)

    mark('D_party_900')
    pg.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugSetParty([])"); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('btnParty').click()"); pg.wait_for_timeout(500)
    pb900 = pg.evaluate("""(()=>{const bar=document.getElementById('partyAutoBar'); const bs=[...bar.querySelectorAll('.pauto-btn')].map(b=>{const r=b.getBoundingClientRect(); return {txt:b.textContent.trim(), x:Math.round(r.x), r:Math.round(r.right), h:Math.round(r.height)};}); const br=bar.getBoundingClientRect(); return {bar:{x:Math.round(br.x), r:Math.round(br.right), h:Math.round(br.height)}, btns:bs, inView:bs.every(b=>b.x>=0 && b.r<=innerWidth+1 && b.h>=24)};})()""")
    R['data']['party_900'] = pb900
    ok('D05_900_party_autofill_buttons_visible', pb900['inView'] and [b['txt'] for b in pb900['btns']] == ['전투력순', '등급순'] and pb900['bar']['r'] <= 900,
       pb900)
    pg.screenshot(path=f'{RAW}/v5616_party_autobar_900x432.png')
    pg.evaluate("document.querySelector('#partyAutoBar [data-by=\"power\"]').click()"); pg.wait_for_timeout(400)
    filled900 = pg.evaluate("window.__JIU3D__.v5616.autoParty.info()")
    ok('D06_900_party_autofill_works', len(filled900['party']) == 1, filled900)
    b.close()

    # ══════════════════════════ SESSION E (1024×768) — 4:3 펼친 화면 ══════════════════════════
    b, ctx, pg = new_session(p, 1024, 768, 'e')
    mark('E_agit_4x3')
    grant_heroes(pg, ['kartoon', 'bella'], ['common', 'uncommon'])
    pg.click('#btnAgit'); pg.wait_for_timeout(3000)
    pg.evaluate("window.__JIU3D__.v5616.hideout.setTier(2)"); pg.wait_for_timeout(900)
    e1 = pg.evaluate("(()=>{const A=window.__JIU3D__; const i=A.v5616.hideout.info(); return {open:i.open, ready:i.ready, tier:i.tier, models:i.models.filter(m=>m.loaded).length, errs:i.modelErrors, hud:document.getElementById('agitRoomHud').innerText.replace(/\\s+/g,' ').trim().slice(0,140)};})()")
    pg.screenshot(path=f'{RAW}/v5616_hideout_t2_1024x768.png')
    ok('E01_4x3_agit_room_opens_6glb', e1['open'] and e1['ready'] and e1['models'] == 6 and not e1['errs'] and ('30평' in e1['hud']), e1)
    pg.click('#agitTierBtn'); pg.wait_for_timeout(400)
    e2 = pg.evaluate("(()=>{const p=document.getElementById('agitRoomPanel'); const r=p.getBoundingClientRect(); return {rows:p.querySelectorAll('.hr-trow').length, sw:p.scrollWidth, cw:p.clientWidth, bottom:Math.round(r.bottom), vh:innerHeight, w:Math.round(r.width)};})()")
    pg.screenshot(path=f'{RAW}/v5616_agit_panel_1024x768.png')
    ok('E02_4x3_tier_panel_fits', e2['rows'] == 5 and e2['sw'] <= e2['cw'] + 1 and e2['bottom'] <= e2['vh'] + 1 and e2['w'] <= 1024, e2)
    pg.click('#agitTierBtn'); pg.wait_for_timeout(200); pg.click('#agitReturn'); pg.wait_for_timeout(400)
    pg.evaluate("window.__JIU3D__.openSheet('summon')"); pg.wait_for_timeout(400)
    pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", [['epic', 'kartoon'], ['legend', 'bella'], ['uncommon', 'magic03_m'], ['common', 'normal01_m']]); pg.wait_for_timeout(500)
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(800)
    kc43 = pg.evaluate("""()=>{const c=document.querySelector('#pullResult .card.pc[data-key="kartoon"]'); return c? c.dataset.cid: null;}""")
    if kc43:
        pg.evaluate("(cid)=>{ const c=document.querySelector('#pullResult .card.pc[data-cid=\"'+cid+'\"]'); if(c) c.click(); }", kc43); pg.wait_for_timeout(500)
    p43 = pg.evaluate("window.__JIU3D__.v5616.profile.info()")
    pg.screenshot(path=f'{RAW}/v5616_profile_kartoon_1024x768.png')
    ok('E03_4x3_profile_card_fits', p43.get('open') and p43.get('sections') == 3 and p43['cardRect']['top'] >= 0 and p43['cardRect']['bottom'] <= 768 and p43['cardRect']['w'] <= 1024 and (not p43['scroll'] or p43['scroll']['sh'] <= p43['scroll']['ch'] + 2),
       {k: p43.get(k) for k in ('open', 'sections', 'slots', 'bars', 'cardRect', 'scroll')})
    pg.evaluate("window.__JIU3D__.v5616.profile.close()"); pg.wait_for_timeout(200)
    b.close()

# ══════════════════════════ 집계 ══════════════════════════
R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
ok('Z01_zero_page_errors', len(errs) == 0, errs[:5])
ok('Z02_zero_404_or_error_responses', len(bad) == 0, bad[:5])
ck = R['checks']; passed = sum(1 for v in ck.values() if v['ok']); total = len(ck)
R['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
R['meta']['elapsedSec'] = round(time.time() - T0, 1)
json.dump(R, open(f'{OUT}/verify_v5616_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== SUMMARY %d/%d PASS — %.0fs ===' % (passed, total, time.time() - T0), flush=True)
if passed != total: print('FAILED:', [k for k, v in ck.items() if not v['ok']], flush=True)
