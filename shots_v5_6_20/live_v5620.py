#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.20 라이브 검증 — HTTP 200 · 배지 3D · v5.6.20 · 이름표 성향 타이틀 · 휠 중앙 백플레이트 · 패시브 아이콘 28px 통일 · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_20'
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
for i in range(110):
    try:
        status, body = get(URL); html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.20' in html and '《JIU ONLINE》 3D · v5.6.20 · 태초의 섬' in html
                and 'A.v5620 = () => {' in html and 'pl-trait' in html and 'rgba(8,10,18,.68)' in html
                and '.mini-status .ms-buffs .ms-bf.dm{width:28px;height:28px;margin:0;transform:none!important' in html
                and 'stroke-width:2.1!important' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5620_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

asset_files = {
    'index.html': 'index.html',
    'assets/three.min.js': 'assets/three.min.js',
    'assets/jiu_emblem_v54.js': 'assets/jiu_emblem_v54.js',
    'assets/jiu_v54_data.js': 'assets/jiu_v54_data.js',
    'assets/icons/icon_primordial_passive.webp?v=5619': 'assets/icons/icon_primordial_passive.webp',
    'names_800.json': 'names_800.json',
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
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:380])), flush=True)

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
        page.evaluate("window.__JIU3D__.enterGame('v5620live')"); page.wait_for_timeout(500)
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
        page.wait_for_timeout(900)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose&&A.cmdClose()}catch(e){}; try{A.closeSheet&&A.closeSheet()}catch(e){}; return 1;})()")
        page.wait_for_timeout(400)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugClearFloaters&&A.debugClearFloaters(); A.debugFxClear&&A.debugFxClear();}catch(e){} return 1;})()")
        keys_base = page.evaluate("Object.keys(localStorage).sort()")
        for _ in range(30):
            pl = page.evaluate("""(()=>{const p=document.querySelector('#plates .plate.ally'); if(!p) return null; const r=p.getBoundingClientRect(); return {t:(p.querySelector('.pl-top')||{}).textContent||'', op:getComputedStyle(p).opacity, x:+r.left.toFixed(1), y:+r.top.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1), tr:!!p.querySelector('.pl-trait')};})()""")
            if pl and pl['t'] and pl['op'] != '0': break
            page.wait_for_timeout(250)
        v = page.evaluate("window.__JIU3D__.v5620()")
        rep['v5620'] = {k: v[k] for k in ('version', 'title', 'badge')}
        ck('L01_version_badge_title_5620_live', v['version'] == 'v5.6.20' and v['badge'].strip() == '3D · v5.6.20' and 'v5.6.20' in v['title'], {'badge': v['badge'], 'title': v['title']})
        lead = v['leader'] or {}
        ck('L02_live_nameplate_trait_title', pl is not None and pl.get('tr') is True and lead.get('traitName') and pl['t'].startswith(lead['traitName']) and lead['name'] in pl['t'] and '태초의' not in pl['t'],
           {'plate': pl, 'leader': lead})
        page.screenshot(path=f'{OUT}/live_v5620_field.png')
        if pl:
            page.screenshot(path=f'{OUT}/live_v5620_plate.png', clip={'x': max(0, pl['x'] - 40), 'y': max(0, pl['y'] - 30), 'width': min(1280 - max(0, pl['x'] - 40), pl['w'] + 80), 'height': min(720 - max(0, pl['y'] - 30), pl['h'] + 50)})
        bf = v['buffs']
        ck('L03_live_hud_passive_icons_28px_uniform', len(bf) >= 3 and all(abs(x['w'] - 28) < 0.15 and abs(x['h'] - 28) < 0.15 for x in bf)
           and len(set((x['frame']['radius'], x['frame']['border'].split(' solid ')[0], x['frame']['bgImage'], x['frame']['transform']) for x in bf)) == 1
           and all((x['svg'] and abs(x['svg']['w'] - 19) < 0.2) for x in bf if x['p'] != 'primordial')
           and all((x['img'] and 25.0 <= x['img']['w'] <= 28.2) for x in bf if x['p'] == 'primordial')
           and all((x['tip'] or '').strip() for x in bf),
           {'kinds': [x['p'] for x in bf], 'sizes': [(x['w'], x['h']) for x in bf], 'tips': [x['tip'][:24] for x in bf]})
        el = page.query_selector('#miniStatus')
        if el:
            bx = el.bounding_box(); page.screenshot(path=f'{OUT}/live_v5620_hud.png', clip={'x': max(0, bx['x'] - 4), 'y': max(0, bx['y'] - 4), 'width': bx['width'] + 8, 'height': bx['height'] + 8})
        page.evaluate("window.__JIU3D__.debugSetLevel && window.__JIU3D__.debugSetLevel(24, 'karina')")
        page.wait_for_timeout(200)
        page.evaluate("window.__JIU3D__.debugOpenWheel()")
        page.wait_for_timeout(900)
        vw = page.evaluate("window.__JIU3D__.v5620()"); wc = vw['wheelCenter']
        fit = page.evaluate("(()=>{const e=document.getElementById('gwCenter'); return {sw:e.scrollWidth, cw:e.clientWidth, sh:e.scrollHeight, ch:e.clientHeight};})()")
        ck('L04_live_wheel_center_backplate', wc and wc['open'] and wc['box']['border'] == '1px solid rgba(242, 206, 110, 0.38)' and 'rgba(8, 10, 18, 0.68)' in wc['box']['bgImage']
           and 'blur(5px)' in wc['box']['backdrop'] and wc['nm']['textShadow'].count('rgb') >= 2 and fit['sw'] <= fit['cw'] + 1 and fit['sh'] <= fit['ch'] + 1,
           {'box': wc['box'] if wc else None, 'fit': fit, 'text': wc['text'] if wc else None})
        page.screenshot(path=f'{OUT}/live_v5620_wheel.png')
        el = page.query_selector('#gwCenter')
        if el:
            bx = el.bounding_box(); page.screenshot(path=f'{OUT}/live_v5620_wheel_center.png', clip={'x': max(0, bx['x'] - 46), 'y': max(0, bx['y'] - 46), 'width': bx['width'] + 92, 'height': bx['height'] + 92})
        page.evaluate("window.__JIU3D__.debugCloseAll()")
        # 회귀: v5618/v5619 API
        v18 = page.evaluate("window.__JIU3D__.v5618()")
        ck('L05_live_regression_v5618_v5619_api', v18['mini']['nameHasTrait'] is True and len(v18['mini']['slots']) == 4 and page.evaluate("typeof window.__JIU3D__.v5619 === 'function' && typeof window.__JIU3D__.v5619FusionStart === 'function'"), {'slots': len(v18['mini']['slots'])})
        keys_now = page.evaluate("Object.keys(localStorage).sort()")
        ck('L06_live_no_new_localstorage_keys', all(k in ('jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth', 'jiu3d_v5_legacy_handled', 'jiu3d_v5_save_prev', 'jiu3d_agit_v1', 'jiu3d_pickmeup_v1', 'jiu3d_rel_grades_v563', 'jiu3d_living_decisions_v5613', 'jiu3d_story_codex_v5613', 'jiu3d_v5613_living', 'jiu3d_v5613_story_codex', 'jiu3d_dialogue_pack_v1_200', 'jiu3d_knight_skills_v562', 'jiu3d_rel_200_extra_v1') for k in keys_now), keys_now)
        errn = page.evaluate("(window.__errors||[]).length")
        ck('L07_live_zero_page_errors', len(errs) == 0 and errn == 0, {'js': errs[:4], 'win': page.evaluate('(window.__errors||[]).slice(-3)')})
        ck('L08_live_zero_404', len(bad) == 0, bad[:6])
        ctx.close(); b.close()
else:
    ck('L00_live_http_version', False, rep['http'])

passed = sum(1 for v in checks.values() if v['ok']); total = len(checks)
rep['checks'] = checks; rep['summary'] = {'pass': passed, 'total': total}
rep['assets_ok'] = bool(assets_ok and len(asset_files) >= 5)
rep['livepass'] = bool(live_ok and assets_ok and passed == total and total >= 8)
with open(f'{OUT}/live_v5620_report.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livepass'], passed, '/', total, 'elapsed', round(time.time() - t0, 1), 'FAILS', [k for k, v in checks.items() if not v['ok']])
