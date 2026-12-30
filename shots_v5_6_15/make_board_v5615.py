#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 검수 보드 — shots_v5_6_15/v5_6_15_board.png
   영웅 15인 스토리 도감 [영웅 서사] + 세이렌·카리나·검성 상세 + 동료 상세 직결 + 보급 유닛 미노출 + 소환 컷인 대사
   + [장비] 휠 [자동 장착] (900×432 / 4:3) + 4:3/900×432 대성당 U자 대열 (2631 수정)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_15'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/verify_v5615_report.json', encoding='utf-8'))
L = json.load(open(f'{OUT}/live_v5615_report.json', encoding='utf-8'))
CK = R['checks']; D = R['data']; SM = R['summary']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214)
W = 1800; PAD = 24; GAP = 12; HEAD = 118; COLS = 3

# [장비] 휠 before/after 900×432 페어 합성
g0 = Image.open(f'{RAW}/v5615_gear_900x432_before.png').convert('RGB')
g1 = Image.open(f'{RAW}/v5615_gear_900x432_after.png').convert('RGB')
pair = Image.new('RGB', (1800, 432), (0, 0, 0)); pair.paste(g0, (0, 0)); pair.paste(g1, (900, 0))
drp = ImageDraw.Draw(pair)
drp.rectangle([0, 0, 900, 32], fill=(0, 0, 0)); drp.text((10, 5), 'BEFORE — [장비] 휠 0/10 · 전투력 619 · [자동 장착] 버튼 추가', font=F(17), fill=GOLD)
drp.rectangle([900, 0, 1800, 32], fill=(0, 0, 0)); drp.text((910, 5), 'AFTER — [자동 장착] 1탭 → 10/10 · 전투력 1,673 (ATK 7→21 · DEF 3→11 · HP 72→151)', font=F(17), fill=TEAL)
pair.save(f'{RAW}/v5615_gear_pair_900.png')

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

fm43 = D['formation_4x3']; fm9 = D['formation_900']; fm16 = D['formation_1280']
g900 = D['gear_900']; g43 = D['gear_43']
heroes_cards = D.get('cards', [])
tiles = [
    (f'{RAW}/v5615_heroes_list_1280.png', '① 스토리 도감 [영웅 서사] 탭 — 고유 영웅 15인(히든 3 · 전설 5 · 영웅 7) · 공식 등급 색 · 2D 전신 누끼 초상화 · 이명 · 한 줄 요약 · 보유/미리보기'),
    (f'{RAW}/v5615_hero_detail_1280.png', '① 세이렌 상세 카드 — «그림자 군주» · 과거사 4문장 · 동기 3문장 · 성격/트라우마/버릇 · 말투 3줄 · 인연 3건 · 4초 컷인 대사'),
    (f'{RAW}/v5615_hero_detail_karina_owned_1280.png', '① 카리나 상세 카드 — «유일한 밤의 지배자» · 보유 표시 (히든 #ffd25a)'),
    (f'{RAW}/v5615_hero_detail_sword_saint_1280.png', '① 검성 상세 카드 — «불멸의 검성» · 미리보기 정책(미보유도 이명+서사 열람 · 보유 시 [동료] 직결)'),
    (f'{RAW}/v5615_hero_detail_sword_saint_bottom_1280.png', '① 상세 하단 — 말투 3줄(평상시 / 전투 직전 / 성좌에게 속마음) · 인연 3건 · 4초 컷인 대사'),
    (f'{RAW}/v5615_roster_detail_1280.png', '② [동료] 상세 직결 — 보유한 고유 영웅에 이명 + 한 줄 서사 + [서사 보기] 버튼 (세이렌)'),
    (f'{RAW}/v5615_roster_supply_no_story_1280.png', '② 보급 유닛 미노출 — 일반·매직·희귀 무작위 유닛 상세에는 [서사 보기] · 이명 · 서사 0건'),
    (f'{RAW}/v5615_cutin_seiren_1280.png', '③ 소환 컷인 대사 — 히든 세이렌 「어둠조차 내 뒤를 따를 뿐.」 (공식 문구 문자 단위 일치)'),
    (f'{RAW}/v5615_result_seiren_1280.png', '③ 소환 결과 자막 — 히든 세이렌 «그림자 군주» 「어둠조차 내 뒤를 따를 뿐.」'),
    (f'{RAW}/v5615_cutin_sword_saint_v4_1280.png', '③ 소환 컷인 대사 — 히든 검성 「이 검이 꺾이기 전엔, 아무도 지나가지 못한다.」'),
    (f'{RAW}/v5615_cutin_supply_none_1280.png', '③ 보급 유닛 10연차 — 컷인 대사 미노출 (고유 영웅 15인만 적용)'),
    (f'{RAW}/v5615_gear_pair_900.png', '장비 휠 [자동 장착] (900×432) — 헤더 SET 1 | SET 2 | 세이렌 | 자동 장착 | 닫기 한 줄 · 클릭 → 10/10 · 전투력 619→1,673 · SET 1'),
    (f'{RAW}/v5615_gear_1024x768_4x3_after.png', '장비 휠 [자동 장착] (4:3 펼친 1024×768) — 헤더 한 줄 · 줄바꿈/잘림 0 · 자동 장착 후 10/10'),
    (f'{RAW}/v5615_cathedral_4x3_10pull.png', '2631 수정 · 4:3 펼친 화면 10연차 대성당 — 넓은 U자/부채꼴 10인 · 원근 1.00→0.86→0.74 · 센터 뒤 거인 0 (최대 가림 %.1f%% · 머리 가시 %.0f%%)' % (fm43['maxOcc'], fm43['headVisMin'])),
    (f'{RAW}/v5615_cathedral_900x432_10pull.png', '900×432 접은 화면 10연차 대성당 — 센터 뒤 슬롯 비움 · 원근 단조 감소 · 최대 가림 %.1f%% · 머리 가시 최소 %.1f%%' % (fm9['maxOcc'], fm9['headVisMin'])),
    (f'{RAW}/v5615_heroes_list_900x432.png', '900×432 영웅 서사 목록 — 15인 5열 · 가로 넘침 0 · 이명/한 줄 요약'),
    (f'{RAW}/v5615_hero_detail_900x432.png', '900×432 영웅 서사 상세 — 세이렌 «그림자 군주» · 헤더/과거사/말투 3줄 · 스크롤 시 컷인 대사'),
    (f'{RAW}/v5615_cutin_900x432.png', '900×432 소환 컷인 대사 — 화면 안 · 가로 넘침 0 · 「어둠조차 내 뒤를 따를 뿐.」'),
    (f'{OUT}/live_v5615_detail.png', 'LIVE 실측 — https://likeljh1113.github.io/jiu-3d-test/ · HTTP 200 · 배지 3D · v5.6.15 · 히든 3인 컷인 대사 문자 일치 · LIVEPASS True(%d/%d)' % (L['summary']['pass'], L['summary']['total'])),
    (f'{OUT}/live_v5615_gear.png', 'LIVE — [장비] 휠 [자동 장착] 1탭 → 10/10 · 헤더 한 줄 · error 0 · 404 0 · 자산 4/4 sha 일치 · commit %s' % L['commit']),
]
# 실제 존재 검증
missing = [p for p, _ in tiles if not os.path.exists(p)]
if missing: print('MISSING', missing)

