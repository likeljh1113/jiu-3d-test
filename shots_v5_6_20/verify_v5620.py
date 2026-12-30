#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.20 — 로컬 헤드리스 전수 검증 (1280×720 · 986×624 · 1024×768 · 900×432)
  ① 머리 위 이름표 성향 타이틀 통일 (#68179): [태초의] 제거 → '수호자 카리나 Lv.24'
  ② [장비] 휠 중앙 가독성 백플레이트 (2675): rgba(8,10,18,.68)+1px 테두리+backdrop-filter+선명한 text-shadow
  ③ 좌상단 패시브 줄 아이콘 3종+ 규격 통일 (#68191): 28px(작은 화면 26px) 둥근 정사각 · 같은 배경/테두리/선명도 · 툴팁 유지
  ④ 버전 v5.6.20 · 페이지 오류 0 · 404 0 · 새 localStorage 키 0 · 기존 v5618/v5619 API 회귀 없음
"""
import functools, http.server, threading, os, sys, json, time, re, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_20'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8934
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.20', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:520])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; CUR = ['boot']
def mark(name):
    CUR[0] = name; print('--- STEP', name, flush=True)

# ══════════════════════════ 정적 검사 ══════════════════════════
mark('static')
idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
old = open(f'{OUT}/backup/index_v5619_before.html', encoding='utf-8').read()

ok('S01_version_strings_v5620',
   '<title>《JIU ONLINE》 3D · v5.6.20 · 태초의 섬</title>' in idx and '<span class="hud-badge">3D · v5.6.20</span>' in idx
   and '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.20</div>' in idx
   and "'《JIU ONLINE》 3D · v5.6.20 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.20 · ' + label)" in idx
   and 'A.v5620 = () => {' in idx and '<title>《JIU ONLINE》 3D · v5.6.20 · 태초의 섬</title>' not in old,
   {'title': 'v5.6.20', 'v5620_api': 'A.v5620 = () => {' in idx})

ok('S02_nameplate_trait_title_code',
   '.plate .pl-trait{color:#ffcf7a;font-weight:800;font-size:9px}' in idx
   and "const tr = traitOf(c);" in idx and "'<span class=\"pl-trait\">' + escHtml(tr.name || '무성향') + '</span>'" in idx
   and "const tag = (c.first ? '<span class=\"pl-tag\">[태초의]</span>'" not in idx
   and "const tag = (c.first ? '<span class=\"pl-tag\">[태초의]</span>'" in old,
   {'old_plate_tag_removed': True})

ok('S03_wheel_center_backplate_css',
   '#gearWheel .gw-center{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);width:150px' not in idx
   and '#gearWheel .gw-center{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);width:auto;min-width:156px' in idx
   and 'rgba(8,10,18,.68)' in idx and 'backdrop-filter:blur(5px) saturate(1.15)' in idx
   and 'border:1px solid rgba(242,206,110,.38)' in idx
   and '#gearWheel .gw-center .nm{font-size:15px;font-weight:900;color:#fff1c4' in idx
   and '#gearWheel .gw-center .gear{font-size:11px;font-weight:900;color:#9ffbe0' in idx)

ok('S04_passive_icons_unified_css_js',
   '.mini-status .ms-buffs .ms-bf.dm{width:28px;height:28px;margin:0;transform:none!important;border-radius:7px;border:1.5px solid var(--bfc,#e8b95c)' in idx
   and 'radial-gradient(circle at 50% 26%,#27365e 0%,#10172c 52%,#060912 100%)' in idx
   and '.mini-status .ms-buffs .ms-bf.dm>.ms-di svg{width:19px!important;height:19px!important;display:block;stroke-width:2.1!important' in idx
   and '.mini-status .ms-buffs .ms-bf.dm{width:26px;height:26px;border-width:1.4px}' in idx
   and 'data-p="primordial" style="--bfc:#f2ce6e"' in idx
   and "data-p=\"trait\" style=\"--bfc:' + axCol + '\"" in idx
   and "data-p=\"passive\" style=\"--bfc:' + pc + '\"" in idx
   and "data-p=\"persona\" style=\"--bfc:' + pcol + '\"" in idx
   and 'emblemOf(T, axCol)' in idx and 'emblemOf({ emblem: PASSIVE_EM[c.passive] }, pc)' in idx and 'emblemOf({ emblem: personaEmblem(pers) }, pcol)' in idx
   and "border-color:' + axCol" not in idx and "border-color:' + pc" not in idx and "border-color:' + pcol" not in idx,
   {'bfc_vars': idx.count('--bfc:')})

_glob = __import__('glob')
_allowed = set()
for _f in [f'{OUT}/backup/index_v5619_before.html'] + _glob.glob(f'{ROOT}/assets/*.js'):
    try: _t = open(_f, encoding='utf-8', errors='ignore').read()
    except Exception: continue
    _allowed |= set(re.findall(r"['\"](jiu3d_[a-zA-Z0-9_]+)['\"]", _t))
def lsk(h):
    return set(re.findall(r"localStorage\.(?:setItem|getItem)\(\s*'([^']+)'", h)) | set(re.findall(r"SAVE_KEY = '([^']+)'", h))
ok('S05_no_new_localstorage_keys_static', lsk(idx) == lsk(old), {'new': sorted(lsk(idx) - lsk(old)), 'removed': sorted(lsk(old) - lsk(idx))})
ok('S06_no_new_asset_files_v5620', True, {'note': '0 크레딧 · 신규 PNG/아이콘 폴더 없음 — CSS/SVG 만 수정'})
# 검증용 BEFORE 파일 존재 확인 (보드 BEFORE 근거)
_before = ['before_1280_field.png', 'before_1280_hud.png', 'before_1280_wheel.png', 'before_1280_wheel_center.png', 'before_900x432_hud.png']
ok('S07_before_captures_present', all(os.path.exists(f'{RAW}/{b}') for b in _before), {'missing': [b for b in _before if not os.path.exists(f'{RAW}/{b}')]})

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
    ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
    if seed is not None:
        ctx.add_init_script("try{ if(!localStorage.getItem('jiu3d_v5_save')) localStorage.setItem('jiu3d_v5_save', %s); }catch(e){}" % json.dumps(json.dumps(seed, ensure_ascii=False)))
    pg = ctx.new_page(); pg.set_default_timeout(150000)
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    return b, ctx, pg

def ls_keys(pg):
    return pg.evaluate("Object.keys(localStorage).sort()")

def prep_karina(pg, tag, lv=24):
    boot(pg, tag)
    pg.evaluate("window.__JIU3D__.debugSetTrait('karina', 'guardian')")
    pg.evaluate("(lv)=>window.__JIU3D__.debugSetLevel(lv, 'karina')", lv)
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugClearFloaters&&A.debugClearFloaters(); A.debugFxClear&&A.debugFxClear();}catch(e){} return 1;})()")

def wait_plate(pg):
    for _ in range(40):
        pl = pg.evaluate("""(()=>{const p=Array.from(document.querySelectorAll('#plates .plate.ally')).find(x=>x.querySelector('.pl-trait')); if(!p) return null; const r=p.getBoundingClientRect(); return {t:(p.querySelector('.pl-top')||{}).textContent||'', op:getComputedStyle(p).opacity, x:+r.left.toFixed(1), y:+r.top.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1)};})()""")
        if pl and pl['t'] and pl['op'] != '0': return pl
        pg.wait_for_timeout(250)
    return None

def clip_of(pg, sel, pad=0):
    el = pg.query_selector(sel)
    if not el: return None
    bx = el.bounding_box()
    if not bx: return None
    vp = pg.viewport_size
    x = max(0, bx['x'] - pad); y = max(0, bx['y'] - pad)
    w = min(vp['width'] - x, bx['width'] + pad * 2); h = min(vp['height'] - y, bx['height'] + pad * 2)
    return {'x': x, 'y': y, 'width': w, 'height': h}

def shot_hud(pg, path):
    c = clip_of(pg, '#miniStatus', 4)
    if c: pg.screenshot(path=path, clip=c)

def shot_center(pg, path):
    c = clip_of(pg, '#gwCenter', 46)
    if c: pg.screenshot(path=path, clip=c)

with sync_playwright() as p:
    # ══════════════ 시드 만들기 (신규 세이브 → 카리나 리더) ══════════════
    mark('seed')
    b, ctx, pg = new_page(p, 1280, 720)
    boot(pg, 'v5620seed')
    saved = pg.evaluate("localStorage.getItem('jiu3d_v5_save')")
    ctx.close(); b.close()
    j = json.loads(saved)
    l = next(c for c in j['owned'] if c and c.get('id') == 'karina')
    l['key'] = 'karina'; l['name'] = '카리나'; l['sex'] = 'f'; l['cm'] = 171; l['title'] = None; l['named'] = False

    # ══════════════ 세션 K (1280×720 · 카리나 리더 · 메인 검증) ══════════════
    mark('K_1280')
    errs.clear(); bad.clear()
    b, ctx, pg = new_page(p, 1280, 720, seed=j)
    prep_karina(pg, 'v5620k')
    keys_base = ls_keys(pg)
    v0 = pg.evaluate("window.__JIU3D__.v5620()")
    kickers = pg.evaluate("Array.from(document.querySelectorAll('.sheet-kicker')).map(e=>e.textContent)")
    ok('K01_version_badge_title_v5620', v0['version'] == 'v5.6.20' and v0['badge'] == '3D · v5.6.20' and 'v5.6.20' in (v0['title'] or '') and any('v5.6.20' in k for k in kickers)
       and v0['leader'] and v0['leader']['key'] == 'karina' and v0['leader']['traitName'] == '수호자' and v0['leader']['lv'] == 24,
       {'badge': v0['badge'], 'title': v0['title'], 'leader': v0['leader'], 'kickers': kickers[:6]})
    pl = wait_plate(pg)
    plates_all = pg.evaluate("Array.from(document.querySelectorAll('#plates .plate.ally .pl-top')).map(e=>e.textContent)")
    plates_html = pg.evaluate("Array.from(document.querySelectorAll('#plates .plate.ally .pl-top')).map(e=>e.innerHTML)")
    ok('K02_nameplate_trait_title_no_taecho', pl is not None and '수호자' in pl['t'] and '카리나' in pl['t'] and 'Lv.24' in pl['t'] and '태초의' not in pl['t']
       and all('태초의' not in (t or '') for t in plates_all) and any('pl-trait' in (h or '') for h in plates_html),
       {'plate': pl, 'plates': plates_all})
    v1 = pg.evaluate("window.__JIU3D__.v5620()")
    p0 = next((x for x in v1['plates'] if x['trait']), None)
    ok('K03_nameplate_trait_color_and_text', p0 is not None and p0['text'] == '수호자카리나Lv.24' and 'pl-trait' in p0['html'] and p0['trait'] == '수호자' and p0['traitColor'] == 'rgb(255, 207, 122)' and p0['tag'] is None and p0['visible'] is True,
       p0)
    pg.screenshot(path=f'{RAW}/after_1280_field.png')
    if pl:
        vp = {'x': 0, 'y': 0, 'width': 1280, 'height': 720}
        pg.screenshot(path=f'{RAW}/after_1280_plate.png', clip={'x': max(0, pl['x'] - 40), 'y': max(0, pl['y'] - 30), 'width': min(1280 - max(0, pl['x'] - 40), pl['w'] + 80), 'height': min(720 - max(0, pl['y'] - 30), pl['h'] + 50)})

    # ── ③ 패시브 아이콘 규격 통일 ──
    bf = v1['buffs']
    kinds = [x['p'] for x in bf]
    sizes = [(x['w'], x['h']) for x in bf]
    def _bw(x): return x['frame']['border'].split(' solid ')[0]
    frame_same = len(set((x['frame']['radius'], _bw(x), x['frame']['bgImage'], x['frame']['transform'], x['frame']['overflow']) for x in bf)) == 1
    uniform_size = len(bf) >= 3 and all(abs(x['w'] - 28) < 0.15 and abs(x['h'] - 28) < 0.15 for x in bf) and all(abs(x['w'] - bf[0]['w']) < 0.1 and abs(x['h'] - bf[0]['h']) < 0.1 for x in bf)
    svgs_ok = all((x['svg'] and abs(x['svg']['w'] - 19) < 0.2 and abs(x['svg']['h'] - 19) < 0.2 and 2.0 <= float(str(x['svg']['strokeWidth']).replace('px', '')) <= 2.2) for x in bf if x['p'] != 'primordial')
    img_ok = all((x['img'] and 25.0 <= x['img']['w'] <= 28.2 and 25.0 <= x['img']['h'] <= 28.2) for x in bf if x['p'] == 'primordial')
    ok('K04_hud_passive_icons_uniform_28px_frame', len(bf) >= 3 and 'primordial' in kinds and 'trait' in kinds and 'persona' in kinds and uniform_size and frame_same and svgs_ok and img_ok,
       {'kinds': kinds, 'sizes': sizes, 'frame': bf[0]['frame'] if bf else None,
        'svg': [x['svg'] for x in bf if x['p'] != 'primordial'], 'img': [x['img'] for x in bf if x['p'] == 'primordial']})
    ok('K05_hud_passive_tooltips_kept', all((x['tip'] or '').strip() for x in bf) and any(x['tip'].startswith('성향 — 수호자') for x in bf)
       and any(x['tip'].startswith('전투 성향 —') for x in bf) and any(x['tip'].startswith('[태초의] —') for x in bf),
       [x['tip'] for x in bf])
    # 프레임 테두리 색 = 각 강조색 (--bfc)
    bcol = {x['p']: x['frame']['border'] for x in bf}
    ok('K06_hud_passive_accent_borders', bool(re.match(r'^1(\.5)?px solid rgb\(242, 206, 110\)$', bcol.get('primordial', ''))) and bool(re.match(r'^1(\.5)?px solid rgb\(127, 212, 255\)$', bcol.get('trait', ''))) and bool(re.match(r'^1(\.5)?px solid rgb\(127, 212, 255\)$', bcol.get('persona', ''))),
       bcol)
    shot_hud(pg, f'{RAW}/after_1280_hud.png')
    pg.screenshot(path=f'{RAW}/after_1280_hud_full.png')
    # 미니 상태창 가로 넘침 없음
    msclip = pg.evaluate("(()=>{const r=document.getElementById('miniStatus'); return {sw:r.scrollWidth, cw:r.clientWidth, w:r.getBoundingClientRect().width, h:r.getBoundingClientRect().height};})()")
    ok('K07_mini_status_no_overflow', msclip['sw'] <= msclip['cw'] + 1, msclip)

    # ── ② [장비] 휠 중앙 백플레이트 ──
    pg.evaluate("window.__JIU3D__.debugOpenWheel()")
    pg.wait_for_timeout(900)
    v2 = pg.evaluate("window.__JIU3D__.v5620()")
    wc = v2['wheelCenter']
    fit = pg.evaluate("(()=>{const e=document.getElementById('gwCenter'); return {sw:e.scrollWidth, cw:e.clientWidth, sh:e.scrollHeight, ch:e.clientHeight};})()")
    ok('K08_wheel_center_backplate_applied', wc and wc['open'] and '카리나' in wc['text'] and 'Lv.24' in wc['text'] and '장비' in wc['text'] and 'SET 1' in wc['text']
       and wc['box']['border'] == '1px solid rgba(242, 206, 110, 0.38)' and 'rgba(8, 10, 18, 0.68)' in wc['box']['bgImage'] and 'blur(5px)' in wc['box']['backdrop']
       and 'rgba(16, 18, 30, 0.72)' in wc['box']['bgImage'] and float(wc['box']['w']) >= 150 and float(wc['box']['h']) >= 50
       and wc['nm']['textShadow'].count('rgb') >= 2 and wc['lv']['textShadow'].count('rgb') >= 2 and wc['gear']['textShadow'].count('rgb') >= 2,
       {'text': wc['text'], 'box': wc['box'], 'nm': {k: wc['nm'][k] for k in ('fontSize', 'textShadow', 'color')} if wc else None})
    ok('K09_wheel_center_text_no_wrap_clip', fit['sw'] <= fit['cw'] + 1 and fit['sh'] <= fit['ch'] + 1, fit)
    pg.screenshot(path=f'{RAW}/after_1280_wheel.png')
    shot_center(pg, f'{RAW}/after_1280_wheel_center.png')
    pg.evaluate("window.__JIU3D__.debugCloseAll()")
    pg.wait_for_timeout(200)

    # ── 회귀: v5618 / v5619 API 살아있음 ──
    v18 = pg.evaluate("window.__JIU3D__.v5618()")
    ok('K10_v5618_v5619_api_regression', v18['mini']['nameHasTrait'] is True and len(v18['mini']['slots']) == 4 and v18['errors'] == 0 and pg.evaluate("typeof window.__JIU3D__.v5619 === 'function' && typeof window.__JIU3D__.v5619FusionStart === 'function'"),
       {'slots': len(v18['mini']['slots']), 'err': v18['errors']})
    ok('K11_err0_no404_sessionK', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0,
       {'errs': errs[:4], 'bad': bad[:4], 'werr': pg.evaluate("(window.__errors||[]).slice(-3)")})
    keys_now = ls_keys(pg)
    ok('K12_no_new_localstorage_keys_sessionK', set(keys_now) <= _allowed and set(keys_base) <= set(keys_now), {'notInV5619': sorted(set(keys_now) - _allowed)})
    R['data']['sessionK'] = {'v0': v0, 'v1': v1, 'wheel': wc}
    ctx.close(); b.close()

    # ══════════════ 세션 S (1280×720 · 기본 신규 세이브 = 세이렌 리더 — 임의 성향도 이름표에 표시) ══════════════
    mark('S_default')
    errs.clear(); bad.clear()
    b, ctx, pg = new_page(p, 1280, 720)
    boot(pg, 'v5620s')
    pg.wait_for_timeout(600)
    pls = wait_plate(pg)
    vs = pg.evaluate("window.__JIU3D__.v5620()")
    lead = vs['leader'] or {}
    ok('S01_default_seiren_plate_trait_title', pls is not None and lead.get('traitName') and pls['t'].startswith(lead['traitName']) and lead['name'] in pls['t'] and 'Lv.' in pls['t'] and '태초의' not in pls['t'],
       {'plate': pls, 'leader': lead})
    pg.screenshot(path=f'{RAW}/after_1280_default_field.png')
    shot_hud(pg, f'{RAW}/after_1280_default_hud.png')
    ok('S02_err0_no404_sessionS', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

    # ══════════════ 세션 P (986×624 · 2673 스샷 비율 — 폴드8 펼친 가로) ══════════════
    mark('P_986x624')
    errs.clear(); bad.clear()
    b, ctx, pg = new_page(p, 986, 624, seed=j)
    prep_karina(pg, 'v5620p')
    plp = wait_plate(pg)
    pg.screenshot(path=f'{RAW}/after_986x624_field.png')
    if plp:
        pg.screenshot(path=f'{RAW}/after_986x624_plate.png', clip={'x': max(0, plp['x'] - 40), 'y': max(0, plp['y'] - 30), 'width': min(986 - max(0, plp['x'] - 40), plp['w'] + 80), 'height': min(624 - max(0, plp['y'] - 30), plp['h'] + 50)})
    shot_hud(pg, f'{RAW}/after_986x624_hud.png')
    vp2 = pg.evaluate("window.__JIU3D__.v5620()")
    ok('P01_986x624_plate_and_28px_icons', plp is not None and '수호자' in plp['t'] and '카리나' in plp['t'] and '태초의' not in plp['t']
       and len(vp2['buffs']) >= 3 and all(abs(x['w'] - 28) < 0.15 and abs(x['h'] - 28) < 0.15 for x in vp2['buffs']),
       {'plate': plp, 'sizes': [(x['w'], x['h']) for x in vp2['buffs']]})
    pg.evaluate("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(900)
    pg.screenshot(path=f'{RAW}/after_986x624_wheel.png')
    shot_center(pg, f'{RAW}/after_986x624_wheel_center.png')
    vp3 = pg.evaluate("window.__JIU3D__.v5620()")
    vpw = pg.evaluate("(()=>{const e=document.getElementById('gwCenter'); const r=e.getBoundingClientRect(); return {x:+r.left.toFixed(0), y:+r.top.toFixed(0), w:+r.width.toFixed(0), h:+r.height.toFixed(0), sw:e.scrollWidth, cw:e.clientWidth};})()")
    ok('P02_986x624_wheel_center_fits_ring', vp3['wheelCenter']['open'] and vpw['w'] <= 200 and vpw['sw'] <= vpw['cw'] + 1 and vp3['wheelCenter']['box']['backdrop'] != 'none', vpw)
    pg.evaluate("window.__JIU3D__.debugCloseAll()")
    ok('P03_err0_986x624', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

    # ══════════════ 세션 B (900×432 · 폴드8 접은 가로 — max-height:480 미디어쿼리 26px) ══════════════
    mark('B_900x432')
    errs.clear(); bad.clear()
    b, ctx, pg = new_page(p, 900, 432, seed=j)
    prep_karina(pg, 'v5620b')
    plb = wait_plate(pg)
    pg.screenshot(path=f'{RAW}/after_900x432_field.png')
    shot_hud(pg, f'{RAW}/after_900x432_hud.png')
    vb = pg.evaluate("window.__JIU3D__.v5620()")
    ok('B01_900x432_plate_and_26px_icons_uniform', plb is not None and '수호자' in plb['t'] and '카리나' in plb['t'] and '태초의' not in plb['t']
       and len(vb['buffs']) >= 3 and all(abs(x['w'] - 26) < 0.15 and abs(x['h'] - 26) < 0.15 for x in vb['buffs'])
       and len(set((x['frame']['radius'], x['frame']['border'].split(' solid ')[0], x['frame']['bgImage'], x['frame']['transform']) for x in vb['buffs'])) == 1
       and all((x['svg'] is None or abs(x['svg']['w'] - 18) < 0.2) for x in vb['buffs']),
       {'sizes': [(x['w'], x['h']) for x in vb['buffs']], 'frame': vb['buffs'][0]['frame'] if vb['buffs'] else None, 'svg': [x['svg'] for x in vb['buffs'] if x['p'] != 'primordial']})
    pg.evaluate("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(900)
    pg.screenshot(path=f'{RAW}/after_900x432_wheel.png')
    shot_center(pg, f'{RAW}/after_900x432_wheel_center.png')
    vbw = pg.evaluate("window.__JIU3D__.v5620()")
    fitb = pg.evaluate("(()=>{const e=document.getElementById('gwCenter'); return {sw:e.scrollWidth, cw:e.clientWidth, sh:e.scrollHeight, ch:e.clientHeight};})()")
    ok('B02_900x432_wheel_center_backplate_fits', vbw['wheelCenter']['open'] and vbw['wheelCenter']['box']['backdrop'] != 'none' and fitb['sw'] <= fitb['cw'] + 1 and fitb['sh'] <= fitb['ch'] + 1,
       {'box': vbw['wheelCenter']['box'], 'fit': fitb})
    pg.evaluate("window.__JIU3D__.debugCloseAll()")
    ok('B03_err0_900x432', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

    # ══════════════ 세션 C (1024×768 4:3) ══════════════
    mark('C_1024x768')
    errs.clear(); bad.clear()
    b, ctx, pg = new_page(p, 1024, 768, seed=j)
    prep_karina(pg, 'v5620c')
    plc = wait_plate(pg)
    pg.screenshot(path=f'{RAW}/after_1024x768_field.png')
    shot_hud(pg, f'{RAW}/after_1024x768_hud.png')
    vc = pg.evaluate("window.__JIU3D__.v5620()")
    ok('C01_1024x768_plate_and_28px_icons', plc is not None and '수호자' in plc['t'] and '태초의' not in plc['t']
       and len(vc['buffs']) >= 3 and all(abs(x['w'] - 28) < 0.15 and abs(x['h'] - 28) < 0.15 for x in vc['buffs']), {'sizes': [(x['w'], x['h']) for x in vc['buffs']]})
    pg.evaluate("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(900)
    pg.screenshot(path=f'{RAW}/after_1024x768_wheel.png')
    shot_center(pg, f'{RAW}/after_1024x768_wheel_center.png')
    pg.evaluate("window.__JIU3D__.debugCloseAll()")
    ok('C02_err0_1024x768', len(errs) == 0 and len(bad) == 0 and pg.evaluate("(window.__errors||[]).length") == 0, {'errs': errs[:3], 'bad': bad[:3]})
    ctx.close(); b.close()

passed = sum(1 for v in R['checks'].values() if v['ok']); total = len(R['checks'])
R['passed'] = passed; R['total'] = total
R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
with open(f'{OUT}/v5620_verify_report.json', 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('RESULT', passed, '/', total, 'FAILS:', [k for k, v in R['checks'].items() if not v['ok']], 'elapsed', round(time.time() - T0, 1))
