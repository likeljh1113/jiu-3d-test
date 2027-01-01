#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.38 보드 — shots_v5_6_38/v5_6_38_board.png"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_38'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
W = 2400; TW, TH = 760, 428; GAP = 16; COLS = 3
BG = (13, 15, 20); CARD = (20, 23, 30); LINE = (52, 58, 72); GOLD = (240, 206, 122); TEAL = (110, 235, 215); TXT = (226, 232, 240); SUB = (158, 170, 188); VIOLET = (186, 150, 255); RED = (232, 120, 110)
F = lambda s: ImageFont.truetype(FONT, s)

live = ''
for a in sys.argv[1:]:
    if a.startswith('--live='): live = a.split('=', 1)[1]

rep = json.load(open(f'{OUT}/verify_v5638_report.json'))
lb = json.load(open(f'{OUT}/_work/load_before.json'))
la = json.load(open(f'{OUT}/_work/load_after.json'))
atk = rep.get('atk_table', [])

def fit(im, tw, th, mode='cover'):
    im = im.convert('RGB'); w, h = im.size
    if mode == 'cover':
        r = max(tw / w, th / h); nw, nh = int(w * r + .5), int(h * r + .5)
        im2 = im.resize((nw, nh), Image.LANCZOS); x = (nw - tw) // 2; y = (nh - th) // 2
        return im2.crop((x, y, x + tw, y + th))
    r = min(tw / w, th / h); nw, nh = int(w * r + .5), int(h * r + .5)
    out = Image.new('RGB', (tw, th), CARD); out.paste(im.resize((nw, nh), Image.LANCZOS), ((tw - nw) // 2, (th - nh) // 2)); return out

def captioned(path, cap, crop=None, mode='cover', tag=None, tagcol=GOLD):
    im = Image.open(path)
    if crop: im = im.crop(crop)
    tile = fit(im, TW, TH, mode)
    d = ImageDraw.Draw(tile)
    d.rectangle([0, TH - 38, TW, TH], fill=(10, 12, 16))
    d.text((14, TH - 33), cap, font=F(18), fill=TXT)
    if tag:
        tw = d.textlength(tag, font=F(18))
        d.rectangle([TW - tw - 26, TH - 36, TW - 6, TH - 4], fill=tagcol)
        d.text((TW - tw - 16, TH - 33), tag, font=F(18), fill=(20, 16, 8))
    d.rectangle([0, 0, TW - 1, TH - 1], outline=LINE, width=2)
    return tile

def base_tile(title, accent=GOLD):
    im = Image.new('RGB', (TW, TH), CARD); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, TW - 1, TH - 1], outline=LINE, width=2)
    d.text((26, 16), title, font=F(22), fill=accent)
    d.line([26, 52, TW - 26, 52], fill=LINE, width=1)
    return im, d

def table_tile(title, cols, xs, data, notes, accent=GOLD):
    im, d = base_tile(title, accent)
    y = 68
    d.rectangle([18, y - 4, TW - 18, y + 28], fill=(32, 36, 48))
    for i, c in enumerate(cols): d.text((xs[i], y), c, font=F(15), fill=TEAL)
    y += 34
    for r in data:
        for i, v in enumerate(r): d.text((xs[i], y), str(v), font=F(15.5), fill=(TXT if i else GOLD))
        d.line([18, y + 27, TW - 18, y + 27], fill=(38, 42, 54), width=1)
        y += 31
    yy = y + 4
    for ln in notes:
        tx = ln; ff = F(13)
        while tx and d.textlength(tx, font=ff) > TW - 52: tx = tx[:-1]
        d.text((26, yy), tx, font=ff, fill=SUB); yy += 19
    return im

def text_tile(title, lines, accent=GOLD):
    im, d = base_tile(title, accent)
    y = 62
    for ln in lines:
        ff = F(13.5); tx = ln
        while tx and d.textlength(tx, font=ff) > TW - 52: tx = tx[:-1]
        d.text((26, y), tx, font=ff, fill=(TXT if not (ln.startswith('·') or ln.startswith('  ')) else SUB)); y += 18
    return im

def pct(a, b): return ('%+d%%' % round((a - b) / b * 100))

