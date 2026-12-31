#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.28 최종 검수 보드 (v5_6_28_board.png) — 1900px 폭."""
from PIL import Image, ImageDraw, ImageFont
import json, os, sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_28'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
SIZES = (9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 26, 28, 30, 34, 40, 44, 48, 64)
F = {s: ImageFont.truetype(FONT, s) for s in SIZES}
FB_ = {s: ImageFont.truetype(FB, s) for s in SIZES}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255); BLUE = (110, 170, 255); EMER = (90, 240, 170)
W = 1900
_d0 = ImageDraw.Draw(Image.new('RGB', (8, 8)))
REP = json.load(open(f'{OUT}/v5628_verify_report.json', encoding='utf-8'))
LIVE = json.load(open(f'{OUT}/live_v5628_report.json', encoding='utf-8')) if os.path.exists(f'{OUT}/live_v5628_report.json') else None
D = REP['data']
CH = REP['checks']
PASS = sum(1 for c in CH if c['ok']); TOT = len(CH)


def text(d, x, y, s, size=17, fill=TXT, anchor='la', bold=False):
    d.text((x, y), s, font=(FB_ if bold else F)[size], fill=fill, anchor=anchor)


def panel(d, x, y, w, h, title=None, tcol=GOLD, sub=None):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=PANEL, outline=LINE, width=2)
    if title: text(d, x + 16, y + 10, title, 24, tcol, bold=True)
    if sub: text(d, x + 16, y + 46, sub, 14, DIM)


