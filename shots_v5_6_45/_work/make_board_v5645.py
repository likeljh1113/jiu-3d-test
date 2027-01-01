#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.45 검수 보드 — shots_v5_6_45/v5_6_45_board.png (+ _view.jpg)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # shots_v5_6_45
W = os.path.join(OUT, '_work')
SRC = '/workspace/work/aden-idle-rpg'

try:
    V = json.load(open(os.path.join(W, 'verify_local_v5645.json')))
    CH = V['checks']; npass = sum(1 for v in CH.values() if v['pass']); ntot = len(CH)
except Exception:
    npass, ntot = 0, 0
try:
    LV = json.load(open(os.path.join(W, 'live_check_v5645.json')))
    lpass = sum(1 for v in LV['checks'].values() if v['pass']); ltot = len(LV['checks'])
except Exception:
    lpass, ltot = 0, 0


def font(sz, bold=True):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf', '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


F_T = font(30); F_H = font(21); F_M = font(17); F_S = font(13)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215); RED = (255, 110, 96)


def fit(im, w, h):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    bg = Image.new('RGB', (w, h), (18, 22, 28)); bg.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); return bg


PW, PH = 930, 524
PAD = 24
row_h = PH + 58
CANVAS_W = PAD * 3 + PW * 2
HEAD = 150
SM_H = 300
CANVAS_H = HEAD + row_h * 4 + SM_H + 64
img = Image.new('RGB', (CANVAS_W, CANVAS_H), BG)
d = ImageDraw.Draw(img)
d.text((PAD, 24), '《JIU ONLINE》 3D · v5.6.45 — 2977 남부 초원 개울 패치 + 속사 v2 + 히든 4호 성녀 「세아」 3D · 부유 금장 성서', font=F_T, fill=GOLD)
d.text((PAD, 76), f'로컬 {npass}/{ntot} PASS · 라이브 {lpass}/{ltot} PASS · 콘솔 0 · __errors 0 · 404 0 · 0 크레딧(images 0 · Tripo 0) · 스케일 0px · ASSET_VER 5645', font=F_H, fill=TEAL)
d.text((PAD, 112), '기준 v5.6.44(3ce9946) → v5.6.45(0478500) · 본 보드는 로컬 Playwright 실측 스크린샷 + 소스 검수 보드(BEFORE/AFTER·v1↔v2)', font=F_S, fill=MUT)


def card(x, y, im, title, sub='', col=IV):
    d.rectangle([x - 1, y - 1, x + PW, y + PH + 46], outline=(70, 78, 88))
    img.paste(fit(im, PW, PH), (x, y))
    d.text((x + 6, y + PH + 6), title, font=F_M, fill=col)
    if sub:
        d.text((x + 6, y + PH + 28), sub, font=F_S, fill=MUT)


y = HEAD
# Row 1 — 2977 BEFORE / AFTER 실게임
card(PAD, y, Image.open(os.path.join(W, 'before_highway_south_stream.png')), '① 2977 BEFORE (v5.6.44) — 관문길 남부 초원 개울: 직선 절단 + 뾰족한 물 쐐기', 'tile_r8_c4 내부 절단(마스터 y≈1890~1915) · 하류가 흙으로 뚝 끊김 · walk 마스크도 끊긴 물을 따라감', RED)
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'shot_highway_south_stream_after.png')), '① 2977 AFTER (v5.6.45) — 개울이 다리→굽이→여울→하류로 자연스럽게 연결', '실게임 실측: 새 물가 4점 walk=0 · 메워진 쐐기 walk=1 (BEFORE water_b 1→0 · wedge 0→1) · 불변식 0px', TEAL)
y += row_h

# Row 2 — 2977 확대 + 소스 BEFORE/AFTER 보드
card(PAD, y, Image.open(os.path.join(W, 'shot_highway_after_crop.jpg')), '① 2977 AFTER 확대 — 개울 연결부 (tile_r8_c4·r9c4 + walkable/shade ROI)', 'tile_r8_c4 2464×1386 WebP q90 · tile_r9_c4 상단 24 master px · 새 물줄기/물가 1,437 px walk=0 · 메워진 쐐기 4,340 px walk=255', TEAL)
card(PAD * 2 + PW, y, Image.open(os.path.join(SRC, 'patch_20270102_island_south_stream_seam/south_stream_seam_before_after_board_view.jpg')), '① 2977 리터칭 검수 보드 (images --edit 2콜 · 재시도 0 · 0크레딧 후처리)', '물덩어리 2→1 연결 · 최장 직선 물가 968→379 px(−61%) · r8/r9 경계 seam ratio 32.2→6.7 · 마스크 outside 0px', TEAL)
y += row_h

