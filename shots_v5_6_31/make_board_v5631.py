#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.31 최종 검수 보드 (v5_6_31_board.png) — 1900px 폭."""
from PIL import Image, ImageDraw, ImageFont
import json, os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_31'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
F = {s: ImageFont.truetype(FONT, s) for s in range(8, 65)}
FB_ = {s: ImageFont.truetype(FB, s) for s in range(8, 65)}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255); BLUE = (110, 170, 255)
W = 1900; HMAX = 14000
CANVAS = Image.new('RGB', (W, HMAX), BG); d = ImageDraw.Draw(CANVAS)
M = json.load(open(f'{OUT}/metrics_v5631.json', encoding='utf-8'))
Y = [0]
TIER_COL = {'unique': (255, 210, 90), 'common': (207, 214, 226), 'uncommon': (95, 224, 138), 'rare': (74, 162, 255), 'epic': (255, 77, 87), 'legend': (192, 124, 255)}


def text(x, y, s, size=17, fill=TXT, anchor='la', bold=False, maxw=None):
    size = int(round(size))
    if maxw:
        while size > 9 and d.textlength(s, font=(FB_ if bold else F)[size]) > maxw: size -= 1
    d.text((x, y), s, font=(FB_ if bold else F)[size], fill=fill, anchor=anchor)


