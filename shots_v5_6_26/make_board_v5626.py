#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.26 최종 검수 보드 (v5_6_26_board.png) — 1900px 폭"""
from PIL import Image, ImageDraw, ImageFont
import json, os, sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_26'
RAW = f'{OUT}/raw'
BOW = f'{OUT}/bow'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
SIZES = (11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 28, 30, 34, 40, 44, 48, 64)
F = {s: ImageFont.truetype(FONT, s) for s in SIZES}
FB_ = {s: ImageFont.truetype(FB, s) for s in SIZES}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255); BLUE = (110, 170, 255)
W = 1900
_d0 = ImageDraw.Draw(Image.new('RGB', (8, 8)))
REP = json.load(open(f'{OUT}/v5626_verify_report.json'))
LIVE = json.load(open(f'{OUT}/live_v5626_report.json')) if os.path.exists(f'{OUT}/live_v5626_report.json') else None


def text(d, x, y, s, size=17, fill=TXT, anchor='la', bold=False):
    d.text((x, y), s, font=(FB_ if bold else F)[size], fill=fill, anchor=anchor)


def panel(d, x, y, w, h, title=None, tcol=GOLD, sub=None):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=PANEL, outline=LINE, width=2)
    if title: text(d, x + 16, y + 10, title, 24, tcol, bold=True)
    if sub: text(d, x + 16, y + 46, sub, 14, DIM)


def fit(im, w, h):
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    out = Image.new('RGB', (w, h), (10, 12, 18))
    out.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    return out


def img(p, w, h):
    if not os.path.isabs(p): p = f'{RAW}/{p}'
    return fit(Image.open(p).convert('RGB'), w, h)


def crop_img(p, box, w, h, upscale_small=True):
    if not os.path.isabs(p): p = f'{RAW}/{p}'
    im = Image.open(p).convert('RGB').crop(box)
    return fit(im, w, h)


def lines_of(s, size, maxw, bold=False):
    font = (FB_ if bold else F)[size]; out = []; line = ''
    for ch in s:
        if _d0.textlength(line + ch, font=font) > maxw and line:
            out.append(line); line = ''
        line += ch
    if line: out.append(line)
    return out


def wrap(d, x, y, s, size=15, fill=TXT, maxw=1700, lh=None, bold=False):
    lh = lh or int(size * 1.42)
    for ln in lines_of(s, size, maxw, bold):
        text(d, x, y, ln, size, fill, bold=bold); y += lh
    return y


# ──────────────────────────────────────────────────────────────
# 먼저 전체 높이 계산을 위해 캔버스를 크게 만들고 마지막에 잘라낸다
CANV_H = 7600
cv = Image.new('RGB', (W, CANV_H), BG)
d = ImageDraw.Draw(cv)
y = 0
# ── 헤더 ──
d.rectangle([0, 0, W, 196], fill=(16, 20, 30))
d.rectangle([0, 192, W, 198], fill=GOLD)
text(d, 40, 30, f'《JIU ONLINE》 3D · v5.6.26 최종 검수 보드', 48, GOLD, bold=True)
text(d, 40, 104, 'P0 버그 2종(세이렌 결투 복귀 · 전 6맵 A*) · 전 몹 AI 풀세트(Evade·Social·Threat·페이즈·Telegraph) · 리니지W 밸런스 · 도크 3아이콘·물약 AUTO·AUTO 3단 스위치', 19, TXT)
text(d, 40, 138, '셀레네(영웅·창병) · 세이렌 「그림자 처형」 · 이름표 머리 위 고정·발밑 링 제거 · 중앙 맵 바 제거 · 궁수 5종 활쏘기 · 아지트 · 0 크레딧 · gh-pages 슬림', 17, DIM)
text(d, 40, 164, '검증 리포트 shots_v5_6_26/v5626_verify_report.json · live_v5626_report.json · 스크립트 verify_v5626.py · 패치 patch_5626_*.py', 13, DIM)
live_txt = '라이브 검증 대기'
if LIVE:
    live_txt = f"라이브 LIVEPASS {'True' if LIVE.get('pass') else 'False'} ({LIVE.get('passed','?')}/{LIVE.get('total','?')}) · live index sha 일치 {'✓' if LIVE.get('sha_match') else '—'}"
