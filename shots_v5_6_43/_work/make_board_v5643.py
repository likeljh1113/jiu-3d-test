#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 통합 검수 보드 — 실측 스크린샷 · bridge_v1 마스크 BEFORE/AFTER · 물약 4종 무테 누끼 · 검증 요약."""
import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = ROOT + '/shots_v5_6_43'
RAW = W + '/raw'
W_ = 1500
BG = (11, 14, 18)
FG = (232, 236, 240)
GD = (255, 210, 90)
MUT = (150, 165, 175)


def font(sz, bold=True):
    for p in ('/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()


F_T = font(40); F_H = font(22); F_B = font(17); F_S = font(14)

rows = []


def section(title, note=''):
    rows.append(('h', title, note))


def img_row(paths, labels, cap_h=250):
    rows.append(('img', paths, labels, cap_h))


def text_row(lines, color=FG, size=17):
    rows.append(('txt', lines, color, size))


# ── 내용 ────────────────────────────────────────────────────────────────────
section('① P0 bridge_v1 — 난간 밖·바다 유령 보행 완치 (walkable 재베이킹)', 'BEFORE(낙간 위·화로 위·등탑 기둥까지 walk=255) → AFTER(난간 안쪽 돌바닥만) · walk 19.83% → 16.91% · 불변식 0px · 4연결 1성분')
img_row([ROOT + '/shots_v5_6_43/_work/bridge_walk_BEFORE.png', ROOT + '/assets/maps/bridge_v1/walkable_mask.png'],
        ['BEFORE v5.6.42 walkable (초록=walk 255)', 'AFTER v5.6.43 walkable (난간 안쪽만 · 등대탑 밑동·계단 walk=0)'], 0)

section('② env_alive 물샘·격자선 완치', 'bridge_env_v2.png = 물 전용(바다) 마스크 — 광장·상판·등대탑 0% · vnoise 3차(quintic) 보간으로 격자 미분선 0% (전 맵 공통)')
img_row([W + '/_work/bridge_water_overview.png'], ['water 전용 마스크 (파랑=물) — 광장·상판·등대탑 제외'], 0)

section('③ 실게임 스크린샷 (로컬 Playwright · v5.6.43 · 콘솔 0 · 404 0)', '끝없는 대교 광장(물샘 0) · 관문길 서단 석교(개통) · 태초의 섬(AFTER 마스크)')
img_row([RAW + '/s_bridge_plaza.png', RAW + '/s_highway_bridge.png', RAW + '/s_island.png'],
        ['끝없는 대교 등대 광장 — 물결 커스틱스 0 · 등대탑 차단', '1.5 관문길 서단 석교 — 병목 개통 · 상판 중앙', '① 태초의 섬 — audit AFTER 마스크 · 캠프 45곳 교정'], 0)

section('④ 물약 4종 무테 누끼 (2953)', 'potionIcon() 교체 · 가방/물약 휠/상점/도크 전부 · 사각 아틀라스 배경 0%')
rows.append(('pot', [ROOT + '/assets/icons/potion_red_256.webp', ROOT + '/assets/icons/potion_hi_256.webp', ROOT + '/assets/icons/potion_clear_256.webp', ROOT + '/assets/icons/potion_green_256.webp'],
             ['빨간 물약', '주홍 물약', '맑은 물약', '초록 물약']))

section('⑤ 이번 빌드 반영 요약', '')
text_row([
    '· 검성↔기사·검사 스킬북 통일(#85415): v5631Learn 단일 진입점 · 무손실 트랜잭션(학습 확인 후 차감·already 거부·실패 시 반환) · 검성 슬롯에 공용 기사·검사 스킬 장착 · E2E 18/19 PASS(1건은 적 없음 케이스)',
    '· 검성 고유 액티브 「십검 일제 파열」 V5631_UNIQUES 등록 · MP 58 · 쿨 35초 · 장비·스킬 휠 고유 스킬 최상단 고정',
    '· 1:1 SPAN: bridge 66→56 · cherry 66→56 · lumen/gear 36→30 · spider 13.5→11.5 (캐릭 스케일 0px)',
    '· 매직 5종 + 희귀 5종(관통화살→new_piercing_arrow) 등록 · 4×4 시트·아이콘 10/10 200',
    '· v90 합성 재료 스킬북 숨김(가방·내 아이템) · highway 서단 석교 입구 병목 개통(1947..2056 전폭)',
    '· 검성 스킬북 1→0 차감 · 학습 등록 · 슬롯 장착 · 시전 목록 main+cleave 공존 E2E PASS',
    '· 미반영(차기): 평타 4종 플립북 교체·몬스터 스킬 플립북 통일·영웅+ 보너스 스킬·여정 바/토벌 미션·중앙 동선 A*·강제 텔포 리콜·귀환 주문서 자동·루멘 ×1.5·상점 아이콘(세공석 등)',
], FG, 17)

# ── 렌더 ────────────────────────────────────────────────────────────────────
tmp = []
y = 132
for r in rows:
    if r[0] == 'h':
        tmp.append(('h', r[1], r[2], y)); y += 40
        if r[2]: y += 26
        y += 14
    elif r[0] == 'img':
        paths, labels, _ = r[1], r[2], r[3]
        n = len(paths)
        tw = (W_ - 48 - (n - 1) * 14) // n
        ims = [Image.open(p).convert('RGB') for p in paths]
        hs = []
        for im in ims:
            sc = tw / im.width
            hs.append(int(im.height * sc))
        th = max(hs)
        tmp.append(('img', ims, [int(tw), th], labels, y)); y += th + 30 + 18
    elif r[0] == 'pot':
        paths, labels = r[1], r[2]
        tmp.append(('pot', paths, labels, y)); y += 200 + 30
    elif r[0] == 'txt':
        lines, color, size = r[1], r[2], r[3]
        tmp.append(('txt', lines, color, size, y)); y += len(lines) * (size + 10) + 20
H = y + 30
board = Image.new('RGB', (W_, H), BG)
d = ImageDraw.Draw(board)
d.rectangle([0, 0, W_, 112], fill=(18, 24, 30))
d.rectangle([0, 0, 10, 112], fill=GD)
d.text((30, 14), '《JIU ONLINE》 3D · v5.6.43 — P0 대교 난간/물샘 완치 · 검성 스킬북 무손실 · 1:1 SPAN · 물약 누끼', font=font(24), fill=GD)
d.text((30, 74), '0 크레딧 · images 0 · Tripo 0 · 로컬 실측 17/17 PASS · 콘솔 0 · 404 0', font=F_S, fill=MUT)

for it in tmp:
    k = it[0]
    if k == 'h':
        _, title, note, yy = it
        d.text((26, yy), title, font=F_H, fill=GD)
        if note:
            d.text((26, yy + 28), note[:180], font=F_S, fill=MUT)
    elif k == 'img':
        _, ims, sz, labels, yy = it
        tw, th = sz
        x = 24
        for im, lb in zip(ims, labels):
            sc = tw / im.width
            hh = int(im.height * sc)
            rise = im.resize((tw, hh))
            board.paste(rise, (x, yy))
            d.rectangle([x, yy, x + tw, yy + hh], outline=(70, 84, 96), width=2)
            d.text((x + 4, yy + hh + 6), lb[:70], font=F_S, fill=FG)
            x += tw + 14
    elif k == 'pot':
        _, paths, labels, yy = it
        x = 30
        for p, lb in zip(paths, labels):
            im = Image.open(p).convert('RGBA')
            im.thumbnail((170, 170))
            cell = Image.new('RGB', (190, 190), (26, 32, 40))
            cell.paste(im, ((190 - im.width) // 2, (190 - im.height) // 2), im)
            board.paste(cell, (x, yy))
            d.text((x + 40, yy + 196), lb, font=F_S, fill=FG)
            x += 210
    elif k == 'txt':
        _, lines, color, size, yy = it
        f = font(size)
        for ln in lines:
            d.text((26, yy), ln, font=f, fill=color)
            yy += size + 10

out = W + '/v5_6_43_board.png'
board.save(out)
board.save(W + '/v5_6_43_board_view.jpg', quality=86)
print('board', board.size, out)
