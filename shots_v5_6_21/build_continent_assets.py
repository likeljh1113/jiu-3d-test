#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 — 대륙 6맵 자산 통합 (0 크레딧 · 원본 무수정 · 결정적 복사/변환)
  · 6맵 타일을 assets/maps/<map>/tile_r{r}_c{c}.webp (0-index) 로 통합
  · 6맵 마스크를 assets/maps/<map>/{walkable_mask.png, shade_occl_mask.png} + meta json 으로 통합
  · ① 관문길 서단 대교 #68616/#68627 앞쪽 발루스트레이드 난간 띠 X-ray 교정 (rows 2019..2056 × cols 0..359 → walk=255 + shade>8)
  · 미니맵 JPG (타일 썸네일 스티치)
  · 정식 아이콘 8종 → assets/icons/
"""
import os, json, shutil
import numpy as np
from PIL import Image

SRC = '/workspace/work/aden-idle-rpg'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_21'
OUTA = f'{ROOT}/assets/maps'
os.makedirs(OUT, exist_ok=True)

report = {'maps': {}, 'icons': [], 'gateway_xray_fix': {}}

# ─────────────────────────────────────────────────────────────
# 1) 6맵 타일·마스크
# ─────────────────────────────────────────────────────────────
def copy_tiles_generic(src_dir, pattern_fn, cols, rows, files_check=True):
    n = 0
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            fn = pattern_fn(r, c)
            sp = os.path.join(SRC, src_dir, fn)
            if not os.path.exists(sp):
                raise FileNotFoundError(sp)
            dp = os.path.join(dst, f'tile_r{r-1}_c{c-1}.webp')
            shutil.copyfile(sp, dp)
            n += 1
    return n

def build_minimap(dst_dir, cols, rows, tile_px=(84, 47)):
    tw, th = tile_px
    im = Image.new('RGB', (cols * tw, rows * th), (10, 12, 16))
    for r in range(rows):
        for c in range(cols):
            tp = os.path.join(dst_dir, f'tile_r{r}_c{c}.webp')
            t = Image.open(tp).convert('RGB').resize((tw, th), Image.LANCZOS)
            im.paste(t, (c * tw, r * th))
    out = os.path.join(dst_dir, 'minimap.jpg')
    im.save(out, quality=88, optimize=True)
    return out, im.size

def write_meta(dst_dir, key, w, h, cols, rows, world_w, world_h):
    meta = {'map': key, 'mask_px': [w, h], 'grid': {'cols': cols, 'rows': rows},
            'world_px': [world_w, world_h], 'invariant': 'walk=0 & shade>8 == 0 px',
            'source': 'continent_spawns_v1 / continent_portals_v1 (v5.6.21 통합)'}
    with open(os.path.join(dst_dir, 'mask_meta.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False)

MAPS = {}

# ① 태초의 섬 v2 121타일
key = 'island_v2'
dst = os.path.join(OUTA, key); os.makedirs(dst, exist_ok=True)
n = copy_tiles_generic('map_01_talking_island_v2_final_121_tiles/tiles', lambda r, c: f'r{r}_c{c}.webp', 11, 11)
w = Image.open(f'{SRC}/map_01_talking_island_v2_final_121_tiles/masks/master_walk_4224x2376.png').convert('L')
s = Image.open(f'{SRC}/map_01_talking_island_v2_final_121_tiles/masks/master_shade_occl_4224x2376.png').convert('L')
w.save(os.path.join(dst, 'walkable_mask.png')); s.save(os.path.join(dst, 'shade_occl_mask.png'))
mm, mmsz = build_minimap(dst, 11, 11)
write_meta(dst, 'island', 4224, 2376, 11, 11, 27104, 15246)
report['maps']['island_v2'] = {'tiles': n, 'mask': [4224, 2376]}

# 🌉 끝없는 대교 11×1
key = 'bridge_v1'
dst = os.path.join(OUTA, key); os.makedirs(dst, exist_ok=True)
n = copy_tiles_generic('map_01_5_endless_bridge_11x1/tiles', lambda r, c: f'eb_{c:02d}.webp', 11, 1)
w = Image.open(f'{SRC}/map_01_5_endless_bridge_11x1/masks/master_walk_4224x216.png').convert('L')
s = Image.open(f'{SRC}/map_01_5_endless_bridge_11x1/masks/master_shade_occl_4224x216.png').convert('L')
w.save(os.path.join(dst, 'walkable_mask.png')); s.save(os.path.join(dst, 'shade_occl_mask.png'))
build_minimap(dst, 11, 1)
write_meta(dst, 'bridge', 4224, 216, 11, 1, 27104, 1386)
report['maps']['bridge_v1'] = {'tiles': n, 'mask': [4224, 216]}

# 1.5 관문길 v4 121타일 (final_121 · #68266 반영) + #68616/#68627 서단 대교 앞 난간 X-ray 교정
key = 'gateway_v4'
dst = os.path.join(OUTA, key); os.makedirs(dst, exist_ok=True)
n = copy_tiles_generic('map_15_gateway_v4_final_121_tiles/tiles', lambda r, c: f'r{r}_c{c}.webp', 11, 11)
wa = np.array(Image.open(f'{SRC}/map_15_gateway_v4_final_121_tiles/masks/master_walk_4224x2376.png').convert('L'))
sa = np.array(Image.open(f'{SRC}/map_15_gateway_v4_final_121_tiles/masks/master_shade_occl_4224x2376.png').convert('L'))
# #68616/#68627: 앞쪽 발루스트레이드 난간 띠 rows 2019..2056 × cols 0..359 → walk=255 + shade_occl>8 (X-ray)
#             그 밑 앞벽·아치·기둥·물 (rows 2057..2139) 은 walk=0 + shade=0 유지 (기존 그대로)
before_walk = int((wa[2019:2057, 0:360] > 127).sum())
before_shade = int((sa[2019:2057, 0:360] > 8).sum())
wa[2019:2057, 0:360] = 255
sa[2019:2057, 0:360] = 170
# 불변식: walk=0 ∩ shade>8 == 0
viol = int(((wa <= 127) & (sa > 8)).sum())
if viol != 0:
    raise RuntimeError(f'gateway invariant broken: {viol}')
Image.fromarray(wa, 'L').save(os.path.join(dst, 'walkable_mask.png'))
Image.fromarray(sa, 'L').save(os.path.join(dst, 'shade_occl_mask.png'))
build_minimap(dst, 11, 11)
write_meta(dst, 'highway', 4224, 2376, 11, 11, 27104, 15246)
report['gateway_xray_fix'] = {'region_master': [0, 2019, 359, 2056], 'walk255_before': before_walk, 'shade8_before': before_shade,
                               'walk255_after': 360 * 38, 'shade_after': 170, 'invariant_walk0_shade8': viol,
                               'under_wall_rows': [2057, 2139],
                               'under_wall_walk255_now': int((wa[2057:2140, 0:330] > 127).sum()),
                               'under_wall_shade8_now': int((sa[2057:2140, 0:330] > 8).sum())}
report['maps']['gateway_v4'] = {'tiles': n, 'mask': [4224, 2376]}

# ③ 백은의 성채 11×11 (도시 50 + 외곽 71) = 121타일
key = 'silver_v4'
dst = os.path.join(OUTA, key); os.makedirs(dst, exist_ok=True)
cnt = 0
for r in range(1, 11):
    for c in range(1, 6):
        sp = f'{SRC}/map_03_silver_grand_city_5x10_tiles/tiles/r{r}_c{c}.webp'
        shutil.copyfile(sp, os.path.join(dst, f'tile_r{r-1}_c{c+3-1}.webp')); cnt += 1
for r in range(1, 12):
    for c in list(range(1, 4)) + list(range(9, 12)):
        sp = f'{SRC}/map_03_silver_outer_71_tiles/tiles/r{r}_c{c}.webp'
        shutil.copyfile(sp, os.path.join(dst, f'tile_r{r-1}_c{c-1}.webp')); cnt += 1
for c in range(4, 9):
    sp = f'{SRC}/map_03_silver_outer_71_tiles/tiles/r11_c{c}.webp'
    shutil.copyfile(sp, os.path.join(dst, f'tile_r10_c{c-1}.webp')); cnt += 1
assert cnt == 121, cnt
w = Image.open(f'{SRC}/map_03_silver_outer_71_tiles/walk_mask_4224x2376.png').convert('L')
s = Image.open(f'{SRC}/map_03_silver_outer_71_tiles/shade_occl_mask_4224x2376.png').convert('L')
w.save(os.path.join(dst, 'walkable_mask.png')); s.save(os.path.join(dst, 'shade_occl_mask.png'))
build_minimap(dst, 11, 11)
write_meta(dst, 'silver_citadel', 4224, 2376, 11, 11, 27104, 15246)
report['maps']['silver_v4'] = {'tiles': cnt, 'mask': [4224, 2376]}

# 🌸 벚꽃길 2×10 v3 (q90 감량본)
key = 'cherry_v3'
dst = os.path.join(OUTA, key); os.makedirs(dst, exist_ok=True)
q90 = f'{SRC}/continent_prep_a_20261231/assets_q90/cherry_blossom_path_2x10_v3'
n = copy_tiles_generic(os.path.relpath(q90, SRC), lambda r, c: f'r{r}_c{c}.webp', 2, 10)
w = Image.open(f'{SRC}/map_04_cherry_blossom_path_2x10_v3/walk_mask.png').convert('L')
s = Image.open(f'{SRC}/map_04_cherry_blossom_path_2x10_v3/shade_occl_mask.png').convert('L')
w.save(os.path.join(dst, 'walkable_mask.png')); s.save(os.path.join(dst, 'shade_occl_mask.png'))
build_minimap(dst, 2, 10)
write_meta(dst, 'cherry_path', 1792, 5040, 2, 10, 4928, 13860)
report['maps']['cherry_v3'] = {'tiles': n, 'mask': [1792, 5040]}

# 🧚 ④ 요정의 안개숲 6×6 HQ v2 (q90 감량본)
key = 'fairy_v2'
dst = os.path.join(OUTA, key); os.makedirs(dst, exist_ok=True)
q90 = f'{SRC}/continent_prep_a_20261231/assets_q90/fairy_forest_6x6_hq_v2'
n = copy_tiles_generic(os.path.relpath(q90, SRC), lambda r, c: f'r{r}_c{c}.webp', 6, 6)
w = Image.open(f'{SRC}/map_04_fairy_forest_6x6_tiles_hq_v2/walk_mask.png').convert('L')
s = Image.open(f'{SRC}/map_04_fairy_forest_6x6_tiles_hq_v2/shade_occl_mask.png').convert('L')
w.save(os.path.join(dst, 'walkable_mask.png')); s.save(os.path.join(dst, 'shade_occl_mask.png'))
build_minimap(dst, 6, 6)
write_meta(dst, 'fairy_forest', 5376, 3024, 6, 6, 14784, 8316)
report['maps']['fairy_v2'] = {'tiles': n, 'mask': [5376, 3024]}

# ─────────────────────────────────────────────────────────────
# 2) 정식 아이콘 8종 → assets/icons/
# ─────────────────────────────────────────────────────────────
ISRC = f'{SRC}/art_20261231_karina_sword_quiver_icons/icons'
for k in ['skill_karina_soul_summon', 'skill_karina_soul_harvest', 'skill_sword_saint_flash_blade', 'skill_sword_saint_immortal_oath',
          'equip_quiver_leather', 'passive_shield_def', 'passive_shield_magic', 'passive_trait_aura']:
    sp = f'{ISRC}/{k}.webp'; dp = f'{ROOT}/assets/icons/{k}.webp'
    shutil.copyfile(sp, dp)
    report['icons'].append({'key': k, 'bytes': os.path.getsize(dp)})

# ─────────────────────────────────────────────────────────────
# 3) 사이즈 집계
# ─────────────────────────────────────────────────────────────
sizes = {}
tot = 0
for d in ['island_v2', 'bridge_v1', 'gateway_v4', 'silver_v4', 'cherry_v3', 'fairy_v2']:
    sz = sum(os.path.getsize(os.path.join(os.path.dirname(OUTA), 'maps', d, f)) for f in os.listdir(os.path.join(OUTA, d)))
    sizes[d] = round(sz / 1048576, 2); tot += sz
report['sizes_mb'] = sizes; report['total_mb'] = round(tot / 1048576, 2)
with open(f'{OUT}/assets_build_report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print(json.dumps(report, ensure_ascii=False, indent=1))
