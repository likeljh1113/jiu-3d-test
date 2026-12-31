#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.28 — 히든 3인방 VFX 자산 준비 (0 크레딧 · 로컬 가공만)
   입력(아트 핸드오프 산출물) → work/jiu-3d-test-ghpages/assets/vfx/ 로 복사/가공:
     ① seiren_flipbook_v3.webp · karina_flipbook_v3.webp · sword_saint_flipbook_v3.webp  (4×4 = 16f · 1024² RGB · 무손실)
     ② seiren_fissure_blackpurple.webp · karina_fissure_emerald.webp · sword_saint_fissure_gold.webp  (원본 RGB — 참조용 복사)
     ③ *_a.webp  (엔진용 RGBA 지면 균열 — 알파 = 휘도 램프 ∪ 실루엣 fill-holes; 심연 틈까지 불투명)
     ④ seiren_ink_edge.png · karina_ink_edge.png · sword_saint_ink_edge.png  (알파 키잉 순흑 잉크 외곽 1024² RGBA · #050208)
     ⑤ karina_rune_glyphs.png  (에메랄드 균열 데칼의 원형 룬 띠에서 극좌표 언랩으로 잘라낸 룬 글리프 9개 스트립 68×32 × 9)
"""
import os, json
import numpy as np
from PIL import Image
from scipy.ndimage import label, binary_fill_holes, binary_dilation

WS = '/workspace'
ART = f'{WS}/work/aden-idle-rpg'
VFX = f'{WS}/work/jiu-3d-test-ghpages/assets/vfx'
OUT = f'{WS}/work/jiu-3d-test-ghpages/shots_v5_6_28'
os.makedirs(VFX, exist_ok=True)
os.makedirs(f'{OUT}/raw', exist_ok=True)
report = {'files': {}, 'ink': {}, 'fissure': {}, 'runes': {}}


def save_info(path, extra=None):
    im = Image.open(path)
    d = {'bytes': os.path.getsize(path), 'size': list(im.size), 'mode': im.mode}
    if extra: d.update(extra)
    report['files'][os.path.basename(path)] = d
    print(os.path.basename(path), d)


# ── ① 플립북 3종 (무손실 그대로 복사) ─────────────────────────────────────
SRC = {
    'seiren': f'{ART}/art_20261231_seiren_flipbook_v3',
    'karina': f'{ART}/art_20261231_karina_flipbook_v3',
    'sword_saint': f'{ART}/art_20261231_sword_saint_flipbook_v3',
}
for k, base in SRC.items():
    src = f'{base}/{k}_flipbook_v3.webp'
    dst = f'{VFX}/{k}_flipbook_v3.webp'
    Image.open(src).convert('RGB').save(dst, lossless=True, quality=100, method=6)
    back = np.asarray(Image.open(dst).convert('RGB')); orig = np.asarray(Image.open(src).convert('RGB'))
    same = np.array_equal(back, orig)
    save_info(dst, {'pixel_identical': bool(same)})
    assert same

# ── ② 지면 균열 원본 RGB 복사 ───────────────────────────────────────────
FIS = {
    'seiren': (f'{SRC["seiren"]}/seiren_fissure_blackpurple.webp', 'seiren_fissure_blackpurple.webp', 0.020, 0.090, 1.0),
    'karina': (f'{SRC["karina"]}/karina_fissure_emerald.webp', 'karina_fissure_emerald.webp', 0.020, 0.090, 1.0),
    'sword_saint': (f'{SRC["sword_saint"]}/sword_saint_fissure_gold.webp', 'sword_saint_fissure_gold.webp', 0.050, 0.160, 0.94),
}
for k, (src, name, a0, a1, base_op) in FIS.items():
    rgb = Image.open(src).convert('RGB')
    rgb.save(f'{VFX}/{name}', lossless=True, quality=100, method=6)
    save_info(f'{VFX}/{name}')
    # ③ RGBA 버전 — 알파 = 램프(휘도) ∪ 실루엣 fill-holes(심연 틈까지 불투명)
    arr = np.asarray(rgb).astype(np.float32) / 255.0
    L = arr.max(2)
    ramp = np.clip((L - a0) / max(1e-4, a1 - a0), 0.0, 1.0) * base_op
    m = L > 0.07
    lab, n = label(m, structure=np.ones((3, 3)))
    if n:
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        keep = np.isin(lab, np.where(sizes >= 64)[0])
    else:
        keep = m
    sil = binary_fill_holes(keep)
    alpha = np.maximum(ramp, sil.astype(np.float32) * 0.97)
    # 검성 황금 균열: 어두운 석판(실루엣 안)은 0.97 불투명 → 지면 위에 바위 단면이 그대로 얹힘(보드와 동일 규칙)
    rgba = np.zeros((1024, 1024, 4), np.uint8)
    rgba[..., :3] = np.asarray(rgb)
    rgba[..., 3] = (np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)
    out = f'{VFX}/{k}_fissure_a.webp'
    Image.fromarray(rgba, 'RGBA').save(out, quality=92, method=6, exact=True)
    back = Image.open(out).convert('RGBA')
    ba = np.asarray(back)
    # 픽셀 손실 검증: 알파 평균 오차·RGB 평균 오차
    rgb_err = float(np.abs(ba[..., :3].astype(np.float32) - rgba[..., :3].astype(np.float32))[rgba[..., 3] > 8].mean())
    a_err = float(np.abs(ba[..., 3].astype(np.float32) - rgba[..., 3].astype(np.float32))[rgba[..., 3] > 8].mean())
    save_info(out, {'alpha_cover': round(float((alpha > 0.5).mean()), 3), 'rgb_err_q92': round(rgb_err, 2), 'alpha_err_q92': round(a_err, 2)})
    report['fissure'][k] = {'a0': a0, 'a1': a1, 'base_op': base_op, 'alpha_cover': round(float((alpha > 0.5).mean()), 3)}

# ── ④ 잉크 외곽 시트 (셀 256px 기준 1px 고리 · #050208) ─────────────────
cross = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
for k in ('seiren', 'sword_saint'):
    sheet = Image.open(f'{VFX}/{k}_flipbook_v3.webp').convert('RGB')
    L = (np.asarray(sheet).astype(np.float32) / 255.0).max(2)
    alpha = np.zeros((1024, 1024), np.float32)
    per_frame = []
    for i in range(16):
        r, c = divmod(i, 4)
        cell = L[r * 256:(r + 1) * 256, c * 256:(c + 1) * 256]
        m = cell > 0.06
        lab, n = label(m, structure=np.ones((3, 3)))
        if n:
            sizes = np.bincount(lab.ravel()); sizes[0] = 0
            keep = np.isin(lab, np.where(sizes >= 16)[0])
        else:
            keep = m
        sil = binary_fill_holes(keep)
        dil = binary_dilation(sil, structure=cross, iterations=1)
        ring = (dil & ~sil)
        alpha[r * 256:(r + 1) * 256, c * 256:(c + 1) * 256] = ring.astype(np.float32)
        per_frame.append(int(ring.sum()))
    rgba = np.zeros((1024, 1024, 4), np.uint8)
    rgba[..., 0] = 5; rgba[..., 1] = 2; rgba[..., 2] = 8
    rgba[..., 3] = (alpha * 255 + 0.5).astype(np.uint8)
    out = f'{VFX}/{k}_ink_edge.png'
    Image.fromarray(rgba, 'RGBA').save(out)
    save_info(out, {'ring_px_total': int(alpha.sum()), 'per_frame': per_frame})
    report['ink'][k] = {'ring_px_total': int(alpha.sum()), 'per_frame': per_frame}
# 카리나 ink_edge_sheet.png → 그대로 복사
img = Image.open(f'{SRC["karina"]}/raw/ink_edge_sheet.png').convert('RGBA')
img.save(f'{VFX}/karina_ink_edge.png')
save_info(f'{VFX}/karina_ink_edge.png', {'ring_px_total': int((np.asarray(img)[..., 3] > 0).sum())})
report['ink']['karina'] = {'ring_px_total': int((np.asarray(img)[..., 3] > 0).sum())}

# ── ⑤ 카리나 룬 글리프 9개 (에메랄드 균열 데칼의 원형 룬 띠에서 극좌표 언랩) ──
em = np.asarray(Image.open(f'{SRC["karina"]}/karina_fissure_emerald.webp').convert('RGB')).astype(np.float32) / 255.0
Lm = em.max(2)
cy = cx = 511.5
R0, R1, W0 = 372, 420, 1440
un = np.zeros((R1 - R0, W0), np.float32)
ths = np.arange(W0) / W0 * 2 * np.pi
rs = R0 + np.arange(R1 - R0)
for xi, th in enumerate(ths):
    xs = np.clip(np.round(cx + np.cos(th) * rs).astype(int), 0, 1023)
    ys = np.clip(np.round(cy + np.sin(th) * rs).astype(int), 0, 1023)
    un[:, xi] = Lm[ys, xs]
TW, TH = 56, 30          # 언랩 좌표에서 잘라낼 크기 (각도 56열 × 반지름 30행)
ROW0 = 5                 # r = 377 .. 407 (글리프 띠)
sector = W0 / 7.0
tiles = []
centers = []
for i in range(9):
    sec = i // 2
    off = 58 if i % 2 == 0 else 140
    c0 = int(round(sec * sector + off))
    cols = (np.arange(c0 - TW // 2, c0 + TW // 2)) % W0
    patch = un[ROW0:ROW0 + TH][:, cols]
    a = np.clip((patch - 0.30) / 0.45, 0.0, 1.0) ** 0.9
    tiles.append(a)
    centers.append(c0)
strip = np.zeros((TH, TW * 9, 4), np.uint8)
for i, a in enumerate(tiles):
    strip[:, i * TW:(i + 1) * TW, :3] = 255
    strip[:, i * TW:(i + 1) * TW, 3] = (a * 255 + 0.5).astype(np.uint8)
out = f'{VFX}/karina_rune_glyphs.png'
Image.fromarray(strip, 'RGBA').save(out)
save_info(out, {'tiles': 9, 'tile_wh': [TW, TH], 'col_centers': centers,
                'coverage': [round(float(t.mean()), 3) for t in tiles]})
report['runes'] = {'tiles': 9, 'tile_wh': [TW, TH], 'centers': centers, 'coverage': [round(float(t.mean()), 3) for t in tiles],
                   'unwrap_radius_px': [R0 + ROW0, R0 + ROW0 + TH]}

json.dump(report, open(f'{OUT}/assets_v5628_report.json', 'w'), ensure_ascii=False, indent=1)
print('DONE')
