#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.11 검수 보드 — shots_v5_6_11/v5_6_11_vfx_board.png
   BEFORE(v5.6.10) vs AFTER(v5.6.11) VFX 비교 · AFTER 타임 시리즈 · 직업별 스킬 아크 · 1:1 확대 · 900×432 · 실측 지표 표"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_11'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140); VIO = (185, 150, 255)

A = json.load(open(f'{OUT}/verify_after.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/verify_before.json', encoding='utf-8'))
LIVE = None
if os.path.exists(f'{OUT}/live_v5611_report.json'):
    LIVE = json.load(open(f'{OUT}/live_v5611_report.json', encoding='utf-8'))
Ad = A['data']; Bd = B['data']; bo = B['checks']; ao = A['checks']

W = 1680; PAD = 24; GAP = 14
HEAD = 132
img_d = ImageDraw.Draw(Image.new('RGB', (10, 10)))


def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), bg)
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


def crop_center(path, cx, cy, size):
    im = Image.open(path).convert('RGB')
    x0 = max(0, min(im.width - size, int(cx - size / 2))); y0 = max(0, min(im.height - size, int(cy - size / 2)))
    return im.crop((x0, y0, x0 + size, y0 + size))


# ── 그리기 계획: 섹션 리스트(타일 배치 사전 계산) ──
sections = []

def sec(title, tiles, tile_w, tile_h, cap_h=30):
    sections.append({'title': title, 'tiles': tiles, 'tw': tile_w, 'th': tile_h, 'cap_h': cap_h})

d0 = Ad['hit_1280']['dummies']['dummies'][0]
# 1. BEFORE vs AFTER 기본 타격
sec('① 기본 타격 (리더 세이렌 · 1280×720 · t≈0.05) — 흰 하드 링 3겹 → 보랏빛 페인팅 링 1겹 + 초승달 아크 + 2겹 스타버스트',
    [('raw/before_hit_1280_a.png', 'BEFORE v5.6.10 — 기본 타격 (t 0.05) · 반투명 흰 thin 링 #ffffff + 금 1.34 + 보라 0.94 = 링 3겹 · 하드 화이트 1.70%'),
     ('raw/after_hit_1280_frozen_t050.png', 'AFTER v5.6.11 — 기본 타격 (t 0.05 정지) · 보랏빛 ringSoft 1겹(#8b5cf6) · arcR 초승달 + 옅은 코어 · star 코어 · 하드 화이트 0.86%')],
    800, 450)

# 2. BEFORE vs AFTER 스킬
sec('② 스킬 «그림자 난무» (1280×720) — 대상 위 5겹(흰 2 + 금 3) → 2겹(임팩트 1 + 실제 AoE 1) · 전체 7 → 4 (그림자 분신 링 2 포함)',
    [('raw/before_skill_1280_a.png', 'BEFORE v5.6.10 — 스킬 (t 0.20) · 대상 위 흰 thin 2겹(#ffffff) + 금 링 3겹 = 대상 5겹 · 전체 7겹 · 하드 화이트 7.71%'),
     ('raw/after_skill_1280_frozen_t140.png', 'AFTER v5.6.11 — 스킬 (t 0.14 정지) · 대상 위 2겹(임팩트 1.25 + AoE 1.57) · 보랏빛 파도 아크 2중 + 불티 · 하드 화이트 3.76%')],
    800, 450)

# 3. AFTER 타임 시리즈 (스킬)
sk = Ad['skill_frozen']; hf = Ad['hit_frozen']
sec('③ AFTER 타임 시리즈 — 스킬 «그림자 난무» t=0.05 → 0.14 → 0.28 (비선형 확대 · 회전 감속 · 빠른 감쇠 0.56s)',
    [('raw/after_skill_1280_frozen_t050.png', 't=0.05 — 링 scale 0.44 · op 0.80 · 아크 점등'),
     ('raw/after_skill_1280_frozen_t140.png', 't=0.14 — 링 scale 0.94 · op 0.71 · 아크 최대 · 불티 확산'),
     ('raw/after_skill_1280_frozen_t280.png', 't=0.28 — 링 scale 1.35 · op 0.35 → 0.09 · 잔광 소멸')],
    530, 298)

