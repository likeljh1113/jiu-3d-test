#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 — bridge_v1(walkable/shade) 재베이킹 + water 전용 alive_mask (0 크레딧).

원칙(브리프 #85026·#85345·#85376·#85383):
  · walk=255 = 난간 안쪽 순수 돌바닥(상판 아크 2줄기 + 광장 바닥)만.
  · 화로 · 난간 · 등대탑 하부 기둥(계단 포함) · 바다 = walk=0 하드 차단.
  · 불변식 walk=0 ∩ shade>8 == 0 px · 보행 4연결 1성분.
  · shade = 앞(남) 난간 바로 안쪽 바닥 띠만(걸어갈 때만 X-ray) + 광장 남쪽 림 안쪽 띠.
  · alive_mask.png = 물(바다) 전용 마스크 (광장·상판·등대탑·난간 0%).
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, '/workspace/work/aden-idle-rpg/map_bridge_hq_11x11_20270101')
import design as D

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
MAP = ROOT + '/assets/maps/bridge_v1'
WORK = os.path.dirname(os.path.abspath(__file__))
S = D.S
KW, KH = D.KW, D.KH          # 4224 x 2376
cx, cy = D.PLAZA
CX, CY = cx * S, cy * S      # 2112.0, 1152.9 (design plaza center, mask px)

ART_PLAZA = (2107.0, 1180.0)  # 실측 아트 광장 중심(mask px)
RAIL_THICK_MASK = 34.0        # 광장 테두리 난간 실측 두께(mask px)
TOWER_POLY = [                # 실측 등대탑 밑동(기둥 + 계단) mask px — NW부터 시계방향
    (2193, 560), (2302, 560), (2302, 1252), (2314, 1270), (2304, 1382), (2296, 1445),
    (2152, 1448), (2062, 1318), (2050, 1292), (2128, 1268), (2148, 1246), (2140, 1186),
    (2196, 1148),
]


def load_art():
    bg = Image.new('RGB', (KW, KH))
    for r in range(11):
        for c in range(11):
            im = Image.open(f'{MAP}/tile_r{r}_c{c}.webp').convert('RGB')
            bg.paste(im, (c * 384, r * 216))
    return np.array(bg).astype(np.float32)


def art_land(a):
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    L = 0.299 * R + 0.587 * G + 0.114 * B
    land = (R > 95) & (L > 80)
    # 바닥 안쪽 어두운 줄눈·인레이 홈(3~8px)을 메운다 — 원판 닫힘(반지름 10)
    yy, xx = np.mgrid[-10:11, -10:11]
    land = ndi.binary_closing(land, structure=(xx * xx + yy * yy) <= 100)
    land = ndi.binary_opening(land, structure=np.ones((3, 3)))
    lab, n = ndi.label(land)
    # 성분: 거대 성분 전부(등대탑 기둥이 광장을 동/서로 갈라놓으므로 다중 성분 허용)
    sz = ndi.sum(land, lab, index=np.arange(1, n + 1))
    keep = np.zeros(n + 1, bool)
    for i, s in enumerate(sz, start=1):
        if s >= 20000: keep[i] = True
    land = keep[lab]
    return land


def deck_polygon(which, n=420, extra_s=0.0, extra_n=0.0):
    sm = D.arc_samples(which, n)
    north, south = [], []
    for o in sm:
        h = D.half_width(which, o['s'])
        hn = max(6.0, h - D.RAIL_N - extra_n)
        hs = max(6.0, h - D.RAIL_S - extra_s)
        north.append((o['x'] + o['nx'] * hn, o['y'] + o['ny'] * hn))
        south.append((o['x'] - o['nx'] * hs, o['y'] - o['ny'] * hs))
    return north + south[::-1]


def sc(pts):
    return [(x * S, y * S) for x, y in pts]


