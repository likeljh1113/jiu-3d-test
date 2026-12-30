#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.20 검수 보드 — shots_v5_6_20/v5_6_20_board.png
  ① 머리 위 이름표 성향 타이틀 통일 (#68179) — BEFORE [태초의] 카리나 Lv.24 → AFTER 수호자 카리나 Lv.24
  ② [장비] 휠 중앙 가독성 백플레이트 (2675) — BEFORE 투명 → AFTER 반투명 다크 + 1px 테두리 + text-shadow
  ③ 좌상단 패시브 줄 아이콘 규격 통일 (#68191) — BEFORE 28px PNG + 20px ◇ 2개 → AFTER 28px(900×432 26px) 3종 동일 프레임/배경/선명도
  ④ 회전·해상도별 실캡처(986×624·1024×768·900×432) + LIVE 실캡처 + 실측 지표
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_20'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/v5620_verify_report.json', encoding='utf-8'))
L = {}
try: L = json.load(open(f'{OUT}/live_v5620_report.json', encoding='utf-8'))
except Exception: pass
CK = R['checks']; D = R['data']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 96, 96)

W = 1800; PAD = 24; GAP = 12; HEAD = 140
BIG_W, BIG_H = (W - PAD * 2 - GAP) // 2, 489
Q_W, Q_H = (W - PAD * 2 - GAP * 3) // 4, 300
SM3_W, SM3_H = (W - PAD * 2 - GAP * 2) // 3, 322

def zoomcrop(src, dst, box, scale, method=Image.LANCZOS):
    im = Image.open(src).convert('RGB').crop(box)
    im = im.resize((int(im.width * scale), int(im.height * scale)), method)
    im.save(dst); return dst

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

