#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.33 검수 보드 합성 — v5_6_33_board.png"""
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
GOLD = (242, 206, 110)
TX = (232, 236, 242)
SUB = (150, 162, 174)
GRN = (110, 232, 170)
RED = (255, 120, 110)

M = json.load(open(f'{HERE}/metrics_v5633.json', encoding='utf-8'))
CH = M['checks']


def f(sz, bold=False, serif=False):
    return ImageFont.truetype(SERIF if serif else (FB if bold else FONT), sz)


blocks = []


def add_gap(h=14):
    blocks.append((h, None))


def add_header(title, sub):
    h = 112
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        dd.text((PAD, y + 18), title, font=f(25, serif=True), fill=GOLD)
        dd.text((PAD, y + 62), sub, font=f(14), fill=SUB)
        dd.line([(PAD, y + h - 8), (W - PAD, y + h - 8)], fill=(60, 52, 34), width=2)
    blocks.append((h, fn))


def add_section(title, note=None):
    h = 46 if note is None else 68
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        dd.rectangle([PAD, y + 10, PAD + 6, y + 34], fill=GOLD)
        dd.text((PAD + 16, y + 7), title, font=f(21, bold=True), fill=GOLD)
        if note:
            dd.text((PAD + 16, y + 39), note, font=f(12), fill=SUB)
    blocks.append((h, fn))


def add_images(items, h_img=400):
    gap = 14
    n = len(items)
    w_img = (W - PAD * 2 - gap * (n - 1)) // n
    hh = int(h_img)
    cap = 56
    h = hh + cap + 12
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        for i, (path, cap1, cap2) in enumerate(items):
            x = PAD + i * (w_img + gap)
            try:
                im = Image.open(path).convert('RGB')
                im.thumbnail((w_img, hh), Image.LANCZOS)
                c.paste(im, (x + (w_img - im.width) // 2, y))
                dd.rectangle([x, y, x + w_img - 1, y + im.height], outline=(70, 60, 40), width=1)
            except Exception:
                dd.rectangle([x, y, x + w_img, y + hh], outline=RED)
                dd.text((x + 8, y + 8), 'missing ' + os.path.basename(path), font=f(12), fill=RED)
            dd.text((x + 2, y + hh + 5), cap1, font=f(14, bold=True), fill=TX)
            if cap2:
                dd.text((x + 2, y + hh + 27), cap2, font=f(11), fill=SUB)
    blocks.append((h, fn))


def _wrap(d, text, font, maxw):
    out, cur = [], ''
    for ch in str(text):
        if d.textlength(cur + ch, font=font) > maxw:
            out.append(cur); cur = ch
        else:
            cur += ch
    if cur: out.append(cur)
    return out


_probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))


def add_lines(lines, h_extra=10):
    lh = 19
    prepared = []
    for lbl, val in lines:
        wl = _wrap(_probe, val, f(11), W - PAD * 2 - 268)
        prepared.append((lbl, wl))
    tot = sum(max(1, len(wl)) for _, wl in prepared)
    h = 12 + tot * lh + len(prepared) * 6 + h_extra
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        yy = y + 8
        for lbl, wl in prepared:
            dd.text((PAD + 6, yy), lbl, font=f(12, bold=True), fill=TX)
            for li, seg in enumerate(wl):
                dd.text((PAD + 252, yy + li * lh), seg, font=f(11), fill=SUB)
            yy += max(1, len(wl)) * lh + 6
    blocks.append((h, fn))


def add_checks():
    ks = sorted(CH.keys())
    cols = 3
    rows = (len(ks) + cols - 1) // cols
    line_h = 23
    h = 46 + rows * line_h + 12
    def fn(c, y):
        dd = ImageDraw.Draw(c)
        sm = M['summary']
        dd.text((PAD, y + 6), f"검증 체크 {sm['pass']}/{sm['pass'] + sm['fail']} PASS · 오류 0 · 404 0", font=f(20, bold=True), fill=GRN if sm['fail'] == 0 else RED)
        colw = (W - PAD * 2) // cols
        for i, k in enumerate(ks):
            r = i // cols; cc = i % cols
            x = PAD + cc * colw; yy = y + 40 + r * line_h
            ok = CH[k]['ok']
            dd.text((x, yy), ('✓ ' if ok else '✗ ') + k, font=f(11), fill=GRN if ok else RED)
    blocks.append((h, fn))


