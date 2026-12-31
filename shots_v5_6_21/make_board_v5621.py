#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 최종 보드 — shots_v5_6_21/v5_6_21_board.png (0 크레딧)"""
import json, os, time
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_21'; RAW = f'{OUT}/raw'
SRC = '/workspace/work/aden-idle-rpg'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
W = 1800; M = 36
BG = (9, 12, 18); PANEL = (16, 20, 29); GOLD = (242, 206, 110); TEAL = (143, 245, 214); WHITE = (236, 238, 244); SUB = (160, 170, 186); RED = (255, 106, 90)

def F(sz): return ImageFont.truetype(FONT, sz)
f_title = F(40); f_h1 = F(27); f_h2 = F(20); f_b = F(16); f_s = F(13); f_xs = F(11)

rep = json.load(open(f'{OUT}/v5621_verify_report.json', encoding='utf-8'))
S = rep['summary']

def txt(d, xy, s, f, fill=WHITE, anchor='la'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def panel(im, x, y, w, h, title=None, sub=None, r=14):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, y, x + w, y + h), radius=r, fill=PANEL, outline=(60, 70, 90), width=2)
    if title: txt(d, (x + 16, y + 12), title, f_h2, GOLD)
    if sub: txt(d, (x + 16, y + 40), sub, f_s, SUB)

def fit(im, path, box_w, box_h, crop=None):
    src = Image.open(path).convert('RGB')
    if crop: src = src.crop(crop)
    sc = min(box_w / src.width, box_h / src.height)
    nw, nh = int(src.width * sc), int(src.height * sc)
    return src.resize((nw, nh), Image.LANCZOS)

def gw_region_overlay(before=True):
    """1.5 서단 대교 앞쪽 난간 띠 BEFORE/AFTER 마스크 오버레이 (master 0..430 × 1880..2160)"""
    tiles_x, tiles_y = 2, 2  # c0..c1 × r8..r9 (384*2 × 216*2 = 768×432)
    art = Image.new('RGB', (768, 432))
    for tr in range(2):
        for tc in range(2):
            t = Image.open(f'{ROOT}/assets/maps/gateway_v4/tile_r{8 + tr}_c{tc}.webp').convert('RGB').resize((384, 216), Image.LANCZOS)
            art.paste(t, (tc * 384, tr * 216))
    ox, oy = 0, 1880 - 8 * 216  # region origin inside the tile-art canvas
    crop = art.crop((ox, oy, ox + 430, oy + 280)).convert('RGBA')
    if before:
        w = np.array(Image.open(f'{SRC}/map_15_gateway_v4_final_121_tiles/masks/master_walk_4224x2376.png').convert('L'))[1880:2160, 0:430]
        s = np.array(Image.open(f'{SRC}/map_15_gateway_v4_final_121_tiles/masks/master_shade_occl_4224x2376.png').convert('L'))[1880:2160, 0:430]
    else:
        w = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/walkable_mask.png').convert('L'))[1880:2160, 0:430]
        s = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/shade_occl_mask.png').convert('L'))[1880:2160, 0:430]
    ov = np.zeros((280, 430, 4), dtype=np.uint8)
    walk = w > 127; shade = s > 8
    ov[walk & ~shade] = [255, 225, 70, 110]          # 걸을 수 있음 = 노랑 (기존 규약)
    ov[walk & shade] = [255, 60, 255, 160]           # X-ray 난간 띠 = 자홍
    Image.fromarray(ov, 'RGBA')
    comp = Image.alpha_composite(crop, Image.fromarray(ov, 'RGBA')).convert('RGB')
    comp = comp.resize((int(430 * 1.6), int(280 * 1.6)), Image.LANCZOS)
    d = ImageDraw.Draw(comp)
    if before:
        txt(d, (8, 6), 'BEFORE  rows 2019–2056 walk=0', f_b, (255, 220, 120))
    else:
        txt(d, (8, 6), 'AFTER  난간 띠 = walk=255 + X-ray(shade 170)', f_b, (255, 170, 255))
        txt(d, (8, 26), '그 밑 앞벽·아치·기둥·물 = walk=0 · shade=0', f_b, (255, 190, 120))
    return comp

