#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.8 검수 보드 — shots_v5_6_8/v5_6_8_board.png (A 30 + B 9 = 39 체크 병합 · v5_6_8_verify.json)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_8'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FONTB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT


def F(sz): return ImageFont.truetype(FONT, sz)
def FB(sz): return ImageFont.truetype(FONTB, sz)


BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

A = json.load(open(f'{OUT}/verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/verify_b.json', encoding='utf-8'))
LIVE = json.load(open(f'{OUT}/live_v568_report.json', encoding='utf-8'))
checks = {}
for nm, X in (('A', A), ('B', B)):
    for k, v in X['checks'].items():
        checks[k] = {'ok': bool(v['ok']), 'detail': v.get('detail'), 'suite': nm}
nPass = sum(1 for x in checks.values() if x['ok']); nTot = len(checks)
merged = {'checks': checks, 'passN': nPass, 'total': nTot, 'allPass': nPass == nTot,
          'fails': [k for k, v in checks.items() if not v['ok']],
          'suites': {nm: {'pass': sum(1 for v in X['checks'].values() if v['ok']), 'total': len(X['checks'])} for nm, X in (('A', A), ('B', B))},
          'live': {'LIVEPASS': LIVE.get('LIVEPASS'), 'checks': LIVE.get('checks'), 'http': LIVE.get('http')},
          'data': {'a': A.get('data', {}), 'b': B.get('data', {})}}
json.dump(merged, open(f'{OUT}/v5_6_8_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'checks': {k: v['ok'] for k, v in checks.items()}, 'fails': merged['fails'], 'passN': nPass, 'total': nTot, 'suites': merged['suites'],
           'live': merged['live']}, open(f'{OUT}/v5_6_8_verify_tight.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TW, TH = 400, 225
COLS, GAP, PAD, CAPH = 3, 14, 20, 30
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
HEAD = 96
PW = 300   # portrait cell

SHA = 'a0cb685'


def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), bg)
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


Ad = A.get('data', {}); Bd = B.get('data', {})


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 6
    dd.text((12, y), 'v5.6.8 검증  ' + str(nPass) + ' / ' + str(nTot) + ' PASS', font=FB(17), fill=GOLD if merged['allPass'] else RED); y += 24
    s = merged['suites']
    dd.text((12, y), 'A(1280×720) %d/%d · B(900×432) %d/%d · LIVE %s' % (s['A']['pass'], s['A']['total'], s['B']['pass'], s['B']['total'], 'PASS' if LIVE.get('LIVEPASS') else 'FAIL'), font=F(11), fill=TEAL); y += 18
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 6
    rows = [
        ('관문길 자산', '타일 10장 q90 1.54MB · 마스크·base 총 2.60MB'),
        ('①↔관문길 나룻배', '100 루멘 · 0.4초 페이드(400/400ms) · 부족 시 무료 회항'),
        ('P2 / P3', 'P2 → ② 잿빛 지하묘지 · P3 → ③ 백은의 성채 봉인 안내'),
        ('몬스터', 'Lv.10~15 5구역 · 전부 walk_mask=1 보행 영역'),
        ('셰이더', '① 동일 규약 · 바다·수관·잔디·여울 프로브 OK'),
        ('순간이동 주문서', '3,500 → 500 루멘 (실측 5분치 ~500)'),
        ('초상화', '카리나 중심 177→199px · 모르가나 클리핑 53→20px'),
        ('규약', '이모지 0 · 새 localStorage 키 0 · error 0 · 0 크레딧'),
    ]
    for k, v in rows:
        dd.text((12, y), k, font=FB(10), fill=GOLD)
        dd.text((12 + 92, y), v, font=F(9), fill=INK); y += 19
    dd.text((12, TH - 16), 'commit ' + SHA + ' · main=gh-pages · https://likeljh1113.github.io/jiu-3d-test/', font=F(9), fill=DIM)
    return st


PANELS = [
    ('raw/a_highway_dock_1280.png', '① 관문길 입장 — 선착장(P1) · 서쪽 갈림길 Lv.10~11 · 나룻배 100 루멘 · 상단 탭 3개'),
    ('raw/board_battle_1280.png', '관문길 전투 — 원형 광장 Lv.11~12 (고블린·오크·화염 코볼트 스폰 · walk_mask=1)'),
    ('raw/board_fade_mid_1280.png', '0.4초 페이드 — 암전 진행 중(수동 opacity 이징 · in 400ms / out 400ms)'),
    ('raw/board_p2_gate_1280.png', 'P2 석조 던전 입구 — ② 잿빛 지하묘지 성문 (Lv.12~13 · 0.4초 페이드)'),
    ('raw/board_p3_exit_1280.png', 'P3 우측 출구 — ③ 백은의 성채 봉인/준비 중 안내 토스트 (빈 화면 0)'),
    ('raw/board_worldmap_1280.png', '월드맵 — 핀 10 관문길 open · 구역 5개(Lv.10~15) · 자동 달리기 / 주문서 1장'),
    ('raw/b_highway_900.png', '900×432 폴드8 접은 커버 — 관문길 선착장 · 탭 3개 한 줄 · 미니맵 넘침 0'),
    ('raw/board_900_battle.png', '900×432 — 원형 광장 전투 · HUD/탭 한 줄 · error 0 · 404 0'),
    ('__SUMMARY__', 'v5.6.8 요약 · 39/39 PASS · LIVE PASS'),
]
PORT = [
    (f'{ROOT}/shots_v5_6_7/raw/portrait_karina.png', '카리나 BEFORE — 얼굴 중심 177.0px(좌측 치우침)'),
    ('raw/after_karina.png', '카리나 AFTER — ox -0.055 · 얼굴 중심 199.0px (중앙 200)'),
    (f'{ROOT}/shots_v5_6_7/raw/portrait_morgana.png', '모르가나 BEFORE — 좌측 백림 날림(클리핑 53px)'),
    ('raw/after_morgana.png', '모르가나 AFTER — rimi .60 · 클리핑 20px(좌측 4px)'),
]

