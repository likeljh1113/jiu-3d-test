#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.18 라이브 검증 — HTTP 200 · 배지 3D · v5.6.18 · P0 롤백 · 2650 미니 HUD · 5종 아이콘 · 분신 50:50 · 고대비 VFX · 결투 스킬/MP/참전 · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_18'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL, 'commit': COMMIT, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()

live_ok = False; status = None; html = ''
for i in range(90):
    try:
        status, body = get(URL); html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.18' in html and '《JIU ONLINE》 3D · v5.6.18 · 태초의 섬' in html
                and 'id="msSkillGrid"' in html and 'A.v5618 =' in html and 'function spawnHeroSkillVfx' in html
                and 'function rotateSeirenDaggersReverse' not in html and 'rotateSeirenDaggersReverse(info);' not in html and 'HERO_ICON_VER = \'5618\'' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5618_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

asset_files = {
    'index.html': 'index.html',
    'assets/icons/icon_primordial_passive.webp?v=5618': 'assets/icons/icon_primordial_passive.webp',
    'assets/icons/icon_seiren_01_flurry.webp?v=5618': 'assets/icons/icon_seiren_01_flurry.webp',
    'assets/icons/icon_seiren_02_clone.webp?v=5618': 'assets/icons/icon_seiren_02_clone.webp',
    'assets/icons/icon_seiren_03_assassinate.webp?v=5618': 'assets/icons/icon_seiren_03_assassinate.webp',
    'assets/icons/icon_seiren_04_ultimate.webp?v=5618': 'assets/icons/icon_seiren_04_ultimate.webp',
    'assets/jiu3d_hideout_v5617.js?v=5617': 'assets/jiu3d_hideout_v5617.js',
    'assets/hideout/hideout_15p_stage.webp?v=5617': 'assets/hideout/hideout_15p_stage.webp',
    'assets/hideout/hideout_layout_30p_stage.webp?v=5617': 'assets/hideout/hideout_layout_30p_stage.webp',
    'assets/fullbody_2d/fb_seiren_cutout.webp?v=5617': 'assets/fullbody_2d/fb_seiren_cutout.webp',
    'assets/fullbody_2d/fb_karina_cutout.webp?v=5617': 'assets/fullbody_2d/fb_karina_cutout.webp',
    'assets/fullbody_2d/fb_sword_saint_v4_cutout.webp?v=5617': 'assets/fullbody_2d/fb_sword_saint_v4_cutout.webp',
    'assets/cathedral_2d_v5614.js?v=5617': 'assets/cathedral_2d_v5614.js',
    'assets/summon_rune_circle_alpha.webp': 'assets/summon_rune_circle_alpha.webp',
}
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
rep['assets'] = ast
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
        page.evaluate("window.__JIU3D__.enterGame('v5618live')"); page.wait_for_timeout(500)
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
        page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); try{A.cmdClose&&A.cmdClose()}catch(e){}; A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
        page.wait_for_timeout(1400)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.closeSheet&&A.closeSheet()}catch(e){}; return 1;})()")
        page.wait_for_timeout(500)

        v = page.evaluate("window.__JIU3D__.v5618()")
        rep['v5618'] = {k: v[k] for k in ('version', 'title', 'badge', 'vw', 'vh', 'rollback', 'clone')}
        ck('L01_version_badge_title_5618_live', v['badge'].strip() == '3D · v5.6.18' and v['version'] == 'v5.6.18' and 'v5.6.18' in v['title'], {'badge': v['badge'], 'title': v['title']})
        ck('L02_live_p0_rollback_no_reverse_grip', v['rollback']['hasRotateFn'] is False and v['rollback']['htmlHasCall'] is False and v['rollback']['reverseGrip'] is None and v['rollback']['daggerRigid'] and v['rollback']['daggerRigid']['L'] > 300 and v['rollback']['daggerRigid']['R'] > 300, v['rollback'])
        m = v['mini']; sl = m['slots']; pv = m['passives']
        ck('L03_live_mini_name_trait_lv_2x2_grid', m['traitName'] == '수호자' and m['name'].replace(' ', '').startswith('수호자세이렌') and m['nameHasTag'] is False and m['lv'] == 'Lv.1' and m['lvHasSpeed'] is False and len(sl) == 4
           and sl[0]['img'] == 'assets/icons/icon_seiren_02_clone.webp?v=5618' and all(sl[i]['kind'] == 'locked' and sl[i]['hasLock'] for i in (1, 2, 3))
           and [sl[1]['img'], sl[2]['img'], sl[3]['img']] == ['assets/icons/icon_seiren_01_flurry.webp?v=5618', 'assets/icons/icon_seiren_03_assassinate.webp?v=5618', 'assets/icons/icon_seiren_04_ultimate.webp?v=5618'],
           {'name': m['name'], 'lv': m['lv'], 'slots': [(s['kind'], s['img']) for s in sl]})
        ck('L04_live_mini_passives_statline_icons_loaded', len(pv) >= 3 and pv[0]['p'] == 'primordial' and pv[0]['img'] == 'assets/icons/icon_primordial_passive.webp?v=5618' and abs(pv[0]['w'] - 28) <= 2 and m['hasPotionIcons'] is False and m['statline']['hasPill'] is False and m['statline']['bg'] in ('rgba(0, 0, 0, 0)', 'transparent')
           and m['barsPct'] <= 80 and 55 <= m['barsPct']
           and page.evaluate("Array.from(document.querySelectorAll('#msSkillGrid img.ms-qic, #msBuffs img.ms-pi')).every(im => im.complete && im.naturalWidth === 256)"),
           {'passives': [(x['p'], x['w'], x['h'], x['img']) for x in pv], 'barsPct': m['barsPct'], 'stat': m['statline']['bg']})
        page.screenshot(path=f'{OUT}/live_v5618_mini.png', clip={'x': 0, 'y': 20, 'width': 300, 'height': 240})
        page.screenshot(path=f'{OUT}/live_v5618_boot.png')
        page.evaluate("(()=>{ const el=document.querySelector('#msBuffs .ms-bf.pri'); el && el.click(); return 1; })()"); page.wait_for_timeout(350)
        tip = page.evaluate("(()=>{ const t=document.getElementById('msTip'); return t ? {hidden: t.hidden, text: t.textContent} : null; })()")
        ck('L05_live_tap_primordial_tooltip', tip and tip['hidden'] is False and '[태초의]' in (tip['text'] or ''), tip)
        c0 = v['clone']
        ck('L06_live_clone_50_50_state_and_bonus', c0['aliveCount'] in (1, 2) and c0['roll'] == c0['aliveCount'] and all(p['pct'] == (0.7 if c0['roll'] == 1 else 0.4) for p in c0['perms']) and c0['atkBonus'] == c0['aliveCount'] and c0['effAtk'] == c0['baseAtk'] + c0['aliveCount'], c0)
        r1 = page.evaluate("window.__JIU3D__.v5618ForceRoll(true)"); page.wait_for_timeout(300)
        r2 = page.evaluate("window.__JIU3D__.v5618ForceRoll(false)"); page.wait_for_timeout(300)
        ck('L07_live_force_roll_1gi_70_2gi_40', r1['roll'] == 1 and r1['alive'] == 1 and r1['pct'] == 0.7 and r1['atkBonus'] == 1 and r1['perms'][0]['atk'] == max(3, round(c0['baseAtk'] * 0.7)) and r2['roll'] == 2 and r2['alive'] == 2 and r2['pct'] == 0.4 and r2['atkBonus'] == 2 and all(p['pct'] == 0.4 for p in r2['perms']), {'r1': r1, 'r2': r2})
        # 스킬북 습득 (그림자 난무) + 4칸 개방
        page.evaluate("(()=>{ const A=window.__JIU3D__; A.v5618GrantBook('book_twin',1); A.v5618LearnBook('book_twin'); return 1; })()"); page.wait_for_timeout(500)
        v2 = page.evaluate("window.__JIU3D__.v5618()")
        ck('L08_live_skillbook_learn_unlocks_slot1', v2['mini']['slots'][1]['kind'] == 'ready' and v2['mini']['slots'][1]['hasLock'] is False and v2['skills']['learned'].get('seiren_flurry') is True and '그림자 난무' in [d['name'] for d in v2['skills']['defs']], {'slot1': v2['mini']['slots'][1], 'defs': v2['skills']['defs']})
        page.screenshot(path=f'{OUT}/live_v5618_mini_learned.png', clip={'x': 0, 'y': 20, 'width': 300, 'height': 240})
        # 필드 스킬 발동: 실제 스킬 이름 · MP 5 · 쿨타임 8 · 고대비 VFX
        page.evaluate("window.__JIU3D__.debugTeleportZone('pier')"); page.wait_for_timeout(1300)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.closeSheet&&A.closeSheet()}catch(e){}; return 1;})()"); page.wait_for_timeout(300)
        page.evaluate("window.__JIU3D__.debugNoSpawn(true)"); page.wait_for_timeout(500)
        page.evaluate("(()=>{ const A=window.__JIU3D__; A.debugKillAll(); A.debugClearFloaters&&A.debugClearFloaters(); A.debugSpawnAtOffset('kobalt', 1.1, 0); return 1; })()"); page.wait_for_timeout(350)
        f1 = page.evaluate("window.__JIU3D__.v5618ForceHeroSkill('karina', 'seiren_flurry')")
        fl = []; vfx = {}
        for _ in range(70):
            fl = page.evaluate("Array.from(document.querySelectorAll('.floater.skillname')).map(e=>e.textContent)")
            if any('그림자 난무' in x for x in fl):
                vfx = page.evaluate("window.__JIU3D__.v5618().vfx"); break
            page.wait_for_timeout(40)
        page.screenshot(path=f'{OUT}/live_v5618_vfx.png')
        ck('L09_live_field_skill_name_mp5_cd8_vfx', f1 and f1.get('castSkill') is True and f1.get('skillId') == 'seiren_flurry' and f1.get('skillName') == '그림자 난무' and (f1['mpBefore'] - f1['mpAfter']) == 5 and abs(f1.get('heroCd', {}).get('seiren_flurry', 0) - 8) < 0.4
           and any('그림자 난무' in x for x in fl) and vfx.get('runeWaves', 0) >= 1 and vfx.get('darkArcs', 0) >= 1 and vfx.get('arcs', 0) >= 3 and vfx.get('shards', 0) >= 3, {'cast': f1, 'floater': fl[:3], 'vfx': vfx})
        # 결투장: 실제 스킬/MP + 분신/소환수 동반 참전
        kc = page.evaluate("window.__JIU3D__.v5615.grantHero('karina')")
        page.evaluate("(id)=>window.__JIU3D__.v5617.duel.setCompLv(id, 1)", kc['id'])
        page.evaluate("window.__JIU3D__.v5617.duel.clear(); window.__JIU3D__.v5618GrantBook('book_shadow',1); window.__JIU3D__.v5618LearnBook('book_shadow'); window.__JIU3D__.v5618GrantBook('book_shadow_raise',1); window.__JIU3D__.v5618LearnBook('book_shadow_raise');")
        ds = page.evaluate("(id)=>window.__JIU3D__.debugDuelStart('karina', id, 'friendly')", kc['id'])
        page.wait_for_timeout(2600)
        d0 = page.evaluate("window.__JIU3D__.v5618()")
        sh = [a for a in d0['duel']['aux'] if a['kind'] == 'shadow']; su = [a for a in d0['duel']['aux'] if a['kind'] == 'summon']
        aux_ok = len(sh) in (1, 2) and all(a['alive'] for a in sh) and len(su) == 2 and all(a['alive'] and a['atk'] > 0 for a in su)
        page.evaluate("window.__JIU3D__.debugDuelSkipIntro && window.__JIU3D__.debugDuelSkipIntro()"); page.wait_for_timeout(300)
        page.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(2)")
        shot = False; d1 = None
        for k in range(12):
            page.wait_for_timeout(600)
            page.evaluate("[window.__JIU3D__.v5618DuelDummy('a'), window.__JIU3D__.v5618DuelDummy('b')]")
            d1 = page.evaluate("window.__JIU3D__.v5618()")
            if not shot and k == 2:
                page.screenshot(path=f'{OUT}/live_v5618_duel.png'); shot = True
            if d1['duel']['phase'] != 'fight': break
            lg = d1['duel']['log']
            if (d1['duel']['units'][0]['skillCount'] >= 1 and d1['duel']['units'][1]['skillCount'] >= 1
                and any(x.get('ally') and '그림자 분신' in (x.get('by') or '') for x in lg) and any(x.get('ally') and '영혼 소환수' in (x.get('by') or '') for x in lg)): break
        page.evaluate("window.__JIU3D__.debugDuelTimeMul && window.__JIU3D__.debugDuelTimeMul(1)")
        lg = d1['duel']['log'] if d1 else []
        skl = [x for x in lg if x.get('skill')]
        u0, u1 = d1['duel']['units'][0], d1['duel']['units'][1]
        ck('L10_live_duel_aux_clones_and_summons_joined', ds and ds.get('ok') and aux_ok, {'aux': d0['duel']['aux'], 'summary': d0['duel']['auxSummary']})
        ck('L11_live_duel_real_skills_mp_and_aux_damage', d1['duel']['phase'] == 'fight' and u0['skillCount'] >= 1 and u1['skillCount'] >= 1 and len(skl) >= 1 and any(x.get('mp', 0) > 0 for x in skl)
           and any(x.get('ally') and '그림자 분신' in (x.get('by') or '') for x in lg) and any(x.get('ally') and '영혼 소환수' in (x.get('by') or '') for x in lg),
           {'u0': {k: u0[k] for k in ('mp', 'mpMax', 'skillCount', 'skillsUsed')}, 'u1': {k: u1[k] for k in ('mp', 'mpMax', 'skillCount', 'skillsUsed')}, 'skl': skl[:3], 'ally': [x for x in lg if x.get('ally')][:2]})
        page.evaluate("(()=>{ const b=document.getElementById('dhForfeit'); if (b) b.click(); return 1; })()")
        page.wait_for_timeout(1500)
        d2 = page.evaluate("(()=>{ const v=window.__JIU3D__.v5618(); return { active: v.duel.active, aux: v.duel.aux, map: window.__JIU3D__.state.map }; })()")
        ck('L12_live_duel_exit_clean', d2['active'] is False and len(d2['aux']) == 0 and d2['map'] != 'duel_arena', d2)
        errn = page.evaluate("(window.__errors||[]).length")
        ck('L13_live_zero_page_errors', len(errs) == 0 and errn == 0, {'js': errs[:4], 'win': page.evaluate('(window.__errors||[]).slice(-3)')})
        ck('L14_live_zero_404', len(bad) == 0, bad[:6])
        ctx.close(); b.close()
else:
    ck('L00_live_http_version', False, rep['http'])

passed = sum(1 for v in checks.values() if v['ok']); total = len(checks)
rep['checks'] = checks; rep['summary'] = {'pass': passed, 'total': total}
rep['assets_ok'] = bool(assets_ok and len(asset_files) >= 12)
rep['livepass'] = bool(live_ok and assets_ok and passed == total and total >= 14)
with open(f'{OUT}/live_v5618_report.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livepass'], passed, '/', total, 'elapsed', round(time.time() - t0, 1), 'FAILS', [k for k, v in checks.items() if not v['ok']])