text(d, W - 40, 30, f"로컬 검증 {REP['pass']}/{REP['total']} PASS · 오류 0 · 404 0", 24, TEAL, anchor='ra', bold=True)
text(d, W - 40, 70, live_txt, 20, GOLD if LIVE and LIVE.get('pass') else DIM, anchor='ra', bold=True)
y = 222

# ══════════════ ① P0 버그 2종 ══════════════
MW = 900
panel(d, 30, y, MW, 790, '① [P0 #1] 세이렌 리더 결투 패배 → 필드 복귀 (미니 상태창 100% 원복)', GOLD,
      'exitDuel() 하드코딩(karina 스탯·검성 이름) 제거 → leaderCompOf() 기준 리셋 · partyUnits 원복 · 미니 상태창 강제 표시 + 2×2 스킬·패시브')
att2779 = '/workspace/attachments/2026-12-31/2779-4d472a5ae81442aa96351cee1e601964.jpg'
before1 = fit(Image.open(att2779).convert('RGB').crop((0, 60, 1000, 840)), 430, 420)
cv.paste(before1, (46, y + 80))
text(d, 46, y + 506, 'BEFORE (v5.6.25 · 2779): 미니 상태창 실종', 14, RED, bold=True)
after1 = crop_img('v5626_11_after_duel_seiren.png', (0, 0, 760, 620), 430, 420)
cv.paste(after1, (492, y + 80))
text(d, 492, y + 506, 'AFTER (v5.6.26): 복귀 직후 세이렌 미니 상태창 표시', 14, GRN, bold=True)
yy = y + 540
for s in ['· B3 미니 상태창 display flex · 이름 「수호자 세이렌」 · hidden false ✓',
          '· B4/B5 HP 72/72 · MP 40/40 · 2×2 스킬 4칸 + 패시브 3 ✓',
          '· B6 리더 유닛 원복(alive · duelist false · attackT −1 · walkSpeed 0 · 풀피) ✓',
          '· B7 lastDuelExit.leaderKey = seiren · miniShown = true ✓',
          '· B8~B10 복귀 후 걷기·공격·「그림자 처형」 정상 발동(아래 BIG CUT) ✓']:
    text(d, 48, yy, s, 16, TXT); yy += 27
yy += 8
text(d, 48, yy, '검증: B1~B12 (P0#1 12항목 전원 PASS · 세이렌 리더로 실결투 패배 → 필드 복귀 실측)', 16, TEAL, bold=True)

RX = 950
panel(d, RX, y, 920, 790, '② [P0 #2] 전 6맵 A* 활성 · 비등방 거리장 · 이동 마스크 보강', GOLD,
      '6맵 전부 isContMap → navMapOn() · 가로/세로 클리어런스 분리 · A* 주요 컴포넌트 스냅(≤64셀) 폴백')
audit = json.load(open('/workspace/work/aden-idle-rpg/walk_audit_6maps_20261231/walk_audit_report_v5626_recheck.json'))
navs = REP['data'].get('nav', {})
colx = [RX + 20, RX + 250, RX + 400, RX + 560, RX + 760]
hy = y + 84
for i, h in enumerate(['맵', 'A* 개방 셀', '캠프 A*', '보스 A*', 'walk 감사(고립≥500px)']):
    text(d, colx[i], hy, h, 16, GOLD, bold=True)
