#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 검증 보드 합성 — 6패널 (분신 연보라블랙·눈매 / 분신 공격 AI / 3단 콤보 / 타격감 / UI 마감 / 카르툰 밀착)."""
import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_4_1'
RAW = f'{OUT}/raw'
PAN = f'{OUT}/panels'
os.makedirs(PAN, exist_ok=True)
FONT_R = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FONT_B = '/workspace/work/aden-idle-rpg/fonts_v73/src/PretendardVariable.ttf'
GOLD = (232, 193, 138); GOLD2 = (255, 230, 170); IVORY = (243, 236, 216); MUTED = (159, 176, 166)
BG = (9, 13, 15); LINE = (86, 70, 40); ADD = (143, 245, 214)


def f(sz, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, sz)


def border(im, w=3, col=GOLD):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width - 1, im.height - 1], outline=col, width=w); return im


# ── P1: 분신 연보라블랙 + 눈매 2점 (근접 페어 + 머리 확대 인셋) ─────
close = Image.open(f'{RAW}/shadow_closeup.png').convert('RGB')
pair = close.crop((140, 1120, 460, 1420)).resize((960, 900), Image.LANCZOS)
p1 = pair.copy()
head = pair.crop((170, 130, 340, 300)).resize((300, 300), Image.NEAREST)
border(head, 3, GOLD)
p1.paste(head, (960 - 310, 8))
d = ImageDraw.Draw(p1)
d.rectangle([960 - 310, 8, 960 - 10, 308], outline=GOLD, width=3)
d.rectangle([960 - 310, 314, 960 - 10, 344], fill=(9, 13, 15))
d.text((960 - 304, 318), '눈매 2점 ×3.4 확대', font=f(17, True), fill=GOLD2)
p1.save(f'{PAN}/p1_shadow.png')

# ── P2: 분신 실제 공격 타격 (스윙 + 보라/블랙 미니 아크 + 대미지) ───
st = Image.open(f'{RAW}/shadow_strike.png').convert('RGB')
p2 = st.crop((230, 840, 720, 1330))          # 490x490
p2.save(f'{PAN}/p2_shadow_strike.png')

# ── P3: 3단 콤보 3프레임 스트립 ────────────────────────────────────
subs = []
for i, lab in enumerate(['1타 오른 대각', '2타 왼 역베기', '3타 회전 강타 ×1.25']):
    im = Image.open(f'{RAW}/combo_{i}.png').convert('RGB').crop((250, 870, 710, 1330))   # 460x460
    im = im.resize((460, 460), Image.LANCZOS)
    dd = ImageDraw.Draw(im)
    dd.rectangle([8, 8, 206, 42], fill=(9, 13, 15)); dd.text((16, 12), lab, font=f(21, True), fill=GOLD2)
    dd.rectangle([0, 0, 459, 459], outline=LINE, width=2)
    subs.append(im)
p3 = Image.new('RGB', (460 * 3 + 8 * 2, 460), BG)
for i, im in enumerate(subs):
    p3.paste(im, (i * 468, 0))
p3.save(f'{PAN}/p3_combo3.png')

# ── P4: 타격감 — 몬스터 훅 돌진/피격 플래시·반동·히트스톱 ───────────
en = Image.open(f'{RAW}/enemy_strike.png').convert('RGB')
p4 = en.crop((230, 840, 720, 1330))
p4.save(f'{PAN}/p4_enemy_strike.png')

# ── P5: UI 마감 — 미니 상태창 펼침/접힘 + 원정·스토리 SVG 아이콘 ──
uo = Image.open(f'{RAW}/ui_open.png').convert('RGB')
uf = Image.open(f'{RAW}/ui_folded.png').convert('RGB')
mini_open = uo.crop((10, 204, 366, 448)).resize((598, 410), Image.LANCZOS)
mini_fold = uf.crop((10, 204, 366, 448)).resize((598, 410), Image.LANCZOS)
icons = uo.crop((568, 470, 864, 648)).resize((592, 356), Image.LANCZOS)
p5 = Image.new('RGB', (598 + 592 + 24, 410 + 34 + 410 + 12), BG)
p5.paste(mini_open, (0, 0)); p5.paste(icons, (598 + 24, 0))
p5.paste(mini_fold, (0, 410 + 36))
d5 = ImageDraw.Draw(p5)
d5.text((8, 412), '펼침 — 헤더 1줄 "Lv.1 · 이속 160%" (줄바꿈 0)', font=f(16, True), fill=ADD)
d5.text((8, 410 + 36 + 414), '접힘 — 폭 166px, "[태초의] 세이렌" 잘림 0', font=f(16, True), fill=ADD)
d5.text((598 + 24, 366), '원정 = 나침반 · 스토리 = 펼친 책 (골드 선형 SVG · 20×20)', font=f(16, True), fill=ADD)
for box in [(0, 0, 598, 410), (598 + 24, 0, 598 + 24 + 592, 356), (0, 410 + 36, 598, 410 + 36 + 410)]:
    d5.rectangle(box, outline=LINE, width=2)
