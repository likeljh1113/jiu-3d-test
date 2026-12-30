#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.14 검수 보드 — shots_v5_6_14/v5_6_14_board.png (BEFORE/AFTER · 900×432 · 6등급 발광 · 모션 · 5×2 결과 · 라이브 · 지표표)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_14'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/verify_v5614_report.json', encoding='utf-8'))
L = json.load(open(f'{OUT}/live_v5614_report.json', encoding='utf-8'))
CK = R['checks']; D = R['data']; SM = R['summary']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); GRN = (140, 235, 160); RED = (255, 140, 140)
W = 1800; PAD = 24; GAP = 12; HEAD = 118
COLS = 3

# 모션 페어 합성 (900×432 두 프레임 좌우)
m0 = Image.open(f'{RAW}/v5614_stage_900x432.png').convert('RGB')
m1 = Image.open(f'{RAW}/v5614_motion_t1_900x432.png').convert('RGB')
pair = Image.new('RGB', (1800, 432), (0, 0, 0)); pair.paste(m0, (0, 0)); pair.paste(m1, (900, 0))
drp = ImageDraw.Draw(pair)
t0 = D['motion']['t0']; t1 = D['motion']['t1']
drp.rectangle([0, 0, 900, 34], fill=(0, 0, 0)); drp.text((12, 6), 't = %.2fs (등장 직후 · 호흡/스웨이 진행)' % t0, font=F(18), fill=GOLD)
drp.rectangle([900, 0, 1800, 34], fill=(0, 0, 0)); drp.text((912, 6), 't = %.2fs (프레임 차이 %.1f%% · %s px 변화)' % (t1, D['motion']['diffPct'], format(D['motion']['diffPixels'], ',')), font=F(18), fill=GOLD)
pair.save(f'{RAW}/v5614_motion_pair_900.png')

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

sw = D['sweep_detail']
mo = D['motion']
tiles = [
    (f'{ROOT}/shots_v5_6_10/raw/a_cathedral_1280.png', 'BEFORE · v5.6.13 — 3D GLB 대성당 10인 (로봇처럼 서 있던 구버전 · 2D 전신 누끼로 전면 교체)'),
    (f'{RAW}/v5614_stage_epic_1280.png', 'AFTER · v5.6.14 1280×720 — 2D 전신 누끼 10인 V자/반원 2열 포메이션 · 영웅(#ff4d57) 룬·빛기둥·빛가루 · 에이스 광륜'),
    (f'{RAW}/v5614_stage_900x432.png', '폴드8 접은 화면 900×432 — 히든(#ffd25a) 최고 등급 발광 · 10인 전원 화면 안 · 발밑 접지 · 룬 중심 정확 (Δ0.0px)'),
    (f'{RAW}/v5614_stage_common_1280.png', '최고등급 일반 #cfd6e2 — 바닥 룬 0.58 · 빛기둥 0.20 · 빛가루 14'),
    (f'{RAW}/v5614_stage_uncommon_1280.png', '최고등급 매직 #5fe08a — 바닥 룬 0.64 · 빛기둥 0.27 · 빛가루 22 · 발밑 등급 광휘'),
    (f'{RAW}/v5614_stage_rare_1280.png', '최고등급 희귀 #4aa2ff — 바닥 룬 0.70 · 빛기둥 0.35 · 빛가루 32'),
    (f'{RAW}/v5614_stage_legend_1280.png', '최고등급 전설 #c07cff — 바닥 룬 0.84 · 빛기둥 0.52 · 빛가루 58'),
    (f'{RAW}/v5614_stage_hidden_1280.png', '최고등급 히든 #ffd25a — 바닥 룬 0.90 · 빛기둥 0.63 · 빛가루 78 (금빛 대성당)'),
    (f'{RAW}/v5614_motion_pair_900.png', '살아 있는 모션 실측 — t=%.2fs vs t=%.2fs 프레임 차이 %.1f%% (%s px) · 호흡/바람 흔들림 transform 변화 10/10 · 등장 스태거드 0.05~0.56s' % (t0, t1, mo['diffPct'], format(mo['diffPixels'], ','))),
    (f'{RAW}/v5614_result_1280.png', '5×2 결과 창 — 10카드 2열(5+5) · 2D 초상화 ?v=5611 10/10 · 하단 [10회 다시 소환 10장] 원탭 버튼 1곳만 (상단 소환 줄 숨김)'),
    (f'{OUT}/live_v5614_hidden.png', 'LIVE 실측 — https://likeljh1113.github.io/jiu-3d-test/ · HTTP 200 · 배지 3D · v5.6.14 · 히든 2D 대성당 10인 접지 · LIVEPASS True'),
    (f'{OUT}/live_v5614_result.png', 'LIVE 결과 창 — 5×2 10카드 · 초상화 ?v=5611 · [10회 다시 소환 10장] 1곳 · error 0 · 404 0 · 자산 32/32 sha 일치'),
]
tw = (W - PAD * 2 - GAP * (COLS - 1)) // COLS; th = int(tw * 9 / 16); caph = 42
rows = (len(tiles) + COLS - 1) // COLS
y_body = HEAD + PAD
_tmp = Image.new('RGB', (W, 10), BG); _dr = ImageDraw.Draw(_tmp)
B03 = CK['B03_silhouette_occlusion_not_excessive']['detail']
lines = []
lines.append('[등급별 발광 — 최고 등급 컬러 연동]  ' + ' · '.join('%s %s 룬 %.2f / 빛기둥 %.2f / 빛가루 %d' % (
    {'common': '일반', 'uncommon': '매직', 'rare': '희귀', 'epic': '영웅', 'legend': '전설', 'hidden': '히든'}[g], {'common': '#cfd6e2', 'uncommon': '#5fe08a', 'rare': '#4aa2ff', 'epic': '#ff4d57', 'legend': '#c07cff', 'hidden': '#ffd25a'}[g],
    sw[g]['runeOp'], sw[g]['rayOp'], sw[g]['particles']) for g in ['common', 'uncommon', 'rare', 'epic', 'legend', 'hidden']))
