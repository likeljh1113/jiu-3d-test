#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.5 검수 보드 — shots_v5_6_5/v5_6_5_board.png (A 55 + B 9 = 64 체크 병합 · v5_6_5_verify.json)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_5'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140); GRN = (150, 235, 160); PURP = (190, 140, 255)

A = json.load(open(f'{OUT}/verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/verify_b.json', encoding='utf-8'))
checks = {}
for nm, X in (('A', A), ('B', B)):
    for k, v in X['checks'].items():
        checks[k] = {'ok': bool(v['ok']), 'detail': v.get('detail'), 'suite': nm}
nPass = sum(1 for x in checks.values() if x['ok']); nTot = len(checks)
merged = {'checks': checks, 'passN': nPass, 'total': nTot, 'allPass': nPass == nTot,
          'fails': [k for k, v in checks.items() if not v['ok']],
          'suites': {nm: {'pass': sum(1 for v in X['checks'].values() if v['ok']), 'total': len(X['checks'])} for nm, X in (('A', A), ('B', B))},
          'data': {'a': A.get('data', {}), 'b': B.get('data', {})}}
json.dump(merged, open(f'{OUT}/v5_6_5_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'checks': {k: v['ok'] for k, v in checks.items()}, 'fails': merged['fails'], 'passN': nPass, 'total': nTot, 'suites': merged['suites']},
          open(f'{OUT}/v5_6_5_verify_tight.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TW, TH = 400, 225
COLS, GAP, PAD, CAPH = 3, 14, 20, 44
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
HEAD = 96

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = int(im.width * r), int(im.height * r)
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), bg)
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st

def wrap(txt, px, font, dd):
    out = []; cur = ''
    for ch in txt:
        if dd.textlength(cur + ch, font=font) > px:
            out.append(cur); cur = ch
        else: cur += ch
    if cur: out.append(cur)
    return out

Ad = A.get('data', {})
lv1 = Ad.get('lv1_nogear', {}); lv16 = Ad.get('lv16_nogear', {}); mig = Ad.get('mig', {})
bos = (Ad.get('boss') or {}).get('bossSpawn') or {}
esc = (Ad.get('boss') or {}).get('escorts') or []

def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 6
    dd.text((12, y), 'v5.6.5 검증  ' + str(nPass) + ' / ' + str(nTot) + ' PASS', font=F(17), fill=GOLD if merged['allPass'] else RED); y += 24
    s = merged['suites']
    dd.text((12, y), 'A(1280×720) %d/%d · B(900×432) %d/%d · verify_ttk.py 5/5 PASS' % (s['A']['pass'], s['A']['total'], s['B']['pass'], s['B']['total']), font=F(11), fill=TEAL); y += 18
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 5
    lines = [
        ('① 리니지1 클래식 스탯 압축', 'Lv.1 맨몸 ATK %s · HP %s · MP %s / Lv.16 ATK %s · HP %s · AC -%s · MP %s · TTK ±3%% 보존' % (lv1.get('atk'), lv1.get('hpMax'), lv1.get('mpMax'), lv16.get('atk'), lv16.get('hpMax'), lv16.get('def'), lv16.get('mpMax'))),
        ('① 세이브 1회 마이그레이션', 'statScale=2 · 장비 stats·세공·codexBonus 재계산 (codexBonus %s) · 재로드 멱등 · 새 localStorage 키 0' % (mig.get('codexBonus'))),
        ('② 카르툰 영웅 + ①-보스룸 진 보스', 'epic 195cm(1.21875×) · 65본 · RightHand 대검 / 보스 ×1.35(base %s) · 림·아우라 · Lv.20 HP 4,968' % bos.get('base')),
        ('② 호위 오크 + 조우 이스터에그', '호위 오크 %d마리 · 0.95~1.05× · Lv.16 · 65본 / 「오크의 왕좌는 하나뿐이다!」↔「네놈이 내 자리를 탐하느냐!」 호적수 관계·스토리' % len(esc)),
        ('③ 대성당 Idle·무기·룬 (2518)', '전원 팔 내린 자연 Idle · 프로시저럴 무기 0.50~0.55× 흑철 PBR · 장창/지팡이 숨김 · 흰 링 0 · 황금 룬 1겹'),
        ('④ 소환 결과 카드 (#60436 #60441)', '400×400 초상화 풀블리드 + 등급 글로우(슬레이트·에메랄드·사파이어·자수정·황금) · 0.06초 순차 팝인 · 희귀+ 플래시'),
        ('0 크레딧 · err 0 · 이모지 0', 'error_count 0 · unicode emoji 0 · 404 0 · 새 localStorage 키 0'),
    ]
    for h, t in lines:
        dd.text((12, y), h, font=F(10.5), fill=GOLD); y += 14
        for ln in wrap(t, TW - 24, F(9.5), dd)[:2]:
            dd.text((12, y), ln, font=F(9.5), fill=INK); y += 12
        y += 2
    return st

def stats_tile():
    st = Image.new('RGB', (TW, TH), (10, 14, 20)); dd = ImageDraw.Draw(st)
    y = 8
    dd.text((12, y), '① 리니지1 클래식 스케일 — 스탯·마이그레이션 실측 (A02~A29)', font=F(11.5), fill=GOLD); y += 22
    rows = [
        ('등급', '등급 HP/ATK/MP/DEF', '일반 15/1.0/8/0 · 매직 19/1.4/10/1 · 희귀 24/1.9/12/1 · 영웅 30/2.4/15/1 · 전설 38/3.0/18/2 · 히든 49/5.0/22/2'),
        ('Lv.1', '무장비 리더', 'ATK %s · HP %s · MP %s · CP %s (구 20+ / 700+ 스케일)' % (lv1.get('atk'), lv1.get('hpMax'), lv1.get('mpMax'), lv1.get('combatPower'))),
        ('Lv.16', '무장비 리더', 'ATK %s · HP %s · AC -%s · MP %s · CP %s' % (lv16.get('atk'), lv16.get('hpMax'), lv16.get('def'), lv16.get('mpMax'), lv16.get('combatPower'))),
        ('제작', 'makeGear 무기 common +12', 'atk 4 · crit 1.8 (+2강 → atk 6 · ATK/DEF 1강당 최소 +1) · gearScore 26 가중'),
        ('세공', 'OPT_POOLS 압축', 'atk 1~1 · def 1~1 · hp 1~3 · mp 1~3 · raceDmg 1~1 · leech 1~1 · mpRegen 1~1 · spd 1~3 · crit 1~3'),
        ('물약', '빨강/고급/맑은', 'min 6/9/7 (Lv.16 HP 205 → 빨강 72 회복) · 스킬 소모 4 · MP 자연회복 0.44'),
        ('몬스터', 'ENEMY_DEFS 37종', 'hp/atk 설계표 그대로 (slime 28/3 · 고블린 대족장 4104/19 · 카르툰 4968/21 · 모르가스 18360/37)'),
        ('성향', '150종 (99종 변경)', 'guardian DEF+1·HP+9·ATK+1 · transcendent ATK+3·HP+6 · sleepyhead HP+3·MP+2·명중-1'),
        ('관계망', '10개 누적 HP +1 · 상한 +20', '매직 HP+2/MP+1 · 희귀 호적수 명중+1 · 전설 공+2 유지 · 200종 분포 유지'),
        ('도감', '정수 135종·토큰·보스 3단', 'normal HP+1 · elite STR+1에HP+2 · boss 1단 HP+3 · legend ATK+1·AC-2·HP+10'),
        ('이전', '구 세이브 1회 자동 이전', 'statScale=2 · 장비 stats·세공(atk 3→2·hp 20→3)·codexBonus(HP 20→2) · 멱등 · 새 키 0'),
    ]
    for c1, c2, c3 in rows:
        dd.text((12, y), '[' + c1 + ']', font=F(9.5), fill=TEAL)
        dd.text((52, y), c2, font=F(9.5), fill=INK)
        y += 12
        for ln in wrap(c3, TW - 64, F(9), dd)[:2]:
            dd.text((52, y), ln, font=F(9), fill=DIM); y += 11
        y += 2
    return st

def composite_tile():
    st = Image.new('RGB', (TW, TH), (10, 14, 20)); dd = ImageDraw.Draw(st)
    try:
        p1 = Image.open(f'{RAW}/portrait_kartoon.png'); p1.thumbnail((196, 196))
        st.paste(p1.convert('RGB'), (8, 16))
    except Exception as e:
        dd.text((10, 10), 'portrait err ' + str(e), font=F(9), fill=RED)
    dd.text((8, 2), '400×400 초상화 (portraits/kartoon.webp)', font=F(9), fill=TEAL)
    x0 = 214; y = 16
    dd.text((x0, y), '② 카르툰 신규 자산 (0 크레딧)', font=F(11), fill=GOLD); y += 22
    lines = [
        '· cartoon_h35_opt.glb — 1,268,456 B',
        '  (19,358 tris · Mixamo 65본 · 1K WebP)',
        '· kartoon_h35_opt: 원본 Tripo H3.5 리깅',
        '· 초상화 400×400 — 19,844 B WebP',
        '· HD baseColor 2048² — 250,764 B',
        '· manifest v5.6.5 · 29인 · 5,976,982 B',
        '· 영웅: epic · 195cm · 1.21875× · melee',
        '· 보스: 동일 GLB × 1.35 (≈263cm)',
        '  + 붉은 림 0xff6a3c · 아우라 0xff5a3a',
        '· 소환 풀 영웅 7인 · 갤러리 칩 44 · HD OK',
    ]
    for ln in lines:
        dd.text((x0, y), ln, font=F(9), fill=INK); y += 17
    return st

def cap_tile(img_path, title, sub):
    im = Image.open(img_path)
    st = Image.new('RGB', (TW, TH + CAPH), (10, 14, 20))
    st.paste(fit(im, TW, TH), (0, 0))
    dd = ImageDraw.Draw(st)
    dd.rectangle([0, TH, TW, TH + CAPH], fill=(14, 18, 24))
    dd.text((8, TH + 3), title, font=F(12), fill=GOLD)
    dd.text((8, TH + 21), sub, font=F(9.5), fill=DIM)
    return st

tiles = [
    summary_tile(),
    stats_tile(),
    cap_tile(f'{RAW}/a_summon_stage_1280.png', '③ 10연차 대성당 — 전원 자연 Idle · 흑철 무기 · 황금 룬 (1280×720)',
             'melee·법사·궁수·창병·쌍검·검성 10/10 팔 내림(호흡) · 무기 0.50~0.55× 흑철 PBR · 장창·지팡이 숨김 · 흰 링 0 · 황금 룬 #ffe9a8 1겹'),
    cap_tile(f'{RAW}/a_summon_cards_1280.png', '④ 소환 결과 카드 «원신/리니지W»급 리디자인 (#60436 #60441)',
             '400×400 3D 초상화 풀블리드 + 아래 그라데이션 · 등급 배지·이름·직업·키·성향만 · 등급 글로우 · 0.06초 순차 팝인 · 희귀+ 플래시'),
    cap_tile(f'{RAW}/a_boss_kartoon_escorts_1280.png', '② ①-보스룸 진 보스 카르툰 + 호위 오크 2~3 + 조우 이스터에그',
             '신규 전용 GLB ×1.35 (base 1.6453 · 65본 · RightHand 대검 · 붉은 림/아우라) · 호위 오크 Lv.16 0.95~1.05× · 「오크의 왕좌는 하나뿐이다!」'),
    cap_tile(f'{RAW}/kartoon_closeup_1280.png', '② 영웅 카르툰 — 3D 감상 (epic · 195cm · 1.21875× · 65본)',
             '태초의 거석 제왕 · 기사 · RightHand 대검 · 자연 Idle 자세 · 초상화 400 + HD 2048 + 갤러리 칩 44 · 소환 풀 영웅 7인'),
    cap_tile(f'{RAW}/a_kartoon_hero_party_1280.png', '② 영웅 카르툰 편성 — 태초의 섬 (리더 + 카르툰)',
             '로스터·편성·소환 풀·갤러리 등록 · motion melee · range 0.76 · delay 1.60 · 스킬 「왕좌의 일격」 · epic Lv.1 ATK 3~5 · HP 40~70'),
    composite_tile(),
    cap_tile(f'{RAW}/b_summon_stage_900.png', '③ 900×432 — 10연차 대성당 (소형 가로)',
             '10명 전원 자연 Idle · 장창/지팡이 숨김 · 무기 0.50~0.55× · 링 0 · 오라 0 · 황금 룬 1겹'),
    cap_tile(f'{RAW}/b_summon_cards_900.png', '④ 900×432 — 소환 결과 카드 4열 그리드',
             '카드 193×241 (4:5) · 초상화 풀블리드 · 등급 글로우(슬레이트/에메랄드/사파이어/자수정/황금) · 0.06초 순차 팝인'),
    cap_tile(f'{RAW}/b_boss_900.png', '② 900×432 — ①-보스룸 카르툰 + 호위 + 이스터에그',
             '보스 65본 ×1.35 Lv.20 · 호위 오크 2~3 (Lv.16 · 0.95~1.05×) · 버블로그·호적수 관계·스토리 저장'),
    cap_tile(f'{RAW}/b_kartoon_closeup_900.png', '② 900×432 — 영웅 카르툰 3D 감상',
             'galleryScreen head/feet 정상 · 65본 리깅 · RightHand 대검 · HD 2048 manifest v5.6.5'),
]

ROWS = (len(tiles) + COLS - 1) // COLS
H = HEAD + ROWS * (TH + CAPH) + (ROWS - 1) * GAP + PAD
board = Image.new('RGB', (W, H), BG)
dd = ImageDraw.Draw(board)
dd.text((PAD, 16), '《JIU ONLINE》 3D · v5.6.5 — 검증 보드', font=F(26), fill=GOLD)
dd.text((PAD, 52), '리니지1 클래식 스탯 압축(+세이브 1회 이전) · 신규 카르툰 영웅(195cm)/①-보스룸 진 보스(×1.35)+호위 오크+이스터에그 · 대성당 Idle·흑철 무기·황금 룬 · 소환 결과 카드 리디자인',
        font=F(13), fill=INK)
dd.text((PAD, 72), '0 크레딧 · 1280×720 + 900×432 · error_count 0 · unicode emoji 0 · 새 localStorage 키 0 · base 3338024', font=F(11.5), fill=TEAL)
for i, tl in enumerate(tiles):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + GAP); y = HEAD + r * (TH + CAPH + GAP)
    board.paste(tl, (x, y))
board.save(f'{OUT}/v5_6_5_board.png', 'PNG', optimize=True)
print('board', board.size, os.path.getsize(f'{OUT}/v5_6_5_board.png'), 'checks', nPass, '/', nTot)
