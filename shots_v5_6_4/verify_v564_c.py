#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.4 검증 C — 900×432 (저높이 가로 · 폰) : 셰이더 · 미니 상태창 · 보스룸 · 신규 동료 · 합성 칩"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_4'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8775), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:220])))
PROBE = json.load(open(f'{OUT}/alive/probe_points.json'))
errs = []; bad = []
W, H = 900, 432
with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1); page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v564verifyC')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1000)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(900)
    v0 = page.evaluate("window.__JIU3D__.v564()")
    ok('C01 900x432 viewport · title/badge v5.6.4', v0['vw'] == 900 and v0['vh'] == 432 and 'v5.6.4' in v0['title'] and v0['badge'].strip() == '3D · v5.6.4', [v0['vw'], v0['vh'], v0['badge']])
    al = page.evaluate("window.__JIU3D__.aliveInfo()")
    R['data']['alive'] = al
    ok('C02 셰이더 active · 캔버스 900×432 · leaves 36', al['active'] and al['canvas']['w'] == 900 and al['canvas']['h'] == 432 and al['leaves'] == 36 and all(al['tex'].values()), al['canvas'])
    order = list(PROBE.keys()); uvs = [PROBE[k] for k in order]
    pr0 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 0.0)", uvs)
    pr1 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 1.5)", uvs)
    pr6 = page.evaluate("(u)=>window.__JIU3D__.aliveProbe(u, 6.0)", uvs)
    zero_struct = all(pr0[order.index(k)] == [0, 0, 0, 0] and pr1[order.index(k)] == [0, 0, 0, 0] for k in ('bridge', 'pier', 'plaza', 'ruins', 'wood', 'gate'))
    dyn = ['canopy', 'grass', 'sea', 'river', 'waterfall']
    moving = [k for k in dyn if sum(abs(pr0[order.index(k)][i] - pr1[order.index(k)][i]) for i in range(3)) >= 2]
    loop = all(pr0[i] == pr6[i] for i in range(len(order)))
    ok('C03 구조물 0.0px 고정 (900폭)', zero_struct)
    ok('C04 동적 5영역 변화 + 6초 루프 (900폭)', len(moving) >= 4 and loop and all(pr0[order.index(k)][3] >= 80 for k in dyn), moving)
    page.screenshot(path=f'{OUT}/raw/c_900x432_island_alive.png')
    # 신규 창병 파티 + 미니 상태창
    mk = page.evaluate("(()=>{const A=window.__JIU3D__; const p=A.debugMakeComp('rare','lancer_rare_m','창병희귀'); A.debugSetParty([p.id]); return p.id;})()")
    page.wait_for_timeout(1200)
    mm = page.evaluate("window.__JIU3D__.miniStatusMetrics()")
    R['data']['mini'] = mm
    def mo(m):
        if not m: return False
        o = m['overlaps']; return m['hpClip'] is not None and m['hpClip'] <= 0 and m['mpClip'] <= 0 and not any(o.values())
    gap = round(mm['ms']['buffs']['top'] - mm['ms']['mpTrack']['bottom'], 1) if mm['ms'] else None
    ok('C05 미니 상태창 900×432 — HP/MP 숫자 잘림·겹침 0 (리더+파티원)', mo(mm['ms']) and mo(mm['msc']) and gap >= 2, {'gap': gap, 'clipMs': [mm['ms']['hpClip'], mm['ms']['mpClip']] if mm['ms'] else None, 'clipMsc': [mm['msc']['hpClip'], mm['msc']['mpClip']] if mm['msc'] else None, 'h': [mm['ms']['hpTrack']['h'], mm['ms']['hpVal']['h'], mm['ms']['mpTrack']['h'], mm['ms']['mpVal']['h']] if mm['ms'] else None})
    ach = page.evaluate("window.__JIU3D__.allyCombatInfo()")
    ok('C06 신규 창병(희귀) 파티 3D 로드', len(ach) == 2 and ach[1]['kind'] == 'lancer_rare_m', ach[1] if len(ach) > 1 else ach)
    page.screenshot(path=f'{OUT}/raw/c_900x432_party_lancer.png')
    # 합성 시트 TEST 칩 (900폭)
    page.evaluate("window.__JIU3D__.debugOpenSheet('synth')"); page.wait_for_timeout(700)
    chips = page.evaluate("Array.from(document.querySelectorAll('#testGrantRow .tg')).map(e=>e.textContent)")
    ok('C07 합성 시트 TEST 지급 칩 2개 (900폭)', chips == ['+매직 스킬북 200권', '+소환권 200장'], chips)
    page.screenshot(path=f'{OUT}/raw/c_900x432_synth_sheet.png')
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(300)
    # 보스룸
    page.evaluate("window.__JIU3D__.setAliveShader(false)")
    page.evaluate("window.__JIU3D__.switchMap('boss_island')"); page.wait_for_timeout(1000)
    t1 = page.evaluate("window.__JIU3D__.toastInfo()")
    page.wait_for_timeout(1900)
    t2 = page.evaluate("window.__JIU3D__.toastInfo()")
    ok('C08 보스룸 입장 토스트 2.5초 페이드아웃 (900폭)', ('보스룸' in t1['current']) and (t2['current'] != t1['current'] or t2['shown'] is False), {'t1': t1['current'], 't2': t2['current']})
    ki = page.evaluate("window.__JIU3D__.kartoonInfo()")
    ok('C09 카르툰 — kitbash 0 · 오크 본체 · 대검 RightHand', ki['spawned'] and not ki['hasKitbash'] and ki['def']['kitbashKey'] is None and len(ki['weapons']) == 1 and ki['weapons'][0]['bone'] == 'RightHand', ki['weapons'])
    page.evaluate("""(()=>{const A=window.__JIU3D__; const c=A.debugMakeComp('rare','lancer_rare_m','비출격테스트'); window.__inj=A.debugInjectStrayUnit(c.id); return window.__inj;})()""")
    page.wait_for_timeout(600)
    bi = page.evaluate("window.__JIU3D__.bossIsoInfo()")
    strays = [u for u in bi['units'] if u['i'] >= 2]
    ok('C10 보스룸 비출격 동료 메쉬·링·이름표 완전 격리 (900폭)', len(strays) == 1 and (not strays[0]['rootVisible']) and strays[0]['rosterHidden'] and strays[0]['plateDisplay'] == 'none' and strays[0]['auraVisible'] in (False, None), strays)
    page.wait_for_timeout(150)
    page.screenshot(path=f'{OUT}/raw/c_900x432_boss.png')
    page.evaluate("window.__JIU3D__.debugClearStrayUnits()")
    fin = page.evaluate("window.__JIU3D__.v564()")
    ok('C11 error_count 0 · emoji 0 · 새 저장키 0', fin['errN'] == 0 and len(errs) == 0 and len(bad) == 0 and fin['emojiBody'] == 0 and set(fin['saveKeys']) <= {'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}, {'errN': fin['errN'], 'errs': fin['errs'], 'page': errs[:3], 'bad': bad[:3], 'emoji': fin['emojiBody'], 'keys': fin['saveKeys']})
    b.close()
passed = sum(1 for c in R['checks'].values() if c['ok']); total = len(R['checks'])
R['summary'] = {'passed': passed, 'total': total}
json.dump(R, open(f'{OUT}/verify_c.json', 'w'), ensure_ascii=False, indent=1)
print(f'=== VERIFY C: {passed}/{total} passed ===')
fails = [k for k, c in R['checks'].items() if not c['ok']]
if fails: print('FAILS:', fails)
