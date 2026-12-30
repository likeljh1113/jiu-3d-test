#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.19 — 로컬 헤드리스 전수 검증 (1280×720 · 900×432 · 1024×768)
  ① B+C 1.15px 진색 외곽선(#1d1826 · FrontSide-under) + 리더 금빛 림라이트(#ffd27a) + 타겟 붉은 외곽선 FrontSide-under 교체
  ② 카리나 너프: 영혼 소환수 2기 각 atkRatio 0.35 · hpRatio 0.35(필드+결투장) · 사물 통과(ghost phasing) · 영혼 수확 1.9 / 0.60 실측
  ③ 아바타 합성 연출 캐릭터 → 2D 전신 투명 누끼 29종 교체 + 호흡/등장 모션 + 접지 그림자
  ④ 캐시 버스팅 ?v=5619 · 페이지 오류 0 · 404 0 · 새 localStorage 키 0
"""
import functools, http.server, threading, os, sys, json, time, hashlib, re, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_19'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8931
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.19', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; CUR = ['boot']; req_urls = []
def mark(name):
    CUR[0] = name; print('--- STEP', name, flush=True)

# ══════════════════════════ 정적 검사 ══════════════════════════
mark('static')
idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
old = open(f'{ROOT}/shots_v5_6_19/backup/index_v5618_before.html', encoding='utf-8').read()
ok('S01_version_strings_v5619', '<title>《JIU ONLINE》 3D · v5.6.19 · 태초의 섬</title>' in idx and '<span class="hud-badge">3D · v5.6.19</span>' in idx
   and '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.19</div>' in idx and "3D · v5.6.19 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.19 · ' + label)" in idx
   and "HERO_ICON_VER = '5619'" in idx, {'title': 'v5.6.19'})
ok('S02_ink_outline_code_present', all(k in idx for k in ['const INK_OUTLINE = {', 'function makeInkMat(skinned)', 'side: THREE.FrontSide, transparent: false',
   'depthWrite: false', 'INK_INK_ORDER = -1', 'INK_TGT_ORDER = -2', 'INK_RIM_ORDER = 15', 'px: 1.15', 'colorHex: 0x1d1826', 'rimColorHex: 0xffd27a',
   'function makeInkRimMat(skinned)', 'THREE.AdditiveBlending', 'function makeTargetShellMat(skinned)', 'function syncInkOutlines(t)', 'syncInkOutlines(t); } catch (eInk)']))
ok('S03_target_frontSide_under_swap', 'INK_OUTLINE.legacyTarget ? makeJiuOverlayMaterial(\'outline\', _sk) : makeTargetShellMat(_sk)' in idx
   and 'INK_OUTLINE.legacyTarget ? 17 : INK_TGT_ORDER' in idx and '__tgtFx.outline.uOp.value = _tpo' in idx and '__tgtFx.outline.uW.value = TGT_OUTLINE_W' in idx
   and idx.count('makeJiuOverlayMaterial(\'outline\'') == 1, {'legacyCount': idx.count("makeJiuOverlayMaterial('outline'")})
ok('S04_karina_nerf_and_ghost_code', 'atkRatio: 0.35, hpRatio: 0.35' in idx and 'ghostPass: true' in idx and 'const KARINA_HARVEST = { radius: 1.9, coef: 0.60 };' in idx
   and 'ghostMoveTo(u, tgt.x, tgt.z, step)' in idx and 'ghostMoveTo(u, fp.x, fp.z, sp * dt)' in idx and 'if (u.ghostPass) return false;' in idx
   and 'c.skillPow * KARINA_HARVEST.coef * rand(0.9, 1.1)' in idx and '<= KARINA_HARVEST.radius' in idx and 'atkRatio: 0.55' not in idx and 'hpRatio: 0.45' not in idx)
ok('S05_fusion_2d_cutout_code', all(k in idx for k in ['const FUSION_2D_KEYS = [', 'const FUSION_2D_META = {', 'function fusionCutoutActor(', 'function fusionCutoutUrl(key)',
   'FUSION_2D_CONTENT_H = 1.45', 'function fusionShadowTex()', 'const a2 = fusionCutoutActor(comp, hex, fallback3d);', 'toneMapped: false, fog: true', 'shadowMat', 'breatheDur']))
man = json.load(open(f'{ROOT}/assets/fullbody_2d/manifest.json'))
mk = [c['key'] for c in man['characters']]
keys_in_js = json.loads('[' + re.search(r'const FUSION_2D_KEYS = \[(.*?)\];', idx, re.S).group(1).replace("'", '"') + ']')
from PIL import Image as _PILImage
js_meta = {m.group(1): [float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5))] for m in re.finditer(r"'([a-z0-9_]+)': \{ cx: ([0-9.]+), bot: ([0-9.]+), ch: ([0-9.]+), cw: ([0-9.]+) \}", idx)}
meta_mismatch = []; sha_bad = []; dim_bad = []
for i, k in enumerate(mk):
    fp = f"{ROOT}/assets/fullbody_2d/fb_{k}_cutout.webp"
    im = _PILImage.open(fp)
    if im.size != (864, 1152) or im.mode != 'RGBA': dim_bad.append(k)
    a = im.getchannel('A').point(lambda v: 255 if v > 16 else 0)
    x0, y0, x1, y1 = a.getbbox()
    exp = [round((x0 + x1) / 2 / 864.0, 4), round((1152 - y1) / 1152.0, 4), round((y1 - y0) / 1152.0, 4), round((x1 - x0) / 864.0, 4)]
    got = js_meta.get(k)
    if not got or any(abs(a_ - b_) > 0.0012 for a_, b_ in zip(exp, got)): meta_mismatch.append((k, exp, got))
    # v5.6.17 히든 3인 누끼 v2 교체로 manifest sha16 은 26종만 유효 (히든 3은 실파일 bbox 로 검증)
    if k not in ('seiren', 'karina', 'sword_saint_v4'):
        if hashlib.sha256(open(fp, 'rb').read()).hexdigest()[:16] != man['characters'][i]['sha16']: sha_bad.append(k)
ok('S06_29_cutout_keys_files_dims_meta_bbox_match', keys_in_js == mk and len(keys_in_js) == 29 and len(js_meta) == 29 and not meta_mismatch and not sha_bad and not dim_bad,
   {'n': len(keys_in_js), 'meta_mismatch': meta_mismatch[:4], 'sha_bad': sha_bad[:4], 'dim_bad': dim_bad[:4]})
_allowed = set()
for _f in [f'{ROOT}/shots_v5_6_19/backup/index_v5618_before.html'] + __import__('glob').glob(f'{ROOT}/assets/*.js'):
    try: _t = open(_f, encoding='utf-8', errors='ignore').read()
    except Exception: continue
    _allowed |= set(re.findall(r"['\"](jiu3d_[a-zA-Z0-9_]+)['\"]", _t))
def lsk(h):
    return set(re.findall(r"localStorage\.(?:setItem|getItem)\(\s*'([^']+)'", h)) | set(re.findall(r"SAVE_KEY = '([^']+)'", h))
ok('S07_no_new_localstorage_keys_static', lsk(idx) == lsk(old), {'new': sorted(lsk(idx) - lsk(old)), 'removed': sorted(lsk(old) - lsk(idx))})
# 29종 누끼 URL HTTP 200 (로컬 서버 — 29/29)
http_ok = 0
for k in mk:
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{PORT}/assets/fullbody_2d/fb_{k}_cutout.webp?v=5619', timeout=10) as r:
            if r.status == 200 and len(r.read()) > 50000: http_ok += 1
    except Exception as e:
        pass
ok('S08_29_cutout_http_200', http_ok == 29, {'ok': http_ok})

# ══════════════════════════ 브라우저 공통 ══════════════════════════
def boot(pg, tag):
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); }catch(e){} return 1;})()")
    pg.wait_for_timeout(250)

def new_page(p, w=1280, h=720, seed=None):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    if seed is not None:
        ctx.add_init_script("try{ if(!localStorage.getItem('jiu3d_v5_save')) localStorage.setItem('jiu3d_v5_save', %s); }catch(e){}" % json.dumps(json.dumps(seed, ensure_ascii=False)))
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.on('response', lambda r: req_urls.append(r.url) if r.status == 200 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    return b, ctx, pg

def ls_keys(pg):
    return pg.evaluate("Object.keys(localStorage).sort()")

with sync_playwright() as p:
    # ══════════════ 세션 A (1280×720 · 신규 세이브 = 세이렌 리더) ══════════════
    mark('A_boot')
    b, ctx, pg = new_page(p, 1280, 720)
    boot(pg, 'v5619a')
    keys_base = ls_keys(pg)
    v0 = pg.evaluate("window.__JIU3D__.v5619()")
    ink = v0['ink']
    lead = [u for u in ink['units'] if u['leader']]
    ok('A01_boot_v5619_ink_config', v0['badge'] == '3D · v5.6.19' and v0['version'] == 'v5.6.19' and ink['enabled'] and ink['px'] == 1.15 and ink['color'] == '#1d1826' and ink['rimColor'] == '#ffd27a'
       and ink['inkOrder'] == -1 and ink['tgtOrder'] == -2 and ink['rimOrder'] == 15 and ink['rimPow'] == 3 and ink['rimTop'] == 0.35 and ink['rimStr'] == 0.85
       and abs(ink['uW'] - ink['px'] * ink['worldPerPx']) < 0.0002 and abs(ink['uRimW'] - 0.22 * ink['worldPerPx']) < 0.0002,
       {'badge': v0['badge'], 'ink': {k: ink[k] for k in ('px', 'color', 'rimColor', 'worldPerPx', 'uW', 'uRimW', 'rimPow', 'rimTop')}})
    us = ink['units']
    ok('A02_ink_units_all_frontSide_under_leader_rim', len(us) >= 1 and all(u['side'] == 'FrontSide' and u['depthWrite'] is False and u['transparent'] is False and u['renderOrder'] == -1 and u['meshes'] >= 1 for u in us)
       and len(lead) == 1 and lead[0]['rimMeshes'] == 1 and lead[0]['rimOrder'] == 15 and lead[0]['rimSide'] == 'FrontSide' and lead[0]['rimBlend'] == 'Additive' and lead[0]['rimDepthWrite'] is False
       and all(u['rimMeshes'] == 0 for u in us if not u['leader']), [(u['kind'], u['enemy'], u['leader'], u['meshes'], u['rimMeshes']) for u in us])
    ok('A03_err0_no404_boot', len(errs) == 0 and len(bad) == 0 and v0['errors'] == 0, {'errs': errs[:3], 'bad': bad[:3]})
    # v5.6.18 API 회귀 (미니 HUD 2×2 스킬 4칸 · 분신 · VFX API 살아있음)
    v18 = pg.evaluate("window.__JIU3D__.v5618()")
    ok('A04_v5618_api_regression_intact', v18['mini']['traitName'] and len(v18['mini']['slots']) == 4 and v18['clone']['aliveCount'] in (1, 2) and v18['vfx']['hasHeroSkillVfx'] and v18['errors'] == 0,
       {'slots': len(v18['mini']['slots']), 'clone': v18['clone']['aliveCount']})

    # ── 전장: 텔레포트 · 몹 5종 스폰 · 타겟 락 ──
    mark('A_battle')
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)"); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.debugTeleportZone('bridge')"); pg.wait_for_timeout(1600)
    ld = pg.evaluate("(()=>{const m=document.getElementById('ldModal'); if(!m||m.hidden) return null; const b=document.querySelector('#ldOpts [data-ld-opt]'); if(b) b.click(); return b?b.getAttribute('data-ld-opt'):null;})()")
    if ld is not None:
        pg.wait_for_timeout(600); pg.evaluate("(()=>{try{window.__JIU3D__.v5613.closeModal()}catch(e){} return 1;})()"); pg.wait_for_timeout(300)
    pg.evaluate("window.__JIU3D__.v5619ClearTargets()"); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.debugFreezeEnemies(true)")
    for kind, dx, dz in [('orc', 1.15, 0.25), ('goblin', 2.3, 0.65), ('kobalt', 2.7, -0.45), ('hard_slime', 3.3, 0.3), ('poison_goblin', 1.8, 1.45)]:
        pg.evaluate("(a)=>window.__JIU3D__.debugSpawnAtOffset(a[0], a[1], a[2])", [kind, dx, dz])
        pg.wait_for_timeout(120)
    pg.wait_for_timeout(600)
    tp = pg.evaluate("window.__JIU3D__.v5619TargetProbe()")
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugClearFloaters&&A.debugClearFloaters(); A.debugFxClear&&A.debugFxClear(); return 1;})()")
    pg.wait_for_timeout(700); pg.evaluate("window.__JIU3D__.debugClearFloaters && window.__JIU3D__.debugClearFloaters()"); pg.wait_for_timeout(500)
    v1 = pg.evaluate("window.__JIU3D__.v5619()")
    iu = v1['ink']['units']
    en = [u for u in iu if u['enemy']]
    ok('A05_battle_ink_covers_enemies_summons_party', len(en) == 5 and all(u['side'] == 'FrontSide' and u['renderOrder'] == -1 and u['depthWrite'] is False and u['rimMeshes'] == 0 for u in en)
       and len([u for u in iu if u['leader']]) == 1 and v1['ink']['attaches'] >= 6,
       {'units': [(u['kind'], u['enemy'], u['meshes'], u['rimMeshes']) for u in iu], 'attaches': v1['ink']['attaches'], 'detaches': v1['ink']['detaches']})
    tg = v1['target']
    ok('A06_target_frontSide_under', tp['tg'] is not None and tg is not None and tg['mode'] == 'frontSideUnder' and tg['side'] == 'FrontSide' and tg['depthWrite'] is False and tg['transparent'] is False
       and tg['renderOrder'] == -2 and tg['meshes'] == 1 and tg['marker'] is True and 0.0125 <= (tg['uW'] or 0) <= 0.0156 and 0.70 <= (tg['uOp'] or 0) <= 1.0,
       {'tp': tp, 'tg': tg})
    pg.screenshot(path=f'{RAW}/v5619_battle_ink_on_1280.png')
    pg.evaluate("window.__JIU3D__.v5619InkSet({enabled:false})")
    v_off = None
    for _ in range(30):
        pg.wait_for_timeout(150)
        v_off = pg.evaluate("window.__JIU3D__.v5619()")
        if len(v_off['ink']['units']) == 0: break
    pg.screenshot(path=f'{RAW}/v5619_battle_ink_off_1280.png')
    ok('A07_ink_toggle_off_detaches_all', len(v_off['ink']['units']) == 0 and v_off['ink']['detaches'] >= 6, {'units': len(v_off['ink']['units']), 'detaches': v_off['ink']['detaches']})
    pg.evaluate("window.__JIU3D__.v5619InkSet({enabled:true})")
    v_on = None
    for _ in range(30):
        pg.wait_for_timeout(150)
        v_on = pg.evaluate("window.__JIU3D__.v5619()")
        if len(v_on['ink']['units']) == 6: break
    pg.wait_for_timeout(200)
    ok('A08_ink_toggle_on_reattaches_all', len(v_on['ink']['units']) == 6 and all(u['renderOrder'] == -1 and u['side'] == 'FrontSide' for u in v_on['ink']['units']) and v_on['ink']['attaches'] >= v_off['ink']['attaches'] + 6, {'n': len(v_on['ink']['units']), 'att': v_on['ink']['attaches'], 'offAtt': v_off['ink']['attaches']})
    # 타겟 비교 캡처: legacy(BackSide) ↔ 신규(FrontSide-under)
    pg.evaluate("window.__JIU3D__.v5619LegacyTarget(true)"); pg.wait_for_timeout(600)
    tl = pg.evaluate("window.__JIU3D__.v5619().target")
    pg.screenshot(path=f'{RAW}/v5619_target_legacy_1280.png')
    pg.evaluate("window.__JIU3D__.v5619LegacyTarget(false)"); pg.wait_for_timeout(600)
    tn = pg.evaluate("window.__JIU3D__.v5619().target")
    pg.screenshot(path=f'{RAW}/v5619_target_frontside_1280.png')
    ok('A09_target_legacy_vs_frontSide_swap', tl and tl['mode'] == 'legacyBackSide' and tl['side'] == 'BackSide' and tl['renderOrder'] == 17 and tl['transparent'] is True
       and tn and tn['mode'] == 'frontSideUnder' and tn['side'] == 'FrontSide' and tn['renderOrder'] == -2 and tn['transparent'] is False, {'legacy': tl, 'new': tn})
    R['data']['sessionA_ink'] = v1['ink']; R['data']['sessionA_target'] = {'legacy': tl, 'new': tn, 'probe': tp}

    # ── 결투장: 카리나 영혼 소환수 0.35/0.35 + ghostPass ──
    mark('A_duel')
    kc = pg.evaluate("window.__JIU3D__.v5615.grantHero('karina')")
    pg.evaluate("(id)=>window.__JIU3D__.v5617.duel.setCompLv(id, 1)", kc['id'])
    pg.evaluate("window.__JIU3D__.v5617.duel.clear()")
    ds = pg.evaluate("(id)=>window.__JIU3D__.debugDuelStart('karina', id, 'friendly')", kc['id'])
    pg.wait_for_timeout(2600)
    d0 = pg.evaluate("window.__JIU3D__.v5619()")
    su = [a for a in d0['duel']['aux'] if a['kind'] == 'summon']
    ok('A10_duel_karina_summons_2_at_035', d0['duel']['active'] is True and len(su) == 2 and all(a['alive'] and a['ownerKey'] == 'karina' and a['ownerAtk'] and a['ownerHpMax'] and a['atk'] == max(5, round(a['ownerAtk'] * 0.35)) and a['hpMax'] == max(30, round(a['ownerHpMax'] * 0.35)) and a['ghostPass'] for a in su),
       {'aux': d0['duel']['aux']})
    inkd = d0['ink']['units']
    ok('A11_duel_ink_covers_duelists_and_summons', len([u for u in inkd if u['summon']]) == 2 and len([u for u in inkd if not u['enemy'] and not u['summon']]) >= 2 and all(u['meshes'] >= 1 and u['renderOrder'] == -1 for u in inkd),
       [(u['kind'], u['summon'], u['leader'], u['meshes'], u['rimMeshes']) for u in inkd])
    pg.screenshot(path=f'{RAW}/v5619_duel_karina_1280.png')
    pg.evaluate("window.__JIU3D__.debugDuelExit && window.__JIU3D__.debugDuelExit()"); pg.wait_for_timeout(1600)
    ok('A12_duel_exit_err0', pg.evaluate("window.__JIU3D__.state.map") != 'duel_arena' and len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0,
       {'map': pg.evaluate("window.__JIU3D__.state.map"), 'errs': errs[:3], 'bad': bad[:3]})
    keys_a = ls_keys(pg)
    ok('A13_no_new_localstorage_keys_sessionA', set(keys_a) <= _allowed and set(keys_base) <= set(keys_a), {'base': keys_base, 'now': keys_a, 'notInV5618': sorted(set(keys_a) - _allowed)})
    ctx.close(); b.close()

    # ══════════════ 세션 K (1280×720 · 카리나 리더 세이브 시드) ══════════════
    mark('K_seed')
    errs.clear(); bad.clear(); req_urls.clear()
    b, ctx, pg = new_page(p, 1280, 720)
    boot(pg, 'v5619seed')
    saved = pg.evaluate("localStorage.getItem('jiu3d_v5_save')")
    ctx.close(); b.close()
    j = json.loads(saved)
    l = next(c for c in j['owned'] if c and c.get('id') == 'karina')
    l['key'] = 'karina'; l['name'] = '카리나'; l['sex'] = 'f'; l['cm'] = 171; l['title'] = None; l['named'] = False
    b, ctx, pg = new_page(p, 1280, 720, seed=j)
    boot(pg, 'v5619k')
    pg.wait_for_timeout(1200)
    vk = pg.evaluate("window.__JIU3D__.v5619()")
    kk = vk['karina']
    ok('K01_karina_leader_save_scenario', kk['leaderIsKarina'] is True and kk['leaderKey'] == 'karina' and kk['summon'] == {'count': 2, 'atkRatio': 0.35, 'hpRatio': 0.35, 'ghostPass': True, 'cooldown': 15, 'range': 0.62, 'moveSpd': 1.31}
       and kk['harvest'] == {'radius': 1.9, 'coef': 0.6}, {'summon': kk['summon'], 'harvest': kk['harvest']})
    units = kk['units']
    ok('K02_summons_two_units_035_stats', len(units) == 2 and all(u['alive'] and u['ghostPass'] and u['atk'] == max(5, round(kk['leaderAtk'] * 0.35)) and u['hpMax'] == max(30, round(kk['leaderHp'] * 0.35)) for u in units),
       {'units': units, 'leaderAtk': kk['leaderAtk'], 'leaderHp': kk['leaderHp'], 'expAtk': max(5, round(kk['leaderAtk'] * 0.35)), 'expHp': max(30, round(kk['leaderHp'] * 0.35))})
    iuk = vk['ink']['units']
    ok('K03_ink_covers_karina_summons_enemies', len([u for u in iuk if u['leader'] and u['kind'] == 'karina' and u['rimMeshes'] == 1]) == 1 and len([u for u in iuk if u['summon'] and u['meshes'] == 1 and u['rimMeshes'] == 0]) == 2,
       [(u['kind'], u['name'], u['summon'], u['leader'], u['meshes'], u['rimMeshes']) for u in iuk])
    pg.screenshot(path=f'{RAW}/v5619_karina_field_1280.png')
    gp = pg.evaluate("window.__JIU3D__.v5619GhostProbe()")
    ok('K04_ghost_probe_passes_through_obstacle_cells', gp.get('ok') is True and gp.get('blockedSteps', 0) > 0 and gp.get('midBlocked', 0) >= 2 and gp.get('endGap', 1) < 0.06 and gp.get('ghostPass') is True, gp)
    ep = pg.evaluate("window.__JIU3D__.v5619EnforceProbe()")
    ok('K05_enforce_probe_ghost_stays_normal_snaps', ep.get('ok') is True and ep.get('ghostStay') is True and ep.get('normalSnap') is True, ep)
    # 영혼 수확 실측
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)"); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.debugTeleportZone('bridge')"); pg.wait_for_timeout(1600)
    pg.evaluate("(()=>{try{window.__JIU3D__.v5613.closeModal()}catch(e){} return 1;})()"); pg.wait_for_timeout(300)
    pg.evaluate("window.__JIU3D__.debugFreezeEnemies(false)")
    pg.evaluate("window.__JIU3D__.v5619ClearTargets()"); pg.wait_for_timeout(250)
    hs = pg.evaluate("window.__JIU3D__.v5619HarvestSetup()")
    hr = None
    for _ in range(50):
        pg.wait_for_timeout(150)
        hr = pg.evaluate("window.__JIU3D__.v5619HarvestRead(false)")
        if hs.get('ok') and hr.get('targetDelta', 0) > 0: break
    pg.wait_for_timeout(150)
    hr = pg.evaluate("window.__JIU3D__.v5619HarvestRead(true)")
    pg.screenshot(path=f'{RAW}/v5619_karina_harvest_1280.png')
    inside = [x for x in hr.get('ring', []) if x['dist'] <= 1.9 - 0.02]
    outside = [x for x in hr.get('ring', []) if x['dist'] >= 1.9 + 0.02]
    ok('K06_harvest_measured_radius_19_coef_060', hs.get('ok') is True and hs.get('castSkill') is True and hs.get('skillName') == '영혼 수확' and hr.get('ok') is True and hr.get('targetDelta', 0) > 0
       and len(inside) == 2 and len(outside) == 2 and hr.get('hitInside') == 2 and hr.get('hitOutside') == 0 and hr.get('insideWithinCoef') is True
       and all(x['delta'] >= hr['expMin'] and x['delta'] <= hr['expMax'] for x in inside) and all(x['delta'] == 0 for x in outside),
       {'setup': {k: hs.get(k) for k in ('castSkill', 'skillName', 'skillPow', 'radius', 'coef', 'pack')}, 'read': hr, 'expMin': hr.get('expMin'), 'expMax': hr.get('expMax')})
    pg.evaluate("window.__JIU3D__.debugKillAll()")
    R['data']['sessionK'] = {'karina': kk, 'ghost': gp, 'enforce': ep, 'harvestSetup': hs, 'harvestRead': hr}
    ok('K07_err0_no404_sessionK', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:3], 'bad': bad[:3], 'werr': pg.evaluate("(window.__errors||[]).slice(-3)")})
    ok('K08_no_new_localstorage_keys_sessionK', set(ls_keys(pg)) <= _allowed, {'now': ls_keys(pg), 'notInV5618': sorted(set(ls_keys(pg)) - _allowed)})
    ctx.close(); b.close()

    # ══════════════ 세션 F (1280×720 · 아바타 합성 2D 누끼 연출) ══════════════
    mark('F_fusion')
    errs.clear(); bad.clear(); req_urls.clear()
    b, ctx, pg = new_page(p, 1280, 720)
    boot(pg, 'v5619f')
    vf = pg.evaluate("window.__JIU3D__.v5619()")
    ok('F01_cutout_table_29', vf['cutouts']['count'] == 29 and len(vf['cutouts']['table']) == 29 and all(t['url'] and ('fb_' + t['key'] + '_cutout.webp') in t['url'] for t in vf['cutouts']['table']), vf['cutouts']['table'][:2])
    r1 = pg.evaluate("window.__JIU3D__.v5619FusionStart('seiren', {success: true})")
    pg.wait_for_timeout(400)
    pg.evaluate("window.__JIU3D__.fusionSkip()")   # video → stage
    pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.v5619FusionHold(1.5)")
    f15 = None
    for _ in range(20):
        pg.wait_for_timeout(250)
        f15 = pg.evaluate("window.__JIU3D__.v5619().fusion")
        a_ = (f15.get('actor2d') or {})
        if f15.get('actorKind') == '2d' and a_.get('loaded') and -2.65 < (f15.get('actorPos') or {}).get('z', 0) < -1.5 and 0.3 <= (f15.get('actorPos') or {}).get('opacity', 0) <= 1.0: break
    pg.wait_for_timeout(150)
    f15 = pg.evaluate("window.__JIU3D__.v5619().fusion")
    pg.screenshot(path=f'{RAW}/v5619_fusion_seiren_150_1280.png')
    a2 = f15.get('actor2d') or {}
    ok('F02_seiren_2d_actor_at_1_5s_entering', r1.get('ok') is True and f15['active'] and f15['phase'] == 'stage' and f15['actorKind'] == '2d' and a2.get('key') == 'seiren' and a2.get('loaded') is True
       and a2.get('texW') == 864 and a2.get('texH') == 1152 and a2.get('renderOrder') == 4 and a2.get('shadowOrder') == 3 and a2.get('fog') is True and a2.get('toneMapped') is False
       and 1.6 <= a2.get('planeH', 0) <= 1.8 and -2.65 < f15['actorPos']['z'] < -1.5 and f15['actorPos']['moving'] is True and 0.3 <= f15['actorPos']['opacity'] <= 1.0,
       {'fusion': {k: f15.get(k) for k in ('actorKind', 'heroKey', 'actorPos')}, 'a2': a2})
    pg.evaluate("window.__JIU3D__.v5619FusionHold(2.6)")
    f26 = None
    for _ in range(16):
        pg.wait_for_timeout(250)
        f26 = pg.evaluate("window.__JIU3D__.v5619().fusion")
        if (f26.get('actorPos') or {}).get('z', -9) > f15['actorPos']['z'] + 0.5 and (f26.get('actor2d') or {}).get('opacity', 0) >= 0.99: break
    pg.wait_for_timeout(150)
    f26 = pg.evaluate("window.__JIU3D__.v5619().fusion")
    pg.screenshot(path=f'{RAW}/v5619_fusion_seiren_260_1280.png')
    ok('F03_seiren_2d_actor_at_2_6s_advancing', f26['actorPos']['z'] > f15['actorPos']['z'] + 0.5 and f26['actorPos']['moving'] is True and f26['actor2d']['opacity'] >= 0.99 and f26['actor2d']['shadowOpacity'] > a2.get('shadowOpacity', 0),
       {'z15': f15['actorPos']['z'], 'z26': f26['actorPos']['z'], 'fo26': f26['actor2d']['opacity'], 'sh15': a2.get('shadowOpacity'), 'sh26': f26['actor2d']['shadowOpacity']})
    pg.evaluate("window.__JIU3D__.v5619FusionHold(4.2)")
    f42 = None
    for _ in range(20):
        pg.wait_for_timeout(250)
        f42 = pg.evaluate("window.__JIU3D__.v5619().fusion")
        if (f42.get('actor2d') or {}).get('shadow') and (f42.get('actorPos') or {}).get('wp') == 1: break
    pg.wait_for_timeout(150)
    f42 = pg.evaluate("window.__JIU3D__.v5619().fusion")
    pg.screenshot(path=f'{RAW}/v5619_fusion_seiren_420_1280.png')
    a42 = f42['actor2d']
    ok('F04_seiren_2d_actor_at_4_2s_on_dais_with_ground_shadow', abs(f42['actorPos']['z'] - 0.02) < 0.03 and f42['actorPos']['wp'] == 1 and f42['actorPos']['moving'] is False and a42['shadow'] is True
       and a42['shadowOpacity'] >= 0.55 and 0.9 <= a42['shadowW'] <= 1.2 and 0.14 <= a42['shadowD'] <= 0.2 and abs(a42['meshY'] - (0.5 - 0.0573) * a42['planeH']) < 0.01 and abs(a42['meshX'] - (0.5 - 0.4983) * a42['planeW']) < 0.01
       and 1.0 <= f42['actorPos']['scaleY'] <= 1.02 and 0.011 <= a42['amp'] <= 0.017 and 3.05 <= a42['breatheDur'] <= 4.4 and 0.42 <= a42['swayDeg'] <= 0.97,
       {'pos': f42['actorPos'], 'a2': a42})
    # 호흡/흔들림 실시간 진동 (단상 고정 프레임에서도 t 기준으로 계속 호흡 — 7회 샘플)
    samples = []
    for _ in range(7):
        pg.wait_for_timeout(550)
        fi = pg.evaluate("window.__JIU3D__.fusionInfo()")
        samples.append({'sy': fi['actorPos'].get('scaleY'), 'rz': fi['actorPos'].get('rotZ'), 'br': fi['actor2d']['opacity'] if fi.get('actor2d') else None})
    sys_ = [s['sy'] for s in samples if s['sy'] is not None]; rzs = [s['rz'] for s in samples if s['rz'] is not None]
    ok('F05_breathing_and_sway_live_oscillation', len(samples) == 7 and (max(sys_) - min(sys_)) >= 0.003 and (max(rzs) - min(rzs)) >= 0.006 and all(0.998 <= x <= 1.02 for x in sys_),
       {'scaleY': sys_, 'rotZ': rzs})
    R['data']['fusion_seiren'] = {'t15': f15, 't26': f26, 't42': f42, 'live': samples}
    pg.evaluate("window.__JIU3D__.v5619FusionHold(null); window.__JIU3D__.v5619FusionEnd()"); pg.wait_for_timeout(400)
    # 다른 키들
    others = []
    for key, opts, hold in [('karina', {'success': True}, 4.2), ('garent', {'success': True}, 4.2), ('sword_saint_v4', {'success': True}, 4.2), ('normal02_f', {'success': False}, 4.2)]:
        rr = pg.evaluate("(a)=>window.__JIU3D__.v5619FusionStart(a[0], a[1])", [key, opts])
        pg.wait_for_timeout(350)
        pg.evaluate("window.__JIU3D__.fusionSkip()"); pg.wait_for_timeout(200)
        pg.evaluate("(t)=>window.__JIU3D__.v5619FusionHold(t)", hold)
        fi = None
        for _ in range(24):
            pg.wait_for_timeout(250)
            fi = pg.evaluate("window.__JIU3D__.v5619().fusion")
            if fi.get('actorKind') == '2d' and (fi.get('actor2d') or {}).get('loaded') and (fi.get('actor2d') or {}).get('shadow') and abs((fi.get('actorPos') or {}).get('z', 9) - 0.02) < 0.03: break
        fp = pg.evaluate("window.__JIU3D__.fusionInfo()")
        pg.screenshot(path=f'{RAW}/v5619_fusion_{key}_420_1280.png')
        others.append({'key': key, 'start': rr, 'actorKind': fi['actorKind'], 'a2': fi['actor2d'], 'pos': fi['actorPos'], 'title': (fp.get('spoiler') or {}).get('title')})
        pg.evaluate("window.__JIU3D__.v5619FusionHold(null); window.__JIU3D__.v5619FusionEnd()"); pg.wait_for_timeout(350)
    ok('F06_other_keys_2d_cutout_loaded_and_fitted', all(o['start'].get('ok') and o['actorKind'] == '2d' and o['a2'] and o['a2']['loaded'] and o['a2']['key'] == o['key'] and abs(o['pos']['z'] - 0.02) < 0.03 and o['a2']['shadow'] is True for o in others)
       and abs(others[0]['a2']['meshX'] - (0.5 - 0.4693) * others[0]['a2']['planeW']) < 0.01 and abs(others[0]['a2']['meshY'] - (0.5 - 0.0503) * others[0]['a2']['planeH']) < 0.01 and '아바타 합성 성공' in (others[0]['title'] or '') and '아바타 합성 실패' in (others[3]['title'] or ''),
       [{'key': o['key'], 'kind': o['actorKind'], 'loaded': (o['a2'] or {}).get('loaded'), 'url': (o['a2'] or {}).get('url'), 'title': o['title'], 'meshX': (o['a2'] or {}).get('meshX')} for o in others])
    R['data']['fusion_others'] = others
    badkey = pg.evaluate("(()=>{ try { return window.__JIU3D__.v5619FusionStart('goblin', {}); } catch(e) { return {err:String(e)}; } })()")
    ok('F07_non_cutout_key_returns_no_cutout_key', badkey.get('ok') is False and badkey.get('reason') == 'no_cutout_key', badkey)
    glb_2d = [u for u in req_urls if ('garent_h35' in u)]
    ok('F08_2d_fusion_did_not_load_3d_glb_for_garent', len(glb_2d) == 0, {'garent_glb_reqs': glb_2d[:3]})
    ok('F09_err0_no404_sessionF', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

    # ══════════════ 세션 C (1024×768 4:3) ══════════════
    mark('C_1024x768')
    errs.clear(); bad.clear()
    b, ctx, pg = new_page(p, 1024, 768)
    boot(pg, 'v5619c')
    vc = pg.evaluate("window.__JIU3D__.v5619()")
    ic = vc['ink']
    ok('C01_1024x768_ink_px_fixed_world_scales_with_height', vc['badge'] == '3D · v5.6.19' and abs(ic['uW'] - ic['px'] * ic['worldPerPx']) < 0.0002 and abs(ic['worldPerPx'] - 5.1442 / 768) < 0.0006
       and len(ic['units']) >= 1 and all(u['side'] == 'FrontSide' and u['renderOrder'] == -1 for u in ic['units']), {'worldPerPx': ic['worldPerPx'], 'uW': ic['uW'], 'uRimW': ic['uRimW']})
    r = pg.evaluate("window.__JIU3D__.v5619FusionStart('seiren', {success: true})"); pg.wait_for_timeout(350)
    pg.evaluate("window.__JIU3D__.fusionSkip()"); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.v5619FusionHold(4.2)")
    fc = None
    for _ in range(20):
        pg.wait_for_timeout(250)
        fc = pg.evaluate("window.__JIU3D__.v5619().fusion")
        if (fc.get('actor2d') or {}).get('loaded') and (fc.get('actor2d') or {}).get('shadow') and abs((fc.get('actorPos') or {}).get('z', 9) - 0.02) < 0.03: break
    pg.wait_for_timeout(150)
    fc = pg.evaluate("window.__JIU3D__.v5619().fusion")
    pg.screenshot(path=f'{RAW}/v5619_fusion_seiren_420_1024x768.png')
    pg.evaluate("window.__JIU3D__.v5619FusionHold(null); window.__JIU3D__.v5619FusionEnd()"); pg.wait_for_timeout(300)
    ok('C02_1024x768_fusion_2d_stage_fits', r.get('ok') and fc['actorKind'] == '2d' and fc['actor2d']['loaded'] and fc['actor2d']['shadow'] and abs(fc['actorPos']['z'] - 0.02) < 0.03,
       {'a2': fc.get('actor2d'), 'pos': fc.get('actorPos')})
    ok('C03_err0_1024x768', len(errs) == 0 and len(bad) == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

    # ══════════════ 세션 B (900×432 폴드8 접은 화면) ══════════════
    mark('B_900x432')
    errs.clear(); bad.clear()
    b, ctx, pg = new_page(p, 900, 432)
    boot(pg, 'v5619b')
    vb = pg.evaluate("window.__JIU3D__.v5619()")
    ib = vb['ink']
    ok('B01_900x432_ink_px_fixed_world_scales_with_height', vb['badge'] == '3D · v5.6.19' and abs(ib['uW'] - ib['px'] * ib['worldPerPx']) < 0.0002 and abs(ib['worldPerPx'] - 5.1442 / 432) < 0.001
       and len(ib['units']) >= 1 and all(u['side'] == 'FrontSide' and u['renderOrder'] == -1 and u['depthWrite'] is False for u in ib['units']), {'worldPerPx': ib['worldPerPx'], 'uW': ib['uW'], 'uRimW': ib['uRimW']})
    pg.screenshot(path=f'{RAW}/v5619_900x432.png')
    ok('B02_err0_900x432', len(errs) == 0 and len(bad) == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

passed = sum(1 for v in R['checks'].values() if v['ok']); total = len(R['checks'])
R['passed'] = passed; R['total'] = total
R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
with open(f'{OUT}/v5619_verify_report.json', 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('RESULT', passed, '/', total, 'FAILS:', [k for k, v in R['checks'].items() if not v['ok']], 'elapsed', round(time.time() - T0, 1))
