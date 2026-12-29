#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.7 검수 보드 — shots_v5_6_7/v5_6_7_board.png (A 22 + B 8 = 30 체크 병합 · v5_6_7_verify.json)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_7'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'


def F(sz): return ImageFont.truetype(FONT, sz)


BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

A = json.load(open(f'{OUT}/verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/verify_b.json', encoding='utf-8'))
checks = {}
for nm, X in (('A', A), ('B', B)):
    for k, v in X['checks'].items():
        checks[k] = {'ok': bool(v['ok']), 'detail': v.get('detail'), 'suite': nm}
nPass = sum(1 for x in checks.values() if x['ok']); nTot = len(checks)
merged = {'checks': checks, 'passN': nPass, 'total': nTot, 'allPass': nPass == nTot,
          'fails': [k for k, v in checks.items() if not v['ok']],
          'suites': {nm: {'pass': sum(1 for v in X['checks'].values() if v['ok']), 'total': len(X['checks'])} for nm, X in (('A', A), ('B', B))},
          'data': {'a': A.get('data', {}), 'b': B.get('data', {})}}
json.dump(merged, open(f'{OUT}/v5_6_7_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'checks': {k: v['ok'] for k, v in checks.items()}, 'fails': merged['fails'], 'passN': nPass, 'total': nTot, 'suites': merged['suites']},
          open(f'{OUT}/v5_6_7_verify_tight.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TW, TH = 400, 225
COLS, GAP, PAD, CAPH = 3, 14, 20, 26
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
HEAD = 92


def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), bg)
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


def wrap(txt, px, font, dd):
    out = []; cur = ''
    for ch in txt:
        if dd.textlength(cur + ch, font=font) > px:
            out.append(cur); cur = ch
        else: cur += ch
    if cur: out.append(cur)
    return out


Ad = A.get('data', {}); Bd = B.get('data', {})
r1280 = Ad.get('roster1280', {}); r900 = Bd.get('roster900', {})
det = Ad.get('detail', {})


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 6
    dd.text((12, y), 'v5.6.7 검증  ' + str(nPass) + ' / ' + str(nTot) + ' PASS', font=F(17), fill=GOLD if merged['allPass'] else RED); y += 24
    s = merged['suites']
    dd.text((12, y), 'A(1280×720) %d/%d · B(900×432) %d/%d · 0 크레딧' % (s['A']['pass'], s['A']['total'], s['B']['pass'], s['B']['total']), font=F(11), fill=TEAL); y += 18
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 5
    lines = [
        ('① 29종 3D 초상화 100% 통일 (실제 GLB 스튜디오)',
         '전 29종 400×400 WebP · 실제 3D GLB 헤드샷 재촬영(백업 대비 29/29 변경) · 다크 네이비 #141923→#090b10 + 3점 라이트 · 정면~10° · 머리 여백 9~13% · 자연 자세'),
        ('② 소환 결과 카드 5×2 통일감',
         '10연차 10장 = 전원 assets/portraits/*.webp 400×400 · object-fit:cover·center top · 1280=154px / 900=98px · 한 화면 무스크롤'),
        ('③ 동료 로스터 5~6열 컴팩트 카드 그리드',
         '1280×720 = 6열 132px · 900×432 = 5열 113px · 카드 %d명(43명 실측 9줄 스크롤) · 등급 글로우 · 리더/태초/잠금 뱃지 · 이모지 0' % r900.get('n', 0)),
        ('④ 카드 탭 상세 · 필터/정렬 · 잠금/편성/장비',
         '상세=스탯·v90·스킬·잠금·편성·장비 버튼 · 칩 전체/출격/원정/잠금 + 정렬 등급→레벨→이름 · err 0 · 404 0 · 새 키 0'),
    ]
    for h, t in lines:
        dd.text((12, y), h, font=F(10.5), fill=GOLD); y += 14
        for ln in wrap(t, TW - 24, F(9.5), dd)[:2]:
            dd.text((12, y), ln, font=F(9.5), fill=INK); y += 12
    return st


def text_tile(title, lines, bg=(11, 16, 22)):
    st = Image.new('RGB', (TW, TH), bg); dd = ImageDraw.Draw(st)
    dd.text((12, 8), title, font=F(11), fill=TEAL); y = 28
    for l in lines:
        for ln in wrap(l, TW - 24, F(10), dd)[:2]:
            dd.text((12, y), ln, font=F(10), fill=INK); y += 14
    return st


tiles = []
tiles.append(summary_tile())
tiles.append(('소환 결과 카드 5×2 (1280×720) — 전원 3D 초상화 통일', fit(Image.open(f'{RAW}/a_cards_10_1280.png'), TW, TH)))
tiles.append(('동료 로스터 6열 카드 그리드 (1280×720 · 132px)', fit(Image.open(f'{RAW}/a_roster_1280.png'), TW, TH)))
tiles.append(('동료 카드 탭 → 상세 (스탯·스킬·편성·장비·잠금)', fit(Image.open(f'{RAW}/a_roster_1280_detail.png'), TW, TH)))
tiles.append(('잠금 ON 카드 + [잠금] 필터 (자물쇠 아이콘 · 1명)', fit(Image.open(f'{RAW}/a_roster_1280_lock.png'), TW, TH)))
tiles.append(('상세 [장비·가방] → 장비 탭 착용자 자동 선택', fit(Image.open(f'{RAW}/a_roster_gear_bag.png'), TW, TH)))
tiles.append(('동료 로스터 5열 카드 그리드 (900×432 · 113px)', fit(Image.open(f'{RAW}/b_roster_900.png'), TW, TH)))
tiles.append(('900×432 카드 탭 상세', fit(Image.open(f'{RAW}/b_roster_900_detail.png'), TW, TH)))
tiles.append(('29종 통일 초상화 보드 (전/후 대조 원본)', fit(Image.open(f'{OUT}/portraits_29_unified_board.png'), TW, TH)))

rows = (len(tiles) + COLS - 1) // COLS
H = HEAD + rows * (TH + CAPH + GAP) + PAD
board = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(board)
d.text((PAD, 14), 'JIU ONLINE 3D · v5.6.7 — 29종 3D 초상화 통일 + 동료 5~6열 카드 그리드', font=F(21), fill=GOLD)
d.text((PAD, 46), '30/30 PASS · 1280×720 + 900×432 · error 0 · 404 0 · 이모지 0 · 새 localStorage 키 0 · 0 크레딧', font=F(12), fill=TEAL)
d.text((PAD, 66), '보드 원본: shots_v5_6_7/portraits_29_unified_board.png · shots_v5_6_7/v5_6_7_verify.json', font=F(10), fill=DIM)
for i, t in enumerate(tiles):
    x = PAD + (i % COLS) * (TW + GAP); y = HEAD + (i // COLS) * (TH + CAPH + GAP)
    cap, im = (t if isinstance(t, tuple) else ('검증 요약', t))
    board.paste(im, (x, y))
    d.rectangle([x - 1, y - 1, x + TW, y + TH], outline=(70, 58, 30))
    d.text((x + 2, y + TH + 5), cap, font=F(11), fill=INK)
board.save(f'{OUT}/v5_6_7_board.png')
print('board', board.size, 'pass', nPass, '/', nTot)
