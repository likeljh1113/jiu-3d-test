#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6.3 검증 B (900×432 초슬림 가로) — 지휘 모달 · 관계망 200 도감 · 합성 모달/제단 v2 3D · 고딕 대도서관 v2 2D · 전몰 MP4"""
import functools, http.server, threading, os, json, time
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'; OUT = f'{ROOT}/shots_v5_6_3'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8757), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
rep = {'checks': {}, 'info': {}, 'raw': RAW}; errs = []; missing = []; t0 = time.time()
def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:360]) if detail is not None else ''), flush=True)
def V(expr): return page.evaluate("(function(){ const A=window.__JIU3D__; const v=A.v563(); return (" + expr + "); })()")
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 900, 'height': 432}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.on('response', lambda r: missing.append(str(r.status) + ' ' + r.url.split('/')[-1]) if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    shot = lambda n: page.screenshot(path=f'{RAW}/{n}.png')
    page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.enterGame('v563narrow')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn && A.debugNoSpawn(true);})()")
    page.wait_for_timeout(300)
    v0 = V("v")
    chk('narrow_boot_900x432_err0', v0['vw'] == 900 and v0['vh'] == 432 and v0['errN'] == 0 and v0['emojiBody'] == 0 and 'v5.6.3' in (v0['badge'] or ''), {'vw': v0['vw'], 'vh': v0['vh'], 'errN': v0['errN'], 'badge': v0['badge']})
    shot('50_narrow_home')

    # 지휘 모달 900×432
    page.evaluate("window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(450)
    cc = page.evaluate("""(()=>{ const m=document.getElementById('ccModal'); const body=document.getElementById('ccBody'); const sh=m.querySelector('.cc-sheet'); const r=sh.getBoundingClientRect(); const b=body.querySelector('[data-cc=\"delegate-trait\"]'); const br=b?b.getBoundingClientRect():null;
        return { open: !m.hidden, w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y), overflowX: body.scrollWidth - body.clientWidth, delegate: !!b, delegateVisible: br ? (br.x >= 0 && br.right <= 900 && br.width > 30) : false, delegateText: b ? b.textContent : '' }; })()""")
    shot('51_narrow_command_modal')
    chk('narrow_command_modal_fits_delegate_visible', cc['open'] is True and cc['x'] >= 0 and cc['w'] <= 900 and cc['h'] <= 432 and cc['overflowX'] <= 2 and cc['delegate'] is True and cc['delegateVisible'] is True and '성향대로' in cc['delegateText'], cc)
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(200)

    # 스토리 시트 — 관계망 200종 도감 900×432
    page.evaluate("window.__JIU3D__.openSheet('story')")
    page.wait_for_timeout(500)
    page.evaluate("document.querySelector('#sheetBody').scrollTop = 99999")
    page.wait_for_timeout(350)
    st = page.evaluate("""(()=>{ const b=document.getElementById('sheetBody'); const sh=document.querySelector('#sheetModal .sheet').getBoundingClientRect(); const items=Array.from(b.querySelectorAll('.pm-relitem'));
        const grid=b.querySelector('.pm-relgrid'); const gr=grid?grid.getBoundingClientRect():null;
        return { items: items.length, masked: items.filter(x=>x.classList.contains('masked')).length, cols: grid?getComputedStyle(grid).gridTemplateColumns.split(' ').length:0, sheetW: Math.round(sh.width), sheetH: Math.round(sh.height), sheetX: Math.round(sh.x), overflowX: b.scrollWidth - b.clientWidth, docOverflow: document.documentElement.scrollWidth - innerWidth, prog: !!b.querySelector('.pm-relprog'), foot: document.getElementById('sheetFoot').textContent.includes('관계망 200종') }; })()""")
    shot('52_narrow_story_rel200')
    chk('narrow_story_rel200_fits', st['items'] == 200 and st['masked'] == 98 and st['overflowX'] <= 2 and st['docOverflow'] <= 0 and st['sheetX'] >= 0 and st['sheetW'] <= 900 and st['sheetH'] <= 432 and st['prog'] is True and st['foot'] is True, st)
    page.evaluate("window.__JIU3D__.closeSheet()")
    page.wait_for_timeout(200)

    # 합성 모달 900×432 + 배경/탭/글래스
    page.evaluate("window.__JIU3D__.openSheet('synth')")
    page.wait_for_timeout(450)
    page.evaluate("window.__JIU3D__.debugGiveSynthAvatars('common', 4)")
    page.wait_for_timeout(200)
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-fill-av\"]').click()")
    page.wait_for_timeout(250)
    ui = page.evaluate("""(()=>{ const sh=document.querySelector('#sheetModal .sheet'); const r=sh.getBoundingClientRect(); const b=document.getElementById('sheetBody'); const tab=document.querySelector('#sheetTabs .v56-tab.on');
        return { w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y), overflowX: b.scrollWidth - b.clientWidth, docOverflow: document.documentElement.scrollWidth - innerWidth, tabColor: tab?getComputedStyle(tab).color:null, before: getComputedStyle(sh,'::before').backgroundImage.slice(-40), dataTab: sh.getAttribute('data-tab') }; })()""")
    shot('53_narrow_synth_modal_avatar')
    chk('narrow_synth_modal_fits_bg_tabs', ui['x'] >= 0 and ui['w'] <= 900 and ui['h'] <= 432 and ui['overflowX'] <= 2 and ui['docOverflow'] <= 0 and 'fusion_altar_bg' in ui['before'] and ui['dataTab'] == 'avatar' and ui['tabColor'] == 'rgb(18, 16, 10)', ui)

    # 아바타 합성 성공 — 900×432 제단 v2 3D 스테이지
    page.evaluate("window.__origRandom = Math.random; Math.random = () => 0.01")
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-do-av\"]').click()")
    page.wait_for_timeout(400)
    n1 = V("v.fusion")
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(1300)
    n2 = V("v.fusion")
    shot('54_narrow_fusion_altar_hero')
    chk('narrow_fusion_av_stage_3d', n1['active'] is True and n1['videoName'] == 'jiu_fusion_4s.mp4' and n2['phase'] == 'stage' and 'stage3d' in n2['cls'] and n2['rune'] and n2['rune']['fill'] >= 0.99 and n2['actorKey'] is not None and n2['actorPos'] is not None and n2['daisPos'] is not None, {'n1': {k: n1.get(k) for k in ['active', 'videoName', 'color']}, 'n2': {k: n2.get(k) for k in ['phase', 'cls', 'rune', 'actorKey', 'actorPos', 'daisPos']}})
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(400)
    n3 = V("v.fusion")
    chk('narrow_fusion_av_ended', n3['active'] is False and n3['overlayHidden'] is True, {k: n3.get(k) for k in ['active', 'overlayHidden']})
    page.evaluate("Math.random = window.__origRandom")
    page.wait_for_timeout(200)

    # 스킬북 합성 성공 — 900×432 고딕 대도서관 v2 2D 스테이지
    page.evaluate("window.__JIU3D__.openSheet('synth')")
    page.wait_for_timeout(250)
    page.evaluate("document.querySelector('#sheetTabs [data-act=\"synth-tab\"][data-tab=\"book\"]').click()")
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugGiveBooks(null, 4)")
    page.wait_for_timeout(200)
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-fill-bk\"]').click()")
    page.wait_for_timeout(200)
    page.evaluate("window.__origRandom2 = Math.random; Math.random = () => 0.01")
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-do-bk\"]').click()")
    page.wait_for_timeout(400)
    nb1 = V("v.fusion")
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(450)
    nb2 = V("v.fusion")
    shot('55_narrow_fusion_book_library_gust')
    nb3 = nb2
    for _ in range(30):
        nb3 = V("v.fusion")
        if nb3.get('book') and nb3['book']['flash'] > 0.05 and nb3['book']['pagesAlive'] > 0: break
        page.wait_for_timeout(45)
    shot('56_narrow_fusion_book_pages45_flash')
    chk('narrow_fusion_book_stage_2d', nb1['active'] is True and nb1['kind'] == 'book' and nb1['videoName'] == 'jiu_book_fusion_3s.mp4' and nb2['phase'] == 'stage' and 'stage2d' in nb2['cls'] and nb3['book']['pagesAlive'] > 0 and nb3['book']['flash'] > 0.05 and nb3['book']['runeColor'] == '#5fe08a' and nb3['book']['canvas']['w'] >= 900, {'nb1': {k: nb1.get(k) for k in ['active', 'kind', 'videoName', 'color']}, 'nb2': nb2.get('book'), 'nb3': nb3.get('book')})
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(400)
    page.evaluate("Math.random = window.__origRandom2")
    page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugCloseAll();")
    page.wait_for_timeout(250)

    # 전몰 사망 MP4 900×432
    d1 = page.evaluate("window.__JIU3D__.debugDeathCine('전몰 검증')")
    page.wait_for_timeout(600)
    shot('57_narrow_death_cine')
    ds = page.evaluate("(()=>{ const v=document.getElementById('deathVideo'); return { hidden: document.getElementById('deathCine').hidden, src: v.currentSrc.split('/').pop() }; })()")
    chk('narrow_death_cine', d1 is True and ds['hidden'] is False and ds['src'] == 'jiu_death_3s.mp4', ds)
    page.evaluate("window.__JIU3D__.debugDeathCineEnd()")
    page.wait_for_timeout(300)

    vf = V("v")
    real = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e and 'GL Driver' not in e and 'context' not in e.lower()]
    chk('narrow_final_err0_emoji0_keys', len(real) == 0 and vf['errN'] == 0 and vf['emojiBody'] == 0 and set(vf['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), {'errN': vf['errN'], 'errs': vf['errs'], 'real': real[:5], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys'], 'missing': sorted(set(missing))})
    rep['info']['final'] = {k: vf.get(k) for k in ['version', 'badge', 'errN', 'emojiBody', 'saveKeys']}
    rep['info']['missing_404'] = sorted(set(missing))
    rep['elapsed'] = round(time.time() - t0, 1)
    b.close()
json.dump(rep, open(f'{OUT}/v5_6_3_verify_b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
passed = sum(1 for v in rep['checks'].values() if v); total = len(rep['checks'])
print(f'TOTAL {total} · PASS {passed} · FAIL {total - passed}')
