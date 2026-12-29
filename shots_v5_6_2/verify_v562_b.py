#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6.2 검증 B (직업별 3D 무기 20종 갤러리 전수 · 예고편 재접속 생략 · v5.6.1 구세이브 100% 호환)"""
import functools, http.server, socketserver, threading, os, json, time, re
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_2'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


httpd = TS(('127.0.0.1', 8737), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'checks': {}, 'info': {}, 'raw': RAW}
errs = []
t0 = time.time()


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:340]) if detail is not None else ''), flush=True)


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page()
    page.set_default_timeout(60000)
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)

    def boot_enter(name, skip_trailer=True, wait_trailer=True):
        page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("(n)=>window.__JIU3D__.enterGame(n)", name)
        page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        opened = False
        if wait_trailer:
            for _ in range(35):
                page.wait_for_timeout(100)
                if page.evaluate("window.__JIU3D__.trailerInfo().open"):
                    opened = True; break
        if skip_trailer and opened:
            page.click('#trailerSkip'); page.wait_for_timeout(300)
        page.wait_for_timeout(700)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(250)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){};})()")
        return opened

    # ── 1. 최초 접속(예고편 1회) → 새로고침 재접속(예고편 생략) ──
    opened1 = boot_enter('v562bverify')
    t1 = page.evaluate("window.__JIU3D__.trailerInfo()")
    opened2 = boot_enter('v562bverify2', skip_trailer=False)
    page.wait_for_timeout(1300)
    t2 = page.evaluate("window.__JIU3D__.trailerInfo()")
    chk('trailer_once_then_skip_on_reload', opened1 is True and t1['seen'] is True and opened2 is False and t2['open'] is False and t2['seen'] is True and t2['hidden'] is True, {'firstOpen': opened1, 'secondOpen': opened2, 'seen': t2['seen']})
    chk('reload_err0', page.evaluate("window.__JIU3D__.v562().errN") == 0 and len(errs) == 0, errs[:4])

    # ── 2. 직업별 3D 무기 — 20종 갤러리 전수 ──
    EXP = {
        'seiren': ('none', 0, True, []), 'jade': ('dual', 2, False, ['RightHand', 'LeftHand']), 'sword_saint_v4': ('sword', 1, False, ['RightHand']),
        'normal01_m': ('sword', 1, False, ['RightHand']), 'normal02_f': ('sword', 1, False, ['RightHand']), 'rare01_m_lord': ('sword', 1, False, ['RightHand']), 'rare02_f_lord': ('sword', 1, False, ['RightHand']),
        'bea': ('sword', 1, False, ['RightHand']), 'serena': ('sword', 1, False, ['RightHand']), 'rowen': ('sword', 1, False, ['RightHand']), 'garent': ('sword', 1, False, ['RightHand']),
        'magic03_m': ('bow', 1, False, ['LeftHand']), 'magic04_f': ('bow', 1, False, ['LeftHand']), 'yurian': ('bow', 1, False, ['LeftHand']), 'elin': ('bow', 1, False, ['LeftHand']),
        'magic05_m_mage': ('staff', 1, False, ['RightHand']), 'magic06_f_mage': ('staff', 1, False, ['RightHand']), 'yurina': ('staff', 1, False, ['RightHand']), 'bella': ('staff', 1, False, ['RightHand']),
        'kaien': ('spear', 1, False, ['RightHand']),
    }
    wres = {}
    for k, (kind, cnt, native, bones) in EXP.items():
        try:
            page.evaluate("(k)=>window.__JIU3D__.setGalleryChar(k)", k)
            page.wait_for_timeout(1250)
            info = page.evaluate("(k)=>window.__JIU3D__.jobWeaponInfo(k)", k)
            wres[k] = info
            page.screenshot(path=f'{RAW}/wpn_{k}.png', clip={'x': 400, 'y': 40, 'width': 480, 'height': 520})
        except Exception as e:
            wres[k] = {'error': str(e)[:120]}
    bad = []
    for k, (kind, cnt, native, bones) in EXP.items():
        i = wres.get(k) or {}
        ok = (i.get('kind') == (None if kind == 'none' else kind)) and i.get('count') == cnt and i.get('hasNativeWeapon') is native
        if cnt > 0:
            ok = ok and all(w.get('parts', 0) >= 3 for w in i.get('weapons', [])) and [w.get('bone') for w in i.get('weapons', [])] == bones
        if not ok: bad.append({'key': k, 'got': {'kind': i.get('kind'), 'count': i.get('count'), 'native': i.get('hasNativeWeapon'), 'bones': [w.get('bone') for w in i.get('weapons', [])], 'parts': [w.get('parts') for w in i.get('weapons', [])]}})
    chk('weapons_all_20_gallery_pass', len(bad) == 0, {'bad': bad})
    chk('weapon_seiren_native_skip_no_duplicate', wres.get('seiren', {}).get('hasNativeWeapon') is True and wres.get('seiren', {}).get('count') == 0, wres.get('seiren'))
    chk('weapon_jade_dual_both_hands', wres.get('jade', {}).get('count') == 2 and [w.get('bone') for w in wres.get('jade', {}).get('weapons', [])] == ['RightHand', 'LeftHand'], wres.get('jade'))

    # ── 3. 전 무기 사거리 계급도 ──
    lad = page.evaluate("window.__JIU3D__.rangeLadder()")
    rng = {x['key']: x['range'] for x in lad}
    ok_rng = (2.05 <= rng['magic03_m'] <= 2.15 and 2.05 <= rng['yurian'] <= 2.15 and 2.05 <= rng['elin'] <= 2.15 and 2.05 <= rng['magic04_f'] <= 2.15
             and 1.95 <= rng['magic05_m_mage'] <= 2.00 and 1.95 <= rng['magic06_f_mage'] <= 2.00 and 1.95 <= rng['yurina'] <= 2.00 and 1.95 <= rng['bella'] <= 2.00
             and 0.92 <= rng['kaien'] <= 1.05
             and all(0.68 <= rng[k] <= 0.76 for k in ['karina', 'normal01_m', 'normal02_f', 'bea', 'sword_saint_v4', 'garent']) and rng['rare01_m_lord'] == 0.70 and rng['rare02_f_lord'] == 0.70
             and 0.56 <= rng['jade'] <= 0.58 and 0.56 <= rng['seiren'] <= 0.58
             and min(rng[k] for k in ['magic03_m', 'yurian', 'elin', 'magic04_f']) > max(rng[k] for k in ['magic05_m_mage', 'magic06_f_mage', 'yurina', 'bella'])
             and min(rng[k] for k in ['magic05_m_mage', 'magic06_f_mage', 'yurina', 'bella']) > rng['kaien'] > max(rng[k] for k in ['karina', 'normal01_m', 'garent', 'rare01_m_lord']) > max(rng['jade'], rng['seiren']))
    chk('range_ladder_all_classes', ok_rng, rng)

    # ── 4. v5.6.1 구세이브 100% 호환 (신규 필드 제거 후 재로드) ──
    before = page.evaluate("(()=>{ const s=JSON.parse(localStorage.getItem('jiu3d_v5_save')); return { name:s.name, lumen:s.lumen, owned:s.owned.length, keys:Object.keys(localStorage), hasKnight: !!s.knightSkills }; })()")
    old_save = page.evaluate("""(()=>{ const s=JSON.parse(localStorage.getItem('jiu3d_v5_save'));
      ['teleportScrolls','bossCdUntil','eliteCdUntil','enhCdUntil','trailerSeen','knightSkills','duelRest','duelNextEventAt'].forEach(k => { delete s[k]; });
      (s.owned || []).forEach(c => { delete c.knightInfo; });
      localStorage.setItem('jiu3d_v5_save', JSON.stringify(s));
      return { keys: Object.keys(s).length, name: s.name, lumen: s.lumen, owned: (s.owned||[]).length }; })()""")
    opened3 = boot_enter('v562bverify2', skip_trailer=True, wait_trailer=True)
    after = page.evaluate("""(()=>{ const s=JSON.parse(localStorage.getItem('jiu3d_v5_save'));
      const v=window.__JIU3D__.v562(); const v5=window.__JIU3D__.v561();
      return { name:s.name, lumen:s.lumen, owned:s.owned.length, keys:Object.keys(localStorage),
        teleportScrolls:s.teleportScrolls, bossCdUntil:s.bossCdUntil, eliteCdUntil:s.eliteCdUntil, enhCdUntil:s.enhCdUntil, trailerSeen:s.trailerSeen, duelRest:s.duelRest, duelNextEventAt:s.duelNextEventAt,
        hasKnightSkills: !!s.knightSkills, knightSchema: s.knightSkills && s.knightSkills.schema,
        knightInfoOnOwned: (s.owned||[]).filter(c => c.knightInfo).length,
        errN: v.errN, errs: v.errs, emoji: v5.emojiBody, loopErr: v5.loopErrN, badge: v.badge, v: v.version }; })()""")
    chk('save_v561_compat_defaults', after['name'] == before['name'] and after['lumen'] == before['lumen'] and after['owned'] == before['owned']
        and after['teleportScrolls'] == 0 and isinstance(after['bossCdUntil'], dict) and after['bossCdUntil'].get('boss_island') == 0 and after['bossCdUntil'].get('boss_catacomb') == 0
        and after['eliteCdUntil'] == 0 and after['enhCdUntil'] == 0 and after['duelNextEventAt'] == 0 and isinstance(after['duelRest'], dict)
        and isinstance(after['trailerSeen'], bool) and after['hasKnightSkills'] is True and after['knightSchema'] == 'jiu3d_knight_skills_v562', after)
    chk('save_v561_compat_no_new_keys_err0', set(after['keys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}) and after['errN'] == 0 and after['emoji'] == 0 and after['loopErr'] == 0 and len(errs) == 0 and after['badge'] == '3D · v5.6.2' and after['v'] == 'v5.6.2',
        {'keys': after['keys'], 'errN': after['errN'], 'errs': after['errs'], 'jsErrs': errs[:4], 'emoji': after['emoji'], 'badge': after['badge']})
    rep['info']['weapons'] = {k: {'kind': (v or {}).get('kind'), 'count': (v or {}).get('count'), 'bones': [w.get('bone') for w in (v or {}).get('weapons', [])], 'parts': [w.get('parts') for w in (v or {}).get('weapons', [])]} for k, v in wres.items()}
    ctx.close()
    b.close()

rep['elapsed_s'] = round(time.time() - t0, 1)
rep['passed'] = sum(1 for v in rep['checks'].values() if v)
rep['total'] = len(rep['checks'])
with open(f'{OUT}/v5_6_2_verify_b.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print('RESULT', rep['passed'], '/', rep['total'], 'elapsed', rep['elapsed_s'], 'FAILS:', [k for k, v in rep['checks'].items() if not v])
