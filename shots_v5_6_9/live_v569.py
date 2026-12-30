#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.9 라이브 검증 — HTTP 200 · 배지 3D · v5.6.9 · A.v569 훅 · 관문길 자산 18종 200 · 카리나/모르가나 초상화 200
 · 관문길 148슬롯 증원(5구역 23~35 · 생존 ≥90) · 탭 «관문길» 중복 제거 · 좌상단 2.1s 겹침 0px · 지휘 highway 추천/이동
 · 모션 계측(팔 흔들림 ≤0.07 · spX ≤0.21) · error 0 · 404 0 · emoji 0 · LIVEPASS"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_9'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
HW_FILES = [f'tile_r{r}_c{c}.webp' for r in range(2) for c in range(5)] + ['walkable_mask.png', 'shade_occl_mask.png', 'alive_mask.png', 'water_flow_mask.png', 'highway_alive_base.webp', 'minimap_highway_v2.jpg', 'portals.json', 'mask_highway_v2_meta.json']
rep = {'url': URL}; t0 = time.time()


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


live_ok = False; status = None; html = ''
for i in range(75):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        has_v = ('3D · v5.6.9' in html and '《JIU ONLINE》 3D · v5.6.9 · 태초의 섬' in html and 'A.v569' in html
                 and 'HIGHWAY_SPAWN_PLANS' in html and 'ALLY_CARRY' in html and 'ccAutoTravelTick' in html and 'highway_all' in html)
        if status == 200 and has_v:
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v569_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

ast = {}
try:
    for f in HW_FILES:
        st, bb = get(URL + 'assets/maps/highway_v2/' + f)
        ast[f] = {'status': st, 'bytes': len(bb)}
    for nm, p in (('_portrait_karina', 'assets/portraits/karina.webp'), ('_portrait_morgana', 'assets/portraits/morgana.webp'),
                  ('_weapon_greatsword', 'assets/weapons/greatsword_opt.glb'), ('_weapon_staff', 'assets/weapons/staff_opt.glb'),
                  ('_model_garent', 'assets/garent_h35_opt.glb'), ('_cmd_core', 'assets/jiu3d_command_core.js')):
        st, bb = get(URL + p)
        ast[nm] = {'status': st, 'bytes': len(bb)}
except Exception as e:
    ast['err'] = str(e)[:160]
rep['assets'] = ast
assets_ok = ('err' not in ast) and all(ast.get(f, {}).get('status') == 200 and ast[f]['bytes'] > 500 for f in HW_FILES) \
    and all(ast.get(k, {}).get('status') == 200 for k in ('_portrait_karina', '_portrait_morgana', '_weapon_greatsword', '_weapon_staff', '_model_garent', '_cmd_core'))
rep['assets_ok'] = assets_ok
print('assets_ok', assets_ok, sum(1 for f in HW_FILES if ast.get(f, {}).get('status') == 200), '/', len(HW_FILES), flush=True)

