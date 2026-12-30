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


R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
ok('Z01_zero_page_errors', len(errs) == 0, errs[:5])
ok('Z02_zero_404_or_error_responses', len(bad) == 0, bad[:5])
ck = R['checks']; passed = sum(1 for v in ck.values() if v['ok']); total = len(ck)
R['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
R['meta']['elapsedSec'] = round(time.time() - T0, 1)
json.dump(R, open(f'{OUT}/verify_v5616_report_ab.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== PART AB SUMMARY %d/%d PASS — %.0fs ===' % (passed, total, time.time() - T0), flush=True)
if passed != total: print('FAILED:', [k for k, v in ck.items() if not v['ok']], flush=True)
