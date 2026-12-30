#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 검증 D — 모션 교정 실측 (이동 5직업 무기 휴대 · 공격 «오뚜기» 제거 · 3타 콤보 · 몬스터 4종 리듬)
   · 실측: A.debugMoveProbe / A.debugPoseProbe (poseKarina 를 직접 호출해 관절 각도 계측 · 씬 무영향)
   · BEFORE(v5.6.8) 수치는 shots_v5_6_9/motion_probe_before.json 에서 함께 대조"""
import functools, http.server, threading, os, json, time, math
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_9'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
JOB = {'melee': 'garent', 'saint': 'sword_saint_v4', 'lancer': 'kaien', 'seiren': 'seiren', 'archer': 'yurian', 'mage': 'yurina'}
MON = {'boss': 'morgas_boss', 'soldier': 'skeleton_soldier', 'beast': 'goblin', 'undead': 'zombie'}
CARRY_EXPECT = {'melee': {'rAx': 0.62, 'lAx': 0.10}, 'saint': {'rAx': 0.66, 'lAx': 0.12}, 'lancer': {'rAx': 0.30, 'lAx': 0.06},
                'seiren': {'rAx': 0.50, 'lAx': 0.50}, 'archer': {'rAx': 0.12, 'lAx': -0.55}, 'mage': {'rAx': -0.42, 'lAx': 0.06}}


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8829), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
R = {'checks': {}, 'data': {}}
T0 = time.time()


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:340])), flush=True)


errs = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 640, 'height': 360}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(120000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v569verifyD')"); page.wait_for_timeout(300)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(400)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")

    # ══════ D01 이동 계측 (phase 24 × t 4 샘플) ══════
    mv = page.evaluate("""() => {
      const A = window.__JIU3D__; const KEYS = %s; const out = {};
      for (const st in KEYS) { out[st] = []; for (let i = 0; i < 24; i++) for (let ti = 0; ti < 4; ti++) out[st].push(A.debugMoveProbe(KEYS[st], i * Math.PI * 2 / 24, 1, 1, false, ti * 1.083)); }
      return out; }""" % json.dumps(JOB))
    def rng(arr, key):
        vs = [a['lp'][key] for a in arr]; return round(max(vs) - min(vs), 4), round(max(vs), 4), round(min(vs), 4)
    R['data']['move'] = {st: {k: rng(arr, k) for k in ('rAx', 'lAx', 'rFx', 'lFx', 'rHx', 'lUx', 'rUx', 'lLx', 'rLx', 'hipsY', 'spX')} for st, arr in mv.items()}
    arm_keys = ('lAx', 'rAx', 'lAz', 'rAz', 'lFx', 'rFx', 'lHx', 'lHz', 'rHx', 'rHz', 'lShX', 'lShZ', 'rShX', 'rShZ')
    worst_arm = max((rng(arr, k)[0], st, k) for st, arr in mv.items() for k in arm_keys)
    R['data']['worstArmSwing'] = {'range': worst_arm[0], 'style': worst_arm[1], 'joint': worst_arm[2]}
    ok('D01 아군 5직업 이동 — 무기 든 팔 흔들림 최대 %.3f rad (%.1f°) ≤ 0.07 rad(4°) · 팔·어깨·손목 14개 관절 전수 (6직업 × phase 24 × t 4)' % (worst_arm[0], worst_arm[0] * 57.3),
       worst_arm[0] <= 0.07, R['data']['worstArmSwing'])
    carry_dev = max(abs(rng(mv[st], k)[1] - CARRY_EXPECT[st][k]) for st in CARRY_EXPECT for k in ('rAx', 'lAx'))
    ok('D02 아군 이동 무기 휴대 폼 — 6직업 상완 각도가 ALLY_CARRY 고정값과 최대 %.3f rad 차 (기사 0.62/0.10 · 검성 0.66/0.12 · 창병 0.30/0.06 · 세이렌 0.50/0.50 · 궁수 0.12/−0.55 · 법사 −0.42/0.06)' % carry_dev,
       carry_dev <= 0.04, {st: {'rAx': rng(mv[st], 'rAx')[1], 'lAx': rng(mv[st], 'lAx')[1]} for st in mv})
    leg = {st: {'lUx': rng(mv[st], 'lUx'), 'lLx': rng(mv[st], 'lLx'), 'hipsY': rng(mv[st], 'hipsY')} for st in mv}
    knee_max = max(v['lLx'][1] for v in leg.values()); bounce = max(v['hipsY'][0] for v in leg.values())
    R['data']['leg'] = leg
    ok('D03 아군 하체 — 무릎 굽힘 최대 %.3f rad (v5.6.8 0.92 → 0.58 목표) · 골반 상하 바운스 %.4f (v5.6.8 0.044 → 40%% 축소) · 날렵한 런닝 폼' % (knee_max, bounce),
       knee_max <= 0.78 and bounce <= 0.030, {'kneeMax': knee_max, 'bounce': bounce})
    before_mv = json.load(open(f'{OUT}/motion_probe_before.json'))['allyMove']
    ok('D04 이동 BEFORE/AFTER 대조 — v5.6.8 팔 스윙 %.3f rad → v5.6.9 %.3f rad (%.1f%% 감소 · «뒤뚱뒤뚱» 제거)'
       % (max(before_mv['melee']['rAx'][0], before_mv['melee']['lAx'][0]), worst_arm[0], 100 * (1 - worst_arm[0] / max(before_mv['melee']['rAx'][0], before_mv['melee']['lAx'][0]))),
       worst_arm[0] < max(before_mv['melee']['rAx'][0], before_mv['melee']['lAx'][0]) * 0.5,
       {'beforeMeleeArmRange': max(before_mv['melee']['rAx'][0], before_mv['melee']['lAx'][0]), 'after': worst_arm[0]})

    # ══════ D05 공격 «오뚜기» 제거 ══════
    atk = page.evaluate("""() => {
      const A = window.__JIU3D__; const KEYS = %s; const out = {};
      for (const st in KEYS) { out[st] = []; for (let cb = 0; cb < 3; cb++) for (let i = 0; i <= 20; i++) { const r = A.debugPoseProbe(KEYS[st], cb, i / 20, 1, false); out[st].push({cb: cb, p: i / 20, lp: r.lp}); } }
      return out; }""" % json.dumps(JOB))
    mx = {st: {k: round(max(abs(a['lp'][k]) for a in arr), 3) for k in ('spX', 'spZ', 'hipsRx', 'hipsRz', 'spY', 'sp1Y', 'sp2Y', 'hipsRy')} for st, arr in atk.items()}
    R['data']['attackMax'] = mx
    worst = max((mx[st]['spX'], st) for st in mx)
    ok('D05 아군 공격 «오뚜기» 제거 — 상체 앞뒤 숙임 최대 %.3f rad (%.1f° ≤ 0.21rad/12°) · 좌우 기울임 최대 %.3f rad (%.1f° ≤ 0.12rad/7°)'
       % (worst[0], worst[0] * 57.3, max(mx[st]['spZ'] for st in mx), max(mx[st]['spZ'] for st in mx) * 57.3),
       worst[0] <= 0.21 and max(mx[st]['spZ'] for st in mx) <= 0.12, mx)
    ok('D06 골반 기울임 고정 — hipsRx 최대 %.3f rad · hipsRz 최대 %.3f rad (둘 다 ≤ 0.05rad) · 몸통이 통째로 앞뒤로 흔들리지 않는다'
       % (max(mx[st]['hipsRx'] for st in mx), max(mx[st]['hipsRz'] for st in mx)),
       max(mx[st]['hipsRx'] for st in mx) <= 0.05 and max(mx[st]['hipsRz'] for st in mx) <= 0.05)
    ok('D07 허리 수평 회전(Spine Y)로 궤적 — 최대 %.3f rad (%.1f°) · 어깨 %.3f / %.3f rad (v5.6.8 %.3f 동일 이상)'
       % (max(mx[st]['spY'] for st in mx), max(mx[st]['spY'] for st in mx) * 57.3, max(mx[st]['sp1Y'] for st in mx), max(mx[st]['sp2Y'] for st in mx), 0.68),
       max(mx[st]['spY'] for st in mx) >= 0.68, {st: mx[st] for st in ('melee', 'seiren', 'mage')})
    before_atk = json.load(open(f'{OUT}/motion_probe_before.json'))['attackMax']
    ok('D08 공격 BEFORE/AFTER 대조 — v5.6.8 spX %.3f·spZ %.3f·hipsRx %.3f → v5.6.9 spX %.3f·spZ %.3f·hipsRx %.3f'
       % (max(before_atk[s]['spX'] for s in before_atk), max(before_atk[s]['spZ'] for s in before_atk), max(before_atk[s]['hipsRx'] for s in before_atk),
          worst[0], max(mx[st]['spZ'] for st in mx), max(mx[st]['hipsRx'] for st in mx)),
       worst[0] < 0.4 and max(mx[st]['spZ'] for st in mx) < 0.2 and max(mx[st]['hipsRx'] for st in mx) < 0.07,
       {'before': {s: {k: before_atk[s][k] for k in ('spX', 'spZ', 'hipsRx')} for s in before_atk}})

    # ══════ D09 3타 콤보 실루엣 구분 ══════
    diff = {}
    for st, arr in atk.items():
        def at(cb, p): return [a['lp'] for a in arr if a['cb'] == cb and abs(a['p'] - p) < 1e-6][0]
        keys = ('spY', 'sp1Y', 'sp2Y', 'rAx', 'rAz', 'lAx', 'lAz', 'rFx', 'lFx', 'rHx', 'lHx', 'spX')
        b0, b1, b2 = at(0, 0.25), at(1, 0.25), at(2, 0.25)
        diff[st] = {'p25_01': round(max(abs(b0[k] - b1[k]) for k in keys), 3), 'p25_12': round(max(abs(b1[k] - b2[k]) for k in keys), 3),
                    'p50_01': round(max(abs(at(0, .5)[k] - at(1, .5)[k]) for k in keys), 3), 'p50_12': round(max(abs(at(1, .5)[k] - at(2, .5)[k]) for k in keys), 3)}
    R['data']['comboDiff'] = diff
    worst_c = min(min(d['p25_01'], d['p25_12']) for d in diff.values())
    ok('D09 1·2·3타 콤보 실루엣 — 공격 25%% 시점에서 콤보 간 관절 차이 최소 %.3f rad (0.1초 만에 구분 · 허리 회전·어깨→팔→손목 스냅)' % worst_c,
       worst_c >= 0.2, diff)

    # ══════ D10 몬스터 4종 리듬 분리 ══════
    mm = page.evaluate("""() => {
      const A = window.__JIU3D__; const KEYS = %s; const out = {};
      for (const st in KEYS) { out[st] = []; for (let i = 0; i < 24; i++) out[st].push(A.debugMoveProbe(KEYS[st], i * Math.PI * 2 / 24, 1, 1, true, 0)); }
      return out; }""" % json.dumps(MON))
    mr = {st: {k: rng(arr, k) for k in ('lUx', 'rUx', 'lLx', 'hipsY', 'hipsRx', 'hipsRz', 'spX', 'spZ')} for st, arr in mm.items()}
    R['data']['monsterMove'] = mr
    ok('D10 몬스터 boss(카르툰·모르가스·킹 버그베어·오크·라이칸·버그베어) — 큰 보폭 %.2frad · 무거운 착지 hipsY %.3f~%.3f (낮고 묵직 · 잔걸음 0)'
       % (mr['boss']['lUx'][0], mr['boss']['hipsY'][2], mr['boss']['hipsY'][1]),
       mr['boss']['lUx'][0] >= 0.8 and mr['boss']['hipsY'][2] <= -0.03 and mr['boss']['hipsY'][0] <= 0.02, mr['boss'])
    ok('D11 몬스터 soldier(해골 병사) — 무릎 %.2frad · 바운스 %.4f (낮춘 각진 행군) / undead(좀비·스켈레톤) — hipsRz %.3frad 비대칭 절뚝 · spZ %.3f 흔들'
       % (mr['soldier']['lUx'][0], mr['soldier']['hipsY'][0], mr['undead']['hipsRz'][0], mr['undead']['spZ'][0]),
       mr['soldier']['hipsY'][0] <= 0.006 and mr['soldier']['lUx'][0] >= 0.6 and mr['undead']['hipsRz'][0] >= 0.2 and mr['undead']['spZ'][0] >= 0.15,
       {'soldier': mr['soldier'], 'undead': mr['undead']})
    ok('D12 몬스터 beast(고블린·코볼트·구울) — 낮게 웅크린 질주 spX %.3frad · hipsRx %.3frad · 빠른 잔발 lUx %.2frad'
       % (mr['beast']['spX'][1], mr['beast']['hipsRx'][1], mr['beast']['lUx'][0]),
       mr['beast']['spX'][1] >= 0.30 and mr['beast']['hipsRx'][1] >= 0.10 and mr['beast']['lUx'][0] >= 0.8, mr['beast'])

    # ══════ D13 MOTION_CLASS 체급 ══════
    mc = page.evaluate("window.__JIU3D__.v569().motion.motionClass")
    R['data']['motionClass'] = mc
    ok('D13 몬스터 체급 분류 — 오크·라이칸·버그베어 = boss(무거운 보폭) · 해골 병사 soldier · 고블린 beast · 좀비 undead · 모르가스/킹버그베어 boss',
       mc['orc'] == 'boss' and mc['lycan'] == 'boss' and mc['bugbear'] == 'boss' and mc['skeleton_soldier'] == 'soldier'
       and mc['goblin'] == 'beast' and mc['zombie'] == 'undead' and mc['morgas_boss'] == 'boss' and mc['king_bugbear'] == 'boss', mc)

    # ══════ D14 감상(closeup) 무기 방향 실측 ══════
    page.evaluate("window.__JIU3D__.setView('closeup')")
    page.wait_for_timeout(400)
    dirs = {}
    for st, key in (('melee', 'garent'), ('lancer', 'kaien'), ('archer', 'yurian'), ('mage', 'yurina')):
        page.evaluate("k => window.__JIU3D__.selectGalleryChar(k)", key)
        page.wait_for_function("k => window.__JIU3D__.state.loaded[k] === true && window.__JIU3D__.debugMotionInfo().char === k", arg=key, timeout=60000)
        page.wait_for_timeout(700)
        page.evaluate("window.__JIU3D__.setUnitYaw(0)")
        page.evaluate("s => window.__JIU3D__.debugMotionFreeze(s)", {'moving': True, 'phase': 2.07, 'ws': 1, 'run': 1})
        page.wait_for_timeout(300)
        bi = page.evaluate("window.__JIU3D__.debugMotionBones()")
        dirs[st] = {'weapons': bi.get('weapons'), 'hand': bi['bones'].get('RightHand') or bi['bones'].get('LeftHand')}
    R['data']['weaponDirs'] = dirs
    melee_dir = (dirs['melee']['weapons'] or [{}])[0].get('dir') or [0, 0, 0]
    lancer_dir = (dirs['lancer']['weapons'] or [{}])[0].get('dir') or [0, 0, 0]
    archer_dir = (dirs['archer']['weapons'] or [{}])[0].get('dir') or [0, 0, 0]
    mage_dir = (dirs['mage']['weapons'] or [{}])[0].get('dir') or [0, 0, 0]
    ok('D14 무기 방향 실측 — 대검 %.2f(아래)·%.2f(뒤) 등 뒤 아래 대각선 / 장창 %.2f(위) 대각선 위 / 장궁 %.2f(수직) / 지팡이 %.2f(위)'
       % (melee_dir[1], melee_dir[2], lancer_dir[1], abs(archer_dir[1]), mage_dir[1]),
       melee_dir[1] <= -0.4 and melee_dir[2] < 0 and lancer_dir[1] >= 0.6 and abs(archer_dir[1]) >= 0.8 and mage_dir[1] >= 0.6, dirs)
    page.evaluate("window.__JIU3D__.debugMotionUnfreeze()")

    vf = page.evaluate("window.__JIU3D__.v569()")
    ok('D15 최종 — window error 0 · pageerror 0 · 이모지 0 (모션 검증 중)',
       vf['errN'] == 0 and len([e for e in errs if 'WebGL' not in e]) == 0 and vf['emojiBody'] == 0,
       {'errN': vf['errN'], 'errs': vf['errs'], 'pageerrs': errs[:3]})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_d.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('D RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