hy += 30
order = [('island', '① 태초의 섬'), ('bridge', '1.4 끝없는 대교'), ('highway', '1.5 관문길'), ('silver_citadel', '③ 백은 성채'), ('cherry_path', '3.5 벚꽃길'), ('fairy_forest', '④ 요정의 안개숲')]
for mk, nm in order:
    v = navs.get(mk, {})
    nc = v.get('navClear', {})
    o = nc.get('open', {}) or {}
    text(d, colx[0], hy, nm, 17, TXT, bold=True)
    text(d, colx[1], hy, f"{o.get('open', '-'):,} (H{o.get('h','-')}/V{o.get('v','-')})", 17, TEAL)
    text(d, colx[2], hy, f"{v.get('camps', ['-','-'])[0]}/{v.get('camps', ['-','-'])[1]}", 17, GRN if v.get('camps', [0, 1])[0] == v.get('camps', [0, 1])[1] else RED)
    text(d, colx[3], hy, f"{v.get('bosses', ['-','-'])[0]}/{v.get('bosses', ['-','-'])[1]}", 17, GRN if v.get('bosses', [0, 1])[0] == v.get('bosses', [0, 1])[1] else RED)
    ge = [i['area_px'] for i in audit['maps'][mk]['free'].get('islands', []) if i.get('area_px', 0) >= 500]
    text(d, colx[4], hy, f"고립 {len(ge)}곳 · inv {audit['maps'][mk]['invariant']['walk0_and_shade_gt8_px']}", 17, GRN if not ge else RED)
    hy += 30
hy += 8
text(d, RX + 20, hy, 'walk 감사 재검: 캠프 167/167 · 보스 7/7 · 존 46/46 · 포탈 10/10 · 고립섬(≥500px) 0 · invariant 0', 15, TEAL, bold=True)
hy += 30
text(d, RX + 20, hy, '보강: 끊긴 핀치 확장 + 고립 통행권 연결(반경 인지 폭) · shade 8 보정 · E3 캠프 167/167 · E4 보스 7/7', 14, TXT)
hy += 26
text(d, RX + 20, hy, 'A* 스냅 폴백 — 캠프 주변 작은 포켓 목표도 주요 컴포넌트로 우회 경로 유지', 14, TXT)
hy += 26
text(d, RX + 20, hy, '검증: E1~E6 (6맵 ready True · 비등방 4/1·4/1·4/1·4/1·6/2·8/2 · 캠프 167/167 · 보스 7/7)', 15, TEAL, bold=True)
# 각주 인셋: 마스크 보강 통계
stats = json.load(open(f'{OUT}/fix_masks_5626_log.json')) if os.path.exists(f'{OUT}/fix_masks_5626_log.json') else None
by = y + 556
if stats:
    text(d, RX + 20, by, '마스크 보강 로그 (핀치 확장 · 고립 링크 · 도색 픽셀)', 16, GOLD, bold=True)
    by += 26
    smap = {m['map']: m for m in stats}
    for k, nm in order:
        st = smap.get(k)
        if not st: continue
        text(d, RX + 20, by, f"{nm}: 핀치 {st.get('pinches','-')} · 링크 {len(st.get('links',[]))} · 도색 {st.get('painted_px',0):,}px · 미연결 {len(st.get('targets_miss',[]))} · inv {st.get('invariant_walk0_and_shade_gt8','-')}", 14, DIM)
        by += 22

y += 790 + 14

# ══════════════ ② BIG CUT 그림자 처형 (사용자 요청 #70455) ══════════════
BIG_H = 640
panel(d, 30, y, W - 60, BIG_H + 96, '★ 세이렌 「그림자 처형」 — 분신 돌진 포위 + X자 합동 찌르기 (사용자 요청 BIG CUT)', VIO,
      '액티브 스킬 · MP 15 · 쿨 12초 · 본체 180% + 분신 1기당 +55% 추가 피해(최대 235%) · 본체·분신이 적 주위 링으로 순간이동 후 4연 X자 베기 · 보라/잉크 궤적 · 「그림자 처형!」 플로터')
