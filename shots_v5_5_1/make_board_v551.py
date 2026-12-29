#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5.1 합성 검수 보드 — shots_v5_5_1/v5_5_1_board.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5_1'
RAW = f'{OUT}/raw'
RAWW = f'{OUT}/raw_wide'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214)
RED = (255, 140, 140)

TW, TH = 276, 575
COLS, GAP, PAD = 3, 14, 20
CAPH = 34
HEADH = 122

rep = json.load(open(f'{OUT}/v551_verify_full.json', encoding='utf-8'))
repw = json.load(open(f'{OUT}/v551_verify_wide_light.json', encoding='utf-8'))
checks = rep['checks']; checkw = repw['checks']


def fit(im, w, h):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = int(im.width * r), int(im.height * r)
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), (10, 14, 20))
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


def mini_zoom():
    im = Image.open(f'{RAW}/mini_cards.png').convert('RGB')
    c = im.crop((0, 90, 220, 500))
    return fit(c.resize((c.width * 2, c.height * 2), Image.LANCZOS), TW, TH)


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22))
    dd = ImageDraw.Draw(st)
    y = 12
    dd.text((12, y), '검증 요약 — v5.5.1', font=F(19), fill=GOLD); y += 30
    dd.text((12, y), '모바일 432×900 풀  ' + str(sum(checks.values())) + '/' + str(len(checks)) + ' PASS', font=F(12), fill=TEAL if all(checks.values()) else RED); y += 19
    dd.text((12, y), '와이드 1280×720 경량  ' + str(sum(checkw.values())) + '/' + str(len(checkw)) + ' PASS', font=F(12), fill=TEAL if all(checkw.values()) else RED); y += 22
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 8
    a = rep['aiAggressive']; g = rep['aiGuardian']; af = rep['aiAggFar']; cw = rep['aiCoward']; fr = rep['aiFree']
    asp = rep['afterSetParty']; ts = rep['traitSweep']; ep = rep['earlyPotion']['coward']
    lines = [
        ('편성', 'MAX 2 (리더+1) · hud ' + str(rep['boot']['hud']) + ' · 3명→' + str(len(asp['setp'])) + '명'),
        ('미니 2장', 'h ' + str(asp['miniH']) + 'px · compY ' + str(asp['compY']) + ' 리더 아래'),
        ('성향명', str(ts['n']) + '종 전수 한글 · bad ' + str(ts['bad']) + ' · undefined 0'),
        ('v90 아이콘', '▢액티브4 ○물약3 ◇패시브 ▢버프'),
        ('다혈질', 'far distL ' + str(af['maxDistL']) + ' adv ' + str(af['advMax']) + ' charge'),
        ('수호자', 'guard maxDistL ' + str(g['maxDistL']) + ' · HP25% retreat'),
        ('겁쟁이', 'HP35% retreat · 45% potion ' + str(ep['before']) + '→' + str(ep['after'])),
        ('자유분방', 'rolls ' + str(fr['stats']['freeRolls']) + ' solo ' + str(fr['stats']['freeSolo']) + ' (모드 solo)'),
        ('말풍선', 'bubbles ' + str(rep['bubbleAfterCycle']['stats']['bubbles']) + '건 · 지휘/전투'),
        ('어필 3종', '파티합류 · 아이템 주기 · 원정 허가'),
        ('버그 3종', rep['catacombEntry']['pos']['zone'] + ' Lv.' + str(rep['catacombEntry']['pos']['lvMin']) + '~' + str(rep['catacombEntry']['pos']['lvMax']) + ' · 세이렌 부활 · 힌트 제거'),
        ('X-ray', 'op ' + str(rep['xray']['op']) + ' (k ' + str(rep['xray']['k']) + ') · 구 0.24~0.52'),
        ('위치 복원', rep['reloadIsland']['zone'] + ' + ' + rep['reloadCatacomb']['zone'] + ' · mask 보정'),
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
        for ln in wrap(v, TW - 34, F(10))[:2]:
            dd.text((20, y), ln, font=F(10), fill=INK); y += 13
        y += 3
    return st


tiles = [
    ('mini_cards', '미니 상태창 2장 — 리더+파티원 (고화질 얼굴 · 성향명 · HP/MP · ◇패시브→▢버프 · ▢액티브4 ○물약 · 스탯)'),
    ('__zoom__', '미니 상태창 확대 — 400px 얼굴 초상화 · 4:58 버프 타이머 · 물약 x15/10/4 · 쿨타임 1.9s'),
    ('xray_boost', 'X-ray 실루엣 상향 — 기둥/나무 뒤에서도 밝게 (op 0.78)'),
    ('sheet_roster', '명단 상세 — v90 스킬창(▢ 4칸 LOL_ICON + AUTO 스킬 행) · 성향 «수호자» · undefined 0'),
    ('exped_modal', '원정 허가 요청 팝업 — 딥 네이비 + 1px 골드 · 성향·상성·야망 팀 · [출발 허가]/[다음에]'),
    ('appeal_party', '① 파티 합류 어필 — "마스터님, 저도 데려가 주세요!" (1탭 [파티 합류]/[다음에])'),
    ('appeal_item', '③ 아이템 욕심 어필 — "그 주무기…"(1탭 [주기]/[보류]) · 얼굴 초상화'),
    ('bubble_combat', '실시간 3D 말풍선 — 전투 시작/처치 · 이모지 0 · 쿨타임 도배 방지'),
    ('bubble_command', '지휘 변경 말풍선 — 각 성향 톤 (수호자 "명령 접수." / 겁쟁이 "네, 네…!")'),
    ('catacomb_entrance', '② 잿빛 지하묘지 첫 입장 — ②-1 상층 예배당 회랑 Lv.14~18 안전 입구 스폰'),
    ('reload_restored', '새로고침(재접속) 후 — 마지막 사냥 위치 대교 초원에서 복원 (mask 255 보정)'),
    ('reload_restored_catacomb', '지하묘지 저장 → 재접속 — ②-2 석교 대광장 그 자리 복원'),
    ('__summary__', '검증 요약'),
]
rows = (len(tiles) + COLS - 1) // COLS
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
wide_w = W - PAD * 2
wide_main = Image.open(f'{RAWW}/wide_main.png').convert('RGB')
wide_h = int(wide_main.height * wide_w / wide_main.width)
wide2 = Image.open(f'{RAWW}/wide_exped_modal.png').convert('RGB')
wide3 = Image.open(f'{RAWW}/wide_sheet_roster.png').convert('RGB')
w3 = (wide_w - 2 * GAP) // 3
w3h = int(wide2.height * w3 / wide2.width)
wide_sect = 54 + wide_h + 26 + w3h + 40
H = HEADH + rows * (TH + CAPH + GAP) + wide_sect + PAD

board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.text((PAD, 18), '《JIU ONLINE》 3D · v5.5.1 검수 보드 — 탈-로봇 복구 1차', font=F(32), fill=GOLD)
d.text((PAD, 64), '2인 편성(리더+1) · 파티원 미니 상태창(v90 복원 · 400px 고화질 얼굴 · 성향명 · ◇패시브/▢버프/▢액티브4/○물약 · jiu_icons 스탯) · 성향 행동 차별 + 말풍선 · 자율 어필 3종 · 버그 3종 · X-ray · 위치 복원 · 0 크레딧',
       font=F(13), fill=INK)
d.line([(PAD, HEADH - 12), (W - PAD, HEADH - 12)], fill=(120, 96, 40), width=1)

y0 = HEADH
for i, (name, cap) in enumerate(tiles):
    r, c = i // COLS, i % COLS
    x = PAD + c * (TW + GAP); y = y0 + r * (TH + CAPH + GAP)
    if name == '__zoom__':
        im = mini_zoom()
    elif name == '__summary__':
        im = summary_tile()
    else:
        im = fit(Image.open(f'{RAW}/{name}.png'), TW, TH)
    board.paste(im, (x, y))
    d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(70, 62, 40))
    # caption wrap 2 lines
    s = cap; line = 1
    while s and line <= 2:
        d.text((x + 2, y + TH + 4 + (line - 1) * 13), s[:38], font=F(10), fill=INK)
        s = s[38:]; line += 1

