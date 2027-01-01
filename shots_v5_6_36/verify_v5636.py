#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.36 — 검증 (로컬 기본 · --live 로 GitHub Pages 라이브).
   static(자산·버전·코드 앵커) + Playwright 실기기
   · ① 카리나 지팡이 (#78925) — 인게임·갤러리·D안
   · ② 심연 오우거 약탈왕(영웅) 편입 — 도감/모델/스킬/슬롯/갤러리/D안 + 「심연의 분쇄격」 4×4 플립북·데칼·링·판정(광역·넉백·경직·히트스톱)
   · ③ 루멘 몹 28변형 0크레딧 무기 소켓 (28/28 장착·루멘 1층 실스폰 변형)
   · ④ 망토 바람 GLSL 셰이더 (컴파일 오류 0 · 이동 시 uSpeed>0 · 정지 시 uSpeed→0) · 엘린 에메랄드 그린 망토 교체
   · ⑤ 던전 내부 라벨 「실시간」 → 남은 시간 MM:SS 실시간 카운트다운 (#79215)
   · ⑥ 새로고침 시 던전 자동 유지 (#79226) — lumen_f1 입장 → reload → lumen_f1
   · 회귀: 루멘 1층 8초 체류 · 히든 v2 · 콘솔 오류 0 · 404 0
   사용: python3 shots_v5_6_36/verify_v5636.py            (로컬 127.0.0.1:8991)
         python3 shots_v5_6_36/verify_v5636.py --live    (https://likeljh1113.github.io/jiu-3d-test/)
"""
import os, sys, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'shots_v5_6_32', '_work'))
from harness import *
from PIL import Image
from playwright.sync_api import sync_playwright

LIVE = '--live' in sys.argv
PART = 'all'
for _a in sys.argv[1:]:
    if _a.startswith('--part='): PART = _a.split('=', 1)[1]
BASE = 'https://likeljh1113.github.io/jiu-3d-test/' if LIVE else 'http://127.0.0.1:8991/'
OUT = f'{ROOT}/shots_v5_6_36'
RAW = f'{OUT}/raw' if not LIVE else f'{OUT}/raw_live'
os.makedirs(RAW, exist_ok=True)
REPORT = f'{OUT}/verify_v5636_report.json' if not LIVE else f'{OUT}/live_v5636_report.json'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE, 'live': LIVE}, 'checks': {}}
P = [0]; F = [0]
try:
    if os.path.exists(REPORT):
        _old = json.load(open(REPORT, encoding='utf-8'))
        if _old.get('meta', {}).get('base') == BASE:
            R['checks'] = _old.get('checks', {})
            for _v in R['checks'].values():
                (P if _v['ok'] else F)[0] += 1
except Exception:
    pass


def ok(name, cond, detail=None):
    prev = R['checks'].get(name)
    if prev is not None:
        (P if prev['ok'] else F)[0] -= 1
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (P if cond else F)[0] += 1
    json.dump(R, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(('PASS ' if cond else 'FAIL ') + '[%3ds] ' % (time.time() - T0) + name + ('' if detail is None else ' | ' + str(detail)[:250]), flush=True)


def sha1f(p): return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def shot(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=25000); return True
        except Exception as e:
            pg.wait_for_timeout(350)
    return False


# ══════════ 1) STATIC ══════════
def static_checks():
    idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
    cat = open(f'{ROOT}/assets/cathedral_2d_v5614.js', encoding='utf-8').read()
    ok('S01_index_version_5636', 'v5.6.36 · 태초의 섬' in idx and '3D · v5.6.36' in idx and 'v5.6.35 · 태초의 섬' not in idx and "var ASSET_VER = '5636';" in cat,
       {'title': 'v5.6.36 · 태초의 섬' in idx, 'badge': '3D · v5.6.36' in idx, 'assetVer': "var ASSET_VER = '5636';" in cat})
    # ① 카리나 지팡이
    jw0 = idx.index('const JOB_WEAPON = {')
    jw = idx[jw0:jw0 + 5000]
    ok('S02_karina_weapon_staff', "karina: 'staff'" in jw and 'jiu_cape_wind_v1.js?v=5636' in idx and 'lumen_mob_weapon_sockets.js?v=5636' in idx,
       {'karinaStaff': "karina: 'staff'" in jw, 'capeWindJs': 'jiu_cape_wind_v1.js?v=5636' in idx, 'lumenJs': 'lumen_mob_weapon_sockets.js?v=5636' in idx})
    # ② 오우거 약탈왕 자산
    files = {
        'portrait': f'{ROOT}/assets/portraits/abyssal_ogre_king.webp',
        'cutout': f'{ROOT}/assets/fullbody_2d/fb_abyssal_ogre_king_cutout.webp',
        'sheet': f'{ROOT}/assets/vfx/ogre_king_crush_sheet_4x4.webp',
        'decal': f'{ROOT}/assets/vfx/ogre_king_crush_decal.webp',
        'icon': f'{ROOT}/assets/icons/ogre_crush.webp',
        'glb': f'{ROOT}/assets/abyssal_ogre_king_h35_opt.glb',
    }
    sz = {k: (os.path.getsize(p) if os.path.exists(p) else 0) for k, p in files.items()}
    di = {k: (Image.open(p).size if os.path.exists(p) and k != 'glb' else None) for k, p in files.items()}
    tripo = sha1f('/workspace/work/aden-idle-rpg/tripo_20270101_lumen_f45_unarmed_4/opt/abyssal_ogre_king_h35_opt.glb') if os.path.exists('/workspace/work/aden-idle-rpg/tripo_20270101_lumen_f45_unarmed_4/opt/abyssal_ogre_king_h35_opt.glb') else '8a297c48cb6231bf1c994473d511435f8cc311e8'
    ok('S03_ogre_hero_assets', all(v > 10000 for v in sz.values()) and di['sheet'] == (1024, 1024) and di['decal'] == (1024, 1024) and di['icon'] == (256, 256) and di['portrait'] == (512, 512) and di['cutout'] == (864, 1152) and sha1f(files['glb']) == tripo,
       {'sizes': sz, 'dim': {k: di[k] for k in ('portrait', 'cutout', 'sheet', 'decal', 'icon')}, 'glbSha1': sha1f(files['glb'])})
    ok('S04_ogre_registered_in_index', "key: 'abyssal_ogre_king'" in idx and "name: '심연 오우거 약탈왕'" in idx and 'ogre_crush' in idx and 'v5636OgreCrush' in idx and 'assets/icons/ogre_crush.webp?v=5636' in idx and 'abyssal_ogre_king_h35_opt.glb' in idx,
       {'named': "key: 'abyssal_ogre_king'" in idx, 'crushSkill': 'ogre_crush' in idx, 'fn': 'v5636OgreCrush' in idx, 'icon': 'assets/icons/ogre_crush.webp?v=5636' in idx, 'glb': 'abyssal_ogre_king_h35_opt.glb' in idx})
    # ③ 루멘 몹 28변형 스펙
    sp = json.loads(open(f'{ROOT}/assets/lumen_mob_weapon_sockets.js', encoding='utf-8').read().split('{', 1)[1].rsplit('}', 1)[0].join(['{', '}']))
    vs = sp.get('variants', [])
    props = sorted({it['prop'] for v in vs for it in v['items'] if it.get('type') == 'prop'})
    glbs = sorted({it['asset'] for v in vs for it in v['items'] if it.get('type') == 'glb'})
    missg = [g for g in glbs if not os.path.exists(f'{ROOT}/assets/weapons/{g}_opt.glb')]
    ok('S05_lumen_28_variants_spec', len(vs) == 28 and len(props) == 8 and len(glbs) == 5 and not missg and all(os.path.exists(f'{ROOT}/assets/weapons/{g}_opt.glb') for g in glbs) and all(v.get('verification', {}).get('sockets_ok') for v in vs),
       {'variants': len(vs), 'props8': props, 'glbs5': glbs, 'missingGlb': missg, 'pool': 'GLB 6종 중 5종 · 절차 소품 9종 중 8종 사용(토치 미사용)'})
    # ④ 망토 바람 셰이더 · 엘린 그린 망토
    elin_src = '/workspace/work/aden-idle-rpg/preview_20270101_elin_green_cape/opt/cape_open_elin_green_opt.glb'
    elin_sha = sha1f(elin_src) if os.path.exists(elin_src) else '77346b4fd850bcf6626140698153b37626b143d4'
    ok('S06_cape_wind_and_elin_green',
       os.path.exists(f'{ROOT}/assets/jiu_cape_wind_v1.js') and 'JIU_CAPE_WIND.apply(m)' in idx and 'JIU_CAPE_WIND.tick(u.rig.capeV2.inst, t, u._capeWindSp)' in idx and '_capeWindSp' in idx
       and "assets/cape_open_elin_green_opt.glb" in idx and 'sx: 0.8500, sy: 0.7700, sz: 0.8500, tx: 0.0249, ty: 0.0400, tz: 0.0410' in idx
       and os.path.exists(f'{ROOT}/assets/cape_open_elin_green_opt.glb') and sha1f(f'{ROOT}/assets/cape_open_elin_green_opt.glb') == elin_sha,
       {'capeJs': os.path.exists(f'{ROOT}/assets/jiu_cape_wind_v1.js'), 'apply': 'JIU_CAPE_WIND.apply(m)' in idx, 'tick': 'JIU_CAPE_WIND.tick(u.rig.capeV2.inst, t, u._capeWindSp)' in idx, 'elinUrl': 'assets/cape_open_elin_green_opt.glb' in idx, 'elinSha': sha1f(f'{ROOT}/assets/cape_open_elin_green_opt.glb')})
    # ⑤ 던전 라벨 실시간→MM:SS · ⑥ 새로고침 던전 유지
    ok('S07_dungeon_label_and_persist_code',
       'id="mmLabelLive"' in idx and 'id="mmDungeonLeft"' in idx and 'function v5636DungeonLabel' in idx and 'save.activeDungeonMap' in idx and 'function v5636RestoreActiveDungeon' in idx and 'v5636BootRestore();' in idx and '>실시간<' in idx
       and 'save.lastMapId = key' in idx and 'function v5636RestoreLastMapId' in idx and 'state.ccAutoHold = { map: m,' in idx and 'save.lastPosById' in idx,
       {'liveId': 'id="mmLabelLive"' in idx, 'timerId': 'id="mmDungeonLeft"' in idx, 'fnLabel': 'function v5636DungeonLabel' in idx, 'activeMap': 'save.activeDungeonMap' in idx, 'restoreFn': 'function v5636RestoreActiveDungeon' in idx, 'bootCall': 'v5636BootRestore();' in idx, 'lastMapId': 'save.lastMapId = key' in idx, 'lastMapFn': 'function v5636RestoreLastMapId' in idx, 'autoHold': 'state.ccAutoHold = { map: m,' in idx, 'posById': 'save.lastPosById' in idx})
    # ⑦ 소스(3D 파이프라인)에 남은 v5.6.35 구버전 표기 0 — 신규 4건 파일 존재
    ok('S08_new_assets_exist', all(os.path.exists(p) for p in [
        f'{ROOT}/assets/lumen_mob_weapon_sockets.js', f'{ROOT}/assets/jiu_cape_wind_v1.js', f'{ROOT}/assets/cape_open_elin_green_opt.glb',
        f'{ROOT}/assets/portraits/abyssal_ogre_king.webp', f'{ROOT}/assets/fullbody_2d/fb_abyssal_ogre_king_cutout.webp', f'{ROOT}/assets/icons/ogre_crush.webp']), None)
    return idx


# ══════════ 2) Playwright 실기기 ══════════
def boot_after(pg, tag):
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(30):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        break
    try:
        pg.evaluate("()=>{ const tm=document.getElementById('trailerModal'); if(tm){ tm.hidden=true; tm.style.display='none'; } const tv=document.getElementById('trailerVideo'); if(tv){ try{tv.pause();}catch(e){} } return 1; }")
    except Exception:
        pass
    pg.evaluate("()=>{ try { const A=window.__JIU3D__; A.debugCloseAll && A.debugCloseAll(); } catch(e){} return 1; }")
    return pg


def run_browser():
    errs = []; bad = []; reqs = []; shaderErrs = []
    GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
          '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
    httpd = None
    with sync_playwright() as p:
        if not LIVE:
            httpd = start_server(port=8991)
        br = p.chromium.launch(headless=True, args=GL)
        ctx = br.new_context(viewport={'width': 1440, 'height': 810})
        pg = ctx.new_page(); pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))

        def on_console(m):
            if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text:
                errs.append('console:' + m.text[:200])
            if any(k in m.text for k in ('WebGLProgram', 'shader', 'Shader', 'GLSL')):
                if m.type == 'error' or 'ERROR' in m.text or 'error' in m.text:
                    _where = '@%.1fs last=%s' % (time.time() - T0, (list(R['checks'].keys())[-1] if R['checks'] else 'boot'))
                    shaderErrs.append(_where + ' :: ' + m.text[:4000])
                    try: open(f'{RAW}/shader_err_{len(shaderErrs)}.txt', 'w', encoding='utf-8').write(_where + '\n' + m.text)
                    except Exception: pass
        pg.on('console', on_console)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        pg.on('request', lambda r: reqs.append(r.url) if ('cape_open_elin' in r.url or 'jiu_cape_wind' in r.url or 'lumen_mob_weapon' in r.url or 'ogre_king_crush' in r.url or 'ogre_crush' in r.url or 'abyssal_ogre_king' in r.url) else None)

        pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
        boot_after(pg, 'v5636a')

        # ── B01 버전 ──
        info = pg.evaluate("()=>{ const A=window.__JIU3D__; return {ready:A.state.ready, playing:A.state.playing, api:!!A.v5636, ver:A.v5636?A.v5636.version():null}; }")
        ver = info.get('ver') or {}
        ok('B01_boot_v5636', info['ready'] and info['api'] and ver.get('build') == 'v5.6.36' and ver.get('badge') == '3D · v5.6.36' and 'v5.6.36' in (ver.get('title') or '') and ver.get('assetVer') == '5636' and ver.get('errors') == 0 and ver.get('lumenSpec') is True and ver.get('capeWind') is True,
           {'ver': ver})

        # ── ⓪ 충돌 마스크(#79577·#79602): 대형 마스크도 다운스케일(≤2560) 로드 · walk/shade 로드 · 1원칙(walk0∩shade>0 = 0) ──
        mk0 = pg.evaluate("()=>window.__JIU3D__.maskInfo()")
        ov0 = pg.evaluate("()=>window.__JIU3D__.maskOverlapScan()")
        ok('B01b_mask_island_downscaled_loaded',
           mk0.get('state') == 'loaded' and mk0.get('loaded') is True and mk0.get('shadeLoaded') is True and mk0.get('mapKey') == 'island' and mk0.get('maskKeyOk', True) is not False
           and (mk0.get('info') or {}).get('w') == 4224 and (mk0.get('info') or {}).get('h') == 2376 and max((mk0.get('info') or {}).get('readW') or 99999, (mk0.get('info') or {}).get('readH') or 99999) <= 2560
           and abs((mk0.get('info') or {}).get('walkFrac', 0) - 0.739) < 0.012 and (mk0.get('info') or {}).get('attempt') == 1 and ov0 and ov0.get('overlapWalk0ShadeGt0') == 0,
           {'mask': mk0, 'overlap': ov0})

        # ── ① 카리나 지팡이: 기본(갤러리 유닛) → 인게임 → 갤러리 → D안 ──
        k0 = pg.evaluate("()=>window.__JIU3D__.v5636.karina()")
        w0 = ((k0.get('info') or {}).get('weapons') or [{}])[0]
        ok('B02_karina_default_staff', k0.get('kind') == 'staff' and k0.get('asset') == 'staff' and k0.get('label') == '지팡이' and w0.get('source') == 'glb' and w0.get('ready') is True and w0.get('filled') is True,
           {'kind': k0.get('kind'), 'asset': k0.get('asset'), 'weapon': w0})
        pg.evaluate("()=>{ const A=window.__JIU3D__; try { A.v5632.setLeaderKey('karina'); } catch(e){} return 1; }")
        pg.wait_for_timeout(2200)
        k1 = pg.evaluate("()=>window.__JIU3D__.v5636.karina()")
        w1 = ((k1.get('info') or {}).get('weapons') or [{}])[0]
        ok('B03_karina_ingame_staff', k1.get('kind') == 'staff' and w1.get('asset') == 'staff' and w1.get('ready') is True and w1.get('filled') is True and w1.get('bone') == 'RightHand', {'weapon': w1})
        shot(pg, f'{RAW}/v5636_karina_field.png')
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setGalleryChar('karina'); A.setView('closeup'); return 1; }")
        pg.wait_for_timeout(2600)
        k2 = pg.evaluate("()=>window.__JIU3D__.v5636.karina()")
        w2 = ((k2.get('info') or {}).get('weapons') or [{}])[0]
        ok('B04_karina_gallery_staff', k2.get('kind') == 'staff' and w2.get('asset') == 'staff' and w2.get('ready') is True and w2.get('filled') is True, {'weapon': w2})
        shot(pg, f'{RAW}/v5636_karina_gallery.png')
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setView('battle'); A.debugCloseAll&&A.debugCloseAll(); try { A.debugClearGallery && A.debugClearGallery(); } catch(e){} return 1; }")
        pg.wait_for_timeout(800)
        pg.evaluate("()=>{ const A=window.__JIU3D__; try { A.debugOpenWheel && A.debugOpenWheel(); } catch(e){} return 1; }")
        pg.wait_for_timeout(1700)
        dan_k = pg.evaluate("()=>{ const gw=document.getElementById('gearWheel'); return {open: !!(gw && !gw.hidden), center: (document.getElementById('gwCenter')||{}).textContent||'', text: (gw||{}).innerText||''}; }")
        kw_dan = pg.evaluate("()=>window.__JIU3D__.v5636.karina()")
        ok('B05_karina_dan_staff', dan_k['open'] and '카리나' in dan_k['center'] and kw_dan.get('kind') == 'staff' and ((kw_dan.get('info') or {}).get('weapons') or [{}])[0].get('ready') is True, {'center': dan_k['center'], 'open': dan_k['open'], 'weapon': kw_dan.get('kind')})
        shot(pg, f'{RAW}/v5636_karina_dan.png')
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); return 1; }")
        pg.wait_for_timeout(600)

        # ── ② 심연 오우거 약탈왕 등록 정보 ──
        og = pg.evaluate("()=>window.__JIU3D__.v5636.ogre()")
        ok('B06_ogre_registry_epic_unique',
           og['named'] and og['named']['grade'] == 'epic' and og['named']['name'] == '심연 오우거 약탈왕' and og['named']['cm'] == 260 and og['named']['job'] == '약탈왕'
           and og['inEpicPool'] and og['inNamedModelKeys'] and og['inRigged'] and og['hdSkip'] and og['inFusion'] and og['galleryChip']
           and og['model'] and og['model']['grade'] == 'epic' and og['model']['url'] == 'assets/abyssal_ogre_king_h35_opt.glb'
           and og['skill'] and og['skill']['id'] == 'ogre_crush' and og['skill']['name'] == '심연의 분쇄격' and og['skill']['mp'] == 30 and og['skill']['cdMs'] == 20000 and og['skill']['kind'] == 'crush' and og['skill']['unique'] is True
           and og['order'] == ['ogre_crush'] and og['uniqueInCodex'],
           {'named': og['named'], 'model': og['model'], 'skill': og['skill'], 'flags': {k: og[k] for k in ('inEpicPool', 'inNamedModelKeys', 'inRigged', 'hdSkip', 'inFusion', 'galleryChip', 'uniqueInCodex')}})
        ok('B07_ogre_vfx_assets_loaded', og['assets'].get('sheet', {}).get('loaded') is True and og['assets'].get('sheet', {}).get('w') == 1024 and og['assets'].get('decal', {}).get('loaded') is True and og['assets'].get('decal', {}).get('w') == 1024,
           {'assets': og['assets'], 'consts': og['consts']})

        # ── 영웅 편성 + 슬롯 ──
        mk = pg.evaluate("()=>window.__JIU3D__.v5636.makeHero(true, 30)")
        ogre_cid = (mk or {}).get('id')
        pg.wait_for_timeout(3200)
        par = pg.evaluate("()=>window.__JIU3D__.v5636.party()")
        ogu = [u for u in par if u and u.get('kind') == 'abyssal_ogre_king']
        hu = pg.evaluate("()=>window.__JIU3D__.v5636.heroUnit()")
        ok('B08_ogre_hero_in_party', len(ogu) == 1 and ogu[0]['parent'] is True and ogu[0]['vis'] is True and ogu[0]['alive'] is True and hu and hu['hasRig'] is True and hu['weaponCount'] == 0,
           {'party': par, 'unit': hu, 'make': mk})
        sl = pg.evaluate("()=>window.__JIU3D__.v5636.slots()")
        ok('B09_ogre_skill_slots_unique', sl and len(sl['defs']) == 1 and sl['defs'][0]['id'] == 'ogre_crush' and len(sl['slots']) == 4 and sl['slots'][0]['id'] == 'ogre_crush' and sl['slots'][0]['kind'] == 'ready' and 'ogre_crush.webp' in (sl['slots'][0]['icon'] or '') and all(s['kind'] == 'locked' for s in sl['slots'][1:]),
           {'defs': sl['defs'], 'slots': [{k: s[k] for k in ('id', 'kind', 'icon')} for s in sl['slots']]})
        # D안 (오우거)
        pg.evaluate("()=>{ const A=window.__JIU3D__; try { const u=A.v5636.heroUnit(); A.state.bagWearer = u && u.cid; A.debugOpenWheel && A.debugOpenWheel(); } catch(e){} return 1; }")
        pg.wait_for_timeout(1900)
        dan_o = pg.evaluate("()=>{ const gw=document.getElementById('gearWheel'); return {open: !!(gw && !gw.hidden), center: (document.getElementById('gwCenter')||{}).textContent||'', html: gw ? gw.innerHTML : '', imgSrcs: gw ? Array.from(gw.querySelectorAll('img')).map(i=>i.getAttribute('src')||'').filter(s=>/ogre_crush/.test(s)).slice(0,4) : []}; }")
        ok('B10_ogre_dan_wheel', dan_o['open'] and '심연 오우거 약탈왕' in dan_o['center'] and '영웅' in dan_o['center'] and ('ogre_crush.webp' in dan_o['html'] or len(dan_o['imgSrcs']) >= 1),
           {'center': dan_o['center'], 'imgs': dan_o['imgSrcs'][:4], 'hasIconInHtml': 'ogre_crush.webp' in dan_o['html']})
        shot(pg, f'{RAW}/v5636_ogre_dan.png')
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); return 1; }")
        pg.wait_for_timeout(500)
        # 갤러리 (오우거)
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setGalleryChar('abyssal_ogre_king'); A.setView('closeup'); return 1; }")
        pg.wait_for_timeout(3000)
        og_g = pg.evaluate("()=>{ const A=window.__JIU3D__; return {char: A.state.galleryChar, view: A.state.view, wp: A.v5636.weaponProbe('abyssal_ogre_king')}; }")
        ok('B11_ogre_gallery_closeup', og_g['char'] == 'abyssal_ogre_king' and og_g['view'] == 'closeup' and og_g['wp'] and og_g['wp'].get('n') == 0, og_g)
        shot(pg, f'{RAW}/v5636_ogre_gallery.png')
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setView('battle'); A.debugCloseAll&&A.debugCloseAll(); try { A.debugClearGallery && A.debugClearGallery(); } catch(e){} return 1; }")
        pg.wait_for_timeout(600)

        # ── ④ 망토 바람 셰이더 + 엘린 그린 망토 ──
        pg.evaluate("()=>{ const A=window.__JIU3D__; const c=A.debugMakeComp('legend','elin'); if (c && c.id) A.debugSetParty([c.id]); return 1; }")
        cw0 = {'available': False, 'units': []}
        u0 = []
        for _i in range(30):
            pg.wait_for_timeout(400)
            cw0 = pg.evaluate("()=>window.__JIU3D__.v5636.capeWind()")
            u0 = [u for u in cw0['units'] if u['kind'] == 'elin']
            if u0 and u0[0].get('attached') is True and (u0[0].get('compiledN') or 0) >= 1:
                break
        ok('B12_elin_green_cape_attached', cw0['available'] is True and cw0['version'] == 'jiu-cape-wind-v1' and len(u0) == 1 and u0[0]['attached'] is True and u0[0]['hasKey'] is True and u0[0]['mats'] >= 1 and u0[0]['compiledN'] >= 1 and any('cape_open_elin_green_opt.glb' in u for u in reqs),
           {'version': cw0['version'], 'elin': u0, 'greenGlbRequested': any('cape_open_elin_green_opt.glb' in u for u in reqs)})
        # 갤러리 클로즈업으로 그린 망토 캡처
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); A.setGalleryChar('elin'); A.setView('closeup'); return 1; }")
        pg.wait_for_timeout(2800)
        pg.evaluate("()=>{ const A=window.__JIU3D__; try { document.querySelectorAll('.duelPrompt, #duelPromptBar').forEach(e=>e.style.display='none'); } catch(e){} return 1; }")
        shot(pg, f'{RAW}/v5636_elin_green_cape.png')
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.setView('battle'); A.debugCloseAll&&A.debugCloseAll(); try { A.debugClearGallery && A.debugClearGallery(); } catch(e){} return 1; }")
        pg.wait_for_timeout(700)
        # 이동 시 uSpeed>0 → 정지 시 uSpeed→0 (실제 이동: 리더를 4wu 순간이동 → 팔로워 추격 보행)
        st0 = pg.evaluate("()=>window.__JIU3D__.v5636.capeWind().units.map(u=>({k:u.kind,moving:u.moving,sp:u.sp,uSp:u.uSpeed}))")
        mv = pg.evaluate("()=>{ const A=window.__JIU3D__; const p=A.v5636.party(); const k=p[0]; try { A.setPartyPos(k.x + 4.0, k.z); } catch(e){ return {err:String(e)}; } const e=p.find(u=>u && u.kind==='elin') || p[1]; return {karina:[k.x,k.z], elin:e?[e.x,e.z]:null}; }")
        moved = None
        for i in range(14):
            pg.wait_for_timeout(180)
            cw = pg.evaluate("()=>window.__JIU3D__.v5636.capeWind().units.map(u=>({k:u.kind,moving:u.moving,sp:u.sp,uSp:u.uSpeed,ws:u.walkSpeed}))")
            e = [u for u in cw if u['k'] == 'elin']
            if e and e[0]['moving'] is True and (e[0]['uSp'] or 0) > 0.05:
                moved = e[0]; break
        shot(pg, f'{RAW}/v5636_cape_wind_move.png')
        # 정지: 팔로워가 자기 대형 슬롯 자리에 오도록 리더를 (팔로워 현위치 + 슬롯 오프셋)으로 이동 → 추격 종료
        epos = pg.evaluate("()=>{ const p=window.__JIU3D__.v5636.party().find(u=>u && u.kind==='elin'); return p?[p.x,p.z]:null; }")
        pg.evaluate("(e)=>{ const A=window.__JIU3D__; try { A.setPartyPos(e[0]+0.84, e[1]+0.40); } catch(err){} return 1; }", epos or [0, 143.4])
        stopped = None; decay = []
        for i in range(72):
            pg.wait_for_timeout(250)
            cw = pg.evaluate("()=>window.__JIU3D__.v5636.capeWind().units.map(u=>({k:u.kind,moving:u.moving,sp:u.sp,uSp:u.uSpeed}))")
            e = [u for u in cw if u['k'] == 'elin']
            if e:
                decay.append((e[0]['moving'], e[0].get('sp'), e[0].get('uSp')))
                if e[0]['moving'] is False and (e[0]['sp'] or 0) < 0.05 and (e[0]['uSp'] or 0) < 0.05:
                    stopped = e[0]; break
        ok('B13_cape_wind_moving_speed', moved is not None and moved['uSp'] > 0.05 and moved['sp'] > 0.05, {'start': st0, 'moving': moved, 'moveArg': mv})
        ok('B14_cape_wind_stopped_zero', stopped is not None and stopped['moving'] is False and stopped['uSp'] < 0.05 and (moved is None or stopped['uSp'] < moved['uSp']), {'stopped': stopped, 'decay': decay[-6:]})

        # ── ⑤ 일반 필드 라벨 = 실시간 ──
        dl0 = pg.evaluate("()=>window.__JIU3D__.v5636.dungeonLabel()")
        ok('B15_field_label_live', dl0['inDungeon'] is False and dl0['liveDisplay'] not in (None, 'none') and dl0['timerDisplay'] == 'none' and '실시간' in (dl0['labelText'] or ''),
           {'label': dl0['labelText'], 'live': dl0['liveDisplay'], 'timer': dl0['timerDisplay']})

        # ── #79419·#79433: AUTO ↑ = 전체 일시정지 ❌ → AUTO 정지(수동 모드)만 · 블러/딤/모달 0 · 게임 정상 진행 ──
        pg.evaluate("()=>{ const A=window.__JIU3D__; try { A.setAuto(true); } catch(e){} return 1; }")
        pg.wait_for_timeout(500)
        a0 = pg.evaluate("()=>{ const A=window.__JIU3D__; const c=A.cmd(); return {auto:c?c.auto:null, mode:c?c.autoMode:null, paused:!!A.state.paused, gameT: A.state.gameT||0}; }")
        sw = pg.evaluate("""()=>{ const el=document.getElementById('btnAuto'); const r=el.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
          const ev=(t,y)=>el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:21,clientX:cx,clientY:y,pointerType:'touch'}));
          ev('pointerdown', cy+8); ev('pointerup', cy-42); return {swiped:true}; }""")
        pg.wait_for_timeout(700)
        a1 = pg.evaluate("()=>{ const A=window.__JIU3D__; const c=A.cmd(); const el=document.getElementById('btnAuto'); const p=document.getElementById('v5635Pause'); const cs=p?getComputedStyle(p):null; return {auto:c?c.auto:null, mode:c?c.autoMode:null, label:c?c.autoLabel:null, paused:!!A.state.paused, gameT: A.state.gameT||0, frames: A.state.frames||0, btnMode: el?el.getAttribute('data-mode'):null, btnPressed: el?el.getAttribute('aria-pressed'):null, btnOpacity: el?getComputedStyle(el).opacity:null, pauseEl: p?{display:cs.display, backdrop:cs.backdropFilter, bg:cs.backgroundColor}:null, lastSwipe: A.state.lastAutoSwipe||null, lastToggle: A.state.lastPauseToggle||null}; }")
        pg.wait_for_timeout(1700)
        a2 = pg.evaluate("()=>{ const s=window.__JIU3D__.state; const blur=Array.from(document.querySelectorAll('*')).filter(e=>{ try { const c=getComputedStyle(e); return c.position==='fixed' && c.backdropFilter && c.backdropFilter!=='none' && c.display!=='none' && e.offsetWidth>innerWidth*0.8 && e.offsetHeight>innerHeight*0.8; } catch(err){ return false; } }).map(e=>e.id||('.'+String(e.className).slice(0,20))).slice(0,3); return {gameT: s.gameT||0, frames: s.frames||0, paused: !!s.paused, hudMask: (document.getElementById('hud')||{}).className||null, blur}; }")
        shot(pg, f'{RAW}/v5636_auto_off.png')
        tap = pg.evaluate("""()=>{ const el=document.getElementById('btnAuto'); const r=el.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
          const ev=(t,y)=>el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:22,clientX:cx,clientY:y,pointerType:'touch'}));
          ev('pointerdown', cy); ev('pointerup', cy); return true; }""")
        pg.wait_for_timeout(700)
        a3 = pg.evaluate("()=>{ const A=window.__JIU3D__; const c=A.cmd(); const el=document.getElementById('btnAuto'); return {auto:c?c.auto:null, mode:c?c.autoMode:null, paused:!!A.state.paused, btnMode: el?el.getAttribute('data-mode'):null, btnPressed: el?el.getAttribute('aria-pressed'):null}; }")
        ok('B15b_auto_up_is_auto_off_only',
           a0['auto'] is True and a0['mode'] != 'off' and a1['mode'] == 'off' and a1['auto'] is False and a1['paused'] is False and a1['btnMode'] == 'off' and a1['btnPressed'] == 'false'
           and (a1['pauseEl'] is None or (a1['pauseEl']['display'] == 'none' and a1['pauseEl']['backdrop'] == 'none')) and len(a2.get('blur') or []) == 0
           and a2['gameT'] > a1['gameT'] + 0.01 and a2['paused'] is False and a2['frames'] > (a1.get('frames') or 0),
           {'before': a0, 'off': {k: a1[k] for k in ('mode', 'auto', 'paused', 'btnMode', 'btnPressed', 'gameT', 'frames', 'pauseEl', 'btnOpacity')}, 'after700ms': a2})
        ok('B15c_auto_tap_resumes', a3['mode'] != 'off' and a3['auto'] is True and a3['btnMode'] != 'off' and a3['btnPressed'] == 'true' and a3['paused'] is False, {'resumed': a3, 'tap': tap})

        # ── ② 「심연의 분쇄격」 실전 판정 + FX (루멘 1층) · 회귀 8초 체류 ──
        # 오우거 영웅 다시 편성 (elin 은 파티에서 빠짐) + Lv.30 유지
        pg.evaluate("()=>window.__JIU3D__.v5636.makeHero(true, 30)")
        pg.wait_for_timeout(900)
        pg.evaluate("(cid)=>{ const A=window.__JIU3D__; try { A.debugSetParty([cid]); } catch(e){} return 1; }", ogre_cid)
        pg.wait_for_timeout(300)
        r30 = pg.evaluate("()=>window.__JIU3D__.v5634.demo30Run()")
        pg.wait_for_timeout(500)
        cc = pg.evaluate("()=>{ const A=window.__JIU3D__; let ob=null; try { A.setAuto(true); } catch(e){} try { ob=A.debugCmdResetOnboard(); } catch(e){} return {auto:(A.v5635.dungeonStay()||{}).auto, zone:ob?ob.zone:null}; }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(true); return 1; }")
        pg.wait_for_timeout(300)
        pre_enter_map = pg.evaluate("()=>window.__JIU3D__.state.map")
        ent = None
        for _try in range(4):
            ent = pg.evaluate("async ()=>{ const A=window.__JIU3D__; try { return await A.v5632.dungeonEnter(1,'lumen'); } catch(e){ return {err:String(e)}; } }")
            pg.wait_for_timeout(1200)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'lumen_f1':
                break
            pg.wait_for_timeout(1200)
        pg.wait_for_timeout(300)
        m0 = pg.evaluate("()=>window.__JIU3D__.v5635.dungeonStay()")
        dl1 = pg.evaluate("()=>window.__JIU3D__.v5636.dungeonLabel()")
        ad1 = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()")
        pg.wait_for_timeout(7000)
        m1 = pg.evaluate("()=>window.__JIU3D__.v5635.dungeonStay()")
        dl2 = pg.evaluate("()=>window.__JIU3D__.v5636.dungeonLabel()")
        import re as _re
        ok('B16_P0_dungeon_stay_8s', bool(r30.get('ok')) and cc['auto'] is True and m0.get('map') == 'lumen_f1' and m1.get('map') == 'lumen_f1' and m1.get('inDungeon') is True,
           {'demo30': r30.get('ok'), 'auto': cc, 'enter': str(ent)[:120], 't0': m0.get('map'), 't8': m1.get('map'), 'inDungeon': m1.get('inDungeon')})
        ok('B17_dungeon_label_MMSS_live',
           dl1['inDungeon'] is True and dl1['liveDisplay'] == 'none' and dl1['timerDisplay'] not in ('none', None) and bool(_re.match(r'^\d\d:\d\d$', dl1['timerText'] or '')) and dl1['name'] == '황금 회랑' and '실시간' not in (dl1['labelText'] or '')
           and dl2['timerText'] != dl1['timerText'] and dl2['leftSec'] < dl1['leftSec'] - 1.0,
           {'t1': {'text': dl1['timerText'], 'left': dl1['leftSec'], 'label': (dl1['labelText'] or '').replace('\n', ' ')}, 't2': {'text': dl2['timerText'], 'left': dl2['leftSec']}, 'liveDisplay': dl1['liveDisplay'], 'timerDisplay': dl1['timerDisplay']})
        shot(pg, f'{RAW}/v5636_dungeon_label.png')
        mkl = pg.evaluate("()=>window.__JIU3D__.maskInfo()")
        ovl = pg.evaluate("()=>window.__JIU3D__.maskOverlapScan()")
        ok('B17b_mask_lumen_downscaled_loaded',
           mkl.get('state') == 'loaded' and mkl.get('loaded') is True and mkl.get('shadeLoaded') is True and mkl.get('mapKey') == 'lumen_f1' and mkl.get('map') == 'lumen_f1'
           and (mkl.get('info') or {}).get('w') == 5376 and (mkl.get('info') or {}).get('h') == 3024 and max((mkl.get('info') or {}).get('readW') or 99999, (mkl.get('info') or {}).get('readH') or 99999) <= 2560
           and abs((mkl.get('info') or {}).get('walkFrac', 0) - 0.748) < 0.012 and ovl and ovl.get('overlapWalk0ShadeGt0') == 0,
           {'mask': mkl, 'overlap': ovl})

        # 오우거 분쇄격 — 실게임 dealAllyHit 경로
        ld = pg.evaluate("async ()=>{ const A=window.__JIU3D__; const ks=['dwarf_raider','imp_blacksmith','lizardman_spearman','abyssal_troll']; const out={}; for (const k of ks) { try { await A.loadKey(k); out[k]=true; } catch(e){ out[k]=String(e).slice(0,60); } } return out; }")
        pg.wait_for_timeout(500)
        ogp = pg.evaluate("()=>{ const p=window.__JIU3D__.v5636.party(); return p; }")
        sp = pg.evaluate("""()=>{ const A=window.__JIU3D__.v5636; const out={};
          out.main = A.spawnVariant('dwarf_shield_guard', 0.35, 0.25, 999999);
          out.nearA = A.spawnVariant('imp_javelin', -0.55, 0.9, 999999);
          out.nearB = A.spawnVariant('lizard_spear', 1.25, 1.0, 999999);
          out.nearC = A.spawnVariant('dwarf_sword', 0.2, -1.05, 999999);
          out.far = A.spawnVariant('dwarf_miner', 4.6, 0.6, 999999);
          return out; }""")
        pg.wait_for_timeout(250)
        pre_n = pg.evaluate("()=>window.__JIU3D__.v5636.enemies().map(e=>({id:e.id,lmv:e.lmv,lv:e.lv}))")
        cast = pg.evaluate("()=>window.__JIU3D__.v5636.castNow()")
        lc = cast.get('lastCrush') or {}
        hits = lc.get('hits') or []
        main_hit = [h for h in hits if h.get('main')]
        splash = [h for h in hits if not h.get('main')]
        far_id = (sp.get('far') or {}).get('id')
        exp_splash = round((lc.get('skillPow') or 0) * 0.82)
        exp_splash_lo = max(1, int((lc.get('skillPow') or 0) * 0.82 * 0.92) - 1)
        exp_splash_hi = int((lc.get('skillPow') or 0) * 0.82 * 1.08) + 1
        ok('B18_ogre_crush_judgement',
           lc and lc.get('radius') == 1.35 and lc.get('diameter') == 2.7 and lc.get('mult') == 0.82 and lc.get('stunSec') == 0.5 and lc.get('kbSpeed') == 4.6 and lc.get('kbTime') == 0.2 and lc.get('hitstop') == 0.09
           and lc.get('decalAt') == 0.167 and lc.get('decalContentWu') == 2.7 and lc.get('frames') == 16 and lc.get('fps') == 24 and lc.get('anchor') == 0.62
           and len(main_hit) == 1 and main_hit[0]['dmg'] > 0 and len(splash) >= 1 and all(exp_splash_lo <= h['dmg'] <= exp_splash_hi for h in splash) and all(h['kb'] is True and h['stun'] >= 0.5 for h in hits)
           and all(h['dist'] <= 1.35 for h in hits) and (far_id not in [h['id'] for h in hits]) and all(e['lmv'] for e in pre_n),
           {'hitCount': lc.get('hitCount'), 'hits': hits, 'skillPow': lc.get('skillPow'), 'expSplash': exp_splash, 'farExcluded': far_id not in [h['id'] for h in hits]})
        # FX 4박자 (정지 후 시계 제어)
        pg.evaluate("()=>{ window.__JIU3D__.state.v5628Freeze = true; try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; } catch(e){} return 1; }")
        pg.wait_for_timeout(150)
        beats = {}
        for t in (0.0, 0.125, 0.167, 0.333):
            fx = pg.evaluate("(t)=>window.__JIU3D__.v5636.setClock(t)", t)
            pg.wait_for_timeout(200)
            fl = [f for f in fx if f['type'] == 'flip']
            dc = [f for f in fx if f['type'] == 'decal']
            rg = [f for f in fx if f['type'] == 'ring']
            beats[str(t)] = {'flip': fl[0] if fl else None, 'decal': dc[0] if dc else None, 'ring': rg[0] if rg else None}
            if t == 0.167:
                shot(pg, f'{RAW}/v5636_ogre_crush_t167.png')
        f0 = beats['0.0']['flip']; f125 = beats['0.125']['flip']; f167 = beats['0.167']['flip']; f333 = beats['0.333']['flip']
        dc167 = beats['0.167']['decal']; rg0 = beats['0.0']['ring']
        fx_end = pg.evaluate("()=>window.__JIU3D__.v5636.setClock(1.70)")
        pg.evaluate("()=>{ window.__JIU3D__.state.v5628Freeze = false; return 1; }")
        ok('B19_ogre_crush_fx_beats',
           f0 and f0['frame'] == 0 and f0['rect'] == [0, 0.75, 0.25, 0.25] and f0['texW'] == 1024 and f0['sizeWu'] == 2.7
           and f125 and f125['frame'] == 3 and f125['rect'] == [0.75, 0.75, 0.25, 0.25]
           and f167 and f167['frame'] == 4 and f167['rect'] == [0, 0.5, 0.25, 0.25]
           and f333 and f333['frame'] == 7
           and dc167 and dc167['visible'] is True and dc167['opacity'] > 0.2 and dc167['sizeWu'] == 2.903 and dc167['contentWu'] == 2.7 and dc167['texW'] == 1024
           and rg0 and rg0['visible'] is True and rg0['opacity'] > 0.2 and rg0['sizeWu'] == 2.646
           and len(fx_end) == 0,
           {'f0': f0 and (f0['frame'], f0['rect']), 'f125': f125 and (f125['frame'], f125['rect']), 'f167': f167 and (f167['frame'], f167['rect']), 'f333': f333 and f333['frame'], 'decal167': dc167 and (dc167['opacity'], dc167['sizeWu']), 'ring0': rg0 and rg0['opacity'], 'after170': len(fx_end)})

        # ── ③ 루멘 몹 28변형: 전 변형 스폰·무기 소켓 28/28 ──
        pg.evaluate("async ()=>{ const A=window.__JIU3D__; for (const k of ['minotaur','abyssal_ogre_king','lich','golden_baphomet']) { try { await A.loadKey(k); } catch(e){} } return 1; }")
        pg.wait_for_timeout(400)
        pg.evaluate("()=>{ try { window.__JIU3D__.v5636.clear(); } catch(e){} return 1; }")
        pg.wait_for_timeout(200)
        vs = pg.evaluate("()=>window.__JIU3D__.v5636.variants()")
        flr = pg.evaluate("()=>window.__JIU3D__.v5636.floors()")
        fl_ids = set()
        for fk, mobs in flr.items():
            for mk_, w in mobs.items():
                fl_ids |= set(w.keys())
        all_ids = set(v['id'] for v in vs)
        # 전 28종 스폰 (hp 999999 · 격자 배치)
        res = pg.evaluate("""()=>{ const A=window.__JIU3D__.v5636; const out=[]; const vs=A.variants();
          const offs=[]; for (let dz=-1.5; dz<=1.6; dz+=0.75) for (let dx=-2.6; dx<=2.7; dx+=1.3) offs.push([dx,dz]);
          let oi=0;
          vs.forEach((v)=>{ let r=null; for (let t=0;t<offs.length;t++){ const o=offs[(oi+t)%offs.length]; r=A.spawnVariant(v.id, o[0], o[1], 999999); if (r && r.weapons && r.weapons.length) { oi=(oi+t+1)%offs.length; break; } }
            out.push({id:v.id, ok:!!(r && r.weapons && r.weapons.length && r.weapons.every(w=>w.ready && w.parts>0)), n:r&&r.weapons?r.weapons.length:0, err:r&&r.error, name:r&&r.name}); });
          return out; }""")
        ok('B20_lumen_variants_28_all_ok', len(vs) == 28 and len(fl_ids) == 28 and all_ids == fl_ids and sum(1 for x in res if x['ok']) == 28 and all(x['n'] >= 1 for x in res),
           {'variants': len(vs), 'floorUnion': len(fl_ids), 'spawnOk': sum(1 for x in res if x['ok']), 'fail': [x for x in res if not x['ok']][:4], 'sample': res[:2]})
        props_used = sorted({it['prop'] for v in vs for it in v['items'] if it['type'] == 'prop'})
        glbs_used = sorted({it['asset'] for v in vs for it in v['items'] if it['type'] == 'glb'})
        ok('B21_lumen_sources_glb_prop', len(props_used) == 8 and len(glbs_used) == 5 and sorted({it['asset'] for v in vs for it in v['items']}) == sorted(glbs_used + ['prop:' + p for p in props_used]), {'props': props_used, 'glbs': glbs_used})
        pg.evaluate("()=>{ try { window.__JIU3D__.v5636.clear(); } catch(e){} return 1; }")
        pg.wait_for_timeout(250)

        # ── ③ 실게임: 루멘 1층 자연 스폰 몹이 f1 가중치 변형 + 무기 장착 ──
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); return 1; }")
        live_en = []
        for i in range(26):
            pg.wait_for_timeout(500)
            live_en = pg.evaluate("()=>window.__JIU3D__.v5636.enemies()")
            if len(live_en) >= 2:
                break
        f1_ids = set(flr['lumen_f1'].get('dwarf_raider', {}).keys()) | set(flr['lumen_f1'].get('imp_blacksmith', {}).keys())
        ok('B22_lumen_f1_live_spawn_variants', len(live_en) >= 1 and all(e['lmv'] in f1_ids for e in live_en) and all(len(e['weapons']) >= 1 and all(w['ready'] and w['filled'] for w in e['weapons']) for e in live_en),
           {'n': len(live_en), 'list': [{'kind': e['kind'], 'lmv': e['lmv'], 'name': e['name'], 'w': [w['asset'] for w in e['weapons']]} for e in live_en][:6]})
        shot(pg, f'{RAW}/v5636_lumen_live.png')

        # ── 회귀: 히든 v2 ──
        hv = pg.evaluate("()=>window.__JIU3D__.v5635.hiddenV2()")
        ok('B23_hidden_v2_registered', hv['fns']['siren'] == 'function' and hv['fns']['sword'] == 'function' and hv['fns']['karina'] == 'function' and all(s['url'] for s in hv['sheets']), hv['fns'])

        # ── 새로고침 → 던전 자동 유지 (#79226) ──
        adp = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()")
        ok('B24_active_dungeon_saved', adp.get('saved') == 'lumen_f1' and (adp.get('savedReturn') or {}).get('map') == pre_enter_map, {'saved': adp.get('saved'), 'savedReturn': adp.get('savedReturn'), 'preEnterMap': pre_enter_map, 'leftLumen': adp.get('leftLumen')})
        ok('B28_no_console_404_shader', len(errs) == 0 and len(bad) == 0 and len(shaderErrs) == 0, {'errs': errs[:4], 'bad': bad[:4], 'shaderErrs': [x[:160] for x in shaderErrs[:3]], 'reqs_n': len(reqs)})
        R['summary'] = {'pass': P[0], 'fail': F[0], 'livepass': F[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'reqs_sample': [u.split('/')[-1].split('?')[0] for u in reqs][:20]}
        json.dump(R, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        try: ctx.close(); br.close()
        except Exception: pass
    print('LIVEPASS' if LIVE else 'LOCALPASS', F[0] == 0, 'pass', P[0], 'fail', F[0])


def run_browser_part2():
    """파트 2 — 새로고침 자동 복귀: ⑥ 던전 체류 유지(#79226) + 전 맵 마지막 맵 복원(#79490)."""
    import re as _re
    errs = []; bad = []
    GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
          '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
    httpd = None
    with sync_playwright() as p:
        if not LIVE:
            httpd = start_server(port=8991)
        br = p.chromium.launch(headless=True, args=GL)
        ctx = br.new_context(viewport={'width': 1440, 'height': 810})
        pg = ctx.new_page(); pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)

        pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
        boot_after(pg, 'v5636p2a')
        pg.wait_for_timeout(600)
        pg.evaluate("()=>{ try { window.__JIU3D__.setAuto(true); } catch(e){} return 1; }")
        pg.evaluate("()=>window.__JIU3D__.v5634.demo30Run()")
        pg.wait_for_timeout(600)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(true); return 1; }")
        # AUTO ON + zone auto → 지휘 자동 이동(권장 묘지)이 끝나 지도가 안정될 때까지 대기 (라이브 지연 대비)
        for _w in range(24):
            pg.wait_for_timeout(500)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'catacomb' and not pg.evaluate("()=>!!window.__JIU3D__.state.mapSwitching"):
                break
        pg.wait_for_timeout(400)
        pre_map = pg.evaluate("()=>window.__JIU3D__.state.map")
        ent = None
        for _t in range(5):
            ent = pg.evaluate("async ()=>{ try { return await window.__JIU3D__.v5632.dungeonEnter(1,'lumen'); } catch(e){ return {err:String(e)}; } }")
            pg.wait_for_timeout(1300)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'lumen_f1':
                break
            pg.wait_for_timeout(1000)
        pg.wait_for_timeout(1600)
        adp = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()")
        dlp = pg.evaluate("()=>window.__JIU3D__.v5636.dungeonLabel()")
        ok('B24_active_dungeon_saved', adp.get('map') == 'lumen_f1' and adp.get('saved') == 'lumen_f1' and (adp.get('savedReturn') or {}).get('map') == pre_map and adp.get('lastMapId') == 'lumen_f1' and dlp['inDungeon'] is True and dlp['liveDisplay'] == 'none' and bool(_re.match(r'^\d\d:\d\d$', dlp['timerText'] or '')),
           {'saved': adp.get('saved'), 'savedReturn': adp.get('savedReturn'), 'preMap': pre_map, 'lastMapId': adp.get('lastMapId'), 'timer': dlp.get('timerText'), 'leftLumen': adp.get('leftLumen'), 'enter': str(ent)[:100]})
        left_before = adp.get('leftLumen')
        # ── 새로고침 → 던전 자동 복귀 (#79226) ──
        pg.reload(wait_until='domcontentloaded')
        boot_after(pg, 'v5636p2b')
        adr = {}; lr = {}
        for _i in range(30):
            pg.wait_for_timeout(500)
            adr = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()"); lr = adr.get('lastRestore') or {}
            if adr.get('map') == 'lumen_f1' and lr.get('ok') is True:
                break
        pg.wait_for_timeout(900)
        adr = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()"); lr = adr.get('lastRestore') or {}
        dlr = pg.evaluate("()=>window.__JIU3D__.v5636.dungeonLabel()")
        ok('B25_reload_dungeon_restore', adr.get('map') == 'lumen_f1' and lr.get('ok') is True and lr.get('map') == 'lumen_f1' and lr.get('floor') == 1 and adr.get('saved') == 'lumen_f1'
           and (adr.get('stateReturn') or {}).get('map') == pre_map and dlr['inDungeon'] is True and dlr['liveDisplay'] == 'none' and bool(_re.match(r'^\d\d:\d\d$', dlr['timerText'] or '')) and '실시간' not in (dlr['labelText'] or '')
           and (adr.get('ccAutoHold') or {}).get('map') == 'lumen_f1' and isinstance(left_before, (int, float)) and isinstance(adr.get('leftLumen'), (int, float)) and adr['leftLumen'] <= left_before,
           {'map': adr.get('map'), 'lastRestore': lr, 'savedReturn': adr.get('stateReturn'), 'ccAutoHold': adr.get('ccAutoHold'), 'label': {'name': dlr.get('name'), 'timer': dlr.get('timerText'), 'liveDisplay': dlr.get('liveDisplay')}, 'leftBefore': left_before, 'leftAfter': adr.get('leftLumen')})
        shot(pg, f'{RAW}/v5636_reload_restored.png')
        # 나가기 → 필드 복귀 + 라벨 실시간 복원 + activeDungeon 해제
        lv = pg.evaluate("async ()=>{ try { return await window.__JIU3D__.v5632.dungeonLeave(); } catch(e){ return {err:String(e)}; } }")
        pg.wait_for_timeout(3000)
        adl = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()")
        dll = pg.evaluate("()=>window.__JIU3D__.v5636.dungeonLabel()")
        ok('B26_leave_clears_and_label_back', lv.get('ok') is True and adl.get('map') == pre_map and not adl.get('saved') and adl.get('lastMapId') == pre_map and dll['inDungeon'] is False and dll['liveDisplay'] not in (None, 'none') and dll['timerDisplay'] == 'none' and '실시간' in (dll['labelText'] or ''),
           {'leave': lv, 'map': adl.get('map'), 'saved': adl.get('saved'), 'lastMapId': adl.get('lastMapId'), 'label': (dll.get('labelText') or '').replace('\n', ' ') if dll.get('labelText') else None, 'timerDisplay': dll.get('timerDisplay')})
        # ── 전 맵 공통 lastMap 복원 (#79490): 요정의 안개숲(fairy_forest) → 새로고침 → 안개숲 그대로 복귀 + 자동 이동(묘지) 납치 방지 ──
        sw2 = pg.evaluate("async ()=>{ const A=window.__JIU3D__; try { A.v5636.markManual('worldmap'); return await A.switchMap('fairy_forest'); } catch(e){ return String(e); } }")
        pg.wait_for_timeout(3200)
        adf = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()")
        pg.reload(wait_until='domcontentloaded')
        boot_after(pg, 'v5636p2c')
        adfr = {}; mfr = {}
        for _i in range(30):
            pg.wait_for_timeout(500)
            adfr = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()"); mfr = adfr.get('lastMapRestore') or {}
            if adfr.get('map') == 'fairy_forest' and mfr.get('ok') is True:
                break
        pg.wait_for_timeout(2500)
        adfr2 = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()")
        ok('B29_lastmap_restore_fairy_forest', adfr2.get('map') == 'fairy_forest' and adfr2.get('lastMapId') == 'fairy_forest' and not adfr2.get('saved')
           and (adfr2.get('ccAutoHold') or {}).get('map') == 'fairy_forest' and (adfr2.get('lastMapRestore') or {}).get('ok') is True and adf.get('lastMapId') == 'fairy_forest',
           {'map': adfr2.get('map'), 'lastMapId': adfr2.get('lastMapId'), 'ccAutoHold': adfr2.get('ccAutoHold'), 'lastMapRestore': adfr2.get('lastMapRestore'), 'beforeReload': {'map': adf.get('map'), 'lastMapId': adf.get('lastMapId')}, 'switch': str(sw2)[:60]})
        shot(pg, f'{RAW}/v5636_lastmap_restored.png')
        # 한 번 더 새로고침 → 여전히 안개숲 (자동 이동으로 묘지 납치 없음)
        pg.reload(wait_until='domcontentloaded')
        boot_after(pg, 'v5636p2d')
        for _i in range(24):
            pg.wait_for_timeout(500)
            if pg.evaluate("()=>window.__JIU3D__.state.map") == 'fairy_forest':
                break
        pg.wait_for_timeout(3200)
        adf3 = pg.evaluate("()=>window.__JIU3D__.v5636.activeDungeon()")
        st3 = pg.evaluate("()=>({map: window.__JIU3D__.state.map, auto: !!(window.__JIU3D__.cmd()||{}).auto, hold: window.__JIU3D__.state.ccAutoHold||null})")
        ok('B30_lastmap_no_kidnap_repeat', st3['map'] == 'fairy_forest' and (st3.get('hold') or {}).get('map') == 'fairy_forest' and st3.get('auto') is True,
           {'after': st3, 'ad': {'map': adf3.get('map'), 'lastMapId': adf3.get('lastMapId')}})
        ok('B31_part2_no_console_404', len(errs) == 0 and len(bad) == 0, {'errs': errs[:4], 'bad': bad[:4]})
        R['summary'] = {'pass': P[0], 'fail': F[0], 'livepass': F[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'part': '2'}
        json.dump(R, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        try: ctx.close(); br.close()
        except Exception: pass
    print('LIVEPASS' if LIVE else 'LOCALPASS', F[0] == 0, 'pass', P[0], 'fail', F[0])


if __name__ == '__main__':
    if PART in ('all', '1'):
        static_checks()
        run_browser()
    if PART in ('all', '2'):
        run_browser_part2()
