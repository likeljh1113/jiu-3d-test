#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 검수 보드 — shots_v5_6_4/v5_6_4_board.png (A 56 + B 24 + C 11 = 91 체크 병합 · v5_6_4_verify.json)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_4'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140); GRN = (150, 235, 160)

A = json.load(open(f'{OUT}/verify_a.json', encoding='utf-8'))
B = json.load(open(f'{OUT}/verify_b.json', encoding='utf-8'))
C = json.load(open(f'{OUT}/verify_c.json', encoding='utf-8'))
checks = {}
for nm, X in (('A', A), ('B', B), ('C', C)):
    for k, v in X['checks'].items():
        checks[k] = {'ok': bool(v['ok']), 'detail': v.get('detail'), 'suite': nm}
nPass = sum(1 for x in checks.values() if x['ok']); nTot = len(checks)
merged = {'checks': checks, 'passN': nPass, 'total': nTot, 'allPass': nPass == nTot,
          'fails': [k for k, v in checks.items() if not v['ok']],
          'suites': {nm: {'pass': sum(1 for v in X['checks'].values() if v['ok']), 'total': len(X['checks'])} for nm, X in (('A', A), ('B', B), ('C', C))},
          'data': {'a': A.get('data', {}), 'b': B.get('data', {}), 'c': C.get('data', {})}}