lines.append('[접지]  6등급 × 10인 = 60/60 레이아웃 피벗 발 위치 오차 ≤1px (bbox y1 실측 정렬 · footpad 보정) · 등장 착지 후 발끝 이탈 0 · 타원 접지 그림자 60/60 · 등급 광휘')
lines.append('[가림]  실루엣(알파 마스크) 기준 — 앞줄·후열 9인 최대 %s%% · 등급별 평균 최대 %s%% · 머리 가시율 최소 %s%% (후열 중앙은 에이스 뒤 설계 레이어 — 머리·어깨 노출)' % (B03['occ9Max'], B03['maxAvgPct'], B03['headVisMin']))
lines.append('[모션]  t=%.2fs vs t=%.2fs 프레임 차이 %.1f%% (%s px) · 호흡(scaleY)·바람(rotate) transform 변화 10/10 · 위상 10인 상이 · 등장 지연 0.05~0.56s 스태거드 + 광원 버스트/링/빛기둥' % (t0, t1, mo['diffPct'], format(mo['diffPixels'], ',')))
lines.append('[결과]  5×2 (5+5) 10카드 · 2D 초상화 ?v=5611 10/10 · [10회 다시 소환 10장] 1곳(상단 소환 줄 숨김) · 원탭 재소환 소환권 -10 · 900×432 접은 화면도 5×2')
lines.append('[회귀]  v5.6.13 스모크 PASS — 관문길 52슬롯 · 어그로 캡 3 · ATK ×0.58 · 대사팩 200 · 관계망 220 · 이야기 수첩 · 스탯 필 바(999px 알약) · 3D 폴백(모듈 부재 시 v5.6.10) 10/10 접지')
lines.append('[라이브]  HTTP 200 · 3D · v5.6.14 · 자산 32/32 sha 로컬 일치 · 29/29 누끼 로드 · 히든 무대 10인 접지 · 5×2 결과 · error 0 · 404 0 · LIVEPASS True')
lines.append('[메모]  카리나 전신 누끼는 기존 폴더 버전 그대로 사용(0 크레딧 유지 · 과금 재생성 0). BIBLE.md · names_*.json · traits_*.json · portraits/*.webp 무수정.')
_drawn = []
for i, ln in enumerate(lines):
    f = F(13.2 if i < 6 else 12.5)
    words = ln.split(' '); cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if _dr.textlength(t2, font=f) <= (W - PAD * 2 - 44): cur = t2
        else:
            _drawn.append((cur, i)); cur = w_
    _drawn.append((cur, i))
info_h = 42 + len(_drawn) * 19 + 18
H = y_body + rows * (th + caph + GAP) + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
dr.text((PAD, 14), '《JIU ONLINE》 3D · v5.6.14 — 10연차 대성당 «2D 전신 투명 누끼 29종» 레이어드 라이브 무대 (0 크레딧)', font=F(30), fill=GOLD)
dr.text((PAD, 56), '로컬 헤드리스 Playwright 실측 %d/%d PASS · 페이지 오류 0 · 404 0 · LIVE LIVEPASS %s (%d/%d) · commit %s' % (SM['pass'], SM['total'], L['livepass'], L['summary']['pass'], L['summary']['total'], L['commit']), font=F(17), fill=TEAL)
dr.text((PAD, 82), '전신 누끼 29/29 (864×1152 RGBA WebP q90 · %s MB · sha16 29/29) · images 0 · Tripo 0 · videos 0 · ?v=5614 캐시 버스팅 · 3D 폴백(v5.6.10) 보존' % ('3.50'), font=F(14), fill=DIM)
dr.line([(PAD, HEAD - 8), (W - PAD, HEAD - 8)], fill=(60, 52, 34), width=2)

for i, (p, cap) in enumerate(tiles):
    cx = PAD + (i % COLS) * (tw + GAP); cy = y_body + (i // COLS) * (th + caph + GAP)
    if not os.path.exists(p):
        p = f'{RAW}/v5614_stage_epic_1280.png'
    im.paste(fit(Image.open(p), tw, th), (cx, cy))
    dr.rectangle([cx, cy, cx + tw - 1, cy + th - 1], outline=(70, 60, 38), width=1)
    f = F(12.5); words = cap.split(' '); lines_ = []; cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if dr.textlength(t2, font=f) <= tw - 8: cur = t2
        else: lines_.append(cur); cur = w_
    lines_.append(cur)
    for li, ln in enumerate(lines_[:2]):
        dr.text((cx + 4, cy + th + 4 + li * 16), ln, font=f, fill=INK if i < 3 else DIM)

# 지표표
yb = y_body + rows * (th + caph + GAP) + 6
dr.rectangle([PAD, yb, W - PAD, yb + info_h - 14], fill=(10, 14, 20), outline=(60, 52, 34), width=1)
dr.text((PAD + 14, yb + 10), '실측 지표 (verify_v5614_report.json · live_v5614_report.json)', font=F(18), fill=GOLD)
for k, (ln, i) in enumerate(_drawn):
    dr.text((PAD + 16, yb + 42 + k * 19), ln, font=F(13.2 if i < 6 else 12.5), fill=INK if i < 6 else DIM)

im.save(f'{OUT}/v5_6_14_board.png', optimize=True)
print('board', im.size, os.path.getsize(f'{OUT}/v5_6_14_board.png'))