add_header('《JIU ONLINE》 3D · v5.6.33 — 격자 가방 · 아지트 편성/보호 잠금 · 장비·강화석 던전 · 루멘 4~5층 정품 4종 3D · island_v2 클램프',
           '기준 v5.6.32 (origin/gh-pages b1994f4) → v5.6.33 · 0 크레딧 · images 0 · Tripo 0 · 로컬 실측 Playwright + read_file 눈검수 보드')

add_section('① 리니지W식 격자 가방 [가방 · 장비 · 물약 · 강화 · 세공 · 스킬북] — 시제품 48/48 PASS 이식',
            '7×7 정사각 64px 등급 테두리 격자 · 좌상단 +N · 우하단 ×N · ×0 숨김 · 우측 상세 카드(장착 비교 · 강화 9pips · 세공 티어 확률 바 · 원탭 버튼) · 히든 견본 1칸 제외')
add_images([
    (f'{RAW}/v5633_01_bag_gear.png', '가방 — 격자 + 상세 카드 [장착·강화·세공·판매]', '전체 66 / 장비 4 / 주문서·재료 3 / 물약 3 / 스킬북 56 · ×0 숨김 1종 · 64px 7열 · 겹침 0'),
    (f'{RAW}/v5633_03_bag_enhance.png', '강화 탭 — +0 → +1 · 성공률 100% 안전 · pips 9 · 원탭 [강화 +1]', '주문서 1장 + 루멘 소모 실측 · 성공 시 ATK +42→46 미리보기'),
    (f'{RAW}/v5633_05_bag_reforge.png', '세공 탭 — 3줄 · 티어 확률 바(44/31/25%) · 원탭 [세공]', '세공석 1 + 루멘 소모 · 옵션 재추첨 실측(MP+3·공속+2%·경험치+3%)'),
], h_img=372)
add_images([
    (f'{RAW}/v5633_02_bag_equip.png', '장비 탭 — 착용 10슬롯 · [해제] · 교체 비교', '착용 슬롯 빈칸 = 점선 실루엣 + 부위 캡션'),
    (f'{RAW}/v5633_07_bag_books.png', '스킬북 탭 — 56종 ×N · [배우기] 원탭 · 망각의 주문서 접기 보존', '스킬 정보(위력·반경·MP·쿨) · 직업 전용 표시 · ×0 숨김'),
    (f'{RAW}/v5633_06_bag_potion.png', '물약 탭 — ×N · [사용] 원탭 · AUTO 상태', '리더 HP 30% → 사용 시 보유 수 감소 실측'),
], h_img=372)
add_gap()

add_section('② [아지트 편성] + 영웅+ / 인연 / 서사 보호 잠금 — 시제품 52/52 PASS 이식 + 합성 보호 경고 모달',
            '전체|출격|원정|아지트|잠금 필터 · 정렬 5칩 · 등급 아코디언(매직·일반 기본 접힘) · 금빛 ↔ 회색 원탭 토글 · 아지트 최대 4명 · 잠금 재료 합성 시 경고')
add_images([
    (f'{RAW}/v5633_10_roster_all.png', '동료 — 필터 5종 + 정렬 5종 + 아코디언(매직·일반 접힘)', '영웅+ 자동 잠금(금빛) · 잠금 칩 4 · 아지트 0/4'),
    (f'{RAW}/v5633_13_roster_agit.png', '아지트 편성 — 대기 동료 탭 배치 · 슬롯 탭 해제 · 4/4 가득', '최대 4명 초과 거부(full) · 슬롯 탭 해제 · 카드 체크 표시'),
], h_img=380)
add_images([
    (f'{RAW}/v5633_11_roster_lockon.png', '보호 잠금 — 일반 동료 수동 잠금 ON (금빛 ↔ 회색)', 'overrideOn · 다시 탭 → overrideOff · 영웅+ 해제 → overrideOff 후 재잠금'),
    (f'{RAW}/v5633_15_synth_warn.png', '합성 보호 경고 모달 — [잠금 해제하고 진행] / [돌아가기]', '영웅+ 4장 선택 → 경고 · 돌아가기 = 잠금 유지 · 해제 진행 = overrideOff 후 합성 실행'),
], h_img=380)
add_gap()

add_section('③ 장비·강화석(주문서) 던전 1~5층 개방 — [던전] 시트에 ① 루멘 · ② 장비·강화석 나란히 (각 일일 1시간 · 독립 타이머)',
            '원화 native 1344×756 5장 + gear_maze_spec 청사진 → 6×6 미궁 자산(5376×3024 · 타일 36 · 캠프 34/34/34/33/33 · 불변식 0px) · 00:00 KST 충전')
