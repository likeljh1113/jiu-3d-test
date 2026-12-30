#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.10 검수 보드 — shots_v5_6_10/v5_6_10_board.png
   A(1280) 18 + B(900×432) 6 + LIVE 5 = 29 체크 병합 → v5_6_10_verify.json"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_10'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FONTB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
def F(sz): return ImageFont.truetype(FONT, sz)
def FB(sz): return ImageFont.truetype(FONTB, sz)

BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

A = json.load(open(f'{OUT}/verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/verify_b.json', encoding='utf-8'))
LIVE = json.load(open(f'{OUT}/live_v5610_report.json', encoding='utf-8'))
checks = {}; suites = {}
for nm, X in (('A', A), ('B', B)):
    for k, v in X['checks'].items():
        checks[k] = {'ok': bool(v['ok']), 'detail': v.get('detail'), 'suite': nm}
for k, v in (LIVE.get('checks') or {}).items():
    checks[k] = {'ok': bool(v['ok']), 'detail': v.get('detail'), 'suite': 'LIVE'}
nPass = sum(1 for x in checks.values() if x['ok']); nTot = len(checks)
suites = {'A': {'pass': A['meta']['pass'], 'total': A['meta']['pass'] + A['meta']['fail'], 'label': '1280'},
          'B': {'pass': B['meta']['pass'], 'total': B['meta']['pass'] + B['meta']['fail'], 'label': '900×432'},
          'LIVE': {'pass': sum(1 for v in (LIVE.get('checks') or {}).values() if v['ok']), 'total': len(LIVE.get('checks') or {}), 'label': 'LIVE'}}
merged = {'checks': checks, 'passN': nPass, 'total': nTot, 'allPass': nPass == nTot,
          'fails': [k for k, v in checks.items() if not v['ok']], 'suites': suites,
          'live': {'LIVEPASS': LIVE.get('LIVEPASS'), 'http': LIVE.get('http'), 'assets_ok': LIVE.get('assets_ok'), 'assets_summary': LIVE.get('assets_summary')}}
json.dump(merged, open(f'{OUT}/v5_6_10_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

Ad = A.get('data', {}); Bd = B.get('data', {})
LIVE_OK = 'PASS' if LIVE.get('LIVEPASS') else 'FAIL'
SHA = 'd179014'
af = (Ad.get('auto_return') or {}).get('final') or {}
rs = af.get('restock') or {}
cat = Ad.get('cathedral') or {}
ms = Ad.get('mini_status') or {}
gw = Ad.get('gear_wheel') or {}
TW, TH = 400, 225
COLS, GAP, PAD, CAPH = 3, 14, 20, 30
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
HEAD = 112


def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), bg)
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 6
    dd.text((12, y), 'v5.6.10 검증  ' + str(nPass) + ' / ' + str(nTot) + ' PASS', font=FB(17), fill=GOLD if merged['allPass'] else RED); y += 24
    dd.text((12, y), 'A %d/%d · B %d/%d · LIVE %d/%d · HTTP %s · 자산 %s' % (suites['A']['pass'], suites['A']['total'], suites['B']['pass'], suites['B']['total'], suites['LIVE']['pass'], suites['LIVE']['total'], LIVE.get('http', {}).get('status'), LIVE.get('assets_summary')), font=F(8), fill=TEAL); y += 15
    dd.text((12, y), '0 크레딧 · error 0 · 404 0 · 이모지 0 · 새 localStorage 키 0 · 커밋 %s' % SHA, font=F(9), fill=DIM); y += 14
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 5
    rows = [
        ('#1 ① 완전체', '5×4 20조각 비정형 · mask 2464×1386 · walk∩shade 0'),
        ('#1 관문길', 'HQ 마스크 교체 · walk=0∩shade>8 = 0px'),
        ('#1 ③ 성채', '31조각 5×5+3×2 · Lv.10~38 5구역 · P3 개방'),
        ('#9 NPC 3종', '①③ 6명 · 이름표 · 무기 새로고침 3/3 · tier 1/2'),
        ('#8 자동 귀환', '보충 +%s · −%s 루멘 · 복귀 %s' % (rs.get('bought'), rs.get('spent'), af.get('end'))),
        ('#5+#7 미니창', '하단 도크 위 · EXP %s · 바 %s' % (ms.get('expText'), '%spx' % ms.get('expTrackH'))),
        ('#6 장비 휠', '슬롯 %spx(1.3×) · 반지름 %s%%(0.74×)' % (gw.get('w'), round(100 * 31.2 / 42, 1))),
        ('#11 2버튼', '자동 이동(무료) / 순간이동 500 루멘'),
        ('#2·#4 대성당', '룬 회전 0 · 배우 %s명 접지 %s · 그림자 %s' % (cat.get('count'), cat.get('runeRot'), 'ON' if any(a.get('shadow') for a in (cat.get('actors') or [])) else 'OFF')),
        ('#3 다시소환', '[10회 다시 소환 10장] 원탭 · 연속 10연차'),
    ]
    for k, v in rows:
        dd.text((10, y), k, font=FB(9), fill=GOLD)
        dd.text((10 + 78, y), v, font=F(8), fill=INK); y += 16
    return st


