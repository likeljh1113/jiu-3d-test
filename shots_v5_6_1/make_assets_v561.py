#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.1 신규 자산 로컬 생성 (0 크레딧 · images 0 · Tripo 0)
  1) 가렌트 초상화 400×400 WebP — garent_v2_apose_735.png 얼굴 크롭 (배경 #CACACA → 딥 슬레이트 비네트)
  2) 가렌트 HD baseColor 2048 WebP — downloads/tripo_h35_hero_garent/garent_h35_20k_rigged.glb (4K → 2048 q84) + hd/manifest.json 갱신
"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image, ImageFilter
from collections import deque

ROOT = '/workspace'
GH = f'{ROOT}/work/jiu-3d-test-ghpages'
SRC_PNG = f'{ROOT}/work/aden-idle-rpg/art_20261229_hero_garent_v2/garent_v2_apose_735.png'


def make_portrait():
    src = Image.open(SRC_PNG).convert('RGB')
    box = (287, 30, 587, 330)   # 300×300 — 정수리(73) ~ 턱(210) + 흉갑·견갑 상단
    crop = src.crop(box)
    w, h = crop.size
    a = np.asarray(crop).astype(np.int32)
    # 1) 테두리 연결 근접-회색(#CACACA)만 배경 마스크 (내부 금속 하이라이트 보존)
    d = np.sqrt(((a - np.array([202, 202, 202])) ** 2).sum(axis=2))
    cand = d <= 26
    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if cand[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if cand[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and cand[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; q.append((ny, nx))
    # 2) 회색 안티에일리어싱 테두리 1px 확장 제거 후 소프트 엣지 → 딥 슬레이트 비네트 합성
    bgim = Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    bgf = bgim.filter(ImageFilter.GaussianBlur(0.8))
    alpha = 1.0 - np.asarray(bgf).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.40
    r = np.sqrt(((xx - cx) / (w * 0.62)) ** 2 + ((yy - cy) / (h * 0.62)) ** 2)
    r = np.clip(r, 0, 1.3)
    # center #2e343d → edge #0d1015
    c0 = np.array([46, 52, 61], np.float32); c1 = np.array([13, 16, 21], np.float32)
    t = np.clip(r / 1.15, 0, 1)[..., None] ** 1.25
    grad = c0 * (1 - t) + c1 * t
    # 옅은 붉은 틴트(영웅 크림슨) 중심 아래로 아주 약하게
    tint = np.clip(1 - r, 0, 1)[..., None] * np.array([18, 2, 4], np.float32)
    grad = np.clip(grad + tint, 0, 255)
    out = a.astype(np.float32) * alpha[..., None] + grad * (1 - alpha[..., None])
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((400, 400), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=2))
    dst = f'{GH}/assets/portraits/garent.webp'
    im.save(dst, 'WEBP', quality=90, method=6)
    print('portrait', dst, os.path.getsize(dst), im.size)
    return dict(file='assets/portraits/garent.webp', size=[400, 400], bytes=os.path.getsize(dst), crop=list(box), src=SRC_PNG)


def glb_json(path):
    d = open(path, 'rb').read(); off = 12; j = None; binc = b''
    while off < len(d):
        clen, ctype = struct.unpack('<I4s', d[off:off + 8]); off += 8
        chunk = d[off:off + clen]; off += clen
        if ctype == b'JSON': j = json.loads(chunk)
        elif ctype == b'BIN\x00': binc = chunk
    return j, binc


def make_garent_hd():
    j, binc = glb_json(f'{ROOT}/downloads/tripo_h35_hero_garent/garent_h35_20k_rigged.glb')
    # baseColor image = material pbrMetallicRoughness.baseColorTexture.source
    mat = j['materials'][0]
    ti = mat['pbrMetallicRoughness']['baseColorTexture']['index']
    img_i = j['textures'][ti]['source']
    img = j['images'][img_i]
    bv = j['bufferViews'][img['bufferView']]
    raw = binc[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    print('garent src basecolor', im.size, len(raw), img.get('name'))
    if im.size != (2048, 2048):
        im = im.resize((2048, 2048), Image.LANCZOS)
    dst = f'{GH}/assets/hd/garent_basecolor_hd.webp'
    im.save(dst, 'WEBP', quality=84, method=6)
    b = os.path.getsize(dst)
    print('hd', dst, b)
    # hd manifest 갱신
    mp = f'{GH}/assets/hd/manifest.json'
    m = json.load(open(mp, encoding='utf-8'))
    m['chars']['garent'] = {'file': 'garent_basecolor_hd.webp', 'w': 2048, 'h': 2048, 'bytes': b, 'src': 'garent_h35_20k_rigged.glb'}
    tot = 0
    for k, v in m['chars'].items():
        if not os.path.exists(f'{GH}/assets/hd/{v["file"]}'):
            continue
        v['bytes'] = os.path.getsize(f'{GH}/assets/hd/{v["file"]}')
        tot += v['bytes']
    m['totalBytes'] = tot
    json.dump(m, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('hd manifest updated: chars', len(m['chars']), 'totalBytes', tot)
    return dict(file='assets/hd/garent_basecolor_hd.webp', size=[2048, 2048], bytes=b)


if __name__ == '__main__':
    info = {'portrait': make_portrait(), 'hd': make_garent_hd()}
    json.dump(info, open(f'{GH}/shots_v5_6_1/assets_v561.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