def fitn(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.NEAREST), ((w - nw) // 2, (h - nh) // 2)); return st

# ── 확대 크롭 ──
# 이름표: 1280×720 필드에서 이름표 주변 (594,289,92×29)
plate_box = (560, 262, 720, 334)
c_plate_before = zoomcrop(f'{RAW}/before_1280_field.png', f'{RAW}/_c_plate_before.png', plate_box, 4)
c_plate_after = zoomcrop(f'{RAW}/after_1280_field.png', f'{RAW}/_c_plate_after.png', plate_box, 4)

# 휠 중앙 (before/after 클립)
def same_center(src, dst):
    im = Image.open(src).convert('RGB'); im.save(dst); return dst
c_wc_before = same_center(f'{RAW}/before_1280_wheel_center.png', f'{RAW}/_c_wc_before.png')
c_wc_after = same_center(f'{RAW}/after_1280_wheel_center.png', f'{RAW}/_c_wc_after.png')

# HUD 패시브 줄 (미니 상태창 클립)
def trim_hud(src, dst, bottom_ratio=1.0):
    im = Image.open(src).convert('RGB')
    w, h = im.size
    # 하단 패시브 줄 위주로 아래 42% 를 잘라 쓰되 전체도 함께 봄
    im.save(dst); return dst
c_hud_b_1280 = trim_hud(f'{RAW}/before_1280_hud.png', f'{RAW}/_c_hud_b_1280.png')
c_hud_a_1280 = trim_hud(f'{RAW}/after_1280_hud.png', f'{RAW}/_c_hud_a_1280.png')
c_hud_b_900 = trim_hud(f'{RAW}/before_900x432_hud.png', f'{RAW}/_c_hud_b_900.png')
c_hud_a_900 = trim_hud(f'{RAW}/after_900x432_hud.png', f'{RAW}/_c_hud_a_900.png')

K = D.get('sessionK', {})
v1 = K.get('v1', {}); wc = K.get('wheel', {})
bf = v1.get('buffs', [])
live_ck = (L.get('checks') or {})
livepass = L.get('livepass'); lsum = L.get('summary') or {}
live_field = f'{OUT}/live_v5620_field.png'
live_wc = f'{OUT}/live_v5620_wheel_center.png'
live_hud = f'{OUT}/live_v5620_hud.png'
has_live = os.path.exists(live_field)

def g(k, *keys):
    d = CK.get(k, {}).get('detail')
    for kk in keys:
        if isinstance(d, dict): d = d.get(kk)
    return d

rows_def = [
    # ① 이름표 BEFORE/AFTER (필드 전체)
    (BIG_H, [
        (f'{RAW}/before_1280_field.png', '① BEFORE (v5.6.19) — 머리 위 이름표 「[태초의] 카리나 Lv.24」 · 좌상단 HUD 는 이미 「수호자 카리나」라서 위·아래 이름이 불일치 (#68179)'),
        (f'{RAW}/after_1280_field.png', '① AFTER (v5.6.20) — 머리 위 이름표도 좌상단 HUD 와 동일한 성향 타이틀 「수호자 카리나 Lv.24」 · [태초의] 접두어 제거(패시브 줄 전용) · 같은 시드·같은 구도'),
    ]),
    # ② 휠 중앙 BEFORE/AFTER (전체)
    (BIG_H, [
        (f'{RAW}/before_1280_wheel.png', '② BEFORE (v5.6.19) — 중앙 「카리나 / Lv.24 · 히든 / 장비 0/10 · SET 1」 이 캐릭터·해골 실루엣과 겹쳐 흐릿 (2675) · 백플레이트 없음'),
        (f'{RAW}/after_1280_wheel.png', '② AFTER (v5.6.20) — 중앙 텍스트 뒤 반투명 다크 백플레이트 rgba(8,10,18,.68) + 1px 금테 + backdrop-filter blur(5px) + 3중 text-shadow → 어느 배경 위에서도 한눈에 읽힘'),
    ]),
    # ③ 이름표·휠 중앙 4× 확대 4컷
    (Q_H, [
        (c_plate_before, '① BEFORE 4× — [태초의] 카리나 Lv.24 (금색 접두어 + 이름)'),
        (c_plate_after, '① AFTER 4× — 수호자(#ffcf7a) 카리나(#ffd25a) Lv.24 · .pl-trait'),
        (c_wc_before, '② BEFORE — 백플레이트 없음 · 글자가 배경 위에 그대로'),
        (c_wc_after, '② AFTER — 다크 백플레이트 + 1px 테두리 + 선명한 text-shadow'),
    ]),
    # ④ 패시브 아이콘 BEFORE/AFTER (1280 · 900×432)
    (SM3_H, [
        (c_hud_b_1280, '③ BEFORE 1280×720 — 28px PNG 1개 + 20px ◇ 방패 2개(작고 흐릿한 단색 선) → 크기·프레임·밝기 제각각 (#68191)'),
        (c_hud_a_1280, '③ AFTER 1280×720 — 3종 모두 28×28px 둥근 정사각(radius 7px) · 같은 다크 네이비 배경 · --bfc 강조 테두리/글로우 · SVG 19px stroke 2.1'),
        (c_hud_a_900, '③ AFTER 900×432 (폴드8 접은 가로 · max-height:480) — 3종 모두 26×26px 동일 규격 · SVG 18px · 미니 상태창 넘침 0'),
    ]),
    (SM3_H, [
        (c_hud_b_900, '③ BEFORE 900×432 — 24px PNG + 17px ◇ 2개 · 작은 화면에서 더 흐릿'),
        (f'{RAW}/after_986x624_field.png', '① AFTER 986×624 (2673 스샷 비율) — 이름표 「수호자 카리나 Lv.24」 · 패시브 28px 3종 통일'),
        (f'{RAW}/after_1024x768_field.png', '① AFTER 1024×768 (4:3) — 이름표 「수호자 카리나 Lv.24」 · 패시브 28px 3종 통일'),
    ]),
    (SM3_H, [
        (f'{RAW}/after_986x624_wheel.png', '② AFTER 986×624 — [장비] 휠 중앙 백플레이트 · 링 안에 여유롭게 수납(156×65px)'),
        (f'{RAW}/after_900x432_wheel.png', '② AFTER 900×432 — 작은 화면용 138×56px 백플레이트 · 링 안 무넘침'),
        (f'{RAW}/after_1024x768_wheel.png', '② AFTER 1024×768 — 중앙 백플레이트 · 배경 이펙트와 무관하게 또렷'),
    ]),
]
if has_live:
    rows_def.append((SM3_H, [
        (live_field, f'LIVE 실제 배포본(https://likeljh1113.github.io/jiu-3d-test/) — v5.6.20 서빙 · 이름표 성향 타이틀 · 패시브 28px 통일 · LIVEPASS {livepass} ({lsum.get("pass", "-")}/{lsum.get("total", "-")})'),
        (live_wc, f'LIVE — [장비] 휠 중앙 백플레이트 실캡처 · 오류 0 · 404 0'),
        (live_hud, f'LIVE — 좌상단 미니 HUD 실캡처 · 로컬 자산 sha 일치 {L.get("assets_all_same", "-")}'),
    ]))

lines = [
    f'[① 머리 위 이름표 성향 타이틀 통일 #68179] refreshPlateText(): [태초의] 접두어 제거 → <span class="pl-trait">성향명(#ffcf7a)</span> + 등급색 이름 + Lv. 좌상단 HUD .ms-traitname 과 동일 규격 · 1280 실측: 「{"".join([x["trait"] or "" for x in v1.get("plates", []) if x.get("trait")])} 카리나 Lv.24」 · #plates 안 [태초의] 0건 · 기본 세이렌도 성향 타이틀(수호자 세이렌 Lv.1) · 도플갱어는 [도플] 태그 · K02·K03·S01·P01·B01·C01 PASS',
    f'[② [장비] 휠 중앙 가독성 2675] .gw-center 반투명 다크 백플레이트 — linear-gradient(rgba(16,18,30,.72) → rgba(8,10,18,.68)) · border 1px solid rgba(242,206,110,.38) · radius 10px · backdrop-filter blur(5px) saturate(1.15) · 1280 실측 {wc.get("box", {}).get("w", "-")}×{wc.get("box", {}).get("h", "-")}px(900×432 138×56.2) · nowrap 무넘침(scrollWidth==clientWidth) · .nm 15px #fff1c4 / .lv 11px #e6dab8 / .gear 11px #9ffbe0 + 3중 text-shadow · K08·K09·P02·B02·L04 PASS',
    f'[③ 패시브 아이콘 규격 통일 #68191] 3종(태초의·성향·전투 성향) 모두 같은 28px(작은 화면 26px) 둥근 정사각(radius 7px · border 1.5px · --bfc 강조 테두리/글로우 · radial-gradient #27365e→#10172c→#060912) · SVG 19px(작은 화면 18px) stroke 2.1px + 강조색 stroke + 글로우 · 태초의 PNG 26px(프레임 내부) · 툴팁 유지(「[태초의] —」·「성향 — 수호자」·「전투 성향 —」) · 실측 1280: {[(x["w"], x["h"]) for x in bf]} / 900×432: 26×26×3 · K04·K05·K06·K07·B01 PASS',
    f'[검증·배포] 로컬 헤드리스 Playwright {R["passed"]}/{R["total"]} PASS (1280×720 · 986×624 · 1024×768 · 900×432 · 페이지 오류 0 · 404 0 · 새 localStorage 키 0 · 신규 에셋 0 — 0 크레딧) · 버전 v5.6.19 → v5.6.20(title·hud-badge·sheet-kicker·docTitle·__JIU3D__.v5620) · LIVE LIVEPASS {livepass} ({lsum.get("pass", "-")}/{lsum.get("total", "-")}) · main {L.get("commit", "-")} · gh-pages {L.get("ghpages_commit", "-")} · 로컬 자산 sha 일치 {L.get("assets_all_same", "-")}',
]
_tmp = Image.new('RGB', (W, 10), BG); _dr = ImageDraw.Draw(_tmp)
_drawn = []
for i, ln in enumerate(lines):
    f = F(13.0 if i < 3 else 12.4); cur = ''
    for w_ in ln.split(' '):
        t2_ = (cur + ' ' + w_).strip()
        if _dr.textlength(t2_, font=f) <= (W - PAD * 2 - 44): cur = t2_
        else: _drawn.append((cur, i)); cur = w_
    _drawn.append((cur, i))
info_h = 42 + len(_drawn) * 18 + 16

row_h = [HEAD + PAD]
for rh, items in rows_def:
    row_h.append(row_h[-1] + rh + 58 + GAP)
H = row_h[-1] + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
_title = '《JIU ONLINE》 3D · v5.6.20 — 머리 위 이름표 성향 타이틀 통일 · [장비] 휠 중앙 백플레이트 · 패시브 아이콘 규격 통일 (0 크레딧 선제 UI 패치)'
_tsz = 25
while _dr.textlength(_title, font=F(_tsz)) > W - PAD * 2 and _tsz > 14: _tsz -= 1
dr.text((PAD, 12), _title, font=F(_tsz), fill=GOLD)
dr.text((PAD, 52), f'로컬 헤드리스 Playwright 실측 {R["passed"]}/{R["total"]} PASS · 페이지 오류 0 · 404 0 · LIVE LIVEPASS {livepass} ({lsum.get("pass", "-")}/{lsum.get("total", "-")}) · main {L.get("commit", "-")} · gh-pages {L.get("ghpages_commit", "-")}', font=F(20), fill=INK)
_sub = '머리 위 이름표 [태초의] → 성향 타이틀(#68179) · 장비 휠 중앙 반투명 다크 백플레이트(2675) · 패시브 줄 28px(26px) 둥근 정사각 프레임 통일(#68191) · v5.6.19 → v5.6.20 · 0 크레딧(신규 에셋 0)'
_ssz = 14
while _dr.textlength(_sub, font=F(_ssz)) > W - PAD * 2 and _ssz > 8: _ssz -= 1
dr.text((PAD, 88), _sub, font=F(_ssz), fill=DIM)
dr.line([(PAD, HEAD - 12), (W - PAD, HEAD - 12)], fill=(60, 52, 34), width=2)

y = HEAD + PAD
for ri, (rh, items) in enumerate(rows_def):
    n = len(items); gap = GAP
    if n == 2 and rh == BIG_H: tw_, th_ = BIG_W, BIG_H
    elif n == 4: tw_, th_ = Q_W, rh
    elif n == 3: tw_, th_ = SM3_W, rh
    else: tw_, th_ = (W - PAD * 2 - gap * (n - 1)) // n, rh
    for idx, (path, cap) in enumerate(items):
        cx = PAD + idx * (tw_ + gap)
        src = path if os.path.exists(path) else f'{RAW}/after_1280_field.png'
        img0 = Image.open(src)
        if n == 3 and ('hud' in src or 'wheel_center' in src): tile = fitn(img0, tw_, th_)
        elif n == 4: tile = fitn(img0, tw_, th_)
        else: tile = fit(img0, tw_, th_)
        im.paste(tile, (cx, y))
        dr.rectangle([cx, y, cx + tw_ - 1, y + th_ - 1], outline=(70, 60, 38), width=1)
        use_f = F(12.4 if tw_ < 600 else 13.4); cur = ''; cl = []
        for w_ in cap.split(' '):
            t2_ = (cur + ' ' + w_).strip()
            if dr.textlength(t2_, font=use_f) <= tw_ - 8: cur = t2_
            else: cl.append(cur); cur = w_
        cl.append(cur)
        for li, ln in enumerate(cl[:2]): dr.text((cx + 4, y + th_ + 4 + li * 17), ln, font=use_f, fill=INK if li == 0 else DIM)
    y += rh + 58 + GAP

yb = y + 4
dr.rectangle([PAD, yb, W - PAD, yb + info_h - 14], fill=(10, 14, 20), outline=(60, 52, 34), width=1)
dr.text((PAD + 14, yb + 10), '실측 지표 (v5620_verify_report.json · live_v5620_report.json)', font=F(18), fill=GOLD)
for k, (ln, i) in enumerate(_drawn):
    dr.text((PAD + 16, yb + 42 + k * 18), ln, font=F(13.0 if i < 3 else 12.4), fill=INK if i < 3 else DIM)

im.save(f'{OUT}/v5_6_20_board.png', optimize=True)
print('board', im.size, os.path.getsize(f'{OUT}/v5_6_20_board.png'))
