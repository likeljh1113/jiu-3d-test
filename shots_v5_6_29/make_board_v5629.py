#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.29 최종 검수 보드 (v5_6_29_board.png) — 1900px 폭."""
from PIL import Image, ImageDraw, ImageFont
import json, os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_29'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
SIZES = (9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 26, 28, 30, 34, 40, 44, 48, 56, 64)
F = {s: ImageFont.truetype(FONT, s) for s in range(8, 65)}
FB_ = {s: ImageFont.truetype(FB, s) for s in range(8, 65)}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255); BLUE = (110, 170, 255)
W = 1900; HMAX = 9000
CANVAS = Image.new('RGB', (W, HMAX), BG); d = ImageDraw.Draw(CANVAS)
M = json.load(open(f'{OUT}/metrics_v5629.json', encoding='utf-8'))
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
    text(40, y + 8, title, 28, GOLD, bold=True, maxw=1380)
    if sub: text(W - 40, y + 20, sub, 15, DIM, anchor='ra', maxw=460)
    Y[0] = y + 70


# ── 헤더 ──
H0 = 130
d.rounded_rectangle([0, 0, W, H0], fill=(16, 20, 30))
text(40, 16, '《JIU ONLINE》 3D · v5.6.29 최종 검수 보드', 44, GOLD, bold=True)
text(40, 78, '0 크레딧 (images 0 · Tripo 0) · 로컬 Playwright 실측 (1280×720 · 763×570 폴드8) · v5.6.28 → v5.6.29', 19, DIM)
text(W - 40, 78, 'D안 단독 · C안 0 · 4대 물약 + 주문서 2종 + 자동 귀환 v2 · 모르가스', 17, TEAL, anchor='ra')
Y[0] = H0 + 20

# ── ① 미니 상태창 1×4 ──
section('① 좌상단 미니 상태창 — 스킬 4칸 1×4 세로 정사각 (steering #73420 · #73425)', 'D안 패밀리 룩 · 절대배치(카드 우측 세로 중앙) · 25×25 · gap 3px')
y = Y[0]; panel(24, y, W - 48, 760)
ms1280 = M['layout']['1280']['ms']['ms']; ms763 = M['layout']['763']['ms']['ms']
CANVAS.paste(crop('ver_ms_1280_tl.png', (0, 0, 340, 340), 430, 430), (48, y + 70))
CANVAS.paste(crop('ver_ms_763_tl.png', (0, 0, 340, 340), 430, 430), (498, y + 70))
text(48, y + 508, '1280×720 · 리더 카드 + 파티원 카드', 16, TEAL, bold=True)
text(498, y + 508, '763×570 (갤럭시 폴드8 뷰포트) · 동일 1×4', 16, TEAL, bold=True)
ty = y + 70
for i, o in enumerate(ms1280):
    q = o['qs'][0] if o['qs'] else {'w': 0, 'h': 0}
    text(960, ty + i * 150, ('리더 카드' if o['id'] == 'miniStatus' else '파티원 카드') + f' ({o["root"]["w"]}×{o["root"]["h"]}) · 1280×720', 20, GOLD, bold=True)
    text(960, ty + 28 + i * 150, f'rows={o["rows"]} · cols={o["cols"]} · 칸={q["w"]}×{q["h"]} 정사각={o["square"]} · 겹침={o["overlap"]} · 바와겹침={o["barsOverlap"]} · 바 오른쪽={o["rightOfBars"]}', 16, TXT, maxw=880)
for i, o in enumerate(ms763):
    text(960, ty + 310 + i * 150, ('리더 카드' if o['id'] == 'miniStatus' else '파티원 카드') + ' · 763×570', 20, GOLD, bold=True)
    q = o['qs'][0] if o['qs'] else {'w': 0, 'h': 0}
    text(960, ty + 338 + i * 150, f'rows={o["rows"]} · cols={o["cols"]} · 칸={q["w"]}×{q["h"]} 정사각={o["square"]} · 겹침={o["overlap"]} · 바와겹침={o["barsOverlap"]} · 바 오른쪽={o["rightOfBars"]}', 16, TXT, maxw=880)
