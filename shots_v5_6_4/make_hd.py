#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""6종 HD baseColor 2048 webp 추출 (rigged 4096 → 2048 q84) + assets/hd/manifest.json 갱신 (0 크레딧)"""
import sys, os, io, json, importlib.util
from PIL import Image
ROOT = '/workspace/work/jiu-3d-test-ghpages'
DL = '/workspace/downloads/tripo_h35_batch3_lancer_assassin_6'
spec = importlib.util.spec_from_file_location('opt', '/workspace/work/jiu-3d-test/tools/optimize_h35_webp.py')
opt = importlib.util.module_from_spec(spec); spec.loader.exec_module(opt)
KEYS = ['lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f']
man = json.load(open(f'{ROOT}/assets/hd/manifest.json'))
for k in KEYS:
    src = f'{DL}/{k}_h35_20k_rigged.glb'
    j, binc = opt.load_glb(src)
    base_idx = None
    for ii, img in enumerate(j.get('images', [])):
        if opt.image_role(j, ii) == 'base':
            base_idx = ii; break
    if base_idx is None:
        print('no base', k); continue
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
    man['chars'][k] = {'file': f'{k}_basecolor_hd.webp', 'w': 2048, 'h': 2048, 'bytes': b, 'src': f'{k}_h35_20k_rigged.glb'}
    print(k, 'src', src_sz, '->2048', b)
man['version'] = 'v5.6.4'
man['note'] = 'closeup 전용 지연 로드 HD baseColor (downloads/*_h35_20k_rigged.glb 4096 → 2048 WebP q84, 0크레딧) · v5.6.4 신규 창병·쌍단검 6종 추가'
man['totalBytes'] = sum(v.get('bytes', 0) for v in man['chars'].values())
json.dump(man, open(f'{ROOT}/assets/hd/manifest.json', 'w'), ensure_ascii=False, indent=1)
print('totalBytes', man['totalBytes'], 'chars', len(man['chars']))