# ── header ──
hdr = Image.new('RGB', (W, 150), (16, 18, 26)); d = ImageDraw.Draw(hdr)
d.text((36, 22), '《JIU ONLINE》 3D · v5.6.38 — 대형 안정화·퀄리티 대통합 보드', font=F(42), fill=GOLD)
d.text((38, 84), '최소 마스크(섬·묘지) · 11×11 요정숲(fog 0)·벚꽃길 B안 · NPC 재배치+맨손+2D 대화 3인 · 검성 v4 «십검 일제 파열» · 3D 아지트 · 우회AI · 3대 휠 · 로딩 최적화', font=F(19), fill=TXT)
d.text((38, 118), f'0 크레딧 (Tripo 0 · images 0) · ASSET_VER 5638 · LOCALPASS {rep["passed"]}/{rep["total"]}' + ((' · ' + live) if live else ''), font=F(19), fill=TEAL)
d.line([0, 148, W, 148], fill=LINE, width=2)

def grid(tiles, cols=3):
    rows = (len(tiles) + cols - 1) // cols
    gw = cols * TW + (cols - 1) * GAP; gh = rows * TH + (rows - 1) * GAP
    g = Image.new('RGB', (gw, gh), BG)
    for i, t in enumerate(tiles):
        g.paste(t, ((i % cols) * (TW + GAP), (i // cols) * (TH + GAP)))
    return g

r1 = grid([
    captioned(f'{RAW}/v5638_island_xray.png', '① 태초의 섬 최소 마스크 + X-ray 40.47% — 수관 아래 캐릭터 실루엣', tag='X-RAY', tagcol=VIOLET),
    captioned(f'{RAW}/v5638_npc_mina_dialog.png', '물약 상인 미나 — 2D 대화 일러스트(v2) 좌측 풀하이트 앵커', tag='NPC 2D', tagcol=GOLD),
    captioned(f'{RAW}/v5638_island_town.png', '태초 마을 NPC 4인 재배치 + 전원 맨손(무기 0)', tag='NPC', tagcol=TEAL),
])
r2 = grid([
    captioned(f'{RAW}/v5638_catacomb_xray.png', '② 잿빛 지하묘지 최소 마스크 + X-ray 게이트 1줄 수리 (켜짐)', tag='X-RAY', tagcol=VIOLET),
    captioned(f'{RAW}/v5638_fairy_11x11.png', '④ 요정의 안개숲 11×11 클린판 121타일 · fog 0.0 (회백색 얼룩 0)', tag='11×11', tagcol=TEAL),
    captioned(f'{RAW}/v5638_cherry_b_11x11.png', '3.5 벚꽃길 B안 11×11 한 붓 연결판 121타일 · y=475 음영 0', tag='11×11', tagcol=TEAL),
])
r3 = grid([
    captioned(f'{RAW}/v5638_sword_v4_rupture.png', '검성 v4 «십검 일제 파열» — 10검 순차 각인 → 1.045s 동시 파열 (플립북 0)', tag='v4', tagcol=GOLD),
    captioned(f'{RAW}/v5638_rumor_wheel.png', '🧭 소문 회전 휠 — 30줄 · 권장 Lv.XX~YY · 보스 소문 직접 확인 · 배경 아웃포커싱', tag='WHEEL', tagcol=GOLD),
    captioned(f'{RAW}/v5638_potion_wheel.png', '물약 회전 휠 — 짧게 탭 즉시 복용 / 길게 눌러 휠 · 자동 먹기 % 설정', tag='WHEEL', tagcol=GOLD),
])

load_tbl = table_tile('로딩 속도 실측 — BEFORE vs AFTER (로컬 콜드캐시 3회 평균)', ['지표', 'BEFORE (v5.6.37)', 'AFTER (v5.6.38)', '변화'], [24, 300, 470, 640], [
    ['DOMContentLoaded', f'{lb["dcl_ms"]} ms', f'{la["dcl_ms"]} ms', f'{pct(la["dcl_ms"], lb["dcl_ms"])}'],
    ['첫 프레임 플레이 가능', f'{lb["firstFrame_ms"]} ms', f'{la["firstFrame_ms"]} ms', f'{pct(la["firstFrame_ms"], lb["firstFrame_ms"])}'],
    ['초기 리소스 요청 수', f'{lb["resCount"]}건', f'{la["resCount"]}건', f'{pct(la["resCount"], lb["resCount"])}'],
    ['초기 전송량', f'{lb["transferKB"]:,} KB', f'{la["transferKB"]:,} KB', f'{pct(la["transferKB"], lb["transferKB"])}'],
], [
    '· 부팅 선로드 = 현재 맵 몹 4종 + 편성 리더 GLB (구: 7종 + 플립북/VFX 전부)',
    '· 무기 GLB·스킬 플립북·검성 v4 텍스처 = 첫 프레임 뒤 지연 로드 · 배경모델 +2.6s',
    f'· firstFrame {lb["firstFrame_ms"]}→{la["firstFrame_ms"]}ms (-{(lb["firstFrame_ms"]-la["firstFrame_ms"])/1000:.2f}초) · 초기 전송 -65%',
], accent=GOLD)

atk_rows = [[f'{a["name"]} Lv.{a["lv"]}', str(a["atk"]), f'({a["want"]})'] for a in atk]
while len(atk_rows) < 8: atk_rows.append(['—', '—', '—'])
atk_tbl = table_tile('Lv.30+ 일반 몹 ATK 재밸런싱 (드워프 24 위계)', ['몹', 'ATK', '적용'], [24, 420, 520], atk_rows, [
    '· 거미 13/15/17→20/22/25 · 요정 15→32 · 정령 16→35 · 골렘 20→39 · 오거 18→27 · 임프 27→29',
    '· 드워프 24(유지) 위계 · 리자드맨 34 · 트롤 46 · 숲 수호자 보스 94 유지 · 실측 V37 PASS',
], accent=TEAL)

r4 = grid([
    captioned(f'{RAW}/v5638_agit_3d.png', '🏛 3D 아지트 — 45° 직교 룸 · OBB 충돌 · 레이캐스트 X-ray · 동료 수다 30줄 (2D 폴백)', tag='3D ROOM', tagcol=TEAL),
    load_tbl, atk_tbl,
])
r5 = grid([
    captioned(f'{RAW}/v5638_npc_dohyeon_dialog.png', '스킬북 상인 도현 — 2D 대화 일러스트 v2 (허리 손 + 스킬북)', tag='NPC 2D', tagcol=GOLD),
    captioned(f'{RAW}/v5638_npc_cheolsu_dialog.png', '무기 상인 철수 — 2D 대화 일러스트 (무기 상점)', tag='NPC 2D', tagcol=GOLD),
    text_tile('검증 노트 · v5.6.38', [
        '· LOCALPASS 40/40 · 콘솔 오류 0 · HTTP 404 0',
        '· 마스크 ver 5638: island·catacomb·cherry_path·fairy_forest',
        '  · island walkFrac 0.7415 · catacomb 0.8657',
        '· NPC 재배치: 미나 768,618 · 도현 591,616 · 이린 815,650',
        '  · 철수 534,733 · 4인 전부 walk=255 shade=0 · 전원 맨손',
        '· X-ray: 섬 수관 occl 0.104 → 묘지 0.938 (게이트 수리)',
        '· 묘지 ②-3 6시 계단실 스폰 walk=255 shade=0 (V19 PASS)',
        '· 벚꽃길→요정숲 포탈 전환 fadeMs 300 · 도착 좌표 보행 OK',
        '· 검성 v4: boomAt 1.045 · 마크 FX 28 · hitstop 0.08 · flipbook 0',
        '· 2892 슬롯 정리: 1×4 = 액티브 4칸 / 패시브 줄 = 불멸의 서약',
        '· 2899 그립: RightHand→손바닥 중심 실측 Δ + 손가락 컬링 14본',
        '· 2896② 황금 검기 파동: 실제 타격 대상 중심 좌표 정렬',
        '· 3대 휠: xrBanner 자동 팝업 0(전면 폐지) · 도크 [물약][AUTO][소문][아지트]',
        '· 소문 30줄 + 동료 수다 30줄 (assets/story_v5638)',
        '· Stuck-Recovery: 0.4s 16방향 → 1.8s 같은 구역 안전칸 → 3.0s 스킵',
        '  · 탈출 후보 전부 rayClear 통과분만 (벽 관통 0%)',
        '· 3D 아지트: hideout3d iframe embed (PILOT_READY 0.8~1.6s) · 0 크레딧',
    ], accent=GOLD),
])

def stack(parts, pads=(0, 24, 24, 24)):
    h = sum(p.height for p in parts) + sum(pads[:len(parts) - 1]) + 48
    out = Image.new('RGB', (W, h), BG); y = 18
    for i, p in enumerate(parts):
        out.paste(p, ((W - p.width) // 2, y)); y += p.height + (pads[i] if i < len(pads) else 24)
    return out

board = stack([hdr, r1, r2, r3, r4, r5], pads=(0, 22, 22, 22, 22, 24))
board.save(f'{OUT}/v5_6_38_board.png', optimize=True)
print('board', board.size, os.path.getsize(f'{OUT}/v5_6_38_board.png'))
