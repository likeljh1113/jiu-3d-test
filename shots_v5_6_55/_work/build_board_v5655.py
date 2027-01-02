#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = ROOT + '/shots_v5_6_55/_work/'
S = W + 'shots/'
OUT = ROOT + '/shots_v5_6_55/'
F = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
Fb = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf'
if not os.path.exists(Fb): Fb = F
def font(sz, bold=False): return ImageFont.truetype(Fb if bold else F, sz)
BW = 1600; PAD = 28
BG = (14, 18, 22); FG = (232, 226, 210); ACC = (255, 210, 120); DIM = (150, 162, 166); TEAL = (120, 235, 220)
sections = []
def sec(title, items, sub=''): sections.append((title, items, sub))

sec('1) ① 새 태초의 섬 v2 — 새 아트(SPAN 22 · 11×11) · 광장 부스 3(베스·톰·보브) · 3시 석교↔끝없는 대교 · ② 지하묘지 계단',
    [(S + 's01_plaza_booths.jpg', '① 태초 마을 광장 — 새 아트·재회 말풍선(베스)·포션/스킬북/채가 오픈 부스·미니맵 v2·HUD v5.6.55', 760),
     (S + 's08_east_causeway_portal.jpg', '동단 3시 석교 — 대교 9시 서단으로 가는 포탈(레드 라인) · 포탈 HUD 문구', 760),
     (S + 's09_catacomb_stairs.jpg', '② 잿빛 지하묘지 계단 입구 (0.6302, 0.1045) — Lv.15+ 진입', 760),
     (W + 'island_v2_env_overlay3.jpg', 'env_alive 신 섬 마스크(파랑) — 깊은 바다+얕은 여울(splash)+북쪽 샘·개울 19.95% · 석교 제외', 760)],
    '아트: 363타일(4K 3840×2160 / 2.5K 2464×1386 / 1K 1024×576) · 최소 마스크 4224×2376(walk 81.716% · xray>8 9.62% · walk=0∩xray>8=0px · 수관 19 실루엣) ·'
    ' splash_mask 6.58% · 존 12 · 안전구역 taecho_town · 포탈 3(to_highway·to_catacomb·bridge to_island) · 부스 uv 실측 정합(베스 0.1116,0.3902 / 톰 0.0707,0.5159 / 보브 0.119,0.6614)')

sec('2) 수변 3인방 — 크랩맨 · 머맨 · 라미아 (3D GLB 상체 리깅 + 리그 포즈 + 말풍선 대사 24줄)',
    [(S + 's02_crabman_beach.jpg', '남부 백사장 — 크랩맨 (65본 · 19,606tri · base 1.5 · Lv.13~18)', 496),
     (S + 's03_merman_lagoon.jpg', '얕은 여울 — 머맨 (65본 · 19,338tri)', 496),
     (S + 's04_lamia_dark_pond.jpg', '다크 반딧불 연못 — 라미아 (78본 · 19,504tri · 상체 poseKarina 래핑)', 496),
     (S + 's05_lamia_bubble.jpg', '라미아 전조 말풍선 — 「내 비늘을 똑바로 보려무나.」 (말풍선 3트리거 aggro 12s·hit 4s쿨·death)', 760),
     (S + 's07_pond_env_alive.jpg', '다크 반딧불 연못 — 3D env_alive 반딧불(36)+포말(16)=52입자 1드로우콜 (아핀 추종)', 760)],
    'GLB: crabman_h35_opt 1,064,700B · merman_h35_opt 1,094,808B · lamia_h35_opt 986,820B (0 크레딧 기존 자산) · ENEMY_DEFS·DROPS·MOTION_CLASS(beast/lancer/boss) ·'
    ' 라미아 poseKarina 래핑 실측 — 상체 11본(BoneRoot·Waist·Spine01/02·Head·L/R_Upperarm·Forearm·Hand) 변경 · 하체 다리 16본 쿼터니언 불변 · 실교전 aggro 말풍선 ON · 로어 24줄 팩')

