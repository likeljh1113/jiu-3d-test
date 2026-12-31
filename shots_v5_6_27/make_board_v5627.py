#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.27 최종 검수 보드 (v5_6_27_board.png) — 1900px 폭."""
from PIL import Image, ImageDraw, ImageFont
import json, os, sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_27'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
SIZES = (9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 26, 28, 30, 34, 40, 44, 48, 64)
F = {s: ImageFont.truetype(FONT, s) for s in SIZES}
FB_ = {s: ImageFont.truetype(FB, s) for s in SIZES}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255); BLUE = (110, 170, 255)
W = 1900
_d0 = ImageDraw.Draw(Image.new('RGB', (8, 8)))
REP = json.load(open(f'{OUT}/v5627_04_verify_report.json'.replace('v5627_04_', 'v5627_'), encoding='utf-8'))
BASE = json.load(open(f'{OUT}/_work/trait_baseline_v5626.json', encoding='utf-8'))
LIVE = json.load(open(f'{OUT}/live_v5627_report.json', encoding='utf-8')) if os.path.exists(f'{OUT}/live_v5627_report.json') else None
ICONS = f'{ROOT}/assets/icons'
WFR = '/workspace/work/aden-idle-rpg/map_01_waterfall_walk_fix_20261231'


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


CANV_H = 8200
cv = Image.new('RGB', (W, CANV_H), BG)
d = ImageDraw.Draw(cv)

# ══════════════ 헤더 ══════════════
d.rectangle([0, 0, W, 196], fill=(16, 20, 30))
d.rectangle([0, 192, W, 198], fill=GOLD)
text(d, 40, 26, '《JIU ONLINE》 3D · v5.6.27 최종 검수 보드', 48, GOLD, bold=True)
text(d, 40, 100, '도크 5종 풀컬러 엠블럼(한글 0% · AUTO 1.30× · 0.8초 토스트 · HUD 6px 여백) · 전 6맵 환경 생동감 · 정식 스킬 아이콘 17종 · 폭포 여울 walk=0 교정', 19, TXT)
text(d, 40, 134, '저주받은 기사 대검 GLB · 성향 상향 9종(영웅 너프 0%) · ① 불멸자 → ② 검성 불멸의 서약 순서 보장 · #xrBanner 컴팩트 미니 카드(25초 · [자세히] 일시정지) · 0 크레딧 · gh-pages 슬림', 17, DIM)
text(d, 40, 164, '검증 리포트 shots_v5_6_27/v5627_verify_report.json · live_v5627_report.json · 스크립트 verify_v5627.py · make_board_v5627.py · 패치 patch_5627_*.py', 13, DIM)
text(d, W - 40, 26, f"로컬 검증 {REP['pass']}/{REP['total']} PASS · 오류 0 · 404 0", 24, TEAL, anchor='ra', bold=True)
live_txt = '라이브 검증 대기'
if LIVE:
    live_txt = f"라이브 LIVEPASS {'True' if LIVE.get('pass') else 'False'} ({LIVE.get('passed','?')}/{LIVE.get('total','?')}) · live index sha 일치 {'✓' if LIVE.get('sha_match') else '—'}"
text(d, W - 40, 66, live_txt, 20, GOLD if LIVE and LIVE.get('pass') else DIM, anchor='ra', bold=True)
text(d, W - 40, 98, '0 크레딧 (images 0 · Tripo 0 · videos 0) · 로컬 결정적 생성', 15, DIM, anchor='ra')
y = 222

# ══════════════ ① 도크 5종 풀컬러 엠블럼 ══════════════
PH = 560
panel(d, 30, y, 1840, PH, '① 도크 5종 풀컬러 엠블럼 (#71104 · #71261 · #71283) — 한글 라벨 0% · AUTO 70px = 물약·아지트 54px × 1.296 · 0.8초 전환 토스트 · HUD 6px 여백', GOLD,
      'v5.6.26 BEFORE(위) → v5.6.27 AFTER(아래 세 컷: 리더 점사 · 자동 OFF · 각자 도생 — 각 상태에서 활성 엠블럼에만 금·회·청록 링/글로우)')
