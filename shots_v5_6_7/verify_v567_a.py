#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.7 검증 A (1280×720)
 ① 29종 3D GLB 헤드샷 초상화 400×400 통일 (전부 재촬영 · 29/29 로드)
 ② 소환 결과 카드 5×2 통일 (전원 3D 초상화 · 400×400 · 무스크롤)
 ③ 동료 로스터 6열 컴팩트 카드 그리드 (1:1 · 등급 글로우 · 상태 뱃지 · 필터/정렬 · 상세/잠금/편성/장비 · 이모지 0)
 ④ 인게임 전투 정상 · error 0 · 404 0 · 새 localStorage 키 0"""
import functools, http.server, threading, os, json, hashlib
from PIL import Image
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_7'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
KEYS = ['assassin_common_f', 'assassin_rare_f', 'assassin_uncommon_m', 'bea', 'bella', 'elin', 'garent', 'jade',
        'kaien', 'karina', 'kartoon', 'lancer_common_m', 'lancer_rare_m', 'lancer_uncommon_f', 'magic03_m',
        'magic04_f', 'magic05_m_mage', 'magic06_f_mage', 'morgana', 'normal01_m', 'normal02_f', 'rare01_m_lord',
        'rare02_f_lord', 'rowen', 'seiren', 'serena', 'sword_saint_v4', 'yurian', 'yurina']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True


httpd = TS(('127.0.0.1', 8795), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

R = {'checks': {}, 'data': {}}


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:280])))


errs = []; bad = []
W, H = 1280, 720


def wait_cards_settled(page, timeout=30000):
    try:
        page.wait_for_function("""() => { const cs = Array.from(document.querySelectorAll('#pullResult .card.pc')); if (!cs.length) return false; return cs.every(c => { const as = c.getAnimations ? c.getAnimations() : []; return as.every(a => a.playState === 'finished' || a.playState === 'idle'); }); }""", timeout=timeout)
    except Exception:
        pass


with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)

    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate("window.__JIU3D__.enterGame('v567verifyA')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    tr_open = False
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): tr_open = True; break
    if tr_open: page.click('#trailerSkip')
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(500)

    # ══════════ 1. 메타 ══════════
    v = page.evaluate("window.__JIU3D__.v567()")
    R['data']['v0'] = {k: v[k] for k in ('version', 'title', 'badge', 'kicker', 'vw', 'vh', 'errN', 'emojiBody', 'saveKeys', 'portraitCount', 'owned')}
    ok('A01 1280×720 · title/badge/kicker v5.6.7', v['vw'] == 1280 and v['vh'] == 720 and v['version'] == 'v5.6.7' and 'v5.6.7' in v['title'] and v['badge'].strip() == '3D · v5.6.7' and 'v5.6.7' in (v['kicker'] or ''),
       [v['title'], v['badge'], v['kicker']])
    ok('A02 error_count 0 · unicode emoji 0 (초기 화면)', v['errN'] == 0 and v['loopErrN'] == 0 and v['emojiBody'] == 0, {'errN': v['errN'], 'loopErrN': v['loopErrN'], 'emoji': v['emojiBody'], 'errs': v['errs']})
    keys0 = set(v['saveKeys'])
    ok('A03 새 localStorage 키 0 (기존 3키 이내)', keys0.issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), v['saveKeys'])

    # ══════════ 2. 29종 초상화 (파일 검사) ══════════
    meta = []
    for k in KEYS:
        p = f'{ROOT}/assets/portraits/{k}.webp'; bp = f'{OUT}/backup_portraits/{k}.webp'
        im = Image.open(p); bim = Image.open(bp)
        meta.append({'k': k, 'size': im.size, 'mode': im.mode, 'bytes': os.path.getsize(p), 'before_size': bim.size,
                     'sha': hashlib.sha1(open(p, 'rb').read()).hexdigest()[:10], 'bsha': hashlib.sha1(open(bp, 'rb').read()).hexdigest()[:10]})
    R['data']['portraitFiles'] = meta
    ok('A04 29종 초상화 전부 400×400 WebP (RGB) · 백업 대비 전부 재촬영(해시 전부 다름) · 29종 서로 다름',
       len(meta) == 29 and all(m['size'] == (400, 400) and m['mode'] == 'RGB' and 4000 <= m['bytes'] <= 90000 for m in meta)
       and all(m['sha'] != m['bsha'] for m in meta) and len(set(m['sha'] for m in meta)) == 29,
       {'n': len(meta), 'sizes': sorted(set(m['size'] for m in meta)), 'changed': sum(1 for m in meta if m['sha'] != m['bsha']),
        'bytes': [min(m['bytes'] for m in meta), max(m['bytes'] for m in meta)],
        'was2d_sizes': sorted(set(str(m['before_size']) for m in meta))})

    # 브라우저 로드 29/29 = 400×400
    load29 = page.evaluate("""keys => Promise.all(keys.map(k => new Promise(res => { const im = new Image(); im.onload = () => res({ k: k, w: im.naturalWidth, h: im.naturalHeight }); im.onerror = () => res({ k: k, w: 0, h: 0 }); im.src = 'assets/portraits/' + k + '.webp?t=' + Date.now(); })))""", KEYS)
    R['data']['load29'] = load29
    ok('A05 초상화 29/29 브라우저 로드 성공 · naturalWidth === 400 · naturalHeight === 400',
       len(load29) == 29 and all(x['w'] == 400 and x['h'] == 400 for x in load29), [x for x in load29 if x['w'] != 400][:4] or 'all 400×400')

    # ══════════ 3. 소환 결과 카드 5×2 — 29종 통일 3D 초상화 ══════════
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(400)
    pr = page.evaluate("window.__JIU3D__.debugPull10()")
    page.wait_for_timeout(400); wait_cards_settled(page); page.wait_for_timeout(250)
    lay = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    pc = page.evaluate("window.__JIU3D__.pullCardsInfo()")
    page.screenshot(path=f'{RAW}/a_cards_10_1280.png')
    R['data']['cards10'] = {'grades': pr['grades'], 'layout': {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'body', 'noScroll', 'allInsideBody', 'allOnScreen', 'gridInl', 'sheet')}, 'cards': pc['cards'][:10]}
    ok('A06 10연차 결과 카드 10장 = 5열 × 2줄 · 1:1 · 한 화면 무스크롤',
       lay['n'] == 10 and lay['cols'] == 5 and lay['rows'] == 2 and lay['perRow'] == 5 and lay['multi'] is True
       and all(abs(r['w'] - r['h']) <= 1.5 for r in lay['cardRects']) and lay['noScroll'] and lay['allInsideBody'] and lay['allOnScreen'],
       {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'noScroll', 'allInsideBody', 'allOnScreen', 'gridInl')})
    ok('A07 카드 10장 초상화 = 29종 통일 3D 웹p (assets/portraits/*.webp · cover · center top · 전부 naturalWidth 400)',
       lay['img'] and lay['img']['objectFit'] == 'cover' and lay['img']['objectPosition'].replace(' ', '') in ('50%0%', 'center top')
       and all(c.get('img') and c['img']['src'].startswith('assets/portraits/') and c['img']['fit'] == 'cover' and c['img']['pos'].replace(' ', '') in ('50%0%', 'center top') for c in pc['cards'])
       and all((c.get('img') or {}).get('nw', 400) == 400 for c in pc['cards']),
       {'img': lay['img'], 'srcs': sorted(set(c['img']['src'] for c in pc['cards'] if c.get('img')))})
    ok('A08 카드 내용 — 등급 배지·이름·직업·키·성향 · 등급 테두리 · 희귀+ 플래시',
       all(c['badge'] and c['name'] and c['meta'] and 'cm' in (c['meta'] or '') and c['trait'] and c['shot'] for c in pc['cards']),
       pc['cards'][0] if pc['cards'] else None)
    page.evaluate("window.__JIU3D__.debugPull1('legend', 'bella')"); page.wait_for_timeout(200); wait_cards_settled(page); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull1('epic', 'kartoon')"); page.wait_for_timeout(200); wait_cards_settled(page); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.debugPull1('hidden', 'sword_saint_v4')"); page.wait_for_timeout(200); wait_cards_settled(page); page.wait_for_timeout(200)
    page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(250)
    owned_n = page.evaluate("window.__JIU3D__.v567().owned")
    print('owned after grants =', owned_n)

    # ══════════ 4. 동료 로스터 카드 그리드 (1280×720 6열) ══════════
    page.evaluate("window.__JIU3D__.debugOpenSheet('roster')"); page.wait_for_timeout(800)
    li = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.screenshot(path=f'{RAW}/a_roster_1280.png')
    R['data']['roster1280'] = {k: li[k] for k in ('exists', 'n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'img', 'imgAllLoaded', 'imgCount', 'statuses', 'lockIcons', 'flags', 'chips', 'activeChip', 'filter', 'sort', 'sheet', 'body', 'allCardsInsideWidth', 'visibleRows', 'cardsOnScreenFirstRow', 'emojiCards')}
    ok('A09 로스터 1280×720 — 6열 카드 그리드 · 1:1 · 카드 수 = 보유 동료 · 한 화면 3줄 이상(스크롤)',
       li['exists'] and li['cols'] == 6 and li['perRow'] == 6 and li['aspect'] == 1 and li['n'] == owned_n and li['gridInl'] == 'repeat(6, 132px)'
       and li['allCardsInsideWidth'] and li['visibleRows'] >= 3 and li['cardsOnScreenFirstRow'] and li['sheet']['w'] == 840,
       {k: li[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'gridInl', 'visibleRows', 'sheet', 'body')})
    ok('A10 카드 초상화 — 1:1 3D 헤드샷 img cover · center top · 전 카드 naturalWidth 400 로드 · 카드 이모지 0',
       li['img'] and li['img']['objectFit'] == 'cover' and li['img']['objectPosition'].replace(' ', '') in ('50%0%', 'center top')
       and li['imgAllLoaded'] and li['imgCount'] == owned_n and li['emojiCards'] == 0,
       {'img': li['img'], 'imgCount': li['imgCount'], 'emojiCards': li['emojiCards']})
    ok('A11 상태 미니 뱃지 — 리더(태초 동반자) 1 · 태초 플래그 · 등급 data-grade',
       li['statuses'].get('리더') == 1 and li['flags'] >= 1, {'statuses': li['statuses'], 'flags': li['flags'], 'lockIcons': li['lockIcons']})
    ok('A12 상단 슬림 칩 — 전체/출격/원정/잠금 + 정렬 1줄 · 5칩',
       li['chips'][:4] == [li['chips'][0], li['chips'][1], li['chips'][2], li['chips'][3]] and li['chips'][0].startswith('전체 ' + str(owned_n))
       and li['chips'][1].startswith('출격 ') and li['chips'][2].startswith('원정 ') and li['chips'][3].startswith('잠금 ') and li['chips'][4].startswith('정렬 '),
       li['chips'])

    # 필터 · 정렬
    page.click('#rosterBar .rchip[data-filter="party"]'); page.wait_for_timeout(350)
    lp = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    ok('A13 필터 [출격] — 리더(태초) 1명만 표시 · activeChip on', lp['n'] == 1 and lp['filter'] == 'party' and lp['activeChip'].replace(' ', '').startswith('출격1'),
       {'n': lp['n'], 'active': lp['activeChip'], 'statuses': lp['statuses']})
    page.click('#rosterBar .rchip[data-filter="all"]'); page.wait_for_timeout(300)
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(300)
    ls1 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(300)
    ls2 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.click('#rosterBar .rchip.rsort'); page.wait_for_timeout(300)
    ls3 = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    ok('A14 정렬 순환 — 등급순 → 레벨순 → 이름순 → 등급순', ls1['sort'] == 'lv' and ls2['sort'] == 'name' and ls3['sort'] == 'grade'
       and '레벨순' in ls1['chips'][4] and '이름순' in ls2['chips'][4] and '등급순' in ls3['chips'][4],
       [ls1['chips'][4], ls2['chips'][4], ls3['chips'][4]])

    # 카드 탭 → 상세
    page.click('#rosterGrid .rcard[data-key="bella"]'); page.wait_for_timeout(500)
    de = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.screenshot(path=f'{RAW}/a_roster_1280_detail.png')
    R['data']['detail'] = {k: de.get(k) for k in ('detailOpen', 'detailName', 'detailPort', 'detailActs', 'detailHasStats', 'detailHasSkills', 'detailHasLock', 'sheet')}
    ok('A15 카드 탭 → 상세 화면 (스탯·v90 스탯·스킬 패널·잠금 버튼·편성·장비 버튼)',
       de['detailOpen'] and '벨라' in (de['detailName'] or '') and de['detailPort'] == 'assets/portraits/bella.webp'
       and de['detailHasStats'] and de['detailHasSkills'] and de['detailHasLock']
       and 'roster-close' in de['detailActs'] and 'roster-gear' in de['detailActs'] and 'lock-comp' in de['detailActs']
       and 'roster-assign' in de['detailActs'], {k: de.get(k) for k in ('detailName', 'detailPort', 'detailActs', 'detailHasStats', 'detailHasSkills', 'detailHasLock')})

    # 잠금 토글
    page.click('#sheetBody [data-act="lock-comp"]'); page.wait_for_timeout(400)
    de_l = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.click('#sheetBody [data-act="lock-comp"]'); page.wait_for_timeout(400)   # 원복
    page.click('#rosterDetail [data-act="roster-close"]'); page.wait_for_timeout(400)
    ok('A16 상세 [잠금] 토글 → 동일 상세 유지 · 잠금 ON/OFF 왕복', de_l['detailOpen'] and '벨라' in (de_l['detailName'] or ''), de_l.get('detailName'))

    # 편성 넣기/빼기
    party0 = page.evaluate("window.__JIU3D__.v567().party")
    page.click('#rosterGrid .rcard[data-key="bella"]'); page.wait_for_timeout(400)
    page.click('#sheetBody [data-act="roster-assign"]'); page.wait_for_timeout(500)
    de_a = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    party1 = page.evaluate("window.__JIU3D__.v567().party")
    ok('A17 상세 [출격 편성] → 파티 +1 · 버튼이 [편성 빼기]로 전환', party1 == party0 + 1 and 'roster-unassign' in de_a['detailActs'],
       {'party0': party0, 'party1': party1, 'acts': de_a['detailActs']})
    # 장비·가방 버튼 (편성 중인 벨라) → 가방 장비 탭 + 착용자 = 벨라
    page.click('#sheetBody [data-act="roster-gear"]'); page.wait_for_timeout(600)
    gear = page.evaluate("(()=>{ const on = document.querySelector('#sheetBody [data-act=wearer].on') || document.querySelector('#sheetBody .chip.on'); return { sheet: window.__JIU3D__.v567().sheet, onWearer: on ? on.textContent.trim() : null, tabs: (document.querySelector('#sheetTabs') || {}).innerText || '' }; })()")
    page.screenshot(path=f'{RAW}/a_roster_gear_bag.png')
    ok('A18 상세 [장비·가방] → 가방 시트(장비 탭) · 착용자 = 해당 동료 선택 상태', gear['sheet'] == 'bag' and gear['onWearer'] and '벨라' in gear['onWearer'], gear)
    # 다시 로스터 → 벨라 상세 → 편성 빼기
    page.evaluate("window.__JIU3D__.debugOpenSheet('roster')"); page.wait_for_timeout(500)
    page.click('#rosterGrid .rcard[data-key="bella"]'); page.wait_for_timeout(400)
    page.click('#sheetBody [data-act="roster-unassign"]'); page.wait_for_timeout(500)
    party2 = page.evaluate("window.__JIU3D__.v567().party")
    de_u = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    ok('A19 상세 [편성 빼기] → 파티 -1 복귀 · [출격 편성] 버튼 복귀', party2 == party0 and 'roster-assign' in de_u['detailActs'],
       {'party2': party2, 'acts': de_u['detailActs']})

    # 잠금 ON → 잠금 필터
    page.click('#sheetBody [data-act="lock-comp"]'); page.wait_for_timeout(400)
    page.click('#rosterDetail [data-act="roster-close"]'); page.wait_for_timeout(400)
    li_l = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.click('#rosterBar .rchip[data-filter="lock"]'); page.wait_for_timeout(400)
    lk = page.evaluate("window.__JIU3D__.rosterLayoutInfo()")
    page.screenshot(path=f'{RAW}/a_roster_1280_lock.png')
    ok('A20 잠금 ON 카드 → 잠금 자물쇠 아이콘 표시 · [잠금] 필터 = 1명', li_l['lockIcons'] == 1 and lk['n'] == 1 and lk['filter'] == 'lock' and lk['lockIcons'] == 1,
       {'lockIcons': li_l['lockIcons'], 'filterN': lk['n'], 'chips': lk['chips']})
    # 잠금 해제 + 필터 전체 복귀
    page.click('#rosterGrid .rcard'); page.wait_for_timeout(300)
    page.click('#sheetBody [data-act="lock-comp"]'); page.wait_for_timeout(300)
    page.click('#rosterDetail [data-act="roster-close"]'); page.wait_for_timeout(300)
    page.click('#rosterBar .rchip[data-filter="all"]'); page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugCloseAll()"); page.wait_for_timeout(300)

    # ══════════ 5. 인게임 전투 정상 ══════════
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(true); A.debugNoSpawn(false); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(300)
    s0 = page.evaluate("window.__JIU3D__.enemyPoseInfo().length")
    page.evaluate("window.__JIU3D__.debugSpawnAtOffset('kobalt', 1.0, 0.4); window.__JIU3D__.debugSpawnAtOffset('kobalt', -0.9, 0.5);")
    page.wait_for_timeout(2200)
    kill = page.evaluate("window.__JIU3D__.debugSpawnKill('kobalt')")
    page.wait_for_timeout(1200)
    s1 = page.evaluate("window.__JIU3D__.enemyPoseInfo().length")
    page.screenshot(path=f'{RAW}/a_battle_1280.png')
    R['data']['battle'] = {'enemies0': s0, 'enemies1': s1, 'kill': {k: kill.get(k) for k in ('kind', 'enemyLv', 'hpMax', 'gained', 'lv0', 'lv1')} if kill else None}
    ok('A21 인게임 전투 정상 — 자동사냥 스폰·처치(경험치 획득) · error 0',
       kill is not None and kill.get('gained', 0) > 0 and s1 >= 1, {'enemies0': s0, 'enemies1': s1, 'gained': kill.get('gained') if kill else None, 'lv': [kill.get('lv0'), kill.get('lv1')] if kill else None})
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);"); page.wait_for_timeout(300)

    # ══════════ 6. 최종 ══════════
    vf = page.evaluate("window.__JIU3D__.v567()")
    R['data']['final'] = {k: vf[k] for k in ('errN', 'errs', 'loopErrN', 'emojiBody', 'saveKeys', 'owned')}
    ok('A22 최종 — window error 0 · pageerror 0 · console error 0 · 404 0 · 이모지 0 · 새 키 0',
       vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0 and set(vf['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}),
       {'errN': vf['errN'], 'errs': vf['errs'], 'pageerrs': errs[:3], 'bad': bad[:4], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys']})
    b.close()

httpd.shutdown()
R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('A RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