def build():
    # ── 먼저 섹션 이미지 높이 계산을 위해 캔버스는 충분히 크게 잡고 마지막에 크롭
    canvas = Image.new('RGB', (W, 4600), BG)
    d = ImageDraw.Draw(canvas)
    y = 0
    # 헤더
    d.rectangle((0, 0, W, 118), fill=(14, 18, 28))
    d.rectangle((0, 116, W, 120), fill=GOLD)
    txt(d, (M, 20), '《JIU ONLINE》 3D · v5.6.21', f_title, GOLD)
    txt(d, (M + 610, 30), '대륙 6맵 통합 · 정식 아이콘 8종 · 성향 4색 패시브 · 원형 시야 · 발밑 링 제거 · 전 교량 X-ray 난간', f_h2, WHITE)
    txt(d, (M, 78), '0 크레딧 (Tripo 0 · images 0 · videos 0)  ·  로컬 Playwright 전수 %d/%d PASS  ·  페이지 오류 0 · 404 0  ·  버전 v5.6.20 → v5.6.21  ·  %s' % (S['pass'], S['total'], time.strftime('%Y-%m-%d %H:%M')), f_s, TEAL)
    y = 138
    # ══ 1. 대륙 6맵 ══
    txt(d, (M, y), '① 대륙 6맵 + 양방향 10포탈 (canon continent_portals_v1 · continent_spawns_v1: 46구역 · 167캠프 · 280슬롯)', f_h1, WHITE)
    y += 40
    maps = [
        ('v5621_island_field.png', '① 태초의 섬 v2 · 121타일 (11×11 · 27,104×15,246)', '12구역 · 45캠프 · 85슬롯 · Lv.1~13 · 태초 마을+부두 안전구역 · 시야 1,650'),
        ('v5621_bridge_c6_keeper.png', '1.4 끝없는 대교 11×1 · 11타일 (27,104×1,386)', '4구역 · 13캠프 · 18슬롯 · Lv.10~13 · C6 등대지기 Lv.13 (2,900HP) · 시야 1,900'),
        ('v5621_gateway_bridge_xray.png', '1.5 관문길 v4 · 121타일 (11×11)', '9구역 · 36캠프 · 56슬롯 · Lv.10~23 · 서단 대교 X-ray 난간 · 시야 1,650'),
        ('v5621_field_silver_citadel.png', '③ 백은의 성채 11×11 · 121타일 (도시 50 + 외곽 71)', '12구역 · 45캠프 · 73슬롯 · Lv.10~40 · 백은 마을 안전구역 · 시야 1,500'),
        ('v5621_field_cherry_path.png', '3.5 벚꽃길 2×10 v3 · 20타일 (q90 1.66MB)', '3구역 · 9캠프 · 13슬롯 · Lv.22~36 · ③↔④ 연결 길 · 시야 1,250'),
        ('v5621_field_fairy_forest.png', '④ 요정의 안개숲 6×6 HQ v2 · 36타일 (q90 1.57MB)', '6구역 · 19캠프 · 35슬롯 · Lv.35~46 · 안개숲 마을 · 숲의 수호자 · 시야 1,050'),
    ]
    cw = (W - M * 2 - 24) // 3; ch = int(cw * 720 / 1280)
    for i, (fn, t1, t2) in enumerate(maps):
        col = i % 3; row = i // 3
        x = M + col * (cw + 12); yy = y + row * (ch + 62)
        im = fit(canvas, f'{RAW}/{fn}', cw, ch)
        canvas.paste(im, (x, yy))
        d.rectangle((x, yy, x + cw, yy + ch), outline=(90, 104, 128), width=2)
        txt(d, (x + 2, yy + ch + 4), t1, f_b, GOLD)
        txt(d, (x + 2, yy + ch + 26), t2, f_s, SUB)
    y = y + 2 * (ch + 62) + 6
    d.rounded_rectangle((M, y, W - M, y + 68), radius=12, fill=(14, 24, 26), outline=(60, 130, 120), width=2)
    txt(d, (M + 16, y + 10), '포탈 10/10 양방향 실보행 전환 PASS:', f_b, TEAL)
    txt(d, (M + 16, y + 34), '①태초의 섬 → 🌉1.4 대교 → 1.5 관문길 → ③백은 성채 → 3.5 벚꽃길 → ④안개숲 → 벚꽃길 → 백은 성채 → 관문길 → 대교 → 태초의 섬  ·  ①→② 잿빛 지하묘지 석조 성문 ✓  (상단 탭 7개: 태초의 섬·끝없는 대교·관문길·잿빛 지하묘지·백은 성채·벚꽃길·요정의 안개숲)', f_s, WHITE)
    y += 88
    # ══ 2. 아이콘 8종 + 성향 4색 ══
    txt(d, (M, y), '② 정식 아이콘 8종 (HERO_ICON_VER 5621) · 성향별 패시브 4색 컬러 차등 (#68406)', f_h1, WHITE)
    y += 42
    # 카리나/검성 2x2 (미니 상태창 상단 크롭)
    k = Image.open(f'{RAW}/v5621_icons_karina.png').convert('RGB').crop((0, 14, 240, 174))
    sw = Image.open(f'{RAW}/v5621_icons_sword.png').convert('RGB').crop((0, 186, 240, 346))
    k = k.resize((k.width * 2, k.height * 2), Image.LANCZOS); sw = sw.resize((sw.width * 2, sw.height * 2), Image.LANCZOS)
    panel(canvas, M, y, 488, 418, '카리나 2×2 (구 v5 세이브 리더 key karina)', '영혼 수확 · 영혼 소환 + 스킬북 잠금 2칸')
    canvas.paste(k, (M + 4, y + 62))
    panel(canvas, M + 504, y, 488, 418, '검성 2×2 (sword_saint_v4)', '섬광 검기 · 불멸의 서약 + 스킬북 잠금 2칸')
    canvas.paste(sw, (M + 508, y + 62))
    # quiver + aura strip
    x2 = M + 1008
    panel(canvas, x2, y, 756, 418, '낡은 가죽 화살통 전용 아이콘 + 패시브 줄 4종 28px', 'atlasIcon 커스텀 · 장비 세이브 마이그레이션 포함')
    q = Image.open(f'{RAW}/v5621_quiver_icon.png').convert('RGB').resize((192, 160), Image.LANCZOS)
    canvas.paste(q, (x2 + 18, y + 66)); d.rectangle((x2 + 18, y + 66, x2 + 18 + 192, y + 66 + 160), outline=(90, 104, 128), width=2)
    txt(d, (x2 + 222, y + 82), 'equip_quiver_leather.webp (256px)', f_s, WHITE)
    txt(d, (x2 + 222, y + 104), "gearIconName(subweapon, 화살통) = 'quiver_leather'", f_s, SUB)
    txt(d, (x2 + 222, y + 126), '기존 세이브 아이콘 eq_bow → quiver_leather 교정', f_s, SUB)
    # aura strip (4색 × 2배) + passive row
    auras = ['v5621_aura_guard', 'v5621_aura_assault', 'v5621_aura_growth', 'v5621_aura_special']
    ax = x2 + 18
    for i, n in enumerate(auras):
        a = Image.open(f'{RAW}/{n}.png').convert('RGB').crop((48, 0, 124, 42))
        a = a.resize((int(a.width * 2.3), int(a.height * 2.3)), Image.LANCZOS)
        canvas.paste(a, (ax + i * 186, y + 232))
        lbl = ['수호(청금·파랑)', '공세(홍금·빨강)', '성장·재물(에메랄드)', '특수·희소(보라·금빛)'][i]
        txt(d, (ax + i * 186 + 50, y + 334), lbl, f_xs, SUB)
    pr = Image.open(f'{RAW}/v5621_passive_row_4icons.png').convert('RGB')
    pr = pr.resize((pr.width * 2, pr.height * 2), Image.LANCZOS)
    canvas.paste(pr, (x2 + 18, y + 362))
    txt(d, (x2 + 18 + pr.width + 12, y + 376), '태초의 · 성향(passive_trait_aura) · 패시브(passive_shield_def) · 전투 성향(passive_shield_magic)', f_xs, SUB)
    y += 418 + 22
    # ══ 3. 미니맵 원형 시야 ══
    txt(d, (M, y), '③ 미니맵 원형 시야 (#68497) — 전역 몬스터 표기 금지 · 리더 중심 visionRadiusWorldPx 안만 실시간 점 표시', f_h1, WHITE)
    y += 42
    panel(canvas, M, y, 760, 300, '시야 안 (부두 초원 · 반경 1,650 world px)', '근처 2마리 + 기존 1마리 표시 · 먼 1마리(시야 밖) 숨김 · dots 4 = 리더+3')
    mv = Image.open(f'{RAW}/v5621_minimap_visible.png').convert('RGB'); mv = mv.resize((int(mv.width * 1.5), int(mv.height * 1.5)), Image.LANCZOS)
    canvas.paste(mv, (M + 18, y + 66)); d.rectangle((M + 18, y + 66, M + 18 + mv.width, y + 66 + mv.height), outline=(90, 104, 128), width=2)
    txt(d, (M + 18 + mv.width + 22, y + 78), '시야 원(에메랄드 점선) 안의 몬스터만 점 표시', f_s, TEAL)
    txt(d, (M + 18 + mv.width + 22, y + 102), '시야 밖 몬스터는 그려지지 않음 (hid 1)', f_s, SUB)
    txt(d, (M + 18 + mv.width + 22, y + 126), '점 = 리더 + 동료 + 시야 안 몬스터', f_s, SUB)
    panel(canvas, M + 784, y, 760, 300, '시야 밖 (태초 마을 정리 후 · 같은 반경)', '남은 몬스터 전부 시야 밖 → 표시 0 · dots 1 (리더만)')
    mh = Image.open(f'{RAW}/v5621_minimap_hidden.png').convert('RGB'); mh = mh.resize((int(mh.width * 1.5), int(mh.height * 1.5)), Image.LANCZOS)
    canvas.paste(mh, (M + 802, y + 66)); d.rectangle((M + 802, y + 66, M + 802 + mh.width, y + 66 + mh.height), outline=(90, 104, 128), width=2)
    txt(d, (M + 802 + mh.width + 22, y + 78), '시야 안 몬스터 0 → 점 0', f_s, TEAL)
    txt(d, (M + 802 + mh.width + 22, y + 102), 'dots = 1 + 시야 안 몬스터 수', f_s, SUB)
    txt(d, (M + 802 + mh.width + 22, y + 126), '맵별 반경: ①1,650 · 대교1,900 · 1.5 1,650', f_s, SUB)
    txt(d, (M + 802 + mh.width + 22, y + 150), '③1,500 · 벚꽃1,250 · ④1,050', f_s, SUB)
    y += 300 + 22
    # ══ 4. 발밑 동그라미 제거 ══
    txt(d, (M, y), '④ 발밑 동그라미(원형 링) 제거 (#68561) — 모든 캐릭·몹 기본 흰/금색 링 제거 · 접촉 그림자만 유지 · 타겟 붉은 외곽선 유지', f_h1, WHITE)
    y += 42
    bw = (W - M * 2 - 16) // 2; bh = int(bw * 720 / 1280)
    b1 = fit(canvas, f'{ROOT}/shots_v5_6_20/raw/after_1280_field.png', bw, bh)
    canvas.paste(b1, (M, y)); d.rectangle((M, y, M + bw, y + bh), outline=(150, 90, 90), width=2)
    txt(d, (M + 8, y + 6), 'BEFORE v5.6.20 — 캐릭·몹 발밑 원형 링/글로우', f_b, (255, 170, 170))
    b2 = fit(canvas, f'{RAW}/v5621_ring_after.png', bw, bh)
    canvas.paste(b2, (M + bw + 16, y)); d.rectangle((M + bw + 16, y, M + bw + 16 + bw, y + bh), outline=(90, 150, 120), width=2)
    txt(d, (M + bw + 24, y + 6), 'AFTER v5.6.21 — visibleRingMeshes 0 · glow 0 · 불티/접촉 그림자만', f_b, TEAL)
    y += bh + 12
    txt(d, (M, y), "A.v5621Rings() = { visibleRingMeshes: 0, visibleGlowMeshes: 0, visibleSparkPoints: 0, auraUnits: 0 } · 적 26~40마리 필드 실측 (makeGradeAura 링·글로우 제거 · makeSwordSaintAura 링 제거)", f_s, SUB)
    y += 30
    # ══ 5. 서단 대교 X-ray ══
    txt(d, (M, y), '⑤ 1.5 서단 대교 앞쪽 난간 X-ray (#68616 · #68627) — 난간 띠 = walk=255 + shade_occl>8 · 그 밑 앞벽/아치/기둥/물 = walk=0 + shade 0', f_h1, WHITE)
    y += 42
    bef = gw_region_overlay(True); aft = gw_region_overlay(False)
    panel(canvas, M, y, bef.width + 24, bef.height + 62, 'BEFORE · 1.5 서단 대교 (master 0..430 × 1880..2160)', '노랑 = walk=255 · 자홍 = walk=255 + X-ray · 원본 #68266 교정본')
    canvas.paste(bef, (M + 12, y + 50))
    xa = M + bef.width + 44
    panel(canvas, xa, y, aft.width + 24, aft.height + 62, 'AFTER · 난간 띠 X-ray (rows 2019–2056 × cols 0–359 = 13,680px)', '난간 띠 walk=255 + shade 170 (자홍) · 앞벽·아치·기둥·물 walk=0·shade=0 (노랑/자홍 0)')
    canvas.paste(aft, (xa + 12, y + 50))
    xs = xa + aft.width + 44
    panel(canvas, xs, y, W - M - xs, aft.height + 62, '불변식 · 실측', None)
    lines = ['walk=0 ∩ shade_occl>8 == 0 px — 6맵 전부 0', '①v2 0 · 1.4대교 0 · 1.5v4 0 · ③ 0 · 벚꽃 0 · ④ 0',
             '난간 띠 walk255 = 13,680 px = 전량 X-ray', '그 밑 앞벽 2057–2139행: walk255 0 · shade8 0',
             '걸음 좌표 (0.045, 0.858) walk=1 shade>0 확인', '걸음 좌표 (0.045, 0.880) walk=0 blocked ✓',
             '끝없는 대교 11×1 난간 X-ray 17,567px (원본 유지)', '난간 위를 걸으면 반투명 X-ray로 비쳐 보임']
    for i, ln in enumerate(lines):
        txt(d, (xs + 14, y + 50 + i * 24), ln, f_s, TEAL if i < 3 else WHITE)
    y += aft.height + 84
    # ══ 6. 요약 ══
    d.rounded_rectangle((M, y, W - M, y + 252), radius=14, fill=(13, 17, 26), outline=(200, 160, 70), width=2)
    txt(d, (M + 18, y + 12), '⑥ v5.6.21 검증 요약 — 로컬 Playwright %d/%d PASS (A 20 · B 20 · C 4)' % (S['pass'], S['total']), f_h2, GOLD)
    sumlines = [
        '버전 v5.6.21 — title / hud-badge / sheet-kicker / updateZoneUi / A.v5621 (완전) · 0 크레딧 (Tripo 0 · images 0 · videos 0) · 새 localStorage 키 0',
        '대륙 정본: 6맵 · 46 사냥존 · 167 캠프 · 280 슬롯 · 10 양방향 경계포탈 + ①→② 지하묘지 성문 · 안전구역 4곳 (태초 마을+부두 · 백은 5×10 · 안개숲 마을) · 사망 마을 귀환 유지',
        '신규 몬스터·보스 6종: 등대지기(저주받은 기사 GLB ×1.18 틴트) · 버그베어 우두머리(버그베어 ×1.35) · 안개 요정(다크엘프 ×0.80) · 수정 정령(슬라임 ×2.0) · 가시 덩굴 골렘(버그베어 ×0.95) · 숲의 수호자(보물지기 ×1.30) — 기존 GLB 재사용 + 컬러 틴트 구분 (정직 기록)',
        '자산 통합 65.48MB — 타일 430장 (①②1.5③ 121+11+121+121 · 벚꽃 20 q90 1.66MB · 안개숲 36 q90 1.57MB) · 마스크 12장 · 미니맵 6장 · 정식 아이콘 8종 (256px WebP)',
        '미구현·보류: ③ 남문 수직 석교 교정본(가능 시 반영 항목)은 마스크 재작업 필요로 미반영 · 1.5 시내 목교 2곳 / ① 석조 대교 앞난간 띠 X-ray는 별도 마스크 검수 필요 (미검증) · 카리나·검성 아이콘은 구 v5 세이브(key karina)와 검성 comp 실캡처로 확인',
        'gh-pages 슬림 유지: index.html · assets/ · names_800.json · .nojekyll · shots_v5_6_21/ 1폴더만 발행 (이전 shots 제거 · main 기록 보존) · 라이브 검증 보고서 shots_v5_6_21/live_v5621_report.json',
    ]
    for i, ln in enumerate(sumlines):
        txt(d, (M + 18, y + 48 + i * 31), ln, f_s if i != 5 else f_xs, WHITE if i < 5 else SUB)
    y += 252 + 24
    out = canvas.crop((0, 0, W, y))
    out.save(f'{OUT}/v5_6_21_board.png', optimize=True)
    print('board saved', out.size, os.path.getsize(f'{OUT}/v5_6_21_board.png'))

build()
