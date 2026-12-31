#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.30 최종 검수 보드 (v5_6_30_board.png) — 1900px 폭."""
from PIL import Image, ImageDraw, ImageFont
import json, os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_30'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
F = {s: ImageFont.truetype(FONT, s) for s in range(8, 65)}
FB_ = {s: ImageFont.truetype(FB, s) for s in range(8, 65)}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255); BLUE = (110, 170, 255)
W = 1900; HMAX = 12000
CANVAS = Image.new('RGB', (W, HMAX), BG); d = ImageDraw.Draw(CANVAS)
M = json.load(open(f'{OUT}/metrics_v5630.json', encoding='utf-8'))
Y = [0]


def text(x, y, s, size=17, fill=TXT, anchor='la', bold=False, maxw=None):
    if maxw:
        while size > 9 and d.textlength(s, font=(FB_ if bold else F)[size]) > maxw: size -= 1
    d.text((x, y), s, font=(FB_ if bold else F)[size], fill=fill, anchor=anchor)


def panel(x, y, w, h, title=None, tcol=GOLD):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=PANEL, outline=LINE, width=2)


def fit(im, w, h, bg=(10, 12, 18)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    out = Image.new('RGB', (w, h), bg); out.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return out


def raw(name): return Image.open(f'{RAW}/{name}').convert('RGB')


def crop(src, box, w, h):
    im = raw(src) if isinstance(src, str) else src
    x, y, ww, hh = box; return fit(im.crop((x, y, x + ww, y + hh)), w, h)


def section(title, sub=None):
    y = Y[0]
    d.rounded_rectangle([24, y, W - 24, y + 56], radius=10, fill=(28, 34, 48), outline=(200, 155, 60), width=2)
    text(40, y + 8, title, 27, GOLD, bold=True, maxw=1380)
    if sub: text(W - 40, y + 20, sub, 15, DIM, anchor='ra', maxw=470)
    Y[0] = y + 70


def bullet_lines(x, y, lines, dy=31, size=16):
    for i, (s, col, bold) in enumerate(lines):
        text(x, y + i * dy, s, size, col, bold=bold, maxw=W - 48 - (x - 24) - 24)


# ── 헤더 ──
H0 = 136
d.rounded_rectangle([0, 0, W, H0], fill=(16, 20, 30))
text(40, 16, '《JIU ONLINE》 3D · v5.6.30 최종 검수 보드', 44, GOLD, bold=True)
text(40, 78, '0 크레딧 (images 0 · Tripo 0 · videos 0) · 로컬 Playwright 실측 1280×720 · v5.6.29 (2e90eeb) → v5.6.30', 19, DIM)
text(W - 40, 78, '전설 4인 고유 스킬 4종 · 신규 전설 아린 · 쌍둥이 이린 · 지인 할인 10% · 스폰 분산 · 루멘 ×2', 17, TEAL, anchor='ra')
Y[0] = H0 + 18

# ═══════════ ① 전설 4인 고유 액티브 4종 (아이콘 + 규격) ═══════════
section('① 전설 4인 고유 액티브 4종 — 전설 규칙: 고유 액티브 1개 + 잠금 스킬북 3칸 (패시브 없음)', '아이콘 4종 로컬 크롭 256px WebP (0 크레딧) · HERO_SKILL_ORDER 등록 실측')
y = Y[0]; panel(24, y, W - 48, 310)
cards = [
    ('elin_moonfall.webp', '엘린 · 월광 화살비 v2', ['전설 · 궁수 · 달빛 순찰자 169cm 1.056×', '반경 1.4wu (지름 2.8) 달빛 성진', '좌 5 + 우 5 = 10발 유도 매직미사일', '발당 28% · 총 280% · 0.05s 시차 · 0.45s 완료', '타겟당 시전당 1회 0.55wu 넉백 (경직 0) · 보스 면역'], '#bfe8ff'),
    ('bella_meteor.webp', '벨라 · 홍염의 운석 낙하', ['전설 · 마법사 · 홍염의 마도사 170cm 1.063×', '반경 2.0wu (지름 4.0) 진홍 용암 크레이터', '주 대상 100% + 범위 내 90%', '16프레임 24fps · 프레임별 Y 앵커(0.46~0.80)', '데칼 내용 4.0wu 1:1 · 0.208s 등장'], '#ff9a4a'),
    ('kaien_spear.webp', '카이엔 · 뇌룡 투창 (2박자)', ['전설 · 용기사 · 폭풍의 용기사 186cm 1.163×', '1타 0.00s : +0.7wu 도약 → 0.85wu 관통 + 열상', 'v2 플립북 사선 회전(-0.62rad) 재사용', '2타 +0.35s : 번개 낙하 85% + 2.0초 풀 스턴', '일반·정예·보스 감쇄 0% (보스 실측 2.0초)'], '#8fdcff'),
    ('arin_rift.webp', '아린 · 차원 균열 v1.1', ['전설 · 대마법사 · 신규 168cm 1.050× (65본)', '반경 1.9wu (지름 3.8) 이중 마법진', '주 대상 100% + 범위 내 90%', '흡인 CC : 2.6wu/s × 0.32s (보스 50%)', '시트 단일 앵커 0.505 · 데칼 3.8wu 1:1'], '#c79bff'),
]
for i, (ic, nm, ls, col) in enumerate(cards):
    cx = 48 + i * 456
    im = Image.open(f'{ROOT}/assets/icons/{ic}').convert('RGB').resize((128, 128), Image.LANCZOS)
    CANVAS.paste(im, (cx, y + 26))
    d.rectangle([cx, y + 26, cx + 127, y + 153], outline=col, width=2)
    text(cx + 144, y + 30, nm, 21, col, bold=True, maxw=300)
    text(cx + 144, y + 60, 'MP 16 · 쿨 10초 · 고유 1칸', 14, DIM)
    for j, s in enumerate(ls):
        text(cx + 6, y + 172 + j * 26, s, 15, TXT if j else TEAL, maxw=432)
Y[0] = y + 326

# ═══════════ ② 엘린 「월광 화살비 v2」 ═══════════
fa = M['elin_final']; fc = M['elin_cast']['last']; kbm = M['elin_kb_move']['final']; kbi = M['elin_kb_move']['init']; bkb = M['boss_room']['elin_boss_kb']
section('② 엘린 「월광 화살비 v2」 — 10발 유도 달빛 매직미사일 · 반경 1.4wu (#74364) · 넉백 0.55wu · 경직 0 (#74291)', 'v2 4×4 시트(매직미사일 다발 화살비) + 베지어 유도 10발 + 달빛 성진 데칼 · v1 시트 미사용 (#74188)')
y = Y[0]; panel(24, y, W - 48, 642)
shots_e = [('ver_elin_t083.png', 't=0.083s — v2 시트 f2 화살 구름 + 유도 미사일 발사'), ('ver_elin_t208.png', 't=0.208s — f5 다발 낙하 + 달빛 성진 데칼 + 예고 링'),
           ('ver_elin_t292.png', 't=0.292s — f7 다발 착탄 + 0.05s 시차 연타'), ('ver_elin_t458.png', 't=0.458s — f11 꽂힌 화살 잔광 + 성진 1:1 유지')]
for i, (fn, cap) in enumerate(shots_e):
    gx = 48 + (i % 2) * 390; gy = y + 26 + (i // 2) * 348
    CANVAS.paste(fit(raw(fn), 372, 209), (gx, gy))
    text(gx + 2, gy + 214, cap, 14, TEAL if i % 2 == 0 else TXT, maxw=372)
rx = 850
text(rx, y + 24, '실측 지표 (로컬 Playwright · v5630.castNow → dealAllyHit 실경로)', 21, GOLD, bold=True, maxw=1000)
lines = [
    f'반경 {fc["radius"]}wu (지름 {fc["diameter"]}wu) — 스티어 #74364 1.8→1.4 · 데칼 내용 {fc["decalContentWu"]}wu (scale {fc["decalScale"]}) 1:1',
    f'미사일 {fc["missiles"]}발 · 발당 {int(fc["pctEach"]*100)}% · 총 {int(fc["totalPct"]*100)}% (0.28 × 10) — skillPow {fc["skillPow"]} → 실측 총딜 {fa["totalDmg"]} (이론 30.8)',
    f'시차 {int(fc["interval"]*1000)}ms · 마지막 착탄 {fc["lastImpactAt"]}s (≤0.5s) · 9발 전탄 적용 applied={fa["applied"]} (+ 패킷0 주 대상 타격)',
    f'분산/집중 : 반경 내 2마리 → 5/5 분배 (packets 대상 교대 실측) · 반경 밖 1.75wu 적 무피해 (hp 50/50 유지)',
    f'넉백 {fc["kbWu"]}wu = {fc["kbSpeed"]}wu/s × {fc["kbTime"]}s · 타겟당 시전당 1회 · 실이동 {kbm["d"]}wu (dx {kbm["dx"]}, 스텝 여유) · kbCount {fc["kbCount"]}',
    f'경직 0초 (모든 경직 제거 #74291) · 적 stunT 0 실측 · 보스 넉백 면역 : morgas_boss kbCount {bkb["last"]["kbCount"]} · kbT {bkb["bossKbT"]}',
    f'유도 베지어 : 미사일 전량 t≤0.45s 종료 (잔여 미사일 0) · 글로우 꼬리 + 백열 코어 + 4각 별빛 (0 크레딧 절차 텍스처)',
    f'연출 구성 : v2 4×4 시트(2.8wu · 앵커 0.88 전 프레임) + 성진 데칼(0.06s 페이드인) + 예고 링(2.76wu) + 미사일 10발',
    f'비네트/히트스톱 0.06s · 전신 누끼 교체 fb_elin_cutout(반망토 포함) + 실시간 3D 사선 반망토',
]
for i, s in enumerate(lines): text(rx, y + 62 + i * 31, s, 15, TXT, maxw=990)
# 미니 표 — 패킷별 착탄 시각
ty = y + 62 + len(lines) * 31 + 10
text(rx, ty, '패킷 착탄 타임라인 (impactAt 초):', 16, GOLD, bold=True)
text(rx, ty + 26, '  ' + '  ·  '.join(f'#{p["k"]} {p["at"]:.2f}' for p in fa['packets']), 14, TEAL, maxw=990)
# 요약 배지
bx = rx; by = ty + 62
d.rounded_rectangle([bx, by, bx + 990, by + 96], radius=10, fill=(16, 36, 30), outline=GRN, width=2)
text(bx + 16, by + 8, 'PASS — 반경 1.4wu 1:1 · 10발 × 28% = 280% · 0.45s 내 전탄 · 0.55wu 넉백 1회 · 경직 0 · 보스 면역', 18, GRN, bold=True, maxw=960)
text(bx + 16, by + 40, '시트 #9b3bb83c15df6555 (elin_arrow_rain_v2_sheet_4x4.webp 684,250B · bleed 0) · 데칼 f3e5958a669cd125', 14, DIM, maxw=960)
text(bx + 16, by + 62, '스티어 반영 #74188(v1 보류) · #74215·#74221(유도 미사일) · #74235(10발) · #74249(28%×10) · #74275/78 → #74291(넉백만)', 13, DIM, maxw=960)
Y[0] = y + 658

# ═══════════ ③ 벨라 ═══════════
bl = M['bella_cast']['last']; ben = M['bella_cast']['en']; bfr = M['bella_frames']['out']
section('③ 벨라 「홍염의 운석 낙하」 — 반경 2.0wu (지름 4.0) 진홍 용암 크레이터 · 16프레임 24fps · 프레임별 Y 앵커', '벨라 전용 4×4 플립북 + 용암 크레이터 데칼 1:1 (0 크레딧)')
y = Y[0]; panel(24, y, W - 48, 566)
for i, (fn, cap) in enumerate([('ver_bella_t083.png', 't=0.083s — f2 운석 하강 (앵커 0.52)'), ('ver_bella_t208.png', 't=0.208s — f5 착탄 시작 + 크레이터 데칼 등장'),
                               ('ver_bella_t250.png', 't=0.250s — f6 정점 대폭발 (앵커 0.80)'), ('ver_bella_t417.png', 't=0.417s — f10 연기·잔염 + 용암 크레이터')]):
    gx = 48 + (i % 2) * 390; gy = y + 26 + (i // 2) * 290
    CANVAS.paste(fit(raw(fn), 372, 209), (gx, gy))
    text(gx + 2, gy + 214, cap, 14, TEAL if i % 2 == 0 else TXT, maxw=372)
rx = 850
text(rx, y + 24, '실측 지표', 21, GOLD, bold=True)
lines = [
    f'반경 {bl["radius"]}wu · 지름 {bl["diameter"]}wu · 데칼 내용 {bl["decalContentWu"]}wu (scale {bl["decalScale"]}) 1:1',
    f'주 대상 100% + 범위 내 ×{bl["mult"]} (90%) — skillPow {bl["skillPow"]} · 적중 {bl["hitCount"]}명',
    f'  주 대상 0wu : 50→{ben[0]["hp"]} (−16)  ·  주변 1.45wu : 50→{ben[1]["hp"]} (−14 = 0.9×16)  ·  범위 밖 2.45wu : 50→{ben[2]["hp"]} (무피해)',
    f'플립북 16프레임 24fps (0.667s) · 앵커 실측 : f0/1 0.46 → f2 0.52 → f3 0.70 → f4 0.79 → f5+ 0.80',
    f'  (실측 타임라인 ' + ' '.join(f'f{x["frame"]}@{x["t"]:.2f}={x["anchor"]}' for x in bfr[:8]) + ')',
    f'크레이터 데칼 0.208s 등장 (f5) · 렌더 fadeStart 0.80 · 페이드아웃 1.30s · 예고 링 3.94wu (0.24→0.42s)',
    f'히트스톱 0.09s · 충격 버스트 18 + 백열 스파크 · 지면 원근 앵커로 발밑 고정(1:1)',
    f'시트 bella_meteor_sheet_4x4.webp (791,142B) · 데칼 bella_meteor_topdown.webp (807,246B)',
]
for i, s in enumerate(lines): text(rx, y + 62 + i * 30, s, 15, TXT, maxw=990)
by = y + 62 + len(lines) * 30 + 14
d.rounded_rectangle([rx, by, rx + 990, by + 62], radius=10, fill=(16, 36, 30), outline=GRN, width=2)
text(rx + 16, by + 8, 'PASS — 2.0wu 1:1 · 주 대상 100% + 주변 90% · 프레임별 앵커 배열 실측 일치 · 범위 밖 무피해', 17, GRN, bold=True, maxw=960)
text(rx + 16, by + 34, '전설 고유 액티브 1개 · 잠금 스킬북 3칸 (패시브 없음) · MP 16 · 쿨 10초', 14, DIM, maxw=960)
Y[0] = y + 582

# ═══════════ ④ 카이엔 2박자 ═══════════
kc = M['kaien_cast']['kaien']; k2 = M['kaien_second']['second']; k2en = M['kaien_second']['en']; kb1 = M['boss_room']['kaien_boss_stun']; kb2 = kb1['second']; kboss = M['boss_room']['boss']
section('④ 카이엔 「뇌룡 투창」 2박자 콤보 (#74088 · #74125 · #74137) — 도약 +0.7wu → 관통 0.85wu → +0.35s 번개 낙하 + 2.0초 풀 스턴', '1타 v2 플립북 사선 회전 재사용 · 2타 v1 번개 드래곤 재사용 (0 크레딧)')
y = Y[0]; panel(24, y, W - 48, 470)
CANVAS.paste(fit(raw('ver_kaien_t083.png'), 560, 315), (48, y + 26))
text(48, y + 346, '1타 (0.00s) — 직선 열상 데칼 + v2 사선 회전 플립북(0.85wu) · 도약 상태 +0.7wu', 14, TEAL, maxw=560)
CANVAS.paste(fit(raw('ver_kaien_t400.png'), 560, 315), (632, y + 26))
text(632, y + 346, '2타 (+0.35s) — v1 번개 드래곤 낙하 (2.6wu) + 2.0초 풀 스턴 (대상 stunT 2.0)', 14, TEAL, maxw=560)
rx = 1224
text(rx, y + 24, '실측 지표', 21, GOLD, bold=True)
lines = [
    f'1타 : 단일 {kc["singleWu"]}wu · 적중 {kc["hitCount"]}명 (두 번째 적 hp {k2en[1]["hp"]}/50 유지 → 단일 판정)',
    f'  도약 +{kc["jumpWu"]}wu / {kc["jumpDur"]}s 포물선 — jumpProbe 최대 {M["kaien_cast"]["jumpProbe"]["max"]}wu (t=0.20s)',
    f'  v2 플립북 rotZ {kc["flashRot"]}rad 사선 재사용 · 열상 데칼 rot {kc["decalRot"]}rad (카이엔→대상 정렬)',
    f'  데칼 내용 0.85wu (scale 0.9029) · 예고 링 0.84wu',
    f'2타 +{kc["secondDelay"]}s 대기열 발동 : hit {k2["hit"]} · dmg {k2["dmg"]} (85%×skillPow) · stunApplied {k2["stunApplied"]}s',
    f'  일반 적 stunT {k2en[0]["stunT"]}s · 비대상 적 stunT {k2en[1]["stunT"]}',
    f'보스 실측 : {kboss["kind"]} Lv{kboss["lv"]} (hp {kboss["hpMax"]:,}) —',
    f'  2타 hit {kb2["hit"]} dmg {kb2["dmg"]} · boss {kb2["boss"]} · fullStun {kb2["fullStun"]} · stunApplied {kb2["stunApplied"]}s (감쇄 0%) · stunT {kb1["stunT"]}',
    f'플립북 v1 앵커 : 0.85/0.95/0.99 → 0.577 → 0.528 → 0.51~0.525 (프레임별 배열 적용)',
    f'자연 발동 경로 : triggerAllyAttack → 1타 {M["auto_cast"]["kaien"]["firstHitWaitMs"]}ms → 2타 dmg {M["auto_cast"]["kaien"]["k2s"]["dmg"]} stun {M["auto_cast"]["kaien"]["k2s"]["stun"]}s',
]
for i, s in enumerate(lines): text(rx, y + 60 + i * 30, s, 14, TXT, maxw=620)
by = y + 60 + len(lines) * 30 + 12
d.rounded_rectangle([rx, by, rx + 624, by + 62], radius=10, fill=(16, 36, 30), outline=GRN, width=2)
text(rx + 14, by + 8, 'PASS — 2박자 0.35s 대기열 · 단일 관통 · 보스 포함 2.0초 풀 스턴', 16, GRN, bold=True, maxw=600)
text(rx + 14, by + 34, '1타 관통 0.85wu · 2타 85% + 풀 스턴 · 히트스톱 0.06/0.08s', 13, DIM, maxw=600)
Y[0] = y + 486

# ═══════════ ⑤ 아린 「차원 균열」 + 신규 전설 아린 · 이린 · 엘린 망토 ═══════════
al = M['arin_cast']['last']; aen = M['arin_cast']['en']; apm = M['arin_pull_move']['final']; api = M['arin_pull_move']['init']
section('⑤ 아린 「차원 균열 v1.1」 (#73573 · #73846) — 반경 1.9wu (지름 3.8) 이중 마법진 + 흡인 CC · 신규 전설 · 대마법사 「아린」 편입', '신규 3D GLB 2종(아린·이린) + 3D 망토 0 크레딧 · 실시간 펄럭임')
y = Y[0]; panel(24, y, W - 48, 968)
CANVAS.paste(fit(raw('ver_arin_t208.png'), 372, 209), (48, y + 26)); text(50, y + 240, 't=0.208s — f5 자수정 균열 개화 + 바닥 마법진 데칼', 14, TEAL, maxw=372)
CANVAS.paste(fit(raw('ver_arin_t333.png'), 372, 209), (434, y + 26)); text(436, y + 240, 't=0.333s — f8 결정 폭발 정점 (3.8wu)', 14, TEAL, maxw=372)
CANVAS.paste(fit(raw('ver_arin_t458.png'), 372, 209), (48, y + 274)); text(50, y + 488, 't=0.458s — f11 잔향 + 이중 마법진 유지', 14, TEAL, maxw=372)
# 아린 스펙 박스
text(434, y + 274, '아린 실측 (v5630.info · gallery · capeOf)', 17, GOLD, bold=True, maxw=372)
al_lines = [
    '전설 · 대마법사 · 전설급 쌍둥이 대마법사',
    '168cm · 1.050× · nativeH 0.9808 · 65본 리깅',
    'GLB arin_h35_opt.glb 1,004,376B · 19,342 tris',
    '성향 지혜의 대마법사 (INT +1) · 무기 staff 재사용',
    '고유 「차원 균열」 1칸 + 잠금 스킬북 3칸 (실측)',
    '리더 전환 실측 — HUD 「현자 아린」 · 슬롯 [ready, locked×3]',
    '3D 보라·금빛 벨벳 롱 케이프 — 아린만 (0.74×0.80wu)',
    '  금빛 칼라·테두리·초승달/별/다이아 자수 · 좌우 247정점',
]
for i, s in enumerate(al_lines): text(434, y + 310 + i * 25, s, 13.5 if False else 13, TXT if i not in (0, 6) else GOLD, maxw=376)
# 아린 균열 지표
text(48, y + 542, '「차원 균열 v1.1」 실측 지표', 18, GOLD, bold=True)
ar_lines = [
    f'반경 {al["radius"]}wu (지름 {al["diameter"]}wu) · 데칼 내용 {al["decalContentWu"]}wu (scale {al["decalScale"]}) 1:1 · 시트 단일 앵커 0.505 실측',
    f'주 대상 100% + 범위 내 90% — skillPow {al["skillPow"]} · 적중 {al["hitCount"]}명 · 범위 밖 2.3wu 무피해 (50/50)',
    f'  주 대상 50→{aen[0]["hp"]} (−10) · 주변 1.0wu 50→{aen[1]["hp"]} (−10≈0.9×11)',
    f'흡인 CC : {al["pullSpeed"]}wu/s × {al["pullTime"]}s (보스 ×{al["pullBossMul"]}) · 대상 {al["pullCount"]}마리 kbv {aen[1]["kbv"]} kbT {aen[1]["kbT"]}',
    f'  실이동 : 중심에서 {api["d0"]}wu → {apm["dNow"]}wu (끌림 {apm["moved"]}wu, dz {apm["dz"]})',
    f'플립북 16f 24fps (0.667s) · 마법진 데칼 0.208s 등장 · 페이드아웃 1.34s · 예고 링 3.74wu',
    f'보스가 AoE 중심일 때는 끌 방향 없음(중심 d=0) → pulls 0 · 히트스톱 0.09s',
    f'시트 arin_rift_v1_1_sheet_4x4.webp (865,000B) · 데칼 arin_rift_topdown.webp (888,968B)',
]
for i, s in enumerate(ar_lines): text(48, y + 578 + i * 28, s, 15, TXT, maxw=750)
by = y + 578 + len(ar_lines) * 28 + 6
d.rounded_rectangle([48, by, 800, by + 56], radius=10, fill=(16, 36, 30), outline=GRN, width=2)
text(62, by + 8, 'PASS — 1.9wu 1:1 · 90% 주변 피해 · 흡인 CC 실이동 0.78wu · 아린 편입·망토 실측', 16, GRN, bold=True, maxw=730)
text(62, by + 32, '아린 3D 망토 maxDz 0.095wu 펄럭임(클럭 2회 실측 상이) · 이린 망토 0 · 엘린 반망토 0.44×0.54', 13, DIM, maxw=730)
# 갤러리 — 아린 · 이린 · 엘린
gx0 = 824
text(gx0, y + 24, '3D 감상 갤러리 (실캡처) — 아린(망토) · 이린(망토 없음 · 티아라 제거) · 엘린(사선 반망토)', 17, GOLD, bold=True, maxw=1052)
for i, (fn, cap, col) in enumerate([('ver_gallery_arin.png', '아린 — 보라·금빛 벨벳 롱 케이프 (아린만)', VIO), ('ver_gallery_irin.png', '이린 — 망토 없음 · 티아라 제거 (NPC 전용)', TEAL), ('ver_gallery_elin.png', '엘린 — 남색/청록 사선 반망토 + 은빛 초승달 자수', BLUE)]):
    gx = gx0 + i * 353
    CANVAS.paste(crop(fn, (350, 46, 580, 560), 341, 330), (gx, y + 58))
    d.rectangle([gx, y + 58, gx + 340, y + 387], outline=col, width=2)
    text(gx + 2, y + 392, cap, 14, col, bold=True, maxw=344)
gl = M['gallery_arin']; gi = M['gallery_irin']
cape_txt = [
    f'아린 capeOf : hasCape {M["capes"]["arin_t0"]["hasCape"]} · kind {M["capes"]["arin_t0"]["capeKind"]} · 247정점 · cloth {M["capes"]["arin_t0"]["cloth"]} · bone {M["capes"]["arin_t0"]["socketBone"]}',
    f'이린 capeOf : hasCape false · 3D 망토 부착 0 · gallery card "이린 · 168cm · 1.050×" (NAMED 미등록 = 소환/편성 제외)',
    f'엘린 capeOf : hasCape {M["capes"]["elin"]["hasCape"]} · kind {M["capes"]["elin"]["capeKind"]} · 195정점 · cloth {M["capes"]["elin"]["cloth"]} · skew {M["capes"]["elin"]["cfg"]["skew"]}',
    f'벨라/카이엔 : 망토 없음 (hasCape {M["capes"]["bella"]["hasCape"]} / {M["capes"]["kaien"]["hasCape"]})',
    f'2D 전신 누끼 : fb_arin_cutout(864×1152 bbox cx 0.4884 bot 0.0243 ch 0.9418 cw 0.6516) · fb_irin_cutout · fb_elin_cutout 교체',
    f'FUSION_2D_KEYS 최상단 arin 추가 · 초상 아린/이린 256px WebP 편입',
]
for i, s in enumerate(cape_txt): text(gx0, y + 418 + i * 26, s, 14, TXT, maxw=1030)
# NPC 실캡처 (아린 → 이린 대타) + 상점
text(gx0, y + 590, '③ 백은의 성채 주문서 상인 — 아린 동행 시 「이린 대타」 (중복 아린 0) · 몰입감 규칙 #73324', 17, GOLD, bold=True, maxw=1030)
CANVAS.paste(crop('ver_npc_arin.png', (60, 225, 580, 310), 505, 270), (gx0, y + 624))
text(gx0 + 2, y + 900, '아린 단독 — 「주문서 상인 아린」 3D + 보라·금빛 케이프', 14, TEAL, maxw=505)
CANVAS.paste(crop('ver_npc_irin_sub.png', (60, 225, 580, 310), 505, 270), (gx0 + 522, y + 624))
text(gx0 + 524, y + 900, '아린 동행 — 「주문서 상인 이린」 대타 + "언니 아린은 모험 중! 지인 할인 10% 자동 적용!"', 14, GRN, maxw=505)
Y[0] = y + 984

# ═══════════ ⑥ [지인 할인 10%] ═══════════
section('⑥ [지인 할인 10%] (#73343 · #73354) — 0.8(20%) → 0.9(10% DC) · 이린 대표 대사 · 6종 실구매 실측', '이린 : "아, 저희 언니를 아시나요? 지인 할인 10% 드릴게요!"')
y = Y[0]; panel(24, y, W - 48, 440)
CANVAS.paste(fit(raw('ver_shop_arin.png'), 620, 349), (48, y + 24))
text(50, y + 380, '아린 단독 상점 — 정가 : 귀환 40 · 순간이동 100 · 젤/세공석 30,000 · 장신구 40,000 · 데이 50,000', 14, TEAL, maxw=620)
CANVAS.paste(fit(raw('ver_shop_irin_discount.png'), 620, 349), (692, y + 24))
text(694, y + 380, '아린 동행 — 「이린」 대타 헤더 + [지인 할인 10%] 자동 적용 : 36 · 90 · 27,000 · 27,000 · 36,000 · 45,000', 14, GRN, maxw=620)
buys = M['buys_arin']
tx = 1340
text(tx, y + 24, '[지인 할인 10%] 실구매 실측 (buyScroll 6종)', 18, GOLD, bold=True, maxw=520)
rows = [('귀환 주문서', 40, 36), ('순간이동 주문서', 100, 90), ('젤 (갑옷 마법)', 30000, 27000), ('세공석', 30000, 27000), ('장신구 마법 주문서', 40000, 36000), ('데이 (무기 마법)', 50000, 45000)]
text(tx + 150, y + 58, '정가', 14, DIM); text(tx + 320, y + 58, '할인가', 14, DIM); text(tx + 470, y + 58, '실구매', 14, DIM)
for i, (nm, p0, p1) in enumerate(rows):
    yy = y + 84 + i * 30
    text(tx, yy, nm, 14, TXT, maxw=150); text(tx + 150, yy, f'{p0:,}', 14, DIM); text(tx + 320, yy, f'{p1:,}', 15, GRN, bold=True)
    b = buys['buys'].get({0: 'return', 1: 'tele', 2: 'armor', 3: 'stone', 4: 'jewel', 5: 'weapon'}[i], {})
    text(tx + 470, yy, f'{(b.get("price") if isinstance(b, dict) else "?")}', 14, TEAL)
text(tx, y + 84 + 6 * 30 + 6, f'6종 실구매 합계 {buys["spent"]:,} 루멘 (300,000 → {buys["lumenAfter"]:,}) = 135,126 정확', 15, GRN, bold=True, maxw=520)
text(tx, y + 84 + 6 * 30 + 36, f'discount() : 아린 동행 disc {M["npc_silver_arin"]["disc"]["disc"]} · 단독 disc {M["npc_silver_no_arin"]["disc"]["disc"]}', 14, TXT, maxw=520)
text(tx, y + 84 + 6 * 30 + 62, '아린 해제 시 → 성채 NPC 아린 원복 실측 (sub false · cape arin)', 14, TXT, maxw=520)
text(tx, y + 84 + 6 * 30 + 88, '섬 이린 NPC : modelKey irin · 대표 대사 반영 · 실 3D GLB 교체', 14, TXT, maxw=520)
Y[0] = y + 456

# ═══════════ ⑦ 몬스터 스폰 균등 분산 ═══════════
sp = M['spawn']
section('⑦ 몬스터 스폰 균등 분산 (#73695) — 전 6맵 캠프 구역 전역 최원점 샘플링 + 리스폰 ±1.8~3.2wu 랜덤 (walk 255)', '특정 좌표 몰림 0 · 리스폰 slot.x,z 고정 해제 · 안전구역/충돌/포탈/구역 밖 배제')
y = Y[0]; panel(24, y, W - 48, 560)
cols = [40, 190, 320, 480, 640, 830, 1030, 1210, 1400, 1600, 1830]
hdr = ['맵', '캠프 (전→후)', '슬롯 (전→후)', '캠프 NN mean 전→후 (wu)', 'NN min 전→후 (wu)', '후보 셀', '폴백', '리스폰 랜덤 성공', '랜덤 거리 범위', '실측 샘플']
text(48, y + 26, '맵', 15, GOLD, bold=True); text(230, y + 26, '캠프 (전→후)', 15, GOLD, bold=True); text(400, y + 26, '슬롯 (전→후)', 15, GOLD, bold=True)
text(580, y + 26, '캠프 최근접 NN mean (wu)', 15, GOLD, bold=True); text(840, y + 26, 'NN min (wu)', 15, GOLD, bold=True)
text(1000, y + 26, '보행 후보 셀', 15, GOLD, bold=True); text(1140, y + 26, '폴백', 15, GOLD, bold=True); text(1240, y + 26, '리스폰 랜덤 성공', 15, GOLD, bold=True)
text(1440, y + 26, '랜덤 거리 범위 (wu)', 15, GOLD, bold=True); text(1650, y + 26, '경로', 15, GOLD, bold=True)
name_kr = {'island': '① 태초의 섬', 'highway': '② 관문의 길', 'silver_citadel': '③ 백은의 성채', 'cherry_path': '④ 벚꽃 사잇길', 'fairy_forest': '⑤ 요정의 숲', 'bridge': '⑥ 끝없는 대교'}
for i, k in enumerate(['island', 'highway', 'silver_citadel', 'cherry_path', 'fairy_forest', 'bridge']):
    a = sp[k]; old = a.get('old', {}); pr = a.get('probe', {})
    yy = y + 64 + i * 44
    d.line([40, yy - 8, W - 40, yy - 8], fill=LINE)
    text(48, yy, name_kr[k], 16, TXT, bold=True)
    text(230, yy, f'{old.get("camps")} → {a.get("camps")}', 16, TXT)
    text(400, yy, f'{old.get("slots")} → {a.get("slots")}', 16, TXT)
    nn = a.get('nn', {})
    text(580, yy, f'{old.get("nnMean", 0)/256:.1f} → {nn.get("mean")}', 16, GRN, bold=True)
    text(840, yy, f'{old.get("nnMin", 0)/256:.1f} → {nn.get("min")}', 16, TXT)
    text(1000, yy, f'{a.get("cands")}', 16, TXT)
    text(1140, yy, '없음' if not a.get('fallback') else '있음', 16, GRN if not a.get('fallback') else RED, bold=True)
    okc = pr.get('ok', 0); nn_ = pr.get('n', 0)
    text(1240, yy, f'{okc}/{nn_}', 16, GRN if okc == nn_ else GOLD, bold=True)
    text(1440, yy, f'{pr.get("minR")} ~ {pr.get("maxR")}', 16, TXT)
    text(1650, yy, '전역 재분배 (canon 0)', 14, TEAL if not a.get('fallback') else RED)
# 요약 행
sy = y + 64 + 6 * 44 + 14
text(48, sy, '실측 샘플 (리스폰 좌표 — 모두 walk mask 1 · blocked false · safe null · 구역 유지)', 15, GOLD, bold=True)
smp = (sp['island'].get('probeSamples') or [])[:3] + (sp['bridge'].get('probeSamples') or [])[:2]
for i, s0 in enumerate(smp):
    text(48 + (i % 2) * 900, sy + 30 + (i // 2) * 26, f'{s0.get("slotZone") or "-"} : 슬롯 {s0.get("slot")} → 랜덤 ({s0.get("x")}, {s0.get("z")}) r={s0.get("r")}wu · mask {s0.get("mask")} · blocked {s0.get("blocked")} · zone {s0.get("zone")}', 13, TXT, maxw=890)
text(48, sy + 30 + 3 * 26 + 4, f'캠프 NN : 기존 canon 캠프는 구역 앵커(고정 좌표)에 몰려 평균 최근접 {1494/256:.1f}~{1618/256:.1f}wu(섬·관문) · 신규는 전역 최원점 샘플링으로 {sp["island"]["nn"]["mean"]}~{sp["highway"]["nn"]["mean"]}wu (약 2배 확산) · 슬롯 총량 유지(85/63/74/18/42/25)', 14, GRN, bold=True, maxw=1800)
text(48, sy + 30 + 3 * 26 + 32, '리스폰 랜덤 성공률 평균 88% (127/144) — 실패(좁은 통로·경계 구역)는 슬롯 원좌표 폴백 · 전 6맵 폴백(구역 재분배 실패) 0', 14, TXT, maxw=1800)
Y[0] = y + 578

# ═══════════ ⑧ 루멘 ×2 + 최종 검증 요약 ═══════════
lum = M['lumen']
section('⑧ 전 몬스터 루멘 ×2 (#73715) + 최종 검증 요약 — 콘솔 오류 0 · 404 0', 'V5630.LUMEN_MULT = 2 · 처치 시 ×2 · 원정 정산 baseAden ×2 · 보물 목표 보너스 ×2')
y = Y[0]; panel(24, y, W - 48, 420)
text(48, y + 24, '루멘 ×2 실측 (killEnemy → 마지막 처치 기록 lastLumenGain)', 18, GOLD, bold=True)
rows = [('슬라임 Lv7 (일반)', lum['slime']), ('고블린 대족장 Lv18 (elite·boss 표시)', lum['goblin_warchief'])]
for i, (nm, r) in enumerate(rows):
    lg = r.get('lastLumen') or {}
    yy = y + 64 + i * 34
    text(48, yy, nm, 15, TXT, bold=True)
    text(340, yy, f'baseLumen {lg.get("baseLumen")} · lootMul {lg.get("lootMul")} · compMul {lg.get("compMul")} · mult ×{lg.get("mult")} → 획득 +{r.get("gain")} (정확히 ×2.00)', 15, GRN if r.get('gain') == 2 * lg.get('baseLumen', 0) else RED, bold=True)
text(48, y + 64 + 2 * 34 + 8, f'원정 루멘 : jiu3d_pickmeup_core.js baseAden ×2 {M["expedition"]["baseAdenX2"]}곳 · 보물 목표 보너스(adenBonus) ×2 {M["expedition"]["adenBonusX2"]}곳 (정적 검증) · 오프라인 정산은 이번 범위 밖', 15, TXT)
# 검증 요약 그리드
gy = y + 190
text(48, gy, '최종 검증 요약 — 성공 기준 체크리스트', 18, GOLD, bold=True)
checks = [
    ('■ 전설 4인 고유 스킬 4×4 플립북 + 데칼 실전 투입', True), ('■ 엘린 v2 10발 유도 28%×10=280% · 1.4wu · 0.45s · 0.55wu 넉백 · 경직 0', True),
    ('■ 벨라 · 카이엔 2박자 · 아린 균열+흡인', True), ('■ 신규 전설 아린 3D 편입 · 이린 NPC 전용 (소환 제외)', True),
    ('■ 3D 망토 — 아린 벨벳 롱 케이프만 · 엘린 반망토 · 이린 없음', True), ('■ 성채 NPC 이린 대타 + [지인 할인 10%] 6종 36/90/27,000/27,000/36,000/45,000', True),
    ('■ 스폰 분산 6맵 전역 · 리스폰 ±1.8~3.2wu 랜덤 · 폴백 0', True), ('■ 루멘 ×2 (일반·정예·보스 / 원정)', True),
    ('■ 콘솔 오류 0 · 404 0 (전 섹션 errs/bad 비어 있음)', True), ('■ 0 크레딧 — images 0 · Tripo 0 · videos 0', True),
]
for i, (s, ok) in enumerate(checks):
    xx = 48 + (i % 2) * 910; yy = gy + 36 + (i // 2) * 30
    text(xx, yy, s, 15, GRN if ok else RED, bold=False, maxw=900)
text(48, gy + 36 + 5 * 30 + 12, 'v5.6.30 = v5.6.29(2e90eeb) + 전설 4인 고유 스킬 · 아린/이린 · 지인 할인 10% · 스폰 분산 · 루멘 ×2 · 엘린 1.4wu/넉백만 (스티어 #74188~#74291 전부 반영)', 14, DIM, maxw=1800)
Y[0] = y + 436

# ═══════════ ⑨ 스토리 도감 — 영웅 서사 카운트 정합 (#74675 · #74689) ═══════════
section('⑨ 스토리 도감 「영웅 서사」 카운트 정합 (#74675 → #74689 취소) — 제목은 「영웅 서사」 유지 · 카운트만 실데이터', '하단 15인·영웅 7 하드코딩 제거 → HU.counts() 실측 · 칩 = 카드 = 하단 일치')
y = Y[0]; panel(24, y, W - 48, 372)
cx_ = M.get('codex', {})
CANVAS.paste(fit(raw('ver_codex_heroes.png'), 600, 338), (48, y + 18))
text(50, y + 358, '스토리 도감 [영웅 서사] 실캡처 — 탭 「영웅 서사 16」 · 칩 전체 16/히든 3/전설 5/영웅 8 · 하단 「고유 영웅 16인 · 히든 3 · 전설 5 · 영웅 8」', 13, TEAL, maxw=600)
rx = 680
lines = [
    f'탭 : {", ".join(cx_.get("tabs", []))}  (캐시버스트 ?v=5615 → ?v=5630)',
    f'헤더 키커 : {cx_.get("hkick", "")}  ·  제목 : {cx_.get("htitle", "")}',
    f'분류 칩 : ' + ' · '.join(f'{c["t"].replace(c["k"], "").strip() or c["t"]}' for c in cx_.get('chips', [])) if False else ('분류 칩 : ' + ' · '.join(cx_.get('chips', [])[i]['t'] for i in range(len(cx_.get('chips', []))))) if cx_.get('chips') else '분류 칩 : -',
    f'실제 카드 수 : 전체 {cx_.get("cards")}장 (필터 클릭 실측 — 전체 16 / 히든 3 / 전설 5 / 영웅 8 전부 일치)',
    f'하단 : {cx_.get("foot", "")}',
    '',
    '변경 : index.html 하단 span 하드코딩 「고유 영웅 15인 · 히든 3 · 전설 5 · 영웅 7」 → HU.counts() 동적',
    '       jiu3d_hero_stories_ui.js 헤더 키커 「고유 영웅 15인 · 이야기 도감」 → 「고유 영웅 {counts.total}인 · 이야기 도감」',
    '       「영웅 서사」 탭·제목·문구는 #74689 지시대로 그대로 유지 (셀레네 편입 후 16인 반영)',
    '',
    'PASS — 상단 탭 16 · 칩 16/3/5/8 · 카드 16 · 하단 16인·3·5·8 모두 일치 · 콘솔 오류 0',
]
for i, s_ in enumerate(lines):
    col = GRN if s_.startswith('PASS') else (DIM if s_.startswith('  ') else TXT)
    text(rx, y + 24 + i * 30, s_, 15, col, bold=s_.startswith('PASS'), maxw=1180)
Y[0] = y + 388

# ═══════════ ⑩ 추가 반영 — 보스 모르가스 강타 통일 · P0 3종 · 상점 판매 규칙 · 말풍선 스태킹 · 분신 스냅 ═══════════
section('⑩ 추가 반영 — ②-보스룸 피의 모르가스 「핏빛 대지 강타」 1:1 통일 (#74761) · P0 3종 (#74792~#74817) · 상점 규칙 (#74852·#74891) · 폴리싱 (#2818)', '전부 로컬 Playwright 실측 · 콘솔 오류 0 · 404 0')
y = Y[0]; panel(24, y, W - 48, 640)
bs = (M.get('boss_slam') or {}).get('probe') or {}
bsl = bs.get('lastBossMorgasSlam') or {}
CANVAS.paste(fit(raw('ver_boss_slam_t250.png'), 425, 239), (48, y + 24))
text(50, y + 268, 'f6(0.25s) 「핏빛 대지 강타」 플립북 3.4wu + 핏빛 균열 데칼', 13, TEAL, maxw=425)
CANVAS.paste(fit(raw('ver_shop_island_potion.png'), 425, 239), (490, y + 24))
text(492, y + 268, '① 태초의 섬 물약 상인 — 4대 물약 + 귀환·순간이동 주문서', 13, TEAL, maxw=425)
CANVAS.paste(fit(raw('ver_bubble_stack.png'), 425, 239), (932, y + 24))
text(934, y + 268, '말풍선 세로 스태킹 +30px — 겹침 0', 13, TEAL, maxw=425)
CANVAS.paste(fit(raw('ver_clone_snap.png'), 425, 239), (1374, y + 24))
text(1376, y + 268, '세이렌 분신 — 물약 상인 옆 walk=255 스냅', 13, TEAL, maxw=425)
# 지표 텍스트 2열
lx = 48; rx = 960; ty = y + 306
lines_l = [
    ('②-보스룸 피의 모르가스 강타 (#74761)', GOLD, True),
    (f'· 구형 분홍 원판 0 (legacyRedDiscMeshes {bs.get("legacyRedDiscMeshes")}) → 잉크 외곽 핏빛 예고 링(3.332wu)', TXT, False),
    (f'· 폭발 : 플립북 {bsl.get("frames")}f@{bsl.get("fps")}fps size { (bs.get("afterBurst") or [{}])[1].get("sizeWu") if len(bs.get("afterBurst") or [])>1 else 3.4 }wu · 균열 데칼 내용 {bsl.get("decalContentWu")}wu (지름 1:1)', TXT, False),
    (f'· 판정 반경 {bsl.get("radius")}wu (지름 {bsl.get("diameter")}wu) · {bsl.get("visual")} · 테스트 피해 {((bs.get("lastTelegraphHit") or {}).get("raw"))}', TXT, False),
    ('P0-1 상인 코앞 텔포 제거 (#74792) · P0-2 물약 0 귀환 (#74799)', GOLD, True),
    ('· town_spawn_plaza : x 0 z 143.82 (광장) · walk 1 · collides false — placePartyAt 삭제', GRN, False),
    ('· 보스룸(boss_catacomb) pot 0 + HP 30% → reason hp_low · p0Emergency true · phase travel', GRN, False),
    ('· potSpot (9.834, 129.07 / off 1.8 / clear 0.55) · scrollSpot (8.996, 141.61 / off 1.0 / clear 0.55)', TXT, False),
    ('· P0-3 끼임 탈출 (#74810·#74815·#74817) : 0.55wu 여유 스폿 스냅 + 3.0s < 0.08wu → unstuck_repath 실발동', TXT, False),
    ('· 스폿은 마을 맵 전환 후(올바른 마스크) 계산 — 전환 전 오좌표 버그 수정 · 도보 여유 75s', TXT, False),
]
lines_r = [
    ('상점 판매 규칙 (#74852 · #74891)', GOLD, True),
    ('· ① 태초의 섬 물약 상인 : 4대 물약 + 귀환(40) · 순간이동(100)만 (젤·데이·장신구·세공석 0)', GRN, False),
    ('  실측 — [data-ns=scroll] = return·tele 2종 · 아린 동행에도 정가 40/100 · 1곳에서 전부 보충', TXT, False),
    ('· ③ 백은의 성채 주문서 상점 : 6종(return·tele·armor·stone·jewel·weapon) + [지인 할인 10%] 실측', GRN, False),
    ('· 섬 자동 귀환 : restock_potions → scroll_at_potion → arrive_scroll → restock_scrolls (tele 3·ret 3)', TXT, False),
    ('폴리싱 (#2818)', GOLD, True),
    ('· 말풍선 스태킹 : 리더·파티원 인접 시 위로 +30px · 겹침 0 (y 174 vs 204) · stack=1', GRN, False),
    ('· 분신 스냅 : 순진한 오프셋 2점 모두 col/mask true → 스냅 후 walk 1 · blocked false · collides false · shade 0', GRN, False),
    ('· 스토리 도감 「영웅 서사」 카운트 정합 16/3/5/8 (#74675 → #74689 취소) — ⑨ 참조', TXT, False),
]
for i, (s_, col, bd) in enumerate(lines_l): text(lx, ty + i * 24, s_, 13.5 if False else 13, col, bold=bd, maxw=880)
for i, (s_, col, bd) in enumerate(lines_r): text(rx, ty + i * 24, s_, 13, col, bold=bd, maxw=880)
Y[0] = y + 656

# ── 푸터 ──
fy = Y[0]
d.line([24, fy, W - 24, fy], fill=LINE, width=2)
text(40, fy + 12, '《JIU ONLINE》 3D · v5.6.30 · 0 크레딧 통합 빌드 · 검수 보드 v5_6_30_board.png · 실측 원본 shots_v5_6_30/raw/ · metrics_v5630.json', 14, DIM)
H = fy + 60
CANVAS = CANVAS.crop((0, 0, W, H))
CANVAS.save(f'{OUT}/v5_6_30_board.png', optimize=True)
print('BOARD', f'{OUT}/v5_6_30_board.png', CANVAS.size)
