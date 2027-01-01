#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.45 라이브(Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/."""
import sys, os, json, time, urllib.request, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5645 import Session
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = os.path.dirname(os.path.abspath(__file__))


def http(url):
    try:
        with urllib.request.urlopen(url, timeout=25) as r:
            b = r.read(); return r.status, b
    except Exception as e:
        return 0, str(e).encode()[:80]


def main():
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
    P = res['checks']

    def chk(name, ok, detail=None):
        P[name] = {'pass': bool(ok), 'detail': detail}
        print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:280]))

    for nm, path, want16 in [
            ('index', '', None),
            ('gateway_mask_v5645', 'assets/maps/gateway_v4/walkable_mask.png?v=5645', '29f929aadf91d33b'),
            ('gateway_tile_r8c4', 'assets/maps/gateway_v4/tile_r8_c4.webp', '0423dd704b5bb6c5'),
            ('gateway_tile_r9c4', 'assets/maps/gateway_v4/tile_r9_c4.webp', 'e03f34a1f0502745'),
            ('gateway_mask_meta', 'assets/maps/gateway_v4/mask_meta.json?v=5645', None),
            ('rapid_v2', 'assets/vfx/rapid_shot_4x4_sheet.webp?v=5645', '0677db763d32b5d3'),
            ('sea_glb', 'assets/sea_h35_opt.glb?v=5645', '64859d63bd19ba36'),
            ('sea_portrait', 'assets/portraits/sea.webp', None)]:
        st, body = http(LIVE + path)
        h16 = hashlib.sha256(body).hexdigest()[:16] if st == 200 else None
        ok = st == 200 and (want16 is None or h16 == want16)
        if nm == 'gateway_mask_meta' and st == 200:
            try:
                mm = json.loads(body); ok = ok and mm.get('ver') == '5645' and mm.get('version') == 'v5.6.45'
            except Exception:
                ok = False
        chk('라이브 HTTP 200 ' + nm + ('' if want16 is None else ' (+sha)'), ok, {'status': st, 'bytes': len(body) if st == 200 else None, 'sha16': h16})

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        pg = ctx.new_page()
        errs = []; bad = []
        pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[:120]}') if r.status >= 400 else None)
        s = Session.__new__(Session); s.pg = pg; s.errs = errs; s.bad = bad
        try:
            pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'v5645live')
            pg.wait_for_timeout(500)
            if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
                pg.click('#btnNameStart')
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pg.wait_for_timeout(900)
            for _ in range(30):
                st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
                if st.get('open'):
                    pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
                if st.get('playing'): break
                pg.wait_for_timeout(150)
            for _ in range(40):
                tv = pg.evaluate("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
                if not tv: break
                try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
                except Exception: pass
                pg.wait_for_timeout(250)
            pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            pg.wait_for_timeout(600)
            info = s.ev("window.__JIU3D__.v5645.info()")
            chk('라이브 title/badge v5.6.45', 'v5.6.45' in (info.get('title') or '') and info.get('badge') == '3D · v5.6.45', {'title': info.get('title'), 'badge': info.get('badge')})
            chk('라이브 MASK_SRC highway 5645', info['maskVer'].get('highway') == '5645', info.get('maskVer'))

            # 2977 highway 남부 초원 개울
            s.ev("window.__JIU3D__.switchMap('highway', { force: true })"); pg.wait_for_timeout(2800)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return true;})()")
            tp = s.ev("window.__JIU3D__.v5644.tpUV(0.412, 0.757)"); pg.wait_for_timeout(1400)
            wv = {k: s.ev(f"window.__JIU3D__.v5644.walkAt({u},{v})") for k, (u, v) in {'water_b': (0.397, 0.8005), 'water_d': (0.4001, 0.7833), 'wedge': (0.4196, 0.8093), 'core': (0.4006, 0.8039)}.items()}
            chk('라이브 2977 개울 패치 — 새 물가 walk=0(3점) · 메워진 쐐기 walk=1', tp.get('walk') == 1 and wv['water_b'].get('walk') == 0 and wv['water_d'].get('walk') == 0 and wv['core'].get('walk') == 0 and wv['wedge'].get('walk') == 1, {'tp': tp, 'walk': {k: v.get('walk') for k, v in wv.items()}})
            pg.screenshot(path=OUT + '/live_highway_south_stream.png')

            # 속사 v2
            rs = info['rapidShot']
            chk('라이브 속사 v2 — ?v=5645 텍스처 1024² 로드 · 궁수 MP6/쿨5/1.20×', rs.get('busted') and rs.get('texLoaded') and rs.get('texW') == 1024 and rs.get('mp') == 6 and rs.get('cdSec') == 5 and abs((rs.get('mult') or 0) - 1.2) < 1e-6, rs)
            s.ev("window.__JIU3D__.switchMap('island', { force: true })"); pg.wait_for_timeout(2200)
            cid_archer = s.ev("(()=>{const A=window.__JIU3D__; const c=A.debugMakeComp('uncommon','magic04_f'); A.debugSetParty([c.id]); A.v5644.tpUV(0.50,0.60); return c.id;})()")
            pg.wait_for_timeout(1500)
            s.ev("(()=>{const A=window.__JIU3D__; A.v5617.duel.hideAppeal(); A.state.nextPartyAppealAt=Date.now()+600000; return true;})()")
            pg.wait_for_timeout(400)
            cast = s.ev("window.__JIU3D__.v5641.castSkill('%s','rapid_shot')" % cid_archer)
            chk('라이브 속사 시전 → 4×4 플립북 rapid_shot_4x4_sheet.webp', bool(cast and (cast.get('flip') or {}).get('sheet') == 'assets/vfx/rapid_shot_4x4_sheet.webp'), cast.get('flip') if cast else cast)
            fxs = s.ev("window.__JIU3D__.v5630.fx()")
            rfx = [f for f in fxs if f.get('sheet') == 'v5631_rapid_shot']
            if rfx:
                fid = rfx[0]['id']
                s.ev("window.__JIU3D__.v5630.freeze(true)"); s.ev(f"window.__JIU3D__.v5630.setClockSince({fid}, 0.25)"); pg.wait_for_timeout(300)
                pg.screenshot(path=OUT + '/live_rapid_shot_v2.png')
                s.ev("window.__JIU3D__.v5630.freeze(false); window.__JIU3D__.v5630.clearFx()")
            chk('라이브 속사 v2 플립북 FX 활성', len(rfx) >= 1, [(f.get('id'), f.get('sheet'), f.get('sizeWu')) for f in rfx])

            # 세아 + 부유 금장 성서
            sd = info['sea']; bk_info = info['book']
            chk('라이브 세아 등록 — hidden · 세아 · 171cm · 1.0688× · 19,506 tris · 마법사 · 가챠 미연결', sd.get('present') and sd.get('label') == '세아' and sd.get('grade') == 'hidden' and sd.get('cm') == 171 and sd.get('tris') == 19506 and sd.get('skillClass') == '마법사' and sd.get('inModelKeys') and sd.get('inRiggedKeys') and sd.get('inNamedModelKeys') and (not sd.get('inGachaNamed')) and sd.get('galleryChip'), {k: sd.get(k) for k in ('present', 'label', 'grade', 'cm', 'base', 'tris', 'skillClass', 'galleryChip', 'galleryChipN', 'inGachaNamed')})
            s.ev("window.__JIU3D__.setView && window.__JIU3D__.setView('closeup')")
            s.ev("window.__JIU3D__.v5645.selectSea()"); pg.wait_for_timeout(2600)
            bk = s.ev("window.__JIU3D__.v5645.book()")
            chk('라이브 세아 3D 감상 — 부유 금장 성서 LeftHand 소켓 부착 · 오프셋/크기 · 0 크레딧 · dotCam≥0.90', bk.get('attached') and bk.get('boneShort') == 'LeftHand' and bk.get('offset') == [0.006, 0.083, 0.02] and bk.get('size') == {'w': 0.17, 'h': 0.11, 'thick': 0.03} and bk.get('credit') == 0 and (bk.get('dotCam') or 0) >= 0.90 and bk.get('motes') == 12, {k: bk.get(k) for k in ('attached', 'boneShort', 'boneName', 'offset', 'size', 'dotCam', 'motes', 'halo', 'core', 'parts')})
            pg.click('#zoomSeg button[data-zoom="0"]'); pg.wait_for_timeout(700)
            pg.screenshot(path=OUT + '/live_sea_gallery.png')
            # 실게임 필드 테스트 스폰
            s.ev("window.__JIU3D__.setView('battle')"); pg.wait_for_timeout(300)
            sp = s.ev("window.__JIU3D__.v5645.testSpawn()")
            s.ev("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt = Date.now() + 600000;")
            s.ev("window.__JIU3D__.v5644.tpUV(0.62, 0.62)"); pg.wait_for_timeout(500)
            s.ev("window.__JIU3D__.v5644.tpParty(1, -1.26, -0.60)"); pg.wait_for_timeout(1500)
            s.ev("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt = Date.now() + 600000;")
            pt = s.ev("window.__JIU3D__.v5644.party()")
            seau = next((x for x in pt if x.get('key') == 'sea'), None)
            bkf = s.ev("window.__JIU3D__.v5645.book()")
            chk('라이브 세아 테스트 스폰 — 필드 파티원 출격 · 성서 부착(gallery=false · dotCam≥0.80)', bool(sp and sp.get('key') == 'sea' and seau and seau.get('walk') == 1 and bkf.get('attached') and bkf.get('gallery') is False and (bkf.get('dotCam') or 0) >= 0.80), {'spawn': sp, 'sea': seau, 'book': {k: bkf.get(k) for k in ('attached', 'gallery', 'dotCam', 'distHandToBook')}})
            pg.wait_for_timeout(3000)
            s.ev("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt = Date.now() + 600000; window.__JIU3D__.v5644.tpParty(1, -1.26, -0.60)")
            pg.wait_for_timeout(350)
            pg.screenshot(path=OUT + '/live_sea_field.png')
            rolls = s.ev("window.__JIU3D__.v5645.hiddenRolls(300)")
            chk('라이브 hidden 랜덤 300회 — sea 0회 (기존 확률 유지)', rolls.get('seaCount') == 0 and set((rolls.get('keys') or {}).keys()) <= {'seiren', 'sword_saint_v4'}, rolls)

            # 회귀 — bridge east arc · 여정 바 · #miniStatus 접기
            s.ev("window.__JIU3D__.switchMap('bridge', { force: true })"); pg.wait_for_timeout(2600)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.setAuto(false); return true;})()")
            tp2 = s.ev("window.__JIU3D__.v5644.tpUV(%f, %f)" % (3100 / 4224.0, 1616 / 2376.0)); pg.wait_for_timeout(400)
            pt2 = s.ev("window.__JIU3D__.v5644.party()")
            chk('라이브 bridge_v1 동쪽 아크 — 검성·세아 walk=1', bool(tp2 and tp2.get('walk') == 1 and all(x.get('walk') == 1 for x in pt2)), {'tp': tp2, 'party': [(x['name'], x.get('walk')) for x in pt2]})
            jb = s.ev("window.__JIU3D__.v5644.journeyBarDom()")
            chk('라이브 여정 바(미니맵 위 1줄 + ⚙ + 진행 N/M)', bool(jb and jb.get('aboveMinimap') and jb.get('gear') and '/' in (jb.get('num') or '')), jb)
            s.ev("window.__JIU3D__.switchMap('island', { force: true })"); pg.wait_for_timeout(1800)
            ms0 = s.ev("document.getElementById('miniStatus').classList.contains('folded')")
            pg.click('#msFold'); pg.wait_for_timeout(250)
            ms1 = s.ev("document.getElementById('miniStatus').classList.contains('folded')")
            pg.click('#msFold'); pg.wait_for_timeout(250)
            ms2 = s.ev("document.getElementById('miniStatus').classList.contains('folded')")
            chk('라이브 #miniStatus 접기 토글 동작', ms1 != ms0 and ms2 == ms0, {'s0': ms0, 's1': ms1, 's2': ms2})

            we = s.ev("window.__errors || []")
            chk('라이브 내부 __errors 0', len(we) == 0, we[:4])
        except Exception as e:
            res['error'] = repr(e); print('EXC', repr(e))
        finally:
            chk('라이브 콘솔 오류 0', len(errs) == 0, errs[:3])
            chk('라이브 404 0', len(bad) == 0, bad[:3])
            json.dump(res, open(OUT + '/live_check_v5645.json', 'w'), ensure_ascii=False, indent=1)
            ctx.close(); br.close()
    passed = sum(1 for v in P.values() if v['pass'])
    print(f'\n== LIVE {passed}/{len(P)} PASS ==')
    return 0 if passed == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