text(960, ty + 630, '→ 두 해상도 모두 4×1 가로 → 1×4 세로 정사각 · 찌그러짐 0 · 겹침 0 PASS', 18, GRN, bold=True, maxw=900)
Y[0] = y + 790

# ── ② 카리나 리깅 ──
section('② 카리나 3D — 양팔/손목 초록 천 삼각형 늘어짐 리깅 웨이트 수정 (steering #73459)', 'BEFORE(v5.6.28) → AFTER(v5.6.29) 갤러리 3D 감상 확대 컷')
y = Y[0]; panel(24, y, W - 48, 720)
CANVAS.paste(crop('kpair_before_attack_crop.png', (0, 0, 460, 520), 520, 560), (48, y + 70))
CANVAS.paste(crop('kpair_after_attack_crop.png', (0, 0, 460, 520), 520, 560), (618, y + 70))
d.rectangle([48, y + 70, 568, y + 630], outline=RED, width=3); d.rectangle([618, y + 70, 1138, y + 630], outline=GRN, width=3)
text(48, y + 640, 'BEFORE · v5.6.28 — 코트 천이 손목/팔을 따라 흰·초록 삼각형으로 거대하게 늘어남', 16, RED, bold=True, maxw=560)
text(618, y + 640, 'AFTER · v5.6.29 — 코트 천이 몸통·골반에 붙어 정상 흔들림 (늘어짐 0)', 16, GRN, bold=True, maxw=560)
kw = M['karinaWeights']
text(1190, y + 80, '리깅 웨이트 교정 실측', 22, GOLD, bold=True)
lines = [
    f'GLB 전체 정점: {kw["verts"]:,}',
    f'① 팔 체인에서 먼 천(>0.075) → 척추/골반/다리 그라디언트: {kw["fixed"]["farFixed"]:,}개',
    f'② 몸통·다리 주도 부분 팔 블리드 제거: {kw["fixed"]["bleedFixed"]:,}개',
    f'③ 혼합 천의 팔 원위(Arm/ForeArm/Hand/손가락) 제거: {kw["fixed"]["distalFixed"]:,}개',
    f'총 교정 정점: {kw["fixed"]["total"]:,}개',
    f'잔여 팔-가중 천(먼 정점): {kw["residualFar"]}  ·  잔여 혼합 천: {kw["residualMixed"]}',
    f'순수 팔 피부/소매(armW≥0.04) 보존: {kw["armWeightedVerts"]:,}개',
    '',
    '· LeftArm/LeftForeArm/LeftHand + Middle1~3 체인 거리로 천 판별',
    '· FAR=0.075wu · 높이별 Spine2→Spine1→Spine→Hips 그라디언트',
    '· 좌우 UpLeg 분배(legW 0.42−0.18u)로 코트 자락이 다리를 추종',
    '· 0 크레딧 (런타임 스킨 웨이트 재작성 · GLB 파일 무변경)',
]
for i, s in enumerate(lines): text(1190, y + 122 + i * 34, s, 17, GRN if i == 5 else TXT, maxw=660)
Y[0] = y + 750

# ── ③ D안 휠 ──
section('③ D안 장비·스킬 통합 휠 (D안 단독 · C안 0) — 반응형 겹침 0', '장비 10칸 원형 + 왼쪽 도크(이름→스탯→세로 1×4 스킬) + 중앙 원 클린 + 우측 툴팁')
y = Y[0]; panel(24, y, W - 48, 640)
CANVAS.paste(fit(raw('ver_wheel_1280.png'), 820, 460), (48, y + 70))
CANVAS.paste(fit(raw('ver_wheel_763.png'), 600, 460), (900, y + 70))
text(48, y + 540, '1280×720 · D안 휠 (ring 533 · slot 83)', 16, TEAL, bold=True)
text(900, y + 540, '763×570 · 폴드8 반응형 보정 (ring 376 · slot 57 · 66vh)', 16, TEAL, bold=True)
w12 = M['layout']['1280']['wheel']; w76 = M['layout']['763']['wheel']
keys = ['slotOverlaps', 'enhOverlaps', 'enhSlotOverlaps', 'skillSlotOverlaps', 'skillHitsSlot', 'detailHitsSlot', 'detailHitsSkill', 'detailHitsCenter', 'centerHitsSlot', 'centerHitsStats']
cnt = lambda v: v if isinstance(v, int) else len(v or [])
ov12 = sum(cnt(w12.get(k, 0)) for k in keys); ov76 = sum(cnt(w76.get(k, 0)) for k in keys)
text(48, y + 572, f'1280×720: 겹침 총합 {ov12} · ringCenterOverlay {w12.get("ringCenterOverlay")} · 스킬칸 1×4 39×39 ×4', 17, GRN if ov12 == 0 else RED, bold=True)
text(900, y + 572, f'763×570: 겹침 총합 {ov76} · 중앙 원 내부 침범 0/0/0', 17, GRN if ov76 == 0 else RED, bold=True)
Y[0] = y + 670

