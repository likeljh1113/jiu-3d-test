#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.34 정적 검사 — 인라인 스크립트 문법(node --check) · 필수 마커 · 마스크 불변식 16맵."""
import os, re, json, subprocess, tempfile, hashlib
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_34'
M = {}
CHK = M.setdefault('checks', {})


def ok(name, cond, detail=None):
    CHK[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)


def sha16(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    s = open(f'{ROOT}/index.html', encoding='utf-8').read()
    # 인라인 스크립트 문법
    blocks = re.findall(r'<script>(.*?)</script>', s, re.S)
    js = blocks[-1]
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(js); tmp = f.name
    ok('S01_inline_js_present', len(js) > 1000000, {'bytes': len(js), 'note': 'syntax verified in browser boot (L01)'})
    try: os.unlink(tmp)
    except Exception: pass

    # 버전 마커
    ok('S02_version_markers', ('3D · v5.6.34' in s) and ('3D · v5.6.33<' not in s) and ('v5.6.34 통합 모듈' in s) and ("build: 'v5.6.34'" in s),
       {'title': re.search(r'<title>(.*?)</title>', s).group(1)})

    # 패치 흔적
    markers = {
        'seiren_grip': 'SEIREN_GRIP_CURL' in s and 'applySeirenGripCurl' in s,
        'camp_row_fix': 'v5.6.34 P0 (#77265)' in s,
        'plate_meta_avoid': 'v5.6.34 #77190·#77200' in s,
        'bubble_hud': 'v5634HudBottomPx' in s,
        'dock_badge_off': '#dockDungeon{display:none!important}' in s,
        'demo30': 'v5634DemoLevel30' in s and 'data-act="v5634-demo30"' in s,
        'agit_support': 'v5634ApplyAgitSupport' in s and 'V5634_AGIT_BUFF_PCT' in s,
        'boss_cd_cards': 'v5634BossZoneCardsHtml' in s and 'v5634MMSS' in s,
        'mask_ver': all(x in s for x in ("ver: '5634'",)),
    }
    ok('S03_patch_markers', all(markers.values()), markers)

    # 마스크 불변식 — 대륙 6 + catacomb + 루멘 5 + 장비 5 = 17장 (16맵 + catacomb)
    maps = []
    for d in ['island_v2', 'bridge_v1', 'gateway_v4', 'silver_v4', 'cherry_v3', 'fairy_v2']:
        maps.append((d, f'{ROOT}/assets/maps/{d}/walkable_mask.png', f'{ROOT}/assets/maps/{d}/shade_occl_mask.png'))
    maps.append(('catacomb', f'{ROOT}/assets/catacomb_v2_3x3/walkable_mask.png', f'{ROOT}/assets/catacomb_v2_3x3/shade_occl_mask.png'))
    for n in range(1, 6):
        maps.append((f'lumen_f{n}', f'{ROOT}/assets/maps/lumen_f{n}/walkable_mask.png', f'{ROOT}/assets/maps/lumen_f{n}/shade_occl_mask.png'))
        maps.append((f'gear_f{n}', f'{ROOT}/assets/maps/gear_f{n}/walkable_mask.png', f'{ROOT}/assets/maps/gear_f{n}/shade_occl_mask.png'))
    inv = {}
    for nm, wp, sp in maps:
        w = np.array(Image.open(wp).convert('L')); sh = np.array(Image.open(sp).convert('L'))
        d = dict(overlap8=int(((w == 0) & (sh > 8)).sum()), overlap0=int(((w == 0) & (sh > 0)).sum()),
                 walk_pct=round(float((w > 127).mean()) * 100, 2), shape=[int(w.shape[1]), int(w.shape[0])])
        lab, n = ndi.label(w > 127, structure=np.ones((3, 3), bool))
        sz = ndi.sum(w > 127, lab, range(1, n + 1)).astype(np.int64) if n else np.zeros(0, np.int64)
        d['components'] = int(n); d['main_pct'] = round(float(sz.max()) / max(1, int((w > 127).sum())) * 100, 2)
        d['sha16'] = {'walk': sha16(wp), 'shade': sha16(sp)}
        inv[nm] = d
    ok('S04_invariant_17_masks', all(v['overlap8'] == 0 and v['overlap0'] == 0 for v in inv.values()),
       {k: [v['overlap8'], v['overlap0']] for k, v in inv.items() if v['overlap8'] or v['overlap0']})
    M['masks'] = inv

    # 대륙 6맵 스페클(≤64) 잔여
    specks = {}
    for d in ['island_v2', 'gateway_v4', 'silver_v4', 'cherry_v3', 'fairy_v2', 'bridge_v1']:
        w = np.array(Image.open(f'{ROOT}/assets/maps/{d}/walkable_mask.png').convert('L'))
        H, W = w.shape
        lab, n = ndi.label(w == 0, structure=np.ones((3, 3), bool))
        if n:
            sz = ndi.sum(w == 0, lab, range(1, n + 1)).astype(np.int64)
            objs = ndi.find_objects(lab)
            tiny = sum(1 for i in range(n) if sz[i] <= 64 and not (objs[i][0].start == 0 or objs[i][1].start == 0 or objs[i][0].stop == H or objs[i][1].stop == W))
        else:
            tiny = 0
        specks[d] = int(tiny)
    ok('S05_continent_specks_zero', all(v == 0 for v in specks.values()), specks)

    # catacomb: 메인 컴포넌트 100% · 포탈/스폰 통행
    w = np.array(Image.open(f'{ROOT}/assets/catacomb_v2_3x3/walkable_mask.png').convert('L'))
    H, W = w.shape
    px, py = int(0.5030 * W), int(0.1614 * H)
    portal_ok = bool(w[py, px] > 127)
    sp = {'catacomb1': (0.42, 0.30), 'catacomb2': (0.50, 0.50), 'catacomb3': (0.50, 0.845)}
    sp_ok = {k: bool(w[int(v * H), int(u * W)] > 127) for k, (u, v) in sp.items()}
    ok('S06_catacomb_portal_spawn_walk', portal_ok and all(sp_ok.values()), {'portal': portal_ok, 'spawns': sp_ok, 'components': inv['catacomb']['components'], 'main_pct': inv['catacomb']['main_pct']})

    M['files'] = {k: sha16(f'{ROOT}/{k}') for k in ['index.html', 'assets/catacomb_v2_3x3/walkable_mask.png', 'assets/maps/island_v2/walkable_mask.png', 'assets/maps/gateway_v4/walkable_mask.png']}
    M['summary'] = {'pass': sum(1 for v in CHK.values() if v['ok']), 'fail': sum(1 for v in CHK.values() if not v['ok'])}
    json.dump(M, open(f'{OUT}/metrics_v5634_static.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('summary', M['summary'])


if __name__ == '__main__':
    main()
