#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.31 P0 (#75836·#75841·#75850·#75861·#75877·#75880) — ① 태초의 섬
「고블린 동굴 입구 → 보스룸(boss_island) 포탈」 walk 마스크 교정 + 통로 3.0wu 개방 + 스무딩.

입력 : assets/maps/island_v2/walkable_mask.png (4224×2376, L, 0/255) — 원본 백업 shots_v5_6_31/backup/walkable_mask_before_v5631.png
작업 :
  1) 「고블린 동굴 입구」 캠프 ~ 보스 포탈 구간(uv u 0.057~0.343 · v 0.244~0.686)의
     «빈 땅 위 투명 walk=0 덩어리» — 거대 장애물 클러스터(절벽·계곡·성벽·바위)가 아닌 소형 성분(≤5000px) 전부 제거 → walk=1
  2) 삐죽한 모서리·좁은 병목 스무딩 — closing(타원 rx6·ry2) + 미세 opening
  3) 캠프 → 포탈 «폭 3.0wu 이상» 클린 통로 캡슐(반폭 rx=84px=1.5wu · ry=20px) 보장
     (경로 = 클리어런스 A* — 큰 장애물은 회피, 병목 구간만 최소 확장)
출력 : assets/maps/island_v2/walkable_mask.png 덮어쓰기 + shots_v5_6_31/raw/overlay_after*.png
"""
import os, json, heapq
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
MASK = os.path.join(ROOT, 'assets/maps/island_v2/walkable_mask.png')
BACKUP = os.path.join(HERE, 'backup/walkable_mask_before_v5631.png')
RAW = os.path.join(HERE, 'raw')

W, H = 4224, 2376
U2X = lambda u: u * W
V2Y = lambda v: v * H
PX_PER_WU_X, PX_PER_WU_Z = 56.2, 13.8

PORTAL_UV = (0.18182, 0.29188)
CAMP_UV = (0.18572, 0.55577)
CAMP2_UV = (0.23165, 0.63573)
REG = (240, 580, 1450, 1630)       # x0,y0,x1,y1
RX, RY = 10, 3                     # 클리어런스 마진 (0.13wu → 7.3 / 1.8px + 여유)
NAV_DS = 4                         # nav 셀 = mask px 4
CARVE_RX, CARVE_RY = 84, 20        # 1.5wu 반폭 → 폭 3.0wu (x) / 2.9wu (z)


def ellipse(rx, ry):
    yy, xx = np.ogrid[-ry:ry + 1, -rx:rx + 1]
    return (xx.astype(np.float32) / rx) ** 2 + (yy.astype(np.float32) / ry) ** 2 <= 1.0


def clearance_ok(small, rx_c, ry_c):
    ok = small.copy()
    for dx in range(-rx_c, rx_c + 1):
        ok &= np.roll(small, dx, axis=1)
    for dy in range(-ry_c, ry_c + 1):
        ok &= np.roll(small, dy, axis=0)
    return ok


def astar(ok, st, gl, weight=None):
    hh, ww = ok.shape
    ys, xs = np.where(ok)
    def snap(c):
        k = np.argmin((ys - c[0]) ** 2 + (xs - c[1]) ** 2)
        return (int(ys[k]), int(xs[k]))
    st = st if ok[st] else snap(st)
    gl = gl if ok[gl] else snap(gl)
    dist = {st: 0.0}; prev = {}; pq = [(0.0, 0.0, st)]
    while pq:
        f, g, cur = heapq.heappop(pq)
        if cur == gl:
            path = [cur]
            while cur in prev:
                cur = prev[cur]; path.append(cur)
            return path[::-1]
        if g > dist.get(cur, 1e18) + 1e-9: continue
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0: continue
                ny, nx = cur[0] + dy, cur[1] + dx
                if ny < 0 or ny >= hh or nx < 0 or nx >= ww or not ok[ny, nx]: continue
                wgt = 1.0 if weight is None else weight[ny, nx]
                ng = g + (1.4142 if dx and dy else 1.0) * wgt
                if ng < dist.get((ny, nx), 1e18):
                    dist[(ny, nx)] = ng; prev[(ny, nx)] = cur
                    heapq.heappush(pq, (ng + abs(ny - gl[0]) + abs(nx - gl[1]), ng, (ny, nx)))
    return None


def blocked_grid(arr, cx, cy, half_x_wu=5.0, half_z_wu=5.0, step_wu=0.25):
    """world 오프셋 그리드(±wu)의 blocked 여부 — islandMaskBlocked(점 + 4방향 + 대각) 근사."""
    def val(px, py):
        px = int(round(px)); py = int(round(py))
        if px < 0 or px >= W or py < 0 or py >= H: return 0
        return 1 if arr[py, px] else 0
    def blocked(wx, wz):
        px, py = cx + wx * PX_PER_WU_X, cy + wz * PX_PER_WU_Z
        if val(px, py) == 0: return True
        for dx, dz in [(0.13, 0), (-0.13, 0), (0, 0.13), (0, -0.13), (0.09, 0.09), (-0.09, -0.09)]:
            if val(px + dx * PX_PER_WU_X, py + dz * PX_PER_WU_Z) == 0: return True
        return False
    out = []
    n = int(round(half_z_wu / step_wu))
    for iz in range(-n, n + 1):
        dz = -iz * step_wu
        out.append(''.join('#' if blocked(ix * step_wu, dz) else ' ' for ix in range(-n, n + 1)))
    return out


def connectivity(arr, p_from, p_to):
    """mask px 클리어런스(rx,ry) 기준 4-연결 도달 가능? BFS (소형 nav DS=4)."""
    small = arr[::NAV_DS, ::NAV_DS]
    ok = clearance_ok(small, max(1, RX // NAV_DS), max(1, RY // NAV_DS))
    s = (int(p_from[1] / NAV_DS), int(p_from[0] / NAV_DS)); t = (int(p_to[1] / NAV_DS), int(p_to[0] / NAV_DS))
    hh, ww = ok.shape
    ys, xs = np.where(ok)
    if not ok[s]:
        k = np.argmin((ys - s[0]) ** 2 + (xs - s[1]) ** 2); s = (int(ys[k]), int(xs[k]))
    if not ok[t]:
        k = np.argmin((ys - t[0]) ** 2 + (xs - t[1]) ** 2); t = (int(ys[k]), int(xs[k]))
    from collections import deque
    seen = np.zeros_like(ok); seen[s] = True; dq = deque([s])
    while dq:
        y, x = dq.popleft()
        if (y, x) == t: return True, s, t
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < hh and 0 <= nx < ww and ok[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True; dq.append((ny, nx))
    return False, s, t


def main():
    os.makedirs(RAW, exist_ok=True)
    if not os.path.exists(BACKUP):
        Image.open(MASK).save(BACKUP)
    orig = np.array(Image.open(BACKUP).convert('L'))
    A = orig > 127
    x0, y0, x1, y1 = REG
    P = (int(U2X(PORTAL_UV[0])), int(V2Y(PORTAL_UV[1])))
    C = (int(U2X(CAMP_UV[0])), int(V2Y(CAMP_UV[1])))
    C2 = (int(U2X(CAMP2_UV[0])), int(V2Y(CAMP2_UV[1])))
    print('portal px', P, 'camp px', C, 'camp2 px', C2)
    conn0 = connectivity(A, C, P)
    print('BEFORE connectivity camp→portal (clearance):', conn0[0], 'snap', conn0[1], conn0[2])
    json.dump({'portal_px': P, 'camp_px': C, 'camp2_px': C2, 'conn_before': conn0[0]}, open(f'{HERE}/_work/mask_before.json', 'w'))

    # ── 1) 빈 땅 위 투명 walk=0 소형 성분 제거 (region 내 · 거대 장애물 클러스터 제외) ──
    zero0 = ~A
    lab, n = ndimage.label(zero0, structure=np.ones((3, 3)))
    sizes = ndimage.sum(zero0, lab, index=np.arange(1, n + 1))
    sub = lab[y0:y1, x0:x1]
    ids = np.unique(sub[sub > 0])
    cleared = [int(i) for i in ids if sizes[i - 1] < 5000]
    kept = [(int(i), int(sizes[i - 1])) for i in ids if sizes[i - 1] >= 5000]
    clear_px = np.isin(lab, cleared)
    A2 = A | clear_px
    print('1) cleared speckle components:', len(cleared), 'px:', int(clear_px.sum()), 'kept big:', kept)

    # ── 2) 스무딩 closing(rx6·ry2) + 미세 opening (region 내) ──
    reg = A2[y0:y1, x0:x1]
    closed = ndimage.binary_closing(reg, structure=ellipse(6, 2), border_value=1)
    reg2 = ndimage.binary_opening(reg | closed, structure=ellipse(2, 1))
    A2[y0:y1, x0:x1] = reg2
    print('2) smoothing closed+opened px changed:', int((reg2 != reg).sum()))

    # ── 3) 클리어런스 A* → 3.0wu 통로 캡슐 ──
    small = A2[::NAV_DS, ::NAV_DS]
    ok_small = clearance_ok(small, max(1, RX // NAV_DS), max(1, RY // NAV_DS))   # rx2·ry1 셀 = 8px / 4px
    st = (int(C[1] / NAV_DS), int(C[0] / NAV_DS)); gl = (int(P[1] / NAV_DS), int(P[0] / NAV_DS))
    big_small = ((~A) & ~clear_px)[::NAV_DS, ::NAV_DS]
    weight = np.where(big_small, 4000.0, 1.0).astype(np.float32)
    path = astar(ok_small, st, gl, weight)
    print('3) A* path cells:', (len(path) if path else None))
    carve = np.zeros((H, W), bool)
    if path:
        pm = np.zeros((H, W), bool)
        for (cy, cx) in path:
            pm[cy * NAV_DS, cx * NAV_DS] = True
        # 경로가 촘촘하도록 수평/수직 보간
        for i in range(1, len(path)):
            (y_a, x_a), (y_b, x_b) = path[i - 1], path[i]
            if abs(y_a - y_b) + abs(x_a - x_b) > 1:
                pass
        # 경로 주변 캡슐 = 타원 dilation (rx 84, ry 20)
        carve = ndimage.binary_dilation(pm, structure=ellipse(CARVE_RX, CARVE_RY))
    # 포탈 앞 클린 원형(반경 1.25wu) 보장 — 포탈 링 자체에 걸리는 잔블록 제거
    pm_p = np.zeros((H, W), bool); pm_p[P[1], P[0]] = True
    circle = ndimage.binary_dilation(pm_p, structure=ellipse(70, 17))
    A3 = A2 | carve | circle
    carved_px = int((A3 & ~A2).sum())
    print('3) carved px:', carved_px, ' (of which inside old big obstacle?)', int((carve & ~A2).sum()))
    # 스무딩: 캡슐 경계가 지나치게 딱딱하지 않게 region 내 opening 1회
    A3[y0:y1, x0:x1] = ndimage.binary_opening(A3[y0:y1, x0:x1], structure=ellipse(2, 1))
    # 픽셀 손실 없이 재확인: 포탈/캠프 주변 연결
    conn1 = connectivity(A3, C, P)
    conn2 = connectivity(A3, C2, P)
    print('AFTER connectivity camp→portal:', conn1[0], 'snap', conn1[1], conn1[2], '| camp2→portal:', conn2[0])

    out = (A3.astype(np.uint8) * 255)
    Image.fromarray(out, 'L').save(MASK)
    print('SAVED', MASK)

    # ── 검증 지표 저장 ──
    before_g = blocked_grid(A, P[0], P[1], 4.0, 4.0, 0.25)
    after_g = blocked_grid(A3, P[0], P[1], 4.0, 4.0, 0.25)
    open(f'{RAW}/grid_before_portal.txt', 'w').write('\n'.join(before_g))
    open(f'{RAW}/grid_after_portal.txt', 'w').write('\n'.join(after_g))
    # corridor blocked ratio along camp→portal bbox
    bx0, bx1 = 620, 960; by0, by1 = 620, 1500
    def stats(arr):
        z = (~arr[by0:by1, bx0:bx1])
        return {'zero_px': int(z.sum()), 'ratio_pct': round(float(z.mean()) * 100, 2)}
    print('corridor bbox zero (before):', stats(A), '→ (after):', stats(A3))
    json.dump({'cleared_components': len(cleared), 'cleared_px': int(clear_px.sum()), 'carved_px': carved_px,
               'conn_before': conn0[0], 'conn_after': conn1[0], 'conn2_after': conn2[0],
               'corridor_before': stats(A), 'corridor_after': stats(A3),
               'portal_px': P, 'camp_px': C, 'camp2_px': C2},
              open(f'{HERE}/_work/mask_edit_stats.json', 'w'), ensure_ascii=False, indent=1)

    # ── 오버레이 검수 이미지 (실제 배경 이미지 + walk=0 반투명 빨강) ──
    scale = 27104 / 4224
    X0, Y0, X1, Y1 = 1200, 3500, 9200, 9700
    bg = Image.new('RGB', (X1 - X0, Y1 - Y0), (0, 0, 0))
    TW, TH = 2464, 1386
    for r in range(Y0 // TH, (Y1 - 1) // TH + 1):
        for c in range(X0 // TW, (X1 - 1) // TW + 1):
            p = os.path.join(ROOT, f'assets/maps/island_v2/tile_r{r}_c{c}.webp')
            if os.path.exists(p):
                bg.paste(Image.open(p).convert('RGB'), (c * TW - X0, r * TH - Y0))
    mx0, my0, mx1, my1 = int(X0 / scale), int(Y0 / scale), int(X1 / scale) + 1, int(Y1 / scale) + 1
    bgS = bg.resize((bg.width // 2, bg.height // 2), Image.LANCZOS)
    bgA = np.array(bgS)
    for tag, arr in (('before', A), ('after', A3)):
        m = (~arr)[my0:my1, mx0:mx1]
        mup = np.array(Image.fromarray((m * 255).astype(np.uint8)).resize((bgS.width, bgS.height), Image.NEAREST)) > 127
        ov = bgA.astype(np.float32)
        red = np.array([255, 40, 40], dtype=np.float32)
        ov[mup] = ov[mup] * 0.45 + red * 0.55
        im = Image.fromarray(ov.astype(np.uint8))
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        def mark(uv, col, label, rad=30):
            px = int((uv[0] * 27104 - X0) / 2); py = int((uv[1] * 15246 - Y0) / 2)
            d.ellipse([px - rad, py - rad, px + rad, py + rad], outline=col, width=8)
            d.text((px + rad + 4, py - rad), label, fill=col)
        mark(PORTAL_UV, (0, 255, 255), 'PORTAL')
        mark(CAMP_UV, (255, 255, 0), 'CAMP')
        mark(CAMP2_UV, (255, 255, 0), 'CAMP2')
        # corridor crop
        crop = im.crop((int((0.05 * 27104 - X0) / 2), int((0.24 * 15246 - Y0) / 2), int((0.30 * 27104 - X0) / 2), int((0.60 * 15246 - Y0) / 2)))
        crop.save(f'{RAW}/overlay_{tag}_corridor.png')
        crop.resize((crop.width // 2, crop.height // 2), Image.LANCZOS).save(f'{RAW}/overlay_{tag}_small.png')
        print('overlay', tag, crop.size)


if __name__ == '__main__':
    main()