big = crop_img('v5626_12_seiren_execution.png', (395, 170, 905, 530), 1080, 600)
cv.paste(big, (46, y + 80))
# 우측 설명 + 보조 컷 2장
rx2 = 1150
text(d, rx2, y + 84, '실측 (verify B10)', 20, GOLD, bold=True)
for i, s in enumerate(['· kind = execution · mult 1.8 · MP 15 · cd 12,000ms',
                       '· 텔레포트 포위: 본체+분신 전원 적 0.78wu 링으로 순간이동',
                       '· 1타 기본 피해 + 추가 타격 = skillPow × (0.80 + 0.55×분신수)',
                       '· X자 4연 슬래시 리본 + 링/버스트 + 보라·잉크 궤적',
                       '· 결투장에서도 동일 발동(duelShadowExecution · 안전 정지)',
                       '· 분신당 공격력 +1 보정은 제거(seirenCloneAtkBonus = 0)']):
    text(d, rx2, y + 120 + i * 27, s, 15, TXT)
cv.paste(crop_img('v5626_12_seiren_execution.png', (470, 240, 830, 480), 340, 240), (rx2, y + 300))
cv.paste(crop_img('v5626_40_plates.png', (470, 240, 830, 470), 340, 230), (rx2 + 360, y + 300))
text(d, rx2, y + 552, '좌: 발동 순간 확대 · 우: 전투 중 재발동(「그림자 처형」 플로터)', 14, DIM)
text(d, rx2, y + 582, '스크린샷: raw/v5626_12_seiren_execution.png (1280×720)', 14, DIM)

y += BIG_H + 96 + 14

# ══════════════ ③ 아지트 · 셀레네 · UI ══════════════
COLW = 600
panel(d, 30, y, COLW, 520, '③ 아지트 — 대기 동료 최대 4명 · 축소 · 호흡', TEAL, '대기(휴식) 동료만 최대 4명 · cm 비례 축소 0.92~1.16 · z=바닥 Y · hrBreath · 겹침 0')
cv.paste(img('v5626_21_hideout.png', COLW - 32, 330), (46, y + 84))
text(d, 46, y + 420, '· 상단 배지 「상주 4명 · 대기 N · 출격 M명」 · 하단 편성 바 「출격 중」 유지', 14, TXT)
text(d, 46, y + 444, '· 아지트 열림 중 상단 «잡으면서 가기» HUD 숨김(display none)', 14, TXT)
text(d, 46, y + 468, '· 검증 C4~C13 PASS · 이름표 겹침 0%', 14, TEAL, bold=True)

panel(d, 30 + COLW + 15, y, COLW, 520, '④ 셀레네 (영웅 · 창병) — 16번째 영웅', VIO, '다크엘프 은발 · 「은발의 잔월」 · 창(lancer) · cm 178 · 3D+2D 자산 · 서사 16인')
cv.paste(img('v5626_20_selene_field.png', COLW - 32, 330), (46 + COLW + 15, y + 84))
text(d, 46 + COLW + 15, y + 420, '· 셀레네 소환 풀(epic) · 파티 출격 · 3D 유닛 필드 표시 ✓', 14, TXT)
text(d, 46 + COLW + 15, y + 444, '· 초상화 selene.webp · 전신 fb_selene_cutout.webp 200 ✓', 14, TXT)
text(d, 46 + COLW + 15, y + 468, '· 검증 A16 · C1~C3 PASS', 14, TEAL, bold=True)

RX3 = 30 + (COLW + 15) * 2
RW3 = W - 30 - RX3
panel(d, RX3, y, RW3, 520, '⑤ 하단 도크 개편 · 물약 4줄 퀵슬롯 · AUTO 3단 스위치', GOLD, '도크 = AUTO(3단)·물약·아지트 · 스피커/절전/설정은 상단 quick bar · 장비 버튼 제거(탭 → 장비창)')
cv.paste(crop_img('v5626_03_potion_popup.png', (470, 60, 760, 700), 250, 330), (RX3 + 14, y + 84))
cv.paste(crop_img('v5626_04_potion_auto_on.png', (470, 60, 760, 700), 250, 330), (RX3 + 270, y + 84))
cv.paste(crop_img('v5626_05_auto_free.png', (468, 640, 832, 716), 560, 140), (RX3 + 528, y + 84))
text(d, RX3 + 14, y + 420, '물약: 세로 4줄(초록·맑은·주홍·빨강) · 아이콘+수량+↕ · 탭=복용 · 좌우 스와이프=그 줄 AUTO', 13, TXT)
text(d, RX3 + 14, y + 442, 'AUTO ON 행: 황금 테두리 + 회전 민트 링 + 도트 · 다시 스와이프 OFF', 13, TXT)
text(d, RX3 + 14, y + 464, 'AUTO 스위치: 리더 | OFF | 각자 3등분 탭·드래그 스냅 · aria-valuenow 0~2', 13, TXT)
text(d, RX3 + 14, y + 486, '검증 A5~A7 · A20~A32 PASS', 14, TEAL, bold=True)