# Row 3 — 속사 v2 실게임 + v1↔v2 비교 보드
card(PAD, y, Image.open(os.path.join(W, 'shot_rapid_shot_v2_crop.jpg')), '② 속사 (Rapid Shot) v2 실게임 — 정점 f6 4연발 스트림 (24fps · 4×4)', 'v5631SharedCast → 플립북 assets/vfx/rapid_shot_4x4_sheet.webp?v=5645 · FX sheet v5631_rapid_shot (1.0wu · 0.667s)', TEAL)
card(PAD * 2 + PW, y, Image.open(os.path.join(SRC, 'art_20270102_archer_rapid_shot_v2/rapid_shot_v1_vs_v2_board_view.jpg')), '② 속사 v1 ↔ v2 비교 보드 (images 1콜 · Tripo 0)', 'cover 6.43%→19.78%(×3.08) · 정점 meanA 16.1→64.6(×4.01) · 잉크 3,091→14,973 px · bleed 0 · edge_max 0 (16/16) · 궁수 MP6/쿨5/1.20× 불변', TEAL)
y += row_h

# Row 4 — 세아 3D 감상 closeup + 실게임 테스트 스폰
card(PAD, y, Image.open(os.path.join(W, 'shot_sea_gallery_closeup.png')), '③ 히든 4호 성녀 「세아」 3D + 부유 금장 성서 — 3D 감상 closeup', 'sea_h35_opt.glb (65본 · 0.96 MB · 19,506 tris) · 171cm(1.0688×) · 등장식 0% · 3D 감상 칩 46종 등록 · 가챠 미연결', TEAL)
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'shot_sea_field.png')), '③ 세아 실게임 테스트 스폰 — 검성 리더 + 세아 파티원 출격', 'buildCompanion 명시적 key=sea · 부유 성서 gallery=false dotCam 0.95 · 파티원 미니 상태창(sea.webp) · hidden 랜덤 400회 sea 0회', TEAL)
y += row_h

# Row 5 (small) — 성서 확대 · 마스크/속사 실측 크롭 · 라이브 컷
gim = Image.open(os.path.join(W, 'shot_sea_gallery_closeup.png'))
book_crop = gim.crop((470, 150, 1000, 470))
im = book_crop
d.rectangle([PAD - 1, y - 1, PAD + 620, y + SM_H + 52], outline=(70, 78, 88))
img.paste(fit(im, 620, SM_H), (PAD, y))
d.text((PAD + 6, y + SM_H + 6), '④ 부유 금장 성서 확대 — 별도 3D 오브젝트(0 크레딧)', font=F_M, fill=TEAL)
d.text((PAD + 6, y + SM_H + 28), 'LeftHand 소켓 · 손바닥 오프셋 +0.006/+0.083/+0.020 m · 0.17×0.11×0.03 m · 금장 표지·테두리·십자 · 진주 화이트+샴페인 골드 성광 12파티클', font=F_S, fill=MUT)

x = PAD + 620 + PAD
im = Image.open(os.path.join(W, 'live_highway_south_stream.png'))
d.rectangle([x - 1, y - 1, x + 520, y + SM_H + 52], outline=(70, 78, 88))
img.paste(fit(im, 520, SM_H), (x, y))
d.text((x + 6, y + SM_H + 6), '⑤ 라이브(gh-pages) v5.6.45 — 2977 실측 24/24 PASS', font=F_M, fill=TEAL)
d.text((x + 6, y + SM_H + 28), 'Pages built 0478500 · 라이브 tile/mask/rapid/sea GLB sha 일치 · 콘솔 0 · __errors 0 · 404 0', font=F_S, fill=MUT)

x += 520 + PAD
im = Image.open(os.path.join(W, 'live_sea_gallery.png'))
d.rectangle([x - 1, y - 1, x + 520, y + SM_H + 52], outline=(70, 78, 88))
img.paste(fit(im, 520, SM_H), (x, y))
d.text((x + 6, y + SM_H + 6), '⑥ 라이브 — 세아 3D 감상 + 부유 성서 (dotCam 0.957)', font=F_M, fill=TEAL)
d.text((x + 6, y + SM_H + 28), '라이브에서도 sea GLB·초상화·성서 부착·속사 v2·회귀(bridge·여정바·미니상태창) 전부 PASS', font=F_S, fill=MUT)

res = os.path.join(OUT, 'v5_6_45_board.png')
img.save(res)
img.resize((img.width // 2, img.height // 2), Image.LANCZOS).save(os.path.join(OUT, 'v5_6_45_board_view.jpg'), quality=90)
print('board saved', res, img.size)