rows_n = (len(PANELS) + COLS - 1) // COLS
rowA_h = HEAD
bodyA = rows_n * (TH + CAPH + GAP)
port_y = HEAD + bodyA + 8
port_h = PW + CAPH + 10
foot_h = 128
H = port_y + port_h + foot_h + PAD

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
# header
d.rectangle([0, 0, W, HEAD - 8], fill=(10, 14, 20))
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.8 — 관문길 2×5 독립 존 · 0.4초 페이드 · 나룻배 100 루멘', font=FB(24), fill=GOLD)
d.text((PAD, 46), '관문길(highway_1to3 2×5 v2) 실장(0 크레딧) · 3대 포탈(P1 나룻배·P2 지하묘지·P3 성채 안내) · Lv.10~15 · alive/water 셰이더 · 월드맵 핀 10 · 주문서 500 루멘 · 초상화 2장 교정', font=F(12), fill=INK)
d.text((PAD, 66), '1280×720 펼친 가로 + 900×432 폴드8 접은 커버 이중 검증 · A 30 + B 9 = %d/%d PASS · LIVE %s · 이모지 0 · 새 localStorage 키 0' % (nPass, nTot, 'PASS' if LIVE.get('LIVEPASS') else 'FAIL'), font=F(11), fill=TEAL)

# panels
for i, (p, cap) in enumerate(PANELS):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + GAP); y = HEAD + r * (TH + CAPH + GAP)
    if p == '__SUMMARY__':
        tile = summary_tile()
    else:
        tile = fit(Image.open(f'{OUT}/{p}'), TW, TH)
    img.paste(tile, (x, y))
    d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(70, 64, 40))
    d.text((x + 2, y + TH + 6), cap, font=F(11), fill=INK)

# portraits row (4 cols)
px = PAD
py = port_y
for p, cap in PORT:
    tile = fit(Image.open(p if os.path.isabs(p) else f'{OUT}/{p}'), PW, PW, bg=(9, 12, 18))
    img.paste(tile, (px, py))
    d.rectangle([px, py, px + PW - 1, py + PW - 1], outline=(70, 64, 40))
    d.text((px + 2, py + PW + 6), cap, font=F(11), fill=INK)
    px += PW + 14

# footer
fy = port_y + port_h + 2
d.line([(PAD, fy), (W - PAD, fy)], fill=(90, 74, 36))
d.text((PAD, fy + 6), 'LIVE 검증 — https://likeljh1113.github.io/jiu-3d-test/ HTTP %s · v5.6.8 in HTML %s · 관문길 자산 18/18 200 · 초상화 2/2 200 · LIVEPASS %s' % (LIVE.get('http', {}).get('status'), LIVE.get('http', {}).get('v568_in_html'), LIVE.get('LIVEPASS')), font=F(12), fill=GOLD)
lines = [
    '관문길 타일: 10조각 1075~1076×1512 · lossy WebP q90 · 합 1,538,512 B (원본 무손실 12,959,296 B → 모바일용 88% 절감 · PSNR 43.4dB) · 마스크 4종·alive base·minimap 포함 총 2,602,896 B',
    '포탈: P1 to_island 나룻배 100 루멘(루멘<100 → 무료 긴급 회항/선편 · 갇힘 0) · P2 to_catacomb → ②-1 상층 예배당 회랑 · P3 to_citadel → "③ 백은의 성채 — 아직 봉인된 관문입니다" 토스트 (맵 유지)',
    '순간이동 주문서: 3,500 → 500 루멘 (Lv.10~15 실측 킬당 루멘 16~26 · 단독 킬타임 orc 10.8s / hobgoblin 33.7s → 5분치 ~300~600 루멘의 중앙값 · 기존 3,500은 과가) · ①↔②↔관문길 1장',
    '① 태초의 섬 완전체 5×4 교체 여부: 미교체 — ① 본체(4×4 v3 · island_alive 셰이더 · 부두 스폰)는 그대로 유지하고, 부두 서쪽(0.452,0.884)에 나룻배 승선 지점만 추가 (안정성 우선)',
    '알려진 한계: 관문길 마스크는 수동 실측 폴리곤 초안(타일 v2 README 기준 · walk=0∩shade>0 = 0px 유지) · P3 ③ 백은의 성채 맵은 미실장(오픈 예정) · 주문서 500 루멘은 실측 기반 제안값',
]
yy = fy + 26
for ln in lines:
    d.text((PAD, yy), ln, font=F(10), fill=DIM); yy += 17

img.save(f'{OUT}/v5_6_8_board.png', optimize=True)
print('BOARD', img.size, os.path.getsize(f'{OUT}/v5_6_8_board.png'), 'PASS', nPass, '/', nTot, 'FAILS', merged['fails'])
