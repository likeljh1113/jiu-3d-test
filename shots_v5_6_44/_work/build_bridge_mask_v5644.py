#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 #85602/#85605 (2975) — bridge_v1 walkable/shade 재베이킹 (수학 아크 폐기 · 121타일 스티치 실제 아트 픽셀 기반).

원칙:
  · 서쪽·동쪽 아크 모두 설계 수학 아크(design.py) 사용하지 않음.
  · 121타일 스티치 원본 아트(4224×2376)의 실제 돌바닥(stone floor) 픽셀만 추출.
  · 난간(발루스트·난간벽)은 morphological opening(r=22)으로 제거, 이후 안전 침식 r=34 mask px (30~40 범위).
  · 화로(불꽃 코어 blob 바닥 중심) 주변 디스크 컷 · 등대탑 밑동 폴리곤 컷.
  · 불변식 walk=0 ∩ shade>8 == 0 px · 보행 4연결 1성분.
  · shade = 보행 남쪽(화면 아래) 경계 바로 안쪽 띠 (전경 난간 X-ray) — 보행 픽셀에만.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
MAP = ROOT + '/assets/maps/bridge_v1'
WORK = os.path.dirname(os.path.abspath(__file__))
BR = WORK + '/bridge'
KW, KH = 4224, 2376

TOWER_POLY = [  # 실측 등대탑 밑동(기둥 + 계단) mask px — NW부터 시계방향
    (2193, 560), (2302, 560), (2302, 1252), (2314, 1270), (2304, 1382), (2296, 1445),
    (2152, 1448), (2062, 1318), (2050, 1292), (2128, 1268), (2148, 1246), (2140, 1186),
    (2196, 1148),
]
OPEN_R = 22       # 난간(발루스트) 제거 opening 반경
ERODE_R = 34      # 안전 침식 30~40 mask px


def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= r * r


def stitch():
    bg = Image.new('RGB', (KW, KH))
    for r in range(11):
        for c in range(11):
            im = Image.open(f'{MAP}/tile_r{r}_c{c}.webp').convert('RGB').resize((384, 216), Image.LANCZOS)   # v5.6.44 FIX: 타일 896×504 → 384×216 리샘플 후 스티치
            bg.paste(im, (c * 384, r * 216))
    return np.array(bg).astype(np.float32)