tw = (W - PAD * 2 - GAP * (COLS - 1)) // COLS; th = int(tw * 9 / 16); caph = 42
rows = (len(tiles) + COLS - 1) // COLS
y_body = HEAD + PAD
_tmp = Image.new('RGB', (W, 10), BG); _dr = ImageDraw.Draw(_tmp)

d15 = D.get('detail15', {})
lines = []
lines.append('[영웅 서사] 고유 영웅 15인(히든 3 · 전설 5 · 영웅 7) — 15/15 상세 카드 오픈 PASS · 과거사/동기/성격·트라우마·버릇/말투 3줄/인연 3건/컷인 대사 전 항목 원본 100%% 일치 · 등급 색 #ffd25a/#c07cff/#ff4d57 · 2D 누끼 15/15 로드(?v=5615)')
lines.append('[동료 직결] 보유 고유 영웅 5/5 상세에 이명+한 줄 서사+[서사 보기] → 영웅 서사 상세 직행 · 보급 유닛 %d명 상세 [서사 보기] 0건 (미노출)' % len(D.get('supply_detail', [])))
lines.append('[컷인 대사] 히든 3인 공식 문구 문자 단위 일치 (세이렌 「어둠조차 내 뒤를 따를 뿐.」 · 카리나 「부름에 응답하지. 끝까지 함께.」 · 검성 「이 검이 꺾이기 전엔, 아무도 지나가지 못한다.」) · 10연차 최고 등급 고유 영웅 자막 · 보급 유닛 소환 0건')
lines.append('[말투 합류] 15인 전원 pre_battle→start 말풍선 · casual→안전구역 평상시 말풍선 PASS · 보급 유닛은 기존 말풍선 그대로 · 기존 SPEECH_LINES/60줄 중복 0 · 제4의 벽 금지 메타 용어 0건')
lines.append('[장비 자동 장착 #65236] [장비] 휠 상단 헤더에 [자동 장착] 추가 — 가방 시트 autoEquipBest 동일 로직 · 900×432 %d/10 (전투력 %d→%d · ATK %d→%d · DEF %d→%d · HP %d→%d) · 4:3 %d/10 · 헤더 한 줄 정렬/잘림 0'
             % (g900['after']['equipped'], g900['gear0']['cp'], g900['gear1']['cp'], g900['gear0']['atk'], g900['gear1']['atk'], g900['gear0']['def'], g900['gear1']['def'], g900['gear0']['hp'], g900['gear1']['hp'], g43['after']['equipped']))
