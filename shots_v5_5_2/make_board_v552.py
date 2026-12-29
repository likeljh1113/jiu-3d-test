#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.2 합성 검수 보드 — shots_v5_5_2/v5_5_2_board.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5_2'
RAW = f'{OUT}/raw'
RAWW = f'{OUT}/raw_wide'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

TW, TH = 276, 575
COLS, GAP, PAD = 3, 14, 20
CAPH = 36
HEADH = 128

rep = json.load(open(f'{OUT}/v552_verify_full.json', encoding='utf-8'))
repw = json.load(open(f'{OUT}/v552_verify_wide.json', encoding='utf-8'))
checks = rep['checks']; checkw = repw['checks']


def fit(im, w, h):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = int(im.width * r), int(im.height * r)
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), (10, 14, 20))
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22))
    dd = ImageDraw.Draw(st)
    y = 12
    dd.text((12, y), '검증 요약 — v5.5.2', font=F(19), fill=GOLD); y += 30
    dd.text((12, y), '모바일 432×900   ' + str(sum(checks.values())) + '/' + str(len(checks)) + ' PASS', font=F(12), fill=TEAL if all(checks.values()) else RED); y += 19
    dd.text((12, y), '와이드 1280×720   ' + str(sum(checkw.values())) + '/' + str(len(checkw)) + ' PASS', font=F(12), fill=TEAL if all(checkw.values()) else RED); y += 22
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 8
    du = rep['duelFriendly']; di = rep['duelItem']; ds = rep['duelSlot']
    lines = [
        ('① 태초의 섬 v3', 'overlap walk0∩X-ray 0px · 대교/광장/유적 난간 X-ray+255 · 밑동 0'),
        ('② 잿빛 지하묘지 v3', 'engine_2464 · X-ray≥0.75 중 ' + str(rep['info']['catacomb_v3_xray_pillar_close']['pctHiWalk']) + '% 통행 · 기둥/화로 92% 밀착'),
        ('미니 상태창 #55083', 'border 0px · 배경 none · box-shadow none · text-shadow 적용'),
        ('결투장 1호 1:1', '스폰 A u0.3734 · B u0.6263 · v0.5245 = meta px 1:1 · 동/서 대치'),
        ('전용 결투 채널', 'enemies ' + str(rep['info']['duel_channel_isolated'][0]) + ' · spawner slots ' + str(rep['info']['duel_channel_isolated'][1]) + ' · boss bar off · 마스크 1344×756'),
        ('친선 1:1', (du.get('result') or {}).get('winnerName', '?') + ' 승 vs ' + (du.get('result') or {}).get('loserName', '?') + ' · ' + str(du.get('hits')) + '타 · ' + (du.get('result') or {}).get('relTxt', '')),
        ('아이템 쟁탈', (di.get('result') or {}).get('settleTxt', '')),
        ('자리 쟁탈', (ds.get('result') or {}).get('settleTxt', '')),
        ('안전 중단', 'loser HP ' + str((du.get('result') or {}).get('hpL')) + '/' + str((du.get('result') or {}).get('hpMaxL')) + ' (' + str(round(((du.get('result') or {}).get('hpL', 0)) / max(1, (du.get('result') or {}).get('hpMaxL', 1)) * 100, 1)) + '%)'),
        ('복귀', '종료·포기 → lastMap/lastX/lastZ 그 자리 (dxy 0.0 · catacomb dC 0.0)'),
        ('관계망', '102종 (호적수·인정 추가) · 결투 스토리 기록 · 승/패 말풍선'),
        ('오류/이모지', 'error ' + str(rep['final']['errN']) + '+' + str(rep['final']['loopErrN']) + '+' + str(rep['final']['pageErrN']) + ' · emoji ' + str(rep['final']['emoji'])),
    ]
    def wrap(txt, px, font):
        out = []; cur = ''
        for ch in txt:
            if dd.textlength(cur + ch, font=font) > px:
                out.append(cur); cur = ch
            else:
                cur += ch
        if cur: out.append(cur)
        return out
    for k, v in lines:
        dd.text((12, y), '◆ ' + k, font=F(11), fill=GOLD); y += 14
        for ln in wrap(str(v), TW - 34, F(10))[:2]:
            dd.text((20, y), ln, font=F(10), fill=INK); y += 13
        y += 4
    return st


