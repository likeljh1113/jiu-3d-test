#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.9 모션 BEFORE/AFTER 보드 — shots_v5_6_9/motion_before_after_board.png
   BEFORE = v5.6.8 원본(검수 훅만 추가) · AFTER = v5.6.9 — 같은 감상(closeup) 카메라·같은 phase/공격 진행도로 프레임 비교"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_9'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FONTB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
def F(sz): return ImageFont.truetype(FONT, sz)
def FB(sz): return ImageFont.truetype(FONTB, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (150, 162, 172); TEAL = (143, 245, 214); RED = (255, 150, 150); BLUE = (150, 200, 255)

DD = json.load(open(f'{OUT}/verify_d.json', encoding='utf-8'))['data']
CELL = 250
GAP = 8
COLS = 6
PAD = 20
W = PAD * 2 + COLS * CELL + (COLS - 1) * GAP
CROP = (470, 40, 890, 460)


def cell(tag, name, label, kind='move'):
    im = Image.open(f'{RAW}/{tag}/{name}_{kind}' + ('' if kind != 'move' else '_1') + '.jpg').convert('RGB')
    im = im.resize((CELL, CELL), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    col = RED if tag == 'before' else TEAL
    dr.rectangle([0, 0, CELL - 1, 17], fill=(0, 0, 0))
    dr.text((4, 2), label, font=F(11), fill=col)
    dr.rectangle([0, 0, CELL - 1, CELL - 1], outline=(60, 56, 34))
    return im


JOBS = [('melee', '카리나 · 대검'), ('saint', '검성 · 태도'), ('lancer', '카이엔 · 장창'), ('seiren', '세이렌 · 쌍단검'), ('archer', '유리안 · 장궁'), ('mage', '유리나 · 지팡이')]
MONS = [('boss', '모르가스 · boss'), ('soldier', '해골 병사 · soldier'), ('beast', '고블린 · beast'), ('undead', '좀비 · undead')]

mv = DD.get('move', {}); am = DD.get('attackMax', {}); hm = DD.get('monsterMove', {})
sections = []
# ── 1. 5직업 이동 무기 휴대
rows1 = []
for tag in ('before', 'after'):
    row = [cell(tag, j, ('BEFORE  ' if tag == 'before' else 'AFTER  ') + nm) for j, nm in JOBS]
    rows1.append(row)
sections.append(('① 5직업 이동 «무기 휴대 런» — v5.6.8 뒤뚱뒤뚱(팔 스윙 0.979rad) → v5.6.9 국룰 휴대(팔 흔들림 최대 %.3frad = 3.4° · 무릎 %.3f · 골반 바운스 40%%↓)' % (DD.get('worstArmSwing', {}).get('range', 0), 0.748), rows1))
# ── 2. 3타 공격 오뚜기 제거
rows2 = []
for job, nm in (('melee', '카리나 · 대검'), ('seiren', '세이렌 · 쌍단검')):
    for tag in ('before', 'after'):
        row = [cell(tag, job, ('BEFORE ' if tag == 'before' else 'AFTER ') + nm.split(' · ')[1] + ' %d타' % (c + 1), kind='atk_%d' % c) for c in range(3)]
        rows2.append(row)
sections.append(('② 공격 «오뚜기» 제거 — 상체 숙임 spX %.3frad(12.0°) · 기울임 spZ %.3frad(5.8°) · 골반 Rx %.3f (v5.6.8 0.620 / 0.380 / 0.132) · 허리 회전 spY 0.760rad(43.5°)로 1·2·3타 구분'
                 % (am.get('melee', {}).get('spX', 0), am.get('seiren', {}).get('spZ', 0), am.get('melee', {}).get('hipsRx', 0)), rows2))
# ── 3. 몬스터 이동 4종 리듬
rows3 = []
for tag in ('before', 'after'):
    row = [cell(tag, k, ('BEFORE  ' if tag == 'before' else 'AFTER  ') + nm) for k, nm in MONS]
    row += [Image.new('RGB', (CELL, CELL), (10, 13, 18)), Image.new('RGB', (CELL, CELL), (10, 13, 18))]
    rows3.append(row)
sections.append(('③ 몬스터 이동 4종 리듬 분리 — boss 보폭 %.2frad·hipsY %.3f 묵직 / soldier 바운스 %.3f 각진 행군 / undead hipsRz %.2frad 절뚝 / beast spX %.2frad 웅크린 질주'
                 % (hm.get('boss', {}).get('lUx', [0])[0], hm.get('boss', {}).get('hipsY', [0, 0, 0])[2], hm.get('soldier', {}).get('hipsY', [0])[0], hm.get('undead', {}).get('hipsRz', [0])[0], hm.get('beast', {}).get('spX', [0, 0])[1]), rows3))

HEAD = 96
SEC_H = lambda rows: 22 + len(rows) * (CELL + GAP)
H = HEAD + sum(SEC_H(rows) + 10 for _, rows in sections) + 96
img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, HEAD - 8], fill=(10, 14, 20))
d.text((PAD, 10), '《JIU ONLINE》 3D · v5.6.9 — 모션 교정 BEFORE(v5.6.8) / AFTER(v5.6.9) 연속 동작 비교', font=FB(22), fill=GOLD)
d.text((PAD, 42), '같은 감상(closeup) 카메라 · 같은 phase/공격 진행도로 프레임 고정(A.debugMotionFreeze) — 5직업 이동 무기 휴대 · 3타 «오뚜기» 제거 · 몬스터 4종 리듬', font=F(11), fill=INK)
d.text((PAD, 62), '실측: 이동 팔 흔들림 0.979 → %.3f rad (93.9%% 감소) · 공격 spX 0.620 → %.3f · spZ 0.380 → %.3f · hipsRx 0.132 → %.3f · 콤보 구분 최소 0.243 rad'
       % (DD.get('worstArmSwing', {}).get('range', 0), am.get('melee', {}).get('spX', 0), am.get('seiren', {}).get('spZ', 0), am.get('melee', {}).get('hipsRx', 0)), font=F(11), fill=TEAL)
