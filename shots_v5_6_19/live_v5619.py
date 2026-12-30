#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.19 라이브 검증 — HTTP 200 · 배지 3D · v5.6.19 · B+C 외곽선 · 타겟 FrontSide-under · 카리나 너프/사통과 · 아바타 합성 2D 누끼 · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_19'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GHPAGES = os.popen(f'cd {ROOT} && git rev-parse --short origin/gh-pages').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL, 'commit': COMMIT, 'ghpages_commit': GHPAGES, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()

live_ok = False; status = None; html = ''
for i in range(90):
    try:
        status, body = get(URL); html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.19' in html and '《JIU ONLINE》 3D · v5.6.19 · 태초의 섬' in html
                and 'A.v5619 =' in html and 'const INK_OUTLINE = {' in html and 'function makeTargetShellMat' in html
                and 'const FUSION_2D_KEYS' in html and 'const KARINA_HARVEST' in html and "HERO_ICON_VER = '5619'" in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5619_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

asset_files = {
    'index.html': 'index.html',
    'assets/fullbody_2d/fb_seiren_cutout.webp?v=5617': 'assets/fullbody_2d/fb_seiren_cutout.webp',
    'assets/fullbody_2d/fb_karina_cutout.webp?v=5617': 'assets/fullbody_2d/fb_karina_cutout.webp',
    'assets/fullbody_2d/fb_sword_saint_v4_cutout.webp?v=5617': 'assets/fullbody_2d/fb_sword_saint_v4_cutout.webp',
    'assets/fullbody_2d/fb_garent_cutout.webp?v=5617': 'assets/fullbody_2d/fb_garent_cutout.webp',
    'assets/fullbody_2d/fb_normal02_f_cutout.webp?v=5617': 'assets/fullbody_2d/fb_normal02_f_cutout.webp',
    'assets/fullbody_2d/fb_magic04_f_cutout.webp?v=5617': 'assets/fullbody_2d/fb_magic04_f_cutout.webp',
    'assets/cathedral_2d_v5614.js?v=5615': 'assets/cathedral_2d_v5614.js',
    'assets/three.min.js': 'assets/three.min.js',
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
        page.evaluate("window.__JIU3D__.enterGame('v5619live')"); page.wait_for_timeout(500)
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
        page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); try{A.cmdClose&&A.cmdClose()}catch(e){}; A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
        page.wait_for_timeout(1200)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.closeSheet&&A.closeSheet()}catch(e){}; return 1;})()")
        page.wait_for_timeout(400)
        keys_base = page.evaluate("Object.keys(localStorage).sort()")

        v = page.evaluate("window.__JIU3D__.v5619()")
        ink = v['ink']; lead = [u for u in ink['units'] if u['leader']]
        rep['v5619'] = {k: v[k] for k in ('version', 'title', 'badge', 'auto', 'leaderState')}
        ck('L01_version_badge_title_5619_live', v['badge'].strip() == '3D · v5.6.19' and v['version'] == 'v5.6.19' and 'v5.6.19' in v['title'], {'badge': v['badge'], 'title': v['title']})
        ck('L02_live_ink_config_and_units_frontSide_under', ink['enabled'] and ink['px'] == 1.15 and ink['color'] == '#1d1826' and ink['rimColor'] == '#ffd27a' and ink['inkOrder'] == -1 and ink['tgtOrder'] == -2 and ink['rimOrder'] == 15
           and abs(ink['uW'] - ink['px'] * ink['worldPerPx']) < 0.0002 and len(ink['units']) >= 1
           and all(u['side'] == 'FrontSide' and u['depthWrite'] is False and u['transparent'] is False and u['renderOrder'] == -1 and u['meshes'] >= 1 for u in ink['units'])
           and len(lead) == 1 and lead[0]['rimMeshes'] == 1 and lead[0]['rimBlend'] == 'Additive' and all(u['rimMeshes'] == 0 for u in ink['units'] if not u['leader']),
           {'ink': {k: ink[k] for k in ('px', 'color', 'rimColor', 'worldPerPx', 'uW', 'uRimW')}, 'units': [(u['kind'], u['enemy'], u['leader'], u['meshes'], u['rimMeshes']) for u in ink['units']]})
        # 전장 타겟 + 토글
        page.evaluate("window.__JIU3D__.debugNoSpawn(true)"); page.wait_for_timeout(200)
        page.evaluate("window.__JIU3D__.debugTeleportZone('bridge')"); page.wait_for_timeout(1600)
        ld = page.evaluate("(()=>{const m=document.getElementById('ldModal'); if(!m||m.hidden) return null; const b=document.querySelector('#ldOpts [data-ld-opt]'); if(b) b.click(); return b?b.getAttribute('data-ld-opt'):null;})()")
        if ld is not None:
            page.wait_for_timeout(600); page.evaluate("(()=>{try{window.__JIU3D__.v5613.closeModal()}catch(e){} return 1;})()"); page.wait_for_timeout(300)
        page.evaluate("window.__JIU3D__.v5619ClearTargets()"); page.wait_for_timeout(200)
        page.evaluate("window.__JIU3D__.debugFreezeEnemies(true)")
        for kind, dx, dz in [('orc', 1.15, 0.25), ('goblin', 2.3, 0.65), ('kobalt', 2.7, -0.45)]:
            page.evaluate("(a)=>window.__JIU3D__.debugSpawnAtOffset(a[0], a[1], a[2])", [kind, dx, dz]); page.wait_for_timeout(150)
        tp = None
        for _ in range(20):
            page.wait_for_timeout(250)
            tp = page.evaluate("window.__JIU3D__.v5619TargetProbe()")
            if tp.get('tg'): break
        page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugClearFloaters&&A.debugClearFloaters(); A.debugFxClear&&A.debugFxClear(); return 1;})()")
        page.wait_for_timeout(600); page.evaluate("window.__JIU3D__.debugClearFloaters && window.__JIU3D__.debugClearFloaters()"); page.wait_for_timeout(300)
        v1 = page.evaluate("window.__JIU3D__.v5619()"); tg = v1['target']
        page.screenshot(path=f'{OUT}/live_v5619_ink.png')
        ck('L03_live_target_frontSide_under_and_ink_enemies', tg is not None and tg['mode'] == 'frontSideUnder' and tg['side'] == 'FrontSide' and tg['depthWrite'] is False and tg['renderOrder'] == -2 and tg['marker'] is True
           and len([u for u in v1['ink']['units'] if u['enemy']]) == 3 and all(u['renderOrder'] == -1 for u in v1['ink']['units']), {'tp': tp, 'tg': tg})
        page.evaluate("window.__JIU3D__.v5619LegacyTarget(true)"); page.wait_for_timeout(250)
        tl = page.evaluate("window.__JIU3D__.v5619().target")
        page.evaluate("window.__JIU3D__.v5619LegacyTarget(false)"); page.wait_for_timeout(250)
        tn = page.evaluate("window.__JIU3D__.v5619().target")
        ck('L04_live_target_legacy_backside_vs_frontSide_swap', tl and tl['mode'] == 'legacyBackSide' and tl['side'] == 'BackSide' and tl['renderOrder'] == 17 and tn and tn['mode'] == 'frontSideUnder' and tn['side'] == 'FrontSide' and tn['renderOrder'] == -2, {'legacy': tl, 'new': tn})
        page.evaluate("window.__JIU3D__.v5619InkSet({enabled:false})"); page.wait_for_timeout(200)
        voff = page.evaluate("window.__JIU3D__.v5619().ink"); page.screenshot(path=f'{OUT}/live_v5619_ink_off.png')
        page.evaluate("window.__JIU3D__.v5619InkSet({enabled:true})"); page.wait_for_timeout(200)
        von = page.evaluate("window.__JIU3D__.v5619().ink")
        ck('L05_live_ink_toggle_off_on', len(voff['units']) == 0 and len(von['units']) == 4 and all(u['side'] == 'FrontSide' for u in von['units']), {'off': len(voff['units']), 'on': len(von['units'])})
        # 결투장 — 카리나 영혼 소환수 0.35/0.35 + ghostPass
        kc = page.evaluate("window.__JIU3D__.v5615.grantHero('karina')")
        page.evaluate("(id)=>window.__JIU3D__.v5617.duel.setCompLv(id, 1)", kc['id'])
        page.evaluate("window.__JIU3D__.v5617.duel.clear()")
        ds = page.evaluate("(id)=>window.__JIU3D__.debugDuelStart('karina', id, 'friendly')", kc['id'])
        page.wait_for_timeout(2600)
        d0 = page.evaluate("window.__JIU3D__.v5619()")
        su = [a for a in d0['duel']['aux'] if a['kind'] == 'summon']
        page.screenshot(path=f'{OUT}/live_v5619_duel.png')
        ck('L06_live_duel_karina_summons_2_at_035_hp_035_ghostPass', d0['duel']['active'] is True and len(su) == 2 and all(a['alive'] and a['ownerKey'] == 'karina' and a['atk'] == max(5, round(a['ownerAtk'] * 0.35)) and a['hpMax'] == max(30, round(a['ownerHpMax'] * 0.35)) and a['ghostPass'] for a in su),
           {'aux': d0['duel']['aux']})
        page.evaluate("window.__JIU3D__.debugDuelExit && window.__JIU3D__.debugDuelExit()"); page.wait_for_timeout(1500)
        # 아바타 합성 2D 누끼 연출
        r1 = page.evaluate("window.__JIU3D__.v5619FusionStart('seiren', {success: true})"); page.wait_for_timeout(400)
        page.evaluate("window.__JIU3D__.fusionSkip()"); page.wait_for_timeout(250)
        page.evaluate("window.__JIU3D__.v5619FusionHold(4.2)")
        fc = None
        for _ in range(24):
            page.wait_for_timeout(250)
            fc = page.evaluate("window.__JIU3D__.v5619().fusion")
            if fc.get('actorKind') == '2d' and (fc.get('actor2d') or {}).get('loaded') and (fc.get('actor2d') or {}).get('shadow') and abs((fc.get('actorPos') or {}).get('z', 9) - 0.02) < 0.03: break
        page.screenshot(path=f'{OUT}/live_v5619_fusion.png')
        ck('L07_live_fusion_2d_cutout_seiren', r1.get('ok') is True and fc.get('actorKind') == '2d' and (fc.get('actor2d') or {}).get('loaded') is True and (fc.get('actor2d') or {}).get('texW') == 864 and (fc.get('actor2d') or {}).get('shadow') is True and abs((fc.get('actorPos') or {}).get('z', 9) - 0.02) < 0.03,
           {'a2': fc.get('actor2d'), 'pos': fc.get('actorPos')})
        page.evaluate("window.__JIU3D__.v5619FusionHold(null); window.__JIU3D__.v5619FusionEnd()"); page.wait_for_timeout(300)
        keys_now = page.evaluate("Object.keys(localStorage).sort()")
        ck('L08_live_no_new_localstorage_keys', all(k in ('jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth', 'jiu3d_v5_legacy_handled', 'jiu3d_v5_save_prev', 'jiu3d_agit_v1', 'jiu3d_pickmeup_v1', 'jiu3d_rel_grades_v563', 'jiu3d_living_decisions_v5613', 'jiu3d_story_codex_v5613', 'jiu3d_v5613_living', 'jiu3d_v5613_story_codex', 'jiu3d_dialogue_pack_v1_200', 'jiu3d_knight_skills_v562', 'jiu3d_rel_200_extra_v1') for k in keys_now), keys_now)
        errn = page.evaluate("(window.__errors||[]).length")
        ck('L09_live_zero_page_errors', len(errs) == 0 and errn == 0, {'js': errs[:4], 'win': page.evaluate('(window.__errors||[]).slice(-3)')})
        ck('L10_live_zero_404', len(bad) == 0, bad[:6])
        ctx.close(); b.close()
else:
    ck('L00_live_http_version', False, rep['http'])

passed = sum(1 for v in checks.values() if v['ok']); total = len(checks)
rep['checks'] = checks; rep['summary'] = {'pass': passed, 'total': total}
rep['assets_ok'] = bool(assets_ok and len(asset_files) >= 8)
rep['livepass'] = bool(live_ok and assets_ok and passed == total and total >= 10)
with open(f'{OUT}/live_v5619_report.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livepass'], passed, '/', total, 'elapsed', round(time.time() - t0, 1), 'FAILS', [k for k, v in checks.items() if not v['ok']])
