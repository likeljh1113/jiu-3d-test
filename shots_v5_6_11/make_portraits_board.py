#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.11 동반 보드 — shots_v5_6_11/v5_6_11_portraits_live.png
   2D 초상화 29종 전원 교체 (파일럿 5 + 나머지 24) · 라이브 동료 그리드/미니 상태창 컷 · 3D→2D 비교 · 전 29종 썸네일"""
import json, os, glob
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_11'
BACK = f'{OUT}/backup/portraits_3d'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

P = json.load(open(f'{OUT}/portraits_v5611_report.json', encoding='utf-8'))
L = json.load(open(f'{OUT}/live_v5611_report.json', encoding='utf-8'))
W = 1680; PAD = 24; GAP = 14
H = 1530
img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)


def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st


d.rectangle([0, 0, W, 116], fill=(10, 14, 20))
d.text((PAD, 10), '《JIU ONLINE》 3D · v5.6.11 — 2D 초상화 29종 전원 교체 (파일럿 5 + 나머지 24 · LoL급 2D · 0 크레딧)', font=F(26), fill=GOLD)
d.text((PAD, 48), '3D 헤드샷 29장 → 1024 PNG 원화를 400×400 RGB WebP(q89 · method 6)로 변환해 전수 덮어쓰기 · 원본 3D 29장은 shots_v5_6_11/backup/portraits_3d/ 에 보존 · index.html 초상화 URL 8곳에 ?v=5611 캐시 버스팅', font=F(12), fill=INK)
d.text((PAD, 70), '검증: 29/29 전수 일치 (missing %d · extra %d · bad %d) · 백업 %d장 · 라이브 sha 일치 %d/29 · 라이브 3D 백업과 전부 다름 %d/29'
       % (len(P['checks']['missing']), len(P['checks']['extra']), len(P['checks']['bad_format']), P['checks']['backup_count'], L['assets_summary']['sha_match_new_2d'], L['assets_summary']['diff_from_3d_backup']), font=F(12), fill=TEAL)
d.text((PAD, 92), 'LIVE https://likeljh1113.github.io/jiu-3d-test/ · HTTP %s · LIVEPASS %s (%d/%d) · 배지 %s · 동료 그리드 2D 초상화 %s 로드 · error %s · 404 %s · 이모지 %s · 커밋 %s'
       % (L['http']['status'], L['LIVEPASS'], L['pass'], L['total'], L.get('badge'), L['portraits_live']['roster'], L.get('errN'), L.get('badN'), L.get('emoji'), L.get('commit')), font=F(12), fill=TEAL)

# ① 라이브 동료 그리드 (왼쪽 크게)
d.text((PAD, 126), '① 라이브 — 동료 그리드 11장 전부 2D 초상화 (naturalWidth 400 · 전부 ?v=5611 · A.debugGrant 로 11명 구성 후 #rosterGrid)', font=F(15), fill=GOLD)
img.paste(fit(Image.open(f'{OUT}/live_v5611_roster_1280.png'), 1050, 590), (PAD, 154))
d.rectangle([PAD, 154, PAD + 1049, 154 + 589], outline=(70, 64, 40))

# ② 라이브 미니 상태창 + VFX
rx = PAD + 1050 + GAP
rw = W - PAD - rx
d.text((rx, 126), '② 라이브 — 미니 상태창 2D 초상화 (#msFace 28×28 · ?v=5611 · naturalWidth 400)', font=F(15), fill=GOLD)
ms = fit(Image.open(f'{OUT}/live_v5611_ministatus.png'), rw, 250, (12, 16, 22))
img.paste(ms, (rx, 154)); d.rectangle([rx, 154, rx + rw - 1, 154 + 249], outline=(70, 64, 40))
d.text((rx, 414), '③ 라이브 — v5.6.11 전투 VFX + 2D 초상화 (배지 3D · v5.6.11)', font=F(15), fill=GOLD)
img.paste(fit(Image.open(f'{OUT}/live_v5611_vfx_1280.png'), rw, 300), (rx, 442))
d.rectangle([rx, 442, rx + rw - 1, 442 + 299], outline=(70, 64, 40))

# ④ 파일럿 5종 3D → 2D 비교
py = 154 + 590 + 18
d.text((PAD, py), '④ 파일럿 5종 BEFORE(3D 헤드샷) → AFTER(2D 초상화) — 400×400 WebP q89 · 백업 원본 보존', font=F(15), fill=GOLD)
pilots = ['seiren', 'sword_saint_v4', 'rare01_m_lord', 'normal02_f', 'normal01_m']
sx = PAD; sy = py + 28; cell = 152
for k in pilots:
    d.text((sx, sy), k, font=F(12), fill=INK)
    b = fit(Image.open(f'{BACK}/{k}.webp'), cell, cell); a = fit(Image.open(f'{ROOT}/assets/portraits/{k}.webp'), cell, cell)
    img.paste(b, (sx, sy + 18)); img.paste(a, (sx + cell + 4, sy + 18))
    d.rectangle([sx, sy + 18, sx + cell - 1, sy + 18 + cell - 1], outline=(120, 60, 60))
    d.rectangle([sx + cell + 4, sy + 18, sx + cell * 2 + 3, sy + 18 + cell - 1], outline=(60, 120, 90))
    d.text((sx + 4, sy + 18 + 2), '3D', font=F(11), fill=RED); d.text((sx + cell + 8, sy + 18 + 2), '2D', font=F(11), fill=TEAL)
    sx += cell * 2 + 22

# ⑤ 전 29종 2D 초상화 (신규)
gy = py + 28 + cell + 30
d.text((PAD, gy), '⑤ 신규 2D 초상화 29 / 29 (assets/portraits/<key>.webp · 400×400 RGB WebP q89 · 파일럿 5 + 나머지 24 전수)', font=F(15), fill=GOLD)
keys = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(f'{ROOT}/assets/portraits/*.webp'))
cols = 10; ts = 150
for i, k in enumerate(keys):
    r, c = divmod(i, cols)
    x = PAD + c * (ts + 12); y = gy + 28 + r * (ts + 24)
    img.paste(fit(Image.open(f'{ROOT}/assets/portraits/{k}.webp'), ts, ts), (x, y))
    d.rectangle([x, y, x + ts - 1, y + ts - 1], outline=(70, 64, 40))
    d.text((x + 2, y + ts + 3), k, font=F(10), fill=INK)

# ⑥ 검증 요약
ty = gy + 28 + 3 * (ts + 24) + 6
d.line([(PAD, ty - 4), (W - PAD, ty - 4)], fill=(90, 74, 36))
d.text((PAD, ty + 2), '검증 — 변환 %d/%d · 원본 백업 %d장(%s) · 라이브 자산 200 %d/29 · 라이브 sha 일치 %d/29 · 미니 상태창 #msFace 400px · 동료 그리드 %s · LIVE %d/%d PASS · 커밋 %s'
       % (P['checks']['changed_vs_backup'], P['checks']['source_keys'], P['checks']['backup_count'], 'shots_v5_6_11/backup/portraits_3d/', L['assets_summary']['ok'], L['assets_summary']['sha_match_new_2d'], L['portraits_live']['roster'], L['pass'], L['total'], L.get('commit')), font=F(12), fill=TEAL)
d.text((PAD, ty + 24), '파일: shots_v5_6_11/portraits_v5611_report.json · apply_portraits_5611.py · live_v5611_report.json · live_v5611_roster_1280.png · live_v5611_ministatus.png · live_v5611_vfx_1280.png · backup/portraits_3d/ (29)', font=F(10), fill=DIM)

img.save(f'{OUT}/v5_6_11_portraits_live.png', optimize=True)
print('PORTRAITS BOARD', img.size, os.path.getsize(f'{OUT}/v5_6_11_portraits_live.png'))