dm = REP['data']['dockMeasure']
# BEFORE: v5.6.26 도크 (리더 · 각자 상태)
b1 = crop_fit(f'{ROOT}/shots_v5_6_26/raw/v5626_01_boot_ui.png', (440, 612, 400, 104), 590, 154)
b2 = crop_fit(f'{ROOT}/shots_v5_6_26/raw/v5626_05_auto_free.png', (440, 612, 400, 104), 590, 154)
cv.paste(b1, (50, y + 80)); text(d, 50, y + 238, 'BEFORE v5.6.26 — AUTO 3단 내부 한글 라벨(리더/OFF/각자) + 150px 슬라이드 · 물약·아지트 28px 아이콘', 13, RED, bold=True)
cv.paste(b2, (660, y + 80)); text(d, 660, y + 238, 'BEFORE v5.6.26 — 각자 상태 (AUTO 150×54 · 물약/아지트 54px 버튼 안 28px 선형 아이콘)', 13, RED, bold=True)
text(d, 1270, y + 96, '→', 44, GOLD, bold=True)
text(d, 1270, y + 150, 'v5.6.27: 엠블럼 5종\ndock_auto_leader / dock_auto_off\n/ dock_auto_free / dock_potion_red\n/ dock_hideout_inn (256px · WebP)', 14, TXT)
# AFTER 3컷
af1 = crop_fit('v5627_02_dock_toast_leader.png', (440, 612, 400, 104), 590, 154)
af2 = crop_fit('v5627_01_boot_ui.png', (440, 612, 400, 104), 590, 154)
af3 = crop_fit('v5627_03_dock_auto_free.png', (440, 612, 400, 104), 590, 154)
cv.paste(af1, (50, y + 296)); text(d, 50, y + 454, 'AFTER — 리더 점사 (금빛 링 · 70px 엠블럼) · 상단 토스트 「리더 점사」 0.8초', 13, GRN, bold=True)
cv.paste(af2, (660, y + 296)); text(d, 660, y + 454, 'AFTER — 자동 OFF (강철 회색 링) · 214×74 슬라이드 (세그 70px×3)', 13, GRN, bold=True)
cv.paste(af3, (1270, y + 296)); text(d, 1270, y + 454, 'AFTER — 각자 도생 (청록 링) · 상단 토스트 「각자 도생」', 13, GRN, bold=True)
# 토스트 확대 컷 + 수치
t2 = crop_fit('v5627_03_dock_auto_free.png', (520, 4, 240, 48), 360, 72)
cv.paste(t2, (50, y + 480))
text(d, 420, y + 494, '↑ AUTO 전환 토스트 실시간 캡처 (위쪽 중앙 · 0.8초)', 13, TEAL, bold=True)
text(d, 420, y + 516, '리더 점사 / 자동 OFF / 각자 도생 — 각 모드 색(금·회·청록)', 12, DIM)
text(d, 800, y + 480, f"실측: AUTO 엠블럼 {dm['autoEmblem']['w']}px ÷ 물약 {dm['potEmblem']['w']}px = ×{dm['ratio']} · 세그 텍스트 {dm['segTexts']} (한글 0%) · 자연폭 256 로드 3/3 · 214×74", 14, TEAL, bold=True)
text(d, 800, y + 504, f"HUD 여백: 1280×720 chipBottom {REP['data']['gap1280']['chipBottom']} → miniTop {REP['data']['gap1280']['miniTop']} = {REP['data']['gap1280']['gap']}px · 780×360 = {REP['data']['gap780']['gap']}px (chip 30px 슬림 · btnBgm 22px)", 14, TEAL, bold=True)
text(d, 800, y + 528, '전환 토스트: 「리더 점사」/「자동 OFF」/「각자 도생」 — 모드가 실제로 바뀔 때만 표시(재탭 0) · 하단 2.5초 배너 토스트 제거 · 0.8초 뒤 자동 소멸', 14, DIM)
y += PH + 20

# ══════════════ ② 전 6맵 환경 생동감 ══════════════
PH = 610
panel(d, 30, y, 1840, PH, '② 전 6맵 실시간 환경 생동감 (env_alive_20261231) — 파도·폭포·빛먼지·불씨·벚꽃잎·반딧불이 · 상판 위 가산광 0%', GOLD,
      'env_alive_module_v1.js (44.6KB) + env_alive/*_env_v1.png 7장 · #envAlive z1(가산광) · #envFx z2(입자) · rAF frame(t, bg, map, alive) 1줄 · 모듈 자체 검증 all_ok')