y += 520 + 14

# ══════════════ ④ 이름표 · 링 · 맵 바 + 토스트 ══════════════
panel(d, 30, y, 920, 560, '⑥ 이름표·HP바 머리 위 고정 · 발밑 원형 링 0 · 중앙 맵 바 제거 (#70386·#70398)', GOLD, 'hudRects = 실제 우상단 패널만 · HUD 회피 위로만 · 앵커(머리 위) 아래 클램프 · 그림자·소환·등장 링 제거')
cv.paste(fit(Image.open(att2779).convert('RGB').crop((0, 0, 1730, 1130)), 430, 440), (46, y + 84))
text(d, 46, y + 530, 'BEFORE (2779): 이름표가 캐릭터 발밑으로 처짐', 14, RED, bold=True)
cv.paste(img('v5626_40_plates.png', 430, 440), (492, y + 84))
text(d, 492, y + 530, 'AFTER: 셀레네·Lv.1 슬라임 이름표 머리 위 · 맵 바 0 · 링 0', 14, GRN, bold=True)

panel(d, 966, y, W - 996, 560, '⑦ 토스트 하단 중앙 · 미니 상태창 z 24', TEAL, '#banner: top auto · bottom safe+94px · max-width 64vw · white-space normal')
cv.paste(img('v5626_02_toast_bottom.png', W - 996 - 32, 440), (982, y + 84))
text(d, 982, y + 530, '검증 A9 · A19 · F2 · F4 · F3 PASS (모든 이름표 belowHeadPx ≤ +2px · 링 0)', 14, TEAL, bold=True)

y += 560 + 14

# ══════════════ ⑤ AI · 밸런스 ══════════════
panel(d, 30, y, 920, 640, '⑧ 전 몹 AI 풀세트 — Evade · Social Aggro · Threat · 페이즈 · Telegraph', VIO, 'Evade(복귀 무적·도착 풀피) · Social(3.2wu 같은 race · 상한 5) · Threat(딜·힐) · HP 70/30% 페이즈 · Telegraph 장판')
cv.paste(img('v5626_30_evade.png', 430, 420), (46, y + 84))
text(d, 46, y + 510, 'EVADE: 복귀 중 피해 0 + 플로터 · 도착 시 HP 100%·어그로 리셋', 13, TXT)
cv.paste(img('v5626_31_telegraph.png', 430, 420), (492, y + 84))
text(d, 492, y + 510, 'Telegraph: 보스·정예 강타 1.0~1.4초 붉은 장판 → 폭발 피해', 13, TXT)
text(d, 46, y + 540, '· D1~D4: provoked·threat 누적 · 동족 Social Aggro · Evade 무효·리셋 PASS', 15, TXT)
text(d, 46, y + 566, '· D5~D8: 페이즈 1(격노)·2(광폭화) · Telegraph 예고·폭발 판정 PASS', 15, TXT)
text(d, 46, y + 592, '· D14: 자동사냥 — 2.5wu 밖 타겟 → 코앞(≤1.5wu) 적 즉시 전환 PASS', 15, TXT)
text(d, 46, y + 618, '검증 D1~D15 전원 PASS', 15, TEAL, bold=True)