PANELS = [
    ('__IMG__', 'raw/a_island_complete_1280.png', '① 태초의 섬+마을 완전체 5×4 (20조각) · 3배 대교→우물 광장·상점·여관·부두 심리스 · alive/water 셰이더'),
    ('__IMG__', 'raw/a_npc_island_1280.png', '① 태초 마을 NPC 3종(물약·스킬북·무기 상인) — 65본 재활용 · 부유 이름표 · 탭 → 상점'),
    ('__IMG__', 'raw/a_shop_weapon_1280.png', '#9 무기 상인 — 5등급 랜덤 진열 6칸 · 스탯/가격 확인 후 구매 · [새로고침 3/3] 자정 KST 리셋'),
    ('__IMG__', 'raw/a_shop_weapon_citadel_1280.png', '③ 백은 마을 무기 상인 — 마을 티어 2 (고등급 확률 UP · 희귀 이상 진열)'),
    ('__IMG__', 'raw/a_citadel_village_1280.png', '③ 백은의 성채 v3 HQ v3 — 분수 광장·시장 상점가·대장장이, 백은 마을 NPC 3종(스킬북·물약·무기)'),
    ('__IMG__', 'raw/a_autoreturn_restock_1280.png', '#8 자동 귀환 — 물약 0+AUTO ON → 백은 마을 물약 상인 자동 보충(+%s · −%s) → 직전 사냥터 복귀' % (rs.get('bought'), rs.get('spent'))),
    ('__IMG__', 'raw/a_mini_status_1280.png', '#5+#7 미니 상태창 하단(도크 바로 위 중앙~좌측 1열) + 얇은 황금 EXP 바 %s — 겹침 0' % ms.get('expText')),
    ('__IMG__', 'raw/a_gear_wheel_1280.png', '#6 장비 휠 리니지W 밀집 비율 — 슬롯 64→83px(1.3×) · 링 반지름 42→31.2%(0.74×)'),
    ('__IMG__', 'raw/a_travel_choice_1280.png', '#11 사냥터 선택 → 즉시 워프 금지 · [자동 이동(무료 · 경로/포탈/나룻배)] / [순간이동(500 루멘)] 2버튼'),
    ('__IMG__', 'raw/a_cathedral_1280.png', '#2+#4 10연차 대성당 — 룬 회전 0(%s 발광) · 10명 접지 · 타원 그림자 · 직업별 히어로 스탠스' % cat.get('highest')),
    ('__IMG__', 'raw/a_summon_result_1280.png', '#3 소환 결과 [10회 다시 소환 10장] 원탭 버튼 (시트 푸터 · 결과 유지 연속 10연차)'),
    ('__IMG__', 'raw/b_citadel_900x432.png', '900×432 폴드8 접은 커버 — ③ 백은의 성채 · 탭 4개 한 줄 · 미니 상태창 겹침 0'),
    ('__IMG__', 'live_v5610_citadel.png', '라이브 캡처 — ③ 백은의 성채 순간이동 입장 (LIVEPASS %s · HTTP %s · 자산 200)' % (LIVE_OK, LIVE.get('http', {}).get('status'))),
    ('__SUMMARY__', '', 'v5.6.10 요약 · %d/%d PASS · LIVE %s' % (nPass, nTot, LIVE_OK)),
]
rows_n = (len(PANELS) + COLS - 1) // COLS
bodyA = rows_n * (TH + CAPH + GAP)
foot_h = 118
H = HEAD + bodyA + foot_h + PAD
img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, HEAD - 8], fill=(10, 14, 20))
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.10 — #1~#11 대통합 (0 크레딧)', font=FB(23), fill=GOLD)
d.text((PAD, 46), '① 태초의 섬+마을 완전체 5×4 · ③ 백은의 성채 개방(Lv.10~38) · 마을 NPC 3종+무기 랜덤 상점 · 자동 귀환 루프 · 하단 미니 상태창+EXP · 장비 휠 1.3×', font=F(11), fill=INK)
d.text((PAD, 64), '② 사냥터 2버튼 이동(자동/순간이동 500 루멘) · 10연차 대성당 리메이크(접지·그림자·룬·스탠스) · [10회 다시 소환] · 초록 물약병 아이콘 · 0 크레딧', font=F(11), fill=INK)
d.text((PAD, 84), '1280×720 A %d/%d · 900×432 B %d/%d · LIVE %d/%d = %d/%d PASS · LIVE %s · HTTP %s · error 0 · 404 0 · 이모지 0 · 새 localStorage 키 0'
       % (suites['A']['pass'], suites['A']['total'], suites['B']['pass'], suites['B']['total'], suites['LIVE']['pass'], suites['LIVE']['total'], nPass, nTot, LIVE_OK, LIVE.get('http', {}).get('status')), font=F(11), fill=TEAL)
