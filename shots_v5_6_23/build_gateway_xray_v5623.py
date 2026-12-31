#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.23 — #68977·2688 ① 1.5 서단 대교(관문길 gateway_v4) X-ray 확장
   · 앞쪽 난간 띠(rows 2019–2056 × cols 0–359) 위로 솟은
     ① 화로 기둥 윗부분(rows 1994–2018 · cols 95–137) ② 사각 기둥 윗부분(rows 2007–2018 · cols 288–323)
     = walk=255 + shade_occl=170 (노란 X-ray) 로 확장.
   · 난간 아래 앞벽·아치·물속 기둥·해자 물 = walk=0 + shade_occl=0 유지(손대지 않음).
   · 불변식 walk=0 ∩ shade_occl>8 == 0 px (전 6맵) 재확인.
"""
import os, json, hashlib
import numpy as np
from PIL import Image, ImageDraw

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_23'
GW = f'{ROOT}/assets/maps/gateway_v4'
BEFORE_W = f'{OUT}/backup/gateway_v4_masks/walkable_mask.png'
BEFORE_S = f'{OUT}/backup/gateway_v4_masks/shade_occl_mask.png'
CANON = '/workspace/work/aden-idle-rpg/map_15_gateway_v4_v5623_west_bridge_xray'

BAND = (2019, 2056, 0, 359)           # rows 2019..2056 · cols 0..359 (v5.6.21 X-ray 난간 띠)
PILLARS = [
    ('furnace_pillar_top', 1990, 2018, 95, 140),   # 2018행 cols 0–90 은 난간 상단 선(불변) — 기둥 실루엣은 cols 95–137
    ('square_pillar_top', 1990, 2018, 285, 327),
]


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    os.makedirs(CANON, exist_ok=True)
    w0 = np.array(Image.open(BEFORE_W).convert('L'))
    s0 = np.array(Image.open(BEFORE_S).convert('L'))
    assert w0.shape == (2376, 4224) and s0.shape == (2376, 4224)
    w = w0.copy(); s = s0.copy()

    pillar_stats = {}
    change_mask = np.zeros(w.shape, bool)
    for name, r0, r1, c0, c1 in PILLARS:
        box = np.zeros(w.shape, bool)
        box[r0:r1 + 1, c0:c1 + 1] = True
        sel = box & (w0 == 0)
        ys, xs = np.where(sel)
        assert len(ys) > 0, name
        w[sel] = 255; s[sel] = 170
        change_mask |= sel
        pillar_stats[name] = {
            'box_rows': [r0, r1], 'box_cols': [c0, c1],
            'px': int(sel.sum()),
            'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
            'walk255': int((w[sel] == 255).sum()), 'shade170': int((s[sel] == 170).sum()),
        }

    # ── 불변식·변경 경계 검증 ──
    changed = (w != w0) | (s != s0)
    assert int((changed & ~change_mask).sum()) == 0, 'change leaked outside pillar tops'
    assert set(np.unique(w[change_mask]).tolist()) == {255}
    assert set(np.unique(s[change_mask]).tolist()) == {170}
    inv_gw = int(((w == 0) & (s > 8)).sum())
    band = np.zeros(w.shape, bool); band[BAND[0]:BAND[1] + 1, BAND[2]:BAND[3] + 1] = True
    band_y = int((band & (w == 255) & (s == 170)).sum())
    # 물·앞벽·아치 영역(rows 2057..2376, cols 0..470) 은 완전 불변
    under = np.zeros(w.shape, bool); under[2057:2376, 0:470] = True
    under_walk0 = int((under & (w == 0)).sum())
    under_changed = int((changed & under).sum())
    # 기둥 바로 위·옆 덱(rows 1985..1993) 은 불변
    above_changed = int(changed[:1994].sum())
    # 교량 상판(rows 1950..2018, cols 0..359) walk 통행: 좌→우 연속
    deck_ok = bool((w[2000, 0:360] == 255).all() and (w[1990, 0:360] == 255).all())
    # 노란 픽셀 총량(전 맵)
    def yellow(ww, ss):
        return int(((ww == 255) & (ss >= 100)).sum())

    # 전 6맵 불변식
    maps = {}
    inv_all = True
    for d in sorted(os.listdir(f'{ROOT}/assets/maps')):
        wp, sp = f'{ROOT}/assets/maps/{d}/walkable_mask.png', f'{ROOT}/assets/maps/{d}/shade_occl_mask.png'
        if not (os.path.exists(wp) and os.path.exists(sp)):
            continue
        ww = np.array(Image.open(wp).convert('L')); ss = np.array(Image.open(sp).convert('L'))
        v = int(((ww == 0) & (ss > 8)).sum())
        maps[d] = {'walk0_shade_gt8': v, 'yellow_px': int(((ww == 255) & (ss >= 100)).sum())}
        inv_all = inv_all and v == 0

    rep = {
        'version': 'v5.6.23', 'issue': '#68977 · 2688', 'map': 'highway (1.5 관문길 gateway_v4)', 'bridge': '1.5 서단 대교',
        'mask_px': [4224, 2376],
        'before_sha16': {'walk': sha16(BEFORE_W), 'shade': sha16(BEFORE_S)},
        'pillars': pillar_stats,
        'changed_px': int(changed.sum()),
        'band_yellow_px': band_y,
        'yellow_total_before': yellow(w0, s0), 'yellow_total_after': yellow(w, s),
        'invariant_gateway_walk0_shade8': inv_gw,
        'six_map_invariant_all_zero': bool(inv_all), 'maps': maps,
        'under_railing_walk0_px': under_walk0, 'under_railing_changed_px': under_changed,
        'above_1993_changed_px': above_changed,
        'deck_row2000_walk255_all': deck_ok,
        'rule': '앞 난간 띠 + 그 위로 솟은 화로 기둥 윗부분·사각 기둥 윗부분 = walk 255 + shade_occl 170 (X-ray) · 난간 아래 앞벽·아치·물속 기둥·해자 물 = walk 0 + shade 0 유지',
    }
    assert inv_gw == 0 and inv_all and under_changed == 0 and above_changed == 0 and deck_ok

    # ── 저장 (라이브 + 정본) ──
    Image.fromarray(w, 'L').save(f'{GW}/walkable_mask.png', optimize=True)
    Image.fromarray(s, 'L').save(f'{GW}/shade_occl_mask.png', optimize=True)
    Image.fromarray(w, 'L').save(f'{CANON}/walkable_mask_v5623.png', optimize=True)
    Image.fromarray(s, 'L').save(f'{CANON}/shade_occl_mask_v5623.png', optimize=True)
    Image.fromarray((change_mask * 255).astype(np.uint8), 'L').save(f'{CANON}/changed_px_mask.png', optimize=True)
    rep['after_sha16'] = {'walk': sha16(f'{GW}/walkable_mask.png'), 'shade': sha16(f'{GW}/shade_occl_mask.png')}
    json.dump(rep, open(f'{OUT}/gateway_xray_v5623_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(rep, open(f'{CANON}/build_report_v5623.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # ── BEFORE/AFTER 마스크 오버레이 크롭 (cols 0..470 · rows 1960..2115) ──
    S = 2464 / 384.0
    r0, r1, c0, c1 = 1960, 2115, 0, 470
    W = int(round((c1 - c0) * S)); H = int(round((r1 - r0) * S))

    def art_crop():
        art = Image.new('RGB', (W, H), (8, 10, 14))
        for tr in [9, 10]:
            for tc in [0, 1]:
                mx0, mx1, my0, my1 = tc * 384, (tc + 1) * 384, tr * 216, (tr + 1) * 216
                ix0, ix1, iy0, iy1 = max(mx0, c0), min(mx1, c1), max(my0, r0), min(my1, r1)
                if ix0 >= ix1 or iy0 >= iy1:
                    continue
                t = Image.open(f'{GW}/tile_r{tr}_c{tc}.webp').convert('RGB')
                sx0, sx1 = int((ix0 - mx0) * S), int((ix1 - mx0) * S)
                sy0, sy1 = int((iy0 - my0) * S), int((iy1 - my0) * S)
                part = t.crop((sx0, sy0, sx1, sy1)).resize((int(round((ix1 - ix0) * S)), int(round((iy1 - iy0) * S))), Image.LANCZOS)
                art.paste(part, (int(round((ix0 - c0) * S)), int(round((iy0 - r0) * S))))
        return art

    art = art_crop()
    for tag, ww, ss in [('before', w0, s0), ('after', w, s)]:
        wimg = Image.fromarray(ww[r0:r1, c0:c1]).resize((W, H), Image.NEAREST)
        simg = Image.fromarray(ss[r0:r1, c0:c1]).resize((W, H), Image.NEAREST)
        wa = np.array(wimg); sa = np.array(simg)
        a = np.array(art).astype(np.float32)
        ov = a.copy()
        red = (wa == 0)
        yel = (wa == 255) & (sa >= 100)
        ov[red] = ov[red] * 0.58 + np.array([255, 40, 40]) * 0.42
        ov[yel] = ov[yel] * 0.58 + np.array([250, 220, 40]) * 0.42
        out = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
        if tag == 'after':
            d = ImageDraw.Draw(out)
            # 변경 픽셀 외곽선 (초록 점선 박스 대신 외곽 사각형 표시)
            for name, st in pillar_stats.items():
                x0 = int(round((st['bbox'][0] - c0) * S)); x1 = int(round((st['bbox'][2] + 1 - c0) * S))
                y0 = int(round((st['bbox'][1] - r0) * S)); y1 = int(round((st['bbox'][3] + 1 - r0) * S))
                d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=(60, 255, 120), width=2)
        out.save(f'{OUT}/raw/gw_west_bridge_xray_{tag}.png')
        out.save(f'{CANON}/west_bridge_xray_{tag}.png')
        # 2x 축소본 (보드용)
        out.resize((W // 2, H // 2), Image.LANCZOS).save(f'{OUT}/_work/gw_west_bridge_xray_{tag}_half.png')
    print(json.dumps(rep, ensure_ascii=False, indent=1)[:1800])
    print('OK', pillar_stats)


if __name__ == '__main__':
    main()
