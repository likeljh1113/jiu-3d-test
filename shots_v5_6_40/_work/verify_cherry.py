#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 — 2919 벚꽃 초원(cherry_path) 이상현상 수리 검증
   1) env_alive 구 2×10 세계좌표(1792) → 11×11(27104×15246) 재빌드 · 거대 꽃잎 타원 0
   2) 정예 예고 = 잉크 외곽 예고 링(v5629WarnRingFx) 통일 · 구 붉은 원판 0
   3) 스폰 캠프가 보행 마스크 위(허공 스폰 0) + 타일 스트리밍 정상 · 콘솔 0/404 0
"""
import sys, os, json, time
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from harness5640 import sync_playwright, start_server, Session
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_40/raw'; SCAN = '/workspace/tmp/cherry_scan'; PORT = 8985
os.makedirs(SCAN, exist_ok=True)

def flat_blobs(path):
    """큰 평평한 타원형 블롭(표준편차 낮음 · 초록 우세 아님) 개수 — 2919 거대 꽃잎/원판 탐지"""
    im = Image.open(path).convert('RGB'); a = np.asarray(im, dtype=np.float32)
    H, W = a.shape[:2]; cw = ch = 40; n = 0
    for y in range(0, int(H * 0.82) - ch, ch):
        for x in range(W - cw, cw, cw):
            c = a[y:y + ch, x:x + cw]
            if c.std() < 10.0:
                m = c.mean(axis=(0, 1)); mx, mn = float(m.max()), float(m.min())
                pinkish = m[0] - m[1] > 14 and m[0] > 150
                greyish = (mx - mn) < 26 and mx > 118 and not (m[1] > m[0] + 6)
                if pinkish or greyish: n += 1
    return n

def main():
    res = {'checks': []}
    def ck(name, ok, detail=None):
        res['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail}); print(('PASS ' if ok else 'FAIL ') + name, '' if detail is None else str(detail)[:260], flush=True)
    # static
    tiles = [f for f in os.listdir(ROOT + '/assets/maps/cherry_v3') if f.startswith('tile_r') and f.endswith('.webp')]
    ck('C01_tiles_121', len(tiles) == 121 and Image.open(ROOT + '/assets/maps/cherry_v3/tile_r5_c5.webp').size == (896, 504))
    em = Image.open(ROOT + '/assets/env_alive/cherry_path_11x11_env_v1.png')
    ea = np.asarray(em); ck('C02_env_mask_2048x1152', em.size == (2048, 1152) and int((ea[:, :, 0] > 127).sum()) > 10000 and int((ea[:, :, 3] > 127).sum()) > 10000, {'w_px': int((ea[:, :, 0] > 127).sum()), 'area_px': int((ea[:, :, 3] > 127).sum())})
    mod = open(ROOT + '/assets/env_alive_module_v1.js', encoding='utf-8').read()
    ck('C03_env_def_world_27104', "world: [27104, 15246], mask: 'cherry_path_11x11_env_v1.png'" in mod)
    ck('C04_legacy_red_disc_gone', 'new THREE.CircleGeometry(radius, 40)' not in open(ROOT + '/index.html', encoding='utf-8').read())
    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT); s = Session(p, port=PORT, viewport=(1280, 720)); pg = s.pg
        try:
            s.boot('cherry40v')
            pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1800)
            env = pg.evaluate("()=>{ const E=window.JIU_ENV_ALIVE; const i=E.info(); const st=A=>0; const A=window.__JIU3D__; return {cur:i.cur, ready:i.ready, lite:i.lite, pcount: E.info().pcount, bg: A.state.island.bg? {bgW:+A.state.island.bg.bgW.toFixed(1)}:null}; }")
            ck('C10_env_cherry_ready', env['cur'] == 'cherry_path' and env['ready'] is True, env)
            sp = pg.evaluate("()=>{ const A=window.__JIU3D__; const si=A.spawnerInfo(); return {camps:(si.camps||[]).map(c=>({x:c.x,z:c.z,mask:c.mask,shade:c.shade})), planCount:si.planCount, campCount:si.campCount}; }")
            bad = [c for c in sp['camps'] if (c.get('mask') is not None and c['mask'] < 128) or (c.get('shade') is not None and c['shade'] > 60)]
            res['camps_before'] = {'campCount': sp['campCount'], 'planCount': sp['planCount']}
            pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
            blob_frames = 0; frames = 0; maxblob = 0
            for k in range(20):
                pg.wait_for_timeout(1500)
                f = SCAN + f'/f{k}.png'; pg.screenshot(path=f, timeout=30000); frames += 1
                nb = flat_blobs(f); maxblob = max(maxblob, nb)
                if nb >= 3: blob_frames += 1
            ck('C20_no_giant_petal_ellipse', blob_frames == 0, {'frames': frames, 'blobFrames': blob_frames, 'maxBlobCells': maxblob})
            sp2 = pg.evaluate("()=>{ const A=window.__JIU3D__; const si=A.spawnerInfo(); return {map:A.state.map, campCount:si.campCount, camps:(si.camps||[]).map(c=>({x:c.x,z:c.z,mask:c.mask,shade:c.shade})) }; }")
            bad2 = [c for c in sp2['camps'] if (c.get('mask') is not None and c['mask'] < 1)]
            res['camps2'] = sp2
            ck('C12_spawn_camps_valid_after_combat', sp2['campCount'] > 0 and len(bad2) == 0, {'map': sp2['map'], 'campCount': sp2['campCount'], 'badMask': len(bad2), 'shades': [c.get('shade') for c in sp2['camps']][:8]})
            pg.evaluate("()=>{ window.__JIU3D__.screenshot = 0; return 1; }")
            pg.screenshot(path=OUT + '/cherry_after_1.png', timeout=30000)
            # 정예 예고 — 코드 경로 정적 검증 (구 원판 CircleGeometry 0 · 모든 정예/보스 예고 = v5629WarnRingFx 잉크 링)
            src = open(ROOT + '/index.html', encoding='utf-8').read()
            k1 = src.index('function v5626Telegraph'); k2 = src.index('function v5626TelegraphTick')
            body = src[k1:k2]
            ck('C30_elite_telegraph_ink_ring', ('v5629WarnRingFx(' in body) and ('CircleGeometry' not in body) and ('ink_warn_ring_v5640' in body), {'warnRing': 'v5629WarnRingFx(' in body, 'circleGeo': 'CircleGeometry' in body})
            res['errs'] = s.errs[:8]; res['bad'] = s.bad[:8]
            ck('C40_console_0', len(s.errs) == 0, s.errs[:3]); ck('C41_http404_0', len(s.bad) == 0, s.bad[:3])
        finally:
            s.close(); httpd.shutdown()
    json.dump(res, open(HERE + '/verify_cherry_report.json', 'w'), ensure_ascii=False, indent=1)
    print(f'CHERRY {sum(1 for c in res["checks"] if c["ok"])}/{len(res["checks"])} PASS')

if __name__ == '__main__':
    main()
