#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6 검수 보드 — shots_v5_6/v5_6_board.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

rep = json.load(open(f'{OUT}/v5_6_verify.json', encoding='utf-8'))
checks = rep['checks']; info = rep['info']

TW, TH = 400, 225
COLS, GAP, PAD = 3, 14, 20
CAPH = 34
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP   # 1268
HF_W, HF_H = 236, 150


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
    y = 6
    dd.text((10, y), '검증 요약 — v5.6 ' + rep['passN'] + ' PASS', font=F(15), fill=GOLD); y += 22
    dd.text((10, y), '와이드 1280×720 전용 · 세로 432×900 회전 안내 1컷', font=F(10), fill=DIM); y += 15
    dd.line([(10, y), (TW - 10, y)], fill=(90, 74, 36)); y += 5
    lines = [
        ('가로 전용', '1280×720 오버레이 숨김 · 세로 432×900 → "가로로 돌려 주세요" 1장 (탭 무시 0 · 가로 회전 자동 해제)'),
        ('v90 사망·부활', '동료 전몰 24h 유예(23:59:55) · 부활 주문서 1,000,000 루멘 구매→사용 복귀 · 24h 경과 영구 소멸(장비 1개 회수) · 리더 마스터의 축복(경험치 -22=10%) 3초 부활'),
        ('분신 뒤뚱거림', '7초 400샘플 후보 전환 0회(히스테리시스) · 감속 구간 walkSpeed↔curSpd 1:1 (maxDev 0.001 · 1.0→0.17)'),
        ('아지트', '부동산 6등급·방 10개 · 500,000 루멘 구매(tier 1) · 자율 수련 자연 틱 ✓ · 미니 상태창 아지트 버프 2개'),
        ('도감 153종', '마스터 JSON 153종 · 슬라임 10/10 등록→수령 HP+10 · 전설 데스나이트 HP+80·STR+3·ATK+3·AC-2 (합 90 1:1 보정)'),
        ('합성·퀘스트', '아바타 4→1 천장 강제 성공 · 일괄 2회 · 스킬북 3→1 · 동료 재료 투입 · 후보 5장 하사→완료→보상 · 하루 3회 제한'),
        ('원형 장비 휠', '투명(rgba 0) · 슬롯 10 · 이름 0(아이콘 +0만) · 호버 상세 5액션 · SET1↔2 교체 · 강화/분해 실동작 · 도감 이동'),
        ('오토 물약 4종', '빨/주/홍/맑/초록 4버튼 · AUTO 토글 · 주홍 HP 20% 자동 · 빨강 HP 40% 자동 · 맑은 토글 · 수동 복용'),
        ('소환 연출', '7초 성물 영상(전설 1.25×) → 3D 신전 룬 마법진 스테이지(영웅 벨라 등장) → 건너뛰기 · doSummon 연동'),
        ('타격감 #56073/76/84', 'envWind 0→0.28 깊은 예측 · envStrike 0.46=1.06 / 0.50=1.098 오버슈트 → 1.0 팔로우스루 · 깊은 백스윙 Spine -28.5°·Hips -0.051·무릎 · 풀스윙 +38.9°·lunge 0.62u'),
        ('임팩트', '일반 hitstop 45ms · 콤보3 70ms · 펀치 0.05/0.07 · 화이트 플래시+충격 링 3 + 3D 파편 8/13 + 아크 2/3 + 불티'),
        ('오류/이모지', 'error 0 (errN ' + str(rep['final']['errN']) + '+' + str(rep['final']['loopErrN']) + '+' + str(rep['final']['pageErrN']) + ') · 신규 UI 이모지 0 · 저장키 jiu3d_v5_save/command/codex_synth만'),
    ]
    for k, v in lines:
        dd.text((10, y), '◆ ' + k, font=F(9), fill=GOLD); y += 11
        for ln in wrap(dd, str(v), TW - 22, F(8))[:2]:
            dd.text((16, y), ln, font=F(8), fill=INK); y += 10
        y += 1
    return st


