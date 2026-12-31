#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.31 P0 (#75909) — ③ 백은의 성채 to_boss_gate(u .8929,v .246) · to_spider_corridor(u .0908,v .2989)
주변 walk 마스크 실측 + 빈 땅 위 투명 walk=0 스페클 제거 + 포탈 반경 1.25wu 클린 개방."""
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
MASK = os.path.join(ROOT, 'assets/maps/silver_v4/walkable_mask.png')
BACKUP = os.path.join(HERE, 'backup/silver_walkable_mask_before_v5631.png')
RAW = os.path.join(HERE, 'raw')
W, H = 4224, 2376
PXW, PXZ = 56.2, 13.8
PORTALS = {'to_boss_gate': (0.8929, 0.246), 'to_spider_corridor': (0.0908, 0.2989)}


def ellipse(rx, ry):
    yy, xx = np.ogrid[-ry:ry + 1, -rx:rx + 1]
    return (xx.astype(np.float32) / rx) ** 2 + (yy.astype(np.float32) / ry) ** 2 <= 1.0


def grid(arr, u, v, half=3.0, step=0.25):
    def val(x, y):
        x = int(round(x)); y = int(round(y))
        if x < 0 or x >= W or y < 0 or y >= H: return 0
        return 1 if arr[y, x] else 0
    def blocked(wx, wz):
        px, py = u * W + wx * PXW, v * H + wz * PXZ
        if val(px, py) == 0: return True
        for dx, dz in [(0.13, 0), (-0.13, 0), (0, 0.13), (0, -0.13), (0.09, 0.09), (-0.09, -0.09)]:
            if val(px + dx * PXW, py + dz * PXZ) == 0: return True
        return False
    n = int(round(half / step)); out = []
    for iz in range(-n, n + 1):
        out.append(''.join('P' if (ix == 0 and iz == 0) else ('#' if blocked(ix * step, -iz * step) else ' ') for ix in range(-n, n + 1)))
    return out


def main():
    os.makedirs(RAW, exist_ok=True)
    if not os.path.exists(BACKUP):
        Image.open(MASK).save(BACKUP)
    orig = np.array(Image.open(BACKUP).convert('L'))
    A = orig > 127
    stats = {}
    for nm, (u, v) in PORTALS.items():
        g = grid(A, u, v)
        open(f'{RAW}/grid_before_{nm}.txt', 'w').write('\n'.join(g))
        stats[nm] = {'blocked_before': sum(r.count('#') for r in g), 'portal_cell_walk': bool(A[int(v * H), int(u * W)])}
    # 1) 두 포탈 주변(±0.06u · ±0.09v) 소형 walk=0 성분 제거
    zero = ~A
    lab, n = ndimage.label(zero, structure=np.ones((3, 3)))
    sizes = ndimage.sum(zero, lab, index=np.arange(1, n + 1))
    cleared = set()
    for nm, (u, v) in PORTALS.items():
        cx, cy = u * W, v * H
        x0, x1 = int(cx - 0.06 * W), int(cx + 0.06 * W); y0, y1 = int(cy - 0.09 * H), int(cy + 0.09 * H)
        ids = np.unique(lab[y0:y1, x0:x1]); ids = ids[ids > 0]
        for i in ids:
            if sizes[i - 1] < 5000: cleared.add(int(i))
    cl = np.isin(lab, list(cleared))
    A2 = A | cl
    # 2) 스무딩 closing + 미세 opening (전역 — 소형 성분만 제거된 상태라 안전)
    A2 = ndimage.binary_closing(A2, structure=ellipse(6, 2), border_value=1)
    A2 = ndimage.binary_opening(A2, structure=ellipse(2, 1))
    A2 = A2 | A          # 원본 walkable 은 절대 줄이지 않음
    # 3) 포탈 반경 1.25wu 클린 타원
    for nm, (u, v) in PORTALS.items():
        cx, cy = int(u * W), int(v * H)
        el = ellipse(70, 17)
        A2[cy - 17:cy + 18, cx - 70:cx + 71] |= el
    out = (A2.astype(np.uint8) * 255)
    Image.fromarray(out, 'L').save(MASK)
    for nm, (u, v) in PORTALS.items():
        g = grid(A2, u, v)
        open(f'{RAW}/grid_after_{nm}.txt', 'w').write('\n'.join(g))
        stats[nm]['blocked_after'] = sum(r.count('#') for r in g)
        stats[nm]['blocked_near_after'] = sum(r.count('#') for r in grid(A2, u, v, 1.5, 0.25))
        stats[nm]['blocked_near_before'] = sum(r.count('#') for r in grid(A, u, v, 1.5, 0.25))
    stats['cleared_components'] = len(cleared); stats['cleared_px'] = int(cl.sum())
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    json.dump(stats, open(f'{HERE}/_work/silver_mask_stats.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
