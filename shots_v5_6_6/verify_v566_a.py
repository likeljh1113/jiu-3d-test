#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.6 검증 A (1280×720)
 ① Tripo 3D 무기 6종 GLB 실장 (전 직업 매핑 · 양손 단검 복제 · 검성 태도 · procedural 0)
 ② 소환 성물(알) 스포 방지 (영상 단계 display:none → 대성당 stage 공개)
 ③ 소환 결과 카드 5열×2줄 한 화면 무스크롤 + 1:1 초상화 (img object-fit:cover · center top)
 ④ 지휘 전체 태그/칩 ON/OFF (황금/에메랄드 불 ON · 어두운 회색 OFF · 한 화면 무스크롤 · 클릭 동작)"""
import functools, http.server, threading, os, json
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_6'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8785), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

R = {'checks': {}, 'data': {}}
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:260])))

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
    page.evaluate("window.__JIU3D__.enterGame('v566verifyA')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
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
    v = page.evaluate("window.__JIU3D__.v566()")
    R['data']['v0'] = {k: v[k] for k in ('version', 'title', 'badge', 'kicker', 'vw', 'vh', 'errN', 'emojiBody', 'pending', 'saveKeys')}
    ok('A01 1280×720 · title/badge/kicker v5.6.6', v['vw'] == 1280 and v['vh'] == 720 and v['version'] == 'v5.6.6' and 'v5.6.6' in v['title'] and v['badge'].strip() == '3D · v5.6.6' and 'v5.6.6' in (v['kicker'] or ''), [v['title'], v['badge'], v['kicker']])
    ok('A02 error_count 0 · unicode emoji 0', v['errN'] == 0 and v['loopErrN'] == 0 and v['emojiBody'] == 0, {'errN': v['errN'], 'loopErrN': v['loopErrN'], 'emoji': v['emojiBody'], 'errs': v['errs']})
    ok('A03 새 localStorage 키 0 (기존 3키 체계 유지)', set(v['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), v['saveKeys'])

    # ══════════ 2. 무기 GLB 6종 로드 · 직업 매핑 ══════════
    wg = v['weaponGlb']; wk = v['weaponKinds']
    ok('A04 Tripo 무기 6종 GLB 전부 로드 · pending 0 · 300~550KB·1K WebP 최적화', len(wg) == 6 and all(x['loaded'] and not x['failed'] and 300000 <= x['bytes'] <= 550000 and 4500 <= x['tris'] <= 7500 for x in wg) and v['pending'] == 0,
       [(x['asset'], x['loaded'], x['bytes'], x['tris']) for x in wg])
    ok('A05 무기 에셋 URL 6종 = assets/weapons/*_opt.glb', sorted(x['url'] for x in wg) == sorted('assets/weapons/%s_opt.glb' % a for a in ('greatsword', 'odachi', 'spear', 'dagger', 'bow', 'staff')), [x['url'] for x in wg])
    exp_sword = ['karina', 'normal01_m', 'normal02_f', 'rare01_m_lord', 'rare02_f_lord', 'bea', 'serena', 'rowen', 'garent', 'morgana', 'morgana_boss', 'dark_elf_warrior', 'kartoon']
    exp_kind = {k: 'sword' for k in exp_sword}
    exp_kind.update({'sword_saint_v4': 'odachi'})
    for k in ['kaien', 'lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'dark_elf_guardian']: exp_kind[k] = 'spear'
    for k in ['jade', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f', 'dark_elf']: exp_kind[k] = 'dual'
    for k in ['magic03_m', 'magic04_f', 'yurian', 'elin', 'dark_elf_archer']: exp_kind[k] = 'bow'
    for k in ['magic05_m_mage', 'magic06_f_mage', 'yurina', 'bella', 'dark_elf_mage']: exp_kind[k] = 'staff'
    exp_asset = {'sword': 'greatsword', 'odachi': 'odachi', 'spear': 'spear', 'dual': 'dagger', 'bow': 'bow', 'staff': 'staff'}
    bad_k = [k for k, kd in exp_kind.items() if wk.get(k, {}).get('kind') != kd or wk.get(k, {}).get('asset') != exp_asset[kd]]
    seiren_excl = ('seiren' not in wk) or (not wk.get('seiren'))
    ok('A06 직업→무기 매핑 35키 정확 (검성=odachi · 쌍단검=dagger 양손 · 세이렌 원본 제외)', not bad_k and seiren_excl, {'bad': bad_k, 'seirenInMap': 'seiren' in wk, 'n': len(exp_kind)})

    # ══════════ 3. 갤러리 3D 감상 — 직업별 GLB 무기 부착 실측 ══════════
    probes = {}
    shot_keys = ['garent', 'sword_saint_v4', 'kaien', 'jade', 'magic03_m', 'magic05_m_mage']
    extra_keys = ['normal01_m', 'morgana', 'kartoon', 'lancer_common_m', 'assassin_common_f', 'seiren']
    for k in shot_keys + extra_keys:
        try:
            page.evaluate("k => window.__JIU3D__.setGalleryChar(k)", k)
            page.wait_for_function("k => window.__JIU3D__.state.loaded[k] === true", arg=k, timeout=60000)
            page.wait_for_timeout(900)
            info = None
            for _ in range(40):
                info = page.evaluate("k => window.__JIU3D__.weaponProbe(k)", k)
                if info and (info.get('count', 0) > 0 and all(w['filled'] for w in info['weapons']) or (info.get('hasNative') and info.get('count') == 0)): break
                page.wait_for_timeout(200)
            page.wait_for_timeout(500)
            probes[k] = info
            if k in shot_keys:
                page.screenshot(path=f'{RAW}/a_gallery_{k}_1280.png')
        except Exception as e:
            probes[k] = {'error': str(e)[:200]}
    R['data']['probes'] = {k: {'kind': p.get('kind'), 'asset': p.get('asset'), 'label': p.get('label'), 'count': p.get('count'), 'procLeft': p.get('procLeft'),
                               'weapons': [{kk: w.get(kk) for kk in ('kind', 'asset', 'label', 'bone', 'source', 'ready', 'filled', 'hasGlbChild', 'tris', 'size', 'socketVisible')} for w in (p.get('weapons') or [])]}
                           for k, p in probes.items()}

    def wp(k):
        p = probes.get(k) or {}
        ws = p.get('weapons') or []
        return p, ws

    p, ws = wp('garent')
    ok('A07 sword(가렌트) → greatsword GLB RightHand · 6999 tris · procedural 0', p.get('asset') == 'greatsword' and p.get('count') == 1 and ws and ws[0]['bone'] == 'RightHand' and ws[0]['source'] == 'glb' and ws[0]['filled'] and ws[0]['hasGlbChild'] and ws[0]['tris'] >= 6000 and ws[0]['socketVisible'] and not p.get('procLeft'), ws[:1])
    p, ws = wp('normal01_m')
    ok('A08 sword(일반 기사 남) → greatsword GLB RightHand · filled', p.get('asset') == 'greatsword' and p.get('count') == 1 and ws and ws[0]['bone'] == 'RightHand' and ws[0]['filled'] and not p.get('procLeft'), ws[:1])
    p, ws = wp('morgana')
    ok('A09 sword(모르가나) → greatsword GLB RightHand · filled', p.get('asset') == 'greatsword' and p.get('count') == 1 and ws and ws[0]['bone'] == 'RightHand' and ws[0]['filled'], ws[:1])
    p, ws = wp('kartoon')
    ok('A10 sword(카르툰) → greatsword GLB RightHand · filled', p.get('asset') == 'greatsword' and p.get('count') == 1 and ws and ws[0]['bone'] == 'RightHand' and ws[0]['filled'], ws[:1])
    p, ws = wp('sword_saint_v4')
    ok('A11 검성(sword_saint_v4) → 태도(odachi) GLB RightHand (#60369)', p.get('kind') == 'odachi' and p.get('asset') == 'odachi' and p.get('label') == '태도' and p.get('count') == 1 and ws and ws[0]['asset'] == 'odachi' and ws[0]['bone'] == 'RightHand' and ws[0]['filled'] and not p.get('procLeft'), ws[:1])
    p, ws = wp('kaien')
    ok('A12 spear(카이엔) → spear GLB RightHand', p.get('kind') == 'spear' and p.get('asset') == 'spear' and p.get('count') == 1 and ws and ws[0]['bone'] == 'RightHand' and ws[0]['filled'], ws[:1])
    p, ws = wp('lancer_common_m')
    ok('A13 spear(창병 남) → spear GLB RightHand', p.get('asset') == 'spear' and p.get('count') == 1 and ws and ws[0]['bone'] == 'RightHand' and ws[0]['filled'], ws[:1])
    p, ws = wp('jade')
    ok('A14 dual(제이드) → dagger GLB RightHand + LeftHand 양손 복제 (#60477)', p.get('kind') == 'dual' and p.get('asset') == 'dagger' and p.get('count') == 2 and [w['bone'] for w in ws] == ['RightHand', 'LeftHand'] and all(w['filled'] and w['hasGlbChild'] and w['source'] == 'glb' and w['tris'] >= 6000 for w in ws) and not p.get('procLeft'), ws)
    p, ws = wp('assassin_common_f')
    ok('A15 dual(도적 여) → dagger GLB 양손 복제', p.get('asset') == 'dagger' and p.get('count') == 2 and [w['bone'] for w in ws] == ['RightHand', 'LeftHand'] and all(w['filled'] for w in ws), ws)
    p, ws = wp('magic03_m')
    ok('A16 bow(궁수 남) → bow GLB LeftHand', p.get('kind') == 'bow' and p.get('asset') == 'bow' and p.get('count') == 1 and ws and ws[0]['bone'] == 'LeftHand' and ws[0]['filled'] and ws[0]['tris'] >= 5000, ws[:1])
    p, ws = wp('magic05_m_mage')
    ok('A17 staff(법사 남) → staff GLB RightHand', p.get('kind') == 'staff' and p.get('asset') == 'staff' and p.get('count') == 1 and ws and ws[0]['bone'] == 'RightHand' and ws[0]['filled'], ws[:1])
    p, ws = wp('seiren')
    ok('A18 세이렌 = 원본 GLB 쌍단검 유지 (중복 부착 0 · hasNative)', p.get('hasNative') is True and p.get('count') == 0 and not p.get('procLeft'), p)

    # ══════════ 4. 전장 파티 — 직업별 편성 검증 (리더 + 1동료 2인 편성) ══════════
    page.evaluate("window.__JIU3D__.setView('battle')"); page.wait_for_timeout(400)
    party_res = []
    for i, (g, k) in enumerate([('epic', 'garent'), ('hidden', 'sword_saint_v4'), ('uncommon', 'magic03_m'), ('uncommon', 'magic05_m_mage')]):
        c = page.evaluate("p => window.__JIU3D__.debugMakeComp(p[0], p[1])", [g, k])
        page.evaluate("ids => window.__JIU3D__.debugSetParty(ids)", [c['id']])
        page.wait_for_timeout(2100)
        vw = page.evaluate("window.__JIU3D__.v562()")['weapons']
        me = next((w for w in vw if w['key'] == k), None)
        se = next((w for w in vw if w['key'] == 'seiren'), None)
        party_res.append({'key': k, 'comp': me, 'seiren': se})
        if i == 0:
            R['data']['partyWeapons'] = vw
            page.screenshot(path=f'{RAW}/a_party_weapons_1280.png')
    R['data']['partyLoop'] = party_res
    ok('A19 전장 파티 4직업 순환(가렌트·검성·궁수·법사) — 편성 시마다 GLB 무기 count·parts ≥ 1 (sword·odachi·bow·staff)', len(party_res) == 4 and all(p['comp'] and p['comp']['count'] >= 1 and p['comp']['parts'] >= p['comp']['count'] for p in party_res) and [p['comp']['kind'] for p in party_res] == ['sword', 'odachi', 'bow', 'staff'],
       [(p['key'], p['comp'] and (p['comp']['kind'], p['comp']['count'], p['comp']['parts'], p['comp']['bones'])) for p in party_res])
    ok('A20 리더 세이렌 = 무기 부착 0 (원본 GLB 유지) · 전장 편성 유지', all(p['seiren'] and p['seiren']['count'] == 0 for p in party_res), [p['seiren'] for p in party_res][:1])

    # ══════════ 5. 소환 성물(알) 스포 방지 ══════════
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugSummonCine('epic', '스포테스트', 'garent')")
    page.wait_for_timeout(500)
    sp1 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
    page.screenshot(path=f'{RAW}/a_spoiler_video_1280.png')
    ok('A21 소환 성물 영상 단계 — 상단 등급/이름 display:none 완전 숨김 (#60703~#60708)', sp1['active'] and sp1['phase'] == 'video' and not sp1['stage'] and sp1['gradeDisplay'] == 'none' and not sp1['gradeVisible'] and sp1['videoDisplay'] == 'block', sp1)
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(1000)
    sp2 = page.evaluate("window.__JIU3D__.summonSpoilerInfo()")
    page.screenshot(path=f'{RAW}/a_spoiler_stage_1280.png')
    ok('A22 대성당 stage — 알이 깨지고 등급/이름 공개 (display:block · visible · 영상 숨김)', sp2['phase'] == 'stage' and sp2['stage'] and sp2['gradeDisplay'] == 'block' and sp2['gradeVisible'] and sp2['gradeText'] == '영웅' and sp2['subText'] == '가렌트' and sp2['videoDisplay'] == 'none' and float(sp2['gradeOpacity']) > 0.9, sp2)
    page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(300)

    # ══════════ 6. 10연차 대성당 — GLB 무기 6종 전부 표시 + 자연 Idle ══════════
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    cl = page.evaluate("window.__JIU3D__.debugSummonCineList()")
    page.wait_for_timeout(300)
    page.evaluate("window.__JIU3D__.debugSummonStage()")
    page.wait_for_timeout(4400)
    stg = page.evaluate("window.__JIU3D__.summonStageV565()")
    R['data']['cathedral'] = {'keys': cl['keys'], 'grades': cl['grades'], 'actors': [{'key': a['key'], 'weapons': a['weapons'], 'lp': a['lp']} for a in stg['actors']], 'rune': stg['rune'], 'rings': stg['rings'], 'count': stg['count']}
    page.screenshot(path=f'{RAW}/a_cathedral_10_1280.png')
    actor_ws = [a['weapons'] for a in stg['actors']]
    all_vis = all(w['visible'] for ws in actor_ws for w in ws)
    kinds_on_stage = sorted(set(w['kind'] for ws in actor_ws for w in ws))
    n_w = sum(len(ws) for ws in actor_ws)
    ok('A23 10연차 대성당 — 10명 전원 GLB 무기 (12자루 · sword/odachi/spear/dual/bow/staff 6종 · 숨김 0)', stg['count'] == 10 and n_w == 12 and all_vis and kinds_on_stage == ['bow', 'odachi', 'spear', 'staff', 'sword', 'dual'][:0] + sorted(['bow', 'dual', 'odachi', 'spear', 'staff', 'sword']) and all(len(ws) >= 1 for ws in actor_ws),
       {'nActors': stg['count'], 'nWeapons': n_w, 'kinds': kinds_on_stage, 'allVisible': all_vis})
    nat_ok = all(a['lp'] and abs(a['lp']['lAx']) <= 0.1 and abs(a['lp']['rAx']) <= 0.1 and a['lp']['lAz'] <= -0.70 and a['lp']['rAz'] >= 0.70 for a in stg['actors'])
    ok('A24 대성당 10명 전원 자연 Idle (팔 내림 · 미세 호흡) 유지', nat_ok, [a['lp'] for a in stg['actors'][:2]])
    ok('A25 대성당 황금 룬 1겹(#ffe9a8 · map) · 흰 링 0', stg['rings'] == 0 and stg['rune'] and stg['rune']['visible'] and stg['rune']['map'] and stg['rune']['color'] == '#ffe9a8', stg['rune'])
    page.evaluate("window.__JIU3D__.debugSummonEnd()"); page.wait_for_timeout(300)

    # ══════════ 7. 소환 결과 카드 5열×2줄 + 1:1 초상화 ══════════
    page.evaluate("window.__JIU3D__.debugCloseAll()")
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')"); page.wait_for_timeout(400)
    pr = page.evaluate("window.__JIU3D__.debugPull10()")
    page.wait_for_timeout(400)
    wait_cards_settled(page)
    page.wait_for_timeout(250)
    lay = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    pc = page.evaluate("window.__JIU3D__.pullCardsInfo()")
    R['data']['cards10'] = {'grades': pr['grades'], 'layout': {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'aspect', 'img', 'body', 'noScroll', 'allInsideBody', 'allOnScreen', 'gridInl', 'sheet', 'cardRects')},
                            'cards': pc['cards'][:10]}
    page.screenshot(path=f'{RAW}/a_cards_10_1280.png')
    ok('A26 10연차 결과 카드 10장 = 5열 × 2줄 배치', lay['n'] == 10 and lay['cols'] == 5 and lay['rows'] == 2 and lay['perRow'] == 5 and lay['multi'] is True, {k: lay[k] for k in ('n', 'cols', 'rows', 'perRow', 'gridInl')})
    ok('A27 초상화 1:1 비율 고정 — 카드 10장 전부 w≈h · img object-fit:cover · object-position:center top(50% 0%)',
       all(abs(r['w'] - r['h']) <= 1.5 for r in lay['cardRects']) and lay['img'] and lay['img']['tag'] == 'IMG' and lay['img']['objectFit'] == 'cover' and lay['img']['objectPosition'].replace(' ', '') in ('50%0%', 'center top') and lay['img']['naturalW'] > 0
       and all(c.get('img') and c['img']['fit'] == 'cover' and c['img']['pos'].replace(' ', '') in ('50%0%', 'center top') and c['img']['src'].startswith('assets/portraits/') for c in pc['cards']),
       {'aspect': lay['aspect'], 'img': lay['img'], 'card0': lay['firstCard']})
    ok('A28 10장 한 화면 무스크롤 (sheetBody scrollH≤clientH · 카드 전부 body/화면 안)', lay['noScroll'] and lay['allInsideBody'] and lay['allOnScreen'], lay['body'])
    ok('A29 카드 내용 — 등급 배지·이름·직업·키·성향 + 등급 테두리 · 희귀+ 플래시', all(c['badge'] and c['name'] and c['meta'] and 'cm' in (c['meta'] or '') and c['trait'] and c['shot'] for c in pc['cards'])
       and sum(1 for c in pc['cards'] if c['flash']) == sum(1 for c in pc['cards'] if c['grade'] in ('rare', 'epic', 'legend', 'hidden')), [(c['grade'], c['flash']) for c in pc['cards']][:6])
    # 1회 소환 카드
    page.evaluate("window.__JIU3D__.debugPull1('epic', 'garent')"); page.wait_for_timeout(300); wait_cards_settled(page); page.wait_for_timeout(200)
    lay1 = page.evaluate("window.__JIU3D__.pullLayoutInfo()")
    page.screenshot(path=f'{RAW}/a_card_1_1280.png')
    ok('A30 1회 소환 카드 — 1:1 · ≤300px · 화면 안 · 무스크롤', lay1['n'] == 1 and lay1['aspect'] == 1 and lay1['firstCard']['w'] <= 301 and lay1['noScroll'] and lay1['allOnScreen'], {k: lay1[k] for k in ('n', 'aspect', 'firstCard', 'noScroll', 'allOnScreen')})
    page.evaluate("window.__JIU3D__.closeSheet()"); page.wait_for_timeout(250)

    # ══════════ 8. 지휘 — 태그/칩 ON/OFF 그리드 ══════════
    page.evaluate("window.__JIU3D__.debugCmdResetOnboard(); window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(500)
    c0 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    page.screenshot(path=f'{RAW}/a_cmd_onboard_1280.png')
    ok('A31 지휘 첫 출발 세팅(onboard) — 태그 칩 1줄 + 추천 사냥터 문구 · 무스크롤', c0['open'] and c0['onboard'] and c0['body']['noScrollY'] and c0['body']['noScrollX'] and c0['allInsideScreen'] and '추천 사냥터' in c0['text'], {k: c0[k] for k in ('open', 'onboard', 'cols', 'chips', 'body', 'allInsideScreen')})
    page.evaluate("document.querySelector('#ccBody [data-cc=\"ob-apply\"]').click()"); page.wait_for_timeout(900)
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.cmdOpen()"); page.wait_for_timeout(450)
    c1 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    R['data']['cmd1280'] = {k: c1[k] for k in ('open', 'sheet', 'body', 'cols', 'groups', 'chips', 'on', 'offSel', 'onGold', 'onEmerald', 'onByKind', 'delegate', 'onboard', 'allInsideScreen')}
    R['data']['cmd1280Style'] = {'onSample': c1['onSample'], 'onEmSample': c1['onEmSample'], 'offSample': c1['offSample'], 'offSelSample': c1['offSelSample']}
    page.screenshot(path=f'{RAW}/a_cmd_1280.png')
    ok('A32 지휘 전체 태그 칩 그리드 — 2열 · 18그룹 · 76칩 · 한 화면 무스크롤 (#60770 #60775 #60779)', c1['open'] and not c1['onboard'] and c1['cols'] == 2 and c1['groups'] >= 17 and c1['chips'] >= 70 and c1['body']['noScrollY'] and c1['body']['noScrollX'] and c1['allInsideScreen'] and c1['delegate'], {k: c1[k] for k in ('cols', 'groups', 'chips', 'body', 'allInsideScreen')})
    ok('A33 모든 설정 그룹 = 정확히 1개 선택 ON (16종) · 구식 긴 문단 카드(.cc-sec/.cc-sub) 0', len(c1['onByKind']) == 16 and all(v2 == 1 for v2 in c1['onByKind'].values()) and c1['subCount'] == 0, c1['onByKind'])
    on0 = c1['onSample'][0]; em0 = (c1['onEmSample'] or [{}])[0]; off0 = c1['offSample'][0]; offs = (c1['offSelSample'] or [{}])[0]
    ok('A34 ON(황금) = 금빛 테두리·발광 불 · ON(에메랄드) = 초록 불 · OFF = 어두운 회색(불 꺼짐)',
       '242, 206, 110' in on0.get('border', '') and '242, 206, 110' in on0.get('shadow', '') and on0.get('dotBg') == 'rgb(255, 224, 138)'
       and ('95, 224, 168' in em0.get('shadow', '') or '127, 240, 192' in em0.get('border', '')) and em0.get('dotBg') == 'rgb(143, 245, 214)'
       and off0.get('shadow') == 'none' and off0.get('bg') == 'rgb(17, 22, 27)' and off0.get('dotBg') == 'rgb(58, 68, 76)'
       and offs.get('cls', '').find('off-sel') >= 0 and '74, 84, 92' in offs.get('border', ''),
       {'gold': on0, 'em': em0, 'off': off0, 'offSel': offs})
    ok('A35 ON/OFF 카운트 — 황금 17(선택 14 + 재사냥 자동 3) · 에메랄드 3(위임·동료위험·물약보급) · OFF표시 3', c1['onGold'] == 17 and c1['onEmerald'] == 3 and c1['offSel'] == 3, {'gold': c1['onGold'], 'em': c1['onEmerald'], 'offSel': c1['offSel']})

    # 상호작용 — 칩 탭으로 지시 변경 (황금 불 이동)
    def chip(kind, val):
        return page.evaluate("p => { const b = document.querySelector('#ccBody [data-kind=\"' + p[0] + '\"][data-val=\"' + p[1] + '\"]'); if (!b) return null; b.click(); return true; }", [kind, str(val)])
    chip('zoneLvMargin', '0'); page.wait_for_timeout(300)
    i1 = page.evaluate("window.__JIU3D__.v563().cmd")
    zl = page.evaluate("(()=>{ const a=document.querySelector('#ccBody [data-kind=\"zoneLvMargin\"][data-val=\"0\"]'), b=document.querySelector('#ccBody [data-kind=\"zoneLvMargin\"][data-val=\"auto\"]'); const ca=getComputedStyle(a), cb=getComputedStyle(b); return { onHasOn: a.classList.contains('on'), autoHasOn: b.classList.contains('on'), onShadow: ca.boxShadow.slice(0,60), autoShadow: cb.boxShadow.slice(0,60), autoBorder: cb.borderColor }; })()")
    ok('A36 칩 탭 → 권장 레벨 0 선택 (불 이동 · OFF는 회색 · 정책 반영 · 성향 반응 대사)', i1['policy']['zoneLvMargin'] == 0 and zl['onHasOn'] and not zl['autoHasOn'] and '242, 206, 110' in zl['onShadow'] and zl['autoShadow'] == 'none' and i1['lastReaction'] and '명령 접수' in i1['lastReaction'].get('text', ''), {'policy': i1['policy']['zoneLvMargin'], 'zl': zl, 'reaction': i1['lastReaction']})
    page.evaluate("document.querySelector('#ccBody [data-cc=\"delegate-trait\"]').click()"); page.wait_for_timeout(300)
    i2 = page.evaluate("window.__JIU3D__.v563().cmd")
    ok('A37 [성향대로] 위임 칩 → 권장 레벨·상위 물약 auto 복귀 (에메랄드 불)', i2['policy']['zoneLvMargin'] == 'auto' and i2['policy']['zoneMinPotions'] == 'auto' and i2['lastDelegate'] and i2['lastDelegate'].get('ok') is True, i2['lastDelegate'])
    chip('compRetreat', 'false'); page.wait_for_timeout(300)
    i3 = page.evaluate("window.__JIU3D__.v563().cmd")
    cr = page.evaluate("(()=>{ const on=document.querySelector('#ccBody [data-kind=\"compRetreat\"][data-val=\"true\"]'), off=document.querySelector('#ccBody [data-kind=\"compRetreat\"][data-val=\"false\"]'); return { onCls: on.className, offCls: off.className, offShadow: getComputedStyle(off).boxShadow.slice(0,60), offBorder: getComputedStyle(off).borderColor, offBg: getComputedStyle(off).backgroundColor }; })()")
    ok('A38 ON/OFF 토글 칩 — 동료 위험 귀환 OFF 탭 → ON 불 꺼짐 · OFF 어두운 회색 선택', i3['policy']['compRetreat'] is False and 'on' not in cr['onCls'].split() and 'off-sel' in cr['offCls'] and '74, 84, 92' in cr['offBorder'], {'policy': i3['policy']['compRetreat'], 'cr': cr})
    chip('compRetreat', 'true'); page.wait_for_timeout(250)
    i3b = page.evaluate("window.__JIU3D__.v563().cmd")
    ok('A39 동료 위험 귀환 ON 다시 탭 → 에메랄드 불 ON 복귀', i3b['policy']['compRetreat'] is True, i3b['policy']['compRetreat'])
    page.evaluate("document.querySelector('#ccBody [data-cc=\"rehunt-off\"][data-slot=\"1\"]').click()"); page.wait_for_timeout(300)
    rh1 = page.evaluate("({ on: window.__JIU3D__.v55().cmd.rehunt.slots['1'].on })")
    page.evaluate("document.querySelector('#ccBody [data-cc=\"rehunt-on\"][data-slot=\"1\"]').click()"); page.wait_for_timeout(300)
    i4 = page.evaluate("window.__JIU3D__.v55().cmd")
    ok('A40 자동 재사냥 슬롯 — OFF 탭(1번) → ON 복귀 동작 (data-cc 경로 보존)', rh1.get('on') is False and i4['rehunt']['slots']['1']['on'] is True, {'off': rh1, 'back': i4['rehunt']['slots']['1']['on']})
    chip('partyFormation', 'narrow'); page.wait_for_timeout(300)
    i5 = page.evaluate("window.__JIU3D__.v563().cmd")
    ok('A41 파티 범위 좁은 범위 선택 → policy.partyFormation=narrow', i5['policy']['partyFormation'] == 'narrow', i5['policy']['partyFormation'])
    c2 = page.evaluate("window.__JIU3D__.commandPanelInfo()")
    ok('A42 상호작용 후에도 한 화면 무스크롤 유지', c2['body']['noScrollY'] and c2['body']['noScrollX'] and c2['allInsideScreen'], c2['body'])
    page.screenshot(path=f'{RAW}/a_cmd_after_clicks_1280.png')
    page.evaluate("window.__JIU3D__.cmdClose()"); page.wait_for_timeout(250)

    # ══════════ 9. 최종 에러 ══════════
    vf = page.evaluate("window.__JIU3D__.v566()")
    R['data']['final'] = {k: vf[k] for k in ('errN', 'errs', 'loopErrN', 'emojiBody', 'pending', 'saveKeys')}
    ok('A43 최종 — window error 0 · pageerror 0 · console error 0 · 404 0 · 이모지 0 · pending 0', vf['errN'] == 0 and vf['loopErrN'] == 0 and len(errs) == 0 and len(bad) == 0 and vf['emojiBody'] == 0 and vf['pending'] == 0, {'errN': vf['errN'], 'errs': vf['errs'], 'pageerrs': errs[:3], 'bad': bad[:3], 'emoji': vf['emojiBody']})
    b.close()

R['passN'] = sum(1 for x in R['checks'].values() if x['ok']); R['total'] = len(R['checks'])
R['allPass'] = R['passN'] == R['total']
json.dump(R, open(f'{OUT}/verify_a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('A RESULT', R['passN'], '/', R['total'], 'FAILS', [k for k, x in R['checks'].items() if not x['ok']])
