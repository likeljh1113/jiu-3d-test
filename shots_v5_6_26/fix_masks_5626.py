#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 [P0 #2] 마스크 확장 — 6맵 막힌 목(폭 <22 master px ≈ 141 world px) 일괄 확장 + 고립 통행권 연결.
   · invariant 유지: 새 통행 픽셀의 shade > 8 은 8 로 낮춰  walk=0 ∩ shade>8 == 0 px 유지
   · 원본 백업: shots_v5_6_26/backup/masks/
"""
import os, json, shutil, math
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

BASE = '/workspace/work/aden-idle-rpg/walk_audit_6maps_20261231'
GH = '/workspace/work/jiu-3d-test-ghpages'
MAPS_DIR = os.path.join(GH, 'assets/maps')
BACKUP = os.path.join(GH, 'shots_v5_6_26/backup/masks')
os.makedirs(BACKUP, exist_ok=True)

rep = json.load(open(os.path.join(BASE, 'walk_audit_report.json')))
MDIR = {k: v['mask_file'].replace('walkable_mask.png', '').rstrip('/').split('/')[-1] if '/' in v['mask_file'] else None for k, v in rep['maps'].items()}
DIRS = {'island': 'island_v2', 'bridge': 'bridge_v1', 'highway': 'gateway_v4', 'silver_citadel': 'silver_v4', 'cherry_path': 'cherry_v3', 'fairy_forest': 'fairy_v2'}
print('mask files:', {k: rep['maps'][k]['mask_file'] for k in rep['maps']})

W_GOAL = 24.0   # 새 목 폭 목표 (master px, ≥22)


def star_blocked(walk0, rx, ry):
    H, W = walk0.shape
    xs = np.arange(W, dtype=np.float64); ys = np.arange(H, dtype=np.float64)
    ixE = np.clip(np.floor(xs + 0.5 + rx).astype(np.int32), 0, W - 1)
    ixW = np.clip(np.floor(xs + 0.5 - rx).astype(np.int32), 0, W - 1)
    iyS = np.clip(np.floor(ys + 0.5 + ry).astype(np.int32), 0, H - 1)
    iyN = np.clip(np.floor(ys + 0.5 - ry).astype(np.int32), 0, H - 1)
    b = walk0.copy()
    b |= walk0[:, ixE]; b |= walk0[:, ixW]
    b |= walk0[iyN, :]; b |= walk0[iyS, :]
    b |= walk0[iyS][:, ixE]; b |= walk0[iyN][:, ixW]
    return b


def paint(mask, shade, shape, kind, **kw):
    """kind='disk' (cx,cy,r) | 'line' (x0,y0,x1,y1,halfw) → mask|painted, shade (painted & shade>8 → 8)"""
    d = np.zeros(shape, np.uint8)
    if kind == 'disk':
        cv2.circle(d, (int(round(kw['cx'])), int(round(kw['cy']))), int(round(kw['r'])), 1, -1)
    else:
        cv2.line(d, (int(round(kw['x0'])), int(round(kw['y0']))), (int(round(kw['x1'])), int(round(kw['y1']))), 1, int(round(kw['halfw'] * 2)), lineType=cv2.LINE_8)
    sel = d.astype(bool)
    mask[sel] = True
    bad = sel & (shade > 8)
    shade[bad] = 8
    return int(sel.sum())


def fix_map(mkey):
    d = os.path.join(MAPS_DIR, DIRS[mkey])
    wp = os.path.join(d, 'walkable_mask.png'); sp = os.path.join(d, 'shade_occl_mask.png')
    wb = os.path.join(BACKUP, DIRS[mkey] + '_walkable_mask.png'); sb = os.path.join(BACKUP, DIRS[mkey] + '_shade_occl_mask.png')
    if not os.path.exists(wb):
        shutil.copy2(wp, wb); shutil.copy2(sp, sb)
    walk_img = np.array(Image.open(wb).convert('L'))
    walk = walk_img > 127
    shade = np.array(Image.open(sb).convert('L')).copy()
    H, W = walk.shape
    M = rep['maps'][mkey]
    rx, ry = M['camera']['rx_mask_px'], M['camera']['ry_mask_px']
    # spawn 컴포넌트
    spx = M['spawn']['mask_px']
    log = {'map': mkey, 'size': [W, H], 'rx': rx, 'ry': ry, 'pinches': 0, 'links': [], 'painted_px': 0}

    def free_main():
        free = ~star_blocked(~walk, rx, ry)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(free.astype(np.uint8), connectivity=4)
        sx = min(W - 1, max(0, int(spx[0]))); sy = min(H - 1, max(0, int(spx[1])))
        # nearest free pixel to spawn if spawn not free
        if not free[sy, sx]:
            ys, xs = np.nonzero(free)
            i = np.argmin((xs - sx) ** 2 + (ys - sy) ** 2)
            sy, sx = ys[i], xs[i]
        mc = lab[sy, sx]
        return free, lab, stats, mc

    # ── 1) 끊긴 병목 일괄 확장 (thr_master_px 중심 디스크 r = W_GOAL/2) ──
    for p in M.get('broken_pinches', []):
        sep = p.get('separated_px') or p.get('separated_total_px') or p.get('area_px') or 0
        tw = p.get('throat_width_mask_px', 0) or 0
        if tw >= W_GOAL - 0.01 and sep < 500:
            continue
        c = p.get('thr_master_px') or p.get('center_master_px')
        if not c: continue
        n = paint(walk, shade, (H, W), 'disk', cx=c[0], cy=c[1], r=max(W_GOAL / 2 + 2, rx + 8.0))
        log['pinches'] += 1; log['painted_px'] += n

    # ── 2) 고립 통행권(≥500px 또는 캠프·보스 포함) → 주 통행권 최단 연결 (폭 24px) ──
    targets = []
    for c in M['points'].get('camps', []):
        if c.get('uv'): targets.append(('camp', c['id'], c['uv']))
    for b in M['points'].get('bosses', []):
        if b.get('uv'): targets.append(('boss', b['id'], b['uv']))

    def comp_targets(lab, stats, mc):
        out = {}
        for kind, tid, uv in targets:
            x = min(W - 1, int(uv[0] * W)); y = min(H - 1, int(uv[1] * H))
            cid = int(lab[y, x])
            if cid == mc or cid == 0: continue
            out.setdefault(cid, []).append(tid)
        for cid in range(1, len(stats)):
            if cid == mc: continue
            if stats[cid, cv2.CC_STAT_AREA] >= 500: out.setdefault(cid, [])
        return out

    for it in range(160):
        free, lab, stats, mc = free_main()
        todo = comp_targets(lab, stats, mc)
        if not todo: break
        # 가장 가까운 컴포넌트부터 연결
        main_mask = (lab == mc)
        edt, inds = ndi.distance_transform_edt(~main_mask, return_indices=True)
        best = None
        for cid, tids in todo.items():
            cm = (lab == cid)
            dm = np.where(cm, edt, np.inf)
            idx = np.argmin(dm)
            dist = dm.flat[idx]
            if dist == np.inf: continue
            if best is None or dist < best[0]:
                y, x = divmod(int(idx), W)
                best = (float(dist), x, y, cid, tids, int(inds[0, y, x]), int(inds[1, y, x]))
        if best is None: break
        dist, x0, y0, cid, tids, y1, x1 = best
        if dist > 400:
            log['links'].append({'skip': cid, 'dist': round(dist, 1), 'targets': tids}); break
        n = paint(walk, shade, (H, W), 'line', x0=x0, y0=y0, x1=x1, y1=y1, halfw=max(W_GOAL / 2 + 2, rx + 6.5))
        log['links'].append({'iter': it, 'cid': cid, 'from': [x0, y0], 'to': [x1, y1], 'gap_px': round(dist, 1), 'targets': tids, 'painted': n, 'area': int(stats[cid, cv2.CC_STAT_AREA])})
        log['painted_px'] += n

    # ── 3) 최종 검증: 캠프·보스 전부 free-in-main / invariant ──
    free, lab, stats, mc = free_main()
    main_px = int((lab == mc).sum())
    miss = []
    # 목표 판정 = 자유 픽셀이면 주 컴포넌트 / 아니면 주 컴포넌트 자유 픽셀까지 ≤60 mask px 스냅 허용 (audit 판정 동일)
    _edt_m = ndi.distance_transform_edt(lab != mc)
    for kind, tid, uv in targets:
        x = min(W - 1, int(uv[0] * W)); y = min(H - 1, int(uv[1] * H))
        if free[y, x] and int(lab[y, x]) == mc: continue
        if _edt_m[y, x] <= 60.0: continue
        miss.append({'kind': kind, 'id': tid, 'snap_dist': round(float(_edt_m[y, x]), 1)})
    inv = int(((~walk) & (shade > 8)).sum())
    log['main_px'] = main_px
    log['targets_total'] = len(targets)
    log['targets_miss'] = miss
    log['invariant_walk0_and_shade_gt8'] = inv
    log['walk_pct'] = round(float(walk.mean()) * 100, 2)

    out_walk = np.where(walk, 255, 0).astype(np.uint8)
    Image.fromarray(out_walk, 'L').save(wp, optimize=True)
    Image.fromarray(shade.astype(np.uint8), 'L').save(sp, optimize=True)
    return log


all_logs = []
for k in ['island', 'bridge', 'highway', 'silver_citadel', 'cherry_path', 'fairy_forest']:
    lg = fix_map(k)
    all_logs.append(lg)
    print(k, '| pinches', lg['pinches'], '| links', len([x for x in lg['links'] if 'skip' not in x]), '| painted', lg['painted_px'], '| main_px', lg['main_px'],
          '| miss', len(lg['targets_miss']), lg['targets_miss'][:4], '| inv', lg['invariant_walk0_and_shade_gt8'], '| walk%', lg['walk_pct'])
json.dump(all_logs, open(os.path.join(GH, 'shots_v5_6_26/fix_masks_5626_log.json'), 'w'), ensure_ascii=False, indent=1)
print('DONE')
