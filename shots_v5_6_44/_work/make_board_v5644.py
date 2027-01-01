#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 검수 보드 — shots_v5_6_44/v5_6_44_board.png (+ _view.jpg)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # shots_v5_6_44
W = os.path.join(OUT, '_work')
BR = os.path.join(W, 'bridge')

try:
    V = json.load(open(os.path.join(W, 'verify_local_v5644.json')))
    CH = V['checks']; npass = sum(1 for v in CH.values() if v['pass']); ntot = len(CH)
except Exception:
    npass, ntot = 0, 0

try:
    LV = json.load(open(os.path.join(W, 'live_check_v5644.json')))
    lpass = sum(1 for v in LV['checks'].values() if v['pass']); ltot = len(LV['checks'])
except Exception:
    lpass, ltot = 0, 0

def font(sz, bold=True):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf', '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

F_T = font(30); F_H = font(21); F_M = font(17); F_S = font(13)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215); RED = (255, 110, 96)

def fit(im, w, h):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    bg = Image.new('RGB', (w, h), (18, 22, 28)); bg.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); return bg

PW, PH = 930, 524
PAD = 24
row_h = PH + 58
CANVAS_W = PAD * 3 + PW * 2
HEAD = 150
CANVAS_H = HEAD + row_h * 3 + 60
img = Image.new('RGB', (CANVAS_W, CANVAS_H), BG)
d = ImageDraw.Draw(img)
d.text((PAD, 26), '《JIU ONLINE》 3D · v5.6.44 — 평타·AI·여정바·리콜·이속·상점 + 2975 마스크 + 2979 동굴 + 스킬 토글 + 2985 잔상 제거', font=F_T, fill=GOLD)
d.text((PAD, 78), f'로컬 {npass}/{ntot} PASS · 라이브 {lpass}/{ltot} PASS · 콘솔 0 · __errors 0 · 404 0 · 0 크레딧(images 0 · Tripo 0) · 스케일 0px · ASSET_VER 5644', font=F_H, fill=TEAL)
d.text((PAD, 112), '기준 v5.6.43(75c9187) → v5.6.44 · 본 보드는 로컬 Playwright 실측 스크린샷 + bridge_v1 BEFORE/AFTER 마스크 오버레이', font=F_S, fill=MUT)

def card(x, y, im, title, sub='', col=IV):
    d.rectangle([x - 1, y - 1, x + PW, y + PH + 46], outline=(70, 78, 88))
    img.paste(fit(im, PW, PH), (x, y))
    d.text((x + 6, y + PH + 6), title, font=F_M, fill=col)
    if sub: d.text((x + 6, y + PH + 28), sub, font=F_S, fill=MUT)

y = HEAD
# Row 1 — bridge BEFORE / AFTER
card(PAD, y, Image.open(os.path.join(BR, 'bridge_before_v5644_view.jpg')), '① 1.4 끝없는 대교 bridge_v1 — BEFORE (v5.6.43 · 설계 수학 아크)', '동쪽 아크가 실제 아트 상판보다 위/밖 → 난간·화로·바다 위 보행 (2975 지적)', RED)
card(PAD * 2 + PW, y, Image.open(os.path.join(BR, 'bridge_after_v5644_view.jpg')), '① bridge_v1 — AFTER (v5.6.44 · 121타일 스티치 실제 아트 돌바닥 픽셀)', 'opening r22 + 침식 r34 · 화로 34기·등대탑 밑동 컷 · 화로/바다 침범 0px · 4연결 1성분 · 양 끝 포탈 커넥터', TEAL)
y += row_h

# Row 2 — 2975 in-game east arc + 서쪽 arc + island east gothic bridge
card(PAD, y, Image.open(os.path.join(W, 'shot_bridge_east_arc.png')), '② 2975 실게임 — 동쪽 아크·C6 연결부 (검성+모르가나) A* 도보', '전원 walk=1 · 9지점 + 도보 8회 샘플 PASS · 서단 포탈 → ① 태초의 섬 복귀 PASS', TEAL)
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'shot_island_east_bridge.png')), '③ ① 태초의 섬 동쪽 고딕 석조 대교 패치 (tile_r9_c10 + mask 5644)', '도착 지점 walk=1 · shade=0 · maskVer island 5644', TEAL)
y += row_h

