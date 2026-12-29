#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.6 검수 보드 — shots_v5_6_6/v5_6_6_board.png (A 43 + B 12 = 55 체크 병합 · v5_6_6_verify.json)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_6'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140); GRN = (150, 235, 160); EMB = (127, 240, 192)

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
json.dump(merged, open(f'{OUT}/v5_6_6_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'checks': {k: v['ok'] for k, v in checks.items()}, 'fails': merged['fails'], 'passN': nPass, 'total': nTot, 'suites': merged['suites']},
          open(f'{OUT}/v5_6_6_verify_tight.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TW, TH = 400, 225
COLS, GAP, PAD, CAPH = 3, 14, 20, 44
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
HEAD = 100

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

Ad = A.get('data', {}); Bd = B.get('data', {})
probes = Ad.get('probes', {})
cat = Ad.get('cathedral', {})
cards10 = Ad.get('cards10', {})
cmd = Ad.get('cmd1280', {})
cmdS = Ad.get('cmd1280Style', {})
wg = Ad.get('v0', {})
wglb = (A.get('data', {}).get('weaponGlb') or [])
# weaponGlb lives in v566() snapshot? not stored in v0 -> read from probes/verify
wglb = Ad.get('weaponGlb') or []

def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 6
    dd.text((12, y), 'v5.6.6 검증  ' + str(nPass) + ' / ' + str(nTot) + ' PASS', font=F(17), fill=GOLD if merged['allPass'] else RED); y += 24
    s = merged['suites']
    dd.text((12, y), 'A(1280×720) %d/%d · B(900×432) %d/%d · 0 크레딧' % (s['A']['pass'], s['A']['total'], s['B']['pass'], s['B']['total']), font=F(11), fill=TEAL); y += 18
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 5
    lines = [
        ('① Tripo 3D 무기 6종 GLB 실장', 'greatsword(대검)·odachi(검성 태도)·spear(장창)·dagger(쌍단검 양손 복제)·bow(장궁 LeftHand)·staff(지팡이) · 404~496KB · 1K WebP · procedural 0'),
        ('② 소환 성물(알) 스포 방지', '영상 단계 #scGrade display:none (등급/이름 숨김) → 알이 깨지고 대성당 stage 에서만 공개 (#60703~#60708)'),
        ('③ 소환 결과 카드 5열 × 2줄 무스크롤', '10연차 10장 한 화면 (1280=154px·900=98px) · 초상화 1:1 img object-fit:cover·object-position:center top (#60721~#60734)'),
        ('④ 지휘 전체 태그 칩 ON/OFF', '2열 18그룹 76칩 · ON=황금/에메랄드 불 · OFF=어두운 회색 · 한 화면 무스크롤 · 칩 탭 동작 검증 (#60770·#60775·#60779)'),
        ('0 크레딧 · err 0 · 이모지 0', 'error_count 0 · unicode emoji 0 · 404 0 · 새 localStorage 키 0 · HTTP 200'),
    ]
    for h, t in lines:
        dd.text((12, y), h, font=F(10.5), fill=GOLD); y += 14
        for ln in wrap(t, TW - 24, F(9.5), dd)[:2]:
            dd.text((12, y), ln, font=F(9.5), fill=INK); y += 12
        y += 2
    return st

def weapons_tile():
    st = Image.new('RGB', (TW, TH), (10, 14, 20)); dd = ImageDraw.Draw(st)
    y = 8
    dd.text((12, y), '① Tripo H3.5 무기 6종 — 웹 최적화 GLB 실측 (assets/weapons/)', font=F(11.5), fill=GOLD); y += 20
    meta = [('greatsword', 'sword · 기사·군주·가렌트·모르가나·카르툰', 'RightHand', 0.74),
            ('odachi', '검성(sword_saint_v4) 전용 태도', 'RightHand', 0.86),
            ('spear', '창병 3종 · 카이엔 · 다크엘프 수호자', 'RightHand', 1.32),
            ('dagger', '쌍단검(제이드·암살자 3종) 양손 복제', 'R+LHand', 0.32),
            ('bow', '궁수 4종(매직·유리안·엘린)', 'LeftHand', 0.86),
            ('staff', '법사 4종(매직·유리나·벨라)', 'RightHand', 1.02)]
    sizes = {'greatsword': (482604, 6999), 'odachi': (404196, 6500), 'spear': (485936, 6500), 'dagger': (445020, 6499), 'bow': (496084, 5199), 'staff': (453268, 6500)}
    for i, (a, role, bone, sc) in enumerate(meta):
        by, tr = sizes[a]
        dd.text((12, y), '%d. %s_opt.glb' % (i + 1, a), font=F(10), fill=TEAL)
        dd.text((138, y), '%s KB · %s tris · %s · %.2f×' % (str(round(by / 1024)), format(tr, ','), bone, sc), font=F(9.5), fill=INK)
        y += 12
        dd.text((24, y), role, font=F(9), fill=DIM); y += 15
        if y > TH - 44: break
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 4
    dd.text((12, y), '전 직업 34키 매핑 · 세이렌 원본 유지(부착 0) · procedural 도형 0', font=F(9.5), fill=GRN); y += 13
    dd.text((12, y), '원본 downloads/tripo_h35_weapons_6 4K PBR 는 읽기만 · 다운로드 0회 · 0 크레딧', font=F(9), fill=DIM)
    return st

def cap_tile(img_path, title, sub):
    im = Image.open(img_path)
    st = Image.new('RGB', (TW, TH + CAPH), (10, 14, 20))
    st.paste(fit(im, TW, TH), (0, 0))
    dd = ImageDraw.Draw(st)
    dd.rectangle([0, TH, TW, TH + CAPH], fill=(14, 18, 24))
    dd.text((8, TH + 3), title, font=F(11.5), fill=GOLD)
    dd.text((8, TH + 21), sub, font=F(9), fill=DIM)
    return st

tiles = [
    summary_tile(),
    weapons_tile(),
    cap_tile(f'{RAW}/a_gallery_garent_1280.png', '① sword — 가렌트 대검 (greatsword_opt.glb · RightHand)', '6999 tris · 482KB · 첫 3D 감상(자연 Idle) · 절차적 도형 0 · 1280×720'),
    cap_tile(f'{RAW}/a_gallery_sword_saint_v4_1280.png', '① 검성 전용 태도 — odachi_opt.glb (#60369 · RightHand)', '6500 tris · 404KB · 우아하게 휜 날 + 진홍 매듭 손잡이 · 황금 검기 오라 · 1280×720'),
    cap_tile(f'{RAW}/a_gallery_kaien_1280.png', '① spear — 카이엔 장창 (spear_opt.glb · RightHand)', '6500 tris · 486KB · 잎사귀 은백 창날 + 홍수술 · 1280×720'),
    cap_tile(f'{RAW}/a_gallery_jade_1280.png', '① dual — 제이드 쌍단검 (dagger_opt.glb RightHand+LeftHand 복제 · #60477)', '6499 tris · 445KB · 양손 2자루 부착 · 1280×720'),
    cap_tile(f'{RAW}/a_gallery_magic03_m_1280.png', '① bow — 궁수 남 장궁 (bow_opt.glb · LeftHand · 시위 포함)', '5199 tris · 496KB · 왼손 부착 · 1280×720'),
    cap_tile(f'{RAW}/a_gallery_magic05_m_mage_1280.png', '① staff — 법사 남 지팡이 (staff_opt.glb · RightHand)', '6500 tris · 453KB · 청록 수정구 + 고딕 발톱 크라운 · 1280×720'),
    cap_tile(f'{RAW}/a_cathedral_10_1280.png', '① 10연차 대성당 — 10명 전원 GLB 명품 무기 12자루 (숨김 0)', 'sword·odachi·spear·dual·bow·staff 6종 전부 표시 · 자연 Idle · 황금 룬 1겹 · 1280×720'),
    cap_tile(f'{RAW}/a_spoiler_video_1280.png', '② 성물(알) 영상 단계 — 상단 등급/이름 완전 숨김 (#60703~#60708)', 'getComputedStyle(#scGrade).display = none · gradeVisible false · 스포일러 0 · 1280×720'),
    cap_tile(f'{RAW}/a_spoiler_stage_1280.png', '② 대성당 stage — 알이 깨지고 등급/이름 공개', 'display:block + scGradeIn 애니메이션 · "영웅 / 가렌트" 표시 · 영상 display none · 1280×720'),
    cap_tile(f'{RAW}/a_cards_10_1280.png', '③ 소환 결과 카드 5열 × 2줄 — 10장 한 화면 무스크롤 (1280×720)', '154px 정사각 카드 10장 · 초상화 img object-fit:cover · object-position:center top · scrollH=clientH=551'),
    cap_tile(f'{RAW}/a_card_1_1280.png', '③ 1회 소환 카드 — 1:1 비율 고정 · 256px · 무스크롤', '단일 카드도 1:1 정사각 + center top · 화면 안 · 1280×720'),
    cap_tile(f'{RAW}/a_cmd_onboard_1280.png', '④ 지휘 첫 출발 세팅 — 태그 칩 1줄 + 추천 사냥터 (1280×720)', 'OFF·안전 / ON·자동 복귀 · 자동·권장 / ① 태초의 섬 / ② 잿빛 지하묘지 · 적용·출발 · 무스크롤'),
    cap_tile(f'{RAW}/a_cmd_1280.png', '④ 지휘 전체 태그 칩 ON/OFF — 2열 18그룹 76칩 (1280×720)', 'ON = 황금/에메랄드 불 · OFF = 어두운 회색 · 긴 문단 카드 0 · 한 화면 무스크롤'),
    cap_tile(f'{RAW}/b_cathedral_10_900.png', '① 900×432 — 10연차 대성당 GLB 무기 12자루', '소형 가로에서도 10명 전원 무기 표시 · 숨김 0 · 자연 Idle'),
    cap_tile(f'{RAW}/b_cards_10_900.png', '③ 900×432 — 5열 × 2줄 10장 한 화면 (98px 정사각)', 'scrollH=clientH=376 · allOnScreen true · object-fit:cover · center top'),
    cap_tile(f'{RAW}/b_gallery_sword_saint_v4_900.png', '① 900×432 — 검성 태도(odachi) 3D 감상', 'RightHand · filled · procedural 0 · 소형 가로 확인'),
    cap_tile(f'{RAW}/b_cmd_900.png', '④ 900×432 — 지휘 태그 칩 2열 18그룹 76칩 무스크롤', 'scrollH=clientH=394 · allInsideScreen true · 황금 17 · 에메랄드 3'),
]

ROWS = (len(tiles) + COLS - 1) // COLS
H = HEAD + ROWS * (TH + CAPH) + (ROWS - 1) * GAP + PAD
board = Image.new('RGB', (W, H), BG)
dd = ImageDraw.Draw(board)
dd.text((PAD, 14), '《JIU ONLINE》 3D · v5.6.6 — 검증 보드', font=F(26), fill=GOLD)
dd.text((PAD, 50), 'Tripo 3D 무기 6종 GLB 전면 실장(procedural 퇴출) · 소환 성물(알) 스포 방지 · 소환 결과 카드 5×2 무스크롤(1:1) · 지휘 전체 태그 칩 ON/OFF 리디자인',
        font=F(13), fill=INK)
dd.text((PAD, 70), '0 크레딧 · 1280×720 + 900×432 · error_count 0 · unicode emoji 0 · 새 localStorage 키 0 · 라이브 HTTP 200 · 기준 9863781',
        font=F(11.5), fill=TEAL)
for i, tl in enumerate(tiles):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + GAP); y = HEAD + r * (TH + CAPH + GAP)
    board.paste(tl, (x, y))
board.save(f'{OUT}/v5_6_6_board.png', 'PNG', optimize=True)
print('board', board.size, os.path.getsize(f'{OUT}/v5_6_6_board.png'), 'checks', nPass, '/', nTot)
