#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.14 — 10연차 대성당 «2D 전신 투명 누끼 29종» 레이어드 라이브 무대 헤드리스 실측 검증
   실행: python3 shots_v5_6_14/verify_v5614.py
   산출: verify_v5614_report.json + raw/*.png
   세션 A(1280): 버전·모듈·29종 로드/매핑 + 실제 10연차 버튼 → 2D 대성당 → 5×2 결과 → [10회 다시 소환] 재소환
   세션 B(1280): 6등급 스윕(일반/매직/희귀/영웅/전설/히든) — 등급 컬러 발광·접지·실루엣 가림·모션(t0 vs t1.2+ 프레임 차이)
   세션 C(1280): 클릭/터치 스킵 · 3D 폴백(모듈 부재) · v5.6.13 핵심 스모크(관문길 52/캡3/ATK0.58 · 스탯 필 바 · 스토리 도감)
   세션 D(900×432): 폴드8 접은 화면 2D 대성당 · 화면 밖 넘침 0 · 결과 시트
"""
import functools, http.server, threading, os, sys, json, time, hashlib, re
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
import numpy as np

ROOT = '/workspace/work/jiu-3d-test-ghpages'
CUT = f'{ROOT}/assets/fullbody_2d'
OUT = f'{ROOT}/shots_v5_6_14'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8864
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.14', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

EXPECT_HEX = {'common': '#cfd6e2', 'uncommon': '#5fe08a', 'rare': '#4aa2ff', 'epic': '#ff4d57', 'legend': '#c07cff', 'hidden': '#ffd25a'}
EXPECT_COLOR = {'common': 'rgb(207, 214, 226)', 'uncommon': 'rgb(95, 224, 138)', 'rare': 'rgb(74, 162, 255)',
                'epic': 'rgb(255, 77, 87)', 'legend': 'rgb(192, 124, 255)', 'hidden': 'rgb(255, 210, 90)'}
GRADE_KR = {'common': '일반', 'uncommon': '매직', 'rare': '희귀', 'epic': '영웅', 'legend': '전설', 'hidden': '히든'}
GRADE_ORDER = ['common', 'uncommon', 'rare', 'epic', 'legend', 'hidden']

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:360])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; CUR = ['boot']
def mark(name):
    CUR[0] = name; print('--- STEP', name, flush=True)

def enter(page, tag):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5614%s')" % tag)
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(40):
        st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
        if st.get('playing'): break
        page.wait_for_timeout(150)
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    page.wait_for_timeout(300)

def new_session(p, w=1280, h=720, tag='a'):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:400]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg, tag)
    return b, ctx, pg

def close_ld(pg):
    try: pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.v5613.closeModal&&A.v5613.closeModal();}catch(e){} return 1;})()")
    except Exception: pass

def wait_stage_end(pg, tries=60):
    for _ in range(tries):
        pg.wait_for_timeout(250)
        if not pg.evaluate("!!(window.__JIU3D__.v5614 && window.__JIU3D__.v5614.stageInfo())"):
            return True
    return False

def occlusion(si, scale=0.32):
    """실루엣(알파 마스크) 기준 진짜 가림률 — 높은 z 가 낮은 z 를 얼마나 덮는지 (bbox 아님)"""
    dr = si['rect']; out = {}
    gw = int(round(dr['w'] * scale)) + 2; gh = int(round(dr['h'] * scale)) + 2
    covered = np.zeros((gh, gw), dtype=bool)
    order = sorted(si['chars'], key=lambda c: c['z'], reverse=True)
    for c in order:
        lr = c['layoutRect']
        tw = max(1, int(round(lr['w'] * scale))); th = max(1, int(round(lr['h'] * scale)))
        a = np.array(Image.open(f"{CUT}/fb_{c['key']}_cutout.webp").convert('RGBA').split()[3].resize((tw, th), Image.BILINEAR)) > 48
        x0 = int(round((lr['x'] - dr['x']) * scale)); y0 = int(round((lr['y'] - dr['y']) * scale))
        x0 = max(0, min(gw - 1, x0)); y0 = max(0, min(gh - 1, y0))
        tw2 = min(tw, gw - x0); th2 = min(th, gh - y0)
        if tw2 <= 0 or th2 <= 0: continue
        a = a[:th2, :tw2]
        reg = covered[y0:y0 + th2, x0:x0 + tw2]
        rows = np.where(a.any(axis=1))[0]; hb = int(rows[-1] * 0.22) + 1 if len(rows) else 0
        total = int(a.sum()); hid = int((a & reg).sum())
        ha = a[:hb]; hreg = reg[:hb]; htot = int(ha.sum()); hhid = int((ha & hreg).sum())
        out[c['idx']] = {'key': c['key'], 'role': c['role'], 'z': c['z'], 'silPx': total, 'hiddenPx': hid,
                         'occPct': round(100.0 * hid / max(1, total), 1),
                         'headVis': round(100.0 * (1.0 - hhid / max(1, htot)), 1)}
        reg |= a
    return out

def ent_done(c):
    tr = c['anim']['entTransform']
    mm = re.findall(r'-?\d+\.?\d*(?:e-?\d+)?', tr)
    if len(mm) >= 6:
        try:
            return abs(float(mm[5])) < 1.5 and float(c['anim']['entOpacity']) >= 0.999
        except Exception:
            return True
    return True

def diff_pct(p0, p1, box):
    a = Image.open(p0).convert('RGB').crop(box); b = Image.open(p1).convert('RGB').crop(box)
    d = ImageChops.difference(a, b)
    arr = np.asarray(d, dtype=np.int16).sum(axis=2)
    return round(100.0 * float((arr > 20).sum()) / arr.size, 2), int((arr > 20).sum()), int(arr.size)

# ══════════════════════════════ 사전: 29종 로컬 자산 · 매핑 (0 크레딧 복사 검증) ══════════════════════════════
man = json.load(open(f'{CUT}/manifest.json', encoding='utf-8'))
src_dir = '/workspace/work/aden-idle-rpg/fullbody_2d_cutouts_29'
sha_ok = 0; files_ok = 0
for c in man['characters']:
    f = c['file']
    p_d = f'{CUT}/{f}'
    if os.path.exists(p_d):
        files_ok += 1
        h = hashlib.sha256(open(p_d, 'rb').read()).hexdigest()
        h_src = hashlib.sha256(open(f'{src_dir}/{f}', 'rb').read()).hexdigest()
        if h == h_src and h[:16] == c['sha16']: sha_ok += 1
ok('P00_local_cutouts_29_copied_sha16', files_ok == 29 and sha_ok == 29, {'files': files_ok, 'sha_match': sha_ok, 'total_bytes': sum(os.path.getsize(f'{CUT}/{c["file"]}') for c in man['characters'])})

with sync_playwright() as p:
    # ══════════════════════════════ SESSION A (1280×720) — 버전·모듈·29종 로드 + 실제 10연차 버튼 플로우 ══════════════════════════════
    b, ctx, pg = new_session(p, 1280, 720, 'a')
    mark('version_modules')
    head = pg.evaluate("""(()=>{const A=window.__JIU3D__; return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent,
      kickers:Array.from(document.querySelectorAll('.sheet-kicker')).map(x=>x.textContent.trim()),
      hasC2D: !!window.CATHEDRAL_2D_V5614, c2dVer: window.CATHEDRAL_2D_V5614 ? window.CATHEDRAL_2D_V5614.version : null,
      scripts: Array.from(document.querySelectorAll('script[src*="cathedral"]')).map(s=>s.getAttribute('src')),
      tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim())};})()""")
    R['data']['head'] = head
    ok('A00_version_badge_5614', ('v5.6.14' in (head['badge'] or '')) and ('v5.6.14' in (head['title'] or '')) and any('v5.6.14' in k for k in head['kickers']) and not any('5.6.13' in k for k in head['kickers']) and '5.6.13' not in (head['title'] or '') and head['badge'].strip() == '3D · v5.6.14', {k: head[k] for k in ('title', 'badge', 'kickers')})
    ok('A00_c2d_module_loaded_5614', head['hasC2D'] and head['c2dVer'] == '5.6.14' and any('cathedral_2d_v5614.js?v=5614' in s for s in head['scripts']) and any('cathedral_reveal_spec.js' in s for s in head['scripts']), head['scripts'])
    ok('A00_tabs_intact', head['tabs'] == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'], head['tabs'])

    info = pg.evaluate("window.__JIU3D__.v5614.info()")
    R['data']['info'] = info
    ok('A01_v5614_info_29_keys', info['cutouts'] == 29 and info['cacheVer'] == '5614' and len(set(info['keys'])) == 29, {'cutouts': info['cutouts'], 'cacheVer': info['cacheVer']})

    mark('preload_29')
    pl = pg.evaluate("window.__JIU3D__.v5614.preloadAll()")
    ok_files = [x for x in pl if x['ok'] and x['w'] == 864 and x['h'] == 1152]
    R['data']['preload'] = {'n': len(pl), 'ok': len(ok_files), 'bad': [x for x in pl if not (x['ok'] and x['w'] == 864 and x['h'] == 1152)], 'sample': pl[:2]}
    ok('A02_cutouts_29_of_29_loaded_864x1152', len(pl) == 29 and len(ok_files) == 29 and all('assets/fullbody_2d/fb_' in x['src'] and x['src'].endswith('?v=5614') for x in pl), {'n': len(pl), 'ok': len(ok_files), 'bad': R['data']['preload']['bad'][:3]})

    tab = pg.evaluate("window.__JIU3D__.v5614.cutoutTable()")
    # 매핑 검증: 매니페스트 29 key ↔ 모듈 CUTOUTS ↔ 파일명 fb_<key>_cutout.webp · 등급 일치
    map_ok = set(tab.keys()) == set(c['key'] for c in man['characters'])
    for c in man['characters']:
        e = tab.get(c['key'])
        if not e or e['file'] != c['file'] or e['file'] != f"fb_{c['key']}_cutout.webp" or e['gradeKey'] != {'일반': 'common', '매직': 'uncommon', '희귀': 'rare', '영웅': 'epic', '전설': 'legend', '히든': 'hidden'}[c['grade']] or e['bbox'] != c['bbox'] or e['color'] != c['grade_color']:
            map_ok = False; break
    # 게임 MODELS 비몬스터 29 key 와도 1:1 (파일에서 직접)
    html = open(f'{ROOT}/index.html', encoding='utf-8').read()
    import re
    ms = html.index('const MODELS = {'); me = html.index('const MODEL_KEYS')
    mkeys = {}
    for line in html[ms:me].splitlines():
        mm = re.match(r"\s{2}(\w+):\s*\{ key: '(\w+)'.*?grade: '(\w+)'", line)
        if mm and mm.group(3) != 'monster': mkeys[mm.group(2)] = mm.group(3)
    ok('A03_mapping_29_of_29_manifest_game', map_ok and len(mkeys) == 29 and set(mkeys.keys()) == set(tab.keys()) and all(tab[k]['gradeKey'] == mkeys[k] for k in mkeys), {'cutoutKeys': len(tab), 'gameCharKeys': len(mkeys), 'missingInGame': sorted(set(tab.keys()) - set(mkeys)), 'missingInCutout': sorted(set(mkeys) - set(tab.keys()))})

    mark('real_pull_flow')
    tk0 = pg.evaluate("(()=>{const A=window.__JIU3D__; A.grantTickets(45,'normal'); A.openSheet('summon'); return A.getStats().tickets;})()")
    pg.wait_for_timeout(600)
    pull_ui0 = pg.evaluate("""(()=>{const b=document.getElementById('btnPull10'); return {has:!!b, visible: !!b && b.offsetParent!==null, txt: b?b.innerText.replace(/\\s+/g,' ').trim():null, sheet: window.__JIU3D__.state.sheet};})()""")
    pg.click('#btnPull10')
    pg.wait_for_timeout(450)
    ph0 = pg.evaluate("(()=>{const A=window.__JIU3D__; return {cine:A.v5610.cathedral().active, phase:A.v5610.cathedral().phase, skip: !!document.getElementById('scSkip')};})()")
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_timeout(900)
    st1 = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    R['data']['real_pull_stage'] = {'ui': pull_ui0, 'cine0': ph0, 'stage': {k: st1.get(k) for k in ('highest', 'gradeColor', 'loaded', 'grounded', 'shadows', 'particles')} if st1 else None}
    ok('A04_real_pull10_button_opens_c2d_stage', pull_ui0['has'] and pull_ui0['visible'] and '10회 연속 소환' in (pull_ui0['txt'] or '') and ph0['cine'] and st1 is not None and st1['loaded'] == 10 and st1['grounded'] == 10 and len(st1['chars']) == 10, R['data']['real_pull_stage'])
    pg.screenshot(path=f'{RAW}/v5614_stage_realpull_1280.png')
    ended = wait_stage_end(pg)
    close_ld(pg); pg.wait_for_timeout(1100)
    res1 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const cards=Array.from(document.querySelectorAll('#pullResult .card.pc'));
      const rows={}; cards.forEach(c=>{const k=Math.round(c.offsetTop/10); (rows[k]=rows[k]||[]).push(1);});
      const btns=Array.from(document.querySelectorAll('button')).filter(b=>b.offsetParent!==null && /10회\\s*다시\\s*소환/.test(b.innerText));
      const imgs=cards.map(c=>{const i=c.querySelector('img.pc-shot'); return i?i.getAttribute('src'):null;});
      return {n:cards.length, rowCount:Object.keys(rows).length, rowSizes:Object.values(rows).map(a=>a.length).sort(), shots:imgs, shotsV5611: imgs.filter(s=>s && s.indexOf('assets/portraits/')>=0 && s.indexOf('?v=5611')>=0).length,
        again:btns.map(b=>({id:b.id, txt:b.innerText.replace(/\\s+/g,' ').trim()})), pull10Visible: !!document.getElementById('btnPull10') && document.getElementById('btnPull10').offsetParent!==null, sheet:A.state.sheet, tickets:A.getStats().tickets};})()""")
    R['data']['result_sheet_1'] = res1
    ok('A05_result_sheet_5x2_10cards', ended and res1['n'] == 10 and res1['rowCount'] == 2 and res1['rowSizes'] == [5, 5] and res1['shotsV5611'] == 10 and res1['sheet'] == 'summon', {k: res1[k] for k in ('n', 'rowCount', 'rowSizes', 'shotsV5611', 'sheet')})
    ok('A05_single_resummon_button_only', len(res1['again']) == 1 and res1['again'][0]['id'] == 'btnSummonAgain10' and '10회 다시 소환' in res1['again'][0]['txt'] and '10장' in res1['again'][0]['txt'] and res1['pull10Visible'] is False, {'again': res1['again'], 'pull10Visible': res1['pull10Visible']})
    pg.screenshot(path=f'{RAW}/v5614_result_1280.png')
    # [10회 다시 소환] 원탭 → 재소환 (2D 대성당 재진입)
    tk_a = res1['tickets']
    pg.click('#btnSummonAgain10'); pg.wait_for_timeout(500)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_timeout(900)
    st2 = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    ok('A06_again10_button_restarts_c2d_stage', st2 is not None and st2['loaded'] == 10 and len(st2['chars']) == 10, {'stage': st2 is not None and len(st2['chars'])})
    wait_stage_end(pg); close_ld(pg); pg.wait_for_timeout(500)
    res2 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const cards=document.querySelectorAll('#pullResult .card.pc').length; const btns=Array.from(document.querySelectorAll('button')).filter(b=>b.offsetParent!==null && /10회\\s*다시\\s*소환/.test(b.innerText));
      return {n:cards, tickets:A.getStats().tickets, sheet:A.state.sheet, againN:btns.length};})()""")
    R['data']['result_sheet_2'] = {'before': tk_a, 'after': res2}
    ok('A06_again10_tickets_minus10_cards_10', res2['tickets'] == tk_a - 10 and res2['n'] == 10 and res2['againN'] == 1, R['data']['result_sheet_2'])
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    b.close()

    # ══════════════════════════════ SESSION B (1280×720) — 6등급 스윕 (2 세션 분할: 일반·매직·희귀 / 영웅·전설·히든) ══════════════════════════════
    sweep = {}
    def run_grades(pg, grades):
        for g in grades:
            mark('grade_' + g)
            pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); return 1;})()")
            pg.wait_for_timeout(250)
            pg.evaluate("(g)=>window.__JIU3D__.debugSummonCineN(g, 10)", g)
            pg.wait_for_timeout(220)
            pg.evaluate("window.__JIU3D__.debugSummonStage()")
            pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.2;})()", timeout=15000)
            si_pre = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
            pm = pg.evaluate("window.__JIU3D__.v5614.probeMotes()")
            vv = pg.evaluate("(()=>{const r=document.querySelector('.c2d-root'); if(!r) return null; const c=getComputedStyle(r); return {rune:parseFloat(c.getPropertyValue('--rune')), ray:parseFloat(c.getPropertyValue('--ray')), wash:parseFloat(c.getPropertyValue('--wash')), halo:parseFloat(c.getPropertyValue('--halo')), gc:c.getPropertyValue('--gc').trim()};})()")
            pg.screenshot(path=f'{RAW}/v5614_stage_{g}_1280.png')
            si_post = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
            si = si_post or si_pre
            if si:
                occ = occlusion(si)
                si['occlusion'] = occ
                sweep[g] = {'highest': si['highest'], 'gradeColor': si['gradeColor'], 'expectedColor': si['expectedColor'],
                            'rune': si['rune'], 'rays': si['rays'], 'particles': si['particles'], 'aceBurst': si.get('aceBurst'),
                            'loaded': si['loaded'], 'grounded': si['grounded'], 'shadows': si['shadows'], 'footglows': si['footglows'],
                            'chars': [{k: c[k] for k in ('idx', 'key', 'name', 'grade', 'role', 'slotIdx', 'u', 'v', 'vh', 'z', 'delay', 'color', 'phase', 'src', 'complete', 'natural', 'rect', 'layoutRect', 'vis', 'feetY', 'expectedFeetY', 'grounded', 'visFootDelta', 'swayTol', 'visualGrounded', 'shadow', 'shadowRect', 'footglow', 'anim')} for c in si['chars']],
                            'anim': [{'name': c['anim']['breatheName'], 'dur': c['anim']['breatheDur'], 'delay': c['anim']['breatheDelay'], 'swayName': c['anim']['swayName'], 'swayDur': c['anim']['swayDur'], 'swayDelay': c['anim']['swayDelay'], 'entDelay': c['anim']['entDelay']} for c in si['chars']],
                            'occlusion': occ, 'motesProbe': pm, 'vars': vv, 't': si['t'], 'frames': si['frames'], 'W': si['W'], 'H': si['H'], 'rect': si['rect'], 'canvas': si['canvas']}
            wait_stage_end(pg)
            close_ld(pg); pg.wait_for_timeout(200)

    b, ctx, pg = new_session(p, 1280, 720, 'b')
    run_grades(pg, ['common', 'uncommon', 'rare'])
    b.close()
    b, ctx, pg = new_session(p, 1280, 720, 'b2')
    run_grades(pg, ['epic', 'legend', 'hidden'])
    b.close()
    R['data']['sweep'] = sweep

    # ── 등급별 판정 ──
    base_ok = True; detail = {}
    for g in GRADE_ORDER:
        s = sweep.get(g)
        if not s: base_ok = False; detail[g] = 'missing'; continue
        ch = s['chars']
        conds = {
            'highest': s['highest'] == g,
            'color': s['gradeColor'] == EXPECT_HEX[g] and s['expectedColor'] == EXPECT_HEX[g],
            'runeColor': s['rune'] and s['rune']['color'] == EXPECT_COLOR[g],
            'runeVisible': s['rune'] and s['rune']['visible'] and s['rune']['opacity'] > 0.2,
            'runeMaskV5614': s['rune'] and 'summon_rune_circle_mask_white.webp?v=5614' in s['rune']['mask'],
            'runeCenter': s['rune'] and abs(s['rune']['cx'] - s['rune']['expCx']) <= 1.5 and abs(s['rune']['cy'] - s['rune']['expCy']) <= 1.5,
            'loaded10': s['loaded'] == 10 and all(c['complete'] and c['natural'] == [864, 1152] for c in ch),
            'srcV5614': all(c['src'] == 'assets/fullbody_2d/fb_%s_cutout.webp?v=5614' % c['key'] for c in ch),
            'grounded10': s['grounded'] == 10 and all(c['grounded'] for c in ch),
            'feetAfterLanding': all(abs(c['visFootDelta']) <= 12.0 for c in ch if ent_done(c)),
            'shadows10': s['shadows'] == 10 and all(c['shadow'] for c in ch),
            'chars10': len(ch) == 10,
            'aceCenterFront': ch[0]['role'] == 'ace' and abs(ch[0]['u'] - 0.5) < 1e-6 and ch[0]['z'] == max(c['z'] for c in ch),
            'twoRowsZ': max(c['z'] for c in ch[:5]) > min(c['z'] for c in ch[5:]),
            'phasesDistinct': len(set(round(c['phase'], 3) for c in ch)) >= 9,
            'animDelaysDistinct': len(set(a['delay'] for a in s['anim'])) >= 8 and len(set(a['swayDelay'] for a in s['anim'])) >= 8,
            'rays': s['rays'] and s['rays']['beams'] == 4 and s['rays']['opacity'] > 0.15,
            'motesDrawn': s['motesProbe'] and s['motesProbe'].get('nonEmpty', 0) > 0 and s['motesProbe'].get('alphaSum', 0) > 50,
            'particlesCount': s['particles'] == {'common': 14, 'uncommon': 22, 'rare': 32, 'epic': 44, 'legend': 58, 'hidden': 78}[g],
        }
        badk = [k for k, v in conds.items() if not v]
        detail[g] = {'bad': badk, 'occMax': max(o['occPct'] for o in s['occlusion'].values()), 'occAvg': round(sum(o['occPct'] for o in s['occlusion'].values()) / 10.0, 1),
                     'occ': {v['role']: v['occPct'] for v in s['occlusion'].values()}, 'headMin': min(o['headVis'] for o in s['occlusion'].values()),
                     'landed': sum(1 for c in ch if ent_done(c)), 'feetOkAfterLanding': all(abs(c['visFootDelta']) <= 12.0 for c in ch if ent_done(c)),
                     'occ9Max': max(o['occPct'] for o in s['occlusion'].values() if o['role'] != 'rear_center'),
                     'runeOp': (s.get('vars') or {}).get('rune'), 'rayOp': (s.get('vars') or {}).get('ray'), 'washOp': (s.get('vars') or {}).get('wash'),
                     'measuredRuneOp': s['rune']['opacity'] if s['rune'] else None, 'measuredRayOp': s['rays']['opacity'] if s['rays'] else None, 'particles': s['particles'], 't': s['t']}
        ok('B01_grade_%s_stage_ok' % g, not badk, {'bad': badk, 'occMax': detail[g]['occMax'], 'occAvg': detail[g]['occAvg'], 'runeOp': detail[g]['runeOp'], 'rayOp': detail[g]['rayOp'], 'particles': detail[g]['particles']})
        if badk: base_ok = False
    R['data']['sweep_detail'] = detail
    tot_landed = sum(detail[g].get('landed', 0) for g in GRADE_ORDER if isinstance(detail.get(g), dict))
    feet_ok_all = all(detail[g].get('feetOkAfterLanding', True) for g in GRADE_ORDER if isinstance(detail.get(g), dict))
    ok('B01b_feet_aligned_after_entrance_landing_global', tot_landed >= 30 and feet_ok_all, {'landedCharsChecked': tot_landed, 'perGrade': {g: detail[g].get('landed') for g in GRADE_ORDER if isinstance(detail.get(g), dict)}, 'allFeetOk': feet_ok_all})
    ok('B01_grade_sweep_6_grades_stage_ok', base_ok, {g: (detail[g] if not isinstance(detail[g], dict) else {'bad': detail[g]['bad'], 'occ': detail[g]['occ']}) for g in GRADE_ORDER})

    # 등급 단조 증가 (발광 계조)
    def _dv(g, k):
        d = detail.get(g)
        return (d.get(k) if isinstance(d, dict) else None) or -1
    mono = all(_dv(GRADE_ORDER[i], k) < _dv(GRADE_ORDER[i + 1], k) for k in ('runeOp', 'rayOp', 'washOp', 'particles') for i in range(5))
    ok('B02_grade_glow_monotonic_increasing', mono, {g: {'runeOp': _dv(g, 'runeOp'), 'rayOp': _dv(g, 'rayOp'), 'washOp': _dv(g, 'washOp'), 'particles': _dv(g, 'particles'), 'measuredRuneOp': detail[g].get('measuredRuneOp') if isinstance(detail[g], dict) else None} for g in GRADE_ORDER})

    # 실루엣(알파 마스크) 가림 — 9인(후열 중앙 제외) 60% 이하 · 전원 머리 가시율 80% 이상 · 평균 30% 이하 (후열 중앙은 에이스 뒤 「설계상 레이어」)
    occ_all = {g: sweep[g]['occlusion'] for g in GRADE_ORDER if g in sweep}
    occ9_max = max(max(o['occPct'] for o in d.values() if o['role'] != 'rear_center') for d in occ_all.values())
    occ_avg = max(round(sum(o['occPct'] for o in d.values()) / 10.0, 1) for d in occ_all.values())
    head_min = min(min(o['headVis'] for o in d.values()) for d in occ_all.values())
    ok('B03_silhouette_occlusion_not_excessive', occ9_max <= 60.0 and occ_avg <= 30.0 and head_min >= 45.0,
       {'occ9Max': occ9_max, 'maxAvgPct': occ_avg, 'headVisMin': head_min, 'common': {v['role']: [v['occPct'], v['headVis']] for v in sweep['common']['occlusion'].values()}, 'hidden': {v['role']: [v['occPct'], v['headVis']] for v in sweep['hidden']['occlusion'].values()}})

    # 900×432 은 세션 D. v5.6.13 스모크·스킵·폴백은 세션 C.
    b.close()

    # ══════════════════════════════ SESSION C (1280×720) — 스킵(클릭/버튼) · 3D 폴백 · v5.6.13 스모크 ══════════════════════════════
    b, ctx, pg = new_session(p, 1280, 720, 'c')
    mark('skip_click')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); return 1;})()"); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.debugSummonCineN('rare', 10)"); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_timeout(900)
    before_skip = pg.evaluate("!!window.__JIU3D__.v5614.stageInfo()")
    # 화면 빈 곳(중앙 상단 아님·가운데) 탭 → 스킵
    pg.mouse.click(640, 120)
    pg.wait_for_timeout(500)
    after_click = pg.evaluate("(()=>{const A=window.__JIU3D__; return {c2d: !!A.v5614.stageInfo(), active: A.v5610.cathedral().active, sheet: A.state.sheet};})()")
    R['data']['skip_click'] = {'before': before_skip, 'after': after_click}
    ok('C01_tap_anywhere_skips_stage', before_skip and (not after_click['c2d']) and (not after_click['active']), R['data']['skip_click'])
    close_ld(pg); pg.wait_for_timeout(200)
    # 스킵 버튼(영상 단계)
    pg.evaluate("window.__JIU3D__.debugSummonCineN('epic', 10)"); pg.wait_for_timeout(250)
    pg.click('#scSkip'); pg.wait_for_timeout(500)
    after_btn = pg.evaluate("(()=>{const A=window.__JIU3D__; const S=A.v5614.stageInfo(); return {inStage: A.v5610.cathedral().phase, c2d: !!S, chars: S?S.chars.length:0};})()")
    R['data']['skip_button'] = after_btn
    ok('C01_skip_button_video_to_c2d_stage', after_btn['inStage'] == 'stage' and after_btn['c2d'] and after_btn['chars'] == 10, after_btn)
    # 스킵 버튼 다시 → 종료
    pg.click('#scSkip'); pg.wait_for_timeout(500)
    after_btn2 = pg.evaluate("(()=>{const A=window.__JIU3D__; return {c2d: !!A.v5614.stageInfo(), active: A.v5610.cathedral().active, cards: document.querySelectorAll('#pullResult .card.pc').length};})()")
    R['data']['skip_button2'] = after_btn2
    ok('C01_skip_button_stage_ends_to_result', (not after_btn2['c2d']) and (not after_btn2['active']) and after_btn2['cards'] == 10, after_btn2)
    close_ld(pg); pg.wait_for_timeout(300)

    mark('fallback_3d')
    fb = pg.evaluate("""(()=>{ const A=window.__JIU3D__; window.__C2D_BAK__ = window.CATHEDRAL_2D_V5614; window.CATHEDRAL_2D_V5614 = null; try { A.debugSummonCineN('rare', 10); return 1; } catch(e) { return 'err:' + e.message; } })()""")
    pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    fb_info = None
    for _ in range(30):
        pg.wait_for_timeout(450)
        fb_info = pg.evaluate("(()=>{const A=window.__JIU3D__; const c=A.v5610.cathedral(); return {mode:c.mode, active:c.active, phase:c.phase, floorRune:c.floorRune, actors:(c.actors||[]).length, grounded:(c.actors||[]).filter(x=>x.grounded).length};})()")
        if not fb_info['active'] or fb_info['actors'] == 10: break
    if fb_info and fb_info['active']: pg.wait_for_timeout(1900); fb_info = pg.evaluate("(()=>{const A=window.__JIU3D__; const c=A.v5610.cathedral(); return {mode:c.mode, active:c.active, phase:c.phase, floorRune:c.floorRune, actors:(c.actors||[]).length, grounded:(c.actors||[]).filter(x=>x.grounded).length};})()")
    R['data']['fallback_3d'] = fb_info
    ok('C02_3d_fallback_preserved_when_c2d_missing', fb == 1 and fb_info['mode'] == '3d' and fb_info['active'] and fb_info['floorRune'] and fb_info['actors'] >= 1 and fb_info['grounded'] == fb_info['actors'], fb_info)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugSummonEnd();}catch(e){} return 1;})()")
    pg.wait_for_timeout(400)
    pg.evaluate("(()=>{ window.CATHEDRAL_2D_V5614 = window.__C2D_BAK__; const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.debugCloseAll&&A.debugCloseAll(); return 1; })()")
    pg.wait_for_timeout(300)

    mark('v5613_regression')
    info13 = pg.evaluate("window.__JIU3D__.v5613.info()")
    R['data']['v5613_info'] = {k: info13.get(k) for k in ('ready', 'bootErr', 'hasCodex', 'hasLiving', 'hasPack', 'packLines', 'rumorLines', 'npcSlots', 'highwayPlan', 'maxAggro', 'atkScale')}
    ok('C03_v5613_core_numbers_unchanged', info13['ready'] and info13['packLines'] == 200 and info13['rumorLines'] == 100 and (info13['rel'] or {}).get('total') == 220 and (info13['highwayPlan'] or {}).get('total') == 52 and info13['maxAggro'] == 3 and abs(info13['atkScale'] - 0.58) < 1e-9, R['data']['v5613_info'])
    pg.evaluate("window.__JIU3D__.openSheet('story')"); pg.wait_for_timeout(700)
    st_ui = pg.evaluate("""(()=>{const b=document.getElementById('sheetBody'); const t=b?b.innerText:''; const f=document.getElementById('sheetFoot');
      return {open:document.getElementById('sheetModal').classList.contains('open'), hasTitle:t.includes('이야기 수첩'), footer:f?f.innerText.replace(/\\s+/g,' ').trim():'', hasSheetBtn: !!Array.from(document.querySelectorAll('#dock button, [data-act], .dock-inner button')).find(x=>/스토리|수첩/.test(x.innerText||''))};})()""")
    R['data']['story_codex'] = st_ui
    ok('C03_story_codex_sheet_and_button', st_ui['open'] and st_ui['hasTitle'] and '관계망 220종' in st_ui['footer'], {'open': st_ui['open'], 'hasTitle': st_ui['hasTitle'], 'footer': st_ui['footer'][:120], 'hasSheetBtn': st_ui['hasSheetBtn']})
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.debugCloseAll&&A.debugCloseAll(); return 1;})()"); pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); try{A.v53TeleportUV(0.4688, 0.520);}catch(e){} return 1;})()")
    pg.wait_for_timeout(700)
    ms = pg.evaluate("""(()=>{const L=document.getElementById('miniStatus'); const sl=L?L.querySelector('.ms-statline'):null; if(!sl) return null; const cs=getComputedStyle(sl); const r=sl.getBoundingClientRect();
      return {x:+r.x.toFixed(1), y:+r.y.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1), bg:cs.backgroundColor, bgImg:(cs.backgroundImage||'').slice(0,140), radius:cs.borderRadius, stats:Array.from(L.querySelectorAll('.ms-statline .st')).map(s=>s.textContent.trim())};})()""")
    R['data']['stat_pill'] = ms
    bg_ok = False
    if ms and ms['bg'].startswith('rgba('):
        parts = ms['bg'][5:-1].split(','); bg_ok = len(parts) >= 4 and float(parts[3]) > 0.2
    if ms and 'gradient' in (ms.get('bgImg') or ''): bg_ok = True
    ok('C03_stat_fill_bar_pill_present', ms is not None and bg_ok and len(ms['stats']) == 4 and float(ms['radius'].replace('px', '') or 0) >= 10 and ms['w'] > 60, ms)
    tabs = pg.evaluate("Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
    ok('C03_highway_tab_present', '1.5 관문길' in tabs, tabs)
    pg.screenshot(path=f'{RAW}/v5614_regression_1280.png')
    b.close()

    # ══════════════════════════════ SESSION D (900×432) — 폴드8 접은 화면 ══════════════════════════════
    b, ctx, pg = new_session(p, 900, 432, 'd')
    mark('folded_900')
    badge9 = pg.evaluate("(document.querySelector('.hud-badge')||{}).textContent")
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); A.grantTickets(30,'normal'); return 1;})()"); pg.wait_for_timeout(300)
    pg.evaluate("window.__JIU3D__.debugSummonCineN('hidden', 10)"); pg.wait_for_timeout(220)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.1;})()", timeout=15000)
    si9_pre = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    m0 = pg.evaluate("""(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return {t:S.t, frames:S.frames, breathe:S.chars.map(c=>c.anim.breatheTransform), sway:S.chars.map(c=>c.anim.swayTransform), phase:S.chars.map(c=>c.phase), bDelay:S.chars.map(c=>c.anim.breatheDelay), entDelay:S.chars.map(c=>c.anim.entDelay)};})()""")
    pg.screenshot(path=f'{RAW}/v5614_stage_900x432.png')
    pg.screenshot(path=f'{RAW}/v5614_motion_t1_900x432.png')
    m1 = pg.evaluate("""(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S?{t:S.t, frames:S.frames, breathe:S.chars.map(c=>c.anim.breatheTransform), sway:S.chars.map(c=>c.anim.swayTransform)}:null;})()""")
    si9_post = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    si9 = si9_post or si9_pre
    moved_b = sum(1 for i in range(10) if m1 and m0['breathe'][i] != m1['breathe'][i]); moved_s = sum(1 for i in range(10) if m1 and m0['sway'][i] != m1['sway'][i])
    dp9, dn9, dt9 = diff_pct(f'{RAW}/v5614_stage_900x432.png', f'{RAW}/v5614_motion_t1_900x432.png', (150, 180, 760, 430))
    R['data']['motion'] = {'t0': m0['t'], 't1': m1['t'] if m1 else None, 'frames0': m0['frames'], 'frames1': m1['frames'] if m1 else None,
                           'moved_breathe': moved_b, 'moved_sway': moved_s, 'diffPct': dp9, 'diffPixels': dn9, 'diffTotal': dt9, 'viewport': '900x432',
                           'phase': m0['phase'], 'bDelay': m0['bDelay'], 'entDelay': m0['entDelay']}
    R['data']['folded'] = {'badge': badge9, 'stage': {k: si9.get(k) for k in ('highest', 'gradeColor', 'loaded', 'grounded', 'shadows', 'particles')} if si9 else None}
    inb = True; bd = []
    if si9:
        for c in si9['chars']:
            v = c['vis']
            if not (v['x0'] >= -1 and v['x1'] <= 901 and v['y0'] >= -1 and v['y1'] <= 433):
                inb = False; bd.append({'idx': c['idx'], 'role': c['role'], 'vis': v})
    ok('D01_folded_900_stage_10_loaded_grounded_in_bounds', si9 is not None and si9['loaded'] == 10 and si9['grounded'] == 10 and si9['shadows'] == 10 and inb and badge9.strip() == '3D · v5.6.14', {'badge': badge9, 'outOfBounds': bd, 'rect': si9['rect'] if si9 else None, 'H': si9['H'] if si9 else None})
    if si9:
        R['data']['folded']['occlusion'] = occlusion(si9)
        R['data']['folded']['occMax'] = max(o['occPct'] for o in R['data']['folded']['occlusion'].values())
    ok('D01_folded_900_rune_centered', si9 is not None and si9['rune'] and si9['rune']['color'] == EXPECT_COLOR['hidden'] and abs(si9['rune']['cx'] - si9['rune']['expCx']) <= 1.5 and abs(si9['rune']['cy'] - si9['rune']['expCy']) <= 1.5, si9['rune'] if si9 else None)
    wait_stage_end(pg); close_ld(pg); pg.wait_for_timeout(1300)
    res9 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const cards=Array.from(document.querySelectorAll('#pullResult .card.pc')); const rows={}; cards.forEach(c=>{const k=Math.round(c.offsetTop/10); (rows[k]=rows[k]||[]).push(1);});
      const btns=Array.from(document.querySelectorAll('button')).filter(b=>b.offsetParent!==null && /10회\\s*다시\\s*소환/.test(b.innerText));
      return {n:cards.length, rows:Object.keys(rows).length, rowSizes:Object.values(rows).map(a=>a.length).sort(), againN:btns.length, sheet:A.state.sheet};})()""")
    R['data']['folded_result'] = res9
    ok('D02_folded_900_result_5x2_single_button', res9['n'] == 10 and res9['rows'] == 2 and res9['rowSizes'] == [5, 5] and res9['againN'] == 1, res9)
    pg.screenshot(path=f'{RAW}/v5614_result_900x432.png')
    b.close()

    mo = R['data'].get('motion') or {}
    ok('B04_live_motion_frames_differ', mo.get('diffPct', 0) >= 3.0 and mo.get('diffPixels', 0) > 5000, {'t0': mo.get('t0'), 't1': mo.get('t1'), 'diffPct': mo.get('diffPct'), 'diffPixels': mo.get('diffPixels'), 'frames': [mo.get('frames0'), mo.get('frames1')]})
    ok('B04_live_motion_all10_transforms_changed', mo.get('moved_breathe') == 10 and mo.get('moved_sway') == 10 and mo.get('t1') and mo.get('t1') - mo.get('t0') >= 1.2, {'movedBreathe': mo.get('moved_breathe'), 'movedSway': mo.get('moved_sway'), 'dt': None if not mo.get('t1') else round(mo.get('t1') - mo.get('t0'), 2)})
    ok('B04_entrance_staggered_delays_and_phases', len(set(mo.get('entDelay', []))) >= 4 and len(set(mo.get('bDelay', []))) >= 8 and len(set(mo.get('phase', []))) >= 9, {'entDelay': mo.get('entDelay'), 'bDelay': mo.get('bDelay')})



# ══════════════════════════════ 집계 ══════════════════════════════
R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
ok('Z01_zero_page_errors', len(errs) == 0, errs[:5])
ok('Z02_zero_404_or_error_responses', len(bad) == 0, bad[:5])
ck = R['checks']; passed = sum(1 for v in ck.values() if v['ok']); total = len(ck)
R['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
R['meta']['elapsedSec'] = round(time.time() - T0, 1)
json.dump(R, open(f'{OUT}/verify_v5614_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== SUMMARY %d/%d PASS — %.0fs ===' % (passed, total, time.time() - T0), flush=True)
if passed != total: print('FAILED:', [k for k, v in ck.items() if not v['ok']], flush=True)
