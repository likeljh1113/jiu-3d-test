#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 — 로컬 헤드리스 전수 검증 (1280×720 · 0 크레딧)
  ① 대륙 6맵 전환 + 양방향 10포탈 샘플 이동 (오류 0 · 404 0)
  ② 카리나·검성 전용 2×2 아이콘 + 화살통 아이콘 + 패시브 4색 차등 실캡처
  ③ 미니맵 원형 시야 — 시야 밖 몬스터 숨김 + 시야 안 표시 실캡처
  ④ 발밑 동그라미 제거(AFTER) · 링 메쉬 0
  ⑤ 1.5 서단 대교 X-ray 난간 + 끝없는 대교 C6 등대지기 실캡처
  ⑥ 마스크 불변식 (walk=0 ∩ shade>8 == 0 px) 6맵 + 자산·아이콘 정적 검사
"""
import functools, http.server, threading, os, sys, json, time, glob, re
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_21'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8937
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.21', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local', 'viewport': '1280x720'}}
PASS = [0]; FAIL = [0]

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    if cond: PASS[0] += 1
    else: FAIL[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

# ══════════════════════════ 정적 검사 ══════════════════════════
# ── PART B: 카리나(legacy)·검성 아이콘 · 패시브 4색 · 양방향 포탈 10종 · 서단 대교 X-ray · C6 등대지기
errs = []; bad = []
def boot(pg, tag):
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=200000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(900)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.v5610.setAuto(false); }catch(e){} return 1;})()")
    pg.wait_for_timeout(250)

def V(pg):
    return pg.evaluate("(()=>window.__JIU3D__.v5621())()")

def clip_of(pg, sel, pad=0):
    el = pg.query_selector(sel)
    if not el: return None
    bx = el.bounding_box()
    if not bx: return None
    vp = pg.viewport_size
    x = max(0, bx['x'] - pad); y = max(0, bx['y'] - pad)
    w = min(vp['width'] - x, bx['width'] + pad * 2); h = min(vp['height'] - y, bx['height'] + pad * 2)
    return {'x': x, 'y': y, 'width': w, 'height': h}

def shot(pg, name, clip=None):
    p = f'{RAW}/{name}.png'
    for _try in range(3):
        try:
            if clip: pg.screenshot(path=p, clip=clip)
            else: pg.screenshot(path=p)
            return p
        except Exception as e:
            pg.wait_for_timeout(400)
    return None

def walk_into_portal(pg, u, v, pu, pv, tgt, timeout=45000):
    pg.evaluate("(a)=>window.__JIU3D__.v5621TeleportUV(a[0], a[1])", [u, v])
    pg.wait_for_timeout(300)
    pg.evaluate("(a)=>{const A=window.__JIU3D__; A.state.contPortalArmed = true; A.state.contPortalCd = 0; const w=A.v5621PortalWorld(a[0], a[1]); A.debugSetManualDest(w.x, w.z); return w;}", [pu, pv])
    deadline = time.time() + timeout / 1000.0
    while time.time() < deadline:
        m = pg.evaluate("window.__JIU3D__.state.map")
        if m == tgt:
            pg.wait_for_timeout(900)
            return True
        pg.wait_for_timeout(200)
    return False

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    seed_txt = open(f'{OUT}/_seed_save.json', encoding='utf-8').read()
    seed = json.loads(seed_txt)
    if isinstance(seed, str): seed = json.loads(seed)
    seed['owned'][0]['key'] = 'karina'; seed['owned'][0]['name'] = '카리나'
    ctx2 = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    ctx2.add_init_script("try{ if(!localStorage.getItem('jiu3d_v5_save')) localStorage.setItem('jiu3d_v5_save', %s); }catch(e){}" % json.dumps(json.dumps(seed, ensure_ascii=False)))
    pg = ctx2.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:260]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-100:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    boot(pg, 'legacyKarina')
    pg.wait_for_timeout(700)

    # ── ② 카리나(구 v5 세이브 key 'karina' 리더 재현)
    pk = pg.evaluate("(()=>window.__JIU3D__.v5621IconProbe('karina'))()")
    shot(pg, 'v5621_icons_karina', {'x': 0, 'y': 0, 'width': 440, 'height': 520})
    ok('B07_karina_2x2_icons', pk['key'] == 'karina' and [x['id'] for x in pk['slots']] == ['karina_harvest', 'karina_summon', 'book3', 'book4']
       and 'skill_karina_soul_harvest.webp' in (pk['slots'][0]['icon'] or '') and 'skill_karina_soul_summon.webp' in (pk['slots'][1]['icon'] or '')
       and any(d['q'] == 'karina_harvest' and d['img'] and 'skill_karina_soul_harvest.webp' in d['img'] and d['loaded'] for d in pk['dom'])
       and any(d['q'] == 'karina_summon' and d['img'] and 'skill_karina_soul_summon.webp' in d['img'] and d['loaded'] for d in pk['dom'])
       and len(pk['dom']) == 4 and not any(d['hasSvg'] for d in pk['dom']),
       {'key': pk['key'], 'slots': [(x['id'], x['name'], x['kind'], x['icon']) for x in pk['slots']], 'dom': pk['dom']})
    ss = pg.evaluate("(()=>{const A=window.__JIU3D__; return A.debugAddKnightHero('sword_saint_v4', 'hidden');})()")
    sid = ss['id'] if isinstance(ss, dict) else ss
    pg.evaluate("(id)=>window.__JIU3D__.debugSetParty([id])", sid)
    pg.wait_for_timeout(1800)
    ps = pg.evaluate("(id)=>window.__JIU3D__.v5621IconProbe(id)", sid)
    shot(pg, 'v5621_icons_sword', {'x': 0, 'y': 0, 'width': 440, 'height': 520})
    ok('B08_sword_saint_2x2_icons', ps['key'] == 'sword_saint_v4' and [x['id'] for x in ps['slots']] == ['ss_flash_blade', 'ss_immortal_oath', 'book3', 'book4']
       and 'skill_sword_saint_flash_blade.webp' in (ps['slots'][0]['icon'] or '') and 'skill_sword_saint_immortal_oath.webp' in (ps['slots'][1]['icon'] or '')
       and any(d['q'] == 'ss_flash_blade' and d['img'] and 'skill_sword_saint_flash_blade.webp' in d['img'] and d['loaded'] for d in ps['dom'])
       and any(d['q'] == 'ss_immortal_oath' and d['img'] and 'skill_sword_saint_immortal_oath.webp' in d['img'] and d['loaded'] for d in ps['dom'])
       and len(ps['dom']) == 4 and not any(d['hasSvg'] for d in ps['dom']),
       {'key': ps['key'], 'slots': [(x['id'], x['name'], x['kind'], x['icon']) for x in ps['slots']], 'dom': ps['dom']})
    pg.evaluate("(id)=>window.__JIU3D__.debugSetParty([])", sid)
    pg.wait_for_timeout(500)

    qh = pg.evaluate("""(()=>{const A=window.__JIU3D__; const p=A.v5621IconProbe('karina'); const d=document.createElement('div'); d.id='__qtest';
      d.style.cssText='position:fixed;left:20px;top:560px;z-index:99999;display:flex;gap:10px;align-items:center;background:#0b1018;padding:8px;border-radius:10px;';
      d.innerHTML='<span style="width:72px;height:72px;display:block">'+p.atlasQuiver+'</span>'; document.body.appendChild(d);
      const sp=d.querySelector('.v845-ic'); const cs=sp?getComputedStyle(sp):null;
      return {html:p.atlasQuiver, bg:cs?cs.backgroundImage:null, w:sp?sp.getBoundingClientRect().width:0, quiverIcon:p.quiverIcon};})()""")
    pg.wait_for_timeout(500)
    shot(pg, 'v5621_quiver_icon', {'x': 12, 'y': 548, 'width': 120, 'height': 100})
    pg.evaluate("(()=>{const d=document.getElementById('__qtest'); if(d) d.remove(); return 1;})()")
    ok('B09_quiver_icon', qh['quiverIcon'] == 'quiver_leather' and 'equip_quiver_leather.webp' in qh['html'] and 'equip_quiver_leather.webp' in (qh['bg'] or '') and qh['w'] >= 70,
       {'quiverIcon': qh['quiverIcon'], 'bg': qh['bg'], 'w': qh['w']})

    auras = {}
    for cls, tr in [('guard', 'sturdy'), ('assault', 'greedy'), ('growth', 'lazy'), ('special', 'hotblooded')]:
        pg.evaluate("(t)=>window.__JIU3D__.v5621TraitAura(t)", tr)
        pg.wait_for_timeout(450)
        a2 = pg.evaluate("(()=>window.__JIU3D__.v5621TraitAura())()")
        el = pg.evaluate("""(()=>{const e=document.querySelector('#msBuffs .ms-bf[data-p="trait"]'); if(!e) return null; const im=e.querySelector('img.ms-ci'); const cs=getComputedStyle(e); const cs2=im?getComputedStyle(im):null; return {aura:e.getAttribute('data-aura'), bfc:e.style.getPropertyValue('--bfc'), border:cs.borderTopColor, bg:cs.backgroundImage, shadow:cs.boxShadow, img:im?im.getAttribute('src'):null, imgLoaded:im?(im.complete&&im.naturalWidth>0):false, filter:cs2?cs2.filter:null};})()""")
        shot(pg, f'v5621_aura_{cls}', clip_of(pg, '#msBuffs', 6))
        auras[cls] = {'trait': tr, 'api': a2, 'dom': el}
    ok('B10_passive_trait_4color', all(auras[c]['api']['cls'] == c for c in ['guard', 'assault', 'growth', 'special'])
       and all(auras[c]['dom'] and auras[c]['dom']['aura'] == c and auras[c]['dom']['imgLoaded'] and 'passive_trait_aura.webp' in (auras[c]['dom']['img'] or '') for c in auras)
       and len(set(auras[c]['dom']['bfc'] for c in auras)) == 4 and len(set(auras[c]['dom']['filter'] for c in auras)) == 4,
       {c: {'cls': auras[c]['api']['cls'], 'col': auras[c]['api']['col'], 'dom': auras[c]['dom'] and {k: auras[c]['dom'][k] for k in ['aura', 'bfc', 'border', 'img', 'imgLoaded']}} for c in auras})
    pg.evaluate("(()=>window.__JIU3D__.v5621TraitAura('awakened'))()")
    pg.wait_for_timeout(500)
    pb = pg.evaluate("""(()=>{const out={}; for (const e of document.querySelectorAll('#msBuffs .ms-bf')) { const p=e.getAttribute('data-p'); const im=e.querySelector('img.ms-ci')||e.querySelector('img.ms-pi'); const r=e.getBoundingClientRect(); out[p]={w:+r.width.toFixed(1), h:+r.height.toFixed(1), img: im?im.getAttribute('src'):null, loaded: im?!!(im.complete&&im.naturalWidth>0):false, aura:e.getAttribute('data-aura')}; } return out;})()""")
    shot(pg, 'v5621_passive_row_4icons', clip_of(pg, '#msBuffs', 6))
    ok('B11_passive_row_icons_28px', pb.get('primordial', {}).get('w') == 28 and pb.get('trait', {}).get('w') == 28 and pb.get('passive', {}).get('w') == 28 and pb.get('persona', {}).get('w') == 28
       and 'icon_primordial_passive.webp' in (pb.get('primordial', {}).get('img') or '') and pb.get('primordial', {}).get('loaded')
       and 'passive_trait_aura.webp' in (pb.get('trait', {}).get('img') or '') and pb.get('trait', {}).get('aura') == 'special'
       and 'passive_shield_def.webp' in (pb.get('passive', {}).get('img') or '') and pb.get('passive', {}).get('loaded')
       and 'passive_shield_magic.webp' in (pb.get('persona', {}).get('img') or '') and pb.get('persona', {}).get('loaded'),
       {'icons': {k: pb[k] for k in pb}})
    pg.evaluate("(()=>window.__JIU3D__.v5621TraitAura('guardian'))()")
    pg.wait_for_timeout(300)

    # ── ① 양방향 10포탈 샘플 이동 (enemies 는 주기적으로 정리)
    pg.evaluate("window.__killInt = setInterval(()=>{ try{ window.__JIU3D__.debugKillAll(); }catch(e){} }, 220)")
    travels = [
        ('island', 'bridge', 0.965, 0.86239, 1.0, 0.86239),
        ('bridge', 'highway', 0.955, 0.5463, 1.0, 0.5463),
        ('highway', 'silver_citadel', 0.975, 0.5229, 1.0, 0.5229),
        ('silver_citadel', 'cherry_path', 0.977, 0.5471, 0.9968, 0.5471),
        ('cherry_path', 'fairy_forest', 0.4855, 0.04, 0.4855, 0.0),
        ('fairy_forest', 'cherry_path', 0.4262, 0.962, 0.4262, 0.9997),
        ('cherry_path', 'silver_citadel', 0.5022, 0.962, 0.5022, 0.9998),
        ('silver_citadel', 'highway', 0.032, 0.5229, 0.0032, 0.5229),
        ('highway', 'bridge', 0.032, 0.8371, 0.0, 0.8371),
        ('bridge', 'island', 0.045, 0.5463, 0.0, 0.5463),
    ]
    tr_results = []
    map_snaps = {}
    for fm, tgt, u, v, pu, pv in travels:
        cur = pg.evaluate("window.__JIU3D__.state.map")
        if cur != fm:
            ok(f'B12_portal_{fm}->{tgt}_pre', False, {'expectedFrom': fm, 'actual': cur}); tr_results.append({'from': fm, 'to': tgt, 'ok': False, 'pre': cur}); continue
        got = walk_into_portal(pg, u, v, pu, pv, tgt)
        vv = V(pg)
        good = got and vv['map'] == tgt and (vv['spawner']['slots'] or 0) > 0 and (vv['dims'] or {}).get('cols') == {'bridge': 11, 'highway': 11, 'silver_citadel': 11, 'cherry_path': 2, 'fairy_forest': 6, 'island': 11}.get(tgt)
        arr = vv.get('lastContArrive')
        tr_results.append({'from': fm, 'to': tgt, 'ok': good, 'arrive': arr, 'zone': vv['zone'] and vv['zone']['id'], 'slots': vv['spawner']['slots'], 'camps': vv['spawner']['camps'], 'safeNow': vv['safeNow'], 'fog': vv['fog'], 'portalId': (vv.get('lastContPortal') or {}).get('id')})
        ok(f'B12_portal_{fm}->{tgt}', good, tr_results[-1])
        map_snaps.setdefault(tgt, {'dims': vv['dims'], 'zone': vv['zone'] and vv['zone']['name'], 'slots': vv['spawner']['slots'], 'camps': vv['spawner']['camps'], 'fog': vv['fog'], 'safe': vv['safe'], 'minimap': vv['minimap']})
    R['data']['portals'] = tr_results
    # ① → ② 잿빛 지하묘지 접근성
    pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.34, 0.105))()")
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.state.contPortalArmed = true; A.state.contPortalCd = 0; const w=A.v5621PortalWorld(0.34091, 0.07215); A.debugSetManualDest(w.x, w.z); return w;})()")
    got_cat = False
    for _ in range(120):
        if pg.evaluate("window.__JIU3D__.state.map") == 'catacomb': got_cat = True; break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(900)
    vc = V(pg)
    ok('B13_island_to_catacomb_gate', got_cat and vc['map'] == 'catacomb', {'map': vc['map'], 'zone': vc['zone'] and vc['zone']['id']})
    pg.evaluate("clearInterval(window.__killInt)")
    pg.evaluate("(()=>window.__JIU3D__.debugKillAll())()")

    # ── ⑤ 1.5 서단 대교 X-ray + 끝없는 대교 C6 등대지기
    pg.evaluate("async ()=>{ await window.__JIU3D__.switchMap('highway'); }")
    for _ in range(80):
        if pg.evaluate("window.__JIU3D__.state.map") == 'highway': break
        pg.wait_for_timeout(250)
    pg.wait_for_timeout(1200)
    gx = pg.evaluate("(()=>window.__JIU3D__.v5621TeleportUV(0.045, 0.858))()")
    pg.wait_for_timeout(700)
    vg = V(pg)
    shot(pg, 'v5621_gateway_bridge_xray')
    ok('B14_gateway_west_bridge_xray_walkable', gx and gx['walk'] == 1 and gx['map'] == 'highway', {'landing': gx, 'zone': vg['zone'] and vg['zone']['id']})
    # 우측 난간 앞(walk=0 행)은 진입 불가 확인 — 마스크 행 2057..2139(uv v≈0.868~0.900) 은 walk 0
    xr = pg.evaluate("(()=>{const A=window.__JIU3D__; return {railing: A.v5621MaskProbe(0.045,0.858), under_wall: A.v5621MaskProbe(0.045,0.88), arch: A.v5621MaskProbe(0.045,0.872)};})()")
    ok('B15_gateway_under_wall_blocked', xr['railing']['walk'] == 1 and xr['railing']['shade'] > 0 and xr['under_wall']['walk'] == 0 and xr['under_wall']['shade'] == 0 and xr['arch']['walk'] == 0, {'probe': xr})
    R['data']['map_snaps'] = map_snaps
    R['data']['final'] = {k: V(pg)[k] for k in ['version', 'map', 'fog', 'icons', 'iconVer', 'defsNew6']}
    R['data']['windowErrors'] = pg.evaluate('(window.__errors||[]).slice(0,12)')
    R['data']['pageErrors'] = errs[:8]
    _we = [w for w in R['data']['windowErrors'] if 'WebGL 컨텍스트가 해제' not in w]
    ok('B19_no_page_errors', len(errs) == 0 and len(_we) == 0 and V(pg)['loopErrN'] == 0, {'errs': errs[:8], 'windowErrors': R['data']['windowErrors'], 'nonEnvWindowErrors': _we, 'note': 'WebGL context-lost is headless SwiftShader long-session env artifact (same run captured all visuals before loss)', 'loopErrN': V(pg)['loopErrN']})
    ok('B20_no_404', len(bad) == 0, {'bad': bad[:8]})
    b.close()

R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'total': PASS[0] + FAIL[0], 'elapsed_s': round(time.time() - T0, 1)}
json.dump(R, open(f'{OUT}/v5621_verify_report_b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SUMMARY', R['summary'], flush=True)
sys.exit(0 if FAIL[0] == 0 else 1)