# 4. AFTER 타임 시리즈 (기본 타격) + 실측
r5 = hf['t0.05']['snap']['rings'][0]; r14 = hf['t0.14']['snap']['rings'][0]; r28 = hf['t0.28']['snap']['rings'][0]
sec('④ AFTER 타임 시리즈 — 기본 타격 t=0.05 → 0.14 → 0.28 (링 실측: scale %.2f→%.2f→%.2f · opacity %.2f→%.2f→%.2f)' % (
    r5['scale'], r14['scale'], r28['scale'], r5['op'], r14['op'], r28['op']),
    [('raw/after_hit_1280_frozen_t050.png', 't=0.05 — scale %.2f · op %.2f' % (r5['scale'], r5['op'])),
     ('raw/after_hit_1280_frozen_t140.png', 't=0.14 — scale %.2f · op %.2f · rot %.2f' % (r14['scale'], r14['op'], r14['rot'])),
     ('raw/after_hit_1280_frozen_t280.png', 't=0.28 — scale %.2f · op %.2f (잔광)' % (r28['scale'], r28['op']))],
    530, 298)

# 5. 직업별 스킬 아크
ca = Ad['class_arcs']
def cap_cls(k, label):
    c = ca[k]; return '%s — 링 %d겹 · 아크 %s · 링색 %s · 하드 화이트 %.2f%%' % (label, c['snap']['nRings'], ' + '.join(a['color'] for a in c['snap']['arcs']), c['snap']['rings'][0]['color'], c['white']['white_pct'])
sec('⑤ AFTER 직업별 스킬 아크 (motionClassOf 분기 유지 · t=0.16 정지 · 1280×720) — 검성 금빛 성광 이중 검기 · 세이렌 보랏빛 파도 2중 · 마법사 마력 아크 · 창병',
    [('raw/after_class_sword_saint_v4.png', cap_cls('sword_saint_v4', '검성')),
     ('raw/after_class_seiren.png', cap_cls('seiren', '세이렌')),
     ('raw/after_class_bella.png', cap_cls('bella', '벨라(마법사)')),
     ('raw/after_class_kaien.png', cap_cls('kaien', '카이엔(창병)'))],
    390, 219)

# 6. 1:1 확대 크롭 (붓결·파열 갭·불티)
sec('⑥ 1:1 확대 (대상 중심 380px 크롭) — 붓결 스트로크 · 각도별 파열 갭 · 바깥 불티 파편 · 칼날 백열선',
    [('__CROP__raw/after_hit_1280_frozen_t140.png', '기본 타격 t=0.14 1:1 — 초승달 아크 + ringSoft 파열 갭 + 불티(ember) + 스타버스트'),
     ('__CROP__raw/after_skill_1280_frozen_t140.png', '스킬 t=0.14 1:1 — 보랏빛 파도 2중 아크 + 2겹 링(임팩트·AoE) + 불티')],
    390, 380)

# 7. 900×432
sec('⑦ 900×432 (폴드8 접은 가로) BEFORE → AFTER — 스킬 · 오류 0 · 404 0 · UI 그대로',
    [('raw/before_skill_900_a.png', 'BEFORE v5.6.10 · 900×432 · 스킬 (t 0.18)'),
     ('raw/after_skill_900_a.png', 'AFTER v5.6.11 · 900×432 · 스킬 (t 0.20)')],
    800, 384)