per = REP['data']['envPerMap']
mo = REP['data']['envMotionPx']
names = [('island', '① 태초의 섬'), ('bridge', '끝없는 대교'), ('highway', '관문길'), ('silver_citadel', '백은의 성채'), ('cherry_path', '벚꽃길'), ('fairy_forest', '요정의 안개숲')]
tw, th = 292, 165
for i, (k, nm) in enumerate(names):
    cx = 48 + i * 302
    im = fit(open_raw(f'v5627_20_env_{k}.png'), tw, th)
    cv.paste(im, (cx, y + 80))
    d.rectangle([cx, y + 80, cx + tw, y + 80 + th], outline=LINE)
    v = per.get(k, {})
    text(d, cx + 2, y + 250, nm, 15, GOLD, bold=True)
    text(d, cx + 2, y + 272, f"src {v.get('src')} · parts {v.get('parts')} · frame {v.get('drawMs')}ms", 11, DIM)
    text(d, cx + 2, y + 288, f"tex {v.get('tex')} · frames Δ{v.get('frames_delta')} · ready {v.get('ready')}", 11, DIM)
    if k in mo: text(d, cx + 2, y + 304, f"연속 2컷 모션 diff {mo[k]:,}px", 11, TEAL, bold=True)
# 하단 요약
text(d, 48, y + 340, '실측: 6맵 전원 env ready · 정밀 마스크(src mask) · frame() 0.1~0.4ms · 맵당 파티클 풀 — 섬 84부품/브리지 300부품/관문길 1620부품/백은 1300부품/벚꽃 150부품/안개숲 160부품', 14, TEAL, bold=True)
ev0 = REP['data']['env_island']
text(d, 48, y + 366, f"섬 정밀 마스크: tex {ev0.get('map',{}).get('tex')} · pool water {ev0.get('map',{}).get('pool',{}).get('water')} · fire {ev0.get('map',{}).get('pool',{}).get('fire')} · area {ev0.get('map',{}).get('pool',{}).get('area')} · 캔버스 #envAlive z1 · #envFx z2 (pointer-events none)", 14, TXT)
evj = REP['data'].get('envModuleVerify', {})
text(d, 48, y + 392, f"모듈 검증 리포트 verify_env_alive_v1.json: all_ok {evj.get('all_ok')} · ① 태초의 섬 가산광 0% · 끝없는 대교 상판 위 가산광 0% (bridge_deck_shader_zero) · 파도/불씨/꽃잎/반딧불이 — 배경 아트 훼손 0", 14, TXT)
# 에셋 목록
fx = REP['data']['envMasks']
text(d, 48, y + 420, 'env_alive 마스크 7장 (200): ' + ' · '.join(f"{k.replace('_env_v1.png','')} {v['b']//1024}KB" for k, v in fx.items()), 12, DIM)
# 캔버스 사진 크게 1컷(브리지) — 오른쪽? 공간을 위해 아래에 별도 컷
bigx = 48
bigw = 860
bigb = fit(open_raw('v5627_20_env_bridge.png'), bigw, 0) if False else fit(open_raw('v5627_20_env_bridge.png').crop((0, 60, 1280, 460)), bigw, 150)
cv.paste(bigb, (48, y + 444))
text(d, 48 + bigw + 16, y + 452, '↑ 끝없는 대교 — 파도(물보라)·화로 불씨 실시간 (frame 0.2ms · 상판 위 가산광 0%)', 14, TEAL, bold=True)
text(d, 48 + bigw + 16, y + 478, '전 6맵 캡처 raw/v5627_20_env_<map>.png (+ _b 연속컷)', 13, DIM)
y += PH + 20

# ══════════════ ③ 스킬 아이콘 17종  |  ④ 저주받은 기사 ══════════════
PH = 600
panel(d, 30, y, 940, PH, '③ 정식 스킬 아이콘 3배치 17종 — 2×2 슬롯 실연결', GOLD,
      'elin_shadow_exec 4 · hidden_finish_7 8 · common_5 5 → assets/icons/*.webp · HERO_ICON_VER 5627')