add_images([
    (f'{RAW}/v5633_20_dungeon_lumen_tab.png', '[던전] 시트 — ① 루멘 던전 탭 (② 버튼 나란히)', '두 던전 각각 남은 시간 60:00 동시 표시'),
    (f'{RAW}/v5633_21_dungeon_gear_tab.png', '② 장비·강화석(주문서) 던전 탭 — 1~5층 카드', '무기고 석실 · 청금 대장간 · 핏빛 연단실 · 흑요석 모루 전당 · 성광 신기 금고 [입장]'),
], h_img=380)
add_images([
    (f'{RAW}/v5633_22_gear_f1.png', '장비·강화석 1층 무기고 석실 — 실제 입장·스폰 (드워프·임프·은줄 거미)', 'DOM [입장] 클릭 입장 · 풀 밖 몹 0 · 타이머 실측 감소(3594→3591, 루멘 타이머 3600 유지)'),
    (f'{RAW}/v5633_23_gear_f5.png', '장비·강화석 5층 성광 신기 금고 — Lv.50 몹 풀', '층 이동 enterGear(5) · 포탈 F5→silver_citadel · 타이머 독립'),
], h_img=380)
add_gap()

add_section('④ 루멘 4~5층 정품 Tripo H3.5 맨손 4종 3D 실배치 — 임시 대체 몹 전면 교체 + 5층 최종 보스 황금 바포메트',
            'minotaur(5층 몹) · lich(5층 몹) · abyssal_ogre_king(5층 정예 네임드 elite) · golden_baphomet(5층 최종 보스 Lv.65 · HP 48,315) — 전부 65본 · Mixamo · ≤1.3MB · sha16 원본 일치')
add_images([
    (f'{RAW}/v5633_24_lumen_f4.png', '루멘 4층 — 미노타우로스·리치·심연 오우거 약탈왕만 스폰 (구 대체 몹 0)', '풀: minotaur 380 · lich 300 · abyssal_ogre_king 30(elite)'),
    (f'{RAW}/v5633_25_lumen_f4_new3.png', '신규 3종 강제 렌더 실측 — 미노타우로스 · 리치 · 심연 오우거 약탈왕', 'screenH 111.9 / 106.8 / 178.4 · 전부 rim 셰이더 · elite 약탈왕'),
    (f'{RAW}/v5633_26_lumen_f5_boss.png', '루멘 5층 — 황금 바포메트 보스 등장 (Lv.65)', '보스바 「Lv.65 황금 바포메트 · 루멘 던전 5 · 칠흑·황금 심연 금고」 · contBoss 슬롯 1'),
], h_img=372)
add_gap()

add_section('⑤ steering — island_v2 불변식 클램프 + 장비·강화석 던전·루멘·대륙 6맵 마스크 불변식 실측')
gm = M.get('gear_masks', {})
lines = [('① island_v2 클램프', 'shade_occl[walkable==0] = 0 · walk=0 ∩ shade>8 : 27px → 0px · walk=0 ∩ shade>0 : 27px → 0px · 변경 27px · walkable sha16 3650ac747f8f76a8 동일 · shade sha16 603de8d2d49adab6 · MASK_SRC.island.ver 5631→5633'),
         ('② 대륙 6맵 불변식', 'island_v2 · bridge_v1 · gateway_v4 · silver_v4 · cherry_v3 · fairy_v2 — 전 6맵 walk=0 ∩ shade>8 = 0px · walk=0 ∩ shade>0 = 0px (100% 충족)'),
         ('③ 루멘 던전 1~5층', '전 5층 walk=0 ∩ shade>8 = 0px · walk=0 ∩ shade>0 = 0px'),
         ('④ 장비·강화석 던전 1~5층 (신규)', ' · '.join(f"{k}: walk {v['walk_pct']}% · comp {v['components']} · 겹침 {v['overlap8']}px · 캠프 {v['camps']} · 입구/포탈 walk" for k, v in gm.items())),
         ('⑤ GLB 4종', ' · '.join(f"{k}: {v['bytes']:,}B · {v['joints']}본 · anims {v['anims']} · sha16 {v['sha16']}" for k, v in M.get('glb', {}).items()))]
add_lines(lines)
add_gap()

add_section(f"⑥ 검증 요약 (metrics_v5633.json) — {M['summary']['pass']}/{M['summary']['pass'] + M['summary']['fail']} PASS")
add_checks()
add_gap(20)

H = sum(b[0] for b in blocks) + 20
canvas = Image.new('RGB', (W, H), BG)
y = 0
for h, fn in blocks:
    if fn is not None:
        fn(canvas, y)
    y += h
out = f'{HERE}/v5_6_33_board.png'
canvas.save(out, optimize=True)
print('board saved', out, canvas.size)
