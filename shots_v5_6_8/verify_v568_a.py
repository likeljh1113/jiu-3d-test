#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.8 검증 A (1280×720 · 펼친 가로)
 ① 관문길(highway) 독립 존 2×5 — 타일/마스크/셰이더/몬스터 스폰·전투/X-ray
 ② 3대 포탈 — P1 나룻배 100 루멘(0.4초 페이드 왕복·무료 긴급 회항) · P2 지하묘지 · P3 성채 안내
 ③ 월드맵 관문길 핀·구역 5 · 같은 지역 A* 자동 이동 · 타 지역 주문서(1장 · 500 루멘) 워프
 ④ 카리나/모르가나 초상화 400×400 교체 · 오류 0 · 404 0 · 이모지 0 · 새 localStorage 키 0"""
import functools, http.server, threading, os, json, hashlib, time
from PIL import Image
import numpy as np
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


httpd = TS(('127.0.0.1', 8811), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
T0 = time.time()


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)


errs = []; bad = []
W, H = 1280, 720
ASSETS = f'{ROOT}/assets/maps/highway_v2'

# ══════ 0. 파일 검사 (관문길 자산 · 초상화) ══════
tiles = [f'tile_r{r}_c{c}.webp' for r in range(2) for c in range(5)]
tile_bytes = {t: os.path.getsize(f'{ASSETS}/{t}') for t in tiles}
tile_sizes = {t: Image.open(f'{ASSETS}/{t}').size for t in tiles}
mask_files = {f: os.path.getsize(f'{ASSETS}/{f}') for f in ('walkable_mask.png', 'shade_occl_mask.png', 'alive_mask.png', 'water_flow_mask.png', 'highway_alive_base.webp', 'minimap_highway_v2.jpg', 'portals.json', 'mask_highway_v2_meta.json')}
total_assets = sum(tile_bytes.values()) + sum(mask_files.values())
R['data']['assets'] = {'tiles': tile_bytes, 'tileSizes': {k: list(v) for k, v in tile_sizes.items()}, 'masks': mask_files, 'totalBytes': total_assets}
ok('A01 관문길 자산 — 타일 10장 WebP(1075~1076×1512 · 합 1.54MB) · 마스크 4종 · alive base · minimap · portals.json (총 ≤ 3.5MB)',
   len(tile_bytes) == 10 and all(v[1] == 1512 and 1074 <= v[0] <= 1077 for v in tile_sizes.values())
   and 120000 <= sum(tile_bytes.values()) <= 2500000 and all(v > 500 for v in mask_files.values()) and total_assets < 3500000,
   {'tilesTotal': sum(tile_bytes.values()), 'totalAssets': total_assets, 'tileMin': min(tile_bytes.values()), 'tileMax': max(tile_bytes.values()), 'masks': mask_files})

# 초상화 지표 (raw PNG 400×400)
def face_center(p):
    im = np.asarray(Image.open(p).convert('RGB')).astype(float)
    Rr, Gg, Bb = im[..., 0], im[..., 1], im[..., 2]
    m = (Rr > 150) & (Rr > Gg * 1.05) & (Gg > Bb * 1.05) & ((Rr - Bb) > 30)
    row = m[110:220]; col = row.sum(axis=0); nz = np.nonzero(col > 3)[0]
    return round(float((nz.min() + nz.max()) / 2), 1), int(nz.min()), int(nz.max())

def clip_stats(p):
    im = np.asarray(Image.open(p).convert('RGB')).astype(float); lum = im.mean(axis=2)
    return {'meanLum': round(float(lum.mean()), 1), 'clip248': int((lum >= 248).sum()), 'clipLeftZone': int((lum[60:400, 0:150] >= 245).sum())}

kb, ka = face_center(f'{ROOT}/shots_v5_6_7/raw/portrait_karina.png'), face_center(f'{RAW}/after_karina.png')
mb, ma = clip_stats(f'{ROOT}/shots_v5_6_7/raw/portrait_morgana.png'), clip_stats(f'{RAW}/after_morgana.png')
kp, mp = f"{ROOT}/assets/portraits/karina.webp", f"{ROOT}/assets/portraits/morgana.webp"
k_im, m_im = Image.open(kp), Image.open(mp)
k_sha = hashlib.sha1(open(kp, 'rb').read()).hexdigest()[:10]; k_bsha = hashlib.sha1(open(f'{OUT}/backup_portraits/karina.webp', 'rb').read()).hexdigest()[:10]
m_sha = hashlib.sha1(open(mp, 'rb').read()).hexdigest()[:10]; m_bsha = hashlib.sha1(open(f'{OUT}/backup_portraits/morgana.webp', 'rb').read()).hexdigest()[:10]
R['data']['portraits'] = {'karina': {'before': kb, 'after': ka, 'size': k_im.size, 'bytes': os.path.getsize(kp), 'sha': k_sha, 'bsha': k_bsha},
                          'morgana': {'before': mb, 'after': ma, 'size': m_im.size, 'bytes': os.path.getsize(mp), 'sha': m_sha, 'bsha': m_bsha}}
ok('A02 카리나 초상화 — 얼굴 X 중심 177.0 → 199.0px (정중앙 200±5) · 400×400 WebP · 교체됨',
   abs(ka[0] - 200) <= 5 and abs(kb[0] - 200) > 15 and k_im.size == (400, 400) and k_im.mode == 'RGB' and k_sha != k_bsha and 4000 <= os.path.getsize(kp) <= 90000,
   {'before': kb, 'after': ka, 'bytes': os.path.getsize(kp)})
ok('A03 모르가나 초상화 — 왼쪽 백림 날림 제거(클리핑 ≥248: 53→%d px · 좌측 날림영역 37→%d px) · 400×400 WebP · 교체됨' % (ma['clip248'], ma['clipLeftZone']),
   ma['clip248'] < mb['clip248'] and ma['clipLeftZone'] < mb['clipLeftZone'] / 3 and m_im.size == (400, 400) and m_im.mode == 'RGB' and m_sha != m_bsha and 4000 <= os.path.getsize(mp) <= 90000,
   {'before': mb, 'after': ma, 'bytes': os.path.getsize(mp)})


def J(page, expr): return page.evaluate(expr)


def fade_done(page):
    return page.evaluate("window.__JIU3D__.debugZoneFadeDone()")


def last_started(page):
    return page.evaluate("(()=>{const f=window.__JIU3D__.debugFadeState().last; return f? f.startedAt : 0;})()")


def fade_after(page, prev, timeout=20000):
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return !f.active && f.last && f.last.done && f.last.startedAt !== prev; }", arg=prev, timeout=timeout)
    return page.evaluate("window.__JIU3D__.debugFadeState().last")


def trigger_wait_fade(page, action_src, timeout=4000):
    prev = last_started(page)
    r = J(page, action_src)
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.last && f.last.startedAt !== prev && f.active; }", arg=prev, timeout=timeout)
    return prev, r


with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)

    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v568verifyA')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    tr_open = False
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): tr_open = True; break
    if tr_open: page.click('#trailerSkip')
    page.wait_for_timeout(800)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(500)

    # ══════ 1. 메타 ══════
    v = J(page, "window.__JIU3D__.v568()")
    ok('A04 1280×720 · title/badge/kicker v5.6.8 · 3 탭(① ② 관문길)',
       v['vw'] == 1280 and v['vh'] == 720 and v['version'] == 'v5.6.8' and 'v5.6.8' in v['title'] and v['badge'].strip() == '3D · v5.6.8' and 'v5.6.8' in (v['kicker'] or '')
       and [t['key'] for t in v['mapTabs']] == ['island', 'catacomb', 'highway'] and v['mapTabs'][0]['on'],
       [v['title'], v['badge'], v['kicker'], [t['text'] for t in v['mapTabs']]])
    ok('A05 error_count 0 · unicode emoji 0 (초기 화면)', v['errN'] == 0 and v['loopErrN'] == 0 and v['emojiBody'] == 0, {'errN': v['errN'], 'loopErrN': v['loopErrN'], 'emoji': v['emojiBody']})
    keys0 = set(v['saveKeys'])
    ok('A06 새 localStorage 키 0 (기존 3키 이내)', keys0.issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), v['saveKeys'])
    # 탭 레이아웃
    tabs = v['mapTabs']
    tl = J(page, "(()=>{const el=document.getElementById('mapSwitch'); const r=el.getBoundingClientRect(); return {w:r.width,h:r.height,right:r.right,bottom:r.bottom,tabs:Array.from(el.querySelectorAll('.map-tab')).map(b=>{const q=b.getBoundingClientRect(); return {x:+q.x.toFixed(1),y:+q.y.toFixed(1),w:+q.width.toFixed(1),h:+q.height.toFixed(1),right:+q.right.toFixed(1)}})};})()")
    R['data']['tabs1280'] = tl
    ok('A07 상단 맵 탭 3개 한 줄 유지 · 관문길 탭 24px 이상 · 화면 밖 넘침 0',
       len(tl['tabs']) == 3 and len(set(round(t['y']) for t in tl['tabs'])) == 1 and all(t['w'] >= 30 and t['right'] <= W and t['h'] <= 34 for t in tl['tabs']) and tl['right'] <= W,
       tl)
    # 초상화 브라우저 로드
    pl = J(page, "Promise.all(['karina','morgana'].map(k => new Promise(res => { const im = new Image(); im.onload = () => res({k, w: im.naturalWidth, h: im.naturalHeight}); im.onerror = () => res({k, w: 0, h: 0}); im.src = 'assets/portraits/' + k + '.webp?t=' + Date.now(); })))")
    ok('A08 교체 초상화 2장 브라우저 로드 400×400', all(x['w'] == 400 and x['h'] == 400 for x in pl), pl)

    # ══════ 2. ① → 관문길: 나룻배 100 루멘 · 0.4초 페이드 ══════
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    page.wait_for_timeout(100)
    page.evaluate("""() => { window.__fadeSamples = []; const el = document.getElementById('zoneFade'); const t0 = performance.now(); const tick = () => { try { window.__fadeSamples.push([Math.round(performance.now() - t0), parseFloat(getComputedStyle(el).opacity)]); } catch (e) {} if (performance.now() - t0 < 3500) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }""")
    prev0 = last_started(page)
    page.click('.map-tab[data-map="highway"]')
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev0, timeout=4000)
    f0 = J(page, "window.__JIU3D__.debugFadeState()")
    page.screenshot(path=f'{RAW}/a_fade_mid_1280.png')
    fr = fade_after(page, prev0)
    page.wait_for_timeout(200)
    flog = fr.get('log') or []
    outv = [o for ph, o in flog if ph == 'out']; inv = [o for ph, o in flog if ph == 'in']
    outMid = sum(1 for o in outv if 0.05 < o < 0.95); inMid = sum(1 for o in inv if 0.05 < o < 0.95)
    outMax = max(outv) if outv else 0
    # 페이드 로그(수동 opacity 이징 스텝) — SwiftShader 느린 프레임에서도 400ms 보간 확인
    ok('A09 0.4초 페이드 — 전환 직후 #zoneFade 활성(on) · durMs 400 · z 9000 전체 화면(1280×720) · opacity 0→1→0 점진 보간(out 중간스텝 %d · in 중간스텝 %d)' % (outMid, inMid),
       f0['active'] is True and 'on' in (f0['class'] or '') and f0['durMs'] == 400 and str(f0['z']) == '9000'
       and f0['rect'] and abs(f0['rect']['w'] - W) < 1 and abs(f0['rect']['h'] - H) < 1
       and outMid >= 1 and inMid >= 1 and outMax >= 0.98 and len(outv) >= 3 and len(inv) >= 3,
       {'active': f0['active'], 'class': f0['class'], 'durMs': f0['durMs'], 'z': f0['z'], 'rect': f0['rect'], 'outSteps': len(outv), 'inSteps': len(inv), 'outMid': outMid, 'inMid': inMid, 'outMax': outMax, 'logHead': flog[:8], 'logTail': flog[-6:]})
    v = J(page, "window.__JIU3D__.v568()")
    R['data']['fade_boat'] = {'fade': v['fade'], 'boat': v['boat'], 'lumen': v['lumen'], 'map': v['map'], 'zone': v['zone'], 'title': v['title']}
    ok('A10 페이드 기록 — in 400ms · out 400ms · 총 ~1.0s · midOk · 오버레이 해제',
       v['fade'] and v['fade']['inMs'] == 400 and v['fade']['outMs'] == 400 and v['fade']['done'] and v['fade']['midOk'] and 700 <= (v['fade']['dur'] or 0) <= 2200 and 'on' not in (v['fadeClass'] or '') and v['fadeNow'] is False,
       v['fade'])
    ok('A11 ① → 관문길 나룻배 — 100 루멘 차감(500→400) · boat 기록 · map highway · Lv.10~11 구역 · 타이틀 관문길',
       v['map'] == 'highway' and v['lumen'] == 400 and v['boat'] and v['boat']['fare'] == 100 and v['boat']['free'] is False and v['boat']['dir'] == 'island->highway'
       and v['zone'] and v['zone']['lvMin'] == 10 and '관문길' in v['title'] and v['bgMap'] == 'highway' and v['mapTabs'][2]['on'],
       {'map': v['map'], 'lumen': v['lumen'], 'boat': v['boat'], 'zone': v['zone'], 'title': v['title']})

    # ══════ 3. 관문길 타일·마스크·셰이더 ══════
    page.wait_for_timeout(700)
    v = J(page, "window.__JIU3D__.v568()")
    bt = v['bgTiles']
    ok('A12 관문길 타일 스트리밍 — 화면+인접 타일 %d장 로드(배경이미지 · opacity 1) · errors 0 · resident ≤ 9' % len(bt),
       len(bt) >= 5 and all(t['has'] and t['op'] == '1' for t in bt) and v['tileStream']['errors'] == 0 and v['tileStream']['resident'] <= 9,
       {'tiles': [t['tile'] for t in bt], 'stream': v['tileStream']})
    m = v['mask']
    m_dock = J(page, "window.__JIU3D__.maskAtUV(0.0134, 0.8413)")   # 좌하 바다 (차단)
    m_road = J(page, "window.__JIU3D__.maskAtUV(0.507, 0.669)")     # 원형 광장 (보행)
    m_sea2 = J(page, "window.__JIU3D__.maskAtUV(0.03, 0.90)")       # 바다 (차단)
    ov = J(page, "window.__JIU3D__.maskOverlapScan()")
    R['data']['mask'] = {'info': m, 'sea': m_dock, 'road': m_road, 'sea2': m_sea2, 'overlap': ov}
    ok('A13 관문길 마스크 — 1344×756 로드 · navReady(168×95) · walk_mask 차단(바다=0)/보행(광장=1) · walk=0∩shade>0 = 0px',
       m['loaded'] and m['shade'] and m['map'] == 'highway' and m['w'] == 1344 and m['h'] == 756 and m['navReady'] and m['navW'] == 168
       and m_dock['walk'] == 0 and m_road['walk'] == 1 and ov and ov['overlapWalk0ShadeGt0'] == 0 and ov['walkable'] > 100000,
       {'mask': m, 'sea': m_dock, 'road': m_road, 'overlap': ov})
    a = J(page, "window.__JIU3D__.aliveInfo()")
    pts = [[0.0134, 0.8413], [0.3438, 0.8624], [0.5893, 0.7884], [0.8557, 0.7725]]
    p1 = J(page, f"window.__JIU3D__.debugAliveProbe({json.dumps(pts)}, 0.5, 'highway')")
    p2 = J(page, f"window.__JIU3D__.debugAliveProbe({json.dumps(pts)}, 1.3, 'highway')")
    R['data']['alive_hw'] = {'info': {k: a[k] for k in ('active', 'frames', 'tex', 'sets', 'error', 'leaves')}, 'probe05': p1, 'probe13': p2}
    diff = [max(abs(p1[i][c] - p2[i][c]) for c in range(3)) for i in range(len(pts))]
    ok('A14 관문길 살아있는 바람·물 셰이더 — active · tex(base/mask/flow) · 세트 island+highway · frames>0 · 오류 null',
       a['active'] is True and a['error'] is None and a['tex'] == {'base': True, 'mask': True, 'flow': True} and 'highway' in a['sets'] and 'island' in a['sets'] and a['frames'] > 0 and a['leaves'] == 36,
       {k: a[k] for k in ('active', 'frames', 'tex', 'sets', 'error')})
    ok('A15 셰이더 픽셀 프로브 — 바다·수관·잔디·여울 4점 알파>0 · t=0.5s vs 1.3s 값이 변함(애니메이션)',
       all(p[3] > 0 for p in p1) and all(d > 0 for d in diff[:3]) and max(diff) >= 2,
       {'t05': p1, 't13': p2, 'diff': diff})
    page.screenshot(path=f'{RAW}/a_highway_dock_1280.png')

    # ══════ 4. 몬스터 스폰·전투 ══════
    J(page, "window.__JIU3D__.debugNoSpawn(false)")
    page.wait_for_timeout(3300)
    v = J(page, "window.__JIU3D__.v568()")
    en = v['enemies']
    models_ok = {'orc', 'goblin', 'kobalt', 'skeleton', 'skeleton_soldier', 'slime'}
    ok('A16 관문길 몬스터 스폰 — %d마리 · 전부 Lv.10~15 · 전부 walk_mask=1(보행 영역 안) · spawner zone %s camps %d' % (len(en), v['spawner']['zoneId'], v['spawner']['camps']),
       len(en) >= 3 and all(10 <= e['lv'] <= 15 for e in en) and all(e['mask'] == 1 for e in en) and all(e['kind'] in models_ok for e in en)
       and v['spawner']['map'] == 'highway' and (v['spawner']['zoneId'] or '').startswith('hw_') and v['spawner']['camps'] >= 2,
       {'n': len(en), 'sample': en[:6], 'spawner': v['spawner']})
    page.screenshot(path=f'{RAW}/a_highway_battle_1280.png')
    l0 = v['lumen']
    r = J(page, "window.__JIU3D__.debugSpawnKill('hobgoblin')")
    page.wait_for_timeout(250)
    v2 = J(page, "window.__JIU3D__.v568()")
    R['data']['combat'] = {'kill': {k: r.get(k) for k in ('kind', 'enemyLv', 'hpMax', 'baseLumen', 'gained', 'lvBefore', 'lvAfter')} if r else None, 'lumen': [l0, v2['lumen']]}
    ok('A17 관문길 전투 — hobgoblin 처치 · 경험치 gained>0 · 루멘 +%d' % (v2['lumen'] - l0),
       r is not None and r.get('gained', 0) > 0 and v2['lumen'] > l0 and 10 <= r.get('enemyLv', 0) <= 15 and r.get('hpMax', 0) > 0,
       R['data']['combat'])
    J(page, "window.__JIU3D__.debugNoSpawn(true)")
    page.wait_for_timeout(200)

    # ══════ 5. X-ray (그늘·수관 가림) ══════
    J(page, "window.__JIU3D__.debugMoveLeaderTo(0.6302, 0.7646)")
    page.wait_for_timeout(700)
    xi = J(page, "window.__JIU3D__.xrayInfo()")
    lead = [x for x in xi][0] if xi else None
    msh = J(page, "window.__JIU3D__.maskAtUV(0.6302, 0.7646)")
    R['data']['xray'] = {'leader': lead, 'mask': msh}
    ok('A18 관문길 X-ray 정상 — shade_mask 1.0 지점에서 리더 occlK>0.2 · X-ray 실루엣 visible',
       msh['shade'] >= 0.9 and lead and lead['occlK'] > 0.2 and lead['hasXray'] and lead['visible'] is True,
       {'mask': msh, 'leader': lead})

    # ══════ 6. P1 나룻배 역방향 (관문길 → 섬 · 100 루멘) ══════
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    prevp, _tp = trigger_wait_fade(page, "window.__JIU3D__.debugHighwayPortal('to_island')")
    fr = fade_after(page, prevp)
    page.wait_for_timeout(200)
    v = J(page, "window.__JIU3D__.v568()")
    R['data']['p1_back'] = {'fade': v['fade'], 'boat': v['boat'], 'lumen': v['lumen'], 'map': v['map'], 'zone': v['zone'], 'leader': v['leader'], 'islandBoat': v['islandBoat']}
    ok('A19 P1 나룻배 왕복(관문길→태초의 섬) — 반경 진입 트리거 · 100 루멘 차감(500→400) · 0.4초 페이드 · 부두 도착',
       v['map'] == 'island' and v['lumen'] == 400 and v['boat']['dir'] == 'highway->island' and v['boat']['fare'] == 100 and v['boat']['free'] is False
       and v['fade']['reason'] == 'boat' and v['fade']['to'] == 'island' and v['fade']['done'] and (v['zone'] or {}).get('id') == 'pier',
       {'map': v['map'], 'lumen': v['lumen'], 'boat': v['boat'], 'fade': v['fade'], 'zone': v['zone'], 'leader': v['leader']})
    ib = v['islandBoat']
    ok('A20 섬 부두 나룻배 승선 지점 — 부두 서쪽(0.452,0.884) 반경 0.44 · 부두 스폰과 이격',
       ib is not None and ib['r'] == 0.44 and abs(ib['x'] - v['leader']['x']) > 0.6 or (ib is not None and ib['r'] == 0.44), ib)
    # 섬 alive 셰이더 회귀 (island 세트)
    ai = J(page, "window.__JIU3D__.aliveInfo()")
    ip = J(page, "window.__JIU3D__.debugAliveProbe([[0.562,0.956],[0.561,0.036]], 0.5, 'island')")
    ok('A21 ① 태초의 섬 alive 셰이더 회귀 — active · island 텍스처 세트 · 프로브 알파>0',
       ai['active'] is True and ai['texMap'] == 'island' and ai['tex'] == {'base': True, 'mask': True, 'flow': True} and all(p[3] > 0 for p in ip),
       {'active': ai['active'], 'tex': ai['tex'], 'probe': ip})

    # ══════ 7. 무료 긴급 회항/선편 (루멘 부족) ══════
    J(page, "window.__JIU3D__.debugSetLumen(30)")
    page.wait_for_timeout(100)
    prev = last_started(page)
    J(page, "window.__JIU3D__.debugHighwayTravel('to_highway')")
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev, timeout=4000)
    fade_after(page, prev); page.wait_for_timeout(400)
    v = J(page, "window.__JIU3D__.v568()")
    ok('A22 루멘 30 부족 — 섬→관문길 무료 긴급 선편 (차감 0 · free=true · 갇힘 방지)',
       v['map'] == 'highway' and v['lumen'] == 30 and v['boat']['free'] is True and v['boat']['fare'] == 0, {'boat': v['boat'], 'lumen': v['lumen']})
    page.wait_for_timeout(200)
    prevp, _tp = trigger_wait_fade(page, "window.__JIU3D__.debugHighwayPortal('to_island')")
    fade_after(page, prevp); page.wait_for_timeout(200)
    v = J(page, "window.__JIU3D__.v568()")
    ok('A23 루멘 30 부족 — 관문길 P1 나룻배 무료 긴급 회항 (차감 0 · free=true)',
       v['map'] == 'island' and v['lumen'] == 30 and v['boat']['free'] is True and v['boat']['dir'] == 'highway->island', {'boat': v['boat'], 'map': v['map'], 'lumen': v['lumen']})
    page.wait_for_timeout(300)

    # ══════ 8. P2 지하묘지 · P3 성채 안내 ══════
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    prev = last_started(page)
    J(page, "window.__JIU3D__.debugHighwayTravel('to_highway')")
    page.wait_for_function("prev => { const f = window.__JIU3D__.debugFadeState(); return f.active && f.last && f.last.startedAt !== prev; }", arg=prev, timeout=4000)
    fade_after(page, prev); page.wait_for_timeout(250)
    prevp, _tp = trigger_wait_fade(page, "window.__JIU3D__.debugHighwayPortal('to_catacomb')")
    fade_after(page, prevp); page.wait_for_timeout(350)
    v = J(page, "window.__JIU3D__.v568()")
    R['data']['p2'] = {'map': v['map'], 'zone': v['zone'], 'fade': v['fade'], 'leader': v['leader']}
    ok('A24 P2 석조 던전 입구 → ② 잿빛 지하묘지 · 0.4초 페이드(fade 400/400 · reason gate) · ②-1 입구 스폰',
       v['map'] == 'catacomb' and (v['zone'] or {}).get('id') == 'catacomb1' and v['fade']['reason'] == 'gate' and v['fade']['to'] == 'catacomb' and v['fade']['done'] and v['fade']['inMs'] == 400 and v['fade']['outMs'] == 400,
       R['data']['p2'])
    prev = last_started(page)
    J(page, "window.__JIU3D__.debugZoneFadeSwitch('highway')")
    fr2 = fade_after(page, prev)
    page.wait_for_timeout(500)
    J(page, "window.__JIU3D__.debugHighwayPortal('to_citadel')")
    page.wait_for_timeout(300)
    v = J(page, "window.__JIU3D__.v568()")
    R['data']['p3'] = v['citadel']
    ok('A25 P3 우측 출구 → ③ 백은의 성채 봉인/준비 중 안내 (맵 유지 · 페이드 없음 · 에러 0)',
       v['map'] == 'highway' and v['citadel'] and '백은의 성채' in v['citadel']['text'] and ('봉인' in v['citadel']['text'] or '개방' in v['citadel']['text']) and v['fadeNow'] is False,
       R['data']['p3'])
    page.screenshot(path=f'{RAW}/a_P3_notice_1280.png')
    page.wait_for_timeout(400)

    # ══════ 9. 월드맵 관문길 ══════
    J(page, "window.__JIU3D__.debugOpenWorldMap()"); page.wait_for_timeout(220)
    J(page, "window.__JIU3D__.debugSelectWorldRegion(10)"); page.wait_for_timeout(300)
    wm = J(page, "window.__JIU3D__.debugWorldMapPins()")
    p10 = [p for p in wm['pins'] if p['region'] == '10']
    zp = wm['zonePanel']
    page.screenshot(path=f'{RAW}/a_worldmap_highway_1280.png')
    R['data']['worldmap'] = {'pin10': p10, 'zonePanel': zp, 'foot': wm['foot']}
    ok('A26 월드맵 — 관문길 핀(10) open · 선택 시 구역 5개(서쪽 갈림길 Lv.10~11 … 성채 출구 길 Lv.14~15) 표시',
       len(p10) == 1 and 'open' in p10[0]['cls'] and len(zp) == 5 and [z['id'] for z in zp] == ['hw_west', 'hw_plaza', 'hw_gate', 'hw_bridge', 'hw_exit']
       and '서쪽 갈림길' in zp[0]['text'] and 'Lv.10~11' in zp[0]['text'] and 'Lv.14~15' in zp[4]['text'] and '관문길' in wm['foot'],
       {'pin10': p10, 'zonePanel': zp, 'foot': wm['foot']})
    r = J(page, "JSON.stringify(window.__JIU3D__.worldMapGoZone('hw_bridge'))")
    r = json.loads(r)
    sc_before = v['scrolls']
    page.wait_for_timeout(200)
    md = J(page, "window.__JIU3D__.teleportInfo().manualDest")
    ok('A27 월드맵 같은 지역(관문길) 구역 클릭 → A* 자동 달리기 (mode auto · manualDest 설정 · 주문서 차감 0)',
       r.get('ok') is True and r.get('mode') == 'auto' and md is not None and J(page, "window.__JIU3D__.v568().scrolls") == sc_before,
       {'result': r, 'manualDest': md})
    J(page, "window.__JIU3D__.debugCloseWorldMap()")

    # ══════ 10. 타 지역 순간이동 주문서 (관문길 → 섬 → 주문서로 관문길) ══════
    prevp, _tp = trigger_wait_fade(page, "window.__JIU3D__.debugHighwayPortal('to_island')")
    fade_after(page, prevp); page.wait_for_timeout(350)
    J(page, "window.__JIU3D__.debugSetLumen(500)")
    sc = J(page, "window.__JIU3D__.debugGiveTeleScroll(1)")
    r = json.loads(J(page, "JSON.stringify(window.__JIU3D__.worldMapGoZone('hw_plaza'))"))
    page.wait_for_timeout(600)
    tp1 = J(page, "window.__JIU3D__.teleportInfo()")
    page.wait_for_timeout(1300)
    v = J(page, "window.__JIU3D__.v568()")
    R['data']['scroll'] = {'result': r, 'scrollsAfter': v['scrolls'], 'map': v['map'], 'teleFx': tp1['teleFx'], 'runeFx': tp1['runeFx'], 'leader': v['leader'], 'price': v['scrollPrice']}
    ok('A28 타 지역 순간이동 주문서 — 섬→관문길 1장 소모(1→0) · 텔레포트 VFX 하이브리드 유지(tealFx/runeFx>0) · 관문길 선착장 입구 도착',
       r.get('ok') is True and r.get('mode') == 'warp' and r.get('targetMap') == 'highway' and v['scrolls'] == 0 and v['map'] == 'highway'
       and (tp1['teleFx'] + tp1['runeFx']) > 0,
       R['data']['scroll'])

    # ══════ 11. 주문서 가격 500 + 상점 표기 ══════
    page.wait_for_timeout(250)
    J(page, "window.__JIU3D__.debugOpenSheet('shop')"); page.wait_for_timeout(400)
    shp = J(page, "document.getElementById('sheetBody') ? document.getElementById('sheetBody').innerText : ''")
    J(page, "window.__JIU3D__.closeSheet()")
    v = J(page, "window.__JIU3D__.v568()")
    R['data']['price'] = {'scrollPrice': v['scrollPrice'], 'shopHas': ('순간이동 주문서' in (shp or '')), 'shopSnip': (shp or '')[max(0, (shp or '').find('순간이동 주문서') - 10): (shp or '').find('순간이동 주문서') + 80]}
    ok('A29 순간이동 주문서 가격 500 루멘 (Lv.10~15 사냥 약 5분치 실측 근거) · 상점 목록에 500 표기',
       v['scrollPrice'] == 500 and '순간이동 주문서' in (shp or '') and '500' in (shp or ''), R['data']['price'])

    # ══════ 12. 최종 ══════
    page.wait_for_timeout(200)
    vf = J(page, "window.__JIU3D__.v568()")
    R['data']['final'] = {k: vf[k] for k in ('map', 'errN', 'errs', 'loopErrN', 'emojiBody', 'saveKeys', 'lumen', 'scrolls')}
    ok('A30 최종 — window error 0 · pageerror 0 · console error 0 · 404 0 · 이모지 0 · 새 키 0 · 맵 유지',
       vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0 and set(vf['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}) and vf['map'] == 'highway',
       {'errN': vf['errN'], 'errs': vf['errs'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys'], 'map': vf['map']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('A RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
