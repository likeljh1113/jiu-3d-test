#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.8 검증 B (900×432 · 폴드8 접은 커버 가로)
 ① 900×432 레이아웃 — 탭 3개·미니맵·HUD 넘침 0
 ② 관문길 진입(나룻배 100 루멘 · 0.4초 페이드) · 타일/마스크/셰이더 · 전투 스폰
 ③ P1 왕복 · 월드맵 핀 10/구역 5 (900×432 안에 다 보임) · 주문서 워프
 ④ 오류 0 · 404 0 · 이모지 0 · 새 키 0"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_8'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8812), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:280])), flush=True)


errs = []; bad = []
W, H = 900, 432
def J(page, expr): return page.evaluate(expr)

def last_started(page):
    return page.evaluate("(()=>{const f=window.__JIU3D__.debugFadeState().last; return f? f.startedAt : 0;})()")

def fade_after(page, prev, timeout=20000):
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return !f.active && f.last && f.last.done && f.last.startedAt !== prev; }", arg=prev, timeout=timeout)
    return page.evaluate("window.__JIU3D__.debugFadeState().last")


with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)

    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v568verifyB')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): page.click('#trailerSkip'); break
    page.wait_for_timeout(800)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)

    v = J(page, "window.__JIU3D__.v568()")
    tl = J(page, "(()=>{const el=document.getElementById('mapSwitch'); const r=el.getBoundingClientRect(); return {w:r.width,h:r.height,right:r.right,bottom:r.bottom,tabs:Array.from(el.querySelectorAll('.map-tab')).map(b=>{const q=b.getBoundingClientRect(); return {x:+q.x.toFixed(1),y:+q.y.toFixed(1),w:+q.width.toFixed(1),h:+q.height.toFixed(1),right:+q.right.toFixed(1),bottom:+q.bottom.toFixed(1)}})};})()")
    mm = J(page, "(()=>{const r=document.getElementById('minimapWrap').getBoundingClientRect(); const rr=document.getElementById('tr').getBoundingClientRect(); return {x:+r.x.toFixed(1),y:+r.y.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1),right:+r.right.toFixed(1),bottom:+r.bottom.toFixed(1), tr:{x:+rr.x.toFixed(1),y:+rr.y.toFixed(1),right:+rr.right.toFixed(1),bottom:+rr.bottom.toFixed(1)}};})()")
    R['data']['layout900'] = {'tabs': tl, 'minimap': mm}
    ok('B01 900×432 · title/badge/kicker v5.6.8 · 탭 3개 한 줄(화면 안 · 넘침 0) · 미니맵/탭 겹침 0',
       v['vw'] == 900 and v['vh'] == 432 and 'v5.6.8' in v['title'] and v['badge'].strip() == '3D · v5.6.8' and 'v5.6.8' in (v['kicker'] or '')
       and len(tl['tabs']) == 3 and len(set(round(t['y']) for t in tl['tabs'])) == 1 and all(t['right'] <= W and t['bottom'] <= H and t['w'] >= 30 for t in tl['tabs'])
       and tl['right'] <= W and mm['right'] <= W and mm['bottom'] <= H and tl['tabs'][0]['y'] >= mm['y'] and mm['h'] >= 100,
       {'title': v['title'], 'tabs': tl, 'minimap': mm})
    ok('B02 error 0 · emoji 0 · 새 localStorage 키 0 (초기 · 900×432)', v['errN'] == 0 and v['loopErrN'] == 0 and v['emojiBody'] == 0 and set(v['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
       {'errN': v['errN'], 'emoji': v['emojiBody'], 'keys': v['saveKeys']})

    # ── 관문길 진입 (탭 클릭 · 나룻배 100 루멘 · 0.4초 페이드) ──
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    page.wait_for_timeout(80)
    prev0 = last_started(page)
    page.click('.map-tab[data-map="highway"]')
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev0, timeout=4000)
    f0 = J(page, "window.__JIU3D__.debugFadeState()")
    fr = fade_after(page, prev0)
    page.wait_for_timeout(300)
    flog = fr.get('log') or []
    outv = [o for ph, o in flog if ph == 'out']; inv = [o for ph, o in flog if ph == 'in']
    outMid = sum(1 for o in outv if 0.05 < o < 0.95); inMid = sum(1 for o in inv if 0.05 < o < 0.95)
    v = J(page, "window.__JIU3D__.v568()")
    R['data']['fade900'] = {'fade': {k: v['fade'][k] for k in ('from', 'to', 'reason', 'inMs', 'outMs', 'done', 'dur')}, 'outMid': outMid, 'inMid': inMid, 'boat': v['boat'], 'lumen': v['lumen'], 'map': v['map'], 'zone': v['zone'], 'rect': f0['rect']}
    ok('B03 900×432 관문길 진입 — 나룻배 100 루멘(500→400) · 0.4초 페이드(rect 900×432 · durMs 400 · out/in 보간 %d/%d) · Lv.10~11' % (outMid, inMid),
       v['map'] == 'highway' and v['lumen'] == 400 and v['boat']['fare'] == 100 and f0['durMs'] == 400
       and f0['rect'] and abs(f0['rect']['w'] - W) < 1 and abs(f0['rect']['h'] - H) < 1
       and outMid >= 1 and inMid >= 1 and v['fade']['inMs'] == 400 and v['fade']['outMs'] == 400 and v['fade']['done'] and v['fade']['reason'] == 'boat'
       and v['zone'] and v['zone']['lvMin'] == 10,
       R['data']['fade900'])
    page.wait_for_timeout(800)
    v = J(page, "window.__JIU3D__.v568()")
    a = J(page, "window.__JIU3D__.aliveInfo()")
    pts = [[0.0134, 0.8413], [0.3438, 0.8624], [0.5893, 0.7884], [0.8557, 0.7725]]
    pr = J(page, f"window.__JIU3D__.debugAliveProbe({json.dumps(pts)}, 0.5, 'highway')")
    R['data']['hw900'] = {'tiles': v['bgTiles'], 'stream': v['tileStream'], 'mask': v['mask'], 'alive': {k: a[k] for k in ('active', 'frames', 'tex', 'sets', 'error')}, 'probe': pr, 'zone': v['zone'], 'title': v['title']}
    ok('B04 관문길 타일·마스크·셰이더 (900×432) — 타일 %d장 errors 0 · 마스크 1344×756 navReady · alive active/tex 3종 · 프로브 4점 알파>0' % len(v['bgTiles']),
       len(v['bgTiles']) >= 4 and all(t['has'] and t['op'] == '1' for t in v['bgTiles']) and v['tileStream']['errors'] == 0 and v['tileStream']['resident'] <= 9
       and v['mask']['loaded'] and v['mask']['navReady'] and v['mask']['map'] == 'highway' and v['mask']['w'] == 1344
       and a['active'] is True and a['error'] is None and a['tex'] == {'base': True, 'mask': True, 'flow': True} and 'highway' in a['sets'] and a['frames'] > 0
       and all(p[3] > 0 for p in pr) and '관문길' in v['title'],
       {'tiles': [t['tile'] for t in v['bgTiles']], 'mask': {k: v['mask'][k] for k in ('map', 'loaded', 'navReady', 'w', 'h')}, 'alive': a and {k: a[k] for k in ('active', 'frames', 'tex')}, 'probe': pr})
    page.screenshot(path=f'{RAW}/b_highway_900.png')

    # ── 전투 스폰 ──
    J(page, "window.__JIU3D__.debugNoSpawn(false)")
    page.wait_for_timeout(3200)
    v = J(page, "window.__JIU3D__.v568()")
    en = v['enemies']
    page.screenshot(path=f'{RAW}/b_battle_900.png')
    l0 = v['lumen']
    r = J(page, "window.__JIU3D__.debugSpawnKill('orc')")
    page.wait_for_timeout(200)
    v2 = J(page, "window.__JIU3D__.v568()")
    ok('B05 관문길 몬스터 스폰·전투 (900×432) — %d마리 Lv.10~15 · 전부 walk_mask=1 · orc 처치 루멘 +%d' % (len(en), v2['lumen'] - l0),
       len(en) >= 2 and all(10 <= e['lv'] <= 15 for e in en) and all(e['mask'] == 1 for e in en) and r and r.get('gained', 0) > 0 and v2['lumen'] > l0,
       {'n': len(en), 'sample': en[:4], 'lumen': [l0, v2['lumen']]})
    J(page, "window.__JIU3D__.debugNoSpawn(true)")
    page.wait_for_timeout(200)

    # ── P1 왕복 (관문길 → 섬) ──
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    prevp = last_started(page)
    J(page, "window.__JIU3D__.debugHighwayPortal('to_island')")
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prevp, timeout=4000)
    fade_after(page, prevp); page.wait_for_timeout(250)
    v = J(page, "window.__JIU3D__.v568()")
    ok('B06 900×432 P1 나룻배 왕복 — 관문길→태초의 섬 100 루멘(500→400) · 페이드 0.4초(400/400) · 부두 도착',
       v['map'] == 'island' and v['lumen'] == 400 and v['boat']['dir'] == 'highway->island' and v['boat']['fare'] == 100 and v['fade']['inMs'] == 400 and v['fade']['outMs'] == 400 and v['fade']['done'],
       {'map': v['map'], 'lumen': v['lumen'], 'boat': v['boat'], 'fade': {k: v['fade'][k] for k in ('from', 'to', 'reason', 'done')}})
    page.wait_for_timeout(300)

    # ── 월드맵 900×432 ──
    J(page, "window.__JIU3D__.debugOpenWorldMap()"); page.wait_for_timeout(220)
    J(page, "window.__JIU3D__.debugSelectWorldRegion(10)"); page.wait_for_timeout(320)
    wm = J(page, "window.__JIU3D__.debugWorldMapPins()")
    box = J(page, "(()=>{const q=document.querySelector('#worldMapModal .wm-box').getBoundingClientRect(); const zs=Array.from(document.querySelectorAll('#wmZonePanel button')).map(b=>{const r=b.getBoundingClientRect(); return {id:b.dataset.wmZone,x:+r.x.toFixed(1),y:+r.y.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1),right:+r.right.toFixed(1),bottom:+r.bottom.toFixed(1)}}); return {x:+q.x.toFixed(1),y:+q.y.toFixed(1),w:+q.width.toFixed(1),h:+q.height.toFixed(1),right:+q.right.toFixed(1),bottom:+q.bottom.toFixed(1),zones:zs};})()")
    page.screenshot(path=f'{RAW}/b_worldmap_900.png')
    p10 = [p for p in wm['pins'] if p['region'] == '10']
    R['data']['wm900'] = {'pin10': p10, 'zonePanel': wm['zonePanel'], 'box': box}
    ok('B07 900×432 월드맵 — 관문길 핀(10) open · 구역 5버튼 전부 모달 박스·화면(900×432) 안 · 겹침/넘침 0',
       len(p10) == 1 and len(wm['zonePanel']) == 5 and len(box['zones']) == 5
       and all(z['x'] >= box['x'] - 1 and z['right'] <= box['right'] + 1 and z['bottom'] <= box['bottom'] + 1 and z['bottom'] <= H and z['x'] >= 0 for z in box['zones'])
       and box['bottom'] <= H + 1 and box['right'] <= W + 1,
       {'pin10': p10, 'box': box})
    J(page, "window.__JIU3D__.debugCloseWorldMap()")

    # ── 주문서 워프 (섬 → 관문길) ──
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    J(page, "window.__JIU3D__.debugGiveTeleScroll(1)")
    r = json.loads(J(page, "JSON.stringify(window.__JIU3D__.worldMapGoZone('hw_bridge'))"))
    page.wait_for_timeout(600)
    tp1 = J(page, "window.__JIU3D__.teleportInfo()")
    page.wait_for_timeout(1400)
    v = J(page, "window.__JIU3D__.v568()")
    ok('B08 900×432 순간이동 주문서 — 섬→관문길 1장(1→0) · 텔레포트 VFX 유지 · 500 루멘 가격 · 관문길 도착',
       r.get('ok') is True and r.get('mode') == 'warp' and r.get('targetMap') == 'highway' and v['scrolls'] == 0 and v['map'] == 'highway' and (tp1['teleFx'] + tp1['runeFx']) > 0 and v['scrollPrice'] == 500,
       {'result': r, 'scrolls': v['scrolls'], 'map': v['map'], 'teleFx': tp1['teleFx'], 'runeFx': tp1['runeFx'], 'price': v['scrollPrice']})

    # ── 최종 ──
    pl = J(page, "Promise.all(['karina','morgana'].map(k => new Promise(res => { const im = new Image(); im.onload = () => res({k, w: im.naturalWidth, h: im.naturalHeight}); im.onerror = () => res({k, w: 0, h: 0}); im.src = 'assets/portraits/' + k + '.webp?t=' + Date.now(); })))")
    vf = J(page, "window.__JIU3D__.v568()")
    R['data']['final900'] = {'map': vf['map'], 'errN': vf['errN'], 'errs': vf['errs'], 'loopErrN': vf['loopErrN'], 'emojiBody': vf['emojiBody'], 'saveKeys': vf['saveKeys'], 'portraits': pl}
    ok('B09 900×432 최종 — error 0 · pageerror 0 · console error 0 · 404 0 · 이모지 0 · 새 키 0 · 초상화 2장 400×400',
       vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0
       and set(vf['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}) and all(x['w'] == 400 and x['h'] == 400 for x in pl) and vf['map'] == 'highway',
       {'errN': vf['errN'], 'errs': vf['errs'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys'], 'portraits': pl})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('B RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
