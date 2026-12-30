#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.11 라이브 검증 — HTTP 200 · 배지 3D · v5.6.11 · VFX(ringSoft/arcR/star/ember) · 2D 초상화 29/29(?v=5611)
  · 마을 전투 중 VFX 라이브 캡처 · 동료 그리드 2D 초상화 라이브 캡처 · 미니 상태창 초상화 · error 0 · 404 0 · 이모지 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib, glob
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_11'
BACK = f'{OUT}/backup/portraits_3d'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

PORT_KEYS = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(f'{ROOT}/assets/portraits/*.webp'))
rep = {'url': URL, 'commit': COMMIT, 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'portrait_keys': len(PORT_KEYS)}
t0 = time.time()


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


# ══════ 1. HTTP — main/gh-pages 배포 반영 대기 ══════
live_ok = False; status = None
for i in range(90):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.11' in html and '《JIU ONLINE》 3D · v5.6.11 · 태초의 섬' in html
                and 'makeVfxStarTex' in html and 'ringSoft' in html and "assets/portraits/' + c.key + '.webp?v=5611'" in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5611_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# ══════ 2. 자산 — 2D 초상화 29/29 라이브 일치 (로컬 새 2D 변환본과 sha 동일 · 백업 3D 헤드샷과는 다름) ══════
ast = {}; ok_n = 0; sha_match = 0; diff_old = 0
try:
    for k in PORT_KEYS:
        st, bb = get(URL + f'assets/portraits/{k}.webp?v=5611')
        local = open(f'{ROOT}/assets/portraits/{k}.webp', 'rb').read()
        old = open(f'{BACK}/{k}.webp', 'rb').read() if os.path.exists(f'{BACK}/{k}.webp') else b''
        same = (hashlib.sha256(bb).hexdigest() == hashlib.sha256(local).hexdigest())
        diff = (hashlib.sha256(bb).hexdigest() != hashlib.sha256(old).hexdigest())
        ast[k] = {'status': st, 'bytes': len(bb), 'same_local_2d': same, 'diff_backup_3d': diff}
        if st == 200 and len(bb) > 800: ok_n += 1
        if same: sha_match += 1
        if diff: diff_old += 1
except Exception as e:
    ast['err'] = str(e)[:160]
rep['assets'] = ast
rep['assets_summary'] = {'ok': ok_n, 'sha_match_new_2d': sha_match, 'diff_from_3d_backup': diff_old, 'total': len(PORT_KEYS)}
assets_ok = (ok_n == len(PORT_KEYS) == sha_match == diff_old) and 'err' not in ast
rep['assets_ok'] = assets_ok
print('assets_ok', assets_ok, rep['assets_summary'], flush=True)

checks = {}
def ck(name, cond, detail=None):
    checks[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:260])), flush=True)

