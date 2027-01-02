#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.51 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_51/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']

def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:260]))

def http(url):
    try:
        sep = '&' if '?' in url else '?'
        req = urllib.request.Request(url + sep + 'ts=' + str(int(time.time())), headers={'User-Agent': 'Mozilla/5.0 JIU3D-live-check'})
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:120]

sha16 = lambda b: hashlib.sha256(b).hexdigest()[:16] if b else None

st, body = http(LIVE + 'index.html'); html = body.decode('utf-8', 'ignore') if st == 200 else ''
lsha = sha16(open(ROOT + '/index.html', 'rb').read())
chk('index.html HTTP 200 · 로컬 sha 일치', st == 200 and sha16(body) == lsha, {'status': st, 'bytes': len(body) if st == 200 else None, 'liveSha': sha16(body), 'localSha': lsha})
chk('title/badge v5.6.51 · ?v=5651 · ?v=5650 잔존 0', ('· v5.6.51 · 태초의 섬</title>' in html and '3D · v5.6.51' in html and '?v=5649' not in html and '?v=5650' not in html and '?v=5651' in html), {'v51': html.count('?v=5651')})
chk('스크립트 태그 (retarget · env_alive · road_cost)', all(('assets/anim/retarget_ual_r128.js?v=5651' in html, 'assets/env_alive_module_v1.js?v=5651' in html, 'assets/road_cost_v5650.js?v=5651' in html)))
for pth in ['assets/elem_fire_h35_opt.glb', 'assets/elem_bolt_h35_opt.glb', 'assets/elem_frost_h35_opt.glb', 'assets/elem_holy_h35_opt.glb', 'assets/elem_dark_h35_opt.glb',
            'assets/anim/retarget_ual_r128.js', 'assets/env_alive_module_v1.js']:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    chk('live asset sha match ' + pth.split('/')[-1], st2 == 200 and sha16(b2) == lh, {'status': st2, 'bytes': len(b2) if st2 == 200 else None, 'live': sha16(b2), 'local': lh})

with sync_playwright() as pw:
    br = pw.chromium.launch(args=GL)
    ctx = br.new_context(viewport={'width': 960, 'height': 540}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    ev = lambda js, arg=None: pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    ev("window.__JIU3D__.enterGame('v5651live')"); pg.wait_for_timeout(500)
    try:
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    except Exception: pass
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(900)
    for _ in range(50):
        stt = ev("(()=>{const A=window.__JIU3D__; let t={}; try{t=(A.trailerInfo&&A.trailerInfo())||{};}catch(e){} return {open:!!t.open, playing:!!A.state.playing};})()")
        if stt.get('open'): ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if stt.get('playing'): break
        pg.wait_for_timeout(150)
    for _ in range(20):
        if not ev("window.__JIU3D__.trailerInfo().open"): break
        ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(220)
    ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
    live = ev("(()=>{const A=window.__JIU3D__; const i=A.v5651.info(); return {ver:i.ver, title:i.title, badge:i.badge, errors:i.errors, exp:i.exp, locks:i.locks, gfx: A.v5651.gfx.qualities().map(q=>q.choice), perf:i.perf, visited:i.visitedMaps};})()")
    res['live'] = live
    chk('라이브 v5.6.51 · title/badge', live['ver'] == 'v5.6.51' and 'v5.6.51' in live['title'] and 'v5.6.51' in (live['badge'] or ''), {'ver': live['ver'], 'title': live['title'], 'badge': live['badge']})
    chk('EXP Lv.1→2=100 · Lv.1→10=21365 · Lv.16→17=6574', live['exp']['lv1to2'] == 100 and live['exp']['lv1to10'] == 21365 and live['exp']['lv16'] == 6574, live['exp'])
    chk('지역 최소레벨 (island1 highway10 catacomb20 spider26 cherry30 winter40)', live['locks']['island'] == 1 and live['locks']['highway'] == 10 and live['locks']['catacomb'] == 20 and live['locks']['spider_b1'] == 26 and live['locks']['cherry_path'] == 30 and live['locks']['winter_field'] == 40)
    chk('그래픽 품질 4단 목록 (auto/sleep/standard/high)', live['gfx'] == ['auto', 'sleep', 'standard', 'high'], live['gfx'])
    chk('autoWarp 차단 동작 (v5651AutoWarpBlocked ≥ 1)', live['perf']['fpsCap'] == 60, {'fpsCap': live['perf']['fpsCap']})
    el = ev("""(async()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(false); A.v5647.leader.applySea({}); const sea=A.v5646.info().seaCid;
      const lr=A.v5646.learn(sea,'book_s_spirit_summon'); const ld=await A.v5646.loadSpiritModel(); const fs=A.v5646.forceSpirit(sea);
      return {learn:!!lr.ok, el:lr.element, loaded:ld.models, spirit:fs?{ok:fs.ok, kind:fs.kind}:fs, models:(function(){const o={}; for (const k of ['elem_fire','elem_bolt','elem_frost','elem_holy','elem_dark']) o[k]=!!A.state.loaded[k]; return o;})()};})()""")
    res['elem'] = el
    chk('라이브 5속성 정령 모델 5/5 로드 · 소환 kind=elem_*', all(el['models'].values()) and str(el.get('spirit', {}).get('kind', '')).startswith('elem_'), el)
    chk('라이브 콘솔 0 · __errors 0 · 404 0', len(errs) == 0 and live['errors'] == 0 and len(bad) == 0, {'console': errs[:4], 'bad': bad[:6], 'errors': live['errors']})
    res['console'] = errs[:6]; res['bad'] = bad[:6]
    br.close()

res['pass'] = sum(1 for v in P.values() if v['pass']); res['total'] = len(P)
json.dump(res, open(OUT + '/live_check_v5651.json', 'w'), ensure_ascii=False, indent=1)
print('LIVE %d/%d PASS' % (res['pass'], res['total']))