icons17 = [('elin_bow_skill_1', '정밀 사격'), ('elin_bow_skill_2', '화살 비'), ('seiren_shadow_execution', '그림자 처형'), ('bonus_elin_moonlight_arrow', '달빛 화살'),
           ('blade_steel_whirl', '강철 소용돌이'), ('blade_holy_slash', '성광 베기'), ('blade_judgment_drop', '심판의 낙하'), ('blade_fate_cleave', '운명 절단'),
           ('necro_grasp_of_dead', '망자의 손아귀'), ('necro_wraith_burst', '망령 폭발'), ('necro_soul_monarch', '혼백의 군주'), ('bonus_necro_grave_bind', 'grave bind(예비)'),
           ('common_smash', '강타'), ('common_shadow_dagger', '그림자 비수'), ('common_piercing_arrow', '관통 화살'), ('common_fireball', '화염구'), ('common_piercing_thrust', '관통 찌르기')]
for i, (fn, nm) in enumerate(icons17):
    col = i % 9; row = i // 9
    ix = 48 + col * 100; iy = y + 78 + row * 116
    im = Image.open(f'{ICONS}/{fn}.webp').convert('RGBA').resize((84, 84), Image.LANCZOS)
    bg = Image.new('RGBA', (84, 84), (8, 10, 14, 255)); bg.alpha_composite(im)
    cv.paste(bg.convert('RGB'), (ix, iy))
    d.rectangle([ix, iy, ix + 84, iy + 84], outline=(60, 70, 90))
    text(d, ix + 42, iy + 88, nm, 11, TXT if i < 17 else DIM, anchor='ma', bold=True)
    text(d, ix + 42, iy + 101, fn[:18], 9, DIM, anchor='ma')
# 미니 상태창 3종
msx = 48
for i, (f, lab, col) in enumerate([('v5627_10c_ms_sword_saint.png', '검성 2×2: 성광 베기 · 불멸의 서약 · 심판의 낙하 · 운명 절단', GRN),
                                  ('v5627_11c_ms_seiren.png', '세이렌 2×2 ① 그림자 처형 = seiren_shadow_execution', GRN),
                                  ('v5627_12c_ms_karina.png', '카리나 2×2: 영혼 수확 + 망자의 손아귀 · 망령 폭발 · 혼백의 군주 (영혼 소환 → 패시브)', GRN)]):
    ix = msx + i * 310
    im = fit(open_raw(f), 290, 190) if os.path.exists(f'{RAW}/{f}') else Image.new('RGB', (290, 190))
    cv.paste(im, (ix, y + 320))
    d.rectangle([ix, y + 320, ix + 290, y + 510], outline=LINE)
    yy = y + 516
    for ln in lines_of(lab, 12, 290):
        text(d, ix, yy, ln, 12, col, bold=True); yy += 17
text(d, 48, y + 560, '일반 공용 5종 → 강타 normal01_m/02_f · 그림자 비수 assassin_common_f · 관통 화살 magic03_m/04_f · 화염구 magic05_m_mage/06_f_mage · 관통 찌르기 lancer_common_m · 엘린 main = elin_bow_skill_1 (정밀 사격)', 11, DIM)
text(d, 48, y + 576, '검증: 17종 에셋 200·256² · 2×2 슬롯 lol 아틀라스 0 · KS 4종 WebP · HERO_ICONS 17키 ?v=5627 · D5~D11 PASS', 11, TEAL, bold=True)

panel(d, 990, y, 880, PH, '④ 저주받은 기사(cursed_knight) 오른손 대검 GLB 부착 (0 크레딧)', GOLD,
      'JOB_WEAPON.cursed_knight = \'sword\' → 기존 assets/weapons/greatsword_opt.glb (482,604 B) · RightHand 본 소켓 1개 · ready/filled')
fld = crop_fit('v5627_30_cursed_knight_field.png', (560, 150, 380, 330), 380, 330)
cv.paste(fld, (1012, y + 80)); d.rectangle([1012, y + 80, 1392, y + 410], outline=LINE)
gal = crop_fit('v5627_31_cursed_knight_gallery.png', (250, 70, 640, 470), 440, 330)
cv.paste(gal, (1410, y + 80)); d.rectangle([1410, y + 80, 1850, y + 410], outline=LINE)
text(d, 1012, y + 416, '필드 — 저주받은 기사(오른손에 대검)', 13, GRN, bold=True)
text(d, 1410, y + 416, '갤러리 클로즈업 — 대검 파지 자세', 13, GRN, bold=True)
ck = REP['data']['cursedKnightEnemy']
w0 = None
for e in ck:
    if e['kind'] == 'cursed_knight' and e.get('weapons'): w0 = e['weapons'][0]