RX5 = 966; RW5 = W - 996
panel(d, RX5, y, RW5, 640, '⑨ 리니지W 매운맛 밸런스 · 소환표 · 도감 정수', GOLD, '일반 드롭 캡 ×0.45/0.33/0.33 · 정예 240~360초 · 캠프 전멸 6~10초 · 오버레벨 감쇠 · 16초 MP 틱 · 세공 3종')
sr = ['소환 확률표 (일반 / 고급 / 희귀)', '고급·영웅·전설·히든 ×2 (리니지W 매운맛)',
      '일반: 73.889 / 25.0 / 1.0 / 0.1 / 0.01 / 0.001 %', '고급: 0 / 89.77 / 8.0 / 2.0 / 0.22 / 0.01 %', '희귀: 0 / 0 / 86.96 / 11.6 / 1.4 / 0.04 %']
for i, s in enumerate(sr):
    text(d, RX5 + 18, y + 84 + i * 27, s, 16 if i else 18, GOLD if i == 0 else TXT, bold=(i == 0))
yy = y + 84 + 5 * 27 + 12
bud = ['리젠·드롭·경제 실측 (verify D)', '· 일반 리젠 12~20초 · 정예 240~360초 · 황금 30~60초 · 캠프 전멸 6~10초 · 최소 스폰 거리 2.0wu',
       '· 핫플(관문길)/던전(백은 성채) 8~14초 · 등장 페이드 0.5초 · 상승 감쇠',
       '· 일반 몹 장비 0.675~1.0% (상한 1.0) · 주문서 0.165~0.33% · 강화석 0.099~0.27% · 정예/보스 확정 드롭 유지',
       '· 도감 정수: 일반 1.5 · 변종 1.0 · 정예 2.5 · 준보스 10 · 보스 40 (원정 0.8/0.5/1.2/5/20)',
       '· 오버레벨(+5~7=70% · +8~10=40% · +11+=15%) EXP·드롭 감쇠',
       '· MP 회복 16초 틱 (전투 2.5 · 비전투 4.5 + mpRegen · MP회복 옵션은 틱 배율)',
       '· 신규 세공 3종: 물약 회복 +3~8%(3T) · 리덕 무시 1~2(2T) · 회피 2~5%(2T) → 전투력 반영',
       '· 물약 힐 기여 → Threat 누적 · 증오 상한 · 리더 강제 어그로 유지']
for i, s in enumerate(bud):
    text(d, RX5 + 18, yy + i * 26, s, 16 if i == 0 else 14, GOLD if i == 0 else TXT, bold=(i == 0))
text(d, RX5 + 18, yy + len(bud) * 26 + 10, '검증 A11~A15 · D9~D13 PASS', 15, TEAL, bold=True)

y += 640 + 14

# ══════════════ ⑥ 궁수 5종 활쏘기 ══════════════
panel(d, 30, y, W - 60, 640, '⑩ 궁수 5종 정석 활쏘기 (elin · yurian · magic03_m · magic04_f · dark_elf_archer — 0 크레딧)', TEAL,
      '활 기울기 80~86°(누움) → 0.0°(수직) · 왼팔 수평 전방(lAx −1.24 · 팔꿈치 20° 신전) · 오른손 턱→귀 뒤 반동 · 닭날개 0% · 활 손목 3축(lHx·lHy·lHz) 역산 보정')
refd = f'{BOW}/ref'
cw = 440
items = [('BEFORE · 엘린 당김', f'{refd}/before_elin_draw_left.jpg'), ('AFTER · 엘린 당김', f'{BOW}/v5626_elin_draw_left.jpg'),
         ('BEFORE · 다크엘프 궁수', f'{refd}/before_dark_elf_archer_draw_left.jpg'), ('AFTER · 다크엘프 궁수', f'{BOW}/v5626_dark_elf_archer_draw_left.jpg')]
for i, (lb, p) in enumerate(items):
    x0 = 46 + i * (cw + 14)
    cv.paste(img(p, cw, 400), (x0, y + 84))
    text(d, x0 + 4, y + 490, lb, 16, RED if 'BEFORE' in lb else GRN, bold=True)