def fit(im, w, h, bg=(10, 12, 18)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    out = Image.new('RGB', (w, h), bg); out.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return out


def raw(name): return Image.open(f'{RAW}/{name}').convert('RGB')


def paste_fit(im, x, y, w, h):
    p = fit(im, w, h); CANVAS.paste(p, (x, y)); d.rectangle([x, y, x + w, y + h], outline=LINE, width=1)


def caption(x, y, w, title, lines=(), tc=GOLD, tsz=20):
    text(x, y, title, tsz, tc, bold=True, maxw=w)
    for i, ln in enumerate(lines):
        text(x, y + 28 + i * 22, ln, 14.5, DIM, maxw=w)


def section(title, sub=None):
    y = Y[0]
    d.rounded_rectangle([24, y, W - 24, y + 56], radius=10, fill=(28, 34, 48), outline=(200, 155, 60), width=2)
    text(40, y + 8, title, 26, GOLD, bold=True, maxw=1210)
    if sub: text(W - 40, y + 24, sub, 13.5, DIM, anchor='ra', maxw=600)
    Y[0] = y + 70


def bullets(x, y, lines, dy=27, size=15.5):
    for i, (s, col, bold) in enumerate(lines):
        text(x, y + i * dy, s, size, col, bold=bold, maxw=W - 48 - (x - 24) - 24)


# ═══════════ 헤더 ═══════════
H0 = 138
d.rounded_rectangle([0, 0, W, H0], fill=(16, 20, 30))
text(40, 14, '《JIU ONLINE》 3D · v5.6.31 최종 검수 보드', 44, GOLD, bold=True)
text(40, 72, '0 크레딧 (images 0 · Tripo 0 · videos 0) · 기준 라이브 v5.6.30 (047e32a) → v5.6.31 · 로컬 Playwright 1280×720 · 콘솔 오류 0 · 404 0', 15.5, DIM, maxw=1050)
text(W - 40, 100, '2D 망토 3인 · 전 등급 아이콘 42 · D안 스킬 도감 · [내 아이템] 전 스킬북 · 그림자 소환 · P0 2건', 15, TEAL, anchor='ra')
Y[0] = H0 + 16

# ═══════════ ① 2D 로열 망토 3인 ═══════════
section('① 전설 3인 2D 로열 망토 전신 누끼 교체 — 벨라 · 카이엔 · 아린 (#75286)', 'assets/fullbody_2d/fb_{bella,kaien,arin}_cutout.webp · 864×1152 RGBA · ?v=5631')
y = Y[0]
cards = [('bella', '벨라 · 화염 마법사', '#ff8a3d'), ('kaien', '카이엔 · 뇌창 기사', '#4aa2ff'), ('arin', '아린 · 대마법사', '#c07cff')]
cw = (W - 48 - 40) // 3
for i, (k, label, col) in enumerate(cards):
    x = 24 + i * (cw + 20); cy = y
    d.rounded_rectangle([x, cy, x + cw, cy + 470], radius=12, fill=PANEL, outline=LINE, width=2)
    im = Image.open(f'{ROOT}/assets/fullbody_2d/fb_{k}_cutout.webp').convert('RGBA')
    bgp = Image.new('RGBA', im.size, (18, 22, 32, 255)); comp = Image.alpha_composite(bgp, im).convert('RGB')
    paste_fit(comp, x + 14, cy + 12, cw - 28, 390)
    text(x + 18, cy + 412, label, 19, col, bold=True)
    text(x + 18, cy + 438, f'fb_{k}_cutout.webp · sha16 {M["cut_sha"][k]} == 원본 {M["src_sha"][k]}  {"✓" if M["cut_sha"][k] == M["src_sha"][k] else "✗"}', 12.5, DIM, maxw=cw - 36)
Y[0] = y + 486
bullets(30, Y[0], [
    (f'FUSION_2D_META 실측 갱신 — bella cx 0.5087·cw 0.9086 / kaien cx 0.5127·cw 0.8889 / arin cx 0.5110·cw 0.8646 (망토로 넓어진 bbox 반영) · 브라우저 로드 864×1152 ×3 PASS · 2D + 3D 망토 전설 5/5 통일 (엘린·모르가스 기존 보유)', TEAL, False),
    ('※ 3D 정품 마스터 망토(cape_master_opt · 이중 견장 문제)는 v5.6.31 제외 → v5.6.32 순수 천 망토 v2 5인 장착으로 이월 (아래 ⑨ 메모) · v5.6.30 얇은 천 망토는 무수정 보존', GOLD, False),
])
Y[0] += 68

# ═══════════ ② 전 등급 아이콘 42종 ═══════════
section('② 전 등급 풀컬러 스킬 아이콘 100% 연결 — 신규 24종 + 기존 18종 = 도감 42종 (#75017 · #75044 · #75214)', 'HERO_ICON_VER 5627 → 5631 · 42/42 naturalWidth 256 로드 PASS')
y = Y[0]
cat = M['info'] and None
# catalog from module source via metrics? load from a saved json if exists; else reconstruct from codex rowsAll
rows = M['codex']['rowsAll']
colw = (W - 48) // 7
rowh = 88
for idx, r in enumerate(rows[:42]):
    cx = 24 + (idx % 7) * colw; cy = y + (idx // 7) * rowh
    url = r['img'].split('/assets/')[-1].split('?')[0] if r.get('img') else None
    # tier from text tail
    tname = r['txt'].split(' | ')[-1].strip()
    tkey = {v: k for k, v in {'고유': 'unique', '일반': 'common', '매직': 'uncommon', '희귀': 'rare', '영웅': 'epic', '전설': 'legend'}.items()}.get(tname, 'common')
    col = TIER_COL.get(tkey, DIM)
    d.rounded_rectangle([cx, cy, cx + colw - 6, cy + rowh - 6], radius=8, fill=(16, 20, 28), outline=(col[0] // 2 + 40, col[1] // 2 + 40, col[2] // 2 + 40), width=2)
    if url and os.path.exists(f'{ROOT}/assets/{url}'):
        ic = Image.open(f'{ROOT}/assets/{url}').convert('RGBA')
        bgp = Image.new('RGBA', ic.size, (8, 10, 16, 255)); ic = Image.alpha_composite(bgp, ic).convert('RGB')
        CANVAS.paste(ic.resize((52, 52), Image.LANCZOS), (cx + 8, cy + 12))
    nm = r['txt'].split(' | ')[0].split(tname)[0].replace('습득', '').replace('미습득', '').strip()
    text(cx + 66, cy + 10, nm[:6], 13, col, bold=True, maxw=colw - 72)
    text(cx + 66, cy + 32, tname, 11, DIM)
    text(cx + 66, cy + 50, os.path.basename(url or '')[:15], 9, (120, 130, 148), maxw=colw - 72)
    jt = r['txt'].split(' | ')[1] if ' | ' in r['txt'] else ''
    jt = jt.split(' · ')[0]
    text(cx + 66, cy + 64, jt[:9], 9, (140, 150, 168), maxw=colw - 72)
Y[0] = y + 6 * rowh + 6
bullets(30, Y[0], [
    ('KS 4종 → 매직·희귀·영웅·전설 아이콘 통일 · 네크로 3종 → rare_dead_grasp / epic_wraith_burst / leg_soul_lord 통일 · 엘린 정밀 사격(magic_precision_shot) · 연환 단검 · 회오리 창 · 파천 창격 매핑', TEAL, False),
    ('전설 8종: 운명 절단 · 메테오(영웅→전설 승격 #75044) · 폭풍 난사 · 정조준 일격 · 심판의 낱뢰 · 빛의 크레센도 · 천공 관통창 · 혼백의 군주 + 「그림자 소환」 leg_shadow_summon.webp', TEAL, False),
])
Y[0] += 66

# ═══════════ ③ D안 통합 휠 스킬 도감 ═══════════
section('③ D안 장비·스킬 통합 휠 — 스킬 도감 «내 직업» 기본 필터 + 등급 탭(일반·매직·희귀·영웅·전설) + 전체 도감 42 (#75100 · #76048 · #76062)', '검성 15행(내 직업) → 전체 42행 → 전설 9행 · D안 겹침 0 · 구 「그림자 비기」 DOM 0')
y = Y[0]
w3 = (W - 48 - 40) // 3; h3 = int(w3 * 720 / 1280)
paste_fit(raw('ver_wheel_codex_mine.png'), 24, y, w3, h3)
paste_fit(raw('ver_wheel_codex_legend.png'), 24 + (w3 + 20), y, w3, h3)
paste_fit(raw('ver_wheel_codex_learned.png'), 24 + 2 * (w3 + 20), y, w3, h3)
cy = y + h3 + 8
caption(24, cy, w3, 'A. «내 직업 15» 기본 필터 (검성)', [f'탭: 내 직업 15 · 고유 10 · 일반 5 · 매직 5 · 희귀 6 · 영웅 7 · 전설 9 · 전체 도감 42', '밝은 줄 = 습득 · 미습득도 아이콘·설명·등급·직업 열람'])
caption(24 + (w3 + 20), cy, w3, 'B. 전설 탭 9행 + 그림자 소환 상세', ['검성(기사·검사) : [마법사·세이렌 전용] 비활성 안내', 'desc 「일어나라」·레벨 차 보정 문구 노출'])
caption(24 + 2 * (w3 + 20), cy, w3, 'C. 세이렌 리더 — [배우기] → 습득 완료', ['전설 「그림자 소환」 D안 [배우기] 로 학습 · 스킬북 x1 소모', '4번째 칸 장착(보라 아이콘) · 보유 스킬북 목록 통일(그림자 비기 0)'])
Y[0] = cy + 86

# ═══════════ ④ [내 아이템] 스킬북 탭 ═══════════
section('④ [내 아이템] 스킬북 탭 — 일반·매직·희귀·영웅·전설 공용 스킬북 32종 1권씩 지급 + [배우기] (#75112 · #76034)', '지급 56종(공용 32 + 합성 재료 24) · 캐릭터당 3칸 · 직업 제한 검사')
y = Y[0]
w2 = (W - 48 - 20) // 2; h2 = int(w2 * 720 / 1280)
paste_fit(raw('ver_bag_books.png'), 24, y, w2, h2)
paste_fit(raw('ver_bag_learn.png'), 24 + w2 + 20, y, w2, h2)
cy = y + h2 + 8
caption(24, cy, w2, 'A. 스킬북 탭 — 등급별 32권 (일반 5 · 매직 5 · 희귀 6 · 영웅 7 · 전설 9)', ['캐릭터 선택 칩 · 클래스 비호환은 «OO 전용» 비활성 · 보유 ×1'])
caption(24 + w2 + 20, cy, w2, 'B. 아린(마법사) — 연쇄 번개 UI [배우기] + 작열·메테오', ['습득: new_scorch · new_chain_lightning · meteor → 슬롯 [차원 균열, 작열, 연쇄 번개, 메테오]'])
Y[0] = cy + 86

# ═══════════ ⑤ 전설 그림자 소환 + 레벨 보정 ═══════════
section('⑤ 전설 「그림자 소환 (일어나라)」 정식 액티브 + 레벨 차 보정 실측 (#75168~#75228)', '저렙 +2%/Lv(상한 +30%) · 고렙 -4%/Lv(하한 40%) · 기본 110% · 60초 · 보스/정예 제외 최근 2시간 최강 1마리')
y = Y[0]
w3s = (W - 48 - 40) // 3; h3s = int(w3s * 720 / 1280)
paste_fit(raw('ver_shadow_summon.png'), 24, y, w3s, h3s)
paste_fit(raw('ver_shadow_attack.png'), 24 + w3s + 20, y, w3s, h3s)
st = M['shadow_scale_table']
sw = M['shadow_buff']['lastShadow']; hi = M['shadow_high']['lastShadow']
table = ['보정 공식 실측 (A.v5631.shadowScale):',
         f'· Lv30→Lv20 (낮은 소환) +2%/Lv → levelMul {st["up"]["levelMul"]} · mul {st["up"]["mul"]} ({st["up"]["effectivePct"]}%)',
         f'· Lv30→Lv10 (+20Lv) 상한 → levelMul {st["upCap"]["levelMul"]} · mul {st["upCap"]["mul"]} ({st["upCap"]["effectivePct"]}%) capped {st["upCap"]["capped"]}',
         f'· Lv20→Lv20 동급 → mul {st["same"]["mul"]} ({st["same"]["effectivePct"]}%)',
         f'· Lv20→Lv24 (높은 소환) -4%/Lv → levelMul {st["down"]["levelMul"]} · mul {st["down"]["mul"]} ({st["down"]["effectivePct"]}%)',
         f'· Lv20→Lv40 (-20Lv) 하한 → levelMul {st["downFloor"]["levelMul"]} · mul {st["downFloor"]["mul"]} ({st["downFloor"]["effectivePct"]}%) floorHit {st["downFloor"]["floorHit"]}',
         f'실전 ① Lv20 세이렌 + Lv10 슬라임 기억 → mul {sw["mul"]} · atk {sw["stats"]["atk"]} · hp {sw["stats"]["hpMax"]} · stepShadow 40틱 공격 {M["shadow_attack"]["units"][0]["hits"]}회 명중',
         f'실전 ② Lv20 세이렌 + Lv40 고블린 기억 → mul {hi["mul"]} ({hi["effectivePct"]}%) floorHit {hi["floorHit"]} · atk {hi["stats"]["atk"]} · hp {hi["stats"]["hpMax"]}']
bx = 24 + 2 * (w3s + 20)
d.rounded_rectangle([bx, y, W - 24, y + h3s], radius=12, fill=PANEL, outline=LINE, width=2)
for i, ln in enumerate(table):
    text(bx + 16, y + 16 + i * 36, ln, 15, GOLD if i == 0 else TXT, bold=(i == 0), maxw=W - 24 - bx - 32)
cy = y + h3s + 8
caption(24, cy, w3s, 'A. 세이렌 전설 「그림자 소환」 시전 — 보라 소환진', ['처치 기억(슬라임) 하수인 소환 · 60초 · MP 16 · 쿨 20초'])
caption(24 + w3s + 20, cy, w3s, 'B. 소환수 실전 자동 공격', [f'stepShadow 40틱 → 고블린 명중 {M["shadow_attack"]["units"][0]["hits"]}회 · 습득 직업: 마법사·세이렌 전용 (#76034)'])
Y[0] = cy + 74

# ═══════════ ⑥ 공용 스킬 시전 + 플립북 ═══════════
section('⑥ 일반·매직 플립북 10종 assets/vfx 내장 · 프리로드 · 공용 스킬 시전 연동 (#74453 · #75017)', '10/10 로드(1024×1024) · 매직 「작열」 시전 시 v5631_new_scorch 플립북 0.85wu 재생')
y = Y[0]
w2 = (W - 48 - 20) // 2; h2 = int(w2 * 720 / 1280)
paste_fit(raw('ver_cast_scorch.png'), 24, y, w2, h2)
fx = M['cast']['scorch'].get('fx') or []
ch = M['cast']['chain'].get('lastCast') or {}
mt = M['cast']['meteor'].get('lastCast') or {}
d.rounded_rectangle([24 + w2 + 20, y, W - 24, y + h2], radius=12, fill=PANEL, outline=LINE, width=2)
lines = ['공용 스킬 시전 실측 (A.v5631.castNow → 실게임 dealAllyHit 경로):',
         f'· 매직 「연쇄 번개」 — 주 대상 + 반경 2.4wu 확산 {len(ch.get("hits", []))}명 피격 (skillPow {ch.get("skillPow")})',
         f'· 매직 「작열」 — 반경 {M["cast"]["scorch"].get("lastCast", {}).get("radius")}u · 플립북 {fx[0]["sheet"] if fx else "없음"} {fx[0]["sizeWu"] if fx else ""}wu',
         f'· 전설 「메테오」 — {mt.get("name")} · 반경 {mt.get("radius")}u · 주 대상 추가 {mt.get("extraMain")} + skillPow',
         '',
         '일반 5/5 + 매직 5/5 플립북 10장 (assets/vfx/*_sheet_4x4.webp):',
         '· 일반: smash 0.75 · shadow_dagger 0.65 · piercing_arrow 0.85 · fireball 0.70 · piercing_thrust 0.85',
         '· 매직: steel_vortex 1.20 · twin_dagger(연환 단검) 0.80 · precision_shot 1.00 · scorch 0.85(시전) · whirl_spear 1.05',
         '',
         f'로드 실측: {sum(1 for f in M["info"]["flipbooks"] if f["loaded"])}/{len(M["info"]["flipbooks"])}장 1024×1024 프리로드 완료 (v5630Preload 연동)']
for i, ln in enumerate(lines):
    text(24 + w2 + 20 + 16, y + 16 + i * 34, ln, 15, GOLD if i == 0 else TXT, bold=(i == 0), maxw=w2 - 32)
Y[0] = y + h2 + 16

# ═══════════ ⑦ P0 ① 고블린 동굴 입구 → boss_island ═══════════
section('⑦ [P0] ① 태초의 섬 「고블린 동굴 입구 → 보스룸(boss_island) 포탈」 — 투명 walk=0 제거 · 3.0wu 통로 · 실보행 입장 PASS (#75836·#75841·#75850·#75861·#75877·#75880)', 'walkable_mask.png 교정 (0 크레딧) · A* 158셀 경로 캡슐 · 1369개 스페클 42,001px 제거')
y = Y[0]
w2 = (W - 48 - 20) // 2; h2 = int(w2 * (2744 / 3388))
paste_fit(raw('overlay_before_small.png'), 24, y, w2, h2)
paste_fit(raw('overlay_after_small.png'), 24 + w2 + 20, y, w2, h2)
cy = y + h2 + 6
caption(24, cy, w2, 'BEFORE — 빈 땅에 흩어진 투명 walk=0 (빨강) · 캠프-포탈 사이 수십 곳 병목', ['배경 이미지 + walk=0 반투명 오버레이 · 노랑 CAMP · 청록 PORTAL'])
caption(24 + w2 + 20, cy, w2, 'AFTER — 실제 절벽·계곡·성벽만 남김 + 3.0wu 직통 통로 개방', ['스페클 성분 1369개/42,001px 제거 · 병목 2,612px 최소 확장 · 구간 walk=0 비율 9.64% → 5.60%'])
Y[0] = cy + 78
y = Y[0]
w3 = (W - 48 - 40) // 3; h3 = int(w3 * 720 / 1280)
paste_fit(raw('ver_portal_start_camp.png'), 24, y, w3, h3)
paste_fit(raw('pass_portal_decision.png'), 24 + w3 + 20, y, w3, h3)
paste_fit(raw('pass_boss_island_entry.png'), 24 + 2 * (w3 + 20), y, w3, h3)
cy = y + h3 + 6
pw = M['portal_walk']
caption(24, cy, w3, 'A. 고블린 동굴 입구 캠프 (uv 0.18572, 0.55577) 출발', ['자동 이동으로 보스룸 포탈까지 직선 주행 — 막힘 0'])
caption(24 + w3 + 20, cy, w3, 'B. 포탈 도달 → 보스전 직접 확인 모달 「입장한다 / 지금은 보류」', [f'실측: {pw["elapsed"]}초 만에 포탈 r=0.62wu 진입 · 도달 거리 {pw["trail"][-1]["dist"]}wu'])
caption(24 + 2 * (w3 + 20), cy, w3, 'C. 「입장한다」 → boss_island 입장 PASS', [f'map = {pw["end"]["map"]} · passed = {pw["passed"]} · 콘솔 오류 0'])
Y[0] = cy + 80

# ═══════════ ⑧ P0 ③ 백은의 성채 킹 버그베어 ═══════════
section('⑧ [P0] ③ 백은의 성채 「킹 버그베어」 HP바 오표시 교정 + 미니맵 보스 왕관 핀 + 포탈 주변 마스크 (#75909)', '필드 보스는 교전/반경 13wu 안에서만 · 편성 2/2 겹침 0% · to_boss_gate·to_spider_corridor walk=0 0')
y = Y[0]
w3 = (W - 48 - 40) // 3; h3 = int(w3 * 720 / 1280)
paste_fit(raw('ver_citadel_nw_hill.png'), 24, y, w3, h3)
paste_fit(raw('ver_citadel_boss_near.png'), 24 + w3 + 20, y, w3, h3)
paste_fit(raw('ver_citadel_boss_narrow841.png'), 24 + 2 * (w3 + 20), y, w3, h3)
cy = y + h3 + 6
nw = M['boss_bar_nw']; nr = M['boss_bar_near']; nn = M['boss_bar_narrow841']
caption(24, cy, w3, 'A. 북서 바위 언덕 (u 0.14, v 0.19) — HP바 숨김', [f'shown {nw["shown"]} · 보스와 거리 {nw["dist"]}wu · 미니맵 왕관 핀 {len(nw["pins"])}개(킹 버그베어·모르가나)'])
caption(24 + w3 + 20, cy, w3, 'B. 보스 곁 (2.5wu) — HP바 표시 · 편성 2/2 겹침 0%', [f'shown {nr["shown"]} · {nr["name"]} {nr["lv"]} · 편성 겹침 {nr["ovParty"]}% · HUD 겹침 {nr["ovHud"]}%'])
caption(24 + 2 * (w3 + 20), cy, w3, 'C. 841×673 가로(폴드8 내부 폭) — 자동 하강 · 겹침 0%', [f'shown {nn["shown"]} · top {nn["styleTop"]} · 편성 겹침 {nn["ovParty"]}% · HUD 겹침 {nn["ovHud"]}%'])
Y[0] = cy + 80

# ═══════════ ⑨ NPC 이름표 + 마을 ═══════════
section('⑨ 마을 NPC 고유 이름 구분 — ① 미나·도현·철수 / ③ 엘레나·비비안·아린·마르쿠스 (#74952 · #74954)', 'town_npcs_data.js name/nameplate/title · 라이브 이름표 실측')
y = Y[0]
w2 = (W - 48 - 20) // 2; h2 = int(w2 * 720 / 1280)
paste_fit(raw('ver_npc_citadel_names.png'), 24, y, w2, h2)
d.rounded_rectangle([24 + w2 + 20, y, W - 24, y + h2], radius=12, fill=PANEL, outline=LINE, width=2)
lines = ['① 태초의 섬 (talking_island):',
         '· 물약 상인 미나 (ti_potion) · 스킬북 상인 도현 (ti_skillbook)',
         '· 무기 상인 철수 (ti_weapon) · 주문서 상인 이린 (ti_scroll, 유지)',
         '',
         '③ 백은의 성채 (silver_citadel) — 라이브 실측:',
         '· 물약 상인 엘레나 (sc_potion) · 스킬북 상인 비비안 (sc_skillbook)',
         '· 주문서 상인 아린 (sc_scroll) · 무기 상인 마르쿠스 (sc_weapon)',
         '',
         '③ 포탈 주변 walk 마스크 실측·교정:',
         f'· to_boss_gate (u .8929, v .246) — blocked {M["mask_silver"]["to_boss_gate"]["blocked_before"]} → {M["mask_silver"]["to_boss_gate"]["blocked_after"]} (근접 1.5wu {M["mask_silver"]["to_boss_gate"]["blocked_near_before"]} → 0)',
         f'· to_spider_corridor (u .0908, v .2989) — blocked {M["mask_silver"]["to_spider_corridor"]["blocked_before"]} → {M["mask_silver"]["to_spider_corridor"]["blocked_after"]} (근접 {M["mask_silver"]["to_spider_corridor"]["blocked_near_before"]} → 0)',
         f'· 은빛 성채 스페클 {M["mask_silver"]["cleared_components"]}개 / {M["mask_silver"]["cleared_px"]}px 제거 · 포탈 반경 1.25wu 클린']
for i, ln in enumerate(lines):
    text(24 + w2 + 20 + 16, y + 16 + i * 32, ln, 14.5, GOLD if (i == 0 or '③ 백은' in ln) else TXT, bold=(i == 0), maxw=w2 - 32)
Y[0] = y + h2 + 18

# ═══════════ ⑩ 이월 + 검증 요약 ═══════════
section('⑩ v5.6.32 이월 사항 · 검증 요약', 'LIVEPASS · 콘솔 오류 0 · HTTP 404 0')
y = Y[0]
d.rounded_rectangle([24, y, W - 24, y + 168], radius=12, fill=PANEL, outline=LINE, width=2)
lines = ['v5.6.32 이월 — 3D 정품 마스터 로열 망토: 기존 cape_master_opt.glb(금속 견갑·하이칼라)는 «이중 견갑» 문제로 v5.6.31 제외(#75542·#75547) → 순수 천 망토 cape_cloth_v2 제작 후 전설 5인(아린·엘린·모르가스·벨라·카이엔) 장착 예정.',
         '   · 카이엔 망토 안감 진홍(#7a1019~#8c1420 #75502) · 견장 돌출 0% 전설 5인(#75518·#75530)은 순수 천 망토 v2와 함께 v5.6.32에서 반영. v5.6.31은 v5.6.30 기존 얇은 천 망토(모르가스·엘린·아린) 무수정 보존.',
         '검증 요약 — 42종 스킬 도감 · 아이콘 42/42 로드 · 2D 누끼 3/3 864×1152 · 플립북 10/10 · [내 아이템] 스킬북 56행(공용 32) · D안 기본 «내 직업» 15행/전체 42행/전설 9행 · D안 measure 겹침 0 · 아린 3스킬 습득·4칸 장착·시전(연쇄3·작열 플립북·메테오) · 그림자 소환 보정표 6/6 + 실전 공격 · 보스룸 실보행 PASS ·',
         '   · 백은 성채 HP바 NW 숨김 / 보스 근처 표시·겹침 0% / 673px 겹침 0% · 미니맵 보스 핀 2개 · NPC 이름표 8/8 · 로컬 콘솔 오류 0 · 404 0 · 0 크레딧.']
for i, ln in enumerate(lines):
    text(40, y + 14 + i * 36, ln, 14.5, GOLD if i == 0 else TXT, bold=(i == 0), maxw=W - 80)

H = Y[0] + 190
final = CANVAS.crop((0, 0, W, H))
final.save(f'{OUT}/v5_6_31_board.png')
print('board', final.size)
# 분할 검수용
for i in range((H + 1199) // 1200):
    final.crop((0, i * 1200, W, min(H, (i + 1) * 1200))).save(f'{OUT}/_work/board_part{i+1}.png')
print('parts', (H + 1199) // 1200)