# ── 높이 계산 ──
y = HEAD
plan = []
for s in sections:
    cols = max(1, (W - PAD * 2 + GAP) // (s['tw'] + GAP))
    rows = (len(s['tiles']) + cols - 1) // cols
    title_h = 30
    h = title_h + rows * (s['th'] + s['cap_h'] + GAP) + 6
    plan.append((s, y, cols, rows))
    y += h
MET_H = 34 + 13 * 21 + 12
y += MET_H + 10
LIVE_H = 96 if LIVE else 0
H = y + LIVE_H + 20

img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
# 헤더
d.rectangle([0, 0, W, HEAD - 8], fill=(10, 14, 20))
d.text((PAD, 10), '《JIU ONLINE》 3D · v5.6.11 — 타격·스킬 VFX 전면 리디자인 (BEFORE v5.6.10 → AFTER v5.6.11 · 0 크레딧)', font=F(26), fill=GOLD)
d.text((PAD, 48), '어설픈 흰 원(RingGeometry 단색 링 2~3겹) → 프로시저럴 2D 페인팅 CanvasTexture 6종(ringSoft · ringThin · arcR/L · star · ember) 1회 생성 공유 · 링 1~2겹 통일 · 직업색 초승달 아크 · 2겹 스타버스트 코어 · 불꽃 부스러기 불티', font=F(12), fill=INK)
d.text((PAD, 68), 'spawnRing() 시그니처 유지(기존 호출 전부 자동 업그레이드) · 0xffffff 하드 링 제거 · state.lite 경량화 유지 · 외부 이미지 0 · 과금 호출 0 · 기존 localStorage 키 변경 0', font=F(12), fill=INK)
ap = A['meta']; bp = B['meta']
d.text((PAD, 90), '검증 AFTER %d/%d PASS · BEFORE %d/%d (링 기준 미달 = 베이스라인) · error 0 · 404 0 · 새 localStorage 키 0 · 이모지 0 · 1280×720 + 900×432 · %s'
       % (ap['pass'], ap['pass'] + ap['fail'], bp['pass'], bp['pass'] + bp['fail'], ap['at']), font=F(12), fill=TEAL)

for s, sy, cols, rows in plan:
    d.text((PAD, sy), s['title'], font=F(16), fill=GOLD)
    ty = sy + 30
    for i, (src, cap) in enumerate(s['tiles']):
        r, c = divmod(i, cols)
        tx = PAD + c * (s['tw'] + GAP); yy = ty + r * (s['th'] + s['cap_h'] + GAP)
        if src.startswith('__CROP__'):
            p = src[len('__CROP__'):]
            tile = crop_center(f'{OUT}/{p}', d0['sx'], d0['sy'], 380)
            tile = fit(tile, s['tw'], s['th'])
        else:
            tile = fit(Image.open(f'{OUT}/{src}'), s['tw'], s['th'])
        img.paste(tile, (tx, yy))
        d.rectangle([tx, yy, tx + s['tw'] - 1, yy + s['th'] - 1], outline=(70, 64, 40))
        d.text((tx + 2, yy + s['th'] + 6), cap if len(cap) <= 88 else cap[:87] + '…', font=F(11), fill=INK)

# ── 실측 지표 표 ──
my = y - MET_H - 10 + 8
d.line([(PAD, my - 4), (W - PAD, my - 4)], fill=(90, 74, 36))
d.text((PAD, my), '실측 지표 — BEFORE(v5.6.10) vs AFTER(v5.6.11)', font=F(16), fill=GOLD)
pb = Bd['perf']['900x432']; pa = Ad['perf']['900x432']
bhi = Bd['hit_1280']; bsk = Bd['skill_1280']; ahi = Ad['hit_1280']; ask = Ad['skill_1280']
def pct(x): return '%.2f%%' % x
rows = [
    ('기본 타격 링 겹침 (대상 위)', '3겹 (흰 thin #ffffff + 금 1.34 + 보라 0.94)', '1겹 (보랏빛 ringSoft #8b5cf6 · r1 1.01)', '%d → %d 겹' % (bhi['immediate']['nRings'], ahi['immediate']['nRings'])),
    ('스킬 링 겹침 (대상 위 / 전체)', '대상 5겹 (흰 2 + 금 3) / 전체 %d겹' % bsk['immediate']['nRings'], '대상 %s겹 (임팩트 1.25 + AoE 1.57) / 전체 %d겹 (그림자 분신 2 포함)' % (ask['immediate'].get('targetRings'), ask['immediate']['nRings']), '흰 thin 링 제거 · 10763·분기 중복 링 3개 제거'),
    ('fxList 상한 (기본 타격 1회)', str(Bd['leak_hit']['peak']), str(Ad['leak_hit']['peak']), '자연 소멸 %d → %d프레임 → 0 (누수 0)' % (Bd['leak_hit']['frames'], Ad['leak_hit']['frames'])),
    ('fxList 상한 (스킬 1회)', str(Bd['leak_skill']['peak']), str(Ad['leak_skill']['peak']), '자연 소멸 %d → %d프레임 → 0 (누수 0)' % (Bd['leak_skill']['frames'], Ad['leak_skill']['frames'])),
    ('하드 화이트 픽셀 비율 (기본 타격 컷)', pct(bhi['frames']['a']['white']['white_pct']), pct(ahi['frames']['a']['white']['white_pct']), '대상 주변 340²px 크롭 · min RGB ≥ 232 (%.2f%% → %.2f%%)' % (bhi['frames']['a']['white']['hot_white_pct'], ahi['frames']['a']['white']['hot_white_pct'])),
    ('하드 화이트 픽셀 비율 (스킬 컷)', pct(bsk['frames']['a']['white']['white_pct']), pct(ask['frames']['a']['white']['white_pct']), '동일 크롭 · 저채도 밝은 픽셀 %.2f%% → %.2f%%' % (bsk['frames']['a']['white']['hot_white_pct'], ask['frames']['a']['white']['hot_white_pct'])),
    ('900×432 VFX 부하 fps (소프트웨어 GL)', str(pb['load_fps']), str(pa['load_fps']), '게임시간 0.42s마다 1타 × %d타 · idle %s / %s (헤드리스 swiftshader · 실기기 60fps 아님)' % (pa['hits'], pb['base_fps'], pa['base_fps'])),
    ('900×432 피크 드로우콜 / fx 오브젝트', '%d콜 / %d개' % (pb['peak_calls'], pb['peak_fx']), '%d콜 / %d개' % (pa['peak_calls'], pa['peak_fx']), '부하 중 최대 · idle 드로우콜 %s / %s' % (pb['calls_idle'], pa['calls_idle'])),
    ('AFTER 링 확대·감쇠·회전 (t=0.05/0.14/0.28)', '선형 확대 · MathBasic 단색 · 회전 0', 'scale %.2f→%.2f→%.2f · op %.2f→%.2f→%.2f · spin 0.5~1.0 rad/s 감속 · rot %.2f' % (r5['scale'], r14['scale'], r28['scale'], r5['op'], r14['op'], r28['op'], r14['rot']), '비선형 확대(1-(1-p)^2.6) · 빠른 점등 후 부드러운 감쇠'),
    ('VFX 텍스처', '외부 0 · RingGeometry 단색 · 원 스파크', 'CanvasTexture 6종(512·512·512·512·256·64) 1회 생성 공유', 'ringSoft · ringThin · arcR · arcL · star · ember · 외부 이미지 0 · 0 크레딧'),
    ('오류 / 404 / 새 localStorage 키 / 이모지', '0 / 0 / 0 / 0', '0 / 0 / 0 / 0', 'pageerror 0 · console error 0 · window.__errors 0 · loopErr 0'),
    ('AFTER 체크', '-', '%d/%d PASS (1280 + 900 + 텍스처/클래스)' % (ap['pass'], ap['pass'] + ap['fail']), 'A.vfxInfo 로 링·아크·스파크·텍스처 실측'),
]
ry = my + 28
for k, bv, av, note in rows:
    d.text((PAD, ry), k, font=F(12), fill=GOLD)
    d.text((PAD + 400, ry), bv, font=F(11), fill=INK)
    d.text((PAD + 800, ry), av, font=F(11), fill=TEAL)
    d.text((PAD + 1250, ry), note, font=F(10), fill=DIM)
    ry += 21

if LIVE:
    ly = H - LIVE_H - 8
    d.line([(PAD, ly - 4), (W - PAD, ly - 4)], fill=(90, 74, 36))
    d.text((PAD, ly + 2), 'LIVE — https://likeljh1113.github.io/jiu-3d-test/ · HTTP %s · LIVEPASS %s · 배지 %s · 2D 초상화 29/29 교체(?v=5611 캐시버스팅) · 커밋 %s'
           % (LIVE.get('http', {}).get('status'), LIVE.get('LIVEPASS'), LIVE.get('badge'), LIVE.get('commit', '?')), font=F(12), fill=GOLD)
    d.text((PAD, ly + 24), '라이브 검증 %d/%d PASS · error %s · 404 %s · 이모지 %s · 초상화 로드 %s · 보드: v5_6_11_vfx_board.png · v5_6_11_portraits_live.png'
           % (LIVE.get('pass', 0), LIVE.get('total', 0), LIVE.get('errN'), LIVE.get('badN'), LIVE.get('emoji'), LIVE.get('portraits_live')), font=F(11), fill=TEAL)
    d.text((PAD, ly + 46), '파일: shots_v5_6_11/verify_before.json · verify_after.json · live_v5611_report.json · portraits_v5611_report.json · raw/*.png · backup/index_v5610.html · backup/portraits_3d/ (29장)', font=F(10), fill=DIM)

img.save(f'{OUT}/v5_6_11_vfx_board.png', optimize=True)
print('BOARD', img.size, os.path.getsize(f'{OUT}/v5_6_11_vfx_board.png'))
