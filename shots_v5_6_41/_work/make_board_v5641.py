#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.41 보드 — v5_6_41_board.png"""
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_41'
RAW = ROOT + '/raw'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz, b=True): return ImageFont.truetype(FB, sz)
BG = (10, 13, 18); GOLD = (242, 206, 110); TXT = (232, 232, 224); DIM = (150, 164, 172); TEAL = (120, 220, 210); RED = (255, 108, 92)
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
def board(name, title, sub, cells, width=1560, cols=4, ih=250, notes=None, foot=None):
    pad = 16; cw = (width - pad * (cols + 1)) // cols
    rows = (len(cells) + cols - 1) // cols
    ch_item = ih + 56
    headH = 120
    _d = ImageDraw.Draw(Image.new('RGB', (width, 10)))
    noteLines = []
    for t in (notes or []): noteLines += wrap(_d, t, F(15), width - 2 * pad)
    noteH = (len(noteLines) * 24 + 26) if noteLines else 0
    totalH = headH + rows * ch_item + noteH + pad + 46
    im = Image.new('RGB', (width, totalH), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 6], fill=GOLD)
    d.text((pad, 14), title, font=F(32), fill=GOLD)
    d.text((pad, 62), sub, font=F(17), fill=TXT)
    y0 = 102
    y = y0 + 6
    for i, c in enumerate(cells):
        r = i // cols; k = i % cols
        x = pad + k * (cw + pad); yy = y + r * ch_item
        p, label, tag = c[0], c[1], (c[2] if len(c) > 2 else None)
        d.rectangle([x, yy, x + cw, yy + ih], outline=(46, 54, 64))
        fp = p if os.path.isabs(p) else RAW + '/' + p
        if os.path.exists(fp):
            f = fit(Image.open(fp), cw, ih)
            im.paste(f, (x + (cw - f.width) // 2, yy + (ih - f.height) // 2))
        else:
            d.text((x + 12, yy + 12), 'MISSING ' + os.path.basename(p), font=F(16), fill=RED)
        lb = label
        while d.textlength(lb, font=F(16)) > cw - 8 and len(lb) > 4: lb = lb[:-2]
        if lb != label: lb = lb[:-1] + '…'
        d.text((x + 4, yy + ih + 4), lb, font=F(16), fill=TXT)
        if tag:
            tg = tag
            while d.textlength(tg, font=F(14)) > cw - 8 and len(tg) > 4: tg = tg[:-2]
            d.text((x + 4, yy + ih + 28), tg, font=F(14), fill=TEAL)
    if notes:
        yy = y + rows * ch_item + 8
        for ln in noteLines:
            d.text((pad, yy), ln, font=F(15), fill=DIM); yy += 24
    if foot: d.text((pad, totalH - 38), foot, font=F(14), fill=DIM)
    path = ROOT + '/' + name; im.save(path); print('saved', path, im.size)

cells = [
    ('w_dragon.png', '[설원] 백야의 빙룡 Lv.45 · scale 8.630× (날개폭 8.43m)', '원형 제단 광장 · hp 46,000 · 101본 리깅'),
    ('w_lulu.png', '[설원] 루루 v5 + 청빙 오브 VFX (0 크레딧)', 'lulu_v5_h35_opt · 0.925× · 오브 가산 글로우'),
    ('w1_start.png', '[설원] 백야의 설원 진입 — Lv.30~45 · 3D v5.6.41 배지', '전환 길 남단 · 서리이빨 늑대 (Lv.30)'),
    ('ui_1280x720_rumor.png', '[여정] 1280×720 — 여정 휠 (구 소문 · D안 가로)', '가운데 휠 · 우측 카드 · 하단 안내 바깥 · 겹침 0px'),
    ('ui_1280x720_potion.png', '[물약] 1280×720 — 장비 휠 D안 가로 레이아웃', '×N 뱃지 정방향(rot 0°) · 겹침 0px'),
    ('ui_1104x864_rumor.png', '[여정] 1104×864 (폴드8 비율)', '노드 56px · 카드 248px · 겹침 0px'),
    ('ui_1104x864_potion.png', '[물약] 1104×864 (폴드8 비율)', '노드 56/48px · 뱃지 정방향 · 겹침 0px'),
    ('ui_960x750_potion.png', '[물약] 960×750 — 최소 폭', '링 376px · 카드 240px · 겹침 0px'),
    ('f0_dock_1104.png', '[도크] 1104×864 — [물약][AUTO][여정][아지트] 1:1', '여정 = 금테·민트 나침반 54px · AUTO 74px'),
    ('f2_gear_detail.png', '[장비 휠] 6버튼 — [해제] + 이름 옆 [교체]', '해제·강화·세공·분해·도감·버리기 · 카리나 [교체]'),
    ('f3_gear_swap.png', '[교체] 파티원 교체 팝업', '보유 동료 목록 → changeParty(swap)'),
    ('f1_summon.png', '[카리나] 소환수 = 리치 + B안 영혼 정령', 'shadowBlob OFF · castShadow 0 · BoneRoot 부유 ±6°/±20°'),
]
notes = [
    '▶ v5.6.41 필수 9항목: ①설원 Lv.30~45(30~33/33~36/36~39/39~42/42~45) ②전용 3D 몹 6종+루루 v5+백야의 빙룡(8.630× → inner 5.264wu) ③블리자드 4×4 플립북(16f·2.60wu·f10 정점) ④카리나 소환수 리치+B안 정령 ⑤직업 통합(마법사 · 5대 직업) ⑥기사 신규 3종(횡베기·돌진 베기·철갑 분쇄) ⑦장비 휠 [해제]+[교체] ⑧세공 1티어 10%·2티어 30%·3티어 60% + 초기 미세공 0줄 ⑨오프라인 던전 until(Date.now) 실시간 차감 + 만료 시 lastFieldMapId 자동 복귀.',
    '▶ Playwright 실측(1280×720 · 1104×864 · 960×750): 콘솔 오류 0 · 404 0 · 여정/물약 휠 카드↔노드 겹침 0px · 힌트↔노드 0px · ×N 뱃지 회전 0°(정방향). 도크 4버튼 모두 표시(54·74·54·54px).',
    '▶ 0 크레딧 (images 0 · Tripo 0) — 기존 에셋 복사·등록 + 인라인 SVG/GLSL 런타임 틴트. 빌드: shots_v5_6_41/_work/patch*.py · 검증 API window.__JIU3D__.v5641.',
]
board('v5_6_41_board.png', '《JIU ONLINE》 3D · v5.6.41 — 설원 3D · 빙룡 · 블리자드 · 직업통합 · 세공 · 오프라인 던전 · 휠/도크', '0 크레딧 통합 빌드 · 로컬 실측 스크린샷 (1280×720 / 1104×864 / 960×750)', cells, cols=4, ih=250, notes=notes,
      foot='v5.6.41 · ASSET_VER 5641 · build+verify: shots_v5_6_41/_work/ · 0 크레딧 (images 0 · Tripo 0)')
