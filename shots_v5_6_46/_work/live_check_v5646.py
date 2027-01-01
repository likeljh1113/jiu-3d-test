#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.46 라이브(Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/ (2세션: S1 맵·장판·세아 전투 / S2 정령 5속성·부활·회귀)."""
import sys, os, json, time, urllib.request, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5646 import Session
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
        print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))

    # ── HTTP 200 + sha (배포 자산 = 로컬과 동일 해시) ──
    for nm, path, want16 in [
            ('aura_webp', 'assets/vfx/sea_sanctuary_aura.webp?v=5646', '9cae5e570b4cc4f4'),
            ('hymn_webp', 'assets/vfx/sea_hymn_4x4_sheet.webp?v=5646', '230905beaaee822d'),
            ('grace_webp', 'assets/vfx/sea_grace_4x4_sheet.webp?v=5646', '5e36b1a1cd8f1cbf'),
            ('icon_sea_hymn', 'assets/icons/icon_sea_hymn.webp?v=5646', '0cd965704fbe9bed'),
            ('icon_sea_grace', 'assets/icons/icon_sea_grace.webp?v=5646', 'fb177c8f84a88bc1'),
            ('icon_spirit_summon', 'assets/icons/icon_spirit_summon.webp?v=5646', None),
            ('bridge_walk_mask', 'assets/maps/bridge_v1/walkable_mask.png?v=5646', 'ea25a8a3d5fbb5b6'),
            ('silver_walk_mask', 'assets/maps/silver_v4/walkable_mask.png?v=5646', '7f51cb7b5e2a5092'),
            ('silver_shade_mask', 'assets/maps/silver_v4/shade_occl_mask.png?v=5646', '5c44361c44fdd263'),
            ('gateway_walk_mask', 'assets/maps/gateway_v4/walkable_mask.png?v=5646', '91c0ac82590fae0a'),
            ('gateway_shade_mask', 'assets/maps/gateway_v4/shade_occl_mask.png?v=5646', '935a9e5db6bbdf17')]:
        st, body = http(LIVE + path)
        h16 = hashlib.sha256(body).hexdigest()[:16] if st == 200 else None
        chk('라이브 HTTP 200 ' + nm + ' (+sha)', st == 200 and (want16 is None or h16 == want16), {'status': st, 'bytes': len(body) if st == 200 else None, 'sha16': h16})
    for nm in ['bridge_v1', 'silver_v4', 'gateway_v4']:
        st, body = http(LIVE + f'assets/maps/{nm}/mask_meta.json?v=5646')
        ok = False
        try:
            mm = json.loads(body); ok = st == 200 and mm.get('ver') == '5646' and mm.get('version') == 'v5.6.46'
        except Exception:
            pass
        chk('라이브 mask_meta ' + nm + ' ver 5646', ok, {'status': st})
    st, body = http(LIVE + 'assets/jiu3d_continent_v5621.js?v=5646')
    cjs = body.decode('utf-8', 'ignore') if st == 200 else ''
    chk('라이브 JIU_CONTINENT — cherry_south spawn/anchor0/camp0 0.81278 · 0.75 · 구 0.70327 0', st == 200 and '"spawn":[0.81278,0.75]' in cjs and '"anchors":[[0.81278,0.75]' in cjs and '{"u":0.81278,"v":0.75,"size":2}' in cjs and '0.70327' not in cjs, {'status': st})

    with sync_playwright() as pw:
        def new_page():
            br = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
            ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
            pg = ctx.new_page()
            errs = []; bad = []
            pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
            pg.on('response', lambda r: bad.append(f'{r.status} {r.url[:120]}') if r.status >= 400 else None)
            s = Session.__new__(Session); s.pg = pg; s.errs = errs; s.bad = bad
            pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'v5646live')
            pg.wait_for_timeout(500)
            if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
                pg.click('#btnNameStart')
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pg.wait_for_timeout(900)
            for _ in range(30):
                stt = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
                if stt.get('open'):
                    pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
                if stt.get('playing'): break
                pg.wait_for_timeout(150)
            for _ in range(40):
                tv = pg.evaluate("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
                if not tv: break
                try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
                except Exception: pass
                pg.wait_for_timeout(250)
            pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            pg.wait_for_timeout(600)
            return br, ctx, pg, s

        # ══════════ S1 — 버전 · P0 3맵 · cherry · 성역 장판(감상/전투) · 세아 스킬 ══════════
        br1, ctx1, pg1, s1 = new_page()
        try:
            ev = lambda js: s1.ev(js)
            info = ev("window.__JIU3D__.v5646.info()")
            chk('라이브 title/badge v5.6.46', 'v5.6.46' in (info.get('title') or '') and info.get('badge') == '3D · v5.6.46', {'title': info.get('title'), 'badge': info.get('badge')})
            chk('라이브 MASK_SRC bridge/silver/highway 5646', info['maskVer'].get('bridge') == '5646' and info['maskVer'].get('silver_citadel') == '5646' and info['maskVer'].get('highway') == '5646', info.get('maskVer'))
            chk('라이브 세아 고유 「성서의 찬가」 · 「은혜의 빛줄기」 · 「정령 소환」 등록', (info.get('seaUnique') or {}).get('id') == 'sea_hymn_of_scripture' and (info.get('grace') or {}).get('id') == 'sea_grace_ray' and (info.get('spirit') or {}).get('id') == 'spirit_summon' and (info.get('hymnArt') or '').endswith('sea_hymn_4x4_sheet.webp?v=5646'), {'uq': (info.get('seaUnique') or {}).get('name'), 'grace': (info.get('grace') or {}).get('name'), 'spirit': (info.get('spirit') or {}).get('name')})

            # bridge_v1
            ev("window.__JIU3D__.switchMap('bridge', { force: true })")
            try:
                pg1.wait_for_function("(()=>{const A=window.__JIU3D__; const m=A.v5644.mapNow(); return m.map==='bridge' && m.navReady===true && A.v5644.walkAt(0.03,0.86239).walk!==null;})()", timeout=40000)
            except Exception:
                pass
            pg1.wait_for_timeout(1000)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            bp = [(0.935133, 0.820707), (0.942235, 0.833333), (0.9375, 0.816498), (0.932765, 0.829125)]
            bw = [ev(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in bp]
            w0 = ev("window.__JIU3D__.v5644.walkAt(0.03, 0.86239)"); e1 = ev("window.__JIU3D__.v5644.walkAt(0.97034, 0.8424)")
            nd = ev(f"window.__JIU3D__.v5644.navDebug({w0['x']},{w0['z']},{e1['x']},{e1['z']})")
            npp = ev(f"window.__JIU3D__.v5644.navPath({w0['x']},{w0['z']},{e1['x']},{e1['z']})")
            chk('라이브 bridge_v1 동측 상판 덱 4점 walk=1 + 서단↔동단 동일 본토 nav · A*', all(x.get('walk') == 1 for x in bw) and bool(nd and nd.get('cs') is not None and nd.get('cs') == nd.get('cg')) and (npp.get('len') or 0) >= 3, {'walk': [x.get('walk') for x in bw], 'cs': (nd or {}).get('cs'), 'cg': (nd or {}).get('cg'), 'pathLen': npp.get('len')})
            ev("window.__JIU3D__.v5644.tpUV(0.9375, 0.816498)"); pg1.wait_for_timeout(1200)
            ev("window.__JIU3D__.v5617.duel.hideAppeal && window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            pg1.screenshot(path=OUT + '/live_bridge_east.png')

            # silver_v4
            ev("window.__JIU3D__.switchMap('silver_citadel', { force: true })")
            try:
                pg1.wait_for_function("(()=>{const A=window.__JIU3D__; const m=A.v5644.mapNow(); return m.map==='silver_citadel' && m.navReady===true && A.v5644.walkAt(0.92768,0.98843).walk!==null;})()", timeout=40000)
            except Exception:
                pass
            pg1.wait_for_timeout(1200)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            st_pts = [(0.97881, 0.98758), (0.92768, 0.98843), (0.9441, 0.9642), (0.96, 0.97)]
            sw = [ev(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in st_pts]
            for _ in range(6):
                if all(x.get('walk') == 1 for x in sw) and ev("window.__JIU3D__.v5644.mapNow().navReady"):
                    break
                pg1.wait_for_timeout(900); sw = [ev(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in st_pts]
            c0 = ev("window.__JIU3D__.v5644.walkAt(0.32438, 0.45455)"); t1 = ev("window.__JIU3D__.v5644.walkAt(0.97881, 0.98758)")
            nds = ev(f"window.__JIU3D__.v5644.navDebug({c0['x']},{c0['z']},{t1['x']},{t1['z']})")
            chk('라이브 silver_v4 s_temple 4점 walk=1 + 성채 광장↔s_temple 동일 본토 nav', all(x.get('walk') == 1 for x in sw) and bool(nds and nds.get('cs') is not None and nds.get('cs') == nds.get('cg')), {'walk': [x.get('walk') for x in sw], 'cs': (nds or {}).get('cs'), 'cg': (nds or {}).get('cg')})
            ev("window.__JIU3D__.v5644.tpUV(0.92768, 0.98843)"); pg1.wait_for_timeout(1400)
            ev("window.__JIU3D__.v5617.duel.hideAppeal && window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            pg1.screenshot(path=OUT + '/live_silver_temple.png')

            # gateway_v4 고립 섬 0
            ev("window.__JIU3D__.switchMap('highway', { force: true })"); pg1.wait_for_timeout(2600)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            gw = [ev(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in [(0.0303, 0.3392), (0.052, 0.932), (0.31, 0.04)]]
            chk('라이브 gateway_v4 구 고립 섬 3점 walk=0', all(x.get('walk') == 0 for x in gw), [{'w': x.get('walk'), 's': x.get('shade')} for x in gw])

            # cherry_v3 스폰 교정
            ev("window.__JIU3D__.switchMap('cherry_path', { force: true })"); pg1.wait_for_timeout(2800)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            zn = ev("(()=>{const C=(window.JIU_CONTINENT&&window.JIU_CONTINENT.maps&&window.JIU_CONTINENT.maps.cherry_path)||null; if(!C) return null; const z=(C.zones||[]).find(x=>x.id==='cherry_south'); return z?{spawn:z.spawn,anchor0:z.anchors[0],camp0:z.camps[0]}:null; })()")
            cw1 = ev("window.__JIU3D__.v5644.walkAt(0.81278, 0.75)"); cwo = ev("window.__JIU3D__.v5644.walkAt(0.81278, 0.70327)")
            chk('라이브 cherry_v3 스폰 교정 — cherry_south (0.81278, 0.75) · 신 스폰 walk=1 · 구 좌표 물 위 walk=0', bool(zn and zn.get('spawn') == [0.81278, 0.75]) and cw1.get('walk') == 1 and cwo.get('walk') == 0, {'zone': zn, 'new': cw1.get('walk'), 'old': cwo.get('walk')})
            ev("window.__JIU3D__.v5644.tpUV(0.81278, 0.75)"); pg1.wait_for_timeout(1300)
            ev("window.__JIU3D__.v5617.duel.hideAppeal && window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            pg1.screenshot(path=OUT + '/live_cherry_spawn.png')

            # 세아 성역 장판 — 3D 감상
            ev("window.__JIU3D__.switchMap('island', { force: true })"); pg1.wait_for_timeout(2300)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
            ev("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); pg1.wait_for_timeout(600)
            ev("window.__JIU3D__.setView('closeup')"); ev("window.__JIU3D__.v5645.selectSea()"); pg1.wait_for_timeout(2600)
            au = ev("window.__JIU3D__.v5646.aura()")
            r1 = au.get('rotationDeg'); tt1 = time.time(); pg1.wait_for_timeout(2000); au2 = ev("window.__JIU3D__.v5646.aura()"); r2 = au2.get('rotationDeg'); tt2 = time.time()
            rate = (((r2 - r1) % 360.0)) / (tt2 - tt1)
            chk('라이브 3D 감상 성역 장판 — 1024² · 반경 10m/내부 5m · opacity 0.85~1.0 · 회전 0.6°/s', au.get('gallery') and au.get('visible') and au.get('textureLoaded') and au.get('texW') == 1024 and abs((au.get('radiusM') or 0) - 10) < 0.05 and abs((au.get('innerM') or 0) - 5) < 0.05 and 0.85 <= (au.get('opacity') or 0) <= 1 and 0.50 <= rate <= 0.70, {'radiusM': au.get('radiusM'), 'innerM': au.get('innerM'), 'opacity': au.get('opacity'), 'degPerSec': round(rate, 3)})
            pg1.screenshot(path=OUT + '/live_sea_gallery_aura.png')
            ev("window.__JIU3D__.v5646.setFocus(20)"); pg1.wait_for_timeout(120); aum = ev("window.__JIU3D__.v5646.aura()"); pg1.wait_for_timeout(1000); auf = ev("window.__JIU3D__.v5646.aura()")
            chk('라이브 5m 집중 트윈 — 0.1s 중간값 → 1.1s scale 0.5 · 반경 5m', 0.5 < aum.get('scale') < 1.0 and abs(auf.get('scale') - 0.5) < 0.002 and abs(auf.get('radiusM') - 5) < 0.03, {'mid': aum.get('scale'), 'final': auf.get('scale'), 'r': auf.get('radiusM')})
            pg1.screenshot(path=OUT + '/live_sea_gallery_focus5m.png')
            ev("window.__JIU3D__.v5646.setFocus(0)"); pg1.wait_for_timeout(900)

            # 세아 전투 — 힐 · 데미지 규칙 · 은혜의 빛줄기 · 스킬 습득
            ev("window.__JIU3D__.setView('battle')"); pg1.wait_for_timeout(300)
            sp = ev("window.__JIU3D__.v5645.testSpawn()"); seacid = sp.get('id')
            ev("window.__JIU3D__.v5617.duel.hideAppeal && window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            ev("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); pg1.wait_for_timeout(500)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
            ev("window.__JIU3D__.v5646.setCompLv('%s', 40)" % seacid); pg1.wait_for_timeout(500)
            inf2 = ev("window.__JIU3D__.v5646.info()")
            sl0 = (inf2.get('seaSlots') or [{}])[0]
            chk('라이브 세아 슬롯 1번 = 「성서의 찬가」 cdMax 43200 · 자동 목록 main 없음', sl0.get('id') == 'sea_hymn_of_scripture' and sl0.get('cdMax') == 43200 and inf2.get('seaDefs') == [], {'slot0': sl0, 'defs': inf2.get('seaDefs')})
            aub = ev("window.__JIU3D__.v5646.aura()")
            ev("window.__JIU3D__.v5646.setPartyPos('karina', 0.78, 0)"); ev("window.__JIU3D__.v5646.setPartyHp('karina', 0.4)"); ev("window.__JIU3D__.v5646.setPartyHp('%s', 0.4)" % seacid)
            h1 = ev("window.__JIU3D__.v5646.auraHealNow()")
            hit = lambda h, cid: next((x for x in ((h or {}).get('hits') or []) if x.get('cid') == cid), None)
            k1 = hit(h1, 'karina'); s1h = hit(h1, seacid)
            ev("window.__JIU3D__.v5646.setPartyPos('karina', 2.734, 0)"); ev("window.__JIU3D__.v5646.setPartyHp('karina', 0.4)")
            h2 = ev("window.__JIU3D__.v5646.auraHealNow()"); k2 = hit(h2, 'karina')
            chk('라이브 성역 장판 실전투 — active(ownerCid=세아) · 2m 아군 3%/본인 5% · 7m 아군 1.5%', aub.get('active') and aub.get('ownerCid') == seacid and abs((aub.get('radiusM') or 0) - 10) < 0.05 and bool(k1 and k1.get('pctPct') == 3 and k1.get('healed') == max(1, round(k1.get('hpMax') * 0.03))) and bool(s1h and s1h.get('pctPct') == 5) and bool(k2 and k2.get('zone') == 'outer10m' and k2.get('pctPct') == 1.5), {'aura': {k: aub.get(k) for k in ('active', 'ownerCid', 'radiusM')}, 'ally2m': k1, 'self': s1h and {k: s1h.get(k) for k in ('pctPct', 'healed')}, 'ally7m': k2 and {k: k2.get(k) for k in ('zone', 'pctPct', 'healed')}})
            ev("window.__JIU3D__.v5646.setPartyPos('karina', 0.78, 0)")
            pg1.wait_for_timeout(3300)
            pg1.screenshot(path=OUT + '/live_sea_field_aura.png')
            ev("window.__JIU3D__.debugSpawnAtOffset('orc', 1.5, 0.3)"); pg1.wait_for_timeout(300)
            pb = ev("window.__JIU3D__.v5646.probeSeaHit('%s', false, 40)" % seacid); ps = ev("window.__JIU3D__.v5646.probeSeaHit('%s', true, 40)" % seacid)
            try:
                obs = ps['meanDmg'] / pb['meanDmg']; exp = (ps['skillPow'] * 0.70) / (pb['atk'] * 1.15); rok = abs(obs - exp) / exp < 0.12
            except Exception:
                obs = exp = None; rok = False
            chk('라이브 세아 패시브 데미지 — 기본 ×1.15 · 스킬 ×0.70 실제 적용', bool(pb.get('ok') and ps.get('ok') and pb.get('last', {}).get('basicMul') == 1.15 and ps.get('last', {}).get('magicMul') == 0.7 and rok), {'basic': pb.get('meanDmg'), 'skill': ps.get('meanDmg'), 'obs': round(obs, 3) if obs else None, 'exp': round(exp, 3) if exp else None})
            ev("window.__JIU3D__.v5646.setPartyHp('%s', 0.25)" % seacid)
            gc = ev("window.__JIU3D__.v5646.graceCast('%s')" % seacid); gcr = gc.get('grace') or {}
            chk('라이브 「은혜의 빛줄기」 세아 100% — 방어 +5 · HP 60~90 회복 · 4×4 플립북', gcr.get('isSea') and gcr.get('defAdd') == 5 and 60 <= (gcr.get('healRoll') or 0) <= 90 and (gcr.get('healed') or 0) >= 1 and (gc.get('flip') or {}).get('sheet') == 'assets/vfx/sea_grace_4x4_sheet.webp', {k: gcr.get(k) for k in ('defAdd', 'healRoll', 'healed', 'hpBefore', 'hpAfter')})
            ev("window.__JIU3D__.v5646.grantBook('book_s_sea_grace_ray', 2)"); ev("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 2)")
            lg1 = ev("window.__JIU3D__.v5646.learn('%s', 'book_s_sea_grace_ray')" % seacid); lg2 = ev("window.__JIU3D__.v5646.learn('%s', 'book_s_spirit_summon')" % seacid)
            chk('라이브 세아 스킬북 습득 — 은혜의 빛줄기 · 정령 소환(각인 세아=어둠 제외 4속성)', lg1.get('ok') and lg2.get('ok') and lg2.get('elementPool') == ['fire', 'lightning', 'frost', 'holy'] and lg2.get('element') != 'dark', {'grace': lg1.get('ok'), 'spirit': lg2.get('ok'), 'el': lg2.get('element'), 'pool': lg2.get('elementPool')})
            ev("window.__JIU3D__.v5646.loadSpiritModel()"); pg1.wait_for_timeout(1500)
            ev("window.__JIU3D__.v5646.setElement('%s', 'fire')" % seacid); pg1.wait_for_timeout(250); ev("window.__JIU3D__.v5646.forceSpirit('%s')" % seacid); pg1.wait_for_timeout(600)
            spf = (ev("window.__JIU3D__.v5646.spirits()") or [{}])[0]
            chk('라이브 정령 소환 3D — blizzard_spirit 리컬러(fire) · shadowBlob OFF · castShadow 0 · floatBone', spf.get('kind') == 'blizzard_spirit' and (spf.get('tint') or {}).get('applied') == 1 and spf.get('matCacheKey') == 'jiuElementalTint_v1_ramp' and spf.get('aoVisible') is False and spf.get('castShadowN') == 0 and (spf.get('floatTicks') or 0) >= 1, {k: spf.get(k) for k in ('el', 'hex', 'tint', 'aoVisible', 'castShadowN', 'floatTicks')})
            rolls_sea = ev("window.__JIU3D__.v5646.rollElementsTest('sea', 160)"); rolls_mage = ev("window.__JIU3D__.v5646.rollElementsTest('arin', 240)")
            chk('라이브 각인 뽑기 — 세아 160회 어둠 0·4속성 / 일반 마법사 240회 5속성 전부', (rolls_sea.get('dist') or {}).get('dark', 0) == 0 and set((rolls_sea.get('dist') or {}).keys()) == {'fire', 'lightning', 'frost', 'holy'} and set((rolls_mage.get('dist') or {}).keys()) == {'fire', 'lightning', 'frost', 'holy', 'dark'}, {'sea': rolls_sea.get('dist'), 'mage': rolls_mage.get('dist')})
            rolls_h = ev("window.__JIU3D__.v5645.hiddenRolls(300)")
            chk('라이브 hidden 랜덤 300회 — sea 0회 (가챠 미연결 유지)', rolls_h.get('seaCount') == 0, {k: rolls_h.get(k) for k in ('seaCount',)})
            we = ev("window.__errors || []")
            chk('S1 라이브 내부 __errors 0', len(we) == 0, we[:3])
        except Exception as e:
            res['error_s1'] = repr(e); print('EXC s1', repr(e))
        finally:
            chk('S1 라이브 콘솔 오류 0', len(s1.errs) == 0, s1.errs[:3])
            chk('S1 라이브 404 0', len(s1.bad) == 0, s1.bad[:3])
            json.dump(res, open(OUT + '/live_check_v5646.json', 'w'), ensure_ascii=False, indent=1)
            ctx1.close(); br1.close()

        # ══════════ S2 — 정령 5속성 실동작 · 유저 지정 부활 12h · 회귀 ══════════
        br2, ctx2, pg2, s2 = new_page()
        try:
            ev = lambda js: s2.ev(js)
            ev("window.__JIU3D__.setView('battle')")
            ev("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); pg2.wait_for_timeout(700)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
            seasp = ev("window.__JIU3D__.v5645.testSpawn()"); seacid = seasp.get('id')
            ev("window.__JIU3D__.v5617.duel.hideAppeal && window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            ev("window.__JIU3D__.v5646.setCompLv('%s', 40)" % seacid); pg2.wait_for_timeout(400)
            # 세아 × 신성 시너지
            ev("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 2)")
            ev("window.__JIU3D__.v5646.learn('%s', 'book_s_spirit_summon')" % seacid)
            ev("window.__JIU3D__.v5646.loadSpiritModel()"); pg2.wait_for_timeout(1500)
            ev("window.__JIU3D__.v5646.setElement('%s', 'holy')" % seacid); pg2.wait_for_timeout(250); ev("window.__JIU3D__.v5646.forceSpirit('%s')" % seacid); pg2.wait_for_timeout(300)
            ev("window.__JIU3D__.debugSpawnAtOffset('orc', 1.3, 0.2)"); pg2.wait_for_timeout(3200)
            ssp = (ev("window.__JIU3D__.v5646.spirits()") or [{}])[0]; ha = (ev("window.__JIU3D__.v5646.last()") or {}).get('holyAtk') or {}
            chk('라이브 세아 × 신성 정령 시너지 — 0.45 계수 · 2.5s 간격(0.5× 공속) 기본 공격', ssp.get('el') == 'holy' and ((ssp.get('counters') or {}).get('holyAtk') or 0) >= 1 and abs((ha.get('intervalSec') or 0) - 2.5) < 1e-6 and ha.get('speedMul') == 0.5, {'c': ssp.get('counters'), 'holyAtk': ha})
            ev("window.__JIU3D__.v5646.clearSpirits()")
            # 아린 5속성
            arin = ev("window.__JIU3D__.debugMakeComp('legend', 'arin')"); aid = arin.get('id')
            ev("window.__JIU3D__.debugSetParty(['%s'])" % aid); pg2.wait_for_timeout(800)
            ev("window.__JIU3D__.v5617.duel.hideAppeal && window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            ev("window.__JIU3D__.v5646.grantBook('book_s_sea_grace_ray', 2)")
            lg3 = ev("window.__JIU3D__.v5646.learn('%s', 'book_s_sea_grace_ray')" % aid); lg4 = ev("window.__JIU3D__.v5646.learn('%s', 'book_s_spirit_summon')" % aid)
            chk('라이브 아린 — 은혜의 빛줄기 · 정령 소환 습득(5속성 풀)', lg3.get('ok') and lg4.get('ok') and lg4.get('elementPool') == ['fire', 'lightning', 'frost', 'holy', 'dark'], {'el': lg4.get('element'), 'pool': lg4.get('elementPool')})
            ev("window.__JIU3D__.v5646.setPartyHp('%s', 0.25)" % aid)
            gc2 = ev("window.__JIU3D__.v5646.graceCast('%s')" % aid); g2 = gc2.get('grace') or {}
            chk('라이브 일반 마법사 「은혜의 빛줄기」 50% — 방어 +2~3 · HP 30~45', g2.get('factor') == 0.5 and g2.get('defAdd') in (2, 3) and 30 <= (g2.get('healRoll') or 0) <= 45 and (g2.get('healed') or 0) >= 1, {k: g2.get(k) for k in ('defAdd', 'healRoll', 'healed', 'factor')})
            ev("window.__JIU3D__.v5646.loadSpiritModel()"); pg2.wait_for_timeout(600)
            ev("window.__JIU3D__.debugSpawnAtOffset('orc', 1.2, 0.2)"); ev("window.__JIU3D__.v5646.clearSpirits()")
            colors = {}; beh = {}
            for el in ['fire', 'lightning', 'frost', 'holy', 'dark']:
                ev("window.__JIU3D__.v5646.setElement('%s', '%s')" % (aid, el)); pg2.wait_for_timeout(200)
                ev("window.__JIU3D__.v5646.forceSpirit('%s')" % aid); pg2.wait_for_timeout(250)
                if el in ('fire', 'frost'):
                    pg2.wait_for_timeout(3200)
                elif el == 'lightning':
                    pg2.wait_for_timeout(2800)
                elif el == 'holy':
                    ev("window.__JIU3D__.debugSpawnAtOffset('orc', 1.15, 0.25)"); pg2.wait_for_timeout(180)
                    ev("window.__JIU3D__.v5646.primeSpirit('%s', {tHoly: 29.9})" % aid); pg2.wait_for_timeout(500)
                elif el == 'dark':
                    ev("window.__JIU3D__.debugSpawnAtOffset('orc', 1.15, 0.25)"); pg2.wait_for_timeout(400)
                    ev("window.__JIU3D__.v5646.primeSpirit('%s', {tDark: 34.9})" % aid); pg2.wait_for_timeout(500)
                sp1 = (ev("window.__JIU3D__.v5646.spirits()") or [{}])[0]
                beh[el] = ev("window.__JIU3D__.v5646.last()")
                colors[el] = {'hex': sp1.get('hex'), 'ao': sp1.get('aoVisible'), 'castN': sp1.get('castShadowN'), 'applied': (sp1.get('tint') or {}).get('applied'), 'matKey': sp1.get('matCacheKey'), 'counters': sp1.get('counters')}
                if el == 'frost':
                    tid = ((beh['frost'].get('frost') or {}).get('targetId'))
                    beh['frostES'] = ev("window.__JIU3D__.v5646.enemyState(%s)" % json.dumps(tid))
                if el == 'dark':
                    tid2 = (((beh['dark'].get('darkDebuff') or {}).get('targetIds') or [None])[0])
                    ev("window.__JIU3D__.v5646.setEnemyAtk(%s, 20)" % json.dumps(tid2)); pg2.wait_for_timeout(150)
                    beh['darkES'] = ev("window.__JIU3D__.v5646.enemyState(%s)" % json.dumps(tid2))
                if el == 'fire':
                    pg2.screenshot(path=OUT + '/live_spirit_fire.png')
            chk('라이브 5속성 3D 리컬러 — tint 5종 적용 · shadowBlob OFF · castShadow 0 · 헥스 5색 + 카리나 딥 제이드와 무중복', all(v['applied'] == 1 and v['matKey'] == 'jiuElementalTint_v1_ramp' and v['ao'] is False and v['castN'] == 0 for v in colors.values()) and len({v['hex'] for v in colors.values()}) == 5 and '#4fffd0' not in {v['hex'] for v in colors.values()}, {k: (v['hex'], v['ao'], v['castN']) for k, v in colors.items()})
            chk('라이브 화염 — 3초마다 파이볼 1방 (1.60 · 실피해)', ((beh['fire'].get('fire') or {}).get('dmg') or 0) > 0 and (beh['fire'].get('fire') or {}).get('coef') == 1.6 and (colors['fire']['counters'] or {}).get('fire', 0) >= 1, beh['fire'].get('fire'))
            chk('라이브 번개 — 기본 공격(0.45) + 감전 도트', (colors['lightning']['counters'] or {}).get('lightning', 0) >= 1 and (colors['lightning']['counters'] or {}).get('shockTicks', 0) >= 1 and (beh['lightning'].get('lightning') or {}).get('coef') == 0.45, {'l': beh['lightning'].get('lightning'), 'c': colors['lightning']['counters']})
            chk('라이브 서리 — 아이스 미사일 2방(0.30) + 둔화(slowFactor 0.70)', (colors['frost']['counters'] or {}).get('frostMissiles', 0) >= 2 and (beh['frost'].get('frost') or {}).get('missiles') == 2 and abs(((beh.get('frostES') or {}).get('slowFactor') or 1) - 0.7) < 0.01, {'frost': beh['frost'].get('frost'), 'es': {k: (beh.get('frostES') or {}).get(k) for k in ('slowFactor',)}})
            chk('라이브 신성 — 30초마다 파티 방어 +5 · MR +10 (20초)', (colors['holy']['counters'] or {}).get('holyBuff', 0) >= 1 and (beh['holy'].get('holyBuff') or {}).get('def') == 5 and (beh['holy'].get('holyBuff') or {}).get('mr') == 10 and (beh['holy'].get('holyBuff') or {}).get('sec') == 20, beh['holy'].get('holyBuff'))
            chk('라이브 어둠 — 35초마다 적 공격력 −5 (20초 · atk 20→effAtk 15)', (colors['dark']['counters'] or {}).get('darkDebuff', 0) >= 1 and (beh.get('darkES') or {}).get('atk') == 20 and (beh.get('darkES') or {}).get('effAtk') == 15, {'rec': beh['dark'].get('darkDebuff'), 'es': (beh.get('darkES') or {})})
            chk('라이브 비세아 신성 — 시너지 기본 공격 0', (colors['holy']['counters'] or {}).get('holyAtk', 0) == 0, colors['holy']['counters'])
            ev("window.__JIU3D__.v5646.clearSpirits()")

            # 유저 지정 부활
            tf = ev("window.__JIU3D__.v5646.testFall('%s')" % aid); pg2.wait_for_timeout(400)
            fid = (tf.get('fallen') or [{}])[0].get('id') if tf.get('fallen') else None
            ev("window.__JIU3D__.debugSetParty(['%s'])" % seacid); pg2.wait_for_timeout(700)
            ev("window.__JIU3D__.v5617.duel.hideAppeal && window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            ev("window.__JIU3D__.v5646.setCompLv('%s', 40)" % seacid); pg2.wait_for_timeout(300)
            fh = ev("window.__JIU3D__.v5646.fallHtml()")
            chk('라이브 전몰 명단 — 「성서의 찬가」 유저 지정 부활 버튼(data-act=v5646-sea-revive) 렌더', 'data-act="v5646-sea-revive"' in (fh or '') and '성서의 찬가' in (fh or ''), {'hasBtn': 'data-act="v5646-sea-revive"' in (fh or '')})
            pg2.wait_for_timeout(3500)
            rh1 = ev("window.__JIU3D__.v5646.seaReviveInfo()")
            chk('라이브 3.5초 대기 — 자동 부활 0 (until null · remainMs 0)', rh1.get('until') is None and rh1.get('remainMs') == 0, {'until': rh1.get('until'), 'remainMs': rh1.get('remainMs')})
            actr = ev("window.__JIU3D__.debugSynthAct('v5646-sea-revive', {'id': '%s'})" % fid); pg2.wait_for_timeout(500)
            for _ in range(16):
                auf3 = ev("window.__JIU3D__.v5646.aura()")
                if abs((auf3.get('scale') or 1) - 0.5) < 0.01:
                    break
                pg2.wait_for_timeout(300)
            rh2 = ev("window.__JIU3D__.v5646.seaReviveInfo()"); lr = (ev("window.__JIU3D__.v5646.last()") or {}).get('seaRevive') or {}
            chk('라이브 유저 지정 부활 발동 — 12h 쿨 시작 · ledger 1건 manual-designation · trade 구조 · 장판 5m 집중', bool(lr.get('name') == '아린') and rh2.get('remainMs', 0) > 12 * 3600 * 1000 - 60000 and len(rh2.get('ledger') or []) == 1 and (rh2.get('ledger') or [{}])[0].get('via') == 'manual-designation' and (rh2.get('trade') or {}).get('tradeable') is True and (rh2.get('trade') or {}).get('serviceKey') == 'sea_revive' and auf3.get('focused') and abs((auf3.get('scale') or 1) - 0.5) < 0.01, {'act': actr, 'last': lr, 'remainSec': rh2.get('remainSec'), 'ledger': rh2.get('ledger'), 'focused': auf3.get('focused'), 'scale': auf3.get('scale')})
            ev("window.__JIU3D__.v5646.setFocus(0)")
            ev("window.__JIU3D__.debugSetParty(['%s'])" % aid); pg2.wait_for_timeout(600)
            tf2 = ev("window.__JIU3D__.v5646.testFall('%s')" % aid); fid2 = (tf2.get('fallen') or [{}])[0].get('id') if tf2.get('fallen') else None
            ev("window.__JIU3D__.debugSetParty(['%s'])" % seacid); pg2.wait_for_timeout(500)
            rr = ev("window.__JIU3D__.v5646.seaRevive('%s')" % fid2) if fid2 else {'error': 'no_fid2'}
            chk('라이브 12h 쿨타임 중 재시도 차단 (cooldown)', bool(rr.get('ok') is False and rr.get('reason') == 'cooldown' and (rr.get('cdMs') or 0) > 12 * 3600 * 1000 - 120000), {'fid2': fid2, 'rr': rr})

            # 회귀 — 여정 바 · #miniStatus 접기 · bridge 동쪽 아크
            jb = ev("window.__JIU3D__.v5644.journeyBarDom()"); jr = ev("window.__JIU3D__.v5644.journey()")
            chk('라이브 여정 바(미니맵 위 1줄 + ⚙ + 진행 N/M) · 58여정', bool(jb and jb.get('aboveMinimap') and jb.get('gear') and '/' in (jb.get('num') or '')) and jr.get('items') == 58, {'num': (jb or {}).get('num'), 'items': jr.get('items')})
            ms0 = ev("document.getElementById('miniStatus').classList.contains('folded')")
            pg2.click('#msFold'); pg2.wait_for_timeout(250)
            ms1 = ev("document.getElementById('miniStatus').classList.contains('folded')")
            pg2.click('#msFold'); pg2.wait_for_timeout(250)
            ms2 = ev("document.getElementById('miniStatus').classList.contains('folded')")
            chk('라이브 #miniStatus 접기 토글', ms1 != ms0 and ms2 == ms0, {'s0': ms0, 's1': ms1, 's2': ms2})
            ev("window.__JIU3D__.switchMap('bridge', { force: true })"); pg2.wait_for_timeout(2500)
            ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.setAuto(false); return 1})()")
            tp2 = ev("window.__JIU3D__.v5644.tpUV(%f, %f)" % (3100 / 4224.0, 1616 / 2376.0)); pg2.wait_for_timeout(400)
            pt2 = ev("window.__JIU3D__.v5644.party()")
            chk('라이브 bridge_v1 동쪽 아크 — 파티 전원 walk=1', bool(tp2 and tp2.get('walk') == 1 and all(x.get('walk') == 1 for x in pt2)), {'tp': tp2 and tp2.get('walk'), 'party': [(x['name'], x.get('walk')) for x in pt2]})
            we = ev("window.__errors || []")
            chk('S2 라이브 내부 __errors 0', len(we) == 0, we[:3])
        except Exception as e:
            res['error_s2'] = repr(e); print('EXC s2', repr(e))
        finally:
            chk('S2 라이브 콘솔 오류 0', len(s2.errs) == 0, s2.errs[:3])
            chk('S2 라이브 404 0', len(s2.bad) == 0, s2.bad[:3])
            json.dump(res, open(OUT + '/live_check_v5646.json', 'w'), ensure_ascii=False, indent=1)
            ctx2.close(); br2.close()
    passed = sum(1 for v in P.values() if v['pass'])
    print(f'\n== LIVE {passed}/{len(P)} PASS ==')
    return 0 if passed == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
