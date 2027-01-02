#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.53 — bridge env_alive mask v4 (clean, geometry-derived; replaces blocky v3 colour-heuristic mask)."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
ART = '/workspace/work/aden-idle-rpg/art_20270102_new_endless_bridge_2d/new_endless_bridge_master.png'
W, H = 1024, 576
NW, NH = 1344, 756  # native art coords used by art metrics

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

wm = Image.open(os.path.join(ROOT, 'assets/maps/bridge_v2/walkable_mask.png')).convert('L').resize((W, H), Image.LANCZOS)
w = np.array(wm).astype(np.float32) / 255.0          # 0..1 walkable weight
D = w > 0.5
d = distance_transform_edt(~D).astype(np.float32)     # distance (px @1024) from walkable region, 0 inside

# focal sea weight: only water adjacent to the bridge (avoid painting far ruins / tower crown)
fade = ss(0.6, 2.4, d) * (1.0 - ss(30.0, 56.0, d))
water = (1.0 - w) * fade

# exclude the north tower body + plaza north balcony from water
sx, sy = W / NW, H / NH
cx, cy, rx, ry = 670 * sx, 387 * sy, 202 * sx, 209 * sy
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
tower_box = (xx > 596 * sx) & (xx < 744 * sx) & (yy < 168 * sy)
balc = (yy < cy) & (((xx - cx) / (rx + 10 * sx)) ** 2 + ((yy - cy) / (ry + 10 * sy)) ** 2 < 1.0)
excl = tower_box | balc
excl_f = gaussian_filter(excl.astype(np.float32), 2.0)
water = water * (1.0 - np.clip(excl_f * 1.6, 0, 1))
water = gaussian_filter(water, 0.8)
water = np.clip(water, 0, 1)

# shore (foam) ring hugging the walkable deck/plaza edge on the sea side
shore = np.exp(-((d - 2.6) / 2.8) ** 2).astype(np.float32)
shore = shore * (1.0 - w) * (1.0 - np.clip(excl_f * 1.6, 0, 1))
shore = gaussian_filter(shore, 0.6)
shore = np.clip(shore, 0, 1)

# fire: 6 amber braziers (art metrics native coords)
amber = [(453, 279), (889, 278), (1223, 279), (449, 446), (893, 447), (1230, 445)]
fire = np.zeros((H, W), np.float32)
for (fx, fy) in amber:
    px, py = fx * sx, fy * sy
    r2 = ((xx - px) ** 2 + (yy - py) ** 2) / (3.4 ** 2)
    fire = np.maximum(fire, np.exp(-r2))
fire = np.clip(fire, 0, 1)

area = np.zeros((H, W), np.float32)
out = np.zeros((H, W, 4), np.uint8)
out[:, :, 0] = np.round(water * 255).astype(np.uint8)
out[:, :, 1] = np.round(shore * 255).astype(np.uint8)
out[:, :, 2] = np.round(fire * 255).astype(np.uint8)
out[:, :, 3] = np.round(area * 255).astype(np.uint8)
img = Image.fromarray(out, 'RGBA')
img.save(os.path.join(ROOT, 'assets/env_alive/bridge_env_v4.png'), optimize=True)
print('saved bridge_env_v4.png', img.size, 'water%%=%.2f shore>8%%=%.2f fire>8%%=%.2f' % ((out[:, :, 0] > 0).mean() * 100, (out[:, :, 1] > 8).mean() * 100, (out[:, :, 2] > 8).mean() * 100))

# preview over art (simulate additive teal glow)
art = Image.open(ART).convert('RGB').resize((W, H), Image.LANCZOS)
a = np.array(art).astype(np.float32)
glow = water[:, :, None] * np.array([0.25, 0.65, 0.72]) * 0.55 + shore[:, :, None] * np.array([0.8, 0.95, 1.0]) * 0.35 + fire[:, :, None] * np.array([1.0, 0.6, 0.24]) * 0.5
prev = np.clip(a + glow * 255, 0, 255).astype(np.uint8)
Image.fromarray(prev).save('env_v4_preview.jpg', quality=88)
# channels view
ch = np.zeros((H, W, 3), np.uint8); ch[:, :, 0] = out[:, :, 0]; ch[:, :, 1] = out[:, :, 1]; ch[:, :, 2] = out[:, :, 2]
Image.fromarray(ch).save('env_v4_channels.png')