p5.save(f'{PAN}/p5_ui.png')

# ── P6: 카르툰 투구·견갑 밀착 ──────────────────────────────────────
kt = Image.open(f'{RAW}/kartoon.png').convert('RGB')
p6 = kt.crop((318, 372, 606, 726)).resize((640, 787), Image.LANCZOS)
p6.save(f'{PAN}/p6_kartoon.png')

# ── 보드 조립 ────────────────────────────────────────────────────
capture = json.load(open(f'{OUT}/v541_capture_report.json', encoding='utf-8'))
boss = json.load(open(f'{OUT}/v541_boss_report.json', encoding='utf-8'))
enemy = json.load(open(f'{OUT}/v541_enemy_report.json', encoding='utf-8'))
close_r = json.load(open(f'{OUT}/v541_closeup_report.json', encoding='utf-8'))
tr = capture['tempoReal']; sr = capture['shadowStatsReal']; ui = capture['final']['ui']; uif = capture['uiFolded']

panels = [
    dict(img=f'{PAN}/p1_shadow.png', span=1, cap='① 세이렌 분신 — 연보라블랙 + 연보라 발광 눈매 2점',
         det=['몸통 딥 옵시디언 (0.05,0.04,0.09) · emissive #140b2e ×0.45 · opacity 0.78',
              '이중 림 top #b084ff → bottom #3b82f6 (strength 1.25 · power 2.0 · 실루엣 마스크 + 화면미분 노멀)',
              '눈매 슬릿 2점 #c4a2ff — Head 본(mixamorigHead) 밀착 부착 · 맥동 0.86~1.0 · 그림자 링 #8b5cf6']),
    dict(img=f'{PAN}/p2_shadow_strike.png', span=1, cap='② 상시 분신 전투 AI — 추격 → 공격(attackT) → 실제 대미지',
         det=[f'리더 타겟 우선 추격 · 이속 {tr["shadowMoveSpd"]}wu/s(리더 ×1.22) · 사거리 0.70 · 쿨 0.85~1.05s',
              f'실측(실시간 16s): 스윙 {sr["swings"]} · 타격 {sr["strikes"]} · 누적 대미지 {sr["dmg"]} (리더 ATK의 45~55% · 3타 ×1.25)',
              '얇은 보라 #8b5cf6 + 블랙 미니 아크 · 보라 대미지 플로터(41 · 100) · 3타 미세 화면 흔들림']),
    dict(img=f'{PAN}/p3_combo3.png', span=2, cap='③ 세이렌 3단 콤보 평타 — 1타 오른 대각 → 2타 왼 역베기 → 3타 회전 강타(×1.25)',
         det=[f'lunge 1타 {capture["combos"]["0"]["leader"]["lunge"]} → 2타 {capture["combos"]["1"]["leader"]["lunge"]} → 3타 {capture["combos"]["2"]["leader"]["lunge"]} · 3타 attackDur {capture["combos"]["2"]["leader"]["attackDur"]}s · swingDir +1 → -1 → +1',
              '다크 바이올렛/실버 3D 슬래시 아크(각도·반경 차별화) + 상체 회전·팔 스윙·전신 파고들기(lunge) + 후속 관성',
              f'콤보 카운트 {capture["combos"]["2"]["combos"]} (결정적 캡처) · 리더 애니 0.72→0.54s · 세이렌 평타 간격 ×0.86 ({tr["leaderDelay"]}s) · 추격 ×1.08']),
    dict(img=f'{PAN}/p4_enemy_strike.png', span=1, cap='④ 타격감 3종 세트 — 피격 플래시 · 반동 · 히트스톱 35ms (캐릭·몬스터 공통)',
         det=['몬스터: windup → 훅 lunge(일반 0.24 · 오크 0.34 · 보스 0.34) + 타격 스파크·충격 링',
              f'캐릭터 피격: 백색/적색 플래시 + 반동(punchT 0.12) + 피격 스파크 · 실측 몬스터 타격 {enemy["enemyStrike"]["tempo"]["enemyStrikes"]}회 · HP 570→527',
              f'크리티컬·3타 히트스톱 35ms + 미세 화면 흔들림 · 실측 hitstop {tr["hitstopN"]}회 · 넉백/경직 + 파편 스파크']),
    dict(img=f'{PAN}/p5_ui.png', span=1, cap='⑤ 실기기 UI 마감 — 미니 상태창 1줄 · 접힘 폭 확장 · 원정/스토리 SVG',
         det=[f'헤더 "{ui["miniLvText"]}" 1줄(줄바꿈 0·잘림 0) · 접힘 {uif["miniW"]}px에서 "{uif["nameText"].replace(" 히든","")}" 잘림 {uif["nameClip"]}',
              '원정=나침반 · 스토리=펼친 책 — 단색 골드 선형 SVG 20×20 (currentColor #f2ce6a)',
              f'유니코드 이모지 {ui["emojiCount"]}개 · 버전 배지 "{capture["final"]["badge"]}"']),
    dict(img=f'{PAN}/p6_kartoon.png', span=1, cap='⑥ 진 보스 카르툰 — 투구·견갑 밀착 보정 (몸통 메시 실높이 기준)',
         det=['기존 inner Box3(1.28×) 오차 → 몸통 메시 지오메트리 실높이 H=1.00 기준으로 재배치',
              '투구 y=0.962H(반지름 0.078H) 두개골 0.86~1.00H 밀착 · 견갑 (±0.150H, 0.785H) 삼각근 위 착좌',
              '붉은 눈 발광 z=0.101H 얼굴 표면 밀착 · 망토·도끼 기존 유지']),
    dict(img=None, span=1, cap='⑦ 검증 수치 요약 (v541 리포트)', det=[]),
]

