#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 ① 태초의 섬 «살아있는 바람/물» 라이브 셰이더용 마스크·텍스처 빌더 (0 크레딧)
   입력: assets/island_v3_4x4/tile_r*_c*.webp (라이브 4×4 9856×5544) + walkable_mask.png + shade_occl_mask.png
   출력: assets/island_alive_base.webp (1344×756 · 2× = 2688×1512)
        assets/island_alive_mask.webp (RGBA: R=수관alpha G=잔디alpha B=물alpha A=물내부가중치)
        assets/island_alive_flow.webp (RGBA: R=fx G=fy B=폭포마스크 A=바다마스크)
        shots_v5_6_4/alive/alive_mask_board.png (검수 보드)
   프리뷰(preview_island_alive_shader/build_preview.py) 마스크 규칙·파라미터 그대로, 라이브 맵 좌표로 재계산.
"""
import os, json, math
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # work/jiu-3d-test-ghpages
ASSETS = os.path.join(ROOT, 'assets')
SRC = os.path.join(ASSETS, 'island_v3_4x4')
OUT = os.path.join(ROOT, 'shots_v5_6_4', 'alive')
W0, H0 = 1344, 756
WIND = np.array([0.93, 0.37], np.float32); WIND /= np.linalg.norm(WIND)
PERP = np.array([-WIND[1], WIND[0]], np.float32)


def clean_components(m, minsz):
    m8 = m.astype(np.uint8)
    m8 = cv2.morphologyEx(m8, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m8, 8)
    keep = np.zeros(n, bool); keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= minsz
    return keep[lab]


def main():
    os.makedirs(OUT, exist_ok=True)
    raw = cv2.imread(os.path.join(OUT, 'live_master_1344x756.png'))
    assert raw is not None and raw.shape[:2] == (H0, W0)
    wk = cv2.imread(os.path.join(OUT, 'walkable_1344x756.png'), 0)
    sh = cv2.imread(os.path.join(OUT, 'shade_1344x756.png'), 0)
    rgb = raw[:, :, ::-1].astype(np.float32) / 255.0
    hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV)
    H, S, V = [hsv[..., i].astype(int) for i in range(3)]
    R, G, B = rgb[..., 0] * 255, rgb[..., 1] * 255, rgb[..., 2] * 255

    # ---- green strict test (preview rule) ----
    strict = (H >= 25) & (H <= 62) & (S >= 70) & (V >= 45) & ((B / np.maximum(G, 1)) < 0.61)
    canopy = strict & (sh >= 100) & (V <= 125)
    grass = strict & (~canopy) & (wk == 255)

    # ---- explicit structure exclusions (0.0px 고정) : 라이브 4×4 맵 실측 좌표 ----
    #  고대 유적 원형 바닥 (좌상단) · 세계수 광장 포석 · 3배 석조 대교 · 동쪽 나무다리 · 부두 데크 · 12시 성문 계단 · 1시 방향 성문/계단
    ex_grass = np.zeros((H0, W0), np.uint8)
    cv2.ellipse(ex_grass, (160, 242), (152, 108), 0, 0, 360, 255, -1)      # 유적 바닥
    cv2.ellipse(ex_grass, (712, 244), (162, 104), 0, 0, 360, 255, -1)      # 세계수 광장 포석
    cv2.rectangle(ex_grass, (552, 396), (766, 508), 255, -1)               # 3배 석조 대교
    cv2.rectangle(ex_grass, (1028, 302), (1194, 406), 255, -1)             # 동쪽 나무다리
    cv2.rectangle(ex_grass, (476, 646), (750, 746), 255, -1)               # 부두·잔교
    cv2.rectangle(ex_grass, (300, 90), (510, 216), 255, -1)                # 12시 성문·계단
    ex_canopy = np.zeros((H0, W0), np.uint8)
    cv2.ellipse(ex_canopy, (160, 242), (152, 108), 0, 0, 360, 255, -1)     # 유적 기둥·아치 (이끼 녹색 오분류 제거)
    cv2.rectangle(ex_canopy, (322, 92), (508, 216), 255, -1)               # 성문 돌벽·계단
    cv2.rectangle(ex_canopy, (476, 646), (750, 746), 255, -1)              # 부두
    grass &= ~(ex_grass > 0)
    canopy &= ~(ex_canopy > 0)

    canopy_c = clean_components(canopy, 40)
    grass_c = clean_components(grass, 30)

    # ---- water ----
    wc = (wk == 0) & (H >= 70) & (H <= 115) & (S >= 25) & (V >= 35)
    foam = (wk == 0) & (S <= 70) & (V >= 150)
    near = cv2.dilate(wc.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    foam &= near
    water = (wc | foam).astype(np.uint8)
    water = cv2.morphologyEx(water, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0

    n, lab, stats, cent = cv2.connectedComponentsWithStats(water.astype(np.uint8), 8)
    # categories: 1 east river A, 2 east river B, 3 west river, 4 NE waterfall, 5 NE pond, 6 west waterfall, 7 west pond, 8 top waterfall
    cat = np.zeros((H0, W0), np.uint8)
    xs_grid = np.arange(W0)[None, :].repeat(H0, 0)
    ys_grid = np.arange(H0)[:, None].repeat(W0, 1)
    sea_bin = np.zeros((H0, W0), bool)
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if a < 80:
            continue
        m = lab == i
        if y + h >= H0 - 1 or x <= 0 and y >= 560:                   # 남쪽 바다(부두 앞) · 좌하단 바다
            sea_bin |= m
        elif x + w >= W0 - 1:                                       # 동쪽 강 (오른쪽 경계로 흘러나옴)
            cat[m] = 1
        elif x >= 740 and y >= 320 and y <= 470:                     # 동쪽 강 중단(나무다리 서쪽)
            cat[m] = 2
        elif x <= 10 and y >= 380:                                   # 서쪽 강·폭포·연못
            z = m & (xs_grid >= 86) & (xs_grid <= 160) & (ys_grid >= 430) & (ys_grid <= 548)
            cat[z] = 6                                               # 서쪽 폭포
            p = m & ~z & (xs_grid < 300) & (ys_grid >= 492)
            cat[p] = 7                                               # 서쪽 연못
            cat[m & (cat == 0)] = 3                                  # 서쪽 강
        elif x >= 1100 and y <= 160:                                # 북동 폭포 + 연못
            z = m & (xs_grid >= 1180) & (xs_grid <= 1260) & (ys_grid >= 48) & (ys_grid <= 124)
            cat[z] = 4                                               # 북동 폭포
            cat[m & (cat == 0)] = 5                                  # 북동 연못
        elif x >= 490 and x <= 580 and y <= 70:                     # 북쪽 절벽 작은 폭포
            cat[m] = 8
        else:
            sea_bin |= m
    # any unassigned water pixel -> sea
    unassigned = water & ~sea_bin & (cat == 0)
    sea_bin |= unassigned
    flow_bin = cat > 0
    wf_bin = (cat == 4) | (cat == 6) | (cat == 8)

    dirs = {1: (-1.0, 0.10), 2: (-1.0, 0.18), 3: (-1.0, 0.16), 4: (0.0, 1.0), 5: (-0.80, 0.14), 6: (-0.08, 1.0), 7: (-0.80, 0.10), 8: (0.0, 1.0)}
    fx = np.zeros((H0, W0), np.float32); fy = np.zeros((H0, W0), np.float32)
    for c, (vx, vy) in dirs.items():
        m = cat == c
        nrm = math.hypot(vx, vy) or 1.0
        fx[m] = vx / nrm; fy[m] = vy / nrm
    fx_w = cv2.GaussianBlur(fx * flow_bin, (0, 0), 1.2); fy_w = cv2.GaussianBlur(fy * flow_bin, (0, 0), 1.2)
    fb_f = cv2.GaussianBlur(flow_bin.astype(np.float32), (0, 0), 1.2)
    fx = np.where(fb_f > 1e-3, fx_w / np.maximum(fb_f, 1e-3), 0).astype(np.float32)
    fy = np.where(fb_f > 1e-3, fy_w / np.maximum(fb_f, 1e-3), 0).astype(np.float32)
    nrm = np.maximum(np.sqrt(fx * fx + fy * fy), 1e-4)
    fx /= nrm; fy /= nrm

    # ---- alphas / weights ----
    a_c = cv2.GaussianBlur(canopy_c.astype(np.float32), (0, 0), 0.75)
    a_g = cv2.GaussianBlur(grass_c.astype(np.float32), (0, 0), 0.75)
    a_w = cv2.GaussianBlur(water.astype(np.float32), (0, 0), 0.8)
    sea_a = cv2.GaussianBlur(sea_bin.astype(np.float32), (0, 0), 0.8)
    flow_a = cv2.GaussianBlur(flow_bin.astype(np.float32), (0, 0), 0.8)
    wf_a = cv2.GaussianBlur(wf_bin.astype(np.float32), (0, 0), 0.8)
    wfm = (wf_a > 0.5).astype(np.uint8)
    wfd = cv2.distanceTransform(wfm, cv2.DIST_L2, 5)
    wf_tap = np.clip(wfd / 1.0, 0, 1).astype(np.float32)
    wf_m = wf_a * wf_tap

    wmask = (a_w > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(wmask, cv2.DIST_L2, 5)
    int_w = np.clip(dist / 1.6, 0, 1).astype(np.float32)

    # ---- pack textures ----
    mask_rgba = np.stack([a_c, a_g, a_w, int_w], -1)
    mask_u8 = np.clip(mask_rgba * 255.0 + 0.5, 0, 255).astype(np.uint8)
    flow_rgba = np.stack([fx * 0.5 + 0.5, fy * 0.5 + 0.5, wf_m, sea_a], -1)
    flow_u8 = np.clip(flow_rgba * 255.0 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(mask_u8, 'RGBA').save(os.path.join(ASSETS, 'island_alive_mask.png'), optimize=True)
    Image.fromarray(flow_u8, 'RGBA').save(os.path.join(ASSETS, 'island_alive_flow.png'), optimize=True)

    # base at 2688×1512 (2×) with extended foliage colors for the sway silhouette (preview extend_color)
    base2 = cv2.imread(os.path.join(OUT, 'live_master_2688x1512.png'))
    b2 = cv2.cvtColor(base2, cv2.COLOR_BGR2RGB).astype(np.float32)
    # extend colors outward from masks (upscale masks to 2688×1512, dilate 12px ≈ 6 ref px)
    def extend(base_u8, alpha_small):
        a2 = cv2.resize(alpha_small.astype(np.float32), (base_u8.shape[1], base_u8.shape[0]), interpolation=cv2.INTER_LINEAR)
        src = a2 > 0.5
        c = np.where(src[..., None], base_u8, 0).astype(np.float32)
        a = src.astype(np.float32)
        k3 = np.ones((3, 3), np.uint8)
        for _ in range(12):
            dc = cv2.dilate(c, k3); da = cv2.dilate(a, k3)
            fill = (a <= 1e-6) & (da > 1e-6)
            c[fill] = dc[fill] / da[fill][:, None]
            a[fill] = 1.0
        out = base_u8.copy()
        out[a > 1e-6] = c[a > 1e-6]
        return out
    b2e = extend(b2, np.maximum(a_c, a_g))
    Image.fromarray(np.clip(b2e + 0.5, 0, 255).astype(np.uint8), 'RGB').save(os.path.join(ASSETS, 'island_alive_base.webp'), quality=86, method=4)

    # ---- stats + leaves json ----
    rng = np.random.default_rng(20261229)
    PALETTE = [(0.63, 0.80, 0.34), (0.91, 0.80, 0.38), (0.73, 0.86, 0.42), (0.96, 0.88, 0.55), (0.52, 0.74, 0.30)]
    leaves = []
    for i in range(36):
        sp = float(rng.uniform(34, 60))
        ang = math.atan2(WIND[1], WIND[0]) + float(rng.uniform(-0.16, 0.16))
        L = float(rng.uniform(2.6, 4.2))
        col = PALETTE[int(rng.integers(0, len(PALETTE)))]
        leaves.append(dict(x0=float(rng.uniform(0, W0)), y0=float(rng.uniform(0, H0)), vx=round(sp * math.cos(ang), 2), vy=round(sp * math.sin(ang), 2),
                           wobA=round(float(rng.uniform(4, 10)), 2), wobk=int(rng.integers(2, 4)), wobp=round(float(rng.uniform(0, 6.2831853)), 3),
                           ang0=round(float(ang + rng.uniform(-0.8, 0.8)), 3), spin=round(float(rng.uniform(-0.55, 0.55)), 3),
                           L=round(L, 2), Wd=round(L * float(rng.uniform(0.36, 0.48)), 2), color=[round(v, 2) for v in col],
                           off=round(float(rng.uniform(0, 6.0)), 3), op=round(float(rng.uniform(0.62, 0.88)), 3)))
    info = dict(W=W0, H=H0, canopyPx=int(canopy_c.sum()), grassPx=int(grass_c.sum()), waterPx=int(water.sum()), wfPx=int(wf_bin.sum()),
                seaPx=int(sea_bin.sum()), catPx={str(c): int((cat == c).sum()) for c in range(1, 9)},
                alphaCanopyPct=round(float(canopy_c.mean() * 100), 2), alphaGrassPct=round(float(grass_c.mean() * 100), 2), alphaWaterPct=round(float(water.mean() * 100), 2),
                files={f: os.path.getsize(os.path.join(ASSETS, f)) for f in ['island_alive_base.webp', 'island_alive_mask.png', 'island_alive_flow.png']},
                leaves=leaves)
    json.dump(info, open(os.path.join(OUT, 'alive_assets_info.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in info.items() if k != 'leaves'}, ensure_ascii=False))

    # ---- review board (mask vis + overlay) ----
    vis = np.zeros((H0, W0, 3), np.uint8)
    vis[..., 2] = np.clip(a_c * 255, 0, 255).astype(np.uint8)
    vis[..., 1] = np.clip(a_g * 255, 0, 255).astype(np.uint8)
    vis[..., 0] = np.clip(a_w * 255, 0, 255).astype(np.uint8)
    vis[wf_bin] = (255, 255, 255)
    ov = cv2.addWeighted(raw, 0.5, vis, 0.5, 0)
    board = np.zeros((H0 * 2, W0, 3), np.uint8)
    board[:H0] = vis; board[H0:] = ov
    cv2.imwrite(os.path.join(OUT, 'alive_mask_board.png'), board)


if __name__ == '__main__':
    main()