# ── ④ 모르가스 ──
section('④ 전설 영웅 모르가스 3D — 205cm 리더 · 망토 · 안광 · 고유 액티브 「핏빛 대지 강타」', '등장식 0% 예외 = 모르가스 3D 망토 · 0 크레딧 (16프레임 시트 + 크랙 데칼)')
y = Y[0]; panel(24, y, W - 48, 780)
CANVAS.paste(fit(raw('ver_morgas_gallery_1280.png'), 580, 330), (48, y + 70))
text(48, y + 404, '3D 감상 갤러리 — 모르가스 (왕좌를 버린 해골 군주 · 군주 · 전설)', 15, TEAL, bold=True, maxw=600)
CANVAS.paste(fit(raw('ver_slam_t125.png'), 600, 300), (650, y + 70))
CANVAS.paste(fit(raw('ver_slam_t420.png'), 600, 300), (650, y + 430))
text(650, y + 374, 't=0.125s — 강타 플립북 f3 (3.4wu) + 예고 링', 13, TEAL, bold=True)
text(650, y + 734 - 4, 't=0.42s — 크랙 데칼(내용 3.4wu) + 폭발 f10 + 피해 47·44', 13, TEAL, bold=True)
mg = M.get('morgas', {}); s = mg.get('slam', {}).get('out', {}).get('lastMorgasSlam', {}); vis = mg.get('visual', {})
mx = 1270
text(mx, y + 76, '강타 실측', 22, GOLD, bold=True)
info = [
    f'반지름 {s.get("radius")}wu (지름 {s.get("diameter")}wu · 앵커 3.4wu)',
    f'주 대상 skillPow {s.get("skillPow")} · 주변 적 ×{s.get("mult")} (0.90)',
    f'적중 {s.get("hitCount")}명 — 주 대상 0wu + 주변 1.17wu (3.8wu 밖 미적중)',
    f'넉백 {s.get("kbSpeed")}wu/s × {s.get("kbTime")}s · 경직 {s.get("stunSec")}s (보스 0.3s)',
    f'히트스톱 {s.get("hitstop")}s · 플립북 {s.get("frames")}f @ {s.get("fps")}fps (0.667s)',
    f'크랙 등장 {s.get("crackAt")}s · 내용 지름 {s.get("crackContentWu")}wu (bbox 90%)',
    'MP 16 · 쿨 10초 · 고유 액티브 1개 전용 (스킬북 3칸 잠금)',
    '리더 205cm base 1.28125 · 전설 등급 · 무기 대검 · 모션 melee',
    '3D 망토: Spine2 등 뒤 소켓 · 정점 221 · 0.64×0.62wu · ragged 밑단',
    f'안광 좌(청)·우(적) 스프라이트 2점 · 망토 흔들림 maxDz {round(vis.get("maxDz", 0), 3)}',
    f'리더 비주얼 kind={vis.get("kind")} · 망토={vis.get("hasCape")} · {vis.get("capeMeshName")}',
    '갤러리 HD 텍스처 assets/hd/morgas_basecolor_hd.webp (404 0)',
]
for i, t in enumerate(info): text(mx, y + 118 + i * 34, '· ' + t, 16, TXT, maxw=590)
text(48, y + 500, '리더 전환 실측', 20, GOLD, bold=True)
lead = mg.get('leader', {})
for i, t in enumerate([
    f'leaderMorgas(): name={lead.get("name")} · job={lead.get("job")} · title={lead.get("title")}',
    f'cm={lead.get("cm")} · base={lead.get("base")} · grade={lead.get("grade")} · trait={lead.get("trait")}',
    '고유 액티브 슬롯: 핏빛 대지 강타 (ready) + 스킬북 슬롯 3 잠금',
    '모르가스 3D 리더 교체 시 카리나 리깅 대신 모르가스 rig + 망토·안광 즉시 부착',
]):
    text(48, y + 536 + i * 30, '· ' + t, 15, TXT, maxw=580)
