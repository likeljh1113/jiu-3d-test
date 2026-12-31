#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.34 검수 보드 — v5_6_34_board.png"""
import os, json, math
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = f'{HERE}/raw'
WORK = f'{HERE}/_work'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
SERIF = '/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf'
W = 1760
PAD = 30
BG = (10, 12, 16)
GOLD = (242, 206, 110)
TX = (232, 236, 242)
SUB = (150, 162, 174)
GRN = (110, 232, 170)
RED = (255, 120, 110)
BLU = (120, 190, 255)


def f(sz, serif=False):
    return ImageFont.truetype(SERIF if serif else FONT, sz)


M = json.load(open(f'{HERE}/metrics_v5634.json', encoding='utf-8'))
CH = M['checks']
MASKS = M.get('masks', {})

blocks = []


def add_gap(h=16):
    blocks.append((h, None))


def add_header(title, sub):
    h = 118
    def fn(c, y):
        d = ImageDraw.Draw(c)
        d.text((PAD, y + 20), title, font=f(27, True), fill=GOLD)
        d.text((PAD, y + 66), sub, font=f(14), fill=SUB)
        d.line([(PAD, y + h - 8), (W - PAD, y + h - 8)], fill=(60, 52, 34), width=2)
    blocks.append((h, fn))


def add_section(title, note=None):
    h = 50 if not note else 74
    def fn(c, y):
        d = ImageDraw.Draw(c)
        d.rectangle([PAD, y + 12, PAD + 6, y + 36], fill=GOLD)
        d.text((PAD + 16, y + 8), title, font=f(21, True), fill=GOLD)
        if note:
            d.text((PAD + 16, y + 41), note, font=f(12), fill=SUB)
    blocks.append((h, fn))


def add_text(lines, h=None, size=13, fill=TX, lh=None):
    lh = lh or (size + 8)
    h = h or (len(lines) * lh + 16)
    def fn(c, y):
        d = ImageDraw.Draw(c)
        for i, t in enumerate(lines):
            col = fill
            if isinstance(t, tuple):
                t, col = t
            d.text((PAD, y + 6 + i * lh), t, font=f(size), fill=col)
    blocks.append((h, fn))