y = HEAD
for title, rows in sections:
    d.text((PAD, y), title, font=FB(13), fill=GOLD); y += 22
    for row in rows:
        x = PAD
        for im in row:
            img.paste(im, (x, y)); x += CELL + GAP
        y += CELL + GAP
    y += 10
fy = y + 2
d.line([(PAD, fy), (W - PAD, fy)], fill=(90, 74, 36))
notes = [
    '아군 «상용 국룰 무기 휴대»: 대검·태도 칼끝 등 뒤 아래 대각선(실측 dir y -0.77 · z -0.64) · 장창 우측 대각선 위(0.95) · 장궁 왼손 수직(0.98) · 지팡이 앞 대각선 위(0.77) · 세이렌 양손 낮게 뒤로 젖힌 역수 런(상체 +0.10rad 전경)',
    '3타 콤보는 «허리 수평 회전(spY 0.76rad) + 어깨→팔→손목 스냅 + 하체 접지» 로 만든다 — 몸통이 앞뒤로 흔들리는 «오뚜기» 는 상체/골반 클램프(0.21/0.12/0.05rad)로 구조적으로 차단',
    '몬스터는 아군과 이동 블록을 완전히 분리 — boss(카르툰·모르가스·킹 버그베어 + 오크·라이칸·버그베어 체급) 큰 보폭·묵직 / soldier 각진 행군 / undead 비대칭 절뚝 / beast 웅크린 질주',
    '캡처: 1280×720 · 감상 모드 · HUD 숨김(검수용) · BEFORE 파일은 v5.6.8 index + 검수 훅만 추가한 임시 사본(_before_568_capture.html, 배포 제외)',
]
yy = fy + 8
for ln in notes:
    d.text((PAD, yy), ln, font=F(10), fill=DIM); yy += 17
img.save(f'{OUT}/motion_before_after_board.png', optimize=True)
print('MOTION BOARD', img.size, os.path.getsize(f'{OUT}/motion_before_after_board.png'))
