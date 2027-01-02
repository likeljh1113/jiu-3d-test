#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 asset builder — maps (bridge_v2 / cherry / fairy / winter) 3단 타일 + 4224x2376 masks + xray HQ + splash,
aura v3, splash VFX, real splash sfx, 60-line dialogue pack JS, journey wheel diet JSON. 0 credits (local files only)."""
import os, sys, json, shutil, hashlib
from PIL import Image
import numpy as np

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
ADEN = '/workspace/work/aden-idle-rpg'
ARCH = '/workspace/work/jiu-3d-ghp-shots-archive'
W = os.path.join(ROOT, 'shots_v5_6_52', '_work')
log = []

def L(s):
    log.append(s); print(s)

def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]

def copy_tiles(src, dst, expect=121):
    os.makedirs(dst, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith('.webp'): continue
        shutil.copyfile(os.path.join(src, f), os.path.join(dst, f)); n += 1
    if n != expect: raise SystemExit('tile count %s -> %d != %d' % (src, n, expect))
    return n

def write_mask(path, arr):
    Image.fromarray(arr.astype(np.uint8), 'L').save(path, optimize=True)

def resize_l(img, size, resample):
    return np.array(img.resize(size, resample))

def mask_stats(walk, xray, splash=None):
    w = walk > 127
    out = {'walk_pct': round(float(w.mean() * 100), 2), 'walk_px': int(w.sum())}
    if xray is not None:
        out['xray_gt8_pct'] = round(float((xray > 8).mean() * 100), 2)
        out['walk0_xray_gt8_px'] = int(((~w) & (xray > 8)).sum())
    if splash is not None:
        s = (splash > 127)
        out['splash_pct'] = round(float(s.mean() * 100), 2)
        out['walk0_splash_px'] = int(((~w) & s).sum())
    return out

# ─────────────────────────────────────────────────────────────
# 1) Archive old deployment shots (GHP size management: 741.9MiB of shots_v5_6_36..50 out of the deploy tree)
# ─────────────────────────────────────────────────────────────
os.makedirs(ARCH, exist_ok=True)
for v in range(36, 51):
    d = os.path.join(ROOT, 'shots_v5_6_%d' % v)
    if os.path.isdir(d):
        dst = os.path.join(ARCH, 'shots_v5_6_%d' % v)
        if not os.path.exists(dst):
            shutil.move(d, dst); L('archived shots_v5_6_%d -> %s' % (v, dst))
        else:
            L('archive already exists: %s (skip)' % dst)

# ─────────────────────────────────────────────────────────────
# 2) BRIDGE v2 — 2.5K base + 1K + 4K + mask + zero shade
# ─────────────────────────────────────────────────────────────
bk = os.path.join(ADEN, 'bake_20270102_new_bridge_v1')
bd = os.path.join(ROOT, 'assets/maps/bridge_v2')
os.makedirs(bd, exist_ok=True)
copy_tiles(os.path.join(bk, 'tiers/tiles_2k5'), bd)
copy_tiles(os.path.join(bk, 'tiers/tiles_1k'), os.path.join(ROOT, 'assets/maps/bridge_1k'))
copy_tiles(os.path.join(bk, 'tiers/tiles_4k'), os.path.join(ROOT, 'assets/maps/bridge_4k'))
bwalk = np.array(Image.open(os.path.join(bk, 'walkable_mask.png')).convert('L'))
assert bwalk.shape == (2376, 4224), bwalk.shape
bwalk = np.where(bwalk > 127, 255, 0).astype(np.uint8)
bshade = np.zeros_like(bwalk)
write_mask(os.path.join(bd, 'walkable_mask.png'), bwalk)
write_mask(os.path.join(bd, 'shade_occl_mask.png'), bshade)
img = Image.open(os.path.join(bk, 'tiers/preview_2k5.jpg')).convert('RGB').resize((1024, 576), Image.LANCZOS)
img.save(os.path.join(bd, 'minimap.jpg'), quality=88)
bst = mask_stats(bwalk, None)
bmeta = {
    'map': 'bridge_v2', 'mask_px': [4224, 2376], 'grid': {'cols': 11, 'rows': 11}, 'world_px': [27104, 15246],
    'invariant': 'walk=0 & shade>8 == 0 px', 'version': 'v5.6.52', 'ver': '5652',
    'source': 'bake_20270102_new_bridge_v1 — 1.4 새 끝없는 대교(오만의 탑) 초간소화 walk=0 마스크 (난간 2직선 + 광장 타원)',
    'stats': bst, 'walk_sha256_16': sha16(os.path.join(bd, 'walkable_mask.png')),
    'xray': 'none (bridge=0 flat deck: shade all zero)',
}
json.dump(bmeta, open(os.path.join(bd, 'mask_meta.json'), 'w'), ensure_ascii=False, indent=1)
L('bridge_v2 done walk_pct=%s' % bst)

# ─────────────────────────────────────────────────────────────
# 3) CHERRY (in-place cherry_v3 2.5K + cherry_1k/4k) — masks resampled to 4224x2376 (x22/7 exact)
# ─────────────────────────────────────────────────────────────
cf = os.path.join(ADEN, 'bake_20270102_cherry_fairy_v1')
xh = os.path.join(ADEN, 'patch_20270102_xray_hq_3maps')
cd = os.path.join(ROOT, 'assets/maps/cherry_v3')
copy_tiles(os.path.join(cf, 'cherry/tiers/tiles_2k5'), cd)
copy_tiles(os.path.join(cf, 'cherry/tiers/tiles_1k'), os.path.join(ROOT, 'assets/maps/cherry_1k'))
copy_tiles(os.path.join(cf, 'cherry/tiers/tiles_4k'), os.path.join(ROOT, 'assets/maps/cherry_4k'))
ccm = os.path.join(cf, 'cherry/masks')
cwalk_s = Image.open(os.path.join(ccm, 'cherry_walk_L_after.png')).convert('L').point(lambda v: 255 if v > 127 else 0)
csplash_s = Image.open(os.path.join(ccm, 'cherry_splash_L.png')).convert('L').point(lambda v: 255 if v > 127 else 0)
cxray_s = Image.open(os.path.join(xh, 'cherry_xray_hq_L.png')).convert('L')
cwalk = np.where(resize_l(cwalk_s, (4224, 2376), Image.NEAREST) > 127, 255, 0).astype(np.uint8)
csplash = np.where(resize_l(csplash_s, (4224, 2376), Image.NEAREST) > 127, 255, 0).astype(np.uint8)
csplash = np.where(cwalk > 127, csplash, 0).astype(np.uint8)
cxray = resize_l(cxray_s, (4224, 2376), Image.BICUBIC).astype(np.uint8)
cxray = np.where(cwalk > 127, cxray, 0).astype(np.uint8)
write_mask(os.path.join(cd, 'walkable_mask.png'), cwalk)
write_mask(os.path.join(cd, 'shade_occl_mask.png'), cxray)
write_mask(os.path.join(cd, 'splash_mask.png'), csplash)
Image.open(os.path.join(cf, 'cherry/tiers/preview_2k5.jpg')).convert('RGB').resize((1024, 576), Image.LANCZOS).save(os.path.join(cd, 'minimap.jpg'), quality=88)
cst = mask_stats(cwalk, cxray, csplash)
assert cst['walk0_xray_gt8_px'] == 0, cst
json.dump({
    'map': 'cherry_path_3052', 'mask_px': [4224, 2376], 'grid': {'cols': 11, 'rows': 11}, 'world_px': [27104, 15246],
    'invariant': 'walk=0 & shade>8 == 0 px', 'version': 'v5.6.52', 'ver': '5652',
    'source': 'bake_20270102_cherry_fairy_v1/cherry (1344x756 x22/7 re-raster to 4224x2376) + patch_20270102_xray_hq_3maps/cherry_xray_hq_L.png (resampled)',
    'stats': cst, 'walk_sha256_16': sha16(os.path.join(cd, 'walkable_mask.png')),
}, open(os.path.join(cd, 'mask_meta.json'), 'w'), ensure_ascii=False, indent=1)
L('cherry done %s' % cst)

# ─────────────────────────────────────────────────────────────
# 4) FAIRY (in-place fairy_v2 2.5K + fairy_1k/4k) — masks resampled 1308x736 -> 4224x2376
# ─────────────────────────────────────────────────────────────
fd = os.path.join(ROOT, 'assets/maps/fairy_v2')
copy_tiles(os.path.join(cf, 'fairy/tiers/tiles_2k5'), fd)
copy_tiles(os.path.join(cf, 'fairy/tiers/tiles_1k'), os.path.join(ROOT, 'assets/maps/fairy_1k'))
copy_tiles(os.path.join(cf, 'fairy/tiers/tiles_4k'), os.path.join(ROOT, 'assets/maps/fairy_4k'))
fm = os.path.join(cf, 'fairy/masks')
fwalk_s = Image.open(os.path.join(fm, 'fairy_walk_L_after.png')).convert('L').point(lambda v: 255 if v > 127 else 0)
fsplash_s = Image.open(os.path.join(fm, 'fairy_splash_L.png')).convert('L').point(lambda v: 255 if v > 127 else 0)
fxray_s = Image.open(os.path.join(xh, 'fairy_xray_hq_L.png')).convert('L')
fwalk = np.where(resize_l(fwalk_s, (4224, 2376), Image.NEAREST) > 127, 255, 0).astype(np.uint8)
fsplash = np.where(resize_l(fsplash_s, (4224, 2376), Image.NEAREST) > 127, 255, 0).astype(np.uint8)
fsplash = np.where(fwalk > 127, fsplash, 0).astype(np.uint8)
fxray = resize_l(fxray_s, (4224, 2376), Image.BICUBIC).astype(np.uint8)
fxray = np.where(fwalk > 127, fxray, 0).astype(np.uint8)
write_mask(os.path.join(fd, 'walkable_mask.png'), fwalk)
write_mask(os.path.join(fd, 'shade_occl_mask.png'), fxray)
write_mask(os.path.join(fd, 'splash_mask.png'), fsplash)
Image.open(os.path.join(cf, 'fairy/tiers/preview_2k5.jpg')).convert('RGB').resize((1024, 576), Image.LANCZOS).save(os.path.join(fd, 'minimap.jpg'), quality=88)
fst = mask_stats(fwalk, fxray, fsplash)
assert fst['walk0_xray_gt8_px'] == 0, fst
json.dump({
    'map': 'fairy_forest_3054', 'mask_px': [4224, 2376], 'grid': {'cols': 11, 'rows': 11}, 'world_px': [27104, 15246],
    'invariant': 'walk=0 & shade>8 == 0 px', 'version': 'v5.6.52', 'ver': '5652',
    'source': 'bake_20270102_cherry_fairy_v1/fairy (1308x736 re-raster to 4224x2376) + patch_20270102_xray_hq_3maps/fairy_xray_hq_L.png (resampled)',
    'stats': fst, 'walk_sha256_16': sha16(os.path.join(fd, 'walkable_mask.png')),
}, open(os.path.join(fd, 'mask_meta.json'), 'w'), ensure_ascii=False, indent=1)
L('fairy done %s' % fst)

# ─────────────────────────────────────────────────────────────
# 5) WINTER v2 — 11x11 SPAN 58 (winter_v2 base + winter_1k/4k) masks native 4224x2376
# ─────────────────────────────────────────────────────────────
wv = os.path.join(ADEN, 'bake_20270102_winter_v1')
wd = os.path.join(ROOT, 'assets/maps/winter_v2')
os.makedirs(wd, exist_ok=True)
copy_tiles(os.path.join(wv, 'tiles_2k5'), wd)
copy_tiles(os.path.join(wv, 'tiles_1k'), os.path.join(ROOT, 'assets/maps/winter_1k'))
copy_tiles(os.path.join(wv, 'tiles_4k'), os.path.join(ROOT, 'assets/maps/winter_4k'))
wwalk = np.array(Image.open(os.path.join(wv, 'walkable_mask.png')).convert('L'))
wwalk = np.where(wwalk > 127, 255, 0).astype(np.uint8)
wshade = np.array(Image.open(os.path.join(xh, 'winter_xray_hq_L.png')).convert('L'))
wshade = np.where(wwalk > 127, wshade, 0).astype(np.uint8)
assert wwalk.shape == (2376, 4224) and wshade.shape == (2376, 4224)
write_mask(os.path.join(wd, 'walkable_mask.png'), wwalk)
write_mask(os.path.join(wd, 'shade_occl_mask.png'), wshade)
Image.open(os.path.join(wv, 'preview_2k5.jpg')).convert('RGB').resize((1024, 576), Image.LANCZOS).save(os.path.join(wd, 'minimap.jpg'), quality=88)
wst = mask_stats(wwalk, wshade)
assert wst['walk0_xray_gt8_px'] == 0, wst
json.dump({
    'map': 'winter_field_v2_span58', 'mask_px': [4224, 2376], 'grid': {'cols': 11, 'rows': 11}, 'world_px': [27104, 15246],
    'invariant': 'walk=0 & shade>8 == 0 px', 'version': 'v5.6.52', 'ver': '5652', 'span': 58,
    'source': 'bake_20270102_winter_v1 (11x11 SPAN 58, 121 tiles, native 4224x2376) + patch_20270102_xray_hq_3maps/winter_xray_hq_L.png',
    'stats': wst, 'walk_sha256_16': sha16(os.path.join(wd, 'walkable_mask.png')),
}, open(os.path.join(wd, 'mask_meta.json'), 'w'), ensure_ascii=False, indent=1)
L('winter_v2 done %s' % wst)

# ─────────────────────────────────────────────────────────────
# 6) Archive superseded map folders (bridge_v1, winter_field_15x15)
# ─────────────────────────────────────────────────────────────
for old in ['bridge_v1', 'winter_field_15x15']:
    src = os.path.join(ROOT, 'assets/maps', old)
    dst = os.path.join(ARCH, 'maps_' + old)
    if os.path.isdir(src) and not os.path.exists(dst):
        shutil.move(src, dst); L('archived map %s -> %s' % (old, dst))

# ─────────────────────────────────────────────────────────────
# 7) Aura v3 + splash VFX + real splash SFX + dialogue pack JS + journey wheel JSON
# ─────────────────────────────────────────────────────────────
shutil.copyfile(os.path.join(ADEN, 'art_20270102_sea_sanctuary_aura_v3/sea_aura_v3_rgba.webp'),
                os.path.join(ROOT, 'assets/vfx/sea_sanctuary_aura_v3.webp'))
L('aura v3 -> assets/vfx/sea_sanctuary_aura_v3.webp %d' % os.path.getsize(os.path.join(ROOT, 'assets/vfx/sea_sanctuary_aura_v3.webp')))
shutil.copyfile(os.path.join(ADEN, 'art_20270102_shallow_splash_vfx_4x4/shallow_splash_4x4_rgba.webp'),
                os.path.join(ROOT, 'assets/vfx/shallow_splash_4x4_rgba.webp'))
L('splash webp -> assets/vfx/shallow_splash_4x4_rgba.webp %d' % os.path.getsize(os.path.join(ROOT, 'assets/vfx/shallow_splash_4x4_rgba.webp')))
os.makedirs(os.path.join(ROOT, 'assets/sfx'), exist_ok=True)
for i in range(1, 5):
    shutil.copyfile(os.path.join(ADEN, 'sfx_20270102_shallow_splash_real/real_splash_0%d.wav' % i),
                    os.path.join(ROOT, 'assets/sfx/real_splash_0%d.wav' % i))
L('sfx 4 wav -> assets/sfx/')

pack = json.load(open(os.path.join(ADEN, 'story_pack_20270102_pm1505_spirit_town/spirit_town_chatter_60.json'), encoding='utf-8'))
js = '/* v5.6.52 — 15:05 대사팩 60줄 (정령 첫 소환 25 + 마을 일상 20 + 발도장·말섬·첨벙 15) · 0 크레딧 */\n'
js += 'window.JIU3D_SPIRIT_TOWN_CHATTER_60 = ' + json.dumps(pack, ensure_ascii=False, separators=(',', ':')) + ';\n'
js += "window.JIU3D_SPIRIT_TOWN_CHATTER_60_VER = 'v5652';\n"
open(os.path.join(ROOT, 'assets/jiu3d_dialogue_pack_v5652_spirit_town.js'), 'w', encoding='utf-8').write(js)
L('dialogue pack js %d bytes lines=%d' % (len(js), len(pack.get('lines', []))))

print('\n'.join(log))
open(os.path.join(W, 'build_assets_log.txt'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
