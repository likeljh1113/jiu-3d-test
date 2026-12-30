#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.15 — 고유 영웅 15인 「영웅 서사」 도감 · 동료 상세 직결 · 소환 컷인 대사 · 말풍선 말투 + [장비] 휠 [자동 장착] 헤드리스 실측 검증
   실행: python3 shots_v5_6_15/verify_v5615.py
   산출: verify_v5615_report.json + raw/*.png
   세션 A(1280): 데이터 이식 15/15 · 스토리 도감 [영웅 서사] 탭 · 15인 카드/등급색/2D 초상화 · 15/15 상세 카드(과거사·동기·성격·말투3줄·인연3건·컷인 대사) · 미리보기 정책 · 제4의 벽 0건
   세션 B(1280): [동료] 상세 직결(이명+한 줄 서사+[서사 보기]) · 보급 유닛 미노출 · 말풍선 pre_battle/casual · v5.6.13 스모크
   세션 C(1280): 히든 3인 공식 컷인 대사 문자 단위 일치(컷인+결과) · 10연차 컷인 · 보급 유닛 소환 미노출 · v5.6.14 2D 대성당 회귀
   세션 D(900×432): 폴드8 접은 화면 — 영웅 서사 목록/상세 · 동료 상세 · 소환 컷인 · [장비] 휠 [자동 장착] 동작/헤더 한 줄
   세션 E(1024×768): 4:3 펼친 화면 — [장비] 휠 헤더 한 줄([자동 장착]) · 동작
"""
import functools, http.server, threading, os, sys, json, time, re
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np

ROOT = '/workspace/work/jiu-3d-test-ghpages'
SRC_JSON = '/workspace/work/aden-idle-rpg/hero_stories_v1_15/hero_stories_15.json'
OUT = f'{ROOT}/shots_v5_6_15'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8867
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.15', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

SRC = json.load(open(SRC_JSON, encoding='utf-8'))
SRC_BY = {h['id']: h for h in SRC['heroes']}
IDS = [h['id'] for h in SRC['heroes']]
HIDDEN = ['seiren', 'karina', 'sword_saint_v4']
OFFICIAL_HIDDEN = {
    'seiren': '어둠조차 내 뒤를 따를 뿐.',
    'sword_saint_v4': '이 검이 꺾이기 전엔, 아무도 지나가지 못한다.',
    'karina': '부름에 응답하지. 끝까지 함께.',
}
GRADE_COLOR = {'hidden': '#ffd25a', 'legend': '#c07cff', 'epic': '#ff4d57'}
GRADE_RGB = {'hidden': 'rgb(255, 210, 90)', 'legend': 'rgb(192, 124, 255)', 'epic': 'rgb(255, 77, 87)'}
GRADE_KR = {'hidden': '히든', 'legend': '전설', 'epic': '영웅'}
REL_KR = {'common': '일반', 'uncommon': '매직', 'rare': '희귀', 'epic': '영웅', 'legend': '전설', 'hidden': '히든'}
BANNED = ['레벨', '경험치', '파밍', '드랍', '리젠', 'NPC', '스탯', '버프', '퀘스트', '사냥터', '가챠', '픽업']
META6 = ['게임', '유저', '레벨', '시스템', '퀘스트', '스탯']
EXT = ['플레이어', '스킬', '아이템', '등급', '보스', '리더']
SUPPLY_KEYS = ['normal01_m', 'normal02_f', 'lancer_common_m', 'assassin_common_f', 'magic03_m', 'magic04_f', 'magic05_m_mage',
               'magic06_f_mage', 'lancer_uncommon_f', 'assassin_uncommon_m', 'rare01_m_lord', 'rare02_f_lord', 'lancer_rare_m', 'assassin_rare_f']

def occlusion(si, scale=0.3):
    """실루엣(알파 마스크) 가림률 — 높은 z 가 낮은 z 를 얼마나 덮는지"""
    dr = si['rect']; out = {}
    gw = int(round(dr['w'] * scale)) + 2; gh = int(round(dr['h'] * scale)) + 2
    covered = np.zeros((gh, gw), dtype=bool)
    order = sorted(si['chars'], key=lambda c: c['z'], reverse=True)
    for c in order:
        lr = c['layoutRect']
        tw = max(1, int(round(lr['w'] * scale))); th = max(1, int(round(lr['h'] * scale)))
        a = np.array(Image.open(f"{ROOT}/assets/fullbody_2d/fb_{c['key']}_cutout.webp").convert('RGBA').split()[3].resize((tw, th), Image.BILINEAR)) > 48
        x0 = int(round((lr['x'] - dr['x']) * scale)); y0 = int(round((lr['y'] - dr['y']) * scale))
        x0 = max(0, min(gw - 1, x0)); y0 = max(0, min(gh - 1, y0))
        tw2 = min(tw, gw - x0); th2 = min(th, gh - y0)
        if tw2 <= 0 or th2 <= 0: continue
        a = a[:th2, :tw2]
        reg = covered[y0:y0 + th2, x0:x0 + tw2]
        rows = np.where(a.any(axis=1))[0]; hb = int(rows[-1] * 0.22) + 1 if len(rows) else 0
        total = int(a.sum()); hid = int((a & reg).sum())
        ha = a[:hb]; hreg = reg[:hb]; htot = int(ha.sum()); hhid = int((ha & hreg).sum())
        out[c['idx']] = {'key': c['key'], 'role': c['role'], 'tier': c.get('tier'), 'z': c['z'], 'vh': c['vh'],
                         'occPct': round(100.0 * hid / max(1, total), 1), 'headVis': round(100.0 * (1.0 - hhid / max(1, htot)), 1),
                         'cx': round((c['vis']['x0'] + c['vis']['x1']) / 2, 1), 'visW': round(c['vis']['w'], 1)}
        reg |= a
    return out

def formation_metrics(si, w, h):
    occ = occlusion(si)
    cs = si['chars']
    ace = cs[0]
    ace_cx = (ace['vis']['x0'] + ace['vis']['x1']) / 2
    center_back = [c['role'] for c in cs[1:] if c['z'] < ace['z'] and abs((c['vis']['x0'] + c['vis']['x1']) / 2 - ace_cx) < 0.075 * w]
    tiers = {'front': [], 'mid': [], 'back': []}
    for c, o in zip(cs, [occ[c['idx']] for c in cs]):
        tiers[c.get('tier') or 'front'].append(c['vh'])
    mono = (min(tiers['front']) > max(tiers['mid']) and min(tiers['mid']) > max(tiers['back']))
    scale_ratios = {t: round(max(tiers[t]) / max(tiers['front']), 3) for t in ('front', 'mid', 'back')}
    # 발바닥 v 내림차순 → z 내림차순 (단조)
    z_ok = all(cs[i]['z'] >= cs[i + 1]['z'] for i in range(len(cs) - 1) if (cs[i]['v'] or 0) >= (cs[i + 1]['v'] or 0))
    # 같은 줄 인접 X 간격 최소
    same_min_dx = 10 ** 9
    for t in ('front', 'mid', 'back'):
        xs = sorted((c['vis']['x0'] + c['vis']['x1']) / 2 for c in cs if (c.get('tier') or 'front') == t)
        for i in range(len(xs) - 1): same_min_dx = min(same_min_dx, xs[i + 1] - xs[i])
    inb = all(c['vis']['x0'] >= -1 and c['vis']['x1'] <= w + 1 and c['vis']['y0'] >= -1 and c['vis']['y1'] <= h + 1 for c in cs)
    return {'n': len(cs), 'tiers': {k: len(v) for k, v in tiers.items()}, 'vhRange': {k: [round(min(v), 4), round(max(v), 4)] if v else None for k, v in tiers.items()},
            'scaleRatios': scale_ratios, 'monoScale': bool(mono), 'zMonotonic': bool(z_ok), 'centerBack': center_back,
            'sameTierMinDx': round(same_min_dx, 1) if same_min_dx < 10 ** 8 else None,
            'maxOcc': max(o['occPct'] for o in occ.values()), 'avgOcc': round(sum(o['occPct'] for o in occ.values()) / len(occ), 1),
            'headVisMin': min(o['headVis'] for o in occ.values()), 'inBounds': bool(inb),
            'occ': {o['role']: o['occPct'] for o in occ.values()}, 'head': {o['role']: o['headVis'] for o in occ.values()},
            'roles': [c['role'] for c in cs]}


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)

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
    page.evaluate("window.__JIU3D__.enterGame('v5615%s')" % tag)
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

# ══════════════════════════ 정적 검사 (Python · 0 크레딧) ══════════════════════════
mark('static')
idx_s = open(f'{ROOT}/index.html', encoding='utf-8').read()
data_js = open(f'{ROOT}/assets/jiu3d_hero_stories_15.js', encoding='utf-8').read()
ui_js = open(f'{ROOT}/assets/jiu3d_hero_stories_ui.js', encoding='utf-8').read()

ok('S01_data_js_exists_5615_include', os.path.exists(f'{ROOT}/assets/jiu3d_hero_stories_15.js') and 'assets/jiu3d_hero_stories_15.js?v=5615' in idx_s and 'assets/jiu3d_hero_stories_ui.js?v=5615' in idx_s,
   {'dataBytes': len(data_js), 'uiBytes': len(ui_js), 'includeData': 'assets/jiu3d_hero_stories_15.js?v=5615' in idx_s, 'includeUI': 'assets/jiu3d_hero_stories_ui.js?v=5615' in idx_s})
ok('S02_version_strings_5615', '<title>《JIU ONLINE》 3D · v5.6.15 · 태초의 섬</title>' in idx_s and '<span class="hud-badge">3D · v5.6.15</span>' in idx_s and '《JIU ONLINE》 3D · v5.6.15 · 태초의 섬' in idx_s and '3D · v5.6.14' not in idx_s.split('</title>')[0],
   {'title': True, 'badge': '<span class="hud-badge">3D · v5.6.15</span>' in idx_s})
# 히든 3인 공식 문구 (문자 단위)
off_ok = all(SRC_BY[k]['cutin']['line'] == v for k, v in OFFICIAL_HIDDEN.items())
ok('S03_hidden3_official_cutin_lines_exact', off_ok, {k: SRC_BY[k]['cutin']['line'] for k in HIDDEN})
# 제4의 벽: 원본 15인 산문 + 새 UI/데이터 문자열
prose_hits = []
def prose_fields(h):
    out = [h.get('title', ''), h.get('logline', ''), h.get('past', ''), h.get('motive', ''), h.get('personality', ''), h.get('trauma', ''), h.get('obsession', ''), h.get('humor', '')]
    out += h.get('strengths', []) + h.get('weaknesses', []) + h.get('habits', []) + list(h.get('speech', {}).values())
    out += [h['cutin'].get(k, '') for k in ('pose', 'expression', 'line', 'light', 'wind', 'particles', 'loop_4s')] + [h.get('cutin_memo', '')]
    for r in h.get('relations', []): out += [r.get('relation', ''), r.get('note', '')]
    return out
for h in SRC['heroes']:
    for t in prose_fields(h):
        for b in BANNED + META6:
            if b in t: prose_hits.append((h['id'], b, t[:40]))
ui_hits = {b: ui_js.count(b) for b in BANNED + META6 + EXT if ui_js.count(b)}
data_hits = {b: data_js.count(b) for b in BANNED + META6 if data_js.count(b)}
ok('S04_fourth_wall_0_in_prose_ui_data', len(prose_hits) == 0 and len(ui_hits) == 0 and len(data_hits) == 0, {'proseHits': prose_hits[:5], 'uiHits': ui_hits, 'dataHits': data_hits})
# 보급 유닛 제외 정적 검사
ok('S05_supply_units_excluded_static', len(set(SUPPLY_KEYS) & set(IDS)) == 0 and all(('"' + k + '"') not in data_js for k in SUPPLY_KEYS) and all(('"' + k + '"') not in ui_js for k in SUPPLY_KEYS),
   {'heroIds': len(IDS), 'supplyOverlap': list(set(SUPPLY_KEYS) & set(IDS))})
# 말풍선/컷인 문구 중복 0 (기존 SPEECH_LINES · 15인 상호)
mL = re.search(r'const SPEECH_LINES = \{(.*?)\n\};', idx_s, re.S)
generic = set(re.findall(r"'([^']{2,})'", mL.group(0))) if mL else set()
hero_lines = []
for h in SRC['heroes']:
    hero_lines += [h['speech']['casual'], h['speech']['pre_battle'], h['speech']['inner_to_master'], h['cutin']['line']]
dup_generic = sorted(set(hero_lines) & generic)
dup_self = len(hero_lines) - len(set(hero_lines))
ok('S06_speech_cutin_lines_unique_no_dup', len(dup_generic) == 0 and dup_self == 0 and len(hero_lines) == 60, {'genericOverlap': dup_generic, 'selfDup': dup_self, 'total': len(hero_lines)})
# [장비] 휠 [자동 장착] (#65236)
ok('S07_gear_wheel_auto_equip_wired', 'id="gwAutoEquip"' in idx_s and 'data-gw="auto-equip"' in idx_s and "if (gw === 'auto-equip')" in idx_s and 'autoEquipBest(wc.id)' in idx_s,
   {'button': 'gwAutoEquip' in idx_s, 'branch': "gw === 'auto-equip'" in idx_s})
# 보유 판정 key 기반 (리더 id 'karina' ≠ 카리나 key 'karina' 오탐 방지)
ok('S08_owned_by_key_not_id', "HU.hasKey(c.key)" in idx_s and "c.key === h.id" in idx_s, {'ownedKeysUsesKey': 'HU.hasKey(c.key)' in idx_s})

# ══════════════════════════ SESSION A (1280×720) ══════════════════════════
with sync_playwright() as p:
    b, ctx, pg = new_session(p, 1280, 720, 'a')
    mark('A_info')
    info = pg.evaluate("window.__JIU3D__.v5615.info()")
    R['data']['info'] = info
    ok('A01_info_5615_data_ui_15', info['version'] == 'v5.6.15' and info['hasData'] and info['hasUI'] and info['heroes'] == 15 and info['counts'] == {'total': 15, 'hidden': 3, 'legend': 5, 'epic': 7} and info['gradeColors'] == GRADE_COLOR,
       {k: info.get(k) for k in ('version', 'hasData', 'hasUI', 'heroes', 'counts', 'gradeColors')})
    ok('A02_badge_title_scrpts_5615', info['badge'].strip() == '3D · v5.6.15' and 'v5.6.15' in info['title'] and info['scripts'] == ['assets/jiu3d_hero_stories_15.js?v=5615', 'assets/jiu3d_hero_stories_ui.js?v=5615'],
       {'badge': info['badge'], 'title': info['title'], 'scripts': info['scripts']})
    # 데이터 100% 일치 (원본 JSON ↔ 인게임 데이터)
    heroes_js = pg.evaluate("window.__JIU3D__.v5615.heroes()")
    R['data']['heroes_js_n'] = len(heroes_js)
    diff_fields = []
    for h in heroes_js:
        s = SRC_BY.get(h.get('id'))
        if not s: diff_fields.append((h.get('id'), 'missing_in_src')); continue
        for k in ('no', 'id', 'name', 'grade', 'grade_key', 'grade_color', 'title', 'sex', 'job', 'job_story', 'weapon', 'symbol_color', 'origin', 'base', 'voice_trait',
                  'logline', 'past', 'motive', 'personality', 'strengths', 'weaknesses', 'trauma', 'obsession', 'humor', 'habits', 'speech', 'relations', 'cutin', 'cutin_memo'):
            if h.get(k) != s.get(k): diff_fields.append((h['id'], k))
    ok('A03_heroes_data_100pct_equal_source_json', len(heroes_js) == 15 and len(diff_fields) == 0 and set(h['id'] for h in heroes_js) == set(IDS), {'n': len(heroes_js), 'diffs': diff_fields[:8]})

    mark('A_story_codex_default')
    pg.evaluate("window.__JIU3D__.openSheet('story')"); pg.wait_for_timeout(600)
    codex = pg.evaluate("""(()=>{const b=document.getElementById('sheetBody'); const f=document.getElementById('sheetFoot'); const t=b?b.innerText:''; const tabs=Array.from(document.querySelectorAll('#sheetTabs [data-act="story-tab"]')).map(x=>({tab:x.getAttribute('data-tab'), txt:x.innerText.replace(/\\s+/g,' ').trim(), on:x.classList.contains('on')}));
      return {open:document.getElementById('sheetModal').classList.contains('open'), hasCodex:t.includes('이야기 수첩'), footer:f?f.innerText.replace(/\\s+/g,' ').trim():'', tabs};})()""")
    R['data']['codex_default'] = codex
    ok('A04_story_codex_default_unchanged_and_tabs', codex['open'] and codex['hasCodex'] and '관계망 220종' in codex['footer'] and len(codex['tabs']) == 2 and codex['tabs'][0]['on'] and '영웅 서사' in codex['tabs'][1]['txt'] and '15' in codex['tabs'][1]['txt'], codex)

    mark('A_heroes_tab')
    pg.click('#sheetTabs [data-act="story-tab"][data-tab="heroes"]'); pg.wait_for_timeout(700)
    pg.screenshot(path=f'{RAW}/v5615_heroes_list_1280.png')
    # 15장 카드 + 이미지 lazy 로드 (스크롤)
    for y in (0, 220, 440, 500, 0):
        pg.evaluate("(y)=>{const b=document.getElementById('sheetBody'); b.scrollTop=y; return b.scrollTop;}", y); pg.wait_for_timeout(280)
    pg.wait_for_function("(()=>{const im=Array.from(document.querySelectorAll('#sheetBody .hs-card img')); return im.length===15 && im.every(i=>i.complete && i.naturalWidth>0);})()", timeout=20000)
    cards = pg.evaluate("""(()=>Array.from(document.querySelectorAll('#sheetBody .hs-card')).map(c=>{const img=c.querySelector('img'); const gb=c.querySelector('.hs-grade'); const cs=getComputedStyle(gb); const cr=c.getBoundingClientRect();
      return {hero:c.getAttribute('data-hero'), grade:c.getAttribute('data-grade'), owned:c.getAttribute('data-owned'), cls:c.className, hsc:c.style.getPropertyValue('--hsc').trim(), gradeBg:cs.backgroundColor, gradeTxt:gb.textContent,
        ownTxt:c.querySelector('.hs-own').textContent, name:c.querySelector('.hs-card-name').textContent, title:c.querySelector('.hs-card-title').textContent, log:c.querySelector('.hs-card-log').textContent,
        src:img?img.getAttribute('src'):null, nw:img?img.naturalWidth:0, nh:img?img.naturalHeight:0, w:+cr.width.toFixed(0), h:+cr.height.toFixed(0), sw:document.getElementById('sheetBody').scrollWidth, cw:document.getElementById('sheetBody').clientWidth};}))()""")
    R['data']['cards'] = [{k: v for k, v in c.items() if k != 'log'} for c in cards]
    card_bad = []
    for c in cards:
        s = SRC_BY.get(c['hero'])
        if not s: card_bad.append((c['hero'], 'unknown')); continue
        gk = s['grade_key']
        checks = [c['hsc'] == GRADE_COLOR[gk], c['gradeBg'] == GRADE_RGB[gk], c['gradeTxt'] == GRADE_KR[gk], c['name'] == s['name'], c['title'] == '«' + s['title'] + '»', c['log'] == s['logline'],
                  c['src'] == f"assets/fullbody_2d/fb_{s['id']}_cutout.webp?v=5615", c['nw'] > 0 and c['nh'] > 0, c['w'] > 60 and c['h'] > 60]
        if not all(checks): card_bad.append((c['hero'], checks, c['hsc'], c['gradeBg'], c['src']))
    ok('A05_heroes_tab_15_cards_grade_color_2d_portrait', len(cards) == 15 and set(c['hero'] for c in cards) == set(IDS) and not card_bad and cards[0]['sw'] <= cards[0]['cw'] + 1,
       {'n': len(cards), 'bad': card_bad[:5], 'scrollW': cards[0]['sw'], 'clientW': cards[0]['cw']})
    # 미리보기 정책: 기본 세이브 보유 = 세이렌 1인
    own_ok = [(c['hero'], c['owned'], c['ownTxt'], c['cls']) for c in cards if (c['owned'] == '1') != (c['ownTxt'] == '보유')]
    owned_ids = [c['hero'] for c in cards if c['owned'] == '1']
    ok('A06_preview_policy_owned_seiren_only', owned_ids == ['seiren'] and not own_ok and all(('is-owned' in c['cls']) == (c['owned'] == '1') for c in cards) and all(('is-preview' in c['cls']) == (c['owned'] == '0') for c in cards),
       {'owned': owned_ids, 'bad': own_ok})

    mark('A_filters')
    filt = {}
    for gk, exp in (('hidden', 3), ('legend', 5), ('epic', 7), ('all', 15)):
        pg.evaluate("(g)=>document.querySelector('#sheetBody .hs-chip[data-grade=\"'+g+'\"]').click()", gk); pg.wait_for_timeout(280)
        ids = pg.evaluate("Array.from(document.querySelectorAll('#sheetBody .hs-card')).map(c=>c.getAttribute('data-hero'))")
        filt[gk] = ids
    exp_sets = {'hidden': set(h['id'] for h in SRC['heroes'] if h['grade_key'] == 'hidden'), 'legend': set(h['id'] for h in SRC['heroes'] if h['grade_key'] == 'legend'), 'epic': set(h['id'] for h in SRC['heroes'] if h['grade_key'] == 'epic'), 'all': set(IDS)}
    ok('A07_grade_filter_chips_counts_3_5_7_15', all(set(filt[k]) == exp_sets[k] for k in exp_sets), {k: len(v) for k, v in filt.items()})
    R['data']['filters'] = {k: len(v) for k, v in filt.items()}

    # 15/15 상세 카드
    mark('A_details_15')
    DETAIL_JS = """(()=>{const b=document.getElementById('sheetBody'); const d=b.querySelector('.hs-detail'); if(!d) return null; const q=s=>{const e=d.querySelector(s); return e?e.textContent:null;};
      const gb=d.querySelector('.hs-grade'); const r=d.getBoundingClientRect(); const body=b.getBoundingClientRect();
      return {hero:d.getAttribute('data-hero'), owned:d.getAttribute('data-owned'), name:q('.hs-dname'), title:q('.hs-dtitle'), sub:q('.hs-dsub'), log:q('.hs-dlog'), grade:q('.hs-grade'), gradeBg:gb?getComputedStyle(gb).backgroundColor:null, hsc:d.style.getPropertyValue('--hsc').trim(),
        past:q('[data-hs-sec="past"] p'), motive:q('[data-hs-sec="motive"] p'), persona:q('[data-hs-sec="persona"]'), speech:{casual:q('[data-hs-speech="casual"]'), pre_battle:q('[data-hs-speech="pre_battle"]'), inner_to_master:q('[data-hs-speech="inner_to_master"]')},
        rels:Array.from(d.querySelectorAll('.hs-rel')).map(x=>({with:x.getAttribute('data-rel-with'), id:x.getAttribute('data-rel-id'), text:x.innerText.replace(/\\s+/g,' ').trim()})),
        cutin:q('[data-hs-cutin-line]'), cutinSec:q('[data-hs-sec="cutin"]'), text:d.innerText.replace(/\\s+/g,' ').trim(),
        foot:(document.getElementById('sheetFoot')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim(), sw:b.scrollWidth, cw:b.clientWidth, w:+r.width.toFixed(0), h:+r.height.toFixed(0),
        inView:r.width>0 && r.left>=-1 && r.right<=innerWidth+1};})()"""
    detail_ok = {}; detail_bad = []
    for hid in IDS:
        pg.click(f'#sheetBody .hs-card[data-hero="{hid}"]'); pg.wait_for_timeout(240)
        d = pg.evaluate(DETAIL_JS)
        s = SRC_BY[hid]; gk = s['grade_key']
        if not d: detail_bad.append((hid, 'no_detail')); continue
        bad = []
        def chk(cond, tag):
            if not cond: bad.append(tag)
        chk(d['hero'] == hid, 'hero'); chk(d['name'] == s['name'], 'name'); chk(d['title'] == '«' + s['title'] + '»', 'title'); chk(d['log'] == s['logline'], 'log')
        chk(d['grade'] == GRADE_KR[gk], 'grade'); chk(d['gradeBg'] == GRADE_RGB[gk], 'gradeBg'); chk(d['hsc'] == GRADE_COLOR[gk], 'hsc')
        chk(d['past'] == s['past'], 'past'); chk(d['motive'] == s['motive'], 'motive')
        chk(d['speech'] == s['speech'], 'speech')
        chk(d['cutin'] == s['cutin']['line'], 'cutin_line')
        cs = d['cutinSec'] or ''
        for k in ('pose', 'expression', 'light', 'wind', 'particles', 'loop_4s'):
            if s['cutin'][k] not in cs: bad.append('cutin_' + k)
        per = d['persona'] or ''
        for t in [s['personality'], s['trauma'], s['obsession']] + s['habits'] + s['strengths'] + s['weaknesses']:
            if t not in per: bad.append('persona:' + t[:12])
        chk(len(d['rels']) == len(s['relations']) == 3, 'rels_n')
        for i, r in enumerate(s['relations']):
            if i >= len(d['rels']): break
            rt = d['rels'][i]['text']
            for t in (r['relation'], r['with_name'], r['note'], REL_KR.get(r['grade'], r['grade'])):
                if t not in rt: bad.append(f'rel{i}:{t[:10]}')
        chk(d['rels'][0]['with'] == s['relations'][0]['with_type'], 'rel_with')
        # 제4의 벽: 상세 카드 텍스트에 금지 메타 용어 0
        hits = [t for t in BANNED + META6 + EXT if t in d['text']]
        if hits: bad.append('meta:' + ','.join(hits))
        # 미리보기/보유 문구 + footer
        if hid == 'seiren':
            if '함께하는 영웅' not in d['text'] or d['owned'] != '1': bad.append('owned_note')
        else:
            if '아직 성좌 곁에 서지 않은 영웅' not in d['text'] or d['owned'] != '0': bad.append('preview_note')
        if not ('영웅 서사' in d['foot'] and s['name'] in d['foot'] and s['title'] in d['foot']): bad.append('foot')
        if d['sw'] > d['cw'] + 1: bad.append('overflowX')
        detail_ok[hid] = {'ok': len(bad) == 0, 'bad': bad, 'owned': d['owned'], 'rels': len(d['rels']), 'speech': d['speech']['casual'][:14]}
        if bad: detail_bad.append((hid, bad))
        if hid == 'seiren':
            R['data']['detail_seiren'] = d
            pg.screenshot(path=f'{RAW}/v5615_hero_detail_1280.png')
            # 상세 하단(컷인 대사) 스크롤 캡처
            pg.evaluate("(()=>{const b=document.getElementById('sheetBody'); b.scrollTop=b.scrollHeight; return b.scrollTop;})()"); pg.wait_for_timeout(300)
            pg.screenshot(path=f'{RAW}/v5615_hero_detail_bottom_1280.png')
        pg.click('#sheetBody [data-act="hs-back"]'); pg.wait_for_timeout(200)
    R['data']['detail15'] = detail_ok
    ok('A08_15of15_hero_stories_detail_open_full_content', len(detail_ok) == 15 and all(v['ok'] for v in detail_ok.values()), {'pass': sum(1 for v in detail_ok.values() if v['ok']), 'fail': detail_bad[:6]})
    back_list = pg.evaluate("document.querySelectorAll('#sheetBody .hs-card').length")
    ok('A09_hs_back_returns_to_15_list', back_list == 15, {'cardsAfterBack': back_list})

    # 15인 전원 보유 지급 → 보유 표시 15/15
    mark('A_grant_all')
    granted = pg.evaluate("(()=>{const A=window.__JIU3D__; const out=[]; for(const h of A.v5615.ids()){ const r=A.v5615.grantHero(h); out.push(r?r.key:null); } return {granted:out, owned:A.v5615.ownedKeys()};})()")
    pg.evaluate("window.__JIU3D__.v5615.openStoryTab('heroes')"); pg.wait_for_timeout(500)
    owned_cards = pg.evaluate("(()=>{const cs=Array.from(document.querySelectorAll('#sheetBody .hs-card')); return {n:cs.length, owned:cs.filter(c=>c.getAttribute('data-owned')==='1').length, badge:cs.filter(c=>c.querySelector('.hs-own').textContent==='보유').length};})()")
    R['data']['grant_all'] = {'grantedN': len([x for x in granted['granted'] if x]), 'ownedKeys': len(granted['owned']), 'cards': owned_cards}
    ok('A10_grant_all15_all_owned_badges', len(granted['owned']) == 15 and owned_cards['n'] == 15 and owned_cards['owned'] == 15 and owned_cards['badge'] == 15, R['data']['grant_all'])
    # 보유 15인 상세 1명 — '함께하는 영웅' + 보유 footer
    pg.click('#sheetBody .hs-card[data-hero="karina"]'); pg.wait_for_timeout(350)
    kd = pg.evaluate(DETAIL_JS)
    pg.screenshot(path=f'{RAW}/v5615_hero_detail_karina_owned_1280.png')
    ok('A11_owned_karina_detail_owned_note', kd and kd['hero'] == 'karina' and kd['owned'] == '1' and '함께하는 영웅' in kd['text'] and '«유일한 밤의 지배자»' in kd['foot'], {'owned': kd['owned'] if kd else None, 'foot': (kd or {}).get('foot')})

    # v5.6.13/14 정보 회귀 (세션 A 에서 간단 확인)
    mark('A_reg_v5613_v5614_info')
    i13 = pg.evaluate("window.__JIU3D__.v5613.info()")
    i14 = pg.evaluate("window.__JIU3D__.v5614.info()")
    tabs = pg.evaluate("Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
    R['data']['v5613'] = {k: i13.get(k) for k in ('ready', 'packLines', 'rumorLines', 'maxAggro', 'atkScale')}
    R['data']['v5613']['rel'] = (i13.get('rel') or {}).get('total'); R['data']['v5613']['hw'] = (i13.get('highwayPlan') or {}).get('total')
    ok('A12_v5613_core_numbers_unchanged', i13['ready'] and i13['packLines'] == 200 and i13['rumorLines'] == 100 and R['data']['v5613']['rel'] == 220 and R['data']['v5613']['hw'] == 52 and i13['maxAggro'] == 3 and abs(i13['atkScale'] - 0.58) < 1e-9, R['data']['v5613'])
    ok('A13_v5614_c2d_29_cutouts_unchanged', i14['hasC2D'] and i14['cutouts'] == 29 and i14['cacheVer'] == '5614' and any('cathedral_2d_v5614.js?v=5615' in x for x in i14['scripts']) and tabs == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'],
       {'c2d': i14['cutouts'], 'cacheVer': i14['cacheVer'], 'tabs': tabs})
    b.close()

    # ══════════════════════════ SESSION B (1280×720) — 동료 상세 직결 · 보급 유닛 미노출 · 말풍선 ══════════════════════════
    b, ctx, pg = new_session(p, 1280, 720, 'b')
    mark('B_roster_leader')
    pg.evaluate("window.__JIU3D__.openSheet('roster')"); pg.wait_for_timeout(600)
    pg.click('#sheetBody .rcard[data-key="seiren"]'); pg.wait_for_timeout(500)
    rs = pg.evaluate("""(()=>{const e=document.getElementById('rosterHeroStory'); if(!e) return null; const b=e.querySelector('[data-act="hero-story"]'); const r=e.getBoundingClientRect();
      return {hero:e.getAttribute('data-hero'), text:e.innerText.replace(/\\s+/g,' ').trim(), btnTxt:b?b.innerText.trim():null, btnAct:b?b.getAttribute('data-act'):null, btnVisible:!!(b&&b.offsetParent), visible:r.width>0&&r.height>0, sw:document.getElementById('sheetBody').scrollWidth, cw:document.getElementById('sheetBody').clientWidth};})()""")
    R['data']['roster_leader'] = rs
    ok('B01_roster_detail_seiren_title_logline_story_btn', rs is not None and rs['hero'] == 'seiren' and '«그림자 군주»' in rs['text'] and SRC_BY['seiren']['logline'] in rs['text'] and rs['btnTxt'] == '서사 보기' and rs['btnAct'] == 'hero-story' and rs['btnVisible'] and rs['sw'] <= rs['cw'] + 1, rs)
    pg.screenshot(path=f'{RAW}/v5615_roster_detail_1280.png')
    pg.click('#sheetBody [data-act="hero-story"]'); pg.wait_for_timeout(600)
    tostory = pg.evaluate("(()=>{const A=window.__JIU3D__; const d=document.querySelector('#sheetBody .hs-detail'); return {sheet:A.state.sheet, tab:A.v5615.info().storyTab, open:A.v5615.info().heroStoryOpen, detailHero:d?d.getAttribute('data-hero'):null, cutin:d?d.querySelector('[data-hs-cutin-line]').textContent:null};})()")
    R['data']['roster_to_story'] = tostory
    ok('B02_story_btn_opens_hero_story_detail', tostory['sheet'] == 'story' and tostory['tab'] == 'heroes' and tostory['open'] == 'seiren' and tostory['detailHero'] == 'seiren' and tostory['cutin'] == SRC_BY['seiren']['cutin']['line'], tostory)
    pg.screenshot(path=f'{RAW}/v5615_roster_to_story_1280.png')
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(300)

    mark('B_unique_roster')
    # 고유 영웅 추가 확보 (epic 가렌트 · epic 모르가나 · legend 벨라 · hidden 검성)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugPull1('epic','garent'); A.debugPull1('epic','morgana'); A.debugPull1('legend','bella'); A.v5615.grantHero('sword_saint_v4'); return 1;})()")
    pg.wait_for_timeout(300)
    ukeys = ['seiren', 'sword_saint_v4', 'bella', 'garent', 'morgana']
    ures = {}
    for k in ukeys:
        pg.evaluate("window.__JIU3D__.openSheet('roster')"); pg.wait_for_timeout(350)
        sel = f'#sheetBody .rcard[data-key="{k}"]'
        if not pg.evaluate("(s)=>!!document.querySelector(s)", sel):
            ures[k] = {'ok': False, 'reason': 'no_card'}; continue
        pg.click(sel); pg.wait_for_timeout(320)
        d = pg.evaluate("""(()=>{const e=document.getElementById('rosterHeroStory'); const b=e?e.querySelector('[data-act="hero-story"]'):null; return {story:e?{hero:e.getAttribute('data-hero'), text:e.innerText.replace(/\\s+/g,' ').trim(), btn:!!b, btnTxt:b?b.innerText.trim():null}:null, detailName:(document.querySelector('#rosterDetail .rd-name')||{}).textContent||''};})()""")
        s = SRC_BY.get(k)
        okk = d['story'] is not None and d['story']['hero'] == k and ('«' + s['title'] + '»') in d['story']['text'] and s['logline'] in d['story']['text'] and d['story']['btn'] and d['story']['btnTxt'] == '서사 보기'
        ures[k] = {'ok': okk, 'hero': d['story']['hero'] if d['story'] else None, 'btnTyp': d['story']['btnTxt'] if d['story'] else None}
        pg.click('#sheetBody [data-act="roster-close"]'); pg.wait_for_timeout(180)
    R['data']['unique_roster'] = ures
    ok('B03_unique_heroes_roster_story_btn_5of5', all(v.get('ok') for v in ures.values()), ures)

    mark('B_supply_excluded')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugPull1('common'); A.debugPull1('uncommon'); A.debugPull1('rare'); A.debugPull1('common','assassin_common_f'); return 1;})()")
    pg.wait_for_timeout(300)
    supply_keys = pg.evaluate("(()=>{const A=window.__JIU3D__; return Array.from(document.querySelectorAll('#sheetBody .rcard')).length;})()")  # not used
    sup = []
    pg.evaluate("window.__JIU3D__.openSheet('roster')"); pg.wait_for_timeout(400)
    sup_cards = pg.evaluate("Array.from(document.querySelectorAll('#sheetBody .rcard')).filter(c=>['common','uncommon','rare'].includes(c.getAttribute('data-grade'))).map(c=>({cid:c.getAttribute('data-cid'), key:c.getAttribute('data-key'), grade:c.getAttribute('data-grade')}))")
    R['data']['supply_cards'] = sup_cards
    for c in sup_cards:
        pg.evaluate("(cid)=>document.querySelector('#sheetBody .rcard[data-cid=\"'+cid+'\"]').click()", c['cid']); pg.wait_for_timeout(300)
        res = pg.evaluate("""(()=>{const det=document.getElementById('rosterDetail'); const e=document.getElementById('rosterHeroStory'); const btn=document.querySelector('#sheetBody [data-act="hero-story"]');
          return {detail:!!det, story:!!e, btn:!!btn, text:det?det.innerText.replace(/\\s+/g,' ').trim().slice(0,120):''};})()""")
        res.update({'key': c['key'], 'cid': c['cid']}); sup.append(res)
        if c['key'] == sup_cards[0]['key'] and c['cid'] == sup_cards[0]['cid']:
            pg.screenshot(path=f'{RAW}/v5615_roster_supply_no_story_1280.png')
        pg.click('#sheetBody [data-act="roster-close"]'); pg.wait_for_timeout(150)
    R['data']['supply_detail'] = sup
    ok('B04_supply_units_no_story_btn_no_story_block', len(sup) >= 4 and all(s['detail'] and (not s['story']) and (not s['btn']) for s in sup), {'n': len(sup), 'bad': [s for s in sup if not (s['detail'] and not s['story'] and not s['btn'])][:4], 'sample': sup[0] if sup else None})
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(250)

    mark('B_bubbles')
    bl = pg.evaluate("""(()=>{const A=window.__JIU3D__; const out={}; for(const h of A.v5615.heroes()){ out[h.id]={start:A.v5615.bubbleLine(h.key||h.id,'start'), casual:A.v5615.bubbleLine(h.key||h.id,'casual')}; }
      const sup={}; for(const k of ['normal01_m','normal02_f','magic03_m','rare01_m_lord','assassin_rare_f','lancer_uncommon_f']) sup[k]=A.v5615.bubbleLine(k,'start');
      return {heroes:out, supply:sup, view:A.state.view, playing:A.state.playing};})()""")
    bl_bad = []
    for h in SRC['heroes']:
        e = bl['heroes'].get(h['id']) or {}
        if e.get('start') != h['speech']['pre_battle'] or e.get('casual') != h['speech']['casual']: bl_bad.append((h['id'], e))
    ok('B05_bubbleLine_15_pre_battle_casual_supply_null', not bl_bad and all(v is None for v in bl['supply'].values()) and len(bl['heroes']) == 15,
       {'bad': bl_bad[:4], 'supply': bl['supply'], 'view': bl['view']})
    # 런타임: 전투 직전(start) 말풍선 → 세이렌 pre_battle
    r1 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const ok=A.debugSay('karina','start'); A.debugBubbleTick(); const lb=A.debugLastBubbles(); const bs=A.debugBubbleState(); return {ok, last:lb[lb.length-1]||null, bubbles:bs.units.map(u=>u.bubble?u.bubble.text:null)};})()""")
    R['data']['bubble_start'] = r1
    ok('B06_sayBubble_start_uses_pre_battle', r1['ok'] and r1['last'] and r1['last']['text'] == SRC_BY['seiren']['speech']['pre_battle'] and r1['last']['key'] == 'start' and SRC_BY['seiren']['speech']['pre_battle'] in r1['bubbles'],
       {'last': r1['last'], 'bubbles': r1['bubbles']})
    pg.wait_for_timeout(3200)
    r2 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const ok=A.v5615.debugCasualTick(true); A.debugBubbleTick(); const lb=A.debugLastBubbles(); const bs=A.debugBubbleState(); return {ok, last:lb[lb.length-1]||null, bubbles:bs.units.map(u=>u.bubble?{t:u.bubble.text,k:u.bubble.key}:null)};})()""")
    R['data']['bubble_casual_tick'] = r2
    ok('B07_casual_idle_bubble_in_safe_zone_uses_casual', r2['ok'] is True and r2['last'] and r2['last']['text'] == SRC_BY['seiren']['speech']['casual'] and r2['last']['key'] == 'casual' and any(b and b['t'] == SRC_BY['seiren']['speech']['casual'] for b in r2['bubbles']),
       {'ok': r2['ok'], 'last': r2['last'], 'bubbles': r2['bubbles']})
    pg.screenshot(path=f'{RAW}/v5615_bubble_casual_1280.png')
    r3 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const ok=A.debugSay('karina','casual'); const lb=A.debugLastBubbles(); return {ok, last:lb[lb.length-1]||null};})()""")
    ok('B08_sayBubble_casual_key_uses_casual', r3['ok'] and r3['last'] and r3['last']['text'] == SRC_BY['seiren']['speech']['casual'] and r3['last']['key'] == 'casual', r3)
    b.close()

    # ══════════════════════════ SESSION C (1280×720) — 소환 컷인/결과 · v5.6.14 2D 대성당 회귀 ══════════════════════════
    b, ctx, pg = new_session(p, 1280, 720, 'c')
    mark('C_summon_cutin_hidden3')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); A.grantTickets(60,'normal'); return 1;})()"); pg.wait_for_timeout(400)
    cut3 = {}
    for hid in HIDDEN:
        pg.evaluate("(id)=>window.__JIU3D__.v5615.debugSummonHero(id)", hid); pg.wait_for_timeout(250)
        pg.evaluate("window.__JIU3D__.debugSummonStage()")
        pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=0.85;})()", timeout=15000)
        sc = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
        geo = pg.evaluate("""(()=>{const e=document.getElementById('scCutin'); const r=e.getBoundingClientRect(); const l=document.getElementById('scCutinLine'); const lr=l.getBoundingClientRect(); return {x:+r.x.toFixed(0), y:+r.y.toFixed(0), right:+r.right.toFixed(0), bottom:+r.bottom.toFixed(0), lineDisplay:getComputedStyle(l).display, lineW:+lr.width.toFixed(0), lineH:+lr.height.toFixed(0), inView:r.left>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1};})()""")
        cut3[hid] = {'cutin': sc, 'geo': geo}
        pg.screenshot(path=f'{RAW}/v5615_cutin_{hid}_1280.png')
        pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1400)
        sr = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
        cut3[hid]['result'] = sr['result']
        pg.screenshot(path=f'{RAW}/v5615_result_{hid}_1280.png')
        # 결과 닫기 → 다음
        pg.evaluate("(()=>{const A=window.__JIU3D__; const b=document.getElementById('btnSummonClear'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(300)
    R['data']['cutin_hidden3'] = cut3
    h3_ok = True; h3_bad = []
    for hid in HIDDEN:
        off = OFFICIAL_HIDDEN[hid]; s = SRC_BY[hid]; c = cut3[hid]
        cnd = [c['cutin']['cine'] and c['cutin']['cine']['hidden'] is False and c['cutin']['cine']['display'] == 'block' and c['cutin']['cine']['hero'] == hid,
               c['cutin']['cine'] and c['cutin']['cine']['line'] == off, c['cutin']['cine'] and s['name'] in c['cutin']['cine']['name'] and c['cutin']['cine']['title'] == '«' + s['title'] + '»',
               c['cutin']['cine'] and c['cutin']['cine']['color'] == '#ffd25a', c['geo']['inView'] and c['geo']['lineW'] > 100 and c['geo']['lineH'] > 10,
               c['result'] is not None and c['result']['hero'] == hid and c['result']['line'] == off and s['name'] in c['result']['text'] and ('«' + s['title'] + '»') in c['result']['text']]
        if not all(cnd): h3_ok = False; h3_bad.append((hid, cnd, c['cutin']['cine'], c['result']))
    ok('C01_hidden3_official_cutin_line_exact_in_cine_and_result', h3_ok, {'bad': h3_bad[:2], 'lines': {k: cut3[k]['cutin']['cine']['line'] if cut3[k]['cutin']['cine'] else None for k in HIDDEN}})

    mark('C_summon_10_multi')
    spec = [['epic', 'garent'], ['legend', 'kaien'], ['hidden', 'sword_saint_v4'], ['uncommon', 'magic03_m'], ['common', 'normal01_m'],
            ['rare', 'lancer_rare_m'], ['epic', 'jade'], ['common', 'normal02_f'], ['uncommon', 'magic05_m_mage'], ['rare', 'assassin_rare_f']]
    r = pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", spec); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=0.85;})()", timeout=15000)
    sc10 = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    pg.screenshot(path=f'{RAW}/v5615_cutin_10pull_hidden_1280.png')
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1400)
    sr10 = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    R['data']['cutin_10_multi'] = {'start': r, 'cine': sc10['cine'], 'result': sr10['result']}
    ok('C02_10pull_mix_best_hidden_cutin_line_exact', r['best'] and sc10['cine'] and sc10['cine']['hidden'] is False and sc10['cine']['hero'] == 'sword_saint_v4' and sc10['cine']['line'] == OFFICIAL_HIDDEN['sword_saint_v4']
       and sr10['result'] and sr10['result']['hero'] == 'sword_saint_v4' and sr10['result']['line'] == OFFICIAL_HIDDEN['sword_saint_v4'], R['data']['cutin_10_multi'])
    pg.evaluate("(()=>{const b=document.getElementById('btnSummonClear'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(300)

    # 전설 최고 10연차 (보급 유닛 섞임) — 최고 등급 전설 고유 영웅의 cutin.line
    spec2 = [['legend', 'bella'], ['legend', 'elin'], ['epic', 'garent'], ['common', 'normal01_m'], ['uncommon', 'magic03_m'], ['rare', 'rare01_m_lord'], ['common', 'normal02_f'], ['uncommon', 'magic04_f'], ['rare', 'lancer_rare_m'], ['common', 'assassin_common_f']]
    r2 = pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", spec2); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=0.85;})()", timeout=15000)
    scL = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    pg.screenshot(path=f'{RAW}/v5615_cutin_10pull_legend_1280.png')
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1400)
    srL = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    exp_hero = scL['state']['hero'] if scL['state'] else None
    exp_line = SRC_BY[exp_hero]['cutin']['line'] if exp_hero in SRC_BY else None
    R['data']['cutin_10_legend'] = {'cine': scL['cine'], 'result': srL['result'], 'expHero': exp_hero}
    ok('C03_10pull_legend_top_shows_hero_cutin_line', exp_hero in ('bella', 'elin') and scL['state']['grade'] == 'legend' and scL['cine']['line'] == exp_line and srL['result'] and srL['result']['hero'] == exp_hero and srL['result']['line'] == exp_line,
       R['data']['cutin_10_legend'])
    pg.evaluate("(()=>{const b=document.getElementById('btnSummonClear'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(300)

    mark('C_supply_only_no_cutin')
    rS = pg.evaluate("window.__JIU3D__.debugSummonCineN('rare', 10)"); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=0.85;})()", timeout=15000)
    scS = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    pg.screenshot(path=f'{RAW}/v5615_cutin_supply_none_1280.png')
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1400)
    srS = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    domS = pg.evaluate("(()=>{const e=document.getElementById('scCutin'); const q=document.getElementById('scCutinLine'); const r=document.getElementById('summonHeroLine'); return {cutinHidden:!!e.hidden, cutinLine:q.textContent, resultExists:!!r};})()")
    pg.screenshot(path=f'{RAW}/v5615_result_supply_none_1280.png')
    R['data']['supply_only'] = {'cineState': scS['cine'], 'result': srS['result'], 'dom': domS}
    # 1회 보급 유닛 결과
    pg.evaluate("(()=>{const b=document.getElementById('btnSummonClear'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugPull1('common')"); pg.wait_for_timeout(350)
    one = pg.evaluate("(()=>{const r=document.getElementById('summonHeroLine'); return {has:!!r, cards:document.querySelectorAll('#pullResult .card.pc').length};})()")
    ok('C04_supply_only_summon_no_cutin_line_no_result_line', rS['keys'] and all(k not in IDS for k in rS['keys']) and scS['state'] is None and scS['cine']['hidden'] is True and scS['cine']['line'] == '' and srS['result'] is None and domS['cutinHidden'] and domS['cutinLine'] == '' and domS['resultExists'] is False and one['has'] is False,
       {'keys': rS['keys'][:4], 'state': scS['state'], 'cine': scS['cine'], 'result': srS['result'], 'one': one})
    pg.evaluate("(()=>{const b=document.getElementById('btnSummonClear'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(250)

    mark('C_regression_2d_cathedral')
    pg.evaluate("window.__JIU3D__.debugSummonCineN('hidden', 10)"); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.1;})()", timeout=20000)
    si = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    pg.screenshot(path=f'{RAW}/v5615_regression_cathedral_hidden10_1280.png')
    R['data']['cathedral'] = {k: si.get(k) for k in ('highest', 'gradeColor', 'loaded', 'grounded', 'shadows', 'particles')} | {'keys': [c['key'] for c in si['chars']], 'natural0': si['chars'][0]['natural'], 'src0': si['chars'][0]['src'], 'rune': si['rune']}
    ok('C05_v5614_cathedral_hidden10_loaded_grounded_unchanged', si['highest'] == 'hidden' and si['gradeColor'] == '#ffd25a' and si['loaded'] == 10 and si['grounded'] == 10 and si['shadows'] == 10 and all(c['natural'] == [864, 1152] and c['complete'] for c in si['chars']) and '?v=5614' in si['chars'][0]['src'] and si['rune']['color'] == 'rgb(255, 210, 90)',
       R['data']['cathedral'])
    # 대성당 무대에도 컷인 자막이 함께 (히든 10인 중 최고 히든)
    scC = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    ok('C06_cathedral_hidden10_also_shows_best_hero_cutin_line', scC['cine'] and scC['cine']['display'] == 'block' and scC['cine']['hero'] in HIDDEN and scC['cine']['line'] == OFFICIAL_HIDDEN[scC['cine']['hero']], scC['cine'])
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1200)
    fm16 = formation_metrics(si, 1280, 720)
    R['data']['formation_1280'] = fm16
    ok('C07_1280_wide_U_formation_centerBack_empty_scale_monotonic', (not fm16['centerBack']) and fm16['monoScale'] and fm16['zMonotonic'] and fm16['scaleRatios']['mid'] <= 0.88 and fm16['scaleRatios']['back'] <= 0.76 and fm16['inBounds'],
       {k: fm16[k] for k in ('tiers', 'vhRange', 'scaleRatios', 'monoScale', 'zMonotonic', 'centerBack', 'sameTierMinDx', 'maxOcc', 'avgOcc', 'headVisMin', 'inBounds')})
    b.close()

    # ══════════════════════════ SESSION D (900×432) ══════════════════════════
    b, ctx, pg = new_session(p, 900, 432, 'd')
    badge9 = pg.evaluate("(document.querySelector('.hud-badge')||{}).textContent")
    mark('D_heroes_900')
    pg.evaluate("window.__JIU3D__.openSheet('story')"); pg.wait_for_timeout(500)
    pg.click('#sheetTabs [data-act="story-tab"][data-tab="heroes"]'); pg.wait_for_timeout(650)
    pg.screenshot(path=f'{RAW}/v5615_heroes_list_900x432.png')
    for y in (0, 220, 440, 0):
        pg.evaluate("(y)=>{document.getElementById('sheetBody').scrollTop=y;}", y); pg.wait_for_timeout(200)
    d9 = pg.evaluate("""(()=>{const b=document.getElementById('sheetBody'); const cs=Array.from(document.querySelectorAll('#sheetBody .hs-card')); const sh=document.querySelector('#sheetModal .sheet').getBoundingClientRect();
      return {n:cs.length, sw:b.scrollWidth, cw:b.clientWidth, sheetInView:sh.left>=-1&&sh.right<=innerWidth+1&&sh.top>=-1&&sh.bottom<=innerHeight+1, sheetW:+sh.width.toFixed(0), cols:getComputedStyle(document.querySelector('#sheetBody .hs-grid')).gridTemplateColumns.split(' ').length};})()""")
    R['data']['heroes_900'] = d9
    ok('D01_900_heroes_list_15_no_h_overflow_in_view', d9['n'] == 15 and d9['sw'] <= d9['cw'] + 1 and d9['sheetInView'] and badge9.strip() == '3D · v5.6.15', {'badge': badge9, **d9})
    pg.click('#sheetBody .hs-card[data-hero="seiren"]'); pg.wait_for_timeout(450)
    pg.screenshot(path=f'{RAW}/v5615_hero_detail_900x432.png')
    dd = pg.evaluate("""(()=>{const b=document.getElementById('sheetBody'); const d=b.querySelector('.hs-detail'); if(!d) return null; const r=d.getBoundingClientRect(); const nm=d.querySelector('.hs-dname').getBoundingClientRect(); const q=d.querySelector('[data-hs-cutin-line]');
      b.scrollTop=b.scrollHeight; const qr=q.getBoundingClientRect(); const br=b.getBoundingClientRect();
      return {sw:b.scrollWidth, cw:b.clientWidth, scrollTop:b.scrollTop, cutin:q.textContent, cutinInX:qr.left>=br.left-1&&qr.right<=br.right+1, cutinVisible:qr.height>0&&qr.width>0, nameVisible:nm.width>0&&nm.top>=0&&nm.top<innerHeight};})()""")
    pg.wait_for_timeout(300)
    pg.screenshot(path=f'{RAW}/v5615_hero_detail_cutin_900x432.png')
    R['data']['detail_900'] = dd
    ok('D02_900_detail_no_h_overflow_cutin_scroll_visible', dd is not None and dd['sw'] <= dd['cw'] + 1 and dd['scrollTop'] > 0 and dd['cutin'] == SRC_BY['seiren']['cutin']['line'] and dd['cutinInX'] and dd['cutinVisible'] and dd['nameVisible'], dd)
    pg.evaluate("(()=>{document.getElementById('sheetBody').scrollTop=0; document.querySelector('#sheetBody [data-act=\"hs-back\"]').click(); return 1;})()"); pg.wait_for_timeout(250)
    pg.click('#sheetBody .hs-card[data-hero="karina"]'); pg.wait_for_timeout(450)
    pg.screenshot(path=f'{RAW}/v5615_hero_detail_karina_900x432.png')
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(250)

    mark('D_roster_900')
    pg.evaluate("window.__JIU3D__.openSheet('roster')"); pg.wait_for_timeout(500)
    pg.click('#sheetBody .rcard[data-key="seiren"]'); pg.wait_for_timeout(450)
    r900 = pg.evaluate("""(()=>{const e=document.getElementById('rosterHeroStory'); const b=document.getElementById('sheetBody'); if(!e) return null; const r=e.getBoundingClientRect(); const btn=e.querySelector('[data-act="hero-story"]').getBoundingClientRect();
      return {visible:r.width>0&&r.height>0, inView:r.left>=-1&&r.right<=innerWidth+1, sw:b.scrollWidth, cw:b.clientWidth, btnW:+btn.width.toFixed(0), btnVisible:btn.width>0&&btn.right<=innerWidth+1};})()""")
    pg.screenshot(path=f'{RAW}/v5615_roster_detail_900x432.png')
    ok('D03_900_roster_story_strip_and_btn_in_view', r900 is not None and r900['visible'] and r900['inView'] and r900['btnVisible'] and r900['sw'] <= r900['cw'] + 1, r900)
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(250)

    mark('D_cutin_900')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); A.grantTickets(30,'normal'); return 1;})()"); pg.wait_for_timeout(350)
    pg.evaluate("window.__JIU3D__.v5615.debugSummonHero('seiren')"); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=0.85;})()", timeout=15000)
    sc9 = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    geo9 = pg.evaluate("""(()=>{const e=document.getElementById('scCutin'); const r=e.getBoundingClientRect(); return {x:+r.x.toFixed(0), y:+r.y.toFixed(0), right:+r.right.toFixed(0), bottom:+r.bottom.toFixed(0), inView:r.left>=-1&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight+1, h:+r.height.toFixed(0)};})()""")
    pg.screenshot(path=f'{RAW}/v5615_cutin_900x432.png')
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1400)
    sr9 = pg.evaluate("window.__JIU3D__.v5615.summonCutin()")
    res9 = pg.evaluate("(()=>{const cards=Array.from(document.querySelectorAll('#pullResult .card.pc')); const b=document.getElementById('sheetBody'); return {cards:cards.length, sw:b.scrollWidth, cw:b.clientWidth, line:(document.getElementById('summonHeroQuote')||{}).textContent||null};})()")
    pg.screenshot(path=f'{RAW}/v5615_result_900x432.png')
    R['data']['cutin_900'] = {'cine': sc9['cine'], 'geo': geo9, 'result': sr9['result'], 'res': res9}
    ok('D04_900_cutin_line_visible_in_view_and_result', sc9['cine']['display'] == 'block' and sc9['cine']['hidden'] is False and sc9['cine']['line'] == OFFICIAL_HIDDEN['seiren'] and geo9['inView'] and geo9['h'] > 30 and sr9['result'] and sr9['result']['line'] == OFFICIAL_HIDDEN['seiren'] and res9['line'] == OFFICIAL_HIDDEN['seiren'] and res9['sw'] <= res9['cw'] + 1,
       R['data']['cutin_900'])
    pg.evaluate("window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(200)

    mark('D_cathedral_900')
    MIX10 = [['hidden', 'seiren'], ['epic', 'garent'], ['legend', 'bella'], ['uncommon', 'magic03_m'], ['common', 'normal01_m'],
             ['rare', 'lancer_rare_m'], ['epic', 'jade'], ['common', 'normal02_f'], ['uncommon', 'magic05_m_mage'], ['rare', 'assassin_rare_f']]
    pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", MIX10); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.1;})()", timeout=20000)
    si9c = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    pg.screenshot(path=f'{RAW}/v5615_cathedral_900x432_10pull.png')
    fm9 = formation_metrics(si9c, 900, 432)
    R['data']['formation_900'] = fm9
    ok('D07_900_cathedral_wide_U_no_centerBack_giant_scale_monotonic', (not fm9['centerBack']) and fm9['monoScale'] and fm9['zMonotonic'] and fm9['inBounds'] and fm9['maxOcc'] <= 75 and fm9['avgOcc'] <= 25 and fm9['headVisMin'] >= 35 and fm9['scaleRatios']['mid'] <= 0.88 and fm9['scaleRatios']['back'] <= 0.76,
       {k: fm9[k] for k in ('tiers', 'vhRange', 'scaleRatios', 'monoScale', 'zMonotonic', 'centerBack', 'sameTierMinDx', 'maxOcc', 'avgOcc', 'headVisMin', 'inBounds')})
    pg.evaluate("window.__JIU3D__.debugSummonEnd()"); pg.wait_for_timeout(1100)
    pg.evaluate("(()=>{const b=document.getElementById('btnSummonClear'); if(b) b.click(); window.__JIU3D__.closeSheet(); return 1;})()"); pg.wait_for_timeout(250)

    mark('D_gear_900')
    GEAR = [('weapon', 'rare', 12), ('subweapon', 'rare', 11), ('helm', 'uncommon', 10), ('armor', 'rare', 12), ('boots', 'uncommon', 9), ('cloak', 'uncommon', 8), ('necklace', 'rare', 11), ('ring', 'rare', 12), ('earring', 'uncommon', 10), ('belt', 'uncommon', 9)]
    pg.evaluate("(g)=>g.forEach(x=>window.__JIU3D__.gearGive(x[0],x[1],x[2]))", GEAR); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(550)
    LAYOUT = """(()=>{const hd=document.querySelector('#gearWheel .gw-head'); const kids=Array.from(hd.children).filter(e=>e.getBoundingClientRect().width>0);
      const rs=kids.map(e=>{const r=e.getBoundingClientRect(); return {id:e.id||e.className||e.tagName, txt:(e.innerText||'').replace(/\\s+/g,' ').trim(), cx:+(r.left+r.width/2).toFixed(1), x:+r.left.toFixed(1), r:+r.right.toFixed(1), y:+r.top.toFixed(1), h:+r.height.toFixed(1)};});
      const hr=hd.getBoundingClientRect(); const auto=document.getElementById('gwAutoEquip'); const ar=auto.getBoundingClientRect();
      return {vw:innerWidth, vh:innerHeight, head:{x:+hr.x.toFixed(1), y:+hr.y.toFixed(1), w:+hr.width.toFixed(1), h:+hr.height.toFixed(1), scrollW:hd.scrollWidth, clientW:hd.clientWidth},
        kids:rs, oneLine: rs.every(k=>Math.abs(k.cx - (rs[0].y + rs[0].h/2)) < 1.5 && Math.abs(k.y - rs[0].y) < 2 || Math.abs((k.y+k.h/2) - (rs[0].y+rs[0].h/2)) < 1.5),
        aligned: rs.every(k=>Math.abs((k.y+k.h/2) - (rs[0].y+rs[0].h/2)) < 1.5),
        inView: rs.every(k=>k.x>=0 && k.r<=innerWidth), order: rs.map(k=>k.id), autoText: auto.innerText.replace(/\\s+/g,' ').trim(), autoVisible: !!auto.offsetParent && ar.width>0 && ar.right<=innerWidth+1,
        autoBeforeClose: rs.findIndex(k=>k.id==='gwAutoEquip') < rs.findIndex(k=>k.id==='gwClose'), autoAfterWearers: rs.findIndex(k=>k.id==='gwAutoEquip') > rs.findIndex(k=>k.id==='gwWearers')};})()"""
    gb = pg.evaluate("window.__JIU3D__.v5615.gearInfo ? window.__JIU3D__.v5615.gearInfo() : null")
    # before
    g0 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const map=A.equipInfo('karina')||{}; const ring=document.getElementById('gwRing'); const ce=document.getElementById('gwCenter'); const st=document.getElementById('gwStats');
      const tx=e=>e?e.innerText.replace(/\\s+/g,' ').trim():''; return {equipped:Object.keys(map).length, center:tx(ce), stats:tx(st), emptySlots:ring.querySelectorAll('.gw-slot.empty').length, filledSlots:ring.querySelectorAll('.gw-slot:not(.empty)').length};})()""")
    gear0 = pg.evaluate("""(()=>{const st=document.getElementById('gwStats').innerText; const m=st.match(/전투력\\s*([\\d,]+)/); const m2=st.match(/ATK\\s*(\\d+)\\s*·\\s*DEF\\s*(\\d+)\\s*HP\\s*(\\d+)/); return {cp:m?parseInt(m[1].replace(/,/g,'')):null, atk:m2?+m2[1]:null, def:m2?+m2[2]:null, hp:m2?+m2[3]:null};})()""")
    lay9 = pg.evaluate(LAYOUT)
    pg.screenshot(path=f'{RAW}/v5615_gear_900x432_before.png')
    pg.click('#gwAutoEquip'); pg.wait_for_timeout(650)
    pg.screenshot(path=f'{RAW}/v5615_gear_900x432_after.png')
    g1 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const map=A.equipInfo('karina')||{}; const ring=document.getElementById('gwRing'); const ce=document.getElementById('gwCenter'); const st=document.getElementById('gwStats');
      const tx=el=>el?el.innerText.replace(/\\s+/g,' ').trim():''; const bn=document.getElementById('banner'); return {equipped:Object.keys(map).length, slots:Object.keys(map), center:tx(ce), stats:tx(st), emptySlots:ring.querySelectorAll('.gw-slot.empty').length, filledSlots:ring.querySelectorAll('.gw-slot:not(.empty)').length,
        banner:tx(bn), bannerQ:(A.state.bannerQ||[]).map(x=>x.msg)};})()""")
    gear1 = pg.evaluate("""(()=>{const st=document.getElementById('gwStats').innerText; const m=st.match(/전투력\\s*([\\d,]+)/); const m2=st.match(/ATK\\s*(\\d+)\\s*·\\s*DEF\\s*(\\d+)\\s*HP\\s*(\\d+)/); return {cp:m?parseInt(m[1].replace(/,/g,'')):null, atk:m2?+m2[1]:null, def:m2?+m2[2]:null, hp:m2?+m2[3]:null};})()""")
    toast_txt = (g1['banner'] + ' ' + ' '.join(g1['bannerQ']))
    R['data']['gear_900'] = {'layout': lay9, 'before': g0, 'after': {k: v for k, v in g1.items() if k != 'stats'}, 'gear0': gear0, 'gear1': gear1, 'toast': toast_txt[:200]}
    ok('D05_900_gear_header_one_line_auto_btn_visible', lay9['aligned'] and lay9['inView'] and lay9['head']['scrollW'] <= lay9['head']['clientW'] + 1 and lay9['autoVisible'] and lay9['autoText'] == '자동 장착' and lay9['autoBeforeClose'] and lay9['autoAfterWearers'],
       {'aligned': lay9['aligned'], 'inView': lay9['inView'], 'order': lay9['order'], 'headW': lay9['head']})
    ok('D06_900_gear_auto_equip_works_updates_slots_cp_stats_toast',
       g0['equipped'] == 0 and g1['equipped'] == 10 and g1['filledSlots'] == 10 and g1['emptySlots'] == 0 and '장비 10/10' in g1['center'] and 'SET 1' in g1['center'] and gear1['cp'] > gear0['cp'] and gear1['atk'] > gear0['atk'] and gear1['def'] > gear0['def'] and gear1['hp'] > gear0['hp'] and ('자동 장착' in toast_txt) and ('10개' in toast_txt),
       {'before': g0, 'afterEquipped': g1['equipped'], 'center': g1['center'], 'cp': [gear0['cp'], gear1['cp']], 'atk': [gear0['atk'], gear1['atk']], 'def': [gear0['def'], gear1['def']], 'hp': [gear0['hp'], gear1['hp']], 'toast': toast_txt[:120]})
    b.close()

    # ══════════════════════════ SESSION E (1024×768 = 4:3 펼친 화면) ══════════════════════════
    b, ctx, pg = new_session(p, 1024, 768, 'e')
    mark('E_gear_4x3')
    pg.evaluate("(g)=>g.forEach(x=>window.__JIU3D__.gearGive(x[0],x[1],x[2]))", GEAR); pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(550)
    lay43 = pg.evaluate(LAYOUT)
    pg.screenshot(path=f'{RAW}/v5615_gear_1024x768_4x3_before.png')
    pg.click('#gwAutoEquip'); pg.wait_for_timeout(600)
    pg.screenshot(path=f'{RAW}/v5615_gear_1024x768_4x3_after.png')
    g43 = pg.evaluate("(()=>{const A=window.__JIU3D__; const map=A.equipInfo('karina')||{}; const ce=document.getElementById('gwCenter'); const ring=document.getElementById('gwRing'); return {equipped:Object.keys(map).length, center:ce.innerText.replace(/\\s+/g,' ').trim(), filled:ring.querySelectorAll('.gw-slot:not(.empty)').length};})()")
    R['data']['gear_43'] = {'layout': lay43, 'after': g43}
    ok('E01_4x3_gear_header_one_line_and_auto_equip_works', lay43['aligned'] and lay43['inView'] and lay43['head']['scrollW'] <= lay43['head']['clientW'] + 1 and lay43['autoVisible'] and lay43['autoText'] == '자동 장착' and g43['equipped'] == 10 and g43['filled'] == 10 and '장비 10/10' in g43['center'],
       {'aligned': lay43['aligned'], 'inView': lay43['inView'], 'order': lay43['order'], 'vw': lay43['vw'], 'after': g43})
    # 4:3 에서 영웅 서사 상세도 가로 넘침 0
    pg.evaluate("window.__JIU3D__.debugCloseAll()"); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.v5615.openHeroStory('karina')"); pg.wait_for_timeout(450)
    h43 = pg.evaluate("(()=>{const b=document.getElementById('sheetBody'); const d=document.querySelector('#sheetBody .hs-detail'); const r=d?d.getBoundingClientRect():null; return {hero:d?d.getAttribute('data-hero'):null, sw:b.scrollWidth, cw:b.clientWidth, inView:r? (r.left>=-1&&r.right<=innerWidth+1):false};})()")
    pg.screenshot(path=f'{RAW}/v5615_hero_detail_1024x768_4x3.png')
    ok('E02_4x3_hero_detail_no_h_overflow', h43['hero'] == 'karina' and h43['sw'] <= h43['cw'] + 1 and h43['inView'], h43)
    mark('E_cathedral_4x3')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet(); A.openSheet('summon'); return 1;})()"); pg.wait_for_timeout(350)
    pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", MIX10); pg.wait_for_timeout(200)
    pg.evaluate("window.__JIU3D__.debugSummonStage()")
    pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.1;})()", timeout=20000)
    si43 = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
    pg.screenshot(path=f'{RAW}/v5615_cathedral_4x3_10pull.png')
    fm43 = formation_metrics(si43, 1024, 768)
    R['data']['formation_4x3'] = fm43
    ok('E03_4x3_cathedral_wide_U_no_centerBack_giant_scale_monotonic', (not fm43['centerBack']) and fm43['monoScale'] and fm43['zMonotonic'] and fm43['inBounds'] and fm43['maxOcc'] <= 70 and fm43['avgOcc'] <= 20 and fm43['headVisMin'] >= 40 and fm43['scaleRatios']['mid'] <= 0.88 and fm43['scaleRatios']['back'] <= 0.76,
       {k: fm43[k] for k in ('tiers', 'vhRange', 'scaleRatios', 'monoScale', 'zMonotonic', 'centerBack', 'sameTierMinDx', 'maxOcc', 'avgOcc', 'headVisMin', 'inBounds')})
    b.close()

# ══════════════════════════ 집계 ══════════════════════════
R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
ok('Z01_zero_page_errors', len(errs) == 0, errs[:5])
ok('Z02_zero_404_or_error_responses', len(bad) == 0, bad[:5])
ck = R['checks']; passed = sum(1 for v in ck.values() if v['ok']); total = len(ck)
R['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
R['meta']['elapsedSec'] = round(time.time() - T0, 1)
json.dump(R, open(f'{OUT}/verify_v5615_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== SUMMARY %d/%d PASS — %.0fs ===' % (passed, total, time.time() - T0), flush=True)
if passed != total: print('FAILED:', [k for k, v in ck.items() if not v['ok']], flush=True)
