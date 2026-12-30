#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.17 라이브 검증 — HTTP 200 · 배지 3D · v5.6.17 · 아지트 15평 무대 · [편성]→아지트 · 결투 차단 · 합성 스포일러 금지 · 스탯 줄 · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_17'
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
        if (status == 200 and '3D · v5.6.17' in html and '《JIU ONLINE》 3D · v5.6.17 · 태초의 섬' in html
                and 'assets/jiu3d_hideout_v5617.js?v=5617' in html and 'id="agitStageImg"' in html and 'synthRelConfirm' in html and 'v5617SetupApi' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5617_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

asset_files = {
    'index.html': 'index.html',
    'assets/jiu3d_hideout_v5617.js?v=5617': 'assets/jiu3d_hideout_v5617.js',
    'assets/hideout/hideout_15p_stage.webp?v=5617': 'assets/hideout/hideout_15p_stage.webp',
    'assets/hideout/hideout_layout_30p_stage.webp?v=5617': 'assets/hideout/hideout_layout_30p_stage.webp',
    'assets/fullbody_2d/fb_seiren_cutout.webp?v=5617': 'assets/fullbody_2d/fb_seiren_cutout.webp',
    'assets/fullbody_2d/fb_karina_cutout.webp?v=5617': 'assets/fullbody_2d/fb_karina_cutout.webp',
    'assets/fullbody_2d/fb_sword_saint_v4_cutout.webp?v=5617': 'assets/fullbody_2d/fb_sword_saint_v4_cutout.webp',
    'assets/cathedral_2d_v5614.js?v=5617': 'assets/cathedral_2d_v5614.js',
}
for g in ['hideout_01_desk_opt.glb', 'hideout_04_dummy_opt.glb', 'hideout_06_bench_opt.glb']:
    asset_files['assets/hideout/' + g + '?v=5617'] = 'assets/hideout/' + g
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
        page.evaluate("window.__JIU3D__.enterGame('v5617live')"); page.wait_for_timeout(500)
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
        page.wait_for_timeout(300)

        info = page.evaluate("window.__JIU3D__.v5617.info()")
        rep['info'] = {k: info.get(k) for k in ('version', 'title', 'badge', 'scripts', 'cutoutVer', 'cutoutUrls', 'miniLv', 'statline')}
        ck('L01_version_badge_title_5617_live', info['version'] == 'v5.6.17' and info['badge'].strip() == '3D · v5.6.17' and 'v5.6.17' in info['title'] and info['scripts'] == ['assets/jiu3d_hideout_v5617.js?v=5617'],
           rep['info'])
        ck('L02_cutout_cache_5617_urls_live', info['cutoutVer'] == '5617' and all(info['cutoutUrls'][k].endswith('?v=5617') for k in ('seiren', 'karina', 'sword_saint_v4')), info['cutoutUrls'])
        stl = info.get('statline') or {}
        ck('L03_mini_statline_transparent_and_lv_only', stl.get('bg') in ('rgba(0, 0, 0, 0)', 'transparent') and stl.get('border', '').startswith('0px') and stl.get('shadow') == 'none' and '0px 1px 3px' in (stl.get('textShadow') or '') and info.get('miniLv') == 'Lv.1', {'statline': stl, 'lv': info.get('miniLv')})

        # 아지트 홈 (실제 버튼 탭)
        page.evaluate("""(()=>{const A=window.__JIU3D__; for (const id of ['bella','kartoon','garent']) A.v5615.grantHero(id); A.debugSetParty([]); return 1;})()"""); page.wait_for_timeout(300)
        page.click('#btnAgit'); page.wait_for_timeout(1500)
        hi = page.evaluate("window.__JIU3D__.v5617.hideout.info()")
        rep['hideout'] = {k: hi.get(k) for k in ('open', 'mode', 'tier', 'stage', 'gymLockHidden', 'wingBadge', 'residentDock', 'hudText')}
        ck('L04_live_agit_btn_opens_15p_stage', hi['open'] and hi['mode'] == 'home' and hi['stage']['dataStage'] == 'hideout_15p' and hi['stage']['nw'] == 1344 and hi['stage']['nh'] == 756 and 'hideout_15p_stage.webp?v=5617' in hi['stage']['dataSrc'], hi['stage'])
        ck('L05_live_tier1_hidden_gym_chip_residents', hi['gymLockHidden'] is True and hi['wingBadge']['hidden'] is True and '2등급(매직) 해금' in hi['hudText'] and hi['residentDock']['count'] >= 4 and hi['residentDock']['count'] <= 6 and hi['residentDock']['count'] == len(set(hi['residentDock']['keys'])), {'hud': hi['hudText'][:150], 'res': hi['residentDock']['count'], 'keys': hi['residentDock']['keys']})
        page.screenshot(path=f'{OUT}/live_v5617_hideout_home.png')
        page.evaluate("window.__JIU3D__.v5617.hideout.setTier(2)"); page.wait_for_timeout(1200)
        h2 = page.evaluate("window.__JIU3D__.v5617.hideout.info()")
        ck('L06_live_tier2_wing_stage', h2['stage']['dataStage'] == 'layout_30p_gym' and h2['stage']['nw'] == 1344 and h2['wingBadge']['hidden'] is False and '체력단련장 개방' in h2['wingBadge']['text'], {'stage': h2['stage']['dataSrc'], 'wing': h2['wingBadge']['text']})
        page.screenshot(path=f'{OUT}/live_v5617_hideout_tier2.png')
        page.evaluate("window.__JIU3D__.v5617.hideout.setTier(1)"); page.wait_for_timeout(500)
        page.click('#agitReturn'); page.wait_for_timeout(500)
        ret = page.evaluate("(()=>{const el=document.getElementById('agitRoom'); return {hidden:el.hidden, open:window.__JIU3D__.v5617.hideout.isOpen(), playing:!!window.__JIU3D__.state.playing};})()")
        ck('L07_live_return_closes_hideout', ret['hidden'] and not ret['open'] and ret['playing'], ret)

        # [편성] → 아지트 직결
        page.click('#btnParty'); page.wait_for_timeout(900)
        pi = page.evaluate("window.__JIU3D__.v5617.hideout.info()")
        ck('L08_live_btnParty_opens_hideout_party_mode', pi['open'] and pi['mode'] == 'party' and pi['partyBar']['hidden'] is False and [b['text'] for b in pi['partyBar']['buttons']] == ['전투력순', '등급순', '상세 목록'], {'mode': pi['mode'], 'bar': pi['partyBar']['text'][:140]})
        page.screenshot(path=f'{OUT}/live_v5617_party_hideout.png')
        page.click('#agitPartyBar [data-agit-party="power"]'); page.wait_for_timeout(600)
        fr = page.evaluate("window.__JIU3D__.v5617.hideout.info().lastPartyResult")
        ck('L09_live_partybar_power_fills_one', fr and fr.get('ok') and fr.get('count') == 1, fr)
        page.click('#agitPartyBar [data-agit-party="detail"]'); page.wait_for_timeout(600)
        ck('L10_live_detail_opens_party_sheet', page.evaluate("window.__JIU3D__.state.sheet") == 'party' and page.evaluate("!window.__JIU3D__.v5617.hideout.isOpen()"), page.evaluate("window.__JIU3D__.state.sheet"))
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(250)

        # 결투 차단 (Lv.5 차이) + 합성 스포일러 금지
        comps = page.evaluate("window.__JIU3D__.v5617.duel.comps()")
        other = [c for c in comps if c['id'] != 'karina'][0]
        page.evaluate("(o)=>window.__JIU3D__.v5617.duel.setCompLv(o.id, 6)", other)
        chk = page.evaluate("(o)=>window.__JIU3D__.v5617.duel.check('friendly', o.id, 'karina')", other)
        ck('L11_live_duel_level5_block_badge', chk.get('ok') is False and chk.get('badge') == '레벨 5 이상 차이 — 도전 불가', chk.get('badge'))
        page.evaluate("window.__JIU3D__.v5617.duel.clear()")
        page.evaluate("window.__JIU3D__.v5617.fusion.start('av', true, 'common', 'uncommon', '라이브검증')"); page.wait_for_timeout(400)
        sp = page.evaluate("window.__JIU3D__.v5617.fusion.spoiler()")
        page.screenshot(path=f'{OUT}/live_v5617_fusion_spoiler.png')
        ck('L12_live_fusion_spoiler_hidden_at_start', sp['active'] is True and sp['spoilerCls'] is True and sp['spoiler']['headText'] == '합성 중…' and sp['spoiler']['subText'] == '', sp['spoiler'])
        page.wait_for_timeout(2400)
        sp2 = page.evaluate("window.__JIU3D__.v5617.fusion.spoiler()")
        ck('L13_live_fusion_revealed_after_climax', sp2['spoilerCls'] is False and '아바타 합성 성공' in (sp2['spoiler']['headText'] or '') and '라이브검증' in (sp2['spoiler']['subText'] or ''), sp2['spoiler'])
        page.evaluate("(()=>{ for(let i=0;i<4;i++){ try{ const el=document.getElementById('fusionCine'); if(el && !el.hidden){ const b=document.getElementById('fusionSkip'); if(b) b.click(); } }catch(e){} } return 1; })()")

        sg = page.evaluate("window.__JIU3D__.v5617.seiren.grip()")
        ck('L14_live_seiren_reverse_grip_active', sg and sg.get('reverseGrip') and sg['reverseGrip'].get('grip') == 'reverse' and sg['reverseGrip']['L']['rotated'] > 100 and sg['reverseGrip']['R']['rotated'] > 100, sg.get('reverseGrip') if sg else None)
        errn = page.evaluate("(window.__errors||[]).length")
        ck('L15_live_zero_page_errors', len(errs) == 0 and errn == 0, {'js': errs[:4], 'win': page.evaluate('(window.__errors||[]).slice(-3)')})
        ck('L16_live_zero_404', len(bad) == 0, bad[:6])
        ctx.close(); b.close()
else:
    ck('L00_live_http_version', False, rep['http'])

passed = sum(1 for v in checks.values() if v['ok']); total = len(checks)
# 자산 8/8 + HTTP + 브라우저 16 체크 기준
rep['checks'] = checks; rep['summary'] = {'pass': passed, 'total': total}
rep['assets_ok'] = bool(assets_ok and len(asset_files) >= 10)
rep['livepass'] = bool(live_ok and assets_ok and passed == total and total >= 16)
with open(f'{OUT}/live_v5617_report.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print('LIVEPASS', rep['livepass'], passed, '/', total, 'elapsed', round(time.time() - t0, 1), 'FAILS', [k for k, v in checks.items() if not v['ok']])
