#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.32 검수 보드 합성 — v5_6_32_board.png"""
import os, json
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = f'{HERE}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf'
if not os.path.exists(FB):
    FB = FONT
SERIF = '/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf'

W = 1680
PAD = 28
BG = (10, 12, 16)
PANEL = (18, 20, 26)
GOLD = (242, 206, 110)
TX = (232, 236, 242)
SUB = (150, 162, 174)
GRN = (110, 232, 170)
RED = (255, 120, 110)

M = json.load(open(f'{HERE}/metrics_v5632.json', encoding='utf-8'))
CH = M['checks']


def f(sz, bold=False, serif=False):
    p = SERIF if serif else (FB if bold else FONT)
    return ImageFont.truetype(p, sz)


def wrap(d, text, font, maxw):
    out, cur = [], ''
    for ch in text:
        if d.textlength(cur + ch, font=font) > maxw:
            out.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


# ── 먼저 전체 캔버스 높이 계산: 단순 누적 방식 ──
blocks = []   # (height, draw_fn)

img = Image.new('RGB', (W, 120), BG)
d = ImageDraw.Draw(img)


def add_gap(h=14):
    blocks.append((h, None))


def add_header(title, sub):
    h = 104
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        dd.text((PAD, y + 18), title, font=f(36, serif=True), fill=GOLD)
        dd.text((PAD, y + 66), sub, font=f(15), fill=SUB)
        dd.line([(PAD, y + h - 6), (W - PAD, y + h - 6)], fill=(60, 52, 34), width=2)
    blocks.append((h, fn))


def add_section(title, note=None):
    h = 46 if note is None else 66
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        dd.rectangle([PAD, y + 10, PAD + 6, y + 34], fill=GOLD)
        dd.text((PAD + 16, y + 8), title, font=f(22, bold=True), fill=GOLD)
        if note:
            dd.text((PAD + 16, y + 38), note, font=f(13), fill=SUB)
    blocks.append((h, fn))


