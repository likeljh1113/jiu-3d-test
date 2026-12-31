#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.32 — 루멘 던전 1~5층 (6×6 미궁) 게임 자산 생성 (0 크레딧 · 순수 Python 도면).
원본: work/aden-idle-rpg/map_lumen_dungeon_1to5_maze_20270101/lumen_maze_spec.py (읽기 전용)
출력: work/jiu-3d-test-ghpages/assets/maps/lumen_f{1..5}/ (tile 36장 webp · walkable_mask.png · shade_occl_mask.png · minimap.jpg · mask_meta.json)
      work/jiu-3d-test-ghpages/assets/jiu3d_lumen_dungeon_v5632.js
"""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, '..', '..'))
SPEC_DIR = '/workspace/work/aden-idle-rpg/map_lumen_dungeon_1to5_maze_20270101'
sys.path.insert(0, SPEC_DIR)
import lumen_maze_spec as SPEC

K = 4                      # 마스크 배율 (master px → 5376×3024)
KA = 2                     # 아트 드로잉 배율 (2688×1512) → 최종 ×2 업스케일
WM, HM = 1344, 756
W, H = WM * K, HM * K      # 5376 × 3024 (마스크 · 타일)
WA, HA = WM * KA, HM * KA  # 2688 × 1512 (아트 드로잉 캔버스)
TW, TH = 896, 504          # 타일 1장 (6×6)


def col(c, mul=1.0):
    return tuple(int(max(0, min(255, v * mul))) for v in c)


def radial(size, color, alpha):
    yy, xx = np.mgrid[0:size, 0:size]
    cx = cy = (size - 1) / 2.0
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size / 2.0)
    a = np.clip(1 - d, 0, 1) ** 2.0 * alpha
    img = np.zeros((size, size, 4), np.uint8)
    img[..., 0] = color[0]; img[..., 1] = color[1]; img[..., 2] = color[2]
    img[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(img, 'RGBA')


def comp_glow(img, cx, cy, r_master, color, alpha=0.85):
    """cx,cy master px · r_master master px — 아트 캔버스(KA) 기준으로 합성."""
    size = max(8, int(r_master * KA * 2))
    g = radial(size, color, alpha)
    x = int(cx * KA - size / 2); y = int(cy * KA - size / 2)
    sx = max(0, -x); sy = max(0, -y)
    dx = max(0, x); dy = max(0, y)
    ww = min(size - sx, img.width - dx); hh = min(size - sy, img.height - dy)
    if ww <= 0 or hh <= 0:
        return
    img.alpha_composite(g.crop((sx, sy, sx + ww, sy + hh)), (dx, dy))


def render_mask(f):
    """워커블 마스크 5376×3024 (255=walk · 0=차단) 및 정보."""
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    for r in f.rooms:
        rr = r['rect']
        md.rectangle([rr[0] * K, rr[1] * K, rr[2] * K, rr[3] * K], fill=255)
    for c in f.corr:
        rr = c['rect']
        md.rectangle([rr[0] * K, rr[1] * K, rr[2] * K, rr[3] * K], fill=255)
    blocked_shapes = []
    for p in f.props:
        if not p.get('block'):
            continue
        g = p['g']
        if p.get('shape') == 'rect':
            md.rectangle([g[0] * K, g[1] * K, g[2] * K, g[3] * K], fill=0)
            blocked_shapes.append(('rect', g))
        else:
            md.ellipse([(g[0] - g[2]) * K, (g[1] - g[3]) * K, (g[0] + g[2]) * K, (g[1] + g[3]) * K], fill=0)
            blocked_shapes.append(('ell', g))
    return np.array(mask), blocked_shapes


def render_art(f):
    """아트 2688×1512 (RGB PIL) + 글로우."""
    pal = f.palette
    rooms = [(r['rect'], r['color'], r['key']) for r in f.rooms]
    corrs = [c['rect'] for c in f.corr]
    k = KA
    ya = np.arange(HA, dtype=np.float32)[:, None]
    xa = np.arange(WA, dtype=np.float32)[None, :]

    # 1) 벽 패턴 (벽돌)
    wall_c = np.array(col(pal['wall'], 1.0), np.float32)[None, None, :]
    wall_d = np.array(col(pal['wall_d'], 1.0), np.float32)[None, None, :]
    BR_H = 14 * k; BR_W = 34 * k
    row = (ya // BR_H).astype(np.int32)
    xoff = (row % 2) * (BR_W // 2)
    brick_x = (xa.astype(np.int32) + xoff) % BR_W
    brick_y = (ya.astype(np.int32) % BR_H)
    mortar = (brick_y < max(2, k)) | (brick_x < max(2, k))
    bid = (row * 7919 + ((xa.astype(np.int32) + xoff) // BR_W) * 104729) % 97
    jitter = (bid.astype(np.float32) / 97.0 - 0.5) * 0.30
    art = np.broadcast_to(wall_c, (HA, WA, 3)) * (1.0 + jitter[..., None])
    art = np.where(mortar[..., None], wall_d * 0.8, art).astype(np.float32)
    del wall_c, wall_d, brick_x, jitter, bid, mortar, xoff, row

    # 2) 바닥 영역 (방·복도) 마스크 at KA
    fmask = Image.new('L', (WA, HA), 0)
    fd = ImageDraw.Draw(fmask)
    for (r, _c, _k) in rooms:
        fd.rectangle([r[0] * k, r[1] * k, r[2] * k, r[3] * k], fill=255)
    for r in corrs:
        fd.rectangle([r[0] * k, r[1] * k, r[2] * k, r[3] * k], fill=255)
    # blocked props도 아트상 바닥 위 소품 → 마스크는 그대로(바닥) 두고 소품을 그림
    walkA = np.array(fmask) > 127

    # 3) 바닥 색 (방별 색 · 복도 색)
    floor = np.zeros((HA, WA, 3), np.float32)
    room_id = np.full((HA, WA), -1, np.int16)
    for i, (r, c, _k) in enumerate(rooms):
        x0, y0, x1, y1 = [int(v * k) for v in r]
        floor[y0:y1, x0:x1] = np.array(col(c, 0.82), np.float32)
        room_id[y0:y1, x0:x1] = i
    is_corr = walkA & (room_id < 0)
    floor[is_corr] = np.array(col(pal['corridor'], 0.78), np.float32)

    # 4) 석재 타일 무늬 (28 master px)
    TS = 28 * k
    yi = ya.astype(np.int32); xi = xa.astype(np.int32)
    ty = yi // TS; tx = xi // TS
    tile_h = ((ty * 73856093) ^ (tx * 19349663)) % 101
    tj = (tile_h.astype(np.float32) / 101.0 - 0.5) * 0.24
    grout = ((yi % TS) < max(2, k)) | ((xi % TS) < max(2, k))
    floor *= (1.0 + tj[..., None])
    floor[grout] *= 0.72
    art[walkA] = floor[walkA]
    in_room = (room_id >= 0)
    del floor, room_id, tj, tile_h, ty, tx

    # 5) 경계 하이라이트 (벽 ↔ 바닥)
    dist_in = ndimage.distance_transform_edt(walkA).astype(np.float32)   # 바닥 안쪽 깊이
    dist_out = ndimage.distance_transform_edt(~walkA).astype(np.float32)  # 벽쪽 거리
    far = np.clip((dist_out - 5 * k) / (15 * k), 0, 1)
    art *= (1.0 - far[..., None] * 0.88)
    art[(dist_out > 0) & (dist_out <= 1.4 * k)] = np.array(col(pal['wall_edge'], 0.66), np.float32)
    art[(dist_out > 1.4 * k) & (dist_out <= 4.5 * k)] = np.array(col(pal['wall_hi'], 0.55), np.float32)
    # 바닥 경계 안쪽 라인 (방 림)
    rim = (dist_in > 0) & (dist_in <= 1.6 * k)
    art[rim] = art[rim] * 0.55 + np.array(col(pal['corridor_hi'], 1.05), np.float32) * 0.45
    rm_in = rim & in_room
    art[rm_in] = art[rm_in] * 0.5 + np.array(col(pal['corridor_hi'], 1.25), np.float32) * 0.5
    del far, dist_in, dist_out, rim, walkA, fmask, in_room, rm_in

    img = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    del art
    d = ImageDraw.Draw(img, 'RGBA')

    def ell_shape(cx, cy, rx, ry, fill, outline=None, ow=None):
        d.ellipse([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], fill=fill, outline=outline, width=ow or max(1, k // 2))

    glows = []
    for p in f.props:
        kk = p['kind']; g = p['g']; shp = p.get('shape', 'ell')
        if shp == 'rect':
            x0, y0, x1, y1 = [v * k for v in g]
            cx = (g[0] + g[2]) / 2; cy = (g[1] + g[3]) / 2
            rx = (g[2] - g[0]) / 2; ry = (g[3] - g[1]) / 2
        else:
            cx, cy, rx, ry = g
            x0, y0, x1, y1 = (cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k

        if kk in ('estairs', 'pstairs'):
            d.rectangle([x0, y0, x1, y1], fill=col(pal.get('stair', (120, 110, 130)), 0.82) + (255,), outline=col(pal.get('stair_edge', (220, 210, 240)), 0.9) + (255,), width=k)
            steps = int(p.get('steps', 6))
            if p.get('axis') == 'x':
                for i in range(1, steps):
                    xx_ = x0 + (x1 - x0) * i / steps
                    d.line([(xx_, y0 + 2), (xx_, y1 - 2)], fill=col(pal.get('stair_step', (70, 60, 90)), 0.92) + (255,), width=max(2, k))
            else:
                for i in range(1, steps):
                    yy_ = y0 + (y1 - y0) * i / steps
                    d.line([(x0 + 2, yy_), (x1 - 2, yy_)], fill=col(pal.get('stair_step', (70, 60, 90)), 0.92) + (255,), width=max(2, k))
            d.rectangle([x0, y0, x1, y1], outline=col(pal.get('stair_edge', (220, 210, 240)), 1.0) + (255,), width=max(2, k))
        elif kk == 'entry_mark':
            d.ellipse([x0, y0, x1, y1], outline=(150, 245, 235, 255), width=max(2, k))
            glows.append((cx, cy, 26, (110, 240, 230), 0.55))
        elif kk == 'portal':
            pc = pal.get('portal', (220, 190, 255)); pcore = pal.get('portal_core', (250, 240, 255))
            d.rounded_rectangle([x0 - 14 * k, y0 - 26 * k, x1 + 14 * k, y1 + 4 * k], radius=7 * k, fill=(10, 10, 18, 235))
            d.ellipse([x0, y0 - 16 * k, x1, y1 + 6 * k], fill=col(pc, 0.85) + (240,), outline=col(pcore, 1.0) + (255,), width=max(2, k))
            d.ellipse([x0 + (x1 - x0) * 0.2, y0 - 16 * k + (y1 - y0) * 0.2, x1 - (x1 - x0) * 0.2, y1 + 6 * k - (y1 - y0) * 0.2], fill=col(pcore, 1.0) + (235,))
            glows.append((cx, cy - 8, 100, pc, 0.80))
            glows.append((cx, cy - 8, 42, pcore, 0.75))
        elif kk in ('pillar', 'wpillar', 'opillar'):
            pc = pal.get('pillar', (70, 66, 84)); pe = pal.get('pillar_e', (190, 180, 140)); pi = pal.get('pillar_i', (116, 108, 124))
            ell_shape(cx, cy, rx * 1.2, ry * 1.2, fill=(8, 8, 12, 120))
            # 기둥 몸통(세로 원통) + 밑동 타원
            d.rectangle([(cx - rx * 0.72) * k, (cy - ry * 2.1) * k, (cx + rx * 0.72) * k, cy * k], fill=col(pc, 0.95) + (255,), outline=col(pe, 0.6) + (220,), width=max(1, k // 2))
            d.line([((cx - rx * 0.3) * k, (cy - ry * 1.9) * k), ((cx - rx * 0.3) * k, (cy - ry * 0.3) * k)], fill=col(pi, 1.3) + (200,), width=max(2, k))
            ell_shape(cx, cy - ry * 2.1, rx * 0.72, ry * 0.5, fill=col(pi, 1.15) + (255,), outline=col(pe, 0.85) + (255,), ow=max(1, k // 2))
            ell_shape(cx, cy, rx, ry, fill=col(pi, 0.88) + (255,), outline=col(pe, 0.85) + (255,), ow=max(2, k))
            ell_shape(cx, cy - ry * 0.25, rx * 0.55, ry * 0.55, fill=col(pc, 1.1) + (255,), outline=col(pe, 0.7) + (255,), ow=max(1, k // 2))
        elif kk == 'brazier':
            bc = pal.get('brazier', (255, 160, 50)); bcore = pal.get('brazier_core', (255, 234, 164))
            ell_shape(cx, cy, rx * 1.2, ry * 1.2, fill=(10, 8, 8, 170))
            d.rectangle([(cx - rx * 0.3) * k, (cy - ry * 1.6) * k, (cx + rx * 0.3) * k, cy * k], fill=(30, 24, 22, 255))
            ell_shape(cx, cy, rx * 0.85, ry * 0.85, fill=col(bc, 0.9) + (255,), outline=col(bcore, 0.9) + (255,), ow=max(1, k // 2))
            ell_shape(cx, cy - ry * 0.3, rx * 0.45, ry * 0.45, fill=col(bcore, 1.0) + (255,))
            glows.append((cx, cy - 4, 54, bc, 0.72))
            glows.append((cx, cy - 4, 20, bcore, 0.8))
        elif kk == 'goldpile':
            gc = pal.get('goldpile', (228, 180, 62)); ge = pal.get('goldpile_e', (152, 112, 34))
            for i in range(5):
                ox = (i - 2) * rx * 0.34
                ell_shape(cx + ox, cy + (i % 2) * ry * 0.28, rx * 0.42, ry * 0.42, fill=col(gc, 0.95 + 0.06 * (i % 3)) + (255,), outline=col(ge, 0.9) + (255,), ow=max(1, k // 2))
            glows.append((cx, cy, 22, gc, 0.30))
        elif kk == 'chest':
            cc = pal.get('chest', (200, 150, 56)); ce = pal.get('chest_e', (78, 48, 12))
            d.rectangle([x0, y0 + ry * 0.28 * k, x1, y1], fill=col(cc, 0.92) + (255,), outline=col(ce, 1.0) + (255,), width=max(2, k))
            d.rectangle([x0, y0, x1, y0 + ry * 0.75 * k], fill=col(cc, 1.12) + (255,), outline=col(ce, 1.0) + (255,), width=max(2, k))
            d.rectangle([cx * k - 3 * k, (cy + ry * 0.12) * k, cx * k + 3 * k, (cy + ry * 0.45) * k], fill=col(ce, 1.2) + (255,))
            glows.append((cx, cy, 26, cc, 0.26))
        elif kk in ('crystal', 'bigcrystal'):
            cc = pal.get('crystal', (240, 192, 66)); cs = pal.get('crystal_s', (255, 234, 154)); cd = pal.get('crystal_d', (116, 76, 18))
            n = 1 if kk == 'crystal' else 3
            for i in range(n):
                ox = 0 if n == 1 else (i - 1) * rx * 0.55
                ox_r = rx * (1.0 if (n == 1 or i == 1) else 0.65)
                oy = 0 if (n == 1 or i == 1) else ry * 0.3
                poly = [(cx + ox, cy - ry - oy), (cx + ox + ox_r, cy - oy * 0.2), (cx + ox + ox_r * 0.62, cy + ry * 0.8), (cx + ox - ox_r * 0.62, cy + ry * 0.8), (cx + ox - ox_r, cy - oy * 0.2)]
                poly = [(px * k, py * k) for px, py in poly]
                d.polygon(poly, fill=col(cc, 0.95) + (250,), outline=col(cd, 1.0) + (255,))
                d.line([poly[0], poly[2]], fill=col(cs, 1.0) + (220,), width=max(2, k))
            glows.append((cx, cy - 4, 46 if kk == 'bigcrystal' else 26, cc, 0.62 if kk == 'bigcrystal' else 0.42))
        elif kk in ('fountain', 'fountain_core'):
            fc = pal.get('fountain', pal.get('crystal', (230, 190, 80))); fcore = pal.get('fountain_core', (255, 238, 170)); fe = pal.get('fountain_e', (128, 88, 24))
            ell_shape(cx, cy, rx, ry, fill=col(fc, 0.55) + (255,), outline=col(fe, 1.0) + (255,), ow=max(2, k))
            ell_shape(cx, cy, rx * 0.78, ry * 0.78, fill=col(fc, 0.85) + (255,), outline=col(fe, 0.9) + (255,), ow=max(1, k // 2))
            if kk == 'fountain':
                glows.append((cx, cy, 88, fc, 0.6))
                glows.append((cx, cy, 36, fcore, 0.7))
            else:
                ell_shape(cx, cy, rx, ry, fill=col(fcore, 1.0) + (255,))
                glows.append((cx, cy, 34, fcore, 0.8))
        elif kk == 'lava':
            lc = pal.get('lava', (236, 72, 22)); lcore = pal.get('lava_core', (255, 196, 64)); le = pal.get('lava_e', (255, 110, 32))
            d.rectangle([x0, y0, x1, y1], fill=col(lc, 0.92) + (255,), outline=col(le, 1.0) + (255,), width=max(2, k))
            along_x = (x1 - x0) >= (y1 - y0)
            for i in range(1, 6):
                if along_x:
                    xx_ = x0 + (x1 - x0) * i / 6.0
                    d.line([(xx_, y0 + 3), (xx_ + 4, y1 - 3)], fill=col(lcore, 0.95) + (190,), width=max(2, k))
                else:
                    yy_ = y0 + (y1 - y0) * i / 6.0
                    d.line([(x0 + 3, yy_), (x1 - 3, yy_ + 4)], fill=col(lcore, 0.95) + (190,), width=max(2, k))
            glows.append((cx, cy, min(rx, ry) * 1.1 + 10, lc, 0.55))
            glows.append((cx, cy, min(rx, ry) * 0.5 + 4, lcore, 0.45))
        elif kk == 'bridge':
            bc = pal.get('bridge', (238, 190, 84)); be = pal.get('bridge_e', (130, 84, 20)); bh = pal.get('bridge_hi', (255, 230, 150))
            d.rectangle([x0, y0, x1, y1], fill=col(bc, 0.88) + (255,), outline=col(be, 1.0) + (255,), width=max(2, k))
            along_x = (x1 - x0) >= (y1 - y0)
            npl = max(3, int(((rx if along_x else ry) * 2) / 9))
            for i in range(1, npl):
                if along_x:
                    xx_ = x0 + (x1 - x0) * i / npl
                    d.line([(xx_, y0 + 2), (xx_, y1 - 2)], fill=col(be, 0.9) + (255,), width=max(1, k // 2 + 1))
                else:
                    yy_ = y0 + (y1 - y0) * i / npl
                    d.line([(x0 + 2, yy_), (x1 - 2, yy_)], fill=col(be, 0.9) + (255,), width=max(1, k // 2 + 1))
            d.rectangle([x0, y0, x1, y1], outline=col(bh, 0.95) + (255,), width=max(2, k))
        elif kk == 'bars':
            bc = pal.get('bars', (240, 200, 80)); be = pal.get('bars_e', (120, 84, 20)); bh = pal.get('bars_hi', (255, 232, 150))
            d.rectangle([x0, y0, x1, y1], fill=col(be, 0.55) + (235,), outline=col(be, 1.0) + (255,), width=max(2, k))
            nb = max(3, int(rx * 2 / 10))
            for i in range(nb):
                xx_ = x0 + (x1 - x0) * (i + 0.5) / nb
                d.line([(xx_, y0 + 2), (xx_, y1 - 2)], fill=col(bc, 0.95) + (255,), width=max(2, k))
            for frac in (0.18, 0.82):
                yy_ = y0 + (y1 - y0) * frac
                d.line([(x0 + 2, yy_), (x1 - 2, yy_)], fill=col(bh, 0.9) + (255,), width=max(2, k))
        elif kk in ('throne', 'altar', 'altar_core', 'furnace', 'furnace_core'):
            c1 = pal.get('throne', pal.get('altar', (44, 38, 66))); c2 = pal.get('throne_e', pal.get('altar_e', (238, 196, 96))); c3 = pal.get('throne_core', pal.get('altar_core', (255, 220, 130)))
            if kk == 'furnace':
                c1 = pal.get('furnace', (70, 40, 36)); c2 = pal.get('furnace_e', (255, 150, 40)); c3 = pal.get('furnace_core', (255, 208, 90))
            if kk == 'furnace_core':
                c1 = pal.get('lava', (236, 72, 22)); c2 = pal.get('furnace_e', (255, 150, 40)); c3 = pal.get('furnace_core', (255, 208, 90))
            ell_shape(cx, cy + ry * 0.18, rx * 1.25, ry * 1.25, fill=(6, 6, 10, 150))
            d.rounded_rectangle([x0, y0, x1, y1], radius=5 * k, fill=col(c1, 1.05) + (255,), outline=col(c2, 1.0) + (255,), width=max(2, k))
            if shp == 'ell':
                ell_shape(cx, cy - ry * 0.2, rx * 0.62, ry * 0.62, fill=col(c1, 1.25) + (255,), outline=col(c2, 0.9) + (255,), ow=max(1, k // 2))
                ell_shape(cx, cy - ry * 0.3, rx * 0.30, ry * 0.30, fill=col(c3, 1.0) + (255,))
            else:
                d.rectangle([x0 + (x1 - x0) * 0.22, y0 + (y1 - y0) * 0.22, x0 + (x1 - x0) * 0.78, y0 + (y1 - y0) * 0.78], fill=col(c3, 0.9) + (255,), outline=col(c2, 0.9) + (255,), width=max(1, k // 2))
            glows.append((cx, cy, max(rx, ry) * 1.2 + 18, c3, 0.55))
        elif kk == 'minecart':
            c1 = pal.get('minecart', (122, 94, 62)); c2 = pal.get('cart_e', (40, 30, 20)); c3 = pal.get('cart_gold', (238, 190, 70))
            d.polygon([(x0, y0), (x1, y0), (x1 - rx * 0.22 * k, y1), (x0 + rx * 0.22 * k, y1)], fill=col(c1, 1.0) + (255,), outline=col(c2, 1.0) + (255,))
            d.ellipse([x0, y0 - ry * 0.35 * k, x1, y0 + ry * 0.5 * k], fill=col(c3, 0.9) + (255,), outline=col(c2, 0.9) + (255,), width=max(1, k // 2))
            ell_shape(cx - rx * 0.5, cy + ry * 0.85, rx * 0.24, ry * 0.24, fill=col(c2, 1.3) + (255,))
            ell_shape(cx + rx * 0.5, cy + ry * 0.85, rx * 0.24, ry * 0.24, fill=col(c2, 1.3) + (255,))
            glows.append((cx, cy - ry * 0.2, 24, c3, 0.3))
        elif kk == 'rails':
            cc = pal.get('rail', (70, 58, 46)); ch = pal.get('rail_hi', (206, 176, 116)); cs = pal.get('sleeper', (96, 70, 42))
            d.rectangle([x0, y0, x1, y1], fill=col(cc, 0.8) + (235,))
            along_x = (x1 - x0) >= (y1 - y0)
            if along_x:
                for i in range(0, int((x1 - x0) / (14 * k)) + 1):
                    xx_ = x0 + i * 14 * k
                    d.line([(xx_, y0 + 2), (xx_, y1 - 2)], fill=col(cs, 1.0) + (255,), width=max(2, k))
                mid = (y0 + y1) / 2
                for off in (-ry * 0.5 * k, ry * 0.5 * k):
                    d.line([(x0 + 2, mid + off), (x1 - 2, mid + off)], fill=col(ch, 0.9) + (255,), width=max(2, k))
            else:
                for i in range(0, int((y1 - y0) / (14 * k)) + 1):
                    yy_ = y0 + i * 14 * k
                    d.line([(x0 + 2, yy_), (x1 - 2, yy_)], fill=col(cs, 1.0) + (255,), width=max(2, k))
                mid = (x0 + x1) / 2
                for off in (-rx * 0.5 * k, rx * 0.5 * k):
                    d.line([(mid + off, y0 + 2), (mid + off, y1 - 2)], fill=col(ch, 0.9) + (255,), width=max(2, k))
        else:
            d.rectangle([x0, y0, x1, y1], fill=col(pal.get('corridor_hi', (100, 100, 120)), 0.8) + (220,))

    for (gx, gy, gr, gc, ga) in glows:
        comp_glow(img, gx, gy, gr, gc, ga)

    out = img.convert('RGB').resize((W, H), Image.LANCZOS)
    return out


def post(img):
    """약한 색보정 + 외곽 비네팅 (저해상도에서 먼저 → 메모리 절약)."""
    small = img.resize((WA, HA), Image.BILINEAR)
    arr = np.asarray(small).astype(np.float32)
    yy = np.linspace(-1, 1, HA)[:, None]; xx = np.linspace(-1, 1, WA)[None, :]
    v = np.clip(xx * xx * 0.55 + yy * yy * 0.55, 0, 1.6)
    arr *= (1.0 - v[..., None] * 0.28)
    arr[..., 0] *= 1.02
    small = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')
    return img  # 비네팅은 아래에서 별도 합성하지 않고 small로 대체


def build_shade(mask_arr, blocked_shapes):
    walk = mask_arr > 127
    dist_floor = ndimage.distance_transform_edt(~walk).astype(np.float32)   # 마스크 px
    shade = np.clip(1.0 - dist_floor / (8 * K), 0, 1) ** 1.6 * 36.0
    shade[~walk] = 0
    # blocked props 그림자
    d0 = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(d0)
    for shp2, g in blocked_shapes:
        if shp2 == 'rect':
            dd.rectangle([g[0] * K, g[1] * K, g[2] * K, g[3] * K], fill=255)
        else:
            dd.ellipse([(g[0] - g[2]) * K, (g[1] - g[3]) * K, (g[0] + g[2]) * K, (g[1] + g[3]) * K], fill=255)
    blk = np.array(d0) > 0
    if blk.any():
        dp = ndimage.distance_transform_edt(~(blk | (~walk))).astype(np.float32)
        shade = np.maximum(shade, np.clip(1.0 - dp / (5 * K), 0, 1) * 56.0)
        shade[~walk] = 0
    return np.clip(shade, 0, 255).astype(np.uint8)


def compose(final_art, mask_arr, shade_arr, outdir):
    # 최종 합성: 비네팅은 5376에서 저비용으로 (uint8 + 행 청크)
    arr = np.asarray(final_art)
    # 약한 비네팅 (행 단위)
    yy = np.linspace(-1, 1, H, dtype=np.float32)
    xx = np.linspace(-1, 1, W, dtype=np.float32)
    v = np.clip(xx[None, :] ** 2 * 0.5 + yy[:, None] ** 2 * 0.5, 0, 1.5)
    inv = (1.0 - v * 0.26).astype(np.float32)
    out = np.empty((H, W, 3), np.uint8)
    for y0 in range(0, H, 252):
        out[y0:y0 + 252] = np.clip(arr[y0:y0 + 252].astype(np.float32) * inv[y0:y0 + 252, :, None], 0, 255).astype(np.uint8)
    art = Image.fromarray(out, 'RGB')
    for r in range(6):
        for c in range(6):
            art.crop((c * TW, r * TH, (c + 1) * TW, (r + 1) * TH)).save(os.path.join(outdir, f'tile_r{r}_c{c}.webp'), 'WEBP', quality=88, method=4)
    art.resize((512, 288), Image.LANCZOS).save(os.path.join(outdir, 'minimap.jpg'), 'JPEG', quality=88)
    Image.fromarray(mask_arr, 'L').save(os.path.join(outdir, 'walkable_mask.png'), optimize=True)
    sh = shade_arr.copy(); sh[mask_arr <= 127] = 0
    Image.fromarray(sh, 'L').save(os.path.join(outdir, 'shade_occl_mask.png'), optimize=True)


def write_outputs():
    floors = SPEC.build_all()
    report_v = json.load(open(os.path.join(SPEC_DIR, 'verify_report.json'), encoding='utf-8'))
    MAPS = {}; keys = []; fog = {}; stats_out = {}

    FLOOR_POOL = {
        'f1': {'dwarf_raider': 420, 'imp_blacksmith': 260},
        'f2': {'lizardman_spearman': 420, 'imp_blacksmith': 240},
        'f3': {'abyssal_troll': 460, 'briar_golem': 220},
        'f4': {'cursed_knight': 260, 'tomb_warden': 220, 'crystal_sprite': 200, 'briar_golem': 140},
        'f5': {'ogre': 240, 'lycan': 220, 'werewolf': 200, 'tomb_warden': 160},
    }
    FLOOR_SHORT = {'f1': '황금 회랑', 'f2': '호박 광산', 'f3': '자수정 금고', 'f4': '진홍 용광로', 'f5': '심연 금고'}
    NEXT = {'f1': 'lumen_f2', 'f2': 'lumen_f3', 'f3': 'lumen_f4', 'f4': 'lumen_f5', 'f5': 'silver_citadel'}
    NEXT_LABEL = {'f1': '2층 계단 포탈', 'f2': '3층 계단 포탈', 'f3': '4층 계단 포탈', 'f4': '5층 계단 포탈', 'f5': '최심부 대문 포탈 (→ ③ 백은의 성채)'}

    for f in floors:
        key = f.key; mkey = 'lumen_' + key
        keys.append(mkey); fog[mkey] = 1050
        outdir = os.path.join(GAME, 'assets', 'maps', mkey); os.makedirs(outdir, exist_ok=True)

        mask_arr, blocked_shapes = render_mask(f)
        art = render_art(f)
        shade_arr = build_shade(mask_arr, blocked_shapes)
        compose(art, mask_arr, shade_arr, outdir)
        del art
        meta = {"map": mkey, "mask_px": [W, H], "grid": {"cols": 6, "rows": 6}, "world_px": [14784, 8316],
                "invariant": "walk=0 & shade>8 == 0 px", "source": "map_lumen_dungeon_1to5_maze_20270101/lumen_maze_spec.py · v5.6.32 게임용 절차 도면(0 크레딧)"}
        json.dump(meta, open(os.path.join(outdir, 'mask_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)

        vr = report_v[key]; camps = vr['camps']; walk = mask_arr > 127
        camp_list = []
        for i, c in enumerate(camps):
            camp_list.append({'u': round(c['x'] / WM, 5), 'v': round(c['y'] / HM, 5), 'size': 3 if i % 11 == 0 else 2})
        e = f.entry
        room_entry = next((r for r in f.rooms if r['key'] == 'entry'), f.rooms[0])
        rx0, ry0, rx1, ry1 = room_entry['rect']; rcx, rcy = (rx0 + rx1) / 2, (ry0 + ry1) / 2
        spx = e['pt'][0] + (rcx - e['pt'][0]) * 0.30; spy = e['pt'][1] + (rcy - e['pt'][1]) * 0.30
        sx, sy = int(spx * K), int(spy * K)
        if not walk[min(H - 1, sy), min(W - 1, sx)]:
            idx = ndimage.distance_transform_edt(~walk, return_distances=False, return_indices=True)
            sy, sx = idx[0][sy, sx], idx[1][sy, sx]; spx, spy = sx / K, sy / K
        spawn = [round(spx / WM, 5), round(spy / HM, 5)]
        ptx, pty = f.portal_pt; portal_uv = [round(ptx / WM, 5), round(pty / HM, 5)]
        lv_txt = vr['mobs']
        try:
            a, b = lv_txt.replace('Lv.', '').split('~'); lvMin, lvMax = int(a.strip()), int(b.strip())
        except Exception:
            lvMin, lvMax = 28, 36
        lv_req = int(str(vr['level']).replace('Lv.', '').replace('+', '') or 30)
        zone = {'id': mkey, 'code': key.upper(), 'name': f.title, 'short': FLOOR_SHORT[key],
                'lvMin': lvMin, 'lvMax': lvMax, 'lvReq': lv_req,
                'anchors': [spawn, portal_uv] + [[c['u'], c['v']] for c in camp_list[:10]],
                'spawn': spawn, 'pool': FLOOR_POOL[key], 'camps': camp_list}
        tgt = NEXT[key]
        if key == 'f5':
            arr = {'map': 'silver_citadel', 'u': 0.32438, 'v': 0.45455}
        else:
            nf = next(x for x in floors if ('lumen_' + x.key) == tgt)
            ne = nf.entry; nr = next(r for r in nf.rooms if r['key'] == 'entry'); nx0, ny0, nx1, ny1 = nr['rect']
            ncx, ncy = (nx0 + nx1) / 2, (ny0 + ny1) / 2
            nspx = ne['pt'][0] + (ncx - ne['pt'][0]) * 0.30; nspy = ne['pt'][1] + (ncy - ne['pt'][1]) * 0.30
            arr = {'map': tgt, 'u': round(nspx / WM, 5), 'v': round(nspy / HM, 5)}
        portals = [{'id': 'to_' + tgt, 'kind': 'boundary', 'target': tgt, 'u': portal_uv[0], 'v': portal_uv[1], 'r': 520,
                    'label': f'{f.num}층 · {NEXT_LABEL[key]}', 'arrive': arr}]
        MAPS[mkey] = {'key': mkey, 'jsonKey': mkey, 'idx': f'{f.num}층', 'name': f'루멘 던전 {f.num}층 · {f.title}', 'short': FLOOR_SHORT[key],
                      'W': 14784, 'H': 8316, 'SPAN': 36.0, 'cols': 6, 'rows': 6,
                      'asset': f'assets/maps/{mkey}/', 'mmSrc': f'assets/maps/{mkey}/minimap.jpg',
                      'maskW': W, 'maskH': H, 'navDS': 12, 'navClear': 10, 'fog': 1050,
                      'spawn': spawn, 'zones': [zone], 'bosses': [], 'safeZones': [], 'portals': portals,
                      'dungeon': True, 'floorNum': f.num, 'floorTitle': f.title, 'lvReq': lv_req, 'lvBand': lv_txt, 'theme': vr.get('theme')}
        lab, ncomp = ndimage.label(walk)
        sizes = ndimage.sum(walk, lab, range(1, ncomp + 1))
        stats_out[mkey] = {'walk_pct': round(float(walk.mean()) * 100, 1), 'components': int(ncomp),
                           'largest_share': round(float(max(sizes) / sum(sizes)) * 100, 2),
                           'camps': len(camp_list), 'slots': sum(c['size'] for c in camp_list), 'spawn': spawn,
                           'spawn_walk': bool(walk[min(H - 1, int(spawn[1] * H)), min(W - 1, int(spawn[0] * W))]),
                           'portal': portal_uv, 'lvMin': lvMin, 'lvMax': lvMax, 'lvReq': lv_req}
        print(mkey, stats_out[mkey], flush=True)

    js = ('/* 《JIU ONLINE》 3D v5.6.32 — 루멘 던전 1~5층 (6×6 미궁) 통합 데이터 (0 크레딧 · lumen_maze_spec.py 도면에서 자동 생성)\n'
          '   keys: lumen_f1..lumen_f5 · 각 층 1존 · 캠프 34 · 입구→포탈 동선 그대로 */\n'
          'window.JIU_LUMEN = ' + json.dumps({'version': 'v5632', 'keys': keys, 'fog': fog, 'maps': MAPS}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    open(os.path.join(GAME, 'assets', 'jiu3d_lumen_dungeon_v5632.js'), 'w', encoding='utf-8').write(js)
    json.dump(stats_out, open(os.path.join(HERE, 'lumen_gen_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('js bytes', len(js.encode('utf-8')))


if __name__ == '__main__':
    write_outputs()
