#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 env_alive masks rebuilt from the NEW 2.5K minimaps (classifyMini replica · 0 credits)."""
import os, json
import numpy as np
from PIL import Image

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = os.path.join(ROOT, 'assets/env_alive')
W = os.path.join(ROOT, 'shots_v5_6_52/_work')

PARAMS = {
    'bridge':        ('bridge_env_v3.png',        'assets/maps/bridge_v2/minimap.jpg',  dict(br=12, gr=4, bgAbs=45, vmin=45, smin=30)),
    'cherry_path':   ('cherry_path_env_v3.png',   'assets/maps/cherry_v3/minimap.jpg',  dict(br=22, gr=10, bgAbs=60, vmin=50, smin=45)),
    'fairy_forest':  ('fairy_forest_env_v3.png',  'assets/maps/fairy_v2/minimap.jpg',   dict(br=12, gr=4, bgAbs=40, vmin=45, smin=30)),
    'winter_field':  ('winter_field_env_v3.png',  'assets/maps/winter_v2/minimap.jpg',  dict(br=12, gr=4, bgAbs=40, vmin=45, smin=30)),
}

def classify(key, img, p):
    img = img.convert('RGB'); Wd, Hd = img.size
    d = np.array(img).astype(np.int32)
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1) * 255, 0)
    water = (b - r >= p['br']) & (g - r >= p['gr']) & (np.abs(b - g) <= p['bgAbs']) & (mx >= p['vmin']) & (s >= p['smin'])
    # v5.6.52: cherry/fairy 물 = 실제 얕은 물 splash 마스크(정확) · winter = 빙결 호수 → 파도 0
    if key in ('cherry_path', 'fairy_forest'):
        sp = Image.open(os.path.join(ROOT, 'assets/maps/%s/splash_mask.png' % ('cherry_v3' if key == 'cherry_path' else 'fairy_v2'))).convert('L').resize((Wd, Hd), Image.LANCZOS)
        water = np.array(sp) > 127
    if key == 'winter_field':
        water = np.zeros_like(water)
    fire = (r >= 205) & (g >= 120) & (r - b >= 95) & (g - b >= 45) & (r - g >= 15)
    area = np.zeros((Hd, Wd), np.uint8)
    if key == 'cherry_path':
        area[(r >= 135) & (r - g >= 22) & (r >= b + 3) & (b - g >= 0) & (r <= 235)] = 200
    if key == 'fairy_forest':
        area[(g - r >= 6) & (g - b >= 18) & (g >= 55) & (r < 160)] = 200
    wm = water.astype(np.uint8) * 255
    # erosion x3 (4-neighbour min)
    ero = wm.copy()
    for _ in range(3):
        e = ero.copy()
        e[1:, :] = np.minimum(e[1:, :], ero[:-1, :]); e[:-1, :] = np.minimum(e[:-1, :], ero[1:, :])
        e[:, 1:] = np.minimum(e[:, 1:], ero[:, :-1]); e[:, :-1] = np.minimum(e[:, :-1], ero[:, 1:])
        ero = e
    shore = np.where(wm > 0, wm - ero, 0).astype(np.uint8)
    heat = fire.astype(np.float32); heat2 = np.zeros_like(heat)
    for _ in range(2):
        acc = np.zeros_like(heat); cnt = np.zeros_like(heat)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                ys = slice(max(0, dy), Hd + min(0, dy)); xs = slice(max(0, dx), Wd + min(0, dx))
                yd = slice(max(0, -dy), Hd + min(0, -dy)); xd = slice(max(0, -dx), Wd + min(0, -dx))
                acc[yd, xd] += heat[ys, xs]; cnt[yd, xd] += 1
        heat = np.minimum(1.0, acc / cnt * 5.5)
    out = np.zeros((Hd, Wd, 4), np.uint8)
    out[:, :, 0] = wm; out[:, :, 1] = shore; out[:, :, 2] = np.round(heat * 255).astype(np.uint8); out[:, :, 3] = area
    return out, float(water.mean() * 100), float(fire.mean() * 100), float((area > 0).mean() * 100)

log = []
for key, (fname, mini, p) in PARAMS.items():
    img = Image.open(os.path.join(ROOT, mini)).convert('RGB')
    out, wp, fp, ap = classify(key, img, p)
    Image.fromarray(out, 'RGBA').save(os.path.join(OUT, fname), optimize=True)
    log.append('%s -> %s %dx%d water=%.2f%% fire=%.2f%% area=%.2f%%' % (key, fname, out.shape[1], out.shape[0], wp, fp, ap))

# winter snow mask (R=alive, sampled 512 wide)
wm = Image.open(os.path.join(ROOT, 'assets/maps/winter_v2/walkable_mask.png')).convert('L').resize((512, 288), Image.NEAREST)
a = (np.array(wm) > 127)
snow = np.zeros((288, 512, 4), np.uint8); snow[:, :, 0] = np.where(a, 255, 0); snow[:, :, 3] = 255
Image.fromarray(snow, 'RGBA').save(os.path.join(OUT, 'winter_field_snow_v2.png'), optimize=True)
log.append('winter snow -> winter_field_snow_v2.png 512x288 alive=%.1f%%' % (a.mean() * 100))
open(os.path.join(W, 'build_env_log.txt'), 'w').write('\n'.join(log) + '\n')
print('\n'.join(log))