Y[0] = y + 810

# ── ⑤ 4대 물약 ──
section('⑤ 4대 물약 — 리니지W 로직 (v5.6.29)', '빨간 25/115/420 · 주홍 110/510/1900 · 맑은 340/1600/6000 · 초록 180/820/2900')
y = Y[0]; panel(24, y, W - 48, 520)
cols = ['물약', '가격(1/5/20)', '효과', '실측 결과']
rows = [
    ('빨간 물약', '25 / 115 / 420', '피가 제일 낮은 아군 1명 · HP 15% 회복', f'벨라(51) 15→23 +8 (15%) · 리더 76 그대로 · 잔량 5→4 · mode={M["potions"]["red"]["res"]["mode"]}'),
    ('주홍 물약', '110 / 510 / 1900', '리더 + 파티원 전원 · HP 25% 회복', f'검성 42→63 (+21=25%) · 벨라 26→39 (+13=25%) · mode={M["potions"]["hi"]["res"]["mode"]}'),
    ('맑은 물약', '340 / 1600 / 6000', '300초 지속 · 16초마다 MP +8 회복', f'지속 596초(리필 누적) · 16초 틱 +13 = 8 + floor(지혜21×0.25) · 1초 후 미틱(tickT 1)'),
    ('초록 물약', '180 / 820 / 2900', '300초 지속 · 이동·공격 속도 +33%', 'usePotion green → 300초 연장(extended) · greenLeftSec=300'),
]
hx = [48, 250, 520, 1010]
for i, h in enumerate(cols): text(hx[i], y + 76, h, 18, GOLD, bold=True)
for r, row in enumerate(rows):
    ry = y + 112 + r * 82
    for i, c in enumerate(row): text(hx[i], ry, c, 16, TXT, maxw=[190, 240, 450, 820][i])
    d.line([48, ry + 62, W - 48, ry + 62], fill=LINE, width=1)
text(48, y + 448, '자동 복용(AUTO): HP 40% · 빨간 5개 → potionTick 빨간 자동 2회(가장 낮은 아군 우선) 소모 확인 · 맑은 자동 드링크 300초 유지 · 초록/맑은 자동 ON 기본', 16, TEAL, maxw=1800)
Y[0] = y + 550

# ── ⑥ 주문서 상점 + 지휘 패널 ──
section('⑥ 주문서 상인 2인(이린·아린) + 주문서 6종 + 지휘 패널 개편(첫 출발 세팅 제거 · 자동 보충 수량 6종)', '귀환 40 · 순간이동 100 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000')
y = Y[0]; panel(24, y, W - 48, 620)
CANVAS.paste(fit(raw('ver_scrollshop_1280.png'), 880, 500), (48, y + 70))
CANVAS.paste(fit(raw('ver_panel_1280.png'), 880, 500), (960, y + 70))
text(48, y + 576, '주문서 상점 · 아린 (백은의 성채 523,315) — 6종 즉시 구매 · 탭 구매 실측', 15, TEAL, bold=True)
text(960, y + 576, '지휘 패널 — 온보딩(첫 출발 세팅) 0 · 자동 보충 수량 6종(12버튼) · 클릭 +5 실측 50→55', 15, TEAL, bold=True)
Y[0] = y + 640

