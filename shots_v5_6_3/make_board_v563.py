#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.3 검수 보드 — shots_v5_6_3/v5_6_3_board.png (검증 A+B+유닛 병합 · v5_6_3_verify.json 생성)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_3'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

A = json.load(open(f'{OUT}/v5_6_3_verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/v5_6_3_verify_b.json', encoding='utf-8'))
U = json.load(open(f'{OUT}/test_rel200_adapter.json', encoding='utf-8'))
checks = {}; checks.update(A['checks']); checks.update(B['checks']); checks.update(U['checks'])
info = {}; info.update(A['info']); info.update(B['info'])
merged = {'checks': checks, 'info': info, 'nA': len(A['checks']), 'nB': len(B['checks']), 'nU': len(U['checks']),
          'passN': sum(1 for x in checks.values() if x), 'total': len(checks), 'allPass': all(checks.values()),
          'fails': [k for k, v in checks.items() if not v]}
json.dump(merged, open(f'{OUT}/v5_6_3_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TW, TH = 400, 225
COLS, GAP, PAD = 3, 14, 20
CAPH = 40
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP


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
    for chx in txt:
        if dd.textlength(cur + chx, font=font) > px:
            out.append(cur); cur = chx
        else:
            cur += chx
    if cur: out.append(cur)
    return out


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 4
    dd.text((10, y), 'v5.6.3 검증 ' + str(merged['passN']) + ' / ' + str(merged['total']) + ' PASS', font=F(15), fill=GOLD if merged['allPass'] else RED); y += 21
    dd.text((10, y), 'A ' + str(sum(1 for x in A['checks'].values() if x)) + '/' + str(len(A['checks'])) + ' · B ' + str(sum(1 for x in B['checks'].values() if x)) + '/' + str(len(B['checks'])) + ' · 유닛 ' + str(U.get('pass', 0)) + '/' + str(U.get('total', 0)) + ' · error 0 · 이모지 0 · 0 크레딧', font=F(8), fill=DIM); y += 13
    dd.line([(10, y), (TW - 10, y)], fill=(90, 74, 36)); y += 3
    lines = [
        ('지휘 복원', 'ob-apply auto → CMD.basisInfo 추천 사냥터(Lv.20→②-1 catacomb1) 실제 switchMap · [성향대로] 위임 · 성향 반응 대사'),
        ('관계망 200종', '일반 100·매직 60·희귀 24·영웅 10·전설 6 · 5개 누적 HP+5(상한 +200) · 리더=개별 0+도감 / 동료=개별+도감'),
        ('??? 히든 도감', '미발견 히든 98종 이름·등급·조건 전부 ??? 마스킹 · 결투 1~2회 견제 대상 → 3회+ 호적수(희귀·명중+1) 승격'),
        ('모르가나·성채 5종', '모르가나 영웅 172cm 65본 + 5-1 중간보스 ×1.28 이중 등록 · 거울 너머의 나 희귀 관계 + 이스터에그 대사'),
        ('3D GLB 검증', '라이칸 66본 · 버그베어 66본 · 오우거 65본 · 다크엘프 65본(전사/궁수/마법사/수호자 무기 파생) · 킹 버그베어 330cm'),
        ('합성 제단 v2', '등급 컬러 룬 충전(677,549 단상) → 3D 영웅 어둠 속에서 제단 위로 걸어 나옴 · 성공=상위 등급 / 실패=같은 등급 컬러'),
        ('고딕 대도서관 v2', '오른쪽 창문 → 가운데 책 → 반대쪽 위 45° 돌풍 · 성공=45° 찢긴 페이지+윗등급 색 룬 번쩍 / 실패=바람 잦아들며 기존 등급 색 룬'),
        ('MP4 5종·UI', 'jiu_fusion_4s · fusion_fail_3s · book_fusion_3s · book_fail_3s · death_3s 연결 · 합성 모달 다크골드 탭 + 글래스 HUD'),
    ]
    for k, v in lines:
        dd.text((10, y), '◆ ' + k, font=F(9), fill=GOLD); y += 11
        for ln in wrap(dd, str(v), TW - 22, F(8))[:1]:
            dd.text((16, y), ln, font=F(8), fill=INK); y += 10
        y += 1
    return st


tiles = [
    ('02_command_modal_onboard', '지휘 모달 v90 복원 — 첫 출발 세팅 동적 추천 사냥터(Lv.1 → 태초의 섬) · [성향대로] 위임 버튼 · 권장 레벨/상위 물약 행'),
    ('04_catacomb1_auto_depart', '지휘 ob-apply auto (#2507) — Lv.20 리더 → CMD.basisInfo 추천(권장 14~28) → ②-1 상층 예배당 회랑(catacomb1) 실제 switchMap·도착'),
    ('06_story_rel200_masked', '스토리 관계망 200종 도감 — 미발견 히든 98종 이름·등급·조건 ??? 마스킹 · 5개 누적 HP+5 진행 바 · 하단 «관계망 200종»'),
    ('10_gallery_0_morgana', '잔월의 심판관 모르가나 (영웅 · 172cm · 65본) — 3D 감상 렌더 · RightHand 대검 · 영웅 오라 · 소환 풀 + 5-1 중간보스 이중 등록'),
    ('10_gallery_1_lycan', '라이칸 (215cm · 66본 · neutral_bone 포함) — 3D 감상 렌더 · 본 애니메이션 동작 확인'),
    ('10_gallery_2_bugbear', '버그베어 (235cm · 66본) — 3D 감상 렌더 · 본 애니메이션 동작 확인'),
    ('10_gallery_3_ogre', '오우거 (280cm · 65본) — 3D 감상 렌더 · boss 모션 계열'),
    ('10_gallery_4_dark_elf', '다크엘프 (178cm · 65본) — 3D 감상 렌더 · 전사/궁수/마법사/수호자 4파생 무기(장검·장궁·지팡이·장창)'),
    ('10_gallery_5_king_bugbear', '킹 버그베어 (330cm · 65본 · Lv.40 보스) — 3D 감상 렌더 · boss 모션 계열'),
    ('12_morgana_boss_egg', '모르가나(영웅) ↔ 잔월의 심판관 모르가나(보스 ×1.28) 조우 — 거울 너머의 나(희귀·명중+1) + 「…과거의 내 그림자인가」 ↔ 「배신한 나 자신이라니!」'),
    ('20_synth_modal_avatar_polish', '합성 모달 UI 폴리시 (#2509) — 상단 탭 딥 옵시디언 + 1px 골드(흰 박스 0) · 합성 제단 v2 실사 배경 위 슬림 글래스 HUD'),
    ('30_synth_modal_book_polish', '스킬북 합성 탭 — 고딕 대도서관 v2 실사 배경으로 무대 분리 · 상단 탭 딥 옵시디언 + 1px 골드'),
    ('21_fusion_av_video_fusion4s', '합성 MP4 5종 연결 — 아바타 성공 인트로 jiu_fusion_4s.mp4 (4.03s faststart) 재생'),
    ('22_fusion_av_stage_rune_charge', '합성 제단 v2 — 재료가 등급 컬러로 녹아들어 단상(677,549 · rx298·ry52) 연금 룬을 채움 · 3D 영웅이 어둠 속에서 실루엣으로 나타남'),
    ('23_fusion_av_stage_hero_walk', '합성 제단 v2 — 룬 가득 참(성공=상위 등급 컬러 #5fe08a) · 고화질 3D 영웅이 직접 제단 위로 걸어 나옴 (둥실 0 · 빛기둥 0)'),
    ('24_fusion_av_stage_hero_on_altar', '합성 제단 v2 — 제단 중앙 도착 · 등급 오라 점등 · 결과 카드 복귀'),
    ('26_fusion_av_fail_stage', '아바타 합성 실패 — 같은 등급 컬러(#cfd6e2) 룬으로 채워지고 같은 등급 3D 영웅이 걸어 나옴 · 인트로 jiu_fusion_fail_3s.mp4'),
    ('31_fusion_book_video_book3s', '스킬북 합성 성공 인트로 — jiu_book_fusion_3s.mp4 (3.03s faststart) 재생'),
    ('32_fusion_book_gust_rune', '고딕 대도서관 v2 — 오른쪽 창문(1020,255) → 가운데 책(690,508) 돌풍 · 책 위 룬이 윗등급 색(#5fe08a)으로 발광'),
    ('33_fusion_book_pages_45deg_flash', '고딕 대도서관 v2 성공 — 찢어진 페이지가 45° 반대쪽 위로 날아가며 룬이 윗등급 색으로 번쩍 (둥실 0 · 떨어지는 고서 0)'),
    ('34_fusion_book_fail_strong_wind', '스킬북 합성 실패 — 거센 바람(창문→책→45° 위) · 인트로 jiu_book_fail_3s.mp4'),
    ('35_fusion_book_fail_calm_rune', '스킬북 합성 실패 — 바람이 잔잔해지며 기존 등급 색(#cfd6e2) 룬이 천천히 빛남'),
    ('41_death_cine_real_fallen', '전몰 사망 시네마틱 — 실제 전몰 훅(v56FallCompanion)에서 jiu_death_3s.mp4 자동 재생 · 24시간 유예 안내'),
    ('52_narrow_story_rel200', '900×432 초슬림 가로 — 관계망 200종 도감 · 가로 넘침 0 · 진행 바 · ??? 히든 마스킹'),
    ('54_narrow_fusion_altar_hero', '900×432 초슬림 가로 — 합성 제단 v2 3D 스테이지 · 룬 충전 · 3D 영웅 걸어 나옴'),
    ('56_narrow_fusion_book_pages45_flash', '900×432 초슬림 가로 — 고딕 대도서관 v2 · 45° 찢긴 페이지 · 윗등급 색 룬 번쩍'),
    ('__summary__', '검증 요약 — v5.6.3 전체 체크리스트'),
]

HEADH = 122
rows = (len(tiles) + COLS - 1) // COLS
H = HEADH + rows * (TH + CAPH + GAP) + PAD
board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.3 대통합 패치 검수 보드 (0 크레딧)', font=F(24), fill=GOLD)
d.text((PAD, 50), '지휘 복원(자동·성향대로 위임·반응 대사) · 관계망 200종 완전판(5개 누적 HP+5 · 상한 +200 · ??? 히든 도감 · 3회+ 호적수 승격) · 잔월의 심판관 모르가나(영웅+중간보스) + ③ 성채 핵심 5종 3D · 합성 제단 v2 + 고딕 대도서관 v2 + MP4 5종 · 합성 모달 다크골드/글래스 HUD',
       font=F(11), fill=INK)
d.text((PAD, 72), '새 localStorage 키 0(save.relCodex 서브 객체) · 구세이브 호환 · downloads/ · work/aden-idle-rpg/ 원본 무수정 · 1280×720 + 900×432 이중 가로 최적화 · error 0 · 유니코드 이모지 0',
       font=F(11), fill=INK)
d.text((PAD, 94), '1280×720 + 900×432 · ' + str(merged['passN']) + ' / ' + str(merged['total']) + ' PASS (A ' + str(sum(1 for x in A['checks'].values() if x)) + '/' + str(len(A['checks'])) + ' + B ' + str(sum(1 for x in B['checks'].values() if x)) + '/' + str(len(B['checks'])) + ' + 유닛 ' + str(U.get('pass', 0)) + '/' + str(U.get('total', 0)) + ') · error 0 · 0 크레딧',
       font=F(11), fill=TEAL if merged['allPass'] else RED)
d.line([(PAD, HEADH - 6), (W - PAD, HEADH - 6)], fill=(120, 96, 40), width=1)

for i, (name, cap) in enumerate(tiles):
    r, c = i // COLS, i % COLS
    x = PAD + c * (TW + GAP); yy = HEADH + r * (TH + CAPH + GAP)
    if name == '__summary__':
        im = summary_tile()
    else:
        p = f'{RAW}/{name}.png'
        if not os.path.exists(p):
            print('missing tile', name)
            im = Image.new('RGB', (TW, TH), (40, 0, 0))
        else:
            im = fit(Image.open(p), TW, TH)
    board.paste(im, (x, yy))
    d.rectangle([x, yy, x + TW - 1, yy + TH - 1], outline=(70, 62, 40))
    ln = 1
    for part in wrap(d, cap, TW - 6, F(10))[:2]:
        d.text((x + 2, yy + TH + 4 + (ln - 1) * 13), part, font=F(10), fill=INK)
        ln += 1

out = f'{OUT}/v5_6_3_board.png'
board.save(out, optimize=True)
print('saved', out, board.size, 'pass', merged['passN'], '/', merged['total'], 'fails', merged['fails'])