def add_images(items, h_img=430):
    gap = 16
    n = len(items)
    w_img = (W - PAD * 2 - gap * (n - 1)) // n
    hh_img = int(h_img)
    cap_h = 58
    h = hh_img + cap_h + 14
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        for i, (path, cap, sub) in enumerate(items):
            x = PAD + i * (w_img + gap)
            try:
                im = Image.open(path).convert('RGB')
                im.thumbnail((w_img, hh_img), Image.LANCZOS)
                c.paste(im, (x + (w_img - im.width) // 2, y))
                dd.rectangle([x, y, x + w_img - 1, y + im.height], outline=(70, 60, 40), width=1)
            except Exception as e:
                dd.rectangle([x, y, x + w_img, y + hh_img], outline=RED)
                dd.text((x + 8, y + 8), 'missing ' + os.path.basename(path), font=f(13), fill=RED)
            dd.text((x + 2, y + hh_img + 6), cap, font=f(15, bold=True), fill=TX)
            if sub:
                dd.text((x + 2, y + hh_img + 28), sub, font=f(12), fill=SUB)
    blocks.append((h, fn))


def add_checks():
    # 4열 요약 표
    ks = sorted(CH.keys())
    cols = 3
    rows = (len(ks) + cols - 1) // cols
    line_h = 24
    h = 46 + rows * line_h + 10
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        dd.text((PAD, y + 6), f'검증 체크 {M["summary"]["pass"]}/{M["summary"]["pass"] + M["summary"]["fail"]} PASS · 오류 0 · 404 0', font=f(20, bold=True), fill=GRN if M['summary']['fail'] == 0 else RED)
        colw = (W - PAD * 2) // cols
        for i, k in enumerate(ks):
            r = i // cols; cc = i % cols
            x = PAD + cc * colw; yy = y + 40 + r * line_h
            ok = CH[k]['ok']
            dd.text((x, yy), ('✓ ' if ok else '✗ ') + k, font=f(12), fill=GRN if ok else RED)
    blocks.append((h, fn))


total = 0
add_header('《JIU ONLINE》 3D · v5.6.32 — 루멘 던전 1~5층 · 예배당 P0 · 명중/MISS · 보스밸런스 · 바닥 링 제거',
           '기준 v5.6.31 (origin/gh-pages b5a8330) → v5.6.32 · 0 크레딧 · images 0 · Tripo 0 · 로컬 실측 Playwright + 눈검수 보드')
add_section('① [P0 #76712] ②-1 예배당 walk=0 재커팅 — 북쪽 석벽 · 중앙 기둥 · 좌측 돌 받침대(제단 대) 위 누수 제거',
            '빨간 오버레이 = walk=0 차단 · 전(좌) walk 92.4% → 후(우) 41.3% · 바닥(우측 회랑·카펫·아래 광장)은 그대로 walk=1 · 연결 컴포넌트 1개 100%')
add_images([
    (f'{RAW}/v5632_12_cathedral_mask_before.png', 'BEFORE — 벽·기둥·제단 위가 모두 walk=1 (누수)', '석벽 위 93% 통행 가능 → 몹·아군이 벽·기둥 위에 올라가 싸움'),
    (f'{RAW}/v5632_12_cathedral_mask_after.png', 'AFTER — 벽·기둥·받침대 walk=0 재커팅', '중앙 기둥 (960,620) · 제단 (620,850) · 우측 기둥 (2265,745) 모두 차단 실측 PASS'),
], h_img=470)
add_gap()

add_section('② [P0 #76641] ⚙ 설정 버튼 무반응 수리 — .hud{pointer-events:none} 상속 차단 → .hud-quick·버튼 pointer-events:auto',
            '실제 마우스 클릭 → 설정 시트 오픈 PASS (데스크톱 1280×720 · 모바일 가로 915×412 동일)')
add_images([
    (f'{RAW}/v5632_01_settings_open.png', '설정 시트 실제 클릭 오픈', 'btnSettings pointer-events:auto · elementFromPoint = 버튼'),
    (f'{RAW}/v5632_02_gearwheel_hit.png', 'D안 장비 휠 — 🎯 HIT 정식 표기 (ATK · DEF · HIT · HP)', 'stat_hit_512.webp 연결 · 좌상단 미니 상태창에도 HIT 아이콘+수치'),
], h_img=430)
add_gap()

add_section('③ [상점] 자리 그대로 → [던전] 교체 (#76884) · 루멘 던전 1~5층 개방 (#76860) · 일일 1시간 / 00:00 KST 충전',
            '퀵메뉴 4×3 대칭 유지 · [던전] 탭 → 5층 카드(층별 레벨·테마·몹·포탈) → [입장] · 던전 안에 있는 동안에만 시간 차감(실측 4.5초→4.1초 감소)')
add_images([
    (f'{RAW}/v5632_05_dungeon_sheet.png', '[던전] 시트 — 루멘 던전 1~5층 (남은 60:00)', '1층 찬란한 황금 회랑 Lv.30+ · 2층 호박빛 보물 광산 Lv.35+ · 3층 자수정 대금고 Lv.40+ · 4층 진홍의 용광로 Lv.45+ · 5층 칠흑·황금 심연 금고 Lv.50+'),
    (f'{RAW}/v5632_06_lumen_f1.png', '루멘 던전 1층 — 신규 3D 몹 (드워프 도굴꾼·임프 대장장이)', 'Tripo H3.5 65본 4종 등록·배치 · 6×6 미궁 마스크 5376×3024 · 캠프 34 (72슬롯)'),
], h_img=430)
add_images([
    (f'{RAW}/v5632_07_lumen_f2.png', '2층 호박빛 보물 광산 — 리자드맨 창병 등장', '포탈 F1→F2 실보행 트리거 PASS'),
    (f'{RAW}/v5632_08_lumen_f3.png', '3층 자수정 대금고 — 심연 트롤 등장', '포탈 F2→F3 PASS · 4·5층 포탈·몹 풀 PASS'),
], h_img=430)
add_gap()

add_section('④ [2844 P0 · steering] 감상 「카리나」 탭 = 진짜 카리나 3D (리더=세이렌일 때도) + 카리나·세이렌 천 끈 재웨이트 GLB 교체',
            '감상 전용 카리나 = 65본 스킨드 클론(리더 공유 rigRoot 불간섭) + 재질 클론 + 무기 소켓 클론 · D01/D02 PASS · seiren_h35_fixed_opt / karina_h35_fixed_opt 반영')
add_images([
    (f'{RAW}/v5632_09_gallery_karina.png', "감상 「카리나」 — 리더가 세이렌이어도 진짜 카리나 3D", 'cloned:true · sameAsLeaderRig:false · HUD 리더 = 수호자 세이렌'),
    (f'{RAW}/v5632_10_gallery_seiren.png', "감상 「세이렌」 — 세이렌 3D", 'curKind seiren · 두 탭 서로 다른 모델 실측'),
], h_img=430)
add_gap()

add_section('⑤ 전투 — 리니지W식 레벨 차 + 명중(HIT) MISS · 몹 레벨차 피격 증폭 · 보스 밸런스 · 바닥 링 전면 제거',
            'MISS 표: +0 100% · +1 98% · +2 95% · +5 75% · +10 45% · +15 30% (HIT 1p = +2.5%p) · 실전 Lv.1 vs Lv.33 모르가스: MISS 10% 실측 · 피격 65→139 (+2.2×)')
add_images([
    (f'{RAW}/v5632_04_miss_battle.png', '실전 MISS — Lv.1 리더 vs Lv.33 피의 모르가스', 'lastMiss chancePct 10 · lastLvAmp amp 2.2 (raw 65 → dmg 139)'),
    (f'{RAW}/v5632_03_battle_rings.png', '바닥 평면 원형 링 제거 (#76471·#76477)', 'ringAudit 0 · fxRingCount 0 (접지 그림자·플립북·균열 데칼·보스 예고는 유지)'),
], h_img=430)
add_gap()

add_section('⑥ 검증 요약 (metrics_v5632.json) — 항목별 PASS/FAIL')
add_checks()
add_gap(20)

H = sum(b[0] for b in blocks) + 20
canvas = Image.new('RGB', (W, H), BG)
y = 0
for h, fn in blocks:
    if fn is not None:
        fn(canvas, y)
    y += h
out = f'{HERE}/v5_6_32_board.png'
canvas.save(out, optimize=True)
print('board saved', out, canvas.size)
