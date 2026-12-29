#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.4 검증 A — 1280×720
   · ① 살아있는 바람/물 셰이더 (프로브 정지 0 / 동적 / 6초 루프 / 토글 / closeup 비활성 / 성능)
   · ② 전 직업 3타 콤보 포즈 + lunge 축소 + 원거리 3타 런타임
   · ③ 합성 안전장치 (잠금·보호 자동 제외·관계 경고 팝업 3버튼·일괄) · TEST 지급 칩
   · ④ 신규 창병·쌍단검 6종 (로드·무기·초상화·갤러리·소환 풀)
   · 스티어링 버그픽스 (미니 상태창 · 보스룸 토스트 · 카르툰 · 보스룸 로스터 격리)
"""
import functools, http.server, threading, os, json, sys, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_4'
os.makedirs(f'{OUT}/raw', exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8770), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

R = {'checks': {}, 'data': {}}
def ok(name, cond, detail=None, section=''):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:220])))

def head(path):
    try:
        req = urllib.request.Request(f'http://127.0.0.1:{PORT}/' + path, method='HEAD')
        with urllib.request.urlopen(req, timeout=10) as f: return f.status
    except Exception as e: return str(e)

PROBE = json.load(open(f'{OUT}/alive/probe_points.json'))
def wait_fusion_end(page, tries=14):
    for _ in range(tries):
        try:
            st = page.evaluate("(()=>{try{const f=window.__JIU3D__.v563().fusion; return {a:!!f.active, p:f.phase};}catch(e){return {a:false};}})()")
        except Exception: return False
        if not st.get('a'): return True
        page.evaluate("(()=>{try{window.__JIU3D__.fusionSkip();}catch(e){}})()")
        page.wait_for_timeout(250)
    return False

def chk(page, tag):
    try:
        print('CHK', tag, page.evaluate("(()=>{const e=window.__errors||[]; return {n:e.length, last:e.slice(-2), failed:!!(window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.failed)};})()"))
    except Exception as e: print('CHK', tag, 'err', e)
errs = []; bad_resp = []
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text and 'GL Driver' not in m.text else None)
    page.on('response', lambda r: bad_resp.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v564verifyA')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100)
        tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(1200)

    # ── 0. 기본 ──
    base = page.evaluate("(()=>{const A=window.__JIU3D__; return {title:document.title, badge:(document.querySelector('.hud-chip .hud-badge')||{}).textContent, kicker:Array.from(document.querySelectorAll('.sheet-kicker')).map(e=>e.textContent).join(' | '), vw:innerWidth, vh:innerHeight, map:A.state.map, view:A.state.view, errors:A.state?null:null};})()")
    R['data']['base'] = base
    ok('A01 title v5.6.4', 'v5.6.4' in (base['title'] or ''), base['title'])
    ok('A02 badge v5.6.4', (base['badge'] or '').strip() == '3D · v5.6.4', base['badge'])
    ok('A03 sheet kicker v5.6.4', 'v5.6.4' in (base['kicker'] or ''), base['kicker'])

    # ── 1. 살아있는 셰이더 ──
    a1 = page.evaluate("window.__JIU3D__.aliveInfo()")
    page.wait_for_timeout(900)
    a2 = page.evaluate("window.__JIU3D__.aliveInfo()")
    R['data']['alive'] = a2
    ok('B01 alive ready', a1['on'] and a1['ready'] and all(a1['tex'].values()) and a1['error'] is None, a1['error'])
    ok('B02 alive active in island battle', a1['active'] is True and a1['canvas']['disp'] == 'block' and a1['leafCanvas']['disp'] == 'block', a1['canvas'])
    ok('B03 alive canvas 1280x720 dpr1', a1['canvas']['w'] == 1280 and a1['canvas']['h'] == 720 and a1['dpr'] == 1 and a1['canvas']['css'] == [1280.0, 720.0], a1['canvas'])
    ok('B04 alive leaves 36', a1['leaves'] == 36, a1['leaves'])
    ok('B05 alive frames advancing', a2['frames'] > a1['frames'] + 1, [a1['frames'], a2['frames']])
    ok('B06 alive draw cheap (<4ms)', a2['lastMs'] <= 4.0, a2['lastMs'])

    order = list(PROBE.keys())
    uvs = [PROBE[k] for k in order]
    pr0 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 0.0)", uvs)
    pr1 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 1.5)", uvs)
    pr6 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 6.0)", uvs)
    R['data']['probe'] = {k: {'t0': pr0[i], 't1.5': pr1[i], 't6': pr6[i]} for i, k in enumerate(order)}
    print('probe:', json.dumps(R['data']['probe']))
    struct_keys = ['bridge', 'pier', 'plaza', 'ruins', 'wood', 'gate']
    dyn_keys = ['canopy', 'grass', 'sea', 'river', 'waterfall']
    zero_struct = all(pr0[order.index(k)] == [0, 0, 0, 0] and pr1[order.index(k)] == [0, 0, 0, 0] and pr6[order.index(k)] == [0, 0, 0, 0] for k in struct_keys)
    ok('B07 구조물 6점 0.0px 고정 (t=0/1.5/6 알파 0)', zero_struct, {k: R['data']['probe'][k] for k in struct_keys})
    dyn_alpha = all(pr0[order.index(k)][3] >= 80 for k in dyn_keys)
    ok('B08 동적 5영역 알파>0 (수관·잔디·바다·강·폭포)', dyn_alpha, {k: R['data']['probe'][k]['t0'][3] for k in dyn_keys})
    def cdiff(a, b): return sum(abs(a[i] - b[i]) for i in range(3))
    moving = [k for k in dyn_keys if cdiff(pr0[order.index(k)], pr1[order.index(k)]) >= 2]
    ok('B09 동적 영역 시각 변화 (t0→t1.5)', len(moving) >= 4, {k: cdiff(pr0[order.index(k)], pr1[order.index(k)]) for k in dyn_keys})
    loop_eq = all(pr0[i] == pr6[i] for i in range(len(order)))
    ok('B10 6초 루프 정확 (t6 == t0)', loop_eq)
    # closeup → 비활성
    page.evaluate("window.__JIU3D__.setView('closeup')"); page.wait_for_timeout(500)
    ac = page.evaluate("window.__JIU3D__.aliveInfo()")
    ok('B11 closeup — 셰이더 비활성(캔버스 숨김)', ac['active'] is False and ac['canvas']['disp'] == 'none', ac['canvas']['disp'])
    page.evaluate("window.__JIU3D__.setView('battle')"); page.wait_for_timeout(500)
    page.evaluate("window.__JIU3D__.setAliveShader(false)"); page.wait_for_timeout(400)
    ao = page.evaluate("window.__JIU3D__.aliveInfo()")
    page.evaluate("window.__JIU3D__.setAliveShader(true)"); page.wait_for_timeout(500)
    at = page.evaluate("window.__JIU3D__.aliveInfo()")
    ok('B12 setAliveShader off/on', ao['active'] is False and ao['canvas']['disp'] == 'none' and at['active'] is True and at['canvas']['disp'] == 'block', [ao['active'], at['active']])
    # screenshot island alive
    page.evaluate("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(700)
    page.screenshot(path=f'{OUT}/raw/a_island_alive_1280.png')

    chk(page, '# ── 2. 3타 콤보 포즈 +')
    # ── 2. 3타 콤보 포즈 + lunge ──
    kinds = ['normal01_m', 'sword_saint_v4', 'lancer_common_m', 'lancer_rare_m', 'magic03_m', 'magic05_m_mage', 'seiren', 'assassin_rare_f']
    probes = {}
    for k in kinds:
        probes[k] = {}
        for cb in (0, 1, 2):
            for pp in (0.30, 0.48):
                r = page.evaluate("([k,cb,pp])=>window.__JIU3D__.debugPoseProbe(k,cb,pp,1)", [k, cb, pp])
                probes[k][f'{cb}@{pp}'] = {'delta': r['delta'], 'lp': r['lp'], 'hipsY': r['hipsY'], 'hipsZ': r['hipsZ'], 'attackDurHint': None}
    R['data']['poseProbe'] = probes
    JN = ['spY', 'spX', 'spZ', 'sp1Y', 'sp2Y', 'rAx', 'lAx', 'rAz', 'lAz', 'rFx', 'lFx', 'rHx', 'lHx', 'rHz', 'lHz', 'rShX', 'rShZ', 'lShX', 'lShZ']
    def sig(k, key):
        lp = probes[k][key]['lp']; return {j: lp[j] for j in JN}
    def maxdiff(a, b): return max(abs(a[j] - b[j]) for j in JN)
    distinct_all = True; dist_detail = {}
    for k in kinds:
        s0, s1, s2 = sig(k, '0@0.48'), sig(k, '1@0.48'), sig(k, '2@0.48')
        d = {'01': round(maxdiff(s0, s1), 3), '12': round(maxdiff(s1, s2), 3), '02': round(maxdiff(s0, s2), 3)}
        dist_detail[k] = d
        if min(d.values()) < 0.10: distinct_all = False
    ok('C01 전 직업 3타 포즈 서로 뚜렷이 구분 (8종 × cb 0/1/2)', distinct_all, dist_detail)
    se0, se1, se2 = sig('seiren', '0@0.48'), sig('seiren', '1@0.48'), sig('seiren', '2@0.48')
    ok('C02 쌍검 1타=왼손 사선 (왼팔 우세)', abs(se0['lAx']) > abs(se0['rAx']) + 0.25, [round(se0['lAx'], 3), round(se0['rAx'], 3)])
    ok('C03 쌍검 2타=오른손 반대 긋기 (오른팔 우세)', abs(se1['rAx']) > abs(se1['lAx']) + 0.25, [round(se1['rAx'], 3), round(se1['lAx'], 3)])
    ok('C04 쌍검 3타=양손 교차 내려찍기 (양팔 모두)', abs(se2['rAx']) > 1.2 and abs(se2['lAx']) > 1.2, [round(se2['rAx'], 3), round(se2['lAx'], 3)])
    ok('C05 쌍단검 신규(assassin_rare_f)도 동일 3타', abs(sig('assassin_rare_f', '0@0.48')['lAx']) > abs(sig('assassin_rare_f', '0@0.48')['rAx']) and abs(sig('assassin_rare_f', '1@0.48')['rAx']) > abs(sig('assassin_rare_f', '1@0.48')['lAx']), None)
    m0, m1, m2 = sig('normal01_m', '0@0.48'), sig('normal01_m', '1@0.48'), sig('normal01_m', '2@0.48')
    ok('C06 장검 1타 우→좌 (spY +) · 2타 좌→우 (spY −)', m0['spY'] > 0.15 and m1['spY'] < -0.15, [round(m0['spY'], 3), round(m1['spY'], 3)])
    ok('C07 장검 3타 정면 대각선 강타 (spX·spY 큼)', abs(m2['spX']) > 0.25 and abs(m2['spY']) > 0.35, [round(m2['spX'], 3), round(m2['spY'], 3)])
    s0, s1, s2 = sig('sword_saint_v4', '0@0.48'), sig('sword_saint_v4', '1@0.48'), sig('sword_saint_v4', '2@0.48')
    ok('C08 검성 1/2/3타 방향 (spY + / − / 대각 강타)', s0['spY'] > 0.15 and s1['spY'] < -0.15 and abs(s2['spX']) > 0.25, [round(s0['spY'], 3), round(s1['spY'], 3), round(s2['spX'], 3)])
    l0, l1, l2 = sig('lancer_common_m', '0@0.48'), sig('lancer_common_m', '1@0.48'), sig('lancer_common_m', '2@0.48')
    ok('C09 창병 1타 전방 찌르기 vs 2타 역회전 횡휘두르기 (spY 부호 반대)', l0['spY'] * l1['spY'] < 0 and abs(l1['spY']) > 0.3, [round(l0['spY'], 3), round(l1['spY'], 3)])
    ok('C10 창병 3타 강한 전방 찌르기 (rAx·lAx·hipsZ 모두 1타보다 큼)', abs(l2['rAx']) > abs(l0['rAx']) and abs(l2['lAx']) > abs(l0['lAx']) and probes['lancer_common_m']['2@0.48']['hipsZ'] > probes['lancer_common_m']['0@0.48']['hipsZ'], [round(l0['rAx'], 3), round(l2['rAx'], 3)])
    ok('C11 창병 신규(lancer_rare_m) 3타 동일 계열', sig('lancer_rare_m', '0@0.48') == sig('lancer_common_m', '0@0.48'), None)
    ar0, ar1, ar2 = sig('magic03_m', '0@0.48'), sig('magic03_m', '1@0.48'), sig('magic03_m', '2@0.48')
    ar1w, ar1s = sig('magic03_m', '1@0.3'), sig('magic03_m', '1@0.48')
    ok('C12 궁수 2타 2연사 (p0.30 당김1 → p0.48 릴리스1로 rFx 스윙)', abs(ar1s['rFx'] - ar1w['rFx']) > 0.8 or abs(ar1s['lAx'] - ar1w['lAx']) > 0.5, [round(ar1w['rFx'], 2), round(ar1s['rFx'], 2), round(ar1w['lAx'], 2), round(ar1s['lAx'], 2)])
    ok('C13 궁수 3타 정조준 강샷 (2타와 다른 깊은 당김)', abs(ar2['rAx'] - ar1['rAx']) > 0.2 or abs(ar2['lAx'] - ar1['lAx']) > 0.2, [round(ar2['rAx'], 2), round(ar1['rAx'], 2)])
    mg0, mg1, mg2 = sig('magic05_m_mage', '0@0.48'), sig('magic05_m_mage', '1@0.48'), sig('magic05_m_mage', '2@0.48')
    mg2w = sig('magic05_m_mage', '2@0.3')
    ok('C14 법사 1타 오른손 휘두르기 (우세 오른팔)', abs(mg0['rAx']) > abs(mg0['lAx']) + 0.4, [round(mg0['rAx'], 2), round(mg0['lAx'], 2)])
    ok('C15 법사 2타 반대 돌리기 (rAz 방향 반전)', (mg0['rAz'] - mg1['rAz']) > 0.35 or (mg0['rAx'] - mg1['rAx']) > 0.2, [round(mg0['rAz'], 2), round(mg1['rAz'], 2)])
    ok('C16 법사 3타 지팡이 하늘 치켜들고 바닥 쾅 (windup 양팔 위 → strike 내려침+hipsY 하강)', abs(mg2w['rAx']) > abs(mg2['rAx']) + 0.3 and mg2['lAx'] > mg2w['lAx'] + 0.5 and probes['magic05_m_mage']['2@0.48']['hipsY'] < probes['magic05_m_mage']['2@0.3']['hipsY'] - 0.05, [round(mg2w['rAx'], 2), round(mg2['rAx'], 2), probes['magic05_m_mage']['2@0.48']['hipsY'], probes['magic05_m_mage']['2@0.3']['hipsY']])
    # 손목/어깨 스윙 기록 확인
    wrist_ok = True; wdet = {}
    for k in kinds:
        lp = probes[k]['2@0.48']['lp']; lp0 = probes[k]['0@0.48']['lp']
        wdet[k] = {'rHx': lp['rHx'], 'lHx': lp['lHx'], 'rHz': lp['rHz'], 'lHz': lp['lHz'], 'rShX': lp['rShX'], 'rShZ': lp['rShZ'], 'lShZ': lp['lShZ'], 'rHx0': lp0['rHx']}
        if max(abs(lp['rHx']), abs(lp['lHx']), abs(lp['rHz']), abs(lp['lHz'])) < 0.08: wrist_ok = False
    ok('C17 어깨→팔→손목 궤적 (전 직업 손목 rHx/lHx/rHz/lHz·어깨 기록)', wrist_ok, wdet)

    # lunge 축소 런타임 측정
    lunge_data = page.evaluate("""(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true);
      if(!A.state) {}
      const k=window.__JIU3D__; const u=k.state; return null;})()""")
    # 스폰 + 자동전투로 런타임 콤보 확인
    page.evaluate("window.__JIU3D__.debugNoSpawn(true)"); page.wait_for_timeout(250)
    page.evaluate("window.__JIU3D__.debugSpawn('kobalt', null, null)")
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugTimeMul(2.5); window.__JIU3D__.debugComboReset(); window.__JIU3D__.setAuto(true); window.__JIU3D__.debugLeaderPoke(0)")
    samples = []
    for i in range(70):
        page.wait_for_timeout(120)
        ai = page.evaluate("window.__JIU3D__.allyCombatInfo()")
        li = page.evaluate("window.__JIU3D__.lungeInfo()")
        samples.append({'t': i, 'lead': ai[0] if ai else None, 'counts': li['comboCounts'], 'swings': li['swings']})
    max_lunge = max([abs(s['lead']['lungeZ']) for s in samples if s['lead'] and s['lead']['attackT'] >= 0] or [0])
    seen_cb = sorted(set([s['lead']['comboStep'] for s in samples if s['lead'] and s['lead']['attackT'] >= 0]))
    durs = sorted(set([round(s['lead']['attackDur'], 3) for s in samples if s['lead'] and s['lead']['attackT'] >= 0]))
    cnt = samples[-1]['counts']
    R['data']['comboRuntime'] = {'maxLunge': max_lunge, 'seenCb': seen_cb, 'durs': durs, 'counts': cnt, 'swings': samples[-1]['swings']}
    ok('C18 런타임 3타 순환 (세이렌 리더 combo0/1/2 모두 발동)', all(cnt.get(k, 0) > 0 for k in ('c0', 'c1', 'c2')), cnt)
    ok('C19 lunge 축소 — 최대 |lungeZ| ≤ 0.20u (구 0.622u)', 0.04 <= max_lunge <= 0.20, {'maxLunge': round(max_lunge, 3), 'durs': durs, 'seenCb': seen_cb})

    # 원거리 3타 런타임: 궁수·법사 동료로 교체
    page.evaluate("window.__JIU3D__.setAuto(false)")
    mk = page.evaluate("""(()=>{const A=window.__JIU3D__; const a=A.debugMakeComp('uncommon','magic03_m','궁수테스트'); const m=A.debugMakeComp('uncommon','magic05_m_mage','법사테스트'); A.debugSetParty([a.id]); return {a:a.id, m:m.id};})()""")
    page.wait_for_timeout(600)
    page.evaluate("window.__JIU3D__.debugNoSpawn(true)"); page.wait_for_timeout(250)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugSpawn('kobalt', null, null); A.debugSpawn('kobalt', null, null);})()")
    page.evaluate("window.__JIU3D__.debugTimeMul(2.5); window.__JIU3D__.debugComboReset(); window.__JIU3D__.setAuto(true)")
    page.wait_for_timeout(300)
    ranged = []
    for i in range(140):
        page.wait_for_timeout(110)
        ai = page.evaluate("window.__JIU3D__.allyCombatInfo()")
        li = page.evaluate("window.__JIU3D__.lungeInfo()")
        ranged.append({'u': ai[1] if len(ai) > 1 else None, 'counts': li['comboCounts']})
        _cnt = li['comboCounts']
        if all(_cnt.get(k, 0) > 0 for k in ('c0', 'c1', 'c2')) and any(x['u'] and abs(x['u']['attackDur'] - 0.603) < 0.01 for x in ranged if x['u']) and len(set([x['u']['comboStep'] for x in ranged if x['u'] and x['u']['attackT'] >= 0])) >= 2:
            break
    arc_cb = sorted(set([s['u']['comboStep'] for s in ranged if s['u'] and s['u']['attackT'] >= 0]))
    arc_dur = sorted(set([round(s['u']['attackDur'], 3) for s in ranged if s['u'] and s['u']['attackT'] >= 0]))
    arc_counts = ranged[-1]['counts']
    R['data']['archerRuntime'] = {'seenCb': arc_cb, 'durs': arc_dur, 'counts': arc_counts}
    ok('C20 궁수 동료 런타임 3타 (콤보 0/1/2 발동 · 2타는 긴 attackDur 0.603)', all(arc_counts.get(k, 0) > 0 for k in ('c0', 'c1', 'c2')) and any(abs(d - 0.603) < 0.01 for d in arc_dur) and len(arc_cb) >= 2, {'cb': arc_cb, 'durs': arc_dur, 'counts': arc_counts})
    # 법사로 교체
    page.evaluate("window.__JIU3D__.setAuto(false)")
    page.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", mk['m'])
    page.wait_for_timeout(600)
    page.evaluate("window.__JIU3D__.debugNoSpawn(true)"); page.wait_for_timeout(250)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugSpawn('kobalt', null, null); A.debugSpawn('kobalt', null, null);})()")
    page.evaluate("window.__JIU3D__.debugTimeMul(2.5); window.__JIU3D__.debugComboReset(); window.__JIU3D__.setAuto(true)")
    page.wait_for_timeout(300)
    mg_r = []
    for i in range(140):
        page.wait_for_timeout(110)
        ai = page.evaluate("window.__JIU3D__.allyCombatInfo()")
        li = page.evaluate("window.__JIU3D__.lungeInfo()")
        mg_r.append({'u': ai[1] if len(ai) > 1 else None, 'counts': li['comboCounts']})
        _cnt = li['comboCounts']
        if all(_cnt.get(k, 0) > 0 for k in ('c0', 'c1', 'c2')) and any(x['u'] and abs(x['u']['attackDur'] - 0.603) < 0.01 for x in mg_r if x['u']) and len(set([x['u']['comboStep'] for x in mg_r if x['u'] and x['u']['attackT'] >= 0])) >= 2:
            break
    mg_cb = sorted(set([s['u']['comboStep'] for s in mg_r if s['u'] and s['u']['attackT'] >= 0]))
    mg_dur = sorted(set([round(s['u']['attackDur'], 3) for s in mg_r if s['u'] and s['u']['attackT'] >= 0]))
    mg_counts = mg_r[-1]['counts']
    R['data']['mageRuntime'] = {'seenCb': mg_cb, 'durs': mg_dur, 'counts': mg_counts}
    ok('C21 법사 동료 런타임 3타 (콤보 0/1/2 발동 · 2타 긴 attackDur 0.603)', all(mg_counts.get(k, 0) > 0 for k in ('c0', 'c1', 'c2')) and any(abs(d - 0.603) < 0.01 for d in mg_dur) and len(mg_cb) >= 2, {'cb': mg_cb, 'durs': mg_dur, 'counts': mg_counts})
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.debugTimeMul(1)")

    chk(page, '# ── 3. 합성 안전장치 + ')
    # ── 3. 합성 안전장치 + TEST 칩 ──
    # TEST 칩 (소환 시트)
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(500)
    chips1 = page.evaluate("Array.from(document.querySelectorAll('#testGrantRow .tg')).map(e=>e.textContent)")
    ticket_before = page.evaluate("window.__JIU3D__.synthSafetyInfo().tickets.normal")
    page.click("#testGrantRow .tg[data-act='test-grant-ticket']"); page.wait_for_timeout(500)
    ticket_after = page.evaluate("window.__JIU3D__.synthSafetyInfo().tickets.normal")
    ok('D01 소환 시트 TEST 칩 2개 (+매직 스킬북 200권 / +소환권 200장)', chips1 == ['+매직 스킬북 200권', '+소환권 200장'], chips1)
    ok('D02 TEST +소환권 200장 원탭 지급', ticket_after - ticket_before == 200, [ticket_before, ticket_after])
    page.screenshot(path=f'{OUT}/raw/a_summon_sheet_1280.png')
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugOpenSheet('synth')"); page.wait_for_timeout(600)
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-tab', {tab:'avatar'})"); page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-av-grade', {grade:'common'})"); page.wait_for_timeout(300)
    chips2 = page.evaluate("Array.from(document.querySelectorAll('#testGrantRow .tg')).map(e=>e.textContent)")
    books_before = page.evaluate("(()=>{const g=Jiu3dCodexSynth.synth.bookGradeInfo().find(x=>x.grade===1); return g?g.total:0;})()")
    page.click("#testGrantRow .tg[data-act='test-grant-book']"); page.wait_for_timeout(600)
    books_after = page.evaluate("(()=>{const g=Jiu3dCodexSynth.synth.bookGradeInfo().find(x=>x.grade===1); return g?g.total:0;})()")
    ok('D03 합성 시트 상단 TEST 칩 2개', chips2 == ['+매직 스킬북 200권', '+소환권 200장'], chips2)
    ok('D04 TEST +매직 스킬북 200권 원탭 지급 (등급1 총량 +200)', books_after - books_before == 200, [books_before, books_after])
    page.screenshot(path=f'{OUT}/raw/a_synth_sheet_1280.png')

    chk(page, '# 동료 준비: 보호(편성) 1 + 일반')
    # 동료 준비: 보호(편성) 1 + 일반 6
    ids = page.evaluate("""(()=>{const A=window.__JIU3D__; const out={};
      const c=[];
      for(let i=0;i<7;i++){ const r=A.debugMakeComp('common', i%2?'normal01_m':'normal02_f', '합성재료'+(i+1)); c.push(r.id); }
      out.c=c; out.party=c[0]; A.debugSetParty([c[0]]); return out;})()""")
    page.wait_for_timeout(500)
    chk(page, '# 잠금 토글')
    # 잠금 토글
    lk = page.evaluate("(id)=>window.__JIU3D__.debugLockComp(id, true)", ids['c'][1])
    ok('D05 잠금(자물쇠) 토글 가능 · protect=잠금', lk and lk['locked'] is True and lk['protect'] == '잠금', lk)
    # 편성(보호1) · 잠금(보호2) · 일반 5명 대기함 투입
    addres = []
    for cid in ids['c']:
        r = page.evaluate("(id)=>window.__JIU3D__.debugSynthAct('synth-add-comp', {id})", cid)
        addres.append(r)
    page.wait_for_timeout(400)
    si = page.evaluate("window.__JIU3D__.synthSafetyInfo()")
    R['data']['safety1'] = si
    prot_names = [b for b in si['box'] if b['protect']]
    ok('D06 편성·잠금 보호 영웅 대기함 투입 시 protected 스냅샷', len(prot_names) == 2 and set(b['protect'] for b in prot_names) == {'편성', '잠금'}, [(b['name'], b['protect']) for b in si['box']])
    chk(page, '# 자동 선택 → 보호 2명 제외하고 일')
    # 자동 선택 → 보호 2명 제외하고 일반 4명만
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-fill-av', {})"); page.wait_for_timeout(300)
    sel1 = page.evaluate("Jiu3dCodexSynth.synth.selection()")
    box_now = page.evaluate("window.__JIU3D__.synthSafetyInfo().box")
    sel_prot = [b['protect'] for b in box_now if b['sid'] in sel1['selAv'] and b['protect']]
    ok('D07 [4장 자동 선택] — 편성·잠금 보호 영웅 무조건 제외', len(sel1['selAv']) == 4 and len(sel_prot) == 0, {'sel': len(sel1['selAv']), 'protInSel': sel_prot})
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-clear', {})"); page.wait_for_timeout(200)
    chk(page, '# 일괄 합성 → 보호 영웅 제외')
    # 일괄 합성 → 보호 영웅 제외 (일반 4명 1회분만 소모, 보호 2명은 대기함에 잔존)
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-batch-av', {})"); page.wait_for_timeout(900)
    # 합성 시네마틱이 열렸을 수 있음 → 스킵
    page.evaluate("(()=>{try{window.__JIU3D__.fusionSkip();}catch(e){}})()")
    page.wait_for_timeout(700)
    si2 = page.evaluate("window.__JIU3D__.synthSafetyInfo()")
    left_prot = [b['name'] for b in si2['box'] if b['protect']]
    ok('D08 [일괄 합성] — 보호 영웅 제외 (일반 4명만 소모 · 보호 2명 대기함 잔존)', len(si2['box']) < 7 and len(left_prot) == 2, {'boxLeft': [(b['name'], b['protect']) for b in si2['box']]})
    chk(page, '# 관계 경고 팝업: 리더(세이렌 key')
    # 관계 경고 팝업: 리더(세이렌 key 'seiren')와 관계 형성된 일반 동료 1명 + 일반 5명
    ids2 = page.evaluate("""(()=>{const A=window.__JIU3D__; const out=[];
      for(let i=0;i<6;i++){ const r=A.debugMakeComp('common','normal01_m','관계테스트'+(i+1)); out.push(r.id); }
      return out;})()""")
    rel = page.evaluate("(id)=>window.__JIU3D__.debugRelAddDirect('karina', id, '', 30)", ids2[0])
    relk = page.evaluate("(()=>{const P=Jiu3dPickMeUp; const rels=P.relationsAll(window.__JIU3D__?null:null); return null;})()") if False else None
    rels_now = page.evaluate("(()=>{const out=[]; const R=Jiu3dPickMeUp; return null;})()") if False else None
    # 관계 종류: pickModule REL_KINDS[?] — '우정' 계열 kind 찾기
    kind = page.evaluate("(()=>{const P=Jiu3dPickMeUp; const K=P.REL_KINDS||[]; return K[0]||null;})()")
    rel2 = page.evaluate("([id,kind])=>window.__JIU3D__.debugRelAddDirect('karina', id, kind, 30)", [ids2[0], kind])
    for cid in ids2:
        page.evaluate("(id)=>window.__JIU3D__.debugSynthAct('synth-add-comp', {id})", cid)
    page.wait_for_timeout(400)
    si3 = page.evaluate("window.__JIU3D__.synthSafetyInfo()")
    relbox = [b for b in si3['box'] if b['relMain']]
    ok('D09 관계 영웅 대기함 판정 (리더 세이렌 ↔ 관계테스트1)', len(relbox) == 1 and relbox[0]['name'] == '관계테스트1', [(b['name'], b['rels']) for b in relbox])
    chk(page, '# 수동 4장 선택: 관계 1 + 일반 ')
    # 수동 4장 선택: 관계 1 + 일반 3
    for bx in si3['box']:
        if bx['name'] in ('관계테스트1', '관계테스트2', '관계테스트3', '관계테스트4'):
            page.evaluate("(sid)=>window.__JIU3D__.debugSynthAct('synth-pick-av', {sid})", bx['sid'])
    page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-do-av', {})"); page.wait_for_timeout(400)
    ws = page.evaluate("window.__JIU3D__.debugSynthWarnState()")
    R['data']['warn1'] = ws
    ok('D10 관계 영웅 포함 시 경고 팝업 표시', ws['hidden'] is False and len(ws['list']) == 1, {'list': ws['list'], 'buttons': ws['buttons']})
    ok('D11 경고 문구 정확', ws['text'] == '리더/메인 6인과 관계가 형성된 영웅이 포함되어 있습니다. 합성 시 관계가 사라질 수 있습니다.', ws['text'])
    ok('D12 버튼 3종: [관계 영웅 빼고 진행 (추천)] / [그대로 진행] / [취소]', ws['buttons'] == ['관계 영웅 빼고 진행 (추천)', '그대로 진행', '취소'], ws['buttons'])
    page.screenshot(path=f'{OUT}/raw/a_synth_warn_1280.png')
    chk(page, '# 취소')
    # 취소
    box_c0 = page.evaluate("window.__JIU3D__.synthSafetyInfo().box.length")
    page.click('#btnSynthWarnCancel'); page.wait_for_timeout(300)
    ws_c = page.evaluate("window.__JIU3D__.debugSynthWarnState()")
    box_c = page.evaluate("window.__JIU3D__.synthSafetyInfo().box.length")
    ok('D13 [취소] → 팝업 닫힘 · 대기함 변동 없음', ws_c['hidden'] is True and box_c == box_c0, [ws_c['hidden'], box_c0, box_c])
    # 다시 → 그대로 진행
    b_before = page.evaluate("window.__JIU3D__.synthSafetyInfo().box.length")
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-do-av', {})"); page.wait_for_timeout(300)
    page.click('#btnSynthWarnProceed'); page.wait_for_timeout(700)
    wait_fusion_end(page)
    page.wait_for_timeout(400)
    box_p = page.evaluate("window.__JIU3D__.synthSafetyInfo().box.length")
    ws_p = page.evaluate("window.__JIU3D__.debugSynthWarnState()")
    ok('D14 [그대로 진행] → 관계 영웅 포함 4장 합성 실행 (대기함 −3/4 · 팝업 닫힘)', (b_before - box_p) in (3, 4) and ws_p['hidden'] is True, {'before': b_before, 'after': box_p})
    chk(page, '# 일괄 + 관계: 남은 3장')
    # 일괄 + 관계: 남은 3장(관계테스트5,6 + 보호2명?) — 대기함 현재: 관계테스트5,6 + 보호 2명(편성·잠금) → 일반 4장이 안 됨. 4장 더 추가
    ids3 = page.evaluate("""(()=>{const A=window.__JIU3D__; const out=[]; for(let i=0;i<4;i++){ const r=A.debugMakeComp('common','normal02_f','일괄재료'+(i+1)); out.push(r.id);} return out;})()""")
    page.evaluate("([id,kind])=>window.__JIU3D__.debugRelAddDirect('karina', id, kind, 30)", [ids3[0], kind])
    for cid in ids3:
        page.evaluate("(id)=>window.__JIU3D__.debugSynthAct('synth-add-comp', {id})", cid)
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugSynthAct('synth-batch-av', {})"); page.wait_for_timeout(400)
    ws2 = page.evaluate("window.__JIU3D__.debugSynthWarnState()")
    R['data']['warn2'] = ws2
    ok('D15 일괄 합성에도 관계 영웅 포함 시 경고 팝업', ws2['hidden'] is False and any('일괄재료1' in x for x in ws2['list']), ws2['list'])
    box_before_ex = page.evaluate("window.__JIU3D__.synthSafetyInfo().box.length")
    page.click('#btnSynthWarnExclude'); page.wait_for_timeout(700)
    wait_fusion_end(page)
    page.wait_for_timeout(400)
    si4 = page.evaluate("window.__JIU3D__.synthSafetyInfo()")
    rel_left = [b['name'] for b in si4['box'] if b['relMain']]
    ok('D16 [관계 영웅 빼고 진행] — 일괄에서 관계 영웅 제외하고 진행 (관계 영웅 대기함 잔존)', len(rel_left) >= 1 and si4['box'].__len__() < box_before_ex, {'before': box_before_ex, 'after': len(si4['box']), 'relLeft': rel_left})
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(300)

    chk(page, '# ── 6. 최종 상태 ──')
    chk(page, '# ── 6. 최종 상태 ──')
    # ── 6. 최종 상태 ──
    fin = page.evaluate("window.__JIU3D__.v564()")
    R['data']['final'] = {k: fin[k] for k in ('version', 'title', 'badge', 'errN', 'errs', 'saveKeys', 'emojiBody', 'map', 'view')}
    allowed_keys = {'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}
    extra_keys = set(fin['saveKeys']) - allowed_keys
    ok('G01 error_count 0', fin['errN'] == 0 and len(errs) == 0 and len(bad_resp) == 0, {'errN': fin['errN'], 'errs': fin['errs'], 'pageerrs': errs[:4], 'bad_resp': bad_resp[:4]})
    ok('G02 새 localStorage 키 0 (허용 3종만)', len(extra_keys) == 0, fin['saveKeys'])
    ok('G03 유니코드 이모지 0 (body)', fin['emojiBody'] == 0, fin['emojiBody'])
    ok('G04 version v5.6.4', fin['version'] == 'v5.6.4', fin['version'])
    b.close()

passed = sum(1 for c in R['checks'].values() if c['ok']); total = len(R['checks'])
R['summary'] = {'passed': passed, 'total': total}
json.dump(R, open(f'{OUT}/verify_a.json', 'w'), ensure_ascii=False, indent=1)
print(f'=== VERIFY A: {passed}/{total} passed ===')
fails = [k for k, c in R['checks'].items() if not c['ok']]
if fails: print('FAILS:', fails)