# Row 3 — 2985 잔상 제거(평타 플립북) + 스킬 토글 OFF + 2979 에메랄드 동굴
card(PAD, y, Image.open(os.path.join(W, 'shot_attack_flipbook.png')), '④ 2985 잔상 제거 — 검성 평타 = saint_slash 4×4 손그림 플립북', 'spawnSlashArc 0 · spawnArcPlusDark 0 · v5628RibbonMat 0 · 금색 반원/파편 잔상 0 (세로 흰 띠는 검성 흰 로브 모델)', TEAL)
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'shot_gateway_emerald_cave_outside.png')), '⑤ 2979 관문길 북서 초원 녹주석(에메랄드) 수정 동굴 입구', '실측: 스샷은 ① 태초의 섬이 아닌 관문길(highway) 북서 초원 · 동굴 어귀 uv(0.1255,0.1180)에 포탈 신설 → 걸어 들어가면 거미굴 B1', TEAL)
y += row_h

# Row 4 — small: toggle OFF, cave after spider_b1, journey bar crop
SM_H = 300
x = PAD
# toggle OFF crop (left panel)
im = Image.open(os.path.join(W, 'shot_skill_toggle_off.png'))
c = im.crop((0, 30, 240, 360))
d.rectangle([x - 1, y - 1, x + 420, y + SM_H + 52], outline=(70, 78, 88))
img.paste(fit(c, 420, SM_H), (x, y))
d.text((x + 6, y + SM_H + 6), '⑥ #85615 스킬 ON/OFF 토글 복구 — 미니 상태창 탭=ON/OFF', font=F_M, fill=TEAL)
d.text((x + 6, y + SM_H + 28), '검성 ss_* → main·KS 매핑 · OFF 배지/어둡게/테두리 · OFF 시 자동 시전 차단 PASS', font=F_S, fill=MUT)
x += 420 + PAD
im = Image.open(os.path.join(W, 'shot_gateway_emerald_cave_after.png'))
d.rectangle([x - 1, y - 1, x + 420, y + SM_H + 52], outline=(70, 78, 88))
img.paste(fit(im, 420, SM_H), (x, y))
d.text((x + 6, y + SM_H + 6), '⑦ 2979 동굴 진입 후 — 거미굴 B1(spider_b1) 전환 실측', font=F_M, fill=TEAL)
d.text((x + 6, y + SM_H + 28), 'v5632DungeonEnter(1,"spider") ok · Lv.26+ 입장(기존 던전 규칙) · 거미굴 B1 진입 성공', font=F_S, fill=MUT)
x += 420 + PAD
im = Image.open(os.path.join(W, 'shot_skill_toggle.png'))
c = im.crop((1040, 0, 1280, 240))
d.rectangle([x - 1, y - 1, x + 400, y + SM_H + 52], outline=(70, 78, 88))
img.paste(fit(c, 400, SM_H), (x, y))
d.text((x + 6, y + SM_H + 6), '⑧ 여정 바(미니맵 바로 위 1줄) + ⚙ + 도크 여정 반짝임', font=F_M, fill=TEAL)
d.text((x + 6, y + SM_H + 28), '목표명 · N/M 게이지 · 완료 「여정 완료 · 보상 받기」 펄스 · 1탭 자동 이동 · 루멘 보상', font=F_S, fill=MUT)

res = os.path.join(OUT, 'v5_6_44_board.png')
img.save(res)
img.resize((img.width // 2, img.height // 2), Image.LANCZOS).save(os.path.join(OUT, 'v5_6_44_board_view.jpg'), quality=90)
print('board saved', res, img.size)