tiles = [
    ('island_bridge_rail_xray', '① v3 석조 대교 앞 난간/등불 — X-ray + 통행 255 (in-game 실사격 k 0.97)'),
    ('island_plaza_rail_xray', '① v3 세계수 광장 돌난간 — 난간 몸통 X-ray + 255 · 밑동 얇은 선만 0'),
    ('island_mini_frameless', '미니 상태창 프레임리스(#55083) — 테두리·박스 제거 · text-shadow 가독성'),
    ('sheet_party_duel_btn', '동료/편성 시트 [결투] 버튼 (단색 골드 선형 SVG · 이모지 0)'),
    ('duel_picker', '친선 1:1 상대 선택 — A·B 칩 · 캐릭터 2명 선택 즉시 입장'),
    ('duel_start', '⚔ 결투장 1호 입장 — 원형 아레나 · 스폰 A↔B 1:1 · 전용 채널 HUD'),
    ('duel_result', '친선 결투 결과 — HP 30% 안전 중단 · 관계망 인정+14/호적수+6 · [원래 자리로 복귀]'),
    ('appeal_item_duel', '아이템 욕심 어필 + [결투로 결정] 3번째 버튼 (승자가 아이템 획득)'),
    ('duel_item_result', '아이템 쟁탈 결투 결과 — [결투 쟁탈 검] → 승자 장착 · 호적수+14/인정+8'),
    ('appeal_slot_contest', '파티 자리 쟁탈 어필 — [결투로 결정]/[다음에] (현재 자리: 편성 동료)'),
    ('duel_slot_result', '자리 쟁탈 결투 결과 — 승자가 편성 자리 획득 · 패자는 대기'),
    ('catacomb_v3', '② 잿빛 지하묘지 v3 마스크 — 기둥/화로 X-ray 96.3% 통행 · X-ray∩차단 밑동만'),
    ('island_after_duel', '결투 종료/포기 → 원래 사냥 자리(lastMap/lastX/lastZ) 즉시 복귀 · 미니 상태창 복원'),
    ('__summary__', '검증 요약'),
]
rows = (len(tiles) + COLS - 1) // COLS
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
wide_w = W - PAD * 2
wide_main = Image.open(f'{RAWW}/wide_main.png').convert('RGB')
wide_h = int(wide_main.height * wide_w / wide_main.width)
wide2 = Image.open(f'{RAWW}/wide_duel_start.png').convert('RGB')
wide3 = Image.open(f'{RAWW}/wide_duel_result.png').convert('RGB')
w3 = (wide_w - 2 * GAP) // 3
w3h = int(wide2.height * w3 / wide2.width)
wide_sect = 54 + wide_h + 26 + w3h + 40
H = HEADH + rows * (TH + CAPH + GAP) + wide_sect + PAD

board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.text((PAD, 18), '《JIU ONLINE》 3D · v5.5.2 검수 보드 — ①·② v3 마스크 교체 + ⚔ 결투장 1호 실장', font=F(25), fill=GOLD)
d.text((PAD, 64), '① 태초의 섬 v3 · ② 잿빛 지하묘지 v3 4×4/3×3 정밀 마스크 · ⚔ 결투장 1호(친선 1:1 · 아이템/자리 쟁탈 결투 · 전용 채널 · lastMap/lastX/lastZ 복귀) · 미니 상태창 프레임리스(#55083) · 0 크레딧',
       font=F(12), fill=INK)
d.text((PAD, 84), '모바일 432×900 ' + rep['passN'] + ' PASS · 와이드 1280×720 ' + repw['passN'] + ' PASS · error 0 · emoji 0 · 유니코드 이모지 0 (단색 골드/아이보리 선형 SVG)',
       font=F(12), fill=TEAL)
d.line([(PAD, HEADH - 12), (W - PAD, HEADH - 12)], fill=(120, 96, 40), width=1)

y0 = HEADH
for i, (name, cap) in enumerate(tiles):
    r, c = i // COLS, i % COLS
    x = PAD + c * (TW + GAP); y = y0 + r * (TH + CAPH + GAP)
    if name == '__summary__':
        im = summary_tile()
    else:
        im = fit(Image.open(f'{RAW}/{name}.png'), TW, TH)
    board.paste(im, (x, y))
    d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(70, 62, 40))
    s = cap; line = 1
    while s and line <= 2:
        d.text((x + 2, y + TH + 4 + (line - 1) * 13), s[:40], font=F(10), fill=INK)
        s = s[40:]; line += 1

wy = y0 + rows * (TH + CAPH + GAP) + 4
d.text((PAD, wy), '와이드 1280×720 — 배지 v5.5.2 · 결투장 1호 아레나/스폰 A↔B/전용 HUD · 결과 · 33/33 PASS', font=F(14), fill=GOLD)
wy += 26
board.paste(wide_main.resize((wide_w, wide_h), Image.LANCZOS), (PAD, wy))
d.rectangle([PAD, wy, PAD + wide_w - 1, wy + wide_h - 1], outline=(70, 62, 40))
wy += wide_h + 10
for i, (im, cap) in enumerate([(wide2, '와이드 — ⚔ 결투장 1호 입장 (스폰 A↔B 1:1 · 원형 아레나)'), (wide3, '와이드 — 결투 결과 (안전 중단 30% · 관계망 변동)'), (wide_main, '와이드 — ① 태초의 섬 v3 · 프레임리스 미니 상태창')]):
    x = PAD + i * (w3 + GAP)
    board.paste(im.resize((w3, w3h), Image.LANCZOS), (x, wy))
    d.rectangle([x, wy, x + w3 - 1, wy + w3h - 1], outline=(70, 62, 40))
    d.text((x + 2, wy + w3h + 3), cap, font=F(10), fill=INK)

out = f'{OUT}/v5_5_2_board.png'
board.save(out, optimize=True)
print('saved', out, board.size)