def main():
    art = stitch()
    Image.fromarray(art.astype(np.uint8)).save(f'{BR}/art_stitched_4224.png')
    R, G, B = art[:, :, 0], art[:, :, 1], art[:, :, 2]
    L = 0.299 * R + 0.587 * G + 0.114 * B

    # 1) 돌(land) = 바다가 아닌 밝은 석재 픽셀 — 작은 성분 제거 + 줄눈 메움
    land = (R > 95) & (L > 80)
    lab, n = ndi.label(land)
    sz = ndi.sum(land, lab, index=np.arange(1, n + 1))
    keep = np.zeros(n + 1, bool)
    for i, s in enumerate(sz, 1):
        if s >= 20000: keep[i] = True
    land = keep[lab]
    yy, xx = np.mgrid[-10:11, -10:11]
    land = ndi.binary_closing(land, structure=(xx * xx + yy * yy) <= 100)
    land = ndi.binary_opening(land, structure=np.ones((3, 3)))

    # 2) opening(r=22) → 난간/아치 등 얇은 석조 제거, 실제 돌바닥 몸통만 → 안전 침식 r=34
    #    v5.6.44 FIX: 다리 상판이 캔버스 좌/우/하 가장자리 밖으로 계속 이어지므로(타일 컷 경계) 가장자리 복제 패딩 후 morphology
    #    → 가장자리에서 침식이 줄지 않게 해 포탈(x=0/4224 끝)까지 walk=255 연결 유지.
    PAD = 70
    land_p = np.pad(land, PAD, mode='edge')
    op_p = ndi.binary_opening(land_p, structure=disk(OPEN_R))
    er_p = ndi.binary_erosion(op_p, structure=disk(ERODE_R))
    op = op_p[PAD:-PAD, PAD:-PAD]
    er = er_p[PAD:-PAD, PAD:-PAD]

    # 3) 등대탑 밑동 폴리곤 컷 (+4px 여유)
    tw = Image.new('L', (KW, KH), 0)
    ImageDraw.Draw(tw).polygon(TOWER_POLY, fill=255)
    tw_a = ndi.binary_dilation(np.array(tw) > 127, structure=np.ones((9, 9), bool))

    # 3b) v5.6.44: 다리 양 끝 포탈 연결 통로 — 아트가 캔버스 끝에서 상판이 좁아져(80px) 침식 r34 가 지워버리는 문제 수정.
    #     양 끝 200px 구간은 «실제 아트 돌바닥(land) ∩ 기존 v5.6.43 통로(old_walk)» 를 8px 여유 침식해 부활 → 포탈(x=0/4224)까지 walk=255 연결.
    try:
        old_w_p = np.array(Image.open(f'{BR}/walkable_before_v5643.png').convert('L')) > 127
        conn = old_w_p & ndi.binary_erosion(land_p, structure=disk(8))[PAD:-PAD, PAD:-PAD]
        conn[:, 200:KW - 430] = False   # 동쪽은 주 보행이 x≈3923 에서 끝나므로 3794..4223 구간 전체를 연결
        er = er | conn
    except Exception as e_conn:
        print('connector skipped', e_conn)

    # 4) 화로(불꽃 코어 blob) 바닥 중심 → 디스크 컷 (난간/화로 위 서기 0)
    core = (R > 195) & (G > 95) & (R - B > 75) & (R - G > 35)
    core = ndi.binary_opening(core, structure=np.ones((3, 3)))
    labf, nf = ndi.label(core)
    cuts = []
    for i, sl in enumerate(ndi.find_objects(labf), 1):
        m = (labf[sl] == i)
        area = int(m.sum())
        if area < 120: continue
        ys, xs = np.where(m); ys = ys + sl[0].start; xs = xs + sl[1].start
        y1 = ys.max(); sel = ys >= y1 - max(6, int(0.15 * (ys.max() - ys.min())))
        cx = float(xs[sel].mean()); cy = float(ys[sel].mean())
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        r = max(42.0, min(64.0, 0.5 * max(w, h) * 1.15))
        cuts.append((cx, cy, r, area))
    yyy, xxx = np.mgrid[0:KH, 0:KW]
    br = np.zeros((KH, KW), bool)
    for cx, cy, r, area in cuts:
        br |= ((xxx - cx) ** 2 + (yyy - cy) ** 2) <= r * r
    # 4b) 화로 불꽃 코어(실제 불꽃 픽셀)도 보행에서 제외 — 불꽃 위 서기 0 (시각 불꽃은 난간 쪽으로만 남음)
    flame = ndi.binary_dilation(core, structure=disk(12))
    br |= flame

    walk = er & ~tw_a & ~br
    # 5) 최대(주) 성분만 — 고립 조각 제거 · 작은 구멍 메움
    lab4, n4 = ndi.label(walk, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    s4 = ndi.sum(walk, lab4, index=np.arange(1, n4 + 1))
    big = int(np.argmax(s4)) + 1
    removed = [(i, int(x)) for i, x in enumerate(s4, 1) if i != big and x > 0]
    walk = (lab4 == big)
    inv = ~walk
    labh, nh = ndi.label(inv)
    sh = ndi.sum(inv, labh, index=np.arange(1, nh + 1))
    for i, x in enumerate(sh, 1):
        if x < 200: walk[labh == i] = True
    # 4연결 1성분 확정
    lab4, n4 = ndi.label(walk, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))

    # 6) shade — 보행 남쪽(아래) 경계 바로 안쪽 띠 (전경 난간 X-ray)
    nb = ~walk
    south = np.zeros((KH, KW), np.float32)
    for k in range(1, 27):             # 아래로 26px 이내 막힌 픽셀
        sh_k = np.roll(nb, -k, axis=0)
        sh_k[-k:, :] = False
        south = np.maximum(south, sh_k.astype(np.float32))
    south = ndi.binary_dilation(south > 0.5, structure=np.ones((3, 3), bool))
    # 경계에서 멀어질수록 부드럽게 감쇠: 남쪽 띠 거리장
    d_south = ndi.distance_transform_edt(~south)
    band = np.clip(1.0 - d_south / 26.0, 0, 1) * south
    band = ndi.gaussian_filter(band, sigma=2.4)
    shd = np.clip(band * 255.0 * 1.35, 0, 255)
    shd[~walk] = 0
    shd[shd <= 8] = 0

    # 7) 통계
    walk_px = int(walk.sum())
    inv_ov = int(((~walk) & (shd > 8)).sum())
    # 침범 검증: 보행 ∧ 불꽃 코어 = 0 · 보행 ∧ 바다(테두리와 연결된 큰 바다 성분) = 0
    sea = (R < 95) & (L < 112) & (B >= R - 6)
    lab_s, n_s = ndi.label(sea)
    ocean = np.zeros_like(sea)
    for i in range(1, n_s + 1):
        ys_s, xs_s = np.where(lab_s == i)
        if len(ys_s) and (ys_s.min() == 0 or xs_s.min() == 0 or ys_s.max() == KH - 1 or xs_s.max() == KW - 1) and len(ys_s) > 2000:
            ocean |= (lab_s == i)
    inv_fire = int((walk & core).sum())
    inv_sea = int((walk & ocean).sum())
    # BEFORE(구 v5643) 대비 변경
    oldw = np.array(Image.open(f'{BR}/walkable_before_v5643.png').convert('L')) > 127
    oldsh = np.array(Image.open(f'{BR}/shade_before_v5643.png').convert('L'))
    added = int((walk & ~oldw).sum()); removed_px = int((~walk & oldw).sum())
    stats = dict(
        version='v5.6.44', open_r=OPEN_R, erode_r=ERODE_R, braziers_cut=len(cuts),
        walk_px=walk_px, walk_fraction=round(float(walk.mean()), 5),
        shade_gt8_px=int((shd > 8).sum()), invariant_overlap_px=inv_ov,
        walk4_components=int(n4), removed_small_comps=[r for r in removed if r[1] >= 100],
        encroach_fire_px=inv_fire, encroach_sea_px=inv_sea,
        old_walk_px=int(oldw.sum()), added_vs_v5643_px=added, removed_vs_v5643_px=removed_px,
        bbox=[int(np.where(walk.any(axis=0))[0].min()), int(np.where(walk.any(axis=0))[0].max()),
              int(np.where(walk.any(axis=1))[0].min()), int(np.where(walk.any(axis=1))[0].max())],
    )
    print(json.dumps(stats, ensure_ascii=False))

    # 8) 저장
    Image.fromarray(walk.astype(np.uint8) * 255).save(f'{MAP}/walkable_mask.png')
    Image.fromarray(shd.astype(np.uint8)).save(f'{MAP}/shade_occl_mask.png')
    json.dump(stats, open(f'{WORK}/bridge_mask_v5644_stats.json', 'w'), ensure_ascii=False, indent=1)

    # 9) BEFORE / AFTER 오버레이 (네이티브 4224×2376 → 보기용)
    def overlay(mask, shade=None):
        ov = art.copy()
        ov[mask] = ov[mask] * 0.45 + np.array([0, 255, 90]) * 0.55
        if shade is not None:
            sm = shade > 8
            ov[sm] = ov[sm] * 0.55 + np.array([255, 40, 0]) * 0.45
        return Image.fromarray(ov.astype(np.uint8))
    before = overlay(oldw, oldsh); after = overlay(walk, shd)
    before.resize((1408, 792)).save(f'{BR}/bridge_before_v5644_view.jpg', quality=88)
    after.resize((1408, 792)).save(f'{BR}/bridge_after_v5644_view.jpg', quality=88)
    # 동쪽 아크 + C6 광장 연결부 크롭 (2900..4224 × 1600..2250)
    box_e = (2900, 1600, 4224, 2250)
    before.crop(box_e).save(f'{BR}/bridge_before_east_arc.jpg', quality=90)
    after.crop(box_e).save(f'{BR}/bridge_after_east_arc.jpg', quality=90)
    box_w = (0, 1650, 1500, 2300)
    before.crop(box_w).save(f'{BR}/bridge_before_west_arc.jpg', quality=90)
    after.crop(box_w).save(f'{BR}/bridge_after_west_arc.jpg', quality=90)
    box_c6 = (1450, 500, 2850, 1800)
    before.crop(box_c6).save(f'{BR}/bridge_before_c6_plaza.jpg', quality=90)
    after.crop(box_c6).save(f'{BR}/bridge_after_c6_plaza.jpg', quality=90)
    np.save(f'{BR}/walk_v5644.npy', walk)
    np.save(f'{BR}/shade_v5644.npy', shd)


if __name__ == '__main__':
    main()