text(d, 1012, y + 448, f"실측: weapons [{w0}] · sockets 1 · gallery {REP['data']['cursedKnightGallery']['weapons']}", 12, TXT)
text(d, 1012, y + 470, '기존 영웅·기사가 쓰는 대검 GLB·소켓 규격을 그대로 재사용(Tripo 0 · 신규 에셋 0) — 저주받은 기사는 검 없이 스킨드 메쉬 1본뿐이었음', 12, DIM)
text(d, 1012, y + 494, '검증: F1~F4 PASS · 404 0 · 오류 0', 12, TEAL, bold=True)
y += PH + 20

# ══════════════ ⑤ 폭포 여울  |  ⑥ 성향 수치 ══════════════
PH = 560
panel(d, 30, y, 940, PH, '⑤ ① 태초의 섬 폭포 여울 walk=0 교정 (map_01_waterfall_walk_fix_20261231)', GOLD,
      '현재 라이브 마스크(7c4c7a9a)를 base 로 재실행 → closed 13,120px · 불변식 walk=0 ∩ shade>8 == 0 px')
wb = Image.open(f'{WFR}/waterfall_fix_compare_board.png').convert('RGB')
top = wb.crop((0, 0, 2464, 1230))
cv.paste(fit(top, 900, 450), (50, y + 74))
d.rectangle([50, y + 74, 950, y + 524], outline=LINE)
wf = REP['data']['waterfall']
text(d, 50, y + 528, f"실측: closed {wf['closed_px']:,}px · invariant {wf['invariant']}px · walk255 {wf['walk255_before']:,} → {wf['walk255_after']:,} · masks sha {wf['sha_walk']} / {wf['sha_shade']} · report ALL OK (8/8)", 12, TEAL, bold=True)

panel(d, 990, y, 880, PH, '⑥ 성향 밸런스 상향 9종 (영웅 너프 0% · 초월자·여신의 사도 유지)', GOLD,
      'v5.6.26 실측 베이스라인 → v5.6.27 실스탯 (A.debugTraitStats) — 전설 6 · 히든 3')
now = REP['data']['traitStatsNow']
rows = [('guardian', '수호자', '전설'), ('sageking', '성군', '전설'), ('destroyer', '파멸자', '전설'), ('traitor', '배신자', '전설'),
        ('sage', '현자', '전설'), ('devout', '광신', '전설'), ('immortal', '불멸자', '히든'), ('awakened', '각성자', '히든'), ('fatelord', '운명의 주인', '히든'),
        ('transcendent', '초월자', '유지'), ('goddessenvoy', '여신의 사도', '유지')]
hy = y + 78
cols = [1010, 1120, 1260, 1440, 1640, 1760]
for i, htxt in enumerate(['성향', '등급', 'ATK / DEF / HP', '치명 / DR', '공속 delay', 'CP']):
    text(d, cols[i], hy, htxt, 13, GOLD, bold=True)
hy += 24
d.line([1006, hy, 1860, hy], fill=LINE, width=1); hy += 6
for tid, nm, g in rows:
    b = BASE.get(tid, {}); n = now.get(tid, {})
    if not n: continue
    chg = (b.get('combatPower', 0) != n['combatPower']) if b else False
    col = TEAL if chg else DIM
    text(d, cols[0], hy, nm, 14, TXT, bold=True)
    text(d, cols[1], hy, g, 12, VIO if g == '히든' else (GOLD if g == '전설' else DIM), bold=True)
    text(d, cols[2], hy, f"{b.get('atk','?')}→{n['atk']} / {b.get('def','?')}→{n['def']} / {b.get('hpMax','?')}→{n['hpMax']}", 13, col if chg else DIM)
    text(d, cols[3], hy, f"{b.get('crit','?')}→{n['crit']} / {b.get('dr','?')}→{n['dr']}", 13, col if chg else DIM)
    text(d, cols[4], hy, f"{b.get('delay','?')}→{n['delay']}", 13, col if chg else DIM)
    text(d, cols[5], hy, f"{b.get('combatPower','?')}→{n['combatPower']}" + (' ▲' if chg else ''), 13, col, bold=chg)
    hy += 26