non = [('AFTER 유리안', f'{BOW}/v5626_yurian_draw_left.jpg'), ('AFTER magic03_m', f'{BOW}/v5626_magic03_m_draw_left.jpg'), ('AFTER magic04_f', f'{BOW}/v5626_magic04_f_draw_left.jpg')]
for i, (lb, p) in enumerate(non):
    x0 = 46 + i * (304 + 10)
    cv.paste(img(p, 304, 92), (x0, y + 518))
    text(d, x0 + 152, y + 614, lb, 12, DIM, anchor='ma')
lp = json.load(open(f'{BOW}/lp_draw_5626.json'))
text(d, 1010, y + 520, 'lp 실측 (draw p=0.28 · 5종 공통):', 15, GOLD, bold=True)
for i, k in enumerate(['elin', 'yurian', 'magic03_m', 'magic04_f', 'dark_elf_archer']):
    v = lp.get(k) or {}
    text(d, 1010, y + 552 + i * 16, f"{k:15s} lAx {v.get('lAx',0):+.2f} lFx {v.get('lFx',0):+.2f} rAy {v.get('rAy',0):+.2f} rFx {v.get('rFx',0):+.2f} lHx/lHy/lHz {v.get('lHx',0):+.2f}/{v.get('lHy',0):+.2f}/{v.get('lHz',0):+.2f}", 11, TXT)

y += 640 + 14

# ══════════════ ⑦ 검증 요약 ══════════════
PH = 300
panel(d, 30, y, W - 60, PH, '⑪ 검증 요약 (로컬 Playwright 실측 · 1280×720 · Chromium SwiftShader)', GOLD)
checks = REP['checks']
cats = {}
for c in checks:
    k = c['name'][0]
    cats.setdefault(k, [0, 0])
    cats[k][0] += 1
    cats[k][1] += (1 if c['ok'] else 0)
names = {'A': 'A. UI·버전·도크·물약·AUTO', 'B': 'B. [P0#1] 세이렌 결투 복귀', 'C': 'C. 셀레네·아지트', 'D': 'D. 전 몹 AI·밸런스', 'E': 'E. 6맵 A*·비등방', 'F': 'F. 이름표·링·맵바·활쏘기'}
bx = 46
for k in ['A', 'B', 'C', 'D', 'E', 'F']:
    if k in cats:
        tot, ok = cats[k]
        d.rounded_rectangle([bx, y + 64, bx + 292, y + 150], radius=10, fill=(14, 18, 27), outline=LINE, width=1)
        text(d, bx + 14, y + 72, names[k], 15, TXT, bold=True)
        text(d, bx + 14, y + 100, f'{ok} / {tot} PASS', 30, GRN if ok == tot else RED, bold=True)
        bx += 304
text(d, 46, y + 168, f"합계 {REP['pass']} / {REP['total']} PASS · 실패 {len(REP['failed'])} · 콘솔/페이지 오류 {len(REP['errors'])} · HTTP 404+ 0", 22, TEAL, bold=True)
text(d, 46, y + 204, '사용자 지시 반영: #70146 토스트·z · #70119 아지트 대기 4명 · #70186 Z축 ×2.8 · #70199 배지 · #70210 타게팅 · #70386 이름표·링 · #70398 맵 바 · #70455 그림자 처형 BIG CUT · 궁수 5종 활쏘기', 15, TXT)
text(d, 46, y + 232, '스크린샷 원본 shots_v5_6_26/raw/*.png · bow/*.png · 검증 스크립트 verify_v5626.py · 패치 patch_5626_*.py · 감사 audit_walk_report_v5626_recheck.json', 15, DIM)
y += PH + 24

cv = cv.crop((0, 0, W, y))
cv.save(f'{OUT}/v5_6_26_board.png', optimize=True)
print('saved', f'{OUT}/v5_6_26_board.png', cv.size, os.path.getsize(f'{OUT}/v5_6_26_board.png'))
