#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.5 합성 검수 보드 — shots_v5_5/v5_5_board.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_5'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214)

TW, TH = 288, 600
COLS, GAP, PAD = 3, 16, 22
CAPH = 40
HEADH = 128
tiles = [
    ('ui_cc_onboard.png', '지휘 모달 — 첫 출발 세팅 (딥 옵시디언 + 1px 골드)'),
    ('ui_cc_settings.png', '지휘 모달 — 좁은 범위 · 70/30 · 1번 자동 재사냥'),
    ('ui_mini_status.png', '미니 상태창 v90 2460 — 원형 초상화 · 슬롯 · 한 줄 스탯'),
    ('ui_offline_modal.png', '오프라인 정산 (v90 2458) — 6칸 + [정산 받기]'),
    ('__auto_states__', 'AUTO 3단 — 골드 / 에메랄드 / 슬레이트'),
    ('clone_aggro_hit.png', '그림자 분신 — 몬스터 어그로 · 피격 (70%)'),
    ('clone_death_burst.png', '그림자 분신 사망 — 연보라 연기 폭발 → 15초'),
    ('clone_respawned.png', '그림자 분신 자동 재소환 — castShadow 0'),
    ('ui_pose_seiren_swing.png', '세이렌 쌍검 교차 전신 빅 스윙'),
    ('ui_party_auto_filled.png', '파티 편성 [자동 편성] 1탭 — 6/6'),
    ('ui_exped_auto.png', '원정 편성 [자동 편성] 1탭 — 3명 선택'),
    ('__summary__', '검증 요약 — ui 36/36 · clone 10/10 · error 0'),
]
rows = (len(tiles) + COLS - 1) // COLS
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
H = HEADH + rows * (TH + CAPH + GAP) + PAD
board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.text((PAD, 20), '《JIU ONLINE》 3D · v5.5 검수 보드', font=F(36), fill=GOLD)
d.text((PAD, 70), '모바일 432×900 실주행 · AUTO 3단 · 지휘 · 그림자 분신 소환수화 · 전신 빅 스윙 · 자동 편성 · 오프라인 정산 · 미니 상태창 v90 2460 · 0 크레딧',
       font=F(15), fill=INK)
d.line([(PAD, HEADH - 14), (W - PAD, HEADH - 14)], fill=(120, 96, 40), width=1)

def auto_strip():
    files = sorted([f for f in os.listdir(RAW) if f.startswith('auto_btn_')])
    ims = [Image.open(os.path.join(RAW, f)).convert('RGB') for f in files]
    ims = [im.resize((int(im.width * (TW - 20) / max(i.width for i in ims)), int(im.height * (TW - 20) / max(i.width for i in ims)))) for im in ims]
    sh = sum(i.height for i in ims) + 12 * (len(ims) - 1)
    st = Image.new('RGB', (TW, TH), (11, 16, 22))
    y = (TH - sh) // 2
    for im in ims:
        st.paste(im, ((TW - im.width) // 2, y)); y += im.height + 12
    return st

def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22))
    dd = ImageDraw.Draw(st)
    ui = json.load(open(f'{OUT}/v55_verify_ui.json', encoding='utf-8'))
    cl = json.load(open(f'{OUT}/v55_verify_clone.json', encoding='utf-8'))
    ui['dagger'] = json.load(open(f'{OUT}/dagger_info.json', encoding='utf-8'))
    pairs = [
        ('ui 검증', f'{sum(ui["checks"].values())}/{len(ui["checks"])} PASS'),
        ('clone 검증', f'{sum(cl["checks"].values())}/{len(cl["checks"])} PASS'),
        ('error_count', f'{ui["final"]["errN"]} / loop {ui["final"]["loopErrN"]} / page {ui["final"]["pageErrN"]}'),
        ('emoji', f'{ui["mini"]["emojiCount"]} 개'),
        ('배지', ui['final']['badge'] + ' · ' + ui['final']['version']),
        ('분신', f'cloneCount 1 · atk {int(round(cl["shadowStart"]["atkPct"]*100))}% · HP {int(round(cl["shadowStart"]["hpPct"]*100))}%'),
        ('분신 피격', f'flash {cl["cloneAggro"]["flashSeen"]:.2f} · punch {cl["cloneAggro"]["punchSeen"]:.2f} · HP {cl["cloneAggro"]["hpStart"]}→{cl["cloneAggro"]["hpMin"]}'),
        ('분신 사망→재소환', f'respawnT {cl["cloneDeath"]["kill"]["respawnT"]}s → alive {cl["cloneRespawn"]["alive"]} ({cl["cloneRespawn"]["respawns"]}회)'),
        ('castShadow / AO', f'{cl["shadowStart"]["castShadowCount"]} / {cl["shadowStart"]["ao"]} · 바닥 링·안개 유지'),
        ('쌍검 강체 직선화', f'L {ui["dagger"]["dagger"]["L"]} · R {ui["dagger"]["dagger"]["R"]} 정점 → Hand 100%'),
        ('오프라인 12h', '처치 3,600 · 루멘 10,800 · EXP 36,000 · 장비 4 · 스킬북 3'),
        ('AUTO 3단', 'leader → free → off → leader (Space 동일)'),
        ('저장 키', 'jiu3d_v5_command 1개 추가'),
    ]
    y = 14
    for a, b in pairs:
        dd.text((14, y), a, font=F(12), fill=TEAL); y += 17
        dd.text((22, y), b, font=F(11), fill=INK); y += 25
    return st

for i, (fn, cap) in enumerate(tiles):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + GAP); y = HEADH + r * (TH + CAPH + GAP)
    if fn == '__auto_states__':
        tile = auto_strip()
    elif fn == '__summary__':
        tile = summary_tile()
    else:
        im = Image.open(os.path.join(RAW, fn)).convert('RGB')
        tile = im.resize((TW, TH), Image.LANCZOS)
    board.paste(tile, (x, y))
    d.rectangle([x - 1, y - 1, x + TW, y + TH], outline=(96, 78, 34))
    d.text((x + 2, y + TH + 8), cap, font=F(12), fill=GOLD if fn.startswith('ui_cc') or fn == '__summary__' else INK)
board.save(f'{OUT}/v5_5_board.png')
print('board saved', board.size)
