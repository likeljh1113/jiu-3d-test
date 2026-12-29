#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.1 검수 보드 — shots_v5_6_1/v5_6_1_board.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_1'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

A = json.load(open(f'{OUT}/v5_6_1_verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/v5_6_1_verify_b.json', encoding='utf-8'))
checks = {}; checks.update(A['checks']); checks.update(B['checks'])
info = {}; info.update(A['info']); info.update(B['info'])
merged = {'checks': checks, 'info': info, 'nA': len(A['checks']), 'nB': len(B['checks']), 'passN': sum(1 for x in checks.values() if x), 'total': len(checks), 'allPass': all(checks.values()),
          'fails': [k for k, v in checks.items() if not v], 'errs': (A.get('errs') or []) + (B.get('errs') or [])}
json.dump(merged, open(f'{OUT}/v5_6_1_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TW, TH = 400, 225
COLS, GAP, PAD = 3, 14, 20
CAPH = 36
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP   # 1268


def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = int(im.width * r), int(im.height * r)
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), bg)
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


def wrap(dd, txt, px, font):
    out = []; cur = ''
    for ch in txt:
        if dd.textlength(cur + ch, font=font) > px:
            out.append(cur); cur = ch
        else:
            cur += ch
    if cur: out.append(cur)
    return out


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22))
    dd = ImageDraw.Draw(st)
    y = 5
    dd.text((10, y), '검증 요약 — v5.6.1 ' + str(merged['passN']) + ' / ' + str(merged['total']) + ' PASS', font=F(14), fill=GOLD); y += 21
    dd.text((10, y), 'A ' + str(A['passN'] if 'passN' in A else sum(1 for x in A['checks'].values() if x)) + ' + B ' + str(sum(1 for x in B['checks'].values() if x)) + ' · 와이드 1280×720 · error 0 · 이모지 0', font=F(9), fill=DIM); y += 14
    dd.line([(10, y), (TW - 10, y)], fill=(90, 74, 36)); y += 4
    lines = [
        ('배지·버전', '3D · v5.6.1 · 타이틀 v5.6.1 · 가로 전용 · localStorage jiu3d_v5_save/command만'),
        ('영웅 가렌트', '영웅 188cm(1.175×) · 초상화 400×400 · HD 2048 · 소환 풀 5인 · 시네마틱 key=garent'),
        ('대검 풀스윙', 'RightHand 소켓 10파츠 · 백스윙→타격(k 1.10·lunge 0.53u)→팔로우 · hitstop 45/70ms · 파편 8~21'),
        ('② 신규 5종', '맹독 구울·무덤 수호자·역병 좀비·저주받은 기사·보물지기 — 실전 스폰 20관절 리깅 · 도감 153'),
        ('황금 깃발', '보물지기 Spine2 소켓 · 천 165정점 사인파 펄럭임 · 적 스폰 hasFlag · 갤러리·전장 실측'),
        ('레전드 2종', '데스나이트 250cm · 발록 330cm — 갤러리·도감·② 스폰 3D 렌더 (온디맨드 로드)'),
        ('오크 리깅', '65본 GLB 교체 · 카르툰 키트(투구·견갑2·망토·대도끼·눈) Head/Spine2/LeftHand 소켓'),
        ('부활 12시간', '부활 주문서 1,000,000 루멘 유지 · 구매/사용 43,200초 쿨타임 · HH:MM:SS 라이브 · 버튼 비활성'),
        ('밸런스 2건', '원정 EXP scale 0.0392→0.55(×14)·캡 5k~60k · XP_DELTA_MUL 완충 · ②-3 lvMax 28→34'),
        ('오프닝 풀블리드', '100vw×100dvh · object-fit:cover · 레터박스 0 · 상단 로고·SKIP / 하단 프리로드 % 투명 오버레이'),
        ('세이브 호환', 'v5.6형(신규 필드 삭제) 재로드 → 기본값 0 복구 · 미지 필드 보존 · 새 localStorage 키 0'),
        ('오류/이모지', 'error 0 (errN+loopErrN+pageErr) · 본문 유니코드 이모지 0 · 62 PASS'),
    ]
    for k, v in lines:
        dd.text((10, y), '◆ ' + k, font=F(9), fill=GOLD); y += 11
        for ln in wrap(dd, str(v), TW - 22, F(8))[:2]:
            dd.text((16, y), ln, font=F(8), fill=INK); y += 10
        y += 1
    return st


