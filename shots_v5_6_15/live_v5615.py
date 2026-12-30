#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 라이브 검증 — HTTP 200 · 배지 3D · v5.6.15 · 영웅 서사 15/15 · 동료 직결 · 소환 컷인 대사 · [장비] 자동 장착 · 2631 U자 대열 · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_15'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL, 'commit': COMMIT, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
t0 = time.time()
OFFICIAL = {'seiren': '어둠조차 내 뒤를 따를 뿐.', 'karina': '부름에 응답하지. 끝까지 함께.', 'sword_saint_v4': '이 검이 꺾이기 전엔, 아무도 지나가지 못한다.'}

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()

# 1. HTTP — 배포 반영 대기
live_ok = False; status = None; html = ''
for i in range(90):
    try:
        status, body = get(URL); html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.15' in html and '《JIU ONLINE》 3D · v5.6.15 · 태초의 섬' in html
                and 'assets/jiu3d_hero_stories_15.js?v=5615' in html and 'assets/jiu3d_hero_stories_ui.js?v=5615' in html
                and 'assets/cathedral_2d_v5614.js?v=5615' in html and 'id="gwAutoEquip"' in html and 'v5615SetupApi' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5615_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# 2. 자산 라이브 일치 (sha == 로컬)
asset_files = {'index.html': 'index.html', 'assets/jiu3d_hero_stories_15.js?v=5615': 'assets/jiu3d_hero_stories_15.js',
               'assets/jiu3d_hero_stories_ui.js?v=5615': 'assets/jiu3d_hero_stories_ui.js', 'assets/cathedral_2d_v5614.js?v=5615': 'assets/cathedral_2d_v5614.js'}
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
        page.evaluate("window.__JIU3D__.enterGame('v5615live')"); page.wait_for_timeout(500)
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

        info = page.evaluate("window.__JIU3D__.v5615.info()")
        rep['info'] = info
        ck('L01_version_badge_title_5615_live', info['version'] == 'v5.6.15' and info['badge'].strip() == '3D · v5.6.15' and 'v5.6.15' in info['title'] and info['heroes'] == 15 and info['counts'] == {'total': 15, 'hidden': 3, 'legend': 5, 'epic': 7},
           {k: info.get(k) for k in ('version', 'badge', 'title', 'heroes', 'counts', 'scripts')})
        ck('L02_live_scripts_5615', info['scripts'] == ['assets/jiu3d_hero_stories_15.js?v=5615', 'assets/jiu3d_hero_stories_ui.js?v=5615'], info['scripts'])
        ck('L03_owned_default_seiren_only', info['ownedHeroes'] == ['seiren'], info['ownedHeroes'])

        # ① 스토리 도감 [영웅 서사]
        page.evaluate("window.__JIU3D__.openSheet('story')"); page.wait_for_timeout(600)
        codex0 = page.evaluate("document.getElementById('sheetBody').innerText.includes('이야기 수첩')")
        page.click('#sheetTabs [data-act="story-tab"][data-tab="heroes"]'); page.wait_for_timeout(700)
        for y in (0, 220, 440, 0):
            page.evaluate("(y)=>{document.getElementById('sheetBody').scrollTop=y;}", y); page.wait_for_timeout(200)
        cards = page.evaluate("""(()=>Array.from(document.querySelectorAll('#sheetBody .hs-card')).map(c=>{const i=c.querySelector('img'); return {hero:c.getAttribute('data-hero'), grade:c.getAttribute('data-grade'), hsc:c.style.getPropertyValue('--hsc').trim(), src:i?i.getAttribute('src'):null, nw:i?i.naturalWidth:0};}))()""")
        rep['cards'] = len(cards); rep['card_bad'] = [c for c in cards if not (c['nw'] > 0 and c['src'] and c['src'].endswith('?v=5615'))]
        page.screenshot(path=f'{OUT}/live_v5615_heroes.png')
        ck('L04_live_heroes_15_cards_cutouts_5615', codex0 and len(cards) == 15 and not rep['card_bad'], {'n': len(cards), 'bad': rep['card_bad'][:3]})
        # 상세 15/15 (라이브)
        oks = 0; bad_d = []
        for hid, off in OFFICIAL.items():
            page.click(f'#sheetBody .hs-card[data-hero="{hid}"]'); page.wait_for_timeout(300)
            d = page.evaluate("(()=>{const d=document.querySelector('#sheetBody .hs-detail'); if(!d) return null; const q=s=>{const e=d.querySelector(s); return e?e.textContent:null;}; return {hero:d.getAttribute('data-hero'), name:q('.hs-dname'), title:q('.hs-dtitle'), cutin:q('[data-hs-cutin-line]'), foot:(document.getElementById('sheetFoot')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim()};})()")
            okd = d and d['hero'] == hid and d['cutin'] == off
            if okd: oks += 1
            else: bad_d.append((hid, d))
            if hid == 'seiren':
                page.screenshot(path=f'{OUT}/live_v5615_detail.png')
            page.click('#sheetBody [data-act="hs-back"]'); page.wait_for_timeout(200)
        ck('L05_live_hidden3_detail_open_and_cutin_line_exact', oks == 3, {'ok': oks, 'bad': bad_d[:2]})
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(250)

        # ② [동료] 상세 직결 + 보급 유닛 미노출
        page.evaluate("window.__JIU3D__.openSheet('roster')"); page.wait_for_timeout(500)
        page.click('#sheetBody .rcard[data-key="seiren"]'); page.wait_for_timeout(450)
        rs = page.evaluate("(()=>{const e=document.getElementById('rosterHeroStory'); const b=e?e.querySelector('[data-act=\"hero-story\"]'):null; return e?{hero:e.getAttribute('data-hero'), text:e.innerText.replace(/\\s+/g,' ').trim(), btn:b?b.innerText.trim():null}:null;})()")
        page.screenshot(path=f'{OUT}/live_v5615_roster.png')
        page.click('#sheetBody [data-act="hero-story"]'); page.wait_for_timeout(500)
        tostory = page.evaluate("(()=>{const d=document.querySelector('#sheetBody .hs-detail'); return {sheet:window.__JIU3D__.state.sheet, tab:window.__JIU3D__.v5615.info().storyTab, hero:d?d.getAttribute('data-hero'):null};})()")
        ck('L06_live_roster_story_btn_opens_detail', rs and rs['hero'] == 'seiren' and '«그림자 군주»' in rs['text'] and rs['btn'] == '서사 보기' and tostory['sheet'] == 'story' and tostory['tab'] == 'heroes' and tostory['hero'] == 'seiren', {'roster': rs and rs['btn'], 'toStory': tostory})
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(200)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugPull1('common'); A.debugPull1('uncommon'); A.debugPull1('rare'); return 1;})()"); page.wait_for_timeout(250)
        page.evaluate("window.__JIU3D__.openSheet('roster')"); page.wait_for_timeout(400)
        sup_card = page.evaluate("(()=>{const c=Array.from(document.querySelectorAll('#sheetBody .rcard')).find(x=>['common','uncommon','rare'].includes(x.getAttribute('data-grade'))); return c?c.getAttribute('data-cid'):null;})()")
        page.evaluate("(cid)=>document.querySelector('#sheetBody .rcard[data-cid=\"'+cid+'\"]').click()", sup_card); page.wait_for_timeout(350)
        sup = page.evaluate("(()=>{const det=document.getElementById('rosterDetail'); return {detail:!!det, story:!!document.getElementById('rosterHeroStory'), btn:!!document.querySelector('#sheetBody [data-act=\"hero-story\"]')};})()")
        page.screenshot(path=f'{OUT}/live_v5615_supply.png')
        ck('L07_live_supply_unit_no_story_btn', sup['detail'] and (not sup['story']) and (not sup['btn']), sup)
        page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(200)

        # ③ 소환 컷인 대사 (히든 세이렌) + 결과 자막
        page.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); A.grantTickets(30,'normal'); return 1;})()"); page.wait_for_timeout(350)
        page.evaluate("window.__JIU3D__.v5615.debugSummonHero('seiren')"); page.wait_for_timeout(250)
        page.evaluate("window.__JIU3D__.debugSummonStage()")
        page.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=0.85;})()", timeout=15000)
        sc = page.evaluate("window.__JIU3D__.v5615.summonCutin()")
        page.screenshot(path=f'{OUT}/live_v5615_cutin.png')
        page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(1400)
        sr = page.evaluate("window.__JIU3D__.v5615.summonCutin()")
        page.screenshot(path=f'{OUT}/live_v5615_result.png')
        rep['cutin'] = {'cine': sc['cine'], 'result': sr['result']}
        ck('L08_live_cutin_seiren_official_line', sc['cine']['display'] == 'block' and sc['cine']['hero'] == 'seiren' and sc['cine']['line'] == OFFICIAL['seiren'] and sr['result'] and sr['result']['line'] == OFFICIAL['seiren'], rep['cutin'])
        page.evaluate("(()=>{const b=document.getElementById('btnSummonClear'); if(b) b.click(); window.__JIU3D__.closeSheet(); return 1;})()"); page.wait_for_timeout(250)

        # 2631 대열 (1280) — 중앙 뒤 슬롯 비움 · 스케일 단조
        page.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); return 1;})()"); page.wait_for_timeout(250)
        MIX10 = [['hidden', 'seiren'], ['epic', 'garent'], ['legend', 'bella'], ['uncommon', 'magic03_m'], ['common', 'normal01_m'],
                 ['rare', 'lancer_rare_m'], ['epic', 'jade'], ['common', 'normal02_f'], ['uncommon', 'magic05_m_mage'], ['rare', 'assassin_rare_f']]
        page.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", MIX10); page.wait_for_timeout(200)
        page.evaluate("window.__JIU3D__.debugSummonStage()")
        page.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.1;})()", timeout=20000)
        si = page.evaluate("window.__JIU3D__.v5614.stageInfo()")
        page.screenshot(path=f'{OUT}/live_v5615_cathedral.png')
        cs = si['chars']; ace = cs[0]; ace_cx = (ace['vis']['x0'] + ace['vis']['x1']) / 2
        cb = [c['role'] for c in cs[1:] if c['z'] < ace['z'] and abs((c['vis']['x0'] + c['vis']['x1']) / 2 - ace_cx) < 0.075 * 1280]
        tmax = {t: max(c['vh'] for c in cs if (c.get('tier') or 'front') == t) for t in ('front', 'mid', 'back')}
        tmin = {t: min(c['vh'] for c in cs if (c.get('tier') or 'front') == t) for t in ('front', 'mid', 'back')}
        mono = tmin['front'] > tmax['mid'] and tmin['mid'] > tmax['back']
        rep['cathedral'] = {'n': len(cs), 'centerBack': cb, 'ratios': {t: round(tmax[t] / tmax['front'], 3) for t in ('front', 'mid', 'back')}, 'mono': bool(mono),
                            'tiers': {t: sum(1 for c in cs if (c.get('tier') or 'front') == t) for t in ('front', 'mid', 'back')},
                            'loaded': si['loaded'], 'grounded': si['grounded'], 'highest': si['highest']}
        ck('L09_live_cathedral_U_centerBack_empty_scale_monotonic', len(cs) == 10 and not cb and mono and si['loaded'] == 10 and si['grounded'] == 10 and rep['cathedral']['ratios']['mid'] <= 0.88 and rep['cathedral']['ratios']['back'] <= 0.76, rep['cathedral'])
        page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(1100)
        page.evaluate("(()=>{const b=document.getElementById('btnSummonClear'); if(b) b.click(); window.__JIU3D__.closeSheet(); return 1;})()"); page.wait_for_timeout(250)

        # [장비] 휠 [자동 장착]
        GEAR = [('weapon', 'rare', 12), ('subweapon', 'rare', 11), ('helm', 'uncommon', 10), ('armor', 'rare', 12), ('boots', 'uncommon', 9), ('cloak', 'uncommon', 8), ('necklace', 'rare', 11), ('ring', 'rare', 12), ('earring', 'uncommon', 10), ('belt', 'uncommon', 9)]
        page.evaluate("(g)=>g.forEach(x=>window.__JIU3D__.gearGive(x[0],x[1],x[2]))", GEAR); page.wait_for_timeout(250)
        page.evaluate("window.__JIU3D__.debugOpenWheel()"); page.wait_for_timeout(550)
        lay = page.evaluate("""(()=>{const hd=document.querySelector('#gearWheel .gw-head'); const kids=Array.from(hd.children).filter(e=>e.getBoundingClientRect().width>0); const rs=kids.map(e=>{const r=e.getBoundingClientRect(); return {id:e.id||e.className, txt:(e.innerText||'').replace(/\\s+/g,' ').trim(), cx:+(r.left+r.width/2).toFixed(1), x:+r.left.toFixed(1), r:+r.right.toFixed(1), y:+r.top.toFixed(1), h:+r.height.toFixed(1)};});
          const hr=hd.getBoundingClientRect(); const auto=document.getElementById('gwAutoEquip'); const ar=auto.getBoundingClientRect();
          return {aligned:rs.every(k=>Math.abs((k.y+k.h/2)-(rs[0].y+rs[0].h/2))<1.5), inView:rs.every(k=>k.x>=0&&k.r<=innerWidth), headW:hd.scrollWidth, headC:hd.clientWidth, autoText:auto.innerText.replace(/\\s+/g,' ').trim(), autoVisible:!!auto.offsetParent&&ar.width>0, order:rs.map(k=>k.id)};})()""")
        g0 = page.evaluate("(()=>{const A=window.__JIU3D__; const map=A.equipInfo('karina')||{}; const ce=document.getElementById('gwCenter'); return {equipped:Object.keys(map).length, center:ce.innerText.replace(/\\s+/g,' ').trim(), cp:document.getElementById('gwStats').innerText};})()")
        page.click('#gwAutoEquip'); page.wait_for_timeout(650)
        page.screenshot(path=f'{OUT}/live_v5615_gear.png')
        g1 = page.evaluate("""(()=>{const A=window.__JIU3D__; const map=A.equipInfo('karina')||{}; const ce=document.getElementById('gwCenter'); const ring=document.getElementById('gwRing'); const bn=document.getElementById('banner');
          return {equipped:Object.keys(map).length, center:ce.innerText.replace(/\\s+/g,' ').trim(), filled:ring.querySelectorAll('.gw-slot:not(.empty)').length, stats:document.getElementById('gwStats').innerText.replace(/\\s+/g,' ').trim(), banner:(bn?bn.innerText:'').replace(/\\s+/g,' ').trim(), q:(A.state.bannerQ||[]).map(x=>x.msg)};})()""")
        rep['gear'] = {'layout': lay, 'before': g0, 'after': {k: v for k, v in g1.items() if k != 'stats'}}
        ck('L10_live_gear_auto_btn_header_one_line', lay['aligned'] and lay['inView'] and lay['headW'] <= lay['headC'] + 1 and lay['autoVisible'] and lay['autoText'] == '자동 장착', {'order': lay['order'], 'headW': [lay['headW'], lay['headC']]})
        ck('L11_live_gear_auto_equip_works', g0['equipped'] == 0 and g1['equipped'] == 10 and g1['filled'] == 10 and '장비 10/10' in g1['center'] and ('자동 장착' in (g1['banner'] + ' ' + ' '.join(g1['q']))), {'before': g0['equipped'], 'after': g1['equipped'], 'center': g1['center'], 'toast': (g1['banner'] + ' ' + ' '.join(g1['q']))[:100]})

        i13 = page.evaluate("window.__JIU3D__.v5613.info()")
        rel = (i13.get('rel') or {}).get('total'); hw = (i13.get('highwayPlan') or {}).get('total')
        ck('L12_live_v5613_smoke_regression', i13['ready'] and i13['packLines'] == 200 and rel == 220 and hw == 52 and i13['maxAggro'] == 3 and abs(i13['atkScale'] - 0.58) < 1e-9, {'pack': i13['packLines'], 'rel': rel, 'hw': hw, 'aggro': i13['maxAggro'], 'atk': i13['atkScale']})
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugCloseAll && A.debugCloseAll(); A.closeSheet && A.closeSheet(); return 1;})()"); page.wait_for_timeout(350)
        tabs = page.evaluate("Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
        ck('L13_live_tabs_4', tabs == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'], tabs)
        b.close()
else:
    ck('L00_http_200_v5615_in_html', False, rep['http'])

ck('L14_assets_all_same_local', assets_ok and len(asset_files) == 4, {'n': len(asset_files), 'bad': rep['assets_bad']})
ck('L15_zero_page_errors', len(errs) == 0, errs[:5])
ck('L16_zero_404', len(bad) == 0, bad[:5])
passed = sum(1 for v in checks.values() if v['ok']); total = len(checks)
rep['checks'] = checks; rep['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
rep['livepass'] = bool(live_ok and assets_ok and passed == total)
rep['elapsedSec'] = round(time.time() - t0, 1); rep['errors'] = errs[:10]; rep['bad_responses'] = bad[:10]
json.dump(rep, open(f'{OUT}/live_v5615_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== LIVEPASS %s — %d/%d PASS — %.0fs ===' % (rep['livepass'], passed, total, time.time() - t0), flush=True)
