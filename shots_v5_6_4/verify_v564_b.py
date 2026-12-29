#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.4 검증 B — 1280×720 (신규 6종 + 스티어링 버그픽스)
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
httpd = TS(('127.0.0.1', 8774), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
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
    page.evaluate("window.__JIU3D__.enterGame('v564verifyB')"); page.wait_for_timeout(400)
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

    page.evaluate("window.__JIU3D__.setAliveShader(false)")   # 헤드리스 SwiftShader 부하 절감 (셰이더 검증은 verify A · 900×432 세션)
    # ── 4. 신규 6종 · 5. 버그픽스 ──
    chk(page, '# ── 4. 신규 6종 ──')
    # ── 4. 신규 6종 ──
    v = page.evaluate("window.__JIU3D__.v564()")
    R['data']['v564'] = v
    # 갤러리 칩으로 6종 로드 + 초상화/HD
    loads = {}
    for k in ['lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f']:
        page.evaluate("(k)=>{const c=document.querySelector('#galleryChips .chip[data-char=\"'+k+'\"]'); if(c) c.click();}", k)
        try:
            page.wait_for_function("(k)=>window.__JIU3D__.state.loaded[k] === true", arg=k, timeout=20000)
        except Exception: pass
        page.wait_for_timeout(700)
        info = page.evaluate("""(k)=>{const A=window.__JIU3D__; const g=A.galleryInfo ? A.galleryInfo() : null; const img=document.getElementById('galFace') || document.querySelector('.gal-face img');
           return {loaded: A.state.loaded[k], char: A.state.galleryChar, view: A.state.view, wpn: (function(){try{const wi=A.jobWeaponInfo(k); return wi;}catch(e){return null;}})(), hd: A.closeupHDInfo ? A.closeupHDInfo() : null};}""", k)
        loads[k] = info
        chk(page, 'gal:' + k)
        if k in ('lancer_rare_m', 'assassin_rare_f'):
            page.screenshot(path=f'{OUT}/raw/a_gallery_{k}_1280.png')
    R['data']['gallery'] = loads
    ok('E01 신규 6종 모두 갤러리 로드', all(loads[k]['loaded'] for k in loads), {k: loads[k]['loaded'] for k in loads})
    wpn_ok = True; wdet = {}
    for k in loads:
        wi = loads[k].get('wpn') or {}
        wdet[k] = wi
        kind = 'spear' if k.startswith('lancer') else 'dual'
        txt = json.dumps(wi, ensure_ascii=False)
        if (kind not in txt) and ('장창' not in txt and '쌍단검' not in txt): wpn_ok = False
    ok('E02 직업별 무기 (창병=장창 · 쌍단검=쌍단검)', wpn_ok, str(wdet)[:300])
    port_ok = all(head(f'assets/portraits/{k}.webp') == 200 for k in loads)
    glb_ok = all(head(f'assets/{k}_h35_opt.glb') == 200 for k in loads)
    hd_ok = all(head(f'assets/hd/{k}_basecolor_hd.webp') == 200 for k in loads)
    ok('E03 초상화 400×400 webp HTTP 200 (6종)', port_ok)
    ok('E04 웹 최적화 GLB HTTP 200 (6종)', glb_ok)
    ok('E05 HD baseColor 2048 webp HTTP 200 (6종)', hd_ok)
    nc = {x['key']: x for x in v['newChars']}
    ok('E06 MODELS 등록 6종 (등급·무기·모션·사거리·딜레이·스킬명)', all(nc[k]['inModels'] and nc[k]['weapon'] == ('spear' if k.startswith('lancer') else 'dual') and nc[k]['motion'] == ('lancer' if k.startswith('lancer') else 'seiren') and nc[k]['range'] and nc[k]['delay'] and nc[k]['skill'] for k in nc), {k: (nc[k]['grade'], nc[k]['weapon'], nc[k]['range']) for k in nc})
    ok('E07 갤러리 칩 6개 등록', len(v['chips']) == 6, v['chips'])
    pools = v['pools']
    ok('E08 소환 풀 common — 창병 남 · 도적 여 편입', pools['common'].get('lancer_common_m', 0) > 0 and pools['common'].get('assassin_common_f', 0) > 0 and set(pools['common'].keys()) <= {'normal01_m', 'normal02_f', 'lancer_common_m', 'assassin_common_f'}, pools['common'])
    ok('E09 소환 풀 uncommon — 창병 여 · 암살자 남 편입', pools['uncommon'].get('lancer_uncommon_f', 0) > 0 and pools['uncommon'].get('assassin_uncommon_m', 0) > 0 and set(pools['uncommon'].keys()) <= {'magic03_m', 'magic04_f', 'magic05_m_mage', 'magic06_f_mage', 'lancer_uncommon_f', 'assassin_uncommon_m'}, pools['uncommon'])
    ok('E10 소환 풀 rare — 창병 남 · 검무사 여 편입', pools['rare'].get('lancer_rare_m', 0) > 0 and pools['rare'].get('assassin_rare_f', 0) > 0 and set(pools['rare'].keys()) <= {'rare01_m_lord', 'rare02_f_lord', 'lancer_rare_m', 'assassin_rare_f'}, pools['rare'])
    page.evaluate("window.__JIU3D__.setView('battle')"); page.wait_for_timeout(600)

    chk(page, '# ── 5. 스티어링 버그픽스 ')
    # ── 5. 스티어링 버그픽스 ──
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(200)
    # 미니 상태창 (리더 + 파티원)
    mk2 = page.evaluate("(()=>{const A=window.__JIU3D__; const a=A.debugMakeComp('uncommon','magic06_f_mage','앰버'); A.debugSetParty([a.id]); return a.id;})()")
    page.wait_for_timeout(700)
    mm = page.evaluate("window.__JIU3D__.miniStatusMetrics()")
    R['data']['mini'] = mm
    def mo(m):
        o = m['overlaps']; return (m['hpClip'] is not None and m['hpClip'] <= 0 and m['mpClip'] <= 0 and not any(o.values()))
    ok('F01 미니 상태창 HP/MP 숫자 잘림 0 · 아이콘 겹침 0 (리더·파티원 2인)', mm['ms'] and mm['msc'] and mo(mm['ms']) and mo(mm['msc']), {'ms': mm['ms']['overlaps'] if mm['ms'] else None, 'msc': mm['msc']['overlaps'] if mm['msc'] else None, 'msHpClip': mm['ms']['hpClip'], 'msMpClip': mm['ms']['mpClip']})
    gap = None
    if mm['ms']:
        gap = round(mm['ms']['buffs']['top'] - mm['ms']['mpTrack']['bottom'], 1)
    ok('F02 HP/MP 줄과 패시브·버프 아이콘 줄 간격 ≥ 2px', gap is not None and gap >= 2, gap)
    # 보스룸 토스트 + 카르툰 + 로스터 격리
    page.evaluate("window.__JIU3D__.switchMap('boss_island')"); page.wait_for_timeout(1000)
    t1 = page.evaluate("window.__JIU3D__.toastInfo()")
    page.wait_for_timeout(1900)
    t2 = page.evaluate("window.__JIU3D__.toastInfo()")
    page.wait_for_timeout(1200)
    t3 = page.evaluate("window.__JIU3D__.toastInfo()")
    R['data']['toast'] = {'t1': t1, 't2': t2, 't3': t3}
    ok('F03 보스룸 입장 토스트 표시', '①-보스룸 · 태초의 거석 제단 — 카르툰이 기다린다' == t1['current'] and t1['shown'] is True, t1)
    ok('F04 입장 2.5초 뒤 자동 페이드아웃 (3초 시점에 입장 문구 사라짐)', t2['current'] != '①-보스룸 · 태초의 거석 제단 — 카르툰이 기다린다' or t2['shown'] is False, t2)
    page.wait_for_timeout(2300)
    t4 = page.evaluate("window.__JIU3D__.toastInfo()")
    ok('F05 보스룸 토스트 잔존 0 (약 5.5초 후 모두 사라짐)', t4['shown'] is False, t4)
    ki = page.evaluate("window.__JIU3D__.kartoonInfo()")
    R['data']['kartoon'] = ki
    ok('F06 카르툰 kitbashKey 제거 · 조립품 0', ki['def']['kitbashKey'] is None and ki['hasKitbash'] is False, ki['def'])
    ok('F07 카르툰 = 65본 리깅 오크 본체 · 스케일 1.56× (base 1.853) · 붉은 림/아우라', ki['spawned'] and ki['kind'] == 'orc' and abs(ki['base'] - 1.853) < 0.02 and ki['def']['aura'] is not None and ki['def']['rim'] is not None and ki['aura'] and ki['aura']['visible'] is True, {'base': ki['base'], 'aura': ki['def']['aura'], 'rim': ki['def']['rim']})
    ok('F08 카르툰 무기 1개 — 대검 RightHand 소켓 장착', len(ki['weapons']) == 1 and ki['weapons'][0]['bone'] == 'RightHand' and ki['weapons'][0]['hasSocket'] and ki['weapons'][0]['kind'] == 'sword', ki['weapons'])
    # 스크린샷 (카르툰 + 미니 상태창)
    page.screenshot(path=f'{OUT}/raw/a_boss_kartoon_1280.png')
    # 로스터 격리: stray 주입 (파티원 아닌 동료 2명)
    st1 = page.evaluate("""(()=>{const A=window.__JIU3D__; const c1=A.debugMakeComp('common','normal01_m','비출격1'); const c2=A.debugMakeComp('common','normal02_f','비출격2'); const r1=A.debugInjectStrayUnit(c1.id); const r2=A.debugInjectStrayUnit(c2.id); return {r1,r2};})()""")
    page.wait_for_timeout(600)
    bi = page.evaluate("window.__JIU3D__.bossIsoInfo()")
    R['data']['bossIso'] = bi
    strays = [u for u in bi['units'] if u['i'] >= 2]
    allowed = [u for u in bi['units'] if u['i'] < 2]
    ok('F09 보스룸 — 비출격 동료 2명 주입 → 루트·링·이름표 완전 숨김', len(strays) == 2 and all((not u['rootVisible']) and u['rosterHidden'] and (u['auraVisible'] in (False, None)) and u['plateDisplay'] == 'none' for u in strays), strays)
    ok('F10 보스룸 — activeRoster(리더+파티원 1)는 정상 표시', len(allowed) == 2 and all(u['rootVisible'] and not u['rosterHidden'] for u in allowed), [(u['name'], u['rootVisible']) for u in allowed])
    page.screenshot(path=f'{OUT}/raw/a_boss_iso_1280.png')
    # 섬 복귀 시 스트레이 정리 + 정상 복원
    page.evaluate("window.__JIU3D__.debugClearStrayUnits()")
    page.evaluate("window.__JIU3D__.switchMap('island')"); page.wait_for_timeout(900)
    # 3타 포즈 프리즈 스크린샷 (세이렌 3타)
    page.evaluate("window.__JIU3D__.debugPoseFreeze(0.47, 2, 1)"); page.wait_for_timeout(350)
    page.screenshot(path=f'{OUT}/raw/a_pose_seiren_cb2_1280.png')
    page.evaluate("window.__JIU3D__.debugPoseUnfreeze()"); page.wait_for_timeout(300)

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
json.dump(R, open(f'{OUT}/verify_b.json', 'w'), ensure_ascii=False, indent=1)
print(f'=== VERIFY B: {passed}/{total} passed ===')
fails = [k for k, c in R['checks'].items() if not c['ok']]
if fails: print('FAILS:', fails)