json.dump(merged, open(f'{OUT}/v5_6_4_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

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

A_d = A.get('data', {}); B_d = B.get('data', {}); C_d = C.get('data', {})
vA = A_d.get('v564', {}); lunge = (A_d.get('comboRuntime') or {})

def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    sx, sy = PAD * 0 + 0, 0
    y = 6
    dd.text((12, y), 'v5.6.4 검증  ' + str(nPass) + ' / ' + str(nTot) + ' PASS', font=F(17), fill=GOLD if merged['allPass'] else RED); y += 24
    s = merged['suites']
    dd.text((12, y), 'A(1280×720) %d/%d · B(1280×720) %d/%d · C(900×432) %d/%d' % (s['A']['pass'], s['A']['total'], s['B']['pass'], s['B']['total'], s['C']['pass'], s['C']['total']), font=F(11), fill=TEAL); y += 18
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 5
    lines = [
        ('① 살아있는 바람·물 셰이더', '구조물 6점 알파 0 (0.0px 고정) · 수관/잔디/바다/강/폭포 시각 변화 · 6초 루프 정확(t6=t0) · closeup 자동 OFF'),
        ('② 전 직업 3타 콤보 + lunge', '쌍검·장검·검성·창병·궁수(2연사·정조준)·법사(잔상 탄환·룬 폭발) · lunge 최대 %.3fu (구 0.622u) · 손목/어깨 궤적' % (lunge.get('maxLunge') or 0)),
        ('③ 합성 안전장치 · TEST 칩', '편성·원정·잠금 보호 자동 선택/일괄 제외 · 관계 영웅 경고 팝업 3버튼 · TEST 스킬북 200권/소환권 200장'),
        ('④ 신규 창병·쌍단검 6종', '65본 리깅 GLB ~1.0MB · 400×400 초상화 · HD 2048 · 장창/쌍단검 Right/LeftHand · 로스터·소환 풀·갤러리'),
        ('버그픽스(2511·2513)', '미니 상태창 HP/MP 잘림 0 · 보스룸 토스트 2.5초 페이드아웃 · 카르툰 kitbash 제거+오크 본체+대검 · 보스룸 비출격 동료 격리 0'),
        ('0 크레딧 · err 0 · 이모지 0', 'error_count 0 · unicode emoji 0 · 새 localStorage 키 0 (기존 3키 유지)'),
    ]
    for h, t in lines:
        dd.text((12, y), h, font=F(11), fill=GOLD); y += 15
        for ln in wrap(t, TW - 24, F(10), dd)[:2]:
            dd.text((12, y), ln, font=F(10), fill=INK); y += 13
        y += 3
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
    cap_tile(f'{RAW}/a_island_alive_1280.png', '① ① 태초의 섬 — 살아있는 바람·물 셰이더 (1280×720)',
             '수관 3.0px·잔디 1.5px 물결 · 바다 스파클/굴절 · 강·폭포 흐름/포말 · 잎사귀 36개 · 구조물 0.0px 고정'),
    cap_tile(f'{RAW}/c_900x432_island_alive.png', '① 900×432 — 저높이 가로 동일 셰이더',
             '캔버스 900×432 · 프로브 정지 0 · 6초 루프 · leaves 36 · closeup/보스룸 자동 OFF'),
    cap_tile(f'{RAW}/a_boss_kartoon_1280.png', '2511·2513 버그픽스 — 카르툰 + 미니 상태창 (1280×720)',
             'kitbash 제거(65본 오크 본체 · base 1.853=1.56× · 대검 RightHand · 붉은 림/아우라) · HP/MP 숫자 잘림 0'),
    cap_tile(f'{RAW}/c_900x432_boss.png', '2513 버그픽스 — 900×432 보스룸 로스터 격리',
             'activeRoster(리더+파티원 1)만 표시 · 비출격 주입 동료 루트/링/이름표 완전 숨김 · 토스트 2.5초 페이드아웃'),
    cap_tile(f'{RAW}/a_pose_seiren_cb2_1280.png', '② 쌍검 3타 — 양손 교차 내려찍기 (세이렌)',
             'poseProbe 8종×3타 뚜렷이 구분 · 손목 rHx/lHx/rHz/lHz·어깨 스윙 기록 · lunge ≤ 0.20u'),
    cap_tile(f'{RAW}/a_synth_warn_1280.png', '③ 합성 관계 경고 팝업 — 3버튼',
             '"리더/메인 6인과 관계가 형성된 영웅이 포함되어 있습니다..." · [관계 영웅 빼고 진행(추천)]/[그대로 진행]/[취소]'),
    cap_tile(f'{RAW}/a_synth_sheet_1280.png', '③ 합성 시트 — TEST 원탭 칩 · 보호(편성/잠금) 배지',
             '+매직 스킬북 200권 / +소환권 200장 · [자동 선택]·[일괄 합성] 보호 영웅 자동 제외 · protected 스냅샷'),
    cap_tile(f'{RAW}/a_gallery_lancer_rare_m_1280.png', '④ 신규 희귀 창병 남 — 갤러리 (장창 RightHand)',
             'lancer_common_m · lancer_uncommon_f · lancer_rare_m (창병 3종) · 65본 리깅 · 1K WebP · HD 2048'),
    cap_tile(f'{RAW}/a_gallery_assassin_rare_f_1280.png', '④ 신규 희귀 그림자 검무사 여 — 갤러리 (쌍단검 R/L)',
             'assassin_common_f · assassin_uncommon_m · assassin_rare_f (쌍단검 3종) · 로스터·소환 풀·갤러리 등록'),
    cap_tile(f'{RAW}/_portraits_board.png', '④ 신규 6종 400×400 초상화 (실제 GLB 헤드샷 렌더)',
             'portraits/<key>.webp HTTP 200 · HD baseColor 2048 6종 · 갤러리 칩 6개 · 소환 풀 3등급 편입'),
    cap_tile(f'{RAW}/c_900x432_party_lancer.png', '④ 900×432 — 신규 창병 편성 (리더+파티원 1)',
             'lancer_rare_m 모션 lancer(3타 찌르기/횡휘두름/강찌르기) · 사거리 1.05 · 창병 스킬명 파천 창격'),
]

ROWS = (len(tiles) + COLS - 1) // COLS
H = HEAD + ROWS * (TH + CAPH) + (ROWS - 1) * GAP + PAD
board = Image.new('RGB', (W, H), BG)
dd = ImageDraw.Draw(board)
dd.text((PAD, 16), '《JIU ONLINE》 3D · v5.6.4 — 검증 보드', font=F(26), fill=GOLD)
dd.text((PAD, 52), '살아있는 바람/물 셰이더 · 전 직업 3타 콤보·lunge 완화 · 합성 안전장치(관계 경고·잠금·보호 제외) · 창병/쌍단검 6종 · 2511/2513 스티어링 버그픽스',
        font=F(13), fill=INK)
dd.text((PAD, 72), '0 크레딧 · 1280×720 + 900×432 · error_count 0 · unicode emoji 0 · 새 localStorage 키 0 · base 5a03cb7', font=F(11.5), fill=TEAL)
for i, tl in enumerate(tiles):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + GAP); y = HEAD + r * (TH + CAPH + GAP)
    board.paste(tl, (x, y))
board.save(f'{OUT}/v5_6_4_board.png', 'PNG', optimize=True)
print('board', board.size, os.path.getsize(f'{OUT}/v5_6_4_board.png'), 'checks', nPass, '/', nTot)
json.dump({'checks': {k: v['ok'] for k, v in checks.items()}, 'fails': merged['fails'], 'passN': nPass, 'total': nTot, 'suites': merged['suites']},
          open(f'{OUT}/v5_6_4_verify_tight.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
