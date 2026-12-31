#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.23 세이렌 맨손 신규 GLB HD baseColor 2048 webp 추출 (raw 4096 → 2048 q84) + assets/hd/manifest.json 갱신 (0 크레딧)"""
import os, io, json, importlib.util
from PIL import Image
ROOT = '/workspace/work/jiu-3d-test-ghpages'
spec = importlib.util.spec_from_file_location('opt', '/workspace/work/jiu-3d-test/tools/optimize_h35_webp.py')
opt = importlib.util.module_from_spec(spec); spec.loader.exec_module(opt)
k = 'seiren'
src = '/workspace/work/aden-idle-rpg/tripo_20261231_batch_8/raw/seiren_barehand_h35_20k_rigged.glb'
man = json.load(open(f'{ROOT}/assets/hd/manifest.json'))
j, binc = opt.load_glb(src)
base_idx = None
for ii, img in enumerate(j.get('images', [])):
    if opt.image_role(j, ii) == 'base':
        base_idx = ii; break
img_rec = j['images'][base_idx]
bv = j['bufferViews'][img_rec['bufferView']]
o = bv.get('byteOffset', 0)
raw = binc[o:o + bv['byteLength']]
im = Image.open(io.BytesIO(raw)).convert('RGB')
src_sz = im.size
im = im.resize((2048, 2048), Image.LANCZOS)
out = f'{ROOT}/assets/hd/{k}_basecolor_hd.webp'
im.save(out, 'WEBP', quality=84, method=5)
b = os.path.getsize(out)
man['chars'][k] = {'file': f'{k}_basecolor_hd.webp', 'w': 2048, 'h': 2048, 'bytes': b, 'src': 'seiren_barehand_h35_20k_rigged.glb'}
man['version'] = 'v5.6.23'
man['note'] = 'closeup 전용 지연 로드 HD baseColor (downloads/*_h35_20k_rigged.glb 4096 → 2048 WebP q84, 0크레딧) · v5.6.23 세이렌 맨손(barehand) 신규 GLB 원본으로 교체'
man['totalBytes'] = sum(v.get('bytes', 0) for v in man['chars'].values())
json.dump(man, open(f'{ROOT}/assets/hd/manifest.json', 'w'), ensure_ascii=False, indent=1)
print(k, 'src', src_sz, '->2048', b, 'totalBytes', man['totalBytes'], 'chars', len(man['chars']))
