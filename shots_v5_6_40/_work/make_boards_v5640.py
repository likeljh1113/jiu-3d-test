#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 보드 2종 — v5_6_40_board.png · scale_audit_board.png"""
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_40'
RAW = ROOT + '/raw'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FR = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz, b=True): return ImageFont.truetype(FB if b else FR, sz)
BG = (10, 13, 18); GOLD = (242, 206, 110); TXT = (232, 232, 224); DIM = (150, 164, 172); TEAL = (120, 220, 210); RED = (255, 108, 92); GRN = (120, 230, 150)

def fit(img, w, h):
    img = img.convert('RGB'); r = min(w / img.width, h / img.height)
    return img.resize((max(1, int(img.width * r)), max(1, int(img.height * r))), Image.LANCZOS)

def wrap(d, text, font, maxw):
    out, cur = [], ''
    for ch in text:
        if ch == '\n': out.append(cur); cur = ''; continue
        if d.textlength(cur + ch, font=font) > maxw: out.append(cur); cur = ch
        else: cur += ch
    out.append(cur); return out

def board(name, title, sub, cells, width=1480, cols=2, ih=386, notes=None, foot=None):
    pad = 18; cw = (width - pad * (cols + 1)) // cols
    rows = (len(cells) + cols - 1) // cols
    ch_item = ih + 58
    headH = 92 if not sub else 120
    _d = ImageDraw.Draw(Image.new('RGB', (width, 10)))
    noteLines = []
    for t in (notes or []):
        noteLines += wrap(_d, t, F(16, False), width - 2 * pad)
    noteH = (len(noteLines) * 25 + 26) if noteLines else 0
    totalH = headH + rows * ch_item + noteH + pad + 46
    im = Image.new('RGB', (width, totalH), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 6], fill=GOLD)
    d.text((pad, 14), title, font=F(34), fill=GOLD)
    if sub: d.text((pad, 60), sub, font=F(18, False), fill=TXT)
    y0 = 76 if not sub else 102
    y = y0 + 8
    for i, c in enumerate(cells):
        r = i // cols; k = i % cols
        x = pad + k * (cw + pad); yy = y + r * ch_item
        p, label, tag = c[0], c[1], (c[2] if len(c) > 2 else None)
        d.rectangle([x, yy, x + cw, yy + ih], outline=(46, 54, 64))
        fp = p if os.path.isabs(p) else RAW + '/' + p
        if os.path.exists(fp):
            im.paste(fit(Image.open(fp), cw, ih), (x + (cw - fit(Image.open(fp), cw, ih).width) // 2, yy + (ih - fit(Image.open(fp), cw, ih).height) // 2))
        else:
            d.text((x + 12, yy + 12), 'MISSING ' + os.path.basename(p), font=F(16), fill=RED)
        lb = label
        while d.textlength(lb, font=F(18)) > cw - 8 and len(lb) > 4: lb = lb[:-2]
        if lb != label: lb = lb[:-1] + '…'
        d.text((x + 4, yy + ih + 4), lb, font=F(18), fill=TXT)
        if tag:
            tg = tag
            while d.textlength(tg, font=F(15, False)) > cw - 8 and len(tg) > 4: tg = tg[:-2]
            d.text((x + 4, yy + ih + 30), tg, font=F(15, False), fill=TEAL)
    if notes:
        yy = y + rows * ch_item + 8
        for ln in noteLines:
            d.text((pad, yy), ln, font=F(16, False), fill=DIM); yy += 25
    if foot:
        d.text((pad, totalH - 40), foot, font=F(15, False), fill=DIM)
    path = ROOT + '/' + name; im.save(path); print('saved', path, im.size)

def audit():
    cells = [
        ('audit_island.jpg', '① 태초의 섬 — 마을 광장 (기준 맵)', '포석 1장 ≈ 영웅 1/3 키 · 우물 1.5× 영웅 · 1:1 적합'),
        ('audit_bridge.jpg', '1.4 끝없는 대교', '다리 상판·난간 비율 1:1 적합'),
        ('audit_catacomb.jpg', '② 잿빛 지하묘지', '석관·기둥 1:1 적합'),
        ('audit_silver.jpg', '③ 백은의 성채', '성문·건물 1:1 적합'),
        ('audit_cherry.jpg', '3.5 벚꽃길(벚꽃 초원 11×11)', 'v5.6.40 선예도 보정 + 거대 꽃잎 타원 제거'),
        ('audit_fairy.jpg', '④ 요정의 안개숲', '고목·석주 — 의도된 거대 유적 스케일'),
        ('audit_spider_b1.jpg', '[거미굴] 거미굴 B1 — v5.6.40 AFTER (SPAN 36→13.5)', '고치 1.1× 영웅 · 계단 벽돌 0.65× 영웅 → 1:1 체감'),
        ('audit_spider_b2.jpg', '[거미굴] 거미굴 B2 — v5.6.40 AFTER (SPAN 36→13.5)', '계단·수정·석환 1:1 체감'),
        ('audit_lumen_f1.jpg', '[루멘] 루멘 던전 1층', 'v5.6.32 기준 아트'),
        ('audit_lumen_f2.jpg', '[루멘] 루멘 던전 2층 — HQ 타일 + 2909 마스크', 'v5.6.40 교체'),
        ('audit_gear_f1.jpg', '[장비] 장비·강화석 던전 1층 — HQ 타일 + 2909 마스크', 'v5.6.40 교체'),
        ('audit_gear_f4.jpg', '[장비] 장비·강화석 던전 4층 (독요석 보루) — HQ + 2909', '기둥·석상·금괴 더미 — 영웅 대비 1:1~1.4× 적합'),
        ('audit_winter.jpg', '[설원] 백야의 설원 15×15 (신규 필드)', 'Lv.46~58 · 225타일 · 2911 360° 개방'),
        ('b_before_spider_b1.jpg', 'BEFORE — 거미굴 B1 (v5.6.39 · SPAN 36)', '고치 2.6× 영웅 · 돌벽 1.15× 영웅 (과대)'),
        ('b_before_spider_b2.jpg', 'BEFORE — 거미굴 B2 (v5.6.39 · SPAN 36)', '계단·수정 2.5~3× 영웅 (과대)'),
        ('a1_spider_b1.jpg', 'AFTER — 거미굴 B1 (v5.6.40 · SPAN 13.5)', '2.0× 축소 보정 · 이동속도/사거리 wu 비율 유지'),
    ]
    notes = [
        '▶ 측정: 전 맵을 같은 검성(수호자 검성) 1명 · 실인게임 1280×720 · 맵 기본 스폰에서 캡처. 원본 PNG/WebP 픽셀 무수정.',
        '▶ 거미굴 B1·B2 (#83004 Option 1): SPAN 36→13.5 (아트 2.0× 축소 · 카메라·character 비율 보정). 배경 1 screen px 당 아트 px 1.175→0.409. 이동속도 1.28wu/s · 사거리(무기·스킬 wu) · aggro 5wu 는 그대로 → 캐릭터 대비 비율 일관.',
        '▶ 1:1 판정 기준: 계단 1칸·벽돌 = 영웅 무릎~허리(0.4~0.6×), 고치·석상 = 1.1~1.4× 영웅, 문·성문 = 1.5~2.5× 영웅. 거미굴 BEFORE 는 고치 2.6× · 벽돌 1.15× 로 기준 초과 → AFTER 에서 기준 내 진입.',
        '▶ 벚꽃 초원(2919): 배경 뭉개짐 = B안 네이티브 마스터 2688×1512 를 9856×5544 로 3.67× 업스케일한 타일 한계(0 크레딧 재제작 불가) → 121타일 로컬 언샤프·대비·채도 보정 적용 · 8.4MB. 근본 해결은 고해상도 재생성(images 크레딧 필요) → v5.6.41+ 후보.',
        '▶ 루멘 HQ(2~5층) · 장비 HQ(1~5층) 는 2909 황금 공식 마스크로 X-ray/보행 재검증(통과). 아트 자체 스케일은 거미굴과 달리 영웅 대비 1:1~1.4× 로 판정되어 이번 빌드에서 SPAN 무수정.',
    ]
    board('scale_audit_board.png', '《JIU ONLINE》 3D · v5.6.40 — 전 맵 「검성 1명」 1:1 체감 스케일 감사 보드',
          '전 맵 동일 조건(1280×720 · 검성 1명 · 기본 스폰 · HUD 외 무보정) · #82966 · #82972 · #82998 · #83004', cells, cols=4, ih=200, notes=notes,
          foot='v5.6.40 · 0 크레딧(images 0 · Tripo 0) · 검증: shots_v5_6_40/_work/')

def main_board():
    cells = [
        ('w_snow_walk.jpg', '[설원] 백야의 설원 — 눈밭 발자국 데칼(alive_mask.R 한정) · 2겹 대각선 눈빨 · 입김 · 화로 6기 · 얼음 반짝임', 'env_alive_module_v1.js 설원 레이어 (0 크레딧 · 절차 생성)'),
        ('audit_winter.jpg', '[설원] 백야의 설원 15×15 (225타일) 신규 필드 — 전환 길 입구(남) · 5구역 Lv.46~58 · to_fairy_forest 포탈', '2911 360° 림·바위 개방 (walk 95.68% · e9f965af261bf0f2)'),
        ('audit_lumen_f2.jpg', '[루멘] 루멘 던전 2~5층 HQ (144타일) 교체 + 2909 황금 공식 마스크', 'MASK_SRC ver 5640'),
        ('audit_gear_f4.jpg', '[장비] 장비·강화석 던전 1~5층 HQ (180타일) 교체 + 2909 마스크 · 좌표 재실측', '독요석 보루 · spawn/portal/arrive 2909 uv'),
        ('a1_spider_b1.jpg', '[거미굴] 거미굴 B1 — 1:1 체감 스케일 보정 AFTER (SPAN 36→13.5)', 'BEFORE ↔ AFTER 비교컷은 scale_audit_board.png 하단'),
        ('a1_spider_b2.jpg', '[거미굴] 거미굴 B2 — 1:1 체감 스케일 보정 AFTER', '원본 PNG/WebP 픽셀 무수정 · 이동속도/사거리 비율 일관'),
        ('audit_cherry.jpg', '[벚꽃] 벚꽃 초원(2919) 수리 — 거대 꽃잎 타원 제거(env 11×11 재빌드) · 타일 선예도 보정 · 정예 예고 = 잉크 링', 'env world 1792→27104 · k 5.87→0.388 (꽃잎 60~106px → 4~7px)'),
        ('c_after_12.jpg', '[벚꽃] 벚꽃 초원 AUTO 전투 30초 스캔 — 평평한 타원 블롭 0/20프레임 · 콘솔 0 · 404 0', 'verify_cherry.py 10/10 PASS'),
        ('wheel_rumor_lv1.jpg', '[소문휠] 소문 휠 — 내 레벨 ±5 필터(5개) · SVG 카테고리 아이콘 · 등급 글로우 · 겉틀 제거', '한 바퀴 5개 추천 소문 (Lv.1 맞춤) · [전체 30] 토글'),
        ('wheel_potion.jpg', '[물약휠] 물약 휠 — 아이콘 + ×N 뱃지 + AUTO ON 링 · [복용]+[AUTO ON/OFF] · 전체 토글 · 임계값 1줄', '겉틀 제거 · 등급 글로우 (매직 녹·희귀 파랑·영웅 빨강·일반 회백)'),
        ('wheel_gear.jpg', '[장비휠] 장비 휠 — 슬롯 원형 박스·겉 원형 링 제거 → 아이콘 글로우만', '10슬롯 border none / bg transparent 확인'),
        ('autoai_shot.jpg', '[AUTO AI] AUTO AI 15종 모듈 실게임 배선 — attachMap · setMode(focus/free) · step(ctx,dt) · OFF 휴면 · 7′ 히트맵(localStorage)', 'autoai_probe.py 9/9 PASS'),
    ]
    notes = [
        '▶ 버전: 3D · v5.6.40 · ASSET_VER/캐시버스팅 ?v=5640 일괄 · MASK_SRC.<floor>.ver = 5640 (lumen_f2~5 · gear_f1~5 · spider_b1~2 · winter_field).',
        '▶ 0 크레딧: images 0 · Tripo 0. tripo_20270101_winter_* 폴더 무수정. assets/npc_2d 기존 미나·도현·철수 무수정 + npc_lulu_dialog_2d_cutout.webp 추가(스포일러 0% 기본 잠금).',
        '▶ v5.6.40 검증: verify_winter(22/22) · verify_cherry(10/10) · autoai_probe(9/9) · wheels_probe · 콘솔 오류 0 · 404 0.',
    ]
    board('v5_6_40_board.png', '《JIU ONLINE》 3D · v5.6.40 — 백야의 설원 · 2909 · AUTO AI 15종 · 1:1 보정 통합 보드',
          '기준 origin/gh-pages 88bdb5b(v5.6.39) → v5.6.40 · 8개 통합 항목 + 2919 벚꽃 초원 긴급 수리 · 휠 개편', cells, cols=2, ih=330, notes=notes,
          foot='v5.6.40 · shots_v5_6_40/ · 0 크레딧 (images 0 · Tripo 0)')

if __name__ == '__main__':
    audit(); main_board()
