#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 라이브 검증 — HTTP 200 · 배지 3D · v5.6.8 · 관문길 자산 18종 200 · 카리나/모르가나 초상화 400×400 200
 · 관문길 진입(나룻배 100 루멘 · 0.4초 페이드) · 타일/마스크/alive 셰이더 · 스폰/처치 · P2 지하묘지 · P3 안내 · 월드맵 핀 10/구역 5
 · 주문서 500 루멘 · error 0 · 404 0 · emoji 0 · LIVEPASS"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_8'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
HW_FILES = [f'tile_r{r}_c{c}.webp' for r in range(2) for c in range(5)] + ['walkable_mask.png', 'shade_occl_mask.png', 'alive_mask.png', 'water_flow_mask.png', 'highway_alive_base.webp', 'minimap_highway_v2.jpg', 'portals.json', 'mask_highway_v2_meta.json']
rep = {'url': URL}; t0 = time.time()


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


live_ok = False; status = None
for i in range(75):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_v = ('3D · v5.6.8' in html and '《JIU ONLINE》 3D · v5.6.8 · 태초의 섬' in html and 'A.v568' in html and 'fadeZoneSwitch' in html
                 and 'assets/maps/highway_v2/' in html and 'HIGHWAY_ZONES' in html and 'BOAT_FARE' in html)
        if status == 200 and has_v: live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v568_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# 자산 HTTP 200
ast = {}
try:
    for f in HW_FILES:
        st, bb = get(URL + 'assets/maps/highway_v2/' + f)
        ast[f] = {'status': st, 'bytes': len(bb)}
    ast['_portrait_karina'] = {'status': get(URL + 'assets/portraits/karina.webp')[0], 'bytes': len(get(URL + 'assets/portraits/karina.webp')[1])}
    ast['_portrait_morgana'] = {'status': get(URL + 'assets/portraits/morgana.webp')[0], 'bytes': len(get(URL + 'assets/portraits/morgana.webp')[1])}
except Exception as e:
    ast['err'] = str(e)[:160]
rep['assets'] = ast
assets_ok = ('err' not in ast) and all(ast.get(f, {}).get('status') == 200 and ast[f]['bytes'] > 500 for f in HW_FILES) \
            and ast.get('_portrait_karina', {}).get('status') == 200 and ast.get('_portrait_morgana', {}).get('status') == 200
rep['assets_ok'] = assets_ok
print('assets_ok', assets_ok, sum(1 for f in HW_FILES if ast.get(f, {}).get('status') == 200), '/', len(HW_FILES), flush=True)