# ── 1) 타격감 연속 프레임 (확대 크롭) ──
hf_items = [
    ('crop_hf_windup', '① 공격 직전 깊은 백스윙 p=0.27 — Spine -28.5° · 상체 뒤로 젖힘 · Hips -0.051 웅크림(무릎 굽힘) · 뒤로 -0.10u'),
    ('crop_hf_strike_pose', '② 폭발적 풀스윙 p=0.47 — Spine +38.9°(35~45°) · Hips -0.060 · 앞으로 lunge 0.622u · 오버슈트 k=1.072 · 넓은 3D 슬래시 아크'),
    ('crop_hf_strike_impact', '③ 타격 순간 — 강한 화이트 임팩트 플래시 + 백열/등급색 확산 충격 링 + hitstop 45ms · 미세 카메라 펀치 0.050 · 아크 2'),
    ('crop_hf_strike_impact2', '④ 타격 0.6초 후 — 묵직한 3D 파편 스파크(사면체 쐐기 8~13개) 회전 비산·바운스 + 불티 · 데미지 103'),
    ('crop_hf_follow', '⑤ 묵직한 팔로우스루 p=0.62 — k=1.036 홀드 · Spine +35.2° 유지 · lunge 0.60u (발 미끄러짐 없음)'),
]


def make_hf_tile(name, cap, idx):
    st = Image.new('RGB', (HF_W, HF_H + 26), (11, 16, 22))
    im = fit(Image.open(f'{RAW}/{name}.png'), HF_W, HF_H)
    st.paste(im, (0, 0))
    dd = ImageDraw.Draw(st)
    dd.rectangle([0, 0, HF_W - 1, HF_H - 1], outline=(150, 122, 56))
    for i, ln in enumerate(wrap(dd, cap, HF_W - 8, F(9))[:2]):
        dd.text((3, HF_H + 2 + i * 12), ln, font=F(9), fill=INK)
    return st


# ── 2) 기능 타일 ──
tiles = [
    ('01_home_wide', 'v5.6 홈(와이드 1280×720) — 배지 3D·v5.6 · 우상단 도감/합성/퀘스트 · 하단 메달리온 물약·장비·아지트'),
    ('02_codex_ready_claim', '도감(정수 153종) — 슬라임 정수 10/10 등록 완료 → [보상 받기] 활성 · 153종 카드'),
    ('03_codex_claimed', '도감 수령 — 영구 보너스 HP +10 적용 (전설 5종 마스터 HP+80 1:1 보정)'),
    ('04_synth_result', '합성 — 아바타 4장 → 매직 1장 (천장 10회 강제 성공 · 보유 명단 합류)'),
    ('05_synth_avatar', '합성 화면 — 대기함 4장 선택 · 등급 칩 · 보유 동료 [재료로 넣기]'),
    ('06_quest_completed', '일일 퀘스트 — 후보 5장 · 하사 → 진행 → [완료] 보상 지급'),
    ('07_quest_active', '일일 퀘스트 — 수행 중 3개 · 진행도 바 · 남은 시간 · 하루 3회 제한'),
    ('08_agit_sheet', '아지트/여관방 — 부동산 6등급(지방 10평~서울 60평) · 방 10개 · 스태미나 · 자율 수련'),
    ('09_agit_bought', '아지트 구매 — 지방·매직 18평 500,000 루멘 → 훈련장 해금(방 4/10) · 리더 적극 지지 ON'),
    ('10_agit_mini_buff', '훈련장 자율 수련 — 자동 틱 진행 · 미니 상태창 아지트 버프(ag-bf)'),
    ('11_wheel_detail', '리니지W 원형 장비 휠 — 투명 · 아이콘+강화 수치만 · 호버 슬림 상세(강화/세공/분해/도감/버리기) · SET 1/2'),
    ('12_potion_pop', '오토 물약 4종 — 빨강·주홍·맑은·초록 (지휘 % 기준 · AUTO ON/OFF · 탭 복용)'),
    ('14_roster_fallen', '전몰 명단 · 24시간 유예 — 카운트다운 23:59:55 · [부활 주문서 사용 (1장)] · 상점 1,000,000 루멘'),
    ('13_shop_revive_scroll', '상점 — 빨강·주홍·맑은·초록 물약 · 부활 주문서(성녀 제작 · 1,000,000 루멘) 섹션'),
    ('15_summon_video', '소환 연출 — 7초 성물 영상(등급별 배속: 전설 1.25× · 히든 1.75×) + [건너뛰기]'),
    ('16_summon_stage', '소환 연출 — 3D 신전 바닥 룬 마법진 + 빛기둥 + 실제 3D 영웅 등장(벨라)'),
    ('18_portrait_rotate', '세로 432×900 → 회전 안내 1장 "가로로 돌려 주세요" (탭 무시 0 · 가로 회전 시 자동 해제)'),
    ('__summary__', '검증 요약'),
]

