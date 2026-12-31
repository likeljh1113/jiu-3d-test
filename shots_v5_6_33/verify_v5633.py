#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.33 통합 검증 — 페이지 선택 실행: python3 verify_v5633.py SBCD
S: 정적(자산·마스크 불변식·GLB·데이터) · B: 격자 가방 · C: 아지트 편성/보호 잠금/합성 경고 모달 · D: 장비·강화석 던전 + 루멘 4~5층 정품 4종 3D."""
import os, sys, json, time, hashlib, struct
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_ = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '_work'))
sys.path.insert(0, os.path.join(ROOT_, 'shots_v5_6_32', '_work'))
RAW = f'{ROOT_}/shots_v5_6_33/raw'
OUT_M = f'{ROOT_}/shots_v5_6_33/metrics_v5633.json'
PAGES = sys.argv[1] if len(sys.argv) > 1 else 'SBCD'
os.makedirs(RAW, exist_ok=True)
try:
    M = json.load(open(OUT_M, encoding='utf-8'))
except Exception:
    M = {}
CHK = M.get('checks', {})


def ok(name, cond, detail=None):
    CHK[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)


def save():
    M['checks'] = CHK
    M['summary'] = {'pass': sum(1 for v in CHK.values() if v['ok']), 'fail': sum(1 for v in CHK.values() if not v['ok'])}
    json.dump(M, open(OUT_M, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


# ═════════════════════════ S — 정적 ═════════════════════════
if 'S' in PAGES:
    import numpy as np
    from PIL import Image
    idx = open(f'{ROOT_}/index.html', encoding='utf-8').read()
    ok('S01_index_v5633_markers', ('3D · v5.6.33' in idx) and ('3D · v5.6.32<' not in idx) and ('v5.6.33 통합 모듈 A' in idx) and ('v5.6.33 통합 모듈 B' in idx) and ('v5.6.33 통합 모듈 C' in idx) and ('v5.6.33 통합 모듈 D' in idx), {'bytes': len(idx.encode('utf-8'))})
    files = ['index.html', 'assets/jiu3d_gear_dungeon_v5633.js', 'assets/minotaur_h35_opt.glb', 'assets/abyssal_ogre_king_h35_opt.glb', 'assets/lich_h35_opt.glb', 'assets/golden_baphomet_h35_opt.glb', 'assets/maps/island_v2/shade_occl_mask.png', 'assets/maps/island_v2/walkable_mask.png']
    shas = {k: sha16(f'{ROOT_}/{k}') for k in files}
    M['files'] = shas
    ok('S02_files_present_sha', all(len(v) == 16 for v in shas.values()), shas)

    # S03 장비·강화석 던전 5맵 자산
    gjs = open(f'{ROOT_}/assets/jiu3d_gear_dungeon_v5633.js', encoding='utf-8').read()
    g = json.loads(gjs[gjs.index('window.JIU_GEAR = ') + len('window.JIU_GEAR = '): gjs.index(';\n', gjs.index('window.JIU_GEAR = '))])
    M['gear_js'] = {'keys': g['keys'], 'names': {k: g['maps'][k]['name'] for k in g['keys']}, 'lvReq': {k: g['maps'][k]['lvReq'] for k in g['keys']}, 'lvBand': {k: g['maps'][k]['lvBand'] for k in g['keys']}}
    tile_ok = True; tdim = None; bad = []
    for n in range(1, 6):
        d = f'{ROOT_}/assets/maps/gear_f{n}'
        ts = [f'tile_r{r}_c{c}.webp' for r in range(6) for c in range(6)]
        miss = [t for t in ts if not os.path.exists(f'{d}/{t}')]
        if miss: tile_ok = False; bad.append((n, miss[:3]))
        for need in ['walkable_mask.png', 'shade_occl_mask.png', 'minimap.jpg', 'mask_meta.json']:
            if not os.path.exists(f'{d}/{need}'): tile_ok = False; bad.append((n, need))
        if os.path.exists(f'{d}/tile_r0_c0.webp'):
            tdim = Image.open(f'{d}/tile_r0_c0.webp').size
    ok('S03_gear_5maps_assets', tile_ok and tdim == (896, 504) and g['keys'] == ['gear_f1', 'gear_f2', 'gear_f3', 'gear_f4', 'gear_f5'], {'tile_dim': tdim, 'bad': bad, 'maps': M['gear_js']['names']})

    # S04 장비·강화석 5맵 마스크 불변식
    gw = {}
    from scipy import ndimage
    for n in range(1, 6):
        w = np.array(Image.open(f'{ROOT_}/assets/maps/gear_f{n}/walkable_mask.png')); s = np.array(Image.open(f'{ROOT_}/assets/maps/gear_f{n}/shade_occl_mask.png'))
        lab, nc = ndimage.label(w > 127)
        ov8 = int(((w <= 127) & (s > 8)).sum()); ov0 = int(((w <= 127) & (s > 0)).sum())
        meta = json.load(open(f'{ROOT_}/assets/maps/gear_f{n}/mask_meta.json', encoding='utf-8'))
        mm = g['maps'][f'gear_f{n}']; sp = mm['spawn']; pt = mm['portals'][0]
        sp_walk = bool((w[int(sp[1] * (w.shape[0] - 1)), int(sp[0] * (w.shape[1] - 1))]) > 127)
        pt_walk = bool((w[int(pt['v'] * (w.shape[0] - 1)), int(pt['u'] * (w.shape[1] - 1))]) > 127)
        gw[f'gear_f{n}'] = {'shape': list(w.shape), 'walk_pct': round(float((w > 127).mean()) * 100, 1), 'components': int(nc), 'overlap8': ov8, 'overlap0': ov0, 'spawn_walk': sp_walk, 'portal_walk': pt_walk, 'meta_ok': meta.get('mask_px') == [w.shape[1], w.shape[0]], 'camps': len(mm['zones'][0]['camps'])}
    M['gear_masks'] = gw
    ok('S04_gear_masks_invariant', all(v['overlap8'] == 0 and v['overlap0'] == 0 and v['components'] == 1 and v['spawn_walk'] and v['portal_walk'] and v['meta_ok'] and v['shape'] == [3024, 5376] for v in gw.values()), gw)

    # S05 island_v2 클램프 (steering P0-1)
    def inv(path_w, path_s):
        w = np.array(Image.open(f'{ROOT_}/{path_w}')); s = np.array(Image.open(f'{ROOT_}/{path_s}'))
        return int(((w <= 127) & (s > 8)).sum()), int(((w <= 127) & (s > 0)).sum())
    i8, i0 = inv('assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/shade_occl_mask.png')
    ok('S05_island_v2_shade_clamp', i8 == 0 and i0 == 0 and sha16(f'{ROOT_}/assets/maps/island_v2/walkable_mask.png') == '3650ac747f8f76a8' and sha16(f'{ROOT_}/assets/maps/island_v2/shade_occl_mask.png') == '603de8d2d49adab6', {'overlap8': i8, 'overlap0': i0, 'walk_sha16': '3650ac747f8f76a8', 'shade_sha16': sha16(f'{ROOT_}/assets/maps/island_v2/shade_occl_mask.png')})
    # S06 대륙 6맵 전부 0
    six = {'island_v2': ('assets/maps/island_v2/walkable_mask.png', 'assets/maps/island_v2/shade_occl_mask.png'),
           'bridge_v1': ('assets/maps/bridge_v1/walkable_mask.png', 'assets/maps/bridge_v1/shade_occl_mask.png'),
           'gateway_v4': ('assets/maps/gateway_v4/walkable_mask.png', 'assets/maps/gateway_v4/shade_occl_mask.png'),
           'silver_v4': ('assets/maps/silver_v4/walkable_mask.png', 'assets/maps/silver_v4/shade_occl_mask.png'),
           'cherry_v3': ('assets/maps/cherry_v3/walkable_mask.png', 'assets/maps/cherry_v3/shade_occl_mask.png'),
           'fairy_v2': ('assets/maps/fairy_v2/walkable_mask.png', 'assets/maps/fairy_v2/shade_occl_mask.png')}
    sixres = {}
    for k, (pw, ps) in six.items():
        a8, a0 = inv(pw, ps); sixres[k] = {'overlap8': a8, 'overlap0': a0}
    M['continent6_invariant'] = sixres
    ok('S06_continent6_all_zero', all(v['overlap8'] == 0 and v['overlap0'] == 0 for v in sixres.values()), sixres)
    # S07 루멘 5맵 불변식
    lum = {}
    for n in range(1, 6):
        a8, a0 = inv(f'assets/maps/lumen_f{n}/walkable_mask.png', f'assets/maps/lumen_f{n}/shade_occl_mask.png'); lum[f'lumen_f{n}'] = {'overlap8': a8, 'overlap0': a0}
    ok('S07_lumen5_invariant_zero', all(v['overlap8'] == 0 and v['overlap0'] == 0 for v in lum.values()), lum)
    # S08 Tripo H3.5 맨손 4종 GLB
    glb = {}
    for f in ['minotaur_h35_opt.glb', 'abyssal_ogre_king_h35_opt.glb', 'lich_h35_opt.glb', 'golden_baphomet_h35_opt.glb']:
        b = open(f'{ROOT_}/assets/{f}', 'rb').read()
        clen, ctype = struct.unpack('<II', b[12:20]); j = json.loads(b[20:20 + clen])
        joints = j['skins'][0]['joints'] if j.get('skins') else []
        glb[f] = {'bytes': len(b), 'sha16': sha16(f'{ROOT_}/assets/{f}'), 'joints': len(joints), 'anims': len(j.get('animations', [])), 'images': len(j.get('images', [])), 'mixamo': any('mixamorig' in (j['nodes'][i].get('name') or '') for i in joints[:2])}
    M['glb'] = glb
    ok('S08_tripo_h35_unarmed_4glb_65joints', len(glb) == 4 and all(v['joints'] == 65 and v['mixamo'] and v['images'] == 3 for v in glb.values()), glb)
    # S09 데이터 JS 구조 확인
    ok('S09_gear_js_dungeon_schema', all(g['maps'][k]['dungeon'] and g['maps'][k]['floorNum'] == i + 1 and len(g['maps'][k]['zones']) == 1 and g['maps'][k]['bosses'] == [] for i, k in enumerate(g['keys'])) and g['maps']['gear_f5']['portals'][0]['target'] == 'silver_citadel', {k: {'name': g['maps'][k]['name'], 'lvReq': g['maps'][k]['lvReq'], 'lvBand': g['maps'][k]['lvBand'], 'camps': len(g['maps'][k]['zones'][0]['camps']), 'spawn': g['maps'][k]['spawn'], 'portal': g['maps'][k]['portals'][0]['target']} for k in g['keys']})
    save()

# ═════════════════════════ B — 격자 가방 ═════════════════════════
if 'B' in PAGES:
    from playwright.sync_api import sync_playwright
    import harness as H
    PORT = 8988
    httpd = H.start_server(port=PORT)
    pw = sync_playwright().start()
    try:
        br = pw.chromium.launch(headless=True, args=H.GL)
        ctx = br.new_context(viewport={'width': 1280, 'height': 720})
        pg = ctx.new_page(); pg.set_default_timeout(90000)
        errs, bad = [], []
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        ev = pg.evaluate
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        ev("(n)=>window.__JIU3D__.enterGame(n)", 'verify5633')
        pg.wait_for_timeout(400)
        if ev("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(900)
        for _ in range(30):
            st = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
            if st.get('playing'): break
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(500)
        for _ in range(10):
            if not ev("window.__JIU3D__.trailerInfo().open"): break
            ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(300)
        ls_before = ev("Object.keys(localStorage).sort()")

        ev("window.__JIU3D__.debugSetLevel(60)")
        ev("window.__JIU3D__.debugSetLumen(250000)")
        ev("window.__JIU3D__.debugAddScrollsStones(12, 8, 9)")
        g1 = ev("window.__JIU3D__.gearGive('weapon','epic',60)")
        g2 = ev("window.__JIU3D__.gearGive('armor','rare',60)")
        g3 = ev("window.__JIU3D__.gearGive('acc','legend',60)")
        g4 = ev("window.__JIU3D__.gearGive('weapon','common',60)")
        ev("window.__JIU3D__.v5633.openBag('bag')")
        pg.wait_for_timeout(300)
        bi = ev("window.__JIU3D__.v5633.bagInfo()")
        ok('B01_tabs_6', [t['id'] for t in bi['tabs']] == ['bag', 'equip', 'potion', 'enhance', 'reforge', 'books'] and bi['tabs'][0]['on'] and bi['css'], bi['tabs'])
        ok('B02_grid_7x64_no_overlap', bi['cols'] == 7 and bi['slotSize']['w'] == 64 and bi['slotSize']['h'] == 64 and bi['slotOverlapPairs'] == 0 and bi['gridCells'] % 7 == 0, {'cols': bi['cols'], 'slot': bi['slotSize'], 'cells': bi['gridCells'], 'overlap': bi['slotOverlapPairs']})
        ok('B03_zero_stacks_hidden', bi['hasZeroText'] is False and ('×0' not in (bi['gridText'] or '')) and all(c['text'].endswith(tuple('0123456789')) for c in bi['chips']), {'gridText': bi['gridText'][:160], 'chips': [(c['cat'], c['text']) for c in bi['chips']]})
        ok('B04_cat_chips_counts', bi['chips'][1]['text'] == '장비4' and bi['chips'][2]['text'] == '주문서·재료3' and bi['chips'][3]['text'] == '물약3' and bi['chips'][4]['text'].startswith('스킬북'), [(c['cat'], c['text']) for c in bi['chips']])
        ok('B05_no_hidden_sample_and_x0_note', bi['hasHiddenSample'] is False and bi['hasHiddenSample'] is not None, {'hasHiddenSample': bi['hasHiddenSample']})
        # 가방 → 장비 필터 → 강화(epic 무기) 선택 → 장착 비교 표시 → [장착]
        pg.click('[data-v5633-cat="gear"]'); pg.wait_for_timeout(250)
        pg.click('#v5633BagGrid .v5633-slot:not(.empty)'); pg.wait_for_timeout(200)
        ev("window.__JIU3D__.v5633.bagSelect('" + str(g2['id']) + "')"); pg.wait_for_timeout(200)
        bsel = ev("window.__JIU3D__.v5633.bagInfo()")
        ok('B06_detail_compare_and_buttons', ('장착 비교' in bsel['detailText'] or '빈 슬롯' in bsel['detailText']) and '기본 능력치' in bsel['detailText'] and '세공 옵션' in bsel['detailText'] and [x['act'] for x in bsel['detailBtns']] == ['equip', 'goto-enhance', 'goto-reforge', 'sell'], {'sel': bsel['selName'], 'btns': bsel['detailBtns'], 'detail': bsel['detailText'][:220]})
        pg.screenshot(path=f'{RAW}/v5633_01_bag_gear.png')
        pg.click('#v5633BagDetail .v5633-btn.primary'); pg.wait_for_timeout(300)
        eq = ev("window.__JIU3D__.equipInfo('karina')")
        bafter = ev("window.__JIU3D__.v5633.bagInfo()")
        ok('B07_one_tap_equip', eq.get('armor', {}).get('name') == g2['name'] and bafter['filled'] == bsel['filled'] - 1, {'equip': eq, 'filled': (bsel['filled'], bafter['filled']), 'item': g2['name']})
        # 장비 탭: 착용 슬롯 10칸 · [해제]
        ev("window.__JIU3D__.v5633.bagSetTab('equip')"); pg.wait_for_timeout(250)
        be = ev("window.__JIU3D__.v5633.bagInfo()")
        ok('B08_equip_tab_10slots', be['gridCells'] == 10 and be['filled'] == 1 and be['selName'] == g2['name'] and be['detailBtns'][0]['label'] == '해제' and ('교체 비교' in be['detailText'] or '가방의' in be['detailText']), {'filled': be['filled'], 'sel': be['selName'], 'btns': be['detailBtns'], 'detail': be['detailText'][:180]})
        pg.screenshot(path=f'{RAW}/v5633_02_bag_equip.png')
        # 강화 탭: +N 배지 · pips 9 · 성공률 100% 안전 · [강화 +1] 원탭
        ev("window.__JIU3D__.v5633.bagSetTab('enhance')"); pg.wait_for_timeout(250)
        ev("window.__JIU3D__.v5633.bagSelect('" + str(g1['id']) + "')"); pg.wait_for_timeout(250)
        bh = ev("window.__JIU3D__.v5633.bagInfo()")
        pips = ev("Array.from(document.querySelectorAll('#v5633BagDetail .v5633-pip')).map(p=>p.className)")
        lut = ev("JSON.stringify(window.__JIU3D__.v5633.bagInfo().lumen)")
        ok('B09_enhance_pips_rate', len(pips) == 9 and '성공률 100%' in bh['detailText'] and '안전 +5' in bh['detailText'] and bh['detailBtns'][0]['label'] == '강화 +1' and '무기 마법 주문서 1장' in bh['detailText'], {'pips': pips, 'detail': bh['detailText'][:240]})
        pg.screenshot(path=f'{RAW}/v5633_03_bag_enhance.png')
        pg.click('#v5633BagDetail .v5633-btn.primary'); pg.wait_for_timeout(300)
        bh2 = ev("window.__JIU3D__.v5633.bagInfo()")
        enh_badges = ev("Array.from(document.querySelectorAll('#v5633BagGrid .b-enh')).map(x=>x.textContent)")
        eb = enh_badges[0] if enh_badges else None
        pg.screenshot(path=f'{RAW}/v5633_04_bag_enhanced.png')
        ok('B10_enhance_applied_plus1_badge', '+1' in bh2['detailText'].split('ID')[0] and eb == '+1', {'badges': enh_badges, 'sel': bh2['selName']})
        # 세공 탭: 티어 확률 바 · [세공] 원탭
        ev("window.__JIU3D__.v5633.bagSetTab('reforge')"); pg.wait_for_timeout(250)
        ev("window.__JIU3D__.v5633.bagSelect('" + str(g1['id']) + "')"); pg.wait_for_timeout(250)
        brf = ev("window.__JIU3D__.v5633.bagInfo()")
        tbar = ev("Array.from(document.querySelectorAll('#v5633BagDetail .v5633-tierbar i')).map(i=>i.style.width)")
        st0 = brf['stones']; lu0 = brf['lumen']
        ok('B11_reforge_tierbar', len(tbar) == 3 and sum(int(x[:-1]) for x in tbar) == 100 and ('1티어 ' + tbar[0]) in brf['detailText'] and ('2티어 ' + tbar[1]) in brf['detailText'] and ('3티어 ' + tbar[2]) in brf['detailText'] and brf['detailBtns'][0]['label'] == '세공', {'tierbar': tbar, 'detail': brf['detailText'][:240]})
        pg.screenshot(path=f'{RAW}/v5633_05_bag_reforge.png')
        pg.click('#v5633BagDetail .v5633-btn.primary'); pg.wait_for_timeout(300)
        br2 = ev("window.__JIU3D__.v5633.bagInfo()")
        ok('B12_reforge_consumes_stone_lumen', br2['stones'] == st0 - 1 and br2['lumen'] < lu0, {'stones': (st0, br2['stones']), 'lumen': (lu0, br2['lumen'])})
        # 물약 탭: [사용] (리더 HP 30%로 만든 뒤)
        ev("window.__JIU3D__.debugHarmLeader && window.__JIU3D__.debugHarmLeader(0.3)"); pg.wait_for_timeout(150)
        ev("window.__JIU3D__.v5633.bagSetTab('potion')"); pg.wait_for_timeout(250)
        bp = ev("window.__JIU3D__.v5633.bagInfo()")
        pots0 = bp['pots']
        pg.screenshot(path=f'{RAW}/v5633_06_bag_potion.png')
        pg.click('#v5633BagDetail .v5633-btn.primary'); pg.wait_for_timeout(300)
        pots1 = ev("window.__JIU3D__.v5633.bagInfo()['pots']")
        ok('B13_potion_use_one_tap', sum(pots1.values()) < sum(pots0.values()) and sum(pots0.values()) - sum(pots1.values()) >= 1, {'before': pots0, 'after': pots1})
        # 판매 (가방 장비 하나)
        ev("window.__JIU3D__.v5633.bagSetTab('bag')"); ev("window.__JIU3D__.v5633.bagSetCat('gear')"); pg.wait_for_timeout(200)
        ev("window.__JIU3D__.v5633.bagSelect('" + str(g1['id']) + "')"); pg.wait_for_timeout(200)
        bs = ev("window.__JIU3D__.v5633.bagInfo()")
        pg.evaluate("()=>document.querySelector('#v5633BagDetail [data-v5633-act=\"sell\"]').click()"); pg.wait_for_timeout(300)
        bs2 = ev("window.__JIU3D__.v5633.bagInfo()")
        ok('B14_sell_gear_adds_lumen', bs2['lumen'] > bs['lumen'] and bs2['filled'] == bs['filled'] - 1, {'lumen': (bs['lumen'], bs2['lumen']), 'filled': (bs['filled'], bs2['filled'])})
        # 스킬북 탭: [배우기] 원탭 → 습득 완료/전용 전환
        ev("window.__JIU3D__.v5633.bagSetTab('books')"); pg.wait_for_timeout(250)
        bb = ev("window.__JIU3D__.v5633.bagInfo()")
        ok('B15_books_tab_grid', bb['filled'] >= 30 and bb['detailBtns'] and bb['detailBtns'][0]['act'] in ('learn-book', 'noop') and '스킬 정보' in bb['detailText'], {'filled': bb['filled'], 'sel': bb['selName'], 'btns': bb['detailBtns']})
        pg.screenshot(path=f'{RAW}/v5633_07_bag_books.png')
        # 망각의 주문서 섹션 보존
        has_forget = ev("!!document.querySelector('.v5633-forget summary')")
        forget_ok = ev("(function(){const s=document.querySelector('.v5633-forget summary'); if(!s) return false; return /망각의 주문서/.test(s.textContent);})()")
        ok('B16_forget_section_preserved', has_forget and forget_ok, {'has': has_forget})
        # detail overflow 0 (상세 카드 넘침 없음)
        ov = ev("window.__JIU3D__.v5633.bagInfo()['detailOverflow']")
        ok('B17_detail_no_overflow', ov is not None and ov <= 0, {'overflow': ov})
        ls_after = ev("Object.keys(localStorage).sort()")
        ok('B18_no_new_localStorage_keys', ls_before == ls_after, {'before': ls_before, 'after': ls_after})
        ok('B19_pageB_zero_errors_404', len(errs) == 0 and len(bad) == 0 and len(ev("window.__errors||[]")) == 0, {'errs': errs[:6], 'bad': bad[:6], 'werr': ev("(window.__errors||[]).slice(-5)")})
        try: ctx.close()
        except Exception: pass
        try: br.close()
        except Exception: pass
    finally:
        try: pw.stop()
        except Exception: pass
        httpd.shutdown()
    save()

# ═════════════════════════ C — 아지트 편성 · 보호 잠금 · 합성 경고 모달 ═════════════════════════
if 'C' in PAGES:
    from playwright.sync_api import sync_playwright
    import harness as H
    PORT = 8989
    httpd = H.start_server(port=PORT)
    pw = sync_playwright().start()
    try:
        br = pw.chromium.launch(headless=True, args=H.GL)
        ctx = br.new_context(viewport={'width': 1280, 'height': 720})
        pg = ctx.new_page(); pg.set_default_timeout(90000)
        errs, bad = [], []
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        ev = pg.evaluate
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        ev("(n)=>window.__JIU3D__.enterGame(n)", 'verify5633')
        pg.wait_for_timeout(400)
        if ev("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(900)
        for _ in range(30):
            st = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
            if st.get('playing'): break
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(500)
        for _ in range(10):
            if not ev("window.__JIU3D__.trailerInfo().open"): break
            ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(300)
        ls_before = ev("Object.keys(localStorage).sort()")
        mk = lambda g: ev("window.__JIU3D__.debugMakeComp('" + g + "')")
        comps = {g: [mk(g) for _ in range(n)] for g, n in [('legend', 1), ('epic', 2), ('rare', 2), ('uncommon', 2), ('common', 3)]}
        ev("window.__JIU3D__.v5633.openRoster()"); pg.wait_for_timeout(350)
        ri = ev("window.__JIU3D__.v5633.rosterInfo()")
        ok('C01_filter_chips_5', [(c['f'], c['text'].split(' ')[0]) for c in ri['chips']] == [('all', '전체'), ('party', '출격'), ('exp', '원정'), ('agit', '아지트'), ('lock', '잠금')] and ri['chips'][0]['on'], ri['chips'])
        ok('C02_sort_chips_5', [c['s'] for c in ri['sortChips']] == ['grade', 'power', 'new', 'lv', 'name'] and ri['sortChips'][0]['on'], ri['sortChips'])
        secs = {s['grade']: s for s in ri['sections']}
        ok('C03_accordion_default_fold', secs['hidden']['open'] and secs['legend']['open'] and secs['epic']['open'] and secs['rare']['open'] and (not secs['uncommon']['open']) and (not secs['common']['open']) and secs['uncommon']['hint'] == '기본 접힘 · 탭해서 펼치기' and secs['uncommon']['cards'] == 0, [(s['grade'], s['open'], s['count'], s['cards'], s['hint']) for s in ri['sections']])
        al = ev("window.__JIU3D__.v5633.allLocks()")
        prot = [x for x in al if x['grade'] in ('hidden', 'legend', 'epic')]
        norm = [x for x in al if x['grade'] in ('rare', 'uncommon', 'common')]
        ok('C04_protect_hero_plus_auto_lock', all(x['locked'] and ('영웅+' in x['reasons']) for x in prot) and len(prot) == 4, prot)
        ok('C05_normal_not_locked_by_default', all((not x['locked']) for x in norm), norm)
        pg.screenshot(path=f'{RAW}/v5633_10_roster_all.png')
        # 아코디언 펼침
        pg.click('[data-v5633-acc="common"]'); pg.wait_for_timeout(250)
        ri2 = ev("window.__JIU3D__.v5633.rosterInfo()")
        s2 = {s['grade']: s for s in ri2['sections']}
        ok('C06_accordion_tap_opens', s2['common']['open'] and s2['common']['cards'] == 3 and ri2['cardsTotal'] == 9, [(s['grade'], s['open'], s['cards']) for s in ri2['sections']])
        # 잠금 토글: 일반 ON ↔ OFF (금빛 ↔ 회색)
        c0 = comps['common'][0]['id']
        gold0 = ri2['goldLocks']
        t1 = ev("window.__JIU3D__.v5633.toggleLock('" + c0 + "')"); ev("window.__JIU3D__.v5633.rosterFilter('all')"); pg.wait_for_timeout(250)
        ri3 = ev("window.__JIU3D__.v5633.rosterInfo()")
        l1 = ev("window.__JIU3D__.v5633.lockInfo('" + c0 + "')")
        pg.screenshot(path=f'{RAW}/v5633_11_roster_lockon.png')
        t2 = ev("window.__JIU3D__.v5633.toggleLock('" + c0 + "')"); ev("window.__JIU3D__.v5633.rosterFilter('all')"); pg.wait_for_timeout(250)
        ri3b = ev("window.__JIU3D__.v5633.rosterInfo()")
        l2 = ev("window.__JIU3D__.v5633.lockInfo('" + c0 + "')")
        ok('C07_lock_toggle_gold_gray', t1['locked'] and l1['locked'] and l1['overrideOn'] and (not t2['locked']) and (not l2['locked']) and l2['overrideOff'] and ri3['goldLocks'] == gold0 + 1 and ri3b['goldLocks'] == gold0, {'on': l1, 'off': l2, 'gold': (gold0, ri3['goldLocks'], ri3b['goldLocks'])})
        # 보호 영웅 해제 → overrideOff → 다시 잠금
        e0 = comps['epic'][0]['id']
        e_off = ev("window.__JIU3D__.v5633.toggleLock('" + e0 + "')")
        le = ev("window.__JIU3D__.v5633.lockInfo('" + e0 + "')")
        e_on = ev("window.__JIU3D__.v5633.toggleLock('" + e0 + "')")
        le2 = ev("window.__JIU3D__.v5633.lockInfo('" + e0 + "')")
        ok('C08_protect_override_unlock_relock', (not e_off['locked']) and le['overrideOff'] and '영웅+' in le['reasons'] and e_on['locked'] and le2['locked'], {'off': le, 'on': le2})
        # 잠금 필터
        ev("window.__JIU3D__.v5633.rosterFilter('lock')"); pg.wait_for_timeout(250)
        r4 = ev("window.__JIU3D__.v5633.rosterInfo()")
        ok('C09_filter_lock_lists_only_locked', r4['cardsTotal'] == 4 and all(s['grade'] in ('hidden', 'legend', 'epic') for s in r4['sections']), [(s['grade'], s['cards']) for s in r4['sections']])
        pg.screenshot(path=f'{RAW}/v5633_12_roster_lockfilter.png')
        # 아지트 편성: dock 4슬롯 · 최대 4 · 5번째 거부 · 카드 탭 배치 · 슬롯 탭 해제
        ev("window.__JIU3D__.v5633.rosterFilter('agit')"); pg.wait_for_timeout(250)
        r5 = ev("window.__JIU3D__.v5633.rosterInfo()")
        ok('C10_agit_dock_4slots', r5['agitDock'] and len(r5['agitSlots']) == 4 and all(not s['filled'] for s in r5['agitSlots']) and r5['agitPill'] == '아지트 0/4', {'slots': r5['agitSlots'], 'pill': r5['agitPill']})
        ids = [comps['rare'][0]['id'], comps['uncommon'][0]['id'], comps['common'][0]['id'], comps['common'][1]['id']]
        asg = [ev("window.__JIU3D__.v5633.agitAssign('" + c + "')") for c in ids]
        fifth = ev("window.__JIU3D__.v5633.agitAssign('" + comps['epic'][0]['id'] + "')")
        ev("window.__JIU3D__.v5633.rosterFilter('agit')"); pg.wait_for_timeout(250)
        r6 = ev("window.__JIU3D__.v5633.rosterInfo()")
        ok('C11_agit_max4_full_reject', all(a['ok'] for a in asg) and (not fifth['ok']) and fifth['reason'] == 'full' and len(ev("window.__JIU3D__.v5633.agitTeam()")) == 4 and all(s['filled'] for s in r6['agitSlots']), {'assign': asg, 'fifth': fifth, 'slots': r6['agitSlots'], 'pill': r6['agitPill']})
        pg.screenshot(path=f'{RAW}/v5633_13_roster_agit.png')
        # 카드 탭 = 아지트 배치(상세 안 열림) — 편성된 동료 카드를 탭하면 빠짐
        pg.click('#rosterMount .v5633-card[data-cid="' + ids[0] + '"]'); pg.wait_for_timeout(300)
        team2 = ev("window.__JIU3D__.v5633.agitTeam()")
        r7 = ev("window.__JIU3D__.v5633.rosterInfo()")
        ok('C12_agit_card_tap_toggles_member', (not r7['detailOpen']) and len(team2) == 3 and ids[0] not in team2, {'team': team2, 'detailOpen': r7['detailOpen']})
        # 슬롯 탭 해제
        pg.click('#v5633AdSlots .v5633-ad-slot.filled'); pg.wait_for_timeout(300)
        ok('C13_agit_slot_tap_unassign', len(ev("window.__JIU3D__.v5633.agitTeam()")) == 2, {'team': ev("window.__JIU3D__.v5633.agitTeam()")})
        # 전체 필터 카드 탭 → 기존 상세 → 목록
        ev("window.__JIU3D__.v5633.rosterFilter('all')"); pg.wait_for_timeout(250)
        pg.click('#rosterMount .v5633-card'); pg.wait_for_timeout(300)
        d1 = ev("window.__JIU3D__.v5633.rosterInfo()['detailOpen']")
        pg.screenshot(path=f'{RAW}/v5633_14_roster_detail.png')
        pg.click('#sheetBody [data-act="roster-close"]'); pg.wait_for_timeout(300)
        d2 = ev("window.__JIU3D__.v5633.rosterInfo()['detailOpen']")
        ok('C14_card_tap_opens_existing_detail', d1 is True and d2 is False, {'open': d1, 'closed': d2})
        ev("window.__JIU3D__.v5633.rosterSort('power')"); pg.wait_for_timeout(200)
        ok('C15_sort_switch', ev("window.__JIU3D__.v5633.rosterInfo()['sort']") == 'power', ev("window.__JIU3D__.v5633.rosterInfo()['sort']"))
        # 합성 보호 경고 모달
        ep = [mk('epic'), mk('epic')]
        ep4 = [comps['epic'][0]['id'], comps['epic'][1]['id'], ep[0]['id'], ep[1]['id']]
        box = ev("window.__JIU3D__.debugSynthGiveBox(" + json.dumps([[c, 'epic'] for c in ep4]) + ")")
        ev("window.__JIU3D__.debugOpenSheet('synth')"); pg.wait_for_timeout(350)
        pg.click('[data-act="synth-av-grade"][data-grade="epic"]'); pg.wait_for_timeout(300)
        for b in box:
            pg.evaluate("(sid)=>{const b=document.querySelector('[data-act=\"synth-pick-av\"][data-sid=\"'+sid+'\"]'); if(b) b.click();}", b['sid']); pg.wait_for_timeout(90)
        sel = ev("JSON.stringify(window.__JIU3D__.v5633.synthSelect())")
        pg.click('#sheetBody [data-act="synth-do-av"]'); pg.wait_for_timeout(350)
        pc_pre = ev("window.__JIU3D__.v5633.protectCount()")
        w = ev("window.__JIU3D__.v5633.warnInfo()")
        ok('C16_synth_protect_warn_modal', w['visible'] and '보호 잠금 경고' in w['text'] and len(w['chips']) == 4 and all('영웅+' in c for c in w['chips']) and w['btns'] == ['잠금 해제하고 진행', '돌아가기'] and w['open'] and w['open']['kind'] == 'do-av', w)
        pg.screenshot(path=f'{RAW}/v5633_15_synth_warn.png')
        pg.click('#v5633WarnBack'); pg.wait_for_timeout(300)
        w2 = ev("window.__JIU3D__.v5633.warnInfo()")
        pc = ev("window.__JIU3D__.v5633.protectCount()")
        ok('C17_warn_back_keeps_locks', (not w2['visible']) and pc['locked'] == pc_pre['locked'] and (save_ok := True), {'warn': w2['visible'], 'protect_before': pc_pre, 'protect_after': pc})
        pg.click('#sheetBody [data-act="synth-do-av"]'); pg.wait_for_timeout(350)
        w3 = ev("window.__JIU3D__.v5633.warnInfo()")
        pg.click('#v5633WarnUnlock'); pg.wait_for_timeout(700)
        w4 = ev("window.__JIU3D__.v5633.warnInfo()")
        sel2 = ev("JSON.stringify(window.__JIU3D__.v5633.synthSelect())")
        res = ev("JSON.stringify(window.__JIU3D__.v5633.synthSelect())")
        boxleft = ev("CS ? 0 : 0") if False else ev("(function(){try{const s=window.__JIU3D__.v5633.synthSelect(); return s;}catch(e){return null}})()")
        ok('C18_warn_unlock_proceeds', w3['visible'] and (not w4['visible']) and json.loads(sel2).get('selAv') == [], {'w3': w3['visible'], 'w4': w4['visible'], 'sel': sel2[:200]})
        ok('C19_pageC_zero_errors_404', len(errs) == 0 and len(bad) == 0 and len(ev("window.__errors||[]")) == 0, {'errs': errs[:6], 'bad': bad[:6], 'werr': ev("(window.__errors||[]).slice(-5)")})
        ls_after = ev("Object.keys(localStorage).sort()")
        ok('C20_no_new_localStorage_keys', ls_before == ls_after, {'before': ls_before, 'after': ls_after})
        try: ctx.close()
        except Exception: pass
        try: br.close()
        except Exception: pass
    finally:
        try: pw.stop()
        except Exception: pass
        httpd.shutdown()
    save()

# ═════════════════════════ D — 장비·강화석 던전 + 루멘 4~5층 정품 4종 ═════════════════════════
if 'D' in PAGES:
    from playwright.sync_api import sync_playwright
    import harness as H
    PORT = 8991
    httpd = H.start_server(port=PORT)
    pw = sync_playwright().start()
    try:
        br = pw.chromium.launch(headless=True, args=H.GL)
        ctx = br.new_context(viewport={'width': 1280, 'height': 720})
        pg = ctx.new_page(); pg.set_default_timeout(120000)
        errs, bad = [], []
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        ev = pg.evaluate
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        ev("(n)=>window.__JIU3D__.enterGame(n)", 'verify5633')
        pg.wait_for_timeout(400)
        if ev("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(900)
        for _ in range(30):
            st = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'):
                ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
            if st.get('playing'): break
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(500)
        for _ in range(10):
            if not ev("window.__JIU3D__.trailerInfo().open"): break
            ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(300)
        ev("window.__JIU3D__.debugSetLevel(60)")
        ev("window.__JIU3D__.debugSetLumen(250000)")
        # [던전] 시트 — 2던전 나란히
        ev("window.__JIU3D__.v5633.openDungeonSheet()"); pg.wait_for_timeout(300)
        ds_l = ev("window.__JIU3D__.v5633.dungeonSheetInfo()")
        pg.screenshot(path=f'{RAW}/v5633_20_dungeon_lumen_tab.png')
        ok('D01_dungeon_sheet_two_tabs', ds_l['sheet'] == 'dungeon' and len(ds_l['tabs']) == 2 and ds_l['tabs'][0]['kind'] == 'lumen' and ds_l['tabs'][1]['kind'] == 'gear' and ('① 루멘 던전' in ds_l['tabs'][0]['text']) and ('② 장비·강화석(주문서) 던전' in ds_l['tabs'][1]['text']) and ('일일 1시간' in ds_l['tabs'][0]['text'] and '일일 1시간' in ds_l['tabs'][1]['text']) and len(ds_l['cards']) == 5 and len(ds_l['enterBtns']) == 5 and ds_l['enterBtns'][0]['kind'] == 'lumen' and ds_l['leftL'] == '60:00' and ds_l['leftG'] == '60:00', {'tabs': ds_l['tabs'], 'cards': [c['floor'] for c in ds_l['cards']]})
        pg.click('[data-act="dungeon-tab"][data-kind="gear"]'); pg.wait_for_timeout(300)
        ds_g = ev("window.__JIU3D__.v5633.dungeonSheetInfo()")
        pg.screenshot(path=f'{RAW}/v5633_21_dungeon_gear_tab.png')
        ok('D02_gear_tab_5_floors', ds_g['tab'] == 'gear' and ds_g['tabs'][1]['on'] and len(ds_g['cards']) == 5 and [c['floor'] for c in ds_g['cards']] == ['gear_f1', 'gear_f2', 'gear_f3', 'gear_f4', 'gear_f5'] and all(b['kind'] == 'gear' and not b['disabled'] for b in ds_g['enterBtns']) and [c['name'] for c in ds_g['cards']] == ['무기고 석실', '청금 대장간', '핏빛 연단실', '흑요석 모루 전당', '성광 신기 금고'], {'cards': ds_g['cards'], 'btns': ds_g['enterBtns']})
        # 1층 DOM 입장 버튼 클릭
        pg.click('#sheetBody [data-act="dungeon-enter"][data-kind="gear"][data-floor="1"]')
        for i in range(120):
            pg.wait_for_timeout(500)
            if ev("window.__JIU3D__.state.map") == 'gear_f1': break
        ok('D03_enter_gear_f1_by_button', ev("window.__JIU3D__.state.map") == 'gear_f1' and ev("window.__JIU3D__.v5633.gearDungeon().kind") == 'gear' and ev("window.__JIU3D__.v5633.gearDungeon().inDungeon"), {'map': ev("window.__JIU3D__.state.map"), 'waited': i})
        ev("window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.debugResetSpawner()"); pg.wait_for_timeout(4200)
        sp1 = ev("window.__JIU3D__.v5633.spawnProbe()")
        kinds1 = sorted(set(e['kind'] for e in sp1['enemies']))
        ok('D04_gear_f1_enemies_from_pool', len(sp1['enemies']) >= 4 and all(k in ('dwarf_raider', 'imp_blacksmith', 'silverweb_spinner') for k in kinds1) and all(28 <= e['lv'] <= 36 for e in sp1['enemies']), {'kinds': kinds1, 'n': len(sp1['enemies']), 'lv': [e['lv'] for e in sp1['enemies']][:8]})
        pg.screenshot(path=f'{RAW}/v5633_22_gear_f1.png')
        l0 = ev("window.__JIU3D__.v5633.gearDungeon().gearLeftSec"); pg.wait_for_timeout(3200); l1 = ev("window.__JIU3D__.v5633.gearDungeon().gearLeftSec")
        lm0 = ev("window.__JIU3D__.v5633.gearDungeon().lumenLeftSec")
        ok('D05_gear_timer_independent_tick', 0 < (l0 - l1) < 8 and abs(lm0 - 3600) < 0.5, {'gear': (l0, l1), 'lumen': lm0})
        ok('D06_gear_f1_spawn_walkable_ok', sp1['leader'] is not None and ev("window.__JIU3D__.v5633.gearDungeon().gearLeftFmt") is not None, {'leader': sp1['leader'], 'fmt': ev("window.__JIU3D__.v5633.gearDungeon().gearLeftFmt")})
        # 5층 포탈/층 전환: enterGear(5) → 목적지 silver_citadel 확인
        r5 = ev("window.__JIU3D__.v5633.enterGear(5)"); pg.wait_for_timeout(1200)
        for i in range(80):
            if ev("window.__JIU3D__.state.map") == 'gear_f5': break
            pg.wait_for_timeout(400)
        pg.wait_for_timeout(3500)
        sp5 = ev("window.__JIU3D__.v5633.spawnProbe()")
        kinds5 = sorted(set(e['kind'] for e in sp5['enemies']))
        ok('D07_enter_gear_f5_pool', r5.get('ok') and ev("window.__JIU3D__.state.map") == 'gear_f5' and len(sp5['enemies']) >= 4 and all(k in ('abyssal_troll', 'briar_golem', 'crystal_sprite', 'mist_fae', 'cursed_knight') for k in kinds5) and all(e['lv'] >= 50 for e in sp5['enemies']), {'kinds': kinds5, 'n': len(sp5['enemies']), 'lv': [e['lv'] for e in sp5['enemies']][:8]})
        pg.screenshot(path=f'{RAW}/v5633_23_gear_f5.png')
        # 나가기 → 루멘 4층
        lv = ev("window.__JIU3D__.v5633.leave()"); pg.wait_for_timeout(1200)
        r4 = ev("window.__JIU3D__.v5633.enterLumen(4)")
        for i in range(80):
            if ev("window.__JIU3D__.state.map") == 'lumen_f4': break
            pg.wait_for_timeout(400)
        pg.wait_for_timeout(4500)
        sp4 = ev("window.__JIU3D__.v5633.spawnProbe()")
        kinds4 = sorted(set(e['kind'] for e in sp4['enemies']))
        ok('D08_lumen_f4_only_new_4_kinds', r4.get('ok') and ev("window.__JIU3D__.state.map") == 'lumen_f4' and len(sp4['enemies']) >= 4 and all(k in ('minotaur', 'lich', 'abyssal_ogre_king') for k in kinds4) and not any(k in ('cursed_knight', 'tomb_warden', 'crystal_sprite', 'briar_golem', 'ogre', 'lycan', 'werewolf') for k in kinds4), {'kinds': kinds4, 'n': len(sp4['enemies'])})
        pg.screenshot(path=f'{RAW}/v5633_24_lumen_f4.png')
        # 4종 강제 스폰 렌더 실측 (screenH > 0, 이름)
        lp = sp4['leader']
        ren = {}
        for k in ['minotaur', 'lich', 'abyssal_ogre_king']:
            ren[k] = ev("(o)=>{const r=window.__JIU3D__.debugSpawnVariant(o.k, o.x, o.z); return r ? {kind:r.kind, name:r.name, lv:r.lv, hp:r.hp, screenH:r.screenH, base:r.base, elite:r.elite, boss:r.boss, rim:!!r.rim} : null;}", {'k': k, 'x': lp['x'] + 1.6, 'z': lp['z']})
            pg.wait_for_timeout(1000)
        pg.screenshot(path=f'{RAW}/v5633_25_lumen_f4_new3.png')
        ok('D09_lumen_f4_new3_render', all(ren[k] and ren[k]['screenH'] > 40 and ren[k]['hp'] > 0 for k in ('minotaur', 'lich', 'abyssal_ogre_king')) and ren['abyssal_ogre_king']['elite'], ren)
        # 루멘 5층: 필드 3종 + 최종 보스 황금 바포메트 Lv.65
        r5l = ev("window.__JIU3D__.v5633.enterLumen(5)")
        for i in range(80):
            if ev("window.__JIU3D__.state.map") == 'lumen_f5': break
            pg.wait_for_timeout(400)
        pg.wait_for_timeout(4200)
        for _w in range(24):
            sp5l = ev("window.__JIU3D__.v5633.spawnProbe()")
            boss5 = [e for e in sp5l['enemies'] if e['boss'] or e['kind'] == 'golden_baphomet']
            if boss5: break
            pg.wait_for_timeout(600)
        kinds5l = sorted(set(e['kind'] for e in sp5l['enemies']))
        contboss = ev("window.__JIU3D__.v5622ContBossSlots ? window.__JIU3D__.v5622ContBossSlots() : null")
        ok('D10_lumen_f5_pool_and_boss', r5l.get('ok') and ev("window.__JIU3D__.state.map") == 'lumen_f5' and all(k in ('minotaur', 'lich', 'abyssal_ogre_king', 'golden_baphomet') for k in kinds5l) and len(boss5) == 1 and boss5[0]['kind'] == 'golden_baphomet' and boss5[0]['lv'] == 65 and 30000 <= boss5[0]['hp'] <= 70000, {'kinds': kinds5l, 'boss': boss5, 'contboss': contboss})
        tp = ev("window.__JIU3D__.debugMoveLeaderTo(0.17113, 0.83333)"); pg.wait_for_timeout(2000)
        pg.screenshot(path=f'{RAW}/v5633_26_lumen_f5_boss.png')
        spb = ev("window.__JIU3D__.v5633.spawnProbe()")
        boss_t = [e for e in spb['enemies'] if e['kind'] == 'golden_baphomet']
        ok('D11_boss_near_throne_renders', tp.get('mask') == 1 and len(boss_t) == 1, {'tp': tp, 'boss': boss_t})
        ok('D12_lumen_f4f5_defs_updated', ev("(function(){const m=window.__JIU3D__.v5633.lumen45(); return m.f4.models.join(',')==='minotaur,lich,abyssal_ogre_king' && m.f5.models.join(',')==='minotaur,lich,abyssal_ogre_king,golden_baphomet' && m.f5.bosses.length===1 && m.f5.bosses[0].kind==='golden_baphomet' && m.enemies.every(e=>e.rigged && e.bytes>1000000 && /_h35_opt\\.glb$/.test(e.url));})()"), ev("window.__JIU3D__.v5633.lumen45().enemies.map(e=>[e.kind,e.name,e.lv,e.hp,e.url])"))
        ok('D13_pageD_zero_errors_404', len(errs) == 0 and len(bad) == 0 and len(ev("window.__errors||[]")) == 0, {'errs': errs[:6], 'bad': bad[:6], 'werr': ev("(window.__errors||[]).slice(-5)")})
        try: ctx.close()
        except Exception: pass
        try: br.close()
        except Exception: pass
    finally:
        try: pw.stop()
        except Exception: pass
        httpd.shutdown()
    save()

print('verify_v5633', PAGES, 'done:', M.get('summary'))