if live_ok:
    errs = []; bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(120000)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=150000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=240000)
        page.evaluate("window.__JIU3D__.enterGame('v569live')"); page.wait_for_timeout(600)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        for _ in range(40):
            page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
            if tr and tr.get('open'):
                page.click('#trailerSkip'); break
        page.wait_for_timeout(1200)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
        page.wait_for_timeout(400)
        v0 = page.evaluate("window.__JIU3D__.v569()")
        rep['boot'] = {'version': v0['version'], 'title': v0['title'], 'badge': v0['badge'], 'kicker': v0['kicker'], 'errN': v0['errN'], 'emoji': v0['emojiBody'], 'keys': v0['saveKeys'], 'tabs': [t['text'] for t in v0['tab569']]}
        # 탭 · 배지
        rep['tabs'] = v0['tab569']; rep['ms'] = v0['ms569']
        # 관문길 진입 + 증원
        page.evaluate("window.__JIU3D__.debugSetLumen(500); window.__JIU3D__.debugSetLevel(12); window.__JIU3D__.debugNoSpawn(false)")
        page.click('.map-tab[data-map="highway"]')
        page.wait_for_function("(()=>{const A=window.__JIU3D__; return A.state.map==='highway' && !A.debugFadeState().active;})()", timeout=40000)
        page.evaluate("window.__JIU3D__.debugTimeMul(4)")
        g0 = page.evaluate("window.__JIU3D__.state.gameT")
        page.wait_for_function("g => window.__JIU3D__.state.gameT > g + 10", arg=g0, timeout=240000)
        v = page.evaluate("window.__JIU3D__.v569()")
        z5 = {k: v['hwAlive'].get(k, 0) for k in ('hw_west', 'hw_plaza', 'hw_gate', 'hw_bridge', 'hw_exit')}
        rep['highway'] = {'map': v['map'], 'zone': v['zone'], 'title': v['title'], 'lumen': v['lumen'], 'boat': v['boat'],
                          'spawn': v['hwSpawn'], 'alive': v['hwAlive'], 'zones': z5, 'mmDots': v['mmDots'], 'fps': v['fps'],
                          'tabs': [t['text'] for t in v['tab569']], 'ms': v['ms569']}
        page.evaluate("window.__JIU3D__.debugTimeMul(1)")
        page.screenshot(path=f'{OUT}/live_v569_highway.png')
        # 지휘 추천
        recs = {}
        for lv in (1, 12, 23):
            page.evaluate("lv => window.__JIU3D__.debugSetLevel(lv)", lv)
            recs[lv] = page.evaluate("window.__JIU3D__.debugCmdAuto()")
        rep['cmd'] = {'zones3d': v['cmd']['zones3d'], 'recs': {k: {'map': r.get('map'), 'zone': r.get('zoneId'), 'recLv': r.get('recLv')} for k, r in recs.items()}}
        # 모션 계측 (라이브 파일)
        mv = page.evaluate("""() => { const A=window.__JIU3D__; const K={melee:'garent',saint:'sword_saint_v4',lancer:'kaien',seiren:'seiren',archer:'yurian',mage:'yurina'};
          const out={}; for (const st in K){ out[st]=[]; for (let i=0;i<24;i++) for (let ti=0;ti<4;ti++){ const r=A.debugMoveProbe(K[st], i*Math.PI*2/24, 1, 1, false, ti*1.083); out[st].push(r.lp); } }
          const atk={}; for (const st in K){ atk[st]=[]; for (let cb=0;cb<3;cb++) for (let i=0;i<=20;i++){ const r=A.debugPoseProbe(K[st], cb, i/20, 1, false); atk[st].push(r.lp); } }
          const arm=0; let worstArm=0, worstSpX=0, worstSpZ=0, worstHx=0;
          for (const st in out){ const arr=out[st]; for (const k of ['lAx','rAx','lAz','rAz','lFx','rFx','lHx','lHz','rHx','rHz']) { const vs=arr.map(a=>a[k]); worstArm=Math.max(worstArm, Math.max(...vs)-Math.min(...vs)); } }
          for (const st in atk){ for (const a of atk[st]) { worstSpX=Math.max(worstSpX, Math.abs(a.spX)); worstSpZ=Math.max(worstSpZ, Math.abs(a.spZ)); worstHx=Math.max(worstHx, Math.abs(a.hipsRx)); } }
          return {armSwing:+worstArm.toFixed(3), spX:+worstSpX.toFixed(3), spZ:+worstSpZ.toFixed(3), hipsRx:+worstHx.toFixed(3), motion: A.v569().motion.motionClass}; }""")
        rep['motion'] = mv
        vf = page.evaluate("window.__JIU3D__.v569()")
        real_errs = [e for e in (vf['errs'] or []) if 'WebGL 컨텍스트' not in e]
        rep['final'] = {'errN': vf['errN'], 'realErrs': real_errs, 'loopErrN': vf['loopErrN'], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys'], 'scrollPrice': vf['scrollPrice'], 'map': vf['map']}
        rep['errs_page'] = errs[:5]; rep['http_bad'] = bad[:8]
        b.close()

hw = rep.get('highway', {}); ms = rep.get('ms', {}); mo = rep.get('motion', {}); cm = rep.get('cmd', {})
sp = hw.get('spawn', {}) or {}
checks = {
    'http_200_v569': live_ok and rep['http']['status'] == 200,
    'assets_200': assets_ok,
    'version_badge_kicker': rep.get('boot', {}).get('version') == 'v5.6.9' and rep['boot']['badge'].strip() == '3D · v5.6.9' and 'v5.6.9' in rep['boot']['kicker'],
    'tab_no_duplicate': hw.get('tabs', [None, None, None])[2:] == ['관문길'] and '관문 관문길' not in ' '.join(hw.get('tabs') or []),
    'ms_badge_no_overlap': (ms.get('ovIcon', {}) or {}).get('x', 1) * (ms.get('ovIcon', {}) or {}).get('y', 1) == 0 and (ms.get('skt') or {}).get('y', 0) >= (ms.get('icon') or {}).get('b', 99) - 1,
    'highway_spawn_148': sp.get('zoneId') == 'highway_all' and (sp.get('slots', 0) - (sp.get('perZone', {}) or {}).get('ambient', 0)) == 148 and sp.get('camps', 0) >= 38,
    'highway_alive_90': (hw.get('alive', {}) or {}).get('total', 0) >= 90 and all(x >= 8 for x in (hw.get('zones') or {}).values()),
    'highway_mask1': (hw.get('alive', {}) or {}).get('maskBad', 1) == 0,
    'command_highway_rec': any(z['id'] == 'highway' and z['recLv'] == 10 for z in (cm.get('zones3d') or []))
        and (cm.get('recs', {}).get(12, {}) or {}).get('map') == 'highway' and (cm.get('recs', {}).get(23, {}) or {}).get('map') == 'catacomb'
        and (cm.get('recs', {}).get(1, {}) or {}).get('map') == 'island',
    'motion_arm_le_007': mo.get('armSwing') is not None and mo.get('armSwing') <= 0.07,
    'motion_attack_clamp': mo.get('spX') is not None and mo['spX'] <= 0.21 and mo.get('spZ') is not None and mo['spZ'] <= 0.12 and mo.get('hipsRx') is not None and mo['hipsRx'] <= 0.05,
    'monster_class': (mo.get('motion', {}) or {}).get('orc') == 'boss' and (mo.get('motion', {}) or {}).get('skeleton_soldier') == 'soldier',
    'error_0_404_0_emoji_0': len(rep.get('final', {}).get('realErrs', [1])) == 0 and rep['final'].get('loopErrN') == 0 and len(rep.get('errs_page', [])) == 0 and len(rep.get('http_bad', [])) == 0 and rep['final'].get('emoji') == 0,
    'keys_no_new': set(rep.get('final', {}).get('keys', [])).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
}
rep['checks'] = checks
rep['LIVEPASS'] = all(checks.values())
json.dump(rep, open(f'{OUT}/live_v569_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CHECKS', json.dumps(checks, ensure_ascii=False))
print('LIVEPASS', rep['LIVEPASS'])
