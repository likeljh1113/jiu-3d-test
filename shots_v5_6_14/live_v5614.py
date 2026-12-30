#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.14 라이브 검증 — HTTP 200 · 배지 3D · v5.6.14 · 2D 대성당 무대(29종 누끼 864×1152 · 10인 접지 · 등급 컬러 발광)
  · 5×2 결과 창/[10회 다시 소환] 1곳 · v5.6.13 스모크 · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_14'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL, 'commit': COMMIT, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()

# 1. HTTP — main/gh-pages 배포 반영 대기
live_ok = False; status = None; html = ''
for i in range(90):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.14' in html and '《JIU ONLINE》 3D · v5.6.14 · 태초의 섬' in html
                and 'assets/cathedral_2d_v5614.js?v=5614' in html and 'CATHEDRAL_2D_V5614' in html
                and 'v5614SetupApi' in html and 'function startSummonStage' in html and 'summonCine.c2d' in html
                and "cathedral_2d_v5614.js?v=5614" in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5614_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# 2. 자산 라이브 일치 (sha == 로컬)
man = json.load(open(f'{ROOT}/assets/fullbody_2d/manifest.json', encoding='utf-8'))
asset_files = {'index.html': 'index.html', 'assets/cathedral_2d_v5614.js?v=5614': 'assets/cathedral_2d_v5614.js',
               'assets/fullbody_2d/manifest.json': 'assets/fullbody_2d/manifest.json'}
for c in man['characters']:
    asset_files[f"assets/fullbody_2d/{c['file']}?v=5614"] = f"assets/fullbody_2d/{c['file']}"
ast = {}; assets_ok = True
for k, lp in asset_files.items():
    try:
        st, bb = get(URL + k)
        same = hashlib.sha256(bb).hexdigest() == hashlib.sha256(open(f'{ROOT}/{lp}', 'rb').read()).hexdigest()
        ast[k] = {'status': st, 'bytes': len(bb), 'same_local': same}
        if st != 200 or not same: assets_ok = False
    except Exception as e:
        ast[k] = {'err': str(e)[:120]}; assets_ok = False
rep['assets_count'] = len(asset_files)
rep['assets_all_same'] = assets_ok
rep['assets_bad'] = [k for k, v in ast.items() if not (v.get('status') == 200 and v.get('same_local'))][:6]
print('assets_ok', assets_ok, 'n', len(asset_files), 'bad', rep['assets_bad'], flush=True)