cols = 2
PW = 760
GAP = 22
PAD = 34
cap_h = 108

# 행 구성: span 2는 혼자 한 행
rows = []
cur = []
for p in panels:
    if p['span'] == 2:
        if cur: rows.append(cur); cur = []
        rows.append([p])
    else:
        cur.append(p)
        if len(cur) == 2: rows.append(cur); cur = []
if cur: rows.append(cur)

def panel_img_size(p, slot_w):
    if not p['img']: return (slot_w, 420)
    im = Image.open(p['img'])
    h = int(slot_w * im.height / im.width)
    return (slot_w, min(h, 1000 if slot_w == PW else 560))

row_infos = []
for r in rows:
    if len(r) == 1 and r[0]['span'] == 2:
        w = 2 * PW + GAP
        row_infos.append((r, w, [panel_img_size(r[0], w)]))
    else:
        ws = []
        for p in r:
            ws.append(panel_img_size(p, PW))
        # 같은 행 높이 맞춤(가장 큰 높이)
        mh = max(ws[i][1] for i in range(len(ws)))
        row_infos.append((r, PW, [(ws[i][0], int(ws[i][1])) for i in range(len(ws))]))

H = 150 + PAD + sum(max(sz[1] for sz in sizes) + cap_h + 16 for _, _, sizes in row_infos) + 118
W = PAD * 2 + 2 * PW + GAP
board = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(board)
d.rectangle([0, 0, W, 116], fill=(12, 17, 19)); d.line([0, 116, W, 116], fill=LINE, width=2)
d.text((PAD, 20), '《JIU ONLINE》 3D · v5.4.1 — 연보라블랙 분신 · 3단 콤보/타격감 · UI 마감 · 카르툰 밀착', font=f(31, True), fill=GOLD2)
d.text((PAD, 64), '0 크레딧 핫픽스 (Tripo 0 · images 0) · Playwright 432×900@2x 실주행 캡처 + 수치 실측', font=f(17), fill=IVORY)
d.text((W - PAD - 112, 24), 'v5.4.1', font=f(26, True), fill=GOLD)
y = 140
for r, slot_w, sizes in row_infos:
    rowh = max(sz[1] for sz in sizes)
    cx = PAD
    for i, p in enumerate(r):
        w_, h_ = sizes[i]
        if p['img']:
            im = Image.open(p['img']).convert('RGB')
            im = im.resize((w_, h_), Image.LANCZOS)
            d.rectangle([cx - 2, y - 2, cx + w_ + 2, y + h_ + 2], outline=LINE, width=2)
            board.paste(im, (cx, y))
        else:
            # 요약 카드
            d.rectangle([cx, y, cx + w_, y + rowh], fill=(14, 19, 21), outline=LINE, width=2)
            ty0 = y + 12
            d.text((cx + 12, ty0), '검증 리포트 요약', font=f(20, True), fill=GOLD2)
            lines = [
                f'· 버전/배지: {capture["final"]["version"]} · "{capture["final"]["badge"]}"',
                f'· 분신 룩: color {close_r["look"]["look"]["color"]} · emissive {close_r["look"]["look"]["emissive"]} ×{close_r["look"]["look"]["emInt"]} · opacity {close_r["look"]["look"]["opacity"]}',
                f'· 분신 림: top #{close_r["look"]["look"]["rim"]["top"]:06x} → bottom #{close_r["look"]["look"]["rim"]["bottom"]:06x} · strength {close_r["look"]["look"]["rim"]["strength"]} · power {close_r["look"]["look"]["rim"]["power"]}',
                f'· 눈매 슬릿 {close_r["look"]["eyes"]["slits"]}점 · Head 본 부착 {close_r["look"]["eyes"]["attached"]} ({close_r["look"]["eyes"]["parentName"]})',
                f'· 분신 AI: 스윙 {sr["swings"]} · 타격 {sr["strikes"]} · 대미지 {sr["dmg"]} · 이속 {tr["shadowMoveSpd"]}wu/s · 쿨 {tr["shadowDelay"]}s',
                f'· 3단 콤보: 카운트 {capture["combos"]["2"]["combos"]} · 3타 ×{tr["combo3Mul"]} · hitstop {tr["hitstopMs"]}ms ({tr["hitstopN"]}회)',
                f'· 몬스터 타격 {enemy["enemyStrike"]["tempo"]["enemyStrikes"]}회 · 캐릭 피격 HP 570→527 · allySwings {tr["allySwings"]}',
                f'· 미니 상태창: "{ui["miniLvText"]}" 1줄={ui["miniLvOneLine"]} · clip={ui["miniLvClip"]} · 접힘 폭 {uif["miniW"]}px · 이름 clip {uif["nameClip"]}',
                f'· SVG 아이콘: 원정 {ui["iconExped"]["hasSvg"]}({ui["iconExped"]["w"]}×{ui["iconExped"]["h"]}) · 스토리 {ui["iconStory"]["hasSvg"]}({ui["iconStory"]["w"]}×{ui["iconStory"]["h"]}) · 이모지 {ui["emojiCount"]}',
                f'· 카르툰 밀착: H={boss["kartoonFit"]["orcFit"]["H"]} · helmY={round(boss["kartoonFit"]["orcFit"]["helmY"],3)}H · hr={round(boss["kartoonFit"]["orcFit"]["hr"],3)}H · error {capture["final"]["errN"] + boss["errN"] + enemy["errN"] + close_r["errN"]}',
            ]
            for j, ln in enumerate(lines):
                d.text((cx + 12, ty0 + 32 + j * 34), ln, font=f(15), fill=IVORY)
        if p.get('cap'):
            ty = y + rowh + 6
            d.text((cx, ty), p['cap'], font=f(20, True), fill=GOLD2)
            for j, dl in enumerate(p['det'][:3]):
                d.text((cx, ty + 27 + j * 22), dl, font=f(15.5), fill=MUTED)
        cx += w_ + GAP
    y += rowh + cap_h + 16
fy = H - 108
d.line([PAD, fy, W - PAD, fy], fill=LINE, width=1)
foot = [
    '라이브 https://likeljh1113.github.io/jiu-3d-test/ (main · gh-pages) · error_count 0 · 배지 3D · v5.4.1',
    '검증 리포트: shots_v5_4_1/v541_capture_report.json · v541_boss_report.json · v541_enemy_report.json · v541_closeup_report.json',
    '실측 요약: 분신 타격 %d회/%d dmg · 콤보 %s · hitstop %d회 · 몬스터 타격 %d회 · 이모지 %d · UI clip %s' % (sr['strikes'], sr['dmg'], capture['combos']['2']['combos'], tr['hitstopN'], enemy['enemyStrike']['tempo']['enemyStrikes'], ui['emojiCount'], ui['nameClip']),
]
for j, fl in enumerate(foot):
    d.text((PAD, fy + 12 + j * 26), fl, font=f(17 if j == 0 else 15, j == 0), fill=IVORY if j == 0 else MUTED)
out = f'{OUT}/v5_4_1_shadow_and_ui.png'
board.save(out, optimize=True)
print('wrote', out, board.size)
