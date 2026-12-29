#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.7 — 29종 통일 초상화 검수 보드 (전/후 대조 + AFTER 그리드)
  · portraits_29_unified_board.png : 키별 [BEFORE(기존 2D/혼합 140px) | AFTER(3D 스튜디오 200px)] 대조 5쌍 × 6행
  · portraits_29_after_grid.png    : AFTER 29종 220px 6열 그리드 (한눈 검수)
"""
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_7'
KS = ['assassin_common_f', 'assassin_rare_f', 'assassin_uncommon_m', 'bea', 'bella', 'elin', 'garent', 'jade',
      'kaien', 'karina', 'kartoon', 'lancer_common_m', 'lancer_rare_m', 'lancer_uncommon_f', 'magic03_m',
      'magic04_f', 'magic05_m_mage', 'magic06_f_mage', 'morgana', 'normal01_m', 'normal02_f', 'rare01_m_lord',
      'rare02_f_lord', 'rowen', 'seiren', 'serena', 'sword_saint_v4', 'yurian', 'yurina']


def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()


def fit(im, s):
    im = im.convert('RGBA')
    bg = Image.new('RGBA', (s, s), (13, 15, 20, 255))
    k = min(s / im.width, s / im.height)
    r = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    bg.alpha_composite(r, ((s - r.width) // 2, (s - r.height) // 2))
    return bg.convert('RGB')


def main():
    f = font(15); fb = font(13)
    # ── 전/후 대조 보드 ──
    B, A, PAD, LAB = 140, 200, 6, 22
    cols = 5
    rows = (len(KS) + cols - 1) // cols
    cw, ch = B + PAD + A, A + LAB
    W = cols * (cw + PAD) + PAD
    H = rows * ch + PAD * 2 + 26
    board = Image.new('RGB', (W, H), (10, 12, 16))
    d = ImageDraw.Draw(board)
    d.text((PAD, 6), 'JIU ONLINE 3D v5.6.7 — 29 portraits unified (BEFORE 2D/mixed -> AFTER real 3D GLB studio)', fill=(242, 206, 110), font=f)
    for i, k in enumerate(KS):
        x = PAD + (i % cols) * (cw + PAD)
        y = 26 + PAD + (i // cols) * ch
        bef = Image.open(f'{OUT}/backup_portraits/{k}.webp')
        aft = Image.open(f'{ROOT}/assets/portraits/{k}.webp')
        board.paste(fit(bef, B), (x, y))
        board.paste(fit(aft, A), (x + B + PAD, y))
        d.text((x + 2, y + A + 3), k, fill=(225, 230, 235), font=fb)
        d.text((x + B + PAD + 2, y + A + 3), 'AFTER 3D', fill=(143, 245, 214), font=fb)
    board.save(f'{OUT}/portraits_29_unified_board.png')
    print('unified board', board.size)

    # ── AFTER 그리드 ──
    S, lab = 220, 20
    cols = 6
    rows = (len(KS) + cols - 1) // cols
    g = Image.new('RGB', (cols * S, rows * (S + lab)), (10, 12, 16))
    dg = ImageDraw.Draw(g)
    for i, k in enumerate(KS):
        im = Image.open(f'{ROOT}/assets/portraits/{k}.webp').resize((S, S), Image.LANCZOS)
        x = (i % cols) * S; y = (i // cols) * (S + lab)
        g.paste(im, (x, y)); dg.text((x + 4, y + S + 2), k, fill=(225, 230, 235), font=fb)
    g.save(f'{OUT}/portraits_29_after_grid.png')
    print('after grid', g.size)


if __name__ == '__main__':
    main()