sec('3) 물가 첨벙(splash_mask 4×4) + ① 새 태초의 섬 v2 CC0 앰비언스 6스템 + 새 섬 환경 정합 수정',
    [(S + 's06_lagoon_splash.jpg', '얕은 여울 첨벙 — splash_mask nowUV true · plays 1 · active 1 · 물소리 sfx 1', 760),
     (S + 's10_bridge_arrival.jpg', '3시 석교 포탈 → 끝없는 대교 서단(u 0.03, v 0.50) 도착 · 미니맵 「대교 서단 실시간」', 760),
     (W + 'v5655_live_crabman_1280.jpg', 'LIVE v5.6.55 — 남부 백사장에 크랩맨 실스폰(3D · 붉은 갑각)', 760),
     (W + 'v5655_live_chatter_1280.jpg', 'LIVE v5.6.55 — 크랩맨 전조 말풍선 실측', 760)],
    '앰비언스: assets/sfx/island_v2/ogg 12 + mp3 12 (CC0 6스템: breeze·birds·sand_waves·sea_breeze·pond_water·crickets · 루트 WAV 마스터 26MB 는 사이트 용량 이유로 미복사) ·'
    ' 존별 setZone(0.25s)·타맵 setMap off 실측(town_plaza → south_beach → dark_pond) · ※ 아티팩트 2건 제거: (1) 2D env_alive 가 구 섬 마스크로 새 섬 위에 물결·사각 블러를 그리던 것 → island_v2_env_v1.png ·'
    ' (2) 타일 상한 9(메모리 유지) 유지 — 보이는 타일은 카메라 중심 근접순 우선 · 가장자리 4×4 창 바깥은 2710×1524 전도 fallback_full.jpg(섬 톤 필터 해제)로 메움')

metrics = [
 '■ 검증 지표 (로컬 42/42 PASS · 라이브 GitHub Pages 13/13 PASS · 0 크레딧)',
 '· 버전/캐시: 타이틀·배지·kicker v5.6.55 · ?v=5655 97곳 · ?v=5654 0 · 콘솔 0 · 404 0 · __errors 0 · index sha 469ab1e863586d54 (라이브 일치)',
 '· 새 섬 v2: SPAN 22 · W 27104 H 15246 · 11×11 · 타일 3티어(4K/2.5K/1K 각 121장) · walkable 81.716%(8,201,244px) · xray>8 9.62% · walk=0∩xray>8=0px · 마스크 4224×2376 · splash 6.58%(660,873px)',
 '· walk 실측: 132점 전부 walkOk(광장·부스·포탈·계단·여울·백사장·유적) · walkFrac 0.8148 · AUTO 25초 moved 5.2~6.2wu · w0 탈출 0 · stuck ≤ 5틱',
 '· env_alive: 52입자(반딧불 36 + 포말 16) · 1 드로우콜 · xf px 0 · pz 33.01 · sx 1.4157 · sz 5.8943 · 맵 이탈 시 dispose · island_v2_env_v1.png 물 19.95%(바다+여울+샘·개울 · 석교 제외)',
 '· 수변 3인방: GLB 3종 loaded·rig(65/65/78본 · mapped 20/20/1) · 라미아 상체 11본 변경·하체 16본 불변 · 실스폰 base 1.5 · aggro 말풍선 ON · 로어 24줄',
 '· EXP_TABLE_V6: need15/16/17 = 26,760 / 32,870 / 40,140 · EXP_TABLE_V5 별칭 동일 · 총합 194,246,555',
 '· 심연의 첨탑 정본 v2: gateSealed Lv.14 true / Lv.15 false · 등대지기 HP 8,200 · ATK 40 · DEF 8 · EXP 1,100 · 알림 반경 <1.2 · 쿨 180s · 40줄 정본 팩',
 '· 앰비언스: 6스템 전환 실측(광장 breeze↑ · 백사장 sand_waves 1.51·crickets≈0 · 다크 연못 pond_water↑·crickets↑) · 타맵 mapOn false·loop 정지 · failed {}',
 '· 도중 수정: 2D env_alive 구 섬 마스크(옛 물가 좌표 → 새 섬 위 물결·사각 블러) → 신규 마스크 · 타일 가장자리 저해상 fallback 블러 → 전도 fallback_full.jpg(2710×1524) · TILE_STREAM_MAX 9 유지(메모리)',
 '· 로컬 42/42: 파트 A 36(섬·env·수변·첨벙·EXP·첨탑·앰비언스) + 파트 B 6(포탈 3방향·자동보행·콘솔 0) · 4GB 소프트렌더 환경이라 파트 분리 세션으로 실측 · 짧은 세션 shots_v5655 console/404/__errors 전부 0',
 '· 라이브 13/13: index sha 일치 · 자산 24종 HTTP 200+sha · 부팅·env·EXP·첨탑·GLB 3종·실스폰·말풍선·첨벙·앰비언스·콘솔 0',
 '· 기준 origin/gh-pages 8cc6b46(v5.6.54) → 9cee40b (v5.6.55 코드 · cba40bd+9cee40b) · Tripo 0 · images 0 · 0 크레딧',
]
meas = ImageDraw.Draw(Image.new('RGB', (10, 10)))
def wrap(text, fnt, maxw):
    out, cur = [], ''
    for ch in text:
        if ch == '\n':
            out.append(cur); cur = ''; continue
        if meas.textlength(cur + ch, font=fnt) > maxw:
            out.append(cur); cur = ch
        else: cur += ch
    out.append(cur); return out