def build():
    art = load_art()
    land = art_land(art)

    # ── 1) 광장 바닥: 아트 돌바닥(land) ∩ 광장 원 → 난간 두께만큼 침식 ──
    yy, xx = np.mgrid[0:KH, 0:KW]
    rr = np.sqrt((xx - ART_PLAZA[0]) ** 2 + (yy - ART_PLAZA[1]) ** 2)
    plaza_zone = rr <= 640.0
    plaza_src = land & plaza_zone
    # 타일 경계(y=648, x=1536)에서 아트가 잘린 곳: 침식은 그대로 적용(보수적)
    plaza_core = ndi.binary_erosion(plaza_src, structure=np.ones((RAIL_THICK_MASK * 2 + 1,) * 2, bool)) if False else None
    # 원형(디스크) 침식
    rad = int(RAIL_THICK_MASK)
    py, px = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    disk = (px * px + py * py) <= rad * rad
    plaza_core = ndi.binary_erosion(plaza_src, structure=disk)
    # 등대탑 밑동 폴리곤 차단
    tw = Image.new('L', (KW, KH), 0)
    ImageDraw.Draw(tw).polygon(TOWER_POLY, fill=255)
    tw_a = np.array(tw) > 127
    tw_a = ndi.binary_dilation(tw_a, structure=np.ones((5, 5), bool))
    plaza_core &= ~tw_a

    # ── 2) 상판(아크 2줄기): 난간 두께만큼 안쪽만 ──
    deck = Image.new('L', (KW, KH), 0)
    dd = ImageDraw.Draw(deck)
    for which in ('W', 'E'):
        dd.polygon(sc(deck_polygon(which)), fill=255)
    deck_a = np.array(deck) > 127

    walk = plaza_core | deck_a
    # 화로(난간 기둥 위) 주변 — 난간 안쪽으로 살짝 걸치는 불씨접시
    for b in D.brazier_stations():
        bx, by = b['x'] * S, b['y'] * S
        d2 = (xx - bx) ** 2 + (yy - by) ** 2
        walk &= ~(d2 <= 17.0 * 17.0)

    # 정리: 작은 섬 제거 + 작은 구멍 메움 → 최대 성분만
    lab, n = ndi.label(walk)
    if n > 1:
        sizes = ndi.sum(walk, lab, index=np.arange(1, n + 1))
        for i, sz in enumerate(sizes, start=1):
            if sz < 2000: walk[lab == i] = False
    inv = ~walk
    labh, nh = ndi.label(inv)
    if nh:
        szh = ndi.sum(inv, labh, index=np.arange(1, nh + 1))
        for i, sz in enumerate(szh, start=1):
            if sz < 150: walk[labh == i] = True
    lab2, n2 = ndi.label(walk)
    if n2 > 1:
        sz2 = ndi.sum(walk, lab2, index=np.arange(1, n2 + 1))
        big = int(np.argmax(sz2)) + 1
        stray = n2 - 1
        walk = (lab2 == big)
    else:
        stray = 0

    # 4연결 성분 검사
    lab4, n4 = ndi.label(walk, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))

    # ── 3) shade: 앞(남) 난간 바로 안쪽 바닥 띠 + 광장 남쪽 림 안쪽 띠 ──
    shade = np.zeros((KH, KW), np.float32)
    # 3a) 아크 남쪽 난간 안쪽 띠 (폭 26 master px ≈ 11 mask)
    strip_w = 60.0   # master px
    sh_img = Image.new('L', (KW, KH), 0)
    sd = ImageDraw.Draw(sh_img)
    for which in ('W', 'E'):
        sm = D.arc_samples(which, 420)
        o1, o2 = [], []
        for o in sm:
            h = D.half_width(which, o['s'])
            # 남쪽 난간 안쪽 경계 = center - n*(h-RAIL_S). 그 안쪽으로 strip_w
            hi = h - D.RAIL_S
            o1.append((o['x'] - o['nx'] * hi, o['y'] - o['ny'] * hi))
            o2.append((o['x'] - o['nx'] * max(0.0, hi - strip_w), o['y'] - o['ny'] * max(0.0, hi - strip_w)))
        sd.polygon(sc(o1 + o2[::-1]), fill=150)
    # 3b) 광장 남쪽 림(화면각 48°~132°) 안쪽 띠
    R_in = D.R_PLAZA - (RAIL_THICK_MASK / S) - 58.0   # master
    a0, a1 = 46.0, 134.0
    nseg = 64
    p1, p2 = [], []
    for i in range(nseg + 1):
        a = math.radians(a0 + (a1 - a0) * i / nseg)
        p1.append((ART_PLAZA[0] + (R_in) * S * math.cos(a), ART_PLAZA[1] + (R_in) * S * math.sin(a) * 0.985))
        p2.append((ART_PLAZA[0] + (R_in - 58.0) * S * math.cos(a), ART_PLAZA[1] + (R_in - 58.0) * S * math.sin(a) * 0.985))
    sd.polygon(p1 + p2[::-1], fill=150)
    shade = np.array(sh_img).astype(np.float32)
    sh = ndi.gaussian_filter(shade, sigma=2.2)
    sh = np.clip(sh * 1.35, 0, 255)
    sh[~walk] = 0
    sh[sh <= 8] = 0

    # ── 4) water 전용 마스크: 바다만 255, 구조물(stone) 0 ──
    R, G, B = art[:, :, 0], art[:, :, 1], art[:, :, 2]
    L = 0.299 * R + 0.587 * G + 0.114 * B
    sea = (R < 95) & (L < 112) & (B >= R - 6)
    sea = ndi.binary_closing(sea, structure=np.ones((9, 9)))
    sea = ndi.binary_opening(sea, structure=np.ones((3, 3)))
    land_dil = ndi.binary_dilation(land, structure=np.ones((7, 7)))
    water = sea & ~land_dil
    # 잔여 작은 성분 제거
    labw, nw = ndi.label(water)
    if nw:
        szw = ndi.sum(water, labw, index=np.arange(1, nw + 1))
        for i, sz in enumerate(szw, start=1):
            if sz < 4000: water[labw == i] = False
    wat_img = Image.fromarray((water.astype(np.uint8)) * 255)

    walk_img = Image.fromarray(walk.astype(np.uint8) * 255)
    shade_img = Image.fromarray(sh.astype(np.uint8))

    walk_img.save(f'{MAP}/walkable_mask.png')
    shade_img.save(f'{MAP}/shade_occl_mask.png')
    wat_img.save(f'{MAP}/alive_mask.png')
    # env_alive 모듈용 물 전용 마스크(R=water 255, 나머지 0)
    env = Image.new('RGBA', (KW, KH), (0, 0, 0, 0))
    env_a = np.array(env); env_a[:, :, 0] = (water.astype(np.uint8) * 255)
    Image.fromarray(env_a).save(f'{MAP}/env_alive_water_v5643.png')
    env.resize((2048, 1152), Image.LANCZOS).save(f'{MAP}/env_alive_water_v5643_2048.png')
    walk_img.save(f'{MAP}/walkable_mask_before_v5642.png') if os.path.exists(f'{WORK}/walk_before.png') else None

    stats = dict(
        walk_fraction=float(round(walk.mean(), 5)), walk_px=int(walk.sum()),
        shade_gt8_px=int((sh > 8).sum()), invariant_overlap=int(((~walk) & (sh > 8)).sum()),
        walk4_components=int(n4), stray_removed=int(stray),
        tower_px=int(tw_a.sum()), water_fraction=float(round(water.mean(), 5)),
    )
    json.dump(stats, open(f'{WORK}/bridge_mask_v5643_stats.json', 'w'), ensure_ascii=False, indent=1)
    return walk, sh, water, stats, art


if __name__ == '__main__':
    walk, sh, water, stats, art = build()
    print(json.dumps(stats, ensure_ascii=False))
    # 미리보기: BEFORE(구 마스크는 이미 덮어씀 → 따로 저장 안 함) / AFTER 오버레이
    ov = art.copy()
    ov[walk] = ov[walk] * 0.45 + np.array([0, 255, 90]) * 0.55
    ov[sh > 8] = ov[sh > 8] * 0.45 + np.array([255, 40, 0]) * 0.55
    Image.fromarray(ov.astype(np.uint8)).resize((1408, 792)).save(f'{WORK}/bridge_after_overview.png')
    ovw = art.copy()
    ovw[water] = ovw[water] * 0.55 + np.array([0, 140, 255]) * 0.45
    Image.fromarray(ovw.astype(np.uint8)).resize((1408, 792)).save(f'{WORK}/bridge_water_overview.png')
