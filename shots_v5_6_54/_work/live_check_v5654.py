#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.54 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_54/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox', '--autoplay-policy=no-user-gesture-required']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:320]))


def http(url):
    try:
        sep = '&' if '?' in url else '?'
        req = urllib.request.Request(url + sep + 'ts=' + str(int(time.time())), headers={'User-Agent': 'Mozilla/5.0 JIU3D-live-check'})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:120]


sha16 = lambda b: hashlib.sha256(b).hexdigest()[:16] if b else None
lsha = sha16(open(ROOT + '/index.html', 'rb').read())
st, body = 0, b''
for i in range(50):
    st, body = http(LIVE + 'index.html')
    if st == 200 and sha16(body) == lsha: break
    time.sleep(6)
html = body.decode('utf-8', 'ignore') if st == 200 else ''
chk('index.html HTTP 200 · 로컬 sha 일치', st == 200 and sha16(body) == lsha, {'status': st, 'bytes': len(body) if st == 200 else None, 'liveSha': sha16(body), 'localSha': lsha, 'waited': i})
chk('title/badge v5.6.54 · ?v=5654 ≥ 80곳 · ?v=5653 잔존 0 · 보스룸 문구 제거 · 신규 자산 참조',
    ('· v5.6.54 · 태초의 섬</title>' in html and '3D · v5.6.54' in html and html.count('?v=5654') >= 80 and '?v=5653' not in html
     and 'karina_soul_circle.webp?v=5654' in html and 'jiu3d_island_reunion_chatter_v5654.js?v=5654' in html
     and '거점 8곳 + 보스룸' not in html and '① 태초의 섬은 구역·보스룸 선택' not in html),
    {'v5654': html.count('?v=5654'), 'v5653': html.count('?v=5653')})
