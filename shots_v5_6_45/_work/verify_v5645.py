#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.45 로컬 검증 (Playwright) — 2977 highway 개울 패치 · 속사 v2 · 히든 4호 세아 3D+부유 성서 선등록 + 회귀 · 콘솔 0 · __errors 0 · 404 0."""
import sys, os, json, time, urllib.request, hashlib, struct, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5645 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright

PORT = 8994
OUT = os.path.dirname(os.path.abspath(__file__))
W44 = os.path.join(os.path.dirname(OUT), '..', 'shots_v5_6_44', '_work')

EXPECT = {
    'assets/maps/gateway_v4/tile_r8_c4.webp': '0423dd704b5bb6c5',   # patched/ (2977) — sha256sum 실측
    'assets/maps/gateway_v4/tile_r9_c4.webp': 'e03f34a1f0502745',
    'assets/maps/gateway_v4/walkable_mask.png': '29f929aadf91d33b',
    'assets/maps/gateway_v4/shade_occl_mask.png': 'cc5435c92e6cefeb',
    'assets/vfx/rapid_shot_4x4_sheet.webp': '0677db763d32b5d3',      # 속사 v2 (v1 = 5956d8db…)
    'assets/sea_h35_opt.glb': '64859d63bd19ba36',                     # sea_v6_h35_opt.glb
}


def http_get(url, timeout=20):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:120]


def http_head(url):
    st, body = http_get(url)
    return st, (len(body) if st == 200 else body[:80].decode('utf-8', 'replace'))