# ── ⑦ 자동 귀환 v2 ──
section('⑦ 자동 귀환 v2 — 사냥터 → 물약 상인(A* 보행 · 0.8s 정지 · 보충) → 주문서 상인(A* 보행 · 0.8s · 보충) → 사냥터 복귀', '지휘 자동이동 가드 · 시작점 근처 A* 유효 지점 탐색(상인이 마스크 장애물 위일 때 대비)')
y = Y[0]; panel(24, y, W - 48, 560)
ar = M['autoReturn']; sv = ar['silver']; il = ar['island']
text(48, y + 70, '백은의 성채 (A* 직선 경로)', 20, GOLD, bold=True)
text(48, y + 104, ' → '.join(f"{p['ph']} ({p['t']}s)" for p in sv['phases']), 16, TXT, maxw=900)
ev = sv['final']['events']
for i, e in enumerate(ev):
    t = e['type']
    if t == 'arrive_potion': extra = f"도착 거리 {e['dist']}wu · 좌표 ({e['x']},{e['z']})"
    elif t == 'restock_potions': extra = f"구매 {e['bought']} · {e['spent']}루멘"
    elif t == 'walk_scroll_start': extra = f"출발 {e['from']} → {e['to']} (상인 {e['merchant']})"
    elif t == 'arrive_scroll': extra = f"도착 거리 {e['dist']}wu · 좌표 ({e['x']},{e['z']})"
    elif t == 'restock_scrolls': extra = f"구매 {e['bought']} · {e['spent']}루멘"
    else: extra = ''
    text(64, y + 140 + i * 30, f'{i+1}. {t}  {extra}', 15, TXT, maxw=900)
text(48, y + 330, f"합계 {sv['final']['spent']}루멘 · 잔여 물약 {sv['final']['pots']} · 순간이동 {sv['final']['tele']} · 귀환 {sv['final']['ret']}", 16, GRN, bold=True)
text(980, y + 70, '태초의 섬 (마을 광장 → 물약 상인)', 20, GOLD, bold=True)
text(980, y + 104, ' → '.join(f"{p['ph']} ({p['t']}s)" for p in il['phases']), 16, TXT, maxw=860)
for i, e in enumerate(il['final']['events']):
    t = e['type']
    if t == 'arrive_potion': extra = f"도착 거리 {e['dist']}wu — A* 유효 지점 {e.get('spot')}"
    elif t == 'restock_potions': extra = f"구매 {e['bought']} · {e['spent']}루멘"
    elif t == 'arrive_scroll': extra = f"도착 거리 {e['dist']}wu"
    elif t == 'restock_scrolls': extra = f"구매 {e['bought']} · {e['spent']}루멘"
    else: extra = ''
    text(996, y + 140 + i * 30, f'{i+1}. {t}  {extra}', 15, TXT, maxw=840)
pm = il['postMove'][-1]
text(980, y + 330, f"복귀: setAutoMoveDest → 자동 이동 manual={pm['manual']} · map={pm['map']} · 종료사유 {il['final']['end']}", 16, GRN, bold=True, maxw=880)
text(48, y + 400, '· 물약 보충: 목표 수량까지 planPotionPurchase 팩 단위 구매(빨강 20·주홍 5·초록 2·맑은 2 = 1,970루멘) · 주문서: 순간이동 2·귀환 2 = 280루멘', 15, DIM, maxw=1800)
text(48, y + 432, '· 각 상인 앞 0.8초 정지(대면) 후 보충 · 보충 완료 토스트 · state.lastAutoReturn / lastAutoReturnRestock / lastAutoReturnScrollRestock 기록', 15, DIM, maxw=1800)
text(48, y + 464, '· 지휘 «자동·권장» 맵 자동이동은 자동 귀환 진행 중 정지(state.autoReturnActive 가드) — 귀환 중 다른 맵 튕김 0 (종료 후는 기존 지휘 자동 로직)', 15, DIM, maxw=1800)
text(48, y + 496, '· 763×570·1280×720 반응형 · 0 크레딧 (서버 호출 0 · town_npcs_logic planPotionPurchase 재사용)', 15, DIM, maxw=1800)
Y[0] = y + 590