assets = ['assets/vfx/karina_soul_circle.webp', 'assets/jiu3d_island_reunion_chatter_v5654.js', 'assets/vfx/sea_sanctuary_aura_v5.webp', 'assets/env_alive/bridge_env_v4.png']
miss = []
for pth in assets:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    if not (st2 == 200 and sha16(b2) == lh): miss.append((pth, st2))
chk('live 자산 %d종 HTTP 200 + 로컬 sha 일치' % len(assets), len(miss) == 0, {'missing': miss[:8], 'total': len(assets)})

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
    ev = lambda js: pg.evaluate(js)
    ev("window.__JIU3D__.enterGame('v5654live')"); pg.wait_for_timeout(500)
    try:
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    except Exception: pass
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(1500)
    for _ in range(6):
        try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        pg.wait_for_timeout(300)
    try: ev("(()=>{const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})")
    except Exception: pass
    pg.wait_for_timeout(800)
    info = ev("window.__JIU3D__.v5654.info()")
    chk('live 부팅 v5.6.54 (ver/title/badge)', info.get('ver') == 'v5.6.54' and 'v5.6.54' in (pg.title() or '') and 'v5.6.54' in (ev("(document.querySelector('.hud-badge')||{}).textContent") or ''), {'ver': info.get('ver'), 'title': pg.title()})
    api = info['sweep']['api'] or {}; lay = api.get('layout') or {}
    chk('live AAA 마법진 attach · 36룬 0.26~0.30m · drawCalls 5 · 연기 0.16~0.28 · sigilReady', bool(api.get('attached')) and api.get('sigilReady') is True and lay.get('count') == 36 and lay.get('runeSizeM') == [0.26, 0.3] and lay.get('drawCalls') == 5 and lay.get('smokePeak') == [0.16, 0.28], lay)
    rp = info['reunion']['pack']
    chk('live 재회 대사 40줄 팩 로드 (novice 12 / lighthouse 12 / tower_return 16)', rp.get('lines') == 40 and rp.get('counts') == {'novice': 12, 'lighthouse': 12, 'tower_return': 16}, rp)

    # ── 재회 대사 novice (베스 앞) ──
    npcs = ev("window.__JIU3D__.v5653.npcList()")
    bess = [n for n in (npcs or {}).get('npcs', []) if n['id'] == 'ti_potion'][0]
    pg.evaluate("([x,z])=>window.__JIU3D__.debugTeleport(x,z)", [bess['x'] + 0.25, bess['z'] + 0.55])
    pg.wait_for_timeout(1800)
    ev("()=>{window.__JIU3D__.v5654.reset(); window.__JIU3D__.v5654.flush(); return 1;}")
    last = None
    for _ in range(25):
        r = ev("window.__JIU3D__.v5654.info().reunion")
        if r['count'] >= 1: last = r; break
        pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'v5654_live_chatter_1280.png'))
    chk('live 재회 대사 [novice] 자동/즉시 발동 + NPC 말풍선 ON', bool(last) and last['last']['band'] == 'novice' and last['last']['locationKey'] == 'taecho_town' and last['bubble']['on'] is True, {'last': last['last'] if last else None, 'bubble': last['bubble'] if last else None})

    # ── 카리나 AAA 마법진 각인 스윕 (라이브) ──
    sf = 0
    for _ in range(60):
        sf = ev("()=>{try{const e=window.__JIU3D__.debugSpawn('kobalt'); return !!(e&&e.id);}catch(e){return false;}}")
        if sf: break
        ev("window.__JIU3D__.debugNoSpawn(false)"); pg.wait_for_timeout(500)
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.teleportIslandZone('kobalt'); return 1;}")
    pg.wait_for_timeout(1200)
    for _ in range(40):
        if ev("()=>{try{const e=window.__JIU3D__.debugSpawn('kobalt'); return !!(e&&e.id);}catch(e){return false;}}"): break
        pg.wait_for_timeout(500)
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5626.setLeaderKey('karina'); return 1;}")
    pg.wait_for_timeout(900)
    ev("()=>window.__JIU3D__.v5619HarvestSetup()")
    ev("()=>window.__JIU3D__.v5651.probeCast('karina',{clearGcd:true})")
    dmax = {'smokeInst': 0, 'smokeA': 0.0, 'hMin': 9, 'hMax': 0, 'ringMin': 9, 'ringMax': 0, 'count': 0}
    shot_done = False
    t0 = time.time(); comp = None
    while time.time() - t0 < 45:
        st = ev("()=>{const i=window.__JIU3D__.v5654.info(); return {d:(i.sweep.api.debug||[])[0]||null, c:i.sweep.lastComplete};}")
        d = st['d']
        if d:
            dmax['count'] = max(dmax['count'], d.get('runeCount') or 0)
            dmax['smokeInst'] = max(dmax['smokeInst'], d.get('smokeInstances') or 0)
            dmax['smokeA'] = max(dmax['smokeA'], d.get('smokeAlphaMax') or 0)
            if d.get('stage') == 'flutter' and d.get('runeHeightMinM') is not None:
                dmax['hMin'] = min(dmax['hMin'], d['runeHeightMinM']); dmax['hMax'] = max(dmax['hMax'], d['runeHeightMaxM'])
            if (d.get('runeRadiiM') or []) and d['t'] < 0.2:
                dmax['ringMin'] = min(dmax['ringMin'], min(d['runeRadiiM'])); dmax['ringMax'] = max(dmax['ringMax'], max(d['runeRadiiM']))
            if not shot_done and d['t'] >= 1.0:
                ev("()=>window.JIU_KARINA_CIRCLE_SWEEP_VFX.debugHold(true)"); pg.wait_for_timeout(180)
                pg.screenshot(path=os.path.join(OUT, 'v5654_live_sweep_1280.png')); shot_done = True
                ev("()=>window.JIU_KARINA_CIRCLE_SWEEP_VFX.debugHold(false)")
        if st['c']:
            comp = st['c']; break
        pg.wait_for_timeout(150)
    lh = ev("()=>{const h=window.__JIU3D__.state.lastHarvest; return h?{runeRingSuppressed:h.runeRingSuppressed, sweep:h.v5654Sweep, runeId:h.runeId}:null;}")
    chk('live 카리나 「영혼 수확」 → 36룬 · 0.26~0.30m 실측 · 링 1.612m · 연기 α≤0.28 · 5콜 · 5단계 완료',
        bool(comp) and comp.get('count') == 36 and comp.get('absorbed') == 36 and comp.get('drawCalls') == 5 and [s['stage'] for s in comp.get('stageLog', [])] == ['sweep', 'rise', 'flutter', 'absorb', 'done']
        and 0.255 <= dmax['hMin'] <= 0.265 and 0.295 <= dmax['hMax'] <= 0.305 and 1.58 <= dmax['ringMin'] and dmax['ringMax'] <= 1.65 and dmax['smokeInst'] > 0 and 0.155 <= dmax['smokeA'] <= 0.285 and dmax['count'] == 36,
        {'comp': comp and {k: comp.get(k) for k in ['count', 'absorbed', 'drawCalls', 'elapsed', 'smokeEmitted', 'sigilRadiusM']}, 'meas': dmax})
    chk('live 구 v5628RuneRing·karina_rune 중복 재생 0 (runeRingSuppressed)', bool(lh) and lh.get('runeRingSuppressed') is True and (lh.get('sweep') or {}).get('count') == 36 and lh.get('runeId') is None, lh)

    # ── 보스룸 폐지 ──
    ev("()=>{const A=window.__JIU3D__; A.debugSwitchMap('island'); return 1;}")
    pg.wait_for_function("()=>window.__JIU3D__.state.map==='island'", timeout=30000)
    pg.wait_for_timeout(1500)
    ev("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.v5653.teleportUV(0.18182, 0.29188); return 1;}")
    pg.wait_for_timeout(3000)
    brw = ev("()=>{const i=window.__JIU3D__.v5654.info(); return {bossroom:i.bossroom, map:window.__JIU3D__.state.map, tag:(document.getElementById('portalTag')||{}).className};}")
    chk('live ①-보스룸 포탈 폐지 (거석 제단 좌표 → 섬 유지 · portalOk false · 포탈 태그 꺼짐)', brw['map'] == 'island' and brw['bossroom']['portalOkIsland'] is False and brw['bossroom']['portalTagShown'] is False, brw)
    chk('live 고블린 족장 Lv.10 오픈 필드 4곳 유지 · 보스 쿨 목록 boss_island 0 · 월드맵 문구 정리',
        brw['bossroom']['goblinChiefLv'] == 10 and set(brw['bossroom']['goblinChiefPools']) >= {'orc_forest', 'mushroom', 'fairy_falls', 'north_meadow'} and 'boss_island' not in (brw['bossroom']['bossCdKeys'] or []) and '보스룸' not in (brw['bossroom']['worldRegionIslandSub'] or ''),
        {'lv': brw['bossroom']['goblinChiefLv'], 'pools': brw['bossroom']['goblinChiefPools'], 'sub': brw['bossroom']['worldRegionIslandSub']})
    chk('live 콘솔 0 · 404 0 · __errors 0', len(errs) == 0 and len(bad) == 0 and ev("(window.__errors||[]).length") == 0, {'errs': errs[:5], 'bad': bad[:5], 'errors': ev("window.__errors||[]")})
    res['console_errs'] = errs[:6]; res['http_bad'] = bad[:6]
    br.close()
res['pass'] = sum(1 for v in P.values() if v['pass']); res['total'] = len(P)
json.dump(res, open(OUT + '/live_check_v5654.json', 'w'), ensure_ascii=False, indent=1)
print('LIVE CHECK %d/%d PASS' % (res['pass'], res['total']))
