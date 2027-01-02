#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.49 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_49/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:280]))


def http(url):
    try:
        sep = '&' if '?' in url else '?'
        req = urllib.request.Request(url + sep + 'ts=' + str(int(time.time())), headers={'User-Agent': 'Mozilla/5.0 JIU3D-live-check'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:100]


def sha16(b): return hashlib.sha256(b).hexdigest()[:16] if b else None


# 1) HTTP 정본 대조
st, body = http(LIVE + 'index.html'); html = body.decode('utf-8', 'ignore') if st == 200 else ''
lsha = sha16(open(ROOT + '/index.html', 'rb').read())
chk('index.html HTTP 200 · 로컬 sha 일치', st == 200 and sha16(body) == lsha, {'status': st, 'bytes': len(body) if st == 200 else None, 'liveSha': sha16(body), 'localSha': lsha})
chk('title/badge v5.6.49 · ?v=5648 잔존 0 · ?v=5649', ('v5.6.49' in html and '?v=5648' not in html and '?v=5649' in html), {'title_ok': '· v5.6.49 · 태초의 섬</title>' in html, 'badge_ok': '3D · v5.6.49' in html})
for pth in ['assets/vfx/sea_sanctuary_aura_v5649.webp', 'assets/vfx/sea_sanctuary_aura_v5648.webp', 'assets/island_road_cost_v5644.js', 'assets/sea_h35_opt.glb', 'assets/jiu3d_continent_v5621.js']:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    chk('live asset sha match ' + pth.split('/')[-1], st2 == 200 and sha16(b2) == lh, {'status': st2, 'bytes': len(b2) if st2 == 200 else None, 'live': sha16(b2), 'local': lh})

# 2) Playwright 라이브 부팅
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
    ev("window.__JIU3D__.enterGame('v5649live')"); pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(900)
    for _ in range(40):
        stt = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if stt.get('open'): ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if stt.get('playing'): break
        pg.wait_for_timeout(150)
    for _ in range(40):
        tv = ev("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
        if not tv: break
        try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        pg.wait_for_timeout(250)
    ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(700)
    title = ev("document.title"); badge = ev("(document.querySelector('.hud-badge')||{}).textContent||''")
    chk('live title/badge v5.6.49', 'v5.6.49' in title and 'v5.6.49' in badge, {'title': title, 'badge': badge})
    info = ev("window.__JIU3D__.v5649.info()")
    mt = info.get('motions') or {}
    chk('live v5649.info — 신규 모션 17종(영웅 10·몹 5·보스 2) · 총 13/8/10', info.get('ver') == 'v5.6.49' and mt.get('newCount') == 17 and mt.get('heroNew') == 10 and mt.get('monsterNew') == 5 and mt.get('bossNew') == 2, mt)
    pa = ev("window.__JIU3D__.v5649.poseAudit()")
    chk('live 모션 포즈 17변형 유한값 · 적용', pa.get('finiteOk') is True and pa.get('variants') == 17 and all(r.get('applied') for r in pa.get('results', [])), {'n': pa.get('variants'), 'bad': pa.get('bad')})
    ra = ev("window.__JIU3D__.v5649.rigAudit()")
    chk('live 리깅 80 · 무골격 9 폴백 예외 0', ra.get('riggedN') == 80 and ra.get('nonRiggedN') == 9 and ra.get('exceptions') == 0, {'rigged': ra.get('riggedN'), 'non': ra.get('nonRiggedN'), 'ex': ra.get('exceptions')})
    vt = ev("(()=>{const t=window.__JIU3D__.v5649.vfxTable(); return {total:t.total,inBandAfterN:t.inBandAfterN,outOfBandBeforeN:t.outOfBandBeforeN,outOfBandAfterN:t.outOfBandAfterN,overRadiusAfterN:t.overRadiusAfterN,maxAfterR:t.maxAfterR,tiers:t.tiers.map(x=>[x.tier,x.n,x.beforeMeanWu,x.afterMeanWu,x.afterMinWu,x.afterMaxWu])};})()")
    chk('live VFX 5등급 표준 63종 — AFTER 63/63 밴드 · 판정 초과 0', vt.get('total') == 63 and vt.get('inBandAfterN') == 63 and vt.get('outOfBandAfterN') == 0 and vt.get('overRadiusAfterN') == 0 and vt.get('maxAfterR', 9) <= 1.6001, vt)

    # 세아 전환 + 성역 v2
    ap = ev("(()=>{try{return window.__JIU3D__.v5647.leader.applySea();}catch(e){return {err:String(e)};}})()")
    pg.wait_for_timeout(2300)
    aura = ev("window.__JIU3D__.v5646.aura()")
    chk('live 세아 성역 v2: 텍스처 v5649 · 판정·시각 5m/3m · plane 11.745 · opacity 0.66~0.84',
        aura.get('textureLoaded') is True and 'sea_sanctuary_aura_v5649' in (aura.get('texSrc') or '') and aura.get('radiusM') == 5 and aura.get('innerM') == 3 and aura.get('planeSideM') == 11.745 and aura.get('opMin') == 0.66 and aura.get('opMax') == 0.84 and aura.get('opMin', 0) <= (aura.get('opacity') or 0) <= aura.get('opMax', 1),
        {k: aura.get(k) for k in ('radiusM', 'innerM', 'planeSideM', 'opacity', 'opMin', 'opMax', 'texSrc', 'textureLoaded', 'texW')})
    pg.screenshot(path=OUT + '/live_v5649_sea_island.png')

    # 실게임 트리거 (필드 이동)
    tz = ev("(()=>{try{return window.__JIU3D__.teleportIslandZone('sanctuary');}catch(e){return {err:String(e)};}})()")
    pg.wait_for_timeout(1100)
    ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true);}catch(e){} return 1;})()")
    sci = (ev("window.__JIU3D__.v5646.info()") or {}).get('seaCid') or 'karina'
    ev("window.__JIU3D__.v5646.grantBook('book_fireball',1)")
    ev("([c,b])=>window.__JIU3D__.v5646.learn(c,b)", [sci, 'book_fireball'])
    for _ in range(20):
        if not ev("(()=>{const A=window.__JIU3D__; return !!(A.state.fadeActive || A.state._teleWarping);})()"): break
        pg.wait_for_timeout(300)
    ev("(()=>{const A=window.__JIU3D__; try{A.debugFreezeEnemies(true);}catch(e){} return 1;})()")
    dm = None; en = 0
    for _ in range(6):
        dm = ev("(()=>{const A=window.__JIU3D__; const L=A.teleportInfo().leader; return A.debugSpawnAt('kobalt', L.x+1.2, L.z);})()")
        pg.wait_for_timeout(350)
        en = ev("(()=>{try{return window.__JIU3D__.v5629.enemies().length;}catch(e){return -1;}})()")
        if en and en > 0: break
    ev("window.__JIU3D__.v5649.clearEvents()")
    c1 = None; rec = None
    for _ in range(16):
        c1 = ev("([c])=>window.__JIU3D__.v5631.castNow(c,'fireball')", [sci])
        pg.wait_for_timeout(280)
        rec = ev("(()=>{const r=window.__JIU3D__.v5649.flipStdRec(); return r&&r.byId?r.byId.fireball:null;})()")
        if rec: break
    evs = ev("window.__JIU3D__.v5649.events()")
    chk('live Cast(마법사·성녀): castNow fireball → cast:mage 이벤트', any(e.get('act') == 'cast:mage' for e in evs), {'cast': c1, 'dummy': dm, 'enemies': en, 'ev': [e.get('act') for e in evs][-5:]})
    chk('live VFX 적용: fireball 지름 0.602wu (일반 밴드 0.57~0.92)', abs(((rec or {}).get('afterDiaWu') or 0) - 0.602) < 0.02, rec)
    ev("window.__JIU3D__.v5649.clearEvents()")
    ev("([c])=>window.__JIU3D__.debugLevelUpOne(c)", [sci]); pg.wait_for_timeout(220)
    evs = ev("window.__JIU3D__.v5649.events()")
    chk('live Victory/LevelUp: 레벨업 → victory 이벤트', any(e.get('act') == 'victory' for e in evs), [e.get('act') for e in evs][-4:])
    ev("window.__JIU3D__.v5649.clearEvents()")
    ev("window.__JIU3D__.debugDrain(0.3, null)")
    pr = ev("([c])=>window.__JIU3D__.usePotion('red', c)", [sci]); pg.wait_for_timeout(220)
    evs = ev("window.__JIU3D__.v5649.events()")
    chk('live Drink Potion: usePotion → drink_potion 이벤트', bool((pr or {}).get('ok')) and any(e.get('act') == 'drink_potion' for e in evs), {'ok': (pr or {}).get('ok'), 'ev': [e.get('act') for e in evs][-4:]})
    ev("window.__JIU3D__.v5649.clearEvents()")
    dp = ev("([c])=>window.__JIU3D__.v5646.damageProbe(c, 8)", [sci]); pg.wait_for_timeout(260)
    evs = ev("window.__JIU3D__.v5649.events()")
    chk('live Hit: 피격(punchT) → hit 이벤트', any(e.get('act') == 'hit' for e in evs), {'dmg': (dp or {}).get('dmg'), 'ev': [e.get('act') for e in evs][-4:]})

    # P0 도로 · 벽 끼임 가드
    ev("(()=>{const A=window.__JIU3D__; try{A.debugKillFieldEnemies();}catch(e){} return 1;})()"); pg.wait_for_timeout(300)
    road_i = ev("window.__JIU3D__.v5649.roadAudit()")
    chk('live P0 도로: 섬 도로 0.15× · 벽 인접 ×2.0 · 휴리스틱 0.15 · 스트링 0.60',
        road_i.get('hasRoadGrid') is True and road_i.get('costVals') == [0, 0.15, 1, 1.35, 3, 999] and road_i.get('params', {}).get('wallAdjMul') == 2.0 and road_i.get('params', {}).get('segAvgMax') == 0.60,
        {'costVals': road_i.get('costVals'), 'params': road_i.get('params')})
    dw = ev("window.__JIU3D__.v5649.roadGuardDemo('sim_wall')")
    chk('live P0 가드: 벽 셀 끼임 → 즉시 도로 정중앙(walk=1 & road=1) 스냅', bool(dw.get('cellAfter', {}).get('open')) and dw.get('cellAfter', {}).get('cost') == 1 and (dw.get('last') or {}).get('reason') == 'inside_wall', {'after': dw.get('after'), 'cell': dw.get('cellAfter')})
    ds = ev("window.__JIU3D__.v5649.roadGuardDemo('sim_stuck')")
    chk('live P0 가드: 1.5초 전진 실패(Δ<0.15wu) → 도로 정중앙 스냅', (ds.get('last') or {}).get('reason') == 'stuck_1.5s', ds.get('last'))
    ev("window.__JIU3D__.switchMap('silver_citadel')"); pg.wait_for_timeout(2800)
    road_s = ev("window.__JIU3D__.v5649.roadAudit()")
    dws = ev("window.__JIU3D__.v5649.roadGuardDemo('sim_wall')")
    chk('live P0 가드(③ 백은의 성채 3040): 건물 벽 끼임 → 즉시 열린 길(cl≥3) 스냅', road_s.get('map') == 'silver_citadel' and bool(dws.get('cellAfter', {}).get('open')) and (dws.get('cellAfter', {}).get('cl') or 0) >= 3 and (dws.get('last') or {}).get('reason') == 'inside_wall', {'after': dws.get('after'), 'cell': dws.get('cellAfter')})

    errN = ev("(window.__errors||[]).length")
    chk('live 콘솔 오류 0 · 페이지 오류 0', len(errs) == 0, errs[:4])
    chk('live __errors 0', errN == 0, errN)
    chk('live 404 0', len(bad) == 0, bad[:4])
    pg.screenshot(path=OUT + '/live_v5649_silver.png')
    br.close()

json.dump(res, open(OUT + '/live_check_v5649.json', 'w'), ensure_ascii=False, indent=1)
npass = sum(1 for v in P.values() if v['pass']); ntot = len(P)
print('LIVE %d/%d PASS' % (npass, ntot))