def add_row(items, h_img=300, cap_h=30):
    """items: [(path, caption)] — 균등 폭 배치"""
    n = len(items)
    gap = 12
    cw = (W - PAD * 2 - gap * (n - 1)) // n
    def fn(c, y):
        d = ImageDraw.Draw(c)
        for i, (p, cap) in enumerate(items):
            x = PAD + i * (cw + gap)
            tile = Image.new('RGB', (cw, h_img), (18, 20, 26))
            if os.path.exists(p):
                im = Image.open(p).convert('RGB')
                r = min(cw / im.width, h_img / im.height)
                im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
                tile.paste(im, ((cw - im.width) // 2, (h_img - im.height) // 2))
            c.paste(tile, (x, y + 4))
            d.rectangle([x, y + 4, x + cw, y + 4 + h_img], outline=(58, 52, 38), width=1)
            d.text((x + 2, y + h_img + 8), cap, font=f(12), fill=SUB)
    blocks.append((h_img + cap_h + 8, fn))


def add_table(rows, widths, head=True, size=12, lh=22):
    h = lh * len(rows) + 18
    def fn(c, y):
        d = ImageDraw.Draw(c)
        for ri, row in enumerate(rows):
            x = PAD
            for ci, cell in enumerate(row):
                col = GOLD if (head and ri == 0) else TX
                if isinstance(cell, tuple):
                    cell, col = cell
                d.text((x, y + 6 + ri * lh), str(cell), font=f(size), fill=col)
                x += widths[ci]
            if head and ri == 0:
                d.line([(PAD, y + 6 + lh - 4), (W - PAD, y + 6 + lh - 4)], fill=(58, 52, 38), width=1)
    blocks.append((h, fn))


# ───────────────────────── 헤더
add_header('《JIU ONLINE》 3D · v5.6.34 — 검수 보드 (세이렌 그립 밀착 · 6맵 물가 P1 · 아지트 버프 · ② 묘지 벽 봉쇄 · UI 정리)',
           '기준 v5.6.33(gh-pages 94461bb) → v5.6.34 · 0 크레딧(images 0 · Tripo 0) · 로컬 실측 %d/%d PASS · 보드 %s' % (
               M['summary']['pass'], M['summary']['pass'] + M['summary']['fail'], 'read_file 눈검수'))

# ───────────────────────── ① 세이렌 그립
add_section('① 세이렌 양손 역수 단검 — 손바닥 그립 밀착 (P0 #77133)',
            'BEFORE: 손목 본 기준 off y -0.034 로 손바닥 밖 → 자루가 주먹에서 떠 있음 / AFTER: GLB rest 손바닥 정점 실측으로 off 재산출 + 손가락 컬링 28본')
add_row([(f'{RAW}/seiren_before_handR_y0.png', 'BEFORE · 오른손 (정면) — 자루가 손등 위로 떠 있음'),
         (f'{RAW}/seiren_after_handR_y0.png', 'AFTER · 오른손 (정면) — 자루가 손바닥 안, 손가락이 감쌈'),
         (f'{RAW}/seiren_before_handL_y0.png', 'BEFORE · 왼손 (정면)'),
         (f'{RAW}/seiren_after_handL_y0.png', 'AFTER · 왼손 (정면)')], h_img=300)
add_row([(f'{RAW}/seiren_before_handL_y45.png', 'BEFORE · 왼손 45° — 손가락과 자루 사이 빈틈'),
         (f'{RAW}/seiren_after_handL_y45.png', 'AFTER · 왼손 45° — 손가락이 자루를 감아 밀착'),
         (f'{RAW}/seiren_before_handR_y90.png', 'BEFORE · 오른손 90° (측면)'),
         (f'{RAW}/seiren_after_handR_y90.png', 'AFTER · 오른손 90° (측면)')], h_img=300)
add_row([(f'{RAW}/seiren_before_full_y0.jpg', 'BEFORE 풀샷 — 칼끝이 손에서 멀리 떠 보임'),
         (f'{RAW}/seiren_after_full_y0.jpg', 'AFTER 풀샷 — 양손에 자루가 붙고 칼끝만 아래·바깥으로')], h_img=330)
s = M.get('seiren') or {}
wp = s.get('weapons') or []
add_table([
    ['손', '본', '자루(gripRoot)', '자루 끝(pommelRoot)', '손목↔자루 거리', '칼날 길이', '컬링 적용'],
    ['오른손', 'RightHand', str((wp[0] if wp else {}).get('gripRoot')), str((wp[0] if wp else {}).get('pommelRoot')), str((wp[0] if wp else {}).get('handDist')), str((wp[0] if wp else {}).get('len')), '%s본' % ((s.get('curl') or {}).get('applied') or {}).get('applied')],
    ['왼손', 'LeftHand', str((wp[1] if len(wp) > 1 else {}).get('gripRoot')), str((wp[1] if len(wp) > 1 else {}).get('pommelRoot')), str((wp[1] if len(wp) > 1 else {}).get('handDist')), str((wp[1] if len(wp) > 1 else {}).get('len')), '양손 합산 28'],
], [90, 120, 250, 250, 160, 110, 140])
add_text([('· off R ' + json.dumps(((s.get('grip') or {}).get('R') or {}).get('off'), ensure_ascii=False) + ' / L ' + json.dumps(((s.get('grip') or {}).get('L') or {}).get('off'), ensure_ascii=False) + ' (기존 R [-0.012,-0.034,0.008])', SUB),
           ('· 칼끝 방향(dir)도 GLB 손 tunnel(검지↔새끼) 축 실측값으로 교체 — 손바닥을 가로지르게 쥐고 칼끝은 새끼손가락 쪽으로', SUB),
           ('· 손가락 컬링 축 = GLB rest 로컬 실측 → 손바닥 법선 방향 굽힘(검지 37.2° · 중지 41.9° · 약지 45° · 새끼 48.1°, 2·3마디 최대 60.5°/37.2°)', SUB),
           ('· 카리나 검(JOB_WEAPON.karina)은 사용자 미결정 → 이번 빌드에서 손대지 않음', RED)])
add_gap()

# ───────────────────────── ② 6맵 물가·스페클
add_section('② 대륙 6맵 P1 — 물가·여울 누수 흡수 + 미세 스페클 청소 (16맵 불변식 0px 재검증)',
            'island_v2 90,015px · gateway_v4 125,058px 물색 walk=255 → walk=0 흡수 · ≤64px 스페클 13,000여 개 제거 · walk=0 ∩ shade>0 = 0px 클램프')
add_row([(f'{WORK}/ov_gw_river_before.jpg', 'BEFORE · 1.5 관문길 하천 여울 — 물 위가 통행(빨강 아님)'),
         (f'{WORK}/ov_gw_river_after.jpg', 'AFTER · 여울·물가를 walk=0 으로 흡수 (물 위 통행 0)'),
         (f'{WORK}/ov_is_harbor_before.jpg', 'BEFORE · ① 태초의 섬 남쪽 하구'),
         (f'{WORK}/ov_is_harbor_after.jpg', 'AFTER · 하구 물가 흡수')], h_img=250)
mf = json.load(open(f'{WORK}/mask_fix_report.json', encoding='utf-8'))
rows = [['맵', 'walk=0 (전→후)', '물가 흡수', '스페클 제거', '불변식 겹침', '컴포넌트(전→후)']]
for r in mf:
    rows.append([r['dir'], '%s→%s' % (r['before']['walk0_px'], r['after']['walk0_px']), '%s px' % r.get('absorbed_px', 0),
                 '%s개 (%s px)' % (r['specks_removed'], r['specks_px']), '%d px' % r['after']['overlap0'],
                 '%d→%d' % (r['before']['walk_components'], r['after']['walk_components'])])
add_table(rows, [130, 230, 140, 220, 140, 180])

add_text([('· 불변식 재검증 — 대륙 6 + ② 묘지 + 루멘 5 + 장비 5 = 17장 전부 walk=0 ∩ shade>8 = 0px · walk=0 ∩ shade>0 = 0px', GRN)], 30)
mrows = [['맵', 'walk 통행%', '컴포넌트', '메인 컴포넌트%', '겹침(shade>8 / >0)']]
for k, v in MASKS.items():
    mrows.append([k, '%.2f' % v['walk_pct'], str(v['components']), '%.2f' % v['main_pct'], '%d / %d' % (v['overlap8'], v['overlap0'])])
add_table(mrows[:9], [180, 150, 120, 170, 220])
add_table(mrows[9:], [180, 150, 120, 170, 220])
add_gap()

# ───────────────────────── ③ ② 묘지 벽·기둥
add_section('③ ② 잿빛 지하묘지 — 벽·기둥·제단 «수직면» walk=0 봉쇄 + ②-2 대광장 스폰 복구 (P0 #77190 · #77265)',
            '수직면(X-ray 존 = walk255 & shade>8) 1,067,437px 전부 차단 · 고립 포켓 39개 정리 · 보스룸 포탈 진입로만 유지 · ②-2 캠프 0 원인(행 판정 null) 수리')
add_row([(f'{WORK}/cat_chapel_overlay.jpg', 'BEFORE · ②-1 예배당 — 북벽·기둥·제단이 X-ray(파랑)=통행 가능'),
         (f'{WORK}/cat_chapel_overlay_after.jpg', 'AFTER · 벽·기둥·제단 전부 walk=0 (빨강) — 바닥·계단만 통행')], h_img=330)
add_row([('/workspace/attachments/2027-01-01/2850-91bbc3dfd945411a802a696b7c2bdc5e.jpg', '사용자 제보 2850 (v5.6.33 실기기) — 세이렌이 북쪽 석벽·계단 위에서 전투 (#77190)'),
         (f'{RAW}/cat_after_c1_spawn.png', 'v5.6.34 AFTER ②-1 — 벽·기둥 walk=0, 바닥에서만 전투')], h_img=300)
add_row([(f'{RAW}/cat_before_c1_spawn.png', 'BEFORE · ②-1 예배당 (v5.6.33) — 벽 발밑·기둥 위로 파고들던 상태'),
         (f'{RAW}/cat_after_c1_spawn.png', 'AFTER · ②-1 — 바닥에서만 대기 (북벽 봉쇄)'),
         (f'{RAW}/cat_before_c2_spawn.png', 'BEFORE · ②-2 대광장 (v5.6.33) — 가운데 줄 몹 0'),
         (f'{RAW}/cat_after_c2_spawn.png', 'AFTER · ②-2 — 원형 마법진 주변까지 몹 분산')], h_img=270)
plans = M.get('plans') or {}
p2 = plans.get('c2') or {}
add_text([('· ②-2 스폰 플랜: 캠프 %s개 · 슬롯 %s개 · campsUV %s' % (p2.get('camps'), p2.get('slots'), str(p2.get('campsUV'))[:150]), TX),
           ('· 원인: 3×3 맵은 zRow1Min/zRow1Max 가 null → campPointOk 의 zone.row===1 분기가 후보 전부 탈락(캠프 0 → 몹 0). 행 판정을 배경 v 밴드(1/3·2/3)로 교체', SUB),
           ('· 실기기 재현 대기 상태 10~12초에 ②-2 몹 8~11마리 확인 (표본 1·2·4·8·9·9·10·10·10)', SUB)], 74)
add_gap()

# ───────────────────────── ④ UI 정리
add_section('④ UI 정리 — HUD 위 겹침 0 · 말풍선 상단 잘림 0 · [던전] 60:00 배지 제거',
            '이름표가 좌상단 미니 상태창 사각형 안으로 들어가면 배치 제외 · 말풍선 윗변을 HUD 아래로 클램프 · 퀵메뉴 [던전] 배지는 CSS 로 숨김(시트 카드에만 남김)')
ui = M.get('ui') or {}
add_row([(f'{RAW}/exped_after_boss_cd.png', '[원정] — 보스 쿨타임 카드(MM:SS)'),
         (f'{RAW}/agit_after_buff_badge.png', '[아지트 편성] — 상주 지원 버프 배지'),
         (f'{RAW}/settings_demo30_btn.png', '[설정] — ⚡ [전원 Lv.30 · 던전 체험]')], h_img=300)
add_text([('· 미니 상태창 z=%s · 월드 이름표 레이어 z=%s (이름표는 패널 사각형 안에서 아예 배치 제외) · 말풍선 기준선 hudBottom=%spx' % (ui.get('miniZ'), ui.get('platesZ'), ui.get('hudBottom')), TX),
           ('· [던전] 퀵메뉴 배지 display=%s (텍스트 %s 는 내부 유지, 화면만 숨김)' % ((ui.get('dockBadge') or {}).get('display'), (ui.get('dockBadge') or {}).get('text')), TX),
           ('· DEF 표기: 미니 상태창의 -35 / -13 은 «리니지1식 -AC» 정상 표기 (코드 ac = -Math.round(c.def), 툴팁 「방어력 / -AC」) — 버그 아님, 이번 빌드에서 표기 유지', TX)], 74)
add_gap()

# ───────────────────────── ⑤ 아지트·보스쿨타임·Lv30
add_section('⑤ 아지트 상주 버프 수치 연동 · [원정] 보스 쿨타임 · ⚡ 전원 Lv.30 던전 체험',
            '등급별 ATK·DEF·루멘 +% (일반 0.5 / 매직 1 / 희귀 1.5 / 영웅 2.5 / 전설 4 / 히든 5 · 최대 4인 합산 20%) → recalcComp 반영 · localStorage respawnAtMs → MM:SS 카드')
ag = (M.get('demo30') or {})
bc = M.get('bossCd') or {}
rooms = [x for x in (bc.get('list') or []) if x.get('room')]
add_table([
    ['항목', '실측'],
    ['아지트 상주 지원 버프', '배치 1명(매직) → pct %.1f%% · 리더 ATK/DEF/lumenMul 에 agitSupport %s' % ((CH.get('L08_agit_support_buff', {}).get('detail') or {}).get('support', {}).get('pct', 0), str(((CH.get('L08_agit_support_buff', {}).get('detail') or {}).get('leader') or {}).get('agitSupport'))[:80])],
    ['편성 배지', str(((CH.get('L09_agit_badge_visible', {}).get('detail') or {}).get('text')))[:100]],
    ['[원정] 보스 카드', '카드 %s개 · %s' % (bc.get('expedCards'), ' · '.join('%s %s' % (r['name'], r['mmss']) for r in rooms))],
    ['⚡ Lv.30 체험', '전 %s명 Lv.%s→%s · 루멘 1층 입장 %s · 장비 1층 입장 %s' % ((ag.get('post') or {}).get('n'), (ag.get('pre') or {}).get('min'), (ag.get('post') or {}).get('min'),
                                                                 (ag.get('post') or {}).get('lv30', {}).get('canLumenF1'), (ag.get('post') or {}).get('lv30', {}).get('canGearF1'))],
    ['던전 입장 실측', str((CH.get('L12_dungeon_enter_lv30', {}).get('detail') or {}).get('maps'))],
], [200, 900])
add_gap()

# ───────────────────────── ⑥ 검증
add_section('⑥ 로컬 실측 (LIVEPASS 후보) — 콘솔 오류 0 · 404 0 · localStorage 키 3종 그대로')
rows = [['체크', '결과', '실측']]
for k, v in CH.items():
    rows.append([k, ('PASS' if v['ok'] else 'FAIL'), str(v.get('detail'))[:150]])
add_table(rows, [300, 80, 900], size=11, lh=19)

# ───────────────────────── 렌더
H = sum(h for h, _ in blocks)
canvas = Image.new('RGB', (W, H), BG)
y = 0
for h, fn in blocks:
    if fn:
        fn(canvas, y)
    y += h
out = f'{HERE}/v5_6_34_board.png'
canvas.save(out)
print('wrote', out, canvas.size)
