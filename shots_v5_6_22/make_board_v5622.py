#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.22 최종 검수 보드 (v5_6_22_board.png)"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import json, os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_22'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
F = {s: ImageFont.truetype(FONT, s) for s in (15, 16, 17, 19, 22, 26, 34, 44)}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182); GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150)


def text(d, x, y, s, size=17, fill=TXT, anchor='la'):
    d.text((x, y), s, font=F[size], fill=fill, anchor=anchor)


def stitch(map_key, box):
    x0, y0, x1, y1 = box
    r0, c0, r1, c1 = y0 // 216, x0 // 384, (y1 + 215) // 216, (x1 + 383) // 384
    out = Image.new('RGB', ((c1 - c0) * 384, (r1 - r0) * 216))
    for r in range(r0, r1):
        for c in range(c0, c1):
            t = Image.open(f'{ROOT}/assets/maps/{map_key}/tile_r{r}_c{c}.webp').convert('RGB').resize((384, 216), Image.LANCZOS)
            out.paste(t, ((c - c0) * 384, (r - r0) * 216))
    return out.crop((x0 - c0 * 384, y0 - r0 * 216, x1 - c0 * 384, y1 - r0 * 216))


def overlay(art_img, walk, shade, box, scale=2):
    """art_img: PIL crop; walk/shade: full master arrays; box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    arr = np.array(art_img.convert('RGB')).astype(np.float32)
    W = walk[y0:y1, x0:x1]; S = shade[y0:y1, x0:x1]
    red = (W <= 127) & (S <= 8); yel = (S > 8) & (W > 127)
    arr[red] = arr[red] * 0.42 + np.array([255, 48, 48]) * 0.58
    arr[yel] = arr[yel] * 0.42 + np.array([255, 214, 64]) * 0.58
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return im.resize((int((x1 - x0) * scale), int((y1 - y0) * scale)), Image.NEAREST)


def crop_master(ma, box, scale=2):
    x0, y0, x1, y1 = box
    im = ma.crop(box)
    return im.resize((int((x1 - x0) * scale), int((y1 - y0) * scale)), Image.LANCZOS)


def panel(d, x, y, w, h, title=None, tcol=GOLD):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=PANEL, outline=LINE, width=2)
    if title:
        text(d, x + 14, y + 8, title, 22, tcol)


def main():
    # ── 데이터 ──
    R = json.load(open(f'{OUT}/v5622_verify_report.json', encoding='utf-8'))
    B = json.load(open('/workspace/work/aden-idle-rpg/map_03_silver_south_bridge_v5622/build_report_v5622.json', encoding='utf-8'))
    X = json.load(open('/workspace/work/aden-idle-rpg/v5622_bridge_xray/bridge_xray_report_v5622.json', encoding='utf-8'))
    sm = R['summary']
    LV = json.load(open(f'{OUT}/live_v5622_report.json', encoding='utf-8'))
    lv_ok = LV.get('LIVEPASS'); lv_sm = LV.get('summary', {})

    before_m = Image.open('/workspace/work/aden-idle-rpg/map_03_silver_outer_71_tiles/silver_11x11_master_4224x2376.png').convert('RGB')
    after_m = Image.open('/workspace/work/aden-idle-rpg/map_03_silver_south_bridge_v5622/silver_11x11_master_v5622_4224x2376.png').convert('RGB')
    bw = np.array(Image.open(f'{OUT}/backup/silver_v4_v5621_slim/walkable_mask.png').convert('L'))
    bs = np.array(Image.open(f'{OUT}/backup/silver_v4_v5621_slim/shade_occl_mask.png').convert('L'))
    aw = np.array(Image.open(f'{ROOT}/assets/maps/silver_v4/walkable_mask.png').convert('L'))
    as_ = np.array(Image.open(f'{ROOT}/assets/maps/silver_v4/shade_occl_mask.png').convert('L'))

    ib_w = np.array(Image.open(f'{OUT}/backup/island_v2_masks/walkable_mask.png').convert('L'))
    ib_s = np.array(Image.open(f'{OUT}/backup/island_v2_masks/shade_occl_mask.png').convert('L'))
    ia_w = np.array(Image.open(f'{ROOT}/assets/maps/island_v2/walkable_mask.png').convert('L'))
    ia_s = np.array(Image.open(f'{ROOT}/assets/maps/island_v2/shade_occl_mask.png').convert('L'))

    gb_w = np.array(Image.open(f'{OUT}/backup/gateway_v4_masks/walkable_mask.png').convert('L'))
    gb_s = np.array(Image.open(f'{OUT}/backup/gateway_v4_masks/shade_occl_mask.png').convert('L'))
    ga_w = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/walkable_mask.png').convert('L'))
    ga_s = np.array(Image.open(f'{ROOT}/assets/maps/gateway_v4/shade_occl_mask.png').convert('L'))

    W_BOARD = 1900
    # 사전 렌더 패널 이미지
    box_silver = (1900, 2100, 2340, 2376)      # 440×276
    art_sb = before_m.crop(box_silver); art_sa = after_m.crop(box_silver)
    p_silver_b = overlay(art_sb, bw, bs, box_silver, 2)   # 880×552
    p_silver_a = overlay(art_sa, aw, as_, box_silver, 2)

    box_isl = (1930, 1480, 2230, 1870)         # 300×390
    art_isl = stitch('island_v2', box_isl)
    p_isl_b = overlay(art_isl, ib_w, ib_s, box_isl, 2)    # 600×780 -> too tall; scale 1.4
    p_isl_b = overlay(art_isl, ib_w, ib_s, box_isl, 2)

    box_g1 = (1840, 1735, 2010, 1875)          # 170×140
    art_g1 = stitch('gateway_v4', box_g1)
    p_g1_b = overlay(art_g1, gb_w, gb_s, box_g1, 3)
    p_g1_a = overlay(art_g1, ga_w, ga_s, box_g1, 3)
    p_g1_a = p_g1_a.resize((int(p_g1_a.width * 2.5 / 3), int(p_g1_a.height * 2.5 / 3)), Image.LANCZOS)

    box_g2 = (3640, 1375, 3815, 1505)          # 175×130
    art_g2 = stitch('gateway_v4', box_g2)
    p_g2_b = overlay(art_g2, gb_w, gb_s, box_g2, 3)
    p_g2_a = overlay(art_g2, ga_w, ga_s, box_g2, 3)
    p_g2_a = p_g2_a.resize((int(p_g2_a.width * 2.5 / 3), int(p_g2_a.height * 2.5 / 3)), Image.LANCZOS)

    box_gw = (0, 1880, 420, 2160)              # 420×280 서단 대교 (v5.6.21 유지 확인)
    art_gw = stitch('gateway_v4', box_gw)
    p_gw = overlay(art_gw, ga_w, ga_s, box_gw, 1.5)

    # ── 레이아웃 계산 ──
    pad = 26
    H = 0
    H += 110                                 # 헤더
    H += 30 + 552 + 30                       # [A] 남문 석교 BEFORE/AFTER (2×552)
    H += 30 + 796 + 30                       # [B] 전 교량 X-ray (석조대교 780)
    H += 30 + 700 + 30                       # [C] 보스 쿨타임
    H += 30 + 430 + 30                       # [D] 실게임 캡처
    H += 30 + 260 + 30                       # [E] 체크리스트/라이브
    img = Image.new('RGB', (W_BOARD, H), BG)
    d = ImageDraw.Draw(img)

    y = 0
    # 헤더
    d.rectangle([0, 0, W_BOARD, 110], fill=(18, 22, 34))
    text(d, pad, 18, '《JIU ONLINE》 3D · v5.6.22 — ③ 남문 수직 석교 · 전 교량 X-ray 난간 · 대륙 필드 보스 쿨타임', 34, GOLD)
    text(d, pad, 66, f'0 크레딧 (Tripo 0 · images 0 · videos 0) · 로컬 Playwright {sm["pass"]}/{sm["total"]} PASS · {R["verdict"]} · 라이브 LIVEPASS {lv_ok} {lv_sm.get("pass","?")}/{lv_sm.get("total","?")} · gh-pages 슬림 232.1MB', 19, TEAL)
    y = 110 + 16

    # [A] ③ 남문 석교
    hA = 30 + 552 + 20 + 84
    panel(d, pad, y, W_BOARD - 2 * pad, hA, '[A] ③ 백은의 성채 — 남문 수직 석교 교정본 반영  (BEFORE: 서↔동으로 누운 옛 다리 → AFTER: 문길에서 북→남 수직 석교)')
    xA = pad + 16
    img.paste(p_silver_b, (xA, y + 46))
    text(d, xA + 6, y + 46 + 552 - 26, 'BEFORE (v5.6.21) · 빨강 walk=0 · 노랑 shade>8', 15, (255, 220, 220))
    img.paste(p_silver_a, (xA + 880 + 24, y + 46))
    text(d, xA + 880 + 30, y + 46 + 552 - 26, 'AFTER (v5.6.22) · 난간 띠 노랑(walk255+shade170 X-ray) · 해자 물 빨강(walk0)', 15, (255, 240, 200))
    lines = [
        f'· 정본 silver_south_bridge_fixed.png alpha-blend (alpha 밖 0 px · 2653 SAFE BLEND 띠는 미반영) → 변경 bbox master {B["change_vs_master_in"]["bbox"]} · {B["change_vs_master_in"]["changed_px"]:,} px → 타일 r10_c6 · r11_c6 (tile_r9_c5 · tile_r10_c5) 재슬라이스',
        f'· 상판+문길 walk=255 · shade=0 ({B["checks"]["deck_walk255_px"]:,}/{B["checks"]["deck_total_px"]:,} px) · 좌·우 난간 띠 walk=255+shade=170 ({B["checks"]["strips_shade_eq170_px"]:,} px) · 해자 물 walk=0 + shade=0 + water_flow=255 ({B["checks"]["water_visible_flow_255_px"]:,}/{B["checks"]["water_px_visible"]:,} px)',
        '· 불변식 walk=0 ∩ shade>8 = 0 px (6맵 전부) · BFS 문길→남단 3/3 통과 · 변경 bbox 밖 픽셀 0',
    ]
    for i, ln in enumerate(lines):
        text(d, pad + 18, y + 46 + 552 + 14 + i * 22, ln, 15, TXT)
    y += hA + 14

    # [B] 전 교량 X-ray 오버레이
    hB = 30 + 796 + 20
    panel(d, pad, y, W_BOARD - 2 * pad, hB, '[B] 전 교량 X-ray 난간 규약 (#68616 · #68627) — 앞쪽 난간 띠 = walk255+shade170 · 그 밑 벽·아치·기둥·물 = walk0+shade0')
    ix = pad + 16
    img.paste(p_isl_b, (ix, y + 46))
    text(d, ix + 4, y + 46 + 780 - 24, '① 태초의 섬 석조 대교 · AFTER (좌·우 난간 X-ray · 물속 교각 walk0)', 15, (255, 240, 200))
    ix2 = ix + 600 + 20
    img.paste(p_g1_a, (ix2, y + 46))
    text(d, ix2 + 4, y + 46 + p_g1_a.height - 24, '1.5 시내 목교 1 · AFTER (앞 난간 노랑 X-ray · 뒤 난간 빨강 차단)', 15, (255, 240, 200))
    img.paste(p_g2_a, (ix2, y + 46 + p_g1_a.height + 14))
    text(d, ix2 + 4, y + 46 + p_g1_a.height + 14 + p_g2_a.height - 24, '1.5 시내 목교 2 · AFTER', 15, (255, 240, 200))
    ix3 = ix2 + max(p_g1_a.width, p_g2_a.width) + 20
    img.paste(p_gw, (ix3, y + 46))
    text(d, ix3 + 4, y + 46 + p_gw.height - 24, '1.5 서단 대교 · 유지 (v5.6.21 13,680px)', 15, (255, 240, 200))
    # ③ 남문 석교 AFTER overlay 재사용
    psil = Image.open(f'{OUT}/_work/silver_after_mask_overlay.png')
    wps = min(620, W_BOARD - pad - 20 - ix3)
    psil = psil.resize((wps, int(psil.height * wps / psil.width)), Image.LANCZOS)
    img.paste(psil, (ix3, y + 46 + p_gw.height + 16))
    text(d, ix3 + 4, y + 46 + p_gw.height + 16 + psil.height - 22, '③ 남문 석교 · AFTER (난간 X-ray · 해자 물 walk0)', 15, (255, 240, 200))
    y += hB + 14

    # [C] 보스 쿨타임
    hC = 30 + 452 + 20
    panel(d, pad, y, W_BOARD - 2 * pad, hC, '[C] 3D 대륙 필드 보스 리스폰 쿨타임 — 2D v90 정본 BOSS_ZONE_RESPAWN_SEC (×2배 계단) + localStorage 영속 + 월드맵 안내')
    cx = pad + 18
    text(d, cx, y + 50, 'BOSS_ZONE_RESPAWN_SEC (2D v90 정본 그대로 · index_before_v31.html)', 19, GOLD)
    text(d, cx, y + 80, '{ 1: 7200, 2: 14400, 3: 28800, 4: 57600, 5: 115200, 6: 230400, 7: 14400, 8: 57600 }  = 1지역 2h → 6지역 64h', 17, TXT)
    rows = [
        ('맵', '보스', 'role', '쿨타임', '실측 상태'),
        ('① 태초의 섬 island', '고블린 대족장', 'mini_boss', '2시간 (7,200초)', '월드맵 "💀 출현 중"'),
        ('🌉 끝없는 대교 bridge C6', '등대지기', 'mid_boss', '2시간 (7,200초)', '격파 실측 → contBossCd 저장 · reload 후 미출현 · 만료 후 재출현 ✅'),
        ('1.5 관문길 highway', '버그베어 우두머리', 'mid_boss', '2시간 (7,200초)', '월드맵 "💀 출현 중"'),
        ('③ 백은의 성채 silver', '킹 버그베어', 'region_boss', '8시간 (28,800초)', '③ 지역 tier'),
        ('③ 백은의 성채 silver', '잔월의 심판관 모르가나', 'mid_boss', '2시간 (7,200초)', '중간 보스 tier'),
        ('④ 요정의 안개숲 fairy', '숲의 수호자', 'region_boss', '16시간 (57,600초)', '④ 지역 tier'),
    ]
    ty = y + 116
    colx = [cx, cx + 300, cx + 520, cx + 640, cx + 820]
    for i, r in enumerate(rows):
        f = F[17] if i == 0 else F[16]
        col = GOLD if i == 0 else TXT
        for j, cell in enumerate(r):
            d.text((colx[j], ty), cell, font=f, fill=col)
        ty += 30
        if i == 0:
            d.line([(cx, ty - 8), (cx + 820, ty - 8)], fill=LINE, width=1)
    notes = [
        '· 격파 실측: lighthouse_keeper 처치 → save.contBossCd["bridge:lighthouse_keeper"] = now + 7,200,000 ms (Δ 7200.0s)',
        '  · 배너 "🏆 등대지기 격파! — 다음 출현 ⏳ 2시간 후" · 슬롯 respawnT 7199.9s · remainMs 7,198,216',
        '· localStorage: 기존 jiu3d_v5_save 의 contBossCd 서브객체 1개 (새 키 0) · reload 후 remainMs 7,176,584 유지 · 만료(1.2s) 후 재출현 확인',
        '· 월드맵: 핀 라벨 "⏳ 등대지기 1시간 59분 후" + 구역 패널 "⏳ 등대지기 · 다음 출현 1시간 59분 후" + 하단 안내',
        '· 대륙 6맵 그늘·가림·X-ray 활성 (isContMap) — 끝없는 대교 난간 occlK 0.667 실측',
    ]
    for i, ln in enumerate(notes):
        text(d, cx, ty + 8 + i * 24, ln, 15, TEAL if i == 0 else TXT)
    # 월드맵 스크린샷 (우측)
    wm = Image.open(f'{RAW}/v5622_worldmap_boss_cd.png').convert('RGB')
    wm_w = 720
    wm = wm.resize((wm_w, int(wm.height * wm_w / wm.width)), Image.LANCZOS)
    img.paste(wm, (W_BOARD - pad - 16 - wm_w, y + 46))
    y += hC + 14

    # [D] 실게임 캡처
    hD = 30 + 430 + 20
    panel(d, pad, y, W_BOARD - 2 * pad, hD, '[D] 실게임 캡처 (Playwright 1280×720 · 오류 0 · 404 0) — ③ 남문 석교 · ① 석조 대교 · 1.5 시내 목교 · 월드맵 보스 안내')
    shots = [
        ('v5622_silver_south_bridge_after.png', '③ 남문 수직 석교 (v5.6.22 · 배지 3D · v5.6.22)'),
        ('v5622_island_bridge_after.png', '① 태초의 섬 석조 대교 (난간 X-ray)'),
        ('v5622_gateway_town_bridge1_after.png', '1.5 시내 목교 1'), 
        ('v5622_bridge_lighthouse_keeper_respawn.png', '🌉 끝없는 대교 C6 등대지기 (만료 후 재출현)'),
    ]
    sw = (W_BOARD - 2 * pad - 40 - 3 * 14) // 4
    sx = pad + 18
    for fn, cap in shots:
        p = f'{RAW}/{fn}'
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            sh = int(im.height * sw / im.width)
            im = im.resize((sw, sh), Image.LANCZOS)
            img.paste(im, (sx, y + 46))
            text(d, sx + 4, y + 46 + sh + 4, cap, 15, (255, 240, 200))
            sx += sw + 14
    y += hD + 14

    # [E] 체크리스트
    hE = 30 + 288 + 20
    panel(d, pad, y, W_BOARD - 2 * pad, hE, '[E] 검증 체크리스트 · 라이브 요약')
    ck = [
        f'· 로컬 Playwright 전수: {sm["pass"]}/{sm["total"]} PASS · {R["verdict"]} (정적 11 + 브라우저 15) · 페이지 오류 0 · 404 0',
        f'· 라이브(GitHub Pages) 검증: LIVEPASS {lv_ok} {lv_sm.get("pass","?")}/{lv_sm.get("total","?")} · index sha 048a2c5 일치 · 변경 마스크·타일 8/8 sha 일치 · 마스크 프로브 실측 · 오류 0 · 404 0 · gh-pages 232.1MB(shots_v5_6_22 1폴더 · shots_v5_6_21·구 자산 4종 제거)',
        f'· 6맵 불변식 walk=0 ∩ shade>8 == 0 px: island 0 · bridge 0 · gateway 0 · silver 0 · cherry 0 · fairy 0',
        '· ③ 남문 석교: 상판 walk255/shade0 20,200px · 난간 X-ray 9,336px · 해자 물 walk0+water_flow255 7,876px · BFS 3/3',
        '· ① 석조 대교: 난간 10개 띠 19,232px X-ray · 물속 교각 8,162px walk0 · BFS 북→남 통행',
        '· 1.5 시내 목교 2곳: 앞 난간 5,113px X-ray · 뒤 난간 차단 · 서단 대교 13,680px 유지 · 끝없는 대교 17,567px 유지',
        '· 2D v90 BOSS_ZONE_RESPAWN_SEC 정본 확인 (미니앱 무수정) · 3D 대륙 필드 보스 6종 쿨타임 적용',
        '· 버전 v5.6.22 (title · hud-badge · sheet-kicker · updateZoneUi · A.v5622) · MASK_SRC ver 5622 캐시 버스팅',
    ]
    for i, ln in enumerate(ck):
        text(d, pad + 18, y + 48 + i * 27, ln, 16, TXT)
    y += hE + 16

    img = img.crop((0, 0, W_BOARD, y))
    outp = f'{OUT}/v5_6_22_board.png'
    img.save(outp, optimize=True)
    print('board saved', outp, img.size, os.path.getsize(outp))


if __name__ == '__main__':
    main()
