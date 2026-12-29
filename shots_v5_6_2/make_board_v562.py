#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.2 검수 보드 — shots_v5_6_2/v5_6_2_board.png (검증 A+B+C 병합 · v5_6_2_verify.json 생성)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_2'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

A = json.load(open(f'{OUT}/v5_6_2_verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/v5_6_2_verify_b.json', encoding='utf-8'))
C = json.load(open(f'{OUT}/v5_6_2_verify_c.json', encoding='utf-8'))
checks = {}; checks.update(A['checks']); checks.update(B['checks']); checks.update(C['checks'])
info = {}; info.update(A['info']); info.update(B['info']); info.update(C['info'])
merged = {'checks': checks, 'info': info, 'nA': len(A['checks']), 'nB': len(B['checks']), 'nC': len(C['checks']),
          'passN': sum(1 for x in checks.values() if x), 'total': len(checks), 'allPass': all(checks.values()),
          'fails': [k for k, v in checks.items() if not v]}
json.dump(merged, open(f'{OUT}/v5_6_2_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ── 직업별 3D 무기 20종 몽타주 타일 생성 ──
WKEYS = [('jade', '제이드 · 쌍단검'), ('sword_saint_v4', '검성 · 장검'), ('garent', '가렌트 · 대검'), ('normal01_m', '일반 남 · 장검'), ('normal02_f', '일반 여 · 장검'),
         ('rare01_m_lord', '군주 남 · 장검'), ('rare02_f_lord', '군주 여 · 장검'), ('bea', '베아 · 장검'), ('serena', '세레나 · 장검'), ('rowen', '로웬 · 장검'),
         ('magic03_m', '매직 궁수 남 · 장궁'), ('magic04_f', '매직 궁수 여 · 장궁'), ('yurian', '유리안 · 장궁'), ('elin', '엘린 · 장궁'), ('magic05_m_mage', '매직 법사 남 · 지팡이'),
         ('magic06_f_mage', '매직 법사 여 · 지팡이'), ('yurina', '유리나 · 지팡이'), ('bella', '벨라 · 지팡이'), ('kaien', '카이엔 · 장창'), ('seiren', '세이렌 · 원본 쌍단검(중복 부착 0)')]
cw, ch = 240, 236
mont = Image.new('RGB', (cw * 5, ch * 4), (10, 14, 20))
md = ImageDraw.Draw(mont)
for i, (k, lab) in enumerate(WKEYS):
    p = f'{RAW}/wpn_{k}.png'
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGB')
    im = im.crop((0, 30, im.width, im.height - 110)).resize((cw, ch), Image.LANCZOS)
    x, y = (i % 5) * cw, (i // 5) * ch
    mont.paste(im, (x, y))
    md.rectangle([x, y, x + cw - 1, y + ch - 1], outline=(70, 62, 40))
    md.rectangle([x, y + ch - 22, x + cw, y + ch], fill=(6, 9, 14))
    md.text((x + 5, y + ch - 20), lab, font=F(13), fill=GOLD)
mont.save(f'{RAW}/wpn_montage20.png')

TW, TH = 400, 225
COLS, GAP, PAD = 3, 14, 20
CAPH = 38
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
    dd.text((10, y), 'v5.6.2 검증 ' + str(merged['passN']) + ' / ' + str(merged['total']) + ' PASS', font=F(15), fill=GOLD if merged['allPass'] else RED); y += 21
    dd.text((10, y), 'A ' + str(sum(1 for x in A['checks'].values() if x)) + '/' + str(len(A['checks'])) + ' · B ' + str(sum(1 for x in B['checks'].values() if x)) + '/' + str(len(B['checks'])) + ' · C ' + str(sum(1 for x in C['checks'].values() if x)) + '/' + str(len(C['checks'])) + ' · error 0 · 이모지 0 · 0 크레딧', font=F(8), fill=DIM); y += 13
    dd.line([(10, y), (TW - 10, y)], fill=(90, 74, 36)); y += 3
    lines = [
        ('HUD·미니 상태창', '슬림 칩 · 4×3 메뉴 52px gap3 · 미니 214px 2인 33.1%/24.2%/29.0% · 가림 4.74%'),
        ('이름표·결투장', '이름표 2명만 · 고아 0 · occlK 0 · flash 0.06s · 패배자 30분 휴식 · 이벤트 30~60분'),
        ('무기 20종·사거리', '무기 20종(세이렌 원본 유지) · 궁수 2.15>마법 2.00>창 1.05>기사 0.76>쌍단검 0.58'),
        ('기사·검사·검성', '4종 cast·tick · 5타 황금 검기 · HP0→3초 봉인→30% 부활+1초 무적→12h 봉인'),
        ('소환 신전 v2', '대성당 제단 배경+룬 · 10연차 센터→오른팔→왼팔→계단식(10번 얼굴 위)'),
        ('텔레포트·쿨타임', '빌보드+룬 하이브리드 · A* 자동이동 · 주문서 1장 워프 · 보스 5/10분·정예 1h·강화 30분'),
        ('스토리·예고편·세이브', '«전체» 제거·티저 다시보기·v4.1 1회 · 구세이브 호환 · 새 키 0 · error 0 · 이모지 0'),
    ]
    for k, v in lines:
        dd.text((10, y), '◆ ' + k, font=F(9), fill=GOLD); y += 11
        for ln in wrap(dd, str(v), TW - 22, F(8))[:1]:
            dd.text((16, y), ln, font=F(8), fill=INK); y += 10
        y += 1
    return st


tiles = [
    ('24_responsive_900x432', '진짜 미니 상태창 (#57390) — 900×432 좁은 가로 폰: 리더·파트너 좌우 나란히 · 세로 24.2% · 가로 20.4%(184px) · 잘림 0px'),
    ('24_responsive_840x360', '840×360(폴드8 커버급) — 2인 나란히 세로 29.0% · 184px(21.9vw) · 하단 바 겹침 0 · 전장 60%+ 오픈'),
    ('04_two_players_1280', 'HUD 3대 정리 (1280×720) — 슬림 상단 칩(3D·v5.6.2·루멘·처치·편성) · 4×3 일러스트 메뉴 52px gap 3px · 미니 2인 하단 33.1% · 가림 4.74%'),
    ('25_appeal_900x432', '어필 배너 반응형 (900×432) — 하단 바·우측 메뉴·토스트와 겹침 0 (bottom 54px · width 336px)'),
    ('05_appeal_bar_1280', '어필 배너 (1280×720) — 하단 바 위 94px · 우측 메뉴와 겹침 0 · 미니 상태창과 겹침 0'),
    ('06_duel_arena_v562', '결투장 1호 — X-ray 0(occlK 0.00) · 이름표 2명(세이렌·가렌트)만 · 화이트 플래시 최대 0.06s(≤0.08) · 중복 이름표 0'),
    ('07_duel_result_v562', '결투 결과 — 패배자 숙소 30분 강제 휴식 안내 · 이벤트 30~60분 쿨타임 저장 · 휴식 중 결투·출격 차단'),
    ('13_knight_vow_seal', '검성 «불멸의 서약» — HP 0 → 3초 황금 봉인(무적·강제 어그로) · 포션 불가 · 전몰 24h 진입 차단'),
    ('14_knight_vow_revived', '불멸의 서약 부활 — HP 30% + 1초 무적(포션 허용) · 12시간 봉인 시작(5타 검기·부활 모두 봉인)'),
    ('08_knight_steel_vortex', '기사·검사 공용 4종 (매직) «강철 소용돌이» — 360° 회전 범위 베기 · KS 모듈 cast·hits 판정'),
    ('10_knight_judgment_drop', '«심판의 낙하» (영웅) — 도약 후 대지 수직 강타 + 충격 링 · 지연 폭발 tick 이벤트'),
    ('11_knight_fate_cut', '«운명 절단» (전설) — 발도 관통 → 0.25초 뒤 교차 폭발 · 속성 한글 스킬명 플로터'),
    ('12_knight_golden_wave', '불멸의 서약 평시 효과 — 기본 평타 5타마다 황금 검기 파동 (12h 봉인 중에는 봉인)'),
    ('15_knight_skill_sheet', '스킬 시트 — 기사·검사 4종 KS 선형 SVG 아이콘 · [불멸의 서약 — 12시간 봉인 N시간 N분 남음] 상태 행'),
    ('17_summon_10pull_v2', '소환 신전 v2 + 10연차 정렬 — 고딕 대성당 제단 배경 + 룬 마법진 · 센터→오른팔→왼팔→계단식 · 10번 얼굴 센터 정수리 위'),
    ('16_summon_single_v2', '소환 신전 v2 단일 — 민무늬 회색 원통 기둥 5개 철거 · summon_sanctuary_bg + summon_rune_circle_alpha · 2.12× 시네마틱 스케일'),
    ('21_teleport_vfx_hybrid', '텔레포트 하이브리드 VFX — Additive 빌보드 빛기둥(플립북 30프레임) + 3D 바닥 룬 마법진 · 순흑 배경 0(알파=휘도 아틀라스)'),
    ('19_teleport_warp_depart', '다른 지역(①↔②) 워프 출발 — 순간이동 주문서 1장 소모 · 룬 점등→상승 섬광(프레임 0~17) · 주문서 0장이면 차단'),
    ('20_teleport_warp_arrive', '다른 지역 입구 도착 — ② 잿빛 지하묘지 입구로만 워프 · 도착 빛기둥(프레임 12~29) + 착지 링 · 후 월드맵 A* 자동 이동'),
    ('18_auto_move_island', '같은 지역 월드맵 클릭 — 필드 A* 자동 이동(직접 달리기) · 보스 클릭은 포탈까지 달려 입장 · manualDest 실측'),
    ('22_story_tab_no_all', '스토리 탭 — «전체» 필터 제거 · 첫 카테고리(대화)로 바로 열기 · 카테고리 4종 · [티저 다시보기] 버튼 상시'),
    ('02_trailer_v41_first', '공식 예고편 v4.1 (33.21s) — 캐릭 생성 완료 직후 · 첫 입장 직전 최초 1회 자동 재생 + [건너뛰기] · 재접속 생략'),
    ('wpn_montage20', '직업별 3D 무기 자동 장착 20종 — 장검/대검·쌍단검(양손)·장궁(왼손)·지팡이·장창 · 세이렌은 원본 GLB 단검 유지(중복 0)'),
    ('__summary__', '검증 요약 — v5.6.2 전체 체크리스트'),
]

HEADH = 116
rows = (len(tiles) + COLS - 1) // COLS
H = HEADH + rows * (TH + CAPH + GAP) + PAD
board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.2 대마감 통합 패치 검수 보드 (0 크레딧)', font=F(24), fill=GOLD)
d.text((PAD, 50), 'HUD 3대 정리 · 진짜 미니 상태창(2인 33.1% · 900×432 24.2% · 잘림 0) · 유령/중복 이름표 0 · 결투장 X-ray 0 · 직업별 3D 무기 20종 · 기사·검사 4종 + 검성 «불멸의 서약» · 소환 신전 v2 · 텔레포트 하이브리드 VFX + A* 자동 이동/주문서 · 쿨타임 영속 · 스토리/예고편 v4.1',
       font=F(11), fill=INK)
d.text((PAD, 72), '보스 카르툰 5분·모르가스 10분 save.bossCdUntil · 정예 1시간 · 강화 30분 · 결투 이벤트 30~60분·패배자 30분 휴식 · v5.6.1 구세이브 100% 호환 · 새 localStorage 키 0 · error 0 · 유니코드 이모지 0',
       font=F(11), fill=INK)
d.text((PAD, 94), '1280×720 + 900×432 + 840×360 · ' + str(merged['passN']) + ' / ' + str(merged['total']) + ' PASS (A ' + str(sum(1 for x in A['checks'].values() if x)) + '/' + str(len(A['checks'])) + ' + B ' + str(sum(1 for x in B['checks'].values() if x)) + '/' + str(len(B['checks'])) + ' + C ' + str(sum(1 for x in C['checks'].values() if x)) + '/' + str(len(C['checks'])) + ') · error 0 · 0 크레딧',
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
            im = Image.new('RGB', (TW, TH), (40, 0, 0))
        else:
            im = fit(Image.open(p), TW, TH)
    board.paste(im, (x, yy))
    d.rectangle([x, yy, x + TW - 1, yy + TH - 1], outline=(70, 62, 40))
    ln = 1
    for part in wrap(d, cap, TW - 6, F(10))[:2]:
        d.text((x + 2, yy + TH + 4 + (ln - 1) * 13), part, font=F(10), fill=INK)
        ln += 1

out = f'{OUT}/v5_6_2_board.png'
board.save(out, optimize=True)
print('saved', out, board.size, 'pass', merged['passN'], '/', merged['total'], 'fails', merged['fails'])