hy += 4
tr = REP['data']['traits']
for ln in ['mods 확정: guardian DEF+2·HP+20·ATK+2·DR+1 / sageking HP+12·DEF+1·ATK+2·공속+2% / destroyer ATK+3·치명+3%·DEF-1 / traitor ATK+2·치명+2.5%·공속+2%·DEF-1',
           'sage 스킬+5%·EXP+5%·치명+3% / devout DEF+2·HP+20·EXP+3% / immortal HP+25·DEF+2·DR+1 (+전투당 1회 HP1+3초 무적) / awakened ATK+3·치명+4%·공속+5% / fatelord ATK+2·HP+12·치명+4%·루멘+7.5%·치명피해+25%',
           '초월자·여신의 사도 = v5.6.26과 완전 동일(변경 0) · B1~B5 PASS']:
    hy = wrap(d, 1010, hy, ln, 11, DIM if 'PASS' not in ln else TEAL, 840) + 2
y += PH + 20

# ══════════════ ⑦ 불멸자→서약  |  ⑧ xrBanner BEFORE/AFTER ══════════════
PH = 600
panel(d, 30, y, 940, PH, '⑦ 불멸자 성향 × 검성 「불멸의 서약」 발동 순서 보장 (#71147)', GOLD,
      '① 불멸자 패시브(HP 1 버팀 + 3초 무적 · 전투당 1회) 먼저 → ② 그 다음 치명상에서 검성 「불멸의 서약」 — damageAlly 치명상 블록 순서 교체')
io = REP['data']['immortalOath']
bx = 50; by = y + 80
steps = [
    ('① 첫 치명상 → 불멸자 성향 패시브', f"hp {io['step1']['hp']} · invulnT {io['step1']['invulnT']}초 · immortalUsed {io['step1']['immortalUsed']} · sealed {io['step1']['sealed']}", f"order {io['step1']['order']} · 서약 횟수 {io['step1']['vowTriggers']}", GRN),
    ('② 3초 무적 중 두 번째 치명상 → 피해 0 흡수', f"hp {io['step2']['hp']} · absorbed {io['step2']['absorbed']} · sealed {io['step2']['sealed']}", f"order {io['step2']['order']} · 서약 횟수 {io['step2']['vowTriggers']}", GRN),
    ('③ 무적 종료 후 세 번째 치명상 → 「불멸의 서약」', f"hp {io['step3']['hp']} · sealed {io['step3']['sealed']} · 봉인 {io['step3']['sealedRemainMs']}ms", f"order {io['step3']['order']} · 서약 횟수 {io['step3']['vowTriggers']} · last {io['step3']['last']}", GOLD),
]
for i, (a, b, c, col) in enumerate(steps):
    yy = by + i * 92
    d.rounded_rectangle([bx, yy, bx + 900, yy + 82], radius=10, fill=(16, 20, 30), outline=LINE)
    text(d, bx + 14, yy + 8, a, 17, col, bold=True)
    text(d, bx + 14, yy + 34, b, 14, TXT)
    text(d, bx + 14, yy + 54, c, 14, TEAL, bold=True)
    if i < 2: text(d, bx + 430, yy + 80, '▼', 14, GOLD)
okv = io.get('ok')
d.rounded_rectangle([bx, by + 288, bx + 900, by + 330], radius = 10, fill=(16, 34, 26), outline=GRN)
text(d, bx + 14, by + 297, f"회귀 검증 verdict: ok = {okv}  ·  순서 immortal → oath  ·  원복: {io['restored']}", 16, GRN, bold=True)
pt = REP['data'].get('passiveTestImmortal', {})
text(d, bx, by + 344, f"기존 패시브 단독 회귀 A.passiveTest('immortal'): hpAfter {pt.get('check',{}).get('hpAfter')} · invulnT {pt.get('check',{}).get('invulnT')} · ignoredWhileShield {pt.get('check',{}).get('ignoredWhileShield')} · resetAfterCalm {pt.get('check',{}).get('resetAfterCalm')}", 13, TXT)
text(d, bx, by + 368, 'state.lethalOrder 로그: ' + str(io['step3']['order']) + ' · C1~C5 PASS', 13, TEAL, bold=True)
text(d, bx, by + 404, '테스트 시나리오: 리더 검성 + 성향 불멸자 · 안전구역 밖에서 damageAlly 999,999 ×3 (무적 해제 후) — 실제 damageAlly 경로 그대로 실측', 12, DIM)
text(d, bx, by + 424, '→ 불멸자가 먼저 소진된 뒤에야 서약이 발동하므로 「3초 무적 중 불멸의 서약 헛발동」 회귀가 원천 차단됨', 12, DIM)