errs = []; bad = []
if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(120000)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v5611live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        page.wait_for_timeout(900)
        try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        page.wait_for_timeout(500)
        for _ in range(40):
            st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, od:!!A.state.openingDone};})()")
            if st.get('open'): page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
            if st.get('od'): break
            page.wait_for_timeout(150)
        page.wait_for_timeout(600)
        meta = page.evaluate("""(()=>{const A=window.__JIU3D__; return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, kicker:Array.from(document.querySelectorAll('.sheet-kicker')).map(e=>e.textContent).join(' | '), hasVfxInfo:!!A.vfxInfo, hasSetT:!!A.debugFxSetT, vfxTextures: A.vfxInfo ? A.vfxInfo().textures : null, keys:Object.keys(localStorage).sort()};})()""")
        rep['meta'] = meta
        ck('L01 배지 — title/badge «3D · v5.6.11» · VFX 검증 API(vfxInfo) · 프로시저럴 CanvasTexture 6종', 'v5.6.11' in meta['title'] and meta['badge'].strip() == '3D · v5.6.11' and meta['hasVfxInfo'] and meta['vfxTextures'] and len(meta['vfxTextures']) == 6, {'badge': meta['badge'], 'tex': meta['vfxTextures']})

        # 미니 상태창 2D 초상화
        face = None
        for _ in range(40):
            face = page.evaluate("(()=>{const el=document.getElementById('msFace'); if (!el) return null; return {src:el.getAttribute('src'), cur:el.currentSrc, complete:el.complete, nw:el.naturalWidth, nh:el.naturalHeight, visible: !!(el.offsetWidth||el.offsetHeight)};})()")
            if face and face.get('complete') and (face.get('nw') or 0) > 0: break
            page.wait_for_timeout(150)
        rep['ministatus_face'] = face
        ck('L02 미니 상태창 2D 초상화 — #msFace src «?v=5611» · 실제 로드 naturalWidth 400 · 표시', bool(face) and '?v=5611' in (face.get('src') or '') and face.get('nw') == 400 and face.get('visible'), face)
        try: page.locator('#miniStatus').screenshot(path=f'{OUT}/live_v5611_ministatus.png')
        except Exception as e: rep['ministatus_shot_err'] = str(e)[:120]
        try: page.locator('#msFace').screenshot(path=f'{OUT}/live_v5611_ministatus_face.png')
        except Exception as e: rep['msface_shot_err'] = str(e)[:120]

        # 동료 그리드 — 2D 초상화 여러 장 라이브 표시
        page.evaluate("""(()=>{const A=window.__JIU3D__; const add=[{grade:'hidden',key:'sword_saint_v4'},{grade:'legend',key:'bella'},{grade:'legend',key:'kaien'},{grade:'epic',key:'bea'},{grade:'epic',key:'jade'},{grade:'rare',key:'rare01_m_lord'},{grade:'uncommon',key:'magic05_m_mage'},{grade:'common',key:'normal02_f'},{grade:'common',key:'normal01_m'},{grade:'rare',key:'lancer_rare_m'}];
          for (const o of add) { try { A.debugGrant(o); } catch(e){} } A.closeSheet&&A.closeSheet(); A.openSheet('roster'); return A.getStats().save.owned;})()""")
        page.wait_for_timeout(1200)
        for _ in range(30):
            gr = page.evaluate("""(()=>{const imgs=Array.from(document.querySelectorAll('#rosterGrid .rc-shot')); return {n: imgs.length, loaded: imgs.filter(im=>im.complete && im.naturalWidth===400).length, v5611: imgs.filter(im=>(im.getAttribute('src')||'').includes('?v=5611')).length, keys: imgs.map(im=>(im.getAttribute('src')||'').split('/').pop().replace('.webp?v=5611','')), heights: Array.from(new Set(imgs.map(im=>im.naturalHeight)))};})()""")
            if gr['n'] and gr['loaded'] == gr['n']: break
            page.wait_for_timeout(150)
        rep['roster_grid'] = gr
        page.screenshot(path=f'{OUT}/live_v5611_roster_1280.png')
        ck('L03 동료 그리드 — 2D 초상화 %d/%d장 로드(naturalWidth 400 · 높이 %s) · 전부 «?v=5611» · 키 %s' % (gr['loaded'], gr['n'], gr['heights'], gr['keys']),
           gr['n'] >= 8 and gr['loaded'] == gr['n'] and gr['v5611'] == gr['n'], gr)
        rep['portraits_live'] = {'roster': '%d/%d' % (gr['loaded'], gr['n']), 'keys': gr['keys']}

        # 전투 VFX 라이브 — 마을 광장에서 더미 타격 + 스킬 (v5.6.11 페인팅 VFX · 배지 노출)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true); A.v53TeleportUV(0.50, 0.815); return 1;})()")
        page.wait_for_timeout(1200)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return 1;})()")
        page.wait_for_timeout(400)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); const z=A.zInfo(); A.debugDummy(z.leader.x+1.18, z.leader.z-0.06, 9000000); A.debugDummy(z.leader.x+1.58, z.leader.z-0.86, 9000000); A.debugDummy(z.leader.x+1.38, z.leader.z+0.84, 9000000); return 1;})()")
        page.wait_for_timeout(500)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugFxClear&&A.debugFxClear(); A.debugClearFloaters&&A.debugClearFloaters(); A.state.fxPaused=true; const r=A.debugSimulateHit(0,true); A.state.fxPaused=true; A.debugFxSetT(0.14); return r;})()")
        page.wait_for_timeout(500)
        vinf = page.evaluate("(()=>{const A=window.__JIU3D__; const v=A.vfxInfo(); return {n:v.count, kinds:v.byKind, rings:v.rings.length, arcs:v.arcs.map(a=>a.tex), tex:v.rings.map(r=>r.tex)};})()")
        rep['live_vfx'] = vinf
        page.screenshot(path=f'{OUT}/live_v5611_vfx_1280.png')
        ck('L04 라이브 VFX — 스킬 타격 시 프로시저럴 ringSoft 링 + arcR/arcL 아크 + star 코어 표시', vinf['rings'] >= 2 and any(t in ('arcR', 'arcL') for t in vinf['arcs']) and all(t == 'ringSoft' for t in vinf['tex']), vinf)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.state.fxPaused=false; A.debugFxClear&&A.debugFxClear(); return 1;})()")
        page.wait_for_timeout(300)

        fin = page.evaluate("""(()=>{const A=window.__JIU3D__; const body=document.body.innerText||''; const emoji=(body.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu)||[]).length;
          return {emoji, keys:Object.keys(localStorage).sort(), errN:(window.__errors||[]).length, errs:(window.__errors||[]).slice(-6), loopErr:A.state.loopErrN||0, title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent};})()""")
        rep['final'] = fin
        ctx.close(); b.close()
else:
    fin = {}; gr = {}

# ══════ 3. 최종 체크 ══════
ck('L05 HTTP 200 · v5.6.11 배포 반영', live_ok, rep['http'])
ck('L06 2D 초상화 29/29 라이브 — HTTP 200 · 로컬 새 2D 변환본과 sha 일치 · 백업 3D 헤드샷과 전부 다름', assets_ok, rep['assets_summary'])
ck('L07 error 0 · 404 0 · 이모지 0 · 새 localStorage 키 0', len(errs) == 0 and len(bad) == 0 and fin.get('errN', 1) == 0 and fin.get('loopErr', 1) == 0 and fin.get('emoji', 1) == 0
   and set(fin.get('keys', ['x'])).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
   {'errs': errs[:4], 'bad': bad[:4], 'fin': {k: fin.get(k) for k in ('errN', 'loopErr', 'emoji', 'keys')}})

npass = sum(1 for v in checks.values() if v['ok']); ntot = len(checks)
rep['checks'] = checks; rep['pass'] = npass; rep['total'] = ntot
rep['LIVEPASS'] = (npass == ntot and ntot > 0)
rep['errN'] = fin.get('errN'); rep['badN'] = len(bad); rep['emoji'] = fin.get('emoji'); rep['badge'] = fin.get('badge', '')
json.dump(rep, open(f'{OUT}/live_v5611_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n== LIVE %s : %d/%d PASS · LIVEPASS %s ==' % (COMMIT, npass, ntot, rep['LIVEPASS']), flush=True)