if live_ok:
    errs = []; bad = []

    def fade_after(page, prev, timeout=25000):
        page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return !f.active && f.last && f.last.done && f.last.startedAt !== prev; }", arg=prev, timeout=timeout)
        return page.evaluate("window.__JIU3D__.debugFadeState().last")

    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(90000)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v568live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        for _ in range(40):
            page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
            if tr and tr.get('open'): page.click('#trailerSkip'); break
        page.wait_for_timeout(1000)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
        page.wait_for_timeout(300)
        v0 = page.evaluate("window.__JIU3D__.v568()")
        rep['boot'] = {'version': v0['version'], 'title': v0['title'], 'badge': v0['badge'], 'kicker': v0['kicker'], 'errN': v0['errN'], 'emoji': v0['emojiBody'], 'keys': v0['saveKeys']}
        # 관문길 진입
        page.evaluate("window.__JIU3D__.debugSetLumen(500)")
        prev = page.evaluate("(()=>{const f=window.__JIU3D__.debugFadeState().last; return f? f.startedAt : 0;})()")
        page.click('.map-tab[data-map="highway"]')
        page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev, timeout=6000)
        fr = fade_after(page, prev)
        page.wait_for_timeout(1100)
        v = page.evaluate("window.__JIU3D__.v568()")
        a = page.evaluate("window.__JIU3D__.aliveInfo()")
        pr = page.evaluate("window.__JIU3D__.debugAliveProbe([[0.0134,0.8413],[0.3438,0.8624],[0.5893,0.7884],[0.8557,0.7725]], 0.5, 'highway')")
        rep['highway'] = {'map': v['map'], 'zone': v['zone'], 'title': v['title'], 'lumen': v['lumen'], 'boat': v['boat'], 'fade': {k: v['fade'][k] for k in ('from', 'to', 'reason', 'inMs', 'outMs', 'done', 'midOk', 'dur')},
                          'tiles': [t['tile'] for t in v['bgTiles']], 'stream': v['tileStream'], 'mask': {k: v['mask'][k] for k in ('map', 'loaded', 'navReady', 'w', 'h')},
                          'alive': {k: a[k] for k in ('active', 'frames', 'tex', 'sets', 'error')}, 'probe': pr, 'bgMap': v['bgMap']}
        # 스폰 + 처치
        page.evaluate("window.__JIU3D__.debugNoSpawn(false)"); page.wait_for_timeout(3300)
        e1 = page.evaluate("window.__JIU3D__.v568()")
        l0 = e1['lumen']; r = page.evaluate("window.__JIU3D__.debugSpawnKill('hobgoblin')"); page.wait_for_timeout(200)
        e2 = page.evaluate("window.__JIU3D__.v568()")
        page.evaluate("window.__JIU3D__.debugNoSpawn(true)")
        rep['spawn'] = {'n': len(e1['enemies']), 'sample': e1['enemies'][:4], 'kill': {'lv': r.get('enemyLv') if r else None, 'gained': r.get('gained') if r else None, 'lumen': [l0, e2['lumen']]}}
        # P2
        prev = page.evaluate("(()=>{const f=window.__JIU3D__.debugFadeState().last; return f? f.startedAt : 0;})()")
        page.evaluate("window.__JIU3D__.debugHighwayPortal('to_catacomb')")
        page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev, timeout=6000)
        fade_after(page, prev); page.wait_for_timeout(400)
        p2 = page.evaluate("window.__JIU3D__.v568()")
        rep['p2'] = {'map': p2['map'], 'zone': p2['zone'], 'fade': {k: p2['fade'][k] for k in ('from', 'to', 'reason', 'inMs', 'outMs', 'done')}}
        # back highway + P3
        page.evaluate("window.__JIU3D__.debugZoneFadeSwitch('highway')"); page.wait_for_timeout(1200)
        page.evaluate("window.__JIU3D__.debugHighwayPortal('to_citadel')"); page.wait_for_timeout(500)
        p3 = page.evaluate("window.__JIU3D__.v568()")
        rep['p3'] = {'map': p3['map'], 'citadel': p3['citadel']}
        # world map
        page.evaluate("window.__JIU3D__.debugOpenWorldMap()"); page.wait_for_timeout(220)
        page.evaluate("window.__JIU3D__.debugSelectWorldRegion(10)"); page.wait_for_timeout(320)
        wm = page.evaluate("window.__JIU3D__.debugWorldMapPins()")
        rep['worldmap'] = {'pin10': [p for p in wm['pins'] if p['region'] == '10'], 'zones': [z['id'] for z in wm['zonePanel']], 'foot': wm['foot']}
        page.evaluate("window.__JIU3D__.debugCloseWorldMap()")
        vf = page.evaluate("window.__JIU3D__.v568()")
        rep['final'] = {'errN': vf['errN'], 'errs': vf['errs'], 'loopErrN': vf['loopErrN'], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys'], 'scrollPrice': vf['scrollPrice'], 'map': vf['map']}
        rep['errs_page'] = errs[:5]; rep['http_bad'] = bad[:8]
        page.screenshot(path=f'{OUT}/live_v568_highway.png')
        b.close()

hw = rep.get('highway', {})
checks = {
    'http_200_v568': live_ok and rep['http']['status'] == 200,
    'assets_200': assets_ok,
    'version_badge_kicker': rep.get('boot', {}).get('version') == 'v5.6.8' and rep['boot']['badge'].strip() == '3D · v5.6.8' and 'v5.6.8' in rep['boot']['kicker'],
    'boat_100_fade_400': hw.get('map') == 'highway' and hw.get('lumen') == 400 and (hw.get('boat') or {}).get('fare') == 100 and hw['fade']['inMs'] == 400 and hw['fade']['outMs'] == 400 and hw['fade']['done'] and hw['fade']['reason'] == 'boat',
    'tiles_loaded': len(hw.get('tiles', [])) >= 4 and (hw.get('stream') or {}).get('errors') == 0,
    'mask_loaded_nav': (hw.get('mask') or {}).get('loaded') and hw['mask']['navReady'] and hw['mask']['map'] == 'highway',
    'alive_shader_active': (hw.get('alive') or {}).get('active') is True and hw['alive']['tex'] == {'base': True, 'mask': True, 'flow': True} and all(p[3] > 0 for p in hw.get('probe', [])),
    'spawn_lv10_15_mask1': rep.get('spawn', {}).get('n', 0) >= 2 and all(10 <= e['lv'] <= 15 and e['mask'] == 1 for e in rep['spawn']['sample']),
    'combat_lumen': (rep.get('spawn', {}).get('kill', {}).get('lumen', [0, 0])[1] or 0) > (rep['spawn']['kill']['lumen'][0] or 0) and (rep['spawn']['kill'].get('gained') or 0) > 0,
    'p2_catacomb': rep.get('p2', {}).get('map') == 'catacomb' and (rep['p2'].get('zone') or {}).get('id') == 'catacomb1' and rep['p2']['fade']['reason'] == 'gate',
    'p3_notice': rep.get('p3', {}).get('map') == 'highway' and rep['p3'].get('citadel') and '백은의 성채' in rep['p3']['citadel']['text'],
    'worldmap_pin10_zones5': len(rep.get('worldmap', {}).get('pin10', [])) == 1 and rep['worldmap']['zones'] == ['hw_west', 'hw_plaza', 'hw_gate', 'hw_bridge', 'hw_exit'],
    'scroll_price_500': rep.get('final', {}).get('scrollPrice') == 500,
    'error_0_404_0_emoji_0': rep.get('final', {}).get('errN') == 0 and rep['final'].get('loopErrN') == 0 and len(rep.get('errs_page', [])) == 0 and len(rep.get('http_bad', [])) == 0 and rep['final'].get('emoji') == 0,
    'keys_no_new': set(rep.get('final', {}).get('keys', [])).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
}
rep['checks'] = checks
rep['LIVEPASS'] = all(checks.values())
json.dump(rep, open(f'{OUT}/live_v568_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CHECKS', json.dumps(checks, ensure_ascii=False))
print('LIVEPASS', rep['LIVEPASS'])