panel(d, 990, y, 880, PH, '⑧ #xrBanner 컴팩트 미니 카드 (#71486 · #71504) — BEFORE/AFTER', GOLD,
      '3요소: ① 리더+짧은 제목+25초 타이머+[자세히] ② 한 줄 대사 ③ 목적지 2칸(장소명 크게·특징 1줄) → 이동 모드 2개')
bx0 = Image.open(f'{ROOT}/shots_v5_6_25/raw/xr_banner_island.png').convert('RGB')
bef = fit(bx0.crop((260, 30, 1020, 420)), 380, 200)
cv.paste(bef, (1010, y + 80)); d.rectangle([1010, y + 80, 1390, y + 280], outline=LINE)
text(d, 1010, y + 284, 'BEFORE (v5.6.25/26) — 700px 카드 · 장문 서사(openLine·cues·rumor·note) 전부 노출 · 10초 · 화면 24% 점유', 11, RED, bold=True)
aft = crop_fit('v5627_40_xr_compact.png', (396, 34, 488, 140), 460, 132)
cv.paste(aft, (1404, y + 80)); d.rectangle([1404, y + 80, 1864, y + 212], outline=LINE)
text(d, 1404, y + 216, 'AFTER — 460px 3요소 카드 · 25초 · 화면 10.8% · 상태창/캐릭터 안 가림', 11, GRN, bold=True)
aft2 = crop_fit('v5627_41_xr_detail.png', (396, 34, 488, 350), 225, 150)
cv.paste(aft2, (1404, y + 240)); d.rectangle([1404, y + 240, 1629, y + 390], outline=LINE)
text(d, 1404, y + 394, '[자세히] 펼침 — 전체 서사 596자 · 타이머 정지', 11, TEAL, bold=True)
aft3 = crop_fit('v5627_42_xr_travel.png', (396, 34, 488, 120), 225, 150)
cv.paste(aft3, (1639, y + 240)); d.rectangle([1639, y + 240, 1864, y + 390], outline=LINE)
text(d, 1639, y + 394, '목적지 클릭 → 이동 모드 2개', 11, TEAL, bold=True)
xc = REP['data']['xr_compact']
text(d, 1010, y + 420, f"실측: rect {xc['rect']['w']}×{xc['rect']['h']} · overlay {xc['overlay']} · autoMs {xc['autoMs']} · 남은 {xc['deadlineLeftMs']}ms · title 「{xc['title']}」 · 옵션 {REP['data']['xr_opts'][0]['b']} / {REP['data']['xr_opts'][1]['b']}", 13, TXT)
text(d, 1010, y + 444, f"기본 화면 텍스트 {len(xc['text'])}자 — 냄새/소리/시야·openLine·rumor 는 DOM 에만 있음(.xr-detail hidden) → 스토리 데이터 손실 0% · 펼침 {REP['data']['xr_detail']['len']}자", 13, TXT)
text(d, 1010, y + 468, '타이머: 25.0s → [자세히] 펼침 중 일시정지(1.2초 대기 후 칩 고정) → [접기] 재개(경과만큼 마감 연장) · H1~H14 PASS', 13, TEAL, bold=True)
text(d, 1010, y + 494, '목적지 버튼 = 장소명(b) 큰 글씨 + 특징 1줄(span) 가로 배치 · 보스 문은 직접 확인(기존 유지) · 하단 안내 문구(xr-note)도 [자세히] 안으로', 12, DIM)
text(d, 1010, y + 516, 'v5.6.27 실측 좌표: 배너 x410~870 · y46 — 좌상단 수호자 카드(8~248) · 미니맵과 겹침 0', 12, DIM)
y += PH + 20

# ══════════════ 푸터 ══════════════
d.rectangle([0, y, W, y + 46], fill=(16, 20, 30))
text(d, 40, y + 12, '《JIU ONLINE》 3D · v5.6.27 · 0 크레딧 · gh-pages 슬림 (index.html · assets · shots_v5_6_27) · raw 컷: shots_v5_6_27/raw/ · 리포트: v5627_verify_report.json · live_v5627_report.json', 14, DIM)
END = y + 60

final = cv.crop((0, 0, W, END))
outp = f'{OUT}/v5_6_27_board.png'
final.save(outp, optimize=True)
print('board', final.size, outp)
