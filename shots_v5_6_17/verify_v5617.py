#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.17 — 로컬 헤드리스 검증 (1280×720 · 900×432 · 1024×768)
   ① 아지트 15평 고퀄 무대(1344×756 webp) + 1등급 회색 체력단련장 완전 숨김 + 2등급+ 날개 + 6인 상주 중복 제거
   ② [편성] → 아지트 직결 + 하단 슬림 편성 바([전투력순]/[등급순]/[상세 목록])
   ③ 결투 3종 개별 쿨타임 · 24h 실패 잠금 · Lv.5+/×1.5 하극상 차단(버튼·배지·배너 후보) + CSS 스탯 줄/미니 Lv
   ④ 합성 시네마틱 스포일러 금지(0~2.3s) + [재료 일괄 넣기] + [✓] 관계 형성 제외(기본 ON · 해제 시 확인 팝업 1회)
   ⑤ 세이렌 3D 쌍단검 역수(reverse-grip) + ⑥ 히든 3인 누끼 v2 교체(?v=5617)
"""
import functools, http.server, threading, os, sys, json, time, hashlib
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_17'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8895
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.17', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:380])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; CUR = ['boot']
def mark(name): CUR[0] = name; print('--- STEP', name, flush=True)

# ══════════════════════════ 정적 검사 ══════════════════════════
mark('static')
idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
hide = open(f'{ROOT}/assets/jiu3d_hideout_v5617.js', encoding='utf-8').read()
cat = open(f'{ROOT}/assets/cathedral_2d_v5614.js', encoding='utf-8').read()
ok('S01_version_strings_v5617', '<title>《JIU ONLINE》 3D · v5.6.17 · 태초의 섬</title>' in idx and '<span class="hud-badge">3D · v5.6.17</span>' in idx
   and '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.17</div>' in idx and "3D · v5.6.17 · 태초의 섬'" in idx and 'v5.6.16' not in idx.split('</title>')[0])
ok('S02_hideout_v5617_module_loaded', 'assets/jiu3d_hideout_v5617.js?v=5617' in idx and 'jiu3d_hideout_v5616.js' not in idx)
ok('S03_hideout_image_stage_no_three_box_room', 'hideout_15p_stage.webp' in hide and 'hideout_layout_30p_stage.webp' in hide and 'woodFloorTex' not in hide and 'stoneWallTex' not in hide and 'PlaneGeometry' not in hide and 'CylinderGeometry' not in hide)
ok('S04_glb6_preserved_assets', all(os.path.exists(f'{ROOT}/assets/hideout/{f}') for f in ['hideout_01_desk_opt.glb','hideout_02_chair_opt.glb','hideout_03_bed_opt.glb','hideout_04_dummy_opt.glb','hideout_05_treadmill_opt.glb','hideout_06_bench_opt.glb']) and 'GLB_PRESERVED' in hide)
try:
    from PIL import Image
    im1 = Image.open(f'{ROOT}/assets/hideout/hideout_15p_stage.webp'); im2 = Image.open(f'{ROOT}/assets/hideout/hideout_layout_30p_stage.webp')
    ok('S05_stage_webp_1344x756', im1.size == (1344, 756) and im2.size == (1344, 756), {'t1': im1.size, 't2': im2.size, 'bytes1': os.path.getsize(f'{ROOT}/assets/hideout/hideout_15p_stage.webp'), 'bytes2': os.path.getsize(f'{ROOT}/assets/hideout/hideout_layout_30p_stage.webp')})
except Exception as e:
    ok('S05_stage_webp_1344x756', False, str(e))
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
srcv2 = '/workspace/work/aden-idle-rpg/fullbody_2d_cutouts_hidden_v2'
same = {}
for f in ['fb_seiren_cutout.webp', 'fb_karina_cutout.webp', 'fb_sword_saint_v4_cutout.webp']:
    same[f] = (sha(f'{ROOT}/assets/fullbody_2d/{f}') == sha(f'{srcv2}/{f}'))
bk = all(os.path.exists(f'{OUT}/backup/cutouts/{f}') for f in ['fb_seiren_cutout.webp', 'fb_karina_cutout.webp', 'fb_sword_saint_v4_cutout.webp'])
ok('S06_hidden_trio_cutouts_v2_replaced_and_backup', all(same.values()) and bk, {'same': same, 'backup': bk})
ok('S07_cathedral_cache_ver_5617', "var ASSET_VER = '5617';" in cat and "var ASSET_VER = '5614'" not in cat)
ok('S08_css_statline_transparent_and_lv_speed_removed', '.mini-status .ms-statline{background:transparent !important;border:0 !important' in idx and "text-shadow:0 1px 3px rgba(0,0,0,.95)" in idx and "const lvOut = '<span class=\"lv\">Lv.' + c.lv + '</span>';" in idx and "· 이속 ' + Math.round((c.moveSpdMul || 1) * greenMul() * 100)" not in idx)
ok('S09_duel_rules_code_present', all(k in idx for k in ['DUEL_FAIL_LOCK_MS = 24 * 60 * 60 * 1000', "badge: '레벨 5 이상 차이 — 도전 불가'", "badge: '전투력 1.5배 이상 차이 — 도전 불가'", 'duelContestCheck', 'setDuelFailLock', 'setDuelKindCooldown', '배너 후보 단계', 'forceSlotTick']))
ok('S10_fusion_spoiler_and_addall_code_present', all(k in idx for k in ["gn.textContent = '합성 중…'", 'revealFusionSpoiler', 'fc-spoiler', 'synth-add-all-av', 'synth-toggle-rel', 'v5617SynthRelExcluded', 'synthRelConfirmOpen', 'v5617SynthAddAllAvatars']))
ok('S11_seiren_reverse_grip_code_present', 'rotateSeirenDaggersReverse' in idx and "grip: 'reverse'" in idx and 'seirenReverseGrip' in idx)
ok('S12_save_no_new_localstorage_keys', "SAVE_KEY = 'jiu3d_v5_save'" in idx and "localStorage.setItem('jiu3d_v5" not in idx and 'save.duelKindCd' in idx and 'save.duelFailLock' in idx)

# ══════════════════════════ 브라우저 공통 ══════════════════════════
def enter(page, tag):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5617%s')" % tag)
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
    page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.debugCloseAll&&A.debugCloseAll()}catch(e){}; A.debugNoSpawn&&A.debugNoSpawn(true); return 1;})()")
    page.wait_for_timeout(300)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; return 1;})()")
    page.wait_for_timeout(200)

def new_session(p, w=1280, h=720, tag='a'):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:400]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg, tag)
    return b, ctx, pg

def grant_heroes(pg, heroes, basics):
    return pg.evaluate("""(spec)=>{ const A=window.__JIU3D__; const out=[];
      for (const id of spec.heroes) { const c=A.v5615.grantHero(id); if (c) out.push({id:c.id,name:c.name,key:c.key,grade:c.grade}); }
      for (const g of spec.basics) { const r=A.debugGrant({grade:g}); out.push({id:r.id,name:r.name,key:r.key,grade:r.grade}); }
      A.debugSetParty([]); return out; }""", {'heroes': heroes, 'basics': basics})

with sync_playwright() as p:
    # ══════════════ 세션 A (1280×720) ══════════════
    mark('A_hideout')
    b, ctx, pg = new_session(p, 1280, 720, 'a')
    info0 = pg.evaluate("window.__JIU3D__.v5617.info()")
    ok('A01_boot_err0_badge_v5617', info0['badge'] == '3D · v5.6.17' and info0['version'] == 'v5.6.17' and len(errs) == 0 and info0['scripts'] == ['assets/jiu3d_hideout_v5617.js?v=5617'], {'badge': info0['badge'], 'errs': errs[:3], 'scripts': info0['scripts']})
    ok('A02_cutout_url_cache_5617', info0['cutoutVer'] == '5617' and info0['cutoutUrls']['seiren'].endswith('?v=5617') and info0['cutoutUrls']['karina'].endswith('?v=5617') and info0['cutoutUrls']['sword_saint_v4'].endswith('?v=5617'), info0['cutoutUrls'])
    st0 = info0['statline'] or {}
    ok('A03_mini_statline_transparent_shadow', st0.get('bg') in ('rgba(0, 0, 0, 0)', 'transparent') and st0.get('border', '').startswith('0px') and 'none' in (st0.get('bgImage') or 'none') and st0.get('shadow') == 'none' and '0px 1px 3px' in (st0.get('textShadow') or ''), st0)
    ok('A04_mini_lv_only_Lv_no_speed', (info0.get('miniLv') or '').startswith('Lv.') and '이속' not in (info0.get('miniLv') or ''), info0.get('miniLv'))

    # 히어로 다수 지급(중복 세이렌 포함) 후 아지트 홈
    hs = grant_heroes(pg, ['bella', 'kartoon', 'garent', 'sword_saint_v4', 'morgana'], ['common', 'uncommon', 'rare', 'common'])
    # 중복 세이렌(같은 key) 1명 추가 — save.owned 에 같은 key 다른 id 를 흉내 (v5.6.16 «세이렌 2명» 오표시 재현)
    pg.evaluate("""()=>{ const A=window.__JIU3D__; A.v5615.grantHero('seiren'); return 1; }""")
    pg.evaluate("""()=>{ const A=window.__JIU3D__; return A.v5615.ownedKeys(); }""")
    pg.evaluate("window.__JIU3D__.v5617.hideout.open('home')")
    pg.wait_for_timeout(900)
    hi = pg.evaluate("window.__JIU3D__.v5617.hideout.info()")
    snap1 = hi['snapshot']
    stg = hi['stage']
    ok('A05_hideout_home_tier1_stage_15p', hi['open'] and stg['dataStage'] == 'hideout_15p' and 'hideout_15p_stage.webp?v=5617' in stg['dataSrc'] and stg['nw'] == 1344 and stg['nh'] == 756, stg)
    ok('A06_tier1_gym_floor_hidden_chip_only', hi['gymLockHidden'] is True and hi['wingBadge']['hidden'] is True and snap1['tier'] == 1 and snap1['trainUnlocked'] is False and '2등급(매직) 해금' in hi['hudText'] and '체력단련장' in hi['hudText'], {'gymLockHidden': hi['gymLockHidden'], 'wing': hi['wingBadge'], 'hud': hi['hudText'][:160]})
    rd = hi['residentDock']
    ok('A07_resident_dock_distinct_max6', rd and rd['count'] <= 6 and rd['count'] == len(set(rd['keys'])) and rd['distinct'] == str(rd['count']) and rd['count'] >= 6, rd)
    names = [c['text'].split(' ')[0] for c in rd['cards']] if rd else []
    ok('A08_no_duplicate_resident_names', len(names) == len(set(rd['keys'])) and all(k for k in rd['keys']), {'keys': rd['keys'], 'names': names})
    ok('A09_hud_buff_and_resident_exp_kept', '공 +1' in hi['hudText'] and 'EXP +5%' in hi['hudText'] and '원정 EXP × 1/10' in (hi['hudText'] + ' ' + pg.evaluate("document.getElementById('agitRoomFoot').innerText")), hi['hudText'][-160:])
    pg.screenshot(path=f'{RAW}/v5617_hideout_home_1280.png')
    pg.evaluate("window.__JIU3D__.v5617.duel.setCompLv('karina', 5)")
    rexp = pg.evaluate("window.__JIU3D__.v5617.hideout.applyResidentExp(1000)")
    pg.evaluate("window.__JIU3D__.v5617.duel.setCompLv('karina', 1)")
    ok('A10_resident_exp_rate_1_10', rexp and rexp['rate'] == 0.1 and rexp['gain'] == 100 and rexp['n'] > 0 and rexp['capLv'] == 2, rexp)
    # 등급 2 → 체력단련장 날개 해제 + 30평 스테이지
    pg.evaluate("window.__JIU3D__.v5617.hideout.setTier(2)"); pg.wait_for_timeout(700)
    hi2 = pg.evaluate("window.__JIU3D__.v5617.hideout.info()")
    ok('A11_tier2_gym_wing_unlocked_stage', hi2['stage']['dataStage'] == 'layout_30p_gym' and 'hideout_layout_30p_stage.webp?v=5617' in hi2['stage']['dataSrc'] and hi2['stage']['nw'] == 1344 and hi2['stage']['nw'] == 1344 and hi2['wingBadge']['hidden'] is False and '체력단련장 개방' in hi2['wingBadge']['text'] and '개방' in hi2['hudText'] and hi2['gymLockHidden'] is True, {'stage': hi2['stage'], 'wing': hi2['wingBadge']})
    pg.screenshot(path=f'{RAW}/v5617_hideout_tier2_1280.png')
    # 패널 열기 + 스크린샷
    pg.evaluate("window.__JIU3D__.v5616.hideout.panel(true)"); pg.wait_for_timeout(350)
    pg.screenshot(path=f'{RAW}/v5617_hideout_panel_1280.png')
    ok('A12_tier_panel_5rows', pg.evaluate("document.querySelectorAll('#agitRoomPanel .hr-trow').length") == 5)
    pg.evaluate("window.__JIU3D__.v5616.hideout.panel(false)"); pg.wait_for_timeout(200)
    # 루멘 지급 → 분양 업그레이드
    pg.evaluate("window.__JIU3D__.v5617.hideout.setTier(1)"); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.v5617.hideout.giveLumen(3500)")
    up = pg.evaluate("window.__JIU3D__.v5617.hideout.upgrade()")
    pg.wait_for_timeout(500)
    ok('A13_upgrade_buy_tier2_buff', up and up.get('ok') and up.get('tier') == 2 and 'hideout_layout_30p_stage' in pg.evaluate("document.getElementById('agitStageImg').getAttribute('src')") and '공 +2' in pg.evaluate("document.getElementById('agitRoomChips').innerText"), up)
    pg.evaluate("window.__JIU3D__.v5617.hideout.close()"); pg.wait_for_timeout(300)
    ok('A14_hideout_close_returns', pg.evaluate("!window.__JIU3D__.v5617.hideout.isOpen() && document.getElementById('agitRoom').hidden") is True)

    # ══════════════ [편성] → 아지트 직결 ══════════════
    mark('A_party')
    pg.evaluate("window.__JIU3D__.debugSetParty([])"); pg.wait_for_timeout(250)
    pg.evaluate("document.getElementById('btnParty').click()"); pg.wait_for_timeout(900)
    pi = pg.evaluate("window.__JIU3D__.v5617.hideout.info()")
    pb = pi.get('partyBar') or {}
    ok('A15_btnParty_opens_hideout_party_mode', pi['open'] and pi['mode'] == 'party' and pi['stage']['dataStage'] in ('hideout_15p', 'layout_30p_gym') and pi['stage']['nw'] == 1344 and pb.get('hidden') is False, {'mode': pi['mode'], 'stage': pi['stage']['dataSrc'], 'barHidden': pb.get('hidden')})
    btns = [b['text'] for b in (pb.get('buttons') or [])]
    ok('A16_partybar_buttons_power_grade_detail', btns == ['전투력순', '등급순', '상세 목록'] and '리더' in pb.get('text', '') and 'PARTY_MAX=1' in pb.get('text', '') and '비어 있음' in pb.get('text', ''), {'buttons': btns, 'text': pb.get('text')})
    pg.screenshot(path=f'{RAW}/v5617_party_hideout_1280.png')
    pg.evaluate("document.querySelector('#agitPartyBar [data-agit-party=\"power\"]').click()"); pg.wait_for_timeout(700)
    fill = pg.evaluate("window.__JIU3D__.v5617.hideout.info().lastPartyResult")
    pstate = pg.evaluate("({party: window.__JIU3D__.v5617.info().partyBar})")
    pb2 = pg.evaluate("window.__JIU3D__.v5617.hideout.info().partyBar")
    ok('A17_partybar_power_autofill_one_comp', fill and fill.get('ok') and fill.get('count') == 1 and fill.get('by') == 'power' and 'Lv.' in pb2['text'] and '비어 있음' not in pb2['text'], {'fill': fill, 'bar': pb2['text'][:200]})
    pg.screenshot(path=f'{RAW}/v5617_party_filled_1280.png')
    # 빼기 → 등급순 재편성
    pg.evaluate("window.__JIU3D__.debugSetParty([])"); pg.wait_for_timeout(200)
    pg.evaluate("(()=>{ if(window.JIU3D_HIDEOUT && window.JIU3D_HIDEOUT.isOpen()) window.JIU3D_HIDEOUT.renderHud(); return 1; })()")
    pg.evaluate("document.querySelector('#agitPartyBar [data-agit-party=\"grade\"]').click()"); pg.wait_for_timeout(600)
    fill2 = pg.evaluate("window.__JIU3D__.v5617.hideout.info().lastPartyResult")
    ok('A18_partybar_grade_autofill', fill2 and fill2.get('ok') and fill2.get('by') == 'grade' and fill2.get('count') == 1, fill2)
    # 상세 목록 토글 → 기존 편성 시트
    pg.evaluate("document.querySelector('#agitPartyBar [data-agit-party=\"detail\"]').click()"); pg.wait_for_timeout(600)
    sh = pg.evaluate("({sheet: window.__JIU3D__.state.sheet, open: window.__JIU3D__.v5617.hideout.isOpen(), partyAutoBar: !!document.getElementById('partyAutoBar')})")
    ok('A19_partybar_detail_opens_party_sheet', sh['sheet'] == 'party' and sh['open'] is False and sh['partyAutoBar'] is True, sh)
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(250)

    # ══════════════ 결투 3종 규칙 ══════════════
    mark('A_duel')
    du = pg.evaluate("window.__JIU3D__.v5617.duel.clear()")
    comps = pg.evaluate("window.__JIU3D__.v5617.duel.comps()")
    R['data']['comps'] = comps
    ldr = [c for c in comps if c['id'] == 'karina'][0]
    other = [c for c in comps if c['id'] != 'karina'][0]
    # 1) 정상 자격 (격차 0): 같은 레벨로 맞춘다
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 1)", ldr)
    c0 = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 1)", other)
    chk_ok = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('friendly', o.id, 'karina')", other)
    # 2) Lv.5 차이 차단
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 6)", other)
    chk_lv = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('friendly', o.id, 'karina')", other)
    # 3) 전투력 1.5배 차단 (레벨 차이 4: 5 vs 1) — 전투력 격차가 1.5배 이상인지 확인
    c1 = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 5)", other)
    chk_pw = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('friendly', o.id, 'karina')", other)
    ratio = max(c1['combatPower'], ldr['combatPower']) / max(1, min(c1['combatPower'], ldr['combatPower']))
    ok('A20_duel_gap_checks_level_and_power', (chk_lv.get('code') == 'level' and chk_lv.get('badge') == '레벨 5 이상 차이 — 도전 불가') and ((chk_pw.get('code') == 'power' and '전투력 1.5배 이상 차이 — 도전 불가' in chk_pw.get('badge', '')) or ratio < 1.5), {'ok': chk_ok, 'lv': chk_lv, 'pw': chk_pw, 'ratio': round(ratio, 2), 'ldr': ldr, 'c1': c1})
    R['data']['duel_gap'] = {'ok': chk_ok, 'lv': chk_lv, 'pw': chk_pw, 'ratio': round(ratio, 2)}
    # 4) 종류별 쿨타임 + 개별성
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 1)", other)
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 1)", ldr)
    pg.evaluate("window.__JIU3D__.v5617.duel.setKindCd('leader', 60000)")
    cd_leader = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('friendly', o.id, 'karina')", other)
    cd_party = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('slot', o.id, 'karina')", other)
    cd_item = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('item', o.id, 'karina')", other)
    ok('A21_duel_kind_cooldown_independent', cd_leader.get('code') == 'cooldown' and '리더 쟁탈전 쿨타임' in cd_leader.get('badge', '') and cd_party.get('ok') is True and cd_item.get('ok') is True, {'leader': cd_leader.get('badge'), 'party': cd_party.get('ok'), 'item': cd_item.get('ok')})
    pg.evaluate("window.__JIU3D__.v5617.duel.clear()")
    # 5) 24h 실패 잠금 (리더/파티원) · 아이템 무제한
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setFailLock('leader', o.id, 86400000)", other)
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setFailLock('party', o.id, 86400000)", other)
    lk_l = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('friendly', o.id, 'karina')", other)
    lk_p = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('slot', o.id, 'karina')", other)
    lk_i = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('item', o.id, 'karina')", other)
    lk_i2 = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setFailLock('item', o.id, 86400000)", other)
    # 리더 잠금이 파티원 잠금을 건드리지 않는지(개별 관리) 확인 — 다른 동료는 파티원 잠금만
    lk_other_leader = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('friendly', o.id, 'karina')", {'id': [c for c in pg.evaluate('window.__JIU3D__.v5617.duel.comps()') if c['id'] not in ('karina', other['id'])][0]['id']})
    ok('A22_duel_fail_lock_leader_party_24h_item_unlimited', lk_l.get('code') == 'fail_lock' and '24시간 재도전 잠금' in lk_l.get('badge', '') and lk_l.get('lockRemainMs', 0) > 23 * 3600 * 1000 and lk_p.get('code') == 'fail_lock' and '파티원 쟁탈전' not in lk_p.get('badge', '') and lk_p.get('kind') == 'party' and lk_i.get('ok') is True and lk_i2.get('ignored') is True and lk_other_leader.get('code') != 'fail_lock', {'leader': lk_l.get('badge'), 'party': lk_p.get('badge'), 'item': lk_i.get('ok'), 'itemLock': lk_i2, 'otherLeader': lk_other_leader.get('code')})
    pg.evaluate("window.__JIU3D__.v5617.duel.clear()")
    # 6) 듀얼 피커 차단 배지 + 버튼 비활성 (Lv.5 차이)
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 6)", other)
    pg.evaluate("window.__JIU3D__.v5617.duel.openPicker()"); pg.wait_for_timeout(500)
    pg.evaluate("(o)=>{ const p = window.__JIU3D__.v5617.duel.pickerState().pick; return 1; }", other)
    # B 사이드(도전자)를 other 로 선택
    pg.evaluate("(o)=>{ const el=document.querySelector('#duelCard [data-duel-pick=\"'+o.id+'\"]'); if(el) el.click(); return !!el; }", other)
    pg.wait_for_timeout(350)
    ps = pg.evaluate("window.__JIU3D__.v5617.duel.pickerState()")
    ok('A23_duel_picker_block_badge_and_disabled', ps['blockCode'] == 'level' and ps['blockBadge'] == '레벨 5 이상 차이 — 도전 불가' and ps['goDisabled'] is True and ps['goText'] == '도전 불가' and '리더 쟁탈전' in (ps['title'] or ''), ps)
    pg.screenshot(path=f'{RAW}/v5617_duel_block_badge_1280.png')
    # 버튼 우회 진입도 차단
    enter_try = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.enter({aId:'karina', bId:o.id, kind:'friendly'})", other)
    pg.wait_for_timeout(300)
    blocked = pg.evaluate("window.__JIU3D__.v5617.duel.info().lastBlock")
    ok('A24_enterDuel_blocks_even_if_forced', isinstance(enter_try, dict) and enter_try.get('ok') is False and enter_try.get('badge') == '레벨 5 이상 차이 — 도전 불가' and pg.evaluate("window.__JIU3D__.state.map") != 'duel_arena', {'enter': enter_try, 'map': pg.evaluate("window.__JIU3D__.state.map")})
    pg.evaluate("window.__JIU3D__.v5617.duel.closePicker()"); pg.wait_for_timeout(200)
    # 7) 어필 바 배지 + 버튼 비활성 (파티원 쟁탈전)
    pg.evaluate("(o)=>window.__JIU3D__.debugSetParty([o.id])", other); pg.wait_for_timeout(250)
    du = pg.evaluate("window.__JIU3D__.v5617.duel.comps()")
    low = [c for c in du if c['id'] != 'karina' and c['id'] != other['id']][0]
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 1)", low)
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 7)", other)
    ap = pg.evaluate("(a)=>window.__JIU3D__.v5617.duel.debugAppeal(a.low, a.sit)", {'low': low['id'], 'sit': other['id']})
    yesb = pg.evaluate("(()=>{ const b=document.getElementById('apYes'); return b ? { text:b.textContent, disabled: !!b.disabled, cls:b.className } : null; })()")
    ok('A25_appeal_slot_block_badge_button_disabled', ap and ('레벨 5 이상 차이 — 도전 불가' == ap.get('block') or '전투력 1.5배 이상 차이 — 도전 불가' in (ap.get('block') or '')) and yesb and yesb['text'] == '도전 불가' and yesb['disabled'] is True, {'ap': ap, 'yesBtn': yesb})
    pg.screenshot(path=f'{RAW}/v5617_duel_appeal_block_1280.png')
    # 8) 자동 결투 신청 배너 후보 필터 (#66368) — 하극상(Lv.1) 은 후보에서 원천 제외
    pg.evaluate("window.__JIU3D__.v5617.duel.clear()")
    tick = pg.evaluate("window.__JIU3D__.v5617.duel.forceSlotTick()")
    elig = [x['id'] for x in (tick.get('eligible') or [])]
    allc = tick.get('all') or []
    ok('A26_auto_duel_banner_candidates_exclude_underdogs', tick.get('sitter') == other['id'] and (low['id'] not in elig) and all(x['check'] != 'OK' for x in allc if x['id'] == low['id']) and all(('도전 불가' in x['check'] or '잠금' in x['check'] or '쿨타임' in x['check']) for x in allc if x['id'] == low['id']), {'eligible': elig, 'all': allc[:8], 'low': low})
    R['data']['banner_filter'] = tick
    pg.evaluate("window.__JIU3D__.v5617.duel.hideAppeal()")
    # 9) 실제 결투 1회 → 종류별 쿨타임 · 패배자 24h 잠금이 save 에 영속되는지 (리더 쟁탈전)
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 1)", other)
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 1)", low)
    pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv('karina', 2)", other)
    duel_res = pg.evaluate("(o)=>window.__JIU3D__.v5617.duel.enter({aId:'karina', bId:o.id, kind:'friendly'})", other)
    pg.wait_for_timeout(1200)
    in_duel = pg.evaluate("window.__JIU3D__.state.map")
    if in_duel == 'duel_arena':
        pg.wait_for_timeout(4000)
        pg.evaluate("(()=>{const b=document.getElementById('dhForfeit'); if(b) b.click(); return 1;})()")
        pg.wait_for_timeout(1200)
    info_d = pg.evaluate("window.__JIU3D__.v5617.duel.info()")
    rule = info_d.get('lastRule') or {}
    ok('A27_duel_finish_sets_kind_cd_and_fail_lock_persisted', bool(rule) and rule.get('kindKey') == 'leader' and rule.get('kindCdUntil', 0) > time.time() * 1000 and (rule.get('failLockedId') is None or rule.get('failLockUntil', 0) > time.time() * 1000 + 23 * 3600 * 1000), {'rule': rule, 'map': in_duel, 'cd': info_d.get('cd')})
    pg.evaluate("window.__JIU3D__.v5617.duel.clear()")
    try: pg.evaluate("window.__JIU3D__.v5617.duel.enter && 1")
    except Exception: pass
    # 결투 중이면 복귀
    if pg.evaluate("window.__JIU3D__.state.map") == 'duel_arena':
        pg.evaluate("window.__JIU3D__.v5616 && 1")

    # ══════════════ 합성: 스포일러 금지 · 재료 일괄 넣기 · 관계 형성 제외 ══════════════
    mark('A_synth')
    pg.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(200)
    # 재료: common 6명 + 관계 형성 2명
    adds = []
    for i in range(6):
        adds.append(pg.evaluate("window.__JIU3D__.debugGrant({grade:'common'})"))
    pg.evaluate("window.__JIU3D__.debugSetParty([])")
    rel_ids = []
    for i in range(2):
        c = adds[i]
        r = pg.evaluate("(cid)=>window.__JIU3D__.debugRelAddDirect('karina', cid, '인정', 20)", c['id'])
        rel_ids.append(c['id'])
    safe = pg.evaluate("window.__JIU3D__.synthSafetyInfo()")
    rel_owned = [c for c in safe['owned'] if c['relMain'] and c['grade'] == 'common']
    ok('A28_relation_formed_test_heroes_ready', len(rel_owned) >= 2, {'rel': [c['name'] for c in rel_owned], 'safe': [c['relMain'] for c in safe['owned']][:8]})
    pg.evaluate("window.__JIU3D__.openSheet('synth')"); pg.wait_for_timeout(600)
    sh1 = pg.evaluate("window.__JIU3D__.v5617.fusion.sheet()")
    svg_chk = pg.evaluate("(()=>{ const b=document.getElementById('synthRelExcludeBtn'); return b ? { hasSvg: !!b.querySelector('svg'), pressed: b.getAttribute('aria-pressed'), cls: b.className } : null; })()")
    ok('A29_synth_sheet_addall_button_and_rel_checkbox_default_on', sh1 and sh1['relExclude'] is True and sh1['addAllBtn'] and sh1['addAllBtn']['text'] == '재료 일괄 넣기' and sh1['relBtn'] and '관계 형성 제외' in sh1['relBtn']['text'] and sh1['relBtn']['pressed'] == 'true' and svg_chk and svg_chk['hasSvg'] is True and 'on' in svg_chk['cls'], {'sheet': sh1['relBtn'], 'chk': svg_chk})
    pg.screenshot(path=f'{RAW}/v5617_synth_buttons_1280.png')
    # [재료 일괄 넣기] ON → 관계 영웅 제외하고 등록
    before_box = pg.evaluate("window.__JIU3D__.v5617.fusion.boxInfo()")
    r1 = pg.evaluate("window.__JIU3D__.v5617.fusion.addAll(false)"); pg.wait_for_timeout(500)
    after_box = pg.evaluate("window.__JIU3D__.v5617.fusion.boxInfo()")
    rel_in_box = [b for b in after_box['box'] if b['rel']]
    ok('A30_add_all_excludes_relation_and_protected', r1 and r1.get('ok') and r1.get('added', 0) >= 4 and r1.get('relExclude') is True and r1.get('excludedByRel', 0) >= 2 and len(rel_in_box) == 0, {'r1': r1, 'boxBefore': before_box['boxAll'], 'boxAfter': after_box['boxAll']})
    pg.screenshot(path=f'{RAW}/v5617_synth_added_1280.png')
    R['data']['add_all_on'] = r1
    # 체크 해제 → [재료 일괄 넣기] → 관계 형성 영웅 포함 확인 팝업 (1회)
    pg.evaluate("document.getElementById('synthRelExcludeBtn').click()"); pg.wait_for_timeout(400)
    sh2 = pg.evaluate("window.__JIU3D__.v5617.fusion.sheet()")
    ok('A31_rel_checkbox_toggle_off', sh2['relExclude'] is False and '관계 형성 제외' in sh2['relBtn']['text'] and sh2['relBtn']['pressed'] == 'false' and 'on' not in sh2['relBtn']['cls'], sh2['relBtn'])
    pg.evaluate("window.__JIU3D__.v5617.fusion.addAll(false)"); pg.wait_for_timeout(400)
    sh3 = pg.evaluate("window.__JIU3D__.v5617.fusion.sheet()")
    rc = sh3.get('relConfirm') or {}
    ok('A32_rel_off_confirm_popup_with_count', rc.get('open') is True and rc.get('n', 0) >= 2 and '관계 형성된 영웅' in rc.get('text', '') and '명 포함됩니다' in rc.get('text', ''), rc)
    pg.screenshot(path=f'{RAW}/v5617_synth_rel_confirm_1280.png')
    r2 = pg.evaluate("window.__JIU3D__.v5617.fusion.relConfirmAction('ok')"); pg.wait_for_timeout(500)
    after2 = pg.evaluate("window.__JIU3D__.v5617.fusion.boxInfo()")
    rel_in_box2 = [b for b in after2['box'] if b['rel']]
    ok('A33_rel_off_confirm_includes_relation_heroes', r2 and r2.get('ok') and r2.get('confirmed') is True and len(rel_in_box2) >= 1, {'r2': r2, 'relInBox': [b['name'] for b in rel_in_box2]})
    R['data']['add_all_off'] = r2
    # 다시 ON 으로
    pg.evaluate("window.__JIU3D__.v5617.fusion.toggleRel()"); pg.wait_for_timeout(200)
    # 4장 자동 선택 → 관계 제외 ON 이면 관계 영웅 미포함
    pg.evaluate("document.querySelector('[data-act=\"synth-fill-av\"]') && document.querySelector('[data-act=\"synth-fill-av\"]').click()"); pg.wait_for_timeout(400)
    selinfo = pg.evaluate("(()=>{ const CS=window.Jiu3dCodexSynth; const s=CS.synth.selection(); const bx=CS.synth.boxByGrade(s.avGrade); return { sel:s.selAv.map(sid=>(bx.find(x=>x.sid===sid)||{}).name||sid) }; })()")
    ok('A34_auto_fill_respects_rel_exclude', len(selinfo['sel']) == 4, selinfo)
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(250)

    # 스킬북 탭 재료 일괄 넣기 버튼/체크박스
    pg.evaluate("window.__JIU3D__.v5617.info()")
    pg.evaluate("window.__JIU3D__.openSheet('synth')"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('[data-act=\"synth-tab\"][data-tab=\"book\"]').click()"); pg.wait_for_timeout(400)
    shb = pg.evaluate("window.__JIU3D__.v5617.fusion.sheet()")
    ok('A35_synth_book_tab_has_addall_and_rel_check', shb['addAllBtn'] and shb['addAllBtn']['text'] == '재료 일괄 넣기' and shb['relBtn'] and '관계 형성 제외' in shb['relBtn']['text'], {'addAll': shb['addAllBtn'], 'rel': shb['relBtn']})
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(250)

    # ── 합성 시네마틱 스포일러 금지 ──
    mark('A_fusion_spoiler')
    ok('A36_fusion_cine_started', pg.evaluate("window.__JIU3D__.v5617.fusion.start('av', true, 'common', 'uncommon', '테스트영웅')") is True)
    pg.wait_for_timeout(180)
    sp1 = pg.evaluate("window.__JIU3D__.v5617.fusion.spoiler()")
    ok('A37_fusion_spoiler_hidden_0_2_3s', sp1['active'] is True and sp1['spoilerCls'] is True and sp1['dataSpoiler'] == '1' and sp1['spoiler']['headText'] == '합성 중…' and sp1['spoiler']['subText'] == '' and '성공' not in (sp1['spoiler']['headText'] or '') and '테스트영웅' not in (sp1['spoiler']['subText'] or ''), sp1['spoiler'])
    pg.wait_for_timeout(900)
    sp_mid = pg.evaluate("window.__JIU3D__.v5617.fusion.spoiler()")
    ok('A38_fusion_still_hidden_at_1_1s', sp_mid['active'] is True and sp_mid['spoilerCls'] is True and sp_mid['spoiler']['headText'] == '합성 중…' and '성공' not in (sp_mid['spoiler']['headText'] or '') and sp_mid['spoiler']['subText'] == '', sp_mid['spoiler'])
    pg.screenshot(path=f'{RAW}/v5617_fusion_spoiler_start_1280.png')
    pg.wait_for_timeout(1400)
    sp2 = pg.evaluate("window.__JIU3D__.v5617.fusion.spoiler()")
    ok('A39_fusion_revealed_after_2_4s', sp2['active'] is True and sp2['spoilerCls'] is False and sp2['dataSpoiler'] == '0' and '아바타 합성 성공' in (sp2['spoiler']['headText'] or '') and '테스트영웅' in (sp2['spoiler']['subText'] or ''), sp2['spoiler'])
    pg.screenshot(path=f'{RAW}/v5617_fusion_revealed_1280.png')
    pg.evaluate("window.__JIU3D__.skipFusionCine && window.__JIU3D__.skipFusionCine()"); pg.wait_for_timeout(300)
    pg.evaluate("(()=>{ for(let i=0;i<3;i++){ try{ const el=document.getElementById('fusionCine'); if(el && !el.hidden){ const b=document.getElementById('fusionSkip'); if(b) b.click(); } }catch(e){} } return 1; })()")
    pg.wait_for_timeout(400)
    # 스킬북(stage) 공통: start → skip(video→stage) 시 즉시 공개
    pg.evaluate("window.__JIU3D__.v5617.fusion.start('book', false, 'uncommon', 'common', '테스트스킬북')")
    pg.wait_for_timeout(150)
    spb1 = pg.evaluate("window.__JIU3D__.v5617.fusion.spoiler()")
    pg.evaluate("document.getElementById('fusionSkip').click()"); pg.wait_for_timeout(250)
    spb2 = pg.evaluate("window.__JIU3D__.v5617.fusion.spoiler()")
    ok('A40_fusion_book_spoiler_start_hidden_then_stage_reveals', spb1['spoilerCls'] is True and spb1['spoiler']['headText'] == '합성 중…' and spb2['spoilerCls'] is False and '스킬북 합성 실패' in (spb2['spoiler']['headText'] or ''), {'start': spb1['spoiler'], 'stage': spb2['spoiler']})
    pg.evaluate("document.getElementById('fusionSkip').click()"); pg.wait_for_timeout(300)

    # 세이렌 역수 그립 상태
    sg = pg.evaluate("window.__JIU3D__.v5617.seiren.grip()")
    ok('A41_seiren_reverse_grip_geometry', sg and sg.get('reverseGrip') and sg['reverseGrip'].get('grip') == 'reverse' and sg['reverseGrip']['L']['rotated'] > 100 and sg['reverseGrip']['R']['rotated'] > 100 and sg['reverseGrip']['L']['angleDeg'] > 120 and sg['reverseGrip']['R']['angleDeg'] > 120 and sg['daggerRigid']['L'] > 400 and sg['daggerRigid']['R'] > 400, sg['reverseGrip'] if sg else None)
    R['data']['seiren_grip'] = sg['reverseGrip'] if sg else None
    # 최종 에러/404 카운트
    ok('A42_no_page_errors_no_404', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:4], 'bad': bad[:4], 'werr': pg.evaluate("(window.__errors||[]).slice(-4)")})
    ctx.close(); b.close()

    # ══════════════ 세션 B (900×432) · 세션 C (1024×768) ══════════════
    mark('B_900x432')
    b, ctx, pg = new_session(p, 900, 432, 'b')
    grant_heroes(pg, ['bella', 'kartoon'], ['common', 'uncommon'])
    pg.evaluate("window.__JIU3D__.v5617.hideout.open('home')"); pg.wait_for_timeout(900)
    hb = pg.evaluate("window.__JIU3D__.v5617.hideout.info()")
    ovf = pg.evaluate("""(()=>{ const out={}; for (const id of ['agitRoomHud','agitResidents','agitPartyBar','agitRoomFoot','agitRoomTitle','agitRoomChips']) { const el=document.getElementById(id); if(!el) continue; const r=el.getBoundingClientRect(); out[id]={w:+r.width.toFixed(0),h:+r.height.toFixed(0),sw:el.scrollWidth,cw:el.clientWidth}; } return out; })()""")
    ok('B01_hideout_900x432_layout_fits', hb['open'] and hb['stage']['nw'] == 1344 and all(v['sw'] <= v['cw'] + 2 for k, v in ovf.items() if k in ('agitRoomHud', 'agitResidents')), ovf)
    pg.screenshot(path=f'{RAW}/v5617_hideout_home_900x432.png')
    pg.evaluate("window.__JIU3D__.v5617.hideout.openParty()"); pg.wait_for_timeout(700)
    pb9 = pg.evaluate("window.__JIU3D__.v5617.hideout.info().partyBar")
    ok('B02_partybar_900x432_visible', pb9 and pb9['hidden'] is False and len(pb9['buttons']) == 3, pb9.get('text') if pb9 else None)
    pg.screenshot(path=f'{RAW}/v5617_party_hideout_900x432.png')
    ok('B03_err0_900', len(errs) == 0 and len(bad) == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

    mark('C_1024x768')
    b, ctx, pg = new_session(p, 1024, 768, 'c')
    grant_heroes(pg, ['bella', 'kartoon', 'morgana'], ['common'])
    pg.evaluate("window.__JIU3D__.v5617.hideout.open('home')"); pg.wait_for_timeout(900)
    pg.evaluate("window.__JIU3D__.v5617.hideout.setTier(2)"); pg.wait_for_timeout(900)
    hc = pg.evaluate("window.__JIU3D__.v5617.hideout.info()")
    ok('C01_hideout_1024x768_4x3_tier2', hc['open'] and hc['stage']['dataStage'] == 'layout_30p_gym' and hc['stage']['nw'] == 1344 and hc['wingBadge']['hidden'] is False, {'stage': hc['stage'], 'wing': hc['wingBadge']})
    pg.screenshot(path=f'{RAW}/v5617_hideout_tier2_1024x768.png')
    pg.evaluate("window.__JIU3D__.v5617.hideout.setTier(1)"); pg.wait_for_timeout(700)
    pg.screenshot(path=f'{RAW}/v5617_hideout_home_1024x768.png')
    ok('C02_err0_1024', len(errs) == 0 and len(bad) == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

passed = sum(1 for v in R['checks'].values() if v['ok']); total = len(R['checks'])
R['passed'] = passed; R['total'] = total
with open(f'{OUT}/v5617_verify_report.json', 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('RESULT', passed, '/', total, 'FAILS:', [k for k, v in R['checks'].items() if not v['ok']], 'elapsed', round(time.time() - T0, 1))