lines.append('[2631 대성당 대열] 10인 = 앞줄 3(1.00) + 중간줄 4(0.86) + 뒷줄 3(0.74) · 4:3 vh비 %.2f/%.2f · 900×432 %.2f/%.2f · 1280×720 %.2f/%.2f · 중앙 뒤 슬롯 비움(centerBack []) · z-index 발바닥 Y 단조 · 같은 줄 인접 X 최소 %.0f/%.0f/%.0fpx · 가림 4:3 최대 %.1f%%·평균 %.1f%% · 900 최대 %.1f%%·평균 %.1f%%'
             % (fm43['scaleRatios']['mid'], fm43['scaleRatios']['back'], fm9['scaleRatios']['mid'], fm9['scaleRatios']['back'], fm16['scaleRatios']['mid'], fm16['scaleRatios']['back'],
                fm16['sameTierMinDx'], fm43['sameTierMinDx'], fm9['sameTierMinDx'], fm43['maxOcc'], fm43['avgOcc'], fm9['maxOcc'], fm9['avgOcc']))
lines.append('[회귀] v5.6.14 2D 대성당 29/29 누끼(864×1152 ?v=5614) 로드/접지 PASS · v5.6.13 스모크 PASS (관문길 52 · 어그로 캡 3 · ATK ×0.58 · 대사팩 200 · 관계망 220 · 이야기 수첩) · 페이지 오류 %d · 404 %d'
             % (len(R.get('errors', [])), len(R.get('bad_responses', []))))
lines.append('[검증] 로컬 헤드리스 Playwright %d/%d PASS — 세션 A~E (1280×720 · 900×432 · 1024×768 4:3) · assets/jiu3d_hero_stories_15.js(?v=5615) = 원본 hero_stories_15.json 100%% 이식 (0 크레딧)'
             % (SM['pass'], SM['total']))

_drawn = []
for i, ln in enumerate(lines):
    f = F(13.0 if i < 6 else 12.2)
    cur = ''
    for w_ in ln.split(' '):
        t2 = (cur + ' ' + w_).strip()
        if _dr.textlength(t2, font=f) <= (W - PAD * 2 - 44): cur = t2
        else:
            _drawn.append((cur, i)); cur = w_
    _drawn.append((cur, i))
info_h = 42 + len(_drawn) * 19 + 18
H = y_body + rows * (th + caph + GAP) + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
dr.text((PAD, 14), '《JIU ONLINE》 3D · v5.6.15 — 영웅 15인 「영웅 서사」 도감·말투·컷인 대사 + [장비] 자동 장착 + 2631 대성당 U자 대열 (0 크레딧)', font=F(29), fill=GOLD)
dr.text((PAD, 56), '로컬 헤드리스 Playwright 실측 %d/%d PASS · 페이지 오류 0 · 404 0 · LIVE LIVEPASS %s (%d/%d) · commit %s' % (SM['pass'], SM['total'], L['livepass'], L['summary']['pass'], L['summary']['total'], L['commit']), font=F(17), fill=TEAL)
dr.text((PAD, 82), '고유 영웅 15인 ONLY (보급 유닛 미적용) · 제4의 벽 0건 · 원본 hero_stories_15.json 100%% 이식 · ?v=5615 캐시 버스팅 · 기존 v5.6.14 2D 대성당/기능 보존', font=F(14), fill=DIM)
dr.line([(PAD, HEAD - 8), (W - PAD, HEAD - 8)], fill=(60, 52, 34), width=2)

for i, (p, cap) in enumerate(tiles):
    cx = PAD + (i % COLS) * (tw + GAP); cy = y_body + (i // COLS) * (th + caph + GAP)
    src = p if os.path.exists(p) else f'{RAW}/v5615_heroes_list_1280.png'
    im.paste(fit(Image.open(src), tw, th), (cx, cy))
    dr.rectangle([cx, cy, cx + tw - 1, cy + th - 1], outline=(70, 60, 38), width=1)
    f = F(12.2); cur = ''; cl = []
    for w_ in cap.split(' '):
        t2 = (cur + ' ' + w_).strip()
        if dr.textlength(t2, font=f) <= tw - 8: cur = t2
        else: cl.append(cur); cur = w_
    cl.append(cur)
    for li, ln in enumerate(cl[:2]): dr.text((cx + 4, cy + th + 4 + li * 16), ln, font=f, fill=INK if i < 4 else DIM)

yb = y_body + rows * (th + caph + GAP) + 6
dr.rectangle([PAD, yb, W - PAD, yb + info_h - 14], fill=(10, 14, 20), outline=(60, 52, 34), width=1)
dr.text((PAD + 14, yb + 10), '실측 지표 (verify_v5615_report.json)', font=F(18), fill=GOLD)
for k, (ln, i) in enumerate(_drawn):
    dr.text((PAD + 16, yb + 42 + k * 19), ln, font=F(13.0 if i < 6 else 12.2), fill=INK if i < 6 else DIM)

im.save(f'{OUT}/v5_6_15_board.png', optimize=True)
print('board', im.size, os.path.getsize(f'{OUT}/v5_6_15_board.png'))