checks = {}
def ck(name, cond, detail=None):
    checks[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)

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
        page.evaluate("window.__JIU3D__.enterGame('v5614live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        page.wait_for_timeout(900)
        try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        for _ in range(40):
            st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'): page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
            if st.get('playing'): break
            page.wait_for_timeout(150)
        page.wait_for_timeout(700)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
        page.wait_for_timeout(300)

        head = page.evaluate("(()=>{const A=window.__JIU3D__; return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, info:A.v5614?A.v5614.info():null, tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim())};})()")
        rep['head'] = {'title': head['title'], 'badge': head['badge'], 'tabs': head['tabs'], 'cutouts': (head['info'] or {}).get('cutouts'), 'cacheVer': (head['info'] or {}).get('cacheVer')}
        ck('L01_version_badge_v5614_live', 'v5.6.14' in (head['badge'] or '') and 'v5.6.14' in (head['title'] or '') and head['badge'].strip() == '3D · v5.6.14', rep['head'])
        ck('L02_module_c2d_29_keys', head['info'] and head['info']['hasC2D'] and head['info']['cutouts'] == 29 and head['info']['cacheVer'] == '5614', head['info'] and {k: head['info'][k] for k in ('version', 'hasC2D', 'cutouts', 'cacheVer')})

        pl = page.evaluate("window.__JIU3D__.v5614.preloadAll()")
        okn = sum(1 for x in pl if x['ok'] and x['w'] == 864 and x['h'] == 1152)
        rep['preload'] = {'n': len(pl), 'ok': okn}
        ck('L03_cutouts_29_of_29_live_864x1152', len(pl) == 29 and okn == 29 and all('?v=5614' in x['src'] for x in pl), rep['preload'])

        page.evaluate("(()=>{const A=window.__JIU3D__; A.grantTickets(45,'normal'); A.openSheet('summon'); return 1;})()")
        page.wait_for_timeout(500)
        page.evaluate("window.__JIU3D__.debugSummonCineN('hidden', 10)"); page.wait_for_timeout(220)
        page.evaluate("window.__JIU3D__.debugSummonStage()")
        page.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.2;})()", timeout=20000)
        si = page.evaluate("window.__JIU3D__.v5614.stageInfo()")
        page.screenshot(path=f'{OUT}/live_v5614_hidden.png')
        si2 = page.evaluate("window.__JIU3D__.v5614.stageInfo()") or si
        si = si2 or si
        rep['stage'] = {'highest': si['highest'], 'gradeColor': si['gradeColor'], 'runeColor': si['rune']['color'], 'runeOp': si['rune']['opacity'],
                        'runeCenterDelta': [round(si['rune']['cx'] - si['rune']['expCx'], 1), round(si['rune']['cy'] - si['rune']['expCy'], 1)],
                        'rays': si['rays'], 'particles': si['particles'], 'loaded': si['loaded'], 'grounded': si['grounded'], 'shadows': si['shadows'],
                        't': si['t'], 'frames': si['frames'], 'keys': [c['key'] for c in si['chars']], 'natural': si['chars'][0]['natural'], 'src0': si['chars'][0]['src']}
        ck('L04_c2d_stage_hidden_10_loaded_grounded', si['highest'] == 'hidden' and si['gradeColor'] == '#ffd25a' and si['rune']['color'] == 'rgb(255, 210, 90)' and si['loaded'] == 10 and si['grounded'] == 10 and si['shadows'] == 10 and si['particles'] == 78 and all(c['natural'] == [864, 1152] and c['complete'] for c in si['chars']), rep['stage'])
        ck('L05_c2d_rune_centered_mask_v5614', 'summon_rune_circle_mask_white.webp?v=5614' in si['rune']['mask'] and abs(si['rune']['cx'] - si['rune']['expCx']) <= 1.5 and abs(si['rune']['cy'] - si['rune']['expCy']) <= 1.5 and si['rune']['visible'], {k: si['rune'][k] for k in ('visible', 'opacity', 'color', 'cx', 'cy', 'expCx', 'expCy')})
        # 라이브 모션 (transform 변화)
        page.wait_for_timeout(1300)
        si_b = page.evaluate("window.__JIU3D__.v5614.stageInfo()")
        mv = 0
        if si_b:
            mv = sum(1 for a, c in zip(si['chars'], si_b['chars']) if a['anim']['breatheTransform'] != c['anim']['breatheTransform'] or a['anim']['swayTransform'] != c['anim']['swayTransform'])
        rep['motion_live'] = {'moved': mv, 't0': si['t'], 't1': si_b['t'] if si_b else None}
        ck('L06_live_motion_transforms_changed', mv == 10 and si_b and si_b['t'] - si['t'] >= 1.0, rep['motion_live'])

        for _ in range(60):
            page.wait_for_timeout(250)
            if not page.evaluate("!!window.__JIU3D__.v5614.stageInfo()"): break
        try: page.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5613.closeModal&&A.v5613.closeModal();}catch(e){} return 1;})()")
        except Exception: pass
        page.wait_for_timeout(1400)
        res = page.evaluate("""(()=>{const A=window.__JIU3D__; const cards=Array.from(document.querySelectorAll('#pullResult .card.pc'));
          const rows={}; cards.forEach(c=>{const k=Math.round(c.offsetTop/10); (rows[k]=rows[k]||[]).push(1);});
          const btns=Array.from(document.querySelectorAll('button')).filter(b=>b.offsetParent!==null && /10회\\s*다시\\s*소환/.test(b.innerText));
          const imgs=cards.map(c=>{const i=c.querySelector('img.pc-shot'); return i?i.getAttribute('src'):null;});
          return {n:cards.length, rows:Object.keys(rows).length, rowSizes:Object.values(rows).map(a=>a.length).sort(), shotsV5611: imgs.filter(s=>s&&s.indexOf('assets/portraits/')>=0&&s.indexOf('?v=5611')>=0).length,
            again:btns.map(b=>({id:b.id, txt:b.innerText.replace(/\\s+/g,' ').trim()})), pull10Visible: !!document.getElementById('btnPull10') && document.getElementById('btnPull10').offsetParent!==null, sheet:A.state.sheet};})()""")
        rep['result'] = res
        ck('L07_result_5x2_portraits_v5611_single_again', res['n'] == 10 and res['rows'] == 2 and res['rowSizes'] == [5, 5] and res['shotsV5611'] == 10 and len(res['again']) == 1 and res['again'][0]['id'] == 'btnSummonAgain10' and res['pull10Visible'] is False, res)
        page.screenshot(path=f'{OUT}/live_v5614_result.png')
        i13 = page.evaluate("window.__JIU3D__.v5613.info()")
        rep['v5613'] = {k: i13.get(k) for k in ('ready', 'packLines', 'rumorLines', 'maxAggro', 'atkScale')} | {'rel': (i13.get('rel') or {}).get('total'), 'hw': (i13.get('highwayPlan') or {}).get('total')}
        ck('L08_v5613_smoke', i13['ready'] and i13['packLines'] == 200 and rep['v5613']['rel'] == 220 and rep['v5613']['hw'] == 52 and i13['maxAggro'] == 3 and abs(i13['atkScale'] - 0.58) < 1e-9, rep['v5613'])
        ck('L09_tabs_4', head['tabs'] == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'], head['tabs'])
        b.close()
else:
    ck('L00_http_200_v5614_in_html', False, rep['http'])

ck('L10_assets_all_same_local', assets_ok and len(asset_files) == 32, {'n': len(asset_files), 'bad': rep['assets_bad']})
ck('L11_zero_page_errors', len(errs) == 0, errs[:5])
ck('L12_zero_404', len(bad) == 0, bad[:5])

passed = sum(1 for v in checks.values() if v['ok']); total = len(checks)
rep['checks'] = checks
rep['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
rep['livepass'] = bool(live_ok and assets_ok and passed == total)
rep['elapsedSec'] = round(time.time() - t0, 1)
rep['errors'] = errs[:10]; rep['bad_responses'] = bad[:10]
json.dump(rep, open(f'{OUT}/live_v5614_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== LIVEPASS %s — %d/%d PASS — %.0fs ===' % (rep['livepass'], passed, total, time.time() - t0), flush=True)