def main():
    srv = start_server(PORT)
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
    P = res['checks']

    def chk(name, ok, detail=None):
        P[name] = {'pass': bool(ok), 'detail': detail}
        print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:320]))

    # ── 0) 정적 자산 (HTTP 200 + sha256 = 소스와 동일) ─────────────────────────
    for path, want16 in EXPECT.items():
        st, body = http_get(f'http://127.0.0.1:{PORT}/{path}')
        h16 = hashlib.sha256(body).hexdigest()[:16] if st == 200 else None
        chk('HTTP200+sha ' + path.split('/')[-1], st == 200 and h16 == want16, {'status': st, 'bytes': len(body) if st == 200 else None, 'sha16': h16, 'want': want16})
    for nm, path in [('mask_meta', 'assets/maps/gateway_v4/mask_meta.json?v=5645'),
                     ('walk_mask_v5645', 'assets/maps/gateway_v4/walkable_mask.png?v=5645'),
                     ('shade_mask_v5645', 'assets/maps/gateway_v4/shade_occl_mask.png?v=5645'),
                     ('rapid_v2_http', 'assets/vfx/rapid_shot_4x4_sheet.webp?v=5645'),
                     ('sea_glb_http', 'assets/sea_h35_opt.glb?v=5645'),
                     ('sea_portrait', 'assets/portraits/sea.webp')]:
        st, info = http_head(f'http://127.0.0.1:{PORT}/{path}')
        chk('HTTP 200 ' + nm, st == 200, {'status': st, 'bytes': info})

    # 0-1) gateway_v4 mask_meta.json · 마스크 실측
    try:
        mm = json.loads(http_get(f'http://127.0.0.1:{PORT}/assets/maps/gateway_v4/mask_meta.json')[1])
        chk('mask_meta.json ver 5645 · v5.6.45 · v5645 기록', mm.get('ver') == '5645' and mm.get('version') == 'v5.6.45' and 'v5645' in mm, {k: mm.get(k) for k in ('ver', 'version')})
    except Exception as e:
        chk('mask_meta.json ver 5645 · v5.6.45 · v5645 기록', False, str(e))
    try:
        from PIL import Image
        import numpy as np
        wm = np.array(Image.open(os.path.join(ROOT, 'assets/maps/gateway_v4/walkable_mask.png')).convert('L'))
        sm = np.array(Image.open(os.path.join(ROOT, 'assets/maps/gateway_v4/shade_occl_mask.png')).convert('L'))
        inv = int(((wm == 0) & (sm > 8)).sum())
        chk('gateway_v4 마스크 4224×2376 · 불변식 walk=0∩shade>8=0 · walk0 7.51%', wm.shape == (2376, 4224) and sm.shape == (2376, 4224) and inv == 0 and abs((wm == 0).mean() * 100 - 7.51) < 0.02, {'shape': list(wm.shape), 'invariant': inv, 'walk0_pct': round((wm == 0).mean() * 100, 3)})
        # 속사 v2 시트 실측 (cover α>0 ≈ 19.78% · v1 은 6.43%)
        rs = Image.open(os.path.join(ROOT, 'assets/vfx/rapid_shot_4x4_sheet.webp'))
        ra = np.array(rs.convert('RGBA'))
        cover = float((ra[..., 3] > 0).mean())
        a255 = float((ra[..., 3] == 255).mean())
        chk('속사 시트 = v2 실측 (1024² · cover 19.78% · α255 4.11% · v1 6.43% 아님)', rs.size == (1024, 1024) and abs(cover - 0.1978) < 0.006 and abs(a255 - 0.0411) < 0.006, {'size': list(rs.size), 'cover_pct': round(cover * 100, 2), 'a255_pct': round(a255 * 100, 2)})
        pr = Image.open(os.path.join(ROOT, 'assets/portraits/sea.webp'))
        chk('세아 초상화 sea.webp 400×400 (0 크레딧 · v6 확정 원화 크롭)', pr.size == (400, 400), {'size': list(pr.size), 'bytes': os.path.getsize(os.path.join(ROOT, 'assets/portraits/sea.webp'))})
    except Exception as e:
        chk('gateway_v4 마스크/속사시트/초상화 실측', False, repr(e))
    # 0-2) GLB 직접 파싱
    try:
        glb = open(os.path.join(ROOT, 'assets/sea_h35_opt.glb'), 'rb').read()
        magic, ver, length = struct.unpack('<4sII', glb[:12])
        jlen, jtype = struct.unpack('<II', glb[12:20])
        gj = json.loads(glb[20:20 + jlen].decode('utf-8'))
        joints = len((gj.get('skins') or [{}])[0].get('joints') or [])
        chk('sea_h35_opt.glb 파싱 — glTF2 · skins 1 · joints 65 · meshes 1 · 1,002,848 B', magic == b'glTF' and len(gj.get('skins') or []) == 1 and joints == 65 and len(gj.get('meshes') or []) == 1 and len(glb) == 1002848, {'joints': joints, 'meshes': len(gj.get('meshes') or []), 'bytes': len(glb), 'anims': len(gj.get('animations') or [])})
    except Exception as e:
        chk('sea_h35_opt.glb 파싱 — glTF2 · skins 1 · joints 65 · meshes 1 · 1,002,848 B', False, repr(e))

    # 0-3) 소스 레벨 (index.html)
    try:
        html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
        chk('index.html ?v=5644 잔존 0 · ?v=5645 적용(≥40)', html.count('?v=5644') == 0 and html.count('?v=5645') >= 40, {'v5644': html.count('?v=5644'), 'v5645': html.count('?v=5645')})
        chk('index.html v5.6.44 제목/배지 잔존 0', ('3D · v5.6.44</span>' not in html) and ('v5.6.44 · 태초의 섬</title>' not in html))
        _bt = re.search(r"V5645_BOOK = \{[^}]*\}", html)
        chk('V5645_BOOK 정의 — LeftHand · 오프셋 (0.006,0.083,0.020) · 0.17×0.11×0.030 · motes 12', bool(_bt and 'LeftHand' in _bt.group(0) and '0.006, 0.083, 0.020' in _bt.group(0) and '0.17' in _bt.group(0) and '0.11' in _bt.group(0) and '0.030' in _bt.group(0) and 'motes: 12' in _bt.group(0)), _bt.group(0)[:200] if _bt else None)
    except Exception as e:
        chk('index.html 소스 레벨', False, repr(e))

    with sync_playwright() as pw:
        s = Session(pw, port=PORT)
        try:
            s.boot('v5645probe')
            s.pg.wait_for_timeout(2200)

            # ── 1) 버전/해상도 ─────────────────────────────────────────────
            info = s.ev("window.__JIU3D__.v5645.info()")
            chk('title v5.6.45', 'v5.6.45' in (info.get('title') or ''), info.get('title'))
            chk('badge 3D · v5.6.45', info.get('badge') == '3D · v5.6.45', info.get('badge'))
            chk('MASK_SRC highway 5645 (island/bridge 5644 유지)', info['maskVer'].get('highway') == '5645' and info['maskVer'].get('island') == '5644' and info['maskVer'].get('bridge') == '5644', info.get('maskVer'))

            # ── 2) 2977 highway 남부 초원 개울 실게임 실측 ───────────────────
            s.ev("window.__JIU3D__.switchMap('highway', {force:true})")
            s.pg.wait_for_timeout(2800)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return true;})()")
            mn = s.ev("window.__JIU3D__.v5644.mapNow()")
            chk('관문길(highway) 마스크 5645 로드 · nav 준비', mn.get('map') == 'highway' and mn.get('navReady'), {'map': mn.get('map'), 'navReady': mn.get('navReady')})
            tp = s.ev("window.__JIU3D__.v5644.tpUV(0.412, 0.757)")
            s.pg.wait_for_timeout(1300)
            chk('2977 실게임 도착 — 남부 초원 개울 앞 평지(walk=1 · shade=0)', bool(tp and tp.get('walk') == 1 and (tp.get('shade') or 0) == 0), tp)
            zone = s.ev("(()=>{const A=window.__JIU3D__; const l=A.v5644.lead(); return A.zoneAt ? A.zoneAt(l.x, l.z) : null; })()")
            chk('2977 위치 존 = 남부 초원(meadow_s)', bool(zone and zone.get('id') == 'meadow_s'), zone)
            PTS = {'water_a': (0.4272, 0.7861), 'water_b': (0.397, 0.8005), 'water_c': (0.4041, 0.8272), 'water_d': (0.4001, 0.7833), 'wedge': (0.4196, 0.8093)}
            walk = {k: s.ev(f"window.__JIU3D__.v5644.walkAt({u},{v})") for k, (u, v) in PTS.items()}
            before = {}
            try:
                before = json.load(open(OUT + '/before_capture_v5645.json')).get('walk', {})
            except Exception:
                pass
            wvals = {k: (walk[k] or {}).get('walk') for k in PTS}
            chk('새 물줄기·물가 4점 walk=0 · 메워진 쐐기 1점 walk=1 (패치 마스크 실반영)', wvals == {'water_a': 0, 'water_b': 0, 'water_c': 0, 'water_d': 0, 'wedge': 1}, {'after': wvals, 'before_v5644': {k: (before.get(k) or {}).get('walk') for k in PTS}})
            chk('BEFORE→AFTER 로 변화한 지점 확인 (water_b 1→0 · wedge 0→1)', (before.get('water_b') or {}).get('walk') == 1 and wvals['water_b'] == 0 and (before.get('wedge') or {}).get('walk') == 0 and wvals['wedge'] == 1, {'before': {k: (before.get(k) or {}).get('walk') for k in ('water_b', 'wedge')}, 'after': {k: wvals[k] for k in ('water_b', 'wedge')}})
            chk('새 물가 점 walk=0 → shade ≤ 8 (불변식 유지)', all((walk[k].get('shade') or 0) <= 8 for k in ('water_a', 'water_b', 'water_c', 'water_d')), {k: walk[k].get('shade') for k in wvals})
            s.pg.screenshot(path=OUT + '/shot_highway_south_stream_after.png')
            # 마스크 경계 재질문: 물줄기 위 보행 불가(§ 물가 4점), 개울 폭 방향 두께 확인
            wtr = s.ev("""(()=>{const A=window.__JIU3D__; const out={}; for (const [u,v] of [[0.4096,0.7870],[0.4037,0.7955],[0.4006,0.8039],[0.4015,0.8123]]) out[u+','+v]=A.v5644.walkAt(u,v); return out;})()""")
            chk('패치 구간 개울 물길 단면 4점(물줄기 중심) — 전부 walk=0 (물 위 보행 차단)', sum(1 for x in wtr.values() if x.get('walk') == 0) == 4, wtr)

            # ── 3) 속사 v2 (궁수 일반 스킬) ─────────────────────────────────
            rs = info['rapidShot']
            chk('속사 아트 URL 캐시버스트 ?v=5645 · 1024² 텍스처 로드', rs.get('busted') and rs.get('texLoaded') and rs.get('texW') == 1024 and rs.get('texH') == 1024 and 'v=5645' in (rs.get('texSrc') or ''), rs)
            chk('속사 수치/직업 무변경 (궁수 · MP 6 · 쿨 5초 · 1.20×)', rs.get('jobs') == ['궁수'] and rs.get('mp') == 6 and rs.get('cdSec') == 5 and abs((rs.get('mult') or 0) - 1.2) < 1e-6, rs)
            s.ev("window.__JIU3D__.switchMap('island', {force:true})")
            s.pg.wait_for_timeout(2200)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return true;})()")
            cid_archer = s.ev("(()=>{const A=window.__JIU3D__; const c=A.debugMakeComp('uncommon','magic04_f'); A.debugSetParty([c.id]); A.v5644.tpUV(0.50, 0.60); return c.id;})()")
            s.pg.wait_for_timeout(1600)
            s.ev("(()=>{const A=window.__JIU3D__; A.v5617.duel.hideAppeal(); A.state.nextPartyAppealAt=Date.now()+600000; A.v5644.tpUV(0.50, 0.60); return true;})()")
            s.pg.wait_for_timeout(600)
            s.ev("window.__JIU3D__.v5644.tpUV(0.50, 0.60)")
            s.pg.wait_for_timeout(400)
            en = s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 2.0, 0.4)")
            s.pg.wait_for_timeout(300)
            cast = s.ev("window.__JIU3D__.v5641.castSkill('%s','rapid_shot')" % cid_archer)
            rec = (cast or {}).get('rec') or {}
            lc = s.ev("window.__JIU3D__.v5631.lastCast()") or {}
            chk('속사 v2 시전 → v5631SharedCast 플립북 assets/vfx/rapid_shot_4x4_sheet.webp', bool(cast and (cast.get('flip') or {}).get('sheet') == 'assets/vfx/rapid_shot_4x4_sheet.webp' and (lc.get('flip') or {}).get('sheet') == 'assets/vfx/rapid_shot_4x4_sheet.webp' and lc.get('skillId') == 'rapid_shot'), {'flip': cast.get('flip') if cast else None, 'lastCast': {k: lc.get(k) for k in ('skillId', 'name', 'tier', 'hits')}, 'castErr': (cast or {}).get('error')})
            fxs = s.ev("window.__JIU3D__.v5631.lastCast()") and s.ev("window.__JIU3D__.v5630.fx()")
            rfx = [f for f in fxs if f.get('sheet') == 'v5631_rapid_shot']
            chk('속사 v2 4×4 플립북 FX 활성 (sheet v5631_rapid_shot · 16프레임)', len(rfx) >= 1, {'fx': [(f.get('id'), f.get('sheet'), f.get('sizeWu'), f.get('dur')) for f in rfx], 'allFx': len(fxs)})
            if rfx:
                fid = rfx[0]['id']
                s.ev("window.__JIU3D__.v5630.freeze(true)")
                s.ev(f"window.__JIU3D__.v5630.setClockSince({fid}, 0.25)")
                s.pg.wait_for_timeout(350)
                fx_now = [f for f in s.ev("window.__JIU3D__.v5630.fx()") if f.get('id') == fid]
                chk('속사 v2 정점 프레임(f6 · t=0.250s) 정지 캡처 상태', bool(fx_now and abs((fx_now[0].get('t') or 0) - 0.25) < 0.02 and (fx_now[0].get('frame') == 6)), fx_now[0] if fx_now else None)
                s.pg.screenshot(path=OUT + '/shot_rapid_shot_v2.png')
                s.ev("window.__JIU3D__.v5630.freeze(false); window.__JIU3D__.v5630.clearFx()")
            s.pg.wait_for_timeout(300)

            # ── 4) 히든 4호 성녀 「세아」 3D 선등록 + 부유 금장 성서 ─────────
            sd = info['sea']
            chk('세아 MODELS 등록 — hidden · 여 · 171cm · 1.0688× · nativeH 0.9805 · halfW 0.1876 · 19,506 tris · 0.96 MB', sd.get('present') and sd.get('label') == '세아' and sd.get('grade') == 'hidden' and sd.get('cm') == 171 and sd.get('base') == 1.0688 and sd.get('nativeH') == 0.9805 and sd.get('halfW') == 0.1876 and sd.get('tris') == 19506 and sd.get('bytes') == 1002848, sd)
            chk('세아 레지스트리 — MODEL_KEYS/RIGGED_KEYS/NAMED_MODEL_KEYS 포함 · motion mage(마법사 계열) · skillClass 마법사', sd.get('inModelKeys') and sd.get('inRiggedKeys') and sd.get('inNamedModelKeys') and sd.get('motion') == 'mage' and sd.get('skillClass') == '마법사', {k: sd.get(k) for k in ('inModelKeys', 'inRiggedKeys', 'inNamedModelKeys', 'motion', 'skillClass', 'range', 'baseDelay', 'hdSkip', 'jobWeapon')})
            chk('세아 가챠 미연결 — NAMED_DEFS(epic/legend) 미포함 · hidden 확률 0.001 불변', (not sd.get('inGachaNamed')) and info['gacha']['seaInNamedDefs'] is False and info['gacha']['hiddenProb'] == 0.001 and info['gacha']['ratesNormal'].get('hidden') == 0.001, {'gacha': info['gacha']})
            chk('세아 3D 감상 갤러리 칩 등록 (46종 · sea 칩)', sd.get('galleryChip') and sd.get('galleryChipN') == 46, {'chip': sd.get('galleryChip'), 'n': sd.get('galleryChipN')})
            chk('세아 HD 감상 스킵 등록 (HD 텍스처 미보유 → 404 0)', sd.get('hdSkip') is True, sd.get('hdSkip'))
            # 4-1) 3D 감상 closeup — 세아 + 부유 금장 성서
            s.ev("window.__JIU3D__.v5644.tpUV(0.50, 0.60)") if False else None
            s.ev("window.__JIU3D__.setView && window.__JIU3D__.setView('closeup')")
            s.ev("window.__JIU3D__.v5645.selectSea()")
            s.pg.wait_for_timeout(2400)
            bk = s.ev("window.__JIU3D__.v5645.book()")
            chk('세아 3D 감상 로드 · 부유 금장 성서 부착 (LeftHand 소켓 · 8파트)', bk.get('attached') and bk.get('boneShort') == 'LeftHand' and 'LeftHand' in (bk.get('boneName') or '') and (bk.get('socketParent') or '') == 'mixamorigLeftHand' and (bk.get('parts') or 0) >= 8, {k: bk.get(k) for k in ('attached', 'boneShort', 'boneName', 'socketParent', 'parts')})
            chk('성서 오프셋 (0.006,0.083,0.020) m · 크기 0.17×0.11×0.03 m · 0 크레딧', bk.get('offset') == [0.006, 0.083, 0.02] and bk.get('size') == {'w': 0.17, 'h': 0.11, 'thick': 0.03} and bk.get('credit') == 0 and bk.get('style') == 'pearl-white + champagne-gold', {k: bk.get(k) for k in ('offset', 'size', 'credit', 'style', 'palmRoot', 'posRoot')})
            chk('성광 — 진주 화이트 코어 + 샴페인 골드 글로우 스프라이트 + 성광 파티클 12', bk.get('halo') and bk.get('core') and bk.get('motes') == 12, {k: bk.get(k) for k in ('halo', 'core', 'motes', 'haloOpacity')})
            chk('성서가 카메라를 향함 (페이지 법선·카메라 내적 dotCam ≥ 0.90)', (bk.get('dotCam') or 0) >= 0.90, {'dotCam': bk.get('dotCam'), 'normalWorld': bk.get('normalWorld'), 'bookWorld': bk.get('bookWorld'), 'handWorld': bk.get('handWorld')})
            chk('성서가 손바닥 위에 부유 (손↔책 거리 0.06~0.16 m · 손 자세 추종)', 0.06 <= (bk.get('distHandToBook') or 0) <= 0.16, {'dist': bk.get('distHandToBook'), 'palmRoot': bk.get('palmRoot'), 'posRoot': bk.get('posRoot')})
            b1 = s.ev("window.__JIU3D__.v5645.book()")
            s.pg.wait_for_timeout(420)
            b2 = s.ev("window.__JIU3D__.v5645.book()")
            chk('성서 부유 애니메이션 동작 (tick — 회전/글로우 매 프레임 변화)', b1.get('groupRot') != b2.get('groupRot') or b1.get('haloOpacity') != b2.get('haloOpacity'), {'r1': b1.get('groupRot'), 'r2': b2.get('groupRot'), 'o1': b1.get('haloOpacity'), 'o2': b2.get('haloOpacity')})
            card = s.ev("document.getElementById('galleryCard') ? document.getElementById('galleryCard').textContent : null")
            chk('3D 감상 카드 — «세아» 히든 · 성녀(마법사 계열) · 171cm · 등장식 0% · 부유 금장 성서 별도 3D · 가챠 미연결', bool(card and '세아' in card and '히든' in card and '마법사 계열' in card and '등장식 0%' in card and '부유 금장 성서' in card and '가챠 미연결' in card), card)
            s.pg.click('#zoomSeg button[data-zoom="0"]')
            s.pg.wait_for_timeout(700)
            s.pg.screenshot(path=OUT + '/shot_sea_gallery_closeup.png')
            bkz = s.ev("window.__JIU3D__.v5645.book()")
            chk('속사/성서 시각 캡처 — 갤러리 근접 상태 dotCam 유지(≥0.90)', (bkz.get('dotCam') or 0) >= 0.90, {'dotCam': bkz.get('dotCam')})

            # 4-2) 실게임 테스트 스폰 (파티원으로 출격)
            s.ev("window.__JIU3D__.setView('battle')")
            s.pg.wait_for_timeout(300)
            spawn = s.ev("window.__JIU3D__.v5645.testSpawn()")
            chk('세아 테스트 스폰 — buildCompanion 명시적 key=sea 경로 (hidden · 세아 · 마법사)', bool(spawn and spawn.get('key') == 'sea' and spawn.get('name') == '세아' and spawn.get('grade') == 'hidden' and spawn.get('skillClass') == '마법사' and spawn.get('motion') == 'mage'), spawn)
            s.ev("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt = Date.now() + 600000;")
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return true;})()")
            s.ev("window.__JIU3D__.v5644.tpUV(0.62, 0.62)")
            s.pg.wait_for_timeout(500)
            s.ev("window.__JIU3D__.v5644.tpParty(1, -1.26, -0.60)")
            s.pg.wait_for_timeout(1500)
            s.ev("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt = Date.now() + 600000;")
            party = s.ev("window.__JIU3D__.v5644.party()")
            seau = next((x for x in party if x.get('key') == 'sea'), None)
            chk('실게임 필드 — 세아가 파티원으로 출격 (검성 리더 + 세아 · walk=1)', bool(seau and seau.get('walk') == 1 and seau.get('name') == '세아' and len(party) == 2), party)
            s.pg.wait_for_timeout(300)
            bkf = s.ev("window.__JIU3D__.v5645.book()")
            chk('필드 세아 유닛에 부유 성서 부착 (gallery=false · worldScale 반영 · 페이지 법선 카메라 향함)', bkf.get('attached') and bkf.get('gallery') is False and (bkf.get('dotCam') or 0) >= 0.80, {k: bkf.get(k) for k in ('attached', 'gallery', 'unitKind', 'dotCam', 'bookWorld', 'handWorld', 'worldScaleY', 'distHandToBook')})
            mini = s.ev("(()=>{const n=document.getElementById('mscName'); const f=document.getElementById('mscFace'); return {name: n ? n.textContent : null, faceTag: f ? f.tagName : null, faceSrc: f && f.getAttribute ? f.getAttribute('src') : null, faceW: f ? (f.naturalWidth || 0) : 0};})()")
            chk('파티원 미니 상태창 — 세아 표시 · sea.webp 초상화 로드(404 0)', bool(mini and '세아' in (mini.get('name') or '') and 'sea.webp' in (mini.get('faceSrc') or '') and (mini.get('faceW') or 0) > 0), mini)
            s.pg.wait_for_timeout(2900)   # 합류 말풍선(2.7s) 소거 후 프리뷰 컷
            s.ev("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt = Date.now() + 600000; window.__JIU3D__.v5644.tpParty(1, -1.26, -0.60)")
            s.pg.wait_for_timeout(350)
            bkf2 = s.ev("window.__JIU3D__.v5645.book()")
            chk('필드 프리뷰 컷 직전 재확인 — 세아+성서 그대로 (gallery=false · dotCam ≥ 0.80)', bkf2.get('attached') and bkf2.get('gallery') is False and (bkf2.get('dotCam') or 0) >= 0.80, {k: bkf2.get(k) for k in ('attached', 'gallery', 'dotCam', 'bookWorld', 'handWorld')})
            s.pg.screenshot(path=OUT + '/shot_sea_field.png')

            # 4-3) 가챠·밸런스 안전성 — hidden 랜덤 400회에 sea 0 · 세이렌/검성만 50:50
            rolls = s.ev("window.__JIU3D__.v5645.hiddenRolls(400)")
            keys = rolls.get('keys') or {}
            chk('hidden 랜덤 뽑기 400회 — sea 0회 · 세이렌/검성만 (기존 확률 훼손 0)', rolls.get('seaCount') == 0 and set(keys.keys()) <= {'seiren', 'sword_saint_v4'} and keys.get('seiren', 0) >= 120 and keys.get('sword_saint_v4', 0) >= 120, rolls)

            # ── 5) 회귀 — bridge_v1 · 미니 상태창 토글 · 여정 바 ────────────
            # 5-1) bridge_v1 마스크·동쪽 아크 도보 좌표
            s.ev("window.__JIU3D__.switchMap('bridge', {force:true})")
            s.pg.wait_for_timeout(2600)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return true;})()")
            mnb = s.ev("window.__JIU3D__.v5644.mapNow()")
            chk('회귀 bridge_v1 — 맵 전환 · 마스크/nav 준비', mnb.get('map') == 'bridge' and mnb.get('navReady'), {'map': mnb.get('map'), 'navReady': mnb.get('navReady')})
            try:
                TP = json.load(open(os.path.join(W44, 'bridge', 'test_points.json')))
                east = TP['east'][::2]
                bwalk = []
                for (px, py) in east:
                    bwalk.append(s.ev(f"window.__JIU3D__.v5644.walkAt({px/4224.0}, {py/2376.0})"))
                chk('회귀 bridge_v1 동쪽 아크 5지점 walk=1 (실제 돌바닥)', all(x.get('walk') == 1 for x in bwalk), bwalk)
            except Exception as e:
                chk('회귀 bridge_v1 동쪽 아크 5지점 walk=1 (실제 돌바닥)', False, repr(e))

            # 5-2) 미니 상태창 — 접기 토글 + 스킬 슬롯 ON/OFF 토글
            s.ev("window.__JIU3D__.switchMap('island', {force:true})")
            s.pg.wait_for_timeout(2000)
            s.ev("window.__JIU3D__.v5644.tpUV(0.50, 0.60)")
            s.pg.wait_for_timeout(800)
            s.ev("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt = Date.now() + 600000;")
            ms0 = s.ev("(()=>{const m=document.getElementById('miniStatus'); return {folded:m.classList.contains('folded'), foldTxt:document.getElementById('msFold').textContent};})()")
            s.pg.click('#msFold')
            s.pg.wait_for_timeout(250)
            ms1 = s.ev("(()=>{const m=document.getElementById('miniStatus'); return {folded:m.classList.contains('folded'), foldTxt:document.getElementById('msFold').textContent};})()")
            s.pg.click('#msFold')
            s.pg.wait_for_timeout(250)
            ms2 = s.ev("(()=>{const m=document.getElementById('miniStatus'); return {folded:m.classList.contains('folded'), foldTxt:document.getElementById('msFold').textContent};})()")
            chk('#miniStatus 접기 토글 — 클릭 시 folded/+ ↔ 원복', (ms1.get('folded') != ms0.get('folded')) and ms2.get('folded') == ms0.get('folded') and ms1.get('foldTxt') in ('+', '−'), {'s0': ms0, 's1': ms1, 's2': ms2})
            lead_cid = s.ev("(()=>{const A=window.__JIU3D__; return A.v5644.party()[0].cid;})()")
            dom0 = s.ev("window.__JIU3D__.v5644.skillDom('#msSkillGrid')")
            first_q = next((x['q'] for x in (dom0 or []) if 'locked' not in x['cls'] and 'empty' not in x['cls']), None)
            if first_q:
                s.pg.click(f"#msSkillGrid .ms-q[data-q=\"{first_q}\"]")
                s.pg.wait_for_timeout(320)
                d_off = s.ev("window.__JIU3D__.v5644.skillDom('#msSkillGrid')")
                e_off = next((x for x in d_off if x['q'] == first_q), {})
                s.pg.click(f"#msSkillGrid .ms-q[data-q=\"{first_q}\"]")
                s.pg.wait_for_timeout(320)
                d_on = s.ev("window.__JIU3D__.v5644.skillDom('#msSkillGrid')")
                e_on = next((x for x in d_on if x['q'] == first_q), {})
                chk('#miniStatus 스킬 슬롯 토글 — 탭 OFF(배지) ↔ 재탭 ON', e_off.get('auto') == 'off' and 'auto-off' in (e_off.get('cls') or '') and bool(e_off.get('offBadge')) and e_on.get('auto') == 'on', {'q': first_q, 'off': e_off, 'on': e_on})
            else:
                chk('#miniStatus 스킬 슬롯 토글 — 탭 OFF(배지) ↔ 재탭 ON', False, {'dom': dom0})

            # 5-3) 여정 바 (미니맵 바로 위 · ⚙ · N/M)
            jr = s.ev("window.__JIU3D__.v5644.journey()")
            jb = s.ev("window.__JIU3D__.v5644.journeyBarDom()")
            chk('회귀 여정 바 — 미니맵 바로 위 1줄 + ⚙ + 진행 N/M · 58 여정 로드', bool(jb and jb.get('aboveMinimap') and jb.get('gear') and (jb.get('w') or 0) > 80) and bool(jr.get('loaded')) and jr.get('items') == 58 and '/' in (jb.get('num') or ''), {'bar': jb, 'items': jr.get('items'), 'active': (jr.get('active') or {}).get('id')})

        except Exception as e:
            res['error'] = repr(e)
            print('EXC', repr(e))
        finally:
            res['consoleErrors'] = s.errs[:10]
            res['bad404'] = s.bad[:10]
            try:
                _we = s.ev("window.__errors || []")
            except Exception:
                _we = ['eval_failed']
            chk('내부 루프 __errors 0', len(_we) == 0, _we[:5])
            chk('콘솔 오류 0', len(s.errs) == 0, s.errs[:3])
            chk('404 0', len(s.bad) == 0, s.bad[:3])
            json.dump(res, open(OUT + '/verify_local_v5645.json', 'w'), ensure_ascii=False, indent=1)
            s.close()
    passed = sum(1 for v in P.values() if v['pass'])
    print(f'\n== {passed}/{len(P)} PASS ==')
    return 0 if passed == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