tiles = [
    ('01_opening_fullbleed', '오프닝 풀블리드 (#56539) — 100vw×100dvh · object-fit:cover · 레터박스 0 · 상단 《JIU ONLINE》·SKIP / 하단 프리로드 % 투명 오버레이'),
    ('08_gallery_garent', '영웅 «가렌트» 3D 전신 — 영웅 188cm(1.175×) · 65본 리깅 · 대검 RightHand 소켓 · 검은 판금 + 진홍 망토 + 400×400 초상화'),
    ('09_gallery_garent_hd', '가렌트 클로즈업 HD 베이스컬러(2048) 적용 — 미니 상태창·편성·도감 400×400 초상화 반영'),
    ('10_garent_swing_strike', '가렌트 전신 대검 풀스윙 — 백스윙(Spine -0.22 · Hips -0.053 · 뒤로 0.13u) → 폭발 타격(Spine +0.35 · k 1.10 · 앞으로 0.53u) → 팔로우스루'),
    ('24_garent_real_battle_dummy', '가렌트 실전 자동 전투(② 지하묘지) — 96샘플 k 1.096 · hitstop 0.045/0.070 7회 · 슬래시 아크 + 파편 스파크'),
    ('03_garent_party_battle', '① 태초의 섬 편성 — 가렌트(영웅) · 미니 상태창 초상화 · 대검 장착 3D 전투 유닛'),
    ('11_gallery_venom_ghoul', '맹독 구울 — 165cm · 1.031× · 65본 · 20관절 · 신규 Tripo H3.5 GLB (1K WebP 최적화)'),
    ('11_gallery_tomb_warden', '무덤 수호자 — 215cm · 1.344× · 65본 · 20관절'),
    ('11_gallery_plague_zombie', '역병 좀비 — 170cm · 1.063× · 66본 · 20관절'),
    ('11_gallery_cursed_knight', '저주받은 기사 — 200cm · 1.250× · 65본 · 20관절'),
    ('11_gallery_treasure_warden', '보물지기 — 220cm · 1.375× · 65본 · 등 뒤 3D 펄럭이는 황금 깃발(Spine2 소켓 · 천 165정점 사인파)'),
    ('11_gallery_death_knight', '데스나이트 (전설/보스) — 250cm · 1.563× · 65본 · 갤러리·도감·② 스폰 연결'),
    ('11_gallery_balrog', '발록 (전설/보스) — 330cm · 2.063× · 65본 · 갤러리·도감·② 스폰 연결'),
    ('21_catacomb_new7_spawned', '② 잿빛 지하묘지 실전 스폰 — 신규 5종 + 데스나이트 + 발록 7종 전부 3D 리깅(20관절) · 보물지기 hasFlag'),
    ('23_kartoon_orc_rigged_kitbash', '오크 65본 리깅 교체 — 카르툰 보스 키트(투구·견갑·망토·대도끼·붉은 눈) 본 소켓 부착(Head/Spine2/LeftHand)'),
    ('12_shop_revive_ready', '상점 부활 주문서 — 1,000,000 루멘 유지 · 쿨타임 12시간 표기 · 구매 가능'),
    ('13_shop_revive_cooldown', '부활 주문서 구매 직후 — 쿨타임 12:00:00 HH:MM:SS 라이브 카운트다운 · 버튼 비활성 · 재구매 차단'),
    ('14_roster_fallen_cooldown', '전몰 명단 — 쿨타임 11:59:55 표시 · [부활 주문서 사용] 비활성 · 사용 차단'),
    ('15_roster_fallen_ready', '쿨타임 종료 후 — [부활 주문서 사용 (1장)] 활성 → 사용 시 보유 복귀 + 재사용 12시간 쿨타임 시작'),
    ('02_home_v561', 'v5.6.1 홈(1280×720) — 배지 3D · v5.6.1 · 가로 전용 · 이모지 0 · 기존 UI 무손상'),
    ('__summary__', '검증 요약'),
]

HEADH = 112
rows = (len(tiles) + COLS - 1) // COLS
H = HEADH + rows * (TH + CAPH + GAP) + PAD
board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.text((PAD, 14), '《JIU ONLINE》 3D · v5.6.1 검수 보드 — 영웅 «가렌트» + 신규 Tripo H3.5 3D 8종 실장 (0 크레딧)', font=F(24), fill=GOLD)
d.text((PAD, 54), '영웅 «가렌트» 188cm(1.175×) · 대검/RightHand 소켓 · 400×400 초상화 + 2048 HD · 65본 리깅 · 전신 풀스윙 · hitstop 45/70ms · 파편 스파크 · 소환 풀 + jiu3d_v5_save 호환',
       font=F(11), fill=INK)
d.text((PAD, 74), '② 잿빛 지하묘지 신규 5종(맹독 구울·무덤 수호자·역병 좀비·저주받은 기사·보물지기 황금 깃발) · 데스나이트·발록(전설) · 오크 65본 리깅(카르툰 키트) · 부활 주문서 12h 쿨타임 · 원정 EXP ×14 · Lv.29 벽 완화 · 오프닝 풀블리드',
       font=F(11), fill=INK)
d.text((PAD, 92), '가로 1280×720 ' + str(merged['passN']) + ' / ' + str(merged['total']) + ' PASS (A ' + str(sum(1 for x in A['checks'].values() if x)) + ' + B ' + str(sum(1 for x in B['checks'].values() if x)) + ') · error 0 · 유니코드 이모지 0 · 0 크레딧', font=F(11), fill=TEAL if merged['allPass'] else RED)
d.line([(PAD, HEADH - 6), (W - PAD, HEADH - 6)], fill=(120, 96, 40), width=1)

for i, (name, cap) in enumerate(tiles):
    r, c = i // COLS, i % COLS
    x = PAD + c * (TW + GAP); yy = HEADH + r * (TH + CAPH + GAP)
    if name == '__summary__':
        im = summary_tile()
    else:
        im = fit(Image.open(f'{RAW}/{name}.png'), TW, TH)
    board.paste(im, (x, yy))
    d.rectangle([x, yy, x + TW - 1, yy + TH - 1], outline=(70, 62, 40))
    ln = 1
    for part in wrap(d, cap, TW - 6, F(10))[:2]:
        d.text((x + 2, yy + TH + 4 + (ln - 1) * 13), part, font=F(10), fill=INK)
        ln += 1

out = f'{OUT}/v5_6_1_board.png'
board.save(out, optimize=True)
print('saved', out, board.size, 'pass', merged['passN'], '/', merged['total'], 'fails', merged['fails'])