HF_TILE_H = HF_H + 26
HEADH = 118
HF_SECT = 30 + HF_TILE_H + 26
rows = (len(tiles) + COLS - 1) // COLS
H = HEADH + HF_SECT + rows * (TH + CAPH + GAP) + PAD

board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.text((PAD, 16), '《JIU ONLINE》 3D · v5.6 검수 보드 — 가로 전용 대통합 + «온 힘을 다해 휘두르는» 타격감', font=F(24), fill=GOLD)
d.text((PAD, 58), '가로 전용(회전 안내 1장) · 2D v90 사망/부활(전몰 24h 유예→영구 소멸 · 100만 루멘 부활 주문서) · 세이렌 분신 히스테리시스/1:1 · 아지트/여관방 · 도감(정수 153종)/합성/일일 퀘스트 · 리니지W 원형 장비 휠 · 오토 물약 4종 · 소환 연출(성물 7초 + 3D 룬) · 0 크레딧',
       font=F(11), fill=INK)
d.text((PAD, 78), '추가 디렉팅 #56073/#56076/#56084 — 깊은 예비 동작(windup 0→0.28) · expo 급가속 후려침(0.28→0.46) · 오버슈트/팔로우스루 · Spine 비틀림 ±35~45° · Hips dip · lunge · hitstop 45/70ms · 카메라 펀치 · 화이트 플래시 + 충격 링 + 3D 파편',
       font=F(11), fill=INK)
d.text((PAD, 96), '가로 1280×720 ' + rep['passN'] + ' PASS · error 0 · 유니코드 이모지 0 (단색 금선 SVG) · 와이드 전용', font=F(11), fill=TEAL if rep['allPass'] else RED)
d.line([(PAD, HEADH - 8), (W - PAD, HEADH - 8)], fill=(120, 96, 40), width=1)

# 타격감 섹션
y = HEADH
d.text((PAD, y), '타격감 연속 프레임 — 공격 직전 깊은 백스윙 → 타격 순간(온 힘 풀스윙 + 화이트 플래시 + 확산 충격 링 + 3D 파편 스파크) → 묵직한 팔로우스루 (확대 크롭)', font=F(13), fill=GOLD)
y += 26
for i, (nm, cap) in enumerate(hf_items):
    x = PAD + i * (HF_W + (W - PAD * 2 - HF_W * 5) // 4)
    board.paste(make_hf_tile(nm, cap, i), (x, y))
y += HF_TILE_H + 14
d.line([(PAD, y), (W - PAD, y)], fill=(80, 68, 36), width=1)
y += 10

# 기능 타일 그리드
y0 = y
for i, (name, cap) in enumerate(tiles):
    r, c = i // COLS, i % COLS
    x = PAD + c * (TW + GAP); yy = y0 + r * (TH + CAPH + GAP)
    if name == '__summary__':
        im = summary_tile()
    elif name == '18_portrait_rotate':
        st = Image.new('RGB', (TW, TH), (5, 8, 11))
        pim = Image.open(f'{RAW}/{name}.png').convert('RGB')
        ph = TH - 10; pw = int(pim.width * ph / pim.height)
        st.paste(pim.resize((pw, ph), Image.LANCZOS), (8, 5))
        dd = ImageDraw.Draw(st)
        dd.text((pw + 22, 20), '가로 전용 (Landscape-Only)', font=F(15), fill=GOLD)
        for j, ln in enumerate(wrap(dd, '세로(innerHeight > innerWidth) 감지 시 풀스크린 딥 옵시디언 회전 안내 카드 1장', TW - pw - 40, F(10))[:3]):
            dd.text((pw + 22, 48 + j * 15), ln, font=F(10), fill=INK)
        for j, ln in enumerate(wrap(dd, '탭으로 무시 옵션 없음 · 가로 회전 시 자동 해제 (432×900 실측)', TW - pw - 40, F(10))[:3]):
            dd.text((pw + 22, 104 + j * 15), ln, font=F(10), fill=TEAL)
        im = st
    else:
        im = fit(Image.open(f'{RAW}/{name}.png'), TW, TH)
    board.paste(im, (x, yy))
    d.rectangle([x, yy, x + TW - 1, yy + TH - 1], outline=(70, 62, 40))
    ln = 1
    for part in wrap(d, cap, TW - 6, F(10))[:2]:
        d.text((x + 2, yy + TH + 4 + (ln - 1) * 13), part, font=F(10), fill=INK)
        ln += 1

out = f'{OUT}/v5_6_board.png'
board.save(out, optimize=True)
print('saved', out, board.size)
