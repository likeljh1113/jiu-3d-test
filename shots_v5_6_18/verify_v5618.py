#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.18 — 로컬 헤드리스 검증 (1280×720 · 900×432 · 1024×768)
   ① P0 세이렌 역수 정점 회전 롤백 (#66724 · 2651)
   ② 2650 미니 상태창 최종 확정 ([성향] 이름 + Lv · HP/MP/EXP ~20% 콤팩트 + 2×2 스킬 4칸 · 투명 스탯 줄 · 풀컬러 ◇ 패시브 26~28px)
   ③ 5종 게임사급 아이콘 연결 (?v=5618) — 2×2 · 태초의 패시브 줄
   ④ 세이렌 그림자 분신 50:50 랜덤 (1기 70% vs 2기 각 40%) · 재소환 15초 · 내장 패시브 +1/기 · 스킬북 3종
   ⑤ 2645 고대비 스킬 VFX (어두운 외곽 실루엣 + 고채도 코어 + 바닥 룬 파동 + 스파크 ~1.7×)
   ⑥ 결투장 실제 스킬/MP/VFX + 분신/소환수 동반 참전
"""
import functools, http.server, threading, os, sys, json, time, hashlib
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_18'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8901
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.18', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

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
ok('S01_version_strings_v5618', '<title>《JIU ONLINE》 3D · v5.6.18 · 태초의 섬</title>' in idx and '<span class="hud-badge">3D · v5.6.18</span>' in idx
   and '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.18</div>' in idx and "3D · v5.6.18 · 태초의 섬'" in idx, {'title': 'v5.6.18'})
ok('S02_p0_rollback_removed_rotate_code', 'function rotateSeirenDaggersReverse' not in idx and 'rotateSeirenDaggersReverse(info);' not in idx and 'info.seirenReverseGrip = null;' in idx and '_handW' not in idx and 'v5.6.18 P0 (#66724)' in idx,
   {'hasFn': 'function rotateSeirenDaggersReverse' in idx, 'hasCall': 'rotateSeirenDaggersReverse(info);' in idx})
SRC_IC = '/workspace/work/aden-idle-rpg/art_20261230_seiren_primordial_icons/icons'
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
pairs = [('icon_primordial_passive.webp', 'icon_primordial_passive_256.webp'), ('icon_seiren_01_flurry.webp', 'icon_seiren_01_flurry.webp'), ('icon_seiren_02_clone.webp', 'icon_seiren_02_clone.webp'),
         ('icon_seiren_03_assassinate.webp', 'icon_seiren_03_assassinate.webp'), ('icon_seiren_04_ultimate.webp', 'icon_seiren_04_ultimate.webp')]
same = all(os.path.exists(f'{ROOT}/assets/icons/{d}') and sha(f'{ROOT}/assets/icons/{d}') == sha(f'{SRC_IC}/{s}') for d, s in pairs)
ok('S03_five_icons_copied_and_cache_5618', same and all(("'assets/icons/icon_" + n + ".webp?v=' + HERO_ICON_VER") in idx for n in ['primordial_passive', 'seiren_01_flurry', 'seiren_02_clone', 'seiren_03_assassinate', 'seiren_04_ultimate'])
   and "HERO_ICON_VER = '5618'" in idx, {'same': same})
ok('S04_mini_html_2x2_grid_no_old_rows', idx.count('id="msSkillGrid"') == 1 and idx.count('id="mscSkillGrid"') == 1 and 'id="msTrait"' not in idx and 'id="msSkills"' not in idx and 'id="mscSkills"' not in idx and 'id="mscTrait"' not in idx and idx.count('class="ms-buffs"') == 2,
   {'grid': idx.count('msSkillGrid'), 'trait': idx.count('id="msTrait"'), 'skills': idx.count('id="msSkills"')})
ok('S05_v5618_css_present', '<style id="v5618Css">' in idx and '.mini-status .ms-sq4{' in idx and '.ms-bf.dm.pri{' in idx and '.ms-q.locked img.ms-qic' in idx and '.mini-status .ms-statline{flex:0 0 100%;width:100%;margin-top:3px;padding:2px 1px!important' in idx
   and '.mini-status.folded .ms-core' in idx and '.mini-status .ms-skills,.mini-status .ms-trait{display:none!important}' in idx)
ok('S06_clone_50_50_and_passive_constants', 'chanceOne: 0.5, respawnSec: 15' in idx and 'abilityPct: 0.70, abilityPctTwo: 0.40' in idx and 'seirenCloneAtkBonus' in idx and 'dmgBase += seirenCloneAtkBonus();' in idx and 'if (c.key === \'seiren\') base += seirenCloneAtkBonus();' in idx)
ok('S07_hero_active_registry_4_slots', all(k in idx for k in ["seiren_clone: { id: 'seiren_clone', key: 'seiren', slot: 0, unique: true", "seiren_flurry: {", "seiren_assassinate: {", "seiren_ultimate: {", "bookId: 'book_twin'", "bookId: 'book_shadow'", "bookId: 'book_shadow_raise'", 'HERO_SKILL_ORDER = { seiren:', 'function heroSkillSlots', 'function heroLearnBookSkill']))
ok('S08_high_contrast_vfx_code', all(k in idx for k in ['function spawnRuneWave', 'function spawnDarkRing', 'function spawnArcPlusDark', 'function spawnHeroSkillVfx', "kind: 'runewave'", 'const K = 1.7;', 'const K = 1.75', 'spawnCircular' if False else 'spawnDarkRing(cx, cz, 0.6, 2.1 * K * 0.72']))
ok('S09_duel_real_skill_mp_aux_code', all(k in idx for k in ['function duelPickSkill', 'function duelSetupAuxAllies', 'function updateDuelAux', 'function duelSpawnClonesFor', 'function duelAliveClonesFor', 'u.duelCds[_sk.id] = _sk.cdMs / 1000', 'u.duelSkill = _sk; u.castSkill = true', "try { duelSetupAuxAllies(); }", 'updateDuelAux(dt, t)']))
ok('S10_save_compat_no_new_localstorage_keys', "SAVE_KEY = 'jiu3d_v5_save'" in idx and "localStorage.setItem('jiu3d_v5" not in idx and 'if (!s.heroSkills || typeof s.heroSkills !== \'object\' || Array.isArray(s.heroSkills)) s.heroSkills = {};' in idx and 'save.heroSkills' in idx)
ok('S11_name_line_trait_prefix_no_taechotag', ("'<span class=\"ms-traitname\">' + escHtml(T.name || '무성향') + '</span> <span class=\"ms-nm\">' + escHtml(c.name) + '</span>'") in idx and ('<span class=\"ms-bf dm pri\" data-p=\"primordial\"') in idx)

# ══════════════════════════ 브라우저 공통 ══════════════════════════
def enter(page, tag):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5618%s')" % tag)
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
    page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.debugCloseAll&&A.debugCloseAll()}catch(e){}; return 1;})()")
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
    return b, ctx, pg

with sync_playwright() as p:
    # ══════════════ 세션 A (1280×720) ══════════════
    mark('A_boot')
    b, ctx, pg = new_session(p, 1280, 720, 'a')
    v0 = pg.evaluate("window.__JIU3D__.v5618()")
    ok('A01_boot_v5618_err0_no404', v0['badge'] == '3D · v5.6.18' and v0['version'] == 'v5.6.18' and len(errs) == 0 and len(bad) == 0 and v0['errors'] == 0, {'badge': v0['badge'], 'errs': errs[:3], 'bad': bad[:3]})
    ok('A02_p0_rollback_runtime_no_reverse_grip', v0['rollback']['hasRotateFn'] is False and v0['rollback']['htmlHasCall'] is False and v0['rollback']['reverseGrip'] is None and v0['rollback']['daggerRigid'] and v0['rollback']['daggerRigid']['L'] > 300 and v0['rollback']['daggerRigid']['R'] > 300, v0['rollback'])
    pg.wait_for_timeout(700)
    v1 = pg.evaluate("window.__JIU3D__.v5618()")
    m1 = v1['mini']
    ok('A03_name_line_trait_name_lv_only', m1['traitName'] == '수호자' and m1['name'].replace(' ', '').startswith('수호자세이렌') and m1['nameHasTrait'] is True and m1['nameHasTag'] is False and m1['lv'] == 'Lv.1' and m1['lvHasSpeed'] is False and m1['traitRow'] == 'removed' and m1['skillsRow'] == 'removed', {'name': m1['name'], 'lv': m1['lv']})
    slots0 = m1['slots']
    ok('A04_grid_2x2_four_slots_before_learn', len(slots0) == 4 and len(set((s['rect']['x'], s['rect']['y']) for s in slots0)) == 4 and len(set(s['rect']['x'] for s in slots0)) == 2 and len(set(s['rect']['y'] for s in slots0)) == 2
       and slots0[0]['kind'] in ('active', 'ready') and slots0[0]['img'] == 'assets/icons/icon_seiren_02_clone.webp?v=5618' and all(slots0[i]['kind'] == 'locked' and slots0[i]['hasLock'] for i in (1, 2, 3))
       and [slots0[1]['img'], slots0[2]['img'], slots0[3]['img']] == ['assets/icons/icon_seiren_01_flurry.webp?v=5618', 'assets/icons/icon_seiren_03_assassinate.webp?v=5618', 'assets/icons/icon_seiren_04_ultimate.webp?v=5618'],
       {'kinds': [s['kind'] for s in slots0], 'imgs': [s['img'] for s in slots0], 'rects': [s['rect'] for s in slots0]})
    loaded = pg.evaluate("""(()=>{ const out=[]; for (const im of document.querySelectorAll('#msSkillGrid img.ms-qic, #msBuffs img.ms-pi')) out.push({src: im.getAttribute('src'), ok: im.complete && im.naturalWidth>0, nw: im.naturalWidth}); return out; })()""")
    ok('A05_five_icons_actual_img_loaded', len(loaded) >= 5 and all(x['ok'] and x['nw'] in (256,) for x in loaded), loaded)
    # 컴팩트 바 + 2x2 우측 배치
    barsR = pg.evaluate("(()=>{ const r=document.getElementById('msHpN').parentElement.getBoundingClientRect(); const g=document.getElementById('msSkillGrid').getBoundingClientRect(); const root=document.getElementById('miniStatus').getBoundingClientRect(); return {barsR:+r.right.toFixed(1), barsW:+r.width.toFixed(1), gridL:+g.left.toFixed(1), gridR:+g.right.toFixed(1), rootW:+root.width.toFixed(1), rootR:+root.right.toFixed(1)}; })()")
    ok('A06_bars_compact_20pct_grid_right', m1['barsPct'] is not None and 55 <= m1['barsPct'] <= 80 and m1['grid'] and m1['grid']['w'] <= 70 and barsR['gridL'] >= barsR['barsR'] - 1 and barsR['gridR'] <= barsR['rootR'] + 1, {'barsPct': m1['barsPct'], 'grid': m1['grid'], **barsR})
    # 패시브 줄 (태초의 + 성향 + 전투태세)
    pv = m1['passives']
    ok('A07_passive_row_fullcolor_26_28px_incl_primordial', len(pv) >= 3 and pv[0]['p'] == 'primordial' and pv[0]['img'] == 'assets/icons/icon_primordial_passive.webp?v=5618' and abs(pv[0]['w'] - 28) <= 2 and abs(pv[0]['h'] - 28) <= 2
       and all(x['diag'] >= 24 and x['svg'] and x['tip'] for x in pv[1:]) and all(len(x['tip']) > 6 for x in pv)
       and m1['hasPotionIcons'] is False and ('물약' not in m1['passivesText']) and ('귀환' not in m1['passivesText']) and ('2:1' not in m1['passivesText']),
       {'passives': [(x['p'], x['w'], x['h'], x['diag'], x['color']) for x in pv], 'text': m1['passivesText']})
    st = m1['statline']
    ok('A08_statline_transparent_textshadow_no_pill', st['bg'] in ('rgba(0, 0, 0, 0)', 'transparent') and st['border'].startswith('0px') and 'none' in (st['bgImage'] or 'none') and st['shadow'] == 'none' and '0px 1px 3px' in (st['textShadow'] or '') and st['hasPill'] is False and ('전투력' in (st['text'] or '') or len(st['text'] or '') > 4), st)
    pg.screenshot(path=f'{RAW}/v5618_mini_hud_1280.png', clip={'x': 0, 'y': 20, 'width': 300, 'height': 240})
    pg.screenshot(path=f'{RAW}/v5618_boot_1280.png')
    # 탭 툴팁
    pg.evaluate("(()=>{ const el=document.querySelector('#msBuffs .ms-bf.pri'); el && el.click(); return 1; })()")
    pg.wait_for_timeout(350)
    tip = pg.evaluate("(()=>{ const t=document.getElementById('msTip'); return t ? {hidden: t.hidden, text: t.textContent} : null; })()")
    pg.screenshot(path=f'{RAW}/v5618_mini_passive_tip_1280.png', clip={'x': 0, 'y': 20, 'width': 420, 'height': 300})
    ok('A09_tap_passive_shows_tooltip', tip and tip['hidden'] is False and '[태초의]' in (tip['text'] or ''), tip)
    pg.evaluate("(()=>{ const g=document.querySelector('#msSkillGrid .ms-q'); g && g.click(); return 1; })()")
    pg.wait_for_timeout(350)
    tip2 = pg.evaluate("(()=>{ const t=document.getElementById('msTip'); return t ? {hidden: t.hidden, text: t.textContent} : null; })()")
    ok('A10_tap_skill_slot_shows_tooltip', tip2 and tip2['hidden'] is False and '그림자 분신' in (tip2['text'] or '') and ('50%' in (tip2['text'] or '')), tip2)

    # ── 세이렌 그림자 분신 50:50 · 내장 패시브 +1/기 ──
    mark('A_clone')
    pg.wait_for_timeout(600)
    c0 = pg.evaluate("window.__JIU3D__.v5618().clone")
    ok('A11_clone_boot_50_50_state_consistent', c0['aliveCount'] in (1, 2) and c0['roll'] == c0['aliveCount'] and all(p['pct'] == (0.7 if c0['roll'] == 1 else 0.4) for p in c0['perms']) and c0['atkBonus'] == c0['aliveCount'] and c0['effAtk'] == c0['baseAtk'] + c0['aliveCount']
       and all(p['atk'] == max(3, round(c0['baseAtk'] * p['pct'])) for p in c0['perms']), c0)
    r1 = pg.evaluate("window.__JIU3D__.v5618ForceRoll(true)")
    pg.wait_for_timeout(400)
    v_r1 = pg.evaluate("window.__JIU3D__.v5618()")
    stat_r1 = pg.evaluate("Array.from(document.querySelectorAll('#msStatLine .st b')).map(b=>parseInt(b.textContent.replace(/,/g,''),10))")
    pg.wait_for_timeout(500)
    stat_r1 = pg.evaluate("Array.from(document.querySelectorAll('#msStatLine .st b')).map(b=>parseInt(b.textContent.replace(/,/g,''),10))")
    ok('A12_force_roll_1clone_70pct_bonus1', r1['roll'] == 1 and r1['alive'] == 1 and r1['pct'] == 0.7 and r1['atkBonus'] == 1 and len(r1['perms']) == 1 and r1['perms'][0]['pct'] == 0.7 and (v_r1['clone']['effAtk'] == v_r1['clone']['baseAtk'] + 1) and ((1 + v_r1['clone']['baseAtk']) in stat_r1), {'r1': r1, 'effAtk': v_r1['clone']['effAtk'], 'baseAtk': v_r1['clone']['baseAtk'], 'stat': stat_r1})
    r2 = pg.evaluate("window.__JIU3D__.v5618ForceRoll(false)")
    pg.wait_for_timeout(400)
    v_r2 = pg.evaluate("window.__JIU3D__.v5618()")
    ok('A13_force_roll_2clone_40pct_each_bonus2', r2['roll'] == 2 and r2['alive'] == 2 and r2['pct'] == 0.4 and r2['atkBonus'] == 2 and len(r2['perms']) == 2 and all(p['pct'] == 0.4 for p in r2['perms']) and (v_r2['clone']['effAtk'] == v_r2['clone']['baseAtk'] + 2), r2)
    # HUD slot0 active state with 2 clones
    sl_r2 = v_r2['skills']['slots'][0]
    ok('A14_hud_slot0_active_with_clones', sl_r2['kind'] == 'active' and sl_r2['ready'] is True and v_r2['mini']['slots'][0]['kind'] == 'active', sl_r2)
    # 죽음 → 15초 카운트다운 + HUD 초수/어두운 막
    pg.evaluate("(()=>{ const A=window.__JIU3D__; let n=0; while (A.v5618().clone.aliveCount > 0 && n < 6) { A.debugKillShadow(); n++; } return n; })()")
    pg.wait_for_timeout(1200)
    vd = pg.evaluate("window.__JIU3D__.v5618()")
    s0d = vd['mini']['slots'][0]
    ok('A15_clone_death_respawn15_hud_countdown_sweep', vd['clone']['aliveCount'] == 0 and 0 < vd['clone']['respawnT'] <= 15 and s0d['kind'] == 'used' and s0d['sec'] is not None and s0d['hasSweep'] is True and 0 < float(s0d['cd']) <= 15, {'respawnT': vd['clone']['respawnT'], 'slot': s0d})
    pg.screenshot(path=f'{RAW}/v5618_mini_clone_cd_1280.png', clip={'x': 0, 'y': 20, 'width': 300, 'height': 240})
    pg.evaluate("window.__JIU3D__.debugShadowRespawnT(0)")
    pg.wait_for_timeout(900)
    vr = pg.evaluate("window.__JIU3D__.v5618().clone")
    ok('A16_respawn_after_15s_rerolls_and_resummons', vr['aliveCount'] in (1, 2) and vr['roll'] == vr['aliveCount'] and vr['respawnT'] == 0, vr)
    # 50:50 분포 실측 (20회)
    mark('A_roll_dist')
    rolls = []
    for i in range(20):
        pg.evaluate("(()=>{ const A=window.__JIU3D__; let n=0; while (A.v5618().clone.aliveCount > 0 && n < 6) { A.debugKillShadow(); n++; } A.debugShadowRespawnT(0); return 1; })()")
        pg.wait_for_timeout(420)
        rr = pg.evaluate("window.__JIU3D__.v5618().clone.roll")
        rolls.append(rr)
    n1 = sum(1 for x in rolls if x == 1); n2 = sum(1 for x in rolls if x == 2)
    ok('A17_roll_distribution_50_50_both_outcomes', n1 + n2 == 20 and n1 > 0 and n2 > 0 and 3 <= n1 <= 17, {'n1': n1, 'n2': n2, 'rolls': rolls})
    R['data']['roll_dist'] = {'n1': n1, 'n2': n2, 'rolls': rolls}

    # ── 스킬북 3종 학습 (합성 시트 UI 버튼 → save.heroSkills) ──
    mark('A_skillbook')
    pg.evaluate("window.__JIU3D__.v5618GrantBook('book_twin', 1); window.__JIU3D__.v5618GrantBook('book_shadow', 1); window.__JIU3D__.v5618GrantBook('book_shadow_raise', 1);")
    pg.evaluate("window.__JIU3D__.openSheet('synth')"); pg.wait_for_timeout(600)
    pg.evaluate("(()=>{ const t=document.querySelector('[data-act=\"synth-tab\"][data-tab=\"book\"]'); if (t) t.click(); return !!t; })()")
    pg.wait_for_timeout(500)
    btns = []
    for gsel in ('4', '3'):
        pg.evaluate("(g)=>{ const c=document.querySelector('#sheetTabs [data-act=\"synth-bk-grade\"][data-grade=\"'+g+'\"], [data-act=\"synth-bk-grade\"][data-grade=\"'+g+'\"]'); if (c) c.click(); }", gsel)
        pg.wait_for_timeout(450)
        btns += pg.evaluate("Array.from(document.querySelectorAll('#sheetBody [data-act=\"learn-hero-book\"]')).map(b=>({book:b.getAttribute('data-book'), text:b.textContent.trim()}))")
        if gsel == '4': pg.screenshot(path=f'{RAW}/v5618_synth_seiren_books_1280.png')
    ok('A18_synth_book_tab_seiren_learn_buttons', len(btns) == 3 and {b['book'] for b in btns} == {'book_twin', 'book_shadow', 'book_shadow_raise'} and all('세이렌 습득' in b['text'] for b in btns), btns)
    pg.evaluate("(()=>{ const c=document.querySelector('[data-act=\"synth-bk-grade\"][data-grade=\"4\"]'); if (c) c.click(); return !!c; })()"); pg.wait_for_timeout(450)
    pg.evaluate("document.querySelector('#sheetBody [data-act=\"learn-hero-book\"][data-book=\"book_twin\"]').click()"); pg.wait_for_timeout(500)
    learnt = pg.evaluate("(()=>{ const A=window.__JIU3D__; return {learned: (A.state&&1 ? null : null), v: A.v5618().skills.learned, books: {twin: A.v5618BookCount('book_twin'), shadow: A.v5618BookCount('book_shadow'), raise: A.v5618BookCount('book_shadow_raise')}}; })()")
    ok('A19_learn_first_book_consumes_and_saves', learnt['books']['twin'] == 0 and learnt['v'].get('seiren_flurry') is True and learnt['books']['shadow'] == 1, learnt)
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.v5618LearnBook('book_shadow'); window.__JIU3D__.v5618LearnBook('book_shadow_raise');"); pg.wait_for_timeout(500)
    v3 = pg.evaluate("window.__JIU3D__.v5618()")
    sl3 = v3['mini']['slots']
    ok('A20_all_four_slots_ready_with_4_icons', len(sl3) == 4 and all(s['kind'] in ('ready', 'active') for s in sl3) and all(s['hasLock'] is False for s in sl3)
       and [s['img'] for s in sl3] == ['assets/icons/icon_seiren_02_clone.webp?v=5618', 'assets/icons/icon_seiren_01_flurry.webp?v=5618', 'assets/icons/icon_seiren_03_assassinate.webp?v=5618', 'assets/icons/icon_seiren_04_ultimate.webp?v=5618']
       and [d['id'] for d in v3['skills']['defs']] == ['seiren_clone', 'seiren_flurry', 'seiren_assassinate', 'seiren_ultimate'] and 'MP 5' in sl3[1]['tip'] and '쿨타임 8초' in sl3[1]['tip'],
       {'slots': [(s['kind'], s['img'], s['tip']) for s in sl3], 'defs': v3['skills']['defs']})
    ls = pg.evaluate("(()=>{ try { const j=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); return j.heroSkills || null; } catch(e){ return null; } })()")
    ok('A21_heroSkills_persisted_in_save', ls and ls.get('karina', {}).get('seiren_flurry') is True and ls['karina'].get('seiren_assassinate') is True and ls['karina'].get('seiren_ultimate') is True, ls)
    pg.screenshot(path=f'{RAW}/v5618_mini_hud_all4_1280.png', clip={'x': 0, 'y': 20, 'width': 300, 'height': 240})

    # ── 필드 스킬 발동: 실제 스킬 이름 + MP + 쿨타임 + 고대비 VFX + 스킬명 플로터 ──
    mark('A_field_skill')
    pg.evaluate("window.__JIU3D__.debugTeleportZone('pier')")
    pg.wait_for_timeout(1200)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    pg.wait_for_timeout(500)

    def field_cast(sid, expect_name, shot_path):
        pg.evaluate("(()=>{ const A=window.__JIU3D__; A.debugKillAll(); A.debugClearFloaters&&A.debugClearFloaters(); const s=A.debugSpawnAtOffset('kobalt', 1.1, 0); return s || null; })()")
        pg.wait_for_timeout(300)
        rr = pg.evaluate("(sid)=>window.__JIU3D__.v5618ForceHeroSkill('karina', sid)", sid)
        got = []
        for _ in range(60):
            got = pg.evaluate("Array.from(document.querySelectorAll('.floater.skillname')).map(e=>e.textContent)")
            if any(expect_name in x for x in got): break
            pg.wait_for_timeout(50)
        vfx_now = pg.evaluate("window.__JIU3D__.v5618().vfx")
        try: pg.screenshot(path=shot_path)
        except Exception: pass
        return rr, got, vfx_now

    es = pg.evaluate("(()=>{ const A=window.__JIU3D__; A.debugKillAll(); A.debugClearFloaters&&A.debugClearFloaters(); const s=A.debugSpawnAtOffset('kobalt', 1.1, 0); return s || null; })()")
    R['data']['field_enemy'] = es
    pg.wait_for_timeout(300)
    f1 = pg.evaluate("window.__JIU3D__.v5618ForceHeroSkill('karina', 'seiren_flurry')")
    ok('A22_field_hero_skill_flurry_cast_mp5_cd8', f1 and f1.get('castSkill') is True and f1.get('skillId') == 'seiren_flurry' and f1.get('skillName') == '그림자 난무' and (f1['mpBefore'] - f1['mpAfter']) == 5 and abs(f1.get('heroCd', {}).get('seiren_flurry', 0) - 8) < 0.3, f1)
    fl = []
    vfx1 = {}
    for _ in range(60):
        fl = pg.evaluate("Array.from(document.querySelectorAll('.floater.skillname')).map(e=>e.textContent)")
        if any('그림자 난무' in x for x in fl):
            vfx1 = pg.evaluate("window.__JIU3D__.v5618().vfx"); break
        pg.wait_for_timeout(50)
    pg.screenshot(path=f'{RAW}/v5618_vfx_flurry_cast_1280.png')
    ok('A23_field_skill_name_floater_and_high_contrast_vfx', any('그림자 난무' in x for x in fl) and vfx1 and vfx1.get('runeWaves', 0) >= 1 and vfx1.get('darkArcs', 0) >= 1 and vfx1.get('shards', 0) >= 3 and vfx1.get('sparks', 0) >= 5 and vfx1.get('arcs', 0) >= 3, {'floaters': fl[:6], 'vfx': vfx1})
    pg.wait_for_timeout(900)
    # flurry 쿨다운 중 → 다음 우선순위 '그림자 암살' 자동 선택 (ultimate 쿨만 초기화)
    f2, fl2, vfx2 = field_cast('seiren_ultimate', '그림자 암살', f'{RAW}/v5618_vfx_assassinate_cast_1280.png')
    ok('A24_flurry_on_cooldown_next_skill_assassinate', f2 and f2.get('castSkill') is True and f2.get('skillId') == 'seiren_assassinate' and f2.get('skillName') == '그림자 암살' and (f2['mpBefore'] - f2['mpAfter']) == 8, f2)
    pg.wait_for_timeout(900)
    f3, fl3, vfx3 = field_cast('seiren_ultimate', '그림자 비기', f'{RAW}/v5618_vfx_ultimate_cast_1280.png')
    ok('A25_ultimate_cast_mp14', f3 and f3.get('castSkill') is True and f3.get('skillId') == 'seiren_ultimate' and f3.get('skillName') == '그림자 비기' and (f3['mpBefore'] - f3['mpAfter']) == 14 and abs(f3.get('heroCd', {}).get('seiren_ultimate', 0) - 18) < 0.3, f3)
    R['data']['field_vfx'] = {'flurry': vfx1, 'assassinate': vfx2, 'ultimate': vfx3}
    # VFX 비교용: 대표 스킬 4종 + 일반 스킬 고정 발사 컷
    pg.wait_for_timeout(1500)
    for sid, nm in [('seiren_flurry', 'flurry'), ('seiren_assassinate', 'assassinate'), ('seiren_ultimate', 'ultimate'), ('seiren_clone', 'summon'), ('__generic__', 'generic')]:
        rv = pg.evaluate("(sid)=>window.__JIU3D__.v5618ShotVfx('karina', sid === '__generic__' ? 'nope' : sid)", sid)
        pg.wait_for_timeout(300)
        pg.screenshot(path=f'{RAW}/v5618_vfx_{nm}_cut_1280.png')
        R['data'].setdefault('vfx_cuts', {})[nm] = {'spawn': rv, 'fx': pg.evaluate("window.__JIU3D__.v5618().vfx")}
        pg.wait_for_timeout(1500)
    vc = R['data']['vfx_cuts']
    ok('A26_vfx_cuts_all_high_contrast_features', all(vc[k]['spawn']['runeWaves'] >= 1 and vc[k]['spawn']['darkArcs'] >= 1 and vc[k]['fx']['shards'] >= 3 for k in ('flurry', 'assassinate', 'ultimate', 'generic')) and vc['ultimate']['spawn']['arcs'] >= 5 and vc['flurry']['spawn']['arcs'] >= 5, {k: (vc[k]['spawn']['runeWaves'], vc[k]['spawn']['arcs'], vc[k]['spawn']['darkArcs'], vc[k]['fx']['shards']) for k in vc})
    # clone cast skill (summon) = 50:50 재소환
    cc = pg.evaluate("(()=>{ const A=window.__JIU3D__; let n=0; while (A.v5618().clone.aliveCount > 0 && n < 6) { A.debugKillShadow(); n++; } A.debugShadowRespawnT(0); return A.v5618CloneCast(); })()")
    ok('A27_clone_active_skill_summon_returns_clones', cc and cc.get('n') in (1, 2) and cc.get('alive') == cc.get('n') and cc.get('roll') == cc.get('n') and cc.get('bonus') == cc.get('n'), cc)
    R['data']['boot_mini'] = m1

    ok('A33_no_page_errors_no_404_sessionA', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:4], 'bad': bad[:4], 'werr': pg.evaluate("(window.__errors||[]).slice(-4)")})
    ctx.close(); b.close()


    # ══════════════ 세션 D (1280×720 · 결투장 실제 스킬/MP/VFX + 분신/소환수 참전) ══════════════
    mark('D_duel')
    errs.clear(); bad.clear()
    b, ctx, pg = new_session(p, 1280, 720, 'd')
    pg.evaluate("(()=>{ const A=window.__JIU3D__; for (const b of ['book_twin','book_shadow','book_shadow_raise']) { A.v5618GrantBook(b, 1); A.v5618LearnBook(b); } A.debugNoSpawn(true); return 1; })()")
    pg.wait_for_timeout(600)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    pg.wait_for_timeout(400)
    # ── 결투장: 실제 스킬/MP/VFX + 분신/소환수 동반 참전 ──
    mark('A_duel')
    pg.evaluate("window.__JIU3D__.debugKillAll()")
    kc = pg.evaluate("window.__JIU3D__.v5615.grantHero('karina')")
    pg.evaluate("(id)=>window.__JIU3D__.v5617.duel.setCompLv(id, 1)", kc['id'])
    pg.evaluate("window.__JIU3D__.v5617.duel.clear()")
    # 리더·카리나 모두 레벨 1 · 스킬북 학습 상태(그림자 난무·암살·비기) 로 결투
    ds = pg.evaluate("(id)=>window.__JIU3D__.debugDuelStart('karina', id, 'friendly')", kc['id'])
    pg.wait_for_timeout(2600)
    d0 = pg.evaluate("window.__JIU3D__.v5618()")
    aux0 = d0['duel']['aux']
    sh0 = [a for a in aux0 if a['kind'] == 'shadow']; su0 = [a for a in aux0 if a['kind'] == 'summon']
    ok('A28_duel_enter_aux_clones_and_summons_joined', ds and ds.get('ok') and d0['duel']['active'] is True and d0['duel']['phase'] in ('intro', 'fight')
       and len(sh0) in (1, 2) and all(a['owner'] == 'karina' and a['alive'] for a in sh0) and all(a['pct'] == (0.7 if len(sh0) == 1 else 0.4) for a in sh0)
       and len(su0) == 2 and all(a['owner'] == kc['id'] and a['alive'] and a['atk'] > 0 for a in su0),
       {'aux': aux0, 'summary': d0['duel']['auxSummary'], 'phase': d0['duel']['phase']})
    pg.evaluate("window.__JIU3D__.debugDuelSkipIntro && window.__JIU3D__.debugDuelSkipIntro()")
    pg.wait_for_timeout(300)
    pg.evaluate("[window.__JIU3D__.v5618DuelDummy('a'), window.__JIU3D__.v5618DuelDummy('b')]")
    pg.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(2)")
    # 1차: 스킬 시전 + VFX 창 (2초 벽시계 ≈ 게임 1.5~2초) — 둘 다 스킬 1회 이상 사용하도록 더미 리셋 반복
    vfxd = None; shot_mid = False
    for k in range(6):
        pg.wait_for_timeout(700)
        if k == 1:
            pg.evaluate("[window.__JIU3D__.v5618DuelDummy('a'), window.__JIU3D__.v5618DuelDummy('b')]")
        if k == 2 and not shot_mid:
            pg.screenshot(path=f'{RAW}/v5618_duel_skill_1280.png'); shot_mid = True
            vfxd = pg.evaluate("window.__JIU3D__.v5618().vfx")
        if k in (3, 5):
            pg.evaluate("[window.__JIU3D__.v5618DuelDummy('a'), window.__JIU3D__.v5618DuelDummy('b')]")
        dd = pg.evaluate("window.__JIU3D__.v5618().duel")
        if dd['phase'] != 'fight': break
        if (dd['units'][0]['skillCount'] >= 1 and dd['units'][1]['skillCount'] >= 1):
            break
    pg.wait_for_timeout(500)
    pg.evaluate("[window.__JIU3D__.v5618DuelDummy('a'), window.__JIU3D__.v5618DuelDummy('b')]")
    # 2차: 보조 참전(그림자 분신 + 영혼 소환수) 타격 로그가 둘 다 남을 때까지 (더미 리셋으로 결투 유지)
    for k in range(10):
        pg.wait_for_timeout(600)
        dd2 = pg.evaluate("window.__JIU3D__.v5618().duel")
        if dd2['phase'] != 'fight': break
        logk = dd2['log']
        has_sh = any(x.get('ally') and '그림자 분신' in (x.get('by') or '') for x in logk)
        has_su = any(x.get('ally') and '영혼 소환수' in (x.get('by') or '') for x in logk)
        if has_sh and has_su and dd2['units'][0]['skillCount'] >= 1 and dd2['units'][1]['skillCount'] >= 1: break
        pg.evaluate("[window.__JIU3D__.v5618DuelDummy('a'), window.__JIU3D__.v5618DuelDummy('b')]")
    pg.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(1)")
    d1 = pg.evaluate("window.__JIU3D__.v5618()")
    u0, u1 = d1['duel']['units'][0], d1['duel']['units'][1]
    log = d1['duel']['log']
    sk_logs = [x for x in log if x.get('skill')]
    ok('A29_duel_units_use_real_skill_name_mp_cost', d1['duel']['phase'] == 'fight' and u0['skillCount'] >= 1 and u1['skillCount'] >= 1 and '그림자 난무' in u0['skillsUsed'] and '영혼 수확' in u1['skillsUsed']
       and len(sk_logs) >= 1 and any(x.get('skillName') == '그림자 난무' and x.get('mp') == 5 for x in sk_logs) and any(x.get('by') == '카리나' and x.get('skillName') == '영혼 수확' and x.get('mp') == 4 for x in sk_logs)
       and (u0['mp'] < u0['mpMax'] or len(u0['cds']) > 0 or u0['cds'].get('seiren_flurry', 0) > 0),
       {'u0': {k: u0[k] for k in ('mp', 'mpMax', 'skillCount', 'skillsUsed', 'cds')}, 'u1': {k: u1[k] for k in ('mp', 'mpMax', 'skillCount', 'skillsUsed', 'cds')}, 'logs': sk_logs[:4]})
    ok('A30_duel_aux_allies_deal_damage_logged', any(x.get('ally') and '그림자 분신' in (x.get('by') or '') for x in log) and any(x.get('ally') and '영혼 소환수' in (x.get('by') or '') for x in log), [x for x in log if x.get('ally')][:6])
    R['data']['duel_log'] = log
    R['data']['duel_vfx'] = vfxd or pg.evaluate("window.__JIU3D__.v5618().vfx")
    # 자연 종료(HP 30% 안전 중단) → 결과 카드 (실제 스킬 · MP / 동반 참전 요약)
    pg.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(3)")
    dr = None
    for k in range(14):
        pg.wait_for_timeout(600)
        st = pg.evaluate("(()=>{ const el=document.getElementById('duelResult'); const v=window.__JIU3D__.v5618(); return { phase: v.duel.phase, open: !!(el && !el.hidden), text: el ? el.innerText.replace(/\\s+/g,' ').trim().slice(0,700) : '', result: v.duel.result ? { skillCasts: v.duel.result.skillCasts, aux: v.duel.result.aux } : null }; })()")
        if st['phase'] == 'result' and st['open']:
            dr = st; break
    pg.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(1)")
    ok('A31_duel_result_shows_skill_mp_and_aux_lines', bool(dr) and dr['open'] and dr['result'] and any(s['count'] >= 1 for s in (dr['result']['skillCasts'] or [])) and len(dr['result'].get('aux') or []) >= 2
       and '실제 스킬 · MP' in dr['text'] and '동반 참전' in dr['text'] and ('그림자 분신' in dr['text']) and ('영혼 소환수' in dr['text']), dr)
    pg.screenshot(path=f'{RAW}/v5618_duel_result_1280.png')
    pg.evaluate("window.__JIU3D__.debugDuelExit && window.__JIU3D__.debugDuelExit()")
    pg.wait_for_timeout(1800)
    cl = pg.evaluate("window.__JIU3D__.v5618()")
    ok('A32_duel_exit_cleans_aux_back_to_field', cl['duel']['active'] is False and len(cl['duel']['aux']) == 0 and pg.evaluate("window.__JIU3D__.state.map") != 'duel_arena' and len(errs) == 0, {'map': pg.evaluate("window.__JIU3D__.state.map"), 'aux': cl['duel']['aux'], 'errs': errs[:3]})


    ok('D99_no_page_errors_no_404_duel_session', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:4], 'bad': bad[:4], 'werr': pg.evaluate("(window.__errors||[]).slice(-4)")})
    ctx.close(); b.close()

    # ══════════════ 세션 B (900×432 폴드8 접은 화면) ══════════════
    mark('B_900x432')
    b, ctx, pg = new_session(p, 900, 432, 'b')
    g = pg.evaluate("window.__JIU3D__.debugGrant({grade:'uncommon'})")
    pg.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", g['id'])
    pg.wait_for_timeout(1000)
    vb = pg.evaluate("window.__JIU3D__.v5618()")
    lay = pg.evaluate("(()=>{ const l=document.getElementById('miniStatus').getBoundingClientRect(); const c=document.getElementById('miniStatusComp').getBoundingClientRect(); const d=document.getElementById('dock').getBoundingClientRect(); return {l:[l.left,l.top,l.right,l.bottom].map(x=>+x.toFixed(1)), c:[c.left,c.top,c.right,c.bottom].map(x=>+x.toFixed(1)), dockTop:+d.top.toFixed(1), vw:innerWidth, vh:innerHeight}; })()")
    ok('B01_900x432_two_mini_cards_fit_above_dock', vb['mini']['compRoot'] is True and lay['l'][2] <= lay['vw'] and lay['c'][3] <= lay['dockTop'] + 1 and lay['l'][3] <= lay['c'][1] + 1 and len(vb['mini']['slots']) == 4 and vb['mini']['barsPct'] <= 80,
       {'lay': lay, 'barsPct': vb['mini']['barsPct'], 'grid': vb['mini']['grid'], 'slots': len(vb['mini']['slots'])})
    pg.screenshot(path=f'{RAW}/v5618_mini_900x432.png')
    pg.screenshot(path=f'{RAW}/v5618_900x432.png')
    ok('B02_err0_900x432', len(errs) == 0 and len(bad) == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

    # ══════════════ 세션 C (1024×768 4:3) ══════════════
    mark('C_1024x768')
    b, ctx, pg = new_session(p, 1024, 768, 'c')
    g = pg.evaluate("window.__JIU3D__.debugGrant({grade:'rare'})")
    pg.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", g['id'])
    pg.wait_for_timeout(1000)
    vc2 = pg.evaluate("window.__JIU3D__.v5618()")
    layc = pg.evaluate("(()=>{ const l=document.getElementById('miniStatus').getBoundingClientRect(); const c=document.getElementById('miniStatusComp').getBoundingClientRect(); const d=document.getElementById('dock').getBoundingClientRect(); return {l:[l.left,l.top,l.right,l.bottom].map(x=>+x.toFixed(1)), c:[c.left,c.top,c.right,c.bottom].map(x=>+x.toFixed(1)), dockTop:+d.top.toFixed(1)}; })()")
    ok('C01_1024x768_4x3_mini_cards_fit', vc2['mini']['compRoot'] is True and layc['c'][3] <= layc['dockTop'] + 1 and layc['l'][3] <= layc['c'][1] + 1 and len(vc2['mini']['slots']) == 4 and vc2['mini']['passives'] and len([x for x in vc2['mini']['passives']]) >= 3, {'lay': layc, 'barsPct': vc2['mini']['barsPct']})
    pg.screenshot(path=f'{RAW}/v5618_mini_1024x768.png')
    pg.screenshot(path=f'{RAW}/v5618_1024x768.png')
    ok('C02_err0_1024x768', len(errs) == 0 and len(bad) == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

passed = sum(1 for v in R['checks'].values() if v['ok']); total = len(R['checks'])
R['passed'] = passed; R['total'] = total
R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
with open(f'{OUT}/v5618_verify_report.json', 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('RESULT', passed, '/', total, 'FAILS:', [k for k, v in R['checks'].items() if not v['ok']], 'elapsed', round(time.time() - T0, 1))
