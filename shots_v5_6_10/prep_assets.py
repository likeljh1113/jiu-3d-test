#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.10 자산 준비 (0 크레딧 · 로컬 결정적 처리)
 A. 관문길 2×5 v2 HQ — assets/maps/highway_v2/ 마스크 4종 + alive base 교체 (타일 아트는 기존 lossy 유지)
 B. ① 태초의 섬 완전체 5×4 (20조각) — assets/island_v5_6_10/ 신규 (타일 webp · 마스크 2종 · alive 3종 · 미니맵)
 C. ③ 백은의 성채 v3 HQ v3 (31조각) — assets/maps/silver_citadel/ 신규
 D. 모듈 복사 — town_npcs_data.js · town_npcs_logic.js · cathedral_reveal_data.js · cathedral_reveal_spec.js
 E. 초록 물약 아이콘 — assets/icons/potion_green.webp (red potion 셀 hue-shift · 0 크레딧)
"""
import os, json, shutil, colorsys
import numpy as np
import cv2
from PIL import Image

ROOT = '/workspace/work/jiu-3d-test-ghpages'
AD = '/workspace/work/aden-idle-rpg'
A = f'{ROOT}/assets'
OUT = f'{ROOT}/shots_v5_6_10'
os.makedirs(OUT, exist_ok=True)
LOG = {}


def down_mask(src, w, h, thr=127):
    im = Image.open(src).convert('L').resize((w, h), Image.LANCZOS)
    a = np.asarray(im)
    return (a > thr)


def save_walk(mask, path):
    Image.fromarray((mask.astype(np.uint8)) * 255, 'L').save(path, optimize=True)


def save_shade(mask_hi, walk, w, h, path):
    im = Image.open(mask_hi).convert('L').resize((w, h), Image.LANCZOS)
    s = np.asarray(im).astype(np.uint8).copy()
    s[~walk] = 0            # walk=0 ∩ shade>8 = 0 px 불변식
    Image.fromarray(s, 'L').save(path, optimize=True)
    return s


def save_rgba(src, w, h, path):
    im = Image.open(src).convert('RGBA').resize((w, h), Image.LANCZOS)
    im.save(path, optimize=True)
    return im


# ════════════════════════════════════════════════════════════════
# A. 관문길 HQ 마스크 교체
# ════════════════════════════════════════════════════════════════
HQ = f'{AD}/map_01_to_03_highway_2x5_v2_tiles_hq'
dst = f'{A}/maps/highway_v2'
w = down_mask(f'{HQ}/walk_mask.png', 1344, 756)
save_walk(w, f'{dst}/walkable_mask.png')
s = save_shade(f'{HQ}/shade_occl_mask.png', w, 1344, 756, f'{dst}/shade_occl_mask.png')
a = save_rgba(f'{HQ}/alive_mask.png', 1344, 756, f'{dst}/alive_mask.png')
save_rgba(f'{HQ}/water_flow_mask.png', 1344, 756, f'{dst}/water_flow_mask.png')
shutil.copyfile(f'{HQ}/highway_alive_base.webp', f'{dst}/highway_alive_base.webp')
shutil.copyfile(f'{HQ}/portals.json', f'{dst}/portals.json')
# HQ full-res 재검증용 사본 저장(검증 스크립트용 · 서빙 아님)
json.dump({'walk_pct': round(float(w.mean() * 100), 2), 'shade_gt8_pct': round(float((s > 8).mean() * 100), 2),
           'overlap_walk0_shade_gt8': int(((~w) & (s > 8)).sum()),
           'src': 'map_01_to_03_highway_2x5_v2_tiles_hq (HQ)', 'scale': '5376x3024 → 1344x756 LANCZOS'},
          open(f'{OUT}/highway_hq_masks.json', 'w'), ensure_ascii=False, indent=1)
meta = json.load(open(f'{dst}/mask_highway_v2_meta.json'))
meta.update({'version': 'v5610_hq', 'source': 'map_01_to_03_highway_2x5_v2_tiles_hq', 'walkable_pct': round(float(w.mean() * 100), 2),
             'overlap_blocked_xray_px': 0, 'note': 'v5.6.10 HQ 정밀 실루엣 마스크 교체 (walk=0 ∩ shade>8 = 0)'})
json.dump(meta, open(f'{dst}/mask_highway_v2_meta.json', 'w'), ensure_ascii=False, indent=1)
LOG['highway'] = {'walk_pct': round(float(w.mean() * 100), 2), 'ov': int(((~w) & (s > 8)).sum())}
print('A highway done', LOG['highway'], flush=True)

# ════════════════════════════════════════════════════════════════
# B. ① 태초의 섬 완전체 5×4 → assets/island_v5_6_10/
# ════════════════════════════════════════════════════════════════
IS = f'{AD}/map_01_talking_island_complete_tiles'
ISD = f'{A}/island_v5_6_10'
os.makedirs(ISD, exist_ok=True)
idx = json.load(open(f'{IS}/index_tiles.json'))
col_px = idx['grid']['col_bounds_px']; row_px = idx['grid']['row_bounds_px']
tile_bytes = 0
for t in idx['tiles']:
    r, c = t['r'], t['c']
    src = f"{IS}/tiles/tile_r{r}_c{c}.png"
    im = Image.open(src).convert('RGB')
    op = f'{ISD}/tile_r{r}_c{c}.webp'
    im.save(op, 'WEBP', quality=86, method=4)
    tile_bytes += os.path.getsize(op)
# 마스크 2464×1386
w = down_mask(f'{IS}/walkable_mask.png', 2464, 1386)
save_walk(w, f'{ISD}/walkable_mask.png')
s = save_shade(f'{IS}/shade_occl_mask.png', w, 2464, 1386, f'{ISD}/shade_occl_mask.png')
# 미니맵 880×495
raw = Image.open(f'{AD}/map_01_talking_island_complete/talking_island_complete_raw.png').convert('RGB')
raw.resize((880, 495), Image.LANCZOS).save(f'{ISD}/minimap_island_complete.jpg', quality=88)
# master 마스크(1344×756) — alive 생성용
mw = np.asarray(Image.open(f'{IS}/master_walkable_1344x756.png').convert('L')) > 127
msh = np.asarray(Image.open(f'{IS}/master_shade_occl_1344x756.png').convert('L')).astype(np.float32)
msh[~mw] = 0
im = np.asarray(raw).astype(np.int32)
H, W = 756, 1344
hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.int32)
Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
R, G, B = im[..., 0], im[..., 1], im[..., 2]


def clean(m, minsz=24, close_k=3, open_k=0, fill=True):
    m8 = (m.astype(np.uint8)) * 255
    if close_k:
        m8 = cv2.morphologyEx(m8, cv2.MORPH_CLOSE, np.ones((close_k, close_k), np.uint8))
    if open_k:
        m8 = cv2.morphologyEx(m8, cv2.MORPH_OPEN, np.ones((open_k, open_k), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m8, connectivity=8)
    out = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= minsz:
            out |= (lab == i)
    if fill:
        m8b = (out.astype(np.uint8)) * 255
        m8b = cv2.copyMakeBorder(m8b, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
        ff = m8b.copy()
        mask2 = np.zeros((m8b.shape[0] + 2, m8b.shape[1] + 2), np.uint8)
        cv2.floodFill(ff, mask2, (0, 0), 255)
        holes = (ff == 0)[1:-1, 1:-1]
        out |= holes
    return out


# 물: 바다(넓은 teal) + 내륙 강/폭포/연못
teal = (Hh >= 72) & (Hh <= 126) & (Ss >= 22) & (Vv >= 40) & (B >= R - 4) & (G >= R - 6)
light = (Hh >= 62) & (Hh <= 128) & (Ss <= 105) & (Vv >= 80) & (B >= R - 3) & (G >= R - 3)
water_col = clean(teal | (light & (Vv >= 90)).astype(bool) & (Hh >= 62), minsz=60, close_k=5, open_k=2)
# 물가 포말
dw = cv2.distanceTransform((~water_col).astype(np.uint8), cv2.DIST_L2, 5)
foam = (Vv >= 150) & (Ss <= 70) & (dw <= 6)
water = clean(water_col | foam, minsz=60, close_k=5, open_k=2)
# 바다 = 화면 가장자리와 이어진 물 성분
edge = np.zeros_like(water, bool)
edge[0, :] = True; edge[-1, :] = True; edge[:, 0] = True; edge[:, -1] = True
seedm = (water & edge).astype(np.uint8) * 255
ff = seedm.copy(); m2 = np.zeros((H + 2, W + 2), np.uint8)
cv2.floodFill(ff, m2, (0, 0), 128)
sea = water & (ff != 0) | (water & edge)
# 성분 단위로 바다 판정 (가장자리 접촉 성분)
n, lab, st, _ = cv2.connectedComponentsWithStats(water.astype(np.uint8) * 255, connectivity=8)
sea = np.zeros_like(water)
for i in range(1, n):
    ys, xs = np.where(lab == i)
    if (ys.min() <= 1) or (xs.min() <= 1) or (ys.max() >= H - 2) or (xs.max() >= W - 2):
        sea |= (lab == i)
inland = water & ~sea

# 수관 / 잔디
strict = (Hh >= 22) & (Hh <= 66) & (Ss >= 50) & (Vv >= 32) & ((B / np.maximum(G, 1)) < 0.80)
canopy = strict & (msh >= 96) & (Vv <= 135)
canopy = clean(canopy, minsz=40, close_k=3)
grass = strict & (~canopy) & (~water) & (msh < 96) & (Vv >= 46)
grass = clean(grass, minsz=30, close_k=3, open_k=2)

# flow: 바다 A · 내륙 물 fx fy (대략 우하향)
fx = np.zeros((H, W), np.float32); fy = np.zeros((H, W), np.float32)
fx[inland] = 0.82; fy[inland] = 0.40
fxb = cv2.GaussianBlur(fx, (0, 0), 1.2); fyb = cv2.GaussianBlur(fy, (0, 0), 1.2)
fb = cv2.GaussianBlur(inland.astype(np.float32), (0, 0), 1.2)
fx = np.where(fb > 1e-3, fxb / np.maximum(fb, 1e-3), 0).astype(np.float32)
fy = np.where(fb > 1e-3, fyb / np.maximum(fb, 1e-3), 0).astype(np.float32)
nrm = np.maximum(np.sqrt(fx * fx + fy * fy), 1e-4); fx /= nrm; fy /= nrm

a_c = cv2.GaussianBlur(canopy.astype(np.float32), (0, 0), 0.75)
a_g = cv2.GaussianBlur(grass.astype(np.float32), (0, 0), 0.75)
a_w = cv2.GaussianBlur(water.astype(np.float32), (0, 0), 0.8)
sea_a = cv2.GaussianBlur(sea.astype(np.float32), (0, 0), 0.8)
wmask = (a_w > 0.5).astype(np.uint8)
dist = cv2.distanceTransform(wmask, cv2.DIST_L2, 5)
int_w = np.clip(dist / 1.6, 0, 1).astype(np.float32)
mask_rgba = np.stack([a_c, a_g, a_w, int_w], -1)
mask_u8 = np.clip(mask_rgba * 255.0 + 0.5, 0, 255).astype(np.uint8)
flow_rgba = np.stack([fx * 0.5 + 0.5, fy * 0.5 + 0.5, np.zeros((H, W), np.float32), sea_a], -1)
flow_u8 = np.clip(flow_rgba * 255.0 + 0.5, 0, 255).astype(np.uint8)
Image.fromarray(mask_u8, 'RGBA').save(f'{ISD}/alive_mask.png', optimize=True)
Image.fromarray(flow_u8, 'RGBA').save(f'{ISD}/water_flow_mask.png', optimize=True)
# alive base 2688×1512 (12px 번짐)
BW, BH = 2688, 1512
base = np.asarray(raw.resize((BW, BH), Image.LANCZOS)).astype(np.float32)
alive = np.asarray(Image.fromarray(mask_u8, 'RGBA').resize((BW, BH), Image.LANCZOS)).astype(np.float32)
alpha = np.maximum(alive[..., 0], alive[..., 1]) / 255.0
srcm = alpha > 0.5
c = np.where(srcm[..., None], base, 0).astype(np.float32)
am = srcm.astype(np.float32)
k3 = np.ones((3, 3), np.uint8)
for _ in range(12):
    dc = cv2.dilate(c, k3); da = cv2.dilate(am, k3)
    fill = (am <= 1e-6) & (da > 1e-6)
    c[fill] = dc[fill] / da[fill][:, None]; am[fill] = 1.0
outb = base.copy(); outb[am > 1e-6] = c[am > 1e-6]
Image.fromarray(np.clip(outb + 0.5, 0, 255).astype(np.uint8), 'RGB').save(f'{ISD}/island_complete_alive_base.webp', quality=86, method=4)

json.dump({'name': 'island_v5_6_10', 'title': '① 태초의 섬 + 태초 마을 완전체 5×4 (20조각)',
           'W': 9856, 'H': 5544, 'cols': 5, 'rows': 4,
           'col_bounds_px': col_px, 'row_bounds_px': row_px,
           'walk_pct': round(float(w.mean() * 100), 2), 'tile_bytes': tile_bytes,
           'alive': {'canopyPct': round(float(canopy.mean() * 100), 2), 'grassPct': round(float(grass.mean() * 100), 2),
                     'waterPct': round(float(water.mean() * 100), 2), 'seaPct': round(float(sea.mean() * 100), 2)}},
          open(f'{OUT}/island_prep.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'walkable_pct': round(float(w.mean() * 100), 2), 'src': 'map_01_talking_island_complete_tiles', 'v': 'v5610c',
           'full': [9856, 5544], 'mask': [2464, 1386]}, open(f'{ISD}/mask_v5610c_meta.json', 'w'), ensure_ascii=False)
LOG['island'] = {'tile_bytes': tile_bytes, 'walk_pct': round(float(w.mean() * 100), 2), 'ov': int(((~w) & (s > 8)).sum()),
                 'canopy': round(float(canopy.mean() * 100), 2), 'grass': round(float(grass.mean() * 100), 2),
                 'water': round(float(water.mean() * 100), 2), 'sea': round(float(sea.mean() * 100), 2)}
print('B island done', LOG['island'], flush=True)

# ════════════════════════════════════════════════════════════════
# C. ③ 백은의 성채 v3 HQ v3 → assets/maps/silver_citadel/
# ════════════════════════════════════════════════════════════════
CI = f'{AD}/map_03_silver_citadel_v3_tiles_hq_v3'
CID = f'{A}/maps/silver_citadel'
os.makedirs(CID, exist_ok=True)
cidx = json.load(open(f'{CI}/index_tiles.json'))
for t in cidx['tiles']:
    shutil.copyfile(f"{CI}/tiles/{t['file']}", f"{CID}/{t['file']}")
w = down_mask(f'{CI}/walk_mask.png', 1344, 756)
save_walk(w, f'{CID}/walkable_mask.png')
s = save_shade(f'{CI}/shade_occl_mask.png', w, 1344, 756, f'{CID}/shade_occl_mask.png')
save_rgba(f'{CI}/alive_mask.png', 1344, 756, f'{CID}/alive_mask.png')
save_rgba(f'{CI}/water_flow_mask.png', 1344, 756, f'{CID}/water_flow_mask.png')
shutil.copyfile(f'{CI}/citadel_alive_base.webp', f'{CID}/citadel_alive_base.webp')
shutil.copyfile(f'{CI}/portals.json', f'{CID}/portals.json')
Image.open(f'{CI}/assembled_preview_1920x1080.png').convert('RGB').resize((880, 495), Image.LANCZOS).save(f'{CID}/minimap_silver_citadel.jpg', quality=88)
mg = cidx['grid']['main']; bg = cidx['grid']['boss']
json.dump({'version': 'v5610', 'source': 'map_03_silver_citadel_v3_tiles_hq_v3', 'walkable_pct': round(float(w.mean() * 100), 2),
           'overlap_blocked_xray_px': 0, 'full': [5376, 3024], 'mask': [1344, 756],
           'main_col_px': mg['col_bounds_px'], 'main_row_px': mg['row_bounds_px'],
           'boss_col_px': bg['col_bounds_px'], 'boss_row_px': bg['row_bounds_px'],
           'empty_region_px': cidx['grid']['empty_region']['full_rect_px']},
          open(f'{CID}/mask_silver_citadel_meta.json', 'w'), ensure_ascii=False, indent=1)
LOG['citadel'] = {'walk_pct': round(float(w.mean() * 100), 2), 'ov': int(((~w) & (s > 8)).sum()),
                  'tiles': len(cidx['tiles']), 'bytes': sum(os.path.getsize(f"{CID}/{t['file']}") for t in cidx['tiles'])}
print('C citadel done', LOG['citadel'], flush=True)

# ════════════════════════════════════════════════════════════════
# D. 모듈 복사
# ════════════════════════════════════════════════════════════════
for src, nm in [(f'{AD}/town_npcs_v5610/town_npcs_data.js', 'town_npcs_data.js'),
                (f'{AD}/town_npcs_v5610/town_npcs_logic.js', 'town_npcs_logic.js'),
                (f'{AD}/cathedral_reveal_v5610/cathedral_reveal_data.js', 'cathedral_reveal_data.js'),
                (f'{AD}/cathedral_reveal_v5610/cathedral_reveal_spec.js', 'cathedral_reveal_spec.js')]:
    shutil.copyfile(src, f'{A}/{nm}')
LOG['modules'] = {nm: os.path.getsize(f'{A}/{nm}') for nm in ['town_npcs_data.js', 'town_npcs_logic.js', 'cathedral_reveal_data.js', 'cathedral_reveal_spec.js']}
print('D modules', LOG['modules'], flush=True)

# ════════════════════════════════════════════════════════════════
# E. 초록 물약 아이콘 — lol_atlas (col0,row0) red potion → hue shift green
# ════════════════════════════════════════════════════════════════
atlas = Image.open(f'{A}/icons/lol_atlas.webp').convert('RGBA')
S = atlas.size[0] // 4
cell = atlas.crop((0, 0, S, S)).resize((256, 256), Image.LANCZOS)
arr = np.asarray(cell).astype(np.float32) / 255.0
rgb = arr[..., :3]
hsv2 = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
hh, ss, vv = hsv2[..., 0], hsv2[..., 1], hsv2[..., 2]
# 빨강 계열(H≤14 또는 H≥166)만 초록(H≈58)으로 회전 — 나머지(유리·코르크·배경) 유지
reddish = (hh <= 16) | (hh >= 160)
hh2 = hh.copy()
hh2[reddish] = (58 + (hh[reddish] - 0) * 0.22) % 180
# 초록 유리 반사광 톤 보정
hsv2[..., 0] = hh2
out_rgb = cv2.cvtColor(hsv2.astype(np.uint8), cv2.COLOR_HSV2RGB)
out = Image.fromarray(out_rgb, 'RGB').convert('RGBA')
out.putalpha(cell.getchannel('A'))
out.save(f'{A}/icons/potion_green.webp', 'WEBP', quality=90, method=4)
LOG['potion_green'] = os.path.getsize(f'{A}/icons/potion_green.webp')
print('E potion_green done', LOG['potion_green'], flush=True)

json.dump(LOG, open(f'{OUT}/prep_log.json', 'w'), ensure_ascii=False, indent=1)
print('ALL DONE')