blocks = []; y = 0
blocks.append(('head', None, 118)); y += 118
for title, items, sub in sections:
    tf = font(22, True); sf = font(15)
    tl = wrap('▶ ' + title, tf, BW - 2 * PAD)
    sl = wrap(sub, sf, BW - 2 * PAD) if sub else []
    h = 16 + len(tl) * 30 + (len(sl) * 21 + 6 if sl else 0) + 10
    lines, cur, cw = [], [], 0
    for it in items:
        w = it[2]; add = w + (16 if cur else 0)
        if cur and cw + add > (BW - 2 * PAD): lines.append(cur); cur, cw = [], 0; add = w
        cur.append(it); cw += add
    if cur: lines.append(cur)
    for ln in lines:
        tot = sum(i[2] for i in ln) + 16 * (len(ln) - 1); sc = min(1.0, (BW - 2 * PAD) / tot); imax = 0
        for (p, cap, w) in ln:
            im = Image.open(p).convert('RGB'); ww = int(w * sc); hh = int(round(im.height * ww / im.width)); imax = max(imax, hh)
        h += imax + 8 + 44 + 12
    h += 22
    blocks.append(('sec', (title, items, sub, lines), h)); y += h
mf = font(16); ml = []
for m in metrics: ml += wrap(m, mf, BW - 2 * PAD)
blocks.append(('metrics', ml, 18 + len(ml) * 26 + 18)); y += blocks[-1][2]
canvas = Image.new('RGB', (BW, y + 8), BG); d = ImageDraw.Draw(canvas); yy = 0
for kind, payload, h in blocks:
    if kind == 'head':
        d.rectangle([0, 0, BW, 112], fill=(22, 28, 34))
        d.text((PAD, 18), '《JIU ONLINE》 3D · v5.6.55 검수 보드', font=font(34, True), fill=ACC)
        d.text((PAD, 66), '① 새 태초의 섬 v2(SPAN 22 · 새 아트·부스 3) · 반딧불+포말 env_alive · 수변 3인방 3D+말풍선 24 · EXP_TABLE_V6 · 심연의 첨탑 v2 · CC0 앰비언스 6스템 · 0 크레딧', font=font(16), fill=FG)
        yy += h; continue
    if kind == 'sec':
        title, items, sub, lines = payload
        tf = font(22, True); sf = font(15); cf = font(14)
        cy = yy + 14
        for t in wrap('▶ ' + title, tf, BW - 2 * PAD): d.text((PAD, cy), t, font=tf, fill=ACC); cy += 30
        if sub:
            for t in wrap(sub, sf, BW - 2 * PAD): d.text((PAD, cy), t, font=sf, fill=TEAL); cy += 21
            cy += 6
        cy += 10
        for ln in lines:
            tot = sum(i[2] for i in ln) + 16 * (len(ln) - 1); sc = min(1.0, (BW - 2 * PAD) / tot); ims = []
            for (p, cap, w) in ln:
                im = Image.open(p).convert('RGB'); ww = int(w * sc); hh = int(round(im.height * ww / im.width)); ims.append((im.resize((ww, hh), Image.LANCZOS), cap, ww))
            imax = max(i[0].height for i in ims); xx = PAD
            for im, cap, ww in ims:
                canvas.paste(im, (xx, cy)); d.rectangle([xx, cy, xx + ww - 1, cy + im.height - 1], outline=(70, 80, 88))
                cly = cy + imax + 6
                for t in wrap(cap, cf, ww)[:2]: d.text((xx, cly), t, font=cf, fill=FG); cly += 20
                xx += ww + 16
            cy += imax + 8 + 44 + 12
        yy += h; continue
    if kind == 'metrics':
        d.rectangle([0, yy, BW, yy + h], fill=(20, 26, 30))
        cy = yy + 12
        for t in payload:
            d.text((PAD, cy), t, font=mf, fill=(FG if t.startswith('■') else (200, 206, 204))); cy += 24
        yy += h; continue
canvas.save(OUT + 'v5_6_55_board_view.jpg', quality=86, optimize=True)
print('board', canvas.size, os.path.getsize(OUT + 'v5_6_55_board_view.jpg'))
n = 4; ph = canvas.height // n
for i in range(n):
    c = canvas.crop((0, i * ph, BW, min(canvas.height, (i + 1) * ph + 60)))
    c.save(W + 'board_part%d.jpg' % (i + 1), quality=84)
    print('part', i + 1, c.size)
