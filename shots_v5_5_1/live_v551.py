#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.1 라이브 검증 — HTTP 200 · 배지 3D · v5.5.1 · 신규 자산 200 · error_count 0 · emoji 0 · 2인 편성/파티원 미니 상태창 실주행."""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_5_1'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL}
t0 = time.time()


def get(u):
    req = urllib.request.Request(u + '?v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.read()


live_ok = False; status = None; has_badge = False; assets_ok = False
for i in range(60):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_badge = ('3D · v5.5.1' in html and '《JIU ONLINE》 3D · v5.5.1 · 태초의 섬' in html)
        try:
            a1, b1 = get(URL + 'assets/portraits/seiren.webp'); a2, b2 = get(URL + 'assets/portraits/karina.webp')
            a3, b3 = get(URL + 'assets/icons/lol_atlas.webp'); a4, b4 = get(URL + 'assets/icons/jiu_icons.webp')
            assets_ok = (a1 == 200 and len(b1) > 5000 and a2 == 200 and len(b2) > 5000 and a3 == 200 and len(b3) > 5000 and a4 == 200 and len(b4) > 5000)
        except Exception:
            assets_ok = False
        if status == 200 and has_badge and assets_ok:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:120]
    time.sleep(4)
rep['http'] = {'status': status, 'badgeInHtml': has_badge, 'assets200': assets_ok, 'ok': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'])

if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 432, 'height': 900}, device_scale_factor=1, is_mobile=True, has_touch=True,
                            user_agent='Mozilla/5.0 (Linux; Android 15; SM-F968N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.goto(URL + 'index.html?v=' + str(int(time.time())), wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v551live')")
        page.wait_for_timeout(400)
        if page.evaluate("document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=30000)
        page.wait_for_timeout(1400)
        page.evaluate("window.__JIU3D__.cmdClose()")
        page.wait_for_timeout(300)
        ids = page.evaluate("window.__JIU3D__.pickTestAddCompanions(2)")
        page.evaluate("(ids) => window.__JIU3D__.debugSetParty(ids)", ids)
        page.wait_for_timeout(900)
        live = page.evaluate("""() => { const A = window.__JIU3D__, v = A.v551(); return {
            version: v.version, badge: v.badge, title: v.title, errN: v.errN, loopErrN: v.loopErrN,
            party: { max: v.party.max, maxParty: v.party.maxParty, len: v.party.partyLen, hud: v.party.hud, dock: v.party.dock, units: v.party.units },
            mini: { hidden: v.mini.hidden, trait: v.mini.trait, face: v.mini.face, undef: v.mini.hasUndefined, skills: v.mini.skills.length, consumables: v.mini.consumables.length, statIcons: v.mini.statIcons, statClip: v.mini.statClip },
            miniComp: { hidden: v.miniComp.hidden, trait: v.miniComp.trait, face: v.miniComp.face, undef: v.miniComp.hasUndefined, x: v.miniComp.rect.x, y: v.miniComp.rect.y },
            miniUndefined: v.miniUndefined, traitAllBad: v.traitAll.bad,
            buffs: v.mini.buffs.map(b => b.shape), xray: v.xray, hint: v.hint, ai: v.ai.map(a => ({ n: a.name, p: a.persona, m: a.mode })) }; }""")
        rep['live'] = live
        page.screenshot(path=f'{OUT}/live_v551_island.png')
        fin = page.evaluate("(() => { const A = window.__JIU3D__, v = A.v551(); const m = (document.body.innerText || '').match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu); return { errN: v.errN, loopErrN: v.loopErrN, windowErrors: (window.__errors || []).slice(0, 8), emoji: m ? m.length : 0 }; })()")
        fin['pageErrN'] = len(errs); fin['pageErrs'] = errs[:6]
        rep['final'] = fin
        b.close()

rep['error_count'] = rep.get('final', {}).get('errN', -1)
lv = rep.get('live', {})
rep['livePass'] = bool(live_ok and rep.get('final', {}).get('errN') == 0 and rep.get('final', {}).get('loopErrN') == 0 and rep.get('final', {}).get('pageErrN') == 0
                       and lv.get('badge') == '3D · v5.5.1' and rep.get('final', {}).get('emoji') == 0
                       and lv.get('party', {}).get('max') == 1 and lv.get('party', {}).get('units') == 2
                       and not lv.get('miniComp', {}).get('hidden') and lv.get('miniComp', {}).get('face', {}).get('nw', 0) >= 256
                       and lv.get('miniUndefined') == 0 and lv.get('traitAllBad') == 0 and not lv.get('hint', {}).get('exists'))
rep['totalSec'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/v551_live_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'livePass': rep['livePass'], 'http': rep['http'], 'final': rep.get('final'),
                  'badge': lv.get('badge'), 'party': lv.get('party'), 'trait': [lv.get('mini', {}).get('trait'), lv.get('miniComp', {}).get('trait')],
                  'face': [lv.get('mini', {}).get('face'), lv.get('miniComp', {}).get('face')], 'buffs': lv.get('buffs'), 'xray': lv.get('xray')}, ensure_ascii=False, indent=1))
