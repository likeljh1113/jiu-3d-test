#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.46 로컬 검증 (Playwright) — 세아 성역 장판(10m↔5m·회전·호흡)·스킬 2종·유저 지정 부활 12h · P0 3맵 마스크 + cherry 스폰 · 정령 소환 5속성(6색 무중복) · 회귀.
실측 결과: verify_local_v5646.json + 스크린샷 shot_*.png · 콘솔 0 · __errors 0 · 404 0."""
import sys, os, json, time, re, hashlib, subprocess, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5646 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright

PORT = 8993
OUT = os.path.dirname(os.path.abspath(__file__))
SRC = '/workspace/work/aden-idle-rpg'
NODE = '/workspace/.local/lib/python3.12/site-packages/playwright/driver/node'

EXPECT = {
    'assets/vfx/sea_hymn_4x4_sheet.webp': '230905beaaee822d',
    'assets/vfx/sea_grace_4x4_sheet.webp': '5e36b1a1cd8f1cbf',
    'assets/icons/icon_sea_hymn.webp': '0cd965704fbe9bed',
    'assets/icons/icon_sea_grace.webp': 'fb177c8f84a88bc1',
    'assets/vfx/sea_sanctuary_aura.webp': '9cae5e570b4cc4f4',
    'assets/maps/bridge_v1/walkable_mask.png': 'ea25a8a3d5fbb5b6',
    'assets/maps/bridge_v1/shade_occl_mask.png': '73146cfc23b278cf',
    'assets/maps/silver_v4/walkable_mask.png': '7f51cb7b5e2a5092',
    'assets/maps/silver_v4/shade_occl_mask.png': '5c44361c44fdd263',
    'assets/maps/gateway_v4/walkable_mask.png': '91c0ac82590fae0a',
    'assets/maps/gateway_v4/shade_occl_mask.png': '935a9e5db6bbdf17',
}


def http_get(url, timeout=25):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:120]


def main():
    srv = start_server(PORT)
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
    P = res['checks']

    def chk(name, ok, detail=None):
        P[name] = {'pass': bool(ok), 'detail': detail}
        print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:330]))

    # ══════════ 0) 정적 — 자산 HTTP 200 + sha256 ══════════
    for path, want16 in EXPECT.items():
        st, body = http_get(f'http://127.0.0.1:{PORT}/{path}')
        h16 = hashlib.sha256(body).hexdigest()[:16] if st == 200 else None
        chk('HTTP200+sha ' + path.split('/')[-1], st == 200 and h16 == want16, {'status': st, 'bytes': len(body) if st == 200 else None, 'sha16': h16, 'want': want16})
    for nm, path in [('aura', 'assets/vfx/sea_sanctuary_aura.webp?v=5646'), ('hymn', 'assets/vfx/sea_hymn_4x4_sheet.webp?v=5646'),
                     ('grace', 'assets/vfx/sea_grace_4x4_sheet.webp?v=5646'), ('icon_hymn', 'assets/icons/icon_sea_hymn.webp?v=5646'),
                     ('icon_grace', 'assets/icons/icon_sea_grace.webp?v=5646'), ('icon_spirit', 'assets/icons/icon_spirit_summon.webp?v=5646'),
                     ('bridge_mask', 'assets/maps/bridge_v1/walkable_mask.png?v=5646'), ('silver_mask', 'assets/maps/silver_v4/shade_occl_mask.png?v=5646'),
                     ('gateway_mask', 'assets/maps/gateway_v4/walkable_mask.png?v=5646'), ('cherry_mask', 'assets/maps/cherry_v3/walkable_mask.png?v=5638')]:
        st, body = http_get(f'http://127.0.0.1:{PORT}/{path}')
        chk('HTTP 200 ' + nm + ' (?v=5646)', st == 200, {'status': st, 'bytes': len(body) if st == 200 else None})

    # ══════════ 0-1) 마스크 실측 (디스크) ══════════
    try:
        import numpy as np
        from PIL import Image
        from scipy import ndimage
        ST = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        WANT = {'bridge_v1': 10.82, 'silver_v4': 88.53, 'gateway_v4': 92.36}
        for nm, wf in WANT.items():
            w = np.array(Image.open(f'{ROOT}/assets/maps/{nm}/walkable_mask.png').convert('L'))
            s = np.array(Image.open(f'{ROOT}/assets/maps/{nm}/shade_occl_mask.png').convert('L'))
            lab, nc = ndimage.label(w > 127, structure=ST)
            inv = int(((w == 0) & (s > 8)).sum())
            meta = json.loads(open(f'{ROOT}/assets/maps/{nm}/mask_meta.json', encoding='utf-8').read())
            chk(f'{nm} 마스크 5646 실측 — 4224×2376 · 불변식 0px · 고립 섬 0(4-연결 1성분) · 보행 {wf}% · meta ver 5646',
                w.shape == (2376, 4224) and inv == 0 and nc == 1 and abs((w > 127).mean() * 100 - wf) < 0.02 and str(meta.get('ver')) == '5646' and meta.get('version') == 'v5.6.46',
                {'shape': list(w.shape), 'invariant': inv, 'components': int(nc), 'walk_pct': round(float((w > 127).mean() * 100), 3), 'ver': meta.get('ver'), 'version': meta.get('version')})
        # cherry mask at corrected spawn (0.81278,0.75) vs old (0.81278,0.70327)
        cw = np.array(Image.open(f'{ROOT}/assets/maps/cherry_v3/walkable_mask.png').convert('L'))
        cs = np.array(Image.open(f'{ROOT}/assets/maps/cherry_v3/shade_occl_mask.png').convert('L'))
        H, W = cw.shape

        def at(u, v):
            x = min(W - 1, max(0, int(round(u * (W - 1))))); y = min(H - 1, max(0, int(round(v * (H - 1)))))
            return int(cw[y, x]), int(cs[y, x])

        nw = at(0.81278, 0.75); old = at(0.81278, 0.70327)
        chk('cherry_v3 스폰 교정 실측 — 신 (0.81278, 0.75) walk=255 · shade 0 / 구 (0.81278, 0.70327) walk=0 (연못 물)', nw[0] == 255 and nw[1] == 0 and old[0] == 0, {'new': nw, 'old': old})
        cjs = open(f'{ROOT}/assets/jiu3d_continent_v5621.js', encoding='utf-8').read()
        chk('JIU_CONTINENT 정본 — cherry_south spawn/anchor0/camp0 0.81278 · 0.75 · 구 0.70327 잔존 0', '"spawn":[0.81278,0.75]' in cjs and '"anchors":[[0.81278,0.75]' in cjs and '{"u":0.81278,"v":0.75,"size":2}' in cjs and '0.70327' not in cjs)
        # 시트/아우라 규격
        for nm2, pth, mode in [('hymn', 'assets/vfx/sea_hymn_4x4_sheet.webp', 'rgba'), ('grace', 'assets/vfx/sea_grace_4x4_sheet.webp', 'rgba'), ('aura', 'assets/vfx/sea_sanctuary_aura.webp', 'rgba')]:
            im = Image.open(f'{ROOT}/{pth}')
            chk(f'{nm2} 시트 1024×1024 RGBA', im.size == (1024, 1024) and im.mode == 'RGBA', {'size': list(im.size), 'mode': im.mode})
        ic = Image.open(f'{ROOT}/assets/icons/icon_spirit_summon.webp')
        chk('정령 소환 아이콘 256×256', ic.size == (256, 256), {'size': list(ic.size), 'bytes': os.path.getsize(f'{ROOT}/assets/icons/icon_spirit_summon.webp')})
    except Exception as e:
        chk('마스크/시트 디스크 실측', False, repr(e))

    # ══════════ 0-2) 소스 레벨 + node --check ══════════
    try:
        html = open(f'{ROOT}/index.html', encoding='utf-8').read()
        chk('index.html ?v=5645 잔존 0 · ?v=5646 적용(≥55)', html.count('?v=5645') == 0 and html.count('?v=5646') >= 55, {'v5645': html.count('?v=5645'), 'v5646': html.count('?v=5646')})
        chk('index.html v5.6.45 제목/배지 잔존 0 · v5.6.46 제목/배지', ('v5.6.45 · 태초의 섬</title>' not in html) and ('3D · v5.6.45</span>' not in html) and ('3D · v5.6.46 · 태초의 섬</title>' in html) and ('3D · v5.6.46</span>' in html))
        chk('2405 스폰 교정 오버레이 · MASK_SRC ver 5646 ×3 · V5646 모듈 존재', 'window.__JIU_CONT_OVERLAY_5646__' in html and "ver: '5646'" in html and 'v5646Tick' in html and 'sea_hymn_of_scripture' in html and 'sea_grace_ray' in html and 'spirit_summon' in html)
        chk('추후 거래 설계 주석·구조(trade + ledger) 포함', '추후 유저 간 거래/대리 시전' in html and 'tradeable: true' in html and 'serviceKey: \'sea_revive\'' in html and 'tradeRef: null' in html and 'ledger' in html)
        scripts = re.findall(r'<script(?P<a>[^>]*)>(?P<b>.*?)</script>', html, flags=re.S)
        big = [b for a, b in scripts if len(b) > 100000][0]
        io_p = OUT + '/_inline_v5646.js'
        open(io_p, 'w', encoding='utf-8').write(big)
        r = subprocess.run([NODE, '--check', io_p], capture_output=True, text=True)
        chk('node --check 인라인 스크립트 통과', r.returncode == 0, {'stderr': r.stderr[:200]})
        r2 = subprocess.run([NODE, '--check', f'{ROOT}/assets/jiu3d_continent_v5621.js'], capture_output=True, text=True)
        chk('node --check jiu3d_continent_v5621.js 통과', r2.returncode == 0, {'stderr': r2.stderr[:200]})
    except Exception as e:
        chk('index.html 소스 레벨', False, repr(e))


    def run_s1(s, chk):
        A = lambda js: s.ev(js)
        res['errTimeline'] = res.get('errTimeline', [])
        t_start = time.time()

        def errtag(tag):
            try:
                res['errTimeline'].append([tag, round(time.time() - t_start, 1), A("window.__errors||[]")])
                print('ERR@', tag, res['errTimeline'][-1][2])
            except Exception:
                pass

        try:
            s.boot('v5646probe1')
            s.pg.wait_for_timeout(2200)

            # ══════════ 1) 버전 · 틴트 6색 ══════════
            info = A("window.__JIU3D__.v5646.info()")
            chk('title v5.6.46', 'v5.6.46' in (info.get('title') or ''), info.get('title'))
            chk('badge 3D · v5.6.46', info.get('badge') == '3D · v5.6.46', info.get('badge'))
            chk('MASK_SRC bridge/silver/highway 5646', info['maskVer'].get('bridge') == '5646' and info['maskVer'].get('silver_citadel') == '5646' and info['maskVer'].get('highway') == '5646', info.get('maskVer'))
            uq = info.get('seaUnique') or {}
            gr = info.get('grace') or {}
            sp_ = info.get('spirit') or {}
            chk('세아 「성서의 찬가」 고유 등록 — sea · unique · MP 58 · 12h(43200s) · icon_sea_hymn', uq.get('id') == 'sea_hymn_of_scripture' and uq.get('name') == '성서의 찬가' and uq.get('owner') == 'sea' and uq.get('tier') == 'unique' and uq.get('mp') == 58 and uq.get('cdSec') == 43200 and 'icon_sea_hymn' in (uq.get('icon') or ''), uq)
            chk('「은혜의 빛줄기」 — epic · 마법사 · MP 24 · 쿨 45 · 시트 sea_grace_4x4_sheet.webp?v=5646 · ART 등록', gr.get('tier') == 'epic' and gr.get('jobs') == ['마법사'] and gr.get('cdSec') == 45 and gr.get('sheet') == 'sea_grace_4x4_sheet.webp' and gr.get('inArt') and (gr.get('artUrl') or '').endswith('sea_grace_4x4_sheet.webp?v=5646'), gr)
            chk('「정령 소환」 — epic · 마법사 · MP 30 · 쿨 30 · epicPlusOnly · icon_spirit_summon', sp_.get('tier') == 'epic' and sp_.get('jobs') == ['마법사'] and sp_.get('mp') == 30 and sp_.get('cdSec') == 30 and sp_.get('epicPlusOnly') and 'icon_spirit_summon' in (sp_.get('icon') or ''), sp_)
            chk('성서의 찬가 아트 등록 — sea_hymn_4x4_sheet.webp?v=5646', (info.get('hymnArt') or '').endswith('sea_hymn_4x4_sheet.webp?v=5646'), info.get('hymnArt'))
            tint = A("window.__JIU3D__.v5646.tint()") or {}
            order = tint.get('order') or []
            keysig = {k: (v.get('rampHighlight'), v.get('rampCore'), v.get('rimTop'), v.get('glowColor')) for k, v in (tint.get('params') or {}).items()}
            chk('JIU_ELEMENTAL_TINT 6색 — fire·lightning·frost·holy·dark·karina_jade 순서 · 파라미터 6종 서로 무중복', order == ['fire', 'lightning', 'frost', 'holy', 'dark', 'karina_jade'] and len(set(keysig.values())) == 6 and len(keysig) == 6, {'order': order, 'uniq': len(set(keysig.values()))})

            # ══════════ 2) P0 3맵 — bridge_v1 ══════════
            A("window.__JIU3D__.switchMap('bridge', {force:true})"); s.pg.wait_for_timeout(2600)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            mn = A("window.__JIU3D__.v5644.mapNow()")
            chk('bridge_v1 마스크 5646 로드 · nav 준비', mn.get('map') == 'bridge' and mn.get('navReady'), {'map': mn.get('map'), 'navReady': mn.get('navReady')})
            bp = [(0.935133, 0.820707), (0.942235, 0.833333), (0.9375, 0.816498), (0.932765, 0.829125)]   # x 3950,1950 · 3980,1980 · 3960,1940 · 3940,1970 (구 화로 walk=0 차단 구역)
            bw = [A(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in bp]
            chk('bridge_v1 동측 화로 상판 덱 개통 4점 walk=1 (구 walk=0 3,521px → 255)', all(x.get('walk') == 1 for x in bw), [{'w': x.get('walk'), 's': x.get('shade')} for x in bw])
            w0 = A("window.__JIU3D__.v5644.walkAt(0.03, 0.86239)")
            e1 = A("window.__JIU3D__.v5644.walkAt(0.97034, 0.8424)")
            nd = A(f"window.__JIU3D__.v5644.navDebug({w0['x']},{w0['z']},{e1['x']},{e1['z']})")
            np_ = A(f"window.__JIU3D__.v5644.navPath({w0['x']},{w0['z']},{e1['x']},{e1['z']})")
            chk('bridge_v1 동측 nav 연결 — 서단↔동단 같은 본토 컴포넌트 (nav 2→1)· A* 경로 존재', bool(nd and nd.get('cs') is not None and nd.get('cs') == nd.get('cg')) and (np_.get('len') or 0) >= 3, {'cs': nd.get('cs') if nd else None, 'cg': nd.get('cg') if nd else None, 'pathLen': np_.get('len')})
            s.pg.screenshot(path=OUT + '/shot_bridge_east.png')
            errtag('bridge')

            # ══════════ 3) silver_v4 — s_temple 고립 해제 ══════════
            A("window.__JIU3D__.switchMap('silver_citadel', {force:true})"); s.pg.wait_for_timeout(3000)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            mns = A("window.__JIU3D__.v5644.mapNow()")
            chk('silver_v4 마스크 5646 로드 · nav 준비', mns.get('map') == 'silver_citadel' and mns.get('navReady'), {'map': mns.get('map'), 'navReady': mns.get('navReady')})
            st_pts = [(0.97881, 0.98758), (0.92768, 0.98843), (0.9441, 0.9642), (0.96, 0.97)]
            sw = [A(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in st_pts]
            chk('silver_v4 s_temple 앵커·물가 노치 4점 walk=1 (317셀 고립 해제)', all(x.get('walk') == 1 for x in sw), [{'w': x.get('walk'), 's': x.get('shade')} for x in sw])
            c0 = A("window.__JIU3D__.v5644.walkAt(0.32438, 0.45455)")
            t1 = A("window.__JIU3D__.v5644.walkAt(0.97881, 0.98758)")
            nds = A(f"window.__JIU3D__.v5644.navDebug({c0['x']},{c0['z']},{t1['x']},{t1['z']})")
            nps = A(f"window.__JIU3D__.v5644.navPath({c0['x']},{c0['z']},{t1['x']},{t1['z']})")
            chk('silver_v4 성채 광장↔s_temple 동일 본토 · A* 경로 존재 (하드 Flag 2→0)', bool(nds and nds.get('cs') is not None and nds.get('cs') == nds.get('cg')) and (nps.get('len') or 0) >= 3, {'cs': nds.get('cs') if nds else None, 'cg': nds.get('cg') if nds else None, 'pathLen': nps.get('len')})
            A("window.__JIU3D__.v5644.tpUV(0.92768, 0.98843)"); s.pg.wait_for_timeout(1200)
            s.pg.screenshot(path=OUT + '/shot_silver_temple.png')
            errtag('silver')

            # ══════════ 4) gateway_v4 — 고립 섬 722 → 0 ══════════
            A("window.__JIU3D__.switchMap('highway', {force:true})"); s.pg.wait_for_timeout(2600)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            mnh = A("window.__JIU3D__.v5644.mapNow()")
            chk('gateway_v4(highway) 마스크 5646 로드 · nav 준비', mnh.get('map') == 'highway' and mnh.get('navReady'), {'map': mnh.get('map'), 'navReady': mnh.get('navReady')})
            gw = [A(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in [(0.0303, 0.3392), (0.052, 0.932), (0.31, 0.04)]]
            chk('gateway_v4 구 고립 섬 3점 walk=0 (722개 13,254px → 0)', all(x.get('walk') == 0 for x in gw) and all((x.get('shade') or 0) <= 8 for x in gw), [{'w': x.get('walk'), 's': x.get('shade')} for x in gw])
            g0 = A("window.__JIU3D__.v5644.walkAt(0.02583, 0.8371)")
            g1 = A("window.__JIU3D__.v5644.walkAt(0.97029, 0.83018)")
            ndg = A(f"window.__JIU3D__.v5644.navDebug({g0['x']},{g0['z']},{g1['x']},{g1['z']})")
            chk('gateway_v4 서단↔달빛 제단 동일 본토', bool(ndg and ndg.get('cs') is not None and ndg.get('cs') == ndg.get('cg')), {'cs': ndg.get('cs') if ndg else None, 'cg': ndg.get('cg') if ndg else None})

            # ══════════ 5) cherry_v3 P1 스폰 교정 ══════════
            errtag('gateway')
            A("window.__JIU3D__.switchMap('cherry_path', {force:true})"); s.pg.wait_for_timeout(2800)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            mnc = A("window.__JIU3D__.v5644.mapNow()")
            ov = A("window.__JIU_CONT_OVERLAY_5646__ || null")
            zn = A("(()=>{const A=window.__JIU3D__; const C=(window.JIU_CONTINENT&&window.JIU_CONTINENT.maps&&window.JIU_CONTINENT.maps.cherry_path)||null; if(!C) return null; const z=(C.zones||[]).find(x=>x.id==='cherry_south'); return z?{spawn:z.spawn,anchor0:z.anchors[0],camp0:z.camps[0]}:null; })()")
            chk('cherry_v3 로드 · 오버레이 5646 — cherry_south spawn/anchor0/camp0 = (0.81278, 0.75)', mnc.get('map') == 'cherry_path' and bool(ov and ov.get('cherry')) and zn and zn.get('spawn') == [0.81278, 0.75] and zn.get('anchor0') == [0.81278, 0.75] and abs((zn.get('camp0') or {}).get('u', 0) - 0.81278) < 1e-6 and abs((zn.get('camp0') or {}).get('v', 0) - 0.75) < 1e-6, {'ov': ov, 'zone': zn})
            cw1 = A("window.__JIU3D__.v5644.walkAt(0.81278, 0.75)")
            cwo = A("window.__JIU3D__.v5644.walkAt(0.81278, 0.70327)")
            chk('cherry_south 신 스폰 실게임 마스크 walk=1(shade 0) · 구 좌표 물 위 walk=0', cw1.get('walk') == 1 and (cw1.get('shade') or 0) <= 8 and cwo.get('walk') == 0, {'new': {'walk': cw1.get('walk'), 'shade': cw1.get('shade')}, 'old': {'walk': cwo.get('walk'), 'shade': cwo.get('shade')}})
            ci_new = A(f"window.__JIU3D__.v5644.cellInfo({cw1['x']},{cw1['z']})")
            ci_old = A(f"window.__JIU3D__.v5644.cellInfo({cwo['x']},{cwo['z']})")
            chk('cherry_south 신 스폰 = 열린 본토 nav 셀 · 구 좌표(물 위) = 닫힌 셀', bool(ci_new and ci_new.get('open') and ci_old and not ci_old.get('open')), {'new': ci_new, 'old': ci_old})
            A("window.__JIU3D__.v5644.tpUV(0.81278, 0.75)"); s.pg.wait_for_timeout(1400)
            A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            s.pg.screenshot(path=OUT + '/shot_cherry_spawn.png')
            errtag('cherry')

            # ══════════ 6) 세아 — 3D 감상 closeup 성역 장판 ══════════
            A("window.__JIU3D__.switchMap('island', {force:true})"); s.pg.wait_for_timeout(2400)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
            A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(700)
            A("window.__JIU3D__.setView('closeup')")
            A("window.__JIU3D__.v5645.selectSea()")
            s.pg.wait_for_timeout(2700)
            au = A("window.__JIU3D__.v5646.aura()")
            chk('3D 감상 성역 장판 — active(gallery) · visible · 1024² 텍스처 · 평면 23.49m · 반경 10m · 내부 5m · 기본 opacity 0.85~1.0',
                au.get('active') and au.get('gallery') and au.get('visible') and au.get('mesh') and au.get('textureLoaded') and au.get('texW') == 1024 and au.get('planeSideM') == 23.49 and abs(au.get('radiusM') - 10.0) < 0.05 and abs(au.get('innerM') - 5.0) < 0.05 and 0.85 <= (au.get('opacity') or 0) <= 1.0,
                {k: au.get(k) for k in ('active', 'gallery', 'visible', 'textureLoaded', 'texW', 'planeSideM', 'scale', 'radiusM', 'innerM', 'opacity', 'rotationDeg')})
            r1 = au.get('rotationDeg'); t1 = time.time()
            s.pg.wait_for_timeout(2200)
            au2 = A("window.__JIU3D__.v5646.aura()")
            r2 = au2.get('rotationDeg'); t2 = time.time()
            dr = ((r2 - r1) % 360.0)
            rate = dr / (t2 - t1)
            chk('성역 장판 회전 0.6°/s 실측 (2.2s 샘플)', 0.50 <= rate <= 0.70, {'deg1': r1, 'deg2': r2, 'dt': round(t2 - t1, 2), 'degPerSec': round(rate, 3), 'spec': 0.6})
            ops = []
            for _ in range(14):
                ops.append(A("window.__JIU3D__.v5646.aura().opacity"))
                s.pg.wait_for_timeout(220)
            chk('uOpacity 0.85~1.0 호흡 — 3초 샘플 전부 범위 내 · 변화폭 ≥ 0.04', min(ops) >= 0.849 and max(ops) <= 1.0001 and (max(ops) - min(ops)) >= 0.04, {'min': min(ops), 'max': max(ops), 'span': round(max(ops) - min(ops), 4), 'n': len(ops)})
            s.pg.screenshot(path=OUT + '/shot_sea_gallery_aura.png')
            # 5m 집중 트윈
            A("window.__JIU3D__.v5646.setFocus(20)")
            s.pg.wait_for_timeout(200)
            aum = A("window.__JIU3D__.v5646.aura()")
            s.pg.wait_for_timeout(1000)
            auf = A("window.__JIU3D__.v5646.aura()")
            chk('활성화 시 5m 집중 트윈 — 0.2s 중간값(0.5<scale<1) → 1.2s 후 scale 0.5 · 반경 5m · 내부 2.5m · focused', 0.5 < aum.get('scale') < 1.0 and abs(auf.get('scale') - 0.5) < 0.002 and abs(auf.get('radiusM') - 5.0) < 0.03 and abs(auf.get('innerM') - 2.5) < 0.03 and auf.get('focused'), {'mid': aum.get('scale'), 'midR': aum.get('radiusM'), 'final': auf.get('scale'), 'finalR': auf.get('radiusM'), 'finalInner': auf.get('innerM'), 'focused': auf.get('focused')})
            s.pg.screenshot(path=OUT + '/shot_sea_gallery_focus5m.png')
            errtag('closeup_focus')
            A("window.__JIU3D__.v5646.setFocus(0)"); s.pg.wait_for_timeout(1100)
            auu = A("window.__JIU3D__.v5646.aura()")
            chk('집중 해제 → 10m 복귀 (scale 1.0 · 반경 10m)', abs(auu.get('scale') - 1.0) < 0.002 and abs(auu.get('radiusM') - 10.0) < 0.03 and not auu.get('focused'), {'scale': auu.get('scale'), 'radiusM': auu.get('radiusM')})

            # ══════════ 7) 세아 실게임 — 스킬 슬롯 · 힐 구역 · 은혜의 빛줄기 · 데미지 규칙 ══════════
            A("window.__JIU3D__.setView('battle')"); s.pg.wait_for_timeout(300)
            spawn = A("window.__JIU3D__.v5645.testSpawn()")
            seacid = spawn.get('id')
            chk('세아 테스트 스폰 (hidden · 마법사 계열)', spawn.get('key') == 'sea' and spawn.get('skillClass') == '마법사' and spawn.get('grade') == 'hidden', {k: spawn.get(k) for k in ('id', 'key', 'name', 'grade', 'skillClass')})
            A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(500)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
            A("window.__JIU3D__.v5646.setCompLv('%s', 40)" % seacid)
            s.pg.wait_for_timeout(600)
            info2 = A("window.__JIU3D__.v5646.info()")
            sl0 = (info2.get('seaSlots') or [{}])[0]
            chk('세아 스킬 슬롯 1번 = 「성서의 찬가」 (히든 고유 · cdMax 43200 · icon_sea_hymn) · 자동 시전 목록에 main 없음', sl0.get('id') == 'sea_hymn_of_scripture' and sl0.get('name') == '성서의 찬가' and sl0.get('cdMax') == 43200 and 'icon_sea_hymn' in (sl0.get('icon') or '') and (info2.get('seaDefs') == []), {'slot0': sl0, 'defs': info2.get('seaDefs')})
            aub = A("window.__JIU3D__.v5646.aura()")
            chk('실게임 성역 장판 — active(false/gallery) · ownerCid=세아 · 반경 10m · 회전', aub.get('active') and aub.get('gallery') is False and aub.get('ownerCid') == seacid and abs(aub.get('radiusM') - 10.0) < 0.05, {k: aub.get(k) for k in ('active', 'gallery', 'ownerCid', 'radiusM', 'opacity', 'rotationDeg')})
            # 힐 구역 4종
            def heal_probe(dx_wu):
                A("window.__JIU3D__.v5646.setPartyPos('karina', %s, 0)" % dx_wu)
                A("window.__JIU3D__.v5646.setPartyHp('karina', 0.4)")
                A("window.__JIU3D__.v5646.setPartyHp('%s', 0.4)" % seacid)
                return A("window.__JIU3D__.v5646.auraHealNow()")
            h1 = heal_probe(0.78)   # 2m → inner
            h2 = heal_probe(2.734)  # 7m → outer
            h3 = heal_probe(4.69)   # 12m → 밖
            def hitof(h, cid):
                return next((x for x in ((h or {}).get('hits') or []) if x.get('cid') == cid), None)
            k1, s1 = hitof(h1, 'karina'), hitof(h1, seacid)
            k2 = hitof(h2, 'karina')
            k3 = hitof(h3, 'karina')
            chk('패시브 도트힐 5m 이내 — 아군 최대 HP 3% · 세아 본인 5% (2m 실측)', bool(k1 and s1 and k1.get('zone') == 'inner5m' and k1.get('pctPct') == 3 and k1.get('healed') == max(1, round(k1.get('hpMax') * 0.03)) and s1.get('self') and s1.get('pctPct') == 5 and s1.get('healed') == max(1, round(s1.get('hpMax') * 0.05))), {'ally': k1, 'self': s1})
            chk('패시브 도트힐 5~10m — 아군 최대 HP 1.5% (7m 실측)', bool(k2 and k2.get('zone') == 'outer10m' and k2.get('pctPct') == 1.5 and k2.get('healed') == max(1, round(k2.get('hpMax') * 0.015))), k2)
            chk('패시브 도트힐 10m 밖 — 12m 아군 미적용', k3 is None, {'hits': [x.get('cid') for x in ((h3 or {}).get('hits') or [])]})
            # 집중 5m
            A("window.__JIU3D__.v5646.setFocus(20)"); s.pg.wait_for_timeout(900)
            hf1 = heal_probe(1.56)   # 4m → focus5m 3%
            hf2 = heal_probe(2.734)  # 7m → 밖
            kf1, kf2 = hitof(hf1, 'karina'), hitof(hf2, 'karina')
            chk('집중 5m — 4m 아군 3% 적용 · 7m 아군 제외 (5m 집중 축소 실판정)', bool(kf1 and kf1.get('zone') == 'focus5m' and kf1.get('pctPct') == 3 and kf1.get('healed') == max(1, round(kf1.get('hpMax') * 0.03)) and kf2 is None), {'4m': kf1, '7m': kf2})
            A("window.__JIU3D__.v5646.setFocus(0)"); s.pg.wait_for_timeout(800)
            # 자동 3초 틱
            A("window.__JIU3D__.v5646.setPartyPos('karina', 0.78, 0)")
            A("window.__JIU3D__.v5646.setPartyHp('karina', 0.4)")
            tk0 = A("window.__JIU3D__.v5646.aura().ticks")
            lh0 = (A("window.__JIU3D__.v5646.aura().lastHeal") or {}).get('at')
            s.pg.wait_for_timeout(3600)
            au3 = A("window.__JIU3D__.v5646.aura()")
            chk('3초마다 자동 도트힐 틱 — ticks 증가 · 실회복 발생', (au3.get('ticks') or 0) > (tk0 or 0) and (au3.get('lastHeal') or {}).get('at') != lh0 and ((hitof(au3.get('lastHeal'), 'karina') or {}).get('healed') or 0) > 0, {'ticks0': tk0, 'ticks1': au3.get('ticks'), 'lastAt': (au3.get('lastHeal') or {}).get('at'), 'ally': hitof(au3.get('lastHeal'), 'karina')})
            s.pg.screenshot(path=OUT + '/shot_sea_field_aura.png')
            errtag('sea_field')
            # 데미지 규칙 — 공격 마법 70% · 기본 공격 +15%
            A("window.__JIU3D__.debugSpawnAtOffset('orc', 1.5, 0.3)"); s.pg.wait_for_timeout(300)
            pb = A("window.__JIU3D__.v5646.probeSeaHit('%s', false, 40)" % seacid)
            ps = A("window.__JIU3D__.v5646.probeSeaHit('%s', true, 40)" % seacid)
            okb = pb.get('ok') and abs(pb.get('atkAfter') - pb.get('atk')) < 1e-9 and abs(pb.get('skillPowAfter') - pb.get('skillPow')) < 1e-9
            ratio_ok = False
            try:
                exp_ratio = (ps['skillPow'] * 0.70) / (pb['atk'] * 1.15)
                obs_ratio = ps['meanDmg'] / pb['meanDmg']
                ratio_ok = abs(obs_ratio - exp_ratio) / exp_ratio < 0.12
            except Exception:
                exp_ratio = obs_ratio = None
            chk('세아 패시브 데미지 — 기본 공격 +15%(×1.15) · 공격 마법 70%(×0.70) 실제 적용 · 원복 확인', bool(okb and pb.get('last', {}).get('basicMul') == 1.15 and ps.get('last', {}).get('magicMul') == 0.7 and ratio_ok), {'basicMean': pb.get('meanDmg'), 'basicBase': pb.get('expectedBase'), 'skillMean': ps.get('meanDmg'), 'skillBase': ps.get('expectedBase'), 'obsRatio': round(obs_ratio, 3) if obs_ratio else None, 'expRatio': round(exp_ratio, 3) if exp_ratio else None, 'restored': okb})
            # 「은혜의 빛줄기」 — 세아 100%
            A("window.__JIU3D__.v5646.setPartyHp('%s', 0.25)" % seacid)
            dp0 = A("window.__JIU3D__.v5646.damageProbe('%s', 100)" % seacid)
            gc = A("window.__JIU3D__.v5646.graceCast('%s')" % seacid)
            gcr = gc.get('grace') or {}
            chk('「은혜의 빛줄기」 세아 100% — 방어력 +5 · HP 60~90 회복(실회복) · 쿨 45초 · 4×4 플립북 sea_grace_4x4_sheet.webp', gcr.get('isSea') and gcr.get('defAdd') == 5 and 60 <= (gcr.get('healRoll') or 0) <= 90 and (gcr.get('healed') or 0) >= 1 and gcr.get('cdSec') == 45 and (gc.get('flip') or {}).get('sheet') == 'assets/vfx/sea_grace_4x4_sheet.webp', {'grace': {k: gcr.get(k) for k in ('defAdd', 'healRoll', 'healed', 'hpBefore', 'hpAfter', 'buffSec', 'factor', 'cdSec')}, 'flip': gc.get('flip')})
            dp1 = A("window.__JIU3D__.v5646.damageProbe('%s', 100)" % seacid)
            try:
                delta = (dp0.get('dmg') or 0) - (dp1.get('dmg') or 0)
                def_ok = delta == 4   # (raw − def×0.8): def +5 → 받는 피해 0.8×5 = 4 감소 (dr·mr 0)
            except Exception:
                delta = None; def_ok = False
            chk('방어력 +5 버프 실작용 — 피해 공식 (raw − def×0.8) 로 받는 피해 4 감소 (90→86) · 버프 목록 grace def 5', bool(def_ok and any(b.get('kind') == 'grace' and b.get('def') == 5 for b in (dp1.get('buffs') or []))), {'noBuff': dp0.get('dmg'), 'withBuff': dp1.get('dmg'), 'delta': delta, 'def': dp0.get('def'), 'buffs': dp1.get('buffs')})
            # 스킬북 습득 — 세아: 은혜의 빛줄기 + 정령 소환 (어둠 제외 4속성 풀)
            A("window.__JIU3D__.v5646.grantBook('book_s_sea_grace_ray', 2)")
            A("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 4)")
            lg1 = A("window.__JIU3D__.v5646.learn('%s', 'book_s_sea_grace_ray')" % seacid)
            lg2 = A("window.__JIU3D__.v5646.learn('%s', 'book_s_spirit_summon')" % seacid)
            chk('세아 스킬북 습득 — 「은혜의 빛줄기」 · 「정령 소환」 (각인 세아=어둠 제외 4속성 풀 · 5속성 아님)', lg1.get('ok') and lg2.get('ok') and (lg2.get('elementPool') == ['fire', 'lightning', 'frost', 'holy']) and lg2.get('element') != 'dark', {'grace': lg1.get('skillId'), 'spirit': lg2.get('skillId'), 'element': lg2.get('element'), 'pool': lg2.get('elementPool')})
            info3 = A("window.__JIU3D__.v5646.info()")
            slots3 = info3.get('seaSlots') or []
            chk('세아 스킬 슬롯 — [성서의 찬가] · [은혜의 빛줄기] · [정령 소환] · 잠금 1', [x.get('id') for x in slots3[:3]] == ['sea_hymn_of_scripture', 'sea_grace_ray', 'spirit_summon'], [x.get('id') for x in slots3])
            rolls_sea = A("window.__JIU3D__.v5646.rollElementsTest('sea', 160)")
            chk('각인 뽑기 — 세아 160회: 어둠 0회 · 4속성(화염·번개·서리·신성) 모두 출현 · 풀에 어둠 없음', (rolls_sea.get('dist') or {}).get('dark', 0) == 0 and set((rolls_sea.get('dist') or {}).keys()) == {'fire', 'lightning', 'frost', 'holy'} and rolls_sea.get('poolKeys') == ['fire,lightning,frost,holy'], rolls_sea)
            rolls_mage = A("window.__JIU3D__.v5646.rollElementsTest('arin', 240)")
            chk('각인 뽑기 — 일반 마법사 240회: 5속성 전부 출현(어둠 포함) · 풀 5속성', set((rolls_mage.get('dist') or {}).keys()) == {'fire', 'lightning', 'frost', 'holy', 'dark'} and rolls_mage.get('poolKeys') == ['fire,lightning,frost,holy,dark'], rolls_mage)


        except Exception as e:
            res['error_s1'] = repr(e)
            print('EXC s1', repr(e))
        finally:
            res.setdefault('consoleErrors', []).extend(s.errs[:10])
            res.setdefault('bad404', []).extend(s.bad[:10])
            try:
                _we = s.ev("window.__errors || []")
            except Exception:
                _we = ['eval_failed']
            chk('S1 내부 루프 __errors 0', len(_we) == 0, _we[:5])
            chk('S1 콘솔 오류 0', len(s.errs) == 0, s.errs[:3])
            chk('S1 404 0', len(s.bad) == 0, s.bad[:3])

    def run_s2(s, chk):
        A = lambda js: s.ev(js)
        t_start = time.time()

        def errtag(tag):
            try:
                res['errTimeline'].append([('S2:' + tag), round(time.time() - t_start, 1), A("window.__errors||[]")])
                print('ERR@ S2:' + tag, res['errTimeline'][-1][2])
            except Exception:
                pass

        try:
            s.boot('v5646probe2')
            s.pg.wait_for_timeout(2200)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
            A("window.__JIU3D__.setView('battle')")
            A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(700)
            info = A("window.__JIU3D__.v5646.info()")
            seasp = A("window.__JIU3D__.v5645.testSpawn()")
            seacid = seasp.get('id')
            A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            A("window.__JIU3D__.v5646.setCompLv('%s', 40)" % seacid)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
            s.pg.wait_for_timeout(500)
            # ══════════ 8) 정령 소환 5속성 — 3D 리컬러 실배선 + 속성별 역할 ══════════
            # 세아 × 신성 정령 시너지 (세아 필드) — 세아 스킬북 습득
            A("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 2)")
            lg_s2 = A("window.__JIU3D__.v5646.learn('%s', 'book_s_spirit_summon')" % seacid)
            print('S2 sea learn', lg_s2)
            A("window.__JIU3D__.v5646.loadSpiritModel()"); s.pg.wait_for_timeout(1400)
            A("window.__JIU3D__.v5646.setElement('%s', 'holy')" % seacid); s.pg.wait_for_timeout(250)
            A("window.__JIU3D__.v5646.forceSpirit('%s')" % seacid); s.pg.wait_for_timeout(300)
            en = A("window.__JIU3D__.debugSpawnAtOffset('orc', 1.3, 0.2)")
            s.pg.wait_for_timeout(3200)
            ssp = (A("window.__JIU3D__.v5646.spirits()") or [{}])[0]
            la = A("window.__JIU3D__.v5646.last()")
            ha = la.get('holyAtk') or {}
            chk('세아 × 신성 정령 시너지 — 번개 동일 1타 계수 0.45 · 간격 2.5s(0.5× 공속) 기본 공격 추가', ssp.get('el') == 'holy' and ((ssp.get('counters') or {}).get('holyAtk') or 0) >= 1 and abs((ha.get('coef') or 0) - 0.45) < 1e-6 and abs((ha.get('intervalSec') or 0) - 2.5) < 1e-6 and ha.get('speedMul') == 0.5 and ha.get('dmg', 0) > 0, {'spirit': {k: ssp.get(k) for k in ('el', 'elKo', 'hex', 'tint', 'aoVisible', 'castShadowN', 'floatTicks', 'counters')}, 'holyAtk': ha})
            s.pg.screenshot(path=OUT + '/shot_spirit_holy_sea.png')
            errtag('spirit_sea_holy')
            A("window.__JIU3D__.v5646.clearSpirits()")

            # 일반 마법사(아린) 필드 — 5속성 순환
            arin = A("window.__JIU3D__.debugMakeComp('legend', 'arin')")
            arinid = arin.get('id')
            A("window.__JIU3D__.debugSetParty(['%s'])" % arinid); s.pg.wait_for_timeout(800)
            A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            pr_ = A("window.__JIU3D__.v5644.party()")
            chk('아린(전설 마법사) 필드 출격', any(x.get('cid') == arinid and x.get('key') == 'arin' for x in pr_), [(x.get('name'), x.get('key')) for x in pr_])
            # 비영웅 마법사 습득 잠금
            um = A("window.__JIU3D__.debugMakeComp('uncommon', 'magic05_m_mage')")
            A("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 2)")
            lu = A("window.__JIU3D__.v5646.learn('%s', 'book_s_spirit_summon')" % um.get('id'))
            chk('영웅 미만 마법사(매직) 「정령 소환」 습득 잠금 (rank<3 → class 거부)', lu.get('ok') is False and lu.get('reason') == 'class', lu)
            A("window.__JIU3D__.v5646.grantBook('book_s_sea_grace_ray', 2)")
            lg3 = A("window.__JIU3D__.v5646.learn('%s', 'book_s_sea_grace_ray')" % arinid)
            lg4 = A("window.__JIU3D__.v5646.learn('%s', 'book_s_spirit_summon')" % arinid)
            chk('아린 습득 — 은혜의 빛줄기 · 정령 소환(일반 마법사 5속성 풀)', lg3.get('ok') and lg4.get('ok') and lg4.get('elementPool') == ['fire', 'lightning', 'frost', 'holy', 'dark'], {'grace': lg3.get('ok'), 'spirit': lg4.get('ok'), 'el': lg4.get('element'), 'pool': lg4.get('elementPool')})
            # 아린 은혜의 빛줄기 50%
            A("window.__JIU3D__.v5646.setPartyHp('%s', 0.25)" % arinid)
            gc2 = A("window.__JIU3D__.v5646.graceCast('%s')" % arinid)
            g2 = gc2.get('grace') or {}
            chk('「은혜의 빛줄기」 일반 마법사 50% 하향 — 방어 +2~3 · HP 30~45 회복 · factor 0.5', g2.get('isSea') is False and g2.get('factor') == 0.5 and (g2.get('defAdd') in (2, 3)) and 30 <= (g2.get('healRoll') or 0) <= 45 and (g2.get('healed') or 0) >= 1, {k: g2.get(k) for k in ('defAdd', 'healRoll', 'healed', 'hpBefore', 'hpAfter', 'factor')})
            # 5속성 3D 리컬러 + 역할
            A("window.__JIU3D__.v5646.loadSpiritModel()"); s.pg.wait_for_timeout(600)
            A("window.__JIU3D__.debugSpawnAtOffset('orc', 1.2, 0.2)")
            A("window.__JIU3D__.v5646.clearSpirits()")
            seen_colors = {}
            beh = {}
            for el in ['fire', 'lightning', 'frost', 'holy', 'dark']:
                A("window.__JIU3D__.v5646.setElement('%s', '%s')" % (arinid, el)); s.pg.wait_for_timeout(200)
                A("window.__JIU3D__.v5646.forceSpirit('%s')" % arinid); s.pg.wait_for_timeout(250)
                if el == 'fire':
                    s.pg.wait_for_timeout(3200)
                elif el == 'lightning':
                    s.pg.wait_for_timeout(2800)
                elif el == 'frost':
                    s.pg.wait_for_timeout(3200)
                elif el == 'holy':
                    A("window.__JIU3D__.v5646.primeSpirit('%s', {tHoly: 29.9})" % arinid); s.pg.wait_for_timeout(450)
                elif el == 'dark':
                    A("window.__JIU3D__.v5646.primeSpirit('%s', {tDark: 34.9})" % arinid); s.pg.wait_for_timeout(450)
                sp1 = (A("window.__JIU3D__.v5646.spirits()") or [{}])[0]
                seen_colors[el] = {'elKo': sp1.get('elKo'), 'hex': sp1.get('hex'), 'tint': sp1.get('tint'), 'matKey': sp1.get('matCacheKey'), 'ao': sp1.get('aoVisible'), 'castN': sp1.get('castShadowN'), 'float': sp1.get('floatTicks'), 'counters': sp1.get('counters')}
                beh[el] = A("window.__JIU3D__.v5646.last()")
                if el == 'frost':
                    _tid = ((beh['frost'].get('frost') or {}).get('targetId'))
                    beh['frostEnemyState'] = A("window.__JIU3D__.v5646.enemyState(%s)" % (json.dumps(_tid)))
                if el == 'dark':
                    _tid2 = (((beh['dark'].get('darkDebuff') or {}).get('targetIds') or [None])[0])
                    beh['darkTid'] = _tid2
                    A("window.__JIU3D__.v5646.setEnemyAtk(%s, 20)" % json.dumps(_tid2)); s.pg.wait_for_timeout(150)
                    beh['darkEnemyState'] = A("window.__JIU3D__.v5646.enemyState(%s)" % json.dumps(_tid2))
                    s.pg.wait_for_timeout(150)
                    A("window.__JIU3D__.v5646.setEnemyAtk(%s, 20)" % json.dumps(_tid2))
                    beh['darkEnemyStateWithDebuff'] = A("window.__JIU3D__.v5646.enemyState(%s)" % json.dumps(_tid2))
                s.pg.screenshot(path=OUT + f'/shot_spirit_{el}.png')
            chk('5속성 정령 3D — 각 속성 tint 적용(jiuElementalTint_v1_ramp) · shadowBlob OFF(aoVisible false) · castShadow/receiveShadow 0 · floatBone 동작 · 6색(5속성+카리나) 헥스 무중복',
                all(v['tint'] and v['tint'].get('applied') == 1 and v['matKey'] == 'jiuElementalTint_v1_ramp' and v['ao'] is False and v['castN'] == 0 and (v['float'] or 0) >= 1 for v in seen_colors.values()) and len({v['hex'] for v in seen_colors.values()}) == 5 and '#4fffd0' not in {v['hex'] for v in seen_colors.values()},
                {k: {'hex': v['hex'], 'ko': v['elKo'], 'ao': v['ao'], 'castN': v['castN'], 'float': v['float'], 'applied': (v['tint'] or {}).get('applied')} for k, v in seen_colors.items()})
            chk('🔥 화염 — 3초마다 파이볼 1방 (계수 1.60 · 실피해)', (beh['fire'].get('fire') or {}).get('coef') == 1.6 and ((beh['fire'].get('fire') or {}).get('dmg') or 0) > 0 and (seen_colors['fire']['counters'] or {}).get('fire', 0) >= 1, {'fire': beh['fire'].get('fire'), 'c': seen_colors['fire']['counters']})
            chk('⚡ 번개 — 지속 기본 공격(계수 0.45 · 간격 1.25s) + 감전 도트딜(1초 틱)', (seen_colors['lightning']['counters'] or {}).get('lightning', 0) >= 1 and ((beh['lightning'].get('lightning') or {}).get('coef') == 0.45) and ((beh['lightning'].get('lightning') or {}).get('shockPerTick') or 0) > 0 and ((seen_colors['lightning']['counters'] or {}).get('shockTicks') or 0) >= 1, {'lightning': beh['lightning'].get('lightning'), 'shock': beh['lightning'].get('shock'), 'c': seen_colors['lightning']['counters']})
            chk('❄️ 서리 — 3초마다 아이스 미사일 2방(계수 0.30) + 둔화 30% 2초 (적 slowFactor 실측 0.70)', (seen_colors['frost']['counters'] or {}).get('frost', 0) >= 1 and (seen_colors['frost']['counters'] or {}).get('frostMissiles', 0) >= 2 and ((beh['frost'].get('frost') or {}).get('missiles') == 2) and ((beh['frost'].get('frost') or {}).get('slowPct') == 0.3) and (beh['frost'].get('frost') or {}).get('coef') == 0.3 and abs(((beh.get('frostEnemyState') or {}).get('slowFactor') or 1) - 0.70) < 0.01, {'frost': beh['frost'].get('frost'), 'c': seen_colors['frost']['counters'], 'es': {k: (beh.get('frostEnemyState') or {}).get(k) for k in ('atk', 'slowFactor', 'slow')}})
            chk('✨ 신성 — 30초마다 파티 AC(방어) +5 · MR +10 (20초 지속) 버프', (seen_colors['holy']['counters'] or {}).get('holyBuff', 0) >= 1 and ((beh['holy'].get('holyBuff') or {}).get('def') == 5) and ((beh['holy'].get('holyBuff') or {}).get('mr') == 10) and ((beh['holy'].get('holyBuff') or {}).get('sec') == 20) and len((beh['holy'].get('holyBuff') or {}).get('targets') or []) >= 1, {'holyBuff': beh['holy'].get('holyBuff'), 'c': seen_colors['holy']['counters']})
            chk('🌑 어둠 — 35초마다 적 공격력 -5 (20초 지속)', (seen_colors['dark']['counters'] or {}).get('darkDebuff', 0) >= 1 and ((beh['dark'].get('darkDebuff') or {}).get('amt') == 5) and ((beh['dark'].get('darkDebuff') or {}).get('sec') == 20) and ((beh['dark'].get('darkDebuff') or {}).get('cdSec') == 35), {'darkDebuff': beh['dark'].get('darkDebuff'), 'c': seen_colors['dark']['counters']})
            es_d = beh.get('darkEnemyStateWithDebuff') or {}
            chk('어둠 디버프 실작용 — 적 atk 20 → effAtk 15 (v5646EnemyAtk = atk − 5) · atkDebuffRec 20초', es_d.get('atk') == 20 and es_d.get('atkDebuff') == 5 and es_d.get('effAtk') == 15 and ((es_d.get('atkDebuffRec') or {}).get('until') or 0) > time.time() * 1000, es_d)
            hb = A("window.__JIU3D__.v5646.partyHp()")
            chk('신성 정령 버프 적용 대상(파티) — 버프 목록에 holy_spirit(def 5 · mr 10) 존재', any(b.get('kind') == 'holy_spirit' and b.get('def') == 5 and b.get('mr') == 10 for b in (A("window.__JIU3D__.v5646.info().buffs") or [])), A("window.__JIU3D__.v5646.info().buffs"))
            # 아린(비세아) 신성 정령은 시너지 기본 공격 없음
            chk('비세아 신성 정령 — 시너지 기본 공격 없음(holyAtk 0)', (seen_colors['holy']['counters'] or {}).get('holyAtk', 0) == 0, seen_colors['holy']['counters'])
            A("window.__JIU3D__.v5646.clearSpirits()")
            errtag('spirit5')

            # ══════════ 9) 「성서의 찬가」 액티브 — 유저 지정 부활 (12h · 자동 발동 없음) ══════════
            tf = A("window.__JIU3D__.v5646.testFall('%s')" % arinid)
            s.pg.wait_for_timeout(400)
            fid = (tf.get('fallen') or [{}])[0].get('id') if tf.get('fallen') else None
            errtag('after_testFall1')
            chk('아린 전몰(v56FallCompanion 실제 경로) → save.fallen 등록', bool(tf.get('ok') and fid and any(f.get('name') == '아린' for f in (tf.get('fallen') or []))), tf)
            # 세아를 필드로
            A("window.__JIU3D__.debugSetParty(['%s'])" % seacid); s.pg.wait_for_timeout(700)
            A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            A("window.__JIU3D__.v5646.setCompLv('%s', 40)" % seacid); s.pg.wait_for_timeout(300)
            rh0 = A("window.__JIU3D__.v5646.seaReviveInfo()")
            fh = A("window.__JIU3D__.v5646.fallHtml()")
            chk('전몰 명단에 「성서의 찬가」 유저 지정 부활 버튼 렌더 (data-act=v5646-sea-revive) · 아직 쿨 0·미사용', ('data-act="v5646-sea-revive"' in (fh or '')) and ('성서의 찬가' in (fh or '')) and rh0.get('remainMs') == 0 and rh0.get('until') is None, {'hasBtn': 'data-act="v5646-sea-revive"' in (fh or ''), 'remainMs': rh0.get('remainMs'), 'until': rh0.get('until')})
            errtag('after_sea_field_setup')
            # 자동 발동 없음 — 4초 대기(틱 여러 번)
            s.pg.wait_for_timeout(4000)
            errtag('after_4s_wait')
            rh1 = A("window.__JIU3D__.v5646.seaReviveInfo()")
            fl_after_wait = A("window.__JIU3D__.v5646.fallHtml()")
            chk('유저 지정 전 4초 대기 — 자동 부활 0 (전몰 유지 · 쿨 시작 안 함 · until null)', rh1.get('until') is None and rh1.get('remainMs') == 0 and ('data-v5646-sea-row="%s"' % fid) in (fl_after_wait or ''), {'until': rh1.get('until'), 'remainMs': rh1.get('remainMs'), 'rowStill': ('data-v5646-sea-row="%s"' % fid) in (fl_after_wait or '')})
            mp0 = next((x.get('mp') for x in (A("window.__JIU3D__.v5646.partyHp()") or []) if x.get('cid') == seacid), None)
            # 유저 지정 클릭 경로 (v56SheetAct 디스패치)
            actr = A("window.__JIU3D__.debugSynthAct('v5646-sea-revive', {'id': '%s'})" % fid)
            s.pg.wait_for_timeout(800)
            errtag('after_revive_call')
            rh2 = A("window.__JIU3D__.v5646.seaReviveInfo()")
            lr = A("window.__JIU3D__.v5646.last()").get('seaRevive') or {}
            ph = A("window.__JIU3D__.v5646.partyHp()")
            mp1 = next((x.get('mp') for x in ph if x.get('cid') == seacid), None)
            owned_names = A("(()=>{try{return (window.__JIU3D__.v5644.party()||[]).length}catch(e){return -1}})()")
            chk('유저 지정 부활 발동 — 아린 복귀 · 12시간 실시간 쿨 시작(until≈now+12h) · ledger 1건(via manual-designation) · trade 구조 · MP 58 차감',
                bool(lr.get('name') == '아린') and rh2.get('remainMs', 0) > 12 * 3600 * 1000 - 60000 and rh2.get('until') and len(rh2.get('ledger') or []) == 1 and (rh2.get('ledger') or [{}])[0].get('via') == 'manual-designation' and (rh2.get('ledger') or [{}])[0].get('tradeRef') is None and (rh2.get('trade') or {}).get('tradeable') is True and (rh2.get('trade') or {}).get('serviceKey') == 'sea_revive' and mp0 is not None and mp1 == mp0 - 58,
                {'act': actr, 'last': lr, 'remainSec': rh2.get('remainSec'), 'ledger': rh2.get('ledger'), 'trade': rh2.get('trade'), 'mp': [mp0, mp1]})
            auf2 = A("window.__JIU3D__.v5646.aura()")
            chk('부활 시 성역 장판 5m 집중 축소 발동 + 「성서의 찬가」 4×4 플립북 재생', auf2.get('focused') and (auf2.get('focusRemainSec') or 0) > 10 and bool(lr.get('flipId')), {'focused': auf2.get('focused'), 'focusRemainSec': auf2.get('focusRemainSec'), 'scale': auf2.get('scale'), 'flipId': lr.get('flipId')})
            try:
                A("window.__JIU3D__.v5630.freeze(true)"); A("window.__JIU3D__.v5630.setClockSince(%s, 0.25)" % lr.get('flipId')); s.pg.wait_for_timeout(350)
                s.pg.screenshot(path=OUT + '/shot_sea_revive_hymn.png')
                A("window.__JIU3D__.v5630.freeze(false); window.__JIU3D__.v5630.clearFx()")
                errtag('after_revive_freeze_shot')
            except Exception:
                pass
            # 쿨 중 재시도 차단 — 아린을 다시 필드로 보내 전몰 생성 → 세아 스왑 후 재시도
            A("window.__JIU3D__.v5646.setFocus(0)")
            A("window.__JIU3D__.debugSetParty(['%s'])" % arinid); s.pg.wait_for_timeout(700)
            tf2 = A("window.__JIU3D__.v5646.testFall('%s')" % arinid)
            s.pg.wait_for_timeout(300)
            fid2 = None
            try:
                fid2 = (tf2.get('fallen') or [{}])[0].get('id')
            except Exception:
                pass
            if not fid2:
                try:
                    fh2 = A("window.__JIU3D__.v5646.fallHtml()")
                    m = re.search(r'data-v5646-sea-row="([^"]+)"', fh2 or '')
                    fid2 = m.group(1) if m else None
                except Exception:
                    fid2 = None
            A("window.__JIU3D__.debugSetParty(['%s'])" % seacid); s.pg.wait_for_timeout(500)
            rr = A("window.__JIU3D__.v5646.seaRevive('%s')" % fid2) if fid2 else {'error': 'no_fid2'}
            chk('12시간 쿨타임 중 재시도 차단 (reason=cooldown · cdMs > 11h59m · 전몰 유지)', bool(rr.get('ok') is False and rr.get('reason') == 'cooldown' and (rr.get('cdMs') or 0) > 12 * 3600 * 1000 - 120000), {'fid2': fid2, 'rr': rr, 'tf2': tf2})

            errtag('revive')
            # ══════════ 10) 회귀 — bridge 동쪽 아크 · 미니 상태창 · 여정 바 ══════════
            A("window.__JIU3D__.switchMap('bridge', {force:true})"); s.pg.wait_for_timeout(2400)
            A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return 1})()")
            tp = [(0.79287, 0.76592), (0.84991, 0.80157), (0.90922, 0.82725), (3400 / 4224.0, 1750 / 2376.0), (3700 / 4224.0, 1897 / 2376.0)]
            bwalk = [A(f"window.__JIU3D__.v5644.walkAt({u},{v})") for u, v in tp]
            chk('회귀 bridge_v1 동쪽 아크 5지점 walk=1 (실제 돌바닥)', all(x.get('walk') == 1 for x in bwalk), [{'w': x.get('walk'), 's': x.get('shade')} for x in bwalk])

            A("window.__JIU3D__.switchMap('island', {force:true})"); s.pg.wait_for_timeout(2200)
            A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(700)
            A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            ms0 = A("(()=>{const m=document.getElementById('miniStatus'); return {folded:m.classList.contains('folded'), foldTxt:document.getElementById('msFold').textContent};})()")
            s.pg.click('#msFold'); s.pg.wait_for_timeout(250)
            ms1 = A("(()=>{const m=document.getElementById('miniStatus'); return {folded:m.classList.contains('folded'), foldTxt:document.getElementById('msFold').textContent};})()")
            s.pg.click('#msFold'); s.pg.wait_for_timeout(250)
            ms2 = A("(()=>{const m=document.getElementById('miniStatus'); return {folded:m.classList.contains('folded'), foldTxt:document.getElementById('msFold').textContent};})()")
            chk('#miniStatus 접기 토글 — 클릭 시 folded/+ ↔ 원복', (ms1.get('folded') != ms0.get('folded')) and ms2.get('folded') == ms0.get('folded') and ms1.get('foldTxt') in ('+', '−'), {'s0': ms0, 's1': ms1, 's2': ms2})
            errtag('after_regression')
            jr = A("window.__JIU3D__.v5644.journey()")
            jb = A("window.__JIU3D__.v5644.journeyBarDom()")
            chk('회귀 여정 바 — 미니맵 바로 위 1줄 + ⚙ + N/M · 58 여정 로드', bool(jb and jb.get('aboveMinimap') and jb.get('gear') and (jb.get('w') or 0) > 80) and bool(jr.get('loaded')) and jr.get('items') == 58 and '/' in (jb.get('num') or ''), {'items': jr.get('items'), 'num': (jb or {}).get('num')})

        except Exception as e:
            res['error_s2'] = repr(e)
            print('EXC s2', repr(e))
        finally:
            res.setdefault('consoleErrors', []).extend(s.errs[:10])
            res.setdefault('bad404', []).extend(s.bad[:10])
            try:
                _we = s.ev("window.__errors || []")
            except Exception:
                _we = ['eval_failed']
            chk('S2 내부 루프 __errors 0', len(_we) == 0, _we[:5])
            chk('S2 콘솔 오류 0', len(s.errs) == 0, s.errs[:3])
            chk('S2 404 0', len(s.bad) == 0, s.bad[:3])

    with sync_playwright() as pw:
        s1 = Session(pw, port=PORT)
        try:
            run_s1(s1, chk)
        finally:
            try:
                json.dump(res, open(OUT + '/verify_local_v5646.json', 'w'), ensure_ascii=False, indent=1)
            except Exception:
                pass
            s1.close()
        s2 = Session(pw, port=PORT)
        try:
            run_s2(s2, chk)
        finally:
            try:
                json.dump(res, open(OUT + '/verify_local_v5646.json', 'w'), ensure_ascii=False, indent=1)
            except Exception:
                pass
            s2.close()
    passed = sum(1 for v in P.values() if v['pass'])
    print(f'\n== {passed}/{len(P)} PASS ==')
    return 0 if passed == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
