#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.50 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_50/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']

def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))

def http(url):
    try:
        sep = '&' if '?' in url else '?'
        req = urllib.request.Request(url + sep + 'ts=' + str(int(time.time())), headers={'User-Agent': 'Mozilla/5.0 JIU3D-live-check'})
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:120]

def sha16(b): return hashlib.sha256(b).hexdigest()[:16] if b else None

st, body = http(LIVE + 'index.html'); html = body.decode('utf-8', 'ignore') if st == 200 else ''
lsha = sha16(open(ROOT + '/index.html', 'rb').read())
chk('index.html HTTP 200 · 로컬 sha 일치', st == 200 and sha16(body) == lsha, {'status': st, 'bytes': len(body) if st == 200 else None, 'liveSha': sha16(body), 'localSha': lsha})
chk('title/badge v5.6.50 · ?v=5650 · ?v=5649 잔존 0', ('· v5.6.50 · 태초의 섬</title>' in html and '3D · v5.6.50' in html and '?v=5649' not in html and '?v=5650' in html), {'title_ok': '· v5.6.50 · 태초의 섬</title>' in html, 'badge_ok': '3D · v5.6.50' in html, 'v5650': html.count('?v=5650')})
chk('UAL 리타겟 스크립트 · 도로 그리드 태그', 'assets/anim/retarget_ual_r128.js?v=5650' in html and 'assets/road_cost_v5650.js?v=5650' in html)
for pth in ['assets/anim/anim_pack_ual.glb', 'assets/anim/retarget_ual_r128.js', 'assets/road_cost_v5650.js', 'assets/abyssal_broodmother_boss_h35_opt.glb', 'assets/amber_queen_ant_boss_h35_opt.glb', 'assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/mask_meta.json']:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    chk('live asset sha match ' + pth.split('/')[-1], st2 == 200 and sha16(b2) == lh, {'status': st2, 'bytes': len(b2) if st2 == 200 else None, 'live': sha16(b2), 'local': lh})

with sync_playwright() as pw:
    br = pw.chromium.launch(args=GL)
    ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    ev = lambda js, arg=None: pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    ev("window.__JIU3D__.enterGame('v5650live')"); pg.wait_for_timeout(500)
    try:
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
    except Exception: pass
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(900)
    for _ in range(50):
        stt = ev("(()=>{const A=window.__JIU3D__; let t={}; try{t=(A.trailerInfo&&A.trailerInfo())||{};}catch(e){} return {open:!!t.open, playing:!!A.state.playing};})()")
        if stt.get('open'): ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if stt.get('playing'): break
        pg.wait_for_timeout(150)
    for _ in range(30):
        tv = ev("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
        if not tv: break
        try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300)
        except Exception: break
    try: ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
    except Exception: pass
    pg.wait_for_timeout(1200)
    for _ in range(24):
        ua = ev("(()=>{try{const a=window.__JIU3D__.v5650.ual.audit(); return {loaded:a.packLoaded, clips:a.packClips};}catch(e){return {err:String(e)};}})()")
        if ua.get('loaded'): break
        pg.wait_for_timeout(400)
    info = ev("window.__JIU3D__.v5650 ? window.__JIU3D__.v5650.info() : null")
    chk('live v5650 API · title/badge v5.6.50', bool(info) and info.get('ver') == 'v5.6.50' and 'v5.6.50' in (info.get('title') or '') and 'v5.6.50' in (info.get('badge') or ''), info)
    chk('UAL CC0 팩 로드(33클립)', ua.get('loaded') is True and ua.get('clips') == 33, ua)
    chk('콘솔 에러 0', len(errs) == 0, errs[:5])
    chk('404/4xx 0', len(bad) == 0, bad[:5])
    e50 = ev("(window.__errors||[]).slice(0,6)")
    chk('__errors 0', len(e50) == 0, e50)
    stt = ev("window.__JIU3D__.v5650.p0.starter()")
    chk('초반 스타터 lumen 500 · red 50 · returnScrolls 5', stt.get('lumen') == 500 and stt.get('potsRed') == 50 and stt.get('returnScrolls') == 5, stt)
    ra = ev("window.__JIU3D__.v5650.road.audit()")
    chk('도로 그리드 (island) · NAV_COST_VAL [0,0.15,4,0.45,12,999]', ra.get('hasRoadGrid') is True and ra.get('costVals') == [0, 0.15, 4, 0.45, 12, 999], {'map': ra.get('map'), 'costVals': ra.get('costVals'), 'wired': ra.get('wired')})
    ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true); A.setAuto(false);}catch(e){} return 1;})()")
    pg.wait_for_timeout(400)
    tp = ev("window.__JIU3D__.teleportInfo()")
    pr = ev("([a,b,c,d])=>{const p=window.__JIU3D__.v5650.road.seg(a,b,c,d); return {ok:p.ok, roadPct:p.roadPct, waypoints:p.waypoints, pathLenWu:p.pathLenWu, stage:p.stage};}", [tp['leader']['x'], tp['leader']['z'], tp['portal']['x'], tp['portal']['z']])
    chk('라이브 island 도로 우선 프로브 80%+', bool(pr.get('ok')) and (pr.get('roadPct') or 0) >= 80, pr)
    cr = ev("(()=>{try{return window.__JIU3D__.v5650.creature.keys;}catch(e){return [];}})()")
    chk('크리처 4종 등록', cr == ['winter_boss_dragon', 'fire_dragon', 'abyssal_broodmother_boss', 'amber_queen_ant_boss'], cr)
    pg.screenshot(path=os.path.join(OUT, 'raw', 'live_v5650_island.png'))
    res['errors'] = errs[:8]; res['bad'] = bad[:8]; res['info'] = info; res['ual'] = ua; res['starter'] = stt; res['roadAudit'] = {k: ra.get(k) for k in ('map', 'hasRoadGrid', 'costVals', 'wired')}; res['probe'] = pr
    ctx.close(); br.close()

P['ALL'] = {'pass': all(v.get('pass') for k, v in P.items() if isinstance(v, dict) and 'pass' in v), 'n': len([1 for v in P.values() if isinstance(v, dict) and 'pass' in v]), 'passN': len([1 for v in P.values() if isinstance(v, dict) and v.get('pass')])}
print('ALL', P['ALL'])
json.dump(res, open(os.path.join(OUT, 'live_check_v5650.json'), 'w'), ensure_ascii=False, indent=1)