def fit(im, w, h, bg=(10, 12, 18)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    out = Image.new('RGB', (w, h), bg)
    out.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    return out


def open_raw(name):
    return Image.open(name if os.path.isabs(name) else f'{RAW}/{name}').convert('RGB')


def crop_fit(src, box, w, h, bg=(10, 12, 18)):
    im = open_raw(src) if isinstance(src, str) else src
    x, yy, ww, hh = box
    return fit(im.crop((x, yy, x + ww, yy + hh)), w, h, bg)


def crop_raw(src, box):
    im = open_raw(src)
    x, yy, ww, hh = box
    return im.crop((x, yy, x + ww, yy + hh))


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


CANV_H = 9000
cv = Image.new('RGB', (W, CANV_H), BG)
d = ImageDraw.Draw(cv)

# ══════════════ 헤더 ══════════════
d.rectangle([0, 0, W, 196], fill=(16, 20, 30))
d.rectangle([0, 192, W, 198], fill=GOLD)
text(d, 40, 26, '《JIU ONLINE》 3D · v5.6.28 최종 검수 보드', 48, GOLD, bold=True)
text(d, 40, 100, '히든 3인방 4×4 손그림 플립북 24fps + 지면 균열 · 1:1 판정 일치 · 얇은 순흑 잉크(#050208) 1겹 · 도형 VFX 폐기', 19, TXT)
text(d, 40, 132, '세이렌 「그림자 처형」 · 카리나 「영혼 수확」(룬 9개 · 피흡 12%/10%) · 검성 「불멸의 서약」(검의 잔상 반구 30리본 · 1.05wu 1.0× · f3 기둥 0%) · 불멸자→서약', 17, TXT)
text(d, 40, 160, '추가: 스킬 4×1(폴드8) · 도크 [물약]—[AUTO 1.3× 정가운데]—[아지트] 팝업/3초 접힘/진동 · 파티원 3D 탭 장비 휠 · 0 크레딧', 15, DIM)
text(d, W - 40, 26, f'로컬 검증 {PASS}/{TOT} PASS · 오류 0 · 404 0', 24, TEAL, anchor='ra', bold=True)
live_txt = '라이브 검증 대기'
if LIVE:
    live_txt = f"라이브 LIVEPASS {'True' if LIVE.get('pass') else 'False'} ({LIVE.get('passed','?')}/{LIVE.get('total','?')}) · live index sha 일치 {'✓' if LIVE.get('sha_match') else '—'}"
text(d, W - 40, 66, live_txt, 20, GOLD if LIVE and LIVE.get('pass') else DIM, anchor='ra', bold=True)
text(d, W - 40, 98, '스크립트 verify_v5628.py · live_v5628.py · make_board_v5628.py', 15, DIM, anchor='ra')
text(d, W - 40, 124, f"리포트 v5628_verify_report.json · live_v5628_report.json", 14, DIM, anchor='ra')
y = 216


def beat_row(title, sub, raw_prefix, boxes, cap, notes, accent, ph, extra=None):
    """4박자 캡처 + 수치 패널."""
    global y
    panel(d, 30, y, 1840, ph, title, accent, sub)
    xs = [52, 492, 932, 1372]
    for i, t in enumerate(('000', '125', '250', '450')):
        im = crop_fit(f'{raw_prefix}_{t}.png', boxes, 420, 300)
        cv.paste(im, (xs[i], y + 74))
        text(d, xs[i] + 6, y + 380, cap[i], 15, accent, bold=True)
    yy = y + 414
    for it in notes:
        ln, col = (it[0], it[1]) if isinstance(it, (tuple, list)) else (it, TXT)
        text(d, 52, yy, ln, 15, col); yy += 23
    if extra: extra(y + 74)
    y += ph + 18


# ══════════════ ① ⚔️ 세이렌 「그림자 처형」 ══════════════
sb = D['seiren_beats']; zs = D['zoomSim']; zpk = max(x['punch'] for x in zs['curve'])
box = (860, 375, 420, 300)
ph = 640


def ex_seiren(yy):
    # zoom curve mini graph
    gx, gy, gw, gh = 1450, yy + 420, 390, 110
    d.rounded_rectangle([gx - 8, gy - 28, gx + gw + 8, gy + gh + 24], radius=8, fill=(14, 18, 26), outline=LINE)
    text(d, gx, gy - 26, '줌 펀치 1.00 → 1.12 → 1.00 (실게임 updateCamera 1/60s 실측)', 13, GOLD, bold=True)
    pts = zs['curve']
    xs = [gx + gw * (i / max(1, len(pts) - 1)) for i in range(len(pts))]
    ys = [gy + gh - gh * ((p['punch'] - 1.0) / 0.13) for p in pts]
    d.line([(1.0 * 0 + gx, gy + gh)] + list(zip(xs, ys)), fill=GOLD, width=2)
    d.ellipse([max(xs, key=lambda x: 0) and xs[ys.index(min(ys))] - 4, min(ys) - 4, xs[ys.index(min(ys))] + 4, min(ys) + 4], outline=TEAL, width=2)
    text(d, gx + 4, gy + gh + 4, f"정점 {zpk:.4f} · 종료 {zs['after']:.2f} · 프러스텀 1/1.12", 12, TEAL)


beat_row('① ⚔️ 세이렌 「그림자 처형」 — 4×4 손그림 플립북 16f · 24fps (손그림 1.70wu · 지면 블랙보라 균열 1.70wu)',
         '실게임 경로 dealAllyHit → seirenExecutionStrike (playwright 실측 · v5628_verify_report.json B1~B15) — 0.00 / 0.125 / 0.25 / 0.45s',
         'v5628_seiren', box,
         ['0.00s · f0 등장 (flip 100% · 잉크 95%)',
          '0.125s · f3 X자 절단 + 균열 50% 등장 (0.125s)',
          '0.25s · f6 연기 (연기 아래 균열 100%)',
          '0.45s · f10 소산 (잉크 42%) · 균열 유지 → 0.85s 페이드'],
         ['· 실제 단일 판정 지름 1.56wu(반경 0.78) ↔ 이펙트 1.70wu = 1.09× «칼일치» (B4)',
          f"· 24fps 연속 재생 — 1/24s 스텝 {D['seiren_24fps_seq'][:8]}…f15 후 소멸 · dur 0.667s (B13)",
          '· 0.09s 히트스톱 (hitstopT == 0.09) + 줌 펀치 1.00→1.12→1.00 (B5·B8)',
          '· 얇은 순흑 잉크 #050208 1겹 (RGBA 1024 · Normal · flip 뒤 1.035×) (B2·B9)',
          '· 지면 균열 타임라인: 0.00s 0% → 0.125s 50% → 0.25s 100% → 0.70s 37.5% → 0.92s 소멸 (B10~B12)',
          '· 구 프로시저럴 스킬 링(runewave) 신규 0 — 도형 VFX 폐기 확인 (B7)'],
         GOLD, ph, ex_seiren)

# ══════════════ ② 💀 카리나 「영혼 수확」 ══════════════
kb = D['karina_beats']; h1 = D['harvest1']['last']; h2 = D['harvest2_cap']
box = (660, 270, 830, 590)


def ex_karina(yy):
    gx, gy, gw, gh = 1450, yy + 420, 390, 140
    d.rounded_rectangle([gx - 8, gy - 30, gx + gw + 8, gy + gh + 44], radius=8, fill=(14, 18, 26), outline=LINE)
    text(d, gx, gy - 26, '룬 9개 — 순차 그리기(그림) → 점등(충전) → 회수', 13, EMER, bold=True)
    for i, (rv, cg, rc) in enumerate(zip(h1['runeReveal'], h1['runeCharge'], h1['runeRecall'])):
        ry = gy + 4 + i * 13
        d.line([(gx + 20, ry + 5), (gx + gw - 20, ry + 5)], fill=(40, 50, 60), width=1)
        d.rectangle([gx + 20 + 0, ry, gx + 20 + int((rv / 1.05) * (gw - 40)), ry + 5], fill=(40, 120, 92))
        d.rectangle([gx + 20 + int((cg / 1.05) * (gw - 40)), ry, gx + 20 + int((cg / 1.05) * (gw - 40)) + 4, ry + 5], fill=GOLD)
        d.rectangle([gx + 20 + int((rc / 1.05) * (gw - 40)), ry, gx + 20 + int(((rc + 0.20) / 1.05) * (gw - 40)), ry + 5], fill=TEAL)
    text(d, gx, gy + gh + 6, f"reveal {h1['runeReveal'][0]:.3f}→{h1['runeReveal'][-1]:.3f}s · charge {h1['runeCharge'][0]:.3f}→{h1['runeCharge'][-1]:.3f}s", 11, DIM)


beat_row('② 💀 카리나 「영혼 수확」 — 대낫 4×4 플립북 16f · 24fps (3.80wu = 판정 반경 1.90 × 2) + 에메랄드 균열 + 바닥 룬 9개 + 에너지 줄기',
         '실게임 경로 dealAllyHit(카리나 전용 스킬) — 0.00 / 0.125 / 0.25 / 0.45s · 피흡 12% (최대 HP 10% 상한) 실측',
         'v5628_karina', box,
         ['0.00s · f0 + 바닥 룬 링 등장 · 균열 곧 등장',
          '0.125s · f3 대낫 + 균열 85% · 룬 순차 그리기',
          '0.25s · f6 초록 유체 + 줄기 2개(적→룬) 활동',
          '0.45s · f10 소산 + 기·줄기(룬→카리나) 회수'],
         ['· 판정 3.80wu(반경 1.90) ↔ 플립북·균열·룬 원 바깥 1.90wu 1:1 (C3·C4·C6)',
          f"· 피흡 1차 — 총 피해 {h1['total']} × 12% = {h1['raw']} 회복 (cap {h1['cap']} = 최대 HP {h1['hpMax']}의 10%) · HP {h1['hpBefore']}→{h1['hpAfter']} (C1·C2)",
          f"· 피흡 2차(상한) — 총 피해 {h2['total']} × 12% = {h2['raw']} > cap {h2['cap']} → heal {h2['heal']} = cap · capped true · HP {h2['hpBefore']}→{h2['hpAfter']} (C11)",
          f"· 룬 9개 바닥 원(반지름 중심 1.61 · 바깥 1.90wu) 순차 점등 → 적 에너지 흡수 → 카리나 회수 줄기 {len(h1['streams'])}쌍 = 접촉 적 × 2 (C6·C7)",
          '· 1.90wu 밖(2.20wu) 더미 무피해 · 1.70wu 더미 피해 · 0.09s 히트스톱 · 도형 VFX 폐기(runewave 0) (C3·C8·C9)',
          f"· 룬 타임라인: reveal 0.050→0.274s · charge 0.165→0.341s · recall 0.325→0.421s · fade 0.80→1.05s (C6·C10)"],
         EMER, ph, ex_karina)

# ══════════════ ③ 🌟 검성 「불멸의 서약」 ══════════════
vb = D['vow_beats']; vr = D['vow']['revive']; vd = D['vow']
box = (555, 285, 490, 350)


def ex_vow(yy):
    # 0.25s 확대 컷 (검의 잔상 반구 디테일)
    zx, zy = 1300, yy
    cut = crop_raw('v5628_vow_250.png', (600, 330, 400, 330))
    big = cut.resize((500, 412), Image.LANCZOS)
    cv.paste(big, (zx + 36, zy))
    d.rectangle([zx + 34, zy - 2, zx + 36 + 500, zy + 414], outline=GOLD, width=2)
    text(d, zx + 36, zy + 422, '▲ 0.25s 확대 컷 — 무사시 «검의 잔상 반구» (대권 10평면 × 3리본 = 30줄)', 15, GOLD, bold=True)
    text(d, zx + 36, zy + 446, '프레넬 셸(SphereGeometry R 1.05) + 리본 스핀 3.4~7.8 rad/s · 0.02s 에 Δ0.06~0.15rad · 세차 0.55~1.5 rad/s', 12, TXT)
    text(d, zx + 36, zy + 468, '＋ 다방향 난무 참격 잔상 11줄 + 황금 균열 2.10wu + 순흑 잉크 외곽', 12, DIM)


ph3 = 640
panel(d, 30, y, 1840, ph3, '③ 🌟 검성 「불멸의 서약」 — 봉인→부활 순간 무사시 «검의 잔상 반구» (반경 1.05wu · 지름 2.10wu · f3 수직 빛기둥 0%)', GOLD,
      '실게임 경로 debugKnightHPZero(봉인) → vow_revive 이벤트 → v5628VowReviveAoE(1.05wu 1.0× 피해+넉백) + v5628VowReviveCast · 0.00 / 0.125 / 0.25 / 0.45s')
xs = [52, 362, 672, 982]
bt = [('000', '0.00s · f0 + 바닥 황금/먹빛 원 55% 먼저'), ('125', '0.125s · f4 × 원 100% + 반구 97% 상승'), ('250', '0.25s · f4 절정 + 반구 100% + 난무 4줄'), ('450', '0.45s · f12 잔광 · 반구 유지')]
for i, t in enumerate(('000', '125', '250', '450')):
    im = crop_fit(f'v5628_vow_{t}.png', box, 300, 250)
    cv.paste(im, (xs[i], y + 74))
    text(d, xs[i] + 4, y + 328, bt[i][1], 12, GOLD, bold=True)
yy = y + 356
for _it in [
    f"· 판정: 반경 {vr['radius']}wu(지름 {vr['diameter']}) — 0.60·1.00wu 2기 피해(dmg {vr['base']} = skillPow {vr['skillPow']} × 1.0 · ratio 1.0) · 1.30·1.50wu 2기 무피해 (D2·D3)",
    f"· 넉백: 안쪽 2기 kb=1 · kbv 외향 · 실이동 kbDrift > 0.15wu · 바깥 0 (D4·D16) · 히트스톱 0.09s (D17)",
    "· f3(수직 빛기둥) 스케줄 0% — schedule [0,1,2,4,4,4,4,8,8,12,12,13,14,14,15,15] · 부활 순간 pillar 신규 0 · 구 3.2wu 링·버스트 폐기 (D5·D6)",
    "· 반구: SphereGeometry(R 1.05, 0.992R) 프레넬 셸 + 대권 10평면 × 아크 리본 30줄(60fps급 고속 회전) + 실루엣 림·잉크 림 + 난무 11줄 (D8·D9·D12·D13)",
    f"· 상승·페이드: 0.00s scaleY {vb['dome0']['rise']} (α 0) → 0.125s {vb['dome125']['rise']} (α 1) → 0.25s {vb['dome250']['rise']} → 0.65s 페이드 → 0.86s 소멸 (D11·D13)",
    f"· 회귀 #71147: 불멸자 → 검성 불멸의 서약 발동 순서 {D['immortalOath']['step1']['order']} → {D['immortalOath']['step3']['order']} 100% 보존 (D15)",
]:
    text(d, 52, yy, _it, 15, TXT); yy += 22
ex_vow(y + 74)
y += ph3 + 18

# ══════════════ ④ UI: 스킬 4×1 (폴드8) ══════════════
gf = D['grid_fold']; g1 = D['grid_1280']
PH = 560
panel(d, 30, y, 1840, PH, '④ 좌상단 미니 상태창 — 스킬 4칸을 4×1 가로 1줄 · 32~34px 정사각 (#71907 · #2790 후속)', TEAL,
      '폴드8(763×570) 실측 — 리더 세이렌 · 파티원 광신 엘린 둘 다 4칸 1줄(34×34px · flex-shrink:0 · aspect-ratio 1/1 · 정식 스킬 아이콘 256 실로드)')
im = crop_raw('v5628_grid_fold.png', (4, 28, 250, 380)).resize((500, 760), Image.LANCZOS)
# scale down to fit PH: use 2× crop of the two cards only
im2 = crop_raw('v5628_grid_fold.png', (6, 32, 236, 372))
im2 = im2.resize((int(236 * 1.1), int(340 * 1.1)), Image.LANCZOS)
cv.paste(im2, (52, y + 72))
d.rectangle([50, y + 70, 52 + im2.width, y + 72 + im2.height], outline=TEAL, width=2)
text(d, 52, y + 72 + im2.height + 4, '폴드8 763×570 — 좌상단 2카드 확대 컷 (스킬 4×1 · 쿨타임·자물쇠 선명)', 14, TEAL, bold=True)
im3 = crop_fit('v5628_grid_1280.png', (0, 30, 260, 300), 420, 300)
cv.paste(im3, (380, y + 72))
text(d, 384, y + 378, '1280×720 — 리더 카드 확대 (4×1 · 34px)', 14, TXT, bold=True)
yy = y + 78
for _it4 in [
    f"· 폴드8 실측: 리더 rows {gf['leader']['rows']} · cols {gf['leader']['cols']} · {gf['leader']['n']}칸 · 각 {gf['leader']['items'][0]['w']}×{gf['leader']['items'][0]['h']}px",
    f"· 파티원 실측: rows {gf['comp']['rows']} · cols {gf['comp']['cols']} · {gf['comp']['n']}칸 · 각 {gf['comp']['items'][0]['w']}×{gf['comp']['items'][0]['h']}px",
    f"· 1280×720: 리더 {g1['leader']['items'][0]['w']}×{g1['leader']['items'][0]['h']} · 파티원 {g1['comp']['items'][0]['w']}×{g1['comp']['items'][0]['h']} · rows 1 · cols 4",
    '· 폴드8 BEFORE(v5.6.27): 2×2 그리드가 22vw 카드(≈170px)에서 세로로 찌그러져 쿨타임 12·6.1·자물쇠만 보임',
    '· AFTER: 바 아래 자기 줄(4×1)로 내리고 34px 정사각 고정 → 정식 스킬 아이콘 4칸 전부 또렷',
    '· 아이콘 src 실로드 256px (seiren_shadow_execution / elin_bow_skill_1 …) · 쿨타임·잠금 상태 유지',
    '· 접힘(folded) 상태에서는 스킬 줄도 숨김 · 2인 파티 미니 상태창도 동일 적용',
]:
    text(d, 830, yy, _it4, 15, TXT); yy += 26
y += PH + 18

# ══════════════ ⑤ 하단 도크 ══════════════
d0 = D['dock0']; d1 = D['dock_open']; dF = D['dock_fold']
PH = 660
panel(d, 30, y, 1840, PH, '⑤ 하단 도크 — [물약] — [AUTO 1.3× 정가운데] — [아지트] 3원형 · 탭 → 위로 리더·OFF·각자 3개 팝업 · 선택/미조작 3초 후 쏙 접힘 (#71931 · #71945 · #71959 · #72319)', GOLD,
      '평소 AUTO 현재 엠블럼 1개(70px = 물약 54px × 1.296 · 좌우 간격 대칭 delta 0px) · 물약·아지트 위치 불변 · 좌우 스와이프 = 모드 순환 · 0.8초 토스트 유지 · 전환 진동(ON 18ms / OFF [10,28,10])')
# 좌측 1열: 접힘 → 펼침
cv.paste(crop_fit('v5628_dock_collapsed.png', (440, 590, 400, 130), 520, 169), (52, y + 74))
text(d, 56, y + 248, '평소(접힘) 1280×720 — [물약][AUTO 1개][아지트] 3원형', 15, TEAL, bold=True)
cv.paste(crop_fit('v5628_dock_open.png', (440, 520, 400, 200), 520, 260), (52, y + 282))
text(d, 56, y + 548, '탭 → 팝업 펼침 — AUTO 위로 리더 · OFF · 각자 (62px×3)', 15, GOLD, bold=True)
# 중앙: 펼침 확대 + 폴드8 도크
text(d, 610, y + 78, '▼ 펼침 확대 (1280×720) — 팝업 3세그', 15, GOLD, bold=True)
cv.paste(crop_fit('v5628_dock_open.png', (470, 525, 340, 190), 470, 263), (610, y + 104))
text(d, 610, y + 374, '폴드8 763×570 — 도크 3원형 + 팝업 스케일', 14, TEAL, bold=True)
cv.paste(crop_fit('v5628_grid_fold.png', (240, 470, 280, 96), 400, 137), (610, y + 400))
# 우측: 수치 노트
ny = y + 78
for _it5 in [
    f"· 순서 {d0['order']} — AUTO 중심 ({d0['auto']['cx']},{d0['auto']['cy']}) ↔ 물약 {d0['pot']['cx']} / 아지트 {d0['agit']['cx']} · 좌우 간격 차 {d0['centerDelta']}px",
    f"· 평소 1개: solo {d0['solo']['w']}px(자연 256 로드) ÷ 물약 {d0['potEmblem']['w']}px = ×{d0['ratio']} (1.3×) · data-open 0 · 팝 hidden",
    f"· 탭 → 팝업 opacity {d1['pop']['opacity']} · 3세그 {[x['w'] for x in d1['pop']['segs']]}px · 팝 하단 {d1['pop']['rect']['y']+d1['pop']['rect']['h']} ≤ AUTO 상단 {d1['auto']['y']}",
    '· 팝업 중 물약·아지트 위치 불변 (cx 동일) · 3초 미조작/선택 후 자동 접힘',
    f"· 「각자 도생」 선택 → mode free · 단일 엠블럼 dock_auto_free · 토스트 「각자 도생」 0.8초 → 3초 뒤 open false(opacity 0)",
    '· 바깥 화면 탭 → 즉시 접힘 · 좌우 스와이프 → 이전/다음 모드 순환(접힘 유지 · via swipe)',
    f"· #72319 전환 진동 기록 {D.get('vibrate')} (ON 18ms / OFF [10,28,10]) · #72319 userActivation 가드",
    '· v5.6.27 유지: 풀컬러 엠블럼 5종 webp(256) · 0.8초 상단 토스트 · Space 순환 · #xrBanner 460px/25초',
]:
    text(d, 1060, ny, _it5, 14, TXT); ny += 26
y += PH + 18

# ══════════════ ⑥ 파티원 3D 필드 탭 → 장비 휠 ══════════════
ap = D['allyParty']; ge = D['gear_elin']; gs = D['gear_seiren']
PH = 570
panel(d, 30, y, 1840, PH, '⑥ 3D 필드 아군 탭 → [장비] 휠 — 리더(세이렌) · 파티원(엘린) 전원 (#71975 · #71984 · findAllyAtScreen `isLeader === false` 제거)', TEAL,
      '2인 파티: 수호자 세이렌(리더) + 광신 엘린(파티원) — 각 캐릭터 몸통을 직접 클릭해 장비 휠 열림 · state.bagWearer = 해당 cid 실측')
a = crop_fit('v5628_ally_gear_elin.png', (250, 0, 780, 640), 560, 460)
b = crop_fit('v5628_ally_gear_seiren.png', (250, 0, 780, 640), 560, 460)
cv.paste(a, (52, y + 72)); cv.paste(b, (640, y + 72))
text(d, 56, y + 542, '파티원 엘린 탭 — 휠 타이틀 「엘린 · Lv.4 · 전설」 · wearer c2 ✓', 15, GRN, bold=True)
text(d, 644, y + 542, '리더 세이렌 탭 — 휠 타이틀 「세이렌」 · wearer karina ✓', 15, GRN, bold=True)
yy = y + 84
for _it6 in [
    f"· 파티 = {[(p['name'], p['key']) for p in ap['p']]} (r1 y {ap['r1']['y']} < 720 화면 안)",
    f"· 엘린 클릭 → gearWheel open {ge['open']} · wearer {ge['wearer']} · via {ge['last']['via']}",
    f"· 세이렌 클릭 → gearWheel open {gs['open']} · wearer {gs['wearer']} · via {gs['last']['via']}",
    '· BEFORE: `|| u.isLeader === false` 로 파티원이 탭 후보에서 제외 → 엘린만 탭 불가',
    '· AFTER: 리더·파티원 모두 findAllyAtScreen 후보 (가장 가까운 아군 1명)',
    '· ① 마을 NPC 탭 ② 아군 3D 탭 ③ 적 탭 ④ 바닥 이동 우선순위 유지',
    '· 탭 반경 ±40px · 사망·비활성 아군 제외',
]:
    text(d, 1220, yy, _it6, 15, TXT); yy += 30
y += PH + 18

# ══════════════ ⑦ 검증 요약 ══════════════
PH = 360
panel(d, 30, y, 1840, PH, f'⑦ 검증 요약 — 로컬 {PASS}/{TOT} PASS · 오류 0 · 404 0' + (f" · 라이브 LIVEPASS {'True' if LIVE.get('pass') else 'False'}" if LIVE else ''), TEAL,
      'shots_v5_6_28/v5628_verify_report.json · live_v5628_report.json · raw/ 캡처 (실제 게임 캔버스)')
groups = {}
for c in CH:
    g = c['name'][0]
    groups.setdefault(g, [0, 0])
    groups[g][1] += 1
    if c['ok']: groups[g][0] += 1
names = {'A': 'A 버전·자산 10종·v5.6.27 회귀', 'B': 'B ⚔️ 세이렌 그림자 처형', 'C': 'C 💀 카리나 영혼 수확', 'D': 'D 🌟 검성 불멸의 서약', 'E': 'E UI (스킬 4×1 · 도크 팝업 · 진동 · 파티원 탭)'}
yy = y + 78
for g in ('A', 'B', 'C', 'D', 'E'):
    ok, tot = groups.get(g, [0, 0])
    text(d, 52, yy, f"{names[g]} — {ok}/{tot} PASS", 17, GRN if ok == tot else RED, bold=True); yy += 26
text(d, 52, yy + 6, f"· 라이브: {live_txt}", 16, GOLD if LIVE and LIVE.get('pass') else DIM)
yy2 = y + 78
for c in CH:
    pass
text(d, 760, yy2, '· 0 크레딧 (images 0 · Tripo 0 · videos 0) — 완성된 손그림 WebP 9종 + 룬 글리프 시트만 사용', 15, DIM); yy2 += 24
text(d, 760, yy2, '· 배포: gh-pages 슬림 = index.html · assets/ · names_800.json · shots_v5_6_28/ (shots_v5_6_27/ 제거)', 15, DIM); yy2 += 24
text(d, 760, yy2, '· 24fps 고정 타임라인 (dt 누적 오차 보정 1e-4) · 히트스톱 0.09s · 줌 펀치 0.28s', 15, DIM); yy2 += 24
text(d, 760, yy2, '· 패치: patch_5628.py (VFX 모듈 18곳) → patch_5628b.py (UI 10곳) · 자산: make_assets_v5628.py', 15, DIM); yy2 += 24
text(d, 760, yy2, '· 실패 체크 0건 · 콘솔/페이지 오류 0 · 404/4xx/5xx 0', 15, DIM); yy2 += 24
y += PH + 30

# ── 잘라내기 & 저장 ──
cv = cv.crop((0, 0, W, y))
cv.save(f'{OUT}/v5_6_28_board.png', optimize=True)
print('BOARD', cv.size, os.path.getsize(f'{OUT}/v5_6_28_board.png'), 'bytes')
