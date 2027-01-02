#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.53 — bridge_v2 X-ray HQ silhouette (shade_occl_mask) : plaza balustrade arcs + rim/railing braziers.
   Invariant: walk=0 ∩ >8 == 0 px · feather σ2.5px · values 0..255."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
ART = '/workspace/work/aden-idle-rpg/art_20270102_new_endless_bridge_2d/new_endless_bridge_master.png'
MW, MH = 4224, 2376
NW, NH = 1344, 756
sx, sy = MW / NW, MH / NH

yy, xx = np.mgrid[0:MH, 0:MW].astype(np.float32)
x = xx / sx; y = yy / sy   # native art coords

cx, cy, rx, ry = 670.0, 387.0, 202.0, 209.0
dx = (x - cx) / rx; dy = (y - cy) / ry
rn = np.sqrt(dx * dx + dy * dy)
ang = np.degrees(np.arctan2(dy, dx))   # 0=east, 90=south (y down), -90=north
def arc(a0, a1):
    return ((ang >= a0) & (ang <= a1))
ring = (rn >= 0.845) & (rn <= 0.995) & (arc(-155, -25) | arc(25, 155))
# rim cyan braziers + railing braziers (amber + cyan)
pts = [(525, 226), (817, 226), (523, 455), (819, 455),
       (453, 279), (889, 278), (1223, 279), (449, 446), (893, 447), (1230, 445),
       (119, 278), (113, 445)]
blobs = np.zeros((MH, MW), bool)
for (px, py) in pts:
    ell = (((x - px) / 13.0) ** 2 + ((y - py) / 11.0) ** 2) <= 1.0
    blobs |= ell
binm = (ring | blobs).astype(np.float32)

# clamp to walkable
wm = Image.open(os.path.join(ROOT, 'assets/maps/bridge_v2/walkable_mask.png')).convert('L')
w = (np.array(wm) > 127)
binm = binm * w
# feather σ=2.5px(mask px)
f = gaussian_filter(binm, 2.5)
f = np.clip(f * 255.0 * 1.0, 0, 255)
# boost core to 255 where binary core (erode-ish): max(f, 255*binm)? keep soft halo: core=255 inside where original binm
out = np.maximum(f * (f > 1.0), 0.0)
out = np.where(out < 1, 0, out)
out = np.round(out).astype(np.uint8)
out[~w] = 0
out[out <= 8] = 0
img = Image.fromarray(out, 'L')
img.save(os.path.join(ROOT, 'assets/maps/bridge_v2/shade_occl_mask.png'), optimize=True)
a = out
print('saved shade_occl_mask.png', img.size, 'core>200=%d' % int((a > 200).sum()), 'hq>8=%d (%.2f%%)' % (int((a > 8).sum()), (a > 8).mean() * 100), 'walk0&>8=%d' % int(((a > 8) & ~w).sum()), 'max', int(a.max()))

# preview overlay
art = Image.open(ART).convert('RGB').resize((MW, MH), Image.LANCZOS)
ov = np.array(art).astype(np.float32)
tint = np.array([180, 120, 255], np.float32)
alpha = (a.astype(np.float32) / 255.0)[:, :, None] * 0.55
ov = ov * (1 - alpha) + tint * alpha
Image.fromarray(ov.astype(np.uint8)).resize((1344, 756), Image.LANCZOS).save('bridge_xray_overlay.jpg', quality=88)