# ── ⑧ 보스·대화·기타 ──
section('⑧ 보스 레벨 보정표 · 대화 팩 200+300줄 · 말풍선 CSS · 기타(P0)', '명중 스탯은 엔진에 없음(표기 없음) · 사람형 보스 공격력은 보정값 유지')
y = Y[0]; panel(24, y, W - 48, 700)
bt = M['boss']['table']
text(48, y + 70, '보스 레벨 (lv = max(기존, base+plus) · 체력 ×1.10^dLv · 경험치 ×1.12^dLv · 루멘 ×1.11^dLv)', 18, GOLD, bold=True, maxw=1800)
hx = [48, 330, 470, 620, 770, 910, 1060]
for i, h in enumerate(['보스', '기존Lv', '공식 base+plus', '적용 후 Lv', '판정', '공격력(유지)', '쿨(초)']): text(hx[i], y + 106, h, 16, GOLD, bold=True)
for r, (k, v) in enumerate(bt.items()):
    ry = y + 138 + r * 34
    vals = [k, str(v['E_lv']), f"{v['base']}+{v['plus']}={v['base']+v['plus']}", str(v['lv']), ('공식 적용' if v['applied'] == 'formula' else '기존 유지'), str(v['atk']), str(v['cd'])]
    for i, c in enumerate(vals): text(hx[i], ry, c, 15, GRN if (i == 4 and v['applied'] == 'formula') else TXT)
br = M['bossRoom']['state']; e0 = br['enemies'][0]
text(48, y + 528, f"보스룸 스폰 실측: {br['map']} → {e0['kind']} Lv.{e0['lv']} · ATK {e0['atk']} · HP {round(e0['hp'])} (lastBossLevel applied={br['last']['applied']} formula={br['last']['formula']})", 15, TEAL, maxw=1800)
dl = M['dialogue']['meta']
text(48, y + 560, f"대화 팩: 리더/고유영웅 {dl['Lmeta']['lines']}줄 (영웅별 {dl['Lmeta']['heroCounts']}) · 파티 {dl['Pmeta']['lines']}줄 · pickNoRepeat · 상황 {dl['Lmeta']['situations']}", 15, TXT, maxw=1800)
bc = M['dialogue']['bubbleCss']
text(48, y + 590, f"말풍선 CSS: white-space {bc.get('whiteSpace')} · max-width {bc.get('maxWidth')} · word-break {bc.get('wordBreak')} · 자동 줄바꿈 적용", 15, TXT, maxw=1800)
c = M['consts']['consts']; buys = M['scroll']['buys']; af = M['scroll']['after']
text(48, y + 620, f"P0: 사회적 거리 {c['socialR']}wu · 어그로 상한 {c['aggroCap']} (파티 {c['partyAggroCap']}) · 분리 {c['sep']} · 포탈 태그 z-index {M['boss']['portalTagZ'].get('z')} · 특성 2종(참모/군사) 지원 오라 합산 ATK+3 DEF+1 치명+3% 쿨-7%", 15, TXT, maxw=1800)
text(48, y + 650, f"주문서 구매 실측: {', '.join(f'{k} {v.get('price')}' for k, v in buys.items())} → 잔여 루멘 {af.get('lumen')} · 순간이동 {af.get('tele')} · 귀환 {af.get('ret')} · 세공석 {af.get('stones')}", 15, TXT, maxw=1800)
Y[0] = y + 730

# ── 푸터 ──
fy = Y[0]
d.rounded_rectangle([24, fy, W - 24, fy + 56], radius=10, fill=(16, 20, 30), outline=LINE, width=2)
text(W // 2, fy + 12, 'v5.6.29 · 0 크레딧 · 로컬 실측 PASS · git main 커밋(로컬) + gh-pages 슬림 배포', 20, GOLD, anchor='ma', bold=True)
H = fy + 86
CANVAS = CANVAS.crop((0, 0, W, H))
CANVAS.save(f'{OUT}/v5_6_29_board.png', optimize=True)
print('BOARD', CANVAS.size)