for i, P in enumerate(PANELS):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + GAP); y = HEAD + r * (TH + CAPH + GAP)
    if P[0] == '__SUMMARY__':
        tile, cap = summary_tile(), P[2]
    else:
        tile, cap = fit(Image.open(f'{OUT}/{P[1]}'), TW, TH), P[2]
    img.paste(tile, (x, y))
    d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(70, 64, 40))
    d.text((x + 2, y + TH + 6), cap if len(cap) <= 47 else cap[:46] + '…', font=F(9), fill=INK)
fy = HEAD + bodyA - GAP + 6
d.line([(PAD, fy), (W - PAD, fy)], fill=(90, 74, 36))
d.text((PAD, fy + 6), 'LIVE — https://likeljh1113.github.io/jiu-3d-test/ · HTTP %s · LIVEPASS %s · main = gh-pages (커밋 %s) · 자산 island %s · citadel %s · highway %s · 모듈 %s'
       % (LIVE.get('http', {}).get('status'), LIVE_OK, SHA, LIVE.get('assets_summary', {}).get('island'), LIVE.get('assets_summary', {}).get('citadel'), LIVE.get('assets_summary', {}).get('highway'), LIVE.get('assets_summary', {}).get('mod')), font=F(11), fill=GOLD)
lines = [
    '① 5×4 20조각 비정형 타일(9,856×5,544) · 마스크 2464×1386(walk 57.46% · walk∩shade 0) · alive/flow 셰이더 교체 · 구역 8개(부두→오크 야영지 Lv.1~13) 앵커/스폰/나룻배 실측 재좌표',
    '#1 관문길 highway_v2 HQ 마스크 교체 (walkable/shade/alive/water/alive_base · walk=0∩shade>8 = 0px · portals.json 동일) · ③ 백은의 성채 31조각(5,376×3,024 · 비정형 5×5 본성+3×2 보스 회랑) · Lv.10~38 5구역 · 관문길 P3 → 0.4초 페이드 입장 · 서쪽 입구(to_highway) 복귀',
    '#9 마을 NPC 3종 = 물약·스킬북·무기 상인 (① 태초 마을 · ③ 백은 마을) · 물약 1/5/20팩 · 스킬북 일반 5,000/매직 10,000 루멘 등급별 일 1회 · 무기 5등급 랜덤 6칸 진열(tier1 일반 위주 → tier2 매직·희귀·영웅 UP) · 새로고침 3/3 자정 KST 리셋 · 구매 시 가방 반영',
    '#8 AutoReturnFSM: 물약 0(또는 HP 위험) + AUTO ON → 가까운 마을(talking_island/silver_citadel) → 물약 상인 자동 보충(팩 최저가 DP 50개 −1,320 루멘) → 직전 사냥터 좌표 자동 복귀 · 연속 5회 가드 · 초록 물약병 아이콘 교체(부활 주문서 아이콘 유지)',
    '#11 사냥터 탭/월드맵 구역 → 2버튼 모달 · 자동 이동은 물리 포탈/나룻배 경로 주행(지하묘지 탈출은 순간이동만) · 순간이동 500 루멘 즉시 워프 · #2+#4 cathedral_reveal_v5610 최종본(data 1da7f2af · spec df0cdf17) · error 0 · 404 0 · 이모지 0 · 0 크레딧',
]
yy = fy + 24
for ln in lines:
    d.text((PAD, yy), ln, font=F(9), fill=DIM); yy += 15
img.save(f'{OUT}/v5_6_10_board.png', optimize=True)
print('BOARD', img.size, os.path.getsize(f'{OUT}/v5_6_10_board.png'), 'PASS', nPass, '/', nTot, 'FAILS', merged['fails'])
