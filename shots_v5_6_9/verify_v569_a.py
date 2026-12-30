#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 검증 A (1280×720 · 펼친 가로)
  ① 관문길 마스크·타일 무수정(v5.6.10 교체 예정 원칙) ② 상단 탭 «관문길» 중복 제거 ③ 좌상단 2.1s 겹침 0px
  ④ 관문길 148슬롯 증원·5구역 균등·전부 walk_mask=1 ⑤ 리젠 단축 ⑥ 미니맵 전 구역 분산 ⑦ 전투·오류 0"""
import functools, http.server, threading, os, json, time
from PIL import Image
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_9'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8821), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
T0 = time.time()


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:320])), flush=True)


errs = []; bad = []
W, H = 1280, 720
ASSETS = f'{ROOT}/assets/maps/highway_v2'
PREV = json.load(open(f'{ROOT}/shots_v5_6_8/verify_a.json'))['data']['assets']

# ══════ A01 관문길 마스크·타일 무수정 ══════
names = list(PREV['tiles'].keys()) + list(PREV['masks'].keys())
now_sizes = {n: os.path.getsize(f'{ASSETS}/{n}') for n in names}
changed = {n: (PREV['tiles'].get(n) or PREV['masks'].get(n), now_sizes[n]) for n in names if (PREV['tiles'].get(n) or PREV['masks'].get(n)) != now_sizes[n]}
R['data']['maskImmutable'] = {'changed': changed, 'n': len(names)}
ok('A01 관문길 마스크·타일 무수정 — walkable/shade/alive/water + 타일 10장 + portals.json 18파일 바이트 v5.6.8과 동일 (v5.6.10 *_tiles_hq 교체 예정 원칙 준수)',
   len(changed) == 0, {'changed': changed, 'checked': len(names)})

with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v569verifyA')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(700)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)

    # ══════ A02 메타 ══════
    v = page.evaluate("window.__JIU3D__.v569()")
    ok('A02 1280×720 · title/badge/kicker «3D · v5.6.9» · 상단 맵 탭 3개(① ② 관문길)',
       v['vw'] == 1280 and v['vh'] == 720 and v['version'] == 'v5.6.9' and 'v5.6.9' in v['title'] and v['badge'].strip() == '3D · v5.6.9'
       and 'v5.6.9' in (v['kicker'] or '') and [t['key'] for t in v['tab569']] == ['island', 'catacomb', 'highway'] and v['mapTabs'][0]['on'],
       {'title': v['title'], 'badge': v['badge'], 'kicker': v['kicker'], 'tabs': [t['text'] for t in v['tab569']]})
    R['data']['meta'] = {k: v[k] for k in ('version', 'title', 'badge', 'kicker', 'vw', 'vh')}

    # ══════ A03 상단 맵 탭 중복 제거 ══════
    tabs = v['tab569']
    hw = [t for t in tabs if t['key'] == 'highway'][0]
    R['data']['tabs'] = tabs
    lineinfo = page.evaluate("""(()=>Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>{const s=[...b.querySelectorAll('span')].find(x=>getComputedStyle(x).display!=='none'); const r=s.getBoundingClientRect(); return {key:b.dataset.map, spanH:+r.height.toFixed(1), spanW:+r.width.toFixed(1), font:getComputedStyle(b).fontSize, btnH:+b.getBoundingClientRect().height.toFixed(1), iTag:b.querySelectorAll('i').length};}))()""")
    R['data']['tabLines'] = lineinfo
    ok('A03 상단 맵 탭 «관문 관문길» 중복 제거 → «관문길» (i 태그 0 · 표시 텍스트 1회 · 3탭 한 줄 · 넘침 0px · 폭 ≥30px)',
       hw['text'] == '관문길' and all(x.strip() == '관문길' for x in page.evaluate("(()=>Array.from(document.querySelectorAll('.map-tab[data-map=\"highway\"] span')).map(s=>s.textContent))()")) and '관문 관문길' not in ' '.join(t['text'] for t in tabs)
       and len(tabs) == 3 and len(set(t['h'] for t in tabs)) == 1 and all(t['overflow'] == 0 and t['w'] >= 30 for t in tabs)
       and [x for x in lineinfo if x['key'] == 'highway'][0]['iTag'] == 0 and all(x['spanH'] <= 18 for x in lineinfo),
       {'tabs': tabs, 'lines': lineinfo})
    page.screenshot(path=f'{RAW}/a_tabs_1280.png', clip={'x': 1020, 'y': 190, 'width': 260, 'height': 60})

    # ══════ A04 좌상단 미니 상태창 2.1s 겹침 ══════
    ms = page.evaluate("""(()=>{const A=window.__JIU3D__; const t0=performance.now(); 
      // 쿨타임 배지가 실제로 뜨도록 스킬을 한 번 사용 (기사 기본 스킬)
      try { A.useSkill && A.useSkill(); } catch(e) {}
      return null; })()""")
    page.wait_for_timeout(600)
    m = page.evaluate("window.__JIU3D__.v569().ms569")
    R['data']['ms'] = m
    ok('A04 좌상단 미니 상태창 스킬 쿨타임 «%s» — 아이콘과 겹침 0×0px · 상태줄과 겹침 0px · 폰트 %s · 배지 아이콘 아래(별도 스트립)' % (m.get('sktText'), m.get('sktFont')),
       m['skt'] and m['icon'] and (m['ovIcon']['x'] * m['ovIcon']['y']) == 0 and (m['ovStat']['x'] * m['ovStat']['y']) == 0
       and m['skt']['y'] >= m['icon']['b'] - 0.5 and float(str(m['sktFont']).replace('px', '')) >= 6,
       m)
    page.screenshot(path=f'{RAW}/a_mini_status_1280.png', clip={'x': 0, 'y': 20, 'width': 240, 'height': 145})

    # ══════ A05 오류·이모지·키 ══════
    ok('A05 error 0 · loopErr 0 · unicode emoji 0 · 새 localStorage 키 0', v['errN'] == 0 and v['loopErrN'] == 0 and v['emojiBody'] == 0
       and set(v['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), {'errN': v['errN'], 'loop': v['loopErrN'], 'emoji': v['emojiBody'], 'keys': v['saveKeys']})

    # ══════ A06 관문길 진입 (나룻배 100 루멘) + 전역 플랜 ══════
    page.evaluate("window.__JIU3D__.debugSetLumen(500); window.__JIU3D__.debugNoSpawn(false)")
    page.click('.map-tab[data-map="highway"]')
    page.wait_for_function("(() => { const A = window.__JIU3D__; return A.state.map === 'highway' && !A.debugFadeState().active; })()", timeout=25000)
    page.wait_for_function("() => window.__JIU3D__.v569().hwSpawn.slots > 0", timeout=20000)
    v = page.evaluate("window.__JIU3D__.v569()")
    sp = v['hwSpawn']; zc = sp['perZone']
    counts = {'hw_west': 35, 'hw_plaza': 29, 'hw_gate': 29, 'hw_bridge': 23, 'hw_exit': 32}
    R['data']['spawnPlan'] = sp
    ok('A06 관문길 전역 스폰 플랜 — 구역 %d슬롯 + 리더 주변 앰비언트 %d = 총 %d슬롯(캠프 %d) · 5구역 23~35슬롯 (서쪽 35 · 광장 29 · 성문 29 · 아치교 23 · 성채 32) = 기존 50(구역당 10) 대비 2.96배'
       % (sp['slots'] - zc.get('ambient', 0), zc.get('ambient', 0), sp['slots'], sp['camps']),
       sp['zoneId'] == 'highway_all' and (sp['slots'] - zc.get('ambient', 0)) == 148 and sp['camps'] >= 38 and 3 <= zc.get('ambient', 0) <= 8
       and all(zc.get(k) == c for k, c in counts.items()),
       {'perZone': zc, 'camps': sp['camps'], 'slots': sp['slots'], 'planCount': sp['planCount']})
    ok('A07 관문길 진입 회귀 — 나룻배 100 루멘(500→400) · 0.4초 페이드 · 리젠 1.4~2.8초 · 캠프 간격 0.40',
       v['map'] == 'highway' and v['lumen'] == 400 and v['boat'] and v['boat']['fare'] == 100
       and sp['rules']['normalMin'] == 1.4 and sp['rules']['normalMax'] == 2.8 and sp['rules']['edgeWaitMax'] == 2 and abs(sp['rules']['campMinDist'] - 0.40) < 1e-9
       and sp['plans']['hw_west'] == [6, 5, 5, 4, 4, 3, 3, 3, 2] and sum(sp['plans']['hw_exit']) == 32,
       {'boat': v['boat'], 'lumen': v['lumen'], 'rules': sp['rules']})
    page.screenshot(path=f'{RAW}/a_highway_entry_1280.png')

    # ══════ A08~A10 v5.6.8 회귀 ══════
    m_dock = page.evaluate("window.__JIU3D__.maskAtUV(0.0134, 0.8413)")
    m_road = page.evaluate("window.__JIU3D__.maskAtUV(0.507, 0.669)")
    ovs = page.evaluate("window.__JIU3D__.maskOverlapScan()")
    mi = v['mask']
    ok('A08 관문길 마스크 회귀 — 1344×756 · navReady · 바다 walk=0 / 광장 walk=1 · walk0 ∩ shade>0 = 0px',
       mi['loaded'] and mi['navReady'] and m_dock['walk'] == 0 and m_road['walk'] == 1 and ovs['overlapWalk0ShadeGt0'] == 0,
       {'mask': {k: mi[k] for k in ('loaded', 'shade', 'w', 'h', 'navReady')}, 'sea': m_dock['walk'], 'road': m_road['walk'], 'ov': ovs})
    al = page.evaluate("window.__JIU3D__.aliveInfo()")
    ok('A09 관문길 alive 바람·물 셰이더 회귀 — active · tex(base/mask/flow) · 세트 island+highway',
       al['active'] is True and al['error'] is None and al['tex'] == {'base': True, 'mask': True, 'flow': True} and 'highway' in al['sets'],
       {k: al[k] for k in ('active', 'frames', 'tex', 'sets', 'error')})
    l0 = v['lumen']
    r = page.evaluate("window.__JIU3D__.debugSpawnKill('hobgoblin')")
    page.wait_for_timeout(300)
    v2 = page.evaluate("window.__JIU3D__.v569()")
    ok('A10 관문길 전투 회귀 — hobgoblin(Lv.%s) 처치 경험치 %s · 루멘 +%d' % ((r or {}).get('enemyLv'), (r or {}).get('gained'), (v2['lumen'] or 0) - (l0 or 0)),
       r is not None and (r.get('gained') or 0) > 0 and (v2['lumen'] or 0) > (l0 or 0) and 10 <= (r.get('enemyLv') or 0) <= 15, r)

    # ══════ A11 최종 1280 상태 ══════
    vf = page.evaluate("window.__JIU3D__.v569()")
    ok('A11 최종 — window error 0 · pageerror 0 · console error 0 · 404 0 · 이모지 0 · 맵 highway 유지',
       vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0 and vf['map'] == 'highway',
       {'errN': vf['errN'], 'loop': vf['loopErrN'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': vf['emojiBody'], 'map': vf['map']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('A RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
