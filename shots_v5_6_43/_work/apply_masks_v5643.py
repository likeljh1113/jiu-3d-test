#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 — island_v2 AFTER 마스크 실투입 + continent 캠프/등대 좌표 교정 + highway 서단 석교 병목 개통."""
import json, os, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
AUD = '/workspace/work/aden-idle-rpg/audit_20270101_island_road_nav'
RES = {}

# ── 1) island_v2: audit AFTER 마스크 실투입 ──────────────────────────────
IM = ROOT + '/assets/maps/island_v2'
shutil.copyfile(f'{AUD}/walkable_mask_after.png', f'{IM}/walkable_mask.png')
shutil.copyfile(f'{AUD}/shade_occl_mask_after.png', f'{IM}/shade_occl_mask.png')
w = np.array(Image.open(f'{IM}/walkable_mask.png')) > 127
s = np.array(Image.open(f'{IM}/shade_occl_mask.png'))
lab, n = ndi.label(w, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
meta = json.load(open(f'{IM}/mask_meta.json'))
meta['version'] = 'v5.6.43'
meta['ver'] = '5643'
meta['v5643'] = {
    'source': 'audit_20270101_island_road_nav walkable_mask_after.png + shade_occl_mask_after.png (v5.6.43 실투입)',
    'walk_fraction': round(float(w.mean()), 5), 'invariant_overlap': int(((~w) & (s > 8)).sum()),
    'walk4_components': int(n),
}
json.dump(meta, open(f'{IM}/mask_meta.json', 'w'), ensure_ascii=False, indent=1)
RES['island'] = meta['v5643']

# ── 2) continent_v5621.js 캠프 교정 + 등대탐 좌표 스냅 ─────────────────────
CP = ROOT + '/assets/jiu3d_continent_v5621.js'
src = open(CP).read()
head, body = src.split('window.JIU_CONTINENT =', 1)
rest = body.strip()
tail_semi = rest.endswith(';')
if tail_semi: rest = rest[:-1]
CONT = json.loads(rest)

corr = json.load(open(f'{AUD}/camp_spawn_corrected.json'))
moved = 0
for z in CONT['maps']['island']['zones']:
    c = corr['zones'].get(z['id'])
    if not c: continue
    for i, camp in enumerate(z.get('camps', [])):
        cc = next((x for x in c['camps'] if x['camp'] == i), None)
        if cc and cc.get('uv'):
            if abs(camp['u'] - cc['uv'][0]) > 1e-4 or abs(camp['v'] - cc['uv'][1]) > 1e-4:
                moved += 1
            camp['u'] = round(float(cc['uv'][0]), 5); camp['v'] = round(float(cc['uv'][1]), 5)
RES['camps_moved'] = moved

bz = next(z for z in CONT['maps']['bridge']['zones'] if z['id'] == 'br_plaza')
# 등대탑 밑동/계단 = walk=0 → 광장 안전 평지로 스냅 (등대 여정 목표점 포함)
for i, a in enumerate(bz['anchors']):
    if abs(a[0] - 0.5) < 1e-6 and abs(a[1] - 0.56) < 1e-6:
        bz['anchors'][i] = [0.46, 0.56]
for c in bz['camps']:
    if abs(c['u'] - 0.5) < 1e-6 and abs(c['v'] - 0.56) < 1e-6:
        c['u'], c['v'] = 0.46, 0.56
for b in CONT['maps']['bridge'].get('bosses', []):
    if b['kind'] == 'lighthouse_keeper':
        b['u'], b['v'] = 0.5, 0.65
RES['bridge_plaza'] = {'anchors': bz['anchors'], 'camps': bz['camps'], 'boss': CONT['maps']['bridge']['bosses']}

newbody = json.dumps(CONT, ensure_ascii=False, separators=(',', ':'))
open(CP, 'w').write(head + 'window.JIU_CONTINENT =' + newbody + (';' if tail_semi else '') + '\n')
RES['continent_bytes'] = os.path.getsize(CP)

# ── 3) highway(gateway_v4) 서단 석교 병목 개통 ─────────────────────────────
GW = ROOT + '/assets/maps/gateway_v4'
gw = np.array(Image.open(f'{GW}/walkable_mask.png')).copy()
gs = np.array(Image.open(f'{GW}/shade_occl_mask.png'))
rows = np.where(gw[:, 100] > 127)[0]
lo, hi = int(rows.min()), int(rows.max())
filled = 0
for x in range(330, 470):
    for y in range(lo, hi + 1):
        if gw[y, x] > 127: continue
        # 좌우 양쪽(340 / 460)에서 밴드가 열려 있으면 그 행을 채운다
        if gw[y, 338] > 127 and gw[y, 462] > 127:
            gw[y, x] = 255; filled += 1
gs[gw < 128] = 0
Image.fromarray(gw).save(f'{GW}/walkable_mask.png')
Image.fromarray(gs).save(f'{GW}/shade_occl_mask.png')
gm = json.load(open(f'{GW}/mask_meta.json'))
gm['version'] = 'v5.6.43'; gm['ver'] = '5643'
gm['v5643'] = {'pinch_rows': [lo, hi], 'filled_px': filled, 'note': '서단 석교 입구 기둥 병목(54px) → 상판 밴드 전폭 개통'}
json.dump(gm, open(f'{GW}/mask_meta.json', 'w'), ensure_ascii=False, indent=1)
RES['gateway'] = gm['v5643']
print(json.dumps(RES, ensure_ascii=False, indent=1))
json.dump(RES, open(os.path.dirname(os.path.abspath(__file__)) + '/apply_masks_v5643.json', 'w'), ensure_ascii=False, indent=1)