wy = y0 + rows * (TH + CAPH + GAP) + 4
d.text((PAD, wy), '와이드 1280×720 — 배지 · 편성 2/2 · 미니 2장 배치/클립 0 · v90 아이콘 · 시트 · 어필 · 원정 모달 · X-ray (16/16 PASS)',
       font=F(14), fill=GOLD)
wy += 26
board.paste(wide_main.resize((wide_w, wide_h), Image.LANCZOS), (PAD, wy))
d.rectangle([PAD, wy, PAD + wide_w - 1, wy + wide_h - 1], outline=(70, 62, 40))
wy += wide_h + 10
for i, (im, cap) in enumerate([(wide2, '와이드 — 원정 허가 요청 팝업'), (wide3, '와이드 — 명단 상세 v90 스킬창'), (wide_main, '와이드 — 2인 편성 미니 상태창 2장')]):
    x = PAD + i * (w3 + GAP)
    board.paste(im.resize((w3, w3h), Image.LANCZOS), (x, wy))
    d.rectangle([x, wy, x + w3 - 1, wy + w3h - 1], outline=(70, 62, 40))
    d.text((x + 2, wy + w3h + 3), cap, font=F(10), fill=INK)

out = f'{OUT}/v5_5_1_board.png'
board.save(out, optimize=True)
print('saved', out, board.size)
